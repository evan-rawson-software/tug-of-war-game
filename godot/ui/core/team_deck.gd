# Co-op: a teammate's deck and relics (Evan, 2027-01-02: "In coop I should be able to see my allies deck and relics"). The deck window
# with their cards, in their colour and with their own numbers, their relics (and an Endless run's boons) in a row over them, and the team's
# counts under them. Only to look at: there is no button that changes anything. It opens from their name on the team strip (team_strip.gd)
# and, in a battle, from the button beside theirs under your gold (partner_rows.gd). Your own deck is the Deck button's.
# With two or three teammates their faces stand at the top right, to go from one to the next (LB and RB, Q and E).
# What it shows comes with every view of the run (coop.gd seen); main.gd refreshes it when one comes in, and it changes only if theirs did.
extends "res://godot/ui/core/deck_window.gd"

const RelicFrame := preload("res://godot/ui/core/relic_frame.gd")
const Coop := preload("res://godot/run/coop.gd")
const CUI := preload("res://godot/ui/core/commander_ui.gd")
const Players := preload("res://godot/run/player_colors.gd")
const BoonUI := preload("res://godot/ui/core/boon_ui.gd")
const Theme_ := preload("res://godot/ui/theme/ui_theme.gd")
const Keys := preload("res://godot/battle_ui/keys.gd")
const SLOT := 60      # a relic's side,
const SMALL := 43     # and with more than one row of those holds (a long Endless run): two rows
const FACE := 54

var who := -1
var _sig := 0
var _title: Label
var _face: Control
var _faces := {}          # player -> their button, with more than one teammate
var _relics: HFlowContainer
var _ids: Array = []      # what the row shows: "boon vigor", "r_lone"
var _on := ""             # the one chosen, "" while a building is

func show_player(p: int) -> void:
	who = p
	name = "TeamDeck"
	build()

func _their() -> Dictionary: return main.run.coop.decks[who]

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
	var their := _their()
	var c: Dictionary = main.run.coop
	_sig = _now()
	_heading_now()
	for x in _left.get_children():
		_left.remove_child(x)
		x.queue_free()
	_row_of_relics(their)
	_row = Kit.hbox(0)
	_row.alignment = BoxContainer.ALIGNMENT_CENTER
	_row.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_left.add_child(_row)
	if not _on in _ids: _on = ""
	if not their.pool.any(func(e): return e.key == sel): sel = ""
	if sel == "" and _on == "":
		if their.pool.size(): sel = their.pool[0].key
		elif _ids.size(): _on = _ids[0]
	deck = DeckView.new()
	deck.other = func(box: Container): if _on != "": _sheet(box, _on)
	deck.shown.connect(func(i: int):
		if i >= 0 and i == deck.sel: _on = ""
		_marks())
	deck.build(main, {"run": their, "whose": Players.of(who, c.n), "inspector": _side, "room": ROOM, "width": 176, "sel": sel})
	deck.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_row.add_child(deck)
	_counts = TeamCounts.new().setup(main.run, ROOM)
	_counts.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	_counts.follow(deck)
	_left.add_child(_counts)
	if _on != "": deck._show(-1)   # its columns light up too

# ---------- their relics ----------
# as the top bar shows yours. The row keeps its place while they have none, so nothing moves when the first one comes
func _row_of_relics(their: Dictionary) -> void:
	_ids = BoonUI.owned(their).map(func(id): return "boon " + id) + their.relics
	_relics = HFlowContainer.new()
	_relics.name = "Relics"
	_relics.custom_minimum_size = Vector2(ROOM, SLOT)
	_relics.alignment = FlowContainer.ALIGNMENT_CENTER
	var many: bool = _ids.size() * (SLOT + 8) - 8 > ROOM
	var px := SMALL if many else SLOT
	_relics.add_theme_constant_override("h_separation", 4 if many else 8); _relics.add_theme_constant_override("v_separation", 4)
	for id: String in _ids:
		var boon := id.trim_prefix("boon ") if id.begins_with("boon ") else ""
		var b := Kit.btn("", "clear")
		b.custom_minimum_size = Vector2(px, px)
		b.name = id
		var back := Panel.new()
		back.name = "Slot"
		back.mouse_filter = Control.MOUSE_FILTER_IGNORE
		b.add_child(Kit.full(back))
		if boon == "": b.add_child(Kit.full(RelicFrame.token(id, px)))
		else:
			var ic := Kit.icon(Icons.boon(boon, 96), px - 8)
			b.add_child(Kit.full(ic))
			ic.offset_left = 4; ic.offset_top = 4; ic.offset_right = -4; ic.offset_bottom = -4
			BoonUI.count(ic, BoonUI.have(their, boon))
		b.mouse_entered.connect(_peek.bind(id))
		b.mouse_exited.connect(func(): deck._show(deck.sel))
		b.focus_entered.connect(func(): if GameSettings.pad_mode or main.kbd_mode: _choose(id))
		b.pressed.connect(_choose.bind(id))
		_relics.add_child(b)
	if _ids.is_empty():
		var none := Panel.new()
		none.name = "None"
		none.custom_minimum_size = Vector2(SLOT, SLOT)
		none.add_theme_stylebox_override("panel", _slot())
		none.modulate.a = 0.35
		none.tooltip_text = "No relics"
		_relics.add_child(none)
	_left.add_child(_relics)

