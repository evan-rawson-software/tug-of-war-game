# The run map as the War Map (core/war_map.gd): the whole run on one sheet, wider than the screen, that scrolls from left
# to right (Evan, 2026-12-23). It opens on the stops you can go to next. Drag it with the mouse or a finger, turn the wheel,
# pull the bar along the bottom, or push the right stick; moving to a stop or picking one brings it into view.
# A button sits over every stop, so mouse, touch, keyboard and controller all pick stops the same way. Picking one opens a
# short pop-up beside it (core/stop_card.gd) where it hides the least of the road ahead; a click elsewhere, Escape or B
# closes it. A boss's rule shows when you pick the boss. Its button moves your banner there.
extends "res://godot/ui/core/screen.gd"

const WarMap := preload("res://godot/ui/core/war_map.gd")
var _buttons := {}
var _sheet: Control = null
var _map: WarMap
var _world: Control                # the map and everything standing on it; scrolling moves it
var _bar: HScrollBar
var _view := 0.0                   # how far the map is scrolled
var _wide := 0.0                   # the screen's width it was laid out for
var _drawn := false
var _goal := NAN                   # where it is gliding to
var _speed := 0.0                  # how fast it still runs after a drag is let go
var _held = null                   # a press on the map: [where, the view then]
var _dragged := false              # that press became a drag, so letting go picks nothing
var _votes := {}                   # co-op: stop id -> the row of voters' colour rings under its button
const StopCard := preload("res://godot/ui/core/stop_card.gd")
const TeamStrip := preload("res://godot/ui/core/team_strip.gd")
const Coop := preload("res://godot/run/coop.gd")
const VoteRoll := preload("res://godot/ui/core/vote_roll.gd")
var _at := []                      # where the run stood as this was drawn: [its stop, its loop]
var _rolling := false              # the roll for the next stop is on: nothing can be picked

func shows_hud() -> bool: return true
func can_pause() -> bool: return true
func music() -> String: return "map"

func enter(_d := {}) -> void:
	guide_screen = "map"
	mouse_filter = Control.MOUSE_FILTER_STOP
	var run: Dictionary = main.run
	_at = [run.at, Run.loopOf(run)]
	main.stage.hide_stage()   # nothing 3D behind it
	_map = WarMap.new()
	_world = Control.new()
	_world.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_world)
	_world.add_child(_map)
	_map.setup(_map_data())
	# a button over every stop
	for row in run.map.floors:
		for n in row:
			var b := Kit.btn("", "clear", null, "", "page")
			b.tooltip_text = StopCard.kind_name(n)
			var tw := Run.twists(run, n)
			if tw.size(): b.tooltip_text += ": " + " and ".join(tw.map(func(t): return t.name))
			if Run.dareAt(run, n) != null: b.tooltip_text += ", " + Run.dareAt(run, n).name
			if n.get("lost", false): b.tooltip_text += ", lost"
			var id := int(n.id)
			b.pressed.connect(_pick.bind(id))
			b.gui_input.connect(_map_input.bind(true))
			b.focus_entered.connect(func(): if GameSettings.pad_mode or main.kbd_mode: _bring(id))
			for sg in [["mouse_entered", id], ["mouse_exited", null]]: b.connect(sg[0], func(): _map.hover = sg[1]; _map.queue_redraw())
			_world.add_child(b)
			_buttons[id] = b
			if main.coop != null:
				var vr := Kit.hbox(4)
				vr.alignment = BoxContainer.ALIGNMENT_CENTER
				vr.mouse_filter = Control.MOUSE_FILTER_IGNORE
				vr.name = "Votes%d" % id
				_world.add_child(vr)
				_votes[id] = vr
			if n.type == "boss": b.set_meta("tut", "bossNode")
			if n.type == "midboss": b.set_meta("tut", "midbossNode")
	var reach: Array = Run.reachable(run)
	if not reach.is_empty() and _buttons.has(int(reach[0])):
		_buttons[int(reach[0])].set_meta("tut", "reachNode")
	_bar = HScrollBar.new()
	_bar.focus_mode = Control.FOCUS_NONE
	_bar.step = 1
	add_child(_bar)
	_bar.value_changed.connect(func(v: float): if absf(v - _view) > 1: _stop_moving(); _set_view(v))
	resized.connect(_resized)
	_lay_out()
	_home()
	refresh_votes()
	if main.sel_node != null:
		_scout(main.sel_node)

