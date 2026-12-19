# The battle screen's painted look, made locally until the shared theme lands (godot/ui/theme): oak and brass panels,
# parchment cards, dark stone plaques and gold buttons, drawn once into small nine-slice pictures from the battle
# field's own painted textures (wood grain, cloth, stone) so the HUD matches the 3D world. Every control keeps
# ordinary theme names (panel, normal, hover, pressed, disabled, focus), so a shared Theme can replace all of it.
#
# Sizes: the HUD is laid out for a 1600×900 screen and scaled by k (see set_screen), so it reads the same at 1920×1080
# and on the Steam Deck (1280×800, where k stays at 0.9 or more so text stays readable at arm's length).
extends RefCounted

const P := preload("res://godot/ui/theme/palette.gd")
const PAINT := "res://godot/battle/textures/paint/"
const ICONS := "res://godot/battle_ui/icons/"

static var k := 1.0
static var text_k := 1.0      # Accessibility: Text size (1, 1.15, 1.3)
static var colorblind := false # Accessibility: Team colours, Colourblind-safe (blue against orange)
static var _boxes := {}
static var _grain := {}
static var _fonts := {}

static func set_screen(sz: Vector2) -> bool:
	var nk := clampf(minf(sz.x / 1600.0, sz.y / 900.0), 0.9, 2.0)
	if absf(nk - k) < 0.01: return false
	k = nk
	_boxes.clear()
	return true

static func px(v: float) -> int:
	return roundi(v * k)

# ---------- fonts ----------
static func font(kind := "body") -> Font:
	if _fonts.has(kind): return _fonts[kind]
	var f: Font = null
	var path: String = P.FONT_DISPLAY_PATH if kind == "display" else P.FONT_BODY_PATH
	if ResourceLoader.exists(path): f = load(path)
	else:
		var sf := SystemFont.new()
		if kind == "display":
			sf.font_names = PackedStringArray(["Cinzel", "Trajan Pro", "Bitstream Charter", "Georgia", "DejaVu Serif", "serif"])
			sf.font_weight = 700
		elif kind == "bold":
			sf.font_names = PackedStringArray(["Alegreya Sans", "Inter", "Liberation Sans", "DejaVu Sans", "sans-serif"])
			sf.font_weight = 700
		else:
			sf.font_names = PackedStringArray(["Alegreya Sans", "Inter", "Liberation Sans", "DejaVu Sans", "sans-serif"])
			sf.font_weight = 500
		sf.antialiasing = TextServer.FONT_ANTIALIASING_GRAY
		sf.hinting = TextServer.HINTING_LIGHT
		f = sf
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
	l.add_theme_font_size_override("font_size", px(size * text_k))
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
	r.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	r.add_theme_font_override("normal_font", font("body"))
	r.add_theme_font_override("bold_font", font("bold"))
	r.add_theme_font_size_override("normal_font_size", px(size * text_k))
	r.add_theme_font_size_override("bold_font_size", px(size * text_k))
	r.add_theme_color_override("default_color", col)
	if outline > 0:
		r.add_theme_color_override("font_outline_color", Color(0.07, 0.05, 0.06, 0.95))
		r.add_theme_constant_override("outline_size", px(outline))
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return r

# ---------- inline icons for RichTextLabel ----------
static func img(name: String, size := 18.0) -> String:
	return "[img=%dx%d]%s%s.svg[/img]" % [px(size * text_k), px(size * text_k), ICONS, name]

# the two sides' colours (Team colours: Standard or Colourblind-safe, docs/accessibility.md)
static func side_col(side: int) -> Color:
	if colorblind: return Color("#3A8DDE") if side == 0 else Color("#E69F00")
	return Color("#3d6fd6") if side == 0 else Color("#cc4538")

static func hp_grad(side: int) -> Array:
	if colorblind: return [[Color("#c8e8fb"), Color("#56B4E9"), Color("#1f5f8a")], [Color("#ffe1a0"), Color("#F0A500"), Color("#8a5a00")]][side]
	return [[Color("#b4efbf"), Color("#6FD08C"), Color("#2f7a46")], [Color("#ffe39a"), Color("#E8B84A"), Color("#a8601d")]][side]

static func coin(n, size := 17.0) -> String:
	return img("coin", size) + " " + str(int(n) if typeof(n) == TYPE_FLOAT and is_equal_approx(n, roundf(n)) else n)

static func icon_tex(name: String) -> Texture2D:
	var p := ICONS + name + ".svg"
	return load(p) if ResourceLoader.exists(p) else null

