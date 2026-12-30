# The battlefield "Ink Legend" (NOTES.md): the lane is a mountain path along a ridge; at both sides the rock falls away in black, stepped
# wedges into mist, and peaks with brush-stroke pines rise out of it. Three flat tones, ink outlines (inverted hulls), no textures but
# one sheet of brush marks (ink.png, painted by paint_ink.py).
extends "res://godot/battle/lands/land.gd"

const Draw := preload("res://godot/battle/lands/ink/kit.gd")
const Deal := preload("res://godot/battle/lands/ink/deal.gd")
const Plants := preload("res://godot/battle/lands/ink/plants.gd")

# three tones each: in the sun, turned from it, in shade. The number is what a face carries in COLOR.r
const TONES := [
	["#cfcab8", "#80969a", "#15131b"],   # 0 stone (your side)
	["#d6caae", "#a2977f", "#17131a"],   # 1 ochre stone (the enemy's)
	["#71898a", "#33454b", "#12151c"],   # 2 pine
	["#bd9f72", "#6e5638", "#19141a"],   # 3 wood
	["#ece1c8", "#a9a290", "#2b2830"],   # 4 cream cloth, rope
	["#d3a95d", "#94703a", "#2a2018"],   # 5 ochre cloth, straw
	["#3d6fd6", "#27488c", "#131a33"],   # 6 your cloth
	["#cc4538", "#87291f", "#2a0f10"],   # 7 the enemy's
	["#4b4a55", "#2a2932", "#121118"],   # 8 iron, bark
	["#e6dcc3", "#a7b3ae", "#474e55"],   # 9 the far peaks
	["#c3bfae", "#6f8587", "#15131b"],   # 10 stone below, a little deeper
	["#bb9a5c", "#755a34", "#1f1714"],   # 11 a tree turned ochre
	["#eceee2", "#bccbc6", "#5c7377"],   # 12 falling water (ink.gdshader makes it run)
	["#e6dcbf", "#a99b7c", "#2f2923"],   # 13 old bone
	["#96a282", "#53665a", "#161d1c"],   # 14 moss, bamboo
]
const MIST := "#e3dfcf"
const INK := Draw.INK
const GROUND := {"paper": "#dac494", "paper2": "#c7af7f", "verge": "#a8a591", "verge2": "#8e9287"}

var _mat: ShaderMaterial        # everything that stands, with its outline
var _far: ShaderMaterial        # the far peaks: a thinner one
var _leaf: ShaderMaterial       # pines: the outline is a mesh of its own
var _hull: ShaderMaterial
var _hull_far: ShaderMaterial
var _road_mat: ShaderMaterial
var _strokes: ShaderMaterial
var _grass_mat: ShaderMaterial
var _wing_mat: ShaderMaterial
var _mats_all: Array = []
var _made: Array = []          # everything build_scenery made
var _thick := false

static func _c(hex: String) -> Vector3:
	var c := Color(hex).srgb_to_linear(); return Vector3(c.r, c.g, c.b)

# ---------- light ----------
func style_world(env: Environment, sun: DirectionalLight3D) -> void:
	env.background_color = Color(MIST)
	env.ambient_light_color = Color("#fff3df"); env.ambient_light_energy = 0.62
	env.tonemap_mode = Environment.TONE_MAPPER_LINEAR; env.tonemap_exposure = 1.0
	env.fog_enabled = false
	env.ssao_enabled = false
	env.glow_intensity = 0.4; env.glow_bloom = 0.0; env.glow_hdr_threshold = 1.05
	env.adjustment_saturation = 1.06; env.adjustment_contrast = 1.0
	sun.light_color = Color("#fff0d6"); sun.light_energy = 1.35
	sun.shadow_opacity = 0.75; sun.shadow_blur = 0.6
	sun.directional_shadow_max_distance = 125.0
	sun.look_at_from_position(Vector3(-11, 11, 2.2), Vector3.ZERO)

# Outlines need smooth edges: the viewport's, so it goes back when this field leaves. The menu's battle and a real one can share a
# window for a moment: the last field to leave it puts its smoothing back.
static var _smooth := {}       # viewport id -> [fields in it, the smoothing it had]
var _vp: Viewport

func _smooths() -> bool: return view != null
func _enter_tree() -> void:
	if not _smooths(): return
	_vp = get_viewport()
	var had: Array = _smooth.get_or_add(_vp.get_instance_id(), [0, _vp.msaa_3d])
	had[0] += 1
	if _vp.msaa_3d == Viewport.MSAA_DISABLED: _vp.msaa_3d = Viewport.MSAA_2X

func _exit_tree() -> void:
	if not is_instance_valid(_vp): return
	var had: Array = _smooth[_vp.get_instance_id()]
	had[0] -= 1
	if had[0] == 0: _vp.msaa_3d = had[1]; _smooth.erase(_vp.get_instance_id())
	_vp = null


func style_fog(env: Environment, thick: bool) -> void:
	_thick = thick
	env.fog_enabled = thick
	if thick:
		env.fog_light_color = Color("#d2d4cb"); env.fog_depth_begin = 56.0; env.fog_depth_end = 118.0; env.fog_depth_curve = 0.85
	_tell()

# the Scorched Ground twist: a charred strip with embers in its cracks across the middle of the lane. half: metres of lane each
# way from the middle, 0 for none
var _scorch: MeshInstance3D
func set_scorch(half: float) -> void:
	if _scorch: _scorch.queue_free(); _scorch = null
	if half <= 0: return
	var pm := PlaneMesh.new(); pm.size = Vector2(half * 2 * L.SX, (half_wide() + 0.9) * 2)
	var m := shader_mat("scorch.gdshader", {"tex": png("ink.png"), "size": pm.size}); m.render_priority = -7   # over the marks attacks leave (battle_scars.gd), so its edges always show
	_scorch = mesh_node(pm, m); _scorch.name = "Scorched"; _scorch.position.y = 0.014

# the base's floor: stone the grey-blue of the cliffs, the wild ground a dull ink wash
func court(m: ShaderMaterial) -> void:
	m.set_shader_parameter("tone", Vector3(1.06, 1.01, 0.93)); m.set_shader_parameter("wild_tone", Vector3(0.92, 0.80, 0.84))

