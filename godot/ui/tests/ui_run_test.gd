# Drives whole runs through the run screens' own buttons and logic, with the battle stand-in, headless:
#   godot --headless --path . -s godot/ui/tests/ui_run_test.gd -- --instant [--runs 3]
# Checks: every screen opens, every step the screen offers goes through Run's rules, the run saves after each step,
# Continue brings back the same run, a battle left half way counts as a loss on Continue, Run history adds up.
# Saves go to user://ui_test/ so the player's own saves are untouched.
extends SceneTree

const Run := preload("res://godot/run/run.gd")

var main: Node
var fails := 0
var steps := 0
var rng := RandomNumberGenerator.new()

func ok(cond: bool, what: String) -> void:
	if not cond:
		fails += 1
		printerr("FAIL: ", what)

func frames(n := 2) -> void:
	for i in n:
		await process_frame

func _init() -> void:
	_go.call_deferred()

func _go() -> void:
	var steam: Node = root.get_node("SteamService")
	steam.save_dir = "user://ui_test/save"
	steam.local_dir = "user://ui_test/steam"
	steam.delete_file("run")
	var gs: Node = root.get_node("GameSettings")
	gs.guide.done = true
	main = load("res://godot/ui/main.tscn").instantiate()
	main.chronicle.path = "user://ui_test/chronicle.json"
	root.add_child(main)
	main.chronicle.clear_all()
	main.echo_store.own_dir = "user://ui_test/echoes"
	await frames(4)
	ok(main.screen_name == "title", "starts on the title screen (got %s)" % main.screen_name)
	var runs := 3
	var args := OS.get_cmdline_user_args()
	if "--runs" in args: runs = int(args[args.find("--runs") + 1])
	for r in runs:
		rng.seed = 1000 + r
		await play_run(r)
	await pad_smoke()
	# the screens that only open from menus
	main.show_screen("history"); await frames(3)
	ok(main.screen_name == "history", "Run history opens")
	main.screen.on_tab(1); await frames(2)
	main.open_settings(); await frames(2)
	var st = main.overlays.get_child(main.overlays.get_child_count() - 1)
	for t in ["sound", "access", "controls", "display", "credits"]:
		st._switch(t); await frames(1)
	st.close(); await frames(2)
	var store: Dictionary = main.chronicle.store
	ok(int(store.totals.runs_started) >= runs, "Run history counted the runs (%d)" % int(store.totals.runs_started))
	ok(store.runs.size() >= runs, "Run history kept the finished runs (%d)" % store.runs.size())
	print("UI RUN TEST: %d runs, %d steps, %d failures" % [runs, steps, fails])
	quit(1 if fails else 0)

