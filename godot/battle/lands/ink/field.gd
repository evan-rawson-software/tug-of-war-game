# The battlefield "Ink Legend" (NOTES.md): the lane is a mountain path along a ridge; at both sides the rock falls away in black, stepped
# wedges into mist, and peaks with brush-stroke pines rise out of it. Three flat tones, ink outlines (inverted hulls), no textures but
# one sheet of brush marks (ink.png, painted by paint_ink.py).
extends "res://godot/battle/lands/land.gd"

# three tones each: in the sun, turned from it, in shade. The number is what a face carries in COLOR.r
const TONES := [
	["#cfcab8", "#80969a", "#15131b"],   # 0 stone (your side)
	["#d6caae", "#a2977f", "#17131a"],   # 1 ochre stone (the enemy's)
	["#71898a", "#33454b", "#12151c"],   # 2 pine
	["#bd9f72", "#6e5638", "#19141a"],   # 3 wood
	["#ece1c8", "#a9a290", "#2b2830"],   # 4 cream cloth, rope
	["#d3a95d", "#94703a", "#2a2018"],   # 5 ochre cloth, straw
	["#3d6fd6", "#27488c", "#131a33"],   # 6 your cloth
	["#cc4538", "#87291f", "#2a0f10"],   # 7 the enemy's
	["#4b4a55", "#2a2932", "#121118"],   # 8 iron, bark
	["#e6dcc3", "#a7b3ae", "#474e55"],   # 9 the far peaks
	["#c3bfae", "#6f8587", "#15131b"],   # 10 stone below, a little deeper
	["#bb9a5c", "#755a34", "#1f1714"],   # 11 a tree turned ochre
]
const MIST := "#e3dfcf"
const INK := "#17151d"
const BROWN := "#4a3a2b"       # the thin ink on the path itself: softer than the outlines of what stands on it
const GROUND := {"paper": "#dac494", "paper2": "#c7af7f", "verge": "#a8a591", "verge2": "#8e9287"}

var _mat: ShaderMaterial        # everything that stands, with its outline
var _far: ShaderMaterial        # the far peaks: a thinner one
var _leaf: ShaderMaterial       # pines: the outline is a mesh of its own
var _hull: ShaderMaterial
var _hull_far: ShaderMaterial
var _road_mat: ShaderMaterial
var _strokes: ShaderMaterial
var _grass_mat: ShaderMaterial
var _wing_mat: ShaderMaterial
var _mats_all: Array = []
var _made: Array = []          # everything build_scenery made
var _thick := false

static func _c(hex: String) -> Vector3:
	var c := Color(hex).srgb_to_linear(); return Vector3(c.r, c.g, c.b)

# ---------- light ----------
func style_world(env: Environment, sun: DirectionalLight3D) -> void:
	env.background_color = Color(MIST)
	env.ambient_light_color = Color("#fff3df"); env.ambient_light_energy = 0.62
	env.tonemap_mode = Environment.TONE_MAPPER_LINEAR; env.tonemap_exposure = 1.0
	env.fog_enabled = false
	env.ssao_enabled = false
	env.glow_intensity = 0.4; env.glow_bloom = 0.0; env.glow_hdr_threshold = 1.05
	env.adjustment_saturation = 1.06; env.adjustment_contrast = 1.0
	sun.light_color = Color("#fff0d6"); sun.light_energy = 1.35
	sun.shadow_opacity = 0.75; sun.shadow_blur = 0.6
	sun.directional_shadow_max_distance = 125.0
	sun.look_at_from_position(Vector3(-11, 11, 2.2), Vector3.ZERO)

# Outlines need smooth edges, and the pale land a lighter vignette: both are the view's, so they go back when this field leaves.
# The menu's battle and a real one can share a window for a moment: the last ink field to leave it puts its smoothing back.
static var _smooth := {}       # viewport id -> [ink fields in it, the smoothing it had]
var _vp: Viewport
func _vignette(a: float) -> void:
	var vg = view.get_node_or_null("Overlay/Vignette") if is_instance_valid(view) else null
	if vg: vg.modulate = Color(1, 1, 1, a)

func _enter_tree() -> void:
	if view == null: return
	_vp = get_viewport()
	var had: Array = _smooth.get_or_add(_vp.get_instance_id(), [0, _vp.msaa_3d])
	had[0] += 1
	if _vp.msaa_3d == Viewport.MSAA_DISABLED: _vp.msaa_3d = Viewport.MSAA_2X
	_vignette(0.22)

func _exit_tree() -> void:
	if not is_instance_valid(_vp): return
	var had: Array = _smooth[_vp.get_instance_id()]
	had[0] -= 1
	if had[0] == 0: _vp.msaa_3d = had[1]; _smooth.erase(_vp.get_instance_id())
	_vp = null
	_vignette(1.0)

func chasm_look() -> Dictionary: return {"rock": Color("#a2977f"), "dark": Color("#17151d"), "ink": Color(INK), "line": 0.09, "ember": Color(MIST), "glow": 0.10}

func style_fog(env: Environment, thick: bool) -> void:
	_thick = thick
	env.fog_enabled = thick
	if thick:
		env.fog_light_color = Color("#d2d4cb"); env.fog_depth_begin = 56.0; env.fog_depth_end = 118.0; env.fog_depth_curve = 0.85
	_tell()

# the Scorched Ground twist, in ink
func set_scorch(half: float) -> void:
	super(half)
	if _scorch == null: return
	var m := shader_mat("scorch.gdshader", {"tex": png("ink.png"), "size": (_scorch.mesh as PlaneMesh).size}); m.render_priority = -7
	_scorch.material_override = m; _scorch.position.y = 0.014

# the base's floor: stone the grey-blue of the cliffs, the wild ground a dull ink wash
func court(m: ShaderMaterial) -> void:
	m.set_shader_parameter("tone", Vector3(1.06, 1.01, 0.93)); m.set_shader_parameter("wild_tone", Vector3(0.92, 0.80, 0.84))

# the minimap's picture from above: the shaders lay the gorge under a dark mist there (ink_inc.gdshaderinc), so the pale path stands out
func map_light(env: Environment) -> void:
	env.background_color = Color("#6d8886")
	env.tonemap_mode = Environment.TONE_MAPPER_LINEAR; env.tonemap_exposure = 1.0
func map_parts() -> Array:
	return super().filter(func(n): return not (n.name.begins_with("Leaves") or n.name.begins_with("Birds")))

func set_calm(on: bool) -> void:
	super(on)
	_tell()
	for n in _made: if is_instance_valid(n) and n.name.begins_with("Leaves"): n.visible = not on

# what every shader here has to know: where the lane's middle is in the world, how much longer and wider than solo's it is, how far off
# an outline still swells, the Thick Fog's mist, and calm effects
func _tell() -> void:
	var far: float = view.camera.far_out if view and view.camera else 1.0
	for m in _mats_all:
		m.set_shader_parameter("place", Vector4(mid(), _more(), _wider(), 90.0 * lerpf(1.0, maxf(1.0, far), 0.6)))
		m.set_shader_parameter("mist_lift", 3.0 if _thick else 0.0)
		m.set_shader_parameter("still", 1.0 if calm else 0.0)

func _more() -> float: return half_len() - L.TOWER_X[1]
func _wider() -> float: return half_wide() - L.LANE_HALF * L.SZ
# a place along solo's lane, on this one: stretched between the towers, moved out beyond them
func _at(x: float) -> float: return x * half_len() / L.TOWER_X[1] if absf(x) < L.TOWER_X[1] else x + signf(x) * _more()

func _mats() -> void:
	if _mat: return
	var pal := PackedVector3Array(); pal.resize(36)
	for i in TONES.size():
		for j in 3: pal[i * 3 + j] = _c(TONES[i][j])
	var base := {"tex": png("ink.png"), "mist_col": _c(MIST), "mist_deep": _c("#b4beb6")}
	_hull = shader_mat("hull.gdshader", base)
	_hull_far = shader_mat("hull.gdshader", base); _hull_far.set_shader_parameter("thick", 0.0013)
	_mat = shader_mat("ink.gdshader", base); _mat.set_shader_parameter("pal", pal)
	_leaf = _mat.duplicate(); _far = _mat.duplicate()
	_mat.next_pass = _hull; _far.next_pass = _hull_far
	_road_mat = shader_mat("road.gdshader", base)
	for k in GROUND: _road_mat.set_shader_parameter(k, _c(GROUND[k]))
	_strokes = shader_mat("stroke.gdshader", base); _strokes.render_priority = -10
	_grass_mat = shader_mat("grass.gdshader", base)
	_wing_mat = shader_mat("leaf.gdshader")
	_mats_all = [_mat, _leaf, _far, _hull, _hull_far, _road_mat, _strokes, _grass_mat, _wing_mat]
	_tell()

