# Co-op over the network, end to end: starts a host and 1-3 guests as separate headless Godot processes that meet
# over ENet on localhost, play whole co-op runs with scripted choices, and checks every copy ends with the same state.
#   godot --headless --path . -s godot/tests/coop_net_test.gd                  (all scenarios)
#   godot --headless --path . -s godot/tests/coop_net_test.gd -- --quick       (two scenarios)
#   godot --headless --path . -s godot/tests/coop_net_test.gd -- --only leaves (the ones with this in their name)
# Scenarios: 2, 3 and 4 players with instant battles (the host settles each battle with a seeded coin); a guest who
# leaves half way and one whose process is killed (the room's silence check); and lockstep battles fought by the real
# battle rules on every copy (godot/battle_ui/battle_controller.gd, no screen), where each copy's fingerprint of every
# round must match, with everyone picking targets for the tower and the second player sending Oren's wave in the middle of the fights, each at the same tick on every copy; two runs one after the other with Play again, the second with whoever is still there; one run stops when the host leaves in a battle, and every player's process starts again to resume it; in two of them a guest leaves, between battles or in the middle of one, and their base goes on being built. Each player process writes its result to a JSON file; this conductor compares them.
# A player process is this same script with -- --role host|guest (see _player()).
extends SceneTree

const Coop := preload("res://godot/run/coop.gd")
const Run := preload("res://godot/run/run.gd")
const GD := preload("res://godot/sim/game_data.gd")
const Session := preload("res://godot/net/coop_session.gd")
const RT := preload("res://godot/tests/scripted.gd")
const Ctl := preload("res://godot/battle_ui/battle_controller.gd")
const Saves := preload("res://godot/net/coop_saves.gd")
const Sim := preload("res://godot/sim/sim.gd")

var args: PackedStringArray
var fails := 0

func _init() -> void:
	args = OS.get_cmdline_user_args()
	if "--role" in args:
		_player.call_deferred()
	else:
		_conduct.call_deferred()

func arg(name: String, dflt: String) -> String:
	var i := args.find(name)
	return args[i + 1] if i >= 0 and i + 1 < args.size() else dflt

# ======================= the conductor =======================
func _conduct() -> void:
	var dir := OS.get_temp_dir().path_join("tow_coop_net_%d" % OS.get_process_id())
	DirAccess.make_dir_recursive_absolute(dir)
	var all := [
		{"name": "2 players, instant battles", "n": 2, "seed": 101, "mode": "instant"},
		{"name": "4 players, lockstep battles, one leaves in a battle", "n": 4, "seed": 404, "mode": "real", "drop": 3, "lives": 2},
		{"name": "3 players, instant, one leaves", "n": 3, "seed": 303, "mode": "instant", "leave": 2},
		{"name": "4 players, instant, one killed", "n": 4, "seed": 202, "mode": "instant", "kill": 3},
		{"name": "4 players, instant, one leaves, then play again", "n": 4, "seed": 909, "mode": "instant", "leave": 1, "again": true},
		{"name": "2 players, lockstep battles, then play again", "n": 2, "seed": 111, "mode": "real", "again": true, "lives": 2},
		{"name": "3 players, lockstep battles, one leaves", "n": 3, "seed": 606, "mode": "real", "leave": 1},
		{"name": "3 players, lockstep battles, stopped in a battle and resumed", "n": 3, "seed": 909, "mode": "real", "stop": 2, "lives": 3},   # lives enough to reach the second battle however the first goes, and a few more after it
		{"name": "2 players, lockstep battles, one drops out and comes back", "n": 2, "seed": 515, "mode": "real", "back": 1, "lives": 3},
		{"name": "4 players, lockstep battles, two drop out and come back", "n": 4, "seed": 525, "mode": "real", "back": 1, "back2": 3, "lives": 3},
		{"name": "4 players, on the clock, one slow, one leaves in a fight", "n": 4, "seed": 707, "mode": "real", "clock": 5, "slow": 1, "drop": 3},
		{"name": "2 players, on the clock, the host slow", "n": 2, "seed": 808, "mode": "real", "clock": 5, "slow": 0},
	]
	var scen: Array = all.slice(0, 2) if "--quick" in args else all
	if "--only" in args: scen = all.filter(func(x): return arg("--only", "") in x.name)
	var k := 0
	for sc in scen:
		k += 1
		var t0 := Time.get_ticks_msec()
		var f := await _scenario(sc, dir, 28000 + OS.get_process_id() % 100 * 20 + k * 3)   # its own ports, so two copies of the project can be tested at once
		print("%s %s (%.0f s)" % ["OK  " if f == 0 else "FAIL", sc.name, (Time.get_ticks_msec() - t0) / 1000.0])
		fails += f
	print("co-op net test: %d scenarios, %s" % [scen.size(), "all match" if fails == 0 else "%d failures" % fails])
	quit(1 if fails else 0)

