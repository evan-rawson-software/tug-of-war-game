# The build phase's box, hand and price tags (build_box.gd; Evan, 2026-12-24: "One box"): your cards stay while a building is
# selected and one click places the next; every action is on the screen once; in the usual view nothing covers your tiles; and in every
# window, text size and turn of the camera it all fits, nothing over anything else; a controller gets everywhere and back.
# Run: godot --headless --path . -s res://godot/battle_ui/tests/build_box_test.gd
extends "res://godot/tests/test.gd"

const Ctl := preload("res://godot/battle_ui/battle_controller.gd")
var scr
var ctl
var hud
var box

func frames(n := 3) -> void:
	for i in n: await process_frame

func click(p: Vector2) -> void:
	for down in [true, false]:
		var e := InputEventMouseButton.new(); e.button_index = MOUSE_BUTTON_LEFT; e.position = p; e.global_position = p; e.pressed = down
		Input.parse_input_event(e)
		await frames(1)
	await frames(2)

func pad(what: int) -> void:
	for down in [true, false]:
		var e := InputEventJoypadButton.new(); e.button_index = what; e.pressed = down
		Input.parse_input_event(e)
		await frames(1)
	await frames(2)

func open(opts := {}) -> void:
	var s := Ctl.sample_setup(7)
	s.playerIds = ["h_fire", "o_earth", "e_earth", "u_shadow", "d_fire", "e_light", "de_fire", "h_storm", "d_frost", "o_shadow"]; s.opts.player.head = {}; s.opts.player.rules = {}
	s.opts.merge(opts, true)
	scr.start(s, {"record": {}}); hud = scr.hud; box = hud.box
	ctl.side().gold = 50000.0; hud.hide_banner(); ctl.deselect()
	await frames()

func put(id: String):
	ctl.pick_card(id)
	var a: Array = ctl.ok_cells().keys().map(func(c): return ctl.anchor_for(c.x, c.y)).filter(func(x): return Sim.canPlace(ctl.side(), GD.DEF[id], x.x, x.y, 0))
	ctl.place_at(a[0]); ctl.deselect(); await frames()
	return ctl.side().placed.back()

func shown() -> Array: return hud._cmds.filter(func(e): return e != null and e.btn.is_visible_in_tree())
func cards() -> Array: return shown().filter(func(e): return e.at == "hand").map(func(e): return str(e.btn.name).trim_prefix("Card_"))

func run() -> bool:
	await process_frame
	root.size = Vector2i(1920, 1080)
	scr = load("res://godot/battle_ui/battle_screen.tscn").instantiate(); root.add_child(scr)
	await process_frame
	ctl = scr.ctl
	await _plays()
	await _numbers()
	await _pad()
	await _fits()
	return true

