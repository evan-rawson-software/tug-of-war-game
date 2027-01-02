# Run history (docs/chronicle.md): Runs (every run, newest first, the run in progress on top;
# choose one for its numbers, battles, relics and Deck) and Totals (lifetime counts, wins by faction and element, your
# most used buildings) and Achievements (achievements.gd; what is earned stays when the history is cleared). Icons and pictures say what they can, the rest is in their tooltips (docs/screen-rules.md).
# LB/RB switch the tabs; B or Menu goes back to the title.
extends "res://godot/ui/core/screen.gd"

const RelicFrame := preload("res://godot/ui/core/relic_frame.gd")
const CUI := preload("res://godot/ui/core/commander_ui.gd")
const Achievements := preload("res://godot/ui/core/achievements.gd")
const EchoStore := preload("res://godot/steam/echo_store.gd")
const RES := {"won": ["Won", "#7fc98a"], "lost": ["Lost", "#e0705a"], "abandoned": ["Abandoned", "#a9a294"], "in_progress": ["In progress", "#f0cf85"]}
const FAR := ["Endless", "#8fc4e8"]   # an Endless run that has ended is no loss: how far it got counts
static func _result(r: Dictionary) -> Array: return FAR if r.get("endless", false) and r.result == "lost" else RES.get(r.result, RES.lost)

const TABS := [["runs", "Runs"], ["totals", "Totals"], ["achievements", "Achievements"]]
var tab := "runs"
var _body: VBoxContainer
var _detail: VBoxContainer
var _right: Control        # the sheet beside the list; the achievements take its room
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
	col.add_child(Kit.ribbon("Run history", "", "blue"))
	var tr := Kit.hbox(12)
	var g := ButtonGroup.new()
	for t in TABS:
		var b := Kit.btn(t[1], "tab", func(): _switch(t[0]))
		b.toggle_mode = true; b.button_group = g; b.button_pressed = tab == t[0]
		b.custom_minimum_size = Vector2(240, 58)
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
	_right = right
	_back = Kit.btn("Back", "gold", func(): main.show_screen("title"), "main")
	var clear := Kit.btn("Clear history", "red")
	clear.pressed.connect(func(): main.ask(clear, {"title": "Clear history?", "text": "This will delete all runs and totals. Achievements stay.", "yes": "Clear history", "do": func():
		main.chronicle.clear_all()
		main.show_screen("history", {"tab": tab}, true)}))
	action_bar([clear, _back])
	_fill()

func _switch(t: String) -> void:
	tab = t
	_fill()

func on_tab(dir: int) -> bool:
	var ids := TABS.map(func(x): return x[0])
	var t: String = ids[posmod(ids.find(tab) + dir, ids.size())]
	_tabs[t].button_pressed = true
	_switch(t)
	return true

# the right stick scrolls the list
func on_look(v: Vector2, dt: float) -> void:
	(_body.get_parent() as ScrollContainer).scroll_vertical += int(v.y * 1400 * dt)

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
	_right.visible = tab != "achievements"
	if tab == "achievements":
		_achievements(); return
	if tab == "totals":
		_totals(st); return
	var runs: Array = []
	if st.active != null: runs.append(st.active)
	runs.append_array(st.runs)
	if runs.is_empty():
		_body.add_child(Kit.label("No runs yet.", "Ink"))
		return
	for r in runs:
		var res := _result(r)
		var b := Kit.btn("", "", func(): _show_run(r))
		b.custom_minimum_size = Vector2(0, 78)
		var h := Kit.hbox(18)
		h.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var rl := Kit.label(res[0], "Subhead"); rl.add_theme_color_override("font_color", Color(res[1])); rl.custom_minimum_size.x = 200
		rl.add_theme_constant_override("outline_size", 2)   # its colour is what it says
		h.add_child(rl)
		var who = GD.commander(r.get("commander"))
		h.add_child(CUI.face(who, 58) if who != null else Kit.spacer(58))
		h.add_child(_build_icons(r))
		h.add_child(Kit.label("Floor %d" % int(r.floor_reached), ""))
		var tier := clampi(int(r.get("tier", 0)), 0, Run.TIERS().size())
		if r.get("endless", false) and res != FAR: h.add_child(Kit.icon(Icons.loop(80), 40, Run.ENDLESS().name))
		if tier: h.add_child(Kit.icon(Icons.tier(Run.TIERS()[tier - 1].id, 80), 40, "Tier %s" % Icons.ROMAN[tier]))
		h.add_child(Kit.spacer(0, 0, true))
		h.add_child(Kit.label(_day(str(r.started_at)), "Sub"))
		for c in h.get_children(): c.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		Kit.full(h)
		h.offset_left = 28; h.offset_right = -28
		b.add_child(h)
		_body.add_child(b)
	_show_run(runs[0])

