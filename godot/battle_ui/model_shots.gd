# Pictures of the building models for the shelf cards and the details panel (docs/cards.md "Pictures": each model
# rendered once into a transparent picture at the same angle, 34° down and 38° around, and cached). One small
# SubViewport with its own world renders them one at a time; get(def) returns the picture or null until it's ready,
# and `ready_one` fires when a new one is done. Without a display (headless) nothing is rendered.
# get_unit(def, side) is the same for the unit a building sends out, head and shoulders in its side's colours (damage_list.gd).
extends Node

const BM := preload("res://godot/battle_ui/building_models.gd")
const Shape := preload("res://godot/battle_ui/building_shape.gd")
const Portrait := preload("res://godot/battle_ui/portrait.gd")
const L := preload("res://godot/battle/battle_lane.gd")

signal ready_one(id: String)

const WHOLE := {"Dawn Cannon": 2.0, "Harpoon Cannon": 2.2, "Shellback": 4.6}   # no face to speak of: shown whole, from this many times their height

static var _cache := {}
var _queue := []
var _busy := false
var mine := 0          # your own number among the sides: 0, or in co-op your player's
var _vp: SubViewport
var _cam: Camera3D
var _env: Environment
var _holder: Node3D
var units              # the battle's units (battle_units.gd), whose models the units' pictures show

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

func key_of(def: Dictionary, side := 0) -> String:
	return "%s|%s|%d|%d|%s|%d" % [def.get("base", def.id), def.element, int(def.w), int(def.h), BM.art(), side]

# side: whose colours it wears, yours unless you say; in co-op a player's (player_colors.gd)
func get_tex(def: Dictionary, side := mine) -> Texture2D:
	var k := key_of(def, side)
	if _cache.has(k): return _cache[k]
	if _vp == null: return null
	if not _queue.any(func(q): return q.picture == k): _queue.append({"picture": k, "id": def.id, "def": def, "side": side})
	if not _busy: _run()
	return null

func get_unit(def: Dictionary, side: int) -> Texture2D:
	if units == null: return null
	var k := "u|%s|%s|%d|%s|%s" % [def.unit.name, def.element, side, units.safe_teams, BM.art()]
	if _cache.has(k): return _cache[k]
	if _vp == null: return null
	var job := {"picture": k, "id": def.id, "unit": def.unit, "element": def.element, "side": side}
	if not _queue.any(func(q): return q.picture == k): _queue.append(job)
	if not _busy: _run()
	return null

func _aim_unit(u: Dictionary) -> void:
	var kd = units.kind(units.slug_of(u.unit))
	var n := Portrait.unit_model(units, kd, u.side, Color(L.ECOL.get(u.element, "#b8b2a8")))
	n.rotation.y = deg_to_rad(28.0)
	_holder.add_child(n)
	var ap: AnimationPlayer = n.find_child("AnimationPlayer", true, false)
	if ap: ap.play("idle"); ap.advance(0.0)
	# the head in the middle, closer than the console's portrait: it is shown the size of a word
	var tgt := Vector3(0, kd.top * 0.72, 0); var d: float = kd.top * 0.85 + 0.4
	var sk: Skeleton3D = n.find_child("Skeleton3D", true, false)
	var h := sk.find_bone("head") if sk else -1
	if h >= 0:
		var at := sk.get_bone_global_pose(h).origin
		tgt = n.basis * Vector3(at.x, minf(at.y, kd.top * 0.9), at.z); d += maxf(0.0, at.z) * 0.6
	if WHOLE.has(u.unit.name):
		tgt = Vector3(0, kd.top * 0.45, 0); d = kd.top * WHOLE[u.unit.name]
	var az := deg_to_rad(20.0); var el := deg_to_rad(8.0)
	_cam.position = tgt + Vector3(sin(az) * cos(el), sin(el), cos(az) * cos(el)) * d
	_cam.look_at(tgt, Vector3.UP)

func _aim_building(def: Dictionary, side: int) -> void:
	# as the card pictures: without the unit at the door
	var m := BM.model(def, {"lv": 1, "no_guard": true, "team": side})
	_holder.add_child(m)
	# frame it: the shape and its height, seen from 34° down and 38° around
	var el := deg_to_rad(34.0); var az := deg_to_rad(38.0)
	var f := Shape.frame(def, BM.tops_seen(m, def), az, el, _cam.fov, float(_vp.size.x) / _vp.size.y)
	var tgt: Vector3 = f[0]; var d: float = f[1] * 1.13
	_cam.position = tgt + Vector3(sin(az) * cos(el), sin(el), cos(az) * cos(el)) * d
	_cam.look_at(tgt, Vector3.UP)

func _run() -> void:
	_busy = true
	while _queue.size():
		var job: Dictionary = _queue.pop_front()
		var k: String = job.picture
		if _cache.has(k): continue
		for c in _holder.get_children(): _holder.remove_child(c); c.queue_free()
		BM.Ink.grade(_env, _cam, BM.art() == "ink")
		if job.has("def"): _aim_building(job.def, job.side)
		else: _aim_unit(job)
		_vp.render_target_update_mode = SubViewport.UPDATE_ONCE
		await RenderingServer.frame_post_draw
		await RenderingServer.frame_post_draw
		var img := _vp.get_texture().get_image()
		if img and not img.is_empty():
			img.generate_mipmaps()
			_cache[k] = ImageTexture.create_from_image(img)
			if job.has("def"): _cache[k].set_meta("used", img.get_used_rect())   # the building without the empty room round it (damage_list.gd)
			ready_one.emit(job.id)
	_busy = false
