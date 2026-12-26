# A stop of the run in Ink Legend: a piece of the battlefield's mountain path (godot/battle/lands/ink/) with another light on it, and the props of
# what is there (props.gd). The path, the rock, the plants and the mountains are the battlefield's own sections, laid in the order PLACES gives, so
# every stop looks like a place on the way between two battles. stage.gd shows it; nothing is ever fought here.
extends "res://godot/battle/lands/ink/field.gd"

const Ink := preload("res://godot/ink/ink.gd")
const Props := preload("res://godot/ui/stage/props.gd")
const BODY := preload("res://godot/ui/stage/place_ink.gdshader")
const ROAD := preload("res://godot/ui/stage/place_road.gdshader")
const FROM := -31.0

# far, near, path, back: sections from left to right, "~" in front of a mirrored one. shift: moves a layer along. light: LIGHTS
const PLACES := {
	"anvil": {"light": "night", "far": ["cedar_row", "~old_stairs", "slab", "doorway", "blades", "~pine_shelf"], "near": ["crumbled_bay", "low_path", "tongue", "crumbled_bay"], "path": ["kerb", "planks", "cracks", "kerb"], "back": ["masses", "watch", "needles", "masses"]},
	"market": {"light": "day", "far": ["bamboo_tongue", "cloth_line", "mist_gap", "bamboo_fence", "lanterns", "cedar_row"], "near": ["crumbled_bay", "tongue", "low_path", "crumbled_bay"], "path": ["road", "ruts", "leaves", "road"], "back": ["terraces", "masses", "thread_fall", "needles"]},
	"event": {"light": "dusk", "far": ["roped_trees", "cairns", "tarn", "small_roof", "needles", "lone_pine"], "near": ["split_corner", "tongue", "low_path", "crumbled_bay"], "path": ["raked", "disc", "raked", "moss"], "back": ["needles", "sky_arch", "horn", "masses"]},
	"spoils": {"light": "day", "far": ["pine_shelf", "broken_off", "slab", "watch", "blades", "cedar_row"], "near": ["crumbled_bay", "split_corner", "low_path", "crumbled_bay"], "path": ["cracks", "kerb", "leaves", "ruts"], "back": ["masses", "thread_fall", "table", "needles"]},
	"camp": {"light": "night", "far": ["cedar_row", "pine_shelf", "~fallen_trunk", "blades", "~pine_shelf", "cedar_row"], "near": ["crumbled_bay", "tongue", "low_path", "crumbled_bay"], "path": ["needles", "tracks", "roots", "ruts"], "back": ["masses", "table", "needles", "masses"]},
	"war": {"light": "dusk", "far": ["watch", "old_stairs", "cloth_line", "columns", "slab", "cedar_row"], "near": ["crumbled_bay", "tongue", "low_path", "crumbled_bay"], "path": ["kerb", "road", "kerb", "road"], "back": ["masses", "watch", "needles", "masses"]},
	"won": {"light": "day", "far": ["cedar_row", "lone_pine", "broken_off", "slab", "blades", "pine_shelf"], "near": ["crumbled_bay", "split_corner", "low_path", "crumbled_bay"], "path": ["tracks", "cracks", "tracks", "ruts"], "back": ["masses", "thread_fall", "table", "needles"]},
	"lost": {"light": "ash", "far": ["roped_trees", "needles", "broken_off", "skull", "blades", "roped_trees"], "near": ["split_corner", "crumbled_bay", "low_path", "crumbled_bay"], "path": ["bones", "rift", "tracks", "cracks"], "back": ["needles", "horn", "masses", "needles"]},
}
# lit, mid, dark: what the three tones of everything that stands are drawn toward, and how much of the way; ground: the path's, the same way; mist, deep:
# the gorge's; sun: where the light comes from; shade: a shadow on the path
const LIGHTS := {
	"day": {"mist": "#e3dfcf", "deep": "#b4beb6", "sun": Vector3(-11, 11, 5.5), "shade": Vector3(0.40, 0.42, 0.47)},
	"dusk": {"mist": "#d8b0a0", "deep": "#8b7c96", "sun": Vector3(-11, 7, 6), "shade": Vector3(0.34, 0.32, 0.46),
		"lit": ["#f0b98c", 0.30], "mid": ["#5d4f78", 0.42], "dark": ["#1c1428", 0.6], "ground": ["#c08c78", 0.36]},
	"night": {"mist": "#5f6a86", "deep": "#39425e", "sun": Vector3(9, 12, 5), "shade": Vector3(0.42, 0.44, 0.60),
		"lit": ["#5b6b92", 0.74], "mid": ["#2b3352", 0.78], "dark": ["#0b0c18", 0.7], "ground": ["#46506f", 0.76]},
	"ash": {"mist": "#a59a9c", "deep": "#6c6471", "sun": Vector3(-10, 8, 5), "shade": Vector3(0.36, 0.34, 0.42),
		"lit": ["#9c8f92", 0.55], "mid": ["#4b434f", 0.6], "dark": ["#141018", 0.6], "ground": ["#857a7a", 0.62]},
}

