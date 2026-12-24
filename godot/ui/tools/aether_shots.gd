# Pictures of Aether on the cards, for looking them over (not a test): a reward with one Aether building among others (at a tie, and
# holographic), its tooltip, the starting shop, a relic that moves its count, the deck, the event, Run history and the battle's
# cards. Needs a display:
#   xvfb-run -a -s "-screen 0 1920x1080x24" godot --path . --rendering-driver opengl3 --windowed --resolution 1920x1080 \
#     -s godot/ui/tools/aether_shots.gd -- --instant --art=warband --out /some/dir [names of the pictures to make]
extends SceneTree

const Run := preload("res://godot/run/run.gd")
const GD := preload("res://godot/sim/game_data.gd")

var main: Node
var out := "user://aether_shots"
var only: Array = []

func _init() -> void:
	_go.call_deferred()

func settle(sec := 0.6) -> void:
	for i in 400:
		await process_frame
		if main.pictures.pending() == 0 and i > 6: break
	await create_timer(sec).timeout

func want(name: String) -> bool: return only.is_empty() or name in only

func shot(name: String) -> void:
	if not want(name): return
	await RenderingServer.frame_post_draw
	var path := out.path_join(name + ".png")
	root.get_texture().get_image().save_png(path)
	print("shot ", path)

# the pointer, so that tooltips open as they do for a player
func point(at: Vector2) -> void:
	for p in [at + Vector2(-9, -6), at + Vector2(1, 1), at]:
		var e := InputEventMouseMotion.new()
		e.position = p; e.global_position = p; e.relative = Vector2(8, 5)
		root.push_input(e, true)
		await process_frame
	await create_timer(1.1).timeout

func own(list: Array) -> void:
	main.run.pool.clear()
	for x in list: Run.addToPool(main.run, x[0], x[1] if x.size() > 1 else null)

func reward(ids: Array, rolls: Array, relics = null) -> void:
	main.run.shop = null
	main.run.phase = "reward"
	main.run.offer = {"kind": "win" if relics == null else "elite", "buildings": ids, "rolls": rolls,
		"canSkip": true, "skipValue": 20, "gained": {"crowns": 20, "relic": null}}
	if relics != null: main.run.offer.relics = relics
	main.go()

func aether_icon(n: Node) -> Control:
	return n.find_children("Element", "TextureRect", true, false).filter(func(x): return x.is_visible_in_tree() and GD.AETHER in x.tooltip_text)[0]

