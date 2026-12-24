# Whom a unit goes for (Evan, 2026-12-24: "sometimes units ignore ranged units that are attacking them because they are far enough away.
# Also untargetable units will chase units that can't attack them backwards through the lane"):
# - a unit shot from further off than it looks goes for the shooter, unless something in its reach fights back;
# - a flyer never turns round for an enemy that can't reach it: it strikes it in passing and pushes on;
# - nobody walks past an enemy: units see across the whole lane, co-op's wider one too, and a Rimehorn at the tower strikes it.
# Every check runs from both ends of the lane, and with the lane full enough for the position index too.
#   godot --headless --path . -s godot/tests/targets_test.gd
extends "res://godot/tests/test.gd"

var C: Dictionary
var st: Dictionary
var S := 0        # the side of the unit looked at
var crowd := false

func run() -> bool:
	GD.ensure()
	C = GD.CFG
	for side in 2:
		for full in [false, true]:
			S = side
			crowd = full
			_shot_from_afar()
			_keeps_fighting()
			_turns_from_the_tower()
			_harmless()
			_flyer_pushes_on()
			_flyer_still_does()
			_wide_lane()
			_rimehorn()
	_forgets()
	return true

func battle(players := 1) -> void:
	st = Sim.newBattle(["o_earth"], Sim.rollEnemy(3), {"coop": [{"ids": ["o_earth"], "enemy": Sim.rollEnemy(4), "player": {}, "foe": {}}]} if players == 2 else {})
	for s in st.sides: Sim.setBase(st, s.idx, {"b": []})
	Sim.startRound(st)
	if crowd:   # enough units for the position index: a crowd of each side far behind it, that neither moves nor strikes nor can be struck
		for i in Sim.POS_INDEX_MIN:
			var x := Sim.makeUnit(st, i % 2, {"name": "Crowd", "kind": "melee", "hp": 1e5, "dmg": 0.0, "ivl": 1e5, "rng": 0.1, "spd": 0.0, "dt": "Slashing", "at": "Medium"}, 1.0 if S == 0 else st.laneLen - 1.0, null, null, null, false, 0.0)
			x.vanishT = 1e6

# x: metres from the looked-at unit's own end of the lane
func at(x: float) -> float: return x if S == 0 else st.laneLen - x
func far(u) -> float: return u.pos if S == 0 else st.laneLen - u.pos

func mine(id: String, x: float, lat := 0.0, o := {}) -> Sim.Unit: return _unit(S, id, x, lat, o)
func foe(id: String, x: float, lat := 0.0, o := {}) -> Sim.Unit: return _unit(1 - S, id, x, lat, o)
func _unit(si: int, id: String, x: float, lat: float, o: Dictionary) -> Sim.Unit:
	var spec: Dictionary = GD.DEF[id].unit.duplicate(true)
	spec.hp = 1e5
	spec.merge(o, true)
	return Sim.makeUnit(st, si, spec, at(x), null, null, null, false, lat)

func play(secs: float, each := Callable()) -> void:
	for i in roundi(secs / C.dt):
		if st.phase != "combat": break
		Sim.tick(st, C.dt)
		if each.is_valid(): each.call()

func said(what: String) -> String: return "%s (side %d%s)" % [what, S, ", crowded" if crowd else ""]

func _shot_from_afar() -> void:
	battle()
	var g := mine("o_earth", 40, 6)
	var a := foe("e_storm", 52, -6, {"spd": 0.0})   # 17 m off: further than a Grunt looks
	play(0.8)
	ok(g.foeBy == a and g.tg == a, said("a Grunt shot from afar goes for the archer"))
	play(5)
	ok(g.atk > 0 and absf(g.pos - a.pos) < 3, said("and gets there"))
	battle()
	g = mine("o_earth", 40, 6)
	var h := mine("o_earth", 38, 6)
	a = foe("e_storm", 52, -6, {"spd": 0.0})
	play(6)
	ok(g.atk > 0 and h.atk > 0, said("the one beside it, that isn't shot, doesn't walk past the archer either"))
	battle()   # nobody on foot can go for a flyer
	g = mine("o_earth", 40)
	var w := foe("o_storm", 49, 0, {"spd": 0.0})
	play(6)
	ok(far(g) > 60 and w.hp == 1e5 and g.hp < 1e5, said("a Grunt can't answer a Wyvern Rider"))

func _keeps_fighting() -> void:
	battle()
	var g := mine("o_earth", 40)
	var b := foe("o_light", 42)
	foe("e_storm", 56, 0, {"spd": 0.0})
	play(3)
	ok(g.tg == b and g.hp < 1e5, said("a unit in a fight stays in it while an archer shoots it"))