# the minimap's picture from above: the shaders lay the gorge under a dark mist there (ink_inc.gdshaderinc), so the pale path stands out
func map_light(env: Environment) -> void:
	env.background_color = Color("#6d8886")
	env.tonemap_mode = Environment.TONE_MAPPER_LINEAR; env.tonemap_exposure = 1.0
func map_parts() -> Array:
	return super().filter(func(n): return not (n.name.begins_with("Leaves") or n.name.begins_with("Birds")))

func set_calm(on: bool) -> void:
	super(on)
	_tell()
	for n in _made: if is_instance_valid(n) and n.name.begins_with("Leaves"): n.visible = not on

# what every shader here has to know: where the lane's middle is in the world, how much longer and wider than solo's it is, how far off
# an outline still swells, the Thick Fog's mist, and calm effects
func _tell() -> void:
	var far: float = view.camera.far_out if view and view.camera else 1.0
	for m in _mats_all:
		m.set_shader_parameter("place", Vector4(mid(), _more(), _wider(), 90.0 * lerpf(1.0, maxf(1.0, far), 0.6)))
		m.set_shader_parameter("mist_lift", 3.0 if _thick else 0.0)
		m.set_shader_parameter("drop", Vector4(way.gap, half_len(), L.FORK, way.full))
		m.set_shader_parameter("lanes", Vector2(way.lanes, 2.0 * half_wide() / way.lanes))
		m.set_shader_parameter("still", 1.0 if calm else 0.0)

func _more() -> float: return half_len() - L.TOWER_X[1]
func _wider() -> float: return half_wide() - L.LANE_HALF * L.SZ
# a place along solo's lane, on this one: stretched between the towers, moved out beyond them
func _at(x: float) -> float: return x * half_len() / L.TOWER_X[1] if absf(x) < L.TOWER_X[1] else x + signf(x) * _more()

func _mats() -> void:
	if _mat: return
	var pal := PackedVector3Array(); pal.resize(48)
	for i in TONES.size():
		for j in 3: pal[i * 3 + j] = _c(TONES[i][j])
	var base := {"tex": png("ink.png"), "mist_col": _c(MIST), "mist_deep": _c("#b4beb6")}
	_hull = shader_mat("hull.gdshader", base)
	_hull_far = shader_mat("hull.gdshader", base); _hull_far.set_shader_parameter("thick", 0.0013)
	_mat = shader_mat("ink.gdshader", base); _mat.set_shader_parameter("pal", pal)
	_leaf = _mat.duplicate(); _far = _mat.duplicate()
	_mat.next_pass = _hull; _far.next_pass = _hull_far
	_road_mat = shader_mat("road.gdshader", base)
	for k in GROUND: _road_mat.set_shader_parameter(k, _c(GROUND[k]))
	_strokes = shader_mat("stroke.gdshader", base); _strokes.render_priority = -10
	_grass_mat = shader_mat("grass.gdshader", base)
	_wing_mat = shader_mat("leaf.gdshader")
	_mats_all = [_mat, _leaf, _far, _hull, _hull_far, _road_mat, _strokes, _grass_mat, _wing_mat]
	_tell()

# for what a battle's own rule puts on the lane (outpost_view.gd): drawn as all that stands here, in both sides' cloth
func ink_mat() -> ShaderMaterial: _mats(); return _mat

func _cloth() -> void:     # both sides' cloth, whatever the team colours are now
	var pal: PackedVector3Array = _mat.get_shader_parameter("pal")
	for i in 2:
		var c := Color(teams[i]); var h := c.h
		for j in 3:
			var q := Color.from_hsv(h, minf(1.0, c.s * [1.0, 1.05, 0.9][j]), c.v * [0.98, 0.62, 0.2][j]).srgb_to_linear()
			pal[(6 + i) * 3 + j] = Vector3(q.r, q.g, q.b)
	for m in [_mat, _leaf]: m.set_shader_parameter("pal", pal)

# ---------- the sections and the ridge's outline ----------
# deal.gd says which sections lie where. brink(): how far the rock reaches from the lane's middle, rim(): how far the path does. The
# rock never ends inside the ground units walk on; the path may, a little: there they walk on the ledge
var _d := {}                          # what was dealt
var _d_for := []
var _prof := {}                       # side -> its edge: [x, out, ledge] one after the other
var _xs := PackedFloat32Array()       # the ridge's stations along x
static var _vn: Array = []
static func _noise1(k: int, x: float, f: float) -> float:
	while _vn.size() <= k:
		var n := FastNoiseLite.new(); n.noise_type = FastNoiseLite.TYPE_SIMPLEX; n.fractal_type = FastNoiseLite.FRACTAL_NONE; n.seed = 131 + _vn.size() * 17; n.frequency = 1.0
		_vn.append(n)
	return _vn[k].get_noise_1d(x * f) * 0.5 + 0.5

var _dealt_seed := 1
var ground := -1                      # which stop of the run this is (enemy.ground): battle_view.gd sets it
func _deal() -> void:
	var key := [_dealt_seed, ground, half_len(), half_wide(), way.lanes, way.gap, Deal.force.hash()]
	if key == _d_for: return
	_d_for = key
	var bands: int = way.lanes if way.gap else maxi(1, roundi(half_wide() / 7.5))
	_d = Deal.deal(_dealt_seed, ground, half_len(), half_wide(), bands)
	_prof.clear(); _xs.clear()
	var at := {}
	for side in [-1, 1]:
		var f := PackedFloat32Array()
		for q in _d.prof[side]: f.append_array(q); at[snappedf(q[0], 0.01)] = true
		_prof[side] = f
	var end := 86.0 + _more(); var r := Kit.rng(83); var x := -end
	while x < end: at[snappedf(x, 0.01)] = true; x += lerpf(0.8, 1.9, r.call())
	var xs := at.keys(); xs.sort()
	for q in xs: if _xs.is_empty() or q - _xs[-1] > 0.22: _xs.append(q)

