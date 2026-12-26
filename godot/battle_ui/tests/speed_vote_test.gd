# The team's vote on the speed of a co-op fight (Evan, 2026-12-24: "You should be able to vote for the combat speed in coop"):
# the count (coop_session.gd tally), the vote's way between the copies with the messages taking their time, a late vote and a
# player who leaves; and the buttons with the voters' faces (battle_hud.gd _vote_cmds) by mouse, keys and controller, for teams of two, three and four.
# Also a round that ends early for the whole team, with nothing left on the lane (Sim.tick), and nobody held up by the jump of the clock.
# Whole fights at their real pace, with a slow computer in the team: godot/tests/coop_net_test.gd.
# Run: godot --headless --path . -s res://godot/battle_ui/tests/speed_vote_test.gd
extends "res://godot/battle_ui/tests/partners_test.gd"

const Room := preload("res://godot/net/net_room.gd")

func _run() -> void:
	Ctl = load("res://godot/battle_ui/battle_controller.gd"); Sim = load("res://godot/sim/sim.gd"); Coop = load("res://godot/run/coop.gd")
	load("res://godot/sim/game_data.gd").ensure()
	_count()
	for n in [2, 3, 4]: _copies(n)
	for n in [2, 4]: _empty_lane(n)
	s = load("res://godot/battle_ui/battle_screen.tscn").instantiate(); root.add_child(s)
	ctl = s.ctl; hud = s.hud
	for size in [Vector2i(1920, 1080), Vector2i(1280, 800)]:
		root.size = size
		for n in [2, 3, 4]: await _buttons(n, "%s, %d players" % [size, n])
	await _alone()
	print("speed vote test: %s" % ("OK" if fails == 0 else "%d failures" % fails))
	quit(1 if fails else 0)

func _count() -> void:
	for x in [[[1, 1], 1], [[4, 1], 1], [[2, 4], 2], [[4, 4], 4], [[2, 2, 1], 2], [[1, 2, 4], 1], [[4, 4, 1], 4], [[2, 2, 4, 4], 2], [[1, 1, 4, 4], 1], [[4, 2, 4, 1], 4], [[], 1]]:
		ok(Session.tally(x[0], []) == x[1], "%s comes to x%d" % x)
	ok(Session.tally([1, 4], [true, false]) == 4 and Session.tally([4, 4, 1, 1], [false, false, false, true]) == 4, "a player who left has no vote")

# ---------- the copies of the game in one process; every message takes `way` seconds ----------
class Wire extends Room:
	var copies: Array
	var from := 0
	var line := []    # [when it arrives, to, message]
	var now := 0.0
	var way := 0.1
	func all(m: Dictionary) -> void:
		for p in range(1, copies.size()): to(p, m)
	func to(p: int, m: Dictionary) -> void: line.append([now + way, p, m.duplicate(true)])
	func send(m: Dictionary) -> void: to(0, m)

func _go_on(l: Array, sec: float, alone := -1) -> void:   # alone: only this copy's fight runs
	for i in roundi(sec * 30):
		for x in l:
			x.room.now += 1 / 30.0
			while x.room.line.size() and x.room.line[0][0] <= x.room.now:
				var m: Array = x.room.line.pop_front()
				if m[1] < l.size() and l[m[1]] != null: l[m[1]]._on_message(x.me, m[2])
		for x in l:
			x._process(1 / 30.0)
			if alone < 0 or x.me == alone: x.battle.ctl.advance(1 / 30.0)

