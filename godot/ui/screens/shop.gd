# The Wayfarer's Market: one shelf of wares (buildings, relics, tower walls and arrows),
# more room for your inventory, the first market's deals, and your inventory under it, where buildings are sold. The stalls in 3D
# hold the wares that are still for sale.
extends "res://godot/ui/core/screen.gd"

const Shelf := preload("res://godot/ui/core/shelf.gd")
const BagView := preload("res://godot/ui/core/bag_view.gd")
const Bag := preload("res://godot/run/bag.gd")
const TagCounts := preload("res://godot/ui/core/tag_counts.gd")

var _shelf: Shelf
var _order: Array = []
var bag: BagView

func shows_hud() -> bool: return true
func can_pause() -> bool: return true
func music() -> String: return "camp"
func shelf_node() -> Node: return _shelf

func enter(_d := {}) -> void:
	guide_screen = "shop"
	var run: Dictionary = main.run
	var items: Array = run.shop.items if run.get("shop") != null else []
	var col := make_column(12)
	col.add_child(Kit.ribbon(Run.NAMES().get("shop", "Market"), "", "red"))
	col.add_child(_reroll_row("shopReroll"))
	col.add_child(Kit.spacer(0, 0, true))
	var box := make_inspector()
	var tight := items.size() > 7
	_stock(items, {"inspector": box, "columns": items.size(), "width": mini(138 if tight else 152, (1196 - 10 * (items.size() - 1)) / items.size()), "gap": 10 if items.size() > 8 else (12 if tight else 14)})
	_shelf.set_meta("tut", "shopWares")
	col.add_child(centered(_shelf))
	col.add_child(Kit.spacer(0, 0, true))
	col.add_child(_bag_row(true, 58 if relic_room() else 62))
	main.stage.show_scene("market", {"items": _scene_items(items)}, "shop%d@%s" % [int(run.seed), str(run.at)] + str(items.map(func(x): return x.sold)))
	var lv := Kit.btn("Leave market", "gold", func(): main.run_act("leave"), "main")
	lv.set_meta("tut", "shopLeave")
	lv.custom_minimum_size = Vector2(320, 76)
	action_bar([lv])

# swaps the buildings still for sale: for crowns here, once for free in the starting shop; null when there is nothing to swap
func _reroll_btn() -> Button:
	var run: Dictionary = main.run
	if not Run.hasReroll(run): return null
	var cost := int(Run.shopRerollCost(run))
	var b := Kit.btn("Free reroll" if cost == 0 else "Reroll buildings: %d crowns" % cost, "", func(): main.run_act("shopReroll"), "alt")
	b.name = "Reroll"
	b.icon = Icons.glyph("reroll", Color("#f4e4c1"), 40)
	b.disabled = float(run.crowns) < cost
	return b

# what Y does now: on the inventory it turns the piece under the ring, anywhere else it rerolls. Only that button wears its badge
func _alt() -> Button:
	var all := find_children("*", "Button", true, false).filter(func(b): return b.get_meta("pad", "") == "alt" and b.is_visible_in_tree() and not b.is_queued_for_deletion())
	var roll := all.filter(func(b): return b.name == "Reroll" and not b.disabled)
	var turn := all.filter(func(b): return b.name == "Turn")
	if bag.has_focus() and bag.turns_now() or roll.is_empty(): return turn[-1] if turn.size() else null   # the newest: the sheet's old buttons go at the end of the frame
	return roll[-1]

func on_alt() -> bool:
	var b := _alt()
	if b == null: return false
	b.pressed.emit()
	return true

func _mark_alt() -> void:
	if not is_inside_tree(): return
	var now := _alt()
	for g in find_children("PadGlyph", "TextureRect", true, false):
		if g.get_parent().get_meta("pad") == "alt": g.visible = GameSettings.pad_mode and g.get_parent() == now

# above the buildings, which come first on the shelf
func _reroll_row(anchor: String) -> Control:
	var h := Kit.hbox(0)
	h.custom_minimum_size.y = 64
	var b := _reroll_btn()
	if b:
		b.set_meta("tut", anchor)
		h.add_child(b)
	return h

