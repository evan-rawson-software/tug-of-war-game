# Co-op: the way to the other players' bases, and what they have, under your own gold (Evan, 2026-12-23: "Yes, build it", and
# "Build that" to looking at a partner's base). One wooden button for each, like the others you can press: their commander's face in
# their colour (the ring under their units), "Sam's base", and the key that opens it. While building, their gold, a house for every
# building they still have to place, and a tick once they are ready stand under the name. In a fight one partner keeps the name; two
# or three stand side by side with only the face and an eye, since the enemy's tower is under there. A player who left is dim, with a
# crossed-out signal instead of the rest. Until 2026-12-24 it was a dark row with a tiny eye and no name, and nobody found it (Evan:
# "wasn't sure how to see my allys base").
# Pressing one shows that player's base in the place of yours, to look at only. Pressing it again, Esc or B goes back. plate() is
# the name over the console meanwhile.
# mates_row() is another thing the team shares: what the tower's element would bring each partner's count to, in the boxes of that pick.
# Everything here comes from the battle every copy runs (st.sides) and the room's own list of who is ready and who left.
extends VBoxContainer

const UI := preload("res://godot/battle_ui/ui_skin.gd")
const CT := preload("res://godot/ui/core/card_text.gd")
const P := preload("res://godot/ui/theme/palette.gd")
const Sim := preload("res://godot/sim/sim.gd")
const Coop := preload("res://godot/run/coop.gd")
const CUI := preload("res://godot/ui/core/commander_ui.gd")
const Keys := preload("res://godot/battle_ui/keys.gd")
const HOUSES := 4   # with more to place than this, one house and the number

signal picked(p: int)
signal tip_wanted(row: Control, text: String)
signal tip_over(row: Control)

var width := 0.0      # the gold plate's, so the rows line up under it
var _sig := ""

func _init() -> void:
	name = "Partners"
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	alignment = BoxContainer.ALIGNMENT_BEGIN
	visible = false

# how many buildings a player still has to place: every one they brought stands once (Sim.usedUp), and those they picked up again
static func to_place(side) -> int:
	return side.loadout.filter(func(d): return not Sim.usedUp(side, d)).size() + side.stored.size()

# [{p, name, cmd, gold, left, ready, away}], one for each other player
static func lines(ctl) -> Array:
	var out := []
	var team: Dictionary = ctl.net.battle_team() if ctl.net != null else {"ready": [], "away": []}
	for p in ctl.players():
		if 2 * p == ctl.me: continue
		var s = ctl.st.sides[2 * p]
		out.append({"p": p, "name": str(ctl.coop_names[p]) if p < ctl.coop_names.size() else "Player %d" % (p + 1), "cmd": s.cmd,
			"gold": roundi(s.gold), "left": to_place(s), "ready": p < team.ready.size() and bool(team.ready[p]),
			"away": p < team.away.size() and bool(team.away[p])})
	return out

func refresh(ctl, pad: bool) -> void:
	visible = ctl.players() > 1 and ctl.st.phase != "over"
	if not visible: return
	var build: bool = ctl.is_build()
	var ls := lines(ctl)
	var next := next_up(ctl)
	var sig := str([ls.map(func(l): return [l.p, l.name, l.away] + ([l.gold, l.left, l.ready] if build else [])), build, pad, ctl.look, next, width, UI.k, UI.text_k, UI.boost, Coop.hex(0)])
	if sig == _sig: return
	_sig = sig
	var held := -1   # the button a controller is on keeps the focus
	for c in find_children("Partner*", "Control", true, false):
		if c.has_focus(): held = int(str(c.name).trim_prefix("Partner"))
	for c in get_children():
		remove_child(c); c.queue_free()
	add_theme_constant_override("separation", UI.px(3))
	custom_minimum_size.x = width
	var small: bool = not build and ls.size() > 1   # faces only, side by side
	var faces: HBoxContainer = null
	if small:
		faces = HBoxContainer.new()
		faces.add_theme_constant_override("separation", UI.px(3))
		faces.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(faces)
	for l in ls:
		var on: bool = ctl.look == l.p
		var key: String = ("R3" if pad else Keys.label("Partner")) if l.p == next else ""
		var r := _button(l, build, small, on, key)
		r.name = "Partner%d" % l.p
		r.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		(faces if small else self).add_child(r)
		_tipped(r, _named(l) + ("\nThe AI plays for them." if l.away else "")
			+ "\n" + ("Back to your base" if on else "See their base") + ("" if pad or key == "" else "  [color=#ffe08a](%s)[/color]" % key), pad)
		_pressed(r, l.p, on)
		if pad and held == l.p: r.grab_focus()
	if not pad and is_inside_tree(): UI.mouse_again(self)

