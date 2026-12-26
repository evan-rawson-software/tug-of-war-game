# The last boss's second phase (Sim.gateBreaks): when it begins, what it does to the lane, and that the boss himself carries the
# rest of the tower's life, under each boss rule and under both at once (Twin Crowns). And only the last boss has it.
extends "res://godot/tests/test.gd"

var st: Dictionary
var you: Sim.SideState
var foe: Sim.SideState

func run() -> bool:
	_only_the_last_boss()
	for rule in ["", "swarm", "laststand", "swarm laststand"]:
		_the_gate(rule)
		_he_falls(rule)
	_empty_tower()
	for rule in ["laststand", "swarm laststand"]: _last_stand(rule)
	_the_report()
	_ashfall()
	_ashfall_co_op()
	_test_player_builds_on()
	return true

func battle(phase: String, rule := "") -> void:
	var rules := {}
	if phase != "": rules[phase] = true
	for id in rule.split(" ", false): rules[id] = true
	st = Sim.newBattle(["h_fire"], Sim.rollEnemy(5), {"enemy": {"rules": rules, "towerHp": 1700}})
	you = st.sides[0]; foe = st.sides[1]

func unit(side: int, pos: float, o := {}) -> Sim.Unit:
	var u := Sim.makeUnit(st, side, {"name": "Dummy", "kind": o.get("kind", "melee"), "hp": o.get("hp", 1e6), "dmg": o.get("dmg", 0.0), "ivl": 1.0, "rng": o.get("rng", 2.5), "spd": o.get("spd", 0.0),
		"dt": "Piercing", "at": "Medium", "rad": 0.8, "traits": o.get("traits", {})}, pos, null, null, null, false, 0.0)
	u.cd = 0
	return u

func empty_lane() -> void:
	Sim.startRound(st)
	st.units = st.units.filter(func(u): return u.lord)
	Sim.indexUnits(st)

# breaks the gate with one blow at the tower, and returns the round it was in
func break_gate() -> int:
	empty_lane()
	foe.towerHp = foe.towerMaxHp * GD.CFG.gateAt + 10
	unit(0, st.laneLen - 2.0, {"dmg": 5000.0})
	unit(1, 50.0)
	var r: int = st.round
	Sim.tick(st, GD.CFG.dt)
	return r

func _only_the_last_boss() -> void:
	var r: Dictionary = Run.newRun(4)
	r.phase = "loadout"
	if r.pool.is_empty(): Run.addToPool(r, "h_fire")
	for row in r.map.floors:
		for n in row:
			if n.get("enemy") == null: continue
			r.at = n.id
			var s: Dictionary = Run.battleSetup(r, [r.pool[0].key])
			var rules: Dictionary = s.opts.enemy.get("rules", {})
			ok(rules.has(GD.RUN.BOSS_PHASE.id) == (n.type == "boss"), "a second phase only for the last boss, not a " + n.type)
			if n.type == "boss": ok(rules.has(n.enemy.rule), "and his rule stays")

func _the_gate(rule: String) -> void:
	battle("warlord", rule)
	var r := break_gate()
	ok(st.phase == "build" and st.round == r + 1, "the round ends as the gate bursts")
	ok(st.units.size() == 1 and st.units[0].lord and st.units[0].side == 1, "the lane is empty but for the boss")
	ok(near(foe.towerHp, foe.towerMaxHp * GD.CFG.gateAt) and near(st.lord.hp, foe.towerHp) and near(st.lord.maxHp, foe.towerHp), "he has what was left of the tower's life, however hard the blow")
	battle("", rule)
	break_gate()
	ok(st.phase == "over" and st.winner == 0, "without the phase the same blow wins")

func _he_falls(rule: String) -> void:
	battle("warlord", rule)
	break_gate()
	empty_lane()
	unit(0, st.lord.pos - 2.0, {"dmg": 700.0})
	var was: float = foe.towerHp
	for i in 5: Sim.tick(st, GD.CFG.dt)
	ok(foe.towerHp < was and near(foe.towerHp, st.lord.hp), "his life is the tower's life")
	for i in 200: if st.phase == "combat": Sim.tick(st, GD.CFG.dt)
	ok(st.phase == "over" and st.winner == 0 and foe.towerHp == 0.0, "he falls and the battle is won")

