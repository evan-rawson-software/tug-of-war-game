# The scenes of the run's stops in Ink Legend (godot/ui/stage/stops.gd, place.gd, props.gd): each stands on its place, with every prop it asks for; a
# place stays while scenes of the same stop follow each other; the older art sets keep the painted scenes; and a battle gets the world for itself.
extends "res://godot/tests/test.gd"

const Stage := preload("res://godot/ui/stage/stage.gd")
const Place := preload("res://godot/ui/stage/place.gd")
const Props := preload("res://godot/ui/stage/props.gd")
const Deal := preload("res://godot/battle/lands/ink/deal.gd")
const Ink := preload("res://godot/ink/ink.gd")

# once the tree runs: the scenes read the settings
func _initialize() -> void:
	(func(): super._initialize()).call_deferred()

func run() -> bool:
	for p in Place.PLACES:
		ok(Place.LIGHTS.has(Place.PLACES[p].light), p + " has a light")
		for layer in ["far", "near", "path", "back"]:
			for id in Place.PLACES[p][layer]: ok({"far": Deal.Far, "near": Deal.Near, "path": Deal.Path, "back": Deal.Back}[layer].SECTIONS.has(id.trim_prefix("~")), "%s: %s section %s" % [p, layer, id])
	var gs: Node = root.get_node("GameSettings"); var had = gs.debug.art_set
	gs.debug.art_set = "ink"
	var s := Stage.new(); root.add_child(s)
	var defs := GD.DEF.values().filter(func(d): return d.get("unit") != null).slice(0, 8)
	var wares := defs.map(func(d): return {"kind": "building", "def": d, "id": d.id, "sold": false})
	var all := {"anvil": {"defs": defs}, "market": {"items": wares}, "event": {"def": defs[0]}, "vat": {"defs": defs.slice(0, 2)}, "spoils": {"defs": defs.slice(0, 3)}, "camp": {}, "war": {"defs": defs.slice(0, 5), "enemy_factions": ["Orcs"]}, "end": {"won": true}}
	for n in all:
		s.show_scene(n, all[n], "a")
		ok(s._place != null and s._place.place == s.Stops.place_of(n, all[n]), n + " stands on its place")
		var many := 0
		for m in s._root.find_children("*", "MeshInstance3D", true, false):
			if m.mesh == null or m.mesh.get_surface_count() == 0: ok(false, "%s: %s has no mesh" % [n, m.name])
			many += 1
		ok(many > 6, "%s has its props (%d)" % [n, many])
		var seen: int = s._root.get_children().filter(func(c): return c.has_meta("real")).size()
		ok(seen == {"anvil": 7, "market": 8, "event": 1, "vat": 2, "spoils": 3, "camp": 0, "war": 5, "end": 0}[n], "%s shows the buildings it is given (%d)" % [n, seen])
		ok(s.env.tonemap_mode == Environment.TONE_MAPPER_LINEAR, n + " has the ink's light")
	# the same stop with something else on show keeps its ground; another one gets its own
	s.show_scene("market", {"items": wares}, "b"); var was = s._place
	wares[0].sold = true; s.show_scene("market", {"items": wares}, "c")
	ok(s._place == was and s._root.get_children().filter(func(c): return c.has_meta("real")).size() == 7, "a sold ware goes, the market stays")
	s.show_scene("end", {"won": false}, "d"); ok(s._place != was and s._place.place == "lost", "the lost run's end has a place of its own")
	s.show_scene("spoils", {"relics": [GD.RUN.RELICS[0].id, GD.RUN.RELICS[1].id]}, "e"); ok(s._root.find_children("*", "Sprite3D", true, false).size() == 2, "relics show as they look")
	s.hide_stage(); ok(s._place == null and s._we.get_parent() == null, "a battle gets the world to itself")
	# props: every group of every set is there and in the colours its file gives
	for f in DirAccess.get_files_at(Props.DIR + "meta"):
		var S := Ink.source(Props.DIR + f.replace(".json", ".glb")); ok(S.groups.size() == S.meta.groups.size() and S.meta.has("palette"), f + ": its props and colours")
	# the older sets keep the painted scenes
	gs.debug.art_set = "warband"
	for n in ["anvil", "market"]: s.show_scene(n, all[n], "w"); ok(s._place == null and s.env.tonemap_mode == Environment.TONE_MAPPER_FILMIC and s._root.get_child_count() > 3, n + " as it was in the older art")
	gs.debug.art_set = had
	s.free()
	return true
