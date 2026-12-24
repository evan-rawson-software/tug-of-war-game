# Aether on the screens: its tooltip, the counts on cards, sheets, relics and the Turncoat's Oath, the deck, Run history, and the
# battle's own text. The rules are in aether_test.gd. Needs --instant (all.gd gives it).
extends "res://godot/tests/test.gd"

const A := GD.AETHER
var Kit: GDScript       # loaded here: they need the autoloads
var Tile: GDScript
var Tip: GDScript
var Icons: GDScript
var main: Node

func run() -> bool:
	for i in 2: await process_frame
	Kit = load("res://godot/ui/core/kit.gd"); Tile = load("res://godot/ui/core/tile.gd")
	Tip = load("res://godot/ui/core/element_tip.gd"); Icons = load("res://godot/ui/core/icons.gd")
	_tips()
	_cards()
	_relics()
	var steam: Node = root.get_node("SteamService")
	steam.save_dir = "user://aether_ui_test/save"; steam.local_dir = "user://aether_ui_test/steam"
	steam.delete_file("run")
	root.get_node("GameSettings").guide.done = true
	main = load("res://godot/ui/main.tscn").instantiate()
	main.chronicle.path = "user://aether_ui_test/chronicle.json"
	root.add_child(main)
	await _screens()
	await _history()
	_battle()
	main.free()
	return true

func own(id: String, el = null, roll = null) -> Dictionary:
	var e := {"key": "a%d" % randi(), "id": id, "head": 0, "faction": GD.DEF[id].faction, "element": el if el != null else GD.DEF[id].element}
	if roll != null: e.roll = roll
	return e
func def(id: String, el = null) -> Dictionary: return Run.defFor(own(id, el))

func nodes(n: Node, out := []) -> Array:
	out.append(n)
	for c in n.get_children(): nodes(c, out)
	return out
# the counts a card shows, and the small icons before them
func said(c: Node) -> Array: return nodes(c).filter(func(n): return n is Label and n.name.begins_with("Brings")).map(func(n): return n.text)
func small(c: Node) -> Array: return nodes(c).filter(func(n): return n is TextureRect and n.name.begins_with("As")).map(func(n): return str(n.name).trim_prefix("As"))
func tips(c: Node) -> Array: return nodes(c).filter(func(n): return n is Control and n.name == "Element").map(func(n): return n.tooltip_text)
func words(c: Node) -> Array: return nodes(c).filter(func(n): return n is Label).map(func(n): return n.text)

# ---------- the tooltip ----------
func _tips() -> void:
	ok(Tip.line(A, ["Fire"]) == "Aether: strong against all elements (+10% damage), counts as Fire", Tip.line(A, ["Fire"]))
	ok(Tip.line(A, ["Fire", "Frost"]).ends_with("counts as Fire and Frost") and Tip.line(A, ["Fire", "Frost", "Light"]).ends_with("counts as Fire, Frost and Light"), "ties")
	ok(Tip.line(A, []).ends_with("counts as your highest element") and Tip.line(A).ends_with("counts as your highest element"), "no other element, and no run")
	# drawn: what the icon said before, then two lines, with the icons of what it counts for
	for x in [[["Fire"], ["Aether", "Strong against all elements", "+10% damage", "Counts as", "Fire"], 1],
			[["Fire", "Frost"], ["Aether", "Strong against all elements", "+10% damage", "Counts as", "Fire", "and", "Frost"], 2],
			[GD.ELEMENTS, ["Aether", "Strong against all elements", "+10% damage", "Counts as"], 6],
			[[], ["Aether", "Strong against all elements", "+10% damage", "Counts as", "your highest element"], 0]]:
		var v: Control = Tip.view(Tip.line(A, x[0]))
		ok(v != null and words(v) == x[1] and nodes(v).filter(func(n): return n is TextureRect).size() == x[2], "drawn for %s: %s" % [x[0], words(v)])
		v.free()
	var v: Control = Tip.view("Mostly this\n" + Tip.line(A, ["Storm"]) + "\nand that")
	ok(words(v)[0].begins_with("Mostly this") and words(v)[0].ends_with("and that") and words(v)[-1] == "Storm", "its line is found inside a longer text: %s" % [words(v)])
	v.free()
	var bb: String = Tip.bb(A, 16.0, false, ["Fire", "Frost"])
	ok(bb.split("\n").size() == 2 and "+10%" in bb and "e_Fire.svg[/img] Fire and " in bb and bb.ends_with("e_Frost.svg[/img] Frost"), "in the battle's own tooltips: " + bb)
	ok(Tip.bb(A, 16.0, false, []).ends_with("Counts as your highest element"), "and with nothing built yet")
	ok(ResourceLoader.exists("res://godot/battle_ui/icons/e_Aether.svg") and Icons.AETHER_STAR in FileAccess.get_file_as_string("res://godot/battle_ui/icons/e_Aether.svg"), "one drawing for both its icons")
	for x in GD.ELEMENTS + GD.FACTIONS:   # Light was a sun in the shop and a shield in battle
		var f := "res://godot/battle_ui/icons/%s_%s.svg" % ["e" if x in GD.ELEMENTS else "f", x]
		ok(Icons.GLY[x] in FileAccess.get_file_as_string(f), "%s has one drawing, in battle and out" % x)