func _spawn(role: String, p: int, sc: Dictionary, port: int, out: String) -> int:
	var a := ["--headless", "--path", ProjectSettings.globalize_path("res://"), "-s", "res://godot/tests/coop_net_test.gd", "--",
		"--role", role, "--p", str(p), "--n", str(sc.n), "--seed", str(sc.seed), "--port", str(port), "--out", out, "--mode", sc.mode]
	if sc.has("stop"): a.append_array(["--saves", out.get_base_dir().path_join("saves%d" % port)] + (["--stop-at", str(sc.stop)] if sc.get("first", false) else ["--resume"]))
	if sc.has("lives"): a.append_array(["--lives", str(sc.lives)])
	if sc.get("leave", -1) == p: a.append_array(["--leave-after", "12"])
	if sc.get("drop", -1) == p: a.append("--drop")
	if p in [sc.get("back", -1), sc.get("back2", -1)]: a.append("--back")
	if sc.get("again", false): a.append_array(["--again", str(sc.n - (1 if sc.has("leave") else 0))])
	if sc.has("clock"): a.append_array(["--clock", str(sc.clock)])
	if sc.get("slow", -1) == p: a.append("--slow")
	if sc.get("kill", -1) == p: a.append_array(["--hang-after", "18"])
	return OS.create_process(OS.get_executable_path(), a)

# some rounds at their real pace, everyone voting for x4 a little after the other: the copies agree and stay close together
func _clock_check(sc: Dictionary, res: Array) -> int:
	var f := 0
	for i in sc.n:
		var g = res[i]
		if g == null: print("  no result from copy %d" % i); f += 1; continue
		var at := "  copy %d%s: " % [i, " (slow)" if sc.slow == i else ""]
		if g.errors.size(): print(at, g.errors.slice(0, 5)); f += 1
		if sc.get("drop", -1) == i: continue
		if int(g.speed) != 4: print(at, "ended on x%d" % int(g.speed)); f += 1
		var n: int = sc.clock - 1
		if g.battle_hashes.size() < n or g.battle_hashes.slice(0, n) != res[0].battle_hashes.slice(0, n): print(at, "its fingerprints differ (%d, %d)" % [g.battle_hashes.size(), res[0].battle_hashes.size()]); f += 1
		print(at, "at most %.1f s ahead, waited %.1f s in all after its fights, %.0f ticks a second in the last ones" % [g.ahead, g.waited, g.rate])
		if g.aims.is_empty() or g.aims.filter(func(x): return x[1] < n) != res[0].aims.filter(func(x): return x[1] < n): print(at, "its targets for the tower differ (%d, %d)" % [g.aims.size(), res[0].aims.size()]); f += 1
		if g.ahead > 3.0: print(at, "too far ahead"); f += 1
	if int(res[0].desyncs) if res[0] != null else 0: print("  %d battle fingerprints differed from the host's" % int(res[0].desyncs)); f += 1
	return f

