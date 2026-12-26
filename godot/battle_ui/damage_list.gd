# A fight at a glance (Evan, 2026-12-25: "Army bar and damage", picked from three versions after "the bars at the bottom during combat
# ... are also still super confusing"). It fills the console's middle in a fight while no unit is selected and answers two questions:
#   Army health         who is winning: the life left in the units on the lane, yours in blue against theirs in red
#   Damage this round   who is doing the work: each side's top three units, with face, name and number. A cross once all of them are dead
# The numbers are this round's (Building.round_counts() in godot/sim/sim.gd). Copies of a building share a row. Auras and towers have no
# row here: the report has them. An enemy unit shows once you have met it. In co-op the bar is both teams', your rows are your own units
# and theirs are the enemy team's; on The Sundered Field, where you fight alone, all of it is your own strip's.
# While building, the Last round button (N) opens the same list for the round before (Evan, 2026-12-26: "When in build mode, I want to be
# able to see the stats from the round before"), a narrow one at the left, clear of the base, that stays until it is closed
# (build_box.gd): yours on top, theirs under them, everyone while there is room. Both towers are in that one, and your auras (with a +).
#
# The rows are put in order at most once a second, so they don't jump about. Everything is drawn here in one go; a row's own node only
# takes the mouse and the focus, for its building and what it did in the whole battle.
extends Control

const UI := preload("res://godot/battle_ui/ui_skin.gd")
const P := preload("res://godot/ui/theme/palette.gd")
const Icons := preload("res://godot/ui/core/icons.gd")
const Sim := preload("res://godot/sim/sim.gd")
const Face := preload("res://godot/battle_ui/face.gd")

signal tip_wanted(row: Control, text: String)
signal tip_over(row: Control)

const TOP := 3             # rows a side in a fight
const LAST := 8            # rows a side of the last round, at most
const LAST_W := 236.0      # and their list's width
const SORT_EVERY := 1000   # ms

var ctl
var shots                  # model_shots.gd
var last := false          # the last round, while building
var pad := false
var rows := [[], []]       # yours, theirs: [{key, name, n, def, icon, dmg, all: [dealt, taken, healed, kills], gone, plus, mine}]
var army := [0.0, 0.0]     # the life left on the lane, yours and theirs
var _all := [[], []]       # the last round's rows before fit() cuts them
var _order := [{}, {}]     # key -> its place
var _sorted := -SORT_EVERY
var _whose := -1           # whose buildings are on the left: ctl.look, a partner's while you look at their base
var _out := {}             # the buildings whose units have been on the lane this round
var _round := -1
var _hits: Array = []      # the rows' own nodes
var _over: Control         # the row pointed at
var _share := -1.0         # where the bar is split just now: it slides to where it belongs

static func make() -> Control:
	var l = load("res://godot/battle_ui/damage_list.gd").new()
	l.name = "DamageList"
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return l

func _ready() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	resized.connect(func(): _place(); queue_redraw())
	visibility_changed.connect(func(): if not is_visible_in_tree() and _over: tip_over.emit(_over); _over = null)

func _process(dt: float) -> void:
	if last or not is_visible_in_tree(): return
	var to := share()
	if is_equal_approx(_share, to): return
	_share = to if _share < 0.0 else move_toward(_share, to, maxf(0.02, absf(to - _share)) * dt * 6.0)
	queue_redraw()

func title() -> String:
	return "Damage last round" if last else "Damage this round"

# your part of all the life on the lane
func share() -> float:
	var all: float = army[0] + army[1]
	return 0.5 if all <= 0.0 else army[0] / all

# the pictures a fight can show, made while building, when a hitch costs nothing
func prepare(c, sh) -> void:
	if sh == null: return
	shots = sh
	for s in c.st.sides:   # everyone's: a partner's for a look at their base
		for d in s.loadout + Sim.owned(s).map(func(b): return b.def): Face.picture(sh, d, s.team)

