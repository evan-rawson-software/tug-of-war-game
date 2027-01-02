# Co-op: what the other players have, under your own gold (Evan, 2026-12-23: "Yes, build it"). One wooden button for each: their
# commander's face in their colour (the ring under their units, and the line round their base), "Sam's base", and the key. Under the name
# stand their gold and income (Evan, 2026-12-27: "Show my opponents and allies gold and income"), and while building a house with how many
# buildings they still have to place and a tick once they are ready. In a fight two or three partners have one low line each, since the
# enemy's tower is under there: face, name, gold and income. A player who left is dim, with a crossed-out signal instead of the rest.
# Every base is on the field already, behind the team's tower (Evan, 2026-12-26); a press takes the view close to that one, and back
# (battle_screen.gd visit). plate() is the name over the console while you read a building of theirs.
# After the name, but not on the low lines of a fight: the element and the faction they picked for the tower (Evan, 2026-12-28: every player has their own).
# Left of it is a small button of its own, a deck of cards: their deck and relics (Evan, 2027-01-02: "In coop I should be able to see my allies
# deck and relics").
# Everything here comes from the battle every copy runs (st.sides) and the room's own list of who is ready and who left.
extends VBoxContainer

const UI := preload("res://godot/battle_ui/ui_skin.gd")
const P := preload("res://godot/ui/theme/palette.gd")
const Sim := preload("res://godot/sim/sim.gd")
const Coop := preload("res://godot/run/coop.gd")
const CUI := preload("res://godot/ui/core/commander_ui.gd")
const Keys := preload("res://godot/battle_ui/keys.gd")
const Lists := preload("res://godot/battle_ui/hud_lists.gd")
const Icons := preload("res://godot/ui/core/icons.gd")
const GoldLine := preload("res://godot/battle_ui/gold_line.gd")

signal picked(p: int)
signal deck_wanted(p: int)   # the button beside it: their deck and relics (team_deck.gd)
signal tip_wanted(row: Control, text: String)
signal tip_over(row: Control)

var width := 0.0      # the gold plate's, so the rows line up under it
var _sig := ""
var _money := {}      # player -> their gold_line.gd

func _init() -> void:
	name = "Partners"
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	alignment = BoxContainer.ALIGNMENT_BEGIN
	visible = false

# how many buildings a player still has to place: every one they brought stands once (Sim.usedUp), and those they picked up again
static func to_place(side) -> int:
	return side.loadout.filter(func(d): return not Sim.usedUp(side, d)).size() + side.stored.size()

# [{p, name, cmd, income, left, ready, away}], one for each other player
static func lines(ctl) -> Array:
	var out := []
	var team: Dictionary = ctl.net.battle_team() if ctl.net != null else {"ready": [], "away": []}
	for p in ctl.players():
		if 2 * p == ctl.me: continue
		var s = ctl.st.sides[2 * p]
		out.append({"p": p, "name": str(ctl.coop_names[p]) if p < ctl.coop_names.size() else "Player %d" % (p + 1), "cmd": s.cmd,
			"income": GoldLine.tip(ctl, s), "left": to_place(s), "tower": s.towerLvl, "el": s.towerEl, "fa": s.towerFa, "ready": p < team.ready.size() and bool(team.ready[p]),
			"away": p < team.away.size() and bool(team.away[p])})
	return out

func refresh(ctl, pad: bool) -> void:
	visible = ctl.players() > 1 and ctl.st.phase != "over"
	if not visible: _sig = ""; _money.clear(); return
	var build: bool = ctl.is_build()
	var ls := lines(ctl)
	var next := next_up(ctl)
	var sig := str([ls.map(func(l): return [l.p, l.name, l.away, l.income, l.tower, l.el, l.fa] + ([l.left, l.ready] if build else [])), build, pad, ctl.at, next, width, UI.k, UI.text_k, UI.boost])
	if sig == _sig: update(ctl); return
	_sig = sig
	_money.clear()
	var held := -1   # the button a controller is on keeps the focus
	var held_deck := -1
	for c in find_children("Partner*", "Control", true, false):
		if c.has_focus(): held = int(str(c.name).trim_prefix("Partner"))
	for c in find_children("Deck*", "Control", true, false):
		if c.has_focus(): held_deck = int(str(c.name).trim_prefix("Deck"))
	for c in get_children():
		remove_child(c); c.queue_free()
	add_theme_constant_override("separation", UI.px(3))
	custom_minimum_size.x = width
	var small: bool = not build and ls.size() > 1   # one low line each
	for l in ls:
		var on: bool = ctl.at == l.p
		var key: String = ("R3" if pad else Keys.label("Partner")) if l.p == next else ""
		var d := _deck_button(small)
		d.name = "Deck%d" % l.p
		# the two together are as wide as the gold plate; a low line has no room for that, so there the small button hangs out to the left
		var room := width if small else width - d.get_combined_minimum_size().x - UI.px(GAP)
		var r := _button(l, build, small, on, key, room)
		r.name = "Partner%d" % l.p
		if small: r.custom_minimum_size.x = width
		else: r.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		var h := HBoxContainer.new()
		h.add_theme_constant_override("separation", UI.px(GAP))
		h.mouse_filter = Control.MOUSE_FILTER_IGNORE
		h.add_child(d)
		h.add_child(r)
		add_child(h)
		Lists.tipped(self, d, "[b][color=%s]%s's[/color][/b] deck and relics" % [Coop.text_hex(l.p), l.name.replace("[", "[lb]")]
			+ ("" if pad or l.p != deck_of(ctl) else "  [color=#ffe08a](%s)[/color]" % Keys.label("TeamDeck")), pad)
		_pressed(d, false, deck_wanted.emit.bind(l.p), DECK_PAD)
		if pad and held_deck == l.p: d.grab_focus()
		Lists.tipped(self, r, _named(l) + ("\nThe AI plays for them." if l.away else "\n" + l.income) + _tower_line(l)
			+ "\n" + ("Back" if on else "Go to their base") + ("" if pad or key == "" else "  [color=#ffe08a](%s)[/color]" % key), pad)
		_pressed(r, on, picked.emit.bind(l.p))
		if pad and held == l.p: r.grab_focus()
	update(ctl)
	if not pad and is_inside_tree(): UI.mouse_again(self)

