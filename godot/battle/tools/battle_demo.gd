# A scripted battle to watch the 3D battle view with: the same scenario and bot as godot/tests/scripted.gd, the
# battle ticking in real time (20 ticks a second), the camera gliding to your base between rounds.
#
# Run:   godot --path . res://godot/battle/tools/battle_demo.tscn [-- --seed 3 --players 2]
# Keys:  1 / 2 / 4 speed, Space pause, B build view, R restart, N next battle, Home reset the camera, F3 frame stats.
#        Mouse: drag to pan, wheel to zoom. Controller: right stick pans, RT fast-forward.
#
# Pictures without a display (under xvfb, software GL):
#   godot --path . --rendering-driver opengl3 res://godot/battle/tools/battle_demo.tscn -- --shots <dir> \
#         --shot start:t=1 --shot mid:t=55 --shot close:t=55,zoom=0.3,panx=0,panz=0 [--seed 3] [--players 2] [--size 1600x900]
#   Each --shot is name:key=value,...  t = battle seconds (combat time), zoom (1 = whole lane), panx / panz (world units
#   from the framing's centre), build=1 (the build view), units=N (top the lane up to N units first).
#   --hero brunna_thunderhand puts that hero into the thick of the fight, one on each side, at the size the game draws heroes; hero=1 in a --shot looks at yours, hero=2 at the enemy's. Several, with commas, make a little army.
#   --giant 0/40 puts the Sleeping Giant across the lane; he wakes 40 battle seconds in, on side 0 (yours) or 1. gx=1 in a --shot looks at the middle of the lane, where he lies, gx=2 at him once he is up.
#   you=3/0.55 and foe=4/0.3 in a --shot (or --tower you=3/0.55,foe=4/0.3 for the whole battle) give that side's tower
#   so many upgrades and that share of its life; watch=1 looks at your tower, 2 at the enemy's; lord=1 breaks the last boss's gate.
# Benchmark (frame time and the view's own CPU time with N units on the lane):
#   godot --path . --rendering-driver opengl3 res://godot/battle/tools/battle_demo.tscn -- --bench 150,300 [--frames 120]
extends Node

const Sim := preload("res://godot/sim/sim.gd")
const GD := preload("res://godot/sim/game_data.gd")
const Trace := preload("res://godot/tests/scripted.gd")
const L := preload("res://godot/battle/battle_lane.gd")

@onready var view = $BattleView
var st: Dictionary
var sc: Dictionary
var seed_value := 3
var players := 1       # 2 to 4: co-op
var sunder := false    # the Sundered Field
var ground := -1
var hero := ""
var giant := []        # the Sleeping Giant: [whom he joins, when he wakes (battle seconds)]
var heroes := []       # that hero, on either side
var speed := 1.0
var paused := false
var acc := 0.0
var build_wait := 0.0
var hud: Label
var help: Label
var show_stats := true
var _fps := 0.0
var _view_ms := 0.0
var _sim_ms := 0.0
var towers := {}       # "you" / "foe" -> "upgrades/share of its life"

func _ready() -> void:
	GD.ensure()
	var args := OS.get_cmdline_user_args()
	var shots := []
	var shot_dir := ""
	var bench := []
	var frames := 120
	var i := 0
	while i < args.size():
		var a: String = args[i]
		match a:
			"--seed": seed_value = int(args[i + 1]); i += 1
			"--coop": players = 2
			"--hero": hero = args[i + 1]; i += 1
			"--giant": giant = [int(args[i + 1].get_slice("/", 0)), float(args[i + 1].get_slice("/", 1))]; i += 1
			"--sunder": sunder = true
			"--ground": ground = int(args[i + 1]); i += 1
			"--players": players = int(args[i + 1]); i += 1
			"--lane":   # other co-op numbers for the lane: how much wider each extra player makes it / how much longer it is
				GD.COOP_CFG.laneWiden = float(args[i + 1].get_slice("/", 0)); GD.COOP_CFG.laneLengthen = [0, 1, 1, 1].map(func(k): return k * float(args[i + 1].get_slice("/", 1))); i += 1
			"--shots": shot_dir = args[i + 1]; i += 1
			"--shot": shots.append(args[i + 1]); i += 1
			"--size":
				var p: PackedStringArray = args[i + 1].split("x"); i += 1
				get_window().size = Vector2i(int(p[0]), int(p[1]))
			"--bench":
				for n in args[i + 1].split(","): bench.append(int(n))
				i += 1
			"--frames": frames = int(args[i + 1]); i += 1
			"--speed": speed = float(args[i + 1]); i += 1
			"--tower":
				for kv in args[i + 1].split(","): towers[kv.get_slice("=", 0)] = kv.get_slice("=", 1)
				i += 1
			"--calm": view.fx.calm = true; view.power.set_calm(true)
			"--safe": view.units.set_safe(true); view.field.set_teams(["#2f7fd8", "#e39400"])
			"--full": view.units.full_models = true
		i += 1
	_make_hud()
	# where the base will stand (the build grid comes later): the default the camera already frames
	view.set_base_box(view.camera.base_box)
	new_battle()
	if shot_dir != "":
		await _shots(shot_dir, shots)
		get_tree().quit()
	elif bench.size():
		await _bench(bench, frames)
		get_tree().quit()

