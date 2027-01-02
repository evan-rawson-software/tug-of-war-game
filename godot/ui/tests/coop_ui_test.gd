# Co-op through the game's own screens: a host and 1-3 guests, each a separate headless copy of the whole game
# (godot/ui/main.tscn), meet over Direct IP on localhost by pressing the co-op screen's buttons (Co-op on the title, Host
# on this network, the address field and Join, I'm ready, Start the run), then play a whole co-op run through the run
# screens' buttons: each player's own starting shop, the map's vote, markets, events, the Anvil, the waiting
# screen, and battles, either the stand-in (the host picks each result) or the real battle screen on every copy,
# kept in step by the session. Checks every copy ends with the same view of the run and, with real battles, the same
# fingerprint after every round, and that no script error happened anywhere. The team of four, with stand-in battles, presses Play again and plays a second
# whole run. Before that, in one process and with the screens'
# fades on: votes that come almost together, and what stands in the battle's way when it opens.
#   godot --headless --path . -s godot/ui/tests/coop_ui_test.gd            [-- --only fades | standin | real]   (all.gd plays the three side by side)
#   godot --headless --path . -s godot/ui/tests/coop_ui_test.gd -- --quick (stand-in, 2 players)
extends SceneTree

const Coop := preload("res://godot/run/coop.gd")
const CoopSession := preload("res://godot/net/coop_session.gd")
const Run := preload("res://godot/run/run.gd")
const RT := preload("res://godot/tests/scripted.gd")
const Sim := preload("res://godot/sim/sim.gd")

var args: PackedStringArray
var fails := 0

func _init() -> void:
	args = OS.get_cmdline_user_args()
	if "--role" in args: _player.call_deferred()
	else: _conduct.call_deferred()

func arg(name: String, dflt: String) -> String:
	var i := args.find(name)
	return args[i + 1] if i >= 0 and i + 1 < args.size() else dflt

# ======================= the conductor =======================
func _conduct() -> void:
	var dir := OS.get_temp_dir().path_join("tow_coop_ui_%d" % OS.get_process_id())
	DirAccess.make_dir_recursive_absolute(dir)
	var all := [
		{"name": "2 players, real battle screens", "n": 2, "seed": 12, "mode": "real"},
		{"name": "4 players, stand-in battles", "n": 4, "seed": 13, "mode": "standin", "runs": 2},
	]
	var scen: Array = [{"name": "2 players, stand-in battles", "n": 2, "seed": 14, "mode": "standin"}] if "--quick" in args else all
	if "--only" in args: scen = all.filter(func(x): return x.mode == arg("--only", ""))
	for how in [] if "--only" in args and arg("--only", "") != "fades" else ["as a guest", "alone with a player who left", "split, as a guest", "split, as the host", "split, and the room closes during the roll", "split, with Calm effects"]:
		var bad := await _together(how, 20000 + OS.get_process_id() % 100 * 20 + how.length() * 2)
		print("%s votes almost together, %s" % ["OK  " if bad == 0 else "FAIL", how])
		fails += bad
	var k := 0
	for sc in scen:
		k += 1
		var t0 := Time.get_ticks_msec()
		var f := await _scenario(sc, dir, 22000 + OS.get_process_id() % 100 * 20 + k * 3)   # its own ports, so two copies of the project can be tested at once
		print("%s %s (%.0f s)" % ["OK  " if f == 0 else "FAIL", sc.name, (Time.get_ticks_msec() - t0) / 1000.0])
		fails += f
	print("co-op UI test: %d scenarios, %s" % [scen.size(), "all match" if fails == 0 else "%d failures" % fails])
	quit(1 if fails else 0)

