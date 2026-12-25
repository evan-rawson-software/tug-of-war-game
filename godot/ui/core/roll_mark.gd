# How good a copy's stat roll is, at a glance (Evan, 2026-12-22: "how close to the maximum rolls each building is ... color
# coding"): a frame in the roll's colour, worst to best red, grey, white, green, blue, orange and holographic, and seven
# pips with one more lit for each step up, so the colour is never the only sign. Lay it over a building's picture,
# a card or a battle button; it takes no mouse. Used only for buildings that are, or could be, yours.
#   RollMark.new().setup(def.get("roll"))                    a frame and pips along the bottom edge
#   RollMark.new().setup(roll, {"pip": 5, "line": 2})        smaller, for tiles and buttons
#   RollMark.new().setup(roll, {"line": 0})               the pips alone (pips_size() is the room they need)
#   RollMark.new().setup(def)                                the same for a building; a unique one (no roll) gets a gold frame and no pips
#   o: pip (size of one pip), line (frame width, 0: none), radius, pips_top (pips along the top edge instead)
extends Control

const Run := preload("res://godot/run/run.gd")

const COLS := [Color("#d8453a"), Color("#8f8f96"), Color("#f4f1e6"), Color("#4fb74a"), Color("#3f8cf0"), Color("#ff8a1e"), Color("#ff7ad9")]
# the same on parchment, for the rolled numbers of a stat sheet (white, an average roll, is plain ink)
const INK := [Color("#b3261e"), Color("#6f6a66"), Color("#3a2a1c"), Color("#2c7a2a"), Color("#1f5fbf"), Color("#b85200"), Color("#b85200")]
const HOLO := 6
const UNIQUE := 7   # not a roll: a unique building always has the same numbers (Run.isUnique)
const UNIQUE_COL := Color("#ffd98a")

var rank := 2
var pip := 8.0
var line := 4.0
var radius := 8.0
var pips_top := false
var _t := 0.0
var _shown := -1.0

func setup(roll, o := {}) -> Control:
	rank = of(roll) if roll is Dictionary else Run.rollRank(roll)
	pip = float(o.get("pip", pip)); line = float(o.get("line", line)); radius = float(o.get("radius", radius)); pips_top = bool(o.get("pips_top", false))
	name = "RollMark"
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	set_process(rank == HOLO)
	if not resized.is_connected(queue_redraw): resized.connect(queue_redraw)
	return self

# the same mark for another roll
func show_roll(roll) -> void:
	show_rank(Run.rollRank(roll))
# a building's rank
static func of(def: Dictionary) -> int:
	return UNIQUE if def.get("unique", false) else Run.rollRank(def.get("roll"))
func show_rank(r: int) -> void:
	if r == rank: return
	rank = r
	set_process(rank == HOLO)
	queue_redraw()

# the room the pips need when they stand alone (line 0)
func pips_size() -> Vector2:
	return Vector2(pip * (1.35 * (COLS.size() - 1) + 2.4), pip * 1.9)

# the pips alone, as a control of their own size: for a roll of this rank
static func pips(r: int, px := 7.0) -> Control:
	var m = new()
	m.setup(null, {"line": 0, "pip": px})
	m.set_anchors_preset(Control.PRESET_TOP_LEFT)
	m.custom_minimum_size = m.pips_size()
	m.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	m.name = "Pips"
	m.show_rank(r)
	return m

# the rank's name (RUN_CFG.rollRanks), for tooltips
static func title(roll) -> String:
	var r: int = of(roll) if roll is Dictionary else Run.rollRank(roll)
	return word(r) + ("" if r == UNIQUE else " roll")

# ---------- the word (Evan, 2026-12-24: "Yes, show the word") ----------
# its colour is the frame's own, so it is written on something dark: the battle's panels, or the tag below on parchment
static func word(r: int) -> String: return "Unique" if r == UNIQUE else str(Run.CFG().rollRanks[r].name)

static func word_bb(r: int) -> String:
	var w := word(r)
	if r != HOLO: return "[b][color=#%s]%s[/color][/b]" % [(UNIQUE_COL if r == UNIQUE else COLS[r]).to_html(false), w]
	var out := ""
	for i in w.length(): out += "[color=#%s]%s[/color]" % [Color.from_hsv(0.92 - 0.85 * i / float(w.length()), 0.5, 1.0).to_html(false), w[i]]
	return "[b]%s[/b]" % out