func _copies(n: int) -> void:
	var at := "%d copies" % n
	var opts := {"coop": range(n - 1).map(func(i): return {"ids": IDS[i], "enemy": Sim.rollEnemy(31 + i), "player": {}, "foe": {}})}
	var names := ["A", "B", "C", "D"].slice(0, n)
	var l := []
	for p in n:
		var x = Session.new()
		x.is_host = p == 0; x.me = p; x.started = true
		x.coop = {"names": names, "phase": "battle", "away": names.map(func(_i): return false)} if p == 0 else {}
		if p == 0: x.speed_votes = names.map(func(_i): return 1)
		x.view = {"coop": {"names": names}}
		var w := Wire.new(); w.copies = l; w.from = p; x.room = w
		x.battle = x._new_battle(1, names.map(func(_i): return false))
		var c = Ctl.new(); c.me = 2 * p
		c.start({"playerIds": ["h_fire", "o_earth"], "enemy": Sim.rollEnemy(7), "opts": opts.duplicate(true)})
		x.attach(c); l.append(x)
	var on := func(v: int) -> bool: return l.all(func(x): return x.team_speed == v)
	var last: int = n - 1
	for x in l:
		var c = x.battle.ctl; c.pick_card(c.loadout_ids()[0]); var a: Vector2i = c.ok_cells().keys()[0]; c.place_at(c.anchor_for(a.x, a.y)); c.deselect()
	_go_on(l, 0.5)
	for x in l: x.battle.ctl.start_round()
	_go_on(l, 0.5)
	ok(l.all(func(x): return x.battle.ctl.st.phase == "combat") and on.call(1), at + ": the first fight starts at x1")
	# one wants it faster: everybody sees that, and it stays as it is
	l[last].battle.ctl.set_speed(4)
	ok(l[last].battle_speeds().votes[last] == 4 and l[last].team_speed == 1, at + ": your vote shows at once")
	_go_on(l, 0.5)
	ok(on.call(1) and l.all(func(x): return x.battle_speeds().votes[last] == 4 and x.battle_speeds().votes.count(1) == n - 1), at + ": the others see it, and one isn't enough")
	# the rest come over one by one
	for p in last:
		l[p].battle.ctl.cycle_speed(); l[p].battle.ctl.cycle_speed()
		_go_on(l, 0.5)
		var want: int = Session.tally(range(n).map(func(q): return 4 if q <= p or q == last else 1), [])
		ok(on.call(want), "%s: %d of %d for x4 makes x%d" % [at, p + 2, n, want])
	var t: Array = l.map(func(x): return x.battle_at())
	_go_on(l, 1.0)
	ok(range(n).all(func(p): return absf(l[p].battle_at() - t[p] - 4.0) < 0.3), at + ": and four seconds pass in one")
	ok(t.max() - t.min() < 1.5, "%s: close together (%s)" % [at, t])
	ok(Ctl.speed == 1, at + ": the speed of your own battles is left alone")
	# one copy stands still: the others slow down and wait for it, but never stop
	var was: float = l[0].battle_at()
	_go_on(l, 1.0, 0); _go_on(l, 1.0, 0)
	ok(l[0].battle_pace() < 4.0 and l[0].battle_pace() >= 1.0 and l[0].battle_at() > was + 2.0 and l[last].battle_pace() >= 4.0, "%s: whoever is ahead slows down (x%.1f, x%.1f)" % [at, l[0].battle_pace(), l[last].battle_pace()])
	_go_on(l, 2.5)
	ok(l[0].battle_at() - l[last].battle_at() < 1.5 * 4, at + ": until they are together again")
	# on to the next build phase; a vote sent in the last moment of a fight counts in the next one
	for i in 80:
		if l[0].battle.ctl.st.phase == "combat" and l[0].battle.ctl.st.t < Sim.C("roundTime") - 1.0: _go_on(l, 1 / 30.0 * 3)
	l[last].battle.ctl.set_speed(1)
	_go_on(l, 4.0)
	ok(l.all(func(x): return x.battle.ctl.st.phase == "build" and x.battle.ctl.st.round == 2), at + ": the round ends for all")
	ok(l.all(func(x): return x.battle_speeds().votes[last] == 1) and on.call(Session.tally(range(n).map(func(q): return 1 if q == last else 4), [])), at + ": the late vote counts")
	ok(l[0].desyncs == 0 and l.all(func(x): return x.battle_hashes == l[0].battle_hashes and x.battle_hashes.size() == 1), at + ": every copy fought the same fight")
	# the votes stand for the next fight, and one who leaves takes theirs along
	for x in l: x.battle.ctl.start_round()
	_go_on(l, 1.0)
	ok(l.all(func(x): return x.battle.ctl.st.phase == "combat" and x.battle_speeds().votes[0] == 4), at + ": the votes stand in the next round")
	var gone = l[last]
	l[last] = Session.new(); l[last].me = last; l[last].room = Wire.new()   # nobody there
	l[last].battle = gone.battle
	l[0].coop.away[last] = true; l[0].battle.away[last] = true
	l[0]._count_speed(); l[0]._host_team()
	var left: Array = l.slice(0, last)
	for x in left: x.room.copies = left
	_go_on(left, 1.0)
	ok(left.all(func(x): return x.team_speed == 4 and x.battle_speeds().votes[last] == 0), at + ": who left has no vote")
	_go_on(left, 6.0)
	ok(left.all(func(x): return x.battle.ctl.st.phase == "build" and x.battle.ctl.st.round == 3) and left.all(func(x): return x.battle_hashes == l[0].battle_hashes), at + ": and nobody waits for them")
	# what isn't a speed isn't a vote
	for v in [0, 3, 8, "4", null, 4.0]: l[0]._host_speed(0, v)
	ok(l[0].speed_votes[0] == 4, at + ": only x1, x2 and x4 count")
	gone.battle.ctl.net = null
	for x in l + [gone]:
		if x.battle.get("ctl") != null: x.battle.ctl.net = null
		x.room.free(); x.room = null; x.free()