# The game with its fades on and one other player, a bare session. As a guest: the other's vote comes right after this
# player's own, and the battle opens while the waiting screen fades in. As the host: the guest has left, so this player's vote
# opens the battle at once. Split: the two vote for different stops, and the map shows the roll (vote_roll.gd) before the battle
func _together(how: String, port: int) -> int:
	var host: bool = how in ["alone with a player who left", "split, as the host"]
	var split := how.begins_with("split")
	var bad := []
	root.get_node("GameSettings").access.calm = "Calm" in how
	var check := func(cond: bool, what: String): if not cond: bad.append(what)
	var steam: Node = root.get_node("SteamService")
	steam.save_dir = "user://coop_ui_test_0/save"; steam.local_dir = "user://coop_ui_test_0/steam"
	root.get_node("GameSettings").guide.done = true
	main = load("res://godot/ui/main.tscn").instantiate()
	main.chronicle.path = "user://coop_ui_test_0/chronicle.json"
	root.add_child(main)
	main.show_screen("title", {}, true)
	var other := CoopSession.new()
	root.add_child(other)
	var ours = main.coop_open()
	var h = ours if host else other
	var g = other if host else ours
	h.seed_override = 5
	Run.CFG().branching = split   # a single path has no split votes
	h.host_enet("Ash", port); g.join_enet("Bryn", "127.0.0.1:%d" % port)
	var until := func(cond: Callable, sec := 20.0) -> bool:
		var to := Time.get_ticks_msec() + int(sec * 1000)
		while not cond.call():
			if Time.get_ticks_msec() > to: return false
			await process_frame
		return true
	check.call(await until.call(func(): return h.names.size() == 2), "the guest gets in")
	g.set_lobby_ready(true)
	check.call(await until.call(h.can_start), "the guest gets ready")
	h.start_run()
	check.call(await until.call(func(): return main.screen_name == "start_shop" and not main.busy), "the starting shop shows")
	for r in h.coop.runs:   # past the starting shops
		Run.addToPool(r, "h_fire"); Run.addToPool(r, "o_earth")
		Run.leave(r)
	Coop.sync(h.coop); h._changed()
	check.call(await until.call(func(): return main.screen_name == "map" and not main.busy), "the map shows")
	if host and not split:   # the headings in the middle of the screen stay clear of the team strip (drawn from copies of this view)
		var real: Dictionary = main.run
		for what in [{"phase": "upgrade"}, {"phase": "event", "event": {"kind": "bargain", "id": "duel", "title": "The Glass Duel"}}, {"phase": "event", "event": {"kind": "star", "title": "The Hollow Star"}}]:
			main.run = real.merged(what, true)
			main.show_screen(main.PHASES[what.phase], {}, true); await frames(3)
			var over: Array = main.screen.find_children("*", "TextureRect", true, false).filter(func(x): return x.is_visible_in_tree() and x.get_global_rect().intersects(main.team_strip.get_global_rect()))
			check.call(main.team_strip.visible and over.is_empty(), "the %s screen runs under the team strip (%s, %s)" % [what.phase, main.team_strip.get_global_rect(), over.map(func(x): return x.get_global_rect())])
			if "--shots" in args:
				await create_timer(1.5).timeout; await RenderingServer.frame_post_draw
				root.get_texture().get_image().save_png(arg("--shots", "").path_join(what.phase + ".png"))
		main.run = real
		main.show_screen("map", {}, true); await frames(2)
	var to: int = h.coop.map.floors[0][0].id
	if split: to = h.coop.map.floors[0][-1].id
	if host and not split:
		g.leave()
		check.call(await until.call(func(): return main._hold != null and main._hold.find_child("HoldContinue", true, false) != null), "the game waits for the guest")
		main._hold.find_child("HoldContinue", true, false).pressed.emit(); await frames(2)
		check.call(h.coop.away[1] and main.top_overlay() == null, "the guest is away")
	elif host:
		g.view_changed.connect(func(v):
			if v.coop.phase == "loadout" and not v.coop.ready[1]: g.act.call_deferred("ready", [v.pool.map(func(e): return e.key)]))
		g.act("vote", [h.coop.map.floors[0][0].id])
		check.call(await until.call(func(): return h.coop.votes[1] != null), "the guest's vote comes in")
	else:   # the other player answers every step at once
		h.view_changed.connect(func(v):
			if v.coop.phase == "vote" and v.coop.votes[1] != null and v.coop.votes[0] == null: h.act.call_deferred("vote", [h.coop.map.floors[0][0].id])
			elif v.coop.phase == "loadout" and not v.coop.ready[0]: h.act.call_deferred("ready", [v.pool.map(func(e): return e.key)]))
	await create_timer(0.3).timeout
	main.travel(to)
	if split:
		var shown: bool = await until.call(func(): return main.screen_name == "map" and main.screen.find_child("VoteRoll", true, false) != null)
		check.call(shown, "a split vote shows its roll")
		if shown:
			var light = main.screen.find_child("VoteRoll", true, false)
			var roll: Dictionary = main.run.coop.roll
			check.call(roll == h.coop.roll and roll.votes[0] != roll.votes[1] and roll.votes[roll.by] == roll.to and h.coop.at == roll.to, "every copy has the same roll")
			main.screen._pick(to)
			check.call(main.sel_node == null and main.screen._sheet == null, "nothing can be picked while it rolls")
			check.call((light._way.size() == 1) == ("Calm" in how), "the light goes round (%d)" % light._way.size())
			if "closes" in how:
				h.leave()
				check.call(await until.call(func(): return main.screen_name == "title" and not main.busy), "the title shows")
				await create_timer(3.0).timeout
				check.call(main.screen_name == "title" and main._rolling == 0 and not main.busy and main.coop == null, "and stays")
				for x in bad: print("  ", x)
				other.queue_free(); main.queue_free()
				await frames(3)
				return bad.size()
			check.call(await until.call(func(): return light._at == light._way.size() - 1), "it comes to rest")
			check.call(main.screen_name == "map" and light._way[-1].tooltip_text.begins_with(h.names[roll.by]) and light._way[-1].col.is_equal_approx(Coop.color(roll.by)), "on the drawn player's vote")
	check.call(await until.call(func(): return main.battle_node != null, 10.0), "the battle never opened (on %s, %s)" % [main.screen_name, h.coop.phase])
	if main.battle_node != null:
		await create_timer(1.0).timeout   # every fade is over
		check.call(main.screen == null and main.holder.get_child_count() == 0 and not main.hud.visible and not main.stage.visible and main.curtain.color.a == 0.0 and not main.busy,
			"something lies over the battle (%s, bar %s, stage %s, curtain %.2f)" % [main.screen_name, main.hud.visible, main.stage.visible, main.curtain.color.a])
		var says: Array = main.battle_node.hud.partners.find_children("*", "Label", true, false).map(func(x): return x.text)
		check.call(says.any(func(t): return t in main.battle_node.ctl.coop_names) and not says.any(func(t): return t.begins_with("Player ")), "your partner has their name from the start (%s)" % [says])
		if host and not split:
			var ctl = main.battle_node.ctl
			ctl.start_round()
			check.call(ctl.st.phase == "combat" and ctl.st.sides[2].placed.size() > 0, "the base of the player who left is built as the round starts")
	main.coop_leave()
	if not host: other.leave()
	await create_timer(1.0).timeout
	if host and not split:   # after leaving in the middle of a battle a new room's run starts too (critic pass 20: it stayed in the lobby)
		var again = main.coop_open()
		var friend := CoopSession.new()
		root.add_child(friend)
		again.host_enet("Ash", port + 1); friend.join_enet("Bryn", "127.0.0.1:%d" % (port + 1))
		check.call(await until.call(func(): return again.names.size() == 2), "the guest gets into the second room")
		friend.set_lobby_ready(true)
		check.call(await until.call(again.can_start), "and gets ready")
		again.start_run()
		check.call(await until.call(func(): return main.screen_name == "start_shop" and not main.busy, 8.0), "the second room's run shows its starting shop (on %s)" % main.screen_name)
		# a partner's purchase redraws this market: the next click still counts
		main._refreshed_at = -9999; main._acted = false
		main.show_screen("start_shop", {}, true)
		check.call(main._refreshed_at == -9999, "a redraw that isn't your doing blocks no click")
		main._acted = true
		main.show_screen("start_shop", {}, true)
		check.call(main._refreshed_at > 0 and not main._acted, "your own does, for a moment")
		main.coop_leave()
		await create_timer(0.5).timeout
		friend.queue_free()
	for x in bad: print("  ", x)
	other.queue_free(); main.queue_free()
	await frames(3)
	return bad.size()

