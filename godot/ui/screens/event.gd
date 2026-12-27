# Events on the road: a free upgrade for one deck building (The Wandering Smith, Shrine of
# Tempering), or a new faction or element for one (Banner of Many Colours, The Turncoat's Oath): choose the building on
# the left, then one of the factions or elements beside each other on the right. The Hollow Star turns one to Aether and
# takes some of its health: the sheet shows it before and after. The Alchemist's Vat takes two buildings, each card with the health it would
# lose, and then shows the trait each got until you go on. The dares (RUN.EVENTS) show a gain and
# a cost to accept or leave. The 3D scene is a ring of standing
# stones with the building in the middle.
extends "res://godot/ui/core/screen.gd"

const Shelf := preload("res://godot/ui/core/shelf.gd")
const TagCounts := preload("res://godot/ui/core/tag_counts.gd")
const Sim := preload("res://godot/sim/sim.gd")

var pick := {"key": null, "axis": null, "tag": null}
var _shelf: Shelf
var _keys: Array = []
var _side: VBoxContainer
var _ok: Button
var _sworn: Array = []   # the Oath of Three: the buildings chosen so far
var _count: Label
var axes := ["faction", "element"]   # what can be changed here

func shows_hud() -> bool: return true
func can_pause() -> bool: return true
func music() -> String: return "camp"
func shelf_node() -> Node: return _shelf

func enter(d := {}) -> void:
	guide_screen = "event"
	if d.has("pick"): pick = d.pick
	var run: Dictionary = main.run
	var ev: Dictionary = run.event if run.get("event") != null else {}
	var col := make_column(10)
	col.add_child(Kit.ribbon(str(ev.get("title", "Event")), "", "teal"))
	col.add_child(Kit.spacer(0, 0, true))
	var leave_btn := Kit.btn("Leave", "", func(): main.run_act("leave"), "", "back")
	if ev.get("kind") == "bargain":
		_ok = Kit.btn("Accept", "gold", func(): main.run_act("eventChoose", [{"key": "yes", "keys": _sworn} if ev.id == "oath" else {"key": "yes"}]), "main")
		_ok.custom_minimum_size = Vector2(300, 76)
		if ev.get("yes", false):   # a team's dare: accepted, and it waits for the others
			_ok.text = "Accepted"
			_ok.disabled = true
		_bargain(col, ev)
		action_bar([leave_btn, _ok])
		return
	if ev.get("kind") == "upgrade":
		_keys = (ev.get("keys", []) as Array).filter(func(k): return k in Run.upgradable(run))
		_shelf = upgrade_shelf(col, _keys, func(k): main.run_act("eventChoose", [{"key": k}]))
		main.stage.show_scene("anvil", {"defs": _keys.map(func(k): return Run.defFor(Run.entry(run, k)))}, "evup%d@%s" % [int(run.seed), str(run.at)])
		action_bar([leave_btn])
		return
	if ev.get("kind") == "star": return _star(col, leave_btn)
	if ev.has("got"): return _came_out(col, ev)
	if ev.get("kind") == "vat": return _vat(col, leave_btn)
	# a new faction or element
	_keys = (ev.get("keys", run.pool.map(func(p): return p.key)) as Array).filter(func(k): return Run.entry(run, k) != null)
	if not (pick.key in _keys): pick = {"key": _keys[0] if not _keys.is_empty() else null, "axis": null, "tag": null}
	var items := []
	for k in _keys:
		items.append({"def": Run.defFor(Run.entry(run, k))})
	col.add_child(section("Change 1 building's faction or element"))
	_shelf = Shelf.new()
	_shelf.setup(items, {"sel": _keys.find(pick.key), "columns": mini(7, items.size()), "width": 150, "gap": 18})
	_shelf.chosen.connect(func(i): _set_pick({"key": _keys[i], "axis": null, "tag": null}))
	col.add_child(deck_scroll(_shelf, items.size(), 7, 150, 18))
	_side = make_inspector()
	_ok = Kit.btn("Change", "gold", func(): main.run_act("eventChoose", [{"key": pick.key, "tag": pick.tag}]), "main")
	_ok.custom_minimum_size = Vector2(300, 76)
	action_bar([leave_btn, _ok])
	_fill()

