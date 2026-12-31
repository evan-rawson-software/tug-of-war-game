# The building models: the Classic ones' shapes come from data/building_parts.json, and this file adds the team-coloured
# plinth edge and, from building_trim.gd, what shows a building's level and upgrade path (the node "Trim"). The plinth is
# cut to the building's shape (building_shape.gd); a model made for a plain box before there were shapes is fitted on it.
#
# model(def, o) returns a new Node3D: the building on its plinth, the middle of its shape's box at the origin, one tile =
# one unit, the front facing +z. o: {lv, team (0, 1, a co-op player's number or -1 for none), rot (quarter turns clockwise), path, full (the
# full Warband model instead of its light copy, for close-ups), no_guard (leave out the unit at the door), classic,
# open (The Golden Egg once it has hatched), roll (show a top roll as its units do, with a bright edge, gems and a light over it: unit_looks.gd; the light's height)}.
# Meshes are cached per look, so many copies cost one mesh each. animate(node, t) moves the flames, orbs and halos.
#
# Warband art (docs/art-sets.md "Warband buildings and tower"; the art set is battle_units.gd's wanted_art()): the
# plinth, team edge and level trim stay, and the building itself is its Blender model, assets/buildings/v2/lod/<id>.glb
# (the full one with o.full), set on the plinth's top (0.165). Its meta json's shape says which shape it was made for: the
# building's own, and it is used as it is, or none, and it is fitted like the Classic ones. The meta also gives the top (labels, the level crown's height) and the crest (where
# the crown floats). A spawner also shows one of its own units at the front left of the plinth (the unit's Warband light
# copy, 0.85 tall). Every model is drawn still (each vertex follows one bone, made in its rest pose),
# its mesh copied once without the skin and merged into the look's one mesh. Materials named Team... take the team
# colour, Glow... the element's glow (shaders/warband_paint.gdshader). A building whose file is missing or fails to load
# is drawn the Classic way; one with no meta takes its height from the model. The towers are battle_tower.gd's.
extends RefCounted

const Kit := preload("res://godot/battle/battle_kit.gd")
const PARTS_PATH := "res://godot/battle_ui/data/building_parts.json"
const SHADER := preload("res://godot/battle_ui/shaders/building_paint.gdshader")
const WB_SHADER := preload("res://godot/battle_ui/shaders/warband_paint.gdshader")
const Shape := preload("res://godot/battle_ui/building_shape.gd")
const Trim := preload("res://godot/battle_ui/building_trim.gd")
const BU := preload("res://godot/battle/battle_units.gd")
const Looks := preload("res://godot/battle/unit_looks.gd")
const Ink := preload("res://godot/ink/ink.gd")
const Lent := preload("res://godot/battle/lent.gd")
const WB_DIR := "res://assets/buildings/v2/"
const Y0 := 0.165            # the plinth's top, where a Warband model's origin goes
const GUARD_H := 0.85        # the unit at the door: most of a tile tall

const EGLOW := {"Fire": "#ffa040", "Frost": "#bdf0ff", "Storm": "#e4d6ff", "Earth": "#c8f07a", "Shadow": "#c79cff", "Light": "#fff3b0", "Aether": "#8df5d0"}
const NIGHT := 0.78           # how far an Aether building's own paint is turned to night sky; the unit at its door is all night
static var TEAM := ["#3d6fd6", "#cc4538"]   # the plinth edge and pennants; Colourblind-safe: ["#2f7fd8", "#e39400"]
const SAFE_FOE := "#e39400"
# a side's colour, and the side whose it is: 0 yours, 1 the enemy's, 2 and up a co-op player's (player_colors.gd)
static func hex_of(side: int) -> String: return TEAM[maxi(side, 0)] if side < Ink.Players.FIRST else Ink.Players.cloth(side)[0]
static func side_of(hex: String) -> int:
	var p := Ink.Players.of_hex(hex)
	return p if p >= 0 else (0 if hex == TEAM[0] else 1)
const GOLD := "#e3b24f"
const WOOD_D := "#6a4428"

static var _parts := {}
static var _cache := {}       # look key -> {mesh, moving: [[anim, Transform3D, mesh]], top}
static var _mats := {}
static var _tall := {}        # building, model and guard -> _tops()
static var _haze: Material
static var _wb := {}          # glb path -> {path, parts: [{mesh, kind, tex}], aabb, h} or {} when it failed
static var _wb_tex := {}      # texture key -> the model's painted texture
static var _wb_meta := {}     # building id -> its meta json ({} when missing)
static var failed := {}       # glb path -> why it didn't load (a Warband building drawn the Classic way)
static var load_usec := 0     # time spent loading Warband files

# the art set drawn: "warband" or "classic" (the command line's --art=, else Settings > Debug)
static func art() -> String:
	return BU.wanted_art()

static func _load() -> void:
	if not _parts.is_empty(): return
	var f := FileAccess.open(PARTS_PATH, FileAccess.READ)
	if f == null:
		push_error("missing " + PARTS_PATH)
		return
	_parts = JSON.parse_string(f.get_as_text())

static func has_model(id: String) -> bool:
	return _own(_drawn(id))
static func _own(id: String) -> bool:
	_load()
	return _parts.has(id) or not _meta(id).is_empty() or _inked(id)

# the building whose model is drawn for this one: its own, or without one the building that lends it (lent.gd)
static func _drawn(id: String) -> String:
	var by := Lent.building(id)
	return id if by == "" or _own(id) else by

# whether a building is drawn with its Warband model: with Warband art, with Ink Legend's where it has no model of that yet, and
# always for the Beastkin and Automata, which have no Classic drawing
static func _painted(id: String) -> bool:
	return art() != "classic" or (not _parts.has(id) and not _meta(id).is_empty())

