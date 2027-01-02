# Fenja in co-op, between copies of the game as in tower_aim_net_test.gd: everyone tames, swaps and gives back in the same build phases, with
# messages on their way, and every copy has the same gold, the same cages and the same tamed units; a second press before the host's answer
# doesn't undo the first; what isn't there is refused; and a player who comes back, between two rounds or in a fight, has what the others have.
#   godot --headless --path . -s godot/tests/tame_net_test.gd
extends "res://godot/tests/tower_aim_net_test.gd"

func run() -> bool:
	ids = ["c_pen", "h_fire", "o_earth", "e_earth"]; rules = {"commander": "fenja"}
	more = {"land": range(64)}   # room for all four, so that they kill somebody in the first round
	for n in [2, 4]: _rounds(n)
	_refused()
	await _back_again()
	return true

func side_of(x, p: int): return x.battle.ctl.st.sides[2 * p]

# to the next build phase, everyone with something to tame
func _round_over() -> void:
	_build(); ok(_start(), "a round starts")
	ok(_until(func(st): return st.phase == "build", 40.0), "and ends")
	_go(0.5)

# the same, until everyone has somebody to tame
func _round_with_cages() -> void:
	for i in 4:
		_round_over()
		if range(l.size()).all(func(p): return ctl(p).can_tame()): return
	ok(false, "nobody to tame after four rounds")

func _cages(at: String) -> void:
	for p in l.size():
		var is_: Array = l.map(func(x): var s = side_of(x, p); return [s.gold, s.pet, s.cages.map(func(u): return [u.id, u.name, u.bounty, u.maxHp, u.kin.def.id if u.kin != null else ""])])
		ok(is_.all(func(y): return y == is_[0]), "%s: player %d has the same gold and cages everywhere: %s" % [at, p, is_])

func _rounds(n: int) -> void:
	var at := "%d players" % n
	_team(n)
	var fought := 0
	for r in 4:
		_round_over()
		_cages("%s, round %d" % [at, r + 2])
		for i in 6:   # all at once: tame, swap, give back
			for x in l:
				var c = x.battle.ctl
				if c.can_tame() and rnd.randf() < 0.6: c.tame(rnd.randi() % c.side().cages.size())
			_go(rnd.randf() * 0.3)
		_go(0.5)
		for p in n:
			var c = ctl(p)
			if c.can_tame() and c.side().pet < 0:   # two presses in a row are one
				var least: Array = c.tame_choices().filter(func(x): return not x.poor)
				if least.is_empty(): continue
				c.open_tower("tame"); c.tame(least[-1].i); if p: c.tame(least[-1].i)
				_go(0.6)
				ok(c.side().pet == least[-1].i and not c.picking_tame(), "%s: tamed, though player %d pressed twice" % [at, p])
		_cages("%s, tamed in round %d" % [at, r + 2])
		_start()
		# the host is a moment ahead, so an enemy left at the gate may have killed one of its units already
		var ids_: Array = l.map(func(x): return range(n).map(func(p): return Sim.tamedOf(x.battle.ctl.st, side_of(x, p)).map(func(u): return u.id)))
		var there: Array = ids_.map(func(y): return y.map(func(z): return z.size()))
		ok(ids_.all(func(y): return y == ids_[-1] or y == ids_[0] and range(n).all(func(p): return y[p].all(func(i): return i in ids_[-1][p]))),
			"%s: the same tamed units on every copy: %s" % [at, there])
		fought += there[-1].reduce(func(a, b): return a + b, 0)
		_until(func(st): return st.phase == "build", 40.0); _go(0.5)
	_in_step(at)
	ok(fought >= 2 * n and ctl(0).tames.size() > 5 * n, "%s: %d tamed units fought, %d times paid or given back" % [at, fought, ctl(0).tames.size()])
	_free_all()

func _refused() -> void:
	_team(2)
	_round_over()
	var c = ctl(1)
	ok(c.can_tame(), "the guest has somebody to tame")
	var was: Array = [c.side().gold, c.side().pet, l[0].battle.log.size()]
	var now := func(): return [ctl(0).st.sides[2].gold, ctl(0).st.sides[2].pet, l[0].battle.log.size()]
	c.net.battle_request("tame", [c.side().cages.size()]); _go(0.6)
	ok(now.call() == was and c.hint != "", "an enemy that isn't there: refused, and said")
	for bad in [[], ["x"], [0.0], [0, 1], [-1], null]: l[1].room.send({"t": "bact", "b": 1, "r": 2, "a": "tame", "args": bad})
	_go(0.6)
	ok(now.call() == was, "nor one that makes no sense")
	for x in l: x.battle.ctl.st.sides[2].gold = 0.0
	c.hint = ""; ok(not c.tame(0) and c.hint == "", "one too dear isn't asked for")
	_go(0.6)
	for x in l: x.battle.ctl.st.sides[2].gold = 500.0
	c.tame(0); _go(0.6)
	ok(now.call()[1] == 0 and c.side().pet == 0, "after all that it can still tame")
	_start()
	l[1].room.send({"t": "bact", "b": 1, "r": 2, "a": "tame", "args": [0]}); _go(0.6)
	ok(ctl(0).st.phase == "combat" and c.hint != "" and Sim.tamedOf(ctl(0).st, side_of(l[0], 1)).size() == Sim.tamedCome(side_of(l[0], 1)), "too late once the round has begun")
	_until(func(st): return st.phase == "build", 40.0); _go(0.5)
	_in_step("refused")
	_free_all()

# gone after everyone has tamed, still between the rounds or in the fight that follows
func _back_again() -> void:
	for when in ["build", "combat"]:
		_team(2)
		for r in 2:
			_round_with_cages()
			for p in 2: ctl(p).tame(0)
			_go(0.6)
			ok(ctl(0).side().pet == 0 and ctl(1).side().pet == 0, "both tame")
			if r == 0: _start(); _until(func(st): return st.phase == "build", 40.0); _go(0.5)
		for p in 2: if ctl(p).side().pet < 0: ctl(p).tame(0)
		_go(0.6)
		if when == "combat": _start(); _go(3.0)
		var gone = l[1]
		l[0]._miss(1, "lost")
		l[1] = _copy(1, ["A", "B"], [0.05, 0.05]); l[1].battle_started.connect(_opens.bind(l[1])); l[1].room.copies = l
		l[0].room.line.clear()
		l[0]._on_returned(1)
		for i in 600:
			_go(FRAME)
			await process_frame
			if l[1].battle.get("ctl") != null and not l[1].battle.late and not l[0].held() and not l[0].battle.away[1]: break
		ok(ctl(1) != null and ctl(1).st.phase == when, "back in the %s" % when)
		_cages("back in the %s" % when)
		if when == "build": ok(ctl(1).side().pet == 0, "with the one they had paid for"); _start()
		var there: Array = l.map(func(x): return range(2).map(func(p): return Sim.tamedOf(x.battle.ctl.st, side_of(x, p)).map(func(u): return [u.id, u.maxHp, u.kin.def.id if u.kin != null else ""])))
		if when == "build": ok(there[0] == there[1] and there[0][1].size() > 0, "their tamed units are the others': %s" % [there])
		ok(_until(func(st): return st.phase == "build", 40.0), "to the round's end")
		_go(0.5)
		l[0].battle_hashes = l[0].battle_hashes.slice(-l[1].battle_hashes.size())
		_in_step("back in the %s" % when)
		if gone.battle.get("ctl") != null: gone.battle.ctl.net = null
		gone.room.free(); gone.free()
		_free_all()
