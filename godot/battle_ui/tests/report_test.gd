# The battle report (godot/battle_ui/battle_report.gd): your base and the enemy's side by side, each with one list: the tower and every
# building on a row of their own with all their numbers, no column nobody has a number in, and everything whole at every size and text size.
# Every icon, number and bar has a tooltip, a controller reaches all of them, and none leaves the screen.
# Run: godot --headless --path . -s godot/battle_ui/tests/report_test.gd
extends "res://godot/tests/test.gd"

const Ctl := preload("res://godot/battle_ui/battle_controller.gd")
const Report := preload("res://godot/battle_ui/battle_report.gd")
const UI := preload("res://godot/battle_ui/ui_skin.gd")

# a battle of a few rounds with every building of both decks standing
func fought(coop := false):
	var c = Ctl.new()
	var setup: Dictionary = c.sample_setup(5)
	if coop: setup.opts["coop"] = [{"ids": ["o_fire", "u_earth", "de_shadow", "e_light", "o_frost", "h_storm"], "enemy": Sim.rollEnemy(31), "player": {}, "foe": {}}]
	c.start(setup, {})
	for s in c.st.sides:
		s.towerHp = 20000.0; s.towerMaxHp = 20000.0; s.gold = 30000.0
		for at in GD.UNLOCK_ORDER: s.unlocked[at] = true
		for d in s.loadout.duplicate():
			for at in s.unlocked.keys():
				if Sim.place(c.st, s.idx, d.id, at.x, at.y) != null: break
	while c.st.phase != "over" and c.st.round <= 4:
		Sim.startRound(c.st)
		while c.st.phase == "combat": Sim.tick(c.st, GD.CFG.dt)
	c.st.phase = "over"; c.st.winner = 1
	return c

func open(c, sz: Vector2i, text := 1.0) -> Control:
	UI.text_k = text
	UI.set_screen(Vector2(sz), sz.y)
	var vp := SubViewport.new(); vp.size = sz; root.add_child(vp)
	var rep = Report.new(); vp.add_child(rep)
	rep.open(c, false)
	return rep

static var _tags := RegEx.create_from_string("\\[/?(b|color|img)[^\\]]*\\][^\\[]*(?=\\[/img\\])|\\[[^\\]]*\\]")
static func plain(t: String) -> String: return _tags.sub(t, "", true)

# the first line of every tooltip in it
static func tips(box: Node) -> Array:
	return box.find_children("*", "Control", true, false).filter(func(x): return x.has_meta("text")).map(func(x): return plain(x.get_meta("text")).get_slice("\n", 0))

# every icon, number and bar that shows, and has no tooltip on it or round it
static func dumb(rep: Control) -> Array:
	var out := []
	for x in rep.find_child("Scroll", true, false).find_children("*", "Control", true, false):
		if not (x is Label or x is RichTextLabel or x is TextureRect or x.get_script() != null and x.get("f") != null) or x is Button: continue
		if x.name == "Title" or x is Label and x.text == "" or x.get_parent() is ScrollContainer: continue
		var up: Node = x
		while up != rep and not up.has_meta("text") and not up is Button: up = up.get_parent()
		if up == rep: out.append(str(x.name) + (" " + x.text if x is Label else ""))
	return out

func spots(rep: Control) -> Array:
	return rep.find_children("Spot", "Control", true, false)

# what a controller's D-pad gets to from the button
func reached(rep: Control) -> Dictionary:
	var seen := {rep.main_btn: true}
	var next: Array = [rep.main_btn]
	while next.size():
		var at: Control = next.pop_back()
		for side in [SIDE_TOP, SIDE_BOTTOM, SIDE_LEFT, SIDE_RIGHT]:
			var to: Control = at.find_valid_focus_neighbor(side)
			if to != null and not seen.has(to): seen[to] = true; next.append(to)
	return seen

func words(box: Node) -> Array:
	return box.find_children("*", "Label", true, false).map(func(l): return l.text)

