# Grim Steel: an old paved road sinking into the mud after days of rain, under broken cloud and a low cold sun.
# The ground is one mesh and one shader; what stands on it comes from pieces.res (made by bake.gd), dealt out from the enemy's seed.
# Lengths along the lane are given as on solo's, 26.75 from its middle to a tower, and stretched by _k; W is how much wider the lane is.
extends "res://godot/battle/lands/land.gd"

const WATER := -0.42
const TO_SUN := Vector3(-0.66, 0.60, -0.52)       # the far left, low
const NO_SHADOW := ["peb", "spear", "sword", "shield"]
var _n1 := FastNoiseLite.new()
var _n2 := FastNoiseLite.new()
var _mats := {}
var _nodes: Array = []
var _haze: Array = []        # what must not lie over the minimap
var _fires: Array = []
var _r: Callable
var _sd := 0
var _k := 1.0
var W := 0.0
var _dry := 0.0              # a wide lane shows more of the fields: fewer of them stand under water
var _pond := Vector4()       # the flooded hollow on the near side: middle, half sizes
var _trail := Vector2()      # the cart track: x where it meets the road, a phase
var _burn := Vector2()       # half the scorched strip
var _flat := RenderingServer.get_current_rendering_method() == "gl_compatibility"      # it draws the same light darker

# ---------- light ----------
func style_world(env: Environment, sun: DirectionalLight3D) -> void:
	var sky := Sky.new(); sky.sky_material = shader_mat("sky.gdshader", {"noise": png("noise.png")}); sky.radiance_size = Sky.RADIANCE_SIZE_128
	sky.process_mode = Sky.PROCESS_MODE_QUALITY
	env.sky = sky            # seen only in what is wet
	env.background_color = Color("#77838e")
	env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("#c9d6e6"); env.ambient_light_energy = 0.62
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC; env.tonemap_exposure = 1.0; env.tonemap_white = 1.7
	env.ssao_enabled = true; env.ssao_radius = 1.5; env.ssao_intensity = 2.0; env.ssao_power = 1.6
	env.glow_intensity = 0.5; env.glow_bloom = 0.02; env.glow_hdr_threshold = 1.0
	env.adjustment_saturation = 1.24; env.adjustment_contrast = 1.12
	env.fog_mode = Environment.FOG_MODE_DEPTH; env.fog_sun_scatter = 0.0
	if _flat: env.ambient_light_energy = 0.42
	sun.light_color = Color("#ffe3c0"); sun.light_energy = 1.1 if _flat else 1.55
	sun.shadow_opacity = 0.80; sun.shadow_blur = 1.6
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	sun.directional_shadow_max_distance = 100.0
	sun.look_at_from_position(TO_SUN * 20.0, Vector3.ZERO)

func chasm_look() -> Dictionary: return {"rock": Color("#6e665c"), "dark": Color("#14161a"), "ember": Color("#ff8a3c"), "glow": 0.4}

func style_fog(env: Environment, thick: bool) -> void:
	env.fog_light_color = Color("#a3adb5") if thick else Color("#7d8a96")
	env.background_color = env.fog_light_color
	env.fog_depth_begin = 34.0 if thick else 66.0
	env.fog_depth_end = 150.0 if thick else 190.0
	env.fog_density = 1.0
	_mat("mist").set_shader_parameter("thick", 1.7 if thick else 1.0)

# the shadow map follows the zoom, so close up its edges stay sharp
func tick(_dt: float) -> void:
	if view and view.camera and view.sun:
		var d: float = view.camera.position.y / sin(deg_to_rad(38.0)) * 1.55
		view.sun.directional_shadow_max_distance = clampf(d, 34.0, 130.0 * maxf(1.0, view.camera.far_out) * view.camera.further())

func set_calm(on: bool) -> void:
	calm = on
	for m in _mats.values(): m.set_shader_parameter("still", 1.0 if on else 0.0)
	flames = [] if on else _fires.duplicate()       # battle_view.gd flickers what is in it

# both sides' cloth is dyed by the shaders, so nothing is laid again for it
func set_teams(cols: Array) -> void:
	var s := _seed; _seed = -1
	super.set_teams(cols)
	_seed = s; _dye()
func _dye() -> void:
	for k in ["props", "cloth"]:
		if _mats.has(k): for i in 2: var c := Color(teams[i]).srgb_to_linear(); _mats[k].set_shader_parameter("dye%d" % i, Vector3(c.r, c.g, c.b))

func court(m: ShaderMaterial) -> void:              # the base's floor lies in the same wet, cold light
	m.set_shader_parameter("tone", Vector3(0.96, 0.95, 0.92)); m.set_shader_parameter("wild_tone", Vector3(0.96, 0.82, 0.74)); m.set_shader_parameter("lit", 0.62)

func map_light(env: Environment) -> void:
	env.ambient_light_color = Color("#e6e4dc"); env.ambient_light_energy *= 1.3 if _flat else 1.9
	env.background_color = Color("#3b3226")
func map_parts() -> Array: return super.map_parts().filter(func(n): return n.visible and not n in _haze)