# whose button the key belongs to now: the partner it goes to next, or the last one, from whom it goes back to you
static func next_up(ctl) -> int:
	var all := range(ctl.players()).filter(func(p): return 2 * p != ctl.me)
	return all[mini(all.find(ctl.look) + 1, all.size() - 1)]

static func _named(l: Dictionary) -> String:
	return "[b][color=%s]%s[/color][/b]" % [Coop.hex(l.p), l.name.replace("[", "[lb]")]

# it is pressed with the mouse, a finger, or a controller's A while it has the focus
func _pressed(c: PanelContainer, p: int, on: bool) -> void:
	c.mouse_filter = Control.MOUSE_FILTER_STOP
	c.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	c.mouse_entered.connect(func(): c.add_theme_stylebox_override("panel", UI.box("btn", "sel" if on else "hover", PAD)))
	c.mouse_exited.connect(func(): c.add_theme_stylebox_override("panel", UI.box("btn", "sel" if on else "", PAD)))
	c.gui_input.connect(func(e: InputEvent):
		if (e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT and e.pressed) or e.is_action_pressed("ui_accept"):
			c.accept_event()
			UI.sfx("click")
			picked.emit(p))

# whose base is on show, over the console: their face, and the name in their colour
static func plate() -> PanelContainer:
	var p := UI.panel("slab", Vector4(12, 5, 36, 6)); p.name = "WhoseBase"
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	p.visible = false
	return p

static func name_plate(p: PanelContainer, ctl) -> void:
	p.visible = ctl.looking()
	if not p.visible: return
	var l := {"p": ctl.look, "name": ctl.partner_name(ctl.look), "cmd": ctl.shown_side().cmd, "away": false}
	var sig := str([l.p, l.name, Coop.hex(l.p)])
	if p.get_meta("sig", "") == sig: return
	p.set_meta("sig", sig)
	for c in p.get_children(): p.remove_child(c); c.queue_free()
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", UI.px(10))
	h.mouse_filter = Control.MOUSE_FILTER_IGNORE
	h.add_child(_face(l))
	var t := UI.label("%s's base" % l.name, 21, Coop.color(l.p), "display", 5)
	t.name = "Text"
	h.add_child(t)
	p.add_child(h)

const PAD := Vector4(6, 4, 8, 5)

# the room a label's words take: it doesn't know itself before it is on the screen
static func _text(l: Label) -> Vector2:
	return l.get_theme_font("font").get_string_size(l.text, HORIZONTAL_ALIGNMENT_LEFT, -1, l.get_theme_font_size("font_size")).ceil() + Vector2(1, 0)

