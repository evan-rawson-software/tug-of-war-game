# The game's painted interface theme, built in code from the textures that godot/ui/tools/paint_ui.py paints:
# oak panels in brass frames, parchment, dark stone, brass and wood buttons, a gold focus glow for controllers.
# Fonts: Cinzel for titles and buttons, Alegreya Sans for body text (both SIL Open Font License, godot/ui/fonts/).
# Every screen uses this one Theme (set on the root Control); type variations name the looks:
#   Buttons: (default) wood plank, GoldButton (the main action), RedButton (danger), TitleButton (title menu),
#            IconButton (small square), TabButton, ChoiceButton (Accessibility rows; toggle).
#   Panels:  (default) oak in a brass frame, Parchment, Stone, Card, DarkCard, Clear.
#   Labels:  Title, Heading, Subhead, Sub, Ink, InkHeading, InkRule, InkSmall, Small, Value, Glyph, EventText.
extends RefCounted

const Pal := preload("res://godot/ui/theme/palette.gd")
const TEX := "res://godot/ui/theme/textures/"

static var _fonts := {}

# ---- small windows, the Steam Deck's 1280x800 first ----
# There every capital and figure is at least LEAST window pixels tall, as Valve asks (Evan, 2026-12-23: "Yes, make them
# bigger"): sizes have a floor (least()) and the figures are the full-height ones, since Alegreya's own 0, 1 and 2 are
# only as tall as an x. In a window SMALL pixels high or more nothing changes.
const LEAST := 9.0
const SMALL := 880.0
static var shrink := 0.0   # window pixels to a unit of the layout, in a small window; 0 in any other

# sz_high: the screen's height in the layout's units; px_high: in the window's pixels. True when it changes the writing
static func set_window(sz_high: float, px_high: float) -> bool:
	var n := maxf(px_high / sz_high, 0.66) if px_high < SMALL and sz_high > 0 else 0.0   # a still smaller window keeps the Deck's sizes: larger ones wouldn't fit
	if is_equal_approx(n, shrink): return false
	shrink = n
	return true

# a font size, or the smallest that can be read in this window. The parts of a size its shortest figure takes: Cinzel 0.699, Alegreya Sans 0.594
static func least(size: int, kind := "body") -> int:
	if shrink == 0.0: return size
	return maxi(size, ceili(LEAST / shrink / (0.699 if kind.begins_with("display") else 0.594)))

# kind: display (Cinzel bold), display_black, body, body_bold, body_medium
static func font(kind: String) -> Font:
	if shrink > 0.0 and not kind.begins_with("display"):
		var key := kind + "|tall"
		if not _fonts.has(key):
			var v := FontVariation.new()
			v.base_font = _font(kind)
			v.opentype_features = {TextServerManager.get_primary_interface().name_to_tag("lnum"): 1}
			_fonts[key] = v
		return _fonts[key]
	return _font(kind)

static func _font(kind: String) -> Font:
	if _fonts.has(kind):
		return _fonts[kind]
	var path: String = {"display": Pal.FONT_DISPLAY_PATH, "display_black": Pal.FONT_DISPLAY_PATH, "body": Pal.FONT_BODY_PATH,
		"body_bold": Pal.FONT_BODY_BOLD_PATH, "body_medium": Pal.FONT_BODY_MEDIUM_PATH}.get(kind, Pal.FONT_BODY_PATH)
	var f: Font = null
	if ResourceLoader.exists(path):
		var base: FontFile = load(path)
		if kind.begins_with("display"):
			var v := FontVariation.new()
			v.base_font = base
			v.variation_opentype = {"wght": 900 if kind == "display_black" else 700}
			f = v
		else:
			f = base
	else:
		f = ThemeDB.fallback_font
	_fonts[kind] = f
	return f

static func tex(name: String) -> Texture2D:
	return load(TEX + name)

# a 9-slice box from a painted texture: m = how much of each edge stays unstretched, pad = content margins
static func sbt(name: String, m: float, pad := Vector4(16, 12, 16, 12), expand := 0.0) -> StyleBoxTexture:
	var s := StyleBoxTexture.new()
	s.texture = tex(name)
	s.texture_margin_left = m; s.texture_margin_right = m; s.texture_margin_top = m; s.texture_margin_bottom = m
	s.content_margin_left = pad.x; s.content_margin_top = pad.y; s.content_margin_right = pad.z; s.content_margin_bottom = pad.w
	if expand > 0:
		s.expand_margin_left = expand; s.expand_margin_right = expand; s.expand_margin_top = expand; s.expand_margin_bottom = expand
	return s

