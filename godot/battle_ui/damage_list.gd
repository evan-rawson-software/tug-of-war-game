# What each building is doing, live (Evan, 2026-12-23: "Build it", for damage by building during the battle). It fills the
# console's middle in a fight while no unit is selected: your buildings on the left, on the right the enemy's whose units you
# have met; the picture, a bar in the colour of its damage type and the number, no names. Three buttons change what is counted:
# damage dealt, damage taken, life healed. The numbers are this round's (Building.round_counts() in godot/sim/sim.gd).
# While building it shows the last round's top rows at the right of the selected building, with that building framed.
#
# Copies of a building share a row. A row goes dim once none of its units is left. The towers, the last boss and what no
# building did (storm bolts, a Bone Colossus) get a row once they have done something. The rows are put in order at most once a
# second, so they don't jump about. Everything is drawn here in one go; a row's own node only takes the mouse and the focus, for
# its name and what it did in the whole battle.
extends Control

const UI := preload("res://godot/battle_ui/ui_skin.gd")
const P := preload("res://godot/ui/theme/palette.gd")
const Icons := preload("res://godot/ui/core/icons.gd")
const Keys := preload("res://godot/battle_ui/keys.gd")
const Report := preload("res://godot/battle_ui/battle_report.gd")
const Sim := preload("res://godot/sim/sim.gd")

signal tip_wanted(row: Control, text: String)
signal tip_over(row: Control)

const MODES := ["Damage dealt", "Damage taken", "Life healed"]
const MODE_COL := ["", "#8fa9c4", "#e0676a"]   # taken and healed have no damage type
const AURA_COL := "#e2c36a"
const ROWS := 6            # lines. With that many buildings on a side the rows go two to a line, which leaves room for the tower's and the like
const LAST := 5            # rows of the last round
const LAST_W := 196.0     # and their list's width
const SORT_EVERY := 1000   # ms

static var mode := 0       # kept from battle to battle
var ctl
var shots                  # model_shots.gd
var last := false          # the last round, while building
var pad := false
var rows := [[], []]       # yours, theirs: [{key, name, n, def, icon, col, vals, all, dim, plus, mine}]
var wide := false          # two rows to a line, on both sides, so their bars stay on one scale
var _order := [{}, {}]     # key -> its place
var _sorted := -SORT_EVERY
var _whose := -1           # whose buildings are on the left: ctl.look, a partner's while you look at their base
var _hits: Array = []      # the rows' own nodes
var _tabs: Array = []
var _over: Control         # the row pointed at
var _sig := ""

static func make() -> Control:
	var l = load("res://godot/battle_ui/damage_list.gd").new()
	l.name = "DamageList"
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return l

func _ready() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	for i in 3:
		var b := UI.button("", "cmd", 13, Vector4(5, 5, 5, 5)); b.name = "Count%d" % i
		b.add_child(Mark.new(i))
		b.pressed.connect(func(): set_mode(i))
		b.mouse_entered.connect(func(): tip_wanted.emit(b, _tab_tip(i)))
		b.mouse_exited.connect(func(): tip_over.emit(b))
		b.focus_entered.connect(func(): tip_wanted.emit(b, _tab_tip(i)))
		b.focus_exited.connect(func(): tip_over.emit(b))
		add_child(b); _tabs.append(b)
	resized.connect(func(): _place(); queue_redraw())
	visibility_changed.connect(func(): if not is_visible_in_tree() and _over: tip_over.emit(_over); _over = null)

func set_mode(m: int) -> void:
	mode = posmod(m, 3)
	_sorted = -SORT_EVERY
	refresh(ctl, shots, pad, last)

func next() -> void: set_mode(mode + 1)

func _tab_tip(i: int) -> String:
	return "[b][color=#f0cf85]%s[/color][/b]%s\nThis round" % [MODES[i], "" if pad else "  [color=#ffe08a](%s)[/color]" % Keys.label("DamageList")]

# the pictures of the buildings a fight can show, made while building, when a hitch costs nothing
func prepare(c, sh) -> void:
	if sh == null: return
	for s in [c.side(), c.foe()]:
		for d in s.loadout + s.placed.map(func(b): return b.def): sh.get_tex(d)
	for s in c.st.sides:   # and a partner's, for a look at their base
		if s.team == c.side().team: for b in s.placed: sh.get_tex(b.def)

