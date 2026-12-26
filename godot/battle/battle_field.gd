# The battlefield: grass, the worn stone road, a ring of set stones and a stone keep at each end, and hand-painted
# scenery around the lane (camps, landmarks, woods), laid out again for every battle from the enemy's seed.
# Looks only: units walk through nothing.
extends Node3D

const GD := preload("res://godot/sim/game_data.gd")
const Kit := preload("res://godot/battle/battle_kit.gd")
const L := preload("res://godot/battle/battle_lane.gd")
const GROUND_SHADER := preload("res://godot/battle/shaders/ground.gdshader")
const ROAD_SHADER := preload("res://godot/battle/shaders/road.gdshader")
const SCORCH_SHADER := preload("res://godot/battle/shaders/scorch.gdshader")
const CHASM_SHADER := preload("res://godot/battle/shaders/chasm.gdshader")
const PLAZA_SHADER := preload("res://godot/battle/shaders/plaza.gdshader")
const FLOOR_DIR := "res://godot/battle/textures/floor/"   # painted by tools/paint_floor.py
const PLAZA_SIZE := 9.6       # world units across plaza.png
const BLOB := preload("res://godot/battle/textures/blob.png")
const BM := preload("res://godot/battle_ui/building_models.gd")
const Tower := preload("res://godot/battle/battle_tower.gd")

# the art style page's palette
const P := {
	"steel": "#b9c1c9", "steelD": "#7f8994", "gold": "#e3b24f", "leather": "#7c5233", "leatherD": "#5a3b25", "wood": "#a5713f",
	"woodD": "#6a4428", "stone": "#bdb09a", "stoneD": "#8f8372", "dark": "#3a3340", "ink": "#231c26", "grass": "#7db24b",
	"dirt": "#c99a63", "leaf": "#4f9a45", "leaf2": "#72b14c", "bark": "#6e4a2e", "rock": "#9b968d", "cream": "#f1e6cf",
	"hay": "#d8b85a", "moss": "#6f9a45", "water": "#5aa6c9", "bone": "#efe6d2", "sand": "#d9c08a", "leafD": "#3f7f3a",
	"birch": "#ece6d6", "berry": "#c8473b", "ember": "#ff7a2a", "cap": "#c8473b", "yard": "#b9aa8f",
}
const FLAGS := ["#e0c35a", "#c95f9b", "#4fa3a0"]
const FLOWERS := ["#f3dd6f", "#f6f1e4", "#e58fb1", "#9fb7ef"]

var towers: Array = []        # one battle_tower.gd a side
var _tower_art := ""
var flames: Array = []        # [Node3D] campfire flames (animated by the view)
var smokers: Array = []       # [{pos, t}] campfires that smoke
var lane_half := L.LANE_HALF
var foe_x: float = L.TOWER_X[1]   # where the enemy's tower stands: further off on co-op's longer lane
var _yard: MeshInstance3D         # the ring of stones round it
var road: MeshInstance3D
var _grass: MeshInstance3D
var _scenery: MeshInstance3D
var _lights: Node3D
var _prop_shadows: MultiMeshInstance3D
var _seed := -1
var teams := [L.TEAMS[0].main, L.TEAMS[1].main]
var base_box := Rect2()       # the player's base (x, z), kept clear of scenery; empty: none

var bare := false             # only the ground: no towers, camps or scenery (the unit stage)

var _flame_mats: Array = []
var _flame_mesh: Mesh

func _ready() -> void:
	if bare:
		_build_ground()
		return
	_flame_mesh = Kit.cone(0.28, 0.9, 6)
	for c in ["#ff9a3c", "#ffe07a"]:
		var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.albedo_color = Color(c)
		_flame_mats.append(m)
	_build_ground()
	for i in 2: towers.append(_build_tower(i))
	refresh_art()
	var gs := get_node_or_null("/root/GameSettings")
	if gs and gs.has_signal("changed"): gs.changed.connect(func(sec): if sec == "debug": refresh_art())

# ---------- the ground, the road and the yards ----------
func _build_ground() -> void:
	if bare:
		road = MeshInstance3D.new(); road.name = "Road"; add_child(road)
		road.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_build_road()
		return
	var g := MeshInstance3D.new(); g.name = "Grass"; _grass = g
	var pm := PlaneMesh.new(); pm.size = Vector2(260, 200); pm.subdivide_width = 4; pm.subdivide_depth = 4
	g.mesh = pm
	var gm := ShaderMaterial.new(); gm.shader = GROUND_SHADER
	gm.set_shader_parameter("tex", Kit.paint_tex(P.grass, "grass"))
	gm.set_shader_parameter("noise", _noise_tex())
	gm.set_shader_parameter("tex_scale", 0.0)
	g.material_override = gm
	g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(g)
	road = MeshInstance3D.new(); road.name = "Road"; add_child(road)
	road.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_build_road()
	# the ring of set stones round each tower
	var pz := ShaderMaterial.new(); pz.shader = PLAZA_SHADER
	pz.set_shader_parameter("tex", load(FLOOR_DIR + "plaza.png"))
	pz.set_shader_parameter("mask", load(FLOOR_DIR + "mask.png"))
	pz.set_shader_parameter("noise", _noise_tex())
	pz.render_priority = -9
	var q := PlaneMesh.new(); q.size = Vector2(PLAZA_SIZE, PLAZA_SIZE)
	for x in L.TOWER_X:
		var y := MeshInstance3D.new(); y.name = "Yard"
		y.mesh = q; y.material_override = pz
		y.position = Vector3(x, 0.018, 0)
		y.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(y)
		_yard = y

# The lane's edge wanders (Evan, 2026-12-21: "make the edges of the lane look a little less straight"): only ever outward,
# so the ground units walk on (lat up to lane_half) is always road. edge(x, side): how far from the lane's middle the
# floor reaches there, side -1 the far edge, 1 the near one. The two sides wander on their own.
var _wander: Array = []
func edge(x: float, side: int) -> float:
	if _wander.is_empty():
		for i in 4:
			var n := FastNoiseLite.new(); n.noise_type = FastNoiseLite.TYPE_SIMPLEX; n.fractal_type = FastNoiseLite.FRACTAL_NONE
			n.seed = [5, 23, 41, 67][i]; n.frequency = 0.045 if i < 2 else 0.14
			_wander.append(n)
	var k := 0 if side < 0 else 1
	var slow: float = _wander[k].get_noise_1d(x) * 0.5 + 0.5       # long bays and bulges
	var fast: float = _wander[2 + k].get_noise_1d(x) * 0.5 + 0.5   # smaller bites on top
	var out := 3.0 * smoothstep(0.18, 0.85, slow) + 1.1 * (fast - 0.35)
	var e := lane_half * L.SZ + 0.75 + maxf(0.0, out)
	# past the towers, where nobody walks, the road narrows to an uneven end
	var past := smoothstep(0.8, 6.0, _beyond(x))
	return e * (1.0 - past * (0.30 + 0.35 * fast))

func _beyond(x: float) -> float: return maxf(L.TOWER_X[0] - x, x - foe_x)     # how far past the nearer tower

# a flat strip under the lane. Its shader (road.gdshader) lays the painting by world position and fades it raggedly into
# the grass, so it only needs to know how far each point is from the strip's sides (UV.x) and ends (UV.y). It runs on a
# little past both towers, to meet the base's plot. Beside it lie a few worn patches where the road has spread.
const SKIRT := 1.1
# the same at a place in the world: lands/land.gd has a frame of its own
func reach(x: float, side: int) -> float: return edge(x, side)
const PAINTINGS := ["flagstone", "dirt", "tufts", "mask"]     # what the road's shader reads, in FLOOR_DIR
func _build_road() -> void:
	if bare:       # a plain piece of it, nowhere near its edges
		var up := PackedVector3Array([Vector3.UP, Vector3.UP, Vector3.UP, Vector3.UP])
		var far := Vector2(9, 9)
		road.mesh = _floor_mesh(PackedVector3Array([Vector3(-30, 0, -20), Vector3(30, 0, -20), Vector3(-30, 0, 20), Vector3(30, 0, 20)]), up, PackedVector2Array([far, far, far, far]), PackedInt32Array([0, 1, 2, 1, 3, 2]))
		_paint_road()
		return
	var a0: float = L.TOWER_X[0] - 6.2; var a1: float = foe_x + 6.2
	var verts := PackedVector3Array(); var nors := PackedVector3Array(); var uvs := PackedVector2Array(); var ind := PackedInt32Array()
	var cols := roundi(132 * _longer())
	for i in cols + 1:
		var x := lerpf(a0, a1, float(i) / cols)
		var a := edge(x, -1) + SKIRT; var b := edge(x, 1) + SKIRT
		for v in [[-a, 0.0], [-a + 3.0, 3.0], [b - 3.0, 3.0], [b, 0.0]]:
			verts.append(Vector3(x, 0, v[0])); nors.append(Vector3.UP); uvs.append(Vector2(v[1], minf(x - a0, a1 - x)))
	for i in cols:
		for j in 3:
			var a := i * 4 + j; var b := a + 4
			ind.append_array([a, b, a + 1, b, b + 1, a + 1])   # clockwise from above: Godot's front
	var r := Kit.rng(29)
	var worn := roundi(14 * _longer())
	for i in worn:
		var x: float = lerpf(-25.0, foe_x - 1.75, (i + r.call() * 0.8) / worn)
		var sd := -1 if r.call() < 0.5 else 1
		var c := Vector2(x, sd * (edge(x, sd) + lerpf(0.9, 2.6, r.call())))
		var rx: float = lerpf(1.5, 2.8, r.call()); var rz: float = rx * lerpf(0.55, 0.8, r.call())
		var o := verts.size()
		verts.append(Vector3(c.x, 0, c.y)); nors.append(Vector3.UP); uvs.append(Vector2(rz, 9))
		for k in 14:
			var q := c + Vector2(cos(k / 14.0 * TAU) * rx, sin(k / 14.0 * TAU) * rz) * lerpf(0.8, 1.15, r.call())
			verts.append(Vector3(q.x, 0, q.y)); nors.append(Vector3.UP); uvs.append(Vector2(0, 9))
			ind.append_array([o, o + 1 + k, o + 1 + (k + 1) % 14])
	road.mesh = _floor_mesh(verts, nors, uvs, ind)
	_paint_road()

