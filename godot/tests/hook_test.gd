# The Fallen Lancer's Chain hook: whom it takes, how often, what the two upgrade paths add, and that two players' Lancers share out
# the enemies. Every check runs from both ends of the lane.
#   godot --headless --path . -s godot/tests/hook_test.gd
extends "res://godot/tests/test.gd"

var C: Dictionary
var st: Dictionary
var S := 0        # the Lancer's side
var saw := []     # every hook and hooked event so far

func run() -> bool:
	GD.ensure()
	C = GD.CFG
	for side in 2:
		S = side
		_target()
		_once()
		_free()
		_paths()
		_drag()
	_coop()
	_battles()
	return true

func battle(coop := []) -> void:
	st = Sim.newBattle(["de_light"], Sim.rollEnemy(3), {"coop": coop} if coop.size() else {})
	for s in st.sides: Sim.setBase(st, s.idx, {"b": []})
	Sim.startRound(st)
	saw = []

# x: metres from the Lancer's own end of the lane
func at(x: float) -> float: return x if S == 0 else C.laneLen - x
func far(u) -> float: return u.pos if S == 0 else C.laneLen - u.pos

func lancer(x := 46.0, traits := {}, owner := -1, lat := 0.0) -> Sim.Unit:
	var spec: Dictionary = GD.DEF.de_light.unit.duplicate(true)
	spec.hp = 1e5
	spec.traits.merge(traits, true)
	return Sim.makeUnit(st, S if owner < 0 else owner, spec, at(x), null, null, null, false, lat)

func foe(kind: String, x: float, o := {}, own := -1) -> Sim.Unit:
	var spec := {"name": "Test " + kind, "kind": kind, "hp": 1e4, "dmg": 1.0, "ivl": 1.0, "rng": 2.0, "spd": 0.0001, "dt": "Slashing", "at": "Medium", "traits": o.get("traits", {})}
	for k in o: if spec.has(k): spec[k] = o[k]
	return Sim.makeUnit(st, 1 - S if own < 0 else own, spec, at(x), null, null, null, false, o.get("lat", 0.0))

# the melee unit that makes the lines meet
func line(x := 49.0) -> Sim.Unit: return foe("melee", x, {"lat": 3.0})

func play(secs: float, until := Callable()) -> bool:
	for i in roundi(secs / C.dt):
		if st.phase != "combat": break
		var old: Array = st.fx.duplicate()
		Sim.tick(st, C.dt)
		for f in st.fx:
			if f.k == "ab" and f.a in ["hook", "hooked"] and not old.any(func(o): return is_same(o, f)): saw.append(f)
		if until.is_valid() and until.call(): return true
	return false
func n(a: String) -> int: return saw.filter(func(f): return f.a == a).size()
func taken() -> Array: return saw.filter(func(f): return f.a == "hook").map(func(f): return f.to)

func _target() -> void:
	battle()
	var u := lancer()
	var weak := foe("ranged", 56, {"hp": 100.0, "dmg": 10.0})
	var strong := foe("caster", 60, {"hp": 300.0, "dmg": 10.0})
	var quick := foe("siege", 58, {"hp": 300.0, "dmg": 10.0, "ivl": 1.5})
	var away := foe("ranged", 46 + C.hookR + 2, {"hp": 9000.0, "dmg": 90.0})
	play(0.3)
	ok(n("hook") == 0 and u.hookOn, "he keeps the hook until the lines have met")
	line()
	play(0.1)
	ok(taken() == [strong.id], "the one with the most health times damage a second, not one out of reach")
	ok(play(1.0, func(): return n("hooked") == 1) and absf(far(strong) - far(u) - (u.rng - 0.1)) < 0.3, "it ends up right in front of him")
	ok(u.tg == strong, "and he goes for it")
	play(1.0)
	ok(u.tg == strong and strong.hp < 300 and weak.hp == 100 and quick.dragged == 0 and away.dragged == 0, "nobody else is dragged")
	# never these
	battle()
	u = lancer()
	line()
	var never := {"melee": foe("melee", 55, {"hp": 9e4}), "a flyer": foe("flying", 56), "whoever can't be stunned": foe("ranged", 57, {"traits": {"unstoppable": true}}), "the last boss": foe("ranged", 58),
		"a cloaked unit": foe("ranged", 59, {"traits": {"cloak": true}}), "a vanished one": foe("ranged", 57), "one underground": foe("ranged", 58), "one within his arm's length": foe("ranged", 48.6), "one behind him": foe("ranged", 40)}
	never["the last boss"].lord = true
	never["a cloaked unit"].cloaked = true; never["a cloaked unit"].rng = 0.1
	never["a vanished one"].vanishT = 99.0
	never["one underground"].dugT = 99.0
	play(3.0)
	for k in never: ok(never[k].dragged == 0, "never " + k)
	ok(n("hook") == 0 and u.hookOn, "and he still has the hook")
	var e := foe("ranged", 57)
	play(0.2)
	ok(taken() == [e.id], "until someone he can take turns up")