func _cloth() -> void:     # both sides' cloth, whatever the team colours are now
	var pal: PackedVector3Array = _mat.get_shader_parameter("pal")
	for i in 2:
		var c := Color(teams[i]); var h := c.h
		for j in 3:
			var q := Color.from_hsv(h, minf(1.0, c.s * [1.0, 1.05, 0.9][j]), c.v * [0.98, 0.62, 0.2][j]).srgb_to_linear()
			pal[(6 + i) * 3 + j] = Vector3(q.r, q.g, q.b)
	for m in [_mat, _leaf]: m.set_shader_parameter("pal", pal)

# ---------- the ridge's outline ----------
var _xs := PackedFloat32Array()      # the ridge's stations along x
var _xs_for := -1.0
static var _vn: Array = []
static func _noise1(k: int, x: float, f: float) -> float:
	while _vn.size() <= k:
		var n := FastNoiseLite.new(); n.noise_type = FastNoiseLite.TYPE_SIMPLEX; n.fractal_type = FastNoiseLite.FRACTAL_NONE; n.seed = 131 + _vn.size() * 17; n.frequency = 1.0
		_vn.append(n)
	return _vn[k].get_noise_1d(x * f) * 0.5 + 0.5

# battle_field.gd's edge measures from solo's end at your tower; here the lane ends at half_len() on both sides
func edge(x: float, side: int) -> float:
	if absf(x) <= L.TOWER_X[1]: return super(x, side)
	var k := 0 if side < 0 else 1
	var fast: float = _wander[2 + k].get_noise_1d(x) * 0.5 + 0.5
	var out: float = 3.0 * smoothstep(0.18, 0.85, _wander[k].get_noise_1d(x) * 0.5 + 0.5) + 1.1 * (fast - 0.35)
	return (half_wide() + 0.75 + maxf(0.0, out)) * (1.0 - smoothstep(0.8, 6.0, absf(x) - half_len()) * (0.30 + 0.35 * fast))

# how far the path reaches from the middle, on both sides of the towers too: round the base, the camp, and on along the ridge
func path_edge(x: float, side: int) -> float:
	var hl := half_len(); var ax := absf(x)
	var e := edge(clampf(x, -hl, hl), side)
	if ax <= hl: return e
	var want := 7.6
	var turn := 5.0 + 0.85 * _wider()          # a wide lane narrows over a longer stretch
	var stop := 45.0 + _more()
	if x < 0 and base_box.has_area(): want = base_box.size.y / 2.0 + 2.6; stop = -base_box.position.x + 5.0
	elif x > 0: want = 7.4; stop = hl + 10.0 + turn
	e = lerpf(e, want + 1.2 * _noise1(4, x, 0.2), smoothstep(hl, hl + turn, ax))
	return lerpf(e, 4.2 + 1.5 * _noise1(5, x, 0.15), smoothstep(stop, stop + 9.0, ax))

func cliff_edge(x: float, side: int) -> float:
	var k := 0 if side < 0 else 1
	var v := _noise1(k, x, 0.11)
	var verge := 0.55 + (3.4 if side < 0 else 1.7) * smoothstep(0.45, 0.95, v)
	verge += 0.45 * (_noise1(2 + k, x, 0.9) - 0.5)
	return path_edge(x, side) + maxf(verge, 0.3)

func _stations() -> void:
	if _xs_for == half_len(): return
	_xs_for = half_len(); _xs.clear()
	var r := Kit.rng(83); var end := 86.0 + _more(); var x := -end
	while x < end: _xs.append(x); x += lerpf(0.9, 2.7, r.call())

# ---------- the path ----------
func _build_ground() -> void:
	if bare: super(); return
	super.edge(0.0, 1)        # its noise
	_mats()
	road = mesh_node(null, _road_mat); road.name = "Road"
	_build_road()
	var pm := PlaneMesh.new(); pm.size = Vector2(520, 420)
	var fm := shader_mat("floor.gdshader", {"tex": png("ink.png"), "mist_col": _c(MIST), "mist_deep": _c("#b4beb6")}); _mats_all.append(fm)
	var fl := mesh_node(pm, fm); fl.name = "Mist"; fl.position.y = -15.0

func _lane_changed() -> void: _tell(); _build_road()

func _build_road() -> void:
	if bare: super(); return
	if road == null: return
	_stations()
	var v := PackedVector3Array(); var n := PackedVector3Array(); var uv := PackedVector2Array(); var ind := PackedInt32Array()
	for x in _xs:
		var a := cliff_edge(x, -1); var b := cliff_edge(x, 1); var pa := path_edge(x, -1); var pb := path_edge(x, 1)
		for q in [[-a, pa - a], [-pa, 0.0], [-pa * 0.5, pa * 0.5], [0.0, minf(pa, pb)], [pb * 0.5, pb * 0.5], [pb, 0.0], [b, pb - b]]:
			v.append(Vector3(x, 0, q[0])); n.append(Vector3.UP); uv.append(Vector2(0, q[1]))
	for i in _xs.size() - 1:
		for j in 6:
			var a := i * 7 + j; var b := a + 7
			ind.append_array([a, b, a + 1, b, b + 1, a + 1])
	road.mesh = _floor_mesh(v, n, uv, ind)

func set_base_box(r: Rect2) -> void:
	base_box = r; _seed = -1
	_build_road()

