# The level trim: what a building wears for its level and upgrade path, big enough to read from the battle camera. The
# building's own model never changes (Evan, 2026-12-22). Each step puts something new in a new place:
#   2  a small team banner at the back left      6  a gold crown floating over the roof, with the element's gem
#   3  a broad gold kerb round the base          7  the kerb's gems become lamps
#   4  a second banner at the back right         8  the crown grows, a gem on every point
#   5  element gems on the kerb's corners        9  a curtain of the element's light round the base, a sunburst behind the crown
# The path standard (from the pick on) stands at a front corner, a spear for A and a shield for B, and both banners carry
# the same sign.
#
# node(...) gives a Node3D "Trim" with one mesh of two surfaces at most: everything solid, everything of light. It is made
# for the way the building is turned, so banners and signs always face the front of the board. Everything stays over the
# building's own tiles. Meshes are cached per look.
#
# An Ink Legend building (docs/ink-legend.md) grows with its level itself, so it wears less, drawn as it is (ink(), further down):
#   2  a gold kerb round the base                   6  they grow
#   3  a broader one, gold points on its corners    7  one on the middle of every side too
#   4  the path's standard                          8  three on every corner
#   5  a crystal of the element on every corner     9  and gold blades all round: the base is a crown
extends RefCounted

const Kit := preload("res://godot/battle/battle_kit.gd")
const Shape := preload("res://godot/battle_ui/building_shape.gd")
const SOLID := preload("res://godot/battle_ui/shaders/building_trim.gdshader")
const LIGHT := preload("res://godot/battle_ui/shaders/building_trim_light.gdshader")

# the elements' light, deeper than the models' own glow (building_models.gd EGLOW) so it shows over pale stone in daylight
const TRIM_GLOW := {"Fire": "#ff6a10", "Frost": "#38c4ff", "Storm": "#8f7bff", "Earth": "#74d817", "Shadow": "#b03cff", "Light": "#ffe75e", "Aether": "#3df0b8"}
const GOLD := "#f7a71c"
const GOLD_D := "#c9780f"
const WOOD := "#5a3418"
const PALE := "#fff1cc"      # the signs on an orange cloth (the enemy's, with colourblind-safe colours), where gold wouldn't show
const KERB_IN := 0.03        # the kerb's outer face, in from the tile's edge
const KERB_W := 0.12
const KERB_Y := 0.25
const CROWN_R := 0.2
const BAN_W := 0.115         # half a banner's width, and its length
const BAN_H := 0.34
const SIGHT := 1.19           # how fast the battle camera's line of sight drops: the tangent of its pitch

static var _cache := {}
static var _solid: ShaderMaterial
static var _light: ShaderMaterial

# how much the trim adds over the building's own top at a level
static func height(lv: int) -> float:
	return 0.0 if lv < 6 else (0.45 if lv < 8 else 0.52)

# how high a banner's pole reaches at `at`: only as high as the banner needs to show over what stands in front of it, seen
# from the battle camera, so it hides little of what is behind. body: the building's model, unturned
static var _poles := {}
static func pole(at: Vector3, body: Mesh, rot: int) -> float:
	var key := "%d|%d|%s" % [body.get_instance_id(), rot, at]
	if _poles.has(key): return _poles[key]
	var back := Basis(Vector3.UP, rot * PI / 2) * at             # the pole's foot in the unturned model
	var front := Basis(Vector3.UP, rot * PI / 2) * Vector3.BACK
	var side := Vector3(front.z, 0, -front.x)
	var over := 0.0
	for i in body.get_surface_count():
		for v in (body.surface_get_arrays(i)[Mesh.ARRAY_VERTEX] as PackedVector3Array):
			var ahead: float = (v - back).dot(front)
			if ahead > 0.0 and absf((v - back).dot(side)) < 0.14: over = maxf(over, v.y - ahead * SIGHT)
	_poles[key] = clampf(over + BAN_H * 0.8, 0.85, 1.9)
	return _poles[key]

# sh: the building's shape (building_shape.gd shape_of); rot: quarter turns clockwise; top, crest: its model's, unturned;
# body: the building's own mesh, unturned; team: the team colour. null when the level shows nothing yet.
static func node(sh: Dictionary, rot: int, lv: int, path: String, team: String, element: String, top: float, crest: Vector3, body: Mesh) -> MeshInstance3D:
	if lv < 2 and path == "": return null
	rot = posmod(rot, 4)
	var key := "%d|%d|%d|%s|%s|%s" % [body.get_instance_id(), rot, mini(lv, 9), path, team, element]
	if not _cache.has(key): _cache[key] = _build(sh, rot, mini(lv, 9), path, team, TRIM_GLOW.get(element, "#ffffff"), top, crest, body)
	var mi := MeshInstance3D.new(); mi.name = "Trim"; mi.mesh = _cache[key][0]
	if _cache[key][1] != null:   # its light on its own: it is no part of the building to click, to rim or to burn
		var li := MeshInstance3D.new(); li.name = "Light"; li.mesh = _cache[key][1]
		li.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		li.add_to_group("light"); mi.add_child(li)
	return mi