func _scenario(sc: Dictionary, dir: String, port: int) -> int:
	var f := 0
	if sc.has("stop") and not sc.has("first"): f += await _scenario(sc.merged({"first": true}), dir, port)   # up to where it stops
	var outs := []
	var pids := []
	for p in sc.n:
		var out := dir.path_join("p%d_%d.json" % [p, port])
		if FileAccess.file_exists(out): DirAccess.remove_absolute(out)
		outs.append(out)
		pids.append(_spawn("host" if p == 0 else "guest", p, sc, port, out))
		if p == 0:
			await create_timer(0.6).timeout   # the host's room opens first
	var t0 := Time.get_ticks_msec()
	var limit := 600.0 if sc.mode == "real" else 240.0
	while true:
		await create_timer(0.25).timeout
		var running := 0
		for i in pids.size():
			if pids[i] > 0 and OS.is_process_running(pids[i]):
				running += 1
				# the "killed" guest: once it says it is hanging, kill it hard (no goodbye)
				if sc.get("kill", -1) == i and FileAccess.get_file_as_string(outs[i] + ".hang") != "":   # its number is written, not only the file made
					OS.kill(pids[i]); pids[i] = -1
		if running == 0: break
		if (Time.get_ticks_msec() - t0) / 1000.0 > limit:
			print("  timed out; stopping the players")
			for pid in pids:
				if pid > 0 and OS.is_process_running(pid): OS.kill(pid)
			return 1
	var res := []
	for o in outs:
		var txt := FileAccess.get_file_as_string(o)
		res.append(JSON.parse_string(txt) if txt != "" else null)
	var host = res[0]
	if host == null:
		print("  no result from the host"); return 1
	if host.get("errors", []).size():
		print("  host errors: ", host.errors.slice(0, 5)); f += 1
	if sc.has("clock"): return f + _clock_check(sc, res)
	if sc.get("first", false):
		for i in range(1, sc.n):
			if res[i] == null or res[i].errors.size() or res[i].why != "ended: The host closed the room. The run is saved on Host's computer." or res[i].battle_hashes.is_empty() or res[i].battle_hashes != host.battle_hashes.slice(0, res[i].battle_hashes.size()):
				print("  player %d before the stop: %s" % [i, res[i].why if res[i] != null else "no result"], res[i].errors.slice(0, 5) if res[i] != null else ""); f += 1
		if host.why != "stopped": print("  the host didn't stop: %s" % host.why); f += 1
		return f
	if host.get("phase") != "over":
		print("  the run didn't finish (host at %s)" % host.get("phase")); f += 1
	if int(host.get("desyncs", 0)) != 0:
		print("  %d battle fingerprints differed from the host's" % int(host.desyncs)); f += 1
	var waves: Array = host.get("aims", []).filter(func(x): return x[4] < 0)
	if sc.mode == "real" and (waves.is_empty() or waves.any(func(x): return x[4] != -1)): print("  waves that aren't Oren's, or none: %s" % [waves]); f += 1
	if sc.mode == "real" and sc.n > 2 and int(host.tames) < 5: print("  only %d enemies tamed" % int(host.tames)); f += 1
	if sc.get("again", false):   # a finished run before this one, and nothing of it in this one
		if int(host.runs) != 2 or host.firsts.any(func(x): return x != true): print("  the second run didn't start clean: ", host.runs, " ", host.firsts); f += 1
	if sc.has("back"):
		var back: Array = [res[sc.back]] + ([res[sc.back2]] if sc.has("back2") else [])
		for g in back:
			if g == null or int(g.returns) < 2 or int(g.late) < 1: print("  didn't drop out and come back into a battle as planned: ", g.returns if g != null else null, " ", g.late if g != null else null); f += 1
			elif g.battle_hashes.any(func(x): return not x in host.battle_hashes): print("  whoever came back fought another battle"); f += 1
			elif g.aims.any(func(x): return not x in host.aims): print("  whoever came back had the tower shoot at something else"); f += 1
			else: print("  player %d came back %d times, %d of them into a battle, and checked %d rounds" % [int(g.me), int(g.returns), int(g.late), g.battle_hashes.size()])
	# the host numbers the guests in the order they connected: each guest reports its number (me)
	for i in range(1, sc.n):
		var g = res[i]
		var left: bool = [sc.get("leave", -1), sc.get("kill", -1), sc.get("drop", -1)].has(i)
		if left:
			var lp := int(g.get("me", -1)) if g != null else int(FileAccess.get_file_as_string(outs[i] + ".hang"))
			if (g == null and not FileAccess.file_exists(outs[i] + ".hang")) or (g != null and g.get("why") != "left"):
				print("  guest %d was to leave half way but didn't (%s)" % [i, g.get("why") if g != null else "no result"]); f += 1
			if not sc.get("again", false) and (lp < 1 or lp >= host.get("away", []).size() or not bool(host.away[lp])):
				print("  guest %d (player %d) left but the host doesn't count them away" % [i, lp]); f += 1
			continue
		if g == null:
			print("  no result from guest %d" % i); f += 1; continue
		var p := int(g.get("me", -1))
		if g.get("errors", []).size():
			print("  player %d errors: " % p, g.errors.slice(0, 5)); f += 1
		if p < 0 and i in [sc.get("back", -1), sc.get("back2", -1)]:   # they were out when the others finished the run
			print("  the run ended while player %d was out" % i); continue
		if g.get("after", false): print("  player %d came back after the run's end" % p)   # their way back is on the log: not the view the host noted
		elif p < 1 or p >= host.get("expected", []).size() or g.get("final") != host.expected[p]:
			print("  player %d's last view differs from the host's (%s vs %s; it ended as '%s' in '%s')" % [p, g.get("final"), host.get("expected"), g.get("why"), g.get("phase")]); f += 1
		if sc.mode == "real":
			var hb: Array = host.get("battle_hashes", [])
			var gb: Array = g.get("battle_hashes", [])
			if i in [sc.get("back", -1), sc.get("back2", -1)]: continue   # looked at above
			if g.elements != host.elements or not g.elements.any(func(b): return b[p] != ""):
				print("  what each player's tower took in player %d's battles: %s, on the host's copy %s" % [p, g.elements, host.elements]); f += 1
			if int(g.speeds) < 2 or int(host.speeds) < 2 or int(g.vote) != int(host.votes[p]):   # the votes: the speed itself changes as the players go home
				print("  player %d saw %d speeds and voted x%d last, the host saw %d and has x%d" % [p, int(g.speeds), int(g.vote), int(host.speeds), int(host.votes[p])]); f += 1
			if int(g.moves) < 5: print("  player %d moved only %d buildings" % [p, int(g.moves)]); f += 1
			if int(g.asked) < 20 or g.aims.is_empty() or g.aims != host.aims.slice(0, g.aims.size()) or g.aims.size() < host.aims.size():
				print("  player %d's targets for the tower differ from the host's (%d vs %d, asked for %d)" % [p, g.aims.size(), host.aims.size(), int(g.asked)]); f += 1
			if gb.is_empty() or gb != hb.slice(0, gb.size()) or gb.size() < hb.size():
				print("  player %d's battle fingerprints differ (%d vs %d rounds)" % [p, gb.size(), hb.size()]); f += 1
	print("  %s: %s %s, %d battles, %d steps, %d battle rounds checked, %d targets, %d KB sent by the host" % [sc.name, host.get("result"),
		host.get("battles"), int(host.get("battle_count", 0)), int(host.get("steps", 0)), host.get("battle_hashes", []).size(), host.get("aims", []).size(), int(host.get("bytes_out", 0)) / 1024])
	return f

