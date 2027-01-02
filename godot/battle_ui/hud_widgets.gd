# What the battle HUD paints itself (battle_hud.gd): the towers' and the timer's bars, the crests, the ribbon behind a big title and the symbols of
# the commands; and the army bar, which damage_list.gd shows for the whole fight and the lanes under the round each for their own.
extends RefCounted

const UI := preload("res://godot/battle_ui/ui_skin.gd")
const Overlay := preload("res://godot/battle/battle_overlay.gd")
const Sim := preload("res://godot/sim/sim.gd")
const CT := preload("res://godot/ui/core/card_text.gd")

# a health or timer bar: a dark ink rim, a track, a cream strip for damage just taken, the fill with a highlight
class Bar extends Control:
	var side := 0
	var kind := 0      # 0/1 a tower's life (side), 2 the round timer
	var f := 1.0
	var chip := 1.0
	var _chip_t := 0.0
	var notch := 0.0   # where the last boss's gate bursts
	func set_value(v: float, dt: float) -> void:
		if v < f - 1e-4: _chip_t = 0.35
		if v > chip: chip = v
		f = v
		if _chip_t > 0: _chip_t -= dt
		else: chip = maxf(f, chip - dt * 0.5)
		queue_redraw()
	func _draw() -> void:
		var w := size.x; var h := size.y
		var cols := [UI.hp_grad(0), UI.hp_grad(1), [Color("#fff1b8"), Color("#e3b24f"), Color("#8a5a10")]]
		draw_colored_polygon(Overlay.pill(-2, -2, w + 4, h + 4), Color(0.08, 0.05, 0.06, 0.95))
		draw_colored_polygon(Overlay.pill(0, 0, w, h), Color("#3a3040"))
		if kind < 2 and chip > f + 0.002: draw_colored_polygon(Overlay.pill(0, 0, maxf(h, w * chip), h), Color("#f1e6cf"))
		if f > 0:
			var fw := maxf(h, w * f)
			var pts := Overlay.pill(0, 0, fw, h)
			var c: Array = cols[kind if kind == 2 else side]
			var cs := PackedColorArray()
			for p in pts:
				var k := clampf(p.y / h, 0, 1)
				cs.append(c[0].lerp(c[1], k / 0.45) if k < 0.45 else c[1].lerp(c[2], (k - 0.45) / 0.55))
			draw_polygon(pts, cs)
			draw_rect(Rect2(h * 0.35, maxf(1, h * 0.14), maxf(0, fw - h * 0.7), maxf(1, h * 0.2)), Color(1, 0.99, 0.93, 0.45))
		if kind < 2:
			for q in range(1, 4): draw_rect(Rect2(roundf(w * q / 4.0), 0, 1, h), Color(0.137, 0.11, 0.149, 0.45))
		var rim := Overlay.pill(-2.5, -2.5, w + 5, h + 5); rim.append(rim[0])
		draw_polyline(rim, Color("#d9a441"), 1.5, true)
		if notch > 0: Overlay.flame(self, Vector2(w * notch, h * 1.1), h * 1.1)   # under the numbers

