# The unit stage's own little world (unit_stage.gd puts its picture on a building's sheet): one SubViewport with grass, a
# sun, the unit's battle model and a practice dummy. unit_stage.gd keeps two of these at most: one that moves for the
# newest stage that wants to (wants), and one that draws the still pictures, one at a time (jobs). It draws nothing while
# its stage is hidden, and frees itself a few seconds after its last work.
extends Node

const Units := preload("res://godot/battle/battle_units.gd")
const Looks := preload("res://godot/battle/unit_looks.gd")
const Power := preload("res://godot/battle/unit_power.gd")
const BKit := preload("res://godot/battle/battle_kit.gd")
const L := preload("res://godot/battle/battle_lane.gd")

const SIZE := Vector2(236, 184)
const HAZE := Color("#e4d3a6")          # the far edge of the grass fades into this, as the menu scenes do
const GAP := 0.7                        # seconds of standing between two blows

static var wants: Array = []            # the stages asking to move, the newest last
static var stills := {}                 # look -> Texture2D

var vp: SubViewport
var cam: Camera3D
var units: Units
var holder: Node3D
var power: Power                # the ring, motes and trail of a high-level unit
var rec: Units.Rec
var stage: Control = null      # the stage it draws for
var jobs: Array = []            # still pictures to draw: [look, def, stage]
var _job = null
var _job_age := 0
var _idle := 0.0
var _coming = null              # the unit whose model is still loading
var _hold: Resource             # the last model loaded, kept until it is on the stage
var _cur := ""
# the unit on it
var kd: Units.Kind
var ap: AnimationPlayer
var skel: Skeleton3D
var body: Node3D
var mi: MeshInstance3D
var dummy: Node3D
var shot: MeshInstance3D
var fwd := Vector3.RIGHT
var home := Transform3D()       # where the unit stands between flourishes
var grand := false              # this swing is one
var reach := 1.6
var style := ""                 # "" a blow in reach, "arrow", "ball" or "orb"
var t := 0.0                    # seconds into the swing (below 0: standing)
var struck := 9.0               # seconds since the dummy was hit
var fly := -1.0                 # the shot's time in the air
var from := Vector3.ZERO

func _ready() -> void:
	vp = SubViewport.new()
	vp.own_world_3d = true
	vp.msaa_3d = Viewport.MSAA_4X
	vp.size = Vector2i(SIZE)
	vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	add_child(vp)
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR; env.background_color = HAZE
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("#fff0d4"); env.ambient_light_energy = 0.55
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	var we := WorldEnvironment.new(); we.environment = env; vp.add_child(we)
	var sun := DirectionalLight3D.new(); sun.light_energy = 1.35; sun.light_color = Color("#fff0d0")
	vp.add_child(sun); sun.look_at_from_position(Vector3(-4, 9, 7), Vector3.ZERO)
	cam = Camera3D.new(); cam.fov = 26; vp.add_child(cam); cam.current = true
	units = Units.new(); vp.add_child(units)
	units.full_models = true   # one unit alone, seen close: the light copies lose their thin parts (shafts, poles, chains)
	holder = Node3D.new(); vp.add_child(holder)
	power = Power.new(); vp.add_child(power)
	units.power = power
	# grass that runs into the haze, and a sky behind it: both paint everything, so nothing of the sheet shows through
	var pm := PlaneMesh.new(); pm.size = Vector2(60, 60)
	var gr := _painted(pm, """shader_type spatial;
render_mode unshaded;
uniform sampler2D tex : source_color, repeat_enable, filter_linear_mipmap;
uniform vec3 haze : source_color;
void fragment() {
	float r = length(UV * 60.0 - 30.0);
	ALBEDO = mix(texture(tex, UV * 15.0).rgb * vec3(0.62, 0.66, 0.55), haze, smoothstep(5.0, 22.0, r) * 0.96);
}""")
	gr.material_override.set_shader_parameter("tex", BKit.paint_tex("#7db24b", "grass"))
	vp.add_child(gr)
	var qm := QuadMesh.new(); qm.size = Vector2(60, 22)
	var sky := _painted(qm, """shader_type spatial;
render_mode unshaded, cull_disabled;
uniform vec3 haze : source_color;
void fragment() {
	ALBEDO = mix(haze, vec3(0.16, 0.36, 0.50), smoothstep(0.0, 0.2, 1.0 - UV.y));
}""")
	sky.position = Vector3(0, 10.9, -26)
	vp.add_child(sky)

