# Turning the battle camera, headless, with real input events: the right button, [ and ], two fingers and LT with the right
# stick turn it round the middle of the view; Home, L3 and the map's compass bring the usual view back; from every angle the
# keys pan the way the screen shows, the view stays over the lane, tiles and buildings are picked where they are seen, and the
# D-pad goes the way it points; the angle stays from round to round, but the last boss's gate is shown from the usual one.
# Run: godot --headless --path . -s res://godot/battle_ui/tests/turn_view_test.gd
extends "res://godot/battle_ui/tests/controls_test.gd"

const MID := Vector2(960, 420)
var board

func _run() -> void:
	root.size = Vector2i(1920, 1080)
	var Ctl = load("res://godot/battle_ui/battle_controller.gd")
	scr = load("res://godot/battle_ui/battle_screen.tscn").instantiate()
	root.add_child(scr)
	await process_frame
	scr.start(Ctl.sample_setup(5), {"record": {}})
	ctl = scr.ctl; hud = scr.hud; cam = scr.view.camera; board = scr.board
	hud.hide_banner(); mouse(MID); await frames(3); cam.snap()
	await _ways()
	await _angles()
	await _rounds()
	await _gate()
	await _partner()
	scr.queue_free()
	await process_frame
	print("turn view test: ", "OK" if fails == 0 else "%d failures" % fails)
	quit(1 if fails else 0)

func base_mid() -> Vector3:
	var c: Vector2 = board.world_box().get_center()
	return Vector3(c.x, 0, c.y)

func deg() -> float: return rad_to_deg(cam.turn)

func right_drag(by: Vector2, steps := 8) -> void:
	button(MOUSE_BUTTON_RIGHT, MID, true)
	for i in steps:
		var e := InputEventMouseMotion.new(); e.position = MID + by * (i + 1) / steps; e.global_position = e.position; e.relative = by / steps; e.button_mask = MOUSE_BUTTON_MASK_RIGHT
		send(e)
	button(MOUSE_BUTTON_RIGHT, MID + by, false)

func button(b: int, p: Vector2, down: bool) -> void:
	var e := InputEventMouseButton.new(); e.button_index = b; e.position = p; e.global_position = p; e.pressed = down
	send(e)

func finger(i: int, p: Vector2, how: String) -> void:
	var e = InputEventScreenDrag.new() if how == "drag" else InputEventScreenTouch.new()
	e.index = i; e.position = p
	if how != "drag": e.pressed = how == "down"
	send(e)

func twist(from: float, to: float, r0 := 150.0, r1 := 150.0) -> void:
	for w in 2: finger(w, MID + Vector2.from_angle(from + PI * w) * r0, "down")
	for i in 20:
		for w in 2: finger(w, MID + Vector2.from_angle(lerpf(from, to, (i + 1) / 20.0) + PI * w) * lerpf(r0, r1, (i + 1) / 20.0), "drag")
	for w in 2: finger(w, MID + Vector2.from_angle(to + PI * w) * r1, "up")

func trigger(v: float) -> void:
	var e := InputEventJoypadMotion.new(); e.axis = JOY_AXIS_TRIGGER_LEFT; e.axis_value = v
	send(e)

func still(secs := 1.5) -> void:
	for i in int(secs * 30): cam._process(1.0 / 30.0)

