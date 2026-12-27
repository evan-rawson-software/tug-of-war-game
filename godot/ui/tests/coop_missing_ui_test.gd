# A missing teammate on the game's own screens (Evan, 2026-12-24: "the game should be paused automatically when a player disconnects and only
# replaced by Ai if the other players all agree to continue without waiting. If a player returns, the ai stops playing for them"): this copy is the
# whole game with its real battle screen, its teammates are bare sessions over localhost. As the host it waits for others; as a guest it loses
# the connection itself in the middle of a fight, joins again by itself and goes on where the others are; it leaves and comes back by Rejoin.
#   godot --headless --path . -s godot/ui/tests/coop_missing_ui_test.gd [-- --shots DIR]   (pictures need a screen, or xvfb)
extends "res://godot/ui/tests/play_again_test.gd"

const Ctl := preload("res://godot/battle_ui/battle_controller.gd")
const Sim := preload("res://godot/sim/sim.gd")

var shots := ""
var ctls := {}      # session -> its controller; this copy's is the battle screen's

func _go() -> void:
	var args := OS.get_cmdline_user_args()
	if "--shots" in args: shots = args[args.find("--shots") + 1]; DirAccess.make_dir_recursive_absolute(shots)
	port = 26000 + OS.get_process_id() % 100 * 20
	steam = root.get_node("SteamService")
	steam.save_dir = "user://coop_missing_ui_test/save"; steam.local_dir = "user://coop_missing_ui_test/steam"
	steam.save_file("run", SAVED)
	root.get_node("GameSettings").guide.done = true
	root.get_node("GameSettings").coop.name = "Ash"
	root.get_node("GameSettings").forget_room()
	main = load("res://godot/ui/main.tscn").instantiate()
	main.chronicle.path = "user://coop_missing_ui_test/chronicle.json"
	root.add_child(main)
	main.show_screen("title", {}, true)
	for part in [_host_waits, _guest_drops, _too_late, _guest_leaves]:
		if shots == "" or part == _host_waits: await part.call()
	ok(catch.errors.is_empty(), "script errors: %s" % [catch.errors.slice(0, 5)])
	print("missing teammate UI test: %d checks, %d failed" % [checks, fails])
	quit(1 if fails else 0)

func shot(name: String) -> void:
	if shots == "": return
	await create_timer(1.0).timeout
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(shots.path_join(name + ".png"))
	print("shot ", name)

# a bare session's battle, as main.gd opens it
func _opens(setup: Dictionary, info: Dictionary, s: Session) -> void:
	var state := {}
	if info.get("late", false):
		var c := Ctl.new(); c.me = 2 * int(info.p)
		state = await s.catch_up(setup, c)
		if s.battle.get("b") != info.b: return
		if state.is_empty(): s.battle_closed(); return
	var ctl := Ctl.new()
	ctl.me = 2 * int(info.p); ctl.coop_names = s.battle_names()
	ctl.start(setup)
	if not state.is_empty(): ctl.adopt(state)
	s.attach(ctl)
	ctls[s] = ctl

# the first battle, everyone on their way into it
func battle(all: Array) -> void:
	var h: Session = all[0]
	ctls = {}
	for s in all: if s != main.coop: s.battle_started.connect(_opens.bind(s))
	for r in h.coop.runs:
		for id in ["h_fire", "o_earth", "e_storm"]: Run.addToPool(r, id)
		r.phase = "map"; r.shop = null
	Coop.travel(h.coop, h.coop.map.floors[0][0].id)
	h.coop.ready = h.coop.runs.map(func(r): return r.pool.map(func(e): return e.key))
	Coop.sync(h.coop); h._changed()
	ok(await until(func(): return main.battle_node != null and ctls.size() == all.size() - 1), "the battle opens")
	for s in all: s.vote_speed(4)
	await frames(5)

func mine(): return main.battle_node.ctl if main.battle_node != null else null

# the bare sessions build a little and are ready; so is this copy when `me_too`. Until `stop`
func play(all: Array, stop: Callable, me_too := true, sec := 90.0) -> bool:
	return await until(func():
		if stop.call(): return true
		for s in all:
			var c = ctls.get(s) if s != main.coop else mine()
			if c == null or c.net == null or c.st.is_empty(): continue
			if s != main.coop: c.advance(1 / 60.0)
			if c.st.phase != "build" or s.held() or s.battle_is_ready() or s == main.coop and not me_too: continue
			for id in c.loadout_ids():
				if c.side().gold < Sim.cost(c.side(), Sim.GD.DEF[id]): continue
				for i in 64:
					if Sim.canPlace(c.side(), Sim.GD.DEF[id], i % 8, i / 8, 0) and c.side().placed.size() < 2 + c.st.round:
						c.pick_card(id); c.rot = 0; c.place_at(Vector2i(i % 8, i / 8)); break
				break
			if c.side().placed.size(): c.start_round()
		return stop.call(), sec)

