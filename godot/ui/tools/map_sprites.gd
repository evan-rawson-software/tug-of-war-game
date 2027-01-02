# Renders the run map's pieces in Ink Legend from the battlefield's own plants and rock (godot/battle/lands/ink/) and the stops' props: transparent PNGs that
# godot/ui/tools/paint_map.py works into the map (godot/ui/map/). Needs a display:
#   xvfb-run -a -s "-screen 0 1280x1024x24" godot --path . -s godot/ui/tools/map_sprites.gd -- --out /some/dir
extends SceneTree

const Place := preload("res://godot/ui/stage/place.gd")
const Props := preload("res://godot/ui/stage/props.gd")
const Plants := preload("res://godot/battle/lands/ink/plants.gd")
const Draw := preload("res://godot/battle/lands/ink/kit.gd")
const Kit := preload("res://godot/battle/battle_kit.gd")
const Ink := preload("res://godot/ink/ink.gd")
const Sites := preload("res://godot/ui/tools/map_sites.gd")
const PX := 768

var out := "user://map_sprites"
var vp: SubViewport
var cam: Camera3D
var env: Environment
var place

func _init() -> void: _go.call_deferred()

func _go() -> void:
	var a := OS.get_cmdline_user_args()
	if "--out" in a: out = a[a.find("--out") + 1]
	DirAccess.make_dir_recursive_absolute(out)
	vp = SubViewport.new(); vp.size = Vector2i(PX, PX); vp.transparent_bg = true; vp.own_world_3d = true
	vp.msaa_3d = Viewport.MSAA_8X; vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(vp)
	place = Place.new(); place.become("market"); place._mats()
	env = Environment.new(); env.background_mode = Environment.BG_CLEAR_COLOR; env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	var we := WorldEnvironment.new(); we.environment = env; vp.add_child(we); Ink.tone(env)
	var sun := DirectionalLight3D.new(); sun.light_energy = 1.35; sun.light_color = Color("#fff0d6"); sun.shadow_enabled = true; vp.add_child(sun); sun.look_at_from_position(Vector3(-11, 11, 6.5), Vector3.ZERO)
	cam = Camera3D.new(); cam.fov = 9.0; cam.far = 400; vp.add_child(cam)
	await process_frame
	var n := 0
	for k in [["pine0", "cedar"], ["oak0", "pine1"], ["oak1", "pine2"], ["autumn0", "pine1+"], ["autumn1", "pine2+"], ["autumn2", "cedar+"], ["dead0", "bare"], ["dead1", "bare"]]:
		var g: Array = Plants.grow(k[1].trim_suffix("+"), k[1].ends_with("+")); var h := Node3D.new(); h.rotation.y = 0.0 if n != 7 else 2.4; n += 1
		_add(h, g[0], place._leaf); _add(h, g[1], place._hull); await snap(k[0], h, 0.0060)
	await snap("rocks0", _rock(3, func(K): for q in [[0, 0, 1.0, 1.0], [1.5, 0.3, 0.62, 0.6], [-1.3, 0.5, 0.5, 0.45]]: _stone(K, q)), 0.0050)
	await snap("rocks1", _rock(8, func(K): for q in [[0, 0, 0.9, 0.8], [1.2, 0.5, 0.5, 0.45]]: _stone(K, q)), 0.0050)
	# hills to stand among the trees, one pair for each land: green stone, ochre, and the dark rock of the last one
	for q in [["hill", 14], ["dune", 1], ["crag", 10]]:
		for i in 2: await snap("%s%d" % [q[0], i], _rock(21 + i * 5, func(K): _range(K, q[1], [5, 4][i], [1.0, 0.86][i])), 0.0042)
	# the peaks of the mountain ranges, painted into the sheet
	for i in 7: await snap("peak%d" % i, _rock(40 + i, func(K): _peak(K, 0, i)), 0.0036)
	for i in 5: await snap("ash%d" % i, _rock(60 + i, func(K): _peak(K, 10, i + 1)), 0.0036)
	# the places among them (map_sites.gd), with embers in the tone they have no moss for
	var pal: PackedVector3Array = place._mat.get_shader_parameter("pal")
	for j in 3: var c := Color(["#ffb03a", "#f0702a", "#a3260f"][j]).srgb_to_linear(); pal[Sites.GLOW * 3 + j] = Vector3(c.r, c.g, c.b)
	place._mat.set_shader_parameter("pal", pal)
	for id in Sites.ALL: await snap(id, _rock(90 + id.hash() % 50, func(K): Sites.build(id, K)), Sites.ALL[id])
	Ink.grade(env, cam)
	var b := Node3D.new(); Props.put(b, "common", "banner", Vector3.ZERO, 0.0, 1.0); await snap("banner", b, 0.0)
	place.free()
	OS.kill(OS.get_process_id())      # quit() now and then hangs in the software renderer

