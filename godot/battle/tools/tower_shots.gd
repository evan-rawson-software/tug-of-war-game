# Pictures of the towers: how they grow with each upgrade and break as their life falls, in the battle's own light and
# seen from the lane's camera angle.
# With --art=ink the sheets show the battle's own tower with all it moves: --element Fire (or all: the seven in turn), --studs.
#   xvfb-run -a -s "-screen 0 2400x1400x24" godot --path . --rendering-driver opengl3 res://godot/battle/tools/tower_shots.tscn -- --out <dir> --mode <mode>
#         [--art=warband|classic|ink] [--side 0 (yours) | 1 (the enemy's)] [--size 2000x700] [--el 40] [--safe]
# stages: one level's six states in a row (--level 3).   levels: the seven levels, whole (--state 0).
# grid:   levels 0, 2, 4 and 6 (--levels 0,2,4,6) against the six states.
# kinds:  whose towers they are, side by side: --kinds magra,odrane,ilvane,hadrum --names "Magra,Ser Odrane,..." at --level and --state. Every sheet takes --kind magra, too.
# battle: the real battle from the battle camera, for each of --stages 5,1 0.8,0.6,...: --you and --foe are level,life
#         (--foe 3,0.35), --leader magra, or --players 3 [--leaders hadrum,ilvane,magra], for a tower that is somebody's (--usual: the usual one all the same; --kind ysolt: just the look), --t battle seconds first, --zoom, --at you|foe (centre on that tower), --ground <which stop: another landmark>; --name the file's.
# cost:   what the picture of --mode battle takes to draw: the middle of 40 frames, draw calls, triangles, texture and mesh memory (one line, COST).
# clip:   frames of a real battle (--fps 30) while the --at tower's life steps down: --life 0.9,0.75,0.55,0.35,0.15,0 with
#         --hold seconds on each; --level its level. Then:  ffmpeg -framerate 30 -i <dir>/f_%04d.png -pix_fmt yuv420p clip.mp4
# arrow:  the real battle as the --at tower's shot is on its way (--k 0.5 of it, the --nth such shot), with --zoom and --element; --strip 4: that many frames of one flight.
extends Node

const Sim := preload("res://godot/sim/sim.gd")
const GD := preload("res://godot/sim/game_data.gd")
const Trace := preload("res://godot/tests/scripted.gd")
const L := preload("res://godot/battle/battle_lane.gd")
const Kit := preload("res://godot/battle/battle_kit.gd")
const BM := preload("res://godot/battle_ui/building_models.gd")
const Tower := preload("res://godot/battle/battle_tower.gd")
const Classic := preload("res://godot/battle/classic_tower.gd")
const View := preload("res://godot/battle/battle_view.tscn")
const Looks := preload("res://godot/battle/unit_looks.gd")
const STATES := ["Whole", "80%", "60%", "40%", "20%", "Fallen"]
const STAND := Vector3(0, 0, 60)       # away from the lane

var a := {"--out": "user://towers", "--mode": "stages", "--art": "warband", "--side": "1", "--size": "2000x700", "--el": "42", "--level": "3",
	"--state": "0", "--levels": "0,2,4,6", "--t": "16", "--zoom": "1", "--name": "", "--fps": "30", "--life": "0.95,0.75,0.55,0.35,0.15,0", "--hold": "2", "--at": "foe"}
var view
var st: Dictionary
var sc: Dictionary
var cl: CanvasLayer

func _ready() -> void:
	GD.ensure()
	var args := OS.get_cmdline_user_args()
	for i in args.size():
		if args[i].begins_with("--art="): a["--art"] = args[i].substr(6)
		elif args[i].begins_with("--"): a[args[i]] = args[i + 1] if i + 1 < args.size() and not args[i + 1].begins_with("--") else "1"
	DirAccess.make_dir_recursive_absolute(a["--out"])
	get_window().mode = Window.MODE_WINDOWED
	_size(a["--size"])
	view = View.instantiate(); add_child(view)
	view.auto_draw = false
	cl = CanvasLayer.new(); cl.layer = 9; add_child(cl)
	if a.has("--safe"): view.units.set_safe(true); view.field.set_teams(["#2f7fd8", "#e39400"])
	if a.has("--calm"): view.power.set_calm(true); view.fx.calm = true
	await call("_" + a["--mode"])
	get_tree().quit()

