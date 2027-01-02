# Offers: one of five buildings after a battle (rarer ones from an elite, Bronze after a loss), or crowns for skipping them.
# An elite's relic, or a dare's building, is picked first; in an Endless run the last boss's boon before that, and an elite's once you
# have every relic. The 3D scene puts what is offered on stone pedestals.
extends "res://godot/ui/core/screen.gd"

const RelicFrame := preload("res://godot/ui/core/relic_frame.gd")
const UITheme := preload("res://godot/ui/theme/ui_theme.gd")
const Shelf := preload("res://godot/ui/core/shelf.gd")
const CT := preload("res://godot/ui/core/card_text.gd")
const Sim := preload("res://godot/sim/sim.gd")
const TagCounts := preload("res://godot/ui/core/tag_counts.gd")
const BoonUI := preload("res://godot/ui/core/boon_ui.gd")
const TeamCounts := preload("res://godot/ui/core/team_counts.gd")

const PRIZE_H := 300   # a relic's or a boon's card

var shelf: Shelf
var _items: Array = []
var _box: VBoxContainer
var _team: TeamCounts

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
		"boss": ["Boss defeated", ""],
		"loss": ["Defeat", ""],
	}.get(o.kind, ["Reward", ""])
	var col := make_column(10)
	# what you won sits beside the ribbon: under it, it would cover the prizes on the pedestals
	col.add_child(Kit.ribbon(head[0], head[1], {"loss": "blue"}.get(o.kind, "red"), _gained(o)))
	col.add_child(Kit.spacer(0, 0, true))
	_box = make_inspector()
	if o.get("boons") != null:
		for i in o.boons.size():
			_items.append(BoonUI.card(run, o.boons[i]).merged({"height": PRIZE_H, "actions": func(): return [_take_btn("Take", func(): _pick("boon", i))]}))
		_first(col, "Take 1 boon", {"defs": [], "boons": o.boons}, "boons%d@%s/%d" % [int(run.seed), str(run.at), Run.loopOf(run)])
		return
	# an elite win: pick one of the relics first (owner's decision after the tenth playtest, "Pick of three")
	if o.get("relics") != null and o.relics.size():
		for i in o.relics.size():
			var id: String = o.relics[i]
			var r = Run.RELIC(id)
			_items.append({"name": r.name, "height": PRIZE_H, "icon": Icons.relic(id, 192), "relic": id, "brings": TagCounts.relic_brings(run, id), "whose": r.has("rule"),
				"detail": _relic_detail.bind(id), "actions": func(): return [_take_btn("Take", func(): _pick("relic", i))]})
		_first(col, "Take 2 relics" if int(Sim.orf(o.get("relicPicks"), 1.0)) > 1 else "Take 1 relic", {"defs": [], "relics": o.relics}, "relics%d@%s/%d" % [int(run.seed), str(run.at), o.relics.size()])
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
		var own: int = run.pool.filter(func(e): return e.id == bl[i]).size() if TagCounts.copies_count(run) or d.faction == "Automata" else 0   # copies that count: ×2 on what would be the second
		_items.append({"def": d, "brings": brings, "count": own + 1 if own else 0, "detail": func(): return Kit.sheet(d, {"picture": main.pictures.picture(d), "mine": main.run, "tight": under_strip() > 0, "brings": brings, "title": main.pool_title(), "level": main.starts_at(), "gold": true}),
			"actions": func(): return [_take_btn(_take_word(), func(): _take_building(i))]})
	col.add_child(_heading("Take 1 building"))
	shelf = Shelf.new()
	shelf.setup(_items, {"inspector": _box, "sel": int(o.unique) if o.get("unique") != null else 0, "width": 200, "columns": mini(_items.size(), 5)})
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

