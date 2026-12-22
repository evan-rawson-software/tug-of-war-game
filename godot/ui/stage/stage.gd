# The 3D stage behind every menu and run screen (src/screens3d.js): one world, one camera, one scene at a time.
# show(name, data) builds a scene: title (the lane, both towers, armies marching), map (the Campaign Diorama, see
# map3d.gd), war (the war table for the loadout), spoils (rewards on pedestals), market (Wayfarer's Market stalls),
# event (a stone circle), anvil (the Tempering Anvil's forge), end (a fallen tower and the winner's banners).
# Scenes reuse the battle view's painted kit and props (godot/battle/), so menus and battles share one look.
extends Node3D

const Kit := preload("res://godot/battle/battle_kit.gd")
const Field := preload("res://godot/battle/battle_field.gd")
const Minis := preload("res://godot/ui/core/minis.gd")
const Pal := preload("res://godot/ui/theme/palette.gd")
const Map3D := preload("res://godot/ui/stage/map3d.gd")
const GD := preload("res://godot/sim/game_data.gd")
const BM := preload("res://godot/battle_ui/building_models.gd")

const P := Field.P
const TEAM := [{"main": "#3d6fd6", "trim": "#263f7d", "glow": "#8fd0ff"}, {"main": "#cc4538", "trim": "#7c2a22", "glow": "#ffb27a"}]

var env: Environment
var sun: DirectionalLight3D
var camera: Camera3D
var scene_name := ""
var scene_key := ""
var map: Map3D = null           # the map scene while it shows
var _root: Node3D
var _bf: Node3D                 # a battle field node used only for its prop builders (never added to the tree)
var _t := 0.0
var _anim: Array = []           # [node, kind, data]
var _view := {}
var _user_az := 0.0
var _flame_mats: Array = []
var _art := ""                     # the art set the scene was built in (a switch builds it again)
var _last := []                    # the scene shown: [name, data, key]
var _we: WorldEnvironment          # leaves the tree while a battle shows: one world, one environment (the battle's)

func _ready() -> void:
	_bf = Field.new()
	# Settings > Debug switched the art set: the scene showing is built again in it (its towers and buildings)
	var gs := get_node_or_null("/root/GameSettings")
	if gs and gs.has_signal("changed"):
		gs.changed.connect(func(sec):
			if sec == "debug" and visible and _last.size() == 3 and _art != BM.art(): show_scene(_last[0], _last[1], _last[2]))
	env = Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color("#c8b88f")
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("#f6e4c4")
	env.ambient_light_energy = 0.45
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.tonemap_exposure = 0.95
	env.tonemap_white = 1.6
	env.fog_enabled = true
	env.fog_mode = Environment.FOG_MODE_DEPTH
	env.fog_light_color = Color("#c8b88f")
	env.fog_depth_begin = 30.0
	env.fog_depth_end = 70.0
	env.glow_enabled = true
	env.glow_intensity = 0.6
	env.glow_bloom = 0.05
	env.glow_hdr_threshold = 0.9
	env.glow_blend_mode = Environment.GLOW_BLEND_MODE_SOFTLIGHT
	env.adjustment_enabled = true
	env.adjustment_contrast = 1.05
	env.adjustment_saturation = 1.05
	_we = WorldEnvironment.new(); _we.environment = env; add_child(_we)
	sun = DirectionalLight3D.new()
	sun.light_color = Color("#fff0d0")
	sun.light_energy = 1.45
	sun.shadow_enabled = true
	sun.shadow_opacity = 0.6
	sun.shadow_blur = 1.5
	sun.directional_shadow_max_distance = 60.0
	add_child(sun)
	sun.look_at_from_position(Vector3(-6, 14, 9), Vector3.ZERO)
	camera = Camera3D.new(); camera.fov = 40; camera.near = 0.1; camera.far = 300
	add_child(camera)
	camera.current = true
	_root = Node3D.new(); add_child(_root)
	for c in ["#ff9a3c", "#ffe07a"]:
		var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.albedo_color = Color(c)
		_flame_mats.append(m)

func _exit_tree() -> void:
	if is_instance_valid(_bf): _bf.free()
	if is_instance_valid(_we) and _we.get_parent() == null: _we.free()

func calm() -> bool:
	var g := get_node_or_null("/root/GameSettings")
	return g != null and g.calm()

