# The building models: the Classic ones' shapes come from data/building_parts.json, and this file adds what a
# placed building shows on top: one gold stud per level, the team pennants, gold trim and a finial or crown, the glowing
# edge from level 9, the upgrade path's standard (spearhead A, shield B) and the team-coloured plinth edge. The plinth is
# cut to the building's shape (building_shape.gd); a model made for a plain box before there were shapes is fitted on it.
#
# model(def, o) returns a new Node3D: the building on its plinth, the middle of its shape's box at the origin, one tile =
# one unit, the front facing +z. o: {lv, team (0, 1 or -1 for none), rot (quarter turns clockwise), path, full (the
# full Warband model instead of its light copy, for close-ups), no_guard (leave out the unit at the door), classic,
# roll (show a top roll as its units do, with a bright edge, gems and a light over it: unit_looks.gd; the light's height)}.
# Meshes are cached per look, so many copies cost one mesh each. animate(node, t) moves the flames, orbs and halos.
#
# Warband art (docs/art-sets.md "Warband buildings and tower"; the art set is battle_units.gd's wanted_art()): the
# plinth, team edge and level pieces stay, and the building itself is its Blender model, assets/buildings/v2/lod/<id>.glb
# (the full one with o.full), set on the plinth's top (0.165). Its meta json's shape says which shape it was made for: the
# building's own, and it is used as it is, or none, and it is fitted like the Classic ones. The meta also gives the top (labels, the level crown's height) and the crest (where
# the crown goes). A spawner also shows one of its own units at the front left of the plinth (the unit's Warband light
# copy, 0.85 tall). Every model is drawn still (each vertex follows one bone, made in its rest pose),
# its mesh copied once without the skin and merged into the look's one mesh. Materials named Team... take the team
# colour, Glow... the element's glow (shaders/warband_paint.gdshader). A building whose file is missing or fails to load
# is drawn the Classic way; one with no meta takes its height from the model. tower_mesh() gives the Warband tower.
extends RefCounted

const Kit := preload("res://godot/battle/battle_kit.gd")
const PARTS_PATH := "res://godot/battle_ui/data/building_parts.json"
const SHADER := preload("res://godot/battle_ui/shaders/building_paint.gdshader")
const WB_SHADER := preload("res://godot/battle_ui/shaders/warband_paint.gdshader")
const Shape := preload("res://godot/battle_ui/building_shape.gd")
const BU := preload("res://godot/battle/battle_units.gd")
const Looks := preload("res://godot/battle/unit_looks.gd")
const WB_DIR := "res://assets/buildings/v2/"
const Y0 := 0.165            # the plinth's top, where a Warband model's origin goes
const GUARD_H := 0.85        # the unit at the door: most of a tile tall
const TOWER_CRYSTAL := 9.75  # the Warband tower's crystal cradle (tower.glb, 10.1 tall)

const EGLOW := {"Fire": "#ffa040", "Frost": "#bdf0ff", "Storm": "#e4d6ff", "Earth": "#c8f07a", "Shadow": "#c79cff", "Light": "#fff3b0"}
static var TEAM := ["#3d6fd6", "#cc4538"]   # the plinth edge and pennants; Colourblind-safe: ["#2f7fd8", "#e39400"]
const GOLD := "#e3b24f"
const WOOD_D := "#6a4428"

static var _parts := {}
static var _cache := {}       # look key -> {mesh, moving: [[anim, Transform3D, mesh]], top}
static var _mats := {}
static var _tall := {}        # building, model and guard -> _tops()
static var _haze: Material
static var _wb := {}          # glb path -> {path, parts: [{mesh, kind, tex}], aabb, h, nodes} or {} when it failed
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
	_load()
	return _parts.has(id) or not _meta(id).is_empty()

# whether a building is drawn with its Warband model: with Warband art, and always for the Beastkin and Automata, which
# have no Classic drawing
static func _painted(id: String) -> bool:
	return art() == "warband" or (not _parts.has(id) and not _meta(id).is_empty())

