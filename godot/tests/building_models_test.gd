# Checks the light copies of the Warband buildings and tower, which the board and the battles draw (building_models.gd), against
# their full models: every building has both, the light one stays within its size, and its thin parts are whole: posts, poles,
# beams, spikes, chains. Cut the wrong way they shrink to slivers and what they held up floats (tools/blender/lod_cut.py).
#   -- list     prints a line for each model
# TOW_BUILDINGS_DIR in the environment: check another copy of assets/buildings/v2
extends "res://godot/tests/unit_models_test.gd"

const LONG := 0.25      # metres (a tile is one): shorter parts are not checked
const THIN := 0.6        # nor are walls and roofs: a thin part has less surface than this for each metre of its length
const NEAR := 0.04       # the light surface this close to the full one stands for it
const LEFT := 0.35       # a thin part keeps at least this much of its surface
const CELL := 0.25

func run() -> bool:
	dir = "res://assets/buildings/v2"
	if OS.get_environment("TOW_BUILDINGS_DIR") != "": dir = OS.get_environment("TOW_BUILDINGS_DIR")
	for id in (GD.BUILDINGS + GD.COMMANDER_BUILDINGS).map(func(b): return b.id):
		var got := []
		for path in [dir + "/%s.glb" % id, dir + "/lod/%s.glb" % id]:
			ok(FileAccess.file_exists(path), "%s: no %s" % [id, path])
			if not FileAccess.file_exists(path): continue
			var m := Model.new()
			m.read(path, true)
			ok(m.err == "", "%s does not read: %s" % [path, m.err])
			if m.err == "": got.append(m)
		if got.size() < 2: continue
		var L: Model = got[1]
		ok(L.tris <= 6500, "%s: light model has %d triangles" % [id, L.tris])
		ok(L.bytes <= 850 * 1024, "%s: light model is %d bytes" % [id, L.bytes])
		var n := _thin_parts(id, got[0], L)
		if "list" in args: print("%-10s triangles %5d full %4d light, %3d KB, %3d thin parts" % [id, got[0].tris, L.tris, L.bytes / 1024, n])
	return true

# checks every thin part of the full model; returns how many there are
func _thin_parts(id: String, F: Model, L: Model) -> int:
	# the light surface, by cells of space
	var cells := {}
	for V in L.faces:
		var l := _spread(V)
		for i in l[0].size(): cells.get_or_add(Vector3i((l[0][i] / CELL).floor()), []).append([l[0][i], l[1][i]])
	var n := 0
	for b in F.bones.size():
		var V: PackedVector3Array = F.faces[b]
		# the separate parts: triangles joined by a corner
		var at := PackedInt32Array(); var ids := {}
		for v in V: at.append(ids.get_or_add(Vector3i((v * 5000.0).round()), ids.size()))
		var up := PackedInt32Array(range(ids.size()))
		for i in range(0, V.size(), 3):
			var a := _top(up, at[i])
			for j in [i + 1, i + 2]: up[_top(up, at[j])] = a
		var parts := {}
		for i in range(0, V.size(), 3): parts.get_or_add(_top(up, at[i]), []).append_array([V[i], V[i + 1], V[i + 2]])
		for p in parts.values():
			var box := AABB(p[0], Vector3.ZERO); var full := 0.0
			for v in p: box = box.expand(v)
			for i in range(0, p.size(), 3): full += (p[i + 1] - p[i]).cross(p[i + 2] - p[i]).length() / 2.0
			var long := box.size.length()
			if long < LONG or full > THIN * long: continue
			n += 1
			var fp: PackedVector3Array = _spread(PackedVector3Array(p))[0]
			var near_it := box.grow(NEAR); var got := 0.0
			var c0 := Vector3i((near_it.position / CELL).floor()); var c1 := Vector3i((near_it.end / CELL).floor())
			for x in range(c0.x, c1.x + 1):
				for y in range(c0.y, c1.y + 1):
					for z in range(c0.z, c1.z + 1):
						if got >= LEFT * full: break
						for m in cells.get(Vector3i(x, y, z), []):
							if not near_it.has_point(m[0]): continue
							for q in fp:
								if q.distance_squared_to(m[0]) < NEAR * NEAR: got += m[1]; break
			ok(got >= LEFT * full, "%s: a %.2f m part of its %s near %s is all but gone from the light model (%d%% left)" % [id, long, F.bones[b], box.get_center().snappedf(0.1), roundi(100 * got / full)])
	return n

static func _top(up: PackedInt32Array, k: int) -> int:
	while up[k] != k: k = up[k]
	return k
