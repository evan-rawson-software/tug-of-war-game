# Painted Heroes: an old raised causeway through a hand-painted valley. One terrain mesh holds the floor and the land; everything on it is
# copies of the shapes in shapes.res (sculpted by shapes.gd, saved by bake.gd), laid out from the battle's seed. See NOTES.md
extends "res://godot/battle/lands/land.gd"

const SUN := Vector3(-0.66, 0.72, -0.24)          # toward the sun: from the upper left of the screen, a little behind
const Y_NEAR := -1.62                             # the stream's water, beside the road and beyond it
const Y_FAR := -1.12
const SOLO := 26.75                               # half the length of solo's lane

var _mats := {}
var _made: Node3D                                 # everything build_scenery made
var _n: Array[FastNoiseLite] = []
var _stream: Array = []                           # [x, y, z, half width] along the water, from the fall to the picture's edge
var _r := RandomNumberGenerator.new()

# ---------- light ----------
func style_world(env: Environment, sun: DirectionalLight3D) -> void:
	env.background_color = Color("#b9a98f")
	env.ambient_light_color = Color("#d9c6d6"); env.ambient_light_energy = 0.55
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC; env.tonemap_exposure = 1.0; env.tonemap_white = 1.7
	env.glow_enabled = true; env.glow_intensity = 0.4; env.glow_bloom = 0.02; env.glow_hdr_threshold = 1.0
	env.ssao_enabled = true; env.ssao_radius = 1.4; env.ssao_intensity = 1.5; env.ssao_light_affect = 0.35
	env.adjustment_enabled = true; env.adjustment_saturation = 1.10; env.adjustment_contrast = 1.05
	sun.light_color = Color("#ffe6bd"); sun.light_energy = 1.7
	sun.shadow_opacity = 0.86; sun.shadow_blur = 1.6
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL      # one picture of the shadows: the first of two would lie before the camera, empty
	sun.directional_shadow_max_distance = 105.0
	sun.look_at_from_position(SUN * 20.0, Vector3.ZERO)

func chasm_look() -> Dictionary: return {"rock": Color("#a08a6c"), "dark": Color("#231a1c"), "glow": 0.35}

func style_fog(env: Environment, thick: bool) -> void:
	env.fog_enabled = true; env.fog_mode = Environment.FOG_MODE_DEPTH; env.fog_density = 1.0
	env.fog_light_color = Color("#b5b0aa") if thick else Color("#c3ab8c")
	env.background_color = env.fog_light_color
	env.fog_depth_begin = 46.0 if thick else 64.0
	env.fog_depth_end = 122.0 if thick else 190.0
	env.fog_depth_curve = 1.0

# the base lies in the same warm light: its slabs a little of the road's stone, its wild ground the valley's earth
func court(m: ShaderMaterial) -> void:
	m.set_shader_parameter("tone", Vector3(1.05, 0.97, 0.82)); m.set_shader_parameter("wild_tone", Vector3(0.98, 0.93, 0.86))
	m.set_shader_parameter("lit", 0.72)

func set_calm(on: bool) -> void:
	calm = on
	for m in _mats.values(): _tune(m)
	_light_fire()

# ---------- materials ----------
func mat(file: String, more := "") -> ShaderMaterial:
	var key := file + more
	if not _mats.has(key):
		var m := shader_mat(file + ".gdshader", {"brush": png("brush.png"), "sun_dir": SUN.normalized()})
		match file:
			"solid": m.set_shader_parameter("grass", png("grass.png")); m.set_shader_parameter("cap", 1.0 if more == "cliff" else 0.0)
			"leaf": m.set_shader_parameter("tex", png("leaves.png"))
			"yard": m.set_shader_parameter("tex", png("yard.png")); m.render_priority = -9
			"ground": for t in ["stone", "stone_id", "stone_id2", "earth", "grass"]: m.set_shader_parameter(t, png(t + ".png"))
		_tune(m); _mats[key] = m
	return _mats[key]
func _tune(m: ShaderMaterial) -> void:
	m.set_shader_parameter("lane", Vector4(half_len(), half_wide(), 0.06 if calm else 1.0, mid())); m.set_shader_parameter("wind", 0.0 if calm else 1.0)

# ---------- the ground plan ----------
func _ready() -> void:
	for i in 5:
		var n := FastNoiseLite.new(); n.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH; n.fractal_type = FastNoiseLite.FRACTAL_NONE
		n.seed = 101 + i * 7; n.frequency = [0.035, 0.09, 0.05, 0.16, 0.028][i]; _n.append(n)
	super._ready()

var _yards: Array = []
func _build_ground() -> void:
	if bare: super._build_ground(); return
	road = MeshInstance3D.new(); road.name = "Land"; road.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(road)
	var q := PlaneMesh.new(); q.size = Vector2(11, 11)
	for i in 2: var y := mesh_node(q, mat("yard")); y.name = "Yard"; _yards.append(y)
	_lane_changed()

func _build_road() -> void:                       # the floor is part of the land, made in build_scenery
	if bare: super._build_road()

# the rings of stones stand round the towers, wherever those are; the rest follows in build_scenery
func _lane_changed() -> void:
	for i in _yards.size(): _yards[i].position = Vector3(half_len() * (i * 2 - 1), 0.016, 0)
	for m in _mats.values(): _tune(m)

func set_base_box(r: Rect2) -> void:
	base_box = r; _seed = -1

# a long calm swell: the causeway's side, always outside the ground units walk on
func edge(x: float, side: int) -> float:
	return half_wide() + 0.95 + 0.55 * (_n[2 if side < 0 else 0].get_noise_1d(x + side * 40.0) + 1.0)
func beside(x: float, side: int, d: float) -> float: return side * (edge(clampf(x, -_hl - 4.0, _hl + 4.0), side) + d)

var _hl := SOLO; var _hw := 5.95
var _pad := Rect2()                               # the player's plot: its base, the mine beside it, a margin
var _bay := Rect2()                               # the enemy's camp stands on a bay of its own behind his tower
func _measure() -> void:
	_hl = half_len(); _hw = half_wide(); var b := base_box
	_pad = Rect2(b.position.x - 7.6, b.position.y - 1.7, b.size.x + 11.0, b.size.y + 3.6) if b.has_area() else Rect2(-_hl - 13.0, -6.0, 12.0, 12.0)
	var wide := 13.0 + (_hw - 5.95) * 0.7
	_bay = Rect2(_hl + 2.0, -wide * 0.5 - 1.0, 15.0, wide)

static func _rbox(x: float, z: float, r: Rect2, rad: float) -> float:
	var h := r.size * 0.5; var a := absf(x - r.position.x - h.x) - h.x + rad; var b := absf(z - r.position.y - h.y) - h.y + rad
	return (sqrt(a * a + b * b) if a > 0.0 and b > 0.0 else maxf(a, b)) - rad

# how far outside the floor a point lies (below 0: on it); e: edge() at that x and side
func gone(x: float, z: float) -> float: return _gone(x, z, edge(clampf(x, -_hl - 4.0, _hl + 4.0), -1 if z < 0 else 1))
func _gone(x: float, z: float, e: float) -> float:
	var d := absf(z) - e; var over := absf(x) - _hl - 5.5
	if over > -4.0:
		d = Vector2(maxf(d, 0.0), over).length() if over > 0.0 else maxf(d, over) if d < 0.0 else d
		d = minf(d, _rbox(x, z, _pad, 2.5) if x < 0 else _rbox(x, z, _bay, 4.0))
	return d

