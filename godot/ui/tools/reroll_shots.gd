# Screenshots of the upgrades between battles (the anvil, the rest site, the Oath of Three) and how they come out, for looking them over (not a test). Run like godot/ui/tools/shots.gd:
#   xvfb-run -a -s "-screen 0 1920x1080x24" godot --path . --rendering-driver opengl3 --windowed --resolution 1920x1080 \
#     -s godot/ui/tools/reroll_shots.gd -- --instant --out /some/dir [--only name] [--deck] [--text xlarge]
extends SceneTree

const Run := preload("res://godot/run/run.gd")
const GD := preload("res://godot/sim/game_data.gd")
const UpgradeView := preload("res://godot/ui/core/upgrade_view.gd")

var main: Node
var out := "user://shots_out"
var only := ""
var deck := false

func _init() -> void:
	_go.call_deferred()

func settle() -> void:
	for i in 400:
		await process_frame
		if main.pictures.pending() == 0 and i > 20: break
	await create_timer(0.7).timeout

func shot(name: String) -> void:
	if only != "" and not name.contains(only): return
	await RenderingServer.frame_post_draw
	var path := out.path_join(name + (".deck" if deck else "") + ".png")
	root.get_texture().get_image().save_png(path)
	print("shot ", path)

# rolls of all seven ranks
const ROLLS := [[25, 25], [13, 18], [-20, -18], [-3, 3], [23, 18], [-10, -8], [8, 10]]
var _nth := 0

func own(ids: Array) -> void:
	for id in ids:
		Run.addToPool(main.run, id, ROLLS[_nth % ROLLS.size()])
		_nth += 1

func _go() -> void:
	var args := OS.get_cmdline_user_args()
	if "--out" in args: out = args[args.find("--out") + 1]
	if "--only" in args: only = args[args.find("--only") + 1]
	deck = "--deck" in args
	if "--text" in args: root.get_node("GameSettings").access.text = args[args.find("--text") + 1]
	DirAccess.make_dir_recursive_absolute(out)
	GD.ensure()
	if deck:
		DisplayServer.window_set_size(Vector2i(1280, 800))
		await create_timer(0.5).timeout
	var steam: Node = root.get_node("SteamService")
	steam.save_dir = "user://shots/save"; steam.local_dir = "user://shots/steam"
	steam.delete_file("run")
	root.get_node("GameSettings").guide.done = true
	main = load("res://godot/ui/main.tscn").instantiate()
	main.chronicle.path = "user://shots/chronicle.json"
	root.add_child(main)
	await create_timer(0.5).timeout
	main.run = Run.newRun(424242)
	main.run.shop = null
	main.run.phase = "map"
	own(["h_storm", "d_frost", "e_shadow", "u_fire", "d_storm", "h_earth", "h_light"])   # the first is perfect; d_storm is an aura
	var run: Dictionary = main.run
	var clean: Dictionary = run.duplicate(true)
	run.phase = "upgrade"
	var falls := func(): return range(1, run.pool.size()).filter(func(i): return UpgradeView.of(run, run.pool[i]).rows.any(func(r): return r.way < 0))
	for k in 30:   # a stop where one number goes down, to see that too
		run.at = k
		if not falls.call().is_empty(): break
	main.go(); await settle()
	await shot("1_anvil")
	main.screen._shelf.select(falls.call()[0] - 1 if not falls.call().is_empty() else 2, true); await settle()
	await shot("2_anvil_chosen")
	main.run_act("upgradeNode", [run.pool[3].key]); await settle(); await create_timer(1.5).timeout
	await shot("3_map_after")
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
	main.go(); await settle(); await create_timer(1.5).timeout
	await shot("10_oath_won")
	quit()
