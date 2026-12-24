# Co-op: what the other players have, under your own gold (Evan, 2026-12-23: "Yes, build it"). While building, one row for
# each: their commander's face in their colour (the ring under their units), their gold, a house for every building they
# still have to place, and a tick once they are ready. In a fight only the faces stay, side by side: whose colour is whose.
# A player who left is dim, with a crossed-out signal instead of the rest. No words: the name is in the tooltip.
# Pressing one shows that player's base in the place of yours, to look at only (Evan, 2026-12-23: "Build that"); an eye on the
# face says so. Pressing it again, Esc or B goes back. plate() is the name over the console meanwhile.
# Everything here comes from the battle every copy runs (st.sides) and the room's own list of who is ready and who left.
extends VBoxContainer

const UI := preload("res://godot/battle_ui/ui_skin.gd")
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

# how many buildings a player still has to place: every one they brought stands once (Sim.usedUp), and any they are moving
static func to_place(side) -> int:
	return side.loadout.filter(func(d): return not Sim.usedUp(side, d)).size() + Sim.heldOf(side).size()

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
	var sig := str([ls.map(func(l): return [l.p, l.name, l.away] + ([l.gold, l.left, l.ready] if build else [])), build, pad, ctl.look, width, UI.k, UI.text_k, UI.boost, Coop.hex(0)])
	if sig == _sig: return
	_sig = sig
	var held := -1   # the row a controller is on keeps the focus
	for c in find_children("Partner*", "Control", true, false):
		if c.has_focus(): held = int(str(c.name).trim_prefix("Partner"))
	for c in get_children():
		remove_child(c); c.queue_free()
	add_theme_constant_override("separation", UI.px(3))
	custom_minimum_size.x = width
	var faces := HBoxContainer.new()
	faces.alignment = BoxContainer.ALIGNMENT_END
	faces.add_theme_constant_override("separation", UI.px(5))
	faces.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if build: faces.free()
	else: add_child(faces)
	for l in ls:
		var r: Control = _row(l) if build else _face(l, true)
		r.name = "Partner%d" % l.p
		(self if build else faces).add_child(r)
		var on: bool = ctl.look == l.p
		if on and r is PanelContainer: r.add_theme_stylebox_override("panel", UI.box("glass", "sel", Vector4(5, 3, 9, 3)))
		elif on: r.add_child(Mark.new("sel", 34))
		_tipped(r, _named(l) + ("\nLeft the game. The AI builds for them." if l.away else "")
			+ "\n" + ("Back to your base" if on else "See their base") + ("" if pad else "  [color=#ffe08a](%s)[/color]" % Keys.label("Partner")), pad)
		_pressed(r, l.p)
		if pad and held == l.p: r.grab_focus()

static func _named(l: Dictionary) -> String:
	return "[b][color=%s]%s[/color][/b]" % [Coop.hex(l.p), l.name.replace("[", "[lb]")]

# a row is a button: the mouse, a finger, or a controller's A on the one with the focus
func _pressed(c: Control, p: int) -> void:
	c.mouse_filter = Control.MOUSE_FILTER_STOP
	c.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	c.mouse_entered.connect(func(): c.modulate = Color(1.22, 1.18, 1.08))
	c.mouse_exited.connect(func(): c.modulate = Color.WHITE)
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

func _row(l: Dictionary) -> Control:
	var box := PanelContainer.new()
	box.add_theme_stylebox_override("panel", UI.box("glass", "", Vector4(5, 3, 9, 3)))
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", UI.px(6))
	h.mouse_filter = Control.MOUSE_FILTER_IGNORE
	box.add_child(h)
	h.add_child(_face(l, true))
	if l.away: return box
	var coin := TextureRect.new()
	coin.texture = UI.icon_tex("coin")
	coin.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; coin.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	coin.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	coin.custom_minimum_size = Vector2.ONE * UI.px(19)
	coin.mouse_filter = Control.MOUSE_FILTER_IGNORE
	h.add_child(coin)
	var g := UI.label(str(l.gold), 18, Color(P.GOLD_LIGHT), "bold", 3)
	g.name = "Gold"
	g.custom_minimum_size.x = roundi(2.35 * UI.fs(18, "bold"))   # four digits: the houses don't move as the gold changes
	h.add_child(g)
	var left := HBoxContainer.new()
	left.name = "ToPlace"
	left.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	left.add_theme_constant_override("separation", UI.px(3))
	left.mouse_filter = Control.MOUSE_FILTER_IGNORE
	for i in (1 if l.left > HOUSES else l.left): left.add_child(Mark.new("house", 15))
	if l.left > HOUSES: left.add_child(UI.label(str(l.left), 16, P.TEXT, "bold", 3))
	h.add_child(left)
	var t := Mark.new("tick", 22)
	t.name = "Ready"
	t.modulate.a = 1.0 if l.ready else 0.0   # its place is kept
	h.add_child(t)
	return box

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