func _size(s: String) -> void:
	var p := s.split("x")
	get_window().size = Vector2i(int(p[0]), int(p[1]))

func _name(d: String) -> String:
	return a["--name"] if a["--name"] != "" else "%s-%s-%s" % [d, a["--art"], "yours" if a["--side"] == "0" else "enemy"]

func _save(name: String, wait := 3) -> void:
	for i in wait: await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var path: String = a["--out"].path_join(name + ".png")
	get_viewport().get_texture().get_image().save_png(path)
	if wait > 1: print("saved ", path)

# ---------- the sheets ----------
func _stages() -> void:
	var cells := []
	for d in 6: cells.append([int(a["--level"]), d, STATES[d]])
	await _sheet([cells], [], "stages")

func _levels() -> void:
	var cells := []
	for lv in 7: cells.append([lv, int(a["--state"]), "Start" if lv == 0 else "Upgrade %d" % lv])
	await _sheet([cells], [], "levels")

func _kinds() -> void:
	var ks: PackedStringArray = a["--kinds"].split(","); var ns: PackedStringArray = a.get("--names", a["--kinds"]).split(",")
	await _sheet([range(ks.size()).map(func(k): return [int(a["--level"]), int(a["--state"]), ns[k], ks[k]])], [], "kinds")

func _grid() -> void:
	if a["--size"] == "2000x700": _size("1900x1390")
	var rows := []; var names := []
	for s in a["--levels"].split(","):
		var lv := int(s); var cells := []
		for d in 6: cells.append([lv, d, STATES[d] if rows.is_empty() else ""])
		rows.append(cells); names.append("Start" if lv == 0 else "Upgrade %d" % lv)
	await _sheet(rows, names, "grid")

# rows of towers on open ground, straight on to the camera, which looks down as the lane's does and from the same side
func _sheet(rows: Array, names: Array, file: String) -> void:
	for c in view.field.get_children(): c.visible = false
	var sand := MeshInstance3D.new(); sand.mesh = PlaneMesh.new(); sand.mesh.size = Vector2(400, 400); sand.position = STAND; add_child(sand)      # the lane's own colour under them
	var sm := StandardMaterial3D.new(); sm.albedo_color = Color("#8f8166"); sm.roughness = 1.0; sm.metallic_specular = 0.0; sand.material_override = sm
	view.overlay.visible = false
	view.env.fog_enabled = false
	for c in view.get_children(): if c is CanvasLayer: c.visible = false
	await get_tree().process_frame
	var side := int(a["--side"])
	var el := deg_to_rad(float(a["--el"]))
	var az: float = view.camera._fit_battle.get("az", 0.6)
	var back := Vector3(-cos(el) * cos(az), sin(el), cos(el) * sin(az))      # from the towers to the camera
	var right := Vector3.UP.cross(back).normalized()
	var up := back.cross(right)
	var n: int = rows[0].size()
	var into := Vector3(back.x, 0, back.z).normalized()
	var gap := 5.7 if names.size() else 6.4                    # how far apart they stand
	# each row is as tall on the screen as its tallest tower needs
	var ys := []; var h := 1.5 if names.size() else 0.2
	for r in rows:
		var hi := 0.0
		var keep: bool = r.any(func(c): return (c[3] if c.size() > 3 else a.get("--kind", "")).begins_with("keep"))
		for c in r: hi = maxf(hi, (Classic.GEM[c[0]] * 0.8 + (4.2 if keep else 1.3)) * cos(el))      # a keep's back tower stands higher on the screen
		h += hi; ys.append(h); h += 2.35 * sin(el) + (0.3 if names.size() else 1.5)
	var tags := []
	for y in rows.size():
		for x in n:
			var c: Array = rows[y][x]
			var pos: Vector3 = STAND + right * (x - (n - 1) / 2.0) * gap + into * (ys[y] - h / 2.0) / sin(el)
			_tower(pos, side, c[0], c[1], c[3] if c.size() > 3 else a.get("--kind", ""))
			if c[2] != "": tags.append([pos, c[2], y])
	var cam := Camera3D.new(); cam.projection = Camera3D.PROJECTION_ORTHOGONAL; cam.keep_aspect = Camera3D.KEEP_WIDTH
	var wide := n * gap + (3.4 if names.size() else 0.6)
	cam.size = wide; cam.near = 1.0; cam.far = 400.0
	var w := mini(get_window().size.x, floori(1390.0 * wide / h))
	_size("%dx%d" % [w, ceili(h * w / wide)])
	add_child(cam); cam.current = true
	cam.global_transform = Transform3D(Basis(right, up, back), STAND - (right * 1.55 if names.size() else Vector3.ZERO) + back * 120.0)
	view.sun.directional_shadow_max_distance = 260.0
	for i in 2: await get_tree().process_frame
	var px := get_viewport().get_visible_rect().size.x / wide
	for t in tags:
		var p := cam.unproject_position(t[0])
		if names.size(): _label(t[1], Vector2(p.x, 14), int(px * 0.72), true)
		else: _label(t[1], Vector2(p.x, p.y + 2.55 * px * sin(el)), int(px * 0.72), true)
	for y in names.size():
		var p := cam.unproject_position(STAND - right * ((n - 1) / 2.0 * gap + 4.4) + into * (ys[y] - h / 2.0) / sin(el) + Vector3(0, 4.5, 0))
		_label(names[y].replace(" ", "\n"), p, int(px * 0.66), true)
	await _save(_name(file), 6)

