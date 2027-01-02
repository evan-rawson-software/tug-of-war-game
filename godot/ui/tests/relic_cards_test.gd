# What a relic, a boon or a ware does stands once, in large writing in the panel beside the cards, not on its card (Evan, 2026-12-26: "Yes, move it"),
# wherever you choose one: after an elite or a boss, in the market and in co-op. Every one's rule is there, whole and without scrolling, in
# all windows and with the largest writing; the panel follows mouse, keyboard and controller at once, and its button takes the card it shows.
# Run: godot --headless --path . -s godot/ui/tests/relic_cards_test.gd -- --instant
extends SceneTree

const Test := preload("res://godot/tests/test.gd")
const Run := preload("res://godot/run/run.gd")
const GD := preload("res://godot/sim/game_data.gd")
const Small := preload("res://godot/ui/tools/small_text.gd")
const UITheme := preload("res://godot/ui/theme/ui_theme.gd")
const RelicFrame := preload("res://godot/ui/core/relic_frame.gd")
const BoonUI := preload("res://godot/ui/core/boon_ui.gd")
const Coop := preload("res://godot/run/coop.gd")
const Team := preload("res://godot/ui/tools/team_shots.gd")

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

func name_of(id: String) -> String: return id if WARES.has(id) else Run.RELIC(id).name if Run.RELIC(id) != null else Run.BOON(id).name
func rule_of(id: String) -> String: return WARES[id] if WARES.has(id) else Run.relicRule(id) if Run.RELIC(id) != null else BoonUI.text(id)

# Land, Bigger deck and New element, on their stalls (ware_frame.gd): as the relics' cards, and what each does is in the panel as a relic's is
const WARES := {"Land": "Adds 4 tiles to your base for the whole run.", "Bigger deck": "Your deck can hold 1 more building.", "New element": "Changes 1 building's element."}

# the cards of these relics, boons or wares on the shelf, and the panel's sheet of each
func cards(where: String, shelf: Control, box: Control, ids: Array) -> void:
	for id in ids:
		var at: int = shelf.items.find_custom(func(x): return x.get("name") == name_of(id))
		var says := "%s: %s" % [where, name_of(id)]
		ok(at >= 0, says + " is on the shelf")
		if at < 0: continue
		var t: Control = shelf.tile(at)
		ok(not rule_of(id).trim_suffix(".") in words(t), says + ": the card leaves the rule to the panel: " + words(t))
		ok(t._face.get_combined_minimum_size().y <= t.size.y + 0.5 and t._face.get_combined_minimum_size().x <= t.size.x + 0.5, "%s: all of it fits the card (%s in %s)" % [says, t._face.get_combined_minimum_size(), t.size])
		ok(t._pic.size.y >= t.size.x * 0.38, "%s: its picture is large (%d on a card %d wide)" % [says, t._pic.size.y, t.size.x])
		ok(root.get_visible_rect().encloses(t.get_global_rect()), says + ": the card is on the screen")
		_framed(says, t, name_of(id), RelicFrame.tag_of(id) if Run.RELIC(id) != null else "")
		shelf.select(at, false); await frames()
		ok(box.find_children("Niche", "", true, false).any(func(c): return not c.is_queued_for_deletion()), says + ": it stands in its niche on the sheet")
		var sheet := words(box)
		var rule: Label = box.find_children("Rule", "Label", true, false).filter(func(l): return not l.is_queued_for_deletion())[0]
		ok(name_of(id) in sheet and rule.text == rule_of(id) and sheet.count(rule_of(id)) == 1, says + ": the panel has its name, and its rule once: " + sheet)
		ok(rule.text.left(1) == rule.text.left(1).to_upper() and rule.text.ends_with("."), says + ": a sentence: " + rule.text)
		var px := rule.get_theme_font_size("font_size") * root.get_final_transform().get_scale().y
		ok(px >= 30.0 and rule.get_theme_font_size("font_size") >= 1.4 * box.find_children("*", "Label", true, false).filter(func(l): return l.text == name_of(id))[0].get_theme_font_size("font_size"), "%s: in large writing (%.0f pixels)" % [says, px])
		var sc: ScrollContainer = box.find_children("*", "ScrollContainer", true, false).filter(func(c): return not c.is_queued_for_deletion())[0]
		ok(sc.get_child(0).size.y <= sc.size.y + 0.5, "%s: the whole sheet shows without scrolling (%d of %d)" % [says, sc.get_child(0).size.y, sc.size.y])
		for x in Small.walk(t) + Small.walk(box): ok(UITheme.shrink == 0.0 or x.caps >= UITheme.LEAST - 0.01, "%s: \"%s\" is %.1f pixels tall" % [says, x.text, x.caps])