# ---------- showing a scene ----------
# key: when the same name and key show again the scene stays (only its data is refreshed where it can be)
func show_scene(name: String, data := {}, key := "") -> void:
	visible = true
	if _we and _we.get_parent() == null: add_child(_we)
	camera.current = true
	if name == scene_name and key != "" and key == scene_key and _art == BM.art():
		if map and name == "map": map.refresh(data)
		return
	clear()
	scene_name = name
	scene_key = key
	_art = BM.art()
	_last = [name, data, key]
	_user_az = 0.0
	match name:
		"title": _title(data)
		"map": _map(data)
		"war": _war(data)
		"spoils": _spoils(data)
		"market": _market(data)
		"event": _event(data)
		"anvil": _anvil(data)
		"end": _end(data)
		"camp": _camp(data)
		_: _title(data)

func clear() -> void:
	for c in _root.get_children():
		c.queue_free()
	_anim.clear()
	map = null
	scene_name = ""
	scene_key = ""

# while a battle runs, the stage steps aside: hidden, its camera off and its environment out of the shared world
func hide_stage() -> void:
	clear()
	visible = false
	camera.current = false
	if _we and _we.get_parent() == self: remove_child(_we)

func _process(dt: float) -> void:
	_t += dt
	var still := calm()
	for a in _anim:
		var n: Node3D = a[0]
		if not is_instance_valid(n): continue
		match a[1]:
			"bob":
				n.position.y = a[2] + (0.0 if still else sin(_t * 2.0 + n.get_instance_id() % 7) * 0.08)
				if not still: n.rotation.y = _t * 0.6
			"spin":
				if not still: n.rotation.y = _t * a[2]
			"flame":
				n.scale.y = 1.0 + (0.0 if still else sin(_t * 13.0 + a[2]) * 0.15)
			"march":
				_march(n, a[2])
			"model":
				Minis.animate(n, _t, still)
			"orbit":
				if not still:
					n.position = a[2] + Vector3(sin(_t * 0.7 + a[3]), sin(_t * 1.3 + a[3]) * 0.25, cos(_t * 0.7 + a[3])) * 0.35
	if map:
		map.tick(dt, still)
	elif not _view.is_empty():
		_place_cam(still)

# an orbit view: target, distance, elevation and turn in degrees, idle sway
func set_view(v: Dictionary) -> void:
	_view = {"t": Vector3.ZERO, "dist": 12.0, "el": 38.0, "az": 0.0, "sway": 4.0, "fitw": 1.25}
	_view.merge(v, true)
	_place_cam(true)

func turn(dx: float) -> void:
	_user_az = clampf(_user_az + dx, -35, 35)

func _place_cam(still: bool) -> void:
	var vp := get_viewport().get_visible_rect().size
	var asp := vp.x / maxf(1.0, vp.y)
	var k := maxf(1.0, float(_view.fitw) / asp)
	var d: float = _view.dist * k
	var el := deg_to_rad(_view.el)
	var az := deg_to_rad(_view.az + _user_az + (0.0 if still else sin(_t * 0.25) * _view.sway))
	var t: Vector3 = _view.t
	camera.position = t + Vector3(sin(az) * cos(el), sin(el), cos(az) * cos(el)) * d
	camera.look_at(t)

# ---------- building blocks ----------
func _mesh(K) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	m.mesh = K.bake()
	_root.add_child(m)
	return m

func _ground(size: Vector2, hex: String, k: String, rep: Vector2, y := 0.0, at := Vector3.ZERO) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	var pm := PlaneMesh.new(); pm.size = size
	m.mesh = pm
	m.material_override = Kit.material(hex, k, rep)
	m.position = at + Vector3(0, y, 0)
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_root.add_child(m)
	return m

func _sky(bg: String, fog0: float, fog1: float, amb := 0.45, sun_e := 1.45) -> void:
	env.background_color = Color(bg)
	env.fog_light_color = Color(bg)
	env.fog_depth_begin = fog0
	env.fog_depth_end = fog1
	env.ambient_light_energy = amb
	sun.light_energy = sun_e

func _flames(at: Vector3, s := 1.0, light := true) -> void:
	var f := Node3D.new(); f.position = at; _root.add_child(f)
	for j in 2:
		var c := MeshInstance3D.new(); c.mesh = Kit.cone(0.28, 0.9, 6); c.material_override = _flame_mats[j]
		c.scale = Vector3.ONE * (0.32 if j else 0.45) * s; c.position.y = 0.1 * s
		c.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		f.add_child(c)
	_anim.append([f, "flame", randf() * 6])
	if not light: return
	var l := OmniLight3D.new(); l.light_color = Color("#ffb05a"); l.light_energy = 1.4 * s; l.omni_range = 6.0 * s
	l.position = at + Vector3(0, 0.6, 0); _root.add_child(l)

