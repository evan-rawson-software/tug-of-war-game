# Toy Box: the battle on a table-top playset in a bright studio. A puzzle-tile lane with a kerb of blocks, flocked turf plates on
# plywood stacked like landscape layers, turned and painted wooden toys, and the oak table the set stands on.
extends "res://godot/battle/lands/land.gd"

const TABLE_Y := -3.2
# paints (sRGB)
const C := {
	"turf": "#789477", "turf1": "#728f76", "turf2": "#63846f", "turf3": "#547567", "ply": "#d9bf98", "ply2": "#cdb18a",
	"cream": "#efe6d4", "beech": "#d3ad7c", "walnut": "#7b553b", "teal": "#2f706b", "deep": "#255a58", "sage": "#6d9a80", "mint": "#b9d2bf",
	"olive": "#8f9f57", "mustard": "#dba63f", "slate": "#71878c", "fog": "#a9b9b6", "brass": "#c9a45c", "ink": "#2c2a2c", "flame": "#ff8a2a", "flame2": "#ffd25a",
}
var Toy                       # toy.gd
var K                         # the set being built
var mat: ShaderMaterial
var _kerb: Node3D
var _root: Node3D
var _plates := []             # [outline (x, z), height of its top, the box round it], lowest first
var _taken := {}              # what stands where: cells 4 wide -> [Vector3(x, z, radius)]
var _spin := []               # windmill sails
var _train := []              # [node, how far behind the engine]
var _path := PackedVector3Array(); var _dist := 0.0
var _boats := []
var _t := 0.0
var _table: MeshInstance3D
var _stale := false           # the lane has another shape than its mesh
var _cotton := false          # Thick Fog: tufts of cotton wool lie along the steps and the far kerb

func _init() -> void:
	super()
	Toy = ResourceLoader.load(here + "toy.gd", "", ResourceLoader.CACHE_MODE_IGNORE if raw else ResourceLoader.CACHE_MODE_REUSE)
	if raw: Toy._p.clear()

func kit(w := 1e9):
	var k = Toy.new(); k.chunk_w = w; k.r = Kit.rng(5); return k

# ---------- light ----------
func style_world(env: Environment, sun: DirectionalLight3D) -> void:
	env.background_color = Color("#cbbfb0")
	var sky := Sky.new(); sky.sky_material = shader_mat("studio.gdshader"); sky.radiance_size = Sky.RADIANCE_SIZE_128
	env.sky = sky
	env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("#e9e6e6")
	env.ambient_light_energy = 0.44
	env.tonemap_exposure = 0.8 if RenderingServer.get_current_rendering_method() == "gl_compatibility" else 1.0   # Compatibility lights the same scene brighter
	env.tonemap_white = 1.9
	env.glow_intensity = 0.35
	env.glow_bloom = 0.0
	env.glow_hdr_threshold = 1.05
	env.ssao_radius = 1.5
	env.ssao_intensity = 1.9
	env.ssao_power = 1.4
	env.adjustment_saturation = 1.06
	env.adjustment_contrast = 1.05
	sun.light_color = Color("#fff1de")
	sun.light_energy = 1.6
	sun.shadow_opacity = 0.85
	sun.shadow_blur = 1.9
	sun.shadow_normal_bias = 1.0
	sun.shadow_bias = 0.04
	sun.look_at_from_position(Vector3(-10, 11.5, 2.6), Vector3.ZERO)

func chasm_look() -> Dictionary: return {"rock": Color(C.ply2), "dark": Color("#4a3426"), "ember": Color(C.mustard), "glow": 0.0, "ink": Color(C.walnut), "deep": 1.6}

func style_fog(env: Environment, thick: bool) -> void:
	env.fog_light_color = Color("#d5d2cc") if thick else Color("#cbbfb0")
	env.fog_depth_begin = 48.0 if thick else 70.0
	env.fog_depth_end = 112.0 if thick else 210.0
	env.fog_depth_curve = 0.95 if thick else 1.0
	if _cotton != thick: _cotton = thick; _seed = -1

func set_calm(on: bool) -> void:
	super(on)
	if mat: mat.set_shader_parameter("sway", 0.0 if on else 1.0)

# the base's floor: warm cream slabs to build on, felt green where the ground is still wild
func court(m: ShaderMaterial) -> void:
	m.set_shader_parameter("tone", Vector3(1.24, 1.03, 0.80))
	m.set_shader_parameter("wild_tone", Vector3(0.92, 1.12, 0.84))

func map_light(env: Environment) -> void:
	env.background_color = Color("#5a4030")
	env.ambient_light_color = Color("#fff4e6"); env.ambient_light_energy = 0.84

func tick(dt: float) -> void:
	if calm: dt = 0.0           # sails, train and boat stand still
	_t += dt
	for s in _spin: s.rotation.z -= dt * 0.55
	if _path.size() > 1:
		_dist = fposmod(_dist + dt * 0.75, (_path.size() - 1) * STEP)
		for tr in _train: _ride(tr[0], _dist - tr[1])
	for b in _boats:
		b[0].position = b[1] + Vector3(sin(_t * 0.23) * 0.9, 0.03 * sin(_t * 1.6), cos(_t * 0.19) * 0.45)
		b[0].rotation = Vector3(0.05 * sin(_t * 1.3), b[2] + 0.35 * sin(_t * 0.21), 0.04 * sin(_t * 1.7))

const STEP := 0.5
func _ride(n: Node3D, s: float) -> void:
	s = fposmod(s, (_path.size() - 1) * STEP) / STEP
	var at := func(q: float) -> Vector3: var i := clampi(int(q), 0, _path.size() - 2); return _path[i].lerp(_path[i + 1], clampf(q - i, 0, 1))
	var a: Vector3 = at.call(s - 0.9); var b: Vector3 = at.call(s + 0.9)
	n.position = (a + b) / 2 + Vector3(0, 0.24, 0)
	if a.distance_to(b) > 0.1: n.basis = Basis.looking_at(b - a, Vector3.UP) * Basis(Vector3.UP, PI / 2)

# ---------- the lane ----------
func _w() -> float: return half_wide() + 0.7
func _dz() -> float: return half_wide() - 7.0 * L.SZ
func _sx() -> float: return half_len() / 26.75
# scenery is laid out for the one-player lane; this moves a point out for a wider and longer one
func M(x: float, z: float, y := 0.0) -> Vector3: return Vector3(x * _sx(), y, z + clampf(z / 7.0, -1.0, 1.0) * _dz())
func _big() -> float: return 1.0 + 0.5 * (_sx() - 1.0) + 0.008 * _dz()     # seen from further away: trees and toys a little larger
func _end() -> float: return 8.2 + 0.25 * _dz()                               # how far the tower yards reach along the lane
func bump(u: float) -> float: return 0.0 if absf(u) >= 1.0 else 0.5 + 0.5 * cos(u * PI)

func edge(x: float, side: int) -> float:
	var hl := half_len(); var ax := absf(x); var q := x / _sx()
	var R := _w() + 1.55
	var u0 := (ax - hl) / _end()
	var c := R * sqrt(maxf(0.0, 1.0 - u0 * u0))                   # a round yard at each tower
	if ax < hl:
		var w := _w()
		if side < 0: w += 1.35 * bump((q + 8.5) / 8.0) + 0.9 * bump((q - 12.0) / 7.0)
		else: w += 1.1 * bump((q - 4.0) / 9.0) + 0.7 * bump((q + 13.5) / 6.0)
		return 0.5 * (w + c + sqrt((w - c) * (w - c) + 0.5))
	if x < 0 and base_box.has_area():                             # and a court under the player's base
		var u := (x - _court().x) / _court().y
		if absf(u) < 1.0: return maxf(c, (base_box.size.y / 2 + 3.4) * pow(1.0 - pow(absf(u), 4.5), 1 / 4.5))
	return c
func _court() -> Vector2: return Vector2(base_box.get_center().x - 3.6, base_box.size.x / 2 + 4.9)   # middle and half length

# how far a point is outside the lane, the yards and the court: 0 or less on them. _rim: their edge every metre, both sides
var _rim := [PackedFloat32Array(), PackedFloat32Array()]; var _rim_x := 0; var _rim_most := 0.0
func _measure() -> void:
	var x0 := floori(-half_len() - _end()); var x1 := -x0
	if base_box.has_area(): x0 = floori(_court().x - _court().y)
	_rim_x = x0; _rim_most = 0.0
	for k in 2:
		var l := PackedFloat32Array(); for x in range(x0, x1 + 1): l.append(edge(x, -1 if k == 0 else 1)); _rim_most = maxf(_rim_most, l[l.size() - 1])
		_rim[k] = l
func outside(x: float, z: float) -> float:
	var az := absf(z)
	if az > _rim_most + 5.0: return az - _rim_most
	var l: PackedFloat32Array = _rim[0 if z < 0 else 1]; var at := roundi(x) - _rim_x
	if at >= 0 and at < l.size() and az < l[at]: return az - l[at]
	var best := 25.0
	for i in range(maxi(at - 5, 0), mini(at + 6, l.size())):
		var dx := x - (i + _rim_x); var dz := maxf(0.0, az - l[i]); best = minf(best, dx * dx + dz * dz)
	return sqrt(best)

