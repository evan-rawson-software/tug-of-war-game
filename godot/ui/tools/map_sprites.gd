# Renders the game's own models into flat pictures for the painted run map (landmarks, tents, trees, rocks): transparent
# PNGs that godot/ui/tools/paint_map.py then works into the map. Needs a display:
#   xvfb-run -a -s "-screen 0 1280x1024x24" godot --path . --rendering-driver opengl3 -s godot/ui/tools/map_sprites.gd -- --out /some/dir
extends SceneTree

const Kit := preload("res://godot/battle/battle_kit.gd")
const Props := preload("res://godot/battle/field_props.gd")
const PX := 512

var out := "user://map_sprites"
var vp: SubViewport
var cam: Camera3D
var holder: Node3D

func _init() -> void:
	_go.call_deferred()

func _go() -> void:
	var a := OS.get_cmdline_user_args()
	if "--out" in a: out = a[a.find("--out") + 1]
	DirAccess.make_dir_recursive_absolute(out)
	vp = SubViewport.new(); vp.size = Vector2i(PX, PX); vp.transparent_bg = true; vp.own_world_3d = true
	vp.msaa_3d = Viewport.MSAA_8X; vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(vp)
	var env := Environment.new()
	env.background_mode = Environment.BG_CLEAR_COLOR
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("#d8d4e8"); env.ambient_light_energy = 0.55
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	var we := WorldEnvironment.new(); we.environment = env; vp.add_child(we)
	var sun := DirectionalLight3D.new(); sun.light_energy = 1.7; sun.light_color = Color("#fff0d0"); sun.shadow_enabled = true
	vp.add_child(sun); sun.look_at_from_position(Vector3(-7, 12, 9), Vector3.ZERO)
	cam = Camera3D.new(); cam.projection = Camera3D.PROJECTION_ORTHOGONAL; vp.add_child(cam)
	holder = Node3D.new(); vp.add_child(holder)
	await process_frame
	# the landmarks: the Warband building models as they are, with no plinth (their team cloth red, their glow warm)
	for id in ["h_frost", "u_shadow", "o_light", "de_light", "d_fire", "e_light", "u_light", "d_earth", "u_storm", "h_earth", "h_storm", "o_frost", "o_storm", "o_shadow"]:
		var m: Node3D = load("res://assets/buildings/v2/%s.glb" % id).instantiate()
		_dress(m)
		sun.light_energy = 1.15
		await snap("b_" + id, m)
	sun.light_energy = 1.7
	var r := Kit.rng(5)
	for i in 3:
		await snap("pine%d" % i, _bake(func(K): Props.pine(K), i))
		await snap("oak%d" % i, _bake(func(K): Props.round_tree(K), i))
		await snap("rocks%d" % i, _bake(func(K): Props.rocks(K), i))
		await snap("autumn%d" % i, _bake(func(K): _tree(K, ["#c98a3a", "#b5522c", "#d9a441"][i]), i))
		await snap("dead%d" % i, _bake(func(K): _dead(K, r), i))
	await snap("tent_red", _bake(func(K): Props.tent(K, "#a83a2c"), 1))
	await snap("tent_blue", _bake(func(K): Props.tent(K, "#3d6fd6"), 1))
	await snap("tent_purple", _bake(func(K): Props.tent(K, "#5a2a56"), 1))
	await snap("tent_teal", _bake(func(K): Props.tent(K, "#2f7f88"), 1))
	await snap("camp", _bake(_camp.bind(Props), 1))
	await snap("stall", _bake(_stall.bind(Props), 1))
	await snap("ring", _bake(_ring, 1))
	await snap("banner_blue", _bake(func(K): Props.banner(K, "#3d6fd6"), 1))
	await snap("banner_red", _bake(func(K): Props.banner(K, "#a83a2c"), 1))
	quit()

func _dress(n: Node) -> void:
	if n is MeshInstance3D and n.mesh:
		for i in n.mesh.get_surface_count():
			var m: Material = n.mesh.surface_get_material(i)
			if m == null: continue
			var c := {"Team": "#a82a20", "Glow": "#ffb347"}
			for k in c:
				if m.resource_name.begins_with(k):
					var d := StandardMaterial3D.new()
					d.albedo_color = Color(c[k]); d.roughness = 1.0
					if k == "Glow": d.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
					n.set_surface_override_material(i, d)
	for ch in n.get_children(): _dress(ch)

func _bake(fn: Callable, s: int) -> Node3D:
	var K := Kit.new(s + 1)
	fn.call(K)
	var mi := MeshInstance3D.new(); mi.mesh = K.bake()
	var n := Node3D.new(); n.add_child(mi)
	return n

