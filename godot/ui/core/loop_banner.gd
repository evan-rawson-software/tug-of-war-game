# An Endless run's next loop, once, when its map first shows (main.gd _show_loop): which loop it is and the rule it adds; after the last of
# those only that enemies keep getting stronger. It stands to the right of the first stops, clear of them, of co-op's vote rings under them and
# of the team strip. Any press closes it. A click does what it would have done as well, and the wheel only scrolls the map.
extends Control

const Kit := preload("res://godot/ui/core/kit.gd")
const Icons := preload("res://godot/ui/core/icons.gd")
const Run := preload("res://godot/run/run.gd")
const Pal := preload("res://godot/ui/theme/palette.gd")

var main: Node
var _t := 0.0

func _init() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	focus_mode = Control.FOCUS_ALL
	name = "LoopBanner"

# the rule that came with this loop, or null once it has them all
static func new_rule(run: Dictionary):
	var rules := Run.tierRules(run)
	return rules.back() if rules.size() == Run.loopOf(run) - 1 and not rules.is_empty() else null

func build(run: Dictionary) -> void:
	var rule = new_rule(run)
	var v := Kit.vbox(0)
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.set_anchors_preset(Control.PRESET_CENTER)
	v.grow_horizontal = Control.GROW_DIRECTION_BOTH; v.grow_vertical = Control.GROW_DIRECTION_BOTH
	v.offset_left = 60; v.offset_right = 60; v.offset_top = 20; v.offset_bottom = 20
	add_child(v)
	var top := Kit.ribbon("Loop %d" % Run.loopOf(run))
	top.mouse_filter = Control.MOUSE_FILTER_IGNORE
	top.z_index = 1
	v.add_theme_constant_override("separation", -26)   # the ribbon lies over the panel's edge
	v.add_child(top)
	var said := Kit.vbox(4)
	said.alignment = BoxContainer.ALIGNMENT_CENTER
	if rule != null:
		var nm := Kit.label(rule.name, "Subhead")
		nm.add_theme_color_override("font_color", Pal.GOLD_LIGHT)
		said.add_child(nm)
	var line := Kit.label(rule.text if rule != null else "Enemies keep getting stronger.", "", true)
	line.name = "Line"
	line.custom_minimum_size.x = 480
	said.add_child(line)
	var row := Kit.hbox(22, [Kit.icon(Icons.tier(rule.id, 192) if rule != null else Icons.loop(192), 84), said])
	var p := Kit.panel("DarkFrame", Kit.margin(row, 8, 24, 8, 4))
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	p.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	v.add_child(p)
	Kit.sfx("chime")
	if Kit.calm() or main.instant: return
	modulate.a = 0.0
	create_tween().tween_property(self, "modulate:a", 1.0, 0.2)

func default_focus() -> Control: return self

# the team went on without this player's press
func _process(dt: float) -> void:
	_t += dt
	if main.screen_name != "map": close()

func _input(e: InputEvent) -> void:
	if _t < 0.15 or is_queued_for_deletion() or main.top_overlay() != self: return
	if e is InputEventMouseButton or e is InputEventScreenTouch:
		var wheel: bool = e is InputEventMouseButton and e.button_index >= MOUSE_BUTTON_WHEEL_UP and e.button_index <= MOUSE_BUTTON_WHEEL_RIGHT
		if e.pressed and not wheel: close()
	elif (e is InputEventKey or e is InputEventJoypadButton) and e.pressed and not e.is_echo():
		get_viewport().set_input_as_handled()
		close()

func handle(_e: InputEvent) -> bool: return true

func close() -> void:
	if main: main.close_overlay(self)
	else: queue_free()
