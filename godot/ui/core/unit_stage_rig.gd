# The unit stage's own little world (unit_stage.gd puts its picture on a building's sheet): one SubViewport with a piece of
# the battle's lane in the battle's light, seen the way the battle's camera looks at it, only closer (Evan, 2026-12-23: "from
# the same perspective as the game"). On it the battle's own rules (godot/sim/sim.gd) fight tiny battles, the scenes of
# stage_scenes.gd, and the battle's own code draws them: units, shots, abilities, health bars.
#
# unit_stage.gd keeps two of these at most: one that moves for the newest stage that wants to (wants), and one that draws
# the still pictures, one at a time (jobs). It draws nothing while its stage is hidden, and frees itself a while after its
# last work.
extends Node

const Sim := preload("res://godot/sim/sim.gd")
const GD := preload("res://godot/sim/game_data.gd")
const Units := preload("res://godot/battle/battle_units.gd")
const Fx := preload("res://godot/battle/battle_fx.gd")
const Power := preload("res://godot/battle/unit_power.gd")
const Field := preload("res://godot/battle/battle_field.gd")
const View := preload("res://godot/battle/battle_view.gd")
const Cam := preload("res://godot/battle/battle_camera.gd")
const Overlay := preload("res://godot/battle/battle_overlay.gd")
const L := preload("res://godot/battle/battle_lane.gd")
const Dummy := preload("res://godot/ui/core/stage_dummy.gd")
const Scenes := preload("res://godot/ui/core/stage_scenes.gd")

const SIZE := Vector2(236, 184)
const GROUND := Color("#8c8466")        # the picture's colour until the first frame is drawn
const MID := 41.0                       # the middle of the stage on the lane: your side of it, where stones and grass show movement, out of both towers' reach
const DIP := 0.14                       # seconds the picture dips to dark between two scenes
const NEAREST := 4.2                    # never closer than showing this many world units from top to bottom

static var wants: Array = []            # the stages asking to move, the newest last
static var stills := {}                 # look -> Texture2D

var vp: SubViewport
var cam: Camera3D
var field: Field
var units: Units
var fx: Fx
var power: Power
var bars: Overlay
var veil: ColorRect             # dips the picture between two scenes
var stage: Control = null       # the stage it draws for
var jobs: Array = []            # still pictures to draw: [look, def, stage]
var _job = null
var _job_age := 0
var _idle := 0.0
var _coming = null              # what waits for its model to load: [def, level, path]
var _hold: Resource             # the last model loaded, kept until it is on the stage
# the battle being shown (battle_overlay.gd reads these three by name)
var state = null
var camera: Camera3D
var real_dt := 0.0
# the scenes
var plan: Array = []
var at := 0                     # which one plays
var scene := {}
var t := 0.0                    # seconds into it
var me = null                   # my unit (the first one)
var _acc := 0.0
var _clock := 0.0               # real seconds (for crackle)
var _new := true                # nothing of this scene has been drawn yet
var _late: Array = []           # cast that comes in later
var _def := {}
var _level := 1
var _path = null
var _look := {}                 # the battle camera's angle
var _gauge: Cam                 # does its sums
var _wide := {}                 # the picture while my unit walks in, and the one of the fight
var _near := {}
var _held := false              # a still picture: my unit is there from the start

