# What the picture tools of this folder share: the options, a game of the tool's own to draw, and saving a picture. A tool
# extends this and writes take(): it changes the options below where it needs to, opens the game and takes its pictures.
# Every tool knows --out DIR, --only name,name, --deck or --size WxH (the window) and --text large, xlarge, 1.15 or 1.3.
extends SceneTree

var args := OS.get_cmdline_user_args()
var main: Node             # the game (main.tscn), once open() is done
var gs: Node               # GameSettings
var out := "user://shots_out"
var only: Array = []       # the words of --only
var by_part := false       # --only holds parts of the pictures' names, and shot() leaves the others out; otherwise the tool asks want() by whole names
var tail := ""             # written after each picture's name
var least := 6             # settle() waits this many frames or more,
var rest := 0.6            # then this many seconds

func _init() -> void:
	_start.call_deferred()

func _start() -> void:
	gs = root.get_node("GameSettings")
	await take()
	quit()

# the tool's own part
func take() -> void: pass

func opt(name: String, default := "") -> String:
	var i := args.find(name)
	return args[i + 1] if i >= 0 and i + 1 < args.size() else default

func want(name: String) -> bool:
	return only.is_empty() or only.any(func(w): return w in name if by_part else w == name)

func wait(sec: float) -> void:
	await create_timer(sec).timeout

# lets the cards' pictures be drawn and tweens finish
func settle(sec := rest) -> void:
	for i in 400:
		await process_frame
		if main.pictures.pending() == 0 and i > least: break
	await wait(sec)

func shot(name: String) -> void:
	if by_part and not want(name): return
	await RenderingServer.frame_post_draw
	save(name, root.get_texture().get_image())

func save(name: String, img: Image) -> void:
	var path := out.path_join(name + tail + ".png")
	img.save_png(path)
	print("shot ", path, " ", img.get_size())

func resize(to: Vector2i) -> void:
	DisplayServer.window_set_size(to)

# Starts the game with its saves in a folder of the tool's own, so the player's stay untouched.
# fresh: also without the runs and tiers that earlier pictures left there
func open(folder: String, fresh := false) -> void:
	out = opt("--out", out)
	only = Array(opt("--only").split(",", false))
	DirAccess.make_dir_recursive_absolute(out)
	var wh := opt("--size", "1280x800" if "--deck" in args else "").split("x", false)
	if wh.size() == 2:
		resize(Vector2i(int(wh[0]), int(wh[1])))
		await wait(0.5)
	var steam: Node = root.get_node("SteamService")
	steam.save_dir = folder + "/save"
	steam.local_dir = folder + "/steam"
	steam.delete_file("run")
	if fresh: steam.delete_file("progress")
	gs.guide.done = true
	var text := opt("--text")
	if text != "": gs.access.text = {1.15: "large", 1.3: "xlarge"}.get(float(text), "normal") if text.is_valid_float() else text
	main = load("res://godot/ui/main.tscn").instantiate()
	main.chronicle.path = folder + "/chronicle.json"
	root.add_child(main)
	main.echo_store.own_dir = folder + "/echoes"
	if fresh:
		main.chronicle.clear_all()
		main.progress.load_from(steam, main.chronicle.store)
