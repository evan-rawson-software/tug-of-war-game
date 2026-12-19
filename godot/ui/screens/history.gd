# Run history (docs/chronicle.md; src/chronicle.js render): Runs (every run, newest first, the run in progress on top;
# choose one for its battles) and Totals (lifetime counts, bests and feats, wins by faction and element, the
# buildings you bring most). LB/RB switch the tabs; B or Menu goes back to the title. Kept on this device.
extends "res://godot/ui/core/screen.gd"

const RES := {"won": ["Won", "#7fc98a"], "lost": ["Lost", "#e0705a"], "abandoned": ["Abandoned", "#a9a294"], "in_progress": ["In progress", "#f0cf85"]}

var tab := "runs"
var _body: VBoxContainer
var _detail: VBoxContainer
var _tabs := {}
var _back: Button

func music() -> String: return "title"

func enter(d := {}) -> void:
	tab = d.get("tab", "runs")
	main.stage.show_scene("camp", {}, "camp")
	var col := Kit.vbox(12)
	col.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	col.offset_left = 60; col.offset_right = -60; col.offset_top = 30; col.offset_bottom = -132
	add_child(col)
	col.add_child(Kit.ribbon("Run history", "Every run you play, and your lifetime totals. Kept on this device.", "blue"))
	var tr := Kit.hbox(12)
	var g := ButtonGroup.new()
	for t in [["runs", "Runs"], ["totals", "Totals"]]:
		var b := Kit.btn(t[1], "tab", func(): _switch(t[0]))
		b.toggle_mode = true; b.button_group = g; b.button_pressed = tab == t[0]
		b.custom_minimum_size = Vector2(200, 58)
		tr.add_child(b)
		_tabs[t[0]] = b
	col.add_child(centered(tr))
	var row := Kit.hbox(24)
	row.size_flags_vertical = Control.SIZE_EXPAND_FILL
	col.add_child(row)
	var left := Kit.panel("Parchment")
	left.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var sc := ScrollContainer.new()
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_body = Kit.vbox(10)
	_body.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sc.add_child(_body)
	left.add_child(sc)
	row.add_child(left)
	var right := Kit.panel("Parchment")
	right.custom_minimum_size.x = 720
	var sc2 := ScrollContainer.new()
	sc2.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_detail = Kit.vbox(10)
	_detail.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sc2.add_child(_detail)
	right.add_child(sc2)
	row.add_child(right)
	_back = Kit.btn("Back", "gold", func(): main.show_screen("title"), "main")
	var clear := Kit.btn("Clear run history", "red")
	Kit.two_tap(clear, "Press again to clear it all", func():
		main.chronicle.clear_all()
		main.show_screen("history", {"tab": tab}, true))
	action_bar([clear, _back])
	_fill()

func _switch(t: String) -> void:
	tab = t
	_fill()

func on_tab(_dir: int) -> bool:
	var t := "totals" if tab == "runs" else "runs"
	_tabs[t].button_pressed = true
	_switch(t)
	return true

func on_back() -> bool:
	main.show_screen("title")
	return true

func default_focus() -> Control:
	return _tabs.get(tab)

func _dur(sec: int) -> String:
	if sec < 60: return "%ds" % sec
	if sec < 3600: return "%dm" % (sec / 60)
	return "%dh %dm" % [sec / 3600, (sec % 3600) / 60]

func _fill() -> void:
	for c in _body.get_children(): c.queue_free()
	for c in _detail.get_children(): c.queue_free()
	var st: Dictionary = main.chronicle.store
	if tab == "runs":
		var runs: Array = []
		if st.active != null: runs.append(st.active)
		runs.append_array(st.runs)
		if runs.is_empty():
			_body.add_child(Kit.label("No runs yet. Start one from the title screen.", "Ink", true))
			_detail.add_child(Kit.label("Choose a run to see its battles.", "Ink", true))
			return
		var first: Button = null
		for r in runs:
			var res: Array = RES.get(r.result, RES.lost)
			var b := Kit.btn("", "", func(): _show_run(r))
			b.alignment = HORIZONTAL_ALIGNMENT_LEFT
			b.custom_minimum_size = Vector2(0, 86)
			var h := Kit.hbox(16)
			h.mouse_filter = Control.MOUSE_FILTER_IGNORE
			var rl := Kit.label(res[0], "Subhead"); rl.add_theme_color_override("font_color", Color(res[1])); rl.custom_minimum_size.x = 190
			h.add_child(rl)
			var build := ""
			if r.build.faction != "": build = "%s · %s" % [r.build.faction, r.build.element]
			h.add_child(Kit.label("Floor %d of %d   %s" % [int(r.floor_reached), int(r.floors_total), build], "", false))
			h.add_child(Kit.spacer(0, 0, true))
			h.add_child(Kit.label("%d won · %d lost   %s" % [int(r.battles_won), int(r.battles_lost), str(r.started_at).substr(0, 10)], "Small"))
			Kit.full(h)
			h.offset_left = 24; h.offset_right = -24
			b.add_child(h)
			_body.add_child(b)
			if first == null:
				first = b
		_show_run(runs[0])
	else:
		_totals(st)

