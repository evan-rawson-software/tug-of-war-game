# The run map (src/run-ui.js renderMap and renderSheet) over the Campaign Diorama: a button sits over every stop (so
# mouse, touch, keyboard and controller all pick stops the same way), the boss rule shows from the start of the run,
# a scouted stop opens a parchment sheet with what is known about it (battles: the enemy's factions, elements, tower
# life, how many kinds of building; Echo battles: whose Echo it is), and Travel walks your warband up the road.
extends "res://godot/ui/core/screen.gd"

const TYPE_TEXT := {
	"shop": "Buy buildings, relics and tower upgrades with crowns. Sell a building here (the only way to remove one).",
	"event": "Something happens on the road: a chance to change a building's faction or element, or to give a building a head start.",
	"upgrade": "One free head start: one of your buildings arrives one level higher in every battle for the rest of the run.",
	"camp": "The last stop before the boss. Choose one: a life back, a free head start, or a market. The boss waits on the next floor.",
}
const LEGEND := [["battle", "Battle"], ["echo", "Echo battle"], ["elite", "Elite"], ["shop", "Market"], ["event", "Event"], ["upgrade", "Anvil"], ["midboss", "Mid-run boss"], ["camp", "Camp"], ["boss", "Boss"]]

var _buttons := {}
var _sheet: PanelContainer = null
var _boss: Control
var _hint: Label
var _drag := false
var _drag_from := Vector2.ZERO
var _votes := {}                   # co-op: stop id -> the row of voters' colour rings under its button
const TeamStrip := preload("res://godot/ui/core/team_strip.gd")
const Coop := preload("res://godot/run/coop.gd")

func shows_hud() -> bool: return true
func can_pause() -> bool: return true
func music() -> String: return "map"

func type_name(n: Dictionary) -> String:
	if n.get("echo") != null: return "Echo battle"
	var N: Dictionary = Run.NAMES()
	return {"battle": "Battle", "elite": "Elite battle", "midboss": "Mid-run boss", "boss": "Boss", "shop": N.get("shop", "Shop"), "event": "Event",
		"upgrade": N.get("upgradeNode", "Upgrade"), "camp": N.get("camp", "Camp")}.get(n.type, n.type)

func enter(_d := {}) -> void:
	guide_screen = "map"
	mouse_filter = Control.MOUSE_FILTER_PASS
	var run: Dictionary = main.run
	main.stage.show_scene("map", _map_data(), "map%d" % int(run.seed))
	# a button over every stop
	for row in run.map.floors:
		for n in row:
			var b := Kit.btn("", "clear", null, "", "page")
			b.custom_minimum_size = Vector2(96, 96)
			b.size = Vector2(96, 96)
			b.tooltip_text = "Floor %d: %s" % [int(n.floor) + 1, type_name(n)]
			var id := int(n.id)
			b.pressed.connect(func(): _scout(id))
			add_child(b)
			_buttons[id] = b
			if main.coop != null:
				var vr := Kit.hbox(4)
				vr.alignment = BoxContainer.ALIGNMENT_CENTER
				vr.mouse_filter = Control.MOUSE_FILTER_IGNORE
				vr.name = "Votes%d" % id
				add_child(vr)
				_votes[id] = vr
			if n.type == "boss": b.set_meta("tut", "bossNode")
			if n.type == "midboss": b.set_meta("tut", "midbossNode")
	var reach: Array = Run.reachable(run)
	if not reach.is_empty() and _buttons.has(int(reach[0])):
		_buttons[int(reach[0])].set_meta("tut", "reachNode")
	# the boss rule, shown from the start of the run (owner's decision after the ninth playtest: "A few rules")
	var br = null
	for n in run.map.floors[-1]:
		if n.type == "boss" and n.get("enemy") != null: br = Run.bossRule(n.enemy.rule)
	# the mid-run boss's rule shows from the start too, until you are past it (the demo's choice); its scout has the rest
	var mid = null
	for row in run.map.floors:
		for n in row:
			if n.type == "midboss": mid = n
	var cur_floor := -1
	if run.at != null:
		var at = Run.node(run, run.at)
		if at != null: cur_floor = int(at.floor)
	var mr = Run.bossRule(mid.enemy.rule) if mid != null and mid.get("enemy") != null else null
	var mid_ahead: bool = mr != null and cur_floor < int(mid.floor)
	_boss = Kit.panel("Shade")
	var bh := Kit.hbox(12)
	bh.add_child(Kit.icon(Icons.badge("midboss" if mid_ahead else "boss", 128), 56))
	if br:
		var t: String = br.text
		var line := "[color=#f0cf85][b]Boss rule: %s.[/b][/color] %s" % [br.name, t.substr(0, 1).to_upper() + t.substr(1)]
		if mid_ahead:
			line = "[color=#f0cf85][b]Mid-run boss rule[/b][/color] (floor %d): [b]%s[/b].  [color=#f0cf85][b]Boss rule:[/b][/color] [b]%s[/b]. Scout either one to read it." % [int(mid.floor) + 1, mr.name, br.name]
		var bl := Kit.rich(line, "")
		bl.custom_minimum_size.x = 640
		bh.add_child(bl)
	_boss.add_child(bh)
	_boss.custom_minimum_size = Vector2(760, 0)
	_boss.set_anchors_and_offsets_preset(Control.PRESET_TOP_LEFT)
	_boss.position = Vector2(34, 104 + relic_room())
	_boss.size = Vector2(760, 0)
	add_child(_boss)
	_boss.visible = br != null
	# the legend
	var lg := Kit.hbox(14)
	for l in LEGEND:
		lg.add_child(Kit.chip(Icons.badge(l[0], 96), l[1], "Small", 38))
	var lp := Kit.panel("Shade", lg)
	lp.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
	lp.position = Vector2(34, 0)
	add_child(lp)
	lp.offset_top = -86; lp.offset_bottom = -26
	_hint = Kit.label("", "Subhead", false, HORIZONTAL_ALIGNMENT_RIGHT)
	_hint.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
	_hint.offset_left = -900; _hint.offset_right = -40; _hint.offset_top = -80; _hint.offset_bottom = -30
	add_child(_hint)
	_update_hint()
	refresh_votes()
	if main.sel_node != null:
		_scout(main.sel_node)

