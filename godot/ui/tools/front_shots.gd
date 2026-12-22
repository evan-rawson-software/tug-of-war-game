# Screenshots of the splash, the title menu and the run's top bar at one window size, for checking that they fit
# (not a test). Needs a display, like shots.gd:
#   xvfb-run -a -s "-screen 0 1280x720x24" godot --path . --rendering-driver opengl3 --windowed --resolution 1280x720 \
#     -s godot/ui/tools/front_shots.gd -- --instant --out /some/dir --size 1280x720 [--text 1.3] [--only title]
extends SceneTree

const Run := preload("res://godot/run/run.gd")

var main: Node
var out := "user://shots_out"
var only := ""
var tag := ""

func _init() -> void:
	_go.call_deferred()

func wait(sec: float) -> void:
	await create_timer(sec).timeout

func settle() -> void:
	for i in 300:
		await process_frame
		if main.pictures.pending() == 0 and i > 10: break
	await wait(0.7)

func shot(name: String) -> void:
	await RenderingServer.frame_post_draw
	var img := root.get_texture().get_image()
	img.save_png(out.path_join("%s_%s.png" % [name, tag]))
	print("shot ", name, " ", tag, " ", img.get_size())

func want(name: String) -> bool:
	return only == "" or only == name

func _go() -> void:
	var args := OS.get_cmdline_user_args()
	if "--out" in args: out = args[args.find("--out") + 1]
	if "--only" in args: only = args[args.find("--only") + 1]
	DirAccess.make_dir_recursive_absolute(out)
	var text := 1.0
	if "--size" in args:
		tag = args[args.find("--size") + 1]
		var wh := tag.split("x")
		if DisplayServer.screen_get_size() != Vector2i(int(wh[0]), int(wh[1])):
			DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED)
			DisplayServer.window_set_size(Vector2i(int(wh[0]), int(wh[1])))
			await wait(0.4)
	if "--text" in args:
		text = float(args[args.find("--text") + 1])
		tag += "_text%d" % roundi(text * 100)
	var steam: Node = root.get_node("SteamService")
	var dir := "user://front_shots_" + tag
	steam.save_dir = dir + "/save"
	steam.local_dir = dir + "/steam"
	steam.delete_file("run")
	var gs: Node = root.get_node("GameSettings")
	gs.guide.done = true
	if text != 1.0: gs.access.text = {1.15: "large", 1.3: "xlarge"}.get(text, "normal")
	main = load("res://godot/ui/main.tscn").instantiate()
	main.chronicle.path = dir + "/chronicle.json"
	root.add_child(main)
	main.echo_store.own_dir = dir + "/echoes"
	await wait(0.4)
	if want("splash"):
		main.show_screen("muster", {}, true)
		await wait(1.0)
		await shot("splash_logo")
		await wait(0.9)
		await shot("splash_loading")
		for i in 200:
			if main.screen.phase == "ready": break
			await wait(0.1)
		await wait(0.6)
		await shot("splash_ready")
	if want("title"):
		main.show_screen("title", {}, true); await settle()
		await shot("title")
	var r: Dictionary = Run.newRun(424242)
	for i in 4: Run.pick(r, "building", 0)
	steam.save_file("run", JSON.stringify(r))
	if want("title"):
		main.show_screen("title", {}, true); await settle()
		await shot("title_saved")
	if want("hud"):
		main.run = Run.newRun(424242)
		main.chronicle.start_run(main.run)
		for i in 4: Run.pick(main.run, "building", 0)
		main.go(); await settle()
		await shot("hud_start")
		for id in ["r_lattice", "r_kinship", "r_humans", "r_lone", "r_skyhook"]: main.run.relics.append(id)
		main.go(); await settle()
		await shot("hud_relics")
		main.hud._row.get_child(0).grab_focus(); await wait(0.3)
		await shot("hud_relic_tip")
		main.run.crowns = 140.0
		main.run.shop = Run.makeShop(main.run)
		main.run.phase = "shop"
		main.go(); await settle()
		await shot("hud_shop")
	quit()
