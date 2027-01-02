# Painted health bars over the units and the towers, and the battle's banner: a dark
# ink rim, a dark track, a cream strip for the damage just taken, the fill in the side's colour with a highlight; the
# towers' bars are bigger, with quarter marks and a gold rim. Drawn in 2D over the 3D view, so they stay crisp.
extends Control

const INK := Color(0.137, 0.11, 0.149, 0.9)
const TRACK := Color("#4a3f4e")
const CREAM := Color("#f1e6cf")
const GOLD := Color("#d9a441")
const XP := Color("#b48cff")      # a hero's experience: no side's colour
const GD := preload("res://godot/sim/game_data.gd")
const Sim := preload("res://godot/sim/sim.gd")
const L := preload("res://godot/battle/battle_lane.gd")
const Icons := preload("res://godot/ui/core/icons.gd")
const UI := preload("res://godot/battle_ui/ui_skin.gd")
const TraitMark := preload("res://godot/ui/core/trait_mark.gd")
# a trait's badge stands over its unit: one for units of the same building standing together, and past BADGE_FULL of them on the screen one
# for each building. None from so far off that a world unit is smaller than BADGE_FAR pixels, and none with more than BADGE_MOST: the
# parts and the rings at their feet still tell (unit_traits.gd)
const BADGE_FAR := 13.0
const BADGE_FULL := 7
const BADGE_MOST := 10

var view          # battle_view.gd
var bar_scale := 1.0
var safe := false    # the colourblind-safe colours (battle_view.gd set_access)
var draw_usec := 0   # time spent drawing the bars last frame
var max_bars := 140   # more units than this: no unit bars, the towers' bars stay

func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE

static func pill(x: float, y: float, w: float, h: float, segs := 5) -> PackedVector2Array:
	var r := minf(h / 2, w / 2)
	var pts := PackedVector2Array()
	for i in segs + 1:
		var a := PI / 2 + PI * i / segs
		pts.append(Vector2(x + r + cos(a) * r, y + h / 2 - sin(a) * r))
	for i in segs + 1:
		var a := -PI / 2 + PI * i / segs
		pts.append(Vector2(x + w - r + cos(a) * r, y + h / 2 - sin(a) * r))
	return pts

func _grad(pts: PackedVector2Array, y0: float, h: float, c: Array) -> PackedColorArray:
	var out := PackedColorArray()
	for p in pts:
		var k := clampf((p.y - y0) / h, 0, 1)
		out.append(c[0].lerp(c[1], k / 0.45) if k < 0.45 else c[1].lerp(c[2], (k - 0.45) / 0.55))
	return out

func bar_cols(side: int) -> Array: return UI.hp_grad(side, safe)

# notch: where the last boss's gate bursts, on his tower's bar
func bar(cx: float, by: float, w: float, h: float, f: float, chip: float, side: int, big: bool, notch := 0.0) -> void:
	var x0 := roundf(cx - w / 2); var y0 := roundf(by - h); var o := 2.0 if big else 1.0
	draw_colored_polygon(pill(x0 - o, y0 - o, w + 2 * o, h + 2 * o), INK)
	draw_colored_polygon(pill(x0, y0, w, h), TRACK)
	if chip > f + 0.002:
		draw_colored_polygon(pill(x0, y0, maxf(h, w * chip), h), CREAM)
	if f > 0:
		var fw := maxf(minf(h, w), w * f)
		var pts := pill(x0, y0, fw, h)
		draw_polygon(pts, _grad(pts, y0, h, bar_cols(side)))
		draw_rect(Rect2(x0 + h * 0.35, y0 + maxf(1, h * 0.15), maxf(0, fw - h * 0.7), maxf(1, h * 0.2)), Color(1, 0.99, 0.93, 0.5))
	if big:
		for q in range(1, 4): draw_rect(Rect2(roundf(x0 + w * q / 4.0), y0, 1, h), Color(0.137, 0.11, 0.149, 0.5))
		var rim := pill(x0 - o - 0.5, y0 - o - 0.5, w + 2 * o + 1, h + 2 * o + 1)
		rim.append(rim[0])
		draw_polyline(rim, GOLD, 1.5, true)
	if notch > 0: flame(self, Vector2(x0 + w * notch, y0 + h * 0.5), h * 1.5)

