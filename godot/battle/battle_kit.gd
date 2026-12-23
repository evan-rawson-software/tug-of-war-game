# The battle view's modelling kit: simple shapes (boxes, cylinders, cones, balls, rings, lumpy rocks and leaf clumps),
# each with its paint (a colour and a surface kind), placed through a stack of transforms. bake() merges everything into one mesh with one surface per paint, so a whole field of scenery
# costs a few dozen draw calls.
extends RefCounted

const PAINT_DIR := "res://godot/battle/textures/paint/"
const PAINTED_SHADER := preload("res://godot/battle/shaders/painted.gdshader")

# the painted textures and materials, shared by every kit
static var _tex := {}
static var _mats := {}
static var _mesh := {}
static var missing := {}     # paints with no texture of their own yet (see tools/paint_textures.py)

var parts: Array = []        # [Mesh, Transform3D, key]
var _stack: Array[Transform3D] = [Transform3D.IDENTITY]
var r: Callable              # the kit's random numbers (0..1)

func _init(seed_value: int = 1) -> void:
	r = rng(seed_value)

# mulberry32, small seeded random numbers
static func rng(seed_value: int) -> Callable:
	var s := [seed_value & 0xFFFFFFFF]
	return func() -> float:
		s[0] = (s[0] + 0x6D2B79F5) & 0xFFFFFFFF
		var t: int = s[0]
		t = _imul(t ^ (t >> 15), 1 | t)
		t = ((t + _imul(t ^ (t >> 7), 61 | t)) & 0xFFFFFFFF) ^ t
		return float((t ^ (t >> 14)) & 0xFFFFFFFF) / 4294967296.0

static func _imul(a: int, b: int) -> int:
	return ((a & 0xFFFFFFFF) * (b & 0xFFFFFFFF)) & 0xFFFFFFFF

# ---------- transforms ----------
static func xf(pos := Vector3.ZERO, rot := Vector3.ZERO, scl := Vector3.ONE) -> Transform3D:
	return Transform3D(Basis.from_euler(rot, EULER_ORDER_XYZ).scaled_local(scl), pos)

func push(pos := Vector3.ZERO, rot := Vector3.ZERO, scl := Vector3.ONE) -> void:
	_stack.push_back(_stack.back() * xf(pos, rot, scl))

func push_xf(t: Transform3D) -> void:
	_stack.push_back(_stack.back() * t)

func pop() -> void:
	_stack.pop_back()

func top() -> Transform3D:
	return _stack.back()

func add(mesh: Mesh, hex: String, k: String, pos := Vector3.ZERO, rot := Vector3.ZERO, scl := Vector3.ONE, rep := Vector2.ONE) -> void:
	parts.append([mesh, _stack.back() * xf(pos, rot, scl), "%s|%s|%s|%s" % [hex.to_lower(), k, rep.x, rep.y]])

# ---------- shapes (cached: the same sizes share one mesh) ----------
static func box(w: float, h: float, d: float) -> Mesh:
	var key = "b%s,%s,%s" % [w, h, d]
	if not _mesh.has(key):
		var m := BoxMesh.new(); m.size = Vector3(w, h, d); _mesh[key] = m
	return _mesh[key]

static func cyl(rt: float, rb: float, h: float, seg: int = 10) -> Mesh:
	var key = "c%s,%s,%s,%d" % [rt, rb, h, seg]
	if not _mesh.has(key):
		var m := CylinderMesh.new(); m.top_radius = rt; m.bottom_radius = rb; m.height = h; m.radial_segments = seg; m.rings = 1
		_mesh[key] = m
	return _mesh[key]

static func cone(rad: float, h: float, seg: int = 8) -> Mesh:
	return cyl(0.0, rad, h, seg)

static func ball(rad: float, ws: int = 10, hs: int = 7) -> Mesh:
	var key = "s%s,%d,%d" % [rad, ws, hs]
	if not _mesh.has(key):
		var m := SphereMesh.new(); m.radius = rad; m.height = rad * 2; m.radial_segments = ws; m.rings = hs; _mesh[key] = m
	return _mesh[key]

