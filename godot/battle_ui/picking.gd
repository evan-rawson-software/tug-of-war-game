# Which building is under the pointer: the one the player sees there. A ray goes from the camera through that point and
# is tested against the buildings' real triangles (not a box round them, which for a tall building covers the ones
# behind it), nearest hit first. Just off a model, the nearest one within a few pixels counts; then the building whose
# tile lies there (the side's cells, so any footprint shape).
extends RefCounted

const NEAR_PX := [4.0, 8.0, 12.0]   # how far off a model a click still takes it (pixels at 1080p)

# every building under a point of the screen, the one a click takes first, the ones hidden behind it after it.
# px: UI pixels per 1080p pixel. Uids; empty when there is none.
static func stack(board: Node3D, cells: Dictionary, cam: Camera3D, p: Vector2, px := 1.0) -> Array:
	var o := cam.project_ray_origin(p)
	var d := cam.project_ray_normal(p)
	var near := []
	var hits := []                  # [distance, uid]
	for uid in board.models:
		var parts := _parts(board.models[uid].node)
		if not _touches(parts, o, d, 0.4): continue
		near.append([uid, parts])
		var t := _hit(parts, o, d)
		if t < INF: hits.append([t, uid])
	hits.sort_custom(func(a, b): return a[0] < b[0])
	var out := []
	for h in hits: out.append(h[1])
	if out.is_empty():
		for r in NEAR_PX:
			var n := {}
			for i in 8:
				var q: Vector2 = p + Vector2(r * px, 0).rotated(TAU * i / 8.0)
				var u := _first(near, cam.project_ray_origin(q), cam.project_ray_normal(q))
				if u: n[u] = n.get(u, 0) + 1
			if n.is_empty(): continue
			var best := 0
			for u in n: if best == 0 or n[u] > n[best]: best = u
			out.append(best); break
	var c: Vector2i = board.cell_at(cam, p)
	var on = cells.get(c)
	if on != null and not out.has(int(on)): out.append(int(on))
	return out

# how far off the building's model is under that point, INF when the point is off it
static func depth(node: Node3D, cam: Camera3D, p: Vector2) -> float:
	return _hit(_parts(node), cam.project_ray_origin(p), cam.project_ray_normal(p))

static func _first(near: Array, o: Vector3, d: Vector3) -> int:
	var best := 0; var bd := INF
	for n in near:
		var t := _hit(n[1], o, d)
		if t < bd: bd = t; best = n[0]
	return best

# the model's meshes, found once per model (a new level is a new node)
static func _parts(node: Node3D) -> Array:
	if node.has_meta("pick"): return node.get_meta("pick")
	var out := []
	for m in node.find_children("*", "MeshInstance3D", true, false): if m.mesh and not m.is_in_group("light"): out.append(m)   # not the light in its trim (building_trim.gd)
	node.set_meta("pick", out)
	return out

static func _touches(parts: Array, o: Vector3, d: Vector3, grow: float) -> bool:
	for m: MeshInstance3D in parts:
		var inv := m.global_transform.affine_inverse()
		if m.mesh.get_aabb().grow(grow).intersects_ray(inv * o, inv.basis * d) != null: return true
	return false

# how far along the ray the model is, or INF. Mesh keeps the triangle tree it generates, and models share meshes.
static func _hit(parts: Array, o: Vector3, d: Vector3) -> float:
	var best := INF
	for m: MeshInstance3D in parts:
		var g := m.global_transform
		var inv := g.affine_inverse()
		var lo := inv * o; var ld := (inv.basis * d).normalized()
		if m.mesh.get_aabb().grow(0.01).intersects_ray(lo, ld) == null: continue
		var tri := m.mesh.generate_triangle_mesh()
		if tri == null: continue
		var r := tri.intersect_ray(lo, ld)
		if not r.is_empty(): best = minf(best, o.distance_to(g * r.position))
	return best

# ---------- the building under the pointer, lit up ----------
static var _lit: Material
static func light(node: Node3D, on: bool) -> void:
	if _lit == null:
		var rim := StandardMaterial3D.new()     # a gold rim: the model a little fatter, its back faces only
		rim.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		rim.albedo_color = Color("#ffd77a"); rim.cull_mode = BaseMaterial3D.CULL_FRONT
		rim.grow = true; rim.grow_amount = 0.022
		var glow := StandardMaterial3D.new()    # and a little brighter all over
		glow.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		glow.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; glow.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
		glow.albedo_color = Color(1.0, 0.86, 0.55, 0.22)
		glow.next_pass = rim
		_lit = glow
	overlay(node, _lit if on else null)

static func overlay(node: Node3D, mat: Material) -> void:
	for m: MeshInstance3D in _parts(node): m.material_overlay = mat
