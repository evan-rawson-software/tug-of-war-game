# The loadout (src/ui.js loadout, called from src/run-ui.js toLoadout), shown only once the pool holds more buildings
# than the loadout's 6 ("Skip it while it fits"). The war table in 3D stands your picks as models and the enemy's
# banners opposite; the scouting report says who you face; the shelf lists your pool (+ Add / ✓ Added / Loadout full),
# filtered by faction with LB/RB; Start battle (Menu) begins. The last loadout of this run is picked again to start.
extends "res://godot/ui/core/screen.gd"

const Shelf := preload("res://godot/ui/core/shelf.gd")

var keys: Array = []       # one pool key per building kind
var picked: Array = []
var filter := "All"
var _shelf: Shelf
var _shelf_holder: Control
var _box: VBoxContainer
var _note: Label
var _start: Button
var _filters := {}

func shows_hud() -> bool: return true
func can_pause() -> bool: return true
func music() -> String: return "map"
func shelf_node() -> Node: return _shelf

func enter(d := {}) -> void:
	guide_screen = "loadout"
	keys = d.get("keys", [])
	var preset: Array = main.preset_keys()
	for k in preset:
		if k in keys and picked.size() < int(Run.CFG().loadout): picked.append(k)
	var run: Dictionary = main.run
	var n = Run.node(run, run.at)
	var col := make_column(10)
	var foe: String = n.echo.name if n.get("echo") != null else (n.enemy.name if n.get("enemy") != null else "enemy")
	var kind: String = "Echo battle" if n.get("echo") != null else {"battle": "Battle", "elite": "Elite battle", "boss": "Boss"}.get(n.type, "Battle")
	col.add_child(Kit.ribbon("Choose your loadout", "%s: %s. Pick up to %d buildings." % [kind, foe, int(Run.CFG().loadout)], "red"))
	var scout := Kit.panel("Shade")
	scout.set_meta("tut", "loadScout")
	var sv := Kit.vbox(4)
	sv.add_child(Kit.label("Scouting report", "Subhead"))
	var e: Dictionary = n.echo if n.get("echo") != null else n.enemy
	var line := "Factions: %s   ·   Elements: %s" % [", ".join(e.factions), ", ".join(e.elements)]
	sv.add_child(Kit.label(line, "Sub", true))
	var adv: Dictionary = n.enemy.get("adv", {}) if n.get("enemy") != null and n.get("echo") == null else {}
	var hp := float(GD.CFG.towerHp) + (float(n.echo.tower.get("hp", 0)) if n.get("echo") != null else float(adv.get("towerHp", 0)))
	var kinds: int = n.echo.playerIds.size() if n.get("echo") != null else int(n.enemy.get("poolSize", n.enemy.pool.size()))
	sv.add_child(Kit.label("Enemy tower: %s life · brings %d kinds of building, all hidden." % [fmt(hp), kinds], "Sub", true))
	scout.add_child(sv)
	col.add_child(scout)
	col.add_child(Kit.spacer(0, 0, true))
	# faction filters (LB/RB)
	var fr := Kit.hbox(8)
	var fac := ["All"]
	for k in keys:
		var dd = Run.defFor(Run.entry(run, k))
		if not (dd.faction in fac): fac.append(dd.faction)
	var g := ButtonGroup.new()
	for f in fac:
		var b := Kit.btn(f if f == "All" else "", "tab", func(): _set_filter(f))
		b.toggle_mode = true; b.button_group = g; b.button_pressed = f == filter
		if f != "All":
			b.icon = Icons.faction(f, 64)
			b.tooltip_text = f
		b.custom_minimum_size = Vector2(84, 58)
		fr.add_child(b)
		_filters[f] = b
	fr.set_meta("tut", "loadFilters")
	col.add_child(section("Your pool", [fr]))
	_shelf_holder = CenterContainer.new()
	col.add_child(_shelf_holder)
	_box = make_inspector()
	_note = Kit.label("", "Subhead")
	_start = Kit.btn("Lock in my loadout" if main.coop != null else "Start battle", "gold", _go, "main")
	_start.set_meta("tut", "loadStart")
	_start.custom_minimum_size = Vector2(340, 76)
	action_bar([_note, _start])
	_fill()

func _defs_picked() -> Array:
	return picked.map(func(k): return Run.defFor(Run.entry(main.run, k)))

func _fill() -> void:
	for c in _shelf_holder.get_children(): c.queue_free()
	var run: Dictionary = main.run
	var L := int(Run.CFG().loadout)
	var shown := keys.filter(func(k): return filter == "All" or Run.defFor(Run.entry(run, k)).faction == filter)
	var items := []
	for k in shown:
		var p = Run.entry(run, k)
		var d = Run.defFor(p)
		var on: bool = k in picked
		var full := picked.size() >= L and not on
		items.append({"def": d, "foot": "✓ Added" if on else ("Loadout full" if full else "+ Add"), "poor": full,
			"badge": ("Head start +%d" % int(p.head)) if int(p.get("head", 0)) > 0 else "",
			"detail": func(): return Kit.sheet(d, {"picture": main.pictures.picture(d), "title": main.pool_title(p)}),
			"actions": func(): return [_toggle_btn(k)]})
	_shelf = Shelf.new()
	_shelf.setup(items, {"inspector": _box, "sel": -1, "columns": 6, "width": 172, "gap": 22,
		"empty": "Choose a building to see its stats. Press it again with a controller to add or remove it."})
	_shelf.set_meta("tut", "loadCards")
	_shelf.activated.connect(func(i): _toggle(shown[i]))
	_shelf_holder.add_child(_shelf)
	for i in shown.size():
		_shelf.tile(i).set_added(shown[i] in picked)
	_note.text = "Loadout %d/%d" % [picked.size(), L] + ("   Full: remove one to swap" if picked.size() >= L else "")
	_start.disabled = picked.is_empty()
	main.stage.show_scene("war", {"defs": _defs_picked(), "enemy_factions": _enemy().factions, "enemy_elements": _enemy().elements}, "war" + ",".join(picked))

func _enemy() -> Dictionary:
	var n = Run.node(main.run, main.run.at)
	return n.echo if n.get("echo") != null else n.enemy

func _toggle_btn(k: String) -> Button:
	var on: bool = k in picked
	var b := Kit.btn("Remove from loadout" if on else "+ Add to loadout", "" if on else "gold", func(): _toggle(k), "alt")
	b.disabled = not on and picked.size() >= int(Run.CFG().loadout)
	b.custom_minimum_size = Vector2(380, 68)
	return b

func _toggle(k: String) -> void:
	var sel := _shelf.sel
	if k in picked: picked.erase(k)
	elif picked.size() < int(Run.CFG().loadout): picked.append(k)
	else:
		GameAudio.ui("deny")
		main.toast("Loadout full: remove one to swap.", "bad")
		return
	_fill()
	_shelf.select(sel, false)
	if (GameSettings.pad_mode or main.kbd_mode) and _shelf.tile(sel): _shelf.tile(sel).grab_focus()

func _set_filter(f: String) -> void:
	filter = f
	_fill()

func on_tab(dir: int) -> bool:
	var fs := _filters.keys()
	var i := (fs.find(filter) + dir + fs.size()) % fs.size()
	_filters[fs[i]].button_pressed = true
	_set_filter(fs[i])
	return true

func _go() -> void:
	if picked.is_empty(): return
	main.start_battle(picked.duplicate())

func default_focus() -> Control:
	return _shelf.tile(0) if _shelf else _start
