# Checks the battle behind the main menu (ui/stage/menu_battle.gd): the splash loads it, it is fought at its own pace, another
# one follows it, it waits while Run history shows and goes when a run starts, and it makes no sound and touches no save, no
# setting and no run.
extends "res://godot/tests/test.gd"

const Ctl := preload("res://godot/battle_ui/battle_controller.gd")
const DIR := "user://menu_battle_test"

var main: Node

func _initialize() -> void:
	await process_frame      # nodes get ready once the tree runs
	super()

func frames(n: int) -> void:
	for i in n: await process_frame

func run() -> bool:
	var steam: Node = root.get_node("SteamService")
	steam.save_dir = DIR + "/save"; steam.local_dir = DIR + "/steam"
	var mine := JSON.stringify(Run.newRun(5))
	steam.save_file("run", mine)
	root.get_node("GameSettings").guide.done = true
	Ctl.load_prefs()
	Ctl.speed = 4            # what the player last picked in a battle
	load("res://godot/ui/stage/stage.gd").menu_battle = true
	main = load("res://godot/ui/main.tscn").instantiate()
	main.chronicle.path = DIR + "/chronicle.json"
	root.add_child(main)
	main.chronicle.clear_all()
	ok(main.screen_name == "muster", "the splash is first")
	ok(main.stage.title_loaded() < 1.0, "it doesn't hold the splash up")
	for i in 400:
		if main.stage.title_loaded() == 1.0: break
		await process_frame
	var m: Node = main.stage._menu
	ok(main.stage.title_loaded() == 1.0, "and is loaded behind it")
	var t0: float = m.ctl.st.time
	await frames(5)
	ok(m.ctl.st.time == t0, "it waits for the menu")
	main.instant = true
	main.screen._start()
	await frames(3)
	ok(main.screen_name == "title" and m.is_visible_in_tree() and main.stage.camera.current, "the menu shows it through the stage's own camera")
	# a second of it is a second, whatever speed the player's own battles run at
	m.set_process(false)
	for tries in 8:   # a round that ends early, with nobody left, says nothing about it: again in the next
		while m.ctl.st.phase != "combat" or m.ctl.st.t > 10.0: m._process(0.05)
		var r: int = m.ctl.st.round
		t0 = m.ctl.st.time
		for i in 40: m._process(0.05)
		if m.ctl.st.round == r and m.ctl.st.phase == "combat": break
	ok(absf(m.ctl.st.time - t0 - 2.0) < 0.11, "2 seconds took %.2f" % (m.ctl.st.time - t0))
	# to the end of three battles, and on into the next
	for n in 3:
		var st: Dictionary = m.ctl.st
		ok(st.sides[0].placed.size() > 1 and st.sides[1].placed.size() > 1, "both sides have a base")
		ok(st.twists.is_empty(), "no twist")
		while st.phase != "over":
			m.ctl.acc = Sim.C("dt"); m.ctl.advance(0.0)
			if int(st.time * 20) % 100 == 0: m._process(0.0)
		for i in 500:
			if not is_same(m.ctl.st, st): break
			m._process(0.02)
		ok(not is_same(m.ctl.st, st) and m.ctl.st.phase != "over", "another battle follows")
	m.set_process(true)
	main.show_screen("history", {}, true); await frames(2)
	ok(main.stage._menu == m and not m.is_inside_tree() and main.stage._we.is_inside_tree(), "it waits while Run history shows")
	main.show_screen("title", {}, true); await frames(2)
	ok(main.stage._menu == m and m.is_inside_tree() and not main.stage._we.is_inside_tree(), "and goes on after")
	ok(root.get_node("GameAudio")._last_at.keys().all(func(k): return str(k).begins_with("ui")), "not a sound from it: %s" % [root.get_node("GameAudio")._last_at.keys()])
	ok(steam.load_file("run") == mine, "the saved run is untouched")
	ok(main.run.is_empty() and main.chronicle.store.get("runs", []).is_empty(), "no run was started or noted")
	ok(Ctl.speed == 4, "the chosen speed stays")
	main.continue_run(); await frames(2)
	main.stage.hide_stage(); await frames(2)
	ok(main.stage._menu == null and not is_instance_valid(m), "it goes when the run takes over")
	main.queue_free(); await frames(2)
	return true
