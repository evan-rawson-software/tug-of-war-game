# Pictures and clips of the marks big attacks leave on the lane (battle_scars.gd), from the battle's own view and camera.
#   godot --path . --rendering-driver opengl3 res://godot/battle/tools/scars_demo.tscn -- --out <dir> [--mode sheet|fight|duels|boss|strip|bench]
#         [--clip 8] [--at 3,8] [--zoom 0.5] [--x 0] [--calm] [--safe] [--none] [--size 1600x900]
# sheet: every mark, fresh, cooled, and fading. fight: two armies of the attackers that leave marks. duels: the same
# in small groups, easier to see. boss: the Ashen
# Warlord's gate and his blows. strip: marks beside and on the Scorched Ground twist. bench: what they cost in a crowd.
# --clip: seconds of frames, 24 a second; without it, a still at each time in --at. --none: the same without the marks.
extends Node

const Sim := preload("res://godot/sim/sim.gd")
const GD := preload("res://godot/sim/game_data.gd")
const L := preload("res://godot/battle/battle_lane.gd")
const Looks := preload("res://godot/battle/unit_looks.gd")
const View := preload("res://godot/battle/battle_view.tscn")

var view
var st: Dictionary
var a := {"--out": "user://scars", "--mode": "sheet", "--clip": "0", "--at": "3,8", "--size": "1600x900", "--zoom": "1", "--x": "0", "--n": "60,120", "--seed": "5"}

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
	view.auto_draw = false; view.show_banner = false; view.show_paused = false
	view.power.set_calm(a.has("--calm")); view.fx.calm = a.has("--calm")
	view.fx.scars.visible = not a.has("--none")
	if a.has("--safe"):
		view.units.set_safe(true); view.field.set_teams(["#2f7fd8", "#e39400"])
	seed(int(a["--seed"]))
	st = Sim.newBattle(GD.BUILDINGS.slice(0, 6).map(func(b): return b.id), Sim.rollEnemy(3), {"twists": ["scorch"]} if a["--mode"] == "strip" else {})
	Sim.startRound(st)
	_empty()
	view.show_battle(st)
	view.camera.set_build_view(false, true); view.camera.reset_view()
	view.camera.zoom = float(a["--zoom"]); view.camera.centre_on(Vector3(float(a["--x"]), 0, 0)); view.camera.snap()
	await call("_" + a["--mode"])
	get_tree().quit()

func _empty() -> void:
	st.units.clear(); st.bySide[0].clear(); st.bySide[1].clear()

func put(name: String, side: int, pos: float, lat: float, tough := 1.0) -> Object:
	for b in GD.BUILDINGS:
		if b.get("unit") == null or b.unit.name != name: continue
		var spec: Dictionary = b.unit.duplicate(true); spec.hp = float(spec.hp) * tough
		return Sim.makeUnit(st, side, spec, pos, null, b.faction, b.element, false, lat)
	for k in GD.SUMMONS:
		if GD.SUMMONS[k].name == name:
			var spec: Dictionary = GD.SUMMONS[k].duplicate(true); spec.hp = float(spec.hp) * tough
			return Sim.makeUnit(st, side, spec, pos, null, "Demons", "Fire", true, lat)
	push_error("no unit " + name); return null

func _shot(name: String) -> void:
	await get_tree().process_frame
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(a["--out"].path_join(name + ".png"))

func _sheet() -> void:
	view.overlay.visible = false
	var i := 0
	for q in [["scorch", 2.4], ["crater", 2.3], ["pit", 1.4], ["ice", 2.2], ["bolt", 2.4], ["gash", 2.2], ["cleave", 2.5]]:
		view.fx.scars.hit(q[0], -16.5 + i * 5.5, -2.6, q[1], 0.0 if q[0] in ["gash", "cleave"] else INF)
		view.fx.scars.hit(q[0], -16.1 + i * 5.5, 2.7, q[1], 0.0 if q[0] in ["gash", "cleave"] else INF)
		i += 1
	var was := 0.0
	for t in [0.3, 3.0, 9.0, 16.0]:
		while was < t:
			st.t += 0.05; was += 0.05; view.draw(0.05)
		await _shot("sheet_%02d" % int(t * 10))

# the battle's own rules run it; frames for a clip, or stills
func _film(from := 0) -> int:
	var secs := float(a["--clip"])
	var at := Array(a["--at"].split(",")).map(func(x): return roundi(float(x) * 24))
	var acc := 0.0
	var n := int((secs if secs > 0 else at.max() / 24.0) * 24) + 1
	for f in n:
		acc += 1.0 / 24.0
		while acc >= L.DT - 1e-6:
			if st.phase == "combat": Sim.tick(st, L.DT)
			acc -= L.DT
		view.alpha = acc / L.DT
		view.draw(1.0 / 24.0)
		if a.has("--follow"): view.camera.centre_on(Vector3(lerpf(float(a["--x"]), float(a["--follow"]), smoothstep(0.0, 1.0, float(f) / n)), 0, 0)); view.camera.snap()
		var part: PackedStringArray = a.get("--part", "0/1").split("/")    # --part 1/3: this process saves every third frame
		if secs > 0 and f % int(part[1]) != int(part[0]): continue
		if secs > 0: await _shot("f%04d" % (from + f))
		elif f in at: await _shot("%s_%d" % [a["--mode"], roundi(f / 2.4)])
	return n

func _fight() -> void:
	_armies()
	await _film()

