# The deck window (the top bar's button, in a battle the menu's): your deck with your relics over it, the sheet of the building or relic
# you chose beside it, and the faction and element counts under it. A teammate's is the same (team_deck.gd). With `take` a building on
# offer stands beside a full deck, without the relics: choose one of yours and Swap sells it and takes the other in one step. Closing the
# window leaves the offer as it was.
extends Control

const Kit := preload("res://godot/ui/core/kit.gd")
const DeckView := preload("res://godot/ui/core/deck_view.gd")
const Tile := preload("res://godot/ui/core/tile.gd")
const Run := preload("res://godot/run/run.gd")
const TagCounts := preload("res://godot/ui/core/tag_counts.gd")
const TeamCounts := preload("res://godot/ui/core/team_counts.gd")
const Icons := preload("res://godot/ui/core/icons.gd")
const RelicFrame := preload("res://godot/ui/core/relic_frame.gd")
const BoonUI := preload("res://godot/ui/core/boon_ui.gd")

const ROOM := 1040.0       # the deck's side
const SIDE := 632.0        # the sheet's
const NEW_W := 176.0
const WITH_RELICS := 176.0   # the widest a card gets under the relics
const SLOT := 60      # a relic's side,
const SMALL := 43     # and with more than one row of those holds (a long Endless run): two rows

var main: Node
var deck: DeckView
var take := {}             # {def, title, level, price (crowns, 0 for a reward), act, args, still (Callable: is it still on offer?), skip (crowns for leaving it)}
var _new: Tile
var _left: VBoxContainer
var _row: Container
var _side: VBoxContainer
var _swap: Button
var _counts: Control
var _relics: HFlowContainer
var _ids: Array = []      # what the row shows: "boon vigor", "r_lone"
var _on := ""             # the one chosen, "" while a building is

func _init() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP

func build(o := {}) -> void:
	take = o
	var dim := ColorRect.new(); dim.color = Kit.VEIL
	Kit.full(dim)
	dim.gui_input.connect(func(e): if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT: close())
	add_child(dim)
	var c := CenterContainer.new(); Kit.full(c); c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(c)
	var frame := Kit.panel("DarkFrame")
	c.add_child(frame)
	var v := Kit.vbox(14)
	frame.add_child(v)
	var top := Kit.hbox(24)
	_heading(top)
	var cl := Kit.btn("Close", "", close, "back")
	cl.name = "Close"
	cl.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	top.add_child(cl)
	v.add_child(top)
	var h := Kit.hbox(22)
	v.add_child(h)
	_left = Kit.vbox(20)
	_left.custom_minimum_size.x = ROOM
	h.add_child(_left)
	var parch := Kit.panel("Parchment")
	parch.custom_minimum_size = Vector2(SIDE, (750.0 if take.is_empty() else 670.0) + (GameSettings.text_scale() - 1.0) * 480.0)   # the tallest sheet at this text size, and Sell
	_side = Kit.vbox(10)
	parch.add_child(_side)
	h.add_child(parch)
	if not take.is_empty():
		var bar := Kit.hbox(18)
		bar.alignment = BoxContainer.ALIGNMENT_END
		if take.has("skip"):
			var sk := Kit.btn("Skip  +%d" % int(take.skip), "", func(): _act("skip", []))
			sk.icon = Icons.run_icon("crown", 64)
			sk.icon_alignment = HORIZONTAL_ALIGNMENT_RIGHT
			sk.custom_minimum_size = Vector2(230, 72)
			bar.add_child(sk)
		_swap = Kit.btn("Swap", "gold", _take, "main")
		_swap.icon_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		_swap.custom_minimum_size = Vector2(SIDE - 250, 72)
		bar.add_child(_swap)
		v.add_child(bar)
	_fill()
	Kit.sfx("page")
	if not Kit.calm():
		frame.modulate.a = 0
		create_tween().tween_property(frame, "modulate:a", 1.0, 0.15)

func _heading(top: HBoxContainer) -> void:
	var t := Kit.label("Deck" if take.is_empty() else "Swap one out", "Heading")
	t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	top.add_child(t)

# whose deck it is, and whether it is only to look at (team_deck.gd)
func _of() -> Dictionary: return main.run
func _looking() -> bool: return false
func _whose() -> int: return -1

