# The battle's keyboard, mouse and controller, headless, with real input events: WASD and the arrow keys pan the camera
# and move no focus and no tile cursor; so does the mouse at the screen's edge; a HUD button clicked with the mouse
# doesn't keep the keyboard; Shift+arrows and Tab make the screen playable by keyboard alone; the jump keys and every
# command key; menus and Settings switch the camera's keys off; a controller works as in docs/controls.md.
# Run: godot --headless --path . -s res://godot/battle_ui/tests/controls_test.gd
extends SceneTree

var fails := 0
var scr
var cam
var ctl
var hud

class Shell extends Node:
	var overlays: Control
	func holds_battle() -> bool: return false

func _init() -> void: _run.call_deferred()

func ok(c: bool, what: String) -> void:
	if not c: fails += 1; print("FAIL: ", what)

func _run() -> void:
	root.size = Vector2i(1920, 1080)
	var Ctl = load("res://godot/battle_ui/battle_controller.gd")
	var gs = root.get_node("GameSettings")
	scr = load("res://godot/battle_ui/battle_screen.tscn").instantiate()
	root.add_child(scr)
	await process_frame
	scr.start(Ctl.sample_setup(5), {"record": {}})
	ctl = scr.ctl; hud = scr.hud; cam = scr.view.camera
	hud.hide_banner()
	mouse(Vector2(900, 400))
	await frames(3)

	# --- panning ---
	for phase in ["build", "combat"]:
		if phase == "combat": ctl.start_round(); await frames(2)
		for keys in [[KEY_W, KEY_UP], [KEY_S, KEY_DOWN], [KEY_A, KEY_LEFT], [KEY_D, KEY_RIGHT]]:
			for k in keys:
				var how := await held(k)
				var want: Vector2 = {KEY_W: Vector2(0, 1), KEY_S: Vector2(0, -1), KEY_A: Vector2(-1, 0), KEY_D: Vector2(1, 0)}[keys[0]]
				ok(how.length() > 0.5 and how.normalized().dot(want) > 0.95, "%s pans in the %s phase (%s)" % [OS.get_keycode_string(k), phase, how])
				ok(root.gui_get_focus_owner() == null, "%s gives nothing the focus" % OS.get_keycode_string(k))
				ok(scr.board.cursor.x < 0, "%s doesn't move the tile cursor" % OS.get_keycode_string(k))
		if phase == "build":
			var one := (await held(KEY_D)).length()
			var both := (await held(KEY_D, [KEY_W])).length()
			ok(absf(both / maxf(one, 0.001) - 1.0) < 0.12, "a diagonal is as fast as a straight line (%.2f, %.2f)" % [one, both])
			cam.reset_view(); cam.zoom = 0.5; cam.snap()
			var close := (await held(KEY_D, [], false)).length()
			ok(absf(close / maxf(one, 0.001) - 0.5) < 0.12, "zoomed in to half, half as fast over the ground (%.2f, %.2f)" % [close, one])
			ok((await held(KEY_D, [KEY_CTRL])).length() < 0.01, "Ctrl+D doesn't pan")
			gs.set_value("controls", "camera_speed", 200)
			var fast := (await held(KEY_D)).length()
			gs.set_value("controls", "camera_speed", 100)
			ok(absf(fast / maxf(one, 0.001) - 2.0) < 0.3, "camera speed 200%% is twice as fast (%.2f, %.2f)" % [fast, one])
	# --- the screen's edge ---
	for e in [[Vector2(1919, 500), Vector2(1, 0)], [Vector2(0, 500), Vector2(-1, 0)], [Vector2(900, 0), Vector2(0, 1)], [Vector2(900, 1079), Vector2(0, -1)]]:
		cam.reset_view(); cam.snap()
		mouse(e[0])
		var how := await moved(5)
		ok(how.length() > 0.3 and how.normalized().dot(e[1]) > 0.95, "the edge at %s pans (%s)" % [e[0], how])
	gs.set_value("controls", "edge_pan", false)
	cam.reset_view(); cam.snap()
	ok((await moved(8)).length() < 0.01, "edge pan off in Settings")
	gs.set_value("controls", "edge_pan", true)
	mouse(Vector2(1919, 500)); cam.propagate_notification(Node.NOTIFICATION_WM_MOUSE_EXIT)
	ok((await moved(8)).length() < 0.01, "no edge pan with the mouse outside the window")
	mouse(Vector2(1919, 500)); cam.propagate_notification(Node.NOTIFICATION_APPLICATION_FOCUS_OUT)
	ok((await moved(8)).length() < 0.01, "no edge pan without the window's focus")
	cam.propagate_notification(Node.NOTIFICATION_APPLICATION_FOCUS_IN)
	var t := InputEventScreenTouch.new(); t.index = 0; t.position = Vector2(1919, 500); t.pressed = true
	send(t); t = t.duplicate(); t.pressed = false; send(t)
	ok((await moved(8)).length() < 0.01, "no edge pan after a touch")
	mouse(Vector2(900, 400))
	# --- the jumps ---
	cam.reset_view(); cam.snap(); tap(KEY_H); await frames(2); cam.snap()
	var base: Vector3 = scr.board.global_position
	ok(cam.unproject_position(base).distance_to(hud.free_rect().get_center()) < 160 and cam.zoom < 0.9, "H shows your base close up")
	ctl.advance(3.0); tap(KEY_SPACE); await frames(1); cam.snap()
	var near := 0
	for u in ctl.st.units: if Rect2(0, 0, 1920, 1080).has_point(scr.view.screen_pos(u.id)): near += 1
	ok(near > 0, "Space shows the fight")
	tap(KEY_HOME); await frames(1)
	ok(cam.zoom == 1.0 and cam.pan.length() < 0.01, "Home resets the view")
	# --- combat keys ---
	tap(KEY_4); ok(ctl.speed == 4, "4: speed")
	tap(KEY_1); ok(ctl.speed == 1, "1: speed")
	tap(KEY_T); ok(ctl.speed == 2, "T: next speed")
	tap(KEY_1)
	tap(KEY_X); ok(ctl.sel_unit >= 0, "X: next unit")
	tap(KEY_ESCAPE); ok(ctl.sel_unit < 0, "Escape deselects the unit")
	var g := 0
	while ctl.st.phase == "combat" and g < 600: g += 1; ctl.advance(0.5); await process_frame
	await frames(2); hud.hide_banner()
	ok(ctl.st.phase == "build", "back in the build phase")

	# --- a clicked HUD button lets go of the keyboard ---
	ctl.side().gold = 50000.0
	hud.refresh(); await frames(2)
	var mine: Button = hud.command("GoldMine")
	click(mine.get_global_rect().get_center()); await frames(2)
	ok(ctl.side().mine == 1, "the button was pressed")
	ok(root.gui_get_focus_owner() == null, "a clicked button doesn't keep the focus")
	mouse(Vector2(900, 400))
	var after := await held(KEY_LEFT)
	ok(after.x < -0.5 and root.gui_get_focus_owner() == null, "arrow keys pan right after a click on the HUD")
	tap(KEY_SPACE); tap(KEY_ENTER); await frames(2)
	ok(ctl.side().mine == 1, "Space and Enter don't press it again")
	tap(KEY_HOME)

	# --- build keys ---
	tap(KEY_G); ok(ctl.side().mine == 2, "G: gold mine")
	var tl: int = ctl.tower_side().towerLvl
	tap(KEY_T); ok(ctl.tower_side().towerLvl == tl + 1, "T: tower")
	ctl.deselect()
	tap(KEY_3); ok(ctl.sel_card == ctl.loadout_ids()[2], "3 picks the third card")
	tap(KEY_E); ok(ctl.sel_card == ctl.loadout_ids()[3], "E: next card")
	tap(KEY_Q); tap(KEY_Q); ok(ctl.sel_card == ctl.loadout_ids()[1], "Q: previous card")
	ok(scr.board.cursor.x < 0, "Q and E leave the ghost at the mouse")
	tap(KEY_B); ok(ctl.sel_card == "", "B cancels placing")
	# by keyboard alone: pick, Shift+arrows, Enter
	tap(KEY_1)
	tap(KEY_RIGHT, true)
	ok(scr.board.cursor.x >= 0, "Shift+arrow brings up the tile cursor")
	var at: Vector2i = scr.board.cursor
	var z: Vector3 = cam.pan
	tap(KEY_RIGHT, true); tap(KEY_DOWN, true)
	ok(scr.board.cursor == at + Vector2i(1, 1), "Shift+arrows move it")
	ok(cam.pan.is_equal_approx(z), "Shift+arrows don't pan")
	scr.board.set_cursor(ctl.ok_cells().keys()[0])
	var n0: int = ctl.side().placed.size()
	tap(KEY_ENTER); ok(ctl.side().placed.size() == n0 + 1, "Enter places at the tile cursor")
	ctl.deselect()
	tap(KEY_TAB); await frames(1)
	var fo := root.gui_get_focus_owner()
	ok(fo != null and hud.root.is_ancestor_of(fo), "Tab goes to the HUD")
	ok((await held(KEY_RIGHT)).x > 0.5 and root.gui_get_focus_owner() == fo, "with a button focused the arrows still pan")
	tap(KEY_LEFT, true); ok(root.gui_get_focus_owner() == null and scr.board.cursor.x >= 0, "Shift+arrow goes back to the board")
	scr.board.set_cursor(Vector2i(-1, -1))
	# a building: upgrade, paths, sell
	var b = ctl.side().placed[0]
	ctl.select_building(b.uid); await frames(1)
	var g2 := 0
	while b.path == null and g2 < 12:
		g2 += 1; ctl.side().gold = 50000.0; hud.refresh()
		if hud.command("Upgrade") != null:
			var lv: int = b.level
			tap(KEY_U); ok(b.level == lv + 1, "U: upgrade")
		else: tap(KEY_C)
		await frames(1)
	ok(b.path == "B", "C: path B")
	tap(KEY_DELETE); ok(not ctl.side().placed.has(b), "Delete: sell")
	tap(KEY_2)
	scr.board.set_cursor(ctl.ok_cells().keys()[0]); tap(KEY_ENTER)
	b = ctl.side().placed.back(); ctl.select_building(b.uid)
	g2 = 0
	while b.path == null and g2 < 12:
		g2 += 1; ctl.side().gold = 50000.0; hud.refresh(); await frames(1)
		tap(KEY_U if hud.command("Upgrade") != null else KEY_Z)
	ok(b.path == "A", "Z: path A")
	tap(KEY_BACKSPACE); ok(not ctl.side().placed.has(b), "Backspace: sell")
	# WASD on its own never sells, picks a path or presses anything
	tap(KEY_2); scr.board.set_cursor(ctl.ok_cells().keys()[0]); tap(KEY_ENTER)
	b = ctl.side().placed.back(); ctl.select_building(b.uid); await frames(1)
	var gold: float = ctl.side().gold
	for k in [KEY_W, KEY_A, KEY_S, KEY_D]: tap(k)
	ok(ctl.side().placed.has(b) and ctl.side().gold == gold and ctl.sel_uid == b.uid, "WASD presses no command")
	tap(KEY_B); ok(ctl.sel_uid == 0, "B deselects a building")
	await _picking_up(b)

	# --- a menu over the battle: no panning ---
	tap(KEY_F10); await frames(1)
	ok(hud.dialog != null, "F10 opens the menu")
	ok((await held(KEY_D, [], false)).length() < 0.01, "no panning behind a dialog")
	mouse(Vector2(1919, 500)); ok((await moved(8)).length() < 0.01, "no edge pan behind a dialog")
	hud.close_quit(); mouse(Vector2(900, 400)); await frames(1)
	# the same under the run screens' pause menu in co-op, where the battle goes on
	var sh := Shell.new(); root.add_child(sh); sh.overlays = Control.new(); sh.add_child(sh.overlays); sh.overlays.add_child(Control.new())
	scr.shell = sh; await frames(1)
	ok((await held(KEY_D, [], false)).length() < 0.01, "no panning behind the pause menu in co-op")
	scr.shell = null; sh.queue_free(); await frames(1)
	# the ghost stays under a still mouse while the view moves
	cam.reset_view(); cam.snap(); ctl.pick_card(ctl.loadout_ids()[0])
	mouse(scr.board.cell_screen(cam, Vector2i(3, 3)))
	var over: Vector2 = scr.board.pointer
	key(KEY_D, true); await moved(20); key(KEY_D, false); await frames(2)
	ok(scr.board.pointer.x > over.x + 0.3, "the ghost follows the mouse while the keys pan (%s, %s)" % [over, scr.board.pointer])
	ctl.deselect()

	# --- the controller, as in docs/controls.md ---
	cam.reset_view(); cam.snap()
	pad(JOY_BUTTON_RIGHT_SHOULDER); await frames(1)
	ok(ctl.sel_card != "" and scr.board.cursor.x >= 0, "RB: a card, and the cursor on the board")
	scr.board.set_cursor(Vector2i(3, 3))
	pad(JOY_BUTTON_DPAD_RIGHT); ok(scr.board.cursor == Vector2i(4, 3), "D-pad moves the tile cursor")
	ok(cam.pan.length() < 3.0 and not cam.get("moved"), "D-pad doesn't pan")
	scr.board.set_cursor(ctl.ok_cells().keys()[0]); n0 = ctl.side().placed.size()
	pad(JOY_BUTTON_A); ok(ctl.side().placed.size() == n0 + 1, "A places")
	pad(JOY_BUTTON_B); await frames(1)
	scr.board.set_cursor(Vector2i(3, scr.board.gh - 1))
	pad(JOY_BUTTON_DPAD_DOWN); await frames(1)
	fo = root.gui_get_focus_owner()
	ok(fo != null and hud.root.is_ancestor_of(fo), "D-pad down from the last row goes to the HUD")
	pad(JOY_BUTTON_DPAD_RIGHT); await frames(1)
	ok(root.gui_get_focus_owner() != null and root.gui_get_focus_owner() != fo, "D-pad moves the focus")
	var p0: Vector3 = cam.pan
	stick(1.0); await frames(10); stick(0.0)
	ok(cam.pan.distance_to(p0) > 0.5, "the right stick pans")
	# the tower's element: the first upgrade brings the pick up with the focus on it, B leaves it for later, A picks, the focus stays on the card
	var tw = ctl.tower_side()
	ctl.side().gold = 50000.0; hud.refresh()
	hud.tower_btn.grab_focus(); await frames(1)
	pad(JOY_BUTTON_A); await frames(4)
	ok(tw.towerLvl == 1 and ctl.picking_element() and root.gui_get_focus_owner() == hud.tower_pick.get_node("BoxFire"), "A on the tower: its first upgrade, the focus on the six elements")
	pad(JOY_BUTTON_B); await frames(4)
	ok(not ctl.picking_element() and tw.towerEl == "", "B leaves the pick for later")
	hud.tower_btn.grab_focus(); await frames(1)
	pad(JOY_BUTTON_A); await frames(4)
	ok(ctl.picking_element() and tw.towerLvl == 1 and root.gui_get_focus_owner() == hud.tower_pick.get_node("BoxFire"), "the tower button brings it back")
	pad(JOY_BUTTON_DPAD_RIGHT); await frames(1)
	ok(root.gui_get_focus_owner() == hud.tower_pick.get_node("BoxFrost"), "D-pad right: the next element")
	pad(JOY_BUTTON_A); await frames(4)
	ok(tw.towerEl == "Frost" and (root.gui_get_focus_owner() != null or scr.board.cursor.x >= 0), "A picks it")
	# the keyboard and the mouse
	for how in ["key", "box"]:
		tw.towerEl = ""; tap(KEY_T); await frames(3)
		ok(ctl.picking_element(), "T brings the pick up")
		ok(_offered("Storm") == 1, "and each element is offered once")
		if how == "key": tap(KEY_7); tap(KEY_8); ok(ctl.picking_element() and ctl.sel_card == "", "7 and 8 do nothing meanwhile"); tap(KEY_3)
		else: click(hud.tower_pick.get_node("BoxStorm").get_global_rect().get_center())
		await frames(2)
		ok(tw.towerEl == "Storm" and not ctl.picking_element(), "Storm picked by its " + how)
	tw.towerEl = ""; tap(KEY_T); await frames(1); tap(KEY_ESCAPE); await frames(1)
	ok(not ctl.picking_element() and hud.dialog == null, "Escape closes the pick, not the battle")
	tap(KEY_T); await frames(1); tap(KEY_B); ok(not ctl.picking_element(), "B closes it")
	# its faction at level 3, the same way: the controller, a key, the box and a touch
	tw.towerEl = "Storm"; tw.towerLvl = 2; ctl.side().gold = 50000.0; hud.refresh()
	hud.tower_btn.grab_focus(); await frames(1)
	pad(JOY_BUTTON_A); await frames(4)
	ok(tw.towerLvl == 3 and ctl.picking_faction() and root.gui_get_focus_owner() == hud.tower_pick.get_node("BoxHumans"), "A on the tower: level 3, the focus on the factions")
	pad(JOY_BUTTON_B); await frames(4)
	ok(not ctl.picking_faction() and tw.towerFa == "", "B leaves the pick for later")
	hud.tower_btn.grab_focus(); await frames(1)
	pad(JOY_BUTTON_A); await frames(4)
	pad(JOY_BUTTON_DPAD_RIGHT); await frames(1)
	ok(tw.towerLvl == 3 and root.gui_get_focus_owner() == hud.tower_pick.get_node("BoxDwarves"), "the tower button brings it back; D-pad right: the next faction")
	pad(JOY_BUTTON_A); await frames(4)
	ok(tw.towerFa == "Dwarves" and (root.gui_get_focus_owner() != null or scr.board.cursor.x >= 0), "A picks it")
	for how in ["key", "box", "touch"]:
		tw.towerFa = ""; tap(KEY_T); await frames(3)
		ok(ctl.picking_faction() and hud.tower_pick.get_child_count() == 4 and _offered("Elves") == 1, "T brings the pick up: the four factions brought")
		var elves: Vector2 = hud.tower_pick.get_node("BoxElves").get_global_rect().get_center()
		if how == "key": tap(KEY_5); tap(KEY_8); ok(ctl.picking_faction() and ctl.sel_card == "", "5 and 8 do nothing meanwhile"); tap(KEY_3)
		elif how == "touch":
			for down in [true, false]:
				var tp := InputEventScreenTouch.new(); tp.index = 0; tp.position = elves; tp.pressed = down
				send(tp)
		else: click(elves)
		await frames(2)
		ok(tw.towerFa == "Elves" and not ctl.picking_faction(), "Elves picked by its " + how)
	ok(hud.tower_you.find_child("Faction", true, false).visible and not hud.tower_foe.find_child("Faction", true, false).visible, "its sign stands beside your tower's name")
	await _taming()
	# moving a building: X lifts the one under the cursor (or the selected one), the D-pad takes it along, A puts it down, B puts it back
	ctl.deselect()
	b = ctl.side().placed[0]
	var home: Vector2i = scr.Sim.tilesOf(b)[0]
	scr._to_board(); scr.board.set_cursor(home); await frames(1)
	pad(JOY_BUTTON_X); await frames(2)
	ok(b.held and ctl.carried() == b and scr.board.cursor == home and scr.board.ghost_fits and scr.board.ghost_at == Vector2i(b.x, b.y), "X picks the building under the cursor up, its ghost where it stood")
	pad(JOY_BUTTON_B); await frames(2)
	ok(b.held and ctl.sel_card == "" and hud.cards[b.def.id].button.visible, "B leaves it in the hand")
	ctl.pick_card(b.def.id); await frames(2); scr._to_board(); scr.board.set_cursor(home); await frames(1)
	pad(JOY_BUTTON_A); await frames(4)
	ok(not b.held and scr.Sim.tilesOf(b).has(home), "chosen there, A places it again")
	scr.board.set_cursor(home); ctl.deselect(); await frames(1)
	pad(JOY_BUTTON_A); await frames(4)
	ok(ctl.sel_uid == b.uid and hud.command("PickUp") != null, "A selects it, and Pick up is on its card")
	hud.command("PickUp").grab_focus(); await frames(1)
	pad(JOY_BUTTON_A); await frames(2)
	ok(b.held and root.gui_get_focus_owner() == null and scr.board.cursor == home, "A on Pick up: back to the board with it")
	var free: Vector2i = ctl.ok_cells().keys().filter(func(c): return ctl.anchor_for(c.x, c.y) != Vector2i(b.x, b.y))[0]
	scr.board.set_cursor(free)
	pad(JOY_BUTTON_A); await frames(2)
	ok(not b.held and scr.Sim.tilesOf(b).has(free), "A puts it down somewhere else")
	pad(JOY_BUTTON_START); await frames(1)
	ok(ctl.st.phase == "combat", "Menu starts the round")
	await _number_row()
	scr.queue_free()
	await process_frame
	print("controls test: ", "OK" if fails == 0 else "%d failures" % fails)
	quit(1 if fails else 0)