# a hero's experience toward his next level, with the numbers in it
class XpBar extends Control:
	var _f := 0.0
	var _text := ""
	func show_for(side, def: Dictionary) -> void:
		visible = Sim.isHero(def)
		if not visible: return
		var x: Array = Sim.HeroXp.toward(side, def)
		_f = float(x[0]) / x[1]; _text = "%s/%s XP" % [CT.whole(x[0]), CT.whole(x[1])]
		custom_minimum_size = Vector2(UI.px(150), UI.font("bold").get_height(UI.fs(14)) + UI.px(4))
		size_flags_horizontal = Control.SIZE_SHRINK_BEGIN; mouse_filter = Control.MOUSE_FILTER_IGNORE
		queue_redraw()
	func _draw() -> void:
		var h := size.y - 4.0; var w := size.x - 4.0
		draw_colored_polygon(Overlay.pill(0, 0, w + 4, h + 4), Color(0.08, 0.05, 0.06, 0.95))
		draw_colored_polygon(Overlay.pill(2, 2, w, h), Color("#3a3040"))
		if _f > 0: draw_colored_polygon(Overlay.pill(2, 2, maxf(h, w * _f), h), Overlay.XP.darkened(0.25))
		var f: Font = UI.font("bold"); var fs := UI.fs(14)
		var at := Vector2((size.x - f.get_string_size(_text, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x) / 2.0, (size.y + f.get_ascent(fs) - f.get_descent(fs)) / 2.0)
		draw_string_outline(f, at, _text, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, UI.px(4), Color(0.08, 0.05, 0.06))
		draw_string(f, at, _text, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, Color("#fff6d8"))

# one lane's: a small one with the numbers in it, a side without units has none
class ArmyBar extends Control:
	var army := [0.0, 0.0]
	var parts := []
	var _share := -1.0

	# two armies' health against each other: yours from the left, theirs from the right, even at the mark in the middle. k is your part of it,
	# grip how far the edge between them stands out. With nobody alive it stays empty. parts: in co-op whose yours is, [[life, colour]]
	static func paint(c: CanvasItem, r: Rect2, army: Array, k: float, grip: float, parts := []) -> void:
		c.draw_rect(r.grow(3), Color("#0d0a10")); c.draw_rect(r.grow(2), Color("#b98a3a")); c.draw_rect(r, Color("#241d2c"))
		if army[0] + army[1] <= 0.0: return
		var x := r.size.x * (clampf(k, 0.02, 0.98) if army[0] > 0.0 and army[1] > 0.0 else k)   # a last unit still shows
		var bits := [[r.position.x, x, UI.side_col(0)], [r.position.x + x, r.size.x - x, UI.side_col(1)]]
		if parts.size() and army[0] > 0.0:
			bits.pop_front(); var from := r.position.x
			for q in parts: var w: float = x * q[0] / army[0]; bits.append([from, w, q[1]]); from += w
		for q in bits:
			if q[1] <= 0.0: continue
			c.draw_rect(Rect2(q[0], r.position.y, q[1], r.size.y), q[2].darkened(0.1))
			c.draw_rect(Rect2(q[0], r.position.y, q[1], r.size.y * 0.45), q[2].lightened(0.18))
			if parts.size() and q[0] > r.position.x: c.draw_rect(Rect2(q[0] - 1, r.position.y, 2, r.size.y), Color("#0d0a10"))
		c.draw_rect(Rect2(r.get_center().x - 1, r.position.y, 2, r.size.y), Color(0, 0, 0, 0.45))   # even
		c.draw_rect(Rect2(r.position.x + x - UI.px(2), r.position.y - grip, UI.px(4), r.size.y + grip * 2.0), Color("#fff4d0"))

	static func part(army: Array) -> float:
		var all: float = army[0] + army[1]
		return 0.5 if all <= 0.0 else army[0] / all

	# where the bar is split now, on its way to where it belongs (-1: it starts there)
	static func ease_to(now: float, to: float, dt: float) -> float:
		return to if now < 0.0 else move_toward(now, to, maxf(0.02, absf(to - now)) * dt * 6.0)

	func _init() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		var f := UI.font("bold")
		custom_minimum_size = Vector2(f.get_string_size("99,999", HORIZONTAL_ALIGNMENT_LEFT, -1, _px()).x * 2.0 + UI.px(20), f.get_height(_px()) + 6)
	func _px() -> int: return UI.fs(14.0, "bold")
	func put(a: Array, whose := []) -> void:
		if a == army and whose == parts: return
		parts = whose
		if army[0] + army[1] <= 0.0: _share = -1.0   # the lane was empty
		army = a
		queue_redraw()
	func _process(dt: float) -> void:
		var to: float = part(army)
		if is_equal_approx(_share, to): return
		_share = ease_to(_share, to, dt)
		queue_redraw()
	func _draw() -> void:
		var r := Rect2(Vector2.ZERO, size).grow(-3)
		paint(self, r, army, part(army) if _share < 0.0 else _share, 0.0, parts)
		var f := UI.font("bold")
		var y := r.get_center().y + (f.get_ascent(_px()) - f.get_descent(_px())) / 2.0
		for i in 2:
			if army[i] <= 0.0: continue
			for ink in [true, false]:
				var at := Vector2(r.position.x + UI.px(5), y)
				var al: HorizontalAlignment = [HORIZONTAL_ALIGNMENT_LEFT, HORIZONTAL_ALIGNMENT_RIGHT][i]
				if ink: draw_string_outline(f, at, UI.CT.whole(ceilf(army[i])), al, r.size.x - UI.px(10), _px(), UI.px(4), Color(0.05, 0.03, 0.05, 0.9))
				else: draw_string(f, at, UI.CT.whole(ceilf(army[i])), al, r.size.x - UI.px(10), _px(), Color.WHITE)

# the Siege Cart's way from your tower (left) to the enemy's: where it stands, in the colour of who pushes it
class CartTrack extends Control:
	var share := 0.5
	var lead := -1
	var up := true
	func _init() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		custom_minimum_size = Vector2(UI.px(150), UI.px(18)); size_flags_vertical = Control.SIZE_SHRINK_CENTER
	func put(st: Dictionary) -> void:
		var c: Dictionary = st.cart
		var now := [clampf(c.pos / st.laneLen, 0.0, 1.0), c.lead if st.phase == "combat" else -1, c.up]
		if now == [share, lead, up]: return
		share = now[0]; lead = now[1]; up = now[2]; queue_redraw()
	func _draw() -> void:
		var m := size.y / 2.0; var e := size.y * 0.42; var a := e + 2.0; var b := size.x - e - 2.0; var h := size.y * 0.16
		draw_rect(Rect2(a - 2, m - h - 2, b - a + 4, h * 2 + 4), Color("#0d0a10")); draw_rect(Rect2(a, m - h, b - a, h * 2), Color("#4a3f4e"))
		var x := lerpf(a, b, share); var mid := (a + b) / 2.0
		if up and absf(x - mid) > 1.0: draw_rect(Rect2(minf(x, mid), m - h, absf(x - mid), h * 2), UI.side_col(0 if x > mid else 1))
		draw_rect(Rect2(mid - 1, m - h - 2, 2, h * 2 + 4), Color(1, 1, 1, 0.5))
		for i in 2:
			var at := Vector2([a, b][i], m)
			draw_circle(at, e + 1.5, Color("#0d0a10"), true, -1.0, true); draw_circle(at, e, UI.side_col(i), true, -1.0, true)
		if not up: return
		var s := size.y * 0.5
		var c: Color = Color("#e8dcc0") if lead < 0 else UI.side_col(lead).lightened(0.35)
		var p := PackedVector2Array([Vector2(x - s * 0.8, m + s * 0.75), Vector2(x - s * 0.8, m - s * 0.25), Vector2(x, m - s * 0.95), Vector2(x + s * 0.8, m - s * 0.25), Vector2(x + s * 0.8, m + s * 0.75)])
		draw_colored_polygon(p, c); p.append(p[0]); draw_polyline(p, Color("#0d0a10"), 2.0, true)

# The Outpost's: its holder's colour, and over it how far the others have it, from the left in theirs (sim/outpost.gd). chip: its panel, for the tip
class PostBar extends Control:
	var flag: TextureRect
	var chip: Control
	var text := ""
	var _s := [-2, -1, -1.0]
	func _init() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		custom_minimum_size = Vector2(0, UI.px(6))
	static func tint(team: int) -> Color: return Color("#efe4c8") if team < 0 else UI.side_col(team).lightened(0.3)
	func put(st: Dictionary) -> void:
		var o: Dictionary = st.outpost
		var now := [int(o.team), int(o.by), snappedf(clampf(o.t / float(st.twists.outpost.take), 0.0, 1.0), 0.01)]
		if now == _s: return
		_s = now
		flag.self_modulate = tint(_s[0])
		if chip: chip.tooltip_text = "%s\n%s" % [text, "Nobody holds it" if _s[0] < 0 else "You hold it" if _s[0] == 0 else "The enemy holds it"]
		queue_redraw()
	func _draw() -> void:
		var r := Rect2(Vector2.ZERO, size).grow(-1)
		draw_rect(r.grow(1), Color("#0d0a10"))
		draw_rect(r, Color("#3a3344") if _s[0] < 0 else tint(_s[0]).darkened(0.25))
		if _s[1] >= 0 and _s[2] > 0.0:
			var w: float = r.size.x * _s[2]
			draw_rect(Rect2(r.position, Vector2(w, r.size.y)), tint(_s[1]))
			draw_rect(Rect2(r.position.x + w - 1, r.position.y, 2, r.size.y), Color("#fff4d0"))

# the Sleeping Giant's bar under his name (battle_overlay.gd draws the same one over him)
class GiantBar extends Control:
	const Overlay := preload("res://godot/battle/battle_overlay.gd")
	var st: Dictionary
	var _was := []
	func _init(state: Dictionary) -> void:
		st = state; mouse_filter = Control.MOUSE_FILTER_IGNORE
		custom_minimum_size = Vector2(UI.px(150), UI.px(13) + 6)
	func now() -> Array:
		var g: Dictionary = st.giant
		return [g.dealt[0], g.dealt[1], g.side, 0.0 if g.unit == null or g.unit.dead else g.unit.hp]
	func _process(_dt: float) -> void:
		var n := now()
		if n != _was: _was = n; queue_redraw()
	func _draw() -> void:
		var g: Dictionary = st.giant
		var r := Rect2(Vector2.ZERO, size).grow(-3)
		if g.asleep: Overlay.race(self, r, g); return
		draw_rect(r.grow(3), Color("#0d0a10")); draw_rect(r.grow(2), Color("#b98a3a")); draw_rect(r, Color("#241d2c"))
		var c: Color = UI.side_col(g.side)
		var w: float = r.size.x * clampf(now()[3] / g.unit.maxHp, 0.0, 1.0)
		draw_rect(Rect2(r.position, Vector2(w, r.size.y)), c.darkened(0.1)); draw_rect(Rect2(r.position, Vector2(w, r.size.y * 0.45)), c.lightened(0.18))

# a tower's crest: a shield in the side's colour with a tower glyph
class Crest extends Control:
	var side := 0
	func _draw() -> void:
		var w := size.x; var h := size.y
		var col := UI.side_col(side)
		var pts := PackedVector2Array([Vector2(w * 0.08, h * 0.06), Vector2(w * 0.92, h * 0.06), Vector2(w * 0.92, h * 0.5), Vector2(w * 0.5, h * 0.96), Vector2(w * 0.08, h * 0.5)])
		var rim := PackedVector2Array([Vector2(0, 0), Vector2(w, 0), Vector2(w, h * 0.53), Vector2(w * 0.5, h), Vector2(0, h * 0.53)])
		draw_colored_polygon(rim, Color("#2a1a08"))
		var inner := PackedVector2Array()
		for p in rim: inner.append((p - Vector2(w / 2, h / 2)) * 0.9 + Vector2(w / 2, h / 2))
		draw_colored_polygon(inner, Color("#d9a441"))
		var body := PackedVector2Array()
		for p in rim: body.append((p - Vector2(w / 2, h / 2)) * 0.78 + Vector2(w / 2, h / 2 - h * 0.01))
		draw_colored_polygon(body, col)
		draw_colored_polygon(PackedVector2Array([body[0], body[1], Vector2(body[1].x, h * 0.3), Vector2(body[0].x, h * 0.3)]), Color(1, 1, 1, 0.12))
		# a little tower
		var cx := w / 2; var ink := Color("#f5ead0")
		draw_rect(Rect2(cx - w * 0.14, h * 0.32, w * 0.28, h * 0.34), ink)
		for i in 3: draw_rect(Rect2(cx - w * 0.17 + i * w * 0.12, h * 0.25, w * 0.09, h * 0.08), ink)
		draw_rect(Rect2(cx - w * 0.05, h * 0.5, w * 0.1, h * 0.16), col.darkened(0.3))

# the banner behind a big title: a ribbon with folded tails (gold for news, red for a loss)
class Ribbon extends Control:
	var tone := 0
	var grow := 0.0   # how much longer it hangs for more lines
	func _draw() -> void:
		var w := size.x; var h := size.y - grow
		var main: Color = [Color("#7a2e22"), Color("#2c5a2e"), Color("#5a1e18")][tone]
		var dark: Color = main.darkened(0.45)
		var y0 := h * 0.18; var y1 := h * 0.82 + grow
		draw_colored_polygon(PackedVector2Array([Vector2(0, y0 + h * 0.12), Vector2(w * 0.1, y0 + h * 0.12), Vector2(w * 0.1, y1 + h * 0.12), Vector2(0, y1 + h * 0.12), Vector2(w * 0.04, (y0 + y1) / 2 + h * 0.12)]), dark)
		draw_colored_polygon(PackedVector2Array([Vector2(w, y0 + h * 0.12), Vector2(w * 0.9, y0 + h * 0.12), Vector2(w * 0.9, y1 + h * 0.12), Vector2(w, y1 + h * 0.12), Vector2(w * 0.96, (y0 + y1) / 2 + h * 0.12)]), dark)
		draw_rect(Rect2(w * 0.06, y0 - 3, w * 0.88, y1 - y0 + 6), Color("#2a1a08"))
		draw_rect(Rect2(w * 0.06, y0, w * 0.88, y1 - y0), main)
		draw_rect(Rect2(w * 0.06, y0, w * 0.88, (y1 - y0) * 0.35), Color(1, 1, 1, 0.08))
		draw_rect(Rect2(w * 0.06, y0 + 5, w * 0.88, 2), Color("#d9a441"))
		draw_rect(Rect2(w * 0.06, y1 - 7, w * 0.88, 2), Color("#d9a441"))

# a command's painted symbol: gold strokes with an ink edge, drawn to the button's face (no font glyphs needed)
class Glyph extends Control:
	var kind := ""
	var dark := false       # on a gold button: ink strokes instead
	var dim := false
	func _line(pts: PackedVector2Array, w: float, col: Color, ink: Color) -> void:
		draw_polyline(pts, ink, w + 3.0, true)
		draw_polyline(pts, col, w, true)
	func _poly(pts: PackedVector2Array, col: Color, ink: Color) -> void:
		var o := PackedVector2Array(pts); o.append(pts[0])
		draw_polyline(o, ink, 3.0, true)
		draw_colored_polygon(pts, col)
	func _draw() -> void:
		if kind == "": return
		var s := minf(size.x, size.y)
		var c := size / 2.0
		var u := s / 24.0
		var col := Color("#2a1806") if dark else Color("#f0cf85")
		var hi := Color("#5a2a08") if dark else Color("#fff6d8")
		var ink := Color(1, 0.95, 0.8, 0.5) if dark else Color(0.06, 0.03, 0.02, 0.9)
		if dim: col = Color(col, 0.45); hi = Color(hi, 0.45)
		var P := func(x: float, y: float) -> Vector2: return c + Vector2(x, y) * u
		match kind:
			"upgrade":
				_poly(PackedVector2Array([P.call(0, -10), P.call(9, 0), P.call(4, 0), P.call(4, 9), P.call(-4, 9), P.call(-4, 0), P.call(-9, 0)]), col, ink)
				draw_line(P.call(-1.5, -6), P.call(-1.5, 6), Color(hi, 0.6), 1.5 * u)
			"sell":
				draw_circle(c, 9 * u, ink); draw_circle(c, 8 * u, col); draw_circle(c, 5.5 * u, col.darkened(0.25))
				draw_string(UI.font("display"), c + Vector2(-3.4, 4.2) * u, "C", HORIZONTAL_ALIGNMENT_LEFT, -1, int(12 * u), hi)
			"turn":
				var pts := PackedVector2Array()
				for i in 22: pts.append(c + Vector2.from_angle(deg_to_rad(-60 + i * 12)) * 8 * u)
				_line(pts, 2.6 * u, col, ink)
				var e: Vector2 = pts[pts.size() - 1]
				_poly(PackedVector2Array([e + Vector2(-5, -2) * u, e + Vector2(3, -4) * u, e + Vector2(1, 4) * u]), col, ink)
			"move":
				for a in 4:
					var d := Vector2.from_angle(a * PI / 2)
					var q := Vector2(-d.y, d.x)
					_line(PackedVector2Array([c, c + d * 6 * u]), 2.4 * u, col, ink)
					_poly(PackedVector2Array([c + d * 10.5 * u, c + (d * 5.5 + q * 4) * u, c + (d * 5.5 - q * 4) * u]), col, ink)
			"cancel":
				_line(PackedVector2Array([P.call(-7, -7), P.call(7, 7)]), 3.4 * u, Color("#ff8a70") if not dim else col, ink)
				_line(PackedVector2Array([P.call(7, -7), P.call(-7, 7)]), 3.4 * u, Color("#ff8a70") if not dim else col, ink)
			"start":
				for sg in [-1.0, 1.0]:
					_line(PackedVector2Array([P.call(-9 * sg, -9), P.call(7 * sg, 7)]), 2.6 * u, col, ink)
					_line(PackedVector2Array([P.call(2 * sg, 6), P.call(8 * sg, 0)]), 2.2 * u, col, ink)
			"mine":
				_line(PackedVector2Array([P.call(-6, 9), P.call(6, -5)]), 2.6 * u, Color("#a87a4a") if not dim else col, ink)
				var arc := PackedVector2Array()
				for i in 9: arc.append(c + Vector2(4, -3) * u + Vector2.from_angle(deg_to_rad(200 + i * 18)) * 9 * u)
				_line(arc, 2.8 * u, Color("#c9ced3") if not dim else col, ink)
				draw_circle(P.call(-6, 7), 3.2 * u, ink); draw_circle(P.call(-6, 7), 2.4 * u, col)
			"tower":
				_poly(PackedVector2Array([P.call(-6, 10), P.call(-5, -4), P.call(5, -4), P.call(6, 10)]), col, ink)
				for i in 3: _poly(PackedVector2Array([P.call(-7 + i * 5, -4), P.call(-7 + i * 5, -9), P.call(-4 + i * 5, -9), P.call(-4 + i * 5, -4)]), col, ink)
				draw_rect(Rect2(P.call(-1.6, 3), Vector2(3.2, 7) * u), col.darkened(0.5))
			"pathA", "pathB":
				var t := "A" if kind == "pathA" else "B"
				var f := UI.font("display")
				var fs := int(20 * u)
				var w := f.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
				draw_string_outline(f, c + Vector2(-w / 2.0, 7 * u), t, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, int(4 * u), ink)
				draw_string(f, c + Vector2(-w / 2.0, 7 * u), t, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, col)
			"speed", "speed1", "speed2", "speed4":
				var n := {"speed": 2, "speed1": 1, "speed2": 2, "speed4": 3}[kind] as int
				for i in n:
					var x := (i - (n - 1) / 2.0) * 6.0
					_poly(PackedVector2Array([P.call(x - 4, -7), P.call(x + 4, 0), P.call(x - 4, 7)]), col, ink)
			"back":
				_line(PackedVector2Array([P.call(9, 0), P.call(-3, 0)]), 3.0 * u, col, ink)
				_poly(PackedVector2Array([P.call(-10, 0), P.call(-2, -7), P.call(-2, 7)]), col, ink)
			"more":
				for i in 3: _poly(PackedVector2Array([P.call(-9 + i * 7, -6), P.call(-3 + i * 7, 0), P.call(-9 + i * 7, 6)]), col, ink)
			"auto":
				for a in 2:
					var arc := PackedVector2Array()
					for i in 13: arc.append(c + Vector2.from_angle(a * PI + deg_to_rad(20 + i * 10)) * 7.5 * u)
					_line(arc, 2.6 * u, col, ink)
					var e: Vector2 = arc[-1]; var d := (e - c).normalized(); var q := Vector2(-d.y, d.x)
					_poly(PackedVector2Array([e + q * 5.5 * u, e + d * 4 * u, e - d * 4 * u]), col, ink)