func _plays() -> void:
	await open()
	ok(cards().size() == int(load("res://godot/run/run.gd").DECK().size) and not hud.mid_panel.visible and not hud.cmd_panel.visible, "a full deck in the hand, and no box")
	var b = await put("h_fire")
	var c = await put("o_earth")
	await click(scr.board.building_screen(scr.view.camera, b.uid))
	ok(ctl.sel_uid != 0 and hud.mid_panel.visible and cards().size() == 8, "a building clicked: the box, and your cards stay")
	ctl.select_building(b.uid); await frames()
	var names: Array = shown().filter(func(e): return e.at == "box").map(func(e): return str(e.btn.name))
	ok(names == ["Upgrade", "PickUp", "Sell"], "its actions, always in this order (%s)" % [names])
	ok(box.gain.visible and box.gain_txt.text == ctl.next_level().replace("   ", "\n"), "with what the next level gives beside Upgrade")
	for e in shown(): ok(shown().filter(func(x): return x.btn.name == e.btn.name).size() == 1, "%s is on the screen once" % e.btn.name)
	await click(hud.command("Upgrade").get_global_rect().get_center()); ok(b.level == 2, "a click upgrades")
	# six Dwarves: this round's free upgrade, and six Automata's double spawn
	var cap := func(): await frames(); return str(shown().filter(func(e): return e.btn.name == "Upgrade")[0].cap)
	var s = ctl.side()
	ok(not ("Free" in await cap.call()), "an upgrade has a price")
	s.levels["Dwarves"] = 6; s.masterwork = true; ctl.select_building(c.uid)
	ok("Free" in await cap.call(), "a free upgrade says so")
	s.levels.erase("Dwarves"); s.masterwork = false
	var chips := func(x): ctl.select_building(x.uid); return ctl.info().chips.map(func(q): return str(q))
	ctl.st.round = int(Sim.C("overclockEvery")); s.levels["Automata"] = 6
	var best = Sim.overclocked(ctl.st, s)
	ok(str(chips.call(best)).contains("Spawns ×2") and not str(chips.call(c if best == b else b)).contains("Spawns ×"), "Overclock's round: the building that spawns twice says so")
	ctl.st.round = 1; s.levels.erase("Automata"); ctl.select_building(b.uid); await frames()
	# the next building without closing anything
	await click(hud.command("Card_e_earth").get_global_rect().get_center())
	ok(ctl.sel_card == "e_earth" and ctl.sel_uid == 0 and hud.command("CancelPlacing") != null and hud.command("Upgrade") == null, "one click on a card and it is in hand")
	await click(hud.command("CancelPlacing").get_global_rect().get_center()); ok(ctl.sel_card == "" and not hud.mid_panel.visible, "Cancel closes the box")
	# the ways to close it
	ctl.select_building(c.uid); await frames()
	await click(hud.command("Deselect").get_global_rect().get_center()); ok(ctl.sel_uid == 0 and not hud.mid_panel.visible, "so does its cross")
	ctl.select_building(c.uid); await frames()
	await click(Vector2(120, 330)); ok(ctl.sel_uid == 0, "and a click on the grass")
	# the mine and the tower
	await click(hud.command("GoldMine").get_global_rect().get_center()); ok(ctl.side().mine == 1 and box.tags.mine.lv.text == "Lv 1", "the gold mine is bought at the mine")
	await click(hud.command("TowerUpgrade").get_global_rect().get_center()); await frames()
	ok(ctl.tower_side().towerLvl == 1 and ctl.picking_element() and hud.command("TowerUpgrade").disabled, "the tower at the tower, and its elements come up in the box")
	ok(cards().size() == 8 and shown().filter(func(e): return e.at == "hand").all(func(e): return e.key == ""), "over the cards, whose number keys are the elements' meanwhile")
	hud.pick_box(0).pressed.emit(); await frames()
	# the two paths
	while not ctl.info().get("picking", false): ctl.select_building(b.uid); ctl.side().gold = 50000.0; ctl.upgrade()
	await frames()
	ok(hud.command("Upgrade") == null and box.path_row.is_visible_in_tree() and box.paths[1].host.is_ancestor_of(hud.command("PathB")), "two paths: each with its own button and no other")
	await click(hud.command("PathB").get_global_rect().get_center()); ok(b.path == "B" and not box.path_row.visible, "a click takes one")
	# a unit is read in the same box, with the cards up
	ctl.start_round(); ok(hud.cmd_panel.visible and not box.hand.visible and not box.tags.mine.panel.visible, "a fight has its own console")
	for i in 60: Sim.tick(ctl.st, Sim.C("dt"))
	hud.refresh(); await frames()
	ctl.st.phase = "build"; ctl.select_unit(ctl.st.units[0].id); await frames()
	ok(hud.unit_card.is_visible_in_tree() and cards().size() == 8 and hud.command("CloseUnit") != null, "a unit in the box, and the cards")
	# maxed, closed and too dear
	ctl.deselect(); ctl.side().gold = 0.0; hud.refresh(); await frames()
	ok(hud.command("GoldMine").disabled and hud.command("TowerUpgrade").disabled and not hud.command("StartRound").disabled, "without gold neither can be bought")