# ======================= a player =======================
var session: Session
var p := 0
var n := 2
var mode := "instant"
var rng := RandomNumberGenerator.new()
var coin := RandomNumberGenerator.new()
var steps := 0
var out_path := ""
var after := false                 # they came back only after the run had ended
var expected := []
var final_hash := ""                # this copy's view when the run ended (players leaving afterwards still change the log)
var finished := false
var again := 0                      # after the first run, another with this many players
var runs := 1
var firsts := []                    # what must hold as the second run starts
var leave_after := -1
var hang_after := -1
var hanging := false
var ctl = null
var bot_round := -1
var bot_moves := 0
var bot_wait := 0
var pending_decide := false
var errors := []
var catch := Catch.new()
var battles_fought := 0
var gone := {}                      # host: the players who had left before an earlier battle ended
var moves := 0                      # buildings moved
var elements := []                  # for each battle, the element each player's tower took
var speeds := {}                    # the speeds its fights ran at
# on the clock: the first rounds of the first battle as fast as they really play. The slow copy needs 20 ms a tick, so x2 is all it can do
var clock := 0
var ahead := 0.0
var waited := 0.0
var ran := [0, 0.0]                 # ticks and seconds in the fights at x4

# the battle's controller, noting every target as it is given here: [battle, round, tick, side, enemy], and Oren's waves among them, with -1 (-2: a wave of somebody else's; the guests sit in the order they come in)
class Watched extends "res://godot/battle_ui/battle_controller.gd":
	var to: Array
	var tames := [0]
	var b := 0
	func apply_net(si: int, a: String, args: Array) -> bool:
		var done := super(si, a, args)
		if a == "tame" and done: tames[0] += 1
		if a == "wave" and done: to.append([b, int(st.round), int(st.tickN), si, -1 if st.sides[si].cmd.id == "oren" else -2])
		if a == "aim" and done: to.append([b, int(st.round), int(st.tickN), si, int(args[0])])
		return done
func _watched(b: int) -> Watched:
	var c := Watched.new()
	c.to = aims; c.tames = tames; c.b = b
	return c

# ---- targets for the tower: at any moment, a few in a row, at the last moment of a round, and at enemies that have just fallen
var aims := []
var tames := [0]     # times Fenja, the third player, tamed or gave back
var asked := 0
var _enemies := []
func _aim() -> void:
	var st: Dictionary = ctl.st
	if st.phase != "combat" or session.held(): return   # held: the fight stands still behind a window, and thousands of orders would choke the one who catches up
	var last: bool = st.t > Sim.C("roundTime") - 3.0
	if eyes.randf() < (0.3 if last else 0.02): session.battle_request("wave", [])   # nobody but Oren gets one, and he one a round
	if eyes.randf() > (0.8 if last else 0.25): return
	var now: Array = st.bySide[1].filter(func(e): return not e.dead).map(func(e): return e.id)
	var fell := _enemies.filter(func(id): return not id in now)
	_enemies = now
	for i in 1 + eyes.randi() % 2:
		asked += 1
		var x := eyes.randf()
		if x < 0.1: ctl.aim_at(0)
		elif x < 0.25 and fell.size(): session.battle_request("aim", [fell[eyes.randi() % fell.size()]])   # this copy knows it fell; the other way round comes by itself
		elif x < 0.3: session.battle_request("aim", [987654])
		elif now.size(): ctl.aim_at(now[eyes.randi() % now.size()])

class Catch extends Logger:
	var errors := []
	func _log_error(_function: String, file: String, line: int, code: String, rationale: String, _editor_notify: bool, error_type: int, _script_backtraces: Array) -> void:
		if error_type == ERROR_TYPE_WARNING: return
		if file.contains("steam") or code.contains("steam") or rationale.contains("steam"): return
		errors.append("%s:%d %s %s" % [file, line, code, rationale])
	func _log_message(message: String, error: bool) -> void:
		if error and (message.contains("SCRIPT ERROR") or message.contains("Parse Error")): errors.append(message)

