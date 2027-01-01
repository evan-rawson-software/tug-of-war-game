# An Ink Legend model's parts, packed small (docs/ink-legend.md, "How the files are kept small"). godot/ink/tools/pack_import.gd writes them as Godot imports a model:
# the scene keeps its skeleton and clips, and its parts go into one piece, squeezed together, since they are much alike. open() gives them back.
extends RefCounted

const KEY := "ink_pack"
const GRID := 2048.0              # a corner's place is kept to 1/2048 of a tile or a metre

static func has(n: Node) -> bool: return n != null and n.has_meta(KEY)

# {part: its surface arrays}, in the order they stand in the model
static func open(n: Node) -> Dictionary:
	var k: Dictionary = n.get_meta(KEY); var raw: PackedByteArray = (k.z as PackedByteArray).decompress(k.size, FileAccess.COMPRESSION_ZSTD); var out := {}
	# every part's numbers of one kind lie one after another
	var V := 0; for p in k.parts: V += p[1]
	var o := 0
	var place := _floats(raw, o, V * 3); o += V * 12
	var normal := _ways(raw, o, V); o += V * 3
	var smooth := _ways(raw, o, V); o += V * 3
	var colour := Image.create_from_data(V, 1, false, Image.FORMAT_RGBA8, raw.slice(o, o + V * 4)); colour.convert(Image.FORMAT_RGBAF); o += V * 4
	var colours := colour.get_data().to_color_array()
	var uv := raw.slice(o, o + V * 8).to_vector2_array(); o += V * 8
	var places := place.to_byte_array().to_vector3_array()
	var four := Image.create_from_data(V, 1, false, Image.FORMAT_RGBF, smooth.to_byte_array()); four.convert(Image.FORMAT_RGBAF)      # (TANGENT has a fourth number, 1)
	var tangent := four.get_data().to_float32_array()
	var bones := PackedInt32Array(); var weights := PackedFloat32Array()
	if k.bones: bones = raw.slice(o, o + V * 16).to_int32_array(); o += V * 16; weights = _floats(raw, o, V * 4); o += V * 16
	var v := 0
	for p in k.parts:
		var c: int = p[1]; var a := []; a.resize(Mesh.ARRAY_MAX)
		a[Mesh.ARRAY_VERTEX] = places.slice(v, v + c); a[Mesh.ARRAY_NORMAL] = normal.slice(v, v + c); a[Mesh.ARRAY_TANGENT] = tangent.slice(v * 4, (v + c) * 4)
		a[Mesh.ARRAY_COLOR] = colours.slice(v, v + c); a[Mesh.ARRAY_TEX_UV] = uv.slice(v, v + c)
		if k.bones: a[Mesh.ARRAY_BONES] = bones.slice(v * 4, (v + c) * 4); a[Mesh.ARRAY_WEIGHTS] = weights.slice(v * 4, (v + c) * 4)
		var ix := raw.slice(o, o + p[2] * 4).to_int32_array(); o += p[2] * 4; var at := 0      # (each says how far it is from the one before)
		for i in ix.size(): at += ix[i]; ix[i] = at
		a[Mesh.ARRAY_INDEX] = ix; out[p[0]] = a; v += c
	return out

static func _floats(raw: PackedByteArray, at: int, n: int) -> PackedFloat32Array: return raw.slice(at, at + n * 4).to_float32_array()
# directions, a byte for each of x, y and z (-127 to 127, kept as 1 to 255)
static func _ways(raw: PackedByteArray, at: int, n: int) -> PackedVector3Array:
	var im := Image.create_from_data(n, 1, false, Image.FORMAT_RGB8, raw.slice(at, at + n * 3)); im.convert(Image.FORMAT_RGBF)
	return Transform3D(Basis.from_scale(Vector3.ONE * 255.0 / 127.0), Vector3.ONE * -128.0 / 127.0) * im.get_data().to_vector3_array()

# a tower's shadow pictures, one for each of its states ([]: it has none packed)
static func suns(n: Node) -> Array:
	if not n.has_meta(KEY) or not n.get_meta(KEY).has("sun"): return []
	var s: Dictionary = n.get_meta(KEY).sun; var raw: PackedByteArray = (s.z as PackedByteArray).decompress(s.size, FileAccess.COMPRESSION_ZSTD); var one: int = s.size / s.count
	return range(s.count).map(func(i): return ImageTexture.create_from_image(Image.create_from_data(s.w, s.h, false, s.format, raw.slice(i * one, (i + 1) * one))))
