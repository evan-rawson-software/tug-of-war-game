# What each building's units are doing, live (Evan, 2026-12-23: "Build it", for damage by building during the battle; 2026-12-24:
# "maybe use the unit instead of the building"). It fills the console's middle in a fight while no unit is selected, under a title
# that says what it counts: yours on the left, on the right the enemy's you have met; the unit's picture (an aura's building, which
# has none), a bar in its team's colour and the number, no names. Three buttons change what is counted: damage dealt, damage taken,
# healing. The numbers are this round's (Building.round_counts() in godot/sim/sim.gd).
# While building it shows the last round's top rows at the right of the selected building, with that building framed.
#
# Behind the number, on your own rows only: "Strong" in green for units that are strong against this enemy, "Weak" in red (Evan,
# 2026-12-24: "Use the words", for the arrows that stood there: they read as "my damage fell"). The word comes from what
# the units really did this round (Building.fit): what their hits came to with damage type against armor and element against
# element, next to what they would have been without, the same sums as the percentages of matchups.gd. From STRONG on it shows. Weak
# too when half or more of the enemy's units fly and yours can't hit flyers. While damage taken is counted the word is about
# holding up: Strong for units that take less from this enemy. None for healing, auras, towers and bosses. The small shield after the
# word says it is about armor and not about how good the unit is (Evan, 2026-12-25: "Yes, add the icon"): in the enemy's colour, since
# it's their armor your hits meet; plain while damage taken is counted, when it's your own. Not after a Weak that only means your units
# can't hit flyers.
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
const Sim := preload("res://godot/sim/sim.gd")
const Match := preload("res://godot/battle_ui/matchups.gd")

signal tip_wanted(row: Control, text: String)
signal tip_over(row: Control)

const MODES := ["Damage dealt", "Damage taken", "Healed"]
const WORDS := {1: "Strong", -1: "Weak"}
const NO_AIR := "Can't hit flyers"
const STRONG := 0.15       # a word from this much more or less
const ENOUGH := 25.0       # and from this much damage in the round: one hit says little
const ROWS := 5            # lines. With that many buildings on a side the rows go two to a line, which leaves room for the tower's and the like
const MOST := 7            # and lines at most, when even two columns of them aren't enough
const LAST := 5            # rows of the last round
const LAST_W := 196.0     # and their list's width
const SORT_EVERY := 1000   # ms

static var mode := 0       # kept from battle to battle
var ctl
var shots                  # model_shots.gd
var last := false          # the last round, while building
var pad := false
var rows := [[], []]       # yours, theirs: [{key, name, n, def, icon, vals, all, dim, plus, mine, fit, grounded, word: [1 strong, -1 weak or 0 neither, why]}]
var lines := ROWS
var wide := false          # two rows to a line, on both sides, so their bars stay on one scale
var _order := [{}, {}]     # key -> its place
var _words := {}           # key -> its word, looked at again as the rows are put in order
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
	return "[b][color=#f0cf85]%s[/color][/b]%s" % [MODES[i], "" if pad else "  [color=#ffe08a](%s)[/color]" % Keys.label("DamageList")]

func title() -> String:
	return "Damage last round" if last else (MODES[mode] if mode else "Damage") + " this round"

# a row's picture: the unit, or the building of an aura
func _picture(def: Dictionary, side: int) -> Texture2D:
	if shots == null: return null
	return shots.get_tex(def) if def.get("unit") == null else shots.get_unit(def, side)

# the pictures a fight can show, made while building, when a hitch costs nothing
func prepare(c, sh) -> void:
	if sh == null: return
	shots = sh
	for s in [c.side(), c.foe()]:
		for d in s.loadout + s.placed.map(func(b): return b.def): _picture(d, s.team)
	for s in c.st.sides:   # and a partner's, for a look at their base
		if s.team == c.side().team: for b in s.placed: _picture(b.def, s.team)