# the inventory under the wares: buildings you buy land in it, and it is where you turn, move and sell them. A ware
# that doesn't fit yet waits on its shelf until you have made room.
func _bag_row(sell: bool, cell: int) -> Control:
	bag = BagView.new()
	bag.setup(main, {"cell": cell, "side": true, "shelf": 1196 - (cell * int(Bag.cfg().w) + 28) - 14, "sell": sell})
	bag.name = "Bag"
	bag.set_meta("tut", "shopSell")
	_shelf.other = func(c: Container):
		var v := Kit.vbox(10)
		v.size_flags_vertical = Control.SIZE_EXPAND_FILL
		bag.fill_sheet(v, bag.sel)
		c.add_child(v)
	bag.chosen.connect(func(k):
		if k == "": return
		if k == Bag.NEW: _shelf.select(_order.find(_waiting()), false)
		else: _shelf.select(-1, false))
	_shelf.chosen.connect(func(j):
		if bag.sel != "" and bag.sel != Bag.NEW: bag.choose("")
		if bag.new_id != "" and _waiting() != _order[j]: bag.hold(""))
	bag.ready_changed.connect(func(_ok): if bag.new_id != "": _shelf.select(_order.find(_waiting()), false))
	bag.sold.connect(func(k): main.run_act("shopSell", [k]))
	for sig in [get_viewport().gui_focus_changed, GameSettings.input_mode_changed, bag.chosen, _shelf.shown]: sig.connect(func(_x): _mark_alt.call_deferred())
	if bag.new_id != "" and _waiting() < 0: bag.hold("")
	if bag.new_id != "": _shelf.select(_order.find(_waiting()), false)
	return bag

# the ware that waits in the inventory for a place, or -1
func _waiting() -> int:
	var items: Array = main.run.shop.items
	for i in items.size():
		if items[i].kind == "building" and not items[i].sold and items[i].id == bag.new_id: return i
	return -1

# the shelf of wares, buildings first; it opens on o.sel, else on the first ware you can buy
func _stock(items: Array, o: Dictionary) -> void:
	_order = []
	for k in ["building", "relic", "retune", "room", "tower"]:
		for i in items.size():
			if items[i].kind == k: _order.append(i)
	var first_buy := -1
	for j in _order.size():
		var it: Dictionary = items[_order[j]]
		if first_buy < 0 and not it.sold and float(main.run.crowns) >= float(it.price): first_buy = j
	if not o.has("sel"): o.sel = maxi(0, first_buy)
	_shelf = Shelf.new()
	_shelf.setup(_order.map(func(i): return _ware(i, items[i])), o)
	_shelf.activated.connect(func(j): _buy(_order[j]))

func _ware(i: int, it: Dictionary) -> Dictionary:
	var deal: bool = it.get("cheap", false) or it.get("dealGone", false)
	var poor: bool = not it.sold and float(main.run.crowns) < float(it.price)
	var w := {"foot": "Sold" if it.sold else "%d crowns" % int(it.price), "poor": poor, "sold": it.sold,
		"badge": ("Full price" if it.get("dealGone", false) else "Deal") if deal and not it.sold else "",
		"actions": func(): return [_buy_btn(i)]}
	if it.kind == "building":
		var d: Dictionary = Run.offerDef(it.id, it.get("roll"))
		w.def = d
		w.brings = TagCounts.brings(main.run, d) if not it.sold else {}
		w.detail = func(): return Kit.sheet(d, {"picture": main.pictures.picture(d), "extra": _deal_line(it), "brings": w.brings, "title": main.pool_title(), "level": main.starts_at(), "gold": true})
	elif it.kind == "relic":
		var r = Run.RELIC(it.id)
		w.name = r.name; w.icon = Icons.relic(it.id, 192); w.rarity_col = Color("#7E5BC2")
		w.brings = TagCounts.relic_brings(main.run, it.id) if not it.sold else {}
		w.detail = func(): return _relic_detail(it)
	elif it.kind == "retune":
		w.name = "New element"
		w.icon = Icons.elements_ring(160); w.rarity_col = Pal.BRASS
		w.detail = func(): return Kit.vbox(12, [Kit.hbox(14, [Kit.icon(Icons.elements_ring(160), 100), Kit.label("New element", "InkHeading")])] + ([] if it.sold else [Kit.rich("Changes one building's element.", "InkRich")]))
	elif it.kind == "room":
		w.name = "Extra room"
		w.icon = Icons.glyph("grid", Color("#5a3a0c"), 160, 1.8); w.rarity_col = Pal.BRASS
		w.detail = func(): return _room_detail(it)
	else:
		w.name = "Tower " + ("walls" if it.id == "hp" else "arrows")
		w.icon = Icons.glyph("walls" if it.id == "hp" else "arrows", Color("#5a3a0c"), 160, 1.8); w.rarity_col = Pal.BRASS
		w.detail = func(): return _tower_detail(it)
	return w

