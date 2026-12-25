# The Wayfarer's Market: one shelf of wares (buildings, relics, tower walls and arrows),
# one more place in your deck, the first market's deals, and your deck under it, where buildings are sold. The stalls in 3D
# hold the wares that are still for sale.
extends "res://godot/ui/core/screen.gd"

const Shelf := preload("res://godot/ui/core/shelf.gd")
const Theme_ := preload("res://godot/ui/theme/ui_theme.gd")
const DeckView := preload("res://godot/ui/core/deck_view.gd")
const TagCounts := preload("res://godot/ui/core/tag_counts.gd")
const TeamCounts := preload("res://godot/ui/core/team_counts.gd")

var _shelf: Shelf
var _order: Array = []
var _relic_w := 178   # a relic's card, wider than the others
var _tall := false    # a small window's larger writing: the cards are taller
var deck: DeckView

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
	# a relic says what it does on its card, which takes a wider one; the others share the rest
	var gap := 10 if items.size() > 8 else (12 if tight else 14)
	var relics := items.filter(func(x): return x.kind == "relic").size()
	_tall = relics > 0 and Theme_.shrink > 0.0
	if _tall: col.offset_bottom = -60   # beside the Leave button, in a window that is taller for its width
	_relic_w = 172 if items.size() > 8 else 178
	var w := 152 if not tight else 138
	if relics < items.size(): w = mini(w, (1196 - gap * (items.size() - 1) - relics * _relic_w) / (items.size() - relics))
	_stock(items, {"inspector": box, "columns": items.size(), "width": w, "gap": gap})
	_shelf.set_meta("tut", "shopWares")
	col.add_child(centered(_shelf))
	col.add_child(Kit.spacer(0, 0, true))
	col.add_child(_deck_row(true, box))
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

# above the buildings, which come first on the shelf
func _reroll_row(anchor: String) -> Control:
	var h := Kit.hbox(0)
	h.custom_minimum_size.y = 64
	var b := _reroll_btn()
	if b:
		b.set_meta("tut", anchor)
		h.add_child(b)
	return h

# your deck under the wares, with the counts beside it: buildings you buy land in it, and it is where you sell them
func _deck_row(sell: bool, box: Container) -> Control:
	var w := 138 if Theme_.shrink > 0.0 else (112 if relic_room() else 122)   # a small window is taller for its width, and its writing larger
	var h := Kit.hbox(18)
	h.name = "Deck"
	h.set_meta("tut", "shopSell")
	deck = DeckView.new()
	_shelf.share(deck)
	deck.build(main, {"inspector": box, "quiet": true, "width": w, "room": 900, "sell": sell})
	deck.sold.connect(func(k): main.run_act("shopSell", [k]))
	h.add_child(Kit.panel("DarkCard", deck))
	var team = null
	if TeamCounts.has(main.run):   # co-op: everyone's, yours first
		team = TeamCounts.new().setup(main.run, 1244.0 - 18 - deck.get_combined_minimum_size().x - 92)
		team.follow(_shelf)
		team.follow(deck)
	var counts := Kit.panel("DarkCard", team if team != null else TagCounts.new().setup(main.run))
	counts.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	counts.mouse_filter = Control.MOUSE_FILTER_IGNORE
	h.add_child(counts)
	return h

