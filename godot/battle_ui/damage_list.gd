# A fight at a glance (Evan, 2026-12-25: "Army bar and damage", picked from three versions after "the bars at the bottom during combat
# ... are also still super confusing"). It fills the console's middle in a fight while no unit is selected and answers two questions:
#   Army health         who is winning: the life left in the units on the lane, yours in blue against theirs in red
#   Damage this round   who is doing the work: each side's top three units, with face, name and number. A cross once all of them are dead
# The numbers are this round's (Building.round_counts() in godot/sim/sim.gd). Copies of a building share a row. Auras and towers have no
# row here: the report has them. What a bonus did by itself has one, by its name (Rising Tide, Thunderhead), and a sold building keeps its own
# while its units fight on. An enemy unit shows once you have met it.
# In co-op (Evan, 2026-12-28: "In coop battles, I want to see the combat stats of my allies units too. Maybe color code them too") every player has a
# column under their name, in their colour (player_colors.gd), yours first, then the enemy team's, each with what it adds up to; where the
# columns are narrow the faces do without names. Your team's part of the bar is split into the players' colours. A giant who woke for the team
# is nobody's own: his row stands among yours in the team's blue, out of your total, and so does his part of the bar. On The Sundered Field, where
# you fight alone, the bar and the enemy are your own strip's.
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
const Widgets := preload("res://godot/battle_ui/hud_widgets.gd")
const Coop := preload("res://godot/run/coop.gd")
const Result := preload("res://godot/battle_ui/battle_result.gd")
const P_FIRST := Coop.Players.FIRST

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
var sides := [0, 1]        # whose each group of rows is (player_colors.gd): yours, in co-op your teammates', and the enemy's last
var rows := [[], []]       # one list for each: [{key, name, n, def, icon, dmg, all: [dealt, taken, healed, kills], gone, plus, mine}]
var totals := [0.0, 0.0]   # the damage of each, all of its rows together
var army := [0.0, 0.0]     # the life left on the lane, yours and theirs
var parts := []            # co-op: how much of yours is whose: [[life, colour]]
var _all := [[], []]       # the last round's rows before fit() cuts them
var _order := [{}, {}]     # key -> its place
var _sorted := -SORT_EVERY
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
	_share = Widgets.ArmyBar.ease_to(_share, to, dt)
	queue_redraw()

func title() -> String:
	return "Damage last round" if last else "Damage this round"

# your part of all the life on the lane
func share() -> float:
	return Widgets.ArmyBar.part(army)

# the pictures a fight can show, made while building, when a hitch costs nothing
func prepare(c, sh) -> void:
	if sh == null: return
	shots = sh
	for s in c.st.sides:   # everyone's: a partner's for a look at their base
		for d in s.loadout + Sim.owned(s).map(func(b): return b.def): Face.picture(sh, d, c.whose(s))

func refresh(c, sh, pad_mode: bool, last_round := false) -> void:
	ctl = c; shots = sh; pad = pad_mode; last = last_round
	if last and shots != null and not shots.ready_one.is_connected(_on_shot): shots.ready_one.connect(_on_shot)   # a fight is drawn again all the time
	if ctl == null or ctl.st.is_empty(): return
	if _round != int(ctl.st.round): _round = int(ctl.st.round); _out.clear(); _share = -1.0
	var living := {}
	if not last:
		army = [0.0, 0.0]
		var by := {}
		var strip := _alone()
		for u in ctl.st.units:
			if u.dead: continue
			living[u.owner * 100000 + u.src] = true
			_out[u.owner * 100000 + u.src] = true
			if not strip or u.owner in [ctl.me, ctl.me + 1]: army[u.side] += maxf(0.0, u.hp); if u.side == 0: by[-1 if u.giant else u.owner] = by.get(-1 if u.giant else u.owner, 0.0) + maxf(0.0, u.hp)
		parts = _team().map(func(s): return [by.get(s.idx, 0.0), UI.side_col(ctl.whose(s))]) + ([[by[-1], UI.side_col(0)]] if by.has(-1) else []) if ctl.players() > 1 else []
	var team := _team()
	sides = team.map(func(s): return ctl.whose(s)) + [1]
	rows = team.map(func(s): return _rows_of([s], living)) + [_rows_of([ctl.foe()] if _alone() else ctl.st.sides.filter(func(x): return x.team == 1), living)]
	totals = rows.map(func(q): return q.reduce(func(t, r): return t + (r.dmg if not r.get("team", false) else 0.0), 0.0))
	while _order.size() < rows.size(): _order.append({})
	var now := Time.get_ticks_msec()
	var again := now - _sorted >= SORT_EVERY or last
	if again: _sorted = now
	for i in rows.size():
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
	for i in rows.size(): rows[i] = rows[i].slice(0, TOP)
	_done()