# ---------- cards and sheets ----------
func _cards() -> void:
	for id in ["o_earth", "e_light"]:   # one that sends units, one aura
		var d := def(id, A)
		var f: String = d.faction
		for x in [   # brings, what a wide card says, its small icons, what a small one says, its icons, what the sheet says, what the tooltip counts it as
				[{f: [0, 1], "Fire": [2, 3]}, ["2 → 3"], ["Fire"], ["2 → 3"], ["Fire"], ["Fire 2 → 3"], "Fire"],
				[{f: [1, 2], "Fire": [2, 3], "Frost": [2, 3]}, ["1 → 2", "2 → 3"], ["Fire", "Frost"], ["1 → 2", "2 → 3"], [], [f + " 1 → 2", "Fire 2 → 3", "Frost 2 → 3"], "Fire and Frost"],
				[{f: [0, 1], "Fire": [1, 2], "Frost": [1, 2], "Storm": [1, 2]}, ["1 → 2"], [], ["1 → 2"], [], ["Fire 1 → 2", "Frost 1 → 2", "Storm 1 → 2"], "Fire, Frost and Storm"],
				[{f: [1, 1], "Fire": [3, 3]}, ["1", "3"], ["Fire"], ["1", "3"], [], [f + " 1", "Fire 3"], "Fire"],
				[{f: [0, 1]}, [], [], [], [], [], "your highest element"]]:
			var wide: Control = Tile.new().setup({"def": d, "width": 196, "brings": x[0]})
			ok(said(wide) == x[1] and small(wide) == x[2], "%s: the card for %s says %s %s" % [id, x[0], said(wide), small(wide)])
			var tight: Control = Tile.new().setup({"def": d, "width": 138, "brings": x[0]})
			ok(said(tight) == x[3] and small(tight) == x[4], "%s: the small card for %s says %s %s" % [id, x[0], said(tight), small(tight)])
			var sheet: Control = Kit.sheet(d, {"brings": x[0], "picture": Icons.element(A)})
			ok(said(sheet) == x[5], "%s: the sheet for %s says %s" % [id, x[0], said(sheet)])
			for c in [wide, tight, sheet]:
				ok(tips(c)[0].ends_with("counts as " + x[6]), "%s: the tooltip for %s says %s" % [id, x[0], tips(c)[0]])
				ok(nodes(c).any(func(n): return n.name == "AetherSky"), id + ": no night sky")
			ok(nodes(wide).any(func(n): return n.name == "AetherLight") and nodes(wide).any(func(n): return n.name == "RollMark"), id + ": its light and its roll's frame together")
			for c in [wide, tight, sheet]: c.free()
		var gone: Control = Tile.new().setup({"def": d, "width": 138, "sold": true})
		ok(not nodes(gone).any(func(n): return n.name == "AetherLight"), id + ": a sold card doesn't shine")
		gone.free()
	# another building that takes your Aether from Frost to Fire: the card its own count, the sheet both
	var b := def("b_fire")
	var brings := {"Beastkin": [0, 1], "Fire": [3, 4], "Frost": [3, 2]}
	var card: Control = Tile.new().setup({"def": b, "width": 138, "brings": brings})
	ok(said(card) == ["3 → 4"] and small(card).is_empty() and not nodes(card).any(func(n): return n.name in ["AetherSky", "AetherLight"]), "the card: %s" % [said(card)])
	var sh: Control = Kit.sheet(b, {"brings": brings})
	ok(said(sh) == ["Fire 3 → 4", "Frost 3 → 2"], "the sheet: %s" % [said(sh)])
	card.free(); sh.free()
	# from none to two at once, with an Aether building that joins it
	card = Tile.new().setup({"def": b, "width": 138, "brings": {"Beastkin": [0, 1], "Fire": [0, 2]}})
	ok(said(card) == ["0 → 2"], "a count your Aether jumps to: %s" % [said(card)])
	card.free()

