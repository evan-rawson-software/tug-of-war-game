# Plays whole battles through the battle screen's controller (no screen): places from the loadout on the tiles the
# controller offers, upgrades, picks paths, buys mine and tower levels, starts rounds and runs them to the end. First the
# buildings' shapes: turning, what stands in a hole, a tap's spot, a recorded base with turns, and every model's plinth.
# Run: godot --headless --path . -s res://godot/battle_ui/tests/controller_test.gd
extends SceneTree

var Ctl = load("res://godot/battle_ui/battle_controller.gd")

func _init() -> void:
	var fails := 0
	if Ctl == null or not Ctl.can_instantiate():
		print("controller test: FAIL (script doesn't compile)"); quit(1); return
	fails += shapes()
	fails += beaten_line()
	fails += own_hand()
	fails += as_spawned()
	fails += forge_numbers()
	for seed_v in [3, 7, 11]:
		fails += play(seed_v)
	print("controller test: ", "OK" if fails == 0 else "%d failures" % fails)
	quit(1 if fails else 0)

# with a relic, the card and the placed building show the units that then come out, how many and how strong
func as_spawned() -> int:
	var fails := 0
	var Sim = load("res://godot/sim/sim.gd")
	var CT = load("res://godot/ui/core/card_text.gd")
	for rule in ["", "egg", "nest", "gem", "conch"]:
		var s: Dictionary = Ctl.sample_setup(5)
		s.playerIds = ["h_fire"]
		s.opts.player = {"rules": {} if rule == "" else {rule: 3 if rule == "nest" else true}}
		var c = Ctl.new(); c.start(s); c.pick_card("h_fire")
		var card: String = c.info().stats
		c.cell_tap(3, 3); c.select_building(c.side().placed[0].uid)
		var placed: String = c.info().stats
		var chips: Array = c.info().chips.map(func(x): return x.t)
		c.deselect(); c.start_round(); c.advance(0.1)
		var us: Array = c.st.units.filter(func(u): return u.side == 0)
		var times := 2 if rule == "conch" else 1
		for t in [card, placed]:
			if not t.contains("%d× " % (us.size() / times)) or not t.contains("[b]%s[/b]" % CT.hp(us[0].maxHp)): print("FAIL: %s: %d units with %s health come out of what says %s" % [rule, us.size(), us[0].maxHp, t]); fails += 1
		if chips.has("Spawns ×2") != (times == 2): print("FAIL: %s: %s" % [rule, chips]); fails += 1
		if rule == "conch":
			while c.st.phase == "combat": c.advance(2.0)
			c.select_building(c.side().placed[0].uid)
			if c.wakes(c.info_def()) != 3 or not c.info().chips.any(func(x): return x.t.contains("Spawns in round 3")): print("FAIL: the Conch's quiet round isn't told"); fails += 1
	# a hero, who comes alone: as strong as his card says, also a level up with Ser Odrane or in an Endless run, and stronger in place of a second one
	for rules in [{}, {"commander": "odrane"}, {"egg": 1}, {"conch": 1}]:
		var s: Dictionary = Ctl.sample_setup(5)
		s.playerIds = ["n_brunna"]
		s.opts.player = {"rules": rules, "head": {"n_brunna": 2}}
		var c = Ctl.new(); c.start(s); c.side().gold = 1e5; c.pick_card("n_brunna")
		var card: String = c.info().stats
		var at: Vector2i = c.ok_cells().keys()[0]
		c.cell_tap(at.x, at.y); c.select_building(c.side().placed[0].uid)
		var placed: String = c.info().stats
		var chips: Array = c.info().chips.map(func(x): return x.t)
		c.deselect(); c.start_round(); c.advance(0.1)
		var us: Array = c.st.units.filter(func(u): return u.side == 0)
		var most: float = us[0].maxHp / (1.5 if rules.has("conch") else 1.0)
		for t in [card, placed]:
			if us.size() != 1 or not t.contains("[b]%s[/b]" % CT.hp(most)): print("FAIL: a hero with %s: %d with %s health, where it says %s" % [rules, us.size(), most, t]); fails += 1
		if chips.has("+50% health and damage") != rules.has("conch") or chips.any(func(x): return x.contains("Spawns")): print("FAIL: a hero with %s: %s" % [rules, chips]); fails += 1
	if not Ctl.relic_tip(Ctl.relic("r_scales")).contains("3 or more") or Ctl.relic_tip(Ctl.relic("r_motley")).contains("\n"): print("FAIL: a relic's tooltip in battle says all of its rule"); fails += 1
	return fails

