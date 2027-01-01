# Ink Legend's models as they are packed on import (godot/ink/pack.gd) against their own files: every part, every triangle with its colours and its
# directions, a unit's bones, and a tower's shadow pictures. Every model is asked whether it is packed; one of each folder is compared in full.
#   godot --headless --path . -s godot/tests/ink_pack_test.gd [-- all]
extends "res://godot/tests/test.gd"

const Ink := preload("res://godot/ink/ink.gd")
const Pack := preload("res://godot/ink/pack.gd")
const ONE := ["units/grunt", "units/lod/dragon", "buildings/o_fire", "buildings/lod/gold_mine", "towers/tower_3", "towers/bits", "stage/common", "base/base"]

func run() -> bool:
	for dir in ["units", "units/lod", "buildings", "buildings/lod", "towers", "stage", "base"]:
		for f in DirAccess.get_files_at(Ink.DIR + dir):
			if not f.ends_with(".glb"): continue
			var cfg := ConfigFile.new(); cfg.load(Ink.DIR + dir + "/" + f + ".import"); var who: String = dir + "/" + f.get_basename()
			ok(cfg.get_value("params", "import_script/path", "") == "res://godot/ink/tools/pack_import.gd", who + ": its .import file doesn't pack it (tools/blender/ink/ink.py import_file)")
			if who in ONE or "all" in args: _same(who)
	return true

func _same(who: String) -> void:
	var n: Node = (load(Ink.DIR + who + ".glb") as PackedScene).instantiate()
	ok(Pack.has(n), who + ": not packed")
	if not Pack.has(n): n.free(); return
	var G := Pack.open(n); var suns := Pack.suns(n); n.free()
	var d := GLTFDocument.new(); var st := GLTFState.new(); d.append_from_file(Ink.DIR + who + ".glb", st); var m := d.generate_scene(st, 24.0); var parts := 0
	for mi in m.find_children("*", "MeshInstance3D", true, false):
		parts += 1; var a: Array = mi.mesh.surface_get_arrays(0); var b: Array = G.get(String(mi.name), [])
		if b.is_empty(): ok(false, "%s: %s is missing" % [who, mi.name]); continue
		# Godot shuffles the corners of its own copy: each triangle is looked up by where its corners are, the lowest first
		var A := _triangles(a); var off := [0.0, 0.0, 0.0, 0.0]; var gone := 0; var n_ := 0
		for t in _triangles(b).values():
			for q in t:
				n_ += 1; var like: Array = A.get(q[0], []); var best := -1; var near_ := 9.0
				for i in like.size(): var d_: float = range(3).map(func(c): return (like[i][1][c] as Vector3).angle_to(q[1][c]) + (like[i][2][c] as Vector3).angle_to(q[2][c]) + _far(like[i][3][c], q[3][c])).max(); if d_ < near_: near_ = d_; best = i
				if best < 0: gone += 1; continue
				var r: Array = like[best]; like.remove_at(best)
				for c in 3: off[0] = maxf(off[0], (r[1][c] as Vector3).angle_to(q[1][c])); off[1] = maxf(off[1], (r[2][c] as Vector3).angle_to(q[2][c])); off[2] = maxf(off[2], _far(r[3][c], q[3][c])); off[3] = maxf(off[3], r[4][c].distance_to(q[4][c]))
				if r[5] != q[5]: off[3] = 9.0
		ok(gone == 0 and n_ * 3 == a[Mesh.ARRAY_INDEX].size() and off[0] < 0.002 and off[1] < 0.002 and off[2] < 0.005 and off[3] < 0.0001, "%s: %s is not as in its file: %d of %d triangles are nowhere, the others off by %s" % [who, mi.name, gone, n_, off])
	if who.begins_with("units/") and not who.contains("lod/"):      # its light copy lends it its skeleton and clips
		var clips := [m, (load(Ink.DIR + "units/lod/" + who.get_file() + ".glb") as PackedScene).instantiate()].map(func(k):
			var ap: AnimationPlayer = k.find_child("AnimationPlayer", true, false); var sk: Skeleton3D = k.find_child("Skeleton3D", true, false)
			var l := [Array(ap.get_animation_list()).map(func(c): return [c, snappedf(ap.get_animation(c).length, 0.001)]), range(sk.get_bone_count()).map(func(i): return [sk.get_bone_name(i), sk.get_bone_rest(i).origin.snappedf(0.001)])]; if k != m: k.free()
			return str(l))
		ok(clips[0] == clips[1], who + ": its skeleton or its clips are not its light copy's")
	ok(parts == G.size(), "%s: %d parts, not %d" % [who, G.size(), parts]); m.free()
	var pics := Array(DirAccess.get_files_at(Ink.DIR + "towers/sun")).filter(func(f): return f.begins_with(who.get_file() + "_d") and f.ends_with(".png")) if who.begins_with("towers/") else []
	ok(suns.size() == pics.size(), "%s: %d shadow pictures, not %d" % [who, suns.size(), pics.size()])
	for i in mini(suns.size(), pics.size()):
		var im := Image.load_from_file(ProjectSettings.globalize_path(Ink.DIR + "towers/sun/%s_d%d.png" % [who.get_file(), i])); im.compress_from_channels(Image.COMPRESS_S3TC, Image.USED_CHANNELS_RG)
		ok(im.get_data() == suns[i].get_image().get_data(), "%s: shadow picture %d is an old one: import the model again" % [who, i])

static func _far(a: Color, b: Color) -> float: return maxf(maxf(absf(a.r - b.r), absf(a.g - b.g)), maxf(absf(a.b - b.b), absf(a.a - b.a)))
# {its three places: [[places, normals, smoothed normals, colours, uvs, bones]]}
static func _triangles(a: Array) -> Dictionary:
	var out := {}; var ix: PackedInt32Array = a[Mesh.ARRAY_INDEX]; var t: PackedFloat32Array = a[Mesh.ARRAY_TANGENT]; var bo = a[Mesh.ARRAY_BONES]
	for i in range(0, ix.size(), 3):
		var at := [0, 1, 2].map(func(k): return Vector3i((a[Mesh.ARRAY_VERTEX][ix[i + k]] * Pack.GRID).round())); var low := 0
		for k in 3: if at[k] < at[low]: low = k
		var v := [0, 1, 2].map(func(k): return ix[i + (k + low) % 3]); var key := [0, 1, 2].map(func(k): return at[(k + low) % 3])
		if not out.has(key): out[key] = []
		out[key].append([key, v.map(func(q): return a[Mesh.ARRAY_NORMAL][q]), v.map(func(q): return Vector3(t[q * 4], t[q * 4 + 1], t[q * 4 + 2])), v.map(func(q): return a[Mesh.ARRAY_COLOR][q]), v.map(func(q): return a[Mesh.ARRAY_TEX_UV][q]),
			v.map(func(q): return bo[q * 4]) if bo != null else []])
	return out
