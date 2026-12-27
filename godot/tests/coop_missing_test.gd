# A player goes missing in a co-op run (Evan, 2026-12-24: "the game should be paused automatically when a player disconnects and only replaced by
# Ai if the other players all agree to continue without waiting. If a player returns, the ai stops playing for them"), for teams of two, three
# and four, every player a session of their own over a stand-in for Steam: at every kind of stop, at the votes, in the building phase and in the
# fight of real battles; back before, during and after the others agree; two at once; another one while they are asked; a connection
# that only stalls; a saved run started without somebody.
#   godot --headless --path . -s godot/tests/coop_missing_test.gd [-- stops | battles [players] | rest]
extends "res://godot/tests/coop_resume_test.gd"

const Ctl := preload("res://godot/battle_ui/battle_controller.gd")
const Room := preload("res://godot/net/net_room.gd")

func run() -> bool:
	await process_frame
	var part: String = args[0] if args.size() else ""
	if part in ["", "stops"]:
		for n in [2, 3, 4]: await _stops(n, 60 + n)
		for k in ["start-shop", "reward", "vote", "loadout", "event", "shop", "upgrade"]: ok(all_met.has(k), "somebody was missing at: %s (%s)" % [k, all_met])
	if part in ["", "battles"]:
		for n in [2, 3, 4]: if args.size() < 2 or int(args[1]) == n: await _enough(n, {2: 82, 3: 83, 4: 88}[n])
	if part in ["", "rest"]:
		await _two_at_once()
		await _stall()
		await _start_without()
	return true

func frames(k := 12) -> void:
	for i in k: await process_frame

func _out_of(s: Session) -> Array: return s.hold.get("who", []).map(func(x): return x[0])
func _live() -> Array: return here.values().filter(func(s): return not s.over)
func _same_word(h: Session) -> bool: return _live().all(func(s): return s.hold == h.hold)

# k's game goes away: by leaving, or without a word (its messages stop; the host hears nothing)
func _goes(k: String, quietly: bool) -> void:
	var s: Session = here[k]
	here.erase(k)
	ctls.erase(k)
	if quietly:
		s.process_mode = Node.PROCESS_MODE_DISABLED
		s.over = true
		cloud.leave(svc[k].get_player_id(), cloud.lobby_of(svc[k].get_player_id()))
	else: s.leave()
	get_tree_timer(func(): s.queue_free())

func get_tree_timer(f: Callable) -> void: create_timer(1.0).timeout.connect(f)

# as main.gd does it: again and again until the host lets them in (their old place in the lobby, a host who hasn't noticed yet)
func _returns(k: String, h: Session) -> void:
	var id: int = svc[k].get_player_id()
	await until(func(): return cloud.lobby_of(id) == 0)   # their game has said goodbye to the lobby
	var s := _session(k)
	s.failed.connect(func(_t): create_timer(0.2).timeout.connect(func(): if is_instance_valid(h) and not h.over and here.get(k) == s: _returns(k, h)))
	s.battle_started.connect(_opens.bind(s, k))
	s.join_steam_lobby(k, h.steam_lobby())

func _all_say(h: Session, on := true) -> void:
	for s in _live(): s.agree(on)

func _state(h: Session) -> String: return RT.canon([h.coop.runs, h.coop.phase, h.coop.at, h.coop.lives, h.coop.visited])

# ---- at every kind of stop ----
var all_met := {}
func _stops(n: int, seed_v: int) -> void:
	await _new_team()
	var h := await _start(n, seed_v)
	var met := {}
	var turn := 0
	for step in 20000:
		if h.view.coop.phase == "over": break
		var kind: String = h.coop.runs[1].phase if h.coop.phase == "prep" else h.coop.phase
		if kind == "map": kind = "done"
		if h.coop.phase != "battle" and met.get(kind, 0) < 2 and here.values().all(func(s): return s._pend == 0 and s.view.coop.phase == h.coop.phase):
			met[kind] = met.get(kind, 0) + 1
			turn += 1
			var who: String = NAMES[1 + turn % (n - 1)]
			await _drop_and_return(h, n, who, "%d players, %s, %s" % [n, kind, who], turn)
			if fails: return
		for s in _live(): _choices(s)
		await process_frame
	ok(h.view.coop.phase == "over", "%d players: the run ends" % n)
	for k in met: all_met[k] = all_met.get(k, 0) + met[k]
	print("%d players, missing at: %s" % [n, met])