# [how far out the rock reaches, how much of that is ledge]
func _shape(x: float, side: int) -> Vector2:
	_deal()
	var f: PackedFloat32Array = _prof[side]; var a := 0; var b := f.size() / 3 - 1
	if x <= f[0]: return Vector2(f[1], f[2])
	if x >= f[b * 3]: return Vector2(f[b * 3 + 1], f[b * 3 + 2])
	while b - a > 1:
		var m := (a + b) / 2
		if f[m * 3] <= x: a = m
		else: b = m
	var u := (x - f[a * 3]) / (f[b * 3] - f[a * 3])
	return Vector2(lerpf(f[a * 3 + 1], f[b * 3 + 1], u), lerpf(f[a * 3 + 2], f[b * 3 + 2], u))

# the walking ground's edge, on both sides of the towers too: round the base, the camp, and on along the ridge, ever narrower
func _core(x: float) -> float:
	var hl := half_len(); var ax := absf(x); var e := half_wide() + 0.75
	if ax <= hl: return e + apart(x)
	var want := 6.6
	var turn := 5.0 + 0.85 * _wider()          # a wide lane narrows over a longer stretch
	var stop := 45.0 + _more()
	if x < 0 and base_box.has_area(): want = base_box.size.y / 2.0 + 2.6; stop = -base_box.position.x + 5.0; if want > e: turn = 3.8   # a row of bases is wider than the lane, and starts there
	elif x > 0: stop = hl + 10.0 + turn
	e = lerpf(e, want, smoothstep(hl, hl + turn, ax))
	return lerpf(e, 4.0, smoothstep(stop, stop + 9.0, ax))

# the whole side also sways, slowly, so the lane is wider here and narrower there. Not where the banners and towers stand
func _sway(x: float, side: int) -> float:
	var ax := absf(x) - half_len()
	return 4.2 * smoothstep(0.35, 0.8, _noise1(15 + maxi(side, 0), x + _d.sway, 0.035)) * smoothstep(-1.5, -8.0, ax)

func brink(x: float, side: int) -> float:
	var q := _shape(x, side); var k := 0 if side < 0 else 1
	return _core(x) + _sway(x, side) + maxf(0.0, q.x + 0.5 * (_noise1(k, x, 0.55) - 0.5) + 0.3 * (_noise1(2 + k, x, 1.3) - 0.5)) * lerpf(1.0, 0.75, smoothstep(0.0, 8.0, absf(x) - half_len()))

func rim(x: float, side: int) -> float:
	var q := _shape(x, side); var k := 4 if side < 0 else 5
	var ledge := maxf(0.25, q.y * (0.75 + 0.5 * _noise1(k, x, 0.4)) + 0.4 * (_noise1(k + 2, x, 0.9) - 0.5))
	return maxf(brink(x, side) - ledge, _core(x) - (1.7 if absf(x) < half_len() else 0.8))

# ---------- two lanes, or more ----------
# A split lane has two to four (battle_lane.gd Way), with a gap k between lanes k and k + 1: seam(), its middle at x; hole(), how far the drop reaches
# from there on that side, 0 where the lanes are still one; lip(), where the path begins behind it. Like brink() and rim(), but the lane
# is outside them. apart(): how far the outer lanes have moved out
func apart(x: float) -> float: return way.out(x + mid())
func seam(k: int, x: float) -> float: return way.seam(k, x + mid())

func hole(x: float, side: int, k := 0) -> float:
	var a: float = way.gap * way.open(x + mid()); if a <= 0.0: return 0.0
	_deal()
	var i := 17 + maxi(side, 0); var u: float = x + _d.sway + k * 41.0
	var bite := 1.1 * smoothstep(0.35, 0.85, _noise1(i, u, 0.22)) + 0.5 * _noise1(i + 2, u, 0.9)      # the edge wanders, but never in over the ground units walk on
	return maxf(0.0, a + 0.3 * smoothstep(0.0, 0.8, a) - bite * minf(1.0, way.gap / 4.0) * smoothstep(0.2, 2.0, a))

func lip(x: float, side: int, k := 0) -> float:
	var h := hole(x, side, k)
	return h + (0.3 + 0.55 * _noise1(21 + maxi(side, 0), x + _d.sway + k * 41.0, 0.5)) * smoothstep(0.0, 0.6, h)

# which lane the point z of the lane as it lay before it was split is on, and how far that lane has moved at x
func _lane_at(z: float) -> int: return way.lane(z / L.SZ)
func _moved(x: float, k: int) -> float: return way.side(k) * apart(x)

# moves what a path section drew out to its lane
func _part(B: Draw.Brush, ink: int, paving: Array, stones: int, k: int) -> void:
	for i in range(ink, B.v.size()): B.v[i].z += _moved(B.v[i].x, k)
	for i in range(stones, paving.size()): paving[i][0].y += _moved(paving[i][0].x, k)

# lone spires in the drop, their tops well below the path
func _depths(K: Draw.Ink, g: int) -> void:
	var x: float = -half_len() + way.full - 1.0 + K.rnd(0.0, 7.0)
	while x < half_len() - way.full + 3.0:
		var room := hole(x, -1, g) + hole(x, 1, g)
		if room > 4.0:
			for k in 1 + int(K.r.call() * 2.6):
				var p := Vector3(x + K.rnd(-1.8, 1.8), -K.rnd(1.6, 4.4), seam(g, x) + (hole(x, 1, g) - hole(x, -1, g)) / 2.0 + K.rnd(-0.18, 0.18) * room)
				K.shard(p, K.rnd(0.5, 1.0), 16.0 + p.y, Draw.PEAK if K.r.call() < 0.5 else Draw.SPIRE, {"n": 6, "tilt": Vector2(K.rnd(-0.35, 0.05), K.rnd(-0.1, 0.25)), "pal": 0 if k == 0 else 10})
		x += K.rnd(5.0, 11.0)

# how far the floor reaches, side -1 the far edge, 1 the near one
func edge(x: float, side: int) -> float: return brink(x, side)

# ---------- the path ----------
func _build_ground() -> void:
	if bare: super(); return
	_mats()
	road = mesh_node(null, _road_mat); road.name = "Road"
	_build_road()
	var pm := PlaneMesh.new(); pm.size = Vector2(520, 420)
	var fm := shader_mat("floor.gdshader", {"tex": png("ink.png"), "mist_col": _c(MIST), "mist_deep": _c("#b4beb6")}); _mats_all.append(fm)
	var fl := mesh_node(pm, fm); fl.name = "Mist"; fl.position.y = -15.0

