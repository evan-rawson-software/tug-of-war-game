# Co-op: every player's base stands behind the team's tower, side by side (base_board.gd stand, battle_screen.gd boards, visit), for teams
# of two, three and four, while building and in a fight: all on the screen and on firm ground on every battlefield, each what its player
# built and live as they build; theirs can be read and no more, a slip of the hand while placing never lands on one; P, H, Esc and the
# buttons move the view alone. The battle is the same to the last digit.
# Run: godot --headless --path . -s res://godot/battle_ui/tests/coop_bases_test.gd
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


# every base shows its own player's buildings and no others
func stands(at: String) -> void:
	ok(s.boards.size() == ctl.players(), at + ": a base for each player")
	for p in ctl.players():
		var b = s.boards[p]; var there: Array = ctl.st.sides[2 * p].placed
		ok(b.models.size() == there.size(), "%s: every building of player %d stands there (%d, %d)" % [at, p + 1, b.models.size(), there.size()])
		for x in there: ok(b.models.has(x.uid) and is_same(b.models[x.uid].b, x), "%s: %s is player %d's" % [at, x.def.name, p + 1])

func still_view() -> void:   # the view where it is going
	for i in 3: s.view.camera.snap(); await frames(2)

func corners(b) -> Array:
	return [Vector2i(0, 0), Vector2i(b.gw - 1, 0), Vector2i(0, b.gh - 1), Vector2i(b.gw - 1, b.gh - 1)].map(func(c): return b.cell_screen(s.view.camera, c))

func seen(p: int) -> bool:
	var r := Rect2(Vector2.ZERO, root.get_visible_rect().size)
	return corners(s.boards[p]).all(func(q): return r.has_point(q))

func at_building(p: int, uid: int) -> Vector2: return s.boards[p].building_screen(s.view.camera, uid)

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
			await _uncovered(n)
	await _ground()
	await _pad()
	await _late()
	await _picked()
	await _reason()
	# alone the base stands where it always did, also after a team's battle, and there is nobody to visit
	ctl.net = null; ctl.me = 0
	s.start(Ctl.sample_setup(7), {"record": {}}); await frames()
	ok(s.boards == [s.board] and s.board.rotation.y == 0.0 and s.board.position == s.Board.world_pos() and not s.view.camera.row, "alone: one base, in its old place")
	await key(KEY_P)
	ok(ctl.at == -1 and not hud.names.visible and not s.view.camera.moved, "P does nothing in a battle of your own")
	for e in catch.errors: ok(false, e)
	print("co-op bases test: %s" % ("OK" if fails == 0 else "%d failures" % fails))
	quit(1 if fails else 0)

