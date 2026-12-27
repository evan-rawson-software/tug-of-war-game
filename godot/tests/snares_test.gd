# The Shade Imps' snares (Evan, 2026-12-23: "The hook and imp snares"): when one is laid, how many and how far apart, who springs one and
# what it does, both paths, for either side and for two players of a team.
#   godot --headless --path . -s godot/tests/snares_test.gd
extends "res://godot/tests/test.gd"

const Abilities := preload("res://godot/sim/abilities.gd")
var C: Dictionary
var st: Dictionary

func run() -> bool:
	C = GD.CFG
	for side in 2:
		_laying(side)
		_springing(side)
		_who(side)
		_paths(side)
	_two_players()
	_over()
	return true

func battle(players := 1) -> void:
	var opts := {}
	if players > 1: opts.coop = [{"ids": [], "enemy": {"pool": [], "opening": [], "seed": 4}}]
	st = Sim.newBattle([], {"pool": [], "opening": [], "seed": 5}, {"echo": {"rounds": []}}.merged(opts))
	start()

func start() -> void:
	st.phase = "combat"; st.t = 0.0
	Sim.indexUnits(st); st.posIndex.load(st)

# metres from its own tower's end, so that a test reads the same for either side
func at(side: int, p: float) -> float:
	return p if side == 0 else float(C.laneLen) - p

func imp(owner: int, p: float, lat := 0.0, traits := {}, spd := 0.0) -> Sim.Unit:
	var spec: Dictionary = GD.DEF.de_shadow.unit.duplicate(true)
	spec.traits.merge(traits, true); spec.spd = spd; spec.dmg = 10.0; spec.hp = 1e5; spec["rad"] = 0.1; spec.ivl = 1e9
	var u := Sim.makeUnit(st, owner, spec, at(owner & 1, p), null, "Demons", "Shadow", false, lat)
	u.cd = 1e9
	return u

# an enemy of side: walks at spd and never strikes
func foe(side: int, p: float, lat := 0.0, o := {}) -> Sim.Unit:
	var u := Sim.makeUnit(st, 1 - side, {"name": "Foe", "kind": o.get("kind", "melee"), "hp": 1e4, "dmg": 1.0, "ivl": 1e9, "rng": 0.2, "spd": o.get("spd", 0.0), "dt": "Slashing", "at": "Light", "rad": 0.1,
		"traits": o.get("traits", {})}, at(side, p), null, null, null, false, lat)
	u.cd = 1e9
	return u

func run_for(secs: float, stop := func(): return false) -> void:
	for i in roundi(secs / 0.05):
		Sim.tick(st, 0.05)
		if stop.call() or st.phase != "combat": return

func next_round() -> void:
	st.phase = "build"; st.round += 1; st.fx.clear()
	start()

func put(side: int, p: float, lat := 0.0, wide := false, owner := -1) -> Dictionary:
	var by := imp(side if owner < 0 else owner, 1, 6.5)
	var s := {"by": by, "owner": by.owner, "foe": 1 - side, "pos": at(side, p), "lat": lat, "dmg": 15.0, "wide": wide}
	by.snared = st.round
	st.snares.append(s)
	return s

