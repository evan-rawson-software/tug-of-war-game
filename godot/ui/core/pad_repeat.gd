# Holding the D-pad or the left stick repeats the step (docs/controls.md, "Hold to repeat"), on every screen and on the
# battle's board alike: Godot repeats a held key but not a held controller button. Made by GameSettings, so it is always
# there and sees the input before any control does.
# A tilted stick or a pulled trigger sends a stream of events while it moves; each push counts once here, then repeats.
extends Node

const FIRST := 0.45       # seconds until the second step
const NEXT := 0.11        # and between the ones after it
const DIRS := ["ui_up", "ui_down", "ui_left", "ui_right"]

var _held: Array = []     # what is held, the newest last: [the button or axis it is held with, its action]
var _wait := 0.0

func _ready() -> void:
	Input.joy_connection_changed.connect(func(_id, _on): _held.clear())   # unplugged, it never says that it let go

func _input(e: InputEvent) -> void:
	if e is InputEventJoypadButton:
		var a := _dir(e)
		if a != "": _hold("button%d" % e.button_index, a if e.pressed else "")
	elif e is InputEventJoypadMotion and e.axis in [JOY_AXIS_LEFT_X, JOY_AXIS_LEFT_Y, JOY_AXIS_TRIGGER_RIGHT]:
		var by := "axis%d" % e.axis
		var a := _dir(e)
		if e.axis == JOY_AXIS_TRIGGER_RIGHT and e.is_action_pressed("tow_speed"): a = "tow_speed"
		var was := _action(by)
		if a == "" and was != "" and absf(e.axis_value) > 0.4: a = was   # a thumb that shakes at the edge doesn't let go
		if a != "" and a == was: get_viewport().set_input_as_handled()   # the same push, a little further
		else: _hold(by, a)

func _dir(e: InputEvent) -> String:
	for a in DIRS:
		if InputMap.event_is_action(e, a) and (e is InputEventJoypadButton or e.is_action_pressed(a)): return a
	return ""

func _action(by: String) -> String:
	for h in _held: if h[0] == by: return h[1]
	return ""

func _hold(by: String, action: String) -> void:
	_held = _held.filter(func(h): return h[0] != by)
	if action != "": _held.append([by, action])
	_wait = FIRST

func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT: _held.clear()

func _process(dt: float) -> void:
	if _held.is_empty() or not _held[-1][1] in DIRS: return
	_wait -= minf(dt, 0.1)   # a slow frame isn't a longer push
	if _wait > 0: return
	_wait = NEXT
	if get_viewport().gui_get_focus_owner() is Range: return   # a slider repeats by itself
	var e := InputEventAction.new()
	e.action = _held[-1][1]; e.pressed = true
	get_viewport().push_input(e)