func _empty_tower() -> void:
	battle("warlord")
	break_gate()
	empty_lane()
	st.lord.pos = 40.0; st.lord.spd = 0.0
	var a := unit(0, 97.0, {"spd": 6.0, "dmg": 50.0})
	var g := unit(0, 85.0, {"kind": "flying", "spd": 6.0, "dmg": 50.0, "traits": {"towerDive": true}})
	var was: float = foe.towerHp
	for i in 100: Sim.tick(st, GD.CFG.dt)
	ok(near(a.hp, a.maxHp), "the empty tower doesn't shoot")
	ok(near(foe.towerHp, st.lord.hp) and near(was, foe.towerHp), "nor can it be hurt")
	ok(a.pos < 90.0, "whoever stood at it turns back to the boss")
	for i in 290: if st.phase == "combat": Sim.tick(st, GD.CFG.dt)
	ok(g.pos < 50.0 and st.lord.hp < st.lord.maxHp, "a tower diver goes for him too")
	var v: float = st.lord.hp
	foe.levels = {"Earth": 6, "Shadow": 6, "Humans": 6, "Light": 6}
	if st.phase == "combat": Sim.endRound(st)
	Sim.startRound(st)
	ok(near(st.lord.hp, v) and st.lord.shield == 0.0, "his army's bonuses are not his")

# Last Stand counts his life as the tower's
func _last_stand(rule: String) -> void:
	battle("warlord", rule)
	break_gate()
	ok(Sim.lastStand(st, foe) == 1.0, "Last Stand waits for its own mark")
	st.lord.hp = foe.towerMaxHp * GD.CFG.lastStandAt - 1
	empty_lane()
	Sim.tick(st, GD.CFG.dt)
	ok(Sim.lastStand(st, foe) == GD.CFG.lastStandDmg, "and comes when he is down to it")

# Ashfall: with the gate, each base loses the building that did the most damage and gets back all its gold
func put(si: int, ids: Array) -> Array:
	var s = st.sides[si]
	s.gold = 50000.0
	for id in ids:
		var done := false
		for r in 4:
			for at in s.unlocked.keys():
				if not done and Sim.canPlace(s, GD.DEF[id], at.x, at.y, r): done = Sim.place(st, si, id, at.x, at.y, r) != null
	ok(s.placed.size() >= ids.size(), "they stand")
	return s.placed.slice(-ids.size())

func _ashfall() -> void:
	ok(GD.RUN.ASHFALL.on, "Ashfall is on")
	for on in [true, false]:
		st = Sim.newBattle(["h_fire", "o_earth", "a_light"], Sim.rollEnemy(5), {"enemy": {"rules": {"warlord": true}}})
		you = st.sides[0]; foe = st.sides[1]
		var bs := put(0, ["h_fire", "o_earth", "a_light"])
		Sim.upgrade(st, 0, bs[0].uid)
		var spent: float = bs[0].spent
		ok(spent > GD.DEF["h_fire"].cost, "an upgrade counts as spent")
		bs[0].dmgDone = 900.0; bs[1].dmgDone = 1300.0; bs[2].dmgDone = 5000.0
		bs[1].over = 1000.0   # past what its targets had left: the damage list shows 300, and Ashfall goes by the list (critic pass 20)
		var theirs: Array = foe.placed.filter(func(b): return b.def.kind == "spawner")
		theirs[0].dmgDone = 700.0
		var n: int = foe.placed.size()
		GD.RUN.ASHFALL.on = on
		you.gold = 0.0
		break_gate()
		GD.RUN.ASHFALL.on = true
		var pay := 0.0
		for l in you.lastIncome: pay += l[1]
		if not on:
			ok(near(you.gold, pay) and you.placed.size() == 3 and you.burnt == null and foe.placed.size() == n, "switched off, both bases stand")
			continue
		ok(is_same(you.burnt, bs[0]) and you.placed.size() == 2 and not you.placed.has(bs[0]), "the unit building with the most damage burns, not an aura")
		ok(near(you.gold, spent + pay), "all the gold spent on it is back, beside the round's income")
		ok(not you.cells.values().has(bs[0].uid), "its tiles are free")
		ok(you.counts.get("Humans", 0) == 0, "it no longer counts for bonuses")
		var at: Vector2i = you.unlocked.keys().filter(func(c): return Sim.canPlace(you, GD.DEF["h_fire"], c.x, c.y))[0]
		ok(Sim.place(st, 0, "h_fire", at.x, at.y) == null, "and it can't be built again in this battle")
		ok(is_same(foe.burnt, theirs[0]) and foe.placed.size() >= n - 1 and not foe.placed.has(theirs[0]), "his base loses its best too")
	# your only unit building, or one that did nothing, is spared
	st = Sim.newBattle(["h_fire", "a_light"], Sim.rollEnemy(5), {"enemy": {"rules": {"warlord": true}}})
	you = st.sides[0]; foe = st.sides[1]
	put(0, ["h_fire"])[0].dmgDone = 900.0
	break_gate()
	ok(you.burnt == null and you.placed.size() == 1, "nobody faces him without units")
	ok(foe.burnt == null, "a base that did no damage loses nothing")