# what is picked before the buildings: a boon or a relic, on a wide card each
func _first(col: VBoxContainer, title: String, scene: Dictionary, key: String) -> void:
	col.add_child(_heading(title))
	shelf = Shelf.new()
	shelf.setup(_items, {"inspector": _box, "sel": 0, "width": 240, "hover": true})
	col.add_child(centered(shelf))
	main.stage.show_scene("spoils", scene, key)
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
			"detail": func(): return Kit.sheet(d, {"picture": main.pictures.picture(d), "mine": main.run, "tight": under_strip() > 0, "brings": brings, "title": main.pool_title(p), "level": main.starts_at(p), "gold": true}),
			"actions": func(): return [_take_btn(_take_word(), func(): _take_prize(i))]})
	var less: bool = o.prize.size() < run.pool.size()      # some of the deck isn't here: there is only one of those
	col.add_child(_heading(("Copy 1 building (no Heroes or Uniques)" if less else "Copy 1 of your buildings") if o.dare == "duel" else "Take a Gold building"))
	shelf = Shelf.new()
	var w := 196 if n <= 5 else 150
	shelf.setup(_items, {"inspector": _box, "sel": 0, "width": w, "columns": mini(n, 5 if n <= 5 else 7), "gap": 22 if n <= 5 else 18})
	col.add_child(deck_scroll(shelf, n, 7, w, 18) if n > 5 else centered(shelf))
	main.stage.show_scene("spoils", {"defs": defs.slice(0, 6)}, "prize%s%d@%s" % [o.dare, int(run.seed), str(run.at)])
	action_bar([Kit.btn("Leave it", "", func(): _pick("prize", -1), "", "back")])
	_wire()

func _take_prize(i: int) -> void:
	var p: Dictionary = main.run.offer.prize[i]
	_take_as("prize", i, Run.defFor(p), p)

func _back_to_map() -> void:
	main.run.phase = "map"
	main.go()

# the heading over the cards; in co-op everyone's faction and element counts stand on its bar
func _heading(title: String, extra := []) -> Control:
	if not TeamCounts.has(main.run): return section(title, extra)
	_team = TeamCounts.new().setup(main.run, 830.0)
	var bar := section(title, extra + [_team])
	var l: Label = bar.get_child(0).get_child(0)   # it has the height for two lines
	l.clip_text = false
	l.text_overrun_behavior = TextServer.OVERRUN_NO_TRIMMING
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	return bar

func _wire() -> void:
	if shelf:
		if _team: _team.follow(shelf)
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
	_take_as("building", i, _items[i].def, null)

# with a full deck one of yours goes for it (deck_window.gd)
func _take_word() -> String: return "Swap one out" if Run.deckFull(main.run) else "Take"
func _take_as(what: String, i: int, d: Dictionary, e) -> void:
	if not Run.deckFull(main.run):
		_pick(what, i)
		return
	var m := main   # the window outlives this screen when a partner's step draws it again
	var still := func():
		var o = m.run.get("offer")
		if m.run.phase != "reward" or o == null or (o.get("prize") != null) != (what == "prize"): return false
		return o.prize.size() > i and Run.defFor(o.prize[i]).id == d.id if what == "prize" else o.buildings.size() > i and o.buildings[i] == Run.Sim.base_id(d)
	var t := {"def": d, "title": main.pool_title(e), "level": main.starts_at(e), "price": 0, "act": "pick", "args": [what, i], "still": still}
	if what == "building" and main.run.offer.get("canSkip", false): t.skip = main.run.offer.skipValue
	main.show_pool(t)

func _pick(what: String, i: int) -> void:
	main.run_act("pick", [what, i])

# what the stop paid: crowns, and an elite's relic, as icons
func _gained(o: Dictionary) -> Control:
	var g: Dictionary = o.get("gained") if o.get("gained") != null else {}
	var h := Kit.vbox(0)   # one under the other: between the ribbon and the side panel there is only so much room
	h.alignment = BoxContainer.ALIGNMENT_CENTER
	if g.get("crowns") != null and float(g.crowns) > 0:
		h.add_child(Kit.chip(Icons.run_icon("crown", 96), "+%d" % int(g.crowns), "Value", 40, "Crowns"))
	if float(Run.Sim.orf(g.get("gold"), 0.0)) > 0:
		h.add_child(Kit.chip(load("res://godot/battle_ui/icons/coin.svg"), "+%d" % int(g.gold), "Value", 40, "More gold at the start of every battle"))
	if h.get_child_count() > 1:   # two lines as high as the ribbon
		for c in h.get_children():
			(c.get_child(0) as Control).custom_minimum_size = Vector2(34, 34)
			(c.get_child(1) as Label).add_theme_font_size_override("font_size", UITheme.least(28))
	if g.get("relic") != null:
		h.add_child(RelicFrame.token(g.relic, 46, Run.describeRelic(g.relic)))
	return Kit.panel("Shade", h) if h.get_child_count() else null

func _crown(b: Button) -> Button:
	b.icon = Icons.run_icon("crown", 64)
	b.icon_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	return b

func _relic_detail(id: String) -> Control:
	return main.relic_sheet(id, TagCounts.relic_brings(main.run, id))

func default_focus() -> Control:
	return shelf.tile(maxi(0, shelf.sel)) if shelf else null