# ---------- materials ----------
func _mat(k: String) -> ShaderMaterial:
	if _mats.has(k): return _mats[k]
	var m := shader_mat(k + ".gdshader", {"noise": png("noise.png"), "still": 1.0 if calm else 0.0})
	match k:
		"land": for t in ["cobble", "yard", "mud", "turf"]: m.set_shader_parameter(t, png(t + ".png"))
		"props", "cloth": m.set_shader_parameter("layers", _layers())
		"cards": m.set_shader_parameter("tex", png("cards.png"))
		"char": m.set_shader_parameter("cobble", png("cobble.png")); m.render_priority = -7
		"mist": m.render_priority = 2
		"water": m.render_priority = -9
	_mats[k] = m
	if k in ["props", "cloth"]: _dye()
	return m

# the eight prop paintings, an array of layers. layers.png.import makes it one; the bare file (LAND_RAW) is cut up here
static var _lay: TextureLayered
func _layers() -> TextureLayered:
	if _lay: return _lay
	var p := here + "layers.png"
	if not plain and ResourceLoader.exists(p):
		var t = load(p)
		if t is TextureLayered: _lay = t; return t
	var img := png("layers.png").get_image(); var cut: Array[Image] = []
	if img.is_compressed(): img.decompress()
	img.clear_mipmaps()
	for i in 8:
		var g := img.get_region(Rect2i(i % 4 * 512, i / 4 * 512, 512, 512)); g.generate_mipmaps(); cut.append(g)
	var a := Texture2DArray.new(); a.create_from_images(cut); _lay = a
	return a

static var _pieces := {}
func piece(name_: String) -> Mesh:
	if _pieces.is_empty():
		var lib: MeshLibrary = ResourceLoader.load(here + "pieces.res", "", ResourceLoader.CACHE_MODE_IGNORE if raw else ResourceLoader.CACHE_MODE_REUSE)
		for i in lib.get_item_list(): _pieces[lib.get_item_name(i)] = lib.get_item_mesh(i)
	return _pieces.get(name_)

# ---------- the land ----------
func _build_ground() -> void:
	_n1.frequency = 0.038; _n1.fractal_octaves = 2; _n1.seed = 5
	_n2.frequency = 0.14; _n2.fractal_octaves = 3; _n2.seed = 9
	road = MeshInstance3D.new(); road.name = "Road"; add_child(road)
	road.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
func _build_road() -> void: _seed = -1          # laid with the land, in build_scenery
func set_base_box(r: Rect2) -> void: base_box = r; _seed = -1

# the first field's wandering edge, in this frame: it narrows past both towers
func edge(x: float, side: int) -> float:
	var wx := clampf(x, 0.8 - half_len(), half_len() - 0.8); var e := super.edge(wx * 26.0 / half_len(), side)
	return e if absf(x) <= half_len() else e * (1.0 - smoothstep(0.8, 6.0, absf(x) - half_len()) * (0.30 + 0.35 * (_n2.get_noise_2d(x * 1.3, side * 40.0) * 0.5 + 0.5)))

func set_scorch(half: float) -> void:
	if _scorch: _scorch.queue_free(); _scorch = null
	_burn = Vector2(half * L.SX, half_wide() + 0.7) if half > 0 else Vector2.ZERO
	_mat("land").set_shader_parameter("burn", _burn)
	if half <= 0: return
	var pm := PlaneMesh.new(); pm.size = (_burn + Vector2(1.6, 0.6)) * 2.0
	_mat("char").set_shader_parameter("half_size", _burn)
	_scorch = mesh_node(pm, _mat("char")); _scorch.name = "Scorched"; _scorch.position.y = 0.03

static func ss(a: float, b: float, x: float) -> float: return smoothstep(a, b, x)
static func bell(x: float) -> float: return exp(-x * x)

# the height of the ground a distance d outside the floor they fight on: a sunk ditch, a bank, rolling fields, a ridge at the back.
# c: how deep the ditch is here
func _shape(x: float, z: float, d: float, c: float) -> float:
	var a := _n1.get_noise_2d(x + _sd, z); var b := _n2.get_noise_2d(x, z + _sd); var out := absf(z) - W
	var h := (0.30 + _dry + a * 1.5) * ss(2.5, 8.0, d) + b * 0.42 * ss(0.4, 3.0, d)
	h -= c * bell((d - 1.95 - a * 0.5) / 0.95)
	h += 0.34 * bell((d - 4.0) / 1.1)
	if z < 0: h += 4.6 * ss(10.0, 30.0, out + minf(x / _k, 40.0) * 0.20)
	else:
		h -= 0.5 * (ss(6.0, 16.0, d) - ss(17.0, 30.0, d))
		h -= 1.5 * bell((x - _pond.x) / _pond.z) * bell((z - _pond.y - b * 2.0) / _pond.w) * ss(1.0, 4.0, d)
		h = lerpf(h, -0.05 + a * 0.4, bell(trail_off(x, z) / 2.0) * 0.92)
	return h * ss(0.12, 1.1, d)
func _ditch(x: float, side: float) -> float:
	return lerpf(0.30, 1.25, ss(-0.35, 0.30, _n1.get_noise_2d(x * 1.7 + 90.0 * side + _sd, 40.0))) * lerpf(1.0, 0.25, ss(half_len() - 1.0, half_len() + 5.0, absf(x)))
func trail_off(x: float, z: float) -> float: return 99.0 if z < half_wide() else x - _trail.x - (z - half_wide()) * 0.62 - 1.2 * sin(z * 0.25 + _trail.y)

