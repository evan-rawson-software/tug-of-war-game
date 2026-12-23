# The starting shop: the run opens with 160 crowns, 8 buildings to spend them on and one free reroll. Crowns left over
# come along into the run (Evan, 2026-12-23). It is the market's shelf (shop.gd) with your inventory so far under it.
extends "res://godot/ui/screens/shop.gd"

const COLS := 8
const CARD_W := 138

func enter(_d := {}) -> void:
	guide_screen = "startShop"
	var run: Dictionary = main.run
	var items: Array = run.shop.items
	var col := make_column(5)
	col.add_child(Kit.ribbon(Run.NAMES().get("startShop", "The Quartermaster"), "", "teal"))
	col.add_child(_reroll_row(run))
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
	bg.pressed.connect(func(): main.run_act("leave"))
	action_bar([bg])

# under the ribbon, at the shelf's end: the free reroll until it is used
func _reroll_row(run: Dictionary) -> Control:
	var h := Kit.hbox(0)
	h.custom_minimum_size.y = 64
	h.alignment = BoxContainer.ALIGNMENT_END
	h.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if int(run.shop.rerolls) > 0 and run.shop.items.any(func(it): return not it.sold):
		var b := Kit.btn("Free reroll", "", func(): main.run_act("shopReroll"), "alt")
		b.name = "FreeReroll"
		b.icon = Icons.glyph("reroll", Color("#f4e4c1"), 40)
		b.set_meta("tut", "startReroll")
		h.add_child(b)
	return h

func _buy_btn(i: int) -> Button:
	var it: Dictionary = main.run.shop.items[i]
	var why: String = Run.buyBlock(main.run, i)
	return _buy_as(i, {"sold": "Sold", "spawner": "Buy units first"}.get(why, "Buy: %d crowns" % int(it.price)), why != "" and why != "room", "accept")
