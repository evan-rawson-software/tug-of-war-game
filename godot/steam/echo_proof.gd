# The proof of an Echo from another player. Its file says nothing about what the Echo is: only the seed of a run and what the player
# chose in it (godot/run/journal.gd). This plays that run again by the game's own rules, purchase by purchase and battle by battle, and makes
# the Echo from what comes out: its deck, rolls, relics, tower, commander, bases and strength. So a file can't claim anything.
#
# What it has to take on trust: whether the player won a battle against an Echo earlier in the run ("met"), since that Echo isn't in the
# file. It is worth no more than fighting a usual enemy again and again until it is won, which nobody can see either.
#
# clean() goes first: a file with anything unknown, of the wrong kind or too long is refused before any of it is used.
# The work is done in slices, so that the game never waits: call step(usec) every frame until it is true. Then `echo` is the Echo,
# or null and `why` says what was wrong.
extends RefCounted

const GD := preload("res://godot/sim/game_data.gd")
const Sim := preload("res://godot/sim/sim.gd")
const Run := preload("res://godot/run/run.gd")
const Coop := preload("res://godot/run/coop.gd")
const Store := preload("res://godot/steam/echo_store.gd")

const MAX_STEPS := 400        # an honest run has 40 to 90
const MAX_ACTS := 1500        # in one battle; an honest one has 20 to 150
const MAX_WORK := 60_000_000  # microseconds of work in all; an honest run takes 2 to 8 seconds
const MAX_SEED := 1000000000  # main.gd new_run
const KEEP := ["seed", "tier", "leader", "steps", "v"]

# what each step holds after its name: i a whole number, k one of your buildings, s one of these words, - nothing more, ? before
# one that may be left out
static func _shapes() -> Dictionary:
	return {
		"pick": [["relic", "building", "prize"], "i", "?k"], "skip": [], "shopBuy": ["i", "?k"], "shopSell": ["k"], "shopReroll": [],
		"shopRetune": ["i", "k", GD.ELEMENTS], "eventChoose": ["choice"], "upgradeNode": ["k"], "campChoose": [["life", "upgrade", "shop"], "?k"],
		"leave": [], "go": ["i"], "fight": ["acts", "?id"], "met": ["bool", "?k"], "left": ["?k"],
	}
static func _act_shapes() -> Dictionary:
	return {
		"place": ["id", "i", "i", "i", "?i"], "lane": ["i", "i"], "sell": ["i"], "lift": ["i"], "put": ["i", "i", "i", "i"], "upgrade": ["i", ["A", "B"]],
		"path": ["i", ["A", "B"]], "mine": [], "tower": [], "element": [GD.ELEMENTS], "faction": [GD.FACTIONS], "tame": ["i"], "aim": ["n", "n"],
	}

var echo = null
var why := ""
var worked := 0            # microseconds of work so far
var _file: Dictionary
var _claims: Dictionary
var _run: Dictionary
var _i := 0
var _st = null             # the battle being fought
var _acts: Array
var _a := 0
var _rec: Dictionary
var _over := false

# claims: what the leaderboard says of this Echo, {strength, floor, run_seed, node_id}; each one there must be true
func _init(file, claims := {}) -> void:
	GD.ensure()
	_claims = claims
	var f = clean(file)
	if f == null: _end("not an Echo file")
	else: _file = f

static func prove(file, claims := {}) -> RefCounted:
	var p = new(file, claims)
	while not p.step(1_000_000): pass
	return p

func _end(reason: String) -> void:
	why = reason
	_over = true
	_st = null

