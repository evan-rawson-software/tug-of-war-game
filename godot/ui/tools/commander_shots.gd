# Screenshots of the commanders: choosing one, and where they show in a run (not a test). Needs a display:
#   xvfb-run -a -s "-screen 0 1920x1080x24" godot --path . --rendering-driver opengl3 --windowed --resolution 1920x1080 \
#     -s godot/ui/tools/commander_shots.gd -- --instant --out /some/dir [--only name] [--size 1280x800] [--text 1.3]
extends SceneTree

const Run := preload("res://godot/run/run.gd")

var main: Node
var out := "user://shots_out"
var only := ""

func _init() -> void:
	_go.call_deferred()

func settle() -> void:
	for i in 300:
		await process_frame
		if main.pictures.pending() == 0 and i > 15: break
	await create_timer(0.8).timeout

func shot(name: String) -> void:
	await settle()
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(out.path_join(name + ".png"))
	print("shot ", name)

func want(name: String) -> bool: return only == "" or name in only.split(",")

func _go() -> void:
	var a := OS.get_cmdline_user_args()
	if "--out" in a: out = a[a.find("--out") + 1]
	if "--only" in a: only = a[a.find("--only") + 1]
	DirAccess.make_dir_recursive_absolute(out)
	if "--size" in a:
		var wh := a[a.find("--size") + 1].split("x")
		DisplayServer.window_set_size(Vector2i(int(wh[0]), int(wh[1])))
		await create_timer(0.4).timeout
	var steam: Node = root.get_node("SteamService")
	steam.save_dir = "user://commander_shots/save"; steam.local_dir = "user://commander_shots/steam"
	steam.delete_file("run"); steam.delete_file("progress")
	var gs: Node = root.get_node("GameSettings")
	gs.guide.done = true
	if "--text" in a: gs.access.text = {1.15: "large", 1.3: "xlarge"}.get(float(a[a.find("--text") + 1]), "normal")
	main = load("res://godot/ui/main.tscn").instantiate()
	main.chronicle.path = "user://commander_shots/chronicle.json"
	root.add_child(main)
	main.chronicle.clear_all()
	await create_timer(0.4).timeout
	var P = main.progress
	if want("first"):
		main.start_new(); await shot("choice_first")
	for id in P.by: P.by[id] = {"open": {"magra": 3, "odrane": 1, "ilvane": 0, "hadrum": 5}[id], "last": {"magra": 2, "odrane": 1, "ilvane": 0, "hadrum": 4}[id]}
	for c in Run.COMMANDERS():
		if want("choice") or want(c.id):
			P.leader = c.id
			main.show_screen("commander", {}, true); await shot("choice_" + c.id)
	if want("sheet"):
		main.screen.find_child("Brings", true, false).pressed.emit(); await shot("choice_sheet")
		main.overlays_close_all()
	if want("locked"):
		P.leader = "ilvane"
		main.show_screen("commander", {}, true); main.screen.choose(4); await shot("choice_locked")
	quit()
