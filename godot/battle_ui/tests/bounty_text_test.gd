# The gold that floats up where an enemy falls (godot/battle/bounty_text.gd): only your team's, always the gold really earned, gone
# after a few seconds, nothing old on a battle taken up again, and none of it where no screen asked for it.
# Run: godot --headless --path . -s godot/battle_ui/tests/bounty_text_test.gd
extends "res://godot/tests/test.gd"

const Bounty := preload("res://godot/battle/bounty_text.gd")
const Screen_ := preload("res://godot/battle_ui/battle_screen.tscn")
const Ctl := preload("res://godot/battle_ui/battle_controller.gd")
const View := preload("res://godot/battle/battle_view.tscn")

func shown(b) -> int:
	return b.live.reduce(func(n, x): return n + x.n, 0)

func gold(n: int, pos := 60.0, lat := 0.0, team := 0) -> Dictionary:
	return {"n": n, "team": team, "pos": pos, "lat": lat, "air": false}

func apart(b) -> bool:
	var r: Array = b.live.map(func(x): return Rect2(b.place(x) - b.box(x) / 2, b.box(x)).grow(-1))
	for i in r.size(): for j in i: if r[i].intersects(r[j]): return false
	return true

func run() -> bool:
	var plain = View.instantiate(); root.add_child(plain); await process_frame
	ok(not plain.bounty.on, "off until a screen turns it on: the menu's battle shows none")
	plain.queue_free()
	var s = Screen_.instantiate(); root.add_child(s); await process_frame
	s.start(Ctl.sample_setup(5), {})
	s.set_process(false); s.view.auto_draw = false
	await process_frame
	var b = s.view.bounty
	var st := {"golds": [gold(9), gold(9)]}
	ok(b.on, "the battle screen shows it")
	b.begin(st); b.step(st, 0.05)
	ok(b.live.is_empty(), "what came before a battle is taken up again isn't shown")
	st.golds.append_array([gold(3), gold(4, 60.0, 0.0, 1)])
	b.step(st, 0.05)
	ok(b.live.size() == 1 and shown(b) == 3, "yours shows, the enemy's doesn't")
	st.golds.append(gold(3, 40.0).merged({"own": 2})); b.step(st, 0.0)
	ok(shown(b) == 3, "what a teammate's fallen units bring is not yours to see")
	var y0: float = b.place(b.live[0]).y
	for i in 20: b.step(st, 0.05)
	ok(b.place(b.live[0]).y < y0 - 5, "it rises")
	for i in 60: b.step(st, 0.05)
	ok(b.live.is_empty(), "and is gone after a few seconds")
	# a few in one place stand apart
	for i in 6: st.golds.append(gold(2, 60.0 + i * 0.2))
	b.step(st, 0.05)
	ok(b.live.size() == 6 and shown(b) == 12 and apart(b), "six that fall together are six numbers, none over another")
	s.view.camera.turn = 1.2; s.view.camera.snap(); b.step(st, 0.05)
	ok(apart(b), "also once the camera has turned")
	b.begin(st)
	# a crowd: joined, but not a gold lost or made up
	var sum := 0
	for i in 55: st.golds.append(gold(1 + i % 5, 58.0 + (i % 11) * 0.4, (i % 7) - 3.0)); sum += 1 + i % 5
	b.step(st, 0.05)
	ok(b.live.size() <= Bounty.MOST and shown(b) == sum, "a crowd's numbers join: %d in %d, %d earned" % [shown(b), b.live.size(), sum])
	b.begin(st)
	var heard := []; var hear := func(kind: String, _at: Vector3): if kind == "gate_gold": heard.append(kind)
	s.view.fx.heard.connect(hear)
	st.golds.append({"n": 25, "team": 0, "pos": 120.0, "lat": 0.0, "gate": true}); st.golds.append(gold(1))
	b.step(st, 0.05)
	ok(heard.size() == 1, "the gold for a mark of the enemy tower's is heard, a fallen unit's isn't: %s" % [heard])
	ok(b.font_size(b.live[0]) > 1.4 * b.font_size(b.live[1]), "the tower's is bigger")
	st.golds.append({"n": 25, "team": 1, "pos": 0.0, "lat": 0.0, "gate": true}); b.step(st, 0.05)
	ok(heard.size() == 1, "nor the enemy's for your tower")
	s.view.fx.heard.disconnect(hear)
	# the room a number is given holds all of it, its coin too
	ok(b._coin != null, "the coin's picture is there")
	for n in [5, 18, 118, 250]:
		var x := {"n": n, "gate": false}
		var fs: int = b.font_size(x)
		var w: float = fs * (Bounty.COIN + Bounty.GAP) + Bounty.UI.font("bold").get_string_size("+%d" % n, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
		ok(b.box(x).x >= w and b.box(x).x < w + fs, "+%d and its coin fit their room: %d of %d" % [n, w, b.box(x).x])
	b.step({"golds": []}, 0.05)
	b.begin({"golds": []})
	ok(b.live.is_empty(), "a new battle begins with none")
	# a real fight: everything it earned was shown
	var ctl = s.ctl
	for si in 2:
		ctl.st.sides[si].gold = 30000.0
		for at in GD.UNLOCK_ORDER: ctl.st.sides[si].unlocked[at] = true
		for d in ctl.st.sides[si].loadout:
			for at in GD.UNLOCK_ORDER: if Sim.place(ctl.st, si, d.id, at.x, at.y) != null: break
	b.begin(ctl.st)
	var got := 0; var was := 0; var before: float = ctl.side().gold
	for r in 2:
		Sim.startRound(ctl.st)
		while ctl.st.phase == "combat":
			Sim.tick(ctl.st, GD.CFG.dt)
			was = shown(b)
			b.step(ctl.st, 0.0)
			got += shown(b) - was
			if ctl.st.tickN % 40 == 0: b.live.clear()
	ok(got > 0 and got == int(ctl.side().bounty), "a fight's floating gold is what the bounties paid (%d, %d)" % [got, ctl.side().bounty])
	# the report's two numbers
	var rep: Dictionary = ctl.report()
	ok(rep.bounty == [ctl.side().bounty, ctl.foe().bounty], "the battle report has both sides' bounties")
	# reading a unit says what it pays
	Sim.startRound(ctl.st)
	for u in ctl.st.units:
		ctl.select_unit(u.id)
		ok((ctl.unit_info().bounty != "") == (u.bounty > 0), "a unit's card says its bounty, if it has one")
		if u.id > 20: break
	s.queue_free()
	return true