func _scenario(sc: Dictionary, dir: String, port: int) -> int:
	var outs := []
	var pids := []
	for p in sc.n:
		var out := dir.path_join("ui_p%d_%d.json" % [p, port])
		if FileAccess.file_exists(out): DirAccess.remove_absolute(out)
		outs.append(out)
		var a := ["--headless", "--path", ProjectSettings.globalize_path("res://"), "-s", "res://godot/ui/tests/coop_ui_test.gd", "--",
			"--role", "host" if p == 0 else "guest", "--p", str(p), "--n", str(sc.n), "--seed", str(sc.seed), "--port", str(port),
			"--out", out, "--mode", sc.mode, "--instant", "--coop-port", str(port)]
		if sc.mode == "standin": a.append("--standin")
		if sc.has("runs"): a.append_array(["--runs", str(sc.runs)])
		pids.append(OS.create_process(OS.get_executable_path(), a))
		if p == 0: await create_timer(2.0).timeout
	var t0 := Time.get_ticks_msec()
	var limit := 900.0 if sc.mode == "real" else 400.0
	while true:
		await create_timer(0.5).timeout
		var running := 0
		for pid in pids:
			if OS.is_process_running(pid): running += 1
		if running == 0: break
		if (Time.get_ticks_msec() - t0) / 1000.0 > limit:
			print("  timed out; stopping the players")
			for pid in pids:
				if OS.is_process_running(pid): OS.kill(pid)
			break
	var f := 0
	var res := []
	for o in outs:
		var txt := FileAccess.get_file_as_string(o)
		res.append(JSON.parse_string(txt) if txt != "" else null)
	var host = res[0]
	if host == null:
		print("  no result from the host"); return 1
	for i in sc.n:
		var g = res[i]
		if g == null:
			print("  no result from copy %d" % i); f += 1; continue
		if g.errors.size():
			print("  copy %d errors: " % i, g.errors.slice(0, 6)); f += 1
		if g.phase != "over":
			print("  copy %d didn't reach the end of the run (%s, on %s)" % [i, g.phase, g.get("screen")]); f += 1
		if i > 0:
			var p := int(g.me)
			if p < 1 or p >= host.expected.size() or g.final != host.expected[p]:
				print("  player %d's last view differs from the host's" % p); f += 1
			if sc.mode == "real" and (g.battle_hashes != host.battle_hashes):
				print("  player %d's battle fingerprints differ (%d vs %d)" % [p, g.battle_hashes.size(), host.battle_hashes.size()]); f += 1
	if int(host.run) != sc.get("runs", 1): print("  %d runs were played" % int(host.run)); f += 1
	if int(host.get("desyncs", 0)) != 0:
		print("  %d battle fingerprints differed from the host's" % int(host.desyncs)); f += 1
	print("  %s: %s %s; screens seen: %s; %d battle rounds checked" % [sc.name, host.result, host.battles, ", ".join(host.screens), host.battle_hashes.size()])
	return f