# the top half of a ball, sitting on y = 0
static func dome(rad: float, ws: int = 10, hs: int = 5) -> Mesh:
	var key = "h%s,%d,%d" % [rad, ws, hs]
	if not _mesh.has(key):
		var m := SphereMesh.new(); m.radius = rad; m.height = rad; m.is_hemisphere = true; m.radial_segments = ws; m.rings = hs
		_mesh[key] = m
	return _mesh[key]

static func capsule(rad: float, ln: float, seg: int = 7) -> Mesh:
	var key = "p%s,%s,%d" % [rad, ln, seg]
	if not _mesh.has(key):
		var m := CapsuleMesh.new(); m.radius = rad; m.height = ln + 2 * rad; m.radial_segments = seg; m.rings = 2; _mesh[key] = m
	return _mesh[key]

# a ring lying flat (around the y axis), centre radius rad, tube radius t
static func torus(rad: float, t: float, seg: int = 12) -> Mesh:
	var key = "t%s,%s,%d" % [rad, t, seg]
	if not _mesh.has(key):
		var m := TorusMesh.new(); m.inner_radius = rad - t; m.outer_radius = rad + t; m.rings = seg; m.ring_segments = 5
		_mesh[key] = m
	return _mesh[key]

# a flat disc lying on the ground (a cylinder with no height to speak of)
static func disc(rad: float, seg: int = 20) -> Mesh:
	return cyl(rad, rad, 0.02, seg)

# an icosahedron split detail times, each corner pushed in or out at random (a faceted rock), or with soft normals
# (a clump of leaves)
func lumpy(s: float, amt: float, detail: int = 1, smooth: bool = false) -> Mesh:
	var t := (1.0 + sqrt(5.0)) / 2.0
	var v0 := [Vector3(-1, t, 0), Vector3(1, t, 0), Vector3(-1, -t, 0), Vector3(1, -t, 0), Vector3(0, -1, t), Vector3(0, 1, t),
		Vector3(0, -1, -t), Vector3(0, 1, -t), Vector3(t, 0, -1), Vector3(t, 0, 1), Vector3(-t, 0, -1), Vector3(-t, 0, 1)]
	var f0 := [[0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11], [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6], [7, 1, 8],
		[3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9], [4, 9, 5], [2, 4, 11], [6, 2, 10], [8, 6, 7], [9, 8, 1]]
	var tris: Array = []
	var n := detail + 1
	for f in f0:
		var a: Vector3 = v0[f[0]].normalized(); var b: Vector3 = v0[f[1]].normalized(); var c: Vector3 = v0[f[2]].normalized()
		var grid := func(i: int, j: int) -> Vector3: return (a + (b - a) * (float(i) / n) + (c - a) * (float(j) / n)).normalized()
		for i in n:
			for j in n - i:
				tris.append([grid.call(i, j), grid.call(i + 1, j), grid.call(i, j + 1)])
				if j < n - i - 1:
					tris.append([grid.call(i + 1, j), grid.call(i + 1, j + 1), grid.call(i, j + 1)])
	var push_of := {}
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for tri in tris:
		var p := []
		for q in tri:
			var key = Vector3i(roundi(q.x * 1000), roundi(q.y * 1000), roundi(q.z * 1000))
			if not push_of.has(key): push_of[key] = 1.0 + (r.call() - 0.5) * 2 * amt
			p.append(q * s * push_of[key])
		var nf: Vector3 = (p[1] - p[0]).cross(p[2] - p[0]).normalized()
		for i in [0, 2, 1]:   # Godot's front faces wind clockwise
			var q: Vector3 = tri[i]
			st.set_normal(q if smooth else nf)
			st.set_uv(Vector2(atan2(q.x, q.z) / TAU + 0.5, 0.5 - asin(clampf(q.y, -1, 1)) / PI))
			st.add_vertex(p[i])
	return st.commit()

# ---------- paints ----------
static func paint_tex(hex: String, k: String) -> Texture2D:
	var name = "%s_%s" % [hex.trim_prefix("#").to_lower(), k]
	if _tex.has(name): return _tex[name]
	var path = PAINT_DIR + name + ".png"
	var tex: Texture2D = null
	if ResourceLoader.exists(path):
		var img: Image = (load(path) as Texture2D).get_image()
		if img.is_compressed(): img.decompress()
		img.generate_mipmaps()
		tex = ImageTexture.create_from_image(img)
	else:
		missing[hex.to_lower() + " " + k] = true
	_tex[name] = tex
	return tex