# the grid: even steps where things stand, wider and wider beyond
var _xs := PackedFloat32Array(); var _zs := PackedFloat32Array(); var _hs := PackedFloat32Array(); var _ds := PackedFloat32Array()
var _ix := 0; var _iz := 0; var _nx := 0; var _nz := 0; var _step := 0.7; var _nfx := 0; var _nfz := 0      # where the even part begins, its size
func _axis(far: float, from: float, n: int) -> PackedFloat32Array:
	var up := PackedFloat32Array(); var s := _step; var x := 0.0
	while x < far: s *= 1.25; x += s; up.append(x)
	var out := PackedFloat32Array()
	for i in range(up.size() - 1, -1, -1): out.append(from - up[i])
	for i in n + 1: out.append(from + i * _step)
	for u in up: out.append(from + n * _step + u)
	return out
# the ground as it is drawn
func land_h(x: float, z: float) -> float:
	var u := (x - _xs[_ix]) / _step; var w := (z - _zs[_iz]) / _step
	if u < 0 or w < 0 or u >= _nfx or w >= _nfz:
		var d := outside(x, z); return 0.0 if d <= 0.12 else _shape(x, z, d, _ditch(x, signf(z)))
	var i := int(u); var j := int(w); u -= i; w -= j; var a := (_iz + j) * _nx + _ix + i
	return lerpf(lerpf(_hs[a], _hs[a + 1], u), lerpf(_hs[a + _nx], _hs[a + _nx + 1], u), w)

static var _tris := {}        # the grid's triangles, the same for every battle of a size
func _build_land() -> void:
	var hw := half_wide(); var hl := half_len()
	_step = 0.7 * _k
	_nfx = ceili((hl * 2 + 34.0 * _k) / _step); _nfz = ceili((hw * 2 + 30.0) / _step)
	_xs = _axis(150.0, -hl - 19.0 * _k, _nfx); _zs = _axis(130.0, -hw - 10.0, _nfz)
	_nx = _xs.size(); _nz = _zs.size(); _ix = (_nx - _nfx - 1) / 2; _iz = (_nz - _nfz - 1) / 2
	var nx := _nx; var nz := _nz
	_hs.resize(nx * nz); _ds.resize(nx * nz); _hs.fill(0.0)
	var e := [PackedFloat32Array(), PackedFloat32Array()]; var dit := [PackedFloat32Array(), PackedFloat32Array()]; var ends := PackedFloat32Array()
	for x in _xs:
		for q in 2: e[q].append(edge(clampf(x, -hl - 6.0, hl + 6.0), q * 2 - 1)); dit[q].append(_ditch(x, q * 2 - 1.0))
		ends.append(absf(x) - hl - 6.0)
	var has := base_box.has_area(); var bc := base_box.get_center(); var bh := base_box.size / 2.0 + Vector2.ONE
	for j in nz:
		var z := _zs[j]; var az := absf(z); var q := 0 if z < 0 else 1; var ee: PackedFloat32Array = e[q]; var di: PackedFloat32Array = dit[q]; var bz := maxf(absf(z - bc.y) - bh.y, 0.0); var o := j * nx
		for i in nx:
			var d := maxf(az - ee[i], ends[i]); var x := _xs[i]
			if has and x < -hl and d > 0.0: d = minf(d, Vector2(maxf(absf(x - bc.x) - bh.x, 0.0), bz).length())
			_ds[o + i] = d
			if d > 0.12: _hs[o + i] = _shape(x, z, d, di[i])
	var v := PackedVector3Array(); var n := PackedVector3Array(); var uv := PackedVector2Array(); var uv2 := PackedVector2Array()
	v.resize(nx * nz); n.resize(nx * nz); uv.resize(nx * nz); uv2.resize(nx * nz)
	for j in nz:
		var j0 := maxi(j - 1, 0) * nx; var j1 := mini(j + 1, nz - 1) * nx; var z := _zs[j]; var dz := 1.0 / (_zs[mini(j + 1, nz - 1)] - _zs[maxi(j - 1, 0)]); var o := j * nx
		for i in nx:
			var k := o + i; var i0 := maxi(i - 1, 0); var i1 := mini(i + 1, nx - 1); var x := _xs[i]
			v[k] = Vector3(x, _hs[k], z); uv[k] = Vector2(x, z); uv2[k] = Vector2(_ds[k], 0)
			n[k] = Vector3((_hs[o + i0] - _hs[o + i1]) / (_xs[i1] - _xs[i0]), 1.0, (_hs[j0 + i] - _hs[j1 + i]) * dz).normalized()
	var key := Vector2i(nx, nz)
	if not _tris.has(key):
		var ind := PackedInt32Array(); ind.resize((nx - 1) * (nz - 1) * 6); var t := 0
		for j in nz - 1:
			for i in nx - 1:
				var a := j * nx + i
				ind[t] = a; ind[t + 1] = a + 1; ind[t + 2] = a + nx; ind[t + 3] = a + 1; ind[t + 4] = a + nx + 1; ind[t + 5] = a + nx; t += 6
		_tris.clear(); _tris[key] = ind
	road.mesh = _grid(v, n, uv, uv2, _tris[key])
	var m := _mat("land"); road.material_override = m
	m.set_shader_parameter("walk", Vector2(hl, hw)); m.set_shader_parameter("water", WATER)
	m.set_shader_parameter("base", Vector4(bc.x, bc.y, base_box.size.x / 2, base_box.size.y / 2) if has else Vector4(-999, 0, 1, 1))
	m.set_shader_parameter("shift", Vector2(fposmod(_sd * 0.137, 1.0), fposmod(_sd * 0.311, 1.0)))
	m.set_shader_parameter("trail", Vector4(_trail.x, hw, 0.62, _trail.y))
	_build_water(); _build_mist()

