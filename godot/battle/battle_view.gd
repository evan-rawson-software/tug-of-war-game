# The 3D battle view: draws a battle from godot/sim/sim.gd and never changes it. It reads st.units, st.fx, st.zones,
# st.sides, st.phase, st.round, st.t (and st.laneHalf, st.laneLen, st.enemy.seed and st.enemy.ground for the field).
#
# Use: add battle_view.tscn (or this script on a Node3D), call show_battle(st) once per battle, then each frame set
# `alpha` (how far the drawing is into the next battle tick, 0..1; the driver knows, see battle_demo.gd) before the
# view's _process runs, or call draw(rdt) yourself. The camera is `camera` (battle_camera.gd): set_build_view(true)
# glides to the build framing of your base end.
extends Node3D

const L := preload("res://godot/battle/battle_lane.gd")
const Field := preload("res://godot/battle/lands/ink/field.gd")      # the battlefield, dealt from sections (docs/battlefields.md)
const Units := preload("res://godot/battle/battle_units.gd")
const Fx := preload("res://godot/battle/battle_fx.gd")
const Power := preload("res://godot/battle/unit_power.gd")
const Cam := preload("res://godot/battle/battle_camera.gd")
const Entrances := preload("res://godot/battle/entrances.gd")
const Sleeper := preload("res://godot/battle/sleeper.gd")
const Overlay := preload("res://godot/battle/battle_overlay.gd")
const OutpostView := preload("res://godot/battle/outpost_view.gd")
const BladeView := preload("res://godot/battle/blade_view.gd")
const Bounty := preload("res://godot/battle/bounty_text.gd")
const Ink := preload("res://godot/ink/ink.gd")
const BM := preload("res://godot/battle_ui/building_models.gd")

var state = null              # the battle (a Dictionary from Sim.newBattle)
var alpha := 1.0              # how far into the next tick to draw (set by the driver every frame)
var auto_draw := true         # draw in _process; false: the driver calls draw()
var show_paused := true
var show_banner := true       # the overlay's Victory / Defeat banner (a screen with its own banner turns it off)
var real_dt := 0.0
var cpu_usec := 0             # time spent in this view's scripts last frame (microseconds)
var field
var units
var fx
var sleeper                   # sleeper.gd: the giant asleep in the middle of the lane
var camera: Camera3D
var overlay: Control
var outpost: Node3D = null    # outpost_view.gd, in a battle with The Outpost
var blade: Node3D = null      # blade_view.gd, in one with The Golden Blade
var bounty: Control           # bounty_text.gd: the gold your team earns; off until a screen turns it on
var way := L.Way.new()        # where the lane, or a Split Lane battle's two, lies on the ground
var power                     # unit_power.gd: what the units' levels show round them
var sun: DirectionalLight3D
var env: Environment

var _clock := -1.0            # the battle's clock at the last tick seen (round * 1000 + t)
var _vclock := -1.0           # the clock the drawing was at
var _t := 0.0                 # real seconds (flames, crystals, smoke)

func _ready() -> void:
	var w := world(self); env = w[0]; sun = w[1]
	field = Field.new(); field.name = "Field"; field.view = self; add_child(field)
	field.style_world(env, sun); _sun_reach = sun.directional_shadow_max_distance
	Ink.tone(env)
	fx = Fx.new(); fx.name = "Fx"; add_child(fx)
	units = Units.new(); units.name = "Units"; add_child(units)
	power = Power.new(); power.name = "Power"; add_child(power)
	power.fx = fx; fx.power = power; units.power = power; power.units = units
	units.shadows = fx.shadows; units.rings = fx.rings; units.light = fx.patches; units.crests = fx.crests
	units.entrances = Entrances.new(fx, units); units.entrances.came.connect(units.arrived.emit)
	sleeper = Sleeper.new(units, fx); sleeper.name = "Sleeper"; add_child(sleeper)
	camera = Cam.new(); camera.name = "Camera"; add_child(camera)
	camera.current = true
	var cl := CanvasLayer.new(); cl.name = "Overlay"; add_child(cl)
	# a soft dark vignette at the screen's edges, to hold the eye on the lane
	var vg := TextureRect.new(); vg.name = "Vignette"
	var gt := GradientTexture2D.new(); gt.fill = GradientTexture2D.FILL_RADIAL; gt.fill_from = Vector2(0.5, 0.5); gt.fill_to = Vector2(1.08, 1.08)
	var gr := Gradient.new(); gr.set_color(0, Color(0.1, 0.06, 0.05, 0.0)); gr.set_color(1, Color(0.1, 0.06, 0.05, 0.62)); gr.add_point(0.6, Color(0.1, 0.06, 0.05, 0.0))
	gt.gradient = gr; gt.width = 256; gt.height = 256
	vg.texture = gt; vg.stretch_mode = TextureRect.STRETCH_SCALE; vg.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	vg.set_anchors_preset(Control.PRESET_FULL_RECT); vg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	vg.modulate = Color(1, 1, 1, 0.22)      # light: the land is pale
	cl.add_child(vg)
	overlay = Overlay.new(); overlay.view = self; cl.add_child(overlay)
	bounty = Bounty.new(); bounty.name = "Bounty"; bounty.view = self; cl.add_child(bounty)
	bounty.gate_gold.connect(func(at: Vector3): fx.heard.emit("gate_gold", at))

