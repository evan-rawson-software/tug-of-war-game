# Checks the battlefields: which one each stop gets (run/lands.gd), that a save and a co-op team get the same one, that a battle goes
# the same way on any of them, that each lies under the whole lane in every size of it (battle/lands/), and that Ink Legend's colours can
# undo the light of each, in the battle and on its minimap (ink/ink.gd tone()).
extends "res://godot/tests/test.gd"

const Lands := preload("res://godot/run/lands.gd")
const Coop := preload("res://godot/run/coop.gd")
const Trace := preload("res://godot/tests/scripted.gd")
const L := preload("res://godot/battle/battle_lane.gd")
const View := preload("res://godot/battle/battle_view.tscn")
const Board := preload("res://godot/battle_ui/base_board.gd")
const Ink := preload("res://godot/ink/ink.gd")

class Warnings extends Logger:
	var n := 0
	func _log_error(_f: String, _file: String, _line: int, _code: String, why: String, _notify: bool, type: int, _bt: Array[ScriptBacktrace]) -> void:
		if type == ERROR_TYPE_WARNING and "Ink Legend" in why: n += 1

func run() -> bool:
	_map()
	_setup()
	_results()
	await process_frame
	for id in Lands.ALL: await _field(id)
	return true

func _map() -> void:
	ok(Lands.HOME.keys().size() == GD.FACTIONS.size() and GD.FACTIONS.all(func(f): return Lands.HOME.has(f)), "every faction has its ground")
	var all_five := 0
	for s in 150:
		var r := Run.newRun(4000 + s)
		var d := Lands.deal(r.map.floors)
		var met := {}
		for row in r.map.floors:
			for n in row:
				ok(d.has(int(n.id)) == Run.isFight(n), "every fight has a battlefield, and nothing else")
				if not Run.isFight(n): continue
				met[d[int(n.id)]] = true
				if Lands.BOSS.has(n.type): ok(d[int(n.id)] == Lands.BOSS[n.type], "the bosses stand on their own")
				for m in _next_fights(r, n): ok(d[int(m.id)] != d[int(n.id)], "seed %d: never the same battlefield twice in a row" % (4000 + s))
		if met.size() == 5: all_five += 1
		ok(Lands.deal(JSON.parse_string(JSON.stringify(r.map)).floors) == d, "a loaded run has the same ones")
	ok(all_five >= 140, "nearly every map has all five (%d of 150)" % all_five)

func _next_fights(r: Dictionary, n: Dictionary) -> Array:
	var out := []
	for id in n.next:
		var m = Run.node(r, id)
		if Run.isFight(m): out.append(m)
		else: out += _next_fights(r, m)
	return out

func _setup() -> void:
	var r := Run.newRun(31)
	for id in GD.BUILDINGS.slice(0, 3).map(func(b): return b.id): Run.addToPool(r, id)
	var n: Dictionary = r.map.floors[0][0]
	r.phase = "loadout"; r.at = n.id
	ok(Run.battleSetup(r, r.pool.map(func(p): return p.key)).enemy.land == Lands.deal(r.map.floors)[int(n.id)], "the battle is told its battlefield")
	var c := Coop.newCoop(77, ["Ann", "Bo"])
	for one in c.runs: ok(Lands.deal(one.map.floors) == Lands.deal(c.map.floors), "a team shares one map of them")

# the battlefield is drawn, never played: the same battle to the last unit
func _results() -> void:
	var prints := {}
	for id in [""] + Lands.ALL:
		var en: Dictionary = Sim.rollEnemy(5)
		if id != "": en.land = id
		var st := Sim.newBattle(["h_fire", "h_earth", "o_earth"], en, {})
		for q in 3:
			st.sides[0].gold = 500.0
			for b in ["h_fire", "o_earth"]:
				for y in 7: for x in 7:
					if Sim.canPlace(st.sides[0], GD.DEF[b], x, y, 0): Sim.place(st, 0, b, x, y, 0)
			Sim.startRound(st)
			for k in 500:
				if st.phase == "combat": Sim.tick(st, L.DT)
		prints["%s %s %d %d" % [st.sides[0].towerHp, st.sides[1].towerHp, st.nextUnit, st.tickN]] = true
	ok(prints.size() == 1, "the same battle on every battlefield (%s)" % [prints.keys()])

func _field(id: String) -> void:
	var v = View.instantiate(); root.add_child(v)
	v.auto_draw = false
	v.set_base_box(Board.world_box())
	var counts := []
	for players in [1, 4, 2, 1, 4, 1]:
		var en: Dictionary = Sim.rollEnemy(11 + players); en.land = id
		var o := {"twists": ["scorch", "fog"] if players == 2 else []}
		if players > 1: o.coop = range(players - 1).map(func(i): return {"ids": ["o_fire", "u_earth"], "enemy": Sim.rollEnemy(31 + i), "player": {}, "foe": {}})
		var st := Sim.newBattle(["h_fire", "o_earth"], en, o)
		v.show_battle(st)
		var what := "%s, %d players: " % [id, players]
		var f = v.field
		ok(v.land == id, what + "it is the one asked for")
		_tones(v, what)
		var x1: float = L.foe_x(st.laneLen)
		ok(f.towers[0].global_position.is_equal_approx(Vector3(L.TOWER_X[0], 0, 0)) and f.towers[1].global_position.is_equal_approx(Vector3(x1, 0, 0)), what + "the towers stand at the ends of the lane")
		for k in 41:
			var x := lerpf(L.TOWER_X[0], x1, k / 40.0)
			ok(minf(f.reach(x, -1), f.reach(x, 1)) >= L.wz(st.laneHalf), what + "the road is as wide as the lane at %.0f" % x)
		ok(f.road.get_parent() != null and f.road.mesh != null and f.road in f.map_parts(), what + "there is a road, and the minimap has it")
		var box: AABB = f.road.global_transform * f.road.get_aabb()
		ok(box.position.x <= L.TOWER_X[0] and box.end.x >= x1, what + "it runs from tower to tower")
		for i in 3: v.draw(0.05)
		f.set_teams(["#2f7fd8", "#e39400"]); f.set_teams(["#3d6fd6", "#cc4538"])
		v.set_access(players == 4, false)
		await process_frame; await process_frame
		if players == 1: counts.append([v.find_children("*", "", true, false).size(), Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT)])
	ok(counts[1][0] <= counts[0][0] * 1.3 and counts[2][0] <= counts[1][0] * 1.3 and counts[2][1] <= counts[1][1], "%s: laid again and again, nothing piles up (%s)" % [id, counts])
	# and back to the meadow
	v.set_land(""); ok(v.land == "" and v.field.road != null, id + ": and off it again")
	_tones(v, "the meadow after %s: " % id)
	v.queue_free(); await process_frame

# its picture's tone curve is one the ink shaders can undo, and the one they were last told of
func _tones(v, what: String) -> void:
	var said := Warnings.new(); OS.add_logger(said)
	var map: Environment = Environment.new(); map.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	if v.field.has_method("map_light"): v.field.map_light(map)
	var t := Ink.tone_of(v.env); var m := Ink.tone_of(map)
	OS.remove_logger(said)
	ok(said.n == 0, what + "a tone curve Ink Legend's colours can't undo")
	for q in [t, m]: ok(q.is_finite() and q.x > 0.0 and q.z > 0.0 and q.w > 0.0 and (q.y == 0.0 or q.y >= 1.0), what + "an odd curve, %s" % q)
	ok(Ink._tone[0] == t, what + "the ink shaders still undo another picture's curve")
