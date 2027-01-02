# Reading units in the build phase, headless, with real mouse, touch, key and controller events through the whole battle screen (Evan,
# 2026-12-23: "I want to be able to select and read units during build phase"): both sides' units, from several camera angles and
# zooms; a unit, a building and a card take each other's place; whatever is in front is taken first; placing and moving go on as
# before; Next unit brings a unit into view and the view comes back; the selection lives through the start and the end of a
# round; over a co-op partner's base nothing is sent. None of it changes the battle.
# Run: godot --headless --path . -s res://godot/battle_ui/tests/read_units_test.gd
extends "res://godot/battle_ui/tests/coop_bases_test.gd"

var cam

func _run() -> void:
	var catch := Catch.new(); OS.add_logger(catch)
	Ctl = load("res://godot/battle_ui/battle_controller.gd"); Sim = load("res://godot/sim/sim.gd"); Coop = load("res://godot/run/coop.gd")
	load("res://godot/sim/game_data.gd").ensure()
	s = load("res://godot/battle_ui/battle_screen.tscn").instantiate(); root.add_child(s)
	ctl = s.ctl; hud = s.hud; cam = s.view.camera
	for size in [Vector2i(1920, 1080), Vector2i(1280, 800)]:
		root.size = size
		await _solo("%s" % size)
	await _depth()
	await _stepping()
	await _pads()
	await _touches()
	await _rounds()
	await _coop()
	for e in catch.errors: ok(false, e)
	print("read units test: %s" % ("OK" if fails == 0 else "%d failures" % fails))
	quit(1 if fails else 0)

# a battle some seconds into its second round's build phase, with units of both sides on the lane
func battle(sd := 6) -> void:
	ctl.net = null; ctl.me = 0; ctl.coop_names = []
	s.start(Ctl.sample_setup(sd), {"record": {}}); await frames()
	ctl.side().gold = 20000.0
	for d in ctl.side().loadout: put(0, d)
	# the round ends early, while a few of both are left, whoever would have won it
	ctl.deselect(); ctl.start_round()
	while ctl.st.phase == "combat":
		ctl.advance(0.25)
		if ctl.st.t > 6.0 and ctl.st.units.size() <= 10 or alive(0).size() < 3 or alive(1).size() < 3: ctl.st.t = Sim.C("roundTime")
	await settle()
	ok(alive(0).size() > 0 and alive(1).size() > 0, "both sides have units on the lane (%d, %d)" % [alive(0).size(), alive(1).size()])

func fight() -> void:
	ctl.deselect(); ctl.start_round()
	for i in 200:
		if ctl.st.phase != "combat": break
		ctl.advance(0.5)
	await settle()

func settle() -> void:
	await frames(); hud.hide_banner(); s._frame_wait = -1.0; cam.reset_view(); cam.snap(); await frames()

func alive(side: int) -> Array:
	return ctl.st.units.filter(func(u): return not u.dead and u.side == side)

func at_unit(id: int) -> Vector2:
	return s.view.screen_pos(id)

# look at a unit; turned: from another side, where the camera can turn
func see(u, zoom := 0.6) -> void:
	var r = s.view.units.recs[u.id]
	cam.reset_view(); cam.zoom = zoom; cam.centre_on(Vector3(r.x, 0, r.z)); cam.snap(); await frames()

func reads(u, at: String) -> void:
	ok(ctl.sel_unit == u.id and ctl.sel_uid == 0 and ctl.sel_card == "", at + ": it is selected, and nothing else")
	ok(hud.unit_card.is_visible_in_tree() and hud.unit_title.text.contains(u.name), at + ": and read (%s)" % hud.unit_title.text)
	ok(s.view.units.selected == u.id, at + ": with its ring on the lane")

func none(at: String) -> void:
	ok(ctl.sel_unit < 0 and not hud.unit_card.is_visible_in_tree(), at + ": no unit is selected")

