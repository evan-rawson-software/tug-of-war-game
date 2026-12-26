# Looking at a co-op partner's base (battle_controller.gd look_at, battle_screen.gd _show_look): pressing a partner's row or face, P,
# or a controller's R3 puts their base in the place of yours, for teams of two, three and four, while building and in a fight. It
# is look only: nothing you can press then changes your base or theirs, or sends anything; the battle is the same to the last digit.
# Run: godot --headless --path . -s res://godot/battle_ui/tests/partner_look_test.gd
extends "res://godot/battle_ui/tests/partners_test.gd"

class Room extends Net:   # a room that writes down what this player asks for
	var asked := []
	func battle_request(a: String, args: Array) -> void: asked.append([a, args])

func stand(net: Net, si: int, many: int) -> void:   # some buildings for a player
	var side = ctl.st.sides[si]
	side.gold = 9000.0
	for d in side.loadout:
		if side.placed.size() < many: put(si, d)
	ok(side.placed.size() == many, "player %d has %d buildings" % [si / 2 + 1, many])

func put(si: int, d: Dictionary) -> bool:
	var side = ctl.st.sides[si]
	for r in 4:
		for c in side.unlocked:
			if Sim.canPlace(side, d, c.x, c.y, r): return ctl.apply_net(si, "place", [d.id, c.x, c.y, r])
	return false

func room(n: int, me := 0) -> Room:
	start(n, me)
	var r := Room.new(n); r.me = me
	ctl.net = r
	for p in n: stand(r, 2 * p, 2)
	ctl.deselect()
	await frames()
	return r

func act(name: String) -> void:
	for down in [true, false]:
		var e := InputEventAction.new(); e.action = name; e.pressed = down
		root.push_input(e)
	await frames()

func key(k: int) -> void:
	for down in [true, false]:
		var e := InputEventKey.new(); e.physical_keycode = k; e.keycode = k; e.pressed = down
		root.push_input(e)
	await frames()

func click(at: Vector2, button := MOUSE_BUTTON_LEFT) -> void:
	var m := InputEventMouseMotion.new(); m.position = at; m.global_position = at; m.relative = Vector2(9, 9)
	root.push_input(m, true)
	for down in [true, false]:
		var e := InputEventMouseButton.new(); e.button_index = button; e.position = at; e.global_position = at; e.pressed = down
		root.push_input(e, true)
	await frames()

class Catch extends Logger:
	var errors := []
	func _log_error(function: String, file: String, line: int, code: String, rationale: String, _n: bool, type: int, _b: Array) -> void:
		if type == ERROR_TYPE_SCRIPT: errors.append("%s:%d %s %s %s" % [file, line, function, code, rationale])

func mid(c: Control) -> Vector2: return c.get_global_rect().get_center()

# the board shows this player's buildings and no others
func shows(p: int, at: String) -> void:
	var side = ctl.st.sides[2 * p]
	var there: Array = side.placed
	ok(s.board.models.size() == there.size(), "%s: every building of player %d stands there (%d, %d)" % [at, p + 1, s.board.models.size(), there.size()])
	for b in there: ok(s.board.models.has(b.uid) and is_same(s.board.models[b.uid].b, b), "%s: %s is player %d's" % [at, b.def.name, p + 1])

func _run() -> void:
	var catch := Catch.new(); OS.add_logger(catch)
	Ctl = load("res://godot/battle_ui/battle_controller.gd"); Sim = load("res://godot/sim/sim.gd"); Coop = load("res://godot/run/coop.gd")
	load("res://godot/sim/game_data.gd").ensure()
	s = load("res://godot/battle_ui/battle_screen.tscn").instantiate(); root.add_child(s)
	ctl = s.ctl; hud = s.hud
	for size in [Vector2i(1920, 1080), Vector2i(1280, 800)]:
		root.size = size
		for n in [2, 3, 4]:
			await _build(n, "%s, %d players, building" % [size, n])
			await _fight(n, "%s, %d players, fighting" % [size, n])
	await _pad()
	await _late()
	await _picked()
	await _reason()
	# alone there is nobody to look at
	ctl.net = null; ctl.me = 0
	s.start(Ctl.sample_setup(7), {"record": {}}); await frames()
	await key(KEY_P)
	ok(not ctl.looking() and not hud.whose.visible, "P does nothing in a battle of your own")
	for e in catch.errors: ok(false, e)
	print("partner look test: %s" % ("OK" if fails == 0 else "%d failures" % fails))
	quit(1 if fails else 0)

