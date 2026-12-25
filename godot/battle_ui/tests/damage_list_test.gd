# The live damage list (godot/battle_ui/damage_list.gd), headless: in a fight it fills the console's middle while no unit is
# selected, with your buildings on the left and the enemy's met ones on the right; its numbers are this round's; copies share a
# row; a row goes dim once its units are gone; rows change places at most once a second; the three counts by mouse, key and
# controller; the last round beside a selected building; in co-op your own buildings; nothing sticks out at any size.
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
	ok(hud.mid_panel.size.y <= UI.px(hud.MID_H) + 1.0, what + ": the console keeps its height (%d)" % hud.mid_panel.size.y)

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
	await marks()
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
	var ember: String = GD.DEF.h_fire.name; var warren: String = GD.DEF.o_earth.name; var grove: String = GD.DEF.e_earth.name; var wyvern: String = GD.DEF.o_storm.name
	ok(names(0).count(ember) == 1 and row(0, ember).n == 2, "copies of a building share a row (%s)" % str(names(0)))
	ok(grove in names(0) and row(0, grove).plus, "your aura is there, for the damage it adds")
	ok(wyvern in names(1) and not grove in names(1), "the enemy's met buildings are there, and not its aura, which nobody has seen (%s)" % str(names(1)))
	ok(list.title() == "Damage this round", "a title says what is counted")
	# an enemy building that has sent nobody isn't there
	var gone = Sim.Building.new(); gone.uid = 990; gone.def = GD.DEF.d_frost; ctl.st.sides[1].placed.append(gone)
	again(); ok(not GD.DEF.d_frost.name in names(1), "an enemy building whose units you haven't met stays hidden")
	ctl.st.sides[1].placed.erase(gone)
	# the numbers are the sum of its copies', this round only
	var mine: Array = ctl.side().placed
	for b in mine: b.dmgDone += 1000.0; b.was = b.counts()
	mine[0].dmgDone += 300.0; mine[1].dmgDone += 200.0; mine[2].dmgDone += 700.0
	again()
	ok(is_equal_approx(row(0, ember).vals[0], 500.0) and row(0, ember).all[0] >= 2500.0, "a row counts this round, its tip the whole battle (%s)" % str(row(0, ember)))
	ok(names(0)[0] == warren and names(0)[1] == ember, "the most first")
	# they change places at most once a second
	mine[0].dmgDone += 900.0
	hud._damage_refresh(); ok(names(0)[0] == warren and is_equal_approx(row(0, ember).vals[0], 1400.0), "the number moves at once, the row not yet")
	again(); ok(names(0)[0] == ember, "a second later it has moved up")
	# the tower and what no building did, once they have done something
	ok(not "Your tower" in names(0) and not "Bonuses" in names(0), "no row for a tower that hasn't shot")
	ctl.st.sides[0].towerCount.dmgDone += 50.0; ctl.side().restCount.dmgDone += 20.0; again()
	ok("Your tower" in names(0) and "Bonuses" in names(0), "a row for the tower and for what no building did (%s)" % str(names(0)))
	# dim when none of its units is left
	ok(not row(0, warren).dim, "a building with units on the lane is bright")
	for u in ctl.st.units: if u.src == mine[2].uid and u.owner == 0: u.dead = true
	again(); ok(row(0, warren).dim and not row(0, grove).dim, "it goes dim with its last unit")
	# the last boss
	ctl.st.sides[1].champCount.dmgDone += 80.0
	var lord = Sim.summon(ctl.st, 1, "skeleton", 60.0); lord.lord = true; ctl.st["lord"] = lord
	again(); ok(lord.name in names(1), "the last boss has a row of his own"); ctl.st.erase("lord")
	# a unit selected takes the middle, and gives it back
	ctl.select_unit(ctl.st.units[0].id); hud.refresh(true); ok(not list.is_visible_in_tree() and hud.unit_card.visible, "a selected unit takes its place")
	ctl.select_unit(-1); hud.refresh(true); await frames(); ok(list.is_visible_in_tree() and not hud.unit_card.visible, "and gives it back")

func fresh() -> void:
	scr.start(Ctl.sample_setup(7), {"record": {}}); await frames(); list = hud.damage

