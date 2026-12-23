# The modelling kit (godot/battle/battle_kit.gd): bake() keeps every shape, also when shapes with and without an index share a paint.
# It once dropped the rocks and leaves that did: standing stones, bushes and treetops were missing from the battlefield.
extends "res://godot/tests/test.gd"

const Kit := preload("res://godot/battle/battle_kit.gd")
const Field := preload("res://godot/battle/battle_field.gd")

func run() -> bool:
	var K := Kit.new(3)
	for d in 2:
		for smooth in [false, true]:
			var rock := K.lumpy(1.0, 0.2, d, smooth)
			for order in [[rock, Kit.box(1, 1, 1)], [Kit.box(1, 1, 1), rock], [rock, rock]]:
				var B := Kit.new(3)
				for m in order: B.add(m, "#bfbfbf", "stone")
				ok(_tris(B.bake()) == _tris(order[0]) + _tris(order[1]), "bake() keeps both shapes (detail %d, smooth %s)" % [d, smooth])
	# a squashed shape is lit by its own surface: its normals stand square on it, not leaning out (moss on a boulder looked like a bowl)
	for by in [Vector3(1, 1, 1), Vector3(1, 0.36, 1), Vector3(0.5, 1.4, 0.8), Vector3(-1, 0.4, 1)]:
		var B := Kit.new(3)
		B.parts.append([K.lumpy(1.0, 0.0, 3, true), Transform3D(Basis(Vector3.UP, 0.7) * Basis.from_scale(by), Vector3(2, 0, 0)), "#bfbfbf|stone|1|1"])
		var a := B.bake().surface_get_arrays(0)
		var worst := 1.0
		for i in a[Mesh.ARRAY_VERTEX].size():
			var at: Vector3 = Basis(Vector3.UP, -0.7) * (a[Mesh.ARRAY_VERTEX][i] - Vector3(2, 0, 0))
			var n: Vector3 = Basis(Vector3.UP, 0.7) * (at / (by * by)).normalized()
			worst = minf(worst, n.dot(a[Mesh.ARRAY_NORMAL][i]))
		ok(worst > 0.99, "a ball squashed by %s has the normals of its surface (%.3f)" % [by, worst])
	# the scenery's own pieces, each with the ones it stands beside
	var f := Field.new()
	var all := Kit.new(7)
	for what in ["stones", "bush", "round_tree", "pine", "birch", "rocks", "boulder", "pillar", "wall", "well", "pond", "stump", "tuft", "stray_stone"]:
		f.call(what, all)
	var want := 0
	for p in all.parts: want += _tris(p[0])
	ok(_tris(all.bake()) == want, "bake() keeps every part of the scenery: %d of %d triangles" % [_tris(all.bake()), want])
	f.free()
	return true

func _tris(m: Mesh) -> int:
	var n := 0
	for s in m.get_surface_count():
		var a := m.surface_get_arrays(s)
		n += ((a[Mesh.ARRAY_INDEX] if a[Mesh.ARRAY_INDEX] != null else a[Mesh.ARRAY_VERTEX]).size()) / 3
	return n