func _relics() -> void:
	for x in [[{"Fire": [3, 4]}, ["3 → 4"], 0], [{"Fire": [3, 4], "Frost": [3, 2]}, ["3 → 4", "3 → 2"], 2], [{"Frost": [0, 2]}, ["0 → 2"], 0],
			[{"Fire": [2, 3], "Frost": [2, 1], "Storm": [2, 1]}, ["2 → 3"], 0]]:
		var c: Control = Tile.new().setup({"name": "Ember Heart", "width": 138, "brings": x[0]})
		var row: Array = nodes(c).filter(func(n): return n is Label and n.name.begins_with("Brings"))
		ok(said(c) == x[1] and row[0].get_parent().get_children().filter(func(n): return n is TextureRect).size() == x[2], "a relic's card for %s says %s" % [x[0], said(c)])
		c.free()

# ---------- in a run ----------
func _screens() -> void:
	main.run = Run.newRun(11)
	var r: Dictionary = main.run
	r.slots = 4; r.shop = null; r.at = r.map.floors[0][0].id
	for x in [["h_fire"], ["d_fire"], ["u_frost"], ["o_earth", [10, 5, 1]]]: Run.addToPool(r, x[0], x[1] if x.size() > 1 else null)
	var key: String = r.pool[3].key
	ok(Tip.line(A).ends_with("counts as Fire"), "the run says what it counts for now: " + Tip.line(A))
	# a reward: what it would count for once it is yours. A second Frost makes a tie, so the Aether building joins it: 3 at once
	r.phase = "reward"
	r.offer = {"kind": "win", "buildings": ["e_frost", "de_light"], "rolls": [[0, 0], [5, 5, 1]],
		"canSkip": true, "skipValue": 20, "gained": {"crowns": 20, "relic": null}}
	main.go()
	await process_frame
	ok(said(main.screen.shelf.tile(0)) == ["1 → 3"] and said(main.screen.shelf.tile(1)) == ["3 → 4"], "the reward's cards: %s, %s" % [said(main.screen.shelf.tile(0)), said(main.screen.shelf.tile(1))])
	# the sky drifts, and stands still with Calm effects on
	var gs: Node = root.get_node("GameSettings")
	var sky: Control = nodes(main.screen.shelf.tile(1)).filter(func(n): return n.name == "AetherSky")[0]
	var flows := []
	for on in [false, true, false]:
		gs.access.calm = on
		gs.changed.emit("access")
		flows.append(sky.material.get_shader_parameter("flow"))
	ok(flows == [1.0, 0.0, 1.0], "Calm effects hold the sky still: %s" % [flows])
	# with a full deck it stands beside yours in the deck window, still Aether
	r.slots = r.pool.size() - int(Run.DECK().size)
	main.screen._take_building(1)
	ok(main.deck_window()._new.def.element == A and said(main.deck_window()._new) == ["3 → 4"], "an Aether building waiting for a swap stays Aether")
	main.deck_window().free(); r.slots = 4
	# the Turncoat's Oath: Aether is what it is now, never what it can become
	r.offer = null; r.phase = "event"
	r.event = {"kind": "retag", "title": "The Turncoat's Oath", "keys": r.pool.map(func(e): return e.key), "tags": GD.FACTIONS + GD.ELEMENTS}
	main.go()
	await process_frame
	var s: Node = main.screen
	ok(not nodes(s).any(func(n): return n.name == "Tag_Aether"), "no Aether in another building's list")
	s._set_pick({"key": key, "axis": null, "tag": null})
	await process_frame
	var b: Button = s._side.find_child("Tag_Aether", true, false)
	ok(b != null and b.disabled and said(b) == ["3"], "its own row says what it is and counts for: %s" % [said(b) if b else null])
	ok(said(s._side.find_child("Tag_Fire", true, false)) == ["3"] and said(s._side.find_child("Tag_Frost", true, false)) == ["1 → 2"], "what Fire and Frost would bring")
	s._set_pick({"key": key, "axis": "element", "tag": "Frost"})
	await process_frame
	b = s._side.find_child("Tag_Aether", true, false)
	ok(said(b) == ["3 → 2"] and "→" in words(s._side), "and what is lost: %s" % [said(b)])
	# the Hollow Star: a building before and after, what it will count for, the bonus that switches on, and the health it costs
	var was: Array = r.pool
	r.pool = [own("h_fire"), own("d_fire"), own("u_frost"), own("o_earth", null, [15, 10]), own("b_fire", A)]
	r.eventsMet = []
	r.event = Run.eventFor(r, {"kind": "star", "title": GD.RUN.STAR.name})
	main.go()
	await process_frame
	s = main.screen
	ok(s._shelf.items.size() == 4 and s._keys == r.pool.slice(0, 4).map(func(e): return e.key), "all but the one that is Aether already")
	ok(not s._ok.disabled, "it can be taken")
	s._shelf.select(3, true)
	await process_frame
	await process_frame
	var box: Control = s._shelf.inspector
	var both: Control = nodes(box).filter(func(n): return n.name == "BeforeAfter")[0]
	var tip: Array = both.get_children().filter(func(n): return "strong against" in n.tooltip_text).map(func(n): return n.tooltip_text)
	ok(tip.size() == 2 and "Earth" in tip[0] and "Aether" in tip[1] and "counts as Fire" in tip[1], "Earth before, Aether after: %s" % [tip])
	ok(nodes(both).filter(func(n): return n.name == "AetherSky").size() == 1, "one of the two pictures has the sky")
	ok(said(box) == ["Fire 3 → 4", "Earth 1 → 0"], "the counts that move: %s" % [said(box)])
	ok(nodes(box).any(func(n): return n is RichTextLabel and n.text.contains("All your units")), "and the bonus at 4")
	var hp: float = GD.DEF.o_earth.unit.hp
	var deal := func() -> Array: return nodes(main.screen._shelf.inspector).filter(func(n): return n.name == "Deal")[0].get_children()
	var terms: Array = deal.call()
	ok(terms.map(func(l): return l.text) == ["Health %d → %d" % [roundi(hp * 1.15), roundi(hp * (115 - Run.starCost()) / 100.0)], "+10% damage against all"], "what it costs and what it gains: %s" % [terms.map(func(l): return l.text)])
	ok(terms[0].get_theme_font_size("font_size") == terms[1].get_theme_font_size("font_size") and terms[0].get_theme_color("font_color").r > 0.6 and terms[1].get_theme_color("font_color").g > 0.4, "one as big as the other, in red and green")
	ok(is_equal_approx(terms[0].global_position.y, terms[1].global_position.y), "side by side")
	ok("\n".join(words(box)).count("against all") == 1 and "Counts as" in words(box), "the gain is said once: %s" % [words(box)])
	s._shelf.select(0, true)
	await process_frame
	await process_frame
	ok(said(box) == ["Fire 3", "Frost 1 → 3", "Earth 1 → 3"], "one of two Fire ties it with the others, and two Aether count for each: %s" % [said(box)])
	r.pool.append(own("e_light"))   # an aura has no health to give: half as much of its effect
	r.event = Run.eventFor(r, {"kind": "star", "title": GD.RUN.STAR.name})
	main.go()
	await process_frame
	main.screen._shelf.select(4, true)
	await process_frame
	await process_frame
	ok(deal.call().map(func(l): return l.text) == ["Damage +15%% → +%s" % Kit.CT.pct1(0.15 * (1 - Run.starCost() / 200.0))], "an aura says what it loses of its effect, and claims no damage: it hits nobody")
	ok(not nodes(main.screen._shelf.inspector).any(func(n): return n is Label and "against all" in n.text), "nor does its sheet")
	r.pool = was
	r.event = null