func road_outline() -> PackedVector2Array:
	var x1 := half_len() + _end(); var x0 := -x1
	if base_box.has_area(): x0 = _court().x - _court().y
	var raw := PackedVector2Array(); var n := 260
	for s in [1, -1]:
		for i in n:
			var k := float(i) / n; if s < 0: k = 1.0 - k
			var x := lerpf(x0, x1, 0.5 - 0.5 * cos(k * PI)); raw.append(Vector2(x, s * edge(x, s)))
	return raw

func even(p: PackedVector2Array, step: float) -> PackedVector2Array:   # points evenly spaced round a closed outline
	var tot := 0.0; var m := p.size()
	for i in m: tot += p[i].distance_to(p[(i + 1) % m])
	var n := maxi(8, roundi(tot / step)); var out := PackedVector2Array(); var i := 0; var gone := 0.0
	for k in n:
		var want := tot * k / n
		while gone + p[i % m].distance_to(p[(i + 1) % m]) < want: gone += p[i % m].distance_to(p[(i + 1) % m]); i += 1
		var seg := p[i % m].distance_to(p[(i + 1) % m])
		out.append(p[i % m].lerp(p[(i + 1) % m], (want - gone) / maxf(seg, 1e-5)))
	return out

func _build_ground() -> void:
	mat = shader_mat("toy.gdshader", {"detail": png("detail.png")})
	road = MeshInstance3D.new(); road.name = "Road"; add_child(road)
	road.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if bare: _build_road(); return
	var t := PlaneMesh.new(); t.size = Vector2(520, 420)
	_table = mesh_node(t, shader_mat("table.gdshader", {"tex": png("table.png")})); _table.name = "Table"; _table.position.y = TABLE_Y
	_lane_changed()

# the lane and its kerb are made when they are next needed: a battle can change the lane's size and the base's place in one go
func _lane_changed() -> void:
	if bare: return
	mat.set_shader_parameter("lane", Vector2(mid(), half_len()))
	(_table.material_override as ShaderMaterial).set_shader_parameter("back", _dz())
	if not _stale: _stale = true; _fresh.call_deferred()
func _fresh() -> void:
	if _stale: _stale = false; _build_road()

func _build_road() -> void:
	if not bare: _measure()
	road.position.y = 0.0
	road.material_override = shader_mat("road.gdshader", {"detail": png("detail.png"), "half_len": half_len(), "tile": 4.1 * (1.0 + 0.035 * _dz()),
		"court": Vector4(_court().x, 0.0, _court().y, base_box.size.y / 2 + 4.0) if base_box.has_area() else Vector4.ZERO})
	var o := PackedVector2Array([Vector2(-30, -20), Vector2(30, -20), Vector2(30, 20), Vector2(-30, 20)]) if bare else even(road_outline(), 0.6)
	var v := PackedVector3Array(); var n := PackedVector3Array(); var uv := PackedVector2Array()
	for q in o: v.append(Vector3(q.x, 0, q.y)); n.append(Vector3.UP); uv.append(q)
	var tri := Geometry2D.triangulate_polygon(o)
	for i in range(0, tri.size(), 3):
		if (v[tri[i + 1]] - v[tri[i]]).cross(v[tri[i + 2]] - v[tri[i]]).y > 0: var a := tri[i + 1]; tri[i + 1] = tri[i + 2]; tri[i + 2] = a
	road.mesh = _floor_mesh(v, n, uv, tri)
	if bare: return
	# the kerb: fat blocks set end to end round it
	if _kerb: _kerb.free()
	_kerb = Node3D.new(); _kerb.name = "Kerb"; add_child(_kerb)
	var line := even(o, 0.2); var out := PackedVector2Array(); var m := line.size()
	for i in m:
		var d := (line[(i + 3) % m] - line[(i + m - 3) % m]).normalized(); out.append(line[i] + Vector2(d.y, -d.x) * -0.36)
	if absf(_area(out)) < absf(_area(line)):
		out.clear()
		for i in m: var d := (line[(i + 3) % m] - line[(i + m - 3) % m]).normalized(); out.append(line[i] + Vector2(d.y, -d.x) * 0.36)
	var pts := even(out, 1.62); var N := pts.size(); var ln := 0.0
	for i in N: ln += pts[i].distance_to(pts[(i + 1) % N]) / N
	K = kit(26.0); K.ground = -0.35
	var r := Kit.rng(77); var block: Array = Toy.box(1.0, 1.0, 1.0, 0.13, 1)
	for i in N:
		var a := pts[i]; var b := pts[(i + 1) % N]; var c := (a + b) / 2; var d := b - a
		var h: float = 0.34 + 0.035 * r.call()
		var pick: float = r.call()
		var col := Color(C.cream).lerp(Color(C.beech), 0.16 + 0.2 * r.call())
		var kind: float = Toy.PAINT
		if pick < 0.24: col = Color(C.beech).lerp(Color(C.cream), 0.2); kind = Toy.WOOD
		elif pick < 0.34: col = Color(C.mint).lerp(Color(C.sage), 0.25)
		K.add(block, col, kind, Vector3(c.x, h - 0.32, c.y), Vector3(0, -atan2(d.y, d.x), 0), Vector3(d.length() - 0.05, 0.64, 0.66))
	K.commit(mat, _kerb)

func _area(p: PackedVector2Array) -> float:
	var s := 0.0
	for i in p.size(): s += p[i].cross(p[(i + 1) % p.size()])
	return s / 2

func set_base_box(b: Rect2) -> void:
	var was := base_box
	base_box = b; _seed = -1
	if was != b and not bare: _lane_changed()

# ---------- landscape layers ----------
# one plate: a flocked top with a fat rounded lip, standing on plywood
func plate(pts: PackedVector2Array, top: float, low: float, col: String, lip := 0.5) -> void:
	if _area(pts) < 0: pts.reverse()
	pts = even(pts, 0.9)
	var box := Rect2(pts[0], Vector2.ZERO); for q in pts: box = box.expand(q)
	_plates.append([pts, top, box])
	var flip := func(p: PackedVector2Array) -> PackedVector2Array: return Transform2D.FLIP_Y * p
	var at := K.chunk_w as float; K.chunk_w = 1e9
	K.ground = top - 3.0
	K.add(Toy.cut("", flip.call(pts), lip, 0.17, 2, false), col, Toy.TURF, Vector3(0, top - lip / 2, 0), Vector3(-PI / 2, 0, 0))
	var inn := Geometry2D.offset_polygon(pts, -0.17, Geometry2D.JOIN_ROUND)
	if inn.size():
		var d := top - lip - low + 0.1
		K.ground = low - 0.1
		K.add(Toy.cut("", flip.call(even(inn[0], 0.9)), d, 0.02, 1, false, false), C.ply, Toy.PLY, Vector3(0, low + d / 2 - 0.05, 0), Vector3(-PI / 2, 0, 0))
	K.chunk_w = at

func top_at(x: float, z: float) -> float:
	var q := Vector2(x, z)
	for i in range(_plates.size() - 1, -1, -1):
		var p: Array = _plates[i]
		if (p[2] as Rect2).has_point(q) and Geometry2D.is_point_in_polygon(q, p[0]): return p[1]
	return TABLE_Y
# is there level, empty ground of this radius here?
func fits(x: float, z: float, rad: float, clear := 0.8) -> bool:
	if not open_at(x, z, rad) or outside(x, z) < rad + clear: return false
	var y := top_at(x, z)
	for i in 8: if absf(top_at(x + cos(i * PI / 4) * (rad + 0.25), z + sin(i * PI / 4) * (rad + 0.25)) - y) > 0.02: return false
	return true
const CELL := 4.0
func open_at(x: float, z: float, rad: float) -> bool:
	for t in _taken.get(Vector2i(floori(x / CELL), floori(z / CELL)), []):
		var d: float = rad + t.z
		if (x - t.x) * (x - t.x) + (z - t.y) * (z - t.y) < d * d: return false
	return true
func take(x: float, z: float, rad: float) -> void:     # in every cell from which something up to 2.7 wide could touch it
	var w := rad + 2.7; var it := Vector3(x, z, rad)
	for i in range(floori((x - w) / CELL), floori((x + w) / CELL) + 1):
		for j in range(floori((z - w) / CELL), floori((z + w) / CELL) + 1):
			var c := Vector2i(i, j)
			if _taken.has(c): _taken[c].append(it)
			else: _taken[c] = [it]

# ---------- the toys (each stands at K's current place) ----------
func trunk(h: float, rad := 0.17) -> void:
	K.add(Toy.cyl(rad * 2.3, rad * 2.1, 0.13, 0.05, 12), C.beech, Toy.WOOD)
	K.add(Toy.lathe("trunk%s,%s" % [rad, h], PackedVector2Array([Vector2(rad, 0), Vector2(rad * 0.9, h)]), 8), C.beech, Toy.WOOD, Vector3(0, 0.06, 0))
func tree_egg(col: Color) -> void:
	trunk(1.0)
	K.add(Toy.egg(0.98, 2.7, 0.42, 14, 9), col, Toy.PLASTIC, Vector3(0, 0.72, 0))
