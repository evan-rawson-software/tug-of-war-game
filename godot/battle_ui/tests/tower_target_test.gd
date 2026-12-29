# Picking what your tower shoots at, headless, with real mouse, touch, key and controller events through the whole battle screen (Evan,
# 2026-12-25: "Players should be able to select their tower and change what it is attacking"): the tower on the field or the Target
# button selects it, a click on an enemy picks, selecting it again goes back to the nearest, Esc and the rest close; the marks on the field;
# alone and in co-op, where only your own pick is sent, at 1080p and a Steam Deck's size. In the build phase the tower's keys do what they did.
# Run: godot --headless --path . -s res://godot/battle_ui/tests/tower_target_test.gd
extends "res://godot/battle_ui/tests/read_units_test.gd"

func _run() -> void:
	var catch := Catch.new(); OS.add_logger(catch)
	Ctl = load("res://godot/battle_ui/battle_controller.gd"); Sim = load("res://godot/sim/sim.gd"); Coop = load("res://godot/run/coop.gd")
	load("res://godot/sim/game_data.gd").ensure()
	s = load("res://godot/battle_ui/battle_screen.tscn").instantiate(); root.add_child(s)
	ctl = s.ctl; hud = s.hud; cam = s.view.camera
	for size in [Vector2i(1920, 1080), Vector2i(1280, 800)]:
		root.size = size
		await _mouse("%s" % size)
		await _pad_aims("%s" % size)
		await _mates("%s" % size)
	await _tap_it()
	await _building()
	for e in catch.errors: ok(false, e)
	print("tower target test: %s" % ("OK" if fails == 0 else "%d failures" % fails))
	quit(1 if fails else 0)

# a fight that stands still, with three enemies apart from each other near your tower and one far off, and one unit of yours
var foes := []
func fight_on() -> void:
	ctl.net = null; ctl.me = 0; ctl.coop_names = []
	s.start(Ctl.sample_setup(5), {"record": {}}); await frames()
	put(0, ctl.side().loadout[0])
	ctl.deselect(); ctl.start_round()
	await line_up()

func line_up() -> void:
	ctl.paused = true
	ctl.st.units.clear(); Sim.indexUnits(ctl.st)
	foes = []
	for at in [[12.0, -4.0], [18.0, 4.0], [24.0, -3.0], [60.0, 0.0]]: foes.append(Sim.makeUnit(ctl.st, 1, Sim.GD.DEF.o_earth.unit.duplicate(true), at[0], null, "Orcs", "Earth", false, at[1]))
	Sim.makeUnit(ctl.st, 0, Sim.GD.DEF.h_earth.unit.duplicate(true), 40.0, null, "Humans", "Earth", false, 3.0)
	Sim.indexUnits(ctl.st)
	hud.hide_banner(); s._frame_wait = -1.0; cam.set_build_view(false, true); cam.reset_view(); cam.snap(); await frames(); cam.snap(); await frames()
	for r in s.view.units.recs.values(): r.come = null      # with the fight paused they would never finish coming in (entrances.gd), and nothing in the air takes a click
	await frames()

func tower_at() -> Vector2:
	var tw = s.view.field.towers[0]
	return cam.unproject_position(tw.position.lerp(tw.top, 0.6))

func aims() -> Array: return s.view.overlay.aims.map(func(q): return q.id)

func picked(u, at: String) -> void:
	ok(ctl.sel_tower and ctl.aim_id() == u.id and ctl.side().aim == u.id, at + ": it is the target")
	ok(u.id in aims() and s.view.overlay.aiming, at + ": with its mark, the tower still selected")
	ok(hud.unit_card.is_visible_in_tree() and hud.unit_title.text.contains(u.name), at + ": and read below")

func closed(at: String) -> void:
	ok(not ctl.sel_tower and not s.view.overlay.aiming and hud.dialog == null, at + ": closed, no menu")

