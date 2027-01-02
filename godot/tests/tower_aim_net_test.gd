# Picking what your shots of the shared tower go for, between copies of the game in one process whose messages take their time, each a different one:
# every copy gives every target at the same tick; a guest never runs past what the host has told it of; its fight still runs smoothly at
# x1, x2 and x4 with uneven frames and an uneven connection; picks at enemies that have just fallen, as a round ends and while the game is paused;
# a player who comes back in the middle of a fight; and one the game plays for, whose target goes back to the nearest.
# Built on by tame_net_test.gd and wave_net_test.gd.
# The same between separate programs over the network, in whole runs, saved and resumed ones too: godot/tests/coop_net_test.gd.
#   godot --headless --path . -s godot/tests/tower_aim_net_test.gd
extends "res://godot/tests/test.gd"

const Session := preload("res://godot/net/coop_session.gd")
const Coop := preload("res://godot/run/coop.gd")
const Room := preload("res://godot/net/net_room.gd")
const IDS := ["h_fire", "o_earth", "u_frost", "e_earth"]
const FRAME := 1 / 60.0

class Ctl extends "res://godot/battle_ui/battle_controller.gd":
	var aims := []      # [tick, side, enemy] as given on this copy
	var tames := []     # Fenja's: [round, side, cage]
	var waves := []     # Oren's: [round, tick, side]
	var fell := 0       # picks at an enemy that was no longer there
	func apply_net(si: int, a: String, args: Array) -> bool:
		var done := super(si, a, args)
		if a == "aim":
			if done: aims.append([int(st.tickN), si, int(args[0])])
			else: fell += 1
		if a == "wave" and done: waves.append([int(st.round), int(st.tickN), si])
		if a == "tame" and done: tames.append([int(st.round), si, int(args[0])])
		return done

class Copy extends Session:
	func _changed() -> void: pass   # no run around these battles

class Wire extends Room:
	var copies: Array
	var line := []      # [when it arrives, to, message]
	var now := 0.0
	var last := {}
	var way := [0.05, 0.05]   # seconds at least, and up to this much more
	var r := RandomNumberGenerator.new()
	func all(m: Dictionary) -> void:
		for p in range(1, copies.size()): to(p, m)
	func to(p: int, m: Dictionary) -> void:   # in order, as the network has it
		last[p] = maxf(last.get(p, 0.0), now + way[0] + r.randf() * way[1])
		line.append([last[p], p, m.duplicate(true)])
	func send(m: Dictionary) -> void: to(0, m)
	func loading(_p := -1) -> void: pass

var l := []
var ids := IDS        # what everyone builds, and by which rules
var rules := {}
var more := {}   # more of each player's battle options
var rnd := RandomNumberGenerator.new()
var stops := []       # guest: frames of a running fight in which nothing moved
var ran := []         # and all of them
var fastest := 0.0
var past := 0         # guest: ticks run beyond the host's

func _team(n: int, way := [0.05, 0.05], foe := 7) -> void:
	l = []
	rnd.seed = n * 101 + int(way[1] * 1000)
	var names := ["A", "B", "C", "D"].slice(0, n)
	var nobody := names.map(func(_i): return false)
	var setup := {"playerIds": ids, "enemy": Sim.rollEnemy(foe), "opts": {"player": {"gold": 15000, "rules": rules}.merged(more), "coop": range(n - 1).map(func(i): return {"ids": ids, "enemy": Sim.rollEnemy(31 + i), "player": {"gold": 15000, "rules": rules}.merged(more), "foe": {}})}}
	for p in n:
		var x = _copy(p, names, way)
		x.battle = x._new_battle(1, nobody)
		if p == 0:
			x.coop = Coop.newCoop(5, names, names.map(func(_i): return null), false)
			x.coop.phase = "battle"
			x.speed_votes = names.map(func(_i): return 1)
			x.pv = names.map(func(_i): return 0)
			x.battle.setup = setup
		x.battle_started.connect(_opens.bind(x))
		var c := Ctl.new(); c.me = 2 * p
		c.start(setup.duplicate(true))
		x.attach(c); l.append(x)
	stops = names.map(func(_i): return 0); ran = stops.duplicate(); fastest = 0.0; past = 0

func _copy(p: int, names: Array, way: Array) -> Node:
	var x = Copy.new()
	x.is_host = p == 0; x.me = p; x.started = true
	x.view = {"coop": {"names": names}}
	var w := Wire.new(); w.copies = l; w.r.seed = p + 5; w.way = way; x.room = w
	return x

