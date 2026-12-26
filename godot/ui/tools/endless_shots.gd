# Screenshots of an Endless run's own things on every screen (not a test): boons in the last boss's reward, in a market and on the top bar, a
# loop's banner on the map, the last boss's pop-up, an upgrade past Perfect, and a battle with very large numbers. Needs a display:
#   xvfb-run -a -s "-screen 0 1920x1080x24" godot --path . --rendering-driver opengl3 --windowed --resolution 1920x1080 \
#     -s godot/ui/tools/endless_shots.gd -- --instant --out /some/dir [--deck] [--text large|xlarge] [--only word,word]
# Saves go to user://endless_shots/ so the player's own saves are untouched.
extends SceneTree

const Run := preload("res://godot/run/run.gd")
const Coop := preload("res://godot/run/coop.gd")
const GD := preload("res://godot/sim/game_data.gd")

var main: Node
var out := "user://endless_shots"
var tail := ""
var only := []

func _init() -> void:
	_go.call_deferred()

func wants(name: String) -> bool: return only.is_empty() or only.any(func(w): return w in name)

func settle(sec := 0.6) -> void:
	for i in 400:
		await process_frame
		if main.pictures.pending() == 0 and i > 6: break
	await create_timer(sec).timeout

func shot(name: String) -> void:
	await RenderingServer.frame_post_draw
	var path := out.path_join("%s%s.png" % [name, tail])
	root.get_texture().get_image().save_png(path)
	print("shot ", path)

# a run in its `loop`-th map with a deck, relics and boons
static func a_run(loop: int, relics: int, boons := {}) -> Dictionary:
	var run := Run.newRun(424242, 0, "magra", true)
	Run.leave(run)
	run.phase = "map"
	run.shop = null
	for id in ["h_fire", "d_frost", "e_storm", "o_earth", "u_shadow", "de_light", "e_light"]: Run.addToPool(run, id)
	for r in GD.RUN.RELICS.slice(0, relics): run.relics.append(r.id)
	for i in loop - 1:
		for row in run.map.floors: run.visited.append(int(row[0].id))
		Run.nextLoop(run)
	run.boons = boons.duplicate()
	run.crowns = 260.0
	return run

# at the first stop of a kind, as if just arrived
static func stand(run: Dictionary, type: String) -> Dictionary:
	run.visited = []
	for row in run.map.floors:
		for n in row:
			if n.type == type or row == run.map.floors.back() and type == "boss":
				run.at = int(n.id); run.visited.append(run.at)
				return n
		run.visited.append(int(row[0].id))
	return {}

func screen(name: String, run: Dictionary) -> void:
	if not wants(name): return
	main.run = run
	main._loop_seen = Run.loopOf(run)
	main.sel_node = null
	main.go()
	await settle()
	await shot(name)

static func boss_offer(run: Dictionary) -> void:
	stand(run, "boss")
	run.phase = "loadout"
	run.inBattle = null
	Run.battleSetup(run, run.pool.map(func(e): return e.key))
	Run.finishBattle(run, true)