# how tall a building stands (tile units, before the board's scale), for labels and badges over it
static func top_of(def: Dictionary) -> float:
	_load()
	var id: String = _drawn(str(def.get("base", def.id)))
	if _inked(id): return Y0 + _ink_top(id)
	var p = _parts.get(id, _parts.get("h_earth"))
	if _painted(id):
		var W := _warband(id, false)
		if not W.is_empty(): return Y0 + _wb_top(id, W) * (1.0 if _made_for(id, def) else float(Shape.fit(id, def).sy))
	return Y0 + (float(p.s.top) - Y0) * float(Shape.fit(id, def).sy)

# The Golden Egg has hatched: from the round its Dragon comes on, in the building phase before it too
static func hatched(st: Dictionary, def: Dictionary) -> bool:
	var at := int(def.unit.get("traits", {}).get("hatch", 0)) if def.get("unit") != null else 0
	return at > 0 and int(st.get("round", 0)) >= at

# whether a Warband model stands on the building's tiles as it is: it was made for just them, or (lent.gd) for some of them in the same box
static func _made_for(id: String, def: Dictionary) -> bool:
	var mine: String = str(_meta(id).get("shape", "")); var key: String = Shape.shape_of(def).key
	return mine.length() == key.length() and range(key.length()).all(func(i): return mine[i] == key[i] or (mine[i] == "." and key[i] == "#"))

static func model(def: Dictionary, o: Dictionary = {}) -> Node3D:
	_load()
	var id: String = _drawn(str(def.get("base", def.id)))
	var wid := id
	if not _parts.has(id): id = "d_storm" if def.kind == "aura" else "h_earth"
	var lv: int = clampi(int(o.get("lv", 1)), 0, 12)
	var team: int = int(o.get("team", -1))
	var path: String = str(o.get("path", "")) if o.get("path") != null else ""
	if _inked(wid) and not o.get("classic", false): return _ink_model(wid + "_open" if o.get("open", false) and _inked(wid + "_open") else wid, def, lv, team, path, o)
	var wb := {}
	var guard := ""
	if _painted(wid) and not (o.get("classic", false) and _parts.has(wid)):
		wb = _warband(wid, bool(o.get("full", false)))
		if def.get("unit") != null and not o.get("no_guard", false): guard = _slug(str(def.unit.name))
	var key := "%s|%s|%s|%d|%s|%s|%s|%s" % [id, Shape.shape_of(def).key, def.faction, team, def.element, TEAM[0], wb.get("path", ""), guard]
	if not _cache.has(key): _cache[key] = _build(id, def, team, wb if wb.is_empty() else {"M": wb, "id": wid}, guard)
	var c: Dictionary = _cache[key]
	var root := Node3D.new(); root.name = "Building"
	root.set_meta("art", "warband" if not wb.is_empty() else "classic")
	var g := Node3D.new(); g.name = "Model"; root.add_child(g)
	var mi := MeshInstance3D.new(); mi.mesh = c.mesh; mi.name = "Still"; g.add_child(mi)
	for m in c.moving:
		var n := Node3D.new(); n.transform = m[1]; n.set_meta("anim", m[0]); n.set_meta("y0", m[1].origin.y); n.set_meta("seed", randf() * 6.0)
		var mm := MeshInstance3D.new(); mm.mesh = m[2]; mm.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		n.add_child(mm); g.add_child(n)
	g.rotation.y = -int(o.get("rot", 0)) * PI / 2
	root.set_meta("top", c.top)
	root.set_meta("tops", c.tops)
	root.set_meta("crest", c.crest)               # where the level crown floats over, unturned
	root.set_meta("trim_h", Trim.height(lv))      # how much the crown stands over "top"
	var trim := Trim.node(Shape.shape_of(def), int(o.get("rot", 0)), lv, path, hex_of(team), str(def.element), float(c.top), c.crest, c.mesh)
	if trim != null: root.add_child(trim)
	var made := Looks.made_of(def.get("roll")) if o.has("roll") else 0
	if made >= Looks.MASTER:
		if not c.has("hull"): c.hull = Looks.hull_of(c.mesh, false)
		var e := MeshInstance3D.new(); e.name = "Edge"; e.mesh = c.hull; e.material_override = Looks.edge(made, 0, 1.4)
		e.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		g.add_child(e)
		var cr := Looks.crown(made, 0.42, float(o.roll), randf())
		cr.position.y = c.top + 0.2
		root.add_child(cr)
	return root

# moves a model's flames, orbs and halos; calm: still
static func animate(root: Node3D, t: float, calm := false) -> void:
	if root.get_meta("art", "") == "ink": Ink.set_calm(calm); return      # its shaders move it
	Trim.set_calm(root, calm)
	var g := root.get_node_or_null("Model")
	if g == null: return
	for n in g.get_children():
		if not n.has_meta("anim"): continue
		var a: String = n.get_meta("anim"); var s: float = n.get_meta("seed")
		if calm: continue
		match a:
			"flame": n.scale = Vector3(1, 1 + sin(t * 13 + s) * 0.15, 1)
			"bob": n.position.y = n.get_meta("y0") + sin(t * 2 + s * 0.7) * 0.06; n.rotation.y = t * 0.8
			"spinBob": n.rotation.y = t; n.position.y = n.get_meta("y0") + sin(t * 2 + s) * 0.15
			"drift": n.rotation.y = t * 0.45 + s; n.position.y = n.get_meta("y0") + sin(t * 1.1 + s) * 0.05
			"spin": n.rotation.y = t * 1.2
			"pulse": n.scale = Vector3.ONE * (1 + 0.14 * sin(t * 5 + s))