# the land's steps at x: [how far beyond the road's far side the first cliff begins, its height, the second's, its height, how far beyond
# the near side the ledge breaks off, how deep]
func steps(x: float) -> PackedFloat32Array:
	var u := x / _hl; var s := _seed % 1000
	var a := 7.2 - 2.0 * smoothstep(-0.2, 0.8, u) + 1.4 * _n[0].get_noise_1d(x + s * 3.7) + 3.5 * smoothstep(-1.0, -1.7, u) + 4.6 * smoothstep(6.5, 3.0, absf(x - arch_x))
	return PackedFloat32Array([a, 2.7 + 1.0 * _n[2].get_noise_1d(x * 1.3 + 90.0) + 0.5 * smoothstep(0.2, 0.9, u),
		a + 6.2 + 2.2 * _n[2].get_noise_1d(x + 300.0 + s), 4.2 + 1.6 * _n[0].get_noise_1d(x + 700.0),
		10.4 + 1.9 * _n[0].get_noise_1d(x * 1.5 + 500.0 + s * 2.0) + 1.6 * smoothstep(0.4, 1.0, absf(u)), 2.1 + 0.8 * _n[2].get_noise_1d(x + 800.0)])

# past the lane's ends the far side's cliffs run down into the near side's low ground: 0 far, 1 near
func _side(x: float, z: float) -> float:
	var t := smoothstep(_hl + 3.0, _hl + 12.0, absf(x))
	return smoothstep(-9.0 * t - 0.01, 11.0 * t + 0.01, z)

func _rise(x: float, z: float, d: float, s: PackedFloat32Array) -> float:
	if d <= 0.62: return 0.0
	var n: float = _n[1].get_noise_2d(x, z); var big: float = _n[0].get_noise_2d(x + (_seed % 1000) * 11.0, z)
	var k := _side(x, z); var h := 0.0; var bump := 0.0 if d <= 2.0 else n * smoothstep(2.0, 5.0, d)
	var far := maxf(0.0, d - 34.0); var soft := 0.55 + far * 0.2
	if k < 1.0:
		h = -0.95 * smoothstep(0.62, 2.8, d) + 0.28 * bump
		if d > s[0] - soft: h += (s[1] + 0.35 * n + 0.95) * smoothstep(s[0] - soft, s[0] + soft, d)
		if d > s[2] - soft: h += (s[3] + 0.5 * big) * smoothstep(s[2] - soft, s[2] + soft, d) + maxf(0.0, d - s[2]) * 0.05
		if far > 0.0: h += minf(far, 70.0) * (0.10 + 0.16 * big)
	if k > 0.0:
		var g := -0.95 * smoothstep(0.62, 1.35, d) - 0.40 * smoothstep(1.3, 4.0, d) + 0.30 * bump
		if d > 4.0: g += (0.55 + 0.9 * big) * smoothstep(4.0, 8.0, d) - s[5] * smoothstep(s[4] - 0.45, s[4] + 0.45, d) + 0.4 * smoothstep(s[4] + 1.5, s[4] + 9.0, d)
		h = lerpf(h, g, k)
	return h

# ---------- the land: a grid, close round the road and wide in the distance ----------
const STEP := 0.8
var _xs := PackedFloat32Array(); var _zs := PackedFloat32Array(); var _nx := 0
var _xk := PackedInt32Array(); var _zk := PackedInt32Array()                       # the line at or before each STEP, to find a place's cell
var _d := PackedFloat32Array(); var _h := PackedFloat32Array(); var _hs := PackedFloat32Array()   # at every corner: gone, height, to-the-water's-edge
var _sd := PackedFloat32Array(); var _sw := PackedFloat32Array(); var _sy := PackedFloat32Array()  # distance to the stream's middle, half its width, its height
var _cols: Array[PackedFloat32Array] = []; var _e0 := PackedFloat32Array(); var _e1 := PackedFloat32Array()
var _v := PackedVector3Array(); var _nor := PackedVector3Array(); var _uv2 := PackedVector2Array(); var _c := PackedColorArray()

static func _axis(a: float, b: float, a1: float, b1: float) -> PackedFloat32Array:   # even from a to b, then ever wider to a1 and b1
	var lo := []; var x := a; var st := STEP
	while x > a1: st = minf(st * 1.32, 16.0); x -= st; lo.append(x)
	lo.reverse(); var o := PackedFloat32Array(lo); x = a
	while x < b: o.append(x); x += STEP
	st = STEP
	while x < b1: o.append(x); st = minf(st * 1.32, 16.0); x += st
	o.append(x); return o
static func _keys(a: PackedFloat32Array) -> PackedInt32Array:
	var o := PackedInt32Array(); var i := 0; var n := int((a[-1] - a[0]) / STEP) + 1; o.resize(n)
	for k in n:
		while i < a.size() - 2 and a[i + 1] <= a[0] + k * STEP: i += 1
		o[k] = i
	return o
static func _cell(a: PackedFloat32Array, k: PackedInt32Array, x: float) -> int:
	var i := k[clampi(int((x - a[0]) / STEP), 0, k.size() - 1)]
	return i + 1 if i < a.size() - 2 and a[i + 1] < x else i

func _look(a: PackedFloat32Array, x: float, z: float) -> float:       # a value of the grid's at any place
	var i := _cell(_xs, _xk, x); var j := _cell(_zs, _zk, z); var o := j * _nx + i
	var u := clampf((x - _xs[i]) / (_xs[i + 1] - _xs[i]), 0, 1); var t := clampf((z - _zs[j]) / (_zs[j + 1] - _zs[j]), 0, 1)
	return lerpf(lerpf(a[o], a[o + 1], u), lerpf(a[o + _nx], a[o + _nx + 1], u), t)
func high(x: float, z: float) -> float: return _look(_h, x, z)
func off(x: float, z: float) -> float: return _look(_d, x, z)       # gone(), from the grid
func dry(x: float, z: float) -> float: return _look(_hs, x, z)      # how far from the stream's edge, 7 and more: far
func on_land(x: float, z: float, up := 0.0) -> Vector3: return Vector3(x, high(x, z) + up, z)

func _lay_land() -> void:
	_xs = _axis(-_hl - 20.0, _hl + 24.0, -_hl - 130.0, _hl + 190.0); _zs = _axis(-_hw - 19.0, _hw * 1.7 + 13.0, -_hw - 190.0, _hw + 80.0)
	_xk = _keys(_xs); _zk = _keys(_zs); _nx = _xs.size(); var nz := _zs.size(); var n := _nx * nz
	_cols.clear(); _e0.resize(_nx); _e1.resize(_nx)
	for i in _nx: var x := _xs[i]; var cx := clampf(x, -_hl - 4.0, _hl + 4.0); _cols.append(steps(x)); _e0[i] = edge(cx, -1); _e1[i] = edge(cx, 1)
	for a: PackedFloat32Array in [_d, _h, _hs, _sw, _sy]: a.resize(n)
	_sd.resize(n); _sd.fill(99.0)
	_v.resize(n); _nor.resize(n); _uv2.resize(n); _c.resize(n)
	_lay_stream()
	for f in [_row, _row_look]: WorkerThreadPool.wait_for_group_task_completion(WorkerThreadPool.add_group_task(f, nz, -1, true))
	var ind := PackedInt32Array(); ind.resize((_nx - 1) * (nz - 1) * 6); var k := 0
	for j in nz - 1:
		for i in _nx - 1:
			var a := j * _nx + i; var b := a + _nx
			ind[k] = a; ind[k + 1] = a + 1; ind[k + 2] = b; ind[k + 3] = a + 1; ind[k + 4] = b + 1; ind[k + 5] = b; k += 6
	var arr := []; arr.resize(Mesh.ARRAY_MAX); arr[Mesh.ARRAY_VERTEX] = _v; arr[Mesh.ARRAY_NORMAL] = _nor; arr[Mesh.ARRAY_TEX_UV2] = _uv2; arr[Mesh.ARRAY_COLOR] = _c; arr[Mesh.ARRAY_INDEX] = ind
	var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr); road.mesh = m
	road.material_override = mat("ground")

