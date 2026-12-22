# The run map (src/run-ui.js renderMap and renderSheet) over the Campaign Diorama: a button sits over every stop (so
# mouse, touch, keyboard and controller all pick stops the same way), the boss rule shows from the start of the run,
# a scouted stop opens a parchment sheet with what is known about it (battles: the enemy's factions, elements, tower
# life, how many kinds of building; Echo battles: whose Echo it is), and Travel walks your warband up the road.
extends "res://godot/ui/core/screen.gd"

const LEGEND := [["battle", "Battle"], ["echo", "Echo battle"], ["elite", "Elite"], ["shop", "Market"], ["event", "Event"], ["upgrade", "Anvil"], ["midboss", "Mid-run boss"], ["camp", "Camp"], ["boss", "Boss"]]

var _buttons := {}
var _sheet: Control = null
var _drag := false
var _drag_from := Vector2.ZERO
var _votes := {}                   # co-op: stop id -> the row of voters' colour rings under its button
const StopCard := preload("res://godot/ui/core/stop_card.gd")
const TeamStrip := preload("res://godot/ui/core/team_strip.gd")
const Coop := preload("res://godot/run/coop.gd")

func shows_hud() -> bool: return true
func can_pause() -> bool: return true
func music() -> String: return "map"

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
			b.tooltip_text = StopCard.kind_name(n)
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
	# the legend
	var lg := Kit.hbox(14)
	for l in LEGEND:
		lg.add_child(Kit.chip(Icons.badge(l[0], 96), l[1], "Small", 38))
	var lp := Kit.panel("Shade", lg)
	lp.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
	lp.position = Vector2(34, 0)
	add_child(lp)
	lp.offset_top = -86; lp.offset_bottom = -26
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
	if _sheet != null and main.sel_node != null:
		_open_sheet()

func _map_data() -> Dictionary:
	var run: Dictionary = main.run
	return {"floors": run.map.floors, "at": run.at, "reach": Run.reachable(run), "visited": run.visited, "sel": main.sel_node}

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

func _scout(id) -> void:
	main.sel_node = int(id)
	var m = main.stage.map
	if m:
		m.refresh(_map_data())
		m.focus_on(id)
	_open_sheet()

func _close_sheet() -> void:
	main.sel_node = null
	if _sheet: _sheet.queue_free(); _sheet = null
	var m = main.stage.map
	if m: m.refresh(_map_data())
	if (GameSettings.pad_mode or main.kbd_mode):
		var reach: Array = Run.reachable(main.run)
		if not reach.is_empty() and _buttons.has(int(reach[0])): _buttons[int(reach[0])].grab_focus()

func _open_sheet() -> void:
	if _sheet: _sheet.queue_free()
	var run: Dictionary = main.run
	var n = Run.node(run, main.sel_node)
	if n == null: return
	var r := _has(Run.reachable(run), n.id)
	_sheet = StopCard.build(main, n, r, func(): _travel(n.id))
	add_child(_sheet)
	_sheet.reset_size()
	_place_sheet()
	if not Kit.calm():
		_sheet.modulate.a = 0
		create_tween().tween_property(_sheet, "modulate:a", 1.0, 0.18)
	if GameSettings.pad_mode or main.kbd_mode:
		var f := _find_meta(_sheet, "main")
		if f: f.grab_focus.call_deferred()

func _place_sheet() -> void:
	var z := _sheet.get_combined_minimum_size()
	var v := get_viewport_rect().size
	_sheet.position = Vector2((v.x - z.x) / 2, v.y - z.y - 110)

static func _has(a: Array, id) -> bool:
	for v in a:
		if int(v) == int(id): return true
	return false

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
			if e.pressed: _drag_from = e.position
			elif _sheet and e.position.distance_to(_drag_from) < 12: _close_sheet()   # a click elsewhere closes the pop-up
	elif e is InputEventMouseMotion and _drag:
		m.scroll(-e.relative.y * 0.03)
	elif e is InputEventScreenDrag:
		m.scroll(-e.relative.y * 0.03)

func default_focus() -> Control:
	var reach: Array = Run.reachable(main.run)
	if not reach.is_empty() and _buttons.has(int(reach[0])):
		return _buttons[int(reach[0])]
	return null
