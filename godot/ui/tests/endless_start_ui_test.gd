# An Endless run on the game's own screens, from the Commander screen to its end: chosen beside the tiers (mouse, keyboard and controller go the
# same way), played past the last boss onto the next map, saved and continued there, given up and lost; what the title, the end screen
# and Run history then say of it. Then in co-op, as the host and as a guest: picked in the room, seen by everyone, ended and played again. Battles are settled by the stand-in. Offers, markets and the map itself: endless_run_ui_test.gd.
#   godot --headless --path . -s godot/ui/tests/endless_start_ui_test.gd -- --instant
extends SceneTree

const Run := preload("res://godot/run/run.gd")
const Coop := preload("res://godot/run/coop.gd")
const Session := preload("res://godot/net/coop_session.gd")

var main: Node
var steam: Node
var fails := 0
var checks := 0
var catch := Catch.new()

class Catch extends Logger:
	var errors := []
	func _log_error(_function: String, file: String, line: int, code: String, rationale: String, _editor_notify: bool, error_type: int, _script_backtraces: Array) -> void:
		if error_type == ERROR_TYPE_SCRIPT: errors.append("%s:%d %s %s" % [file, line, code, rationale])

func _init() -> void:
	OS.add_logger(catch)
	_go.call_deferred()

func ok(cond: bool, what: String) -> void:
	checks += 1
	if not cond:
		fails += 1
		print("FAIL ", what)

func frames(n := 3) -> void:
	for i in n: await process_frame

func find(name: String) -> Control: return main.screen.find_child(name, true, false)
func texts(n: Node = null) -> String:
	if n == null: n = main.screen
	return " | ".join((n.find_children("*", "Label", true, false) + n.find_children("*", "Button", true, false)).filter(func(l): return l.is_visible_in_tree() and not l.is_queued_for_deletion()).map(func(l): return l.text))

func key(k: int) -> void:
	for down in [true, false]:
		var e := InputEventKey.new()
		e.keycode = k; e.physical_keycode = k; e.pressed = down
		Input.parse_input_event(e)
		await frames(2)

# one step of the run by its own actions, as the screens' buttons send them
func step(won: bool) -> void:
	var r: Dictionary = main.run
	match r.phase:
		"map": main.travel(Run.reachable(r)[0])
		"loadout": main.finish_standin(won)
		"reward":
			if r.offer.get("boons") != null: main.run_act("pick", ["boon", 0])
			elif r.offer.get("relics") != null and r.offer.relics.size(): main.run_act("pick", ["relic", 0])
			elif r.offer.get("prize") != null: main.run_act("pick", ["prize", 0] if r.pool.size() < Run.deckSize(r) else ["prize", 0, r.pool[-1].key])
			elif r.pool.size() < Run.deckSize(r): main.run_act("pick", ["building", 0])
			else: main.run_act("skip")
		"event":
			var was: String = str(r.event)
			main.run_act("eventChoose", [{"key": "no"}])
			if str(main.run.get("event")) == was: main.run_act("leave")
		_: main.run_act("leave")
	await frames(2)

func play(until: Callable, won := true) -> void:
	for i in 600:
		if until.call() or main.run.is_empty(): return
		var was := JSON.stringify(main.run).hash()
		await step(won)
		if not main.run.is_empty() and JSON.stringify(main.run).hash() == was:
			main.run.phase = "map"; main.run.event = null; main.run.offer = null; main.run.shop = null   # a stop this small player can't answer
			main.go()
			await frames(2)
	ok(false, "the run gets there")

func _go() -> void:
	steam = root.get_node("SteamService")
	steam.save_dir = "user://endless_run_ui/save"; steam.local_dir = "user://endless_run_ui/steam"
	steam.delete_file("run"); steam.delete_file("progress")
	root.get_node("GameSettings").guide.done = true
	main = load("res://godot/ui/main.tscn").instantiate()
	main.force_standin = true
	main.chronicle.path = "user://endless_run_ui/chronicle.json"
	root.add_child(main)
	main.instant = true
	main.chronicle.clear_all()
	main.progress.load_from(steam, main.chronicle.store)
	await _choose()
	await _whole()
	await _given_up()
	await _host()
	await _guest()
	ok(catch.errors.is_empty(), "script errors: %s" % [catch.errors.slice(0, 5)])
	print("endless run UI test: %d checks, %d failed" % [checks, fails])
	quit(1 if fails else 0)