func _build(n: int, at: String) -> void:
	var net: Room = await room(n, n - 1)   # the last seat, so the others come before it
	var me := n - 1
	hud.hide_banner()
	ctl.pick_card(ctl.loadout_ids()[0]); ctl.turn(); await frames()
	var card: String = ctl.sel_card; var turned: int = ctl.rot
	var was := Session.battle_hash(ctl.st)
	shows(me, at + ", first")
	for p in n - 1:
		await click(mid(row(p)))
		ok(ctl.look == p, at + ": a click on a row shows that base (%d, %d)" % [ctl.look, p])
		ok(not hud.tip.visible or hud._tip_from == row(p), at + ": no other row's tooltip comes up under the mouse")
		shows(p, at)
		ok(hud.whose.visible and shown(hud.whose, "Text").text == "%s's base" % ctl.coop_names[p], at + ": it says whose")
		apart([hud.whose, hud.map_panel, hud.cmd_panel, hud.partners, hud.tower_you], at)
	# nothing there can be used
	net.asked.clear()
	var there = ctl.shown_side()
	ok(hud._cmds.filter(func(e): return e != null).map(func(e): return str(e.btn.name)) == ["LookBack", "StartRound"], at + ": only Back and Ready can be pressed")
	await _meddle(at)
	ctl.select_building(there.placed[0].uid); await frames()
	ok(ctl.building(ctl.sel_uid) == there.placed[0], at + ": their building can be selected")
	ok(hud.details.is_visible_in_tree() and hud.details_head.text.contains(there.placed[0].def.name), at + ": and read")
	ok(hud.whose.is_visible_in_tree() and not hud.whose.get_global_rect().intersects(hud.mid_panel.get_global_rect()), at + ": under whose base it is")
	await _meddle(at + ", one selected")
	ok(net.asked.is_empty(), at + ": and nothing is asked of the room (%s)" % [net.asked])
	ok(Session.battle_hash(ctl.st) == was, at + ": the battle is as it was")
	# they go on building, and it shows
	var uid: int = there.placed[0].uid
	ok(ctl.apply_net(ctl.look * 2, "sell", [uid]), at + ": they sell it"); await frames()
	ok(ctl.sel_uid == 0, at + ": what they sold isn't selected any more")
	shows(ctl.look, at + ", after a sale")
	# back: first the selection, then the base
	ctl.select_building(there.placed[0].uid); await frames()
	await key(KEY_ESCAPE)
	ok(ctl.looking() and ctl.sel_uid == 0, at + ": Esc deselects first")
	await key(KEY_ESCAPE)
	ok(not ctl.looking() and not hud.whose.visible, at + ": then it goes back")
	shows(me, at + ", back")
	ok(ctl.sel_card == card and ctl.rot == turned, at + ": with the card you were placing")
	ok(hud.dialog == null, at + ": and no menu")
	# the other ways back
	for way in ["H", "right", "button"]:
		await click(mid(row(0)))
		ok(ctl.look == 0, at + ": looking again")
		await click(mid(row(0))); ok(ctl.look == 0, at + ": the row again changes nothing")
		match way:
			"H": await key(KEY_H)
			"right": await click(root.get_visible_rect().size / 2, MOUSE_BUTTON_RIGHT)
			"button": hud.command("LookBack").pressed.emit(); await frames()
		ok(not ctl.looking(), at + ": back by " + way)
	for i in n:
		await key(KEY_P)
		ok(ctl.look == (i if i < n - 1 else -1), at + ": P goes round the team")
	# Ready still works while looking, and the round brings your base back
	ctl.look_at(0); await frames()
	hud.command("StartRound").pressed.emit(); await frames()
	ok(net.asked == [["ready", []]], at + ": ready from there")
	ctl.apply_round([]); await frames()
	ok(not ctl.looking() and not hud.whose.visible, at + ": the round brings your own base back")
	shows(me, at + ", the round")

# everything a player could press
func _meddle(at: String) -> void:
	for k in [KEY_1, KEY_2, KEY_8, KEY_U, KEY_Z, KEY_C, KEY_DELETE, KEY_BACKSPACE, KEY_G, KEY_T, KEY_V, KEY_R, KEY_M]: await key(k)
	await act("tow_inspect")
	var uid: int = ctl.sel_uid
	ok(not ctl.upgrade("A") and not ctl.choose_path("A") and not ctl.path_button("B") and not ctl.sell() and not ctl.pick_up() and not ctl.upgrade_mine()
		and not ctl.upgrade_tower() and not ctl.choose_element("Fire") and not ctl.place_at(Vector2i(2, 2)), at + ": nothing to build with")
	ctl.pick_card(ctl.side().loadout[0].id); ctl.select_card(ctl.side().loadout[0].id); ctl.step_card(1); ctl.next_page()
	ok(ctl.looking() and ctl.sel_card == "" and ctl.sel_uid == uid and s.board.ghost_at.x == -99, at + ": and no card comes up")

