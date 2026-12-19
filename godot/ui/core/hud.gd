# The run's top bar (src/run-ui.js renderHud): lives as hearts, crowns, relics and the pool (each opens its list),
# the floor you are on, and on the right Settings and the pause menu. A dark stone shelf in a brass rim.
extends Control

const Kit := preload("res://godot/ui/core/kit.gd")
const Pal := preload("res://godot/ui/theme/palette.gd")
const Icons := preload("res://godot/ui/core/icons.gd")
const Run := preload("res://godot/run/run.gd")

var main: Node
var _hearts: HBoxContainer
var _crowns: Label
var _relics: Button
var _pool: Button
var _floor: Label
var _last_crowns := -1

func _init() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE)
	offset_bottom = 92
	mouse_filter = Control.MOUSE_FILTER_IGNORE

func build() -> void:
	var bar := Kit.panel("Stone")
	bar.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE)
	bar.offset_left = 24; bar.offset_right = -24; bar.offset_top = 14; bar.offset_bottom = 86
	add_child(bar)
	var h := Kit.hbox(26)
	bar.add_child(h)
	_hearts = Kit.hbox(2)
	_hearts.tooltip_text = "Lives"
	_hearts.mouse_filter = Control.MOUSE_FILTER_PASS
	h.add_child(_hearts)
	h.add_child(_sep())
	var c := Kit.hbox(8)
	c.add_child(Kit.icon(Icons.run_icon("crown", 96), 42))
	_crowns = Kit.label("0", "Value")
	_crowns.add_theme_font_size_override("font_size", 34)
	c.add_child(_crowns)
	c.add_child(Kit.label("Crowns", "Small"))
	c.tooltip_text = "Crowns: your run money"
	c.mouse_filter = Control.MOUSE_FILTER_PASS
	h.add_child(c)
	h.add_child(_sep())
	_relics = Kit.btn("Relics 0", "icon", func(): if main: main.show_relics())
	_relics.icon = Icons.run_icon("relic", 64)
	_relics.tooltip_text = "Relics. Press to list them."
	h.add_child(_relics)
	_pool = Kit.btn("Pool 0", "icon", func(): if main: main.show_pool())
	_pool.icon = Icons.run_icon("pool", 64)
	_pool.tooltip_text = "Your building pool. Press to list it."
	h.add_child(_pool)
	h.add_child(Kit.spacer(0, 0, true))
	var fl := Kit.hbox(8)
	fl.add_child(Kit.icon(Icons.run_icon("floor", 64), 34))
	_floor = Kit.label("", "Subhead")
	fl.add_child(_floor)
	h.add_child(fl)
	h.add_child(_sep())
	var gear := Kit.btn("", "icon", func(): if main: main.open_settings())
	gear.icon = Icons.run_icon("gear", 64)
	gear.tooltip_text = "Settings"
	h.add_child(gear)
	var menu := Kit.btn("Menu", "icon", func(): if main: main.open_pause())
	menu.icon = Icons.glyph("menu", Color("#f4e4c1"), 48)
	menu.tooltip_text = "Pause: the run is saved"
	h.add_child(menu)

func _sep() -> Control:
	var r := ColorRect.new()
	r.color = Color(0.72, 0.57, 0.25, 0.45)
	r.custom_minimum_size = Vector2(2, 40)
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return r

func refresh(run: Dictionary) -> void:
	if run.is_empty(): return
	for ch in _hearts.get_children(): ch.queue_free()
	var mx := int(Run.CFG().lives)
	for i in mx:
		_hearts.add_child(Kit.icon(Icons.run_icon("heart" if i < int(run.lives) else "heart_lost", 96), 44))
	_hearts.tooltip_text = "Lives: %d of %d" % [int(run.lives), mx]
	var cr := int(run.crowns)
	_crowns.text = str(cr)
	if _last_crowns >= 0 and cr != _last_crowns and not Kit.calm():
		_crowns.pivot_offset = _crowns.size / 2
		var tw := create_tween()
		tw.tween_property(_crowns, "scale", Vector2.ONE * 1.35, 0.1)
		tw.tween_property(_crowns, "scale", Vector2.ONE, 0.2)
		_crowns.modulate = Pal.GOOD if cr > _last_crowns else Pal.BAD
		create_tween().tween_property(_crowns, "modulate", Color.WHITE, 0.6)
	_last_crowns = cr
	_relics.text = "Relics %d" % run.relics.size()
	_pool.text = "Pool %d" % run.pool.size()
	var F: int = run.map.floors.size()
	var f := 0
	if run.at != null:
		var n = Run.node(run, run.at)
		if n: f = int(n.floor) + 1
	_floor.text = ("Floor %d of %d" % [f, F]) if f > 0 else "At camp · %d floors" % F