func _paint_road() -> void:
	if road.material_override == null:
		var rm := ShaderMaterial.new(); rm.shader = ROAD_SHADER
		rm.set_shader_parameter("stone", load(FLOOR_DIR + "flagstone.png"))
		rm.set_shader_parameter("dirt", load(FLOOR_DIR + "dirt.png"))
		rm.set_shader_parameter("tufts", load(FLOOR_DIR + "tufts.png"))
		rm.set_shader_parameter("mask", load(FLOOR_DIR + "mask.png"))
		rm.set_shader_parameter("noise", _noise_tex())
		rm.render_priority = -10
		road.material_override = rm
	(road.material_override as ShaderMaterial).set_shader_parameter("walk", Vector2((foe_x - L.TOWER_X[0]) / 2.0, lane_half * L.SZ + 0.45))
	_place_floor(road.material_override)
	road.position.y = 0.012

# the floor's painting (floor.gdshaderinc) is as long as solo's lane: on a longer one its middle comes again, in whole repeats of
# the paving's pattern, so the enemy's burnt end is still at the enemy's tower
const PAVING := 20.48
func _place_floor(m: ShaderMaterial) -> void:
	m.set_shader_parameter("foe_x", foe_x)
	m.set_shader_parameter("again", ceilf((foe_x - L.TOWER_X[1] - 3.0) / PAVING) if foe_x > L.TOWER_X[1] + 3.0 else 0.0)

# how much longer this lane is than solo's
func _longer() -> float: return (foe_x - L.TOWER_X[0]) / (L.TOWER_X[1] - L.TOWER_X[0])

static func _floor_mesh(verts: PackedVector3Array, nors: PackedVector3Array, uvs: PackedVector2Array, ind: PackedInt32Array) -> ArrayMesh:
	var arr := []; arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = verts; arr[Mesh.ARRAY_NORMAL] = nors; arr[Mesh.ARRAY_TEX_UV] = uvs; arr[Mesh.ARRAY_INDEX] = ind
	var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	return m

static var _noise: Texture2D
func _noise_tex() -> Texture2D:
	if _noise == null:
		var fn := FastNoiseLite.new(); fn.frequency = 0.012; fn.fractal_octaves = 3; fn.seed = 11
		_noise = ImageTexture.create_from_image(fn.get_seamless_image(256, 256))
	return _noise

# the Scorched Ground twist: a charred strip with embers in its cracks across the middle of the lane. half: metres of lane each
# way from the middle, 0 for none
var _scorch: MeshInstance3D
func set_scorch(half: float) -> void:
	if _scorch: _scorch.queue_free(); _scorch = null
	if half <= 0: return
	_scorch = MeshInstance3D.new(); _scorch.name = "Scorched"
	var pm := PlaneMesh.new(); pm.size = Vector2(half * 2 * L.SX, (lane_half * L.SZ + 0.9) * 2)
	_scorch.mesh = pm
	var m := ShaderMaterial.new(); m.shader = SCORCH_SHADER
	m.set_shader_parameter("noise", _noise_tex())
	m.render_priority = -7      # over the marks attacks leave (battle_scars.gd), so its edges always show
	_scorch.material_override = m
	_scorch.position = Vector3((L.TOWER_X[0] + foe_x) / 2.0, 0.03, 0)
	_scorch.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_scorch)

# a split lane (Sim.stripAt): a chasm between every two of its n strips, from yard to yard. cols: whose strip is whose, as a rim in their
# colour; empty for nobody's
var way := L.Way.new()     # where the lanes lie: a Split Lane battle has two, with a gap between them that the field itself is built round
func set_way(w: L.Way) -> void: way = w
var _chasms: Array = []
func set_chasm(n: int, cols := []) -> void:
	for c in _chasms: c.queue_free()
	_chasms = []
	for k in range(1, n):
		var half := (foe_x - L.TOWER_X[0]) / 2.0 - 4.2
		var wide := float(GD.COOP_CFG.chasmHalf) * L.SZ
		var c := MeshInstance3D.new(); c.name = "Chasm%d" % k
		var pm := PlaneMesh.new(); pm.size = Vector2(half * 2, wide * 2 + 2.6)
		c.mesh = pm
		var m := ShaderMaterial.new(); m.shader = CHASM_SHADER
		m.set_shader_parameter("noise", _noise_tex())
		m.set_shader_parameter("size", Vector2(half, wide))
		m.set_shader_parameter("seed", k * 0.37)
		if cols.size() == n:
			m.set_shader_parameter("far_col", cols[k - 1]); m.set_shader_parameter("near_col", cols[k])
		var look := chasm_look()
		for x in look: m.set_shader_parameter(x, look[x])
		m.render_priority = -6      # over the marks attacks leave and scorched ground, under every shadow
		c.material_override = m
		c.position = Vector3((L.TOWER_X[0] + foe_x) / 2.0, 0.04, (2.0 * k / n - 1.0) * lane_half * L.SZ)
		c.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(c)
		_chasms.append(c)

# how it looks here: colours and numbers of chasm.gdshader
func chasm_look() -> Dictionary: return {}

# what the minimap's picture from above shows of the field (battle_ui/map_pictures.gd): all of it but the towers and the flames
func map_parts() -> Array:
	return get_children().filter(func(n): return not n in towers and n != _lights and not n.is_queued_for_deletion())

# where the player's base will stand (the build grid comes from the base screen): a patch of trodden earth with a
# soft edge, so the build view frames something even before the base is drawn
var _plot: MeshInstance3D
func place_base(r: Rect2) -> void: set_base_box(r)      # r is in the world
func set_base_box(r: Rect2) -> void:
	base_box = r
	_seed = -1
	if _plot: _plot.queue_free(); _plot = null
	if not r.has_area(): return
	var verts := PackedVector3Array(); var nors := PackedVector3Array(); var uvs := PackedVector2Array(); var ind := PackedInt32Array()
	var n := 28
	var c := r.get_center()
	verts.append(Vector3(c.x, 0, c.y)); nors.append(Vector3.UP); uvs.append(Vector2(9, 9))
	for i in n:
		var a := float(i) / n * TAU
		var d := Vector2(cos(a), sin(a))
		# a rounded square: the box's edge in this direction, then a skirt for the ragged rim
		var k := 1.0 / maxf(absf(d.x) / (r.size.x / 2), absf(d.y) / (r.size.y / 2))
		var spread := 1.9 + 1.5 * (0.5 + 0.5 * sin(a * 3.0 + 0.7) * cos(a * 5.0 + 1.9))   # its rim wanders like the road's
		for p in [[k + 0.2, spread - 0.2], [k + spread, 0.0]]:
			var q: Vector2 = c + d * p[0]
			verts.append(Vector3(q.x, 0, q.y)); nors.append(Vector3.UP); uvs.append(Vector2(p[1], 9))
	for i in n:
		var a := 1 + i * 2; var b := 1 + ((i + 1) % n) * 2
		ind.append_array([0, a, b, a, a + 1, b, b, a + 1, b + 1])
	_plot = MeshInstance3D.new(); _plot.name = "BasePlot"; _plot.mesh = _floor_mesh(verts, nors, uvs, ind)
	_plot.material_override = road.material_override
	_plot.position.y = 0.011
	_plot.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_plot)

# co-op's lane is wider and longer: a bigger road, the enemy's tower further off, and the scenery laid out again
func set_lane(lh: float, x1: float) -> void:
	if is_equal_approx(lh, lane_half) and is_equal_approx(x1, foe_x): return
	lane_half = lh; foe_x = x1
	_build_road()
	_grass.position.x = (x1 - L.TOWER_X[1]) / 2.0
	_yard.position.x = x1
	_place_floor(_yard.material_override)
	towers[1].position.x = x1
	_seed = -1