# ---------- the modelling kit: flat faces that know their edges ----------
class Ink:
	var v := PackedVector3Array(); var n := PackedVector3Array(); var c := PackedColorArray(); var uv := PackedVector2Array(); var uv2 := PackedVector2Array()
	var d := PackedFloat32Array()
	var r: Callable
	var at := Transform3D.IDENTITY
	func _init(rr: Callable) -> void: r = rr
	func rnd(a: float, b: float) -> float: return lerpf(a, b, r.call())
	func _p(p: Vector3, nn: Vector3, col: Color, u: Vector2, u2: Vector2, dir: Vector3, w: float) -> void:
		v.append(at * p); n.append((at.basis * nn).normalized()); c.append(col); uv.append(u); uv2.append(u2)
		var q := at.basis * dir; d.append_array([q.x, q.y, q.z, w])
	# corners go round the face; out: roughly where it looks. ds: which way the outline swells at each corner
	func quad(p: Array, out: Vector3, pal: int, ds: Array, line := 0.5, hull := 1.0) -> void:
		var nn: Vector3 = (p[2] - p[0]).cross(p[3] - p[1])
		if nn.length_squared() < 1e-9: return
		nn = nn.normalized()
		var o := [0, 1, 2, 0, 2, 3]
		if nn.dot(out) < 0: nn = -nn
		else: o = [0, 2, 1, 0, 3, 2]
		var w: float = (p[0].distance_to(p[1]) + p[2].distance_to(p[3])) / 2.0; var h: float = (p[1].distance_to(p[2]) + p[3].distance_to(p[0])) / 2.0
		var us := [Vector2(0, 0), Vector2(w, 0), Vector2(w, h), Vector2(0, h)]
		var col := Color(pal / 31.0, r.call(), line, 1)
		for i in o: _p(p[i], nn, col, us[i], Vector2(w, h), ds[i], hull)
	# a flat cap: rim points round a middle
	func cap(rim: Array, mid: Vector3, out: Vector3, pal: int, ds: Array, line := 0.5, hull := 1.0) -> void:
		var m := rim.size(); var g: float = r.call(); var col := Color(pal / 31.0, g, line, 1)
		var nn := Vector3.ZERO
		for i in m: nn += (rim[i] - mid).cross(rim[(i + 1) % m] - mid)
		nn = nn.normalized(); var flip := nn.dot(out) < 0
		if flip: nn = -nn
		for i in m:
			var a: Vector3 = rim[i]; var b: Vector3 = rim[(i + 1) % m]
			var e := b - a; var hgt: float = (mid - a).cross(e.normalized()).length()
			var tri := [[a, Vector2(0, 0), ds[i]], [b, Vector2(0, 0), ds[(i + 1) % m]], [mid, Vector2(hgt, 0), out]]
			for k in ([0, 1, 2] if flip else [0, 2, 1]): _p(tri[k][0], nn, col, tri[k][1] + Vector2(0, 500), Vector2(1000, 1000), tri[k][2], hull)
	# rings of points stacked up: rings[k][i]; caps on top (k = 0) if asked. pals: one per band
	func loft(rings: Array, mid_axis: Array, pal: int, line := 0.5, hull := 1.0, top := true, top_pal := -1, bottom := false) -> void:
		var m: int = rings[0].size()
		var ds := []
		for k in rings.size():
			var row := []
			for i in m:
				var o: Vector3 = rings[k][i] - mid_axis[k]
				if k == 0 and top: o = o.normalized() + Vector3.UP * 0.6
				row.append(o.normalized())
			ds.append(row)
		if top: cap(rings[0], mid_axis[0], Vector3.UP, pal if top_pal < 0 else top_pal, ds[0], line, hull)
		if bottom: cap(rings[-1], mid_axis[-1], mid_axis[-1] - mid_axis[-2], pal, ds[-1], line, hull)
		for k in rings.size() - 1:
			for i in m:
				var j := (i + 1) % m
				var ce: Vector3 = (rings[k][i] + rings[k][j] + rings[k + 1][i] + rings[k + 1][j]) / 4.0
				quad([rings[k][i], rings[k][j], rings[k + 1][j], rings[k + 1][i]], ce - (mid_axis[k] + mid_axis[k + 1]) / 2.0, pal, [ds[k][i], ds[k][j], ds[k + 1][j], ds[k + 1][i]], line, hull)
	# a wedge of rock standing on nothing: its top at c, going down depth. levels: [share of depth, share of radius]
	func shard(c0: Vector3, rad: float, depth: float, levels: Array, o := {}) -> void:
		var m: int = o.get("n", 6); var lean: Vector3 = o.get("lean", Vector3.ZERO); var sq: Vector2 = o.get("sq", Vector2.ONE); var rot: float = o.get("rot", r.call() * TAU)
		var tilt: Vector2 = o.get("tilt", Vector2.ZERO); var jag: float = o.get("jag", 0.17)
		var an := []; var rr := []
		for i in m: an.append((i + rnd(-0.28, 0.28)) / m * TAU); rr.append(rnd(0.78, 1.15))
		var rings := []; var mids := []
		for k in levels.size():
			var y: float = -levels[k][0] * depth; var ring := []
			var mc: Vector3 = c0 + Vector3(0, y, 0) + lean * levels[k][0] * depth
			for i in m:
				var q: float = rad * levels[k][1] * rr[i] * rnd(1.0 - jag, 1.0 + jag)
				var p := Vector2(cos(an[i]) * q * sq.x, sin(an[i]) * q * sq.y).rotated(rot)
				var yy := 0.0
				if k <= 1: yy = p.x * tilt.x + p.y * tilt.y
				elif k < levels.size() - 1: yy = rnd(-0.10, 0.10) * depth * levels[k][0] * 2.0
				ring.append(mc + Vector3(p.x, yy, p.y))
			rings.append(ring); mids.append(mc)
		loft(rings, mids, o.get("pal", 0), o.get("line", 0.5), o.get("hull", 1.0), true, o.get("top", -1))
	func beam(a: Vector3, b: Vector3, w0: float, w1: float, pal: int, sides := 4, line := 0.3, hull := 0.6) -> void:
		tube([a, b], [w0, w1], pal, sides, line, hull)
	func tube(pts: Array, ws: Array, pal: int, sides := 5, line := 0.0, hull := 0.6) -> void:
		var rings := []
		for k in pts.size():
			var t: Vector3 = (pts[mini(k + 1, pts.size() - 1)] - pts[maxi(k - 1, 0)]).normalized()
			var sx := t.cross(Vector3(0.13, 0.2, 1)).normalized(); var sy := t.cross(sx)
			var ring := []
			for i in sides:
				var a := (i + 0.5) / sides * TAU
				ring.append(pts[k] + (sx * cos(a) + sy * sin(a)) * ws[k])
			rings.append(ring)
		# top cap looks along the tube's start
		var m := sides; var ds := []
		for k in rings.size(): ds.append(range(m).map(func(i): return (rings[k][i] - pts[k]).normalized() if ws[k] > 0.001 else (pts[k] - pts[maxi(k - 1, 0)]).normalized()))
		cap(rings[0], pts[0], pts[0] - pts[1], pal, ds[0], line, hull)
		if ws[-1] > 0.02: cap(rings[-1], pts[-1], pts[-1] - pts[-2], pal, ds[-1], line, hull)
		for k in rings.size() - 1:
			for i in m:
				var j := (i + 1) % m
				quad([rings[k][i], rings[k][j], rings[k + 1][j], rings[k + 1][i]], (rings[k][i] + rings[k][j]) / 2.0 - pts[k] + (rings[k + 1][i] + rings[k + 1][j]) / 2.0 - pts[k + 1], pal, [ds[k][i], ds[k][j], ds[k + 1][j], ds[k + 1][i]], line, hull)
	func mesh() -> ArrayMesh:
		var arr := []; arr.resize(Mesh.ARRAY_MAX)
		arr[Mesh.ARRAY_VERTEX] = v; arr[Mesh.ARRAY_NORMAL] = n; arr[Mesh.ARRAY_COLOR] = c; arr[Mesh.ARRAY_TEX_UV] = uv; arr[Mesh.ARRAY_TEX_UV2] = uv2; arr[Mesh.ARRAY_CUSTOM0] = d
		var m := ArrayMesh.new()
		m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr, [], {}, Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)
		return m

# strokes of the brush lying on the path, all in one mesh
class Brush:
	var v := PackedVector3Array(); var c := PackedColorArray(); var uv := PackedVector2Array(); var uv2 := PackedVector2Array(); var ind := PackedInt32Array()
	var r: Callable
	func _init(rr: Callable) -> void: r = rr
	func rnd(a: float, b: float) -> float: return lerpf(a, b, r.call())
	# w: half the widest part; press: where along it the brush leans hardest (0..1); closed rings keep their width
	func stroke(p: Array, w: float, col: Color, dry := 0.0, press := 0.35, thin := 0.12) -> void:
		var n := p.size()
		if n < 2: return
		var s: float = r.call(); var ln := 0.0; var L := 0.0
		for i in n - 1: L += p[i].distance_to(p[i + 1])
		for i in n:
			var t: Vector2 = (p[mini(i + 1, n - 1)] - p[maxi(i - 1, 0)]).normalized(); var o := Vector2(-t.y, t.x)
			if i: ln += p[i].distance_to(p[i - 1])
			var k := ln / maxf(L, 0.001)
			var q := k / press if k < press else (1.0 - k) / (1.0 - press)
			var ww: float = w * (thin + (1.0 - thin) * pow(clampf(q, 0, 1), 0.55)) * (0.85 + 0.3 * r.call())
			var b := v.size()
			for sd in [-1, 1]:
				var z: Vector2 = p[i] + o * ww * sd
				v.append(Vector3(z.x, 0, z.y)); c.append(col); uv.append(Vector2(sd, ln)); uv2.append(Vector2(dry, s))
			if i: ind.append_array([b - 2, b, b - 1, b, b + 1, b - 1])
	func fill(p: Array, col: Color, dry := 0.0) -> void:
		var m := Vector2.ZERO; var s: float = r.call()
		for q in p: m += q
		m /= p.size(); var b := v.size()
		v.append(Vector3(m.x, 0, m.y)); c.append(col); uv.append(Vector2.ZERO); uv2.append(Vector2(dry, s))
		for q in p: v.append(Vector3(q.x, 0, q.y)); c.append(col); uv.append(Vector2(0.6, m.distance_to(q))); uv2.append(Vector2(dry, s))
		for i in p.size(): ind.append_array([b, b + 1 + i, b + 1 + (i + 1) % p.size()])
	func mesh() -> ArrayMesh:
		var arr := []; arr.resize(Mesh.ARRAY_MAX)
		arr[Mesh.ARRAY_VERTEX] = v; arr[Mesh.ARRAY_COLOR] = c; arr[Mesh.ARRAY_TEX_UV] = uv; arr[Mesh.ARRAY_TEX_UV2] = uv2; arr[Mesh.ARRAY_INDEX] = ind
		var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
		return m

static func ink(a: float, hex := INK) -> Color:
	var c := Color(hex); c.a = a; return c

func _keep(n: Node, name_: String) -> Node:
	n.name = name_; _made.append(n); return n

# ---------- laying out a battle's scenery ----------
func build_scenery(seed_value: int) -> void:
	if seed_value == _seed: return
	_seed = seed_value
	for n in _made: if is_instance_valid(n): n.queue_free()
	_made.clear(); flames.clear(); smokers.clear()
	_mats(); _tell(); _cloth()
	var r := Kit.rng((seed_value * 2654435761) & 0xFFFFFFFF if seed_value else 7)
	var K := Ink.new(r)          # casts shadows
	var F := Ink.new(r)          # the far peaks: no shadows, thin lines
	var pines := []              # [position, size, lean yaw, kind]
	_marks_on_path(r)
	_cliffs(K, r)
	_near_side(K, r, pines)
	_far_side(K, F, r, pines)
	_banners(K)
	_camp(K, r)
	_keep(mesh_node(K.mesh(), _mat, true), "Rock")
	_keep(mesh_node(F.mesh(), _far), "Peaks")
	_plant(pines)
	_grasses(r)
	_air(r)