func _painted(mesh: Mesh, code: String) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	m.mesh = mesh
	var mat := ShaderMaterial.new()
	mat.shader = Shader.new()
	mat.shader.code = code
	mat.set_shader_parameter("haze", HAZE)
	m.material_override = mat
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return m

# the newest stage that wants to move has the viewport; the one before it goes back to its still picture
func follow() -> void:
	var want: Control = null
	for w in wants:
		if is_instance_valid(w): want = w
	if want == stage: return
	var old := stage
	stage = want
	if old != null and is_instance_valid(old) and old.is_inside_tree() and not old.is_queued_for_deletion(): old._still()
	if want == null:
		vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
		_idle = 0.0
		return
	if ready_for(want.def): put(want.def, want.size, want)
	else: _coming = want.def
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS   # drawn this very frame, so the last unit never shows
	want.show_live(vp.get_texture())

# is a unit's model in memory? If not, it starts loading on another thread (about 20 ms, which would drop a frame),
# and the stage stands empty for that moment
func ready_for(def: Dictionary) -> bool:
	units.refresh_art()
	var slug := units.slug_of({"name": def.unit.name, "kind": def.unit.kind})
	if units.kinds.has(slug): return true
	var path := units._path(slug)
	if ResourceLoader.load_threaded_get_status(path) == ResourceLoader.THREAD_LOAD_INVALID_RESOURCE: ResourceLoader.load_threaded_request(path)
	match ResourceLoader.load_threaded_get_status(path):
		ResourceLoader.THREAD_LOAD_IN_PROGRESS:
			_strike()
			return false
		ResourceLoader.THREAD_LOAD_LOADED: _hold = ResourceLoader.load_threaded_get(path)
	return true

# clears the stage
func _strike() -> void:
	if rec != null: power.drop(rec)
	rec = null
	for c in holder.get_children():
		holder.remove_child(c)
		c.queue_free()
	ap = null

func _process(dt: float) -> void:
	if stage != null and is_instance_valid(stage):
		if stage.is_visible_in_tree():
			vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
			_fit(stage.size)
			if _coming != null:
				if not ready_for(_coming): return
				put(_coming, stage.size, stage)
				_coming = null
			step(minf(dt, 0.1))
		else:
			vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
		return
	if _job != null:   # the picture asked for last frame or the one before is ready
		_job_age += 1
		if _job_age < 2: return
		var img := vp.get_texture().get_image()
		var tex := ImageTexture.create_from_image(img) if img else null
		stills[_job[0]] = tex
		if is_instance_valid(_job[2]) and not (_job[2] in wants): _job[2].show_live(tex)
		_job = null
	while _job == null and not jobs.is_empty():
		if is_instance_valid(jobs[0][2]) and not stills.has(jobs[0][0]) and not ready_for(jobs[0][1]): return
		var j: Array = jobs.pop_front()
		if not is_instance_valid(j[2]): continue
		if stills.has(j[0]):
			if not (j[2] in wants): j[2].show_live(stills[j[0]])
			continue
		_job = j; _job_age = 0; _idle = 0.0
		put(j[1], SIZE, j[2])
		hold()
		vp.render_target_update_mode = SubViewport.UPDATE_ONCE
	if _job == null:
		_idle += dt
		if _idle > 30.0: queue_free()

# drawn at the size it shows at on this window (a Steam Deck draws about 150 by 120 pixels)
func _fit(sz: Vector2) -> void:
	var k: float = get_viewport().get_screen_transform().get_scale().x
	var want := Vector2i((sz - Vector2(14, 14)) * clampf(k, 0.6, 2.0))
	if vp.size != want and want.x > 8 and want.y > 8:
		vp.size = want