# the enemy's tower alone, on a bare field (the unit stage's sieges)
func add_enemy_tower() -> void:
	if towers.size(): return
	_flame_mesh = Kit.cone(0.28, 0.9, 6)
	for c in ["#ff9a3c", "#ffe07a"]:
		var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.albedo_color = Color(c)
		_flame_mats.append(m)
	towers = [null, _build_tower(1)]

# ---------- the towers ----------
func _build_tower(i: int) -> Node3D:
	var T: Dictionary = L.TEAMS[i].duplicate()
	T.main = teams[i]
	var tw := Tower.new(i, T, _flame_mesh, _flame_mats)
	add_child(tw)
	return tw

# the art set (Settings > Debug, or --art=). Cheap to call again
func refresh_art() -> void:
	if BM.art() == _tower_art: return
	_tower_art = BM.art()
	for tw in towers:
		if tw: tw.refresh()

# the two sides' cloth (standard or colourblind-safe) on the towers, the camps and the banners
func set_teams(cols: Array) -> void:
	if cols == teams: return
	teams = cols.duplicate()
	for tw in towers:
		if tw: tw.T.main = teams[tw.i]; tw.refresh()
	if _seed >= 0:
		var s := _seed
		_seed = -1
		build_scenery(s)

# the keep: a tapering stone keep on a plinth, buttresses, a gatehouse with torches, glowing arrow
# slits, a corbelled parapet with merlons, a shingled roof in the team colour, team banners and a cradle for the crystal.
# Returns the torch positions.
func tower(K, T: Dictionary) -> Array:
	var around := func(n: int, rad: float, y: float, make: Callable, a0: float = 0.0):
		for i in n:
			var a := a0 + float(i) / n * TAU
			K.push(Vector3(sin(a) * rad, y, cos(a) * rad), Vector3(0, a, 0)); make.call(); K.pop()
	K.add(Kit.cyl(2.2, 2.38, 0.45, 14), P.stoneD, "cobble", Vector3(0, 0.22, 0), Vector3.ZERO, Vector3.ONE, Vector2(5, 1))
	K.add(Kit.cyl(1.92, 2.04, 0.62, 16), P.stone, "stone", Vector3(0, 0.76, 0), Vector3.ZERO, Vector3.ONE, Vector2(6, 0.6))
	K.add(Kit.cyl(1.4, 1.62, 3.5, 16), P.stone, "stone", Vector3(0, 2.8, 0), Vector3.ZERO, Vector3.ONE, Vector2(6, 2.4))
	K.add(Kit.cyl(1.64, 1.66, 0.24, 16), T.trim, "wood", Vector3(0, 1.2, 0), Vector3.ZERO, Vector3.ONE, Vector2(6, 0.3))
	K.add(Kit.torus(1.47, 0.06), P.gold, "metal", Vector3(0, 3.55, 0))
	for a in [0.8, 2.35, 3.93, 5.48]:
		K.push(Vector3(sin(a) * 1.5, 0, cos(a) * 1.5), Vector3(0, a, 0))
		K.add(Kit.box(0.5, 2.8, 0.8), P.stoneD, "stone", Vector3(0, 1.3, 0.22), Vector3(-0.15, 0, 0), Vector3.ONE, Vector2(1, 2))
		K.add(Kit.box(0.46, 0.34, 0.5), P.stone, "stone", Vector3(0, 2.72, 0.02), Vector3(-0.6, 0, 0))
		K.pop()
	# the gatehouse, at the front (+z)
	var torches := []
	K.push(Vector3(0, 0, 1.55))
	K.add(Kit.box(1.6, 2.3, 0.9), P.stone, "stone", Vector3(0, 1.15, 0), Vector3.ZERO, Vector3.ONE, Vector2(1.5, 2))
	K.add(Kit.cyl(0.8, 0.8, 0.9, 12), P.stone, "stone", Vector3(0, 2.3, 0), Vector3(PI / 2, 0, 0), Vector3.ONE, Vector2(2, 1))
	K.add(Kit.box(0.3, 0.38, 0.2), P.stoneD, "stone", Vector3(0, 2.98, 0.42))
	K.add(Kit.box(0.9, 1.15, 0.1), P.woodD, "wood", Vector3(0, 1.02, 0.45))
	K.add(Kit.cyl(0.45, 0.45, 0.1, 12), P.woodD, "wood", Vector3(0, 1.6, 0.45), Vector3(PI / 2, 0, 0))
	K.add(Kit.torus(0.55, 0.09, 12), P.stoneD, "stone", Vector3(0, 1.6, 0.47), Vector3(PI / 2, 0, 0), Vector3(1, 1, 1))
	for y in [0.75, 1.3]: K.add(Kit.box(0.92, 0.07, 0.04), P.ink, "metal", Vector3(0, y, 0.51))
	K.add(Kit.torus(0.07, 0.02, 8), P.gold, "metal", Vector3(0.22, 1.05, 0.53), Vector3(PI / 2, 0, 0))
	K.add(Kit.box(1.2, 0.22, 0.32), P.stoneD, "stone", Vector3(0, 0.34, 0.6))
	K.add(Kit.box(1.3, 0.2, 0.32), P.stoneD, "stone", Vector3(0, 0.12, 0.88))
	for sx in [-1, 1]:
		K.add(Kit.box(0.07, 0.07, 0.28), P.ink, "metal", Vector3(sx * 0.98, 1.55, 0.55))
		K.seg(Vector3(sx * 0.98, 1.45, 0.66), Vector3(sx * 1.02, 1.85, 0.72), 0.05, P.wood, "wood", 5)
		torches.append(Vector3(0, 0, 1.55) + Vector3(sx * 1.02, 1.92, 0.72))
	K.pop()
	# arrow slits with warm light inside
	around.call(3, 1.47, 3.0, func():
		K.add(Kit.box(0.34, 0.8, 0.16), P.stoneD, "stone"); K.add(Kit.box(0.13, 0.56, 0.06), "#ffcf6b", "glow", Vector3(0, 0, 0.07)), 1.9)
	around.call(2, 1.53, 2.0, func():
		K.add(Kit.box(0.3, 0.6, 0.16), P.stoneD, "stone"); K.add(Kit.box(0.12, 0.42, 0.06), "#ffcf6b", "glow", Vector3(0, 0, 0.07)), PI * 0.62)
	# corbels, the parapet ring and merlons
	around.call(14, 1.5, 4.5, func(): K.add(Kit.box(0.22, 0.42, 0.36), P.stoneD, "stone"))
	K.add(Kit.cyl(1.76, 1.48, 0.42, 16), P.stone, "stone", Vector3(0, 4.86, 0), Vector3.ZERO, Vector3.ONE, Vector2(6, 0.4))
	K.add(Kit.cyl(1.78, 1.78, 0.42, 16), P.stone, "stone", Vector3(0, 5.28, 0), Vector3.ZERO, Vector3.ONE, Vector2(6, 0.4))
	around.call(10, 1.62, 5.74, func(): K.add(Kit.box(0.5, 0.52, 0.34), P.stone, "stone"), 0.31)
	K.add(Kit.cyl(1.62, 1.62, 0.05, 14), P.woodD, "wood", Vector3(0, 5.5, 0))
	# the roof: a flared skirt and a tall cone of shingles, a gold ring and a cradle for the crystal
	K.add(Kit.cyl(1.06, 1.52, 0.42, 16), T.main, "roof", Vector3(0, 5.76, 0), Vector3.ZERO, Vector3.ONE, Vector2(8, 0.5))
	K.add(Kit.cone(1.12, 2.75, 16), T.main, "roof", Vector3(0, 7.34, 0), Vector3.ZERO, Vector3.ONE, Vector2(8, 2.2))
	K.add(Kit.torus(1.09, 0.05, 16), P.gold, "metal", Vector3(0, 5.98, 0))
	K.add(Kit.ball(0.13, 8, 6), P.gold, "metal", Vector3(0, 8.72, 0))
	for i in 3:
		var a := i / 3.0 * TAU
		K.seg(Vector3(0, 8.72, 0), Vector3(sin(a) * 0.32, 9.2, cos(a) * 0.32), 0.035, P.gold, "metal", 4)
	K.add(Kit.torus(0.32, 0.03, 10), P.gold, "metal", Vector3(0, 9.2, 0))
	# team banners on the front of the keep
	for a in [0.62, -0.62]:
		K.push(Vector3(sin(a) * 1.5, 0, cos(a) * 1.5), Vector3(0, a, 0))
		K.add(Kit.box(0.82, 0.08, 0.08), P.gold, "metal", Vector3(0, 4.0, 0.06))
		K.add(Kit.ball(0.06, 6, 4), P.gold, "metal", Vector3(-0.43, 4.0, 0.06)); K.add(Kit.ball(0.06, 6, 4), P.gold, "metal", Vector3(0.43, 4.0, 0.06))
		K.add(Kit.box(0.64, 1.55, 0.04), T.main, "cloth", Vector3(0, 3.18, 0.07))
		K.add(Kit.box(0.64, 0.06, 0.05), P.gold, "cloth", Vector3(0, 2.62, 0.08)); K.add(Kit.box(0.64, 0.06, 0.05), P.gold, "cloth", Vector3(0, 3.78, 0.08))
		for sx in [-1, 1]: K.add(Kit.cone(0.16, 0.36, 3), T.main, "cloth", Vector3(sx * 0.16, 2.24, 0.07), Vector3(PI, 0, 0), Vector3(1, 1, 0.25))
		K.add(Kit.cyl(0.17, 0.17, 0.04, 10), P.gold, "metal", Vector3(0, 3.3, 0.1), Vector3(PI / 2, 0, 0))
		K.add(Kit.cone(0.09, 0.2, 4), T.glow, "metal", Vector3(0, 3.3, 0.13), Vector3(PI / 2, 0, 0))
		K.pop()
	# moss at the foot of the wall, and supplies by the back
	var r: Callable = K.r
	for i in 6:
		var a: float = r.call() * TAU
		K.add(K.lumpy(0.35 + r.call() * 0.2, 0.14, 1, true), P.moss if r.call() < 0.5 else P.leaf, "leaf", Vector3(sin(a) * 1.95, 1.05, cos(a) * 1.95), Vector3.ZERO, Vector3(1.2, 0.4, 1.2))
	for s in [[barrel, -2.45, -1.0, r.call()], [barrel, -2.6, -0.3, r.call()], [crate, 2.5, -0.9, 0.4], [crate, 2.4, -1.75, 0.1]]:
		K.push(Vector3(s[1], 0, s[2]), Vector3(0, s[3], 0)); s[0].call(K); K.pop()
	return torches

