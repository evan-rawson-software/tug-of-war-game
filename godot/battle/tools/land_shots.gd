# Pictures of a battlefield (godot/battle/lands/) in the real battle screen, always the same fight:
#   LAND_RAW=1 godot --path . -s godot/battle/tools/land_shots.gd -- --land painted --out <dir> --do lane,close [--seed 7] [--size 1920x1080] [--turn 180 (degrees)]
#   --land meadow: the first field. --do: any of lane hud close near far build foe fog scorch safe coop coop4 empty map menu ink, or shots (most of them),
#   cost (draw calls, triangles, memory, frame time and how long the field takes to build), or serve (stays open and takes orders
#   from <dir>/cmd, loading the battlefield's files again each time). ink: the Ink Legend sample knights and keep, from --ink <folder with knight.glb and keep.glb>.
extends SceneTree

const DT := 0.05
var scr
var view
var out := ""

func _initialize() -> void: _go.call_deferred()

func _arg(k: String, d := "") -> String:
	var a := OS.get_cmdline_user_args(); var i := a.find(k)
	return a[i + 1] if i >= 0 else d

func _go() -> void:
	out = _arg("--out"); DirAccess.make_dir_recursive_absolute(out)
	var what := _arg("--do", "lane")
	var gs := root.get_node_or_null("GameSettings")
	if gs: gs.guide.done = true
	Engine.max_fps = 0
	if what == "cost": await _cost(); quit(); return
	await _battle(); _smooth()
	_field_for("")
	if what == "serve": await _serve(); return
	await _shots(("lane,empty,hud,close,build,foe,fog,scorch,safe,ink,map,menu,coop,coop4" if what == "shots" else what).split(","))
	quit()

func _shots(list: PackedStringArray) -> void:
	for s in list: await _shot(s)

# stays open and takes orders from OUT/cmd (shoot.sh writes them): loads the look's files again and takes the shots
func _serve() -> void:
	var cmd := out.path_join("cmd")
	RenderingServer.render_loop_enabled = false
	print("ready")
	while true:
		if not FileAccess.file_exists(cmd): OS.delay_msec(150); await process_frame; continue
		var what := FileAccess.get_file_as_string(cmd).strip_edges(); DirAccess.remove_absolute(cmd)
		if what == "stop": quit(); return
		if what != "":
			var t := Time.get_ticks_msec()
			RenderingServer.render_loop_enabled = true
			if _swap():
				print("field built in %d ms" % (Time.get_ticks_msec() - t))
				await _shots(what.split(","))
				var P := Performance
				print("draw calls %d, triangles %d, texture MB %.0f" % [P.get_monitor(P.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), P.get_monitor(P.RENDER_TOTAL_PRIMITIVES_IN_FRAME), P.get_monitor(P.RENDER_TEXTURE_MEM_USED) / 1048576.0])
			RenderingServer.render_loop_enabled = false
		print("done"); FileAccess.open(out.path_join("done"), FileAccess.WRITE).store_string("1")

# the field again from its files as they are now
func _swap() -> bool:
	if _land() != "":
		var p: String = view.LANDS % _land()
		load("res://godot/battle/lands/land.gd").call("forget")
		var S = ResourceLoader.load(p, "", ResourceLoader.CACHE_MODE_IGNORE)
		if S == null or not S.can_instantiate(): print("field.gd does not load"); return false
		S.take_over_path(p)
	view.set_land(""); _field_for("")
	return true

func _land() -> String:
	var l := _arg("--land", "meadow")
	return "" if l == "meadow" else l

# the twists and co-op's bigger lane, on the same battle
var _now := ""
func _field_for(s: String) -> void:
	var GD = load("res://godot/sim/game_data.gd"); var Sim = load("res://godot/sim/sim.gd")
	var st: Dictionary = scr.ctl.st
	var n: int = {"coop": 2, "coop4": 4}.get(s, 1)
	st.laneHalf = Sim.C("laneHalf") * (1 + float(GD.COOP_CFG.laneWiden) * (n - 1)); st.laneLen = Sim.C("laneLen") * (1 + float(GD.COOP_CFG.laneLengthen[n - 1]))
	st.enemy.land = _land(); st.enemy.seed = int(_arg("--seed", "7"))
	st.twists = load("res://godot/sim/twists.gd").rules([s]) if s in ["fog", "scorch"] else {}
	var t := Time.get_ticks_msec()
	view.field._seed = -1
	view._lay(st)
	print("  laid in %d ms" % (Time.get_ticks_msec() - t))
	scr.board.on_land(view.field)
	for tw in view.field.towers: tw.reset()
	view.fx.scars.clear()
	_now = s