# where the stream lies on the grid
func _lay_stream() -> void:
	for s in _stream.size() - 1:
		var a: Array = _stream[s]; var b: Array = _stream[s + 1]
		var ax: float = a[0]; var az: float = a[2]; var qx: float = b[0] - ax; var qz: float = b[2] - az; var ll := maxf(qx * qx + qz * qz, 1e-5)
		var i0 := _cell(_xs, _xk, minf(ax, b[0]) - 6.0); var i1 := _cell(_xs, _xk, maxf(ax, b[0]) + 6.0) + 1
		for j in range(_cell(_zs, _zk, minf(az, b[2]) - 6.0), _cell(_zs, _zk, maxf(az, b[2]) + 6.0) + 2):
			var pz := _zs[j] - az
			for i in range(i0, i1 + 1):
				var px := _xs[i] - ax; var t := clampf((px * qx + pz * qz) / ll, 0, 1); var dx := px - qx * t; var dz := pz - qz * t; var d := sqrt(dx * dx + dz * dz); var o := j * _nx + i
				if d < _sd[o]: _sd[o] = d; _sw[o] = lerpf(a[3], b[3], t); _sy[o] = lerpf(a[1], b[1], t)

# one row of the grid each, on several threads: numbers only
func _row(j: int) -> void:
	var z := _zs[j]; var o := j * _nx; var e := _e0 if z < 0 else _e1
	for i in _nx:
		var x := _xs[i]; var d := _gone(x, z, e[i]); var h := _rise(x, z, d, _cols[i]); var sd := _sd[o]; var w := _sw[o]
		_d[o] = d
		if sd < w + 4.0 and d > 0.62:
			var y := _sy[o]
			if h > y - 0.55:
				var k := smoothstep(w * 0.72, w + 1.5 + 0.6 * _n[1].get_noise_2d(x, z), sd)
				h = lerpf(y - 0.55, minf(h, h * 0.5 + (y + 0.45) * 0.5) if sd < w + 2.0 else h, k)
		_h[o] = h; _hs[o] = sd - w; o += 1

func _row_look(j: int) -> void:
	var z := _zs[j]; var o := j * _nx; var j0 := maxi(j - 1, 0); var j1 := mini(j + 1, _zs.size() - 1); var u := (j0 - j) * _nx; var dn := (j1 - j) * _nx; var dz := 1.0 / (_zs[j1] - _zs[j0])
	for i in _nx:
		var h := _h[o]; var d := _d[o]; var a := o - 1 if i else o; var b := o + 1 if i < _nx - 1 else o
		_v[o] = Vector3(_xs[i], h, z); _uv2[o] = Vector2(d, 0)
		if d < -1.0: _nor[o] = Vector3.UP; _c[o] = Color(0, 0.62, 0.5)
		else:
			_nor[o] = Vector3((_h[a] - _h[b]) / (_xs[mini(i + 1, _nx - 1)] - _xs[maxi(i - 1, 0)]), 1.0, (_h[o + u] - _h[o + dn]) * dz).normalized()
			var hol := h - (_h[maxi(o - 2, 0)] + _h[mini(o + 2, _h.size() - 1)] + _h[o + u] + _h[o + dn]) * 0.25
			_c[o] = Color(smoothstep(1.3, 0.1, _hs[o]), smoothstep(1.5, 0.45, d) * 0.62, clampf(0.5 + hol * 1.1, 0, 1) if absf(_xs[i]) < _hl + 22.0 else 0.5)
		o += 1

# ---------- laying it out ----------
static var _lib := {}                             # the sculpted shapes by name
static func shape(k: String, from: String) -> Mesh:
	if _lib.is_empty():
		var l: MeshLibrary = ResourceLoader.load(from + "shapes.res", "", ResourceLoader.CACHE_MODE_IGNORE)
		for i in l.get_item_list(): _lib[l.get_item_name(i)] = l.get_item_mesh(i)
	return _lib[k]

# what each kind of thing is made of: [shape after its name, material, throws a shadow]. A shape _s is only there for the shadow
const PARTS := {
	"rock": [["", "solid", false], ["_s", "solid", true]], "cliff": [["", "cliff", false], ["_s", "solid", true]],
	"pebble": [["", "solid", false]], "block": [["", "solid", false]], "flower": [["", "solid", false]],
	"tree": [["_wood", "solid", false], ["_core", "solid", true], ["_leaf", "leaf", false]], "bush": [["_core", "solid", true], ["_leaf", "leaf", false]],
	"tuft": [["", "tuft", false]], "reed": [["", "tuft", false]], "ruin": [["", "solid", true]], "stump": [["", "solid", true]], "thorn": [["", "solid", true]],
	"logs": [["", "solid", false]], "post": [["", "solid", true]], "rail": [["", "solid", true]], "stake": [["", "solid", true]], "banner": [["", "solid", true]], "tent": [["", "solid", true]],
}
const CUSTOM := ["tree", "bush", "tuft", "reed", "banner", "tent"]      # a copy's colour is its shader's custom numbers; the others' is times the shape's own paint
var _sets := {}           # what to copy: name -> 20 numbers a copy: its transform (12), colour, custom colour. Both always: Compatibility reads one alone wrong
func put(what: String, t: Transform3D, c := Color.WHITE) -> void:
	if not _sets.has(what): _sets[what] = PackedFloat32Array()
	var b := t.basis; var o := t.origin; var k := Color.WHITE
	if what.get_slice("|", 0).rstrip("0123456789") not in CUSTOM: k = c
	_sets[what].append_array(PackedFloat32Array([b.x.x, b.y.x, b.z.x, o.x, b.x.y, b.y.y, b.z.y, o.y, b.x.z, b.y.z, b.z.z, o.z, k.r, k.g, k.b, k.a, c.r, c.g, c.b, c.a]))

func _copy_out() -> void:
	_teamed.clear()
	for k: String in _sets:
		var name_ := k.get_slice("|", 0); var kind := name_.rstrip("0123456789"); var far := k.ends_with("|far")
		for p in PARTS[kind]:
			var mm := _copies(shape(name_ + p[0], here), mat("solid", "cliff") if p[1] == "cliff" else mat(p[1]), _sets[k])
			mm.name = k.validate_node_name() + p[0]
			if p[2] and not far: mm.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY if p[0] == "_s" else GeometryInstance3D.SHADOW_CASTING_SETTING_ON
			if kind in ["banner", "tent"]: _teamed.append([mm.multimesh, _sets[k], 0.0 if kind == "banner" else 0.16])
	_sets.clear(); _wear()

func _copies(m: Mesh, mt: Material, all: PackedFloat32Array) -> MultiMeshInstance3D:
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.use_custom_data = true; mm.mesh = m; mm.instance_count = all.size() / 20; mm.buffer = all
	var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.material_override = mt; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; _made.add_child(mi)
	return mi

static func X(pos := Vector3.ZERO, rot := Vector3.ZERO, scl := Vector3.ONE) -> Transform3D: return Kit.xf(pos, rot, scl)
func rr(a: float, b: float) -> float: return _r.randf_range(a, b)
func pick(what: String, n := 3) -> String: return what + str(_r.randi() % n)
func tone(k := 1.0) -> Color:                     # a stone's own colour, over the shape's
	var w := rr(-1, 1); return Color(k * (1.0 + 0.05 * w), k * (1.0 + 0.01 * w), k * (1.0 - 0.06 * w)) * rr(0.90, 1.06)

func build_scenery(seed_value: int) -> void:
	if bare: super.build_scenery(seed_value); return
	if seed_value == _seed: return
	_seed = seed_value
	if _made: remove_child(_made); _made.queue_free()
	_made = Node3D.new(); _made.name = "Scenery"; add_child(_made)
	flames.clear(); smokers.clear(); _sets.clear(); _fire = null
	_r.seed = hash(_seed)
	_measure(); _plan_stream(); _lay_land(); _lay_water()
	_kerbs(); _cliffs(); _woods(); _ruin(); _near_side(); _camp(); _grasses(); _air()
	_copy_out()