# every button can be reached from every other with the D-pad, and up from the box or the hand leads back to the board
# what the box promises is what the next level gives, whatever stands beside it (critic pass 23)
func _numbers() -> void:
	await open()
	for y in int(Sim.C("gridH")):
		for x in int(Sim.C("gridW")): ctl.side().unlocked[Vector2i(x, y)] = true
	var b = Sim.place(ctl.st, 0, "h_fire", 0, 0)
	ctl.select_building(b.uid); await frames()
	var strip_: Callable = func(t: String) -> String: return RegEx.create_from_string("\\[[^\\]]*\\]").sub(t, "", true)
	var up: Callable = func() -> int: return int(strip_.call(ctl.next_level()).get_slice("→", 1).strip_edges().get_slice(" ", 0))
	var now: Callable = func() -> int: return roundi(Sim.effectiveSpec(ctl.side(), b).hp * (Sim.effectiveSpec(ctl.side(), b).n if Sim.champions(ctl.side()).has(b) else 1.0))
	var said: int = up.call()
	ctl.upgrade(); await frames()
	ok(said == now.call(), "the next level's health: %d, %d" % [said, now.call()])
	ctl.side().loadout.append_array([GD.DEF.c_dais, GD.DEF.q_beggar, GD.DEF.q_parley, GD.DEF.q_lantern, GD.DEF.q_whirlpool, GD.DEF.t_earth])
	var dais = null
	for at in ctl.side().unlocked:
		if dais == null: dais = Sim.place(ctl.st, 0, "c_dais", at.x, at.y)
		if dais != null and not Sim.champions(ctl.side()).has(b): Sim.sell(ctl.st, 0, dais.uid); dais = null
	ok(dais != null and Sim.champions(ctl.side()).has(b), "a champion")
	said = up.call()
	ctl.upgrade(); await frames()
	ok(said == now.call(), "and a champion's, for the whole group: %d, %d" % [said, now.call()])
	ctl.select_building(dais.uid); await frames()
	ok("+0%" in ctl.next_level() and "+10%" in ctl.next_level(), "an aura's health too: " + strip_.call(ctl.next_level()))
	# an upgrade can turn something on or off for the whole base: Balanced Scales, and which building a Dais makes a champion
	var other = null
	for at in ctl.side().unlocked:
		if other == null: other = Sim.place(ctl.st, 0, "o_earth", at.x, at.y)
		if other != null and not Sim.has_same(Sim.auraTouch(ctl.side(), dais), other): Sim.sell(ctl.st, 0, other.uid); other = null
	b.level = 1; ctl.select_building(other.uid); await frames()
	ok(not Sim.champions(ctl.side()).has(other), "not the champion yet")
	said = up.call(); ctl.upgrade(); await frames()
	var big: Dictionary = Sim.effectiveSpec(ctl.side(), other)
	ok(Sim.champions(ctl.side()).has(other) and said == roundi(big.hp * big.n), "its upgrade makes it one: %d said, %d after" % [said, big.hp * big.n])
	other.def = other.def.merged({"trait": "shielded", "unit": other.def.unit.merged({"traits": other.def.unit.traits.merged({"shielded": 40})}, true)}, true)
	ok(hud._trait_line(other.def, other).contains(" %d shield" % roundi(40 * Sim.levelMult(other.level) * big.n)), "and its shield is all of theirs: " + hud._trait_line(other.def, other))
	var s = ctl.side()
	for x in s.placed.duplicate(): Sim.sell(ctl.st, 0, x.uid)
	s.rules["scales"] = 1
	for x in [["h_fire", 0], ["o_earth", 3], ["d_fire", 6]]:
		var set_ := false
		for at in s.unlocked:
			if not set_ and at.y >= x[1]: set_ = Sim.place(ctl.st, 0, x[0], at.x, at.y) != null
	ok(s.placed.size() == 3, "three buildings")
	b = s.placed[0]
	for even in [true, false]:   # from all alike to uneven, and back to all alike
		if not even: b = s.placed[1]; ctl.select_building(s.placed[2].uid); ctl.upgrade()
		ctl.select_building(b.uid); await frames()
		ok(Sim.evenLevels(s) == even, "levels %s" % [s.placed.map(func(x): return x.level)])
		said = up.call()
		ctl.upgrade(); await frames()
		var after := roundi(ctl._spec(s, b).hp)
		ok(said == after and Sim.evenLevels(s) != even, "Balanced Scales %s with the upgrade: %d said, %d after" % ["goes off" if even else "comes on", said, after])
	Sim.sell(ctl.st, 0, s.placed[2].uid)
	for lv in [2, 1]:   # a card's numbers: as if it stood there already
		for x in s.placed: x.level = lv
		var card: float = ctl.card_unit(GD.DEF.u_shadow).hp
		var u = null
		for at in s.unlocked:
			if u == null: u = Sim.place(ctl.st, 0, "u_shadow", at.x, at.y)
		ok(near(card, ctl._spec(s, u).hp), "placed at Lv 1 beside Lv %d: %s said, %s after" % [lv, card, ctl._spec(s, u).hp])
		Sim.sell(ctl.st, 0, u.uid)
	s.rules.erase("scales")
	for id in ["q_beggar", "q_parley", "q_lantern", "q_whirlpool"]:
		var q = null
		for at in ctl.side().unlocked:
			if q == null: q = Sim.place(ctl.st, 0, id, at.x, at.y)
		ok(q != null and not ctl.lonely_aura(q), id + " works on the whole base, wherever it stands")
	# the tip of a bonus says what it does with them there: Vigil and The Whirlpool's wave
	s.uniq = {"q_lantern": s.placed.filter(func(x): return Sim.base_id(x.def) == "q_lantern")[0]}
	var deathless: String = ctl.bonus_info(s, "Undead")[1]
	ok(deathless.contains("revive as themselves at 75% health") and not deathless.contains("Skeleton"), "Reanimation with Widow's Lantern: " + deathless)
	s.uniq.q_lantern.path = "A"; ok(ctl.bonus_info(s, "Undead")[2].contains("at full health"), "and with Bright flame"); s.uniq.q_lantern.path = null
	var pool = s.placed.filter(func(x): return Sim.base_id(x.def) == "q_whirlpool")[0]
	s.uniq = {"q_whirlpool": pool}; s.counts["Tidefolk"] = 2; s.levels["Tidefolk"] = 2
	var wave: Callable = func() -> String: return strip_.call(ctl.bonus_lines(s).filter(func(x): return x.tag == "Tidefolk")[0].tip)
	ok(wave.call().contains("every 2s") and not wave.call().contains("every 5s") and wave.call().contains("every enemy for 4%"), "Rising Tide with The Whirlpool: " + wave.call())
	pool.path = "B"; pool.level = 4; ctl.select_building(pool.uid)
	ok(wave.call().contains("for 8%") and ctl.info().ability.contains("for 8%") and not ctl.info().ability.contains("4%"), "and with Riptide, in its own line too: " + ctl.info().ability)
	b.both = true; b.level = 4; b.path = null
	ok(b.def.paths.A.name in ctl.path_names(b) and b.def.paths.B.name in ctl.path_names(b), "both paths in the report with Master's Blueprint")

