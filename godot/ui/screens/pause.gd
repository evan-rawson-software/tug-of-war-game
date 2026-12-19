# The pause menu on run screens (Escape, B with nothing to close, or the HUD's Menu): the run is saved after every
# step, so leaving is always safe. Resume, Settings, Your pool, Save and return to the title, Quit the game.
extends Control

const Kit := preload("res://godot/ui/core/kit.gd")
const Icons := preload("res://godot/ui/core/icons.gd")

var main: Node
var _first: Button

func _init() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP

func build() -> void:
	var dim := ColorRect.new(); dim.color = Color(0.02, 0.01, 0.01, 0.75); Kit.full(dim); add_child(dim)
	var c := CenterContainer.new(); Kit.full(c); c.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child(c)
	var frame := Kit.panel("DarkFrame")
	frame.custom_minimum_size = Vector2(620, 0)
	c.add_child(frame)
	var v := Kit.vbox(16)
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	frame.add_child(v)
	var crest := Kit.icon(Icons.crest(360), 200)
	crest.custom_minimum_size = Vector2(300, 150)
	v.add_child(crest)
	v.add_child(Kit.label("Paused", "Heading", false, HORIZONTAL_ALIGNMENT_CENTER))
	v.add_child(Kit.label("Your run is saved after every step.", "Sub", true, HORIZONTAL_ALIGNMENT_CENTER))
	_first = Kit.btn("Resume", "title_gold", close, "back")
	for b in [_first,
			Kit.btn("Settings", "title", func(): close(); main.open_settings()),
			Kit.btn("Your pool", "title", func(): close(); main.show_pool()),
			Kit.btn("Save and return to title", "title", func(): close(); main.to_title()),
			Kit.btn("Quit the game", "title", func(): main.quit_game())]:
		b.custom_minimum_size = Vector2(520, 76)
		v.add_child(b)
	if not Kit.calm():
		frame.modulate.a = 0
		create_tween().tween_property(frame, "modulate:a", 1.0, 0.15)
	Kit.sfx("page")

func default_focus() -> Control:
	return _first

func close() -> void:
	queue_free()
	if main: main.call_deferred("focus_default")