func _choose() -> void:
	main.show_screen("title", {}, true)
	main.start_new(true); await frames()
	var e := find("Endless") as Button
	ok(e != null and find("Tier0") != null and main.screen.tier == 0, "it stands beside the tiers, and the normal game is chosen first")
	ok(not main.screen._marks[-1][3].visible and find("Tier1").tooltip_text == e.tooltip_text, "without a lock")
	e.pressed.emit(); await frames()
	ok("Endless" in texts(find("Tiers")) and Run.ENDLESS().text in texts(find("Tiers")) and not "Best" in texts(find("Tiers")), "what it is: " + texts(find("Tiers")))
	ok(main.screen._marks[-1][4].visible and main.screen._marks.filter(func(m): return m[4].visible).size() == 1, "one mark is ringed")
	main.screen.lead("odrane"); await frames()
	ok(main.screen.tier == 0, "another commander has a choice of their own")
	main.screen.lead("magra"); await frames()
	# the keyboard: down to the tiers, right along them to Endless, and on to New run
	main.kbd_mode = true; main.focus_default(); await frames()
	await key(KEY_DOWN)
	ok(root.gui_get_focus_owner() == main.screen._rows()[1][0] and main.screen.id == "magra", "down to the lower row, where she stays the chosen one")
	await key(KEY_DOWN)
	ok(root.gui_get_focus_owner() == find("Tier0"), "down to the tiers (%s)" % root.gui_get_focus_owner().name)
	for i in Run.TIERS().size() + 1: await key(KEY_RIGHT)
	ok(root.gui_get_focus_owner() == e and Run.ENDLESS().name in texts(find("Tiers")), "right to Endless (%s)" % root.gui_get_focus_owner().name)
	await key(KEY_UP)
	ok(root.gui_get_focus_owner().name == "Magra", "up to the commander")
	e.grab_focus(); await key(KEY_ENTER)
	ok(main.screen.tier == main.screen.ENDLESS(), "Enter chooses it")
	await key(KEY_DOWN)
	e.grab_focus(); await key(KEY_RIGHT)
	ok(root.gui_get_focus_owner() == find("Begin"), "right to New run (%s)" % root.gui_get_focus_owner().name)
	main.screen.on_main(); await frames()
	ok(Run.endless(main.run) and Run.tierOf(main.run) == 0 and main.run.commander == "magra" and main.screen_name == "start_shop", "New run starts it")
	main.kbd_mode = false