# ---------- the Hollow Star: one building becomes Aether ----------
func _star(col: VBoxContainer, leave_btn: Button) -> void:
	var run: Dictionary = main.run
	_keys = Run.starCan(run).map(func(p): return p.key)
	var items := []
	for k in _keys: items.append({"def": Run.defFor(Run.entry(run, k)), "detail": func(): return _turned_sheet(k)})
	col.add_child(section("Transform a building into %s" % GD.AETHER))
	_ok = Kit.btn("Transform", "gold", func(): main.run_act("eventChoose", [{"key": _keys[_shelf.sel]}]), "main")
	_ok.custom_minimum_size = Vector2(300, 76)
	_ok.disabled = _keys.is_empty()
	_shelf = Shelf.new()
	_shelf.shown.connect(func(i): if i >= 0: _star_scene(i))
	_shelf.setup(items, {"inspector": make_inspector(), "sel": maxi(0, _keys.find(pick.key)), "columns": mini(7, maxi(1, items.size())), "width": 150, "gap": 18})
	_shelf.activated.connect(func(_i): _ok.grab_focus())   # it is for good: a second press only goes to the button
	col.add_child(deck_scroll(_shelf, items.size(), 7, 150, 18))
	action_bar([leave_btn, _ok])

func _turned(k: String) -> Dictionary:
	return Run.defFor(Run.starTurned(Run.entry(main.run, k)))

func _star_scene(i: int) -> void:
	main.stage.show_scene("event", {"def": _turned(_keys[i])}, "star%s" % _keys[i])

# the building as it is, an arrow, and as it will be; under them the sheet of what it becomes
func _turned_sheet(k: String) -> Control:
	var p: Dictionary = Run.entry(main.run, k)
	var now: Dictionary = Run.defFor(p)
	var then := _turned(k)
	var brings := TagCounts.star_brings(main.run, k)
	var both := Kit.hbox(10)
	both.name = "BeforeAfter"
	both.alignment = BoxContainer.ALIGNMENT_CENTER
	for d in [now, then]:
		if d == then: both.add_child(Kit.label("→", "InkHeading"))
		both.add_child(Kit.deck_pic(d, main.pictures.picture(d), 150))
		both.add_child(Kit.element(d.element, 44, "", Kit.counted(brings) if d == then else null))
	# the price and the gain side by side, as big as each other (Evan, 2026-12-24: "Yes, show the gain"). An aura hits nobody, so it gains
	# only what it counts for, which the sheet says
	var deal := HFlowContainer.new()
	deal.name = "Deal"
	deal.alignment = FlowContainer.ALIGNMENT_CENTER
	deal.mouse_filter = Control.MOUSE_FILTER_IGNORE
	deal.add_theme_constant_override("h_separation", 28)
	if Run.starCost() > 0:
		var aura := func(d): return Kit.CT.pct1((Sim.supportMult(main.starts_at(p)) - 1) * float(d.get("supRoll", 1.0)))   # as on its sheet
		deal.add_child(_term("Price", "Health %s → %s" % [now, then].map(func(d): return Kit.CT.hp(UpgradeView.sent(main.run, d, main.starts_at(p)).hp)) if now.get("unit") != null else "Damage +%s → +%s" % [aura.call(now), aura.call(then)], Kit.RollMark.INK[0]))
	if now.get("unit") != null: deal.add_child(_term("Gain", "+%s damage against all" % Kit.CT.pct1(float(GD.CFG.aetherDmg) - 1), Kit.RollMark.INK[3]))
	return Kit.vbox(10, [both, deal, Kit.sheet(then, {"title": main.pool_title(p), "level": main.starts_at(p), "mine": main.run, "brings": brings, "edge_said": true})])

func _term(what: String, text: String, col: Color) -> Label:
	var l := Kit.label(text, "InkBold")
	l.name = what
	l.add_theme_font_size_override("font_size", Kit.Theme_.least(26))
	l.add_theme_color_override("font_color", col)
	return l

# ---------- a bargain (RUN.EVENTS): what you gain, what it costs, and Accept or Leave ----------
func _bargain(col: VBoxContainer, ev: Dictionary) -> void:
	var e: Dictionary = Run.EVENT(ev.id)
	var v := _deal([["−", e.cost, Pal.BAD], ["+", e.gain, Pal.GOOD]])
	v.add_child(Kit.label("Your next battle", "Sub"))
	v.move_child(v.get_child(-1), 0)
	if e.get("team", false):
		v.add_child(Kit.spacer(0, 4))
		v.add_child(Kit.label("Everyone must accept", "Sub"))
	if ev.id == "oath": return _oath(col, ev, v)
	col.offset_right = -40   # no inspector here: the terms stand in the middle
	col.offset_top = maxf(col.offset_top, under_strip())
	var terms := Kit.panel("DarkFrame", Kit.hbox(30, [Kit.icon(Icons.relic(ev.id, 256), 130), v]))
	terms.set_meta("tut", "eventTerms")
	col.add_child(centered(terms))
	col.add_child(Kit.spacer(0, 0, true))
	main.stage.show_scene("event", {}, "deal%s%d@%s" % [ev.id, int(main.run.seed), str(main.run.at)])