# how tall a building stands (tile units, before the board's scale), for labels and badges over it
static func top_of(def: Dictionary) -> float:
	_load()
	var id: String = def.get("base", def.id)
	var p = _parts.get(id, _parts.get("h_earth"))
	if _painted(id):
		var W := _warband(id, false)
		if not W.is_empty(): return Y0 + _wb_top(id, W) * (1.0 if _made_for(id, def) else float(Shape.fit(id, def).sy))
	return Y0 + (float(p.s.top) - Y0) * float(Shape.fit(id, def).sy)

# whether a Warband model was made for the building's own shape
static func _made_for(id: String, def: Dictionary) -> bool:
	return _meta(id).get("shape") == Shape.shape_of(def).key

static func model(def: Dictionary, o: Dictionary = {}) -> Node3D:
	_load()
	var id: String = def.get("base", def.id)
	var wid := id
	if not _parts.has(id): id = "d_storm" if def.kind == "aura" else "h_earth"
	var lv: int = clampi(int(o.get("lv", 1)), 0, 12)
	var team: int = int(o.get("team", -1))
	var path: String = str(o.get("path", "")) if o.get("path") != null else ""
	var wb := {}
	var guard := ""
	if _painted(wid) and not (o.get("classic", false) and _parts.has(wid)):
		wb = _warband(wid, bool(o.get("full", false)))
		if def.get("unit") != null and not o.get("no_guard", false): guard = _slug(str(def.unit.name))
	var key := "%s|%d|%d|%s|%s|%s|%s|%s" % [id, lv, team, path, def.element, TEAM[0], wb.get("path", ""), guard]
	if not _cache.has(key): _cache[key] = _build(id, def, lv, team, path, wb if wb.is_empty() else {"M": wb, "id": wid}, guard)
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
			"spin": n.rotation.y = t * 1.2
			"pulse": n.scale = Vector3.ONE * (1 + 0.14 * sin(t * 5 + s))
			"edge": n.scale = Vector3(1 + 0.008 * sin(t * 5 + s), 1 + 0.5 * sin(t * 5 + s), 1 + 0.008 * sin(t * 5 + s))

# ---------- building one look ----------
static func _build(id: String, def: Dictionary, lv: int, team: int, path: String, wb := {}, guard := "") -> Dictionary:
	var P: Dictionary = _parts[id]
	var sh := Shape.shape_of(def)
	var still := []          # [Mesh, Transform3D, paint]
	var groups := []         # per moving group: [anim, Transform3D, parts]
	var s: Dictionary = P.s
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
	var tcol: String = TEAM[maxi(team, 0)]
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
		_wb_parts(still, M, wx, tcol, gcol)
	if guard != "":
		var U := _unit_model(guard)
		if not U.is_empty():
			# the unit at the door: at the front left corner of the front row's leftmost tile, facing out a little to the
			# right; it turns with the building
			var at := Transform3D(Basis(Vector3.UP, 0.35).scaled(Vector3.ONE * (GUARD_H / float(U.h))), Shape.at(sh, sh.front, Y0) + Vector3(-0.25, 0, 0.28))
			_wb_parts(still, U, at, tcol, gcol)
	# without the level pieces: a flagpole would make its whole tile tall
	var tk := "%s|%s|%s" % [id, wb.M.path if not wb.is_empty() else "", guard]
	if not _tall.has(tk): _tall[tk] = _tops(sh, _bake(still))
	var extra := _level_parts(def, sh, lv, team, s, path)
	still.append_array(extra.still)
	for m in extra.moving: groups.append(m)
	var moving := []
	for gr in groups:
		if gr[2].size(): moving.append([gr[0], gr[1], _bake(gr[2])])
	return {"mesh": _bake(still), "moving": moving, "top": float(s.top), "tops": _tall[tk]}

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