# the run's main faction and element, as their icons
func _build_icons(r: Dictionary) -> Control:
	var h := Kit.hbox(6)
	h.custom_minimum_size.x = 96
	if str(r.build.faction) != "":
		h.add_child(Kit.icon(Icons.faction(r.build.faction, 80), 40, "Mostly " + r.build.faction))
		if str(r.build.element) != "": h.add_child(Kit.element(r.build.element, 40, "Mostly " + r.build.element))
	return h

# "2026-12-19T..." -> "Dec 19"
static func _day(iso: String) -> String:
	var p := iso.substr(0, 10).split("-")
	if p.size() < 3 or int(p[1]) < 1: return ""
	return "%s %d" % [["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"][(int(p[1]) - 1) % 12], int(p[2])]

# numbers in a grid: a big value over its short name
func _numbers(rows: Array, columns: int) -> Control:
	var g := GridContainer.new(); g.columns = columns
	g.add_theme_constant_override("h_separation", 44); g.add_theme_constant_override("v_separation", 14)
	for rw in rows:
		var c := Kit.vbox(0)
		c.custom_minimum_size.x = 118
		var val := Kit.label(str(rw[1]), "InkHeading")
		val.add_theme_font_size_override("font_size", 38)
		c.add_child(val)
		c.add_child(Kit.label(rw[0], "InkSmall"))
		g.add_child(c)
	return g

func _show_run(r: Dictionary) -> void:
	for c in _detail.get_children(): c.queue_free()
	var res := _result(r)
	var top := Kit.label(res[0], "InkHeading")
	top.tooltip_text = "Seed %d" % int(r.seed)
	top.mouse_filter = Control.MOUSE_FILTER_PASS
	var who = GD.commander(r.get("commander"))
	if who == null: _detail.add_child(top)
	else:
		var full := Kit.label(who.name, "Ink", true)
		full.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		var said := Kit.vbox(0, [top, full])
		said.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		said.alignment = BoxContainer.ALIGNMENT_CENTER
		_detail.add_child(Kit.hbox(18, [CUI.portrait(who, Vector2(88, 88), true), said]))
	_detail.add_child(_numbers([["Floor", int(r.floor_reached)], ["Lives left", int(r.lives_left)], ["Kills", _num(r.get("kills", 0))], ["Time", _dur(int(r.play_seconds))]], 4))
	if not r.battles.is_empty():
		_detail.add_child(Kit.label("Battles", "InkHeading"))
		var g := GridContainer.new(); g.columns = 4
		g.add_theme_constant_override("h_separation", 26); g.add_theme_constant_override("v_separation", 4)
		for hd in ["", "", "Rounds", "Kills"]:
			g.add_child(Kit.label(hd, "InkSmall"))
		for b in r.battles:
			var en := Kit.label("Enemy" if not EchoStore.on and str(b.enemy).contains("Echo") else str(b.enemy), "Ink"); en.clip_text = true; en.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
			en.size_flags_horizontal = Control.SIZE_EXPAND_FILL; en.custom_minimum_size.x = 260
			g.add_child(en)
			var rl := Kit.label("Won" if b.won else ("Quit" if b.quit or b.reloaded else "Lost"), "InkBold")
			rl.add_theme_color_override("font_color", Color("#2f7a46") if b.won else Color("#8a2a1c"))
			g.add_child(rl)
			g.add_child(Kit.label(str(int(b.rounds)) if int(b.rounds) else "", "Ink"))
			g.add_child(Kit.label(_num(b.get("kills", 0)) if int(b.rounds) else "", "Ink"))
		var gm := MarginContainer.new(); gm.add_theme_constant_override("margin_right", 18); gm.add_child(g)   # clear of the scroll bar
		_detail.add_child(gm)
	if not r.relics.is_empty():
		_detail.add_child(Kit.label("Relics", "InkHeading"))
		var rr := HFlowContainer.new()
		for id in r.relics:
			if Run.RELIC(id) != null: rr.add_child(RelicFrame.token(id, 56, Run.describeRelic(id)))
		_detail.add_child(rr)
	if not r.pool.is_empty():
		_detail.add_child(Kit.label("Deck", "InkHeading"))
		var pics := HFlowContainer.new()
		pics.add_theme_constant_override("h_separation", 10); pics.add_theme_constant_override("v_separation", 8)
		for p in r.pool:
			var d = GD.DEF.get(p.building)
			if d == null: continue
			if p.get("element") == GD.AETHER: d = Run.defFor({"id": p.building, "faction": p.faction, "element": p.element})
			pics.add_child(_picture(d, int(p.get("head_start", 0)) + (int(who.v.get("levels", 0)) if who != null else 0)))
		_detail.add_child(pics)