func _once() -> void:
	battle()
	var u := lancer()
	line()
	for i in 3: foe("ranged", 55 + i)
	play(10)
	ok(n("hook") == 1 and not u.hookOn, "once a round, thrown %d times" % n("hook"))
	play(99)
	ok(st.phase == "build" and not u.dead, "the round is over")
	Sim.setBase(st, 0, {"b": []}); Sim.setBase(st, 1, {"b": []})
	Sim.startRound(st)
	ok(u.hookOn, "he has it back in the next round")
	saw = []
	play(5)
	ok(n("hook") == 1, "and throws it again")
	# two of them, one enemy: it is dragged once. Two enemies: one each
	battle()
	lancer(46, {}, -1, -1.0); lancer(45, {}, -1, 1.0)
	line()
	var e := foe("ranged", 56)
	play(6)
	ok(taken() == [e.id], "one chain for one enemy, and only once a round")
	var e2 := foe("ranged", 56)
	play(1)
	ok(taken() == [e.id, e2.id], "the second Lancer still had his for the next one")

func _free() -> void:
	# the Lancer falls while he pulls: it is let go where it is
	battle()
	var u := lancer()
	line()
	var e := foe("ranged", 58)
	play(1.0, func(): return e.dragOn)
	play(0.2)
	Sim.dealDamage(st, null, u, 1e9, null, {})
	tick()
	var x := far(e)
	play(0.5)
	ok(u.dead and e.dragT <= 0 and not e.dragOn and absf(far(e) - x) < 0.6 and x > 49, "the Lancer falls: the enemy is free, half way")
	# it falls before the chain is there: he has his hook back. Afterwards: he doesn't
	for late in [false, true]:
		battle()
		u = lancer()
		line()
		e = foe("ranged", 58)
		play(1.0, func(): return e.dragOn if late else e.dragT > 0)
		Sim.dealDamage(st, null, e, 1e9, null, {})
		tick(); tick()
		ok(u.hookOn == not late and u.pull == null, "its target falls %s the chain gets there" % ("after" if late else "before"))

func tick() -> void: play(C.dt)

func _paths() -> void:
	battle()
	var secs: float = GD.DEF.de_light.paths.A.v
	var u := lancer(46, {"rehook": secs})
	line()
	for i in 4: foe("ranged", 55 + i)
	play(0.1)
	ok(n("hook") == 1, "Second throw: the first")
	play(secs - 0.3)
	ok(n("hook") == 1, "not again before %s seconds" % secs)
	play(0.6)
	ok(n("hook") == 2 and taken()[0] != taken()[1], "and then on someone else")
	battle()
	u = lancer(46, {"hardLanding": 1.5})
	line()
	var e := foe("ranged", 58)
	play(2.0, func(): return n("hooked") == 1)
	ok(is_equal_approx(e.stunT, 1.5), "Hard landing: stunned for 1.5 seconds")
	# what the building gives, and how it grows
	battle()
	st.phase = "build"
	for p in ["A", "B"]:
		Sim.setBase(st, 0, {"b": [["de_light", 1, 1, 0, 4, 0, p]]})
		var b = st.sides[0].placed[0]
		var t: Dictionary = Sim.effectiveSpec(st.sides[0], b).traits
		var t6: Dictionary = Sim.effectiveSpec(st.sides[0], b, 6).traits
		ok(t.get("hook"), "it is in the building")
		if p == "A": ok(t.rehook == 8.0 and t6.rehook < 8.0, "Second throw comes sooner with levels")
		else: ok(t.hardLanding == 1.5 and t6.hardLanding > 1.5, "Hard landing lasts longer with levels")