func _ready() -> void:
	GD.ensure()
	vp = SubViewport.new()
	vp.own_world_3d = true
	vp.msaa_3d = Viewport.MSAA_4X
	vp.size = Vector2i(SIZE)
	vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	add_child(vp)
	var w := View.world(vp)
	# at this size nobody sees them, and units cast no shadow but their blob. (The Compatibility renderer adds a light with
	# shadows on top, brighter, so there it keeps them, with nothing to cast one)
	w[0].ssao_enabled = false; w[0].fog_enabled = false
	w[1].shadow_enabled = RenderingServer.get_current_rendering_method() == "gl_compatibility"
	for n in Field.PAINTINGS: ResourceLoader.load_threaded_request(Field.FLOOR_DIR + n + ".png")
	fx = Fx.new(); vp.add_child(fx)
	units = Units.new(); vp.add_child(units)
	units.full_models = true   # seen close: the light copies lose their thin parts (shafts, poles, chains)
	power = Power.new(); vp.add_child(power)
	power.fx = fx; fx.power = power; units.power = power
	units.fx_node = fx; units.shadows = fx.shadows; units.rings = fx.rings
	cam = Camera3D.new(); vp.add_child(cam); cam.current = true
	camera = cam
	var cl := CanvasLayer.new(); vp.add_child(cl)
	bars = Overlay.new(); bars.view = self; cl.add_child(bars)
	veil = ColorRect.new(); veil.color = Color(0.13, 0.1, 0.08, 1.0); veil.modulate.a = 0.0
	veil.set_anchors_preset(Control.PRESET_FULL_RECT); cl.add_child(veil)
	_gauge = Cam.new(); _gauge.fov = Cam.FOV

func _exit_tree() -> void:
	if _gauge: _gauge.free(); _gauge = null

# ---------- who has the stage ----------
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
	show_unit(want.def, want.level, want.path)
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS   # drawn this very frame, so the last unit never shows
	want.show_live(vp.get_texture())

# starts a building's scenes, as soon as its model is in memory
func show_unit(def: Dictionary, level: int, path) -> void:
	if ready_for(def): open(def, level, path, stage.size if stage != null else SIZE)
	else: _coming = [def, level, path]

# are the ground and a unit's model in memory? If not, they load on another thread (they would drop a few frames), and the
# stage stands empty for that moment
func ready_for(def: Dictionary) -> bool:
	if field == null:
		for n in Field.PAINTINGS:
			if ResourceLoader.load_threaded_get_status(Field.FLOOR_DIR + n + ".png") == ResourceLoader.THREAD_LOAD_IN_PROGRESS: return false
		_lay_ground()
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

func _lay_ground() -> void:
	field = Field.new(); field.bare = true; vp.add_child(field)
	for n in Field.PAINTINGS: ResourceLoader.load_threaded_get(Field.FLOOR_DIR + n + ".png")

# clears the stage
func _strike() -> void:
	units.clear(); fx.clear(); power.clear()
	state = null; me = null
	fx.begin_frame(); fx.end_frame()
	power.begin({}); power.end()
	bars.queue_redraw()

func _process(dt: float) -> void:
	if stage != null and is_instance_valid(stage):
		if stage.is_visible_in_tree():
			vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
			if _fit(stage.size): _frame()
			if _coming != null:
				if not ready_for(_coming[0]): return
				open(_coming[0], _coming[1], _coming[2], stage.size)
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
		open(j[1], j[2].level, j[2].path, SIZE)
		hold()
		vp.render_target_update_mode = SubViewport.UPDATE_ONCE
	if _job == null:
		_idle += dt
		if _idle > 30.0: queue_free()

# drawn at the size it shows at on this window (a Steam Deck draws about 150 by 120 pixels). True: the size changed
func _fit(sz: Vector2) -> bool:
	var k: float = get_viewport().get_screen_transform().get_scale().x
	var want := Vector2i((sz - Vector2(14, 14)) * clampf(k, 0.6, 2.0))
	if vp.size == want or want.x <= 8 or want.y <= 8: return false
	vp.size = want
	return true

# ---------- the scenes ----------
func open(def: Dictionary, level: int, path, sz: Vector2) -> void:
	if field == null: _lay_ground()
	_fit(sz if sz.x > 20 else SIZE)
	units.refresh_art()
	Dummy.teach(units)
	var calm := _calm()
	power.set_calm(calm); fx.calm = calm
	var screen := get_viewport().get_visible_rect().size
	_look = Cam.lane_look(screen.x / maxf(1.0, screen.y))
	cam.fov = _look.fov; _gauge.fov = _look.fov
	_def = def; _level = level; _path = path
	plan = Scenes.plan(def, level, path)
	begin(0)