func _button(l: Dictionary, build: bool, small: bool, on: bool, key: String) -> PanelContainer:
	var box := PanelContainer.new()
	box.add_theme_stylebox_override("panel", UI.box("btn", "sel" if on else "", PAD))
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", UI.px(7))
	h.mouse_filter = Control.MOUSE_FILTER_IGNORE
	box.add_child(h)
	if small: h.alignment = BoxContainer.ALIGNMENT_CENTER
	h.add_child(_face(l, false, 34.0 if small or not build else 40.0))
	if small:
		h.add_child(Mark.new("eye", 22))
		return box
	var v := VBoxContainer.new()
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	v.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	v.add_theme_constant_override("separation", 0)
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	h.add_child(v)
	var top := HBoxContainer.new()
	top.add_theme_constant_override("separation", 0)
	top.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.add_child(top)
	# a long name gives way, "'s base" never does
	var nm := UI.label(l.name, 17, Coop.color(l.p).lightened(0.25), "bold", 4)
	nm.name = "Name"
	nm.clip_text = true
	nm.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	top.add_child(nm)
	var of := UI.label("'s base", 17, P.TEXT, "bold", 4)
	of.name = "Of"
	top.add_child(of)
	var gap := Control.new()
	gap.mouse_filter = Control.MOUSE_FILTER_IGNORE
	gap.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	gap.custom_minimum_size.x = UI.px(6) if key != "" else 0.0
	top.add_child(gap)
	var tag: Control = UI.label(key, 14, Color("#ffe08a"), "bold", 3) if key != "" else Control.new()
	tag.name = "Key"
	top.add_child(tag)
	var room := width - UI.px(PAD.x + PAD.z + 40 + 7) - _text(of).x - (_text(tag).x + UI.px(7) if key != "" else 0.0)
	nm.custom_minimum_size.x = minf(_text(nm).x, floorf(room))
	if not build: return box
	var low := HBoxContainer.new()
	low.add_theme_constant_override("separation", UI.px(5))
	low.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var g := UI.label(CT.whole(l.gold), 17, Color(P.GOLD_LIGHT), "bold", 3)
	low.custom_minimum_size.y = maxf(UI.px(22), _text(g).y)
	v.add_child(low)
	if l.away: g.free(); return box
	var coin := TextureRect.new()
	coin.texture = UI.icon_tex("coin")
	coin.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; coin.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	coin.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	coin.custom_minimum_size = Vector2.ONE * UI.px(18)
	coin.mouse_filter = Control.MOUSE_FILTER_IGNORE
	low.add_child(coin)
	g.name = "Gold"
	g.custom_minimum_size.x = roundi(3.15 * UI.fs(17, "bold"))   # "12,340": the houses don't move as the gold changes
	low.add_child(g)
	var left := HBoxContainer.new()
	left.name = "ToPlace"
	left.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	left.add_theme_constant_override("separation", UI.px(3))
	left.mouse_filter = Control.MOUSE_FILTER_IGNORE
	for i in (1 if l.left > HOUSES else l.left): left.add_child(Mark.new("house", 15))
	if l.left > HOUSES: left.add_child(UI.label(str(l.left), 16, P.TEXT, "bold", 3))
	low.add_child(left)
	var t := Mark.new("tick", 21)
	t.name = "Ready"
	t.modulate.a = 1.0 if l.ready else 0.0   # its place is kept
	low.add_child(t)
	return box

# ---------- the tower's pick: what it brings each partner's count to, at the foot of its box (battle_hud.gd _tower_refresh) ----------
static func mates_row() -> HBoxContainer:
	var h := HBoxContainer.new(); h.name = "Mates"
	h.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	h.grow_vertical = Control.GROW_DIRECTION_BEGIN
	h.offset_bottom = -UI.px(6)
	h.alignment = BoxContainer.ALIGNMENT_CENTER
	h.add_theme_constant_override("separation", UI.px(7))
	h.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return h

# ms: battle_controller.gd mates(). A disc in the player's colour, and the two numbers, gold where a bonus switches on; for two or three
# partners the boxes only have room for what it comes to (tight: seven or eight boxes, narrower ones)
static func fill_mates(h: HBoxContainer, ms: Array, ctl, tight := false) -> void:
	var sig := str([ms, Coop.hex(0)])
	if h.get_meta("sig", "") == sig: return
	h.set_meta("sig", sig)
	for c in h.get_children(): h.remove_child(c); c.queue_free()
	for m in ms:
		var one := HBoxContainer.new(); one.name = "Mate%d" % m.p
		one.add_theme_constant_override("separation", UI.px(2))
		one.mouse_filter = Control.MOUSE_FILTER_IGNORE
		one.add_child(Mark.new("disc", 13, Coop.color(m.p)))
		one.add_child(UI.label("%d\u00a0→\u00a0%d" % [m.from, m.to] if ms.size() < 2 else "→\u00a0%d" % m.to if ms.size() < 3 else ("%d" if tight else "→%d") % m.to, 14.5, Color("#ffd76a") if m.on else Color("#b8ad99"), "bold", 2))
		h.add_child(one)

static func _face(l: Dictionary, eye := false, size := 34.0) -> Control:
	var px := UI.px(size)
	var f := Control.new()
	f.custom_minimum_size = Vector2.ONE * px
	f.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	f.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if l.cmd != null:
		var pic: Control = CUI.face(l.cmd, px)
		pic.tooltip_text = ""
		pic.mouse_filter = Control.MOUSE_FILTER_IGNORE
		if l.away: pic.modulate = Color(0.6, 0.6, 0.65, 0.8)
		f.add_child(pic)
	var ring := Mark.new("ring" if l.cmd != null else "disc", size, Coop.color(l.p))
	if l.away: ring.modulate.a = 0.6
	f.add_child(ring)
	if l.away: f.add_child(Mark.new("gone", size))
	if eye:
		var m := Mark.new("eye", 17)
		m.position = Vector2.ONE * px - m.size + Vector2(UI.px(4), UI.px(3))
		f.add_child(m)
	return f