# the same battle every time: six of your buildings in a grown base, both armies in the middle of the lane, every element
func _battle() -> void:
	var Sim = load("res://godot/sim/sim.gd"); var GD = load("res://godot/sim/game_data.gd"); GD.ensure()
	seed(11)
	if scr: scr.queue_free(); await process_frame
	scr = load("res://godot/battle_ui/battle_screen.tscn").instantiate(); root.add_child(scr)
	view = scr.view
	await process_frame
	scr.standalone = true
	var setup: Dictionary = scr.Ctl.sample_setup(7)
	scr.start(setup, {})
	var st: Dictionary = scr.ctl.st
	var me = st.sides[0]
	me.gold = 5000.0
	for id in setup.playerIds:
		var done := false
		for y in 8:
			for x in 8:
				if not done and Sim.canPlace(me, GD.DEF[id], x, y, 0): Sim.place(st, 0, id, x, y, 0); done = true
	for b in me.placed:
		for k in 3:
			if Sim.needsPath(b, b.level): Sim.choosePath(st, 0, b.uid, "A")
			Sim.upgrade(st, 0, b.uid, "A")
	scr.board.sync()
	me.gold = 150.0
	Sim.startRound(st)
	st.units.clear()
	var ours := ["Winterguard Knight", "Winterguard Knight", "Ember Archer", "Ember Archer", "Nightblade", "Pikeman", "Pale Priest", "Stormbow", "Stormbow", "Frostwing", "Earthshaker", "Pikeman", "Fallen Lancer", "Pikeman", "Nightblade"]
	var theirs := ["Grunt", "Grunt", "Wight", "Wraith", "Shade Imp", "Frost Wolf", "Frost Wolf", "Wyvern Rider", "Flame Adept", "Flame Adept", "Gargoyle", "Headhunter", "Wight", "Grunt", "Frost Wolf"]
	var by := {}
	for b in GD.BUILDINGS: if b.get("unit") != null: by[b.unit.name] = b
	var lh: float = st.laneHalf - 1.2
	for si in 2:
		var names: Array = ours if si == 0 else theirs
		for i in names.size():
			var b = by.get(names[i])
			if b == null: print("no unit ", names[i]); b = by["Grunt"]
			var sp: Dictionary = b.unit.duplicate(true); sp.hp = float(sp.hp) * 2.6
			var far := float(sp.rng) > 4.0
			var pos: float = st.laneLen / 2.0 + (-1 if si == 0 else 1) * ((17.0 if far else 9.0) + float((i * 7) % 5) * 1.4 + (9.0 if i % names.size() >= 12 else 0.0))
			Sim.makeUnit(st, si, sp, pos, 0, b.faction, b.element, false, lerpf(-lh, lh, fposmod(i * 0.382 + si * 0.2, 1.0)))
	scr.set_process(false)
	view.auto_draw = false
	view.camera.set_process(false)
	scr.hud.hide_banner(); scr.hud.set_phase_visuals(false)
	view.camera.set_build_view(false, true); view.camera.reset_view(); view.camera.snap()
	for i in 6: await process_frame      # models and pictures load
	for i in 66: _step(DT)               # 3.3 s in: the lines have met
	scr.ctl._last_phase = st.phase
	for i in 3: await process_frame

func _step(dt: float) -> void:
	load("res://godot/sim/sim.gd").tick(scr.ctl.st, dt)
	view.alpha = 1.0; view.draw(dt)

func _marks() -> void:   # two battle scars of every kind beside the fight
	var s = view.fx.scars
	var i := 0
	for k in ["scorch", "crater", "pit", "ice", "bolt", "gash", "cleave"]:
		s.hit(k, -14.0 + i * 4.6, 3.4 if i % 2 else -3.2, 1.9, 0.4); i += 1
	s.update(view.units, 0.3, 0.3)