func _drop_and_return(h: Session, n: int, who: String, at: String, turn: int) -> void:
	var p := NAMES.find(who)
	var how := turn % 3   # back before anyone agreed, while they are asked, after the AI took over
	var before := _state(h)
	_goes(who, turn % 2 == 0)
	ok(await until(func(): return _out_of(h) == [p]) and await until(func(): return _same_word(h)), at + ": everybody is told: %s" % [h.hold])
	ok(h.held() and not h.coop.away[p] and h.hold.who[0][1] == ("lost" if turn % 2 == 0 else "left"), at + ": and waits: %s" % [h.hold])
	for s in _live(): _choices(s)
	await frames()
	ok(_state(h) == before, at + ": nothing moves")
	ok(cloud.lobbies[h.steam_lobby()].joinable, at + ": the way back is open")
	if how == 1 and n > 2:   # all but one agree
		for s in _live(): if s != h: s.agree(true)
		await frames()
		ok(h.held() and h.hold.yes.size() == n - 2 and h.hold.of == n - 1, at + ": one hasn't agreed: %s" % [h.hold])
		here.values().back().agree(false)
		ok(await until(func(): return h.hold.yes.size() == n - 3), at + ": a word can be taken back")
	if how == 2:
		_all_say(h)
		ok(await until(func(): return not h.held() and h.coop.away[p]) and await until(func(): return _same_word(h)), at + ": all agree, the AI plays")
		ok(h.coop.runs[p].phase == "map" or h.coop.phase != "prep" or Coop._pact(h.coop.runs[p]), at + ": it has done this stop for them")
		if turn % 4 < 2:   # they stay away for a stop or two
			var from: int = h.coop.visited.size()
			await until(func():
				if h.coop.visited.size() >= from + 2 or h.coop.phase == "over": return true
				for s in _live(): _choices(s)
				return false, 20.0)
			if h.coop.phase == "over": return
	var pool: Array = h.coop.runs[p].pool.map(func(e): return e.key)
	await _returns(who, h)
	await until(func(): return not here[who].view.is_empty())
	var s: Session = here[who]
	ok(await until(func(): return not h.held() and not h.coop.away[p] and _same_word(h)), at + ": back, and nobody waits: %s %s" % [h.hold, said])
	ok(s.me == p and s.view.coop.me == p and s.started and s.saved_at == h.saved_at, at + ": in the same seat")
	ok(await until(func(): return s.view.coop.phase == h.coop.phase and s.pv == h.get("pv")[p]), at + ": and sees the run as it is")
	ok(pool.all(func(k): return Run.entry(s.view, k) != null), at + ": with everything they had")
	if how != 2: ok(_state(h) == before, at + ": nothing was lost by it")
	ok(await until(func(): return not cloud.lobbies[h.steam_lobby()].joinable), at + ": the door is shut again")
	# and the choice is theirs again
	if h.coop.phase == "vote":
		var to: Array = Coop.reachable(h.coop)
		ok(s.act("vote", [to[0]]) and await until(func(): return h.coop.votes[p] == to[0] or h.coop.visited.size() > 0 and h.coop.phase != "vote"), at + ": their vote counts")

# ---- in real battles ----
var ctls := {}
func _opens(setup: Dictionary, info: Dictionary, s: Session, k: String) -> void:
	var state := {}
	if info.get("late", false):
		var c := Ctl.new()
		c.me = 2 * int(info.p)
		state = await s.catch_up(setup, c)
		if s.battle.get("b") != info.b: return   # the next battle is on already
		if state.is_empty(): s.battle_closed(); return
	var ctl := Ctl.new()
	ctl.me = 2 * int(info.p)
	ctl.coop_names = s.battle_names()
	ctl.start(setup)
	if not state.is_empty(): ctl.adopt(state)
	s.paced = false
	s.attach(ctl)
	ctls[k] = ctl