# co-op: each player's vote as their colour ring under the stop (src/run-ui.js: "Votes: names")
func refresh_votes() -> void:
	if main.coop == null or main.run.get("coop") == null: return
	var c: Dictionary = main.run.coop
	for id in _votes:
		var vr: HBoxContainer = _votes[id]
		for ch in vr.get_children(): ch.queue_free()
		for i in c.votes.size():
			if c.votes[i] != null and int(c.votes[i]) == int(id):
				var r := TeamStrip.Ring.new(Coop.color(i), 40, true)
				r.tooltip_text = "%s's vote" % c.names[i]
				vr.add_child(r)
	_update_hint()
	if _sheet != null and main.sel_node != null:
		_open_sheet()

func _map_data() -> Dictionary:
	var run: Dictionary = main.run
	return {"floors": run.map.floors, "at": run.at, "reach": Run.reachable(run), "visited": run.visited, "sel": main.sel_node}

func _update_hint() -> void:
	_hint.text = ("Press A on a glowing camp to scout it" if GameSettings.pad_mode else "Choose a glowing camp to scout it") if main.sel_node == null else ""
	if main.coop != null and main.sel_node == null and main.run.get("coop") != null:
		var c: Dictionary = main.run.coop
		_hint.text = ("Scout a glowing camp and vote for it" if c.votes[c.me] == null else "Voted. Waiting for the others")

func _process(_dt: float) -> void:
	var m = main.stage.map
	if m == null: return
	var reach: Array = Run.reachable(main.run)
	for id in _buttons:
		var b: Button = _buttons[id]
		var p = m.screen_pos(id)
		if p == null:
			b.visible = false
			continue
		b.visible = p.y > 90 and p.y < get_viewport_rect().size.y - 20
		b.position = p - b.size / 2 + Vector2(0, 30)
		b.modulate.a = 1.0
		if _votes.has(id):
			var vr: Control = _votes[id]
			vr.visible = b.visible
			vr.size = Vector2(200, 42)
			vr.position = b.position + Vector2(b.size.x / 2 - 100, -40)
	_boss.visible = _boss.get_child_count() > 0 and main.sel_node == null

func _scout(id) -> void:
	main.sel_node = int(id)
	var m = main.stage.map
	if m:
		m.refresh(_map_data())
		m.focus_on(id)
	_open_sheet()
	_update_hint()