static func _calm() -> bool:
	var gs := (Engine.get_main_loop() as SceneTree).root.get_node_or_null("GameSettings")
	return gs != null and gs.calm()

# scene i, from its start. from_blow: skip the walk, for a still picture
func begin(i: int, from_blow := false) -> void:
	units.clear(); fx.clear(); power.clear()
	_held = from_blow
	at = i % plan.size(); scene = plan[at]
	t = 0.0; _acc = 0.0; _new = true
	var st := Sim.newBattle([], {"pool": [], "opening": [], "seed": 5}, {"echo": {"rounds": []}})
	st.phase = "combat"
	Sim.indexUnits(st)
	st.posIndex.load(st)
	# my building, so its level, path and rolls count, and the unit wears them (unit_looks.gd)
	var b := Sim.Building.new()
	b.uid = 1; b.def = _def; b.level = _level; b.path = _path
	st.sides[0].placed.append(b)
	state = st; me = null
	_late = []
	for c in scene.cast:
		if float(c.get("at", 0.0)) > 0.0: _late.append(c)
		else: _enter(c)
	_frame()
	if stage != null and is_instance_valid(stage) and not from_blow: stage.caption(str(scene.get("name", "")))

func _enter(c: Dictionary) -> void:
	var mine: bool = c.who == "me"
	var side := 1 if c.get("foe", c.who == "dummy") else 0
	var spec: Dictionary
	var se = null; var sf = null; var src := 0
	if mine:
		spec = Sim.effectiveSpec(state.sides[0], state.sides[0].placed[0])
		if scene.get("plain", false):
			var keep := {}
			for k in ["splash", "reach"]: if spec.traits.has(k): keep[k] = spec.traits[k]
			spec.traits = keep
		spec.rng = Scenes.reach(float(_def.unit.rng))
		se = _def.element; sf = _def.faction; src = 1
	elif c.who == "dummy": spec = Dummy.spec(1.0)
	elif GD.SUMMONS.has(c.who): spec = GD.SUMMONS[c.who].duplicate(true)
	else:
		var d: Dictionary = GD.DEF[c.who]
		spec = d.unit.duplicate(true)
		spec.rng = Scenes.reach(float(spec.rng))
		se = d.element; sf = d.faction
	for k in c.get("spec", {}):
		if spec.has(k): spec[k] = c.spec[k]
		else: spec.traits[k] = c.spec[k]
	var x := float(c.x)
	var walk := float(scene.get("walk", 0.0)) if mine and not _held else 0.0
	var u = Sim.makeUnit(state, side, spec, MID + x - walk * float(spec.spd) * (1 if side == 0 else -1), src, sf, se, false, float(c.get("z", 0.0)))
	if c.who == "dummy":
		u.maxHp = float(c.get("hp", 8.0)) * (float(me.dmg) if me != null else 20.0)
		u.hp = u.maxHp
	elif c.has("hp"): u.hp = u.maxHp * float(c.hp) if float(c.hp) <= 1.0 else float(c.hp)
	if me == null and mine:
		me = u
		# the first blow lands once it has arrived and drawn back its arm
		u.cd = walk + units.kind(units.slug_of(u)).hit + 0.05
	for k in c.get("set", {}): u.set(k, c.set[k])