func put(def: Dictionary, sz: Vector2, who: Control) -> void:
	_fit(sz if sz.x > 20 else SIZE)
	_strike()
	var u: Dictionary = def.unit
	kd = units.kind(units.slug_of({"name": u.name, "kind": u.kind}))
	body = units._make(kd)
	holder.add_child(body)
	mi = Units._mesh_of(body)
	var tc := Units.team_col(0)
	mi.set_instance_shader_parameter("team_col", Vector3(tc.r, tc.g, tc.b))
	var ec := Color(L.ECOL.get(def.element, "#b8b2a8"))
	mi.set_instance_shader_parameter("elem_col", Vector3(ec.r, ec.g, ec.b))
	rec = Units.Rec.new()
	rec.kind = kd; rec.node = body; rec.mi = mi; rec.type = Units.type_of({"kind": u.kind, "name": u.name}); rec.id = 7; rec.age = 9.0
	rec.dress = mi.get_parent().get_node_or_null("Look")
	rec.look = Looks.make(str(def.rarity), int(who.level), who.path, def.element, str(def.faction), def.get("roll"))
	Looks.show(mi, rec.dress, rec.look)
	body.scale *= 1.0 + Units.GROW[rec.look.stage]
	ap = body.find_child("AnimationPlayer", true, false)
	skel = body.find_child("Skeleton3D", true, false)
	style = {"ranged": "arrow", "siege": "ball", "caster": "orb"}.get(u.kind, "")
	if u.kind == "flying" and float(u.rng) > 5: style = "arrow" if kd.launch >= 0 else "orb"
	var top: float = kd.top * kd.scale
	var box := mi.get_aabb()              # the model as it was made: wolves are long, a rider's wings are high
	reach = clampf(maxf(float(u.rng) * 0.62, box.end.z * kd.scale + 0.4), 1.55, 2.5) + maxf(0.0, top - 2.4) * 0.35
	if style != "": reach = 3.1 + (0.7 if style == "ball" else 0.0)
	# side on, turned a little to the player, the dummy at the end of its reach
	var yaw := deg_to_rad(66.0)
	fwd = Vector3(sin(yaw), 0, cos(yaw))
	body.rotation.y = yaw
	home = body.transform
	_aura()
	dummy = _dummy()
	dummy.position = fwd * reach
	dummy.rotation.y = yaw + PI
	dummy.scale = Vector3.ONE * clampf(top / 2.1, 0.72, 1.2)
	holder.add_child(dummy)
	_blob(Vector3.ZERO, 1.9 if style != "ball" else 2.6)
	_blob(fwd * reach, 1.5)
	shot = null
	if style != "": shot = _shot(def, ec)
	var a := float(vp.size.x) / maxf(1.0, vp.size.y)
	var left := clampf(-box.position.z * kd.scale * 0.92 + 0.25, 1.0, 1.9)
	var high := maxf(top + 0.6 + (0.3 if style == "ball" else 0.0), 2.4 if top > 1.8 else 2.0)
	high = maxf(high, minf(box.end.y * kd.scale + 0.15, top * 1.3 + 0.3))
	var wide := reach * fwd.x + left + 0.8
	var f := tan(deg_to_rad(cam.fov / 2.0)) * 2.0
	var d := maxf(high / f, wide / a / f) * 1.04 + 0.6
	var look := Vector3((reach * fwd.x + 0.8 - left) / 2.0, high * 0.45, reach * fwd.z * 0.4)
	var el := deg_to_rad(13.0)
	cam.position = look + Vector3(0, sin(el), cos(el)) * d
	cam.look_at(look)
	t = -GAP * 0.6; struck = 9.0; fly = -1.0
	ap.play("idle"); ap.advance(0.0)
	_cur = "idle"

# the ring and motes at its feet
func _aura() -> void:
	power.begin({})
	power.mark(rec, float({"brute": 0.95, "siege": 1.05}.get(rec.type, 0.75)), kd.top * kd.scale, 1.0)
	power.end()

