# Screenshots of the bargains met at events, and of what they change on the map and in rewards (not a test).
# Needs a display:
#   xvfb-run -a -s "-screen 0 1920x1080x24" godot --path . --rendering-driver opengl3 --windowed --resolution 1920x1080 \
#     -s godot/ui/tools/event_shots.gd -- --instant --out /some/dir [--only name]
extends SceneTree

const Run := preload("res://godot/run/run.gd")

var main: Node
var out := "user://shots_out"
var only := ""

func _init() -> void:
	_go.call_deferred()

func settle(sec := 0.9) -> void:
	for i in 300:
		await process_frame
		if main.pictures.pending() == 0 and i > 20: break
	await create_timer(sec).timeout

func shot(name: String) -> void:
	if only != "" and not name.contains(only): return
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(out.path_join(name + ".png"))
	print("shot ", name)

func bargain(id: String) -> void:
	var ev := {"kind": "bargain", "id": id, "title": Run.EVENT(id).name}
	main.run.event = ev
	main.run.phase = "event"
	main.go()
	await settle()

func _go() -> void:
	var args := OS.get_cmdline_user_args()
	if "--out" in args: out = args[args.find("--out") + 1]
	if "--only" in args: only = args[args.find("--only") + 1]
	DirAccess.make_dir_recursive_absolute(out)
	var steam: Node = root.get_node("SteamService")
	steam.save_dir = "user://shots/save"
	steam.local_dir = "user://shots/steam"
	steam.delete_file("run")
	root.get_node("GameSettings").guide.done = true
	main = load("res://godot/ui/main.tscn").instantiate()
	main.chronicle.path = "user://shots/chronicle.json"
	root.add_child(main)
	main.echo_store.own_dir = "user://shots/echoes"
	await create_timer(0.5).timeout
	main.run = Run.newRun(424242)
	main.chronicle.start_run(main.run)
	var run: Dictionary = main.run
	run.pool = []
	run.bag.open = 48
	for id in ["u_shadow", "e_shadow", "o_shadow", "u_storm", "h_storm", "u_fire", "d_earth"]: Run.addToPool(run, id)
	Run.leave(run)
	run.relics = ["r_lone"]
	# at the event floor of act two, so the next floor is all battles
	run.at = run.map.floors[7][0].id
	run.visited = [run.at]
	run.phase = "map"
	main.go(); await settle()
	for e in Run.GD.RUN.EVENTS:
		await bargain(e.id)
		await shot("event_" + e.id)
	main.run_act("eventChoose", [{"key": "yes"}]); await settle(); await shot("map_after_gauntlet")
	# the elite's relics after the gauntlet
	run = main.run
	run.offer = Run.makeOffer(run, "elite")
	run.offer.gained = {"crowns": 55, "relic": null}
	run.offer.relics = Run.drawRelics(run, 3, 2).map(func(r): return r.id)
	run.offer.relicPicks = 2
	run.phase = "reward"
	main.go(); await settle(); await shot("reward_gauntlet")
	Run.pick(run, "relic", 0); main.go(); await settle(); await shot("reward_gauntlet_second")
	quit()