# the fall, its pool, the stream along the road's foot, under it through an arch, and away across the foreground
var cross_x := 0.0
var arch_x := 12.0
const FALL2 := 70
func _plan_stream() -> void:
	_stream = []
	cross_x = rr(-0.20, -0.02) * _hl; arch_x = cross_x + rr(10.0, 14.0)
	var fx := cross_x - rr(8.5, 11.0); var s := steps(fx); var e := edge(fx, -1)
	var zc: float = -(e + s[0]); var zb: float = -(e + s[2])
	var way := [[fx - 3.0, 0, zb - 9.0, 1.0], [fx - 1.2, 0, zb - 1.0, 1.15], [fx - 0.4, 0, zb + 1.5, 1.3], [fx, 0, zc - 0.7, 1.45], [fx + 0.1, Y_FAR, zc + 1.5, 2.3], [fx + 1.2, Y_FAR, zc + 3.3, 2.5],
		[fx + 4.6, Y_FAR, -(edge(fx + 4.6, -1) + 3.4), 1.35], [cross_x - 1.8, Y_FAR, -(edge(cross_x, -1) + 2.9), 1.25], [cross_x - 0.2, Y_FAR - 0.1, -edge(cross_x, -1), 1.05]]
	var en := edge(cross_x, 1); var lx := cross_x + 12.6; var lz: float = edge(lx, 1) + steps(lx)[4]
	way.append_array([[cross_x + 0.6, Y_NEAR, en + 0.3, 1.1], [cross_x + 0.9, Y_NEAR, en + 2.6, 1.35], [cross_x + 2.6, Y_NEAR, en + 5.2, 1.7], [cross_x + 6.6, Y_NEAR, en + 6.6, 1.6], [cross_x + 11.0, Y_NEAR, lz - 2.6, 1.6], [cross_x + 12.6, Y_NEAR, lz - 0.6, 1.5],
		[cross_x + 12.9, Y_NEAR - 2.1, lz + 1.2, 1.9], [cross_x + 13.0, Y_NEAR - 2.15, lz + 4.4, 3.0], [cross_x + 10.0, Y_NEAR - 2.2, lz + 9.0, 2.2], [cross_x + 9.0, Y_NEAR - 2.3, lz + 24.0, 2.4], [cross_x + 14.0, Y_NEAR - 2.5, lz + 75.0, 3.0]])
	# round it off
	for i in way.size() - 1:
		var p0: Array = way[maxi(i - 1, 0)]; var p1: Array = way[i]; var p2: Array = way[i + 1]; var p3: Array = way[mini(i + 2, way.size() - 1)]
		if i == 9: p0 = p1                                         # the long straight under the road bends neither end
		if i == 7: p3 = p2
		for k in 5:
			var q := []
			for j in 4: q.append(cubic_interpolate(p1[j], p2[j], p0[j], p3[j], k / 5.0) if j != 1 and i != 8 else lerpf(p1[j], p2[j], k / 5.0))
			_stream.append(q)
	_stream.append(way[-1])
	# above the fall the water lies on its terrace
	var y1 := _rise(fx, zc - 1.6, s[0] + 1.6, s) - 0.18; var y2 := _rise(fx - 1.2, zb - 2.0, s[2] + 2.0, s) - 0.2
	for i in _stream.size():
		var q: Array = _stream[i]
		if i <= 5: q[1] = y2
		elif i <= 10: q[1] = lerpf(y2, y1, clampf((i - 6) / 2.0, 0, 1))
		elif i <= 15: q[1] = y1
		elif i <= 19: q[1] = lerpf(y1, Y_FAR, clampf((i - 15) / 2.0, 0, 1))
		elif i >= FALL2 and i <= FALL2 + 4: q[1] = lerpf(Y_NEAR, Y_NEAR - 2.1, clampf((i - FALL2) / 2.5, 0, 1))
		q[1] -= i * 0.004          # always a little downhill, so bends never lie in one plane

func _lay_water() -> void:
	var v := PackedVector3Array(); var n := PackedVector3Array(); var uv := PackedVector2Array(); var c := PackedColorArray(); var ind := PackedInt32Array(); var run := 0.0; var last := _stream.size() - 1
	for i in last + 1:
		var s: Array = _stream[i]; var a: Array = _stream[maxi(i - 1, 0)]; var b: Array = _stream[mini(i + 1, last)]
		var d := Vector3(b[0] - a[0], 0, b[2] - a[2]).normalized(); var rt := Vector3(-d.z, 0, d.x)
		if i: run += Vector3(s[0] - a[0], s[1] - a[1], s[2] - a[2]).length()
		var fall := clampf(absf(a[1] - b[1]) / maxf(Vector2(b[0] - a[0], b[2] - a[2]).length(), 0.1) * 1.1 - 0.15, 0, 1)
		var foam := 0.0; var tight := 0.0
		for q in [maxi(i - 3, 0), maxi(i - 1, 0), mini(i + 1, last), mini(i + 3, last)]: tight = maxf(tight, clampf(absf(_stream[q][1] - s[1]) * 1.2, 0, 1))
		for q in [18, FALL2 + 4]: if i >= q and i < q + 6: foam = [0.62, 0.58, 0.46, 0.34, 0.2, 0.1][i - q]
		var wd: float = lerpf(s[3] * 0.86 + 0.75, s[3] * 0.72, clampf(fall * 1.6, 0, 1)); var paint := Color(fall, smoothstep(1.7, 2.4, s[3]), foam)
		for k in [-1.6, -0.8, 0.0, 0.8, 1.6]:
			v.append(Vector3(s[0], s[1] + 0.02, s[2]) + rt * clampf(k, -1.6 + 0.55 * tight, 1.6 - 0.55 * tight) * wd + Vector3(0, 0, (0.55 + 0.25 * (1.0 - k * k * 0.4)) * fall)); n.append(Vector3.UP); uv.append(Vector2(k, run)); c.append(paint)
	var from := -edge(cross_x, -1) + 0.8; var to := edge(cross_x, 1) - 2.2
	for i in last:
		if _stream[i][2] > from and _stream[i][2] < to: continue     # under the road
		for k in 4: var a := i * 5 + k; ind.append_array([a, a + 1, a + 5, a + 1, a + 6, a + 5])
	mesh_node(_floor_mesh4(v, n, uv, c, ind), mat("water"), false, _made)

static func _floor_mesh4(v: PackedVector3Array, n: PackedVector3Array, uv: PackedVector2Array, c: PackedColorArray, ind: PackedInt32Array) -> ArrayMesh:
	var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = v; a[Mesh.ARRAY_NORMAL] = n; a[Mesh.ARRAY_TEX_UV] = uv; a[Mesh.ARRAY_COLOR] = c; a[Mesh.ARRAY_INDEX] = ind
	var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); return m

