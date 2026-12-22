# Offers (src/run-ui.js renderOffer): the starting draft (keep 4 of the 6 offered, one free reroll, what you have
# drafted so far with a count of each faction and element), a win's reward (a building or a head start for one you own,
# rerolls for crowns, skip for crowns), an elite's relic pick of three then its rarer buildings, and a loss's Bronze
# building with the counter to the armour that beat you. The 3D scene puts what is offered on stone pedestals.
extends "res://godot/ui/core/screen.gd"

const Shelf := preload("res://godot/ui/core/shelf.gd")
const CT := preload("res://godot/ui/core/card_text.gd")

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
	guide_screen = "draft" if run.phase == "start-pick" else "reward"
	if o == null:
		add_child(Kit.label("No offer", "Heading"))
		action_bar([Kit.btn("Back to the map", "gold", _back_to_map, "main")])
		return
	var C: Dictionary = Run.CFG()
	var head: Array = {
		"start": ["Starting draft", "Pick %d of %d: keep %d of the %d buildings offered." % [int(o.get("step", 1)), int(o.get("steps", 4)), int(C.startPicks), int(C.startOffer)]],
		"win": ["Victory", ""],
		"elite": ["Elite defeated", ""],
		"midboss": ["Mid-run boss defeated", ""],
		"loss": ["Defeat", _counter_line(o)],
	}.get(o.kind, ["Reward", ""])
	var col := make_column(10)
	col.add_child(Kit.ribbon(head[0], head[1], {"loss": "blue", "start": "teal"}.get(o.kind, "red")))
	var got := _gained(o)
	if got: col.add_child(centered(got))
	col.add_child(Kit.spacer(0, 0, true))
	_box = make_inspector()
	# an elite win: pick one of the relics first (owner's decision after the tenth playtest, "Pick of three")
	if o.get("relics") != null and o.relics.size():
		for i in o.relics.size():
			var id: String = o.relics[i]
			var r = Run.RELIC(id)
			_items.append({"name": r.name, "icon": Icons.relic(id, 192), "rarity_col": Color("#7E5BC2"), 
				"detail": _relic_detail.bind(id), "actions": func(): return [_take_btn("Take", func(): _pick("relic", i))]})
		col.add_child(section("Take one relic"))
		shelf = Shelf.new()
		shelf.setup(_items, {"inspector": _box, "sel": 0, "width": 200})
		col.add_child(centered(shelf))
		main.stage.show_scene("spoils", {"defs": [], "relics": o.relics}, "relics%d@%s" % [int(run.seed), str(run.at)])
		_wire()
		return
	var rc: Dictionary = o.get("rerollCost", {})
	var bl: Array = o.get("buildings", [])
	var ups: Array = o.get("upgrades", []) if o.get("upgrades") != null else []
	var defs := []
	# buildings on the left and upgrades on the right, each under its own heading with its own reroll
	var split: bool = bl.size() >= 2 and ups.size() >= 2 and bl.size() + ups.size() <= 6
	for i in bl.size():
		var d: Dictionary = GD.DEF[bl[i]]
		defs.append(d)
		# its gold cost in battle on the card (Evan, 2026-12-19, after critic pass 11: "Add all three")
		_items.append({"def": d, "gold": int(d.cost), "detail": func(): return Kit.sheet(d, {"picture": main.pictures.picture(d)}),
			"actions": func(): return [_take_btn("Take", func(): _pick("building", i))]})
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
		var cost := int(rc.buildings)
		rr = _reroll_btn("buildings", cost, "Free reroll" if o.kind == "start" else "Reroll", "alt")
		rr.set_meta("tut", "draftReroll")
	if rc.get("upgrades") != null and ups.size():
		rr2 = _reroll_btn("upgrades", int(rc.upgrades), "Reroll", "")
	var n := _items.size()
	var w := 180 if n > 5 else 196
	if split:
		var two := Kit.hbox(22)
		two.alignment = BoxContainer.ALIGNMENT_CENTER
		for g in [["New building", rr, bl.size()], ["Upgrade", rr2, ups.size()]]:
			var sec := section(g[0], [g[1]] if g[1] else [])
			sec.custom_minimum_size.x = g[2] * w + (g[2] - 1) * 22
			two.add_child(sec)
		col.add_child(two)
	else:
		var btns := []
		for b in [rr, rr2]: if b: btns.append(b)
		if n: col.add_child(section("Take one", btns))
	if o.kind == "midboss" and bl.is_empty():
		col.add_child(centered(Kit.label("You own every Gold building.", "Sub")))
	shelf = Shelf.new()
	shelf.setup(_items, {"inspector": _box, "sel": 0, "width": w, "columns": mini(n, 6)})
	shelf.set_meta("tut", "draftCards" if o.kind == "start" else "rewardCards")
	col.add_child(centered(shelf))
	# the starting draft shows what you have drafted so far (Evan, after the tenth playtest), with a count per theme
	if o.kind == "start":
		col.add_child(_drafted(run))
	main.stage.show_scene("spoils", {"defs": defs}, "offer%d@%s%s%s" % [int(run.seed), str(run.at), o.kind, str(o.get("step", ""))])
	var bar := []
	if o.get("canSkip", false):
		var sk := _crown(Kit.btn("Skip  +%d" % int(o.skipValue), "", func(): main.run_act("skip"), "back"))
		sk.set_meta("tut", "rewardSkip")
		bar.append(sk)
	action_bar(bar, "Your first four buildings. More come from battles, elites and shops." if o.kind == "start" else "")
	_wire()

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
	b.set_meta("tut", "draftTake")
	b.custom_minimum_size = Vector2(420, 72)
	return b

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
	return "%s is strong against the %s armor that beat you." % [GD.DEF[cid].name, o.get("counterArmor", "")]

