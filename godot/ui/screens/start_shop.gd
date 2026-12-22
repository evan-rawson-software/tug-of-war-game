# The starting shop (src/run-ui.js): the run opens with 160 crowns to spend on 8 buildings, one free reroll, and "Spend
# it or lose it" (Evan, 2026-12-21): crowns left over are gone once the run begins. It is the market's shelf (shop.gd)
# with your deck so far under it. Buying and rerolling draw it again in place (refresh), so nothing fades and the shelf
# keeps your place.
extends "res://godot/ui/screens/shop.gd"

const COLS := 4
const CARD_W := 166

func enter(d := {}) -> void:
	guide_screen = "startShop"
	var run: Dictionary = main.run
	var items: Array = run.shop.items
	var col := make_column(5)
	col.add_child(Kit.ribbon(Run.NAMES().get("startShop", "The Quartermaster"), "", "teal"))
	col.add_child(_purse(run))
	col.add_child(Kit.spacer(0, 0, true))
	var o := {"inspector": make_inspector(), "columns": COLS, "width": CARD_W, "gap": 14}
	if d.has("sel"): o.sel = d.sel
	_stock(items, o)
	_shelf.set_meta("tut", "startWares")
	col.add_child(centered(_shelf))
	col.add_child(Kit.spacer(0, 0, true))
	col.add_child(_deck(run))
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

# the run's rules changed something here (a buy, the reroll): the same screen again, where you left it
func refresh() -> void:
	var sel := _shelf.sel if _shelf else 0
	for c in get_children():
		c.name = "Old"
		c.visible = false
		c.queue_free()
	still = true
	enter({"sel": sel})
	main.hud.refresh(main.run)
	main.focus_default()

# leftover crowns that could still buy something in stock: beginning asks once more
func _can_spend(run: Dictionary) -> bool:
	return range(run.shop.items.size()).any(func(i): return Run.buyBlock(run, i) == "")

# under the ribbon: the crowns left, the rule, and the free reroll until it is used
func _purse(run: Dictionary) -> Control:
	var h := Kit.hbox(14)
	h.custom_minimum_size.y = 64
	h.mouse_filter = Control.MOUSE_FILTER_IGNORE
	h.add_child(_third())
	var line := Kit.hbox(12, [Kit.icon(Icons.run_icon("crown", 96), 34), Kit.label(str(int(run.crowns)), "Subhead"), Kit.spacer(6), Kit.label("Spend it or lose it", "Sub")])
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

# what you have bought so far, with a count per faction and element and the 2, 4 and 6 marks where a bonus switches on
func _deck(run: Dictionary) -> Control:
	var v := Kit.vbox(6)
	v.custom_minimum_size.y = 96
	var row := Kit.hbox(18)
	row.custom_minimum_size.y = 48
	row.add_child(Kit.label("Your deck", "Subhead"))
	var n := {}
	for p in run.pool:
		var d = Run.defFor(p)
		var nm := Kit.label(d.name, "Small")
		nm.clip_text = true
		nm.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		nm.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		var chip := Kit.hbox(6, [Kit.icon(main.pictures.picture(d), 48), nm])
		chip.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(chip)
		for k in ["f" + d.faction, "e" + d.element]: n[k] = int(n.get(k, 0)) + 1
	for i in range(run.pool.size(), 4):   # four columns: 160 crowns buy four buildings at most
		var gap := Kit.hbox(0)
		gap.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(gap)
	v.add_child(row)
	var keys := n.keys()
	keys.sort_custom(func(a, b): return (a[0] > b[0]) if a[0] != b[0] else n[a] > n[b])
	var counts := Kit.hbox(10)
	for k in keys:
		var tex: Texture2D = Icons.faction(k.substr(1), 64) if k[0] == "f" else Icons.element(k.substr(1), 64)
		var ch := Kit.chip(tex, str(n[k]), "Subhead", 30, "%s: %d" % [k.substr(1), n[k]])
		var pips := Kit.rich("", "")
		pips.fit_content = true; pips.autowrap_mode = TextServer.AUTOWRAP_OFF; pips.custom_minimum_size.x = 80
		pips.add_theme_font_size_override("normal_font_size", 20); pips.add_theme_font_size_override("bold_font_size", 20)
		var pt := ""
		for m in [2, 4, 6]:
			pt += ("[bgcolor=#c9932f][color=#2a1a08][b] %d [/b][/color][/bgcolor] " % m) if int(n[k]) >= m else ("[bgcolor=#2e2833][color=#8d8592] %d [/color][/bgcolor] " % m)
		pips.text = pt
		pips.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		ch.add_child(pips)
		counts.add_child(ch)
	v.add_child(counts)
	var pn := Kit.panel("Stone", v)
	pn.name = "Deck"
	return pn

func _buy_btn(i: int) -> Button:
	var it: Dictionary = main.run.shop.items[i]
	var why: String = Run.buyBlock(main.run, i)
	var b := Kit.btn({"sold": "Sold", "spawner": "Buy units first"}.get(why, "Buy: %d crowns" % int(it.price)), "" if it.sold else "gold", func(): _buy(i), "accept", "coin")
	b.disabled = why != ""
	b.custom_minimum_size = Vector2(360, 70)
	return b

func _ware(i: int, it: Dictionary) -> Dictionary:
	var w := super(i, it)
	w.gold = int(GD.DEF[it.id].cost)   # its gold cost in battle, as on the reward cards
	return w

func _buy(i: int) -> void:
	main.run_act("shopBuy", [i])
