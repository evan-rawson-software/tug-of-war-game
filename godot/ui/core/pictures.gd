# Building pictures for the cards (docs/cards.md "Pictures"): each building's miniature rendered once into a
# transparent picture at the cards' camera angle (34 degrees down, 38 around), cached by its look. picture(def) returns
# a texture at once; it is blank until its turn comes (one per frame), then filled in place, so cards that show it
# update by themselves. An enemy's building (foe) wears the enemy's colour, as its model does in the battle. In a headless run nothing is drawn and the pictures stay blank.
extends Node

const Minis := preload("res://godot/ui/core/minis.gd")
const Shape := preload("res://godot/battle_ui/building_shape.gd")
const SIZE := Vector2i(256, 224)

var _vp: SubViewport
var _cam: Camera3D
var _env: Environment
var _holder: Node3D
var _cache := {}       # look key -> ImageTexture
var _queue: Array = [] # [key, def, foe]
var _busy := false
var headless := false

func _ready() -> void:
	headless = DisplayServer.get_name() == "headless"
	_vp = SubViewport.new()
	_vp.size = SIZE
	_vp.transparent_bg = true
	_vp.own_world_3d = true
	_vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	_vp.msaa_3d = Viewport.MSAA_4X
	add_child(_vp)
	var env := Environment.new(); _env = env
	env.background_mode = Environment.BG_CLEAR_COLOR
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("#f6e4c4")
	env.ambient_light_energy = 0.5
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	var we := WorldEnvironment.new(); we.environment = env; _vp.add_child(we)
	var sun := DirectionalLight3D.new(); sun.light_energy = 1.5; sun.light_color = Color("#fff0d0")
	_vp.add_child(sun)
	sun.look_at_from_position(Vector3(-6, 14, 9), Vector3.ZERO)
	_cam = Camera3D.new(); _cam.fov = 30; _vp.add_child(_cam)
	_holder = Node3D.new(); _vp.add_child(_holder)

# your own number among the sides (player_colors.gd): in a co-op run your player's, so that a card has the colour its building will have
func mine() -> int:
	var r = get_parent().get("run") if is_inside_tree() else null
	return Minis.BM.Ink.Players.of(int(r.coop.me), int(r.coop.n)) if r is Dictionary and r.get("coop") is Dictionary else 0

# whose: whose colours it wears, yours unless you say
func picture(def: Dictionary, foe := false, whose := -1) -> Texture2D:
	if whose < 0: whose = mine()
	var k: String = Minis.look_key(def) + ("|foe " + Minis.BM.TEAM[1] if foe else ("|%d" % whose if whose else ""))   # the colour itself: the Team colours setting changes it
	if _cache.has(k):
		return _cache[k]
	var img := Image.create(SIZE.x, SIZE.y, false, Image.FORMAT_RGBA8)
	var t := ImageTexture.create_from_image(img)
	_cache[k] = t
	if not headless:
		_queue.append([k, def, 1 if foe else whose])
		if not _busy:
			_run.call_deferred()
	return t

func pending() -> int:
	return _queue.size() + (1 if _busy else 0)

func _run() -> void:
	if _busy:
		return
	_busy = true
	# from a deferred call the camera's new place only reaches the renderer next frame: the first picture came out as a
	# close-up of a plank. Starting on a fresh frame draws it right.
	await get_tree().process_frame
	while not _queue.is_empty():
		var job: Array = _queue.pop_front()
		for c in _holder.get_children():
			c.queue_free()
		var m := Minis.model(job[1], {"no_guard": true}.merged({"team": job[2]} if job[2] else {}))   # the cards leave out the unit at the door
		_holder.add_child(m)
		Minis.BM.Ink.grade(_env, _cam, Minis.BM.art() == "ink")
		var w := float(job[1].get("w", 1)); var h := float(job[1].get("h", 1))
		var top := float(m.get_meta("height", 2.0))
		var size := maxf(maxf(w, h) * 1.15, top * 0.9)
		var el := deg_to_rad(34.0); var az := deg_to_rad(38.0)
		var d := size * 1.62 + 0.5
		var target := Vector3(0, top * 0.4, 0)
		if m.has_meta("tops"):
			var f := Shape.frame(job[1], Minis.BM.tops_seen(m, job[1]), az, el, _cam.fov, float(SIZE.x) / SIZE.y)
			target = f[0]; d = f[1] * 1.13
		_cam.position = target + Vector3(sin(az) * cos(el), sin(el), cos(az) * cos(el)) * d
		_cam.look_at(target)
		_vp.render_target_update_mode = SubViewport.UPDATE_ONCE
		await RenderingServer.frame_post_draw
		var img := _vp.get_texture().get_image()
		if img:
			(_cache[job[0]] as ImageTexture).set_image(img)
		await get_tree().process_frame
	for c in _holder.get_children():
		c.queue_free()
	_busy = false