# Fenja: after a round the enemies to tame come up with a controller's focus on the first, A tames, B closes, and her button beside the tower's
# opens them again
func _taming() -> void:
	var Sim = scr.Sim; var s = ctl.side(); var was = s.cmd
	ctl.deselect()
	s.cmd = Sim.GD.commander("fenja")
	for id in ["o_earth", "h_fire", "b_storm"]:
		var def: Dictionary = Sim.GD.DEF[id]
		var u = Sim.makeUnit(ctl.st, 1, def.unit.merged({"at": "Light"}), 40.0, 0, def.faction, def.element, false)
		ctl.st.units.erase(u); u.bounty = 30; s.cages.append(u)
	Sim.indexUnits(ctl.st)
	root.get_node("GameSettings").set("pad_mode", true); hud.pad_mode = true
	s.gold = 500.0; ctl._last_phase = "combat"; ctl._check_phase(); ctl.changed.emit(); await frames(4)
	var focus := func(): return root.gui_get_focus_owner()
	ok(ctl.picking_tame() and focus.call() == hud.pick_box(0), "after the round the focus is on the first enemy to tame (%s)" % focus.call())
	ok(hud.prompt_lbl.text.contains("[b]B[/b] close"), "and the prompt says what B does: %s" % hud.prompt_lbl.text)
	pad(JOY_BUTTON_B); await frames(4)
	ok(not ctl.picking_tame() and s.pet == -1, "B closes them")
	hud.command("StartRound").grab_focus(); await frames(1)   # the way there: up from Fight to the tower, and right
	pad(JOY_BUTTON_DPAD_UP); await frames(1)
	pad(JOY_BUTTON_DPAD_RIGHT); await frames(1)
	ok(focus.call() == hud.command("Tame"), "right of the tower's upgrade: Tame (%s)" % focus.call())
	pad(JOY_BUTTON_A); await frames(4)
	ok(ctl.picking_tame() and focus.call() == hud.pick_box(0), "A brings them back, the focus on the first")
	pad(JOY_BUTTON_DPAD_RIGHT); await frames(1); pad(JOY_BUTTON_A); await frames(4)
	ok(s.pet == 1 and not ctl.picking_tame() and (focus.call() != null or scr.board.cursor.x >= 0), "right and A tame the second")
	tap(KEY_K); await frames(4); tap(KEY_2); await frames(2)
	ok(s.pet == -1 and s.gold == 500.0 and ctl.picking_tame(), "K opens them too, and 2 gives it back")
	tap(KEY_K); await frames(2)
	ok(not ctl.picking_tame(), "K closes them")
	s.cages = []; s.cmd = was; ctl.changed.emit(); await frames(2)

