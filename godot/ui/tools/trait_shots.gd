# Pictures of the traits (Thorns, Shielded, Volatile, Freezing, Vampiric), for looking them over (not a test): reward cards with one
# trait and with all five, every sheet, the starting shop, a market, the deck, an upgrade list and its window. The battle's
# are godot/battle_ui/tests/screen_shots.gd --traits. --size WxH the window; --text xlarge sets the writing's size; --only reward,sheet takes a few. Needs a display:
#   xvfb-run -a -s "-screen 0 1920x1080x24" godot --path . --rendering-driver opengl3 --windowed --resolution 1920x1080 \
#     -s godot/ui/tools/trait_shots.gd -- --instant --out /some/dir
extends SceneTree

const Run := preload("res://godot/run/run.gd")
const GD := preload("res://godot/sim/game_data.gd")
const T := ["thorns", "shielded", "volatile", "freezing", "vampiric"]
const IDS := ["h_fire", "d_earth", "o_storm", "e_frost", "a_shadow"]
const POOL := [["h_fire", [5, 10]], ["h_earth", [0, 15, 0, "thorns"]], ["h_light", [10, -5]], ["d_fire", [-15, 0, 0, "volatile"]], ["o_fire", [-5, 10, 0, "vampiric"]], ["h_shadow", [35, 25]], ["h_frost", [0, 0, 0, "shielded"]]]

var main: Node
var out := "user://trait_shots"
var only := []

func _init() -> void: _go.call_deferred()

func want(n: String) -> bool: return only.is_empty() or n in only

func settle(sec := 0.6) -> void:
	for i in 400:
		await process_frame
		if main.pictures.pending() == 0 and i > 6: break
	await create_timer(sec).timeout

func shot(name: String) -> void:
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(out.path_join(name + ".png"))
	print("shot ", name)

func deck() -> void:
	main.run.pool.clear()
	for p in POOL: Run.addToPool(main.run, p[0], p[1])

func reward(rolls: Array) -> void:
	var run: Dictionary = main.run
	run.seed = int(run.seed) + 1
	run.at = run.map.floors[0][0].id
	run.shop = null; run.phase = "reward"; run.crowns = 85.0; run.slots = 1
	run.offer = {"kind": "win", "buildings": IDS.duplicate(), "rolls": rolls, "canSkip": true, "skipValue": 15, "gained": {"crowns": 25, "relic": null}}
	main.go(); await settle(0.9)

func _go() -> void:
	var args := OS.get_cmdline_user_args()
	if "--out" in args: out = args[args.find("--out") + 1]
	if "--only" in args: only = Array(args[args.find("--only") + 1].split(","))
	DirAccess.make_dir_recursive_absolute(out)
	var steam: Node = root.get_node("SteamService")
	var me := "user://trait_shots%d" % OS.get_process_id()
	steam.save_dir = me + "/save"; steam.local_dir = me + "/steam"
	steam.delete_file("run")
	var gs: Node = root.get_node("GameSettings")
	gs.guide.done = true
	main = load("res://godot/ui/main.tscn").instantiate()
	main.chronicle.path = me + "/chronicle.json"
	root.add_child(main)
	if "--size" in args:
		var p := args[args.find("--size") + 1].split("x")
		root.size = Vector2i(int(p[0]), int(p[1])); main.apply_theme()
	if "--text" in args:
		gs.access.text = args[args.find("--text") + 1]; main.apply_theme()
	main.run = Run.newRun(424242)
	var run: Dictionary = main.run
	if want("start"):
		for i in run.shop.items.size():
			var it: Dictionary = run.shop.items[i]
			if it.kind == "building" and Run.traitsFor(it.id).size(): it.roll = [0, 0, 0, Run.traitsFor(it.id)[i % Run.traitsFor(it.id).size()].id]
		main.go(); await settle(1.0); await shot("start-shop")
	deck()
	if want("reward"):
		await reward([[28, 25], [0, 5, 0, "thorns"], [-10, -5], [20, 10], [-20, -30]])
		main.screen.shelf.select(1, false); await settle(0.5); await shot("reward")
	if want("sheets"):
		await reward(range(5).map(func(i): return [[0, 5], [-15, 0], [-40, -30], [0, -5], [5, 0]][i] + [0, T[i]]))
		for i in 5:
			main.screen.shelf.select(i, false); await settle(0.4); await shot("sheet-" + T[i])
	if want("deck"):
		main.show_pool(); await settle(0.8); await shot("deck"); main.overlays_close_all()
	if want("shop"):
		run.offer = null; run.phase = "shop"; run.crowns = 200.0; run.shop = Run.makeShop(run)
		for i in run.shop.items.size():
			var it: Dictionary = run.shop.items[i]
			if it.kind == "building" and Run.traitsFor(it.id).size(): it.roll = [0, 0, 0, Run.traitsFor(it.id)[i % Run.traitsFor(it.id).size()].id]
		main.go(); await settle(1.0); await shot("shop")
	if want("forge"):
		run.offer = null; run.shop = null; run.phase = "upgrade"
		main.go(); await settle(1.0); await shot("forge")
		run.rerolled = {"n": 99, "list": [{"key": run.pool[1].key, "from": [0, 15], "to": [30, 25]}]}; run.phase = "map"; run.offer = null
		main.go(); main._show_rerolled(); await settle(2.5); await shot("upgrade-window"); main.overlays_close_all()
	quit()
