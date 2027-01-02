# What stands round a relic's picture (docs/relic-icons.md, Round the picture): a gilt shrine with an arched top, rays behind the relic and its
# name on a ribbon, all drawn in ink like the relics themselves. Buildings have square cards in their faction's colour (card_paint.gd), so the outline alone says which is which.
# A relic of a faction or an element stands on its colour, with that one's own badge on the crest; one with a rule of its own on plum, with a gem.
# Drawn as SVG for the size it shows at, so it takes no room in the download.
extends RefCounted

const Pal := preload("res://godot/ui/theme/palette.gd")
const Icons := preload("res://godot/ui/core/icons.gd")
const Run := preload("res://godot/run/run.gd")

const INK_ := "#160d12"
const OWN := Color("#8c2f78")     # a relic with a rule of its own: a plum that no faction or element has
# the elements' colours on badges are pale: here the relic has to stand out from them
const ELEMENTS := {"Fire": Color("#d04c1c"), "Frost": Color("#3f97cc"), "Storm": Color("#7a64d8"), "Earth": Color("#94703a"), "Shadow": Color("#43307c"), "Light": Color("#d8a326")}
const OVER := 0.09                # how far the shrine reaches past its card on every side, in card widths

static func top(_id: String) -> float: return 0.07   # how much room its top needs over the picture, in card widths

static func tag_of(id: String) -> String:
	var r = Run.RELIC(id)
	return str(r.tag) if r != null and r.get("tag") != null else ""

static func colour(id: String) -> Color:
	var t := tag_of(id)
	return OWN if t == "" else ELEMENTS.get(t, Pal.FCOL.get(t, OWN))

# ---------- drawing ----------
static func _hx(c: Color) -> String: return "#" + c.to_html(false)
static func _tone(c: Color, s: float, v: float) -> String: return _hx(Color.from_hsv(c.h, clampf(c.s * s, 0, 1), clampf(c.v * v, 0, 1)))

# an arched outline in this box: shoulders at `rise` under its top, the lower corners cut
static func _arch(x: float, y: float, w: float, h: float, rise: float, cut: float) -> String:
	var m := x + w / 2
	return "M%.1f %.1fL%.1f %.1fL%.1f %.1fC%.1f %.1f %.1f %.1f %.1f %.1fC%.1f %.1f %.1f %.1f %.1f %.1fL%.1f %.1fL%.1f %.1fL%.1f %.1fZ" % [
		x + cut, y + h, x, y + h - cut, x, y + rise,
		x + w * 0.16, y + rise, x + w * 0.27, y, m, y,
		x + w * 0.73, y, x + w * 0.84, y + rise, x + w, y + rise,
		x + w, y + h - cut, x + w - cut, y + h, x + cut, y + h]

# the niche behind a relic: its colour, rays from (cx, cy), a pale ring, sparks. clip: the id of its outline
static func _rays(c: Color, x: float, y: float, w: float, h: float, cx: float, cy: float, r: float, n := 14) -> String:
	var s := "<rect x=\"%.1f\" y=\"%.1f\" width=\"%.1f\" height=\"%.1f\" fill=\"%s\"/>" % [x, y, w, h, _tone(c, 1.05, 0.62)]
	var far := w + h
	var d := ""
	for i in n:
		var a := TAU * (i + 0.25) / n
		var half := TAU / n * 0.25
		var p := Vector2.from_angle(a - half) * far; var q := Vector2.from_angle(a + half) * far
		d += "M%.1f %.1fL%.1f %.1fL%.1f %.1fZ" % [cx, cy, cx + p.x, cy + p.y, cx + q.x, cy + q.y]
	s += "<path d=\"%s\" fill=\"%s\"/>" % [d, _tone(c, 0.95, 0.86)]
	s += "<circle cx=\"%.1f\" cy=\"%.1f\" r=\"%.1f\" fill=\"%s\" stroke=\"%s\" stroke-width=\"%.1f\"/>" % [cx, cy, r, _tone(c, 0.82, 1.1), _tone(c, 1.1, 0.4), r * 0.035]
	s += "<circle cx=\"%.1f\" cy=\"%.1f\" r=\"%.1f\" fill=\"%s\"/>" % [cx, cy, r * 0.82, _tone(c, 0.62, 1.34)]
	return s

# the gilt band between two outlines: gold, lit from the upper left, dark at the lower right
static func _gilt(outer: String, k: float) -> String:
	return ("<path d=\"%s\" fill=\"#d99a2b\" stroke=\"%s\" stroke-width=\"%.1f\" stroke-linejoin=\"round\"/>" % [outer, INK_, 5.0 * k])