# ---------- ink on the path ----------
func _marks_on_path(r: Callable) -> void:
	var B := Brush.new(r); var hl := half_len(); var hw := half_wide()
	# long dry washes that run with the path
	var longer := hl / L.TOWER_X[1]; var wider := hw / (L.LANE_HALF * L.SZ); var washes := roundi(15 * longer * wider)
	for i in washes:
		var x0 := lerpf(-hl - 4, hl - 8, (i + r.call()) / washes); var z := lerpf(-hw - 1.0, hw + 1.0, r.call()); var ln := B.rnd(9, 18); var p := []
		if absf(z) < hw * 0.35: z += signf(z) * hw * 0.4
		for k in 9: p.append(Vector2(x0 + ln * k / 8.0, z + sin(k * 0.5 + i) * 0.35))
		B.stroke(p, B.rnd(0.45, 1.0), ink(0.13, "#7d6c55"), 0.45, 0.3, 0.5)
	# the edge: a broken line pressed hard and let go, on both sides
	for side in [-1, 1]:
		var x := -78.0 - _more()
		while x < 78.0 + _more():
			var ln := B.rnd(3.5, 11.0); var p := []; var n := int(ln / 0.55)
			for k in n + 1:
				var xx := x + ln * k / n
				p.append(Vector2(xx, side * (path_edge(xx, side) + 0.10 * sin(xx * 2.3) + 0.12 * (_noise1(6, xx, 1.4) - 0.5))))
			B.stroke(p, B.rnd(0.10, 0.27), ink(1.0), B.rnd(0.10, 0.28), B.rnd(0.15, 0.5))
			if r.call() < 0.45:       # a second, thinner pass beside it
				var q := p.slice(n / 4, n - 1).map(func(a): return a + Vector2(0, -side * B.rnd(0.28, 0.36)))
				B.stroke(q, 0.05, ink(0.7), 0.2)
			x += ln + B.rnd(0.3, 2.2)
	var laid := _slabs(B, r)
	# cracks, only away from the middle
	var cracks := roundi(9 * longer)
	for i in cracks:
		var x := lerpf(-hl + 3, hl - 3, (i + r.call()) / cracks); var sd := -1 if r.call() < 0.5 else 1
		var a := Vector2(x, sd * hw * B.rnd(0.72, 1.08)); var dir := Vector2(B.rnd(-1, 1), -sd * B.rnd(0.1, 0.5)).normalized(); var p := [a]
		for k in 5 + int(r.call() * 4):
			dir = dir.rotated(B.rnd(-0.75, 0.75)); a += dir * B.rnd(0.25, 0.6); p.append(a)
		if laid.any(func(m): return p.any(func(q): return m.distance_to(q) < 1.25)): continue
		p = _bend(p)
		B.stroke(p, 0.04, ink(0.75, BROWN), 0.0, 0.12)
		var o: Vector2 = p[p.size() / 2]; var u: Vector2 = (o - p[p.size() / 2 - 1]).normalized()
		B.stroke(_bend([o, o + u.rotated(0.9) * 0.4, o + u.rotated(0.5) * 0.95]), 0.025, ink(0.7, BROWN), 0.0, 0.05)
	# the ground round your base is raked: lines that follow its walls, let go at the corners and the gate
	if base_box.has_area():
		var c := base_box.get_center(); var h := base_box.size / 2.0
		for ring in [[1.15, 0.085, 1.0], [1.55, 0.04, 0.8], [1.9, 0.035, 0.7], [2.25, 0.03, 0.6]]:
			var g: float = ring[0]; var loop := []
			for k in 73:
				var a := 0.42 + k / 72.0 * (TAU - 0.84); var u := Vector2(cos(a), sin(a))      # open toward the tower
				var q := Vector2(signf(u.x) * pow(absf(u.x), 0.36) * (h.x + g + 0.35), signf(u.y) * pow(absf(u.y), 0.36) * (h.y + g))
				loop.append(c + q)
			var at := 0
			while at < 70:
				var n := 9 + int(r.call() * 17)
				B.stroke(loop.slice(at, mini(at + n, 73)), ring[1] * B.rnd(0.8, 1.5), ink(ring[2]), 0.12 if ring[1] > 0.05 else 0.0, B.rnd(0.2, 0.6))
				at += n + int(r.call() * 3)
	# each tower stands in a ring drawn with one sweep of a wide brush
	for x in [-half_len(), half_len()]:
		var a0 := B.rnd(0, TAU)
		for ring in [[4.0, 0.26, 1.0, 0.22, 5.9], [4.72, 0.05, 0.8, 0.0, 4.6], [3.3, 0.035, 0.6, 0.0, 5.7]]:
			var p := []; var n := 60; a0 += 1.1
			for k in n + 1:
				var a: float = a0 + ring[4] * k / n
				p.append(Vector2(x, 0) + Vector2(cos(a), sin(a)) * ring[0] * (1.0 + 0.018 * sin(a * 3.0) - 0.03 * k / n))
			B.stroke(p, ring[1], ink(ring[2]), ring[3], 0.18, 0.25)
		for k in 22:     # joints between the ring's stones
			var a := k / 22.0 * TAU + B.rnd(-0.05, 0.05); var u := Vector2(cos(a), sin(a)); var c0 := Vector2(x, 0)
			B.stroke([c0 + u * 2.5, c0 + u * 3.3], 0.03, ink(0.45), 0.0, 0.5)
	var m := mesh_node(B.mesh(), _strokes)
	m.position.y = 0.012
	_keep(m, "InkMarks")

# paving that shows here and there: a jittered lattice, drawn only in patches at the sides and near the towers
func _bend(p: Array) -> Array:
	for t in 2:
		var q := [p[0]]
		for i in p.size() - 1: q.append(p[i].lerp(p[i + 1], 0.25)); q.append(p[i].lerp(p[i + 1], 0.75))
		q.append(p[-1]); p = q
	return p

func _slabs(B: Brush, r: Callable) -> Array:
	var laid := []
	var hl := half_len(); var hw := half_wide(); var sx := 2.05; var sz := 1.45
	var seed_x: float = r.call() * 50.0
	# laid in rows like bricks: a row's stones share their sides, two rows share a wavy joint
	var corner := func(i: int, j: int, up: int) -> Vector2:
		var x := (i + 0.5 * (j & 1) + (_noise1(7, i * 3.7 + j * 11.3 + seed_x, 1.0) - 0.5) * 0.8 + (_noise1(8, i * 5.1 + j * 7.9 + up * 3.3, 1.0) - 0.5) * 0.3) * sx
		return Vector2(x, (j + up + (_noise1(9, x * 0.4 + (j + up) * 5.3, 1.0) - 0.5) * 0.7) * sz)
	var nx := int((hl + 14) / sx); var nz := int((12.0 + _wider()) / sz) + 1
	for i in range(-nx, nx):
		for j in range(-nz, nz):
			var q := [corner.call(i, j, 0), corner.call(i + 1, j, 0), corner.call(i + 1, j, 1), corner.call(i, j, 1)]
			var m: Vector2 = (q[0] + q[1] + q[2] + q[3]) / 4.0
			var sd := -1 if m.y < 0 else 1
			var inside := path_edge(m.x, sd) - absf(m.y)
			if inside < 0.95: continue
			var at_tower := maxf(0.0, 1.0 - absf(absf(m.x) - hl) / 9.0)
			if Vector2(absf(m.x) - hl, m.y).length() < 5.3: continue
			if base_box.has_area() and base_box.grow(3.2).has_point(m): continue
			var patch := _noise1(9, m.x * 0.13 + absf(m.y) * 0.02 * _wider() + seed_x + sd * 40.0, 1.0) * 0.75 + _noise1(3, m.x * 0.5 + m.y * 0.6, 1.0) * 0.25
			var side := clampf(absf(m.y) / hw, 0.0, 1.0)
			if m.x < -hl - 2.0: patch += 0.12
			if patch + 0.25 * at_tower + 0.30 * side * side < 0.87: continue
			laid.append(m)
			# shrink it, cut its corners
			var p := []
			for k in 4:
				var a: Vector2 = q[k].lerp(m, 0.09); var b: Vector2 = q[(k + 1) % 4].lerp(m, 0.09)
				p.append(a.lerp(b, B.rnd(0.10, 0.2))); p.append(a.lerp(b, 0.5) + (a.lerp(b, 0.5) - m) * B.rnd(-0.05, 0.05)); p.append(a.lerp(b, B.rnd(0.80, 0.9)))
			B.fill(p, ink(0.55, "#e0cfa6" if r.call() < 0.6 else "#bfae87"))
			var k0 := int(r.call() * 12); var loop := []
			for k in 13: loop.append(p[(k + k0) % 12])
			B.stroke(loop, 0.026, ink(0.6, BROWN), 0.0, 0.5, 0.5)
			# the side away from the sun, pressed harder (its lower right)
			var low := []
			for k in 12:
				var u: Vector2 = p[k] - m
				if u.x * 0.8 + u.y * 0.55 > 0.25: low.append([atan2(u.y, u.x), p[k]])
			low.sort_custom(func(a, b): return a[0] < b[0])
			if low.size() > 2: B.stroke(low.map(func(a): return a[1]), B.rnd(0.04, 0.075), ink(0.8, BROWN), 0.0, 0.5)
			if r.call() < 0.28:
				var h: Vector2 = m + Vector2(B.rnd(-0.1, 0.35), B.rnd(-0.1, 0.1))
				for k in 3: B.stroke([h + Vector2(k * 0.13, 0.0), h + Vector2(k * 0.13 - 0.12, B.rnd(0.22, 0.36))], 0.02, ink(0.5, BROWN), 0.0, 0.3)
	return laid