# Calm effects and the still pictures: the moment of the blow, held
func hold() -> void:
	grand = false
	ap.play("attack")
	ap.seek(maxf(0.0, kd.hit - (0.05 if style == "arrow" else 0.0)), true)
	_cur = "attack"

func step(dt: float) -> void:
	if ap == null: return
	t += dt
	struck += dt
	if t - dt < 0.0 and t >= 0.0:      # a new swing: with power, some are flourishes, as in battle
		rec.swings += 1
		var n: int = Units.EVERY[rec.look.stage]
		grand = n > 0 and rec.swings % n == 0
		rec.grand = grand
	var own := grand and units._own_clip(rec)
	var hit := kd.ability_hit if own else kd.hit
	var long := kd.ability_len if own else kd.attack_len
	var clip := "ability" if own else "attack"
	if t < 0.0:
		if _cur != "idle": ap.play("idle", 0.15); _cur = "idle"
		ap.advance(dt)
	else:
		if _cur != clip:
			ap.play(clip, 0.08); _cur = clip
			ap.advance(t)
		else: ap.advance(dt)
		if t - dt < hit and t >= hit:
			if style == "": struck = 0.0
			else: _loose()
	rec.ca_prev = t
	var f := units._flourish(rec) if grand and t >= 0.0 else Vector4.ZERO
	body.transform = home
	if f != Vector4.ZERO:
		body.position.y += f.x * kd.scale
		body.basis = Basis.from_euler(Vector3(f.z, home.basis.get_euler().y + f.y, f.w), EULER_ORDER_YXZ).scaled(home.basis.get_scale())
	if rec.look.trails() and kd.fit != null and kd.fit.trail != null: power.trail(rec, (t - kd.fit.trail_a) / (kd.fit.trail_b - kd.fit.trail_a) if t >= 0.0 else -1.0)
	mi.set_instance_shader_parameter("fx", Vector4(0, 0, 0, maxf(0.0, 1.0 - absf(t - hit) / 0.3) if t >= 0.0 else 0.0))
	if t >= long: t = -GAP
	if fly >= 0.0:
		var dur := 0.45 if style == "ball" else (0.32 if style == "orb" else 0.2)
		fly += dt / dur
		if fly >= 1.0:
			fly = -1.0; shot.visible = false; struck = 0.0
		else: _place_shot(fly)
	# the dummy rocks back on its post when it is hit
	var rock := 0.0 if struck > 1.4 else 0.34 * exp(-4.5 * struck) * cos(15.0 * struck - 0.5)
	dummy.get_child(0).rotation.x = -rock

func _loose() -> void:
	from = Vector3(0, 1.4, 0) + fwd * 0.5
	if kd.launch >= 0: from = body.transform * _in_body(skel) * skel.get_bone_global_pose(kd.launch).origin
	fly = 0.0
	shot.visible = true
	_place_shot(0.0)

func _in_body(n: Node3D) -> Transform3D:
	var x := Transform3D.IDENTITY
	while n != body:
		x = n.transform * x
		n = n.get_parent()
	return x

func _place_shot(q: float) -> void:
	var to := fwd * (reach - 0.2) + Vector3(0, 1.25 * dummy.scale.y, 0)
	var hh := 1.1 if style == "ball" else 0.05
	var at := func(w: float) -> Vector3: return from.lerp(to, w) + Vector3(0, sin(w * PI) * hh, 0)
	shot.position = at.call(q)
	if style == "arrow":
		var dir: Vector3 = (at.call(minf(1.0, q + 0.05)) - at.call(q - 0.01)).normalized()
		shot.quaternion = Quaternion(Vector3.UP, dir)

