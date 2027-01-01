# Echoes: recording, the replay check, the local pool and sharing through Steam. An Echo is one player's side of one run battle,
# saved round by round. On a normal battle stop you may fight an Echo instead of the AI: each round its base becomes the base that
# player really had that round (Evan: "Rebuild their real base"). Every number marked placeholder is not a design decision.
#
# Through Steam (no server of our own): one leaderboard per rules version and floor, named
# "echo-v<rules>-floor<NN>". The player's entry holds the Echo's strength as its score, a few detail ints
# (DETAIL_* below) and a shared Remote Storage file attached to the entry. The file is not the Echo: it is the journal of the
# run it is from (godot/run/journal.gd), and every other player's game plays that run again to make the Echo (echo_proof.gd), so a
# hacked file can only be refused. scout() does that ahead of time, a few milliseconds a frame, so nobody waits for it.
# Offline the pool is the player's own past Echoes (user://echoes/) plus the training Echoes.
#
# Static functions need no Steam and no scene tree. The instance methods that talk to Steam are coroutines (await).
extends RefCounted

const Sim := preload("res://godot/sim/sim.gd")
const GD := preload("res://godot/sim/game_data.gd")
const Run := preload("res://godot/run/run.gd")

# The one switch (Evan, 2026-12-22: "Hide echos for now. We will bring them in later."). While it is false the game never
# meets, saves or shares an Echo, and nothing on screen speaks of them. The tests turn `on` on by themselves.
const ON := false
static var on := ON

const TRAINING_PATH := "res://godot/data/training_echoes.json"   # made by godot/bots/make_echoes.gd
# bump when sim.gd or run.gd change how a battle plays in a way the numbers in game_data.json don't show;
# godot/tests/echoes_test.gd fails when the training Echoes no longer replay, as a reminder
const SIM_VERSION := 87
const CFG := {
	# matching steps (placeholders): floors apart, and the strength gap as a share of your strength
	"steps": [{"floors": 0, "gap": 0.15}, {"floors": 0, "gap": 0.30}, {"floors": 1, "gap": 0.15}],
	"maxBrought": 60,   # more copies than any inventory holds: a bound on Echoes from elsewhere
	"pickFrom": 5,      # placeholder: picks at random among this many of the newest matches
	"keepOwn": 60,      # placeholder: your own Echoes kept on this device
	"rarity": {"Bronze": 1, "Silver": 2, "Gold": 3, "Unique": 3},   # placeholder strength formula
	"trait": 0.35,      # placeholder: about what one roll colour adds
	"roll": 1.25,       # placeholder, the same: what a perfect roll adds, and the worst takes away
}
const FORMAT := 2                 # bump when the meaning of the detail ints or the file packing changes
const MAX_FILE_BYTES := 64 * 1024 # a packed Echo is a few KB; anything bigger is refused
const MAX_JSON_BYTES := 256 * 1024
const UPLOAD_LIMIT := 10          # uploads allowed per UPLOAD_WINDOW_S (Steam rate-limits leaderboard writes)
const UPLOAD_WINDOW_S := 600
const AROUND_USER := 25           # entries fetched on each side of the player's own
const GLOBAL_RANGE := 100         # entries fetched by rank when the player has no entry or nothing matched
const TRIES := 4                  # Echo files downloaded and proved for one floor before giving up on it
const SLICE := 4000               # microseconds of proving a frame
const READY := 12                 # proved Echoes kept waiting for a stop
# another player's Echo goes by that player's name on Steam (Evan, 2026-12-26), never by one from a file; this is what stands there until Steam
# has told us, or when it is blank
const NOBODY := "Another player"
const NAME_LETTERS := 32     # as long as a Steam name can be
# what the training Echoes are called (Claude's names)
const NAMES := ["Ashen Pilgrim", "Bramble Knight", "Copper Warden", "Dusk Tinker", "Ember Widow", "Fallow King", "Gloam Rider", "Hollow Bard",
	"Iron Abbess", "Juniper Hex", "Kestrel Duke", "Lantern Monk", "Moss Baron", "Nettle Queen", "Oakheart", "Pale Ferryman", "Quill Marshal",
	"Rook of Embers", "Saltmarsh Witch", "Thistle Captain", "Umber Sage", "Vesper Lark", "Wicker Prince", "Yew Sentinel", "Zephyr Smith"]

# detail ints stored with each leaderboard entry (at most 64)
enum { DETAIL_FORMAT, DETAIL_FLOOR, DETAIL_STRENGTH, DETAIL_WON, DETAIL_ROUNDS, DETAIL_DAY, DETAIL_BYTES,
	DETAIL_RUN_SEED, DETAIL_NODE, DETAIL_TRAINING, DETAIL_COUNT }

