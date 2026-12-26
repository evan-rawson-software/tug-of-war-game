# The pictures under the minimap (minimap.gd), each taken once and kept until what it shows changes:
#   ground   the battlefield itself, photographed from straight above: this battle's grass, woods, camps and road, a twist's scorched
#            strip, and your base as it stands, whatever its shape, with its buildings and the mine. Only what battle_field.gd and
#            base_board.gd name in map_parts() is in it, so no unit, tower, ghost or glow gets on the map. Then painted over as a
#            map the size of the minimap (map_ground.gdshader).
#   towers   each side's great tower as it looks now (battle_tower.gd: its level, its damage, its colours), seen from the front
# Without a display (headless) nothing is rendered and the map keeps its plain ground.
extends Node

const L := preload("res://godot/battle/battle_lane.gd")
const Tower := preload("res://godot/battle/battle_tower.gd")
const Ink := preload("res://godot/ink/ink.gd")
const LAYER := 1 << 19           # the render layer only this camera asks for (ink_tone.gdshaderinc INK_MAP)
const GROUND := preload("res://godot/battle_ui/shaders/map_ground.gdshader")
const TOWER_PX := Vector2i(96, 144)

var view                         # battle_view.gd
var area := Rect2(-50, -33, 90, 66)   # the ground in the photograph (x, z): all that shows on the turned map, corners too
var ground: SubViewport
var painted: SubViewport          # and painted over
var paint: ShaderMaterial
var _sheet: ColorRect
var _wet := 0                    # frames until the paint follows the photograph
var tower_vp: Array = []         # a SubViewport a side
var _cam: Camera3D
var _body: Array = []            # each tower's model in its own little world: [its mesh, the camera, the light]
var _shown: Array = ["", ""]
var _flat := RenderingServer.get_current_rendering_method() == "gl_compatibility"   # it lights the same scene darker than Forward+
var _off := DisplayServer.get_name() == "headless"

func _ready() -> void:
	paint = ShaderMaterial.new(); paint.shader = GROUND
	set_process(false)
	if _off: return
	ground = SubViewport.new(); ground.name = "Ground"
	ground.render_target_update_mode = SubViewport.UPDATE_DISABLED
	ground.msaa_3d = Viewport.MSAA_2X
	ground.positional_shadow_atlas_size = 0
	add_child(ground)
	_cam = Camera3D.new(); _cam.name = "Above"
	_cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	_cam.near = 1.0; _cam.far = 90.0
	_cam.cull_mask = LAYER
	_cam.environment = _light()
	ground.add_child(_cam)
	paint.set_shader_parameter("photo", ground.get_texture())
	painted = SubViewport.new(); painted.name = "Painted"
	painted.disable_3d = true
	painted.render_target_update_mode = SubViewport.UPDATE_DISABLED
	add_child(painted)
	_sheet = ColorRect.new(); _sheet.material = paint; painted.add_child(_sheet)
	for i in 2: _tower_world(i)

# the battle's light (battle_view.gd world()) without its fog and glow; a battlefield can change it (battle/lands/land.gd map_light)
func _light() -> Environment:
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR; env.background_color = Color("#4d7a22")
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("#f2d6ac"); env.ambient_light_energy = 0.55
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC; env.tonemap_white = 1.6; env.tonemap_exposure = 1.25 if _flat else 0.92
	return env

# how the ground lies under a map of this size (px): back turns a place on the map into one on the ground (x, z)
func lay(size: Vector2, back: Transform2D) -> void:
	area = back * Rect2(Vector2.ZERO, size)
	area = area.grow(1.0)
	var t := Transform2D(0.0, Vector2.ONE / area.size, 0.0, -area.position / area.size) * back
	paint.set_shader_parameter("px", size)
	paint.set_shader_parameter("to_x", t.x); paint.set_shader_parameter("to_y", t.y); paint.set_shader_parameter("to_0", t.origin)
	paint.set_shader_parameter("dab", size.y / 172.0 * 1.5)
	if _off: return
	painted.size = Vector2i(size.ceil()); _sheet.size = size
	painted.render_target_update_mode = SubViewport.UPDATE_ONCE