# a keep at the kit's current place: with Warband art the Warband tower (building_models.gd tower_mesh, the demo's
# warbandTower) with its torches lit and the side's crystal bobbing over its cradle; else the drawn keep, into the kit
func _keep(K, T: Dictionary) -> void:
	var xf: Transform3D = K.top()
	var W := BM.tower_mesh(T.main, xf)
	if W.is_empty():
		_bf.tower(K, T)
		return
	var m := MeshInstance3D.new(); m.name = "Keep"; m.mesh = W.mesh; _root.add_child(m)
	var sc := xf.basis.get_scale().x
	for p in W.torches: _flames(p, sc / 0.8, false)
	_gem(xf * Vector3(0, W.crystal, 0), T.glow, 1.4 * sc)

# a prop from the battle field's builders, placed at pos with a turn
func _prop(fn: String, pos: Vector3, rot := 0.0, s := 1.0, args := [], seed_v := 1) -> void:
	var K := Kit.new(seed_v)
	K.push(pos, Vector3(0, rot, 0), Vector3.ONE * s)
	_bf.callv(fn, [K] + args)
	K.pop()
	_mesh(K)

func _trees(n: int, area: Rect2, ok: Callable, seed_v: int, kinds := ["round_tree", "pine", "birch"]) -> void:
	var K := Kit.new(seed_v)
	var r := Kit.rng(seed_v + 9)
	var placed := 0
	var tries := 0
	while placed < n and tries < n * 30:
		tries += 1
		var x: float = area.position.x + r.call() * area.size.x
		var z: float = area.position.y + r.call() * area.size.y
		if not ok.call(x, z): continue
		placed += 1
		K.push(Vector3(x, 0, z), Vector3(0, r.call() * TAU, 0))
		_bf.call(kinds[int(r.call() * kinds.size()) % kinds.size()], K)
		K.pop()
	_mesh(K)

func _mini(def: Dictionary, pos: Vector3, rot := 0.0, s := 1.0, o := {}) -> Node3D:
	var m := Minis.model(def, o)
	m.position = pos
	m.rotation.y = rot
	# the scenes leave room for about 2.5 tiles each: longer shapes are drawn smaller
	m.scale = Vector3.ONE * s * minf(1.0, 2.5 / maxf(float(def.get("w", 1)), float(def.get("h", 1))))
	_root.add_child(m)
	var cr := m.get_node_or_null("Crystal")
	if cr:
		_anim.append([cr, "bob", cr.position.y])
	if m.get_meta("real", false):
		_anim.append([m, "model", 0])
	return m

func _soldier(team: int, pos: Vector3, rot: float, data: Dictionary) -> Node3D:
	var T: Dictionary = TEAM[team]
	var K := Kit.new(3 + team)
	K.add(Kit.capsule(0.2, 0.32, 7), T.main, "cloth", Vector3(0, 0.45, 0))
	K.add(Kit.ball(0.18, 8, 6), "#e9b48f", "cloth", Vector3(0, 0.92, 0))
	K.add(Kit.cone(0.2, 0.22, 8), P.steel, "metal", Vector3(0, 1.1, 0))
	K.add(Kit.box(0.08, 0.42, 0.32), T.trim, "wood", Vector3(0.22, 0.52, 0))
	K.add(Kit.box(0.04, 0.9, 0.04), P.woodD, "wood", Vector3(-0.22, 0.75, 0.05))
	K.add(Kit.cone(0.05, 0.16, 4), P.steel, "metal", Vector3(-0.22, 1.25, 0.05))
	var holder := Node3D.new()
	var m := MeshInstance3D.new(); m.mesh = K.bake(); holder.add_child(m)
	holder.position = pos; holder.rotation.y = rot
	_root.add_child(holder)
	if not data.is_empty():
		_anim.append([holder, "march", data])
	return holder

func _march(n: Node3D, d: Dictionary) -> void:
	var k: float = fmod(d.k + _t * 0.035, 1.0)
	var a: Vector3 = d.a
	var b: Vector3 = d.b
	var pos := a.lerp(b, k * 0.5) if d.s == 0 else b.lerp(a, k * 0.5)
	n.position = pos + d.side
	n.position.y = absf(sin(_t * 8.0 + d.j)) * 0.08

func _banner(pos: Vector3, hex: String, rot := 0.0, s := 1.0) -> void:
	_prop("banner", pos, rot, s, [hex], 5)

func _crowns(pos: Vector3, n := 14) -> void:
	var K := Kit.new(77)
	var r: Callable = K.r
	K.add(Kit.box(0.9, 0.5, 0.6), P.wood, "wood", pos + Vector3(0, 0.25, 0))
	K.add(Kit.box(0.94, 0.08, 0.64), P.gold, "metal", pos + Vector3(0, 0.46, 0))
	for i in n:
		K.add(Kit.cyl(0.11, 0.11, 0.03, 10), P.gold, "metal", pos + Vector3((r.call() - 0.5) * 1.6, 0.02 + r.call() * 0.05, 0.5 + (r.call() - 0.5) * 0.8), Vector3(r.call() * 0.4, 0, r.call() * 0.4))
	for i in 9:
		K.add(Kit.cyl(0.11, 0.11, 0.03, 10), P.gold, "metal", pos + Vector3((r.call() - 0.5) * 0.7, 0.52 + i * 0.012, (r.call() - 0.5) * 0.4))
	_mesh(K)