func tree_ball(col: Color) -> void:     # a lollipop in two halves with a groove between
	trunk(1.7, 0.15)
	K.add(Toy.lathe("lolly", Toy.rp([[0, -0.86], [0.42, -0.80, 0.2], [0.80, -0.42, 0.35], [0.97, -0.03, 0.14], [0.9, 0.0], [0.97, 0.03], [0.98, 0.12, 0.2], [0.80, 0.52, 0.4], [0.44, 0.86, 0.35], [0, 0.95]], 2), 14), col, Toy.PAINT, Vector3(0, 2.35, 0))
func tree_rings(col: Color) -> void:    # rings threaded on a peg
	trunk(0.8, 0.16)
	var y := 0.62
	for i in 4:
		var R: float = 1.12 - i * 0.24; var h := 0.62
		K.add(Toy.lathe("ring%d" % i, Toy.rp([[R * 0.4, 0], [R * 0.86, 0, 0.18], [R, h * 0.4, 0.22], [R * 0.72, h, 0.16], [R * 0.3, h]], 2), 14), col.lerp(Color(C.mint), i * 0.09), Toy.PAINT, Vector3(0, y, 0))
		y += h * 0.93
	K.add(Toy.ball(0.17, 8, 5), C.beech, Toy.WOOD, Vector3(0, y + 0.1, 0))
func tree_cone(col: Color) -> void:
	trunk(0.6, 0.18)
	K.add(Toy.lathe("cone", Toy.rp([[0.2, 0], [0.98, 0, 0.26], [0.13, 3.1, 0.3], [0, 3.12]], 3), 16), col, Toy.PLASTIC, Vector3(0, 0.42, 0))
func tree_ply(col: Color) -> void:      # two flat cut-outs slotted together
	var o := PackedVector2Array([Vector2(0.14, 0), Vector2(0.14, 0.5), Vector2(1.05, 0.55), Vector2(0.55, 1.25), Vector2(0.82, 1.32), Vector2(0.40, 2.05), Vector2(0.60, 2.1), Vector2(0.0, 3.2),
		Vector2(-0.60, 2.1), Vector2(-0.40, 2.05), Vector2(-0.82, 1.32), Vector2(-0.55, 1.25), Vector2(-1.05, 0.55), Vector2(-0.14, 0.5), Vector2(-0.14, 0)])
	var pts := []; for q in o: pts.append([q.x, q.y, 0.16])
	var m: Array = Toy.cut("plytree", Toy.rpc_(pts, 1), 0.24, 0.06, 1)
	K.add(m, col, Toy.PAINT, Vector3.ZERO, Vector3(0, 0.5, 0)); K.add(m, col.darkened(0.06), Toy.PAINT, Vector3.ZERO, Vector3(0, 0.5 + PI / 2, 0))
func bush(col: Color) -> void:
	K.add(Toy.dome(0.72, 0.72, 14, 5), col, Toy.FELT)
	K.add(Toy.dome(0.46, 0.48, 12, 4), col.lightened(0.07), Toy.FELT, Vector3(0.62, 0, 0.28))
func hill(R: float, h: float, col: Color) -> void:
	K.add(Toy.lathe("hill%s,%s" % [R, h], Toy.rp([[R, -0.1], [R, 0.22, 0.2], [R * 0.93, 0.34, 0.2], [R * 0.66, h * 0.82, R * 0.5], [R * 0.2, h, R * 0.3], [0, h * 1.02]], 4), 26), col, Toy.FELT)
func peak(R: float, h: float, col: Color) -> void:     # a turned mountain, its tip dipped in cream paint
	var p: PackedVector2Array = Toy.rp([[0, 0], [R, 0, 0.3], [R * 0.80, h * 0.30, 0.8], [R * 0.17, h, R * 0.34], [0, h * 1.01]], 5)
	K.add(Toy.lathe("peak%s,%s" % [R, h], p, 22), col, Toy.PAINT)
	var cap := PackedVector2Array(); var cut := h * 0.64
	for i in p.size() - 1:
		if p[i + 1].y > cut:
			if cap.is_empty(): var q := p[i].lerp(p[i + 1], (cut - p[i].y) / (p[i + 1].y - p[i].y)); cap.append(q); cap.append(q + Vector2(0.07, 0.03))
			cap.append(p[i + 1] + Vector2(0.07 if p[i + 1].x > 0.001 else 0.0, 0.05))
	K.add(Toy.lathe("cap%s,%s" % [R, h], cap, 22), C.cream, Toy.PLASTIC)

func windmill() -> void:
	var y0 := Vector3.ZERO
	K.add(Toy.cyl(2.35, 2.25, 0.42, 0.14, 30), C.beech, Toy.WOOD)
	K.add(Toy.lathe("mill", Toy.rp([[0, 0.4], [1.72, 0.4, 0.1], [1.66, 0.95, 0.05], [1.58, 0.98], [1.54, 1.04, 0.03], [1.12, 4.7, 0.12], [0, 4.7]], 3), 28), C.cream, Toy.PAINT)
	K.add(Toy.lathe("millband", Toy.rp([[1.3, 2.78], [1.44, 2.80, 0.06], [1.41, 3.04, 0.06], [1.27, 3.06]], 2), 28), C.mustard, Toy.PAINT)
	K.add(Toy.cyl(1.34, 1.34, 0.24, 0.1, 26), C.beech, Toy.WOOD, Vector3(0, 4.66, 0))
	K.add(Toy.dome(1.26, 1.45, 26, 8), C.teal, Toy.PLASTIC, Vector3(0, 4.88, 0))
	K.add(Toy.ball(0.2, 12, 7), C.mustard, Toy.PAINT, Vector3(0, 6.42, 0))
	var arch: PackedVector2Array = _arch_shape(0.62, 1.5)
	K.add(Toy.cut("milldoor", arch, 0.3, 0.07), C.beech, Toy.WOOD, Vector3(0, 0.42, 1.52), Vector3(-0.1, 0, 0))
	K.add(Toy.cut("milldoor2", _arch_shape(0.44, 1.26), 0.3, 0.05), C.teal, Toy.PAINT, Vector3(0, 0.42, 1.60), Vector3(-0.1, 0, 0))
	for w in [[0.0, 3.6, 0.0], [1.25, 2.1, 0.08], [-1.25, 2.1, 0.08]]:
		K.push(Vector3(0, w[1], 0), Vector3(0, w[0], 0))
		var rr: float = 1.62 - (w[1] - 0.95) * 0.125
		K.add(Toy.cyl(0.34, 0.34, 0.16, 0.05, 18), C.beech, Toy.WOOD, Vector3(0, 0, rr - 0.12), Vector3(PI / 2, 0, 0))
		K.add(Toy.cyl(0.23, 0.23, 0.05, 0.02, 16), C.deep, Toy.PLASTIC, Vector3(0, 0, rr + 0.03), Vector3(PI / 2, 0, 0))
		K.pop()
	K.add(Toy.cyl(0.2, 0.2, 1.0, 0.05, 12), C.beech, Toy.WOOD, Vector3(0, 5.15, 0.9), Vector3(PI / 2, 0, 0))
	var s = kit(); s.ground = -20.0
	for i in 4:
		s.push(Vector3.ZERO, Vector3(0, 0, i * PI / 2))
		s.add(Toy.box(0.17, 3.3, 0.14, 0.05), C.beech, Toy.WOOD, Vector3(0, 1.7, 0))
		s.add(Toy.box(0.86, 2.35, 0.08, 0.035), C.cream, Toy.PAINT, Vector3(0.40, 2.12, 0.02))
		for k in 4: s.add(Toy.box(0.90, 0.09, 0.13, 0.04), C.mustard, Toy.PAINT, Vector3(0.40, 1.12 + k * 0.67, 0.03))
		s.pop()
	s.add(Toy.cyl(0.34, 0.26, 0.4, 0.1, 16), C.teal, Toy.PLASTIC, Vector3(0, 0, -0.1), Vector3(PI / 2, 0, 0))
	var n := Node3D.new(); _root.add_child(n)
	n.transform = K._stack.back() * Transform3D(Basis(), Vector3(0, 5.15, 1.86)); n.rotation.z = 0.35
	s.commit(mat, n); _spin.append(n)

func _arch_shape(hw: float, h: float) -> PackedVector2Array:
	var o := PackedVector2Array([Vector2(-hw, 0), Vector2(hw, 0)])
	for i in 11: var a := i / 10.0 * PI; o.append(Vector2(cos(a) * hw, h - hw + sin(a) * hw))
	return o
func _gate_shape(hw: float, h: float, iw: float, ih: float) -> PackedVector2Array:   # a block with an arched hole
	var o := PackedVector2Array([Vector2(iw, 0), Vector2(hw, 0), Vector2(hw, h), Vector2(-hw, h), Vector2(-hw, 0), Vector2(-iw, 0)])
	for i in 13: var a := PI - i / 12.0 * PI; o.append(Vector2(cos(a) * iw, ih - iw + sin(a) * iw))
	return o

func turret(h: float, col: String, roof: String) -> void:
	K.add(Toy.cyl(1.02, 1.02, h, 0.12, 24), col, Toy.PAINT)
	K.add(Toy.cyl(1.24, 1.24, 0.42, 0.13, 24), C.beech, Toy.WOOD, Vector3(0, h, 0))
	K.add(Toy.lathe("roof", Toy.rp([[0, 0], [1.12, 0, 0.16], [0.10, 2.3, 0.24], [0, 2.32]], 4), 24), roof, Toy.PLASTIC, Vector3(0, h + 0.42, 0))
	K.add(Toy.ball(0.19, 10, 6), C.brass, Toy.BRASS, Vector3(0, h + 2.78, 0))