func _close_sheet() -> void:
	main.sel_node = null
	if _sheet: _sheet.queue_free(); _sheet = null
	var m = main.stage.map
	if m: m.refresh(_map_data())
	_update_hint()
	if (GameSettings.pad_mode or main.kbd_mode):
		var reach: Array = Run.reachable(main.run)
		if not reach.is_empty() and _buttons.has(int(reach[0])): _buttons[int(reach[0])].grab_focus()

func _open_sheet() -> void:
	if _sheet: _sheet.queue_free()
	var run: Dictionary = main.run
	var n = Run.node(run, main.sel_node)
	if n == null: return
	var r := _has(Run.reachable(run), n.id)
	var d := _has(run.visited, n.id)
	_sheet = Kit.panel("Parchment")
	_sheet.set_meta("tut", "scout")
	_sheet.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	_sheet.offset_left = -560; _sheet.offset_right = 560; _sheet.offset_bottom = -110; _sheet.offset_top = -110
	_sheet.grow_vertical = Control.GROW_DIRECTION_BEGIN
	add_child(_sheet)
	var v := Kit.vbox(10)
	_sheet.add_child(v)
	var top := Kit.hbox(18)
	var tp := "echo" if n.get("echo") != null else str(n.type)
	top.add_child(Kit.icon(Icons.badge(tp, 160, r), 110))
	var tv := Kit.vbox(6)
	tv.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var hh := Kit.hbox(12)
	hh.add_child(Kit.label(type_name(n), "InkHeading"))
	hh.add_child(Kit.label("floor %d of %d" % [int(n.floor) + 1, run.map.floors.size()], "InkSmall"))
	tv.add_child(hh)
	if n.get("enemy") != null:
		var sb := Kit.rich(_scout_bb(n), "InkRich")
		sb.custom_minimum_size.x = 900
		tv.add_child(sb)
	else:
		tv.add_child(Kit.label(TYPE_TEXT.get(n.type, ""), "Ink", true))
	top.add_child(tv)
	v.add_child(top)
	var acts := Kit.hbox(16)
	var st := Kit.label("" if r else ("Visited." if d else "Not reachable from where you are."), "InkSmall")
	st.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	acts.add_child(st)
	acts.add_child(Kit.btn("Close", "", _close_sheet, "back"))
	if r and main.coop != null:   # co-op: the team votes (owner's decision: "Team vote"); the host breaks ties
		var c: Dictionary = run.coop
		var who := []
		for i in c.votes.size():
			if c.votes[i] != null and int(c.votes[i]) == int(n.id): who.append(c.names[i])
		if not who.is_empty(): st.text = "Votes: " + ", ".join(who)
		var mine: bool = c.votes[c.me] != null and int(c.votes[c.me]) == int(n.id)
		var vb := Kit.btn("Take back my vote" if mine else "Vote for this stop", "" if mine else "gold", func(): _travel(n.id), "main")
		vb.name = "Vote"
		vb.custom_minimum_size = Vector2(360, 70)
		acts.add_child(vb)
	elif r:
		var tb := Kit.btn("Travel here", "gold", func(): _travel(n.id), "main")
		tb.set_meta("tut", "travel")
		tb.custom_minimum_size = Vector2(320, 70)
		acts.add_child(tb)
	v.add_child(acts)
	if not Kit.calm():
		_sheet.modulate.a = 0
		create_tween().tween_property(_sheet, "modulate:a", 1.0, 0.18)
	if GameSettings.pad_mode or main.kbd_mode:
		var f := _find_meta(_sheet, "main")
		if f: f.grab_focus.call_deferred()
		else: _find_meta(_sheet, "back").grab_focus.call_deferred()

static func _has(a: Array, id) -> bool:
	for v in a:
		if int(v) == int(id): return true
	return false

func _tags(list: Array, cols: Dictionary) -> String:
	return ", ".join(list.map(func(t): return "[color=#%s]●[/color] %s" % [cols.get(t, Color.GRAY).to_html(false), t]))

