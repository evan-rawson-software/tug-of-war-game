# Screenshots of the bargains met at events, and of what they change on the map, in rewards and in battle (not a test).
# Needs a display:
#   xvfb-run -a -s "-screen 0 1920x1080x24" godot --path . --rendering-driver opengl3 --windowed --resolution 1920x1080 \
#     -s godot/ui/tools/event_shots.gd -- --instant --out /some/dir [--only name] [--part 1, 2 or 3]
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
	if id == "toll": ev.relics = Run.drawRelics(main.run, 3, 2).map(func(r): return r.id)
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
	var part := args[args.find("--part") + 1] if "--part" in args else ""
	if not (part in ["2", "3"]):
		for id in ["vow", "lender", "recruiter", "toll", "gauntlet"]:
			await bargain(id)
			await shot("event_" + id)
		main.run_act("eventChoose", [{"key": "yes"}]); await settle(); await shot("map_after_gauntlet")
	if part == "1": return quit()
	run = main.run
	run.pacts = ["vow", "lender", "recruiter"]
	if part != "3":
		# the elite's relics after the gauntlet, then a win's reward with the recruiter
		run.offer = Run.makeOffer(run, "elite")
		run.offer.gained = {"crowns": 55, "relic": null}
		run.offer.relics = Run.drawRelics(run, 3, 2).map(func(r): return r.id)
		run.offer.relicPicks = 2
		run.phase = "reward"
		main.go(); await settle(); await shot("reward_gauntlet")
		Run.pick(run, "relic", 0); main.go(); await settle(); await shot("reward_gauntlet_second")
		run.offer = Run.makeOffer(run, "win")
		run.offer.gained = {"crowns": 25, "relic": null}
		main.go(); await settle(); await shot("reward_recruiter")
	# a battle under the vow and the key
	run.phase = "map"
	Run.travel(run, Run.reachable(run)[0])
	main.go()
	await create_timer(3.0).timeout
	var scr = main.battle_node
	scr.hud.hide_banner()
	for k in 4:
		for i in 2:
			if scr.ctl.loadout_ids().is_empty(): break
			scr.ctl.pick_card(scr.ctl.loadout_ids()[0])
			var cells: Array = scr.ctl.ok_cells().keys()
			if cells.size(): scr.ctl.cell_tap(cells[0].x, cells[0].y)
			scr.ctl.deselect()
		if k == 3: break
		scr.ctl.start_round()
		var guard := 0
		while not scr.ctl.is_build() and scr.ctl.st.phase != "over" and guard < 200:
			guard += 1
			scr.ctl.advance(2.0)
			await process_frame
	await settle(2.0)
	scr.hud.hide_banner()
	await shot("battle_vow_lender")
	quit()