func _mouse(size: String) -> void:
	await fight_on()
	ok(foes.all(func(u): return at_unit(u.id) != Vector2.INF and root.get_visible_rect().has_point(at_unit(u.id))), size + ": the enemies are on the screen")
	ok(hud.command("Target") != null and hud.command("Target").is_visible_in_tree() and aims().is_empty(), size + ": a Target button, and no mark yet")
	for how in ["click", "key", "button"]:
		match how:
			"click": await click(tower_at())
			"key": await key(KEY_F)
			"button": await click(mid(hud.command("Target")))
		ok(ctl.sel_tower and s.view.overlay.aiming, "%s: the tower is selected by %s" % [size, how])
		ok(aims() == [foes[0].id] and ctl.side().aim == 0, size + ": the one it shoots at by itself has a mark")
		await click(at_unit(foes[2].id)); picked(foes[2], "%s, %s" % [size, how])
		await click(at_unit(foes[1].id) + Vector2(0, 26)); picked(foes[1], "%s, %s, a near miss" % [size, how])
		ok(hud.command("Target").get_node("Cap").text.contains("Auto"), size + ": the button says Auto")
		match how:
			"click": await click(tower_at())
			"key": await key(KEY_F)
			"button": await click(mid(hud.command("Target")))
		ok(ctl.sel_tower and ctl.side().aim == 0, "%s: %s again: back to the nearest" % [size, how])
		await key(KEY_F); closed(size + ", once more")
	# the pick stays with the tower closed, and a click on an enemy then reads it
	await key(KEY_F); await click(at_unit(foes[3].id)); picked(foes[3], size + ", one out of reach")
	for how in ["escape", "right", "ground", "button"]:
		if not ctl.sel_tower: await key(KEY_F); await click(at_unit(foes[3].id))
		match how:
			"escape": await key(KEY_ESCAPE)
			"right": await click(at_unit(foes[0].id), MOUSE_BUTTON_RIGHT)
			"ground": await click(Vector2(root.size) * Vector2(0.62, 0.3))
			"button": await click(mid(hud.command("CloseUnit")))
		closed("%s, %s" % [size, how])
		ok(ctl.side().aim == foes[3].id and aims() == [foes[3].id], "%s, %s: the target stays, with its mark" % [size, how])
	await click(at_unit(foes[1].id))
	ok(ctl.sel_unit == foes[1].id and ctl.side().aim == foes[3].id, size + ": a click on an enemy reads it")
	await key(KEY_F); ok(ctl.sel_tower and ctl.sel_unit < 0, size + ": the tower takes its place")
	await key(KEY_X); ok(not ctl.sel_tower and ctl.sel_unit >= 0, size + ": and the next unit the tower's")
	ctl.deselect()
	# Q and E, and the light under the mouse
	await key(KEY_F); await key(KEY_F); ok(ctl.side().aim == 0 or not ctl.sel_tower, size); ctl.deselect(); Sim.aimTower(ctl.st, 0, 0)
	await key(KEY_E); picked(foes[1], size + ", E"); await key(KEY_E); picked(foes[2], size + ", E again"); await key(KEY_Q); picked(foes[1], size + ", Q")
	_mouse_to(at_unit(foes[0].id)); await frames()
	ok(s.view.overlay.aim_hover == foes[0].id, size + ": the enemy under the mouse has a faint mark")
	_mouse_to(mid(hud.cmd_panel)); await frames(); ok(s.view.overlay.aim_hover == -1, size + ": none over the HUD")
	# it falls: the nearest again, and no mark is left
	foes[1].dead = true; ctl.st.units.erase(foes[1]); Sim.indexUnits(ctl.st); await frames()
	ok(ctl.aim_id() == 0 and not foes[1].id in aims() and ctl.sel_tower, size + ": it fell")
	ctl.deselect(); await frames(); ok(aims().is_empty(), size + ": no mark")
	# the round ends
	await key(KEY_F); ctl.st.phase = "build"; ctl._check_phase(); await frames()
	ok(not ctl.sel_tower and not s.view.overlay.aiming, size + ": the build phase closes it")

