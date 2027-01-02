# Takes the battle screen's pictures: the build phase, placing with the ghost and its links, the details panel with
# a path choice, combat with a unit's card, overtime, the report, and the Steam Deck size. Started by battle_screen.gd
# when run with --shots <dir> (see its header); --size WxH sets the window first; --ghost takes the placing ghost's
# pictures instead (fits, blocked, turned, touch with its Place button, too dear); --shapes a full base of differently
# shaped, partly turned buildings (alone, one selected, a ghost that fits, one that
# doesn't, the same turned, and the enemy's base in the report); --base the build area in round 5 (a ghost that fits, one that
# doesn't, nothing picked, the first round, the mine close up at levels 0 to 8 with --mine) and --levels the same base with level 3, 6 and 9 pieces and both path standards;
# --gate the last boss's rule, his gate bursting and the report after it (film it with Godot's --write-movie x.avi --fixed-fps 24); --map the minimap: building, a fight (--secs 6,9 into round --round 5), --safe the
# colourblind-safe colours, --twist scorch, --lord the last boss out, --headsman, --coop [--players 2], --film 10 the fight as it runs, for --write-movie; --report the battle report: a win, a loss, many kinds of building (and in co-op with --coop); --rolls a base and its units with rolls from bad to flawless; --types the damage and armor types: cards picked and pointed at, a
# placed building, a unit in combat; --traits buildings found with a trait: their cards, a tooltip, the details, the paths, a unit; --text 1.3 the same with the Extra large text; --match how a building fares against
# the enemies met, and which buildings beat the one pointed at (with --safe, --text and --coop); --riven the mid-run boss's two roads (and in co-op with --coop); --wave Oren's button, ready and used (also with --text and --coop);
# --blade The Golden Blade, from the first round to both sides having it (with --coop);
# --last the warnings before the last round, and a battle it decides (with --coop, --players 4, --twist fog, --lose).
extends Node

const Sim := preload("res://godot/sim/sim.gd")
const EnemyAi := preload("res://godot/sim/enemy_ai.gd")
const GD := preload("res://godot/sim/game_data.gd")
const L := preload("res://godot/battle/battle_lane.gd")

var scr
var ctl
var dir := ""

func _grab(name: String) -> void:   # as it is, mid camera move
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(dir.path_join(name + ".png"))

# The Outpost: a building picked and one not, the base, and fights while nobody, you and the enemy hold it
func _outpost_shots(pre: String) -> void:
	var setup: Dictionary = ctl.setup.duplicate(true)
	setup.opts.twists = ["outpost"]
	if "--coop" in OS.get_cmdline_user_args(): setup.opts["coop"] = [{"ids": ["o_fire", "u_earth", "de_shadow", "e_light"], "enemy": Sim.rollEnemy(31), "player": {}, "foe": {}}]
	scr.start(setup, {"record": {}})
	await _wait(2.0)
	scr.hud.hide_banner()
	for id in ctl.loadout_ids():
		ctl.side().gold = 9000.0; ctl.pick_card(id)
		var cells: Array = ctl.ok_cells().keys()
		if cells.size(): ctl.place_at(ctl.anchor_for(cells[0].x, cells[0].y))
	ctl.deselect(); scr.board.sync(); scr.hud.refresh()
	await _shot(pre + "outpost1_base")
	for want in [true, false]:
		for b in ctl.side().placed: if b.def.kind == "spawner" and (b.ahead > 0) == want: ctl.select_building(b.uid)
		await _wait(0.4)
		await _shot(pre + ("outpost2_picked" if want else "outpost3_not"))
	ctl.deselect(); ctl.start_round()
	await _wait(9.0)
	await _shot(pre + "outpost4_fight")
	for team in 2:
		for guard in 8:
			await _finish_round()
			if ctl.st.phase == "over": return
			if ctl.st.outpost.team == team or guard == 7: break
			ctl.start_round()
		if ctl.st.outpost.team != team: ctl.st.outpost.team = team
		ctl.start_round()
		await _wait(0.55)
		await _shot(pre + "outpost%d_leap" % (5 + team * 2))
		await _wait(5.0); scr.hud.hide_banner()
		await _shot(pre + "outpost%d_held" % (6 + team * 2))

# The Golden Blade: the sword in the lane, somebody taking it, on its way to who killed him, and the build phase after each side has it
func _blade_shots(pre: String) -> void:
	var setup: Dictionary = ctl.setup.duplicate(true)
	setup.opts.twists = ["blade"]
	if "--coop" in OS.get_cmdline_user_args(): setup.opts["coop"] = [{"ids": ["o_fire", "u_earth", "de_shadow", "e_light"], "enemy": Sim.rollEnemy(31), "player": {}, "foe": {}}]
	scr.start(setup, {"record": {}})
	await _wait(2.0)
	scr.hud.hide_banner()
	await _shot(pre + "blade1_build")
	_bot(); ctl.start_round()
	var b: Dictionary = ctl.st.blade
	var got := {}
	for i in 1200:
		if ctl.st.phase == "over" or got.size() == 5: break
		if ctl.st.phase == "build":
			if b.own >= 0 and not got.has("own%d" % b.own):
				got["own%d" % b.own] = true
				await _wait(1.2); scr.hud.hide_banner()
				if b.own == 0: ctl.select_building(ctl.bringer().uid)
				await _wait(0.4)
				await _shot(pre + "blade%d_mine" % (4 + b.own)); ctl.deselect()
			_bot(); ctl.start_round(); await _wait(0.5); await _grab(pre + "blade6_comes"); scr.hud.hide_banner()
		var was: int = b.hands
		await _wait(0.1)
		if b.hands > was and b.hands > 1 and not got.has("fly"): await _wait(0.1); got.fly = true; await _grab(pre + "blade3_flies")
		elif b.by != null and not got.has("by%d" % b.by.side) and ctl.st.t > 3.0:
			got["by%d" % b.by.side] = true; await _wait(0.7); await _grab(pre + "blade2_held%d" % (b.by.side if b.by != null else 9))