# the shrine round a relic (relic_frame.gd): behind its picture, its name on the ribbon, a faction's or an element's badge on the crest
func _framed(says: String, t: Control, called: String, tag: String) -> void:
	var shrine: TextureRect = t.get_node_or_null("Shrine")
	var ribbon: TextureRect = t.get_node_or_null("Ribbon")
	ok(shrine != null and shrine.texture != null and ribbon != null and ribbon.texture != null, says + ": a shrine and a ribbon are drawn")
	if shrine == null or ribbon == null: return
	ok(shrine.get_global_rect().encloses(t.get_global_rect()), says + ": the shrine is round the whole card")
	var nm: Label = t.find_children("*", "Label", true, false).filter(func(l): return l.text == called)[0]
	ok(ribbon.get_global_rect().encloses(nm.get_global_rect()), "%s: the name is on its ribbon (%s in %s)" % [says, nm.get_global_rect(), ribbon.get_global_rect()])
	ok(ribbon.get_global_rect().position.y >= t._pic.get_global_rect().end.y - 1, says + ": the ribbon leaves the picture free")
	ok(t.has_node("Crest") == (tag != ""), says + ": its faction's or element's badge is on the crest, if it has one")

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
	var box: Control = main.screen.shelf_node().inspector
	return rule_of(id) in words(box) and box.find_children("*", "Label", true, false).any(func(l): return l.text == name_of(id))

# the panel's own button, the only one it shows
func act() -> Button:
	var all: Array = main.screen.shelf_node().inspector.find_children("*", "Button", true, false).filter(func(b): return b.is_visible_in_tree() and not b.is_queued_for_deletion())
	return all[0] if all.size() == 1 else null

# the mouse on a card, lying still there for a while; and on to the panel's button, over these cards
func over(i: int, rest := 0.0) -> void:
	await point(main.screen.shelf_node().tile(i).get_global_rect().get_center())
	if rest > 0.0: await Test.by_the_clock(rest)
func to_button(cross := [], click := true) -> void:
	for i in cross: await over(i)
	await point(act().get_global_rect().get_center()); await frames()
	if click: await point(act().get_global_rect().get_center(), true); await frames(6)

# another screen in between, as in a run: the same one drawn again would keep the card that was chosen
func away() -> void:
	main.run.phase = "map"; main.go(); await frames(6)

func hands() -> void:
	var ids := ["r_vulture", "r_orcs", "r_horn"]
	var end := func(id: String, how: String) -> void: ok(main.run.relics == [id], "%s takes %s (%s)" % [how, id, main.run.relics])
	# mouse: the card under it shows at once and is the one Take takes, with no click
	await offer(ids)
	var s = main.screen
	await over(1); ok(shows("r_orcs") and s.shelf.sel == 1 and act() != null, "the mouse over a card shows it at once, with its button")
	await over(2); ok(shows("r_horn") and s.shelf.sel == 2, "and over the next that one")
	await point(Vector2(20, 1000)); ok(shows("r_horn") and act() != null, "off the cards it stays")
	ok(main.run.relics.is_empty(), "and nothing is taken yet")
	await to_button(); end.call("r_horn", "the mouse, without a click on the card,")
	# the way to the button leads over the other cards: they show, and the one it came from is back at the panel
	main.run.relics = []; await away()
	await offer(ids); s = main.screen
	await over(0, 0.2)
	await over(1); s.shelf.still = 100000   # however long a busy computer takes to draw a frame
	ok(shows("r_orcs"), "a card the mouse only crosses shows")
	await to_button([2]); end.call("r_vulture", "the mouse, over two other cards,")
	main.run.relics = []; await away()
	await offer(ids); s = main.screen
	await over(1, 0.2); await over(0); await over(2, 0.2)
	await to_button([], false); ok(shows("r_horn"), "a card it stopped on stays")
	await over(1); await point(s.shelf.tile(1).get_global_rect().get_center(), true); ok(s.shelf.sel == 1 and shows("r_orcs") and not main.run.relics.has("r_orcs"), "a click or a tap chooses a card, and doesn't take it")
	await over(2); s.shelf.still = 100000
	await to_button(); end.call("r_orcs", "a click")
	# keyboard: arrows walk along the cards, Enter chooses, Enter again takes
	main.run.relics = []; await away()
	await offer(ids, 2); s = main.screen
	await key(KEY_RIGHT)
	for i in 4:
		if s.shelf.tiles.find(root.gui_get_focus_owner()) == 1: break
		await key(KEY_RIGHT)
	ok(s.shelf.tiles.find(root.gui_get_focus_owner()) == 1, "the arrow keys reach the second card")
	ok(shows("r_orcs") and s.shelf.sel == 1, "the panel shows it as it is reached")
	await over(0); ok(shows("r_vulture") and root.gui_get_focus_owner() == s.shelf.tile(0), "the mouse takes the focus along")
	await key(KEY_RIGHT); ok(shows("r_orcs"), "and the arrows go on from there")
	await key(KEY_ENTER); await frames(6); end.call("r_orcs", "the keyboard")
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
	ok(n == 8, "a full market (%d wares)" % n)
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
	# and with the mouse: each ware shows with its own price on the button, a building of yours without one, and the ware is back after it
	main.run.relics = []; await away()
	await market(["r_vulture", "r_mason"], false); s = main.screen
	for i in s._shelf.items.size():
		await over(i)
		ok(s._shelf.sel == i and act() != null and act().text == ("Choose: %d crowns" if main.run.shop.items[s._order[i]].kind == "land" else "Buy: %d crowns") % int(main.run.shop.items[s._order[i]].price), "ware %d's own button (%s)" % [i, act().text if act() else "none"])
	var at: int = s._shelf.items.find_custom(func(x): return x.get("name") == Run.RELIC("r_vulture").name)
	await over(at, 0.2)
	await point(s.deck.tile(0).get_global_rect().get_center()); ok(not shows("r_vulture") and act() == null, "a building of yours shows as the mouse is over it")
	await point(Vector2(20, 1000)); ok(shows("r_vulture"), "off it the ware is back")
	await to_button(); end.call("r_vulture", "the mouse in the market")