# what falls off a tower that is badly hurt
func rubble(K) -> void:
	var r: Callable = K.r
	for i in 14:
		var a: float = r.call() * TAU; var d: float = 2.3 + r.call() * 1.4; var s: float = 0.18 + r.call() * 0.22
		var rot := Vector3(r.call() * 0.5, r.call() * 6, r.call() * 0.5)
		if r.call() < 0.4:
			K.add(Kit.box(s * 2.2, s * 2, s * 1.6), P.stone, "stone", Vector3(sin(a) * d, s, cos(a) * d), rot)
		else:
			K.add(K.lumpy(s, 0.3, 0), P.stone if r.call() < 0.5 else P.stoneD, "stone", Vector3(sin(a) * d, s * 0.6, cos(a) * d), rot)

# ---------- scenery pieces ----------
func rocks(K) -> void:
	var r: Callable = K.r
	var n := 2 + int(r.call() * 4)
	for i in n:
		var s: float = 0.3 + r.call() * 0.5
		var p := Vector3((r.call() - 0.5) * 1.6, s * 0.35, (r.call() - 0.5) * 1.6)
		K.add(K.lumpy(s, 0.24), P.stoneD if r.call() < 0.3 else P.rock, "stone", p, Vector3(r.call(), r.call() * 6, r.call()), Vector3(1, 0.55 + r.call() * 0.4, 0.8 + r.call() * 0.5))
		if r.call() < 0.4:
			K.add(K.lumpy(s * 0.7, 0.14, 1, true), P.moss, "leaf", p + Vector3(0, s * 0.4, 0), Vector3.ZERO, Vector3(1.1, 0.3, 1.1))

func boulder(K) -> void:
	var r: Callable = K.r
	var s: float = 0.9 + r.call() * 0.6
	K.add(K.lumpy(s, 0.16), P.rock, "stone", Vector3(0, s * 0.45, 0), Vector3(0, r.call() * 6, 0), Vector3(1.2, 0.8, 1))
	# moss in patches that lie on it, off its middle: one round cap with the rock showing all round it looks like a bowl of grass
	var moss: Mesh = K.lumpy(s * 0.75, 0.14, 1, true)
	K.add(moss, P.moss, "leaf", Vector3(-s * 0.3, s * 1.1, -s * 0.25), Vector3(0, 0.4, 0.3), Vector3(0.85, 0.3, 0.62))
	K.add(moss, P.moss, "leaf", Vector3(-s * 0.72, s * 0.86, s * 0.1), Vector3(0, 1.9, 0.75), Vector3(0.5, 0.28, 0.45))
	K.add(moss, P.moss, "leaf", Vector3(s * 0.62, s * 0.92, -s * 0.38), Vector3(0, 1.1, -0.6), Vector3(0.42, 0.26, 0.36))
	for i in 4:
		var a: float = r.call() * TAU
		K.add(K.lumpy(0.12 + r.call() * 0.12, 0.3, 0), P.stoneD, "stone", Vector3(sin(a) * s * 1.3, 0.06, cos(a) * s * 1.1))
	for i in 2:
		var a: float = r.call() * TAU
		for j in 3:
			K.add(Kit.cone(0.06, 0.4, 3), P.leaf2, "leaf", Vector3(sin(a) * s * 1.25 + (r.call() - 0.5) * 0.3, 0.18, cos(a) * s * 1.05), Vector3(0, 0, (r.call() - 0.5) * 0.6))

func pillar(K) -> void:
	var r: Callable = K.r
	var h: float = 1.6 + r.call() * 2.2
	var whole: bool = r.call() < 0.4
	K.add(Kit.box(1.25, 0.32, 1.25), P.stoneD, "stone", Vector3(0, 0.16, 0))
	K.add(Kit.box(1.0, 0.18, 1.0), P.stone, "stone", Vector3(0, 0.41, 0))
	K.add(Kit.cyl(0.42, 0.47, h, 12), P.stone, "stone", Vector3(0, 0.5 + h / 2, 0), Vector3.ZERO, Vector3.ONE, Vector2(2, maxf(1, h / 1.1)))
	if whole:
		K.add(Kit.cyl(0.5, 0.42, 0.22, 12), P.stone, "stone", Vector3(0, 0.61 + h, 0))
		K.add(Kit.box(1.05, 0.26, 1.05), P.stoneD, "stone", Vector3(0, 0.84 + h, 0))
	else:
		K.add(K.lumpy(0.42, 0.25, 0), P.stone, "stone", Vector3(0.08, 0.45 + h, 0), Vector3(0, 0, 0.4), Vector3(1, 0.5, 1))
	K.add(Kit.cyl(0.42, 0.42, 1.3, 12), P.stone, "stone", Vector3(1.5, 0.42, 0.5), Vector3(0, r.call() * 2, PI / 2), Vector3.ONE, Vector2(2, 1))
	for i in 5: K.add(K.lumpy(0.12 + r.call() * 0.16, 0.3, 0), P.stone, "stone", Vector3((r.call() - 0.3) * 2.2, 0.1, (r.call() - 0.5) * 2.2))
	if r.call() < 0.7:
		for i in 5:
			var y: float = 0.6 + r.call() * h * 0.8; var a: float = r.call() * TAU
			K.add(K.lumpy(0.2 + r.call() * 0.12, 0.14, 1, true), P.moss if r.call() < 0.5 else P.leaf, "leaf", Vector3(sin(a) * 0.45, y, cos(a) * 0.45), Vector3.ZERO, Vector3(1, 1.4, 0.6))

func wall(K) -> void:
	var r: Callable = K.r
	var n := 4 + int(r.call() * 3)
	for i in n:
		var rows := 1 + int(r.call() * 3 * sin((i + 0.5) / n * PI) + 0.4)
		for j in rows:
			K.add(Kit.box(0.78, 0.48, 0.6), P.stoneD if j % 2 else P.stone, "stone", Vector3(i * 0.8 - n * 0.4 + (j % 2) * 0.2, 0.24 + j * 0.5, (r.call() - 0.5) * 0.08), Vector3(0, (r.call() - 0.5) * 0.12, 0))
		if r.call() < 0.5:
			K.add(K.lumpy(0.32, 0.14, 1, true), P.moss, "leaf", Vector3(i * 0.8 - n * 0.4, 0.5 + (rows - 1) * 0.5, 0), Vector3.ZERO, Vector3(1.2, 0.35, 1))
	for i in 4: K.add(Kit.box(0.6, 0.4, 0.5), P.stone, "stone", Vector3((r.call() - 0.5) * n * 0.8, 0.2, 0.7 + r.call() * 0.6), Vector3(r.call() * 0.4, r.call() * 3, r.call() * 0.4))
	for i in 3: K.add(K.lumpy(0.3 + r.call() * 0.2, 0.14, 1, true), P.leaf if r.call() < 0.5 else P.leafD, "leaf", Vector3((r.call() - 0.5) * n * 0.8, 0.3 + r.call() * 0.6, 0.34), Vector3.ZERO, Vector3(1, 1.3, 0.5))

