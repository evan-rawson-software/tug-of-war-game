# Pictures and clips of how rarity and level show on the units (unit_looks.gd), from the battle's own view and camera.
#   godot --path . --rendering-driver opengl3 res://godot/battle/looks_demo.tscn -- --out <dir> [--mode sheet|fight|crowd|bench]
#         [--units pikeman,paladin,winterguard_knight] [--calm] [--clip 6] [--size 1600x900] [--safe]
# sheet: each unit at levels 1, 3, 5, 7 and 10, standing and mid-blow, close up. fight: blue against red, those units at
# low, middle and high level in the normal battle framing (--clip: that many seconds of frames at 24 a second).
# crowd: 60 units, all high level. bench: frame times with N units, plain against powerful.
extends Node

const Sim := preload("res://godot/sim/sim.gd")
const GD := preload("res://godot/sim/game_data.gd")
const L := preload("res://godot/battle/battle_lane.gd")
const Looks := preload("res://godot/battle/unit_looks.gd")
const View := preload("res://godot/battle/battle_view.tscn")

var view
var st: Dictionary
var a := {"--out": "user://looks", "--mode": "sheet", "--units": "ironhide,wyvern_rider,winterguard_knight", "--clip": "0", "--size": "1600x900", "--n": "60,120,200", "--level": "10"}
var lv := {}                   # unit id -> [level, path]

func _ready() -> void:
	GD.ensure()
	var args := OS.get_cmdline_user_args()
	for i in args.size():
		if args[i].begins_with("--"): a[args[i]] = args[i + 1] if i + 1 < args.size() and not args[i + 1].begins_with("--") else "1"
	var p: PackedStringArray = a["--size"].split("x")
	get_window().mode = Window.MODE_WINDOWED
	get_window().size = Vector2i(int(p[0]), int(p[1]))
	DirAccess.make_dir_recursive_absolute(a["--out"])
	view = View.instantiate(); add_child(view)
	view.auto_draw = false
	view.power.set_calm(a.has("--calm")); view.fx.calm = a.has("--calm")
	view.units.look_of = _look
	st = Sim.newBattle(GD.BUILDINGS.slice(0, 6).map(func(b): return b.id), Sim.rollEnemy(3), {})
	Sim.startRound(st)
	st.units.clear(); st.bySide[0].clear(); st.bySide[1].clear()
	view.show_battle(st)
	view.camera.set_build_view(false, true); view.camera.reset_view(); view.camera.snap()
	await call("_" + a["--mode"])
	get_tree().quit()

func _def(slug: String) -> Dictionary:
	for b in GD.BUILDINGS:
		if b.get("unit") != null and String(b.unit.name).to_lower().replace(" ", "_") == slug: return b
	return {}

func _look(u) -> Looks.Look:
	var q: Array = lv.get(u.id, [1, null])
	var b := _def(String(u.name).to_lower().replace(" ", "_"))
	return Looks.make(b.get("rarity", "Bronze"), q[0], q[1], u.se, str(u.sf))

func _put(slug: String, side: int, pos: float, lat: float, level: int, path) -> Object:
	var b := _def(slug)
	var spec: Dictionary = b.unit.duplicate(true)
	spec.hp = float(spec.hp) * 1.6
	var u = Sim.makeUnit(st, side, spec, pos, null, b.faction, b.element, false, lat)
	lv[u.id] = [level, path]
	return u

func _shot(name: String) -> void:
	await get_tree().process_frame
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(a["--out"].path_join(name + ".png"))

func _sheet() -> void:
	view.overlay.visible = false
	var slugs: PackedStringArray = a["--units"].split(",")
	var levels := [1, 3, 5, 7, 10]
	var cam := Camera3D.new(); cam.fov = 24; add_child(cam); cam.current = true
	for s in slugs:
		st.units.clear(); view.units.clear(); view.fx.clear(); view.power.clear()
		var b := _def(s)
		var gap := 3.0 if b.unit.kind in ["melee", "caster", "ranged"] and float(b.unit.get("rad", 0) if b.unit.get("rad") else 0) < 1.4 else 4.6
		var us := []
		for i in levels.size():
			var u = _put(s, 0, 50.0 + (i - 2) * gap / L.SX, 0.0, levels[i], null if levels[i] < 4 else ("A" if i % 2 == 0 else "B"))
			u.cd = 5.0; us.append(u)
		cam.position = Vector3(0, 1.4, 0) + Vector3(0, sin(0.36), cos(0.36)) * gap * 6.7
		cam.look_at(Vector3(0, 1.4 if gap < 4.0 else 2.0, 0))
		for r in 30: view.units.update(st, 0.05, 1.0, false); view.draw(0.05)
		for r in view.units.recs.values(): r.yaw = deg_to_rad(28)
		view.fx.clear(); view.power.clear()
		view.draw(0.0)
		await _shot("sheet_%s" % s)
		if a.has("--back"):
			for r in view.units.recs.values(): r.yaw = deg_to_rad(200)
			view.draw(0.0)
			await _shot("back_%s" % s)