func _whole() -> void:
	var r := func() -> Dictionary: return main.run
	await play(func(): return Run.loopOf(main.run) == 2 and main.run.visited.size() == 3 and main.run.phase == "map")
	ok(Run.floorsReached(main.run) == 16 and main.progress.best_floor("magra") == 16, "past the last boss to floor 16, which is kept at once")
	ok(main.progress.open_for("magra") == 0, "and opens no tier")
	var slip: Control = load("res://godot/ui/core/commander_ui.gd").slip(Run.commander(main.run))   # the commander's slip, when the pointer leaves at once
	root.add_child(slip); slip.free(); await frames()   # (an error here fails the test)
	main.to_title(); await frames()
	ok("Endless run: floor 16, 3 of 3 lives" in texts(), "the title says where it is: " + texts())
	main.continue_run(); await frames()
	ok(Run.loopOf(main.run) == 2 and Run.floorsReached(main.run) == 16 and int(main.run.stats.bosses) == 1, "and goes on there")
	var before: int = main.run.battles.won
	await play(func(): return main.screen_name == "end", false)
	var floor_: int = Run.floorsReached(r.call())
	ok(main.run.result == "lost" and int(main.run.battles.won) == before and floor_ > 16, "until the last life")
	ok("Floor %d" % floor_ in texts() and "New best!" in texts() and "Bosses beaten" in texts() and not "Floors climbed" in texts() and not "Run lost" in texts(), "the end screen: " + texts())
	ok(find("Boons").get_child_count() >= 1 and "×" in texts(find("Boons")), "with the boons")
	ok(steam.load_file("run") == "", "the save is gone")
	main.progress.best.magra = {"floor": 40, "won": 20, "seed": 1}
	main.show_screen("end", {}, true); await frames()
	ok("Best: floor 40" in texts() and not "New best!" in texts(), "a shorter run says how far the best one got")
	await _all_relics()
	main.show_screen("history", {}, true); await frames()
	ok("Endless | Floor %d" % floor_ in texts() and not "Lost |" in texts(main.screen._body), "Run history lists it: " + texts(main.screen._body))
	main.screen.on_tab(1); await frames()
	ok("Best in Endless" in texts() and "Floor %d" % floor_ in texts(find("Endless")), "its best among the totals")
	ok(int(main.chronicle.store.totals.runs_lost) == 0 and int(main.chronicle.store.totals.bosses_beaten) == 1, "no run lost")
	main.start_new(true); await frames()
	ok(main.screen.id == "magra" and main.screen.tier == main.screen.ENDLESS() and "Best: floor 40" in texts(find("Tiers")), "the next one starts from the same choice, with the best: " + texts(find("Tiers")))

# the most a run can end with, in co-op with the largest text, stays on the screen
func _all_relics() -> void:
	var gs: Node = root.get_node("GameSettings")
	var own: Dictionary = main.run
	var was: Vector2i = root.size
	root.size = Vector2i(1600, 900)
	main.run = own.merged({"relics": Run.RELICS().map(func(x): return x.id), "boons": {"vigor": 2, "haste": 1}, "tower": {"hp": 400.0, "dmg": 20.0},
		"coop": {"n": 2, "me": 0, "names": ["Evan", "Sam"], "leaders": ["magra", "odrane"], "phase": "over"}}, true)
	main.beaten = "Beaten by Wisps"
	for text in ["large", "xlarge"]:
		gs.access.text = text; main.apply_theme()
		main.show_screen("end", {}, true); await frames(6)
		for p in main.screen.find_children("*", "PanelContainer", true, false):
			ok(p.get_global_rect().end.y <= root.get_visible_rect().size.y, "all the relics fit with %s text (%d of %d)" % [text, p.get_global_rect().end.y, root.get_visible_rect().size.y])
	gs.access.text = "normal"; main.apply_theme()
	main.run = own; main.beaten = ""; root.size = was

# a run given up for a new one keeps what it reached
func _given_up() -> void:
	main.begin("ilvane", 0, true); await frames()
	await play(func(): return main.run.visited.size() == 2 and main.run.phase == "map")
	main.to_title(); await frames()
	main.start_new(true); await frames()
	main.begin("ilvane", 0); await frames()
	ok(not Run.endless(main.run) and main.progress.best_floor("ilvane") == 2, "a run given up counts")
	await play(func(): return main.run.visited.size() == 3)
	ok(main.progress.best_floor("ilvane") == 2, "a normal run doesn't")
	await play(func(): return main.screen_name == "end", false)
	ok("Run lost" in texts() and "Floors climbed" in texts() and not "Best" in texts(), "and ends as ever")
	main.to_title(); await frames()

# ---------- co-op ----------
var port := 30000 + OS.get_process_id() % 900

func until(cond: Callable, sec := 10.0) -> bool:
	var end := Time.get_ticks_msec() + int(sec * 1000)
	while not cond.call():
		if Time.get_ticks_msec() > end: return false
		await process_frame
	return true

func friend(name: String) -> Session:
	var s := Session.new()
	s.identity = {"key": name, "steam": 0}
	root.add_child(s)
	return s