func _lane_changed() -> void: _tell(); _build_road()

func _build_road() -> void:
	if road == null: return
	_deal()
	var v := PackedVector3Array(); var n := PackedVector3Array(); var uv := PackedVector2Array(); var ind := PackedInt32Array()
	if way.gap:      # each lane from one edge to the other: the rock's, or its edge at a gap
		var last: int = way.lanes - 1
		for x in _xs:
			var pa := rim(x, -1); var pb := rim(x, 1)
			for k in way.lanes:
				# the lane's edge and its path's, on the far side and on the near one; how open the gap there is; and how deep in the path a point is while it's shut
				var e := [-brink(x, -1), -pa, pb, brink(x, 1)]; var h := [9.0, 9.0]
				if k > 0: var m := seam(k - 1, x); h[0] = hole(x, 1, k - 1); e[0] = m + h[0]; e[1] = m + lip(x, 1, k - 1)
				if k < last: var m := seam(k, x); h[1] = hole(x, -1, k); e[3] = m - h[1]; e[2] = m - lip(x, -1, k)
				var deep := func(z: float) -> float: return maxf(0.0, minf(z + pa, pb - z))
				var c: float = (e[1] + e[2]) / 2.0; var w := smoothstep(0.0, 0.5, minf(h[0], h[1]))
				for q in [[e[0], e[0] - e[1] if k == 0 else lerpf(deep.call(e[0]), e[0] - e[1], smoothstep(0.0, 0.3, h[0]))], [e[1], 0.0 if k == 0 else lerpf(deep.call(e[1]), 0.0, smoothstep(0.0, 0.3, h[0]))],
						[c, lerpf(deep.call(c), (e[2] - e[1]) / 2.0, w)],
						[e[2], 0.0 if k == last else lerpf(deep.call(e[2]), 0.0, smoothstep(0.0, 0.3, h[1]))], [e[3], e[2] - e[3] if k == last else lerpf(deep.call(e[3]), e[2] - e[3], smoothstep(0.0, 0.3, h[1]))]]:
					v.append(Vector3(x, 0, q[0])); n.append(Vector3.UP); uv.append(Vector2(0, q[1]))
		var row: int = way.lanes * 5
		for i in _xs.size() - 1:
			for j in row:
				if j % 5 == 4: continue
				var a := i * row + j; var b := a + row
				ind.append_array([a, b, a + 1, b, b + 1, a + 1])
		road.mesh = _floor_mesh(v, n, uv, ind)
		return
	for x in _xs:
		var a := brink(x, -1); var b := brink(x, 1); var pa := rim(x, -1); var pb := rim(x, 1)
		for q in [[-a, pa - a], [-pa, 0.0], [-pa * 0.5, pa * 0.5], [0.0, minf(pa, pb)], [pb * 0.5, pb * 0.5], [pb, 0.0], [b, pb - b]]:
			v.append(Vector3(x, 0, q[0])); n.append(Vector3.UP); uv.append(Vector2(0, q[1]))
	for i in _xs.size() - 1:
		for j in 6:
			var a := i * 7 + j; var b := a + 7
			ind.append_array([a, b, a + 1, b, b + 1, a + 1])
	road.mesh = _floor_mesh(v, n, uv, ind)

func set_base_box(r: Rect2) -> void:
	base_box = r; _seed = -1
	_build_road()

func _keep(n: Node, name_: String) -> Node:
	n.name = name_; _made.append(n); return n

# ---------- laying out a battle's scenery ----------
var _laid := []
func build_scenery(seed_value: int) -> void:
	var place := [ground, way.lanes, way.gap, whose, bases, clearing]
	if seed_value == _seed and place == _laid: return
	_laid = place
	_seed = seed_value; _dealt_seed = seed_value
	for n in _made: if is_instance_valid(n): n.queue_free()
	_made.clear(); flames.clear(); smokers.clear()
	_mats(); _tell(); _cloth()
	_build_road()
	var r := Kit.rng((seed_value * 40503 + 977) & 0xFFFFFFFF)
	var K := Draw.Ink.new(r)          # casts shadows
	var F := Draw.Ink.new(r)          # the far peaks: no shadows, thin lines
	var B := Draw.Brush.new(r)        # ink on the path
	var plants := []; var fires := []; var paving := []
	for layer in ["path", "far", "near", "gorge", "back"]:
		for p in _d[layer]: _section(p, K, F, B, plants, fires, paving)
	_section({"layer": "camp", "id": _d.camp, "x0": half_len() + 2.0, "x1": half_len() + 15.0, "mir": false, "seed": int(r.call() * 0x7FFFFFFF)}, K, F, B, plants, fires, paving)
	K.at = Transform3D.IDENTITY; F.at = K.at; B.at = Transform2D.IDENTITY; K.r = r; F.r = r; B.r = r
	_marks_on_path(B, r, paving)
	for side in [-1, 1]:
		_cliffs(K, func(x): return side * brink(x, side), side, 10 + maxi(side, 0))
		for k in way.lanes - 1: _cliffs(K, func(x): return seam(k, x) + side * hole(x, side, k), -side, 17 + maxi(side, 0), minf(0.4, way.gap * 0.1), func(x): return hole(x, side, k) < 0.05)
	for k in way.lanes - 1: _depths(K, k)
	_ranks(F)
	_banners(K)
	_fires(fires, r)
	_keep(mesh_node(K.mesh(), _mat, true), "Rock")
	_keep(mesh_node(F.mesh(), _far), "Peaks")
	_plant(plants)
	_grasses(r)
	_air(r)

