# The starting shop (src/run-ui.js): the run opens with 160 crowns to spend on 8 buildings, one free reroll, and "Spend
# it or lose it" (Evan, 2026-12-21): crowns left over are gone once the run begins. It is the market's shelf (shop.gd)
# with your inventory so far under it.
extends "res://godot/ui/screens/shop.gd"

const COLS := 8
const CARD_W := 138

func enter(_d := {}) -> void:
	guide_screen = "startShop"
	var run: Dictionary = main.run
	var items: Array = run.shop.items
	var col := make_column(5)
	col.add_child(Kit.ribbon(Run.NAMES().get("startShop", "The Quartermaster"), "", "teal"))
	col.add_child(_purse(run))
	col.add_child(Kit.spacer(0, 0, true))
	_stock(items, {"inspector": make_inspector(), "columns": COLS, "width": CARD_W, "gap": 12})
	_shelf.set_meta("tut", "startWares")
	col.add_child(centered(_shelf))
	col.add_child(Kit.spacer(0, 0, true))
	col.add_child(_bag_row(false, 66))
	main.stage.show_scene("market", {"items": _scene_items(items)}, "start%d" % int(run.seed) + str(items.map(func(x): return [x.id, x.sold])))
	var ready := Run.canStart(run)
	var bg := Kit.btn("Begin run" if ready else "Buy units first", "gold", null, "main")
	bg.name = "BeginRun"
	bg.disabled = not ready
	bg.custom_minimum_size = Vector2(360, 76)
	bg.set_meta("tut", "startBegin")
	var begin := func(): main.run_act("leave")
	if _can_spend(run): Kit.two_tap(bg, "Lose %d crowns?" % int(run.crowns), begin)
	else: bg.pressed.connect(begin)
	action_bar([bg])

# leftover crowns that could still buy something in stock: beginning asks once more
func _can_spend(run: Dictionary) -> bool:
	return range(run.shop.items.size()).any(func(i): return Run.buyBlock(run, i) in ["", "room"])

# under the ribbon: the rule (the top bar shows the crowns left) and the free reroll until it is used
func _purse(run: Dictionary) -> Control:
	var h := Kit.hbox(14)
	h.custom_minimum_size.y = 64
	h.mouse_filter = Control.MOUSE_FILTER_IGNORE
	h.add_child(_third())
	var line := Kit.label("Spend it or lose it", "Sub")
	h.add_child(centered(Kit.panel("Shade", line)))
	var right := _third()
	right.alignment = BoxContainer.ALIGNMENT_END
	if int(run.shop.rerolls) > 0 and run.shop.items.any(func(it): return not it.sold):
		var b := Kit.btn("Free reroll", "", func(): main.run_act("shopReroll"), "alt")
		b.name = "FreeReroll"
		b.icon = Icons.glyph("reroll", Color("#f4e4c1"), 40)
		b.set_meta("tut", "startReroll")
		right.add_child(b)
	h.add_child(right)
	return h

func _third() -> HBoxContainer:
	var h := Kit.hbox(0)
	h.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.size_flags_stretch_ratio = 1.0
	h.custom_minimum_size.x = 260
	h.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return h

func _buy_btn(i: int) -> Button:
	var it: Dictionary = main.run.shop.items[i]
	var why: String = Run.buyBlock(main.run, i)
	return _buy_as(i, {"sold": "Sold", "spawner": "Buy units first"}.get(why, "Buy: %d crowns" % int(it.price)), why != "" and why != "room", "accept")

func _ware(i: int, it: Dictionary) -> Dictionary:
	var w := super(i, it)
	w.gold = int(GD.DEF[it.id].cost)   # its gold cost in battle, as on the reward cards
	return w