func _history() -> void:
	var r: Dictionary = main.run
	var C: GDScript = load("res://godot/ui/core/chronicle.gd")
	r.pool.append(own("e_light", A)); r.pool.append(own("d_storm", A))
	ok(C._most_of(r.pool, "element") == "Fire" and C._most_of([own("h_fire", A)], "element") == "", "a run's main element is one of the six, or none")
	main.chronicle.clear_all()
	main.chronicle.start_run(r)
	C.snapshot(main.chronicle.store.active, r)
	ok(main.chronicle.store.active.pool[3].element == A, "the record keeps it")
	r.result = "won"
	main.chronicle.end_run(r)
	ok(main.chronicle.store.totals.wins_by_element == {"Fire": 1}, "a win counts for Fire: %s" % main.chronicle.store.totals.wins_by_element)
	main.show_screen("history")
	await process_frame
	var said_ := nodes(main.screen).filter(func(n): return n is Control and n.tooltip_text.contains(", " + A)).size()
	ok(said_ == 3, "its deck list shows which are Aether: %d" % said_)
	# a run of nothing else has no main element to show
	main.run.pool = [own("h_fire", A)]
	main.chronicle.clear_all(); main.chronicle.start_run(main.run)
	C.snapshot(main.chronicle.store.active, main.run)
	main.show_screen("history")
	await process_frame
	ok(main.screen_name == "history", "Run history opens")