func _pad_aims(size: String) -> void:
	await fight_on()
	hud.pad_mode = true; hud.refresh(); await frames()
	ok(hud.prompt_lbl.text.contains("tower target") and hud.prompt_lbl.get_global_rect().size.x < root.size.x, size + ": the prompt says so and fits")
	await act("tow_alt"); ok(ctl.sel_tower, size + ": Y selects the tower")
	hud.refresh(); ok(hud.prompt_lbl.text.contains("LB/RB") and hud.prompt_lbl.get_global_rect().size.x < root.size.x, size + ": the prompt names the bumpers")
	await act("tow_tab_next"); picked(foes[1], size + ", RB")
	await act("tow_tab_next"); await act("tow_tab_next"); picked(foes[3], size + ", RB twice")
	await act("tow_tab_next"); picked(foes[0], size + ", RB goes round")
	await act("tow_tab_prev"); picked(foes[3], size + ", LB")
	await act("tow_alt"); ok(ctl.sel_tower and ctl.side().aim == 0, size + ": Y again: the nearest")
	await act("ui_cancel"); closed(size + ", B")
	await act("tow_tab_next"); picked(foes[1], size + ", RB at once")
	await act("tow_inspect"); ok(ctl.sel_unit >= 0 and not ctl.sel_tower, size + ": X reads units as before")
	hud.pad_mode = false; hud.refresh(); await frames()

# co-op: your pick is asked of the room and shows at once; the others' picks show in their colours; reading a teammate's building sends nothing
func _mates(size: String) -> void:
	var net: Room = await room(3, 1)
	ctl.apply_round([]); await line_up()
	net.asked.clear()
	await click(tower_at()); await click(at_unit(foes[2].id))
	ok(net.asked == [["aim", [foes[2].id]]] and ctl.aim_id() == foes[2].id and ctl.side().aim == 0, size + ", co-op: it is asked of the room (%s)" % [net.asked])
	ok(foes[2].id in aims(), size + ", co-op: and shows at once")
	ok(ctl.apply_net(2, "aim", [foes[2].id]) and ctl.side().aim == foes[2].id and ctl._aim_sent == -1, size + ", co-op: the host's word")
	ok(ctl.apply_net(0, "aim", [foes[0].id]) and ctl.apply_net(4, "aim", [foes[2].id]), size + ", co-op: the others'"); await frames()
	ok(aims() == [foes[0].id, foes[2].id, foes[2].id] and s.view.overlay.aims.map(func(q): return q.mine) == [false, true, false], size + ", co-op: a mark for each pick")
	ok(ctl.aim_id() == foes[2].id, size + ", co-op: theirs don't change yours")
	await click(at_unit(foes[1].id)); ctl.net_refused("aim"); await frames()
	ok(ctl.aim_id() == foes[2].id and ctl.hint == "", size + ", co-op: refused: the old one again, without a word")
	net.asked.clear(); ctl.read(0, ctl.st.sides[0].placed[0].uid); await frames()
	ok(net.asked.is_empty() and not ctl.sel_tower and ctl.looking(), size + ", co-op: reading a teammate's building sends nothing")
	await key(KEY_F); ok(ctl.sel_tower and not ctl.looking(), size + ", co-op: and the tower can be picked from there")
	ctl.deselect(); await frames()

func _tap_it() -> void:
	root.size = Vector2i(1280, 800)
	await fight_on()
	for p in [tower_at(), at_unit(foes[2].id)]:
		for down in [true, false]:
			var t := InputEventScreenTouch.new(); t.index = 0; t.position = p; t.pressed = down
			root.push_input(t, true)
		await frames()
	picked(foes[2], "touch")
	ctl.deselect(); _mouse_to(Vector2(900, 400)); _mouse_to(Vector2(940, 400)); await frames()

# in the build phase nothing of this is there
func _building() -> void:
	ctl.net = null; ctl.me = 0; s.start(Ctl.sample_setup(5), {"record": {}}); await frames()
	ctl.select_tower(); ok(not ctl.sel_tower and hud.command("Target") == null, "building: no target")
	await key(KEY_F); ok(ctl.st.phase == "combat" and not ctl.sel_tower, "building: F starts the round")
