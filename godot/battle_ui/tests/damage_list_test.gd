# A fight at a glance (godot/battle_ui/damage_list.gd), headless: in a fight it fills the console's middle while no unit is selected.
# The army bar is the life left on the lane; under it each side's top three units with this round's damage; copies share a row; a
# cross once its units are gone; rows change places at most once a second; while building, Last round opens the same list of the round
# before; in co-op everyone's units and the whole team's life (player_colors_test.gd has more); nothing sticks out at any size.
# Run: godot --headless --path . -s res://godot/battle_ui/tests/damage_list_test.gd   (-- --speed: only what it costs in a big fight)
extends SceneTree

class Catch extends Logger:
	var n := 0
	func _log_error(_f: String, _file: String, _line: int, _code: String, _why: String, _notify: bool, type: int, _bt: Array[ScriptBacktrace]) -> void:
		if type == ERROR_TYPE_SCRIPT: n += 1

var catch := Catch.new()
var fails := 0
var Ctl; var Sim; var GD; var UI; var List
var scr; var ctl; var hud; var list

func _init() -> void:
	OS.add_logger(catch)
	_run.call_deferred()
func ok(c: bool, what: String) -> void:
	if not c: fails += 1; print("FAIL ", what)
func frames(n := 3) -> void:
	for i in n: await process_frame
func press(k: int) -> void:
	for down in [true, false]:
		var e := InputEventKey.new(); e.keycode = k; e.physical_keycode = k; e.pressed = down
		Input.parse_input_event(e)
	await frames(2)
func pad(b: int) -> void:
	for down in [true, false]:
		var e := InputEventJoypadButton.new(); e.button_index = b; e.pressed = down
		Input.parse_input_event(e)
		await frames(1)
	await frames(2)

func put(i: int, ids: Array, level := 2) -> void:
	var s = ctl.st.sides[i]
	for at in GD.START_CELLS + GD.UNLOCK_ORDER: s.unlocked[at] = true
	s.gold = 1e6
	var base := []
	for id in ids:
		for at in GD.START_CELLS + GD.UNLOCK_ORDER:
			if Sim.canPlace(s, GD.DEF[id], at.x, at.y): base.append([id, at.x, at.y, 0, level, 0]); Sim.setBase(ctl.st, i, {"b": base}); break
	s.gold = 0.0

# mine and theirs on an empty lane, the round started
func fight(mine: Array, theirs: Array, round := 3) -> void:
	put(0, mine); put(1, theirs)
	ctl.st.round = round
	ctl.speed = 1
	ctl.start_round(); hud.hide_banner()
	await frames()

func names(i: int) -> Array: return list.rows[i].map(func(r): return r.name)
func row(i: int, n: String) -> Dictionary:
	for r in list.rows[i]: if r.name == n: return r
	return {}
func again() -> void:
	list._sorted = -list.SORT_EVERY
	hud._damage_refresh()

func inside(what: String) -> void:
	for h in list._hits.filter(func(x): return x.visible):
		ok(Rect2(Vector2.ZERO, list.size).grow(1.0).encloses(Rect2(h.position, h.size)), "%s: a row sticks out of the list (%s in %s)" % [what, h.get_rect(), list.size])
	ok(hud.mid_panel.get_global_rect().encloses(list.get_global_rect()), what + ": the list sticks out of the console")
	ok(hud.mid_panel.global_position.y >= hud.map_panel.global_position.y - 1.0, what + ": no higher than the map beside it (%s, %s)" % [hud.mid_panel.get_global_rect(), hud.map_panel.get_global_rect()])

func _run() -> void:
	Ctl = load("res://godot/battle_ui/battle_controller.gd"); Sim = load("res://godot/sim/sim.gd"); GD = load("res://godot/sim/game_data.gd"); GD.ensure()
	UI = load("res://godot/battle_ui/ui_skin.gd"); List = load("res://godot/battle_ui/damage_list.gd")
	root.size = Vector2i(1920, 1080)
	scr = load("res://godot/battle_ui/battle_screen.tscn").instantiate(); root.add_child(scr)
	scr.start(Ctl.sample_setup(7), {"record": {}}); await frames()
	ctl = scr.ctl; hud = scr.hud; list = hud.damage
	scr.set_process(false)   # the test moves the time
	if "--speed" in OS.get_cmdline_user_args(): await speed(); quit(0); return
	await rows()
	await bar()
	await buttons()
	await last_round()
	await last_sizes()
	await sizes()
	await coop()
	ok(catch.n == 0, "%d script errors" % catch.n)
	print("damage list test: ", "OK" if fails == 0 else "%d failures" % fails)
	quit(1 if fails else 0)