# sel: the building picked, when it is the last round's list
func refresh(c, sh, pad_mode: bool, last_round := false) -> void:
	ctl = c; shots = sh; pad = pad_mode; last = last_round
	if ctl != null and _whose != ctl.look: _whose = ctl.look; _sorted = -SORT_EVERY; _words.clear()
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
			if i == 0:
				_words.clear()
				for r in rows[0]: _words[r.key] = _word(r, m)
		else:   # a new row waits at the end for the next sorting
			for r in rows[i]:
				if not o.has(r.key): o[r.key] = o.size()
			rows[i].sort_custom(func(a, b): return o[a.key] < o[b.key])
	for r in rows[0]: r.word = _words.get(r.key, [0, ""])
	if last:
		var all: Array = rows[0]
		rows[0] = all.slice(0, LAST)
		var mine := all.filter(func(r): return r.mine)
		if mine.size() and not rows[0].has(mine[0]) and rows[0].size() == LAST: rows[0][LAST - 1] = mine[0]
	wide = not last and rows.any(func(l): return l.filter(func(r): return r.def != null).size() >= ROWS or l.size() > ROWS)
	lines = LAST if last else (clampi(ceili(maxi(rows[0].size(), rows[1].size()) / 2.0), ROWS - 1, MOST) if wide else ROWS)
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

# [1 up, -1 down or 0 none, what its tip says]
func _word(r: Dictionary, m: int) -> Array:
	if r.def == null or r.plus or m == 2: return [0, ""]
	if m == 0 and r.grounded and _flying() >= 0.5: return [-1, NO_AIR]
	var even: float = r.fit[m * 2 + 1]
	if even < ENOUGH: return [0, ""]
	var by: float = r.fit[m * 2] / even - 1.0
	if absf(by) < STRONG: return [0, ""]
	return [1 if (by > 0) == (m == 0) else -1, "%s %d%% %s damage %s these enemies" % [["Deals", "Takes"][m], roundi(absf(by) * 100), "more" if by > 0 else "less", ["to", "from"][m]]]

# how much of the enemy army you have met this round flies, by number of units
func _flying() -> float:
	var all := 0.0; var fly := 0.0
	for s in ctl.st.sides:
		if s.team == ctl.side().team: continue
		for b in s.placed:
			if b.def.get("unit") == null or not _met(b, s): continue
			var n := float(b.def.unit.n)
			all += n
			if b.def.unit.kind == "flying": fly += n
	return fly / all if all > 0 else 0.0

var _living := {}
func _met(b, s) -> bool:
	var c: Array = b.round_counts()
	return c[0] > 0.0 or c[1] > 0.0 or _living.has(s.idx * 100000 + b.uid)

func _rows_of(i: int, living: Dictionary) -> Array:
	_living = living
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
			by[key] = {"key": key, "name": key, "n": 0, "def": b.def, "icon": null, "fit": [0.0, 0.0, 0.0, 0.0],
				"grounded": i == 0 and not aura and not Match.of_def(ctl, b.def, b).get("air", true), "word": [0, ""], "vals": [0.0, 0.0, 0.0], "all": [0.0, 0.0, 0.0, 0], "dim": not last, "plus": aura, "mine": false, "at": by.size()}
		_add(by[key], b, here or last)
		if last and b.uid == ctl.sel_uid: by[key].mine = true
	var first = ctl.st.sides[i]    # the tower and the last boss belong to each team's first side
	_extra(by, "tower", "Your tower" if i == 0 and ctl.players() == 1 else ("Your team's tower" if i == 0 else "Enemy tower"), [first.towerCount])
	if i == 1:
		var who = ctl.st.get("lord") if ctl.st.get("lord") != null else ctl.st.get("headsman")
		if who != null:
			_extra(by, "boss", who.name, [first.champCount], Icons.badge("boss", 96) if who.lord else Icons.dare("headsman", 96))
			if by.has("boss"): by.boss.dim = who.dead and not last
	_extra(by, "rest", "Bonuses", [s.restCount], Icons.glyph("aura", Color(P.GOLD_LIGHT), 64))
	return by.values()

func _add(r: Dictionary, b, here: bool) -> void:
	var c: Array = b.round_counts(); var a: Array = b.counts()
	r.n += 1
	for k in 3: r.vals[k] += c[k]
	for k in 4: r.all[k] += a[k]; r.fit[k] += b.fit[k]
	if here: r.dim = false