func _gem(pos: Vector3, hex: String, s := 1.0) -> Node3D:
	var m := MeshInstance3D.new()
	var oct := SphereMesh.new(); oct.radius = 0.32 * s; oct.height = 0.64 * s; oct.radial_segments = 4; oct.rings = 1
	m.mesh = oct
	m.scale = Vector3(1, 1.5, 1)
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(hex)
	mat.emission_enabled = true; mat.emission = Color(hex); mat.emission_energy_multiplier = 1.2
	mat.metallic = 0.3; mat.roughness = 0.2
	m.material_override = mat
	m.position = pos
	_root.add_child(m)
	_anim.append([m, "bob", pos.y])
	return m

func _pedestal(pos: Vector3, s := 1.0) -> void:
	var K := Kit.new(31)
	K.push(pos, Vector3.ZERO, Vector3.ONE * s)
	K.add(Kit.cyl(1.25, 1.4, 0.3, 12), P.stoneD, "stone", Vector3(0, 0.15, 0), Vector3.ZERO, Vector3.ONE, Vector2(4, 0.4))
	K.add(Kit.cyl(1.05, 1.15, 0.55, 12), P.stone, "stone", Vector3(0, 0.57, 0), Vector3.ZERO, Vector3.ONE, Vector2(4, 0.6))
	K.add(Kit.torus(1.08, 0.04, 16), P.gold, "metal", Vector3(0, 0.86, 0))
	K.pop()
	_mesh(K)

func _stall(pos: Vector3, rot: float, awning: String) -> void:
	var K := Kit.new(41)
	K.push(pos, Vector3(0, rot, 0))
	for sx in [-1, 1]:
		for sz in [-1, 1]:
			K.add(Kit.cyl(0.06, 0.07, 2.2, 6), P.woodD, "wood", Vector3(sx * 1.3, 1.1, sz * 0.7))
	K.add(Kit.box(2.8, 0.12, 1.5), P.wood, "wood", Vector3(0, 0.9, 0.05))
	K.add(Kit.box(2.6, 0.75, 1.3), P.woodD, "wood", Vector3(0, 0.45, 0.05))
	for i in 6:
		K.add(Kit.box(0.47, 0.06, 1.8), awning if i % 2 == 0 else P.cream, "cloth", Vector3(-1.18 + i * 0.47, 2.3, 0.1), Vector3(0.28, 0, 0))
	for i in 6:
		K.add(Kit.cone(0.24, 0.3, 3), awning if i % 2 == 0 else P.cream, "cloth", Vector3(-1.18 + i * 0.47, 2.05, 0.97), Vector3(PI, 0, 0), Vector3(1, 1, 0.3))
	K.pop()
	_mesh(K)

# ---------- scenes ----------
# TITLE: the two towers and the lane, little armies marching between them
func _title(_d: Dictionary) -> void:
	_sky("#c9b98f", 30, 75)
	_ground(Vector2(140, 140), P.grass, "grass", Vector2(28, 28))
	var ang := 0.62
	var dir := Vector3(cos(ang), 0, -sin(ang))
	var lane := _ground(Vector2(36, 4.2), P.dirt, "dirt", Vector2(9, 1), 0.012)
	lane.rotation.y = ang
	var A := dir * -14.0
	var B := dir * 14.0
	for i in 2:
		var K := Kit.new(17 + i * 31)
		K.push(A if i == 0 else B, Vector3(0, ang + (PI / 2 if i == 0 else -PI / 2), 0), Vector3.ONE * 0.62)
		_keep(K, TEAM[i])
		K.pop()
		_mesh(K)
	var ids := [["u_storm", "e_earth", "o_frost"], ["h_frost", "d_light", "h_shadow"]]
	GD.ensure()
	var perp := Vector3(dir.z, 0, -dir.x)
	for s in 2:
		for i in 3:
			var def = GD.DEF.get(ids[s][i], GD.BUILDINGS[0])
			var base := (B if s else A) + dir * ((-1 if s else 1) * (3.4 + i * 1.7))
			_mini(def, base + perp * (3.6 if i % 2 else -3.6), ang, 1.35, {"team": s})
	for s in 2:
		for j in 7:
			_soldier(s, Vector3.ZERO, ang + (-1 if s else 1) * PI / 2, {"k": j / 7.0, "s": s, "a": A, "b": B, "j": j, "side": perp * ((j % 5) - 2) * 0.35})
	var lane_ok := func(x: float, z: float) -> bool: return absf(z * cos(ang) + x * sin(ang)) > 5.0 and x * x + z * z < 900
	_trees(70, Rect2(-30, -30, 60, 60), lane_ok, 3)
	_prop("fire", A + perp * 5 + dir * 2, 0.0, 1.0, [], 7)
	_flames(A + perp * 5 + dir * 2 + Vector3(0, 0.15, 0))
	_prop("tent", A + perp * 7 + dir * -1, 0.5, 0.9, [TEAM[0].main], 8)
	_prop("tent", B - perp * 7 + dir * 1, -2.0, 0.9, [TEAM[1].main], 9)
	set_view({"t": Vector3(-6.5, 1.5, -3.0), "dist": 30.0, "el": 30.0, "az": -24.0, "sway": 6.0, "fitw": 1.3})

