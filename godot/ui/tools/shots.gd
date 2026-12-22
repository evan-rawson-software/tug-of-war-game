# Screenshots of every screen, for looking them over (not a test). Needs a display:
#   xvfb-run -a -s "-screen 0 1920x1080x24" godot --path . --rendering-driver opengl3 --windowed --resolution 1920x1080 \
#     -s godot/ui/tools/shots.gd -- --instant --out /some/dir [--only name] [--deck]
# Saves go to user://shots/ so the player's own saves are untouched.
extends SceneTree

const Run := preload("res://godot/run/run.gd")
const GD := preload("res://godot/sim/game_data.gd")

var main: Node
var out := "user://shots_out"
var only := ""
var deck := false

func _init() -> void:
	_go.call_deferred()

func wait(sec: float) -> void:
	await create_timer(sec).timeout

func settle() -> void:
	# let pictures render and tweens finish
	for i in 300:
		await process_frame
		if main.pictures.pending() == 0 and i > 20: break
	await wait(0.9)

func shot(name: String) -> void:
	if only != "" and not name.contains(only): return
	await RenderingServer.frame_post_draw
	var img := root.get_texture().get_image()
	var path := out.path_join(name + (".deck" if deck else "") + ".png")
	img.save_png(path)
	print("shot ", path, " ", img.get_size())

