# The battle screen's look, now the game's one look: the shared theme's painted pictures (oak frames, parchment, dark
# stone, wood, gold and red buttons, card paper, the gold selection glow) and its fonts (godot/ui/theme/ui_theme.gd),
# sized for the battle HUD. The HUD's root also carries the shared Theme (battle_screen.gd), so tooltips, scroll bars
# and anything without its own style match the run screens.
#
# Sizes: the HUD is laid out for a 1600×900 screen and scaled by k (see set_screen), so it reads the same at 1920×1080
# and on the Steam Deck (1280×800, where k stays at 0.9 or more so text stays readable at arm's length).
extends RefCounted

const CT := preload("res://godot/ui/core/card_text.gd")
const Players := preload("res://godot/run/player_colors.gd")
const P := preload("res://godot/ui/theme/palette.gd")
const UITheme := preload("res://godot/ui/theme/ui_theme.gd")
const ICONS := "res://godot/battle_ui/icons/"

static var k := 1.0
static var text_k := 1.0      # Accessibility: Text size (1, 1.15, 1.3)
static var colorblind := false # Accessibility: Team colours, Colourblind-safe (blue against orange)
static var boost := 1.0       # small screens (the Steam Deck): text a little larger than the layout's scale
static var _shrink := 0.0
static var _boxes := {}
static var _fonts := {}
static var _theme: Theme
static var _theme_k := -1.0

# the run screens' Theme, for the battle HUD's root (rebuilt when the text size changes)
static func theme() -> Theme:
	if _theme == null or not is_equal_approx(_theme_k, text_k):
		_theme = UITheme.build(text_k)
		_theme_k = text_k
	return _theme

# sz: the screen in the layout's own units (1080 high or more, project.godot's stretch); px_high: the window in real pixels,
# which says how small the text ends up. True when the HUD has to be built again
static func set_screen(sz: Vector2, px_high: float) -> bool:
	var nk := clampf(minf(sz.x / 1600.0, sz.y / 900.0), 0.9, 2.0)
	var nb := clampf(1.2 / text_k, 1.0, 1.14) if px_high < 880.0 else 1.0   # no more than the console holds: a larger Text size has it already
	UITheme.set_window(sz.y, px_high)   # and what is the least that can be read there
	if absf(nk - k) < 0.01 and nb == boost and _shrink == UITheme.shrink: return false
	k = nk
	_shrink = UITheme.shrink
	_fonts.clear(); _theme = null
	boost = nb
	_boxes.clear()
	return true

static func px(v: float) -> int:
	return roundi(v * k)

# the size of text of a design size: with the text size picked, and never less than can be read (ui_theme.gd least())
static func fs(size: float, kind := "body") -> int:
	return UITheme.least(px(size * text_k * boost), kind)

# whether the writing has its least size here (a small window, the Steam Deck's): the tightest places set theirs another way
static func small() -> bool:
	return UITheme.shrink > 0.0

# ---------- fonts: the game's own (godot/ui/theme/ui_theme.gd), so both halves set type the same way ----------
# kind: display (Cinzel bold, titles and the main buttons), bold (Alegreya Sans Bold), body (Alegreya Sans)
static func font(kind := "body") -> Font:
	if _fonts.has(kind): return _fonts[kind]
	var f: Font = UITheme.font({"display": "display", "bold": "body_bold", "medium": "body_medium"}.get(kind, "body"))
	_fonts[kind] = f
	return f

# a label in the game's type: size in design pixels, an ink outline so it reads over the 3D field
static func label(text: String, size := 18.0, col: Color = P.TEXT, kind := "body", outline := 0.0) -> Label:
	var l := Label.new()
	l.text = text
	style_label(l, size, col, kind, outline)
	return l

static func style_label(l: Control, size := 18.0, col: Color = P.TEXT, kind := "body", outline := 0.0) -> void:
	l.add_theme_font_override("font", font(kind))
	l.add_theme_font_size_override("font_size", fs(size, kind))
	l.add_theme_color_override("font_color", col)
	if outline > 0:
		l.add_theme_color_override("font_outline_color", Color(0.07, 0.05, 0.06, 0.95))
		l.add_theme_constant_override("outline_size", px(outline))
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE

static func rich(size := 17.0, col: Color = P.TEXT, outline := 0.0) -> RichTextLabel:
	var r := RichTextLabel.new()
	r.bbcode_enabled = true
	r.fit_content = true
	r.scroll_active = false
	r.hint_underlined = false
	r.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	r.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS   # the stat icons are 96 px, shown at 16 to 30
	r.add_theme_font_override("normal_font", font("body"))
	r.add_theme_font_override("bold_font", font("bold"))
	r.add_theme_font_size_override("normal_font_size", fs(size))
	r.add_theme_font_size_override("bold_font_size", fs(size))
	r.add_theme_color_override("default_color", col)
	if outline > 0:
		r.add_theme_color_override("font_outline_color", Color(0.07, 0.05, 0.06, 0.95))
		r.add_theme_constant_override("outline_size", px(outline))
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return r