# ---------- every way to turn it, and back ----------
func _ways() -> void:
	var usual: Transform3D = cam.global_transform
	var at: Vector3 = cam._looking_at()
	# the mouse
	var id: String = ctl.loadout_ids()[0]
	ctl.pick_card(id)
	right_drag(Vector2(240, 60)); await frames(1); cam.snap()
	ok(deg() < -40 and deg() > -80, "a right drag to the right turns it (%.0f)" % deg())
	ok(cam._looking_at().distance_to(at) < 0.01 and cam._middle(cam.global_transform).distance_to(at) < 0.05, "round the middle of the view")
	ok(ctl.sel_card == id, "and doesn't cancel placing")
	button(MOUSE_BUTTON_RIGHT, MID, true); button(MOUSE_BUTTON_RIGHT, MID, false)
	ok(ctl.sel_card == "", "a right click still does")
	ok(hud.minimap.compass != null, "the map has its compass"); await frames(2)
	ok(hud.minimap.compass.visible, "which shows while the view is turned")
	click(hud.minimap.compass.get_global_rect().get_center()); await frames(1); still()
	ok(cam.turn == 0.0 and cam.global_transform.origin.distance_to(usual.origin) < 0.3, "a press on it: the usual view")
	await frames(2); ok(not hud.minimap.compass.visible, "and it goes")
	right_drag(Vector2(14, 0)); ok(cam.turn == 0.0, "let go near the usual angle: back to it")
	mouse(MID); await frames(1)
	var p0: Vector3 = cam.pan
	button(MOUSE_BUTTON_LEFT, MID, true)
	for i in 5:
		var e := InputEventMouseMotion.new(); e.position = MID + Vector2(20 * i + 20, 0); e.relative = Vector2(20, 0); e.button_mask = MOUSE_BUTTON_MASK_LEFT; send(e)
	button(MOUSE_BUTTON_LEFT, MID + Vector2(100, 0), false)
	ok(cam.turn == 0.0 and cam.pan.distance_to(p0) > 0.5, "a left drag still pans")
	# the keys
	for k in [[KEY_BRACKETRIGHT, -1.0], [KEY_BRACKETLEFT, 1.0]]:
		cam.reset_view(); cam.snap()
		key(k[0], true); still(0.5); key(k[0], false); still(0.1)
		ok(cam.turn * k[1] > 0.6, "%s turns it (%.0f)" % [OS.get_keycode_string(k[0]), deg()])
	key(KEY_CTRL, true); var was: float = cam.turn
	key(KEY_BRACKETLEFT, true); still(0.3); key(KEY_BRACKETLEFT, false); key(KEY_CTRL, false)
	ok(cam.turn == was, "not with Ctrl held")
	key(KEY_BRACKETLEFT, true); still(4.0); key(KEY_BRACKETLEFT, false); still(0.1)
	ok(absf(cam.turn) <= PI + 0.01, "all the way round, counted from the usual angle (%.0f)" % deg())
	tap(KEY_HOME); await frames(1); still(2.0)
	ok(cam.turn == 0.0 and cam.global_transform.origin.distance_to(usual.origin) < 0.3, "Home: the usual view (%s, %s)" % [cam.global_transform.origin, usual.origin])
	# Home swings back in a moment; with Calm effects it is there at once
	cam.turn = PI * 0.9; cam.snap(); cam.reset_view(); cam._process(1.0 / 30.0)
	ok(cam._turn > 2.0, "Home swings back, not in one jump")
	cam.turn = PI * 0.9; cam.snap(); cam.calm = true; cam.reset_view(); ok(cam._turn == 0.0, "Calm effects: at once"); cam.calm = false; cam.snap()
	# fingers
	var under: Vector3 = cam._ground_at(MID)
	twist(0.3, 0.3 + PI / 2); still(0.5)
	ok(deg() > 60 and deg() < 92, "two fingers turning clockwise turn the ground clockwise (%.0f)" % deg())
	ok(cam._ground_at(MID).distance_to(under) < 0.6, "the ground stays under them (%.2f)" % cam._ground_at(MID).distance_to(under))
	cam.reset_view(); cam.snap(); var z: float = cam.zoom
	twist(0.3, 0.38, 120.0, 220.0); ok(cam.turn == 0.0 and cam.zoom < z * 0.8, "a pinch that isn't quite straight only zooms")
	mouse(MID); mouse(MID + Vector2(30, 0))
	# the controller
	cam.reset_view(); cam.snap(); p0 = cam.pan
	trigger(1.0); stick(1.0); still(0.5); stick(0.0); trigger(0.0); still(0.1)
	ok(cam.turn < -0.6 and cam.pan.distance_to(p0) < 0.01, "LT and the right stick turn it, and don't pan (%.0f)" % deg())
	stick(1.0); still(0.3); stick(0.0); ok(cam.pan.distance_to(p0) > 0.5, "without LT the stick pans")
	pad(JOY_BUTTON_LEFT_STICK); ok(cam.turn == 0.0 and cam.pan == Vector3.ZERO, "L3: the usual view")
	# behind a menu
	hud.open_quit(); await frames(1)
	key(KEY_BRACKETLEFT, true); still(0.3); key(KEY_BRACKETLEFT, false); ok(cam.turn == 0.0, "no turning behind a dialog")
	hud.close_quit(); mouse(MID); mouse(MID + Vector2(30, 0)); await frames(2)