# the run map: the Campaign Diorama
func _map(d: Dictionary) -> void:
	_sky("#c8b88f", 24, 52, 0.5)
	map = Map3D.new()
	map.stage = self
	_root.add_child(map)
	map.build(d)

# WAR TABLE (loadout): your picks stand on the table as models, the enemy's banners face them
func _war(d: Dictionary) -> void:
	_sky("#3a2c22", 18, 40, 0.38, 1.1)
	var K := Kit.new(5)
	K.add(Kit.box(16, 0.6, 9), P.woodD, "wood", Vector3(0, -0.3, 0), Vector3.ZERO, Vector3.ONE, Vector2(4, 1))
	K.add(Kit.box(16.4, 0.18, 9.4), "#5a3b25", "wood", Vector3(0, -0.02, 0), Vector3.ZERO, Vector3.ONE, Vector2(4, 1))
	K.add(Kit.box(12, 0.02, 6.4), P.cream, "cloth", Vector3(0, 0.08, 0), Vector3.ZERO, Vector3.ONE, Vector2(3, 2))
	K.add(Kit.box(12.2, 0.03, 0.12), P.gold, "metal", Vector3(0, 0.09, 3.2))
	K.add(Kit.box(12.2, 0.03, 0.12), P.gold, "metal", Vector3(0, 0.09, -3.2))
	_mesh(K)
	_ground(Vector2(80, 80), "#3a2a20", "wood", Vector2(10, 10), -2.0)
	var defs: Array = d.get("defs", [])
	var n := defs.size()
	for i in n:
		var x := (i - (n - 1) / 2.0) * 1.9
		_mini(defs[i], Vector3(x, 0.1, 1.6), -0.25, 0.8)
	var foe: Array = d.get("enemy_factions", [])
	for i in foe.size():
		_banner(Vector3((i - (foe.size() - 1) / 2.0) * 2.6, 0.1, -2.4), Minis.hexs(Pal.FCOL.get(foe[i], Color.RED)), 0.2, 0.7)
	var els: Array = d.get("enemy_elements", [])
	for i in els.size():
		_gem(Vector3((i - (els.size() - 1) / 2.0) * 1.3, 0.8, -1.2), Minis.hexs(Pal.ECOL.get(els[i], Color.WHITE)), 0.6)
	for p in [Vector3(-7, 0.1, -3.6), Vector3(7, 0.1, -3.6)]:
		var C := Kit.new(9)
		C.add(Kit.cyl(0.18, 0.2, 0.7, 10), P.cream, "cloth", p + Vector3(0, 0.35, 0))
		C.add(Kit.cyl(0.32, 0.36, 0.08, 10), P.gold, "metal", p + Vector3(0, 0.04, 0))
		_mesh(C)
		_flames(p + Vector3(0, 0.72, 0), 0.5)
	set_view({"t": Vector3(4.2, -0.4, 1.2), "dist": 14.5, "el": 44.0, "az": 0.0, "sway": 2.5, "fitw": 1.5})

