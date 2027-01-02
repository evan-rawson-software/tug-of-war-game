# The battle HUD after Evan's notes of 2026-12-21: a new run starts at 1x, the console holds a few short lines instead of
# a wall of text, the idle hint and the income line are gone, bonuses float top left, scouting top right under the gold
# with the enemy's gold mine level, and the command letters are off WASD.
# Run: godot --headless --path . -s res://godot/battle_ui/tests/hud_test.gd
extends SceneTree

const Icons := preload("res://godot/ui/core/icons.gd")

var fails := 0
func ok(c: bool, what: String) -> void:
	if c: return
	fails += 1; print("FAIL ", what)

func _init() -> void:
	_run.call_deferred()

func frames(n := 3) -> void:
	for i in n: await process_frame

func words(t: String) -> int:
	var re := RegEx.new(); re.compile("\\[img[^\\]]*\\][^\\[]*\\[/img\\]|\\[[^\\]]*\\]")
	return re.sub(t, " ", true).split(" ", false).size()

func all_text(n: Node) -> String:
	var t := ""
	if n is Control and not n.is_visible_in_tree(): return ""
	if n is Label or n is RichTextLabel: t += str(n.text) + "\n"
	for c in n.get_children(): t += all_text(c)
	return t

# the box is on the screen with everything in it, over the hand and clear of the map, Fight and the lists
func fits(hud, what: String) -> void:
	var box: Rect2 = hud.mid_panel.get_global_rect()
	ok(Rect2(Vector2.ZERO, hud.root.size).encloses(box), "%s fits the screen (%s)" % [what, box])
	ok(hud.details.get_combined_minimum_size().y <= hud.details.size.y + 1.0, what + ": the page fits the box")
	for c in [hud.map_panel, hud.box.hand, hud.box.corner, hud.box.tags.mine.panel, hud.box.tags.tower.panel, hud.quit_btn, hud.gold_panel, hud.scouting]:
		ok(not c.is_visible_in_tree() or c.size.x < 3 or not c.get_global_rect().grow(-1).intersects(box), "%s is clear of %s (%s, %s)" % [what, c.name, box, c.get_global_rect()])