# a flat sheet over every square that dips below the water
func _build_water() -> void:
	var v := PackedVector3Array(); var uv := PackedVector2Array(); var uv2 := PackedVector2Array(); var ind := PackedInt32Array(); var at := {}
	var deep := PackedInt32Array()
	for k in _hs.size(): if _hs[k] < WATER: deep.append(k)
	var seen := {}
	for k in deep:
		for a in [k, k - 1, k - _nx, k - _nx - 1]:
			if seen.has(a) or a < 0 or a % _nx == _nx - 1 or a / _nx >= _nz - 1: continue
			seen[a] = true; var q := [a, a + 1, a + _nx, a + _nx + 1]
			for g in q: if not at.has(g): at[g] = v.size(); v.append(Vector3(_xs[g % _nx], WATER, _zs[g / _nx])); uv.append(Vector2(_xs[g % _nx], _zs[g / _nx])); uv2.append(Vector2(WATER - _hs[g], 0))
			ind.append_array([at[q[0]], at[q[1]], at[q[2]], at[q[1]], at[q[3]], at[q[2]]])
	if ind.is_empty(): return
	var n := PackedVector3Array(); n.resize(v.size()); n.fill(Vector3.UP)
	_nodes.append(mesh_node(_grid(v, n, uv, uv2, ind), _mat("water")))

static func _grid(v, n, uv, uv2, ind) -> ArrayMesh:
	var arr := []; arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = v; arr[Mesh.ARRAY_NORMAL] = n; arr[Mesh.ARRAY_TEX_UV] = uv; arr[Mesh.ARRAY_TEX_UV2] = uv2; arr[Mesh.ARRAY_INDEX] = ind
	var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr); return m

# one thin sheet of mist, thick only over low ground and before the wood at the back; never over the road
func _build_mist() -> void:
	var v := PackedVector3Array(); var n := PackedVector3Array(); var uv := PackedVector2Array(); var uv2 := PackedVector2Array(); var ind := PackedInt32Array(); var A := PackedFloat32Array()
	var st := 3; var nx := _nfx / st; var nz := _nfz / st
	for j in nz + 1:
		for i in nx + 1:
			var k := (_iz + j * st) * _nx + _ix + i * st; var x := _xs[_ix + i * st]; var z := _zs[_iz + j * st]; var d := _ds[k]; var h := _hs[k]
			var a := ss(1.5, 5.0, d) * ss(0.2, -0.7, h) * 0.03 if z > 0 else ss(3.5, 11.0, d) * (0.03 + 0.48 * bell((-z - W + x / _k * 0.20 - 21.0) / 6.0))
			a *= minf(1.0, minf(minf(i, nx - i), minf(j, nz - j)) / 5.0)
			A.append(a); v.append(Vector3(x, h + 0.9 + 0.8 * ss(-9.0, -17.0, z + W), z)); n.append(Vector3.UP); uv.append(Vector2(x, z)); uv2.append(Vector2(a, 0))
	for j in nz:
		for i in nx:
			var a := j * (nx + 1) + i
			if A[a] + A[a + 1] + A[a + nx + 1] + A[a + nx + 2] > 0.02: ind.append_array([a, a + 1, a + nx + 1, a + 1, a + nx + 2, a + nx + 1])
	if ind.size(): _haze.append(mesh_node(_grid(v, n, uv, uv2, ind), _mat("mist")))

# ---------- putting things down ----------
var _put := {}               # piece -> [where each one goes, whose each is]
func rr(a: float, b: float) -> float: return lerpf(a, b, _r.call())
func put_x(name_: String, x: Transform3D, side := 0) -> void:
	if not _put.has(name_): _put[name_] = [[], []]
	_put[name_][0].append(x); _put[name_][1].append(side)
func put(name_: String, x: float, z: float, ry := 0.0, s := 1.0, tilt := Vector2.ZERO, sink := 0.0, side := 0, low := -9.0) -> void:
	var b := Basis.from_euler(Vector3(tilt.x, 0, tilt.y)) * Basis(Vector3.UP, ry)
	put_x(name_, Transform3D(b.scaled(Vector3.ONE * s), Vector3(x, maxf(land_h(x, z), low) - sink, z)), side)
func one_of(name_: String, n: int) -> String: return name_ + str(int(_r.call() * n) % n)
func _edge_near(x: float, r: float, side: int) -> float: return maxf(edge(x, side), maxf(edge(x - r, side), edge(x + r, side)))
func _busy(x: float, z: float, rad: float) -> bool:
	if outside(x, z) < rad * 0.5: return true
	return z > 0 and Vector2((x - _pond.x) / (_pond.z + rad), (z - _pond.y) / (_pond.w + rad)).length() < 1.0