func _free_all() -> void:
	for x in l:
		if x.battle.get("ctl") != null: x.battle.ctl.net = null
		x.room.free(); x.room = null; x.free()
	l = []

# the way back into the battle, as main.gd does it
func _opens(setup: Dictionary, info: Dictionary, x) -> void:
	var c := Ctl.new(); c.me = 2 * int(info.p)
	root.add_child(x)   # catch_up waits for frames
	var state: Dictionary = await x.catch_up(setup, c)
	root.remove_child(x)
	var d := Ctl.new(); d.me = c.me
	d.start(setup); d.adopt(state); d.aims = c.aims; d.tames = c.tames; d.waves = c.waves
	x.attach(d)

func ctl(p: int) -> Ctl: return l[p].battle.ctl

func _go(sec: float, each := Callable()) -> void:
	for i in roundi(sec / FRAME):
		for x in l:
			x.room.now += FRAME
			while x.room.line.size() and x.room.line[0][0] <= x.room.now:
				var m: Array = x.room.line.pop_front()
				l[m[1]]._on_message(x.me, m[2])
		for p in l.size():
			var x = l[p]
			if x.battle.get("ctl") == null or x.battle.ctl.net == null: continue   # not there, or still catching up
			var dt := FRAME * rnd.randf_range(0.5, 1.5)   # no two computers draw alike
			x._process(dt)
			var st: Dictionary = x.battle.ctl.st
			var was: float = st.tickN + x.battle.ctl.acc / 0.05
			var pace: float = x.battle_pace()
			var fighting: bool = st.phase == "combat"
			x.battle.ctl.advance(dt)
			if p and fighting and st.phase == "combat" and pace > 0.0 and x.battle.clear_on:
				ran[p] += 1
				if st.tickN + x.battle.ctl.acc / 0.05 <= was + 1e-6: stops[p] += 1
				fastest = maxf(fastest, pace / x.team_speed)
			if p and st.tickN > ctl(0).st.tickN: past += 1
		if each.is_valid(): each.call()

func _all(what: Callable) -> bool: return l.all(func(x): return what.call(x.battle.ctl.st))
func _until(what: Callable, sec: float, each := Callable()) -> bool:
	for i in roundi(sec / 0.1):
		if _all(what): return true
		_go(0.1, each)
	return _all(what)

func _build() -> void:
	for x in l:
		var c = x.battle.ctl
		for k in 3:
			if c.loadout_ids().is_empty(): break
			c.pick_card(c.loadout_ids()[0])
			var ok_: Dictionary = c.ok_cells()
			if ok_.size(): var a: Vector2i = ok_.keys()[0]; c.place_at(c.anchor_for(a.x, a.y))
			c.deselect()
			_go(0.3)

func _start() -> bool:
	for x in l: if not x.battle_is_ready(): x.battle.ctl.start_round()
	return _until(func(st): return st.phase == "combat", 3.0)

# somebody picks: anyone alive on their own screen
func _picks(k := 0.05) -> void:
	for x in l:
		var c = x.battle.get("ctl")
		if c == null or c.net == null or c.st.phase != "combat" or rnd.randf() > k: continue
		var there: Array = c.st.bySide[1].filter(func(e): return not e.dead)
		if there.size(): c.aim_at(there[rnd.randi() % there.size()].id if rnd.randf() < 0.9 else 0)

func _in_step(at: String) -> void:
	ok(l[0].desyncs == 0 and l.all(func(x): return x.battle_hashes == l[0].battle_hashes), "%s: every copy fought the same fights: %d, %s" % [at, l[0].desyncs, l.map(func(x): return x.battle_hashes)])
	ok(range(1, l.size()).all(func(p): return ctl(p).aims == ctl(0).aims), "%s: the same targets at the same ticks: %s" % [at, l.map(func(x): return x.battle.ctl.aims.size())])
	ok(l.all(func(x): return x.battle.ctl.tames == ctl(0).tames), "%s: the same enemies tamed: %s" % [at, l.map(func(x): return x.battle.ctl.tames)])
	ok(l.all(func(x): return x.battle.ctl.waves == ctl(0).waves), "%s: the same waves at the same ticks: %s" % [at, l.map(func(x): return x.battle.ctl.waves)])
	ok(l.all(func(x): return not x.battle.ctl._wave_sent), "%s: every wave was answered" % at)
	ok(past == 0, "%s: no guest ran past the host (%d)" % [at, past])
	ok(l.all(func(x): return x.battle.ctl._aim_sent == -1), "%s: every pick was answered: %s" % [at, l.map(func(x): return x.battle.ctl._aim_sent)])

