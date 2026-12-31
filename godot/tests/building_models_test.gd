# Checks the light copies of the Warband buildings and tower, which the board and the battles draw (building_models.gd), against
# their full models: every building has both, the light one stays within its size, and its thin parts are whole: posts, poles,
# beams, spikes, chains. Cut the wrong way they shrink to slivers and what they held up floats (tools/blender/lod_cut.py).
# Ink Legend (docs/ink-legend.md, tools/blender/ink/BUILDINGS.md): every building and the gold mine has its full and its light model with its
# meta json and its picture of the sun's shadow; the shape is the game's, and near the ground nothing leaves its tiles; it has a body and
# what each element grows on it at each level; a look is one mesh for all who wear it; each thing a look shows changes something in it; and
# the unit at the door stands on its tiles.
#   -- list     prints a line for each model
# TOW_BUILDINGS_DIR in the environment: check another copy of assets/buildings/v2
extends "res://godot/tests/unit_models_test.gd"

const LONG := 0.25      # metres (a tile is one): shorter parts are not checked
const THIN := 0.6        # nor are walls and roofs: a thin part has less surface than this for each metre of its length
const NEAR := 0.04       # the light surface this close to the full one stands for it
const LEFT := 0.35       # a thin part keeps at least this much of its surface
const CELL := 0.25
const Looks := preload("res://godot/battle/unit_looks.gd")
const Shape := preload("res://godot/battle_ui/building_shape.gd")
const Trim := preload("res://godot/battle_ui/building_trim.gd")
const Mine := preload("res://godot/battle_ui/gold_mine.gd")
const Lent := preload("res://godot/battle/lent.gd")
const CT := preload("res://godot/ui/core/card_text.gd")
# metres an ink building may stand over the edge of its tiles, below knee height: its body hardly, the growths of an element a little (at level 10 the ground
# breaks open round it); and higher up (its eaves)
const LOW := 0.42
const OUT := 0.05
const OUT_KIT := 0.16
const SLIDE := 0.03        # and a corner of a light copy, cut from the full one, this much more
const INK_TRIS := [6000, 8000]     # the light copy's triangles in its own element, at level 1 and level 10

func run() -> bool:
	await process_frame      # (the settings, which name the art set, are not in the tree before)
	_ink()
	dir = "res://assets/buildings/v2"
	if OS.get_environment("TOW_BUILDINGS_DIR") != "": dir = OS.get_environment("TOW_BUILDINGS_DIR")
	for id in (GD.BUILDINGS + GD.COMMANDER_BUILDINGS + GD.UNIQUE_BUILDINGS).filter(func(b): return Lent.building(b.id) == "").map(func(b): return b.id):
		var got := []
		for path in [dir + "/%s.glb" % id, dir + "/lod/%s.glb" % id]:
			ok(FileAccess.file_exists(path), "%s: no %s" % [id, path])
			if not FileAccess.file_exists(path): continue
			var m := Model.new()
			m.read(path, true)
			ok(m.err == "", "%s does not read: %s" % [path, m.err])
			if m.err == "": got.append(m)
		if got.size() < 2: continue
		var L: Model = got[1]
		ok(L.tris <= 6500, "%s: light model has %d triangles" % [id, L.tris])
		ok(L.bytes <= 850 * 1024, "%s: light model is %d bytes" % [id, L.bytes])
		var n := _thin_parts(id, got[0], L)
		if "list" in args: print("%-10s triangles %5d full %4d light, %3d KB, %3d thin parts" % [id, got[0].tris, L.tris, L.bytes / 1024, n])
	_lent()
	return true

