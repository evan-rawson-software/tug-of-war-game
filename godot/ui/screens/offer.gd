# Offers: a win's reward (a building or a head start for one you own, rerolls for crowns,
# skip for crowns), an elite's relic pick of three then its rarer buildings, and a loss's Bronze building with the
# counter to the armour that beat you. The 3D scene puts what is offered on stone pedestals.
extends "res://godot/ui/core/screen.gd"

const Shelf := preload("res://godot/ui/core/shelf.gd")
const CT := preload("res://godot/ui/core/card_text.gd")
const Bag := preload("res://godot/run/bag.gd")
const Sim := preload("res://godot/sim/sim.gd")
const TagCounts := preload("res://godot/ui/core/tag_counts.gd")

var shelf: Shelf
var _items: Array = []
var _box: VBoxContainer

func shows_hud() -> bool: return true
func can_pause() -> bool: return true
func music() -> String: return "camp"
func shelf_node() -> Node: return shelf

func enter(_d := {}) -> void:
	var run: Dictionary = main.run
	var o = run.offer
	guide_screen = "reward"
	if o == null:
		add_child(Kit.label("No offer", "Heading"))
		action_bar([Kit.btn("Back to the map", "gold", _back_to_map, "main")])
		return
	var C: Dictionary = Run.CFG()
	var head: Array = {
		"win": ["Victory", ""],
		"elite": ["Elite defeated", ""],
		"midboss": ["Mid-run boss defeated", ""],
		"loss": ["Defeat", _counter_line(o)],
	}.get(o.kind, ["Reward", ""])
	var col := make_column(10)
	col.add_child(Kit.ribbon(head[0], head[1], {"loss": "blue"}.get(o.kind, "red")))
	var got := _gained(o)
	if got: col.add_child(centered(got))
	col.add_child(Kit.spacer(0, 0, true))
	_box = make_inspector()
	# an elite win: pick one of the relics first (owner's decision after the tenth playtest, "Pick of three")
	if o.get("relics") != null and o.relics.size():
		for i in o.relics.size():
			var id: String = o.relics[i]
			var r = Run.RELIC(id)
			_items.append({"name": r.name, "icon": Icons.relic(id, 192), "rarity_col": Color("#7E5BC2"), "brings": TagCounts.relic_brings(run, id),
				"detail": _relic_detail.bind(id), "actions": func(): return [_take_btn("Take", func(): _pick("relic", i))]})
		col.add_child(section("Take two relics" if int(Sim.orf(o.get("relicPicks"), 1.0)) > 1 else "Take one relic"))
		shelf = Shelf.new()
		shelf.setup(_items, {"inspector": _box, "sel": 0, "width": 200})
		col.add_child(centered(shelf))
		main.stage.show_scene("spoils", {"defs": [], "relics": o.relics}, "relics%d@%s/%d" % [int(run.seed), str(run.at), o.relics.size()])
		_wire()
		return
	if o.get("prize") != null:
		_prize(col, o)
		return
	var rc: Dictionary = o.get("rerollCost", {})
	var bl: Array = o.get("buildings", [])
	var ups: Array = o.get("upgrades", []) if o.get("upgrades") != null else []
	var defs := []
	# buildings on the left and upgrades on the right, each under its own heading with its own reroll
	var split: bool = bl.size() >= 2 and ups.size() >= 2 and bl.size() + ups.size() <= 6
	for i in bl.size():
		var rolls: Array = o.get("rolls") if o.get("rolls") != null else []
		var d: Dictionary = Run.offerDef(bl[i], rolls[i] if i < rolls.size() else null)
		defs.append(d)
		# its gold cost in battle on the card (Evan, 2026-12-19, after critic pass 11: "Add all three")
		var brings := TagCounts.brings(run, d)
		_items.append({"def": d, "gold": int(d.cost), "brings": brings, "detail": func(): return Kit.sheet(d, {"picture": main.pictures.picture(d), "brings": brings}),
			"actions": func(): return [_take_btn("Take" if Bag.spot(run, bl[i]) != null else "Make room", func(): _take_building(i))]})
	for i in ups.size():
		var p = Run.entry(run, ups[i])
		if p == null: continue
		var d = Run.defFor(p)
		defs.append(d)
		_items.append({"def": d, "foot": "Lv %d → %d" % [1 + int(p.get("head", 0)), 2 + int(p.get("head", 0))], "badge": "" if split else "Upgrade",
			"detail": func(): return _head_detail(p),
			"actions": func(): return [_take_btn("Take", func(): _pick("upgrade", i))]})
	var rr: Button = null
	var rr2: Button = null
	if rc.get("buildings") != null and bl.size():
		rr = _reroll_btn("buildings", int(rc.buildings), "Reroll", "alt")
	if rc.get("upgrades") != null and ups.size():
		rr2 = _reroll_btn("upgrades", int(rc.upgrades), "Reroll", "")
	var n := _items.size()
	var w := 180 if n > 5 else 196
	if split:
		var two := Kit.hbox(22)
		two.alignment = BoxContainer.ALIGNMENT_CENTER
		for g in [["Building", rr, bl.size()], ["Upgrade", rr2, ups.size()]]:
			var sec := section(g[0], [g[1]] if g[1] else [])
			sec.custom_minimum_size.x = g[2] * w + (g[2] - 1) * 22
			(sec.find_children("", "Label", true, false)[0] as Label).add_theme_font_size_override("font_size", 20)   # "Upgrade" fits beside its reroll
			two.add_child(sec)
		col.add_child(two)
	else:
		var btns := []
		for b in [rr, rr2]: if b: btns.append(b)
		if n: col.add_child(section("Take one", btns))
	shelf = Shelf.new()
	shelf.setup(_items, {"inspector": _box, "sel": 0, "width": w, "columns": mini(n, 6)})
	shelf.set_meta("tut", "rewardCards")
	col.add_child(centered(shelf))
	main.stage.show_scene("spoils", {"defs": defs}, "offer%d@%s%s" % [int(run.seed), str(run.at), o.kind])
	var bar := []
	if o.get("canSkip", false):
		var sk := _crown(Kit.btn("Skip  +%d" % int(o.skipValue), "", func(): main.run_act("skip"), "back"))
		sk.set_meta("tut", "rewardSkip")
		bar.append(sk)
	action_bar(bar)
	_wire()