func run() -> bool:
	for x in [[2, 1], [2, 4], [4, 2]]: _fights(x[0], x[1])
	_one_each()
	_too_late()
	_paused()
	await _comes_back()
	_played_for()
	return true

# three rounds full of picks
func _fights(n: int, v: int) -> void:
	var at := "%d players at x%d" % [n, v]
	_team(n)
	for x in l: x.battle.ctl.set_speed(v)
	_go(0.5)
	for r in range(1, 4):
		_build()
		ok(_start(), "%s: round %d starts" % [at, r])
		ok(_until(func(st): return st.phase == "build" and st.round == r + 1, 40.0, _picks), "%s: and ends" % at)
		_go(0.5)
	_in_step(at)
	ok(ctl(0).aims.size() > 30 / v, "%s: picks: %d" % [at, ctl(0).aims.size()])
	for p in range(1, n):
		ok(ran[p] > 100 and stops[p] <= ran[p] * 0.01, "%s: player %d's fight stood still in %d of %d frames" % [at, p, stops[p], ran[p]])
	ok(fastest <= 1.3, "%s: nobody hurried (x%.2f)" % [at, fastest])
	print("%s: %d targets, %d late ones, frames that stood still: %s of %s, at most %.0f%% faster" % [at, ctl(0).aims.size(), ctl(0).fell, stops.slice(1), ran.slice(1), (fastest - 1) * 100])
	_free_all()

# each their own target at the same time, and only their own
func _one_each() -> void:
	_team(4)
	_build(); _start()
	_until(func(st): return st.bySide[1].filter(func(e): return Sim.towerSees(e)).size() >= 4, 10.0)
	var ids: Array = ctl(3).st.bySide[1].filter(func(e): return Sim.towerSees(e)).slice(0, 4).map(func(e): return e.id)
	for p in 4: ok(ctl(p).aim_at(ids[p]) and ctl(p).aim_id() == ids[p], "player %d's pick shows at once" % p)
	_go(0.8)
	ok(l.all(func(x): return range(4).all(func(p): return x.battle.ctl.st.sides[2 * p].aim == ids[p])), "four targets at once, on every copy")
	ctl(2).aim_at(0)
	_go(0.8)
	ok(l.all(func(x): return x.battle.ctl.st.sides[4].aim == 0 and x.battle.ctl.st.sides[6].aim == ids[3]), "one goes back to the nearest")
	_in_step("one each")
	_free_all()

# the round ends, or the enemy falls, while the pick is on its way
func _too_late() -> void:
	_team(2, [0.15, 0.1], 11)   # an enemy who still has units when the time is up
	_build(); _start()
	var e = ctl(0).st.bySide[1].filter(func(u): return Sim.towerSees(u))[0]
	ctl(1).aim_at(e.id)
	_go(1.0)
	ok(l.all(func(x): return x.battle.ctl.st.sides[2].aim == e.id), "a pick on its way arrives")
	ctl(1).net.battle_request("aim", [987654])   # nobody there
	ctl(1)._aim_sent = 987654
	_go(1.0)
	ok(ctl(1).aim_id() == e.id and ctl(1).hint == "", "a refused one is let go without a word: %d" % ctl(1).aim_id())
	_until(func(st): return st.t > Sim.C("roundTime") - 1.0 or st.phase != "combat", 40.0)
	var was: int = ctl(0).aims.size()
	for i in 400:   # one more every frame until the round is over for both
		_go(FRAME, _picks.bind(1.0))
		if _all(func(st): return st.phase == "build"): break
	_go(1.0)
	ok(_all(func(st): return st.phase == "build"), "the round is over")
	ok(ctl(0).aims.size() > was, "picks up to the last tick: %d" % (ctl(0).aims.size() - was))
	ok(not ctl(1).aim_at(e.id), "none between the rounds")
	l[1].room.send({"t": "bact", "b": 1, "r": 2, "a": "aim", "args": [e.id]})   # nor from a copy that thinks so
	for bad in [[], ["x"], [1.5], [1, 2], null]: l[1].room.send({"t": "bact", "b": 1, "r": 1, "a": "aim", "args": bad})
	_go(1.0)
	_build(); _start(); _go(3.0, _picks)
	for bad in [[], ["x"], [1.5], [1, 2], null]: l[1].room.send({"t": "bact", "b": 1, "r": 2, "a": "aim", "args": bad})
	l[1].room.send({"t": "bact", "b": 1, "r": 2, "a": "upgradeMine", "args": []})   # a building action that comes after the round has begun
	_go(1.0)
	ok(ctl(0).st.phase == "combat" and ctl(1).hint != "" and l[0].battle.reqs.is_empty(), "a late building action is refused at once")
	_until(func(st): return st.phase == "build" and st.round == 3, 40.0)
	_go(0.5)
	ok(ctl(1).hint == "", "and not once more in the next build phase: %s" % ctl(1).hint)
	_in_step("too late")
	_free_all()

