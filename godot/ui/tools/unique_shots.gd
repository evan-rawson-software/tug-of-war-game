# Screenshots of the unique buildings (GD.UNIQUE_BUILDINGS): a reward and a market that hold one, their sheets, the deck, the moment one is found
# and a battle with the White Stag, for looking it over (not a test):
#   xvfb-run -a -s "-screen 0 1920x1080x24" godot --path . --rendering-driver opengl3 --windowed --resolution 1920x1080 \
#     -s godot/ui/tools/unique_shots.gd -- --instant --out /some/dir [--only reward,battle] [--deck]
extends SceneTree

const Run := preload("res://godot/run/run.gd")
const GD := preload("res://godot/sim/game_data.gd")
const Sim := preload("res://godot/sim/sim.gd")
const DECK := [["b_fire", [10, 5]], ["b_shadow", [-10, 15]], ["d_frost", [20, 0]], ["u_fire", [5, 10]], ["b_storm", [0, 25]]]

var main: Node
var run: Dictionary
var out := "/tmp/shots"
var only := []

func _init() -> void:
	_go.call_deferred()

func settle(sec := 0.7) -> void:
	for i in 400:
		await process_frame
		if main.pictures.pending() == 0 and i > 20: break
	await create_timer(sec).timeout

func shot(name: String, part := Rect2()) -> void:
	await RenderingServer.frame_post_draw
	var img := root.get_texture().get_image()
	if part.has_area(): img = img.get_region(Rect2i(part))
	img.save_png(out.path_join(name + ".png"))
	print("shot ", name)

func want(name: String) -> bool:
	return only.is_empty() or name in only

func own(list: Array) -> void:
	run.pool.clear()
	for x in list: Run.addToPool(run, x[0], x[1])

func reward(id: String, at := 2) -> void:
	run.at = run.map.floors[2][0].id
	run.shop = null; run.event = null; run.phase = "reward"; run.unique = id
	run.offer = {"kind": "elite", "buildings": ["o_earth", "e_frost", "h_fire", "d_storm", "b_earth"], "rolls": [[10, 15], [-20, 5], [30, 30], [0, 0], [40, 40]], "canSkip": true, "skipValue": 15, "gained": {"crowns": 40, "relic": null}, "unique": at}
	run.offer.buildings[at] = id; run.offer.rolls[at] = null

func market(id: String) -> void:
	run.offer = null; run.event = null; run.phase = "shop"; run.unique = id
	run.shop = Run.makeShop(run)
	var i := 2
	run.shop.items[i].merge({"id": id, "price": Run.priceOf(id), "roll": null}, true)
	run.shop.unique = i

func _go() -> void:
	var args := OS.get_cmdline_user_args()
	if "--out" in args: out = args[args.find("--out") + 1]
	if "--only" in args: only = args[args.find("--only") + 1].split(",")
	DirAccess.make_dir_recursive_absolute(out)
	GD.ensure()
	if "--deck" in args:
		DisplayServer.window_set_size(Vector2i(1280, 800))
		await create_timer(0.5).timeout
	var steam: Node = root.get_node("SteamService")
	steam.save_dir = "user://unique_shots/save"; steam.local_dir = "user://unique_shots/steam"
	steam.delete_file("run")
	root.get_node("GameSettings").guide.done = true
	main = load("res://godot/ui/main.tscn").instantiate()
	main.chronicle.path = "user://unique_shots/chronicle.json"
	root.add_child(main)
	await create_timer(0.5).timeout
	main.run = Run.newRun(424242)
	run = main.run
	run.crowns = 140.0
	own(DECK)
	if want("reward"):
		reward("q_stag"); main.go(); await settle(1.0)
		await shot("reward-stag")
	if want("market"):
		market("q_lantern"); main.go(); await settle(1.0)
		await shot("market-lantern")
	if want("sheet"):
		for id in GD.UNIQUE_BUILDINGS.map(func(b): return b.id):
			reward(id); main.go(); await settle(1.0)
			var p: Control = main.screen._box
			await shot("sheet-" + id.substr(2), Rect2(p.global_position, p.size).grow(24))
	if want("deck"):
		own(DECK + [["q_stag", null], ["q_lantern", null]])
		run.offer = null; run.shop = null; run.phase = "map"
		main.go(); await settle()
		main.show_pool(); await settle()
		main.deck_window().deck.select(5, true); await settle()
		await shot("deck")
		main.deck_window().close()
		own(DECK)
	if want("reveal"):
		main.instant = false
		for id in ["q_stag", "q_lantern"]:
			main.pictures.picture(GD.DEF[id]); await settle()
			reward(id); run.offer.unique_seen = true; main.go(); await settle(1.0)
			run.offer.unique_seen = false; main._unique_seen = ""; main._show_unique()
			for t in [0.45, 0.25, 0.7]:
				await create_timer(t).timeout
				await shot("reveal-%s-%d" % [id.substr(2), [0.45, 0.25, 0.7].find(t) + 1])
			await create_timer(2.0).timeout
		main.instant = true
	if want("battle"):
		own([["b_fire", [10, 5]], ["b_shadow", [-10, 15]], ["d_frost", [20, 0]], ["q_lantern", null], ["q_stag", null]])
		run.at = run.map.floors[2][0].id
		run.offer = null; run.shop = null; run.phase = "loadout"
		main.go(); await settle(3.0)
		var scr = main.battle_node; var ctl = scr.ctl
		scr.hud.hide_banner()
		print("battle up")
		ctl.side().gold = 5000.0
		for id in ["q_stag", "b_fire"]:
			ctl.pick_card(id)
			var cells: Array = ctl.ok_cells().keys()
			if cells.size(): ctl.cell_tap(cells[cells.size() / 2].x, cells[cells.size() / 2].y)
		ctl.pick_card("q_lantern"); await settle(1.0)
		await shot("battle-build")
		ctl.deselect()
		for b in ctl.side().placed: if b.def.id == "q_stag": ctl.select_building(b.uid)
		await settle(0.6)
		await shot("battle-stag-picked")
		ctl.deselect()
		ctl.start_round(); scr.hud.hide_banner()
		await create_timer(3.5).timeout
		scr.hud.hide_banner()
		await shot("battle-stag")
		for u in ctl.st.units:   # Widow's Lantern's light, as a unit stands up again
			if u.side == 0: Sim.ab(ctl.st, "relight", u, u, 0.6)
		Engine.time_scale = 0.05   # (software drawing is slower than the effect)
		await create_timer(0.25).timeout
		await shot("relight")
		Engine.time_scale = 1.0
	quit()