# ======================= a player: the whole game, driven through its screens =======================
var main: Node
var p := 0
var n := 2
var mode := "standin"
var rng := RandomNumberGenerator.new()
var coin := RandomNumberGenerator.new()
var out_path := ""
var catch := Catch.new()
var errors := []
var screens_seen := {}
var shop_new := true      # the starting shop: this copy has just opened it
var spent := 0
var final_hash := ""
var expected := []
var done := false

class Catch extends Logger:
	var errors := []
	func _log_error(_function: String, file: String, line: int, code: String, rationale: String, _editor_notify: bool, error_type: int, _script_backtraces: Array) -> void:
		if error_type == ERROR_TYPE_WARNING: return
		if file.contains("steam") or code.contains("steam") or rationale.contains("steam"): return
		errors.append("%s:%d %s %s" % [file, line, code, rationale])
	func _log_message(message: String, error: bool) -> void:
		if error and (message.contains("SCRIPT ERROR") or message.contains("Parse Error")): errors.append(message)

func frames(k := 2) -> void:
	for i in k: await process_frame

func find_button(nd: Node, prefix: String) -> Button:
	for c in nd.get_children():
		if c is Button and c.text.begins_with(prefix) and c.is_visible_in_tree():
			return c
		var f := find_button(c, prefix)
		if f: return f
	return null

func _player() -> void:
	OS.add_logger(catch)
	p = int(arg("--p", "0")); n = int(arg("--n", "2")); mode = arg("--mode", "standin")
	out_path = arg("--out", "user://coop_ui.json")
	var seed_v := int(arg("--seed", "1"))
	rng.seed = seed_v * 131 + p
	coin.seed = seed_v * 17
	var steam: Node = root.get_node("SteamService")
	steam.save_dir = "user://coop_ui_test_%d/save" % p
	steam.local_dir = "user://coop_ui_test_%d/steam" % p
	var gs: Node = root.get_node("GameSettings")
	gs.guide.done = true
	gs.coop.name = ["Ash", "Bryn", "Cato", "Dara"][p]
	main = load("res://godot/ui/main.tscn").instantiate()
	main.force_standin = mode == "standin"
	main.chronicle.path = "user://coop_ui_test_%d/chronicle.json" % p
	root.add_child(main)
	main.echo_store.own_dir = "user://coop_ui_test_%d/echoes" % p
	create_timer(850.0 if mode == "real" else 380.0).timeout.connect(func(): errors.append("player timed out on %s" % main.screen_name); _finish())
	await frames(4)
	await _meet(int(arg("--port", "24642")))
	if done: return
	main.coop.room.SILENT = 60.0   # headless copies can stall a while under load; nobody leaves in this test
	main.coop.view_changed.connect(_on_view)
	await _play()

func _ok(cond: bool, what: String) -> void:
	if not cond: errors.append("FAIL: " + what)

# Co-op on the title, then host or join on the co-op screen, then ready and start
func _meet(port: int) -> void:
	_ok(main.screen_name == "title", "starts on the title (%s)" % main.screen_name)
	var cb := find_button(main.screen, "Online Co-op")
	_ok(cb != null, "the title has Online Co-op")
	cb.pressed.emit(); await frames(3)
	_ok(main.screen_name == "coop", "Co-op opens the co-op screen")
	var s = main.screen
	if p == 0:
		var hb: Button = s.find_child("HostIp", true, false)
		_ok(hb != null and not hb.disabled, "Host on this network is there")
		hb.pressed.emit(); await frames(3)
		_ok(main.coop != null and main.coop.is_host, "hosting opens a room")
		if main.coop: main.coop.failed.connect(func(t): errors.append("room failed: " + t))
		await _start()
	else:
		var af: LineEdit = s.find_child("AddressField", true, false)
		_ok(af != null, "the address field is there")
		af.text = "127.0.0.1:%d" % port
		var jb: Button = s.find_child("JoinIp", true, false)
		jb.pressed.emit(); await frames(3)
		if main.coop: main.coop.ended.connect(func(t): errors.append("room ended: " + t))
		await _start()