# a building without its own model stands in another's, which is there in every art set and was made for the same shape (lent.gd)
func _lent() -> void:
	var gs = root.get_node_or_null("GameSettings"); var art = gs.debug.art_set if gs else ""
	for def in GD.BUILDINGS.filter(func(b): return b.has("look")) + GD.UNIQUE_BUILDINGS + GD.COMMANDER_BUILDINGS:
		for a in ["ink", "warband", "classic"]:
			if gs: gs.debug.art_set = a
			ok(BM.has_model(def.id), "%s: nothing to draw it with in %s" % [def.id, a])
		var by := Lent.building(def.id)
		if by == "": continue
		# no building has just the tiles of some; then a smaller one is lent, so nothing stands on a neighbour's tiles
		ok(GD.DEF.has(by), "%s borrows %s, which isn't there" % [def.id, by])
		if not GD.DEF.has(by): continue
		var q := Shape.shape_of(GD.DEF[by]); var m := Shape.shape_of(def)
		var on: Array = CT.cells_of(GD.DEF[by], BM._turned(q.key, m.key))      # as Ink Legend turns it
		ok((on.reduce(func(b, c): return b.max(c), Vector2i.ZERO) == Vector2i(m.w - 1, m.h - 1) and on.all(func(c): return m.has.has(c))) or (q.w <= m.w and q.h <= m.h and m.has.size() == m.w * m.h) or q.cells.size() == 1, "%s borrows %s, which doesn't fit on its tiles" % [def.id, by])
		if def.get("unit") != null and Lent.unit(def.unit.name.to_lower().replace(" ", "_")) != "": ok(ResourceLoader.exists("res://assets/units/v2/lod/%s.glb" % BM._slug(def.unit.name)), def.id + ": no model for its unit")
	if gs: gs.debug.art_set = art
	# one made for the same tiles is turned onto them
	for x in [["##./###", "##./###", 0], [".#./###", ".#/##/.#", 3], [".#/.#/##", "#../###", 1], ["..#/###", "#../###", 0], ["..##/####", "####/###.", 2]]:
		ok(BM._turned(x[0], x[1]) == x[2], "%s stands on %s after %d quarter turns, not %d" % [x[0], x[1], x[2], BM._turned(x[0], x[1])])

# ---------- Ink Legend ----------
func _ink() -> void:
	var gs = root.get_node_or_null("GameSettings"); var art = gs.debug.art_set if gs else ""
	if gs: gs.debug.art_set = "ink"
	ok(BM.art() == "ink", "Ink Legend is the art drawn")
	for def in (GD.BUILDINGS + GD.COMMANDER_BUILDINGS + GD.UNIQUE_BUILDINGS).filter(func(b): return Lent.building(b.id) == "" or Ink.has_building(b.id)): if _ink_files(def.id): _ink_one(def)
	var Defs = preload("res://godot/battle/tools/hero_defs.gd")
	for def in Defs.all() + Defs.drafts().filter(func(b): return b.has("shape") and not GD.DEF.has(b.id)): if Ink.has_building(def.id) and _ink_files(def.id): _ink_one(def)
	if _ink_files("gold_mine"): _ink_mine()
	_ink_in_builds()
	if gs: gs.debug.art_set = art

func _ink_files(id: String) -> bool:
	var there := true
	for p in [Ink.building_path(id, true), Ink.building_path(id, false), Ink.DIR + "buildings/meta/%s.json" % id, Ink.DIR + "buildings/sun/%s.png" % id]:
		ok(FileAccess.file_exists(p), "Ink Legend %s: no %s" % [id, p])
		if not FileAccess.file_exists(p): there = false
	return there

