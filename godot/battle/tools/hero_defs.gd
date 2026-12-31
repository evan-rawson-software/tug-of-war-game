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

# the buildings of factions whose rules are still being made (tools/blender/ink/factions.json), but for those the game's data has by now, by id
# or by unit. One whose shape isn't settled has none
static func drafts() -> Array:
	GD.ensure()
	var units := {}
	for b in GD.DEF.values(): if b.get("unit") != null: units[b.unit.name] = true
	for u in GD.SUMMONS.values(): units[u.name] = true
	return JSON.parse_string(FileAccess.get_file_as_string("res://tools/blender/ink/factions.json")).filter(func(b):
		if GD.DEF.has(b.id) or b.get("unit") != null and units.has(b.unit.name): return false
		if b.has("shape"): GD._measure(b)
		return true)

static func slug(b: Dictionary) -> String: return String(b.unit.name).to_lower().replace(" ", "_")