# ---------- the battle ----------
func new_battle() -> void:
	sc = Trace.scenario(seed_value)
	var opts: Dictionary = sc.opts.duplicate(true)
	if players > 1:
		sc["r2"] = Trace.Lcg.new(seed_value + 500)
		sc["pools"] = []
		var ids: Array = GD.BUILDINGS.filter(func(b): return b.kind == "spawner").map(func(b): return b.id)
		seed(seed_value); ids.shuffle()
		for k in players - 1: sc.pools.append(ids.slice(k * 6, k * 6 + 6))
		opts["coop"] = range(players - 1).map(func(k): return {"ids": sc.pools[k], "enemy": Sim.rollEnemy(seed_value + 101 + k), "player": {}, "foe": {}})
	opts.sunder = sunder
	if giant.size(): opts.twists = ["giant"]
	var foe := Sim.rollEnemy(seed_value)
	if ground >= 0: foe.ground = ground
	st = Sim.newBattle(sc.pool, foe, opts)
	_set_towers(towers)
	_build_phase()
	Sim.startRound(st)
	view.show_battle(st)
	view.camera.set_build_view(false, true)
	view.camera.reset_view()
	view.camera.snap()
	acc = 0.0

func _set_towers(d: Dictionary) -> void:
	for k in d:
		var sd = st.sides[0 if k == "you" else 1]
		var v: PackedStringArray = str(d[k]).split("/")
		while sd.towerLvl < int(v[0]): Sim.raiseTower(sd, sd)
		sd.towerHp = sd.towerMaxHp * float(v[1])

# the bot builds (every player in co-op), then the round starts
func _build_phase() -> void:
	Trace.bot(st, sc.r, sc.pool)
	for k in players - 1: _coop_bot(2 + 2 * k, sc.pools[k])

# a co-op partner: places what it can afford from its own pool, upgrades now and then
func _coop_bot(si: int, pool: Array) -> void:
	var side = st.sides[si]
	var r = sc.r2
	for k in 20:
		var id: String = pool[int(floorf(r.next() * pool.size()))]
		var def: Dictionary = GD.DEF[id]
		if side.gold < float(def.cost): continue
		var done := false
		for y in int(GD.CFG.gridH):
			if done: break
			for x in int(GD.CFG.gridW):
				if Sim.canPlace(side, def, x, y, 0):
					Sim.place(st, si, id, x, y, 0); done = true; break
	for b in side.placed.duplicate():
		if Sim.needsPath(b, b.level): Sim.choosePath(st, si, b.uid, "A" if r.next() < 0.5 else "B")
		if r.next() < 0.3: Sim.upgrade(st, si, b.uid, "A" if r.next() < 0.5 else "B")

# one battle tick, with the round breaks handled by the bot
func _tick() -> void:
	var t0 := Time.get_ticks_usec()
	Sim.tick(st, L.DT)
	_sim_ms = lerpf(_sim_ms, (Time.get_ticks_usec() - t0) / 1000.0, 0.1)

