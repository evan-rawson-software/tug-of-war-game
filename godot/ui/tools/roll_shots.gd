# Pictures of the roll colours, for looking them over (not a test): seven reward cards from worst to best, the
# starting shop, a market, the deck and the battle's cards. Needs a display:
#   xvfb-run -a -s "-screen 0 1920x1080x24" godot --path . --rendering-driver opengl3 --windowed --resolution 1920x1080 \
#     -s godot/ui/tools/roll_shots.gd -- --instant --out /some/dir
extends "res://godot/ui/tools/shot_tool.gd"

const Run := preload("res://godot/run/run.gd")
const GD := preload("res://godot/sim/game_data.gd")
const ROLLS := [[-22, -13], [-13, -3], [0, 3], [9, 6], [22, 9], [25, 19], [25, 25]]
const IDS := ["h_fire", "o_earth", "e_light", "d_storm", "h_shadow", "de_fire", "u_frost"]

func take() -> void:
	out = "user://roll_shots"
	await open("user://roll_shots")
	main.run = Run.newRun(424242)
	main.go(); await settle(1.0)
	await shot("start-shop")
	var run: Dictionary = main.run
	run.pool.clear()
	for i in 21: Run.addToPool(run, IDS[(i * 3) % 7], ROLLS[(i * 5) % 7])
	run.at = run.map.floors[0][0].id
	run.shop = null
	run.phase = "reward"
	run.offer = {"kind": "win", "buildings": IDS.duplicate(), "rolls": ROLLS.duplicate(true),
		"canSkip": true, "skipValue": 20, "gained": {"crowns": 20, "relic": null}}
	main.go(); await settle(1.0)
	main.screen.shelf.select(6, false); await settle(0.4)
	await shot("seven-ranks")
	main.screen.shelf.select(0, false); await settle(0.4)
	await shot("seven-ranks-worst")
	main.show_pool(); await settle(0.8)
	await shot("deck")
	main.overlays_close_all()
	run.phase = "loadout"
	main.go(); await settle(4.0)
	await shot("battle")