func _build(n: int, at: String) -> void:
	for me in [0, n - 1]:
		await room(n, me); await still_view()
		stands("%s, seat %d" % [at, me + 1])
		for p in n: ok(seen(p), "%s, seat %d: base %d is on the screen" % [at, me + 1, p + 1])
	var net: Room = ctl.net
	var me := n - 1
	var cam = s.view.camera
	hud.hide_banner()
	# side by side in the players' order, none in another
	for p in range(1, n): ok(s.boards[p].position.z - s.boards[p - 1].position.z > 9.8 and s.boards[p].position.x == s.boards[0].position.x, at + ": side by side")
	ok(s.boards[me] == s.board and hud.names.get_child_count() == n and hud.names.get_node("Base%d" % me).text == "You" and hud.names.get_node("Base0").text == "Evan", at + ": whose is whose")
	# every building says its level, on every base, and again once it has another
	for p in n:
		var B = s.boards[p]; var all: Array = ctl.st.sides[2 * p].placed
		ok(B._levels.size() == all.size() and all.all(func(b): return B._levels[b.uid].get_node("No").text == str(b.level)), "%s: the levels on base %d" % [at, p + 1])
		var sp: Sprite3D = B._levels[all[0].uid]; var tile: float = cam.unproject_position(sp.global_position + cam.global_basis.x * 1.1).distance_to(cam.unproject_position(sp.global_position))
		ok(sp.visible and sp.pixel_size * 64.0 * tile >= UI.px(21), "%s: big enough to read on base %d (%d px)" % [at, p + 1, sp.pixel_size * 64.0 * tile])
	var up = ctl.st.sides[0].placed[0]; var lv0: int = up.level
	up.level = 12; ctl.changed.emit(); await frames()
	ok(s.boards[0]._levels[up.uid].get_node("No").text == "12", at + ": a new level shows")
	up.level = lv0; ctl.changed.emit(); await frames()
	var was := Session.battle_hash(ctl.st)
	# theirs can be read, and no more
	for p in n - 1:
		var b = ctl.st.sides[2 * p].placed[0]
		s._picked_at = Vector2.INF
		await click(at_building(p, b.uid))
		ok(ctl.look == p and ctl.building(ctl.sel_uid) != null and ctl.building(ctl.sel_uid) in ctl.st.sides[2 * p].placed, at + ": a click on their building selects it")
		ctl.read(p, b.uid); await frames()
		ok(hud.details.is_visible_in_tree() and hud.details_head.text.contains(b.def.name), at + ": it can be read")
		ok(hud.whose.visible and shown(hud.whose, "Text").text == "%s's base" % ctl.coop_names[p], at + ": and says whose it is")
		apart([hud.whose, hud.map_panel, hud.partners, hud.tower_you, hud.mid_panel], at)
		ok(s.boards[p]._sel.get_child_count() > 0 and s.board._sel.get_child_count() == 0, at + ": its outline is on their base")
		ok(hud._cmds.filter(func(e): return e != null).all(func(e): return not str(e.btn.name) in ["Upgrade", "Sell", "PickUp", "PathA", "PathB", "Road"]), at + ": nothing to change it with")
	net.asked.clear()
	for k in [KEY_U, KEY_Z, KEY_C, KEY_DELETE, KEY_BACKSPACE, KEY_R, KEY_M]: await key(k)
	await act("tow_inspect")
	ok(not ctl.upgrade("A") and not ctl.choose_path("A") and not ctl.path_button("B") and not ctl.sell() and not ctl.pick_up() and not ctl.set_road(1), at + ": nor by key")
	ok(net.asked.is_empty() and Session.battle_hash(ctl.st) == was, at + ": nothing is asked of the room (%s)" % [net.asked])
	ok(ctl.looking(), at + ": it is still read")
	await key(KEY_ESCAPE)
	ok(not ctl.has_selection() and not hud.whose.visible and hud.dialog == null, at + ": Esc closes it")
	# your cards work from there
	ctl.read(0, ctl.st.sides[0].placed[0].uid); await key(KEY_1)
	ok(not ctl.looking() and ctl.sel_card == ctl.page_ids()[0], at + ": a card is in your hand at once")
	# placing: a click on a teammate's base or building is a slip, on yours it places
	var card: String = ctl.sel_card
	for p in n - 1:
		for q in [at_building(p, ctl.st.sides[2 * p].placed[0].uid), s.boards[p].cell_screen(cam, Vector2i(7, 7)), s.boards[p].cell_screen(cam, Vector2i(0, 7))]:
			await click(q)
			ok(ctl.sel_card == card and not ctl.looking() and net.asked.is_empty() and s.board.ghost_at.x == -99, at + ": a click on another base while placing does nothing")
	var spot := Vector2i(-1, -1)
	for c in 64: ctl.side().unlocked[Vector2i(c % 8, c / 8)] = true   # a commander's own base is full by now
	for id in ctl.page_ids():   # a building there is room for
		if ctl.sel_card != id: ctl.pick_card(id); await frames(2)
		for c in ctl.side().unlocked: if ctl.anchor_for(c.x, c.y).x > -99: spot = c
		if spot.x >= 0: break
	for k in ["mine", "tower"]: ok(s.board.tiles_on(cam).all(func(t): return not hud.box.tags[k].panel.get_global_rect().has_point(t)), at + ": the %s tag is off your tiles (%s)" % [k, hud.box.tags[k].panel.get_global_rect()])
	await click(s.board.cell_screen(cam, spot))
	ok(net.asked.size() == 1 and net.asked[0][0] == "place", at + ": on yours it places (%s, %s at %s, tag %s)" % [net.asked, spot, s.board.cell_screen(cam, spot), hud.box.tags.tower.panel.get_global_rect()])
	ctl.deselect(); net.asked.clear()
	# they go on building, and it shows at once
	var them = ctl.st.sides[0]
	var d = them.loadout.filter(func(x): return not Sim.usedUp(them, x))[0]
	them.gold = 9000.0
	if put(0, d):
		await frames(1)
		stands(at + ", they placed one")
		var nb = them.placed[-1]
		ok(s.boards[0]._drops.has(nb.uid) and s.board._drops.is_empty(), at + ": it lands on their base")
		ctl.apply_net(0, "upgrade", [nb.uid, null]); await frames(1)
		ok(s.boards[0].models[nb.uid].key.contains("|%d|" % nb.level), at + ": their upgrade shows")
		var x0: float = s.boards[0].models[nb.uid].node.position.x
		ctl.apply_net(0, "lift", [nb.uid]); await frames(1); stands(at + ", they picked it up")
		for c in them.unlocked:
			if (c.x != nb.x or c.y != nb.y) and Sim.canPlace(them, nb.def, c.x, c.y, 0): ctl.apply_net(0, "put", [nb.uid, c.x, c.y, 0]); break
		await frames(1); stands(at + ", they moved it")
		ctl.read(0, nb.uid); await frames(1)
		ok(ctl.apply_net(0, "sell", [nb.uid]), at + ": they sell it"); await frames(1)
		ok(not ctl.has_selection() and not hud.whose.visible, at + ": what they sold isn't read any more")
		stands(at + ", after a sale")
	var mine_lv: int = them.mine; ctl.apply_net(0, "upgradeMine", []); await frames(1)
	ok(s.boards[0]._mine.level == mine_lv + 1 and s.board._mine.level == ctl.side().mine, at + ": their gold mine too")
	# the view goes close and comes back
	await still_view()
	var from := [cam.pan, cam.zoom]
	for p in n - 1:
		await key(KEY_P); await still_view()
		ok(ctl.at == p and cam.zoom < from[1] + 0.001, at + ": P goes to the next (%d, %s, %s)" % [ctl.at, cam.zoom, from])
		ok(seen(p), at + ": all of it in view")
		var c: Vector2 = s.boards[p].cell_screen(cam, Vector2i(4, 4)); var vs := root.get_visible_rect().size
		ok(absf(c.x / vs.x - 0.5) < 0.12, at + ": in the middle")
		ok(not hud.box.tags.mine.panel.visible and hud.box.tags.tower.panel.visible, at + ": your mine's price isn't beside their base")
	await key(KEY_P); ok(hud.box.tags.mine.panel.visible, at + ": back with yours"); ok(ctl.at == -1 and [cam.pan, cam.zoom] == from, at + ": after the last one back to where it was")
	for way in ["Esc", "right", "button", "Home"]:
		await click(mid(row(0))); await still_view()
		ok(ctl.at == 0 and not ctl.has_selection(), at + ": their button goes there")
		match way:
			"Esc": await key(KEY_ESCAPE)
			"right": await click(root.get_visible_rect().size * Vector2(0.5, 0.6), MOUSE_BUTTON_RIGHT)
			"button": await click(mid(row(0)))
			"Home": await key(KEY_HOME)
		await still_view()
		ok(ctl.at == -1 and hud.dialog == null, at + ": back by " + way)
		ok(cam.pan.distance_to(from[0]) < 0.05 and absf(cam.zoom - from[1]) < 0.01, at + ": where it was, by %s (%s, %s)" % [way, [cam.pan, cam.zoom], from])
	await key(KEY_H); ok(ctl.at == me, at + ": H, yours"); await key(KEY_ESCAPE); ok(ctl.at == -1, at + ": and back")
	await key(KEY_P); await key(KEY_1); await still_view(); ok(ctl.at == -1 and ctl.sel_card != "" and seen(me), at + ": a card brings the view back to your base"); ctl.deselect()
	ok(net.asked.is_empty(), at + ": nothing of it is sent (%s)" % [net.asked])