static func flat(col: Color, r := 10, border := Color(0, 0, 0, 0), bw := 0, pad := 8) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = col
	s.set_corner_radius_all(r)
	if bw > 0:
		s.border_color = border
		s.set_border_width_all(bw)
	s.content_margin_left = pad; s.content_margin_right = pad; s.content_margin_top = pad; s.content_margin_bottom = pad
	s.anti_aliasing = true
	return s

static func _button(t: Theme, type: String, kind: String, fcol: Color, size: int, pad: Vector4, fkind := "display") -> void:
	if type != "Button":
		t.set_type_variation(type, "Button")
	t.set_stylebox("normal", type, sbt("btn_%s_normal.png" % kind, 16, pad))
	t.set_stylebox("hover", type, sbt("btn_%s_hover.png" % kind, 16, pad))
	t.set_stylebox("pressed", type, sbt("btn_%s_pressed.png" % kind, 16, pad + Vector4(0, 2, 0, -2)))
	t.set_stylebox("hover_pressed", type, sbt("btn_%s_pressed.png" % kind, 16, pad + Vector4(0, 2, 0, -2)))
	t.set_stylebox("disabled", type, sbt("btn_stone_normal.png", 16, pad))
	t.set_stylebox("focus", type, sbt("focus.png", 30, Vector4.ZERO, 9.0))
	t.set_font("font", type, font(fkind))
	t.set_font_size("font_size", type, least(size, fkind))
	t.set_color("font_color", type, fcol)
	t.set_color("font_hover_color", type, fcol.lightened(0.12))
	t.set_color("font_pressed_color", type, fcol.darkened(0.1))
	t.set_color("font_hover_pressed_color", type, fcol)
	t.set_color("font_focus_color", type, fcol.lightened(0.12))
	t.set_color("font_disabled_color", type, Color("#8d8592"))
	var dark := fcol.get_luminance() < 0.4
	t.set_color("font_outline_color", type, Color(1, 0.94, 0.75, 0.35) if dark else Color(0.08, 0.04, 0.02, 0.85))
	t.set_constant("outline_size", type, 2 if dark else 5)
	t.set_constant("h_separation", type, 10)
	t.set_constant("icon_max_width", type, 40)

static func _label(t: Theme, type: String, fkind: String, size: int, col: Color, outline := 0, ocol := Color(0, 0, 0, 0.8), shadow := false) -> void:
	t.set_type_variation(type, "Label")
	t.set_font("font", type, font(fkind))
	t.set_font_size("font_size", type, least(size, fkind))
	t.set_color("font_color", type, col)
	t.set_constant("outline_size", type, outline)
	t.set_color("font_outline_color", type, ocol)
	if shadow:
		t.set_color("font_shadow_color", type, Color(0, 0, 0, 0.6))
		t.set_constant("shadow_offset_x", type, 0)
		t.set_constant("shadow_offset_y", type, 4)
		t.set_constant("shadow_outline_size", type, 6)