# ---------- building one look ----------
static func _build(id: String, def: Dictionary, team: int, wb := {}, guard := "") -> Dictionary:
	var P: Dictionary = _parts[id]
	var sh := Shape.shape_of(def)
	var still := []          # [Mesh, Transform3D, paint]
	var groups := []         # per moving group: [anim, Transform3D, parts]
	var s: Dictionary = P.s
	var aether: bool = def.element == "Aether"
	still.append([Shape.slab(sh, 0.05, 0.0, 0.14), Transform3D(), _p("#8f8372", "stone")])
	still.append([Shape.slab(sh, 0.1, 0.13, Y0), Transform3D(), _p("#b3a48c", "stone")])
	if wb.is_empty():
		var ft := Shape.fit(id, def)
		var fit: Transform3D = ft.xf * Transform3D(Basis(), Vector3(0, -Y0, 0))
		# a moving group's node is animated by its scale and turn, so the fit goes into its parts and only its place into the node
		var within := []
		for m in P.moving:
			var gx := _xf(m[1])
			groups.append([m[0], Transform3D(gx.basis, fit * gx.origin), []])
			within.append(Transform3D(gx.basis.inverse() * fit.basis * gx.basis, Vector3.ZERO))
		# the recorded model's first two parts are its old plinth
		for i in range(2, P.parts.size()):
			var p: Array = P.parts[i]
			var mesh := _shape(p[0], p[1])
			if mesh == null: continue
			if int(p[4]) < 0: still.append([mesh, fit * _xf(p[3]), p[2]])
			else: groups[int(p[4])][2].append([mesh, within[int(p[4])] * _xf(p[3]), p[2]])
		var cr: Array = s.get("crest", [0, s.top, 0])
		var c1: Vector3 = fit * Vector3(cr[0], cr[1], cr[2])
		s = {"top": Y0 + (float(s.top) - Y0) * float(ft.sy), "crest": [c1.x, c1.y, c1.z]}
		Shape.yard(still, sh, ft.empty, def.faction, EGLOW.get(def.element, "#ffffff"), _dodeca(0.4))
	var tcol: String = hex_of(team)
	var gcol: String = EGLOW.get(def.element, "#ffffff")
	if not wb.is_empty():
		var M: Dictionary = wb.M
		var meta: Dictionary = _meta(wb.id)
		var top := _wb_top(wb.id, M)
		var c = meta.get("crest")
		var own := _made_for(wb.id, def)
		var wx: Transform3D = Transform3D(Basis(), Vector3(0, Y0, 0)) if own else Shape.fit(wb.id, def).xf
		var c1: Vector3 = wx * (Vector3(float(c[0]), float(c[1]), float(c[2])) if c is Array and c.size() == 3 else Vector3(0, top, 0))
		s = {"top": (wx * Vector3(0, top, 0)).y, "crest": [c1.x, c1.y, c1.z]}
		_wb_parts(still, M, wx, tcol, gcol, NIGHT if aether else 0.0)
	if guard != "":
		var U := _unit_model(guard)
		if not U.is_empty():
			# the unit at the door: at the front left corner of the front row's leftmost tile, facing out a little to the
			# right; it turns with the building
			var at := Transform3D(Basis(Vector3.UP, 0.35).scaled(Vector3.ONE * (GUARD_H / float(U.h))), Shape.at(sh, sh.front, Y0) + Vector3(-0.25, 0, 0.28))
			_wb_parts(still, U, at, tcol, gcol, 1.0 if aether else 0.0)
	var tk := "%s|%s|%s" % [id, wb.M.path if not wb.is_empty() else "", guard]
	if not _tall.has(tk): _tall[tk] = _tops(sh, _bake(still))
	if team >= 0: still.append([Shape.slab(sh, 0.025, 0.0, 0.05), Transform3D(), _p(hex_of(team), "cloth")])
	if aether: groups.append(_stars(s))
	var moving := []
	for gr in groups:
		if gr[2].size(): moving.append([gr[0], gr[1], _bake(gr[2])])
	return {"mesh": _bake(still), "moving": moving, "top": float(s.top), "tops": _tall[tk], "crest": Vector3(s.crest[0], s.crest[1], s.crest[2])}

# how high the model stands on each tile: {tile: height} (a pointer is tested against these, so a notch or a hole is open)
static func _tops(sh: Dictionary, mesh: ArrayMesh) -> Dictionary:
	var out := {}
	for c in sh.cells: out[c] = Y0
	for i in mesh.get_surface_count():
		for v in (mesh.surface_get_arrays(i)[Mesh.ARRAY_VERTEX] as PackedVector3Array):
			var c := Vector2i(roundi(v.x + (sh.w - 1) / 2.0), roundi(v.z + (sh.h - 1) / 2.0))
			if out.has(c) and v.y > out[c]: out[c] = v.y
	return out

static func _xf(a: Array) -> Transform3D:
	return Transform3D(Basis(Vector3(a[0], a[1], a[2]), Vector3(a[3], a[4], a[5]), Vector3(a[6], a[7], a[8])), Vector3(a[9], a[10], a[11]))

static func _p(hex: String, k: String) -> Array: return ["p", hex, k]
static func _g(hex: String) -> Array: return ["g", hex]

# an Aether building's mark at any level: small stars that slowly circle its top
static func _stars(s: Dictionary) -> Array:
	var parts := []
	var c: Array = s.get("crest", [0, s.top, 0])
	var n := 4
	for i in n:
		var a := TAU * i / n; var r := 0.44 + 0.08 * (i % 2)
		var at := Transform3D(Basis(Vector3.UP, a), Vector3(sin(a) * r, 0.1 * (i % 2) - 0.05, cos(a) * r))
		var k := 0.16 if i % 2 == 0 else 0.11
		for b in [Vector3(0.22, 1.0, 0.22), Vector3(1.0, 0.22, 0.22), Vector3(0.22, 0.22, 1.0)]:
			parts.append([_octa(1.0), at * Transform3D(Basis.from_scale(b * k), Vector3.ZERO), _g("#a8ffe2")])
	return ["drift", Transform3D(Basis(), Vector3(c[0], float(c[1]) - 0.05, c[2])), parts]

