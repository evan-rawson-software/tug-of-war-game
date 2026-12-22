# Measures building clicks against what is really drawn: fills the base with buildings packed behind each other, draws
# each one in a flat colour of its own, and for the pixels a building shows asks which building a click there selects.
# Prints, per zoom, the share of visible pixels that select the building drawn there (all buildings, and the worst one).
# Needs a renderer (it reads the picture back), so it isn't part of the headless tests (picking_test.gd is):
#   xvfb-run -a -s "-screen 0 1920x1080x24" godot --path . --rendering-driver opengl3 --resolution 1920x1080 \
#     -s res://godot/battle_ui/tests/pick_render.gd [-- --picture <dir>]
extends SceneTree

const STEP := 3
const LV := [40, 100, 160, 220]    # colour levels: 64 ids over three channels

func _init() -> void: _run.call_deferred()

func _run() -> void:
	var Fill = load("res://godot/battle_ui/tests/crowd.gd")
	var scr = load("res://godot/battle_ui/battle_screen.tscn").instantiate()
	root.add_child(scr)
	await process_frame
	var args := OS.get_cmdline_user_args()
	var dir := args[args.find("--picture") + 1] if "--picture" in args else ""
	for seed_v in [1, 2]:
		await Fill.board(scr, seed_v)
		var t0 := Time.get_ticks_usec()
		scr.board.building_at(scr.view.camera, Vector2(960, 480))
		for m in scr.board.models.values():
			for mi in m.node.find_children("*", "MeshInstance3D", true, false): mi.mesh.generate_triangle_mesh()
		var t1 := Time.get_ticks_usec()
		for k in 200: scr.board.building_at(scr.view.camera, Vector2(660 + k * 3, 480))
		print("board %d: triangle trees of %d buildings %.0f ms, then %.2f ms a pick" % [seed_v, scr.board.models.size(), (t1 - t0) / 1000.0, (Time.get_ticks_usec() - t1) / 200000.0])
		var cam = scr.view.camera
		var board = scr.board
		for zoom in [1.0, 0.7, 0.45, 1.3]:
			cam.reset_view(); cam.zoom = zoom
			cam.centre_on(board.global_position)
			cam.snap()
			var ids := _paint(scr)
			if scr.hud.visible: scr.hud.visible = false
			await process_frame
			cam.snap()
			await RenderingServer.frame_post_draw
			var img := root.get_texture().get_image()
			if dir != "" and zoom == 1.0: img.save_png(dir.path_join("ids_%d.png" % seed_v))
			var seen := {}; var right := {}
			for y in range(0, img.get_height(), STEP):
				for x in range(0, img.get_width(), STEP):
					var c := img.get_pixel(x, y)
					var uid: int = ids.get(_code(c), 0)
					if uid == 0: continue
					seen[uid] = seen.get(uid, 0) + 1
					if _click(scr, cam, Vector2(x + 0.5, y + 0.5)) == uid: right[uid] = right.get(uid, 0) + 1
			var n := 0; var k := 0; var worst := 1.0; var bad := 0; var fr := []
			for uid in seen:
				if seen[uid] < 12: continue
				var f: float = float(right.get(uid, 0)) / seen[uid]
				n += seen[uid]; k += right.get(uid, 0); worst = minf(worst, f); fr.append(f)
				if f < 0.5: bad += 1
			fr.sort()
			print("board %d zoom %.2f: %d buildings, %d in view; visible pixels that select their building %.1f%%; median building %.0f%%, worst %.0f%%; under half: %d" % [
				seed_v, zoom, board.models.size(), fr.size(), 100.0 * k / maxf(1, n), 100 * fr[fr.size() / 2], 100 * worst, bad])
	scr.queue_free()
	await process_frame
	quit()

func _click(scr, cam, p: Vector2) -> int:
	var b = scr.board
	var uid: int = b.building_at(cam, p)
	if uid: return uid
	var c: Vector2i = b.cell_at(cam, p)
	return int(scr.ctl.side().cells.get(c, 0)) if c.x >= 0 else 0

func _code(c: Color) -> int:
	var out := 0
	for v in [c.r8, c.g8, c.b8]:
		var i := -1
		for j in LV.size(): if absi(v - LV[j]) <= 3: i = j
		if i < 0: return -1
		out = out * 4 + i
	return out

# only the buildings, each in its flat colour, on black
func _paint(scr) -> Dictionary:
	var v = scr.view
	v.env.background_color = Color.BLACK; v.env.fog_enabled = false; v.env.glow_enabled = false; v.env.adjustment_enabled = false
	v.env.tonemap_mode = Environment.TONE_MAPPER_LINEAR; v.env.tonemap_exposure = 1.0
	for c in v.get_children():
		if c is Node3D and c != scr.board and not c is Camera3D: c.visible = false
		if c is CanvasLayer: c.visible = false
	var ids := {}
	var nodes := {}
	var i := 0
	for uid in scr.board.models: nodes[scr.board.models[uid].node] = uid
	for c in scr.board.get_children():
		if not c is Node3D: continue
		if not nodes.has(c): c.visible = false; continue
		var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.cull_mode = BaseMaterial3D.CULL_DISABLED
		m.albedo_color = Color8(LV[i / 16 % 4], LV[i / 4 % 4], LV[i % 4])
		ids[i % 64] = nodes[c]
		i += 1
		for mi in c.find_children("*", "MeshInstance3D", true, false): mi.material_override = m
	return ids