# a row that isn't a building's, once it has something to show
func _extra(by: Dictionary, key: String, title: String, counts: Array, icon: Texture2D = null) -> void:
	if counts[0].round_counts()[0 if last else mode] <= 0.0: return
	by[key] = {"key": key, "name": title, "n": 0, "def": null, "icon": icon, "fit": [0.0, 0.0, 0.0, 0.0], "grounded": false, "word": [0, ""], "vals": [0.0, 0.0, 0.0], "all": [0.0, 0.0, 0.0, 0], "dim": false, "plus": false, "mine": false, "at": by.size()}
	for b in counts: _add(by[key], b, true)
	by[key].n = 1

# ---------- where things go ----------
func _tab_px() -> float: return minf(UI.px(44), (size.y - UI.px(8)) / 3.0)

# the title's line, over both halves
func _head() -> float: return UI.font("bold").get_height(_title_px()) + UI.px(1)
func _title_px() -> int: return UI.fs(14.0 if last else 15.0, "bold")

# each side's half, and how many columns its rows take
func _half(i: int) -> Rect2:
	var top := _head()
	if last: return Rect2(0, top, size.x, size.y - top)
	var w := size.x - _tab_px() - UI.px(14)
	var gap := UI.px(26)
	var more := _word_w() * (2 if wide else 1) / 2.0   # yours have the words: so the bars are as long on both sides
	var mine := (w - gap) / 2.0 + more
	return Rect2(0.0 if i == 0 else mine + gap, top, mine if i == 0 else w - gap - mine, size.y - top)

func _row_rect(i: int, k: int) -> Rect2:
	var h := _half(i)
	var cols := 2 if wide else 1
	var gap := UI.px(14)
	var w := (h.size.x - gap * (cols - 1)) / cols
	var rh := h.size.y / lines
	return Rect2(h.position.x + (w + gap) * (k % cols), h.position.y + k / cols * rh, w, rh)

func _place() -> void:
	var t := _tab_px()
	for i in 3:
		_tabs[i].size = Vector2(t, t)
		_tabs[i].position = Vector2(size.x - t, i * (size.y - t) / 2.0)
	var n := 0
	for i in 2:
		for k in mini(rows[i].size(), lines * 2):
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

# a row's unit, its building, why it is strong or weak and what it did in the whole battle
func _tip(h: Control) -> String:
	var r: Dictionary = h.get_meta("row")
	var from: String = r.name + (" ×%d" % r.n if r.n > 1 else "")
	var t := "[b][color=#f0cf85]%s[/color][/b]" % from if r.def == null or r.plus else "[b][color=#f0cf85]%s[/color][/b]   [color=#b8ad99]%s[/color]" % [r.def.unit.name, from]
	if r.word[0]: t += "\n[color=#%s]%s[/color]" % [Match.colour(r.word[0] > 0).to_html(false), r.word[1]]
	t += "\n[color=#b8ad99]Whole battle[/color]   "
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
		draw_line(Vector2(x, _head() + UI.px(2)), Vector2(x, size.y - UI.px(2)), Color("#8a5f2a", 0.8), maxf(1.0, UI.px(2)))
	var ts := _title_px()
	var tw := f.get_string_size(title(), HORIZONTAL_ALIGNMENT_LEFT, -1, ts).x
	var tx := (size.x - tw) / 2.0 if last else _half(1).position.x - UI.px(13) - tw / 2.0
	draw_string_outline(f, Vector2(tx, f.get_ascent(ts)), title(), HORIZONTAL_ALIGNMENT_LEFT, -1, ts, UI.px(4), Color(0.05, 0.03, 0.05, 0.9))
	draw_string(f, Vector2(tx, f.get_ascent(ts)), title(), HORIZONTAL_ALIGNMENT_LEFT, -1, ts, Color("#f0cf85"))
	for i in 2:
		for k in mini(rows[i].size(), lines * 2):
			var r: Dictionary = rows[i][k]
			_draw_row(r, _row_rect(i, k), r.vals[m] / most, m, f, fs, num, i)

