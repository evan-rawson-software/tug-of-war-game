# What stands round the picture of a boon and of the market's other wares (docs/relic-icons.md, Round the picture), drawn in ink like the relics' shrine
# (relic_frame.gd), each with an outline of its own. A boon is set in a gem, cut flat at the corners, under a gold star: its plate's colour. Land, Bigger
# deck and New element lie on a stall of the market: a striped awning, a cloth or a view behind them and a wooden sign.
# The same functions as relic_frame.gd has, so tile.gd and the sheet take either. Ids: "boon_<id>", "land", "slot", "retune".
extends RefCounted

const RelicFrame := preload("res://godot/ui/core/relic_frame.gd")

const INK_ := RelicFrame.INK_
const OVER := RelicFrame.OVER
const CREAM := "#fbeecb"
const BOONS := {"vigor": "#3f9a52", "might": "#c8323c", "haste": "#3f8ee0", "chest": "#8a4fd0", "tribute": "#1d8a8c"}   # the colour of its icon's plate (tools/blender/ink/relics/boon_*.py)
const WARES := {"land": Color("#3f9440"), "slot": Color("#2f66b0"), "retune": Color("#7b3fa8")}   # the awning's stripes

static func is_boon(id: String) -> bool: return id.begins_with("boon_")
static func tag_of(_id: String) -> String: return ""   # no badge on top
static func top(id: String) -> float: return 0.07 if is_boon(id) else 0.125   # how much room its top needs over the picture, in card widths
static func head(id: String) -> float: return 0.18 if is_boon(id) else 0.27   # and on the sheet, in heights of it
static func colour(id: String) -> Color: return Color(BOONS[id.trim_prefix("boon_")]) if is_boon(id) else WARES[id]

static func _tone(c: Color, s: float, v: float) -> String: return RelicFrame._tone(c, s, v)
static func _path(d: String, fill: String, line := 0.0, more := "") -> String:
	return "<path d=\"%s\" fill=\"%s\"%s stroke-linejoin=\"round\" stroke-linecap=\"round\" %s/>" % [d, fill, "" if line <= 0 else " stroke=\"%s\" stroke-width=\"%.1f\"" % [INK_, line], more]
static func _poly(pts: Array) -> String: return "M" + "L".join(pts.map(func(p): return "%.1f %.1f" % [p.x, p.y])) + "Z"

static func _eight(b: Rect2, hi: float, lo: float) -> Array:   # a box with its upper corners cut by hi and its lower ones by lo, clockwise from the upper left
	var e := b.end; var p := b.position
	return [Vector2(p.x + hi, p.y), Vector2(e.x - hi, p.y), Vector2(e.x, p.y + hi), Vector2(e.x, e.y - lo), Vector2(e.x - lo, e.y), Vector2(p.x + lo, e.y), Vector2(p.x, e.y - lo), Vector2(p.x, p.y + hi)]

# ---------- the card ----------
# as relic_frame.gd shrine(): OVER * size.x larger than the card on every side
static func shrine(id: String, size: Vector2, eye: Vector2, r: float, base: float, mark := 0.0) -> Texture2D:
	var k := size.x / 240.0
	var at := Vector2.ONE * size.x * OVER
	var b := Rect2(at, size)
	var s := _gem(id, b, at + eye, r, at.y + base, k) if is_boon(id) else _stall(id, b, at + eye, r, at.y + base, k)
	if mark > 0.0: s += RelicFrame._lozenges(at.x + size.x / 2, at.y + mark, k)
	return RelicFrame._svg("ware/%s/%d/%d/%d/%d/%d/%d" % [id, size.x, size.y, eye.y, r, base, mark], size.x + 2 * at.x, size.y + 2 * at.y, s)

