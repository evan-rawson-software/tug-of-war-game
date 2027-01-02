# Whom a unit goes for (Evan, 2026-12-24: "sometimes units ignore ranged units that are attacking them because they are far enough away.
# Also untargetable units will chase units that can't attack them backwards through the lane"):
# - a unit shot from further off than it looks goes for the shooter, unless something in its reach fights back;
# - a flyer never chases an enemy that can't reach it down the lane: it strikes it in passing (2026-12-25: "The flyers in particular just fly
#   into the enemy tower and die. They should keep fighting the enemies that can't attack them") and stays with its army on foot;
# - front first: one level with it at the side comes before one further on ("I see things pass by if they're far enough apart");
# - nobody walks past an enemy: units see across the whole lane, co-op's wider one too, and a Rimehorn at the tower strikes it.
# Every check runs from both ends of the lane, and with the lane full enough for the position index too.
# - once only flyers are left on the lane they catch whoever walks past them (2026-12-26: "Lets make flyers have slightly higher movement
#   speed so they can catch up with fleeing units").
# - a Frostwing never waits for its army (2027-01-01: "I dont want them sitting still waiting for other units to move towards the enemy tower").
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
			_front_first()
			_flyer_and_army()
			_frostwing_goes()
			_flyers_alone()
			_last_ones()
			_keeps_up()
			_army_fell()
			_rimehorn()
	_forgets()
	return true

func battle(players := 1) -> void:
	st = Sim.newBattle(["o_earth"], Sim.rollEnemy(3), {"coop": [{"ids": ["o_earth"], "enemy": Sim.rollEnemy(4), "player": {}, "foe": {}}]} if players == 2 else {})
	for s in st.sides: Sim.setBase(st, s.idx, {"b": []})
	Sim.startRound(st)
	if crowd:   # enough units for the position index: a crowd of each side far behind it, that neither moves nor strikes nor can be struck
		for i in Sim.POS_INDEX_MIN:
			var x := Sim.makeUnit(st, i % 2, {"name": "Crowd", "kind": "melee", "hp": 1e5, "dmg": 0.0, "ivl": 1e5, "rng": 0.1, "spd": 0.0, "dt": "Slashing", "at": "Medium"}, 10.0 if S == 0 else st.laneLen - 10.0, null, null, null, false, 0.0)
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

const WAITS := ["b_storm", "u_shadow", "a_storm", "o_storm", "de_earth"]   # with nobody to fight they stay with their army on foot
const FLYERS := ["e_frost"] + WAITS
func _flyer_pushes_on() -> void:
	for id in FLYERS:   # its army is far behind: it strikes who passes below, never goes after them and doesn't go on to the tower alone
		battle()
		mine("o_earth", 3, 0, {"spd": 0.0})
		var f := mine(id, 40)
		var g := foe("o_earth", 46)
		var z := [far(f), 0.0]
		play(6, func():
			z[1] = maxf(z[1], z[0] - far(f))
			z[0] = maxf(z[0], far(f)))
		ok(z[1] < 0.2, said("%s never goes back after a Grunt that walked past (%.1f m)" % [f.name, z[1]]))
		ok(far(f) < 50 == (id in WAITS) and g.hp < 1e5, said("%s strikes it in passing and %s (%.0f)" % [f.name, "waits for its army" if id in WAITS else "flies on", far(f)]))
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

func _front_first() -> void:
	battle()
	var g := mine("o_earth", 40, -5)
	var ahead := foe("o_earth", 47, -5, {"spd": 0.0})
	var level := foe("o_earth", 42, 5, {"spd": 0.0})
	play(0.3)
	ok(g.tg == level, said("a unit goes for the enemy level with it, not for the one further on"))
	play(3)
	ok(g.atk > 0 and level.hp < 1e5 and ahead.hp == 1e5, said("and fights it"))

func _flyer_and_army() -> void:
	for id in WAITS:
		battle()   # up to its front line and no further
		st.sides[1 - S].towerHp = 1e7
		var f := mine(id, 30)
		var g := mine("o_earth", 50, 0, {"spd": 0.0})
		play(6)
		ok(absf(far(f) - 50) < 1.5, said("%s waits at its front line (%.0f)" % [f.name, far(f)]))
		battle()   # back to it when it fights close by
		f = mine(id, 53)
		g = mine("o_earth", 40, 0, {"dmg": 0.0})
		var e := foe("o_earth", 42, 0, {"dmg": 0.0})
		play(4)
		ok(f.tg == e and e.hp < 1e5, said("%s turns back to the fight at its front line" % f.name))
		battle()   # not within the tower's reach alone
		st.sides[1 - S].towerHp = 1e7
		f = mine(id, st.laneLen - 12.0)
		mine("o_earth", 3, 0, {"spd": 0.0})
		play(5)
		ok(far(f) < st.laneLen - float(C.towerRng), said("%s leaves the tower's reach (%.0f)" % [f.name, far(f)]))
		mine("o_earth", st.laneLen - 2.0)
		play(6)
		ok(far(f) > st.laneLen - 12, said("%s goes for the tower with its army (%.0f)" % [f.name, far(f)]))
	battle()   # its own tower is struck
	st.sides[S].towerHp = 1e7
	var w := mine("o_storm", 60)
	mine("o_earth", 20, 7, {"spd": 0.0}).vanishT = 1e6
	var t := foe("o_earth", 2, -7)
	play(9)
	ok(t.hp < 1e5, said("a flyer comes home when its tower is struck (%.0f)" % far(w)))

