# Pictures of the building models for the shelf cards and the details panel (docs/cards.md "Pictures": each model
# rendered once into a transparent picture at the same angle, 34° down and 38° around, and cached). One small
# SubViewport with its own world renders them one at a time; get(def) returns the picture or null until it's ready,
# and `ready_one` fires when a new one is done. Without a display (headless) nothing is rendered.
extends Node

const BM := preload("res://godot/battle_ui/building_models.gd")
const Shape := preload("res://godot/battle_ui/building_shape.gd")

signal ready_one(id: String)

static var _cache := {}
var _queue := []
var _busy := false
var _vp: SubViewport
var _cam: Camera3D
var _env: Environment
var _holder: Node3D

func _ready() -> void:
	if DisplayServer.get_name() == "headless": return
	_vp = SubViewport.new()
	_vp.size = Vector2i(240, 200)
	_vp.transparent_bg = true
	_vp.own_world_3d = true
	_vp.msaa_3d = Viewport.MSAA_4X
	_vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	add_child(_vp)
	var env := Environment.new(); _env = env
	env.background_mode = Environment.BG_CLEAR_COLOR
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("#f6e4c4"); env.ambient_light_energy = 0.55
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	var we := WorldEnvironment.new(); we.environment = env; _vp.add_child(we)
	var sun := DirectionalLight3D.new(); sun.light_energy = 1.35; sun.light_color = Color("#fff0d0")
	_vp.add_child(sun); sun.look_at_from_position(Vector3(-6, 14, 9), Vector3.ZERO)
	var fill := DirectionalLight3D.new(); fill.light_energy = 0.35; fill.light_color = Color("#c9d8ff")
	_vp.add_child(fill); fill.look_at_from_position(Vector3(8, 5, -6), Vector3.ZERO)
	_cam = Camera3D.new(); _cam.fov = 30; _vp.add_child(_cam); _cam.current = true
	_holder = Node3D.new(); _vp.add_child(_holder)

func key_of(def: Dictionary) -> String:
	return "%s|%s|%d|%d|%s" % [def.get("base", def.id), def.element, int(def.w), int(def.h), BM.art()]

func get_tex(def: Dictionary) -> Texture2D:
	var k := key_of(def)
	if _cache.has(k): return _cache[k]
	if _vp == null: return null
	if not _queue.has(def): _queue.append(def)
	if not _busy: _run()
	return null

func _run() -> void:
	_busy = true
	while _queue.size():
		var def: Dictionary = _queue.pop_front()
		var k := key_of(def)
		if _cache.has(k): continue
		for c in _holder.get_children(): c.queue_free()
		# as the card pictures: without the unit at the door
		var m := BM.model(def, {"lv": 1, "no_guard": true})
		_holder.add_child(m)
		BM.Ink.grade(_env, _cam, BM.art() == "ink")
		# frame it: the shape and its height, seen from 34° down and 38° around
		var el := deg_to_rad(34.0); var az := deg_to_rad(38.0)
		var f := Shape.frame(def, BM.tops_seen(m, def), az, el, _cam.fov, float(_vp.size.x) / _vp.size.y)
		var tgt: Vector3 = f[0]; var d: float = f[1] * 1.13
		_cam.position = tgt + Vector3(sin(az) * cos(el), sin(el), cos(az) * cos(el)) * d
		_cam.look_at(tgt, Vector3.UP)
		_vp.render_target_update_mode = SubViewport.UPDATE_ONCE
		await RenderingServer.frame_post_draw
		await RenderingServer.frame_post_draw
		var img := _vp.get_texture().get_image()
		if img and not img.is_empty():
			img.generate_mipmaps()
			_cache[k] = ImageTexture.create_from_image(img)
			_cache[k].set_meta("used", img.get_used_rect())   # the building without the empty room round it (damage_list.gd)
			ready_one.emit(def.id)
	_busy = false