static func material(hex: String, k: String, rep := Vector2.ONE) -> Material:
	var key = "%s|%s|%s|%s" % [hex.to_lower(), k, rep.x, rep.y]
	if _mats.has(key): return _mats[key]
	var col := Color(hex)
	var m: Material
	if k == "glow":
		var sm := StandardMaterial3D.new()
		sm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		sm.albedo_color = col
		m = sm
	else:
		var sm := ShaderMaterial.new()
		sm.shader = PAINTED_SHADER
		var tex = paint_tex(hex, k)
		if tex == null:
			# no texture of this colour yet: a neutral one of the same kind, tinted
			tex = paint_tex("#bfbfbf", k)
			sm.set_shader_parameter("tint", Vector3(col.r, col.g, col.b) / 0.75)
		if tex == null: tex = paint_tex("#bfbfbf", "stone")
		sm.set_shader_parameter("tex", tex)
		sm.set_shader_parameter("rep", rep)
		if k == "leaf":
			# foliage: a little darker and cooler in shade, so trees stand out from the bright grass
			sm.set_shader_parameter("lit", 0.66); sm.set_shader_parameter("emis", 0.06); sm.set_shader_parameter("ao_min", 0.45); sm.set_shader_parameter("ao_h", 3.2)
		m = sm
	_mats[key] = m
	return m

# ---------- baking: one surface per paint ----------
# a mesh as bake() needs it, to be put down with `at`: SurfaceTool.append_from drops the shapes with no index when one of the same paint
# has one, and turns normals like points, which lights a squashed shape wrong (a flat cap of moss looked like the inside of a bowl).
# A squashed one gets its normals bent beforehand, so that they come out square to its surface
static func ready_for(m: Mesh, at: Transform3D) -> Mesh:
	var b := at.basis
	var even := b.is_conformal()
	if even and m.surface_get_arrays(0)[Mesh.ARRAY_INDEX] != null: return m
	var st := SurfaceTool.new()
	st.create_from(m, 0)
	if m.surface_get_arrays(0)[Mesh.ARRAY_INDEX] == null: st.index()
	if even or is_zero_approx(b.determinant()): return st.commit()
	var a := st.commit_to_arrays()
	if a[Mesh.ARRAY_NORMAL] == null: return st.commit()
	var inv := b.inverse()
	var bend := inv * inv.transposed()
	var ns: PackedVector3Array = a[Mesh.ARRAY_NORMAL]
	for i in ns.size(): ns[i] = (bend * ns[i]).normalized()
	a[Mesh.ARRAY_NORMAL] = ns
	var out := ArrayMesh.new()
	out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	return out

func bake() -> ArrayMesh:
	var by := {}
	for p in parts:
		if not by.has(p[2]): by[p[2]] = []
		by[p[2]].append(p)
	var out := ArrayMesh.new()
	for key in by:
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for p in by[key]:
			st.append_from(ready_for(p[0], p[1]), 0, p[1])
		var arrays := st.commit_to_arrays()
		if arrays[Mesh.ARRAY_VERTEX] == null or (arrays[Mesh.ARRAY_VERTEX] as PackedVector3Array).is_empty():
			continue
		out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		var kk: PackedStringArray = key.split("|")
		out.surface_set_material(out.get_surface_count() - 1, material(kk[0], kk[1], Vector2(float(kk[2]), float(kk[3]))))
	return out

# a rod from a to b
func seg(a: Vector3, b: Vector3, rad: float, hex: String, k: String, sides: int = 4) -> void:
	var d := b - a
	var L := d.length()
	if L < 1e-4: return
	var basis := Basis(Quaternion(Vector3.UP, d / L))
	parts.append([cyl(rad, rad, L, sides), _stack.back() * Transform3D(basis, (a + b) / 2), "%s|%s|1|1" % [hex.to_lower(), k]])