func _hud(on: bool) -> void:
	scr.hud.visible = on
	for c in scr.hud.get_children(): if c is CanvasLayer: c.visible = on
	if scr.hud is CanvasLayer: scr.hud.visible = on

func _shot(s: String) -> void:
	var cam = view.camera
	var kind := s if s in ["fog", "scorch", "coop", "coop4"] else ""
	if kind != _now: _field_for(kind)
	_hud(s == "hud")
	view.set_access(false, s == "safe")
	_ink(s == "ink")
	cam.set_build_view(s == "build", true); cam.reset_view()
	cam.turn = deg_to_rad(float(_arg("--turn", "0"))); cam.settle_view()
	match s:
		"close", "safe": cam.zoom = 0.46; cam.centre_on(Vector3(0.5, 0, 0.6))
		"ink": cam.zoom = 0.5; cam.centre_on(Vector3(-1.0, 0, 0.0))
		"foe": cam.zoom = 0.52; cam.centre_on(Vector3(view.field.foe_x - 5.0, 0, -1.0))
		"scorch": _marks()
		"hud": scr.hud.refresh(); scr.hud.frame(0.1)
		"near": cam.zoom = 0.25; cam.centre_on(Vector3(-3.0, 0, 2.0))
		"far": cam.zoom = 1.3
	var gone := s in ["empty", "ink", "menu"]       # the field alone: compare with lane to see how units stand out (contrast.py)
	for n in [view.units, view.power, view.fx, view.overlay]: n.visible = not gone
	for i in 4:
		cam.snap(); view.draw(0.0)
		if s == "menu":   # the camera behind the title (ui/stage/menu_battle.gd VIEW)
			var V: Dictionary = load("res://godot/ui/stage/menu_battle.gd").VIEW
			var el := deg_to_rad(V.el); var az := deg_to_rad(V.az)
			cam.fov = 40.0; cam.look_at_from_position(V.t + Vector3(sin(az) * cos(el), sin(el), cos(az) * cos(el)) * V.dist, V.t)
		await process_frame
	if s == "map": await _map(); return
	if s == "hud": for i in 20: scr.hud.frame(0.05); await process_frame
	await RenderingServer.frame_post_draw
	var img := root.get_texture().get_image()
	if s == "menu": cam.fov = cam.FOV
	img.save_png(out.path_join(s + ".png")); print("shot ", s)

# the minimap as the battle HUD shows it, four times as large
func _map() -> void:
	var P = load("res://godot/battle_ui/map_pictures.gd").new(); P.view = view; root.add_child(P)
	var m = scr.hud.get("minimap")
	var pics = m.pictures if m else P
	pics.take_ground(16.0)
	for i in 6: await process_frame
	await RenderingServer.frame_post_draw
	pics.ground.get_texture().get_image().save_png(out.path_join("map_photo.png"))
	pics.painted.get_texture().get_image().save_png(out.path_join("map.png")); print("shot map")
	P.queue_free()
	view.camera.make_current()

# the sample knight and keep in Ink Legend (flat steps, a black outline), standing on this battlefield in both team colours
const INK := """shader_type spatial; render_mode unshaded, cull_%s; uniform vec3 team : source_color; uniform vec3 el : source_color; uniform float hull = 0.0;
varying vec3 wn;
void vertex() { wn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz); vec4 p = MODELVIEW_MATRIX * vec4(VERTEX, 1.0); VERTEX += NORMAL * hull * (1.0 - UV.y) * 4.0 * 0.00075 * -p.z / length(MODEL_MATRIX[0].xyz); }
vec3 h(float r, float g, float b) { return pow(vec3(r, g, b) / 255.0, vec3(2.2)); }
void fragment() { int k = int(UV.x * 16.0); vec3 c = h(244.0, 234.0, 213.0); vec3 ink = h(20.0, 17.0, 29.0);
	if (k == 0 || k == 6) c = ink * 1.6; else if (k == 2) c = h(255.0, 194.0, 42.0); else if (k == 3 || k == 13) c = team; else if (k == 4) c = team * 0.4; else if (k == 5 || k == 8 || k == 10) c = el; else if (k == 7) c = h(128.0, 120.0, 153.0); else if (k == 9) c = h(190.0, 205.0, 220.0); else if (k == 11) c = h(110.0, 74.0, 52.0); else if (k == 14) c = ink;
	float s = dot(normalize(wn), normalize(vec3(-0.55, 0.75, 0.35))); c *= s > 0.25 ? 1.0 : (s > -0.15 ? 0.52 : 0.2);
	ALBEDO = hull > 0.0 ? ink : c; }"""
