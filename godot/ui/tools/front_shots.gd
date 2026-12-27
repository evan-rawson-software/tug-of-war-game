# Screenshots of the splash, the title menu and the run's top bar at one window size, for checking that they fit
# (not a test). Needs a display, like shots.gd:
#   xvfb-run -a -s "-screen 0 1280x720x24" godot --path . --rendering-driver opengl3 --windowed --resolution 1280x720 \
#     -s godot/ui/tools/front_shots.gd -- --instant --out /some/dir --size 1280x720 [--text 1.3] [--only title]
extends "res://godot/ui/tools/shot_tool.gd"

const Run := preload("res://godot/run/run.gd")

# a window that already fills the screen stays as it is
func resize(to: Vector2i) -> void:
	if DisplayServer.screen_get_size() == to: return
	DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED)
	super(to)

func take() -> void:
	least = 10; rest = 0.7
	var tag := opt("--size")
	if "--text" in args: tag += "_text%d" % roundi(float(opt("--text")) * 100)
	tail = "_" + tag
	await open("user://front_shots_" + tag)
	await wait(0.4)
	if want("splash"):
		main.show_screen("muster", {}, true)
		await wait(1.0)
		await shot("splash_logo")
		await wait(0.9)
		await shot("splash_loading")
	if want("title"):
		main.show_screen("title", {}, true); await settle()
		await shot("title")
	var r: Dictionary = Run.newRun(424242)
	for i in 4: Run.pick(r, "building", 0)
	root.get_node("SteamService").save_file("run", JSON.stringify(r))
	if want("title"):
		main.show_screen("title", {}, true); await settle()
		await shot("title_saved")
	if want("hud"):
		main.run = Run.newRun(424242)
		main.chronicle.start_run(main.run)
		for i in 4: Run.pick(main.run, "building", 0)
		main.go(); await settle()
		await shot("hud_start")
		for id in ["r_lattice", "r_humans", "r_lone", "r_skyhook"]: main.run.relics.append(id)
		main.go(); await settle()
		await shot("hud_relics")
		main.hud._row.get_child(0).grab_focus(); await wait(0.3)
		await shot("hud_relic_tip")
		main.run.crowns = 140.0
		main.run.shop = Run.makeShop(main.run)
		main.run.phase = "shop"
		main.go(); await settle()
		await shot("hud_shop")
