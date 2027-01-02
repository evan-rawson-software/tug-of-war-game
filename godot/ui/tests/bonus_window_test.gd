# The Bonuses window (bonus_window.gd; Evan, 2027-01-02: "There should be a way to see what all the faction bonuses are somewhere else"):
# the top bar's button stands on every screen of a run and in the same place, the window has every faction and element with the counts of your
# deck, shows each one's three steps as the rules have them when it is pointed at, reached by mouse, press and controller, fits every window
# and text size without a jump, closes with B, and in a battle opens from the menu with what stands in your base.
# Run: godot --headless --path . -s godot/ui/tests/bonus_window_test.gd -- --instant
extends SceneTree

const Run := preload("res://godot/run/run.gd")
const GD := preload("res://godot/sim/game_data.gd")

var main: Node
var gs: Node
var fails := 0
var checks := 0

func ok(cond: bool, what: String) -> void:
	checks += 1
	if cond: return
	fails += 1; print("FAIL ", what)

func frames(n := 3) -> void:
	for i in n: await process_frame

func up(screen: String) -> void:
	for i in 2000:
		await process_frame
		if not main.busy and main.screen_name == screen and main.screen != null and main.screen.is_node_ready(): break
	await frames(4)

func _init() -> void: _go.call_deferred()

func plain(n: Node) -> String: return n.get_parsed_text() if n is RichTextLabel else n.text
func window() -> Control:
	var top: Control = main.top_overlay()
	return top if top != null and top.has_method("show_tag") else null
func press(action: String) -> void:
	for down in [true, false]:
		var e := InputEventAction.new(); e.action = action; e.pressed = down
		Input.parse_input_event(e); await frames(2)

# the sheet says this tag's bonus, each step lit as far as the count goes
func says(w: Control, tag: String, n: int, at: String, info = null) -> void:
	var sheet: Control = w.find_child("BonusSheet", true, false)
	var all: Array = sheet.find_children("*", "", true, false).filter(func(c): return c is Label or c is RichTextLabel).map(plain)
	var i: Array = info if info != null else GD.BONUS_INFO[tag]
	ok(w.tag == tag and tag in all and i[0] in all and i[1] + "." in all and i[2] + "." in all and i[3] + "." in all, "%s: %s's sheet says %s" % [at, tag, all])
	for box in [sheet, w._entries[tag]]:
		for s in GD.steps(tag): ok(box.find_child("Step%d" % s, true, false).get_meta("on") == (n >= s), "%s: %s's %d is lit from %d on (%d)" % [at, tag, s, s, n])
	ok(w._entries[tag].find_child("Count", true, false).text == (str(n) if n > 0 else ""), "%s: %s's count is %d" % [at, tag, n])

