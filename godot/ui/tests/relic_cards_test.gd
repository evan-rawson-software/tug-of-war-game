# A relic's card says what it does under its name (Evan, 2026-12-25: "Yes, add the line"), wherever you choose one: after an elite and in
# the market. Every relic's line is there, whole and inside its card, in both windows and with the largest writing; the sheet beside the
# cards doesn't say it again; and mouse, keyboard and controller each show and take the card they are on.
# Run: godot --headless --path . -s godot/ui/tests/relic_cards_test.gd -- --instant
extends SceneTree

const Run := preload("res://godot/run/run.gd")
const GD := preload("res://godot/sim/game_data.gd")
const Small := preload("res://godot/ui/tools/small_text.gd")
const UITheme := preload("res://godot/ui/theme/ui_theme.gd")

var main: Node
var gs: Node
var fails := 0
var checks := 0

func ok(cond: bool, what: String) -> void:
	checks += 1
	if cond: return
	fails += 1; print("FAIL ", what)

func frames(n := 4) -> void:
	for i in n: await process_frame

func _init() -> void: _go.call_deferred()

func offer(ids: Array, picks := 1) -> void:
	main.run.offer = Run.makeOffer(main.run, "elite")
	main.run.offer.gained = {"crowns": 55, "relic": null}
	main.run.offer.relics = ids
	main.run.offer.relicPicks = picks
	main.run.phase = "reward"; main.go(); await frames()

# a market with these relics, and every other kind of ware it can have (seven in all)
func market(ids: Array, full: bool) -> void:
	main.run.offer = null
	main.run.crowns = 200.0
	main.run.shop = Run.makeShop(main.run)
	var items: Array = main.run.shop.items.filter(func(x): return not x.kind in ["relic", "retune"])
	for id in ids: items.append({"kind": "relic", "id": id, "price": 80.0, "sold": false, "cheap": true})
	if full: items.append({"kind": "retune", "id": "retune", "price": 50.0, "sold": false})
	main.run.shop.items = items
	main.run.phase = "shop"; main.go(); await frames()

func words(n: Node) -> String:
	return "\n".join(n.find_children("*", "Label", true, false).map(func(l): return l.text) + n.find_children("*", "RichTextLabel", true, false).map(func(l): return l.get_parsed_text()))

# the cards of these relics on the shelf
func cards(where: String, shelf: Control, box: Control, ids: Array) -> void:
	for id in ids:
		var at: int = shelf.items.find_custom(func(x): return x.get("name") == Run.RELIC(id).name)
		var says := "%s: %s" % [where, Run.RELIC(id).name]
		ok(at >= 0, says + " is on the shelf")
		if at < 0: continue
		var t: Control = shelf.tile(at)
		var ln: Label = t.find_child("Line", true, false)
		ok(ln != null and ln.text == Run.relicShort(id) and ln.is_visible_in_tree(), says + " says what it does")
		if ln == null: continue
		ok(ln.get_visible_line_count() == ln.get_line_count() and ln.get_line_count() <= 5 and t.get_global_rect().grow(-4).encloses(ln.get_global_rect()), "%s: the whole line is on the card (%d lines)" % [says, ln.get_line_count()])
		ok(t._face.get_combined_minimum_size().y <= t.size.y + 0.5 and t._face.get_combined_minimum_size().x <= t.size.x + 0.5, "%s: all of it fits the card (%s in %s)" % [says, t._face.get_combined_minimum_size(), t.size])
		ok(root.get_visible_rect().encloses(t.get_global_rect()), says + ": the card is on the screen")
		for s in Small.walk(t): ok(UITheme.shrink == 0.0 or s.caps >= UITheme.LEAST - 0.01, "%s: \"%s\" is %.1f pixels tall" % [says, s.text, s.caps])
		shelf.select(at, false); await frames(1)
		var sheet := words(box)
		ok(Run.RELIC(id).name in sheet and not Run.relicShort(id) in sheet and not Run.describeRelic(id).get_slice(": ", 1) in sheet, says + ": the sheet has its name, and doesn't say the line again: " + sheet)
		ok(Run.relicMore(id) == "" or Run.relicMore(id) in sheet, says + ": the sheet has what the card leaves out")

func press(action: String) -> void:
	for down in [true, false]:
		var e := InputEventAction.new()
		e.action = action; e.pressed = down
		Input.parse_input_event(e); await frames(2)

func pad(b: JoyButton) -> void:
	for down in [true, false]:
		var e := InputEventJoypadButton.new()
		e.button_index = b; e.pressed = down
		Input.parse_input_event(e); await frames(2)

func key(k: Key) -> void:
	for down in [true, false]:
		var e := InputEventKey.new()
		e.keycode = k; e.physical_keycode = k; e.pressed = down
		Input.parse_input_event(e); await frames(2)

func point(at: Vector2, click := false) -> void:
	var m := InputEventMouseMotion.new()
	m.position = root.get_final_transform() * at; m.global_position = m.position; m.relative = Vector2(3, 3)
	Input.parse_input_event(m); await frames(2)
	if not click: return
	for down in [true, false]:
		var e := InputEventMouseButton.new()
		e.button_index = MOUSE_BUTTON_LEFT; e.pressed = down; e.position = m.position; e.global_position = m.position
		Input.parse_input_event(e); await frames(2)

func shows(id: String) -> bool:
	return Run.RELIC(id).name in words(main.screen._box) and main.screen._box.find_children("*", "Label", true, false).any(func(l): return l.text == Run.RELIC(id).name)

# another screen in between, as in a run: the same one drawn again would keep the card that was chosen
func away() -> void:
	main.run.phase = "map"; main.go(); await frames(6)