# the shelf of wares, buildings first; it opens on o.sel, else on the first ware you can buy
func _stock(items: Array, o: Dictionary) -> void:
	_order = []
	for k in ["building", "relic", "retune", "slot", "tower"]:
		for i in items.size():
			if items[i].kind == k: _order.append(i)
	var first_buy := -1
	for j in _order.size():
		var it: Dictionary = items[_order[j]]
		if first_buy < 0 and not it.sold and float(main.run.crowns) >= float(it.price): first_buy = j
	for j in _order.size():   # a unique building is what you look at first
		if items[_order[j]].kind == "building" and Run.isUnique(items[_order[j]].id) and not items[_order[j]].sold: first_buy = j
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
		w.detail = func(): return Kit.sheet(d, {"picture": main.pictures.picture(d), "tight": under_strip() > 0, "extra": _deal_line(it), "brings": w.brings, "title": main.pool_title(), "level": main.starts_at(), "gold": true})
	elif it.kind == "relic":
		var r = Run.RELIC(it.id)
		w.name = r.name; w.line = Run.relicShort(it.id); w.width = _relic_w; w.height = 214; w.icon = Icons.relic(it.id, 192); w.rarity_col = Color("#7E5BC2")
		w.brings = TagCounts.relic_brings(main.run, it.id) if not it.sold else {}
		w.detail = func(): return _relic_detail(it)
	elif it.kind == "retune":
		w.name = "New element"
		w.icon = Icons.elements_ring(160); w.rarity_col = Pal.BRASS
		w.detail = func(): return Kit.vbox(12, [Kit.hbox(14, [Kit.icon(Icons.elements_ring(160), 100), Kit.label("New element", "InkHeading")])] + ([] if it.sold else [Kit.rich("Changes 1 building's element.", "InkRich")]))
	elif it.kind == "slot":
		w.name = "Bigger deck"
		w.icon = Icons.glyph("deck", Color("#5a3a0c"), 160, 1.8); w.rarity_col = Pal.BRASS
		w.detail = func(): return _slot_detail(it)
	else:
		w.name = "Tower " + ("walls" if it.id == "hp" else "arrows")
		w.icon = Icons.glyph("walls" if it.id == "hp" else "arrows", Color("#5a3a0c"), 160, 1.8); w.rarity_col = Pal.BRASS
		w.detail = func(): return _tower_detail(it)
	if _tall: w.height = 300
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
	return "[color=#8a5a14][b]Usually %d crowns.%s[/b][/color]" % [int(full), " You can buy only 1 deal." if C.firstShopOneDeal else ""]

func _relic_detail(it: Dictionary) -> Control:
	var v := Kit.vbox(12, [main.relic_sheet(it.id, {} if it.sold else TagCounts.relic_brings(main.run, it.id))])
	var dl := _deal_line(it)
	if dl != "": v.add_child(Kit.rich("[center]%s[/center]" % dl, "InkRich"))
	return v

func _slot_detail(it: Dictionary) -> Control:
	var top := Kit.hbox(14, [Kit.icon(Icons.glyph("deck", Color("#5a3a0c"), 160, 1.8), 100), Kit.label("Bigger deck", "InkHeading")])
	return Kit.vbox(12, [top, Kit.rich("Your deck can hold 1 more building.", "InkRich")] if not it.sold else [top])

func _tower_detail(it: Dictionary) -> Control:
	var v := Kit.vbox(12)
	var hpw: bool = it.id == "hp"
	var top := Kit.hbox(14)
	top.add_child(Kit.icon(Icons.glyph("walls" if hpw else "arrows", Color("#5a3a0c"), 160, 1.8), 100))
	var tv := Kit.vbox(4)
	tv.add_child(Kit.label("Tower " + ("walls" if hpw else "arrows"), "InkHeading"))
	top.add_child(tv)
	v.add_child(top)
	v.add_child(Kit.rich("Your tower: +%d %s for the rest of the run." % [int(it.amount), "max health" if hpw else "damage"], "InkRich"))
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

# a Buy button; for a building it says Swap one out while the deck is full
func _buy_as(i: int, text: String, off: bool, pad: String) -> Button:
	var it: Dictionary = main.run.shop.items[i]
	var full: bool = not off and it.kind == "building" and Run.deckFull(main.run)
	var b := Kit.btn("Swap one out" if full else text, "" if it.sold else "gold", func(): _buy(i), pad, "page" if full else "coin")
	b.disabled = off
	b.custom_minimum_size = Vector2(360, 70)
	return b

func _buy(i: int) -> void:
	var it: Dictionary = main.run.shop.items[i]
	if it.kind == "retune":
		if main.run.pool.any(func(e): return Run.canRetune(main.run, i, e.key)): main.show_screen("retune", {"ware": i})
		return
	if Run.buyBlock(main.run, i) == "full" and main.run.phase == "shop":
		var id: String = it.id
		var m := main   # the window outlives this screen when a partner's step draws it again
		main.show_pool({"def": Run.offerDef(id, it.get("roll")), "title": main.pool_title(), "level": main.starts_at(), "price": it.price, "act": "shopBuy", "args": [i], "still": func():
			var sh = m.run.get("shop")
			return m.run.phase == "shop" and sh != null and i < sh.items.size() and sh.items[i].id == id and Run.buyBlock(m.run, i) == "full"})
	else: main.run_act("shopBuy", [i])

func default_focus() -> Control:
	return _shelf.tile(maxi(0, _shelf.sel)) if _shelf else null