func _draw_row(r: Dictionary, at: Rect2, share: float, m: int, f: Font, fs: int, num: float, side: int) -> void:
	var fade := 0.42 if r.dim else 1.0
	var h := at.size.y
	if r.mine:
		draw_rect(at.grow_individual(-1, 0, 0, -1), Color("#f0cf85", 0.14))
		draw_rect(at.grow_individual(-1, 0, 0, -1), Color("#f0cf85"), false, maxf(1.0, UI.px(2)))
	var iw := (h - UI.px(3)) * 1.2
	var pic: Texture2D = r.icon if r.def == null else _picture(r.def, side)
	var box := Rect2(at.position + Vector2(UI.px(3), UI.px(1.5)), Vector2(iw, h - UI.px(3)))
	if r.key == "tower" and r.def == null: _tower(box, UI.side_col(side), fade)
	elif pic:
		if r.def != null and r.def.get("unit") != null:   # a unit fills a little dark window
			draw_rect(box.grow(1), Color("#0d0a10", 0.9)); draw_rect(box, Color("#3a2f3f"))
		var src := Rect2(pic.get_meta("used", Rect2(Vector2.ZERO, pic.get_size())))
		var sz: Vector2 = src.size * minf(box.size.x / src.size.x, box.size.y / src.size.y)
		draw_texture_rect_region(pic, Rect2(box.position + (box.size - sz) / 2.0, sz), src, Color(Color.WHITE * (1.0 if r.def != null and r.def.get("unit") != null else 1.2), fade))
	var x0 := box.end.x + UI.px(7)
	var aw := _word_w() if side == 0 else 0.0   # the word's place, kept free so the bars stay on one scale
	var x1 := at.end.x - num - aw - UI.px(8 if last else 4)
	var bh := minf(UI.px(17), h - UI.px(8))
	var bar := Rect2(x0, at.position.y + (h - bh) / 2.0, x1 - x0, bh)
	draw_rect(bar.grow(1), Color("#0d0a10", 0.9))
	draw_rect(bar, Color("#241d2c"))
	var v: float = r.vals[m]
	if v > 0.0:
		var col := UI.side_col(side).lightened(0.12)
		var fill := Rect2(bar.position, Vector2(maxf(2.0, bar.size.x * share), bar.size.y))
		draw_rect(fill, Color(col.darkened(0.18), fade))
		draw_rect(Rect2(fill.position, Vector2(fill.size.x, fill.size.y * 0.48)), Color(col.lightened(0.12), fade))
	var t: String = ("+" if r.plus and v > 0.0 else "") + ctl.fmt(v)
	var base := Vector2(x1 + UI.px(8), at.position.y + (h + f.get_ascent(fs) - f.get_descent(fs)) / 2.0)
	draw_string_outline(f, base, t, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, UI.px(4), Color(0.05, 0.03, 0.05, 0.9 * fade))
	draw_string(f, base, t, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, Color(P.TEXT, fade) if v > 0.0 else Color("#b8ad99", 0.7 * fade))
	if side == 0 and r.word[0]:
		var ws := _word_px()
		var good: bool = r.word[0] > 0
		var col := Match.edge_colour() if good else (Color("#ffb03a") if UI.colorblind else Color("#ff6a55"))
		var wat := Vector2(at.end.x - aw + UI.px(5), at.position.y + (h + f.get_ascent(ws) - f.get_descent(ws)) / 2.0)
		draw_string_outline(f, wat, WORDS[r.word[0]], HORIZONTAL_ALIGNMENT_LEFT, -1, ws, UI.px(4), Color(0.05, 0.03, 0.05, 0.9 * fade))
		draw_string(f, wat, WORDS[r.word[0]], HORIZONTAL_ALIGNMENT_LEFT, -1, ws, Color(col, maxf(fade, 0.65)))
		if armored(r):
			var px := _shield_px()
			var sat := Vector2(wat.x + f.get_string_size(WORDS[r.word[0]], HORIZONTAL_ALIGNMENT_LEFT, -1, ws).x + UI.px(3), at.position.y + (h - px) / 2.0)
			draw_texture_rect(UI.icon_tex("s_guard"), Rect2(sat, Vector2(px, px)), false, Color(Color.WHITE if m == 1 else UI.side_col(1).lightened(0.25) * 1.3, maxf(fade, 0.65)))

func _word_px() -> int: return UI.fs(14.0, "bold")
func _shield_px() -> float: return _word_px() * 1.15

# has this row the shield after its word
func armored(r: Dictionary) -> bool: return r.word[0] != 0 and r.word[1] != NO_AIR

# the room the word and its shield take
func _word_w() -> float:
	var f := UI.font("bold")
	return UI.px(9) + _shield_px() + WORDS.values().reduce(func(w, t): return maxf(w, f.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, _word_px()).x), 0.0)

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