# Split Lane: a card in hand, a building selected, the base with both roads, and the view turned
func _riven_shots(pre: String) -> void:
	var setup: Dictionary = ctl.setup.duplicate(true)
	setup.opts.twists = ["riven"]
	setup.enemy.name = GD.RUN.NAMES.midboss
	if "--coop" in OS.get_cmdline_user_args(): setup.opts["coop"] = [{"ids": ["o_fire", "u_earth", "de_shadow", "e_light"], "enemy": Sim.rollEnemy(31), "player": {}, "foe": {}}]
	scr.start(setup, {"record": {}})
	await _wait(1.5)
	scr.hud.hide_banner()
	ctl.side().gold = 9000.0
	var put := func(id: String, road: int) -> void:
		ctl.pick_card(id)
		if road >= 0: ctl.set_road(road)
		var cells: Array = ctl.ok_cells().keys()
		if cells.size(): ctl.place_at(ctl.anchor_for(cells[0].x, cells[0].y))
	var ids: Array = ctl.loadout_ids()
	put.call(ids[0], 0)
	ctl.pick_card(ids[1])
	var free: Array = ctl.ok_cells().keys()
	scr.board.set_hover(free[free.size() / 2])
	await _shot(pre + "riven1_placing")
	ctl.stop_placing(); scr.board.set_hover(Vector2i(-1, -1))
	await _finish_round_from_build()
	for id in ctl.loadout_ids(): ctl.side().gold = 9000.0; put.call(id, -1)
	for i in ctl.side().placed.size(): ctl.side().placed[i].strip = i % 2
	ctl.deselect(); scr.board.sync(); scr.hud.refresh()
	await _wait(1.0)
	scr.hud.hide_banner()
	await _shot(pre + "riven2_base")
	for b in ctl.side().placed: if b.def.kind == "spawner" and b.strip == 1: ctl.select_building(b.uid)
	await _wait(0.3)
	await _shot(pre + "riven3_selected")
	scr.view.camera.turn = PI
	await _shot(pre + "riven4_turned")
	scr.view.camera.turn = 0.0
	ctl.deselect(); ctl.start_round()
	await _wait(9.0)
	await _shot(pre + "riven5_fight")

# the build phase of the rounds with a warning, a fight in one of them, and the end
func _last_shots(pre: String, args: Array) -> void:
	var setup: Dictionary = ctl.setup.duplicate(true)
	if "--coop" in args:
		setup.opts["coop"] = []
		for k in int(args[args.find("--players") + 1] if "--players" in args else "2") - 1:
			setup.opts.coop.append({"ids": ["o_fire", "u_earth", "de_shadow", "e_light"], "enemy": Sim.rollEnemy(31 + k), "player": {}, "foe": {}})
	if "--twist" in args: setup.opts["twists"] = [args[args.find("--twist") + 1]]
	scr.start(setup, {"record": {}})
	await _wait(1.0)
	var s = ctl.st.sides
	for i in 2: s[i].towerDmgBonus = -1000.0
	for r in 4:
		for x in s: if x.team == 0: x.gold = 7000.0; EnemyAi.aiBuildOne(ctl.st, x.idx)
		for i in 2: s[i].towerHp = 1e9
		await _finish_round_from_build()
	for x in s: if x.team == 0: EnemyAi.aiBuildOne(ctl.st, x.idx)
	var life := [0.75, 0.6] if not "--lose" in args else [0.41, 0.6]
	var hold := func(): for i in 2: s[i].towerHp = s[i].towerMaxHp * life[i]
	var play_out := func():
		if ctl.st.phase == "build": ctl.start_round()
		while ctl.st.phase == "combat":   # a volley in overtime would fell a tower
			for i in 2: s[i].towerHp = 1e9
			if ctl.st.t > Sim.C("roundTime") - 0.1:
				hold.call(); ctl.st.shots.clear()
				for u in ctl.st.units: u.cd = 1.0
			Sim.tick(ctl.st, Sim.C("dt"))
		ctl._check_phase()
	for r in [21, 26, 28, 29, 30]:
		if ctl.st.round != r: ctl.st.round = r - 1; play_out.call()
		hold.call()
		ctl.deselect(); scr.board.sync(); scr.hud.refresh()
		await _wait(0.8)
		await _shot(pre + "last_%d_build" % r)
		if not r in [28, 30]: continue
		ctl.start_round()
		for u in ctl.st.units: u.dmg = 1.0
		await _wait(0.6)
		await _shot(pre + "last_%d_banner" % r)
		while ctl.st.phase == "combat" and ctl.st.t < 9.0:
			for i in 2: s[i].towerHp = 1e9
			Sim.tick(ctl.st, Sim.C("dt"))
		hold.call()
		await _wait(0.5)
		scr.hud.hide_banner()
		await _shot(pre + "last_%d_fight" % r)
		play_out.call()
	await _wait(0.4)
	await _shot(pre + "last_over")
	await _wait(3.4)
	await _shot(pre + "last_report")

func _finish_round_from_build() -> void:
	ctl.start_round()
	while ctl.st.phase == "combat": Sim.tick(ctl.st, Sim.C("dt"))
	ctl._check_phase()

func _gate_shots(pre: String) -> void:
	var setup: Dictionary = ctl.setup.duplicate(true)
	setup.opts.enemy = {"rules": {"warlord": true, "laststand": true}}
	setup.enemy.name = GD.SUMMONS.warlord.name
	scr.start(setup, {"record": {}})
	await _wait(1.0)
	await _grab(pre + "gate0_start")
	var me = ctl.st.sides[0]
	me.gold = 20000.0
	for e in [["h_fire", 1, 2], ["o_earth", 3, 3], ["e_earth", 2, 1], ["d_frost", 4, 2]]:
		for at in [Vector2i(e[1], e[2])] + me.unlocked.keys():
			if ctl.loadout_ids().has(e[0]) and Sim.canPlace(me, GD.DEF[e[0]], at.x, at.y): ctl.pick_card(e[0]); ctl.place_at(at); break
	for i in 2: Sim.upgrade(ctl.st, 0, me.placed[0].uid, "A")
	me.gold = 1200.0
	ctl.deselect(); scr.board.sync(); scr.hud.refresh()
	await _wait(1.0)
	ctl.start_round()
	await _wait(5.0)
	await _grab(pre + "gate1_fight")
	me.placed[0].dmgDone += 5000.0; me.placed[0].kills += 21
	var foe = ctl.st.sides[1]
	foe.placed[0].dmgDone += 3000.0
	foe.towerHp = foe.towerMaxHp * float(GD.CFG.gateAt) - 1.0
	await _wait(1.6)
	await _grab(pre + "gate2_bursts")
	await _wait(4.5)
	await _grab(pre + "gate3_after")
	ctl.st.lord.dmgDone = 1800.0
	ctl.st.phase = "over"; ctl.st.winner = 0
	await _wait(5.0)
	await _grab(pre + "gate4_report")