func _player() -> void:
	OS.add_logger(catch)
	GD.ensure()
	if "--lives" in args: Run.CFG().lives = int(arg("--lives", "3"))      # the same on every copy
	p = int(arg("--p", "0")); n = int(arg("--n", "2")); mode = arg("--mode", "instant")
	out_path = arg("--out", "user://coop_p.json")
	clock = int(arg("--clock", "0"))
	if clock == 0: OS.low_processor_usage_mode_sleep_usec = 500   # without a screen Godot makes 145 frames a second at most: here more, as nothing goes by the clock
	again = int(arg("--again", "0"))
	leave_after = int(arg("--leave-after", "-1")); hang_after = int(arg("--hang-after", "-1"))
	var seed_v := int(arg("--seed", "1"))
	rng.seed = seed_v * 31 + p
	coin.seed = seed_v * 7 + 1
	_new_session()
	if "--saves" in args: session.saves = Saves.new(arg("--saves", ""))
	var port := int(arg("--port", "24700"))
	var leads: Array = Run.COMMANDERS().map(func(c): return c.id)
	var mine: String = [leads[2], "oren", "fenja", leads[0]][p]
	if p < 3: session.lead(mine)   # the fourth picks nobody
	session.view_changed.connect(func(v): if v.coop.leaders[v.coop.me] != mine or v.commander != mine or v.pool.size() and v.phase == "start-shop" and v.pool[0].id != Run.commander(v).building: errors.append("I lead with %s instead of %s" % [v.coop.leaders, mine]))
	if p == 0:
		session.seed_override = seed_v * 1000003
		session.lobby_changed.connect(_host_lobby)
		if "--resume" in args:
			var l: Array = session.saves.list()
			if l.size() != 1 or l[0].why != Saves.OK or session.host_saved("Host", l[0].id, port) != Saves.OK: errors.append("nothing to resume: %s" % [l]); _finish("nothing to resume"); return
		else: session.host_enet("Host", port)
	else:
		session.lobby_changed.connect(func():   # said once: an answer to every word from the lobby makes it speak again, without end
			if not session.started and session.me > 0 and session.me < session.lobby_ready.size() and not session.lobby_ready[session.me]: session.set_lobby_ready(true))
		session.join_enet(["", "Bryn", "Cato", "Dara"][p], "127.0.0.1:%d" % port)
	create_timer(500.0 if mode == "real" else 200.0).timeout.connect(func(): errors.append("player timed out"); _finish("timeout"))
	create_timer(60.0).timeout.connect(func(): if not begun: errors.append("the run never began"); _finish("never began"))

var begun := false
var tries := 0
func _new_session() -> void:
	session = Session.new()
	root.add_child(session)
	session.room_silent = 4.0
	session.identity = {"key": "player %d" % p, "steam": 0}
	session.view_changed.connect(_on_view)
	session.view_changed.connect(func(_v): begun = true)
	session.battle_started.connect(_on_battle)
	session.ended.connect(func(text): if not hanging: _finish("ended: " + text))
	session.failed.connect(func(text):
		if returns or p > 0 and tries < 5: tries += 1; _come_back.call_deferred(); return   # not let in yet, or the host is still loading: again
		errors.append("failed: " + text); _finish("failed"))
	session.hold_changed.connect(func():   # whoever is asked agrees after a while, sometimes only once the missing one is back
		if session.held() and not session.i_agree(): create_timer(rng.randf() * 1.5).timeout.connect(func(): if is_instance_valid(session) and session.held(): session.agree(true)))

# --back: drops out without a word or with one, at a moment of its own, and comes back a little later as a game that has just been started
var returns := 0
var late := 0
func _drop_out() -> void:
	returns += 1
	var s := session
	hanging = true
	if returns % 2: s.leave()
	else: s.process_mode = Node.PROCESS_MODE_DISABLED
	ctl = null
	create_timer(0.4 + rng.randf() * 1.5).timeout.connect(func(): s.queue_free(); _come_back())
func _come_back() -> void:
	await create_timer(0.3).timeout
	var old := session
	_new_session()
	if is_instance_valid(old) and old.over: old.queue_free()
	hanging = false
	session.join_enet(["", "Bryn", "Cato", "Dara"][p], "127.0.0.1:%d" % int(arg("--port", "24700")))

func _on_view(v: Dictionary) -> void:
	if runs == 2 and firsts.is_empty():
		var c: Dictionary = v.coop
		firsts = [v.phase == "start-shop", v.at == null, v.visited.is_empty(), v.relics.is_empty(), v.pool.size() == 1, int(v.lives) == int(Run.CFG().lives), c.n == again, int(c.battle) == 0,
			c.battles.won == 0 and c.battles.lost == 0, not c.away.has(true), session.my_speed() == 1 and session.team_speed == 1, session.battle_hashes.is_empty(), v.map != first_map, c.log.size() <= 1]
		if firsts.has(false): errors.append("the second run starts with something of the first: %s" % [firsts])
	# the host notes every player's view the moment the run ends, before anyone leaves (leaving changes the log)
	if v.get("coop", {}).get("phase") == "over" and final_hash == "":
		after = returns > 0 and not session.get_meta("seen", false)
		final_hash = _hash(v)
		if p == 0:
			for q in session.coop.n: expected.append(_hash(Coop.view(session.coop, q)))
	session.set_meta("seen", true)
	_decide_soon()

func _host_lobby() -> void:
	if session.names.size() == (n if runs == 1 else again) and session.can_start() and not session.started:
		session.start_run()

func _decide_soon() -> void:
	if pending_decide or finished or hanging: return
	pending_decide = true
	# a little jitter so the players' actions reach the host in varying orders
	create_timer(0.01 + rng.randf() * 0.05).timeout.connect(func(): pending_decide = false; _decide())

func _decide() -> void:
	if finished or hanging: return
	var v: Dictionary = session.view
	if v.is_empty(): return
	var c: Dictionary = v.coop
	if not session.battle.is_empty(): return   # in a battle: its bot plays (and the run waits for it to end here too)
	if c.phase == "over":
		_finish_soon(); return
	if leave_after >= 0 and steps >= leave_after:
		_finish("left"); session.leave(); return
	if hang_after >= 0 and steps >= hang_after:
		# stops answering anything, then the conductor kills the process: the host must notice the silence
		hanging = true
		session.process_mode = Node.PROCESS_MODE_DISABLED
		FileAccess.open(out_path + ".hang", FileAccess.WRITE).store_string(str(session.me))
		return
	var a := _choose(v)
	if a.is_empty(): return
	steps += 1
	var sent: bool = session.act(a[0], a[1])
	if p == 0 and not sent:
		_decide_soon()   # refused: try something else
	elif p != 0 and not sent:
		create_timer(0.3).timeout.connect(_decide)