# the same, wide, behind the picture on its sheet
static func niche(id: String, size: Vector2) -> Texture2D:
	var k := size.y / 200.0
	var b := Rect2(4 * k, 25 * k, size.x - 8 * k, size.y - 31 * k) if is_boon(id) else Rect2(12 * k, 24 * k, size.x - 24 * k, size.y - 30 * k)
	var eye := size * Vector2(0.5, 0.5 + head(id) / 2 - 0.05)
	return RelicFrame._svg("wareniche/%s/%d/%d" % [id, size.x, size.y], size.x, size.y,
		_gem(id, b, eye, size.y * 0.41, INF, k) if is_boon(id) else _stall(id, b, eye, size.y * 0.38, INF, k))

# a boon's gem: gilt round a cut stone, whose facets catch the light from the upper left
static func _gem(id: String, b: Rect2, eye: Vector2, r: float, base: float, k: float) -> String:
	var c := colour(id)
	var t := maxf(7.0, 11.0 * k)
	var hi := minf(b.size.x, b.size.y) * 0.15
	var lo := hi * 0.72
	var outer := _eight(b, hi, lo)
	var inner := _eight(b.grow(-t), hi * 0.86, lo * 0.8)
	var s := "<defs><clipPath id=\"in\"><path d=\"%s\"/></clipPath></defs>" % _poly(inner)
	s += "<path d=\"%s\" fill=\"#000\" opacity=\".38\" transform=\"translate(%.1f %.1f)\"/>" % [_poly(outer), 3 * k, 6 * k]
	s += _path(_poly(outer), "#d99a2b", 5 * k)
	var edge := _poly(_eight(b.grow(-t * 0.36), hi * 0.95, lo * 0.93))
	s += "<path d=\"%s\" fill=\"none\" stroke=\"#8a5412\" stroke-width=\"%.1f\" transform=\"translate(%.1f %.1f)\"/><path d=\"%s\" fill=\"none\" stroke=\"#ffe79c\" stroke-width=\"%.1f\"/>" % [edge, 2.4 * k, 1.2 * k, 1.6 * k, edge, 2.2 * k]
	# the stone as far as the name, or to the foot of the sheet's
	var in_ := b.grow(-t)
	if base < INF: in_.size.y = base - in_.position.y
	var far := _eight(in_, hi * 0.86, lo * 0.8 if base == INF else 0.0)
	var d := minf(in_.size.x, in_.size.y) * 0.15
	var near := _eight(in_.grow(-d), hi * 0.62, hi * 0.62)
	var light := [1.18, 0.98, 0.72, 0.6, 0.5, 0.66, 0.9, 1.34]   # top, upper right, right, lower right, foot, lower left, left, upper left
	s += "<g clip-path=\"url(#in)\"><path d=\"%s\" fill=\"%s\"/>" % [_poly(outer), _tone(c, 1.0, 0.6)]
	for i in 8:
		var j := (i + 1) % 8
		s += _path(_poly([far[i], far[j], near[j], near[i]]), _tone(c, 1.0 if light[i] < 1 else 0.78, light[i]), 1.6 * k)
	s += _path(_poly(near), _tone(c, 0.9, 0.82), 2.2 * k)
	# the light behind the plate, in two bands
	for band in [[1.3, 1.05, 0.86, 1.12], [1.14, 0.94, 0.62, 1.4]]:
		var star := []
		for i in 32: star.append(eye + Vector2.from_angle(TAU * i / 32 - PI / 2) * r * band[i % 2])
		s += _path(_poly(star), _tone(c, band[2], band[3]))
	# strokes of light over the stone's corner
	for j in 3: s += "<path d=\"M%.1f %.1fL%.1f %.1f\" stroke=\"#fff\" stroke-opacity=\".55\" stroke-width=\"%.1f\" stroke-linecap=\"round\"/>" % [in_.position.x + (6 + j * 9) * k, in_.position.y + (62 - j * 9) * k, in_.position.x + (27 + j * 9) * k, in_.position.y + (41 - j * 9) * k, (4.0 - j) * k]
	if base < INF: s += "<rect x=\"%.1f\" y=\"%.1f\" width=\"%.1f\" height=\"%.1f\" fill=\"%s\"/>" % [b.position.x, base, b.size.x, b.size.y, _tone(c, 1.0, 0.3)]
	s += "</g><path d=\"%s\" fill=\"none\" stroke=\"%s\" stroke-width=\"%.1f\" stroke-linejoin=\"round\"/>" % [_poly(inner), INK_, 3.6 * k]
	# the gold star on top, a stone of the boon's colour in it
	var o := Vector2(b.get_center().x, b.position.y + t * 0.45)
	var spike := []
	for i in 16: spike.append(o + Vector2.from_angle(TAU * i / 16.0 - PI / 2) * k * (29.0 if i % 4 == 0 else 20.0 if i % 2 == 0 else 13.0))
	s += _path(_poly(spike), "#ffcf4a", 3.0 * k) + "<circle cx=\"%.1f\" cy=\"%.1f\" r=\"%.1f\" fill=\"%s\" stroke=\"%s\" stroke-width=\"%.1f\"/>" % [o.x, o.y, 8.6 * k, _tone(c, 0.9, 1.15), INK_, 2.2 * k]
	return s + "<circle cx=\"%.1f\" cy=\"%.1f\" r=\"%.1f\" fill=\"#fff\"/>" % [o.x - 2.6 * k, o.y - 2.8 * k, 2.4 * k]