# a dare's building, before the usual reward: a copy of one of yours, or a Gold one
func _prize(col: VBoxContainer, o: Dictionary) -> void:
	var run: Dictionary = main.run
	var n: int = o.prize.size()
	var defs := []
	for i in n:
		var p: Dictionary = o.prize[i]
		var d: Dictionary = Run.defFor(p)
		defs.append(d)
		var brings := TagCounts.brings(run, d)
		_items.append({"def": d, "gold": int(d.cost), "brings": brings, "foot": "Lv %d" % (1 + int(p.head)) if int(p.head) else "",
			"detail": func(): return Kit.sheet(d, {"picture": main.pictures.picture(d), "brings": brings, "level": 1 + int(p.head)}),
			"actions": func(): return [_take_btn("Take" if Bag.spot(run, p.id) != null else "Make room", func(): _take_prize(i))]})
	col.add_child(section("Copy one of your buildings" if o.dare == "duel" else "Take a Gold building"))
	shelf = Shelf.new()
	var w := 196 if n <= 5 else 150
	shelf.setup(_items, {"inspector": _box, "sel": 0, "width": w, "columns": mini(n, 5 if n <= 5 else 7), "gap": 22 if n <= 5 else 18})
	col.add_child(deck_scroll(shelf, n, 7, w, 18) if n > 5 else centered(shelf))
	main.stage.show_scene("spoils", {"defs": defs.slice(0, 6)}, "prize%s%d@%s" % [o.dare, int(run.seed), str(run.at)])
	action_bar([Kit.btn("Leave it", "", func(): _pick("prize", -1), "back")])
	_wire()