# the relics, the cards and the counts as the run has them now
func _fill(sel := "") -> void:
	for c in _left.get_children():
		_left.remove_child(c)
		c.queue_free()
	var run := _of()
	if take.is_empty(): _row_of_relics()
	_row = Kit.hbox(26)
	_row.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_row.alignment = BoxContainer.ALIGNMENT_CENTER
	_left.add_child(_row)
	var room := ROOM
	if not take.is_empty():
		_new = Tile.new()
		_new.setup({"def": take.def, "width": NEW_W, "brings": TagCounts.brings(main.run, take.def), "foot": "%d crowns" % int(take.price) if take.price > 0 else ""})
		_new.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		_new.pressed.connect(func(): deck.select(-1, false))
		_new.focus_entered.connect(func(): if GameSettings.pad_mode: deck.select(-1, false))
		_new.mouse_entered.connect(func(): deck._show(-1))
		_new.mouse_exited.connect(func(): deck._show(deck.sel))
		_row.add_child(_new)
		var ar := Kit.icon(Icons.glyph("back", Color("#f4e4c1"), 96), 44)
		ar.flip_h = true
		ar.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		_row.add_child(ar)
		room -= NEW_W + 44 + 52
	deck = DeckView.new()
	deck.other = _fill_new
	deck.shown.connect(func(i: int):
		if i >= 0 and i == deck.sel: _on = ""
		_marks()
		_show_swap())
	if take.is_empty():
		if not _on in _ids: _on = ""
		if not run.pool.any(func(e): return e.key == sel): sel = ""
		if sel == "" and _on == "":
			if run.pool.size(): sel = run.pool[0].key
			elif _ids.size(): _on = _ids[0]
	var o := {"run": run, "whose": _whose(), "inspector": _side, "room": room, "sell": take.is_empty() and not _looking(), "sel": sel}
	if _relics != null: o.width = WITH_RELICS
	deck.build(main, o)
	deck.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	if not take.is_empty(): deck.activated.connect(func(_i): if not _swap.disabled: _swap.grab_focus())
	_row.add_child(deck)
	if TeamCounts.has(main.run):   # co-op: everyone's, yours first
		_counts = TeamCounts.new().setup(main.run, ROOM)
		_counts.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		_counts.follow(deck, take.def if not take.is_empty() else null)
	else:
		_counts = TagCounts.new().setup(main.run)
		_counts.alignment = FlowContainer.ALIGNMENT_CENTER
		_counts.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_left.add_child(_counts)
	if _on != "": deck._show(-1)   # its columns light up too

# the building on offer, or the relic you chose, has the sheet while none of your buildings is chosen
func _fill_new(box: Container) -> void:
	if take.is_empty():
		if _on != "": _sheet(box, _on)
		return
	var sc := ScrollContainer.new()
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	sc.size_flags_vertical = Control.SIZE_EXPAND_FILL
	var body := Kit.sheet(take.def, {"picture": main.pictures.picture(take.def), "mine": main.run, "title": take.title, "level": take.level, "brings": TagCounts.brings(main.run, take.def), "gold": true})
	body.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sc.add_child(body)
	box.add_child(sc)

func _show_swap() -> void:
	if _swap == null or deck == null: return
	if is_instance_valid(_new): _new.selected = deck.sel < 0
	var k := deck.key()
	_swap.disabled = k == "" or not Run.canSwap(main.run, k, Run.Sim.base_id(take.def))
	# what the swap comes to in crowns
	var n := int(Run.sellValue(main.run, k)) - int(take.price) if k != "" else 0
	_swap.text = "Swap" if n == 0 else "Swap  %+d" % n
	_swap.icon = Icons.run_icon("crown", 64) if n != 0 else null

func _take() -> void:
	var k := deck.key()
	if k != "" and not _swap.disabled: _act(take.act, take.args + [k])

func _act(what: String, args: Array) -> void:
	main.close_overlay(self)
	main.run_act(what, args)

# the run changed under it: a building sold here, or a partner's step in co-op
func refresh() -> void:
	if not take.is_empty() and not take.still.call():
		close()
		return
	_fill(deck.key())
	main.focus_default()

func default_focus() -> Control:
	if _on != "": for b in _relics.get_children(): if str(b.name) == _on.validate_node_name(): return b
	var t := deck.tile(maxi(0, deck.sel))
	return t if t != null else find_child("Close", true, false) as Control

# ---------- the relics ----------
# over the cards, as the top bar shows them, and in a battle the only place that does (Evan, 2027-01-02: "Yes, show mine too"). An Endless
# run's boons stand before them. Yours has no row while you have none; a teammate's keeps its place, so nothing moves when their first one comes
func _row_of_relics() -> void:
	var run := _of()
	_ids = BoonUI.owned(run).map(func(id): return "boon " + id) + run.relics
	if _ids.is_empty() and not _looking(): _relics = null; return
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
			BoonUI.count(ic, BoonUI.have(run, boon))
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
	var run := _of()
	var sc := ScrollContainer.new()
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	sc.size_flags_vertical = Control.SIZE_EXPAND_FILL
	var body: Control
	var tag := ""
	if id.begins_with("boon "):
		var b := id.trim_prefix("boon ")
		body = Kit.rule_sheet(Icons.boon(b, 192), Run.BOON(b).name, BoonUI.text(b, BoonUI.have(run, b)), true, BoonUI.niche(b), BoonUI.WareFrame.head("boon_"))
	else:
		body = main.relic_sheet(id)
		var r = Run.RELIC(id)
		if r != null and r.get("tag"):   # what that bonus does now
			tag = r.tag
			var l := Kit.rich("[center]%s[/center]" % TagCounts.bonus_now(tag, TagCounts.relic_brings(run, id)[tag][0]), "InkRich")
			l.add_theme_font_size_override("normal_font_size", 30); l.add_theme_font_size_override("bold_font_size", 30)
			body.add_child(l)
	body.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sc.add_child(body)
	box.add_child(sc)
	if is_instance_valid(_counts) and _counts is TeamCounts: _counts.mark([tag] if tag != "" else [])

func _marks() -> void:
	if _relics == null: return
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

func handle(e: InputEvent) -> bool:
	if e.is_action_pressed("tow_main") and _swap != null and not _swap.disabled:
		_take(); return true
	return false

func close() -> void:
	if main: main.close_overlay(self)
	else: queue_free()