func rows() -> void:
	ok(not list.is_visible_in_tree(), "nothing of it while building with nothing selected")
	await fight(["h_fire", "h_fire", "o_earth", "e_earth"], ["o_storm", "e_earth", "u_earth"])
	ok(list.is_visible_in_tree() and not hud.portrait.visible, "in a fight with no unit selected it fills the console's middle")
	var ember: String = GD.DEF.h_fire.unit.name; var grunt: String = GD.DEF.o_earth.unit.name; var wyvern: String = GD.DEF.o_storm.unit.name
	ok(names(0).count(ember) == 1 and row(0, ember).n == 2, "copies of a building share a row, by its unit's name (%s)" % str(names(0)))
	ok(names(0).size() == 2 and names(1).size() == 2 and wyvern in names(1), "no row for an aura on either side (%s, %s)" % [names(0), names(1)])
	ok(list.title() == "Damage this round", "a title says what is counted")
	# an enemy building that has sent nobody isn't there
	var gone = Sim.Building.new(); gone.uid = 990; gone.def = GD.DEF.d_frost; ctl.st.sides[1].placed.append(gone)
	again(); ok(not GD.DEF.d_frost.unit.name in names(1), "an enemy building whose units you haven't met stays hidden")
	ctl.st.sides[1].placed.erase(gone)
	# the numbers are the sum of its copies', this round only
	var mine: Array = ctl.side().placed
	for b in mine: b.dmgDone += 1000.0; b.was = b.counts()
	mine[0].dmgDone += 300.0; mine[1].dmgDone += 200.0; mine[2].dmgDone += 700.0
	again()
	ok(is_equal_approx(row(0, ember).dmg, 500.0) and row(0, ember).all[0] >= 2500.0, "a row counts this round, its tip the whole battle (%s)" % str(row(0, ember)))
	ok(names(0)[0] == grunt and names(0)[1] == ember, "the most first")
	# they change places at most once a second
	mine[0].dmgDone += 900.0
	hud._damage_refresh(); ok(names(0)[0] == grunt and is_equal_approx(row(0, ember).dmg, 1400.0), "the number moves at once, the row not yet")
	again(); ok(names(0)[0] == ember, "a second later it has moved up")
	ctl.st.sides[0].towerCount.dmgDone += 50.0; again(); ok(names(0).size() == 2, "the tower's shots stay out: the report has them")
	# a cross when none of its units is left
	ok(not row(0, grunt).gone, "units on the lane: a bright face")
	for u in ctl.st.units: if u.src == mine[2].uid and u.owner == 0: u.dead = true
	again(); ok(row(0, grunt).gone and not row(0, ember).gone, "a cross with its last unit")
	# a building sold keeps its row while its units do something, and a bonus that strikes by itself has one
	var sold = mine.pop_front(); var its: Dictionary = sold.def
	sold.def = its.merged({"id": its.id + "_2"}, true); ctl.side().sold.append(sold); again()   # another copy, as a deck has them
	ok(row(0, ember).get("n", 0) == 2 and is_equal_approx(row(0, ember).dmg, 1400.0), "a sold building's units still count (%s)" % str(names(0)))
	ctl.side().sold.erase(sold); sold.def = its; mine.push_front(sold); again()
	var before: int = row(0, ember).n
	var again_b = Sim.Building.new(); again_b.def = mine[0].def; again_b.dmgDone = 300.0; ctl.side().sold.append(again_b); again()
	ok(row(0, ember).n == before, "sold and placed again, it is one copy still (%d, %d)" % [before, row(0, ember).n])
	ctl.side().sold.erase(again_b)
	ctl.side().tagCount.Tidefolk.dmgDone += 9000.0; again(); ok(names(0)[0] == "Rising Tide" and list.rows[0][0].icon != null, "Rising Tide's own damage has a row (%s)" % str(names(0)))
	ctl.side().tagCount.Tidefolk.dmgDone = 0.0
	# three a side, the best of them
	for id in ["u_earth", "h_earth"]:
		var b = Sim.Building.new(); b.uid = 700 + ctl.side().placed.size(); b.def = GD.DEF[id]; b.dmgDone = 5000.0 if id == "u_earth" else 1.0; ctl.side().placed.append(b)
	again(); ok(names(0) == [GD.DEF.u_earth.unit.name, ember, grunt], "the top three, no more (%s)" % str(names(0)))
	# the last boss
	ctl.st.sides[1].champCount.dmgDone += 8000.0
	var lord = Sim.summon(ctl.st, 1, "skeleton", 60.0); lord.lord = true; ctl.st["lord"] = lord
	again(); ok(names(1)[0] == lord.name and not list.rows[1][0].gone, "the last boss has a row of his own")
	lord.dead = true; again(); ok(list.rows[1][0].gone, "and a cross once he is dead"); ctl.st.erase("lord")
	# a unit selected takes the middle, and gives it back
	ctl.select_unit(ctl.st.units.filter(func(u): return not u.dead)[0].id); hud.refresh(true); ok(not list.is_visible_in_tree() and hud.unit_card.visible, "a selected unit takes its place")
	ctl.select_unit(-1); hud.refresh(true); await frames(); ok(list.is_visible_in_tree() and not hud.unit_card.visible, "and gives it back")