# co-op: each player's vote as their colour ring under the stop
func refresh_votes() -> void:
	if main.coop == null or main.run.get("coop") == null: return
	_show_votes(main.run.coop, main.run.coop.votes)
	if _sheet != null and main.sel_node != null:
		_open_sheet()

func _show_votes(c: Dictionary, votes: Array) -> Array:
	var rings := []   # every vote's ring by player, null for no vote
	rings.resize(votes.size())
	if Run.onePath(main.run): return rings   # nothing to vote on: the team strip says who is ready
	for id in _votes:
		var vr: HBoxContainer = _votes[id]
		for ch in vr.get_children(): ch.queue_free()
		for i in votes.size():
			if votes[i] != null and int(votes[i]) == int(id):
				var r := TeamStrip.Ring.new(Coop.color(i), 40, true)
				r.tooltip_text = "%s's vote" % c.names[i]
				vr.add_child(r)
				rings[i] = r
	return rings

# co-op: the team has voted. A split vote shows its roll (core/vote_roll.gd), then the banner goes to the stop, as in a solo
# run. Returns how many seconds it all takes
func show_roll(c: Dictionary) -> float:
	var roll: Dictionary = c.roll
	var to := int(roll.to)
	_rolling = true
	if _sheet: _sheet.queue_free(); _sheet = null
	_map.card = Rect2()
	_map.refresh(_map._d.merged({"sel": null}, true))   # still as it was before the move: main.run is past it already
	_bring(to)
	var rings := _show_votes(c, roll.votes)
	var on := rings.filter(func(r): return r != null)
	var split: bool = roll.votes.any(func(v): return v != null and int(v) != to)
	var sec := 0.0
	if split:
		var at := func(r): return _map.stop_pos(int(roll.votes[rings.find(r)]))
		on.sort_custom(func(a, b): return at.call(a).y < at.call(b).y if at.call(a).y != at.call(b).y else rings.find(a) < rings.find(b))
		var light := VoteRoll.new()
		light.name = "VoteRoll"
		light.setup(on, rings[int(roll.by)], func(r): return [at.call(r), _map.stop_radius(int(roll.votes[rings.find(r)]))], Kit.calm())
		_world.add_child(light)
		sec = light.seconds()
	if Kit.calm(): return sec
	var go := func():
		GameAudio.ui("whoosh")
		_map.walk(to, func(): pass)
	if sec > 0: create_tween().tween_callback(go).set_delay(sec)
	else: go.call()
	return sec + 0.65

func _map_data() -> Dictionary:
	var run: Dictionary = main.run
	return {"run": run, "floors": run.map.floors, "at": run.at, "reach": Run.reachable(run), "visited": run.visited, "sel": main.sel_node}

func _resized() -> void:
	var mid := _view + _wide / 2
	_lay_out()
	if _drawn: _set_view(mid - size.x / 2)   # what was in the middle stays there
	else: _home()

func _lay_out() -> void:
	_wide = size.x
	_map.size = Vector2(WarMap.wide(size), size.y)
	_bar.position = Vector2(size.x / 2 - 260, size.y - 20)
	_bar.size = Vector2(520, 12)
	_bar.max_value = _map.size.x
	_bar.page = size.x
	_bar.visible = _map.size.x > size.x + 1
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
	_set_view(_view)
	if _sheet: _place_sheet()

func _pick(id: int) -> void:
	if _rolling: return
	if _dragged: return   # the press was a drag that started on this stop
	if main.sel_node != null and int(main.sel_node) == id and not GameSettings.pad_mode: _close_sheet()
	else: _scout(id)

func _scout(id) -> void:
	_bring(int(id))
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
	_world.add_child(_sheet)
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
	var top := 116.0 + relic_room()   # clear of the relic icons under the top bar
	var id := int(main.sel_node)
	var from := _view_for(id)
	var off: Rect2 = main.team_strip.get_rect() if main.team_strip.visible else Rect2()
	off.position.x += from
	_sheet.position = _map.place_card(id, z, Rect2(from, top, size.x, size.y - top - 14), off)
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

# ---------- scrolling ----------
func _set_view(x: float) -> void:
	_view = clampf(x, 0, maxf(0, _map.size.x - size.x))
	_world.position.x = -roundf(_view)
	_bar.set_value_no_signal(_view)

func _stop_moving() -> void:
	_goal = NAN
	_speed = 0