# ---------- the painted boxes ----------
# kinds: oak (wood panel, brass rim), parch (parchment, dark wood rim), stone (dark stone plaque, iron rim),
# gold (the main button), btn (an oak button), card (a shelf card), chip (a small dark pill), glass (see-through dark)
const KINDS := {
	"oak": {"top": "#6a4a30", "bot": "#3b2819", "grain": "6a4428_wood", "gk": 0.55, "rim": ["#f0cf85", "#b98a34", "#6e4a16"], "border": 4.0, "r": 12.0, "shadow": 10.0, "alpha": 0.97},
	"parch": {"top": "#f3e7c8", "bot": "#d8c39a", "grain": "efe6d2_cloth", "gk": 0.45, "rim": ["#8a6038", "#5a3b25", "#3a2616"], "border": 3.0, "r": 9.0, "shadow": 8.0, "alpha": 1.0},
	"stone": {"top": "#4a4352", "bot": "#2a2530", "grain": "8f8372_stone", "gk": 0.5, "rim": ["#e8c477", "#a87a2c", "#5c3e12"], "border": 3.0, "r": 10.0, "shadow": 10.0, "alpha": 0.94},
	"gold": {"top": "#ffe08a", "bot": "#c58a22", "grain": "e3b24f_metal", "gk": 0.35, "rim": ["#7a5014", "#4e320a", "#2e1d06"], "border": 3.0, "r": 11.0, "shadow": 6.0, "alpha": 1.0},
	"btn": {"top": "#7a5636", "bot": "#4a3020", "grain": "a5713f_wood", "gk": 0.5, "rim": ["#e8c477", "#a87a2c", "#5c3e12"], "border": 2.5, "r": 9.0, "shadow": 5.0, "alpha": 1.0},
	"card": {"top": "#f5ead0", "bot": "#dcc8a0", "grain": "f1e6cf_cloth", "gk": 0.4, "rim": ["#9a7448", "#6a4a2c", "#3a2616"], "border": 2.5, "r": 8.0, "shadow": 6.0, "alpha": 1.0},
	"chip": {"top": "#3a3240", "bot": "#241f29", "grain": "8f8372_stone", "gk": 0.3, "rim": ["#c9a45a", "#8a6a2c", "#4a3410"], "border": 1.5, "r": 8.0, "shadow": 3.0, "alpha": 0.95},
	"glass": {"top": "#1f1a24", "bot": "#120f15", "grain": "8f8372_stone", "gk": 0.25, "rim": ["#d9b062", "#8e6a28", "#4a3410"], "border": 2.0, "r": 10.0, "shadow": 8.0, "alpha": 0.86},
	"red": {"top": "#b4483a", "bot": "#6e2219", "grain": "c8473b_cloth", "gk": 0.35, "rim": ["#f0cf85", "#b98a34", "#6e4a16"], "border": 2.5, "r": 9.0, "shadow": 5.0, "alpha": 1.0},
}

# state: "" normal, "hover", "pressed", "disabled", "sel" (selected: a gold glow)
static func box(kind: String, state := "", pad := Vector4(-1, -1, -1, -1)) -> StyleBox:
	var key := "%s|%s|%s" % [kind, state, pad]
	if _boxes.has(key): return _boxes[key]
	var o: Dictionary = KINDS[kind]
	var sh: float = o.shadow * k
	var r: float = o.r * k
	var bd: float = o.border * k
	var tex := _make(o, state)
	var sb := StyleBoxTexture.new()
	sb.texture = tex
	var m := sh + r + bd + 3
	sb.texture_margin_left = m; sb.texture_margin_right = m; sb.texture_margin_top = m; sb.texture_margin_bottom = m
	# the picture is drawn at its own pixel size; the shadow sits outside the control's rect
	sb.expand_margin_left = sh; sb.expand_margin_right = sh; sb.expand_margin_top = sh * 0.6; sb.expand_margin_bottom = sh * 1.4
	var pp := pad * k if pad.x >= 0 else Vector4(r + bd, r * 0.6 + bd, r + bd, r * 0.6 + bd)
	sb.content_margin_left = pp.x; sb.content_margin_top = pp.y; sb.content_margin_right = pp.z; sb.content_margin_bottom = pp.w
	sb.axis_stretch_horizontal = StyleBoxTexture.AXIS_STRETCH_MODE_STRETCH
	sb.axis_stretch_vertical = StyleBoxTexture.AXIS_STRETCH_MODE_STRETCH
	_boxes[key] = sb
	return sb

static func _grain_img(name: String) -> Image:
	if _grain.has(name): return _grain[name]
	var img: Image = null
	var p := PAINT + name + ".png"
	if ResourceLoader.exists(p):
		img = (load(p) as Texture2D).get_image()
		if img.is_compressed(): img.decompress()
		img.convert(Image.FORMAT_RGB8)
	_grain[name] = img
	return img

