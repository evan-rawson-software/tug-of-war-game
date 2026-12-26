# The big arrow the towers shoot (Evan, 2026-12-25: "Yes, a big arrow"), drawn in the Ink Legend style by battle_fx.gd: a barbed steel
# head, a wooden shaft, and a collar and three feathers in the shot's own colour (the tower's element, or its side until it has one).
# It is built here, 1 long, flying along +y with its point at the origin and the flat of its head towards +z.
extends RefCounted

const LONG := 3.0
enum { WOOD, BIND, STEEL, OWN }

# parts: the arrow's own, or another shot's (tower_shot.gd)
static func mesh(parts := _parts()) -> ArrayMesh:
	var v := PackedVector3Array(); var n := PackedVector3Array(); var t := PackedFloat32Array(); var uv := PackedVector2Array()
	for p in parts:      # [slot, triangles' corners, 1 for the shaded half]: flat faces, and for the pen line a normal all faces at a corner share
		var c: PackedVector3Array = p[1]; var soft := {}
		for i in range(0, c.size(), 3):
			var f := (c[i + 2] - c[i]).cross(c[i + 1] - c[i]).normalized()      # Godot's faces wind clockwise
			for j in 3:
				v.append(c[i + j]); n.append(f); uv.append(Vector2(p[0], p[2] if p.size() > 2 else 0))
				var key := c[i + j].snapped(Vector3.ONE * 1e-4); soft[key] = soft.get(key, Vector3.ZERO) + f
		for q in c:
			var s: Vector3 = soft[q.snapped(Vector3.ONE * 1e-4)]; s = s.normalized() if s.length() > 1e-4 else Vector3.UP
			t.append_array([s.x, s.y, s.z, 1.0])
	var a := []; a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = v; a[Mesh.ARRAY_NORMAL] = n; a[Mesh.ARRAY_TANGENT] = t; a[Mesh.ARRAY_TEX_UV] = uv
	var white := PackedColorArray(); white.resize(v.size()); white.fill(Color.WHITE); a[Mesh.ARRAY_COLOR] = white
	var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	return m

static func material() -> ShaderMaterial:
	var m := ShaderMaterial.new(); m.shader = load("res://godot/ink/shaders/ink_arrow.gdshader")
	var line := ShaderMaterial.new(); line.shader = load("res://godot/ink/shaders/ink_arrow_line.gdshader")
	m.next_pass = line
	return m

# where one is: its point at p, flying along dir, the flat of its head turned up to the camera
static func pose(p: Vector3, dir: Vector3, size: float) -> Transform3D:
	var y := dir.normalized() if dir.length_squared() > 1e-10 else Vector3.DOWN
	var x := y.cross(Vector3.UP)
	x = x.normalized() if x.length_squared() > 1e-6 else Vector3.RIGHT
	return Transform3D(Basis(x, y, x.cross(y)).scaled_local(Vector3.ONE * size), p)

static func _parts() -> Array:
	var out := [[WOOD, _rod(0.021, -0.93, -0.20)], [OWN, _rod(0.036, -0.33, -0.235)], [BIND, _rod(0.028, -0.63, -0.59)], [BIND, _rod(0.030, -1.0, -0.90)]]
	var tip := Vector3.ZERO; var l := Vector3(-0.115, -0.30, 0); var r := Vector3(0.115, -0.30, 0); var up := Vector3(0, -0.20, 0.038); var dn := Vector3(0, -0.20, -0.038)
	out.append([STEEL, _solid([[tip, r, up], [tip, dn, r], [up, r, dn]], (tip + up + dn) / 3.0), 0]); out.append([STEEL, _solid([[tip, up, l], [tip, l, dn], [up, dn, l]], (tip + up + dn) / 3.0), 1])      # half in its own shade
	for i in 3:
		var b := Basis(Vector3.UP, i * TAU / 3.0)         # one feather stands up, two lean out to the sides
		var edge := [Vector3(0, -0.62, 0.018), Vector3(0, -0.71, 0.112), Vector3(0, -0.95, 0.128), Vector3(0, -0.87, 0.018)]
		var w := Vector3(0.007, 0, 0); var f := []
		for j in [[0, 1, 2], [0, 2, 3]]:
			f.append(j.map(func(k): return b * (edge[k] + w))); f.append([j[0], j[2], j[1]].map(func(k): return b * (edge[k] - w)))
		for j in 4:
			var k := (j + 1) % 4
			f.append([b * (edge[j] + w), b * (edge[j] - w), b * (edge[k] - w)]); f.append([b * (edge[j] + w), b * (edge[k] - w), b * (edge[k] + w)])
		out.append([OWN, _solid(f)])
	return out

# the faces of a solid shape in one list, each turned to face away from its middle
static func _solid(faces: Array, middle = null) -> PackedVector3Array:
	var mid := Vector3.ZERO; var n := 0
	for f in faces: for q in f: mid += q; n += 1
	mid = mid / n if middle == null else middle
	var c := PackedVector3Array()
	for f in faces:
		var away: Vector3 = (f[0] + f[1] + f[2]) / 3.0 - mid
		c.append_array(PackedVector3Array(f if (f[2] - f[0]).cross(f[1] - f[0]).dot(away) > 0 else [f[0], f[2], f[1]]))
	return c

static func _rod(r: float, from: float, to: float) -> PackedVector3Array:
	var f := []; var n := 6
	for i in n:
		var a := i * TAU / n; var b := (i + 1) * TAU / n
		var p := Vector3(cos(a) * r, 0, sin(a) * r); var q := Vector3(cos(b) * r, 0, sin(b) * r); var lo := Vector3(0, from, 0); var hi := Vector3(0, to, 0)
		f.append_array([[p + lo, q + lo, q + hi], [p + lo, q + hi, p + hi], [lo, p + lo, q + lo], [hi, p + hi, q + hi]])
	return _solid(f)
