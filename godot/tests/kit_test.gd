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
