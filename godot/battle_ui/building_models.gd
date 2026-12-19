# The 36 building models, the same as the browser demo's (src/buildings3d.js): their shapes come from
# data/building_parts.json (recorded from buildings3d.js by tools/record_buildings.mjs), and this file adds what a
# placed building shows on top: one gold stud per level, the team pennants, gold trim and a finial or crown, the glow
# ring from level 9, the upgrade path's standard (spearhead A, shield B) and the team-coloured plinth edge.
#
# model(def, o) returns a new Node3D: the building on its plinth, centred on its footprint, one tile = one unit, the
# front facing +z. o: {lv, team (0, 1 or -1 for none), w, h (the footprint as placed, maybe turned), path}.
# Meshes are cached per look, so many copies cost one mesh each. animate(node, t) moves the flames, orbs and halos.
extends RefCounted

const Kit := preload("res://godot/battle/battle_kit.gd")
const PARTS_PATH := "res://godot/battle_ui/data/building_parts.json"
const SHADER := preload("res://godot/battle_ui/shaders/building_paint.gdshader")

const EGLOW := {"Fire": "#ffa040", "Frost": "#bdf0ff", "Storm": "#e4d6ff", "Earth": "#c8f07a", "Shadow": "#c79cff", "Light": "#fff3b0"}
static var TEAM := ["#3d6fd6", "#cc4538"]   # the plinth edge and pennants; Colourblind-safe: ["#2f7fd8", "#e39400"]
const GOLD := "#e3b24f"
const WOOD_D := "#6a4428"

static var _parts := {}
static var _cache := {}       # look key -> {mesh, moving: [[anim, Transform3D, mesh]], top}
static var _mats := {}
static var _haze: Material

static func _load() -> void:
	if not _parts.is_empty(): return
	var f := FileAccess.open(PARTS_PATH, FileAccess.READ)
	if f == null:
		push_error("missing " + PARTS_PATH + ": run node godot/battle_ui/tools/record_buildings.mjs")
		return
	_parts = JSON.parse_string(f.get_as_text())

static func has_model(id: String) -> bool:
	_load()
	return _parts.has(id)

# how tall a building stands (tile units, before the board's scale), for labels and badges over it
static func top_of(def: Dictionary) -> float:
	_load()
	var p = _parts.get(def.get("base", def.id), _parts.get("h_earth"))
	return float(p.s.top) * float(p.S)

static func model(def: Dictionary, o: Dictionary = {}) -> Node3D:
	_load()
	var id: String = def.get("base", def.id)
	if not _parts.has(id): id = "d_storm" if def.kind == "aura" else "h_earth"
	var lv: int = clampi(int(o.get("lv", 1)), 0, 12)
	var team: int = int(o.get("team", -1))
	var dw: int = int(def.w); var dh: int = int(def.h)
	var fw: int = int(o.get("w", dw)); var fh: int = int(o.get("h", dh))
	var turned: bool = fw != dw and fw == dh and fw != fh
	var path: String = str(o.get("path", "")) if o.get("path") != null else ""
	var key := "%s|%d|%d|%s|%s|%s" % [id, lv, team, path, def.element, TEAM[0]]
	if not _cache.has(key): _cache[key] = _build(id, def, lv, team, path)
	var c: Dictionary = _cache[key]
	var root := Node3D.new(); root.name = "Building"
	var g := Node3D.new(); g.name = "Model"; root.add_child(g)
	var mi := MeshInstance3D.new(); mi.mesh = c.mesh; mi.name = "Still"; g.add_child(mi)
	for m in c.moving:
		var n := Node3D.new(); n.transform = m[1]; n.set_meta("anim", m[0]); n.set_meta("y0", m[1].origin.y); n.set_meta("seed", randf() * 6.0)
		var mm := MeshInstance3D.new(); mm.mesh = m[2]; mm.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		n.add_child(mm); g.add_child(n)
	var S: float = c.S
	if turned: g.rotation.y = PI / 2
	if S != 1.0: g.scale = Vector3.ONE * S
	root.set_meta("top", c.top)
	return root

# moves a model's flames, orbs and halos (the demo's ANIM table); calm: still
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

# ---------- building one look ----------
static func _build(id: String, def: Dictionary, lv: int, team: int, path: String) -> Dictionary:
	var P: Dictionary = _parts[id]
	var S: float = float(P.S)
	var dw: float = float(def.w) / S; var dh: float = float(def.h) / S
	var W := dw * 0.9; var D := dh * 0.9
	var still := []          # [Mesh, Transform3D, paint]
	var groups := []         # per moving group: [anim, Transform3D, parts]
	for m in P.moving: groups.append([m[0], _xf(m[1]), []])
	for p in P.parts:
		var mesh := _shape(p[0], p[1])
		if mesh == null: continue
		var it := [mesh, _xf(p[3]), p[2]]
		if int(p[4]) < 0: still.append(it)
		else: groups[int(p[4])][2].append(it)
	var s: Dictionary = P.s
	var extra := _level_parts(def, W, D, lv, team, s, path)
	still.append_array(extra.still)
	for m in extra.moving: groups.append(m)
	var moving := []
	for gr in groups:
		if gr[2].size(): moving.append([gr[0], gr[1], _bake(gr[2])])
	return {"mesh": _bake(still), "moving": moving, "top": float(s.top) * S, "S": S}