# ---------- the ridge's walls ----------
func _cliffs(K: Ink, r: Callable) -> void:
	for side in [-1, 1]:
		var rows := []
		for i in _xs.size():
			var x := _xs[i]; var z := cliff_edge(x, side)
			var bay := _noise1(10 + maxi(side, 0), x, 0.35)
			var o1 := K.rnd(0.16, 0.4); var y2 := -K.rnd(1.7, 3.6); var led := (0.35 + 2.0 * bay * bay) * K.rnd(0.7, 1.2); var y4 := y2 - K.rnd(2.4, 4.4)
			rows.append([Vector3(x, 0, side * z), Vector3(x + K.rnd(-0.1, 0.1), -K.rnd(0.22, 0.42), side * (z + o1)),
				Vector3(x + K.rnd(-0.3, 0.3), y2, side * (z + o1 + K.rnd(0.1, 0.45))), Vector3(x + K.rnd(-0.3, 0.3), y2 - 0.25, side * (z + o1 + 0.4 + led)),
				Vector3(x + K.rnd(-0.4, 0.4), y4, side * (z + o1 + 0.8 + led)), Vector3(x + K.rnd(-0.4, 0.4), y4 - 0.3, side * (z + o1 + 1.3 + led * 1.7)),
				Vector3(x, -16.0, side * (z + o1 + 3.0 + led * 1.7))])
		var up := Vector3(0, 0.8, side * 0.6); var outw := Vector3(0, 0, side)
		var ds := [up, outw, outw, up, outw, up, outw]
		for i in rows.size() - 1:
			for k in 6:
				var ps := [rows[i][k], rows[i + 1][k], rows[i + 1][k + 1], rows[i][k + 1]]
				K.quad(ps, Vector3(0, 0.6, side), 0 if k < 3 else 10, [ds[k], ds[k], ds[k + 1], ds[k + 1]], 1.0 if k == 0 else 0.45, 1.5 if k == 0 else 1.0)

const SPIRE := [[0.0, 0.50], [0.04, 0.72], [0.34, 1.0], [0.40, 1.34], [1.0, 1.9]]
const BLOCK := [[0.0, 0.90], [0.035, 1.0], [0.46, 1.12], [0.52, 1.36], [1.0, 1.6]]
const PEAK := [[0.0, 0.06], [0.12, 0.30], [0.34, 0.62], [0.40, 0.90], [1.0, 1.7]]
const BLADE := [[0.0, 0.05], [0.10, 0.42], [0.30, 0.86], [0.36, 1.12], [1.0, 1.6]]

# ---------- the near side: ledges, spires and pine crowns below the path, never above it ----------
func _near_side(K: Ink, r: Callable, pines: Array) -> void:
	var hl := half_len()
	# blocks leaning on the wall, in groups with gaps of bare cliff between them
	var x := -52.0 - _more()
	while x < 56.0 + _more():
		var group := 2 + int(r.call() * 3)
		for g in group:
			var rad := K.rnd(1.3, 2.7); var z := _near_max(x, rad) + rad * 0.55 + K.rnd(0.2, 1.6); var y := -K.rnd(1.4, 4.4) - g * 0.5
			K.shard(Vector3(x, y, z), rad, 16.0 + y, BLOCK, {"n": 5 + int(r.call() * 3), "tilt": Vector2(K.rnd(-0.25, 0.12), K.rnd(-0.1, 0.22)), "sq": Vector2(1.2, 0.85), "rot": K.rnd(-0.4, 0.4)})
			if r.call() < 0.5: pines.append([Vector3(x + K.rnd(-0.4, 0.4), y - 0.15, z), minf(K.rnd(0.75, 1.15), (z - _near_max(x, 3.0) + 1.0 - y) / 4.6), K.rnd(-0.6, 0.6), int(r.call() * 3)])
			x += rad * K.rnd(1.0, 1.7)
		x += K.rnd(2.0, 7.0)
	# spires standing free in the gorge: two big groups at the corners' inner sides and one low, off the middle
	var groups := [[-19.0, 9.5, 1.15], [6.0 + K.rnd(-4, 4), 12.0, 0.85], [27.0, 8.0, 1.2], [-42.0, 11.0, 1.2], [47.0, 12.0, 1.3]]
	if _more() > 3.0: groups.append_array([[-7.0, 10.0, 1.0], [17.0, 10.5, 1.1]])
	for g in groups:
		var cx: float = _at(g[0]) + K.rnd(-2.5, 2.5); var cz: float = _near_max(cx, 6.0) + g[1]; var s: float = g[2]
		for k in 4:
			var a := K.rnd(-0.6, 0.6) + k * 1.7; var dd: float = 0.0 if k == 0 else K.rnd(2.4, 4.0) * s
			var p := Vector3(cx + cos(a) * dd * 1.5, -K.rnd(1.6, 2.8) - k * K.rnd(0.9, 1.6), cz + sin(a) * dd)
			var rad := (2.1 - k * 0.28) * s * K.rnd(0.85, 1.15)
			K.shard(p, rad, 16.0 + p.y, SPIRE, {"n": 6 + int(r.call() * 2), "tilt": Vector2(K.rnd(-0.35, 0.05), K.rnd(-0.1, 0.25)), "lean": Vector3(K.rnd(-0.08, 0.08), 0, 0.05)})
			if k < 2 or r.call() < 0.6: pines.append([p + Vector3(K.rnd(-0.3, 0.3), -0.2, 0), K.rnd(0.95, 1.4) * s, K.rnd(-0.7, 0.7), int(r.call() * 3)])

func _near_max(x: float, rad: float) -> float: return maxf(cliff_edge(x, 1), maxf(cliff_edge(x - rad, 1), cliff_edge(x + rad, 1)))
func _far_max(x: float, rad: float) -> float: return maxf(cliff_edge(x, -1), maxf(cliff_edge(x - rad, -1), cliff_edge(x + rad, -1)))