func _laying(side: int) -> void:
	battle()
	var u := imp(side, 40)
	run_for(0.5)
	ok(st.snares.is_empty(), "nothing is laid with nobody near (side %d)" % side)
	var e := foe(side, 40 + C.snareNear + 1.0)
	run_for(0.5)
	ok(st.snares.is_empty(), "nor while the enemy is too far")
	e.pos = at(side, 40 + C.snareNear - 0.5)
	run_for(0.2)
	ok(st.snares.size() == 1, "one is laid as an enemy comes near")
	ok(near(st.snares[0].pos, u.pos) and st.snares[0].owner == side and st.snares[0].foe == 1 - side, "where the Imp stands")
	ok(st.fx.any(func(f): return f.k == "ab" and f.a == "snare" and f.id == u.id), "and what draws it is told")
	u.pos = at(side, 48); e.pos = at(side, 50)
	run_for(1.0)
	ok(st.snares.size() == 1, "one a round")
	Sim.endRound(st)
	ok(st.snares.size() == 1, "it stays when the round ends")
	next_round()
	run_for(0.2)
	ok(st.snares.size() == 2, "and the next round it lays another")
	# apart from the others
	battle()
	put(side, 40)
	u = imp(side, 40 + C.snareGap - 0.5)
	foe(side, 40 + C.snareGap + 2.0)
	run_for(0.3)
	ok(st.snares.size() == 1, "not beside another of its side")
	u.pos = at(side, 40 + C.snareGap + 0.1)
	run_for(0.2)
	ok(st.snares.size() == 2, "but once it is past it")
	# at most so many
	battle()
	var first := put(side, 10)
	for i in int(C.snareMax) - 1: put(side, 14 + 4 * i)
	imp(side, 60); foe(side, 62)
	run_for(0.2)
	ok(st.snares.size() == int(C.snareMax), "never more than snareMax")
	ok(not st.snares.any(func(s): return is_same(s, first)), "the oldest one goes")
	ok(near(st.snares.back().pos, at(side, 60)), "for the new one")

func _springing(side: int) -> void:
	battle()
	put(side, 40)
	var e := foe(side, 43, 0.0, {"spd": 4.0})
	var g := foe(side, 44.2, 0.3, {"spd": 4.0})
	run_for(3.0, func(): return st.snares.is_empty())
	ok(st.snares.is_empty(), "an enemy that steps in springs it (side %d)" % side)
	ok(absf(e.pos - at(side, 40)) <= C.snareR, "once it is near enough")
	var hurt: float = 15.0 * float(GD.TYPE_TABLE.Slashing.Light)
	ok(near(e.hp, 1e4 - hurt) and near(g.hp, 1e4), "the first one is hurt, and no other")
	ok(e.stunT > C.snareHold - 0.06 and not (g.stunT > 0), "and held")
	ok(st.fx.any(func(f): return f.k == "ab" and f.a == "snap" and f.on == e.id), "and what draws it is told")
	ok(near(st.sides[side].dealt.Slashing, hurt), "its owner is credited")
	var p := e.pos
	run_for(C.snareHold - 0.2)
	ok(absf(e.pos - p) < 0.2, "held, it doesn't move")
	run_for(0.5)
	ok(absf(e.pos - p) > 0.3, "then it goes on")
	# a unit that is held springs no other
	battle()
	put(side, 40); put(side, 40.5, 0.5)
	e = foe(side, 40.2, 0.2)
	run_for(0.2)
	ok(st.snares.size() == 1, "one that is held doesn't spring the next")
	run_for(C.snareHold)
	ok(st.snares.is_empty(), "until it can move again")
	battle()
	put(side, 40)
	e = foe(side, 40.2)
	e.frozenT = 1.0
	run_for(0.5)
	ok(st.snares.size() == 1, "nor one that is frozen")
	# the Imp may be long dead
	battle()
	var s := put(side, 40)
	s.by.dead = true
	e = foe(side, 40.5)
	run_for(0.1)
	ok(e.hp < 1e4 and e.stunT > 0, "it works on after its Imp has fallen")

func _who(side: int) -> void:
	battle()
	put(side, 40)
	foe(side, 40, 0.0, {"kind": "flying"})
	var dug := foe(side, 40)
	dug.dugT = 5.0
	Sim.makeUnit(st, side, {"name": "Friend", "kind": "melee", "hp": 100, "dmg": 1.0, "ivl": 9.0, "rng": 0.2, "spd": 0.0, "dt": "Slashing", "at": "Light", "traits": {}}, at(side, 40), null, null, null, false, 0.0)
	run_for(0.5)
	ok(st.snares.size() == 1, "flyers, tunnelling enemies and its own side pass (side %d)" % side)
	for t in [["a Titan", {"titan": 0.3}], ["one immune to stuns", {"unstoppable": true}]]:
		battle()
		put(side, 40)
		var e := foe(side, 40.3, 0.0, {"traits": t[1]})
		run_for(0.1)
		ok(st.snares.is_empty() and e.hp < 1e4 and not (e.stunT > 0), t[0] + " is hurt, not held")
	battle()
	put(side, 40)
	var lord := foe(side, 40.3)
	lord.lord = true
	Abilities.springSnares(st, [0.0, 0.0], [100.0, 100.0])
	ok(st.snares.is_empty() and lord.hp < 1e4 and not (lord.stunT > 0), "nor is the last boss")