func _turns_from_the_tower() -> void:
	battle()
	for s in st.sides: s.towerHp = 1e7
	var g := mine("o_earth", st.laneLen - 2.0)
	play(1)
	ok(g.atk > 0, said("a Grunt strikes the tower"))
	var a := foe("e_storm", st.laneLen - 17.0, 0, {"spd": 0.0})
	play(5)
	ok(g.tg == a and absf(g.pos - a.pos) < 3, said("until an archer behind it shoots it"))

func _harmless() -> void:
	battle()
	var d := mine("o_storm", 40)   # a Wyvern Rider, over a Knight that can't touch it
	var k := foe("h_frost", 44, 0, {"spd": 0.0, "traits": {}})
	play(1.5)
	ok(d.tg == k, said("a flyer strikes whoever is below it"))
	var a := foe("e_storm", 56, 0, {"spd": 0.0})
	play(4)
	ok(d.tg == a, said("and turns to the archer that shoots it"))

func _flyer_pushes_on() -> void:
	for id in ["e_frost", "b_storm", "u_shadow", "a_storm", "o_storm"]:
		battle()
		st.sides[1 - S].towerHp = 1e7
		var f := mine(id, 40)
		var g := foe("o_earth", 46)
		var z := [far(f), 0.0]
		play(8, func():
			z[1] = maxf(z[1], z[0] - far(f))
			z[0] = maxf(z[0], far(f)))
		ok(z[1] < 0.2, said("%s never goes back after a Grunt that walked past (%.1f m)" % [f.name, z[1]]))
		ok(far(f) > 55 and g.hp < 1e5, said("%s strikes it in passing and pushes on (%.0f)" % [f.name, far(f)]))
	battle()   # cloaked, on foot
	var n := mine("e_shadow", 40, 0, {"traits": {"cloak": true}, "spd": 6.0})
	foe("o_earth", 36, 0, {"spd": 0.0})
	play(1)
	ok(n.cloaked and far(n) > 45, said("neither does a cloaked unit"))

func _flyer_still_does() -> void:
	battle()   # one that can shoot it, behind it
	var f := mine("b_storm", 40)
	var a := foe("e_storm", 34, 0, {"spd": 0.0})
	play(3)
	ok(f.tg == a and absf(f.pos - a.pos) <= 3.2, said("a flyer turns round for an archer"))
	battle()   # the enemy's back line is what a Frostwing dives for
	f = mine("e_frost", 40)
	a = foe("d_light", 34, 0, {"spd": 0.0})
	play(3)
	ok(f.tg == a and absf(f.pos - a.pos) <= 3.2, said("a Frostwing turns round for a cannon"))
	battle()   # challenged
	f = mine("b_storm", 40)
	a = foe("h_frost", 37, 0, {"spd": 0.0})
	play(1)
	ok(f.tg == a, said("a challenged flyer goes for the Knight"))

func _wide_lane() -> void:
	battle(2)
	var g := mine("o_earth", 50, st.laneHalf - 2)
	var h := foe("o_earth", 58, 2 - st.laneHalf)
	play(5)
	ok(g.atk > 0 and h.atk > 0, said("on co-op's wide lane two Grunts don't walk past each other"))

func _rimehorn() -> void:
	battle()
	st.sides[1 - S].towerHp = 1e7
	var r := mine("b_frost", st.laneLen - 2.5, 5)
	var g := foe("o_earth", st.laneLen - 2, -3, {"hp": 100.0, "spd": 0.0, "dmg": 0.0})
	play(4)
	ok(r.atk > 0 and st.sides[1 - S].towerHp < 1e7 and not g.dead, said("a Rimehorn at the tower strikes it while a small enemy keeps out of its reach"))

func _forgets() -> void:
	S = 0
	crowd = false
	battle()
	var g := mine("o_earth", 40, 6, {"spd": 0.0})
	var a := foe("e_storm", 50, -6, {"spd": 0.0, "ivl": 100.0})
	a.cd = 0.0
	play(2)
	ok(g.foeBy == a and g.tg == a, "a unit remembers who shot it")
	play(float(C.foeTime))
	ok(g.tg == null, "for a while")
	var near := foe("e_storm", 48, -5, {"spd": 0.0, "ivl": 100.0})
	near.cd = 0.0
	a.cd = 0.0
	play(2)
	ok(g.tg == near, "of two shooters it goes for the nearer one")
	near.dead = true
	a.cd = 0.0
	play(1)
	ok(g.tg == a, "and then for the other")