# a pick while everyone waits counts when the fight goes on
func _paused() -> void:
	_team(3)
	_build(); _start(); _go(3.0, _picks)
	l[0]._miss(2, "lost")
	_go(1.0)
	var t: Array = l.map(func(x): return x.battle.ctl.st.tickN)
	ok(l[0].held() and l[1].held(), "the fight waits")
	var e = ctl(1).st.bySide[1].filter(func(u): return Sim.towerSees(u))
	if e.size(): ctl(1).aim_at(e[-1].id)
	_go(1.0)
	ok(t == l.map(func(x): return x.battle.ctl.st.tickN), "and stands still: %s" % [t])
	l[0]._caught(2)
	ok(_until(func(st): return st.phase == "build", 40.0, _picks), "it goes on")
	_go(0.5)
	_in_step("paused")
	_free_all()

# gone in the middle of a fight and back in it: their copy plays it through with every target at its tick
func _comes_back() -> void:
	for how in ["waits", "goes on"]:
		_team(2)
		_build(); _start(); _until(func(st): return st.phase == "build", 40.0, _picks)
		_build(); _start(); _go(5.0, _picks)
		var before: int = ctl(0).aims.size()
		var gone = l[1]
		l[0]._miss(1, "lost")
		if how == "goes on": l[0].agree(true)
		l[1] = _copy(1, ["A", "B"], [0.05, 0.05]); l[1].battle_started.connect(_opens.bind(l[1])); l[1].room.copies = l
		l[0].room.line.clear()
		if how == "goes on":
			ok(not l[0].held(), "the game goes on without them")
			_go(2.0, func(): if rnd.randf() < 0.1: _picks(1.0))
		ok(ctl(0).st.phase == "combat", "it is still on")
		l[0]._on_returned(1)
		for i in 600:
			_go(FRAME, _picks)
			await process_frame
			if l[1].battle.get("ctl") != null and not l[1].battle.late and not l[0].held() and not l[0].battle.away[1]: break
		ok(ctl(1) != null and not l[1].battle.late and not l[0].battle.away[1], "back in the fight, the team %s" % how)
		ok(before > 5 and ctl(1).aims.slice(0, before) == ctl(0).aims.slice(0, before), "with the targets of before: %d" % before)
		ok(_until(func(st): return st.phase == "build", 40.0, _picks), "to its end")
		_go(0.5)
		l[0].battle_hashes = l[0].battle_hashes.slice(-l[1].battle_hashes.size())
		_in_step("back, the team %s" % how)
		if gone.battle.get("ctl") != null: gone.battle.ctl.net = null
		gone.room.free(); gone.free()
		_free_all()

# once the game plays for them, their shots go for the nearest again
func _played_for() -> void:
	_team(3)
	_build(); _start(); _go(3.0)
	var e = ctl(0).st.bySide[1].filter(func(u): return Sim.towerSees(u))[-1]
	for x in l: x.battle.ctl._unit(e.id).maxHp = 1e7; x.battle.ctl._unit(e.id).hp = 1e7   # it outlives the round
	for p in 3: ctl(p).aim_at(e.id)
	_go(1.0)
	l[0]._miss(2, "left"); l[0].agree(true); _go(0.5); l[1].agree(true); _go(0.5)
	ok(l[0].battle.away[2] and not l[0].held(), "the others go on")
	ok(_until(func(st): return st.phase == "build", 60.0), "to the end of the round")
	ok(l.all(func(x): return x.battle.ctl.st.sides.slice(0, 5).map(func(s): return s.aim) == [e.id, 0, e.id, 0, e.id]), "their target stands until then")
	for p in 2: ctl(p).start_round()
	_go(2.0)
	ok(l.all(func(x): return x.battle.ctl.st.phase == "combat" and x.battle.ctl.st.sides[4].aim == 0 and x.battle.ctl.st.sides[2].aim == e.id), "then it is the nearest again, and only for them")
	_until(func(st): return st.phase == "build" and st.round == 3, 60.0, _picks)
	_go(0.5)
	_in_step("played for")
	_free_all()