func _shot(def: Dictionary, ec: Color) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	var mat := StandardMaterial3D.new()
	if style == "arrow":
		var K := BKit.new(1)
		K.add(BKit.cyl(0.03, 0.03, 0.9, 5), "#7a5534", "wood")
		K.add(BKit.cone(0.08, 0.22, 5), "#c9ced3", "metal", Vector3(0, 0.55, 0))
		K.add(BKit.box(0.14, 0.18, 0.02), "#e9e2d0", "cloth", Vector3(0, -0.38, 0))
		m.mesh = K.bake()
		m.scale = Vector3.ONE * 1.2
	else:
		var s := SphereMesh.new(); s.radial_segments = 12; s.rings = 7
		s.radius = 0.24 if style == "ball" else 0.17; s.height = s.radius * 2
		m.mesh = s
		if style == "ball": mat.albedo_color = Color(Units.BALL.get(kd.slug, "#8a8178"))
		else:
			mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
			mat.albedo_color = ec.lerp(Color.WHITE, 0.45)
			var halo := MeshInstance3D.new()
			var q := QuadMesh.new(); q.size = Vector2.ONE * 1.1
			halo.mesh = q
			var hm := StandardMaterial3D.new()
			hm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; hm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			hm.blend_mode = BaseMaterial3D.BLEND_MODE_ADD; hm.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
			hm.albedo_texture = load("res://godot/battle/textures/glow.png"); hm.albedo_color = ec
			halo.material_override = hm
			m.add_child(halo)
		m.material_override = mat
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	m.visible = false
	holder.add_child(m)
	return m

# a practice dummy: a straw body and head on a post, a wooden crossbar and a painted ring on its chest
static var _dummy_mesh: Array = []
func _dummy() -> Node3D:
	if _dummy_mesh.is_empty():
		var K := BKit.new(5)
		K.add(BKit.cyl(0.07, 0.09, 1.0, 6), "#6a4428", "wood", Vector3(0, 0.45, 0))
		K.add(BKit.cyl(0.33, 0.27, 0.85, 9), "#dcb65e", "wood", Vector3(0, 1.15, 0))
		K.add(BKit.cyl(0.35, 0.35, 0.07, 9), "#8a5a30", "wood", Vector3(0, 0.93, 0))
		K.add(BKit.cyl(0.35, 0.35, 0.07, 9), "#8a5a30", "wood", Vector3(0, 1.4, 0))
		K.add(BKit.ball(0.24, 9, 7), "#e6c778", "cloth", Vector3(0, 1.8, 0))
		K.add(BKit.cyl(0.055, 0.055, 1.3, 6), "#6a4428", "wood", Vector3(0, 1.36, 0), Vector3(0, 0, PI / 2))
		for sx in [-1, 1]: K.add(BKit.ball(0.12, 7, 5), "#dcb65e", "cloth", Vector3(sx * 0.62, 1.36, 0))
		K.add(BKit.cyl(0.2, 0.2, 0.05, 12), "#c03a2c", "cloth", Vector3(0, 1.16, 0.31), Vector3(PI / 2, 0, 0))
		K.add(BKit.cyl(0.13, 0.13, 0.07, 12), "#f3e6c8", "cloth", Vector3(0, 1.16, 0.31), Vector3(PI / 2, 0, 0))
		K.add(BKit.cyl(0.06, 0.06, 0.09, 10), "#c03a2c", "cloth", Vector3(0, 1.16, 0.31), Vector3(PI / 2, 0, 0))
		_dummy_mesh.append(K.bake())
		var F := BKit.new(6)
		F.add(BKit.box(0.9, 0.09, 0.14), "#6a4428", "wood", Vector3(0, 0.05, 0))
		F.add(BKit.box(0.14, 0.09, 0.9), "#6a4428", "wood", Vector3(0, 0.05, 0))
		_dummy_mesh.append(F.bake())
	var n := Node3D.new()
	for k in 2:
		var m := MeshInstance3D.new(); m.mesh = _dummy_mesh[k]
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		n.add_child(m)
	return n

func _blob(at: Vector3, s: float) -> void:
	var m := MeshInstance3D.new()
	var q := QuadMesh.new(); q.size = Vector2.ONE * s; q.orientation = PlaneMesh.FACE_Y
	m.mesh = q
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.albedo_texture = load("res://godot/battle/textures/blob.png")
	m.material_override = mat
	m.position = at + Vector3(0, 0.03, 0)
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	holder.add_child(m)