func _glide(x: float) -> void:
	_speed = 0
	x = clampf(x, 0, maxf(0, _map.size.x - size.x))
	if Kit.calm() or main.instant or not is_inside_tree(): _goal = NAN; _set_view(x)
	else: _goal = x

# the stops you can go to next, a little left of the middle, so more of the road ahead shows than of the road behind
func _home() -> void:
	var ids: Array = Run.reachable(main.run)
	if ids.is_empty() and main.run.at != null: ids = [main.run.at]
	if ids.is_empty(): return
	var x := 0.0
	for id in ids: x += _map.stop_pos(int(id)).x / ids.size()
	_stop_moving()
	_set_view(x - size.x * 0.4)

# the nearest view that shows this stop with some road on both sides of it
func _view_for(id: int) -> float:
	var x := _map.stop_pos(id).x
	var edge := minf(300, size.x / 4)
	return clampf(clampf(_view if is_nan(_goal) else _goal, x + edge - size.x, x - edge), 0, maxf(0, _map.size.x - size.x))

func _bring(id: int) -> void:
	var x := _view_for(id)
	if absf(x - (_view if is_nan(_goal) else _goal)) > 1: _glide(x)

# the Guide points at a stop (guide.gd)
func bring_into_view(c: Control) -> void:
	for id in _buttons:
		if _buttons[id] == c: _bring(id)

func _process(dt: float) -> void:
	_drawn = true
	if _held != null: _speed *= exp(-14 * dt)   # held still, it stops
	if not is_nan(_goal):
		_set_view(lerpf(_view, _goal, 1 - exp(-11 * dt)))
		if absf(_view - _goal) < 1: _set_view(_goal); _goal = NAN
	elif _speed != 0 and _held == null:
		var was := _view
		_set_view(_view + _speed * dt)
		_speed *= exp(-5 * dt)
		if absf(_speed) < 20 or _view == was: _speed = 0

func on_look(v: Vector2, dt: float) -> void:
	_stop_moving()
	_set_view(_view + v.x * 1700 * dt)

# a press, a drag or the wheel, on the map itself or on one of its stops
func _map_input(e: InputEvent, on_stop := false) -> void:
	if e is InputEventPanGesture:
		_stop_moving()
		_set_view(_view + (e.delta.x + e.delta.y) * 40)
	elif e is InputEventMouseButton and e.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_LEFT, MOUSE_BUTTON_WHEEL_DOWN, MOUSE_BUTTON_WHEEL_RIGHT]:
		if e.pressed: _glide((_view if is_nan(_goal) else _goal) + (240 if e.button_index in [MOUSE_BUTTON_WHEEL_DOWN, MOUSE_BUTTON_WHEEL_RIGHT] else -240) * (e.factor if e.factor > 0 else 1.0))
	elif e is InputEventMouseButton and e.button_index in [MOUSE_BUTTON_LEFT, MOUSE_BUTTON_MIDDLE]:
		if e.pressed:
			_stop_moving()
			_dragged = false
			_held = [e.global_position.x, _view]
		elif _held != null:
			_held = null
			if _dragged:
				if Kit.calm(): _speed = 0
			elif not on_stop and _sheet: _close_sheet()   # a click or a tap elsewhere closes the pop-up
	elif e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_RIGHT and e.pressed and _sheet:
		_close_sheet()
	elif e is InputEventMouseMotion and _held != null:
		var dx: float = e.global_position.x - _held[0]
		if absf(dx) > 12: _dragged = true
		if _dragged:
			var was := _view
			_set_view(_held[1] - dx)
			_speed = clampf(lerpf(_speed, (_view - was) / maxf(get_process_delta_time(), 0.004), 0.4), -4000, 4000)

func _gui_input(e: InputEvent) -> void: _map_input(e)

# drawn again in place (a co-op vote came in): the map stays where the player had scrolled it
func place() -> Dictionary:
	var p := super()
	p.view = _view if is_nan(_goal) else _goal
	p.at = _at
	return p

func put_back(p: Dictionary) -> void:
	super(p)
	_stop_moving()
	if p.get("at") == _at: _set_view(p.view)

# your banner goes to the stop, then done (main.gd travel); false when there is nothing to show
func walk(id, done: Callable) -> bool:
	return _map.walk(int(id), done)

func default_focus() -> Control:
	var reach: Array = Run.reachable(main.run)
	if not reach.is_empty() and _buttons.has(int(reach[0])):
		return _buttons[int(reach[0])]
	return null