# "Strong" or "Weak" says how the units did against this enemy, from what their hits came to, and agrees with the percentages of matchups.gd
func marks() -> void:
	var Match = load("res://godot/battle_ui/matchups.gd")
	var hit := func(us: Dictionary, foe: Dictionary, back: bool) -> void:   # one blow between a unit of a fresh fight's first building and an enemy
		var b = ctl.side().placed[0]; b.fit = [0.0, 0.0, 0.0, 0.0]
		var a = null
		for u in ctl.st.units: if u.owner == 0 and u.src == b.uid and not u.dead: a = u
		var e = Sim.summon(ctl.st, 1, "skeleton", 60.0)
		for x in [[a, us], [e, foe]]: x[0].dt = x[1].dt; x[0].at = x[1].at; x[0].se = x[1].el; x[0].maxHp = 1e6; x[0].hp = 1e6; x[0].vulnT = 1.0
		if back: Sim.dealDamage(ctl.st, e, a, 100.0, e.dt, {})
		else: Sim.dealDamage(ctl.st, a, e, 100.0, a.dt, {})
		e.dead = true
	await fresh(); await fight(["h_fire"], ["o_earth"])
	var name_: String = GD.DEF.h_fire.name
	for q in [["Slashing", "Unarmored", "Fire", "Frost"], ["Slashing", "Heavy", "Frost", "Earth"], ["Piercing", "Heavy", "Fire", "Earth"], ["Magic", "Medium", "Frost", "Fire"], ["Siege", "Light", "Fire", "Frost"], ["Magic", "Heavy", "Fire", "Earth"]]:
		var us := {"dt": q[0], "at": "Medium", "el": q[2]}; var foe := {"dt": "Magic", "at": q[1], "el": q[3]}
		for back in [false, true]:
			List.mode = 1 if back else 0
			hit.call(us, foe, back); again()
			var m: float = Match.holds(us, foe) if back else Match.deals(us, foe)
			var want := 0 if absf(m - 1.0) < 0.15 else (1 if m > 1 else -1)
			var got: Array = row(0, name_).word
			ok(got[0] == want, "%s, %s: the word says %s, the percentage %s" % [q, "taken" if back else "dealt", got, Match.words(m)])
			ok(list.armored(row(0, name_)) == (want != 0), "the shield stands after the word, and only there")
			ok(want == 0 or got[1].contains(Match.words(m).substr(1)), "and its tip the same number (%s, %s)" % [got[1], Match.words(m)])
	ok(list.rows[1].all(func(r): return r.word[0] == 0), "none on the enemy's rows, where Strong would be bad news")
	ok(List.WORDS[1] == "Strong" and List.WORDS[-1] == "Weak", "the words")
	List.mode = 2; again(); ok(list.rows[0].all(func(r): return r.word[0] == 0), "none for healing")
	List.mode = 0; again()
	list._hits[0].mouse_entered.emit(); ok(hud.tip_txt.text.contains(GD.DEF.h_fire.unit.name) and hud.tip_txt.text.contains(name_), "the tip names the unit and its building"); list._hits[0].mouse_exited.emit()
	# little damage says nothing yet; a new round starts over
	ctl.side().placed[0].fit = [10.0, 5.0, 0.0, 0.0]; again(); ok(row(0, name_).word[0] == 0, "no word from one scratch")
	# units that can't hit flyers, against an army that mostly flies
	await fresh(); await fight(["o_earth"], ["o_storm"])
	var grunts: String = GD.DEF.o_earth.name
	for u in ctl.st.units: if u.side == 0: u.traits = {}
	ctl.side().placed[0].fit = [500.0, 200.0, 0.0, 0.0]; again()
	var a2: Array = row(0, grunts).word
	ok(GD.DEF.o_storm.unit.kind == "flying" and a2 == [-1, "Can't hit flyers"], "grounded units against flyers: Weak, and why (%s)" % str(a2))
	ok(not list.armored(row(0, grunts)), "which has nothing to do with armor: no shield")
	await fresh(); await fight(["h_fire"], ["o_storm"])
	ok(row(0, name_).word[1] != "Can't hit flyers", "archers can")
	await fresh(); await fight(["h_fire", "h_fire", "o_earth", "e_earth"], ["o_storm", "e_earth", "u_earth"])
	ok(row(0, GD.DEF.e_earth.name).word[0] == 0, "an aura has none")

