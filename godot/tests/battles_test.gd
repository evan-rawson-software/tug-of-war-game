# Battles between a player who buys at random and the enemy: every one ends in good order, whatever is built. Then the upgrade paths
# (Evan, 2026-12-19): each of them changes its units, levels after the pick grow it, and the enemy picks the best fit.
# args: how many battles (12)
extends "res://godot/tests/test.gd"

const Value := preload("res://godot/bots/value_bot.gd")

func run() -> bool:
	_random(int(args[0]) if args.size() else 20)
	_paths()
	_path_rules()
	_lane_end()
	_let_go()
	return true

# a battle that is over and dropped leaves nothing in memory: units that fell fighting each other used to hold on to one another for good
func _let_go() -> void:
	var fight := func(k: int) -> void:
		var st := Sim.newBattle(["h_fire", "u_earth", "e_storm", "b_light"], Sim.rollEnemy(k))
		Value.fight(st, Value.Rand.new(k), ["h_fire", "u_earth", "e_storm", "b_light"])
	fight.call(1)
	var was := Performance.get_monitor(Performance.OBJECT_COUNT)
	for k in 4: fight.call(k)
	ok(Performance.get_monitor(Performance.OBJECT_COUNT) == was, "nothing is left of four battles: %d objects" % (Performance.get_monitor(Performance.OBJECT_COUNT) - was))

# a unit summoned past the end of the lane is back on it after its turn, also when it only stands there: after a tick the
# units around it are where they'd be had it been summoned at the very end
func _lane_end() -> void:
	var L := float(GD.CFG.laneLen)
	var after := []
	for past in [0.0, 1.0]:
		var st := Sim.newBattle(["h_fire"], Sim.rollEnemy(1))
		Sim.startRound(st)
		var a: Sim.Unit = Sim.summon(st, 0, "gobling", L - 1.5, null, 2.0)
		var b: Sim.Unit = Sim.summon(st, 1, "gobling", L + past, null, 2.0)
		a.cd = 1.0
		b.cd = 1.0
		b.tg = a
		b.tt = 1.0
		Sim.tick(st, float(GD.CFG.dt))
		after.append([a.pos, a.lat, b.pos, b.lat])
	ok(after[0] == after[1], "a unit summoned past the lane's end is put back at once: %s" % [after])

func buy(st: Dictionary, r: Value.Rand, ids: Array) -> void:
	var side: Sim.SideState = st.sides[0]
	if st.round > 1 and r.next() < 0.5: Sim.upgradeMine(st, 0)
	for k in 20:
		var def: Dictionary = GD.DEF[ids[r.pick(ids.size())]]
		var at = spot(side, def) if side.gold >= Sim.cost(side, def) else null
		if at != null: ok(Sim.place(st, 0, def.id, at[0], at[1], at[2]) != null or Sim.usedUp(side, def), "placed where it can be")
	for b in side.placed.duplicate():
		if r.next() < 0.3: Sim.upgrade(st, 0, b.uid, "A" if r.next() < 0.5 else "B")

func _random(n: int) -> void:
	var over := 0
	var won := 0
	for s in range(1, n + 1):
		var r := Value.Rand.new(s)
		var left := GD.BUILDINGS.map(func(b): return b.id)
		var ids := range(6).map(func(_i): return left.pop_at(r.pick(left.size())))
		var st := Sim.newBattle(ids, Sim.rollEnemy(s))
		while st.phase != "over" and st.round < 60:
			buy(st, r, ids)
			Sim.startRound(st)
			var ticks := 0
			while st.phase == "combat" and ticks < 2000:
				Sim.tick(st, float(GD.CFG.dt))
				ticks += 1
			ok(ticks <= roundi(GD.CFG.roundTime / GD.CFG.dt) + 1, "a round ends in time")
			ok(st.units.all(func(u): return is_finite(u.hp) and is_finite(u.pos) and is_finite(u.lat) and u.pos >= 0 and u.pos <= GD.CFG.laneLen and absf(u.lat) <= GD.CFG.laneHalf), "every unit is on the lane")
			ok(st.sides.all(func(x): return is_finite(x.gold) and x.gold >= 0 and is_finite(x.towerHp)), "gold and towers are numbers")
		if st.phase == "over":
			over += 1
			won += int(st.winner == 0)
	ok(over >= 0.9 * n and won > 0 and won < over, "battles end, and both sides win some: %d of %d ended, %d won" % [over, n, won])

# a battle with one building of id at level L (on path p, or none), and a spawner touching it when it is an aura
func setup(id: String, L: int, p = null) -> Dictionary:
	var touch := "" if GD.DEF[id].kind == "spawner" else "h_earth" if id == "d_storm" else "h_fire"
	var ids := [id, "h_earth"] if touch in ["", "h_earth"] else [id, touch, "h_earth"]
	if id == "h_earth": ids = [id]
	var st := Sim.newBattle(ids, Sim.rollEnemy(3), {"player": {"head": {id: L - 1}}})
	var s: Sim.SideState = st.sides[0]
	s.gold = 1e6
	open_all(s)
	var b = Sim.place(st, 0, id, 2, 2)
	ok(b != null and b.level == L, "%s arrives at level %d (head start)" % [id, L])
	if p != null: ok(Sim.choosePath(st, 0, b.uid, p), "%s takes path %s" % [id, p])
	var o = null
	if touch != "":
		var def: Dictionary = GD.DEF[touch]
		for t in Sim.turns(def):
			for y in range(2, int(GD.CFG.gridH)):
				for x in range(2, int(GD.CFG.gridW)):
					var f := Sim.foot(def, t)
					if o == null and Sim.canPlace(s, def, x, y, t) and b in Sim.neighbors(s, {"uid": -1, "def": def, "x": x, "y": y, "w": f.x, "h": f.y, "rot": t}): o = Sim.place(st, 0, touch, x, y, t)
		ok(o != null, "a spawner touches " + id)
	return {"st": st, "s": s, "b": b, "o": o}
