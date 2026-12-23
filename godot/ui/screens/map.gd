# The run map as the War Map (core/war_map.gd): the whole run on one still sheet.
# A button sits over every stop, so mouse, touch, keyboard and controller all pick stops the same way. Picking one opens a
# short pop-up beside it (core/stop_card.gd) where it hides the least of the road ahead; a click elsewhere, Escape or B
# closes it. A boss's rule shows when you pick the boss. Its button moves your banner there.
extends "res://godot/ui/core/screen.gd"

const WarMap := preload("res://godot/ui/core/war_map.gd")
var _buttons := {}
var _sheet: Control = null
var _map: WarMap
var _votes := {}                   # co-op: stop id -> the row of voters' colour rings under its button
const StopCard := preload("res://godot/ui/core/stop_card.gd")
const TeamStrip := preload("res://godot/ui/core/team_strip.gd")
const Coop := preload("res://godot/run/coop.gd")

func shows_hud() -> bool: return true
func can_pause() -> bool: return true
func music() -> String: return "map"

func enter(_d := {}) -> void:
	guide_screen = "map"
	mouse_filter = Control.MOUSE_FILTER_STOP
	var run: Dictionary = main.run
	main.stage.hide_stage()   # nothing 3D behind it
	_map = WarMap.new()
	add_child(_map)
	_map.setup(_map_data())
	# a button over every stop
	for row in run.map.floors:
		for n in row:
			var b := Kit.btn("", "clear", null, "", "page")
			b.tooltip_text = StopCard.kind_name(n)
			if Run.twist(n) != null: b.tooltip_text += ": " + Run.twist(n).name
			if Run.dareAt(run, n) != null: b.tooltip_text += ", " + Run.dareAt(run, n).name
			var id := int(n.id)
			b.pressed.connect(func(): _close_sheet() if main.sel_node != null and int(main.sel_node) == id and not GameSettings.pad_mode else _scout(id))
			for sg in [["mouse_entered", id], ["mouse_exited", null]]: b.connect(sg[0], func(): _map.hover = sg[1]; _map.queue_redraw())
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
	_map.resized.connect(_lay_out)
	_lay_out()
	refresh_votes()
	if main.sel_node != null:
		_scout(main.sel_node)

# co-op: each player's vote as their colour ring under the stop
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
	return {"run": run, "floors": run.map.floors, "at": run.at, "reach": Run.reachable(run), "visited": run.visited, "sel": main.sel_node}

func _lay_out() -> void:
	for id in _buttons:
		var b: Button = _buttons[id]
		var z := Vector2.ONE * (_map.stop_radius(id) * 2 + 8)
		b.custom_minimum_size = z
		b.size = z
		b.position = _map.stop_pos(id) - z / 2
		if _votes.has(id):
			var vr: Control = _votes[id]
			vr.size = Vector2(200, 42)
			vr.position = _map.stop_pos(id) + Vector2(-100, _map.stop_radius(id) - 8)
	if _sheet: _place_sheet()

func _scout(id) -> void:
	main.sel_node = int(id)
	_map.refresh(_map_data())
	_open_sheet()

func _close_sheet() -> void:
	var was = main.sel_node
	main.sel_node = null
	if _sheet: _sheet.queue_free(); _sheet = null
	_map.refresh(_map_data())
	if (GameSettings.pad_mode or main.kbd_mode) and was != null and _buttons.has(int(was)):
		_buttons[int(was)].grab_focus()

func _open_sheet() -> void:
	var again := _sheet != null
	if _sheet: _sheet.queue_free()
	var run: Dictionary = main.run
	var n = Run.node(run, main.sel_node)
	if n == null: return
	var r := _has(Run.reachable(run), n.id)
	_sheet = StopCard.build(main, n, r, func(): _travel(n.id))
	add_child(_sheet)
	_place_sheet()
	if not Kit.calm() and not again:
		_sheet.modulate.a = 0
		create_tween().tween_property(_sheet, "modulate:a", 1.0, 0.12)
	if GameSettings.pad_mode or main.kbd_mode:
		var f := _find_meta(_sheet, "main")
		if f: f.grab_focus.call_deferred()

func _place_sheet() -> void:
	_sheet.reset_size()
	var z := _sheet.get_combined_minimum_size()
	var top: float = 116.0 + (call("relic_room") if has_method("relic_room") else 0)   # clear of the relic icons under the top bar
	_sheet.position = _map.place_card(int(main.sel_node), z, top, main.team_strip.get_rect() if main.team_strip.visible else Rect2())
	_map.card = Rect2(_sheet.position, z)
	_map.queue_redraw()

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

func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.pressed and e.button_index in [MOUSE_BUTTON_LEFT, MOUSE_BUTTON_RIGHT] and _sheet:
		_close_sheet()   # a click or a tap elsewhere closes the pop-up

# your banner goes to the stop, then done (main.gd travel); false when there is nothing to show
func walk(id, done: Callable) -> bool:
	return _map.walk(int(id), done)

func default_focus() -> Control:
	var reach: Array = Run.reachable(main.run)
	if not reach.is_empty() and _buttons.has(int(reach[0])):
		return _buttons[int(reach[0])]
	return null