static func set_calm(root: Node3D, calm: bool) -> void:
	_param(root, "calm", 1.0 if calm else 0.0, 0.0)

# the light on a base with several level 9 buildings gets fainter with each, so a full one doesn't drown in it
static func set_crowd(root: Node3D, prizes: int) -> void:
	_param(root, "strength", clampf(1.0 - 0.07 * (prizes - 2), 0.5, 1.0), 1.0)

static func _param(root: Node3D, what: StringName, to: float, was: float) -> void:
	var mi := root.get_node_or_null("Trim/Light") as MeshInstance3D
	if mi == null or mi.get_meta(what, was) == to: return
	mi.set_meta(what, to)
	mi.set_instance_shader_parameter(what, to)

# the shape as it lies on the board after `rot` quarter turns clockwise
static func turned(sh: Dictionary, rot: int) -> Dictionary:
	var s := {"w": sh.w, "h": sh.h, "cells": sh.cells, "has": sh.has}
	for i in rot:
		var cells := []; var has := {}
		for c in s.cells: var q := Vector2i(s.h - 1 - c.y, c.x); cells.append(q); has[q] = true
		s = {"w": s.h, "h": s.w, "cells": cells, "has": has}
	return s

# the outline's outer corners: [[tile, (-1 or 1, -1 or 1)]]
static func corners(s: Dictionary) -> Array:
	var out := []
	for c in s.cells:
		for d in [Vector2i(-1, -1), Vector2i(1, -1), Vector2i(-1, 1), Vector2i(1, 1)]:
			if not s.has.has(c + Vector2i(d.x, 0)) and not s.has.has(c + Vector2i(0, d.y)): out.append([c, d])
	return out

# the tile whose outer corner facing `d` reaches furthest that way (sideways counts a little less than forward or back)
static func _far(s: Dictionary, all: Array, d: Vector2i) -> Vector2i:
	var best := Vector2i.ZERO; var bk := -INF
	for c in all:
		if c[1] != d: continue
		var m := Shape.at(s, c[0])
		var k: float = m.x * d.x * 0.6 + m.z * d.y
		if k > bk: bk = k; best = c[0]
	return best

static func _build(sh: Dictionary, rot: int, lv: int, path: String, team: String, glow: String, top: float, crest: Vector3, body: Mesh) -> Array:   # [its solid pieces' mesh, its light's or null]
	var s := turned(sh, rot)
	var all := corners(s)
	var P := Parts.new()
	var L := Parts.new()
	# the banners
	if lv >= 2:
		var tl := _far(s, all, Vector2i(-1, -1)); var tr := _far(s, all, Vector2i(1, -1))
		var l := Shape.at(s, tl) + Vector3(-0.3, 0, -0.33); var r := Shape.at(s, tr) + Vector3(0.3, 0, -0.33)
		var hl := pole(l, body, rot); var hr := pole(r, body, rot)
		if tl == tr: hl = maxf(hl, hr); hr = hl   # side by side: a pair of the same height
		_banner(P, l, hl, team, path)
		if lv >= 4: _banner(P, r, hr, team, path)
	# the kerb
	if lv >= 3:
		for e in Shape.bars(s, KERB_IN + KERB_W / 2, KERB_Y - 0.05, KERB_W - 0.03, 0.1): P.add(e[0], e[1], GOLD, 1.0)
		for e in Shape.bars(s, KERB_IN + KERB_W / 2, 0.1, KERB_W + 0.03, 0.1): P.add(e[0], e[1], GOLD_D, 1.0)
	if lv >= 5:
		var gem := _octa()
		for c in all:
			var at: Vector3 = Shape.at(s, c[0], KERB_Y) + Vector3(c[1].x, 0, c[1].y) * (0.5 - KERB_IN - KERB_W / 2)
			var k := 0.09 if lv < 7 else 0.105
			P.add(Kit.box(KERB_W + 0.05, 0.07, KERB_W + 0.05), Transform3D(Basis(), at), GOLD, 1.0)
			P.add(gem, Transform3D(Basis.from_scale(Vector3(k, k * 1.5, k)), at + Vector3(0, 0.03 + k * 1.2, 0)), glow, 0.5)
			if lv >= 7: L.card(at + Vector3(0, 0.03 + k * 1.2, 0), 0.34, glow, 3.0)
	# the crown, over the crest but never past its own tile
	if lv >= 6:
		var c0 := Basis(Vector3.UP, -rot * PI / 2) * crest
		var r := CROWN_R if lv < 8 else CROWN_R * 1.18
		var best := Shape.at(s, s.cells[0]); 
		for c in s.cells:
			var m := Shape.at(s, c)
			if Vector2(m.x - c0.x, m.z - c0.z).length() < Vector2(best.x - c0.x, best.z - c0.z).length(): best = m
		var room := maxf(0.0, 0.5 - (r * 1.5))   # its points lean out
		var cp := Vector3(clampf(c0.x, best.x - room, best.x + room), top + 0.07, clampf(c0.z, best.z - room, best.z + room))
		_crown(P, cp, r, glow, lv >= 8)
		if lv >= 9: L.card(cp + Vector3(0, 0.16, 0), 0.75, glow, 2.0)
	if lv >= 9:
		var run := 0.0
		for e in Shape.sides(s, KERB_IN + 0.02):
			var o := Vector3(e[1].x, 0, e[1].y); var al := Vector3(e[1].y, 0, -e[1].x)
			var m := Shape.at(s, e[0], KERB_Y - 0.03) + o * (0.5 - KERB_IN - 0.02)
			L.wall(m + al * float(e[2]), m + al * float(e[3]), 0.7, run, glow)
			run += float(e[3]) - float(e[2])
	if path != "": _standard(P, s, all, rot, path, team)
	var out := ArrayMesh.new()
	if _solid == null:
		_solid = ShaderMaterial.new(); _solid.shader = SOLID
		_light = ShaderMaterial.new(); _light.shader = LIGHT; _light.render_priority = 2
	P.into(out, _solid)
	if L.v.is_empty(): return [out, null]
	var lit := ArrayMesh.new(); L.into(lit, _light)
	lit.custom_aabb = lit.get_aabb().grow(0.9)   # the sunburst reaches past its own corners
	return [out, lit]

