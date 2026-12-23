# What each element is strong and weak against, as the tooltip on every element icon (Evan, 2026-12-22: "Have some sort of tooltip
# indicating what each element is good at or bad at when you hover over the element icons"). The one place for it: any screen that
# shows an element icon calls put(), or uses bb() where the tooltip is written as text (the battle HUD). The ring itself is
# ELEMENT_RING in game_data.json.
extends Control

const Self := "res://godot/ui/core/element_tip.gd"
const GD := preload("res://godot/sim/game_data.gd")
const Icons := preload("res://godot/ui/core/icons.gd")
const Look := preload("res://godot/battle_ui/ui_skin.gd")

static func edge() -> int:
	return roundi(float(GD.CFG.elementEdge) * 100)

# the tooltip as one line, for screen readers and for tooltips that are plain text
static func line(e: String) -> String:
	GD.ensure()
	return "%s: strong against %s (+%d%% damage), weak to %s (−%d%% damage)" % [e, GD.BEATS[e], edge(), GD.BEATEN_BY[e], edge()]

# the same in the battle HUD's own tooltips: two lines with the other elements' icons, or one that starts with its own
static func bb(e: String, px := 16.0, one := false) -> String:
	GD.ensure()
	return ((Look.img("e_" + e, px) + " Strong vs %s %s [color=#9fe0a0]+%d%%[/color], weak to %s %s [color=#ff9a7a]−%d%%[/color]") if one
		else "Strong against %s %s [color=#9fe0a0]+%d%%[/color]\nWeak to %s %s [color=#ff9a7a]−%d%%[/color]") % [
		Look.img("e_" + GD.BEATS[e], px), GD.BEATS[e], edge(), Look.img("e_" + GD.BEATEN_BY[e], px), GD.BEATEN_BY[e], edge()]

# gives any plain control (an icon, a chip, a button, a RichTextLabel with [hint]s) the tooltip. before: what its tooltip said already
static func put(c: Control, e: String, before := "") -> Control:
	c.tooltip_text = (before + "\n" if before != "" else "") + line(e)
	c.accessibility_name = e
	return dress(c)

# only the look: tooltips that hold an element's line are drawn with the icons
static func dress(c: Control) -> Control:
	c.set_script(load(Self))
	if c.mouse_filter == Control.MOUSE_FILTER_IGNORE: c.mouse_filter = Control.MOUSE_FILTER_PASS
	return c

func _make_custom_tooltip(text: String) -> Object:
	return view(text)

# the drawn tooltip for a text that holds an element's line; null (the ordinary tooltip) for any other
static func view(text: String) -> Control:
	GD.ensure()
	for e in GD.ELEMENTS:
		if not line(e) in text: continue
		var v := VBoxContainer.new()
		v.add_theme_constant_override("separation", 2)
		var before := text.replace(line(e), "").strip_edges()
		v.add_child(_words(before if before != "" else e))
		v.add_child(_row("Strong against", GD.BEATS[e], "+%d%% damage" % edge(), Color("#2c6b2f")))
		v.add_child(_row("Weak to", GD.BEATEN_BY[e], "−%d%% damage" % edge(), Color("#9a2f1f")))
		return v
	return null

static func _words(t: String, col = null) -> Label:
	var l := Label.new()
	l.text = t
	l.theme_type_variation = "TooltipLabel"
	if col != null: l.add_theme_color_override("font_color", col)
	return l

static func _row(what: String, e: String, much: String, col: Color) -> Control:
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 6)
	h.add_child(_words(what))
	var i := TextureRect.new()
	i.texture = Icons.element(e, 64)
	i.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	i.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	i.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	i.custom_minimum_size = Vector2(28, 28)
	h.add_child(i)
	h.add_child(_words(e))
	h.add_child(_words(much, col))
	return h