func _lay_down() -> void:
	for k in _put:
		for part in ["", "+cloth", "+cards", "+shade"]:
			var m := piece(k + part)
			if m == null: continue
			var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = 1 in _put[k][1]; mm.use_colors = mm.use_custom_data; mm.mesh = m
			var at: Array = _put[k][0]; mm.instance_count = at.size()
			for i in at.size():
				mm.set_instance_transform(i, at[i])
				if mm.use_custom_data: mm.set_instance_custom_data(i, Color(_put[k][1][i], 0, 0)); mm.set_instance_color(i, Color.WHITE)      # without it Compatibility draws them black
			var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.material_override = _mat({"": "props", "+shade": "props"}.get(part, part.substr(1)))
			var no: bool = part == "+cards" or k.rstrip("0123456789_team") in NO_SHADOW
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY if part == "+shade" else (GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if no else GeometryInstance3D.SHADOW_CASTING_SETTING_ON)
			add_child(mi); _nodes.append(mi)
	_put.clear()

# ---------- laying it all out ----------
func build_scenery(seed_value: int) -> void:
	if seed_value == _seed: return
	_seed = seed_value
	for q in _nodes + _haze: if is_instance_valid(q): q.queue_free()
	_nodes.clear(); _haze.clear(); _fires.clear(); flames.clear(); smokers.clear(); _put.clear()
	_r = Kit.rng((seed_value * 2654435761) & 0xFFFFFFFF if seed_value else 7)
	_sd = int(rr(0, 900))
	var hw := half_wide(); var hl := half_len(); W = hw - 5.95; _k = hl / 26.75; _dry = 0.24 * minf(1.0, W / 10.0)
	_pond = Vector4(rr(1.0, 4.0) * _k, hw + 11.0 + rr(-0.5, 0.8), rr(8.5, 10.5) * _k, 3.2 * _k)
	_trail = Vector2(rr(9.0, 11.0) * _k, rr(0, 6))
	_build_land()
	_road_edges(); _fields(hw); _woods(hw); _camp(hl); _litter(hl)
	_lay_down(); _grasses()
	set_calm(calm)

func _road_edges() -> void:
	for side in [-1, 1]:
		var x := -half_len() - 4.0
		while x < half_len() + 4.0:
			if _r.call() < 0.80:
				var z: float = side * (edge(x, side) + 0.22)
				if outside(x, z) > -0.3:
					if _r.call() < 0.20: put(one_of("kerb", 4), x, z + side * rr(0.5, 1.5), rr(0, 3), 1.0, Vector2(rr(-0.4, 0.4), rr(-0.4, 0.4)), 0.02)
					else:
						var slope := atan2(side * (edge(x + 0.5, side) - edge(x - 0.5, side)), 1.0)
						put_x(one_of("kerb", 4), Transform3D(Basis.from_euler(Vector3(rr(-0.08, 0.16) * side, -slope + rr(-0.10, 0.10), rr(-0.06, 0.06))), Vector3(x, -0.10 + rr(-0.05, 0.04), z)))
			x += 1.02

func _fields(hw: float) -> void:
	var hl := half_len()
	# the landmark: the burnt farmhouse up on the far left third, behind a yard wall; the fallen watchtower on the enemy's palisade
	var hx := rr(-16.0, -10.0) * _k; var hz := -hw - 11.0
	put("house", hx, hz, rr(-0.35, 0.05), 1.0, Vector2.ZERO, 0.25)
	_smoke(Vector3(hx + 1.0, land_h(hx, hz) + 1.0, hz))
	_line("wall", hx + 5.5, hz + 4.6, hx + 15.0, hz + 3.0, 2.9, 0)
	var tx := rr(12.0, 16.0) * _k; var tz := -hw - 7.8
	put("tower", tx, tz, rr(-0.4, 0.4), 1.0, Vector2.ZERO, 0.1)
	_smoke(Vector3(tx + 2.0, 0.6, tz - 1.0))
	if _k > 1.15:                                      # a longer road passes the farm's barn too
		put("house", rr(1.0, 3.0), -hw - 12.5, PI + rr(-0.3, 0.1), 0.82, Vector2.ZERO, 0.4)
		_line("wall", -hl - 2.0, -hw - 7.0, hx - 6.0, -hw - 9.0, 2.9, 1)
	# the palisade: from the watchtower to the enemy's camp, gapped, some logs fallen
	var x := tx + 4.0
	while x < hl + 6.0:
		var z := tz - 0.4 - (x - tx) * 0.03 + sin(x * 0.4) * 0.3; var gap := _n2.get_noise_1d(x * 1.1 + _sd) > 0.22
		if not gap: put(one_of("stake", 3), x, z, rr(0, 6), rr(0.85, 1.05), Vector2(rr(-0.10, 0.10), rr(-0.07, 0.07)))
		elif _r.call() < 0.5: put(one_of("stake", 3), x, z + rr(0.2, 1.6), rr(0, 6), 0.9, Vector2(PI / 2 - rr(0.0, 0.15), rr(-0.6, 0.6)), -0.12)
		x += 0.36
	# sharpened stakes set against you: far bank and near bank, thicker toward the enemy
	var stakes := [[-3.0, -1], [2.0, -1], [8.0, -1], [19.0, -1], [15.0, 1], [20.0, 1], [-14.0, 1]]
	if _k > 1.15: stakes.append_array([[-9.0, -1], [23.0, -1], [6.0, 1], [-6.0, 1]])
	for c in stakes:
		var cx: float = c[0] * _k + rr(-1, 1); var sd: int = c[1]; put(one_of("cheval", 3), cx, sd * (_edge_near(cx, 1.6, sd) + rr(3.6, 4.6)), PI / 2 + rr(-0.6, 0.6), 1.1, Vector2(rr(-0.1, 0.1), rr(-0.1, 0.1)), 0.05)
	# the near side: the broken engine on the shore of the flooded hollow, and a boundary wall coming in from the lower left
	var ex := _pond.x - _pond.z - rr(1.0, 2.0); var ez := hw + 11.2
	put("engine", ex, ez, rr(-0.35, -0.1), 1.0, Vector2(0.03, -0.04), 0.12, 0, WATER)
	_line("wall", -hl - 9.0, hw + 7.0, ex - 5.5, hw + 10.5, 2.9, 0)
	_line("wall", _pond.x + _pond.z + 2.0, hw + 12.0, hl + 7.5, hw + 6.0, 2.9, 1)
	put("cart", rr(17.5, 20.0) * _k, hw + 8.4, rr(0.2, 0.9))
	put("cart", rr(-1.0, 3.0) if _k < 1.15 else 11.0 + rr(-1, 1), -hw - 9.0, rr(2.4, 3.2), 1.0, Vector2(0.05, 0.1))
	if _k > 1.15: put("cart", -hl * 0.62, hw + 12.5, rr(1.2, 2.2), 1.0, Vector2(0.06, -0.05), 0.0, 0, WATER)
	# stones, in families: one big, a few middling, rubble
	var rocks := roundi(11 * _k)
	for q in rocks:
		var sd := -1 if q % 3 else 1; var rx := lerpf(-hl - 4, hl + 4, (q + _r.call()) / rocks); var rz := sd * (_edge_near(rx, 2.0, sd) + rr(4.5, 11.0))
		if _busy(rx, rz, 2.5): continue
		var s := rr(0.7, 1.25)
		put(one_of("rock", 3), rx, rz, rr(0, 6), s, Vector2(rr(-0.2, 0.2), rr(-0.2, 0.2)), 0.12)
		for w in 2 + int(_r.call() * 3): put(one_of("stone", 3), rx + rr(-2.2, 2.2), rz + rr(-1.4, 1.4), rr(0, 6), s * rr(0.25, 0.55), Vector2(rr(-0.3, 0.3), rr(-0.3, 0.3)), 0.05)

