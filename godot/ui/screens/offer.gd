# Offers: one of five buildings after a battle (rarer ones from an elite, Bronze after a loss), or crowns for skipping them.
# An elite's relic, or a dare's building, is picked first. The 3D scene puts what is offered on stone pedestals.
extends "res://godot/ui/core/screen.gd"

const Shelf := preload("res://godot/ui/core/shelf.gd")
const CT := preload("res://godot/ui/core/card_text.gd")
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
		"loss": ["Defeat", ""],
	}.get(o.kind, ["Reward", ""])
	var col := make_column(10)
	# what you won sits beside the ribbon: under it, it would cover the prizes on the pedestals
	col.add_child(Kit.ribbon(head[0], head[1], {"loss": "blue"}.get(o.kind, "red"), _gained(o)))
	col.add_child(Kit.spacer(0, 0, true))
	_box = make_inspector()
	# an elite win: pick one of the relics first (owner's decision after the tenth playtest, "Pick of three")
	if o.get("relics") != null and o.relics.size():
		for i in o.relics.size():
			var id: String = o.relics[i]
			var r = Run.RELIC(id)
			_items.append({"name": r.name, "icon": Icons.relic(id, 192), "rarity_col": Color("#7E5BC2"), "brings": TagCounts.relic_brings(run, id),
				"detail": _relic_detail.bind(id), "actions": func(): return [_take_btn("Take", func(): _pick("relic", i))]})
		col.add_child(section("Take two relics" if int(Sim.orf(o.get("relicPicks"), 1.0)) > 1 else "Take one relic", _raised(o)))
		shelf = Shelf.new()
		shelf.setup(_items, {"inspector": _box, "sel": 0, "width": 200})
		col.add_child(centered(shelf))
		main.stage.show_scene("spoils", {"defs": [], "relics": o.relics}, "relics%d@%s/%d" % [int(run.seed), str(run.at), o.relics.size()])
		_wire()
		return
	if o.get("prize") != null:
		_prize(col, o)
		return
	var bl: Array = o.get("buildings", [])
	var defs := []
	for i in bl.size():
		var rolls: Array = o.get("rolls") if o.get("rolls") != null else []
		var d: Dictionary = Run.offerDef(bl[i], rolls[i] if i < rolls.size() else null)
		defs.append(d)
		var brings := TagCounts.brings(run, d)
		_items.append({"def": d, "brings": brings, "detail": func(): return Kit.sheet(d, {"picture": main.pictures.picture(d), "brings": brings, "title": main.pool_title(), "level": main.starts_at(), "gold": true}),
			"actions": func(): return [_take_btn(_take_word(), func(): _take_building(i))]})
	col.add_child(section("Take one building", _raised(o)))
	shelf = Shelf.new()
	shelf.setup(_items, {"inspector": _box, "sel": 0, "width": 200, "columns": mini(_items.size(), 5)})
	shelf.set_meta("tut", "rewardCards")
	col.add_child(centered(shelf))
	main.stage.show_scene("spoils", {"defs": defs}, "offer%d@%s%s" % [int(run.seed), str(run.at), o.kind])
	var bar := []
	if o.get("canSkip", false):
		var sk := _crown(Kit.btn("Skip  +%d" % int(o.skipValue), "", func(): main.run_act("skip"), "", "back"))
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
		_items.append({"def": d, "brings": brings, "foot": "Lv %d" % main.starts_at(p) if int(p.head) else "",
			"detail": func(): return Kit.sheet(d, {"picture": main.pictures.picture(d), "brings": brings, "title": main.pool_title(p), "level": main.starts_at(p), "gold": true}),
			"actions": func(): return [_take_btn(_take_word(), func(): _take_prize(i))]})
	col.add_child(section("Copy one of your buildings" if o.dare == "duel" else "Take a Gold building"))
	shelf = Shelf.new()
	var w := 196 if n <= 5 else 150
	shelf.setup(_items, {"inspector": _box, "sel": 0, "width": w, "columns": mini(n, 5 if n <= 5 else 7), "gap": 22 if n <= 5 else 18})
	col.add_child(deck_scroll(shelf, n, 7, w, 18) if n > 5 else centered(shelf))
	main.stage.show_scene("spoils", {"defs": defs.slice(0, 6)}, "prize%s%d@%s" % [o.dare, int(run.seed), str(run.at)])
	action_bar([Kit.btn("Leave it", "", func(): _pick("prize", -1), "", "back")])
	_wire()

func _take_prize(i: int) -> void:
	var p: Dictionary = main.run.offer.prize[i]
	_take_as("prize", i, Run.defFor(p), p, func(): return main.run.phase == "reward" and main.run.offer != null and main.run.offer.get("prize") != null and i < main.run.offer.prize.size() and Run.defFor(main.run.offer.prize[i]) == Run.defFor(p))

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

func _take_building(i: int) -> void:
	var o: Dictionary = main.run.offer
	var id: String = o.buildings[i]
	_take_as("building", i, _items[i].def, null, func(): return main.run.phase == "reward" and main.run.offer != null and main.run.offer.get("prize") == null and main.run.offer.buildings.size() > i and main.run.offer.buildings[i] == id)

# with a full deck one of yours goes for it (deck_window.gd)
func _take_word() -> String: return "Swap one out" if Run.deckFull(main.run) else "Take"
func _take_as(what: String, i: int, d: Dictionary, e, still: Callable) -> void:
	if not Run.deckFull(main.run):
		_pick(what, i)
		return
	var t := {"def": d, "title": main.pool_title(e), "level": main.starts_at(e), "price": 0, "act": "pick", "args": [what, i], "still": still}
	if what == "building" and main.run.offer.get("canSkip", false): t.skip = main.run.offer.skipValue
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
	if g.get("relic") != null:
		h.add_child(Kit.icon(Icons.relic(g.relic, 96), 40, Run.describeRelic(g.relic)))
	return Kit.panel("Shade", h) if h.get_child_count() else null

# the buildings the Oath of Three raised, on the heading's bar: beside the ribbon they would run under the inspector
func _raised(o: Dictionary) -> Array:
	var out := []
	for k in (o.get("gained") if o.get("gained") != null else {}).get("heads", []):
		var e = Run.entry(main.run, k)
		if e != null: out.append(Kit.chip(main.pictures.picture(Run.defFor(e)), "Lv %d" % (1 + Run.headOf(e)), "Subhead", 52, Run.defFor(e).name))
	return out

func _crown(b: Button) -> Button:
	b.icon = Icons.run_icon("crown", 64)
	b.icon_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	return b

func _relic_detail(id: String) -> Control:
	return main.relic_sheet(id, 110, TagCounts.relic_brings(main.run, id))

func default_focus() -> Control:
	return shelf.tile(maxi(0, shelf.sel)) if shelf else null
