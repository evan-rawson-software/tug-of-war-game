# Screenshots of the difficulty tiers: the choice, the unlock, and each rule where it shows (not a test). Needs a display:
#   xvfb-run -a -s "-screen 0 1920x1080x24" godot --path . --rendering-driver opengl3 --windowed --resolution 1920x1080 \
#     -s godot/ui/tools/tier_shots.gd -- --instant --out /some/dir [--only name] [--size 1280x800] [--text 1.3]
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
	steam.save_dir = "user://tier_shots/save"; steam.local_dir = "user://tier_shots/steam"
	steam.delete_file("run"); steam.delete_file("progress")
	var gs: Node = root.get_node("GameSettings")
	gs.guide.done = true
	if "--text" in a: gs.access.text = {1.15: "large", 1.3: "xlarge"}.get(float(a[a.find("--text") + 1]), "normal")
	main = load("res://godot/ui/main.tscn").instantiate()
	main.chronicle.path = "user://tier_shots/chronicle.json"
	root.add_child(main)
	main.chronicle.clear_all()
	await create_timer(0.4).timeout
	main.progress.open = 3; main.progress.last = 2
	if want("choice"):
		main.show_screen("difficulty", {}, true); await shot("tier_choice")
	if want("first"):
		main.progress.open = 1; main.progress.last = 1
		main.show_screen("difficulty", {}, true); await shot("tier_choice_first")
	main.progress.open = 5
	main.run = Run.newRun(424242, 5)
	main.chronicle.start_run(main.run)
	if want("start"):
		main.go(); await shot("tier_start_shop")
	for i in main.run.shop.items.size(): Run.shopBuy(main.run, i)
	Run.leave(main.run)
	for id in ["h_fire", "d_frost", "e_storm", "o_earth", "u_shadow"]: Run.addToPool(main.run, id)
	main.run.resting = main.run.pool[0].key
	if want("map"):
		main.go()
		for row in main.run.map.floors:
			for n in row:
				if n.type in ["elite", "midboss", "boss"] and not main.has_meta(n.type):
					main.set_meta(n.type, true)
					main.screen._scout(n.id); await shot("tier_map_" + n.type)
					main.screen._close_sheet()
	if want("bag"):
		main.go(); main.show_pool(); await shot("tier_inventory")
		main.overlays_close_all()
	if want("end"):
		main.progress.open = 0
		main.run.tier = 0
		main.run.battles = {"won": 10, "lost": 1}
		main.run.result = "won"; main.run.phase = "over"
		main.go(); await shot("tier_unlocked")
	if want("history"):
		main.show_screen("history", {}, true); await shot("tier_history")
	quit()