static var _data = null           # training_echoes.json, loaded once
static var _rules := ""

var service: Node = null          # SteamService (or null: local pool only)
var own_dir := "user://echoes"
var last_why := ""                # why the last download or upload fell back, for logs and tests
var _times: Array = []            # upload times (unix seconds) in the current window
var _queue: Array = []            # ids of own Echoes waiting for an upload slot
var wait := Callable()            # () -> bool: true while proving should rest (a round is being fought)
var _ready_ones: Array = []       # other players' Echoes, proved, for the stops ahead
var _refused := {}                # files that failed the proof, by their handle: not downloaded again
var _hidden = null                # Steam IDs of the players reported on this device, as texts
var _scouting := false

func _init(steam_service: Node = null) -> void:
	service = steam_service
	_load_queue()

# ---------- rules version ----------
static func data() -> Dictionary:
	if _data == null:
		var v = JSON.parse_string(FileAccess.get_file_as_string(TRAINING_PATH)) if FileAccess.file_exists(TRAINING_PATH) else null
		_data = v if typeof(v) == TYPE_DICTIONARY else {"echoes": []}
	return _data

# Echoes made under other rules are never served or uploaded to the same boards
static func rules_version() -> String:
	if _rules == "": _rules = "r%d-%s" % [SIM_VERSION, GD.fingerprint()]
	return _rules

static func board_name(floor_n: int) -> String:
	return "echo-v%s-floor%02d" % [rules_version().trim_prefix("r"), floor_n]

# ---------- strength score (placeholder formula) ----------
# run: {pool = [{id, head, roll}], relics = [], tower = {bought}, lives}
static func strength(run: Dictionary) -> int:
	GD.ensure()
	var s := 0
	var rolls := 0.0
	var rarity: Dictionary = CFG.rarity
	for e in run.get("pool", []):
		var b = GD.DEF.get(e.get("id", ""))
		if b != null:
			s += int(rarity.get(b.get("rarity", ""), 1))
		s += int(e.get("head", 0))
		rolls += (Run.rollScore(e.get("roll")) * 2 - 1) * float(CFG.roll) + (float(CFG.trait) if e.get("trait") else 0.0)
	return s + roundi(rolls) + run.get("relics", []).size() + int(run.get("tower", {}).get("bought", 0)) + int(run.get("lives", 0))

# ---------- recording ----------
# Call before Sim.newBattle(setup.playerIds, setup.enemy, setup.opts); the sim fills acts and rounds.
# meta: {run_seed, node_id, floor, type, tier, strength, name, training, at (ms)}. setup: {playerIds, enemy, opts}.
static func begin(meta: Dictionary, setup: Dictionary) -> Dictionary:
	var opts: Dictionary = setup.opts
	var pl: Dictionary = opts.get("player", {}) if opts.get("player") != null else {}
	var at := int(meta.get("at", int(Time.get_unix_time_from_system() * 1000.0)))
	var training := bool(meta.get("training", false))
	var rec := {
		"v": rules_version(), "id": ("t" if training else "y") + base36(int(meta.get("run_seed", 0)) & 0xFFFFFFFF) + "." + str(int(meta.get("node_id", 0))),
		"name": meta.get("name", own_name(at)), "training": training, "at": at, "runSeed": int(meta.get("run_seed", 0)) & 0xFFFFFFFF,
		"floor": int(meta.get("floor", 0)), "tier": meta.get("tier", setup.enemy.get("tier")), "type": meta.get("type", "battle"),
		"strength": int(meta.get("strength", 0)),
		"playerIds": setup.playerIds.duplicate(), "factions": _tags(setup.playerIds, GD.FACTIONS, "faction"),
		"elements": _tags(setup.playerIds, GD.ELEMENTS, "element"),
		"tagBonus": _copy(pl.get("tagBonus", {})), "rules": _copy(pl.get("rules", {})),
		"tower": {"hp": pl.get("towerHp", 0) if pl.get("towerHp") else 0, "dmg": pl.get("towerDmg", 0) if pl.get("towerDmg") else 0},
		"setup": _copy({"enemy": setup.enemy, "opts": opts}),
		"acts": [], "rounds": [], "result": null,
	}
	rec.setup.opts.erase("record")
	opts.record = rec
	return rec

static func finish(rec, won: bool):
	if rec == null or rec.rounds.is_empty():
		return null
	rec.result = {"won": won, "rounds": rec.rounds.size()}
	return rec

static func own_name(at_ms: int) -> String:
	var d := Time.get_datetime_dict_from_unix_time(int(at_ms / 1000))
	var months := ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
	return "Your Echo from %s %d" % [months[int(d.month) - 1], int(d.day)]

