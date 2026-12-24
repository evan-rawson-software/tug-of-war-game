# Living Element: dusk in a broken world held together by magic. The lane is a colossal bridge of faceted slabs hanging over an
# abyss of slow cloud, with islands, crystals and ruins drifting at every height. Built in code, laid out from the seed.
extends "res://godot/battle/lands/land.gd"

const SLATE := Color("#6d755b")      # the paving
const BODY := Color("#4a4e54")       # the rock under it
const DEEP := Color("#3b3b47")
const TURF := Color("#53615a")       # moss on the islands
const RUIN := Color("#69737a")
const METAL := Color("#57524c")
const AIR := Color("#434c60")        # the air at the world's edge
const AIR_THICK := Color("#7d8f97")
const MOON := Color("#bfe0d4")
const ROSE := Color("#e0ac96")
const LEAF := [[Color("#69827d"), Color("#5a7774"), Color("#7a8b81")], [Color("#8a6a71"), Color("#7a626d"), Color("#977673")]]

# ---------- a mesh of flat facets ----------
# e: one code an edge (ab, bc, ca): 0 nothing (the plane goes on), 1 a chipped bright line, 2 a seam of light
class Facets:
	var v := PackedVector3Array(); var n := PackedVector3Array(); var c := PackedColorArray()
	var u := PackedVector2Array(); var u2 := PackedVector2Array()
	var x := Transform3D.IDENTITY       # where the next pieces go
	var ph := 0.0                       # their bob (0: still)
	var r: Callable
	var flag := 0                       # more bits for UV2.y: 8 a bright joint, 16 to 240 how far up a chain
	func _init(rnd: Callable) -> void: r = rnd
	func rr(a: float, b: float) -> float: return a + (b - a) * r.call()
	func shade(col: Color, k: float) -> Color: return Color(col.r * k, col.g * k, col.b * k)
	func tri(a: Vector3, b: Vector3, d: Vector3, col, hint: Vector3, e := Vector3i(1, 1, 1), nor = null) -> void:
		a = x * a; b = x * b; d = x * d; hint = x.basis * hint
		var m := (b - a).cross(d - a); var ar := m.length()
		if ar < 1e-5: return
		var cols: Array = col if col is Array else [col, col, col]
		if m.dot(hint) > 0.0:      # Godot's front faces wind clockwise
			var t := b; b = d; d = t; m = -m
			e = Vector3i(e.z, e.y, e.x); cols = [cols[0], cols[2], cols[1]]
		var nn: Vector3 = -m / ar if nor == null else (x.basis * nor).normalized()
		var hs := [ar / (b - a).length(), ar / (d - b).length(), ar / (a - d).length()]
		var fl := float((1 if e.x == 2 else 0) + (2 if e.y == 2 else 0) + (4 if e.z == 2 else 0) + flag)
		v.append(a); v.append(b); v.append(d)
		for i in 3:
			n.append(nn); var k: Color = cols[i]; c.append(Color(k.r, k.g, k.b, ph))
			var ab: float = 99.0 if e.x == 0 else (hs[0] if i == 2 else 0.0)
			var bc: float = 99.0 if e.y == 0 else (hs[1] if i == 0 else 0.0)
			var ca: float = 99.0 if e.z == 0 else (hs[2] if i == 1 else 0.0)
			u.append(Vector2(ab, bc)); u2.append(Vector2(ca, fl))
	# a, b, c, d round the face; the diagonal shows only where rough
	func quad(a: Vector3, b: Vector3, d: Vector3, f: Vector3, col, hint: Vector3, e := Vector4i(1, 1, 1, 1), diag := 0) -> void:
		var k: Array = col if col is Array else [col, col, col, col]
		tri(a, b, d, [k[0], k[1], k[2]], hint, Vector3i(e.x, e.y, diag)); tri(a, d, f, [k[0], k[2], k[3]], hint, Vector3i(diag, e.z, e.w))
	# skins a stack of rings (each the same count of points), closed at both ends if asked
	func loft(rings: Array, cols: Array, top := true, bottom := false, up := 1, rough := 0) -> void:
		var m: int = rings[0].size(); var mid := []
		for q in rings:
			var s := Vector3.ZERO
			for p in q: s += p
			mid.append(s / m)
		for i in rings.size() - 1:
			var ax: Vector3 = (mid[i] + mid[i + 1]) / 2.0
			for j in m:
				var k := (j + 1) % m
				var a: Vector3 = rings[i][j]; var b: Vector3 = rings[i][k]; var d: Vector3 = rings[i + 1][k]; var f: Vector3 = rings[i + 1][j]
				var sh := rr(0.9, 1.1)
				quad(a, b, d, f, [shade(cols[i], sh), shade(cols[i], sh), shade(cols[i + 1], sh), shade(cols[i + 1], sh)], (a + b + d + f) / 4.0 - ax, Vector4i(1, up, 1, up), rough)
		var ends := []
		if top: ends.append(rings.size() - 1)
		if bottom: ends.append(0)
		for i in ends:
			var h: Vector3 = mid[i] - mid[i - 1 if i else 1]
			for j in m: tri(rings[i][j], rings[i][(j + 1) % m], mid[i], cols[i], h, Vector3i(1, 0, 0))
	func ring(m: int, rad: float, y: float, jit := 0.0, at := Vector3.ZERO, turn := 0.0, sq := 1.0) -> Array:
		var out := []
		for i in m:
			var a := (i + turn) / m * TAU
			var q: float = rad * (1.0 + (r.call() - 0.5) * 2.0 * jit)
			out.append(at + Vector3(cos(a) * q, y + (r.call() - 0.5) * jit * rad * 0.6, sin(a) * q * sq))
		return out
	# a block with chamfered top and foot
	func block(w: float, h: float, d: float, col: Color, ch := 0.08, jit := 0.03, up := 1) -> void:
		var rings := []
		for l in [[0.0, ch], [ch, 0.0], [h - ch, 0.0], [h, ch]]:
			var q := []
			for s in [[-1, -1], [1, -1], [1, 1], [-1, 1]]:
				q.append(Vector3(s[0] * (w / 2 - l[1]) + rr(-jit, jit), l[0] + rr(-jit, jit) * 0.4, s[1] * (d / 2 - l[1]) + rr(-jit, jit)))
			rings.append(q)
		loft(rings, [shade(col, 0.8), col, col, shade(col, 1.08)], true, true, up)
	# a cut rock: an icosahedron pulled out of true
	const IV := [Vector3(-.526, .851, 0), Vector3(.526, .851, 0), Vector3(-.526, -.851, 0), Vector3(.526, -.851, 0), Vector3(0, -.526, .851), Vector3(0, .526, .851),
		Vector3(0, -.526, -.851), Vector3(0, .526, -.851), Vector3(.851, 0, -.526), Vector3(.851, 0, .526), Vector3(-.851, 0, -.526), Vector3(-.851, 0, .526)]
	const IF := [[0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11], [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6], [7, 1, 8], [3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9], [4, 9, 5], [2, 4, 11], [6, 2, 10], [8, 6, 7], [9, 8, 1]]
	func rock(at: Vector3, s: Vector3, col: Color, jit := 0.22, glow := 0.0, topcol = null, edges := true) -> void:
		var p := []; var b := Basis.from_euler(Vector3(rr(-0.4, 0.4), rr(0, TAU), rr(-0.4, 0.4)))
		for q: Vector3 in IV: p.append(at + (b * q) * s * rr(1.0 - jit, 1.0 + jit))
		for f in IF:
			var m: Vector3 = (p[f[0]] + p[f[1]] + p[f[2]]) / 3.0 - at
			var g := 2 if m.y < 0.0 and r.call() < glow else 1
			var cc: Color = topcol if topcol != null and m.normalized().y > 0.72 else col
			tri(p[f[0]], p[f[1]], p[f[2]], shade(cc, rr(0.86, 1.14)), m, Vector3i(g, 1, 1) if edges else Vector3i(g if g == 2 else 0, 0, 0))
	func mesh() -> ArrayMesh:
		var out := ArrayMesh.new()
		if v.is_empty(): return out
		var arr := []; arr.resize(Mesh.ARRAY_MAX)
		arr[Mesh.ARRAY_VERTEX] = v; arr[Mesh.ARRAY_NORMAL] = n; arr[Mesh.ARRAY_COLOR] = c; arr[Mesh.ARRAY_TEX_UV] = u; arr[Mesh.ARRAY_TEX_UV2] = u2
		out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
		return out

# ---------- light and air ----------
var _env: Environment
func style_world(env: Environment, sun: DirectionalLight3D) -> void:
	_env = env
	env.background_color = AIR
	env.ambient_light_color = Color("#b9b4d2"); env.ambient_light_energy = 0.52
	env.tonemap_exposure = 1.0; env.tonemap_white = 1.7
	env.adjustment_saturation = 1.14; env.adjustment_contrast = 1.07
	env.glow_enabled = true; env.glow_intensity = 0.5; env.glow_bloom = 0.0; env.glow_hdr_threshold = 0.9; env.glow_blend_mode = Environment.GLOW_BLEND_MODE_SCREEN
	env.ssao_radius = 1.6; env.ssao_intensity = 1.6
	sun.light_color = Color("#dfe8ff"); sun.light_energy = 1.55
	sun.shadow_opacity = 0.78; sun.shadow_blur = 1.1
	sun.look_at_from_position(Vector3(-9, 14, 4.5), Vector3.ZERO)

func chasm_look() -> Dictionary: return {"rock": Color("#6d755b"), "dark": Color("#1c2130"), "ember": MOON, "glow": 0.45}

func style_fog(env: Environment, thick: bool) -> void:
	env.fog_light_color = Color("#6b7f89") if thick else Color("#2c3946")
	env.fog_depth_begin = 50.0 if thick else 150.0
	env.fog_depth_end = 118.0 if thick else 420.0
	env.fog_density = 0.92
	env.background_color = AIR_THICK if thick else AIR
	_abyss.set_shader_parameter("veil", 0.72 if thick else 0.0)
	_abyss.set_shader_parameter("rim", env.background_color)
	# the stone fogs itself (living.gdshaderinc), begun as far off as battle_view.gd begins the air's own on a bigger lane
	var far: float = maxf(1.0, view.camera.far_out) if view and view.camera else 1.0
	for m in _airy: m.set_shader_parameter("fog_col", env.fog_light_color); m.set_shader_parameter("fog_span", Vector3(env.fog_depth_begin * far, env.fog_depth_end * far, env.fog_density))