func _label(text: String, at: Vector2, size: int, centre: bool) -> void:
	var l := Label.new(); l.text = text
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", Color("#f7ecd2")); l.add_theme_color_override("font_outline_color", Color(0.08, 0.05, 0.06))
	l.add_theme_constant_override("outline_size", maxi(4, size / 4)); l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	cl.add_child(l)
	l.reset_size()
	l.position = at - (Vector2(l.size.x / 2, 0) if centre else Vector2.ZERO)

# one tower as the lane draws it: its mesh, torches and fires, smoke as it hangs, and the crystal
func _tower(pos: Vector3, side: int, lv: int, d: int, kind := "") -> void:
	var T: Dictionary = L.TEAMS[side].duplicate(); T.main = view.field.teams[side]
	if a["--art"] == "ink": _whole(pos, side, lv, d, T, kind); return
	var n := Node3D.new(); n.position = pos
	n.transform = Transform3D(Basis.from_euler(Vector3(0, PI / 2 if side == 0 else -PI / 2, 0)).scaled(Vector3.ONE * 0.8), pos)
	add_child(n)
	var o := Tower.look(lv, d, T, side)
	var m := MeshInstance3D.new(); n.add_child(m); Tower.dress(m, o)
	for p in o.torches: _flame(n, p, 0.55)
	for f in o.fires: _flame(n, f[0], f[1] * 1.2)
	if d < 5:
		var c := MeshInstance3D.new(); var oct := SphereMesh.new(); oct.radius = 0.42; oct.height = 0.84; oct.radial_segments = 4; oct.rings = 1
		var s: float = [0.85, 1.0, 1.1, 1.3, 1.45, 1.6, 1.9][lv]
		c.mesh = oct; c.scale = Vector3(1, 1.55, 1) * s; c.position = o.gem; c.material_override = _plain(Color(T.glow))
		n.add_child(c)