func fresh() -> void:
	scr.start(Ctl.sample_setup(7), {"record": {}}); await frames(); list = hud.damage

# the bar: the life left on the lane
func bar() -> void:
	await fresh(); await fight(["h_fire"], ["o_earth"])
	var life := func(i: int) -> float: return ctl.st.units.filter(func(u): return u.side == i and not u.dead).reduce(func(t, u): return t + u.hp, 0.0)
	again(); ok(list.army[0] > 0 and is_equal_approx(list.army[0], life.call(0)) and is_equal_approx(list.army[1], life.call(1)), "the life of the units on the lane, each side's (%s)" % str(list.army))
	for u in ctl.st.units: u.hp = 90.0 if u.side == 0 else 10.0; u.dead = false
	for i in 2:
		var us: Array = ctl.st.units.filter(func(u): return u.side == i)
		for k in us.size(): us[k].dead = k > 0
	again(); ok(list.army == [90.0, 10.0] and is_equal_approx(list.share(), 0.9), "nine tenths of it yours: nine tenths blue (%s)" % str(list.army))
	for u in ctl.st.units: if u.side == 1: u.dead = true
	again(); ok(is_equal_approx(list.share(), 1.0), "their last one dead: all blue")
	for u in ctl.st.units: u.dead = true
	again(); ok(is_equal_approx(list.share(), 0.5), "nobody left: even")
	for i in 60: list._process(0.1)
	ok(is_equal_approx(list._share, 0.5), "the bar slides there")

func buttons() -> void:
	await fresh(); await fight(["h_fire", "h_fire", "o_earth", "e_earth"], ["o_storm", "e_earth", "u_earth"])
	ctl.side().placed[0].dmgDone += 500.0; ctl.side().placed[1].taken += 640.0; again()
	# pointing at a row says its name, its building and what it did in the battle
	var h: Control = list._hits[0]
	h.mouse_entered.emit(); ok(hud.tip.visible and hud.tip_txt.text.contains(list.rows[0][0].name) and hud.tip_txt.text.contains(GD.DEF.h_fire.name + " ×2") and hud.tip_txt.text.contains("Whole battle") and hud.tip_txt.text.contains("640"), "pointing at a row names it, with the damage it took")
	h.mouse_exited.emit(); ok(not hud.tip.visible, "and the tip goes with the mouse")
	# the controller: the stick reaches the rows; Y (your tower's target) and V change nothing here
	hud.pad_mode = true; hud.refresh(true); await frames()
	ok(hud.prompt_lbl.text.contains("[b]Y[/b] tower target"), "the prompt line has Y for the tower's target")
	var was: Array = names(0); await pad(JOY_BUTTON_Y); await press(KEY_V); ok(names(0) == was and list.title() == "Damage this round", "and nothing changes"); ctl.deselect()
	list._hits[0].grab_focus(); await frames(1)
	ok(hud.tip.visible and list._over == list._hits[0], "a focused row shows its tip")
	await pad(JOY_BUTTON_DPAD_DOWN); ok(root.gui_get_focus_owner() == list._hits[1], "down is the next row (%s)" % root.gui_get_focus_owner())
	var seen := {}
	for i in 12:
		await pad(JOY_BUTTON_DPAD_RIGHT)
		seen[root.gui_get_focus_owner()] = true
	ok(seen.keys().any(func(c): return c in list._hits and c.get_meta("row") in list.rows[1]), "right comes to the enemy's rows")
	ok(seen.keys().any(func(c): return hud.cmd_panel.is_ancestor_of(c)), "and on to the command card")
	hud.pad_mode = false; root.gui_release_focus(); hud.refresh(true); await frames()