func set_calm(on: bool) -> void:
	super.set_calm(on)
	for m in _mats: m.set_shader_parameter("calm", 1.0 if on else 0.0)

# the minimap's picture: the drop is a flat dusk blue, the bridge pale on it
func map_light(env: Environment) -> void:
	env.background_color = Color("#1c2a3c")
	env.ambient_light_color = Color("#d3d6e6"); env.ambient_light_energy = 0.75

func court(m: ShaderMaterial) -> void:
	m.set_shader_parameter("tone", Vector3(0.94, 0.97, 0.93)); m.set_shader_parameter("wild_tone", Vector3(0.86, 1.0, 1.06))

# ---------- materials, the abyss ----------
var _stone: ShaderMaterial; var _pave: ShaderMaterial; var _gem: ShaderMaterial; var _abyss: ShaderMaterial; var _cloth: ShaderMaterial; var _fall: ShaderMaterial; var _mote: ShaderMaterial
var _mats: Array = []; var _airy: Array = []      # all of them; those that fog themselves
var _deck_mi: MeshInstance3D
var _outline := PackedVector2Array()   # the bridge's own outline (x, z)
var _dirty := true

func _build_ground() -> void:
	var nz := png("noise.png")
	_stone = shader_mat("facet.gdshader", {"noise": nz}); _pave = shader_mat("facet.gdshader", {"noise": nz, "deck": 1.0})
	_gem = shader_mat("crystal.gdshader", {"noise": nz}); _abyss = shader_mat("abyss.gdshader", {"noise": nz, "cloud": png("cloud.png"), "rim": AIR})
	_cloth = shader_mat("cloth.gdshader", {"noise": nz}); _fall = shader_mat("fall.gdshader", {"noise": nz}); _mote = shader_mat("mote.gdshader")
	_mats = [_stone, _pave, _gem, _abyss, _cloth, _fall, _mote]; _airy = [_stone, _pave, _gem]
	_dye()
	_drop = mesh_node(_bowl(), _abyss); _drop.name = "Abyss"; _drop.position.y = -DROP; _drop.add_to_group("off_map")
	road = MeshInstance3D.new(); road.name = "Road"; road.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON; add_child(road)
	_deck_mi = mesh_node(null, _stone, true); _deck_mi.name = "Bridge"

# the clouds: a round floor that turns up at its rim, so that from low down (the title) the air goes on over the horizon
func _bowl() -> ArrayMesh:
	var v := PackedVector3Array([Vector3.ZERO]); var ind := PackedInt32Array()
	for i in 40:
		var d := Vector3(cos(i / 40.0 * TAU), 0, sin(i / 40.0 * TAU)) * 235.0
		v.append(d); v.append(d + Vector3(0, DROP + 45.0, 0))
		var a := 1 + i * 2; var b := 1 + (i + 1) % 40 * 2
		ind.append_array([0, a, b, a, a + 1, b, b, a + 1, b + 1])
	var arr := []; arr.resize(Mesh.ARRAY_MAX); arr[Mesh.ARRAY_VERTEX] = v; arr[Mesh.ARRAY_INDEX] = ind
	var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	return m

const DROP := 60.0                     # how far down the clouds are
var _drop: MeshInstance3D

# the paving is laid once, by build_scenery: it needs the lane's size and the base's place, which come one after the other
func _build_road() -> void: _dirty = true
func set_base_box(r: Rect2) -> void: base_box = r; _seed = -1; _dirty = true

# both sides' cloth: a colour of the shader, so nothing is laid out again
func _dye() -> void: _cloth.set_shader_parameter("mine", Color(teams[0])); _cloth.set_shader_parameter("theirs", Color(teams[1]))
func set_teams(cols: Array) -> void:
	var s := _seed
	_seed = -1; super.set_teams(cols); _seed = s
	_dye()

# the drop, the islands and the river far below move as the battle camera sees them: where a thing y lower shows on the ground
var _lean := Vector2(0.341, 0.766)
func _look() -> void:
	var az := deg_to_rad(66.0)
	if view and view.camera and view.camera._fit_battle.has("az"): az = view.camera._fit_battle.az
	_lean = Vector2(cos(az), sin(az)) / tan(deg_to_rad(50.0))
	var k: float = half_len() / L.TOWER_X[1]; _drop.scale = Vector3(k, 1, k)
	_abyss.set_shader_parameter("under_lane", Vector2(mid() + _lean.x * DROP, -_lean.y * DROP))
	for m in _airy + [_fall]: m.set_shader_parameter("half_wide", half_wide())

# ---------- the bridge ----------
func _need(p: PackedVector2Array) -> bool:      # must this slab be there: where units walk, the yards, the base, the camp
	for q in _must:
		for s in Geometry2D.intersect_polygons(p, q):
			if absf(_area(s)) > 0.05: return true
	return false
static func _area(p: PackedVector2Array) -> float:
	var s := 0.0
	for i in p.size(): var a := p[i]; var b := p[(i + 1) % p.size()]; s += a.x * b.y - b.x * a.y
	return s / 2.0
static func _mid(p: PackedVector2Array) -> Vector2:
	var s := Vector2.ZERO
	for q in p: s += q
	return s / p.size()
static func _ngon(c: Vector2, rad: float, m: int) -> PackedVector2Array:
	var o := PackedVector2Array()
	for i in m: o.append(c + Vector2.from_angle((i + 0.5) / m * TAU) * rad)
	return o
static func _rect(x0: float, z0: float, x1: float, z1: float) -> PackedVector2Array:
	return PackedVector2Array([Vector2(x0, z0), Vector2(x1, z0), Vector2(x1, z1), Vector2(x0, z1)])
static func _tidy(p: PackedVector2Array, least: float) -> PackedVector2Array:   # counterclockwise, no tiny sides
	var o := PackedVector2Array()
	for q in p: if o.is_empty() or o[-1].distance_to(q) > least: o.append(q)
	while o.size() > 3 and o[0].distance_to(o[-1]) <= least: o.remove_at(o.size() - 1)
	if _area(o) < 0: o.reverse()
	return o
static func _inset(p: PackedVector2Array, d: float) -> PackedVector2Array:
	var o := PackedVector2Array(); var m := p.size()
	for i in m:
		var a := (p[i] - p[(i + m - 1) % m]).normalized(); var b := (p[(i + 1) % m] - p[i]).normalized()
		var na := Vector2(-a.y, a.x); var nb := Vector2(-b.y, b.x)
		o.append(p[i] + (na + nb) / maxf(0.45, 1.0 + na.dot(nb)) * d)
	return o
static func v3(p: Vector2, y: float) -> Vector3: return Vector3(p.x, y, p.y)

const RING_OUT := 5.0
var _must: Array = []
static var _laid := {}          # the bridges laid last, by their size: it is the same one for every seed
func _deck() -> void:
	if not _dirty or road == null: return
	_dirty = false
	var hw := half_wide(); var hl := half_len()
	var key := "%.3f %.3f %s" % [hw, hl, base_box]
	if raw or not _laid.has(key):
		if _laid.size() > 3: _laid.clear()
		_laid[key] = _lay_deck(hw, hl)
	road.mesh = _laid[key][0]; road.material_override = _pave
	_deck_mi.mesh = _laid[key][1]; _outline = _laid[key][2]

func _lay_deck(hw: float, hl: float) -> Array:
	_must = [_rect(-hl - 1.5, -hw - 0.55, hl + 1.5, hw + 0.55), _ngon(Vector2(-hl, 0), RING_OUT + 0.8, 12), _ngon(Vector2(hl, 0), RING_OUT + 0.8, 12), _rect(hl, -8.2, hl + 13.5, 4.5)]
	if base_box.has_area(): _must.append(_rect(base_box.position.x - 2.2, base_box.position.y - 2.6, base_box.end.x + 2.0, base_box.end.y + 2.6))
	for s in [-1, 1]:
		for sz in [-1, 1]: _must.append(_rect(s * (hl - 2.6) - 0.9, sz * (hw + 1.6) - 0.9, s * (hl - 2.6) + 0.9, sz * (hw + 1.6) + 0.9))
	var r := Kit.rng(4177)
	# the joints: cells round jittered points, laid in staggered rows along the lane, longer than they are wide
	var sites := []
	var dx := 4.9; var dz := 3.3
	var x0 := minf(-hl - 8.0, base_box.position.x) - 8.0; var x1 := hl + 24.0; var zz := maxf(hw, 8.0) + 9.0
	var row := 0
	var z := -zz
	while z <= zz:
		var x := x0 + (dx / 2 if row % 2 else 0.0)
		while x <= x1:
			if r.call() > 0.2: sites.append(Vector2(x + (r.call() - 0.5) * dx * 0.95, z + (r.call() - 0.5) * dz * 0.95))
			x += dx
		z += dz; row += 1
	var cells := []
	var along: float = L.TOWER_X[1] / hl       # edge() knows solo's lane
	var yards := [Vector2(-hl, 0), Vector2(hl, 0)]
	for i in sites.size():
		var s: Vector2 = sites[i]
		var p := _rect(s.x - 10, s.y - 10, s.x + 10, s.y + 10)
		for q in sites:
			if q == s or absf(q.x - s.x) > 15 or absf(q.y - s.y) > 14: continue
			var m: Vector2 = (q + s) / 2; var d: Vector2 = (q - s).normalized(); var t := Vector2(-d.y, d.x)
			var cut := Geometry2D.intersect_polygons(p, PackedVector2Array([m + t * 40, m - t * 40, m - t * 40 - d * 60, m + t * 40 - d * 60]))
			if cut.is_empty(): p = PackedVector2Array(); break
			p = cut[0]
		if p.size() < 3: continue
		p = _tidy(p, 0.25)
		var c := _mid(p)
		var side := -1 if c.y < 0 else 1
		var extra: bool = absf(c.x) < hl + 3.0 and absf(c.y) < edge(c.x * along, side) - 0.3
		if not (extra or _need(p)): continue
		# leave room for the ring of stones round each tower
		var bits := [p]
		for y in yards:
			var nxt := []
			for b in bits: nxt.append_array(Geometry2D.clip_polygons(b, _ngon(y, RING_OUT, 24)))
			bits = nxt
		for b in bits:
			b = _tidy(b, 0.3)
			if b.size() >= 3 and absf(_area(b)) > 0.5: cells.append(b)
	# the bridge's outline is the slabs' own
	var list := []
	for p in cells + yards.map(func(y): return _ngon(y, RING_OUT + 0.05, 24)):
		var cur: PackedVector2Array = Geometry2D.offset_polygon(p, 0.06)[0]; var rest := []
		for q in list:
			var outer := Geometry2D.merge_polygons(cur, q).filter(func(k): return not Geometry2D.is_polygon_clockwise(k))
			if outer.size() == 1: cur = outer[0]
			else: rest.append(q)
		rest.append(cur); list = rest
	list.sort_custom(func(a, b): return absf(_area(a)) > absf(_area(b)))
	var outline := _tidy(list[0], 0.45)
	var F := Facets.new(r)
	for p in cells: _slab(F, p, SLATE, r)
	for i in 2: _yard_ring(F, yards[i], r)
	# the floor of the joints
	var tr := Geometry2D.triangulate_polygon(outline)
	for i in range(0, tr.size(), 3): F.tri(v3(outline[tr[i]], -0.5), v3(outline[tr[i + 1]], -0.5), v3(outline[tr[i + 2]], -0.5), Color("#585f60"), Vector3.UP, Vector3i.ZERO)
	# the rock it is cut from
	var B := Facets.new(r)
	_body(B, outline, -0.42, [[1.1, 0.35, 0.3], [2.6, 0.5, 0.7], [3.4, -1.9, 1.2], [4.2, -3.2, 1.6]], 2.2)
	return [F.mesh(), B.mesh(), outline]

