# Runs as Godot imports an Ink Legend model (the import_script in its .import file, written by tools/blender/ink/ink.py): packs its parts (godot/ink/pack.gd).
# They are read from the file itself, where they stand as Blender made them: Godot shuffles a part's corners as it imports it, and then it packs half again as big.
# A unit's full model leaves its skeleton and clips to its light copy, whose own are the same (ink.gd unit_scene()).
# In a tower's model go its shadow pictures too, sun/<name>_d<state>.png beside it: the same picture the graphics card is given, squeezed.
@tool
extends EditorScenePostImport

const Pack := preload("res://godot/ink/pack.gd")

var b: PackedByteArray      # the file
var j: Dictionary           # what it says is in it
var from: int               # where its numbers start

func _post_import(root: Node) -> Object:
	b = FileAccess.get_file_as_bytes(get_source_file()); var n := b.decode_u32(12); j = JSON.parse_string(b.slice(20, 20 + n).get_string_from_utf8()); from = 28 + n
	var nodes := root.find_children("*", "MeshInstance3D", true, false); var mesh_of := {}; var bones := false
	for q in j.nodes: if q.has("mesh"): mesh_of[q.name] = j.meshes[q.mesh]; bones = bones or q.has("skin")
	for mi in nodes: if not mesh_of.has(String(mi.name)) or mesh_of[String(mi.name)].primitives.size() != 1: return _cannot(root, mi.name)
	if bones and j.skins.any(func(s): return s.joints.map(func(i): return j.nodes[int(i)].name) != range(nodes[0].skin.get_bind_count()).map(func(i): return String(nodes[0].skin.get_bind_name(i)))): return _cannot(root, "skeleton")
	var parts := []; var S := []; for i in 8: S.append(PackedByteArray())      # a stream for each kind of number
	for mi in nodes:
		var p: Dictionary = mesh_of[String(mi.name)].primitives[0]; var A: Dictionary = p.attributes; var V := _read(A.POSITION, 5126, 12).to_vector3_array(); var c := V.size()
		for i in c: V[i] = (V[i] * Pack.GRID).round() / Pack.GRID + Vector3.ZERO
		S[0].append_array(V.to_byte_array())
		for w in [["NORMAL", 1], ["TANGENT", 2]]:
			var im := Image.create_from_data(c, 1, false, Image.FORMAT_RGBA8, _read(A[w[0]], 5120, 4)); im.convert(Image.FORMAT_RGB8); var d := im.get_data()
			for i in d.size(): d[i] = (d[i] + 128) & 255
			S[w[1]].append_array(d)
		S[3].append_array(_read(A.COLOR_0, 5121, 4))
		var u := _read(A.TEXCOORD_0, 5123, 4); var U := PackedFloat32Array(); U.resize(c * 2)
		for i in c * 2: U[i] = u.decode_u16(i * 2) / 65535.0
		S[4].append_array(U.to_byte_array())
		if bones:
			var jo := _read(A.JOINTS_0, 5121, 4); var we := _read(A.WEIGHTS_0, 5121, 4); var J := PackedInt32Array(); var W := PackedFloat32Array(); J.resize(c * 4); W.resize(c * 4)
			for i in c * 4: J[i] = jo[i]; W[i] = we[i] / 255.0
			S[5].append_array(J.to_byte_array()); S[6].append_array(W.to_byte_array())
		var wide := int(j.accessors[p.indices].componentType) == 5125; var ix := _read(p.indices, 5125 if wide else 5123, 4 if wide else 2); var step := PackedInt32Array(); step.resize(ix.size() / (4 if wide else 2)); var last := 0
		for i in step.size():
			var k: int = i + [0, 1, -1][i % 3]      # (Godot's front faces wind the other way)
			var v := ix.decode_u32(k * 4) if wide else ix.decode_u16(k * 2)
			step[i] = v - last; last = v
		S[7].append_array(step.to_byte_array())
		parts.append([String(mi.name), c, step.size()])
	var all := PackedByteArray(); for s in S: all.append_array(s)
	var pack := {"parts": parts, "bones": bones, "size": all.size(), "z": all.compress(FileAccess.COMPRESSION_ZSTD)}
	for mi in nodes:
		if bones and mi.name == "base": mi.mesh = null      # the one that wears a unit's looks, on its skeleton
		else: mi.get_parent().remove_child(mi); mi.free()
	var dir := get_source_file().get_base_dir()
	if bones and not dir.ends_with("/lod") and FileAccess.file_exists(dir + "/lod/" + get_source_file().get_file()):
		for c in root.get_children(): root.remove_child(c); c.free()
	_suns(pack)
	root.set_meta(Pack.KEY, pack)
	return root

# left as Godot made it, which the game can read too
func _cannot(root: Node, what: String) -> Node:
	push_error("%s: %s can't be packed" % [get_source_file(), what]); return root

# an accessor's bytes, which pack() in ink.py lays one after another
func _read(i: int, type: int, one: int) -> PackedByteArray:
	var a: Dictionary = j.accessors[i]; var v: Dictionary = j.bufferViews[a.bufferView]; var o: int = from + int(v.get("byteOffset", 0)) + int(a.get("byteOffset", 0))
	assert(int(a.componentType) == type and int(v.get("byteStride", one)) == one)
	return b.slice(o, o + int(a.count) * one)

func _suns(pack: Dictionary) -> void:
	var src := get_source_file(); var raw := PackedByteArray(); var im: Image; var i := 0
	while src.contains("/towers/"):
		var p := src.get_base_dir() + "/sun/%s_d%d.png" % [src.get_file().get_basename(), i]
		if not FileAccess.file_exists(p): break
		im = Image.load_from_file(ProjectSettings.globalize_path(p)); im.compress_from_channels(Image.COMPRESS_S3TC, Image.USED_CHANNELS_RG); raw.append_array(im.get_data()); i += 1
	if i: pack.sun = {"count": i, "w": im.get_width(), "h": im.get_height(), "format": im.get_format(), "size": raw.size(), "z": raw.compress(FileAccess.COMPRESSION_ZSTD)}