func _process(delta: float) -> void:
	if st.is_empty(): return
	if st.phase == "combat":
		if not paused:
			acc += delta * speed
			var n := 0
			while acc >= L.DT and st.phase == "combat" and n < 12:
				_tick(); acc -= L.DT; n += 1
			if st.phase != "combat": acc = 0.0
		view.alpha = acc / L.DT
	elif st.phase == "build":
		# between rounds: look over your base for a moment, then the next round
		view.camera.set_build_view(true)
		view.alpha = 1.0
		build_wait += delta * (1.0 if not paused else 0.0)
		if build_wait > 2.6 / maxf(1.0, speed * 0.5):
			build_wait = 0.0
			_build_phase()
			Sim.startRound(st)
			view.camera.set_build_view(false)
	else:
		view.alpha = 1.0
	_fps = lerpf(_fps, 1.0 / maxf(1e-4, delta), 0.05)
	_view_ms = lerpf(_view_ms, view.cpu_usec / 1000.0, 0.1)
	_update_hud()

func _unhandled_input(e: InputEvent) -> void:
	if e.is_action_pressed("tow_speed"):
		speed = 1.0 if speed > 1.0 else 2.0
	if not (e is InputEventKey and e.pressed and not e.echo): return
	match e.keycode:
		KEY_1: speed = 1.0
		KEY_2: speed = 2.0
		KEY_3, KEY_4: speed = 4.0
		KEY_SPACE: paused = not paused
		KEY_B: view.camera.set_build_view(view.camera.build_goal < 0.5)
		KEY_R: new_battle()
		KEY_N: seed_value += 1; new_battle()
		KEY_HOME: view.camera.reset_view()
		KEY_F3: show_stats = not show_stats

# ---------- the HUD: a painted plate at the top, the keys at the bottom ----------
func _make_hud() -> void:
	var cl := CanvasLayer.new(); cl.layer = 5; add_child(cl)
	hud = Label.new()
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.09, 0.075, 0.1, 0.82); sb.border_color = Color("#d9a441"); sb.set_border_width_all(2)
	sb.set_corner_radius_all(6); sb.content_margin_left = 14; sb.content_margin_right = 14; sb.content_margin_top = 6; sb.content_margin_bottom = 6
	sb.shadow_color = Color(0, 0, 0, 0.35); sb.shadow_size = 4
	hud.add_theme_stylebox_override("normal", sb)
	hud.add_theme_color_override("font_color", Color("#efe4c8"))
	hud.add_theme_color_override("font_outline_color", Color(0.08, 0.05, 0.06))
	hud.add_theme_constant_override("outline_size", 4)
	hud.add_theme_font_size_override("font_size", 17)
	hud.position = Vector2(14, 12)
	cl.add_child(hud)
	help = Label.new()
	help.text = "1 2 4  speed     Space  pause     B  build view     drag  pan     wheel  zoom     R  restart     N  next battle"
	help.add_theme_color_override("font_color", Color(0.95, 0.91, 0.8, 0.85))
	help.add_theme_color_override("font_outline_color", Color(0.08, 0.05, 0.06))
	help.add_theme_constant_override("outline_size", 4)
	help.add_theme_font_size_override("font_size", 13)
	help.set_anchors_preset(Control.PRESET_BOTTOM_LEFT)
	help.position = Vector2(16, get_window().size.y - 30)
	cl.add_child(help)

func _update_hud() -> void:
	var secs := int(st.t)
	var txt := "Round %d   %d:%02d   %s" % [st.round, secs / 60, secs % 60, ("paused" if paused else "x%d" % int(speed))]
	txt += "   Units %d" % st.units.size()
	if show_stats:
		txt += "   |   %d fps   view %.1f ms   battle %.2f ms/tick" % [roundi(_fps), _view_ms, _sim_ms]
	hud.text = txt
	help.position.y = get_window().size.y - 30

# ---------- pictures ----------
func _parse_shot(s: String) -> Dictionary:
	var name := s.get_slice(":", 0)
	var o := {"name": name, "t": 5.0, "zoom": 1.0, "panx": 0.0, "panz": 0.0, "build": false, "units": 0, "focus": 0.0, "watch": 0.0, "lord": 0.0, "run": 0.0}
	for kv in s.get_slice(":", 1).split(",", false):
		var k := kv.get_slice("=", 0); var v := kv.get_slice("=", 1)
		o[k] = (v == "1") if k == "build" else (v if k in ["you", "foe"] else float(v))
	return o

