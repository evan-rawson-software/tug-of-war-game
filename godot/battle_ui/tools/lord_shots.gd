# Pictures of the last boss's second phase on the whole battle screen, HUD and all: the Ashen Warlord coming out of his gate, in a
# crowd with him picked (his portrait in the console), falling, and the battle report, won or lost.
#   godot --path . --rendering-driver opengl3 res://godot/battle_ui/tools/lord_shots.tscn -- --art=warband --out <dir>
#         [--size 1600x900] [--players 2] [--lose] [--calm] [--clip]   (--clip: every frame of his coming out, 24 a second)
extends Node

const Sim := preload("res://godot/sim/sim.gd")
const GD := preload("res://godot/sim/game_data.gd")
const Ctl := preload("res://godot/battle_ui/battle_controller.gd")
const L := preload("res://godot/battle/battle_lane.gd")

var scr
var ctl
var out := "user://lord"

func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	var get_ := func(k: String, d: String) -> String: return a[a.find(k) + 1] if a.find(k) >= 0 and a.find(k) + 1 < a.size() else d
	out = get_.call("--out", out)
	DirAccess.make_dir_recursive_absolute(out)
	var p: PackedStringArray = get_.call("--size", "1600x900").split("x")
	get_window().mode = Window.MODE_WINDOWED; get_window().size = Vector2i(int(p[0]), int(p[1]))
	var setup: Dictionary = Ctl.sample_setup(7)
	setup.enemy.name = GD.RUN.NAMES.boss if GD.RUN.get("NAMES") is Dictionary and GD.RUN.NAMES.has("boss") else "The Ashen Warlord"
	setup.opts.enemy = {"rules": {"warlord": true}, "towerHp": 4000}
	var n := int(get_.call("--players", "1"))
	if n > 1:
		setup.opts.coop = []
		for k in n - 1: setup.opts.coop.append({"ids": ["h_frost", "o_earth", "e_storm"], "enemy": Sim.rollEnemy(20 + k), "player": {}, "foe": {}})
	scr = load("res://godot/battle_ui/battle_screen.tscn").instantiate()
	add_child(scr)
	await get_tree().process_frame
	scr.start(setup, {"record": {}, "music": "boss"})
	if "--calm" in a: scr.set_access({"calm": true})
	ctl = scr.ctl
	await _wait(1.5)
	seed(3)
	for e in [["h_fire", 0, 0], ["e_earth", 2, 3], ["o_earth", 4, 3]]: ctl.pick_card(e[0]); ctl.cell_tap(e[1], e[2])
	ctl.deselect()
	ctl.start_round()
	_fill(16)
	await _wait(1.0)
	var foe = ctl.st.sides[1]
	foe.towerHp = foe.towerMaxHp * float(GD.CFG.gateAt) - 1
	while ctl.st.phase == "combat": await get_tree().process_frame
	if "--clip" in a:
		scr.set_process(false)
		for f in 84:
			scr._process(1.0 / 24.0); scr.view.auto_draw = false; scr.view.draw(1.0 / 24.0)
			await _shot("clip_%04d" % f)
		get_tree().quit(); return
	for i in 7:
		await _wait(0.5)
		await _shot("1_out_%d" % i)
	await _wait(1.0)
	await _shot("2_build")
	scr.hud.hide_banner()
	ctl.start_round()
	ctl.st.lord.pos = 56.0
	_fill(36)
	ctl.sel_unit = ctl.st.lord.id; ctl.changed.emit()
	for i in 4:
		await _wait(1.0)
		if i == 0: scr.view.camera.look_at_lane(); scr.hud.hide_banner()
		await _shot("3_fight_%d" % i)
	scr.view.camera.zoom = 0.45; scr.view.camera.centre_on(Vector3(L.wx(ctl.st.lord.pos), 0, 0))
	await _wait(0.8)
	await _shot("4_near")
	if "--lose" in a: ctl.st.sides[0].towerHp = 0.0
	else: ctl.st.lord.hp = 0.0; ctl.st.lord.dead = true
	for i in 5:
		await _wait(0.6)
		await _shot("5_end_%d" % i)
	await _wait(2.5)
	await _shot("6_report")
	get_tree().quit()

func _fill(n: int) -> void:
	var defs := GD.BUILDINGS.filter(func(b): return b.get("unit") != null)
	var st: Dictionary = ctl.st
	for i in n:
		var b: Dictionary = defs[randi() % defs.size()]; var side := i % 2
		var spec: Dictionary = b.unit.duplicate(true); spec.hp = float(spec.hp) * 1.5
		Sim.makeUnit(st, side, spec, randf_range(34, 50) if side == 0 else randf_range(54, 72), null, b.faction, b.element, false, randf_range(-6, 6))

func _wait(s: float) -> void: await get_tree().create_timer(s).timeout

func _shot(name_: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(out.path_join(name_ + ".png"))