func run(s, out_dir: String, args: Array) -> void:
	scr = s; ctl = s.ctl; dir = out_dir
	DirAccess.make_dir_recursive_absolute(dir)
	var i := args.find("--size")
	if i >= 0:
		var p: PackedStringArray = str(args[i + 1]).split("x")
		get_window().size = Vector2i(int(p[0]), int(p[1]))
		await _wait(0.5)
		var setup: Dictionary = ctl.setup
		scr.start(setup, {"record": {}})
	var deck := get_window().size.x <= 1400
	var pre := "deck_" if deck else ""
	await _wait(2.5)       # the cards' pictures render
	scr.hud.hide_banner()
	if "--ghost" in args:
		await _ghost_shots(pre)
		return
	if "--last" in args:
		await _last_shots(pre, args)
		return
	if "--outpost" in args:
		await _outpost_shots(pre)
		return
	if "--blade" in args:
		await _blade_shots(pre)
		return
	if "--riven" in args:
		await _riven_shots(pre)
		return
	if "--types" in args:
		if "--text" in args: scr.set_access({"text": float(args[args.find("--text") + 1])}); pre += "text_"
		await _type_shots(pre)
		return
	if "--traits" in args:
		if "--text" in args: scr.set_access({"text": float(args[args.find("--text") + 1])}); pre += "text_"
		await _trait_shots(pre)
		return
	if "--match" in args:
		await _match_shots(pre, args)
		return
	if "--gate" in args:
		await _gate_shots(pre)
		return
	if "--map" in args:
		await _map_shots(pre, args)
		return
	if "--damage" in args:
		await _damage_shots(pre, args)
		return
	if "--report" in args:
		if "--text" in args: scr.set_access({"text": float(args[args.find("--text") + 1])}); pre += "text_"
		if "--safe" in args: scr.set_access({"colorblind": true}); pre += "safe_"
		await _report_shots(pre, args)
		return
	if "--rolls" in args:
		await _roll_shots(pre)
		return
	if "--trait-fight" in args:
		await _trait_fight(pre, args)
		return
	if "--base" in args:
		await _base_shots(pre, args)
		return
	if "--shapes" in args:
		await _shape_shots(pre, "--levels" in args)
		return
	# 1. the build phase: Ember Range picked, its ghost over the board
	ctl.pick_card("h_fire")
	scr.board.set_hover(Vector2i(1, 2))
	await _shot(pre + "01_build")
	if deck:
		await _deck_rest(pre)
		return
	# 2. placing: Heartwood Grove placed, Grunt Warrens' ghost beside it (an aura line)
	ctl.pick_card("e_earth"); ctl.cell_tap(2, 3)
	ctl.pick_card("o_earth")
	scr.board.set_hover(Vector2i(4, 3))
	await _shot(pre + "02_placing")
	ctl.cell_tap(4, 3)
	# two rounds, then Ember Range (arrived at level 3) asks for its path at the next upgrade
	await _round(true)
	ctl.pick_card("h_fire"); ctl.cell_tap(1, 2)
	await _round(true)
	var ember = null
	for b in ctl.side().placed:
		if b.def.id == "h_fire": ember = b
	if ember != null: ctl.select_building(ember.uid)
	scr.board.set_hover(Vector2i(-1, -1))
	scr.hud.hide_banner()
	await _shot(pre + "03_path_choice")
	ctl.path_button("B")
	await _wait(0.6)
	await _shot(pre + "03b_path_picked")
	# 3. combat: the round's banner as it starts, then twelve seconds in with a unit picked
	ctl.start_round()
	await _wait(0.5)
	await _shot(pre + "03c_round_banner")
	await _run_to(11.0)
	ctl.next_unit()
	scr.hud.hide_banner()
	await _shot(pre + "04_combat")
	await _ability_shots(pre)
	# 4. on to overtime (round 8), building as it goes
	while ctl.st.phase != "over" and ctl.st.round < 8:
		await _finish_round()
		if ctl.st.phase == "build": _bot(); ctl.start_round()
	if ctl.st.phase == "combat":
		await _run_to(9.0)
		ctl.next_unit()
		await _wait(0.3)
		await _shot(pre + "05_overtime")
	# 5. to the end and the report
	var guard := 0
	while ctl.st.phase != "over" and guard < 30:
		guard += 1
		await _finish_round()
		if ctl.st.phase == "build": _bot(); ctl.start_round()
	await _wait(3.4)
	await _shot(pre + "06_report")

# the placing ghost: Heartwood Grove placed, then Grunt Warrens' ghost beside it (fits, with its aura
# line), over the Grove (blocked), turned, put down by a touch (the Place button), and with too little gold
func _ghost_shots(pre: String) -> void:
	var b = scr.board
	ctl.pick_card("e_earth"); ctl.cell_tap(2, 3); ctl.deselect()
	ctl.pick_card("o_earth")
	b.set_pointer(Vector2(4.4, 3.6))
	await _wait(0.6)
	await _shot(pre + "ghost_01_fits")
	b.set_pointer(Vector2(2.6, 3.5))
	await _wait(0.5)
	await _shot(pre + "ghost_02_blocked")
	var turnable := ""
	for id in ctl.loadout_ids():
		var d: Dictionary = GD.DEF[id]
		if int(d.w) != int(d.h): turnable = id; break
	if turnable != "":
		ctl.pick_card(turnable)
		b.set_pointer(Vector2(4.5, 2.5))
		await _wait(0.5)
		await _shot(pre + "ghost_03_before_turn")
		ctl.turn()
		await _wait(0.6)
		await _shot(pre + "ghost_03_turned")
	ctl.pick_card("o_earth")
	scr._touch = true; scr.hud.touch_mode = true; scr._touch_ghost = true; scr.hud._prompts_refresh()
	b.set_pointer(Vector2(3.5, 4.5))
	await _wait(0.6)
	await _shot(pre + "ghost_04_touch")
	scr._touch = false; scr.hud.touch_mode = false; scr._touch_ghost = false; scr.hud._prompts_refresh()
	ctl.side().gold = 0
	ctl.pick_card("o_earth")
	b.set_pointer(Vector2(4.4, 3.6))
	await _wait(0.5)
	await _shot(pre + "ghost_05_poor")

