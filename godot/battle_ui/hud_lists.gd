# The battle screen's two floating lists over the field (Evan, 2026-12-21: "move the bonuses to a floating menu in the
# top left of the battle/build screen. scouting can be on the top right under where the coins and income is currently
# displayed"; "i should be able to see my opponents gold mine level").
#   Bonuses   a row per faction or element with two or more different buildings: its mark, its name, how many of how
#             many the next step needs (gold once a step is on); the single ones are only marks underneath. The factions
#             stand together, then the elements, a thin line between them (Evan, 2026-12-26: "group them by whether they are
#             factions bonuses or element bonuses"); a relic whose bonus changes as you build has its row over both
#   Scouting  the enemy's gold mine level, the units it sent last round (face, name, how many);
#             while building only: a fight has the damage list. In co-op under a thin line the units of the enemy bases
#             your partners face (Evan, 2026-12-28: "Build it"), since they come down your lane too
# Only a row takes the mouse (hovering it opens the HUD's tooltip) and a click on one still reaches the field behind it.
# With a controller the rows can hold the focus, which shows the same tooltip.
# While a card or a building of yours is pointed at or picked, the scouting list grows to the left: your unit's face and name on top, and
# before each enemy one verdict in a word and a mark (matchups.gd): "Weak vs", "Strong vs", "Can't hit", "Even vs". It is only
# drawn, outside the list's own box, so the rows never move for it.
extends PanelContainer

const UI := preload("res://godot/battle_ui/ui_skin.gd")
const P := preload("res://godot/ui/theme/palette.gd")
const Icons := preload("res://godot/ui/core/icons.gd")
const CT := preload("res://godot/ui/core/card_text.gd")
const ElementTip := preload("res://godot/ui/core/element_tip.gd")
const Match := preload("res://godot/battle_ui/matchups.gd")
const Face := preload("res://godot/battle_ui/face.gd")
const GD := preload("res://godot/sim/game_data.gd")
const Players := preload("res://godot/run/player_colors.gd")
const MUTE := "#b8ad99"
const MAX_ROWS := 9   # units on the scouting list
const FAR_ROWS := 4   # as many of them are your partners' enemies in co-op, when both have more than fits

signal tip_wanted(row: Control, text: String)
signal tip_over(row: Control)
signal resized_list

var kind := "bonuses"      # or "scouting"
var glyph: Callable        # makes a command glyph (battle_hud.gd Glyph): the gold mine's pick
var pad := false
var _box: VBoxContainer
var _sig := ""
var shots                  # model_shots.gd, for the faces
var me := {}               # your building the enemies are compared with (matchups.gd), {} for none
var my_def = null          # and what it is
var pointed := {}          # the enemy whose row is pointed at, {} for none
var _by: Control           # and that row
var _ring := true

static func make(k: String, glyph_fn := Callable()) -> PanelContainer:
	var p = load("res://godot/battle_ui/hud_lists.gd").new()
	p.kind = k
	p.glyph = glyph_fn
	p.name = "Bonuses" if k == "bonuses" else "Scouting"
	p.add_theme_stylebox_override("panel", UI.box("glass", "", Vector4(10, 8, 12, 9)))
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return p

func _ready() -> void:
	_box = VBoxContainer.new()
	_box.add_theme_constant_override("separation", UI.px(3))
	_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_box)
	_box.sort_children.connect(queue_redraw)
	minimum_size_changed.connect(func(): resized_list.emit())

func refresh(ctl, pad_mode: bool) -> void:
	var rows: Array = _bonus_rows(ctl) if kind == "bonuses" else _scout_rows(ctl)
	visible = not rows.is_empty()
	_ring = Match.ring_on(ctl)
	var sig := str(rows.map(func(r): return r if not r.has("face") else r.merged({"face": str([r.face.id, r.face.element]) if r.face != null else ""}, true))) + str(pad_mode) + str(UI.text_k)
	if sig == _sig: return
	_sig = sig
	var n := rows.filter(func(r): return r.has("foe")).size()
	_face = 38.0 if n <= 4 else (31.0 if n <= 6 else 25.0)
	pad = pad_mode
	for c in _box.get_children():
		_box.remove_child(c); c.queue_free()
	for r in rows: _box.add_child(_row(r))
	if not pad and is_inside_tree(): UI.mouse_again(self)
	_grow()

# ---------- good or bad against ----------
func compare(unit: Dictionary, def = null) -> void:
	if unit == me and is_same(def, my_def): return
	me = unit; my_def = def
	_grow()

var _face := 38.0          # a face's size: smaller when there are many
var _grown := 0.0