func refresh(c, sh, pad_mode: bool, last_round := false) -> void:
	ctl = c; shots = sh; pad = pad_mode; last = last_round
	if last and shots != null and not shots.ready_one.is_connected(_on_shot): shots.ready_one.connect(_on_shot)   # a fight is drawn again all the time
	if ctl != null and _whose != ctl.look: _whose = ctl.look; _sorted = -SORT_EVERY
	if ctl == null or ctl.st.is_empty(): return
	if _round != int(ctl.st.round): _round = int(ctl.st.round); _out.clear(); _share = -1.0
	var living := {}
	if not last:
		army = [0.0, 0.0]
		var strip := _alone()
		for u in ctl.st.units:
			if u.dead: continue
			living[u.owner * 100000 + u.src] = true
			_out[u.owner * 100000 + u.src] = true
			if not strip or u.owner in [ctl.me, ctl.me + 1]: army[u.side] += maxf(0.0, u.hp)
	rows = [_rows_of(0, living), _rows_of(1, living)]
	var now := Time.get_ticks_msec()
	var again := now - _sorted >= SORT_EVERY or last
	if again: _sorted = now
	for i in 2:
		var o: Dictionary = _order[i]
		if again:
			rows[i].sort_custom(func(a, b): return a.dmg > b.dmg if a.dmg != b.dmg else a.at < b.at)
			o.clear()
			for r in rows[i]: o[r.key] = o.size()
		else:   # a new row waits at the end for the next sorting
			for r in rows[i]:
				if not o.has(r.key): o[r.key] = o.size()
			rows[i].sort_custom(func(a, b): return o[a.key] < o[b.key])
	if last: _all = rows; return   # fit() goes on
	for i in 2: rows[i] = rows[i].slice(0, TOP)
	_done()

# the last round's rows in this much height: each side its best, the building selected always
func fit(room: float) -> void:
	var most := clampi(int((room - _title_h() - _gap()) / _line_h()), 4, LAST * 2)
	var n := _all.map(func(a): return mini(a.size(), LAST))
	n[0] = mini(n[0], maxi(most - n[1], ceili(most / 2.0)))
	n[1] = mini(n[1], most - n[0])
	rows = [_all[0].slice(0, n[0]), _all[1].slice(0, n[1])]
	var mine: Array = _all[0].filter(func(r): return r.mine)
	if mine.size() and n[0] and not rows[0].has(mine[0]): rows[0][-1] = mine[0]
	custom_minimum_size.y = height()
	_done()

func _done() -> void:
	_place()
	if not last and _over and is_instance_valid(_over) and _over.visible: tip_wanted.emit(_over, _tip(_over.get_meta("row")))
	queue_redraw()

func _on_shot(_id: String) -> void: queue_redraw()

# is there a last round to show?
static func has_last(c) -> bool:
	return c.is_build() and c.st.round > 1 and c.fought.any(func(a): return a.any(func(b): return b.round_counts()[0] > 0.0))

# what one of your buildings did in it, for its chip; "" for one that wasn't there
func about(c, b) -> String:
	if b == null or not has_last(c) or not c.fought[c.me].has(b): return ""
	ctl = c; last = true
	var r := _row(c.side(), b, 0)
	_add(r, b)
	return _tip(r)

# The Sundered Field: each player has a strip and an enemy of their own
func _alone() -> bool:
	return ctl.players() > 1 and int(ctl.st.get("strips", 0)) > 1