func _camp(K, bf) -> void:
	K.push(Vector3(-0.9, 0, -0.5), Vector3(0, 0.5, 0), Vector3.ONE * 0.9); Props.tent(K, "#3F7A4E"); K.pop()
	K.push(Vector3(1.3, 0, 1.0), Vector3.ZERO, Vector3.ONE); Props.fire(K); K.pop()
	for i in 3: K.add(Kit.cone(0.26 - i * 0.07, 0.9 - i * 0.2, 7), ["#ff7a2a", "#ffb03a", "#ffe08a"][i], "glow", Vector3(1.3 + i * 0.03, 0.55 - i * 0.02, 1.0 + i * 0.12))

func _stall(K, bf) -> void:
	for sx in [-1, 1]:
		for sz in [-1, 1]: K.add(Kit.cyl(0.06, 0.07, 1.9, 6), "#6a4428", "wood", Vector3(sx * 1.05, 0.95, sz * 0.6))
	K.add(Kit.box(2.3, 0.65, 1.2), "#a5713f", "wood", Vector3(0, 0.4, 0))
	for i in 6: K.add(Kit.box(0.42, 0.07, 1.75), "#c8473b" if i % 2 == 0 else "#f1e6cf", "cloth", Vector3(-1.05 + i * 0.42, 2.0, 0.1), Vector3(0.3, 0, 0))
	K.push(Vector3(1.6, 0, 0.8), Vector3.ZERO, Vector3.ONE * 1.1); Props.barrel(K); K.pop()
	K.push(Vector3(-1.6, 0, 0.7), Vector3(0, 0.4, 0), Vector3.ONE * 0.9); Props.crate(K); K.pop()

func _ring(K) -> void:
	for i in 7:
		var a := i / 7.0 * TAU
		K.add(Kit.box(0.42, 1.5 + (i % 3) * 0.35, 0.3), "#a9a39a", "stone", Vector3(sin(a) * 1.5, 0.7, cos(a) * 1.2), Vector3(0, a, 0.05))
	K.add(Kit.ball(0.34, 10, 8), "#b99aff", "glow", Vector3(0, 0.9, 0))

func _tree(K, hex: String) -> void:
	K.add(Kit.cyl(0.13, 0.22, 1.5, 7), "#6e4a2e", "bark", Vector3(0, 0.75, 0))
	for p in [[0, 2.0, 0, 0.95], [0.55, 1.65, 0.2, 0.65], [-0.5, 1.7, 0.1, 0.65], [0.1, 2.6, 0, 0.6]]:
		K.add(K.lumpy(p[3], 0.12, 1, true), hex, "leaf", Vector3(p[0], p[1], p[2]))

func _dead(K, r) -> void:
	K.add(Kit.cyl(0.07, 0.17, 1.9, 6), "#4a3a34", "bark", Vector3(0, 0.95, 0))
	for i in 5:
		var a: float = r.call() * TAU
		var y: float = 0.9 + i * 0.2
		K.add(Kit.cyl(0.025, 0.06, 0.9, 5), "#4a3a34", "bark", Vector3(sin(a) * 0.32, y + 0.25, cos(a) * 0.32), Vector3(cos(a) * 0.8, 0, -sin(a) * 0.8))

func _bounds(n: Node, xf: Transform3D, acc: Array) -> void:
	if n is Node3D: xf = xf * n.transform
	if n is MeshInstance3D and n.mesh: acc.append(xf * n.mesh.get_aabb())
	for c in n.get_children(): _bounds(c, xf, acc)

func snap(name: String, m: Node3D) -> void:
	for c in holder.get_children(): c.free()
	holder.add_child(m)
	var acc := []; _bounds(m, Transform3D.IDENTITY, acc)
	var box: AABB = acc[0]
	for b in acc: box = box.merge(b)
	var el := deg_to_rad(28.0); var az := deg_to_rad(28.0)
	var dir := Vector3(sin(az) * cos(el), sin(el), cos(az) * cos(el))
	cam.position = box.get_center() + dir * 40.0
	cam.look_at(box.get_center())
	var mx := 0.0
	for i in 8:
		var p := cam.global_transform.affine_inverse() * box.get_endpoint(i)
		mx = maxf(mx, maxf(absf(p.x), absf(p.y)))
	cam.size = mx * 2.02
	for i in 3: await RenderingServer.frame_post_draw
	var img := vp.get_texture().get_image()
	img.save_png(out.path_join(name + ".png"))
	print(name)