var place := ""

func _init() -> void: here = "res://godot/battle/lands/ink/"
var lit := {}

func _smooths() -> bool: return true
func _ready() -> void:
	_build_ground()

func _tint(c: Vector3, to) -> Vector3:
	return c if to == null else c.lerp(_c(to[0]), to[1])

func light_up(env: Environment, sun: DirectionalLight3D) -> void:
	style_world(env, sun)
	env.background_color = Color(lit.mist)
	env.ambient_light_energy = 0.0
	sun.look_at_from_position(lit.sun, Vector3.ZERO)
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL; sun.directional_shadow_max_distance = 46.0      # a small place, seen from one side

func shader_mat(file: String, params := {}) -> ShaderMaterial:
	var m := super(file, params)
	if params.has("mist_col"): m.set_shader_parameter("mist_col", _c(lit.mist)); m.set_shader_parameter("mist_deep", _c(lit.deep))
	if file == "ink.gdshader": m.shader = BODY
	if file == "road.gdshader": m.shader = ROAD
	return m

func _mats() -> void:
	if _mat: return
	super()
	var pal: PackedVector3Array = _mat.get_shader_parameter("pal")
	for i in pal.size() / 3:
		pal[i * 3] = _tint(pal[i * 3], lit.get("lit")); pal[i * 3 + 1] = _tint(pal[i * 3 + 1], lit.get("mid")); pal[i * 3 + 2] = _tint(pal[i * 3 + 2], lit.get("dark"))
	for m in [_mat, _leaf, _far]: m.set_shader_parameter("pal", pal)
	for k in GROUND: _road_mat.set_shader_parameter(k, _tint(_c(GROUND[k]), lit.get("ground")))
	_road_mat.set_shader_parameter("shade", lit.shade)

func _cloth() -> void: pass
func _tell() -> void:
	for m in _mats_all:
		m.set_shader_parameter("place", Vector4(0.0, 0.0, 0.0, 90.0)); m.set_shader_parameter("still", 1.0 if calm else 0.0)

func half_wide() -> float: return 5.6

# ---------- the sections ----------
func _deal() -> void:
	if not _d.is_empty(): return
	var P: Dictionary = PLACES[place]; var r := Kit.rng(place.hash() & 0xFFFFFF)
	_d = {"far": [], "near": [], "path": [], "back": [], "gorge": [], "sway": r.call() * 900.0, "camp": "", "theme": "", "second": ""}
	for layer in ["far", "near", "path", "back"]:
		var x := FROM + (-20.0 if layer == "back" else 0.0) + float(P.get("shift", {}).get(layer, 0.0)); var k := 0
		while x < (52.0 if layer == "back" else 34.0):
			var id: String = P[layer][k % P[layer].size()]; k += 1
			var mir := id.begins_with("~"); id = id.trim_prefix("~")
			var ln: float = Deal.shape_of(layer, id).len
			var p := Deal._put(layer, id, x, x + ln, mir, r); x += ln
			if layer == "path": p.y0 = -half_wide(); p.y1 = half_wide(); p.flip = false
			_d[layer].append(p)
	for x in [-18.0, 16.0]: _d.gorge.append(Deal._put("gorge", "crags", x, x + 9.0, r.call() < 0.5, r))
	_prof.clear(); _xs.clear()
	var at := {}
	for side in [-1, 1]:
		var f := PackedFloat32Array()
		for q in Deal._profile(_d["far" if side < 0 else "near"]): f.append_array(q); at[snappedf(q[0], 0.01)] = true
		_prof[side] = f
	var x := FROM
	while x < 38.0: at[snappedf(x, 0.01)] = true; x += lerpf(0.7, 1.5, r.call())
	var xs := at.keys(); xs.sort()
	for q in xs: if q <= 38.0 and (_xs.is_empty() or q - _xs[-1] > 0.22): _xs.append(q)