func stones(K) -> void:
	var r: Callable = K.r
	for i in 5:
		var a: float = i / 5.0 * TAU + r.call() * 0.3; var h: float = 1.4 + r.call() * 1.0
		K.add(K.lumpy(0.5, 0.12), P.stoneD, "stone", Vector3(sin(a) * 1.8, h / 2, cos(a) * 1.8), Vector3((r.call() - 0.5) * 0.15, a, (r.call() - 0.5) * 0.15), Vector3(1.1, h, 0.7))
		K.add(Kit.box(0.12, 0.35, 0.04), "#b8a6ff", "glow", Vector3(sin(a) * 1.55, h * 0.55, cos(a) * 1.55), Vector3(0, a, 0))
	K.add(K.lumpy(0.5, 0.1), P.stoneD, "stone", Vector3(0, 2.55, 0), Vector3.ZERO, Vector3(2.4, 0.45, 0.8))
	for sx in [-1, 1]: K.add(K.lumpy(0.5, 0.1), P.stoneD, "stone", Vector3(sx * 0.9, 1.2, 0), Vector3.ZERO, Vector3(1.0, 2.4, 0.7))
	K.add(Kit.cyl(0.6, 0.72, 0.28, 8), P.stone, "stone", Vector3(0, 0.14, 0), Vector3.ZERO, Vector3.ONE, Vector2(3, 0.3))
	K.add(Kit.ball(0.18, 8, 6), "#b8a6ff", "glow", Vector3(0, 0.42, 0))

func tent(K, hex: String) -> void:
	K.add(Kit.cyl(1.12, 1.18, 0.9, 12), P.cream, "cloth", Vector3(0, 0.45, 0), Vector3.ZERO, Vector3.ONE, Vector2(5, 1))
	K.add(Kit.cone(1.45, 1.4, 12), hex, "cloth", Vector3(0, 1.6, 0), Vector3.ZERO, Vector3.ONE, Vector2(6, 1))
	for i in 12:
		var a := (i + 0.5) / 12.0 * TAU
		K.add(Kit.cone(0.21, 0.26, 3), P.cream if i % 2 else hex, "cloth", Vector3(sin(a) * 1.36, 0.8, cos(a) * 1.36), Vector3(PI, -a, 0), Vector3(1, 1, 0.4))
	K.add(Kit.cyl(0.035, 0.045, 0.75, 5), P.woodD, "wood", Vector3(0, 2.55, 0)); K.add(Kit.ball(0.07, 6, 4), P.gold, "metal", Vector3(0, 2.94, 0))
	K.add(Kit.cone(0.12, 0.55, 3), hex, "cloth", Vector3(0.28, 2.72, 0), Vector3(0, 0, -PI / 2), Vector3(1, 1, 0.3))
	K.add(Kit.box(0.55, 0.78, 0.04), P.ink, "wood", Vector3(0, 0.39, 1.15))
	for sx in [-1, 1]: K.add(Kit.cone(0.3, 0.82, 3), P.cream, "cloth", Vector3(sx * 0.36, 0.42, 1.2), Vector3(0, sx * 0.4, 0), Vector3(1, 1, 0.25))
	for i in 4:
		var a := (i + 0.5) / 4.0 * TAU; var ex := sin(a); var ez := cos(a)
		K.seg(Vector3(ex * 1.42, 0.9, ez * 1.42), Vector3(ex * 2.25, 0.05, ez * 2.25), 0.015, P.cream, "cloth", 3)
		K.add(Kit.box(0.06, 0.18, 0.06), P.woodD, "wood", Vector3(ex * 2.27, 0.06, ez * 2.27))

# a campfire; returns where the flames go (local)
func fire(K) -> Vector3:
	var r: Callable = K.r
	for i in 8:
		var a := i / 8.0 * TAU
		K.add(K.lumpy(0.15 + r.call() * 0.05, 0.25, 0), P.stoneD, "stone", Vector3(sin(a) * 0.55, 0.09, cos(a) * 0.55))
	K.add(Kit.ball(0.3, 8, 5), P.ember, "glow", Vector3(0, 0.04, 0), Vector3.ZERO, Vector3(1, 0.35, 1))
	for i in 4:
		var a := i / 4.0 * PI + 0.3
		K.seg(Vector3(sin(a) * 0.42, 0.05, cos(a) * 0.42), Vector3(-sin(a) * 0.1, 0.42, -cos(a) * 0.1), 0.07, P.bark, "bark", 6)
	for sx in [-1, 1]:
		K.seg(Vector3(sx * 0.72, 0, 0), Vector3(sx * 0.72, 0.9, 0), 0.03, P.woodD, "wood", 4)
		K.seg(Vector3(sx * 0.72, 0.75, 0), Vector3(sx * 0.82, 0.95, 0), 0.025, P.woodD, "wood", 4)
	K.seg(Vector3(-0.85, 0.88, 0), Vector3(0.85, 0.88, 0), 0.025, P.woodD, "wood", 4)
	K.seg(Vector3(0, 0.88, 0), Vector3(0, 0.66, 0), 0.01, P.ink, "metal", 3)
	K.add(Kit.dome(0.2, 8, 4), P.dark, "metal", Vector3(0, 0.58, 0), Vector3(PI, 0, 0))
	for sz in [-1, 1]:
		K.add(Kit.cyl(0.13, 0.13, 1.2, 8), P.bark, "bark", Vector3(0, 0.13, sz * 1.35), Vector3(0, (r.call() - 0.5) * 0.4, PI / 2))
	return Vector3(0, 0.15, 0)

func banner(K, hex: String) -> void:
	K.add(Kit.cyl(0.05, 0.065, 3.2, 6), P.woodD, "wood", Vector3(0, 1.6, 0))
	K.add(Kit.cone(0.1, 0.28, 6), P.gold, "metal", Vector3(0, 3.32, 0))
	K.add(Kit.box(0.95, 0.08, 0.08), P.woodD, "wood", Vector3(0.36, 2.98, 0))
	K.add(Kit.ball(0.06, 6, 4), P.gold, "metal", Vector3(0.84, 2.98, 0))
	K.add(Kit.box(0.72, 1.4, 0.04), hex, "cloth", Vector3(0.4, 2.22, 0))
	K.add(Kit.box(0.72, 0.07, 0.05), P.gold, "cloth", Vector3(0.4, 2.82, 0.01)); K.add(Kit.box(0.72, 0.07, 0.05), P.gold, "cloth", Vector3(0.4, 1.62, 0.01))
	for sx in [-1, 1]: K.add(Kit.cone(0.18, 0.4, 3), hex, "cloth", Vector3(0.4 + sx * 0.18, 1.32, 0), Vector3(PI, 0, 0), Vector3(1, 1, 0.12))
	K.add(Kit.cyl(0.17, 0.17, 0.03, 10), P.gold, "metal", Vector3(0.4, 2.3, 0.03), Vector3(PI / 2, 0, 0))

func fence(K, ln: float) -> void:
	var r: Callable = K.r
	var n := maxi(2, roundi(ln / 1.1))
	for i in n + 1:
		var h: float = 0.9 + r.call() * 0.18; var x := i * 1.1 - n * 0.55
		K.add(Kit.box(0.14, h, 0.14), P.wood, "wood", Vector3(x, h / 2, 0), Vector3(0, 0, (r.call() - 0.5) * 0.15))
		K.add(Kit.cone(0.1, 0.16, 4), P.wood, "wood", Vector3(x, h + 0.08, 0))
	for y in [0.35, 0.7]:
		for i in n:
			if r.call() < 0.12: continue
			K.add(Kit.box(1.16, 0.09, 0.07), P.woodD, "wood", Vector3(i * 1.1 - n * 0.55 + 0.55, y + (r.call() - 0.5) * 0.06, 0.08), Vector3(0, 0, (r.call() - 0.5) * 0.08))

func hay(K) -> void:
	var r: Callable = K.r
	K.add(Kit.dome(0.95, 12, 6), P.hay, "thatch", Vector3.ZERO, Vector3.ZERO, Vector3(1, 1.3, 1), Vector2(4, 1))
	K.add(Kit.torus(0.83, 0.035, 14), P.woodD, "wood", Vector3(0, 0.55, 0))
	for i in 2:
		K.push(Vector3(1.15 + i * 0.1, 0.25 + i * 0.5, 0.35 - i * 0.1), Vector3(0, r.call() * 0.6, 0))
		K.add(Kit.box(0.9, 0.48, 0.56), P.hay, "thatch", Vector3.ZERO, Vector3.ZERO, Vector3.ONE, Vector2(1.5, 1))
		K.add(Kit.box(0.04, 0.5, 0.58), P.woodD, "wood", Vector3(-0.22, 0, 0)); K.add(Kit.box(0.04, 0.5, 0.58), P.woodD, "wood", Vector3(0.22, 0, 0))
		K.pop()
		if r.call() < 0.5: break
	K.seg(Vector3(-0.75, 0, 0.6), Vector3(-0.95, 1.75, 0.2), 0.03, P.wood, "wood", 4)
	for dx in [-0.07, 0.0, 0.07]: K.seg(Vector3(-0.95 + dx, 1.75, 0.2), Vector3(-1.0 + dx, 2.1, 0.13), 0.012, P.steelD, "metal", 3)

