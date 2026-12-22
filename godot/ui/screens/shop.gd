# The Wayfarer's Market (src/run-ui.js renderShop): one shelf of wares (buildings, relics, tower walls and arrows),
# the first market's deals, and selling a pool building (two presses; the only way to remove one). The stalls in 3D
# hold the wares that are still for sale.
extends "res://godot/ui/core/screen.gd"

const Shelf := preload("res://godot/ui/core/shelf.gd")

var _shelf: Shelf
var _order: Array = []

func shows_hud() -> bool: return true
func can_pause() -> bool: return true
func music() -> String: return "camp"
func shelf_node() -> Node: return _shelf

func enter(_d := {}) -> void:
	guide_screen = "shop"
	var run: Dictionary = main.run
	var C: Dictionary = Run.CFG()
	var items: Array = run.shop.items if run.get("shop") != null else []
	var col := make_column(10)
	col.add_child(Kit.ribbon(Run.NAMES().get("shop", "Market"), "", "red"))
	col.add_child(Kit.spacer(0, 0, true))
	var box := make_inspector()
	_stock(items, {"inspector": box, "columns": mini(7, items.size()), "width": 152, "gap": 14})
	_shelf.set_meta("tut", "shopWares")
	col.add_child(section("For sale"))
	col.add_child(centered(_shelf))
	# selling
	var sell := GridContainer.new(); sell.columns = 3
	sell.add_theme_constant_override("h_separation", 14); sell.add_theme_constant_override("v_separation", 10)
	var can_sell: bool = run.pool.size() > int(C.minPool)
	for p in run.pool:
		var d = Run.defFor(p)
		var row := Kit.hbox(8)
		row.add_child(Kit.deck_pic(d, main.pictures.picture(d), 56))
		var nl := Kit.label(GD.DEF[p.id].name + ("  Lv %d" % (1 + int(p.head)) if int(p.get("head", 0)) else ""), "Small", false)
		nl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		nl.clip_text = true
		row.add_child(nl)
		var v := int(Run.sellValue(run, p.key))
		var b := Kit.btn("+%d" % v, "", null, "", "coin")
		b.icon = Icons.run_icon("crown", 64)
		b.icon_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		b.custom_minimum_size.x = 124
		b.disabled = not can_sell
		var key: String = p.key
		Kit.two_tap(b, "Sell?", func(): main.run_act("shopSell", [key]))
		b.set_meta("tut", "shopSell")
		row.add_child(b)
		var pn := Kit.panel("Shade", row)
		pn.custom_minimum_size = Vector2(390, 0)
		sell.add_child(pn)
	var sc := ScrollContainer.new()
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	sc.custom_minimum_size = Vector2(0, 200)
	sc.add_child(sell)
	col.add_child(section("Sell a building"))
	col.add_child(sc)
	main.stage.show_scene("market", {"items": _scene_items(items)}, "shop%d@%s" % [int(run.seed), str(run.at)] + str(items.map(func(x): return x.sold)))
	var lv := Kit.btn("Leave market", "gold", func(): main.run_act("leave"), "main")
	lv.set_meta("tut", "shopLeave")
	lv.custom_minimum_size = Vector2(320, 76)
	action_bar([lv])

# the shelf of wares, buildings first; it opens on o.sel, else on the first ware you can buy
func _stock(items: Array, o: Dictionary) -> void:
	_order = []
	for k in ["building", "relic", "tower"]:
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
		w.detail = func(): return Kit.sheet(d, {"picture": main.pictures.picture(d), "extra": _deal_line(it)})
	elif it.kind == "relic":
		var r = Run.RELIC(it.id)
		w.name = r.name; w.icon = Icons.relic(it.id, 192); w.rarity_col = Color("#7E5BC2")
		w.detail = func(): return _relic_detail(it)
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
	var v := Kit.vbox(12, [main.relic_sheet(it.id)])
	var dl := _deal_line(it)
	if dl != "": v.add_child(Kit.rich(dl, "InkRich"))
	return v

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
	var b := Kit.btn("Sold" if it.sold else "Buy: %d crowns" % int(it.price), "" if it.sold else "gold", func(): _buy(i), "alt", "coin")
	b.disabled = it.sold or float(main.run.crowns) < float(it.price)
	b.custom_minimum_size = Vector2(360, 70)
	return b

func _buy(i: int) -> void:
	main.run_act("shopBuy", [i])

func default_focus() -> Control:
	return _shelf.tile(maxi(0, _shelf.sel)) if _shelf else null