# a team banner on a crossbar, gold at the top and hem, with the path's sign on it: small, so a full base stays readable
# (Evan, 2026-12-23: "Shrink banners first")
static func _banner(P: Parts, at: Vector3, h: float, team: String, path: String) -> void:
	P.add(Kit.cyl(0.018, 0.024, h, 6), Transform3D(Basis(), at + Vector3(0, h / 2, 0)), WOOD, 0.0)
	P.add(Kit.box(BAN_W * 2 + 0.04, 0.036, 0.036), Transform3D(Basis(), at + Vector3(0, h - 0.03, 0.025)), GOLD, 1.0)
	P.add(_octa(), Transform3D(Basis.from_scale(Vector3(0.045, 0.07, 0.045)), at + Vector3(0, h + 0.05, 0)), GOLD, 1.0)
	var top := at + Vector3(0, h - 0.045, 0.04)
	var w := BAN_W; var ln := BAN_H; var lean := BAN_H * 0.3
	var p := func(x: float, y: float, z := 0.0) -> Vector3: return top + Vector3(x * w, -y * ln, lean * y + z)
	P.cloth([p.call(-1, 0), p.call(1, 0), p.call(1, 0.4), p.call(-1, 0.4)], [0, 0, 0.4, 0.4], team, 0.0)
	P.cloth([p.call(-1, 0.4), p.call(1, 0.4), p.call(1, 0.8), p.call(-1, 0.8)], [0.4, 0.4, 0.8, 0.8], team, 0.0)
	# the hem: a gold band and a swallowtail
	P.cloth([p.call(-1, 0.70, 0.006), p.call(1, 0.70, 0.006), p.call(1, 0.84, 0.006), p.call(-1, 0.84, 0.006)], [0.72, 0.72, 0.84, 0.84], GOLD, 1.0)
	P.cloth([p.call(-1, 0.8), p.call(0, 0.8), p.call(-0.5, 0.9), p.call(-1, 1.08)], [0.8, 0.8, 0.9, 1.0], team, 0.0)
	P.cloth([p.call(0, 0.8), p.call(1, 0.8), p.call(1, 1.08), p.call(0.5, 0.9)], [0.8, 0.8, 1.0, 0.9], team, 0.0)
	var c := p.call(0, 0.4, 0.02) as Vector3
	var tilt := Basis(Vector3.RIGHT, -atan2(lean, ln))
	_sign(P, Transform3D(tilt.scaled(Vector3.ONE * BAN_H * 1.15), c), path, team, _ink(team), 0.4)

# what a sign on a team cloth is made of: gold, or pale cloth where gold wouldn't show
static func _ink(team: String) -> Array:
	var h := Color(team).h
	return [PALE, 0.0] if h > 0.06 and h < 0.17 else [GOLD, 1.0]