static func _xf(a: Array) -> Transform3D:
	return Transform3D(Basis(Vector3(a[0], a[1], a[2]), Vector3(a[3], a[4], a[5]), Vector3(a[6], a[7], a[8])), Vector3(a[9], a[10], a[11]))

static func _p(hex: String, k: String) -> Array: return ["p", hex, k]
static func _g(hex: String) -> Array: return ["g", hex]

# the level pieces, the path standard and the team edge (buildings3d.js levels(), studs(), pennant(), pathMark())
static func _level_parts(def: Dictionary, W: float, D: float, lv: int, team: int, s: Dictionary, path: String) -> Dictionary:
	var out := []
	var moving := []
	var add := func(mesh: Mesh, paint: Array, pos: Vector3, rot := Vector3.ZERO, scl := Vector3.ONE) -> void:
		out.append([mesh, Kit.xf(pos, rot, scl), paint])
	if team >= 0:
		add.call(Kit.box(W + 0.05, 0.05, D + 0.05), _p(TEAM[team], "cloth"), Vector3(0, 0.025, 0))
	var n := mini(lv, 6)
	var sp := minf(0.13, (W - 0.2) / maxf(1, n - 1))
	for i in n:
		add.call(Kit.ball(0.045, 7, 5), _p(GOLD, "metal"), Vector3(-W / 2 + 0.12 + i * sp, 0.15, D / 2 - 0.02))
	var top: float = float(s.top)
	var ph := clampf(top * 0.85, 0.55, 1.35)
	var tcol: String = TEAM[maxi(team, 0)]
	if lv >= 2: _pennant(out, -W / 2 + 0.08, 0.14, -D / 2 + 0.08, tcol, ph, 1.0)
	if lv >= 4: _pennant(out, W / 2 - 0.08, 0.14, -D / 2 + 0.08, tcol, ph, -1.0)
	if lv >= 3:
		add.call(Kit.box(W + 0.02, 0.03, 0.03), _p(GOLD, "metal"), Vector3(0, 0.135, D / 2 + 0.005))
		add.call(Kit.box(W + 0.02, 0.03, 0.03), _p(GOLD, "metal"), Vector3(0, 0.135, -D / 2 - 0.005))
		add.call(Kit.box(0.03, 0.03, D + 0.02), _p(GOLD, "metal"), Vector3(-W / 2 - 0.005, 0.135, 0))
		add.call(Kit.box(0.03, 0.03, D + 0.02), _p(GOLD, "metal"), Vector3(W / 2 + 0.005, 0.135, 0))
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
		var hyp := Vector2(W, D).length()
		var r := hyp / 2 + 0.04
		var ring := [[_torus(r, 0.018, 20, TAU), Kit.xf(Vector3.ZERO, Vector3(PI / 2, 0, 0), Vector3(W / hyp * 1.41, 1, D / hyp * 1.41)), _g(EGLOW.get(def.element, "#ffffff"))]]
		moving.append(["pulse", Transform3D(Basis(), Vector3(0, 0.03, 0)), ring])
	if path == "A" or path == "B":
		var x := -W / 2 + 0.06
		add.call(Kit.cyl(0.014, 0.018, 0.42, 5), _p(WOOD_D, "wood"), Vector3(x, 0.35, 0))
		if path == "A":
			add.call(Kit.cone(0.06, 0.16, 4), _p(GOLD, "metal"), Vector3(x, 0.64, 0))
			add.call(Kit.box(0.14, 0.02, 0.02), _p(GOLD, "metal"), Vector3(x, 0.56, 0))
		else:
			add.call(Kit.cyl(0.09, 0.09, 0.025, 12), _p(GOLD, "metal"), Vector3(x, 0.58, 0.02), Vector3(PI / 2, 0, 0))
			add.call(Kit.cyl(0.05, 0.05, 0.03, 10), _p("#8a5a1a", "metal"), Vector3(x, 0.58, 0.03), Vector3(PI / 2, 0, 0))
	return {"still": out, "moving": moving}

static func _pennant(out: Array, x: float, y: float, z: float, col: String, h: float, flip: float) -> void:
	out.append([Kit.cyl(0.012, 0.015, h, 5), Kit.xf(Vector3(x, y + h / 2, z)), _p(WOOD_D, "wood")])
	out.append([Kit.ball(0.025, 6, 4), Kit.xf(Vector3(x, y + h + 0.02, z)), _p(GOLD, "metal")])
	var pts := [[0, 0], [0.26, -0.05], [0.18, -0.09], [0.26, -0.14], [0, -0.17]]
	out.append([_extrude(pts, 0.008), Kit.xf(Vector3(x + 0.012 * flip, y + h - 0.02, z - 0.004), Vector3.ZERO, Vector3(flip, 1, 1)), _p(col, "cloth")])

# ---------- materials ----------
static func _mat(paint: Array) -> Material:
	var key := ",".join(paint)
	if _mats.has(key): return _mats[key]
	var m: Material
	if paint[0] == "g":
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

# ---------- shapes (three.js's, in its axes: a torus and a circle lie in x, y; a lathe turns around y) ----------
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
