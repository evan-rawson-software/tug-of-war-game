# The gold your team earns, where it was earned: a coin and "+3" float up from a fallen enemy (or one of Ysolt's own) and fade (Evan, 2026-12-25: "show "+N" in gold text
# floating where they died. It should float up slightly over a few seconds and then fade away"; 2026-12-27: "make them slightly smaller and add the
# gold coin icon so it matches the gold displayed elsewhere"). The enemy tower's marks (Sim.gateBounty)
# show theirs bigger, at the tower. What the enemy earns isn't drawn: the battle report has it.
# It reads st.golds, which only grows, and draws in 2D over the 3D view, so the figures keep one readable size however far out the
# camera is. Many at once move apart; where there is no room left, or MOST are up, a new one joins one that has just come, so what
# is shown always adds up to what was earned. Off unless a screen turns it `on` (the menu's battle leaves it off).
extends Control

const L := preload("res://godot/battle/battle_lane.gd")
const UI := preload("res://godot/battle_ui/ui_skin.gd")

const LIFE := 2.8       # real seconds one is up, at any battle speed
const FADE := 0.8       # the last of them, fading
const RISE := 17.0      # design pixels a second. All rise alike, so what was apart stays apart
const POP := 0.16       # seconds a new one takes to settle to its size (never with Calm effects)
const FRESH := 0.9      # up to this age one can still take more gold in
const MOST := 28
const BACKLOG := 60     # more than this at once is a battle caught up with, not watched: only the last ones show
const SIZE := [[100, 26.0], [50, 23.0], [0, 20.5]]   # gold from, design size: a better unit's bounty is a little bigger
const GATE_SIZE := 39.0
const COIN := 0.96       # the coin beside it, in letter heights, about as on the gold plates (gold_line.gd)
const GAP := 0.0         # and the room between: the picture has its own on that side. Close, so a crowd's coins stay with their numbers
const RIMS := [[15.6 / 24, 8.2 / 24, 7.6 / 24], [9.2 / 24, 14.4 / 24, 8.8 / 24]]   # its two coins, x, y and radius: a dark edge behind them, as the figures have
const GOLD := Color("#ffd34d")
const EDGE := Color(0.13, 0.07, 0.03, 0.95)
const UP := 1.9         # metres over the ground it starts, and over a flyer's
const UP_AIR := 3.4

signal gate_gold(at: Vector3)   # yours for a mark of the enemy tower's: for the ears

var view                # battle_view.gd
var way := L.Way.new()        # where the lanes lie (battle_view.gd sets it; the unit stage has one straight lane)
var on := false
var me := 0             # whose own gold it shows beside the team's: what Ysolt's fallen units bring is hers alone
var calm := false
var live: Array = []    # {n, at: the place in the world, off: moved aside by (pixels), age, bump, gate}
var _seen := 0
var _coin: Texture2D = UI.icon_tex("coin")
var _from := Transform3D()   # where the camera was last frame
var usec := 0           # what the last frame took

func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS   # the coin is drawn far smaller than its picture

# a battle begins, or is taken up again: what was earned before isn't shown again
func begin(st: Dictionary) -> void:
	live.clear()
	_seen = st.get("golds", []).size()
	queue_redraw()

func step(st: Dictionary, rdt: float) -> void:
	if not on: return
	var t0 := Time.get_ticks_usec()
	var had := live.size() > 0
	for x in live:
		x.age += rdt
		x.bump = maxf(0.0, x.bump - rdt)
	if had: live = live.filter(func(x): return x.age < LIFE)
	var golds: Array = st.get("golds", [])
	if golds.size() < _seen: _seen = golds.size()
	_seen = maxi(_seen, golds.size() - BACKLOG)
	while _seen < golds.size():
		var g: Dictionary = golds[_seen]
		_seen += 1
		if g.team == 0 and g.get("own", me) == me: _earn(g)
	if live.size() > 1 and view.camera.global_transform != _from: _spread()
	_from = view.camera.global_transform
	if had or live.size(): queue_redraw()
	usec = Time.get_ticks_usec() - t0

func _earn(g: Dictionary) -> void:
	var gate: bool = g.get("gate", false)
	var x := {"n": int(g.n), "gate": gate, "age": 0.0, "bump": POP, "off": Vector2.ZERO, "at": Vector3.ZERO}
	if gate: x.at = view.field.towers[1].bar - Vector3(0, 0.6, 0); gate_gold.emit(x.at)
	else: x.at = way.at(g.pos, g.lat, UP_AIR if g.get("air", false) else UP)
	var p := place(x)
	if p == Vector2.INF: live.append(x); return   # behind the camera
	if live.size() < MOST:
		# the first free spot of those round where it fell
		var sz := box(x)
		var others := []
		for o in live:
			var q := place(o)
			if q != Vector2.INF: others.append(Rect2(q - box(o) / 2, box(o)).grow(-1))
		for d: Vector2 in _spots():
			var r := Rect2(p + d * sz - sz / 2, sz)
			if others.any(func(o): return o.intersects(r)): continue
			x.off = d * sz
			live.append(x)
			return
	# no room: into the nearest that has just come up, or else in the place of the oldest
	var best = null
	var bd := INF
	for o in live:
		if o.gate != gate or o.age > FRESH: continue
		var q := place(o)
		var d := q.distance_to(p) if q != Vector2.INF else 1e6
		if d < bd: bd = d; best = o
	if best != null:
		best.n += x.n
		best.age = minf(best.age, POP)
		best.bump = POP
		return
	if live.size() >= MOST:
		for i in live.size():
			if not live[i].gate: live.remove_at(i); break
	live.append(x)