# ---------- the file ----------
# the same file with whole numbers as such (JSON makes every number a float), or null when there is anything in it that doesn't belong
static func clean(v):
	if typeof(v) != TYPE_DICTIONARY or v.size() != KEEP.size() or not v.has_all(KEEP) or v.v != Store.rules_version() or typeof(v.steps) != TYPE_ARRAY: return null
	if not _whole(v.seed, 0, MAX_SEED - 1) or not _whole(v.tier, 0, Run.TIERS().size()): return null
	if v.leader != null and (typeof(v.leader) != TYPE_STRING or GD.commander(v.leader) == null): return null
	if v.steps.is_empty() or v.steps.size() > MAX_STEPS: return null
	var steps := []
	var shapes := _shapes()
	for s in v.steps:
		var x = _shaped(s, shapes)
		if x == null: return null
		steps.append(x)
	return {"v": v.v, "seed": int(v.seed), "tier": int(v.tier), "leader": v.leader, "steps": steps}

static func _whole(x, least: int, most: int) -> bool:
	return (typeof(x) == TYPE_INT or typeof(x) == TYPE_FLOAT) and x >= least and x <= most and float(x) == floorf(float(x))

static func _text(x, most: int) -> bool:
	return typeof(x) == TYPE_STRING and x.length() <= most

static func _shaped(s, shapes: Dictionary):
	if typeof(s) != TYPE_ARRAY or s.is_empty() or typeof(s[0]) != TYPE_STRING or not shapes.has(s[0]): return null
	var want: Array = shapes[s[0]]
	if s.size() > want.size() + 1: return null
	var out := [s[0]]
	for i in want.size():
		var kind = want[i]
		var free: bool = typeof(kind) == TYPE_STRING and kind[0] == "?" or s[0] == "upgrade" and i == 1
		if i + 1 >= s.size():
			if free: break
			return null
		if s[i + 1] == null and free:
			out.append(null)
			continue
		var x = _value(s[i + 1], kind.trim_prefix("?") if typeof(kind) == TYPE_STRING else kind)
		if x == null: return null
		out.append(x)
	return out

static func _value(x, kind):
	if typeof(kind) == TYPE_ARRAY: return x if typeof(x) == TYPE_STRING and kind.has(x) else null
	match kind:
		"i": return int(x) if _whole(x, -1, 9999) else null
		"n": return int(x) if _whole(x, 0, 999999) else null   # a unit's number, or a tick of the battle
		"k": return x if _text(x, 6) and x.begins_with("k") else null
		"id": return x if _text(x, 80) else null
		"bool": return x if typeof(x) == TYPE_BOOL else null
		"choice":   # an event's: a building or "yes", and maybe a tag or the buildings sworn in
			if typeof(x) != TYPE_DICTIONARY or not _text(x.get("key"), 6): return null
			var out := {"key": x.key}
			for k in x:
				if k == "tag" and _text(x.tag, 20): out.tag = x.tag
				elif k == "keys" and typeof(x.keys) == TYPE_ARRAY and x.keys.size() <= 9 and x.keys.all(func(e): return _text(e, 6)): out.keys = x.keys
				elif k != "key": return null
			return out
		"acts":     # [[round, what, ...], ...], round after round
			if typeof(x) != TYPE_ARRAY or x.size() > MAX_ACTS: return null
			var shapes := _act_shapes()
			var out := []
			var last := 1
			for a in x:
				if typeof(a) != TYPE_ARRAY or a.size() < 2 or not _whole(a[0], last, int(GD.CFG.lastRound)): return null
				last = int(a[0])
				var y = _shaped(a.slice(1), shapes)
				if y == null: return null
				out.append([last] + y)
			return out
	return null

# ---------- the run, played again ----------
# goes on for about this many microseconds; true once it is over
func step(usec: int) -> bool:
	var from := Time.get_ticks_usec()
	while not _over:
		if _st == null: _choice()
		elif _st.phase == "build": _build()
		elif _st.phase == "combat": _fight()
		else: _settle()
		var now := Time.get_ticks_usec() - from
		if worked + now > MAX_WORK: _end("too much work")
		if now >= usec: break
	worked += Time.get_ticks_usec() - from
	return _over