# picking up with the mouse and the keyboard
func _picking_up(b) -> void:
	ctl.side().gold = 50000.0
	cam.reset_view(); cam.snap(); hud.hide_banner(); await frames(3)
	var Sim = scr.Sim
	var at: Vector2 = scr.board.building_screen(cam, b.uid)
	click(at); await frames(1)
	ok(ctl.sel_uid == b.uid, "a click selects it")
	var gold: float = ctl.side().gold
	click(hud.command("PickUp").get_global_rect().get_center()); await frames(1)
	ok(b.held and scr.board.models.get(b.uid) == null and hud.command("PickUp") == null and hud.command("CancelPlacing") != null, "a click on Pick up picks it up")
	var was := Vector2i(b.x, b.y)
	var free: Vector2i = ctl.ok_cells().keys().filter(func(c): return not Sim.tilesOf(b).has(c) and ctl.anchor_for(c.x, c.y) != was).back()
	mouse(scr.board.cell_screen(cam, free)); await frames(2)
	ok(scr.board.ghost_fits and scr.board._ghost != null and not scr.board._cost.visible, "its ghost follows the mouse, with no price")
	click(scr.board.cell_screen(cam, free)); await frames(2)
	ok(not b.held and Vector2i(b.x, b.y) != was and Sim.tilesOf(b).has(free) and scr.board.models.has(b.uid) and ctl.side().gold == gold and ctl.sel_card == "", "a click puts it down, for free")
	# M, R and Escape; the right button
	for how in ["escape", "right"]:
		was = Vector2i(b.x, b.y); var turned: int = b.rot; var level: int = b.level
		ctl.select_building(b.uid); tap(KEY_M); await frames(1)
		ok(b.held, "M picks it up")
		tap(KEY_R); ok(ctl.rot != turned or Sim.turns(b.def) == 1, "R turns it")
		if how == "escape": tap(KEY_ESCAPE)
		else:
			for down in [true, false]:
				var e := InputEventMouseButton.new(); e.button_index = MOUSE_BUTTON_RIGHT; e.position = scr.board.cell_screen(cam, free); e.pressed = down
				send(e)
		await frames(1)
		ok(b.held and ctl.sel_card == "" and hud.dialog == null and scr.board._ghost == null, "%s leaves it in the hand" % how)
		click(hud.cards[b.def.id].button.get_global_rect().get_center()); await frames(1)
		ok(ctl.carried() == b, "a click on its card takes it up again")
		ctl.rot = turned; ok(ctl.place_at(was) and not b.held and b.level == level, "and it goes down at its level")
		await frames(1)
	# onto another building: the two change places
	var o = ctl.side().placed.filter(func(x): return x != b)
	if o.is_empty():
		ctl.pick_card(ctl.loadout_ids()[0]); var c: Vector2i = ctl.ok_cells().keys()[0]; ctl.cell_tap(c.x, c.y); ctl.deselect(); o = [ctl.side().placed.back()]
	ctl.select_building(b.uid); tap(KEY_M); await frames(1)
	var spot = null
	for c in Sim.tilesOf(o[0]):
		mouse(scr.board.cell_screen(cam, c)); await frames(2)
		if scr.board.ghost_swap: spot = c; break
	ok(spot != null, "over another building the ghost offers to take its place")
	if spot != null:
		click(scr.board.cell_screen(cam, spot)); await frames(2)
		ok(not b.held and o[0].held and ctl.carried() == o[0], "a click does it, and the other comes to hand")
		tap(KEY_DELETE); await frames(1)
		ok(not ctl.side().placed.has(o[0]) and ctl.held().is_empty(), "Delete sells the one in hand")
	ctl.deselect()
	# touch: Pick up leaves the ghost where the building stood with its Place button, a tap moves it, a second tap builds
	ctl.select_building(b.uid)
	var t := InputEventScreenTouch.new(); t.index = 0; t.position = hud.command("PickUp").get_global_rect().get_center(); t.pressed = true
	await frames(1); t.position = hud.command("PickUp").get_global_rect().get_center()
	send(t); t = t.duplicate(); t.pressed = false; send(t); await frames(2)
	ok(b.held and hud.place_btn.visible and not hud.place_btn.disabled, "touch: the Place button is under the ghost")
	hud.place_btn.pressed.emit(); await frames(2)
	ok(not b.held, "and puts it down")
	mouse(Vector2(900, 400)); mouse(Vector2(920, 400)); await frames(1)