# the path's sign facing +z, about 0.4 tall: a spearhead (A), a round shield (B); a plain gold lozenge before the pick
static func _sign(P: Parts, xf: Transform3D, path: String, team: String, ink: Array, sway := 0.0) -> void:
	match path:
		"A":
			P.flat([Vector2(0, 0.24), Vector2(0.1, 0.02), Vector2(0.035, -0.06), Vector2(0.035, -0.22), Vector2(-0.035, -0.22), Vector2(-0.035, -0.06), Vector2(-0.1, 0.02)], xf, ink[0], ink[1], sway)
			P.flat([Vector2(-0.12, -0.07), Vector2(0.12, -0.07), Vector2(0.12, -0.115), Vector2(-0.12, -0.115)], xf * Transform3D(Basis(), Vector3(0, 0, 0.012)), ink[0], ink[1], sway)
		"B":
			var ring := []; var inn := []
			for i in 14: ring.append(Vector2.from_angle(TAU * i / 14) * 0.19); inn.append(Vector2.from_angle(TAU * i / 14) * 0.125)
			P.flat(ring, xf, ink[0], ink[1], sway)
			P.flat(inn, xf * Transform3D(Basis(), Vector3(0, 0, 0.01)), team, 0.0, sway)
			P.flat([Vector2(0, 0.07), Vector2(0.07, 0), Vector2(0, -0.07), Vector2(-0.07, 0)], xf * Transform3D(Basis(), Vector3(0, 0, 0.02)), ink[0], ink[1], sway)
		_: P.flat([Vector2(0, 0.13), Vector2(0.09, 0), Vector2(0, -0.13), Vector2(-0.09, 0)], xf, ink[0], ink[1], sway)

# the path's standard: a big solid sign on a pole at the front right corner, tipped back toward the camera; at the front
# left when the building is turned so that the unit at the door stands on the right
static func _standard(P: Parts, s: Dictionary, all: Array, rot: int, path: String, team: String) -> void:
	var side := -1 if rot == 3 else 1
	var at := Shape.at(s, _far(s, all, Vector2i(side, 1))) + Vector3(0.27 * side, 0, 0.3)
	P.add(Kit.cyl(0.026, 0.032, 0.7, 6), Transform3D(Basis(), at + Vector3(0, 0.35, 0)), WOOD, 0.0)
	var b := Basis(Vector3.RIGHT, -0.5)
	var c := at + Vector3(0, 0.78, 0.02)
	if path == "A":
		# a broad leaf blade with a raised middle, a crossbar and a ribbon in the team colour
		var o := [Vector2(0, 0.4), Vector2(0.15, 0.04), Vector2(0, -0.1), Vector2(-0.15, 0.04)]
		P.gemflat(o, 0.06, Transform3D(b, c), GOLD, 1.0)
		P.add(Kit.box(0.3, 0.05, 0.05), Transform3D(b, c + Vector3(0, -0.12, 0)), GOLD, 1.0)
		P.flat([Vector2(-0.11, -0.15), Vector2(0.11, -0.15), Vector2(0.07, -0.36), Vector2(0, -0.29), Vector2(-0.07, -0.36)], Transform3D(b, c + Vector3(0, 0, 0.03)), team, 0.0, 0.3)
	else:
		var face := b * Basis(Vector3.RIGHT, PI / 2)
		P.add(Kit.cyl(0.2, 0.23, 0.06, 16), Transform3D(face, c), GOLD, 1.0)
		P.add(Kit.cyl(0.155, 0.155, 0.02, 16), Transform3D(face, c + b * Vector3(0, 0, 0.035)), team, 0.0)
		var ink := _ink(team)
		P.add(Kit.box(0.31, 0.05, 0.02), Transform3D(b, c + b * Vector3(0, 0, 0.045)), ink[0], ink[1])
		P.add(Kit.box(0.05, 0.31, 0.02), Transform3D(b, c + b * Vector3(0, 0, 0.045)), ink[0], ink[1])
		P.add(Kit.ball(0.06, 8, 5), Transform3D(b, c + b * Vector3(0, 0, 0.05)), GOLD, 1.0)

# a crown standing on `at`: a flared band, six tall points, dark inside, the element's gem standing in it
static func _crown(P: Parts, at: Vector3, r: float, glow: String, jewels: bool) -> void:
	P.add(Kit.cyl(r * 0.98, r * 0.84, r * 0.54, 12), Transform3D(Basis(), at + Vector3(0, r * 0.27, 0)), GOLD, 1.0, 0.0, 1.0)
	P.add(Kit.torus(r * 0.88, r * 0.12, 12), Transform3D(Basis(), at + Vector3(0, r * 0.06, 0)), GOLD_D, 1.0, 0.0, 1.0)
	P.add(Kit.cyl(r * 0.88, r * 0.88, 0.01, 12), Transform3D(Basis(), at + Vector3(0, r * 0.55, 0)), "#a85a12", 0.0, 0.0, 1.0)
	for i in 6:
		var a := TAU * i / 6
		var b := Basis(Vector3.UP, a) * Basis(Vector3.RIGHT, 0.25)
		var foot := at + Basis(Vector3.UP, a) * Vector3(0, r * 0.42, r * 0.93)
		P.gemflat([Vector2(0, r * 1.1), Vector2(r * 0.5, 0), Vector2(0, -r * 0.08), Vector2(-r * 0.5, 0)], r * 0.15, Transform3D(b, foot), GOLD, 1.0, 1.0)
		var tip := foot + b * Vector3(0, r * 1.15, 0)
		if jewels: P.add(_octa(), Transform3D(Basis.from_scale(Vector3(0.23, 0.33, 0.23) * r), tip), glow, 0.5, 0.0, 1.0)
		else: P.add(Kit.ball(r * 0.18, 6, 4), Transform3D(Basis(), tip), GOLD, 1.0, 0.0, 1.0)
	var k := r * 0.52
	P.add(_octa(), Transform3D(Basis.from_scale(Vector3(k, k * 1.5, k)), at + Vector3(0, r * 0.5 + k * 1.15, 0)), glow, 0.5, 0.0, 1.0)

