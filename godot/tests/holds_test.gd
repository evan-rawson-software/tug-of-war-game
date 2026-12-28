# A unit goes to its target and stays there till one of them falls (Evan, 2026-12-28: "the units were attacking each other but also moving
# towards the enemy tower. They should not be moving like that toward the tower, they should be moving towards their target"):
# - the last unit of each side, whichever two they are: neither marches on while the other can't be aimed at for a moment, after a
#   Shadowstep or a Pounce, or in a tunnel. Also with a ranged unit, in a split lane and on co-op's wider lane;
# - units that walk up from behind don't shove a fight along the lane, and still find room beside it to strike;
# - they march on when it has fallen, and when all that is left is somebody they can't strike.
# Every check runs from both ends of the lane.
#   godot --headless --path . -s godot/tests/holds_test.gd
extends "res://godot/tests/test.gd"

const HIDERS := ["e_shadow", "b_shadow", "b_earth"]   # Nightblade, Duskpanther, Burrowback
var st: Dictionary
var S := 0
var dt := 0.05

func run() -> bool:
	GD.ensure()
	dt = float(GD.CFG.dt)
	var tunnels: Dictionary = GD.DEF[HIDERS[2]].unit.traits
	ok(GD.DEF[HIDERS[0]].unit.traits.has("blink") and GD.DEF[HIDERS[1]].unit.traits.has("slip") and tunnels.has("tunnel"), "the three that hide still do")
	var melee: Array = GD.DEF.keys().filter(func(id): return GD.DEF[id].get("unit") != null and GD.DEF[id].unit.kind == "melee")
	for side in 2:
		S = side
		for id in melee:
			for h in HIDERS: _duel(id, h, {})
		for h in HIDERS:
			_duel("o_earth", h, {"strips": 2}, "in a split lane")
			_duel("o_earth", h, {"coop": [{"ids": [], "enemy": Sim.rollEnemy(4), "player": {}, "foe": {}}]}, "in co-op")
		_archer()
		_gang(5)
		_gang(8)
		_marches_on()
	return true

func battle(opts := {}) -> void:
	st = Sim.newBattle(["o_earth"], Sim.rollEnemy(3), opts)
	for s in st.sides: Sim.setBase(st, s.idx, {"b": []})
	Sim.startRound(st)
	for s in st.sides: s.towerHp = 1e7

func put(mine: bool, id: String, x: float, lat := 0.0, o := {}) -> Sim.Unit:
	var spec: Dictionary = GD.DEF[id].unit.duplicate(true)
	spec.hp = 1e6
	spec.merge(o, true)
	return Sim.makeUnit(st, S if mine else 1 - S, spec, x if S == 0 else st.laneLen - x, null, null, null, false, lat)

func said(what: String) -> String: return "%s (side %d)" % [what, S]

func play(secs: float) -> void:
	for i in roundi(secs / dt):
		if st.phase == "combat": Sim.tick(st, dt)

func _duel(a: String, b: String, opts: Dictionary, place := "") -> void:
	battle(opts)
	var lat: float = st.laneHalf * 0.5
	var u := put(true, a, 40, lat + 1.5)
	var v := put(false, b, 52, lat - 1.5)
	play(5)
	var who := "%s against %s %s" % [u.name, v.name, place]
	ok(u.atk > 0 and v.atk > 0, said("%s: both strike within 5 seconds" % who))
	var mid := (u.pos + v.pos) / 2
	var most := 0.0
	var apart := 0.0
	for i in roundi(10 / dt):
		Sim.tick(st, dt)
		most = maxf(most, absf((u.pos + v.pos) / 2 - mid))
		apart = maxf(apart, Sim.dist(u, v))
	ok(most < 2.5 and apart < 6, said("%s: they stay where they fight (%.1f m off, %.1f m apart at most)" % [who, most, apart]))

func _archer() -> void:
	battle()
	var a := put(true, "h_fire", 40)
	var v := put(false, "e_shadow", 52, 0, {"spd": 0.0})
	play(1)
	var at := a.pos
	for i in 6:
		v.vanishT = 0.6
		play(1)
	ok(absf(a.pos - at) < 1.0, said("an archer doesn't walk up while its target is out of sight (%.1f m)" % absf(a.pos - at)))

# n on one: they carry it nowhere, and at least half of them reach it
func _gang(n: int) -> void:
	battle()
	var foe := put(false, "h_frost", 62, 0, {"traits": {}})
	var us := []
	for i in n: us.append(put(true, "o_earth", 50 - 2.0 * (i / 4), [-3.0, 1.0, 3.2, -1.2][i % 4]))
	play(4)
	var at := foe.pos
	var hits := 0
	play(8)
	for u in us: if Sim.dist(u, foe) <= u.reachOf(foe) + 0.01: hits += 1
	ok(absf(foe.pos - at) < 3, said("%d on one don't shove it along the lane (%.1f m)" % [n, absf(foe.pos - at)]))
	ok(hits >= mini(4, n / 2 + 1), said("%d of %d on one strike it" % [hits, n]))

func _marches_on() -> void:
	battle()
	var u := put(true, "o_earth", 40)
	var v := put(false, "e_shadow", 44, 0, {"hp": 30.0})
	play(6)
	ok(v.dead and absf(u.pos - v.pos) > 5, said("a Grunt marches on once its enemy has fallen"))
	battle()
	u = put(true, "o_earth", 40)
	var f := put(false, "o_storm", 44, 0, {"spd": 0.0})
	f.vanishT = 1e6
	play(3)
	ok(absf(u.pos - f.pos) > 8, said("a Grunt marches on under a flyer it can't strike"))
	battle()
	u = put(true, "o_earth", 40)
	v = put(false, "e_shadow", 44, 0, {"spd": 0.0, "traits": {"cloak": true}})
	v.cloaked = true; v.cd = 1e6
	play(3)
	ok(absf(u.pos - v.pos) > 8, said("and past an enemy in Stealth, that it doesn't know of"))