# the level pieces, the path standard and the team edge
static func _level_parts(def: Dictionary, sh: Dictionary, lv: int, team: int, s: Dictionary, path: String) -> Dictionary:
	var out := []
	var moving := []
	var add := func(mesh: Mesh, paint: Array, pos: Vector3, rot := Vector3.ZERO, scl := Vector3.ONE) -> void:
		out.append([mesh, Kit.xf(pos, rot, scl), paint])
	if team >= 0:
		out.append([Shape.slab(sh, 0.025, 0.0, 0.05), Transform3D(), _p(TEAM[team], "cloth")])
	var G := Shape.at(sh, sh.front); var bl := Shape.at(sh, sh.back_l); var br := Shape.at(sh, sh.back_r)
	var n := mini(lv, 6)
	var sp := 0.13
	for i in n:
		add.call(Kit.ball(0.045, 7, 5), _p(GOLD, "metal"), G + Vector3(-0.33 + i * sp, 0.15, 0.43))
	var top: float = float(s.top)
	var ph := clampf(top * 0.85, 0.55, 1.35)
	var tcol: String = TEAM[maxi(team, 0)]
	if lv >= 2: _pennant(out, bl.x - 0.37, 0.14, bl.z - 0.37, tcol, ph, 1.0)
	if lv >= 4: _pennant(out, br.x + 0.37, 0.14, br.z - 0.37, tcol, ph, -1.0)
	if lv >= 3:
		for e in Shape.bars(sh, 0.045, 0.135, 0.03, 0.03): out.append([e[0], e[1], _p(GOLD, "metal")])
		var c: Array = s.get("crest", [0, top, 0])
		var cx: float = c[0]; var cy: float = c[1]; var cz: float = c[2]
		if lv < 6:
			add.call(Kit.cyl(0.012, 0.02, 0.1, 5), _p(GOLD, "metal"), Vector3(cx, cy + 0.04, cz))
			add.call(Kit.ball(0.035, 7, 5), _p(GOLD, "metal"), Vector3(cx, cy + 0.1, cz))
		else:
			add.call(Kit.cyl(0.09, 0.08, 0.06, 10), _p(GOLD, "metal"), Vector3(cx, cy + 0.02 + 0.03, cz))
			for i in 5:
				var a := i / 5.0 * TAU
				add.call(Kit.cone(0.022, 0.08, 4), _p(GOLD, "metal"), Vector3(cx + sin(a) * 0.08, cy + 0.02 + 0.1, cz + cos(a) * 0.08))
			add.call(_octa(0.03), _g(EGLOW.get(def.element, "#ffffff")), Vector3(cx, cy + 0.02 + 0.09, cz))
	if lv >= 9:
		var rim := []
		for e in Shape.bars(sh, 0.015, 0.0, 0.036, 0.05): rim.append([e[0], e[1], _g(EGLOW.get(def.element, "#ffffff"))])
		moving.append(["edge", Transform3D(Basis(), Vector3(0, 0.03, 0)), rim])
	if path == "A" or path == "B":
		var x := G.x - 0.39; var z := G.z
		add.call(Kit.cyl(0.014, 0.018, 0.42, 5), _p(WOOD_D, "wood"), Vector3(x, 0.35, z))
		if path == "A":
			add.call(Kit.cone(0.06, 0.16, 4), _p(GOLD, "metal"), Vector3(x, 0.64, z))
			add.call(Kit.box(0.14, 0.02, 0.02), _p(GOLD, "metal"), Vector3(x, 0.56, z))
		else:
			add.call(Kit.cyl(0.09, 0.09, 0.025, 12), _p(GOLD, "metal"), Vector3(x, 0.58, z + 0.02), Vector3(PI / 2, 0, 0))
			add.call(Kit.cyl(0.05, 0.05, 0.03, 10), _p("#8a5a1a", "metal"), Vector3(x, 0.58, z + 0.03), Vector3(PI / 2, 0, 0))
	return {"still": out, "moving": moving}