# ---------- Ink Legend ----------
# docs/ink-legend.md: the model shows its element, its level and its roll itself (ink.gd wear_building()), and stands on a plinth of its own that has the
# team's edge. Its unit stands at the door in the same look, a trim (building_trim.gd ink()) counts the levels and shows the path.
static var _inks := {}        # building id -> whether it has an ink model
static func _inked(id: String) -> bool:
	if art() != "ink": return false
	if not _inks.has(id): _inks[id] = Ink.has_building(id) and Ink.source(Ink.building_path(id, false)).groups.has("base")      # (no: drawn the Warband way)
	return _inks[id]

static func _ink_top(id: String) -> float:
	var S := Ink.source(Ink.building_path(id, false))
	return float(S.meta.get("top", S.box.end.y))

static func _ink_model(id: String, def: Dictionary, lv: int, team: int, path: String, o: Dictionary) -> Node3D:
	var S := Ink.source(Ink.building_path(id, bool(o.get("full", false))))
	var sh := Shape.shape_of(def)
	var side := Ink.team_no(team, TEAM[1] == SAFE_FOE)
	var el := str(def.element) if Ink.ECOL.has(str(def.element)) else str(S.meta.get("element", "Light"))
	var tier: int = Looks.TIERS.get(str(def.get("rarity")), int(S.meta.get("tier", 0))); var lev := Ink.lev_of(Looks.stage_of(lv))
	var finish := Ink.finish_of(Looks.made_of(def.get("roll")) if o.has("roll") else 0)
	var rot := posmod(int(o.get("rot", 0)), 4)
	var turn := _turned(str(S.meta.get("shape", "")), sh.key); var tb := Basis(Vector3.UP, -turn * PI / 2)
	var top := Y0 + float(S.meta.get("top", S.box.end.y)); var cr: Array = S.meta.get("crest", [0, top - Y0, 0])
	var root := Node3D.new(); root.name = "Building"
	root.set_meta("art", "ink")
	var g := Node3D.new(); g.name = "Model"; g.rotation.y = -rot * PI / 2; root.add_child(g)
	var mi := MeshInstance3D.new(); mi.name = "Still"; mi.position.y = Y0; mi.basis = tb; g.add_child(mi)
	var fa := str(def.get("faction", "")) if team < Ink.Players.FIRST else ""      # in co-op the roofs say whose it is (Evan, 2026-12-28: "color coded by player")
	Ink.wear_building(mi, S, side, el, tier, lev, finish, posmod(rot + turn, 4), fa)
	var tops := _ink_tops(S, sh, tb)
	cr = _v3(tb * Vector3(cr[0], cr[1], cr[2]))
	if def.get("unit") != null and not o.get("no_guard", false) and float((S.meta.get("guard", [0, 0, 0, 1]) as Array)[3]) > 0.0:   # a height of 0: nobody at the door (The Golden Egg)
		var gd := _ink_guard(_slug(str(def.unit.name)), side, el, tier, lev, finish)
		if gd != null:
			var a: Array = S.meta.get("guard", [Shape.at(sh, sh.front).x - 0.25, 0.0, Shape.at(sh, sh.front).z + 0.28, GUARD_H])
			if turn and S.meta.has("guard"): a = _v3(tb * Vector3(a[0], a[1], a[2])) + [a[3]]
			gd.transform = Transform3D(Basis(Vector3.UP, 0.35).scaled(Vector3.ONE * float(a[3]) / float(gd.get_meta("h"))), Vector3(a[0], Y0 + a[1], a[2]))
			g.add_child(gd)
			var at := Vector2i(roundi(a[0] + (sh.w - 1) / 2.0), roundi(a[2] + (sh.h - 1) / 2.0))
			if tops.has(at): tops[at] = maxf(tops[at], Y0 + a[1] + a[3])
	root.set_meta("top", top)
	root.set_meta("tops", tops)
	root.set_meta("crest", Vector3(cr[0], Y0 + cr[1], cr[2]))
	root.set_meta("trim_h", 0.0)
	var trim := Trim.ink(sh, rot, lv, path, fa != "" and not Ink.has_banner(S))
	if trim != null:
		var tr := MeshInstance3D.new(); tr.name = "Trim"; tr.mesh = trim; tr.material_override = mi.material_override; tr.position.y = Y0
		g.add_child(tr)
	return root

static func _v3(v: Vector3) -> Array: return [v.x, v.y, v.z]

# how many quarter turns clockwise bring a lent model onto the tiles: onto all of them, or else onto some (0 when it stands on them as it is, or on none of its turns)
static func _turned(made: String, key: String) -> int:
	var rows := made.split("/")
	var inside := -1      # the first turn that leaves some of its tiles free
	for t in 4:
		var now := "/".join(rows)
		if now == key: return t
		if inside < 0 and now.length() == key.length() and range(key.length()).all(func(i): return now[i] == key[i] or (now[i] == "." and key[i] == "#")): inside = t
		rows = PackedStringArray(range(rows[0].length()).map(func(x): return "".join(range(rows.size() - 1, -1, -1).map(func(y): return rows[y][x]))))
	return maxi(inside, 0)

# how high the model stands on each tile, as _tops(): of what it always shows. tb: how a lent one is turned
static func _ink_tops(S: Ink.Source, sh: Dictionary, tb: Basis) -> Dictionary:
	if not S.has_meta("tops"): S.set_meta("tops", {})
	var by: Dictionary = S.get_meta("tops")   # one for each shape it stands on
	if not by.has(sh.key):
		var out := {}
		for c in sh.cells: out[c] = 0.0
		for p in (S.groups.base[Mesh.ARRAY_VERTEX] as PackedVector3Array):
			var v := tb * p
			var c := Vector2i(roundi(v.x + (sh.w - 1) / 2.0), roundi(v.z + (sh.h - 1) / 2.0))
			if out.has(c) and v.y > out[c]: out[c] = v.y
		for c in out: out[c] += Y0
		by[sh.key] = out
	return by[sh.key].duplicate()