func _pad() -> void:
	await open()
	var b = await put("h_fire")
	hud.pad_mode = true; ctl.select_building(b.uid); hud.refresh(); await frames(4)
	var all: Array = shown().filter(func(e): return not e.btn.disabled).map(func(e): return e.btn)
	for from in all:
		var seen := {from: true}; var todo := [from]
		while todo.size():
			var x: Control = todo.pop_back()
			for side in [SIDE_LEFT, SIDE_TOP, SIDE_RIGHT, SIDE_BOTTOM]:
				var y: Control = x.find_valid_focus_neighbor(side)
				if y != null and not seen.has(y): seen[y] = true; todo.append(y)
		for to in all: ok(seen.has(to), "controller: from %s to %s" % [from.name, to.name])
	hud.command("Upgrade").grab_focus()
	await pad(JOY_BUTTON_DPAD_RIGHT); ok(root.gui_get_focus_owner() == hud.command("PickUp"), "right of Upgrade: Pick up")
	await pad(JOY_BUTTON_DPAD_DOWN); ok(root.gui_get_focus_owner() != null and str(root.gui_get_focus_owner().name).begins_with("Card_"), "down: a card (%s)" % root.gui_get_focus_owner())
	await pad(JOY_BUTTON_DPAD_UP); ok(root.gui_get_focus_owner() == hud.command("Upgrade"), "up from a card: the box")
	await pad(JOY_BUTTON_DPAD_UP)
	ok(root.gui_get_focus_owner() == null and scr.board.cursor.x >= 0, "up from the box: back on the board")
	ctl.deselect(); await frames()
	hud.command("Card_u_shadow").grab_focus(); await pad(JOY_BUTTON_DPAD_UP)
	ok(root.gui_get_focus_owner() == null and scr.board.cursor.x >= 0, "and from the hand")
	hud.command("Card_u_shadow").grab_focus()
	for i in 10: if str(root.gui_get_focus_owner().name).begins_with("Card_"): await pad(JOY_BUTTON_DPAD_RIGHT)
	ok(root.gui_get_focus_owner() == hud.command("StartRound"), "right along the hand: Fight")
	await pad(JOY_BUTTON_DPAD_UP); ok(root.gui_get_focus_owner() == hud.command("TowerUpgrade"), "up from Fight: the tower")
	hud.command("Card_o_earth").grab_focus(); await pad(JOY_BUTTON_DPAD_LEFT); ok(root.gui_get_focus_owner() == hud.command("GoldMine"), "left along the hand: the gold mine")
	hud.pad_mode = false; hud.refresh()