func _relic_detail(id: String) -> Control:
	return main.relic_sheet(id)

func _head_detail(p: Dictionary) -> Control:
	return main.upgrade_sheet(p)

func _drafted(run: Dictionary) -> Control:
	var v := Kit.vbox(6)
	var C: Dictionary = Run.CFG()
	var h := Kit.hbox(18)
	h.add_child(Kit.label("Drafted so far (%d of %d)" % [run.pool.size(), int(C.startPicks)], "Subhead"))
	if run.pool.is_empty():
		h.add_child(Kit.label("Nothing yet. The buildings you take show here.", "Sub"))
	else:
		var n := {}
		for p in run.pool:
			var d = Run.defFor(p)
			n["f" + d.faction] = int(n.get("f" + d.faction, 0)) + 1
			n["e" + d.element] = int(n.get("e" + d.element, 0)) + 1
		var keys := n.keys()
		keys.sort_custom(func(a, b): return (a[0] < b[0]) if a[0] != b[0] else n[a] > n[b])
		for k in keys:
			var tex: Texture2D = Icons.faction(k.substr(1), 64) if k[0] == "f" else Icons.element(k.substr(1), 64)
			var ch := Kit.chip(tex, str(n[k]), "Subhead", 34, "%s: %d" % [k.substr(1), n[k]])
			# the 2, 4 and 6 marks where a faction or element bonus switches on (Evan, 2026-12-19: "Add all three")
			var pips := Kit.rich("", "")
			pips.fit_content = true; pips.autowrap_mode = TextServer.AUTOWRAP_OFF; pips.custom_minimum_size.x = 84
			pips.add_theme_font_size_override("normal_font_size", 17); pips.add_theme_font_size_override("bold_font_size", 17)
			var pt := ""
			for m in [2, 4, 6]:
				pt += ("[bgcolor=#c9932f][color=#2a1a08][b] %d [/b][/color][/bgcolor] " % m) if int(n[k]) >= m else ("[bgcolor=#2e2833][color=#8d8592] %d [/color][/bgcolor] " % m)
			pips.text = pt
			pips.size_flags_vertical = Control.SIZE_SHRINK_CENTER
			ch.add_child(pips)
			h.add_child(ch)
	v.add_child(Kit.panel("Stone", h))
	if not run.pool.is_empty():
		var row := Kit.hbox(10)
		for p in run.pool:
			var d = Run.defFor(p)
			var chip := Kit.hbox(6, [Kit.icon(main.pictures.picture(d), 52), Kit.label(d.name, "Small")])
			row.add_child(Kit.panel("Shade", chip))
		v.add_child(centered(row))
	return v

func default_focus() -> Control:
	return shelf.tile(maxi(0, shelf.sel)) if shelf else null