func _slab(F: Facets, p: PackedVector2Array, col: Color, r: Callable, gap := 0.045, y := 0.0) -> void:
	var a := _inset(p, gap); var b := _inset(p, gap + 0.11)
	if _area(b) < 0.3: return
	var c2 := _mid(b); var m := b.size()
	var odd := Geometry2D.convex_hull(b).size() - 1 < m or m > 9
	var tone := 0.955 + 0.09 * float(r.call())
	var cc := F.shade(col, tone).lerp(Color("#646e5f") if r.call() < 0.5 else Color("#76715a"), 0.30)
	for i in m:
		var j := (i + 1) % m
		var o := Vector3(a[j].y - a[i].y, 0, a[i].x - a[j].x)
		F.quad(v3(a[i], y - 0.09), v3(a[j], y - 0.09), v3(b[j], y), v3(b[i], y), F.shade(cc, 1.05), o.normalized() + Vector3(0, 0.6, 0), Vector4i(0, 0, 0, 0))
		F.quad(v3(a[i], y - 0.55), v3(a[j], y - 0.55), v3(a[j], y - 0.09), v3(a[i], y - 0.09), F.shade(cc, 0.8), o, Vector4i(0, 0, 0, 0))
	if odd:       # a notched one: one plane
		for piece in Geometry2D.offset_polygon(p, -gap - 0.11, Geometry2D.JOIN_MITER):
			var tr := Geometry2D.triangulate_polygon(piece)
			for i in range(0, tr.size(), 3): F.tri(v3(piece[tr[i]], y), v3(piece[tr[i + 1]], y), v3(piece[tr[i + 2]], y), cc, Vector3.UP, Vector3i.ZERO)
		return
	# cut like a stone in a ring: a table in the middle and planes falling away round it. All of it is flat; only the light says otherwise
	var c := c2 + Vector2(r.call() - 0.5, r.call() - 0.5) * 0.9
	var k := 0.5 + 0.2 * float(r.call())
	var q := PackedVector2Array()
	for i in m: q.append(c + (b[i] - c) * (k + 0.12 * (r.call() - 0.5)))
	var tilt := Vector3((r.call() - 0.5) * 0.10, 1, (r.call() - 0.5) * 0.10)
	for i in m:
		var j := (i + 1) % m
		F.tri(v3(q[i], y), v3(q[j], y), v3(c, y), cc, Vector3.UP, Vector3i.ZERO, tilt)
		var o := ((b[i] + b[j]) / 2 - c).normalized() * (0.16 + 0.16 * float(r.call()))
		var n1 := Vector3(o.x, 1, o.y); var n2 := n1 + Vector3(r.call() - 0.5, 0, r.call() - 0.5) * 0.07
		F.tri(v3(b[i], y), v3(b[j], y), v3(q[j], y), cc, Vector3.UP, Vector3i(1, 0, 0), n1)
		F.tri(v3(b[i], y), v3(q[j], y), v3(q[i], y), cc, Vector3.UP, Vector3i.ZERO, n2)

# two rings of fitted stones round a tower, with light in the joint between them
func _yard_ring(F: Facets, at: Vector2, r: Callable) -> void:
	for l in [[0.0, 2.7, 7], [2.7, 3.64, 12], [3.80, RING_OUT, 12]]:
		var turn: float = r.call()
		for i in l[2]:
			var a0: float = (i + turn) / l[2] * TAU; var a1: float = (i + 1 + turn) / l[2] * TAU; var am := (a0 + a1) / 2
			var p := PackedVector2Array([at + Vector2.from_angle(a0) * l[0], at + Vector2.from_angle(a0) * l[1], at + Vector2.from_angle(am) * l[1] * (1.0 / cos((a1 - a0) / 4) if l[1] < 4 else 1.0), at + Vector2.from_angle(a1) * l[1]])
			if l[0] > 0: p.append(at + Vector2.from_angle(a1) * l[0]); p.append(at + Vector2.from_angle(am) * l[0])
			_slab(F, _tidy(p, 0.1), F.shade(SLATE, 0.93 if l[1] < 4 else 1.02), r, 0.05)
	# the bright joint
	F.flag = 8
	for i in 48:
		if i % 12 == 0: continue
		var a := Vector2.from_angle(i / 48.0 * TAU); var b := Vector2.from_angle((i + 1) / 48.0 * TAU)
		F.quad(v3(at + a * 3.64, -0.13), v3(at + b * 3.64, -0.13), v3(at + b * 3.80, -0.13), v3(at + a * 3.80, -0.13), Color("#4a5058"), Vector3.UP, Vector4i.ZERO)
	F.flag = 0

# rock hanging under an outline: rings going down, each with half the corners of the one above, so the cuts grow as they
# fall away. drops: [how far down, how far out (minus: in), how uneven]
func _body(F: Facets, outline: PackedVector2Array, y0: float, drops: Array, coarse: float, glow := 0.05, cols := [BODY, BODY, DEEP]) -> void:
	var up := PackedVector2Array(); var ys := []
	up = _tidy(outline, coarse * 0.45)
	for q in up: ys.append(y0)
	var k := 0
	var y := y0
	for d in drops:
		y -= d[0]
		var half: bool = k > 0 and up.size() > 9
		var lo := PackedVector2Array(); var ly := []; var map := []
		var ins := _inset(up, -d[1])
		if half:
			for i in up.size():
				if i % 2 == 0: lo.append(ins[i] + Vector2(F.rr(-1, 1), F.rr(-1, 1)) * d[2] * 0.6); ly.append(y + F.rr(-1, 1) * d[2])
				map.append(lo.size() - 1)
		else:
			for i in up.size(): lo.append(ins[i] + Vector2(F.rr(-1, 1), F.rr(-1, 1)) * d[2] * 0.6); ly.append(y + F.rr(-1, 1) * d[2]); map.append(i)
		var m := up.size(); var lm := lo.size()
		var col: Color = cols[mini(k, cols.size() - 1)]; var cl: Color = cols[mini(k + 1, cols.size() - 1)]
		for i in m:
			var j := (i + 1) % m
			var a := v3(up[i], ys[i]); var b := v3(up[j], ys[j]); var e := v3(lo[map[i]], ly[map[i]]); var f := v3(lo[map[j]], ly[map[j]])
			var dir := up[j] - up[i]; var hint := Vector3(dir.y, -0.25, -dir.x)
			var s1 := F.rr(0.84, 1.16); var s2 := F.rr(0.84, 1.16)
			var g := 2 if k > 0 and F.r.call() < glow * 3 else 1
			F.tri(a, b, e, [F.shade(col, s1), F.shade(col, s1), F.shade(cl, s1)], hint, Vector3i(1, g, 1))
			if map[i] != map[j]: F.tri(b, f, e, [F.shade(col, s2), F.shade(cl, s2), F.shade(cl, s2)], hint, Vector3i(1, 1, g))
		up = lo; ys = ly; k += 1
	# the keel
	var c := Vector2.ZERO
	for q in up: c += q
	c /= up.size()
	var tr := Geometry2D.triangulate_polygon(up)
	for i in range(0, tr.size(), 3): F.tri(v3(up[tr[i]], ys[tr[i]]), v3(up[tr[i + 1]], ys[tr[i + 1]]), v3(up[tr[i + 2]], ys[tr[i + 2]]), DEEP, Vector3.DOWN, Vector3i(0, 0, 0))

# ---------- things in the abyss ----------
# an island: cut stone in steps (a wide shelf, then smaller tables toward its back), a chipped bright rim on every step, and under
# it a thick gem that tapers in planes, its points lit from below. o: tiers, tilt (radians), depth, tip (the colour of the light).
# Returns the spots where something can stand: the top, the middle steps, then the shelf from back to front
func _island(F: Facets, at: Vector3, rad: float, sq := 0.75, o := {}) -> Array:
	var tiers: int = o.get("tiers", 2); var tip: Color = o.get("tip", MOON); var depth: float = o.get("depth", 1.0)
	var stone := RUIN.lerp(BODY, 0.45); var turf := F.shade(TURF, o.get("lit", 1.0))
	var was := F.x; var here_x := was * Transform3D(Basis.from_euler(o.get("tilt", Vector3(F.rr(-0.05, 0.05), 0, F.rr(-0.06, 0.06)))), at)
	F.x = here_x
	var shelf := _blob(F, clampi(roundi(rad * 0.9) + 7, 9, 14), rad, sq)
	_gem_under(F, shelf, rad, depth, tip)
	var step := 0.35 + rad * 0.055
	_mesa(F, shelf, -0.02, step, stone, turf, tip)
	var outs := [shelf]; var tops := [step]; var mids := [Vector2.ZERO]
	var c := Vector2.ZERO; var size := rad; var y := step; var lean := Vector2(o.get("back", F.rr(-0.8, 0.8)), -1.0).normalized()
	for t in tiers - 1:
		var next := size * (0.60 if t == 0 else 0.56)
		c += lean * Vector2(1.0, sq) * (size - next) * 0.66
		var q := PackedVector2Array()
		for v in _blob(F, 8 if t == 0 else 7, next, sq * 1.06): q.append(v + c)
		var up := step * F.rr(1.7, 2.3)
		_mesa(F, q, y - 0.15, y + up, stone, turf.lerp(RUIN, 0.18 * (t + 1)), tip)
		y += up; size = next; outs.append(q); tops.append(y); mids.append(c)
	F.x = was
	var spots := [here_x * v3(mids[-1], tops[-1])]
	for t in range(outs.size() - 2, -1, -1):
		var ring := []; var n := 10 if t == 0 else 6
		for i in n:
			var a := i / float(n) * TAU + 0.2
			var v: Vector2 = mids[t] + Vector2(cos(a), sin(a) * sq) * rad * pow(0.6, t) * F.rr(0.66, 0.76)
			if not Geometry2D.is_point_in_polygon(v, outs[t + 1]) and Geometry2D.is_point_in_polygon(v, outs[t]): ring.append(v)
		ring.sort_custom(func(g, k): return g.y < k.y)
		for v in ring: spots.append(here_x * v3(v, tops[t]))
	if tiers == 1:
		for i in 9:
			var a := i / 9.0 * TAU + 0.2; spots.append(here_x * v3(Vector2(cos(a), sin(a) * sq) * rad * 0.7, tops[0]))
	return spots