# the battle's light, sky and colours, in any node: the unit stage has them too (godot/ui/core/unit_stage_rig.gd). Returns [Environment, sun]
static func world(home: Node) -> Array:
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color("#cdbf98")
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("#f2d6ac")
	env.ambient_light_energy = 0.4
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.tonemap_exposure = 0.95
	env.tonemap_white = 1.6
	env.fog_enabled = true
	env.fog_mode = Environment.FOG_MODE_DEPTH
	env.fog_light_color = Color("#cdbf98")
	env.fog_depth_begin = 70.0
	env.fog_depth_end = 150.0
	env.fog_density = 1.0
	env.glow_enabled = true
	env.glow_intensity = 0.55
	env.glow_bloom = 0.04
	env.glow_hdr_threshold = 0.95
	env.glow_blend_mode = Environment.GLOW_BLEND_MODE_SOFTLIGHT
	env.ssao_enabled = true         # Forward+ only; the Compatibility renderer skips it
	env.ssao_radius = 1.2
	env.ssao_intensity = 1.2
	env.adjustment_enabled = true
	env.adjustment_saturation = 1.16   # painted, warm and saturated (Warcraft 3 vibes, Evan 2026-12-19)
	env.adjustment_contrast = 1.1
	var we := WorldEnvironment.new(); we.environment = env; home.add_child(we)
	var sun := DirectionalLight3D.new(); sun.name = "Sun"
	sun.light_color = Color("#ffe0b0")
	sun.light_energy = 1.6
	sun.shadow_enabled = true
	sun.shadow_opacity = 0.62
	sun.shadow_blur = 1.5
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	sun.directional_shadow_max_distance = 110.0
	home.add_child(sun)
	sun.look_at_from_position(Vector3(-6, 14, 9), Vector3.ZERO)
	return [env, sun]

var _base := Rect2()
var _sun_reach := 110.0       # how far the shadows go on solo's lane

# where the player's base stands (x, z on the ground): the scenery keeps clear of it, the build view frames it.
# Rect2() for none (then your camp stands there).
# row: every base of a co-op team, side by side (field.bases); drawn with the next battle
func set_base_box(r: Rect2, row := []) -> void:
	camera.set_row(row.size() > 1, r)
	field.bases = row
	_base = r
	field.place_base(r)
	if r.has_area(): camera.set_base_box(r)
	if state != null: field.build_scenery(int(state.enemy.get("seed", 1)) if state.get("enemy") != null else 1)

# the Accessibility options that change the picture: calm effects, and the colourblind-safe team colours
func set_access(calm: bool, safe: bool) -> void:
	fx.calm = calm; power.set_calm(calm); bounty.calm = calm; units.entrances.calm = calm
	field.set_calm(calm)
	BM.TEAM = ["#2f7fd8", "#e39400"] if safe else ["#3d6fd6", "#cc4538"]
	units.set_safe(safe); overlay.safe = safe
	field.set_teams(BM.TEAM)

# a new battle (or the same one again after a reload): forget everything drawn for the old one
func show_battle(st: Dictionary) -> void:
	state = st
	units.clear(); fx.clear(); power.clear(); bounty.begin(st)
	_clock = -1.0; _vclock = -1.0
	_lay(st)
	units.player_cols = int(st.get("players", 1)) > 1
	fx.tower_kinds = fx.TowerShot.kinds(st)
	units.refresh_art()
	field.refresh_art()
	units.prefetch(st)
	sleeper.show_battle(st)
	var lv: Array = st.sides.slice(0, 2).map(field.Tower.level_of)
	var kinds: Array = range(2).map(func(i): return field.Tower.kind_of(st, i))
	field.Tower.trim(lv + lv.map(func(n): return n + 1), kinds)
	for tw in field.towers: tw.kind = kinds[tw.i]; tw.reset()
	_gate_t = -1.0
	if st.get("lord") != null: _gate_t = GATE_TIME; field.towers[1].burst()   # a battle loaded with him already out: no second burst