# sel: the building picked, when it is the last round's list
func refresh(c, sh, pad_mode: bool, last_round := false) -> void:
	ctl = c; shots = sh; pad = pad_mode; last = last_round
	if ctl != null and _whose != ctl.look: _whose = ctl.look; _sorted = -SORT_EVERY
	if ctl == null or ctl.st.is_empty(): return
	var m := 0 if last else mode
	var living := {}
	if not last:
		for u in ctl.st.units:
			if not u.dead: living[u.owner * 100000 + u.src] = true
	rows = [_rows_of(0, living), [] if last else _rows_of(1, living)]
	var now := Time.get_ticks_msec()
	var again := now - _sorted >= SORT_EVERY or last
	if again: _sorted = now
	for i in 2:
		var o: Dictionary = _order[i]
		if again:
			rows[i].sort_custom(func(a, b): return a.vals[m] > b.vals[m] if a.vals[m] != b.vals[m] else a.at < b.at)
			o.clear()
			for r in rows[i]: o[r.key] = o.size()
		else:   # a new row waits at the end for the next sorting
			for r in rows[i]:
				if not o.has(r.key): o[r.key] = o.size()
			rows[i].sort_custom(func(a, b): return o[a.key] < o[b.key])
	if last:
		var all: Array = rows[0]
		rows[0] = all.slice(0, LAST)
		var mine := all.filter(func(r): return r.mine)
		if mine.size() and not rows[0].has(mine[0]) and rows[0].size() == LAST: rows[0][LAST - 1] = mine[0]
	wide = not last and rows.any(func(l): return l.filter(func(r): return r.def != null).size() >= ROWS or l.size() > ROWS)
	for i in 3:
		_tabs[i].visible = not last
		_tabs[i].focus_mode = Control.FOCUS_ALL if pad else Control.FOCUS_NONE
		_tabs[i].add_theme_stylebox_override("normal", UI.box("cmd", "sel" if i == mode else "", Vector4(5, 5, 5, 5)))
	_place()
	if _over and is_instance_valid(_over) and _over.visible: tip_wanted.emit(_over, _tip(_over))
	queue_redraw()

# is there a last round to show beside the selected building's page, and room for it? Extra large text needs the page's whole width
func fits_beside(c) -> bool:
	return UI.text_k < 1.2 and c.sel_uid != 0 and c.building(c.sel_uid) != null and not c.info().picking \
		and c.st.round > 1 and c.shown_side().placed.any(func(b): return b.round_counts()[0] > 0.0)

func _rows_of(i: int, living: Dictionary) -> Array:
	var s = ctl.shown_side() if i == 0 else ctl.foe()
	var by := {}
	for b in s.placed:
		var aura: bool = b.def.kind == "aura"
		var c: Array = b.round_counts()
		var here: bool = aura or living.has(s.idx * 100000 + b.uid)
		if i == 1 and (aura or not (here or c[0] > 0.0 or c[1] > 0.0)): continue   # none of its units met this round
		if aura and mode and not last: continue                                    # an aura only ever adds damage
		var key: String = b.def.name
		if not by.has(key):
			by[key] = {"key": key, "name": key, "n": 0, "def": b.def, "icon": null, "col": Color(AURA_COL if aura else Report.TYPE_COL.get(b.def.unit.dt, "#a89f95")),
				"vals": [0.0, 0.0, 0.0], "all": [0.0, 0.0, 0.0, 0], "dim": not last, "plus": aura, "mine": false, "at": by.size()}
		_add(by[key], b, here or last)
		if last and b.uid == ctl.sel_uid: by[key].mine = true
	var first = ctl.st.sides[i]    # the tower and the last boss belong to each team's first side
	_extra(by, "tower", "Your tower" if i == 0 and ctl.players() == 1 else ("Your team's tower" if i == 0 else "Enemy tower"), [first.towerCount], UI.side_col(i))
	if i == 1:
		var who = ctl.st.get("lord") if ctl.st.get("lord") != null else ctl.st.get("headsman")
		if who != null:
			_extra(by, "boss", who.name, [first.champCount], Color(Report.TYPE_COL.get(who.dt, "#a89f95")), Icons.badge("boss", 96) if who.lord else Icons.dare("headsman", 96))
			if by.has("boss"): by.boss.dim = who.dead and not last
	_extra(by, "rest", "Bonuses", [s.restCount], Color("#a89f95"), Icons.glyph("aura", Color(P.GOLD_LIGHT), 64))
	return by.values()