# [building, x, y, turns, level, harvest, path]: turned T, L, U and block shapes, packed
const SHAPED := [["e_light", 0, 0, 0, 1, 0], ["de_storm", 3, 0, 1, 1, 0], ["h_light", 5, 0, 2, 1, 0], ["h_storm", 6, 1, 3, 1, 0], ["o_shadow", 4, 2, 1, 1, 0], ["de_light", 0, 3, 1, 1, 0], ["e_fire", 1, 4, 1, 1, 0], ["de_earth", 0, 0, 0, 1, 0]]
func _shape_shots(pre: String, levels: bool) -> void:
	var s = ctl.side()
	for y in int(Sim.C("gridH")):
		for x in int(Sim.C("gridW")): s.unlocked[Vector2i(x, y)] = true
	var base := []
	for i in SHAPED.size():
		var e: Array = SHAPED[i].duplicate()
		if levels: e[4] = [3, 5, 9, 6, 9, 2, 3, 6][i]; e.append("A" if i % 2 else "B")
		if Sim.canPlace(s, GD.DEF[e[0]], e[1], e[2], e[3]): base.append(e); Sim.setBase(ctl.st, 0, {"b": base})
		else: print("no room for ", e)
	s.gold = 50000.0
	ctl.deselect()
	scr.board.quiet = true
	scr.board.sync()
	scr.board.quiet = false
	var cam = scr.view.camera
	await _wait(0.8)
	await _shot(pre + "shapes_01_base")
	var hit := 0
	for b in s.placed: # a click on some tile of each building finds it
		var seen := false
		for c in Sim.tilesOf(b): seen = seen or scr.board.building_at(cam, scr.board.cell_screen(cam, c)) == b.uid
		if seen: hit += 1
		else: print("no tile of ", b.def.name, " finds it")
	print("clicks that find their building: %d of %d" % [hit, s.placed.size()])
	for i in [0, 4]:
		ctl.select_building(s.placed[i].uid)
		await _wait(0.4)
		await _shot(pre + "shapes_02_selected_" + s.placed[i].def.id)
	ctl.deselect()
	if levels: return
	Sim.setBase(ctl.st, 0, {"b": base.slice(0, 5)})
	ctl.pick_card("o_earth"); scr.board.sync()
	for k in 4:
		scr.board.set_pointer(Vector2(5.5, 1.5))
		await _wait(0.6)
		await _shot(pre + "shapes_03_ghost_turn%d" % k)
		ctl.turn()
	scr.board.set_pointer(Vector2(3.5, 1.5))
	await _wait(0.6)
	await _shot(pre + "shapes_04_ghost_blocked")
	# the enemy's base in the report
	ctl.deselect()
	Sim.setBase(ctl.st, 1, {"b": base})
	ctl.quit_battle()
	await _wait(3.4)
	await _shot(pre + "shapes_05_report")

# --damage: the army bar and the top units through a round and beside a selected building after it (--safe, --text 1.3, --coop, --many)
func _damage_shots(pre: String, args: Array) -> void:
	var setup: Dictionary = ctl.setup.duplicate(true)
	if "--coop" in args: setup.opts["coop"] = [{"ids": ["o_fire", "u_earth", "de_shadow", "e_light", "o_frost", "h_storm"], "enemy": Sim.rollEnemy(31), "player": {}, "foe": {}}]
	scr.start(setup, {"record": {}})
	scr.set_access({"colorblind": "--safe" in args, "text": float(_arg(args, "--text", "1"))})
	await _wait(1.0)
	scr.hud.hide_banner()
	ctl.st.round = 5
	for s in ctl.st.sides: s.gold = 1e6
	for side in [0, 1]:   # five buildings each, or as many as there is room for
		var s = ctl.st.sides[side]
		for at in GD.START_CELLS + GD.UNLOCK_ORDER: s.unlocked[at] = true
		var base := []
		for id in (["h_fire", "o_earth", "e_fire", "u_earth", "h_storm", "o_fire", "de_storm", "e_light", "o_light", "b_storm", "u_storm"] if side == 0 else ["o_storm", "de_shadow", "u_earth", "d_frost", "h_earth", "o_frost", "e_earth", "de_fire", "u_frost"]):
			if base.size() == 5 and not "--many" in args: break
			if not s.loadout.has(GD.DEF[id]): s.loadout.append(GD.DEF[id])
			for at in GD.START_CELLS + GD.UNLOCK_ORDER:
				if GD.DEF.has(id) and Sim.canPlace(s, GD.DEF[id], at.x, at.y): base.append([id, at.x, at.y, 0, 2 + base.size() % 2, 0]); Sim.setBase(ctl.st, side, {"b": base}); break
	for s in ctl.st.sides: s.towerHp = s.towerMaxHp; s.gold = 600.0
	scr.board.quiet = true; scr.board.sync(); scr.board.quiet = false
	await _wait(2.0)
	ctl.start_round()
	scr.hud.hide_banner()
	for t in [6.0, 9.0]:
		await _run_to(t)
		await _wait(1.2)
		scr.hud.hide_banner()
		await _shot(pre + "damage_%d" % int(t))
	scr.hud.damage._hits[1].mouse_entered.emit()
	await _wait(0.2)
	await _shot(pre + "damage_tip")
	scr.hud.damage._hits[1].mouse_exited.emit()
	while ctl.st.phase == "combat": ctl.advance(0.5); await get_tree().process_frame
	await _wait(1.0)
	scr.hud.hide_banner()
	for i in [0, 2]:
		ctl.select_building(ctl.side().placed[i].uid)
		await _wait(0.6)
		await _shot(pre + "damage_last%d" % i)