func _go() -> void:
	var args := OS.get_cmdline_user_args()
	if "--out" in args: out = args[args.find("--out") + 1]
	if "--only" in args: only = args[args.find("--only") + 1]
	deck = "--deck" in args
	var from := "" if not ("--from" in args) else args[args.find("--from") + 1]   # "run": skip to the loadout
	DirAccess.make_dir_recursive_absolute(out)
	if deck:
		DisplayServer.window_set_size(Vector2i(1280, 800))
		await wait(0.5)
	var steam: Node = root.get_node("SteamService")
	steam.save_dir = "user://shots/save"
	steam.local_dir = "user://shots/steam"
	steam.delete_file("run")
	root.get_node("GameSettings").guide.done = true
	main = load("res://godot/ui/main.tscn").instantiate()
	main.chronicle.path = "user://shots/chronicle.json"
	root.add_child(main)
	main.echo_store.own_dir = "user://shots/echoes"
	await wait(0.5)
	# the Muster screen
	main.show_screen("muster", {}, true)
	await wait(0.8)
	await shot("01_muster_splash")
	await wait(2.5)
	await shot("02_muster_ready")
	main.show_screen("title", {}, true)
	await settle()
	await shot("03_title")
	# a run with a fixed seed
	main.run = Run.newRun(424242)
	main.chronicle.start_run(main.run)
	main.go()
	await settle()
	await shot("04_draft")
	for k in 2:
		Run.pick(main.run, "building", 0)
	main.go(); await settle()
	await shot("05_draft_third")
	Run.reroll(main.run, "buildings")
	for k in 2: Run.pick(main.run, "building", 0)
	main.go(); await settle()
	await shot("06_map")
	var reach: Array = Run.reachable(main.run)
	main.screen._scout(reach[0]); await settle()
	await shot("07_map_scout")
	main.screen._close_sheet()
	main.stage.map.focus_on(main.run.map.floors[5][0].id); await settle()
	await shot("07b_map_middle")
	main.stage.map.focus_on(main.run.map.floors[-1][0].id); await settle()
	await shot("07c_map_boss")
	# the mid-run boss's keep on floor 6, scouted (its rule and prize)
	for row in main.run.map.floors:
		for nd in row:
			if nd.type == "midboss":
				main.stage.map.focus_on(nd.id); await settle()
				await shot("07d_map_midboss")
				main.screen._scout(nd.id); await settle()
				await shot("07e_map_midboss_scout")
				main.screen._close_sheet()
			if nd.type == "camp":
				main.stage.map.focus_on(nd.id); await settle()
				await shot("07f_map_camp")
	# pool past the loadout, then a battle stop
	for id in ["h_fire", "d_frost", "e_storm", "o_earth", "u_shadow"]:
		Run.addToPool(main.run, id)
	Run.travel(main.run, reach[0])
	var n = Run.node(main.run, main.run.at)
	if n.type != "battle":
		# force a battle stop for the shots
		main.run.phase = "loadout"
	main.go(); await settle()
	await shot("08_loadout")
	var keys: Array = main.screen.picked.duplicate()
	# the battle screen inside the run: build, the Guide's note on it, the pause menu over it, combat, the report
	main.start_battle(keys)
	await wait(3.0)
	var scr = main.battle_node
	var ctl = scr.ctl
	scr.hud.hide_banner()
	ctl.pick_card(ctl.loadout_ids()[0])
	var cells: Array = ctl.ok_cells().keys()
	if cells.size(): ctl.cell_tap(cells[0].x, cells[0].y)
	ctl.pick_card(ctl.loadout_ids()[1])
	await settle()
	await shot("09_battle_build")
	var gs: Node = root.get_node("GameSettings")
	gs.guide = {"v": 1, "done": false, "seen": ["welcome", "draft", "map", "loadout"]}
	main.instant = false
	main.guide.on_screen("build")
	await wait(1.0)
	for i in 3: main.guide._next.pressed.emit(); await wait(0.3)
	await wait(0.6)
	await shot("09b_battle_guide")
	main.guide.skip_all()
	main.instant = true
	gs.guide.done = true
	main.open_pause(); await settle()
	await shot("09c_battle_pause")
	main.overlays.get_child(0).close(); await process_frame
	ctl.start_round()
	await wait(4.0)
	scr.hud.hide_banner()
	await wait(0.5)
	await shot("09d_battle_combat")
	var guard := 0
	while ctl.st.phase != "over" and guard < 2000:
		guard += 1
		if ctl.is_build():
			ctl.pick_card(ctl.loadout_ids()[guard % ctl.loadout_ids().size()])
			cells = ctl.ok_cells().keys()
			if cells.size(): ctl.cell_tap(cells[0].x, cells[0].y)
			ctl.deselect()
			ctl.start_round()
		ctl.advance(2.0)
		await process_frame
	for i in 600:
		if scr.report != null: break
		await process_frame
	await wait(1.5)
	await shot("09e_battle_report")
	scr.report.find_child("Continue", true, false).pressed.emit()
	await settle()
	await shot("10_reward_after_battle")
	# an elite's relics
	main.run.offer = Run.makeOffer(main.run, "elite")
	main.run.offer.gained = {"crowns": 55, "relic": null}
	main.run.offer.relics = ["r_humans", "r_lattice", "r_kinship"]
	main.run.phase = "reward"
	main.go(); await settle()
	await shot("11_reward_elite_relics")
	main.run.offer.relics = null
	main.go(); await settle()
	await shot("12_reward_elite_buildings")
	# the mid-run boss's prize: a relic, then a Gold building
	main.run.offer = Run.makeOffer(main.run, "midboss")
	main.run.offer.gained = {"crowns": 55, "relic": null}
	main.run.offer.relics = ["r_skyhook", "r_lone", "r_pennant"]
	main.go(); await settle()
	await shot("12b_reward_midboss_relics")
	if main.run.offer.get("relics") != null and main.run.offer.relics.size(): Run.pick(main.run, "relic", 0)
	main.go(); await settle()
	await shot("12c_reward_midboss_gold")
	# a loss
	main.run.offer = Run.makeOffer(main.run, "loss")
	main.run.offer.gained = {"crowns": 10, "relic": null}
	main.run.offer.counterArmor = "Heavy"
	Run.ensureCounter(main.run, main.run.offer)
	main.run.lives = 2
	main.go(); await settle()
	await shot("13_reward_loss")
	# the market
	main.run.crowns = 140.0
	main.run.shop = Run.makeShop(main.run)
	main.run.phase = "shop"
	main.go(); await settle()
	await shot("14_market")
	# events
	main.run.event = {"kind": "retag", "title": "Banner of Many Colours", "text": "Choose one building in your pool and change either its faction or its element to a tag you choose.", "keys": main.run.pool.map(func(e): return e.key)}
	main.run.phase = "event"
	main.go(); await settle()
	main.screen._set_pick({"key": main.run.pool[1].key, "axis": "element", "tag": "Storm"}); await settle()
	await shot("15_event_retag")
	main.run.event = {"kind": "upgrade", "title": "The Wandering Smith", "text": "A travelling smith offers to temper one building for free: it arrives one level higher in every battle for the rest of the run.", "keys": Run.upgradable(main.run)}
	main.go(); await settle()
	await shot("16_event_smith")
	main.run.phase = "upgrade"
	main.go(); await settle()
	await shot("17_anvil")
	# the camp before the boss
	main.run.lives = 2
	main.run.phase = "camp"
	main.go(); await settle()
	await shot("17b_camp")
	main.show_screen("camp", {"upgrade": true}, true); await settle()
	await shot("17c_camp_upgrade")
	# overlays
	main.run.phase = "map"
	main.go(); await settle()
	main.open_pause(); await settle()
	await shot("18_pause")
	main.overlays.get_child(0).close(); await process_frame
	main.show_pool(); await settle()
	await shot("19_pool")
	main.overlays_close_modals(); await process_frame
	main.open_settings(); await settle()
	await shot("20_settings_sound")
	var st = main.overlays.get_child(main.overlays.get_child_count() - 1)
	st._switch("access"); await settle()
	await shot("21_settings_access")
	st._switch("credits"); await settle()
	await shot("22_settings_credits")
	st._switch("debug"); await settle()
	await shot("22b_settings_debug")
	st.close(); await process_frame
	# the end of a run
	main.run.result = "won"; main.run.phase = "over"
	main.go(); await settle()
	await shot("23_end_won")
	main.run.result = "lost"; main.run.lives = 0
	main.show_screen("end", {}, true); await settle()
	await shot("24_end_lost")
	main.run = {}
	main.show_screen("history", {}, true); await settle()
	await shot("25_history")
	main.screen.on_tab(1); await settle()
	await shot("26_history_totals")
	# the Guide on the title screen
	root.get_node("GameSettings").guide = {"v": 1, "done": false, "seen": []}
	main.instant = false
	main.show_screen("title", {}, true); await settle()
	await wait(0.6)
	await shot("27_guide")
	quit()
