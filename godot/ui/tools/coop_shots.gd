# Screenshots of the co-op screens, for looking them over (not a test). This copy is the host and draws; two guests
# join as headless copies driven by godot/ui/tests/coop_ui_test.gd's player role. Needs a display:
#   xvfb-run -a -s "-screen 0 1920x1080x24" godot --path . --rendering-driver opengl3 --windowed --resolution 1920x1080 \
#     -s godot/ui/tools/coop_shots.gd -- --instant --out /some/dir [--port 24900]
# Shots: the title's Co-op entry, host and join, the room (waiting, players in, everyone ready), the starting shop with the
# team strip, the map's vote, the waiting screen, a co-op battle (build with Ready, combat with every player's rings),
# and the co-op pause menu.
extends SceneTree

const Run := preload("res://godot/run/run.gd")
const Coop := preload("res://godot/run/coop.gd")

var main: Node
var out := "user://coop_shots"
var port := 24900
var pids := []

func _init() -> void:
	_go.call_deferred()

func wait(sec: float) -> void:
	await create_timer(sec).timeout

func settle(extra := 0.6) -> void:
	for i in 300:
		await process_frame
		if main.pictures.pending() == 0 and i > 20: break
	await wait(extra)

func shot(name: String) -> void:
	await RenderingServer.frame_post_draw
	var img := root.get_texture().get_image()
	var path := out.path_join(name + ".png")
	img.save_png(path)
	print("shot ", path, " ", img.get_size())

func find_button(nd: Node, prefix: String) -> Button:
	for c in nd.get_children():
		if c is Button and c.text.begins_with(prefix) and c.is_visible_in_tree():
			return c
		var f := find_button(c, prefix)
		if f: return f
	return null

func until(cond: Callable, sec := 60.0) -> bool:
	var t0 := Time.get_ticks_msec()
	while (Time.get_ticks_msec() - t0) / 1000.0 < sec:
		if cond.call(): return true
		await process_frame
	return false

