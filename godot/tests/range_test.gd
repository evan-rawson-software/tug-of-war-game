# The tower outranges every unit (Evan, first playtest): whatever path, level, neighbour or relic raises a unit's range,
# it stops short of the tower's, and a path that says how long it grows (growTo) says so truthfully.
# Run: godot --headless --path . -s godot/tests/range_test.gd
extends SceneTree

const Sim := preload("res://godot/sim/sim.gd")
const GD := preload("res://godot/sim/game_data.gd")

const SEEN := 15   # no battle takes a building to a higher level, so a card needn't say what stops growing after it

var fails := 0
func ok(c: bool, m: String) -> void:
	if not c: fails += 1; printerr("FAIL: ", m)

func reach(side, b, path: String, level: int) -> float:
	b.path = path if level >= int(GD.CFG.pathLevel) else null
	b.level = level
	return Sim.effectiveSpec(side, b).rng

func _init() -> void:
	GD.ensure()
	var most: float = GD.CFG.towerRng - GD.CFG.rangeGap
	ok(most < GD.CFG.towerRng, "the cap is short of the tower")
	var n := 0
	for id in GD.DEF:
		var def: Dictionary = GD.DEF[id]
		if def.kind != "spawner": continue
		var st := Sim.newBattle([id], Sim.rollEnemy(1))
		var side = st.sides[0]
		side.gold = 1e9; side.rules = {"skyhook": true, "pennant": true}
		_put(st, id)
		ok(side.placed.size() == 1, "%s placed" % def.name)
		var b = side.placed[0]
		for p in ["A", "B"]:
			var top := int(GD.CFG.pathLevel)
			for lv in range(1, 31):
				var r := reach(side, b, p, lv); n += 1
				ok(r <= most, "%s, path %s at level %d reaches %s" % [def.name, p, lv, r])
				if lv > top and r > reach(side, b, p, lv - 1): top = lv
			if reach(side, b, p, int(GD.CFG.pathLevel)) > reach(side, b, p, int(GD.CFG.pathLevel) - 1):
				ok(int(def.paths[p].get("growTo", 0)) == (top if top <= SEEN else 0), "%s: the range stops growing at level %d" % [def.paths[p].name, top])
	# level 12 archers with Longbow, on the lane
	var bt := Sim.newBattle(["e_storm"], Sim.rollEnemy(3))
	bt.sides[0].gold = 1e9
	_put(bt, "e_storm")
	var bow = bt.sides[0].placed[0]; bow.level = 12; bow.path = "B"
	Sim.startRound(bt)
	var mine := 0
	for u in bt.units:
		if u.side == 0: mine += 1
		ok(u.rng <= most, "%s on the lane reaches %s" % [u.name, u.rng])
	ok(mine > 0, "archers on the lane")
	print("range test: %d specs, %d failures" % [n, fails])
	quit(1 if fails else 0)

func _put(st: Dictionary, id: String) -> void:
	for y in int(GD.CFG.gridH): for x in int(GD.CFG.gridW):
		if st.sides[0].placed.is_empty() and Sim.canPlace(st.sides[0], GD.DEF[id], x, y): Sim.place(st, 0, id, x, y)