# the panel's own picture reaches to the left as far as the verdicts do
func _grow() -> void:
	var w := beside()
	if not is_equal_approx(w, _grown):
		_grown = w
		var b := UI.box("glass", "", Vector4(10, 8, 12, 9))
		if w > 0.0: b = b.duplicate(); b.expand_margin_left = w
		add_theme_stylebox_override("panel", b)
	queue_redraw()

func _foes() -> Array:
	return _box.get_children().filter(func(r): return r.has_meta("foe") and not r.is_queued_for_deletion()) if _box != null else []

func _type_size() -> int: return UI.fs(15.5, "bold")
func _mark_px() -> float: return float(UI.px(22))

# how much room the verdicts take to the left of the list, and your unit's name over them; 0 while there are none
func beside() -> float:
	if me.is_empty() or _foes().is_empty(): return 0.0
	var w: float = _mark_px() + UI.px(6) + Match.WORDS.values().reduce(func(m, t): return maxf(m, _long(t, _type_size())), 0.0)
	if my_def != null: w = maxf(w, UI.px(26 + 6) + _long(my_def.unit.name, _name_size()))
	return UI.px(14) + w

func _long(t: String, fs: int) -> float: return UI.font("bold").get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
# a long name is written smaller
func _name_size() -> int:
	var fs := _type_size()
	while fs > UI.fs(11.0, "bold") and _long(my_def.unit.name, fs) > UI.px(96): fs -= 1
	return fs

# your unit's verdict on an enemy
func fares(foe: Dictionary) -> String:
	return Match.verdict(me, foe, _ring)

func _draw() -> void:
	var w := beside()
	if w <= 0: return
	var x := UI.px(10) - w
	var fs := _type_size()
	# a column of its own, with your unit's name for a head: a line parts it from the list, or the name reads as one with the enemy mine beside it
	var plate := Rect2(-w, 0, w + UI.px(1), size.y).grow(-UI.px(3)); var line := UI.px(4)
	draw_rect(plate.grow_side(SIDE_RIGHT, line - plate.end.x), Color(UI.side_col(shots.mine if shots else 0), 0.3))
	draw_rect(Rect2(line, plate.position.y, UI.px(2), plate.size.y), Color(Color(P.GOLD_LIGHT), 0.6))
	var top: Control = _box.get_child(0)   # the mine's row
	var y := _box.position.y + top.position.y + top.size.y / 2.0
	if my_def != null and my_def.get("unit") != null:
		var px := minf(top.size.y, UI.px(26))
		Face.paint(self, Rect2(x, y - px / 2.0, px, px), Face.picture(shots, my_def, shots.mine if shots else 0), UI.side_col(shots.mine if shots else 0))
		_write(my_def.unit.name, Vector2(x + px + UI.px(6), y), _name_size(), Color(P.GOLD_LIGHT))
	for r in _foes():
		var v := fares(r.get_meta("foe"))
		y = _box.position.y + r.position.y + r.size.y / 2.0
		Face.mark(self, Vector2(x + _mark_px() / 2.0, y), _mark_px() / 2.0, v)
		_write(Match.WORDS[v], Vector2(x + _mark_px() + UI.px(6), y), fs, Color(MUTE) if v == "" else Match.colour(v == "strong"))

func _write(t: String, at: Vector2, fs: int, col: Color) -> void:
	var f := UI.font("bold")
	at.y += (f.get_ascent(fs) - f.get_descent(fs)) / 2.0
	draw_string_outline(f, at, t, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, UI.px(3), Color(0.07, 0.05, 0.06, 0.95))
	draw_string(f, at, t, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, col)

# the building an enemy unit came from, for its face; null for one no building sends
static func def_of(ctl, unit: String):
	for s in ctl.st.sides:
		if s.team == 1:
			for b in (s.placed + s.stored): if b.def.get("unit") != null and b.def.unit.name == unit: return b.def
	for d in GD.DEF.values(): if d.get("unit") != null and d.unit.name == unit: return d
	return null

# the mark of an enemy no building sends: the last boss's own, or for a Skeleton, a goblin or a Greater Demon that of its faction
static func mark_of(ctl, unit: String) -> Texture2D:
	if _lord(ctl, unit): return Icons.badge("boss", 96)
	if ctl.st.get("headsman") != null and ctl.st.headsman.name == unit: return Icons.dare("headsman", 96)
	if ctl.st.has("giant") and unit == GD.SUMMONS.giant.name: return Icons.twist("giant", 96)
	return Icons.faction({GD.SUMMONS.greaterDemon.name: "Demons", GD.SUMMONS.gobling.name: "Orcs"}.get(unit, "Undead"), 96)

static func _lord(ctl, unit: String) -> bool: return ctl.st.get("lord") != null and ctl.st.lord.name == unit