# the battlefield of this battle: its lane's size, its twists and its scenery
func _lay(st: Dictionary) -> void:
	var lh: float = st.get("laneHalf", L.LANE_HALF)
	var x1 := L.foe_x(st.get("laneLen", L.LEN))
	way = L.way(st); units.way = way; fx.way = way; bounty.way = way
	field.set_way(way, range(way.lanes).map(func(p): return L.player_col(p)) if way.gap and st.sides[0].strip >= 0 else []); field.set_lane(lh, x1); camera.set_lane(lh, x1, way)
	units.foe_x = x1; fx.scars.foe_x = x1
	var far: float = maxf(1.0, camera.far_out)   # a bigger lane is looked at from further away: no thicker haze and no lost shadows for that
	var rules: Dictionary = st.get("twists", {})
	field.set_scorch(float(rules.scorch.half) if rules.has("scorch") else 0.0)
	field.style_fog(env, rules.has("fog"))
	_haze = Vector2(env.fog_depth_begin, env.fog_depth_end) * far
	_further = 0.0; _air()
	var seed_v := 1
	if st.get("enemy") != null: seed_v = int(st.enemy.get("seed", 1)) if st.enemy.get("seed") != null else 1
	field.ground = int(st.enemy.get("ground", -1)) if st.get("enemy") != null else -1
	if "clearing" in field: field.clearing = 6.5 if st.has("outpost") else 0.0
	field.build_scenery(seed_v if seed_v else 1)
	if outpost != null: outpost.queue_free(); outpost = null
	if st.has("outpost"):
		outpost = OutpostView.new(); outpost.name = "Outpost"; add_child(outpost)
		outpost.lay(st, field)
		outpost.taken.connect(func(team: int, at: Vector3): fx.heard.emit("captured" if team == 0 else "captured_foe", at))
	if blade != null: blade.queue_free(); blade = null
	if st.has("blade"):
		blade = BladeView.new(); blade.name = "Blade"; add_child(blade)
		blade.setup(fx, units); blade.way = way
		blade.taken.connect(func(team: int, at: Vector3): fx.heard.emit("captured" if team == 0 else "captured_foe", at))

# a unit's ability move: its model's `ability` clip once (Warband), else its attack; for the rules' ability signal
func play_ability(unit_id: int) -> bool:
	return units.play_ability(unit_id)

# turned, the camera may stand much further off than the haze and the shadows were made for (battle_camera.gd further)
var _haze := Vector2(70.0, 150.0)
var _further := 0.0
func _air() -> void:
	var k: float = camera.further()
	if absf(k - _further) < 0.004: return
	_further = k
	env.fog_depth_begin = _haze.x * k; env.fog_depth_end = _haze.y * k
	sun.directional_shadow_max_distance = _sun_reach * maxf(1.0, camera.far_out) * k

func _process(dt: float) -> void:
	if auto_draw: draw(dt)

func draw(rdt: float) -> void:
	var t0 := Time.get_ticks_usec()
	real_dt = rdt
	_t += rdt
	Ink.tone(env)      # (the scenes between battles, godot/ui/stage/stage.gd, have another curve)
	var st = state
	_animate_scenery(rdt)
	if st != null: _air()
	field.tick(rdt)
	fx.begin_frame()
	if st != null:
		var clock: float = st.round * 1000.0 + st.t
		var ticked := clock != _clock
		_clock = clock
		var a := clampf(alpha, 0.0, 1.0)
		var vclock := clock - (1.0 - a) * L.DT
		var sdt := 0.0 if _vclock < 0 else clampf(vclock - _vclock, 0.0, 0.5)
		if st.phase != "combat": sdt = 0.0 if not ticked else sdt
		_vclock = vclock
		units.update(st, sdt, a, ticked, rdt)
		sleeper.update(st, rdt)
		if st.get("lord") != null: _gate(st, rdt)
		for i in 2: field.towers[i].update(st.sides[i], rdt, _t, fx, st.sides.filter(func(s): return i == 0 and s.team == 0 and s.idx > 0))
		fx.update(st, sdt, rdt, _t, units, field.towers)
		bounty.step(st, rdt)
		if outpost != null: outpost.tick(st, rdt)
		if blade != null: blade.tick(st, sdt, rdt)
		camera.h_offset = fx.jolt * 0.7 * sin(_t * 47.0); camera.v_offset = fx.jolt * sin(_t * 39.0 + 1.0)
	fx.end_frame()
	cpu_usec = Time.get_ticks_usec() - t0
	overlay.queue_redraw()

