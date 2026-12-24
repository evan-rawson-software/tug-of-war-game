# The battle screen's two floating lists over the field (Evan, 2026-12-21: "move the bonuses to a floating menu in the
# top left of the battle/build screen. scouting can be on the top right under where the coins and income is currently
# displayed"; "i should be able to see my opponents gold mine level").
#   Bonuses   a row per faction or element with two or more different buildings: its mark, its name, how many of how
#             many the next step needs (gold once a step is on); the single ones are only marks underneath
#   Scouting  the enemy's gold mine level, the units it sent last round, the buildings a relic or event scouted
# Only a row takes the mouse (hovering it opens the HUD's tooltip) and a click on one still reaches the field behind it.
# With a controller the rows can hold the focus, which shows the same tooltip.
# While a card or a building of yours is pointed at or picked, a box to the left of the scouting rows says how its units fare
# against each enemy (matchups.gd): a sword for how hard they hit it, a shield for how well they hold up against it, nothing for
# no difference. Plus is good and green in both columns, minus bad and red. It is only drawn, outside the list's own box, so the
# list never moves for it.
extends PanelContainer

const UI := preload("res://godot/battle_ui/ui_skin.gd")
const P := preload("res://godot/ui/theme/palette.gd")
const Icons := preload("res://godot/ui/core/icons.gd")
const CT := preload("res://godot/ui/core/card_text.gd")
const ElementTip := preload("res://godot/ui/core/element_tip.gd")
const Match := preload("res://godot/battle_ui/matchups.gd")
const MUTE := "#b8ad99"
const MAX_ROWS := 9

signal tip_wanted(row: Control, text: String)
signal tip_over(row: Control)
signal resized_list

var kind := "bonuses"      # or "scouting"
var glyph: Callable        # makes a command glyph (battle_hud.gd Glyph): the gold mine's pick
var pad := false
var _box: VBoxContainer
var _sig := ""
var me := {}               # your building the enemies are compared with (matchups.gd), {} for none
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
	var sig := str(rows) + str(pad_mode) + str(UI.text_k)
	if sig == _sig: return
	_sig = sig
	pad = pad_mode
	for c in _box.get_children():
		_box.remove_child(c); c.queue_free()
	for r in rows: _box.add_child(_row(r))
	queue_redraw()

# ---------- good or bad against ----------
func compare(unit: Dictionary) -> void:
	if unit == me: return
	me = unit
	queue_redraw()

func _foes() -> Array:
	return _box.get_children().filter(func(r): return r.has_meta("foe") and not r.is_queued_for_deletion()) if _box != null else []

func _type_size() -> int:
	return UI.fs(15)

# how much room the box takes to the left of the list, 0 while there is none
func beside() -> float:
	return 0.0 if me.is_empty() or _foes().is_empty() else _col() * 2.0 + UI.px(12)

func _col() -> float:
	return UI.font("bold").get_string_size("+140%", HORIZONTAL_ALIGNMENT_LEFT, -1, _type_size()).x + UI.px(8)

# [{text, good}] of an enemy: how hard your units hit it, and how well they hold up against it
func fares(foe: Dictionary) -> Array:
	return [Match.deals(me, foe, _ring), Match.holds(me, foe, _ring)].map(func(m): return {"text": Match.words(m), "good": m > 1})

func _draw() -> void:
	if beside() <= 0: return
	var rows := _foes()
	var w := beside(); var col := _col(); var fs := _type_size()
	var font := UI.font("bold")
	var last: Control = rows.back()
	var pad_y := _box.position.y
	var box := Rect2(-w - UI.px(4), 0, w, minf(size.y, pad_y + last.position.y + last.size.y + UI.px(9)))
	draw_style_box(UI.box("glass", "", Vector4(10, 8, 12, 9)), box)
	var top: Control = _box.get_child(0)   # the mine's row: the sword and the shield sit beside it
	for i in 2:
		var cx := box.position.x + UI.px(6) + col * (i + 0.5)
		var px := UI.px(20)
		draw_texture_rect(UI.icon_tex(["s_dmg", "s_guard"][i]), Rect2(cx - px / 2.0, pad_y + top.position.y + (top.size.y - px) / 2.0, px, px), false)
		for r in rows:
			var x: Dictionary = fares(r.get_meta("foe"))[i]
			if x.text == "": continue
			var sz := font.get_string_size(x.text, HORIZONTAL_ALIGNMENT_LEFT, -1, fs)
			var at := Vector2(cx - sz.x / 2.0, pad_y + r.position.y + (r.size.y - sz.y) / 2.0 + font.get_ascent(fs))
			draw_string_outline(font, at, x.text, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, UI.px(3), Color(0.07, 0.05, 0.06, 0.95))
			draw_string(font, at, x.text, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, Match.colour(x.good))