func buttons() -> void:
	List.mode = 0; again()
	var mine: Array = ctl.side().placed
	mine[1].taken += 640.0; mine[2].healed += 77.0
	await press(KEY_V); ok(List.mode == 1 and list.title() == "Damage taken this round" and list.rows[0].any(func(r): return r.vals[1] >= 640.0), "V counts the damage taken")
	ok(not list.rows[0].any(func(r): return r.plus), "an aura takes none, so it isn't there")
	hud.damage._tabs[2].pressed.emit(); await frames(1); ok(List.mode == 2 and list.title() == "Healed this round" and list.rows[0][0].vals[2] >= 77.0, "the heart counts the life healed, the most first")
	# pointing at a row says its name and what it did in the battle
	var h: Control = list._hits[0]
	h.mouse_entered.emit(); ok(hud.tip.visible and hud.tip_txt.text.contains(list.rows[0][0].name) and hud.tip_txt.text.contains("Whole battle"), "pointing at a row names it")
	h.mouse_exited.emit(); ok(not hud.tip.visible, "and the tip goes with the mouse")
	# the controller: Y goes through the counts, the stick reaches the rows
	hud.pad_mode = true; hud.refresh(true); await frames()
	await pad(JOY_BUTTON_Y); ok(List.mode == 0, "Y goes on to the next (%d)" % List.mode)
	ok(hud.prompt_lbl.text.contains("[b]Y[/b]"), "and the prompt line says so")
	list._hits[0].grab_focus(); await frames(1)
	ok(hud.tip.visible and list._over == list._hits[0], "a focused row shows its tip")
	await pad(JOY_BUTTON_DPAD_DOWN); ok(root.gui_get_focus_owner() == list._hits[1], "down is the next row (%s)" % root.gui_get_focus_owner())
	var seen := {}
	for i in 12:
		await pad(JOY_BUTTON_DPAD_RIGHT)
		seen[root.gui_get_focus_owner()] = true
	ok(seen.keys().any(func(c): return c in list._tabs), "right comes to the buttons")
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
	ok(row(0, mine[0].def.name).get("mine", false) and list.rows[0].filter(func(r): return r.mine).size() == 1, "with that building framed")
	ok(not list._tabs[0].visible, "without the buttons")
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
			ok(list.rows[0].size() == 9 and list.rows[1].size() >= 9, what + ": nine or more a side show (%s, %s)" % [names(0), names(1)])
			inside(what)
			var h: Array = list._hits.filter(func(x): return x.visible)
			for i in h.size():
				for j in i: ok(not h[i].get_rect().grow(-1).intersects(h[j].get_rect()), what + ": rows don't overlap")
			var f: Font = UI.font("bold")
			ok(f.get_height(UI.px(15.0 * UI.text_k * UI.boost)) <= h[0].size.y + UI.px(2), what + ": a number fits its row")
			var room: float = list._row_rect(0, 0).size.x - h[0].size.y * 1.2 - f.get_string_size("+99,999", HORIZONTAL_ALIGNMENT_LEFT, -1, UI.fs(15.0, "bold")).x - list._word_w() - UI.px(11)
			ok(room > 30.0, what + ": a bar still shows beside the biggest numbers and a word (%d)" % room)
	root.size = Vector2i(1920, 1080); scr.set_access({}); await frames(); list = hud.damage

func coop() -> void:
	var co: Dictionary = Ctl.sample_setup(13)
	co.opts["coop"] = [{"ids": ["o_fire", "u_earth", "de_shadow"], "enemy": Sim.rollEnemy(31), "player": {}, "foe": {}}]
	scr.start(co, {"record": {}}); await frames()
	put(2, ["o_fire"])
	await fight(["h_fire"], ["o_storm"])
	ok(GD.DEF.h_fire.name in names(0) and not GD.DEF.o_fire.name in names(0), "co-op: your own buildings, not your partner's (%s)" % str(names(0)))
	ctl.st.sides[0].towerCount.dmgDone += 9.0; again(); ok("Your team's tower" in names(0), "and the tower is the team's")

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