# for a picture's frame: the same, and what its element grows on it, which may stand higher (a pointer goes by "tops", the same for every look)
static func tops_seen(root: Node3D, def: Dictionary) -> Dictionary:
	var out: Dictionary = root.get_meta("tops").duplicate()
	if root.get_meta("art") != "ink": return out
	var sh := Shape.shape_of(def)
	for v in ((root.get_node("Model/Still") as MeshInstance3D).mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX] as PackedVector3Array):
		var c := Vector2i(roundi(v.x + (sh.w - 1) / 2.0), roundi(v.z + (sh.h - 1) / 2.0))
		if out.has(c): out[c] = maxf(out[c], Y0 + v.y)
	return out

# the unit at the door: its light copy as it stands in its idle clip, one still mesh for each look
static var _guards := {}
static func _ink_guard(slug: String, side: int, el: String, tier: int, lev: int, finish: float) -> MeshInstance3D:
	if not Ink.has_unit(slug): return null
	var q := Ink.unit_scene(Ink.unit_path(slug, false)); var U: Ink.Source = q[1]
	var key := "%s %s %d %d %d" % [slug, el, tier, lev, Ink.roll_of(finish)]
	if not _guards.has(key): _guards[key] = _posed(q[0], Ink.mesh(U, el, tier, lev, Ink.roll_of(finish)))
	var mi := MeshInstance3D.new(); mi.name = "Guard"; mi.mesh = _guards[key]
	mi.material_override = Ink.material(U, side, el, tier, lev, finish)
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.set_meta("h", maxf(0.5, U.box.end.y))
	return mi

# a mesh as its skeleton stands at the start of the idle clip, with no skeleton
static func _posed(scene: PackedScene, m: ArrayMesh) -> ArrayMesh:
	var n: Node = scene.instantiate()
	var sk: Skeleton3D = n.find_child("Skeleton3D", true, false); var mi: MeshInstance3D = n.find_children("*", "MeshInstance3D", true, false)[0]
	var idle := (n.find_child("AnimationPlayer", true, false) as AnimationPlayer).get_animation("idle")
	for i in idle.get_track_count():
		var b := sk.find_bone(idle.track_get_path(i).get_concatenated_subnames())
		if b < 0: continue
		match idle.track_get_type(i):
			Animation.TYPE_POSITION_3D: sk.set_bone_pose_position(b, idle.position_track_interpolate(i, 0.0))
			Animation.TYPE_ROTATION_3D: sk.set_bone_pose_rotation(b, idle.rotation_track_interpolate(i, 0.0))
			Animation.TYPE_SCALE_3D: sk.set_bone_pose_scale(b, idle.scale_track_interpolate(i, 0.0))
	var move := []
	for i in mi.skin.get_bind_count():
		var nm := String(mi.skin.get_bind_name(i)); var b := sk.find_bone(nm) if nm != "" else mi.skin.get_bind_bone(i)
		move.append(sk.get_bone_global_pose(b) * mi.skin.get_bind_pose(i))
	n.free()
	var a := m.surface_get_arrays(0)
	var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]; var nn: PackedVector3Array = a[Mesh.ARRAY_NORMAL]; var t: PackedFloat32Array = a[Mesh.ARRAY_TANGENT]
	var bs: PackedInt32Array = a[Mesh.ARRAY_BONES]; var ws: PackedFloat32Array = a[Mesh.ARRAY_WEIGHTS]; var per := bs.size() / v.size()
	for i in v.size():
		var o := i * per; var x: Transform3D = move[bs[o]]; var p := v[i]; var q := Vector3(t[i * 4], t[i * 4 + 1], t[i * 4 + 2])
		if ws[o] > 0.99: v[i] = x * p; nn[i] = x.basis * nn[i]; q = x.basis * q
		else:
			var s := Vector3.ZERO; var sn := Vector3.ZERO; var sq := Vector3.ZERO
			for j in per:
				var w := ws[o + j]
				if w > 0.0: x = move[bs[o + j]]; s += x * p * w; sn += x.basis * nn[i] * w; sq += x.basis * q * w
			v[i] = s; nn[i] = sn.normalized(); q = sq
		t[i * 4] = q.x; t[i * 4 + 1] = q.y; t[i * 4 + 2] = q.z
	a[Mesh.ARRAY_VERTEX] = v; a[Mesh.ARRAY_NORMAL] = nn; a[Mesh.ARRAY_TANGENT] = t; a[Mesh.ARRAY_BONES] = null; a[Mesh.ARRAY_WEIGHTS] = null
	var out := ArrayMesh.new()
	out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, Mesh.ARRAY_CUSTOM_RGB_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)
	return out

# ---------- Warband models ----------
# a building's Warband model: its light copy (or full model), else the other one; {} with Classic's drawing to fall back on
static func _warband(id: String, full: bool) -> Dictionary:
	var a := WB_DIR + ("%s.glb" if full else "lod/%s.glb") % id
	var M := _static_model(a)
	if M.is_empty(): M = _static_model(WB_DIR + ("lod/%s.glb" if full else "%s.glb") % id)
	return M

static func _meta(id: String) -> Dictionary:
	if _wb_meta.has(id): return _wb_meta[id]
	var m := {}
	var f := FileAccess.open(WB_DIR + "meta/%s.json" % id, FileAccess.READ)
	if f != null:
		var j = JSON.parse_string(f.get_as_text())
		if j is Dictionary: m = j
	_wb_meta[id] = m
	return m

# the model's height above the plinth top: the meta's top, else the model's own
static func _wb_top(id: String, M: Dictionary) -> float:
	var m := _meta(id)
	return float(m.top) if m.get("top") != null and float(m.top) > 0 else (M.aabb as AABB).end.y

