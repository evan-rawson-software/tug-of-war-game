# The line on a building card that says what a bonus does, where taking the card switches that bonus on (Evan, 2026-12-24: "Add the
# bonus line"), on the real screens (rewards, a market, the starting shop, co-op rewards) at a desktop's and the Steam Deck's size:
# one line for each bonus switched on and none for a count that only climbs, the line is the bonus's own words, and with two at
# once every building's sheet still shows whole, clear of its button (in co-op, under the team's strip, the tallest scroll by a line, or two with a trait).
# Run: godot --headless --path . -s godot/ui/tests/bonus_card_test.gd -- --instant
extends SceneTree

const Run := preload("res://godot/run/run.gd")
const Coop := preload("res://godot/run/coop.gd")
const GD := preload("res://godot/sim/game_data.gd")
const Shots := preload("res://godot/ui/tools/team_shots.gd")

var Kit = null   # loaded later: they need the autoloads
var TC = null
var main: Node
var fails := 0
var checks := 0

func ok(cond: bool, what: String) -> void:
	checks += 1
	if cond: return
	fails += 1; print("FAIL ", what)

func frames(n := 3) -> void:
	for i in n: await process_frame

# until this screen stands and its first sheet is in it, however slow the computer
func up(screen: String) -> void:
	for i in 2000:
		await process_frame
		if not main.busy and main.screen_name == screen and main.screen != null and main.screen.is_node_ready() and inspector() != null and not inspector().find_children("*", "ScrollContainer", true, false).is_empty(): break
	await frames(4)

func _init() -> void: _go.call_deferred()

# a deck of n different buildings (a copy counts once) that all have these tags
func deck(run: Dictionary, n: int, faction: String, element: String) -> void:
	run.pool = []
	for i in n:
		var e: Dictionary = Run.addToPool(run, GD.BUILDINGS.filter(func(x): return x.id != "u_shadow")[i].id, [0, 0])
		e.faction = faction; e.element = element

func lines(sheet: Node) -> Array:
	return sheet.find_children("Bonus*", "RichTextLabel", true, false).map(func(l): return l.get_parsed_text())

func inspector() -> Control: return main.screen.find_child("Inspector", true, false)
func shown() -> ScrollContainer: return inspector().find_children("*", "ScrollContainer", true, false)[0]

# the card in front of you on this screen says these bonuses, and its button is clear of the sheet
func says(at: String, want: Array) -> void:
	var got := lines(shown())
	ok(got == want, "%s: it says %s, not %s" % [at, got, want])
	var acts: Array = inspector().find_children("*", "Button", true, false).filter(func(b): return b.is_visible_in_tree() and not shown().is_ancestor_of(b))
	ok(acts.size() > 0 and acts.all(func(b): return not b.get_global_rect().grow(-1).intersects(shown().get_global_rect())), at + ": the button is clear of the sheet")

# every building in this screen's own inspector, with both its bonuses switched on at each step
# (and, with a trait, one bonus or none: the unit's picture is bigger then). A window's first screen tries them all, the others its tallest
const TALLEST := 40
var tall := []
func all_fit(at: String, extra: String, titles: Array, under_strip := false) -> void:
	var sc := shown()
	for c in sc.get_children():
		if c is VBoxContainer: sc.remove_child(c); c.queue_free()
	var worst := [-INF, ""]
	var first := tall.is_empty()
	var todo := []   # [building, what the card brings, its title, two bonuses]
	if first:
		for title in titles:
			for d in GD.BUILDINGS:
				var can: Array = Run.traitsFor(d.id)   # with a trait where it can have one: its words and its line are more to fit
				can.sort_custom(func(a, b): return a.text.length() > b.text.length())
				for step in [2, 4, 6]:
					var n := [step - 1, step]
					todo.append([Run.offerDef(d.id, [0, 6, 0, can[0].id] if can.size() else [6, 6]), {d.faction: n, d.element: n}, title, true])
				for brings in [{d.faction: [1, 2]}, {d.element: [1, 2]}]: todo.append([Run.offerDef(d.id, [0, 5]), brings, title, false])
				if can.is_empty(): continue
				for brings in [{}, {d.faction: [1, 2]}, {d.element: [1, 2], d.faction: [2, 3]}]:
					todo.append([Run.offerDef(d.id, [0, 5, 0, Run.traitsFor(d.id)[0].id]), brings, title, false])
	else:
		for title in titles: todo += tall.map(func(x): return [x[0], x[1], title, x[3]])
	for x in todo:
		var sh: Control = Kit.sheet(x[0], {"picture": main.pictures.picture(x[0]), "brings": x[1], "gold": true, "extra": extra, "title": x[2], "tight": under_strip})
		sh.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		sc.add_child(sh)
		await frames(2)
		var what := "%s, bringing %s%s" % [x[0].name, x[1], " with \"%s\"" % x[2] if x[2] != "" else ""]
		if x[3]: ok(lines(sh).size() == 2, "%s: %s says both bonuses" % [at, what])
		x.append(sh.get_combined_minimum_size().y - sc.size.y)
		if x[4] > worst[0]: worst = [x[4], what]
		sc.remove_child(sh); sh.queue_free()
	if first:
		todo.sort_custom(func(a, b): return a[4] > b[4])
		tall = todo.filter(func(x): return x[2] == "").slice(0, TALLEST)
	ok(worst[0] <= (48 if under_strip else 0), "%s: %s stands %d too high" % [at, worst[1], worst[0]])