# the icon in the row of a faction or element, for the sign of its bonus (bonus_signs.gd); null when it has none
func icon_of(tag: String) -> Control:
	if _box == null or not visible: return null
	for r in _box.get_children(): if r.get_meta("tag", "") == tag and not r.is_queued_for_deletion(): return r.get_child(0)
	return null

# ---------- what the rows say ----------
func _bonus_rows(ctl) -> Array:
	var relics := []
	for r in ctl.relic_marks(ctl.shown_side()).rows:
		var x: Dictionary = ctl.relic(r[0])
		relics.append({"relic": r[0], "name": x.name, "end": r[1], "on": r[2], "tip": "[b][color=#f0cf85]%s[/color][/b]\n%s" % [x.name, ctl.relic_tip(x)]})
	var lines: Array = ctl.bonus_lines(ctl.shown_side())
	var out := []
	for group in [relics, _group(lines, "f_"), _group(lines, "e_")]:
		if out.size() and group.size(): out.append({"line": true})
		out.append_array(group)
	return out

# the factions' rows ("f_") or the elements' ("e_"), the single ones as marks under them
func _group(lines: Array, k: String) -> Array:
	var out := []
	var singles := []
	for l in lines:
		if P.FCOL.has(l.tag) != (k == "f_"): continue
		if l.count < 2: singles.append({"icon": k + str(l.tag), "tip": l.tip})
		else: out.append({"tag": str(l.tag), "icon": k + str(l.tag), "name": l.name, "end": "%d/%d" % [l.count, l.next], "on": l.level > 0, "tip": l.tip})
	if singles.size(): out.append({"marks": singles})
	return out

func _scout_rows(ctl) -> Array:
	var e: Dictionary = ctl.enemy_info()
	var out := [{"glyph": "mine", "name": "Enemy mine", "end": "Lv %d" % e.mine, "on": e.mine > 0,
		"tip": "[b][color=#f0cf85]Enemy gold mine[/color][/b]\n" + ("+%s gold per round" % CT.whole(e.mine_income) if e.mine > 0 else ("No gold mines this battle" if ctl.foe().twists.has("veins") else "Not upgraded yet"))}]
	var near: Array = ctl.seen_lines()
	var far: Array = ctl.met_lines(ctl.far_foes())   # those of three or four players together
	var n := mini(far.size(), maxi(FAR_ROWS, MAX_ROWS - near.size()))
	for l in _most(ctl, near, MAX_ROWS - n): out.append(_unit_row(ctl, l, ctl.foe()))
	if n:
		out.append({"line": true})
		out.append(_far_head(ctl))
		for l in _most(ctl, far, n): out.append(_unit_row(ctl, l, ctl.st.sides[l.sides[0]], l.sides))
	return out

func _unit_row(ctl, l: Dictionary, side, faces := []) -> Dictionary:
	var tip := "[b][color=#f0cf85]%s[/color][/b]   %s\n%d last round · %d on the lane" % [l.name, l.kind, l.last, l.lane]
	if faces.size() and ctl.players() > 2: tip += "\nFrom the base facing " + " and ".join(faces.map(func(k): return _who(ctl, k)))
	if l.dt != null: tip += "\n%s %s" % [UI.img("k_" + str(l.dt), 16), CT.dmg_tip(str(l.dt))]
	tip += "\n%s %s" % [UI.img("k_" + str(l.at), 16), CT.arm_tip(str(l.at))]
	if l.el != null: tip += "\n" + ElementTip.bb(l.el, 16.0, true, side.top, true)
	return {"face": def_of(ctl, l.name), "mark": mark_of(ctl, l.name), "name": l.name, "end": "×%d" % l.last, "on": l.last > 0, "tip": tip, "foe": Match.of_seen(l), "far": faces.size() > 0}

# whose enemies stand under the line. With one partner their enemy's mine heads them, as yours does
func _far_head(ctl) -> Dictionary:
	var k: Array = ctl.far_foes()
	if k.size() > 1: return {"head": true, "name": "Facing your team", "end": "", "on": true, "tip": "Enemies facing your partners"}
	var side = ctl.st.sides[k[0]]
	return {"head": true, "glyph": "mine", "name": "Facing " + str(ctl.partner_name(k[0] / 2)), "end": "Lv %d" % side.mine, "on": side.mine > 0, "col": Players.text(k[0] / 2),
		"tip": "[b][color=#f0cf85]Enemy facing %s[/color][/b]\nGold mine level %d" % [_who(ctl, k[0]), side.mine]}

static func _who(ctl, k: int) -> String: return str(ctl.partner_name(k / 2)).replace("[", "[lb]")