func _paths(side: int) -> void:
	battle()
	var u := imp(side, 40, 0.0, {"wide": true})
	foe(side, 42)
	run_for(0.1)
	ok(st.snares.size() == 1 and st.snares[0].wide, "Wide snares are laid wide (side %d)" % side)
	battle()
	put(side, 40, 0.0, true)
	var near_ones := [foe(side, 40.2), foe(side, 41.5), foe(side, 40, 1.8), foe(side, 42.5), foe(side, 47)]
	var fly := foe(side, 40.5, 0.0, {"kind": "flying"})
	run_for(0.1)
	var held := near_ones.filter(func(e): return e.stunT > 0 and e.hp < 1e4)
	ok(held.size() == int(C.splashCap) and held == near_ones.slice(0, 3), "and catch the nearest up to the splash cap")
	ok(not (fly.stunT > 0), "never a flyer")
	var b := Sim.Building.new()
	b.def = GD.DEF.de_shadow; b.level = 4
	var s: Sim.SideState = st.sides[side]
	for x in [["A", "wide"], ["B", "soulFeast"]]:
		b.path = x[0]
		ok(Sim.truthy(Sim.effectiveSpec(s, b).traits.get(x[1])), "path %s sets %s" % x)
	b.path = null
	ok(not Sim.truthy(Sim.effectiveSpec(s, b).traits.get("wide")) and Sim.truthy(Sim.effectiveSpec(s, b).traits.get("snare")), "and neither without a path")

func _two_players() -> void:
	battle(2)
	ok(st.players == 2, "two players")
	for i in int(C.snareMax): put(0, 10 + 4 * i, -3.0, false, 0)
	imp(2, 60, 3.0); foe(0, 62, 3.0)
	run_for(0.2)
	ok(st.snares.size() == int(C.snareMax) + 1, "each player has their own snareMax")
	ok(st.snares.filter(func(s): return s.owner == 2).size() == 1, "and their own snares")
	battle(2)
	put(0, 40, 0.0, false, 0)
	imp(2, 41); foe(0, 43)
	run_for(0.2)
	ok(st.snares.size() == 1, "a partner's snare counts for how far apart they lie")

# a whole battle with Imps on both sides comes out the same twice, and a new one starts with a clean road
func _over() -> void:
	var ends := []
	for k in 2:
		var ids := ["de_shadow", "h_fire"]
		st = Sim.newBattle(ids, {"pool": ["de_shadow", "o_earth", "h_earth"], "opening": ["de_shadow"], "seed": 9, "factions": [], "elements": []}, {})
		ok(st.snares.is_empty(), "a new battle starts with none")
		var most := 0
		for r in 8:
			for id in ids:
				if not st.sides[0].placed.any(func(b): return b.def.id == id):
					for x in 8:
						if Sim.place(st, 0, id, x, 1 if id == "h_fire" else 4) != null: break
			if st.phase != "build": break
			Sim.startRound(st)
			while st.phase == "combat":
				Sim.tick(st, C.dt)
				for o in 2: most = maxi(most, st.snares.filter(func(s): return s.owner == o).size())
		ok(most > 0 and most <= int(C.snareMax), "snares were laid, never more than the most (%d)" % most)
		ends.append([st.round, st.sides[0].towerHp, st.sides[1].towerHp, st.snares.map(func(s): return [s.pos, s.lat])])
	ok(ends[0] == ends[1], "the same battle twice")
