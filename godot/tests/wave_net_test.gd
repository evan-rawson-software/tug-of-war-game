# Oren's wave in co-op, between copies of the game as in tower_aim_net_test.gd: everyone sends theirs at a moment of their own, often pressed
# twice, and every copy has it at the same tick; one that comes as the round ends, from somebody else than Oren or that makes no sense is
# refused; one sent while the game stands still counts when it goes on; and a player who comes back in a fight sees the waves of before.
#   godot --headless --path . -s godot/tests/wave_net_test.gd
extends "res://godot/tests/tower_aim_net_test.gd"

func run() -> bool:
	ids = ["c_pier", "h_fire", "o_earth", "e_earth"]; rules = {"commander": "oren"}
	for x in [[2, 1], [3, 4], [4, 2]]: _rounds(x[0], x[1])
	_refused()
	_stands_still()
	await _back_again()
	return true

# each now and then, twice in a row, with targets for the tower among them
func _sends(k := 0.02) -> void:
	for x in l:
		var c = x.battle.get("ctl")
		if c == null or c.net == null or not c.can_wave() or rnd.randf() > k: continue
		ok(c.wave() and not c.wave() and not c.can_wave(), "a second press asks for nothing")
	_picks(0.02)

func _rounds(n: int, v: int) -> void:
	var at := "%d players at x%d" % [n, v]
	_team(n)
	for x in l: x.battle.ctl.set_speed(v)
	_go(0.5)
	for r in range(1, 4):
		_build()
		ok(l.all(func(x): return x.battle.ctl.has_wave() and not x.battle.ctl.can_wave()), "%s: none while building" % at)
		ok(_start(), "%s: round %d starts" % [at, r])
		ok(_until(func(st): return st.phase == "build" and st.round == r + 1, 40.0, _sends), "%s: and ends" % at)
		_go(0.5)
	_in_step(at)
	var sent: Array = ctl(0).waves.map(func(w): return [w[0], w[2]])
	var once := {}
	for w in sent: once[w] = true
	ok(sent.size() == once.size() and sent.size() >= 2 * n, "%s: once a round each: %s" % [at, sent])
	_free_all()

func _refused() -> void:
	_team(2, [0.15, 0.1], 11)
	_build(); ctl(1).hint = ""
	ctl(1).net.battle_request("wave", []); _go(0.6)
	ok(ctl(0).waves.is_empty() and ctl(1).hint == "", "not while building: %s" % ctl(1).hint)
	_start(); _go(2.0)
	for bad in [["x"], [1], null, {}]: l[1].room.send({"t": "bact", "b": 1, "r": 1, "a": "wave", "args": bad})
	_go(0.6); ok(ctl(0).waves.is_empty(), "nor one that makes no sense")
	for i in 3: l[1].room.send({"t": "bact", "b": 1, "r": 1, "a": "wave", "args": []})   # a copy that asks again and again
	_go(0.8)
	ok(ctl(0).waves.size() == 1 and ctl(0).waves[0][2] == 2 and ctl(1).waves == ctl(0).waves and not ctl(1).can_wave(), "three asked for at once are one, and theirs: %s" % [ctl(0).waves])
	ok(ctl(0).can_wave(), "the other's is still to come")
	_until(func(st): return st.phase == "build", 40.0); _go(0.5)
	# the round ends while it is on its way
	_build(); _start()
	_until(func(st): return st.phase != "combat" or st.t > Sim.C("roundTime") - 0.3, 40.0)
	if ctl(1).can_wave(): ctl(1).wave()
	_until(func(st): return st.phase == "build", 5.0); _go(1.0)
	ok(ctl(1).hint == "" and not ctl(1)._wave_sent, "one too late is let go without a word")
	_build(); _start(); _go(2.0)
	ok(ctl(1).wave(), "and the next round has one again"); _go(1.5)
	ok(ctl(0).waves[-1][2] == 2 and ctl(0).waves[-1][0] == 3, "that arrives")
	_in_step("refused")
	_free_all()
	# who leads with somebody else
	rules = {"commander": "magra"}
	_team(2); _build(); _start(); _go(2.0)
	ok(not ctl(1).has_wave() and not ctl(1).wave(), "nobody else has one")
	ctl(1).net.battle_request("wave", []); _go(0.6)
	ok(ctl(0).waves.is_empty() and ctl(1).waves.is_empty(), "nor gets one by asking")
	_free_all()
	rules = {"commander": "oren"}

func _stands_still() -> void:
	_team(3)
	_build(); _start(); _go(3.0)
	l[0]._miss(2, "lost"); _go(1.0)
	var t: int = ctl(0).st.tickN
	ok(ctl(1).wave(), "sent while everyone waits"); _go(1.0)
	ok(ctl(0).st.tickN == t and ctl(0).waves == [[1, t, 2]], "it counts from where the fight stands: %s, %d" % [ctl(0).waves, t])
	l[0]._caught(2)
	ok(_until(func(st): return st.phase == "build", 40.0, _sends), "it goes on"); _go(0.5)
	_in_step("stands still")
	_free_all()

# gone in the middle of a fight after both have sent theirs, and back in it: their copy plays it through with every wave at its tick
func _back_again() -> void:
	_team(2)
	_build(); _start(); _until(func(st): return st.phase == "build", 40.0, _sends)
	_build(); _start(); _go(3.0)
	for p in 2: ctl(p).wave()
	_go(2.0)
	var before: Array = ctl(0).waves.duplicate(true)
	var gone = l[1]
	l[0]._miss(1, "lost")
	l[1] = _copy(1, ["A", "B"], [0.05, 0.05]); l[1].battle_started.connect(_opens.bind(l[1])); l[1].room.copies = l
	l[0].room.line.clear()
	ok(ctl(0).st.phase == "combat", "it is still on")
	l[0]._on_returned(1)
	for i in 600:
		_go(FRAME)
		await process_frame
		if l[1].battle.get("ctl") != null and not l[1].battle.late and not l[0].held() and not l[0].battle.away[1]: break
	ok(ctl(1) != null and ctl(1).st.phase == "combat" and ctl(1).waves == before and before.size() >= 3, "back in the fight with the waves of before: %s" % [before])
	ok(not ctl(1).can_wave(), "and theirs stays used")
	ok(_until(func(st): return st.phase == "build", 40.0), "to its end"); _go(0.5)
	_build(); _start(); _go(2.0); ok(ctl(1).wave(), "until the next round")
	ok(_until(func(st): return st.phase == "build", 40.0), "to its end"); _go(0.5)
	l[0].battle_hashes = l[0].battle_hashes.slice(-l[1].battle_hashes.size())
	_in_step("back")
	if gone.battle.get("ctl") != null: gone.battle.ctl.net = null
	gone.room.free(); gone.free()
	_free_all()
