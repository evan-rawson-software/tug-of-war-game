# Echoes: recording, the replay check, the local pool and sharing through Steam. An Echo is one player's side of one run battle,
# saved round by round. On a normal battle stop you may fight an Echo instead of the AI: each round its base becomes the base that
# player really had that round (Evan: "Rebuild their real base"). Every number marked placeholder is not a design decision.
#
# Through Steam (no server of our own): one leaderboard per rules version and floor, named
# "echo-v<rules>-floor<NN>". The player's entry holds the Echo's strength as its score, a few detail ints
# (DETAIL_* below) and the Echo itself as a shared Remote Storage file attached to the entry.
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
const SIM_VERSION := 16
const CFG := {
	# matching steps (placeholders): floors apart, and the strength gap as a share of your strength
	"steps": [{"floors": 0, "gap": 0.15}, {"floors": 0, "gap": 0.30}, {"floors": 1, "gap": 0.15}],
	"maxBrought": 60,   # more copies than any inventory holds: a bound on Echoes from elsewhere
	"pickFrom": 5,      # placeholder: picks at random among this many of the newest matches
	"keepOwn": 60,      # placeholder: your own Echoes kept on this device
	"rarity": {"Bronze": 1, "Silver": 2, "Gold": 3},   # placeholder strength formula
}
const FORMAT := 1                 # bump when the meaning of the detail ints or the file packing changes
const MAX_FILE_BYTES := 64 * 1024 # a packed Echo is a few KB; anything bigger is refused
const MAX_JSON_BYTES := 1024 * 1024
const UPLOAD_LIMIT := 10          # uploads allowed per UPLOAD_WINDOW_S (Steam rate-limits leaderboard writes)
const UPLOAD_WINDOW_S := 600
const AROUND_USER := 25           # entries fetched on each side of the player's own
const GLOBAL_RANGE := 100         # entries fetched by rank when the player has no entry or nothing matched
const TRIES_PER_STEP := 3         # Echo files downloaded and checked per matching step before moving on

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
# run: {pool = [{id, head}], relics = [], tower = {bought}, lives}
static func strength(run: Dictionary) -> int:
	GD.ensure()
	var s := 0
	var rarity: Dictionary = CFG.rarity
	for e in run.get("pool", []):
		var b = GD.DEF.get(e.get("id", ""))
		if b != null:
			s += int(rarity.get(b.get("rarity", ""), 1))
		s += int(e.get("head", 0))
	return s + run.get("relics", []).size() + int(run.get("tower", {}).get("bought", 0)) + int(run.get("lives", 0))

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

# ---------- the check: replay the Echo's own battle; same actions, bases and result ----------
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
		while i < ec.acts.size() and typeof(ec.acts[i]) == TYPE_ARRAY and ec.acts[i].size() >= 2 and int(ec.acts[i][0]) == st.round:
			if not _do_act(st, ec.acts[i]):
				return _bad("action refused in round %d" % st.round)
			i += 1
		if not same(Sim.snapshot(st.sides[0]), ec.rounds[r]):
			return _bad("base differs in round %d" % st.round)
		Sim.startRound(st)
		var g := 0
		while st.phase == "combat":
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
	return "%x" % h[0]

# ---------- an Echo as the foe of a battle (the parts a battle stop keeps) ----------
static func for_node(ec: Dictionary) -> Dictionary:
	var out := {}
	for k in ["id", "name", "training", "floor", "strength", "playerIds", "factions", "elements", "tagBonus", "rules", "tower", "rounds", "result"]:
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
	var me := maxf(1.0, float(info.get("strength", 1)))
	var v := rules_version()
	var taken: Array = info.get("taken", [])
	var run_seed := int(info.get("run_seed", -1)) & 0xFFFFFFFF
	var ok := list.filter(func(e): return e != null and e.get("v") == v and e.get("result") != null \
		and (int(e.get("runSeed", -2)) & 0xFFFFFFFF) != run_seed and not (e.get("id") in taken))
	var rng := RandomNumberGenerator.new()
	rng.seed = int(info.get("seed", 1))
	for step in CFG.steps:
		var c := ok.filter(func(e): return absi(int(e.floor) - int(info.get("floor", 0))) <= int(step.floors) \
			and absf(float(e.strength) - me) <= float(step.gap) * me)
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
	var bytes := pack(rec)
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

# Finds an Echo for a normal battle node: info = {floor, strength, run_seed, taken, seed}.
# Online: the boards of nearby floors through Steam, then the local pool. Offline: the local pool.
# Every Echo from Steam is replayed (check) before it is returned. null means: fight the enemy AI.
func find_echo(info: Dictionary):
	if not on: return null
	if _online():
		var ec = await _find_online(info)
		if ec != null:
			return ec
	var local = match_echo(info, pool())
	last_why = "local pool" if local != null else "no Echo: enemy AI"
	return local

func _find_online(info: Dictionary):
	var me := maxf(1.0, float(info.get("strength", 1)))
	var my_id: int = service.get_player_id()
	var taken: Array = info.get("taken", [])
	var run_seed := int(info.get("run_seed", -1)) & 0xFFFFFFFF
	var rng := RandomNumberGenerator.new()
	rng.seed = int(info.get("seed", 1))
	var cache := {}   # floor -> entries
	for step in CFG.steps:
		var cands := []
		var floors := [int(info.get("floor", 0))]
		for k in range(1, int(step.floors) + 1):
			floors.append(int(info.floor) + k)
			floors.append(int(info.floor) - k)
		for f in floors:
			if f < 0:
				continue
			if not cache.has(f):
				cache[f] = await _entries(board_name(f))
			for e in cache[f]:
				var det: Array = e.details
				if int(e.steam_id) == my_id or int(e.ugc_handle) == 0 or det.size() < DETAIL_COUNT or int(det[DETAIL_FORMAT]) != FORMAT:
					continue
				if (int(det[DETAIL_RUN_SEED]) & 0xFFFFFFFF) == run_seed or id_from_details(det) in taken:
					continue
				if absf(float(e.score) - me) > float(step.gap) * me:
					continue
				cands.append(e)
		cands.sort_custom(func(x, y): return int(x.details[DETAIL_DAY]) > int(y.details[DETAIL_DAY]))
		cands = cands.slice(0, int(CFG.pickFrom))
		var tries := 0
		while not cands.is_empty() and tries < TRIES_PER_STEP:
			var e = cands.pop_at(rng.randi_range(0, cands.size() - 1))
			tries += 1
			var ec = unpack(await service.fetch_ugc(int(e.ugc_handle)))
			if ec == null or ec.get("id") in taken:
				continue
			var ok := check(ec)
			if ok.ok:
				last_why = "Steam board " + board_name(int(ec.floor))
				return ec
			last_why = "refused an Echo: " + ok.why
	return null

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