static func _blob(F: Facets, m: int, rad: float, sq: float) -> PackedVector2Array:
	var o := PackedVector2Array(); var turn: float = F.r.call()
	for i in m:
		var a := (i + turn + F.rr(-0.32, 0.32)) / m * TAU
		o.append(Vector2(cos(a), sin(a) * sq) * rad * F.rr(0.86, 1.10))
	return o

# one step: a cut wall in two courses, a bright chamfer, and a top of a few broad planes
func _mesa(F: Facets, o: PackedVector2Array, y0: float, y1: float, stone: Color, turf: Color, tip: Color) -> void:
	var m := o.size(); var c := _mid(o); var h := y1 - y0; var size := sqrt(absf(_area(o)) / PI)
	var ch := minf(0.10 + size * 0.022, h * 0.4)
	var lo := []; var md := []; var hi := []; var rim := []
	for i in m:
		var d := (o[i] - c).normalized()
		lo.append(v3(o[i] + d * h * 0.10, y0)); md.append(v3(o[i] + d * h * F.rr(-0.04, 0.12), y0 + h * F.rr(0.35, 0.6)))
		var u := y1 + F.rr(-0.035, 0.03) * size
		hi.append(v3(o[i] - d * h * 0.05, u - ch * F.rr(0.8, 1.2))); rim.append(v3(o[i] - d * ch * F.rr(1.1, 2.3), u))
	var light := F.shade(stone, 1.28).lerp(tip, 0.10)
	for i in m:
		var j := (i + 1) % m; var out := v3((o[i] + o[j]) / 2 - c, 0.0)
		F.quad(lo[i], lo[j], md[j], md[i], F.shade(stone, F.rr(0.62, 0.86)), out, Vector4i(0, 1, 0, 1), 1 if F.r.call() < 0.4 else 0)
		F.quad(md[i], md[j], hi[j], hi[i], F.shade(stone, F.rr(0.80, 1.06)), out, Vector4i(0, 1, 1, 1), 1 if F.r.call() < 0.4 else 0)
		F.quad(hi[i], hi[j], rim[j], rim[i], F.shade(light, F.rr(0.9, 1.1)), out.normalized() + Vector3.UP, Vector4i(1, 1, 1, 1), 0)
	var inner := []
	for i in range(0, m, 2): inner.append(rim[i].lerp(v3(c, y1), F.rr(0.42, 0.6)) + Vector3(0, F.rr(0.01, 0.10) * size, 0))
	var peak := v3(c, y1 + 0.075 * size); var k := inner.size()
	for i in m:
		var j := (i + 1) % m; var a: Vector3 = inner[i / 2]; var b: Vector3 = inner[(i / 2 + (1 if i % 2 else 0)) % k]
		F.tri(rim[i], rim[j], a, F.shade(turf, F.rr(0.74, 1.16)), Vector3.UP, Vector3i(0, 0, 0))
		if i == m - 1: b = inner[0]
		if a != b: F.tri(rim[j], b, a, F.shade(turf, F.rr(0.74, 1.16)), Vector3.UP, Vector3i(0, 0, 0))
	for i in k: F.tri(inner[i], inner[(i + 1) % k], peak, F.shade(turf, F.rr(0.94, 1.2)), Vector3.UP, Vector3i(0, 0, 0))

# the underside: an overhanging lip, then planes that halve in number as they fall to a point, and gems hanging beside it
func _gem_under(F: Facets, o: PackedVector2Array, rad: float, depth: float, tip: Color) -> void:
	var c := _mid(o); var lean := Vector2(F.rr(-0.12, 0.12), F.rr(0.0, 0.1)) * rad
	var glow := BODY.lerp(tip, 0.42)
	var up := []
	for q in o: up.append(v3(q, 0.0))
	var k := 0
	for l in [[1.03, -0.15, 0.03], [0.84, -0.50 * depth, 0.10], [0.50, -1.00 * depth, 0.14]]:
		var lo := []; var map := []; var m := up.size()
		for i in m:
			if k < 2 or i % 2 == 0 or m < 8:
				var q: Vector2 = c + (o[i] - c) * l[0] * F.rr(0.94, 1.06) + lean * absf(l[1])
				lo.append(v3(q, (l[1] + F.rr(-1, 1) * l[2]) * rad))
			map.append(lo.size() - 1)
		var c0: Color = [BODY, F.shade(BODY, 0.92), BODY.lerp(glow, 0.45)][k]; var c1: Color = [F.shade(BODY, 0.92), BODY.lerp(glow, 0.45), glow][k]
		for i in m:
			var j := (i + 1) % m; var hint: Vector3 = (up[i] + up[j]) / 2 - v3(c, 0); hint.y = -0.2 * rad
			var s1 := F.rr(0.80, 1.18); var s2 := F.rr(0.80, 1.18)
			F.tri(up[i], up[j], lo[map[i]], [F.shade(c0, s1), F.shade(c0, s1), F.shade(c1, s1)], hint)
			if map[i] != map[j]: F.tri(up[j], lo[map[j]], lo[map[i]], [F.shade(c0, s2), F.shade(c1, s2), F.shade(c1, s2)], hint)
		up = lo
		k += 1
	var foot := v3(c + lean * 1.5, -1.62 * depth * rad)
	for i in up.size():
		var s1 := F.rr(0.85, 1.15); var j := (i + 1) % up.size()
		F.tri(up[i], up[j], foot, [F.shade(glow, s1), F.shade(glow, s1), F.shade(BODY.lerp(tip, 0.75), s1)], (up[i] + up[j]) / 2 - v3(c, -1.2 * depth * rad), Vector3i(1, 2 if F.r.call() < 0.25 else 1, 1))
	for i in 5:
		var a := lerpf(0.05, 0.95, (i + F.rr(0.1, 0.9)) / 5.0) * PI       # round the front, where they are seen
		var q := c + (Vector2(cos(a), sin(a) * 0.72) * rad * F.rr(0.62, 0.80)); var w := rad * F.rr(0.09, 0.16); var ln := rad * F.rr(0.6, 1.05) * depth
		var top := v3(q, -0.30 * rad); var out := Vector3(cos(a), 0, sin(a)) * ln * F.rr(0.0, 0.14)
		var r0 := F.ring(6, w * 0.9, 0, 0.08, top); var r1 := F.ring(6, w, -ln * 0.36, 0.10, top + out * 0.4); var pt := top + out - Vector3(0, ln, 0)
		F.loft([r1, r0], [BODY.lerp(glow, 0.7), F.shade(BODY, 0.8)], false)
		for j in 6: F.tri(r1[j], r1[(j + 1) % 6], pt, [glow, glow, BODY.lerp(tip, 0.85)], (r1[j] + r1[(j + 1) % 6]) / 2 - top - Vector3(0, -ln * 0.5, 0), Vector3i(1, 1, 1))

# a flight of broken steps from a to b (feet of the lowest and the highest), wide across
func _stair(F: Facets, a: Vector3, b: Vector3, wide: float, n: int) -> void:
	var was := F.x; var d := Vector3(b.x - a.x, 0, b.z - a.z); var yaw := atan2(d.x, d.z)
	for i in n:
		var t := (i + 0.5) / n; var rise := (b.y - a.y) * (i + 1.0) / n
		var w := wide * (1.0 - (0.28 if i == 0 or i == n - 2 else 0.0) * F.rr(0.5, 1.0))
		F.x = was * Transform3D(Basis(Vector3.UP, yaw + F.rr(-0.04, 0.04)), Vector3(a.x, a.y - 0.1, a.z) + d * t + Basis(Vector3.UP, yaw) * Vector3((w - wide) * 0.5, 0, 0))
		F.block(w, rise + 0.1, d.length() / n * 1.25, F.shade(RUIN, F.rr(0.92, 1.10)), 0.07, 0.03)
	F.x = was

# what is left of an arch: two piers of cut blocks, the span broken off past its crown, its last stones still hanging in the air
func _arch(F: Facets, at: Vector3, yaw: float, half: float, tall: float, thick: float) -> void:
	var was := F.x; var base := was * Transform3D(Basis(Vector3.UP, yaw), at)
	for sd in [-1, 1]:
		var y := -0.3; var stop: float = tall if sd < 0 else tall * 0.55
		F.x = base * Transform3D(Basis(), Vector3(sd * half, y, 0)); F.block(thick * 1.5, 0.75, thick * 1.5, F.shade(RUIN, 0.82), 0.10)
		y += 0.7
		while y < stop:
			var h := minf(F.rr(0.8, 1.15), maxf(0.45, stop - y))
			F.x = base * Transform3D(Basis(Vector3.UP, F.rr(-0.08, 0.08)), Vector3(sd * half, y, 0)); F.block(thick, h, thick, F.shade(RUIN, F.rr(0.88, 1.10)), 0.07)
			y += h
		if sd < 0: tall = y
	var n := 9; var big := half + thick / 2; var small := half - thick / 2
	for i in n:
		if i == 5 or i == 8: continue
		var a := PI - (i + 0.5) / n * PI; var off := 0.0; var tw := 0.0
		if i > 5: off = F.rr(0.25, 0.7); tw = F.rr(-0.4, 0.4)
		F.x = base * Transform3D(Basis(Vector3.BACK, a), Vector3(0, tall, 0)) * Transform3D(Basis.from_euler(Vector3(tw, tw * 0.6, tw * 0.5)), Vector3(off, 0, 0))
		var g := 0.95 / n * PI / 2; var d := thick * 0.5; var col := F.shade(RUIN, F.rr(0.90, 1.12))
		var q := func(x: float, z: float) -> Array: return [Vector3(x, -x * g, -z), Vector3(x, x * g, -z), Vector3(x, x * g, z), Vector3(x, -x * g, z)]
		F.loft([q.call(small, d * 0.8), q.call(small + 0.1, d), q.call(big - 0.1, d), q.call(big + (0.25 if i == 4 else 0.0), d * 0.8)], [col, col, col, F.shade(col, 1.15)], true, true)
		var x0 := small + thick * 0.42; var x1 := small + thick * 0.58      # the line of light that joined them
		F.quad(Vector3(x0, -x0 * g * 0.8, d + 0.02), Vector3(x0, x0 * g * 0.8, d + 0.02), Vector3(x1, x1 * g * 0.8, d + 0.02), Vector3(x1, -x1 * g * 0.8, d + 0.02), RUIN, Vector3.BACK, Vector4i(2, 0, 2, 0))
	F.x = was