# the last round's rows in this much height: each side its best, the building selected always
func fit(room: float) -> void:
	var most := clampi(int((room - _title_h() - _gap() * (_all.size() - 1)) / _line_h()), maxi(4, _all.size()), LAST * 2)
	var n := _all.map(func(a): return mini(a.size(), LAST))
	if n.size() == 2:
		n[0] = mini(n[0], maxi(most - n[1], ceili(most / 2.0)))
		n[1] = mini(n[1], most - n[0])
	else:   # co-op: a row each in turn, as long as there is room
		var want := n; n = n.map(func(_x): return 0)
		while most > 0 and n != want:
			for i in n.size(): if n[i] < want[i] and most > 0: n[i] += 1; most -= 1
	rows = range(n.size()).map(func(i): return _all[i].slice(0, n[i]))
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

# The Sundered Field: each player has a strip and an enemy of their own (Split Lane has strips too, but there both teams fight as one)
func _alone() -> bool:
	return ctl.sundered()

# the players' sides, yours first
func _team() -> Array:
	return [ctl.side()] + ctl.st.sides.filter(func(s): return s.team == 0 and s != ctl.side())

func _rows_of(of: Array, living: Dictionary) -> Array:
	var by := {}
	var i: int = of[0].team; var own: bool = of[0] == ctl.side()
	for s in of:
		var copies := {}
		for b in (Sim.owned(s) + s.sold if not last else ctl.fought[s.idx]):
			var aura: bool = b.def.kind == "aura"
			if aura and (not last or i == 1): continue
			var id: int = s.idx * 100000 + b.uid
			var c: Array = b.round_counts()
			var met: bool = c[0] > 0.0 or c[1] > 0.0 or not s.sold.has(b) and (_out.has(id) if not last else s.spawnLog.has(Sim.madeAs(s, b).unit.name) if not aura else true)
			if not met and (i == 1 or s.sold.has(b)): continue   # none of its units met this round
			var key: String = b.def.name
			if not by.has(key): by[key] = _row(s, b, by.size())
			_add(by[key], b)
			if s.sold.has(b) and copies.has(b.def.id): by[key].n -= 1   # sold and placed again: the same copy
			copies[b.def.id] = true
			if last or living.has(id) or not met: by[key].gone = false
			if last and own and b.uid == ctl.sel_uid and not ctl.looking(): by[key].mine = true
		_extra(by, "tamed%d" % s.idx, "Tamed", s.tameCount, Icons.faction("Beastkin", 96))
		for tag in s.tagCount: _extra(by, tag, Result.bonus_name(tag), s.tagCount[tag], Result.bonus_icon(tag))
		_extra(by, "rest", "Bonuses", s.restCount, UI.icon_tex("k_aura"))
	var first = ctl.st.sides[i]    # the tower and the last boss belong to each team's first side
	if last and (own or i == 1): _extra(by, "tower", "Enemy tower" if i == 1 else ("Your tower" if ctl.players() == 1 else "Your team's tower"), first.towerCount)
	if ctl.st.has("giant") and ctl.st.giant.joined.size() and ctl.st.giant.joined[-1][0] == i and (own or i == 1):   # who had him last: he may sleep again by now
		_extra(by, "giant", Sim.GD.SUMMONS.giant.name, first.giantCount, Icons.twist("giant", 96))
		if by.has("giant"): by.giant.gone = (ctl.st.giant.unit == null or ctl.st.giant.unit.dead) and not last; by.giant["team"] = i == 0 and ctl.players() > 1
	if i == 1:
		var who = ctl.st.get("lord") if ctl.st.get("lord") != null else ctl.st.get("headsman")
		if who != null:
			_extra(by, "boss", who.name, first.champCount, Icons.badge("boss", 96) if who.lord else Icons.dare("headsman", 96))
			if by.has("boss"): by.boss.gone = who.dead and not last
	return by.values()