func castle() -> void:      # a gate built out of the block box
	var gate: Array = Toy.cut("gate", _gate_shape(2.35, 3.0, 1.25, 2.25), 1.7, 0.12)
	K.add(gate, C.beech, Toy.WOOD)
	K.add(Toy.box(5.5, 0.5, 2.0, 0.12), C.teal, Toy.PAINT, Vector3(0, 3.26, 0))
	K.add(Toy.cut("gable", Toy.rpc_([[-2.0, 0, 0.16], [2.0, 0, 0.16], [0, 1.45, 0.3]], 3), 1.6, 0.12), C.cream, Toy.PAINT, Vector3(0, 3.52, 0))
	K.add(Toy.cyl(0.36, 0.36, 0.14, 0.05, 18), C.mustard, Toy.PAINT, Vector3(0, 4.06, 0.76), Vector3(PI / 2, 0, 0))
	for s in [-1, 1]:
		K.push(Vector3(s * 3.72, 0, -0.1)); turret(3.5 if s < 0 else 2.7, C.cream, C.teal if s < 0 else C.mustard); K.pop()
	# a wall running off on one side, one block pushed out of line
	var cols := [C.sage, C.cream, C.beech, C.mint, C.beech, C.mustard]
	for i in 3:
		K.add(Toy.box(1.5, 1.5, 1.5, 0.13), cols[i], Toy.WOOD if cols[i] == C.beech else Toy.PAINT, Vector3(5.7 + i * 1.56, 0.75, -0.15 + 0.1 * (i % 2)), Vector3(0, [0.03, -0.05, 0.09][i], 0))
	K.add(Toy.box(3.1, 0.75, 1.5, 0.12), C.beech, Toy.WOOD, Vector3(6.45, 1.88, -0.1), Vector3(0, 0.03, 0))
	K.add(Toy.cut("halfdisc", _arch_shape(0.8, 0.82), 1.3, 0.1), C.teal, Toy.PAINT, Vector3(6.1, 2.26, -0.1), Vector3(0, 0.03, 0))
	K.add(Toy.box(1.3, 1.3, 1.3, 0.13), C.mustard, Toy.PAINT, Vector3(-5.9, 0.65, 0.6), Vector3(0, 0.5, 0))
	K.add(Toy.cyl(0.62, 0.62, 1.5, 0.1, 20), C.mint, Toy.PAINT, Vector3(-5.5, 0, -1.2))

func colonnade() -> void:   # two tall arches and pillars: another build from the same blocks
	for i in 2:
		K.add(Toy.cut("gate2", _gate_shape(1.75, 2.6, 0.95, 1.9), 1.4, 0.12), C.beech if i else C.cream, Toy.WOOD if i else Toy.PAINT, Vector3(-1.85 + i * 3.7, 0, 0))
	K.add(Toy.box(7.6, 0.42, 1.7, 0.12), C.sage, Toy.PAINT, Vector3(0, 2.82, 0))
	K.add(Toy.cut("gate3", _gate_shape(1.5, 2.1, 0.75, 1.45), 1.2, 0.12), C.mustard, Toy.PAINT, Vector3(0, 3.03, 0))
	K.add(Toy.cut("gable2", Toy.rpc_([[-1.7, 0, 0.16], [1.7, 0, 0.16], [0, 1.2, 0.3]], 3), 1.4, 0.12), C.teal, Toy.PAINT, Vector3(0, 5.13, 0))
	for s in [-1, 1]:
		K.add(Toy.cyl(0.55, 0.55, 1.6, 0.1, 20), C.beech, Toy.WOOD, Vector3(s * 2.9, 3.03, 0)); K.add(Toy.ball(0.5, 16, 9), C.cream, Toy.PLASTIC, Vector3(s * 2.9, 5.05, 0))
		K.add(Toy.cyl(0.62, 0.62, 2.4, 0.1, 20), C.teal if s < 0 else C.mint, Toy.PAINT, Vector3(s * 4.7, 0, 0.1))
		K.add(Toy.lathe("cap2", Toy.rp([[0, 0], [0.8, 0, 0.12], [0.08, 1.2, 0.2], [0, 1.22]], 3), 18), C.mustard if s > 0 else C.cream, Toy.PLASTIC, Vector3(s * 4.7, 2.4, 0.1))

func banner_toy(hex: String) -> void:
	K.add(Toy.cyl(0.62, 0.56, 0.32, 0.1, 20), C.cream, Toy.PAINT)
	K.add(Toy.cyl(0.10, 0.09, 3.7, 0.03, 10), C.beech, Toy.WOOD, Vector3(0, 0.25, 0))
	K.add(Toy.ball(0.2, 12, 7), C.brass, Toy.BRASS, Vector3(0, 4.05, 0))
	K.add(Toy.box(1.25, 0.13, 0.13, 0.05), C.beech, Toy.WOOD, Vector3(0.5, 3.62, 0))
	var o: PackedVector2Array = Toy.rpc_([[-0.52, 0, 0.12], [0.52, 0, 0.12], [0.52, -2.0, 0.14], [0, -1.55, 0.14], [-0.52, -2.0, 0.14]], 3)
	K.add(Toy.cut("flag", o, 0.14, 0.05), hex, Toy.FELT, Vector3(0.52, 3.6, 0.02))
	K.add(Toy.cyl(0.27, 0.27, 0.1, 0.04, 16), C.cream, Toy.PLASTIC, Vector3(0.52, 2.75, 0.06), Vector3(PI / 2, 0, 0))

func tent_toy(hex: String) -> void:
	K.add(Toy.cyl(1.38, 1.34, 0.24, 0.09, 24), C.walnut, Toy.WOOD)
	K.add(Toy.cyl(1.10, 1.06, 1.05, 0.08, 22), C.cream, Toy.PAINT, Vector3(0, 0.2, 0))
	K.add(Toy.lathe("tent", Toy.rp([[0, 0], [1.42, 0, 0.18], [0.72, 0.85, 0.7], [0.09, 1.95, 0.2], [0, 1.96]], 4), 24), hex, Toy.FELT, Vector3(0, 1.18, 0))
	K.add(Toy.ball(0.17, 10, 6), C.brass, Toy.BRASS, Vector3(0, 3.22, 0))
	K.add(Toy.cut("tentdoor", _arch_shape(0.34, 0.86), 0.2, 0.05), C.ink, Toy.FELT, Vector3(0, 0.24, 1.02))

func fire_toy() -> void:
	for i in 7: K.add(Toy.ball(0.24, 10, 6), C.slate if i % 2 else C.fog, Toy.PAINT, Vector3(sin(i / 7.0 * TAU) * 0.78, 0.14, cos(i / 7.0 * TAU) * 0.78), Vector3.ZERO, Vector3(1.1, 0.8, 1))
	for i in 3: K.add(Toy.cyl(0.13, 0.13, 1.2, 0.05, 10), C.beech, Toy.WOOD, Vector3(0, 0.16, 0) + Vector3(sin(i * 2.1), 0, cos(i * 2.1)) * -0.55, Vector3(PI / 2 - 0.25, i * 2.1, 0))
	K.add(Toy.egg(0.40, 1.5, 0.8, 14, 9), C.flame, Toy.FIRE, Vector3(0, 0.22, 0)); K.add(Toy.egg(0.25, 0.95, 0.8, 12, 8), C.flame2, Toy.FIRE, Vector3(0.16, 0.24, 0.22))

func fence_toy(n: int, col: String) -> void:       # a row of round-topped pegs on a rail
	for i in n:
		K.add(Toy.cyl(0.27, 0.27, 1.15 + 0.12 * (i % 2), 0.2, 12), col, Toy.WOOD, Vector3((i - (n - 1) / 2.0) * 0.6, 0, 0))
	K.add(Toy.box(n * 0.6, 0.2, 0.16, 0.06), C.beech, Toy.WOOD, Vector3(0, 0.55, 0.28))

func stones_toy() -> void:
	for a in [[0, 0, 0.78, 0.62, C.slate], [0.95, 0.3, 0.5, 0.42, C.fog], [-0.72, 0.5, 0.4, 0.34, C.fog]]:
		K.add(Toy.egg(a[2], a[3] * 1.5, 0.3, 16, 9), Color(a[4]), Toy.PAINT, Vector3(a[0], -a[3] * 0.25, a[1]), Vector3(0, a[0] * 3, 0), Vector3(1.15, 1, 0.9))
func flower_toy(col: Color) -> void:
	K.add(Toy.lathe("stem", PackedVector2Array([Vector2(0.05, 0), Vector2(0.05, 0.58)]), 5), C.sage, Toy.PAINT)
	K.add(Toy.lathe("bloom", Toy.rp([[0.2, 0], [0.25, 0.05], [0.2, 0.1], [0, 0.1]], 1), 11), col, Toy.PLASTIC, Vector3(0, 0.56, 0), Vector3(0.35, 0, 0))
	K.add(Toy.dome(0.09, 0.09, 7, 3), C.beech, Toy.WOOD, Vector3(0, 0.65, 0.04))