func _rows_of(i: int, living: Dictionary) -> Array:
	var by := {}
	for s in [ctl.side() if last else ctl.shown_side()] if i == 0 else ([ctl.foe()] if _alone() else ctl.st.sides.filter(func(x): return x.team == 1)):
		for b in (Sim.owned(s) if not last else ctl.fought[s.idx]):
			var aura: bool = b.def.kind == "aura"
			if aura and (not last or i == 1): continue
			var id: int = s.idx * 100000 + b.uid
			var c: Array = b.round_counts()
			var met: bool = c[0] > 0.0 or c[1] > 0.0 or (_out.has(id) if not last else s.spawnLog.has(Sim.madeAs(s, b).unit.name) if not aura else true)
			if i == 1 and not met: continue   # none of its units met this round
			var key: String = b.def.name
			if not by.has(key): by[key] = _row(s, b, by.size())
			_add(by[key], b)
			if last or living.has(id) or not met: by[key].gone = false
			if last and i == 0 and b.uid == ctl.sel_uid and not ctl.looking(): by[key].mine = true
		_extra(by, "tamed%d" % s.idx, "Tamed", s.tameCount, Icons.faction("Beastkin", 96))
	var first = ctl.st.sides[i]    # the tower and the last boss belong to each team's first side
	if last: _extra(by, "tower", "Enemy tower" if i == 1 else ("Your tower" if ctl.players() == 1 else "Your team's tower"), first.towerCount)
	if i == 1:
		var who = ctl.st.get("lord") if ctl.st.get("lord") != null else ctl.st.get("headsman")
		if who != null:
			_extra(by, "boss", who.name, first.champCount, Icons.badge("boss", 96) if who.lord else Icons.dare("headsman", 96))
			if by.has("boss"): by.boss.gone = who.dead and not last
	return by.values()

func _row(s, b, at: int) -> Dictionary:
	var aura: bool = b.def.kind == "aura"
	var as_made: Dictionary = b.def if aura else Sim.madeAs(s, b)
	return {"key": b.def.name, "name": b.def.name if aura else str(as_made.unit.name), "n": 0, "def": b.def, "look": as_made, "icon": null, "dmg": 0.0, "now": [0.0, 0.0, 0.0, 0], "all": [0.0, 0.0, 0.0, 0], "gone": true, "plus": aura, "mine": false, "at": at}

func _add(r: Dictionary, b) -> void:
	var a: Array = b.counts(); var c: Array = b.round_counts()
	r.n += 1
	r.dmg += c[0]
	for k in 4: r.all[k] += a[k]; r.now[k] += c[k]

# a row that isn't a building's, once it has done something
func _extra(by: Dictionary, key: String, title_: String, count, icon: Texture2D = null) -> void:
	if count.round_counts()[0] <= 0.0: return
	by[key] = {"key": key, "name": title_, "n": 0, "def": null, "icon": icon, "dmg": 0.0, "now": [0.0, 0.0, 0.0, 0], "all": [0.0, 0.0, 0.0, 0], "gone": false, "plus": false, "mine": false, "at": by.size()}
	_add(by[key], count)

# ---------- where things go ----------
func _name_px() -> int: return UI.fs(14.5 if last else 17.0, "bold")
func _title_px() -> int: return UI.fs(14.0 if last else 16.0, "bold")
func _title_h() -> float: return UI.font("bold").get_height(_title_px()) + UI.px(1)
func _bar_h() -> float: return float(UI.px(18))
func _line_h() -> float: return maxf(UI.px(23.0 if last else 39.0), UI.font("bold").get_height(_name_px()) + UI.px(3))

# over the rows: the title, and in a fight the army bar over that
func _head() -> float:
	return _title_h() if last else _title_h() * 2.0 + _bar_h() + UI.px(17)

func _gap() -> float: return float(UI.px(11)) if _all[0].size() and _all[1].size() else 0.0   # between your last round's rows and theirs

func height() -> float:
	return _head() + (TOP * _line_h() if not last else (rows[0].size() + rows[1].size()) * _line_h() + _gap())

func _row_rect(i: int, k: int) -> Rect2:
	if last: return Rect2(0, _head() + (k + i * rows[0].size()) * _line_h() + i * _gap(), size.x, _line_h())
	var h := (size.y - _head()) / TOP
	var gap := UI.px(30)
	var w := (size.x - gap) / 2.0
	return Rect2(i * (w + gap), _head() + k * h, w, h)

func _place() -> void:
	var n := 0
	for i in 2:
		for k in rows[i].size():
			if n == _hits.size(): _new_hit()
			var h: Control = _hits[n]; n += 1
			var r := _row_rect(i, k)
			h.position = r.position; h.size = r.size
			h.set_meta("row", rows[i][k])
			h.visible = true
			h.focus_mode = Control.FOCUS_ALL if pad else Control.FOCUS_NONE
	for k in range(n, _hits.size()): _hits[k].visible = false