static func _spark(x: float, y: float, r: float, k: float) -> String:
	var q := r * 0.24
	return "<path d=\"M%.1f %.1fL%.1f %.1fL%.1f %.1fL%.1f %.1fL%.1f %.1fL%.1f %.1fL%.1f %.1fL%.1f %.1fZ\" fill=\"#fff3c4\" stroke=\"%s\" stroke-width=\"%.1f\" stroke-linejoin=\"round\"/>" % [x, y - r, x + q, y - q, x + r, y, x + q, y + q, x, y + r, x - q, y + q, x - r, y, x - q, y - q, INK_, 1.4 * k]

static func _lozenges(mid: float, y: float, k: float) -> String:
	var s := ""
	for j in [-1, 0, 1]:
		var z: float = (7.0 if j == 0 else 4.5) * k; var x: float = mid + j * 20 * k
		s += "<path d=\"M%.1f %.1fL%.1f %.1fL%.1f %.1fL%.1f %.1fZ\" fill=\"#e3ad3c\"/>" % [x, y - z, x + z, y, x, y + z, x - z, y]
	return s

static func _stud(x: float, y: float, r: float, k: float) -> String:
	return "<circle cx=\"%.1f\" cy=\"%.1f\" r=\"%.1f\" fill=\"#ffe08a\" stroke=\"%s\" stroke-width=\"%.1f\"/>" % [x, y, r, INK_, 1.8 * k]

static func _svg(key: String, w: float, h: float, body: String) -> Texture2D:
	return Icons.from_svg(key, "<svg viewBox=\"0 0 %.1f %.1f\">%s</svg>" % [w, h, body], int(ceilf(maxf(w, h) * 2)))

# the whole shrine for a card of this size; eye: where the relic's middle is, r: half its picture; base: where the ribbon's middle is,
# lozenges: where three gold ones stand in place of a count, 0 for none.
# It is OVER * size.x larger than the card on every side
static func shrine(id: String, size: Vector2, eye: Vector2, r: float, base: float, lozenges := 0.0) -> Texture2D:
	var k := size.x / 240.0
	var m := size.x * OVER
	var c := colour(id)
	var w := size.x; var h := size.y
	var t := maxf(7.0, 11.0 * k)
	var rise := w * 0.13
	var outer := _arch(m, m, w, h, rise, 12 * k)
	var inner := _arch(m + t, m + t, w - 2 * t, h - 2 * t, rise * 0.92, 7 * k)
	var s := "<defs><clipPath id=\"in\"><path d=\"%s\"/></clipPath></defs>" % inner
	s += "<path d=\"%s\" fill=\"#000\" opacity=\".38\" transform=\"translate(%.1f %.1f)\"/>" % [outer, 3 * k, 6 * k]
	s += _gilt(outer, k)
	var edge := _arch(m + t * 0.36, m + t * 0.36, w - t * 0.72, h - t * 0.72, rise * 0.97, 10 * k)
	s += "<path d=\"%s\" fill=\"none\" stroke=\"#8a5412\" stroke-width=\"%.1f\" transform=\"translate(%.1f %.1f)\"/>" % [edge, 2.4 * k, 1.2 * k, 1.6 * k]
	s += "<path d=\"%s\" fill=\"none\" stroke=\"#ffe79c\" stroke-width=\"%.1f\"/>" % [edge, 2.2 * k]
	s += "<g clip-path=\"url(#in)\">" + _rays(c, m, m, w, h, m + eye.x, m + eye.y, r)
	# ink in the upper corners and down the far side, and sparks where the relic leaves room
	for j in 5:
		var a := (j * 7.5 + 3) * k
		for g in [-1.0, 1.0]:
			var x0 := m + (t if g > 0 else w - t); var y0 := m + rise + t + a * 1.5
			s += "<path d=\"M%.1f %.1fL%.1f %.1f\" stroke=\"%s\" stroke-width=\"%.1f\" stroke-linecap=\"round\"/>" % [x0, y0, x0 + g * (24 - j * 4) * k, y0 - (17 - j * 3) * k, INK_, (3.4 - j * 0.45) * k]
	for p in [Vector2(-0.98, 0.62), Vector2(0.98, 0.5), Vector2(0.93, -0.78), Vector2(-0.9, -0.7)]:
		s += _spark(m + eye.x + p.x * r * 0.97, m + eye.y + p.y * r, (7.5 if p.y > 0 else 5.5) * k, k)
	# the dark foot under the ribbon
	var b := m + base
	s += "<rect x=\"%.1f\" y=\"%.1f\" width=\"%.1f\" height=\"%.1f\" fill=\"%s\"/>" % [m, b, w, h, _tone(c, 1.0, 0.3)]
	if lozenges > 0.0: s += _lozenges(m + w / 2, m + lozenges, k)
	s += "</g>"
	s += "<path d=\"%s\" fill=\"none\" stroke=\"%s\" stroke-width=\"%.1f\" stroke-linejoin=\"round\"/>" % [inner, INK_, 3.6 * k]
	for p in [Vector2(m + t * 0.9, m + h - t * 0.9), Vector2(m + w - t * 0.9, m + h - t * 0.9), Vector2(m + t * 0.5, m + rise + t * 0.9), Vector2(m + w - t * 0.5, m + rise + t * 0.9)]:
		s += _stud(p.x, p.y, 4.6 * k, k)
	s += _crest(id, m + w / 2, m + t * 0.5, k)
	return _svg("shrine/%s/%d/%d/%d/%d/%d/%d" % [id, w, h, eye.y, r, base, lozenges], w + 2 * m, h + 2 * m, s)