func spec(x: Dictionary) -> Array:
	var e = Sim.effectiveSpec(x.s, x.o if x.o != null else x.b)
	return [e.hp, e.dmg, e.ivl, e.rng, e.spd, e.traits]

func _paths() -> void:
	for d in GD.BUILDINGS:
		var x0 := setup(d.id, 4)
		for p in ["A", "B"]:
			var key: String = d.name + ", " + d.paths[p].name
			var x := setup(d.id, 4, p)
			var s: Sim.SideState = x.s
			ok(Sim.needsPath(x0.b, 4) and not Sim.needsPath(x.b, 4) and x.b.path == p, key + ": pending until picked")
			match d.id + p:
				"h_shadowB":
					var c = Sim.place(x.st, 0, "h_earth", 3, 1)
					ok(c != null and Sim.effectiveSpec(s, c).traits.get("cloak") and not x.b in Sim.neighbors(s, c), "Wider net reaches a diagonal spawner")
					var y := setup(d.id, 4, "A")
					c = Sim.place(y.st, 0, "h_earth", 3, 1)
					ok(c != null and not Sim.effectiveSpec(y.s, c).traits.get("cloak"), "no diagonal without Wider net")
				"e_lightA": ok(Sim.retriggered(s).size() >= 1, "Moonwell fires")
				"e_lightB": ok(Sim.place(x.st, 0, "h_earth", 1, 2, 1) != null and Sim.retriggered(s).size() == 2, "Twin wells fires two spawners")
				_:
					ok(spec(x0) != spec(x), key + ": changes its units")
					if d.id + p == "h_shadowA":
						var hid := Sim.makeUnit(x.st, 0, Sim.effectiveSpec(s, x.o), 50.0, null, null, null, false)
						var prey := Sim.makeUnit(x.st, 1, Sim.effectiveSpec(x0.s, x0.o), 51.0, null, null, null, false)
						var hard: float = Sim.blow(x.st, hid, prey).m
						hid.first = false
						ok(near(hard, (1 + float(d.paths.A.v)) * Sim.blow(x.st, hid, prey).m), key + ": the first attack only, twice as hard")
					if d.id + p == "d_stormB": ok(near(spec(x0)[2] / spec(x)[2], 1 + float(d.paths.B.v)) and spec(x0)[1] == spec(x)[1], key + ": units beside it attack faster, no harder")
					if d.paths[p].get("grow", false):
						var x5 := setup(d.id, 5, p)
						ok(near(Sim.pathVal(x5.b), d.paths[p].v * (1 + GD.CFG.pathGrow)) and spec(x5) != spec(x), key + ": grows with level 5")

func _path_rules() -> void:
	# upgrading to the path level needs a path, and the pick is written down for Echoes and co-op
	var rec := {"acts": [], "rounds": []}
	var st := Sim.newBattle(["h_fire"], Sim.rollEnemy(4), {"record": rec})
	var s: Sim.SideState = st.sides[0]
	s.gold = 1e6
	var b = Sim.place(st, 0, "h_fire", 3, 2)
	Sim.upgrade(st, 0, b.uid)
	Sim.upgrade(st, 0, b.uid)
	ok(b.level == 3 and not Sim.upgrade(st, 0, b.uid) and b.level == 3, "level 4 needs a path")
	ok(Sim.upgrade(st, 0, b.uid, "B") and b.level == 4 and b.path == "B", "level 4 with path B")
	ok(Sim.upgrade(st, 0, b.uid, "A") and b.path == "B", "the pick stays for the battle")
	ok(not Sim.choosePath(st, 0, b.uid, "A"), "no second pick")
	ok(rec.acts.map(func(a): return a.slice(1)) == [["place", "h_fire", 3, 2, 0], ["upgrade", b.uid], ["upgrade", b.uid], ["upgrade", b.uid, "B"], ["upgrade", b.uid]], "actions logged: " + str(rec.acts))
	ok(Sim.snapshot(s).b[0] == ["h_fire", 3, 2, 0, 5, 0, "B"], "a recorded base keeps the path: " + str(Sim.snapshot(s).b[0]))
	# the enemy picks the best fit the moment its buildings arrive at the path level, judged by what it has seen
	st = Sim.newBattle(["h_fire"], Sim.rollEnemy(5), {"enemy": {"startLevel": 4}})
	ok(st.sides[1].placed.size() and st.sides[1].placed.all(func(x): return x.path != null), "enemy buildings that arrive at level 4 have their paths")
	var pike := Sim.Building.new()
	pike.def = GD.DEF.h_earth
	pike.level = 4
	var none := {"Slashing": 0.0, "Piercing": 0.0, "Magic": 0.0, "Siege": 0.0, "Other": 0.0}
	st.round = 3
	st.ai.delay = 1
	st.history[1] = {"n": 10, "fly": 8, "dmg": none, "armor": {}, "kind": {"flying": 8, "melee": 2}}
	ok(EnemyAi.bestPath(st, 1, pike) == "B", "against flyers the Pikeyard takes Skyguard")
	st.history[1] = {"n": 10, "fly": 0, "dmg": none, "armor": {}, "kind": {"melee": 10}}
	ok(EnemyAi.bestPath(st, 1, pike) == "A", "against melee the Pikeyard takes Bristling line")