static func _tags(ids: Array, list: Array, key: String) -> Array:
	var out := []
	for t in list:
		for id in ids:
			var d = Run.defForId(str(id))
			if d != null and d[key] == t:
				out.append(t)
				break
	return out

# may an Echo stand on this stop: the usual battles after the first floor (owner's decision: "AI first floor"), unless a dare waits there
static func can_meet(run: Dictionary, n) -> bool:
	return n != null and n.type == "battle" and int(n.floor) >= 1 and Run.dareAt(run, n) == null and not Run.endless(run)

# may the battle at this stop become an Echo: a base built under a twist or a dare is none
static func shares(run: Dictionary, n: Dictionary) -> bool:
	return Run.twist(n) == null and Run.dareAt(run, n) == null and not Run.endless(run)

# is this Echo near enough for this floor and strength, by the widest of the matching steps
static func fits(e: Dictionary, floor_n: int, mine: int) -> bool:
	return CFG.steps.any(func(s): return _fits(e, floor_n, mine, s))
static func _fits(e: Dictionary, floor_n: int, mine: int, step: Dictionary) -> bool:
	var me := maxf(1.0, float(mine))
	return absi(int(e.floor) - floor_n) <= int(step.floors) and absf(float(e.strength) - me) <= float(step.gap) * me

# ---------- does a recorded battle play the same again: same actions, bases and result. For the game's own recordings (the training
# Echoes and the tests). It believes what the record says of its deck and its enemy; Echoes from Steam go through echo_proof.gd ----------
static func check(ec) -> Dictionary:
	GD.ensure()
	if typeof(ec) != TYPE_DICTIONARY or ec.get("v") != rules_version():
		return _bad("other rules version")
	if typeof(ec.get("result")) != TYPE_DICTIONARY or typeof(ec.get("rounds")) != TYPE_ARRAY or ec.rounds.is_empty() or typeof(ec.get("acts")) != TYPE_ARRAY:
		return _bad("incomplete")
	if typeof(ec.get("playerIds")) != TYPE_ARRAY or ec.playerIds.is_empty() or ec.playerIds.size() > int(CFG.maxBrought) \
			or not _all_different(ec.playerIds):
		return _bad("buildings brought")
	var setup = ec.get("setup")
	if typeof(setup) != TYPE_DICTIONARY or typeof(setup.get("enemy")) != TYPE_DICTIONARY or typeof(setup.get("opts")) != TYPE_DICTIONARY \
			or typeof(setup.enemy.get("pool")) != TYPE_ARRAY:
		return _bad("incomplete")
	var foe = setup.opts.get("echo")
	var ids: Array = ec.playerIds + setup.enemy.pool + (foe.get("playerIds", []) if typeof(foe) == TYPE_DICTIONARY else [])
	for id in ids:
		if Run.defForId(str(id)) == null:
			return _bad("unknown building " + str(id))
	var opts: Dictionary = _copy(setup.opts)
	opts.erase("record")
	var player_ids := []
	for id in ec.playerIds:
		player_ids.append(str(id))
	var st := Sim.newBattle(player_ids, _copy(setup.enemy), opts)
	var dt := float(GD.CFG.dt)
	var i := 0
	for r in ec.rounds.size():
		if st.phase != "build":
			return _bad("battle ended early")
		while i < ec.acts.size() and typeof(ec.acts[i]) == TYPE_ARRAY and ec.acts[i].size() >= 2 and int(ec.acts[i][0]) == st.round and not str(ec.acts[i][1]) in IN_FIGHT:
			if not _do_act(st, ec.acts[i]):
				return _bad("action refused in round %d" % st.round)
			i += 1
		if not same(Sim.snapshot(st.sides[0]), ec.rounds[r]):
			return _bad("base differs in round %d" % st.round)
		Sim.startRound(st)
		var g := 0
		while st.phase == "combat":
			while i < ec.acts.size() and _now(ec.acts[i], st):
				if not _do_now(st, ec.acts[i]): return _bad("%s refused in round %d" % [ec.acts[i][1], st.round])
				i += 1
			Sim.tick(st, dt)
			g += 1
			if g > 1000000:
				return _bad("stuck")
	if i != ec.acts.size():
		return _bad("actions after the last round")
	if st.phase != "over":
		return _bad("battle did not end")
	if (st.winner != null and int(st.winner) == 0) != bool(ec.result.get("won")):
		return _bad("different result")
	return {"ok": true, "why": "", "fingerprint": fingerprint(st), "winner": st.winner, "rounds": st.round}