# ---------- from every angle ----------
func _angles() -> void:
	ctl.side().gold = 500000.0
	for y in 8: for x in 8: ctl.side().unlocked[Vector2i(x, y)] = true   # the whole board is open
	var ids: Array = ctl.loadout_ids()
	for n in range(1, 4):   # a few buildings to pick, side by side: the first moves below
		ctl.pick_card(ids[n]); var def: Dictionary = load("res://godot/sim/game_data.gd").DEF[ids[n]]
		ctl.place_at(ctl.side().unlocked.keys().filter(func(c): return scr.Sim.canPlace(ctl.side(), def, c.x, c.y))[0]); ctl.deselect()
	for d in range(0, 360, 30):
		var a := "at %d: " % d
		cam.reset_view(); cam.turn = deg_to_rad(d); cam._turn_done(); cam.settle_view(); cam.snap(); scr._frame_base(); cam.snap(); await frames(1)
		var fr: Rect2 = hud.free_rect()
		var mid := cam.unproject_position(base_mid()) as Vector2
		ok(mid.distance_to(fr.get_center()) < 60, a + "your base is framed (%s)" % mid)
		var cells: Array = ctl.side().unlocked.keys()
		var seen := 0; var right := 0
		for c in cells:
			var p: Vector2 = board.cell_screen(cam, c)
			if fr.has_point(p): seen += 1
			if board.cell_at(cam, p) == c: right += 1
		ok(seen == cells.size(), a + "all your tiles show over the console (%d of %d)" % [seen, cells.size()])
		ok(right == cells.size(), a + "each is where it is seen")
		for b in ctl.side().placed:
			var at := [board.building_screen(cam, b.uid)]
			for c in scr.Sim.tilesOf(b): at.append(board.cell_screen(cam, c))
			ok(at.any(func(p): return board.stack_at(cam, p).has(b.uid)), a + "%s can be clicked" % b.def.name)
		# the ghost under the mouse, a click puts it down there
		var mv = ctl.side().placed[0]
		ctl.select_building(mv.uid); tap(KEY_M)
		var free: Vector2i = ctl.ok_cells().keys().filter(func(c): return not scr.Sim.tilesOf(mv).has(c)).back()
		mouse(board.cell_screen(cam, free)); await frames(2)
		ok(Vector2i(board.pointer.floor()) == free, a + "the ghost is under the mouse")
		var g: Vector2 = board.ghost_screen(cam); var c0: Vector2 = cam.unproject_position(board.global_transform * Vector3(board._ghost_goal.x, board.TOP, board._ghost_goal.z))
		ok(g.y > c0.y, a + "the touch Place button is below it")
		click(board.cell_screen(cam, free)); await frames(1)
		ok(not mv.held and scr.Sim.tilesOf(mv).has(free), a + "a click puts it down there")
		ctl.deselect()
		# the D-pad and Shift+arrows go the way they point
		for w in [[JOY_BUTTON_DPAD_UP, KEY_UP, Vector2(0, -1)], [JOY_BUTTON_DPAD_DOWN, KEY_DOWN, Vector2(0, 1)], [JOY_BUTTON_DPAD_LEFT, KEY_LEFT, Vector2(-1, 0)], [JOY_BUTTON_DPAD_RIGHT, KEY_RIGHT, Vector2(1, 0)]]:
			for how in 2:
				board.set_cursor(Vector2i(4, 4)); root.gui_release_focus()
				var from: Vector2 = board.cell_screen(cam, board.cursor)
				if how == 0: pad(w[0])
				else: tap(w[1], true)
				var step: Vector2 = (board.cell_screen(cam, board.cursor) - from).normalized()
				ok(board.cursor != Vector2i(4, 4) and step.dot(w[2]) > 0.55, a + "%s goes %s on the screen (%s)" % [["the D-pad", "Shift+arrow"][how], w[2], step])
		board.set_cursor(Vector2i(-1, -1)); mouse(MID); mouse(MID + Vector2(30, 0)); await frames(1)
		# the map's view box is the ground on show; a click on the map looks there
		hud.minimap._move_camera(hud.minimap.to_map(3.0, 1.0)); cam.snap()
		ok(cam._middle(cam.global_transform).distance_to(Vector3(3, 0, 1)) < 0.1, a + "a click on the map looks there")
		# keys pan as the screen shows, and nothing leaves the lane
		cam.zoom = 0.5; cam.snap()
		for k in [[KEY_W, Vector2(0, 1)], [KEY_D, Vector2(1, 0)]]:
			cam.centre_on(Vector3.ZERO); cam.snap()
			var how := await held(k[0], [], false)
			ok(how.length() > 0.5 and how.normalized().dot(k[1]) > 0.9, a + "%s pans (%s)" % [OS.get_keycode_string(k[0]), how])
			key(k[0], true); still(6.0); key(k[0], false)
			var m: Vector3 = cam._middle(cam.global_transform)
			ok(absf(m.z) < 10.0 and m.x > cam.base_box.position.x - 0.1 and m.x < cam.foe_x + 4.75, a + "and stops at the lane's end (%s)" % m)
		# Space while building: the whole lane
		tap(KEY_SPACE); cam.snap()
		var all := true
		for p in cam._battle_points(): all = all and Rect2(0, 0, 1920, 1080).has_point(cam.unproject_position(p)) and not cam.is_position_behind(p)
		ok(all, a + "Space shows the whole lane")
	cam.reset_view(); cam.snap()