# fat stones along both sides of the causeway, and more of them bulging out of its bank
func _kerbs() -> void:
	for side in [-1, 1]:
		var x: float = -_hl - 5.0
		while x < _hl + 4.5:
			var ln := rr(1.15, 1.95); var m: float = x + ln / 2; var z := beside(m, side, 0.42)
			if gone(m, z) > 0.1:
				var sl := atan2(beside(m + 0.6, side, 0) - beside(m - 0.6, side, 0), 1.2); var by := absf(m - cross_x - 0.6)
				if by < 3.0 or _r.randf() > 0.07:
					put(pick("block"), X(Vector3(m, rr(-0.10, -0.02), z + rr(-0.08, 0.08)), Vector3(rr(-0.06, 0.06) + side * 0.07, -sl + rr(-0.07, 0.07), rr(-0.04, 0.04)), Vector3(ln * 0.50, rr(0.32, 0.44), rr(0.48, 0.62))), tone())
				if side > 0:                                    # the near bank shows: a second and a third row, broken
					var g: float = _n[3].get_noise_1d(m * 0.9 + _seed % 1000)
					if g > -0.25 and by > 2.2: put(pick("block"), X(Vector3(m + 0.5, -0.62 + rr(-0.05, 0.05), z + 0.52), Vector3(0.12, -sl + rr(-0.1, 0.1), rr(-0.06, 0.06)), Vector3(ln * 0.52, 0.36, 0.5)), tone(0.92))
					if g > 0.15 and by > 2.6: put(pick("block"), X(Vector3(m - 0.2, -1.08, z + 0.86), Vector3(0.18, -sl + rr(-0.2, 0.2), rr(-0.1, 0.1)), Vector3(ln * 0.5, 0.34, 0.46)), tone(0.86))
			x += ln + 0.03
	# round the road's two ends, the player's plot and the enemy's bay
	for sx in [-1, 1]:
		var p := Vector2(sx * (_hl + 4.0), beside(sx * _hl, -1, 0.42)); var guard := 0
		while guard < 90 and not (p.y > 0 and absf(p.x) < _hl + 5.0 and p.y > _hw):
			guard += 1
			var g := Vector2(gone(p.x + 0.3, p.y) - gone(p.x - 0.3, p.y), gone(p.x, p.y + 0.3) - gone(p.x, p.y - 0.3)).normalized()
			p += g * (0.42 - gone(p.x, p.y)); var ln := rr(1.1, 1.8)
			if _r.randf() > 0.10: put(pick("block"), X(Vector3(p.x, rr(-0.14, -0.04), p.y), Vector3(0, atan2(g.x, g.y), rr(-0.07, 0.07)), Vector3(ln * 0.5, 0.36, 0.5)), tone())
			p += Vector2(-g.y, g.x) * sx * (ln + 0.05)
	# the arch the stream comes out of
	var z := beside(cross_x + 0.6, 1, 0.95); var ox := cross_x + 0.6
	for i in 9:
		var a := PI * (i + 0.5) / 9.0
		put("block%d" % (i % 3), X(Vector3(ox - cos(a) * 1.75, Y_NEAR - 0.05 + sin(a) * 1.55, z + 0.12), Vector3(0.05, 0, -(a - PI / 2) ), Vector3(0.36, 0.34, 0.58)), tone(1.04))
	for sx in [-1, 1]:
		for j in 3: put("block%d" % j, X(Vector3(ox + sx * (2.75 + (j % 2) * 0.3), -1.45 + j * 0.6, z + 0.05 + (2 - j) * 0.16), Vector3(0.08, rr(-0.08, 0.08), 0), Vector3(0.85, 0.36, 0.55)), tone())
	var hole := QuadMesh.new(); hole.size = Vector2(3.2, 1.7)
	var hm := StandardMaterial3D.new(); hm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; hm.albedo_color = Color("#1b1822")
	mesh_node(hole, hm, false, _made).position = Vector3(ox, Y_NEAR + 0.30, z - 0.12)

# big sculpted masses along every step of the land; past the lane's ends they follow the steps round until those run out
func _cliffs() -> void:
	var x := -_hl - 5.0
	while x < _hl + 5.0:
		var s := steps(x)
		for tier in 2: _crag(x, beside(x, -1, s[tier * 2]), 0.0, tier, s[tier * 2 + 1], 1.0)
		x += rr(1.7, 2.5)
	for sx in [-1, 1]:
		for tier in 2:
			var p := Vector2(sx * (_hl + 6.0), beside(sx * _hl, -1, steps(sx * (_hl + 6.0))[tier * 2]))
			for i in 40:
				var s := steps(p.x); var g := Vector2(gone(p.x + 0.5, p.y) - gone(p.x - 0.5, p.y), gone(p.x, p.y + 0.5) - gone(p.x, p.y - 0.5)).normalized()
				p += g * (s[tier * 2] - gone(p.x, p.y)); var k := 1.0 - _side(p.x, p.y)
				if k < 0.3 or absf(p.x) > _hl + 34.0: break
				_crag(p.x, p.y, atan2(-g.x, -g.y) , tier, s[tier * 2 + 1], k)
				p += Vector2(-g.y, g.x) * sx * rr(1.9, 2.8)
	# the near ledge
	x = -_hl - 14.0
	while x < _hl + 10.0:
		var s := steps(x); var zn := beside(x, 1, s[4]) if absf(x) < _hl + 5.5 else 0.0; var lb: float = clampf(0.95 + 1.5 * _n[3].get_noise_2d(x * 1.3, 90.0 + _seed % 1000), 0.35, 1.7)
		if absf(x) >= _hl + 5.5: zn = _hw; while zn < _hw + 24.0 and off(x, zn) < s[4]: zn += 0.6
		if zn < _hw + 16.0 and dry(x, zn) > 0.6 and lb > 0.5:
			var yl := high(x, zn + 1.3); var k := rr(0.9, 1.1)
			put(pick("cliff"), X(Vector3(x, yl + s[5] * 0.22 * k, zn - 0.05), Vector3(rr(-0.05, 0.1), rr(-0.4, 0.4), rr(-0.07, 0.07)), Vector3(rr(1.1, 1.5) * lb, s[5] * 0.88 * k * lerpf(1.0, lb, 0.15), rr(0.9, 1.2) * lb)), tone())
			if _r.randf() < 0.4: put(pick("pebble"), X(Vector3(x + rr(-1, 1), yl, zn + rr(1.3, 2.2)), Vector3(0, rr(0, 6), 0), Vector3.ONE * rr(0.4, 0.8)), tone(0.95))
		x += rr(1.7, 2.5)
	# two great shoulders hold the fall
	var f: Array = _stream[15]
	for sx in [-1, 1]:
		put("cliff%d" % (1 + sx), X(Vector3(f[0] + sx * (f[3] + 1.35), f[1] - 1.1, f[2] + 0.9), Vector3(0, rr(-0.4, 0.4), sx * 0.08), Vector3(1.35, 2.5, 1.3)), tone(1.02))
	for i in 4: put("rock%d" % (i % 3), X(Vector3(f[0] + [-2.7, -1.6, 2.3, 3.4][i], Y_FAR - 0.1, f[2] + [3.0, 4.6, 2.9, 4.4][i]), Vector3(0, rr(0, 6), 0), Vector3.ONE * [0.8, 0.45, 0.7, 0.5][i]), tone(0.95))

# one of them, at a step's edge; turn: which way its face looks (0: at the lane)
func _crag(x: float, z: float, turn: float, tier: int, rise: float, k0: float) -> void:
	if off(x, z) < 2.5 or dry(x, z + 0.4) < 0.7: return
	var out := Vector2(sin(turn), cos(turn)); var hgt := (rise + (0.95 if tier == 0 else 0.0)) * k0; var y0 := high(x + out.x * 1.4, z + out.y * 1.4)
	var big: float = clampf(1.0 + 1.1 * _n[3].get_noise_2d(x * 1.7, tier * 40.0 + _seed % 1000 + z * 0.4), 0.75, 1.6); var k := rr(0.86, 1.02) * lerpf(1.0, big, 0.35)
	put(pick("cliff"), X(Vector3(x, y0 + hgt * 0.47 * k, z), Vector3(rr(-0.08, 0.05), turn + rr(-0.5, 0.5), rr(-0.07, 0.07)), Vector3(rr(1.45, 1.9) * big, hgt * 0.56 * k, rr(1.05, 1.4) * big)), tone())
	if _r.randf() < 0.45: var o := out * rr(0.8, 1.3); put(pick("cliff"), X(Vector3(x + o.x + rr(-0.8, 0.8) * out.y, y0 + hgt * 0.16, z + o.y), Vector3(0, rr(0, 6), rr(-0.15, 0.15)), Vector3(rr(0.8, 1.3), hgt * rr(0.22, 0.36), rr(0.7, 1.0))), tone(0.95))
	if _r.randf() < 0.30: var o := out * rr(1.7, 2.6); put(pick("pebble"), X(Vector3(x + o.x, y0 - 0.1, z + o.y), Vector3(0, rr(0, 6), 0), Vector3.ONE * rr(0.35, 0.75)), tone())