# the last round's damage, both sides, is open by itself until its button or key closes it
func last_round() -> void:
	await fresh()
	ok(hud.command("LastRound") == null, "round 1: no last round to look back at")
	await press(KEY_N); ok(ctl.last_open and not hud.box.last_pop.visible, "no list either, and its key does nothing yet")
	await fight(["h_fire", "h_fire", "o_earth", "e_earth"], ["o_storm", "e_earth", "u_earth"])
	ok(hud.command("LastRound") == null and not hud.box.last_pop.visible, "none in a fight: that has its own list")
	var mine: Array = ctl.side().placed.duplicate()
	while ctl.st.phase == "combat": ctl.advance(0.5)
	list = hud.box.last_list
	for k in mine.size(): mine[k].dmgDone = mine[k].was[0] + mine[k].over + 100.0 * (k + 1)
	ctl.st.sides[1].towerCount.dmgDone += 77.0
	var hidden = Sim.Building.new(); hidden.uid = 990; hidden.def = GD.DEF.d_frost; ctl.st.sides[1].placed.append(hidden); ctl.fought[1].append(hidden)
	ctl.deselect(); hud.refresh(true); await frames()
	ok(ctl.is_build() and hud.command("LastRound") != null and list.is_visible_in_tree() and list.last and list.title() == "Damage last round" and not hud.mid_panel.visible, "building again: the list is open by itself, with nothing selected")
	ok(root.gui_get_focus_owner() == null, "and takes no focus")
	hud.command("LastRound").pressed.emit(); await frames(); ok(not list.is_visible_in_tree(), "its button closes it")
	hud.command("LastRound").pressed.emit(); await frames(); ok(list.is_visible_in_tree(), "and opens it")
	var ember: String = GD.DEF.h_fire.unit.name
	ok(row(0, ember).get("n", 0) == 2 and is_equal_approx(row(0, ember).dmg, 300.0), "your units with the last round's damage, copies on one row (%s)" % str(row(0, ember)))
	ok(row(0, GD.DEF.e_earth.name).get("plus", false), "your auras with what they added (%s)" % str(names(0)))
	ok(GD.DEF.o_storm.unit.name in names(1) and "Enemy tower" in names(1), "and theirs, with their tower (%s)" % str(names(1)))
	ok(not GD.DEF.d_frost.unit.name in names(1) and not GD.DEF.e_earth.name in names(1), "but nothing you haven't met, and not their auras")
	ok(list.rows.all(func(a): return range(1, a.size()).all(func(k): return a[k - 1].dmg >= a[k].dmg)), "the most first")
	list._hits[0].mouse_entered.emit()
	ok(hud.tip.visible and hud.tip_txt.text.contains("Last round") and hud.tip_txt.text.contains("Whole battle"), "a row's tip: the last round and the whole battle")
	ok(not hud.tip.get_global_rect().intersects(hud.box.last_pop.get_global_rect()), "beside the list")
	list._hits[0].mouse_exited.emit(); ok(not hud.tip.visible, "gone with the mouse")
	# it stays while you build
	ctl.select_building(mine[0].uid); hud.refresh(true); await frames()
	ok(list.is_visible_in_tree() and row(0, ember).mine and list.rows[0].filter(func(r): return r.mine).size() == 1, "a building selected: still there, with that one framed")
	var chip: Control = hud.details_chips.get_children().filter(func(c): return c.get_child(0).text.contains("last round"))[0]
	ok(chip.get_child(0).text.contains(ctl.fmt(mine[0].round_counts()[0])), "its chip says what it did itself")
	chip.mouse_entered.emit(); ok(hud.tip.visible and hud.tip_txt.text.contains("Last round") and hud.tip_txt.text.contains("Kills"), "and more when you point at it"); chip.mouse_exited.emit()
	ctl.sell(); await frames(); ok(is_equal_approx(row(0, ember).dmg, 300.0) and row(0, ember).n == 2, "what you sell now still counts for the round it fought in")
	var before: Array = names(0)
	Sim.place(ctl.st, 0, "h_earth", ctl.side().unlocked.keys()[0].x, ctl.side().unlocked.keys()[0].y); put(0, ["h_fire"]); hud.refresh(true)
	ok(names(0) == before and is_equal_approx(row(0, ember).dmg, 300.0), "and what you place now isn't in it")
	await press(KEY_N); ok(not list.is_visible_in_tree(), "its key closes it"); await press(KEY_N); ok(list.is_visible_in_tree(), "and opens it")
	ctl.start_round(); await frames(); ok(not hud.box.last_pop.visible, "gone in the fight")
	while ctl.st.phase == "combat": ctl.advance(0.5)
	await frames(); ok(list.is_visible_in_tree(), "and there again after it")
	await press(KEY_N); ctl.start_round()
	while ctl.st.phase == "combat": ctl.advance(0.5)
	await frames(); ok(ctl.is_build() and not list.is_visible_in_tree(), "closed stays closed after the next fight")
	Ctl.last_open = true; Ctl._prefs_loaded = false; Ctl.load_prefs(); ok(not Ctl.last_open, "and the next time you play")
	await press(KEY_N)
	var c := ConfigFile.new(); c.load(Ctl.PREFS); c.erase_section_key("battle", "last_round_closed"); c.set_value("battle", "last_round", false); c.save(Ctl.PREFS)
	Ctl.last_open = false; Ctl._prefs_loaded = false; Ctl.load_prefs(); ok(Ctl.last_open, "a file from before it was open by default doesn't close it")
	# a controller
	hud.pad_mode = true; hud.refresh(true); await frames()
	hud.command("GoldMine").grab_focus(); await pad(JOY_BUTTON_DPAD_LEFT); ok(root.gui_get_focus_owner() == hud.command("LastRound"), "controller: left of the gold mine (%s)" % root.gui_get_focus_owner())
	await pad(JOY_BUTTON_DPAD_UP); ok(root.gui_get_focus_owner() in list._hits and hud.tip.visible, "up from it: the rows, with their tips (%s)" % root.gui_get_focus_owner())
	hud.command("LastRound").grab_focus(); await pad(JOY_BUTTON_A); ok(not list.is_visible_in_tree() and root.gui_get_focus_owner() == hud.command("LastRound"), "A closes it")
	var at := []   # where the controller is as the next build phase begins, with the list closed and open
	for sd in ctl.st.sides: sd.towerHp = 90000.0; sd.towerMaxHp = 90000.0   # so that the battle goes on
	for open in [false, true]:
		Ctl.last_open = open; root.gui_release_focus(); ctl.start_round(); await frames()
		while ctl.st.phase == "combat": ctl.advance(0.5)
		await frames(); ok(list.is_visible_in_tree() == open, "a new build phase, the list %s" % ("open" if open else "closed"))
		await pad(JOY_BUTTON_DPAD_RIGHT); at.append(str(root.gui_get_focus_owner()).get_slice(":", 0)); ok(not root.gui_get_focus_owner() in list._hits, "the D-pad goes to building, not into the list (%s)" % at.back())
	ok(at[0] == at[1], "open or closed, the controller starts at the same place (%s)" % [at])
	hud.pad_mode = false; root.gui_release_focus(); hud.refresh(true); await frames()
	list = hud.damage