# their gold as it is now: bounties come in during a fight without a refresh
func update(ctl) -> void:
	for p in _money: _money[p].put(ctl, ctl.st.sides[2 * p])

# whose button the key belongs to now: the partner it goes to next, or the last one, from whom it goes back to you
static func next_up(ctl) -> int:
	var all := range(ctl.players()).filter(func(p): return 2 * p != ctl.me)
	return all[mini(all.find(ctl.at) + 1, all.size() - 1)]

# whose deck the key opens: the teammate's whose base the view is at, else the first one's
static func deck_of(ctl) -> int:
	return ctl.at if ctl.at >= 0 and 2 * ctl.at != ctl.me else (1 if ctl.me == 0 else 0)

const DECK_PAD := Vector4(4, 4, 4, 5)
func _deck_button(small: bool) -> PanelContainer:
	var box := PanelContainer.new()
	box.add_theme_stylebox_override("panel", UI.box("btn", "", DECK_PAD))
	var t := TextureRect.new()
	t.texture = Icons.glyph("deck", Color(P.TEXT), 64)
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	t.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	t.custom_minimum_size = Vector2.ONE * UI.px(20)
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	box.add_child(t)
	return box

static func _named(l: Dictionary) -> String:
	return "[b][color=%s]%s[/color][/b]" % [Coop.text_hex(l.p), l.name.replace("[", "[lb]")]

# it is pressed with the mouse, a finger, or a controller's A while it has the focus
func _pressed(c: PanelContainer, on: bool, act: Callable, pad := PAD) -> void:
	c.mouse_filter = Control.MOUSE_FILTER_STOP
	c.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	c.mouse_entered.connect(func(): c.add_theme_stylebox_override("panel", UI.box("btn", "sel" if on else "hover", pad)))
	c.mouse_exited.connect(func(): c.add_theme_stylebox_override("panel", UI.box("btn", "sel" if on else "", pad)))
	c.gui_input.connect(func(e: InputEvent):
		if (e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT and e.pressed) or e.is_action_pressed("ui_accept"):
			c.accept_event()
			UI.sfx("click")
			act.call())

# whose base is on show, over the console: their face, and the name in their colour
static func plate() -> PanelContainer:
	var p := UI.panel("slab", Vector4(12, 5, 36, 6)); p.name = "WhoseBase"
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	p.visible = false
	return p

static func name_plate(p: PanelContainer, ctl) -> void:
	p.visible = ctl.looking() and 2 * ctl.look != ctl.me
	if not p.visible: return
	var l := {"p": ctl.look, "name": ctl.partner_name(ctl.look), "cmd": ctl.shown_side().cmd, "away": false}
	var sig := str([l.p, l.name])
	if p.get_meta("sig", "") == sig: return
	p.set_meta("sig", sig)
	for c in p.get_children(): p.remove_child(c); c.queue_free()
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", UI.px(10))
	h.mouse_filter = Control.MOUSE_FILTER_IGNORE
	h.add_child(_face(l))
	var t := UI.label("%s's base" % l.name, 21, Coop.text(l.p), "display", 5)
	t.name = "Text"
	h.add_child(t)
	p.add_child(h)

const PAD := Vector4(6, 4, 8, 5)
const GAP := 3

# the room a label's words take: it doesn't know itself before it is on the screen
static func _text(l: Label) -> Vector2:
	return l.get_theme_font("font").get_string_size(l.text, HORIZONTAL_ALIGNMENT_LEFT, -1, l.get_theme_font_size("font_size")).ceil() + Vector2(1, 0)

