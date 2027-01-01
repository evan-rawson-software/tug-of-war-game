# Screenshots of a won run that goes on in Endless (not a test). Needs a display:
#   xvfb-run -a -s "-screen 0 1920x1080x24" godot --path . --rendering-driver opengl3 --windowed --resolution 1920x1080 \   (both 1280x800 for the Steam Deck)
#     -s godot/ui/tools/go_on_shots.gd -- --instant --out /some/dir [--only name] [--text 1.3]
extends "res://godot/ui/tools/endless_run_shots.gd"

const Coop := preload("res://godot/run/coop.gd")

func take() -> void:
	root.scaling_3d_scale = 0.3
	RenderingServer.render_loop_enabled = false
	await open("user://go_on_shots", true)
	await wait(0.4)
	main.force_standin = true
	main.progress.by.odrane.open = 2
	if want("solo"):
		_won("odrane", 2)
		main.go(); await shot("solo_win")
		main.start_new(); await wait(0.5); await shot("solo_asks"); main.overlays_close_all()
		main.to_title(); await wait(0.5); await shot("solo_title")
		main.continue_run(); await wait(0.5)
		main.go_on(); await wait(0.5); await shot("solo_prize")
		var r: Dictionary = main.run
		Run.pick(r, "boon", 0); Run.pick(r, "relic", 0); Run.skip(r)
		main._loop_seen = 1
		main.go(); await wait(0.5); await shot("solo_loop_2")
		main.overlays_close_all()
		for i in 3: Run.nextLoop(r)
		r.visited = r.map.floors.slice(0, 5).map(func(row): return int(row[0].id)); r.at = r.visited[-1]
		r.battles = {"won": 23, "lost": 2}; r.boons = {"vigor": 3, "might": 1, "tribute": 2}
		r.relics = Run.RELICS().slice(0, 9).map(func(x): return x.id)
		r.phase = "over"; r.result = "lost"; r.lives = 0
		main.beaten = "Beaten by Deepwood Pact's Wisps"
		main.go(); await shot("solo_end")
		main.show_screen("history", {}, true); await shot("history")
	if want("normal"):   # nothing to unlock
		main.progress.by.odrane.open = 5
		_won("odrane", 0)
		main.go(); await shot("normal_win")
	main.run = {}
	if want("team"): await _team()

func _won(who: String, tier: int) -> void:
	main.begin(who, tier)
	var r: Dictionary = main.run
	_stuff(r)
	r.phase = "loadout"
	Run.finishBattle(r, true)
	main.chronicle.record_battle(r, Run.node(r, r.at), true, "", ["h_fire"], {"summary": {"kills": 40, "rounds": 12}})

func _stuff(r: Dictionary) -> void:
	r.shop = null; r.slots = 2; r.lives = 2
	r.visited = r.map.floors.map(func(row): return int(row[0].id)); r.at = r.visited[-1]
	r.battles = {"won": 7, "lost": 1}
	r.stats.crownsEarned = 410.0
	r.relics = Run.RELICS().slice(0, 4).map(func(x): return x.id)
	for id in ["h_fire", "d_frost", "e_storm", "o_earth", "u_shadow", "h_earth"]: Run.addToPool(r, id)

# a team of three that has won: one wants to go on, then this player too, as the host and as a guest
func _team() -> void:
	var port := 24000 + OS.get_process_id() % 1000
	main.coop_open().host_enet("Evan", port)
	main.show_screen("coop", {}, true)
	var friends := []
	for k in ["Sam", "Ana"]:
		var s = load("res://godot/net/coop_session.gd").new()
		root.add_child(s)
		s.join_enet(k, "127.0.0.1:%d" % port)
		s.lead("odrane" if k == "Sam" else "hadrum")
		friends.append(s)
		await _until(func(): return main.coop.names.size() == friends.size() + 1)
	for s in friends: s.set_lobby_ready(true)
	await _until(main.coop.can_start)
	main.coop.start_run()
	await _until(func(): return main.screen_name == "start_shop")
	var h = main.coop
	for r in h.coop.runs: _stuff(r)
	h.coop.at = h.coop.runs[0].at; h.coop.visited = h.coop.runs[0].visited; h.coop.lives = 2; h.coop.phase = "battle"
	Coop.link(h.coop)
	h.settle_battle(true)
	await _until(func(): return main.screen_name == "end")
	await wait(0.5)
	friends[0].go_on(true)
	await _until(func(): return h.coop.more[1])
	await shot("team_win")
	main.go_on()
	await wait(0.3)
	await shot("team_win_mine")
	main.screen.find_child("PlayAgain", true, false).pressed.emit(); await wait(0.5); await shot("team_asks"); main.overlays_close_all()
	friends[1].play_again()
	await _until(func(): return not h.can_go_on())
	await wait(0.5); await shot("team_again")
	main.coop_leave()
	await _until(func(): return main.coop == null)
	main.show_screen("coop", {}, true); await shot("team_saved")