# slabs of the bridge that broke away and hang like stepping stones from its edge down to b, with crumbs about them
func _trail(F: Facets, a: Vector3, b: Vector3, n: int, big: float, bow: float, phase: Callable) -> void:
	for i in n:
		var t := (i + 0.5) / n; var p := a.lerp(b, t) + Vector3(sin(t * PI) * bow, 0, 0)
		var s := big * lerpf(1.05, 0.72, t) * F.rr(0.9, 1.1)
		F.ph = phase.call()
		F.x = Transform3D(Basis.from_euler(Vector3(F.rr(-0.16, 0.2), 0, F.rr(-0.2, 0.2))), p)
		var o := _blob(F, 6, s, 0.72)
		_mesa(F, o, -s * 0.28, 0.0, RUIN.lerp(BODY, 0.4), RUIN.lerp(SLATE, 0.45), MOON)
		var up := []; var pt := v3(_mid(o), -s * F.rr(0.8, 1.2))
		for q in o: up.append(v3(q, -s * 0.28))
		for j in o.size(): F.tri(up[j], up[(j + 1) % o.size()], pt, F.shade(BODY, F.rr(0.8, 1.2)), (up[j] + up[(j + 1) % o.size()]) / 2 - Vector3(0, -s * 0.1, 0), Vector3i(2 if F.r.call() < 0.4 else 1, 1, 1))
		F.x = Transform3D.IDENTITY
		for k in 2:
			var u := s * F.rr(0.12, 0.24)
			F.rock(p + Vector3(F.rr(-1, 1) * s * 1.7, F.rr(-0.8, 0.2) * s, F.rr(0.2, 1.0) * s), Vector3(u * 1.3, u * 0.8, u), F.shade(BODY, 0.95), 0.24, 0.0, RUIN)

# a clump of crystals leaning out from one root
func _crystals(G: Facets, at: Vector3, s: float, col: Color, count := 6) -> void:
	for i in count:
		var a: float = G.r.call() * TAU; var out: float = 0.0 if i == 0 else G.rr(0.25, 0.75)
		var h := s * (1.0 if i == 0 else G.rr(0.35, 0.75)); var w := h * G.rr(0.13, 0.19)
		var lean := Vector3(cos(a), 0, sin(a)) * out
		var up := (Vector3.UP + lean * 0.75).normalized()
		var b := Basis(Quaternion(Vector3.UP, up)).rotated(up, G.rr(0, 1))
		var was := G.x; G.x = was * Transform3D(b, at + lean * s * 0.32 - up * 0.15 * h)
		var k := G.rr(0.85, 1.1)
		var m := 6 if i == 0 else 5
		var rb := G.ring(m, w * 0.82, 0, 0.05); var rt := G.ring(m, w, h * 0.72, 0.09); var tip := Vector3(G.rr(-0.4, 0.4) * w, h, G.rr(-0.4, 0.4) * w)
		G.loft([rb, rt], [G.shade(col, 0.30 * k), G.shade(col, 0.72 * k)], false)
		for j in m: G.tri(rt[j], rt[(j + 1) % m], tip, [G.shade(col, 0.72 * k), G.shade(col, 0.72 * k), G.shade(col, 1.0 * k)], (rt[j] + rt[(j + 1) % m]) / 2 - Vector3(0, h * 0.6, 0))
		G.x = was

# a tree of the broken world: a bent stone trunk, and leaves that are slabs hanging about its branches
func _tree(F: Facets, at: Vector3, s: float, leaf: Color) -> void:
	var was := F.x; F.x = was * Transform3D(Basis(Vector3.UP, F.rr(0, TAU)).scaled(Vector3.ONE * s), at - Vector3(0, 0.2, 0))
	var bark := Color("#4d4a55")
	var bend := F.rr(0.3, 0.9)
	var path := [Vector3.ZERO, Vector3(bend * 0.5, 1.4, 0.1), Vector3(bend * 0.3, 2.9, -0.2), Vector3(bend * 1.0, 4.2, 0.0)]
	var wd := [0.34, 0.22, 0.17, 0.09]
	var rings := []
	for i in 4: rings.append(F.ring(5, wd[i], 0, 0.12, path[i], i * 0.3))
	F.loft(rings, [bark, bark, bark, F.shade(bark, 1.2)], true)
	var tips := [path[3] + Vector3(0, 0.3, 0)]
	for i in 3:
		var a := i * TAU / 3 + F.rr(-0.4, 0.4); var from: Vector3 = path[1].lerp(path[2], 0.35 + 0.3 * i)
		var to := from + Vector3(cos(a) * F.rr(1.1, 1.6), F.rr(0.5, 1.0), sin(a) * F.rr(1.1, 1.6))
		F.loft([F.ring(4, 0.12, 0, 0.1, from), F.ring(4, 0.05, 0, 0.1, to)], [bark, bark], true)
		tips.append(to + Vector3(0, 0.2, 0))
	for i in tips.size():
		var big := F.rr(1.0, 1.2) if i == 0 else F.rr(0.62, 0.85)
		var tn := leaf.lerp(Color("#97a19d"), 0.16 * float(F.r.call()))
		F.rock(tips[i], Vector3(big * 1.35, big * 0.34, big * 1.15), F.shade(tn, 0.72), 0.16, 0.0, F.shade(tn, 1.12), false)
		F.rock(tips[i] + Vector3(F.rr(-0.4, 0.4), 0.42 * big, F.rr(-0.4, 0.4)), Vector3(big * 0.95, big * 0.28, big * 0.85), F.shade(tn, 0.88), 0.16, 0.0, F.shade(tn, 1.36), false)
		if i % 2 == 0: F.rock(tips[i] + Vector3(F.rr(-0.3, 0.3), 0.78 * big, F.rr(-0.3, 0.3)), Vector3(big * 0.55, big * 0.22, big * 0.5), tn, 0.16, 0.0, F.shade(tn, 1.52), false)
	F.x = was

func _obelisk(F: Facets, at: Vector3, h: float, w: float, lean := 0.0, col := RUIN, glow := true) -> void:
	var was := F.x; F.x = was * Transform3D(Basis.from_euler(Vector3(F.rr(-lean, lean), F.rr(0, TAU), F.rr(-lean, lean))), at - Vector3(0, 0.3, 0))
	var a := F.ring(5, w, 0, 0.1, Vector3.ZERO, 0.0, 0.7); var b := F.ring(5, w * 0.86, h * 0.45, 0.06, Vector3.ZERO, 0.0, 0.7); var c := F.ring(5, w * 0.62, h * 0.86, 0.05, Vector3.ZERO, 0.0, 0.7)
	F.loft([a, b, c], [F.shade(col, 0.72), F.shade(col, 0.95), col], false)
	var tip := Vector3(w * 0.3, h, 0)
	for i in 5: F.tri(c[i], c[(i + 1) % 5], tip, F.shade(col, F.rr(0.95, 1.2)), (c[i] + c[(i + 1) % 5]) / 2 - Vector3(0, h * 0.8, 0))
	if glow:      # one inlaid line of light down its face
		var k := 0
		for i in 5: if (F.x.basis * ((a[i] + a[(i + 1) % 5]) / 2)).dot(Vector3(-0.5, 0, 1)) > (F.x.basis * ((a[k] + a[(k + 1) % 5]) / 2)).dot(Vector3(-0.5, 0, 1)): k = i
		var l := (k + 1) % 5
		var p0: Vector3 = (a[k] + a[l]) / 2; var p1: Vector3 = (b[k] + b[l]) / 2; var p2: Vector3 = (c[k] + c[l]) / 2
		var o := Vector3(p0.x, 0, p0.z).normalized() * 0.02; var t: Vector3 = (a[l] - a[k]).normalized() * w * 0.07
		var q0 := p0.lerp(p1, 0.5) + o; var q1 := p1 + o; var q2 := p1.lerp(p2, 0.75) + o
		F.quad(q0 - t, q0 + t, q1 + t, q1 - t, RUIN, o, Vector4i(0, 2, 0, 2)); F.quad(q1 - t, q1 + t, q2 + t, q2 - t, RUIN, o, Vector4i(0, 2, 0, 2))
	F.x = was

