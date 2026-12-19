# Co-op messages on the wire: a Dictionary as Godot's own binary Variant encoding (var_to_bytes, no objects), so whole
# numbers stay int and the rest stay float exactly as the host has them (JSON would turn every number into a float).
# Big messages (a player's view carries their whole run and the map) are gzipped. First byte: 0 plain, 1 gzipped.
extends RefCounted

const ZIP_FROM := 1200

static func encode(msg: Dictionary) -> PackedByteArray:
	var raw := var_to_bytes(msg)
	var out := PackedByteArray()
	if raw.size() >= ZIP_FROM:
		var z := raw.compress(FileAccess.COMPRESSION_GZIP)
		out.append(1)
		out.append_array(PackedByteArray([raw.size() & 0xFF, (raw.size() >> 8) & 0xFF, (raw.size() >> 16) & 0xFF, (raw.size() >> 24) & 0xFF]))
		out.append_array(z)
	else:
		out.append(0)
		out.append_array(raw)
	return out

# null for anything that isn't a message this game sent
static func decode(b: PackedByteArray):
	if b.size() < 2:
		return null
	var raw: PackedByteArray
	if b[0] == 1:
		if b.size() < 6:
			return null
		var n: int = b[1] | (b[2] << 8) | (b[3] << 16) | (b[4] << 24)
		if n <= 0 or n > 16 * 1024 * 1024:
			return null
		raw = b.slice(5).decompress(n, FileAccess.COMPRESSION_GZIP)
	elif b[0] == 0:
		raw = b.slice(1)
	else:
		return null
	var v = bytes_to_var(raw)   # bytes_to_var never makes objects
	return v if typeof(v) == TYPE_DICTIONARY else null
