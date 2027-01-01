# The box that asks before something that can't be taken back (ask.gd; Evan, 2026-12-31: "I dont like having to double click on the main menu to replace
# a saved run, I dont like menu options changing. I think there should be a separate confirmation dialog"): the main menu's options keep their
# words and their places, with and without a saved run; the safe answer, Escape and B keep the run; by mouse, keyboard and controller, at two sizes.
extends "res://godot/tests/test.gd"

const DIR := "user://ask_test"
const OPTIONS := ["Continue run", "New run", "Online Co-op", "Run history", "Settings", "Quit"]

var main: Node
var gs: Node
var steam: Node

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

func mid(b: Control) -> Vector2: return b.get_global_rect().get_center()
func focus() -> Control: return root.gui_get_focus_owner()
func box() -> Control: return main.top_overlay()
func answer(name: String) -> Button: return box().find_child(name, true, false)
func words(n: Node) -> Array: return n.find_children("*", "Label", true, false).map(func(l): return l.text)
func button(text: String) -> Button:
	for b in main.screen.find_children("*", "Button", true, false): if b.text == text: return b
	return null

# the second press of a double one is dropped for a moment (ask.gd DOUBLE_MS)
func rest() -> void: await by_the_clock(0.3)

func title() -> void:
	main.show_screen("title", {}, true); await frames(4)

func options() -> Dictionary:
	var out := {}
	for b in main.screen.find_children("*", "Button", true, false): out[b.text] = Rect2(b.offset_left, b.offset_top, b.size.x, b.size.y)   # without the lift of the chosen one
	out["the menu"] = main.screen.find_children("*", "Button", true, false)[0].get_parent().get_global_rect()
	return out

func until(name: String) -> bool:
	for i in 300:
		if main.screen_name == name and not main.busy: return true
		await process_frame
	return false

func run() -> bool:
	steam = root.get_node("SteamService")
	steam.save_dir = DIR + "/save"; steam.local_dir = DIR + "/steam"
	steam.delete_file("run")
	gs = root.get_node("GameSettings")
	gs.guide.done = true
	main = load("res://godot/ui/main.tscn").instantiate()
	main.chronicle.path = DIR + "/chronicle.json"
	main.instant = true
	root.add_child(main)
	await frames(3)
	main.instant = false   # the box opens as it does for a player
	for size in [Vector2i(1920, 1080), Vector2i(1280, 800)]:
		for text in ["normal", "xlarge"]:
			root.size = size; gs.access.text = text; main.apply_theme(); await frames(3)
			await menu("%s %s" % [size, text])
	gs.access.text = "normal"; root.size = Vector2i(1920, 1080); main.apply_theme()
	await guided()
	await sale()
	await history()
	await pause()
	main.queue_free(); await frames(2)
	return true

func menu(at: String) -> void:
	gs.pad_mode = false; main.kbd_mode = false
	# nothing saved: every option is there, Continue grey, and New run asks nothing
	steam.delete_file("run")
	await title()
	var empty := options()
	ok(empty.keys() == OPTIONS + ["the menu"], "%s: the options are %s" % [at, empty.keys()])
	ok(button("Continue run").disabled, at + ": nothing to continue")
	await pad(JOY_BUTTON_DPAD_DOWN)
	ok(focus() == button("New run"), "%s: a controller starts on New run (%s)" % [at, focus()])
	await pad(JOY_BUTTON_DPAD_UP)
	ok(focus() != button("Continue run"), at + ": and never stands on a grey option")
	gs.pad_mode = false
	await title()
	await click(mid(button("New run")))
	ok(box() == null and await until("commander"), at + ": New run asks nothing with no run to lose")
	for endless in [false, true]:
		var saved := Run.newRun(77, 0, "magra", endless)
		saved.battles.won = 4
		steam.save_file("run", JSON.stringify(saved))
		var was: String = steam.load_file("run")
		gs.pad_mode = false; main.kbd_mode = false
		await title()
		ok(options() == empty, "%s: a saved run moves or renames no option: %s, %s" % [at, options(), empty])
		ok(not button("Continue run").disabled, at + ": it can be continued")
		# the mouse: one click opens the box, the button stays as it was, a double click doesn't answer, and neither does one beside the box
		var nb := button("New run")
		await click(mid(nb))
		ok(box() != null and main.screen_name == "title" and nb.text == "New run", at + ": one click asks")
		ok(("Endless run: floor" in words(box())[1]) if endless else words(box())[1] == "This will delete your saved run: 3 of 3 lives, 4 wins.", "%s: what is lost: %s" % [at, words(box())])
		var frame: Control = box().find_children("*", "PanelContainer", true, false)[0]
		ok(Rect2(Vector2.ZERO, root.get_visible_rect().size).encloses(frame.get_global_rect()), "%s: the box is on the screen: %s" % [at, frame.get_global_rect()])
		ok(answer("No").get_global_rect().end.x <= answer("Yes").get_global_rect().position.x, at + ": its answers are apart")
		await click(mid(answer("Yes")))
		ok(box() != null, at + ": a double click answers nothing")
		await rest()
		await click(Vector2(8, 8))
		ok(box() != null and main.screen_name == "title", at + ": nor does a click beside the box")
		await click(mid(answer("No")))
		ok(box() == null and main.screen_name == "title" and steam.load_file("run") == was and options() == empty, at + ": Cancel keeps the run")
		# the keyboard
		await key(KEY_DOWN)
		ok(focus() == button("Continue run"), "%s: the arrows start on Continue (%s)" % [at, focus()])
		await key(KEY_DOWN); await key(KEY_ENTER)
		ok(box() != null and focus() == answer("No"), "%s: Enter asks, with Cancel chosen (%s)" % [at, focus()])
		await key(KEY_ESCAPE)
		ok(box() == null and focus() == button("New run") and steam.load_file("run") == was, at + ": Escape keeps the run and goes back to the option")
		await key(KEY_ENTER); await rest(); await key(KEY_ENTER)
		ok(box() == null and main.screen_name == "title", at + ": so does Enter at once")
		# a controller
		main.kbd_mode = false
		await pad(JOY_BUTTON_DPAD_UP); await pad(JOY_BUTTON_DPAD_DOWN); await pad(JOY_BUTTON_A)
		ok(box() != null and focus() == answer("No"), "%s: A asks, with Cancel chosen (%s)" % [at, focus()])
		await pad(JOY_BUTTON_START)
		ok(box() != null and main.screen_name == "title" and main.run.is_empty(), at + ": Menu, the screen's shortcut, does nothing under the box")
		await pad(JOY_BUTTON_B)
		ok(box() == null and focus() == button("New run") and steam.load_file("run") == was, at + ": B keeps the run")
		await pad(JOY_BUTTON_A); await rest()
		await pad(JOY_BUTTON_DPAD_RIGHT); await pad(JOY_BUTTON_A)
		ok(box() == null and await until("commander"), at + ": yes goes on to the commanders")
		ok(steam.load_file("run") == was, at + ": where the run is still there, for who turns back")
		await pad(JOY_BUTTON_B)
		ok(await until("title") and not button("Continue run").disabled, at + ": and can be continued")
	main.start_new(true); await until("commander")
	main.begin("magra", 0); await until("start_shop")
	ok(int(main.load_saved().seed) != 77, at + ": a run that begins takes its place")
	main.to_title(); await until("title")