func _tipped(c: Control, text: String, pad: bool) -> void:
	c.mouse_filter = Control.MOUSE_FILTER_PASS
	c.focus_mode = Control.FOCUS_ALL if pad else Control.FOCUS_NONE
	c.mouse_entered.connect(func(): tip_wanted.emit(c, text))
	c.mouse_exited.connect(func(): tip_over.emit(c))
	c.focus_entered.connect(func(): c.queue_redraw(); tip_wanted.emit(c, text))
	c.focus_exited.connect(func(): c.queue_redraw(); tip_over.emit(c))
	c.tree_exiting.connect(func(): tip_over.emit(c))
	c.draw.connect(func(): if c.has_focus(): c.draw_rect(Rect2(Vector2.ZERO, c.size).grow(2), Color(P.GOLD_LIGHT), false, 2.0))

# the small drawn marks: a frame in the player's colour round a face ("disc": no face, a run without commanders), a house
# (a building to place), the tick, a crossed-out signal, an eye (press to look), and the gold frame of the one looked at
class Mark extends Control:
	var kind := ""
	var col := Color.WHITE
	const INK := Color(0.06, 0.03, 0.02, 0.9)
	func _init(k: String, px: float, c := Color.WHITE) -> void:
		kind = k; col = c
		custom_minimum_size = Vector2.ONE * UI.px(px)
		size = custom_minimum_size
		size_flags_vertical = Control.SIZE_SHRINK_CENTER
		mouse_filter = Control.MOUSE_FILTER_IGNORE
	func _line(pts: PackedVector2Array, w: float, c: Color) -> void:
		draw_polyline(pts, INK, w + 3.0, true)
		draw_polyline(pts, c, w, true)
	func _draw() -> void:
		var u := minf(size.x, size.y) / 24.0
		var c := size / 2.0
		match kind:
			"ring":
				var w := 2.6 * u
				draw_rect(Rect2(Vector2.ZERO, size).grow(-0.5), INK, false, w + 2.0)
				draw_rect(Rect2(Vector2.ZERO, size).grow(-w / 2.0 - 0.5), col, false, w)
			"disc":
				draw_circle(c, 11 * u, INK)
				draw_circle(c, 9 * u, col)
			"house":
				var pts := PackedVector2Array([c + Vector2(0, -10) * u, c + Vector2(10, -1) * u, c + Vector2(7, -1) * u, c + Vector2(7, 9) * u, c + Vector2(-7, 9) * u, c + Vector2(-7, -1) * u, c + Vector2(-10, -1) * u])
				var o := PackedVector2Array(pts); o.append(pts[0])
				draw_polyline(o, INK, 3.0, true)
				draw_colored_polygon(pts, Color("#f4ead2"))
			"sel": draw_rect(Rect2(Vector2.ZERO, size).grow(2.5), Color(P.GOLD_LIGHT), false, 3.0)
			"eye":
				var lid := PackedVector2Array()
				for i in 13: lid.append(c + Vector2(-11 + i * 22.0 / 12, -7.5 * sin(PI * i / 12.0)) * u)
				for i in range(1, 12): lid.append(c + Vector2(11 - i * 22.0 / 12, 7.5 * sin(PI * i / 12.0)) * u)
				var edge := PackedVector2Array(lid); edge.append(lid[0])
				draw_polyline(edge, INK, 4.0, true)
				draw_colored_polygon(lid, Color("#f4ead2"))
				draw_circle(c, 4.6 * u, Color("#2a1806"))
			"tick":
				_line(PackedVector2Array([c + Vector2(-8, 0) * u, c + Vector2(-2.5, 6.5) * u, c + Vector2(8.5, -7) * u]), 3.6 * u, P.GOOD)
			"gone":
				var at := c + Vector2(0, 6) * u
				for i in 3:
					var arc := PackedVector2Array()
					for k in 9: arc.append(at + Vector2.from_angle(deg_to_rad(-135 + k * 11.25)) * (1.0 + i * 5.0) * u)
					if i: _line(arc, 2.2 * u, Color("#f4ead2"))
					else: draw_circle(at, 2.4 * u, INK); draw_circle(at, 1.7 * u, Color("#f4ead2"))
				_line(PackedVector2Array([c + Vector2(-8, -8) * u, c + Vector2(8, 9) * u]), 2.6 * u, Color("#ff8a70"))