# ---------- the far side: rocks on the brink, two great masses, a lone spire with the old gate, and paler and paler peaks ----------
func _far_side(K: Ink, F: Ink, r: Callable, pines: Array) -> void:
	var hl := half_len()
	# tall wedges on the brink, in three or four clumps; the gaps between them show the mist
	var gate_x := K.rnd(3.0, 8.0)
	var clumps := [-hl + K.rnd(4, 7), -hl * 0.45 + K.rnd(-2, 2), hl * 0.62 + K.rnd(-2, 2), hl + K.rnd(3, 6), -hl - 14.0, hl + 20.0]
	if _more() > 3.0: clumps.append_array([-hl * 0.7, hl * 0.4])
	for cx in clumps:
		var big := K.rnd(0.85, 1.25)
		for k in 5:
			var x: float = cx + (k - 2) * K.rnd(1.1, 1.7) * big; var rad := K.rnd(0.7, 1.25) * big * (1.4 - 0.26 * absf(k - 2))
			var h := (K.rnd(1.6, 3.2) + (2.0 if k == 2 else 0.0) - absf(k - 2) * 0.7) * big; var z := -_far_max(x, rad) - rad * 0.9 - K.rnd(0.0, 0.8)
			K.shard(Vector3(x + 0.12 * h, maxf(h, 0.5), z), rad, maxf(h, 0.5) + 8.0, BLADE, {"n": 5 + int(r.call() * 2), "tilt": Vector2(K.rnd(-0.6, -0.2), K.rnd(0.0, 0.3)), "lean": Vector3(-0.16, 0, 0.02), "sq": Vector2(1.0, 0.8)})
		pines.append([Vector3(cx + K.rnd(-2.0, 2.0), 0.4, -_far_max(cx, 3.0) - 2.6), K.rnd(1.2, 1.7), K.rnd(-0.5, 0.5), int(r.call() * 3)])
		if r.call() < 0.7: pines.append([Vector3(cx + K.rnd(2.5, 4.0), -0.6, -_far_max(cx + 3.0, 2.0) - 1.6), K.rnd(0.8, 1.1), K.rnd(-0.5, 0.5), int(r.call() * 3)])
	_landmark(K, r, gate_x, pines)
	# the great masses: one behind each end, the enemy's the taller
	var masses := [[-25.0, -25.0, 1.0, 5.0], [29.0, -31.0, 1.2, 7.5], [-52.0, -22.0, 1.1, 6.0], [56.0, -20.0, 1.1, 7.0]]
	if _more() > 3.0: masses.append([12.0, -27.0, 1.0, 4.5])
	for g in masses:
		var c := Vector3(_at(g[0]) + K.rnd(-2, 2), 0, g[1] - _wider())
		for k in 7:
			var a := k * 2.4 + K.rnd(-0.3, 0.3); var dd: float = 0.0 if k == 0 else (2.6 + k * 0.95) * g[2]
			var p := c + Vector3(cos(a) * dd * 1.5, g[3] - k * K.rnd(1.1, 1.9), sin(a) * dd * 0.8)
			K.shard(p, (3.4 - k * 0.22) * g[2] * K.rnd(0.85, 1.15), 16.0 + p.y, PEAK if k < 3 else SPIRE, {"n": 7, "tilt": Vector2(K.rnd(-0.4, 0.0), K.rnd(0, 0.3)), "lean": Vector3(K.rnd(-0.12, 0.06), 0, 0)})
			if k >= 3 or r.call() < 0.3: pines.append([p + Vector3(0, -0.4 if k >= 3 else -3.0, 0.2 if k >= 3 else 1.6), K.rnd(1.1, 1.7), K.rnd(-0.8, 0.8), int(r.call() * 3)])
	# paler ranks behind
	for row in [[-20.0, 15, 3.4, -5.5], [-29.0, 13, 5.0, -2.0], [-42.0, 12, 8.0, 3.0], [-62.0, 10, 12.0, 9.0]]:
		var many := roundi(row[1] * (1.0 + _more() / 80.0))
		for k in many:
			var x := lerpf(-78.0 - _more(), 84.0 + _more(), (k + K.rnd(0.1, 0.9)) / many); var h: float = row[3] + K.rnd(-3.5, 3.0)
			F.shard(Vector3(x, h, row[0] - _wider() + K.rnd(-3, 3)), row[2] * K.rnd(0.55, 1.1), 17.0 + h, PEAK, {"n": 6, "pal": 9, "tilt": Vector2(K.rnd(-0.3, 0), 0), "lean": Vector3(K.rnd(-0.15, 0.1), 0, 0), "line": 0.35})

# a lone pillar out in the gorge, joined to the path by a rope bridge that has lost its middle, an old gate at the path's end of it
func _landmark(K: Ink, r: Callable, x: float, pines: Array) -> void:
	var z0 := -_far_max(x, 2.2); var z1 := z0 - 7.5; var bx := x; x = bx - 11.0
	K.shard(Vector3(bx, 0.02, z0 + 0.2), 2.9, 14.0, BLOCK, {"n": 7, "sq": Vector2(1.1, 0.9), "rot": 0.0, "jag": 0.03})
	K.shard(Vector3(x + 1.0, 1.0, z1 - 2.6), 3.0, 17.0, SPIRE, {"n": 7, "tilt": Vector2(-0.10, 0.05), "jag": 0.08})
	K.shard(Vector3(x + 4.6, -2.4, z1 - 3.4), 1.8, 13.0, SPIRE, {"n": 6, "tilt": Vector2(-0.3, 0.1)})
	K.shard(Vector3(x - 2.6, -3.4, z1 - 1.8), 1.5, 12.0, SPIRE, {"n": 6, "tilt": Vector2(-0.3, 0.1)})
	pines.append([Vector3(x + 1.6, 0.9, z1 - 3.3), 2.0, 0.5, 3])
	pines.append([Vector3(x + 4.6, -2.6, z1 - 3.4), 1.0, -0.4, 1])
	# the old gate: two whole trunks leaned together and lashed where they cross, a third behind, a rope ring and torn ochre strips
	var g := z0 + 0.3; var cr := Vector3(bx, 4.7, g)
	for q in [[-2.5, 1.05, 0.0], [2.6, -0.85, 0.16]]:
		var foot := Vector3(bx + q[0], -0.2, g + q[2]); var tip := Vector3(bx + q[1], 6.6, g - q[2] * 0.45 + 0.05)
		K.tube([foot, foot.lerp(tip, 0.35) + Vector3(-q[0] * 0.06, 0, 0), foot.lerp(tip, 0.7), tip], [0.30, 0.23, 0.19, 0.09], 3, 6, 0.3, 0.9)
		K.shard(foot + Vector3(0, 0.55, 0), 0.55, 0.7, [[0.0, 0.8], [0.2, 1.0], [1.0, 1.15]], {"n": 5, "line": 0.2})
	for k in 3: K.shard(cr + Vector3(0.02, 0.36 - k * 0.24, 0.05), 0.50, 0.2, [[0.0, 0.85], [0.3, 1.0], [0.7, 1.0], [1.0, 0.85]], {"n": 8, "pal": 4, "jag": 0.02, "line": 0.1, "rot": 0.0})
	var ring := []; var rw := []
	for k in 13: ring.append(cr + Vector3(sin(k / 12.0 * TAU) * 0.72, -1.25 + cos(k / 12.0 * TAU) * 0.72, 0.30)); rw.append(0.10)
	K.tube(ring, rw, 4, 5, 0.0, 0.8)
	for k in 5:       # strips of cloth, each torn at another length
		var a := cr + Vector3(-1.15 + k * 0.5, -0.75 - absf(k - 2) * 0.42, 0.34 - 0.1 * absf(k - 2)); var ln: float = [1.0, 1.5, 0.7, 1.7, 0.9][k]
		if k != 2: _flap(K, a, a + Vector3(0.36, 0.03, 0), Vector3(0.16, -ln, 0.10), 5)
	# the bridge: ropes that sag, planks to a third of the way, and at the other side the few that still hang on
	var A := Vector3(bx - 1.4, 0.0, z0 - 1.5); var Z := Vector3(x + 3.2, 0.9, z1 - 1.6); var run := (Z - A) * Vector3(1, 0, 1); var cross := run.normalized().cross(Vector3.UP)
	var sag := func(t: float) -> Vector3: return A.lerp(Z, t) + Vector3(0, -2.5 * sin(t * PI), 0)
	for s in [-0.9, 0.9]:
		var pts := []; var wss := []; var low := []
		for k in 12: pts.append(sag.call(k / 11.0) + cross * s + Vector3(0, 1.0, 0)); wss.append(0.055); low.append(sag.call(k / 11.0) + cross * s * 0.9)
		K.tube(pts, wss, 4, 4, 0.0, 0.5); K.tube(low, wss, 4, 4, 0.0, 0.5)
		K.beam(A + cross * s + Vector3(0, -0.4, 0), A + cross * s + Vector3(0, 1.5, 0), 0.13, 0.11, 3, 5)
		K.beam(Z + cross * s + Vector3(0, -0.4, 0), Z + cross * s + Vector3(0, 1.5, 0), 0.13, 0.11, 3, 5)
	for k in 19:
		if k in [7, 9, 10, 11, 12, 14]: continue
		var q: Vector3 = sag.call((k + 0.4) / 19.0); var tl := K.rnd(-0.1, 0.1) if k < 13 else K.rnd(0.1, 0.5)
		K.beam(q - cross * 1.05 + Vector3(0, tl, 0), q + cross * 1.05 - Vector3(0, tl, 0), 0.20, 0.20, 3, 4, 0.3, 0.7)

# a hanging strip of cloth that ends in a torn point, seen from both sides
func _flap(K: Ink, a: Vector3, b: Vector3, fall: Vector3, pal: int, hull := 0.7) -> void:
	var m := (a + b) / 2.0
	var p := [a, b, b + fall * 0.72 + (m - b) * 0.15, a + fall * 0.8 + (m - a) * 0.05]
	var tip := m.lerp(a, 0.3) + fall * 1.12
	var nn: Vector3 = (b - a).cross(fall).normalized()
	for s in [-1, 1]:
		var off: Vector3 = nn * 0.02 * s; var ds := [a - m, b - m, b - m + fall * 0.4, a - m + fall * 0.4].map(func(q): return (q + nn * s * 0.02).normalized())
		K.quad(p.map(func(q): return q + off), nn * s, pal, ds, 0.0, hull)
		K.quad([p[3] + off, p[2] + off, tip + off, tip + off + (p[3] - tip) * 0.02], nn * s, pal, [ds[3], ds[2], fall.normalized(), fall.normalized()], 0.0, hull)