func tuft_toy(col: Color) -> void:
	K.cast = false
	for a in [[-0.16, 0.36, 0.35], [0.02, 0.5, 0.0], [0.18, 0.34, -0.35]]:
		K.add(Toy.lathe("blade", PackedVector2Array([Vector2(0.10, 0), Vector2(0.11, 0.3), Vector2(0.075, 0.75), Vector2(0, 1.0)]), 6), col, Toy.PLASTIC, Vector3(a[0], 0, 0), Vector3(0, 0, a[2]), Vector3(1, a[1], 0.7))
	K.cast = true
func shroom_toy(col: String) -> void:
	K.add(Toy.cyl(0.15, 0.11, 0.42, 0.04, 8), C.cream, Toy.PAINT); K.add(Toy.dome(0.36, 0.30, 13, 4), col, Toy.PLASTIC, Vector3(0, 0.36, 0))

# ---------- loose toys on the table ----------
func puzzle_piece() -> void:
	var o := PackedVector2Array(); var a := 1.75
	for s in 4:
		var bas := Transform2D(s * PI / 2, Vector2.ZERO); var out := 1.0 if s in [0, 1] else -1.0
		o.append(bas * Vector2(-a, -a) ); o.append(bas * Vector2(-a * 0.4, -a)); o.append(bas * Vector2(-0.26, -a))
		for i in 9: var t := lerpf(-0.78, PI + 0.78, i / 8.0); o.append(bas * Vector2(-cos(t) * 0.56, -a - out * (0.50 + sin(t) * 0.56)))
		o.append(bas * Vector2(0.26, -a)); o.append(bas * Vector2(a * 0.4, -a))
	K.add(Toy.cut("jig", Toy.soft(o, 1), 0.5, 0.12, 2, false), C.turf, Toy.FELT, Vector3(0, 0.25, 0), Vector3(-PI / 2, 0, 0))
func stacker() -> void:
	K.add(Toy.cyl(1.5, 1.45, 0.4, 0.14, 28), C.beech, Toy.WOOD); K.add(Toy.cyl(0.22, 0.18, 3.4, 0.08, 12), C.beech, Toy.WOOD, Vector3(0, 0.3, 0))
	var y := 0.74
	for q in [[1.35, C.teal], [1.13, C.cream], [0.92, C.mustard], [0.72, C.mint]]:
		K.add(Toy.lathe("st%s" % q[0], Toy.rp([[0.2, -0.34], [q[0] - 0.3, -0.34, 0.1], [q[0], 0, 0.34], [q[0] - 0.3, 0.34, 0.1], [0.2, 0.34]], 3), 20), q[1], Toy.PLASTIC, Vector3(0, y, 0)); y += 0.67
	K.add(Toy.ball(0.42, 16, 9), C.beech, Toy.WOOD, Vector3(0, y + 0.1, 0))
func top_toy() -> void:
	K.push(Vector3(0, 0.80, 0), Vector3(0.0, 0, 0.62))
	K.add(Toy.lathe("top", Toy.rp([[0, -0.95], [0.1, -0.92, 0.05], [0.95, -0.12, 0.2], [1.05, 0.12, 0.12], [0.95, 0.3, 0.12], [0.2, 0.52, 0.2], [0.14, 1.25, 0.05], [0, 1.26]], 3), 24), C.cream, Toy.PAINT)
	K.add(Toy.lathe("top2", Toy.rp([[0.98, -0.06], [1.10, 0.0, 0.05], [1.10, 0.2, 0.05], [0.98, 0.26]], 2), 24), C.teal, Toy.PLASTIC)
	K.pop()
func pencil() -> void:
	var hex := PackedVector2Array(); for i in 6: hex.append(Vector2(cos(i * PI / 3), sin(i * PI / 3)) * 0.42)
	var six: PackedVector2Array = Toy.rpc_(Array(hex).map(func(q): return [q.x, q.y, 0.1]), 2)
	K.push(Vector3(0, 0.38, 0), Vector3(0, PI / 2, 0))
	K.add(Toy.cut("pencil", six, 9.0, 0.02), C.mustard, Toy.PAINT)
	K.add(Toy.cyl(0.40, 0.40, 0.7, 0.05, 16), C.brass, Toy.BRASS, Vector3(0, 0, -4.4), Vector3(-PI / 2, 0, 0)); K.add(Toy.cyl(0.38, 0.36, 0.7, 0.14, 16), "#d8a59a", Toy.FELT, Vector3(0, 0, -5.0), Vector3(-PI / 2, 0, 0))
	K.add(Toy.cyl(0.40, 0.11, 1.15, 0.0, 14), C.ply, Toy.WOOD, Vector3(0, 0, 4.48), Vector3(PI / 2, 0, 0)); K.add(Toy.cyl(0.115, 0.02, 0.36, 0.0, 10), C.ink, Toy.PLASTIC, Vector3(0, 0, 5.62), Vector3(PI / 2, 0, 0))
	K.pop()
func spool() -> void:
	for y in [0.0, 1.75]: K.add(Toy.cyl(0.95, 0.95, 0.26, 0.09, 24), C.beech, Toy.WOOD, Vector3(0, y, 0))
	var p := [[0.6, 0.24]]; for i in 11: p.append([0.80, 0.30 + i * 0.13, 0.04]); p.append([0.74, 0.365 + i * 0.13, 0.03])
	K.add(Toy.lathe("thread", Toy.rp(p, 1), 18), C.sage, Toy.PAINT)
func marbles() -> void:
	for a in [[0, 0, 0.5, C.deep], [1.3, 0.35, 0.42, C.mustard], [0.55, 1.15, 0.36, C.mint]]: K.add(Toy.ball(a[2], 16, 9), a[3], Toy.PLASTIC, Vector3(a[0], a[2], a[1]))
func button_toy() -> void:
	K.add(Toy.lathe("button", Toy.rp([[0, 0], [0.92, 0, 0.12], [0.96, 0.3, 0.12], [0.76, 0.32, 0.06], [0.70, 0.2, 0.06], [0, 0.18]], 3), 26), C.teal, Toy.PLASTIC)
	for i in 4: K.add(Toy.cyl(0.12, 0.12, 0.02, 0.0, 10), C.ink, Toy.FELT, Vector3(cos(i * PI / 2 + 0.78), 0, sin(i * PI / 2 + 0.78)) * 0.27 + Vector3(0, 0.185, 0))
func pawns() -> void:       # game pieces of our own: a cone, a square-shouldered one, a tall bishop-like egg
	var q := [[0, 0, C.cream], [1.5, 0.5, C.teal]]
	for a in q: K.add(Toy.lathe("pawn", Toy.rp([[0, 0], [0.62, 0, 0.1], [0.60, 0.26, 0.1], [0.30, 0.5, 0.2], [0.22, 1.25, 0.2], [0.42, 1.42, 0.06], [0.40, 1.52, 0.06], [0.16, 1.58, 0.05], [0.46, 1.95, 0.4], [0.2, 2.38, 0.2], [0, 2.4]], 2), 14), a[2], Toy.PAINT, Vector3(a[0], 0, a[1]))
	K.add(Toy.lathe("pawn", PackedVector2Array(), 14), C.mustard, Toy.PAINT, Vector3(-1.2, 0.5, 1.2), Vector3(PI / 2, 0.6, 0))
func loose_blocks() -> void:
	K.add(Toy.box(1.5, 1.5, 1.5, 0.14), C.cream, Toy.PAINT, Vector3(0, 0.75, 0), Vector3(0, 0.3, 0)); K.add(Toy.box(1.5, 1.5, 1.5, 0.14), C.teal, Toy.PAINT, Vector3(1.75, 0.75, 0.35), Vector3(0, -0.2, 0))
	K.add(Toy.box(1.5, 1.5, 1.5, 0.14), C.beech, Toy.WOOD, Vector3(0.8, 2.25, 0.1), Vector3(0, 0.75, 0))
	K.add(Toy.cut("gable3", Toy.rpc_([[-1.1, 0, 0.12], [1.1, 0, 0.12], [0, 1.1, 0.2]], 3), 1.2, 0.1), C.mustard, Toy.PAINT, Vector3(-1.9, 0, 0.9), Vector3(0, 0.9, 0))

func toy_crate(w: float) -> void:       # the box the set came out of, in the room behind
	var h := w * 0.5
	for s in [-1, 1]:
		K.add(Toy.box(w, h, 0.7, 0.15), C.ply2, Toy.WOOD, Vector3(0, h / 2, s * w * 0.33)); K.add(Toy.box(0.7, h, w * 0.62, 0.15), C.ply2, Toy.WOOD, Vector3(s * w * 0.48, h / 2, 0))
	K.add(Toy.box(w * 0.95, 0.5, w * 0.62, 0.1), C.walnut, Toy.WOOD, Vector3(0, h * 0.45, 0))
	var r := Kit.rng(3)
	for i in 14:
		var p := Vector3((r.call() - 0.5) * w * 0.75, h * 0.55 + r.call() * h * 0.35, (r.call() - 0.5) * w * 0.45); var col: String = [C.cream, C.teal, C.mustard, C.mint, C.sage, C.beech][i % 6]
		if i % 3 == 0: K.add(Toy.ball(w * 0.09, 14, 8), col, Toy.PLASTIC, p)
		else: K.add(Toy.box(w * 0.15, w * 0.15, w * 0.15, 0.3), col, Toy.PAINT, p, Vector3(r.call() * 3, r.call() * 3, r.call() * 3))