func _match_shots(pre: String, args: Array) -> void:
	scr.set_access({"text": float(_arg(args, "--text", "1.0")), "colorblind": "--safe" in args})
	if "--text" in args: pre += "text_"
	if "--safe" in args: pre += "safe_"
	if "--coop" in args:
		pre += "coop_"
		var setup: Dictionary = ctl.setup.duplicate(true)
		setup.opts["coop"] = [{"ids": ["o_fire", "u_earth", "de_shadow", "e_light", "o_frost", "h_storm"], "enemy": Sim.rollEnemy(31), "player": {}, "foe": {}}]
		scr.start(setup, {"record": {}})
	await _wait(1.5)
	for i in 4:
		_bot(); await _round(true)
	ctl.deselect(); scr.hud.hide_banner()
	ctl.side().gold = 9000.0; scr.hud.refresh()
	await _wait(0.5)
	await _shot(pre + "match_0_nothing")
	var spawner = null
	for b in ctl.side().placed: if b.def.kind == "spawner": spawner = b
	ctl.select_building(spawner.uid)
	await _wait(0.4)
	await _shot(pre + "match_1_building")
	ctl.deselect()
	var id := ""
	for d in ctl.side().loadout: if d.get("unit") != null and scr.hud.cards[d.id].button.is_inside_tree(): id = d.id
	scr.hud._show_tip(scr.hud.cards[id].button)
	await _wait(0.3)
	await _shot(pre + "match_2_card")
	scr.hud._hide_tip(scr.hud.cards[id].button)
	for k in scr.hud.scouting._foes().size():
		var row: Control = scr.hud.scouting._foes()[k]
		row.mouse_entered.emit()
		await _wait(0.3)
		await _shot(pre + "match_3_enemy%d" % k)
		row.mouse_exited.emit()
	ctl.start_round()
	await _run_to(8.0)
	scr.hud.hide_banner()
	for u in ctl.st.units: if u.side == 1 and not u.dead: ctl.select_unit(u.id); break
	await _wait(0.4)
	await _shot(pre + "match_4_combat")

# every damage and armor type among the cards; the longest unit names; a placed building; a unit in combat
const TYPED := ["u_storm", "h_earth", "e_fire", "de_storm", "d_fire", "o_light", "h_light", "e_earth"]
func _type_shots(pre: String) -> void:
	var setup: Dictionary = ctl.setup.duplicate()
	setup.playerIds = TYPED.filter(func(id): return GD.DEF.has(id))
	scr.start(setup, {"record": {}})
	var s = ctl.side()
	s.gold = 9000.0
	await _wait(2.0)
	scr.hud.hide_banner()
	await _shot(pre + "types_0_cards")
	for id in setup.playerIds:
		ctl.pick_card(id)
		if id == setup.playerIds[1]: scr.hud._show_tip(scr.hud.cards[id].button)
		await _wait(0.2)
		await _shot(pre + "types_1_card_" + id)
		scr.hud._hide_tip(scr.hud.cards[id].button)
	Sim.setBase(ctl.st, 0, {"b": MIDGAME})
	scr.board.quiet = true; scr.board.sync(); scr.board.quiet = false
	ctl.select_building(s.placed[0].uid)
	await _wait(0.4)
	await _shot(pre + "types_2_placed")
	ctl.deselect()
	ctl.start_round()
	await _run_to(9.0)
	ctl.next_unit()
	scr.hud.hide_banner()
	await _shot(pre + "types_3_unit")

const TRAITS := [["h_frost", "thorns"], ["d_frost", "shielded"], ["h_storm", "volatile"], ["o_shadow", "freezing"], ["d_fire", "vampiric"], ["h_shadow", "splitting"]]
func _trait_shots(pre: String) -> void:
	var Run := load("res://godot/run/run.gd")
	var defs := TRAITS.map(func(x): return Run.offerDef(x[0], [0, 5, 0] + ([x[1]] if x[1] != "" else [])))
	var setup: Dictionary = ctl.setup.duplicate()
	setup.playerIds = defs.map(func(d): return d.id)
	setup.opts = setup.opts.merged({"player": setup.opts.player.merged({"head": {defs[2].id: 2}}, true)}, true)   # one with a head start
	scr.start(setup, {"record": {}})
	var s = ctl.side()
	s.gold = 9000.0
	await _wait(3.0)
	scr.hud.hide_banner()
	ctl.pick_card(defs[0].id)
	scr.hud._show_tip(scr.hud.cards[defs[0].id].button)
	await _wait(0.3)
	await _shot(pre + "traits_1_card")
	scr.hud._hide_tip(scr.hud.cards[defs[0].id].button)
	Sim.setBase(ctl.st, 0, {"b": MIDGAME})
	for b in s.placed:
		for d in defs: if d.base == Sim.base_id(b.def): b.def = d
	scr.board.quiet = true; scr.board.sync(); scr.board.quiet = false
	for b in s.placed:
		if b.def.get("trait", "") == "volatile": ctl.select_building(b.uid)
	await _wait(0.4)
	await _shot(pre + "traits_2_placed")
	for b in s.placed:
		if b.def.get("trait", "") == "volatile": b.level = 3
	scr.hud.refresh()
	await _wait(0.3)
	await _shot(pre + "traits_3_path")
	ctl.deselect()
	ctl.start_round()
	await _run_to(7.0)
	for u in ctl.st.units:
		if u.side == 0 and not u.dead and u.traits.has("volatile"): ctl.select_unit(u.id)
	scr.hud.hide_banner()
	await _wait(0.3)
	await _shot(pre + "traits_4_unit")

# the build area: a base in round 5, some tiles still closed, the next ones staked out, the gold mine at level 3
const MIDGAME := [["h_storm", 1, 1, 0, 2, 0], ["de_light", 4, 1, 1, 3, 0], ["d_frost", 1, 3, 2, 1, 0], ["o_shadow", 2, 4, 0, 2, 0]]
func _arg(args: Array, k: String, d: String) -> String:
	return str(args[args.find(k) + 1]) if k in args else d