static var _oct: Mesh
static func _octa() -> Mesh:
	if _oct == null:
		var P := Parts.new()
		for x in [1, -1]:
			for y in [1, -1]:
				for z in [1, -1]: P.tri([Vector3(x, 0, 0), Vector3(0, y, 0), Vector3(0, 0, z)], Vector3(x, y, z), Color.WHITE)
		var m := ArrayMesh.new(); P.into(m, null); _oct = m
	return _oct

# collects triangles with what the two shaders read: colour and kind, sway, crown
class Parts:
	var v := PackedVector3Array()
	var n := PackedVector3Array()
	var c := PackedColorArray()
	var uv := PackedVector2Array()
	var uv2 := PackedVector2Array()

	func _v(p: Vector3, nn: Vector3, col: Color, u := Vector2.ZERO, w := Vector2.ZERO) -> void:
		v.append(p); n.append(nn); c.append(col); uv.append(u); uv2.append(w)

	# a flat triangle whose front faces along `want` (Godot's front faces wind clockwise)
	func tri(p: Array, want: Vector3, col: Color, sway := [0.0, 0.0, 0.0], crown := 0.0, u := [0.0, 0.0, 0.0]) -> void:
		var x: Vector3 = (p[1] - p[0]).cross(p[2] - p[0])
		var front := x.dot(want) >= 0
		var nn := (x if front else -x).normalized()
		for i in ([0, 2, 1] if front else [0, 1, 2]): _v(p[i], nn, col, Vector2(u[i], sway[i]), Vector2(sway[i], crown))

	func add(m: Mesh, xf: Transform3D, hex: String, kind: float, sway := 0.0, crown := 0.0) -> void:
		var a := m.surface_get_arrays(0)
		var mv: PackedVector3Array = a[Mesh.ARRAY_VERTEX]; var mn: PackedVector3Array = a[Mesh.ARRAY_NORMAL]
		var ix = a[Mesh.ARRAY_INDEX]
		var nb := xf.basis.inverse().transposed()
		var col := Color(Color(hex), kind)
		if ix == null or ix.is_empty(): ix = range(mv.size())
		for i in ix: _v(xf * mv[i], (nb * mn[i]).normalized(), col, Vector2.ZERO, Vector2(sway, crown))

	# four corners in order, each with how far it sways (its folds run along how far across it is)
	func cloth(p: Array, sway: Array, hex: String, kind: float) -> void:
		var col := Color(Color(hex), kind)
		for t in [[0, 1, 2], [0, 2, 3]]:
			tri(t.map(func(i): return p[i]), Vector3.BACK, col, t.map(func(i): return sway[i]), 0.0, t.map(func(i): return p[i].x * 6.0))

	# a flat outline facing +z
	func flat(o: Array, xf: Transform3D, hex: String, kind: float, sway := 0.0) -> void:
		var ix := Geometry2D.triangulate_polygon(PackedVector2Array(o))
		for i in range(0, ix.size(), 3):
			var p := []
			for k in 3: p.append(xf * Vector3(o[ix[i + k]].x, o[ix[i + k]].y, 0))
			tri(p, xf.basis.z, Color(Color(hex), kind), [sway, sway, sway])

	# a four-cornered blade facing +z and -z, thickest in its middle
	func gemflat(o: Array, thick: float, xf: Transform3D, hex: String, kind: float, crown := 0.0) -> void:
		var mid := Vector2.ZERO
		for q in o: mid += q / o.size()
		for f in [1.0, -1.0]:
			for i in o.size():
				var a: Vector2 = o[i]; var b: Vector2 = o[(i + 1) % o.size()]
				tri([xf * Vector3(a.x, a.y, 0), xf * Vector3(b.x, b.y, 0), xf * Vector3(mid.x, mid.y, thick * f)], xf.basis.z * f, Color(Color(hex), kind), [0.0, 0.0, 0.0], crown)

	# a picture of light turned to the camera: kind 2 the sunburst, 3 a lamp
	func card(at: Vector3, size: float, hex: String, kind: float) -> void:
		for q in [Vector2(-1, -1), Vector2(-1, 1), Vector2(1, 1), Vector2(-1, -1), Vector2(1, 1), Vector2(1, -1)]:
			_v(at, Vector3.UP, Color(hex), q, Vector2(kind, size))

	# a standing sheet of light from a to b
	func wall(a: Vector3, b: Vector3, high: float, run: float, hex: String) -> void:
		var up := Vector3(0, high, 0); var ln := a.distance_to(b)
		for q in [[a, 0.0, 0.0], [a + up, 0.0, 1.0], [b + up, ln, 1.0], [a, 0.0, 0.0], [b + up, ln, 1.0], [b, ln, 0.0]]:
			_v(q[0], Vector3.UP, Color(hex), Vector2(run + q[1], q[2]), Vector2(1, 0))

	func into(m: ArrayMesh, mat: Material) -> void:
		if v.is_empty(): return
		var a := []; a.resize(Mesh.ARRAY_MAX)
		a[Mesh.ARRAY_VERTEX] = v; a[Mesh.ARRAY_NORMAL] = n; a[Mesh.ARRAY_COLOR] = c; a[Mesh.ARRAY_TEX_UV] = uv; a[Mesh.ARRAY_TEX_UV2] = uv2
		m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
		if mat: m.surface_set_material(m.get_surface_count() - 1, mat)

