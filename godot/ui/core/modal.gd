# A dialog over the current screen: the screen dims, an oak-framed parchment board drops in with a title ribbon,
# the content scrolls, and Close (B / Escape) puts it away. Used for the relic and pool lists and confirmations.
extends Control

const Kit := preload("res://godot/ui/core/kit.gd")

signal closed   # the player put it away (not when the screen under it changed)

var main: Node
var _close_btn: Button
var _board: Control

func _init() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP

func build(title: String, body: Control, wide := 1100, tall := 0) -> void:
	var dim := ColorRect.new(); dim.color = Kit.VEIL
	Kit.full(dim)
	dim.gui_input.connect(func(e): if e is InputEventMouseButton and e.pressed: close())
	add_child(dim)
	var c := CenterContainer.new(); Kit.full(c); c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(c)
	var frame := Kit.panel("DarkFrame")
	frame.custom_minimum_size = Vector2(wide, 0)
	c.add_child(frame)
	_board = frame
	var v := Kit.vbox(14)
	frame.add_child(v)
	var top := Kit.hbox(16)
	var t := Kit.label(title, "Heading")
	t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	top.add_child(t)
	_close_btn = Kit.btn("Close", "", close, "back")
	top.add_child(_close_btn)
	v.add_child(top)
	var parch := Kit.panel("Parchment")
	var sc := ScrollContainer.new()
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	sc.follow_focus = true
	var vp := get_viewport().get_visible_rect().size if is_inside_tree() else Vector2(1920, 1080)
	sc.custom_minimum_size = Vector2(wide - 80, tall if tall > 0 else vp.y - 340)
	body.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sc.add_child(body)
	parch.add_child(sc)
	v.add_child(parch)
	Kit.sfx("page")
	if not Kit.calm():
		frame.pivot_offset = Vector2(wide / 2.0, 300)
		frame.scale = Vector2(0.92, 0.92)
		frame.modulate.a = 0
		var tw := create_tween().set_parallel()
		tw.tween_property(frame, "scale", Vector2.ONE, 0.22).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		tw.tween_property(frame, "modulate:a", 1.0, 0.15)

func default_focus() -> Control:
	return _close_btn

func close() -> void:
	closed.emit()
	if main: main.close_overlay(self)
	else: queue_free()