# ---- this copy hosts: it waits, asks, and goes on ----
func _host_waits() -> void:
	at = "host"
	var all: Array = await team(3, 0)
	var h: Session = all[0]
	all[2].leave(); all.remove_at(2)
	ok(await until(func(): return find("HoldTitle") != null), "between battles: the panel comes")
	ok(find("HoldTitle").text == "Cato left" and find("HoldContinue").text == "Continue (0/2)" and "If you continue, the AI plays for Cato." in texts(main.top_overlay()), "in few words: %s" % texts(main.top_overlay()))
	var before: Dictionary = h.coop.duplicate(true)
	main.run_act("leave", [])
	await frames()
	ok(h.coop.runs[0].phase == before.runs[0].phase, "nothing can be done meanwhile")
	main.kbd_mode = true
	main.focus_default()
	ok(find("HoldWait").has_focus(), "a controller starts on Wait")
	main.top_overlay().close()   # Escape
	await frames()
	ok(find("LeaveCoop") != null and main.top_overlay() != main._hold, "Escape opens the menu")
	main.top_overlay().close(); await frames()
	ok(main.top_overlay() == main._hold, "and closes it again")
	main.kbd_mode = false
	var cato := session("Cato")
	cato.join_enet("Cato", "127.0.0.1:%d" % port)
	ok(await until(func(): return find("HoldTitle") == null and not cato.view.is_empty()), "Cato is back: the panel goes")
	all.append(cato)
	await battle(all)
	h.paced = false; for s in all: s.paced = false
	ok(await play(all, func(): return mine().st.phase == "combat" and mine().st.round == (2 if shots == "" else 1) and mine().st.t > 6.0, true, 90.0 if shots == "" else 400.0), "in a fight")
	var c = mine()
	all[1].process_mode = Node.PROCESS_MODE_DISABLED   # Bryn's game hangs
	for s in all: s.room.PING = 0.25   # well inside the second of silence below, or Cato could count as gone too
	h.room.QUIET = 1.0
	for pl in h.room.players: pl.busy = 0   # a fast computer gets here while the time they are given to load still runs, in which nobody counts as silent
	Engine.time_scale = 0.1   # or the fight is over before the second of silence is
	ok(await play(all, func(): return find("HoldTitle") != null), "somebody hangs")
	Engine.time_scale = 1.0
	ok(find("HoldTitle").text == "Bryn disconnected", "it says so: %s" % texts(main.top_overlay()))
	var t: float = c.st.t
	await create_timer(0.5).timeout
	ok(c.st.t == t and c.st.phase == "combat", "the fight stands still (%.2f, %.2f)" % [t, c.st.t])
	await shot("1 a player disconnects")
	find("HoldContinue").pressed.emit()
	ok(await until(func(): return find("HoldContinue").text == "Continue (1/2)"), "one of two agrees")
	await shot("2 one agreed")
	all[2].agree(true)
	ok(await until(func(): return find("HoldTitle") == null), "both do")
	ok("The AI is playing for Bryn." in texts(main.battle_node.hud.news), "a line says who plays now: %s" % texts(main.battle_node.hud.news))
	var going: Array = [all[0], all[2]]
	ok(await play(going, func(): return c.st.t > t + 1.0 or c.st.round > 2), "and it goes on")
	h.room.QUIET = 60.0
	var old: Session = all[1]
	all[1] = session("Bryn")
	all[1].battle_started.connect(_opens.bind(all[1])); all[1].paced = false
	all[1].join_enet("Bryn", "127.0.0.1:%d" % port)
	ok(await play(going, func(): return not h.coop.away[1]), "Bryn starts the game again and is back in the battle")
	old.free()
	ok("Bryn is back." in texts(main.battle_node.hud.news), "the line says it: %s" % texts(main.battle_node.hud.news))
	var r: int = c.st.round
	ok(await play(all, func(): return c.st.phase == "over" or c.st.round >= r + 2), "all three play on")
	await play(all, func(): return all[1].battle_hashes.size() >= h.battle_hashes.size() or all[1].battle_hashes.size() > 2, false, 20.0)   # a guest is a moment behind the host
	ok(h.desyncs == 0 and all[1].battle_hashes.size() > 2 and all[1].battle_hashes.all(func(x): return x in h.battle_hashes), "the same battle for everyone (%d rounds)" % all[1].battle_hashes.size())
	await close(all)

# ---- the battle it is catching up with ends, and the next one starts ----
func _too_late() -> void:
	at = "too late"
	var all: Array = await team(3, 1)
	var h: Session = all[0]
	for s in all: s.paced = false
	await battle(all)
	ok(await play(all, func(): return mine().st.phase == "combat" and mine().st.round == 3 and mine().st.t > 5.0), "in the third round's fight")
	h.room._drop(h.room.players[1])
	ok(await until(func(): return main.catching_up(), 25.0), "it catches up")
	var b: int = main.coop.battle.b
	main.coop._guest_bstart({"b": b + 1, "setup": h.battle.setup.duplicate(true), "names": h.coop.names, "away": h.coop.away})
	ok(await until(func(): return main.battle_node != null and not main.catching_up()), "the next battle opens")
	await frames(20)
	ok(main.coop.battle.get("b") == b + 1 and mine().net == main.coop and mine().st.round == 1 and mine().st.phase == "build", "and stays open: %s" % [main.coop.battle.get("b")])
	ok(not main.getting_back(), "nothing says it is still getting back")
	all[1] = main.coop
	await close(all)