# ---------- what the rows say ----------
func _bonus_rows(ctl) -> Array:
	var out := []
	var singles := []
	var pen = ctl.relic_marks(ctl.shown_side()).pennant
	if pen != null:
		var x: Dictionary = ctl.relic("r_pennant")
		out.append({"relic": "r_pennant", "name": x.name, "end": "+%d%%" % pen.pct, "on": pen.pct > 0, "tip": "[b][color=#f0cf85]%s[/color][/b]\n%s" % [x.name, x.short]})
	for l in ctl.bonus_lines(ctl.shown_side()):
		var ic: String = ("f_" if P.FCOL.has(l.tag) else "e_") + str(l.tag)
		if l.count < 2: singles.append({"icon": ic, "tip": l.tip})
		else: out.append({"icon": ic, "name": l.name, "end": "%d/%d" % [l.count, l.next], "on": l.level > 0, "tip": l.tip})
	if singles.size(): out.append({"marks": singles})
	return out

func _scout_rows(ctl) -> Array:
	var e: Dictionary = ctl.enemy_info()
	var out := [{"glyph": "mine", "name": "Enemy mine", "end": "Lv %d" % e.mine, "on": e.mine > 0,
		"tip": "[b][color=#f0cf85]Enemy gold mine[/color][/b]\n" + ("+%d gold per round" % e.mine_income if e.mine > 0 else ("No gold mines this battle" if ctl.foe().twists.has("veins") else "Not upgraded yet"))}]
	var seen: Array = ctl.seen_lines()
	seen.sort_custom(func(a, b): return a.last > b.last)
	for s in seen.slice(0, MAX_ROWS):
		var tip := "[b][color=#f0cf85]%s[/color][/b]   %s\n%d last round · %d on the lane" % [s.name, s.kind, s.last, s.lane]
		if s.dt != null: tip += "\n%s %s" % [UI.img("k_" + str(s.dt), 16), CT.dmg_tip(str(s.dt))]
		tip += "\n%s %s" % [UI.img("k_" + str(s.at), 16), CT.arm_tip(str(s.at))]
		if s.el != null: tip += "\n" + ElementTip.bb(s.el, 16.0, true, ctl.foe().top, true)
		out.append({"icon": "k_" + str(s.dt if s.dt != null else s.at), "icon2": "k_" + str(s.at), "icon3": "e_" + str(s.el) if s.el != null else "", "name": s.name, "end": "×%d" % s.last, "on": s.last > 0, "tip": tip, "foe": Match.of_seen(ctl, s)})
	for b in ctl.scouted():
		out.append({"icon": "f_" + str(b.def.faction), "name": b.def.name, "end": "Lv %d" % b.level, "on": true, "road": b.strip if ctl.riven() and b.def.kind == "spawner" else -1,
			"tip": "[b][color=#f0cf85]%s[/color][/b]%s" % [b.def.name, ("\n%s: %s" % [b.path, b.def.paths[b.path].name]) if b.path != null else ""]})
	return out

# ---------- drawing them ----------
func _row(r: Dictionary) -> Control:
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", UI.px(6))
	if r.has("marks"):
		h.mouse_filter = Control.MOUSE_FILTER_IGNORE
		for m in r.marks:
			var t := _icon(UI.icon_tex(m.icon), 20)
			t.modulate = Color(1, 1, 1, 0.55)
			_tipped(t, m.tip)
			h.add_child(t)
		return h
	if r.has("relic"): h.add_child(_icon(Icons.relic(r.relic, 40), 22))
	elif r.has("glyph") and glyph.is_valid():
		var g: Control = glyph.call(r.glyph)
		g.custom_minimum_size = Vector2.ONE * UI.px(22); g.mouse_filter = Control.MOUSE_FILTER_IGNORE
		h.add_child(g)
	elif r.has("icon"): h.add_child(_icon(UI.icon_tex(r.icon), 22))
	if r.has("icon2"): h.add_child(_icon(UI.icon_tex(r.icon2), 22))
	if r.get("icon3", "") != "": h.add_child(_icon(UI.icon_tex(r.icon3), 22))
	if r.get("road", -1) >= 0: h.add_child(_icon(UI.icon_tex("road_%d" % r.road), 20))
	var n := UI.label(str(r.name), 15, P.TEXT if r.on else Color(MUTE), "bold", 3)
	n.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(n)
	var e := UI.label(str(r.end), 15, Color(P.GOLD_LIGHT) if r.on else Color(MUTE), "bold", 3)
	e.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	e.custom_minimum_size.x = UI.px(34)
	h.add_child(e)
	_tipped(h, r.tip)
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

func _tipped(c: Control, text: String) -> void:
	c.mouse_filter = Control.MOUSE_FILTER_PASS
	c.focus_mode = Control.FOCUS_ALL if pad else Control.FOCUS_NONE
	c.mouse_entered.connect(func(): tip_wanted.emit(c, text))
	c.mouse_exited.connect(func(): tip_over.emit(c))
	c.focus_entered.connect(func(): c.queue_redraw(); tip_wanted.emit(c, text))
	c.focus_exited.connect(func(): c.queue_redraw(); tip_over.emit(c))
	c.tree_exiting.connect(func(): tip_over.emit(c))
	c.draw.connect(func(): if c.has_focus(): c.draw_rect(Rect2(Vector2.ZERO, c.size).grow(2), Color(P.GOLD_LIGHT), false, 2.0))