func _go() -> void:
	var steam: Node = root.get_node("SteamService")
	steam.save_dir = "user://bonus_window/save"; steam.local_dir = "user://bonus_window/steam"
	steam.delete_file("run")
	gs = root.get_node("GameSettings")
	gs.guide.done = true
	main = load("res://godot/ui/main.tscn").instantiate()
	main.chronicle.path = "user://bonus_window/chronicle.json"
	root.add_child(main)
	await frames()
	var run: Dictionary = Run.newRun(424242)
	main.run = run
	main.go(); await up("start_shop")
	var b: Button = main.hud._bonuses
	ok(b.is_visible_in_tree(), "the starting shop has the button")
	var x := b.global_position.x
	for id in ["u_fire", "u_frost", "u_storm", "u_earth", "o_fire"]: Run.addToPool(run, id)   # Undead 4, Orcs 1, Fire 2, and one each
	run.phase = "shop"; run.at = run.map.floors[0][0].id; run.shop = Run.makeShop(run)
	main.go(); await up("shop")
	ok(b.is_visible_in_tree() and b.global_position.x == x, "a market has it in the same place")
	run.phase = "reward"; run.shop = null; run.offer = Run.makeOffer(run, "win"); run.offer.gained = {"crowns": 0, "relic": null}
	main.go(); await up("offer")
	ok(b.is_visible_in_tree() and b.global_position.x == x, "and a reward")
	run.phase = "map"; run.offer = null
	main.go(); await up("map")
	ok(b.is_visible_in_tree() and b.global_position.x == x and not b.get_global_rect().intersects(main.hud._deck.get_global_rect()), "and the map, beside Deck")
	var n := {"Undead": 4, "Orcs": 1, "Fire": 2, "Frost": 1, "Storm": 1, "Earth": 1}
	var every: Array = GD.FACTIONS + GD.ELEMENTS + [GD.AETHER]
	for size in [Vector2i(1920, 1080), Vector2i(1280, 800), Vector2i(1280, 720)]:
		for text in ["normal", "xlarge"]:
			root.size = size
			gs.access.text = text; main.apply_theme()
			await frames(4)
			var at := "%dx%d, %s text" % [size.x, size.y, text]
			b.pressed.emit(); await frames(4)
			var w := window()
			ok(w != null, at + ": the button opens it")
			ok(w._entries.keys() == every and w.tag == "Undead", at + ": all of them, and first the one you have most of")
			main.show_bonuses(); await frames(1)
			ok(main.overlays.get_children().filter(func(c): return c.has_method("show_tag")).size() == 1, at + ": only once")
			var frame: Control = w.get_child(1).get_child(0)
			var rect := frame.get_global_rect()
			ok(root.get_visible_rect().grow(1).encloses(rect), "%s: it fits (%s in %s)" % [at, rect, root.get_visible_rect()])
			for tag in every:
				var e: Button = w._entries[tag]
				if tag != w.tag: e.mouse_entered.emit()
				await frames(2)
				says(w, tag, n.get(tag, 0), at)
				ok(frame.get_global_rect() == rect, "%s: nothing moves for %s (%s, was %s)" % [at, tag, frame.get_global_rect(), rect])
				for l in e.find_children("*", "Label", true, false): ok(e.get_global_rect().grow(1).encloses(l.get_global_rect()), "%s: %s's \"%s\" is inside its button" % [at, tag, l.text])
				var nm: Label = e.find_children("*", "Label", true, false)[0]
				ok(nm.get_theme_font("font").get_string_size(nm.text, HORIZONTAL_ALIGNMENT_LEFT, -1, nm.get_theme_font_size("font_size")).x <= nm.size.x + 1, "%s: %s's name fits" % [at, tag])
			w.close(); await frames(3)
			ok(window() == null, at + ": it closes")
	gs.access.text = "normal"; main.apply_theme(); root.size = Vector2i(1920, 1080); await frames(4)
	# a controller: the focus starts on the one shown, moves with the D-pad and shows each, and B closes and gives the focus back
	gs.pad_mode = true; gs.input_mode_changed.emit(true)
	b.grab_focus(); await press("ui_accept")
	if window() == null: b.pressed.emit(); await frames(3)
	var w := window()
	ok(root.gui_get_focus_owner() == w._entries.Undead, "pad: the focus starts on the one shown (%s)" % root.gui_get_focus_owner())
	var seen := {"Undead": true}
	for dir in ["ui_right", "ui_up", "ui_up", "ui_left", "ui_down", "ui_down", "ui_down", "ui_down", "ui_right", "ui_down", "ui_left", "ui_down", "ui_right", "ui_down", "ui_left", "ui_down"]:
		await press(dir)
		var f: Control = root.gui_get_focus_owner()
		ok(f != null and w._entries.get(w.tag) == f, "pad: %s shows the one it reaches (%s, %s)" % [dir, f, w.tag])
		seen[w.tag] = true
	ok(seen.size() >= 12 and seen.has(GD.AETHER), "pad: the D-pad gets about (%s)" % [seen.keys()])
	await press("ui_cancel"); await frames(3)
	ok(window() == null and root.gui_get_focus_owner() == b, "pad: B closes it and the focus is back on the button (%s)" % root.gui_get_focus_owner())
	gs.pad_mode = false; gs.input_mode_changed.emit(false)
	# in a battle: from the menu, with what stands there
	run.at = run.map.floors.slice(1, 5).map(func(row): return row[0]).filter(Run.isFight)[0].id
	for id in ["q_parley", "q_lantern"]: Run.addToPool(run, id)
	run.phase = "loadout"; main.go()
	for i in 3000:
		await process_frame
		if main.battle_node != null and main.battle_node.ctl != null and not main.busy: break
	await frames(10)
	var ctl = main.battle_node.ctl
	var open := func() -> Control:
		main.open_pause(); await frames(3)
		ok(root.get_visible_rect().encloses(main.top_overlay()._frame.get_global_rect()), "the menu still fits the window (%s)" % main.top_overlay()._frame.get_global_rect())
		var go: Array = main.top_overlay().find_children("*", "Button", true, false).filter(func(x): return x.text == "Bonuses")
		ok(go.size() == 1, "the battle's menu has Bonuses")
		go[0].pressed.emit(); await frames(4)
		return window()
	w = await open.call()
	says(w, w.tag, 0, "a battle with nothing built")
	w.close(); await frames(3)
	ctl.side().gold = 99999.0
	var built := func(ids: Array) -> void:
		for id in ids:
			ctl.pick_card(id)
			var cells: Array = ctl.ok_cells().keys()
			ok(cells.size() > 0, id + " finds a place")
			if cells.size(): ctl.cell_tap(cells[0].x, cells[0].y)
		ctl.deselect(); await frames(3)
	await built.call(["u_fire", "q_lantern"])
	w = await open.call(); w.show_tag("Undead"); await frames(2)
	says(w, "Undead", 2, "a battle with two Undead", ctl.bonus_info(ctl.side(), "Undead"))
	ok("revive as themselves" in " ".join(w.find_child("BonusSheet", true, false).find_children("*", "RichTextLabel", true, false).map(plain)), "and says what the Lantern makes of it")
	w.close(); await frames(3)
	print("bonus_window_test: %d checks, %d failed" % [checks, fails])
	quit(1 if fails else 0)
