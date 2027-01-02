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
# the counts a card shows
func said(c: Node) -> Array: return nodes(c).filter(func(n): return n is Label and n.name.begins_with("Brings")).map(func(n): return n.text)
func tips(c: Node) -> Array: return nodes(c).filter(func(n): return n is Control and n.name == "Element").map(func(n): return n.tooltip_text)
func words(c: Node) -> Array: return nodes(c).filter(func(n): return n is Label).map(func(n): return n.text)

# ---------- the tooltip ----------
func _tips() -> void:
	ok(Tip.line(A) == "Aether: strong against all elements (+10% damage)", Tip.line(A))
	var v: Control = Tip.view("Mostly this\n" + Tip.line(A) + "\nand that")
	ok(words(v)[0].begins_with("Mostly this") and words(v)[0].ends_with("and that") and words(v).slice(1) == ["Strong against all elements", "+10% damage"], "its line is found inside a longer text: %s" % [words(v)])
	v.free()
	ok(Tip.bb(A) == "Strong against all elements [color=#9fe0a0]+10%[/color]" and not "color" in Tip.bb(A, 16.0, false, true), "in the battle's own tooltips: " + Tip.bb(A))
	ok(ResourceLoader.exists("res://godot/battle_ui/icons/e_Aether.svg") and Icons.AETHER_STAR in FileAccess.get_file_as_string("res://godot/battle_ui/icons/e_Aether.svg"), "one drawing for both its icons")
	for x in GD.ELEMENTS + GD.FACTIONS:   # Light was a sun in the shop and a shield in battle
		var f := "res://godot/battle_ui/icons/%s_%s.svg" % ["e" if x in GD.ELEMENTS else "f", x]
		ok(Icons.GLY[x] in FileAccess.get_file_as_string(f), "%s has one drawing, in battle and out" % x)