# ---------- the two sides ----------
# a war banner on a tall bowed pole: a long narrow cloth in the side's colour, a cream head and an ink bar across it
func _banner(K: Ink, at: Vector3, pal: int, flip: float, h := 4.6) -> void:
	K.tube([at, at + Vector3(0.05 * flip, h * 0.5, 0), at + Vector3(0.28 * flip, h, 0)], [0.10, 0.08, 0.05], 8, 5, 0.0, 0.8)
	K.shard(at + Vector3(0, 0.35, 0), 0.42, 0.45, [[0.0, 0.7], [0.3, 1.0], [1.0, 1.1]], {"n": 6, "line": 0.0})
	var top := at + Vector3(0.24 * flip, h - 0.25, 0.04)
	K.beam(top + Vector3(-0.12 * flip, 0, 0), top + Vector3(1.25 * flip, 0.16, 0), 0.06, 0.04, 8, 4)
	K.shard(at + Vector3(0.28 * flip, h + 0.42, 0), 0.13, 0.5, [[0.0, 0.05], [0.7, 1.0], [1.0, 0.3]], {"n": 4, "pal": 5})
	# the cloth: five bands down its length with a bend in it, ending in two tails
	var a := top + Vector3(0.10 * flip, -0.02, 0.0); var w := 1.0 * flip
	var prev := [a, a + Vector3(w, 0.12, 0)]
	for k in 6:
		var t := (k + 1) / 6.0; var bow := sin(t * 3.4) * 0.22; var cx := a + Vector3(0.10 * t * flip, -t * (h * 0.66), bow)
		var now := [cx, cx + Vector3(w * (1.0 - 0.06 * t), 0.10, -bow * 0.5)]
		var pl := 4 if k == 0 else (5 if k == 4 else pal)
		for s in [-1, 1]:
			var nn := Vector3(0, 0, s); var off: Vector3 = nn * 0.03
			K.quad([prev[0] + off, prev[1] + off, now[1] + off, now[0] + off], nn, pl, [Vector3(-flip, 0, s * 0.2), Vector3(flip, 0, s * 0.2), Vector3(flip, 0, s * 0.2), Vector3(-flip, 0, s * 0.2)], 0.0, 1.0)
			if k == 5:
				var mid: Vector3 = (now[0] + now[1]) / 2.0
				for q in [[now[0], mid], [mid, now[1]]]:
					var tip: Vector3 = q[0].lerp(q[1], 0.4) + Vector3(0.06, -0.62, 0)
					K.quad([q[0] + off, q[1] + off, tip + off + Vector3(0.02, 0, 0), tip + off], nn, pal, [Vector3(-1, 0, 0), Vector3(1, 0, 0), Vector3.DOWN, Vector3.DOWN], 0.0, 1.0)
		prev = now

func _banners(K: Ink) -> void:
	for i in 2:
		var sx := -1 if i == 0 else 1; var bx: float = sx * half_len() - sx * 3.4
		_banner(K, Vector3(bx, 0, -path_edge(bx, -1) - 0.1), 6 + i, -sx, 5.0)
		_banner(K, Vector3(bx, 0, path_edge(bx, 1) + 0.15), 6 + i, -sx, 4.2)

# the enemy's camp behind its tower: sharp ridge tents, a palisade of cut trunks on the far side, a fire
func _camp(K: Ink, r: Callable) -> void:
	var lights := Node3D.new(); _keep(lights, "Flames"); add_child(lights)
	for i in 2:
		if i == 0 and base_box.has_area(): continue
		var sx := -1 if i == 0 else 1; var cx: float = sx * half_len() + sx * 8.0
		for t in [[1.2, -4.0, 0.25, 1.15], [4.8, -1.0, -0.2, 1.0], [2.6, 3.4, 0.1, 0.9]]: _tent(K, Vector3(cx + sx * t[0], 0, t[1]), t[2], t[3], 6 + i)
		for k in 11:
			var x: float = sx * half_len() + sx * (2.5 + k * 0.95); var z := -minf(path_edge(x, -1) - 0.3, 7.4); var h := K.rnd(1.7, 2.7)
			K.tube([Vector3(x, -0.2, z), Vector3(x + K.rnd(-0.1, 0.1), h, z + 0.12), Vector3(x + 0.05, h + 0.6, z + 0.2)], [0.24, 0.20, 0.0], 3, 5, 0.25, 0.8)
		var rail := func(x: float, y: float) -> Vector3: return Vector3(x, y, 0.32 - minf(path_edge(x, -1) - 0.3, 7.4))
		K.beam(rail.call(sx * (half_len() + 2.2), 1.1), rail.call(sx * (half_len() + 12.2), 1.2), 0.10, 0.10, 8, 4)
		var f0 := Vector3(cx - sx * 1.6, 0, 0.6)
		for k in 7:
			var a := k / 7.0 * TAU; K.shard(f0 + Vector3(cos(a) * 0.62, 0.22, sin(a) * 0.62), 0.24, 0.3, [[0.0, 0.7], [0.3, 1.0], [1.0, 1.1]], {"n": 5, "line": 0.0, "hull": 0.6})
		for k in 3:
			var a := k * 1.05; K.beam(f0 + Vector3(cos(a) * 0.5, 0.05, sin(a) * 0.5), f0 + Vector3(-cos(a) * 0.12, 0.5, -sin(a) * 0.12), 0.09, 0.07, 8, 5)
		var f := Node3D.new(); f.position = f0 + Vector3(0, 0.12, 0); lights.add_child(f)
		for j in 3:
			var c := MeshInstance3D.new(); c.mesh = _flame_mesh; c.material_override = _flame_mats[j % 2]; c.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			c.position = Vector3((j - 1) * 0.15, 0.35, (j % 2) * 0.1); c.scale = Vector3.ONE * (1.0 if j == 1 else 0.7); f.add_child(c)
		flames.append(f); smokers.append({"pos": f0 + Vector3(0, 1.0, 0), "t": r.call()})

func _tent(K: Ink, at: Vector3, ry: float, s: float, pal: int) -> void:
	var keep := K.at; K.at = Transform3D(Basis.from_euler(Vector3(0, ry, 0)).scaled(Vector3.ONE * s), at)
	var w := 1.55; var l := 1.9; var h := 2.7
	# a swooping ridge, higher at the front; each slope in two strips so it sags like cloth
	var rf := Vector3(0, h, l + 0.35); var rm := Vector3(0, h - 0.45, 0); var rb := Vector3(0, h - 0.25, -l)
	for sd in [-1, 1]:
		var hang := func(p: Vector3, k: float) -> Vector3: return Vector3(sd * w * k, p.y * (1.0 - k) - 0.35 * sin(k * PI), p.z * (1.0 - 0.10 * k))
		for q in [[rf, rm], [rm, rb]]:
			for b in [[0.0, 0.52, 4], [0.52, 0.58, 8], [0.58, 0.93, pal], [0.93, 1.07, 5]]:
				var out := Vector3(sd, 0.6, 0)
				K.quad([hang.call(q[0], b[0]), hang.call(q[1], b[0]), hang.call(q[1], b[1]), hang.call(q[0], b[1])], out, b[2], [Vector3(sd * 0.3, 1, signf(q[0].z)), Vector3(sd * 0.3, 1, signf(q[1].z)), Vector3(sd, 0.1, signf(q[1].z)), Vector3(sd, 0.1, signf(q[0].z))], 0.0, 0.9)
		for zz in [rf, rb]:      # the gable, black inside at the front
			var e: Vector3 = hang.call(zz, 1.0) * Vector3(1, 1, 0.92); var f: Vector3 = zz * Vector3(1, 0.95, 0.92)
			K.quad([Vector3(0, 0, e.z), e, hang.call(zz, 0.45) * Vector3(1, 0.97, 0.92), f], Vector3(0, 0, signf(zz.z)), 8 if zz.z > 0 else 4, [Vector3.UP, Vector3(sd, 0, 0), Vector3(sd, 0.5, 0), Vector3.UP], 0.0, 0.0)
	K.tube([rb + Vector3(0, 0.0, -0.3), rm + Vector3(0, 0.05, 0), rf + Vector3(0, 0.1, 0.7)], [0.05, 0.06, 0.05], 8, 4)
	K.beam(Vector3(0, 0, l + 0.3), rf + Vector3(0, 0.5, 0), 0.07, 0.05, 8, 5)
	K.at = keep