# the Forge's numbers, before and after an upgrade, are those on the building's card in the battle that follows, whatever relic or boons you own
func forge_numbers() -> int:
	var Run = load("res://godot/run/run.gd")
	var Sim = load("res://godot/sim/sim.gd")
	var View = load("res://godot/ui/core/upgrade_view.gd")
	var CT = load("res://godot/ui/core/card_text.gd")
	var fails := 0
	var past := {}   # whether upgrades came out too good for Rough Diamond, and whether some didn't
	var all: Array = Run.RELICS().map(func(r): return [r.id])
	for relics in [[], ["r_gem", "r_nest", "r_egg"]] + all:
		for boons in [{}, {"vigor": 2, "might": 3, "haste": 2}] if relics.size() != 1 or relics[0] == "r_gem" else [{}]:
			var run: Dictionary = Run.newRun(80, 0, null, not boons.is_empty())
			run.shop = null; run.phase = "loadout"; run.pool = []
			for x in [["h_fire", [-20, -18]], ["o_fire", [0, 0]], ["e_frost", [8, 10]], ["d_storm", [-5, 2]]]: Run.addToPool(run, x[0], x[1])
			run.relics = relics.duplicate()
			if not boons.is_empty(): run.boons = boons.duplicate()
			for row in run.map.floors:
				for n in row: if run.at == null and n.get("enemy") != null: run.at = n.id
			for e in run.pool:
				var v: Dictionary = View.of(run, e)
				var got := [v.rows.map(func(r): return r.was), v.rows.map(func(r): return r.now)]
				var held: bool = relics.has("r_gem") and v.unit
				var rank: int = Run.rollRank(Run.upgraded(run, e).roll)
				if held: past[rank > int(Run.GD.CFG.gemRank)] = true
				if v.loses != ("r_gem" if held and Run.rollRank(e.get("roll")) <= int(Run.GD.CFG.gemRank) and rank > int(Run.GD.CFG.gemRank) else ""): print("FAIL: %s with %s loses '%s'" % [e.id, relics, v.loses]); fails += 1
				for r in v.rows:
					if not held and r.way < 0: print("FAIL: %s with %s: %s falls" % [e.id, relics, r]); fails += 1
				if not v.unit: continue
				for i in 2:
					var c = Ctl.new()
					var one: Dictionary = run.duplicate(true)
					if i == 1: one.pool = one.pool.map(func(x): return Run.upgraded(run, x) if x.key == e.key else x)
					c.start(Run.battleSetup(one, one.pool.map(func(x): return x.key)))
					var u: Dictionary = c.card_unit(c.side().loadout.filter(func(d): return Sim.base_id(d) == e.id)[0])
					var mine: Dictionary = View.sent(run, Run.defFor(one.pool.filter(func(x): return x.key == e.key)[0]), 1)   # what every screen shows of a building you own
					if not ["hp", "dmg", "ivl", "n"].all(func(k): return is_equal_approx(float(mine[k]), float(u[k]))): print("FAIL: %s with %s, %s: a sheet says %s, its card in battle %s" % [e.id, relics, boons, mine, u]); fails += 1
					if got[i] != [CT.hp(u.hp), CT.num(u.dmg)]: print("FAIL: %s with %s, %s: the Forge says %s, its card in battle %s" % [e.id, relics, ["before", "after"][i], got[i], [CT.hp(u.hp), CT.num(u.dmg)]]); fails += 1
	if past.size() < 2: print("FAIL: this seed's upgrades all fall on one side of Rough Diamond"); fails += 1
	return fails

