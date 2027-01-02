# The deck window (the top bar's button): your deck, with the chosen building's sheet beside it and the faction and element counts
# under it. With `take` a building on offer stands beside a full deck: choose one of yours and Swap sells it and takes the other in
# one step. Closing the window leaves the offer as it was.
extends Control

const Kit := preload("res://godot/ui/core/kit.gd")
const DeckView := preload("res://godot/ui/core/deck_view.gd")
const Tile := preload("res://godot/ui/core/tile.gd")
const Run := preload("res://godot/run/run.gd")
const TagCounts := preload("res://godot/ui/core/tag_counts.gd")
const TeamCounts := preload("res://godot/ui/core/team_counts.gd")
const Icons := preload("res://godot/ui/core/icons.gd")

const ROOM := 1040.0       # the deck's side
const SIDE := 632.0        # the sheet's
const NEW_W := 176.0

var main: Node
var deck: DeckView
var take := {}             # {def, title, level, price (crowns, 0 for a reward), act, args, still (Callable: is it still on offer?), skip (crowns for leaving it)}
var _new: Tile
var _left: VBoxContainer
var _row: Container
var _side: VBoxContainer
var _swap: Button
var _counts: Control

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

# the cards and the counts as the run has them now
func _fill(sel := "") -> void:
	for c in _left.get_children():
		_left.remove_child(c)
		c.queue_free()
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
	deck.shown.connect(func(_i): _show_swap())
	if take.is_empty() and sel == "" and main.run.pool.size(): sel = main.run.pool[0].key
	deck.build(main, {"inspector": _side, "room": room, "sell": take.is_empty(), "sel": sel})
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

# the building on offer has the sheet while none of yours is chosen
func _fill_new(box: Container) -> void:
	if take.is_empty(): return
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
	_fill(deck.key() if main.run.pool.any(func(e): return e.key == deck.key()) else "")
	main.focus_default()

func default_focus() -> Control: return deck.tile(maxi(0, deck.sel))

func handle(e: InputEvent) -> bool:
	if e.is_action_pressed("tow_main") and _swap != null and not _swap.disabled:
		_take(); return true
	return false

func close() -> void:
	if main: main.close_overlay(self)
	else: queue_free()