# everyone builds something, then is ready; the fights run as fast as they can, `ticks` a frame
var _built := {}
var speed := 2.0
var _was := 0
func _fight(h: Session) -> void:
	# While somebody who came back plays the battle through, the others go on at the fastest speed there is, as they would. All the copies share
	# this one process: at 2 seconds a frame the others left them no time, and on a busy computer they never caught up.
	var now := Time.get_ticks_msec(); var dt := minf(speed, 4.0 * (now - _was) / 1000.0) if _catching() else speed
	_was = now
	for k in ctls.keys():
		var s: Session = here.get(k)
		var c = ctls[k]
		if s == null or s.over or s.battle.is_empty() or c.net == null: ctls.erase(k); continue
		c.advance(dt)
		if c.st.phase == "over":
			s.battle_closed(); ctls.erase(k); continue
		if s.held() or c.st.phase != "build" or s.battle_is_ready(): continue
		var key := "%s %d %d" % [k, s.battle.b, c.st.round]
		_built[key] = _built.get(key, 0) + 1
		if _built[key] % 3 == 1 and _built[key] < 10:
			var ids: Array = c.loadout_ids()
			for id in ids:
				if c.side().gold < Sim.cost(c.side(), GD.DEF[id]): continue
				var at = spot(c.side(), GD.DEF[id])
				if at != null: c.pick_card(id); c.rot = at[2]; c.place_at(Vector2i(at[0], at[1])); break
		elif _built[key] > 12: c.start_round()

func _catching() -> bool:
	return here.keys().any(func(k): return not ctls.has(k) and not here[k].battle.is_empty() and here[k].battle.get("late", false) and here[k].battle.get("ctl") != null)

# plays runs until enough went missing: how long one lasts changes with every rule
func _enough(n: int, seed_v: int) -> void:
	var turn := 0
	for k in 4:
		turn += await _battles(n, seed_v + 10 * k)
		if fails or turn >= 8: break
	ok(fails or turn >= 8, "%d players: enough of them went missing in battles: %d" % [n, turn])

func _battles(n: int, seed_v: int) -> int:
	await _new_team()
	ctls = {}; _built = {}
	var h := await _start(n, seed_v)
	for k in here: here[k].battle_started.connect(_opens.bind(here[k], k))
	var seen := {}
	var turn := 0
	var fought := 0
	var dropped := ""
	for step in 60000:
		if h.view.coop.phase == "over" or turn >= 12: break
		if h.coop.phase == "battle" or not h.battle.is_empty() or not ctls.is_empty():   # a friend may still watch the end of it
			_fight(h)
			var c = ctls.get("Evan")
			if c != null and not h.held() and c.st.round >= 2 and ctls.size() == n and not h.coop.away.has(true) and h.battle.log.size() > 4:
				var phase: String = c.st.phase
				var key := "%d %d %s" % [h.battle.b, c.st.round, phase]
				if phase in ["build", "combat"] and key != dropped and (phase == "build" or c.st.t > 2.0) and (c.st.round + (1 if phase == "build" else 0)) % 2 == 0:
					dropped = key
					turn += 1
					var who: String = NAMES[1 + turn % (n - 1)]
					await _leaves_a_battle(h, n, who, "%d players, round %d, %s, %s" % [n, c.st.round, phase, who], turn, seen)
					if fails: return turn
		else:
			for s in _live():
				if s.battle.is_empty(): _choices(s)
		await process_frame
	print("%d players, battles: %s; %d rounds compared" % [n, seen, h.battle_hashes.size()])
	ok(h.desyncs == 0, "%d players: every copy fought the same battles (%d differ)" % [n, h.desyncs])
	for k in here:
		var bad: Array = here[k].battle_hashes.filter(func(x): return not x in h.battle_hashes)
		ok(bad.size() <= 1, "%d players: %s saw the same rounds: %s" % [n, k, bad.slice(0, 3)])
	if turn >= 8:
		for what in ["before", "after"]: ok(seen.keys().any(func(x): return x.begins_with(what)), "%d players: back %s they agreed" % [n, what])
	return turn

func _doing(k: String) -> String:
	var s: Session = here[k]
	if s.battle.is_empty(): return "no battle"
	return "%s ops, late %s, pace %s, %s" % [s.battle.ops.slice(0, 1), s.battle.late, s.battle.pace, [s.battle_at(), s.battle.ctl.st.phase, s.battle.ctl.st.round] if s.battle.ctl != null else null]