# runs the battle on (no drawing) to just before time t, then drawing every tick for the last stretch so the
# animations, shots and smoke are what they would be when watching
func _run_to(t: float, warm := 3.0, top_up := 0) -> void:
	while st.phase != "over" and st.time < t - warm:
		_step_battle()
		if top_up: _top_up(top_up)
	view.auto_draw = false
	while st.phase != "over" and st.time < t:
		_step_battle()
		if top_up: _top_up(top_up)
		view.alpha = 1.0
		view.draw(L.DT)

func _heroes() -> void:
	if hero == "": return
	var Defs = load("res://godot/battle/tools/hero_defs.gd")
	var defs := {}
	for b in Defs.all() + Defs.drafts(): if b.get("unit") != null: defs[b.unit.name.to_lower().replace(" ", "_")] = b
	var mid := 0.0; var n := 0
	for u in st.units: mid += u.pos; n += 1
	mid = mid / n if n else st.laneLen / 2.0
	heroes = heroes.filter(func(u): return u in st.units)
	var names := hero.split(",")
	for i in names.size():
		var d: Dictionary = defs[names[i]]
		for si in 2:
			if heroes.any(func(u): return u.side == si and u.name == d.unit.name): continue
			var far := 9.0 + 5.0 * (i / 3); var across := (2.5 if names.size() == 1 else 5.5 * (i % 3 - 1)) * (1 if si == 0 else -1)
			var u = Sim.makeUnit(st, si, d.unit.duplicate(true), mid + (-far if si == 0 else far), null, d.faction, d.element, false, across)
			u.hp = 1e6; u.maxHp = 1e6; heroes.append(u)
	if not view.units.look_of.is_valid():      # gold and its own element, before the rules know it
		var Looks = load("res://godot/battle/unit_looks.gd")
		view.units.look_of = func(u): return Looks.make(defs[u.name.to_lower().replace(" ", "_")].rarity, 1, null, u.se, str(u.sf), null) if u in heroes else Looks.of(st, u)

func _step_battle() -> void:
	if st.phase == "combat" and st.time > 8.0: _heroes()
	if giant.size() and st.has("giant") and st.giant.asleep and st.phase == "combat":
		if st.time >= giant[1]: st.giant.dealt = [0.0, 0.0]; st.giant.dealt[giant[0]] = st.giant.max; st.giant.hp = 0.0
		else: st.giant.hp = maxf(st.giant.hp, 1.0)
	if st.phase == "build":
		_build_phase(); Sim.startRound(st)
	_tick()