# the number row reaches a whole deck: 0 is its tenth card, and More where there are more than ten
func _number_row() -> void:
	var Sim = scr.Sim
	var setup: Dictionary = load("res://godot/battle_ui/battle_controller.gd").sample_setup(5)
	for n in [10, 12]:
		setup.playerIds = Sim.GD.DEF.values().filter(func(d): return d.get("unit") != null and d.rarity == "Bronze").slice(0, n).map(func(d): return d.id)
		scr.start(setup, {"record": {}}); ctl = scr.ctl; hud = scr.hud; hud.hide_banner(); await frames(3)
		var ids: Array = ctl.loadout_ids()
		tap(KEY_9); ok(ids.size() == n and ctl.sel_card == ids[8], "9 picks the ninth card of %d" % n)
		tap(KEY_0); await frames(2)
		if n == 10: ok(ctl.sel_card == ids[9] and hud.command("MoreCards") == null, "0 picks the tenth of ten")
		else:
			ok(ctl.sel_card == "" and ctl.card_page == 1, "0 turns the page of twelve")
			tap(KEY_1); ok(ctl.sel_card == ids[9], "where 1 is the tenth card")

# how many buttons on the console offer this element or faction
func _offered(what: String) -> int:
	return hud.console.find_children("*" + what, "Button", true, false).filter(func(b): return b.is_visible_in_tree()).size()