func _button(l: Dictionary, build: bool, small: bool, on: bool, key: String, wide: float) -> PanelContainer:
	var box := PanelContainer.new()
	box.add_theme_stylebox_override("panel", UI.box("btn", "sel" if on else "", PAD))
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", UI.px(7))
	h.mouse_filter = Control.MOUSE_FILTER_IGNORE
	box.add_child(h)
	var face := _face(l, 28.0 if small else 40.0)
	h.add_child(face)
	if small:
		var who := _name_label(l)
		who.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		h.add_child(who)
		if not l.away: h.add_child(_gold(l))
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
	var nm := _name_label(l)
	top.add_child(nm)
	var of := UI.label("'s base", 17, P.TEXT, "bold", 4)
	of.name = "Of"
	top.add_child(of)
	var gap := Control.new()
	gap.mouse_filter = Control.MOUSE_FILTER_IGNORE
	gap.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	gap.custom_minimum_size.x = UI.px(6) if key != "" else 0.0
	top.add_child(gap)
	var took := _picks(top, l)
	var tag: Control = UI.label(key, 14, Color("#ffe08a"), "bold", 3) if key != "" else Control.new()
	tag.name = "Key"
	top.add_child(tag)
	var room := wide - UI.px(PAD.x + PAD.z + 40 + 7) - _text(of).x - (_text(tag).x + UI.px(7) if key != "" else 0.0) - took
	nm.custom_minimum_size.x = minf(_text(nm).x, floorf(room))
	var low := HBoxContainer.new()
	low.add_theme_constant_override("separation", UI.px(6))
	low.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.add_child(low)
	if l.away: low.custom_minimum_size.y = maxf(UI.px(22), UI.font("bold").get_height(UI.fs(17, "bold"))); return box
	low.add_child(_gold(l))
	if not build: return box
	var left := HBoxContainer.new()
	left.name = "ToPlace"
	left.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	left.alignment = BoxContainer.ALIGNMENT_END
	left.add_theme_constant_override("separation", UI.px(3))
	left.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if l.left: left.add_child(Mark.new("house", 15)); left.add_child(UI.label(str(l.left), 16, P.TEXT, "bold", 3))
	low.add_child(left)
	var t := Mark.new("ready", 21)
	t.name = "Ready"
	t.modulate.a = 1.0 if l.ready else 0.0
	face.add_child(t)   # on the corner of their face: the line under it has no room to spare
	t.position = face.custom_minimum_size - t.custom_minimum_size + Vector2.ONE * UI.px(3)
	return box

# what they picked for the tower, as beside your own tower's level. Returns the room it takes
static func _picks(h: Control, l: Dictionary) -> float:
	var w := 0.0
	for pic in [["Element", "e_", l.el], ["Faction", "f_", l.fa]]:
		if pic[2] == "": continue
		var t := TextureRect.new(); t.name = pic[0]
		t.texture = UI.icon_tex(pic[1] + pic[2])
		t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		t.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		t.custom_minimum_size = Vector2(UI.px(23), UI.px(19))
		t.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		t.mouse_filter = Control.MOUSE_FILTER_IGNORE
		h.add_child(t)
		w += t.custom_minimum_size.x
	return w

# "Tower Lv 3: Fire, Undead"
static func _tower_line(l: Dictionary) -> String:
	if l.tower == 0: return ""
	var of := [l.el, l.fa].filter(func(x): return x != "")
	return "\nTower Lv %d%s" % [l.tower, ": " + ", ".join(of) if of.size() else ""]

func _gold(l: Dictionary) -> Control:
	_money[l.p] = GoldLine.new()
	return _money[l.p]

static func _name_label(l: Dictionary) -> Label:
	var nm := UI.label(l.name, 17, Coop.text(l.p), "bold", 4)
	nm.name = "Name"
	nm.clip_text = true
	nm.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	return nm

static func _face(l: Dictionary, size := 34.0) -> Control:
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
	return f

# the small drawn marks: a frame in the player's colour round a face ("disc": no face, a run without commanders), a house
# (a building to place), the tick, a crossed-out signal, and the gold frame of the one looked at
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
			"ready":   # the tick on a dark disc, clear on a frame of any colour
				draw_circle(c, 12 * u, INK)
				draw_polyline(PackedVector2Array([c + Vector2(-6, 0) * u, c + Vector2(-1.5, 5) * u, c + Vector2(6.5, -5) * u]), P.GOOD, 3.6 * u, true)
			"gone":
				var at := c + Vector2(0, 6) * u
				for i in 3:
					var arc := PackedVector2Array()
					for k in 9: arc.append(at + Vector2.from_angle(deg_to_rad(-135 + k * 11.25)) * (1.0 + i * 5.0) * u)
					if i: _line(arc, 2.2 * u, Color("#f4ead2"))
					else: draw_circle(at, 2.4 * u, INK); draw_circle(at, 1.7 * u, Color("#f4ead2"))
				_line(PackedVector2Array([c + Vector2(-8, -8) * u, c + Vector2(8, 9) * u]), 2.6 * u, Color("#ff8a70"))
