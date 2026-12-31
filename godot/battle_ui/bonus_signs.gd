# The big bonuses, seen as they go off in a fight (Evan, 2026-12-26: "Yes, show them"): the icon in the list of bonuses jumps up with what it
# did, "+6" units or the damage so far this round, and the buildings behind it glow for a moment, in the base and on the map. Which ones, and
# what each shows, is in SIGNS: every bonus at 6 that does something in a fight, the unique buildings that do, and the Titan that wakes every 3rd round.
# Relics have their markers on the base instead (Evan, 2026-12-18: "Markers only").
# The first sign of each in a battle has its name beside it; after that it is only the icon and the number.
#   once in a while   War Drums, Hellgate, Supernova, Dragon form: a sign when it happens
#   all the time      Thunderhead, Conflagration, High tide (SUM): one sign for all since the round began, now and then
# It stays calm however much goes off: PAUSE, SUM_PAUSE and AGAIN below hold back signs by the clock on the wall, so ×4 speed shows no more
# of them a second than ×1, and the running ones by the battle's clock too.
# Whose: yours in full, on your list. A teammate's only as a small icon and number at their button, with a fainter glow on their base; the
# enemy's only as an icon and number under their tower's plate. Calm effects: nothing jumps or glows, the number stands by the icon.
# It reads SideState.big (godot/sim/sim.gd), which only counts, and is drawn over the HUD: nothing in it moves or takes the mouse.
extends Control

const UI := preload("res://godot/battle_ui/ui_skin.gd")
const P := preload("res://godot/ui/theme/palette.gd")
const CT := preload("res://godot/ui/core/card_text.gd")
const GD := preload("res://godot/sim/game_data.gd")
const Sim := preload("res://godot/sim/sim.gd")

const SUM := 1             # it goes off all the time: its signs show the sum of the round
# key of SideState.big -> [what the sign says (%s: the number), the small icon before it, SUM or 0]. The Dwarves' Masterwork works while you
# build, where the price says Free
const SIGNS := {
	"Orcs": ["+%s", "", 0], "Automata": ["+%s", "", 0], "Demons": ["+%s", "", 0], "Undead": ["+%s", "", 0],
	"Beastkin": ["×2", "s_speed", 0], "Earth": ["%s", "s_guard", 0], "Humans": ["+%s%%", "", 0], "Dragonkin": ["×%s", "", 0], "Tidefolk": ["%s", "s_dmg", SUM],
	"Storm": ["%s", "s_dmg", SUM], "Fire": ["%s", "s_dmg", SUM], "Elves": ["%s", "s_dmg", SUM], "Shadow": ["%s", "s_dmg", SUM],
	"Frost": ["×%s", "", SUM], "Light": ["×%s", "", SUM], "Aether": ["+%s%%", "", 0],
	"q_beggar": ["+%s", "", 0], "q_lantern": ["+%s", "", SUM], "c_cradle": ["+%s", "", 0],
}
const PAUSE := 1.2         # real seconds from one sign to the next, whoever's
const SUM_PAUSE := 4.0     # from any sign to a running one's, in real seconds
const AGAIN := 8.0         # and until the same one shows again, in real seconds and in the battle's
const STALE := 4.0         # a sign that has waited this long (real seconds) for its turn doesn't come any more
const LIFE := 2.4          # real seconds one is up
const RISE := 0.2          # of them, jumping out of the list
const FADE := 0.4          # and going
const BIG := 1.9           # how big an icon of yours gets
const ICON := 22.0         # an icon's design size in the list (hud_lists.gd)

signal struck(sign: Dictionary)     # one came up (as in live)

var hud
var live: Array = []       # {side, key, text, small, icon, name, col, mine, foe, sum, uids, age, down: moved down by (pixels)}
var usec := 0              # what the last frame took
var _st = null
var _round := -1           # the round whose signs these are (-1: none yet)
var _clock := 0.0          # real seconds
var _next := 0.0           # no sign before then
var _next_sum := 0.0
var _marks: Array = []     # each side's: key -> Mark
var _named := {}           # the keys whose names have been up this battle

class Mark:                # what is known of one bonus of one side
	var shown := 0.0       # how much of this round's has been shown
	var since := -1.0      # when it began to wait for its turn (-1: it doesn't)
	var last := Vector2(-1e9, -1e9)   # when its last sign came, by the clock on the wall and the battle's

func _init() -> void:
	name = "BonusSigns"
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	visible = false
	set_anchors_preset(Control.PRESET_FULL_RECT)
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS

func step(rdt: float) -> void:
	var t0 := Time.get_ticks_usec()
	rdt = minf(rdt, 0.1)      # after a hitch a sign is still seen
	_clock += rdt
	var st: Dictionary = hud.ctl.st
	if not is_same(st, _st): _begin(st)
	if st.phase == "combat" and st.round != _round:
		_round = st.round
		for by in _marks: for m: Mark in by.values(): m.shown = 0.0; m.since = -1.0
	if live.size():
		for x in live: x.age += rdt
		if live[0].age >= LIFE: live.pop_front()
		queue_redraw()
	if st.phase == "over": live.clear()      # the ending has the screen
	else: _pick(st)
	visible = live.size() > 0
	usec = Time.get_ticks_usec() - t0