func _fight(n: int, at: String) -> void:
	await room(n); await frames()
	ctl.apply_round([]); hud.hide_banner(); await frames()
	for p in n: ok(s.boards[p]._hops.size() == ctl.st.sides[2 * p].placed.filter(func(b): return b.def.kind == "spawner").size(), at + ": every base sends out its units")
	for i in 60: Sim.tick(ctl.st, Sim.C("dt"))
	ctl.paused = true   # the same moment before and after
	var cam = s.view.camera
	await still_view()
	stands(at)
	for p in n: ok(seen(p), at + ": base %d is on the screen in a fight too" % (p + 1))
	var was := Session.battle_hash(ctl.st)
	for p in n:
		var b = ctl.st.sides[2 * p].placed[0]
		await click(at_building(p, b.uid))
		ok(ctl.look == p and ctl.sel_uid != 0, at + ": a click on a building of player %d's reads it" % (p + 1))
		ok(hud.details.is_visible_in_tree() and hud.command("Upgrade") == null and hud.command("Sell") == null and hud.command("CloseUnit") != null, at + ": and no more")
		ok(hud.whose.visible == (p != 0), at + ": whose it is, unless it's yours")
		ok(not hud.whose.visible or not hud.whose.get_global_rect().intersects(hud.mid_panel.get_global_rect()), at + ": the name is clear of the console")
	ctl.next_unit(); await frames()
	ok(ctl.sel_uid == 0 and not ctl.looking() and hud.unit_card.is_visible_in_tree(), at + ": or a unit")
	await key(KEY_ESCAPE)
	ok(not ctl.has_selection() and hud.dialog == null and hud.damage.is_visible_in_tree(), at + ": Esc closes it")
	ctl.read(1, ctl.st.sides[2].placed[0].uid); ctl.select_tower(); await frames()
	ok(ctl.sel_tower and not ctl.looking(), at + ": your tower can be picked from there"); ctl.deselect()
	await key(KEY_P); ok(ctl.at == 1, at + ": P")
	await key(KEY_ESCAPE); ok(ctl.at == -1 and hud.dialog == null, at + ": and back")
	ok(Session.battle_hash(ctl.st) == was, at + ": the fight is as it was")
	# the round ends while you are there
	s.visit(1); ctl.read(1, ctl.st.sides[2].placed[0].uid); ctl.paused = false
	for i in 200:
		if ctl.st.phase != "combat": break
		ctl.advance(0.5)
	await frames(); await still_view()
	ok(ctl.st.phase == "build" and not ctl.looking() and ctl.at == -1 and cam.build_goal == 1.0 and range(n).all(seen), at + ": the next build phase shows every base again")
	ctl.apply_round([]); await frames()
	s.visit(1); await frames()
	ctl.quit_battle(); ctl.advance(0.0); await frames()
	ok(ctl.at == -1 and not hud.whose.visible and not hud.names.visible and cam.build_goal == 0.0, at + ": the end is seen on the lane")
	s.visit(1); ok(ctl.at == -1, at + ": nowhere to go after it")

