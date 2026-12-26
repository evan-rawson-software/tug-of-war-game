# Pictures of the battlefield alone, one after the other, to look over its sections (godot/battle/lands/ink/):
#   godot --path . -s godot/battle/tools/ground_shots.gd -- --out <dir> --seeds 1,2,3 [--players 1] [--strips 0] [--split 1] [--view lane,high,back,menu,mid,close]
#     [--force "mark:broken_bridge;far:blades,mist_gap;near:spires;path:kerb;back:masses;camp:tents;theme:pines"] [--base 0] [--ground 640]
#   --force: these sections come first (each once), whatever the seed. Prints how long each took to lay, its triangles and what was dealt.
extends SceneTree

const Deal := preload("res://godot/battle/lands/ink/deal.gd")
var view

func _arg(k: String, d := "") -> String:
	var a := OS.get_cmdline_user_args(); var i := a.find(k)
	return a[i + 1] if i >= 0 else d

func _initialize() -> void: _go.call_deferred()

func _go() -> void:
	var GD = load("res://godot/sim/game_data.gd"); var Sim = load("res://godot/sim/sim.gd"); GD.ensure()
	var out := _arg("--out"); DirAccess.make_dir_recursive_absolute(out)
	for one in _arg("--force").split(";", false):
		var k := one.get_slice(":", 0); var v := one.get_slice(":", 1)
		Deal.force[k] = v if k in ["mark", "camp", "theme"] else Array(v.split(","))
	view = load("res://godot/battle/battle_view.tscn").instantiate(); root.add_child(view)
	view.auto_draw = false; view.camera.set_process(false)
	if _arg("--base", "1") == "1": view.set_base_box(load("res://godot/battle_ui/base_board.gd").world_box())
	var n := int(_arg("--players", "1"))
	for sd in _arg("--seeds", "1").split(","):
		var en: Dictionary = Sim.rollEnemy(5); en.seed = int(sd); en.ground = int(_arg("--ground", "-1"))
		var st: Dictionary = Sim.newBattle(["h_fire", "o_earth"], en, {})
		st.laneHalf = Sim.C("laneHalf") * (1 + float(GD.COOP_CFG.laneWiden) * (n - 1)); st.laneLen = Sim.C("laneLen") * (1 + float(GD.COOP_CFG.laneLengthen[n - 1]))
		if int(_arg("--strips", "0")): st.strips = int(_arg("--strips"))
		if _arg("--split") != "": st.strips = 2      # Split Lane's two lanes
		if not view.is_node_ready(): await process_frame
		view.show_battle(st)
		view.field._seed = -1
		var t := Time.get_ticks_usec()
		view.field.build_scenery(int(sd))
		var ms := (Time.get_ticks_usec() - t) / 1000.0
		var d: Dictionary = view.field._d
		var tris := {}
		for c in view.field.get_children():
			if c.is_queued_for_deletion(): continue
			for w in ["Rock", "Peaks", "InkMarks", "Road"]:
				if str(c.name).begins_with(w): tris[w] = (c.mesh.surface_get_array_len(0) if w in ["Rock", "Peaks"] else c.mesh.surface_get_array_index_len(0)) / 3
			if c is MultiMeshInstance3D and str(c.name).begins_with("Plant"): tris["Plants"] = tris.get("Plants", 0) + c.multimesh.instance_count * c.multimesh.mesh.surface_get_array_len(0) / 3
		print("seed %s: %.0f ms, triangles %s, %s then %s, mark %s, camp %s" % [sd, ms, tris, d.theme, d.second, d.mark, d.camp])
		for k in ["far", "near", "path", "back"]: print("   ", k, ": ", ", ".join(d[k].map(func(p): return p.id + ("~" if p.mir else ""))))
		for shot in _arg("--view", "lane").split(","): await _shot(out, "%s_%s" % [sd, shot], shot)
	OS.kill(OS.get_process_id())      # quit() now and then hangs in the software renderer

func _shot(out: String, name_: String, shot: String) -> void:
	var cam = view.camera
	cam.set_build_view(false, true); cam.reset_view()
	cam.turn = PI if shot == "back" else 0.0; cam.settle_view()
	match shot:
		"high": cam.zoom = 1.3
		"mid": cam.zoom = 0.6; cam.centre_on(Vector3(view.field.mid(), 0, -4.0))
		"close": cam.zoom = 0.42; cam.centre_on(Vector3(float(_arg("--at", str(view.field.mid()))), 0, float(_arg("--z", "-7"))))
	for i in 3:
		cam.snap(); view.draw(0.0)
		if shot == "menu":
			var V: Dictionary = load("res://godot/ui/stage/menu_battle.gd").VIEW
			var el := deg_to_rad(V.el); var az := deg_to_rad(V.az)
			cam.fov = 40.0; cam.look_at_from_position(V.t + Vector3(sin(az) * cos(el), sin(el), cos(az) * cos(el)) * V.dist, V.t)
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_jpg(out.path_join(name_ + ".jpg"), 0.9)
	if shot == "menu": cam.fov = cam.FOV