# nothing over anything else, in the hand, the box, the tags, the corners and the lists
func _fits() -> void:
	for win in [[Vector2i(1920, 1080), [1.0, 1.3]], [Vector2i(1280, 800), [1.15]], [Vector2i(1280, 720), [1.3]], [Vector2i(2560, 1080), [1.3]]]:
		var px: Vector2i = win[0]
		for tx in win[1]:
			root.size = px; scr.set_access({"text": tx}); await frames(); hud = scr.hud; box = hud.box
			for twist in [[], ["riven"], ["last"], ["veins", "restless"]]:   # the last: round 2, with the last round's damage open
				var at := "%s, text %s%s" % [px, tx, ", split lane" if "riven" in twist else ", two twists" if "veins" in twist else (", last round open" if twist.size() else "")]
				await open({"twists": twist.filter(func(t): return t != "last")}); await frames(4)
				Ctl.last_open = "last" in twist
				if Ctl.last_open:
					ctl.st.round = 2; ctl.fought = [[], []]
					for i in 2:
						for id in ["o_earth", "e_light", "u_shadow", "d_fire"]:
							var f = Sim.Building.new(); f.uid = 900 + ctl.fought[i].size(); f.def = GD.DEF[id]; f.dmgDone = 300.0; ctl.fought[i].append(f)
					hud.refresh(true); await frames(4); ok(box.last_pop.visible, at)
				_apart(at + ", nothing selected", true)
				var b = await put("h_fire")
				for w in ["selected", "path", "tower", "card", "picked"]:
					match w:
						"selected": ctl.select_building(b.uid)
						"path": while not ctl.info().get("picking", false): ctl.side().gold = 50000.0; ctl.upgrade()
						"tower": ctl.deselect(); if ctl.tower_side().towerEl == "": ctl.upgrade_tower()
						"card": ctl.pick_card("o_earth")
						"picked": ctl.deselect(); ctl.select_building(b.uid); ctl.pick_up()
					await frames(4)
					_apart("%s, %s" % [at, w], true)
				ctl.deselect(); await frames()
	Ctl.last_open = true
	root.size = Vector2i(1920, 1080); scr.set_access({}); await frames()
	await open(); ctl.select_building((await put("h_fire")).uid)
	for turn in range(0, 8):
		for zoom in [1.0, 0.5, 0.3]:
			scr.view.camera.turn = turn * PI / 4; scr.view.camera.zoom = zoom; scr.view.camera.snap(); await frames(2)
			_apart("turned %d, zoom %s" % [turn * 45, zoom], false)
	scr.view.camera.reset_view(); scr.view.camera.snap()