static func _pennant(out: Array, x: float, y: float, z: float, col: String, h: float, flip: float) -> void:
	out.append([Kit.cyl(0.012, 0.015, h, 5), Kit.xf(Vector3(x, y + h / 2, z)), _p(WOOD_D, "wood")])
	out.append([Kit.ball(0.025, 6, 4), Kit.xf(Vector3(x, y + h + 0.02, z)), _p(GOLD, "metal")])
	var pts := [[0, 0], [0.26, -0.05], [0.18, -0.09], [0.26, -0.14], [0, -0.17]]
	out.append([_extrude(pts, 0.008), Kit.xf(Vector3(x + 0.012 * flip, y + h - 0.02, z - 0.004), Vector3.ZERO, Vector3(flip, 1, 1)), _p(col, "cloth")])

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
	return unit_name.to_lower().strip_edges().replace(" ", "_")

# a unit's Warband model for the door (its light copy, else its full model, else its Classic light copy)
static func _unit_model(slug: String) -> Dictionary:
	for p in ["res://assets/units/v2/lod/%s.glb", "res://assets/units/v2/%s.glb", "res://assets/units/lod/%s.glb"]:
		var M := _static_model(p % slug)
		if not M.is_empty(): return M
	return {}

# adds a loaded model's surfaces to a look: body paint, team cloth in tcol, glow in gcol
static func _wb_parts(out: Array, M: Dictionary, xf: Transform3D, tcol: String, gcol: String) -> void:
	for p in M.parts:
		out.append([p.mesh, xf, ["w", p.tex, str(p.kind), ["", tcol, gcol][p.kind]]])

# loads a glb once and keeps its meshes as still geometry: each surface copied in the file's rest pose without its
# skin (no skeleton needed), the named nodes and bones at rest (a tower's torch_L), the bounds. {} if it fails.
static func _static_model(path: String) -> Dictionary:
	if _wb.has(path): return _wb[path]
	var t0 := Time.get_ticks_usec()
	var out := {}
	var ps = load(path) if ResourceLoader.exists(path) else null
	if ps is PackedScene:
		var n: Node = (ps as PackedScene).instantiate()
		var parts := []
		var nodes := {}
		var box := AABB()
		var first := true
		for sk in n.find_children("*", "Skeleton3D", true, false):
			var sx := _rel(sk, n)
			for b in (sk as Skeleton3D).get_bone_count(): nodes[(sk as Skeleton3D).get_bone_name(b)] = sx * (sk as Skeleton3D).get_bone_global_rest(b).origin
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
			out = {"path": path, "parts": parts, "aabb": box, "nodes": nodes, "h": maxf(0.5, box.end.y - minf(0.0, box.position.y))}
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

# the Warband tower (tools/blender/v2/buildings/tower.py) in a side's colour, set by xf (its foot at the origin, front
# +z, 10.1 tall): {mesh, torches (the torch_L / torch_R points through xf), crystal (its cradle's height, 9.75, before
# xf)}, or {} with Classic art or if tower.glb fails (then the Classic keep). The glow is Light's.
static var _towers := {}
static func tower_mesh(team_hex: String, xf := Transform3D.IDENTITY, full := false) -> Dictionary:
	if art() != "warband": return {}
	var M := _warband("tower", full)
	if M.is_empty(): return {}
	var key := "%s|%s|%s" % [M.path, team_hex, xf]
	if not _towers.has(key):
		var parts := []
		_wb_parts(parts, M, xf, team_hex, EGLOW.Light)
		var torches := []
		for nm in ["torch_L", "torch_R"]:
			if M.nodes.has(nm): torches.append(xf * (M.nodes[nm] as Vector3))
		_towers[key] = {"mesh": _bake(parts), "torches": torches, "crystal": TOWER_CRYSTAL}
	return _towers[key]

# loads the Warband files a board will draw (the buildings and the units at their doors) ahead of time: at a battle's
# start rather than at its first placement
static func prefetch(defs: Array) -> void:
	if art() == "warband": _warband("tower", false)
	_load()
	for d in defs:
		if not d is Dictionary or not _painted(str(d.get("base", d.id))): continue
		_warband(str(d.get("base", d.id)), false)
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
			st.append_from(p[0], 0, p[1])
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