# Ink Legend: the tower of the battle itself, with all it moves. --element Fire: the one it has taken
var _n := 0
func _whole(pos: Vector3, side: int, lv: int, d: int, T: Dictionary, kind := "") -> void:
	var tw = Tower.new(side, T, view.field._flame_mesh, view.field._flame_mats); add_child(tw); tw.position = pos
	if a.has("--element"): tw.cols = [Looks.ECOL[["Fire", "Frost", "Storm", "Earth", "Shadow", "Light", "Aether"][_n % 7] if a["--element"] == "all" else a["--element"]]]; tw.element_col = tw.cols[0]
	_n += 1
	tw.kind = kind; tw._wear(lv, d); tw.snap_gems(); tw._smoke_t = 1e9
	var up := maxi(0, lv) if a.has("--studs") else 0
	tw._studs.visible = d < 5 and up > 0; tw._studs.multimesh.visible_instance_count = up
	tw._gem_moves(0.0, 1.3, view.fx); tw._burn(0.0, 1.3, view.fx)
	print("tower %d stage %d: %.2f ms" % [lv, d, tw.swap_usec / 1000.0])

func _flame(n: Node3D, p: Vector3, s: float) -> void:
	for j in 2:
		var c := MeshInstance3D.new(); c.mesh = Kit.cone(0.28, 0.9, 6); c.material_override = _plain(Color("#ffe07a") if j else Color("#ff9a3c"))
		c.scale = Vector3.ONE * s * (0.6 if j else 1.0); c.position = p + Vector3(0, 0.35 * s - (0.08 * s if j else 0.0), 0.0) ; c.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		n.add_child(c)

func _plain(c: Color) -> Material:
	var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.albedo_color = c
	return m

# ---------- the real battle ----------
func _start(t: float) -> void:
	sc = Trace.scenario(int(a.get("--seed", "3")))
	var o: Dictionary = sc.opts.duplicate(true)
	if a.has("--leader"): o.player = o.get("player", {}).merged({"rules": {"commander": a["--leader"]}}, true)
	if a.has("--players"): o.coop = range(int(a["--players"]) - 1).map(func(k): return {"ids": sc.pool, "enemy": Sim.rollEnemy(9 + k), "player": {"rules": {"commander": a.get("--leaders", ",,,,").split(",")[k + 1]}}})
	if a.has("--leaders"): o.player = o.get("player", {}).merged({"rules": {"commander": a["--leaders"].split(",")[0]}}, true)
	st = Sim.newBattle(sc.pool, Sim.rollEnemy(int(a.get("--seed", "3"))), o)
	if a.has("--ground"): st.enemy.ground = int(a["--ground"])
	Trace.bot(st, sc.r, sc.pool); Sim.startRound(st)
	view.set_base_box(view.camera.base_box)
	view.show_battle(st)
	if a.has("--usual") or a.has("--kind"): view.field.towers[0].kind = a.get("--kind", ""); view.field.towers[0].refresh()
	view.camera.set_build_view(false, true); view.camera.reset_view(); view.camera.snap()
	while st.phase != "over" and st.time < t - 2.0: _step()

func _step() -> void:
	if st.phase == "build": Trace.bot(st, sc.r, sc.pool); Sim.startRound(st)
	Sim.tick(st, L.DT)

func _hurt(i: int, lv: int, life: float) -> void:
	var s = st.sides[i]
	for x in st.sides: if x.team == i: while x.towerLvl < lv: Sim.raiseTower(s, x)
	s.towerHp = s.towerMaxHp * life

# --element Fire, or one for each player of a team: Fire,Frost,Storm
func _take() -> void:
	if not a.has("--element"): return
	var of: PackedStringArray = a["--element"].split(",")
	for s in st.sides: s.towerEl = of[(s.idx >> 1) % of.size()]

func _look() -> void:
	_take()
	view.camera.zoom = float(a["--zoom"])
	if float(a["--zoom"]) < 1.0: view.camera.centre_on(Vector3(L.TOWER_X[0 if a["--at"] == "you" else 1], 0, 0) + Vector3(1.6, 0, -1.2) * float(a.get("--lift", "2.6")))
	view.camera.snap()

