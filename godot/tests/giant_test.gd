# The Sleeping Giant (sim.gd, an elite's own twist): asleep nobody gets past him and nobody reaches a tower on foot, he joins whoever took more
# of his health, and awake he is a unit like any other that earns nobody gold.
extends "res://godot/tests/test.gd"

const Value := preload("res://godot/bots/value_bot.gd")

func run() -> bool:
	_made()
	for n in [1, 2, 3, 4]:
		for s in (3 if n == 1 else 1): _fight(n, s)
	_joins()
	_rises()
	_again()
	_shots()
	return true

func close(a: float, b: float) -> bool: return absf(a - b) < 0.01

func battle(n: int, s: int, opts := {}) -> Dictionary:
	var g := Value.Rand.new(s * 31 + n)
	var six := func(): return Sim.ssort(GD.BUILDINGS, func(_a, _b): return g.next() - 0.5).slice(0, 8).map(func(b): return b.id)
	var extra := range(1, n).map(func(k): return {"ids": six.call(), "enemy": Sim.rollEnemy(s * 31 + k)})
	return Sim.newBattle(six.call(), Sim.rollEnemy(s), {"coop": extra, "twists": ["giant"]}.merged(opts, true))

func build(st: Dictionary, si: int, g: Value.Rand) -> void:
	var side: Sim.SideState = st.sides[si]
	for j in 12:
		var def: Dictionary = side.loadout[g.pick(side.loadout.size())]
		if side.gold < Sim.cost(side, def): continue
		var at = Value.spot(side, def)
		if at == null: continue
		var b = Sim.place(st, si, def.id, at[0], at[1], at[2])
		if b != null and Sim.needsPath(b, b.level): Sim.choosePath(st, si, b.uid, "A" if g.next() < 0.5 else "B")
	for b in side.placed.duplicate():
		if g.next() < 0.3: Sim.upgrade(st, si, b.uid, "A" if g.next() < 0.5 else "B")

func _made() -> void:
	ok(not battle(1, 2, {"twists": []}).has("giant"), "only where the battle has him")
	ok(not battle(2, 2, {"sunder": true}).has("giant"), "and not on a split field")
	var one := battle(1, 2)
	ok(one.giant.asleep and one.giant.hp == one.giant.max and one.giant.side == -1, "he sleeps")
	ok(near(one.giant.pos, one.laneLen / 2), "in the middle")
	ok(battle(3, 2).giant.max > one.giant.max * 2, "and takes longer for a team")

func _fight(n: int, s: int) -> void:
	var a := battle(n, s); var b := battle(n, s)
	var ga := Value.Rand.new(s); var gb := Value.Rand.new(s)
	var g: Dictionary = a.giant
	var past := 0; var early := 0; var off := 0; var gold := 0; var asleep := 0
	while a.phase != "over" and a.round < 14:
		for k in n: build(a, 2 * k, ga); build(b, 2 * k, gb)
		Sim.startRound(a); Sim.startRound(b)
		while a.phase == "combat":
			var was: bool = g.asleep
			var side := 0 if g.dealt[0] >= g.dealt[1] else 1
			Sim.tick(a, 0.05); Sim.tick(b, 0.05)
			if g.asleep:
				asleep += 1
				if g.dealt[0] + g.dealt[1] > g.max + 0.01 or not close(g.dealt[0] + g.dealt[1] + g.hp, g.max): off += 1
				if a.phase != "combat": continue   # the round is over and he has just lain down again among whoever still stands
				for u: Sim.Unit in a.units:
					if u.flying or u.dead or u.wall < 0: continue
					if u.pos > u.wall + 1e-6 if u.side == 0 else u.pos < u.wall - 1e-6: past += 1
			elif was:
				side = 0 if g.dealt[0] >= g.dealt[1] else 1
				ok(g.side == side and g.unit.side == side and a.units.has(g.unit), "he joins whoever did more: %s" % [g.dealt])
				ok(close(g.dealt[0] + g.dealt[1], g.max), "all of his health is counted")
				ok(g.unit.bounty == 0, "nobody is paid for him")
				ok(a.units.all(func(u): return u.wall == -1.0), "the way is free")
		if g.asleep and (a.sides[0].towerCount.taken > 0): early += 1
		ok(a.sides[0].towerHp == b.sides[0].towerHp and a.sides[1].towerHp == b.sides[1].towerHp and a.units.size() == b.units.size() and g.dealt == b.giant.dealt, "two copies stay in step, round %d" % a.round)
	ok(asleep > 0 and past == 0, "%d players: %d times past him" % [n, past])
	ok(off == 0, "every blow is somebody's")
	ok(not g.joined.is_empty(), "%d players: he wakes" % n)

# one unit a side, and the damage given by hand
func _joins() -> void:
	for q in [[10.0, 5.0, 0], [5.0, 10.0, 1], [8.0, 8.0, 0]]:
		var st := battle(1, 4)
		var us := range(2).map(func(i): return Sim.makeUnit(st, i, GD.DEF.h_frost.unit, 40.0 if i == 0 else 80.0, 0, "Humans", "Frost", true, 0.0))
		st.giant.max = q[0] + q[1]; st.giant.hp = st.giant.max
		for i in 2: Sim.hitGiant(st, us[i], q[i])
		Sim.startRound(st); Sim.tick(st, 0.05)
		ok(not st.giant.asleep and st.giant.side == q[2], "%s: side %d" % [q, st.giant.side])

