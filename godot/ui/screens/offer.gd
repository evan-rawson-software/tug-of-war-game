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
	var lives_max := int(C.lives)
	var g0: Dictionary = o.get("gained") if o.get("gained") != null else {}
	var news := []
	if g0.get("crowns") != null and float(g0.crowns) > 0: news.append("+%d crowns" % int(g0.crowns))
	if g0.get("relic") != null: news.append("Relic: " + Run.describeRelic(g0.relic))
	var head: Array = {
		"start": ["Starting draft", "Pick %d of %d: keep %d of the %d buildings offered." % [int(o.get("step", 1)), int(o.get("steps", 4)), int(C.startPicks), int(C.startOffer)]],
		"win": ["Victory", "Take one reward: a building, or a head start for one you own."],
		"elite": ["Elite defeated", "Take one of these relics first, then one of the rarer buildings." if o.get("relics") != null and o.relics.size() else "Take one of these rarer buildings."],
		"midboss": ["Mid-run boss defeated", "Your prize: take one of these relics first, then one Gold building." if o.get("relics") != null and o.relics.size() else
			("Your prize: take one Gold building." if not o.get("buildings", []).is_empty() else "You own every Gold building, so there is none left to take. Skip for crowns.")],
		"loss": ["Defeat: a life lost", "%d of %d lives left. Take one Bronze building." % [int(run.lives), lives_max] + _counter_line(o)],
	}.get(o.kind, ["Reward", ""])
	var col := make_column(10)
	col.add_child(Kit.ribbon(head[0], head[1], {"loss": "blue", "start": "teal"}.get(o.kind, "red")))
	if not news.is_empty():
		var nl := Kit.label("  ·  ".join(news), "Subhead", true, HORIZONTAL_ALIGNMENT_CENTER)
		nl.custom_minimum_size.x = 600
		col.add_child(centered(Kit.panel("Shade", nl)))
	col.add_child(Kit.spacer(0, 0, true))
	_box = make_inspector()
	# an elite win: pick one of the relics first (owner's decision after the tenth playtest, "Pick of three")
	if o.get("relics") != null and o.relics.size():
		for i in o.relics.size():
			var id: String = o.relics[i]
			var r = Run.RELIC(id)
			_items.append({"name": r.name, "icon": Icons.relic(id, 192), "rarity_col": Color("#7E5BC2"), "foot": "Rule relic" if r.get("rule") else "Relic",
				"detail": _relic_detail.bind(id), "actions": func(): return [_take_btn("Take " + r.name, func(): _pick("relic", i))]})
		col.add_child(section("Take one relic"))
		shelf = Shelf.new()
		shelf.setup(_items, {"inspector": _box, "sel": 0, "width": 200})
		col.add_child(centered(shelf))
		main.stage.show_scene("spoils", {"defs": [], "relics": o.relics}, "relics%d@%s" % [int(run.seed), str(run.at)])
		action_bar([], "Then pick one Gold building." if o.kind == "midboss" else "Then pick one of the rarer buildings.")
		_wire()
		return
	var rc: Dictionary = o.get("rerollCost", {})
	var bl: Array = o.get("buildings", [])
	var ups: Array = o.get("upgrades", []) if o.get("upgrades") != null else []
	var defs := []
	for i in bl.size():
		var d: Dictionary = GD.DEF[bl[i]]
		defs.append(d)
		# its gold cost in battle on the card (Evan, 2026-12-19, after critic pass 11: "Add all three")
		_items.append({"def": d, "foot": d.rarity, "gold": int(d.cost), "detail": func(): return Kit.sheet(d, {"picture": main.pictures.picture(d)}),
			"actions": func(): return [_take_btn("Take " + d.name, func(): _pick("building", i))]})
	for i in ups.size():
		var p = Run.entry(run, ups[i])
		if p == null: continue
		var d = Run.defFor(p)
		defs.append(d)
		_items.append({"def": d, "foot": "Head start +%d" % (int(p.get("head", 0)) + 1), "badge": "Upgrade",
			"detail": func(): return _head_detail(p),
			"actions": func(): return [_take_btn("Take head start", func(): _pick("upgrade", i))]})
	var rr := []
	if rc.get("buildings") != null and bl.size():
		var cost := int(rc.buildings)
		var b := Kit.btn("Free reroll (once)" if o.kind == "start" else ("Reroll: %d crowns" % cost if ups.is_empty() else "Reroll buildings: %d" % cost), "", func(): main.run_act("reroll", ["buildings"]), "alt")
		b.icon = Icons.glyph("reroll", Color("#f4e4c1"), 40)
		b.disabled = float(run.crowns) < cost
		b.set_meta("tut", "draftReroll")
		rr.append(b)
	if rc.get("upgrades") != null and ups.size():
		var cost2 := int(rc.upgrades)
		var b2 := Kit.btn("Reroll head starts: %d" % cost2, "", func(): main.run_act("reroll", ["upgrades"]))
		b2.icon = Icons.glyph("reroll", Color("#f4e4c1"), 40)
		b2.disabled = float(run.crowns) < cost2
		rr.append(b2)
	var title := "Take one building" if ups.is_empty() else "Take one"
	col.add_child(section(title, rr))
	if o.kind == "midboss" and bl.is_empty():
		col.add_child(centered(Kit.label("No Gold building is left that you don't own.", "Sub")))
	shelf = Shelf.new()
	var n := _items.size()
	shelf.setup(_items, {"inspector": _box, "sel": 0, "width": 180 if n > 5 else 196, "columns": mini(n, 6)})
	shelf.set_meta("tut", "draftCards" if o.kind == "start" else "rewardCards")
	col.add_child(centered(shelf))
	# the starting draft shows what you have drafted so far (Evan, after the tenth playtest), with a count per theme
	if o.kind == "start":
		col.add_child(_drafted(run))
	main.stage.show_scene("spoils", {"defs": defs}, "offer%d@%s%s" % [int(run.seed), str(run.at), str(bl + ups)])
	var bar := []
	if o.get("canSkip", false):
		var sk := Kit.btn("Skip: +%d crowns" % int(o.skipValue), "", func(): main.run_act("skip"), "back")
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