func _run() -> void:
	var Ctl = load("res://godot/battle_ui/battle_controller.gd")
	var Sim = load("res://godot/sim/sim.gd"); var GD = load("res://godot/sim/game_data.gd"); GD.ensure()
	Ctl.load_prefs(); var kept: int = Ctl.speed
	# d) a new run starts at 1x, whatever the last one ended on; within a run the pick is kept
	Ctl.speed = 4; Ctl.save_prefs(); Ctl.new_game()
	ok(Ctl.speed == 1, "a new run starts at 1x")
	var cf := ConfigFile.new(); cf.load(Ctl.PREFS)
	ok(int(cf.get_value("battle", "speed", 0)) == 1, "and that is saved")
	ok(load("res://godot/ui/main.gd").source_code.contains("BattleCtl.new_game()"), "New run resets the speed")

	root.size = Vector2i(1920, 1080)
	var s = load("res://godot/battle_ui/battle_screen.tscn").instantiate(); root.add_child(s)
	var ctl = s.ctl; var hud = s.hud
	s.start(Ctl.sample_setup(7), {"record": {}}); await frames()
	ctl.set_speed(2); s.start(Ctl.sample_setup(7), {"record": {}}); await frames()
	ok(Ctl.speed == 2, "the speed the player picked is kept in the next battle")

	# the cards' words come from game_data.json (godot/tests/cards_test.gd checks their numbers), in the run and in battle alike
	var CT = load("res://godot/ui/core/card_text.gd")
	for id in GD.DEF:
		var w = GD.DEF[id].get("card")
		ok(w != null and CT.short(GD.DEF[id]) == [w.name, w.text] and ctl.card_text(GD.DEF[id]) == {"a": w.name, "d": w.text}, "%s shows its card text" % id)
	for id in GD.DEF:
		var u = GD.DEF[id].get("unit")
		if u != null: for k in u.traits: ok(Ctl.TRAIT.has(k), "%s's %s has a name" % [u.name, k])
	for t in load("res://godot/run/run.gd").TRAITS(): ok(Ctl.TRAIT.get(t.id) == t.name, "%s has its name" % t.id)
	var named := {}   # a hero's own traits are called what the ability is that gives them
	for d in GD.HERO_BUILDINGS: for a in d.abilities: for k in a.gives: if k in load("res://godot/sim/hero_abilities.gd").ALL + ["clap4", "hammer"] and not named.has(k): named[k] = a.name
	for k in named: ok(Ctl.TRAIT.get(k) == named[k], "%s is %s, not %s" % [k, named[k], Ctl.TRAIT.get(k)])
	ok(named.size() == load("res://godot/sim/hero_abilities.gd").ALL.size() + 1, "every hero's trait was looked at: %d" % named.size())   # those two more, and the Moonray's isn't a hero's
	for id in GD.SUMMONS:
		for k in GD.SUMMONS[id].traits: ok(Ctl.TRAIT.has(k), "%s's %s has a name" % [id, k])

	# e) and f) no idle hint, no income line
	ok(not ctl.has_selection() and hud.command("CancelPlacing") == null, "a battle opens with nothing in hand")
	var t := all_text(hud.root)
	for gone in ["Pick a building", "Last round", "Base income", "rises"]: ok(not t.contains(gone), "no '%s' on the screen" % gone)
	ok(not hud.strip_panel.visible and not hud.mid_panel.visible, "nothing selected: no status line, no empty console")

	# c) every building, as a card and placed: at most a short row each
	var worst := 0
	for id in GD.DEF:
		var def: Dictionary = GD.DEF[id]
		if def.get("base") != null and def.base != id: continue
		var st: Dictionary = Ctl.sample_setup(7); st.playerIds = [id, "e_earth"]; st.opts.player.head = {}; st.opts.player.rules = {}
		ctl.start(st); hud.start_battle()
		ctl.pick_card(id); await frames(1)
		var x: Dictionary = ctl.info()
		var n := words(hud.details_head.text) + words(hud.details_ability.text) + words(hud.details_stats.text)
		for c in x.chips: n += words(c.t)
		if def.get("unit") != null: # its units' damage and armor types: pictures on the card, and pictures with names in the console
			var card: Button = hud.cards[id].button
			for ty in [["DamageType", def.unit.dt], ["ArmorType", def.unit.at]]:
				ok(card.get_node(ty[0]).texture == load("res://godot/battle_ui/icons/k_%s.svg" % ty[1]), "%s: %s on its card" % [id, ty[1]])
				ok("k_%s.svg[/img]\u00a0[b]%s[/b]" % [ty[1], ty[1]] in hud.details_stats.text, "%s: %s named in the console" % [id, ty[1]])
			var what: Control = card.get_node("Role")   # and what they are good for (docs/roles.md)
			ok(what.texture == Icons.role(def.role) and Icons.role_file(def.role) + ".svg[/img]" in hud.details_stats.text, id + ": its role's icon, on its card and in the console")
			var at := what.get_global_rect()
			ok(card.get_global_rect().encloses(at) and ["DamageType", "Kin", "Key"].all(func(k): return not at.intersects((card.get_node(k) as Control).get_global_rect())), id + ": the role's icon has a place of its own")
			ok("s_dmg.svg[/img]" in hud.details_stats.text and "s_haste.svg[/img]\u00a0[b]%ss[/b]" % Ctl._n(ctl.card_unit(def).ivl) in hud.details_stats.text, id + ": attack speed stands apart from damage (Evan, 2026-12-27)")
		worst = maxi(worst, n)
		ok(n <= 42, "%s: %d words in the console" % [id, n])   # 40, the word for its roll (Evan, 2026-12-24) and the one for its role
		ctl.side().gold = 99990.0
		var spot: Array = ctl.ok_cells().keys()
		ctl.cell_tap(spot[0].x, spot[0].y); ctl.select_building(ctl.side().placed[0].uid); await frames(1)
		ok(hud.details_stats.text != "" and hud.details_ability.text != "", id + ": stats and ability show")
		var b = ctl.side().placed[0]
		if Sim.isHero(def): continue   # no paths: godot/ui/tests/hero_card_test.gd
		while not Sim.needsPath(b, b.level + 1) and b.level < 9: ctl.side().gold = 99990.0; ctl.upgrade()
		await frames(1)
		ok(ctl.info().picking and hud.box.path_row.is_visible_in_tree() and hud.box.paths[0].name.text.contains(def.paths.A.name) and hud.box.paths[1].name.text.contains(def.paths.B.name) and hud.command("PathA") != null and hud.command("PathB") != null and hud.command("Upgrade") == null, id + ": both paths show when it's time to pick")
		await frames(2)
		fits(hud, id + ": the path pick")
	print("most words in the console: ", worst)

	# a window as small as the Steam Deck's shows its text a little larger, and it still fits; so does Large text there
	var UI = load("res://godot/battle_ui/ui_skin.gd")
	var small: int = hud.income_label.get_theme_font_size("normal_font_size")
	root.size = Vector2i(1280, 800); await frames()
	ok(hud.income_label.get_theme_font_size("normal_font_size") > small * 1.1, "text grows in a small window (%d, %d)" % [small, hud.income_label.get_theme_font_size("normal_font_size")])
	for tx in [1.0, 1.15]:
		s.set_access({"text": tx}); await frames()
		for id in GD.DEF:
			if GD.DEF[id].get("base") != null and GD.DEF[id].base != id: continue
			var st: Dictionary = Ctl.sample_setup(7); st.playerIds = [id]; st.opts.player.head = {}; st.opts.player.rules = {}
			ctl.start(st); hud.start_battle()
			ctl.side().gold = 99990.0; ctl.pick_card(id)
			var spot: Vector2i = ctl.ok_cells().keys()[0]
			ctl.cell_tap(spot.x, spot.y); ctl.select_building(ctl.side().placed[0].uid)
			var b = ctl.side().placed[0]
			if Sim.isHero(b.def): b.level = 9; Sim.HeroXp.recorded(ctl.side(), b, 0); ctl.select_building(b.uid)   # he earns his levels
			while not Sim.needsPath(b, b.level + 1) and b.level < 9: ctl.side().gold = 99990.0; ctl.upgrade()
			await frames()
			fits(hud, "%s: the path pick in a small window, text %s" % [id, tx])
			for e in hud._cmds: ok(e == null or e.btn.get_node("Cap").get_content_width() <= e.btn.size.x and e.btn.get_global_rect().size.y > 10, "%s: a price or caption fits its button, text %s" % [id, tx])
	s.set_access({}); root.size = Vector2i(1920, 1080); await frames()
	ok(UI.boost == 1.0 and hud.income_label.get_theme_font_size("normal_font_size") == small, "and is as it was in a big one")

	# every copy you own is its own card, placed once: more than fit the command card come in pages
	var Run = load("res://godot/run/run.gd"); var Mark = load("res://godot/ui/core/roll_mark.gd")
	var many: Dictionary = Ctl.sample_setup(7)
	var pool := []
	for i in 19: pool.append({"id": "h_fire" if i < 3 else ["o_earth", "h_shadow", "d_frost"][i % 3], "faction": "", "element": "", "roll": [-25 + 3 * i, 25 - 3 * (i % 4)]})
	for e in pool: e.faction = GD.DEF[e.id].faction; e.element = GD.DEF[e.id].element
	many.playerIds = Run.battleDefs(pool).map(func(d): return d.id)
	many.opts.player.head = {}
	s.start(many, {"record": {}}); await frames()
	var shown := func() -> Array: return hud._cmds.slice(0, ctl.HAND).filter(func(e): return e != null and str(e.btn.name).begins_with("Card_")).map(func(e): return str(e.btn.name).substr(5))
	ctl.deselect(); await frames(1)
	ok(ctl.pages() == 3 and shown.call() == many.playerIds.slice(0, 9) and hud.command("MoreCards") != null, "19 copies come in three pages of 9 with More")
	hud.command("MoreCards").pressed.emit(); await frames(1)
	ok(shown.call() == many.playerIds.slice(9, 18), "More turns the page")
	ctl.pick_card(many.playerIds[18]); await frames(1)
	ok(shown.call() == many.playerIds.slice(18, 19), "the page follows the selected card")
	ctl.pick_card(many.playerIds[0]); ctl.side().gold = 99990.0
	var at0: Vector2i = ctl.ok_cells().keys()[0]
	var p0: float = ctl.price(GD.DEF[many.playerIds[1]])
	ctl.cell_tap(at0.x, at0.y); await frames(1)
	ok(ctl.side().placed.size() == 1 and ctl.sel_card == "" and not many.playerIds[0] in shown.call(), "a placed copy leaves the hand and nothing stays selected")
	ok(ctl.price(GD.DEF[many.playerIds[1]]) == p0, "its other copies cost the same")
	ctl.select_building(ctl.side().placed[0].uid); ctl.sell(); await frames(1)
	ok(many.playerIds[0] in ctl.loadout_ids(), "selling hands the copy back")
	var mk = hud.cards[many.playerIds[0]].button.get_node("RollMark")
	ok(mk.rank == Run.rollRank(pool[0].roll), "a card wears its roll's colour")
	ok(Mark.title([25, 25]) == "Perfect roll" and Mark.title(null) == "Average roll", "roll names")

	# a unit's info shows its building's roll, also after the building is sold; nothing where no building rolled
	ctl.pick_card(many.playerIds[0]); ctl.side().gold = 99990.0; ctl.cell_tap(at0.x, at0.y); await frames(1)
	var home = ctl.side().placed[0]
	var first = home.def.get("roll")
	ctl.st.phase = "combat"
	var spec: Dictionary = GD.DEF.h_fire.unit
	var send := func(si: int, src, summon := false): return Sim.makeUnit(ctl.st, si, spec, 40.0 + 20.0 * si, src, "Humans", "Fire", summon)
	var pips := func(u) -> int:
		ctl.select_unit(u.id); hud.refresh(true)
		return hud.unit_roll.rank if hud.unit_roll.visible else -1
	var one = send.call(0, home.uid)
	ok(first != null and pips.call(one) == Run.rollRank(first), "a unit's info shows its building's roll")
	home.def = Run.offerDef("h_fire", [25, 25]); ok(pips.call(one) == 6, "a flawless one too")
	home.def = GD.DEF.h_fire; ok(pips.call(one) == 2, "an average roll shows as on its card")
	ok(pips.call(send.call(0, home.uid, true)) == -1 and pips.call(send.call(0, null)) == -1, "a summoned unit shows none")
	var theirs = Sim.Building.new(); theirs.uid = 900; theirs.def = GD.DEF.h_fire; ctl.st.sides[1].placed.append(theirs)
	var foe = send.call(1, 900)
	ok(pips.call(foe) == -1, "an enemy whose buildings don't roll shows none")
	theirs.def = Run.offerDef("h_fire", [-25, -25]); ok(pips.call(foe) == 0, "an enemy's roll shows")
	ctl.st.sides[1].placed.erase(theirs)
	home.def = Run.offerDef("h_fire", [22, 22]); ctl.st.phase = "build"
	ctl.select_building(home.uid); ctl.sell(); ctl.st.phase = "combat"
	ok(pips.call(one) == 5, "and it stays once the building is sold")
	ctl.st.phase = "build"; ctl.st.units.clear(); ctl.deselect()

	# a building with a head start shows in the hand the numbers it has once it stands
	var hs: Dictionary = Ctl.sample_setup(7)
	hs.playerIds = ["h_fire", "e_earth"]; hs.opts.player.head = {"h_fire": 2, "e_earth": 2}; hs.opts.player.rules = {}
	s.start(hs, {"record": {}}); await frames()
	for x in [["h_fire", 1, 1], ["e_earth", 4, 3]]:
		ctl.side().gold = 9000.0; ctl.pick_card(x[0])
		# the chosen card's roll frame moves in, and its key and level badge keep their place under the pips
		await frames(1)
		var sel_b: Button = hud.cards[x[0]].button; var other_b: Button = hud.cards["e_earth" if x[0] == "h_fire" else "h_fire"].button
		for nm in ["Key", "Badge"]:
			var below := func(b: Button) -> float: return b.get_node(nm).position.y - b.get_node("RollMark").position.y
			ok(sel_b.get_node("RollMark").position.y > 0.0 and is_equal_approx(below.call(sel_b), below.call(other_b)), "%s: the %s stays clear of the pips when chosen" % [x[0], nm])
		var before: String = ctl.info().stats
		ctl.cell_tap(x[1], x[2]); ctl.select_building(ctl.side().placed[-1].uid)
		ok(ctl.side().placed.size() > 0 and ctl.side().placed[-1].level == 3 and ctl.info().stats == before, x[0] + ": the hand shows its numbers at level 3 (%s, then %s)" % [before, ctl.info().stats])
		ctl.sell()

	# the commanders: each battle shows what theirs changes, where the player reads it
	var led := func(id: String, ids: Array) -> void:
		var x: Dictionary = Ctl.sample_setup(7)
		x.playerIds = ids; x.opts.player = {"tagBonus": {}, "rules": {"commander": id}, "towerHp": 0, "towerDmg": 0, "head": {}}
		s.start(x, {"record": {}}); ctl.side().gold = 9000.0; ctl.deselect()
	var tip_of := func(n: String) -> String: return str(hud.command(n).get_meta("tip", ""))
	var put := func(id: String) -> Object:
		ctl.pick_card(id)
		ctl.place_at(ctl.ok_cells().keys().map(func(c): return ctl.anchor_for(c.x, c.y)).filter(func(a): return Sim.canPlace(ctl.side(), GD.DEF[id], a.x, a.y, 0))[0])
		ctl.deselect(); hud.refresh()
		return ctl.side().placed[-1]
	led.call("magra", ["c_muster", "h_fire", "e_earth"]); await frames()
	ok(tip_of.call("TowerUpgrade").contains("[b]30[/b] damage a shot"), "her tower starts weak (%s)" % tip_of.call("TowerUpgrade"))
	put.call("c_muster")
	ctl.pick_card("h_fire")
	ok(ctl.info().stats.contains(CT.hp(GD.DEF.h_fire.unit.hp * 1.06)), "Magra: a card shows its units with the 3%% of both buildings (%s)" % ctl.info().stats)
	ctl.deselect(); hud.refresh()
	ok(tip_of.call("TowerUpgrade").contains("[b]33[/b] damage a shot"), "and her tower has grown")
	led.call("odrane", ["c_dais", "h_fire"]); await frames()
	ok(tip_of.call("Card_h_fire").contains("Lv 2") and tip_of.call("TowerUpgrade").contains("two at once"), "Odrane: cards arrive at level 2, the tower shoots two")
	ok(s.board._soon(ctl.side()).is_empty(), "no tile opens next round")
	Sim.place(ctl.st, 0, "c_dais", 1, 2, 0); Sim.place(ctl.st, 0, "h_fire", 1, 3, 3)
	ctl.deselect(); ctl.select_building(ctl.side().placed[-1].uid)
	ok(Sim.champions(ctl.side()).size() == 1 and ctl.info().stats.contains("Champion " + GD.DEF.h_fire.unit.name), "the spawner beside his Dais shows its champion (%s)" % ctl.info().stats)
	led.call("hadrum", ["c_cradle", "h_fire"]); await frames()
	ctl.pick_card("c_cradle")
	ok(ctl.info().chips[0].t.contains("Spawns in round 3") and tip_of.call("Card_c_cradle").contains("Spawns in round 3"), "Hadrum: the Cradle says when it wakes")
	var cradle = put.call("c_cradle")
	ok(s.board._waits.has(cradle.uid) and s.board._waits[cradle.uid].text == "Zzz", "and sleeps on the board")
	ctl.st.round = 2; ok(ctl.wakes(cradle.def) == 3 and ctl.hint_line().contains("no units to defend"), "a sleeping Cradle defends nothing")
	ctl.st.round = 3; s.board.sync()
	ok(ctl.wakes(cradle.def) == 0 and not s.board._waits.has(cradle.uid) and ctl.hint_line() == "", "in round 3 it is awake")
	ctl.st.round = 4; ok(ctl.wakes(cradle.def) == 6, "then it sleeps until round 6")
	led.call("hadrum", ["q_egg", "h_fire"]); await frames()
	ctl.pick_card("q_egg"); ok(not ctl.info().chips.any(func(x): return x.t.contains("Spawns in")), "The Golden Egg's own line says from which round")
	var egg = put.call("q_egg"); ctl.st.round = 5; ctl.select_building(egg.uid)
	ok(ctl.info().chips[0].t.contains("Spawns in round 6"), "placed, it says when the next Dragon comes")
	ctl.st.round = 6; ok(not ctl.info().chips.any(func(x): return x.t.contains("Spawns in")), "and nothing in a round that brings one")
	led.call("ilvane", ["c_spire", "h_fire", "o_fire", "e_earth"]); await frames()
	ok(ctl.tower_side().towerEl == "Fire" and not ctl.picking_element() and ctl.hint_line() == "", "Ilvane: the tower has the element she brings most of, and nothing asks for one")
	var spire = put.call("c_spire")
	ok(ctl.as_here(spire.def).element == "Fire" and s.board.models[spire.uid].key.ends_with("Fire"), "her Spire is of it too")
	hud.command("TowerElement").pressed.emit(); await frames()
	ok(ctl.picking_element() and hud.tower_pick.visible and all_text(hud.tower_pick).contains("×2"), "a button of its own opens the pick, with how many she brings of each")
	hud.tower_pick.get_node("BoxStorm").pressed.emit(); await frames()
	ok(ctl.tower_side().towerEl == "Storm" and not ctl.picking_element() and s.board.models[spire.uid].key.ends_with("Storm"), "the tower and the Spire change together")
	ok(ctl.side().counts.get("Storm", 0) == 1, "the tower doesn't count before its first upgrade")
	ok(tip_of.call("TowerUpgrade").contains("Then it counts as one Storm building."), "and its button says so")
	hud.command("TowerElement").pressed.emit(); await frames(1); hud.command("Deselect").pressed.emit(); await frames(1)
	ok(ctl.tower_side().towerEl == "Storm" and not ctl.picking_element(), "Keep keeps it")
	ctl.st.round = 2; hud.refresh()
	ok(hud.command("TowerElement") == null, "from round 2 it stays")

	led.call("ysolt", ["c_grave", "h_fire"]); await frames()
	put.call("c_grave")
	ok(tip_of.call("TowerUpgrade").contains("[b]30[/b] damage a shot"), "Ysolt: a weak tower at first (%s)" % tip_of.call("TowerUpgrade"))
	ctl.side().deathsAll = 31; ctl.side().deathsLast = 9; hud.refresh()
	ok(tip_of.call("TowerUpgrade").contains("[b]40[/b] damage a shot"), "that grows with the fallen")
	ctl.select_building(ctl.side().placed[-1].uid)
	ok(ctl.info().stats.contains("5× Pauper"), "and the Grave says how many come next round (%s)" % ctl.info().stats)
	var second: String = load("res://godot/run/run.gd").defFor({"id": "h_fire", "faction": GD.DEF.h_fire.faction, "element": GD.DEF.h_fire.element}, 2).id
	led.call("pell", ["c_casting", "h_fire", second]); await frames()
	for c in 64: ctl.side().unlocked[Vector2i(c % 8, c / 8)] = true   # his own base is too narrow for the two side by side
	Sim.place(ctl.st, 0, "c_casting", 2, 3, 0); ctl.deselect(); ctl.select_building(ctl.side().placed[-1].uid)
	ok(ctl.info().stats.contains("2× Blank"), "Pell: alone the Casting Floor spawns Blanks")
	Sim.place(ctl.st, 0, "h_fire", 4, 3, 0); ctl.deselect(); ctl.select_building(ctl.side().placed[0].uid); await frames(1)
	ok(Sim.recast(ctl.side(), ctl.side().placed[0]) != null and ctl.info().stats.contains(GD.DEF.h_fire.unit.name), "beside another it spawns that one's units (%s)" % ctl.info().stats)
	hud.match_up(0); ok(hud.scouting.my_def == GD.DEF.h_fire, "the enemy list compares that one's units too: %s" % hud.scouting.my_def.unit.name)
	ok(s.board._links.mesh != null, "and a line joins the two")
	ctl.deselect(); hud.refresh()
	ok(ctl.price(GD.DEF[second]) == float(GD.DEF.h_fire.cost) and not tip_of.call("Card_" + second).contains("costs more"), "a copy costs no more")
	var found := func(id: String, t: String) -> String: return load("res://godot/run/run.gd").defFor({"id": id, "faction": GD.DEF[id].faction, "element": GD.DEF[id].element, "trait": t}).id
	var four: Array = [found.call("h_earth", "thorns"), found.call("de_fire", "vampiric"), found.call("h_earth", "freezing"), found.call("h_earth", "splitting")]
	led.call("nobody", four); ctl.side().rules = {"thread": true}; ctl.side().gold = 9000.0; await frames()
	for y in 8: for x in 8: ctl.side().unlocked[Vector2i(x, y)] = true   # room for all four in a row
	Sim.place(ctl.st, 0, four[0], 1, 2, 0); Sim.place(ctl.st, 0, four[1], 2, 6, 0); ctl.deselect(); s.board.sync()
	var over := func(fresh: bool) -> Array: return s.board._shared.get_children().filter(func(m): return m.get_meta("new") == fresh).map(func(m): return m.get_meta("trait"))
	ok(s.board._shared.get_child_count() == 0, "Weaver's Spindle: no traits over the base while nothing is picked")
	ctl.select_card(four[2]); s.board.set_cursor(Vector2i(2, 3))
	ok(s.board.ghost_fits and over.call(true) == ["thorns", "freezing"] and over.call(false) == ["freezing", "thorns", "vampiric"], "placing one shows whose traits are whose, and what it and those beside it get: %s, %s" % [over.call(true), over.call(false)])
	s.board.set_cursor(Vector2i(5, 4))
	ok(over.call(true).is_empty(), "apart from the others it shares nothing: %s" % [over.call(true)])
	s.board.set_cursor(Vector2i(-1, -1))
	Sim.place(ctl.st, 0, four[2], 1, 3, 0); ctl.deselect(); ctl.select_building(ctl.side().placed[0].uid); await frames(1)
	ok(over.call(false).size() == 4 and hud.details_ability.text.contains("Thorns") and hud.details_ability.text.contains("Freezing"), "the picked one's panel has its neighbour's trait too: %s" % hud.details_ability.text)
	for l in [hud.details_ability, hud.details_stats, hud.details_head]: ok(not l.get_parsed_text().contains("[") and not l.get_parsed_text().contains("hint"), "in words, not in code: %s" % l.get_parsed_text())
	ok(not hud.details_chips.get_children().any(func(c): return all_text(c).contains("Freezing")), "and no chip says it again")
	ctl.side().placed[0].def = GD.DEF[found.call("h_earth", "splitting")]; ctl.deselect(); ctl.select_building(ctl.side().placed[2].uid); await frames(1)
	ok(hud.details_ability.text.contains("Freezing") and hud.details_ability.text.contains("Splitting"), "Splitting is shared like the others: %s" % hud.details_ability.text)
	ok(Sim.effectiveSpec(ctl.side(), ctl.side().placed[2]).traits.has("splitting"), "and its units have it")

	led.call("ozrith", ["h_earth", "h_storm", "o_frost"]); ctl.side().gold = 9000.0; await frames()
	for y in 8: for x in 8: ctl.side().unlocked[Vector2i(x, y)] = true
	var pikes = put.call("h_earth")
	ctl.select_building(pikes.uid); hud.refresh()
	ok(not ctl.info().chips.any(func(c): return c.tip == GD.DEF.h_storm.card.text), "Ozrith: alone it has only its own ability")
	ctl.deselect(); put.call("h_storm"); put.call("o_frost"); ctl.select_building(pikes.uid); hud.refresh(); await frames(1)
	for id in ["h_storm", "o_frost"]:
		ok(ctl.info().chips.filter(func(c): return c.t.contains(GD.DEF[id].card.name) and c.tip == GD.DEF[id].card.text).size() == 1 and all_text(hud.details_chips).contains(GD.DEF[id].card.name), "with others, their abilities stand below its own, once: %s" % [ctl.info().chips.map(func(c): return c.t)])

	led.call("fenja", ["c_pen", "h_fire"]); ctl.side().gold = 9000.0; await frames()
	ok(hud.command("Tame") == null, "Fenja: nobody to tame before the first fight")
	Sim.place(ctl.st, 0, "c_pen", 3, 4, 0)
	Sim.startRound(ctl.st); ctl._check_phase()
	for x in [["h_fire", 30], ["o_earth", 50]]:   # two she kills
		var from = Sim.Building.new(); from.def = GD.DEF[x[0]]; from.level = 2; from.uid = 900 + x[1]; ctl.foe().placed.append(from)
		var u = Sim.makeUnit(ctl.st, 1, from.def.unit.merged({"at": "Light"}), 40.0, from.uid, from.def.faction, from.def.element, false)
		u.bounty = x[1]
		Sim.indexUnits(ctl.st); Sim.kill(ctl.st, u, null, {})
	ctl.foe().placed.clear()
	while ctl.st.phase == "combat": Sim.tick(ctl.st, 0.05)
	ctl._check_phase(); await frames()
	var strong: String = GD.DEF.o_earth.unit.name
	ok(ctl.picking_tame() and hud.tower_pick.visible and hud.pick_box(0).accessibility_name == strong, "after a round the enemies she killed come up, the strongest first")
	ok(all_text(hud.pick_box(0)).contains("×%d +1" % (Sim.tamedCome(ctl.side()) - 1)) and hud.command("Tame") != null, "with how many come, and her Pen's weaker one apart")
	ctl.side().gold = 1000.0; var due: float = Sim.tameCost(ctl.side(), 0)
	ctl.side().petWas = strong; hud.refresh(); await frames()
	ok(all_text(hud.pick_box(0)).contains("+25%") and ctl.tame_choices()[0].tip.contains("Tamed last round") and not all_text(hud.pick_box(1)).contains("%"), "the kind she had last round says that it costs more")
	ctl.side().petWas = ""; hud.refresh(); await frames()
	hud.pick_box(0).pressed.emit(); await frames()
	ok(ctl.side().pet == 0 and ctl.side().gold == 1000.0 - due and not hud.tower_pick.visible, "a press tames it and closes the row")
	ok(all_text(hud.command("Tame")).contains("Tamed") and hud.command("Tame").get_meta("tip").contains(strong), "and the button says who")
	hud.command("Tame").pressed.emit(); await frames()
	ok(ctl.picking_tame() and all_text(hud.pick_box(0)).contains("Tamed"), "it opens again")
	hud.pick_box(0).pressed.emit(); await frames()
	ok(ctl.side().pet == -1 and ctl.side().gold == 1000.0 and ctl.picking_tame(), "pressed again it is given back, and the row stays for another")
	ok(not ctl.apply_net(0, "tame", [7]) and not ctl.apply_net(0, "tame", ["0"]) and ctl.apply_net(0, "tame", [1]) and ctl.side().pet == 1, "in co-op the same by the host's order")
	Sim.startRound(ctl.st); ctl._check_phase()
	var pets: Array = Sim.tamedOf(ctl.st, ctl.side())
	ctl.select_unit(pets[0].id); hud.refresh(); await frames()
	ok(pets.size() == int(ctl.side().cmd.v.tameN) + 1 and ctl.unit_info().chips.any(func(c): return c.t == "Tamed"), "in the fight its card says it is tamed")
	ctl.side().tameCount.dmgDone += 5000.0; ctl.deselect(); hud.refresh(); await frames()
	ok(hud.damage.rows[0].any(func(r): return r.name == "Tamed" and r.dmg >= 5000.0), "and the damage list has a line for them")

	# f) where the lists float; i) the enemy's gold mine
	s.start(Ctl.sample_setup(7), {"record": {}}); await frames()
	for x in [["h_fire", 1, 1], ["e_earth", 2, 3], ["o_earth", 4, 3]]:
		ctl.side().gold = 9000.0; ctl.pick_card(x[0]); ctl.cell_tap(x[1], x[2])
	ctl.deselect(); await frames()
	ctl.foe().gold = 99990.0; Sim.upgradeMine(ctl.st, 1); Sim.upgradeMine(ctl.st, 1); hud.refresh(); await frames()
	var B: Rect2 = hud.bonuses.get_global_rect(); var S: Rect2 = hud.scouting.get_global_rect(); var G: Rect2 = hud.gold_panel.get_global_rect()
	var vs: Vector2 = hud.root.get_viewport_rect().size
	ok(hud.bonuses.visible and B.end.x < vs.x * 0.3 and B.position.y < vs.y * 0.2, "bonuses float top left")
	ok(hud.scouting.visible and S.position.x > vs.x * 0.7 and S.position.y >= G.end.y and S.position.y < G.end.y + 30, "scouting sits right under the gold")
	ok(all_text(hud.scouting).contains("Lv 2"), "the enemy's gold mine level shows")
	ctl.start_round(); await frames(4)
	ok(hud.bonuses.visible and not hud.scouting.visible, "the bonuses stay up in a fight; the enemy's units are in the damage list then")
	# a click through a list still reaches the field
	for l in [hud.bonuses, hud.scouting]: ok(l.mouse_filter == Control.MOUSE_FILTER_IGNORE, "the list itself lets clicks through")

	await _grouped(hud, ctl)

	# a building found with a trait: its badge on the button, its line once in the tooltip, the details and the unit's panel, and no chip
	await _traits(s, Ctl, Sim)

	# the command letters
	var K = load("res://godot/battle_ui/keys.gd").KEY
	for id in K: ok(not K[id] in [KEY_W, KEY_A, KEY_S, KEY_D], id + " is not on WASD")
	Ctl.speed = kept; Ctl.save_prefs()
	print("hud test: %s" % ("OK" if fails == 0 else "%d failures" % fails))
	quit(1 if fails else 0)

