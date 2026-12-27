# Clicking buildings, headless, with real mouse events through the whole battle screen: on a base packed with buildings
# behind each other, a click on any visible part of a building selects that building, at several zooms; a shaky click
# still counts and doesn't move the camera; clicking the same spot again takes the building behind; the building under
# the mouse lights up; a click while placing still places the ghost.
# Run: godot --headless --path . -s res://godot/battle_ui/tests/picking_test.gd
extends SceneTree

const Crowd := preload("res://godot/battle_ui/tests/crowd.gd")
var fails := 0
var scr
var cam
var trees := {}      # uid -> [[TriangleMesh, MeshInstance3D], ...]: this test's own idea of what is visible

func _init() -> void: _run.call_deferred()

func ok(c: bool, what: String) -> void:
	if not c: fails += 1; print("FAIL: ", what)

func _run() -> void:
	root.size = Vector2i(1920, 1080)
	scr = load("res://godot/battle_ui/battle_screen.tscn").instantiate()
	root.add_child(scr)
	await process_frame
	cam = scr.view.camera
	var ctl = scr.ctl
	var r := RandomNumberGenerator.new(); r.seed = 4
	for seed_v in [1]:
		await Crowd.board(scr, seed_v)
		scr.set_process(false)
		_grow_trees()
		var n := 0; var good := 0
		var missed := {}
		for zoom in [1.0, 0.7, 0.45]:
			cam.reset_view(); cam.zoom = zoom; cam.centre_on(scr.board.global_position); cam.snap()
			scr.hud.box.follow()   # the mine's and the tower's tags go to their places before a clear spot is looked for
			for uid in scr.board.models:
				for p in _visible_points(uid, r, 4):
					ctl.deselect(); scr.set("_picked_at", Vector2.INF)
					click(p)
					n += 1
					if ctl.sel_uid == uid: good += 1
					else: missed["%d at zoom %.2f" % [uid, zoom]] = true
		print("board %d: %d of %d clicks on a building's visible part selected it" % [seed_v, good, n])
		ok(n > 100, "too few visible points to test (%d)" % n)
		ok(good >= n * 0.99, "clicks that took another building: %s" % ", ".join(missed.keys()))
		scr.set_process(true)
	# a shaky click: 8 pixels between press and release
	cam.reset_view(); cam.centre_on(scr.board.global_position); cam.snap()
	var pan0: Vector3 = cam.pan
	var uid0 := 0
	var pts := []
	for uid in scr.board.models:
		if pts.is_empty(): uid0 = uid; pts = _visible_points(uid, r, 1)
	ok(pts.size() > 0, "no building in view")
	if pts.size():
		ctl.deselect()
		click(pts[0], false, Vector2(6, 5))
		ok(ctl.sel_uid == uid0, "a click that moves 8 pixels selects")
		ok(cam.pan.is_equal_approx(pan0), "a click that moves 8 pixels doesn't pan the view")
	# the same spot again: the building behind; a double click stays
	var spot := Vector2.INF
	for uid in scr.board.models:
		for p in _visible_points(uid, r, 4):
			if _all_under(p).size() > 1: spot = p
	ok(spot != Vector2.INF, "no two buildings behind each other to test")
	if spot != Vector2.INF:
		ctl.deselect()
		click(spot); var a: int = ctl.sel_uid
		click(spot, true)
		ok(ctl.sel_uid == a, "a double click keeps the building")
		click(spot); var b: int = ctl.sel_uid
		ok(a != b and b == _all_under(spot)[1], "the second click on a spot takes the building behind")
	# the light under the mouse
	ctl.deselect()
	if pts.size():
		move(pts[0]); await process_frame
		ok(scr.board.get("_lit") != null and is_same(scr.board._lit, scr.board.models[uid0].node), "the building under the mouse lights up")
		move(Vector2(1800, 1000)); await process_frame
		ok(scr.board.get("_lit") == null, "no building lights up while the mouse is over the HUD")
	# placing: the click places where the ghost stands, also through the round's banner
	scr.start(ctl.setup, {"record": {}})
	ctl.pick_card(ctl.loadout_ids()[0])
	await process_frame
	cam.snap()
	var free: Array = ctl.ok_cells().keys()
	var at: Vector2 = scr.board.cell_screen(cam, free[free.size() / 2])
	move(at); click(at, false, Vector2(5, 0))
	ok(ctl.side().placed.size() == 1, "a click while placing places")
	scr.queue_free()
	await process_frame
	print("picking test: ", "OK" if fails == 0 else "%d failures" % fails)
	quit(1 if fails else 0)

func move(p: Vector2) -> void:
	var e := InputEventMouseMotion.new(); e.position = p; e.global_position = p; e.relative = Vector2(20, 0)
	root.push_input(e, true)

func click(p: Vector2, double := false, wobble := Vector2.ZERO) -> void:
	var e := InputEventMouseButton.new(); e.button_index = MOUSE_BUTTON_LEFT; e.position = p; e.global_position = p
	e.pressed = true; e.double_click = double; e.button_mask = MOUSE_BUTTON_MASK_LEFT
	root.push_input(e, true)
	if wobble != Vector2.ZERO:
		var m := InputEventMouseMotion.new(); m.position = p + wobble; m.global_position = m.position; m.relative = wobble; m.button_mask = MOUSE_BUTTON_MASK_LEFT
		root.push_input(m, true)
	e = e.duplicate(); e.pressed = false; e.double_click = false; e.position = p + wobble; e.global_position = e.position; e.button_mask = 0
	root.push_input(e, true)

func _grow_trees() -> void:
	trees.clear()
	for uid in scr.board.models:
		trees[uid] = []
		for mi in scr.board.models[uid].node.find_children("*", "MeshInstance3D", true, false):
			var t := TriangleMesh.new()
			if t.create_from_faces(mi.mesh.get_faces()): trees[uid].append([t, mi])

func _over_hud(p: Vector2) -> bool:
	for c in scr.hud.root.get_children(): if c.visible and c.mouse_filter != Control.MOUSE_FILTER_IGNORE and c.get_global_rect().has_point(p): return true
	return false

# the buildings a ray through p meets, nearest first
func _all_under(p: Vector2) -> Array:
	var o: Vector3 = cam.project_ray_origin(p); var d: Vector3 = cam.project_ray_normal(p)
	var l := []
	for uid in trees:
		var best := INF
		for t in trees[uid]:
			var g: Transform3D = t[1].global_transform; var inv := g.affine_inverse()
			var h: Dictionary = t[0].intersect_ray(inv * o, (inv.basis * d).normalized())
			if not h.is_empty(): best = minf(best, o.distance_to(g * h.position))
		if best < INF: l.append([best, uid])
	l.sort_custom(func(a, b): return a[0] < b[0])
	return l.map(func(x): return x[1])

# up to n points of the screen, clear of the HUD, where this building is what you see
func _visible_points(uid: int, r: RandomNumberGenerator, n: int) -> Array:
	var out := []
	var clear: Rect2 = scr.hud.free_rect()
	for k in 40:
		var t: Array = trees[uid][r.randi() % trees[uid].size()]
		var f: PackedVector3Array = t[0].get_faces()
		var i := (r.randi() % (f.size() / 3)) * 3
		var p: Vector2 = cam.unproject_position(t[1].global_transform * ((f[i] + f[i + 1] + f[i + 2]) / 3.0))
		if not clear.has_point(p) or _over_hud(p): continue
		var u := _all_under(p)
		if u.size() and u[0] == uid: out.append(p)
		if out.size() >= n: break
	return out