func frames(n: int) -> void:
	for i in n: await process_frame

# the event as the window gets it: the held keys' state, then the viewport
func send(e: InputEvent) -> void:
	Input.parse_input_event(e)
	Input.flush_buffered_events()

func key(k: int, down: bool, shift := false) -> void:
	var e := InputEventKey.new(); e.keycode = k; e.physical_keycode = k; e.pressed = down; e.shift_pressed = shift
	send(e)

func tap(k: int, shift := false) -> void:
	if shift: key(KEY_SHIFT, true)
	key(k, true, shift); key(k, false, shift)
	if shift: key(KEY_SHIFT, false)

# holds a key for a third of a second of game time and says how the view moved, along the screen's right and up
func held(k: int, with := [], reset := true) -> Vector2:
	if reset: cam.reset_view(); cam.snap()
	for w in with: key(w, true)
	key(k, true)
	var m := await moved(10)
	key(k, false)
	for w in with: key(w, false)
	return m

func moved(n: int) -> Vector2:
	await process_frame
	var a: Vector3 = cam.pan
	var r := Vector3(cam.global_basis.x.x, 0, cam.global_basis.x.z).normalized()
	var u := Vector3(-cam.global_basis.z.x, 0, -cam.global_basis.z.z).normalized()
	for i in n: cam._process(1.0 / 30.0)
	var d: Vector3 = cam.pan - a
	return Vector2(d.dot(r), d.dot(u))

func mouse(p: Vector2) -> void:
	var e := InputEventMouseMotion.new(); e.position = p; e.global_position = p; e.relative = Vector2(20, 0)
	send(e)

func click(p: Vector2) -> void:
	mouse(p)
	for down in [true, false]:
		var e := InputEventMouseButton.new(); e.button_index = MOUSE_BUTTON_LEFT; e.position = p; e.global_position = p; e.pressed = down
		send(e)

func pad(b: int) -> void:
	for down in [true, false]:
		var e := InputEventJoypadButton.new(); e.button_index = b; e.pressed = down
		send(e)

func stick(x: float) -> void:
	var e := InputEventJoypadMotion.new(); e.axis = JOY_AXIS_RIGHT_X; e.axis_value = x
	send(e)