static func _all_different(a: Array) -> bool:
	var seen := {}
	for x in a: seen[str(x)] = true
	return seen.size() == a.size()

static func _bad(why: String) -> Dictionary:
	return {"ok": false, "why": why}

# the actions of the fight itself, each given before the tick it ends with: [round, "aim", enemy, tick] is a target for the tower,
# [round, "wave", tick] Oren's wave
const IN_FIGHT := {"aim": 4, "wave": 3}
static func _now(a, st: Dictionary) -> bool:
	return typeof(a) == TYPE_ARRAY and a.size() >= 2 and a.size() == IN_FIGHT.get(str(a[1]), 0) and int(a[0]) == st.round and int(a[-1]) == st.tickN

static func _do_now(st: Dictionary, a: Array) -> bool:
	return Sim.DragonTide.wave(st, 0) if str(a[1]) == "wave" else Sim.aimTower(st, 0, int(a[2]))

static func _do_act(st: Dictionary, a: Array) -> bool:
	var what := str(a[1])
	var p = a[2] if a.size() > 2 else null
	var q = a[3] if a.size() > 3 else null
	var r = a[4] if a.size() > 4 else null
	var t = a[5] if a.size() > 5 else 0
	match what:
		"place":
			if p == null or q == null or r == null or Run.defForId(str(p)) == null:
				return false
			return Sim.place(st, 0, str(p), int(q), int(r), int(t if t != null else 0), int(a[6]) if a.size() > 6 else -1) != null
		"lane":
			return p != null and q != null and Sim.setLane(st, 0, int(p), int(q))
		"ahead":
			return p != null and q != null and Sim.Outpost.on(st) and Sim.Outpost.setAhead(st, 0, int(p), int(q) == 1)
		"sell":
			return p != null and Sim.sell(st, 0, int(p))
		"lift":
			return p != null and Sim.lift(st, 0, int(p))
		"put":
			return p != null and q != null and r != null and Sim.put(st, 0, int(p), int(q), int(r), int(t if t != null else 0))
		"upgrade":
			return p != null and Sim.upgrade(st, 0, int(p), q)
		"path":
			return p != null and Sim.choosePath(st, 0, int(p), q)
		"mine":
			return Sim.upgradeMine(st, 0)
		"tower":
			return Sim.upgradeTower(st, 0)
		"element":
			return p != null and Sim.chooseElement(st, 0, str(p))
		"faction":
			return p != null and Sim.chooseFaction(st, 0, str(p))
		"tame":
			return p != null and Sim.tame(st, 0, int(p))
	return false

# deep equality where numbers compare by value (JSON makes every number a float)
static func same(a, b) -> bool:
	var ta := typeof(a)
	var tb := typeof(b)
	if (ta == TYPE_INT or ta == TYPE_FLOAT) and (tb == TYPE_INT or tb == TYPE_FLOAT):
		return float(a) == float(b)
	if ta == TYPE_STRING_NAME: a = str(a); ta = TYPE_STRING
	if tb == TYPE_STRING_NAME: b = str(b); tb = TYPE_STRING
	if ta != tb:
		return false
	if ta == TYPE_ARRAY:
		if a.size() != b.size():
			return false
		for k in a.size():
			if not same(a[k], b[k]):
				return false
		return true
	if ta == TYPE_DICTIONARY:
		if a.size() != b.size():
			return false
		for k in a:
			if not b.has(k) or not same(a[k], b[k]):
				return false
		return true
	return a == b

# end state of a battle as a short hash
static func fingerprint(st: Dictionary) -> String:
	var h := [0x811c9dc5]
	var add := func(s):
		var txt := str(s)
		for i in txt.length():
			h[0] = Sim.Rng.imul(h[0] ^ txt.unicode_at(i), 16777619)
		h[0] = Sim.Rng.imul(h[0] ^ 124, 16777619)
	var hx := func(v): return PackedFloat64Array([float(v)]).to_byte_array().hex_encode()
	add.call(st.round); add.call(st.phase); add.call("-" if st.winner == null else st.winner)
	for s in st.sides:
		add.call(hx.call(s.towerHp)); add.call(hx.call(s.towerMaxHp)); add.call(hx.call(s.gold)); add.call(s.placed.size())
		for b in s.placed:
			add.call(b.def.id); add.call(b.level); add.call(b.path if b.path != null else "-")
		for b in s.stored: add.call("out"); add.call(b.def.id); add.call(b.level)
	return "%x" % h[0]