# SPOILS: what you can take, on stone pedestals round a campfire
func _spoils(d: Dictionary) -> void:
	_sky("#cdb98c", 22, 55, 0.5)
	_ground(Vector2(90, 90), P.grass, "grass", Vector2(18, 18))
	_ground(Vector2(16, 10), P.dirt, "dirt", Vector2(4, 2.5), 0.01, Vector3(0, 0, 0.5))
	var defs: Array = d.get("defs", [])
	var relics: Array = d.get("relics", [])
	var items := defs.size() + relics.size()
	var span := 2.9
	for i in items:
		var x := (i - (items - 1) / 2.0) * span
		var z := -absf(x) * 0.25
		_pedestal(Vector3(x, 0, z), 0.9)
		if i < defs.size():
			var m := _mini(defs[i], Vector3(x, 0.8, z), 0.5, 0.85)
			_anim.append([m, "spin", 0.35])
		else:
			var rid: String = relics[i - defs.size()]
			var tag = null
			for r in GD.RUN.RELICS:
				if r.id == rid: tag = r.get("tag")
			var hex := Minis.hexs(Pal.FCOL.get(tag, Pal.ECOL.get(tag, Color("#7E5BC2")))) if tag else "#7E5BC2"
			_gem(Vector3(x, 1.9, z), hex, 1.3)
	_crowns(Vector3(-5.5, 0, 2.6))
	_prop("fire", Vector3(5.2, 0, 2.8), 0.0, 1.0, [], 7)
	_flames(Vector3(5.2, 0.15, 2.8))
	_banner(Vector3(-6.8, 0, -1.5), TEAM[0].main, 0.4)
	_banner(Vector3(6.8, 0, -1.5), TEAM[0].main, -0.4)
	_prop("tent", Vector3(-8, 0, -5), 0.6, 1.0, [TEAM[0].main], 3)
	_trees(40, Rect2(-24, -24, 48, 40), func(x, z): return absf(x) > 9 or z < -7, 11)
	set_view({"t": Vector3(4.8, -0.2, 1.2), "dist": 19.0, "el": 19.0, "az": 0.0, "sway": 4.0, "fitw": 1.6})

# MARKET: the Wayfarer's Market, wares on the stalls
func _market(d: Dictionary) -> void:
	_sky("#d2bf92", 22, 55, 0.5)
	_ground(Vector2(90, 90), P.grass, "grass", Vector2(18, 18))
	_ground(Vector2(18, 11), P.yard, "cobble", Vector2(9, 5.5), 0.01, Vector3(0, 0, -0.5))
	var aw := ["#b23a2e", "#2b4f9a", "#4f9a45", "#c99a2a"]
	var spots := [Vector3(-5.2, 0, -2.2), Vector3(0, 0, -3.2), Vector3(5.2, 0, -2.2)]
	for i in 3:
		_stall(spots[i], [0.35, 0.0, -0.35][i], aw[i])
	var items: Array = d.get("items", [])
	var bi := 0
	for it in items:
		var at: Vector3
		if it.kind == "building":
			at = spots[bi % 3] + Vector3((bi / 3 - 0.0) * 0.8 - 0.4, 0.98, 0.1); bi += 1
			if it.get("def") != null and not it.get("sold", false):
				_mini(it.def, at, 0.4, 0.42)
		elif it.kind == "relic":
			if not it.get("sold", false):
				_gem(Vector3(-2.6 + items.find(it) * 0.15, 1.6, 0.6), "#7E5BC2", 0.9)
	# tower upgrades: a little stone keep on a crate
	var K := Kit.new(3)
	K.push(Vector3(3.2, 0, 1.4), Vector3(0, -0.5, 0), Vector3.ONE * 0.3)
	_keep(K, TEAM[0])
	K.pop()
	_mesh(K)
	_prop("crate", Vector3(2.0, 0, 1.6), 0.3, 1.2, [], 4)
	_prop("barrel", Vector3(-6.5, 0, 1.0), 0.0, 1.2, [], 5)
	_prop("cart", Vector3(-7.5, 0, -4.5), 0.8, 1.0, [], 6)
	_prop("well", Vector3(7.2, 0, 1.2), 0.0, 1.0, [], 7)
	for p in [Vector3(-3, 0, 2.6), Vector3(3, 0, 2.6)]:
		_prop("hay", p + Vector3(0, 0, 1.4), 0.4, 0.8, [], 8)
	_crowns(Vector3(-1.6, 0, 1.8), 8)
	_trees(40, Rect2(-26, -26, 52, 44), func(x, z): return absf(x) > 10 or z < -8, 12)
	set_view({"t": Vector3(4.2, -0.6, 0.0), "dist": 15.0, "el": 20.0, "az": 0.0, "sway": 4.0, "fitw": 1.6})