# one section, built where it was dealt, with dice of its own: it comes out the same whatever its neighbours are
func _section(p: Dictionary, K: Draw.Ink, F: Draw.Ink, B: Draw.Brush, plants: Array, fires: Array, paving: Array) -> void:
	var s := Draw.Site.new(); var r := Kit.rng(p.seed)
	s.K = K; s.F = F; s.B = B; s.r = r; K.r = r; F.r = r; B.r = r; s.field = self; s.plants = plants; s.fires = fires; s.paving = paving
	s.long = p.x1 - p.x0; s.hw = half_wide() + way.wide
	s.far = not p.layer in ["near", "gorge"] and p.layer != "path" and p.layer != "camp"; s.side = -1 if s.far else 1
	# x along the lane, z away from it
	var on := 1.0 if not p.mir else -1.0
	var out := -1.0 if s.far else 1.0
	s.t = Transform3D(Basis(Vector3(on, 0, 0), Vector3.UP, Vector3(0, 0, out)), Vector3(p.x0 if on > 0 else p.x1, 0, 0))
	K.at = s.t; F.at = s.t
	if p.layer == "path":
		s.hw = (p.y1 - p.y0) / 2.0; var fl := -1.0 if p.flip else 1.0
		B.at = Transform2D(Vector2(on, 0), Vector2(0, fl), Vector2(p.x0 if on > 0 else p.x1, (p.y0 + p.y1) / 2.0))
	else: B.at = Transform2D(Vector2(on, 0), Vector2(0, out), Vector2(s.t.origin.x, 0))
	if p.layer == "gorge": Deal.Near.gorge(p.id, s); return
	var ink := B.v.size(); var stones := paving.size()
	{"far": Deal.Far, "near": Deal.Near, "back": Deal.Back, "path": Deal.Path, "mark": Deal.Marks, "camp": Deal.Camps}[p.layer].build(p.id, s)
	if p.layer == "path" and way.gap: _part(B, ink, paving, stones, _lane_at((p.y0 + p.y1) / 2.0))

func _fires(at: Array, r: Callable) -> void:
	var lights := Node3D.new(); _keep(lights, "Flames"); add_child(lights)
	if at.is_empty(): return
	var flame := Tower.ink_flame()
	for p in at:
		var f := Node3D.new(); f.position = p + Vector3(0, 0.12, 0); lights.add_child(f)
		for j in 3:
			var c := MeshInstance3D.new(); c.mesh = flame[0]; c.material_override = flame[1]; c.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			c.position = Vector3((j - 1) * 0.15, 0.35, (j % 2) * 0.1); c.scale = Vector3.ONE * (1.0 if j == 1 else 0.7); f.add_child(c)
		flames.append(f); smokers.append({"pos": p + Vector3(0, 1.0, 0), "t": r.call()})

func _banners(K: Draw.Ink) -> void:
	for i in 2:
		var sx := -1 if i == 0 else 1; var bx: float = sx * half_len() - sx * 3.4
		Draw.banner(K, Vector3(bx, 0, -rim(bx, -1) - 0.1), 6 + i, -sx, 5.0)
		Draw.banner(K, Vector3(bx, 0, rim(bx, 1) + 0.15), 6 + i, -sx, 4.2)

# ---------- the ridge's walls ----------
# line: x -> z, a wall's edge; side: which way it looks (-1 from the camera, 1 toward it); bays: the noise that shapes it; spread: how far its steps come out; shut: x -> is there no
# wall here
func _cliffs(K: Draw.Ink, line: Callable, side: int, bays: int, spread := 1.0, shut := Callable()) -> void:
	var rows := []
	for i in _xs.size():
		var x := _xs[i]; var z: float = side * line.call(x)
		# down from here the wall steps out from the edge, square to it where the edge runs across the lane
		var i0 := maxi(i - 1, 0); var i1 := mini(i + 1, _xs.size() - 1)
		var slope: float = side * (line.call(_xs[i1]) - line.call(_xs[i0])) / (_xs[i1] - _xs[i0])
		var sx := -clampf(slope, -1.6, 1.6) / sqrt(1.0 + slope * slope)
		var bay := _noise1(bays, x, 0.35)
		var o1 := K.rnd(0.16, 0.4); var y2 := -K.rnd(1.7, 3.6); var led := (0.35 + 2.0 * bay * bay) * K.rnd(0.7, 1.2) * spread; var y4 := y2 - K.rnd(2.4, 4.4)
		var row := [Vector3(x, 0, side * z)]
		for q in [[-K.rnd(0.22, 0.42), o1, 0.1], [y2, o1 + K.rnd(0.1, 0.45), 0.25], [y2 - 0.25, o1 + 0.4 * spread + led, 0.25], [y4, o1 + 0.8 * spread + led, 0.35], [y4 - 0.3, o1 + 1.3 * spread + led * 1.7, 0.35], [-16.0, o1 + 3.0 * spread + led * 1.7, 0.0]]:
			row.append(Vector3(x + sx * minf(q[1], 1.2) + K.rnd(-q[2], q[2]), q[0], side * (z + q[1])))
		rows.append(row)
	var up := Vector3(0, 0.8, side * 0.6); var outw := Vector3(0, 0, side)
	var ds := [up, outw, outw, up, outw, up, outw]
	for i in rows.size() - 1:
		if shut.is_valid() and shut.call(_xs[i]) and shut.call(_xs[i + 1]): continue
		for k in 6:
			var ps := [rows[i][k], rows[i + 1][k], rows[i + 1][k + 1], rows[i][k + 1]]
			K.quad(ps, Vector3(0, 0.6, side), 0 if k < 3 else 10, [ds[k], ds[k], ds[k + 1], ds[k + 1]], 1.0 if k == 0 else 0.45, 1.5 if k == 0 else 1.0)

# paler and paler peaks behind everything
func _ranks(K: Draw.Ink) -> void:
	for row in [[-29.0, 13, 5.0, -2.0], [-42.0, 12, 8.0, 3.0], [-62.0, 10, 12.0, 9.0]]:
		var many := roundi(row[1] * (1.0 + _more() / 80.0))
		for k in many:
			var x := lerpf(-78.0 - _more(), 84.0 + _more(), (k + K.rnd(0.1, 0.9)) / many); var h: float = row[3] + K.rnd(-3.5, 3.0)
			K.shard(Vector3(x, h, row[0] - _wider() - way.wide + K.rnd(-3, 3)), row[2] * K.rnd(0.55, 1.1), 17.0 + h, Draw.PEAK, {"n": 6, "pal": 9, "tilt": Vector2(K.rnd(-0.3, 0), 0), "lean": Vector3(K.rnd(-0.15, 0.1), 0, 0), "line": 0.35})