func run() -> bool:
	await process_frame
	for coop in [false, true]:
		var who := "co-op: " if coop else ""
		var c = fought(coop)
		var r: Dictionary = c.report()
		ok(r.rows.size() == c.side().placed.size(), who + "every building of yours has its numbers")
		for i in range(1, r.rows.size()): ok(r.rows[i].dmg <= r.rows[i - 1].dmg, who + "by damage")
		ok(r.towers[0].dmg > 0.0 or r.towers[1].dmg > 0.0, who + "the towers shot")
		var shots := 0.0
		for s in c.st.sides: if s.team == 0: shots += s.towerCount.counts()[0]
		ok(absf(shots - r.towers[0].dmg) < 0.01, who + "partners share the tower's row")
		ok(absf(r.towers[0].taken - (c.side().towerMaxHp - c.side().towerHp)) < 1.0, who + "what the tower took is the life it lost (%.0f)" % r.towers[0].taken)
		for sz in [Vector2i(1920, 1080), Vector2i(1728, 1080)]:
			for text in [1.0, 1.15, 1.3]:
				var rep := open(c, sz, text)
				await create_timer(0.5).timeout   # it has come in
				var at := who + "%dx%d, text %.2f: " % [sz.x, sz.y, text]
				var mine := rep.find_child("ReportDamage", true, false); var theirs := rep.find_child("EnemyDamage", true, false)
				ok((mine.get_child(0).get_child(0).text == "You" if coop else words(mine)[0] == "Your base") and words(theirs)[0] == "Enemy base", at + "both sides say whose base it is")
				ok(rep.find_child("YourBoard", true, false) != null and rep.find_child("EnemyBoard", true, false) != null, at + "both bases show")
				ok(tips(mine).has("Your team's tower" if coop else "Your tower") and tips(theirs).has("Enemy tower"), at + "both towers have a row")
				for d in c.side().loadout:
					if r.rows.any(func(x): return x.def == d): ok(tips(mine).any(func(t): return t.begins_with(d.name)), at + "a row for " + d.name)
				for b in [mine, theirs]:   # as in the battle's list: factions, a line, elements
					var tags: Array = b.find_child("Bonuses", true, false).get_children().map(func(x): return "line" if x.name == "Line" else "f" if plain(x.get_meta("text")).get_slice("   ", 1).get_slice(" ×", 0).get_slice("\n", 0) in GD.FACTIONS else "e")
					var want := tags.filter(func(t): return t == "f") + (["line"] if "f" in tags and "e" in tags else []) + tags.filter(func(t): return t == "e")
					ok(tags == want and tags.size() > 0, at + "bonuses: factions first, then elements (%s)" % [tags])
				ok(dumb(rep).is_empty(), at + "no tooltip: %s" % [dumb(rep)])
				var bars := [mine, theirs].map(func(b): return b.find_children("*", "GridContainer", true, false)[0]).map(func(g): return g.get_child(g.columns + 1).size.x)
				ok(absf(bars[0] - bars[1]) < 1.0, at + "the bars of both sides are as long, so their scale is the same (%s)" % [bars])
				ok(tips(mine).has("Damage dealt") and tips(mine).has("Damage taken") and tips(mine).has("Kills"), at + "its columns say what they are")
				ok(not words(rep).has("Other") and not words(rep).has("Damage dealt"), at + "no list by type is left")
				var panel: Control = rep.find_child("Scroll", true, false)
				ok(Rect2(Vector2.ZERO, sz).grow(1).encloses(Rect2(panel.position, panel.size)), at + "the report fits the screen")
				var body: ScrollContainer = rep.find_child("Body", true, false)
				ok(body.get_child(0).size.x <= body.size.x + 1, at + "nothing is cut off at the side")
				ok(rep.main_btn.get_global_rect().end.y <= sz.y, at + "Continue shows")
				rep.get_parent().free()
	UI.text_k = 1.0
	# every tooltip a controller can open is reached and stays on the screen, the Steam Deck's too, with the largest text; and so does the mouse's
	for coop in [false, true]:
		for text in [1.0, 1.3]:
			var c3 = fought(coop)
			var rep := open(c3, Vector2i(1728, 1080), text)
			for i in 40: await process_frame
			await create_timer(0.5).timeout   # it has come in
			var seen := reached(rep)
			ok(spots(rep).size() > 20, "tooltips for a controller (%d)" % spots(rep).size())
			for s in spots(rep): ok(seen.has(s), "a controller reaches %s" % plain(s.get_meta("text")).get_slice("\n", 0))
			for x in rep.find_children("*", "Control", true, false).filter(func(y): return y.has_meta("text") and y.name != "Spot"):
				x.mouse_entered.emit()
				await process_frame; await process_frame
				var tp: Control = rep.find_child("Tip", false, false)
				var name_ := plain(x.get_meta("text")).get_slice("\n", 0)
				ok(tp.visible and Rect2(0, 0, 1728, 1080).encloses(tp.get_global_rect()), "%s's tooltip is on the screen (%s)" % [name_, tp.get_global_rect()])
				ok(plain(x.get_meta("text")).length() < 420, name_ + "'s tooltip is short")
				x.mouse_exited.emit()
				ok(not tp.visible, name_ + "'s tooltip goes with the mouse")
			rep.get_parent().free()
	UI.text_k = 1.0
	# a controller reaches the rows from the button: each says its name, and the list follows
	var cc = fought()
	var rp := open(cc, Vector2i(1728, 1080))
	for i in 3: await process_frame
	ok(rp.main_btn.has_focus(), "the focus starts on the button that goes on")
	var up: Control = rp.main_btn.find_valid_focus_neighbor(SIDE_TOP)
	ok(up != null and up.has_meta("text"), "up from the button is a row")
	if up != null and up.has_meta("text"):
		up.grab_focus()
		for i in 3: await process_frame
		var tp: Control = rp.find_child("Tip", false, false)
		ok(tp != null and tp.visible and tp.get_child(0).text == up.get_meta("text") and tp.get_child(0).text != "", "which says its name")
		ok(rp.find_child("Body", true, false).get_global_rect().grow(2).encloses(up.get_global_rect()), "and is in view")
		var seen := {}
		var at_row: Control = up
		while at_row != null and at_row.has_meta("text") and not seen.has(at_row): seen[at_row] = true; at_row = at_row.find_valid_focus_neighbor(SIDE_TOP)
		ok(seen.size() >= 3, "the rows above it follow")
		rp.main_btn.grab_focus()
		await process_frame
		ok(not tp.visible, "and it goes when the focus does")
	rp.get_parent().free()
	# a column that is nothing for everyone isn't there, and a building sold leaves its units' work in the row for the rest
	var c = fought()
	for s in c.st.sides:
		for b in s.placed + [s.towerCount, s.restCount]: b.healed = 0.0; b.kills = 0
	c.side().restCount.dmgDone = 500.0
	c.side().tagCount.Tidefolk.dmgDone = 300.0
	var gone = Sim.Building.new(); gone.def = GD.DEF.u_shadow; gone.dmgDone = 200.0; c.side().sold.append(gone)
	var twice = Sim.Building.new(); twice.def = gone.def; twice.dmgDone = 50.0; c.side().sold.append(twice)
	var rep := open(c, Vector2i(1920, 1080))
	await process_frame
	ok(not tips(rep).any(func(x): return x.contains("copies, added together") and x.begins_with(gone.def.name)), "one building sold twice isn't two copies")
	ok(not tips(rep).has("Healing") and not tips(rep).has("Kills") and tips(rep).has("Damage dealt"), "no column nobody has a number in")
	ok(tips(rep.find_child("ReportDamage", true, false)).any(func(t): return t.begins_with("Bonuses")), "a row for what no building did")
	for t in ["Rising Tide", GD.DEF.u_shadow.name]: ok(tips(rep.find_child("ReportDamage", true, false)).any(func(x): return x.begins_with(t)), "and one for " + t)
	rep.get_parent().free()
	# the enemy's list shows its buildings in the enemy's colour (Evan, 2026-12-26: "Yes, make them red"), never your list's pictures
	var same: Dictionary = c.foe().placed[0].def
	c.side().placed[0].def = same
	rep = open(c, Vector2i(1920, 1080))
	await process_frame
	var pics := ["ReportDamage", "EnemyDamage"].map(func(b): return rep.find_child(b, true, false).find_children("Row*", "Control", true, false).filter(func(x): return plain(x.get_meta("text")).begins_with(same.name)).map(func(x): return x.get_child(0).texture))
	ok(pics[0].size() == 1 and pics[1].size() == 1 and pics[0][0] != pics[1][0], "a building both have shows in each side's own colour")
	rep.get_parent().free()
	# a battle left at once: nothing to list, nothing breaks
	var q = Ctl.new(); q.start(q.sample_setup(3), {}); q.quit_battle()
	rep = open(q, Vector2i(1920, 1080))
	await process_frame
	ok(rep.main_btn != null, "a battle left at once still has its report")
	rep.get_parent().free()
	return true