# ---------- the wooden railway, the pond and its bridge ----------
func tunnel() -> void:      # its mouth looks along +z
	K.add(Toy.cut("tunnel", _gate_shape(1.75, 2.75, 1.1, 2.15), 3.0, 0.12), C.sage, Toy.PAINT)
	K.add(Toy.cut("tunnel2", _gate_shape(1.42, 2.5, 1.1, 2.15), 0.5, 0.1), C.cream, Toy.PAINT, Vector3(0, 0, 1.45))
	K.add(Toy.box(3.9, 0.36, 3.4, 0.12), C.teal, Toy.PAINT, Vector3(0, 2.9, 0))
	K.add(Toy.cut("tunnel3", Toy.rpc_([[-1.7, 0, 0.16], [1.7, 0, 0.16], [0, 1.0, 0.3]], 2), 2.9, 0.12), C.mint, Toy.PAINT, Vector3(0, 3.07, 0))
	K.add(Toy.box(3.0, 2.6, 0.3, 0.08), C.beech, Toy.WOOD, Vector3(0, 1.3, -1.55))
func railway(px: float, r: Callable) -> void:
	var ph: float = r.call() * TAU; _path = PackedVector3Array()
	var x := -46.0
	var pt := func(q: float) -> Vector3:
		var k := bump((q - px) / 13.0)
		var p := M(q, lerpf(11.6 + 0.75 * sin(q * 0.13 + ph), 12.9, k))
		p.y = 0.02 + 1.15 * smoothstep(0.0, 1.0, bump((q - px) / 8.2)); return p
	var prev: Vector3 = pt.call(x); _path.append(prev)
	while x < 42.0:
		var n: Vector3 = pt.call(x + 0.05); x += 0.05
		if n.distance_to(prev) >= STEP: prev = n; _path.append(n)
	var sec := PackedVector2Array(); for q in [[-0.86, 0], [-0.86, 0.22], [-0.81, 0.27], [-0.64, 0.27], [-0.60, 0.07], [-0.38, 0.07], [-0.34, 0.27], [0.34, 0.27], [0.38, 0.07], [0.60, 0.07], [0.64, 0.27], [0.81, 0.27], [0.86, 0.22], [0.86, 0]]: sec.append(Vector2(q[0], q[1]))
	var i := 0
	while i < _path.size() - 1:
		var seg := PackedVector3Array(); for q in range(i, mini(i + 9, _path.size()), 2): seg.append(_path[q])
		i += 8
		if seg.size() < 2: break
		var d := (seg[1] - seg[0]).normalized(); seg[0] += d * 0.03; seg[seg.size() - 1] -= d * 0.03
		K.ground = seg[0].y - 0.35
		K.add(Toy.sweep(seg, sec), Color("#b09a7a").lerp(Color("#bda686"), r.call()), Toy.WOOD)
		K.cast = false                 # the grooves the wheels run in
		for q in [-0.60, 0.38]: K.add(Toy.sweep(seg, PackedVector2Array([Vector2(q, 0.085), Vector2(q + 0.22, 0.085)]), false), "#806347", Toy.WOOD)
		K.cast = true
	# a block tunnel over each end: the train goes in at one and comes out of the other
	for e in 2:
		var a := _path[0] if e == 0 else _path[_path.size() - 1]; var b := _path[5] if e == 0 else _path[_path.size() - 6]
		var d := (b - a).normalized(); var c := a + d * 1.3
		K.stand(c.x, 0.0, c.z, atan2(d.x, d.z)); tunnel(); K.pop()
		take(c.x, c.z, 2.9)
	# sleepers of the bridge: two arched sides, posts with round heads
	var o := PackedVector2Array(); var n2 := 20
	for q in n2 + 1:
		var u := lerpf(-6.2, 6.2, float(q) / n2); o.append(Vector2(u * _sx(), 0.42 + 1.15 * smoothstep(0.0, 1.0, bump(u / 8.2))))
	for q in 13: var a := q / 12.0 * PI; o.append(Vector2(cos(a) * 3.7 * _sx(), -0.25 + sin(a) * 1.05) if q > 0 and q < 12 else Vector2(cos(a) * 3.75 * _sx(), -0.25))
	o.append(Vector2(-6.2 * _sx(), -0.25))
	o.insert(n2 + 1, Vector2(6.2 * _sx(), -0.25))
	var mid := M(px, 12.9)
	var side: Array = Toy.cut("", o, 0.3, 0.08, 1)
	K.ground = -0.6
	for s in [-1, 1]:
		K.add(side, C.teal, Toy.PAINT, mid + Vector3(0, 0, s * 1.06))
		for u in [-5.6, 5.6]:
			K.add(Toy.cyl(0.27, 0.25, 1.15, 0.06, 14), C.cream, Toy.PAINT, mid + Vector3(u * _sx(), 0, s * 1.06)); K.add(Toy.ball(0.31, 14, 8), C.mustard, Toy.PLASTIC, mid + Vector3(u * _sx(), 1.32, s * 1.06))
	# the engine and its cart
	var e = kit(); e.ground = -0.4
	e.add(Toy.box(2.0, 0.24, 0.86, 0.07), C.beech, Toy.WOOD, Vector3(0, 0.36, 0))
	e.add(Toy.cyl(0.38, 0.38, 1.15, 0.1, 18), C.teal, Toy.PLASTIC, Vector3(-0.2, 0.84, 0), Vector3(0, 0, -PI / 2))
	e.add(Toy.cyl(0.24, 0.20, 0.12, 0.04, 14), C.mustard, Toy.PLASTIC, Vector3(0.93, 0.84, 0), Vector3(0, 0, -PI / 2))
	e.add(Toy.box(0.72, 1.05, 0.84, 0.1), C.cream, Toy.PAINT, Vector3(-0.58, 0.98, 0)); e.add(Toy.box(0.95, 0.16, 1.02, 0.07), C.teal, Toy.PAINT, Vector3(-0.58, 1.58, 0))
	e.add(Toy.cyl(0.13, 0.19, 0.5, 0.05, 12), C.mustard, Toy.PAINT, Vector3(0.55, 1.15, 0))
	var c = kit(); c.ground = -0.4
	c.add(Toy.box(1.8, 0.24, 0.86, 0.07), C.beech, Toy.WOOD, Vector3(0, 0.36, 0))
	for s in [-1, 1]: c.add(Toy.box(1.8, 0.42, 0.13, 0.05), C.sage, Toy.PAINT, Vector3(0, 0.66, s * 0.38)); c.add(Toy.box(0.13, 0.42, 0.86, 0.05), C.sage, Toy.PAINT, Vector3(s * 0.84, 0.66, 0))
	c.add(Toy.box(0.55, 0.55, 0.55, 0.08), C.mustard, Toy.PAINT, Vector3(-0.42, 0.8, 0), Vector3(0, 0.3, 0)); c.add(Toy.ball(0.31, 14, 8), C.cream, Toy.PLASTIC, Vector3(0.2, 0.85, 0.02)); c.add(Toy.cyl(0.16, 0.16, 0.6, 0.05, 12), C.teal, Toy.PAINT, Vector3(0.62, 0.55, 0))
	for w in [e, c]:
		for sx in [-0.58, 0.58]:
			for s in [-1, 1]:
				w.add(Toy.cyl(0.28, 0.28, 0.17, 0.05, 16), C.cream, Toy.PAINT, Vector3(sx, 0.28, s * 0.40), Vector3(s * PI / 2, 0, 0)); w.add(Toy.cyl(0.09, 0.07, 0.07, 0.02, 10), C.mustard, Toy.PLASTIC, Vector3(sx, 0.28, s * 0.56), Vector3(s * PI / 2, 0, 0))
		var n := Node3D.new(); _root.add_child(n); w.commit(mat, n); _train.append([n, 0.0 if w == e else 2.35])