# a colossal broken ring of stone, standing: its blocks hang apart, the light on its inner edge still joins them
func _gate(F: Facets, at: Vector3, rad: float, yaw: float, gap0: float, gap1: float) -> void:
	var was := F.x; var base := was * Transform3D(Basis(Vector3.UP, yaw), at + Vector3(0, rad * 0.86, 0))
	var m := 17; var w := rad * 0.24
	for i in m:
		var a := (i + 0.5) / m * TAU
		var u01 := fposmod(a - PI / 2, TAU) / TAU        # 0 at the top
		var off := 0.0; var tw := 0.0
		if u01 > gap0 and u01 < gap1:
			if F.r.call() < 0.5: continue
			off = F.rr(0.10, 0.34) * rad; tw = F.rr(-0.5, 0.5)
		F.x = base * Transform3D(Basis(Vector3.BACK, a), Vector3.ZERO) * Transform3D(Basis.from_euler(Vector3(tw * 0.5, tw, tw * 0.3)), Vector3(rad + off, 0, 0))
		var l0 := TAU * (rad - w) / m * 0.47; var l1 := TAU * (rad + w) / m * 0.47; var d := w * F.rr(0.62, 0.76); var o := w * F.rr(0.8, 1.05)
		var q := func(xx, ll, dd): return [Vector3(xx, -ll, -dd), Vector3(xx, ll, -dd), Vector3(xx, ll, dd), Vector3(xx, -ll, dd)]
		var col := F.shade(RUIN, F.rr(0.82, 1.08))
		var rg := [q.call(-w, l0 * 0.9, d * 0.7), q.call(-w * 0.72, l0, d), q.call(o * 0.7, l1, d), q.call(o, l1 * 0.86, d * 0.72)]
		F.loft(rg, [col, col, col, F.shade(col, 1.08)], true, true)
		# the inner edge's light
		var g := [Vector3(-w - 0.03, -l0 * 0.8, -d * 0.12), Vector3(-w - 0.03, l0 * 0.8, -d * 0.12), Vector3(-w - 0.03, l0 * 0.8, d * 0.12), Vector3(-w - 0.03, -l0 * 0.8, d * 0.12)]
		F.quad(g[0], g[1], g[2], g[3], RUIN, Vector3.LEFT, Vector4i(2, 0, 2, 0))
		F.quad(Vector3(-w * 0.5, -l0 * 0.7, d + 0.02), Vector3(-w * 0.5, l0 * 0.7, d + 0.02), Vector3(-w * 0.34, l0 * 0.7, d + 0.02), Vector3(-w * 0.34, -l0 * 0.7, d + 0.02), RUIN, Vector3.BACK, Vector4i(2, 0, 2, 0))
	F.x = was

# a chain of great links from a, which stands still, to b, which bobs with its island (F.ph): each link moves as much as it is near it
func _chain(F: Facets, a: Vector3, b: Vector3, sag: float, s: float, bulge := 0.0) -> void:
	var at := func(t: float) -> Vector3: return _sag(a, b, sag, bulge, t)
	# places a link's length apart along the curve
	var pts0 := [a]; var run := [0.0]
	for i in 40: pts0.append(at.call((i + 1) / 40.0)); run.append(run[-1] + pts0[-1].distance_to(pts0[-2]))
	var m := maxi(3, roundi(run[-1] / (s * 1.55)))
	var along := func(t: float) -> Vector3:
		var want: float = t * run[-1]; var i := 1
		while i < 40 and run[i] < want: i += 1
		return pts0[i - 1].lerp(pts0[i], (want - run[i - 1]) / maxf(1e-4, run[i] - run[i - 1]))
	var was := F.x
	for i in m:
		var p: Vector3 = along.call((i + 0.5) / m); var d: Vector3 = (along.call((i + 1.0) / m) - along.call(float(i) / m)).normalized()
		var sd := d.cross(Vector3.UP).normalized(); var up := sd.cross(d)
		var bs := Basis(d, up, sd).rotated(d, PI / 4 if i % 2 else -PI / 4)
		F.x = was * Transform3D(bs, p); F.flag = 16 * roundi((1.0 - (i + 0.5) / m) * 15.0)
		var pts := []; var n8 := 8
		for k in n8: var t := (k + 0.5) / n8 * TAU; pts.append(Vector3(cos(t) * s * 1.05, sin(t) * s * 0.62, 0))
		var w := s * 0.17; var col := F.shade(METAL, F.rr(0.85, 1.15))
		for k in n8:
			var q0: Vector3 = pts[k]; var q1: Vector3 = pts[(k + 1) % n8]
			var o0 := q0.normalized() * w; var o1 := q1.normalized() * w; var zc := Vector3(0, 0, w)
			for f in [[o0 + zc, o1 + zc, o1 - zc, o0 - zc, q0 + q1], [-o0 + zc, -o1 + zc, -o1 - zc, -o0 - zc, -q0 - q1], [o0 + zc, o1 + zc, -o1 + zc, -o0 + zc, zc], [o0 - zc, o1 - zc, -o1 - zc, -o0 - zc, -zc]]:
				F.quad(q0 + f[0], q1 + f[1], q1 + f[2], q0 + f[3], col, f[4], Vector4i(1, 0, 1, 0))
	F.x = was; F.flag = 0

# light spilling off a lip, d: which way it leaves
func _spill(W: Facets, at: Vector3, d: Vector3, wide: float, down: float, col: Color) -> void:
	var sd := d.cross(Vector3.UP).normalized() * wide / 2; var prev := []
	for i in 9:
		var t := i / 8.0; var p := at + d * (0.2 + 1.4 * sqrt(t)) * wide * 0.4 - Vector3(0, down * t * t * 0.4 + down * t * 0.6, 0)
		var w := 1.0 + t * 0.5
		var now := [p - sd * w, p + sd * w, t]
		if i:
			for tr in [[prev[0], prev[1], now[1], Vector2(0, prev[2]), Vector2(1, prev[2]), Vector2(1, t)], [prev[0], now[1], now[0], Vector2(0, prev[2]), Vector2(1, t), Vector2(0, t)]]:
				for k in 3: W.v.append(W.x * tr[k]); W.n.append(Vector3.UP); W.c.append(Color(col.r, col.g, col.b, W.ph)); W.u.append(tr[k + 3]); W.u2.append(Vector2.ZERO)
		prev = now

# a banner: a leaning shard of stone with an arm of metal, and cloth in the side's colour
func _banner(F: Facets, C: Facets, at: Vector3, team: int, flip: float) -> void:
	F.x = Transform3D(Basis(), at); F.ph = 0.0
	F.loft([F.ring(5, 0.62, 0, 0.1), F.ring(5, 0.46, 0.4, 0.1), F.ring(5, 0.30, 0.5, 0.05)], [BODY, RUIN, RUIN])
	F.loft([F.ring(5, 0.17, 0.4, 0.05), F.ring(5, 0.12, 2.6, 0.05), F.ring(5, 0.03, 3.7, 0.0, Vector3(0.05 * flip, 0, 0))], [BODY, RUIN, F.shade(RUIN, 1.15)])
	F.x = Transform3D(Basis(), at + Vector3(0.42 * flip, 2.98, 0)); F.block(1.15, 0.1, 0.1, METAL, 0.02, 0.0)
	F.x = Transform3D.IDENTITY
	_cloth_sheet(C, at + Vector3(0.06 * flip, 2.98, 0.0), Vector3(0.82 * flip, 0, 0), Vector3(0, -1.75, 0), team, 0.35)

# a hanging sheet with a pointed foot and a pale border line, waved by its shader
func _cloth_sheet(C: Facets, o: Vector3, a: Vector3, b: Vector3, team: int, point := 0.0) -> void:
	var nx := 6; var ny := 8; var nn := a.cross(b).normalized()
	if nn.z < 0: nn = -nn
	var at := func(i: int, j: int) -> Vector3:
		var u := float(i) / nx; var t := float(j) / ny
		return o + a * u + b * t * (1.0 + point * (0.5 - absf(u - 0.5)) - point * 0.25)
	for j in ny:
		for i in nx:
			for tr in [[[i, j], [i + 1, j], [i + 1, j + 1]], [[i, j], [i + 1, j + 1], [i, j + 1]]]:
				for p in tr:
					C.v.append(at.call(p[0], p[1])); C.n.append(nn)
					var border: bool = j == ny - 1 and point > 0.0
					C.c.append(Color(team, 1.0 if border else 0.0, 1.0)); C.u.append(Vector2(float(p[0]) / nx, float(p[1]) / ny)); C.u2.append(Vector2.ZERO)

