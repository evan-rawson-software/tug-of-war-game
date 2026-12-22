# The last boss's second phase (Sim.gateBreaks): when it begins, what it does to the lane, and that the boss himself carries the
# rest of the tower's life, under both boss rules. And only the last boss has it.
extends "res://godot/tests/test.gd"

var st: Dictionary
var you: Sim.SideState
var foe: Sim.SideState

func run() -> bool:
	_only_the_last_boss()
	for rule in ["", "swarm", "laststand"]:
		_the_gate(rule)
		_he_falls(rule)
	_empty_tower()
	_last_stand()
	_a_new_base()
	return true

func battle(phase: String, rule := "") -> void:
	var rules := {}
	if phase != "": rules[phase] = true
	if rule != "": rules[rule] = true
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
	unit(0, 98.0, {"dmg": 5000.0})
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
func _last_stand() -> void:
	battle("warlord", "laststand")
	break_gate()
	ok(Sim.lastStand(st, foe) == 1.0, "Last Stand waits for its own mark")
	st.lord.hp = foe.towerMaxHp * GD.CFG.lastStandAt - 1
	empty_lane()
	Sim.tick(st, GD.CFG.dt)
	ok(Sim.lastStand(st, foe) == GD.CFG.lastStandDmg, "and comes when he is down to it")

func _a_new_base() -> void:
	battle("host")
	for i in 3: Sim.startRound(st); st.units = []; Sim.indexUnits(st); Sim.endRound(st)
	var had: Array = st.enemy.factions
	break_gate()
	ok(foe.placed.size() > 0 and foe.placed.all(func(b): return not had.has(b.def.faction)), "the second base is of other factions")
	ok(st.units.is_empty() and near(foe.towerHp, foe.towerMaxHp * GD.CFG.gateAt), "and the tower stands on at half life")
	empty_lane()
	unit(0, 98.0, {"dmg": 5000.0})
	Sim.tick(st, GD.CFG.dt)
	ok(st.phase == "over" and st.winner == 0, "which can then be broken")
