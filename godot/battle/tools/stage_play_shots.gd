# Film strips of the unit stage's ability scenes (godot/ui/core/stage_scenes.gd), for looking them over (not a test). One row for each scene:
#   xvfb-run -a godot --path . --rendering-driver opengl3 -s godot/battle/tools/stage_play_shots.gd -- --out <file.png> --plays dr_frost,dr_frostA,n_kaelith4 [--n 8 (pictures a scene)]
extends SceneTree

const CELL := Vector2i(236, 184)
var args := OS.get_cmdline_user_args()

func _initialize() -> void: _go.call_deferred()

func opt(k: String, d := "") -> String:
	var i := args.find(k)
	return args[i + 1] if i >= 0 and i + 1 < args.size() else d

func _go() -> void:
	var GD = load("res://godot/sim/game_data.gd"); GD.ensure()
	var rig = load("res://godot/ui/core/unit_stage_rig.gd").new(); root.add_child(rig); rig.set_process(false)
	var rows := []; var n := int(opt("--n", "8"))
	for key in opt("--plays").split(","):
		var id := key.substr(0, key.length() - 1) if not GD.DEF.has(key) else key; var part := key.substr(id.length())
		var hero := part.is_valid_int()
		rig.open(GD.DEF[id], int(part) if hero else 4 if part != "" else 1, null if hero or part == "" else part, Vector2(CELL))
		for c in rig.plan[-1].cast:
			if c.who != "me" and c.who != "dummy": rig.units.kind(rig.units.slug_of(rig._spec_of(c.who)[0]))
		rig.begin(rig.plan.size() - 1); rig.vp.size = CELL
		var row := []
		for i in n:
			var to: float = float(rig.scene.secs) * (i + 0.7) / n
			while rig.t < to - 1e-3: rig.step(minf(1.0 / 30.0, to - rig.t))
			rig.vp.render_target_update_mode = SubViewport.UPDATE_ONCE
			await process_frame
			await RenderingServer.frame_post_draw
			var img: Image = rig.vp.get_texture().get_image(); img.convert(Image.FORMAT_RGB8); row.append(img)
		rows.append(row); print(key)
	var sheet := Image.create(CELL.x * n, (CELL.y + 3) * rows.size(), false, Image.FORMAT_RGB8)
	for y in rows.size():
		for x in rows[y].size(): sheet.blit_rect(rows[y][x], Rect2i(Vector2i.ZERO, CELL), Vector2i(x * CELL.x, y * (CELL.y + 3)))
	sheet.save_png(opt("--out", "user://plays.png"))
	quit()