# ---------- Ink Legend ----------
# the trim of an ink building as a mesh for its own material (Ink.material): the same flat colours, pen line and cast shadow. In the model's space,
# y 0 the plinth's top, made for the way the building is turned, so that the standard faces the front. null when there is nothing to show. banner: the model
# has none of its own in the side's colour, so one stands where the path's standard will (with a rag of that colour)
static func ink(sh: Dictionary, rot: int, lv: int, path: String, banner := false) -> ArrayMesh:
	banner = banner and path == ""
	if lv < 2 and path == "" and not banner: return null
	rot = posmod(rot, 4)
	var key := "ink %s|%d|%d|%s|%s" % [sh.key, rot, mini(lv, 9), path, banner]
	if not _cache.has(key): _cache[key] = _ink_build(sh, rot, mini(lv, 9), path, banner)
	return _cache[key]

# palette slots (tools/blender/ink/strokes.py PAL; 32: gold, whatever the building's rarity; 33 and 34: cloth and field in the side's colour)
const S_CLOTH := 33
const S_FIELD := 34
const S_GLOW := 8
const S_WOOD := 20
const S_GOLD := 32
const RIM := 0.497            # the plinth's edge, from a tile's middle

static func _ink_build(sh: Dictionary, rot: int, lv: int, path: String, banner: bool) -> ArrayMesh:
	var s := turned(sh, rot); var all := corners(s)
	var P := Pen.new(); P.back = Basis(Vector3.UP, rot * PI / 2)
	if lv >= 2:
		var w := 0.075 if lv < 3 else 0.105; var h := 0.06 if lv < 3 else 0.085
		for e in Shape.sides(s, 0.5 - RIM):
			var o := Vector3(e[1].x, 0, e[1].y); var al := Vector3(e[1].y, 0, -e[1].x); var at := Shape.at(s, e[0])
			# higher on its outer side, so that the camera sees its top
			var cut := [o * RIM + Vector3(0, -0.02, 0), o * RIM + Vector3(0, h * 0.72, 0), o * (RIM - w * 0.42) + Vector3(0, h, 0), o * (RIM - w) + Vector3(0, -0.02, 0)]
			P.solid(cut.map(func(q): return at + al * float(e[2]) + q), cut.map(func(q): return at + al * float(e[3]) + q), S_GOLD, 0.9)
			var ln: float = float(e[3]) - float(e[2]); var mid := at + o * (RIM - w * 0.45) + al * (float(e[2]) + ln / 2)
			if lv >= 7: _crystal(P, mid + Vector3(0, h * 0.6, 0), o, 0.19 if lv < 9 else 0.22, 0.05)
			if lv >= 9:
				var n := maxi(2, roundi(ln / 0.17))
				for i in n:
					if n % 2 == 1 and i == n / 2: continue
					P.blade(at + o * (RIM - 0.03) + al * (float(e[2]) + ln * (i + 0.5) / n) + Vector3(0, h * 0.6, 0), Vector3.UP + o * 0.12, al, 0.15, 0.05, 0.022, S_GOLD, 0.8)
	if lv >= 3:
		for c in all:
			var o := Vector3(c[1].x, 0, c[1].y); var foot: Vector3 = Shape.at(s, c[0]) + o * (RIM - 0.075)
			P.spike(foot + Vector3(0, -0.02, 0), Vector3.UP, 0.105, 0.075, 0.13 if lv < 5 else 0.10, S_GOLD, 1.0)
			if lv < 5: P.spike(foot + Vector3(0, 0.1, 0), Vector3.UP + o * 0.10, 0.055, 0.03, 0.17, S_GOLD, 0.9)
			else:
				var k: float = [0.21, 0.29, 0.29, 0.32, 0.38][lv - 5]
				_crystal(P, foot + Vector3(0, 0.07, 0), o, k, 0.045 + k * 0.10)
				if lv >= 8:
					for d in [Vector3(o.x, 0, 0), Vector3(0, 0, o.z)]: _crystal(P, foot + Vector3(0, 0.05, 0) - d * 0.12, o - d * 1.6, k * 0.6, 0.045)
	if path != "": _ink_standard(P, s, all, rot, path)
	if banner: _ink_banner(P, s, all, rot)
	return P.mesh()