# ---------- inline icons for RichTextLabel ----------
static func img(name: String, size := 18.0) -> String:
	return "[img=%dx%d]%s%s.svg[/img]" % [px(size * text_k * boost), px(size * text_k * boost), ICONS, name]

# the two sides' colours (Team colours: Standard or Colourblind-safe, docs/accessibility.md)
static func side_col(side: int) -> Color:
	if side >= Players.FIRST: return Color(Players.cloth(side)[0])   # a co-op player's
	if colorblind: return Color("#3A8DDE") if side == 0 else Color("#E69F00")
	return Color("#3d6fd6") if side == 0 else Color("#cc4538")

static func hp_grad(side: int, safe := colorblind) -> Array:
	if safe: return [[Color("#c8e8fb"), Color("#56B4E9"), Color("#1f5f8a")], [Color("#ffe1a0"), Color("#F0A500"), Color("#8a5a00")]][side]
	return [[Color("#b4efbf"), Color("#6FD08C"), Color("#2f7a46")], [Color("#ffe39a"), Color("#E8B84A"), Color("#a8601d")]][side]

static func coin(n, size := 17.0) -> String:
	return img("coin", size) + " " + CT.whole(n)

static func icon_tex(name: String) -> Texture2D:
	var p := ICONS + name + ".svg"
	return load(p) if ResourceLoader.exists(p) else null

# ---------- the painted boxes: the shared theme's pictures (godot/ui/theme/textures, painted by paint_ui.py) ----------
# kinds: oak (wood panel in a brass frame), parch (parchment), stone (dark stone plaque), gold (the main button),
# btn (a wood plank button), card (a shelf card), chip (a small dark stone pill), glass (dark stone, a little
# see-through), red (a warning). Each: [normal, hover, pressed] pictures, the edge kept unstretched, alpha.
const SKIN := {
	"oak": [["frame_oak", "frame_oak", "frame_oak"], 34, 0.98],
	"console": [["console", "console", "console"], 64, 1.0],
	"console_mid": [["console_mid", "console_mid", "console_mid"], 64, 1.0],
	"pstone": [["panel_stone", "panel_stone", "panel_stone"], 34, 0.98],
	"slab": [["slab", "slab", "slab"], 20, 0.97],
	"cmd": [["cmd_normal", "cmd_hover", "cmd_pressed"], 16, 1.0, "cmd_disabled"],
	"slot": [["slot", "slot", "slot"], 16, 1.0],
	"parch": [["parchment_gold", "parchment_gold", "parchment_gold"], 26, 1.0],
	"stone": [["stone", "stone_hi", "stone"], 14, 0.95],
	"gold": [["btn_gold_normal", "btn_gold_hover", "btn_gold_pressed"], 14, 1.0],
	"btn": [["btn_wood_normal", "btn_wood_hover", "btn_wood_pressed"], 14, 1.0],
	"card": [["card", "card", "card"], 16, 1.0],
	"chip": [["stone", "stone_hi", "stone"], 7, 0.95],
	"glass": [["stone", "stone", "stone"], 14, 0.9],
	"red": [["btn_red_normal", "btn_red_hover", "btn_red_pressed"], 10, 1.0],
}
const BUTTONS := ["gold", "btn", "red", "chip", "cmd"]

# state: "" normal, "hover", "pressed", "disabled", "sel" (selected: the shared gold glow round it)
static func box(kind: String, state := "", pad := Vector4(-1, -1, -1, -1)) -> StyleBox:
	var key := "%s|%s|%s" % [kind, state, pad]
	if _boxes.has(key): return _boxes[key]
	var o: Array = SKIN[kind]
	var m: float = o[1]
	var sb := StyleBoxTexture.new()
	var pic: String = o[0][{"hover": 1, "pressed": 2}.get(state, 0)]
	if state == "disabled" and kind in BUTTONS: pic = o[3] if o.size() > 3 else "btn_stone_normal"
	sb.texture = UITheme.tex(pic + ".png")
	if state == "sel":
		sb.texture = _glowing(pic)
		sb.expand_margin_left = GLOW; sb.expand_margin_right = GLOW; sb.expand_margin_top = GLOW; sb.expand_margin_bottom = GLOW
		m += GLOW
	sb.texture_margin_left = m; sb.texture_margin_right = m; sb.texture_margin_top = m; sb.texture_margin_bottom = m
	sb.modulate_color = Color(1, 1, 1, o[2])
	if state == "disabled" and not kind in BUTTONS: sb.modulate_color = Color(0.7, 0.68, 0.66, o[2])
	if state == "hover" and o[0][1] == o[0][0]: sb.modulate_color = Color(1.0, 0.97, 0.9, o[2])
	var base := m - (GLOW if state == "sel" else 0.0)
	var pp := pad * k if pad.x >= 0 else Vector4(base, base * 0.7, base, base * 0.7)
	if state == "pressed" and kind in BUTTONS: pp += Vector4(0, 2, 0, -2)
	sb.content_margin_left = pp.x; sb.content_margin_top = pp.y; sb.content_margin_right = pp.z; sb.content_margin_bottom = pp.w
	_boxes[key] = sb
	return sb