# Frostwings fly for the enemy from the moment they come out, past their own army or a tower away from it, and strike who they meet
func _frostwing_goes() -> void:
	if crowd: return   # (it stands among enemies that can't be aimed at)
	for players in [1, 2]:
		battle(players)
		st.sides[1 - S].towerHp = 1e7
		st.sides[S].towerHp = 1e7
		mine("o_earth", 25, 0, {"spd": 0.0})
		var f := mine("e_frost", 6)
		foe("o_earth", 2, 4, {"spd": 0.0, "dmg": 0.0})   # at its own tower, which calls the other flyers home
		var slow := [INF, far(f)]
		play((st.laneLen - 10.0) / f.spd, func():
			slow[0] = minf(slow[0], far(f) - slow[1])
			slow[1] = far(f))
		ok(slow[0] > f.spd * C.dt * 0.99, said("a Frostwing flies on at its own speed in every tick, %d players (%.2f of %.2f m, at %.0f)" % [players, slow[0], f.spd * C.dt, far(f)]))
		play(3)
		ok(f.struck is Vector3 and f.struck.z == 2, said("and strikes the tower, %d players (%.0f)" % [players, far(f)]))
	battle()   # Dive: over whoever stands in front, to the archer behind, with its own army far back
	mine("o_earth", 3, 0, {"spd": 0.0})
	var d := mine("e_frost", 30)
	var front := foe("o_earth", 50, 0, {"spd": 0.0, "dmg": 0.0})
	var back := foe("e_storm", 58, 0, {"spd": 0.0, "dmg": 0.0})
	var dives := [0, null]
	play(5, func():
		for x in st.fx:
			if x.k == "ab" and x.a == "dive" and not is_same(x, dives[1]): 
				dives[0] += 1
				dives[1] = x)
	ok(d.tg == back and back.hp < 1e5 and front.hp == 1e5 and dives[0] == 1, said("it dives over the front line for the back line, once (%.0f, %d dives)" % [far(d), dives[0]]))

func _flyers_alone() -> void:
	if crowd: return   # (the crowd is on foot)
	battle()
	var f := mine("b_storm", 40)
	var g := foe("o_earth", 46, 0, {"hp": 60.0})
	play(8)
	ok(g.dead, said("an army of only flyers stays over the enemy it strikes"))
	ok(far(f) > 45, said("and flies on when there is none (%.0f)" % far(f)))

func _keeps_up() -> void:
	if crowd: return
	battle()   # one that strikes from further off doesn't lose whoever walks out of its reach
	var f := mine("o_storm", 40)
	var g := foe("o_earth", 46)
	play(8)
	ok(g.hp < 1e5 and absf(far(f) - far(g)) < 14.0, said("a Wyvern Rider of an army of only flyers keeps up with a Grunt (%.0f, %.0f)" % [far(f), far(g)]))

# its army had units on the ground, and they fell
func _army_fell() -> void:
	if crowd: return   # (the crowd is on foot)
	for id in FLYERS:
		for quick in [false, true]:   # a Pauper is the quickest of the ordinary walkers, 7.5 m a second
			battle()
			mine("o_earth", 60).dead = true
			var f := mine(id, 80)
			var e := foe("o_earth", 70, 0, {"spd": 7.5 if quick else 6.5, "dmg": 0.0})
			play(4.5 if not quick else 5.5)
			ok(e.hp < 1e5 and Sim.dist(f, e) <= f.reachOf(e) + 1.0, said("%s catches a unit 10 m past it at %.1f m a second (%.0f, %.0f)" % [f.name, e.spd, far(f), far(e)]))
	battle()   # further back than it looks
	mine("o_earth", 60).dead = true
	var w := mine("u_shadow", 90)
	var g := foe("o_earth", 40, 0, {"spd": 0.0})
	play(7)
	ok(g.hp < 1e5, said("a flyer goes back for an enemy 50 m past it (%.0f)" % far(w)))
	battle()   # the next of its army walk out behind the one it is after
	mine("o_earth", 60).dead = true
	w = mine("u_shadow", 80)
	g = foe("o_earth", 74)
	play(1)
	mine("o_earth", 3)
	play(3)
	ok(w.tg == g and Sim.dist(w, g) <= w.reachOf(g) + 1.0, said("it stays after its enemy when new units leave the base (%.0f, %.0f)" % [far(w), far(g)]))

# Only flyers left of an army, and nobody to strike: they go for the tower, in the same round (Evan, 2026-12-28: "when my opponents wave only had
# wyvern riders left they just stood still and didnt go towards my tower"). Its last one on the ground may fall ahead of them, behind them or in co-op
func _last_ones() -> void:
	if crowd: return   # (the crowd is on foot)
	for id in FLYERS:
		for players in [1, 2]:
			for x in [30.0, 62.0]:
				battle(players)
				st.sides[1 - S].towerHp = 1e7
				var f := mine(id, 50)
				var g := mine("o_earth", x, 0, {"spd": 0.0})
				if id in WAITS: play(2)   # (a Frostwing would be on its way)
				var was := far(f)
				ok(st.round == 1 and was < 63.5, said("%s waits for its army while that lives (%.0f)" % [f.name, was]))
				g.dead = true
				var stood := [0.0, was]
				play(13, func():
					if absf(far(f) - stood[1]) < 0.01 and not f.struck is Vector3: stood[0] += C.dt
					stood[1] = far(f))
				ok(st.round == 1 and f.struck is Vector3 and f.struck.z == 2 and stood[0] < 0.2, said("%s goes for the tower once its army fell, %d players (%.0f of %.0f, stood %.1f s)" % [f.name, players, far(f), st.laneLen, stood[0]]))
	battle()   # one in a tunnel still lives
	var w := mine("u_shadow", 50)
	var b := mine("o_earth", 50, 0, {"spd": 0.0})
	b.dugT = 1e3
	play(4)
	ok(absf(far(w) - 50) < 1.0, said("a flyer waits for a unit in its tunnel (%.0f)" % far(w)))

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