func _apart(at: String, usual: bool) -> void:
	var vs := Rect2(Vector2.ZERO, hud.root.size)
	var parts := {"the box": hud.mid_panel, "the map": hud.map_panel, "the mine's tag": box.tags.mine.panel, "the tower's tag": box.tags.tower.panel, "the hand": box.hand, "Fight": box.corner, "Last round": hud.command("LastRound") if hud.command("LastRound") != null else box.over_map, "last round's list": box.last_pop,
		"gold": hud.gold_panel, "the scouting": hud.scouting, "the bonuses": hud.bonuses, "Menu": hud.quit_btn, "your tower": hud.tower_you, "their tower": hud.tower_foe}
	var on: Array = parts.keys().filter(func(k): return parts[k].is_visible_in_tree() and parts[k].size.x > 3)
	for i in on.size():
		var r: Rect2 = parts[on[i]].get_global_rect()
		if not on[i] in ["their tower", "gold"]: ok(vs.grow(1).encloses(r), "%s: %s is on the screen (%s)" % [at, on[i], r])
		for j in i:
			if ["box", "tag", "hand", "round"].any(func(w): return w in on[i] + on[j]):
				ok(not r.grow(-2).intersects(parts[on[j]].get_global_rect()), "%s: %s is clear of %s (%s, %s)" % [at, on[i], on[j], r, parts[on[j]].get_global_rect()])
	for e in shown():
		var b: Button = e.btn; var r := b.get_global_rect()
		ok(vs.encloses(r), "%s: %s is on the screen" % [at, b.name])
		for k in ["Cap", "Name"]:
			var c: Control = b.get_node(k)
			if c.visible and c.text != "": ok(r.grow(3).encloses(Rect2(c.global_position, c.get_combined_minimum_size() if k == "Name" else Vector2(c.get_content_width(), 0))), "%s: %s's words are in it (%s in %s)" % [at, b.name, c.get_global_rect(), r])
	if hud.mid_panel.visible and hud.details.is_visible_in_tree(): ok(hud.details.get_combined_minimum_size().y <= hud.details.size.y + 1.0, at + ": the page fits the box")
	_at_mine(at, usual)
	if not usual: return
	for t in scr.board.tiles_on(scr.view.camera):
		for k in ["the box", "the mine's tag", "the tower's tag"]:
			if k in on: ok(not parts[k].get_global_rect().has_point(t), "%s: %s is off your tiles (%s)" % [at, k, t])

# the gold mine's tag touches the mine and leaves it in view (Evan, 2026-12-26: "Move the gold mine level menu closer to the gold mine")
func _at_mine(at: String, usual: bool) -> void:
	var shape: PackedVector2Array = scr.board.mine_outline(scr.view.camera)
	if shape.is_empty(): return
	var seen := Rect2(shape[0], Vector2.ZERO)
	for v in shape: seen = seen.expand(v)
	if not usual and not Rect2(Vector2.ZERO, hud.root.size).grow(-60).encloses(seen): return   # partly out of view: as near as the screen has room
	var r: Rect2 = box.tags.mine.panel.get_rect()
	var ring := PackedVector2Array([r.position, Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y)])
	var near := INF; var over := 0.0
	for i in shape.size(): for j in 4:
		var c := Geometry2D.get_closest_points_between_segments(shape[i], shape[(i + 1) % shape.size()], ring[j], ring[(j + 1) % 4]); near = minf(near, c[0].distance_to(c[1]))
	for q in Geometry2D.intersect_polygons(shape, ring):
		for i in q.size(): over += q[i].cross(q[(i + 1) % q.size()]) / 2.0
	ok(near <= 10.0, "%s: the mine's tag touches the mine (%d px off, %s, mine %s)" % [at, near, r, seen])
	ok(absf(over) < seen.get_area() * 0.12, "%s: and leaves it in view (%d px2 of %d)" % [at, absf(over), seen.get_area()])