# the host's run stands on its second map, before a battle that is then lost with the last life
func last_battle(h: Session) -> void:
	var c: Dictionary = h.coop
	for r in c.runs: r.phase = "map"; r.shop = null; Run.addToPool(r, "h_fire"); Run.addBoon(r, "vigor")
	Coop.nextLoop(c)
	c.at = c.map.floors[0][0].id; c.visited = [c.at]
	c.lives = 1; c.battle = 9; c.phase = "battle"
	c.battles = {"won": 8, "lost": 2}
	for r in c.runs: r.battles = {"won": 8, "lost": 2}
	Coop.link(c)
	h.settle_battle(false)
	ok(await until(func(): return main.screen_name == "end" and not main.busy), "the end screen shows (on %s)" % main.screen_name)
	await frames()
	ok("Floor 14" in texts() and "New best!" in texts() and not "Run lost" in texts(), "with the team's floor: " + texts())
	ok(main.progress.best_floor(2) == 14 and main.progress.best_floor(3) == 0, "kept for a team of two")

func _host() -> void:
	main.coop_open().host_enet("Evan", port)
	main.show_screen("coop", {}, true)
	var h: Session = main.coop
	h.saves = load("res://godot/net/coop_saves.gd").new("user://endless_run_ui/coop")
	var sam := friend("Sam")
	sam.join_enet("Sam", "127.0.0.1:%d" % port)
	ok(await until(func(): return h.names.size() == 2), "a friend is in")
	sam.set_lobby_ready(true)
	ok(await until(h.can_start), "and ready")
	ok(find("ModeNormal").button_pressed and not find("ModeEndless").button_pressed, "a normal run first")
	main.kbd_mode = true
	find("ModeEndless").grab_focus()
	await key(KEY_ENTER)
	ok(h.room.endless and find("ModeEndless").button_pressed and not find("ModeNormal").button_pressed and find("ModeEndless").has_focus(), "the host picks Endless, and the keyboard stays there")
	main.kbd_mode = false
	ok(find("StartRun").disabled and await until(func(): return sam.room.endless and not sam.lobby_ready[1]), "the friend sees it, and gets ready for it")
	sam.set_lobby_ready(true)
	await until(h.can_start)
	main.screen._start()
	ok(await until(func(): return main.screen_name == "start_shop" and not sam.view.is_empty()) and Run.endless(main.run) and Run.endless(sam.view), "an Endless run starts for both")
	await last_battle(h)
	main.coop_again(); sam.play_again()
	ok(await until(func(): return main.screen_name == "coop" and h.names.size() == 2 and h.room.back.count(true) == 2) and find("ModeEndless").button_pressed and sam.room.endless, "Play again is for Endless")
	find("ModeNormal").pressed.emit()
	ok(await until(func(): return not sam.room.endless) and find("ModeNormal").button_pressed, "until the host picks otherwise")
	main.coop_leave(); sam.queue_free()
	await until(func(): return main.coop == null)

func _guest() -> void:
	main.progress.best.erase("2")
	var ann := friend("Ann")
	ann.saves = load("res://godot/net/coop_saves.gd").new("user://endless_run_ui/ann")
	ann.host_enet("Ann", port + 1)
	main.coop_open().join_enet("Evan", "127.0.0.1:%d" % (port + 1))
	main.show_screen("coop", {}, true)
	ok(await until(func(): return find("Mode") != null and "Normal" in texts(find("Mode"))), "a guest sees that it is a normal run")
	ann.set_endless(true)
	ok(await until(func(): return "Endless" in texts(find("Mode"))) and find("ModeEndless") == null, "and that it is an Endless one, with nothing to press")
	main.coop.set_lobby_ready(true)
	await until(ann.can_start)
	ann.start_run()
	ok(await until(func(): return main.screen_name == "start_shop") and Run.endless(main.run), "it starts")
	await last_battle(ann)
	main.coop_leave(); ann.leave()
	await until(func(): return main.coop == null)
	ok(steam.load_file("run") == "", "your own save is not touched")
