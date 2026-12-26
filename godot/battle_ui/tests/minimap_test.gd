# The battle's minimap: everything it has to show is inside its frame, at every size and every size of lane (co-op's is wider and
# longer; the enemy's tower, the road and the camera go with it); a click and a drag look at
# the right spot; its picture of the ground leaves out units, towers and ghosts; the line between the armies lies between
# them; and it draws through a fight without errors.
# Run: godot --headless --path . -s res://godot/battle_ui/tests/minimap_test.gd
extends SceneTree

class Catch extends Logger:
	var said := []
	func _log_error(_f, _file, _line, code, why, _e, _t, _b) -> void: said.append(why if why else code)

var catch := Catch.new()
var fails := 0
func ok(c: bool, what: String) -> void:
	if c: return
	fails += 1; print("FAIL ", what)

func _init() -> void:
	_run.call_deferred()

func frames(n := 3) -> void:
	for i in n: await process_frame

func _run() -> void:
	var Ctl = load("res://godot/battle_ui/battle_controller.gd")
	var Sim = load("res://godot/sim/sim.gd"); var GD = load("res://godot/sim/game_data.gd"); GD.ensure()
	var L = load("res://godot/battle/battle_lane.gd"); var Board = load("res://godot/battle_ui/base_board.gd")
	root.size = Vector2i(1920, 1080)
	var s = load("res://godot/battle_ui/battle_screen.tscn").instantiate(); root.add_child(s)
	var ctl = s.ctl
	for size in [Vector2i(1920, 1080), Vector2i(1280, 800), Vector2i(3840, 2160)]:
		for players in [1, 2, 4, 1]:
			root.size = size
			var x: Dictionary = Ctl.sample_setup(7)
			if players > 1: x.opts["coop"] = range(players - 1).map(func(i): return {"ids": ["o_fire", "u_earth"], "enemy": Sim.rollEnemy(31 + i), "player": {}, "foe": {}})
			s.start(x, {"record": {}}); await frames(5)
			var mm = s.hud.minimap
			var what := "%s, %d players: " % [size, players]
			var inside := Rect2(Vector2.ZERO, mm.size)
			ok(mm.size.x > 100 and mm.size.y > 80, what + "it has a size (%s)" % mm.size)
			var lh: float = ctl.st.get("laneHalf", L.LANE_HALF)
			var ln: float = ctl.st.laneLen
			var foe: Vector3 = s.view.field.towers[1].position
			ok(is_equal_approx(foe.x, L.wx(ln + 3.5)) and s.view.field.towers[0].position.x == L.TOWER_X[0], what + "the enemy's tower stands at its end of the lane (%s)" % foe)
			ok((ln > Sim.C("laneLen")) == (players > 1), what + "the lane is %s long" % ln)
			for at in [-20.0, L.wx(50.0), foe.x - 5.0]: ok(minf(s.view.field.reach(at, -1), s.view.field.reach(at, 1)) >= L.wz(lh), what + "the road reaches there")
			s.view.camera.set_build_view(false, true); s.view.camera.snap()
			for p in [Vector3(L.TOWER_X[0], 3, 0), foe + Vector3(0, 3, 0), Vector3(foe.x, 0, L.wz(lh)), Vector3(foe.x, 0, L.wz(-lh)), Vector3(L.TOWER_X[0], 0, L.wz(lh))]:
				ok(Rect2(0, 0, 1, 1).has_point(s.view.camera.battle_point(p)), what + "the camera shows the whole lane (%s)" % p)
			for at in [[-3.5, 0.0], [ln + 3.5, 0.0], [0.0, lh], [0.0, -lh], [ln, lh], [ln, -lh]]:
				ok(inside.has_point(mm.to_map(L.wx(at[0]), L.wz(at[1]))), what + "the lane at %s is on it" % str(at))
			var box: Rect2 = Board.world_box()
			for q in [box.position, box.end, Vector2(box.position.x, box.end.y), Vector2(box.end.x, box.position.y)]: ok(inside.has_point(mm.to_map(q.x, q.y)), what + "your base is on it")
			ok(mm.to_map(26.0, 0).x > mm.to_map(-26.0, 0).x and mm.to_map(26.0, 0).y < mm.to_map(-26.0, 0).y, what + "your end is at the bottom left")
			# the ground's picture reaches under all of it
			var area: Rect2 = mm.pictures.area
			for q in [Vector2.ZERO, mm.size, Vector2(mm.size.x, 0), Vector2(0, mm.size.y)]:
				var g: Vector3 = mm.to_world(q); ok(area.has_point(Vector2(g.x, g.z)), what + "the ground is painted into the corner (%s)" % g)
			for q in [Vector2(-20, 3), Vector2(11, -4)]:
				var g: Vector3 = mm.to_world(mm.to_map(q.x, q.y)); ok(Vector2(g.x, g.z).distance_to(q) < 0.01, what + "there and back again")
	# a click looks there, and so does dragging on
	var mm = s.hud.minimap; var cam = s.view.camera
	cam.set_build_view(false, true); cam.reset_view(); cam.zoom = 0.4; cam.snap(); await frames()
	var looks := func() -> float: cam.snap(); return cam._ground_at(root.get_visible_rect().size * Vector2(0.5, 0.45)).x
	var press := InputEventMouseButton.new(); press.button_index = MOUSE_BUTTON_LEFT; press.pressed = true; press.position = mm.to_map(20, 0)
	mm._gui_input(press); var far: float = looks.call()
	var move := InputEventMouseMotion.new(); move.position = mm.to_map(-20, 0)
	mm._gui_input(move); var near: float = looks.call()
	ok(far - near > 15.0, "a click looks at the enemy's end, dragging on at yours (%.1f, %.1f)" % [far, near])
	press.pressed = false; mm._gui_input(press); move.position = mm.to_map(20, 0); mm._gui_input(move)
	ok(absf(looks.call() - near) < 0.1, "let go, it stays")

	# what the ground's picture shows
	s.start(Ctl.sample_setup(7), {"record": {}}); await frames()
	ctl.side().gold = 9000.0; ctl.pick_card("h_fire"); ctl.cell_tap(1, 1); ctl.pick_card("e_earth"); s.board.set_pointer(Vector2(4.5, 3.5)); await frames()
	var parts: Array = s.view.field.map_parts() + s.board.map_parts()
	ok(s.board.models[ctl.side().placed[0].uid].node in parts and s.view.field.road in parts, "the road and your buildings are in the picture")
	ok(not s.view.field.towers.any(func(t): return t in parts) and not s.board._ghost in parts, "the towers and the placing ghost aren't")
	ctl.deselect()
	var Looks = load("res://godot/battle/unit_looks.gd"); var Pics = load("res://godot/battle_ui/map_pictures.gd")
	var b := Node3D.new(); var body := MeshInstance3D.new(); b.add_child(body); var top: Node3D = Looks.crown(Looks.FLAWLESS, 0.42, 3.2); b.add_child(top)
	Pics._mark(b)
	ok(body.layers & Pics.LAYER and top.get_children().size() == 2 and top.get_children().all(func(n): return not n.layers & Pics.LAYER), "a top roll's building is in the picture, its gems and light aren't")
	b.free()

	# the front: between the armies, and it follows them
	ctl.start_round(); ctl.st.units.clear(); mm = s.hud.minimap
	var spec: Dictionary = GD.DEF.h_fire.unit
	for i in 12:
		Sim.makeUnit(ctl.st, 0, spec, 30.0 - i, 0, "Humans", "Fire", false); Sim.makeUnit(ctl.st, 1, spec, 60.0 + i, 0, "Humans", "Fire", false)
	for i in 40: mm._find_front(ctl.st, 0.1)
	for f in mm._front: ok(f > 30.0 and f < 61.0, "the line lies between the armies (%.0f)" % f)
	for u in ctl.st.units: if u.side == 0: u.pos += 40.0
	for u in ctl.st.units: if u.side == 1: u.pos += 25.0
	for i in 60: mm._find_front(ctl.st, 0.1)
	for f in mm._front: ok(f > 70.0 and f < 86.0, "and moves up with yours (%.0f)" % f)
	ctl.st.units.clear()
	for i in 20: mm._find_front(ctl.st, 0.1)
	ok(mm._front_a == 0.0, "nobody left: no line")
	# a stretch of battle with one of everything it marks
	for k in 2:
		var boss = Sim.makeUnit(ctl.st, 1, spec, 80.0, 0, "Humans", "Fire", false); boss.lord = k == 0; boss.champion = k == 1
		Sim.makeUnit(ctl.st, k, GD.DEF.o_storm.unit, 50.0, 0, "Orcs", "Storm", false)
	ctl.select_unit(ctl.st.units[0].id); ctl.st.sides[1].towerHp *= 0.5
	for i in 30: mm._process(0.05); mm._marks.queue_redraw(); await process_frame
	# an army right at a tower: the ground behind the line has next to no width there, and still draws
	OS.add_logger(catch)
	for at in [0.0, 0.00001, 0.0001, 0.001, mm._len()]:
		var line := PackedFloat32Array(); line.resize(mm.STRIPS); line.fill(at)
		ctl.st.units.clear(); mm._front = line; mm._front_a = 1.0; mm._marks.queue_redraw(); await process_frame
	OS.remove_logger(catch)
	ok(catch.said.is_empty(), "the line draws at a tower (%s)" % str(catch.said.slice(0, 1)))
	# Split Lane: both lanes on the map, units on their own, and a line of its own in each
	var split: Dictionary = Ctl.sample_setup(7); split.opts["twists"] = ["riven"]
	s.start(split, {"record": {}}); await frames(5)
	var st: Dictionary = ctl.st; var way = s.view.way
	for pos in range(0, int(st.laneLen) + 1, 5):
		for lat in [-st.laneHalf, st.laneHalf]:
			var at: Vector3 = way.at(pos, lat); ok(Rect2(Vector2.ZERO, mm.size).has_point(mm.to_map(at.x, at.z)), "Split Lane: %s at %d is on it" % [lat, pos])
	Sim.startRound(st); st.units.clear()
	for q in [[0, 30.0, -4.0], [1, 40.0, -4.0], [0, 80.0, 4.0], [1, 90.0, 4.0]]: Sim.makeUnit(st, q[0], GD.DEF.o_storm.unit, q[1], 0, "Orcs", "Storm", false, q[2])
	for i in 60: mm._find_front(st, 0.1)
	for i in 6: ok(absf(mm._front[i] - (35.0 if i < 3 else 85.0)) < 5.0, "Split Lane: the armies meet at another place in each lane (%s)" % str(mm._front))
	OS.add_logger(catch)
	for at in [0.0, 50.0, mm._len()]:
		mm._front.fill(at); mm._front_a = 1.0; mm._marks.queue_redraw(); await process_frame
	OS.remove_logger(catch)
	ok(catch.said.is_empty(), "both lines draw (%s)" % str(catch.said.slice(0, 1)))
	# The Sundered Field: the same for each player's lane
	var four: Dictionary = Ctl.sample_setup(7); four.opts["sunder"] = true
	four.opts["coop"] = range(3).map(func(i): return {"ids": ["o_fire", "u_earth"], "enemy": Sim.rollEnemy(31 + i), "player": {}, "foe": {}})
	s.start(four, {"record": {}}); await frames(5)
	st = ctl.st; way = s.view.way
	ok(way.lanes == 4 and way.gap > 0.0, "The Sundered Field: four lanes")
	for pos in range(0, int(st.laneLen) + 1, 5):
		for lat in [-st.laneHalf, st.laneHalf]:
			var at: Vector3 = way.at(pos, lat); ok(Rect2(Vector2.ZERO, mm.size).has_point(mm.to_map(at.x, at.z)), "The Sundered Field: %s at %d is on it" % [lat, pos])
	Sim.startRound(st); st.units.clear()
	for k in 4:
		for q in [[0, 20.0 + 20.0 * k], [1, 30.0 + 20.0 * k]]: Sim.makeUnit(st, q[0], GD.DEF.o_storm.unit, q[1], 0, "Orcs", "Storm", false, Sim.stripMid(st, k), k)
	for i in 60: mm._find_front(st, 0.1)
	for i in 12: ok(absf(mm._front[i] - (25.0 + 20.0 * (i / 3))) < 5.0, "The Sundered Field: the armies meet at another place in each lane (%s)" % str(mm._front))
	OS.add_logger(catch)
	mm._marks.queue_redraw(); await process_frame
	OS.remove_logger(catch)
	ok(catch.said.is_empty(), "all four lines draw (%s)" % str(catch.said.slice(0, 1)))
	print("minimap test: %s" % ("OK" if fails == 0 else "%d failures" % fails))
	quit(1 if fails else 0)
