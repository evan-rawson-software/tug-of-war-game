# Screenshots of the deck (docs/deck.md), for looking it over (not a test). Run like godot/ui/tools/shots.gd:
#   xvfb-run -a -s "-screen 0 1920x1080x24" godot --path . --rendering-driver opengl3 --windowed --resolution 1920x1080 \
#     -s godot/ui/tools/deck_shots.gd -- --instant --out /some/dir [--only name] [--deck]
extends "res://godot/ui/tools/shot_tool.gd"

const Run := preload("res://godot/run/run.gd")
const GD := preload("res://godot/sim/game_data.gd")

# rolls of all seven ranks
const ROLLS := [[25, 25], [13, 18], [-20, -18], [-3, 3], [23, 18], [-10, -8], [8, 10]]
var _nth := 0

func own(ids: Array, heads := {}) -> void:
	for id in ids:
		var e = Run.addToPool(main.run, id, ROLLS[_nth % ROLLS.size()])
		_nth += 1
		if e == null: print("full before ", id)
		elif heads.has(id): e.head = heads[id]

func take() -> void:
	by_part = true; least = 20; rest = 0.7
	if "--deck" in args: tail = ".deck"
	await open("user://shots")
	await wait(0.5)
	var five := ["h_storm", "d_frost", "e_shadow", "u_fire", "d_storm"]
	main.run = Run.newRun(424242)
	main.run.crowns = 140.0
	main.run.shop = null
	main.run.phase = "map"
	own(five, {"u_fire": 1})
	main.go(); await settle()
	await shot("0_map")
	main.show_pool(); await settle()
	await shot("1_deck")
	main.run.pool[3].roll = [0, 0]; main.run.relics = ["r_gem"]   # with Rough Diamond, which counts in its numbers
	main.deck_window().close(); main.go(); main.show_pool(); await settle()
	main.deck_window().deck.select(3, true); await settle()
	await shot("1_deck_gem")
	main.run.relics = []; main.run.pool[3].roll = [-3, 3]
	main.deck_window().close(); await settle()
	# full, one place bought, on the tiers with Dead Weight and Weary Champions
	main.run.slots = 1
	own(["h_earth", "o_frost", "u_earth", "de_light", "e_light", "o_fire", "h_light", "e_frost", "o_shadow"].slice(0, Run.deckSize(main.run) - main.run.pool.size()), {"h_earth": 2})
	var plain: Dictionary = main.run.duplicate(true)
	Run.setTier(main.run, 4)
	main.run.pool.pop_back()
	main.run.resting = main.run.pool[1].key
	main.go(); await settle()
	main.show_pool(); await settle()
	main.deck_window().deck.select(6, true); await settle()
	await shot("2_deck_full")
	main.run = plain
	main.run.relics = ["r_frost", "r_lone"]
	main.run.offer = Run.makeOffer(main.run, "win")
	main.run.offer.buildings = ["u_earth", "de_light", "e_light", "o_light", "a_fire"].filter(func(id): return GD.DEF.has(id))
	main.run.offer.gained = {"crowns": 25, "relic": null}
	main.run.phase = "reward"
	main.go(); await settle()
	await shot("3_reward_full")
	main.screen._take_building(1); await settle()
	await shot("4_swap")
	main.deck_window().deck.select(2, true); await settle()
	await shot("5_swap_chosen")
	main.deck_window().close()
	# the market: with a free place, full, and a building of yours chosen
	main.run.offer = null
	main.run.phase = "shop"
	main.run.shopsSeen = 0
	main.run.shop = Run.makeShop(main.run)
	var last: Dictionary = main.run.pool.pop_back()
	main.go(); await settle()
	await shot("6_market")
	main.run.pool.append(last)
	main.run.relics = []
	main.go(); await settle()
	main.screen.deck.select(1, true); await settle()
	await shot("7_market_full")
	main.screen._shelf.select(0, true); await settle()
	await shot("8_market_swap")
	# the starting shop
	main.run = Run.newRun(424242)
	main.go(); await settle()
	for i in 2: Run.shopBuy(main.run, i)
	main.go(); await settle()
	await shot("9_start_shop")