var _inks: Node3D
func _ink(on: bool) -> void:
	if _inks: _inks.visible = on
	if not on or _inks or _arg("--ink") == "": return
	_inks = Node3D.new(); view.add_child(_inks)
	for w in [["knight", ["base", "R_1", "blade_good", "E_%s_0"]], ["keep", ["base", "R_1", "M", "E_%s_0"]]]:
		var d := GLTFDocument.new(); var gs := GLTFState.new(); d.append_from_file(_arg("--ink").path_join(w[0] + ".glb"), gs); var scn := d.generate_scene(gs)
		for side in 2:
			for i in (6 if w[0] == "knight" else 1):
				var el: Array = [["Frost", "#4fe0f2"], ["Fire", "#ff7a1e"], ["Shadow", "#b52ce6"], ["Light", "#f6e8b6"], ["Storm", "#7c74ff"], ["Earth", "#c98a3c"]][i]
				var n := Node3D.new(); _inks.add_child(n)
				n.position = Vector3((-1 if side == 0 else 1) * (2.2 + (i % 3) * 2.4) - 0.5, 0, -3.6 + i * 1.45) if w[0] == "knight" else Vector3((-1 if side == 0 else 1) * 13.0, 0, -1.0)
				n.rotation.y = (PI / 2 if side == 0 else -PI / 2) if w[0] == "knight" else 0.0
				var mats := []
				for cull in ["back", "front"]:
					var m := ShaderMaterial.new(); m.shader = Shader.new(); m.shader.code = INK % cull
					m.set_shader_parameter("team", Color("#2f72ea") if side == 0 else Color("#e03a2c")); m.set_shader_parameter("el", Color(el[1])); m.set_shader_parameter("hull", 1.0 if cull == "front" else 0.0); mats.append(m)
				mats[0].next_pass = mats[1]
				for part in w[1]:
					var src = scn.find_child((part % el[0]) if "%" in part else part, true, false)
					if src == null: continue
					var mi := MeshInstance3D.new(); mi.mesh = src.mesh; mi.transform = src.transform; mi.material_override = mats[0]; n.add_child(mi)
		scn.free()
const L := preload("res://godot/battle/battle_lane.gd")

func _smooth() -> void:   # --msaa 4: smoother edges
	root.msaa_3d = {"4": Viewport.MSAA_4X, "2": Viewport.MSAA_2X}.get(_arg("--msaa"), Viewport.MSAA_DISABLED)

func _cost() -> void:
	await _battle(); _smooth()
	_field_for("")
	_hud(false)
	view.camera.reset_view(); view.camera.snap()
	RenderingServer.viewport_set_measure_render_time(root.get_viewport_rid(), true)
	for i in 6: view.draw(0.0); await process_frame
	var t := []
	for i in 24:
		var a := Time.get_ticks_usec(); view.draw(0.0); await process_frame; await RenderingServer.frame_post_draw
		t.append((Time.get_ticks_usec() - a) / 1000.0)
	t.sort()
	var P := Performance
	var all := {"ms": snappedf(t[12], 0.1), "draws": P.get_monitor(P.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), "tris": P.get_monitor(P.RENDER_TOTAL_PRIMITIVES_IN_FRAME),
		"tex_mb": snappedf(P.get_monitor(P.RENDER_TEXTURE_MEM_USED) / 1048576.0, 0.1), "buf_mb": snappedf(P.get_monitor(P.RENDER_BUFFER_MEM_USED) / 1048576.0, 0.1)}
	print("COST ", JSON.stringify(all))
	FileAccess.open(out.path_join("cost.json"), FileAccess.WRITE).store_string(JSON.stringify(all))