# ---------- an Echo as the foe of a battle (the parts a battle stop keeps) ----------
static func for_node(ec: Dictionary) -> Dictionary:
	var out := {}
	for k in ["id", "name", "owner", "training", "floor", "strength", "playerIds", "factions", "elements", "tagBonus", "rules", "tower", "rounds", "result"]:
		out[k] = _copy(ec.get(k))
	if out.rules == null:
		out.rules = {}
	for id in out.playerIds:
		Run.defForId(str(id))
	return out

# the enemy and opts for Sim.newBattle that make an Echo the foe
static func foe_setup(ec: Dictionary, seed_value: int) -> Dictionary:
	var node := for_node(ec)
	return {
		"enemy": {"name": node.name, "pool": node.playerIds.duplicate(), "opening": [], "seed": seed_value},
		"opts": {"echo": node, "enemy": {"tagBonus": node.tagBonus, "rules": node.rules, "towerHp": node.tower.get("hp", 0), "towerDmg": node.tower.get("dmg", 0)}},
	}

# ---------- packing for a shared file ----------
static func pack(ec: Dictionary) -> PackedByteArray:
	return JSON.stringify(ec, "", false, true).to_utf8_buffer().compress(FileAccess.COMPRESSION_GZIP)

# Returns the Echo or null. Takes gzip or plain JSON.
static func unpack(bytes: PackedByteArray):
	if bytes.is_empty() or bytes.size() > MAX_FILE_BYTES:
		return null
	var raw := bytes
	if bytes.size() > 2 and bytes[0] == 0x1f and bytes[1] == 0x8b:
		raw = bytes.decompress_dynamic(MAX_JSON_BYTES, FileAccess.COMPRESSION_GZIP)
	var text := raw.get_string_from_utf8().strip_edges()
	if not text.begins_with("{"):
		return null
	var v = JSON.parse_string(text)
	return v if typeof(v) == TYPE_DICTIONARY else null

# ---------- the local pool: training Echoes plus the player's own ----------
static func training() -> Array:
	var v := rules_version()
	return data().echoes.filter(func(e): return e.get("v") == v)

# a saved run without the Echoes on its map: the enemy each stop had all along stands there again
static func clear_run(run: Dictionary) -> void:
	for row in run.map.floors:
		for n in row:
			n.erase("echo")
			n.erase("echoTried")

func _own_path() -> String: return own_dir.path_join("own.json")
func _queue_path() -> String: return own_dir.path_join("upload_queue.json")
func _hidden_path() -> String: return own_dir.path_join("hidden.json")

func load_own() -> Array:
	var p := _own_path()
	if not FileAccess.file_exists(p):
		return []
	var a = JSON.parse_string(FileAccess.get_file_as_string(p))
	if typeof(a) != TYPE_ARRAY:
		return []
	var v := rules_version()
	return a.filter(func(e): return typeof(e) == TYPE_DICTIONARY and e.get("v") == v)

func save_own(rec) -> void:
	if not on or rec == null or rec.get("result") == null:
		return
	var a := load_own().filter(func(e): return e.id != rec.id)
	a.append(rec)
	a.sort_custom(func(x, y): return float(x.at) > float(y.at))
	_write(_own_path(), JSON.stringify(a.slice(0, int(CFG.keepOwn)), "", false, true))

func pool() -> Array:
	return training() + load_own()

# Matching: info = {floor, strength, run_seed, taken = [Echo ids], seed}. Never an Echo from this run
# or one already met; steps widen the strength gap, then the floor distance; pick among the newest few.
static func match_echo(info: Dictionary, list: Array):
	var v := rules_version()
	var taken: Array = info.get("taken", [])
	var run_seed := int(info.get("run_seed", -1)) & 0xFFFFFFFF
	var ok := list.filter(func(e): return e != null and e.get("v") == v and e.get("result") != null \
		and (int(e.get("runSeed", -2)) & 0xFFFFFFFF) != run_seed and not (e.get("id") in taken))
	var rng := RandomNumberGenerator.new()
	rng.seed = int(info.get("seed", 1))
	for step in CFG.steps:
		var c := ok.filter(func(e): return _fits(e, int(info.get("floor", 0)), int(info.get("strength", 1)), step))
		if c.is_empty():
			continue
		c.sort_custom(func(x, y): return float(x.at) > float(y.at) if float(x.at) != float(y.at) else str(x.id) < str(y.id))
		var top := c.slice(0, int(CFG.pickFrom))
		return top[rng.randi_range(0, top.size() - 1)]
	return null

# ---------- through Steam ----------
func _online() -> bool:
	return service != null and service.is_online()

