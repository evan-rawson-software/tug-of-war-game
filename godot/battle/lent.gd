# A building without a model yet (the Dragonkin and Tidefolk, a unique one or a commander's own) and its unit are drawn with another's models until they have their own: "look" in game_data.json
# is the id of the building that lends them: one with the same tiles, also when turned (building_models.gd _turned). Their own files go before it. The ones made so
# far are Ink Legend's only, so "look" stays for the other two art sets.
extends RefCounted

const GD := preload("res://godot/sim/game_data.gd")

# the building whose model this one stands in for, "" for none
static func building(id: String) -> String:
	GD.ensure()
	return str(GD.DEF[id].get("look", "")) if GD.DEF.has(id) else ""

# the same for a unit, by its model's name ("white_stag" -> "rimehorn")
static func unit(slug: String) -> String:
	GD.ensure()
	for b in GD.BUILDINGS + GD.UNIQUE_BUILDINGS + GD.COMMANDER_BUILDINGS + GD.HERO_BUILDINGS:
		if b.get("unit") != null and b.unit.has("look") and _slug(b.unit.name) == slug: return _slug(GD.DEF[b.unit.look].unit.name)
	return ""

static func _slug(name: String) -> String:
	return name.to_lower().strip_edges().replace(" ", "_")