# EVENT: a ring of standing stones with banners of every tag, the chosen building in the middle
func _event(d: Dictionary) -> void:
	_sky("#a9a6b8", 20, 50, 0.5, 1.2)
	_ground(Vector2(90, 90), P.grass, "grass", Vector2(18, 18))
	var K := Kit.new(13)
	var r: Callable = K.r
	for i in 9:
		var a := i / 9.0 * TAU
		K.add(Kit.box(0.7, 2.2 + r.call() * 0.8, 0.45), P.stone if i % 2 else P.stoneD, "stone", Vector3(sin(a) * 5.2, 1.1, cos(a) * 4.0 - 1.0), Vector3((r.call() - 0.5) * 0.1, a, (r.call() - 0.5) * 0.1))
	K.add(Kit.cyl(1.6, 1.8, 0.25, 14), P.stoneD, "stone", Vector3(0, 0.12, -1.0))
	_mesh(K)
	var def = d.get("def")
	if def != null:
		var m := _mini(def, Vector3(0, 0.25, -1.0), 0.6, 1.2)
		_anim.append([m, "spin", 0.3])
	var tags: Array = GD.FACTIONS
	for i in tags.size():
		var a := (i + 0.5) / tags.size() * PI - PI / 2
		_banner(Vector3(sin(a) * 6.6, 0, -cos(a) * 3.0 - 3.2), Minis.hexs(Pal.FCOL[tags[i]]), -a * 0.5, 0.8)
	for i in GD.ELEMENTS.size():
		var x := (i - 2.5) * 1.3
		_gem(Vector3(x, 2.6 + absf(x) * 0.1, -4.8), Minis.hexs(Pal.ECOL[GD.ELEMENTS[i]]), 0.55)
	_trees(50, Rect2(-26, -26, 52, 44), func(x, z): return x * x + z * z > 80, 13, ["pine", "birch"])
	set_view({"t": Vector3(4.2, -0.2, 0.0), "dist": 15.5, "el": 20.0, "az": 0.0, "sway": 5.0, "fitw": 1.6})

# ANVIL: the forge of the Tempering Anvil (and the smith's events)
func _anvil(d: Dictionary) -> void:
	_sky("#4a3326", 16, 40, 0.32, 0.9)
	_ground(Vector2(80, 80), "#8f8372", "cobble", Vector2(30, 30))
	var K := Kit.new(17)
	# the forge: a stone hearth with a hood, the anvil on a stump
	K.add(Kit.box(3.2, 1.0, 2.0), P.stoneD, "stone", Vector3(-3.4, 0.5, -2.6), Vector3.ZERO, Vector3.ONE, Vector2(3, 1))
	K.add(Kit.box(3.4, 0.2, 2.2), P.stone, "stone", Vector3(-3.4, 1.05, -2.6))
	K.add(Kit.cyl(0.5, 1.5, 1.6, 4), P.stoneD, "stone", Vector3(-3.4, 2.6, -2.8), Vector3(0, PI / 4, 0))
	K.add(Kit.box(0.8, 3.0, 0.8), P.stoneD, "stone", Vector3(-3.4, 4.6, -2.8))
	K.add(Kit.ball(0.7, 8, 5), P.ember, "glow", Vector3(-3.4, 1.15, -2.5), Vector3.ZERO, Vector3(1.5, 0.3, 1))
	K.add(Kit.cyl(0.55, 0.65, 0.8, 9), P.bark, "bark", Vector3(0, 0.4, 0.2))
	K.add(Kit.box(1.3, 0.3, 0.45), "#3a3440", "metal", Vector3(0, 0.95, 0.2))
	K.add(Kit.box(0.5, 0.3, 0.3), "#3a3440", "metal", Vector3(0, 0.72, 0.2))
	K.add(Kit.cone(0.22, 0.55, 4), "#3a3440", "metal", Vector3(0.88, 0.98, 0.2), Vector3(0, 0, -PI / 2), Vector3(1, 1, 0.6))
	K.add(Kit.box(0.08, 0.55, 0.08), P.woodD, "wood", Vector3(0.3, 1.35, 0.5), Vector3(0, 0, 0.9))
	K.add(Kit.box(0.35, 0.18, 0.18), "#3a3440", "metal", Vector3(0.52, 1.55, 0.5), Vector3(0, 0, 0.9))
	_mesh(K)
	_flames(Vector3(-3.4, 1.2, -2.4), 1.4)
	var defs: Array = d.get("defs", [])
	var n := mini(defs.size(), 7)
	for i in n:
		var a := (i - (n - 1) / 2.0) * 0.42
		_mini(defs[i], Vector3(sin(a) * 4.6 + 1.2, 0, -cos(a) * 3.2 + 0.4), -a, 0.6)
	_prop("barrel", Vector3(3.8, 0, 1.6), 0.0, 1.2, [], 5)
	_prop("crate", Vector3(-5.0, 0, 1.4), 0.3, 1.2, [], 6)
	set_view({"t": Vector3(3.6, -0.2, 0.4), "dist": 13.5, "el": 20.0, "az": 8.0, "sway": 4.0, "fitw": 1.6})

