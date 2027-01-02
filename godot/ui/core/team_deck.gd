# Co-op: a teammate's deck and relics (Evan, 2027-01-02: "In coop I should be able to see my allies deck and relics"). The deck window
# with their cards, in their colour and with their own numbers, their relics (and an Endless run's boons) in a row over them, and the team's
# counts under them. Only to look at: there is no button that changes anything. It opens from their name on the team strip (team_strip.gd)
# and, in a battle, from the button beside theirs under your gold (partner_rows.gd). Your own deck is the Deck button's.
# With two or three teammates their faces stand at the top right, to go from one to the next (LB and RB, Q and E).
# What it shows comes with every view of the run (coop.gd seen); main.gd refreshes it when one comes in, and it changes only if theirs did.
extends "res://godot/ui/core/deck_window.gd"

const Coop := preload("res://godot/run/coop.gd")
const CUI := preload("res://godot/ui/core/commander_ui.gd")
const Players := preload("res://godot/run/player_colors.gd")
const Theme_ := preload("res://godot/ui/theme/ui_theme.gd")
const Keys := preload("res://godot/battle_ui/keys.gd")
const FACE := 54

var who := -1
var _sig := 0
var _title: Label
var _face: Control
var _faces := {}          # player -> their button, with more than one teammate

func show_player(p: int) -> void:
	who = p
	name = "TeamDeck"
	build()

func _of() -> Dictionary: return main.run.coop.decks[who]
func _looking() -> bool: return true
func _whose() -> int: return Players.of(who, main.run.coop.n)

# a player's face in their colour; a disc of it in a run without commanders
static func face(c: Dictionary, p: int, px: int) -> Control:
	var led = CUI.GD.commander(c.leaders[p]) if c.leaders[p] != null else null
	var f := Control.new()
	f.custom_minimum_size = Vector2(px, px)
	f.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	f.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if led != null:
		var pic: Control = CUI.face(led, px)
		pic.tooltip_text = ""; pic.mouse_filter = Control.MOUSE_FILTER_IGNORE
		f.add_child(Kit.full(pic))
	var ring := Panel.new()
	ring.add_theme_stylebox_override("panel", Theme_.flat(Color.TRANSPARENT, 6, Coop.color(p), 4, 0) if led != null else Theme_.flat(Coop.color(p), px / 2, Color("#120d12"), 3, 0))
	ring.mouse_filter = Control.MOUSE_FILTER_IGNORE
	f.add_child(Kit.full(ring))
	return f

func _heading(top: HBoxContainer) -> void:
	var c: Dictionary = main.run.coop
	_face = Control.new()
	_face.custom_minimum_size = Vector2(FACE, FACE)
	_face.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	top.add_child(_face)
	_title = Kit.label("", "Heading")
	_title.name = "Whose"
	_title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_title.clip_text = true
	_title.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	top.add_child(_title)
	if c.n < 3: return
	var h := Kit.hbox(14)
	h.name = "Faces"
	for p in c.n:
		if p == c.me: continue
		var b := Kit.btn("", "clear", _go_to.bind(p))
		b.name = "Face%d" % p
		b.custom_minimum_size = Vector2(FACE, FACE)
		b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		b.tooltip_text = str(c.names[p])
		b.add_child(Kit.full(face(c, p, FACE)))
		_faces[p] = b
		h.add_child(b)
	Kit.pad_badge(_faces.values()[0], "prev"); Kit.pad_badge(_faces.values()[-1], "next")
	top.add_child(h)
	top.add_child(Kit.spacer(10))

func _heading_now() -> void:
	var c: Dictionary = main.run.coop
	_title.text = "%s's deck" % c.names[who]
	_title.add_theme_color_override("font_color", Coop.text(who))
	for x in _face.get_children(): _face.remove_child(x); x.queue_free()
	_face.add_child(Kit.full(face(c, who, FACE)))
	_face.modulate.a = 0.5 if c.away[who] else 1.0   # the AI plays for them, as on the strip
	for p in _faces:
		_faces[p].modulate.a = (1.0 if p == who else 0.55) * (0.6 if c.away[p] else 1.0)
		for x in _faces[p].get_children(): if x.name == "Mark": _faces[p].remove_child(x); x.queue_free()
		if p == who:
			var m := Panel.new(); m.name = "Mark"
			m.add_theme_stylebox_override("panel", Theme_.flat(Color.TRANSPARENT, 9, Color("#ffd86a"), 3, 0))
			m.mouse_filter = Control.MOUSE_FILTER_IGNORE
			_faces[p].add_child(Kit.full(m))
			m.offset_left = -6; m.offset_top = -6; m.offset_right = 6; m.offset_bottom = 6

func _now() -> int:
	var c: Dictionary = main.run.coop
	return hash([who, c.names[who], c.decks[who], c.away])

func _fill(sel := "") -> void:
	_sig = _now()
	_heading_now()
	super(sel)

# ---------- keeping up ----------
func _go_to(p: int) -> void:
	if p == who: return
	who = p
	_on = ""
	_fill()
	_focus_back()

# a view of the run came in: theirs, or who is here, may have changed
func refresh() -> void:
	if main.run.get("coop") == null or who >= main.run.coop.n: close(); return
	if _now() == _sig: return
	var f := get_viewport().gui_get_focus_owner()
	var had: bool = f != null and _left.is_ancestor_of(f)
	_fill(deck.key())
	if had: _focus_back()

func _focus_back() -> void:
	if (GameSettings.pad_mode or main.kbd_mode) and main.top_overlay() == self: default_focus().grab_focus()

func handle(e: InputEvent) -> bool:
	if e is InputEventKey and e.pressed and not e.echo and Keys.of(e) == Keys.KEY.TeamDeck: close(); return true
	var step := 1 if e.is_action_pressed("tow_tab_next") else (-1 if e.is_action_pressed("tow_tab_prev") else 0)
	if step == 0 or _faces.is_empty(): return false
	var all: Array = _faces.keys()
	_go_to(all[posmod(all.find(who) + step, all.size())])
	return true