# the bonus list: the relics that count as you build, the factions, the elements, a line between them, each group's single ones under
# its own rows (Evan, 2026-12-26: "group them by whether they are factions bonuses or element bonuses")
func _grouped(hud: Node, ctl) -> void:
	var sd = ctl.shown_side()
	var was := [sd.counts, sd.levels, sd.rules.get("pennant")]
	var list := func(counts: Dictionary, pennant: bool) -> Array:   # each row as its tooltip's first word, a line as "|"
		sd.counts = counts; sd.levels = {}
		sd.rules["pennant"] = pennant
		hud.refresh(); await frames()
		var out := []
		for r in hud.bonuses._box.get_children():
			if r.get_child_count() == 0: out.append("|")
			elif r.focus_mode == Control.FOCUS_NONE and r.mouse_filter == Control.MOUSE_FILTER_IGNORE: out.append("%d marks" % r.get_child_count())
			else: out.append(r.get_child(1).text)
		return out
	var mixed := {"Fire": 4, "Undead": 3, "Shadow": 3, "Humans": 2, "Frost": 2, "Orcs": 1, "Light": 1, "Dwarves": 1}
	var got: Array = await list.call(mixed, true)
	ok(got == ["Mixed Ranks Pennant", "|", "Reanimation", "Discipline", "2 marks", "|", "Wildfire", "Evasion", "Chill", "1 marks"], "relics, factions, elements, apart: %s" % [got])
	got = await list.call(mixed, false)
	ok(got[0] == "Reanimation" and got.count("|") == 1, "no line over the first group: %s" % [got])
	got = await list.call({"Fire": 2, "Frost": 1}, false)
	ok(got == ["Wildfire", "1 marks"], "one group alone has no line: %s" % [got])
	# with a controller: down goes through every row in order, over the lines, and each shows its tooltip
	hud.pad_mode = true
	await list.call(mixed, true)
	var stops := []
	for r in hud.bonuses._box.get_children(): stops.append_array([r] if r.focus_mode == Control.FOCUS_ALL else r.get_children().slice(0, 1))
	ok(stops.size() == 8, "eight stops down the list: %d" % stops.size())
	for i in stops.size() - 1:
		var next: Control = stops[i].find_valid_focus_neighbor(SIDE_BOTTOM)
		ok(next != null and next.global_position.y == stops[i + 1].global_position.y, "down from stop %d goes to the row under it" % i)
	stops[4].grab_focus(); await frames()
	ok(hud.tip.visible and all_text(hud.tip).contains("Wildfire"), "the row in focus shows its tooltip")
	stops[4].release_focus()
	hud.pad_mode = false
	sd.counts = was[0]; sd.levels = was[1]
	if was[2] == null: sd.rules.erase("pennant")
	else: sd.rules["pennant"] = was[2]
	hud.refresh(); await frames()