# the wares for the market scene: each building with its definition
func _scene_items(items: Array) -> Array:
	return items.map(func(it):
		var x: Dictionary = it.duplicate()
		if it.kind == "building": x.def = Run.offerDef(it.id, it.get("roll"))
		return x)

func _deal_line(it: Dictionary) -> String:
	if not (it.get("cheap", false) or it.get("dealGone", false)): return ""
	var C: Dictionary = Run.CFG()
	var full: float = float(C.price[GD.DEF[it.id].rarity]) if it.kind == "building" else float(C.relicPrice)
	if it.get("dealGone", false): return ""   # its card says Full price
	return "[color=#8a5a14][b]Usually %d crowns.%s[/b][/color]" % [int(full), " Only one deal." if C.firstShopOneDeal else ""]

func _relic_detail(it: Dictionary) -> Control:
	var v := Kit.vbox(12, [main.relic_sheet(it.id, 110, {} if it.sold else TagCounts.relic_brings(main.run, it.id))])
	var dl := _deal_line(it)
	if dl != "": v.add_child(Kit.rich(dl, "InkRich"))
	return v

# more inventory (Evan, 2026-12-22: "Buy it at markets"); it stays for sale at a higher price
func _room_detail(it: Dictionary) -> Control:
	var top := Kit.hbox(14, [Kit.icon(Icons.glyph("grid", Color("#5a3a0c"), 160, 1.8), 100), Kit.label("Extra room", "InkHeading")])
	return Kit.vbox(12, [top, Kit.rich("Opens %d more tiles in your inventory." % int(it.amount), "InkRich")] if not it.sold else [top])

func _tower_detail(it: Dictionary) -> Control:
	var v := Kit.vbox(12)
	var hpw: bool = it.id == "hp"
	var top := Kit.hbox(14)
	top.add_child(Kit.icon(Icons.glyph("walls" if hpw else "arrows", Color("#5a3a0c"), 160, 1.8), 100))
	var tv := Kit.vbox(4)
	tv.add_child(Kit.label("Tower " + ("walls" if hpw else "arrows"), "InkHeading"))
	top.add_child(tv)
	v.add_child(top)
	v.add_child(Kit.rich("+%d starting %s in every battle this run." % [int(it.amount), "life" if hpw else "damage"], "InkRich"))
	if main.tower_line() != "": v.add_child(Kit.label(main.tower_line(), "InkSmall", true))
	return v

func _buy_btn(i: int) -> Button:
	var it: Dictionary = main.run.shop.items[i]
	if it.kind == "retune" and not it.sold:   # Ilvane's: which building and which element comes next, the crowns are paid there
		var b := Kit.btn("Choose: %d crowns" % int(it.price), "gold", _buy.bind(i), "accept", "page")
		b.disabled = not main.run.pool.any(func(e): return Run.canRetune(main.run, i, e.key))
		b.custom_minimum_size = Vector2(360, 70)
		return b
	return _buy_as(i, "Sold" if it.sold else "Buy: %d crowns" % int(it.price), it.sold or float(main.run.crowns) < float(it.price), "accept")

# a Buy button: it says Make room while the building has no place, and waits (greyed out) until one is made
func _buy_as(i: int, text: String, off: bool, pad: String) -> Button:
	var it: Dictionary = main.run.shop.items[i]
	var waits: bool = not off and it.kind == "building" and bag != null and bag.new_id == it.id
	var tight: bool = not off and not waits and it.kind == "building" and not _fits(it.id)
	var b := Kit.btn("Make room" if tight else text, "" if it.sold else "gold", func(): _buy(i), pad, "page" if tight else "coin")
	b.disabled = off or (waits and not bag.all_placed())
	b.custom_minimum_size = Vector2(360, 70)
	return b

func _fits(id: String) -> bool:
	return (bag == null or bag.all_placed()) and Bag.spot(main.run, id) != null

func _buy(i: int) -> void:
	var it: Dictionary = main.run.shop.items[i]
	if it.kind == "retune":
		if main.run.pool.any(func(e): return Run.canRetune(main.run, i, e.key)): main.show_screen("retune", {"ware": i})
		return
	if it.kind != "building" or it.sold or float(main.run.crowns) < float(it.price):
		main.run_act("shopBuy", [i])
	elif bag.new_id == it.id:
		if bag.all_placed(): main.run_act("shopBuy", [i, bag.layout.duplicate()])
		else: GameAudio.ui("deny")
	elif _fits(it.id): main.run_act("shopBuy", [i])
	else:
		bag.hold(it.id, it.get("roll"))
		bag.choose(Bag.NEW)

func default_focus() -> Control:
	return _shelf.tile(maxi(0, _shelf.sel)) if _shelf else null