# a market ware's stall: two posts, what is hung behind the ware, the counter under it and the awning over it
static func _stall(id: String, b: Rect2, eye: Vector2, r: float, base: float, k: float) -> String:
	var c := colour(id)
	var t := maxf(7.0, 11.0 * k)
	var w := b.size.x
	var x := b.position.x; var y := b.position.y
	var in_ := b.grow(-t)
	var s := "<defs><clipPath id=\"in\"><path d=\"%s\"/></clipPath></defs>" % _poly(_eight(in_, 0, 3 * k))
	s += "<path d=\"%s\" fill=\"#000\" opacity=\".38\" transform=\"translate(%.1f %.1f)\"/>" % [_poly(_eight(b, 0, 7 * k)), 3 * k, 6 * k]
	s += _path(_poly(_eight(b, 0, 7 * k)), "#a5662c", 5 * k)
	# the posts' lit edges and grain
	for side in [x + t * 0.34, b.end.x - t * 0.66]:
		s += "<path d=\"M%.1f %.1fV%.1f\" stroke=\"#dd9c52\" stroke-width=\"%.1f\"/>" % [side, y, b.end.y - 7 * k, t * 0.24]
		for j in 4: s += "<path d=\"M%.1f %.1fv%.1f\" stroke=\"#6b3a14\" stroke-width=\"%.1f\" stroke-linecap=\"round\"/>" % [side + t * 0.34, y + b.size.y * (0.3 + j * 0.17), 15 * k, 1.8 * k]
	s += "<path d=\"M%.1f %.1fH%.1f\" stroke=\"#dd9c52\" stroke-width=\"%.1f\"/>" % [x + 8 * k, b.end.y - t * 0.66, b.end.x - 8 * k, t * 0.22]
	s += "<g clip-path=\"url(#in)\">" + _view(id, in_, eye, r, minf(base, in_.end.y), k)
	if base < INF:   # the counter: dark planks
		s += "<rect x=\"%.1f\" y=\"%.1f\" width=\"%.1f\" height=\"%.1f\" fill=\"#3a2010\"/>" % [x, base, w, b.size.y]
		var rest := in_.end.y - base
		for j in [0.48, 0.8]: s += "<path d=\"M%.1f %.1fh%.1f\" stroke=\"#1f0f06\" stroke-width=\"%.1f\"/><path d=\"M%.1f %.1fh%.1f\" stroke=\"#5c3719\" stroke-width=\"%.1f\"/>" % [x, base + rest * j, w, 2.4 * k, x, base + rest * j + 2.2 * k, w, 1.4 * k]
	# the awning's shadow
	var drop := b.position.y + 31 * k
	s += "<rect x=\"%.1f\" y=\"%.1f\" width=\"%.1f\" height=\"%.1f\" fill=\"#160d12\" opacity=\".4\"/></g>" % [x, y, w, drop - y + 9 * k]
	s += "<path d=\"%s\" fill=\"none\" stroke=\"%s\" stroke-width=\"%.1f\" stroke-linejoin=\"round\"/>" % [_poly(_eight(in_, 0, 3 * k)), INK_, 3.6 * k]
	return s + _awning(c, x - 7 * k, b.end.x + 7 * k, y - 15 * k, y + 21 * k, 9.0 * k, k)