# a dry stone wall from here to there; low: how much of it has fallen, 0 or 1
func _line(what: String, x0: float, z0: float, x1: float, z1: float, step: float, low: int) -> void:
	var a := Vector2(x0, z0); var b := Vector2(x1, z1); var n := maxi(1, roundi(a.distance_to(b) / step)); var ang := -atan2(b.y - a.y, b.x - a.x)
	for i in n:
		var p := a.lerp(b, (i + 0.5) / n) + Vector2(0, sin(i * 1.3 + x0) * 0.25)
		if _r.call() < 0.10 or outside(p.x, p.y) < 1.0: continue
		put("%s%d" % [what, [2, 0, 1, 3][mini(int(_r.call() * 4) + low, 3)]], p.x, p.y, ang + rr(-0.06, 0.06), 1.0, Vector2.ZERO, 0.06)

func _woods(hw: float) -> void:
	# the dark pine line along the ridge: closest behind the enemy, falling back above the farm
	var hl := half_len()
	for i in roundi(85 * sqrt(_k)):
		var x := rr(-56.0, 56.0) * _k; var z := -(11.85 + hw - 0.21 * x / _k) - pow(_r.call(), 1.4) * 20.0 + _n1.get_noise_1d(x * 1.6 + 7) * 4.0
		var s := rr(0.8, 1.2)
		if outside(x, z) < 2.5 or (x > hl + 2.0 and x < hl + 17.0 and z > -hw - 9.0): continue
		put(one_of("pine", 4), x, z, rr(0, 6), s)
	# bare black trees in stands: above the farm, by the watchtower, at both bottom corners. [x, from the road's edge, how many, how far apart]
	var stands := [[-27.0, -11.0, 4, 5.0], [-4.5, -14.0, 3, 3.6], [8.0, -11.5, 3, 3.0], [20.0, 14.6, 3, 2.6], [27.0, 12.5, 3, 3.0], [-20.5, 13.0, 4, 3.6], [38.0, 5.0, 3, 4.0], [-44.0, -5.0, 4, 5.0], [-50.0, 15.0, 3, 5.0]]
	if _k > 1.15: stands.append_array([[-33.0, 14.0, 4, 6.0], [2.0, 19.0, 3, 4.0], [36.0, 17.0, 4, 6.0], [12.0, 22.0, 3, 5.0], [-9.0, 21.0, 3, 5.0], [47.0, -8.0, 4, 6.0], [45.0, 9.0, 3, 5.0]])
	for g in stands:
		for i in g[2]:
			var x: float = g[0] * _k + rr(-1, 1) * g[3]; var z: float = signf(g[1]) * hw + g[1] + rr(-1, 1) * g[3] * 0.7
			if outside(x, z) > 2.0 and (z < 0 or z - hw > 9.0 or x > hl + 8.0) and not base_box.grow(11.0).has_point(Vector2(x, z)): put(one_of("tree", 4), x, z, rr(0, 6), rr(0.8, 1.15))