func _leaves_a_battle(h: Session, n: int, who: String, at: String, turn: int, seen: Dictionary) -> void:
	var p := NAMES.find(who)
	var how: int = [0, 2, 1, 2][turn % 4]
	_goes(who, turn % 3 == 0)
	ok(await until(func(): return _out_of(h) == [p] and _same_word(h)), at + ": everybody waits: %s" % [h.hold])
	for i in 5: _fight(h); await process_frame
	var was := ctls.keys().map(func(k): return [Session.battle_hash(ctls[k].st), ctls[k].st.get("t")])
	for i in 20: _fight(h); await process_frame
	ok(ctls.size() == n - 1 and ctls.keys().map(func(k): return [Session.battle_hash(ctls[k].st), ctls[k].st.get("t")]) == was, at + ": the battle stands still")
	var b: int = h.battle.b
	var round0: int = ctls.Evan.st.round
	if how == 1:
		h.agree(true)
		await frames(4)
		if n == 2: how = 2
	if how == 2:
		_all_say(h)
		ok(await until(func(): return not h.held() and _live().all(func(s): return not s.held())), at + ": all agree")
		var rounds := turn % 3   # gone for none, one or two rounds more
		await until(func():
			if h.battle.is_empty() or h.battle.done or ctls.Evan.st.round >= round0 + rounds: return true
			_fight(h); return false, 30.0)
	await _returns(who, h)
	var paused := h.held()
	ok(await until(func(): _fight(h); return h.coop.phase == "over" or not h.held() and not h.coop.away[p] and not here[who].view.is_empty(), 40.0), at + ": back in: %s %s %s %s" % [h.coop.phase, h.hold, said, _doing(who)])
	if h.coop.phase == "over" and here[who].view.is_empty():   # the team lost its last life while they were out: nobody comes back into that
		print(at, ": the run ended while they were out, after ", turn); seen["over"] = 1; return
	if h.battle.is_empty() or h.battle.done or h.battle.b != b:
		seen["too late"] = seen.get("too late", 0) + 1; return
	seen[["before", "during", "after"][how]] = seen.get(["before", "during", "after"][how], 0) + 1
	ok(ctls.has(who) and not h.battle.away[p], at + ": their battle is open, and no AI builds for them")
	if not ctls.has(who): return
	if paused: ok(absi(ctls[who].st.round - ctls.Evan.st.round) <= 1, at + ": where the others are, the slowest of them a fight behind: %d %d" % [ctls[who].st.round, ctls.Evan.st.round])
	# they build again themselves in the next building phase
	var mine := [false]
	await until(func():
		if h.battle.is_empty() or h.battle.done or h.battle.b != b: mine[0] = true; return true
		_fight(h)
		if h.battle.is_empty(): mine[0] = true; return true      # that fight was the last
		mine[0] = h.battle.log.any(func(x): return x.t == "bdo" and x.p == p and x.seq > 0) or h.battle.ready.values().any(func(l): return l[p])
		return mine[0], 30.0)
	ok(mine[0], at + ": and they play")
	# up to the end of the round, for the fingerprints
	var r: int = ctls.Evan.st.round if ctls.has("Evan") else 0
	await until(func():
		if h.battle.is_empty() or h.battle.done or not ctls.has("Evan") or ctls.Evan.st.round > r: return true
		_fight(h); return false, 30.0)
	ok(h.desyncs == 0, at + ": in step")