func _fight(n: int, at: String) -> void:
	await room(n)
	ctl.apply_round([]); hud.hide_banner(); await frames()
	for i in 60: Sim.tick(ctl.st, Sim.C("dt"))
	ctl.paused = true   # the same moment before and after
	var cam = s.view.camera
	cam.look_at_lane(); cam.zoom *= 0.8
	var from := [cam.pan, cam.zoom, cam.build_goal]
	var was := Session.battle_hash(ctl.st)
	for p in range(1, n):
		await click(mid(row(p)))
		ok(ctl.look == p, at + ": a click on a face shows that base")
		shows(p, at)
		ok(cam.build_goal == 1.0, at + ": the camera goes there")
		ok(hud.damage.is_visible_in_tree() and hud.damage.rows[0].filter(func(r): return r.def != null).map(func(r): return r.name).all(func(x): return ctl.shown_side().placed.any(func(b): return b.def.get("unit") != null and b.def.unit.name == x)), at + ": with what their units are doing")
		ok(hud.scouting.position.x > 0 and not hud.whose.get_global_rect().intersects(hud.mid_panel.get_global_rect()), at + ": the name is clear of the console")
	ctl.select_building(ctl.shown_side().placed[0].uid); await frames()
	ok(hud.details.is_visible_in_tree() and hud.command("Upgrade") == null and hud.command("Sell") == null, at + ": their building can be read, no more")
	ctl.next_unit(); await frames()
	ok(ctl.sel_uid == 0 and hud.unit_card.is_visible_in_tree(), at + ": or a unit")
	await key(KEY_ESCAPE); await key(KEY_ESCAPE)
	ok(not ctl.looking() and hud.dialog == null, at + ": Esc, twice, goes back")
	shows(0, at + ", back")
	ok([cam.pan, cam.zoom, cam.build_goal] == from, at + ": and the camera to where it was")
	ok(Session.battle_hash(ctl.st) == was, at + ": the fight is as it was")
	# the round ends while you look
	ctl.look_at(1); ctl.paused = false
	for i in 200:
		if ctl.st.phase != "combat": break
		ctl.advance(0.5)
	await frames()
	ok(ctl.st.phase == "build" and not ctl.looking() and cam.build_goal == 1.0, at + ": the next build phase is at your own base")
	# and so does the battle
	ctl.apply_round([]); await frames()
	ctl.look_at(1); await frames()
	ctl.quit_battle(); ctl.advance(0.0); await frames()
	ok(not ctl.looking() and not hud.whose.visible and cam.build_goal == 0.0, at + ": the end is seen on the lane")
	ctl.look_at(1)
	ok(not ctl.looking(), at + ": nothing to look at after it")

# a controller: R3 goes round the team, LB and RB between partners, the D-pad and A over their base, B back; and A on a row
func _pad() -> void:
	var net: Room = await room(3)
	hud.pad_mode = true; hud.refresh(); await frames()
	for phase in ["building", "fighting"]:
		if phase == "fighting": ctl.apply_round([]); hud.hide_banner(); await frames(); ctl.paused = true
		var at: String = "controller, " + phase
		net.asked.clear()
		ok(hud.prompt_lbl.text.contains("R3"), at + ": the prompt names the button")
		ok(hud.prompt_lbl.text.contains("ready") == (phase == "building"), at + ": and Ready while building")
		await act("tow_partner")
		ok(ctl.look == 1, at + ": R3")
		ok(hud.prompt_lbl.text.contains("back") and hud.prompt_lbl.get_global_rect().size.x < root.size.x, at + ": the way back is in the prompts")
		await act("tow_tab_next"); ok(ctl.look == 2, at + ": RB, the next partner")
		await act("tow_tab_next"); ok(ctl.look == 1, at + ": RB, round again")
		await act("tow_tab_prev"); ok(ctl.look == 2, at + ": LB")
		ok(s.board.cursor.x >= 0 and s.board._glows[s.board.cursor].visible, at + ": the tile cursor is on their base")
		var b = ctl.shown_side().placed[0]
		s.board.set_cursor(Sim.tilesOf(b)[0])
		await act("ui_accept")
		ok(ctl.building(ctl.sel_uid) == b, at + ": A selects a building")
		await act("tow_alt")
		await act("ui_cancel"); ok(ctl.looking() and ctl.sel_uid == 0, at + ": B deselects")
		await act("ui_cancel"); ok(not ctl.looking() and hud.dialog == null, at + ": B goes back")
		row(2).grab_focus(); await frames()
		await act("ui_accept"); ok(ctl.look == 2, at + ": A on a row or a face")
		await act("tow_partner"); ok(not ctl.looking(), at + ": R3 after the last partner is your own base")
		ok(net.asked.is_empty(), at + ": and nothing was sent")
	ctl.paused = false; hud.pad_mode = false; hud.refresh(); await frames()