# boons, and a team's relics under its strip: the counts follow the card under the mouse
func others(where: String, n: int) -> void:
	main.run.relics = []; main.run.offer = Run.makeOffer(main.run, "elite")
	main.run.boons = {"might": 12}
	var all: Array = Run.BOONS().map(func(b): return b.id)
	for ids in [all.slice(0, 3), all.slice(2, 5)]:
		main.run.offer.boons = ids; main.run.phase = "reward"; main.go(); await frames()
		await cards(where + ", a boon", main.screen.shelf, main.screen._box, ids)
	main.run.boons = {}
	main.coop_open()
	var c := Team.team(n)
	for r in c.runs: r.phase = "map"
	c.at = c.map.floors[0][0].id; Coop.link(c)
	var me: Dictionary = c.runs[0]
	var relics: Array = GD.RUN.RELICS.map(func(r): return r.id)
	for i in range(0, relics.size(), 3):
		me.offer = Run.makeOffer(me, "elite"); me.offer.relics = relics.slice(i, i + 3); me.phase = "reward"
		main._coop_view(Coop.view(c, 0)); await frames()
		await cards("%s, a team of %d" % [where, n], main.screen.shelf, main.screen._box, relics.slice(i, i + 3))
	await over(0); ok(main.screen._team._marked == main.screen.shelf.items[0].brings.keys(), "%s: the team's counts light up under the mouse" % where)
	for i in range(0, relics.size(), 2):   # the first market, whose deals take one more line
		me.offer = null; me.shop = Run.makeShop(me); me.phase = "shop"
		me.shop.items = me.shop.items.filter(func(x): return x.kind != "relic") + relics.slice(i, i + 2).map(func(id): return {"kind": "relic", "id": id, "price": 40.0, "sold": false, "cheap": true})
		main._coop_view(Coop.view(c, 0)); await frames()
		await cards("%s, the market of a team of %d" % [where, n], main.screen._shelf, main.screen._shelf.inspector, relics.slice(i, i + 2))
	main.coop_leave(); await frames()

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
	var mine: Dictionary = main.run
	for win in [[Vector2i(1920, 1080), "normal", 2], [Vector2i(1280, 800), "xlarge", 4]]:   # the usual window and the tightest; small_screen_test.gd has the rest
		root.size = win[0]; gs.access.text = win[1]; main.apply_theme(); await frames()
		var where := "%dx%d, %s text" % [win[0].x, win[0].y, win[1]]
		for i in range(0, all.size(), 3):
			await offer(all.slice(i, i + 3)); await cards(where + ", after an elite", main.screen.shelf, main.screen._box, all.slice(i, i + 3))
		for i in range(0, all.size(), 2):
			await market(all.slice(i, i + 2), i % 4 == 0)
			await cards(where + ", the market", main.screen._shelf, main.screen._shelf.inspector, all.slice(i, i + 2) + (WARES.keys() if i == 0 else []))
			var deck: Control = main.screen.find_child("Deck", true, false)
			ok(main.screen._shelf.get_global_rect().end.y <= deck.global_position.y and deck.get_global_rect().end.y <= root.get_visible_rect().end.y, "%s: the wares stand over your deck, and both are on the screen" % where)
		await others(where, win[2])
		main.run = mine; main.run.shop = null; main.run.offer = null; await away()
	gs.access.text = "normal"
	for sz in [Vector2i(1920, 1080), Vector2i(1280, 800)]:
		root.size = sz; main.apply_theme(); await away()
		main.run.relics = []; await hands()
	print("relic_cards_test: %d checks, %d failures" % [checks, fails])
	quit(1 if fails else 0)