func _row(s, b, at: int) -> Dictionary:
	var aura: bool = b.def.kind == "aura"
	var as_made: Dictionary = b.def if aura else Sim.madeAs(s, b)
	return {"key": b.def.name, "name": b.def.name if aura else str(as_made.unit.name), "n": 0, "def": b.def, "look": as_made, "icon": null, "dmg": 0.0, "now": [0.0, 0.0, 0.0, 0], "all": [0.0, 0.0, 0.0, 0], "gone": true, "plus": aura, "mine": false, "at": at, "whose": ctl.whose(s)}

func _add(r: Dictionary, b) -> void:
	var a: Array = b.counts(); var c: Array = b.round_counts()
	r.n += 1
	r.dmg += c[0]
	for k in 4: r.all[k] += a[k]; r.now[k] += c[k]

# a row that isn't a building's, once it has done something
func _extra(by: Dictionary, key: String, title_: String, count, icon: Texture2D = null) -> void:
	if count.round_counts()[0] <= 0.0: return
	if not by.has(key): by[key] = {"key": key, "name": title_, "n": 0, "def": null, "icon": icon, "dmg": 0.0, "now": [0.0, 0.0, 0.0, 0], "all": [0.0, 0.0, 0.0, 0], "gone": false, "plus": false, "mine": false, "at": by.size(), "whose": -1}
	_add(by[key], count)

# ---------- where things go ----------
func _name_px() -> int: return UI.fs(14.5 if last else 17.0, "bold")
func _title_px() -> int: return UI.fs(14.0 if last else 16.0, "bold")
func _title_h() -> float: return UI.font("bold").get_height(_title_px()) + UI.px(1)
func _bar_h() -> float: return float(UI.px(18))
func _line_h() -> float: return maxf(UI.px(23.0 if last else 39.0), UI.font("bold").get_height(_name_px()) + UI.px(3))

# over the rows: the title, and in a fight the army bar over that
func _head() -> float:
	return _title_h() if last else _title_h() * (3.0 if _shared() else 2.0) + _bar_h() + UI.px(17)

# co-op: more than your rows and theirs
func _shared() -> bool: return sides.size() > 2

func _gap() -> float: return float(UI.px(11 if not _shared() else 7)) if _all.all(func(a): return a.size() > 0) or _shared() else 0.0   # between your last round's rows and theirs

func height() -> float:
	return _head() + (TOP * _line_h() if not last else rows.reduce(func(n, q): return n + q.size(), 0) * _line_h() + _gap() * (rows.size() - 1))

func _row_rect(i: int, k: int) -> Rect2:
	if last: return Rect2(0, _head() + (k + rows.slice(0, i).reduce(func(n, q): return n + q.size(), 0)) * _line_h() + i * _gap(), size.x, _line_h())
	var h := (size.y - _head()) / TOP
	var c := _column(i)
	return Rect2(c.x, _head() + k * h, c.y, h)

# where a group's column stands in a fight, and how wide it is
func _column(i: int) -> Vector2:
	var gap := UI.px(30 if not _shared() else 22)
	var w := (size.x - gap * (sides.size() - 1)) / sides.size()
	return Vector2(i * (w + gap), w)

# whether the rows have room for their units' names
func _named() -> bool:
	return last or not _shared() or _column(0).y >= minf(_line_h() - UI.px(3), UI.px(40)) + UI.font("bold").get_string_size("99,999", HORIZONTAL_ALIGNMENT_LEFT, -1, _name_px()).x + UI.px(21 + 96)