static var _ribbon: ArrayMesh
func _smoke(at: Vector3) -> void:
	if _ribbon == null:
		var v := PackedVector3Array(); var n := PackedVector3Array(); var uv := PackedVector2Array(); var ind := PackedInt32Array()
		for i in 13: for k in 2: v.append(Vector3(k * 8 - 4, i, 0)); n.append(Vector3.UP); uv.append(Vector2(k, i / 12.0))
		for i in 12: var a := i * 2; ind.append_array([a, a + 2, a + 1, a + 1, a + 2, a + 3])
		_ribbon = _grid(v, n, uv, uv, ind)
	var mi := mesh_node(_ribbon, _mat("smoke")); mi.position = at; mi.custom_aabb = AABB(Vector3(-8, -1, -8), Vector3(24, 16, 16)); _haze.append(mi)

func _camp(hl: float) -> void:
	# two banners a side where the lane begins and ends. The near ones stand lower and further back, so they cover none of the road
	for i in 2:
		var sx := -1.0 if i == 0 else 1.0
		for sz in [-1, 1]:
			var bx: float = sx * hl + sx * (1.5 if i else -3.0); var tl := Vector2(rr(-0.06, 0.06), rr(-0.10, 0.06)); var ry := rr(-0.25, 0.1)
			if sz < 0: put(one_of("banner", 2), bx, -edge(bx, -1) - 0.75, ry, 1.0, tl, 0.0, i)
			else: put(one_of("banner", 2), bx, _edge_near(bx, 1.4, 1) + 3.6, ry, 0.84, tl, 0.0, i)
	# hide tents and braziers behind his tower, further round it on a wider lane
	var wide := half_wide() / 5.95
	var tents := [[9.0, -9.0, 0.5], [13.0, -4.5, 0.1], [6.0, -12.6, 0.9], [12.5, 1.6, -0.3], [11.5, 7.5, -0.7]]
	if wide > 1.4: tents.append_array([[11.0, -1.5, 0.2], [10.0, 5.0, -0.5]])
	for t in tents:
		var p := _clear(hl + t[0], t[1] * sqrt(wide), 2.2); put(one_of("tent", 2), p.x, p.y, t[2], 1.12, Vector2.ZERO, 0.0, 1)
	for q in [[7.6, -5.6], [8.2, 4.4]]:
		var p := _clear(hl + q[0], q[1] * sqrt(wide), 0.7); put("brazier", p.x, p.y, rr(0, 3)); _fire(Vector3(p.x, land_h(p.x, p.y) + 1.12, p.y))
	for i in roundi(9 * _k):
		var p := _clear(hl + rr(6.5, 12.0), rr(-8.0, 7.0) * sqrt(wide), 0.6); put("barrel", p.x, p.y, rr(0, 6), 1.0, Vector2.ZERO if _r.call() < 0.6 else Vector2(PI / 2, rr(0, 1)))
	# broken standards between the lines
	var std := [[-19.0, -1, 0], [9.5, -1, 1], [23.0, 1, 1]]
	if _k > 1.15: std.append_array([[-12.0, 1, 0], [18.0, -1, 1]])
	for q in std:
		var x: float = q[0] * _k + rr(-1.5, 1.5); put(one_of("standard", 2), x, q[1] * (_edge_near(x, 1.0, q[1]) + rr(3.5, 4.3)), rr(-0.5, 0.5), 1.0, Vector2(rr(-0.2, 0.2), rr(-0.35, 0.35)), 0.0, q[2])
# the nearest spot along +x that is clear of the road
func _clear(x: float, z: float, rad: float) -> Vector2:
	while outside(x, z) < rad: x += 0.5
	return Vector2(x, z)

static var _cone: Mesh
func _fire(p: Vector3) -> void:
	if _cone == null: _cone = Kit.cone(0.24, 0.95, 9)
	var f := Node3D.new(); f.position = p; add_child(f); _haze.append(f); _fires.append(f)
	for i in 3: var c := mesh_node(_cone, _mat("flame"), false, f); c.position = Vector3((i - 1) * 0.12, 0.35, (i % 2) * 0.1)
	var lt := OmniLight3D.new(); lt.light_color = Color("#ff8a3a"); lt.light_energy = 1.6; lt.omni_range = 6.5; lt.position = Vector3(0, 0.9, 0); f.add_child(lt)