# ---------- plants ----------
# a pine as the brush draws it: a bent trunk that leans out, and flat pads of needles in steps, ragged at the rim
# Two meshes: what is seen of it from above, and what its outline and its shadow need (the trunk and the pads' undersides)
func _pine_mesh(kind: int, leaf: int) -> Array:
	var r := Kit.rng(700 + kind * 31); var K := Ink.new(r); var H := Ink.new(Kit.rng(5))
	var h: float = [3.4, 4.0, 2.9, 3.6][kind]; var bend: float = [0.7, -0.5, 1.2, 1.9][kind]
	var spine := func(t: float) -> Vector3: return Vector3(bend * (t * t * 0.9 + 0.22 * sin(t * 5.0)), h * t, 0.25 * sin(t * 4.0))
	var pts := []; var ws := []
	for k in 7: pts.append(spine.call(k / 6.0)); ws.append(lerpf(0.20, 0.05, k / 6.0))
	for I in [K, H]: I.tube(pts, ws, 8, 5, 0.0, 0.8)
	var n: int = [6, 7, 5, 8][kind]
	for k in n:
		var t := lerpf(0.42, 1.0, float(k) / (n - 1)); var a: Vector3 = spine.call(t)
		var sd := 1.0 if k % 2 else -1.0; var out := (1.0 - t) * K.rnd(1.3, 2.0) + 0.1
		if k == n - 1: out = 0.0
		var c := a + Vector3(sd * out, K.rnd(0.0, 0.25), K.rnd(-0.7, 0.7) * (1.1 - t))
		if out > 0.3: for I in [K, H]: I.tube([a + Vector3(0, -0.25, 0), a.lerp(c, 0.55) + Vector3(0, -0.12, 0), c], [0.08, 0.06, 0.03], 8, 4, 0.0, 0.6)
		_pad(K, H, c, lerpf(1.35, 0.72, t) * K.rnd(0.9, 1.15), sd * 0.10, leaf)
	return [K.mesh(), H.mesh()]

func _pad(K: Ink, H: Ink, c: Vector3, s: float, tip: float, leaf: int) -> void:
	var m := 26; var rim := []; var ds := []; var sh := []; var turn := K.rnd(0, TAU); var long := K.rnd(0.62, 0.8)
	for i in m:
		var a := (i + K.rnd(-0.25, 0.25)) / m * TAU; var q := s * (K.rnd(0.98, 1.25) if i % 2 == 0 else K.rnd(0.78, 0.92))
		q *= 1.0 + 0.13 * sin(a * 3.0 + turn)
		var u := Vector3(cos(a), 0, sin(a) * long)
		rim.append(c + u * q + Vector3(0, u.x * tip * s - 0.05 * (i % 2), 0)); ds.append((u + Vector3(0, 0.1, 0)).normalized())
		sh.append(c + u * q * 0.55 + Vector3(0, 0.17 * s + u.x * tip * s, 0))
	K.cap(sh, c + Vector3(0, 0.20 * s, 0), Vector3.UP, leaf, ds, 0.0, 0.6)
	for i in m: K.quad([sh[i], sh[(i + 1) % m], rim[(i + 1) % m], rim[i]], Vector3.UP + ds[i] * 0.4, leaf, [Vector3.UP, Vector3.UP, ds[(i + 1) % m], ds[i]], 0.0, 0.8)
	H.cap(rim, c + Vector3(0, -0.14 * s, 0), Vector3.DOWN, leaf, ds, 0.0, 0.8)

static var _pines: Array = []      # the same in every battle
func _plant(list: Array) -> void:
	if _pines.is_empty():
		for leaf in [2, 11]: for k in 4: _pines.append(_pine_mesh(k, leaf))
	for p in list:      # here and there one has turned ochre, more of them toward the enemy
		if _noise1(14, p[0].x * 0.31 + p[0].z * 0.17 + _seed, 1.0) < 0.17 + 0.004 * p[0].x: p[3] += 4
	for k in 8:
		var xf := []
		for p in list:
			if p[3] != k or p[1] < 0.3: continue
			xf.append(Transform3D(Basis.from_euler(Vector3(0, p[2], 0)).scaled(Vector3.ONE * p[1]), p[0]))
		if xf.is_empty(): continue
		_keep(scatter(_pines[k][0], _leaf, xf, false), "Pines")
		_keep(scatter(_pines[k][1], _hull, xf, true), "PineInk")

func _grasses(r: Callable) -> void:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var g := Kit.rng(9)
	for k in 7:
		var a: float = lerpf(-1.0, 1.0, k / 6.0) + (g.call() - 0.5) * 0.3; var h: float = 0.55 + 0.5 * g.call() - 0.2 * absf(a); var z: float = (g.call() - 0.5) * 0.3
		var b := Vector3(a * 0.12, 0, z); var t := Vector3(a * 0.62, h, z + 0.1); var m := b.lerp(t, 0.5) + Vector3(-a * 0.08, h * 0.12, 0)
		for q in [b + Vector3(-0.045, 0, 0), m + Vector3(-0.04, 0, 0), b + Vector3(0.045, 0, 0), m + Vector3(-0.04, 0, 0), m + Vector3(0.04, 0, 0), b + Vector3(0.045, 0, 0), m + Vector3(-0.04, 0, 0), t, m + Vector3(0.04, 0, 0)]:
			st.set_color(Color.WHITE); st.add_vertex(q)
	var xf := []; var cols := []
	for i in roundi(260 * (1.0 + _more() / 52.0)):
		var x := lerpf(-52.0 - _more(), 52.0 + _more(), r.call()); var sd := -1 if r.call() < 0.5 else 1
		if _noise1(12 + maxi(sd, 0), x, 0.16) < 0.46: continue
		var a := path_edge(x, sd); var b := cliff_edge(x, sd)
		var z: float = sd * lerpf(a + 0.1, maxf(b - 0.15, a + 0.1), r.call()); var s := lerpf(0.55, 1.15, r.call())
		if absf(x) < half_len() and absf(z) < half_wide() + 0.7: continue
		xf.append(Transform3D(Basis.from_euler(Vector3(0, (r.call() - 0.5) * 1.6, 0)).scaled(Vector3.ONE * s), Vector3(x, 0, z)))
		cols.append(Color(INK if r.call() < 0.72 else "#8f7446"))
	_keep(scatter(st.commit(), _grass_mat, xf, false, cols), "Grass")

# birds over the gorge and a few leaves on the wind
func _air(r: Callable) -> void:
	for kind in 2:
		var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
		if kind == 0:
			for q in [Vector3(-0.17, 0, 0), Vector3(0, 0, -0.08), Vector3(0.17, 0, 0), Vector3(-0.17, 0, 0), Vector3(0.17, 0, 0), Vector3(0, 0, 0.08)]: st.add_vertex(q)
		else:
			for s in [-1, 1]:
				for q in [Vector3(0, 0, -0.16), Vector3(s * 0.55, 0, -0.20), Vector3(0, 0, 0.18), Vector3(s * 0.55, 0, -0.20), Vector3(s * 1.15, 0, 0.10), Vector3(s * 0.45, 0, 0.02)]: st.add_vertex(q)
			for q in [Vector3(-0.07, 0, 0.1), Vector3(0, 0, -0.42), Vector3(0.07, 0, 0.1), Vector3(-0.13, 0, 0.45), Vector3(0, 0, 0.0), Vector3(0.13, 0, 0.45)]: st.add_vertex(q)
		var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.use_custom_data = true; mm.mesh = st.commit(); mm.instance_count = [18, 8][kind]
		for i in mm.instance_count:
			var p := Vector3(_at(lerpf(-40, 30, r.call())), 3.0, -_wider() + lerpf(-22, -9, r.call()) if r.call() < 0.7 else _wider() + lerpf(12, 18, r.call()))
			if kind == 1: p = [Vector3(_at(-14), 4.0, -24 - _wider()), Vector3(_at(16), 4.0, -23 - _wider()), Vector3(_at(-6), -4.0, 21 + _wider())][i / 4] + Vector3(i % 4 * 1.5, i % 3 * 0.6, 0)
			mm.set_instance_transform(i, Transform3D(Basis(), p))
			mm.set_instance_color(i, Color(["#b8812f", "#8f5a2a", "#c9a24a"][i % 3] if kind == 0 else INK))
			mm.set_instance_custom_data(i, Color(r.call() if kind == 0 else (i / 4) * 0.31 + (i % 4) * 0.02, lerpf(0.8, 1.3, r.call()) if kind == 0 else 1.0, lerpf(0.8, 1.3, r.call()) * (1.0 if kind == 0 else 0.75), kind))
		var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.material_override = _wing_mat; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.custom_aabb = AABB(Vector3(-110, -20, -80), Vector3(220, 40, 160)); add_child(mi); mi.visible = kind == 1 or not calm
		_keep(mi, ["Leaves", "Birds"][kind])