# ---- this copy is a guest and loses the connection in a fight ----
func _guest_drops() -> void:
	at = "guest"
	var gs := root.get_node("GameSettings")
	var all: Array = await team(3, 1)
	var h: Session = all[0]
	ok(gs.coop.last.kind == "enet" and gs.coop.last.host == "Ash", "it remembers whose room it is in: %s" % [gs.coop.get("last")])
	for s in all: s.paced = false
	await battle(all)
	ok(await play(all, func(): return mine().st.phase == "combat" and mine().st.round == 3 and mine().st.t > 5.0), "in the third round's fight")
	var was: Session = main.coop
	h.room._drop(h.room.players[1])   # the connection breaks
	ok(await until(func(): return main.coop != was and find("HoldTitle") != null), "the connection is lost")
	ok(find("HoldTitle").text == "Connection lost", "it says so: %s" % texts(main.top_overlay()))
	ok(await until(func(): return h.held()), "the others wait")
	ok(await until(func(): return main.battle_node != null and not h.held() and find("HoldTitle") == null, 25.0), "it gets back into the battle by itself (%s, %s)" % [main.screen_name, h.hold])
	all[1] = main.coop
	main.coop.paced = false
	var c = mine()
	ok(c != null and main.coop.battle_at() >= minf(h.battle_at(), all[2].battle_at()) - 1.0 and c.st.round >= 3 and h.coop.away == [false, false, false], "where the others are: %s, the host %s" % [[c.st.round, c.st.phase, c.st.t] if c != null else null, [ctls[h].st.round, ctls[h].st.phase, ctls[h].st.t]])
	if c == null: return
	ok(main.battle_node.view.units.get_child_count() > 0, "its units are on the lane")
	ok(await play(all, func(): return c.st.phase == "build" and all.all(func(s): return (s.battle.ctl.st.round if s.battle.ctl != null else 0) == c.st.round and s.battle.ctl.st.phase == "build"), false), "the round ends")
	var had: int = c.side().mine
	c.side().gold += 5000.0; ctls[h].st.sides[2].gold += 5000.0; ctls[all[2]].st.sides[2].gold += 5000.0
	c.upgrade_mine()
	ok(await play(all, func(): return ctls[h].st.sides[2].mine == had + 1, false, 10.0), "its own actions count again")
	ok(await play(all, func(): return c.st.phase == "over" or c.st.round >= 6), "it builds and plays on")
	await play(all, func(): return main.coop.battle_hashes.all(func(x): return x in h.battle_hashes), false, 20.0)   # the host may still be in that round's fight
	ok(h.desyncs == 0 and main.coop.battle_hashes.size() > 2 and main.coop.battle_hashes.all(func(x): return x in h.battle_hashes), "in step with the others (%d differ; %s, the host %s)" % [h.desyncs, main.coop.battle_hashes, h.battle_hashes])
	# the host's game is gone for good: it tries for a while, then says where the run is
	main.coop.room.SILENT = 1.0
	h.room.shut = true; h.over = true
	h.transport.close()
	ok(await until(func(): return not main._rejoin.is_empty() and find("StopRejoining") != null), "the host is gone: it tries again")
	main._rejoin.until = 0
	ok(await until(func(): return main._rejoin.is_empty() and find("Error") != null, 20.0), "and gives up in the end")
	ok("Couldn't rejoin Ash." in texts(main.screen) and find("Rejoin").text == "Rejoin Ash", "with a way to try later: %s" % texts(main.screen))
	gs.forget_room()
	await close([null, null, all[2]])

# ---- leaves by the menu and comes back by the co-op screen ----
func _guest_leaves() -> void:
	at = "leaves"
	var gs := root.get_node("GameSettings")
	var all: Array = await team(2, 1)
	var h: Session = all[0]
	main.coop_leave()
	ok(await until(func(): return main.coop == null and main.screen_name == "title"), "out")
	ok(await until(func(): return h.held()), "the host waits")
	h.agree(true)
	ok(h.coop.away[1] and h.coop.runs[1].phase == "map", "or lets the AI play")
	main.show_screen("coop", {}, true); await frames()
	ok(find("Rejoin") != null and find("Rejoin").text == "Rejoin Ash", "the co-op screen has the way back")
	find("Rejoin").pressed.emit()
	ok(await until(func(): return main.coop != null and not main.run.is_empty() and main.screen_name == "map"), "and it works (on %s)" % main.screen_name)
	ok(await until(func(): return not h.coop.away[1]) and find("HoldTitle") == null, "the AI stops")
	all[1] = main.coop
	h.leave()
	ok(await until(func(): return main.coop == null and main.screen_name == "title") and not gs.coop.has("last"), "the host closes the room: nothing to go back to")
	main.show_screen("coop", {}, true); await frames()
	ok(find("Rejoin") == null, "and nothing offers it")
	await close([all[0]])
