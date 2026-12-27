# What every battlefield has, whatever it looks like: the two towers, the team colours, where the lanes and the bases lie. Without
# more it is a plain piece of the old art sets' stone road (the unit stage's ground in those sets). The battlefield of today is
# lands/ink/field.gd, on lands/land.gd. Looks only: units walk through nothing.
extends Node3D

const Kit := preload("res://godot/battle/battle_kit.gd")
const L := preload("res://godot/battle/battle_lane.gd")
const ROAD_SHADER := preload("res://godot/battle/shaders/road.gdshader")
const FLOOR_DIR := "res://godot/battle/textures/floor/"   # painted by tools/paint_floor.py
const BM := preload("res://godot/battle_ui/building_models.gd")
const Tower := preload("res://godot/battle/battle_tower.gd")

var towers: Array = []        # one battle_tower.gd a side
var _tower_art := ""
var flames: Array = []        # [Node3D] campfire flames (animated by the view)
var smokers: Array = []       # [{pos, t}] campfires that smoke
var lane_half := L.LANE_HALF
var foe_x: float = L.TOWER_X[1]   # where the enemy's tower stands: further off on co-op's longer lane
var road: MeshInstance3D
var _seed := -1
var teams := [L.TEAMS[0].main, L.TEAMS[1].main]
var base_box := Rect2()       # the player's base (x, z), or a co-op team's all together, kept clear of scenery; empty: none
var bases := []               # co-op: [{box: Rect2 in the world, col: their player's colour, yours}], one for each

var bare := false             # only the ground, no towers (the unit stage)

var _flame_mats: Array = []
var _flame_mesh: Mesh

func _ready() -> void:
	if bare: _build_ground(); return
	_flames()
	_build_ground()
	for i in 2: towers.append(_build_tower(i))
	refresh_art()
	var gs := get_node_or_null("/root/GameSettings")
	if gs and gs.has_signal("changed"): gs.changed.connect(func(sec): if sec == "debug": refresh_art())

# what the towers' torches and fires burn with
func _flames() -> void:
	_flame_mesh = Kit.cone(0.28, 0.9, 6)
	for c in ["#ff9a3c", "#ffe07a"]:
		var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.albedo_color = Color(c)
		_flame_mats.append(m)

# ---------- the ground ----------
const PAINTINGS := ["flagstone", "dirt", "tufts", "mask"]     # what the road's shader reads, in FLOOR_DIR
static var _noise: Texture2D
# a plain piece of the road, nowhere near its edges. UV: how far each point is from its sides (x) and ends (y)
func _build_ground() -> void:
	var up := PackedVector3Array([Vector3.UP, Vector3.UP, Vector3.UP, Vector3.UP]); var far := Vector2(9, 9)
	road = MeshInstance3D.new(); road.name = "Road"; add_child(road)
	road.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	road.position.y = 0.012
	road.mesh = _floor_mesh(PackedVector3Array([Vector3(-30, 0, -20), Vector3(30, 0, -20), Vector3(-30, 0, 20), Vector3(30, 0, 20)]), up, PackedVector2Array([far, far, far, far]), PackedInt32Array([0, 1, 2, 1, 3, 2]))
	var rm := ShaderMaterial.new(); rm.shader = ROAD_SHADER
	for n in PAINTINGS: rm.set_shader_parameter(n if n != "flagstone" else "stone", load(FLOOR_DIR + n + ".png"))
	if _noise == null:
		var fn := FastNoiseLite.new(); fn.frequency = 0.012; fn.fractal_octaves = 3; fn.seed = 11
		_noise = ImageTexture.create_from_image(fn.get_seamless_image(256, 256))
	rm.set_shader_parameter("noise", _noise)
	rm.render_priority = -10
	road.material_override = rm

static func _floor_mesh(verts: PackedVector3Array, nors: PackedVector3Array, uvs: PackedVector2Array, ind: PackedInt32Array) -> ArrayMesh:
	var arr := []; arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = verts; arr[Mesh.ARRAY_NORMAL] = nors; arr[Mesh.ARRAY_TEX_UV] = uvs; arr[Mesh.ARRAY_INDEX] = ind
	var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	return m

# where the lanes lie: a split lane has two or more, with gaps between them that the field itself is built round. whose: each lane's player,
# as a line in their colour along the gaps; empty for nobody's
var way := L.Way.new()
var whose := []
func set_way(w: L.Way, cols := []) -> void: way = w; whose = cols

# what the minimap's picture from above shows of the field (battle_ui/map_pictures.gd): all of it but the towers and the flames
func map_parts() -> Array:
	return get_children().filter(func(n): return not n in towers and not n.is_queued_for_deletion())

# the enemy's tower alone, on a bare field (the unit stage's sieges)
func add_enemy_tower() -> void:
	if towers.size(): return
	_flames()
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

# what stands round the lane, laid out again for each battle's seed
func build_scenery(_seed_value: int) -> void: pass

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