const LEAFS := ["#4f7348", "#5f7d44", "#44685a", "#6d8344"]
const DRY := ["#a3713a", "#94603a", "#8c7a42", "#a88446"]
func leaf_col(x: float) -> Color:
	var e := smoothstep(4.0, 24.0, x * SOLO / _hl + rr(-8, 8)); var brown := _r.randf() < e * 0.9
	return Color((DRY if brown else LEAFS)[_r.randi() % 4]).lerp(Color("#8a7f45"), 0.0 if brown else e * 0.4)
func tree(x: float, z: float, s: float, group := "") -> void:
	put(pick("tree") + group, X(on_land(x, z, -0.1), Vector3(rr(-0.04, 0.04), rr(0, 6.28), rr(-0.04, 0.04)), Vector3(s, s * rr(0.9, 1.1), s)), leaf_col(x))
func shrub(x: float, z: float, s: float) -> void:
	put(pick("bush", 2), X(on_land(x, z, -0.1 * s), Vector3(0, rr(0, 6.28), 0), Vector3(s, s * rr(0.8, 1.05), s)), leaf_col(x).darkened(0.08))
var _used: Array[Vector3] = []                    # x, z and radius of what stands already
func room(x: float, z: float, rad: float) -> bool:
	if dry(x, z) < rad * 0.7: return false
	for u in _used: var a := u.x - x; var b := u.y - z; var c := u.z + rad; if a * a + b * b < c * c: return false
	return true

# the far side's woods: on the upper step, thick in the corners, open behind the ruin; more of them on a longer lane
func _woods() -> void:
	_used.clear(); _used.append(Vector3(arch_x, beside(arch_x, -1, 5.0), 3.4))
	var most := roundi(45 * _hl / SOLO); var t := 0; var got := 0
	while t < most * 14 and got < most:
		t += 1
		var x := rr(-_hl - 22, _hl + 20)
		if got < 9: x = rr(-_hl - 14, -_hl * 0.42)
		elif got < 17: x = rr(_hl * 0.62, _hl + 16)
		var s := steps(x); var d := rr(s[0] + 1.6, s[2] + 17.0)
		if got < 9: d = rr(4.2, s[0] - 1.0) if got % 3 == 0 else rr(s[0] + 1.5, s[2] - 1.6)
		elif got < 17: d = rr(s[0] + 1.5, s[2] + 1.0)
		if absf(d - s[2]) < 1.7: continue
		var u := x / _hl; var thick := maxf(smoothstep(0.35, 0.95, absf(u + 0.05)), smoothstep(s[2] + 4, s[2] + 9, d) * 0.8)
		if got >= 17 and d < s[2] and _r.randf() > thick * 0.5: continue
		var z := beside(x, -1, d); var sc := rr(0.85, 1.35)
		if off(x, z) < 4.0 or not room(x, z, 1.5 * sc): continue
		_used.append(Vector3(x, z, 1.35 * sc)); tree(x, z, sc); got += 1
	# a wide lane leaves room beside the player's base and the enemy's camp
	for i in roundi((_hw - 5.95) * 3.5):
		var sx := -1 if i % 2 else 1; var x := sx * (_hl + rr(8.0, 24.0)); var z := rr(-_hw, _hw - 2.0); var sc := rr(0.8, 1.25)
		if off(x, z) < 4.6 or not room(x, z, 1.4 * sc): continue
		_used.append(Vector3(x, z, 1.35 * sc)); if _r.randf() < 0.6: tree(x, z, sc)
		else: shrub(x, z, sc)
	# the horizon's, only seen from low down
	for i in 46:
		var x := rr(-_hl - 20, _hl + 95); var z := rr(-_hw - 95, -_hw - 36) if i % 3 else rr(-_hw - 50, 5.0)
		if off(x, z) > 32.0: var sc := rr(1.3, 2.3); tree(x, z, sc, "|far")
	# undergrowth along the feet and the lips of the cliffs
	for i in roundi(90 * _hl / SOLO):
		var x := rr(-_hl - 26, _hl + 26); var s := steps(x); var d: float = (s[0] + rr(0.9, 1.7)) if _r.randf() < 0.5 else (s[0] - rr(1.6, 2.6))
		if _r.randf() < 0.25: d = s[2] + rr(0.8, 1.6)
		if _n[1].get_noise_1d(x * 0.8 + 50) < -0.12: continue
		var z := beside(x, -1, d); var sc := rr(0.55, 1.15)
		if off(x, z) < 1.6 + sc or not room(x, z, 0.6 * sc): continue
		_used.append(Vector3(x, z, 0.5 * sc)); shrub(x, z, sc)

# the landmark on its terrace, with flat stones up to it from the road; on a longer lane broken pillars stand along the way too
func _ruin() -> void:
	var x := arch_x; var z := beside(x, -1, 5.0); var y := high(x, z)
	put("ruin", Transform3D(Basis(Vector3.UP, rr(0.10, 0.26)), Vector3(x, y - 0.1, z)))
	for j in 5:
		var qx := x - 1.2 + j * 0.28 + rr(-0.2, 0.2); var q := on_land(qx, beside(x, -1, 1.5 + j * 0.72))
		put("block%d" % (j % 3), X(q, Vector3(rr(-0.05, 0.05), rr(0, 6), 0), Vector3(rr(0.56, 0.78), 0.14, rr(0.46, 0.6))), tone(1.08))
	for q in [[-1.5, 5.0, 0.62], [1.1, 5.35, 0.5], [-2.35, 3.2, 0.5]]:       # ivy on its shoulders
		put("bush1", X(Vector3(x + q[0], y + q[1], z + 0.15), Vector3(0, rr(0, 6), 0), Vector3(q[2], q[2] * 0.8, q[2])), leaf_col(-20.0).darkened(0.1))
	for q in [[-2.9, 0.7, 0.9], [2.9, -0.9, 0.7], [-1.9, 0.9, 0.55]]: shrub(x + q[0], z + q[1], q[2])
	var px := -_hl + 7.0
	while _hl > SOLO + 1.0 and px < _hl - 4.0:
		if absf(px - arch_x) > 8.0 and absf(px - cross_x + 4.0) > 11.0:
			for i in 2: _pillar(px + i * 3.1, beside(px, -1, rr(2.7, 3.2)), [4, 2][i])
		px += rr(13.0, 17.0)

func _pillar(x: float, z: float, n: int) -> void:
	var at := on_land(x, z); if off(x, z) < 1.8 or not room(x, z, 1.2): return
	_used.append(Vector3(x, z, 1.0)); put(pick("block"), X(at + Vector3(0, 0.1, 0), Vector3.ZERO, Vector3(0.85, 0.32, 0.85)), tone(0.95))
	for i in n: put(pick("block"), X(at + Vector3(rr(-0.05, 0.05), 0.72 + i * 0.68, 0), Vector3(0, rr(-0.2, 0.2), 0), Vector3(0.56, 0.38, 0.56)), tone(1.05))
	put(pick("block"), X(at + Vector3(rr(0.9, 1.3), 0.12, rr(0.4, 0.9)), Vector3(rr(-0.2, 0.2), rr(0, 6), 0.3), Vector3(0.52, 0.36, 0.5)), tone())