# what you did just before you went to look comes through while you look, and leaves the view alone
func _late() -> void:
	await room(2)
	var mine = ctl.side(); var n: int = mine.placed.size()
	mine.head = {}
	for d in mine.loadout: mine.head[d.id] = 3   # it arrives with its path to pick
	ctl.look_at(1); ctl.select_building(ctl.shown_side().placed[0].uid); await frames()
	var uid: int = ctl.sel_uid
	for d in mine.loadout:
		if mine.placed.size() == n and not Sim.usedUp(mine, d): put(0, d)
	await frames()
	ok(mine.placed.size() == n + 1 and ctl.look == 1 and ctl.sel_uid == uid, "your own building, placed late, doesn't take the selection")
	shows(1, "after it")
	# yours and theirs are numbered alike: selling yours leaves theirs selected
	ok(ctl.apply_net(0, "sell", [uid]) and ctl.sel_uid == uid, "a late sale of yours leaves their building selected")
	await frames(); shows(1, "after the sale")
	ctl.look_at(-1); await frames(); shows(0, "and yours is right after")

# buildings picked up, yours and theirs (Evan, 2026-12-26: "the ability to pick up any tower and put it back in the inventory")
func _picked() -> void:
	var net: Room = await room(2)
	var theirs = ctl.st.sides[2]; var mine = ctl.side()
	ctl.look_at(1); ctl.select_building(theirs.placed[0].uid); await frames()
	var b = theirs.placed[0]
	ok(ctl.apply_net(2, "lift", [b.uid]) and ctl.sel_uid == 0, "a building they pick up isn't selected any more"); await frames()
	shows(1, "they have picked one up")
	ok(ctl.apply_net(2, "put", [b.uid, b.x, b.y, b.rot]), "they put it down"); await frames()
	shows(1, "they moved it")
	# yours comes up while you look: it waits in your hand
	var up = mine.placed[0]
	ok(ctl.apply_net(0, "lift", [up.uid]) and ctl.look == 1 and ctl.sel_card == "", "one of yours picked up late leaves the view alone"); await frames()
	shows(1, "yours is up")
	ctl.look_at(-1); ctl.pick_card(up.def.id); await frames()
	ok(ctl.carried() == up, "it is in your hand")
	# and one chosen in your hand is there again after a look
	ctl.look_at(1); await frames()
	ok(ctl.carried() == null and up.held and s.board.ghost_at.x == -99, "nothing in hand while you look")
	ctl.look_at(-1); await frames()
	ok(ctl.carried() == up, "and in hand again after")
	shows(0, "with yours still up")

# after a loss every player reads the same reason, whichever enemy base they faced (critic pass 24: two players were told of two different buildings)
func _reason() -> void:
	await room(2)
	var most := ["", 0.0]
	for si in [1, 3]:
		var side = ctl.st.sides[si]
		side.gold = 9000.0
		for d in side.loadout:
			if d.kind != "spawner" or side.placed.size() == 2: continue
			for c in side.unlocked:
				if Sim.place(ctl.st, si, d.id, c.x, c.y) != null: break
		for b in side.placed:
			b.dmgDone = 1000.0 * si + 100 * side.placed.find(b); b.over = 0.0
			if b.dmgDone > most[1]: most = [b.def.name, b.dmgDone]
	ctl.st.phase = "over"; ctl.st.winner = 1
	var said := []
	for p in 2: ctl.me = 2 * p; said.append(ctl.report().beat)
	ctl.me = 0
	ok(said[0] == said[1], "one reason for the team: %s" % [said])
	ok(most[0] != "" and most[0] in said[0], "%s did the most damage of both enemy bases: %s" % [most[0], said[0]])