func _solo(size: String) -> void:
	await battle()
	ctl.deselect(); await frames()
	var was := Session.battle_hash(ctl.st)
	for side in 2:
		for zoom in [0.45, 0.7, 1.0]:
			var got := 0; var n := 0
			for u in alive(side):
				await see(u, zoom); ctl.deselect(); s._picked_at = Vector2.INF
				var p := at_unit(u.id)
				var there: Array = s._things_at(p)
				await click(p); n += 1
				ok(Vector2i(s.UNIT, u.id) in there and s._picked() == there[0], "%s: the click takes the one in front" % size)
				if ctl.sel_unit != u.id: continue
				got += 1; reads(u, "%s, side %d, zoom %.1f" % [size, side, zoom])
				ok(hud.unit_whose.text.contains("Ally" if side == 0 else "Enemy"), "%s: it says whose it is" % size)
			ok(got * 2 >= n, "%s, side %d: most units are not behind another (%d of %d)" % [size, side, got, n])
	# a unit, a building and a card take each other's place
	var u = alive(0)[0]; var b = ctl.side().placed[0]
	await see(u); await click(at_unit(u.id))
	var id: int = ctl.sel_unit
	ok(id >= 0 and hud.command("CloseUnit") != null, size + ": Close is on the card")
	ctl.select_building(b.uid); await frames()
	none(size + ", a building chosen"); ok(ctl.sel_uid == b.uid and hud.details.is_visible_in_tree(), size + ": the building is read")
	ctl.select_unit(id); await frames()
	ok(ctl.sel_uid == 0 and not hud.details.is_visible_in_tree() and hud.unit_card.is_visible_in_tree(), size + ": the unit is read instead")
	ctl.side().gold = 50000.0
	hud.command("CloseUnit").pressed.emit(); await frames(); none(size + ", Close")
	for how in ["escape", "right", "b", "ground"]:
		await see(u); ctl.select_unit(id); await frames()
		match how:
			"escape": await key(KEY_ESCAPE)
			"b": await key(KEY_B)
			"right": await click(at_unit(u.id), MOUSE_BUTTON_RIGHT)
			"ground":
				var g := _bare()
				ok(g != Vector2.INF, size + ": there is bare ground to press")
				await click(g)
		none("%s, %s" % [size, how]); ok(hud.dialog == null, "%s, %s: and no menu" % [size, how])
	# the tower's element pick, and the unit
	ctl.tower_side().towerEl = ""; ctl.tower_side().towerLvl = maxi(1, ctl.tower_side().towerLvl)
	ctl.select_unit(id); await key(KEY_T)
	ok(ctl.picking_element() and ctl.sel_unit < 0, size + ": the tower's pick takes its place")
	ctl.select_unit(id); await frames()
	ok(not ctl.picking_element() and hud.unit_card.is_visible_in_tree(), size + ": and it the pick's")
	ctl.deselect()
	ctl.tower_side().towerEl = ""; ctl.tower_side().towerLvl = 0
	# the light under the mouse
	await see(u); s._picked_at = Vector2.INF
	_mouse_to(at_unit(u.id)); await frames()
	ok(s.view.units.pointed == s._things_at(at_unit(u.id))[0].y, size + ": the unit under the mouse has a ring")
	_mouse_to(mid(hud.cmd_panel)); await frames()
	ok(s.view.units.pointed == -1, size + ": none while the mouse is over the HUD")

# a point of the lane with nothing near it
func _bare() -> Vector2:
	var fr: Rect2 = hud.free_rect().grow(-60)
	for y in range(int(fr.position.y), int(fr.end.y), 25):
		for x in range(int(fr.position.x) + 200, int(fr.end.x) - 250, 25):
			var p := Vector2(x, y)
			if s._things_at(p).is_empty() and s.board.cell_at(cam, p).x < 0: return p
	return Vector2.INF

func _mouse_to(p: Vector2) -> void:
	var m := InputEventMouseMotion.new(); m.position = root.get_final_transform() * p; m.global_position = m.position; m.relative = Vector2(9, 9)
	Input.parse_input_event(m); Input.flush_buffered_events()

