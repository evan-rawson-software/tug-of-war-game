# Events on the road: a free upgrade for one deck building (The Wandering Smith, Shrine of
# Tempering), or a new faction or element for one (Banner of Many Colours, The Turncoat's Oath): choose the building on
# the left, then one of the factions or elements beside each other on the right. The bargains (RUN.EVENTS) show a gain and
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
	var leave_btn := Kit.btn("Leave", "", func(): main.run_act("leave"), "back")
	if ev.get("kind") == "bargain":
		_bargain(col, ev)
		action_bar([leave_btn] if ev.has("relics") else [leave_btn, _strike_btn("Accept", "yes")])
		return
	if ev.get("kind") == "upgrade":
		_keys = (ev.get("keys", []) as Array).filter(func(k): return Run.entry(run, k) != null)
		_shelf = upgrade_shelf(col, _keys, func(k): main.run_act("eventChoose", [{"key": k}]))
		main.stage.show_scene("anvil", {"defs": _keys.map(func(k): return Run.defFor(Run.entry(run, k)))}, "evup%d@%s" % [int(run.seed), str(run.at)])
		action_bar([leave_btn])
		return
	# a new faction or element
	_keys = (ev.get("keys", run.pool.map(func(p): return p.key)) as Array).filter(func(k): return Run.entry(run, k) != null)
	if not (pick.key in _keys): pick = {"key": _keys[0] if not _keys.is_empty() else null, "axis": null, "tag": null}
	var items := []
	for k in _keys:
		items.append({"def": Run.defFor(Run.entry(run, k))})
	col.add_child(section("Change one building's faction or element"))
	_shelf = Shelf.new()
	_shelf.setup(items, {"sel": _keys.find(pick.key), "columns": mini(7, items.size()), "width": 150, "gap": 18})
	_shelf.chosen.connect(func(i): _set_pick({"key": _keys[i], "axis": null, "tag": null}))
	col.add_child(deck_scroll(_shelf, items.size(), 7, 150, 18))
	_side = make_inspector()
	_ok = Kit.btn("Change", "gold", func(): main.run_act("eventChoose", [{"key": pick.key, "tag": pick.tag}]), "main")
	_ok.custom_minimum_size = Vector2(300, 76)
	action_bar([leave_btn, _ok])
	_fill()

# ---------- a bargain (RUN.EVENTS): what you gain, what it costs, and Accept or Leave ----------
func _bargain(col: VBoxContainer, ev: Dictionary) -> void:
	var run: Dictionary = main.run
	var e: Dictionary = Run.EVENT(ev.id)
	var key := "deal%s%d@%s" % [ev.id, int(run.seed), str(run.at)]
	if ev.has("relics"): # the Bone Toll: the relics lie open, and taking one pays for it
		var items := []
		for id in ev.relics:
			items.append({"name": Run.RELIC(id).name, "icon": Icons.relic(id, 192), "rarity_col": Color("#7E5BC2"), "brings": TagCounts.relic_brings(run, id),
				"detail": func(): return main.relic_sheet(id, 110, TagCounts.relic_brings(run, id)), "actions": func(): return [_strike_btn("Lose a life", id)]})
		col.add_child(centered(_terms(e)))
		_shelf = Shelf.new()
		_shelf.setup(items, {"inspector": make_inspector(), "sel": 0, "width": 200})
		_shelf.activated.connect(func(i): main.run_act("eventChoose", [{"key": ev.relics[i]}]))
		col.add_child(centered(_shelf))
		main.stage.show_scene("spoils", {"defs": [], "relics": ev.relics}, key)
		return
	col.offset_right = -40   # no inspector here: the terms stand in the middle
	var v := Kit.vbox(22, [_terms(e, ev.id)])
	if ev.id == "vow": v.add_child(centered(_vow_row(run)))
	col.add_child(centered(v))
	col.add_child(Kit.spacer(0, 0, true))
	main.stage.show_scene("event", {}, key)