# its two sides, a line each: [sign, words, colour]
func _deal(sides: Array) -> VBoxContainer:
	var v := Kit.vbox(12)
	for x in sides:
		var sign := Kit.label(x[0], "Heading")
		sign.add_theme_font_size_override("font_size", 44)
		sign.add_theme_color_override("font_color", x[2])
		sign.custom_minimum_size.x = 34
		v.add_child(Kit.hbox(12, [sign, Kit.label(x[1], "Subhead")]))
	return v

# the Oath of Three: the terms over your deck, where you press the three that fight
func _oath(col: VBoxContainer, ev: Dictionary, terms: Control) -> void:
	var run: Dictionary = main.run
	col.add_child(centered(Kit.panel("DarkFrame", Kit.hbox(30, [Kit.icon(Icons.relic(ev.id, 256), 100), terms]))))
	_keys = Run.oathCan(run).map(func(p): return p.key)
	var items := []
	for k in _keys:
		var p: Dictionary = Run.entry(run, k)
		var it := {"def": Run.defFor(p), "detail": func(): return main.upgrade_sheet(p)}
		it.merge(upgrade_to(p))
		items.append(it)
	_count = Kit.label("", "Subhead")
	col.add_child(section("Choose %d buildings" % int(Run.CFG().oathKeep), [_count]))
	_shelf = Shelf.new()
	_shelf.setup(items, {"inspector": make_inspector(), "sel": -1, "columns": mini(7, items.size()), "width": 150, "gap": 18, "empty": ""})
	_shelf.chosen.connect(_swear)
	_shelf.activated.connect(_swear)
	col.add_child(deck_scroll(_shelf, items.size(), 7, 150, 18))
	main.stage.show_scene("event", {}, "deal%s%d@%s" % [ev.id, int(run.seed), str(run.at)])
	_mark()

# how many of your buildings this event takes: the Oath of Three's, the Alchemist's Vat's
func _many() -> int: return int(GD.RUN.VAT.count if main.run.event.kind == "vat" else Run.CFG().oathKeep)

func _swear(i: int) -> void:
	var k: String = _keys[i]
	if _sworn.has(k): _sworn.erase(k)
	elif _sworn.size() < _many(): _sworn.append(k)
	else: return Kit.sfx("deny")
	_mark()

func _mark() -> void:
	for i in _keys.size(): _shelf.tile(i).set_added(_sworn.has(_keys[i]))
	_count.text = "%d / %d" % [_sworn.size(), _many()]
	if main.run.event.kind == "vat":
		_ok.disabled = not Run.vatOk(main.run, _sworn)
		return _vat_scene(_sworn)
	_ok.disabled = not Run.oathOk(main.run, _sworn)
	_ok.tooltip_text = "At least 1 must spawn units." if _ok.disabled and _sworn.size() == _many() else ""

# ---------- the Alchemist's Vat: two buildings, a random trait each, for some of their health ----------
func _vat(col: VBoxContainer, leave_btn: Button) -> void:
	var run: Dictionary = main.run
	_ok = Kit.btn("Accept", "gold", func():
		Kit.sfx("chime")
		main.run_act("eventChoose", [{"key": "yes", "keys": _sworn}]), "main")
	_ok.custom_minimum_size = Vector2(300, 76)
	col.add_child(centered(Kit.panel("DarkFrame", Kit.hbox(30, [Kit.icon(Icons.relic("vat", 256), 100),
		_deal([["−", "%s%% health" % Kit.CT.whole(GD.RUN.VAT.health), Pal.BAD], ["+", "A random trait", Pal.GOOD]]), Control.new()]))))   # the empty one keeps the words off the frame
	_keys = Run.vatCan(run).map(func(p): return p.key)
	var items := []
	for k in _keys:
		var p: Dictionary = Run.entry(run, k)
		var d: Dictionary = Run.defFor(p)
		var then := UpgradeView.dipped(run, p)
		items.append({"def": d, "change": then, "detail": func(): return Kit.sheet(d, {"picture": main.pictures.picture(d), "level": main.starts_at(p), "title": main.pool_title(p), "change": then})})
	_count = Kit.label("", "Subhead")
	col.add_child(section("Choose %d buildings" % _many(), [_count]))
	_shelf = Shelf.new()
	_shelf.setup(items, {"inspector": make_inspector(), "sel": -1, "columns": mini(7, maxi(1, items.size())), "width": 150, "gap": 18, "empty": ""})
	_shelf.chosen.connect(_swear)
	_shelf.activated.connect(_swear)
	col.add_child(deck_scroll(_shelf, items.size(), 7, 150, 18))
	action_bar([leave_btn, _ok])
	_mark()