# striped cloth from a ridge down to a scalloped edge, wider at its foot
static func _awning(c: Color, x0: float, x1: float, y0: float, y1: float, drop: float, k: float) -> String:
	var n := maxi(7, int((x1 - x0) / (37 * k)))
	if n % 2 == 0: n += 1
	var lean := 15 * k
	var s := ""
	var d := (x1 - x0) / n; var u := (x1 - x0 - 2 * lean) / n
	var shape := "M%.1f %.1fL%.1f %.1f" % [x0 + lean, y0, x0, y1]
	var bands := ""
	for i in n:
		var a := x0 + d * i; var e := a + d; var h := x0 + lean + u * i
		var flap := "C%.1f %.1f %.1f %.1f %.1f %.1f" % [a + d * 0.08, y1 + drop * 1.35, e - d * 0.08, y1 + drop * 1.35, e, y1]
		shape += flap
		var red := i % 2 == 0
		bands += "<path d=\"M%.1f %.1fL%.1f %.1f%sL%.1f %.1fZ\" fill=\"%s\"/>" % [h, y0, a, y1, flap, h + u, y0, RelicFrame._hx(c) if red else CREAM]
		bands += "<path d=\"M%.1f %.1f%sZ\" fill=\"%s\"/>" % [a, y1, flap, _tone(c, 1.05, 0.72) if red else "#d9c08c"]   # the edge hangs in shade
		if red: bands += "<path d=\"M%.1f %.1fL%.1f %.1f\" stroke=\"%s\" stroke-width=\"%.1f\" stroke-linecap=\"round\"/>" % [h + u * 0.3, y0 + 5 * k, a + d * 0.27, y1 - 5 * k, _tone(c, 0.62, 1.4), 3 * k]
		if i: bands += "<path d=\"M%.1f %.1fL%.1f %.1f\" stroke=\"%s\" stroke-width=\"%.1f\"/>" % [h, y0, a, y1, INK_, 1.7 * k]
	shape += "L%.1f %.1fZ" % [x1 - lean, y0]
	s += "<path d=\"%s\" fill=\"%s\" stroke=\"%s\" stroke-width=\"%.1f\" stroke-linejoin=\"round\"/>" % [shape, CREAM, INK_, 5 * k] + bands
	s += "<path d=\"M%.1f %.1fH%.1f\" stroke=\"%s\" stroke-width=\"%.1f\"/>" % [x0 + 2 * k, y1, x1 - 2 * k, INK_, 1.7 * k]
	# the pole it hangs from, a gold knob at each end
	s += _path("M%.1f %.1fH%.1fV%.1fH%.1fZ" % [x0 + lean - 3 * k, y0 - 3.5 * k, x1 - lean + 3 * k, y0 + 3.5 * k, x0 + lean - 3 * k], "#a5662c", 2.6 * k)
	for p in [x0 + lean - 3 * k, x1 - lean + 3 * k]: s += RelicFrame._stud(p, y0, 5.4 * k, k * 1.3)
	return s

