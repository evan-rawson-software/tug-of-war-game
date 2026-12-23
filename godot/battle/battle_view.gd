# The 3D battle view: draws a battle from godot/sim/sim.gd and never changes it. It reads st.units, st.fx, st.zones,
# st.sides, st.phase, st.round, st.t (and st.laneHalf, st.enemy.seed for the field).
#
# Use: add battle_view.tscn (or this script on a Node3D), call show_battle(st) once per battle, then each frame set
# `alpha` (how far the drawing is into the next battle tick, 0..1; the driver knows, see battle_demo.gd) before the
# view's _process runs, or call draw(rdt) yourself. The camera is `camera` (battle_camera.gd): set_build_view(true)
# glides to the build framing of your base end.
extends Node3D

const L := preload("res://godot/battle/battle_lane.gd")
const Field := preload("res://godot/battle/battle_field.gd")
const Units := preload("res://godot/battle/battle_units.gd")
const Fx := preload("res://godot/battle/battle_fx.gd")
const Looks := preload("res://godot/battle/unit_looks.gd")
const Power := preload("res://godot/battle/unit_power.gd")
const Cam := preload("res://godot/battle/battle_camera.gd")
const Overlay := preload("res://godot/battle/battle_overlay.gd")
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
var camera: Camera3D
var overlay: Control
var power                     # unit_power.gd: what the units' levels show round them
var sun: DirectionalLight3D
var env: Environment

var _clock := -1.0            # the battle's clock at the last tick seen (round * 1000 + t)
var _vclock := -1.0           # the clock the drawing was at
var _t := 0.0                 # real seconds (flames, crystals, smoke)

func _ready() -> void:
	var w := world(self); env = w[0]; sun = w[1]
	field = Field.new(); field.name = "Field"; add_child(field)
	fx = Fx.new(); fx.name = "Fx"; add_child(fx)
	units = Units.new(); units.name = "Units"; add_child(units)
	power = Power.new(); power.name = "Power"; add_child(power)
	power.fx = fx; fx.power = power; units.power = power
	units.fx_node = fx; units.shadows = fx.shadows; units.rings = fx.rings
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
	cl.add_child(vg)
	overlay = Overlay.new(); overlay.view = self; cl.add_child(overlay)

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

# where the player's base stands (x, z on the ground): the scenery keeps clear of it, the build view frames it.
# Rect2() for none (then your camp stands there).
func set_base_box(r: Rect2) -> void:
	field.set_base_box(r)
	if r.has_area(): camera.set_base_box(r)
	if state != null: field.build_scenery(int(state.enemy.get("seed", 1)) if state.get("enemy") != null else 1)

# the Accessibility options that change the picture: calm effects, and the colourblind-safe team colours
func set_access(calm: bool, safe: bool) -> void:
	fx.calm = calm; power.set_calm(calm)
	BM.TEAM = ["#2f7fd8", "#e39400"] if safe else ["#3d6fd6", "#cc4538"]
	units.set_safe(safe)
	field.set_teams(BM.TEAM)

# a new battle (or the same one again after a reload): forget everything drawn for the old one
func show_battle(st: Dictionary) -> void:
	state = st
	units.clear(); fx.clear(); power.clear()
	_clock = -1.0; _vclock = -1.0
	var lh: float = st.get("laneHalf", L.LANE_HALF)
	field.set_lane_half(lh); camera.set_lane_half(lh)
	var rules: Dictionary = st.get("twists", {})
	field.set_scorch(float(rules.scorch.half) if rules.has("scorch") else 0.0)
	# Thick Fog: a pale haze closes in on the lane
	env.fog_light_color = Color("#b9c2c4") if rules.has("fog") else Color("#cdbf98")
	env.fog_depth_begin = 28.0 if rules.has("fog") else 70.0
	env.fog_depth_end = 165.0 if rules.has("fog") else 150.0
	var seed_v := 1
	if st.get("enemy") != null: seed_v = int(st.enemy.get("seed", 1)) if st.enemy.get("seed") != null else 1
	field.build_scenery(seed_v if seed_v else 1)
	units.player_cols = int(st.get("players", 1)) > 1
	units.refresh_art()
	field.refresh_art()
	units.prefetch(st)
	for tw in field.towers: tw.erase("hp"); tw.erase("chip")
	_gate_t = -1.0 if st.get("lord") == null else GATE_TIME   # a battle loaded with him already out: no second burst
	field.towers[1].crystal.visible = st.get("lord") == null

# a unit's ability move: its model's `ability` clip once (Warband), else its attack; for the rules' ability signal
func play_ability(unit_id: int) -> bool:
	return units.play_ability(unit_id)

func _process(dt: float) -> void:
	if auto_draw: draw(dt)