# the test player builds around another building once Ashfall took the one it led with (it used to stop building, and lost)
func _test_player_builds_on() -> void:
	var bot = load("res://godot/bots/smart_bot.gd").new()
	var ids := ["h_fire", "o_earth", "e_storm"]
	st = Sim.newBattle(ids, Sim.rollEnemy(5), {"enemy": {"rules": {"warlord": true}}})
	you = st.sides[0]; foe = st.sides[1]
	put(0, ids)
	var lead: Sim.Building = you.placed.filter(func(b): return is_same(b.def, bot.carry_def(ids)))[0]
	lead.dmgDone = 900.0
	break_gate()
	you.gold = 5000.0
	bot.build(st, ids)
	ok(is_same(you.burnt, lead) and you.gold < 3000.0, "the test player builds on without the building that burned (%d of 5,000 gold left)" % you.gold)

# in co-op every player's base has its own fire
func _ashfall_co_op() -> void:
	st = Sim.newBattle(["h_fire", "o_earth"], Sim.rollEnemy(5), {"enemy": {"rules": {"warlord": true}}, "coop": [{"ids": ["d_frost", "e_storm"], "enemy": Sim.rollEnemy(6), "player": {}, "foe": {}}]})
	you = st.sides[0]; foe = st.sides[1]
	var a := put(0, ["h_fire", "o_earth"]); var b := put(2, ["d_frost", "e_storm"])
	a[1].dmgDone = 500.0; b[0].dmgDone = 200.0
	st.sides[2].gold = 0.0
	break_gate()
	ok(is_same(you.burnt, a[1]) and is_same(st.sides[2].burnt, b[0]), "each player loses their own best building")
	ok(st.sides[2].gold >= b[0].spent, "and gets their own gold back")

# the battle report lists him among his buildings, by damage
func _the_report() -> void:
	var c = load("res://godot/battle_ui/battle_controller.gd").new()
	var setup: Dictionary = c.sample_setup(3)
	setup.opts.enemy = {"rules": {"warlord": true}}
	c.start(setup, {})
	st = c.st; you = st.sides[0]; foe = st.sides[1]
	ok(c.report().erows.size() == foe.placed.size(), "no row for him while his gate stands")
	break_gate()
	empty_lane()
	foe.placed[0].dmgDone = 40.0; foe.placed[0].kills = 1
	unit(0, st.lord.pos - 2.0, {"hp": 50.0})
	unit(0, st.lord.pos - 3.0)
	for i in 100: if st.phase == "combat": Sim.tick(st, GD.CFG.dt)
	st.phase = "over"; st.winner = 1
	var rows: Array = c.report().erows
	ok(rows.size() == foe.placed.size() + 1 + int(foe.burnt != null) and rows[0].name == st.lord.name, "the last boss heads the list")
	ok(rows[0].dmg > 40.0 and near(rows[0].dmg, foe.champCount.counts()[0]) and rows[0].kills == 1, "with his own damage and kills")
	ok(range(1, rows.size()).all(func(i): return rows[i].dmg <= rows[i - 1].dmg), "by damage")
	ok(c.report().beat.begins_with(st.lord.name + " did the most damage") and c.report().beat.count(st.lord.name) == 1, "what beat you counts him once: " + c.report().beat)
	# what Ashfall took keeps its row, with a flame
	st.phase = "build"
	put(0, [st.sides[0].loadout.filter(func(d): return d.kind == "spawner")[0].id])[0].dmgDone = 77.0
	Sim.ashfall(st)
	var mine: Array = c.report().rows
	ok(mine.filter(func(r): return r.burnt).size() == 1 and mine[0].burnt and near(mine[0].dmg, 77.0), "the burnt building keeps its row")