# a splinter of the element, leaning out
static func _crystal(P: Pen, at: Vector3, out: Vector3, tall: float, wide: float) -> void:
	P.spike(at, Vector3.UP + out * 0.22, wide, tall * 0.34, tall, S_GLOW, 1.0)

# a small banner with two tails on a leaning pole
static func _ink_banner(P: Pen, s: Dictionary, all: Array, rot: int) -> void:
	var side := -1 if rot == 3 else 1
	var at := Shape.at(s, _far(s, all, Vector2i(side, 1))) + Vector3(0.40 * side, 0, 0.40)
	P.spike(at + Vector3(0, -0.02, 0), Vector3.UP, 0.028, 0.024, 0.80, S_WOOD, 1.1, 5)
	var b := Basis(Vector3.RIGHT, -0.45); var c := at + Vector3(0, 0.70, 0.03)
	var X := func(x: float, y: float, z := 0.0) -> Vector3: return c + b * Vector3(x, y, z)
	P.plate([X.call(0.17, 0.02), X.call(0.17, -0.025), X.call(-0.17, -0.025), X.call(-0.17, 0.02)], b.z, 0.035, S_GOLD, 0.9)
	for q in [[-0.15, 0.0, -0.44], [0.0, 0.15, -0.40]]:
		P.cloth([X.call(q[0], -0.02, 0.03), X.call(q[1], -0.02, 0.03)], [X.call(q[0], -0.26, 0.05), X.call(q[1], -0.26, 0.05)], X.call((q[0] + q[1]) * 0.7, q[2], 0.05), b.z)

# the path's standard, bigger than life: a spear head for A, a round shield for B, over a rag in the team's colour
static func _ink_standard(P: Pen, s: Dictionary, all: Array, rot: int, path: String) -> void:
	var side := -1 if rot == 3 else 1          # (the unit at the door is on the right then)
	var at := Shape.at(s, _far(s, all, Vector2i(side, 1))) + Vector3(0.37 * side, 0, 0.37)
	P.spike(at + Vector3(0, -0.02, 0), Vector3.UP, 0.035, 0.03, 0.86, S_WOOD, 1.2, 5)
	var b := Basis(Vector3.RIGHT, -0.45); var c := at + Vector3(0, 0.80, 0.03)
	var X := func(x: float, y: float, z := 0.0) -> Vector3: return c + b * Vector3(x, y, z)
	if path == "A":
		P.plate([X.call(0, 0.66), X.call(0.14, 0.17), X.call(0.05, 0.03), X.call(-0.05, 0.03), X.call(-0.14, 0.17)], b.z, 0.06, S_GOLD, 1.5)
		P.plate([X.call(0.23, 0.13), X.call(0.03, -0.09), X.call(-0.03, -0.09), X.call(-0.23, 0.13), X.call(0, 0.0)], b.z, 0.04, S_GOLD, 1.2)
	else:
		var rim := []; var inn := []
		for i in 12: var d := Vector2.from_angle(TAU * i / 12); rim.append(X.call(d.x * 0.235, d.y * 0.235 + 0.13)); inn.append(X.call(d.x * 0.17, d.y * 0.17 + 0.13, 0.035))
		P.plate(rim, b.z, 0.045, S_GOLD, 1.5)
		P.plate(inn, b.z, 0.03, S_FIELD, 0.5)
		P.plate([X.call(0, 0.27, 0.06), X.call(0.055, 0.13, 0.06), X.call(0, -0.01, 0.06), X.call(-0.055, 0.13, 0.06)], b.z, 0.035, S_GOLD, 0.7)
	# the rag: it hangs below the sign and sways by its tails
	for q in [[-0.115, -0.005, -0.44], [0.005, 0.115, -0.36]]:
		P.cloth([X.call(q[0], -0.08, 0.03), X.call(q[1], -0.08, 0.03)], [X.call(q[0] * 1.15, -0.24, 0.045), X.call(q[1] * 1.15, -0.24, 0.045)], X.call((q[0] + q[1]) * 0.62, q[2], 0.05), b.z)

