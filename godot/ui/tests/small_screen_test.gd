# The Steam Deck's screen, 1280x800 (docs/screen-rules.md, rule 21): every capital and figure on every screen is at least 9 of
# the window's pixels tall, and the larger writing still fits its place. A window of 1600x900 keeps its sizes.
# Run: godot --headless --path . -s godot/ui/tests/small_screen_test.gd -- --instant
extends SceneTree

const Run := preload("res://godot/run/run.gd")
const GD := preload("res://godot/sim/game_data.gd")
const Sim := preload("res://godot/sim/sim.gd")
const Small := preload("res://godot/ui/tools/small_text.gd")
const UITheme := preload("res://godot/ui/theme/ui_theme.gd")
const Endless := preload("res://godot/ui/tools/endless_shots.gd")
const Tile := preload("res://godot/ui/core/tile.gd")

var main: Node
var fails := 0
var seen := 0
var least := INF
var said := {}
var size := "normal"
var catch := Catch.new()

class Catch extends Logger:
	var errors := []
	func _log_error(_f: String, file: String, line: int, code: String, why: String, _n: bool, type: int, _bt: Array[ScriptBacktrace]) -> void:
		if type == ERROR_TYPE_SCRIPT: errors.append("%s:%d %s %s" % [file, line, code, why])

func ok(cond: bool, what: String) -> void:
	if cond or said.has(what): return
	said[what] = true; fails += 1; print("FAIL ", what)

func frames(n := 4) -> void:
	for i in n: await process_frame

func _init() -> void:
	OS.add_logger(catch)
	_go.call_deferred()

# every text that shows now
func look(where: String) -> void:
	where = "%s, %s text" % [where, size]
	await frames()
	for t in Small.walk(root):
		seen += 1
		least = minf(least, t.caps)
		ok(t.caps >= UITheme.LEAST - 0.01, "%s: \"%s\" is %.1f pixels tall (%s)" % [where, t.text, t.caps, t.path.get_file()])
	for t in root.find_children("*", "Button", true, false):
		if not t.is_visible_in_tree(): continue
		if t is Tile:   # a card holds its writing, and its name keeps its words whole
			ok(t._face.size.y <= t.size.y + 1.0, "%s: %s's card holds all its writing (%d of %d)" % [where, _name(t).text, t._face.size.y, t.size.y])
			var n: Control = t.find_child("Count", true, false)
			ok(n == null or t.get_global_rect().encloses(n.get_global_rect()), "%s: %s's card holds its count" % [where, _name(t).text])
			var nm := _name(t)
			for w in nm.text.split(" "):
				var wide: float = nm.get_theme_font("font").get_string_size(w, HORIZONTAL_ALIGNMENT_LEFT, -1, nm.get_theme_font_size("font_size")).x
				ok(wide <= nm.size.x + 0.5, "%s: \"%s\" fits its card (%d of %d)" % [where, w, wide, nm.size.x])
		elif t.has_node("Cap"):   # a battle command: its caption between its edges
			var cap: RichTextLabel = t.get_node("Cap")
			ok(cap.get_content_width() <= t.size.x - 4.0, "%s: \"%s\" fits its command (%d of %d)" % [where, cap.get_parsed_text(), cap.get_content_width(), t.size.x])
			ok(cap.get_content_height() <= cap.size.y + 1.0, "%s: \"%s\" is not cut off below (%d of %d)" % [where, cap.get_parsed_text(), cap.get_content_height(), cap.size.y])
	if main.battle_node != null:   # the console holds what is selected
		for part in [main.battle_node.hud.details, main.battle_node.hud.unit_card]:
			if part.is_visible_in_tree(): ok(part.get_combined_minimum_size().y <= part.get_parent().size.y + 1.0, "%s: the console holds it (%d of %d)" % [where, part.get_combined_minimum_size().y, part.get_parent().size.y])
	var cam := root.get_camera_3d()   # writing that stands on the base: the price over a building being placed
	if cam and main.battle_node != null:
		for l in root.find_children("*", "Label3D", true, false):
			if not l.is_visible_in_tree() or l.text == "" or cam.is_position_behind(l.global_position): continue
			var h: float = Small.heights(l.text, l.font, l.font_size).x * l.pixel_size
			var up: Vector3 = cam.global_basis.y * h
			var px: float = (cam.unproject_position(l.global_position) - cam.unproject_position(l.global_position + up)).length() * root.get_final_transform().get_scale().y
			seen += 1; least = minf(least, px)
			ok(px >= UITheme.LEAST - 0.01, "%s: \"%s\" on the base is %.1f pixels tall" % [where, l.text, px])