# a small flame on a dark stud: the mark on the last boss's life where his second phase begins
static func flame(on: CanvasItem, at: Vector2, h: float) -> void:
	on.draw_circle(at, h * 0.5, INK)
	on.draw_circle(at, h * 0.43, Color("#5a1e12"))
	var pts := PackedVector2Array()
	for q in [[0.05, -0.62], [0.2, -0.22], [0.3, -0.3], [0.32, 0.08], [0.2, 0.32], [0.0, 0.38], [-0.2, 0.32], [-0.32, 0.08], [-0.2, -0.12], [-0.08, -0.2]]: pts.append(at + Vector2(q[0], q[1]) * h)
	on.draw_colored_polygon(pts, Color("#ff9a2e"))
	var low := PackedVector2Array()
	for q in [[0.02, -0.16], [0.14, 0.1], [0.08, 0.28], [-0.08, 0.28], [-0.14, 0.1]]: low.append(at + Vector2(q[0], q[1]) * h)
	on.draw_colored_polygon(low, Color("#ffe39a"))

# where on the enemy tower's life the gate bursts: 0 when this fight has no second phase, or it has begun
static func gate_at(st: Dictionary) -> float:
	var r = st.sides[1].rules
	return float(GD.CFG.gateAt) if st.get("lord") == null and r is Dictionary and GD.RUN.has("BOSS_PHASE") and r.get(GD.RUN.BOSS_PHASE.id) else 0.0

# over the giant asleep: how much of his health each team has taken, yours from the left, theirs from the right. Where they meet he wakes, and
# whoever is past the mark in the middle has him
func _draw_race(cam: Camera3D, st: Dictionary, k: float, sz: Vector2) -> void:
	if not st.has("giant") or not st.giant.asleep: return
	var p3: Vector3 = view.sleeper.top()
	if cam.is_position_behind(p3): return
	var p := cam.unproject_position(p3)
	var w := roundf(96.0 * k); var h := roundf(9 * minf(1.5, k))
	if p.x < -w or p.x > sz.x + w or p.y < -40 or p.y > sz.y + 40: return
	race(self, Rect2(roundf(p.x - w / 2), roundf(p.y - h), w, h), st.giant)

static func race(on: CanvasItem, r: Rect2, g: Dictionary) -> void:
	on.draw_rect(r.grow(3), INK); on.draw_rect(r.grow(1.5), GOLD); on.draw_rect(r, TRACK)
	for i in 2:
		var w := r.size.x * clampf(g.dealt[i] / g.max, 0.0, 1.0)
		var c: Color = UI.side_col(i)
		var q := Rect2(r.position.x if i == 0 else r.end.x - w, r.position.y, w, r.size.y)
		on.draw_rect(q, c.darkened(0.05)); on.draw_rect(Rect2(q.position, Vector2(w, r.size.y * 0.42)), c.lightened(0.25))
	on.draw_rect(Rect2(roundf(r.get_center().x) - 1, r.position.y - 2, 3, r.size.y + 4), CREAM)

