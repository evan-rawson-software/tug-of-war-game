# Checks that the splash opens the main menu by itself (muster.gd): not before MIN_S, with its music on, and that a press made
# to hurry it along never reaches the menu, which then answers the keyboard, the mouse and a controller.
extends "res://godot/tests/test.gd"

const DIR := "user://splash_test"

var main: Node
var gs: Node

func _initialize() -> void:
	await process_frame      # nodes get ready once the tree runs
	super()

func frames(n: int) -> void:
	for i in n: await process_frame

func send(e: InputEvent) -> void:
	Input.parse_input_event(e)
	Input.flush_buffered_events()

func key(k: Key) -> void:
	for down in [true, false]:
		var e := InputEventKey.new(); e.keycode = k; e.physical_keycode = k; e.pressed = down
		send(e); await frames(2)

func pad(b: JoyButton) -> void:
	for down in [true, false]:
		var e := InputEventJoypadButton.new(); e.button_index = b; e.pressed = down
		send(e); await frames(2)

func click(at: Vector2) -> void:
	for down in [true, false]:
		var e := InputEventMouseButton.new(); e.button_index = MOUSE_BUTTON_LEFT; e.position = at; e.global_position = at; e.pressed = down
		root.push_input(e, true); await frames(2)

func focus() -> Control:
	return main.get_viewport().gui_get_focus_owner()

# starts the game, presses `hurry` over and over from the first frame until the menu has been up for a moment
func boot(hurry := Callable()) -> void:
	if main: main.queue_free(); await frames(2)
	gs.pad_mode = false
	load("res://godot/ui/stage/stage.gd").menu_battle = true
	main = load("res://godot/ui/main.tscn").instantiate()
	main.chronicle.path = DIR + "/chronicle.json"
	root.add_child(main)
	ok(main.screen_name == "muster", "the splash is first")
	var least: float = main.screen.MIN_S
	var t0 := Time.get_ticks_msec()
	var took := 0.0   # in the game's own time: all.gd runs its frames as fast as they come
	while main.screen_name == "muster" and Time.get_ticks_msec() - t0 < 20000:
		took = main.screen._t
		if hurry.is_valid(): await hurry.call()
		else: await process_frame
	ok(main.screen_name == "title", "the main menu opens by itself")
	ok(took >= least - 0.1, "the splash stays long enough to read: %.2f s" % took)
	ok(main.stage.visible and main.stage.title_loaded() == 1.0, "with its battle behind it")
	ok(root.get_node("GameAudio").scene() == "title", "and its music on")
	if hurry.is_valid():
		while main.screen._late > 0.1: await hurry.call()
	while main.busy or main.screen._late > 0.0: await process_frame
	await frames(3)
	ok(main.screen_name == "title" and main.run.is_empty() and main.overlays.get_child_count() == 0, "no late press got through: %s" % main.screen_name)

func run() -> bool:
	var steam: Node = root.get_node("SteamService")
	steam.save_dir = DIR + "/save"; steam.local_dir = DIR + "/steam"
	steam.save_file("run", JSON.stringify(Run.newRun(5)))   # Continue run is the button a late press would hit
	gs = root.get_node("GameSettings")
	gs.guide.done = true
	# nobody touches anything; then a controller: its first press shows where it is, the next ones work
	await boot()
	ok(focus() == null, "nothing is chosen for the mouse")
	var at: Vector2 = main.screen._first.get_global_rect().get_center()
	await pad(JOY_BUTTON_A)
	ok(main.screen_name == "title" and focus() == main.screen._first, "a controller's first press shows the chosen button")
	await pad(JOY_BUTTON_DPAD_DOWN)
	ok(focus() != null and focus() != main.screen._first, "the D-pad moves on from it")
	await pad(JOY_BUTTON_DPAD_UP)
	await pad(JOY_BUTTON_A)
	await until_left()
	ok(not main.run.is_empty(), "A continues the run")
	# Enter all the way through, then the keyboard
	await boot(key.bind(KEY_ENTER))
	await key(KEY_DOWN)
	ok(focus() == main.screen._first, "an arrow key shows the chosen button")
	await key(KEY_ENTER)
	await until_left()
	ok(not main.run.is_empty(), "Enter continues the run")
	# clicking where Continue run will be, then a click there that counts
	await boot(func(): await click(at))
	ok(main.screen._first.get_global_rect().has_point(at), "those clicks were on the button")
	await click(at)
	await until_left()
	ok(not main.run.is_empty(), "a click continues the run")
	# A, and Start, which the menu takes as a shortcut
	for b in [JOY_BUTTON_A, JOY_BUTTON_START]:
		await boot(pad.bind(b))
		ok(focus() == main.screen._first, "a controller that was used on the splash has its button chosen")
		await pad(b)
		await until_left()
		ok(not main.run.is_empty(), "and a press now continues the run")
	main.queue_free(); await frames(2)
	return true

func until_left() -> void:
	for i in 200:
		if main.screen_name != "title": return
		await process_frame