static func _slug(unit_name: String) -> String:
	var s := unit_name.to_lower().strip_edges().replace(" ", "_")
	var by := Lent.unit(s)
	return s if by == "" or (art() == "ink" and Ink.has_unit(s)) or ResourceLoader.exists("res://assets/units/v2/lod/%s.glb" % s) else by

# a unit's Warband model for the door (its light copy, else its full model, else its Classic light copy)
static func _unit_model(slug: String) -> Dictionary:
	for p in ["res://assets/units/v2/lod/%s.glb", "res://assets/units/v2/%s.glb", "res://assets/units/lod/%s.glb"]:
		var M := _static_model(p % slug)
		if not M.is_empty(): return M
	return {}

# adds a loaded model's surfaces to a look: body paint, team cloth in tcol, glow in gcol; night: how far the body turns
# to an Aether building's night sky
static func _wb_parts(out: Array, M: Dictionary, xf: Transform3D, tcol: String, gcol: String, night := 0.0) -> void:
	for p in M.parts:
		out.append([p.mesh, xf, ["w", p.tex, str(p.kind), ["", tcol, gcol][p.kind]] + ([str(night)] if night > 0.0 and p.kind == 0 else [])])

# loads a glb once and keeps its meshes as still geometry: each surface copied in the file's rest pose without its
# skin (no skeleton needed), and the bounds. {} if it fails.
static func _static_model(path: String) -> Dictionary:
	if _wb.has(path): return _wb[path]
	var t0 := Time.get_ticks_usec()
	var out := {}
	var ps = load(path) if ResourceLoader.exists(path) else null
	if ps is PackedScene:
		var n: Node = (ps as PackedScene).instantiate()
		var parts := []
		var box := AABB()
		var first := true
		for mi in n.find_children("*", "MeshInstance3D", true, false):
			var mesh: Mesh = (mi as MeshInstance3D).mesh
			if mesh == null: continue
			var xf := _rel(mi, n)
			for si in mesh.get_surface_count():
				var a := mesh.surface_get_arrays(si)
				var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
				if v.is_empty(): continue
				var nr: PackedVector3Array = a[Mesh.ARRAY_NORMAL] if a[Mesh.ARRAY_NORMAL] != null else PackedVector3Array()
				var shrunk := _shrunk_binds(n, mi)
				if not shrunk.is_empty() and a[Mesh.ARRAY_BONES] != null:
					var bn: PackedInt32Array = a[Mesh.ARRAY_BONES]
					var per := bn.size() / v.size()
					for k in v.size(): if shrunk.has(bn[k * per]): v[k] = shrunk[bn[k * per]]
				for k in v.size(): v[k] = xf * v[k]
				var nb := xf.basis.inverse().transposed()
				for k in nr.size(): nr[k] = (nb * nr[k]).normalized()
				var b := []; b.resize(Mesh.ARRAY_MAX)
				b[Mesh.ARRAY_VERTEX] = v
				if not nr.is_empty(): b[Mesh.ARRAY_NORMAL] = nr
				b[Mesh.ARRAY_TEX_UV] = a[Mesh.ARRAY_TEX_UV]
				b[Mesh.ARRAY_INDEX] = a[Mesh.ARRAY_INDEX]
				var am := ArrayMesh.new()
				am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, b)
				var mat := mesh.surface_get_material(si)
				var nm := mat.resource_name.to_lower() if mat != null else ""
				var tex: Texture2D = (mat as BaseMaterial3D).albedo_texture if mat is BaseMaterial3D else null
				var tk := "t%d" % (tex.get_instance_id() if tex else 0)
				if not _wb_tex.has(tk): _wb_tex[tk] = tex if tex else _white()
				parts.append({"mesh": am, "kind": 1 if nm.begins_with("team") else (2 if nm.begins_with("glow") else 0), "tex": tk})
				var bb := am.get_aabb()
				box = bb if first else box.merge(bb)
				first = false
		n.free()
		if parts.size():
			out = {"path": path, "parts": parts, "aabb": box, "h": maxf(0.5, box.end.y - minf(0.0, box.position.y))}
		else: failed[path] = "no meshes"
	else: failed[path] = "missing" if not ResourceLoader.exists(path) else "did not load"
	_wb[path] = out
	load_usec += Time.get_ticks_usec() - t0
	return out

# the parts a unit keeps out of sight while it stands (the Decoy's flash, the Spark Drone's lightning): their bones are
# scaled to nothing in its idle clip, but the file's rest pose shows them. {skin bind: where to fold its corners up}
static func _shrunk_binds(n: Node, mi: MeshInstance3D) -> Dictionary:
	var out := {}
	var ap := n.find_child("AnimationPlayer", true, false) as AnimationPlayer
	var sk := mi.get_node_or_null(mi.skeleton) as Skeleton3D
	if ap == null or sk == null or mi.skin == null or not ap.has_animation("idle"): return out
	var idle := ap.get_animation("idle")
	var small := {}
	for t in idle.get_track_count():
		if idle.track_get_type(t) != Animation.TYPE_SCALE_3D or idle.track_get_key_count(t) == 0: continue
		var top := 0.0
		for k in idle.track_get_key_count(t): top = maxf(top, (idle.track_get_key_value(t, k) as Vector3).length())
		if top < 0.1: small[idle.track_get_path(t).get_concatenated_subnames()] = true
	for i in mi.skin.get_bind_count() if not small.is_empty() else 0:
		var nm := String(mi.skin.get_bind_name(i))
		var b := sk.find_bone(nm) if nm != "" else mi.skin.get_bind_bone(i)
		if b >= 0 and small.has(sk.get_bone_name(b)): out[i] = _rel(mi, n).affine_inverse() * _rel(sk, n) * sk.get_bone_global_rest(b).origin
	return out

static func _rel(node: Node, root: Node) -> Transform3D:
	var t := Transform3D.IDENTITY
	var x := node
	while x != null and x != root:
		if x is Node3D: t = (x as Node3D).transform * t
		x = x.get_parent()
	return t