func _vat_scene(keys: Array) -> void:
	main.stage.show_scene("vat", {"defs": keys.map(func(k): return Run.defFor(Run.entry(main.run, k)))}, "vat%d@%s%s" % [int(main.run.seed), str(main.run.at), keys])

# what came out: the two side by side, each with its trait and the health it paid
func _came_out(col: VBoxContainer, ev: Dictionary) -> void:
	var got: Array = ev.got.map(func(k): return Run.entry(main.run, k)).filter(func(e): return e != null)
	var row := Kit.hbox(20)   # each under the building itself in the scene
	row.name = "Got"
	for e in got: row.add_child(_one_out(e))
	col.add_child(centered(row))
	var on := Kit.btn("Continue", "gold", func(): main.run_act("leave"), "main")
	on.custom_minimum_size = Vector2(300, 76)
	action_bar([on])
	_vat_scene(ev.got)

func _one_out(e: Dictionary) -> Control:
	var d: Dictionary = Run.defFor(e)
	var pic := Kit.deck_pic(d, main.pictures.picture(d), 210)
	pic.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	var hp := Kit.changed(UpgradeView.dipped(main.run, e).rows[0])
	hp.alignment = BoxContainer.ALIGNMENT_CENTER
	var line := Kit.TraitMark.line(e.trait)   # what you came for, in large writing
	line.size_flags_vertical = Control.SIZE_EXPAND_FILL
	line.get_child(0).custom_minimum_size = Vector2(44, 44)
	for k in ["normal", "bold"]: line.get_child(1).add_theme_font_size_override(k + "_font_size", Kit.Theme_.least(26))
	var v := Kit.vbox(12, [pic, Kit.label(d.name, "InkHeading", true, HORIZONTAL_ALIGNMENT_CENTER), line, hp])
	v.custom_minimum_size.x = 430
	return Kit.panel("Parchment", v)

func _set_pick(np: Dictionary) -> void:
	pick = np
	_shelf.select(_keys.find(pick.key), false)
	_fill()

# drawn again in place (a co-op view came in): what was picked stays picked
func place() -> Dictionary:
	var p := super()
	p.pick = pick
	p.sworn = _sworn
	p.vat = _shelf != null and _count != null
	return p

func put_back(p: Dictionary) -> void:
	if p.vat and _shelf == null: return main.focus_default()   # the Alchemist's Vat was accepted: what came out stands where the shelf was
	if _side != null and p.pick.key in _keys: _set_pick(p.pick)
	if _count != null:
		_sworn = p.sworn.filter(func(k): return k in _keys)
		_mark()
	super(p)
	if _side != null: _shelf.select(_keys.find(pick.key), false)

# the right side: the building as it would be, and the factions and elements it could take, side by side
func _fill() -> void:
	var had := get_viewport().gui_get_focus_owner()
	var at := str(had.name) if had != null and _side.is_ancestor_of(had) else ""   # the pressed button is made again: the focus stays on it
	_fill_side()
	var to := _side.find_child(at, true, false) as Control if at != "" else null
	if to != null: to.grab_focus()