# a battle opens with nothing in hand, so that you pick the first building (Evan, 2026-12-27), and in co-op you place your own, whichever
# player you are
func own_hand() -> int:
	var fails := 0
	var s: Dictionary = Ctl.sample_setup(5)
	s.opts.coop = [{"ids": ["o_fire", "u_earth"], "enemy": load("res://godot/sim/sim.gd").rollEnemy(31), "player": {}, "foe": {}}]
	for me in [0, 2]:
		var c = Ctl.new()
		c.me = me
		c.start(s)
		if c.has_selection(): print("FAIL: player %d opens the battle holding %s" % [me / 2 + 1, c.sel_card]); fails += 1
		c.cell_tap(3, 3)
		if c.side().placed.size() or c.has_selection(): print("FAIL: player %d places before picking" % [me / 2 + 1]); fails += 1
		c.step_card(1)
		if c.sel_card != ["h_fire", "", "o_fire"][me]: print("FAIL: player %d steps to %s" % [me / 2 + 1, c.sel_card]); fails += 1
		c.cell_tap(3, 3)
		if c.side().placed.size() != 1: print("FAIL: player %d can't place it" % [me / 2 + 1]); fails += 1
		c.st.round = 2   # who comes back into a battle under way has nothing in hand either
		var back = Ctl.new()
		back.me = me
		back.start(s); back.adopt(c.st)
		if not back.is_build() or back.loadout_ids().is_empty() or back.has_selection(): print("FAIL: player %d comes back holding %s" % [me / 2 + 1, back.sel_card]); fails += 1
	return fails

func play(seed_v: int) -> int:
	var c = Ctl.new()
	var rec := {}
	c.start(Ctl.sample_setup(seed_v), {"record": rec})
	var r := RandomNumberGenerator.new(); r.seed = seed_v
	var fails := 0
	var guard := 0
	var paths := 0
	while c.st.phase != "over" and guard < 60:
		guard += 1
		for b in c.side().placed.duplicate():
			c.select_building(b.uid)
			var s: Dictionary = c.strip()
			if s.mode != "building": print("FAIL: selecting a building"); fails += 1
			if s.pending: c.path_button("A" if r.randf() < 0.5 else "B"); paths += 1
			elif s.at_pick and s.can_upgrade: c.path_button("B"); paths += 1
			elif s.can_upgrade and r.randf() < 0.4: c.upgrade()
			c.info()
		# build: a few tries at placing, upgrading and picking paths
		for k in 3:
			var ids: Array = c.loadout_ids()
			if ids.is_empty(): break
			c.select_card(ids[r.randi() % ids.size()])
			if r.randf() < 0.3: c.turn()
			var ok: Dictionary = c.ok_cells()
			if ok.size():
				var cells := ok.keys()
				var cell: Vector2i = cells[r.randi() % cells.size()]
				var n0: int = c.side().placed.size()
				c.cell_tap(cell.x, cell.y)
				if c.side().placed.size() != n0 + 1:
					print("FAIL seed %d: a highlighted tile didn't place (%s)" % [seed_v, c.hint]); fails += 1
				elif c.loadout_ids().size() != ids.size() - 1 or c.sel_card != "":
					print("FAIL seed %d: a placed copy leaves the hand" % seed_v); fails += 1
			c.strip(); c.hint_line(); c.info()
		if r.randf() < 0.3: c.upgrade_mine()
		if r.randf() < 0.2: c.upgrade_tower()
		c.income_line(); c.bonus_lines(c.side()); c.seen_lines(); c.enemy_info()
		c.deselect()
		var rnd: int = c.st.round
		if not c.start_round(): print("FAIL: start round"); fails += 1
		var ticks := 0
		while c.st.phase == "combat" and ticks < 2000:
			ticks += c.advance(0.25)
			if ticks % 40 == 0 and c.st.units.size():
				c.next_unit(); c.unit_info()
		if c.st.phase == "combat": print("FAIL: round didn't end"); fails += 1
		if c.st.phase == "build" and c.st.round != rnd + 1: print("FAIL: round count"); fails += 1
	var rep: Dictionary = c.report()
	print("seed %d: %s in round %d, paths picked %d, record acts %d, rounds %d" % [seed_v, rep.title, rep.round, paths, rec.get("acts", []).size(), rec.get("rounds", []).size()])
	if c.st.phase != "over": print("FAIL: no end"); fails += 1
	if rec.get("acts", []).is_empty(): print("FAIL: nothing recorded"); fails += 1
	return fails