# Saves the finished Echo with the player's own, then shares it on its floor's board when online (at most
# UPLOAD_LIMIT uploads per UPLOAD_WINDOW_S; the rest wait in a queue that flush_queue() empties later).
# Returns {ok, queued, board, why}.
func upload(rec: Dictionary) -> Dictionary:
	if not on: return {"ok": false, "why": "Echoes are off"}
	if rec.get("result") == null or rec.get("v") != rules_version():
		return {"ok": false, "why": "not a finished Echo of these rules"}
	save_own(rec)
	if rec.get("file") == null:
		last_why = "kept on this device: its run can't be shown again"
		return {"ok": true, "queued": false, "board": "", "why": last_why}
	if not _online():
		last_why = "offline: kept on this device"
		return {"ok": true, "queued": false, "board": "", "why": last_why}
	if not _slot_free():
		_queue = _queue.filter(func(id): return id != rec.id)
		_queue.append(rec.id)
		_save_queue()
		last_why = "upload limit: queued"
		return {"ok": false, "queued": true, "board": board_name(int(rec.floor)), "why": last_why}
	return await _upload_now(rec)

# Sends queued Echoes while upload slots are free. Call it now and then (e.g. on the run map).
func flush_queue() -> int:
	if not on or not _online():
		return 0
	var sent := 0
	var own := {}
	for e in load_own():
		own[e.id] = e
	while not _queue.is_empty() and _slot_free():
		var id = _queue.pop_front()
		_save_queue()
		if own.has(id):
			var r := await _upload_now(own[id])
			if r.ok:
				sent += 1
	return sent

func _upload_now(rec: Dictionary) -> Dictionary:
	var board := board_name(int(rec.floor))
	_times.append(int(Time.get_unix_time_from_system()))
	_save_queue()
	var handle: int = await service.find_leaderboard(board, true)
	if handle == 0:
		return {"ok": false, "queued": false, "board": board, "why": "board not found"}
	var bytes := pack(rec.file)
	if bytes.size() > MAX_FILE_BYTES:
		return {"ok": false, "queued": false, "board": board, "why": "Echo too big"}
	# one file per floor: a newer Echo on the same floor replaces the older one
	var ugc: int = await service.share_file("echo_floor%02d.json.gz" % int(rec.floor), bytes)
	if ugc == 0:
		return {"ok": false, "queued": false, "board": board, "why": "file not shared"}
	# keep_best false: the newer Echo replaces the player's entry (newer Echoes are preferred)
	var up: Dictionary = await service.upload_score(handle, int(rec.strength), details_for(rec, bytes.size()), false)
	if not up.get("ok", false):
		return {"ok": false, "queued": false, "board": board, "why": "score not uploaded"}
	var attached: bool = await service.attach_ugc(handle, ugc)
	return {"ok": attached, "queued": false, "board": board, "why": "" if attached else "file not attached"}

static func details_for(rec: Dictionary, size: int) -> PackedInt32Array:
	var d := PackedInt32Array()
	d.resize(DETAIL_COUNT)
	d[DETAIL_FORMAT] = FORMAT
	d[DETAIL_FLOOR] = int(rec.floor)
	d[DETAIL_STRENGTH] = int(rec.strength)
	d[DETAIL_WON] = 1 if rec.result.won else 0
	d[DETAIL_ROUNDS] = int(rec.result.rounds)
	d[DETAIL_DAY] = int(float(rec.at) / 86400000.0)
	d[DETAIL_BYTES] = size
	d[DETAIL_RUN_SEED] = _to_i32(int(rec.runSeed))
	d[DETAIL_NODE] = int(str(rec.id).get_slice(".", 1))
	d[DETAIL_TRAINING] = 1 if rec.get("training", false) else 0
	return d

# The Echo id an entry's details describe ("y" + run seed in base 36 + "." + node), so ones already met are
# dropped before their file is downloaded.
static func id_from_details(det: Array) -> String:
	if det.size() < DETAIL_COUNT:
		return ""
	return ("t" if int(det[DETAIL_TRAINING]) else "y") + base36(int(det[DETAIL_RUN_SEED]) & 0xFFFFFFFF) + "." + str(int(det[DETAIL_NODE]))

func _slot_free() -> bool:
	var now := int(Time.get_unix_time_from_system())
	_times = _times.filter(func(t): return now - int(t) < UPLOAD_WINDOW_S)
	return _times.size() < UPLOAD_LIMIT

# Finds an Echo for a normal battle node: info = {floor, strength, run_seed, taken, seed}. One of another player that scout() has
# ready, else one of the local pool. null means: fight the enemy AI. It never waits for Steam.
func find_echo(info: Dictionary):
	if not on: return null
	var theirs = match_echo(info, _ready_ones)
	if theirs != null:
		_ready_ones.erase(theirs)
		theirs.name = name_for(theirs.owner)   # it may have come since
		last_why = "Steam"
		return theirs
	var local = match_echo(info, pool())
	last_why = "local pool" if local != null else "no Echo: enemy AI"
	return local