func _drag() -> void:
	battle()
	var u := lancer(46)
	line()
	var wall := []
	for i in 5: wall.append(foe("melee", 52, {"lat": -2.0 + i, "rng": 0.1}))
	var e := foe("ranged", 60, {"rng": 14.0, "dmg": 7.0})
	play(1.0, func(): return e.dragOn)
	var atk: int = e.atk
	var last := far(e)
	var even := true
	while e.dragOn:
		tick()
		if e.dragOn and not (far(e) < last): even = false
		last = far(e)
	ok(even and e.atk == atk, "it comes in steadily, through its own line, and can't strike meanwhile")
	ok(n("hooked") == 1 and far(e) < 50, "and lands behind that line")
	play(2.0)
	ok(e.atk > atk, "after that it fights on")

func _coop() -> void:
	S = 0
	battle([{"ids": ["de_light"], "enemy": Sim.rollEnemy(4), "player": {}, "foe": {}}])
	lancer(46, {}, 0, -1.0); lancer(46, {}, 2, 1.0)
	line()
	var e := foe("ranged", 57)
	var e2 := foe("ranged", 58, {}, 3)
	var e3 := foe("ranged", 59)
	play(6)
	var t := taken(); t.sort()
	ok(t == [e.id, e2.id] and e3.dragged == 0, "co-op: two players' Lancers take one each, from either enemy")
	# by the enemy's tower, further off than a lane for one is long
	battle([{"ids": ["de_light"], "enemy": Sim.rollEnemy(4), "player": {}, "foe": {}}])
	for s in st.sides: s.towerCd = 1e9
	lancer(st.laneLen - 14); line(st.laneLen - 11)
	var last := foe("ranged", st.laneLen - 3)
	ok(play(6, func(): return n("hooked") > 0) and last.pos > C.laneLen and absf(last.pos - (st.laneLen - 14)) < 4.0, "co-op: he drags it to himself at the far end of the longer lane (%.1f)" % last.pos)

# whole battles against themselves: the same seed gives the same battle, and nothing is left hanging between rounds
func _battles() -> void:
	var says := []
	for again in 2:
		var said := []
		for sd in 3:
			var ids := ["de_light", "h_fire", "o_earth", "e_storm"]
			st = Sim.newBattle(ids, {"pool": ids, "factions": [], "elements": [], "opening": [], "seed": sd + 5, "tier": 1}, {})
			saw = []
			while st.phase != "over" and st.round < 7:
				for i in 2: Sim.setBase(st, i, {"b": [["de_light", 0, 1, 0, 4, 0, "A" if i else "B"], ["h_fire", 3, 1, 0, 2, 0], ["o_earth", 3, 4, 0, 2, 0], ["e_storm", 0, 4, 0, 2, 0]]})
				Sim.startRound(st)
				ok(st.units.all(func(u): return u.dragT <= 0 and u.dragBy == null and u.pull == null), "a round starts with no chain out")
				play(99)
			said.append([n("hook"), n("hooked"), st.sides[0].towerHp, st.sides[1].towerHp, st.time, st.units.map(func(u): return [u.id, u.pos, u.hp])])
			if not again: ok(n("hook") > 5 and n("hooked") > 3 and saw.any(func(f): return f.s == 0) and saw.any(func(f): return f.s == 1), "both sides throw it in a real battle: %d thrown, %d landed" % [n("hook"), n("hooked")])
		says.append(str(said))
	ok(says[0] == says[1], "the same battle twice")