func _place() -> void:
	var n := 0
	for i in rows.size():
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
	if _shared() and r.whose >= P_FIRST and r.whose != ctl.whose(ctl.side()):
		t = "[b][color=%s]%s[/color][/b]\n" % [Coop.text_hex(r.whose - P_FIRST), ctl.partner_name(r.whose - P_FIRST).replace("[", "[lb]")] + t
	if r.get("team", false): t = t.replace("[/color][/b]", "[/color][/b]   [color=#b8ad99]Your team's[/color]")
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
		Widgets.ArmyBar.paint(self, Rect2(UI.px(2), _title_h() + UI.px(5), size.x - UI.px(4), _bar_h()), army, share() if _share < 0.0 else _share, UI.px(4), parts)
		y = _title_h() + _bar_h() + UI.px(14)
		var top := _head() - (_title_h() if _shared() else 0.0)
		for i in range(1, sides.size()):
			var c := _column(i)
			draw_rect(Rect2(c.x - (c.x - _column(i - 1).x - c.y) / 2.0 - UI.px(1), top + UI.px(2), UI.px(2), size.y - top - UI.px(4)), Color("#8a5f2a", 0.8))
		if _shared():
			for i in sides.size(): _heading(i, top)
	_text(title(), Rect2(0, y, size.x, _title_h()), _title_px(), Color("#f0cf85"), HORIZONTAL_ALIGNMENT_CENTER)
	if last and _gap() > 0.0:
		for i in range(1, rows.size()): draw_rect(Rect2(0, _row_rect(i, 0).position.y - _gap() / 2.0 - UI.px(1), size.x, UI.px(2)), Color("#8a5f2a", 0.8))
	for i in rows.size():
		for k in rows[i].size(): _draw_row(rows[i][k], _row_rect(i, k), sides[i])

# co-op, in a fight: whose column it is, in their colour, and all its damage
func _heading(i: int, y: float) -> void:
	var c := _column(i); var fs := _name_px(); var f := UI.font("bold")
	var p: int = sides[i] - P_FIRST
	var col: Color = Coop.text(p) if p >= 0 else UI.side_col(1).lightened(0.45)
	var t: String = ctl.fmt(totals[i])
	var room := Rect2(c.x + UI.px(3), y, c.y - UI.px(7), _title_h())
	_text(t, room, fs, col, HORIZONTAL_ALIGNMENT_RIGHT)
	room.size.x -= f.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x + UI.px(8)
	_text(_cut("Enemy" if p < 0 else ("You" if i == 0 else ctl.partner_name(p)), f, fs, room.size.x), room, fs, col, HORIZONTAL_ALIGNMENT_LEFT)

func _text(t: String, r: Rect2, fs: int, col: Color, al: int) -> void:
	var f := UI.font("bold")
	var at := Vector2(r.position.x, r.position.y + (r.size.y + f.get_ascent(fs) - f.get_descent(fs)) / 2.0)
	draw_string_outline(f, at, t, al, r.size.x, fs, UI.px(4), Color(0.05, 0.03, 0.05, 0.9 * col.a))
	draw_string(f, at, t, al, r.size.x, fs, col)

# side: whose row it is (sides)
func _draw_row(r: Dictionary, at: Rect2, side: int) -> void:
	if r.mine:
		draw_rect(at.grow_individual(-1, 0, 0, -1), Color("#f0cf85", 0.14))
		draw_rect(at.grow_individual(-1, 0, 0, -1), Color("#f0cf85"), false, maxf(1.0, UI.px(2)))
	if r.get("team", false): side = 0
	var px := minf(at.size.y - UI.px(3), UI.px(40))
	var box := Rect2(at.position + Vector2(UI.px(3), (at.size.y - px) / 2.0), Vector2(px, px))
	if r.key == "tower" and r.def == null: _tower(box, UI.side_col(mini(side, 1) if side < P_FIRST else 0))
	else: Face.paint(self, box, r.icon if r.def == null else Face.picture(shots, r.get("look", r.def), side), UI.side_col(side), r.gone, r.def == null or r.plus)
	var fs := _name_px()
	var f := UI.font("bold")
	var t: String = ("+" if r.plus and r.dmg > 0.0 else "") + ctl.fmt(r.dmg)
	var num := f.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
	var room := Rect2(box.end.x + UI.px(9), at.position.y, at.end.x - box.end.x - UI.px(13), at.size.y)
	_text(t, room, fs, Color("#fff4d0") if r.dmg > 0.0 else Color("#b8ad99"), HORIZONTAL_ALIGNMENT_RIGHT)
	if not _named(): return
	room.size.x -= num + UI.px(8)
	var plain: bool = side < P_FIRST or not last or r.key == "tower"
	var small := fs   # a long name goes smaller, and then loses its end
	while small > UI.fs(9.0, "bold") and f.get_string_size(r.name, HORIZONTAL_ALIGNMENT_LEFT, -1, small).x > room.size.x: small -= 1
	_text(_cut(r.name, f, small, room.size.x), room, small, (P.TEXT if plain else Coop.text(side - P_FIRST)) if not r.gone else Color("#a79fae"), HORIZONTAL_ALIGNMENT_LEFT)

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