func _ink_one(def: Dictionary) -> void:
	var who: String = "Ink Legend " + def.id
	var sh := Shape.shape_of(def); var F := Ink.source(Ink.building_path(def.id, true)); var L := Ink.source(Ink.building_path(def.id, false)); var J: Dictionary = L.meta
	ok(J.get("id") == def.id and J.get("shape") == sh.key, "%s was made for the shape %s; the game's is %s" % [who, J.get("shape"), sh.key])
	ok(J.get("element") == def.element and int(J.get("tier", -1)) == Looks.TIERS.get(def.rarity), "%s is not of the game's element or rarity" % who)
	for S in [F, L]:
		var w := who + (" full" if S == F else " light")
		ink_groups(w, S)
		var over := {}
		for g in S.groups:
			var kit: bool = g.begins_with("E_")
			for v in (S.groups[g][Mesh.ARRAY_VERTEX] as PackedVector3Array):
				var d := INF
				for c in sh.cells: var m := Shape.at(sh, c); d = minf(d, Vector2(maxf(absf(v.x - m.x) - 0.5, 0.0), maxf(absf(v.z - m.z) - 0.5, 0.0)).length_squared())
				d = sqrt(d); var most := OUT if v.y < LOW and not kit else (OUT_KIT if v.y < LOW or not kit else INF)
				most += 0.005 if S == F else SLIDE
				if d > most and d > over.get(g, [0.0])[0]: over[g] = [d, v]
		for g in over: ok(false, "%s: its %s stands %.2f m outside its tiles, at %s" % [w, g, over[g][0], (over[g][1] as Vector3).snappedf(0.01)])
	if not L.groups.has("base") or not F.groups.has("base"): return
	var tier := int(J.tier)
	for i in 2:
		var n: int = Ink.mesh(L, def.element, tier, i * 2, 1).surface_get_array_index_len(0) / 3
		ok(n <= INK_TRIS[i], "%s: light model has %d triangles at level %d" % [who, n, i * 9 + 1])
		if i == 0 and "list" in args: print("%-10s ink: %5d full %4d light, top %.2f" % [def.id, Ink.mesh(F, def.element, tier, 0, 1).surface_get_array_index_len(0) / 3, n, J.top])
	ok(Ink.sun_of(L)[0] != Ink._dark(), who + ": its shadow picture does not load")
	ok((Ink.sun_of(L)[0] as Texture2D).get_image().get_format() == Image.FORMAT_RGTC_RG, who + ": its shadow picture is not compressed as two channels")      # (Evan, 2026-12-23: "make sure the textures of the new 3d models are compressed")
	ok(absf(F.box.end.y - float(J.top)) < 0.12, "%s: its meta says it is %.2f m tall, it is %.2f" % [who, J.top, F.box.end.y])
	ink_looks(who, L, func(mi, team, el, t, lev, finish): Ink.wear_building(mi, L, team, el, t, lev, finish))
	# as the board shows it
	var on := func(o: Dictionary) -> Array:
		var n := BM.model(def.merged({"roll": o.roll}) if o.has("roll") else def, o); var mi: MeshInstance3D = n.get_node("Model/Still"); var g: MeshInstance3D = n.get_node_or_null("Model/Guard"); var tr: MeshInstance3D = n.get_node_or_null("Model/Trim")
		var out := [mi.mesh, mi.material_override, g.mesh if g else null, g.transform if g else null, tr.mesh if tr else null, n.get_meta("art"), n.get_node("Model").rotation.y, n.get_meta("tops")]
		n.free(); return out
	var a: Array = on.call({"team": 0}); var b: Array = on.call({"team": 0})
	ok(a[5] == "ink", who + " is not what the game draws")
	ok(range(5).all(func(i): return a[i] == b[i]), who + ": two alike on the board don't share their meshes and material")
	ok(on.call({"team": 1})[1] != a[1] and on.call({"team": 1})[0] == a[0], who + ": the enemy's has other colours, not another mesh")
	ok(on.call({"team": 0, "lv": 10})[0] != a[0], who + ": level 10 looks like level 1")
	ok(on.call({"team": 0, "roll": [25, 25]})[1] != a[1], who + ": a flawless one looks like a good one")
	# the side's colour is on the plinth's edge and one banner: the model's own, or one beside it until the path's standard stands there. Its roofs have its faction's
	var own := Ink.has_banner(L)
	ok((a[4] == null) == own and Ink.has_banner(F) == own and a[1].get_shader_parameter("team_cloth") == (1.0 if own else 0.0), who + ": one banner in the side's colour")
	ok(Ink.FACTIONS.has(def.faction) and a[1].get_shader_parameter("fac") == Ink._v(Ink.FACTIONS[def.faction][0]) and a[1].get_shader_parameter("team") == Ink._v(Ink.TEAMS[0][0]), who + ": its roofs in its faction's colour")
	ok(on.call({"team": 1})[1].get_shader_parameter("fac") == a[1].get_shader_parameter("fac"), who + ": the same roofs on the enemy's")
	var co: Array = on.call({"team": 3})
	ok(co[1].get_shader_parameter("fac") == co[1].get_shader_parameter("team") and co[1].get_shader_parameter("team") == Ink._v(Ink.Players.cloth(3)[0]) and co[4] == null, who + ": in co-op its player's colour all over")
	ok(Trim.ink(sh, 0, 2, "") != null and on.call({"team": 0, "lv": 2})[4] != on.call({"team": 0, "lv": 3})[4] and on.call({"team": 0, "lv": 4, "path": "A"})[4] != on.call({"team": 0, "lv": 4, "path": "B"})[4], who + ": its trim doesn't count its levels or show its path")
	for r in 4:
		var q: Array = on.call({"team": 0, "rot": r})
		ok(q[0] == a[0] and q[1].get_shader_parameter("turn") == r and is_equal_approx(q[6], -r * PI / 2), "%s: turned %d quarters, its shadows are not" % [who, r])
	ok(sh.cells.all(func(c): return a[7].has(c)) and a[7].size() == sh.cells.size() and a[7].values().all(func(h): return h >= BM.Y0 - 0.001 and h <= BM.Y0 + float(J.top) + 0.9), "%s: where a pointer finds it (%s)" % [who, a[7]])
	# the unit at its door, all of it over its tiles
	ok((a[2] != null) == (def.get("unit") != null and float((J.get("guard", [0, 0, 0, 1]) as Array)[3]) > 0.0), who + ": a spawner, and no other, shows its unit (none where the model's guard is 0 high)")
	if a[2] != null:
		var at: Vector3 = (a[3] as Transform3D).origin
		var d: float = sh.cells.map(func(c): var m := Shape.at(sh, c); return maxf(absf(at.x - m.x), absf(at.z - m.z))).min()
		ok(d <= 0.5, "%s: its unit stands off its tiles, at %s" % [who, at.snappedf(0.01)])
		ok(at.y >= BM.Y0 - 0.001 and at.y <= BM.Y0 + 1.6, "%s: its unit stands at a height of %.2f" % [who, at.y])