# a full deck sells one for the building it takes
func _out(v: Dictionary) -> Variant:
	return v.pool[rng.randi_range(0, v.pool.size() - 1)].key if Run.deckFull(v) else null

# the scripted choice for this view
func _choose(v: Dictionary) -> Array:
	var c: Dictionary = v.coop
	var me: int = c.me
	if c.phase == "loadout":
		if c.ready[me]: return []
		return ["ready", [v.pool.map(func(e): return e.key)]]
	if c.phase == "battle": return []
	if c.phase != "prep" and c.phase != "vote": return []
	var o = v.get("offer")
	match str(v.phase):
		"reward":
			if o.get("relics") != null and o.relics.size(): return ["pick", ["relic", rng.randi_range(0, o.relics.size() - 1)]]
			if o.get("prize") != null: return ["pick", ["prize", rng.randi_range(0, o.prize.size() - 1) if rng.randf() < 0.5 else -1]]
			var x := rng.randf()
			if x < 0.15 and o.canSkip: return ["skip", []]
			if o.buildings.size(): return ["pick", ["building", rng.randi_range(0, o.buildings.size() - 1), _out(v)]]
			return ["skip", []] if o.canSkip else []
		"map":
			if c.votes[me] != null: return []
			var nx: Array = Coop.reachable({"phase": c.phase, "at": v.at, "map": v.map, "runs": [v]})
			return ["vote", [nx[rng.randi_range(0, nx.size() - 1)]]] if nx.size() else []
		"start-shop":
			var can: Array = range(v.shop.items.size()).filter(func(i): return Run.buyBlock(v, i) == "")
			return ["shopBuy", [can[rng.randi_range(0, can.size() - 1)]]] if can.size() else ["leave", []]
		"shop":
			if rng.randf() < 0.3 and Run.hasReroll(v) and v.crowns >= Run.shopRerollCost(v): return ["shopReroll", []]
			if rng.randf() < 0.5:
				for i in v.shop.items.size():
					var it = v.shop.items[i]
					if it.kind == "retune":
						for e in v.pool: if Run.canRetune(v, i, e.key, "Storm"): return ["shopRetune", [i, e.key, "Storm"]]
						continue
					if not it.sold and float(v.crowns) >= float(it.price): return ["shopBuy", [i, _out(v) if it.kind == "building" else null]]
			return ["leave", []]
		"event":
			var ev = v.event
			if Coop._pact(v): return [] if ev.get("yes", false) else (["eventChoose", [{"key": "yes"}]] if rng.randf() < 0.85 else ["leave", []])
			if ev.kind == "bargain": return ["eventChoose", [{"key": "yes", "keys": v.pool.slice(0, 3).map(func(e): return e.key)}]] if rng.randf() < 0.6 and v.pool.slice(0, 3).any(func(e): return Run.isSpawner(e.id)) else ["leave", []]
			if ev.kind == "vat": return ["leave", []] if ev.has("got") or rng.randf() < 0.3 else ["eventChoose", [{"key": "yes", "keys": ev.keys.slice(-2)}]]
			var key = ev.keys[rng.randi_range(0, ev.keys.size() - 1)]
			if ev.kind == "star" and rng.randf() < 0.3: return ["leave", []]
			if ev.kind == "retag":
				var e = Run.entry(v, key)
				for tag in ev.tags:
					if tag != e.faction and tag != e.element and rng.randf() < 0.2: return ["eventChoose", [{"key": key, "tag": tag}]]
				return ["leave", []]
			return ["eventChoose", [{"key": key}]]
		"upgrade":
			var u = Run.upgradable(v)
			return ["upgradeNode", [u[0]]] if u.size() else ["leave", []]
	return []

func _hash(v: Dictionary) -> String:
	return RT.fnv(RT.canon(v))

# ---------- battles ----------
func _on_battle(setup: Dictionary, info: Dictionary) -> void:
	battles_fought += 1
	if mode == "instant":
		if p == 0:
			session.settle_battle.call_deferred(coin.randf() < 0.66)
		else:
			session.battle_closed.call_deferred()   # no battle on the guests' side: the host's result comes as a view
		return
	if battles_fought == 1:   # gold enough in the first battle to bring the tower to its element
		for o in [setup.opts.player] + setup.opts.coop.map(func(c): return c.player): o.gold = 15000
	var state := {}
	if info.get("late", false):
		late += 1
		var c := _watched(info.b)
		c.me = 2 * int(info.p)
		var s := session
		state = await s.catch_up(setup, c)
		if s != session or session.battle.get("b") != info.b: return   # gone again, or the next battle is on already
		if state.is_empty():
			session.battle_closed(); _decide_soon(); return
	ctl = _watched(info.b)
	ctl.me = 2 * int(info.p)
	ctl.coop_names = session.battle_names()
	ctl.start(setup, {})
	if not state.is_empty(): ctl.adopt(state)
	session.attach(ctl)
	session.paced = clock > 0
	bot_round = -1