# ---------- laying it out for a battle ----------
var _set: Node3D
func build_scenery(seed_value: int) -> void:
	_deck()
	if seed_value == _seed: return
	_seed = seed_value
	_look()
	if _set: _set.queue_free()
	flames.clear(); smokers.clear()
	_set = Node3D.new(); _set.name = "Scenery"; add_child(_set)
	var r := Kit.rng((seed_value * 2654435761) & 0xFFFFFFFF if seed_value else 7)
	var F := Facets.new(r); var G := Facets.new(r); var C := Facets.new(r); var W := Facets.new(r)
	var hw := half_wide(); var hl := half_len()
	var k: float = hl / L.TOWER_X[1]       # how much longer than solo's this lane is
	var far := -hw - 3.6; var near := hw + 3.6
	var tone := func(x: float) -> Color: return MOON.lerp(ROSE, clampf(smoothstep(-18.0, 18.0, x + F.rr(-9, 9)), 0, 1))
	var phase := func() -> float: return 0.05 + 0.9 * float(r.call())
	# places are given as the player sees them: x along the lane, y how deep, g how far beyond the lane's edge it appears
	var at_far := func(x: float, y: float, g: float) -> Vector3: return Vector3(x - y * _lean.x, y, far - g + y * _lean.y)
	var at_near := func(x: float, y: float, g: float) -> Vector3: return Vector3(x - y * _lean.x, y, maxf(near, _rim(x, 1) - 0.5) + g + y * _lean.y)
	# ----- the far side: one great broken ring on its own land, off to the left of the fight
	F.ph = phase.call(); G.ph = F.ph; W.ph = F.ph
	var home: Vector3 = at_far.call(F.rr(-19, -15) * k, -4.0, 5.6)
	var s := _island(F, home, 7.0, 0.62, {"tiers": 1, "tilt": Vector3.ZERO, "lit": 1.18})
	_gate(F, home + Vector3(0.6, 0.4, -0.6), 4.3, F.rr(-0.5, -0.2), F.rr(0.03, 0.1), F.rr(0.24, 0.32))
	for i in range(1, s.size(), 2):
		if absf(s[i].x - home.x) > 4.4: _tree(F, s[i], F.rr(1.0, 1.35), LEAF[0][int(r.call() * 3)])
	_crystals(G, home + Vector3(3.6, 0.3, 2.6), 3.0, MOON, 7); _crystals(G, home + Vector3(-3.9, 0.3, 2.8), 1.9, MOON, 5)
	_spill(W, home + Vector3(0.6, 0.1, 4.4), Vector3(-0.1, 0, 1), 2.2, 15, MOON)
	_glow(home + Vector3(3.4, 2.2, 3.4), MOON, 7.0)
	var ties := [[home.x - 6.0, -1, home + Vector3(-5.4, 0.2, 1.5), F.ph]]      # the chains: from where on the lane, which side, to where, that island's bob
	# ----- the rest of the far side: islands stepping back and down, with the abyss between them. [x, y, g, size, what is on it]
	var fars := [[-34, -2.5, 4.5, 4.6, 0], [-27, -16, 11, 6.0, -1], [-4.5, -10, 4.6, 3.6, 2], [7.5, -4.5, 4.6, 4.8, 1], [0, -26, 10.5, 8.0, -1], [20.5, -9, 4.2, 4.2, 0], [15, -24, 9.5, 7.0, -1], [31, -5, 7.5, 5.0, 2], [47, -8, 3, 6.0, 1]]
	if k > 1.12: fars.append_array([[-10, -20, 13, 6.5, -1], [27, -18, 13, 6.0, -1]])
	if k > 1.3: fars.append_array([[-26, -6, 5.0, 4.4, 2], [14, -6, 5.2, 4.6, 0], [-44, -12, 6, 5.5, 1], [38, -14, 6, 5.0, 0]])
	for d in fars:
		F.ph = phase.call(); G.ph = F.ph; W.ph = F.ph
		var at: Vector3 = at_far.call(d[0] * k + F.rr(-1.5, 1.5), d[1] + F.rr(-1, 1), d[2] + F.rr(-0.4, 0.8))
		s = _island(F, at, d[3] * F.rr(0.9, 1.1), F.rr(0.62, 0.8), {"tip": tone.call(at.x), "lit": 1.28})
		_dress(F, G, s, d[3], tone.call(at.x), r, d[4], at.x)
		if d[4] == 1: _spill(W, at + Vector3(F.rr(-1, 1), 0.05, d[3] * 0.6), Vector3(0, 0, 1), 1.5, 14, tone.call(at.x))
	# ----- the near side: one island for the eye in the middle, one each side of it, a splinter between. All of it stays below the lane
	var gone: Vector3 = at_near.call((1.5 + F.rr(-1, 1)) * k, -7.5, 0.0)
	F.ph = phase.call(); G.ph = F.ph; W.ph = F.ph
	var heart := Vector3(gone.x, gone.y, _edge_over(gone.x - 11, gone.x + 6) + 8.4 + gone.y * _lean.y)
	_hero(F, G, W, heart, phase)
	# the ones on a chain (first in the row: from where on the lane) lie in the nearest bay of the bridge's edge, so they stay in the picture
	var nears := [[-14.5, -20, -9, 10.5, 4.9, 3, Vector3(0.05, 0, -0.10)], [13.0, 21, -11, 10.5, 5.6, 1, Vector3(-0.06, 0, 0.09)], [0, 34, -7.5, 9.5, 6.4, 2, Vector3(0, 0, 0.12)], [0, 11.5, -17, 9.5, 2.3, 4, Vector3(-0.28, 0, -0.30)],
			[0, -39, -10, 10.5, 5.2, 2, Vector3(0, 0, -0.1)], [0, -9, -30, 31, 5.5, -1, Vector3(0.1, 0, 0.1)], [0, 17, -30, 34, 6.0, -1, Vector3(0, 0, -0.14)]]
	if k > 1.12: nears.append_array([[0, 28, -28, 26, 5.0, -1, Vector3(0.1, 0, -0.1)], [0, -28, -27, 24, 5.0, -1, Vector3(0.1, 0, 0.1)]])
	if k > 1.3: nears.append_array([[0, -11, -14, 11, 3.4, 4, Vector3(-0.1, 0, 0.16)], [0, 27.5, -13, 11, 3.2, 2, Vector3(0.0, 0, 0.12)], [0, -30, -12, 11, 4.4, 0, Vector3(0, 0, -0.08)]])
	for d in nears:
		F.ph = phase.call(); G.ph = F.ph; W.ph = F.ph
		var at: Vector3 = at_near.call(d[1] * k + F.rr(-1.2, 1.2), d[2] + F.rr(-1, 1), d[3] + F.rr(-0.6, 0.6))
		var clear := func(x: float) -> float: return _edge_over(x - d[4], x + d[4]) + d[4] * 0.8 + 1.2 + at.y * _lean.y      # clear of the bridge, however wide it is
		at.z = maxf(at.z, clear.call(at.x))
		if d[0]:
			at.z = clear.call(at.x) + 2.9
			var x0 := at.x
			for i in 7:      # and away from the island in the middle
				var x: float = x0 + (i - 1) * k * signf(d[0]); var z: float = clear.call(x) + 2.9 + absf(i - 1) * 0.12
				if z < at.z: at = Vector3(x, at.y, z)
		var c: Color = tone.call(at.x)
		s = _island(F, at, d[4] * F.rr(0.95, 1.08), F.rr(0.68, 0.8), {"tilt": d[6] * F.rr(0.7, 1.2), "tip": c, "tiers": 1 if d[5] >= 3 else 2, "depth": 1.5 if d[5] == 4 else 1.15})
		_dress(F, G, s, d[4], c, r, d[5], at.x)
		s.sort_custom(func(a, b): return a.z < b.z)      # the chain's end: the spot nearest the lane
		if d[0]: ties.append([d[0] * k, 1, s[0], F.ph])
	# ----- chips of the bridge, hanging where they broke off
	var chips := roundi(10 * k)
	for c in chips:
		var sd := -1 if c % 2 else 1
		var cx := lerpf(-hl - 8, hl + 8, (c + 0.2 + 0.6 * float(r.call())) / (chips + 1.0)); var cz := _rim(clampf(cx, -hl - 10, hl + 12), sd)
		if sd > 0 and cx > -14.0 and cx < 12.0: continue
		var big := F.rr(0.5, 1.15)
		for i in 7:
			var away := pow((i + float(r.call())) / 7.0, 1.3)
			var p := Vector2(cx + F.rr(-1, 1) * (1.0 + 3.4 * away), cz + sd * (1.0 + 5.0 * away))
			if _inside(p, 0.9): continue
			F.ph = phase.call(); var u := big * (1.0 - 0.72 * away) * F.rr(0.55, 1.1)
			F.rock(v3(p, -0.5 - u - 4.0 * away * float(r.call())), Vector3(u * 1.35, u * 0.6, u), F.shade(BODY, 0.9), 0.24, 0.10, RUIN.lerp(BODY, 0.35))
	for d in ties: _tie(F, d[0], d[1], d[2], d[3], k)
	# ----- banners beside each tower, and the enemy's camp behind the right one
	for i in 2:
		var sx := -1 if i == 0 else 1
		for sz in [-1, 1]: _banner(F, C, Vector3(sx * (hl - 2.6), 0, sz * (hw + 1.6)), i, sx)
	_camp(F, G, C, hl)
	var parts := [[F, _stone, true], [G, _gem, false], [C, _cloth, true], [W, _fall, false]]
	for p in parts:
		if p[0].v.is_empty(): continue
		var mi := mesh_node(p[0].mesh(), p[1], p[2], _set)
		if p[0] == W: mi.add_to_group("off_map")
	# ----- motes
	var xf := []; var cols := []
	for i in roundi(170 * k):
		var x := F.rr(-46, 48) * k; var sd := -1 if r.call() < 0.5 else 1
		xf.append(Transform3D(Basis().scaled(Vector3.ONE * F.rr(0.12, 0.3)), Vector3(x, F.rr(-6, 1), sd * (hw + F.rr(1, 22)))))
		cols.append(tone.call(x))
	var q := QuadMesh.new(); q.size = Vector2.ONE
	var mm := scatter(q, _mote, xf, false, cols, _set); mm.add_to_group("off_map"); mm.custom_aabb = AABB(Vector3(-60 * k, -20, -60), Vector3(120 * k, 40, 120))

# how far the bridge reaches toward the player anywhere between two places along it
func _edge_over(x0: float, x1: float) -> float:
	var z := half_wide() + 3.6
	for i in 9: z = maxf(z, _rim(lerpf(x0, x1, i / 8.0), 1))
	return z

# a chain that holds the bridge to an island. It starts near x, from wherever the whole of it shows best: the camera looks down
# across the bridge's edge, and a corner that juts out would hide it
func _tie(F: Facets, x: float, side: int, to: Vector3, ph: float, k: float) -> void:
	var end := to + Vector3(0, 0.5, 0)
	var best := INF; var from := Vector3.ZERO; var belly := 0.0
	for i in 15:
		var x0 := x + (i - 7) * 0.9 * k; var z := _rim(x0, side)
		var a := Vector3(x0, -1.3, z + side * 0.75)
		for b in ([0.0, 1.7, 3.4] if side > 0 else [0.0]):
			var cost: float = absf(i - 7) * 0.25 + b * 0.3 + absf(end.x - x0) * 0.06
			if side > 0:
				for j in 9:
					var p := _sag(a, end, 1.5, b, (j + 0.5) / 9.0)
					for h in [0.0, 2.5, 5.0, 7.0]:      # and the rock under it: this much below the paving
						if p.y > -h: break
						if _inside(Vector2(p.x + (p.y + h) * _lean.x, p.z - (p.y + h) * _lean.y), 0.6 + h * 0.2): cost += 2.0; break
			if cost < best: best = cost; from = a; belly = b
	F.ph = 0.0
	F.x = Transform3D(Basis(), Vector3(from.x, -2.1, from.z - side * 0.6)); F.block(1.7, 1.5, 1.7, METAL, 0.2)
	F.ph = ph
	F.x = Transform3D(Basis(), to - Vector3(0, 0.4, 0)); F.block(1.5, 1.2, 1.5, METAL, 0.2)
	F.x = Transform3D.IDENTITY
	_chain(F, from, end, 1.5, 0.62, belly)
	F.ph = 0.0

static func _sag(a: Vector3, b: Vector3, sag: float, belly: float, t: float) -> Vector3:
	return a.lerp(b, t) + Vector3(0, -sin(t * PI) * sag, sin(pow(t, 0.6) * PI) * belly)