func _go() -> void:
	var args := OS.get_cmdline_user_args()
	if "--out" in args: out = args[args.find("--out") + 1]
	if "--only" in args: only = args[args.find("--only") + 1].split(",")
	DirAccess.make_dir_recursive_absolute(out)
	if "--deck" in args:
		tail = "-deck"
		DisplayServer.window_set_size(Vector2i(1280, 800))
		await create_timer(0.5).timeout
	var steam: Node = root.get_node("SteamService")
	steam.save_dir = "user://endless_shots/save"
	steam.local_dir = "user://endless_shots/steam"
	steam.delete_file("run")
	var gs: Node = root.get_node("GameSettings")
	gs.guide.done = true
	if "--text" in args:
		gs.access.text = args[args.find("--text") + 1]
		tail += "-" + gs.access.text
	main = load("res://godot/ui/main.tscn").instantiate()
	main.chronicle.path = "user://endless_shots/chronicle.json"
	root.add_child(main)
	await create_timer(0.3).timeout
	var some := {"vigor": 2, "chest": 1}
	var many := {"vigor": 12, "might": 9, "haste": 4, "chest": 3, "tribute": 10}
	# the last boss's reward: a boon, then a relic, then a building
	var r := a_run(1, 4, some)
	boss_offer(r)
	await screen("reward_boon", r)
	Run.pick(r, "boon", 0)
	await screen("reward_relic", r)
	Run.pick(r, "relic", 0)
	await screen("reward_building", r)
	# markets: a relic or two and a boon; no relics left; Ilvane's, which has one more ware
	for x in [["market", 4, some, "magra"], ["market_no_relics", 99, many, "magra"], ["market_full", 4, {}, "ilvane"]]:
		if not wants(x[0]): continue
		r = a_run(3, x[1], x[2])
		r.commander = x[3]
		stand(r, "shop")
		r.shopsSeen = 2
		r.shop = Run.makeShop(r)
		r.phase = "shop"
		await screen(x[0], r)
		for i in r.shop.items.size():
			if r.shop.items[i].kind == "boon":
				main.screen._shelf.select(main.screen._order.find(i), false)
				await settle(0.3)
				await shot(x[0] + "_boon")
				break
	# the top bar: many boons and relics, a full set of rules; what a boon says
	r = a_run(7, 99, many)
	stand(r, "midboss")
	r.phase = "map"
	if wants("bar"):
		await screen("bar", r)
		main.hud._boons.get_child(1).mouse_entered.emit()
		await settle(0.3)
		await shot("bar_tip")
	# a new loop's banner over its map, with its rule and after the last of them; and the stops' pop-ups
	for x in [["loop", 2, "banner"], ["loop_late", 7, "banner"], ["stop_boss", 6, "boss"], ["stop_boss_no_relics", 4, "boss"], ["stop_elite_no_relics", 3, "elite"]]:
		if not wants(x[0]): continue
		r = a_run(x[1], 99 if "no_relics" in x[0] else 4, some)
		main.run = r
		main.sel_node = null
		main._loop_seen = x[1] - (1 if x[2] == "banner" else 0)
		main.go()
		await settle()
		for row in r.map.floors:
			for n in row:
				if n.type == x[2] and main.sel_node == null: main.screen._scout(n.id)
		await settle()
		await shot(x[0])
		if x[2] == "banner":
			main.top_overlay().close()
	# upgrades past Perfect: the Forge, the camp's, and the window after one
	r = a_run(3, 4, some)
	r.commander = "magra"
	for i in r.pool.size(): if i % 2 == 0: r.pool[i].roll = [25, 25]
	stand(r, "upgrade")
	r.phase = "upgrade"
	await screen("forge", r)
	r.pool.map(func(e): e.roll = [25, 25])
	r.pool[2].head = 2
	r.phase = "camp"
	await screen("camp", r)
	if wants("levels"):
		for k in [r.pool[2].key, r.pool.filter(func(e): return Run.BASE(e.id).kind == "aura")[0].key]:
			r.phase = "upgrade"
			Run.upgradeNode(r, k)
			await screen("levels%d" % r.rerolled.n, r)
			main.top_overlay().close()
			await settle(0.3)
	if wants("coop_loop"):
		var c := Coop.newCoop(77, ["Evan", "Sam", "Kim"], ["magra", "ilvane", "odrane"], true)
		main.run = Coop.view(c, 0)
		for p in 3:
			c.runs[p].phase = "map"
			c.runs[p].shop = null
			for id in ["h_fire", "d_frost", "e_storm"]: Run.addToPool(c.runs[p], id)
		Coop.nextLoop(c)
		c.phase = "vote"
		c.votes = [null, int(c.map.floors[0][0].id), int(c.map.floors[0][1].id)]
		main.coop = load("res://godot/net/coop_session.gd").new()
		main.run = Coop.view(c, 0)
		main._loop_seen = 1
		main.sel_node = null
		main.go()
		await settle()
		await shot("coop_loop")
	if wants("battle"): await battle(a_run(8, 6, many))
	if "real" in only: await late(a_run(4, 6, {"vigor": 4, "might": 5, "haste": 2, "tribute": 2}))
	quit()