func _counter_line(o: Dictionary) -> String:
	var cid = o.get("counterId")
	if cid == null or not GD.DEF.has(cid): return ""
	var d: Dictionary = GD.DEF[cid]
	return " %s deals %s damage, which works best against the %s armour that beat you." % [d.name, d.unit.dt, o.get("counterArmor", "")]

func _relic_detail(id: String) -> Control:
	var r = Run.RELIC(id)
	var v := Kit.vbox(12)
	var top := Kit.hbox(14)
	top.add_child(Kit.icon(Icons.relic(id, 192), 110))
	var tv := Kit.vbox(4)
	tv.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	tv.add_child(Kit.label(r.name, "InkHeading", true))
	tv.add_child(Kit.label(("Rule relic: " + str(r.get("short", ""))) if r.get("rule") else "Relic", "InkSmall", true))
	top.add_child(tv)
	v.add_child(top)
	var txt := Run.describeRelic(id).trim_prefix(r.name + ": ")
	v.add_child(Kit.label(txt.substr(0, 1).to_upper() + txt.substr(1), "Ink", true))
	if r.get("tag") != null:
		var bi: Array = GD.BONUS_INFO.get(r.tag, ["", "", ""])
		v.add_child(Kit.rich("[b]%s[/b] (%s): %s." % [bi[0], r.tag, bi[1]], "InkRich"))
	return v

func _head_detail(p: Dictionary) -> Control:
	var d = Run.defFor(p)
	var head_now := int(p.get("head", 0))
	var extra := "[b]Head start%s:[/b] %s" % [(" +%d" % (head_now + 1)) if head_now else "", Run.describeHeadStart(p, 1)]
	if head_now: extra += "\n[color=#6b5638]Now: %s[/color]" % Run.describeHeadStart(p)
	extra += "\n[color=#6b5638]For the rest of the run, like enemy buildings that arrive upgraded. In-battle levels go on top.[/color]"
	return Kit.sheet(d, {"picture": main.pictures.picture(d), "title": main.pool_title(p), "extra": extra})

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
