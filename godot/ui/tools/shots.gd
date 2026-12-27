# Screenshots of every screen, for looking them over (not a test). Needs a display:
#   xvfb-run -a -s "-screen 0 1920x1080x24" godot --path . --rendering-driver opengl3 --windowed --resolution 1920x1080 \
#     -s godot/ui/tools/shots.gd -- --instant --out /some/dir [--only name,name] [--deck] [--sizes]
# Saves go to user://shots/ so the player's own saves are untouched.
extends "res://godot/ui/tools/shot_tool.gd"

const Run := preload("res://godot/run/run.gd")
const GD := preload("res://godot/sim/game_data.gd")
const Small := preload("res://godot/ui/tools/small_text.gd")

func save(name: String, img: Image) -> void:
	super(name, img)
	if "--sizes" in args:   # every text on it, where it is and how tall (small_text.gd)
		FileAccess.open(out.path_join(name + tail + ".json"), FileAccess.WRITE).store_string(JSON.stringify(Small.walk(root).map(func(t): t.rect = str(t.rect); return t), "", false))

func take() -> void:
	by_part = true; least = 20; rest = 0.9
	if "--deck" in args: tail = ".deck"
	await open("user://shots")
	await wait(0.5)
	# the Muster screen
	main.show_screen("muster", {}, true)
	await wait(0.8)
	await shot("01_muster_splash")
	await wait(1.4)
	await shot("02_muster_loading")
	main.show_screen("title", {}, true)
	await settle()
	await shot("03_title")
	# a run with a fixed seed
	main.run = Run.newRun(424242)
	main.chronicle.start_run(main.run)
	main.go()
	await settle()
	await shot("04_start_shop")
	for i in main.run.shop.items.size():
		if main.run.pool.size() < 2 and Run.isSpawner(main.run.shop.items[i].id): Run.shopBuy(main.run, i)
	main.go(); await settle()
	await shot("05_start_shop_bought")
	Run.leave(main.run)
	main.go(); await settle()
	await shot("06_map")
	var reach: Array = Run.reachable(main.run)
	main.screen._scout(reach[0]); await settle()
	await shot("07_map_scout")
	main.screen._close_sheet()
	# the two bosses, picked: the rule shows on their pop-ups
	for row in main.run.map.floors:
		if row[0].type in ["midboss", "boss"]:
			main.screen._scout(row[0].id); await settle()
			await shot("07b_map_%s" % row[0].type)
			main.screen._close_sheet()
	# a bigger pool, then a battle stop
	for id in ["h_fire", "d_frost", "e_storm", "o_earth", "u_shadow", "de_light", "h_storm"]:
		Run.addToPool(main.run, id)
	Run.travel(main.run, reach[0])
	# force a battle stop for the shots; the battle opens with every copy. Then: build, the Guide's note on it, the pause
	# menu over it, combat, the report
	if Run.node(main.run, main.run.at).type != "battle": main.run.phase = "loadout"
	main.go()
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
	gs.guide = {"v": 1, "done": false, "seen": ["welcome", "startShop", "map"]}
	main.instant = false
	main.guide.on_screen("build")
	await wait(1.0)
	for i in 2: main.guide._next.pressed.emit(); await wait(0.3)   # a building is in hand, so its own step goes by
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
			if not ctl.loadout_ids().is_empty(): ctl.pick_card(ctl.loadout_ids()[guard % ctl.loadout_ids().size()])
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
	main.run.offer.relics = ["r_humans", "r_lattice", "r_lone"]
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
	main.run.event = {"kind": "upgrade", "title": "The Wandering Smith", "text": "Reroll a building for better stats.", "keys": Run.upgradable(main.run)}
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
	gs.guide = {"v": 1, "done": false, "seen": []}
	main.instant = false
	main.show_screen("title", {}, true); await settle()
	await wait(0.6)
	await shot("27_guide")
