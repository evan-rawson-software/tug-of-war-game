# Asks before something that can't be taken back: what it is, what is lost, and two answers (Evan, 2026-12-31: "I dont like menu options changing.
# I think there should be a separate confirmation dialog"). It opens over the screen with main.ask(), and the button that opened it stays as it
# was. The safe answer comes first and has the focus; Escape and B give it too. It goes away with the button that asked, when the screen under
# it changes.
extends Control

const Kit := preload("res://godot/ui/core/kit.gd")
const Icons := preload("res://godot/ui/core/icons.gd")
const WIDE := 700          # wider than the pause menu, which it can lie over
const DOUBLE_MS := 250     # the second press of a double one doesn't answer

var main: Node
var _no: Button
var _from := 0

func _init() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	name = "Ask"

# o: {title, text (what is lost, or nothing), yes, no ("Cancel"), crowns (the yes button pays them: a crown on it), do (a Callable, after yes)}
func build(from: Node, o: Dictionary) -> void:
	from.tree_exited.connect(close, CONNECT_DEFERRED)
	_from = Time.get_ticks_msec()
	var dim := ColorRect.new(); dim.color = Kit.VEIL; Kit.full(dim); dim.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child(dim)
	var c := CenterContainer.new(); Kit.full(c); c.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child(c)
	var frame := Kit.panel("DarkFrame")
	frame.custom_minimum_size = Vector2(WIDE + 80, 0)
	c.add_child(frame)
	var v := Kit.vbox(20)
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	frame.add_child(v)
	for t in [[o.title, "Heading"], [o.get("text", ""), "Sub"]]:
		if t[0] == "": continue
		var l := Kit.label(t[0], t[1], true, HORIZONTAL_ALIGNMENT_CENTER)
		l.custom_minimum_size.x = WIDE
		v.add_child(l)
	_no = Kit.btn(o.get("no", "Cancel"), "title_gold", _answer.bind(Callable()), "back")
	_no.name = "No"
	var yes := Kit.btn(o.yes, "red", _answer.bind(o.do))
	yes.name = "Yes"
	if o.get("crowns", false):
		yes.icon = Icons.run_icon("crown", 64)
		yes.icon_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	var h := Kit.hbox(20, [_no, yes])
	for b in [_no, yes]:
		b.custom_minimum_size = Vector2((WIDE - 20) / 2.0, 76)
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.size_flags_vertical = Control.SIZE_FILL
	v.add_child(h)
	Kit.sfx("page")
	if not Kit.calm():
		frame.modulate.a = 0
		create_tween().tween_property(frame, "modulate:a", 1.0, 0.15)

func _answer(do: Callable) -> void:
	if is_queued_for_deletion() or not main.instant and Time.get_ticks_msec() - _from < DOUBLE_MS: return
	close()
	if do.is_valid(): do.call()

func default_focus() -> Control:
	return _no

func close() -> void:
	main.close_overlay(self)