# the island in the middle of the foreground: a flight of steps up to a broken arch, a tree, rune stones and a great crystal,
# and what is left of the way that led to it from the bridge
func _hero(F: Facets, G: Facets, W: Facets, at: Vector3, phase: Callable) -> void:
	var rad := 7.0; var ph := F.ph
	var s := _island(F, at, rad, 0.66, {"tiers": 3, "back": -0.75, "tilt": Vector3(0.02, 0, -0.03), "tip": MOON, "depth": 1.05})
	var top: Vector3 = s[0]
	_arch(F, top + Vector3(0.2, 0, -0.1), 0.30, 1.75, 1.9, 0.80)
	_stair(F, top + Vector3(2.0, -(top.y - at.y) + 0.8, 3.9), top + Vector3(0.85, -0.05, 1.3), 1.7, 6)
	_tree(F, at + Vector3(-5.0, 0.75, 0.7), 1.10, LEAF[0][1])
	_crystals(G, at + Vector3(4.1, 0.7, -0.4), 2.9, MOON, 8); _crystals(G, at + Vector3(5.3, 0.7, 1.0), 1.5, MOON, 5); _crystals(G, at + Vector3(-2.6, 0.7, 3.3), 1.1, MOON, 5)
	for d in [[2.9, -2.9, 2.6], [-3.2, 2.0, 2.1], [0.2, 3.5, 1.5]]: _obelisk(F, at + Vector3(d[0], 0.7, d[1]), d[2], 0.46, 0.10)
	# a fallen pillar and blocks of the arch
	var was := F.x
	for i in 4:
		F.x = Transform3D(Basis.from_euler(Vector3(PI / 2 + F.rr(-0.06, 0.06), 0.95 + F.rr(-0.08, 0.08) * i, 0), EULER_ORDER_YXZ), at + Vector3(1.9 + i * 0.92, 1.15 - 0.05 * i, 3.3 - i * 0.66))
		F.loft([F.ring(7, 0.46, 0.0), F.ring(7, 0.50, 0.10), F.ring(7, 0.50, 0.86), F.ring(7, 0.46, 0.96)], [RUIN, F.shade(RUIN, F.rr(0.95, 1.12)), RUIN, F.shade(RUIN, 1.2)], true, true)
	for d in [[-0.9, 3.0, 0.8], [5.4, -1.9, 0.7]]:
		F.x = Transform3D(Basis.from_euler(Vector3(F.rr(-0.3, 0.3), F.rr(0, TAU), F.rr(0.1, 0.4))), at + Vector3(d[0], 0.7, d[1])); F.block(d[2] * 1.3, d[2], d[2], F.shade(RUIN, 1.05), 0.08)
	F.x = was
	for i in 8:
		var k := F.rr(0.16, 0.42); var a := F.rr(0.0, PI)
		F.rock(at + Vector3(cos(a) * rad * F.rr(0.5, 0.8), 0.85, sin(a) * rad * 0.66 * F.rr(0.55, 0.8)), Vector3(k * 1.2, k * 0.8, k), RUIN, 0.24, 0.0, F.shade(RUIN, 1.15))
	_glow(at + Vector3(4.0, 2.6, 0.9), MOON, 7.5)
	var x := at.x - 10.0
	_trail(F, Vector3(x, -1.6, _rim(x, 1) + 1.6), at + Vector3(-7.6, 0.6, 1.6), 4, 1.5, -1.4, phase)
	F.ph = ph

func _inside(p: Vector2, grow := 0.0) -> bool:
	for a in 6:
		if Geometry2D.is_point_in_polygon(p + Vector2.from_angle(a / 6.0 * TAU) * grow, _outline): return true
	return false
# how far out the bridge goes on one side at x (0: it is not there)
func _rim(x: float, side: int) -> float:
	var z := 0.0
	for i in _outline.size():
		var a := _outline[i]; var b := _outline[(i + 1) % _outline.size()]
		if (a.x > x) == (b.x > x): continue
		var at := lerpf(a.y, b.y, (x - a.x) / (b.x - a.x))
		if at * side > z * side: z = at
	return z

# what grows and stands on an island: kind 0 a grove, 1 standing stones, 2 crystals, -1 a little of it, far down
func _dress(F: Facets, G: Facets, spots: Array, rad: float, col: Color, r: Callable, kind: int, x: float) -> void:
	var lf: Array = LEAF[1 if x + F.rr(-10, 10) > 4 else 0]
	if kind == 0:
		for i in range(1, mini(spots.size(), 9)): if i % 3: _tree(F, spots[i], F.rr(0.95, 1.35), lf[int(r.call() * 3)])
		_crystals(G, spots[0], 1.7, col, 5)
	elif kind == 1:
		for i in range(1, mini(spots.size(), 7)): _obelisk(F, spots[i], F.rr(2.0, 4.0), F.rr(0.45, 0.65), 0.14)
		_crystals(G, spots[0], 2.0, col, 5)
		_tree(F, spots[spots.size() - 1], F.rr(1.0, 1.2), lf[0])
	elif kind == 2:
		_crystals(G, spots[0], rad * 0.75, col, 8); _crystals(G, spots[spots.size() - 1], rad * 0.36, col, 5); _crystals(G, spots[2], rad * 0.26, col, 4)
		_tree(F, spots[spots.size() - 3], F.rr(1.0, 1.2), lf[1])
	elif kind == 4:
		_crystals(G, spots[0], rad * 0.8, col, 6)
	elif kind == 3:
		_circle(F, G, spots[0], rad * 0.52, col)
		_crystals(G, spots[spots.size() - 1], 2.2, col, 7); _crystals(G, spots[spots.size() - 3], 1.5, col, 5)
	else:
		if spots[0].z < 0: _tree(F, spots[1], 1.15, lf[0])
		_crystals(G, spots[0], rad * 0.55, col, 7); _crystals(G, spots[spots.size() - 1], rad * 0.3, col, 5); _obelisk(F, spots[3], 2.4, 0.45, 0.2)
	for i in 9:
		var k := F.rr(0.12, 0.4) if i else 0.75
		F.rock(spots[int(r.call() * spots.size())] + Vector3(F.rr(-1, 1), 0, F.rr(-1, 1)) * minf(1.0, rad * 0.16), Vector3(k * 1.2, k * 0.8, k), BODY.lerp(RUIN, 0.3), 0.24, 0.0, TURF.lerp(RUIN, 0.4))

# a round dais with a ring of light let into it and stones standing about it
func _circle(F: Facets, G: Facets, at: Vector3, rad: float, col: Color) -> void:
	var was := F.x; F.x = was * Transform3D(Basis(), at + Vector3(0, 0.05, 0))
	F.loft([F.ring(12, rad * 1.04, -0.4), F.ring(12, rad, 0.42), F.ring(12, rad * 0.95, 0.5)], [BODY, F.shade(RUIN, 0.72), F.shade(RUIN, 0.72)])
	for l in [[0.62, 0.68], [0.30, 0.33]]:
		for i in 24:
			if i % 8 == 0 and l[0] > 0.5: continue
			var a := Vector2.from_angle(i / 24.0 * TAU) * rad; var b := Vector2.from_angle((i + 1) / 24.0 * TAU) * rad
			F.quad(v3(a * l[0], 0.52), v3(b * l[0], 0.52), v3(b * l[1], 0.52), v3(a * l[1], 0.52), RUIN, Vector3.UP, Vector4i(2, 0, 2, 0))
	F.x = was
	for i in 7:
		if i == 4: continue
		var a := i / 7.0 * TAU + 0.2
		_obelisk(F, at + Vector3(cos(a) * rad * 0.86, 0.35, sin(a) * rad * 0.86), F.rr(1.5, 2.3), 0.40, 0.08)
	_crystals(G, at + Vector3(0, 0.35, 0), rad * 0.62, col, 6)

func _glow(at: Vector3, col: Color, rng: float) -> void:
	var l := OmniLight3D.new(); l.light_color = col; l.light_energy = 1.4; l.omni_range = rng; l.position = at; l.shadow_enabled = false; _set.add_child(l)

# the enemy's camp: leaning shards with cloth drawn between them, round a brazier of crystal
func _camp(F: Facets, G: Facets, C: Facets, hl: float) -> void:
	F.ph = 0.0; G.ph = 0.0
	for d in [[7.6, -6.3, 1.0], [11.6, -3.2, 1.15], [9.4, 1.6, 0.9]]:
		var at := Vector3(hl + d[0], 0, d[1]); var s: float = d[2]
		var top := at + Vector3(0, 3.1 * s, 0); var feet := []
		for i in 5: var a := i / 5.0 * TAU + 0.3; feet.append(at + Vector3(cos(a) * 2.0 * s, 0.25, sin(a) * 2.0 * s))
		for i in 5:
			var a: Vector3 = feet[i]; var b: Vector3 = feet[(i + 1) % 5]
			_beam(F, a + (a - at) * 0.12 - Vector3(0, 0.3, 0), top + (top - a) * 0.10, 0.13 * s)
			var mid := (a + b) / 2 - at; if mid.normalized().dot(Vector3(-0.9, 0, -0.43)) > 0.82: continue     # the way in
			_panel(C, top, a, b, 1)
	F.x = Transform3D(Basis(), Vector3(hl + 7.0, 0, -2.2)); F.loft([F.ring(7, 0.8, 0, 0.05), F.ring(7, 0.55, 0.5, 0.05), F.ring(7, 0.75, 0.8, 0.05)], [BODY, RUIN, RUIN]); F.x = Transform3D.IDENTITY
	_crystals(G, Vector3(hl + 7.0, 0.8, -2.2), 1.3, ROSE, 6)
	for d in [[13.2, -6.6, 3.4], [6.2, 3.6, 2.4], [12.8, 1.2, 2.8]]: _obelisk(F, Vector3(hl + d[0], 0, d[1]), d[2], 0.5, 0.16)

func _beam(F: Facets, a: Vector3, b: Vector3, w: float) -> void:
	var d := (b - a).normalized(); F.x = Transform3D(Basis(Quaternion(Vector3.UP, d)), a)
	var h := a.distance_to(b)
	F.loft([F.ring(4, w, 0, 0.1), F.ring(4, w * 0.8, h * 0.8, 0.1), F.ring(4, w * 0.15, h, 0.0)], [BODY, RUIN, RUIN]); F.x = Transform3D.IDENTITY

func _panel(C: Facets, top: Vector3, a: Vector3, b: Vector3, team: int) -> void:   # cloth from a point to two feet, sagging a little
	var n := (a - top).cross(b - top).normalized(); if n.y < 0: n = -n
	var m := 5
	var at := func(i: int, j: int) -> Array:     # j rows down, i along the row
		if j == 0: return [top, Vector2(0.5, 0)]
		var t := float(j) / m; var u := float(i) / j
		return [top.lerp(a.lerp(b, u), t) - n * sin(u * PI) * t * 0.28 + Vector3(0, sin(u * PI) * t * t * 0.35, 0), Vector2(u, t * 0.4)]
	for j in m:
		for i in j + 1:
			var tris := [[[i, j], [i, j + 1], [i + 1, j + 1]]]
			if i < j: tris.append([[i, j], [i + 1, j + 1], [i + 1, j]])
			for tr in tris:
				for p in tr:
					var q: Array = at.call(p[0], p[1]); C.v.append(q[0]); C.n.append(n)
					C.c.append(Color(team, 1.0 if j == m - 1 and p[1] == m else 0.0, 0.8)); C.u.append(q[1]); C.u2.append(Vector2.ZERO)