# ---------- ink on the path ----------
func _marks_on_path(B: Draw.Brush, r: Callable, paving: Array) -> void:
	var hl := half_len(); var hw := half_wide()
	# long dry washes that run with the path
	var longer := hl / L.TOWER_X[1]; var wider := hw / (L.LANE_HALF * L.SZ); var washes := roundi(15 * longer * wider)
	for i in washes:
		var x0 := lerpf(-hl - 4, hl - 8, (i + r.call()) / washes); var z := lerpf(-hw - 1.0, hw + 1.0, r.call()); var ln := B.rnd(9, 18); var p := []
		if way.lanes < 3 and absf(z) < hw * 0.35: z += signf(z) * hw * 0.4
		var on := _lane_at(z)
		if way.lanes > 2: var m := (2.0 * on + 1.0 - way.lanes) / way.lanes * hw; z = m + (z - m) * 0.7      # clear of the gaps
		for k in 9: p.append(Vector2(x0 + ln * k / 8.0, z + sin(k * 0.5 + i) * 0.35 + _moved(x0 + ln * k / 8.0, on)))
		B.stroke(p, B.rnd(0.45, 1.0), Draw.ink(0.13, "#7d6c55"), 0.45, 0.3, 0.5)
	# the edge: a broken line pressed hard and let go, on both sides
	for side in [-1, 1]:
		var x := -78.0 - _more()
		while x < 78.0 + _more():
			var ln := B.rnd(3.5, 11.0); var p := []; var n := int(ln / 0.55)
			for k in n + 1:
				var xx := x + ln * k / n
				p.append(Vector2(xx, side * (rim(xx, side) + 0.10 * sin(xx * 2.3) + 0.12 * (_noise1(6, xx, 1.4) - 0.5))))
			B.stroke(p, B.rnd(0.10, 0.27), Draw.ink(1.0), B.rnd(0.10, 0.28), B.rnd(0.15, 0.5))
			if r.call() < 0.45:       # a second, thinner pass beside it
				var q := p.slice(n / 4, n - 1).map(func(a): return a + Vector2(0, -side * B.rnd(0.28, 0.36)))
				B.stroke(q, 0.05, Draw.ink(0.7), 0.2)
			x += ln + B.rnd(0.3, 2.2)
	# and along each gap between lanes, on both sides of it: in ink, and in the colour of the player whose lane that is
	for g in way.lanes - 1:
		for side in [-1, 1]:
			var edge_at := func(xx: float, inner: float) -> Vector2: return Vector2(xx, seam(g, xx) + side * (lip(xx, side, g) + inner - 0.10 * sin(xx * 2.3) - 0.12 * (_noise1(6, xx, 1.4) - 0.5)))
			var x := -half_len() + L.FORK
			while x < half_len() - L.FORK:
				var ln := B.rnd(3.5, 11.0); var p := []; var n := int(ln / 0.55)
				for k in n + 1:
					var xx := x + ln * k / n
					if hole(xx, side, g) > 0.05: p.append(edge_at.call(xx, 0.0))
				B.stroke(p, B.rnd(0.10, 0.24), Draw.ink(1.0), B.rnd(0.10, 0.28), B.rnd(0.15, 0.5))
				x += ln + B.rnd(0.3, 1.6)
			if whose.is_empty(): continue
			x = -half_len() + L.FORK
			while x < half_len() - L.FORK:
				var ln := B.rnd(6.0, 12.0); var p := []; var n := int(ln / 0.55)
				for k in n + 1:
					var xx := x + ln * k / n
					if hole(xx, side, g) > 0.05: p.append(edge_at.call(xx, 0.42))
				B.stroke(p, B.rnd(0.26, 0.34), Draw.ink(0.95, whose[g if side < 0 else g + 1]), 0.12, 0.25)
				x += ln + B.rnd(0.2, 0.6)
	_slabs(B, r, paving)
	# the ground round your base is raked: lines that follow its walls, let go at the corners and the gate
	if base_box.has_area():
		var c := base_box.get_center(); var h := base_box.size / 2.0
		for ring in [[1.15, 0.085, 1.0], [1.55, 0.04, 0.8], [1.9, 0.035, 0.7], [2.25, 0.03, 0.6]]:
			var g: float = ring[0]; var loop := []
			for k in 73:
				var a := 0.42 + k / 72.0 * (TAU - 0.84); var u := Vector2(cos(a), sin(a))      # open toward the tower
				var q := Vector2(signf(u.x) * pow(absf(u.x), 0.36) * (h.x + g + 0.35), signf(u.y) * pow(absf(u.y), 0.36) * (h.y + g))
				loop.append(c + q)
			var at := 0
			while at < 70:
				var n := 9 + int(r.call() * 17)
				B.stroke(loop.slice(at, mini(at + n, 73)), ring[1] * B.rnd(0.8, 1.5), Draw.ink(ring[2]), 0.12 if ring[1] > 0.05 else 0.0, B.rnd(0.2, 0.6))
				at += n + int(r.call() * 3)
	# co-op: a line round each player's base in their colour, yours the heaviest
	for b in bases:
		var c: Vector2 = b.box.get_center() - Vector2(mid(), 0); var h: Vector2 = b.box.size / 2.0
		for i in 4:
			var u := Vector2.RIGHT.rotated(i * PI / 2.0); var w := u.orthogonal(); var far := absf(u.x) * h.x + absf(u.y) * h.y + 0.3; var long := absf(w.x) * h.x + absf(w.y) * h.y + 0.34
			for ink in [false, true]:
				var p := []
				for k in 19: var s := (k / 9.0 - 1.0) * long; p.append(c + u * (far + (0.24 if ink else 0.0) + 0.03 * sin(k * 1.7 + i)) + w * s)
				if ink: B.stroke(p, 0.05, Draw.ink(0.9), 0.1)
				else: B.stroke(p, 0.36 if b.yours else 0.27, Draw.ink(1.0, b.col), 0.04, 0.2)
	# each tower stands in a ring drawn with one sweep of a wide brush
	for x in [-half_len(), half_len()]:
		var a0 := B.rnd(0, TAU)
		for ring in [[4.0, 0.26, 1.0, 0.22, 5.9], [4.72, 0.05, 0.8, 0.0, 4.6], [3.3, 0.035, 0.6, 0.0, 5.7]]:
			var p := []; var n := 60; a0 += 1.1
			for k in n + 1:
				var a: float = a0 + ring[4] * k / n
				p.append(Vector2(x, 0) + Vector2(cos(a), sin(a)) * ring[0] * (1.0 + 0.018 * sin(a * 3.0) - 0.03 * k / n))
			B.stroke(p, ring[1], Draw.ink(ring[2]), ring[3], 0.18, 0.25)
		for k in 22:     # joints between the ring's stones
			var a := k / 22.0 * TAU + B.rnd(-0.05, 0.05); var u := Vector2(cos(a), sin(a)); var c0 := Vector2(x, 0)
			B.stroke([c0 + u * 2.5, c0 + u * 3.3], 0.03, Draw.ink(0.45), 0.0, 0.5)
	var m := mesh_node(B.mesh(), _strokes)
	m.position.y = 0.012
	_keep(m, "InkMarks")