# in the room: the host waits for everyone, then starts; a guest gets ready
func _start() -> void:
	if p == 0:
		var t := 0
		while t < 2400:
			t += 1
			await frames(1)
			var go: Button = main.screen.find_child("StartRun", true, false) if main.screen_name == "coop" else null
			if t % 300 == 0 and OS.get_environment("TOW_NET_DEBUG") == "1": print("host wait: ", main.screen_name, " ", go != null, " ", go.disabled if go else null, " ", main.coop.names, main.coop.lobby_ready)
			if go != null and main.coop.my_leader != "hadrum":
				main.screen.find_child("LeadHadrum", true, false).pressed.emit(); continue
			if go != null and not go.disabled and main.coop.names.size() == n:
				_ok(main.coop.lobby_leaders[0] == "hadrum" and main.coop.lobby_leaders.count("ilvane") == 1 and main.coop.lobby_leaders.count("magra") == n - (2 if n == 2 else 3) and main.coop.lobby_leaders.count("random") == (0 if n == 2 else 1), "the room shows who leads with whom: %s" % [main.coop.lobby_leaders])
				go.pressed.emit(); await frames(2)
				return
		errors.append("the guests never all joined and got ready (%d in)" % (main.coop.names.size() if main.coop else 0))
		_finish()
	else:
		var t := 0
		while t < 2400:
			t += 1
			await frames(1)
			if main.coop == null:
				errors.append("the room went away while joining (%s)" % main.screen_name); _finish(); return
			var rb: Button = main.screen.find_child("ReadyButton", true, false) if main.screen_name == "coop" else null
			if rb != null and p == 1 and main.coop.my_leader != "ilvane":
				main.screen.find_child("LeadIlvane", true, false).pressed.emit(); continue
			if rb != null and p == 2 and main.coop.my_leader != "random":
				main.screen.find_child("LeadRandom", true, false).pressed.emit(); continue
			if rb != null and rb.text == "I'm ready":
				rb.pressed.emit(); await frames(2)
				return
		errors.append("never got into the room")
		_finish()

var run_no := 1
var view_n := 0
func _on_view(v: Dictionary) -> void:
	view_n += 1
	if v.coop.phase == "over" and final_hash == "":
		final_hash = RT.fnv(RT.canon(v))
		if p == 0:
			for q in main.coop.coop.n: expected.append(RT.fnv(RT.canon(Coop.view(main.coop.coop, q))))