func _fill_side() -> void:
	for c in _side.get_children():
		_side.remove_child(c)
		c.queue_free()
	_ok.disabled = pick.key == null or pick.tag == null
	var p = Run.entry(main.run, pick.key) if pick.key != null else null
	if p == null: return
	var d: Dictionary = Run.defFor(p).duplicate()
	if pick.tag != null: d[pick.axis] = pick.tag
	var top := Kit.hbox(14)
	top.add_child(Kit.icon(main.pictures.picture(Run.defFor(p)), 150))
	Kit.TraitMark.on(top.get_child(0), d, 48)
	var tv := Kit.vbox(6)
	tv.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	tv.alignment = BoxContainer.ALIGNMENT_CENTER
	tv.add_child(Kit.label(d.name, "InkHeading", true))
	var tags := Kit.hbox(8, [Kit.icon(Icons.faction(d.faction, 96), 48, d.faction), Kit.element(d.element, 48)])
	if pick.axis != null and pick.tag != null and p.element == GD.AETHER and pick.axis == "element":   # what it gives up for good
		var to: Control = tags.get_child(1)
		tags.add_child(Kit.element(p.element, 48)); tags.add_child(Kit.label("→", "InkHeading"))
		tags.move_child(to, -1)
	tv.add_child(tags)
	if pick.tag != null:   # what the new faction or element does for you, as on a relic
		var line := TagCounts.bonus_line(pick.tag, TagCounts.retag_brings(main.run, pick.key, pick.axis, pick.tag, pick.tag))
		if line != "": tv.add_child(Kit.rich(line, "InkRich"))
	top.add_child(tv)
	_side.add_child(top)
	var two := Kit.hbox(18)
	two.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_side.add_child(two)
	for axis in axes:
		var v := Kit.vbox(8)
		v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		v.add_child(Kit.label(axis.capitalize(), "InkHeading"))
		# Aether is nothing this event can make (the Hollow Star does), so it only stands in the list as what the building is now
		for t in (GD.FACTIONS if axis == "faction" else (GD.ELEMENTS + [GD.AETHER] if p.element == GD.AETHER else GD.ELEMENTS)):
			var b := Kit.btn(t, "choice", func(): _set_pick({"key": pick.key, "axis": axis, "tag": t}))
			b.toggle_mode = true
			b.button_pressed = pick.axis == axis and pick.tag == t
			b.icon = Icons.faction(t, 64) if axis == "faction" else Icons.element(t, 64)
			b.alignment = HORIZONTAL_ALIGNMENT_LEFT
			b.custom_minimum_size = Vector2(0, 58)
			var fixed: bool = axis == "element" and Sim.sings(d)
			b.disabled = t == p[axis] or fixed     # what it already is
			b.name = "Tag_" + t
			if fixed: b.tooltip_text = "Always has your tower's element."
			elif axis == "element": Kit.ElementTip.put(b, t)
			# what the change brings its count to, as on a card; the one it has now falls once you choose another
			if t == GD.AETHER: _count_aether(b, (pick.tag if pick.axis == "element" else null))
			else: _count_on(b, t, TagCounts.retag_brings(main.run, pick.key, axis, t, (pick.tag if pick.axis == axis else null) if t == p[axis] else t))
			v.add_child(b)
		two.add_child(v)
	main.stage.show_scene("event", {"def": d}, "event%s%s%s" % [str(pick.key), str(pick.axis), str(pick.tag)])

# the count at the button's right end (Kit.brought), light on the wood unless it stands on gold
func _count_on(b: Button, tag: String, n: Array) -> void:
	var l := Kit.brought(tag, n, 22)
	if l == null: return
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if not l.has_theme_stylebox_override("normal"): l.add_theme_color_override("font_color", b.get_theme_color("font_color"))
	b.add_child(l)
	l.set_anchors_and_offsets_preset(Control.PRESET_CENTER_RIGHT)
	l.grow_horizontal = Control.GROW_DIRECTION_BEGIN; l.grow_vertical = Control.GROW_DIRECTION_BOTH
	l.offset_left = -14; l.offset_right = -14

# an Aether building's row shows the elements it counts for and their count, then what that falls to once you choose another
func _count_aether(b: Button, to) -> void:
	var as_ := TagCounts.aether_as(main.run)
	if as_.is_empty(): return
	var h := Kit.hbox(3)
	h.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if as_.size() < 3:
		for e in as_: h.add_child(Kit.icon(Icons.element(e, 64), 26))
	var n: Array = as_.map(func(e): return TagCounts.retag_brings(main.run, pick.key, "element", e, to))
	n.sort_custom(func(x, y): return x[1] < y[1])
	var l := Kit.brought(as_[0], n[0], 22)
	l.add_theme_color_override("font_color", b.get_theme_color("font_color"))
	h.add_child(l)
	b.add_child(h)
	h.set_anchors_and_offsets_preset(Control.PRESET_CENTER_RIGHT)
	h.grow_horizontal = Control.GROW_DIRECTION_BEGIN; h.grow_vertical = Control.GROW_DIRECTION_BOTH
	h.offset_left = -14; h.offset_right = -14

func default_focus() -> Control:
	return _shelf.tile(maxi(0, _shelf.sel)) if _shelf else null
