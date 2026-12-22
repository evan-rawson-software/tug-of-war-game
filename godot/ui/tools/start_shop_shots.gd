# Screenshots of the starting shop only, for looking it over (not a test): opened, two bought, "Lose N crowns?", rerolled
# with a controller, and a three-player co-op run's shop with the team strip. Needs a display:
#   xvfb-run -a -s "-screen 0 1920x1080x24" godot --path . --rendering-driver opengl3 --windowed --resolution 1920x1080 \
#     -s godot/ui/tools/start_shop_shots.gd -- --instant --out /some/dir [--deck] [--guide] [--text large|xlarge]
# Saves go to user://start_shop_shots/ so the player's own saves are untouched.
extends SceneTree

const Run := preload("res://godot/run/run.gd")
const Coop := preload("res://godot/run/coop.gd")

var main: Node
var out := "user://start_shop_shots"
var tail := ""

func _init() -> void:
	_go.call_deferred()

func settle(sec := 0.6) -> void:
	for i in 400:
		await process_frame
		if main.pictures.pending() == 0 and i > 6: break
	await create_timer(sec).timeout

func shot(name: String) -> void:
	await RenderingServer.frame_post_draw
	var img := root.get_texture().get_image()
	var path := out.path_join("godot-%s%s.png" % [name, tail])
	img.save_png(path)
	print("shot ", path, " ", img.get_size())

func _go() -> void:
	var args := OS.get_cmdline_user_args()
	if "--out" in args: out = args[args.find("--out") + 1]
	DirAccess.make_dir_recursive_absolute(out)
	if "--deck" in args:
		tail = "-deck"
		DisplayServer.window_set_size(Vector2i(1280, 800))
		await create_timer(0.5).timeout
	var steam: Node = root.get_node("SteamService")
	steam.save_dir = "user://start_shop_shots/save"
	steam.local_dir = "user://start_shop_shots/steam"
	steam.delete_file("run")
	var gs: Node = root.get_node("GameSettings")
	gs.guide.done = true
	if "--text" in args:
		gs.access.text = args[args.find("--text") + 1]
		tail += "-" + gs.access.text
	main = load("res://godot/ui/main.tscn").instantiate()
	main.chronicle.path = "user://start_shop_shots/chronicle.json"
	root.add_child(main)
	main.run = Run.newRun(424242)
	main.go()
	await settle(1.0)
	if "--guide" in args:
		gs.guide = {"v": 1, "done": false, "seen": ["welcome"]}
		main.instant = false
		main.guide.on_screen("startShop")
		for k in 3:
			await settle(0.5)
			await shot("start-shop-guide-%d" % (k + 1))
			main.guide._next.pressed.emit()
		quit(); return
	await shot("start-shop-open")
	for i in [0, 3]: main.screen._buy(i); await settle(0.4)
	await settle()
	await shot("start-shop-two-bought")
	var bg: Button = main.screen.find_child("BeginRun", true, false)
	bg.pressed.emit()
	await settle(0.2)
	await shot("start-shop-begin-confirm")
	gs.pad_mode = true
	gs.input_mode_changed.emit(true)
	main.screen.on_alt()
	await settle()
	await shot("start-shop-rerolled-pad")
	gs.pad_mode = false
	gs.input_mode_changed.emit(false)
	main.run = {}
	var team := Coop.newCoop(77, ["Evan", "Bryn", "Cato"])
	main.coop_open()
	main._coop_view(Coop.view(team, 0))
	Coop.act(team, 0, "shopBuy", [1])
	for i in 8: Run.shopBuy(team.runs[1], i)
	Coop.act(team, 1, "leave")
	main._coop_view(Coop.view(team, 0))
	await settle(1.0)
	await shot("start-shop-coop")
	quit()