# ---- two at once, and one more while the others are asked ----
func _two_at_once() -> void:
	await _new_team()
	var h := await _start(4, 31)
	await _play(h, func(): return h.coop.phase == "vote")
	_goes("Sam", false); _goes("Lee", true)
	ok(await until(func(): return _out_of(h).size() == 2 and _same_word(h)) and h.hold.of == 2, "two are missing: %s" % [h.hold])
	here.Ana.agree(true)
	ok(await until(func(): return h.hold.yes == [2]), "one agrees")
	await _returns("Sam", h)
	ok(await until(func(): return _out_of(h) == [3] and here.Sam.hold == h.hold) and h.held(), "one is back, the team still waits for the other: %s" % [h.hold])
	ok(h.hold.of == 3 and h.hold.yes == [2], "and the one who is back is asked too: %s" % [h.hold])
	h.agree(true); here.Sam.agree(true)
	ok(await until(func(): return not h.held()) and h.coop.away == [false, false, false, true], "the AI plays for the one who isn't: %s" % [h.coop.away])
	# another goes while the AI plays for the first
	_goes("Ana", false)
	ok(await until(func(): return _out_of(h) == [2]) and h.hold.of == 2, "it asks again: %s" % [h.hold])
	h.agree(true)
	ok(await until(func(): return h.hold.yes == [0]), "one of two")
	_goes("Sam", false)   # during the vote
	ok(await until(func(): return _out_of(h) == [2, 1]) and h.hold.of == 1 and h.hold.yes.is_empty() and h.held(), "one more goes: whoever is still here is asked about both: %s" % [h.hold])
	h.agree(true)
	ok(not h.held() and h.coop.away == [false, true, true, true], "alone, the host goes on with three")
	await _play(h, func(): return h.coop.visited.size() == 2 or h.coop.phase == "over")
	ok(h.coop.visited.size() == 2, "and the run moves")
	for k in ["Lee", "Ana", "Sam"]: _returns(k, h)
	ok(await until(func(): return h.coop.away == [false, false, false, false] and not h.held(), 25.0), "all three come back at once: %s %s %s" % [h.coop.away, h.hold, said])
	ok(await _play(h, func(): return h.coop.phase == "over") and h.coop.phase == "over", "and they finish the run")
	# nobody waits for anyone once it is over
	_goes("Lee", false)
	ok(await until(func(): return h.coop.away[3]) and not h.held(), "after the run nobody waits")
	here.Lee = _session("Lee")
	here.Lee.join_steam_lobby("Lee", h.steam_lobby())
	ok(await until(func(): return said.has("Lee")), "and nobody comes back into it: %s" % said.get("Lee", ""))
	h.leave()

# ---- a connection that only stalls, on either side ----
func _stall() -> void:
	await _new_team()
	var h := await _start(3, 33)
	for s in here.values(): s.room.QUIET = 0.4; s.room.PING = 0.1
	await _play(h, func(): return h.coop.phase == "vote")
	here.Sam.process_mode = Node.PROCESS_MODE_DISABLED
	var t := Time.get_ticks_msec()
	ok(await until(func(): return _out_of(h) == [1]), "silence is noticed")
	ok(Time.get_ticks_msec() - t < 2000, "soon")
	ok(not h.room.is_gone(1), "without giving up the connection")
	here.Sam.process_mode = Node.PROCESS_MODE_ALWAYS
	ok(await until(func(): return not h.held() and not here.Sam.held() and not here.Ana.held()), "and it is over when they are heard again")
	# the same after the others went on without them
	here.Sam.process_mode = Node.PROCESS_MODE_DISABLED
	await until(func(): return _out_of(h) == [1] and here.Ana.held())
	h.agree(true); here.Ana.agree(true)
	ok(await until(func(): return h.coop.away[1]), "the AI plays")
	here.Sam.process_mode = Node.PROCESS_MODE_ALWAYS
	ok(await until(func(): return not h.coop.away[1]) and await until(func(): return here.Sam.view.coop.away == [false, false, false]), "until then")
	# a copy that is loading a battle gets longer
	h.room.loading(1)
	here.Sam.process_mode = Node.PROCESS_MODE_DISABLED
	await create_timer(1.0).timeout
	ok(not h.held(), "a copy that is loading a battle isn't missing")
	here.Sam.process_mode = Node.PROCESS_MODE_ALWAYS
	await create_timer(0.3).timeout
	# the host stalls: the guests stand still by themselves
	h.process_mode = Node.PROCESS_MODE_DISABLED
	ok(await until(func(): return here.Sam.held() and here.Ana.held()), "without the host the others stand still")
	h.process_mode = Node.PROCESS_MODE_ALWAYS
	ok(await until(func(): return not here.Sam.held() and not here.Ana.held()), "and go on with them")
	await frames(10)
	ok(not h.held() and h.coop.away == [false, false, false], "the host's own standstill is nobody else's: %s" % [h.hold])
	# the connection really breaks: the guest knows how to come back, and does
	here.Ana.room.SILENT = 0.8
	h.process_mode = Node.PROCESS_MODE_DISABLED
	ok(await until(func(): return here.Ana.over) and here.Ana.lost and here.Ana.joined.kind == "steam" and int(here.Ana.joined.to) == h.steam_lobby(), "a guest who lost the host knows the way back: %s" % [here.Ana.joined])
	h.process_mode = Node.PROCESS_MODE_ALWAYS
	await _returns("Ana", h)
	ok(await until(func(): return not here.Ana.view.is_empty() and not h.held()), "and comes back")
	# a stranger finds no way in, also while somebody is missing
	_goes("Sam", false)
	await until(func(): return h.held())
	_session("Kim").join_steam_lobby("Kim", h.steam_lobby())
	ok(await until(func(): return said.has("Kim")) and "started" in said.Kim, "a stranger is turned away: %s" % said.get("Kim", ""))
	here.erase("Kim")
	ok(h.coop.n == 3 and _out_of(h) == [1], "and the seat stays free")
	h.leave()
	ok(await until(func(): return here.Ana.over) and not here.Ana.lost and "saved on Evan's computer" in said.Ana, "the host's leaving ends it: %s" % said.get("Ana", ""))