# paving that shows here and there: a jittered lattice, drawn only in patches at the sides and near the towers
func _slabs(B: Draw.Brush, r: Callable, paving: Array) -> void:
	var hl := half_len(); var hw := half_wide(); var sx := 2.05; var sz := 1.45
	var seed_x: float = r.call() * 50.0
	# laid in rows like bricks: a row's stones share their sides, two rows share a wavy joint
	var corner := func(i: int, j: int, up: int) -> Vector2:
		var x := (i + 0.5 * (j & 1) + (_noise1(7, i * 3.7 + j * 11.3 + seed_x, 1.0) - 0.5) * 0.8 + (_noise1(8, i * 5.1 + j * 7.9 + up * 3.3, 1.0) - 0.5) * 0.3) * sx
		return Vector2(x, (j + up + (_noise1(9, x * 0.4 + (j + up) * 5.3, 1.0) - 0.5) * 0.7) * sz)
	var nx := int((hl + 14) / sx); var nz := int((12.0 + _wider() + way.wide) / sz) + 1
	for i in range(-nx, nx):
		for j in range(-nz, nz):
			# is any paving near? The stone's corners are worth finding only then
			var c0 := Vector2((i + 0.5 * (j & 1) + 0.5) * sx, (j + 0.5) * sz); var near := absf(absf(c0.x) - hl) < 11.0
			if not near: for q2 in paving: if c0.distance_squared_to(q2[0]) < (q2[1] + 2.0) * (q2[1] + 2.0): near = true; break
			if not near: continue
			var q := [corner.call(i, j, 0), corner.call(i + 1, j, 0), corner.call(i + 1, j, 1), corner.call(i, j, 1)]
			var m: Vector2 = (q[0] + q[1] + q[2] + q[3]) / 4.0
			var sd := -1 if m.y < 0 else 1
			var inside := rim(m.x, sd) - absf(m.y)
			for g in way.lanes - 1:
				var off := m.y - seam(g, m.x); var s2 := -1 if off < 0.0 else 1
				if hole(m.x, s2, g) > 0.0: inside = minf(inside, absf(off) - lip(m.x, s2, g))
			if inside < 0.95: continue
			var at_tower := maxf(0.0, 1.0 - absf(absf(m.x) - hl) / 9.0)
			if Vector2(absf(m.x) - hl, m.y).length() < 5.3: continue
			if base_box.has_area() and base_box.grow(3.2).has_point(m): continue
			var thick := 0.55 * at_tower
			for q2 in paving:
				var far: float = m.distance_to(q2[0]) / q2[1]
				if far < 1.0: thick = maxf(thick, q2[2] * (1.0 - far * far * 0.75))
			if thick < 0.02 or _noise1(9, i * 5.3 + j * 13.1 + seed_x, 1.0) * 0.6 + r.call() * 0.4 > thick + 0.12: continue
			# shrink it, cut its corners
			var p := []
			for k in 4:
				var a: Vector2 = q[k].lerp(m, 0.09); var b: Vector2 = q[(k + 1) % 4].lerp(m, 0.09)
				p.append(a.lerp(b, B.rnd(0.10, 0.2))); p.append(a.lerp(b, 0.5) + (a.lerp(b, 0.5) - m) * B.rnd(-0.05, 0.05)); p.append(a.lerp(b, B.rnd(0.80, 0.9)))
			B.fill(p, Draw.ink(0.55, "#e0cfa6" if r.call() < 0.6 else "#bfae87"))
			var k0 := int(r.call() * 12); var loop := []
			for k in 13: loop.append(p[(k + k0) % 12])
			B.stroke(loop, 0.026, Draw.ink(0.6, Draw.BROWN), 0.0, 0.5, 0.5)
			# the side away from the sun, pressed harder (its lower right)
			var low := []
			for k in 12:
				var u: Vector2 = p[k] - m
				if u.x * 0.8 + u.y * 0.55 > 0.25: low.append([atan2(u.y, u.x), p[k]])
			low.sort_custom(func(a, b): return a[0] < b[0])
			if low.size() > 2: B.stroke(low.map(func(a): return a[1]), B.rnd(0.04, 0.075), Draw.ink(0.8, Draw.BROWN), 0.0, 0.5)
			if r.call() < 0.28:
				var h: Vector2 = m + Vector2(B.rnd(-0.1, 0.35), B.rnd(-0.1, 0.1))
				for k in 3: B.stroke([h + Vector2(k * 0.13, 0.0), h + Vector2(k * 0.13 - 0.12, B.rnd(0.22, 0.36))], 0.02, Draw.ink(0.5, Draw.BROWN), 0.0, 0.3)