func _new_hit() -> void:
	var h := Control.new(); h.name = "Row%d" % _hits.size()
	h.mouse_filter = Control.MOUSE_FILTER_PASS
	h.mouse_entered.connect(func(): _over = h; tip_wanted.emit(h, _tip(h.get_meta("row"))))
	h.mouse_exited.connect(func(): _leave(h))
	h.focus_entered.connect(func(): _over = h; h.queue_redraw(); tip_wanted.emit(h, _tip(h.get_meta("row"))))
	h.focus_exited.connect(func(): h.queue_redraw(); _leave(h))
	h.draw.connect(func(): if h.has_focus(): h.draw_rect(Rect2(Vector2.ZERO, h.size), Color(P.GOLD_LIGHT), false, 2.0))
	add_child(h); _hits.append(h)

func _leave(h: Control) -> void:
	if _over == h: _over = null
	tip_over.emit(h)

# a row's unit, its building and what it did in the whole battle, after what it did in the last round where that is what it's about
func _tip(r: Dictionary) -> String:
	var from: String = (r.name if r.def == null else str(r.def.name)) + (" ×%d" % r.n if r.n > 1 else "")
	var t := "[b][color=#f0cf85]%s[/color][/b]" % from if r.def == null or r.plus else "[b][color=#f0cf85]%s[/color][/b]   [color=#b8ad99]%s[/color]" % [r.name, from]
	if last: t += _did("Last round", r.now, r.plus)
	return t + _did("Whole battle", r.all, r.plus)

func _did(when: String, c: Array, plus: bool) -> String:
	var t := "\n[color=#b8ad99]%s[/color]   %s %s" % [when, UI.img("s_dmg", 16), ("+" if plus else "") + ctl.fmt(c[0])]
	if not plus:
		t += "   %s %s" % [UI.img("s_guard", 16), ctl.fmt(c[1])]
		if c[2] >= 0.5: t += "   %s %s" % [UI.img("s_hp", 16), ctl.fmt(c[2])]
		t += "   Kills %s" % ctl.fmt(c[3])
	return t

# ---------- drawing ----------
func _draw() -> void:
	if ctl == null: return
	var y := 0.0
	if not last:
		_text("Army health", Rect2(0, 0, size.x, _title_h()), _title_px(), Color("#f0cf85"), HORIZONTAL_ALIGNMENT_CENTER)
		for i in 2: _text(ctl.fmt(ceilf(army[i])), Rect2(0, 0, size.x, _title_h()), _name_px(), Color.WHITE, [HORIZONTAL_ALIGNMENT_LEFT, HORIZONTAL_ALIGNMENT_RIGHT][i])
		_army_bar(Rect2(UI.px(2), _title_h() + UI.px(5), size.x - UI.px(4), _bar_h()))
		y = _title_h() + _bar_h() + UI.px(14)
		draw_rect(Rect2(size.x / 2.0 - UI.px(1), _head() + UI.px(2), UI.px(2), size.y - _head() - UI.px(4)), Color("#8a5f2a", 0.8))
	_text(title(), Rect2(0, y, size.x, _title_h()), _title_px(), Color("#f0cf85"), HORIZONTAL_ALIGNMENT_CENTER)
	if last and _gap() > 0.0: draw_rect(Rect2(0, _row_rect(1, 0).position.y - _gap() / 2.0 - UI.px(1), size.x, UI.px(2)), Color("#8a5f2a", 0.8))
	for i in 2:
		for k in rows[i].size(): _draw_row(rows[i][k], _row_rect(i, k), i)

func _text(t: String, r: Rect2, fs: int, col: Color, al: int) -> void:
	var f := UI.font("bold")
	var at := Vector2(r.position.x, r.position.y + (r.size.y + f.get_ascent(fs) - f.get_descent(fs)) / 2.0)
	draw_string_outline(f, at, t, al, r.size.x, fs, UI.px(4), Color(0.05, 0.03, 0.05, 0.9 * col.a))
	draw_string(f, at, t, al, r.size.x, fs, col)