# the Guide, played again from Settings with a run saved, ends on a tap of New run: nothing of it lies over the box
func guided() -> void:
	gs.pad_mode = true
	steam.save_file("run", JSON.stringify(Run.newRun(78)))
	gs.guide = {"v": 1, "done": false, "seen": []}
	await title()
	for i in 100:
		if main.guide.active(): break
		await process_frame
	ok(main.guide.active(), "the Guide is on the main menu")
	for i in 2: main.guide._next.pressed.emit(); await frames(12)
	button("New run").pressed.emit(); await frames(12)
	ok(box() != null and not main.guide.active() and focus() == answer("No"), "its last step gives way to the box (%s)" % focus())
	main.overlays_close_all()
	gs.guide.done = true

# selling a building between battles
func sale() -> void:
	gs.pad_mode = false
	main.run = Run.newRun(5)
	for id in ["h_fire", "o_earth"]: Run.addToPool(main.run, id)
	Run.leave(main.run)
	main.go(); await until("map")
	main.show_pool(); await frames(3)
	var w: Control = main.deck_window()
	var had := int(main.run.crowns)
	var sell: Button = w.find_child("Sell", true, false)
	var said := sell.text
	sell.pressed.emit(); await frames(2)
	ok(box() != w and words(box()) == ["Sell %s?" % Run.defFor(main.run.pool[0]).name] and sell.text == said and answer("Yes").text == said, "Sell asks, with the price on the answer: %s" % [words(box())])
	box().close(); await frames(2)
	ok(box() == w and int(main.run.crowns) == had and main.run.pool.size() == 2, "B sells nothing")
	sell.pressed.emit(); await frames(2)
	w.refresh(); await frames(3)   # a teammate's step builds the window again
	ok(box() == w, "the box goes with the button that asked")
	w.find_child("Sell", true, false).pressed.emit(); await rest()
	answer("Yes").pressed.emit(); await frames(3)
	ok(int(main.run.crowns) > had and main.run.pool.size() == 1 and main.deck_window() != null, "yes sells it, and the deck stays open")
	main.overlays_close_all()

func history() -> void:
	main.show_screen("history", {}, true); await frames(3)
	var runs: int = main.chronicle.store.runs.size() + (1 if main.chronicle.store.active != null else 0)
	ok(runs > 0, "there is a history to clear")
	button("Clear history").pressed.emit(); await rest()
	ok(box() != null and button("Clear history") != null, "Clear history asks: %s" % [words(box())])
	box().close(); await frames(2)
	ok(main.chronicle.store.runs.size() + (1 if main.chronicle.store.active != null else 0) == runs, "B clears nothing")
	button("Clear history").pressed.emit(); await rest()
	answer("Yes").pressed.emit(); await frames(3)
	ok(main.chronicle.store.runs.is_empty() and main.screen_name == "history", "yes does")

# the pause menu's Quit battle: the box lies over it, and the safe answer leaves it as it was
func pause() -> void:
	main.run = Run.newRun(6)
	Run.addToPool(main.run, "h_fire"); Run.leave(main.run)
	main.go(); await until("map")
	main.force_standin = false
	Run.travel(main.run, Run.reachable(main.run)[0])
	main.go(); await frames(5)
	main.open_pause(); await frames(2)
	var p: Control = box()
	var q: Button = p.find_child("QuitBattle", true, false)
	q.pressed.emit(); await frames(2)
	ok(box() != p and q.is_visible_in_tree() and answer("No").text == "Keep fighting", "Quit battle asks over the menu: %s" % [words(box())])
	await rest(); answer("No").pressed.emit(); await frames(2)
	ok(box() == p and main.battle_node != null and main.battle_node.ctl.st.phase == "build", "Keep fighting goes back to it")
	main.overlays_close_all()