func _shots(dir: String, shots: Array) -> void:
	DirAccess.make_dir_recursive_absolute(dir)
	view.auto_draw = false
	hud.visible = true; help.visible = false; show_stats = false
	for s in shots:
		var o := _parse_shot(s)
		if o.t < st.time:
			new_battle(); view.auto_draw = false
		_run_to(o.t, 6.0 if o.units else 3.0, int(o.units))
		var tw := {}
		for k in ["you", "foe"]: if o.has(k): tw[k] = o[k]
		if tw.size() or o.lord > 0 or o.run > 0:
			_set_towers(tw)
			if o.lord > 0 and st.get("lord") == null: Sim.gateBreaks(st)
			for k in int(o.run if o.run > 0 else 40.0): view.draw(0.05)
		view.camera.set_build_view(o.build, true)
		view.camera.zoom = o.zoom
		view.camera.pan = Vector3(o.panx, 0, o.panz)
		if o.focus > 0 and view.units.recs.size():
			# the thick of the fight: the middle of the units nearest the front line
			var xs := []
			for r in view.units.recs.values(): xs.append(r.x)
			xs.sort()
			var mx: float = xs[xs.size() / 2]
			var c := Vector3.ZERO; var n := 0
			for r in view.units.recs.values():
				if absf(r.x - mx) < 6.0: c += Vector3(r.x, 0, r.z); n += 1
			view.camera.centre_on(c / maxi(1, n) + Vector3(o.panx, 0, o.panz))
		for u in heroes: if view.units.recs.has(u.id) and load("res://godot/battle/tools/hero_defs.gd").all().any(func(b): return b.unit.name == u.name): view.units.recs[u.id].tall = 1.25      # (battle_units.gd HERO, once their rules are in)
		if o.get("hero", 0.0) > 0: for u in heroes: if u.side == int(o.hero) - 1 and view.units.recs.has(u.id): view.camera.centre_on(Vector3(view.units.recs[u.id].x + o.panx, 0, view.units.recs[u.id].z + o.panz))
		if o.get("gx", 0.0) > 0: view.camera.centre_on(Vector3(L.wx(st.giant.unit.pos if o.gx > 1 and st.giant.unit != null else st.giant.pos) + o.panx, 0, o.panz))
		if o.watch > 0: view.camera.centre_on(Vector3((L.TOWER_X[0] if o.watch < 2 else view.field.foe_x) + o.panx, 0, o.panz))
		view.camera.snap()
		_update_hud()
		for k in 3:
			view.draw(0.0)
			view.camera.snap()
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var img := get_viewport().get_texture().get_image()
		var path: String = dir.path_join(o.name + ".png")
		img.save_png(path)
		print("shot %s: t=%.1f round %d units %d -> %s" % [o.name, st.time, st.round, st.units.size(), path])
		print("  batches: shadows %d rings %d glow %d puff %d" % [view.fx.shadows.n, view.fx.rings.n, view.fx.glow.n, view.fx.puff.n])
	var Kit = load("res://godot/battle/battle_kit.gd")
	if Kit.missing.size(): print("paints with no texture yet (add to textures/paints.txt): ", ", ".join(Kit.missing.keys()))

# ---------- benchmark ----------
# keeps the lane topped up to n units: random fighters from the buildings' units, spread along the middle of the lane
func _top_up(n: int) -> void:
	var specs := []
	for b in GD.BUILDINGS:
		if b.get("unit") != null: specs.append(b)
	var count := [0, 0]
	for u in st.units: count[u.side] += 1
	while count[0] + count[1] < n:
		var b: Dictionary = specs[randi() % specs.size()]
		var si := 0 if count[0] <= count[1] else 1
		# they come out at their own tower, like the real spawns, and march in
		var pos: float = randf_range(2.0, 34.0) if si == 0 else st.laneLen - randf_range(2.0, 34.0)
		Sim.makeUnit(st, si, b.unit, pos, null, b.faction, b.element, false)
		count[si] += 1

func _bench(counts: Array, frames: int) -> void:
	view.auto_draw = true
	speed = 1.0
	_run_to(4.0, 0.0)
	view.auto_draw = true
	var lines := []
	for n in counts:
		_top_up(n)
		# settle (models load and pools fill) before measuring
		for k in 30:
			_top_up(n)
			await get_tree().process_frame
		var view_us := 0
		var frame_us := 0
		var vmax := 0
		var anim_us := 0
		var ov_us := 0
		var fx_us := 0
		var t_last := Time.get_ticks_usec()
		var t_start := t_last
		var on_lane := 0
		for k in frames:
			_top_up(n)
			await get_tree().process_frame
			var now := Time.get_ticks_usec()
			frame_us += now - t_last; t_last = now
			view_us += view.cpu_usec; vmax = maxi(vmax, view.cpu_usec); anim_us += view.units.anim_usec; ov_us += view.overlay.draw_usec; fx_us += view.fx.fx_usec
			on_lane += view.units.recs.size()
		var line := "units %d (drawn %.0f): frame %.1f ms (%.1f fps), view scripts %.2f ms avg / %.2f ms max (of which animation players %.2f ms, effects %.2f ms), health bars %.2f ms, battle %.2f ms per tick, draw calls %d, primitives %d" % [
			n, float(on_lane) / frames, frame_us / 1000.0 / frames, 1e6 * frames / maxf(1.0, frame_us), view_us / 1000.0 / frames, vmax / 1000.0, anim_us / 1000.0 / frames, fx_us / 1000.0 / frames, ov_us / 1000.0 / frames,
			_sim_ms, Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)]
		print(line); lines.append(line)
	print("renderer: %s on %s" % [RenderingServer.get_current_rendering_method(), RenderingServer.get_video_adapter_name()])