# s: the text size choice from Settings > Accessibility (1, 1.15 or 1.3)
static func build(s := 1.0) -> Theme:
	var t := Theme.new()
	var z := func(n: float) -> int: return int(round(n * s))
	t.default_font = font("body")
	t.default_font_size = least(z.call(26))

	# ---- buttons ----
	_button(t, "Button", "wood", Color("#f4e4c1"), z.call(26), Vector4(26, 12, 26, 14))
	_button(t, "GoldButton", "gold", Color("#2a1806"), z.call(28), Vector4(30, 14, 30, 16))
	_button(t, "RedButton", "red", Color("#fff1dc"), z.call(26), Vector4(26, 12, 26, 14))
	_button(t, "TitleButton", "wood", Color("#f8e6bd"), z.call(34), Vector4(40, 16, 40, 18))
	_button(t, "TitleGold", "gold", Color("#2a1806"), z.call(36), Vector4(40, 16, 40, 18))
	_button(t, "IconButton", "wood", Color("#f4e4c1"), z.call(24), Vector4(12, 10, 12, 12))
	_button(t, "TabButton", "wood", Color("#e8d6b0"), z.call(24), Vector4(22, 8, 22, 10))
	t.set_stylebox("pressed", "TabButton", sbt("btn_gold_normal.png", 16, Vector4(22, 8, 22, 10)))
	t.set_color("font_pressed_color", "TabButton", Color("#2a1806"))
	t.set_constant("outline_size", "TabButton", 0)
	_button(t, "ChoiceButton", "wood", Color("#e8d6b0"), z.call(22), Vector4(18, 8, 18, 10), "body_bold")
	t.set_stylebox("pressed", "ChoiceButton", sbt("btn_gold_normal.png", 16, Vector4(18, 8, 18, 10)))
	t.set_stylebox("hover_pressed", "ChoiceButton", sbt("btn_gold_hover.png", 16, Vector4(18, 8, 18, 10)))
	t.set_color("font_pressed_color", "ChoiceButton", Color("#2a1806"))
	t.set_color("font_hover_pressed_color", "ChoiceButton", Color("#2a1806"))
	t.set_constant("outline_size", "ChoiceButton", 0)
	# a clear button: used for cards and map stops, which draw themselves; only the focus glow shows
	t.set_type_variation("ClearButton", "Button")
	var none := StyleBoxEmpty.new()
	for st in ["normal", "hover", "pressed", "hover_pressed", "disabled"]:
		t.set_stylebox(st, "ClearButton", none)
	t.set_stylebox("focus", "ClearButton", sbt("focus.png", 30, Vector4.ZERO, 6.0))

	# ---- panels ----
	t.set_stylebox("panel", "PanelContainer", sbt("frame_oak.png", 34, Vector4(30, 26, 30, 28)))
	t.set_stylebox("panel", "Panel", sbt("frame_oak.png", 34, Vector4(30, 26, 30, 28)))
	# the RTS kit (paint_rts.py): parchment in a riveted gold band, stone slabs in gold (Evan: "warcraft 3 vibes")
	for v in [["Parchment", "parchment_gold.png", 26, Vector4(30, 24, 30, 26)], ["Stone", "slab.png", 22, Vector4(30, 12, 30, 14)],
			["StoneHi", "stone_hi.png", 18, Vector4(18, 10, 18, 12)], ["Card", "card.png", 20, Vector4(12, 12, 12, 12)],
			["DarkCard", "card_dark.png", 20, Vector4(18, 16, 18, 16)], ["DarkFrame", "frame_dark.png", 34, Vector4(30, 26, 30, 28)]]:
		t.set_type_variation(v[0], "PanelContainer")
		t.set_stylebox("panel", v[0], sbt(v[1], v[2], v[3]))
	t.set_type_variation("Clear", "PanelContainer")
	t.set_stylebox("panel", "Clear", StyleBoxEmpty.new())
	t.set_type_variation("Shade", "PanelContainer")
	t.set_stylebox("panel", "Shade", flat(Color(0.05, 0.03, 0.03, 0.72), 14, Color(0.72, 0.57, 0.25, 0.5), 2, 14))

	# ---- text ----
	t.set_color("font_color", "Label", Pal.TEXT)
	t.set_color("font_outline_color", "Label", Color(0.05, 0.03, 0.02, 0.9))
	t.set_constant("outline_size", "Label", 0)
	t.set_constant("line_spacing", "Label", 2)
	_label(t, "Title", "display_black", z.call(84), Color("#f8dc93"), 10, Color("#3a2208"), true)
	_label(t, "Heading", "display", z.call(40), Color("#f8dc93"), 6, Color("#2a1806"), true)
	_label(t, "Subhead", "display", z.call(28), Pal.GOLD_LIGHT, 4, Color("#1a0e04"))
	_label(t, "Sub", "body_medium", z.call(24), Color("#d6c8a8"), 3, Color(0.04, 0.02, 0.01, 0.8))
	_label(t, "Small", "body", z.call(20), Pal.MUTE, 2, Color(0.04, 0.02, 0.01, 0.7))
	_label(t, "Value", "display_black", z.call(40), Color("#fff1c8"), 6, Color("#1a0e04"))
	_label(t, "Ink", "body", z.call(24), Pal.INK)
	_label(t, "InkBold", "body_bold", z.call(24), Pal.INK)
	_label(t, "InkHeading", "display", z.call(30), Color("#4a2a0c"))
	_label(t, "InkSmall", "body", z.call(20), Pal.INK_MUTE)
	_label(t, "InkRule", "body_medium", int(24 * (1.0 + s)), Pal.INK)   # what a relic or a boon does, beside its card: the largest there is already, so it grows half as much
	_label(t, "EventText", "body_bold", int(23 * (1.0 + s)), Color("#fff6e0"), 7, Color("#140a04"))   # what an event does: the largest lines there are, so they grow half as much
	_label(t, "Glyph", "display", z.call(20), Color("#fff6dc"), 4, Color("#1a0e04"))
	_label(t, "CardName", "display", z.call(21), Color("#3a2208"))
	t.set_type_variation("InkRich", "RichTextLabel")
	t.set_color("default_color", "InkRich", Pal.INK)
	t.set_font("bold_font", "InkRich", font("body_bold"))
	t.set_font("normal_font", "InkRich", font("body"))
	t.set_font_size("normal_font_size", "InkRich", least(z.call(23)))
	t.set_font_size("bold_font_size", "InkRich", least(z.call(23)))
	t.set_color("default_color", "RichTextLabel", Pal.TEXT)
	t.set_font("normal_font", "RichTextLabel", font("body"))
	t.set_font("bold_font", "RichTextLabel", font("body_bold"))
	t.set_font_size("normal_font_size", "RichTextLabel", least(z.call(24)))
	t.set_font_size("bold_font_size", "RichTextLabel", least(z.call(24)))
	t.set_color("font_outline_color", "RichTextLabel", Color(0.05, 0.03, 0.02, 0.85))

	# ---- tooltips: parchment slips ----
	t.set_stylebox("panel", "TooltipPanel", sbt("parchment.png", 20, Vector4(16, 10, 16, 12)))
	t.set_color("font_color", "TooltipLabel", Pal.INK)
	t.set_font("font", "TooltipLabel", font("body_medium"))
	t.set_font_size("font_size", "TooltipLabel", least(z.call(22)))

	# ---- sliders and scroll bars ----
	var track := sbt("slider_track.png", 10, Vector4(0, 12, 0, 12))
	t.set_stylebox("slider", "HSlider", track)
	t.set_stylebox("grabber_area", "HSlider", sbt("slider_fill.png", 10, Vector4(0, 12, 0, 12)))
	t.set_stylebox("grabber_area_highlight", "HSlider", sbt("slider_fill.png", 10, Vector4(0, 12, 0, 12)))
	t.set_icon("grabber", "HSlider", tex("grabber.png"))
	t.set_icon("grabber_highlight", "HSlider", tex("grabber_hi.png"))
	t.set_stylebox("focus", "HSlider", sbt("focus.png", 30, Vector4.ZERO, 8.0))
	var sb := flat(Color(0.1, 0.07, 0.06, 0.6), 6)
	sb.content_margin_left = 6; sb.content_margin_right = 6
	t.set_stylebox("scroll", "VScrollBar", sb)
	t.set_stylebox("scroll", "HScrollBar", sb)
	for st in ["grabber", "grabber_highlight", "grabber_pressed"]:
		var g := flat(Pal.BRASS if st == "grabber" else Pal.GOLD_LIGHT, 6, Color("#5a3a0c"), 1, 0)
		t.set_stylebox(st, "VScrollBar", g)
		t.set_stylebox(st, "HScrollBar", g)
	# ---- text fields (the co-op screen's name, room code and address): writing on parchment ----
	t.set_stylebox("normal", "LineEdit", sbt("parchment.png", 20, Vector4(20, 10, 20, 10)))
	t.set_stylebox("read_only", "LineEdit", sbt("parchment.png", 20, Vector4(20, 10, 20, 10)))
	t.set_stylebox("focus", "LineEdit", sbt("focus.png", 30, Vector4.ZERO, 8.0))
	t.set_font("font", "LineEdit", font("body_bold"))
	t.set_font_size("font_size", "LineEdit", least(z.call(28)))
	t.set_color("font_color", "LineEdit", Pal.INK)
	t.set_color("font_placeholder_color", "LineEdit", Color(Pal.INK_MUTE, 0.7))
	t.set_color("caret_color", "LineEdit", Pal.INK_RED)
	t.set_color("selection_color", "LineEdit", Color(0.85, 0.64, 0.25, 0.45))
	t.set_color("font_selected_color", "LineEdit", Pal.INK)
	t.set_constant("caret_width", "LineEdit", 3)
	t.set_constant("separation", "VBoxContainer", z.call(12))
	t.set_constant("separation", "HBoxContainer", z.call(12))
	t.set_constant("h_separation", "GridContainer", z.call(16))
	t.set_constant("v_separation", "GridContainer", z.call(16))
	return t
