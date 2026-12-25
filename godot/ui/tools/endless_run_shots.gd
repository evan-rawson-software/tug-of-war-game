# Screenshots of where an Endless run starts, ends and is kept (not a test). Needs a display:
#   xvfb-run -a -s "-screen 0 1920x1080x24" godot --path . --rendering-driver opengl3 --windowed --resolution 1920x1080 \   (both 1280x800 for the Steam Deck)
#     -s godot/ui/tools/endless_run_shots.gd -- --instant --out /some/dir [--only name] [--text 1.3]
extends SceneTree

const Run := preload("res://godot/run/run.gd")

var main: Node
var out := "user://shots_out"
var only := ""

func _init() -> void:
	_go.call_deferred()

# the 3D scene behind is drawn small and only for the pictures: without a graphics card each frame of it takes seconds
func shot(name: String) -> void:
	for i in 12: await process_frame
	await create_timer(0.8).timeout
	RenderingServer.render_loop_enabled = true
	for i in 200:
		await process_frame
		if main.pictures.pending() == 0 and i > 3: break
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(out.path_join(name + ".png"))
	RenderingServer.render_loop_enabled = false
	print("shot ", name)

func want(name: String) -> bool: return only == "" or name in only.split(",")

func _go() -> void:
	var a := OS.get_cmdline_user_args()
	if "--out" in a: out = a[a.find("--out") + 1]
	if "--only" in a: only = a[a.find("--only") + 1]
	DirAccess.make_dir_recursive_absolute(out)
	root.scaling_3d_scale = 0.3
	RenderingServer.render_loop_enabled = false
	var steam: Node = root.get_node("SteamService")
	steam.save_dir = "user://endless_run_shots/save"; steam.local_dir = "user://endless_run_shots/steam"
	steam.delete_file("run"); steam.delete_file("progress")
	var gs: Node = root.get_node("GameSettings")
	gs.guide.done = true
	if "--text" in a: gs.access.text = {1.15: "large", 1.3: "xlarge"}.get(float(a[a.find("--text") + 1]), "normal")
	main = load("res://godot/ui/main.tscn").instantiate()
	main.chronicle.path = "user://endless_run_shots/chronicle.json"
	root.add_child(main)
	main.chronicle.clear_all()
	main.progress.load_from(steam, main.chronicle.store)
	await create_timer(0.4).timeout
	var P = main.progress
	P.by.magra.open = 3; P.by.magra.last = 2
	if want("choose"):
		main.start_new(); await shot("choose_tier")
		main.screen._say(4); await shot("choose_locked")
		main.screen.choose(main.screen.ENDLESS()); await shot("choose_endless_first")
		P.best.magra = {"floor": 31, "won": 17, "seed": 1}
		main.screen.choose(main.screen.ENDLESS()); await shot("choose_endless")
	quit()