func _animate_scenery(rdt: float) -> void:
	var t := _t
	var i := 0
	for f in field.flames:
		var j := 0
		for c in f.get_children():
			if c is MeshInstance3D:
				var k := 0.8 + 0.25 * sin(t * (9 + j * 3) + i * 2 + j) + 0.1 * sin(t * 23 + j)
				var base := 1.0 if j == 1 else 0.7
				c.scale = Vector3(k * base, k * base * 1.1, k * base)
				c.rotation.y = t * 2 + j
			elif c is OmniLight3D:
				c.light_energy = 1.4 + 0.3 * sin(t * 13 + i)
			j += 1
		i += 1
	for sm in field.smokers:
		sm.t -= rdt
		if sm.t <= 0:
			sm.t = 0.3 + randf() * 0.2
			fx.smoke(sm.pos + Vector3((randf() - 0.5) * 0.2, 0, (randf() - 0.5) * 0.2), Color("#8d8580"), 2.4, 0.18, 0.75, 0.32, Vector3(0.25, 0.9, -0.1))

# the last boss's gate bursts (Sim.gateBreaks): his tower blows open, and the fire runs down the lane to your end
const GATE_TIME := 1.1
var _gate_t := -1.0
func _gate(st: Dictionary, rdt: float) -> void:
	var x1: float = field.foe_x
	if _gate_t < 0:
		_gate_t = 0.0
		field.towers[1].burst()   # his tower stands empty
		fx.flash(Vector3(x1 - 1.0, 2.5, 0), Color("#ffb45a"), 6.0 if fx.calm else 15.0, 0.6)
		fx.sparks(Vector3(x1 - 1.0, 2.0, 0), Color("#ff9a3c"), 40, 9.0, 1.2, 0.2)
		fx.puffs(Vector3(x1 - 1.0, 1.0, 0), Color("#5a4a44"), 14, 1.6, 1.8, 2.0, 2.0, 0.6)
	if _gate_t >= GATE_TIME: return
	var was := _gate_t
	_gate_t = minf(GATE_TIME, _gate_t + minf(rdt, 0.05))
	var x0: float = L.TOWER_X[0] + 3.0
	var wide: float = st.get("laneHalf", L.LANE_HALF) * L.SZ
	var a := lerpf(x1, x0, was / GATE_TIME); var b := lerpf(x1, x0, _gate_t / GATE_TIME)
	fx.scars.gate(a, b, wide)
	for i in ceili((_gate_t - was) * (90.0 if fx.calm else 420.0)):
		var p := Vector3(lerpf(a, b, randf()), 0.3 + randf() * 0.6, (randf() * 2.0 - 1.0) * wide)
		fx.flash(p, Color("#ff8a2e") if randf() < 0.7 else Color("#ffd27a"), 1.6 + randf() * 1.6, 0.45)
		fx.ember(p, Color("#ffb04a"), Vector3(-1.5, 2.0 + randf() * 2.0, 0), 1.0 + randf() * 0.6, 0.1)
		if i % 3 == 0: fx.puffs(p, Color("#4a3d38"), 1, 1.0, 1.6, 0.4, 1.2, 0.5)

# a unit's place on screen (for taps and the controller's inspect), or Vector2.INF
func screen_pos(id: int) -> Vector2:
	var r = units.recs.get(id)
	if r == null: return Vector2.INF
	var at := Vector3(r.x, units.top_of(r) * 0.55, r.z)
	return Vector2.INF if camera.is_position_behind(at) else camera.unproject_position(at)

# the living units whose body is under a point of the screen: [[how far from the camera, id], ...], in no order. A body is an
# upright capsule, as wide as the unit and as tall. px: UI pixels per 1080p pixel
func units_at(p: Vector2, px := 1.0) -> Array:
	var out := []
	for r in units.recs.values():
		if r.dying >= 0 or r.u.dead or r.u.dugT > 0 or r.come and r.come.air(): continue      # (one that leaps over your base is in nobody's way)
		var top: float = units.top_of(r)
		var low := Vector3(r.x, top * (0.45 if r.type == "flyer" else 0.05), r.z)
		var high := Vector3(r.x, top * 0.95, r.z)
		if camera.is_position_behind(low) or camera.is_position_behind(high): continue
		var a := camera.unproject_position(low)
		var wide: float = ({"brute": 0.75, "siege": 0.85, "flyer": 0.8}.get(r.type, 0.5) as float) * r.size
		var half := maxf(7.0 * px, a.distance_to(camera.unproject_position(low + camera.global_basis.x * wide)))
		if Geometry2D.get_closest_point_to_segment(p, a, camera.unproject_position(high)).distance_to(p) <= half:
			out.append([camera.global_position.distance_to((low + high) / 2.0), r.id])
	return out