# the builds hold only the json files their filter names: without its meta a model has no hit frame, height, colours or shadow
func _ink_in_builds() -> void:
	var cfg := ConfigFile.new(); ok(cfg.load("res://export_presets.cfg") == OK, "export_presets.cfg reads")
	for sec in cfg.get_sections():
		if not cfg.has_section_key(sec, "include_filter"): continue
		var keep := str(cfg.get_value(sec, "include_filter")).split(",")
		for kind in DirAccess.get_directories_at(Ink.DIR):
			for f in DirAccess.get_files_at(Ink.DIR + kind + "/meta"):
				var path := (Ink.DIR + kind + "/meta/" + f).trim_prefix("res://")
				ok(Array(keep).any(func(p): return path.match(p.strip_edges())), "%s: the build leaves out %s" % [cfg.get_value(sec, "name"), path])

# the gold mine: each level shows more of it, or something else, than the one before
func _ink_mine() -> void:
	var m := Mine.new(); var seen := {}
	for lv in Mine.MAX + 1:
		m.set_level(lv, BM.TEAM[0])
		ok(m._art == "ink" and m._body.mesh != null and m._body.mesh.get_surface_count() == 1 and m._body.material_override != null, "the ink mine at level %d" % lv)
		ok(not seen.has(m._body.mesh.surface_get_array_len(0)), "the ink mine at level %d looks like another level" % lv)
		seen[m._body.mesh.surface_get_array_len(0)] = true
	var was := m._body.material_override
	m.set_level(Mine.MAX, BM.TEAM[1]); ok(m._body.material_override != was, "the enemy's ink mine has its own colours")
	m.free()

# checks every thin part of the full model; returns how many there are
func _thin_parts(id: String, F: Model, L: Model) -> int:
	# the light surface, by cells of space
	var cells := {}
	for V in L.faces:
		var l := _spread(V)
		for i in l[0].size(): cells.get_or_add(Vector3i((l[0][i] / CELL).floor()), []).append([l[0][i], l[1][i]])
	var n := 0
	for b in F.bones.size():
		var V: PackedVector3Array = F.faces[b]
		# the separate parts: triangles joined by a corner
		var at := PackedInt32Array(); var ids := {}
		for v in V: at.append(ids.get_or_add(Vector3i((v * 5000.0).round()), ids.size()))
		var up := PackedInt32Array(range(ids.size()))
		for i in range(0, V.size(), 3):
			var a := _top(up, at[i])
			for j in [i + 1, i + 2]: up[_top(up, at[j])] = a
		var parts := {}
		for i in range(0, V.size(), 3): parts.get_or_add(_top(up, at[i]), []).append_array([V[i], V[i + 1], V[i + 2]])
		for p in parts.values():
			var box := AABB(p[0], Vector3.ZERO); var full := 0.0
			for v in p: box = box.expand(v)
			for i in range(0, p.size(), 3): full += (p[i + 1] - p[i]).cross(p[i + 2] - p[i]).length() / 2.0
			var long := box.size.length()
			if long < LONG or full > THIN * long: continue
			n += 1
			var fp: PackedVector3Array = _spread(PackedVector3Array(p))[0]
			var near_it := box.grow(NEAR); var got := 0.0
			var c0 := Vector3i((near_it.position / CELL).floor()); var c1 := Vector3i((near_it.end / CELL).floor())
			for x in range(c0.x, c1.x + 1):
				for y in range(c0.y, c1.y + 1):
					for z in range(c0.z, c1.z + 1):
						if got >= LEFT * full: break
						for m in cells.get(Vector3i(x, y, z), []):
							if not near_it.has_point(m[0]): continue
							for q in fp:
								if q.distance_squared_to(m[0]) < NEAR * NEAR: got += m[1]; break
			ok(got >= LEFT * full, "%s: a %.2f m part of its %s near %s is all but gone from the light model (%d%% left)" % [id, long, F.bones[b], box.get_center().snappedf(0.1), roundi(100 * got / full)])
	return n

static func _top(up: PackedInt32Array, k: int) -> int:
	while up[k] != k: k = up[k]
	return k
