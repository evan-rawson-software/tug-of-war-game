# Sculpts the shapes of this battlefield (shapes.gd) and saves them in shapes.res:
#   godot --headless --path . -s godot/battle/lands/painted/bake.gd
extends SceneTree
const OUT := "res://godot/battle/lands/painted/shapes.res"
func _init() -> void:
	var o: Dictionary = load("res://godot/battle/lands/painted/shapes.gd").all(); var lib := MeshLibrary.new(); var i := 0
	for k in o:
		lib.create_item(i); lib.set_item_name(i, k); lib.set_item_mesh(i, o[k]); i += 1
		print("%-12s %d triangles" % [k, o[k].surface_get_array_index_len(0) / 3])
	print("saved: ", error_string(ResourceSaver.save(lib, OUT, ResourceSaver.FLAG_COMPRESS)))
	quit()