func _go() -> void:
	var args := OS.get_cmdline_user_args()
	if "--out" in args:
		out = args[args.find("--out") + 1]
		only = Array(args.slice(args.find("--out") + 2))
	DirAccess.make_dir_recursive_absolute(out)
	var steam: Node = root.get_node("SteamService")
	steam.save_dir = "user://aether_shots/save"; steam.local_dir = "user://aether_shots/steam"
	steam.delete_file("run")
	root.get_node("GameSettings").guide.done = true
	main = load("res://godot/ui/main.tscn").instantiate()
	main.chronicle.path = "user://aether_shots/chronicle.json"
	root.add_child(main)
	main.run = Run.newRun(424242)
	var run: Dictionary = main.run
	if (want("start-shop") or want("start-shop-tie")):
		for i in run.shop.items.size(): run.shop.items[i].roll = run.shop.items[i].roll.slice(0, 2) + ([1] if i == 2 else [])
		main.go(); await settle(1.0)
		await shot("start-shop")
		Run.addToPool(run, "h_fire"); Run.addToPool(run, "e_light"); run.shop.items[4].roll = [40, 40, 1]
		main.go(); await settle(1.0)
		main.screen._shelf.select(2, false); await settle(0.5)
		await shot("start-shop-tie")
	run.slots = 4
	run.at = run.map.floors[0][0].id
	own([["h_fire"], ["d_fire", [10, 5]], ["u_frost"], ["h_storm"]])
	if want("reward") or want("tooltip"):
		reward(["d_storm", "o_earth", "e_frost"], [[-20, 5], [15, 10, 1], [5, 0]])
		await settle(0.8)
		await point(main.screen.shelf.tile(1).get_global_rect().position + Vector2(60, 200)); await settle(0.8)   # hovered, not chosen: its own light shows
		await shot("reward")
		main.screen.shelf.select(1, false); await settle(0.4)
		await point(aether_icon(main.screen._box).get_global_rect().get_center())
		await shot("tooltip")
		await point(Vector2(5, 500))
	if want("six"):   # every element tied
		own([["h_fire"], ["u_frost"], ["d_storm"], ["d_earth"], ["u_shadow"], ["b_light"]])
		reward(["o_earth", "u_fire", "d_light"], [[15, 15, 1], [40, 40, 1], [40, 40]])
		await settle(0.8)
		await point(aether_icon(main.screen._box).get_global_rect().get_center())
		await shot("six")
		await point(Vector2(5, 500))
	if want("perfect"):
		own([["h_fire"], ["d_fire"], ["u_frost"], ["e_frost"], ["h_storm"]])
		reward(["u_shadow", "e_light", "de_earth"], [[40, 40, 1], [40, 40], [15, 15, 1]])
		await settle(0.8)
		await shot("perfect")
	if want("relics"):
		own([["h_fire"], ["d_fire"], ["u_frost"], ["e_frost"], ["o_earth", [0, 0, 1]]])
		reward([], [], ["r_fire", "r_storm", "r_undead"])
		await settle(0.8)
		await shot("relics")
	if want("market"):
		own([["h_fire"], ["d_fire"], ["u_frost"], ["e_frost"], ["o_earth", [0, 0, 1]]])
		run.offer = null; run.phase = "shop"
		run.shop = Run.makeShop(run)
		var b: Array = run.shop.items.filter(func(x): return x.kind == "building")
		b[0].roll = [40, 40, 1]; b[1].roll = [-35, -30, 1]
		run.crowns = 200
		main.go(); await settle(1.0)
		await shot("market")
	if want("deck") or want("deck-tip"):
		run.shop = null; run.offer = null; run.phase = "map"
		run.slots = 4
		own([["h_fire", [5, 0]], ["o_earth", [15, 10, 1]], ["d_fire", [35, 20]], ["u_storm", [-20, 0, 1]], ["e_frost"], ["h_storm", [40, 40, 1]], ["de_light", [-35, -30]], ["b_fire", [10, 10]]])
		main.go(); main.show_pool(); await settle(1.0)
		var dk: Node = main.deck_window().deck
		dk.select(1, true); await settle(0.8)
		await shot("deck")
		await point(dk.tile(1).find_child("Element", true, false).get_global_rect().get_center())
		await shot("deck-tip")
		await point(Vector2(5, 500))
		main.overlays_close_all()
	own([["h_fire"], ["o_earth", [10, 5, 1]], ["d_fire", [10, 5]], ["u_frost"], ["e_storm"]])
	if want("event") or want("event-chosen"):
		run.shop = null; run.offer = null; run.phase = "event"
		run.event = {"kind": "retag", "title": "The Turncoat's Oath", "keys": run.pool.map(func(e): return e.key), "tags": GD.FACTIONS + GD.ELEMENTS}
		main.go(); await settle(0.8)
		main.screen._set_pick({"key": run.pool[1].key, "axis": null, "tag": null}); await settle(0.8)
		await shot("event")
		main.screen._set_pick({"key": run.pool[1].key, "axis": "element", "tag": "Frost"}); await settle(0.8)
		await shot("event-chosen")
		run.event = null
	if want("star") or want("star-tie"):   # the Hollow Star: a building before and after
		run.shop = null; run.offer = null; run.phase = "event"; run.crowns = 135
		for own_ in [["star", [["h_fire", [15, 10]], ["o_earth", [10, 5]], ["d_fire", [10, 5]], ["u_frost"], ["e_storm", [40, 40]], ["u_shadow", [-10, 0]], ["b_fire"]], 1], ["star-tie", [["h_fire"], ["d_fire"], ["u_frost"], ["e_frost"], ["o_earth", [0, 0, 1]], ["d_storm", [30, 35]]], 4]]:
			own(own_[1])
			run.eventsMet = []
			run.event = Run.eventFor(run, {"kind": "star", "title": GD.RUN.STAR.name})
			main.go(); await settle(0.8)
			main.screen._shelf.select(own_[2], true); await settle(1.2)
			await shot(own_[0])
		run.event = null
	if want("history"):
		main.chronicle.clear_all()
		main.chronicle.start_run(run)
		main.chronicle.snapshot(main.chronicle.store.active, run)
		main.show_screen("history"); await settle(0.8)
		await shot("history")
	if want("battle") or want("battle-tip"):
		run.phase = "loadout"
		main.go(); await settle(4.0)
		await shot("battle")
		for b in root.find_children("Card_*", "Button", true, false):
			if "#Aether" in b.name or "Aether" in b.name: await point(b.get_global_rect().get_center()); break
		await shot("battle-tip")
	quit()