# the crest: wings of gold under a gem; a faction's or an element's badge is laid over it (crest_badge)
static func _crest(id: String, x: float, y: float, k: float) -> String:
	var s := "<path transform=\"translate(%.1f %.1f) scale(%.2f)\" d=\"M-46 10C-34 8 -26 2 -20 -10L0 -18L20 -10C26 2 34 8 46 10C34 18 22 18 14 15L0 20L-14 15C-22 18 -34 18 -46 10Z\" fill=\"#f0b93c\" stroke=\"%s\" stroke-width=\"3.4\" stroke-linejoin=\"round\"/>" % [x, y, k, INK_]
	if tag_of(id) != "": return s
	return s + "<g transform=\"translate(%.1f %.1f) scale(%.2f)\" stroke-linejoin=\"round\"><path d=\"M0 -19L15 -4L0 17L-15 -4Z\" fill=\"#d23fb0\" stroke=\"%s\" stroke-width=\"3.4\"/><path d=\"M0 -19L-15 -4L-5 -4Z\" fill=\"#ffc8f2\"/><path d=\"M-15 -4L-5 -4L0 17Z\" fill=\"#ec74cf\"/><path d=\"M15 -4L5 -4L0 17Z\" fill=\"#861f74\"/></g>" % [x, y, k, INK_]

# the ribbon a relic's name is on: as wide as it is given, its tails folded behind it
static func ribbon(size: Vector2, k: float, _id := "") -> Texture2D:
	var w := size.x; var h := size.y
	var f := 11.0 * k          # how much of each end is tail
	var d := 6.0 * k           # how much lower the tails hang
	var s := ""
	for side in [[0.0, 1.0], [w, -1.0]]:
		var x: float = side[0]; var g: float = side[1]
		s += "<path d=\"M%.1f %.1fL%.1f %.1fL%.1f %.1fL%.1f %.1fL%.1f %.1fZ\" fill=\"#b98d4a\" stroke=\"%s\" stroke-width=\"%.1f\" stroke-linejoin=\"round\"/>" % [
			x + g * 2 * k, d + 2 * k, x + g * f * 2, d + 2 * k, x + g * f * 2, h - 2 * k, x + g * 2 * k, h - 2 * k, x + g * f * 0.75, (h + d) / 2, INK_, 3.0 * k]
	s += "<path d=\"M%.1f %.1fH%.1fV%.1fH%.1fZ\" fill=\"#f3dfae\" stroke=\"%s\" stroke-width=\"%.1f\" stroke-linejoin=\"round\"/>" % [f, 2 * k, w - f, h - d, f, INK_, 3.2 * k]
	s += "<path d=\"M%.1f %.1fH%.1f\" stroke=\"#cfa869\" stroke-width=\"%.1f\"/><path d=\"M%.1f %.1fH%.1f\" stroke=\"#fff6d8\" stroke-width=\"%.1f\"/>" % [f + 2 * k, h - d - 4.4 * k, w - f - 2 * k, 3.0 * k, f + 2 * k, 5.2 * k, w - f - 2 * k, 2.4 * k]
	return _svg("relicname/%d/%d/%.2f" % [w, h, k], w, h, s)

# the chosen card's light, round the shrine's own outline
static func glow(size: Vector2, _id := "") -> Texture2D:
	var k := size.x / 240.0
	var m := size.x * OVER
	return _halo("relicglow/%d/%d" % [size.x, size.y], size, _arch(m, m, size.x, size.y, size.x * 0.13, 12 * k))

