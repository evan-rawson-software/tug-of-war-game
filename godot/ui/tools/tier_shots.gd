# Screenshots of the difficulty tiers: the unlock, and each rule where it shows (not a test; the choice is in commander_shots.gd). Needs a display:
#   xvfb-run -a -s "-screen 0 1920x1080x24" godot --path . --rendering-driver opengl3 --windowed --resolution 1920x1080 \
#     -s godot/ui/tools/tier_shots.gd -- --instant --out /some/dir [--only name] [--size 1280x800] [--text 1.3]
extends "res://godot/ui/tools/shot_tool.gd"

const Run := preload("res://godot/run/run.gd")

func shot(name: String) -> void:
	await settle()
	await super(name)

func take() -> void:
	least = 15; rest = 0.8
	await open("user://tier_shots", true)
	await wait(0.4)
	main.run = Run.newRun(424242, 5)
	main.chronicle.start_run(main.run)
	if want("start"):
		main.go(); await shot("tier_start_shop")
	for i in main.run.shop.items.size(): Run.shopBuy(main.run, i)
	Run.leave(main.run)
	for id in ["h_fire", "d_frost", "e_storm", "o_earth", "u_shadow"]: Run.addToPool(main.run, id)
	main.run.resting = main.run.pool[0].key
	if want("map"):
		main.go()
		for row in main.run.map.floors:
			for n in row:
				if n.type in ["elite", "midboss", "boss"] and not main.has_meta(n.type):
					main.set_meta(n.type, true)
					main.screen._scout(n.id); await shot("tier_map_" + n.type)
					main.screen._close_sheet()
	if want("deck"):
		main.go(); main.show_pool(); await shot("tier_deck")
		main.overlays_close_all()
	if want("end"):
		main.run.commander = "magra"
		main.run.tier = 0
		main.run.battles = {"won": 10, "lost": 1}
		main.run.result = "won"; main.run.phase = "over"
		main.go(); await shot("tier_unlocked")
	if want("history"):
		main.show_screen("history", {}, true); await shot("tier_history")