func barrel(K) -> void:
	K.add(Kit.cyl(0.34, 0.27, 0.4, 10), P.wood, "wood", Vector3(0, 0.2, 0), Vector3.ZERO, Vector3.ONE, Vector2(3, 0.5))
	K.add(Kit.cyl(0.27, 0.34, 0.4, 10), P.wood, "wood", Vector3(0, 0.6, 0), Vector3.ZERO, Vector3.ONE, Vector2(3, 0.5))
	K.add(Kit.torus(0.325, 0.03, 12), P.steelD, "metal", Vector3(0, 0.15, 0)); K.add(Kit.torus(0.325, 0.03, 12), P.steelD, "metal", Vector3(0, 0.65, 0))
	K.add(Kit.cyl(0.26, 0.26, 0.02, 10), P.woodD, "rings", Vector3(0, 0.8, 0))

func crate(K) -> void:
	var r: Callable = K.r
	var s: float = 0.6 + r.call() * 0.25; var h := s / 2; var t := 0.07
	K.add(Kit.box(s, s, s), P.wood, "wood", Vector3(0, h, 0))
	for sx in [-1, 1]:
		for sz in [-1, 1]: K.add(Kit.box(t, s + 0.01, t), P.woodD, "wood", Vector3(sx * (h - t / 2 + 0.01), h, sz * (h - t / 2 + 0.01)))
	for sz in [-1, 1]: K.add(Kit.box(s * 1.25, t, 0.03), P.woodD, "wood", Vector3(0, h, sz * (h + 0.01)), Vector3(0, 0, 0.78))

func wheel(K, rad: float, hex: String) -> void:
	K.add(Kit.torus(rad, 0.06, 12), hex, "wood", Vector3.ZERO, Vector3(PI / 2, 0, 0))
	K.add(Kit.cyl(0.09, 0.09, 0.16, 8), P.steelD, "metal", Vector3.ZERO, Vector3(PI / 2, 0, 0))
	for i in 6: K.add(Kit.box(0.05, rad * 2 - 0.1, 0.04), hex, "wood", Vector3.ZERO, Vector3(0, 0, i / 6.0 * PI))

func cart(K) -> void:
	var r: Callable = K.r
	K.add(Kit.box(1.2, 0.18, 2.0), P.wood, "wood", Vector3(0, 0.75, 0), Vector3.ZERO, Vector3.ONE, Vector2(1, 1.5))
	K.add(Kit.box(1.2, 0.4, 0.08), P.woodD, "wood", Vector3(0, 1.02, -0.96))
	K.add(Kit.box(0.08, 0.4, 2.0), P.woodD, "wood", Vector3(-0.58, 1.02, 0)); K.add(Kit.box(0.08, 0.4, 2.0), P.woodD, "wood", Vector3(0.58, 1.02, 0))
	for sx in [-1, 1]:
		K.push(Vector3(sx * 0.68, 0.45, -0.2), Vector3(0, PI / 2, 0)); wheel(K, 0.45, P.woodD); K.pop()
		K.seg(Vector3(sx * 0.35, 0.7, 0.95), Vector3(sx * 0.3, 0.25, 2.3), 0.04, P.wood, "wood", 5)
	K.add(Kit.cyl(0.05, 0.05, 1.4, 5), P.ink, "metal", Vector3(0, 0.45, -0.2), Vector3(0, 0, PI / 2))
	K.add(Kit.dome(0.55, 10, 4), P.hay, "thatch", Vector3(0, 0.84, -0.35), Vector3.ZERO, Vector3(1, 0.9, 1.3))
	K.add(K.lumpy(0.25, 0.1, 1, true), P.cream, "cloth", Vector3(0.25, 1.05, 0.5), Vector3.ZERO, Vector3(1, 1.2, 0.8))
	K.add(Kit.cyl(0.05, 0.08, 0.1, 6), P.cream, "cloth", Vector3(0.25, 1.38, 0.5))

func well(K) -> void:
	K.add(Kit.cyl(0.8, 0.85, 0.75, 12), P.stone, "cobble", Vector3(0, 0.37, 0), Vector3.ZERO, Vector3.ONE, Vector2(4, 1))
	K.add(Kit.torus(0.78, 0.09, 14), P.stoneD, "stone", Vector3(0, 0.76, 0))
	K.add(Kit.cyl(0.66, 0.66, 0.05, 12), P.water, "water", Vector3(0, 0.6, 0))
	for sx in [-1, 1]: K.add(Kit.box(0.13, 1.8, 0.13), P.wood, "wood", Vector3(sx * 0.72, 1.25, 0))
	for sz in [-1, 1]: K.add(Kit.box(1.9, 0.07, 0.95), P.wood, "roof", Vector3(0, 2.38, sz * 0.36), Vector3(sz * 0.62, 0, 0), Vector3.ONE, Vector2(2, 1))
	K.add(Kit.box(1.95, 0.1, 0.1), P.woodD, "wood", Vector3(0, 2.67, 0))
	K.add(Kit.cyl(0.07, 0.07, 1.6, 6), P.woodD, "wood", Vector3(0, 1.75, 0), Vector3(0, 0, PI / 2))
	K.seg(Vector3(0.85, 1.75, 0), Vector3(0.85, 1.45, 0.25), 0.03, P.woodD, "wood", 4)
	K.seg(Vector3(0.85, 1.45, 0.25), Vector3(1.05, 1.45, 0.25), 0.03, P.woodD, "wood", 4)
	K.seg(Vector3(0, 1.72, 0.05), Vector3(0, 1.0, 0.05), 0.012, P.cream, "cloth", 3)
	K.add(Kit.cyl(0.13, 0.1, 0.22, 8), P.wood, "wood", Vector3(0, 0.9, 0.05), Vector3.ZERO, Vector3.ONE, Vector2(2, 1))

func bush(K) -> void:
	var r: Callable = K.r
	var n := 2 + int(r.call() * 3)
	for i in n:
		var s: float = 0.35 + r.call() * 0.35
		K.add(K.lumpy(s, 0.14, 1, true), P.leaf if r.call() < 0.5 else P.leaf2, "leaf", Vector3((r.call() - 0.5) * 0.9, s * 0.72, (r.call() - 0.5) * 0.9), Vector3.ZERO, Vector3(1, 0.85, 1))
	if r.call() < 0.45:
		var c: String = P.berry if r.call() < 0.5 else FLOWERS[int(r.call() * 4)]
		for i in 6:
			var a: float = r.call() * TAU
			K.add(Kit.ball(0.06, 5, 4), c, "cloth", Vector3(sin(a) * 0.45, 0.4 + r.call() * 0.4, cos(a) * 0.45))

func flowers(K) -> void:
	var r: Callable = K.r
	var c: String = FLOWERS[int(r.call() * 4)]
	for i in 9:
		var x: float = (r.call() - 0.5) * 1.6; var z: float = (r.call() - 0.5) * 1.6; var h: float = 0.25 + r.call() * 0.12
		var cc: String = c if r.call() < 0.8 else FLOWERS[int(r.call() * 4)]
		K.add(Kit.cyl(0.014, 0.014, h, 3), P.leaf, "leaf", Vector3(x, h / 2, z))
		K.add(Kit.ball(0.035, 4, 3), "#f3dd6f", "cloth", Vector3(x, h + 0.02, z))
		for p in 5:
			var a := p / 5.0 * TAU
			K.add(Kit.ball(0.05, 4, 3), cc, "cloth", Vector3(x + sin(a) * 0.055, h + 0.01, z + cos(a) * 0.055), Vector3.ZERO, Vector3(1, 0.4, 1))

func mushrooms(K) -> void:
	var r: Callable = K.r
	for i in 3 + int(r.call() * 3):
		var s: float = 0.5 + r.call() * 0.7; var x: float = (r.call() - 0.5) * 0.9; var z: float = (r.call() - 0.5) * 0.9
		K.add(Kit.cyl(0.06 * s, 0.09 * s, 0.35 * s, 6), P.cream, "cloth", Vector3(x, 0.17 * s, z))
		K.add(Kit.dome(0.2 * s, 8, 4), P.cap, "cloth", Vector3(x, 0.33 * s, z))

func pond(K) -> void:
	var r: Callable = K.r
	var s: float = 2.2 + r.call() * 1.4
	K.add(Kit.cyl(s + 0.45, s + 0.55, 0.03, 20), P.sand, "dirt", Vector3(0, 0.02, 0), Vector3.ZERO, Vector3(1, 1, 0.72))
	K.add(Kit.cyl(s, s, 0.04, 20), P.water, "water", Vector3(0, 0.035, 0), Vector3.ZERO, Vector3(1, 1, 0.7), Vector2(2, 2))
	for i in 16:
		var a: float = i / 16.0 * TAU + r.call() * 0.2
		K.add(K.lumpy(0.16 + r.call() * 0.16, 0.28, 0), P.rock if r.call() < 0.5 else P.stoneD, "stone", Vector3(cos(a) * (s + 0.2), 0.08, sin(a) * (s + 0.2) * 0.72))
	for c in 3:
		var a: float = r.call() * TAU; var cx := cos(a) * s * 0.85; var cz := sin(a) * s * 0.6
		for i in 6:
			var x: float = cx + (r.call() - 0.5) * 0.6; var z: float = cz + (r.call() - 0.5) * 0.5; var h: float = 0.9 + r.call() * 0.6
			K.add(Kit.cone(0.04, h, 4), P.leaf if i % 2 else P.leaf2, "leaf", Vector3(x, h / 2, z))
			if i % 2 == 0: K.add(Kit.cyl(0.05, 0.05, 0.2, 5), P.leatherD, "wood", Vector3(x, h * 0.8, z))
	for i in 4:
		var x: float = (r.call() - 0.5) * s; var z: float = (r.call() - 0.5) * s * 0.8
		K.add(Kit.cyl(0.28, 0.28, 0.02, 10), P.leaf2, "leaf", Vector3(x, 0.065, z))
		if r.call() < 0.5: K.add(Kit.ball(0.07, 5, 4), FLOWERS[2], "cloth", Vector3(x + 0.05, 0.1, z))