func _go() -> void:
	var args := OS.get_cmdline_user_args()
	if "--out" in args: out = args[args.find("--out") + 1]
	if "--port" in args: port = int(args[args.find("--port") + 1])
	DirAccess.make_dir_recursive_absolute(out)
	var steam: Node = root.get_node("SteamService")
	steam.save_dir = "user://coop_shots/save"
	steam.local_dir = "user://coop_shots/steam"
	var gs: Node = root.get_node("GameSettings")
	gs.guide.done = true
	gs.coop.name = "Evan"
	main = load("res://godot/ui/main.tscn").instantiate()
	main.chronicle.path = "user://coop_shots/chronicle.json"
	main.coop_port = port
	root.add_child(main)
	main.echo_store.own_dir = "user://coop_shots/echoes"
	await wait(0.5)
	main.show_screen("title", {}, true)
	await settle(1.2)
	var cb := find_button(main.screen, "Co-op")
	cb.grab_focus()
	await settle(0.5)
	await shot("01_title_coop")
	cb.pressed.emit()
	await settle(1.0)
	await shot("02_coop_host_join")
	main.screen.find_child("HostIp", true, false).pressed.emit()
	await settle(1.0)
	await shot("03_room_waiting")
	# two guests join (headless copies that play by themselves)
	for p in [1, 2]:
		var a := ["--headless", "--path", ProjectSettings.globalize_path("res://"), "-s", "res://godot/ui/tests/coop_ui_test.gd", "--",
			"--role", "guest", "--p", str(p), "--n", "3", "--seed", "77", "--port", str(port), "--out", out.path_join("guest%d.json" % p),
			"--mode", "real", "--instant", "--coop-port", str(port)]
		pids.append(OS.create_process(OS.get_executable_path(), a))
	await until(func(): return main.coop != null and main.coop.names.size() == 3, 90.0)
	await settle(0.4)
	await shot("04_room_players")
	await until(func(): return main.coop.can_start(), 60.0)
	await settle(0.4)
	await shot("05_room_ready")
	main.screen.find_child("StartRun", true, false).pressed.emit()
	await until(func(): return main.screen_name == "start_shop", 30.0)
	await settle(1.2)
	await shot("06_start_shop_team")
	var did_map := false
	var did_wait := false
	var did_stop := false
	var guard := 0
	while guard < 4000:
		guard += 1
		await wait(0.1)
		if main.battle_node != null:
			await _battle()
			break
		var name: String = main.screen_name
		var run: Dictionary = main.run
		if run.is_empty(): continue
		var c: Dictionary = run.coop
		if not did_stop and name in ["shop", "event", "anvil", "camp"]:
			did_stop = true
			await settle(1.0)
			await shot("09b_stop_" + name)
		match name:
			"start_shop":
				for i in run.shop.items.size():
					if Run.isSpawner(run.shop.items[i].id) and Run.buyBlock(run, i) == "":
						main.screen._buy(i); break
				await wait(0.4)
				for k in 2:
					var bg: Button = main.screen.find_child("BeginRun", true, false) if main.screen_name == "start_shop" else null
					if bg != null and not bg.disabled: bg.pressed.emit(); await wait(0.4)
			"offer":
				var s = main.screen
				if run.offer.get("relics") != null and run.offer.relics.size(): s._take_index(0)
				elif s.shelf != null and not s.shelf.items.is_empty(): s._take_index(0)
				await wait(0.6)
			"map":
				if c.votes[c.me] != null: continue
				var reach: Array = Coop.reachable({"phase": c.phase, "at": run.at, "map": run.map, "runs": [run]})
				var theirs = null
				for i in c.votes.size():
					if i != c.me and c.votes[i] != null: theirs = c.votes[i]
				if not did_map:
					if theirs == null: continue   # wait for a guest's vote, so the map shows one
					await settle(1.0)
					await shot("07_map_votes")
					main.screen._scout(theirs)
					await settle(0.8)
					await shot("08_map_vote_sheet")
					did_map = true
					# the waiting screen, as it shows once you have locked in and the others haven't (drawn from a copy of
					# this view with that state: the guests here are too quick to catch it)
					var real_run: Dictionary = main.run
					var fake: Dictionary = real_run.duplicate()
					fake.coop = real_run.coop.duplicate()
					fake.at = int(theirs)
					fake.coop.phase = "loadout"
					fake.coop.ready = [true, true, false]
					fake.coop.done = [true, true, false]
					fake.coop.extra = Run.node(real_run, theirs).get("extra", []).map(func(e): return e.name)
					main.run = fake
					main.show_screen("coop_wait", {}, true)
					await settle(1.0)
					await shot("09_coop_wait")
					# a market with the team strip over it (also drawn from a copy of this view)
					var fr: Dictionary = real_run.duplicate(true)
					fr.phase = "shop"
					fr.crowns = 120.0
					fr.shop = Run.makeShop(fr)
					fr.coop.done = [false, true, false]
					main.run = fr
					main.show_screen("shop", {}, true)
					await settle(1.0)
					await shot("09b_shop_team")
					main.run = real_run
					main.show_screen("map", {}, true)
					await settle(0.5)
				else:
					main.screen._scout(theirs if theirs != null else reach[0])
					await wait(0.3)
				var vb := find_button(main.screen, "Vote for this stop")
				if vb: vb.pressed.emit()
				await wait(0.8)
			"loadout":
				var sb := find_button(main.screen, "Lock in my loadout")
				if sb: sb.pressed.emit()
				await wait(0.5)
			"coop_wait":
				if not did_wait:
					did_wait = true
					await settle(0.8)
					await shot("09_coop_wait")
			"shop":
				find_button(main.screen, "Leave market").pressed.emit(); await wait(0.6)
			"event":
				var s = main.screen
				if run.event.kind == "upgrade" and s._shelf: s._shelf.activated.emit(0)
				else: find_button(s, "Leave").pressed.emit()
				await wait(0.6)
			"anvil":
				var s = main.screen
				if s._shelf: s._shelf.activated.emit(0)
				else: find_button(s, "Leave without").pressed.emit()
				await wait(0.6)
			"camp":
				find_button(main.screen, "Leave without").pressed.emit(); await wait(0.6)
	for pid in pids:
		if OS.is_process_running(pid): OS.kill(pid)
	quit()

func _battle() -> void:
	var scr = main.battle_node
	var ctl = scr.ctl
	await wait(3.0)
	scr.hud.hide_banner()
	for k in 3:
		var ids: Array = ctl.loadout_ids()
		ctl.pick_card(ids[k % ids.size()])
		var cells: Array = ctl.ok_cells().keys()
		if cells.size(): ctl.cell_tap(cells[cells.size() / 2].x, cells[cells.size() / 2].y)
		await wait(0.4)
	ctl.deselect()
	await settle(1.0)
	await shot("10_battle_build")
	# a later round, when every player's army is out on the lane
	for r in 3:
		await until(func(): return ctl.st.phase == "build", 60.0)
		if r > 0:
			for k in 2:
				var ids: Array = ctl.loadout_ids()
				ctl.pick_card(ids[(k + r) % ids.size()])
				var cells: Array = ctl.ok_cells().keys()
				if cells.size(): ctl.cell_tap(cells[0].x, cells[0].y)
				await wait(0.3)
			ctl.deselect()
		if r == 1:
			await settle(0.5)
			await shot("11_battle_build_round2")
		scr.hud.start_btn.pressed.emit()   # Ready
		await until(func(): return ctl.st.phase == "combat", 60.0)
		if r == 2:
			await wait(9.0)
			scr.hud.hide_banner()
			await wait(0.4)
			await shot("12_battle_combat")
			main.open_pause()
			await settle(0.6)
			await shot("13_pause_coop")
			main.overlays.get_child(0).close()
			break
		await until(func(): return ctl.st.phase != "combat", 40.0)