# now and then a look at a partner's base, and everything there pressed: the copies must stay in step all the same
var eyes := RandomNumberGenerator.new()
var looks := 0      # over the whole run
func _peek() -> void:
	if eyes.randf() > 0.15: return
	var p: int = (ctl.me / 2 + 1 + eyes.randi() % (ctl.players() - 1)) % ctl.players()
	var there: Array = ctl.st.sides[2 * p].placed; if there.is_empty(): return
	looks += 1
	var at := battle_hash_now()
	ctl.read(p, there[eyes.randi() % there.size()].uid)
	if not ctl.looking() or ctl.upgrade("A") or ctl.sell() or ctl.choose_path("B") or ctl.pick_up() or battle_hash_now() != at:
		errors.append("a look at player %d's base changed the battle" % p)
	ctl.deselect()
func battle_hash_now() -> String: return Session.battle_hash(ctl.st)

var _was := 0
func _on_the_clock() -> void:
	var now := Time.get_ticks_usec()   # not the frame's own time, which stops growing at eight physics steps
	var dt := (now - _was) / 1e6 if _was else 0.0
	_was = now
	if ctl.st.phase != "combat":
		if ctl.st.round > 1 and ctl.st.round <= clock and not session.battle_ready_count()[0]: waited += dt
		return
	if ctl.st.t > 2.0 + p and session.my_speed() != 4: ctl.set_speed(4 if ctl.st.round > 1 else 2)
	var k: int = ctl.advance(minf(dt, 8 / 60.0))   # as the battle screen's frames are
	if session.team_speed == 4 and ctl.st.round > 2: ran[0] += k; ran[1] += dt
	if session.battle.pace < INF and ctl.st.phase == "combat": ahead = maxf(ahead, (session.battle_at() - session.battle.pace) / session.team_speed)
	if "--slow" in args: OS.delay_msec(20 * k)

func _process_battle() -> void:
	if ctl == null or hanging or session.over: return   # over: the host has finished the run and gone
	if clock: _on_the_clock()
	else:
		if ctl.st.phase == "combat" and eyes.randf() < 0.1:   # votes at any moment, by key or button and by going round
			if eyes.randf() < 0.5: ctl.set_speed([1, 2, 4][eyes.randi() % 3])
			else: ctl.cycle_speed()
		ctl.advance(2.0)   # 40 ticks a frame: as fast as the frames come
	speeds[session.team_speed] = true
	_aim()
	var st: Dictionary = ctl.st
	if clock and "--drop" in args and st.phase == "combat" and st.round == 3 and st.t > 5.0:
		_finish("left"); session.leave(); return
	if clock and st.round >= clock:
		if p or session.battle.pace >= session.battle_at(): _finish_soon()   # the host waits for the slowest
		return
	if "--back" in args and returns < 5 and battles_fought >= 1 + returns and (rng.randf() < 0.004 or returns < 2 and st.phase == "combat" and st.round >= 3) and session.battle.b > 0 and not session.held():
		_drop_out(); return
	if p == 0 and "--stop-at" in args and battles_fought >= int(arg("--stop-at", "0")) and st.phase == "combat" and st.round == 3:
		_finish("stopped"); session.leave(); return
	if st.phase == "over":
		if p == 0:   # whoever left before this battle's last round: their base was built all the same
			for q in range(1, n):
				if session.battle.away[q] and gone.has(q) and st.sides[2 * q].placed.is_empty(): errors.append("nobody built player %d's base after they left" % q)
				if session.battle.away[q]: gone[q] = true
		elements.append(range(n).map(func(q): return st.sides[2 * q].towerEl))
		if ctl.side().towerEl != "" and not ctl.side().counts.get(ctl.side().towerEl, 0): errors.append("their tower's element doesn't count")
		if looks == 0 and returns == 0: errors.append("nobody looked at a partner's base")
		session.battle_closed()
		ctl = null
		_decide_soon()
		return
	if st.phase != "build": return
	if bot_round != int(st.round):
		bot_round = int(st.round); bot_moves = 0; bot_wait = 0
	var s0 = ctl.side()
	if "--drop" in args and battles_fought == 2 and st.round == 3:   # gone with a base half built
		if s0.placed.size() and s0.stored.is_empty():   # and with one of them picked up
			ctl.deselect(); ctl.select_building(s0.placed[0].uid); ctl.pick_up(); return
		_finish("left"); session.leave(); return
	_peek()
	if session.battle_is_ready(): return
	bot_wait += 1
	if bot_wait % 3 != 0: return   # one move every few frames, so the host's answers come back in between
	bot_moves += 1
	var s = ctl.side()
	if ctl.held().size() and (bot_moves <= 6 or rng.randf() < 0.5):   # a building picked up: placed again, over others now and then (they come to hand next), or left for later, or sold
		var h = ctl.held()[0]
		if ctl.carried() == null: ctl.pick_card(h.def.id)
		var y := rng.randf()
		if y < 0.1: ctl.start_round(); return   # the round starts without it
		if y < 0.3: ctl.deselect(); return
		if y < 0.35 or bot_moves > 30: ctl.sell(); return
		var open: Dictionary = s.unlocked if bot_moves < 12 and rng.randf() < 0.4 else ctl.ok_cells()
		if open.size():
			var c: Vector2i = open.keys()[rng.randi_range(0, open.size() - 1)]
			var a: Vector2i = ctl.anchor_for(c.x, c.y)
			if ctl.place_at(a if a.x > -99 else c): moves += 1
		return
	if bot_moves > 6 or st.round > 30:
		ctl.start_round(); return
	var x := rng.randf()
	if x > 0.85 and s.placed.size():
		ctl.deselect(); ctl.select_building(s.placed[rng.randi_range(0, s.placed.size() - 1)].uid); ctl.pick_up(); return
	if ctl.needs_element():
		ctl.choose_element(GD.ELEMENTS[rng.randi_range(0, 5)]); return
	if ctl.needs_faction():
		ctl.choose_faction(ctl.faction_choices()[0].fa); return
	if ctl.can_tame() and s.pet < 0 and rng.randf() < 0.5:
		ctl.tame(rng.randi() % s.cages.size()); return
	if moves < 5 and st.round > 1 and bot_moves % 2 == 0 and s.placed.size():   # five buildings moved before the run ends, however soon that is
		ctl.deselect(); ctl.select_building(s.placed[rng.randi_range(0, s.placed.size() - 1)].uid); ctl.pick_up(); return
	if battles_fought == 1 and ctl.side().towerLvl < 5 and x < 0.6:
		ctl.upgrade_tower(); return
	if x < 0.1 and st.round > 1:
		ctl.upgrade_mine(); return
	if x < 0.15:
		ctl.upgrade_tower(); return
	for b in s.placed:
		if Sim.needsPath(b, b.level):
			ctl.deselect(); ctl.select_building(b.uid); ctl.choose_path("A" if rng.randf() < 0.5 else "B"); return
	if x < 0.4 and s.placed.size():
		var b = s.placed[rng.randi_range(0, s.placed.size() - 1)]
		ctl.deselect(); ctl.select_building(b.uid); ctl.upgrade("A" if rng.randf() < 0.5 else "B"); return
	var ids: Array = ctl.loadout_ids()
	if ids.is_empty():   # every copy is on the board
		ctl.start_round(); return
	ctl.pick_card(ids[rng.randi_range(0, ids.size() - 1)])
	var cells: Dictionary = ctl.ok_cells()
	if cells.size():
		var at: Vector2i = cells.keys()[rng.randi_range(0, cells.size() - 1)]
		ctl.place_at(ctl.anchor_for(at.x, at.y))
	ctl.deselect()