func _draw(dt: float) -> void:
	st.t += dt
	view.draw(maxf(dt, 0.0))
	view.camera.snap()

func _fight() -> void:
	seed(5)
	var slugs: PackedStringArray = a["--units"].split(",")
	var levels := [2, 5, 10]
	for i in slugs.size():
		for j in 3:
			for side in 2:
				var x := 43.0 - j * 3.5 if side == 0 else 57.0 + j * 3.5
				_put(slugs[(i + j) % slugs.size()], side, x, (i - (slugs.size() - 1) / 2.0) * 4.2, levels[(i + (j if side == 0 else 2 - j)) % 3], ["A", "B"][(i + j + side) % 2])
	await _film()

# one unit at levels 2, 5 and 10 (far to near), each striking its own plain, very sturdy opponent
func _duel() -> void:
	seed(4)
	var s: String = a["--units"].get_slice(",", 0)
	var far: bool = float(_def(s).unit.rng) > 5
	for i in 3:
		var lat := (i - 1) * 4.4
		var u = _put(s, 0, 47.5 if not far else 41.0, lat, [2, 5, 10][i], [null, "A", "B"][i])
		var e = _put("pikeman", 1, 52.0, lat, 1, null)
		u.hp = 1e6; u.maxHp = 1e6; e.hp = 1e6; e.maxHp = 1e6; e.dmg = 0.0; e.spd = 0.0; e.traits = {}; u.lat = lat; e.lat = lat
	a["--zoom"] = a.get("--zoom", "0.34")
	await _film()

func _crowd() -> void:
	seed(5)
	_fill(int(a["--n"].get_slice(",", 0)))
	await _film()

func _fill(n: int) -> void:
	var defs := GD.BUILDINGS.filter(func(b): return b.get("unit") != null)
	var levels := [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
	while st.units.size() < n:
		var i: int = st.units.size(); var side := i % 2
		var b: Dictionary = defs[randi() % defs.size()]
		_put(String(b.unit.name).to_lower().replace(" ", "_"), side, randf_range(24, 47) if side == 0 else randf_range(53, 76), randf_range(-6, 6), int(a["--level"]) if a["--level"] != "mix" else levels[randi() % 10], ["A", "B"][randi() % 2])

# the battle's own rules run the fight; the pictures come every clip frame, or a few stills
func _film() -> void:
	var secs := float(a["--clip"])
	var dt := 1.0 / 24.0
	var n := int((secs if secs > 0 else 6.0) * 24)
	var acc := 0.0
	if a.has("--zoom"): view.camera.zoom = float(a["--zoom"])
	view.camera.centre_on(Vector3.ZERO); view.camera.snap()
	for f in n:
		acc += dt
		while acc >= L.DT and st.phase == "combat":
			Sim.tick(st, L.DT); acc -= L.DT
		view.alpha = acc / L.DT
		view.draw(dt)
		if secs > 0: await _shot("f%04d" % f)
		elif f in [40, 75, 110, 140]: await _shot("%s_%d" % [a["--mode"], f])

func _bench() -> void:
	view.auto_draw = false
	for n in a["--n"].split(","):
		for powered in [false, true]:
			a["--level"] = "10" if powered else "1"
			seed(5)
			st.units.clear(); st.bySide[0].clear(); st.bySide[1].clear(); view.units.clear(); view.fx.clear()
			var us := 0; var pw := 0; var frames := 0; var t0 := 0
			for f in 60:
				_fill(int(n))
				if f % 3 == 0: Sim.tick(st, L.DT)
				view.alpha = (f % 3) / 3.0
				if f == 20: t0 = Time.get_ticks_usec()
				view.draw(1.0 / 60.0)
				if f >= 20: us += view.cpu_usec; frames += 1
				await get_tree().process_frame
			var wall := Time.get_ticks_usec() - t0
			print("%s units, %s: scripts %.2f ms a frame, frame %.1f ms, draw calls %d, triangles %d, glows %d" % [n, "all level 10" if powered else "all level 1", us / 1000.0 / frames, wall / 1000.0 / frames,
				Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME), view.fx.glow.n])
	print("on ", RenderingServer.get_video_adapter_name())