static var _white_tex: Texture2D
static func _white() -> Texture2D:
	if _white_tex == null:
		var img := Image.create(2, 2, false, Image.FORMAT_RGB8); img.fill(Color(0.8, 0.8, 0.8))
		_white_tex = ImageTexture.create_from_image(img)
	return _white_tex

# loads the Warband files a board will draw (the buildings and the units at their doors) ahead of time: at a battle's
# start rather than at its first placement
static func prefetch(defs: Array) -> void:
	_load()
	for d in defs:
		if not d is Dictionary: continue
		var id := _drawn(str(d.get("base", d.id)))
		if _inked(id): _ink_model(id, d, 1, 0, "", {"roll": 0.0}).free(); continue
		if not _painted(id): continue
		_warband(id, false)
		if d.get("unit") != null: _unit_model(_slug(str(d.unit.name)))

# ---------- materials ----------
static func _mat(paint: Array) -> Material:
	var key := ",".join(paint)
	if _mats.has(key): return _mats[key]
	var m: Material
	if paint[0] == "w":
		var wm := ShaderMaterial.new(); wm.shader = WB_SHADER
		wm.set_shader_parameter("tex", _wb_tex.get(paint[1]))
		wm.set_shader_parameter("kind", int(paint[2]))
		if paint.size() > 4: wm.set_shader_parameter("aether", float(paint[4]))
		if paint[3] != "":
			var wc := Color(paint[3])
			wm.set_shader_parameter("col", Vector3(wc.r, wc.g, wc.b))
		m = wm
	elif paint[0] == "g":
		var sm := StandardMaterial3D.new()
		sm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		sm.albedo_color = Color(paint[1])
		sm.cull_mode = BaseMaterial3D.CULL_DISABLED
		m = sm
	elif paint[0] == "h":
		var hm := StandardMaterial3D.new()
		hm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		hm.albedo_color = Color(Color(paint[1]), 0.45)
		hm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		hm.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
		hm.no_depth_test = false
		hm.render_priority = 2
		m = hm
	else:
		var hex: String = paint[1]; var k: String = paint[2]
		var col := Color(hex)
		var sm := ShaderMaterial.new(); sm.shader = SHADER
		var tex = Kit.paint_tex(hex, k)
		if tex == null:
			tex = Kit.paint_tex("#bfbfbf", k)
			sm.set_shader_parameter("tint", Vector3(col.r, col.g, col.b) / 0.75)
		if tex == null:
			tex = Kit.paint_tex("#bfbfbf", "stone")
			sm.set_shader_parameter("tint", Vector3(col.r, col.g, col.b) / 0.75)
		sm.set_shader_parameter("tex", tex)
		m = sm
	_mats[key] = m
	return m

# merges parts into one mesh with one surface per paint
static func _bake(parts: Array) -> ArrayMesh:
	var by := {}
	for p in parts:
		var k := ",".join(p[2])
		if not by.has(k): by[k] = [p[2], []]
		by[k][1].append(p)
	var out := ArrayMesh.new()
	for k in by:
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for p in by[k][1]:
			st.append_from(Kit.ready_for(p[0], p[1]), 0, p[1])
		var arrays := st.commit_to_arrays()
		if arrays[Mesh.ARRAY_VERTEX] == null or (arrays[Mesh.ARRAY_VERTEX] as PackedVector3Array).is_empty(): continue
		out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		out.surface_set_material(out.get_surface_count() - 1, _mat(by[k][0]))
	return out

# ---------- shapes ----------
static var _shapes := {}
static func _shape(type: String, a: Array) -> Mesh:
	var key := type + JSON.stringify(a)
	if _shapes.has(key): return _shapes[key]
	var m: Mesh = null
	match type:
		"box": m = Kit.box(a[0], a[1], a[2])
		"rbox": m = Kit.box(a[0], a[1], a[2])
		"cyl": m = Kit.cyl(a[0], a[1], a[2], maxi(3, int(a[3]) if a.size() > 3 and a[3] != null else 32))
		"cone": m = Kit.cone(a[0], a[1], maxi(3, int(a[2]) if a.size() > 2 and a[2] != null else 32))
		"sphere":
			var ws: int = int(a[1]) if a.size() > 1 and a[1] != null else 32
			var hs: int = int(a[2]) if a.size() > 2 and a[2] != null else 16
			if a.size() > 6 and absf(float(a[6]) - PI / 2) < 1e-3: m = Kit.dome(a[0], ws, hs)
			else: m = Kit.ball(a[0], ws, hs)
		"torus": m = _torus(a[0], a[1], int(a[3]) if a.size() > 3 and a[3] != null else 48, float(a[4]) if a.size() > 4 and a[4] != null else TAU)
		"dodeca": m = _dodeca(a[0])
		"octa": m = _octa(a[0])
		"circle": m = _circle(a[0], int(a[1]) if a.size() > 1 and a[1] != null else 32)
		"lathe": m = _lathe(a[0], int(a[1]) if a.size() > 1 and a[1] != null else 12)
		"extrude": m = _extrude(a[0], a[1])
	_shapes[key] = m
	return m

# a triangle whose front faces along n (Godot's front faces wind clockwise)
static func _tri(st: SurfaceTool, p: Array, nrm: Array, uv: Array, want: Vector3) -> void:
	var a: Vector3 = p[0]; var b: Vector3 = p[1]; var c: Vector3 = p[2]
	var order := [0, 2, 1] if (b - a).cross(c - a).dot(want) >= 0 else [0, 1, 2]
	for i in order:
		st.set_normal(nrm[i]); st.set_uv(uv[i]); st.add_vertex(p[i])