# small groups along the lane, the victims frail, so the big ones walk on and leave their marks in the open
func _duels() -> void:
	for q in [["Earthshaker", 41, -4.6, 3], ["Rimehorn", 35, 4.6, 3], ["Thunder Rider", 27, -1.0, 2], ["Doomflinger", 20, 1.5, 2], ["Fallen Lancer", 25, 2.0, 2], ["Grunt", 42, 0.2, 0.5], ["Grunt", 40, 1.2, 0.5], ["Pikeman", 36, 0.6, 0.6], ["Cinder Ghoul", 38, 0.0, 0.4]]: put(q[0], 0, q[1], q[2], q[3])
	for q in [["Greater Demon", 53, 0.4, 1.2], ["Grunt", 47, -4.8, 0.6], ["Grunt", 56, -4.2, 0.6], ["Pikeman", 63, -4.4, 0.6], ["Grunt", 48, 4.4, 0.35], ["Grunt", 53, 5.0, 0.35], ["Grunt", 58, 4.2, 0.35], ["Pikeman", 64, 4.8, 0.35], ["Cinder Ghoul", 60, 0.6, 0.4], ["Cinder Ghoul", 66, -1.5, 0.4], ["Grunt", 69, 1.0, 0.6], ["Doomflinger", 80, -2.0, 1.5]]: put(q[0], 1, q[1], q[2], q[3])
	await _film()

func _armies() -> void:
	var rows := [["Earthshaker", 44, -3.5], ["Thunder Rider", 40, 0.5], ["Fallen Lancer", 38, 3.6], ["Doomflinger", 30, -1.5], ["Cinder Ghoul", 45, 1.5], ["Cinder Ghoul", 45, 3.0], ["Cinder Ghoul", 44, -0.6], ["Pikeman", 46, -1.8], ["Grunt", 46, 5.0], ["Ember Archer", 36, 5]]
	var foes := [["Greater Demon", 57, 1.0], ["Rimehorn", 58, -3.0], ["Doomflinger", 71, 3.0], ["Fallen Lancer", 62, 4.8], ["Cinder Ghoul", 55, 4.0], ["Cinder Ghoul", 55, -1.5], ["Grunt", 54, 2.6], ["Pikeman", 54, -4.6], ["Thunder Rider", 60, -5.0], ["Frostbreaker", 56, -0.4]]
	for q in rows: put(q[0], 0, q[1], q[2], 1.0 if q[0] == "Cinder Ghoul" else 2.2)
	for q in foes: put(q[0], 1, q[1], q[2], 1.0 if q[0] == "Cinder Ghoul" else 2.2)

func _strip() -> void:
	_armies()
	await _film()

func _boss() -> void:
	st.sides[1].rules = {"warlord": true}
	for x in 3: put("Pikeman", 0, 84.0 + x * 3, x * 2 - 2.0)
	var e = st.sides[1]
	e.towerHp = e.towerMaxHp * float(GD.CFG.gateAt) + 1.0
	for i in 12: Sim.tick(st, L.DT); view.draw(L.DT)
	e.towerHp = e.towerMaxHp * float(GD.CFG.gateAt) - 1.0
	var clip := float(a["--clip"])
	var n := 0
	if clip > 0: a["--clip"] = "1.6"
	else: a["--at"] = "0.5,1.5"
	n = await _film()
	Sim.startRound(st)
	for q in [["Earthshaker", 78, -2.0], ["Pikeman", 80, 1.0], ["Pikeman", 80, 3.0], ["Grunt", 79, -4.0], ["Winterguard Knight", 81, 0.0], ["Paladin", 77, 4.0]]: put(q[0], 0, q[1], q[2], 6.0)
	a["--clip"] = str(clip)
	if clip <= 0: a["--at"] = "4,8"; a["--mode"] = "warlord"
	await _film(n)

func _bench() -> void:
	var names := GD.BUILDINGS.filter(func(b): return b.get("unit") != null).map(func(b): return b.unit.name)
	for k in a["--n"].split(","):
		for marks in [false, true]:
			seed(5); _empty(); view.units.clear(); view.fx.clear(); view.power.clear()
			view.fx.scars.visible = marks
			var us := 0; var t0 := 0; var su := 0; var worst := 0
			for f in 50:
				while st.units.size() < int(k):
					var s: int = st.units.size() % 2
					put(names[randi() % names.size()], s, randf_range(30, 48) if s == 0 else randf_range(52, 70), randf_range(-6, 6))
				if marks:       # the lane full of marks, all of them near the middle
					while view.fx.scars.list.size() < 26: view.fx.scars.hit(["scorch", "crater", "ice", "bolt", "cleave"][randi() % 5], randf_range(-14, 14), randf_range(-5, 5), 2.4)
				if f % 3 == 0: Sim.tick(st, L.DT)
				view.alpha = (f % 3) / 3.0
				if f == 20: t0 = Time.get_ticks_usec()
				view.draw(1.0 / 60.0)
				if f >= 20: us += view.cpu_usec; su += view.fx.scars.usec; worst = maxi(worst, view.fx.scars.usec)
				await get_tree().process_frame
			if marks: await _shot("crowd_" + k)
			print("%s units, %s: marks %d, view scripts %.2f ms, marks' own %.3f ms (worst %.3f), frame %.1f ms, draw calls %d" % [k, "with marks" if marks else "no marks  ", view.fx.scars.list.size(),
				us / 30000.0, su / 30000.0, worst / 1000.0, (Time.get_ticks_usec() - t0) / 30000.0, Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)])
	print("on ", RenderingServer.get_video_adapter_name(), " ", RenderingServer.get_current_rendering_method())