var badges := true              # the traits' badges (the building sheets' little stage has its own words)
# a hero's: his level on a disc at the left end of his health bar, and a thin bar under that, filling up to his next level
var _xp := {}                   # unit's id -> [how full it is drawn, his level, seconds since he reached it]
func _hero_bar(st: Dictionary, u, cx: float, by: float, w: float, h: float, k: float) -> void:
	var f := Sim.HeroXp.share(st, u); var x: Array = _xp.get_or_add(u.id, [f, u.level, 9.0])
	if x[1] != u.level: x[1] = u.level; x[2] = 0.0; x[0] = 0.0
	x[2] += view.real_dt
	x[0] = move_toward(x[0], f, view.real_dt * maxf(0.5, absf(f - x[0]) * 5.0))
	var x0 := roundf(cx - w / 2); var y0 := roundf(by + 2.0); var t := maxf(2.0, roundf(h * 0.6))
	draw_rect(Rect2(x0 - 1, y0 - 1, w + 2, t + 2), INK)
	draw_rect(Rect2(x0, y0, w, t), TRACK)
	draw_rect(Rect2(x0, y0, w * x[0], t), XP.lerp(Color.WHITE, 0.15))
	var font: Font = UI.font("bold"); var r := maxf(7.5, 6.0 * minf(1.9, k) * bar_scale); var fs := int(r * 1.5); var no := str(u.level)
	if x[2] < 0.5 and not view.fx.calm: r *= 1.0 + 0.5 * sin(PI * x[2] / 0.5)
	var at := Vector2(x0 - r * 0.7, by - h / 2 + 1.0)
	draw_circle(at, r + 1.5, INK); draw_circle(at, r, GOLD); draw_circle(at, r - 1.5, Color("#2a1f33"))
	draw_string(font, at + Vector2(-font.get_string_size(no, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x / 2.0, (font.get_ascent(fs) - font.get_descent(fs)) / 2.0), no, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, Color("#fff6dc"))

# words over a unit that rise with it and fade: a hero's new level and, under it, what it taught him
const SAY_FOR := 2.2
var _said: Array = []           # [unit's id, its lines, age, the point it is over]
func say(id: int, lines: Array, at: Vector3) -> void:
	_said = _said.filter(func(x): return x[0] != id)
	_said.append([id, lines, 0.0, at])

func _draw_said(cam: Camera3D, units, k: float) -> void:
	var font: Font = UI.font("bold"); var fs := UI.px(23)
	for x in _said.duplicate():
		x[2] += view.real_dt
		if x[2] >= SAY_FOR: _said.erase(x); continue
		var r = units.recs.get(x[0])
		if r != null: x[3] = Vector3(r.x, units.top_of(r) + 0.25, r.z)
		if cam.is_position_behind(x[3]): continue
		var p := cam.unproject_position(x[3]); var q: float = x[2] / SAY_FOR; var a := clampf((1.0 - q) * 4.0, 0.0, 1.0)
		var y: float = p.y - 16.0 * k - (0.0 if view.fx.calm else fs * 1.2 * (1.0 - pow(1.0 - q, 3.0))) - fs * 1.2 * (x[1].size() - 1)
		for i in x[1].size():
			var f := fs if i == 0 else int(fs * 0.85); var at := Vector2(p.x - font.get_string_size(x[1][i], HORIZONTAL_ALIGNMENT_LEFT, -1, f).x / 2.0, y + i * fs * 1.1).round()
			draw_string_outline(font, at, x[1][i], HORIZONTAL_ALIGNMENT_LEFT, -1, f, maxi(5, roundi(f * 0.36)), Color(INK, a))
			draw_string(font, at, x[1][i], HORIZONTAL_ALIGNMENT_LEFT, -1, f, Color(Color("#ffd76a") if i == 0 else CREAM, a))

var _heroes: Array = []         # this frame's: [unit, place, width and height of his bar]
var _marks: Array = []          # this frame's: [unit's id, place, trait, building]
var _tops: Array = []           # the badges drawn last: [trait, where]
var _had := {}                  # the units whose badge showed last frame, and how far each was lifted: they keep it, so it doesn't hop about in a squad

func _want_badge(r, cam: Camera3D, units, sz: Vector2, pxu: float) -> void:
	if pxu < BADGE_FAR: return
	var p3 := Vector3(r.x, units.top_of(r) + 0.25, r.z)
	if cam.is_position_behind(p3): return
	var p := cam.unproject_position(p3)
	if p.x < -20 or p.x > sz.x + 20 or p.y < -20 or p.y > sz.y + 40: return
	_marks.append([r.id, p, r.special, r.u.src if r.u.src != null else -r.id])

static var _icons := {}
static func _icon(id: String, px: int) -> Texture2D:
	var k := id + str(ceili(px / 8.0))
	if not _icons.has(k): _icons[k] = TraitMark.icon(id, ceili(px / 8.0) * 16)
	return _icons[k]

func _draw_badges(k: float, pxu: float) -> void:
	var shown := {}
	if _marks.size():
		var size := roundf(clampf(pxu * 1.2, 24.0, 36.0) * bar_scale); var by := {}; var keep := []
		var lift := maxf(3.0, roundf(3.2 * minf(1.5, k) * bar_scale)) + size * 0.24 + 2.0      # clear of the health bar, there or not
		for pass_ in 2:      # those that had one first
			for m in _marks:
				if _had.has(m[0]) != (pass_ == 0): continue
				var near := pxu * (2.2 if pass_ == 0 else 2.9); var took := false
				for q in by.get(m[3], []): if absf(q.x - m[1].x) < near and absf(q.y - m[1].y) < near: took = true; break
				if took: continue
				if not by.has(m[3]): by[m[3]] = []
				by[m[3]].append(m[1]); keep.append(m); shown[m[0]] = _had.get(m[0], 0.0)
		if keep.size() > BADGE_FULL:
			by.clear()
			var one := []
			for m in keep:
				if by.has(m[3]): shown.erase(m[0])
				else: by[m[3]] = true; one.append(m)
			keep = one
		if keep.size() <= BADGE_MOST:
			var set_ := []
			_tops.clear()
			for m in keep:      # one that would lie over another's goes up above it, on a longer point
				var up := 0.0
				for tries in 4:
					var clear := true
					for q in set_: if absf(q.x - m[1].x) < size * 0.86 and absf(q.y - (m[1].y - up)) < size * 0.9: up = maxf(up + 1.0, m[1].y - q.y + size * 0.92); clear = false
					if clear: break
				set_.append(m[1] - Vector2(0, up))
				up = move_toward(shown[m[0]], up, maxf(1.0, size * view.real_dt * 6.0)) if _had.has(m[0]) else up
				shown[m[0]] = up
				var at := Vector2(roundf(m[1].x), roundf(m[1].y - lift - up)); var w := size * 0.2
				if up > 1.0: draw_line(at, at + Vector2(0, size * 0.12 + up), INK, 3.0); draw_line(at, at + Vector2(0, size * 0.1 + up), TraitMark.colour(m[2]), 1.0)
				at.y += up; draw_colored_polygon(PackedVector2Array([at + Vector2(-w, -size * 0.12), at + Vector2(w, -size * 0.12), at + Vector2(0, size * 0.24)]), INK); at.y -= up   # it points at its unit
				_tops.append([m[2], Rect2(at - Vector2(size * 0.5, size), Vector2(size, size))])
			for q in _tops: draw_texture_rect(_icon(q[0], int(size)), q[1], false)      # over all the points
	_marks.clear(); _had = shown

# the skulls over Skeletons that have just got up: each pops in, floats up and fades. In a big fight only the newest
const RISE_FOR := 1.3
const RISE_MOST := 10
const SKULL := "<svg viewBox=\"0 0 24 24\"><circle cx=\"12\" cy=\"12\" r=\"10.6\" fill=\"%s\" stroke=\"#1a1418\" stroke-width=\"2\"/><circle cx=\"12\" cy=\"12\" r=\"9\" fill=\"none\" stroke=\"#8ff0bd\" stroke-width=\"1.3\"/><path d=\"M12 5.2c-3.6 0-6 2.400-6 5.500 0 2 .9 3.300 2.300 4.100V18h7.400v-3.200c1.400-.8 2.300-2.100 2.300-4.100 0-3.100-2.400-5.500-6-5.500z\" fill=\"#f4efe0\"/><circle cx=\"9.500\" cy=\"11.200\" r=\"1.700\" fill=\"#1a1418\"/><circle cx=\"14.500\" cy=\"11.200\" r=\"1.700\" fill=\"#1a1418\"/><path d=\"M10.700 15.800V18M13.300 15.800V18\" stroke=\"#1a1418\" stroke-width=\".9\"/></svg>"      # on its side's colour (in co-op its player's), with a rim of the green light
func _draw_risen(cam: Camera3D, units, sz: Vector2, pxu: float) -> void:
	for q in units.risen: q[1] += view.real_dt
	units.risen = units.risen.filter(func(q): return q[1] < RISE_FOR).slice(-RISE_MOST)
	if units.risen.is_empty(): return
	var size := clampf(pxu * 1.5, 28.0, 44.0) * bar_scale
	for q in units.risen:
		var p3: Vector3 = q[0] + Vector3(0, 3.0, 0)
		if cam.is_position_behind(p3): continue
		var age: float = q[1]; var pop := minf(1.0, age / 0.18); pop = pop * (1.0 + 0.6 * sin(pop * PI))
		var at := cam.unproject_position(p3) - Vector2(0, size * (0.4 + 0.7 * age / RISE_FOR))
		if at.x < -size or at.x > sz.x + size or at.y < -size or at.y > sz.y + size: continue
		var col: Color = units.team_col(q[2]).darkened(0.18)
		draw_texture_rect(Icons.from_svg("skull" + col.to_html(false), SKULL % ("#" + col.to_html(false)), 96), Rect2(at - Vector2.ONE * size * pop * 0.5, Vector2.ONE * size * pop), false, Color(1, 1, 1, clampf((RISE_FOR - age) / 0.35, 0.0, 1.0)))

# what the players' towers shoot at by their pick (battle_screen.gd sets it): [{id, col, mine}], and what a click would pick now
var aims: Array = []
var aim_hover := -1
var aiming := false             # your tower is selected: its reach shows, and a line to its target
var aim_from := Vector3.ZERO    # where your shots start
const AIM := Color("#ffe08a")

# a target mark round a unit: a ring with four ticks, on a dark edge
func _mark_target(at: Vector2, r: float, col: Color, w: float) -> void:
	for q in [[INK, w + 2.5], [col, w]]:
		draw_arc(at, r, 0, TAU, 32, q[0], q[1], true)
		for i in 4:
			var d := Vector2.from_angle(i * PI / 2)
			var out: float = 1.0 if q[0] == INK else 0.0
			draw_line(at + d * (r * 0.62 - out), at + d * (r * 1.4 + out), q[0], q[1], true)

func _dashes(a: Vector2, b: Vector2, col: Color, w: float) -> void:
	draw_dashed_line(a, b, Color(INK, col.a * 0.7), w + 2.0, 9.0, true, true)
	draw_dashed_line(a, b, col, w, 9.0, true, true)

func _draw_aims(cam: Camera3D, units, pxu: float) -> void:
	var st: Dictionary = view.state
	if st.phase != "combat": return
	var w := maxf(2.5, roundf(pxu / 7.0)) * minf(1.4, bar_scale)
	if aiming:
		var far: float = GD.CFG.towerRng; var x := L.wx(far); var half: float = st.laneHalf
		var foot := Vector3(L.TOWER_X[0], 0.05, 0)
		var gap: float = GD.COOP_CFG.chasmHalf
		var each: float = 2.0 * half / view.way.lanes
		for k in view.way.lanes:      # across the lane, or each of them
			var q := [-half + each * k + (gap if k else 0.0), -half + each * (k + 1) - (gap if k < view.way.lanes - 1 else 0.0)]
			var ends := [view.way.at(far, q[0], 0.05), view.way.at(far, q[1], 0.05)]
			if not ends.any(cam.is_position_behind): _dashes(cam.unproject_position(ends[0]), cam.unproject_position(ends[1]), Color(AIM, 0.75), w)
		var ring := PackedVector2Array()
		for i in 33: ring.append(cam.unproject_position(foot + Vector3(cos(i * TAU / 32), 0, sin(i * TAU / 32)) * 3.1))
		if not cam.is_position_behind(foot): draw_polyline(ring, INK, w + 2.5, true); draw_polyline(ring, AIM, w, true)
	var taken := {}
	for q in aims + ([{"id": aim_hover, "col": Color(AIM, 0.55), "mine": false}] if aim_hover >= 0 else []):
		var r = units.recs.get(q.id)
		if r == null or r.dying >= 0 or r.u.dugT > 0: continue
		var p3 := Vector3(r.x, units.top_of(r) * 0.55, r.z)
		if cam.is_position_behind(p3): continue
		var at := cam.unproject_position(p3)
		var size := clampf(at.distance_to(cam.unproject_position(Vector3(r.x, units.top_of(r), r.z))) * 1.15, 11.0, 60.0) * minf(1.4, bar_scale)
		if q.mine and aiming and not cam.is_position_behind(aim_from): _dashes(cam.unproject_position(aim_from), at, Color(q.col, 0.55), maxf(1.5, w * 0.6))
		var n: int = taken.get(q.id, 0)   # two players on one enemy: a ring each
		taken[q.id] = n + 1
		_mark_target(at, size + n * (w + 4.0), q.col, w if q.mine else maxf(1.5, w * 0.7))

# the Siege Cart: how many units of each team stand near it, with an arrow the way it rolls, and what a tower lost to the last one
func _draw_cart(cam: Camera3D, st: Dictionary, sz: Vector2, k: float) -> void:
	var cart = view.fx.cart
	var font := UI.font("bold")
	if cart.on and st.phase == "combat":
		var p3 := Vector3(cart.x, cart.TALL, 0)
		if not cam.is_position_behind(p3):
			var p := cam.unproject_position(p3).round()
			count_plate(self, p, roundf(clampf(13.0 * k, 17.0, 26.0) * bar_scale), st.cart.n, st.cart.lead, font)
	for r in cart.rams: r[2] += view.real_dt
	cart.rams = cart.rams.filter(func(r): return r[2] < 1.8)
	for r in cart.rams:
		var p3 := Vector3(L.TOWER_X[0] + 5.5 if r[0] == 0 else view.field.foe_x - 5.5, 3.6, 0)   # in front of it: the gold for its health goes up over the tower
		if cam.is_position_behind(p3): continue
		var fs := roundi(clampf(24.0 * k, 30.0, 46.0) * bar_scale)
		var text := "−%d" % roundi(r[1])
		var w := font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
		var at := cam.unproject_position(p3) - Vector2(w / 2.0, 26.0 * r[2])
		at.x = clampf(at.x, 10.0, sz.x - w - 10.0); at.y = maxf(at.y, fs * 1.4)
		var a := clampf((1.8 - r[2]) / 0.5, 0.0, 1.0)
		draw_string_outline(font, at, text, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, 8, Color(INK, a)); draw_string(font, at, text, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, Color(1.0, 0.62, 0.5, a))

# yours on the left, theirs on the right, between them an arrow the way it goes. at: the middle of its foot; fs: the figures' size
static func count_plate(c: CanvasItem, at: Vector2, fs: float, n: Array, lead: int, font: Font) -> void:
	var w := fs * 1.35; var h := fs * 1.3; var mid := fs * 1.05
	var r := Rect2(at.x - w - mid / 2.0, at.y - h, w * 2.0 + mid, h)
	c.draw_rect(r.grow(3.0), INK); c.draw_rect(r.grow(1.5), GOLD); c.draw_rect(r, Color("#241d2c"))
	for i in 2:
		var b := Rect2(r.position.x + i * (w + mid), r.position.y, w, h)
		c.draw_rect(b, UI.side_col(i).darkened(0.05 if lead == i else 0.45))
		var t := str(int(n[i])); var tw := font.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, int(fs)).x
		var y := b.get_center().y + (font.get_ascent(int(fs)) - font.get_descent(int(fs))) / 2.0
		c.draw_string_outline(font, Vector2(b.get_center().x - tw / 2.0, y), t, HORIZONTAL_ALIGNMENT_LEFT, -1, int(fs), 4, INK)
		c.draw_string(font, Vector2(b.get_center().x - tw / 2.0, y), t, HORIZONTAL_ALIGNMENT_LEFT, -1, int(fs), Color.WHITE if lead == i else Color(1, 1, 1, 0.8))
	arrow(c, r.get_center(), fs * 0.36, lead)

