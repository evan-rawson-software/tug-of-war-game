# Painted health bars over the units and the towers, and the battle's banner: a dark
# ink rim, a dark track, a cream strip for the damage just taken, the fill in the side's colour with a highlight; the
# towers' bars are bigger, with quarter marks and a gold rim. Drawn in 2D over the 3D view, so they stay crisp.
extends Control

const BARC := [[Color("#b4efbf"), Color("#6FD08C"), Color("#2f7a46")], [Color("#ffe39a"), Color("#E8B84A"), Color("#a8601d")]]
const INK := Color(0.137, 0.11, 0.149, 0.9)
const TRACK := Color("#4a3f4e")
const CREAM := Color("#f1e6cf")
const GOLD := Color("#d9a441")
const GD := preload("res://godot/sim/game_data.gd")

var view          # battle_view.gd
var bar_scale := 1.0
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
		draw_polygon(pts, _grad(pts, y0, h, BARC[side]))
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
			if r.dying >= 0: continue
			var u = r.u
			if u.dugT > 0: continue
			var fr: float = maxf(0.0, u.hp / u.maxHp)
			if r.hp_f < 0 or fr > r.hp_f: r.chip = fr; r.chip_t = 0.0
			elif fr < r.hp_f: r.chip_t = 0.3
			r.hp_f = fr
			if r.chip_t > 0: r.chip_t -= rdt
			else: r.chip = maxf(fr, r.chip - rdt * 0.9)
			if u.lord: continue   # his bar is the tower's, drawn below
			if fr >= 1.0 and r.chip <= fr: continue
			var top: float = units.top_of(r) + 0.25
			var p3 := Vector3(r.x, top, r.z)
			if cam.is_position_behind(p3): continue
			var p := cam.unproject_position(p3)
			if p.x < -40 or p.x > sz.x + 40 or p.y < -40 or p.y > sz.y + 40: continue
			bar(p.x, p.y, 15.0 * k * bar_scale, maxf(3.0, roundf(3.2 * minf(1.5, k) * bar_scale)), fr, r.chip, u.side, false)
	# each tower's life, over its crystal
	for i in view.field.towers.size():
		if view.field.towers[i] == null: continue
		var tw: Dictionary = view.field.towers[i]
		var p3: Vector3 = tw.top + Vector3(0, 1.35, 0)
		if i == 1 and st.get("lord") != null:   # the last boss is out: the tower's life is his, and its bar goes with him
			var r = units.recs.get(st.lord.id)
			if r == null: continue
			p3 = Vector3(r.x, units.top_of(r) + 0.6, r.z)
		if cam.is_position_behind(p3): continue
		var p := cam.unproject_position(p3)
		var bw := 54.0 * k
		if p.x < -40 or p.x > sz.x + 40 or p.y > sz.y + 40: continue
		var sd = st.sides[i]
		var f: float = clampf(sd.towerHp / sd.towerMaxHp, 0.0, 1.0)
		bar(clampf(p.x, bw / 2 + 6, sz.x - bw / 2 - 6), maxf(14.0, p.y), bw, roundf(6 * minf(1.4, k)), f, maxf(f, tw.get("chip", f)), i, true, gate_at(st) if i == 1 else 0.0)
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