# the report's "What beat you" names what resists the damage; Unarmored is no kind of armor (critic pass 15)
func beaten_line() -> int:
	var bad := 0
	for x in [["Magic", "Unarmored units resist it."], ["Piercing", "Medium armor resists it."]]:
		var c = Ctl.new()
		c.start(Ctl.sample_setup(3), {})
		c.side().taken[x[0]] = 500.0
		c.st.phase = "over"; c.st.winner = 1
		if not c.report().beat.ends_with(x[1]): print("FAIL: what beat you: ", c.report().beat); bad += 1
	# whole battles lost: to flyers nothing could hit, to armor that halves the damage, and to neither.
	# Skyhook Charm lets melee hit flyers.
	var frost := ["e_frost", "Frostwing Aerie sends flyers. "]
	for x in [[["o_earth"], {}, frost[0], frost[1] + "None of your units could hit them."],
			[["o_earth"], {"skyhook": true}, frost[0], "Slashing damage. Heavy armor resists it."],
			[["h_fire"], {}, frost[0], "Slashing damage. Heavy armor resists it."],
			[["o_earth"], {}, "o_light", "Ironhide Stockade. Enemy Heavy armor halved your Slashing damage."],
			[["e_fire"], {}, "o_earth", "Grunt Warrens. Unarmored enemies halved your Magic damage."],
			[["h_fire"], {}, "o_light", "Slashing damage. Heavy armor resists it."]]:
		var c = lost(x[0], x[1], x[2])
		if c.st.winner != 1 or not c.report().beat.ends_with(x[3]): print("FAIL: what beat ", x, ": ", c.st.winner, " ", c.report().beat); bad += 1
		var short: String = "Beaten by flyers that none of your units could hit" if "None of" in x[3] else "Beaten by Heavy armor that halved your Slashing damage" if "armor halved" in x[3] \
			else "Beaten by unarmored enemies that halved your Magic damage" if "Unarmored enemies" in x[3] else "Beaten by " + c.foe().placed[0].def.name
		if c.report().beat_short != short: print("FAIL: in few words ", x, ": ", c.report().beat_short); bad += 1
	# flyers that went past your army and took most of your tower beat you, though another building did more on the lane (critic pass 20)
	for x in [[5000.0, 0.0, "Gargoyle Perch sends flyers. None of your units could hit them."], [1000.0, 3000.0, "Slashing damage. Heavy armor resists it."]]:
		var c = lost(["o_earth"], {"skyhook": false}, "h_light")
		var S = load("res://godot/sim/sim.gd")
		c.foe().gold = 10000.0
		c.foe().loadout.append(load("res://godot/sim/game_data.gd").DEF.de_earth)
		c.st.phase = "build"
		var g = null
		for cell in c.foe().unlocked:
			if g == null: g = S.place(c.st, 1, "de_earth", cell.x, cell.y)
		if g == null: print("FAIL: no place for the Gargoyles"); bad += 1; continue
		c.st.phase = "over"
		c.side().resisted = {}
		c.foe().placed[0].dmgDone = 9000.0; c.foe().placed[0].over = 0.0; c.foe().placed[0].gate = x[1]
		g.dmgDone = x[0]; g.gate = x[0]
		if not c.report().beat.ends_with(x[2]): print("FAIL: past the army ", x, ": ", c.report().beat); bad += 1
	# two buildings of different types: the advice fits the one that hurt most, also when all the others together did more of another
	# type (critic pass 17: it named Coldsteel Press, which is Piercing, and gave the advice against Siege)
	for x in [[[900.0, 800.0], "Coldsteel Press hurt your tower most, mostly Piercing damage. Medium armor resists it."],
			[[800.0, 900.0], "Frostbreaker Hall hurt your tower most, mostly Siege damage. Light armor resists it."]]:
		var c = lost(["h_fire"], {}, "a_frost")
		for b in c.foe().placed: b.dmgDone = 0.0; b.over = 0.0; b.gate = 0.0
		c.foe().placed[0].dmgDone = x[0][0]; c.foe().placed[0].gate = x[0][0]
		c.foe().gold = 10000.0
		c.foe().loadout.append(load("res://godot/sim/game_data.gd").DEF.d_frost)
		c.st.phase = "build"
		var other = null
		for cell in c.foe().unlocked:
			if other == null: other = load("res://godot/sim/sim.gd").place(c.st, 1, "d_frost", cell.x, cell.y)
		if other == null: print("FAIL: no place for the second building"); bad += 1; continue
		other.dmgDone = x[0][1]; other.gate = x[0][1]
		c.st.phase = "over"
		c.side().resisted = {}
		c.side().spawnLog = {}   # whatever armor they had
		c.side().taken = {"Siege": 5000.0, "Piercing": 900.0}
		if x[0][0] < x[0][1]: c.side().taken = {"Siege": 900.0, "Piercing": 5000.0}
		if c.report().beat != x[1]: print("FAIL: what beat you, two types: ", c.report().beat); bad += 1
	# the one that hurt your tower most, not the one that did most on the lane (critic pass 25); and when nothing touched the tower, the lane's
	for x in [[[9000.0, 100.0], [800.0, 3000.0], "Frostbreaker Hall hurt your tower most, mostly Siege damage. Light armor resists it."],
			[[9000.0, 0.0], [800.0, 0.0], "Coldsteel Press did the most damage, mostly Piercing damage. Medium armor resists it."]]:
		var c = lost(["h_fire"], {}, "a_frost")
		c.foe().gold = 10000.0
		c.foe().loadout.append(load("res://godot/sim/game_data.gd").DEF.d_frost)
		c.st.phase = "build"
		var both := [c.foe().placed[0], null]
		for cell in c.foe().unlocked:
			if both[1] == null: both[1] = load("res://godot/sim/sim.gd").place(c.st, 1, "d_frost", cell.x, cell.y)
		for b in c.foe().placed: b.dmgDone = 0.0; b.over = 0.0; b.gate = 0.0
		for i in 2: both[i].dmgDone = x[i][0]; both[i].gate = x[i][1]
		c.st.phase = "over"
		c.side().resisted = {}; c.side().spawnLog = {}
		if c.report().beat != x[2]: print("FAIL: who hurt the tower: ", c.report().beat); bad += 1
	for x in [[1, "Few of your units could hit them."], [3, "Heavy armor resists it."]]:   # of about eight units
		var c = lost(["o_earth"], {}, "e_frost")
		c.side().sentAir = x[0]
		if not c.report().beat.ends_with(x[1]): print("FAIL: what beat you, ", x[0], " of ", c.side().sent, " fight flyers: ", c.report().beat); bad += 1
	# the towers' health in the report is rounded as it is over the battle
	var over = lost(["h_fire"], {}, "o_light")
	over.foe().towerHp = 1875.3
	if over.report().enemy[0] != 1876: print("FAIL: the enemy tower's health in the report: ", over.report().enemy); bad += 1
	# no advice to get the armor most of your units had anyway (critic pass 25)
	for x in [[9, 1, ", mostly Slashing damage."], [1, 9, ", mostly Slashing damage. Heavy armor resists it."]]:
		var c = lost(["h_fire"], {}, "o_light")
		c.side().spawnLog = {"A": {"n": x[0], "at": "Heavy"}, "B": {"n": x[1], "at": "Light"}}
		if not c.report().beat.ends_with(x[2]): print("FAIL: what beat you, %d of 10 in Heavy armor: " % x[0], c.report().beat); bad += 1
	# Veyra's buildings always sell for all they cost, so nothing says "this round"
	for who in ["", "veyra"]:
		var v = Ctl.new()
		var vs: Dictionary = Ctl.sample_setup(3).duplicate(true)
		if who != "": vs.opts.player.rules = {"commander": who}
		v.start(vs, {})
		v.side().gold = 10000.0
		v.select_card(v.loadout_ids()[0])
		var to: Vector2i = v.ok_cells().keys()[0]
		v.cell_tap(to.x, to.y)
		v.select_building(v.side().placed[0].uid)
		if v.strip().full_refund != (who == "") or v.strip().sell != v.side().placed[0].spent: print("FAIL: full refund this round, led by '%s'" % who); bad += 1
	# the line for a building without room: the base never grows, so it promises nothing
	var h = Ctl.new()
	h.start(Ctl.sample_setup(3), {})
	var GDs = load("res://godot/sim/game_data.gd")
	h.side().gold = 10000.0
	for x in [[1, ""], [9, ""]]:
		h.st.round = x[0]
		h.side().cells = {}
		for y in int(GDs.CFG.gridH): for z in int(GDs.CFG.gridW): h.side().cells[Vector2i(z, y)] = 99
		h.deselect()
		h.select_card(h.loadout_ids()[0])
		var said: String = h.strip().text
		if not said.begins_with("[b]No room for ") or not said.ends_with(".[/b]" + x[1]): print("FAIL: no room in round ", x[0], ": ", said); bad += 1
	if Ctl.new().arm_hint("Unarmored").begins_with("Unarmored armor"): print("FAIL: Unarmored armor"); bad += 1
	return bad