# ---------- plants ----------
# every kind is made once and drawn many times (plants.gd): what is seen of it, and what its outline and its shadow need
static var _grown := {}
var clearing := 0.0                   # with The Outpost: how far to each side of the lane's middle nothing grows on the far edge, where its lookout stands (battle_view.gd)
func _plant(list: Array) -> void:
	var by := {}
	for p in list:
		if absf(p[1].origin.x) < clearing and p[1].origin.z < 0.0 and p[1].origin.z > -half_wide() - 9.0: continue
		var kind: String = p[0]
		# here and there one has turned ochre, more of them toward the enemy
		if Plants.KINDS[kind].get("turns", false) and _noise1(14, p[1].origin.x * 0.31 + p[1].origin.z * 0.17 + _seed % 1000, 1.0) < 0.17 + 0.004 * p[1].origin.x: kind += "+"
		by.get_or_add(kind, []).append(p[1])
	for k in by:
		if not _grown.has(k): _grown[k] = Plants.grow(k.trim_suffix("+"), k.ends_with("+"))
		_keep(scatter(_grown[k][0], _leaf, by[k], false), "Plants")
		_keep(scatter(_grown[k][1], _hull, by[k], true), "PlantInk")

func _grasses(r: Callable) -> void:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var g := Kit.rng(9)
	for k in 7:
		var a: float = lerpf(-1.0, 1.0, k / 6.0) + (g.call() - 0.5) * 0.3; var h: float = 0.55 + 0.5 * g.call() - 0.2 * absf(a); var z: float = (g.call() - 0.5) * 0.3
		var b := Vector3(a * 0.12, 0, z); var t := Vector3(a * 0.62, h, z + 0.1); var m := b.lerp(t, 0.5) + Vector3(-a * 0.08, h * 0.12, 0)
		for q in [b + Vector3(-0.045, 0, 0), m + Vector3(-0.04, 0, 0), b + Vector3(0.045, 0, 0), m + Vector3(-0.04, 0, 0), m + Vector3(0.04, 0, 0), b + Vector3(0.045, 0, 0), m + Vector3(-0.04, 0, 0), t, m + Vector3(0.04, 0, 0)]:
			st.set_color(Color.WHITE); st.add_vertex(q)
	var xf := []; var cols := []
	for i in roundi(260 * (1.0 + _more() / 52.0)):
		var x := lerpf(-52.0 - _more(), 52.0 + _more(), r.call()); var sd := -1 if r.call() < 0.5 else 1
		if _noise1(12 + maxi(sd, 0), x, 0.16) < 0.46: continue
		var a := rim(x, sd); var b := brink(x, sd)
		var z: float = sd * lerpf(a + 0.1, maxf(b - 0.15, a + 0.1), r.call()); var s := lerpf(0.55, 1.15, r.call())
		if absf(x) < half_len() and absf(z) < half_wide() + apart(x) + 0.7: continue
		xf.append(Transform3D(Basis.from_euler(Vector3(0, (r.call() - 0.5) * 1.6, 0)).scaled(Vector3.ONE * s), Vector3(x, 0, z)))
		cols.append(Color(INK if r.call() < 0.72 else "#8f7446"))
	for i in 60 * (way.lanes - 1):      # and on the edges of the gaps
		var at := i % maxi(1, way.lanes - 1); var x := lerpf(-half_len(), half_len(), r.call()); var sd := -1 if r.call() < 0.5 else 1
		if hole(x, sd, at) < 1.0 or _noise1(12 + maxi(sd, 0), x, 0.2) < 0.45: continue
		xf.append(Transform3D(Basis.from_euler(Vector3(0, (r.call() - 0.5) * 1.6, 0)).scaled(Vector3.ONE * lerpf(0.4, 0.7, r.call())), Vector3(x, 0, seam(at, x) + sd * lerpf(hole(x, sd, at) + 0.12, lip(x, sd, at), r.call()))))
		cols.append(Color(INK if r.call() < 0.72 else "#8f7446"))
	_keep(scatter(st.commit(), _grass_mat, xf, false, cols), "Grass")

# birds over the gorge and a few leaves on the wind
func _air(r: Callable) -> void:
	for kind in 2:
		var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
		if kind == 0:
			for q in [Vector3(-0.17, 0, 0), Vector3(0, 0, -0.08), Vector3(0.17, 0, 0), Vector3(-0.17, 0, 0), Vector3(0.17, 0, 0), Vector3(0, 0, 0.08)]: st.add_vertex(q)
		else:
			for s in [-1, 1]:
				for q in [Vector3(0, 0, -0.16), Vector3(s * 0.55, 0, -0.20), Vector3(0, 0, 0.18), Vector3(s * 0.55, 0, -0.20), Vector3(s * 1.15, 0, 0.10), Vector3(s * 0.45, 0, 0.02)]: st.add_vertex(q)
			for q in [Vector3(-0.07, 0, 0.1), Vector3(0, 0, -0.42), Vector3(0.07, 0, 0.1), Vector3(-0.13, 0, 0.45), Vector3(0, 0, 0.0), Vector3(0.13, 0, 0.45)]: st.add_vertex(q)
		var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.use_custom_data = true; mm.mesh = st.commit(); mm.instance_count = [18, 8][kind]
		for i in mm.instance_count:
			var p := Vector3(_at(lerpf(-40, 30, r.call())), 3.0, -_wider() + lerpf(-22, -9, r.call()) if r.call() < 0.7 else _wider() + lerpf(12, 18, r.call()))
			if kind == 1: p = [Vector3(_at(-14), 4.0, -24 - _wider()), Vector3(_at(16), 4.0, -23 - _wider()), Vector3(_at(-6), -4.0, 21 + _wider())][i / 4] + Vector3(i % 4 * 1.5, i % 3 * 0.6, 0)
			mm.set_instance_transform(i, Transform3D(Basis(), p))
			mm.set_instance_color(i, Color(["#b8812f", "#8f5a2a", "#c9a24a"][i % 3] if kind == 0 else INK))
			mm.set_instance_custom_data(i, Color(r.call() if kind == 0 else (i / 4) * 0.31 + (i % 4) * 0.02, lerpf(0.8, 1.3, r.call()) if kind == 0 else 1.0, lerpf(0.8, 1.3, r.call()) * (1.0 if kind == 0 else 0.75), kind))
		var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.material_override = _wing_mat; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.custom_aabb = AABB(Vector3(-110, -20, -80), Vector3(220, 40, 160)); add_child(mi); mi.visible = kind == 1 or not calm
		_keep(mi, ["Leaves", "Birds"][kind])