func _terms(e: Dictionary, icon := "") -> Control:
	var v := Kit.vbox(12)
	for x in [["+", e.gain, Pal.GOOD], ["−", e.cost, Pal.BAD]]:
		var sign := Kit.label(x[0], "Heading")
		sign.add_theme_font_size_override("font_size", 44)
		sign.add_theme_color_override("font_color", x[2])
		sign.custom_minimum_size.x = 34
		var h := Kit.hbox(12, [sign, Kit.label(x[1], "Subhead")])
		v.add_child(h)
	return Kit.panel("DarkFrame", Kit.hbox(30, [Kit.icon(Icons.relic(icon, 256), 130), v]) if icon != "" else v)

# the Twin Vow with your buildings as they are: the bonuses that would go on, and those that would stop
func _vow_row(run: Dictionary) -> Control:
	var was: Dictionary = Sim.tagCounts(run.pool.map(func(p): return Run.defFor(p)), Run.tagBonus(run))
	var now := was.duplicate()
	var top: Array = Sim.vow(now)
	var h := Kit.hbox(26)
	for t in top + was.keys().filter(func(k): return not (k in top) and was[k] >= 2):
		var tex: Texture2D = Icons.faction(t, 64) if t in GD.FACTIONS else Icons.element(t, 64)
		var c := Kit.chip(tex, "%d → %d" % [was[t], now[t]] if t in top else str(was[t]), "Subhead", 40, t)
		if not (t in top): c.modulate = Color(1, 1, 1, 0.4)
		h.add_child(c)
	return Kit.panel("Shade", h)

func _strike_btn(text: String, key: String) -> Button:
	var b := Kit.btn(text, "gold", func(): main.run_act("eventChoose", [{"key": key}]), "main")
	b.custom_minimum_size = Vector2(300, 76)
	return b

func _set_pick(np: Dictionary) -> void:
	pick = np
	_shelf.select(_keys.find(pick.key), false)
	_fill()

# the right side: the building as it would be, and the factions and elements it could take, side by side
func _fill() -> void:
	for c in _side.get_children(): c.queue_free()
	_ok.disabled = pick.key == null or pick.tag == null
	var p = Run.entry(main.run, pick.key) if pick.key != null else null
	if p == null: return
	var d: Dictionary = Run.defFor(p).duplicate()
	if pick.tag != null: d[pick.axis] = pick.tag
	var top := Kit.hbox(14)
	top.add_child(Kit.icon(main.pictures.picture(Run.defFor(p)), 150))
	var tv := Kit.vbox(6)
	tv.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	tv.alignment = BoxContainer.ALIGNMENT_CENTER
	tv.add_child(Kit.label(d.name, "InkHeading", true))
	tv.add_child(Kit.hbox(8, [Kit.icon(Icons.faction(d.faction, 96), 48, d.faction), Kit.icon(Icons.element(d.element, 96), 48, d.element)]))
	top.add_child(tv)
	_side.add_child(top)
	var two := Kit.hbox(18)
	two.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_side.add_child(two)
	for axis in ["faction", "element"]:
		var v := Kit.vbox(8)
		v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		v.add_child(Kit.label(axis.capitalize(), "InkHeading"))
		for t in (GD.FACTIONS if axis == "faction" else GD.ELEMENTS):
			var b := Kit.btn(t, "choice", func(): _set_pick({"key": pick.key, "axis": axis, "tag": t}))
			b.toggle_mode = true
			b.button_pressed = pick.axis == axis and pick.tag == t
			b.icon = Icons.faction(t, 64) if axis == "faction" else Icons.element(t, 64)
			b.alignment = HORIZONTAL_ALIGNMENT_LEFT
			b.custom_minimum_size = Vector2(0, 58)
			b.disabled = t == p[axis]     # what it already is
			b.name = "Tag_" + t
			# what the change brings its count to, as on a card; the one it has now falls once you choose another
			_count_on(b, t, TagCounts.retag_brings(main.run, pick.key, axis, t, (pick.tag if pick.axis == axis else null) if b.disabled else t))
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

func default_focus() -> Control:
	return _shelf.tile(maxi(0, _shelf.sel)) if _shelf else null