func _play() -> void:
	var guard := 0
	while not done and guard < 20000:
		guard += 1
		await frames(2)
		if main.coop == null:
			errors.append("left the room unexpectedly (on %s)" % main.screen_name); _finish(); return
		if main.busy: continue
		var name: String = main.screen_name
		screens_seen[name] = true
		var run: Dictionary = main.run
		if run.is_empty(): continue
		var c: Dictionary = run.coop
		_ok((run.commander == ["hadrum", "ilvane", "", "magra"][p] or p == 2 and Run.commander(run) != null) and run.commander == c.leaders[c.me], "everyone leads with the one they picked (%s, %s)" % [c.leaders, run.get("commander")])
		if name == "end":
			if final_hash != "" and run_no < int(arg("--runs", "1")):   # once more, with the same team
				var again: Button = main.screen.find_child("PlayAgain", true, false)
				_ok(again != null and again.text.begins_with("Play again"), "the end screen offers Play again")
				if again == null: _finish(); return
				run_no += 1
				await frames(rng.randi_range(1, 90))   # an answer to a late tap can bring the first run's last view once more meanwhile
				final_hash = ""; expected = []; shop_new = true; spent = 0
				again = main.screen.find_child("PlayAgain", true, false)   # after a win another one is there once a partner has pressed it
				again.pressed.emit(); await frames(3)
				if main.top_overlay() != null: main.top_overlay().find_child("Yes", true, false).pressed.emit(); await frames(3)   # a won run could still go on, so it asks
				_ok(main.screen_name == "coop" and main.run.is_empty() and main.coop != null, "it goes back to the room (%s)" % main.screen_name)
				await _start()
				continue
			if final_hash != "":
				if p == 0: await create_timer(3.0).timeout   # the host closes the room for everyone, so the guests go first
				else: await frames(4)
				var lb := find_button(main.screen, "Close the room" if p == 0 else "Leave the room")
				_ok(lb != null, "the end screen offers the way out")
				_ok((main.screen.find_child("Line", true, false) != null) == (run.result != "won" and main.beaten != ""), "after a loss the end screen says what beat this player")
				var got: Dictionary = main.achievements.got
				_ok(run.result != "won" or got.has("COOP_RUN") and got.has("WIN_RUN"), "a co-op run that is won earns its achievements, for everyone: %s" % [got.keys()])
				_ok(mode != "real" or int(c.battles.won) == 0 or got.has("COOP_BATTLE") and got.has("FIRST_STEP"), "and so does a battle: %s" % [got.keys()])
				_finish()
				if lb: lb.pressed.emit()
				return
			continue
		match name:
			"start_shop":
				await _start_shop()
			"offer":
				var s = main.screen
				var o = run.offer
				if o.get("relics") != null and o.relics.size():
					s._take_index(0)
				elif s.shelf == null or s.shelf.items.is_empty():
					var skb := find_button(s, "Skip")
					if skb: skb.pressed.emit()
				elif o.get("canSkip", false) and rng.randf() < 0.15:
					find_button(s, "Skip").pressed.emit()
				else:
					var i := rng.randi_range(0, s.shelf.items.size() - 1)
					s.shelf.select(i, true); await frames(1)
					if is_instance_valid(s) and s == main.screen: s._take_index(i)
					await _swap()
				await _settle()
			"map":
				if c.votes[c.me] != null or run.phase != "map": continue
				var reach: Array = Coop.reachable({"phase": c.phase, "at": run.at, "map": run.map, "runs": [run]})
				if reach.is_empty(): continue
				if peeked < 6:
					await _peek(func(q): main.team_strip.find_child("Mate%d" % q, true, false).pressed.emit())
					if main.screen_name != "map" or main.run.phase != "map": continue
				var ms = main.screen
				ms._scout(reach[rng.randi_range(0, reach.size() - 1)]); await frames(1)
				if not is_instance_valid(ms) or ms != main.screen: continue   # a new view redrew the map meanwhile
				var vb := find_button(main.screen, "I'm ready")   # a single path: nothing to vote on
				_ok(vb != null or main.run.coop.votes[main.run.coop.me] != null, "the next stop offers I'm ready")
				_ok(find_button(main.screen, "Vote") == null and main.screen.find_children("Votes*", "", true, false).all(func(v): return v.get_child_count() == 0), "and nothing speaks of a vote")
				if vb: vb.pressed.emit()
				await _settle()
			"coop_wait":
				pass
			"standin":
				if p == 0:
					find_button(main.screen, "Victory" if coin.randf() < 0.7 else "Defeat").pressed.emit()
					await _settle()
			"battle":
				await _battle()
			"shop":
				var items: Array = run.shop.items
				var bought := -1
				var rb: Button = main.screen.find_child("Reroll", true, false)
				if rb != null and not rb.disabled and rng.randf() < 0.3:   # each player's own reroll, out of their own crowns
					var cost := Run.shopRerollCost(run)
					var crowns0 := int(run.crowns)
					rb.pressed.emit()
					await _wait_for(func(): return Run.shopRerollCost(main.run) > cost)
					if Run.shopRerollCost(main.run) == cost:   # a tap that crossed with another answer is refused on purpose; tap again
						rb = main.screen.find_child("Reroll", true, false)
						crowns0 = int(main.run.crowns)   # that other answer was an earlier buy's: it is paid by now
						if rb != null: rb.pressed.emit()
						await _wait_for(func(): return Run.shopRerollCost(main.run) > cost)
					# with a slow host both taps can land: then two rerolls are paid
					var now := Run.shopRerollCost(main.run)
					var paid := 0
					for price in range(cost, now, int(Run.CFG().rerollStep)): paid += price
					_ok(main.screen_name == "shop" and now > cost and int(main.run.crowns) == int(crowns0 - paid), "a co-op market reroll (%s, %d crowns, had %d; price %d, now %d)" % [main.screen_name, int(main.run.crowns), crowns0, cost, now])
					continue
				for i in items.size():
					if not items[i].sold and float(run.crowns) >= float(items[i].price) and rng.randf() < 0.5:
						main.screen._buy(i); bought = i
						await _swap(); break
				if bought >= 0:   # a guest's buy waits for its own answer, not for any new view (another player's can come first, and clears _pend)
					if p > 0: await _wait_for(func(): return main.screen_name != "shop" or main.run.shop.items[bought].sold)
					else: await frames(3)
				else:
					var go = find_button(main.screen, "Leave market")
					if go == null: await frames(1); continue   # a teammate's answer is drawing the screen again: look once more
					go.pressed.emit()
					await _wait_for(func(): return main.run.get("phase") != "shop")
			"land":   # the market's land: the piece lies on a place it fits
				var size := Run.baseOf(run).size()
				var buy = main.screen.find_child("BuyLand", true, false)
				_ok(buy != null and not buy.disabled, "land I can pay for can be bought")
				if buy == null or buy.disabled: find_button(main.screen, "Back").pressed.emit(); await frames(2); continue
				buy.pressed.emit()
				await _wait_for(func(): return Run.baseOf(main.run).size() > size)
				_ok(Run.baseOf(main.run).size() == size + 4 and main.screen_name == "shop", "four tiles more, and back at the market (%d, had %d, %s)" % [Run.baseOf(main.run).size(), size, main.screen_name])
			"retune":   # Ilvane's ware at the market
				var s = main.screen
				var e: Dictionary = Run.entry(run, s._keys[0])
				s._set_pick({"key": e.key, "axis": "element", "tag": "Fire" if e.element != "Fire" else "Frost"}); await frames(1)
				var change = find_button(main.screen, "Change")
				if change == null: await frames(1); continue   # a teammate's answer has drawn the screen again meanwhile: look once more
				change.pressed.emit()
				await _settle()
			"event":
				var s = main.screen
				if Coop._pact(run):   # the whole team's: accepted, it waits for the others
					var yes: bool = run.event.get("yes", false)
					_ok(s._ok.disabled == yes and s._ok.text == ("Accepted" if yes else "Accept"), "the team's dare says whether you accepted")
					if not yes: s._ok.pressed.emit()
				elif run.event.kind == "upgrade" and s._shelf: s._shelf.activated.emit(0)
				elif run.event.kind == "star": s._ok.pressed.emit()
				elif run.event.kind == "vat" and not run.event.has("got"):
					if s._sworn.is_empty(): for k in 2: s._shelf.select(k, true)
					s._ok.pressed.emit()
				elif run.event.has("got"): find_button(s, "Continue").pressed.emit()
				else: find_button(s, "Leave").pressed.emit()
				await _settle()
			"anvil":
				var s = main.screen
				if s._shelf: s._shelf.activated.emit(0)
				else: find_button(s, "Leave").pressed.emit()
				await _settle()
			"title":
				errors.append("fell back to the title mid-run"); _finish(); return