# n of these lines, the most first. When there are more, those that are worth least together are left out, not the fewest.
# The best flyer always stays: who can't hit it has to know
static func _most(ctl, lines: Array, n: int) -> Array:
	var worth := func(l) -> float:
		var d = def_of(ctl, l.name)
		return INF if _lord(ctl, l.name) else maxf(1.0, l.last) * float(d.get("bounty", 10) if d != null else 1)
	if lines.size() > n:
		var by := {}
		for l in lines: by[l.name] = worth.call(l)
		lines.sort_custom(func(a, b): return by[a.name] > by[b.name])
		var fly: Array = lines.filter(func(l): return Match.of_seen(l).fly).slice(0, 1)
		lines = lines.slice(0, n)
		if fly.size() and not fly[0] in lines: lines[-1] = fly[0]
	lines.sort_custom(func(a, b): return a.last > b.last)
	return lines

# ---------- drawing them ----------
func _row(r: Dictionary) -> Control:
	if r.has("line"):
		var gap := Control.new()
		gap.name = "Line"
		gap.custom_minimum_size.y = UI.px(9)
		gap.mouse_filter = Control.MOUSE_FILTER_IGNORE
		gap.draw.connect(func(): gap.draw_rect(Rect2(0, roundf(gap.size.y / 2.0) - 1, gap.size.x, UI.px(1.5)), Color(Color(P.GOLD_LIGHT), 0.4)))
		return gap
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", UI.px(6))
	if r.has("tag"): h.set_meta("tag", r.tag)
	if r.has("marks"):
		h.mouse_filter = Control.MOUSE_FILTER_IGNORE
		for m in r.marks:
			var t := _icon(UI.icon_tex(m.icon), 20)
			t.modulate = Color(1, 1, 1, 0.55)
			tipped(self, t, m.tip, pad)
			h.add_child(t)
		return h
	if r.has("relic"): h.add_child(_icon(Icons.relic(r.relic, 40), 22))
	elif r.has("glyph") and glyph.is_valid():
		var g: Control = glyph.call(r.glyph)
		g.custom_minimum_size = Vector2.ONE * UI.px(22); g.mouse_filter = Control.MOUSE_FILTER_IGNORE
		h.add_child(g)
	elif r.has("icon"): h.add_child(_icon(UI.icon_tex(r.icon), 22))
	if r.has("foe"): h.add_child(Face.make(r.face, 1, shots, UI.px(_face), r.mark))
	if r.get("road", -1) >= 0: h.add_child(_icon(UI.icon_tex("road_%d" % r.road), 20))
	var n := UI.label(str(r.name), 15, r.get("col", P.TEXT if r.on else Color(MUTE)), "bold", 3)
	n.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	if r.has("head"): n.name = "Far"; n.clip_text = true; n.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS   # a partner's name can be long
	h.add_child(n)
	var e := UI.label(str(r.end), 15, Color(P.GOLD_LIGHT) if r.on else Color(MUTE), "bold", 3)
	e.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	e.custom_minimum_size.x = UI.px(34)
	h.add_child(e)
	tipped(self, h, r.tip, pad)
	if r.has("foe"):
		h.set_meta("foe", r.foe)
		for on in [h.mouse_entered, h.focus_entered]: on.connect(func(): _by = h; pointed = r.foe)
		for off in [h.mouse_exited, h.focus_exited, h.tree_exiting]: off.connect(func(): if _by == h: _by = null; pointed = {})
	return h

static func _icon(t: Texture2D, px: float) -> TextureRect:
	var x := TextureRect.new()
	x.texture = t; x.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; x.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	x.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	x.custom_minimum_size = Vector2.ONE * UI.px(px)
	x.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return x

# a thing on a list (its signals tip_wanted and tip_over) that says more under the mouse or the controller
static func tipped(list, c: Control, text: String, pad: bool) -> void:
	c.mouse_filter = Control.MOUSE_FILTER_PASS
	c.focus_mode = Control.FOCUS_ALL if pad else Control.FOCUS_NONE
	c.mouse_entered.connect(func(): list.tip_wanted.emit(c, text))
	c.mouse_exited.connect(func(): list.tip_over.emit(c))
	c.focus_entered.connect(func(): c.queue_redraw(); list.tip_wanted.emit(c, text))
	c.focus_exited.connect(func(): c.queue_redraw(); list.tip_over.emit(c))
	c.tree_exiting.connect(func(): list.tip_over.emit(c))
	c.draw.connect(func(): if c.has_focus(): c.draw_rect(Rect2(Vector2.ZERO, c.size).grow(2), Color(P.GOLD_LIGHT), false, 2.0))