func _process(_dt: float) -> void:
	_wet -= 1
	if _wet > 0: return
	set_process(false)
	paint.set_shader_parameter("lit", true)
	painted.render_target_update_mode = SubViewport.UPDATE_ONCE

func _tower_world(i: int) -> void:
	var vp := SubViewport.new(); vp.name = "Tower%d" % i
	vp.size = TOWER_PX; vp.transparent_bg = true; vp.own_world_3d = true; vp.msaa_3d = Viewport.MSAA_4X
	vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	add_child(vp)
	var env := Environment.new()
	env.background_mode = Environment.BG_CLEAR_COLOR
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("#ffe9c8"); env.ambient_light_energy = 0.75 if _flat else 0.5
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	var we := WorldEnvironment.new(); we.environment = env; vp.add_child(we)
	var sun := DirectionalLight3D.new(); sun.light_energy = 1.7 if _flat else 1.15; sun.light_color = Color("#fff0d0"); vp.add_child(sun)
	sun.look_at_from_position(Vector3(-6, 9, 9), Vector3.ZERO)
	var cam := Camera3D.new(); cam.projection = Camera3D.PROJECTION_ORTHOGONAL; vp.add_child(cam)
	var mi := MeshInstance3D.new(); vp.add_child(mi)
	_body.append([mi, cam, env])
	tower_vp.append(vp)

# the ground again, k texels to a metre
func take_ground(k: float) -> void:
	if _off or view == null: return
	ground.world_3d = view.get_world_3d()
	var c := area.get_center()
	_cam.size = area.size.y
	_cam.transform = Transform3D(Basis(Vector3.RIGHT, Vector3.FORWARD, Vector3.UP), Vector3(c.x, 60, c.y))
	var px := (area.size * clampf(k, 6.0, 16.0)).ceil()
	if ground.size != Vector2i(px): ground.size = Vector2i(px)
	var parts: Array = view.field.map_parts()
	for b in view.get_children(): if b != view.field and b.has_method("map_parts"): parts.append_array(b.map_parts())      # every player's base
	for p in parts: _mark(p)
	_cam.environment = _light()
	if view.field.has_method("map_light"): view.field.map_light(_cam.environment)
	Ink.tone(_cam.environment, true)
	_cam.make_current()
	ground.render_target_update_mode = SubViewport.UPDATE_ONCE
	_wet = 2
	set_process(true)

# a top roll's gems and light (unit_looks.gd) stay off the map: they turn to the battle's camera, and seen from straight above
# the light would smear across the whole field
static func _mark(n: Node) -> void:
	if n.is_in_group("off_map"): return
	if n is VisualInstance3D: n.layers |= LAYER
	for c in n.get_children(): _mark(c)

# a side's tower as it stands on the lane; does nothing while it looks the same
func take_tower(i: int, tw) -> void:
	if _off or tw == null or tw.level < 0: return
	var key := "%d|%d|%s|%s|%s" % [tw.level, tw.stage, tw.T.main, tw._art, tw.kind]
	if key == _shown[i]: return
	_shown[i] = key
	var mi: MeshInstance3D = _body[i][0]
	for k in mi.get_surface_override_material_count(): mi.set_surface_override_material(k, null)
	Tower.dress(mi, Tower.look(tw.level, tw.stage, tw.T, i, 0, "", tw.kind))
	Ink.grade(_body[i][2], _body[i][1], tw._art == "ink")
	var box := mi.get_aabb()
	var cam: Camera3D = _body[i][1]
	var h := maxf(box.size.y * 1.08, box.size.x * 1.5)
	cam.size = maxf(h, 5.0)
	var mid := Vector3(0, cam.size * 0.44, 0)
	var dir := Vector3(-0.35 if i == 0 else 0.35, 0.42, 1.0).normalized()
	cam.position = mid + dir * 30.0
	cam.look_at(mid, Vector3.UP)
	tower_vp[i].render_target_update_mode = SubViewport.UPDATE_ONCE