# Gets other players' Echoes ready for these floors, one at a time: downloads one near your strength from the floor's board and
# proves it, a slice every frame. info as in find_echo, without the floor. Call it whenever the run moves on; it returns at once
# while it is still busy.
func scout(info: Dictionary, floors: Array) -> void:
	if not on or not _online() or _scouting: return
	_scouting = true
	for f in floors:
		if _ready_ones.size() >= READY: break
		await _scout_floor(info, int(f))
	_scouting = false

func _scout_floor(info: Dictionary, floor_n: int) -> void:
	var here := info.merged({"floor": floor_n}, true)
	if match_echo(here, _ready_ones) != null: return
	var tries := 0
	var cache := {}   # floor -> entries
	var rng := RandomNumberGenerator.new()
	rng.seed = hash([info.get("seed", 1), floor_n])
	for step in CFG.steps:
		var floors := [floor_n]
		for k in range(1, int(step.floors) + 1): floors.append_array([floor_n + k, floor_n - k])
		var cands := []
		for f in floors:
			if f < 0: continue
			if not cache.has(f): cache[f] = await _entries(board_name(f))
			cands.append_array(cache[f].filter(func(e): return _worth_a_look(e, here, f) \
				and _fits({"floor": f, "strength": e.score}, floor_n, int(info.get("strength", 1)), step)))
		cands.sort_custom(func(x, y): return int(x.details[DETAIL_DAY]) > int(y.details[DETAIL_DAY]))
		cands = cands.slice(0, int(CFG.pickFrom))
		while not cands.is_empty():
			if tries >= TRIES: return
			tries += 1
			var ec = await _proved(cands.pop_at(rng.randi_range(0, cands.size() - 1)))
			if ec != null:
				_ready_ones.append(ec)
				return

# is this board entry one to download: another player's, not reported, not refused before, not of this run, and dated no later than tomorrow
func _worth_a_look(e: Dictionary, info: Dictionary, floor_n: int) -> bool:
	var det: Array = e.details
	if int(e.steam_id) == int(service.get_player_id()) or int(e.ugc_handle) == 0 or det.size() != DETAIL_COUNT or int(det[DETAIL_FORMAT]) != FORMAT: return false
	if int(det[DETAIL_FLOOR]) != floor_n or int(det[DETAIL_STRENGTH]) != int(e.score) or int(det[DETAIL_BYTES]) > MAX_FILE_BYTES: return false
	if int(det[DETAIL_DAY]) > int(Time.get_unix_time_from_system() / 86400.0) + 1 or int(det[DETAIL_TRAINING]) != 0: return false
	if (int(det[DETAIL_RUN_SEED]) & 0xFFFFFFFF) == (int(info.get("run_seed", -1)) & 0xFFFFFFFF): return false
	var id := id_from_details(det)
	return not is_hidden(str(int(e.steam_id))) and not _refused.has(int(e.ugc_handle)) and not id in info.get("taken", []) and not _ready_ones.any(func(r): return r.id == id)

# downloads one entry's file and plays its run again. The Echo, or null
func _proved(e: Dictionary):
	name_for(str(int(e.steam_id)))   # Steam may have to ask for it: it is there by the time the proof is done
	var file = unpack(await service.fetch_ugc(int(e.ugc_handle)))
	if file == null and not _online(): return null
	var det: Array = e.details
	var proof = load("res://godot/steam/echo_proof.gd").new(file, {"strength": int(e.score), "floor": int(det[DETAIL_FLOOR]),
		"run_seed": int(det[DETAIL_RUN_SEED]) & 0xFFFFFFFF, "node_id": int(det[DETAIL_NODE])})
	while wait.is_valid() and wait.call() or not proof.step(SLICE): await service.get_tree().process_frame
	if proof.echo == null:
		last_why = "refused an Echo: " + proof.why
		_refused[int(e.ugc_handle)] = true
		return null
	var owner := str(int(e.steam_id))
	if is_hidden(owner): return null   # reported meanwhile
	proof.echo.owner = owner
	proof.echo.name = name_for(owner)
	proof.echo.at = int(det[DETAIL_DAY]) * 86400000
	return proof.echo

# ---------- names ----------
# the name of the player with this Steam ID (a text, as Echoes keep it), fit to show; NOBODY while Steam doesn't know it
func name_for(owner: String) -> String:
	return clean_name(service.name_of(int(owner))) if _online() else NOBODY

