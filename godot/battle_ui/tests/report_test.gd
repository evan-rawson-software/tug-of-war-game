# The battle report's one list (godot/battle_ui/battle_report.gd): your tower and every building on a row of their own with all
# their numbers, the same for the enemy, no column nobody has a number in, and everything whole at every size and text size.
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

static func tips(box: Node) -> Array:
	return box.find_children("*", "Control", true, false).map(func(x): return x.tooltip_text.get_slice("\n", 0)).filter(func(t): return t != "")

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
				for i in 3: await process_frame
				var at := who + "%dx%d, text %.2f: " % [sz.x, sz.y, text]
				var mine := rep.find_child("ReportDamage", true, false); var theirs := rep.find_child("EnemyDamage", true, false)
				ok(tips(mine).has("Tower") and tips(theirs).has("Tower"), at + "both towers have a row")
				for d in c.side().loadout:
					if r.rows.any(func(x): return x.def == d): ok(tips(mine).has(d.name), at + "a row for " + d.name)
				ok(tips(mine).has("Damage dealt") and tips(mine).has("Damage taken") and tips(mine).has("Kills"), at + "its columns say what they are")
				ok(not words(rep).has("Other") and not words(rep).has("Damage dealt"), at + "no list by type is left")
				var panel: Control = rep.find_child("Scroll", true, false)
				ok(Rect2(Vector2.ZERO, sz).grow(1).encloses(Rect2(panel.position, panel.size)), at + "the report fits the screen")
				var body: ScrollContainer = rep.find_child("Body", true, false)
				ok(body.get_child(0).size.x <= body.size.x + 1, at + "nothing is cut off at the side")
				ok(rep.main_btn.get_global_rect().end.y <= sz.y, at + "Continue shows")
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
	var rep := open(c, Vector2i(1920, 1080))
	await process_frame
	ok(not tips(rep).has("Healed") and not tips(rep).has("Kills") and tips(rep).has("Damage dealt"), "no column nobody has a number in")
	ok(tips(rep.find_child("ReportDamage", true, false)).any(func(t): return t.begins_with("Bonuses")), "a row for what no building did")
	rep.get_parent().free()
	# a battle left at once: nothing to list, nothing breaks
	var q = Ctl.new(); q.start(q.sample_setup(3), {}); q.quit_battle()
	rep = open(q, Vector2i(1920, 1080))
	await process_frame
	ok(rep.main_btn != null, "a battle left at once still has its report")
	rep.get_parent().free()
	return true