# puts closed shapes together with what ink_building.gdshader reads: UV.x the slot, UV.y the pen line's weight, COLOR (light in corners, -, the part's own
# number, how far along it is: down a cloth, up a flame), TANGENT its corners' smoothed normals, along which the pen line grows
class Pen:
	var back := Basis()       # from the board's space into the model's, which is turned
	var v := PackedVector3Array(); var n := PackedVector3Array(); var t := PackedFloat32Array(); var c := PackedColorArray(); var uv := PackedVector2Array()
	var parts := 0

	# faces: flat polygons (their corners in a row) of a shape that bulges everywhere; way: which side is out, when it is flat. f: how far along a corner is
	func shape(faces: Array, slot: int, line: float, f := Callable(), way := Vector3.ZERO) -> void:
		var mid := Vector3.ZERO; var k := 0
		for q in faces: for p in q: mid += p; k += 1
		mid /= k; parts += 1
		var soft := {}; var out := []
		for q in faces:
			var nn: Vector3 = (q[1] - q[0]).cross(q[2] - q[0]).normalized(); var m := Vector3.ZERO
			for p in q: m += p / q.size()
			if nn.dot(way if way != Vector3.ZERO else m - mid) < 0: nn = -nn
			out.append(nn)
			for p in q: var w: Vector3 = p.snappedf(0.0005); soft[w] = soft.get(w, Vector3.ZERO) + nn
		for i in faces.size():
			var q: Array = faces[i]; var nn: Vector3 = out[i]
			for j in range(1, q.size() - 1):
				var tri := [q[0], q[j], q[j + 1]]
				if (tri[1] - tri[0]).cross(tri[2] - tri[0]).dot(nn) > 0: tri = [q[0], q[j + 1], q[j]]      # Godot's front faces wind clockwise
				for p in tri:
					var g: Vector3 = back * (soft[p.snappedf(0.0005)] as Vector3).normalized()
					v.append(back * p); n.append(back * nn); t.append_array([g.x, g.y, g.z, 1.0])
					c.append(Color(0.8, 0.0, fmod(parts * 0.381, 1.0), f.call(p) if f.is_valid() else 0.5)); uv.append(Vector2((slot + 0.5) / 32.0, line / 4.0))

	# a bar between two outlines with as many corners
	func solid(a: Array, b: Array, slot: int, line: float) -> void:
		var faces := [a, b]
		for i in a.size(): var j := (i + 1) % a.size(); faces.append([a[i], a[j], b[j], b[i]])
		shape(faces, slot, line)

	# a point: from a narrow foot out to its widest at `belly`, then to its tip
	func spike(foot: Vector3, up: Vector3, wide: float, belly: float, tall: float, slot: int, line: float, sides := 4) -> void:
		up = up.normalized(); var x := up.cross(Vector3(0.3, 0, 1)).normalized(); var z := x.cross(up); var lo := []; var hi := []; var tip := foot + up * tall
		for i in sides:
			var a := TAU * i / sides + 0.35; var d := x * cos(a) + z * sin(a)
			lo.append(foot + d * wide * 0.72); hi.append(foot + d * wide + up * belly)
		var faces := [lo]
		for i in sides: var j := (i + 1) % sides; faces.append([lo[i], lo[j], hi[j], hi[i]]); faces.append([hi[i], hi[j], tip])
		shape(faces, slot, line, func(p): return clampf((p - foot).dot(up) / tall, 0.0, 1.0))

	# a flat blade with a ridge down both sides
	func blade(foot: Vector3, up: Vector3, side: Vector3, tall: float, wide: float, thick: float, slot: int, line: float) -> void:
		up = up.normalized(); var f := side.cross(up).normalized() * thick; var tip := foot + up * tall; var m := foot + up * tall * 0.35
		var l := foot - side * wide; var r := foot + side * wide
		shape([[l, m + f, tip], [m + f, r, tip], [l, foot + f, m + f], [foot + f, r, m + f], [r, m - f, tip], [m - f, l, tip], [r, foot - f, m - f], [foot - f, l, m - f], [l, foot + f, r, foot - f]], slot, line)

	# an outline facing `front`, raised to a ridge in its middle on both sides
	func plate(o: Array, front: Vector3, thick: float, slot: int, line: float) -> void:
		var mid := Vector3.ZERO; var faces := []
		for p in o: mid += p / o.size()
		for i in o.size(): for k in [1.0, -1.0]: faces.append([o[i], o[(i + 1) % o.size()], mid + front * thick * k])
		shape(faces, slot, line)

	# a rag of one bend, from its bar over its middle to its point
	func cloth(a: Array, m: Array, tip: Vector3, front: Vector3) -> void:
		var top: Vector3 = (a[0] + a[1]) / 2; var ln := top.distance_to(tip); var f := func(p): return clampf(p.distance_to(top) / ln, 0.0, 1.0) * 0.9
		for k in [0.004, -0.004]:
			var d: Vector3 = front * k; shape([[a[0] + d, a[1] + d, m[1] + d, m[0] + d], [m[0] + d, m[1] + d, tip + d]], S_CLOTH, 0.8, f, front * k)

	func mesh() -> ArrayMesh:
		var a := []; a.resize(Mesh.ARRAY_MAX)
		a[Mesh.ARRAY_VERTEX] = v; a[Mesh.ARRAY_NORMAL] = n; a[Mesh.ARRAY_TANGENT] = t; a[Mesh.ARRAY_COLOR] = c; a[Mesh.ARRAY_TEX_UV] = uv
		var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
		m.custom_aabb = m.get_aabb().grow(0.1)
		return m