# END: won, the enemy keep lies in rubble under your banners; lost, yours does
func _end(d: Dictionary) -> void:
	var won: bool = d.get("won", false)
	_sky("#cdb98c" if won else "#6a5e60", 22, 55, 0.5 if won else 0.36, 1.4 if won else 0.9)
	_ground(Vector2(90, 90), P.grass if won else P.dirt, "grass" if won else "dirt", Vector2(18, 18))
	_ruin(Vector3(0, 0, -2), TEAM[1 if won else 0])
	var hex: String = TEAM[0 if won else 1].main
	for i in 5:
		var a := (i - 2) * 0.55
		_banner(Vector3(sin(a) * 5.0, 0, -cos(a) * 3.0 + 0.6), hex, -a, 0.9)
	_prop("fire", Vector3(-4.5, 0, 2.2), 0.0, 1.0, [], 4)
	_flames(Vector3(-4.5, 0.15, 2.2))
	_prop("battlefield", Vector3(2.5, 0, 1.8), 0.5, 1.4, [], 8)
	_trees(50, Rect2(-26, -26, 52, 44), func(x, z): return x * x + z * z > 90, 21, ["round_tree", "pine"] if won else ["pine"])
	set_view({"t": Vector3(0, 1.2, -1.2), "dist": 21.0, "el": 22.0, "az": -10.0, "sway": 5.0, "fitw": 1.6})

# a keep after its fall: the stump of its walls with broken merlons, its roof lying in the grass, rubble and smoke
func _ruin(at: Vector3, T: Dictionary) -> void:
	var K := Kit.new(11)
	var r: Callable = K.r
	K.push(at)
	K.add(Kit.cyl(2.2, 2.38, 0.45, 14), P.stoneD, "cobble", Vector3(0, 0.22, 0))
	K.add(Kit.cyl(1.4, 1.62, 1.6, 16), P.stone, "stone", Vector3(0, 1.2, 0), Vector3.ZERO, Vector3.ONE, Vector2(6, 1.1))
	for i in 9:
		var a := i / 9.0 * TAU
		var h: float = 0.3 + r.call() * 1.6
		K.add(Kit.box(0.55, h, 0.42), P.stone if i % 2 else P.stoneD, "stone", Vector3(sin(a) * 1.45, 2.0 + h / 2, cos(a) * 1.45), Vector3((r.call() - 0.5) * 0.3, a, (r.call() - 0.5) * 0.3))
	# the roof, fallen on its side
	K.add(Kit.cone(1.12, 2.75, 16), T.main, "roof", Vector3(2.6, 0.9, 1.0), Vector3(0.2, 0.6, 1.75), Vector3.ONE, Vector2(8, 2.2))
	K.add(Kit.box(0.64, 1.55, 0.04), T.main, "cloth", Vector3(-2.2, 0.08, 1.6), Vector3(-PI / 2 + 0.05, 0.4, 0))
	K.pop()
	_bf.rubble(K)
	var R := Kit.new(5)
	R.push(at, Vector3.ZERO, Vector3.ONE * 1.1)
	_bf.rubble(R)
	R.pop()
	_mesh(K)
	_mesh(R)
	_flames(at + Vector3(0.6, 2.2, 0.3), 0.8)
	var sm := StandardMaterial3D.new(); sm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	sm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; sm.albedo_color = Color(0.25, 0.22, 0.22, 0.35)
	for i in 6:
		var m := MeshInstance3D.new(); m.mesh = Kit.ball(0.6 + i * 0.18, 10, 7); m.material_override = sm
		m.position = at + Vector3(0.3 + i * 0.25, 3.2 + i * 0.9, -0.2 - i * 0.3)
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_root.add_child(m)
		_anim.append([m, "orbit", m.position, float(i)])

# CAMP: your camp at dusk, for Run history and the rest between screens
func _camp(_d: Dictionary) -> void:
	_sky("#5a4a46", 16, 45, 0.32, 0.8)
	_ground(Vector2(90, 90), P.grass, "grass", Vector2(18, 18))
	_prop("fire", Vector3(0, 0, 0), 0.0, 1.2, [], 4)
	_flames(Vector3(0, 0.2, 0), 1.6)
	_prop("tent", Vector3(-3.5, 0, -2.5), 0.6, 1.0, [TEAM[0].main], 3)
	_prop("tent", Vector3(3.2, 0, -3.0), -0.5, 1.0, [P.cream], 4)
	_banner(Vector3(-1.5, 0, -4.0), TEAM[0].main, 0.2)
	_prop("cart", Vector3(5.5, 0, 0.5), -1.0, 1.0, [], 6)
	_prop("hay", Vector3(-5.0, 0, 1.0), 0.3, 1.0, [], 7)
	_trees(60, Rect2(-26, -26, 52, 44), func(x, z): return x * x + z * z > 60, 31, ["pine", "round_tree"])
	set_view({"t": Vector3(0, 0.8, -1.0), "dist": 11.0, "el": 24.0, "az": 15.0, "sway": 6.0, "fitw": 1.6})