func _name(t: Control) -> Label:
	return t.find_children("*", "Label", true, false).filter(func(l): return l.theme_type_variation == "CardName")[0]

func overlay() -> Node:
	return main.overlays.get_child(main.overlays.get_child_count() - 1)

func _go() -> void:
	root.size = Vector2i(1280, 800)
	var steam: Node = root.get_node("SteamService")
	steam.save_dir = "user://small_test/save"; steam.local_dir = "user://small_test/steam"
	steam.delete_file("run")
	var gs: Node = root.get_node("GameSettings")
	gs.guide.done = true
	main = load("res://godot/ui/main.tscn").instantiate()
	main.chronicle.path = "user://small_test/chronicle.json"
	root.add_child(main)
	await frames()
	ok(UITheme.shrink > 0.0, "1280x800 counts as a small window")
	for s in ["normal", "xlarge"]:
		size = s
		gs.access.text = s; main.apply_theme()
		await run_screens()
		await endless()
		await battle()
		await menus()
	gs.access.text = "normal"; main.apply_theme()
	# larger windows: the sizes and the fonts are the ones the screens ask for
	var t := UITheme.build()
	ok(t.get_font_size("font_size", "Small") > 20, "the least size holds here")
	root.size = Vector2i(1600, 900); await frames()
	ok(UITheme.shrink == 0.0 and UITheme.least(7) == 7 and UITheme.font("body") is FontFile, "and not at 1600x900")
	ok(main.root.theme.get_font_size("font_size", "Small") == 20, "where the screens' sizes are as they were (%d)" % main.root.theme.get_font_size("font_size", "Small"))
	# no building's name is broken inside a word, on any width of card
	for w in [98, 112, 122, 130, 138, 150, 170, 190, 214]:
		for d in GD.BUILDINGS + GD.COMMANDER_BUILDINGS + GD.UNIQUE_BUILDINGS + GD.HERO_BUILDINGS:
			var card = load("res://godot/ui/core/tile.gd").new(); main.root.add_child(card); card.setup({"def": d, "width": w})
			var nm := _name(card); var px := nm.get_theme_font_size("font_size"); var f := nm.get_theme_font("font")
			for word in nm.text.split(" "): ok(f.get_string_size(word, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x <= nm.custom_minimum_size.x + 0.5, "\"%s\" fits a card of %d" % [word, w])
			card.free()
	fails += catch.errors.size()
	for e in catch.errors.slice(0, 10): print("ERROR ", e)
	print("small_screen_test: %d texts, the smallest %.2f pixels, %d failures" % [seen, least, fails])
	quit(1 if fails else 0)

func run_screens() -> void:
	main.show_screen("title", {}, true); await look("the title")
	main.ask(main.screen, {"title": "Start a new run?", "text": "This will delete your saved run: 3 of 3 lives, 4 wins.", "yes": "Start new run", "do": Callable()}); await look("the box that asks")
	main.overlays_close_all()
	main.start_new(true); await look("the commanders")
	for id in Run.COMMANDERS().map(func(c): return c.id) + [Run.RANDOM]: main.screen.lead(id); await look("the commanders, " + id)
	main.run = Run.newRun(424242); main.chronicle.start_run(main.run)
	main.go(); await look("the starting shop")
	for i in main.run.shop.items.size():
		if main.run.pool.size() < 2 and Run.isSpawner(main.run.shop.items[i].id): Run.shopBuy(main.run, i)
	main.go(); await look("the starting shop with two bought")
	# every building's name on the shop's cards, its narrowest
	var stock: Array = main.run.shop.items
	var all: Array = GD.BUILDINGS + GD.COMMANDER_BUILDINGS + GD.UNIQUE_BUILDINGS + GD.HERO_BUILDINGS
	for i in range(0, all.size(), 8):
		main.run.shop.items = all.slice(i, i + 8).map(func(d): return {"kind": "building", "id": d.id, "price": 160.0, "sold": false})
		main.go(); await look("the starting shop")
	main.run.shop.items = stock
	Run.leave(main.run)
	main.go(); await look("the map")
	main.screen._scout(Run.reachable(main.run)[0]); await look("a stop on the map")
	main.screen._close_sheet()
	for row in main.run.map.floors:
		if row[0].type in ["midboss", "boss"]:
			main.screen._scout(row[0].id); await look("a boss on the map"); main.screen._close_sheet()
	for id in ["h_fire", "d_frost", "e_storm", "o_earth", "u_shadow", "de_light", "h_storm"]: Run.addToPool(main.run, id)
	for kind in ["battle", "elite", "loss"]:
		main.run.offer = Run.makeOffer(main.run, kind)
		main.run.offer.gained = {"crowns": 55, "relic": null}
		if kind == "elite":
			main.run.offer.relics = ["r_humans", "r_lattice", "r_lone"]
			main.run.phase = "reward"; main.go(); await look("an elite's relics")
			main.run.offer.relics = null
		main.run.phase = "reward"; main.go(); await look("the reward (%s)" % kind)
	main.run.crowns = 140.0
	main.run.shop = Run.makeShop(main.run)
	main.run.phase = "shop"; main.go(); await look("the market")
	main.run.event = {"kind": "retag", "title": "Banner of Many Colours", "text": "Choose one building in your pool and change either its faction or its element to a tag you choose.", "keys": main.run.pool.map(func(e): return e.key)}
	main.run.phase = "event"; main.go(); await look("an event")
	main.screen._set_pick({"key": main.run.pool[1].key, "axis": "element", "tag": "Storm"}); await look("an event's pick")
	main.run.event = Run.eventFor(main.run, {"kind": "star", "title": Run.GD.RUN.STAR.name})
	main.go(); await look("the Hollow Star")
	main.run.event = Run.eventFor(main.run, {"kind": "vat", "title": Run.GD.RUN.VAT.name})
	main.go(); await frames(3)
	for k in 2: main.screen._shelf.select(k, true)
	await look("the Alchemist's Vat")
	main.screen._ok.pressed.emit(); await look("what came out of it")
	for k in main.run.event.got: for x in ["trait", "vat"]: Run.entry(main.run, k).erase(x)   # the next writing size does it again
	main.run.eventsMet.clear()
	main.run.phase = "upgrade"; main.go(); await look("the anvil")
	main.run.pool[0].head = 2
	main.show_pool(); await look("the deck")
	main.overlays_close_all()
	main.run.slots = main.run.pool.size() - int(Run.DECK().size)
	main.run.phase = "reward"; main.run.offer = Run.makeOffer(main.run, "win"); main.go(); await frames(3)
	main.screen._take_building(0); await look("a swap")
	main.run.offer = null; main.run.slots = 4
	main.overlays_close_modals(); await frames()

# a co-op room: every commander's face to choose from in two rows, all of it on the screen, and the stick moves between them
func room() -> void:
	main.coop_open().host_enet("Evan", 31000 + OS.get_process_id() % 500)
	main.show_screen("coop", {}, true); await frames(20)
	for id in Run.COMMANDERS().map(func(c): return c.id) + [Run.RANDOM]:
		main.coop.lead(id); await look("a room, " + id)
		await frames(4)
		main.screen.find_child("Lead" + id.capitalize(), true, false).mouse_entered.emit(); await look("a room, %s's card" % id)
		for n in ["Players", "Leaders", "StartRun"]:
			var b: Control = main.screen.find_child(n, true, false)
			ok(b != null and root.get_visible_rect().encloses(b.get_global_rect()), "a room led by %s, %s text: %s is all on the screen" % [id, size, n])
	var box: Rect2 = main.screen.find_child("Leaders", true, false).get_global_rect()
	ok(not box.intersects(main.screen.find_child("StartRun", true, false).get_global_rect()), "the faces are clear of the buttons, %s text" % size)
	var faces: Array = (Run.COMMANDERS().map(func(c): return c.id) + [Run.RANDOM]).map(func(id): return main.screen.find_child("Lead" + id.capitalize(), true, false))
	var n := ceili(faces.size() / 2.0)
	for i in faces.size():
		ok(box.encloses(faces[i].get_global_rect()), "%s is on the panel" % faces[i].name)
		if i + n < faces.size(): ok(faces[i].find_valid_focus_neighbor(SIDE_BOTTOM) == faces[i + n] and faces[i + n].find_valid_focus_neighbor(SIDE_TOP) == faces[i], "the stick moves between %s and %s" % [faces[i].name, faces[i + n].name])
		if i % n: ok(faces[i].find_valid_focus_neighbor(SIDE_LEFT) == faces[i - 1] and faces[i - 1].find_valid_focus_neighbor(SIDE_RIGHT) == faces[i], "and between %s and %s" % [faces[i - 1].name, faces[i].name])
	main.coop_leave(); await frames()

# an Endless run's own things (endless_shots.gd makes the run)
func endless() -> void:
	var was: Dictionary = main.run
	var many := {"vigor": 12, "might": 9, "haste": 4, "chest": 3, "tribute": 10}
	var r: Dictionary = Endless.a_run(1, 4, many)
	Endless.boss_offer(r)
	main.run = r
	for k in 2:   # every boon's card
		r.offer.boons = Run.BOONS().map(func(b): return b.id).slice(k * 2, k * 2 + 3)
		main.go(); await look("the last boss's boons")
	for x in [["magra", 4], ["magra", 99], ["ilvane", 4], ["ilvane", 99]]:
		r = Endless.a_run(3, x[1], many)
		r.commander = x[0]
		Endless.stand(r, "shop")
		r.shop = Run.makeShop(r); r.phase = "shop"
		main.run = r; main._loop_seen = 3
		main.go(); await look("an Endless market")
	r = Endless.a_run(7, 99, many)
	main.run = r; main._loop_seen = 6
	main.go(); await look("a new loop")
	main.top_overlay().close()
	main.screen._scout(r.map.floors.back()[0].id); await look("the last boss of a later loop")
	var card: Rect2 = main.screen._map.card
	ok(card.end.y <= main.screen.size.y and card.position.y >= 90, "the last boss's pop-up fits the screen, %s text (%s)" % [size, card])
	main.screen._close_sheet()
	r.pool.map(func(e): e.roll = [25, 25]; e.head = 12)
	r.phase = "upgrade"; main.go(); await look("the anvil past Perfect")
	r.phase = "map"; Run.upgrade(r, r.pool.slice(1, 4)); main.go(); await look("the window after the Oath of Three")
	main.top_overlay().close()
	main.run = was; main._rerolls_known(); main.go(); await frames()

# Fenja's row, as wide as it gets: three long names, a price too high and the count beside them
func tame(ctl, hud) -> void:
	var s = ctl.side(); var was = s.cmd
	s.cmd = GD.commander("fenja")
	for n in ["Winterguard Knight", "Coldsteel Sentry", "Frostbreaker"]:
		var def: Dictionary = ctl.def_of_unit(n)
		var u = Sim.makeUnit(ctl.st, 1, def.unit, 40.0, 0, def.faction, def.element, false)
		ctl.st.units.erase(u); u.maxHp = 1240.0; u.dmg = 128.0; u.bounty = 270
		s.cages.append(u)
	s.petWas = "Winterguard Knight"
	Sim.indexUnits(ctl.st)
	s.gold = 60.0; ctl.open_tower("tame"); await look("the enemies to tame")
	for i in 2:
		for b in hud.tower_pick.get_children():
			var t: RichTextLabel = b.get_node("Text"); var face: Control = b.get_node("Face"); var at: Rect2 = t.get_global_rect()
			ok(t.get_content_height() <= t.size.y and t.get_content_width() <= t.size.x, "%s: %s's box holds its writing, %s text" % ["tamed" if i else "to tame", b.accessibility_name, size])
			ok(b.get_global_rect().encloses(face.get_global_rect()) and face.get_global_rect().end.x < at.position.x, "%s's face is in its box, left of the words" % b.accessibility_name)
		s.gold = 5000.0; ctl.tame(1); ctl.open_tower("tame"); await look("one of them tamed")
	ctl.deselect(); await look("her button beside the tower")
	s.cages = []; s.pet = -1; s.petWas = ""; s.cmd = was; hud.refresh()

func battle() -> void:
	main.run.at = main.run.at if main.run.at != null else Run.reachable(main.run)[0]
	main.run.phase = "loadout"
	main.go(); await frames(12)
	var scr = main.battle_node
	if scr == null: ok(false, "the battle opens"); return
	var ctl = scr.ctl; var hud = scr.hud
	await look("the battle, building")
	ctl.side().gold = 99990.0
	for id in ctl.loadout_ids().slice(0, 3):
		ctl.pick_card(id); await look("placing")
		var cells: Array = ctl.ok_cells().keys()
		if cells.size(): scr.board.set_cursor(cells[0]); await frames(8)
		await look("placing, over the base")
		ok(scr.board.get_node("GhostCost").is_visible_in_tree(), "the price shows over the base")
		scr.board.set_cursor(Vector2i(-1, -1))
		if cells.size() and ctl.side().placed.is_empty(): ctl.cell_tap(cells[0].x, cells[0].y)
		await look("placed")
	ctl.deselect()
	for e in hud._cmds:   # every command's tooltip
		if e == null: continue
		hud._show_tip(e.btn); await look("a command's tooltip")
	hud.tip.visible = false
	if ctl.side().placed.size():
		var b = ctl.side().placed[0]
		ctl.select_building(b.uid); await look("a building")
		for i in 9:
			ctl.side().gold = 999990.0
			ctl.upgrade()
			if b.path == null and ctl.info().get("picking", false):
				await look("a path pick"); ctl.path_button("A")
		await look("a building at level %d" % b.level)
	ctl.deselect()
	for i in 5: ctl.side().gold = 99990.0; ctl.upgrade_tower(); ctl.upgrade_mine()
	hud.refresh(); await look("the mine and tower at level 5")
	ctl.open_tower(); await look("the tower's element"); ctl.choose_element("Fire")
	for i in 2: ctl.side().gold = 99990.0; ctl.upgrade_tower()
	hud.refresh(); await look("the tower's faction")
	var mine: Array = ctl.side().loadout.duplicate()   # as many as a team can bring
	for f in GD.FACTIONS: ctl.side().loadout.append(GD.DEF.values().filter(func(d): return d.faction == f)[0])
	hud.refresh(); await look("the tower's faction, of all there are")
	ctl.side().loadout = mine; ctl.choose_faction(ctl.faction_choices()[0].fa); hud.refresh(); await look("the tower with both")
	await tame(ctl, hud)
	hud.pad_mode = true; hud.refresh(true); await look("the battle with a controller"); hud.pad_mode = false
	ctl.start_round(); await frames()
	ctl.advance(3.0); await look("combat")
	ctl.next_unit(); await look("a unit"); ctl.select_unit(-1)
	var guard := 0
	while ctl.st.phase != "over" and guard < 400:
		guard += 1
		if ctl.is_build():
			ctl.side().towerHp = 1.0; ctl.start_round()
		ctl.advance(2.0)
		if guard == 40: ctl.st.sides[0].towerHp = 0.0
		if guard % 20 == 0: await process_frame
	for i in 900:
		if scr.report != null: break
		await process_frame
	ok(scr.report != null, "the report opens")
	await look("the report")
	if scr.report: scr.report.find_child("Continue", true, false).pressed.emit()
	await frames(8)

func menus() -> void:
	main.run.phase = "map"; main.go(); await frames()
	main.open_pause(); await look("the pause menu"); overlay().close(); await frames()
	main.show_bonuses(); await look("the Bonuses window"); overlay().close(); await frames()
	main.open_settings(); await frames()
	var st := overlay()
	for t in ["sound", "access", "controls", "display", "credits", "debug"]:
		st._switch(t); await look("settings, " + t)
	st.close(); await frames()
	main.run.result = "won"; main.run.phase = "over"; main.go(); await look("the end of a run")
	main.run = {}
	main.show_screen("history", {}, true); await look("run history")
	main.screen.on_tab(1); await look("run history's totals")
	main.screen.on_tab(1); await look("the achievements")
	main._earned(["COMEBACK", "FACTIONS_5"]); await frames(3); await look("an achievement's note")
	for n in main.achievement_note.get_children(): n.free()
	main.show_screen("coop", {}, true); await look("co-op")
	await room()
	# with saved runs: four long names, all of it on the screen
	var saves := preload("res://godot/net/coop_saves.gd").new(root.get_node("SteamService").save_dir.path_join("coop"))
	var team := ["Evan", "Maximilian Longo", "WWWWWWWWWWWWWWWW", "Bartholomew Finn"]
	var run := preload("res://godot/run/coop.gd").newCoop(5, team)
	run.phase = "vote"
	for id in ["a", "b", "c"]: saves.write(id, run, team.map(func(x): return {"name": x, "steam": 0, "key": x}), "enet", false, "")
	for shown in ["co-op with saved runs", "saved runs", "resuming a run", "missing teammates"]:
		match shown:
			"saved runs": main.screen._show_saves()
			"resuming a run": main.coop_port = 31500 + OS.get_process_id() % 500; main.screen._resume("a")
			"missing teammates":   # started without them; then the panel that waits for them, as long as it gets
				main.coop.agree_start(true); await frames(20)
				ok(main.coop.started, "the run starts without them")
				main.coop.code = "WWWW"; main.coop.kind = "steam"
				main.coop.hold = {"who": [[1, "lost"], [2, "left"], [3, "back"]], "yes": [], "of": 1}
				main.coop.hold_changed.emit(); await frames()
			_: main.show_screen("coop", {}, true)
		await look(shown)
		for b in root.find_children("*", "Button", true, false) + root.find_children("*", "PanelContainer", true, false):
			if b.is_visible_in_tree(): ok(root.get_visible_rect().grow(1).encloses(b.get_global_rect()), "%s, %s text: %s is all on the screen (%s)" % [shown, size, b.name, b.get_global_rect()])
	main.coop.kind = "enet"
	main.coop_leave(); await frames()
	for id in ["a", "b", "c"]: saves.remove(id)
