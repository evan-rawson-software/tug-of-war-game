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

func enter(_d := {}) -> void:
	guide_screen = "shop"
	var run: Dictionary = main.run
	var C: Dictionary = Run.CFG()
	var items: Array = run.shop.items if run.get("shop") != null else []
	var col := make_column(10)
	col.add_child(Kit.ribbon(Run.NAMES().get("shop", "Market"), "You have %d crowns. Selling is the only way to remove a building from your pool." % int(run.crowns), "red"))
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
		row.add_child(Kit.icon(main.pictures.picture(d), 54))
		var nl := Kit.label(GD.DEF[p.id].name + ("  +%d" % int(p.head) if int(p.get("head", 0)) else ""), "Small", false)
		nl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		nl.clip_text = true
		row.add_child(nl)
		var v := int(Run.sellValue(run, p.key))
		var b := Kit.btn("Sell +%d" % v, "", null, "", "coin")
		b.disabled = not can_sell
		var key: String = p.key
		Kit.two_tap(b, "Press again to sell", func(): main.run_act("shopSell", [key]))
		b.set_meta("tut", "shopSell")
		row.add_child(b)
		var pn := Kit.panel("Shade", row)
		pn.custom_minimum_size = Vector2(390, 0)
		sell.add_child(pn)
	var sc := ScrollContainer.new()
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	sc.custom_minimum_size = Vector2(0, 190)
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
		var d: Dictionary = GD.DEF[it.id]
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
		if it.kind == "building": x.def = GD.DEF[it.id]
		return x)

func _deal_line(it: Dictionary) -> String:
	if not (it.get("cheap", false) or it.get("dealGone", false)): return ""
	var C: Dictionary = Run.CFG()
	var full: float = float(C.price[GD.DEF[it.id].rarity]) if it.kind == "building" else float(C.relicPrice)
	if it.get("dealGone", false): return "[color=#8a5a14][b]You took another deal, so this is full price now.[/b][/color]"
	return "[color=#8a5a14][b]First market deal: %d crowns instead of %d.%s[/b][/color]" % [int(it.price), int(full), " Take one deal; the others go back to full price." if C.firstShopOneDeal else ""]

func _relic_detail(it: Dictionary) -> Control:
	var r = Run.RELIC(it.id)
	var v := Kit.vbox(12)
	var top := Kit.hbox(14)
	top.add_child(Kit.icon(Icons.relic(it.id, 192), 110))
	var tv := Kit.vbox(4)
	tv.add_child(Kit.label(r.name, "InkHeading", true))
	tv.add_child(Kit.label(("Rule relic: " + str(r.get("short", ""))) if r.get("rule") else "Relic", "InkSmall", true))
	top.add_child(tv)
	v.add_child(top)
	var txt := Run.describeRelic(it.id).trim_prefix(r.name + ": ")
	v.add_child(Kit.label(txt.substr(0, 1).to_upper() + txt.substr(1), "Ink", true))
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
	tv.add_child(Kit.label("Tower upgrade", "InkSmall"))
	top.add_child(tv)
	v.add_child(top)
	v.add_child(Kit.rich("[b]Tower %s[/b]: +%d starting %s in every battle this run." % ["walls" if hpw else "arrows", int(it.amount), "life" if hpw else "damage"], "InkRich"))
	v.add_child(Kit.label(main.tower_line(), "InkSmall", true))
	return v

func _buy_btn(i: int) -> Button:
	var it: Dictionary = main.run.shop.items[i]
	var b := Kit.btn("Sold" if it.sold else "Buy: %d crowns" % int(it.price), "" if it.sold else "gold", func(): _buy(i), "alt", "coin")
	b.disabled = it.sold or float(main.run.crowns) < float(it.price)
	b.custom_minimum_size = Vector2(360, 70)
	return b

func _buy(i: int) -> void:
	var sel := _shelf.sel
	if main.coop != null:   # co-op: the host buys it; the market comes back with the new view
		main.run_act("shopBuy", [i])
		return
	var ok := Run.shopBuy(main.run, i)
	if ok:
		main.save_run()
		main.hud.refresh(main.run)
		# rebuild in place so the market keeps your place on the shelf
		main.show_screen("shop", {}, true)
		await get_tree().process_frame
		var s = main.screen
		if s and s._shelf:
			s._shelf.select(sel, false)
			if GameSettings.pad_mode or main.kbd_mode:
				var t = s._shelf.tile(sel)
				if t: t.grab_focus()
	else:
		GameAudio.ui("deny")

func default_focus() -> Control:
	return _shelf.tile(maxi(0, _shelf.sel)) if _shelf else null