# ---------- the angle stays from round to round ----------
func _rounds() -> void:
	await frames(2)
	right_drag(Vector2(300, 0)); var a: float = cam.turn
	ok(absf(a) > 0.8, "turned")
	var before: Transform3D = cam.global_transform
	ctl.start_round(); cam._process(0.001)
	ok(cam.turn == a and cam.global_transform.origin.distance_to(before.origin) < 1.0, "the fight starts from the same angle, with no jump")
	still(2.0)
	var show := 0
	for i in 5: if Rect2(0, 0, 1920, 1080).has_point(cam.unproject_position(Vector3(-14 + 7 * i, 0, 0))): show += 1
	ok(show >= 4, "and shows most of the lane (%d of 5)" % show)
	var u: int = ctl.st.units[0].id if ctl.st.units.size() else -1
	var g := 0
	while u < 0 and g < 60: g += 1; ctl.advance(0.2); await process_frame; if ctl.st.units.size(): u = ctl.st.units[0].id
	var gap := func() -> float:
		var x := [0.0, ctl.st.laneLen]
		for q in ctl.st.units: x[q.side] = maxf(x[0], q.pos) if q.side == 0 else minf(x[1], q.pos)
		return x[1] - x[0]
	g = 0
	while gap.call() > 12.0 and ctl.st.phase == "combat" and g < 200: g += 1; ctl.advance(0.2); await process_frame
	await frames(2); tap(KEY_SPACE); cam.snap(); await frames(2)
	var hit := 0; var seen := 0
	for x in ctl.st.units:
		var p: Vector2 = scr.view.screen_pos(x.id)
		if p == Vector2.INF or not hud.free_rect().has_point(p): continue
		seen += 1
		ctl.select_unit(-1); click(p); if ctl.sel_unit >= 0: hit += 1
	ok(seen > 0 and hit == seen, "units can be clicked where they are seen (%d of %d)" % [hit, seen])
	g = 0
	while ctl.st.phase == "combat" and g < 600: g += 1; ctl.advance(0.5); await process_frame
	ok(ctl.st.phase == "build" and cam.turn == a, "and the angle is still there in the next build phase")
	hud.hide_banner(); still(2.0); await frames(2); cam.snap()
	# reading units while building: the view goes to one it doesn't show, at your angle, and comes back
	if ctl.st.units.size():
		var at0: Transform3D = cam.global_transform
		for i in ctl.st.units.size():
			ctl.next_unit(); await frames(2); cam.snap()
			ok(hud.free_rect().has_point(scr.view.screen_pos(ctl.sel_unit)), "the next unit shows, from this angle too (%s)" % scr.view.screen_pos(ctl.sel_unit))
			ctl.select_unit(-1); await frames(2); cam.snap()
			if i > 3: break
		ok(cam.turn == a and cam.global_transform.origin.distance_to(at0.origin) < 0.1, "and the view comes back when it is closed")
	else: print("no units left to read")
	ok(cam.unproject_position(base_mid()).distance_to(hud.free_rect().get_center()) < 80, "with your base in the middle (%s)" % cam.unproject_position(base_mid()))