# towers nobody gets past: the lane is empty long before the time is up
func _empty_lane(n: int) -> void:
	var at := "%d copies, an empty lane" % n
	var opts := {"coop": range(n - 1).map(func(i): return {"ids": IDS[i], "enemy": Sim.rollEnemy(31 + i), "player": {}, "foe": {}})}
	var names := ["A", "B", "C", "D"].slice(0, n)
	var l := []
	for p in n:
		var x = Session.new()
		x.me = p; x.names = names; x.started = true; x.is_host = p == 0
		x.coop = {"names": names, "phase": "battle", "away": names.map(func(_i): return false)} if p == 0 else {}
		if p == 0: x.speed_votes = names.map(func(_i): return 1)
		x.view = {"coop": {"names": names}}
		var w := Wire.new(); w.copies = l; w.from = p; x.room = w
		x.battle = x._new_battle(1, names.map(func(_i): return false))
		var c = Ctl.new(); c.me = 2 * p
		c.start({"playerIds": ["h_fire", "o_earth"], "enemy": Sim.rollEnemy(7), "opts": opts.duplicate(true)})
		c.st.laneLen = 80.0   # a short walk to them
		for i in 2: c.st.sides[i].towerDmgBonus += 1e5
		x.attach(c); l.append(x)
	for x in l:
		var c = x.battle.ctl; c.pick_card(c.loadout_ids()[0]); var a: Vector2i = c.ok_cells().keys()[0]; c.place_at(c.anchor_for(a.x, a.y)); c.deselect()
	_go_on(l, 0.5)
	var built := func(): return l.map(func(x): return x.battle.ctl.st.phase == "build")
	var cut := 0
	for r in range(1, 7):
		for x in l: x.battle.ctl.start_round()
		_go_on(l, 0.5)
		ok(built.call().count(true) == 0, "%s: round %d starts for all" % [at, r])
		_go_on(l, 1.0)
		ok(l.all(func(x): return x.battle_pace() == 1.0 and x.battle.ctl.st.t > 0.7), "%s: round %d runs at full speed for all, the guests a moment behind: %s" % [at, r, l.map(func(x): return [x.battle_pace(), x.battle.ctl.st.t])])
		var secs := 1.5
		while built.call().count(true) == 0 and secs < 40.0:
			_go_on(l, 0.1); secs += 0.1
		_go_on(l, 0.5)
		ok(built.call().count(false) == 0, "%s: round %d is over for all together" % [at, r])
		if secs < Sim.C("roundTime") - 1.0: cut += 1
	ok(cut > 0, at + ": before its time, %d of 6" % cut)
	ok(l[0].desyncs == 0 and l.all(func(x): return x.battle_hashes == l[0].battle_hashes and x.battle_hashes.size() == 6), at + ": every copy fought the same fights")
	for x in l:
		x.battle.ctl.net = null
		x.room.free(); x.room = null; x.free()

# ---------- the buttons ----------
func key(k: int) -> void:
	for down in [true, false]:
		var e := InputEventKey.new(); e.physical_keycode = k; e.keycode = k; e.pressed = down
		root.push_input(e)
	await frames()

func press(b: Control) -> void:
	var at: Vector2 = b.get_global_rect().get_center()
	var m := InputEventMouseMotion.new(); m.position = at; m.global_position = at; root.push_input(m, true)
	for down in [true, false]:
		var e := InputEventMouseButton.new(); e.button_index = MOUSE_BUTTON_LEFT; e.position = at; e.global_position = at; e.pressed = down
		root.push_input(e, true)
	await frames()