func _choice() -> void:
	if _run.is_empty():
		_run = Run.newRun(_file.seed, _file.tier, _file.leader)
		return
	var s: Array = _file.steps[_i]
	var last: bool = _i == _file.steps.size() - 1
	if last and s[0] != "fight": return _end("no battle at its end")
	_i += 1
	match s[0]:
		"go":
			if not Run.travel(_run, s[1]): _end("step %d: can't go there" % _i)
		"fight": _start(s, last)
		"met", "left": _believe(s)
		_:
			if not Coop.run_action(_run, s[0], s.slice(1)): _end("step %d: can't %s" % [_i, s[0]])

func _keys() -> Array:
	return _run.pool.map(func(e): return e.key)

func _start(s: Array, last: bool) -> void:
	var n = Run.node(_run, _run.at)
	if s.size() > 2 and s[2] != null:   # the last battle was against one of the game's own Echoes
		var ec = Store.training().filter(func(e): return e.id == s[2])
		if not last or ec.is_empty() or not _echo_stop(n) or not Store.fits(ec[0], int(n.floor), Store.strength(_run)): return _end("step %d: no such Echo there" % _i)
		n.echo = Store.for_node(ec[0])
	var setup = Run.battleSetup(_run, _keys())
	if setup == null: return _end("step %d: no battle there" % _i)
	if last:
		if not Store.shares(_run, n): return _end("a battle under a twist or a dare")
		var claim := {"strength": Store.strength(_run), "floor": int(n.floor), "run_seed": int(_run.seed), "node_id": int(n.id)}
		for k in _claims:
			if claim[k] != _claims[k]: return _end("its %s is %d, not %d" % [k, claim[k], _claims[k]])
		_rec = Store.begin(claim.merged({"type": n.type, "tier": setup.enemy.get("tier"), "name": "", "at": 0}), setup)
	_acts = s[1]
	_a = 0
	_st = Sim.newBattle(setup.playerIds, setup.enemy, setup.opts)

func _build() -> void:
	while _a < _acts.size() and _acts[_a][0] == _st.round and _acts[_a][1] != "aim":
		if not Store._do_act(_st, _acts[_a]): return _end("step %d: an action refused in round %d" % [_i, _st.round])
		_a += 1
	if not Sim.startRound(_st): _end("step %d: round %d can't start" % [_i, _st.round])

func _fight() -> void:
	while _a < _acts.size() and Store._aims(_acts[_a], _st):
		if not Sim.aimTower(_st, 0, _acts[_a][2]): return _end("step %d: a target refused in round %d" % [_i, _st.round])
		_a += 1
	Sim.tick(_st, float(GD.CFG.dt))

func _settle() -> void:
	if _a < _acts.size(): return _end("step %d: actions after the battle" % _i)
	var won: bool = _st.winner != null and int(_st.winner) == 0
	if _i == _file.steps.size():
		if _rec.rounds[-1].b.is_empty(): return _end("nothing was built")
		echo = Store.finish(_rec, won)
		return _end("")
	Run.finishBattle(_run, won, _st.sides[0])
	_st = null

# an Echo may stand on the usual battle stops after the first floor, unless a dare waits there (main.gd assign_echoes)
func _echo_stop(n) -> bool:
	return n != null and Store.can_meet(_run, n)

# a battle whose end is taken on trust: one against an Echo, or one the player left (a loss)
func _believe(s: Array) -> void:
	var n = Run.node(_run, _run.at)
	var won: bool = s[0] == "met" and s[1]
	var key = s[2 if s[0] == "met" else 1] if s.size() > (2 if s[0] == "met" else 1) else null
	if s[0] == "met" and not _echo_stop(n) or Run.battleSetup(_run, _keys()) == null: return _end("step %d: no battle there" % _i)
	var could := Run.canTire(_run, n)
	Run.finishBattle(_run, won, null)
	if key != null:
		if not could.has(key): return _end("step %d: that building can't be worn out" % _i)
		_run.resting = key