# --map: the whole screen, and the minimap cut out of it at three times its size
const MAP_BASE := [["h_storm", 1, 1, 0, 3, 0], ["de_light", 4, 1, 1, 4, 0], ["e_frost", 1, 4, 0, 3, 0], ["b_storm", 3, 4, 0, 3, 0], ["h_fire", 5, 4, 0, 4, 0], ["e_fire", 3, 0, 0, 4, 0], ["o_storm", 0, 5, 0, 4, 0], ["o_earth", 3, 5, 0, 4, 0]]
func _map_shot(n: String) -> void:
	await _shot(n)
	var img := Image.load_from_file(dir.path_join(n + ".png"))
	var r: Rect2 = scr.hud.map_panel.get_global_rect()
	var on := Vector2(img.get_size()) / get_viewport().get_visible_rect().size
	var cut := img.get_region(Rect2i(r.position * on, r.size * on))
	cut.save_png(dir.path_join(n + "_map1x.png"))
	cut.resize(cut.get_width() * 3, cut.get_height() * 3, Image.INTERPOLATE_NEAREST)
	cut.save_png(dir.path_join(n + "_map.png"))

func _map_shots(pre: String, args: Array) -> void:
	var setup: Dictionary = ctl.setup.duplicate(true)
	setup.enemy.seed = int(_arg(args, "--field", "31"))
	if "--lord" in args: setup.opts.enemy = {"rules": {"warlord": true}}
	if "--twist" in args: setup.opts["twists"] = [_arg(args, "--twist", "scorch")]
	if "--coop" in args: setup.opts["coop"] = range(int(_arg(args, "--players", "2")) - 1).map(func(k): return {"ids": ["o_fire", "u_earth", "de_shadow", "e_light", "o_frost", "h_storm"], "enemy": Sim.rollEnemy(31 + k), "player": {}, "foe": {}})
	scr.start(setup, {"record": {}})
	if "--safe" in args: scr.set_access({"colorblind": true})
	await _wait(1.5)
	scr.hud.hide_banner()
	await _map_shot(pre + "map_0_start")
	ctl.st.round = int(_arg(args, "--round", "5"))
	for side in [0, 1]:
		var s = ctl.st.sides[side]
		for i in GD.UNLOCK_ORDER.size(): if i < 34: s.unlocked[GD.UNLOCK_ORDER[i]] = true
		var base := []
		for e in MAP_BASE:
			if Sim.canPlace(s, GD.DEF[e[0]], e[1], e[2], e[3]): base.append(e); Sim.setBase(ctl.st, side, {"b": base})
		s.mine = 3
		for b in s.placed: b.level = int(_arg(args, "--level", "6"))
	ctl.st.sides[0].towerHp *= 0.7
	ctl.st.sides[1].towerHp *= 0.35
	ctl.deselect()
	scr.board.quiet = true; scr.board.sync(); scr.board.quiet = false
	await _wait(1.6)
	await _map_shot(pre + "map_1_build")
	if "--headsman" in args: ctl.st.sides[1].rules["headsman"] = 1500.0; ctl.st.round = int(Sim.C("headsmanRound"))
	ctl.start_round()
	for i in int(_arg(args, "--crowd", "0")):      # a big fight: more of everything, spread along the lane
		for side in [0, 1]:
			for b in ctl.st.sides[side].placed:
				var had: int = ctl.st.units.size()
				Sim.spawnBuilding(ctl.st, side, b)
				for k in range(had, ctl.st.units.size()):
					var u = ctl.st.units[k]
					u.pos = (8.0 + 34.0 * fposmod(k * 0.618, 1.0)) if side == 0 else (92.0 - 34.0 * fposmod(k * 0.618, 1.0))
	if "--film" in args:      # nothing but the fight, for Godot's --write-movie
		scr.hud.hide_banner()
		await _wait(float(_arg(args, "--film", "10")))
		return
	for t in _arg(args, "--secs", "6,9").split(","):
		await _run_to(float(t))
		scr.hud.hide_banner()
		if t == "9": ctl.next_unit()
		if "--lord" in args and ctl.st.get("lord") == null: ctl.st.sides[1].towerHp = ctl.st.sides[1].towerMaxHp * float(GD.CFG.gateAt) - 1.0
		await _map_shot(pre + "map_2_fight_%ss" % t)
	print("units ", ctl.st.units.size())

# --report: a few rounds fought for real, then the report as won and as lost; then a base of many kinds, with copies
const MANY := ["h_fire", "o_earth", "d_frost", "e_light", "u_storm", "de_storm", "e_earth", "h_light", "d_fire", "o_shadow", "de_light", "u_earth", "h_shadow", "e_frost"]
func _report_shots(pre: String, args: Array) -> void:
	for how in ["won", "lost", "many"]:
		var setup: Dictionary = ctl.setup.duplicate(true)
		if how == "many": setup.playerIds = MANY.filter(func(id): return GD.DEF.has(id))
		if "--coop" in args: setup.opts["coop"] = [{"ids": ["o_fire", "u_earth", "de_shadow", "e_light", "o_frost", "h_storm"], "enemy": Sim.rollEnemy(31), "player": {}, "foe": {}}]; how = "coop_" + how
		scr.start(setup, {"record": {}})
		await _wait(1.0)
		for s in ctl.st.sides:
			s.towerHp *= 5.0; s.towerMaxHp *= 5.0
			s.gold = 30000.0
			for at in GD.UNLOCK_ORDER: s.unlocked[at] = true
			var ids: Array = s.loadout.map(func(d): return d.id)
			for id in ids:
				for at in s.unlocked.keys():
					if Sim.place(ctl.st, s.idx, id, at.x, at.y) != null: break
			for b in s.placed: b.level = 3
		while ctl.st.phase != "over" and ctl.st.round <= 4:
			Sim.startRound(ctl.st)
			while ctl.st.phase == "combat": Sim.tick(ctl.st, Sim.C("dt"))
		if how.ends_with("many"):   # copies
			var s = ctl.side()
			var b = s.placed[0]
			for i in 2:
				var c := Sim.Building.new(); c.def = b.def; c.level = 4 + i; c.path = "AB"[i]; c.dmgDone = 700.0 * (i + 1); c.kills = 3; s.placed.append(c)
			for id in MANY:   # more kinds than fit: the lists scroll
				if s.placed.any(func(x): return x.def.id == id): continue
				var c := Sim.Building.new(); c.def = GD.DEF[id]; c.dmgDone = 90.0 * c.def.cost / 10.0; c.taken = 800.0; c.kills = 2; s.placed.append(c)
		ctl.st.phase = "over"; ctl.st.winner = 1 if how.ends_with("lost") else 0
		var loser = ctl.st.sides[1 - ctl.st.winner]; loser.towerHp = 0.0
		scr.board.sync(); scr.hud.refresh()
		await _wait(4.5)
		await _shot(pre + "report_" + how)
		if how == "lost":   # a controller on a row
			scr.report.find_children("Spot", "Control", true, false)[1].grab_focus()
			await _wait(0.3)
			await _shot(pre + "report_row")
			scr.report.main_btn.grab_focus()

