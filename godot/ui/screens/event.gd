# Events on the road (src/run-ui.js renderEvent): a smith's head start for one pool building (The Wandering Smith,
# Shrine of Tempering), or a change of tag (Banner of Many Colours, The Turncoat's Oath): choose a building, then its
# faction or its element, then the new tag. The 3D scene is a ring of standing stones with the building in the middle.
extends "res://godot/ui/core/screen.gd"

const Shelf := preload("res://godot/ui/core/shelf.gd")

var pick := {"key": null, "axis": null, "tag": null}
var _shelf: Shelf
var _keys: Array = []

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
	col.add_child(Kit.ribbon(str(ev.get("title", "Event")), str(ev.get("text", "")), "teal"))
	col.add_child(Kit.spacer(0, 0, true))
	var box := make_inspector()
	if ev.get("kind") == "upgrade":
		_keys = (ev.get("keys", []) as Array).filter(func(k): return Run.entry(run, k) != null)
		var items := []
		for k in _keys:
			var p = Run.entry(run, k)
			var dd = Run.defFor(p)
			items.append({"def": dd, "foot": "Head start +%d" % (int(p.get("head", 0)) + 1), "detail": func(): return _head_detail(p),
				"actions": func(): return [_choose_btn(k)]})
		col.add_child(section("Choose a building for the head start"))
		if items.is_empty():
			col.add_child(Kit.label("No building in your pool can take a head start.", "Sub"))
		else:
			_shelf = Shelf.new()
			_shelf.setup(items, {"inspector": box, "sel": 0, "columns": mini(6, items.size()), "width": 172, "gap": 16})
			_shelf.activated.connect(func(i): main.run_act("eventChoose", [{"key": _keys[i]}]))
			col.add_child(centered(_shelf))
		main.stage.show_scene("anvil", {"defs": items.map(func(x): return x.def)}, "evup%d@%s" % [int(run.seed), str(run.at)])
		action_bar([Kit.btn("Leave", "", func(): main.run_act("leave"), "back")])
		return
	# a change of tag: building, then faction or element, then the new tag
	_keys = ev.get("keys", run.pool.map(func(p): return p.key))
	if pick.key != null and not (pick.key in _keys): pick = {"key": null, "axis": null, "tag": null}
	var items2 := []
	for k in _keys:
		var p = Run.entry(run, k)
		if p == null: continue
		var dd = Run.defFor(p)
		items2.append({"def": dd, "foot": "Chosen" if pick.key == k else "%s · %s" % [p.faction, p.element],
			"detail": func(): return Kit.sheet(dd, {"picture": main.pictures.picture(dd), "title": main.pool_title(p)})})
	col.add_child(section("1. Choose a building"))
	_shelf = Shelf.new()
	var sel := _keys.find(pick.key)
	_shelf.setup(items2, {"inspector": box, "sel": sel, "columns": mini(7, items2.size()), "width": 152, "gap": 16,
		"empty": "Choose a building to change its faction or its element."})
	_shelf.chosen.connect(func(i): _set_pick({"key": _keys[i], "axis": pick.axis, "tag": null}))
	_shelf.activated.connect(func(i): _set_pick({"key": _keys[i], "axis": pick.axis, "tag": null}))
	col.add_child(centered(_shelf))
	var p = Run.entry(run, pick.key) if pick.key != null else null
	if p != null:
		col.add_child(section("2. Change its faction or its element"))
		var ax := Kit.hbox(14)
		for a in [["faction", "Faction: " + p.faction], ["element", "Element: " + p.element]]:
			var b := Kit.btn(a[1], "choice", func(): _set_pick({"key": pick.key, "axis": a[0], "tag": null}))
			b.toggle_mode = true; b.button_pressed = pick.axis == a[0]
			b.icon = Icons.faction(p.faction, 64) if a[0] == "faction" else Icons.element(p.element, 64)
			b.custom_minimum_size = Vector2(300, 60)
			ax.add_child(b)
		col.add_child(centered(ax))
		if pick.axis != null:
			col.add_child(section("3. New %s" % pick.axis))
			var tags := Kit.hbox(10)
			var list: Array = GD.FACTIONS if pick.axis == "faction" else GD.ELEMENTS
			for t in list:
				if t == p[pick.axis]: continue
				var b2 := Kit.btn(t, "choice", func(): _set_pick({"key": pick.key, "axis": pick.axis, "tag": t}))
				b2.toggle_mode = true; b2.button_pressed = pick.tag == t
				b2.icon = Icons.faction(t, 64) if pick.axis == "faction" else Icons.element(t, 64)
				tags.add_child(b2)
			col.add_child(centered(tags))
			col.add_child(Kit.label("Units and ability stay the same; only the tag for bonuses and partners changes.", "Sub", true, HORIZONTAL_ALIGNMENT_CENTER))
	var shown = p if p != null else Run.entry(run, _keys[0]) if not _keys.is_empty() else null
	if shown != null:
		var sd: Dictionary = Run.defFor(shown).duplicate()
		if p != null and pick.tag != null:
			sd[pick.axis] = pick.tag
		main.stage.show_scene("event", {"def": sd}, "event%s%s%s" % [str(pick.key), str(pick.axis), str(pick.tag)])
	var ok := Kit.btn("Change tag", "gold", func():
		var c := {"key": pick.key, "tag": pick.tag}
		main.run_act("eventChoose", [c]), "main")
	ok.disabled = not (pick.key != null and pick.tag != null)
	ok.custom_minimum_size = Vector2(300, 76)
	var note := ""
	if p != null and pick.tag != null:
		note = "%s: %s becomes %s." % [Run.defFor(p).name, p[pick.axis], pick.tag]
	action_bar([Kit.btn("Leave", "", func(): main.run_act("leave"), "back"), ok], note)

func _set_pick(np: Dictionary) -> void:
	main.show_screen("event", {"pick": np})

func _choose_btn(k: String) -> Button:
	var b := Kit.btn("Choose: take the head start", "gold", func(): main.run_act("eventChoose", [{"key": k}]), "main")
	b.custom_minimum_size = Vector2(440, 70)
	return b

func _head_detail(p: Dictionary) -> Control:
	var d = Run.defFor(p)
	var extra := "[b]Head start:[/b] %s" % Run.describeHeadStart(p, 1)
	if int(p.get("head", 0)): extra += "\n[color=#6b5638]Now: %s[/color]" % Run.describeHeadStart(p)
	return Kit.sheet(d, {"picture": main.pictures.picture(d), "title": main.pool_title(p), "extra": extra})

func default_focus() -> Control:
	return _shelf.tile(maxi(0, _shelf.sel)) if _shelf else null