# a unit in front of a building, and behind one
func _depth() -> void:
	await battle()
	var u = alive(0)[0]
	cam.reset_view(); cam.snap(); await frames()
	var flat := Vector3(cam.global_basis.z.x, 0, cam.global_basis.z.z).normalized()   # toward the camera
	var r = s.view.units.recs[u.id]
	s.set_process(false); s.view.set_process(false)   # it stays where it is put
	for front in [true, false]:
		var p := Vector2.INF; var by := 0
		for b in ctl.side().placed:
			for far in [1.4, 1.8, 2.2, 2.6, 3.0]:
				var at: Vector3 = s.board.models[b.uid].node.global_position + flat * (far if front else -far)
				var on: Vector3 = s.board.to_local(at) + Vector3(s.board.gw, 0, s.board.gh) / 2.0
				if ctl.side().cells.get(Vector2i(floori(on.x), floori(on.z))) == b.uid: continue   # inside it
				r.x = at.x; r.z = at.z
				for k in 20:   # a point where both are, and nothing else
					var q := cam.unproject_position(Vector3(at.x, s.view.units.top_of(r) * (0.05 + k * 0.045), at.z)) as Vector2
					var l: Array = s._things_at(q)
					if Vector2i(s.UNIT, u.id) in l and s.board.depth_at(cam, q, b.uid) < INF and l.size() == 2: p = q; by = b.uid; break
				if by: break
			if by: break
		ok(by != 0, "a point where a unit and a building are both seen (front %s)" % front)
		if by == 0: continue
		ctl.deselect(); s._picked_at = Vector2.INF
		var unit := Vector2i(s.UNIT, u.id); var stands := Vector2i(s.BUILDING, by)
		await click(p); ok(s._picked() == (unit if front else stands), "the one in front is taken (unit in front %s)" % front)
		await click(p); ok(s._picked() == (stands if front else unit), "again on the same spot: the one behind")
		await click(p); ok(s._picked() == (unit if front else stands), "and round again")
	s.set_process(true); s.view.set_process(true)
	# a card in hand: a click on the base places it though a unit stands in the way, and one on a unit off the base reads it
	ctl.deselect()
	var last = ctl.side().placed.back(); ctl.select_building(last.uid); ctl.sell(); await frames()
	cam.reset_view(); cam.snap(); await frames()
	ctl.side().gold = 50000.0; ctl.pick_card(last.def.id); await frames()
	var n: int = ctl.side().placed.size()
	var cell: Vector2i = ctl.ok_cells().keys()[0]
	var r2 = s.view.units.recs[u.id]
	s.view.set_process(false)
	var w: Vector3 = s.board.to_global(Vector3(cell.x + 0.5 - s.board.gw / 2.0, 0, cell.y + 0.5 - s.board.gh / 2.0))
	r2.x = w.x; r2.z = w.z
	await click(s.board.cell_screen(cam, cell))
	ok(ctl.side().placed.size() == n + 1 and ctl.sel_unit < 0, "a click on the base places, whoever stands there")
	s.view.set_process(true); await frames()
	var b = ctl.side().placed.back()
	ctl.select_building(b.uid); await key(KEY_M)
	ok(b.held, "a building in hand")
	await see(u); s._picked_at = Vector2.INF
	await click(at_unit(u.id))
	ok(ctl.sel_unit >= 0 and b.held and ctl.sel_card == "", "a unit can be read meanwhile, and the building waits")
	ctl.pick_card(b.def.id); await frames()
	ok(ctl.carried() == b and ctl.sel_unit < 0, "its card takes it up again")
	ctl.place_at(Vector2i(b.x, b.y)); await frames()
	ok(not b.held, "and it goes back where it was")

# X: through every unit, each brought into view; the view comes back
func _stepping() -> void:
	root.size = Vector2i(1920, 1080)
	await battle()
	ctl.deselect(); await frames()
	var home := [cam.pan, cam.zoom, cam.moved]
	var seen := {}
	var total: int = ctl.st.units.filter(func(u): return not u.dead).size()
	for i in total:
		await key(KEY_X); cam.snap()
		seen[ctl.sel_unit] = true
		ok(hud.free_rect().has_point(at_unit(ctl.sel_unit)), "X: unit %d of %d is in view" % [i + 1, total])
	ok(seen.size() == total, "X goes through all of them (%d of %d)" % [seen.size(), total])
	ok(cam.pan != home[0], "the view went to them")
	await key(KEY_ESCAPE)
	ok([cam.pan, cam.zoom, cam.moved] == home, "Escape brings the view back")
	await key(KEY_X); await key(KEY_1)
	if ctl.loadout_ids().size(): ok([cam.pan, cam.zoom, cam.moved] == home and ctl.sel_unit < 0, "so does a card")
	ctl.deselect()
	# moved by hand meanwhile: it stays
	while [cam.pan, cam.zoom, cam.moved] == home: await key(KEY_X)
	cam.pan.x += 2.0; var here: Vector3 = cam.pan
	await key(KEY_ESCAPE)
	ok(cam.pan == here, "a view you moved yourself stays")
	cam.reset_view(); await frames()
	await key(KEY_R); none("R")