# eight and more kinds a side in every window: clear of the HUD, off your tiles, and the building selected always in it
func last_sizes() -> void:
	var lots := []
	for id in GD.DEF:
		if GD.DEF[id].get("base") == null and GD.DEF[id].kind == "spawner": lots.append(id)
	Ctl.last_open = true
	for px in [Vector2i(1920, 1080), Vector2i(1280, 800), Vector2i(1280, 720), Vector2i(2560, 1080)]:
		for tx in [1.0, 1.3]:
			root.size = px; scr.set_access({"text": tx}); await fresh(); list = hud.box.last_list
			for few in [true, false]:
				var what := "last round, %s, text %s, %s" % [px, tx, "few" if few else "many"]
				ctl.st.round = 4; ctl.fought = [[], []]
				for i in 2:
					for k in 3 if few else 10:
						var b = Sim.Building.new(); b.uid = 500 + k; b.def = GD.DEF[lots[k + 10 * i]]; b.dmgDone = 12000.0 - 700.0 * k; ctl.fought[i].append(b)
				var worst = ctl.fought[0].back()
				ctl.side().placed.append(worst); ctl.sel_card = ""; ctl.sel_uid = worst.uid; hud.refresh(true); await frames(4)
				var R: Rect2 = hud.box.last_pop.get_global_rect()
				ok(root.get_visible_rect().encloses(R), what + ": on the screen (%s)" % R)
				for c in [hud.map_panel, hud.bonuses, hud.command("LastRound"), hud.mid_panel, hud.box.hand, hud.box.tags.mine.panel, hud.box.tags.tower.panel, hud.tower_you, hud.quit_btn]:
					if c.is_visible_in_tree(): ok(not R.grow(-1).intersects(c.get_global_rect()), what + ": clear of %s (%s, %s)" % [c.name, R, c.get_global_rect()])
				for t in scr.board.tiles_on(scr.view.camera): ok(not R.has_point(t), what + ": off your tiles")
				for h in list._hits.filter(func(x): return x.visible): ok(Rect2(Vector2.ZERO, list.size).grow(1.0).encloses(h.get_rect()), what + ": a row sticks out (%s in %s)" % [h.get_rect(), list.size])
				if few: ok(list.rows[0].size() == 3 and list.rows[1].size() == 3, what + ": everyone")
				else: ok(list.rows[0].size() >= 3 and list.rows[1].size() >= 3, what + ": at least three a side (%d, %d)" % [list.rows[0].size(), list.rows[1].size()])
				ok(list.rows[0].any(func(r): return r.mine), what + ": the building selected is in it")
				ctl.side().placed.erase(worst); ctl.deselect()
	Ctl.last_open = true
	root.size = Vector2i(1920, 1080); scr.set_access({}); await fresh()