func _litter(hl: float) -> void:                      # what the last fight left: always beside the road, thickest in the middle
	for i in roundi(46 * _k):
		var sd: int = -1 if _r.call() < 0.6 else 1; var x := clampf(((rr(-1, 1) + rr(-1, 1)) * 15.0 + 3.0) * _k, -hl, hl); var off := _edge_near(x, 0.6, sd)
		var k: float = _r.call(); var z := sd * (off + rr(2.3 if sd > 0 and k < 0.42 else 0.7, 5.5))
		if _busy(x, z, 1.0): continue
		if k < 0.42: put(one_of("spear", 2), x, z, rr(0, 6), 1.0 if sd < 0 else 0.7, Vector2(rr(-0.45, 0.45), rr(-0.5, 0.5)))
		elif k < 0.56: put("sword", x, z, rr(0, 6), 1.0, Vector2(rr(-0.4, 0.4), rr(-0.4, 0.4)))
		elif k < 0.85:
			var t := int(_r.call() * 3); put("shield" if t == 0 else "shield_team", x, z, rr(0, 6), 1.0, Vector2(rr(-0.7, 0.7), rr(-0.5, 0.5)), -0.12, maxi(t - 1, 0))
		else: put("wheel", x, z, rr(0, 6), 1.0, Vector2(rr(-0.3, 0.3), rr(-0.3, 0.3)), -0.08)
	for i in roundi(120 * _k):                        # setts torn out of the road, pebbles on the bank
		var sd: int = -1 if _r.call() < 0.5 else 1; var x := rr(-hl - 6, hl + 5); var z := sd * (edge(x, sd) + rr(0.1, 1.0) + pow(_r.call(), 3.0) * 6.0)
		if outside(x, z) < 0.1: continue
		if i % 3: put(one_of("peb", 2), x, z, rr(0, 6), rr(0.10, 0.26), Vector2.ZERO, 0.03)
		else: put(one_of("kerb", 4), x, z, rr(0, 6), rr(0.45, 0.7), Vector2(rr(-0.3, 0.3), rr(-0.3, 0.3)), 0.03)

static var _tufts: Array = []
static func _tuft_meshes() -> Array:
	if _tufts.size(): return _tufts
	var r := Kit.rng(41)
	for v in 3:
		var p := PackedVector3Array(); var n := PackedVector3Array(); var uv := PackedVector2Array(); var ind := PackedInt32Array()
		for i in 10:
			var a: float = r.call() * TAU; var b: float = a + lerpf(-0.7, 0.7, r.call())
			var at := Vector3(cos(a), 0, sin(a)) * lerpf(0.02, 0.24, r.call()); var out := Vector3(cos(b), 0, sin(b)) * lerpf(0.10, 0.42, r.call()); var h: float = lerpf(0.30, 0.85, r.call()); var s := Vector3(-sin(b), 0, cos(b)) * lerpf(0.022, 0.036, r.call())
			var o := p.size(); var bend := h > 0.5        # the short ones are one triangle
			for k in ([0.0, 0.5, 1.0] if bend else [0.0, 1.0]):
				var c: Vector3 = at + out * k * k + Vector3(0, h * (k - 0.18 * k * k) - 0.05, 0)
				for w in ([-1, 1] if k < 1.0 else [0]): p.append(c + s * w * (1.0 - k * 0.35)); n.append(Vector3(out.x, 0.3, out.z).normalized()); uv.append(Vector2(0, k))
			ind.append_array([o, o + 2, o + 1, o + 1, o + 2, o + 3, o + 2, o + 4, o + 3] if bend else [o, o + 2, o + 1])
		_tufts.append(_grid(p, n, uv, uv, ind))
	return _tufts

# dead grass, on the squares of the ground's own grid, up to where the battle's camera sees
func _grasses() -> void:
	var buf := [PackedFloat32Array(), PackedFloat32Array(), PackedFloat32Array()]; var st := _step; var big := lerpf(1.0, _k, 0.6); var r := RandomNumberGenerator.new(); r.seed = _seed
	for j in range(0, _nfz):
		for i in range(0, _nfx):
			var k := (_iz + j) * _nx + _ix + i; var d := _ds[k]
			if d < 0.45 or r.randf() < 0.12: continue
			var h := _hs[k]
			if h < WATER + 0.10: continue
			var x := _xs[_ix + i] + r.randf() * st; var z := _zs[_iz + j] + r.randf() * st; var xk := x / _k
			var g := _n1.get_noise_2d(x * 2.6 + _sd, z * 2.6 + 50.0) + _n2.get_noise_2d(x * 1.7, z * 1.7) * 0.6 - 0.12 * ss(0.0, 30.0, xk) + 0.10 * bell((d - 3.8) / 1.6)
			if g < 0.03 + r.randf() * 0.16 or (z > 0 and absf(trail_off(x, z)) < 1.9): continue
			var y := land_h(x, z)
			var burnt := 0.8 * ss(0.35, 0.75, ss(-6.0, 34.0, xk) * 0.7 + _n1.get_noise_2d(x + 300, z) * 0.6)
			for q in (2 if g > 0.24 else 1):
				var s := r.randf_range(0.75, 1.4) * (0.75 + 1.2 * clampf(g, 0.0, 0.4)) * big; var a := r.randf() * TAU; var ca := cos(a) * s; var sa := sin(a) * s; var dim := r.randf_range(0.75, 1.1); var mix := r.randf(); var o := q * 0.35
				var cr := lerpf(lerpf(0.215, 0.125, mix) * dim, 0.05, burnt); var cg := lerpf(lerpf(0.172, 0.112, mix) * dim, 0.044, burnt); var cb := lerpf(lerpf(0.104, 0.070, mix) * dim, 0.04, burnt)
				buf[r.randi() % 3].append_array([ca, 0.0, sa, x + o, 0.0, s * r.randf_range(0.8, 1.2), 0.0, y, -sa, 0.0, ca, z + o, cr, cg, cb, 1.0])
	for q in 3:
		if buf[q].is_empty(): continue
		var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.mesh = _tuft_meshes()[q]; mm.instance_count = buf[q].size() / 16; mm.buffer = buf[q]
		var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.material_override = _mat("grass"); mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(mi); _nodes.append(mi)