func _choose(id: String) -> void:
	_on = id
	deck.select(-1, false)   # fills the sheet with it (deck.other)

# under the mouse: shows, as a card of the deck does, without being chosen
func _peek(id: String) -> void:
	for x in _side.get_children(): x.queue_free()
	_sheet(_side, id)

func _sheet(box: Container, id: String) -> void:
	var their := _their()
	var sc := ScrollContainer.new()
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	sc.size_flags_vertical = Control.SIZE_EXPAND_FILL
	var body: Control
	var tag := ""
	if id.begins_with("boon "):
		var b := id.trim_prefix("boon ")
		body = Kit.rule_sheet(Icons.boon(b, 192), Run.BOON(b).name, BoonUI.text(b, BoonUI.have(their, b)), true, BoonUI.niche(b), BoonUI.WareFrame.head("boon_"))
	else:
		body = main.relic_sheet(id)
		var r = Run.RELIC(id)
		if r != null and r.get("tag"):   # what that bonus does for them now, as on a relic of yours
			tag = r.tag
			var l := Kit.rich("[center]%s[/center]" % TagCounts.bonus_now(tag, TagCounts.relic_brings(their, id)[tag][0]), "InkRich")
			l.add_theme_font_size_override("normal_font_size", 30); l.add_theme_font_size_override("bold_font_size", 30)
			body.add_child(l)
	body.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sc.add_child(body)
	box.add_child(sc)
	if is_instance_valid(_counts): _counts.mark([tag] if tag != "" else [])

func _marks() -> void:
	for b in _relics.get_children():
		var s: Control = b.get_node_or_null("Slot")
		if s == null: continue
		var on: bool = str(b.name) == _on.validate_node_name()
		var box := _slot()
		if not str(b.name).begins_with("boon "): box.draw_center = false; box.border_color.a = 0.0; box.shadow_color.a = 0.0   # a relic has its own niche
		if on:
			box.border_color = Color("#ffe9a8"); box.set_border_width_all(4); box.shadow_color = Color(1.0, 0.8, 0.35, 0.6); box.shadow_size = 8; box.shadow_offset = Vector2.ZERO
			box.set_expand_margin_all(3)
		s.add_theme_stylebox_override("panel", box)

# a boon's dark slot with a gold edge, and the place of a first relic
static func _slot() -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = Color(0.09, 0.07, 0.1, 0.88)
	s.border_color = Color("#b8913f")
	s.set_border_width_all(2)
	s.set_corner_radius_all(10)
	s.shadow_color = Color(0, 0, 0, 0.45); s.shadow_size = 4; s.shadow_offset = Vector2(0, 2)
	return s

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

func default_focus() -> Control:
	if _on != "": for b in _relics.get_children(): if str(b.name) == _on.validate_node_name(): return b
	var t := deck.tile(maxi(0, deck.sel))
	return t if t != null else find_child("Close", true, false) as Control

func handle(e: InputEvent) -> bool:
	if e is InputEventKey and e.pressed and not e.echo and Keys.of(e) == Keys.KEY.TeamDeck: close(); return true
	var step := 1 if e.is_action_pressed("tow_tab_next") else (-1 if e.is_action_pressed("tow_tab_prev") else 0)
	if step == 0 or _faces.is_empty(): return false
	var all: Array = _faces.keys()
	_go_to(all[posmod(all.find(who) + step, all.size())])
	return true
