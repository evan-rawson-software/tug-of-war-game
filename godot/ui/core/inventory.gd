# The inventory (the top bar's button, and a reward that has no room yet): the grid on the left, the chosen building's
# sheet on the right, tall enough for the whole sheet of any building, with the faction and element counts under the grid.
# Pieces set aside wait under the sheet, which is then only as tall as the space they leave. With `take`, a
# building waits there to be placed: once everything fits, the gold button takes it, and Skip and the Sell stall stand beside
# it the whole time. Closing the inventory leaves the building where it was offered.
extends Control

const Kit := preload("res://godot/ui/core/kit.gd")
const BagView := preload("res://godot/ui/core/bag_view.gd")
const Run := preload("res://godot/run/run.gd")
const TagCounts := preload("res://godot/ui/core/tag_counts.gd")
const Bag := preload("res://godot/run/bag.gd")
const Icons := preload("res://godot/ui/core/icons.gd")

var main: Node
var bag: BagView
var take := {}             # {id, roll, label, act, args, skip}: main.run_act(act, args + [layout]) takes it; skip: crowns for leaving it
const CELL := 102
const SIDE := 640          # the right column
const TRAY := 196          # how much of it the pieces set aside take
const UNDER := 98          # what the counts take under the grid; it is also what the tallest sheet needs beyond it
var _parch: PanelContainer
var _side: VBoxContainer
var _take_btn: Button
var _close_btn: Button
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
	var t := Kit.label("Inventory", "Heading")
	top.add_child(t)
	_counts = TagCounts.new().setup(main.run)
	_counts.alignment = FlowContainer.ALIGNMENT_CENTER
	if take.is_empty(): top.add_child(Kit.spacer(0, 0, true))
	else:   # the bar with Take stands under the grid
		_counts.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		_counts.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		_counts.custom_minimum_size.y = 84
		top.add_child(_counts)
	_close_btn = Kit.btn("Close", "", close, "back")
	_close_btn.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	top.add_child(_close_btn)
	v.add_child(top)
	bag = BagView.new()
	bag.setup(main, {"cell": CELL, "side": true, "shelf": SIDE, "tray": TRAY, "always": not take.is_empty(), "sell": Run.canSell(main.run)})
	_parch = Kit.panel("Parchment")
	_side = Kit.vbox(10)
	_parch.add_child(_side)
	bag.add_child(_parch)
	if take.is_empty():
		var g := bag.grid_px()
		_counts.position = Vector2(0, g.y + 20)
		_counts.size = Vector2(g.x, 0)
		_counts.minimum_size_changed.connect(_fit_counts, CONNECT_DEFERRED)
		bag.add_child(_counts)
		_fit_counts()
	v.add_child(Kit.margin(bag, 8, 8, 0, 8))
	bag.tray_changed.connect(func(_on): _fit_sheet())
	if not take.is_empty():
		var bar := Kit.hbox(18)
		bar.alignment = BoxContainer.ALIGNMENT_END
		if take.has("skip"):
			var sk := Kit.btn("Skip  +%d" % int(take.skip), "", func(): main.run_act("skip"))
			sk.icon = Icons.run_icon("crown", 64)
			sk.icon_alignment = HORIZONTAL_ALIGNMENT_RIGHT
			sk.custom_minimum_size = Vector2(230, 72)
			bar.add_child(sk)
		_take_btn = Kit.btn(take.label, "gold", _take, "main")
		_take_btn.custom_minimum_size = Vector2(SIDE - 26 if not take.has("skip") else SIDE - 256, 72)
		bar.add_child(_take_btn)
		v.add_child(bar)
	_fit_sheet()
	bag.chosen.connect(func(_k): _show())
	bag.ready_changed.connect(func(ok): if _take_btn != null: _take_btn.disabled = not ok)
	bag.sold.connect(func(k): main.run_act("shopSell", [k]))
	if not take.is_empty():
		bag.hold(take.id, take.get("roll"))
		_counts.refresh(main.run, bag.waiting_def())
		bag.choose(Bag.NEW)
	elif main.run.pool.size(): bag.choose(main.run.pool[0].key)
	else: _show()
	Kit.sfx("page")
	if not Kit.calm():
		frame.modulate.a = 0
		create_tween().tween_property(frame, "modulate:a", 1.0, 0.15)

func _show() -> void:
	for c in _side.get_children(): c.queue_free()
	bag.fill_sheet(_side, bag.sel)
	if _take_btn: _take_btn.disabled = not bag.all_placed()

# the window is as tall as the tallest sheet at this text size, and never shorter than the counts need
func _fit_counts() -> void:
	_counts.size = Vector2(bag.grid_px().x, 0)
	bag.stretch(maxf(UNDER + (GameSettings.text_scale() - 1.0) * 480.0, _counts.size.y + 20))
	_fit_sheet()

# the sheet fills the right column, down to the pieces that wait under it
func _fit_sheet() -> void:
	var g := bag.grid_px()
	_parch.position = Vector2(g.x + 22, -8)
	_parch.size = Vector2(SIDE - 8, bag.size.y + 16 - (TRAY + 4 if not take.is_empty() or bag.waiting() else 0))
	_parch.set_deferred("size", _parch.size)

func _take() -> void:
	if not bag.all_placed(): return
	main.run_act(take.act, take.args + [bag.layout.duplicate()])

# the run changed under it (a building sold): the pieces follow, and a waiting building keeps waiting
func refresh() -> void:
	bag.can_sell = Run.canSell(main.run) and bag.has_stall()
	bag.refresh()
	_counts.refresh(main.run, bag.waiting_def())
	_show()

func default_focus() -> Control: return bag

func handle(e: InputEvent) -> bool:
	if e.is_action_pressed("tow_main") and _take_btn != null and not _take_btn.disabled:
		_take(); return true
	if e.is_action_pressed("tow_alt"): return bag.turn_now()
	return false

func close() -> void:
	bag.let_go()
	if main: main.close_overlay(self)
	else: queue_free()