func draw(rdt: float) -> void:
	var t0 := Time.get_ticks_usec()
	real_dt = rdt
	_t += rdt
	var st = state
	_animate_scenery(rdt)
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
		_towers(st, rdt)
		if st.get("lord") != null: _gate(st, rdt)
		fx.update(st, sdt, rdt, _t, units, field.towers)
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
				var base := 0.45 if f.has_meta("torch") and j == 0 else (0.32 if f.has_meta("torch") else (1.0 if j == 1 else 0.7))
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
	i = 0
	for tw in field.towers:
		tw.crystal.rotation.y = t * 1.3
		tw.crystal.position.y = 9.75 * 0.8 + sin(t * 2 + i) * 0.1
		tw.hmat.albedo_color.a = 0.22 + 0.08 * sin(t * 3 + i)
		i += 1

# the last boss's gate bursts (Sim.gateBreaks): his tower blows open, and the fire runs down the lane to your end
const GATE_TIME := 1.1
var _gate_t := -1.0
func _gate(st: Dictionary, rdt: float) -> void:
	var tw: Dictionary = field.towers[1]
	var x1: float = L.TOWER_X[1]
	if _gate_t < 0:
		_gate_t = 0.0
		tw.crystal.visible = false   # his tower stands empty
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

# the light of a side's tower: its element's (st.sides[side].towerEl, "" until one is picked), else its team's
func tower_col(side: int) -> Color:
	return Color(Looks.ECOL.get(state.sides[side].towerEl, field.towers[side].T.glow))

# the towers: a shake and dust when hit, rubble around the foot below half life, smoke (and embers) when low, a gold
# stud on the roof for each level
func _towers(st: Dictionary, rdt: float) -> void:
	for i in 2:
		var tw: Dictionary = field.towers[i]
		var sd = st.sides[i]
		var f: float = maxf(0.0, sd.towerHp / sd.towerMaxHp)
		var hp: float = tw.get("hp", -1.0)
		if hp >= 0 and f < hp - 1e-6:
			if tw.get("shake", 0.0) < 0.12:
				var a := randf() * TAU
				fx.puffs(Vector3(L.TOWER_X[i] + cos(a) * 1.4, 0.8 + randf() * 3, sin(a) * 1.4), Color("#cbbca0"), 2, 0.5, 0.6, 0.4, 0.5, 0.5)
				fx.heard.emit("tower_hit", Vector3(L.TOWER_X[i], 2.0, 0))
			tw.shake = 0.22; tw.chip_t = 0.35
		if hp < 0 or f > hp + 1e-6: tw.chip = f
		if f <= 0.0 and hp > 0.0: fx.scars.tower(i)
		tw.hp = f
		tw.shake = maxf(0.0, tw.get("shake", 0.0) - rdt)
		if tw.get("chip_t", 0.0) > 0: tw.chip_t -= rdt
		else: tw.chip = maxf(f, tw.get("chip", f) - rdt * 0.5)
		var j: float = 0.0 if fx.calm else tw.shake * 0.3
		tw.body.position = Vector3((randf() - 0.5) * j, 0, (randf() - 0.5) * j)
		tw.rubble.visible = f < 0.5
		for k in 6: tw.studs[k].visible = k < int(sd.towerLvl)
		# the crystal, its halo and the shots (battle_fx.gd) take the tower's element's colour
		var col := tower_col(i)
		if tw.get("col") != col:
			tw.col = col
			tw.crystal.material_override.albedo_color = col
			tw.hmat.albedo_color = Color(col, tw.hmat.albedo_color.a)
		if f < 0.35 and f > 0:
			tw.smoke_t = tw.get("smoke_t", 0.0) - rdt
			if tw.smoke_t <= 0:
				tw.smoke_t = 0.1 if f < 0.15 else 0.2
				fx.smoke(Vector3(L.TOWER_X[i] + (randf() - 0.5) * 1.4, 4.4, (randf() - 0.5) * 1.4), Color("#3d3438") if f < 0.15 else Color("#6a5f5c"), 2.6, 0.35, 1.2, 0.5, Vector3(0.3, 1.3, -0.1))
				if f < 0.15: fx.ember(Vector3(L.TOWER_X[i] + (randf() - 0.5) * 1.2, 4.6, (randf() - 0.5) * 1.2), Color("#ffb04a"), Vector3(0.2, 1.6, 0), 1.0, 0.07)

# a unit's place on screen (for taps and the controller's inspect), or Vector2.INF
func screen_pos(id: int) -> Vector2:
	var r = units.recs.get(id)
	if r == null: return Vector2.INF
	return camera.unproject_position(Vector3(r.x, units.top_of(r) * 0.55, r.z))
