# Ilvane at a market: one of your buildings becomes of another element, for the ware's price. It looks like the change-a-tag event
# (event.gd), with the elements only. Back leaves the crowns and the ware where they were. data: {ware: its place among the wares}
extends "res://godot/ui/screens/event.gd"

var _ware := -1

func enter(d := {}) -> void:
	_ware = int(d.get("ware", _ware))
	axes = ["element"]
	var run: Dictionary = main.run
	_keys = run.pool.filter(func(p): return Run.canRetune(run, _ware, p.key)).map(func(p): return p.key)
	pick = {"key": _keys[0] if _keys.size() else null, "axis": null, "tag": null}
	var col := make_column(10)
	col.add_child(Kit.ribbon("New element", "", "teal"))
	col.add_child(Kit.spacer(0, 0, true))
	_shelf = Shelf.new()
	_shelf.setup(_keys.map(func(k): return {"def": Run.defFor(Run.entry(run, k))}), {"sel": 0, "columns": mini(7, maxi(1, _keys.size())), "width": 150, "gap": 18})
	_shelf.chosen.connect(func(i): _set_pick({"key": _keys[i], "axis": null, "tag": null}))
	col.add_child(deck_scroll(_shelf, _keys.size(), 7, 150, 18))
	col.add_child(Kit.spacer(0, 0, true))
	_side = make_inspector()
	_ok = Kit.btn("Change  %d" % int(run.shop.items[_ware].price), "gold", func(): main.run_act("shopRetune", [_ware, pick.key, pick.tag]), "main", "coin")
	_ok.name = "Retune"
	_ok.icon = Icons.run_icon("crown", 64)
	_ok.icon_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_ok.custom_minimum_size = Vector2(300, 76)
	action_bar([Kit.btn("Back", "", func(): main.show_screen("shop"), "back"), _ok])
	_fill()

func on_back() -> bool:
	main.show_screen("shop")
	return true
