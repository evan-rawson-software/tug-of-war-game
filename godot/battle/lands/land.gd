# What stands between the first field, battle_field.gd, and the battlefield of today (ink/field.gd): a frame of its own, so that the lane is
# the same to draw whatever its length. The towers, the team colours, the minimap and the twists go on working.
#
# x 0 is the middle of the lane, so it always runs from -half_len() to half_len(); this node stands at the lane's middle in the world
# (co-op's lane is longer at the enemy's end). Everything a battlefield draws, base_box and edge() are in that frame. Shaders that read a
# world position must take the node's x off again (mid(), 0 in solo). The towers are in the world.
extends "res://godot/battle/battle_field.gd"

var view                     # battle_view.gd: view.camera, view.fx
var here: String             # this battlefield's folder
var calm := false            # Calm effects: hold still what drifts, bobs or flickers
var _world_box := Rect2()

func _init() -> void:
	here = (get_script() as Script).resource_path.get_base_dir() + "/"

# ---------- what a battlefield fills in ----------
func style_world(_env: Environment, _sun: DirectionalLight3D) -> void: pass   # light, sky, tonemap, glow; once
func style_fog(_env: Environment, _thick: bool) -> void: pass                  # at every battle's start; thick: the Thick Fog twist
func tick(_dt: float) -> void: pass                                            # every frame
func set_calm(on: bool) -> void: calm = on
# the base's floor (battle_ui/shaders/base_ground.gdshader): set its tones, or give it another shader with the same uniforms
func court(_m: ShaderMaterial) -> void: pass
# the light of the minimap's picture from above (battle_ui/map_pictures.gd)
func map_light(_env: Environment) -> void: pass

# ---------- the lane, in the battlefield's frame ----------
func half_len() -> float: return (foe_x - L.TOWER_X[0]) / 2.0
func half_wide() -> float: return lane_half * L.SZ      # half the width units walk on
func mid() -> float: return (foe_x + L.TOWER_X[0]) / 2.0
func _beyond(x: float) -> float: return absf(x) - half_len()
func reach(x: float, side: int) -> float: return edge(x - mid(), side)
func to_world(p: Vector3) -> Vector3: return p + Vector3(mid(), 0, 0)      # smokers and fx want this

func place_base(r: Rect2) -> void:
	_world_box = r
	set_base_box(Rect2(r.position - Vector2(mid(), 0), r.size) if r.has_area() else r)

func set_lane(lh: float, x1: float) -> void:
	if is_equal_approx(lh, lane_half) and is_equal_approx(x1, foe_x): return
	lane_half = lh; foe_x = x1
	position.x = mid()
	towers[1].position.x = x1
	place_base(_world_box)
	_lane_changed()
	_seed = -1

# the lane has another size: what was made for the old one goes (build_scenery comes next)
func _lane_changed() -> void: _build_road()

func _build_tower(i: int) -> Node3D:
	var tw = super._build_tower(i)
	tw.top_level = true       # it stands in the world, not in this node's frame
	return tw

func set_scorch(half: float) -> void:
	super.set_scorch(half)
	if _scorch: _scorch.position.x = 0.0

func set_chasm(n: int, cols := []) -> void:
	super.set_chasm(n, cols)
	for c in _chasms: c.position.x = 0.0

# ---------- helpers ----------
# a painting of the battlefield's own folder. LAND_RAW=1 (the picture tool) loads every file of it afresh, with no import. A computer without
# a graphics card reads the paintings themselves too, where it has the project (LAND_RAW=0: not): it takes seconds a frame over the compressed ones
static var _pngs := {}
static var raw := OS.get_environment("LAND_RAW") == "1"
static var plain := raw or (OS.get_environment("LAND_RAW") != "0" and OS.has_feature("editor") and RenderingServer.get_video_adapter_type() == RenderingDevice.DEVICE_TYPE_CPU)
func png(name_: String) -> Texture2D:
	var p := here + name_
	if not plain and ResourceLoader.exists(p): return load(p)
	if not _pngs.has(p):
		var img := Image.load_from_file(ProjectSettings.globalize_path(p))
		img.generate_mipmaps()
		_pngs[p] = ImageTexture.create_from_image(img)
	return _pngs[p]
static func forget() -> void: _pngs.clear()

func shader_mat(file: String, params := {}) -> ShaderMaterial:
	var m := ShaderMaterial.new(); m.shader = ResourceLoader.load(here + file, "", ResourceLoader.CACHE_MODE_IGNORE if raw else ResourceLoader.CACHE_MODE_REUSE)
	for k in params: m.set_shader_parameter(k, params[k])
	return m

func mesh_node(m: Mesh, mat: Material, shadow := false, parent: Node = self) -> MeshInstance3D:
	var mi := MeshInstance3D.new(); mi.mesh = m
	if mat: mi.material_override = mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if shadow else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(mi)
	return mi

# many copies of one mesh in one draw call. cols (optional): a Color each, read as COLOR in the shader
func scatter(m: Mesh, mat: Material, xfs: Array, shadow := true, cols := [], parent: Node = self) -> MultiMeshInstance3D:
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = cols.size() > 0
	mm.mesh = m; mm.instance_count = xfs.size()
	for i in xfs.size():
		mm.set_instance_transform(i, xfs[i])
		if cols.size(): mm.set_instance_color(i, cols[i])
	var mi := MultiMeshInstance3D.new(); mi.multimesh = mm
	if mat: mi.material_override = mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if shadow else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(mi)
	return mi