func battlefield(K) -> void:
	var r: Callable = K.r
	K.push(Vector3(0, 0.7, 0), Vector3((r.call() - 0.5) * 0.4, r.call() * 3, (r.call() - 0.5) * 0.4))
	K.add(Kit.box(0.12, 1.1, 0.04), P.steel, "metal", Vector3(0, -0.1, 0)); K.add(Kit.box(0.42, 0.08, 0.08), P.gold, "metal", Vector3(0, 0.48, 0))
	K.add(Kit.cyl(0.04, 0.04, 0.25, 5), P.leather, "wood", Vector3(0, 0.62, 0)); K.add(Kit.ball(0.05, 5, 4), P.gold, "metal", Vector3(0, 0.76, 0))
	K.pop()
	var sc: String = FLAGS[int(r.call() * 3)]
	K.push(Vector3(0.75, 0.06, 0.3), Vector3(0.15, 0, 0.1))
	K.add(Kit.cyl(0.42, 0.42, 0.06, 12), sc, "wood"); K.add(Kit.torus(0.42, 0.035, 12), P.steelD, "metal"); K.add(Kit.ball(0.1, 6, 4), P.steel, "metal", Vector3(0, 0.03, 0))
	K.pop()
	K.seg(Vector3(-0.9, 0.05, -0.4), Vector3(-0.2, 0.05, -0.65), 0.03, P.wood, "wood", 4)
	K.seg(Vector3(-0.1, 0.05, -0.68), Vector3(0.4, 0.05, -0.85), 0.03, P.wood, "wood", 4)
	K.add(Kit.cone(0.06, 0.25, 4), P.steel, "metal", Vector3(0.55, 0.05, -0.9), Vector3(0, 0, -PI / 2))
	K.add(Kit.dome(0.2, 8, 4), P.steelD, "metal", Vector3(-0.55, 0.02, 0.55), Vector3(0.5, 0, 0.6))
	for i in 4: K.add(Kit.capsule(0.035, 0.3, 4), P.bone, "cloth", Vector3((r.call() - 0.5) * 1.4, 0.05, (r.call() - 0.5) * 1.2), Vector3(PI / 2, r.call() * 3, 0))
	K.add(Kit.ball(0.13, 7, 5), P.bone, "cloth", Vector3(-0.5, 0.1, 0.4))

func stump(K) -> void:
	var r: Callable = K.r
	K.add(Kit.cyl(0.35, 0.45, 0.5, 9), P.bark, "bark", Vector3(0, 0.25, 0), Vector3.ZERO, Vector3.ONE, Vector2(2, 1))
	K.add(Kit.cyl(0.34, 0.34, 0.03, 9), P.wood, "rings", Vector3(0, 0.51, 0))
	for i in 3:
		var a: float = i / 3.0 * TAU + r.call()
		K.add(Kit.cone(0.12, 0.6, 5), P.bark, "bark", Vector3(sin(a) * 0.4, 0.08, cos(a) * 0.4), Vector3(cos(a) * 1.3, 0, -sin(a) * 1.3))
	if r.call() < 0.5:
		K.push(Vector3(0.05, 0.53, 0), Vector3(0, 0, 0.5))
		K.add(Kit.cyl(0.03, 0.03, 0.8, 5), P.wood, "wood", Vector3(0, 0.4, 0)); K.add(Kit.box(0.28, 0.16, 0.04), P.steel, "metal", Vector3(0.1, 0.05, 0))
		K.pop()

func pine(K) -> void:
	var r: Callable = K.r
	var s: float = 0.9 + r.call() * 0.6
	K.push(Vector3.ZERO, Vector3.ZERO, Vector3.ONE * s)
	K.add(Kit.cyl(0.11, 0.18, 1.0, 6), P.bark, "bark", Vector3(0, 0.5, 0))
	for i in 4:
		K.add(Kit.cone(1.05 - i * 0.22, 1.0, 9), P.leaf2 if i % 2 else P.leaf, "leaf", Vector3((r.call() - 0.5) * 0.08, 1.0 + i * 0.55, (r.call() - 0.5) * 0.08), Vector3((r.call() - 0.5) * 0.12, r.call() * 6, (r.call() - 0.5) * 0.12))
	K.add(Kit.cone(0.22, 0.5, 6), P.leaf2, "leaf", Vector3(0, 3.05, 0))
	K.pop()

func round_tree(K) -> void:
	var r: Callable = K.r
	var s: float = 0.8 + r.call() * 0.5
	K.push(Vector3.ZERO, Vector3.ZERO, Vector3.ONE * s)
	K.add(Kit.cyl(0.14, 0.22, 1.6, 7), P.bark, "bark", Vector3(0, 0.8, 0), Vector3.ZERO, Vector3.ONE, Vector2(1, 1.5))
	for sx in [-1, 1]: K.seg(Vector3(0, 1.2, 0), Vector3(sx * 0.5, 1.75, (r.call() - 0.5) * 0.4), 0.06, P.bark, "bark", 4)
	var n := 5 + int(r.call() * 3)
	for i in n:
		var a: float = float(i) / n * TAU + r.call()
		var d: float = 0.45 + r.call() * 0.2 if i else 0.0
		var y: float = 1.85 + r.call() * 0.4 if i else 2.4
		var sz: float = 0.5 + r.call() * 0.25 if i else 0.75
		var hex: String = P.leaf2 if y > 2.1 else (P.leaf if r.call() < 0.5 else P.leafD)
		K.add(K.lumpy(sz, 0.14, 1, true), hex, "leaf", Vector3(sin(a) * d, y, cos(a) * d))
	K.pop()

func birch(K) -> void:
	var r: Callable = K.r
	var s: float = 0.85 + r.call() * 0.45
	K.push(Vector3.ZERO, Vector3.ZERO, Vector3.ONE * s)
	K.add(Kit.cyl(0.1, 0.15, 2.0, 6), P.birch, "bark", Vector3(0, 1.0, 0), Vector3.ZERO, Vector3.ONE, Vector2(1, 2))
	for i in 3:
		K.add(K.lumpy(0.5 - i * 0.08, 0.14, 1, true), "#a7cc5c" if i == 2 else "#8fbf4f", "leaf", Vector3((r.call() - 0.5) * 0.2, 2.0 + i * 0.55, (r.call() - 0.5) * 0.2), Vector3.ZERO, Vector3(1, 1.35, 1))
	K.pop()

# the furthest the edge reaches within rad of x, so nothing stands on the road where it bulges
func _edge_near(x: float, rad: float, side: int) -> float:
	return maxf(edge(x, side), maxf(edge(x - rad, side), edge(x + rad, side)))

# a paving stone that has worked loose from the road, half sunk in the grass
func stray_stone(K) -> void:
	var s: float = 0.22 + K.r.call() * 0.3
	K.add(Kit.cyl(s, s * 1.15, 0.12, 6), "#9a9282" if K.r.call() < 0.6 else "#857c6e", "stone", Vector3(0, 0.03, 0), Vector3((K.r.call() - 0.5) * 0.3, 0, (K.r.call() - 0.5) * 0.3), Vector3(1, 1, 0.6 + K.r.call() * 0.35))

func tuft(K) -> void:
	var r: Callable = K.r
	if r.call() < 0.6:
		for j in 4:
			K.add(Kit.cone(0.07, 0.35 + r.call() * 0.25, 3), P.leaf if r.call() < 0.5 else P.leaf2, "leaf", Vector3((r.call() - 0.5) * 0.35, 0.15, (r.call() - 0.5) * 0.35), Vector3((r.call() - 0.5) * 0.6, 0, (r.call() - 0.5) * 0.6))
	else:
		for j in 3:
			K.add(K.lumpy(0.08 + r.call() * 0.1, 0.2, 0), P.rock if r.call() < 0.5 else P.stone, "stone", Vector3((r.call() - 0.5) * 0.6, 0.05, (r.call() - 0.5) * 0.5))

