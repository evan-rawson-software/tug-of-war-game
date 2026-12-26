# A fight at a glance (godot/battle_ui/damage_list.gd), headless: in a fight it fills the console's middle while no unit is selected.
# The army bar is the life left on the lane; under it each side's top three units with this round's damage; copies share a row; a
# cross once its units are gone; rows change places at most once a second; the last round beside a selected building; in co-op your
# own units and the whole team's life; nothing sticks out at any size.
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
	await beside()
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

func beside() -> void:
	var mine: Array = ctl.side().placed
	while ctl.st.phase == "combat": ctl.advance(0.5)
	await frames()
	ok(ctl.is_build() and not list.is_visible_in_tree(), "building again: gone while nothing is selected")
	for k in mine.size(): mine[k].dmgDone = mine[k].was[0] + mine[k].over + 100.0 * (k + 1)
	ctl.select_building(mine[0].uid); hud.refresh(true); await frames()
	list = hud.box.last_list
	var chip: Control = hud.details_chips.get_children().filter(func(c): return c.get_child(0).text.contains("last round"))[0]
	ok(not list.is_visible_in_tree() and chip.get_child(0).text.contains(ctl.fmt(mine[0].round_counts()[0])), "a selected building says what it did last round")
	chip.mouse_entered.emit(); await frames()
	ok(list.is_visible_in_tree() and list.last and list.title() == "Damage last round" and hud.details.is_visible_in_tree(), "and all of them show when you point at it")
	ok(list.rows[1].is_empty() and list.rows[0].size() <= list.LAST, "yours only, five at most")
	ok(row(0, mine[0].def.unit.name).get("mine", false) and list.rows[0].filter(func(r): return r.mine).size() == 1, "with that building framed")
	ok(hud.box.last_pop.get_global_rect().encloses(list.get_global_rect()) and not hud.box.last_pop.get_global_rect().intersects(hud.mid_panel.get_global_rect()), "over the box")
	chip.mouse_exited.emit(); await frames(1); ok(not list.is_visible_in_tree(), "gone with the mouse")
	chip.mouse_entered.emit()
	ctl.pick_card(ctl.loadout_ids()[0]) if ctl.loadout_ids().size() else ctl.deselect()
	hud.refresh(true); await frames(); ok(not list.is_visible_in_tree(), "not beside a card in the hand")
	ctl.deselect()
	list = hud.damage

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
	ok(names(0) == [GD.DEF.h_fire.unit.name], "co-op: your own units, not your partner's (%s)" % str(names(0)))
	put(3, ["e_earth", "u_earth"]); for u in ctl.st.units.duplicate(): if u.owner == 1: Sim.makeUnit(ctl.st, 1, GD.DEF.u_earth.unit, 60.0, ctl.st.sides[3].placed[1].uid, "Undead", "Earth", false).owner = 3; break
	again(); ok(GD.DEF.o_storm.unit.name in names(1) and GD.DEF.u_earth.unit.name in names(1), "and every enemy's (%s)" % str(names(1)))
	var all: float = ctl.st.units.filter(func(u): return u.side == 0 and not u.dead).reduce(func(t, u): return t + u.hp, 0.0)
	ok(is_equal_approx(list.army[0], all), "the bar is the whole team's")
	# on The Sundered Field each player fights an enemy of their own
	ctl.st["strips"] = 2; again()
	ok(names(1) == [GD.DEF.o_storm.unit.name], "alone on a strip: only the enemy on it (%s)" % str(names(1)))
	ok(is_equal_approx(list.army[1], ctl.st.units.filter(func(u): return u.owner == 1 and not u.dead).reduce(func(t, u): return t + u.hp, 0.0)), "and only its life")
	ctl.st.erase("strips")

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
