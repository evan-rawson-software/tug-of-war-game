# The hero buildings as the game's data has them, and until it does, as tools/blender/ink/heroes.json does: a hero's model may be in the
# game's files before its rules are. For tests and tools only.
extends RefCounted

const GD := preload("res://godot/sim/game_data.gd")
const FILE := "res://tools/blender/ink/heroes.json"

static func all() -> Array:
	GD.ensure()
	return JSON.parse_string(FileAccess.get_file_as_string(FILE)).map(func(b):
		if GD.DEF.has(b.id): return GD.DEF[b.id]
		GD._measure(b); return b)

static func slug(b: Dictionary) -> String: return String(b.unit.name).to_lower().replace(" ", "_")