# the foreground: boulders by the stream and on the rises, a great stump, a crooked fence, woods only in the corners
func _near_side() -> void:
	var groves := [[-_hl + 2.0, 8.0], [_hl - 1.0, 9.0]]
	if _hl > SOLO + 4.0: groves.append([cross_x - 17.0, 5.0]); groves.append([cross_x + 27.0, 5.0])
	for c in groves:                                    # trees frame the bottom corners, clear of the road
		var got := 0
		for t in 60:
			if got >= 9: break
			var x: float = c[0] + rr(-c[1], c[1]); var sc := rr(0.85, 1.2); var z := beside(x, 1, 11.0 + rr(-2.5, 7.0))
			if off(x, z) < 5.6 * sc + 1.8 or not room(x, z, 1.1 * sc): continue
			_used.append(Vector3(x, z, 1.3 * sc)); tree(x, z, sc); got += 1
	for i in roundi(26 * _hl / SOLO):
		var x := rr(-_hl - 12, _hl + 14); var z := beside(x, 1, rr(5.5, 16.0)); var sc := rr(0.5, 1.0)
		if absf(x) < _hl * 0.45 and _r.randf() < 0.6: continue
		if off(x, z) < 3.0 or not room(x, z, 0.7 * sc): continue
		_used.append(Vector3(x, z, 0.6 * sc)); shrub(x, z, sc)
	for i in roundi((_hw - 5.95) * 5.0):                  # a wide lane is seen from far off: the low ground beyond the ledge too
		var x := rr(-_hl - 24, _hl + 34); var z := _hw + rr(17.0, 20.0 + _hw * 1.6); var sc := rr(0.8, 1.3)
		if off(x, z) < 15.0 or not room(x, z, 1.5 * sc): continue
		_used.append(Vector3(x, z, 1.35 * sc)); if _r.randf() < 0.7: tree(x, z, sc)
		else: shrub(x, z, sc)
	# boulders in families: a big one, a middle one, small ones, where the stream turns and on the rises
	var homes := [[cross_x + 1.0, 8.4, 1.25], [cross_x + 13.0, 4.7, 0.85], [cross_x - 9.0, 6.2, 1.15], [_hl * 0.72, 8.5, 1.35], [-_hl * 0.86, 6.8, 1.0], [cross_x + 19.0, 15.0, 1.3]]
	var hx := -_hl + 4.0
	while _hl > SOLO + 1.0 and hx < _hl:
		if homes.all(func(q): return absf(q[0] - hx) > 7.0): homes.append([hx, rr(5.0, 8.5), rr(0.85, 1.3)])
		hx += 6.0
	for f in homes:
		var x: float = f[0] + rr(-1, 1); var z := beside(x, 1, f[1])
		if off(x, z) < 2.6: continue
		for k in 5:
			var sc: float = f[2] * [1.0, 0.62, 0.42, 0.3, 0.22][k]; var a: float = k * 2.1 + rr(0, 1); var o: float = 0.0 if k == 0 else f[2] * 1.25 + sc * 0.4
			var q := on_land(x + cos(a) * o, z + sin(a) * o * 0.8); put(pick("rock" if sc > 0.5 else "pebble"), X(q + Vector3(0, sc * 0.22, 0), Vector3(rr(-0.15, 0.15), rr(0, 6), 0), Vector3(1.1, rr(0.75, 0.95), 1.0) * sc), tone(0.97)); _used.append(Vector3(q.x, q.z, sc))
	# and round the lower pool
	var lx := cross_x + 12.6; var lz := beside(lx, 1, steps(lx)[4])
	for q in [[-3.6, 3.2, 0.9], [3.7, 4.6, 1.0], [3.0, 7.6, 0.6], [-3.4, 6.6, 0.55], [3.4, 1.6, 0.6]]:
		put(pick("rock"), X(Vector3(lx + 0.3 + q[0], Y_NEAR - 2.0, lz + q[1]), Vector3(0, rr(0, 6), 0), Vector3(1.15, 0.8, 1.0) * q[2]), tone(0.95))
	# stones to cross the stream on
	for i in 5:
		var s: Array = _stream[FALL2 - 14]; put("pebble%d" % (i % 3), X(Vector3(s[0] - 0.4 + rr(-0.25, 0.25) + i * 0.2, s[1] - 0.10, s[2] - 1.75 + i * 0.88), Vector3(0, rr(0, 6), 0), Vector3(0.42, 0.26, 0.38) * rr(0.9, 1.2)), tone(1.05))
	var sx: float = cross_x - rr(4.5, 6.0); var sz := beside(sx, 1, 7.6); _used.append(Vector3(sx, sz, 2.2))
	put("stump", X(on_land(sx, sz), Vector3(0.05, rr(0, 6), -0.06)))
	# crooked fences wander over the rises
	_fence(cross_x + 17.5, 6.6, 9.5, 7); _fence(-_hl + 4.0, 5.6, 7.0, 5)
	if _hl > SOLO + 4.0: _fence(cross_x - 24.0, 6.4, 8.0, 6)
	# thorns at the enemy's end
	for q in [[_hl - 7.0, 1, 4.4, 1.0], [_hl + 3.0, 1, 3.6, 1.25], [_hl - 1.0, 1, 8.0, 1.3], [_hl - 4.0, -1, 3.2, 0.9], [_hl + 6.0, -1, 5.0, 1.3], [_hl * 0.55, 1, 6.0, 0.8]]:
		var x: float = q[0] + rr(-1, 1); var z := beside(x, q[1], q[2])
		if off(x, z) > 1.7: put(pick("thorn", 2), X(on_land(x, z), Vector3(0, rr(0, 6), 0), Vector3.ONE * q[3]), tone())

func _fence(x: float, d: float, ln: float, n: int) -> void:      # from x on, d beside the road
	var last := Vector3.INF
	for i in n:
		var px := x + ln * i / (n - 1) + rr(-0.15, 0.15); var pz := beside(px, 1, d + i / float(n - 1)) + rr(-0.25, 0.25)
		if off(px, pz) < 2.5 or dry(px, pz) < 0.5: last = Vector3.INF; continue
		var g := on_land(px, pz)
		put("post", X(g, Vector3(rr(-0.14, 0.14), 0, rr(-0.18, 0.18)), Vector3(1, rr(1.15, 1.5), 1)), tone())
		if last != Vector3.INF and _r.randf() > 0.10:
			for y in [0.45, 0.92]:
				var a := last + Vector3(0, y + rr(-0.10, 0.10), 0); var b := g + Vector3(0, y + rr(-0.12, 0.10), 0); var w := b - a
				put("rail", X((a + b) * 0.5, Vector3(0, -atan2(w.z, w.x), 0)) * Transform3D(Basis(Vector3.BACK, atan2(w.y, Vector2(w.x, w.z).length())).scaled_local(Vector3(w.length() + 0.44, 1, 1)), Vector3.ZERO), tone())
		last = g

# ---------- both sides' colours, and the enemy's camp ----------
var _teamed: Array = []                            # [the banners or the tents, their numbers, how dark their cloth is]; a copy's custom colour is its cloth, the alpha its side
func _wear() -> void:
	for q in _teamed:
		var all: PackedFloat32Array = q[1]
		for i in range(16, all.size(), 20): var c := Color(teams[1 if all[i + 3] > 0.5 else 0]).darkened(q[2]); all[i] = c.r; all[i + 1] = c.g; all[i + 2] = c.b
		(q[0] as MultiMesh).buffer = all
func set_teams(cols: Array) -> void:
	if cols == teams: return
	teams = cols.duplicate()
	for tw in towers: if tw: tw.T.main = teams[tw.i]; tw.refresh()
	_wear()