# ---------- in battle ----------
func _battle() -> void:
	var ctl = load("res://godot/battle_ui/battle_controller.gd").new()
	var ids := [def("h_fire").id, def("e_frost").id, def("o_earth", A).id]
	ctl.start({"playerIds": ids, "enemy": Sim.rollEnemy(3), "opts": {}})
	ctl.st.sides[0].gold = 1e6
	for id in ids:
		var at = spot(ctl.st.sides[0], GD.DEF[id])
		ok(at != null and Sim.place(ctl.st, 0, id, at[0], at[1], at[2]) != null, "placed " + id)
	var lines: Array = ctl.bonus_lines(ctl.side())
	ok(not lines.any(func(l): return l.tag == A) and lines.filter(func(l): return l.tag in ["Fire", "Frost"]).all(func(l): return l.count == 2 and l.level == 2), "the bonus list has the six only")
	var u := Sim.makeUnit(ctl.st, 0, GD.DEF[ids[2]].unit, 5.0, ctl.st.sides[0].placed[2].uid, "Orcs", A, false)
	ctl.st.units.append(u)
	ctl.sel_unit = u.id
	var info: Dictionary = ctl.unit_info()
	ok(info.element == A and info.top == ["Fire", "Frost"], "a chosen unit says what it counts for")
	if ctl is Node: ctl.free()