func _show_run(r: Dictionary) -> void:
	for c in _detail.get_children(): c.queue_free()
	var res: Array = RES.get(r.result, RES.lost)
	_detail.add_child(Kit.label("%s run" % res[0], "InkHeading"))
	_detail.add_child(Kit.label("Seed %d · played %s · %d crowns earned · %d relics · %d lives left%s" % [int(r.seed), _dur(int(r.play_seconds)), int(r.crowns_earned), r.relics.size(), int(r.lives_left), " · partial record" if r.get("partial", false) else ""], "InkSmall", true))
	if r.battles.is_empty():
		_detail.add_child(Kit.label("No battles fought.", "Ink"))
		return
	_detail.add_child(Kit.label("Kills %s · damage %s · tower upgrades %d · %d battles reached overtime" % [_num(r.get("kills", 0)), _num(r.get("damage", 0)), int(r.get("tower_upgrades", 0)), int(r.get("overtime_battles", 0))], "InkSmall", true))
	var g := GridContainer.new(); g.columns = 6
	g.add_theme_constant_override("h_separation", 22)
	for hd in ["Floor", "Enemy", "Result", "Rounds", "Kills", "Tower"]:
		g.add_child(Kit.label(hd, "InkBold"))
	for b in r.battles:
		g.add_child(Kit.label(str(int(b.floor)), "Ink"))
		var en := Kit.label(str(b.enemy), "Ink"); en.custom_minimum_size.x = 280; en.clip_text = true
		g.add_child(en)
		var rl := Kit.label("Won" if b.won else ("Quit" if b.quit else ("Reloaded" if b.reloaded else "Lost")), "InkBold")
		rl.add_theme_color_override("font_color", Color("#2f7a46") if b.won else Color("#8a2a1c"))
		g.add_child(rl)
		g.add_child(Kit.label(str(int(b.rounds)) if int(b.rounds) else "-", "Ink"))
		g.add_child(Kit.label(_num(b.get("kills", 0)), "Ink"))
		var played: bool = int(b.rounds) > 0 and not b.get("reloaded", false)
		g.add_child(Kit.label(("%d%%" % int(b.get("tower_life_left", 0))) if played else "-", "Ink"))
	_detail.add_child(g)
	if not r.pool.is_empty():
		_detail.add_child(Kit.label("Pool", "InkHeading"))
		var names := []
		for p in r.pool:
			var d = GD.DEF.get(p.building)
			names.append((d.name if d else p.building) + ((" +%d" % int(p.head_start)) if int(p.get("head_start", 0)) else ""))
		_detail.add_child(Kit.label(", ".join(names), "Ink", true))

func _totals(st: Dictionary) -> void:
	var t: Dictionary = st.totals
	var a = st.active
	var live := func(k: String) -> int: return int(t.get(k, 0)) + (int(a.get(k, 0)) if a != null and k in ["crowns_earned", "play_seconds"] else 0)
	var g := GridContainer.new(); g.columns = 4
	g.add_theme_constant_override("h_separation", 40); g.add_theme_constant_override("v_separation", 14)
	var rows := [["Runs started", t.runs_started], ["Runs won", t.runs_won], ["Runs lost", t.runs_lost], ["Abandoned", t.runs_abandoned],
		["Battles won", t.battles_won], ["Battles lost", t.battles_lost], ["Elites beaten", t.elites_won], ["Bosses beaten", t.bosses_beaten],
		["Best floor", t.best_floor], ["Win streak", t.win_streak], ["Best streak", t.best_win_streak], ["Flawless wins", t.flawless_wins],
		["Crowns earned", live.call("crowns_earned")], ["Relics found", t.relics_found], ["Kills", t.kills], ["Time played", _dur(live.call("play_seconds"))],
		["Damage dealt", _num(t.damage)], ["Tower upgrades", t.tower_upgrades], ["Wins in overtime", t.overtime_wins], ["Comeback wins", t.comeback_wins]]
	for rw in rows:
		var c := Kit.vbox(0)
		var val := Kit.label(str(rw[1]) if typeof(rw[1]) == TYPE_STRING else str(int(rw[1])), "InkHeading")
		val.add_theme_font_size_override("font_size", 40)
		c.add_child(val)
		c.add_child(Kit.label(rw[0], "InkSmall"))
		g.add_child(c)
	_body.add_child(g)
	_detail.add_child(Kit.label("Wins by faction", "InkHeading"))
	_detail.add_child(Kit.label(_tally(t.wins_by_faction), "Ink", true))
	_detail.add_child(Kit.label("Wins by element", "InkHeading"))
	_detail.add_child(Kit.label(_tally(t.wins_by_element), "Ink", true))
	_detail.add_child(Kit.label("Buildings you bring most", "InkHeading"))
	var b: Dictionary = t.buildings
	var ids := b.keys()
	ids.sort_custom(func(x, y): return int(b[x].brought) > int(b[y].brought))
	if ids.is_empty(): _detail.add_child(Kit.label("None yet.", "Ink"))
	for id in ids.slice(0, 8):
		var d = GD.DEF.get(id)
		_detail.add_child(Kit.label("%s: brought %d times, won %d" % [d.name if d else id, int(b[id].brought), int(b[id].wins_with)], "Ink"))
	var killers := ids.filter(func(x): return int(b[x].get("kills", 0)) > 0)
	killers.sort_custom(func(x, y): return int(b[x].kills) > int(b[y].kills))
	if not killers.is_empty():
		_detail.add_child(Kit.label("Deadliest buildings (kills)", "InkHeading"))
		for id in killers.slice(0, 5):
			var d = GD.DEF.get(id)
			_detail.add_child(Kit.label("%s: %s kills, %s damage" % [d.name if d else id, _num(b[id].kills), _num(b[id].get("damage", 0))], "Ink"))

# 12345 -> "12,345"
static func _num(n) -> String:
	var s := str(int(n))
	var out := ""
	while s.length() > 3:
		out = "," + s.right(3) + out
		s = s.left(s.length() - 3)
	return s + out

func _tally(d: Dictionary) -> String:
	if d.is_empty(): return "No wins yet."
	var parts := []
	for k in d: parts.append("%s %d" % [k, int(d[k])])
	return ", ".join(parts)