func _add(h: Node3D, m: Mesh, mat: Material) -> void:
	var mi := MeshInstance3D.new(); mi.mesh = m; mi.material_override = mat; h.add_child(mi)
func _rock(seed_v: int, fn: Callable) -> Node3D:
	var K := Draw.Ink.new(Kit.rng(seed_v)); fn.call(K); var h := Node3D.new(); _add(h, K.mesh(), place._mat); return h
func _stone(K, q: Array) -> void: K.shard(Vector3(q[0], q[3], q[1]), q[2], q[3] * 1.05, [[0.0, 0.55], [0.35, 1.0], [1.0, 1.1]], {"n": 6, "jag": 0.10})
func _range(K, pal: int, n: int, big: float) -> void:
	for i in n:
		var x := (i - (n - 1) / 2.0) * 1.9; var h: float = big * (3.2 - absf(x) * 0.42) * K.rnd(0.85, 1.15)
		K.shard(Vector3(x, h, K.rnd(-0.9, 0.9)), h * 0.62, h, [[0.0, 0.05], [0.16, 0.30], [0.45, 0.68], [1.0, 1.35]], {"n": 6, "pal": pal, "line": 0.9, "lean": Vector3(K.rnd(-0.1, 0.12), 0, 0)})
func _peak(K, pal: int, i: int) -> void:
	var h := 7.0 + (i % 3) * 1.1
	K.shard(Vector3(0, h, 0), 2.5 + 0.2 * (i % 4), h, Draw.PEAK if i % 2 else [[0.0, 0.04], [0.10, 0.22], [0.40, 0.66], [0.48, 0.86], [1.0, 1.5]], {"n": 6 + i % 2, "pal": pal, "line": 0.8, "lean": Vector3(K.rnd(-0.08, 0.08), 0, 0)})
	if i % 3 != 1: var s := -1.0 if i % 2 else 1.0; K.shard(Vector3(s * 2.0, h * 0.62, 0.8), 1.5, h * 0.62, Draw.PEAK, {"n": 6, "pal": pal, "line": 0.8})

# thick: how heavy its outline is
func snap(name_: String, h: Node3D, thick: float) -> void:
	vp.add_child(h)
	if thick > 0.0: place._hull.set_shader_parameter("thick", thick)
	var box := AABB(); var first := true
	for mi in h.find_children("*", "MeshInstance3D", true, false):
		var b: AABB = h.transform * mi.transform * (mi.mesh.get_aabb() if thick > 0.0 else AABB(Vector3(-0.9, 0, -0.5), Vector3(1.8, 4.1, 1.0))); box = b if first else box.merge(b); first = false
	var el := deg_to_rad(22.0); var c := box.get_center(); var d := box.size.length() / 2.0 / tan(deg_to_rad(4.5)) * 1.06
	cam.look_at_from_position(c + Vector3(0.12 * cos(el), sin(el), cos(el)).normalized() * d, c)
	for i in 3: await RenderingServer.frame_post_draw
	vp.get_texture().get_image().save_png(out.path_join(name_ + ".png")); print(name_)
	h.free()