func _scout_bb(n: Dictionary) -> String:
	if n.get("echo") != null:
		var e: Dictionary = n.echo
		var kinds: int = e.playerIds.size()
		var whose := "a training Echo, recorded by a test bot" if e.get("training", false) else "your own battle from an earlier run"
		var s := "[b]%s[/b]  [color=#6b5638]Echo%s[/color]\n" % [e.name, (" · threat: " + str(n.enemy.tier)) if n.get("enemy") != null and n.enemy.get("tier") else ""]
		s += "Factions: %s\nElements: %s\n" % [_tags(e.factions, Pal.FCOL), _tags(e.elements, Pal.ECOL)]
		s += "Enemy tower: [b]%s[/b] life\n" % fmt(float(GD.CFG.towerHp) + float(e.tower.get("hp", 0)))
		s += "[color=#6b5638]This is %s, from floor %d. Each round its base becomes the base it really had in that round; it has no gold and does not react to you. It brings %d %s of building and gets none of the AI's floor bonuses.[/color]" % [whose, int(e.floor) + 1, kinds, "kind" if kinds == 1 else "kinds"]
		return s
	var en: Dictionary = n.enemy
	var kinds2: int = int(en.get("poolSize", en.pool.size()))
	var s2 := "[b]%s[/b]  [color=#6b5638]%s%s[/color]\n" % [en.name, type_name(n), (" · threat: " + str(en.tier)) if en.get("tier") != null else ""]
	s2 += "Factions: %s\nElements: %s\n" % [_tags(en.factions, Pal.FCOL), _tags(en.elements, Pal.ECOL)]
	var adv: Dictionary = en.get("adv", {}) if en.get("adv") != null else {}
	s2 += "Enemy tower: [b]%s[/b] life\n" % fmt(float(GD.CFG.towerHp) + float(adv.get("towerHp", 0)))
	var br = Run.bossRule(en.get("rule"))
	if br: s2 += "Boss rule: [color=#8a5a14][b]%s[/b][/color]: %s\n" % [br.name, br.text]
	if main.coop != null and main.run.get("coop") != null and n.get("extra") != null and not n.extra.is_empty():
		var bases: Array = [en.name] + n.extra.map(func(e): return e.name)
		s2 += "With %d players the enemy brings [b]%d bases[/b]: %s.\n" % [main.run.coop.n, bases.size(), ", ".join(bases)]
	if n.type == "midboss":
		var C: Dictionary = Run.CFG()
		s2 += "Prize: [color=#8a5a14][b]%d crowns, a relic and a Gold building[/b][/color] (pick 1 of %d relics, then 1 of %d Gold buildings you don't own). Losing costs a life, like any battle before the boss.\n" % [int(C.winCrowns) + int(C.midboss.crowns), int(C.eliteRelicChoices), int(C.midboss.goldChoices)]
	var tail := "Its buildings stay hidden; it brings %d %s of building and may place more than one of each." % [kinds2, "kind" if kinds2 == 1 else "kinds"]
	if int(adv.get("startLevel", 1)) > 1: tail += " Its buildings arrive at level %d." % int(adv.startLevel)
	if adv.get("peak") != null: tail += " Its strongest spawner arrives at level %d." % int(adv.peak.level)
	if en.get("modifier") != null: tail += " Battlefield modifier: %s." % en.modifier
	s2 += "[color=#6b5638]%s[/color]" % tail
	return s2

func _travel(id) -> void:
	if _sheet: _sheet.queue_free(); _sheet = null
	main.travel(id)

func on_back() -> bool:
	if _sheet:
		_close_sheet()
		return true
	return false

func on_look(v: Vector2, dt: float) -> void:
	var m = main.stage.map
	if m: m.scroll(v.y * dt * 14.0)

func _gui_input(e: InputEvent) -> void:
	var m = main.stage.map
	if m == null: return
	if e is InputEventMouseButton:
		if e.button_index == MOUSE_BUTTON_WHEEL_UP and e.pressed: m.scroll(-1.6)
		elif e.button_index == MOUSE_BUTTON_WHEEL_DOWN and e.pressed: m.scroll(1.6)
		elif e.button_index == MOUSE_BUTTON_LEFT:
			_drag = e.pressed
			_drag_from = e.position
	elif e is InputEventMouseMotion and _drag:
		m.scroll(-e.relative.y * 0.03)
	elif e is InputEventScreenDrag:
		m.scroll(-e.relative.y * 0.03)

func default_focus() -> Control:
	var reach: Array = Run.reachable(main.run)
	if not reach.is_empty() and _buttons.has(int(reach[0])):
		return _buttons[int(reach[0])]
	return null