# another battle, or one taken up again: what went off before isn't shown
func _begin(st: Dictionary) -> void:
	_st = st; _round = st.round if st.phase == "combat" else -1
	live.clear(); _named.clear()
	_marks = st.sides.map(func(_s): return {})
	for s in st.sides: for k in s.big: _mark(s.idx, k).shown = s.big[k]
	queue_redraw()

func _mark(si: int, k: String) -> Mark:
	if not _marks[si].has(k): _marks[si][k] = Mark.new()
	return _marks[si][k]

# the sign whose turn it is: what happens once before the running ones, yours before the enemy's and a teammate's, and of equals the one
# that waits longest
func _pick(st: Dictionary) -> void:
	var ctl = hud.ctl
	var best := -1.0; var bs = null; var bk := ""
	var alone: bool = ctl.sundered()     # The Sundered Field: each fights an enemy of their own
	for s in st.sides:
		if s.big.is_empty() or alone and s.team == 1 and s.idx != ctl.me + 1: continue
		for k: String in s.big:
			var m := _mark(s.idx, k)
			if s.big[k] - m.shown < 0.5: continue
			if m.since < 0.0: m.since = _clock
			var sum: bool = SIGNS[k][2] == SUM
			var wait := _clock - m.since
			# the round is over: only what its end brings (Veterans) still shows
			if st.phase != "combat" and k != "Humans" or not sum and wait > STALE:
				m.shown = s.big[k]; m.since = -1.0
				continue
			if _clock < _next or sum and (_clock < _next_sum or _clock - m.last.x < AGAIN or st.time - m.last.y < AGAIN): continue
			if s.idx == ctl.me and ctl.shown_side() != s: continue      # the list is a teammate's while you read a building of theirs: yours waits
			var worth: float = (0.0 if sum else 300.0) + (200.0 if s.idx == ctl.me else (100.0 if s.team == 1 else 0.0)) + minf(wait, 99.0)
			if worth > best: best = worth; bs = s; bk = k
	if bs == null: return
	var m := _mark(bs.idx, bk)
	var n: float = bs.big[bk] - (0.0 if SIGNS[bk][2] == SUM else m.shown)
	m.last = Vector2(_clock, st.time); m.since = -1.0; m.shown = bs.big[bk]
	_next = _clock + PAUSE; _next_sum = _clock + SUM_PAUSE
	_show(bs, bk, 100 * Sim.C("veteran") if bk == "Humans" else Sim.C("dragonK") if bk == "Dragonkin" else n)

func _show(s, k: String, n: float) -> void:
	var ctl = hud.ctl
	var how: Array = SIGNS[k]
	var mine: bool = s.idx == ctl.me
	var x := {"side": s.idx, "key": k, "mine": mine, "foe": s.team == 1, "sum": how[2] == SUM, "age": 0.0, "col": colour(k), "icon": _icon(k), "small": UI.icon_tex(how[1]) if how[1] != "" else null,
		"text": how[0] % CT.whole(n) if "%s" in how[0] else how[0], "name": "", "down": 0.0, "uids": behind(s, k)}
	if mine and not _named.has(k):
		_named[k] = true
		x.name = title(k)
	_make_room(x)
	live.append(x)
	queue_redraw()
	struck.emit(x)

# the buildings behind it: all of that faction or element, or the one itself
static func behind(s, k: String) -> Array:
	var tag: bool = GD.BONUS_INFO.has(k)
	return s.placed.filter(func(b): return b.def.faction == k or Sim.elementIn(s, b.def) == k if tag else Sim.base_id(b.def) == k).map(func(b): return b.uid)

static func title(k: String) -> String:
	if GD.BONUS_INFO.has(k): return GD.BONUS_INFO[k][3].get_slice(":", 0)
	return GD.DEF[k].name

# its faction's or element's, bright enough to glow in
static func colour(k: String) -> Color:
	var c: Color = P.FCOL.get(k, P.ECOL.get(k, Color("#ffb838")))
	return Color.from_hsv(c.h, clampf(c.s, 0.55, 0.8), 1.0)

func _icon(k: String) -> Texture2D:
	if GD.BONUS_INFO.has(k): return UI.icon_tex(("f_" if P.FCOL.has(k) else "e_") + k)
	return hud.shots.get_tex(GD.DEF[k]) if hud.shots != null else null

# ---------- drawing ----------
func _px(x: Dictionary) -> float: return UI.px(ICON) * (BIG if x.mine else 1.35)