# ---------- cards and sheets ----------
func _cards() -> void:
	for id in ["o_earth", "e_light"]:   # one that sends units, one aura
		var d := def(id, A)
		var f: String = d.faction
		for x in [   # brings, what a card says, what the sheet says
				[{f: [0, 1], A: [0, 1]}, ["0 → 1"], ["Aether 0 → 1"]],
				[{f: [1, 2], A: [1, 2]}, ["1 → 2", "1 → 2"], [f + " 1 → 2", "Aether 1 → 2"]],
				[{f: [0, 1], A: [2, 3]}, ["2 → 3"], ["Aether 2 → 3"]],
				[{f: [1, 1], A: [1, 1]}, ["1", "1"], [f + " 1", "Aether 1"]]]:
			var wide: Control = Tile.new().setup({"def": d, "width": 196, "brings": x[0]})
			var tight: Control = Tile.new().setup({"def": d, "width": 138, "brings": x[0]})
			for c in [wide, tight]: ok(said(c) == x[1], "%s: the card for %s says %s" % [id, x[0], said(c)])
			var sheet: Control = Kit.sheet(d, {"brings": x[0], "picture": Icons.element(A)})
			ok(said(sheet) == x[2], "%s: the sheet for %s says %s" % [id, x[0], said(sheet)])
			ok(not nodes(sheet).any(func(n): return n is RichTextLabel and GD.BONUS_INFO.Aether.slice(0, 3).any(func(t): return t in n.text)), "%s: the sheet for %s leaves the bonus to the count's tooltip" % [id, x[0]])
			for c in [wide, tight, sheet]:
				ok(tips(c)[0] == Tip.line(A), "%s: the tooltip for %s says %s" % [id, x[0], tips(c)[0]])
				ok(nodes(c).any(func(n): return n.name == "AetherSky"), id + ": no night sky")
			ok(nodes(wide).any(func(n): return n.name == "AetherLight") and nodes(wide).any(func(n): return n.name == "RollMark"), id + ": its light and its roll's frame together")
			for c in [wide, tight, sheet]: c.free()
		var gone: Control = Tile.new().setup({"def": d, "width": 138, "sold": true})
		ok(not nodes(gone).any(func(n): return n.name == "AetherLight"), id + ": a sold card doesn't shine")
		gone.free()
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
	for x in [["h_fire"], ["d_fire"], ["u_frost"], ["o_earth", [6, 3, 1]]]: Run.addToPool(r, x[0], x[1] if x.size() > 1 else null)
	var key: String = r.pool[3].key
	# a reward: a second Frost, and a second Aether
	r.phase = "reward"
	r.offer = {"kind": "win", "buildings": ["e_frost", "de_light"], "rolls": [[0, 0], [5, 5, 1]],
		"canSkip": true, "skipValue": 20, "gained": {"crowns": 20, "relic": null}}
	main.go()
	await process_frame
	ok(said(main.screen.shelf.tile(0)) == ["1 → 2"] and said(main.screen.shelf.tile(1)) == ["1 → 2"], "the reward's cards: %s, %s" % [said(main.screen.shelf.tile(0)), said(main.screen.shelf.tile(1))])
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
	ok(main.deck_window()._new.def.element == A and said(main.deck_window()._new) == ["1 → 2"], "an Aether building waiting for a swap stays Aether")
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
	ok(b != null and b.disabled and said(b) == ["1"], "its own row says what it is and its count: %s" % [said(b) if b else null])
	ok(said(s._side.find_child("Tag_Fire", true, false)) == ["2 → 3"] and said(s._side.find_child("Tag_Frost", true, false)) == ["1 → 2"], "what Fire and Frost would bring")
	s._set_pick({"key": key, "axis": "element", "tag": "Frost"})
	await process_frame
	b = s._side.find_child("Tag_Aether", true, false)
	ok(said(b) == ["1 → 0"] and "→" in words(s._side), "and what is lost: %s" % [said(b)])
	# the Hollow Star: a building before and after, its count, the bonus that switches on, and the health it costs
	var was: Array = r.pool
	r.pool = [own("h_fire"), own("d_fire"), own("u_frost"), own("o_earth", null, [9, 6]), own("b_fire", A)]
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
	ok(tip.size() == 2 and "Earth" in tip[0] and "Aether" in tip[1] and not "counts as" in tip[1], "Earth before, Aether after: %s" % [tip])
	ok(nodes(both).filter(func(n): return n.name == "AetherSky").size() == 1, "one of the two pictures has the sky")
	ok(said(box) == ["Aether 1 → 2", "Earth 1 → 0"], "the counts that move: %s" % [said(box)])
	ok(not nodes(box).any(func(n): return n is RichTextLabel and n.text.contains("All your units")) and nodes(box).any(func(n): return n.name == "BringsAether" and "All your units" in n.tooltip_text), "the bonus at 2 is in the count's tooltip, not on the sheet")
	var hp: float = GD.DEF.o_earth.unit.hp
	var deal := func() -> Array: return nodes(main.screen._shelf.inspector).filter(func(n): return n.name == "Deal")[0].get_children()
	var terms: Array = deal.call()
	ok(terms.map(func(l): return l.text) == ["Health %d → %d" % [roundi(hp * 1.09), roundi(hp * (109 - Run.starCost()) / 100.0)], "+10% damage against all"], "what it costs and what it gains: %s" % [terms.map(func(l): return l.text)])
	ok(terms[0].get_theme_font_size("font_size") == terms[1].get_theme_font_size("font_size") and terms[0].get_theme_color("font_color").r > 0.6 and terms[1].get_theme_color("font_color").g > 0.4, "one as big as the other, in red and green")
	ok(is_equal_approx(terms[0].global_position.y, terms[1].global_position.y), "side by side")
	ok("\n".join(words(box)).count("against all") == 1, "the gain is said once: %s" % [words(box)])
	s._shelf.select(0, true)
	await process_frame
	await process_frame
	ok(said(box) == ["Aether 1 → 2", "Fire 2 → 1"], "one of two Fire, which breaks that bonus: %s" % [said(box)])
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
	ok(C._most_of(r.pool, "element") == A and C._most_of(r.pool.slice(0, 3), "element") == "Fire", "a run's main element can be Aether")
	main.chronicle.clear_all()
	main.chronicle.start_run(r)
	C.snapshot(main.chronicle.store.active, r)
	ok(main.chronicle.store.active.pool[3].element == A, "the record keeps it")
	r.result = "won"
	main.chronicle.end_run(r)
	ok(main.chronicle.store.totals.wins_by_element == {A: 1}, "a win counts for it: %s" % main.chronicle.store.totals.wins_by_element)
	main.show_screen("history")
	await process_frame
	var said_ := nodes(main.screen).filter(func(n): return n is Control and n.tooltip_text.contains(", " + A)).size()
	ok(said_ == 3, "its deck list shows which are Aether: %d" % said_)
	# a run of nothing else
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
	var l: Dictionary = lines.filter(func(x): return x.tag == A)[0]
	ok(l.name == "Starlight" and l.count == 1 and l.level == 1 and l.next == 2 and GD.BONUS_INFO[A].slice(1).all(func(t): return t in l.tip), "the bonus list has it: %s" % l)
	ok(lines.filter(func(x): return x.tag in ["Fire", "Frost"]).all(func(x): return x.count == 1 and x.level == 0), "and the others by themselves")
	var u := Sim.makeUnit(ctl.st, 0, GD.DEF[ids[2]].unit, 5.0, ctl.st.sides[0].placed[2].uid, "Orcs", A, false)
	ctl.st.units.append(u)
	ctl.sel_unit = u.id
	var info: Dictionary = ctl.unit_info()
	ok(info.element == A, "a chosen unit says what it is")
	if ctl is Node: ctl.free()