const GLOW := 12.0
# a picture with the shared selection glow (select.png's gold) drawn round it
static func _glowing(pic: String) -> Texture2D:
	var img: Image = UITheme.tex(pic + ".png").get_image()
	if img.is_compressed(): img.decompress()
	img.convert(Image.FORMAT_RGBA8)
	var g := int(GLOW)
	var W := img.get_width() + 2 * g; var H := img.get_height() + 2 * g
	var out := Image.create(W, H, false, Image.FORMAT_RGBA8)
	var r := 10.0
	for y in H:
		for x in W:
			var q := Vector2(maxf(g + r - x - 0.5, x + 0.5 - (W - g - r)), maxf(g + r - y - 0.5, y + 0.5 - (H - g - r)))
			var d := Vector2(maxf(q.x, 0), maxf(q.y, 0)).length() + minf(maxf(q.x, q.y), 0.0) - r
			if d > -3.0:
				var a := 0.95 if d < 1.5 else 0.8 * pow(1.0 - clampf((d - 1.5) / (g - 1.5), 0, 1), 1.6)
				out.set_pixel(x, y, Color(1.0, 0.84, 0.42, a) if d < 1.5 else Color(1.0, 0.78, 0.3, a))
	out.blend_rect(img, Rect2i(Vector2i.ZERO, img.get_size()), Vector2i(g, g))
	return ImageTexture.create_from_image(out)

# ---------- controls ----------
static func panel(kind := "oak", pad := Vector4(-1, -1, -1, -1)) -> PanelContainer:
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", box(kind, "", pad))
	return p

static func focus_box() -> StyleBox:
	var key := "focus"
	if _boxes.has(key): return _boxes[key]
	var f := UITheme.sbt("focus.png", 30, Vector4.ZERO, 9.0)   # the run screens' gold focus glow
	_boxes[key] = f
	return f

# a painted button; kind: gold (the main action), btn (oak), red (a warning), chip (small dark)
static func button(text: String, kind := "btn", size := 18.0, pad := Vector4(-1, -1, -1, -1)) -> Button:
	var b := Button.new()
	b.text = text
	style_button(b, kind, size, pad)
	return b

static func style_button(b: Button, kind := "btn", size := 18.0, pad := Vector4(-1, -1, -1, -1)) -> void:
	b.add_theme_stylebox_override("normal", box(kind, "", pad))
	b.add_theme_stylebox_override("hover", box(kind, "hover", pad))
	b.add_theme_stylebox_override("pressed", box(kind, "pressed", pad))
	b.add_theme_stylebox_override("hover_pressed", box(kind, "pressed", pad))
	b.add_theme_stylebox_override("disabled", box(kind, "disabled", pad))
	b.add_theme_stylebox_override("focus", focus_box())
	b.add_theme_font_override("font", font("display" if kind in ["gold", "btn", "red"] else "bold"))
	b.add_theme_font_size_override("font_size", UITheme.least(px(size * text_k), "display" if kind in ["gold", "btn", "red"] else "body"))
	var dark := kind == "gold" or kind == "card" or kind == "parch"
	if kind == "cmd": b.add_theme_font_override("font", font("bold"))
	var fc := Color("#2a1a08") if dark else Color("#f5ead0")
	b.add_theme_color_override("font_color", fc)
	b.add_theme_color_override("font_hover_color", fc)
	b.add_theme_color_override("font_pressed_color", fc)
	b.add_theme_color_override("font_focus_color", fc)
	b.add_theme_color_override("font_hover_pressed_color", fc)
	b.add_theme_color_override("font_disabled_color", Color(fc, 0.45))
	if not dark:
		b.add_theme_color_override("font_outline_color", Color(0.08, 0.04, 0.02, 0.85))
		b.add_theme_constant_override("outline_size", px(4))
	else:
		b.add_theme_color_override("font_outline_color", Color(1, 0.94, 0.75, 0.35))
		b.add_theme_constant_override("outline_size", px(1))
	b.focus_mode = Control.FOCUS_ALL
	b.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	if not b.has_meta("sfx"):
		b.set_meta("sfx", true)
		b.pressed.connect(func(): sfx("confirm" if kind == "gold" else "click"))

# rows made again under a still mouse: while they had no places yet it counted as over the last of them. Looks once more where it is
static func mouse_again(c: Control) -> void:
	await c.get_tree().process_frame
	if is_instance_valid(c) and c.is_inside_tree(): c.get_viewport().update_mouse_cursor_state()

# the run screens' interface sounds (GameAudio), for the battle HUD's presses
static func sfx(name: String) -> void:
	var tree := Engine.get_main_loop() as SceneTree
	var a: Node = tree.root.get_node_or_null("GameAudio") if tree else null
	if a: a.ui(name)