# what hangs behind the ware: hills for Land, a card table's cloth for Bigger deck, a night sky for New element
static func _view(id: String, b: Rect2, eye: Vector2, r: float, foot: float, k: float) -> String:
	var x := b.position.x; var y := b.position.y; var w := b.size.x
	var box := func(fill: String) -> String: return "<rect x=\"%.1f\" y=\"%.1f\" width=\"%.1f\" height=\"%.1f\" fill=\"%s\"/>" % [x, y, w, foot - y, fill]
	var s := ""
	if id == "land":
		s = box.call("#8fd0ea")
		s += "<circle cx=\"%.1f\" cy=\"%.1f\" r=\"%.1f\" fill=\"#fff3c4\"/><circle cx=\"%.1f\" cy=\"%.1f\" r=\"%.1f\" fill=\"#ffd75a\"/>" % [x + w * 0.82, eye.y - r * 0.4, 27 * k, x + w * 0.82, eye.y - r * 0.4, 18 * k]
		for c in [[0.06, -0.42, 1.0], [0.58, -0.68, 0.8]]:
			var p := Vector2(x + w * c[0], eye.y + r * c[1]); var z: float = c[2] * k
			s += "<path d=\"M%.1f %.1fc%.1f %.1f %.1f %.1f %.1f %.1fc%.1f %.1f %.1f %.1f %.1f %.1fZ\" fill=\"#fff\"/>" % [p.x, p.y, 2 * z, -13 * z, 16 * z, -15 * z, 20 * z, -7 * z, 10 * z, -8 * z, 24 * z, -3 * z, 22 * z, 7 * z]
		var hill := func(h: float, p: float, q: float, fill: String) -> String:
			var a := foot - (foot - y) * h
			return _path("M%.1f %.1fC%.1f %.1f %.1f %.1f %.1f %.1fV%.1fH%.1fZ" % [x - 5, a, x + w * p, a - 46 * k, x + w * q, a + 30 * k, x + w + 5, a - 12 * k, foot + 5, x - 5], fill, 2.6 * k)
		s += hill.call(0.46, 0.25, 0.6, "#d9a85c") + hill.call(0.27, 0.5, 0.75, "#b97a38")
		for j in 4: s += "<path d=\"M%.1f %.1fq%.1f %.1f %.1f %.1f\" fill=\"none\" stroke=\"#8a5422\" stroke-width=\"%.1f\" stroke-linecap=\"round\"/>" % [x + w * (0.05 + j * 0.25), foot - (11 + 7 * (j % 2)) * k, 9 * k, -5 * k, 20 * k, 0.0, 2 * k]
		return s
	var c := colour(id)
	if id == "slot":
		s = box.call(_tone(c, 1.05, 0.62))
		var z := 24 * k   # a card back's lattice
		var d := ""
		var m := x + w / 2
		for i in range(-12, 13): d += "M%.1f %.1fl%.1f %.1fM%.1f %.1fl%.1f %.1f" % [m + i * z * 1.5, y, foot - y, foot - y, m + i * z * 1.5, y, y - foot, foot - y]
		s += "<path d=\"%s\" stroke=\"%s\" stroke-width=\"%.1f\"/>" % [d, _tone(c, 0.9, 0.92), 3.2 * k]
		s += "<circle cx=\"%.1f\" cy=\"%.1f\" r=\"%.1f\" fill=\"#e0ac45\" stroke=\"%s\" stroke-width=\"%.1f\"/><circle cx=\"%.1f\" cy=\"%.1f\" r=\"%.1f\" fill=\"%s\" stroke=\"%s\" stroke-width=\"%.1f\"/>" % [eye.x, eye.y, r * 1.0, INK_, 3 * k, eye.x, eye.y, r * 0.9, CREAM, INK_, 1.8 * k]
		return s
	s = box.call(_tone(c, 1.1, 0.5))
	for i in 3: s += "<circle cx=\"%.1f\" cy=\"%.1f\" r=\"%.1f\" fill=\"%s\"/>" % [eye.x, eye.y, r * [1.34, 1.1, 0.5][i], _tone(c, [1.05, 0.9, 0.6][i], [0.68, 0.95, 1.4][i])]
	for p in [Vector2(-0.88, -0.72), Vector2(0.9, -0.66), Vector2(-0.9, 0.7), Vector2(0.88, 0.76), Vector2(-1.9, 0.1), Vector2(1.95, 0.25), Vector2(-2.5, -0.5), Vector2(2.6, -0.4)]:
		s += RelicFrame._spark(eye.x + p.x * r, eye.y + p.y * r, (8.0 if p.y > 0 else 6.0) * k, k)
	return s