# a Steam name as one plain line: nothing that breaks a line, turns the writing round, or piles marks up over the rows above and below
static func clean_name(s: String) -> String:
	var out := ""
	var letters := 0
	var marks := 0
	var seen := false     # something in it can be seen
	for i in s.length():
		var c := s.unicode_at(i)
		if c < 32 or c >= 0x7f and c < 0xa0 or c == 0x2028 or c == 0x2029: c = 32
		if c in [0xad, 0x200b, 0x200e, 0x200f, 0x061c, 0xfeff] or c >= 0x202a and c <= 0x202e or c >= 0x2060 and c <= 0x206f \
				or c >= 0xd800 and c <= 0xdfff or c >= 0xfff0 and c <= 0xfffc or c >= 0xe0000 and c <= 0xe0fff: continue
		if _is_mark(c):
			marks += 1
			if marks > 2: continue
		else: marks = 0
		if c == 32 and out.ends_with(" "): continue
		letters += 1
		if letters > NAME_LETTERS: break
		if not seen: seen = not _is_mark(c) and not _is_blank(c)
		out += char(c)
	return out.strip_edges() if seen else NOBODY

static func _is_mark(c: int) -> bool:
	return c >= 0x300 and c <= 0x36f or c >= 0x483 and c <= 0x489 or c >= 0x591 and c <= 0x5bd or c >= 0x610 and c <= 0x61a or c >= 0x64b and c <= 0x65f \
		or c >= 0xe34 and c <= 0xe3a or c >= 0xe47 and c <= 0xe4e or c >= 0x1ab0 and c <= 0x1aff or c >= 0x1dc0 and c <= 0x1dff \
		or c >= 0x20d0 and c <= 0x20ff or c >= 0xfe00 and c <= 0xfe0f or c >= 0xfe20 and c <= 0xfe2f

# letters that show nothing, which people use for a name that looks empty
static func _is_blank(c: int) -> bool:
	return c in [32, 0xa0, 0x115f, 0x1160, 0x1680, 0x17b4, 0x17b5, 0x180e, 0x200c, 0x200d, 0x202f, 0x205f, 0x2800, 0x3000, 0x3164, 0xffa0] or c >= 0x2000 and c <= 0x200a

# ---------- Report ----------
# Hides every Echo of this player on this device, for good. Nothing is sent: Steam has no way to report a leaderboard entry from a game, and
# we have no server (README.md)
func hide_player(owner: String) -> void:
	if owner == "" or is_hidden(owner): return
	_hidden.append(owner)
	_ready_ones = _ready_ones.filter(func(e): return e.owner != owner)
	_write(_hidden_path(), JSON.stringify(_hidden))

func is_hidden(owner: String) -> bool:
	if _hidden == null:
		var v = JSON.parse_string(FileAccess.get_file_as_string(_hidden_path())) if FileAccess.file_exists(_hidden_path()) else null
		_hidden = v if typeof(v) == TYPE_ARRAY else []
	return owner in _hidden

# entries near the player's own, plus the top of the board when that finds few
func _entries(board: String) -> Array:
	var handle: int = await service.find_leaderboard(board, false)
	if handle == 0:
		return []
	var list: Array = await service.download_around_user(handle, -AROUND_USER, AROUND_USER)
	if list.size() < 2 * AROUND_USER:
		var seen := {}
		for e in list:
			seen[int(e.steam_id)] = true
		for e in await service.download_range(handle, 1, GLOBAL_RANGE):
			if not seen.has(int(e.steam_id)):
				list.append(e)
	return list

# ---------- small helpers ----------
func _load_queue() -> void:
	var p := _queue_path()
	if FileAccess.file_exists(p):
		var v = JSON.parse_string(FileAccess.get_file_as_string(p))
		if typeof(v) == TYPE_DICTIONARY:
			_queue = v.get("queue", [])
			_times = v.get("times", [])

func _save_queue() -> void:
	_write(_queue_path(), JSON.stringify({"queue": _queue, "times": _times}))

static func _write(path: String, text: String) -> void:
	DirAccess.make_dir_recursive_absolute(path.get_base_dir())
	var f := FileAccess.open(path, FileAccess.WRITE)
	if f != null:
		f.store_string(text)

static func _copy(v):
	if typeof(v) == TYPE_DICTIONARY or typeof(v) == TYPE_ARRAY:
		return v.duplicate(true)
	return v

static func base36(n: int) -> String:
	if n == 0:
		return "0"
	var digits := "0123456789abcdefghijklmnopqrstuvwxyz"
	var s := ""
	while n > 0:
		s = digits[n % 36] + s
		n = n / 36
	return s

static func _to_i32(n: int) -> int:
	n &= 0xFFFFFFFF
	return n - 0x100000000 if n >= 0x80000000 else n