static func _torus(rad: float, tube: float, seg: int, arc: float) -> Mesh:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var rs := 5
	var P := func(i: int, j: int) -> Array:
		var u := arc * i / seg; var v := TAU * j / rs
		var c := Vector3(cos(u) * rad, sin(u) * rad, 0)
		var n := Vector3(cos(u) * cos(v), sin(u) * cos(v), sin(v))
		return [c + n * tube, n, Vector2(float(i) / seg, float(j) / rs)]
	for i in seg:
		for j in rs:
			var q := [P.call(i, j), P.call(i + 1, j), P.call(i + 1, j + 1), P.call(i, j + 1)]
			for t in [[0, 1, 2], [0, 2, 3]]:
				var want: Vector3 = (q[t[0]][1] + q[t[1]][1] + q[t[2]][1])
				_tri(st, [q[t[0]][0], q[t[1]][0], q[t[2]][0]], [q[t[0]][1], q[t[1]][1], q[t[2]][1]], [q[t[0]][2], q[t[1]][2], q[t[2]][2]], want)
	return st.commit()

static func _lathe(pts: Array, seg: int) -> Mesh:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var n := pts.size()
	# the profile's own normal at each point (three's LatheGeometry: (dy, -dx) along the profile)
	var pn := []
	for j in n:
		var a: Array = pts[maxi(0, j - 1)]; var b: Array = pts[mini(n - 1, j + 1)]
		var d := Vector2(float(b[0]) - float(a[0]), float(b[1]) - float(a[1]))
		pn.append(Vector2(d.y, -d.x).normalized())
	for i in seg:
		for j in n - 1:
			var q := []
			for k in [[i, j], [i + 1, j], [i + 1, j + 1], [i, j + 1]]:
				var phi: float = TAU * float(k[0]) / seg
				var r: float = pts[k[1]][0]; var y: float = pts[k[1]][1]
				var nn: Vector2 = pn[k[1]]
				q.append([Vector3(r * sin(phi), y, r * cos(phi)), Vector3(nn.x * sin(phi), nn.y, nn.x * cos(phi)), Vector2(float(k[0]) / seg, float(k[1]) / (n - 1))])
			var seg_n := Vector2(float(pts[j + 1][1]) - float(pts[j][1]), -(float(pts[j + 1][0]) - float(pts[j][0])))
			var phm := TAU * (i + 0.5) / seg
			var want := Vector3(seg_n.x * sin(phm), seg_n.y, seg_n.x * cos(phm))
			for t in [[0, 1, 2], [0, 2, 3]]:
				_tri(st, [q[t[0]][0], q[t[1]][0], q[t[2]][0]], [q[t[0]][1], q[t[1]][1], q[t[2]][1]], [q[t[0]][2], q[t[1]][2], q[t[2]][2]], want)
	return st.commit()

static func _octa(r: float) -> Mesh:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var v := [Vector3(r, 0, 0), Vector3(-r, 0, 0), Vector3(0, r, 0), Vector3(0, -r, 0), Vector3(0, 0, r), Vector3(0, 0, -r)]
	for a in [0, 1]:
		for b in [2, 3]:
			for c in [4, 5]:
				var p := [v[a], v[b], v[c]]
				var n: Vector3 = (v[a] + v[b] + v[c]).normalized()
				_tri(st, p, [n, n, n], [Vector2(0, 0), Vector2(1, 0), Vector2(0.5, 1)], n)
	return st.commit()

# a faceted rock: a low ball with flat faces
static func _dodeca(r: float) -> Mesh:
	var src := SphereMesh.new(); src.radius = r; src.height = r * 2; src.radial_segments = 6; src.rings = 3
	var st := SurfaceTool.new(); st.create_from(src, 0); st.deindex(); st.generate_normals()
	return st.commit()

static func _circle(r: float, seg: int) -> Mesh:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var n := Vector3(0, 0, 1)
	for i in seg:
		var a := TAU * i / seg; var b := TAU * (i + 1) / seg
		var p := [Vector3.ZERO, Vector3(cos(a) * r, sin(a) * r, 0), Vector3(cos(b) * r, sin(b) * r, 0)]
		_tri(st, p, [n, n, n], [Vector2(0.5, 0.5), Vector2(0.5 + cos(a) / 2, 0.5 + sin(a) / 2), Vector2(0.5 + cos(b) / 2, 0.5 + sin(b) / 2)], n)
	return st.commit()

# a flat shape (x, y) pushed out along +z by depth (three's ExtrudeGeometry with no bevel)
static func _extrude(pts: Array, depth: float) -> Mesh:
	var poly := PackedVector2Array()
	for p in pts: poly.append(Vector2(p[0], p[1]))
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var idx := Geometry2D.triangulate_polygon(poly)
	for i in range(0, idx.size(), 3):
		var a := poly[idx[i]]; var b := poly[idx[i + 1]]; var c := poly[idx[i + 2]]
		for z in [0.0, depth]:
			var n := Vector3(0, 0, 1) if z > 0 else Vector3(0, 0, -1)
			_tri(st, [Vector3(a.x, a.y, z), Vector3(b.x, b.y, z), Vector3(c.x, c.y, z)], [n, n, n], [a, b, c], n)
	var area := 0.0
	for i in poly.size(): area += poly[i].cross(poly[(i + 1) % poly.size()])
	for i in poly.size():
		var a := poly[i]; var b := poly[(i + 1) % poly.size()]
		var d := b - a
		var n2 := Vector2(d.y, -d.x).normalized() * (1.0 if area > 0 else -1.0)
		var n := Vector3(n2.x, n2.y, 0)
		var q := [Vector3(a.x, a.y, 0), Vector3(b.x, b.y, 0), Vector3(b.x, b.y, depth), Vector3(a.x, a.y, depth)]
		_tri(st, [q[0], q[1], q[2]], [n, n, n], [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1)], n)
		_tri(st, [q[0], q[2], q[3]], [n, n, n], [Vector2(0, 0), Vector2(1, 1), Vector2(0, 1)], n)
	return st.commit()
