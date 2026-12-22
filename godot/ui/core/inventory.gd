# The inventory (the top bar's button, and a reward that has no room yet): the grid on the left, the chosen building's
# sheet on the right. With `take`, a building waits to be placed: once everything fits, the gold button takes it; closing
# the inventory leaves it where it was offered.
extends Control

const Kit := preload("res://godot/ui/core/kit.gd")
const BagView := preload("res://godot/ui/core/bag_view.gd")
const Run := preload("res://godot/run/run.gd")
const TagCounts := preload("res://godot/ui/core/tag_counts.gd")
const Bag := preload("res://godot/run/bag.gd")

var main: Node
var bag: BagView
var take := {}             # {id, label, act, args}: main.run_act(act, args + [layout]) takes it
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
	_counts.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_counts.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_counts.custom_minimum_size.y = 84
	_counts.alignment = FlowContainer.ALIGNMENT_CENTER
	top.add_child(_counts)
	_close_btn = Kit.btn("Close", "", close, "back")
	_close_btn.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	top.add_child(_close_btn)
	v.add_child(top)
	var h := Kit.hbox(30)
	bag = BagView.new()
	bag.setup(main, {"cell": 92, "shelf": 156, "sell": Run.canSell(main.run)})
	h.add_child(Kit.margin(bag, 8, 8, 0, 8))
	var parch := Kit.panel("Parchment")
	parch.custom_minimum_size = Vector2(620, 0)
	_side = Kit.vbox(10)
	parch.add_child(_side)
	h.add_child(parch)
	v.add_child(h)
	bag.chosen.connect(func(_k): _show())
	bag.ready_changed.connect(func(ok): if _take_btn != null and is_instance_valid(_take_btn): _take_btn.disabled = not ok)
	bag.sold.connect(func(k): main.run_act("shopSell", [k]))
	if not take.is_empty():
		bag.hold(take.id)
		bag.choose(Bag.NEW)
	elif main.run.pool.size(): bag.choose(main.run.pool[0].key)
	else: _show()
	Kit.sfx("page")
	if not Kit.calm():
		frame.modulate.a = 0
		create_tween().tween_property(frame, "modulate:a", 1.0, 0.15)

func _show() -> void:
	for c in _side.get_children(): c.queue_free()
	_take_btn = null
	bag.fill_sheet(_side, bag.sel)
	if not take.is_empty():
		_take_btn = Kit.btn(take.label, "gold", _take, "main")
		_take_btn.disabled = not bag.all_placed()
		_take_btn.custom_minimum_size = Vector2(0, 72)
		_side.add_child(_take_btn)

func _take() -> void:
	if not bag.all_placed(): return
	main.run_act(take.act, take.args + [bag.layout.duplicate()])

# the run changed under it (a building sold): the pieces follow, and a waiting building keeps waiting
func refresh() -> void:
	bag.can_sell = Run.canSell(main.run) and bag.has_stall()
	bag.refresh()
	_counts.refresh(main.run)
	_show()

func default_focus() -> Control: return bag

func handle(e: InputEvent) -> bool:
	if e.is_action_pressed("tow_main") and _take_btn != null and not _take_btn.disabled:
		_take(); return true
	if e.is_action_pressed("tow_alt"): return bag.turn_now()
	return false

func close() -> void:
	bag.let_go()
	queue_free()
	if main: main.call_deferred("focus_default")