# with a full deck, one of mine goes for what was picked (deck_window.gd)
func _swap() -> void:
	await frames(2)
	var w = main.deck_window()
	if w == null: return
	var can: Array = main.run.pool.filter(func(e): return Run.canSwap(main.run, e.key, Sim.base_id(w.take.def)))
	w.deck.select(w.deck.keys.find(can[rng.randi_range(0, can.size() - 1)].key), true); await frames(1)
	if is_instance_valid(w): w._take()   # a partner's step may have closed it meanwhile
	await frames(1)

# this player's own starting shop: their own stock and their commander's crowns, whatever the others buy; everyone rerolls or not, buys
# something and begins
func _start_shop() -> void:
	var s = main.screen
	var run: Dictionary = main.run
	if shop_new:
		shop_new = false
		_ok(int(run.crowns) == int(Run.commander(run).crowns) and run.pool.size() == 1 and s._shelf.items.size() == 8, "my own shop opens with my commander's crowns, their building and 8 buildings (%d, %d)" % [int(run.crowns), run.pool.size()])
		if p == 0:
			var stocks := {}
			for r in main.coop.coop.runs: if r.get("shop") != null: stocks[str(r.shop.items.map(func(x): return x.id))] = true
			_ok(stocks.size() > 1, "the players' shops hold different buildings")
		if p == 1:
			find_button(s, "Free reroll").pressed.emit()
			await _wait_for(func(): return int(main.run.shop.rerolls) == 0)
			s = main.screen
			_ok(main.screen_name == "start_shop" and find_button(s, "Free reroll") == null and int(main.run.shop.rerolls) == 0, "the co-op reroll redraws my shop in place, once")
			return
	var can: Array = range(run.shop.items.size()).filter(func(i): return Run.buyBlock(run, i) == "")
	if not can.is_empty() and (not Run.canStart(run) or rng.randf() < 0.6):
		var i: int = can[rng.randi_range(0, can.size() - 1)]
		s._shelf.select(i, true); await frames(1)
		var price := int(run.shop.items[i].price)
		s._buy(i)
		await _wait_for(func(): return main.run.shop.items[i].sold)
		spent += price
		s = main.screen
		_ok(main.screen_name == "start_shop" and s._shelf.sel == i, "a co-op buy keeps my shop and its place")
		_ok(int(main.run.crowns) == int(Run.commander(main.run).crowns) - spent and main.run.shop.items[i].sold, "only my own buys cost me crowns (%d left, %d spent)" % [int(main.run.crowns), spent])
		return
	var b := find_button(s, "Begin run")
	_ok(b != null and not b.disabled, "the co-op shop can begin")
	if b == null: return
	b.pressed.emit(); await frames(2)
	await _wait_for(func(): return main.run.phase == "map")
	_ok(main.run.phase == "map" and int(main.run.crowns) == int(Run.commander(main.run).crowns) - spent, "the crowns I kept come along (%s, %d)" % [main.run.phase, int(main.run.crowns)])

# the host's answer to my own action: a view can also come because someone else did something
func _wait_for(cond: Callable) -> void:
	var to := Time.get_ticks_msec() + 4000   # the host can be slow to answer while other tests run beside this one
	while Time.get_ticks_msec() < to and not cond.call(): await frames(1)
	await frames(3)

# after an action: wait for the host's answer (a new view) before looking again
func _settle() -> void:
	var t := 0
	var before := view_n
	while t < 400 and view_n == before:
		t += 1
		await frames(1)
	await frames(3)

# a teammate's deck and relics, from their name on the strip or from the button beside theirs in a fight: what this copy is told is what it shows
# (that it is right is _finish's word: the decks are part of the last view, which the host checks)
var peeked := 0
func _peek(open: Callable) -> void:
	var c: Dictionary = main.run.coop
	var q: int = (c.me + 1 + peeked % (c.n - 1)) % c.n
	peeked += 1
	open.call(q)
	var w = main.deck_window()
	_ok(w != null and w.who == q, "a teammate's deck opens")
	if w == null: return
	await frames(2)
	if not is_instance_valid(w) or w.is_queued_for_deletion(): return   # the team moved on meanwhile
	var d: Dictionary = main.run.coop.decks[q]
	_ok(w.deck.keys == d.pool.map(func(e): return e.key) and w._relics.get_children().filter(func(b): return b is Button).size() == d.relics.size() + (d.get("boons") if d.get("boons") != null else {}).size(), "it shows their buildings and relics")
	_ok(p != 0 or d.pool == main.coop.coop.runs[q].pool and d.relics == main.coop.coop.runs[q].relics, "as their own run has them")
	w.close()
	await frames(1)