func _add(r: Dictionary, b, here: bool) -> void:
	var c: Array = b.round_counts(); var a: Array = b.counts()
	r.n += 1
	for k in 3: r.vals[k] += c[k]
	for k in 4: r.all[k] += a[k]
	if here: r.dim = false

# a row that isn't a building's, once it has something to show
func _extra(by: Dictionary, key: String, title: String, counts: Array, col: Color, icon: Texture2D = null) -> void:
	if counts[0].round_counts()[0 if last else mode] <= 0.0: return
	by[key] = {"key": key, "name": title, "n": 0, "def": null, "icon": icon, "col": col, "vals": [0.0, 0.0, 0.0], "all": [0.0, 0.0, 0.0, 0], "dim": false, "plus": false, "mine": false, "at": by.size()}
	for b in counts: _add(by[key], b, true)
	by[key].n = 1

# ---------- where things go ----------
func _tab_px() -> float: return minf(UI.px(44), (size.y - UI.px(8)) / 3.0)

# each side's half, and how many columns its rows take
func _half(i: int) -> Rect2:
	if last: return Rect2(Vector2.ZERO, size)
	var w := size.x - _tab_px() - UI.px(14)
	var gap := UI.px(26)
	return Rect2(i * (w + gap) / 2.0, 0, (w - gap) / 2.0, size.y)

func _row_rect(i: int, k: int) -> Rect2:
	var h := _half(i)
	var cols := 2 if wide else 1
	var gap := UI.px(14)
	var w := (h.size.x - gap * (cols - 1)) / cols
	var rh := h.size.y / (LAST if last else ROWS)
	return Rect2(h.position.x + (w + gap) * (k % cols), k / cols * rh, w, rh)

func _place() -> void:
	var t := _tab_px()
	for i in 3:
		_tabs[i].size = Vector2(t, t)
		_tabs[i].position = Vector2(size.x - t, i * (size.y - t) / 2.0)
	var n := 0
	for i in 2:
		for k in mini(rows[i].size(), ROWS * 2):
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
	h.mouse_entered.connect(func(): _over = h; tip_wanted.emit(h, _tip(h)))
	h.mouse_exited.connect(func(): _leave(h))
	h.focus_entered.connect(func(): _over = h; h.queue_redraw(); tip_wanted.emit(h, _tip(h)))
	h.focus_exited.connect(func(): h.queue_redraw(); _leave(h))
	h.draw.connect(func(): if h.has_focus(): h.draw_rect(Rect2(Vector2.ZERO, h.size), Color(P.GOLD_LIGHT), false, 2.0))
	add_child(h); _hits.append(h)

func _leave(h: Control) -> void:
	if _over == h: _over = null
	tip_over.emit(h)

# a row's name and what it did in the whole battle
func _tip(h: Control) -> String:
	var r: Dictionary = h.get_meta("row")
	var t := "[b][color=#f0cf85]%s%s[/color][/b]\n[color=#b8ad99]Whole battle[/color]   " % [r.name, " ×%d" % r.n if r.n > 1 else ""]
	t += "%s %s" % [UI.img("s_dmg", 16), ("+" if r.plus else "") + ctl.fmt(r.all[0])]
	if not r.plus:
		t += "   %s %s" % [UI.img("s_guard", 16), ctl.fmt(r.all[1])]
		if r.all[2] >= 0.5: t += "   %s %s" % [UI.img("s_hp", 16), ctl.fmt(r.all[2])]
		t += "   Kills %s" % ctl.fmt(r.all[3])
	return t