static func _halo(key: String, size: Vector2, outline: String) -> Texture2D:
	var m := size.x * OVER
	var s := ""
	for i in 6: s += "<path d=\"%s\" fill=\"none\" stroke=\"#ffd25a\" stroke-opacity=\"%.2f\" stroke-width=\"%.1f\" stroke-linejoin=\"round\"/>" % [outline, 0.16 + i * 0.05, (2 * m - 4) * (1.0 - i * 0.14)]
	return _svg(key, size.x + 2 * m, size.y + 2 * m, s)

# the same niche, wide, behind the relic on its sheet: no crest and no ribbon, since its name stands under it
static func niche(id: String, size: Vector2) -> Texture2D:
	var w := size.x; var h := size.y
	var k := h / 200.0
	var t := 10.0 * k
	var outer := _arch(3 * k, 3 * k, w - 6 * k, h - 8 * k, h * 0.14, 12 * k)
	var inner := _arch(3 * k + t, 3 * k + t, w - 6 * k - 2 * t, h - 8 * k - 2 * t, h * 0.13, 7 * k)
	var edge := _arch(3 * k + t * 0.36, 3 * k + t * 0.36, w - 6 * k - t * 0.72, h - 8 * k - t * 0.72, h * 0.137, 10 * k)
	var s := "<defs><clipPath id=\"in\"><path d=\"%s\"/></clipPath></defs>" % inner
	s += "<path d=\"%s\" fill=\"#000\" opacity=\".3\" transform=\"translate(%.1f %.1f)\"/>" % [outer, 2 * k, 4 * k] + _gilt(outer, k)
	s += "<path d=\"%s\" fill=\"none\" stroke=\"#ffe79c\" stroke-width=\"%.1f\"/>" % [edge, 2.2 * k]
	s += "<g clip-path=\"url(#in)\">" + _rays(colour(id), 0, 0, w, h, w / 2, h * 0.5, h * 0.44, 18)
	for p in [Vector2(-1.35, 0.35), Vector2(1.3, 0.5), Vector2(1.55, -0.3), Vector2(-1.6, -0.25), Vector2(-2.3, 0.45), Vector2(2.25, 0.2)]:
		s += _spark(w / 2 + p.x * h * 0.44, h / 2 + p.y * h * 0.5, (8.0 if p.y > 0.3 else 5.5) * k, k)
	s += "</g><path d=\"%s\" fill=\"none\" stroke=\"%s\" stroke-width=\"%.1f\" stroke-linejoin=\"round\"/>" % [inner, INK_, 3.4 * k]
	return _svg("relicniche/%s/%d/%d" % [id, w, h], w, h, s)

# a relic in a row of them (the top bar, the end of a run, Run history), px a side with its niche
static func token(id: String, px: int, tip := "") -> TextureRect:
	var t := TextureRect.new()
	t.texture = slot(id)
	t.custom_minimum_size = Vector2(px, px)
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	t.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	t.tooltip_text = tip
	t.mouse_filter = Control.MOUSE_FILTER_PASS if tip != "" else Control.MOUSE_FILTER_IGNORE
	var p := t.duplicate() as TextureRect
	p.texture = Icons.relic(id, 96)
	p.custom_minimum_size = Vector2.ZERO
	p.tooltip_text = ""
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	p.set_anchors_preset(Control.PRESET_FULL_RECT)
	var in_ := px * 0.1
	p.offset_left = in_; p.offset_right = -in_; p.offset_top = in_ * 1.15; p.offset_bottom = -in_ * 0.85
	t.add_child(p)
	return t

# a small arched niche for a relic in a row (the top bar, the end of a run, Run history)
static func slot(id: String) -> Texture2D:
	var s := "<defs><clipPath id=\"in\"><path d=\"%s\"/></clipPath></defs>" % _arch(9, 9, 78, 78, 10, 4)
	s += "<path d=\"%s\" fill=\"#f2bc45\" stroke=\"%s\" stroke-width=\"3\" stroke-linejoin=\"round\"/>" % [_arch(1.5, 1.5, 93, 93, 12, 8), INK_]
	s += "<path d=\"M5 88V16C16 15 26 6 48 6\" fill=\"none\" stroke=\"#fff0b4\" stroke-width=\"3\"/>"   # lit from the upper left; no more lines than this, or a small one's gold goes brown
	s += "<g clip-path=\"url(#in)\">" + _rays(colour(id), 0, 0, 96, 96, 48, 50, 37, 10) + "</g>"
	s += "<path d=\"%s\" fill=\"none\" stroke=\"%s\" stroke-width=\"2\" stroke-linejoin=\"round\"/>" % [_arch(9, 9, 78, 78, 10, 4), INK_]
	return Icons.from_svg("relicslot/" + id, "<svg viewBox=\"0 0 96 96\">%s</svg>" % s, 144)