static func tag(r: int, px := 20) -> PanelContainer:
	var l := RichTextLabel.new()
	l.bbcode_enabled = true; l.fit_content = true; l.scroll_active = false
	l.autowrap_mode = TextServer.AUTOWRAP_OFF
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	l.add_theme_font_override("bold_font", preload("res://godot/ui/theme/ui_theme.gd").font("body_bold"))
	l.add_theme_font_size_override("bold_font_size", px); l.add_theme_font_size_override("normal_font_size", px)
	l.text = word_bb(r)
	var box := StyleBoxFlat.new()
	box.bg_color = Color(0.09, 0.06, 0.05)
	box.set_corner_radius_all(int(px * 0.35))
	box.content_margin_left = px * 0.45; box.content_margin_right = px * 0.45
	var p := PanelContainer.new()
	p.name = "RollWord"
	p.add_theme_stylebox_override("panel", box)
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	p.size_flags_vertical = Control.SIZE_SHRINK_CENTER; p.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	p.add_child(l)
	return p

# holographic: the colours drift slowly round, and stand still with Calm effects on
func _process(dt: float) -> void:
	var gs := get_tree().root.get_node_or_null("GameSettings")
	if not is_visible_in_tree() or (gs != null and gs.calm()): return
	_t = fposmod(_t + dt * 0.14, 1.0)
	if absf(_t - _shown) > 0.006: queue_redraw()

func _holo(at: float) -> Color:
	return Color.from_hsv(fposmod(at + _t, 1.0), 0.55, 1.0)

func _outline(r: Rect2, rad: float) -> PackedVector2Array:
	var pts := PackedVector2Array()
	for c in [[r.position + Vector2(rad, rad), PI], [Vector2(r.end.x - rad, r.position.y + rad), PI * 1.5], [r.end - Vector2(rad, rad), 0.0], [Vector2(r.position.x + rad, r.end.y - rad), PI * 0.5]]:
		for k in 5: pts.append(c[0] + Vector2.from_angle(c[1] + PI / 8.0 * k) * rad)
	pts.append(pts[0])
	return pts

func _frame(pts: PackedVector2Array) -> void:
	draw_polyline(pts, Color(0.09, 0.06, 0.05, 0.85), line + 2.5, true)   # a dark edge, so white and grey show on parchment
	if rank != HOLO:
		draw_polyline(pts, Color("#e0ac4a") if rank == UNIQUE else COLS[rank], line, true)
		return
	var mid := size / 2
	for i in pts.size() - 1:
		var n := maxi(1, int(pts[i].distance_to(pts[i + 1]) / 8.0))
		for k in n:
			var a := pts[i].lerp(pts[i + 1], k / float(n)); var b := pts[i].lerp(pts[i + 1], (k + 1.0) / n)
			draw_line(a, b, _holo(((a + b) / 2 - mid).angle() / TAU * 2.0), line, true)

func _draw() -> void:
	_shown = _t
	if line > 0:
		var r := Rect2(Vector2.ZERO, size).grow(-line * 0.5 - 1.0)
		_frame(_outline(r, minf(radius, minf(r.size.x, r.size.y) * 0.3)))
	if pip <= 0 or rank == UNIQUE: return
	var n := COLS.size()
	var gap := pip * 1.35
	var w := gap * (n - 1) + pip
	var mx := size.x / 2
	var y: float = line + pip * 0.95 if pips_top else size.y - line - pip * 0.95
	var box := StyleBoxFlat.new()
	box.bg_color = Color(0.09, 0.06, 0.05, 0.88)
	box.set_corner_radius_all(int(pip * 0.8))
	draw_style_box(box, Rect2(mx - w / 2 - pip * 0.6, y - pip * 0.85, w + pip * 1.2, pip * 1.7))
	for i in n:
		var c := Vector2(mx - w / 2 + pip / 2 + gap * i, y)
		var d := pip * 0.62 if i <= rank else pip * 0.4
		var col: Color = (_holo(i / float(n)) if rank == HOLO else COLS[rank]) if i <= rank else Color(1, 1, 1, 0.22)
		draw_colored_polygon(PackedVector2Array([c + Vector2(0, -d), c + Vector2(d, 0), c + Vector2(0, d), c + Vector2(-d, 0)]), col)