func text_of(tag: String, step: int) -> String:
	var i: Array = GD.BONUS_INFO[tag]
	return "%s: %s." % [i[0], i[step / 2]] if step < 6 else i[3] + "."

func _go() -> void:
	Kit = load("res://godot/ui/core/kit.gd"); TC = load("res://godot/ui/core/tag_counts.gd")
	var steam: Node = root.get_node("SteamService")
	steam.save_dir = "user://bonus_card/save"; steam.local_dir = "user://bonus_card/steam"
	steam.delete_file("run")
	root.get_node("GameSettings").guide.done = true
	main = load("res://godot/ui/main.tscn").instantiate()
	main.chronicle.path = "user://bonus_card/chronicle.json"
	root.add_child(main)
	await frames()
	var title: String = "[color=#8a5a14][b]Starts at level 2[/b][/color]"   # as main.pool_title says it (Ser Odrane)
	var b: Dictionary = GD.BUILDINGS.filter(func(x): return x.id == "u_shadow")[0]
	for size in [Vector2i(1920, 1080), Vector2i(1280, 800)]:
		root.size = size
		tall = []
		var win := "%dx%d, " % [size.x, size.y]
		main.run = Run.newRun(424242)
		var run: Dictionary = main.run
		# the rewards: two bonuses, one, a count that only climbs, and a count past the last step
		for x in [[1, b.faction, b.element, 2, 2], [3, b.faction, b.element, 4, 4], [5, b.faction, b.element, 6, 6], [1, b.faction, "Fire", 2, 0], [1, "Orcs", b.element, 0, 2],
				[2, b.faction, b.element, 0, 0], [6, b.faction, b.element, 0, 0], [0, "", "", 0, 0]]:
			deck(run, x[0], x[1], x[2])
			run.phase = "reward"; run.at = run.map.floors[0][0].id
			run.offer = Run.makeOffer(run, "win"); run.offer.buildings[0] = b.id; run.offer.rolls[0] = [0, 0]; run.offer.gained = {"crowns": 0, "relic": null}
			main.show_screen("offer", {}, true); await up("offer")
			says(win + "rewards with %d %s %s" % x.slice(0, 3), ([text_of(b.faction, x[3])] if x[3] else []) + ([text_of(b.element, x[4])] if x[4] else []))
		deck(run, 1, b.faction, b.element)
		main.show_screen("offer", {}, true); await up("offer")
		await all_fit(win + "rewards", "", ["", title])
		# a market, with the deal's line under the sheet
		run.phase = "shop"; run.offer = null; run.crowns = 999; run.shop = Run.makeShop(run)
		var k: int = run.shop.items.find_custom(func(i): return i.kind == "building")
		run.shop.items[k].id = b.id
		main.show_screen("shop", {}, true); await up("shop")
		says(win + "a market", [text_of(b.faction, 2), text_of(b.element, 2)])
		await all_fit(win + "a market", "Sale: 20 crowns off.", [""])
		# the starting shop, as a new run opens it
		main.run = Run.newRun(424242); main.go(); await up("start_shop")
		ok(main.screen_name == "start_shop" and lines(shown()).is_empty(), win + "the starting shop says none with no buildings")
		await all_fit(win + "the starting shop", "", [""])
		# co-op rewards, under the team's strip
		main.coop_open()
		var c: Dictionary = Shots.team(2)
		for r in c.runs:
			deck(r, 1, b.faction, b.element)
			r.phase = "reward"; r.offer = Run.makeOffer(r, "win"); r.offer.buildings[0] = b.id; r.offer.gained = {"crowns": 0, "relic": null}
		c.at = c.map.floors[0][0].id; Coop.link(c)
		main._coop_view(Coop.view(c, 0)); await up("offer")
		says(win + "co-op rewards", [text_of(b.faction, 2), text_of(b.element, 2)])
		await all_fit(win + "co-op rewards", "", [""], true)
		main.to_title()
		for i in 2000:
			await process_frame
			if not main.busy and main.screen_name == "title": break
		await frames(4)
	print("bonus_card_test: %d checks, %d failed" % [checks, fails])
	quit(1 if fails else 0)
