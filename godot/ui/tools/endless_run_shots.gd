# Screenshots of where an Endless run starts, ends and is kept (not a test). Needs a display:
#   xvfb-run -a -s "-screen 0 1920x1080x24" godot --path . --rendering-driver opengl3 --windowed --resolution 1920x1080 \   (both 1280x800 for the Steam Deck)
#     -s godot/ui/tools/endless_run_shots.gd -- --instant --out /some/dir [--only name] [--text 1.3]
extends SceneTree

const Run := preload("res://godot/run/run.gd")

var main: Node
var out := "user://shots_out"
var only := ""

func _init() -> void:
	_go.call_deferred()

# the 3D scene behind is drawn small and only for the pictures: without a graphics card each frame of it takes seconds
func shot(name: String) -> void:
	for i in 12: await process_frame
	await create_timer(0.8).timeout
	RenderingServer.render_loop_enabled = true
	for i in 200:
		await process_frame
		if main.pictures.pending() == 0 and i > 3: break
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(out.path_join(name + ".png"))
	RenderingServer.render_loop_enabled = false
	print("shot ", name)

func want(name: String) -> bool: return only == "" or name in only.split(",")

func _go() -> void:
	var a := OS.get_cmdline_user_args()
	if "--out" in a: out = a[a.find("--out") + 1]
	if "--only" in a: only = a[a.find("--only") + 1]
	DirAccess.make_dir_recursive_absolute(out)
	root.scaling_3d_scale = 0.3
	RenderingServer.render_loop_enabled = false
	var steam: Node = root.get_node("SteamService")
	steam.save_dir = "user://endless_run_shots/save"; steam.local_dir = "user://endless_run_shots/steam"
	steam.delete_file("run"); steam.delete_file("progress")
	var gs: Node = root.get_node("GameSettings")
	gs.guide.done = true
	if "--text" in a: gs.access.text = {1.15: "large", 1.3: "xlarge"}.get(float(a[a.find("--text") + 1]), "normal")
	main = load("res://godot/ui/main.tscn").instantiate()
	main.chronicle.path = "user://endless_run_shots/chronicle.json"
	root.add_child(main)
	main.chronicle.clear_all()
	main.progress.load_from(steam, main.chronicle.store)
	await create_timer(0.4).timeout
	var P = main.progress
	P.by.magra.open = 3; P.by.magra.last = 2
	if want("choose"):
		main.start_new(); await shot("choose_tier")
		main.screen._say(4); await shot("choose_locked")
		main.screen.choose(main.screen.ENDLESS()); await shot("choose_endless_first")
		P.best.magra = {"floor": 31, "won": 17, "seed": 1}
		main.screen.choose(main.screen.ENDLESS()); await shot("choose_endless")
	if want("end"):
		main.new_run(0, "magra", true)
		_far(main.run, 2)
		main.beaten = "Beaten by Deepwood Pact's Wisps"
		main.run.result = "lost"; main.run.phase = "over"
		main.go(); await shot("end_new_best")
		P.best.magra = {"floor": 31, "won": 17, "seed": 1}
		main.show_screen("end", {}, true); await shot("end_best")
		main.run.relics = Run.RELICS().map(func(x): return x.id)
		main.run.slots = 4
		while Run.addToPool(main.run, ["h_fire", "d_earth", "o_storm"][main.run.pool.size() % 3]) != null: pass
		main.run.coop = {"n": 2, "me": 0, "names": ["Evan", "Sam"], "leaders": ["magra", "odrane"], "phase": "over"}
		main.run.tower = {"hp": 400.0, "dmg": 20.0}
		main.show_screen("end", {}, true); await shot("end_coop_most")
		main.run = {}
	if want("history") or want("title"):
		for k in 4:
			if k == 2: main.new_run(2, "odrane")
			else: main.new_run(0, ["magra", "ilvane", "", "magra"][k], true)
			_far(main.run, [3, 2, 1, 2][k])
			var n: Dictionary = main.run.map.floors[-1][0]
			for won in [true, false]: main.chronicle.record_battle(main.run, n, won, "", ["h_fire"], {"summary": {"kills": 40, "rounds": 12}})
			if k == 0: main.run.result = "lost"; main.run.phase = "over"; main.go()
		main.save_run()
		main.show_screen("history", {}, true); await shot("history_runs")
		main.show_screen("history", {"tab": "totals"}, true); await shot("history_totals")
		main.to_title(); await shot("title_saved")
	main.run = {}
	if want("room"): await _room()
	quit()

# a room with two friends in it, as the host and as a guest see it, and a saved Endless run
func _room() -> void:
	main.coop_open().host_enet("Evan", 24931)
	main.show_screen("coop", {}, true)
	var friends := []
	for k in ["Sam", "Ana"]:
		var s = load("res://godot/net/coop_session.gd").new()
		root.add_child(s)
		s.join_enet(k, "127.0.0.1:24931")
		s.lead("odrane" if k == "Sam" else "hadrum")
		friends.append(s)
		await _until(func(): return main.coop.names.size() == friends.size() + 1)
	await shot("room_normal")
	if main.coop.has_method("set_endless"):
		P_best()
		main.coop.set_endless(true)
	for s in friends: s.set_lobby_ready(true)
	await _until(main.coop.can_start)
	await shot("room_endless")
	main.coop.start_run()
	await _until(func(): return main.screen_name == "start_shop")
	var h = main.coop
	for r in h.coop.runs: Run.leave(r)
	h.Coop.sync(h.coop, h._stop_done); h._changed()
	h.Coop.nextLoop(h.coop); h._save()
	main.coop_leave()
	await _until(func(): return main.coop == null)
	main.show_screen("coop", {}, true); await shot("room_saved")
	var host = load("res://godot/net/coop_session.gd").new()
	root.add_child(host)
	host.host_enet("Sam", 24932)
	main.coop_open().join_enet("Evan", "127.0.0.1:24932")
	main.show_screen("coop", {}, true)
	await _until(func(): return host.names.size() == 2)
	host.set_endless(true)
	await create_timer(0.3).timeout
	await shot("room_guest")

func P_best() -> void: main.progress.best["3"] = {"floor": 24, "won": 12, "seed": 1}

func _until(cond: Callable) -> void:
	for i in 1000:
		if cond.call(): return
		await process_frame

# a run this many loops on, with what it would have by then
func _far(r: Dictionary, loops: int) -> void:
	r.shop = null; r.phase = "map"; r.slots = 2
	for i in loops - 1: Run.nextLoop(r)
	r.visited = r.map.floors.slice(0, 5).map(func(row): return int(row[0].id))
	r.at = r.visited[-1]
	r.battles = {"won": 14, "lost": 3}
	r.lives = 1
	r.stats.merge({"crownsEarned": 1240.0, "bosses": loops - 1}, true)
	r.boons = {"vigor": 2, "might": 1, "tribute": 12}
	r.relics = Run.RELICS().slice(0, 9).map(func(x): return x.id)
	r.phase = "map"
	for id in ["h_fire", "d_frost", "e_storm", "o_earth", "u_shadow", "h_earth"]: Run.addToPool(r, id)