# where a sign's icon stands: beside its row, out of the list, where it covers nothing; under the list when it has no row there; at the
# teammate's button; under the enemy tower's plate and its gold. Vector2.INF: nowhere now
func place(x: Dictionary) -> Vector2:
	var px := _px(x)
	if x.foe:
		var r: Rect2 = hud.tower_foe.get_global_rect(); var g: Rect2 = hud.gold_panel.get_global_rect()
		var over: Rect2 = g if g.position.y > r.end.y and g.position.x < r.end.x else r     # a narrow screen: the gold is there
		var low := over.end.y
		if hud.foe_gold.visible: low = maxf(low, hud.foe_gold.get_global_rect().end.y)     # its gold and income come first
		return Vector2(r.position.x + UI.px(34), low + UI.px(8) + px / 2.0 + x.down)
	if x.mine:
		var row: Control = hud.bonuses.icon_of(x.key)
		var l: Rect2 = hud.bonuses.get_global_rect() if hud.bonuses.visible else hud.quit_btn.get_global_rect()
		if row == null: return Vector2(l.position.x + UI.px(6) + px / 2.0, l.end.y + UI.px(10) + px / 2.0 + x.down)
		return Vector2(l.end.x + UI.px(8) + px / 2.0, maxf(row.get_global_rect().get_center().y, hud.tower_you.get_global_rect().end.y + px / 2.0) + x.down)
	var b := hud.partners.find_child("Partner%d" % (x.side / 2), true, false) as Control
	if b == null or not b.is_visible_in_tree(): return Vector2.INF
	var q := b.get_global_rect()
	if hud.ctl.players() == 2: return Vector2(q.position.x - UI.px(8) - px / 2.0, q.get_center().y + x.down)     # the number goes before it
	return Vector2(q.position.x + px / 2.0, q.end.y + UI.px(6) + px / 2.0 + x.down)

# below those still up in the same place
func _make_room(x: Dictionary) -> void:
	for o in live:
		if o.foe != x.foe or not x.foe and o.side != x.side: continue
		var d := place(x) - place(o)
		if absf(d.x) < _px(x) and absf(d.y) < _px(x): x.down += _px(x) - d.y

func _draw() -> void:
	if hud == null: return
	for x in live:
		var at := place(x)
		if at != Vector2.INF: _paint(x, at)

func _paint(x: Dictionary, at: Vector2) -> void:
	var a := clampf((LIFE - x.age) / FADE, 0.0, 1.0)
	var up := 1.0       # how far the jump has come
	var pop := 1.0      # and how big the icon is on the way
	if hud.calm: a = minf(a, clampf(x.age / 0.25, 0.0, 1.0))
	else:
		up = clampf(x.age / RISE, 0.0, 1.0)
		pop = up * 1.25 if up < 1.0 else 1.0 + 0.25 * maxf(0.0, 1.0 - (x.age - RISE) / 0.18)
	var loud: bool = x.mine
	var font := UI.font("bold")
	var fs := UI.fs(32.0 if loud else 22.0, "bold")
	var gap := float(UI.px(5))
	var half := _px(x) / 2.0
	var px := half * 2.0 * pop
	var c := at
	var row: Control = hud.bonuses.icon_of(x.key) if loud and up < 1.0 else null
	if row != null:     # out of its row
		c = row.get_global_rect().get_center().lerp(at, up) - Vector2(0, sin(up * PI) * half)
		px = lerpf(UI.px(ICON), half * 2.0, up)
	if x.icon == null: x.icon = _icon(x.key)      # a building's picture may still be on its way
	if x.icon != null and px > 1.0:
		if loud and not hud.calm: draw_circle(c, px * 0.68, Color(x.col, 0.5 * a), true, -1.0, true)
		var src: Rect2 = x.icon.get_meta("used", Rect2(Vector2.ZERO, x.icon.get_size()))
		if x.icon.has_meta("used"):     # a building's picture: whole, on dark ground, and a little bigger than an icon
			draw_circle(c, px * 0.56, Color(0.07, 0.05, 0.08, 0.9 * a), true, -1.0, true)
			px *= 1.1
		var sz := src.size * px / maxf(src.size.x, src.size.y)
		draw_texture_rect_region(x.icon, Rect2(c - sz / 2.0, sz), src, Color(1, 1, 1, a))
	if up < 1.0: return
	# the number, and the name the first time
	var w := font.get_string_size(x.text, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
	var small := fs * 0.8 if x.small != null else 0.0
	var left := c.x + half + gap
	if not loud and not x.foe and hud.ctl.players() == 2: left = c.x - half - gap - w - (small + gap if small > 0.0 else 0.0)
	if small > 0.0:
		draw_texture_rect(x.small, Rect2(left, at.y - small / 2.0, small, small), false, Color(1, 1, 1, a))
		left += small + gap
	_write(x.text, Vector2(left, at.y), font, fs, Color("#ff9d86") if x.foe else Color("#ffe39a") if loud else Color("#e9dfc8"), a)
	if x.name != "": _write(x.name, Vector2(left + w + UI.px(10), at.y), font, UI.fs(20.0, "bold"), Color(P.TEXT), a)

func _write(t: String, at: Vector2, f: Font, fs: int, col: Color, a: float) -> void:
	at.y += (f.get_ascent(fs) - f.get_descent(fs)) / 2.0
	draw_string_outline(f, at.round(), t, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, maxi(4, roundi(fs * 0.28)), Color(0.07, 0.05, 0.06, 0.95 * a))
	draw_string(f, at.round(), t, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, Color(col, a))