func pond(px: float) -> void:
	var c := M(px, 13.3); var o := PackedVector2Array(); var w := PackedVector3Array([Vector3(c.x, 0.05, c.z)]); var uv := PackedVector2Array([Vector2.ZERO]); var nn := PackedVector3Array([Vector3.UP]); var ix := PackedInt32Array()
	var m := 64
	for i in m:
		var a := float(i) / m * TAU; var k := 1.0 + 0.09 * sin(a * 2.0 + 0.7) + 0.05 * sin(a * 3.0 + 2.0)
		var p := Vector2(cos(a) * 5.1 * _sx(), sin(a) * 3.0) * k; o.append(p); w.append(c + Vector3(p.x, 0.05, p.y)); uv.append(Vector2(cos(a), sin(a))); nn.append(Vector3.UP); ix.append_array([0, 1 + i, 1 + (i + 1) % m])
	var path := PackedVector3Array(); for i in range(0, m + 1, 2): path.append(c + Vector3(o[i % m].x, 0, o[i % m].y))
	K.ground = -0.5
	K.add(Toy.sweep(path, Toy.rp([[-0.36, 0], [-0.36, 0.30, 0.22], [0.36, 0.30, 0.22], [0.36, 0]], 2)), C.cream, Toy.PAINT)
	var mi := mesh_node(_floor_mesh(w, nn, uv, ix), shader_mat("water.gdshader", {"detail": png("detail.png"), "mid": to_world(c)}), false, _root); mi.name = "Pond"
	for q in [[3.4, 1.35, 0.42], [2.7, 1.75, 0.32], [-3.7, 0.9, 0.38]]:
		K.add(Toy.cyl(q[2], q[2], 0.07, 0.03, 16), C.sage, Toy.PLASTIC, c + Vector3(q[0], 0.05, q[1]))
	K.add(Toy.ball(0.15, 10, 6), C.cream, Toy.PLASTIC, c + Vector3(3.4, 0.17, 1.35))
	var b = kit(); b.ground = -0.3       # a sailing boat
	var hull: PackedVector2Array = Toy.rpc_([[-0.75, -0.34, 0.2], [0.45, -0.34, 0.3], [0.98, 0, 0.12], [0.45, 0.34, 0.3], [-0.75, 0.34, 0.2]], 4)
	b.add(Toy.cut("hull", hull, 0.36, 0.09), C.beech, Toy.WOOD, Vector3(0, 0.14, 0), Vector3(-PI / 2, 0, 0)); b.add(Toy.cyl(0.05, 0.05, 1.6, 0.01, 8), C.beech, Toy.WOOD, Vector3(0.1, 0.3, 0))
	b.add(Toy.cut("sail", Toy.rpc_([[-0.72, 0, 0.1], [0.02, 0, 0.05], [0.02, 1.25, 0.08]], 3), 0.07, 0.03), C.cream, Toy.FELT, Vector3(0.05, 0.55, 0)); b.add(Toy.cut("jib", Toy.rpc_([[0.1, 0, 0.05], [0.6, 0, 0.08], [0.1, 0.95, 0.08]], 3), 0.07, 0.03), C.mustard, Toy.FELT, Vector3(0.1, 0.55, 0))
	var n := Node3D.new(); _root.add_child(n); b.commit(mat, n); _boats.append([n, c + Vector3(-0.6, 0.05, 1.75), 0.35])
	for i in 7: take(c.x - 5 + i * 1.7, c.z, 3.6)

# ---------- laying it all out ----------
func build_scenery(seed_value: int) -> void:
	if seed_value == _seed: return
	_seed = seed_value
	_fresh()
	if _root: _root.free()
	_root = Node3D.new(); _root.name = "Scenery"; add_child(_root)
	flames.clear(); smokers.clear(); _spin.clear(); _train.clear(); _boats.clear(); _plates.clear(); _taken.clear()
	var r := Kit.rng((seed_value * 2654435761) & 0xFFFFFFFF if seed_value else 7)
	var j := func(a: float) -> float: return (r.call() * 2.0 - 1.0) * a
	K = kit(26.0)
	var px: float = 11.5 + j.call(1.5) if r.call() < 0.6 else -8.0 + j.call(1.5)     # where the pond is
	# the big plate: the lane's own ground, its near edge sweeping round the pond
	var pts := PackedVector2Array(); var ph: float = r.call() * TAU
	var put := func(l: PackedVector2Array, x: float, z: float) -> void: var m := M(x, z); l.append(Vector2(m.x, m.z))
	put.call(pts, -53.0, 7.0)
	var x := -49.0
	while x <= 44.0:
		put.call(pts, x, 14.4 + 0.45 * sin(x * 0.17 + ph) + 3.9 * bump((x - px) / 11.0)); x += 3.0
	for q in [[47.5, 9], [48, -4], [44, -17], [30, -23], [14, -27.5], [0, -30], [-16, -32], [-32, -32.5], [-47, -27], [-54, -12]]: put.call(pts, q[0], q[1])
	plate(Toy.soft(pts, 2), 0.0 - 0.02, TABLE_Y, C.turf, 0.6)
	# the layers behind: a long low step, two broad ones on it, the last at the back left
	var steps := func(xs: Array, back: Array, wob: float, it := 3) -> PackedVector2Array:
		var l := PackedVector2Array(); for q in xs: put.call(l, q[0] + j.call(1.0), q[1] + j.call(wob)); 
		for q in back: put.call(l, q[0], q[1])
		return Toy.soft(l, it)
	plate(steps.call([[-46, -14], [-39, -12.0], [-31, -12.6], [-23, -11.6], [-15, -12.7], [-8, -13.4], [-1, -12.1], [6, -10.8], [14, -10.3], [21, -10.9], [29, -11.4], [36, -12.6], [41, -15]], [[39, -19], [28, -22], [12, -26], [-2, -28.5], [-18, -30.5], [-34, -31], [-46, -26]], 0.35), 1.2, -0.1, C.turf1)
	var gx: float = j.call(2.0)
	plate(steps.call([[-43, -18.0], [-37, -15.6], [-29, -15.2], [-20, -13.6], [-12 + gx, -14.6], [-7 + gx, -19.0]], [[-7 + gx, -26.5], [-18, -29.6], [-34, -30], [-43, -26]], 0.35), 2.5, 1.1, C.turf2)
	plate(steps.call([[0 + gx, -21], [3 + gx, -17.0], [11, -16.4], [20, -17.0], [27, -15.0], [34, -15.8]], [[32, -20.2], [20, -23], [8, -26], [1 + gx, -26]], 0.3), 2.5, 1.1, C.turf2)
	plate(steps.call([[-41, -22], [-35, -19.4], [-27, -19.2], [-19, -20.6], [-13, -23.6]], [[-14, -28.4], [-26, -29.2], [-40, -28.6]], 0.4), 3.5, 2.4, C.turf3)
	railway(px, r)
	pond(px)
	for i in range(0, _path.size(), 3): take(_path[i].x, _path[i].z, 1.05)
	var at := func(rad: float, sc: float, make: Callable, x_: float, z_: float, ry: float) -> void:
		var p := M(x_, z_); sc *= _big(); K.stand(p.x, top_at(p.x, p.z), p.z, ry, sc); make.call(); K.pop(); take(p.x, p.z, rad * _big())
	# the two big pieces at the back, now one way round, now the other
	var swap: bool = r.call() < 0.45
	var big := [[-18.5 + j.call(1.5), -17.2], [13.5 + j.call(1.5), -12.9]]
	var mill: Array = big[1] if swap else big[0]; var fort: Array = big[0] if swap else big[1]
	at.call(3.0, 1.08, windmill, mill[0], mill[1], -0.28)
	var build: Callable = colonnade if (seed_value / 3) % 2 else castle
	at.call(4.0, 0.88, build, fort[0], fort[1], -0.16); for s in [-5.2, 5.2]: var p := M(fort[0] + s, fort[1]); take(p.x, p.z, 3.0)
	# a longer lane has room for both castles
	if _sx() > 1.15: at.call(3.6, 0.8, castle if build == colonnade else colonnade, -3.6 + gx, -16.4, 0.1)
	# mountains on the top step, and hills
	var mx: float = -29.0 + j.call(0.6)
	at.call(2.4, 1.0, func(): peak(2.5, 5.0, Color(C.slate)), mx, -22.0, 0.0)
	at.call(1.8, 1.0, func(): peak(1.8, 3.6, Color(C.fog)), mx + 3.9, -22.6, 0.0)
	at.call(1.5, 1.0, func(): peak(1.5, 2.9, Color(C.slate).lerp(Color(C.sage), 0.3)), mx - 3.6, -21.6, 0.0)
	at.call(3.0, 1.0, func(): hill(3.4, 2.4, Color(C.turf2)), -3.5 + gx, -21.0, 0.0)
	at.call(2.6, 1.0, func(): hill(2.8, 1.7, Color(C.turf1).lerp(Color(C.mint), 0.25)), -40.0, -15.2, 0.0)
	at.call(2.4, 1.0, func(): hill(2.6, 1.8, Color(C.turf2)), 31.0, -17.6, 0.0)
	_camps()
	_plant(r)
	_table_toys(px, r)
	if _cotton: _wool(r)
	K.commit(mat, _root)
	_dist = 0.0
	for i in _path.size(): if _path[i].x < (px - 15.5) * _sx() and _path[i].x < 0 or _path[i].x < -14: _dist = i * STEP

func _camps() -> void:
	for i in 2:
		var s := -1 if i == 0 else 1; var bx: float = (half_len() * (-1.0 if i == 0 else 1.0))
		for sz in [-1, 1]:
			var x := bx - s * 6.2 if sz < 0 else bx - s * 3.4
			var z: float = sz * (edge(x, sz) + 1.75)
			K.stand(x, top_at(x, z), z, -0.25, 0.92 * _big()); banner_toy(teams[i]); K.pop(); take(x, z, 0.8)
	# the enemy's camp behind his tower, near its yard whatever the lane's width
	var red: String = Color(teams[1]).lerp(Color(C.walnut), 0.22).to_html(false)
	var hl := half_len(); var g := _big()
	for q in [[tent_toy.bind(red), 1.6, 1.0, 3.6, -6.4, -0.6], [tent_toy.bind(red), 1.6, 0.86, 1.0, -9.3, -0.3], [tent_toy.bind(red), 1.6, 0.9, 4.8, -1.6, -1.0], [fire_toy, 1.0, 0.9, 2.1, -3.6, 0.0],
			[fence_toy.bind(6, C.walnut), 1.8, 1.0, 7.0, -8.8, 1.2], [fence_toy.bind(5, C.walnut), 1.8, 1.0, 2.2, 2.4, -0.9]]:
		var z: float = q[4] * (1.0 + _dz() * 0.055)
		# the yard's round edge at this height, and as far beyond it as on the one-player lane
		var u: float = z / (_w() + 1.55); var was: float = q[4] / 8.2
		var x: float = hl + _end() * sqrt(maxf(0.0, 1.0 - u * u)) + 8.2 * (1.0 - sqrt(maxf(0.0, 1.0 - was * was))) + q[3] * g
		K.stand(x, top_at(x, z), z, q[5], q[2] * g); q[0].call(); K.pop(); take(x, z, q[1] * g)