# the picture: the battle camera's angle, as close as the cast at its places allows. While my unit walks in it stands still
# over the stretch the unit crosses, so the ground shows the speed; then it moves up to the fight
func _frame() -> void:
	if state == null: return
	var pts := []
	var walk := float(scene.get("walk", 0.0)) if not _held else 0.0
	for u in state.units:
		var k := units.kind(units.slug_of(u))
		var x: float = L.wx(MID + float(scene.cast[0].x)) if u == me and walk > 0.0 else L.wx(u.pos)
		var box := AABB(Vector3.ZERO, Vector3(1.6, 2.1, 1.6)) if u.name == Dummy.NAME else _box(k)
		var top := maxf(k.top * k.scale, box.end.y * 0.9) + (0.5 if u.flying else 0.0)
		var wide := clampf(maxf(box.size.x, box.size.z) * 0.44, 0.7 if u.name == Dummy.NAME else 1.15, 2.1)
		for q in [Vector3(-wide, 0, 0), Vector3(wide, 0, 0), Vector3(0, 0, -wide), Vector3(0, 0, wide), Vector3(0, top + 0.2, 0)]: pts.append(Vector3(x, 0, L.wz(u.lat)) + q)
	if not scene.has("walk"): _add_view(pts)
	_near = _shot(pts)
	_wide = _near
	if walk > 0.0:
		_add_view(pts)
		_wide = _shot(pts)
	bars.bar_scale = 0.62 * vp.size.x / 222.0
	_aim_cam()

func _add_view(pts: Array) -> void:
	for v in scene.get("view", []): pts.append(Vector3(L.wx(MID + float(v.x)), float(v.get("y", 0.0)), L.wz(float(v.get("z", 0.0)))))

func _shot(pts: Array) -> Dictionary:
	_gauge.inset = Vector2(0.0, 0.12 if str(scene.get("name", "")) != "" else 0.0)
	var f := _gauge._fit_az(_look.az, Vector2(0.9, 0.92), pts, float(vp.size.x) / maxf(1.0, vp.size.y), true)
	f.d = maxf(f.d, NEAREST / 2.0 / tan(deg_to_rad(cam.fov) / 2.0))
	return f

func _aim_cam() -> void:
	var walk := float(scene.get("walk", 0.0))
	var k := smoothstep(walk - 0.1, walk + 0.6, t) if walk > 0.0 else 1.0
	cam.transform = _gauge._place(_look.az, lerpf(_wide.d, _near.d, k), _wide.tgt.lerp(_near.tgt, k), _look.el)

# a unit's model as it was made, in world units
var _boxes := {}
func _box(k: Units.Kind) -> AABB:
	if not _boxes.has(k.slug):
		var n: Node3D = k.scene.instantiate()
		var b := Units._mesh_of(n).get_aabb()
		n.free()
		_boxes[k.slug] = AABB(b.position * k.scale, b.size * k.scale)
	return _boxes[k.slug]

# the moment of the first blow, for still pictures and Calm effects
func hold() -> void:
	begin(0, true)
	for i in 60:
		step(1.0 / 24.0)
		if me == null or me.atk > 0: break
	veil.modulate.a = 0.0

func step(dt: float) -> void:
	if state == null: return
	t += dt; _clock += dt; real_dt = dt
	var secs: float = scene.secs
	if t >= secs:
		begin(at + 1)
		dt = 0.0
	_acc += dt
	var ticked := _new
	while _acc >= L.DT:
		_acc -= L.DT
		for c in _late.duplicate():
			if t >= float(c.at): _late.erase(c); _enter(c)
		Sim.tick(state, L.DT)
		ticked = true
	_aim_cam()
	var a := _acc / L.DT
	fx.begin_frame()
	units.update(state, 0.0 if _new else dt, a, ticked, dt)
	if _new:       # everyone already stands there: nobody pops in
		for r in units.recs.values(): r.age = 9.0
		units.update(state, 0.0, a, false, 0.0)
		_new = false
	fx.update(state, dt, dt, _clock, units, [])
	fx.end_frame()
	bars.queue_redraw()
	veil.modulate.a = 0.0 if plan.is_empty() else clampf(maxf(1.0 - t / DIP, 1.0 - (secs - t) / DIP), 0.0, 1.0)