func _camp() -> void:
	for i in 2:
		for sz in [-1, 1]:
			var x := (half_len() - 3.4) * (i * 2 - 1); put("banner", X(Vector3(x, 0, beside(x, sz, 0.55)), Vector3(0, 0.30 if sz < 0 else 0.22, 0)), Color(0, 0, 0, i))
	var c := _bay.get_center(); var more := (_bay.size.y - 13.0) * 0.5
	put("tent", X(Vector3(_hl + 8.6, 0, -3.6), Vector3(0, 0.4, 0), Vector3.ONE * 1.12), Color(0, 0, 0, 1)); put("tent", X(Vector3(_hl + 10.6, 0, 2.0), Vector3(0, 1.3, 0), Vector3.ONE * 0.95), Color(0, 0, 0, 1))
	if more > 2.0: put("tent", X(Vector3(_hl + 11.6, 0, -4.6 - more), Vector3(0, 0.9, 0)), Color(0, 0, 0, 1))
	# a palisade of leaning stakes behind them
	var a := -2.4
	while a < 1.5:
		var d := Vector2(cos(a * 0.9), sin(a * 0.9)); var q := Vector2(_hl + 8.5, c.y) + d * Vector2(7.4, 6.4 + more); a += 0.115 / (1.0 + more * 0.08)
		if gone(q.x, q.y) > 0.8 or q.x < _hl + 3.0: continue
		put("stake", X(Vector3(q.x, 0, q.y), Vector3(d.y * 0.16, rr(0, 6) * 0.0, -d.x * 0.16 + rr(-0.05, 0.05)), Vector3(1, rr(0.8, 1.16), 1)), tone(rr(0.86, 1.14)))
	# the fire: a ring of stones, crossed logs
	var f := Vector3(_hl + 6.2, 0, 1.2)
	for i in 8: put("pebble%d" % (i % 3), X(f + Vector3(cos(i * TAU / 8) * 0.8, 0.08, sin(i * TAU / 8) * 0.8), Vector3(0, rr(0, 6), 0), Vector3.ONE * rr(0.2, 0.28)), tone(0.8))
	put("logs", X(f))
	_fire = Node3D.new(); _fire.position = f + Vector3(0, 0.1, 0); _fire.add_to_group("off_map"); _made.add_child(_fire)
	for i in 3: mesh_node(shape("flame", here), mat("flame"), false, _fire).position = Vector3((i - 1) * 0.24, 0.12, (i % 2) * 0.14)
	var lt := OmniLight3D.new(); lt.light_color = Color("#ff9a4a"); lt.omni_range = 6.0; lt.light_energy = 1.4; lt.position = Vector3(0, 1.0, 0); _fire.add_child(lt)
	smokers.append({"pos": to_world(f + Vector3(0, 1.2, 0)), "t": 0.2})
	_light_fire()

# the view makes the fires in `flames` flicker: with Calm effects ours is not one of them
var _fire: Node3D
func _light_fire() -> void:
	flames.clear(); if _fire and not calm: flames.append(_fire)

# grass where it frames things: on the lip of the road, round the feet of rocks and trees, in drifts over the banks; reeds by the water, flowers in patches
func _grasses() -> void:
	for side in [-1, 1]:
		var x := -_hl - 3.0
		while x < _hl + 2.0:
			x += rr(0.16, 0.55)
			if _n[3].get_noise_2d(x * 0.7, side * 31.0) < -0.15: continue
			_tuft(x, beside(x, side, rr(0.75, 1.5)), 0.6, 0.55, 0.95)
	for t in roundi(2600 * _hl / SOLO):
		var x := rr(-_hl - 16, _hl + 16); var z := rr(1.0, 14.0); z = -_hw - z if _r.randf() < 0.4 else _hw + z * 1.4
		if _n[1].get_noise_2d(x * 1.6 + 70, z * 1.6) < 0.10: continue
		_tuft(x, z, 1.2, 0.6, 1.15)
	for u in _used:
		if absf(u.y) > _hw + 18: continue
		for k in 3: var a := rr(0, TAU); _tuft(u.x + cos(a) * u.z * 0.95, u.y + sin(a) * u.z * 0.95, 1.0, 0.7, 1.2)
	# reeds in stands at the bends
	for i in range(16, _stream.size() - 10):
		var s: Array = _stream[i]
		if off(s[0], s[2]) < 1.8 or _n[3].get_noise_1d(i * 3.0 + _seed % 1000) < 0.05: continue
		var b: Array = _stream[i + 1]; var d := Vector2(b[0] - s[0], b[2] - s[2]).normalized()
		for k in 5:
			var o: Vector2 = Vector2(-d.y, d.x) * (1 if _r.randf() < 0.6 else -1) * (s[3] + rr(0.1, 0.8)) + d * rr(-0.7, 0.7); var x: float = s[0] + o.x; var z: float = s[2] + o.y
			if off(x, z) > 1.6: put("reed", X(on_land(x, z, -0.1), Vector3(0, rr(0, 6), 0), Vector3.ONE * rr(0.8, 1.25)), Color(rr(0.4, 0.8), 0.75, 1))
	# flowers: small pale drifts
	for f in roundi(11 * _hl / SOLO):
		var x := rr(-_hl - 4, _hl * 0.6); var side := 1 if _r.randf() < 0.6 else -1; var z := beside(x, side, rr(1.9, 5.0) if side < 0 else rr(2.2, 11.0)); var col := Color(["#ddcfa8", "#d8b355", "#c795a4"][_r.randi() % 3])
		for i in 11:
			var q := Vector2(x + rr(-1.5, 1.5), z + rr(-0.9, 0.9))
			if off(q.x, q.y) > 1.2 and dry(q.x, q.y) > 0.5: put("flower", X(on_land(q.x, q.y), Vector3(rr(-0.2, 0.2), rr(0, 6), rr(-0.2, 0.2)), Vector3.ONE * rr(0.55, 0.9)), col)

func _tuft(x: float, z: float, clear: float, a: float, b: float) -> void:
	if off(x, z) < clear or dry(x, z) < 0.4: return
	put("tuft0" if _r.randf() < 0.5 else "tuft1", Transform3D(Basis(Vector3.UP, rr(0, 6)).scaled_local(Vector3.ONE * rr(a, b)), on_land(x, z, -0.06)), Color(rr(0.25, 0.8), 0, 1))

# what hangs in the air beside the lane, never over it: a few shafts of light among the far trees, drifting leaves and motes
func _air() -> void:
	var v := PackedVector3Array(); var uv := PackedVector2Array(); var ind := PackedInt32Array(); var n := PackedVector3Array(); var c := PackedColorArray(); var sun := SUN.normalized()
	for q in [[-0.80, 5.5, 2.4], [-0.66, 6.0, 1.3], [-0.36, 6.5, 2.0], [0.10, 7.0, 1.5]]:
		var foot := on_land(q[0] * _hl, beside(q[0] * _hl, -1, q[1])); var o := v.size(); var w := Vector3(q[2], 0, 0.3)
		v.append_array([foot - w * 1.25, foot + w * 1.25, foot + sun * 17.0 + w * 0.7, foot + sun * 17.0 - w * 0.7]); uv.append_array([Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)]); ind.append_array([o, o + 1, o + 2, o, o + 2, o + 3])
		for i in 4: n.append(Vector3.UP); c.append(Color.WHITE)
	mesh_node(_floor_mesh4(v, n, uv, c, ind), mat("shaft"), false, _made).add_to_group("off_map")
	var b := PackedFloat32Array(); var many := roundi(90 * _hl / SOLO)
	for i in many:
		var x := rr(-_hl - 6, _hl + 8); var side := 1 if _r.randf() < 0.6 else -1; var p := on_land(x, beside(x, side, rr(3.0, 11.0)), 0.3)
		var leaf := _r.randf() < 0.25 + 0.6 * smoothstep(0.0, _hl, x); var s := rr(0.16, 0.26) if leaf else rr(0.05, 0.085); var k := Color(DRY[_r.randi() % 4] if leaf else "#f0dfa8")
		b.append_array([s, 0, 0, p.x, 0, s, 0, p.y, 0, 0, s, p.z, 1, 1, 1, 1, k.r, k.g, k.b, _r.randf()])
	var qd := QuadMesh.new(); qd.size = Vector2(1.0, 0.62)
	_copies(qd, mat("drift"), b).add_to_group("off_map")