func _rises() -> void:
	var st := battle(1, 4)
	Sim.startRound(st)
	st.giant.hp = 0.0; st.giant.dealt = [1.0, 0.0]
	Sim.tick(st, 0.05)
	var u: Sim.Unit = st.giant.unit
	var foe := Sim.makeUnit(st, 1, GD.DEF.h_frost.unit, u.pos + 5.0, 0, "Humans", "Frost", true, 0.0)
	var hp := u.hp; var at := u.pos
	while u.riseT > 0.1:
		Sim.dealDamage(st, foe, u, 50.0, "Slash" if GD.TYPE_TABLE.has("Slash") else GD.TYPE_TABLE.keys()[0], {})
		Sim.tick(st, 0.05)
		ok(near(u.hp, hp) and absf(u.pos - at) < 0.6, "while he gets up nothing hurts him and he stays")
	for i in 60: if st.phase == "combat": Sim.tick(st, 0.05)
	ok(u.pos != at or u.atk > 0, "then he fights")
	ok(not Sim.has(st.sides[0], "Humans", u), "he is of no faction")
	st = battle(1, 4, {"player": {"rules": {"commander": "ysolt"}}})
	Sim.startRound(st)
	st.giant.hp = 0.0; st.giant.dealt = [1.0, 0.0]
	Sim.tick(st, 0.05)
	var gold: float = st.sides[0].gold
	Sim.kill(st, st.giant.unit, null, {})
	ok(st.giant.unit.dead and st.sides[0].gold == gold, "nor does Ysolt earn anything when he falls")

# he fell: from the next round on he sleeps in the middle again, and the other side can win him
func _again() -> void:
	var st := battle(1, 4)
	Sim.startRound(st)
	st.giant.hp = 0.0; st.giant.dealt = [st.giant.max, 0.0]
	Sim.tick(st, 0.05)
	while st.phase == "combat": Sim.tick(st, 0.05)
	if st.giant.unit.dead: ok(false, "nobody was there to fell him"); return
	Sim.startRound(st)
	ok(not st.giant.asleep and st.giant.side == 0, "while he lives he stays with whoever won him")
	Sim.kill(st, st.giant.unit, null, {})
	Sim.tick(st, 0.05)
	ok(not st.giant.asleep, "he isn't back in the round he fell in")
	while st.phase == "combat": Sim.tick(st, 0.05)
	ok(st.giant.asleep and st.giant.hp == st.giant.max and st.giant.dealt == [0.0, 0.0] and st.giant.side == -1 and st.giant.unit == null, "once it is over he sleeps again, whole")
	var here := Sim.makeUnit(st, 0, GD.DEF.h_frost.unit, 20.0, 0, "Humans", "Frost", true, 0.0)
	var past := Sim.makeUnit(st, 0, GD.DEF.h_frost.unit, st.giant.pos + 20.0, 0, "Humans", "Frost", true, 0.0)
	Sim.startRound(st)
	ok(here.wall >= 0 and past.wall == -1.0, "he bars the way of whoever stands before him, and not of who got past")
	var foe := Sim.makeUnit(st, 1, GD.DEF.h_frost.unit, 90.0, 0, "Humans", "Frost", true, 0.0)
	Sim.hitGiant(st, foe, st.giant.max)
	Sim.tick(st, 0.05)
	ok(not st.giant.asleep and st.giant.side == 1 and st.giant.joined.map(func(j): return j[0]) == [0, 1], "and the other side wins him: %s" % [st.giant.joined])

# a shot in the air when he wakes is spent
func _shots() -> void:
	var st := battle(1, 4)
	var bow := Sim.makeUnit(st, 0, GD.DEF.h_frost.unit, 40.0, 0, "Humans", "Frost", true, 0.0)
	for x in [["h_shadowA", "backstab", 1.0], ["o_stormA", "diveBomb", 2.0], ["de_earthB", "crushDive", 0.6]]:   # "their first attack", "first hit on each target": on him and the tower too
		for blow: Callable in [Sim.giantBlow, Sim.towerBlow]:
			var u := Sim.makeUnit(st, 0, GD.DEF.h_frost.unit.merged({"traits": {x[1]: x[2]}}, true), 40.0, 0, "Humans", "Frost", true, 0.0)
			var one: float = blow.call(st, u).d
			u.first = false
			ok(absf(one / blow.call(st, u).d - 1 - x[2]) < 1e-6, "%s: the first attack on %s" % [x[1], blow.get_method()])
	ok(bow.wall >= 0 and Sim.frontOf(st, bow) == st.giant.pos, "whoever has nobody to fight strikes him")
	st.giant.asleep = false
	Sim.hitGiant(st, bow, 100.0)
	ok(st.giant.dealt == [0.0, 0.0], "too late")
