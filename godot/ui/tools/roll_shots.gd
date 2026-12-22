# Pictures of the roll colours, for looking them over (not a test): seven reward cards from worst to best, the
# starting shop, a market, the deck and the battle's cards. Needs a display:
#   xvfb-run -a -s "-screen 0 1920x1080x24" godot --path . --rendering-driver opengl3 --windowed --resolution 1920x1080 \
#     -s godot/ui/tools/roll_shots.gd -- --instant --out /some/dir
extends SceneTree

const Run := preload("res://godot/run/run.gd")
const GD := preload("res://godot/sim/game_data.gd")
const ROLLS := [[-35, -20], [-20, -5], [0, 5], [15, 10], [35, 15], [40, 30], [40, 40]]
const IDS := ["h_fire", "o_earth", "e_light", "d_storm", "h_shadow", "de_fire", "u_frost"]

var main: Node
var out := "user://roll_shots"

func _init() -> void:
	_go.call_deferred()

func settle(sec := 0.6) -> void:
	for i in 400:
		await process_frame
		if main.pictures.pending() == 0 and i > 6: break
	await create_timer(sec).timeout

func shot(name: String) -> void:
	await RenderingServer.frame_post_draw
	var path := out.path_join(name + ".png")
	root.get_texture().get_image().save_png(path)
	print("shot ", path)

func _go() -> void:
	var args := OS.get_cmdline_user_args()
	if "--out" in args: out = args[args.find("--out") + 1]
	DirAccess.make_dir_recursive_absolute(out)
	var steam: Node = root.get_node("SteamService")
	steam.save_dir = "user://roll_shots/save"; steam.local_dir = "user://roll_shots/steam"
	steam.delete_file("run")
	root.get_node("GameSettings").guide.done = true
	main = load("res://godot/ui/main.tscn").instantiate()
	main.chronicle.path = "user://roll_shots/chronicle.json"
	root.add_child(main)
	main.run = Run.newRun(424242)
	main.go(); await settle(1.0)
	await shot("start-shop")
	var run: Dictionary = main.run
	run.pool.clear()
	for i in 21: Run.addToPool(run, IDS[(i * 3) % 7], ROLLS[(i * 5) % 7])
	run.at = run.map.floors[0][0].id
	run.shop = null
	run.phase = "reward"
	run.offer = {"kind": "win", "buildings": IDS.duplicate(), "rolls": ROLLS.duplicate(true), "upgrades": [], "rerolls": {"buildings": 0, "upgrades": 0},
		"rerollCost": {"buildings": 10.0, "upgrades": null}, "canSkip": true, "skipValue": 20, "gained": {"crowns": 20, "relic": null}}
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
	quit()