func _army_bar(r: Rect2) -> void:
	draw_rect(r.grow(3), Color("#0d0a10")); draw_rect(r.grow(2), Color("#b98a3a")); draw_rect(r, Color("#241d2c"))
	if army[0] + army[1] <= 0.0: return
	var k := share() if _share < 0.0 else _share
	var x := r.size.x * (clampf(k, 0.02, 0.98) if army[0] > 0.0 and army[1] > 0.0 else k)   # a last unit still shows
	for q in [[r.position.x, x, UI.side_col(0)], [r.position.x + x, r.size.x - x, UI.side_col(1)]]:
		if q[1] <= 0.0: continue
		draw_rect(Rect2(q[0], r.position.y, q[1], r.size.y), q[2].darkened(0.1))
		draw_rect(Rect2(q[0], r.position.y, q[1], r.size.y * 0.45), q[2].lightened(0.18))
	draw_rect(Rect2(r.get_center().x - 1, r.position.y, 2, r.size.y), Color(0, 0, 0, 0.45))   # even
	draw_rect(Rect2(r.position.x + x - UI.px(2), r.position.y - UI.px(4), UI.px(4), r.size.y + UI.px(8)), Color("#fff4d0"))

func _draw_row(r: Dictionary, at: Rect2, side: int) -> void:
	if r.mine:
		draw_rect(at.grow_individual(-1, 0, 0, -1), Color("#f0cf85", 0.14))
		draw_rect(at.grow_individual(-1, 0, 0, -1), Color("#f0cf85"), false, maxf(1.0, UI.px(2)))
	var px := minf(at.size.y - UI.px(3), UI.px(40))
	var box := Rect2(at.position + Vector2(UI.px(3), (at.size.y - px) / 2.0), Vector2(px, px))
	if r.key == "tower" and r.def == null: _tower(box, UI.side_col(side))
	else: Face.paint(self, box, r.icon if r.def == null else Face.picture(shots, r.get("look", r.def), side), UI.side_col(side), r.gone, r.def == null or r.plus)
	var fs := _name_px()
	var f := UI.font("bold")
	var t: String = ("+" if r.plus and r.dmg > 0.0 else "") + ctl.fmt(r.dmg)
	var num := f.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
	var room := Rect2(box.end.x + UI.px(9), at.position.y, at.end.x - box.end.x - UI.px(13), at.size.y)
	_text(t, room, fs, Color("#fff4d0") if r.dmg > 0.0 else Color("#b8ad99"), HORIZONTAL_ALIGNMENT_RIGHT)
	room.size.x -= num + UI.px(8)
	var small := fs   # a long name goes smaller, and then loses its end
	while small > UI.fs(9.0, "bold") and f.get_string_size(r.name, HORIZONTAL_ALIGNMENT_LEFT, -1, small).x > room.size.x: small -= 1
	_text(_cut(r.name, f, small, room.size.x), room, small, P.TEXT if not r.gone else Color("#a79fae"), HORIZONTAL_ALIGNMENT_LEFT)

static func _cut(t: String, f: Font, fs: int, room: float) -> String:
	if f.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x <= room: return t
	while t.length() > 1 and f.get_string_size(t + "…", HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x > room: t = t.left(-1)
	return t.strip_edges() + "…"

# a tower in its team's colour, as on the crests by its life
func _tower(b: Rect2, col: Color) -> void:
	var h := b.size.y; var w := h * 0.62
	var x := b.get_center().x - w / 2.0; var y := b.position.y + h * 0.06
	for g in [2.0, 0.0]:
		var c := Color("#0d0a10") if g > 0.0 else col.lightened(0.2)
		draw_rect(Rect2(x + w * 0.14, y + h * 0.26, w * 0.72, h * 0.62).grow(g), c)
		for i in 3: draw_rect(Rect2(x + i * w * 0.375, y, w * 0.25, h * 0.3).grow(g), c)
		draw_rect(Rect2(x, y + h * 0.18, w, h * 0.12).grow(g), c)
	draw_rect(Rect2(x + w * 0.38, y + h * 0.56, w * 0.24, h * 0.32), Color("#0d0a10"))
	draw_rect(Rect2(x, y + h * 0.3, w, maxf(1.0, h * 0.05)), Color("#f5ead0"))