# no list lies over a tile, with a round behind you and everything open that can be
func _uncovered(n: int) -> void:
	await room(n)
	ctl.apply_round([]); await frames()
	for i in 9000:
		if ctl.st.phase != "combat": break
		Sim.tick(ctl.st, Sim.C("dt"))
	ctl._check_phase()
	for open in [false, true, false]:
		if ctl.last_open != open: hud.box.toggle_last()
		await frames(3); await still_view(); await frames(3); await still_view()
		var at := "%s, %d players, the last round's list %s" % [root.size, n, "open" if open else "closed"]
		ok(hud.box.last_pop.visible == open and hud.scouting.is_visible_in_tree(), at + ": there")
		for l in [hud.bonuses, hud.partners, hud.scouting, hud.box.last_pop, hud.map_panel, hud.box.corner]:
			if not l.is_visible_in_tree(): continue
			for b in s.boards:
				for c in [Vector2i(0, 0), Vector2i(b.gw - 1, 0), Vector2i(0, b.gh - 1), Vector2i(b.gw - 1, b.gh - 1), Vector2i(0, b.gh / 2), Vector2i(b.gw - 1, b.gh / 2)]:
					ok(not l.get_global_rect().has_point(b.cell_screen(s.view.camera, c)), "%s: %s is off base %d's tiles (%s, %s)" % [at, l.name, b.place_of.x + 1, l.get_global_rect(), b.cell_screen(s.view.camera, c)])

# firm ground under every base, its mine and the walk round it, on every battlefield, split lanes too
func _ground() -> void:
	for n in [2, 3, 4]:
		await room(n)
		var f = s.view.field
		for strips in [0, 2, n]:
			ctl.st.strips = strips
			for g in 6:
				ctl.st.enemy.ground = g; ctl.st.enemy.seed = 100 + g * 7 + n
				s.view._lay(ctl.st)
				var r: Rect2 = s.Board.row_box(n)
				var x := r.position.x
				while x <= r.end.x:
					ok(f.brink(x - f.mid(), -1) > -r.position.y + 0.6 and f.brink(x - f.mid(), 1) > r.end.y + 0.6, "%d players, %d lanes, ground %d: rock under the bases at %.1f" % [n, strips, g, x])
					x += 1.0
		ctl.st.erase("strips")