func _pads() -> void:
	await battle()
	ctl.select_building(ctl.side().placed.back().uid); ctl.sell(); ctl.side().gold = 50000.0
	hud.pad_mode = true; hud.refresh(); await frames()
	ctl.deselect(); await frames()
	var home := [cam.pan, cam.zoom, cam.moved]
	ok(hud.prompt_lbl.text.contains("next unit"), "controller: the prompt names the button")
	ok(hud.prompt_lbl.get_global_rect().size.x < root.size.x, "and it fits")
	ok(hud.prompt_lbl.is_visible_in_tree() and not hud.prompt_lbl.get_theme_stylebox("normal") is StyleBoxEmpty, "on a dark plate: the battlefield under it can be as light as its words")
	ok(hud.prompt_lbl.text.ends_with("fight") and hud.prompt_lbl.text.contains("pick up"), "and says what the buttons say: %s" % hud.prompt_lbl.text)
	s._to_board(); s.board.set_cursor(Sim.tilesOf(ctl.side().placed[0])[0]); await frames()
	var tries := 0
	while tries < 60 and [cam.pan, cam.zoom, cam.moved] == home: await act("tow_alt"); tries += 1
	ok(ctl.sel_unit >= 0 and hud.unit_card.is_visible_in_tree() and not ctl.side().placed[0].held, "Y: the next unit, with the cursor over a building")
	ok([cam.pan, cam.zoom, cam.moved] != home, "and the view goes to one out of it")
	var id: int = ctl.sel_unit
	await act("ui_right")
	ok([cam.pan, cam.zoom, cam.moved] == home and ctl.sel_unit == id, "the D-pad brings the view back to the base, and the unit stays up")
	await act("ui_cancel"); none("B"); ok(hud.dialog == null, "B: no menu")
	await act("tow_alt"); await act("tow_tab_next")
	ok(ctl.sel_unit < 0 and ctl.sel_card != "" and [cam.pan, cam.zoom, cam.moved] == home, "RB: a card, back at the base")
	ok(hud.prompt_lbl.text.contains("turn"), "the prompt says Y turns it")
	var turned: int = ctl.rot; await act("tow_alt")
	ok(ctl.sel_unit < 0 and (ctl.rot != turned or Sim.turns(ctl.info_def()) == 1), "and it does")
	await act("ui_cancel")
	s.board.set_cursor(Sim.tilesOf(ctl.side().placed[0])[0]); var under = ctl.side().placed[0]; await act("tow_alt"); await act("tow_inspect")
	ok(under.held, "X picks up the building under the cursor")
	await act("ui_cancel")
	hud.pad_mode = false; hud.refresh(); await frames()

func _touches() -> void:
	await battle()
	var u = alive(1)[0]
	await see(u); ctl.deselect(); s._picked_at = Vector2.INF
	var p := at_unit(u.id)
	for down in [true, false]:
		var t := InputEventScreenTouch.new(); t.index = 0; t.position = p; t.pressed = down
		root.push_input(t, true)
	await frames()
	ok(ctl.sel_unit >= 0 and hud.unit_card.is_visible_in_tree(), "touch: a tap reads a unit")
	ctl.deselect(); _mouse_to(Vector2(900, 400)); _mouse_to(Vector2(940, 400)); await frames()