func _process(_dt: float) -> bool:
	if session != null and not finished:
		_process_battle()
	return false

# ---------- the end ----------
var _ending := false
func _finish_soon() -> void:
	if _ending: return
	if again and runs == 1:
		_play_again(); return
	_ending = true
	# the host waits a moment so its last views reach everyone before the room closes
	create_timer(1.5 if p == 0 else 0.2).timeout.connect(func(): _finish("over"))

# the first run is over: back to the room, the players in any order, and once more
var first_map := {}
var _going := false
func _play_again() -> void:
	if _going: return
	_going = true
	create_timer(0.1 + rng.randf() * 0.8).timeout.connect(func():
		first_map = session.view.map
		runs = 2; steps = 0; battles_fought = 0
		final_hash = ""; expected = []; moves = 0; elements = []; speeds = {}; gone = {}
		if p == 0: session.seed_override += 5
		session.play_again()
		if p: session.set_lobby_ready(true))

func _finish(why: String) -> void:
	if finished: return
	finished = true
	var v: Dictionary = session.view
	var res := {
		"p": p, "me": session.me, "why": why, "steps": steps, "errors": errors + catch.errors,
		"phase": v.get("coop", {}).get("phase", ""), "result": v.get("coop", {}).get("result"),
		"battles": "%d-%d" % [int(v.get("coop", {}).get("battles", {}).get("won", 0)), int(v.get("coop", {}).get("battles", {}).get("lost", 0))],
		"final": final_hash if final_hash != "" else (_hash(v) if not v.is_empty() else ""), "battle_hashes": session.battle_hashes, "battle_count": battles_fought, "elements": elements, "moves": moves, "tames": tames[0], "aims": aims, "asked": asked,
		"speed": session.team_speed, "vote": session.my_speed(), "votes": session.speed_votes, "speeds": speeds.size(), "ahead": ahead, "waited": waited, "rate": ran[0] / maxf(ran[1], 0.001),
		"runs": runs, "returns": returns, "after": after, "late": late, "firsts": firsts, "desyncs": session.desyncs, "bytes_out": session.room.bytes_out if session.room != null else 0,
	}
	if p == 0:
		res.expected = expected
		res.away = session.coop.get("away", [])
	var f := FileAccess.open(out_path, FileAccess.WRITE)
	f.store_string(JSON.stringify(res))
	f.close()
	if why == "over" or why.begins_with("ended"):
		session.leave()
	create_timer(0.5).timeout.connect(func(): quit(0))