# the way it goes: to the enemy tower (0), to yours (1), or a bar for neither
static func arrow(c: CanvasItem, m: Vector2, s: float, lead: int) -> void:
	if lead < 0: c.draw_rect(Rect2(m - Vector2(s, s * 0.22), Vector2(s * 2.0, s * 0.44)), Color(1, 1, 1, 0.45)); return
	var d := 1.0 if lead == 0 else -1.0
	c.draw_colored_polygon(PackedVector2Array([m + Vector2(-d * s * 0.8, -s), m + Vector2(d * s, 0), m + Vector2(-d * s * 0.8, s)]), Color("#ffe89a"))

func _draw() -> void:
	if view == null or view.state == null: return
	var t0 := Time.get_ticks_usec()
	var cam: Camera3D = view.camera
	var st: Dictionary = view.state
	var sz := get_viewport_rect().size
	# how many pixels one world unit is near the middle of the lane: sets the bars' size
	var a := cam.unproject_position(Vector3.ZERO); var b := cam.unproject_position(Vector3(1, 0, 0))
	var pxu := a.distance_to(b)
	var k := clampf(pxu / 9.0, 1.0, 2.2)
	var rdt: float = view.real_dt
	var units = view.units
	if st.units.size() <= max_bars:
		for r in units.recs.values():
			if r.dying >= 0 or r.come and r.come.air(): continue
			var u = r.u
			if u.dugT > 0: continue
			var fr: float = maxf(0.0, u.hp / u.maxHp)
			if r.hp_f < 0 or fr > r.hp_f: r.chip = fr; r.chip_t = 0.0
			elif fr < r.hp_f: r.chip_t = 0.3
			r.hp_f = fr
			if r.chip_t > 0: r.chip_t -= rdt
			else: r.chip = maxf(fr, r.chip - rdt * 0.9)
			if u.lord: continue   # his bar is the tower's, drawn below
			if r.special != "" and badges: _want_badge(r, cam, units, sz, pxu)
			if fr >= 1.0 and r.chip <= fr and not u.hero: continue
			var top: float = units.top_of(r) + 0.25
			var p3 := Vector3(r.x, top, r.z)
			if cam.is_position_behind(p3): continue
			var p := cam.unproject_position(p3)
			if p.x < -40 or p.x > sz.x + 40 or p.y < -40 or p.y > sz.y + 40: continue
			var wide: float = 15.0 * k * bar_scale * (1.5 if r.big > 1.0 or u.hero else 1.0) * r.part; var high: float = maxf(3.0, roundf(3.2 * minf(1.5, k) * bar_scale))
			bar(p.x, p.y, wide, high, fr, r.chip, u.side, false)
			if u.hero: _heroes.append([u, p, wide, high])
	_draw_cart(cam, st, sz, k)
	_draw_aims(cam, units, pxu)
	_draw_badges(k, pxu)
	for h in _heroes: _hero_bar(st, h[0], h[1].x, h[1].y, h[2], h[3], k)      # over the badges
	_heroes.clear()
	_draw_said(cam, units, k)
	_draw_risen(cam, units, sz, pxu)
	_draw_race(cam, st, k, sz)
	# each tower's life, over its crystal
	for i in view.field.towers.size():
		var tw = view.field.towers[i]
		if tw == null: continue
		var p3: Vector3 = tw.bar + Vector3(0, 1.35, 0)
		if i == 1 and st.get("lord") != null:   # the last boss is out: the tower's life is his, and its bar goes with him
			var r = units.recs.get(st.lord.id)
			if r == null: continue
			p3 = Vector3(r.x, units.top_of(r) + 0.6, r.z)
		if cam.is_position_behind(p3): continue
		var p := cam.unproject_position(p3)
		for q in tw.tall: p.y = minf(p.y, cam.unproject_position(q + Vector3(0, 1.35, 0)).y)
		var bw := 54.0 * k
		if p.x < -40 or p.x > sz.x + 40 or p.y > sz.y + 40: continue
		var sd = st.sides[i]
		var f: float = clampf(sd.towerHp / sd.towerMaxHp, 0.0, 1.0)
		bar(clampf(p.x, bw / 2 + 6, sz.x - bw / 2 - 6), maxf(14.0, p.y), bw, roundf(6 * minf(1.4, k)), f, maxf(f, tw.chip), i, true, gate_at(st) if i == 1 else 0.0)
	# the banner: Victory or Defeat at the end, Paused between rounds
	var banner := ""
	if st.phase == "over" and view.show_banner: banner = "Victory" if st.winner == 0 else "Defeat"
	elif st.phase == "build" and st.units.size() and view.show_paused: banner = "Paused"
	if banner != "":
		var font := get_theme_default_font()
		var fs := 46 if st.phase == "over" else 22
		var tw := font.get_string_size(banner, HORIZONTAL_ALIGNMENT_LEFT, -1, fs)
		var pos := Vector2(sz.x / 2 - tw.x / 2, sz.y * (0.3 if st.phase == "over" else 0.12))
		var plate := Rect2(pos.x - 28, pos.y - fs * 0.95, tw.x + 56, fs * 1.35)
		draw_rect(plate, Color(0.08, 0.07, 0.1, 0.78))
		draw_rect(plate, GOLD, false, 2.0)
		draw_string_outline(font, pos, banner, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, 6, Color(0.1, 0.07, 0.08))
		draw_string(font, pos, banner, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, GOLD if st.phase == "over" else Color("#e9dfc8"))
	draw_usec = Time.get_ticks_usec() - t0