# trees in stands of one or two shapes, dark at the back and in the corners, then small things near the lane
func _plant(r: Callable) -> void:
	var kinds := [tree_egg, tree_ball, tree_rings, tree_cone, tree_ply]
	var stands := [[-42, -20, 8, 4.0, 1.35], [-36, -14.0, 7, 3.2, 1.15], [-28.5, -17.2, 6, 2.6, 1.25], [-25.5, -14, 4, 2.0, 0.95], [-11, -17.0, 8, 3.2, 1.3], [-9, -24, 7, 4.0, 1.45], [2.5, -20, 7, 3.4, 1.35], [3.8, -14.6, 6, 2.6, 1.1], [-4, -15.2, 5, 2.4, 1.0],
		[21.5, -15.4, 6, 2.4, 1.15], [14, -20.5, 8, 4.5, 1.35], [27.5, -13.6, 6, 2.4, 1.05], [33, -14.8, 7, 3.0, 1.2], [42, -11, 7, 4.0, 1.25], [43, 3, 7, 4.5, 1.2], [38, 9.5, 5, 3.0, 0.95], [-49, -9, 7, 4.0, 1.2], [-51, 4, 6, 4.0, 1.1], [-46, 12.0, 4, 2.6, 0.9]]
	var tones := [C.teal, C.sage, C.deep, C.olive, C.sage]
	# a longer lane: every few stands one more beside them, so the woods stay as thick
	var more := 0.0; var g := _big()
	for s in stands.duplicate():
		more += 1.6 * (_sx() - 1.0) + 0.02 * _dz()
		if more >= 1.0: more -= 1.0; stands.append([s[0] + 4.2, s[1] - 1.4, s[2], s[3], s[4] * 0.92])
	for s in stands:
		var c := M(s[0] + (r.call() - 0.5) * 2.0, s[1])
		var a := int(r.call() * 5); var b := (a + 1 + int(r.call() * 4)) % 5; var ta := int(r.call() * 5)
		var warm: float = smoothstep(-20.0, 40.0, c.x) * 0.22
		for i in s[2]:
			for t in 14:
				var an: float = r.call() * TAU; var d: float = sqrt(r.call()) * s[3] * g
				var p := Vector2(c.x + cos(an) * d * 1.25, c.z + sin(an) * d * 0.8)
				var sz: float = s[4] * g * lerpf(0.72, 1.12, r.call())
				if not fits(p.x, p.y, 0.88 * sz): continue
				if p.y > 0 and outside(p.x, p.y) < 3.0 * sz: continue
				var col := Color(tones[(ta + (i % 3 == 2 as int) as int) % 5]).lerp(Color(C.olive), warm).lerp(Color(C.mint), r.call() * 0.16)
				K.stand(p.x, top_at(p.x, p.y), p.y, r.call() * TAU, sz); kinds[a if i % 3 else b].call(col); K.pop()
				take(p.x, p.y, 0.86 * sz); break
	# medium and small: bushes, stones, flowers, tufts, in little groups by the kerb and on the edges of the steps
	var clumps := roundi(30 * _sx() * _sx())
	for i in clumps:
		var x := lerpf(-50.0, 44.0, (i + r.call()) / clumps) * _sx()
		var far: bool = r.call() < 0.55; var sd := -1 if far else 1
		var z: float = sd * (_edge_near(x, 1.0, sd) + lerpf(1.6, 3.8 if far else 2.6, r.call()))
		if outside(x, z) < 1.2: continue
		var pick: float = r.call(); var tone := Color(C.sage).lerp(Color(C.olive), r.call() * 0.5)
		if pick < 0.46:                    # a clump of bushes, three sizes
			for q in [[0.0, 0.0, 1.0], [1.5, 0.5, 0.72], [-1.25, 0.75, 0.6]]:
				if not fits(x + q[0], z + q[1], 0.95 * q[2], 0.7): continue
				K.stand(x + q[0], top_at(x, z), z + q[1], r.call() * TAU, q[2]); bush(tone.lerp(Color(C.turf2), 0.35).lerp(Color(C.teal), 0.25 * r.call())); K.pop(); take(x + q[0], z + q[1], 0.8 * q[2])
		elif pick < 0.70:
			if fits(x, z, 1.1, 0.7): K.stand(x, top_at(x, z), z, r.call() * TAU, 0.95); stones_toy(); K.pop(); take(x, z, 1.1)
		elif pick < 0.80 and fits(x, z, 0.8, 0.7):
			for k in 3: K.stand(x + (k - 1) * 0.65, top_at(x, z), z + (k % 2) * 0.45, k * 2.0, 0.85 + 0.35 * r.call()); shroom_toy(C.mustard); K.pop()
			take(x, z, 0.9)
		var fc: String = C.cream if r.call() < 0.6 else C.mustard
		for k in 5:
			var q := Vector2(x, z) + Vector2(r.call() - 0.5, (r.call() - 0.5) * 0.7) * 3.4
			if not fits(q.x, q.y, 0.3, 0.7): continue
			K.stand(q.x, top_at(q.x, q.y), q.y, r.call() * TAU, 1.05 + 0.4 * r.call())
			if k < 3 and pick > 0.4: flower_toy(Color(fc))
			else: tuft_toy(tone.lerp(Color(C.turf2), 0.45)); 
			K.pop(); take(q.x, q.y, 0.25)

func _wool(r: Callable) -> void:
	var tufts := roundi(40 * _sx())
	for i in tufts:
		var x := lerpf(-46.0, 44.0, (i + r.call() * 0.8) / tufts) * _sx(); var row := i % 3
		var z: float = -(_edge_near(x, 1.5, -1) + [2.0, 5.2, 9.5][row] + r.call() * 1.6)
		if outside(x, z) < 1.7: continue
		K.stand(x, top_at(x, z) - 0.25, z, r.call() * 0.6 - 0.3, lerpf(0.8, 1.35, r.call()))
		for q in [[0, 0, 1.25], [1.35, 0.15, 0.95], [-1.4, 0.1, 0.9], [2.5, 0.0, 0.6], [-2.45, 0.05, 0.55], [0.5, -0.5, 1.05]]:
			K.add(Toy.dome(1.0, 0.86, 12, 4), "#e9e8e6", Toy.FELT, Vector3(q[0], 0, q[1]), Vector3.ZERO, Vector3(q[2], q[2], q[2] * 0.8))
		K.pop()

func _table_toys(px: float, r: Callable) -> void:
	var toys := [puzzle_piece, stacker, top_toy, spool, marbles, button_toy, pawns, loose_blocks]
	for i in range(toys.size() - 1, 0, -1): var k := int(r.call() * (i + 1)); var t = toys[i]; toys[i] = toys[k]; toys[k] = t
	toys.erase(puzzle_piece); toys.insert(1, puzzle_piece); toys.erase(loose_blocks); toys.insert(4, loose_blocks)
	var pz := M(-25.0 if px > 0 else 21.0, 21.8 if px > 0 else 21.5)
	var g := _big()
	K.stand(pz.x, TABLE_Y, pz.z, -0.35, 1.15 * g); pencil(); K.pop()
	for i in 7: take(pz.x + (i - 3) * 1.9, pz.z + (i - 3) * 0.7, 1.2)
	var k := 0; var most := toys.size()
	var spots := [[-32, 18.0], [-22, 18.2], [-14.5, 18.6], [-7, 19.0], [0.5, 19.2], [8, 20.4], [16, 20.6], [23, 19.0], [30, 20.0], [12, 25.5], [27, 26]]
	if _dz() > 3.0:                    # a wider lane shows more of the table in front
		most += roundi(_dz() * 0.8); spots.append_array([[-26, 26], [-15, 28], [-5, 26.5], [4, 30], [18, 31], [22, 34.5], [33, 32], [-20, 35], [-9, 36], [8, 38], [28, 40], [38, 27]])
	for q in spots:
		var p := M(q[0] + (r.call() - 0.5) * 2.0, q[1] + 3.6 * bump((q[0] - px) / 11.0) + (r.call() - 0.5) * 1.0)
		if k >= most or not open_at(p.x, p.z, 1.9 * g): continue
		K.stand(p.x, TABLE_Y, p.z, r.call() * TAU, g); toys[k % toys.size()].call(); K.pop(); take(p.x, p.z, 1.9 * g); k += 1
	K.stand(M(-42, -45).x, TABLE_Y, M(-42, -45).z, 0.3); toy_crate(19.0); K.pop()
	K.stand(M(52, -34).x, TABLE_Y, M(52, -34).z, 0.6, 3.4); loose_blocks(); K.pop()
	K.stand(M(6, -47).x, TABLE_Y, M(6, -47).z, 1.0, 3.0); stacker(); K.pop()