# who stands on which button, and which one the fight runs at
func faces(at: String, net: Net) -> void:
	var on: int = net.battle_speeds().on
	for v in [1, 2, 4]:
		var b: Button = hud.command("Speed%d" % v)
		ok(b != null and b.is_visible_in_tree(), "%s: there is a button for x%d" % [at, v])
		if b == null: continue
		var by := range(net.votes.size()).filter(func(p): return net.votes[p] == v and not net.away[p])
		var there: Array = b.find_children("Vote?", "Control", true, false).map(func(f): return int(str(f.name).trim_prefix("Vote")))
		there.sort()
		ok(there == by, "%s: %s on x%d (%s)" % [at, by, v, there])
		for f in b.find_children("Vote?", "Control", true, false): ok(b.get_global_rect().encloses(Rect2(f.global_position, f.size)), "%s: the faces are inside x%d" % [at, v])
		ok(b.get_theme_stylebox("normal") == UI.box("cmd", "sel" if v == on else "", Vector4(4, 4, 4, 4)), "%s: the frame is on x%d" % [at, on])
	ok(ctl.net.battle_pace() == on, at + ": and that is how fast it runs")


func _buttons(n: int, at: String) -> void:
	var kept: int = Ctl.speed
	var net := start(n)
	await key(KEY_2)
	ok(net.votes[0] == 1, at + ": while building 2 is a building")
	ctl.apply_round([]); hud.hide_banner(); ctl.paused = true; await frames()
	faces(at + ", at first", net)
	await press(hud.command("Speed4")); ok(net.votes[0] == 4, at + ": a click votes"); faces(at + ", x4", net)
	await key(KEY_1); ok(net.votes[0] == 1, at + ": 1")
	await key(KEY_2); ok(net.votes[0] == 2, at + ": 2")
	await key(KEY_4); ok(net.votes[0] == 4, at + ": 4")
	await key(KEY_T); ok(net.votes[0] == 1, at + ": T goes round")
	await key(KEY_T); ok(net.votes[0] == 2, at + ": and on"); faces(at + ", x2", net)
	hud.pad_mode = true; hud.refresh()
	for down in [true, false]:
		var e := InputEventAction.new(); e.action = "tow_speed"; e.pressed = down; root.push_input(e)
	await frames()
	ok(net.votes[0] == 4 and hud.prompt_lbl.text.contains("RT"), at + ": RT, and the prompt says so")
	hud.pad_mode = false; hud.refresh()
	# the others'
	net.votes[1] = 4; hud.refresh(); await frames(); faces(at + ", a partner's too", net)
	hud.command("Speed4").mouse_entered.emit(); await frames()
	ok(hud.tip.visible and hud.tip_txt.text.contains("Evan") and hud.tip_txt.text.contains("Sam"), at + ": the tooltip has the names")
	hud.command("Speed4").mouse_exited.emit()
	for p in n: net.votes[p] = 2
	hud.refresh(); await frames(); faces(at + ", all together", net)
	net.votes = [4, 2, 1, 1].slice(0, n); hud.refresh(); await frames(); faces(at + ", all different", net)
	# while you look at a partner's base, and with a unit picked
	ctl.look_at(1); await frames(); faces(at + ", looking", net)
	await key(KEY_1); ok(net.votes[0] == 1 and ctl.looking(), at + ": you can vote from there"); ctl.look_at(-1)
	net.away[n - 1] = true; hud.refresh(); await frames(); faces(at + ", one left", net)
	ok(Ctl.speed == kept, at + ": the speed of your own battles is left alone")
	ctl.paused = false

func _alone() -> void:   # a battle of your own keeps its own speed and shows no faces
	var kept: int = Ctl.speed
	ctl.net = null; ctl.me = 0
	s.start(Ctl.sample_setup(7), {"record": {}}); await frames()
	ctl.start_round(); hud.hide_banner(); await frames()
	await key(KEY_4)
	ok(Ctl.speed == 4 and hud.command("Speed") != null and hud.command("Speed4").find_children("Vote?", "Control", true, false).is_empty(), "alone it is your own speed")
	ctl.set_speed(kept)