func _take_prize(i: int) -> void:
	var p: Dictionary = main.run.offer.prize[i]
	if Bag.spot(main.run, p.id) != null: _pick("prize", i)
	else: main.show_pool({"id": p.id, "label": "Take", "act": "pick", "args": ["prize", i], "roll": p.get("roll")})

func _back_to_map() -> void:
	main.run.phase = "map"
	main.go()

func _wire() -> void:
	if shelf:
		shelf.activated.connect(func(i): _take_index(i))

func _take_index(i: int) -> void:
	var it: Dictionary = _items[i]
	if it.has("actions"):
		var acts: Array = it.actions.call()
		if not acts.is_empty():
			acts[0].pressed.emit()

func _take_btn(text: String, fn: Callable) -> Button:
	var b := Kit.btn(text, "gold", fn, "main")
	b.custom_minimum_size = Vector2(420, 72)
	return b

# a building goes to the snuggest free place in the inventory; with none, the inventory opens with it waiting to be placed
func _take_building(i: int) -> void:
	var id = main.run.offer.buildings[i]
	if Bag.spot(main.run, id) != null: _pick("building", i)
	else:
		var t := {"id": id, "label": "Take", "act": "pick", "args": ["building", i]}
		var rolls = main.run.offer.get("rolls")
		if rolls != null: t.roll = rolls[i]
		if main.run.offer.get("canSkip", false): t.skip = main.run.offer.skipValue
		main.show_pool(t)

func _pick(what: String, i: int) -> void:
	main.run_act("pick", [what, i])

# what the stop paid: crowns, and an elite's relic, as icons
func _gained(o: Dictionary) -> Control:
	var g: Dictionary = o.get("gained") if o.get("gained") != null else {}
	var h := Kit.hbox(26)
	h.alignment = BoxContainer.ALIGNMENT_CENTER
	if g.get("crowns") != null and float(g.crowns) > 0:
		h.add_child(Kit.chip(Icons.run_icon("crown", 96), "+%d" % int(g.crowns), "Value", 40, "Crowns"))
	for k in g.get("heads", []):
		var e = Run.entry(main.run, k)
		if e != null: h.add_child(Kit.chip(main.pictures.picture(Run.defFor(e)), "Lv %d" % (1 + Run.headOf(e)), "Subhead", 52, Run.defFor(e).name))
	if g.get("relic") != null:
		var r = Run.RELIC(g.relic)
		h.add_child(Kit.chip(Icons.relic(g.relic, 96), str(r.name) if r else "", "Subhead", 40, Run.describeRelic(g.relic)))
	return Kit.panel("Shade", h) if h.get_child_count() else null

func _crown(b: Button) -> Button:
	b.icon = Icons.run_icon("crown", 64)
	b.icon_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	return b

func _reroll_btn(what: String, cost: int, text: String, pad: String) -> Button:
	var b := Kit.btn(text if cost == 0 else "%s  %d" % [text, cost], "", func(): main.run_act("reroll", [what]), pad)
	if cost > 0: _crown(b)
	b.disabled = float(main.run.crowns) < cost
	return b

func _counter_line(o: Dictionary) -> String:
	var cid = o.get("counterId")
	if cid == null or not GD.DEF.has(cid): return ""
	var armor := str(o.get("counterArmor", ""))
	return "%s is strong against the %s that beat you." % [GD.DEF[cid].name, "unarmored units" if armor == "Unarmored" else armor + " armor"]

func _relic_detail(id: String) -> Control:
	return main.relic_sheet(id, 110, TagCounts.relic_brings(main.run, id))

func _head_detail(p: Dictionary) -> Control:
	return main.upgrade_sheet(p)

func default_focus() -> Control:
	return shelf.tile(maxi(0, shelf.sel)) if shelf else null
