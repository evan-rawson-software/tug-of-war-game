# Screenshots of the upgrades between battles (the anvil, the rest site, the Oath of Three) and how they come out, for looking them over (not a test). Run like godot/ui/tools/shots.gd:
#   xvfb-run -a -s "-screen 0 1920x1080x24" godot --path . --rendering-driver opengl3 --windowed --resolution 1920x1080 \
#     -s godot/ui/tools/reroll_shots.gd -- --instant --out /some/dir [--only name] [--deck] [--text xlarge]
extends "res://godot/ui/tools/shot_tool.gd"

const Run := preload("res://godot/run/run.gd")

# rolls of all seven ranks
const ROLLS := [[25, 25], [13, 18], [-20, -18], [-3, 3], [23, 18], [-10, -8], [8, 10]]
var _nth := 0

func own(ids: Array) -> void:
	for id in ids:
		Run.addToPool(main.run, id, ROLLS[_nth % ROLLS.size()])
		_nth += 1

func take() -> void:
	by_part = true; least = 20; rest = 0.7
	if "--deck" in args: tail = ".deck"
	await open("user://shots")
	await wait(0.5)
	main.run = Run.newRun(424242)
	main.run.shop = null
	main.run.phase = "map"
	own(["h_storm", "d_frost", "e_shadow", "u_fire", "d_storm", "h_earth", "h_light"])   # the first is perfect; d_storm is an aura
	var run: Dictionary = main.run
	var clean: Dictionary = run.duplicate(true)
	run.phase = "upgrade"
	main.go(); await settle()
	await shot("1_anvil")
	main.screen._shelf.select(4, true); await settle()
	await shot("2_anvil_chosen")
	main.run_act("upgradeNode", [run.pool[3].key]); await settle(); await wait(1.5)
	await shot("3_map_after")
	main.run = clean.duplicate(true); main._rerolls_known()   # with Rough Diamond, which an upgraded building loses
	main.run.relics = ["r_gem"]; main.run.pool[3].roll = [0, 0]; main.run.pool[5].roll = [4, -2]; main.run.phase = "upgrade"
	main.go(); await settle()
	main.screen._shelf.select(4, true); await settle()
	await shot("4_anvil_gem")
	main.show_pool(); await settle()   # the deck says the same
	main.deck_window().deck.select(5, true); await settle()
	await shot("4_deck_gem")
	main.deck_window().close(); await settle()
	main.run.offer = Run.makeOffer(main.run, "win")   # and so does one on offer
	main.run.offer.merge({"buildings": ["h_earth", "o_frost", "u_earth", "e_light", "o_fire"], "rolls": [[4, -2], [8, 10], [-10, -8], [0, 0], [13, 18]], "gained": {"crowns": 25, "relic": null}}, true)
	main.run.phase = "reward"
	main.go(); await settle()
	await shot("4_offer_gem")
	main.run.offer = null
	main.run = clean.duplicate(true); main._rerolls_known()
	main.run.phase = "camp"; main.run.lives = 2
	main.go(); await settle()
	await shot("5_camp")
	main.show_screen("camp", {"upgrade": true}, true); await settle()
	await shot("6_camp_upgrade")
	main.screen._shelf.select(3, true); await settle()
	await shot("7_camp_aura")
	main.run.endless = true; main.run.pool[1].roll = [25, 25]; main.run.phase = "upgrade"
	own(["d_fire", "e_storm", "h_shadow", "u_frost", "h_fire", "u_storm", "b_fire", "b_frost", "o_fire", "o_storm"].filter(func(id): return Run.BASE(id) != null))
	main.go(); await settle()
	await shot("8_endless_full")
	main.run = clean.duplicate(true); main._rerolls_known()
	main.run.phase = "event"
	main.run.event = {"kind": "bargain", "id": "oath", "title": Run.EVENT("oath").name}
	main.go(); await settle()
	for k in 3: main.screen._shelf.select(k, true)
	await settle()
	await shot("9_oath")
	Run.upgrade(main.run, main.run.pool.slice(1, 4))
	main.run.event = null
	main.run.offer = Run.makeOffer(main.run, "win")
	main.run.offer.gained = {"crowns": 25, "relic": null}
	main.run.phase = "reward"
	main.go(); await settle(); await wait(1.5)
	await shot("10_oath_won")