func play_run(r: int) -> void:
	main.show_screen("title"); await frames(2)
	var nb := find_button(main.screen, "New run")
	ok(nb != null, "title has New run")
	if main.saved_summary().is_empty():
		nb.pressed.emit()
	else:
		nb.pressed.emit(); nb.pressed.emit()
	await frames(3)
	var guard := 0
	var did_continue := false
	var did_reload := false
	while guard < 400:
		guard += 1
		steps += 1
		await frames(2)
		var s: Control = main.screen
		var name: String = main.screen_name
		var run: Dictionary = main.run
		if name == "end":
			ok(run.phase == "over", "end screen only when the run is over")
			ok(main.saved_summary().is_empty(), "a finished run leaves no save")
			var echoes := 0
			for row in run.map.floors:
				for nd in row:
					if nd.get("echo") != null: echoes += 1
			print("run %d: %s after %d steps, %d won / %d lost, %d Echo battles on the map, %d met" % [r, run.result, guard, int(run.battles.won), int(run.battles.lost), echoes, run.get("echoesMet", []).size() if run.get("echoesMet") != null else 0])
			return
		# a saved copy always matches the run on screen
		var saved: Dictionary = main.load_saved()
		ok(not saved.is_empty() and saved.phase == run.phase and int(saved.seed) == int(run.seed), "the run is saved at %s" % name)
		# once per run: leave to the title and Continue
		if not did_continue and name == "map" and run.visited.size() >= 2:
			did_continue = true
			var before := JSON.stringify(run)
			main.to_title(); await frames(3)
			var cb := find_button(main.screen, "Continue run")
			ok(cb != null, "title offers Continue run")
			cb.pressed.emit(); await frames(3)
			ok(main.screen_name == "map", "Continue goes back to the map")
			var b: Dictionary = JSON.parse_string(before)
			ok(int(main.run.seed) == int(b.seed) and main.run.visited.size() == b.visited.size() and int(main.run.crowns) == int(b.crowns) and main.run.pool.size() == b.pool.size(), "Continue brings back the same run")
			ok(JSON.stringify(main.run.map) == JSON.stringify(main._numbers(b).map), "Continue brings back the same map")
			continue
		match name:
			"offer":
				var o = run.offer
				if o.get("relics") != null and o.relics.size():
					s._take_index(0)
				elif o.kind == "start" and o.get("rerollCost", {}).get("buildings") == 0.0 and o.get("rerolls", {}).get("buildings", 0) == 0 and r == 1:
					var rb := find_button(s, "Free reroll (once)")
					ok(rb != null, "the draft offers its free reroll")
					rb.pressed.emit()
				elif o.get("canSkip", false) and rng.randf() < 0.15:
					find_button(s, "Skip:").pressed.emit()
				else:
					var n: int = s.shelf.items.size()
					var i := rng.randi_range(0, n - 1)
					s.shelf.select(i, true)
					await frames(1)
					s._take_index(i)
			"map":
				var reach: Array = Run.reachable(run)
				ok(not reach.is_empty(), "the map has somewhere to go")
				var id = reach[rng.randi_range(0, reach.size() - 1)]
				s._scout(id); await frames(1)
				var tb := find_button(s, "Travel here")
				ok(tb != null, "a reachable stop offers Travel here")
				tb.pressed.emit()
				await frames(3)
			"loadout":
				var sb := find_button(s, "Start battle")
				ok(sb != null and not sb.disabled, "the loadout can start the battle")
				sb.pressed.emit()
			"standin":
				# once per run: a battle left half way counts as a loss on Continue
				if not did_reload and r == 0:
					did_reload = true
					var lives := int(run.lives)
					var lost := int(run.battles.lost)
					ok(main.load_saved().get("inBattle") != null, "the save marks the battle as started")
					main.to_title(); await frames(3)
					find_button(main.screen, "Continue run").pressed.emit(); await frames(4)
					ok(int(main.run.battles.lost) == lost + 1, "a battle left half way counts as a loss")
					ok(int(main.run.lives) == maxi(0, lives - 1), "and costs a life")
					continue
				var win := rng.randf() < 0.75
				find_button(s, "Victory" if win else "Defeat").pressed.emit()
			"shop":
				var items: Array = run.shop.items
				var bought := false
				for i in items.size():
					if not items[i].sold and float(run.crowns) >= float(items[i].price) and rng.randf() < 0.6:
						var c0 := float(run.crowns)
						s._buy(i); await frames(2)
						ok(float(main.run.crowns) == c0 - float(items[i].price), "buying takes the price")
						bought = true
						break
				if not bought and main.run.pool.size() > 3 and rng.randf() < 0.3:
					var sl := find_button(main.screen, "Sell +")
					if sl:
						var n0: int = main.run.pool.size()
						sl.pressed.emit(); sl.pressed.emit(); await frames(2)
						ok(main.run.pool.size() == n0 - 1, "selling needs two presses and removes the building")
						continue
				if main.screen_name == "shop":
					find_button(main.screen, "Leave market").pressed.emit()
			"event":
				var ev: Dictionary = run.event
				if ev.kind == "upgrade":
					if s._shelf: s._shelf.activated.emit(0)
					else: find_button(s, "Leave").pressed.emit()
				else:
					var p = run.pool[0]
					s._set_pick({"key": p.key, "axis": "element", "tag": null}); await frames(2)
					var tag := "Fire" if p.element != "Fire" else "Frost"
					main.screen._set_pick({"key": p.key, "axis": "element", "tag": tag}); await frames(2)
					var b := find_button(main.screen, "Change tag")
					ok(b != null and not b.disabled, "the tag change can be confirmed")
					b.pressed.emit()
					await frames(2)
					ok(Run.entry(main.run, p.key).element == tag, "the tag changed")
			"anvil":
				if s._shelf: s._shelf.activated.emit(0)
				else: find_button(s, "Leave without").pressed.emit()
			"title":
				ok(false, "fell back to the title mid-run")
				return
			_:
				ok(false, "unknown screen " + name)
				return
	ok(false, "run %d did not end" % r)

# a controller drives the first steps of a run: A on the focused card takes it, A on a camp scouts it, Menu travels
func press(action: String) -> void:
	var e := InputEventAction.new()
	e.action = action
	e.pressed = true
	Input.parse_input_event(e)
	await frames(1)
	var u := InputEventAction.new()
	u.action = action
	u.pressed = false
	Input.parse_input_event(u)
	await frames(3)

func pad_smoke() -> void:
	var gs: Node = root.get_node("GameSettings")
	gs.pad_mode = true
	main.show_screen("title"); await frames(3)
	var nb := find_button(main.screen, "New run")
	if main.saved_summary().is_empty(): nb.pressed.emit()
	else: nb.pressed.emit(); nb.pressed.emit()
	await frames(4)
	for i in 4:
		ok(main.screen_name == "offer", "pad: the draft shows (%s)" % main.screen_name)
		var n0: int = main.run.pool.size()
		main.focus_default(); await frames(1)
		await press("ui_accept")
		ok(main.run.pool.size() == n0 + 1, "pad: A on the focused card takes it")
	ok(main.screen_name == "map", "pad: the map follows the draft")
	main.focus_default(); await frames(1)
	await press("ui_accept")
	ok(main.screen._sheet != null, "pad: A on a camp scouts it")
	await press("ui_cancel")
	ok(main.screen._sheet == null, "pad: B closes the scouting sheet")
	main.focus_default(); await frames(1)
	await press("ui_accept")
	await press("tow_main")
	await frames(6)
	ok(main.screen_name != "map", "pad: Menu travels (%s)" % main.screen_name)
	await press("tow_settings")
	ok(main.overlays.get_child_count() == 1, "pad: View opens Settings")
	await press("tow_tab_next")
	await press("ui_cancel")
	await frames(2)
	ok(main.overlays.get_child_count() == 0, "pad: B closes Settings")
	await press("ui_cancel")
	ok(main.overlays.get_child_count() == 1 or main.screen_name == "standin", "pad: B on a run screen opens the pause menu")
	if main.overlays.get_child_count():
		await press("ui_cancel")
	gs.pad_mode = false
	main.to_title(); await frames(3)

func find_button(n: Node, prefix: String) -> Button:
	for c in n.get_children():
		if c is Button and c.text.begins_with(prefix) and c.is_visible_in_tree():
			return c
		var f := find_button(c, prefix)
		if f: return f
	return null