# ---------- laying out the scenery for a battle ----------
func build_scenery(seed_value: int) -> void:
	if seed_value == _seed: return
	_seed = seed_value
	if _scenery: _scenery.queue_free()
	if _lights: _lights.queue_free()
	if _prop_shadows: _prop_shadows.queue_free()
	flames.clear()
	smokers.clear()
	var K := Kit.new((seed_value * 2654435761) & 0xFFFFFFFF if seed_value else 7)
	var r: Callable = K.r
	var lane_len: float = foe_x - L.TOWER_X[0] + 6
	var mid: float = (foe_x + L.TOWER_X[0]) / 2.0
	var more := _longer()   # as thick with things on a longer lane
	var used: Array = []
	var shadows: Array = []   # [x, z, size]
	var fires: Array = []
	_lights = Node3D.new(); _lights.name = "Flames"; add_child(_lights)
	var is_free := func(x: float, z: float, rad: float) -> bool:
		for u in used:
			if (u[0] - x) * (u[0] - x) + (u[1] - z) * (u[1] - z) <= (u[2] + rad) * (u[2] + rad): return false
		return true
	var put := func(make: Callable, x: float, z: float, rad: float, ry: float, shadow: float) -> void:
		K.push(Vector3(x, 0, z), Vector3(0, ry, 0))
		var fl = make.call()
		K.pop()
		used.append([x, z, rad])
		if shadow > 0: shadows.append([x, z, shadow])
		if fl is Vector3: fires.append(Vector3(x, 0, z) + fl)
	# tries random spots in a band beside the lane: side -1 is the far side, 1 the near side (toward the camera)
	var place := func(make: Callable, rad: float, x0: float, x1: float, d0: float, d1: float, side: int, shadow: float) -> Vector3:
		for t in 40:
			var x: float = lerpf(x0, x1, r.call())
			var sd: int = side if side else (-1 if r.call() < 0.5 else 1)
			var z: float = sd * (_edge_near(x, rad, sd) + lerpf(d0, d1, r.call()))
			if is_free.call(x, z, rad):
				put.call(make, x, z, rad, r.call() * 6, shadow)
				return Vector3(x, 0, z)
		return Vector3.INF
	var span := lane_len / 2 + 6
	if base_box.has_area():
		var bw := base_box.size.x; var bd := base_box.size.y
		var x := base_box.position.x
		while x <= base_box.end.x + 0.1:
			var z := base_box.position.y
			while z <= base_box.end.y + 0.1:
				used.append([x, z, maxf(bw, bd) / 3 + 0.8]); z += bd / 3
			x += bw / 3
	# each side's camp behind its tower: tents in the team colour, a campfire, crates, barrels and banners
	for i in 2:
		var T := {"main": teams[i]}
		var sx := -1 if i == 0 else 1
		var bx: float = L.TOWER_X[0] if i == 0 else foe_x
		for sz in [-1, 1]:
			put.call(func(): banner(K, T.main), bx - sx * 2.5, sz * (edge(bx - sx * 2.5, sz) + 0.6), 0.5, 0.0 if sz < 0 else PI, 0.0)
		if i == 0 and base_box.has_area(): continue
		var cx := bx + sx * 7
		put.call(func(): return fire(K), cx, -2.5, 1.1, 0.0, 1.2)
		for k in 3:
			var a := -0.6 + k * 1.1
			put.call(func(): tent(K, T.main), cx + cos(a) * 3.2 * sx, -2.5 + sin(a) * 3.2 - 1, 1.4, atan2(-cos(a) * sx, -sin(a)), 2.6)
		for k in 5:
			var mk: Callable = (func(): crate(K)) if r.call() < 0.5 else (func(): barrel(K))
			place.call(mk, 0.5, cx - 3, cx + 3, 0.3, 4.0, 1, 0.9)
		place.call(func(): fence(K, 4.4), 2.4, bx - 3, bx + 3, 2.2, 3.2, -1, 0.0)
	# landmarks along the lane, a few each battle, in different places
	var marks := ["pillar", "pillar", "wall", "stones", "pond", "well", "cart", "hay", "battlefield", "boulder"]
	for i in range(marks.size() - 1, 0, -1):
		var j := int(r.call() * (i + 1)); var t = marks[i]; marks[i] = marks[j]; marks[j] = t
	marks = marks.slice(0, roundi(6 * more))
	var RAD := {"pond": 3.6, "stones": 2.4, "wall": 2.6, "well": 1.3, "cart": 1.6, "hay": 1.0, "pillar": 1.6, "battlefield": 1.2, "boulder": 1.4}
	for j in marks.size():
		var m: String = marks[j]
		var rad: float = RAD[m]
		var tall := m in ["pillar", "stones", "well", "wall"]   # tall things go on the far side, never hiding units
		var mk: Callable = Callable(self, m).bind(K)
		var at: Vector3 = place.call(mk, rad, mid - span + 6 + j * (2 * span - 12) / marks.size(), mid - span + 6 + (j + 1) * (2 * span - 12) / marks.size(), rad + 0.6, rad + 6, -1 if tall else 0, rad * 1.4)
		if at == Vector3.INF: continue
		if m == "hay":
			for k in 2: place.call(func(): hay(K), 1.0, at.x - 4, at.x + 4, 1, 6, signi(int(signf(at.z))), 1.4)
		if m == "well" or m == "cart":
			place.call(func(): fence(K, 5.5), 3.0, at.x - 5, at.x + 5, 4, 9, signi(int(signf(at.z))), 0.0)
	# a ragged edge on the road: grass tufts and pebbles right on its border
	for i in roundi(150 * more):
		var x := mid + lerpf(-span + 3, span - 3, r.call())
		var sd := -1 if r.call() < 0.5 else 1
		# never in on the ground units walk on
		var z: float = sd * maxf(lane_half * L.SZ + 0.6, edge(x, sd) + lerpf(-0.7, 0.9, r.call()))
		K.push(Vector3(x, 0, z), Vector3(0, r.call() * 6, 0))
		if i % 3: tuft(K)
		else: stray_stone(K)
		K.pop()
	# the lane's edges: rocks, bushes, flowers, mushrooms, stumps
	var small := ["rocks", "rocks", "bush", "bush", "flowers", "flowers", "mushrooms", "stump"]
	for i in roundi(40 * more):
		var m: String = small[int(r.call() * small.size())]
		place.call(Callable(self, m).bind(K), 0.9, mid - span, mid + span, 0.5, 5.0, 0, 0.0 if m == "flowers" else 1.2)
	# woods further out; on the near side they stay low and far, so the lane stays clear
	for i in roundi(60 * more):
		var pick: float = r.call()
		var mk: Callable = Callable(self, "pine").bind(K) if pick < 0.5 else (Callable(self, "round_tree").bind(K) if r.call() < 0.6 else Callable(self, "birch").bind(K))
		var near: bool = r.call() < 0.35
		place.call(mk, 1.3, mid - span - 6, mid + span + 6, 9.0 if near else 4.0, 20.0 if near else 18.0, 1 if near else -1, 1.8)
	for i in roundi(8 * more): place.call(Callable(self, "boulder").bind(K), 1.3, mid - span, mid + span, 5, 15, 0, 1.6)
	_scenery = MeshInstance3D.new(); _scenery.name = "Scenery"
	_scenery.mesh = K.bake()
	add_child(_scenery)
	# campfires: flames and smoke
	for p in fires:
		var f := Node3D.new(); f.position = p + Vector3(0, -0.03, 0); _lights.add_child(f)
		for i in 3:
			var c := MeshInstance3D.new(); c.mesh = _flame_mesh; c.material_override = _flame_mats[i % 2]
			c.position = Vector3((i - 1) * 0.15, 0.35, (i % 2) * 0.1); c.scale = Vector3.ONE * (1.0 if i == 1 else 0.7)
			c.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			f.add_child(c)
		flames.append(f)
		var lt := OmniLight3D.new(); lt.light_color = Color("#ff9a4a"); lt.light_energy = 1.6; lt.omni_range = 5.0; lt.position = Vector3(0, 0.8, 0)
		f.add_child(lt)
		smokers.append({"pos": p + Vector3(0, 0.9, 0), "t": r.call()})
	# soft shadows under the props (real shadows come from the sun too, these settle them on the grass)
	_prop_shadows = MultiMeshInstance3D.new(); _prop_shadows.name = "PropShadows"
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true
	var q := QuadMesh.new(); q.size = Vector2.ONE; q.orientation = PlaneMesh.FACE_Y
	mm.mesh = q; mm.instance_count = shadows.size()
	for i in shadows.size():
		var s = shadows[i]
		mm.set_instance_transform(i, Transform3D(Basis().scaled(Vector3(s[2], 1, s[2])), Vector3(s[0], 0.025, s[1])))
		mm.set_instance_color(i, Color(1, 1, 1, 0.8))
	_prop_shadows.multimesh = mm
	var sm := StandardMaterial3D.new(); sm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; sm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	sm.vertex_color_use_as_albedo = true; sm.albedo_texture = BLOB; sm.depth_draw_mode = BaseMaterial3D.DEPTH_DRAW_DISABLED; sm.render_priority = -6
	_prop_shadows.material_override = sm
	_prop_shadows.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_prop_shadows)