# the selection through the start and the end of a round, and the level it came out at
func _rounds() -> void:
	await battle()
	var u = null
	for x in alive(0): if x.src and not x.summon and Sim.byUid(ctl.side(), x.src) != null: u = x
	ok(u != null, "a unit with its building")
	if u == null: return
	ctl.select_unit(u.id); await frames()
	var b = Sim.byUid(ctl.side(), u.src)
	var chip := func(): return ctl.unit_info().chips[0].t
	var said: String = chip.call()
	ok(said.contains("Lv %d" % b.level), "its level is on its page (%s)" % said)
	ctl.side().gold = 50000.0; Sim.upgrade(ctl.st, 0, b.uid, "A")
	ok(chip.call() == said, "and stays what it came out at when its building goes up")
	ctl.start_round(); await frames()
	ok(ctl.st.phase == "combat" and ctl.sel_unit == u.id and hud.unit_card.is_visible_in_tree(), "it stays selected as the round starts")
	ok(chip.call() == said, "with the same level in the fight")
	var last := -1
	for i in 400:
		if ctl.st.phase != "combat": break
		if ctl.sel_unit < 0 or ctl._unit(ctl.sel_unit) == null:
			var l := alive(0)
			if l.size(): ctl.select_unit(l[-1].id)
		last = ctl.sel_unit
		ctl.advance(0.25)
	await frames()
	ok(ctl.st.phase == "build", "the next build phase")
	ok(ctl.sel_unit == last if ctl._unit(last) != null else ctl.sel_unit < 0, "and it still is as the round ends, if it lives")
	# a path that changes its card's numbers is on its page too, for the units that came out with it
	while b.level < 4 and Sim.byUid(ctl.side(), b.uid) != null:
		ctl.side().gold = 50000.0
		if not Sim.upgrade(ctl.st, 0, b.uid, "B"): break
	ok(b.level >= 4 and b.path == "B", "its building took a path (Lv %d, %s)" % [b.level, b.path])
	var was: Array = alive(0).filter(func(x): return x.src == b.uid and not x.summon).map(func(x): return x.id)
	ctl.start_round(); await frames(); ctl.advance(0.5)
	var words: String = b.def.paths.B.text
	for x in alive(0):
		if x.src != b.uid or x.summon or x.name != b.def.unit.name: continue
		ctl.select_unit(x.id)
		ok(ctl.unit_info().ability.contains(words) == not (x.id in was), "%s path's words only for units that came out with it" % ("the" if x.id in was else "with the"))
	for i in 400:
		if ctl.st.phase != "combat": break
		ctl.advance(0.25)
	ctl.deselect(); await frames()

# units can be read from anywhere, also with the view at a partner's base; nothing is sent
func _coop() -> void:
	var net: Room = await room(2)
	for i in 6:
		ctl.apply_round([]); hud.hide_banner(); await frames()
		for k in 200:
			if ctl.st.phase != "combat": break
			ctl.advance(0.5)
		await frames()
		if alive(0).size() and alive(1).size(): break
	for side in 2:   # a side that has nobody left on the lane gets a Knight, so there is one of each to read
		if alive(side).is_empty(): Sim.makeUnit(ctl.st, side, Sim.GD.DEF.h_frost.unit.duplicate(true), 50.0 + 20.0 * side, 0, "Humans", "Frost", false, 0.0)
	for k in 200:   # whoever still came as the round ended stands on the lane soon
		if s.view.units.recs.values().all(func(r): return r.come == null): break
		await process_frame
	ok(s.view.units.recs.values().all(func(r): return r.come == null), "co-op: everybody has arrived")
	await frames()
	hud.hide_banner(); net.asked.clear()
	var was := Session.battle_hash(ctl.st)
	for look in [-1, 1]:
		var at := "co-op, " + ("your base" if look < 0 else "a partner's")
		if look >= 0: s.visit(look); await frames()
		s._frame_wait = -1.0
		for side in 2:
			var u = alive(side)[0]
			await see(u); ctl.deselect(); s._picked_at = Vector2.INF
			await click(at_unit(u.id))
			ok(ctl.sel_unit >= 0 and hud.unit_card.is_visible_in_tree(), at + ": a unit is read")
			var by = ctl.st.units.filter(func(x): return x.id == ctl.sel_unit)[0]
			ok(ctl.unit_info().whose == ("Enemy" if by.side else "Yours" if by.owner == ctl.me else ctl.partner_name(by.owner >> 1)), at + ": and whose it is (%s)" % ctl.unit_info().whose)
		await key(KEY_ESCAPE); ok(ctl.sel_unit < 0 and hud.dialog == null, at + ": Esc closes it first")
		await key(KEY_X); ok(ctl.sel_unit >= 0, at + ": X, the next unit")
		ctl.deselect(); await act("tow_alt"); ok(ctl.sel_unit >= 0, at + ": Y, the next unit")
		if look >= 0:
			ctl.read(look, ctl.st.sides[2 * look].placed[0].uid); await frames()
			ok(ctl.sel_unit < 0 and ctl.sel_uid != 0, at + ": their building takes its place")
	ctl.select_unit(alive(0)[0].id); ctl.deselect(); await frames(); none("closed")
	ok(net.asked.is_empty(), "co-op: nothing was sent (%s)" % [net.asked])
	ok(Session.battle_hash(ctl.st) == was, "co-op: the battle is as it was")