# many buildings, in every window and text size
func sizes() -> void:
	var lots := []
	for id in GD.DEF:
		if GD.DEF[id].get("base") == null and GD.DEF[id].kind == "spawner": lots.append(id)
	for px in [Vector2i(1920, 1080), Vector2i(1280, 800), Vector2i(1280, 720)]:
		for tx in [1.0, 1.3]:
			root.size = px; scr.set_access({"text": tx}); await frames(); list = hud.damage
			scr.start(Ctl.sample_setup(7), {"record": {}}); await frames()
			await fight([], [])
			for i in 2:   # nine of them each, too many for a real base's tiles
				for k in 9:
					var b = Sim.Building.new(); b.uid = 500 + k; b.def = GD.DEF[lots[k + 9 * i]]; b.dmgDone = 12000.0 + 700.0 * k; ctl.st.sides[i].placed.append(b)
			hud.refresh(true); await frames(); again()
			var what := "%s, text %s" % [px, tx]
			ok(list.rows[0].size() == 3 and list.rows[1].size() == 3, what + ": the top three of nine or more (%s, %s)" % [names(0), names(1)])
			inside(what)
			var h: Array = list._hits.filter(func(x): return x.visible)
			for i in h.size():
				for j in i: ok(not h[i].get_rect().grow(-1).intersects(h[j].get_rect()), what + ": rows don't overlap")
			var f: Font = UI.font("bold")
			ok(f.get_height(UI.px(15.0 * UI.text_k * UI.boost)) <= h[0].size.y + UI.px(2), what + ": a number fits its row")
			for i in 2:
				for r in list.rows[i]:
					var fs: int = UI.fs(9.0, "bold")
					ok(f.get_string_size(r.name, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x + f.get_string_size("99,999", HORIZONTAL_ALIGNMENT_LEFT, -1, list._name_px()).x + h[0].size.y + UI.px(24) < h[0].size.x, what + ": the whole of " + r.name + " fits beside the biggest number")
			var P: Rect2 = hud.mid_panel.get_global_rect()
			for c in [hud.map_panel, hud.cmd_panel]: ok(not P.intersects(c.get_global_rect()), what + ": the plate stands clear of " + c.name)
			ok(root.get_visible_rect().encloses(P), what + ": and on the screen")
	root.size = Vector2i(1920, 1080); scr.set_access({}); await frames(); list = hud.damage

func coop() -> void:
	var co: Dictionary = Ctl.sample_setup(13)
	co.opts["coop"] = [{"ids": ["o_fire", "u_earth", "de_shadow"], "enemy": Sim.rollEnemy(31), "player": {}, "foe": {}}]
	scr.start(co, {"record": {}}); await frames()
	put(2, ["o_fire"])
	await fight(["h_fire"], ["o_storm"])
	ok(names(0) == [GD.DEF.h_fire.unit.name] and names(1) == [GD.DEF.o_fire.unit.name], "co-op: your own units, and your partner's beside them (%s, %s)" % [names(0), names(1)])
	put(3, ["e_earth", "u_earth"]); for u in ctl.st.units.duplicate(): if u.owner == 1: Sim.makeUnit(ctl.st, 1, GD.DEF.u_earth.unit, 60.0, ctl.st.sides[3].placed[1].uid, "Undead", "Earth", false).owner = 3; break
	again(); ok(GD.DEF.o_storm.unit.name in names(-1) and GD.DEF.u_earth.unit.name in names(-1), "and every enemy's (%s)" % str(names(-1)))
	var all: float = ctl.st.units.filter(func(u): return u.side == 0 and not u.dead).reduce(func(t, u): return t + u.hp, 0.0)
	ok(is_equal_approx(list.army[0], all), "the bar is the whole team's")
	# Split Lane has strips too, but both teams fight on both
	ctl.st["strips"] = 2; ctl.st.twists["riven"] = Sim.Twists.info("riven").v; again()
	ok(GD.DEF.u_earth.unit.name in names(-1) and is_equal_approx(list.army[0], all), "Split Lane: every enemy, and the whole team's bar (%s)" % str(names(-1)))
	ctl.st.twists.erase("riven")
	# on The Sundered Field each player fights an enemy of their own
	again()
	ok(names(-1) == [GD.DEF.o_storm.unit.name], "alone on a strip: only the enemy on it (%s)" % str(names(-1)))
	ok(is_equal_approx(list.army[1], ctl.st.units.filter(func(u): return u.owner == 1 and not u.dead).reduce(func(t, u): return t + u.hp, 0.0)), "and only its life")
	# the last round while building: your own units, the whole enemy team, and on the strips only the enemy on yours
	Ctl.last_open = true
	while ctl.st.phase == "combat": Sim.tick(ctl.st, Sim.C("dt"))
	ctl.st.phase = "build"; ctl.st.round = maxi(4, ctl.st.round); ctl._check_phase()
	for s in ctl.st.sides:
		for b in s.placed: b.dmgDone = b.was[0] + b.over + 50.0
	var l = hud.box.last_list
	var theirs := func() -> Array: hud.refresh(true); await frames(); return l._all[-1].map(func(r): return r.name)
	var both: Array = await theirs.call()
	ok(l._all[0].map(func(r): return r.name).filter(func(n): return n != "Your team's tower") == [GD.DEF.h_fire.unit.name], "last round, co-op: your own units (%s)" % str(l._all[0].map(func(r): return r.name)))
	ok(both.has(GD.DEF.o_storm.unit.name), "the enemy team's (%s)" % str(both))
	ctl.read(1, ctl.st.sides[2].placed[0].uid); await frames(); ok(l.is_visible_in_tree() and hud.command("LastRound") != null and l._all[0].map(func(r): return r.name).has(GD.DEF.h_fire.unit.name), "and still yours while you read a teammate's building")
	await press(KEY_N); ok(not l.is_visible_in_tree(), "where its key works too"); ctl.deselect(); await press(KEY_N)
	ctl.st["strips"] = 2
	both = await theirs.call()
	ok(both.filter(func(n): return n != "Enemy tower") == [GD.DEF.o_storm.unit.name], "alone on a strip: only the enemy on it (%s)" % str(both))
	ctl.st.erase("strips"); Ctl.last_open = true

# what a refresh costs with 300 units and eight buildings a side
func speed() -> void:
	await fight([], [])
	for i in 2:
		for k in 8:
			var b = Sim.Building.new(); b.uid = 500 + k; b.def = GD.DEF[["h_fire", "o_earth", "e_fire", "u_earth", "o_storm", "d_frost", "h_earth", "o_frost"][k]]; b.dmgDone = 100.0 * k; ctl.st.sides[i].placed.append(b)
		for k in 150: Sim.makeUnit(ctl.st, i, GD.DEF.h_fire.unit, 30.0 + 40.0 * i, 500 + k % 8, "Humans", "Fire", false)
	hud.refresh(true); await frames()
	var t := Time.get_ticks_usec()
	for i in 200: hud._damage_refresh()
	print("one refresh with %d units: %.3f ms (four a second)" % [ctl.st.units.size(), (Time.get_ticks_usec() - t) / 200000.0])
