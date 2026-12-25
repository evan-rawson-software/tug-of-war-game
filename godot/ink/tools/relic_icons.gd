# Draws the relics' models (tools/blender/ink/relics) with the game's own ink shaders, on black and on white, for compose.py to make the icons of.
#   godot --path . --rendering-driver opengl3 res://godot/ink/tools/relic_icons.tscn -- --in /tmp/relics --ids r_bell,r_hammer
# Writes <id>_<line>_k.png and _w.png into the same folder: line = big (the icon) and small (a heavier pen, for the smallest sizes).
extends Node

const Ink := preload("res://godot/ink/ink.gd")
const View := preload("res://godot/battle/battle_view.gd")
const SIDE := 1024
const LINES := {"big": 9.0, "small": 19.0}   # the pen's width on a picture 1000 high

func _ready() -> void:
	var o := {"in": "/tmp/relics", "ids": ""}
	var args := OS.get_cmdline_user_args()
	for i in args.size(): if args[i].begins_with("--") and i + 1 < args.size(): o[args[i].trim_prefix("--")] = args[i + 1]
	var W := View.world(self); W[1].queue_free()
	var ids: Array = o.ids.split(",") if o.ids != "" else Array(DirAccess.get_files_at(o.in)).filter(func(f): return f.ends_with(".glb")).map(func(f): return f.get_basename())
	var vp := SubViewport.new(); vp.size = Vector2i(SIDE, SIDE); vp.own_world_3d = true; vp.msaa_3d = Viewport.MSAA_4X; vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS; add_child(vp)
	var we := WorldEnvironment.new(); we.environment = Environment.new(); we.environment.background_mode = Environment.BG_COLOR
	var cam := Camera3D.new(); Ink.grade(we.environment, cam); vp.add_child(we); cam.fov = 20; vp.add_child(cam)
	for id in ids:
		var d := GLTFDocument.new(); var st := GLTFState.new(); var path := "%s/%s.glb" % [o.in, id]
		if d.append_from_file(path, st, 64) != OK: push_error("cannot read " + path); continue
		var n: Node3D = d.generate_scene(st, 24.0); var S := Ink.source(path, n); var M: Dictionary = S.meta
		var mi: MeshInstance3D = n.find_children("*", "MeshInstance3D", true, false)[0]; vp.add_child(n)
		Ink.wear(mi, S, 0, M.element, int(M.tier), 0, 1.0)
		mi.material_override = mi.material_override.duplicate(); mi.material_override.next_pass = mi.material_override.next_pass.duplicate()
		cam.basis = Basis(Vector3.RIGHT, -deg_to_rad(M.pitch))
		# fit: the middle and the size of what the eye sees
		var box := Rect2(); var first := true; var R := cam.basis.inverse() * n.basis
		for v in S.groups.base[Mesh.ARRAY_VERTEX]:
			var q: Vector3 = R * v; var p := Vector2(q.x, q.y)
			if first: box = Rect2(p, Vector2.ZERO); first = false
			else: box = box.expand(p)
		if M.plaque: box = Rect2(-0.575, -0.575, 1.15, 1.15)     # every ring the same size
		var c := box.get_center(); var need := maxf(box.size.x, box.size.y) / float(M.zoom)
		for ln in LINES:
			var w: float = LINES[ln]; var m: ShaderMaterial = mi.material_override
			var dist := need * (1.0 + w * 0.0052) * 1.03 * 0.5 / tan(deg_to_rad(cam.fov * 0.5))
			cam.position = cam.basis * Vector3(c.x, c.y, dist + 0.25); cam.current = true
			while m != null:
				for i in 3:
					var t := Color(M.col[i]); m.set_shader_parameter(["team", "teamD", "teamK"][i], Vector3(t.r, t.g, t.b))
				m.set_shader_parameter("motion", 0.0); m.set_shader_parameter("px", w); m.set_shader_parameter("mn", 0.0); m.set_shader_parameter("mx", 0.2)
				m = m.next_pass
			for bg in ["k", "w"]:
				we.environment.background_color = Color.BLACK if bg == "k" else Color.WHITE
				for k in 3: await RenderingServer.frame_post_draw
				vp.get_texture().get_image().save_png("%s/%s_%s_%s.png" % [o.in, id, ln, bg])
		n.queue_free(); await get_tree().process_frame
		print("ICON ", id)
	get_tree().quit()