# ---------- its name ----------
# a boon's on a gold plate, pointed at both ends; a ware's on a wooden sign with a nail at each end
static func ribbon(size: Vector2, k: float, id := "") -> Texture2D:
	var w := size.x; var h := size.y - 4 * k
	var s := ""
	if is_boon(id):
		var tip := 13 * k
		var plate := func(i: float) -> String: return _poly([Vector2(tip + i * 0.5, 2 * k + i), Vector2(w - tip - i * 0.5, 2 * k + i), Vector2(w - 2 * k - i * 1.3, h / 2 + k), Vector2(w - tip - i * 0.5, h - i), Vector2(tip + i * 0.5, h - i), Vector2(2 * k + i * 1.3, h / 2 + k)])
		s = _path(plate.call(0.0), "#e8ae36", 3.4 * k) + "<path d=\"M%.1f %.1fH%.1f\" stroke=\"#ffe79c\" stroke-width=\"%.1f\"/>" % [tip + k, 4.6 * k, w - tip - k, 2 * k] + _path(plate.call(6 * k), "#fdf0c8", 1.8 * k)
	else:
		s = _path("M%.1f %.1fH%.1fL%.1f %.1fL%.1f %.1fH%.1fL%.1f %.1fZ" % [4 * k, 2 * k, w - 2 * k, w - 5 * k, h * 0.5, w - 3 * k, h, 2 * k, 6 * k, h * 0.45], "#edc88e", 3.4 * k)
		s += "<path d=\"M%.1f %.1fH%.1f\" stroke=\"#ffe9bf\" stroke-width=\"%.1f\"/><path d=\"M%.1f %.1fH%.1f\" stroke=\"#b9803f\" stroke-width=\"%.1f\"/>" % [8 * k, 5.4 * k, w - 8 * k, 2.4 * k, 7 * k, h - 4 * k, w - 7 * k, 3 * k]
		for g in [[0.05, 0.3, 0.13], [0.8, 0.28, 0.15], [0.06, 0.74, 0.1], [0.84, 0.72, 0.1]]: s += "<path d=\"M%.1f %.1fh%.1f\" stroke=\"#c8995a\" stroke-width=\"%.1f\" stroke-linecap=\"round\"/>" % [w * g[0], h * g[1], w * g[2], 1.8 * k]
		for p in [10 * k, w - 10 * k]: s += "<circle cx=\"%.1f\" cy=\"%.1f\" r=\"%.1f\" fill=\"#6a5a52\" stroke=\"%s\" stroke-width=\"%.1f\"/>" % [p, h / 2, 3 * k, INK_, 1.4 * k]
	return RelicFrame._svg("warename/%s/%d/%d/%.2f" % [is_boon(id), size.x, size.y, k], w, size.y, s)

# the chosen card's light, round its own outline
static func glow(size: Vector2, id := "") -> Texture2D:
	var k := size.x / 240.0
	var m := size.x * OVER
	var b := Rect2(m, m, size.x, size.y)
	var hi := size.x * 0.15
	var o := _poly(_eight(b, hi, hi * 0.72)) if is_boon(id) else _poly([Vector2(m + 4 * k, m - 15 * k), Vector2(m + size.x - 4 * k, m - 15 * k), Vector2(m + size.x + 7 * k, m + 24 * k), Vector2(m + size.x, m + 30 * k), b.end, Vector2(m, b.end.y), Vector2(m, m + 30 * k), Vector2(m - 7 * k, m + 24 * k)])
	return RelicFrame._halo("wareglow/%s/%d/%d" % [is_boon(id), size.x, size.y], size, o)