# a battle fought to the end: one of each of these buildings against a strong one of the enemy's
func lost(mine: Array, rules: Dictionary, theirs: String):
	var Sim = load("res://godot/sim/sim.gd")
	var c = Ctl.new()
	var setup: Dictionary = Ctl.sample_setup(3)
	setup.playerIds = mine
	setup.enemy.pool = [theirs]; setup.enemy.opening = []
	setup.opts.player = {"rules": rules}
	c.start(setup, {})
	for who in [[c.side(), mine, 1], [c.foe(), [theirs], 8]]:
		who[0].gold = 100000.0
		for id in who[1]:
			var b = null
			for cell in who[0].unlocked:
				b = Sim.place(c.st, who[0].idx, id, cell.x, cell.y)
				if b: break
			if b == null: print("FAIL: no place for ", id)
			else: b.level = who[2]
		who[0].gold = 0.0
	while c.st.phase != "over" and c.st.round < 40:
		if c.start_round(): while c.st.phase == "combat": c.advance(0.25)
	return c

func shapes() -> int:
	var Sim = load("res://godot/sim/sim.gd")
	var GD = load("res://godot/sim/game_data.gd")
	var BM = load("res://godot/battle_ui/building_models.gd")
	var Lent = load("res://godot/battle/lent.gd")
	var bad := []
	var ok := func(yes: bool, what: String) -> void:
		if not yes: bad.append(what); print("FAIL shapes: ", what)
	GD.ensure()
	for def in GD.BUILDINGS:
		var n: int = Sim.tiles(def).size()
		ok.call(n == def.cells.size() and Sim.turns(def) in [1, 2, 4], "%s has its data's tiles and 1, 2 or 4 ways round" % def.id)
		for t in 4:
			var f: Vector2i = Sim.foot(def, t)
			for c in Sim.tiles(def, t): ok.call(Sim.tiles(def, t + 1).has(Vector2i(f.y - 1 - c.y, c.x)), "%s: turn %d leads to the next" % [def.id, t])
		for art in [true, false]: # both art sets: a height for each tile and no other, and nothing far outside them
			var m: Node3D = BM.model(def, {"lv": 9, "team": 0, "path": "A", "classic": art})
			var bare := 1 if Lent.building(def.id) != "" else 0   # a borrowed model may leave a tile free (docs/building-models.md)
			ok.call(m.get_meta("tops").size() in [n, n - bare] and m.get_meta("top") > 0.4, "%s: its model stands on its tiles" % def.id)
			var box: AABB = m.get_node("Model/Still").mesh.get_aabb()
			ok.call(absf(box.position.x) <= def.w / 2.0 + 0.35 and box.end.x <= def.w / 2.0 + 0.35 and absf(box.position.z) <= def.h / 2.0 + 0.35 and box.end.z <= def.h / 2.0 + 0.35, "%s: its model keeps to its box (%s)" % [def.id, box])
			m.free()
			ok.call(BM.model(def, {"lv": 1, "team": 0, "classic": art}).get_node_or_null("Trim") == null, "%s: level 1 is plain" % def.id)
			# the level trim: over the building's own tiles whichever way it is turned, something new at every step, two draws at most
			for lv in range(2, 10):
				var t: MeshInstance3D = BM.model(def, {"lv": lv, "team": 0, "rot": lv % 4, "path": "" if lv < 4 else ["A", "B"][lv % 2], "classic": art}).get_node("Trim")
				var solid: PackedVector3Array = t.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
				var hw: float = (def.w if lv % 2 == 0 else def.h) / 2.0 + 0.03; var hh: float = (def.h if lv % 2 == 0 else def.w) / 2.0 + 0.03
				var over := false
				for v in solid: if absf(v.x) > hw or absf(v.z) > hh or v.y < 0.0: over = true
				ok.call(not over and t.mesh.get_surface_count() <= 2, "%s: its level %d trim keeps to its tiles" % [def.id, lv])
	var setup: Dictionary = Ctl.sample_setup(3).duplicate(true)
	setup.playerIds = ["e_light", "de_earth", "h_storm", "d_storm", "de_frost", "o_storm"]
	var c = Ctl.new()
	c.start(setup, {"record": {}})
	var s = c.side()
	s.gold = 1e6
	for y in 8:
		for x in 8: s.unlocked[Vector2i(x, y)] = true
	c.pick_card("de_earth"); c.turn()
	ok.call(c.rot == 0 and not c.strip().turnable, "a single tile has no Turn")
	c.pick_card("e_light")
	ok.call(c.place_at(Vector2i(1, 1)) and s.cells.size() == 7, "the Moonwell covers 7 tiles")
	c.pick_card("de_earth")
	ok.call(c.anchor_for(2, 2) == Vector2i(-99, -99), "a tap on the Moonwell itself places nothing")
	c.cell_tap(1, 1)
	ok.call(s.placed.size() == 2 and Sim.neighbors(s, s.placed[1]).size() == 1, "a Gargoyle Perch stands in the Moonwell's open corner and touches it")
	c.deselect(); c.select_building(s.placed[0].uid)
	ok.call(c.sel_uid == s.placed[0].uid, "selecting the Moonwell doesn't pick what stands in its corner")
	c.pick_card("h_storm")
	for t in 5:
		ok.call(c.rot == t % 4, "Turn goes through all four ways and round again")
		if t < 4: c.turn()
	c.turn(); c.turn()
	# the horseshoe turned half round (###/#.#): its middle tile goes under the tap first, then the next nearest
	ok.call(c.anchor_for(5, 4) == Vector2i(4, 4), "a tap puts the tile nearest the shape's middle there")
	c.cell_tap(5, 4)
	ok.call(s.placed.size() == 3 and s.placed[2].rot == 2 and s.cells.get(Vector2i(4, 5)) == s.placed[2].uid and not s.cells.has(Vector2i(5, 5)), "the horseshoe is placed turned, its notch open")
	c.pick_card("d_storm"); c.cell_tap(5, 5)
	ok.call(s.placed.size() == 4 and Sim.auraTouch(s, s.placed[3]).has(s.placed[2]), "a Lightning Rod in the notch touches it")
	c.pick_card("de_frost"); c.turn(); c.turn()
	ok.call(c.rot == 0, "a straight row has two ways round")
	var snap: Dictionary = JSON.parse_string(JSON.stringify(Sim.snapshot(s)))
	var c2 = Ctl.new()
	c2.start(setup, {})
	Sim.setBase(c2.st, 0, snap)
	ok.call(JSON.stringify(Sim.snapshot(c2.side())) == JSON.stringify(Sim.snapshot(s)) and c2.side().cells.size() == s.cells.size() and c2.side().placed[2].rot == 2, "a recorded base comes back the same, turns included")
	ok.call(Ctl.net_args_ok("place", ["h_storm", 0, 0, 3]) and Ctl.net_args_ok("place", ["h_storm", 0, 0, true]) and not Ctl.net_args_ok("place", ["h_storm", 0, 0, 4]) and not Ctl.net_args_ok("place", ["h_storm", 0, 0, -1]), "a co-op message carries 0 to 3 turns")
	Sim.sell(c.st, 0, s.placed[2].uid)
	ok.call(not s.cells.has(Vector2i(4, 4)) and Sim.canPlace(s, GD.DEF.h_storm, 4, 4, 2), "selling frees its tiles")
	setup.opts = setup.get("opts", {}).duplicate(true)
	var p: Dictionary = setup.opts.get("player", {}) if setup.opts.get("player") != null else {}
	p.rules = {"stakes": 1}; p.land = []; setup.opts.player = p
	var c3 = Ctl.new()
	c3.start(setup, {})
	var had: int = c3.side().unlocked.size()
	var at = Sim.Land.spots(Sim.Land.mask(c3.side().unlocked), Sim.Land.offered(c3.side()))[0]
	ok.call(c3.loadout_ids().has(c3.land_id()) or c3.land_id() != "", "a run's battle sells land")
	c3.select_card(c3.land_id())
	while c3.rot != at[3]: c3.turn()
	ok.call(c3.ok_cells().size() > 0 and c3.place_at(Vector2i(at[1], at[2])) and c3.side().unlocked.size() == had + 4, "a piece of land goes down like a building")
	ok.call(c3.side().gold == GD.CFG.startGold, "and with Surveyor's Stakes it is free")
	print("shapes: ", "OK" if bad.is_empty() else "%d wrong" % bad.size())
	return bad.size()
