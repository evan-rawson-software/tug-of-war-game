# The end of a run (src/run-ui.js renderEnd): Run won or Run lost over the fallen tower, the battles won and lost,
# lives and crowns left, the crowns earned and floors climbed, the tower bonus, the final deck, the relics and the road
# (the run's log). Title or New run.
extends "res://godot/ui/core/screen.gd"

var _new: Button

func music() -> String: return "victory" if main.run.get("result") == "won" else "defeat"

func enter(_d := {}) -> void:
	var run: Dictionary = main.run
	var won: bool = run.get("result") == "won"
	var bt: Dictionary = run.get("battles", {"won": 0, "lost": 0})
	var foe = null
	for row in run.map.floors:
		for n in row:
			if n.type == "boss" and n.get("enemy") != null: foe = n.enemy.factions[0]
	main.stage.show_scene("end", {"won": won, "foe": foe}, "end%d%s" % [int(run.seed), won])
	main.save_run()   # a finished run removes the save
	var top := Kit.vbox(4)
	top.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE)
	top.offset_top = 30; top.offset_bottom = 240
	var t := Kit.label("Run won" if won else "Run lost", "Title", false, HORIZONTAL_ALIGNMENT_CENTER)
	t.add_theme_font_size_override("font_size", 110)
	if not won: t.add_theme_color_override("font_color", Color("#e8a090"))
	top.add_child(t)
	top.add_child(Kit.label("The boss has fallen." if won else ("The boss held." if int(run.lives) > 0 else "No lives left."), "Subhead", false, HORIZONTAL_ALIGNMENT_CENTER))
	add_child(top)
	if not Kit.calm():
		t.pivot_offset = Vector2(960, 60)
		t.scale = Vector2(1.4, 1.4); t.modulate.a = 0
		var tw := create_tween().set_parallel()
		tw.tween_property(t, "scale", Vector2.ONE, 0.5).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		tw.tween_property(t, "modulate:a", 1.0, 0.3)
	# the numbers, on a parchment board at the left
	var board := Kit.panel("Parchment")
	board.set_anchors_and_offsets_preset(Control.PRESET_LEFT_WIDE)
	board.offset_left = 60; board.offset_right = 760; board.offset_top = 260; board.offset_bottom = -150
	add_child(board)
	var v := Kit.vbox(12)
	board.add_child(v)
	var g := GridContainer.new(); g.columns = 2
	g.add_theme_constant_override("h_separation", 40); g.add_theme_constant_override("v_separation", 8)
	for s in [["Battles won", str(int(bt.won))], ["Battles lost", str(int(bt.lost))], ["Lives left", "%d of %d" % [int(run.lives), int(Run.CFG().lives)]], ["Crowns left", str(int(run.crowns))]]:
		var c := Kit.vbox(0)
		c.add_child(Kit.label(s[0], "InkSmall"))
		var val := Kit.label(s[1], "InkHeading")
		val.add_theme_font_size_override("font_size", 44)
		c.add_child(val)
		g.add_child(c)
	v.add_child(g)
	var mid_line := ""
	for id in run.visited:
		var nd = Run.node(run, id)
		if nd != null and nd.type == "midboss":
			mid_line = " Mid-run boss: %s." % ("beaten" if int(run.get("stats", {}).get("midbossWon", 0)) > 0 else "not beaten")
	v.add_child(Kit.label("Crowns earned in the run: %d. Floors climbed: %d of %d.%s" % [int(run.get("stats", {}).get("crownsEarned", 0)), run.visited.size(), run.map.floors.size(), mid_line], "Ink", true))
	if main.tower_line() != "": v.add_child(Kit.label(main.tower_line(), "Ink", true))
	v.add_child(Kit.label("Relics (%d)" % run.relics.size(), "InkHeading"))
	var rr := Kit.hbox(8)
	for id in run.relics:
		var r = Run.RELIC(id)
		rr.add_child(Kit.icon(Icons.relic(id, 96), 48, Run.describeRelic(id)))
	if run.relics.is_empty(): rr.add_child(Kit.label("None", "InkSmall"))
	v.add_child(rr)
	# the final deck and the road, on the right
	var right := Kit.panel("Parchment")
	right.set_anchors_and_offsets_preset(Control.PRESET_RIGHT_WIDE)
	right.offset_left = -820; right.offset_right = -60; right.offset_top = 260; right.offset_bottom = -150
	add_child(right)
	var sc := ScrollContainer.new()
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	right.add_child(sc)
	var rv := Kit.vbox(10)
	rv.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sc.add_child(rv)
	rv.add_child(Kit.label("Final deck (%d)" % run.pool.size(), "InkHeading"))
	var pg := GridContainer.new(); pg.columns = 2
	pg.add_theme_constant_override("h_separation", 16)
	for p in run.pool:
		var d = Run.defFor(p)
		var row := Kit.hbox(8)
		row.add_child(Kit.icon(main.pictures.picture(d), 56))
		row.add_child(Kit.rich("[b]%s[/b]%s\n[color=#6b5638]%s · %s · %s[/color]" % [GD.DEF[p.id].name, ("  Head start +%d" % int(p.head)) if int(p.get("head", 0)) else "", p.faction, p.element, d.rarity], "InkRich"))
		row.get_child(1).custom_minimum_size.x = 300
		pg.add_child(row)
	rv.add_child(pg)
	if not run.log.is_empty():
		rv.add_child(Kit.label("The road", "InkHeading"))
		var lines := ""
		for l in run.log: lines += "• " + str(l) + "\n"
		rv.add_child(Kit.label(lines.strip_edges(), "InkSmall", true))
	if main.coop != null:   # co-op: the team's run (src/run-ui.js renderEnd's co-op line), then out of the room
		var c: Dictionary = run.coop
		var team := []
		for i in c.names.size(): team.append(str(c.names[i]) + (" (left)" if c.away[i] else ""))
		top.add_child(Kit.label("The team: " + ", ".join(team), "Sub", true, HORIZONTAL_ALIGNMENT_CENTER))
		_new = Kit.btn("Leave the room", "gold", main.coop_leave, "main")
		_new.custom_minimum_size = Vector2(360, 76)
		action_bar([_new])
		return
	_new = Kit.btn("New run", "gold", main.new_run, "main")
	_new.custom_minimum_size = Vector2(300, 76)
	action_bar([Kit.btn("Title", "", main.to_title, "back"), _new])

func on_back() -> bool:
	main.to_title()
	return true

func default_focus() -> Control:
	return _new