func _battle(save := true) -> void:
	await get_tree().process_frame
	_start(float(a["--t"]))
	var you: PackedStringArray = a.get("--you", "0,1").split(","); var foe: PackedStringArray = a.get("--foe", "0,1").split(",")
	for i in 80:
		if i % 2 == 0: _step()
		_hurt(0, int(you[0]), float(you[1])); _hurt(1, int(foe[0]), float(foe[1]))
		view.alpha = 0.5 * (i % 2 + 1); view.draw(L.DT / 2)
		if i % 20 == 0: await get_tree().process_frame
	_look()
	view.draw(0.0)
	if save: await _save(_name("battle"), 3)

func _cost() -> void:
	await _battle(false)
	for i in 8: view.draw(0.0); await RenderingServer.frame_post_draw
	var t := []
	for i in 40:
		var us := Time.get_ticks_usec(); view.draw(0.0); await RenderingServer.frame_post_draw
		t.append((Time.get_ticks_usec() - us) / 1000.0)
	t.sort()
	var P := Performance
	print("COST %s: %.1f ms, %d draw calls, %d triangles, %.1f MB textures, %.1f MB meshes" % [view.field.towers[0].kind if view.field.towers[0].kind != "" else "usual", t[20],
		P.get_monitor(P.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), P.get_monitor(P.RENDER_TOTAL_PRIMITIVES_IN_FRAME), P.get_monitor(P.RENDER_TEXTURE_MEM_USED) / 1048576.0, P.get_monitor(P.RENDER_BUFFER_MEM_USED) / 1048576.0])

func _clip() -> void:
	await get_tree().process_frame
	_start(float(a["--t"]))
	var side := 0 if a["--at"] == "you" else 1
	var lives: PackedStringArray = a["--life"].split(",")
	var fps := int(a["--fps"]); var hold := float(a["--hold"])
	var frame := 0; var acc := 0.0; var fell := 0
	_look()
	for k in lives.size():
		var to := float(lives[k]); var from: float = st.sides[side].towerHp / st.sides[side].towerMaxHp if k else 1.0
		for i in int(hold * fps):
			# hit by hit down to this step in the first third of its time
			var life := lerpf(from, to, minf(1.0, ceilf(i * 12.0 / (hold * fps)) / 4.0))
			acc += 1.0 / fps
			while acc >= L.DT:
				acc -= L.DT
				if st.phase != "over": _hurt(side, int(a["--level"]), life); _step()
			if st.phase != "over": _hurt(side, int(a["--level"]), life)
			view.alpha = acc / L.DT
			view.draw(1.0 / fps); view.camera.snap()
			await _save("f_%04d" % frame, 1)
			frame += 1
	print("%d frames in %s" % [frame, a["--out"]])

# a tower's shot in the air: the battle runs until one is far enough on its way, and the camera looks half way between the two
func _arrow() -> void:
	await get_tree().process_frame
	_start(float(a["--t"]))
	var side := 0 if a["--at"] == "you" else 1; var nth := int(a.get("--nth", "1")); var strip := int(a.get("--strip", "0")); var at := float(a.get("--k", "0.5")); var sub := 0
	for i in 40000:
		if sub % 6 == 0: _step()
		_take()
		view.alpha = (sub % 6 + 1) / 6.0; view.draw(L.DT / 6); sub += 1
		for s in view.fx._shots:
			if not s.tower or s.shot.owner != side or s.shot.landed or s.t / s.dur < (0.04 if strip else at): continue
			if nth > 1:
				if not s.has("counted"): s.counted = true; nth -= 1
				continue
			if s.has("counted"): continue
			var mid: Vector3 = s.from.lerp(s.to, 0.55); mid.y = 0
			view.camera.zoom = float(a["--zoom"]); view.camera.centre_on(mid); view.camera.snap(); view.draw(0.0)
			await _save(_name("arrow"), 3)
			for j in range(1, strip):
				for q in 4:
					if sub % 6 == 0: _step()
					view.alpha = (sub % 6 + 1) / 6.0; view.draw(L.DT / 6); sub += 1
				await _save("%s_%d" % [_name("arrow"), j], 3)
			return
		if i % 200 == 0: await get_tree().process_frame
	print("no shot found")