# where to look for room, in its own widths and heights: the nearest first
static var _round := []
static func _spots() -> Array:
	if _round.is_empty():
		for y in [0.0, -0.5, -1.0, -1.5, -2.0]:
			for x in [0.0, 0.25, -0.25, 0.5, -0.5, 0.75, -0.75, 1.0, -1.0, 1.25, -1.25]: _round.append(Vector2(x, y))
		_round.sort_custom(func(a, b): return a.length_squared() * 100 + a.x - a.y * 0.1 < b.length_squared() * 100 + b.x - b.y * 0.1)
	return _round

# the camera moved: those it brought together go apart again
func _spread() -> void:
	var at := []
	var half := []
	for x in live: at.append(place(x)); half.append(box(x) / 2)
	for again in 4:   # parting two can push one into a third
		var parted := true
		for i in live.size():
			if at[i] == Vector2.INF: continue
			for j in range(i + 1, live.size()):
				if at[j] == Vector2.INF: continue
				var d: Vector2 = at[j] - at[i]
				var into: Vector2 = half[i] + half[j] - d.abs()
				if into.x <= 0.5 or into.y <= 0.5: continue
				parted = false
				var by := Vector2(into.x * (1.0 if d.x >= 0 else -1.0), 0) if into.x < into.y else Vector2(0, into.y * (1.0 if d.y > 0 else -1.0))
				at[i] -= by / 2; at[j] += by / 2
				live[i].off -= by / 2; live[j].off += by / 2
		if parted: return

static func font_size(x: Dictionary) -> int:
	if x.gate: return UI.fs(GATE_SIZE, "bold")
	for s in SIZE: if x.n >= s[0]: return UI.fs(s[1], "bold")
	return UI.fs(SIZE[-1][1], "bold")

func box(x: Dictionary) -> Vector2:
	var fs := font_size(x)
	return Vector2(fs * (0.95 + COIN + GAP + 0.5 * str(x.n).length()), fs * 0.95)

# where its middle is on the screen now, or Vector2.INF when that is behind the camera
func place(x: Dictionary) -> Vector2:
	var cam: Camera3D = view.camera
	if cam.is_position_behind(x.at): return Vector2.INF
	var p := cam.unproject_position(x.at)
	if x.gate:   # with the tower half off the screen it stays whole, as the tower's health bar does (battle_overlay.gd)
		var w: float = get_viewport_rect().size.x
		var half := box(x).x / 2
		if p.x > -40 and p.x < w + 40: p.x = clampf(p.x, half, w - half)
	return p + x.off - Vector2(0, UI.k * RISE * x.age)

func _draw() -> void:
	if view == null or live.is_empty(): return
	var font := UI.font("bold")
	var sz := get_viewport_rect().size
	for x in live:
		var p := place(x)
		if p.x < -90 or p.x > sz.x + 90 or p.y < -40 or p.y > sz.y + 60 or p == Vector2.INF: continue
		var fs := font_size(x)
		var text := "+" + UI.CT.whole(x.n)
		var a := clampf((LIFE - x.age) / FADE, 0.0, 1.0)
		var c := roundf(fs * COIN)
		var lead := c + roundf(fs * GAP)
		var w := lead + font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
		var k: float = 1.0 if calm or x.bump <= 0.0 else 1.0 + 0.45 * x.bump / POP
		var to := Vector2(lead - w / 2, fs * 0.33).round()
		draw_set_transform(p.round(), 0.0, Vector2(k, k))
		var at := Vector2(to.x - lead, roundf(-c / 2))
		var e := maxf(1.5, fs * 0.07)
		for o in RIMS: draw_circle(at + Vector2(o[0], o[1]) * c, o[2] * c + e / 2 - 0.5, Color(EDGE, EDGE.a * a), false, e + 1.0, true)   # rings: a full disc would show through the fading coin
		draw_texture_rect(_coin, Rect2(at, Vector2(c, c)), false, Color(1, 1, 1, a))
		draw_string_outline(font, to, text, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, maxi(4, roundi(fs * 0.3)), Color(EDGE, EDGE.a * a))
		draw_string(font, to, text, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, Color(GOLD, a))
	draw_set_transform(Vector2.ZERO)