# a building's picture over its name
func _picture(d: Dictionary, head: int) -> Control:
	var v := Kit.vbox(0)
	var w := int(122 * GameSettings.text_scale())
	v.custom_minimum_size.x = w
	v.tooltip_text = d.name + (", " + GD.AETHER if d.element == GD.AETHER else "") + (", level %d" % (1 + head) if head else "")
	v.mouse_filter = Control.MOUSE_FILTER_PASS
	var pic := Kit.icon(main.pictures.picture(d), 78)
	if d.element == GD.AETHER:
		pic.custom_minimum_size.x = 90
		pic.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		Kit.AetherSky.behind(pic, {"zoom": 0.6})
	v.add_child(pic)
	var nm := Kit.label(d.name + (" Lv\u00a0%d" % (1 + head) if head else ""), "InkSmall", true, HORIZONTAL_ALIGNMENT_CENTER)
	nm.custom_minimum_size.x = w
	v.add_child(nm)
	return v

func _totals(st: Dictionary) -> void:
	var t: Dictionary = st.totals
	var a = st.active
	var secs := int(t.play_seconds) + (int(a.get("play_seconds", 0)) - int(a.get("counted", {}).get("seconds", 0)) if a != null else 0)
	_body.add_child(_numbers([["Runs won", int(t.runs_won)], ["Runs lost", int(t.runs_lost)], ["Win streak", int(t.win_streak)], ["Best streak", int(t.best_win_streak)],
		["Battles won", int(t.battles_won)], ["Battles lost", int(t.battles_lost)], ["Elites beaten", int(t.elites_won)], ["Bosses beaten", int(t.bosses_beaten)],
		["Kills", _num(t.kills)], ["Damage", _num(t.damage)], ["Flawless wins", int(t.flawless_wins)], ["Time played", _dur(secs)]], 4))
	var far: Dictionary = t.get("endless", {})
	if not far.is_empty():
		var h := HFlowContainer.new()   # as many rows as the commanders need
		h.add_theme_constant_override("h_separation", 18)
		h.name = "Endless"
		for id in far:
			var c = GD.commander(id)
			if c != null: h.add_child(Kit.hbox(8, [CUI.face(c, 52), Kit.label("Floor %d" % int(far[id].floor), "InkBold")]))
		_detail.add_child(Kit.label("Best in Endless", "InkHeading"))
		_detail.add_child(h)
	var wins := Kit.vbox(8)
	for pair in [[t.wins_by_faction, true], [t.wins_by_element, false]]:
		if (pair[0] as Dictionary).is_empty(): continue
		var h := Kit.hbox(18)
		for k in pair[0]:
			var c := Kit.chip(Icons.faction(k, 80) if pair[1] else Icons.element(k, 80), str(int(pair[0][k])), "InkBold", 40, "%s: %d" % [k, int(pair[0][k])])
			if not pair[1]: Kit.ElementTip.put(c, k, c.tooltip_text)
			h.add_child(c)
		wins.add_child(h)
	if not t.get("commanders", {}).is_empty():
		var h := HFlowContainer.new()
		h.add_theme_constant_override("h_separation", 18)
		for id in t.commanders:
			var c = GD.commander(id)
			if c != null: h.add_child(Kit.hbox(8, [CUI.face(c, 52), Kit.label(str(int(t.commanders[id].won)), "InkBold")]))
		wins.add_child(h)
	if wins.get_child_count():
		_detail.add_child(Kit.label("Wins with", "InkHeading"))
		_detail.add_child(wins)
	var b: Dictionary = t.buildings
	var ids := b.keys().filter(func(id): return GD.DEF.has(id))
	ids.sort_custom(func(x, y): return int(b[x].brought) > int(b[y].brought))
	if ids.is_empty(): return
	_detail.add_child(Kit.label("Most used", "InkHeading"))
	var g := GridContainer.new(); g.columns = 4
	g.add_theme_constant_override("h_separation", 26); g.add_theme_constant_override("v_separation", 4)
	for hd in ["", "Battles", "Won", "Kills"]: g.add_child(Kit.label(hd, "InkSmall"))
	for id in ids.slice(0, 8):
		var row := Kit.hbox(10, [Kit.icon(main.pictures.picture(GD.DEF[id]), 54), Kit.label(GD.DEF[id].name, "Ink")])
		row.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		g.add_child(row)
		for k in ["brought", "wins_with", "kills"]:
			var n := Kit.label(_num(b[id].get(k, 0)), "InkBold"); n.size_flags_vertical = Control.SIZE_SHRINK_CENTER
			g.add_child(n)
	_detail.add_child(g)