func hands() -> void:
	var ids := ["r_vulture", "r_orcs", "r_horn"]
	var end := func(id: String, how: String) -> void: ok(main.run.relics.has(id), "%s takes %s (%s)" % [how, id, main.run.relics])
	# mouse: over a card it shows, off it the chosen one is back; a click chooses, Take takes
	await offer(ids)
	var s = main.screen
	await point(s.shelf.tile(1).get_global_rect().get_center()); ok(shows("r_orcs"), "the mouse over a card shows it")
	await point(Vector2(20, 1000)); ok(shows("r_vulture"), "off it, the chosen one is back")
	await point(s.shelf.tile(2).get_global_rect().get_center(), true); ok(s.shelf.sel == 2 and shows("r_horn"), "a click chooses a card")
	ok(not main.run.relics.has("r_horn"), "and doesn't take it yet")
	var take: Button = s._box.find_children("*", "Button", true, false).filter(func(b): return b.is_visible_in_tree())[0]
	await point(take.get_global_rect().get_center(), true); await frames(6); end.call("r_horn", "the mouse")
	# keyboard: arrows walk along the cards, Enter chooses, Enter again takes
	main.run.relics = []; await away()
	await offer(ids, 2); s = main.screen
	await key(KEY_RIGHT)
	for i in 4:
		if s.shelf.tiles.find(root.gui_get_focus_owner()) == 1: break
		await key(KEY_RIGHT)
	ok(s.shelf.tiles.find(root.gui_get_focus_owner()) == 1, "the arrow keys reach the second card")
	await key(KEY_ENTER)
	if not main.run.relics.has("r_orcs"):
		ok(shows("r_orcs"), "Enter shows it")
		await key(KEY_ENTER)
	await frames(6); end.call("r_orcs", "the keyboard")
	ok(main.run.offer != null and main.run.offer.get("relics") == ["r_vulture", "r_horn"] and main.screen.shelf.tiles.size() == 2, "the second pick has the other two")
	main.kbd_mode = false
	# controller: a card shows as it is reached, A takes it
	gs.pad_mode = true
	main.run.relics = []; await away()
	await offer(ids); s = main.screen; await frames(6)
	ok(s.shelf.tiles.find(root.gui_get_focus_owner()) == 0, "a controller starts on the first card")
	await pad(JOY_BUTTON_DPAD_RIGHT); ok(s.shelf.sel == 1 and shows("r_orcs"), "the D-pad shows the next card")
	await pad(JOY_BUTTON_DPAD_RIGHT); ok(s.shelf.sel == 2 and shows("r_horn"), "and the third")
	await pad(JOY_BUTTON_A); await frames(6); end.call("r_horn", "the controller")
	# the market with a controller: along the whole shelf, a relic is bought like the rest
	main.run.relics = []; await away()
	await market(["r_vulture", "r_mason"], true); s = main.screen; await frames(6)
	var n: int = s._shelf.tiles.size()
	ok(n == 7, "a full market (%d wares)" % n)
	ok(s._shelf.tiles.has(root.gui_get_focus_owner()), "the market starts on a ware")
	s._shelf.tile(0).grab_focus(); await frames(2)
	var seen := []
	for i in n:
		var f: int = s._shelf.tiles.find(root.gui_get_focus_owner())
		if not f in seen: seen.append(f)
		if s._shelf.items[maxi(0, f)].get("name") == Run.RELIC("r_mason").name: break
		await pad(JOY_BUTTON_DPAD_RIGHT)
	ok(seen == range(seen.size()) and s._shelf.items[seen[-1]].name == Run.RELIC("r_mason").name, "the D-pad walks along the wares one by one (%s)" % [seen])
	await pad(JOY_BUTTON_A); await frames(6); end.call("r_mason", "the controller in the market")
	gs.pad_mode = false

func _go() -> void:
	var steam: Node = root.get_node("SteamService")
	steam.save_dir = "user://relic_cards_test/save"; steam.local_dir = "user://relic_cards_test/steam"; steam.delete_file("run")
	gs = root.get_node("GameSettings")
	gs.guide.done = true
	main = load("res://godot/ui/main.tscn").instantiate()
	main.chronicle.path = "user://relic_cards_test/chronicle.json"
	root.add_child(main); await frames()
	main.run = Run.newRun(424242); main.chronicle.start_run(main.run)
	for id in ["o_fire", "o_storm", "h_fire", "d_fire", "u_shadow"]: Run.addToPool(main.run, id)
	var all: Array = GD.RUN.RELICS.map(func(r): return r.id)
	for win in [[Vector2i(1920, 1080), "normal"], [Vector2i(1280, 800), "normal"], [Vector2i(1280, 800), "xlarge"]]:
		root.size = win[0]; gs.access.text = win[1]; main.apply_theme(); await frames()
		var where := "%dx%d, %s text" % [win[0].x, win[0].y, win[1]]
		for i in range(0, all.size(), 3):
			await offer(all.slice(i, i + 3)); await cards(where + ", after an elite", main.screen.shelf, main.screen._box, all.slice(i, i + 3))
		for i in range(0, all.size(), 2):
			await market(all.slice(i, i + 2), i % 4 == 0)
			await cards(where + ", the market", main.screen._shelf, main.screen._shelf.inspector, all.slice(i, i + 2))
			var deck: Control = main.screen.find_child("Deck", true, false)
			ok(main.screen._shelf.get_global_rect().end.y <= deck.global_position.y and deck.get_global_rect().end.y <= root.get_visible_rect().end.y, "%s: the wares stand over your deck, and both are on the screen" % where)
	gs.access.text = "normal"; root.size = Vector2i(1920, 1080); main.apply_theme(); await frames()
	await hands()
	print("relic_cards_test: %d checks, %d failures" % [checks, fails])
	quit(1 if fails else 0)