# a partner's base, behind the team's tower beside yours: what stands there is what their own copy built (the fingerprints say so). Their button takes the view to it
var looked_in := -1
func _look(scr, ctl) -> void:
	var p: int = main.run.coop.n - 1 if ctl.me == 0 else 0
	var r = scr.hud.partners.find_child("Partner%d" % p, true, false)
	_ok(r != null, "a partner's row to press")
	if r == null: return
	scr.hud.partners.picked.emit(p)
	await frames(2)
	if ctl.st.phase == "over" or ctl.at < 0: return   # the round began or ended meanwhile
	await _peek(scr.hud.deck_pressed.emit)
	if ctl.st.phase == "over" or ctl.at < 0: return
	_ok(ctl.at == p and scr.boards[p].models.size() == ctl.st.sides[2 * p].placed.size(), "the partner's base stands there")
	r = scr.hud.partners.find_child("Partner%d" % p, true, false)
	scr.hud.partners.picked.emit(p)
	_ok(ctl.at == -1, "and back")

# a vote on the speed of the fight, by its button
func _vote_speed(scr, ctl) -> void:
	if ctl.st.phase != "combat": return
	var v: int = [1, 2, 4][rng.randi() % 3]
	var b = scr.hud.command("Speed%d" % v)
	_ok(b != null, "the speeds can be voted for")
	if b == null: return
	b.pressed.emit()
	await frames(1)
	_ok(main.coop.my_speed() == v and b.find_child("Vote%d" % main.coop.me, true, false) != null, "my face goes to the speed I voted for")

# the real battle screen in co-op: build a little, press Ready, and run the combat on this copy's clock
func _battle() -> void:
	var scr = main.battle_node
	if scr == null: return
	var ctl = scr.ctl
	_ok(ctl.net != null, "the co-op battle screen is wired to the session")
	_ok(ctl.me == 2 * int(main.run.coop.me), "the battle screen plays this player's side")
	main.coop.paced = false   # these fights run faster than the clock
	var round_done := -1
	var t := 0
	while main.battle_node == scr and t < 60000:
		t += 1
		await frames(1)
		if ctl.st.phase == "build" and round_done != int(ctl.st.round):
			round_done = int(ctl.st.round)
			if OS.get_environment("TOW_NET_DEBUG") == "1": print("[p%d %d ms] battle %d round %d build" % [p, Time.get_ticks_msec(), main.coop.battle.get("b", -1), round_done])
			for k in 3:
				var ids: Array = ctl.loadout_ids()
				if ids.is_empty(): break
				ctl.pick_card(ids[rng.randi() % ids.size()])
				var cells: Array = ctl.ok_cells().keys()
				if cells.size():
					var cc: Vector2i = cells[rng.randi() % cells.size()]
					ctl.cell_tap(cc.x, cc.y)
				await frames(2)
			ctl.deselect()
			for b in ctl.side().placed:
				if Sim.needsPath(b, b.level):
					ctl.select_building(b.uid); ctl.path_button("A")
			if rng.randf() < 0.3: ctl.upgrade_mine()
			await frames(2)
			if not main.coop.battle_is_ready() and round_done < 40:
				await _look(scr, ctl)
				scr.hud.start_btn.pressed.emit()   # Ready
			await frames(1)
		elif ctl.st.phase == "combat":
			if looked_in != int(ctl.st.round): looked_in = int(ctl.st.round); await _look(scr, ctl); await _vote_speed(scr, ctl)
			ctl.advance(0.5)
		elif ctl.st.phase == "over":
			var t2 := 0
			while scr.report == null and t2 < 400:
				t2 += 1
				await frames(1)
				scr._process(0.1)
			if scr.report == null:
				errors.append("the battle report didn't open"); return
			await frames(2)
			var cb = scr.report.find_child("Continue", true, false)
			_ok(cb != null, "the report has Continue")
			cb.pressed.emit()
			await frames(3)
			return

func _finish() -> void:
	if done: return
	done = true
	var v: Dictionary = main.run if main != null else {}
	var c: Dictionary = v.get("coop", {}) if not v.is_empty() else {}
	var res := {
		"p": p, "run": run_no, "me": c.get("me", -1), "errors": errors + catch.errors, "phase": c.get("phase", ""), "screen": main.screen_name if main else "",
		"result": c.get("result"), "battles": "%d-%d" % [int(c.get("battles", {}).get("won", 0)), int(c.get("battles", {}).get("lost", 0))],
		"final": final_hash, "expected": expected, "screens": screens_seen.keys(),
		"battle_hashes": main.coop.battle_hashes if main != null and main.coop != null else [],
		"desyncs": main.coop.desyncs if main != null and main.coop != null else 0,
	}
	var f := FileAccess.open(out_path, FileAccess.WRITE)
	f.store_string(JSON.stringify(res))
	f.close()
	create_timer(1.0).timeout.connect(func(): quit(0))