# a battle whose units and towers are 30 times as strong: a building picked, a fight with a unit picked, and the report
func battle(r: Dictionary) -> void:
	r.commander = "magra"
	r.pool.map(func(e): e.head = 4)
	r.at = null
	r.visited = []
	Run.travel(r, r.map.floors[0].filter(func(n): return Run.isFight(n))[0].id)
	main.run = r
	main.go()
	for i in 600:
		await process_frame
		if main.battle_node != null and not main.busy: break
	await settle(2.0)
	var scr = main.battle_node
	var ctl = scr.ctl
	scr.hud.hide_banner()
	for s in ctl.st.sides:
		s.edge = 30.0
		s.towerHp = 60000.0; s.towerMaxHp = 60000.0
		s.gold = 50000.0
	for i in 40:
		var ids: Array = ctl.loadout_ids()
		if ids.is_empty(): break
		ctl.pick_card(ids[i % ids.size()])
		var cells: Array = ctl.ok_cells().keys()
		if cells.size(): ctl.cell_tap(cells[0].x, cells[0].y)
	ctl.deselect()
	for b in ctl.side().placed:
		if b.def.get("unit") != null: ctl.sel_uid = b.uid; break
	ctl.changed.emit()
	await settle(1.0)
	await shot("battle_build")
	for guard in 400:
		if ctl.st.phase == "over": break
		if ctl.is_build():
			for b in ctl.side().placed: if load("res://godot/sim/sim.gd").needsPath(b, b.level): load("res://godot/sim/sim.gd").choosePath(ctl.st, ctl.me, b.uid, "A")
			ctl.deselect()
			ctl.start_round()
			if ctl.st.round == 1:
				for i in 3: ctl.advance(2.0)
				if not ctl.st.units.is_empty(): ctl.select_unit(ctl.st.units[0].id)
				await create_timer(1.5).timeout
				scr.hud.hide_banner()
				await shot("battle_fight")
				ctl.select_unit(-1)
				for d in 4: ctl.advance(2.0)
				await create_timer(1.5).timeout
				await shot("battle_damage")
				ctl.st.sides[0].towerHp = 47123.0
		ctl.advance(2.0)
	if scr.report == null: scr._open_report()
	print("over after round ", ctl.st.round)
	await create_timer(1.5).timeout
	await shot("battle_report")

# a real battle of loop 4, built up by the test player for some rounds
func late(r: Dictionary) -> void:
	for e in r.pool: e.merge({"roll": [25, 25], "head": 1})
	r.at = null; r.visited = []
	Run.travel(r, r.map.floors[0].filter(func(n): return Run.isFight(n))[0].id)
	root.scaling_3d_scale = 0.4   # drawn without a graphics card, a frame takes seconds
	main.run = r
	main.go()
	for i in 600:
		await process_frame
		if main.battle_node != null and not main.busy: break
	print("open")
	var scr = main.battle_node
	var ctl = scr.ctl
	var bot = load("res://godot/bots/smart_bot.gd").new({"strong": true})
	bot.path_rand = load("res://godot/bots/value_bot.gd").Rand.new(5)
	for guard in 400:
		if ctl.st.phase == "over" or ctl.st.round > 5: break
		if ctl.is_build():
			bot.build(ctl.st, ctl.st.sides[0].loadout.map(func(d): return d.id))
			ctl.changed.emit()
			if ctl.st.round == 5:
				await settle(1.0); await shot("real_build")
			ctl.start_round()
			if ctl.st.round == 5:
				for i in 5: ctl.advance(2.0)
				await create_timer(1.5).timeout
				scr.hud.hide_banner()
				await shot("real_fight")
				print("units ", ctl.st.units.size(), " towers ", ctl.st.sides[0].towerHp, " ", ctl.st.sides[1].towerHp)
				break
		ctl.advance(2.0)
	print("round ", ctl.st.round, " phase ", ctl.st.phase, " edge ", ctl.st.sides[1].edge)