# every achievement in its place, in grey until it is earned. A hidden one doesn't say what it is before that, as on Steam
func _achievements() -> void:
	var mine: Achievements = main.achievements
	var head := Kit.label("%d / %d" % [mine.got.size(), Achievements.LIST().size()], "InkHeading")
	head.name = "Earned"
	_body.add_child(head)
	var g := GridContainer.new()
	g.columns = 3 if GameSettings.text_scale() < 1.2 else 2
	g.name = "Achievements"
	g.add_theme_constant_override("h_separation", 28); g.add_theme_constant_override("v_separation", 16)
	for a in Achievements.LIST():
		var has: bool = mine.got.has(a.id)
		var secret: bool = a.get("hidden", false) and not has
		var title := Kit.label("Hidden" if secret else a.name, "InkBold", true)
		var text := Kit.vbox(0, [title])
		if not secret: text.add_child(Kit.label(a.text, "Ink", true))
		var far = mine.progress(a.id)
		if far != null and not has: text.add_child(Kit.label("%d / %d" % far, "InkBold"))
		text.alignment = BoxContainer.ALIGNMENT_CENTER
		text.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		if not has: text.modulate.a = 0.8
		var one := Kit.hbox(16, [Kit.icon(Icons.achievement("HIDDEN" if secret else a.id, has), 96), text])
		one.name = a.id
		one.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		g.add_child(one)
	g.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_body.add_child(g)

# 12345 -> "12,345"
static func _num(n) -> String:
	var s := str(int(n))
	var out := ""
	while s.length() > 3:
		out = "," + s.right(3) + out
		s = s.left(s.length() - 3)
	return s + out