# --rolls: a base whose buildings rolled badly, fairly, masterfully and flawlessly, then their units on the lane
func _roll_shots(pre: String) -> void:
	var Run := load("res://godot/run/run.gd")
	var s = ctl.side(); var cam = scr.view.camera
	ctl.st.round = 5
	for i in 4 * int(Sim.C("unlockPerRound")): s.unlocked[GD.UNLOCK_ORDER[i]] = true
	Sim.setBase(ctl.st, 0, {"b": MIDGAME})
	for b in s.placed:
		b.def = Run.offerDef(b.def.id, {"h_storm": [25, 25], "de_light": [22, 25], "d_frost": [-25, -22], "o_shadow": [25, 22]}[b.def.id])
	s.gold = 4000.0
	scr.board.clear_models(); scr.board.quiet = true; scr.board.sync(); scr.board.quiet = false
	ctl.deselect()
	await _wait(0.6)
	await _shot(pre + "rolls_1_base")
	ctl.select_building(s.placed[0].uid)
	await _wait(0.6)
	await _shot(pre + "rolls_2_picked")
	ctl.deselect()
	ctl.start_round()
	await _wait(5.0)
	scr.hud.hide_banner()
	await _shot(pre + "rolls_3_combat")
	for u in ctl.st.units:
		if u.side == 0 and not u.dead and u.src == s.placed[0].uid:
			ctl.select_unit(u.id)
			cam.zoom = 0.45; cam.centre_on(Vector3(L.wx(u.pos), 0, L.wz(u.lat)))
			break
	await _wait(0.6)
	await _shot(pre + "rolls_4_unit")

# [building, its trait, x, y, turn]
const FOUND := [["h_earth", "shielded"], ["d_earth", "thorns"], ["o_earth", "volatile"], ["h_fire", "freezing"], ["e_frost", "vampiric"], ["h_light", "splitting"], ["e_light", ""]]
func _trait_fight(pre: String, args: Array) -> void:
	var Run := load("res://godot/run/run.gd")
	if "--safe" in args or "--calm" in args: scr.set_access({"colorblind": "--safe" in args, "calm": "--calm" in args}); pre += "safe_"
	var setup: Dictionary = ctl.setup.duplicate(true)
	setup.playerIds = Run.battleDefs(FOUND.filter(func(q): return Run.BASE(q[0]) != null).map(func(q):
		var b = Run.BASE(q[0])
		var e := {"id": q[0], "faction": b.faction, "element": b.element, "roll": [0, 0]}
		if q[1] != "": e.trait = q[1]
		return e)).map(func(d): return d.id)
	scr.start(setup, {"record": {}})
	await _wait(1.0)
	for side in [0, 1]:
		var s = ctl.st.sides[side]; s.gold = 30000.0
		for i in GD.UNLOCK_ORDER.size(): if i < 34: s.unlocked[GD.UNLOCK_ORDER[i]] = true
		for d in s.loadout.duplicate():
			var done := false
			for t in Sim.turns(d):
				for at in s.unlocked.keys(): if not done and Sim.canPlace(s, d, at.x, at.y, t): done = Sim.place(ctl.st, side, d.id, at.x, at.y, t) != null
			if not done: print("no room for ", d.id)
		for b in s.placed: b.level = int(_arg(args, "--level", "1"))
		s.towerHp *= 5.0; s.towerMaxHp *= 5.0; s.gold = 1200.0
	ctl.deselect(); scr.board.quiet = true; scr.board.sync(); scr.board.quiet = false
	ctl.start_round()
	for i in int(_arg(args, "--crowd", "0")):
		for side in [0, 1]:
			for b in ctl.st.sides[side].placed: Sim.spawnBuilding(ctl.st, side, b)
	for t in _arg(args, "--secs", "5,8,10,12").split(","):
		await _run_to(float(t))
		scr.hud.hide_banner()
		await _shot(pre + "traits_%ss" % t)
	for u in ctl.st.units:
		if u.side == 0 and not u.dead and u.traits.has(_arg(args, "--pick", "thorns")):
			ctl.select_unit(u.id); await _wait(0.4); await _shot(pre + "traits_picked")
			if _arg(args, "--pick", "") == "splitting":      # and one of the two it leaves
				Sim.kill(ctl.st, u, null, null); await _wait(1.2)
				var small = ctl.st.units.filter(func(q): return q.piece)
				if small.size(): ctl.select_unit(small[-1].id); await _wait(0.4); await _shot(pre + "traits_piece")
			break
	print("units ", ctl.st.units.size())