# ---------- drawing ----------
func _draw() -> void:
	var m := 0 if last else mode
	var most := 1.0
	for i in 2:
		for r in rows[i]: most = maxf(most, r.vals[m])   # both sides on one scale
	var f := UI.font("bold")
	var fs := UI.fs(14.0 if last else 15.0, "bold")
	var num := maxf(UI.px(46), f.get_string_size("+99,999" if most >= 10000.0 else "+9,999", HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x)
	if not last:
		var x := _half(1).position.x - UI.px(13)
		draw_line(Vector2(x, UI.px(2)), Vector2(x, size.y - UI.px(2)), Color("#8a5f2a", 0.8), maxf(1.0, UI.px(2)))
	for i in 2:
		for k in mini(rows[i].size(), ROWS * 2):
			var r: Dictionary = rows[i][k]
			_draw_row(r, _row_rect(i, k), r.vals[m] / most, m, f, fs, num, i)

func _draw_row(r: Dictionary, at: Rect2, share: float, m: int, f: Font, fs: int, num: float, side: int) -> void:
	var fade := 0.42 if r.dim else 1.0
	var h := at.size.y
	if r.mine:
		draw_rect(at.grow_individual(-1, 0, 0, -1), Color("#f0cf85", 0.14))
		draw_rect(at.grow_individual(-1, 0, 0, -1), Color("#f0cf85"), false, maxf(1.0, UI.px(2)))
	var iw := h * 1.3
	var pic: Texture2D = r.icon if r.def == null else (shots.get_tex(r.def) if shots else null)
	var box := Rect2(at.position + Vector2(UI.px(3), UI.px(1)), Vector2(iw, h - UI.px(2)))
	if r.key == "tower" and r.def == null: _tower(box, UI.side_col(side), fade)
	elif pic:
		var src := Rect2(pic.get_meta("used", Rect2(Vector2.ZERO, pic.get_size())))
		var sz: Vector2 = src.size * minf(box.size.x / src.size.x, box.size.y / src.size.y)
		draw_texture_rect_region(pic, Rect2(box.position + (box.size - sz) / 2.0, sz), src, Color(1.2, 1.2, 1.2, fade))
	var x0 := box.end.x + UI.px(7)
	var x1 := at.end.x - num - UI.px(8 if last else 4)
	var bh := minf(UI.px(17), h - UI.px(8))
	var bar := Rect2(x0, at.position.y + (h - bh) / 2.0, x1 - x0, bh)
	draw_rect(bar.grow(1), Color("#0d0a10", 0.9))
	draw_rect(bar, Color("#241d2c"))
	var v: float = r.vals[m]
	if v > 0.0:
		var col: Color = r.col if m == 0 else Color(MODE_COL[m])
		var fill := Rect2(bar.position, Vector2(maxf(2.0, bar.size.x * share), bar.size.y))
		draw_rect(fill, Color(col.darkened(0.18), fade))
		draw_rect(Rect2(fill.position, Vector2(fill.size.x, fill.size.y * 0.48)), Color(col.lightened(0.12), fade))
	var t: String = ("+" if r.plus and v > 0.0 else "") + ctl.fmt(v)
	var base := Vector2(x1 + UI.px(8), at.position.y + (h + f.get_ascent(fs) - f.get_descent(fs)) / 2.0)
	draw_string_outline(f, base, t, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, UI.px(4), Color(0.05, 0.03, 0.05, 0.9 * fade))
	draw_string(f, base, t, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, Color(P.TEXT, fade) if v > 0.0 else Color("#b8ad99", 0.7 * fade))

# a tower in its team's colour, as on the crests by its life
func _tower(b: Rect2, col: Color, fade: float) -> void:
	var h := b.size.y; var w := h * 0.62
	var x := b.get_center().x - w / 2.0; var y := b.position.y + h * 0.06
	var ink := Color("#f5ead0", fade)
	for g in [2.0, 0.0]:
		var c := Color("#0d0a10", fade) if g > 0.0 else Color(col.lightened(0.2), fade)
		draw_rect(Rect2(x + w * 0.14, y + h * 0.26, w * 0.72, h * 0.62).grow(g), c)
		for i in 3: draw_rect(Rect2(x + i * w * 0.375, y, w * 0.25, h * 0.3).grow(g), c)
		draw_rect(Rect2(x, y + h * 0.18, w, h * 0.12).grow(g), c)
	draw_rect(Rect2(x + w * 0.38, y + h * 0.56, w * 0.24, h * 0.32), Color("#0d0a10", fade))
	draw_rect(Rect2(x, y + h * 0.3, w, maxf(1.0, h * 0.05)), ink)

# a button's picture: a sword, a shield, a heart
class Mark extends TextureRect:
	func _init(i: int) -> void:
		texture = UI.icon_tex(["s_dmg", "s_guard", "s_hp"][i])
		expand_mode = TextureRect.EXPAND_IGNORE_SIZE; stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		set_anchors_preset(Control.PRESET_FULL_RECT)
		var p := UI.px(8)
		offset_left = p; offset_top = p; offset_right = -p; offset_bottom = -p