# ---------- what stands on it ----------
# which place this is: call it before it is in the tree
func become(name_: String) -> void:
	place = name_; lit = LIGHTS[PLACES[place].light]

func build_scenery(_seed_value: int) -> void:
	_mats(); _tell(); _build_road()
	_seed = place.hash() & 0xFFFF
	var r := Kit.rng(_seed * 40503 + 977)
	var K := Draw.Ink.new(r); var F := Draw.Ink.new(r); var B := Draw.Brush.new(r)
	var plants := []; var fires := []; var paving := []
	for layer in ["path", "far", "near", "gorge", "back"]:
		for p in _d[layer]: _section(p, K, F, B, plants, fires, paving)
	K.at = Transform3D.IDENTITY; F.at = K.at; B.at = Transform2D.IDENTITY; K.r = r; F.r = r; B.r = r
	Props.dress(place, self, K, B, plants, paving)
	_path_ink(B, r, paving)
	for side in [-1, 1]: _cliffs(K, func(x): return side * brink(x, side), side, 10 + maxi(side, 0))
	_ranks(F)
	_flame_mesh = Kit.cone(0.28, 0.9, 6)
	_keep(mesh_node(K.mesh(), _mat, true), "Rock")
	_keep(mesh_node(F.mesh(), _far), "Peaks")
	_plant(plants); _grasses(r); _air(r)

func _path_ink(B: Draw.Brush, r: Callable, paving: Array) -> void:
	for i in 12:
		var x0 := lerpf(FROM, 26.0, (i + r.call()) / 12.0); var z := lerpf(-6.0, 6.0, r.call()); var ln := B.rnd(9, 18)
		B.stroke(range(9).map(func(k): return Vector2(x0 + ln * k / 8.0, z + sin(k * 0.5 + i) * 0.35)), B.rnd(0.45, 1.0), Draw.ink(0.13, "#7d6c55"), 0.45, 0.3, 0.5)
	for side in [-1, 1]:      # the path's edge: a broken line pressed hard and let go
		var x := FROM
		while x < 34.0:
			var ln := B.rnd(3.5, 11.0); var p := []; var n := int(ln / 0.55)
			for k in n + 1:
				var xx := x + ln * k / n; p.append(Vector2(xx, side * (rim(xx, side) + 0.10 * sin(xx * 2.3) + 0.12 * (_noise1(6, xx, 1.4) - 0.5))))
			B.stroke(p, B.rnd(0.10, 0.27), Draw.ink(1.0), B.rnd(0.10, 0.28), B.rnd(0.15, 0.5))
			if r.call() < 0.45: B.stroke(p.slice(n / 4, n - 1).map(func(a): return a + Vector2(0, -side * B.rnd(0.28, 0.36))), 0.05, Draw.ink(0.7), 0.2)
			x += ln + B.rnd(0.3, 2.2)
	_slabs(B, r, paving)
	if lit.has("ground"):      # the stones and washes of the path take the light too, the ink stays ink
		var to := Color(lit.ground[0]); var k: float = lit.ground[1]
		for i in B.c.size(): var c := B.c[i]; var l := c.get_luminance(); B.c[i] = Color(c.lerp(to * minf(1.0, l * 1.5), k * 0.9), c.a)
	var m := mesh_node(B.mesh(), _strokes); m.position.y = 0.012
	_keep(m, "InkMarks")