# ---- a saved run without somebody ----
func _start_without() -> void:
	for n in [2, 3, 4]:
		await _new_team()
		var h := await _start(n, 50 + n)
		await _play(h, func(): return h.saved_at == [1, "prep"])
		var id: String = _saved()[0].id
		var offers: Array = h.coop.runs.map(func(r): return RT.canon(r.offer))
		h.leave()
		await until(func(): return here.values().all(func(s): return s.over))
		await _evening()
		h = _session("Evan")
		h.host_saved("Evan", id)
		await until(func(): return h.code != "")
		for k in NAMES.slice(1, n - 1):
			_session(k).join_steam_lobby(k, h.steam_lobby())
			await until(func(): return h.room.here.count(true) == here.size())
		var late: String = NAMES[n - 1]
		ok(h.not_here() == [n - 1] and not h.can_start() and not h.start_run(), "%d players: one isn't here" % n)
		if n > 2:
			for s in here.values(): if s != h: s.agree_start(true)
			ok(await until(func(): return h.room.agreed.count(true) == n - 2) and not h.started, "%d players: the host hasn't agreed: %s" % [n, h.room.agreed])
			# the missing one shows up after all, and goes again: nobody has agreed any more
			_session(late).join_steam_lobby(late, h.steam_lobby())
			ok(await until(func(): return h.not_here().is_empty() and h.room.agreed.count(true) == 0), "%d players: back in time" % n)
			here[late].leave(); here.erase(late)
			ok(await until(func(): return h.not_here() == [n - 1]) and h.room.agreed.count(true) == 0, "%d players: and gone" % n)
			for s in here.values(): if s != h: s.agree_start(true)
			await until(func(): return h.room.agreed.count(true) == n - 2)
		h.agree_start(true)
		ok(await until(func(): return here.values().all(func(s): return not s.view.is_empty())) and h.started, "%d players: all agree, and the run goes on" % n)
		ok(h.coop.n == n and h.coop.names == NAMES.slice(0, n) and h.coop.away == range(n).map(func(p): return p == n - 1), "%d players: the AI plays for one: %s" % [n, h.coop.away])
		ok(h.coop.runs[n - 1].phase == "map" and h.coop.runs[0].phase == "reward", "%d players: it has picked their reward" % n)
		ok(RT.canon(Saves.new("user://coop_resume_test/Evan/coop").open(id).coop.runs[n - 1].offer) == offers[n - 1], "%d players: but the save still has it" % n)
		await _play(h, func(): return h.saved_at == [2, "vote"])
		ok(_saved()[0].head.players.size() == n and _saved()[0].head.players[n - 1].name == late and str(_saved()[0].head.players[n - 1].steam) == str(svc[late].get_player_id()), "%d players: the next save keeps their seat" % n)
		if n == 3:   # they come in later the same evening
			await _returns(late, h)
			ok(await until(func(): return h.coop.away.count(true) == 0 and not here[late].view.is_empty()), "they join the run that is on")
		h.leave()
		await until(func(): return here.values().all(func(s): return s.over))
		await _evening()
		h = await _resume(n, id)
		ok(h.coop.away.count(true) == 0 and h.coop.visited.size() == 2, "%d players: another day, everyone is back" % n)
		h.leave()
		await _evening()