func _base_shots(pre: String, args: Array) -> void:
	var s = ctl.side()
	var cam = scr.view.camera
	if "--mine" in args:
		scr.board.calm = true      # no coins flying
		for lv in 9:
			s.mine = lv; scr.board.sync()
			cam.zoom = 0.5; cam.centre_on(scr.board.to_global(Vector3(-5.72, 0.6, 1.0)))
			await _wait(0.25)
			await _shot(pre + "mine_%d" % lv)
		return
	await _shot(pre + "base_00_round1")
	ctl.st.round = 5
	for i in 4 * int(Sim.C("unlockPerRound")): s.unlocked[GD.UNLOCK_ORDER[i]] = true
	var base := []
	for e in MIDGAME:
		if Sim.canPlace(s, GD.DEF[e[0]], e[1], e[2], e[3]): base.append(e); Sim.setBase(ctl.st, 0, {"b": base})
		else: print("no room for ", e)
	s.gold = 4000.0; s.mine = 3
	ctl.deselect()
	scr.board.quiet = true; scr.board.sync(); scr.board.quiet = false
	await _wait(0.5)
	await _shot(pre + "base_01_plain")
	ctl.pick_card("o_earth")
	for k in 4:
		var found := false
		for q in [Vector2(4.5, 4.5), Vector2(5.5, 4.5), Vector2(5.5, 3.5), Vector2(4.5, 3.5)]:
			scr.board.set_pointer(q)
			if scr.board.ghost_fits: found = true; break
		if found: break
		ctl.turn()
	await _wait(0.5)
	await _shot(pre + "base_02_fits")
	scr.board.set_pointer(Vector2(3.5, 2.5))
	await _wait(0.4)
	await _shot(pre + "base_03_blocked")
	# the colourblind-safe colours, then Surveyor's Stakes in round 1 (6 tiles more), then the same base in combat
	scr.set_access({"colorblind": true})
	ctl.deselect(); scr.board.sync()
	await _wait(0.4)
	await _shot(pre + "base_04_safe_colours")
	scr.set_access({"colorblind": false})
	ctl.start_round()
	await _wait(2.5)
	scr.hud.hide_banner()
	cam.look_at_base()
	await _shot(pre + "base_05_combat")
	ctl.quit_battle(); s = ctl.side()
	var setup: Dictionary = ctl.setup
	scr.start(setup, {"record": {}})
	scr.board.sync(); scr.hud.hide_banner()
	await _wait(1.2)

# an ability going off on the lane (its burst and ring, the unit's move), close up with the unit picked; then a unit
# with statuses on it, picked, so the console lists them
const SHOWY := ["consecrate", "challenge", "howl", "quake", "spray", "cinder", "charge", "hook", "breach", "harpoon", "spears", "bristle", "mend", "drain"]
func _ability_shots(pre: String) -> void:
	var cam = scr.view.camera
	var found = null
	var guard := 0
	while found == null and guard < 4:
		guard += 1
		if ctl.st.phase == "build": _bot(); ctl.start_round()
		var seen := {}
		for f in ctl.st.fx: seen[str(f)] = true
		var t0 := Time.get_ticks_msec()
		while ctl.st.phase == "combat" and found == null and Time.get_ticks_msec() - t0 < 60000:
			ctl.advance(0.05)
			for f in ctl.st.fx:
				if f.get("k") == "ab" and not seen.has(str(f)):
					seen[str(f)] = true
					if ctl.st.t < 17.0 and str(f.a) != "cinder" and (str(f.a) in SHOWY or (guard >= 3 and ctl.st.t > 9.0)): found = f; break
			await get_tree().process_frame
		if found == null: await _finish_round()
	if found == null or ctl.st.phase != "combat": return
	if found.get("id") != null: ctl.select_unit(int(found.id))
	cam.zoom = 0.5
	cam.centre_on(Vector3((float(found.pos) - 50.0) * 0.5, 0, float(found.lat) * 0.85))
	scr.hud.hide_banner()
	ctl.paused = true
	for k in 4:
		ctl.paused = false; ctl.advance(0.05); ctl.paused = true
		await get_tree().process_frame
	await _shot(pre + "04b_ability_" + str(found.a))
	# a unit with statuses on it
	var best = null; var bn := 0
	for u in ctl.st.units:
		if u.dead: continue
		var n: int = ctl.statuses(u).size()
		if n > bn: bn = n; best = u
	if best != null:
		ctl.select_unit(int(best.id))
		cam.centre_on(Vector3((float(best.pos) - 50.0) * 0.5, 0, float(best.lat) * 0.85))
		await _wait(0.3)
		await _shot(pre + "04c_unit_statuses")
	ctl.paused = false
	cam.reset_view()

func _deck_rest(pre: String) -> void:
	_bot()
	await _round(true)
	await _round(true)
	var ember = null
	for b in ctl.side().placed:
		if b.def.id == "h_fire": ember = b
	if ember != null:
		ctl.select_building(ember.uid)
		await _shot(pre + "02_path_choice")
		ctl.deselect()
	ctl.start_round()
	await _run_to(10.0)
	ctl.next_unit()
	scr.hud.hide_banner()
	await _shot(pre + "03_combat")
	ctl.quit_battle()
	await _wait(3.4)
	await _shot(pre + "04_report")

# builds a little, like a player would: upgrades, paths, then places what it can afford next to what it has
func _bot() -> void:
	var s = ctl.side()
	for b in s.placed.duplicate():
		ctl.select_building(b.uid)
		var st: Dictionary = ctl.strip()
		if st.mode != "building": continue
		if st.pending: ctl.path_button("A")
		elif st.at_pick and st.can_upgrade: ctl.path_button("A")
		elif st.can_upgrade and b.def.kind == "spawner" and b.level < 5: ctl.upgrade()
	if s.mine < 2: ctl.upgrade_mine()
	for id in ["d_frost", "d_light", "o_earth", "h_shadow", "h_fire"]:
		ctl.pick_card(id)
		var ok: Dictionary = ctl.ok_cells()
		if ok.size():
			var cells: Array = ok.keys()
			cells.sort()
			ctl.cell_tap(cells[0].x, cells[0].y)
	ctl.deselect()

func _round(build_after: bool) -> void:
	ctl.start_round()
	await _finish_round()
	await _wait(0.3)

func _finish_round() -> void:
	while ctl.st.phase == "combat":
		ctl.advance(1.5)
		await get_tree().process_frame

# runs the round on quickly to a little before t, then at its own pace for the last stretch
func _run_to(t: float) -> void:
	while ctl.st.phase == "combat" and ctl.st.t < t - 2.0:
		ctl.advance(0.5)
		await get_tree().process_frame
	var t0 := Time.get_ticks_msec()
	while ctl.st.phase == "combat" and ctl.st.t < t and Time.get_ticks_msec() - t0 < 20000:
		await get_tree().process_frame

func _wait(sec: float) -> void:
	await get_tree().create_timer(sec).timeout

func _shot(name: String) -> void:
	scr.view.camera.snap()
	for k in 4: await get_tree().process_frame
	scr.view.camera.snap()
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	var p := dir.path_join(name + ".png")
	img.save_png(p)
	print("shot ", p, "  round ", ctl.st.round, " ", ctl.st.phase)