func _traits(s: Node, Ctl, Sim) -> void:
	var Run = load("res://godot/run/run.gd"); var TraitMark = load("res://godot/ui/core/trait_mark.gd")
	var ctl = s.ctl; var hud = s.hud
	for t in Run.TRAITS():
		var def: Dictionary = Run.offerDef("h_frost", [0, 0, 0, t.id])
		var set_: Dictionary = Ctl.sample_setup(7); set_.playerIds = [def.id, "h_fire"]
		s.start(set_, {"record": {}}); await frames()
		var card: Control = hud.cards[def.id].button
		var badge: Control = card.get_node_or_null("TraitBadge")
		ok(badge != null and card.get_global_rect().encloses(badge.get_global_rect()) and hud.cards["h_fire"].button.get_node_or_null("TraitBadge") == null, t.id + ": its badge is on its button alone")
		# a shield and a blast grow with the level: the battle says the number they have now (critic pass 23), so the words are looked for without it
		var digits := RegEx.create_from_string("\\d+")
		var bare: Callable = func(x: String) -> String: return digits.sub(x.trim_suffix(" Grows with level."), "#", true)
		var once := func(where: String, text: String): ok(bare.call(text).count(bare.call(t.text)) == 1 and text.count(t.name + ":") == 1, "%s: %s says it once: %s" % [t.id, where, text])
		ctl.side().gold = 9000.0; ctl.pick_card(def.id); await frames()
		once.call("the details", hud.details_ability.text)
		once.call("the tooltip", hud._commands()[0].tip)
		var cells: Array = ctl.ok_cells().keys()
		ctl.place_at(ctl.anchor_for(cells[0].x, cells[0].y)); await frames()
		var b = ctl.side().placed[0]
		ctl.select_building(b.uid); await frames()
		ok(not ctl.info().chips.any(func(c): return c.t == t.name), t.id + ": no chip repeats it on the building")
		b.level = 3; hud.refresh(); await frames()
		ok(ctl.info().picking and hud.details_ability.visible and bare.call(t.text) in bare.call(hud.details_ability.text), t.id + ": its line stays while a path is picked")
		var has = Sim.effectiveSpec(ctl.side(), b).traits.get(t.id)
		if t.id in ["shielded", "volatile"]: ok(" %d " % roundi(has if t.id == "shielded" else has.dmg) in hud.details_ability.text and t.text not in hud.details_ability.text, t.id + ": with its number at level 3")
		ctl.deselect(); ctl.start_round()
		for i in 200:
			if ctl.st.units.any(func(u): return u.side == 0): break
			Sim.tick(ctl.st, Sim.C("dt"))
		ctl.select_unit(ctl.st.units.filter(func(u): return u.side == 0)[0].id); hud.refresh(); await frames()
		once.call("the unit's panel", hud.unit_does.text)
		ok(not ctl.unit_info().chips.any(func(c): return c.t == t.name), t.id + ": no chip repeats it on the unit")
		if t.id != "splitting": continue
		var whole = ctl.st.units.filter(func(u): return u.side == 0)[0]
		Sim.kill(ctl.st, whole, null, {})
		var small = ctl.st.units.filter(func(u): return u.piece)[0]
		ctl.select_unit(small.id); hud.refresh(); await frames()
		ok(ctl.unit_info().stats.contains("%d/%d" % [mini(ceili(small.hp), roundi(small.maxHp)), roundi(small.maxHp)]) and small.maxHp < whole.maxHp * 0.5 and not hud.unit_does.text.contains(t.name), "a small copy: its own numbers, and no more splitting: %s" % ctl.unit_info().stats)
		ok(ctl.unit_info().rolled and ctl.unit_info().name == whole.name, "and the same name and roll")