# ---------- the last boss's gate ----------
func _gate() -> void:
	cam.turn = 2.0; cam.settle_view(); cam.snap()
	ctl.st["lord"] = {"pos": 90.0, "id": -5, "name": "The Ashen Warlord"}
	scr._show_gate()
	ok(cam.turn == 0.0, "the gate is shown from the usual angle")
	await create_timer(3.4).timeout
	ok(is_equal_approx(cam.turn, 2.0), "then yours comes back")
	ctl.st.lord = null
	cam.reset_view(); cam.snap()

# ---------- co-op: a row of bases ----------
func _partner() -> void:
	var Ctl = load("res://godot/battle_ui/battle_controller.gd")
	var set_: Dictionary = Ctl.sample_setup(5).duplicate(true); var Sim = load("res://godot/sim/sim.gd")
	set_.opts["coop"] = range(2).map(func(i): return {"ids": ["o_fire", "u_earth", "de_shadow"], "enemy": Sim.rollEnemy(31 + i), "player": {}, "foe": {}})
	ctl.deselect(); ctl.st = {}; ctl.me = 2; ctl.coop_names = ["Ash", "Evan", "Kit"]
	scr.start(set_); hud.hide_banner(); await frames(2)
	for a in [0.0, 0.6, PI / 2, 2.4, PI, -2.0, -PI / 2, -0.5]:
		cam.reset_view(); cam.turn = a; cam.settle_view(); cam.snap(); scr._frame_wait = 0.0; await frames(3); cam.snap()
		var vs := root.get_visible_rect().size
		for b in scr.boards:
			ok(Rect2(Vector2.ZERO, vs).grow(vs.y * 0.12).has_point(b.cell_screen(cam, Vector2i(4, 4))), "base %d shows from %.1f (%s)" % [b.place_of.x + 1, a, b.cell_screen(cam, Vector2i(4, 4))])
		# the D-pad steps the way it points on the screen, along the row too
		for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
			var by: Vector2 = scr.board.cell_screen(cam, Vector2i(3, 3) + scr._seen_step(d)) - scr.board.cell_screen(cam, Vector2i(3, 3))
			ok(by.normalized().dot(Vector2(d)) > 0.6, "from %.1f, %s goes that way (%s)" % [a, d, by])
		var at: Transform3D = cam.global_transform
		scr.visit(0); cam.snap()
		ok(cam.turn == a and cam.unproject_position(scr.boards[0].global_position).distance_to(hud.free_rect().get_center()) < vs.y * 0.25, "close to a base from the angle you had, %.1f (%s)" % [a, cam.unproject_position(scr.boards[0].global_position)])
		scr.visit(-1); cam.snap()
		ok(cam.global_transform.origin.distance_to(at.origin) < 0.05, "and back to where the view was (%s, %s)" % [cam.global_transform.origin, at.origin])
	cam.reset_view(); cam.snap(); ctl.me = 0