# draws one nine-slice picture: soft drop shadow, a dark ink edge, a bevelled metal or wood rim, the grained body with
# a soft inner shadow, and a highlight line along the top inside the rim
static func _make(o: Dictionary, state: String) -> Texture2D:
	var sh: float = o.shadow * k; var r: float = o.r * k; var bd: float = o.border * k
	var W := int(ceil(2 * (sh + r + bd + 3) + 64))
	var H := int(ceil(2 * (sh + r + bd + 3) + 40))
	var img := Image.create(W, H, false, Image.FORMAT_RGBA8)
	var top := Color(o.top); var bot := Color(o.bot)
	var rim: Array = [Color(o.rim[0]), Color(o.rim[1]), Color(o.rim[2])]
	var lift := 1.0
	match state:
		"hover": lift = 1.13
		"pressed": lift = 0.86
		"disabled":
			top = top.lerp(Color(top.get_luminance(), top.get_luminance(), top.get_luminance()), 0.65).darkened(0.25)
			bot = bot.lerp(Color(bot.get_luminance(), bot.get_luminance(), bot.get_luminance()), 0.65).darkened(0.25)
			for i in 3: rim[i] = rim[i].lerp(Color(0.4, 0.38, 0.4), 0.6)
		"sel":
			rim = [Color("#fff4c4"), Color("#ffd86a"), Color("#c08a1e")]
			lift = 1.08
	var g := _grain_img(o.grain)
	var gk: float = o.gk
	var gmean := 0.5
	if g:
		var s := 0.0
		for i in 64: s += g.get_pixel((i * 37) % g.get_width(), (i * 53) % g.get_height()).get_luminance()
		gmean = s / 64.0
	var x0 := sh; var y0 := sh * 0.6; var x1 := W - sh; var y1 := H - sh * 1.4
	var alpha: float = o.alpha
	var glow := state == "sel"
	for y in H:
		for x in W:
			var px_ := Vector2(x + 0.5, y + 0.5)
			# signed distance to the rounded rect (negative inside)
			var q := Vector2(maxf(x0 + r - px_.x, px_.x - (x1 - r)), maxf(y0 + r - px_.y, px_.y - (y1 - r)))
			var d := Vector2(maxf(q.x, 0), maxf(q.y, 0)).length() + minf(maxf(q.x, q.y), 0.0) - r
			var c := Color(0, 0, 0, 0)
			if d > 0:
				var a := 0.42 * pow(1.0 - clampf(d / sh, 0, 1), 2.0)
				if glow: c = Color(1.0, 0.8, 0.3, 0.75 * pow(1.0 - clampf(d / sh, 0, 1), 1.6))
				else: c = Color(0.04, 0.02, 0.03, a)
			else:
				var v := clampf((px_.y - y0) / maxf(1.0, y1 - y0), 0, 1)
				if d > -1.4:
					c = Color(0.08, 0.05, 0.05, 1)
				elif d > -(1.4 + bd):
					# the rim: light at the top, dark at the bottom, a bright line in its middle
					var t := (-(d) - 1.4) / bd
					var base: Color = rim[1].lerp(rim[0], 1.0 - v) if v < 0.5 else rim[1].lerp(rim[2], (v - 0.5) * 2)
					c = base.lightened(0.25 * (1.0 - absf(t - 0.4) * 2.5)) if absf(t - 0.4) < 0.4 else base
					c.a = 1
				else:
					var body := top.lerp(bot, v)
					if g:
						var gp := g.get_pixel(int(x * 1.7 + 13) % g.get_width(), int(y * 1.7 + 7) % g.get_height()).get_luminance()
						body = body * (1.0 + (gp - gmean) * gk * 1.6)
					var inner := -(d + 1.4 + bd)
					body = body * lerpf(0.72, 1.0, clampf(inner / 7.0, 0, 1))
					if inner < 1.6 and v < 0.45: body = body.lightened(0.22)
					body = Color(body.r * lift, body.g * lift, body.b * lift)
					c = Color(body, alpha)
			img.set_pixel(x, y, c)
	return ImageTexture.create_from_image(img)

# ---------- controls ----------
static func panel(kind := "oak", pad := Vector4(-1, -1, -1, -1)) -> PanelContainer:
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", box(kind, "", pad))
	return p

static func focus_box() -> StyleBox:
	var key := "focus"
	if _boxes.has(key): return _boxes[key]
	var f := StyleBoxFlat.new()
	f.bg_color = Color(0, 0, 0, 0)
	f.draw_center = false
	f.border_color = Color("#ffd86a")
	f.set_border_width_all(px(3))
	f.set_corner_radius_all(px(12))
	f.expand_margin_left = px(4); f.expand_margin_right = px(4); f.expand_margin_top = px(4); f.expand_margin_bottom = px(4)
	f.shadow_color = Color(1.0, 0.78, 0.3, 0.55)
	f.shadow_size = px(8)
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
	b.add_theme_font_override("font", font("display" if kind == "gold" else "bold"))
	b.add_theme_font_size_override("font_size", px(size * text_k))
	var dark := kind == "gold" or kind == "card" or kind == "parch"
	var fc := Color("#2a1a08") if dark else Color("#f5ead0")
	b.add_theme_color_override("font_color", fc)
	b.add_theme_color_override("font_hover_color", fc)
	b.add_theme_color_override("font_pressed_color", fc)
	b.add_theme_color_override("font_focus_color", fc)
	b.add_theme_color_override("font_hover_pressed_color", fc)
	b.add_theme_color_override("font_disabled_color", Color(fc, 0.45))
	if not dark:
		b.add_theme_color_override("font_outline_color", Color(0.06, 0.04, 0.03, 0.9))
		b.add_theme_constant_override("outline_size", px(3))
	b.focus_mode = Control.FOCUS_ALL
	b.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