# a controller: R3 goes round the team and takes the tile cursor along, the D-pad crosses from base to base, A reads, B closes and goes back
func _pad() -> void:
	var net: Room = await room(3)
	hud.pad_mode = true; hud.refresh(); await frames()
	for phase in ["building", "fighting"]:
		if phase == "fighting": ctl.apply_round([]); hud.hide_banner(); await frames(); ctl.paused = true
		var at: String = "controller, " + phase
		net.asked.clear()
		ok(hud.prompt_lbl.text.contains("R3"), at + ": the prompt names the button")
		await act("tow_partner")
		ok(ctl.at == 1 and s.on_board == s.boards[1] and s.boards[1]._glows[s.boards[1].cursor].visible, at + ": R3, and the cursor is on their base")
		ok(hud.prompt_lbl.text.contains("back") and hud.prompt_lbl.get_global_rect().size.x < root.size.x, at + ": the way back is in the prompts")
		var b = ctl.st.sides[2].placed[0]
		s.boards[1].set_cursor(Sim.tilesOf(b)[0])
		await act("ui_accept"); ok(ctl.look == 1 and ctl.sel_uid == b.uid, at + ": A reads a building")
		await act("ui_cancel"); ok(ctl.at == 1 and not ctl.looking(), at + ": B closes it")
		s.boards[1].set_cursor(Vector2i(7, 3))
		await act("ui_right"); ok(s.on_board == s.boards[2] and s.boards[2].cursor == Vector2i(0, 3) and s.boards[1].cursor.x < 0, at + ": on to the next base")
		await act("ui_left"); ok(s.on_board == s.boards[1] and s.boards[1].cursor == Vector2i(7, 3), at + ": and back")
		await act("ui_cancel"); ok(ctl.at == -1 and hud.dialog == null and s.on_board == s.board, at + ": B goes back")
		row(2).grab_focus(); await frames()
		await act("ui_accept"); ok(ctl.at == 2, at + ": A on a button or a face")
		await act("tow_partner"); ok(ctl.at == -1, at + ": R3 after the last one, back")
		ok(net.asked.is_empty(), at + ": and nothing was sent")
	ctl.paused = false; hud.pad_mode = false; hud.refresh(); await frames()

# what you did just before you went to read theirs comes through, and leaves what you read alone
func _late() -> void:
	await room(2)
	var mine = ctl.side(); var n: int = mine.placed.size()
	mine.head = {}
	for d in mine.loadout: mine.head[d.id] = 3   # it arrives with its path to pick
	ctl.read(1, ctl.st.sides[2].placed[0].uid); await frames()
	var uid: int = ctl.sel_uid
	for d in mine.loadout:
		if mine.placed.size() == n and not Sim.usedUp(mine, d): put(0, d)
	await frames()
	ok(mine.placed.size() == n + 1 and ctl.look == 1 and ctl.sel_uid == uid, "your own building, placed late, doesn't take the selection")
	# yours and theirs are numbered alike: selling yours leaves theirs selected
	ok(ctl.apply_net(0, "sell", [uid]) and ctl.sel_uid == uid and ctl.look == 1, "a late sale of yours leaves their building selected")
	await frames(); stands("after the sale")
	ctl.deselect()

# buildings picked up, yours and theirs (Evan, 2026-12-26: "the ability to pick up any tower and put it back in the inventory")
func _picked() -> void:
	await room(2)
	var theirs = ctl.st.sides[2]; var mine = ctl.side()
	var b = theirs.placed[0]
	ctl.read(1, b.uid); await frames()
	ok(ctl.apply_net(2, "lift", [b.uid]) and ctl.sel_uid == 0, "a building they pick up isn't read any more"); await frames()
	stands("they have picked one up")
	ok(ctl.apply_net(2, "put", [b.uid, b.x, b.y, b.rot]), "they put it down"); await frames()
	stands("they moved it")
	# yours comes up while you read theirs: it waits in your hand
	var up = mine.placed[0]
	ctl.read(1, b.uid)
	ok(ctl.apply_net(0, "lift", [up.uid]) and ctl.look == 1 and ctl.sel_card == "", "one of yours picked up late leaves what you read alone"); await frames()
	ctl.pick_card(up.def.id); await frames()
	ok(ctl.carried() == up and not ctl.looking(), "it is in your hand")
	ctl.deselect(); await frames(); stands("with yours still up")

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
