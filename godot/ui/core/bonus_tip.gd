# What the bonus of a faction or element does at each of its steps (2, 4 and 6; Aether's 1, 2 and 3): the rows the Bonuses window
# (bonus_window.gd) shows, and the same as a tooltip on faction icons and on the counts. A building's own text never says it
# (Evan, 2027-01-02: "only the buildings effects should be mentioned in the description").
extends Control

const Self := "res://godot/ui/core/bonus_tip.gd"
const GD := preload("res://godot/sim/game_data.gd")
const Theme_ := preload("res://godot/ui/theme/ui_theme.gd")
const WIDE := 520.0        # a tooltip's width

# [[step, its own name ("" but for the last), what it does]]. info: GD.BONUS_INFO's entry, or what this battle has made of it
static func rows(tag: String, info = null) -> Array:
	GD.ensure()
	var i: Array = info if info != null else GD.BONUS_INFO[tag]
	var at: Array = GD.steps(tag)
	return [[at[0], "", i[1]], [at[1], "", i[2]], [at[2], i[3].get_slice(": ", 0), i[3].substr(i[3].find(": ") + 2)]]

# the tooltip as plain text, for screen readers; view() draws it
static func plain(tag: String, n := -1) -> String:
	GD.ensure()
	var out := "%s: %s" % [tag if n < 0 else "%s %d" % [tag, n], GD.BONUS_INFO[tag][0]]
	for r in rows(tag): out += "\n%d: %s%s" % [r[0], r[1] + ": " if r[1] != "" else "", r[2]]
	return out

# gives any plain control the tooltip. n: your count, whose steps are lit; ring: an element's strong and weak lines under it
static func put(c: Control, tag: String, n := -1, ring := false) -> Control:
	c.tooltip_text = plain(tag, n)
	c.accessibility_name = tag
	c.set_script(load(Self))
	c.set_meta("bonus", [tag, n, ring])
	if c.mouse_filter == Control.MOUSE_FILTER_IGNORE: c.mouse_filter = Control.MOUSE_FILTER_PASS
	return c

func _make_custom_tooltip(_t: String) -> Object:
	var m: Array = get_meta("bonus")
	return view(m[0], m[1], m[2])

static func view(tag: String, n := -1, ring := false) -> Control:
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 4)
	v.add_child(_words("%s: %s" % [tag if n < 0 else "%s %d" % [tag, n], GD.BONUS_INFO[tag][0]]))
	for r in rows(tag):
		var l := _words((r[1] + ": " if r[1] != "" else "") + r[2])
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.custom_minimum_size.x = WIDE
		var h := HBoxContainer.new()
		h.add_theme_constant_override("separation", 10)
		h.add_child(step(r[0], n >= r[0]))
		h.add_child(l)
		v.add_child(h)
	if ring:
		var e: Control = load("res://godot/ui/core/element_tip.gd").view(load("res://godot/ui/core/element_tip.gd").line(tag))
		e.get_child(0).queue_free()   # its name, which stands above
		v.add_child(e)
	return v

# a step's number: on gold once it is reached
static func step(at: int, on: bool, size := 20) -> Label:
	var l := Label.new()
	l.name = "Step%d" % at
	l.text = str(at)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	l.set_meta("on", on)
	l.add_theme_font_override("font", Theme_.font("body_bold"))
	l.add_theme_font_size_override("font_size", Theme_.least(size))
	l.add_theme_color_override("font_color", Color("#2a1a08") if on else Color("#b9b0bc"))
	l.add_theme_constant_override("outline_size", 0)
	var s := Theme_.flat(Color("#e0ac45") if on else Color("#3a333f"), 6, Color.TRANSPARENT, 0, 0)
	s.content_margin_left = 9; s.content_margin_right = 9
	l.add_theme_stylebox_override("normal", s)
	return l

static func _words(t: String) -> Label:
	var l := Label.new()
	l.text = t
	l.theme_type_variation = "TooltipLabel"
	return l
