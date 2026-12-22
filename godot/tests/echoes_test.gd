# Echoes: a battle plays out the same every time, recorded Echoes replay, the Echo side rebuilds its recorded base each round, and
# test runs meet Echoes on normal battle stops.
# args: nothing for everything but the training Echoes' replays; "replay K N" replays part K (from 0) of N of them
extends "res://godot/tests/test.gd"

const Echo := preload("res://godot/steam/echo_store.gd")
const Value := preload("res://godot/bots/value_bot.gd")
const RunBot := preload("res://godot/bots/run_bot.gd")
const REMAKE := "run godot/bots/make_echoes.gd"

func run() -> bool:
	Echo.on = true
	var all := Echo.training()
	ok(all.size() >= 40 and all.size() == Echo.data().echoes.size(), "training Echoes are from other rules: " + REMAKE)
	if all.is_empty(): return true
	if args.size() == 3 and args[0] == "replay":
		for i in range(int(args[1]), all.size(), int(args[2])):
			var c := Echo.check(all[i])
			ok(c.ok, "training Echo %s does not replay (%s): %s" % [all[i].id, REMAKE, c.why])
		return true
	var ids := {}
	for e in all: ids[e.id] = true
	ok(ids.size() == all.size(), "training ids unique")
	# the same battle twice gives the same end
	var ends := range(1, 7).map(fight)
	ok(ends == range(1, 7).map(fight), "a battle differs between two runs")
	ok(ends[0] != ends[1] or ends[1] != ends[2], "different battles should differ")
	_tampering(all)
	_echo_side(all)
	_runs(all, 3)
	return true

func fight(s: int) -> String:
	var ids := range(s % 5, GD.BUILDINGS.size(), 5).slice(0, 6).map(func(i): return GD.BUILDINGS[i].id)
	var st := Sim.newBattle(ids, Sim.rollEnemy(s))
	Value.fight(st, Value.Rand.new(s), ids)
	return Echo.fingerprint(st)

# a changed Echo fails the check
func _tampering(all: Array) -> void:
	var base: Dictionary = all.filter(func(e): return e.rounds.size() >= 4 and e.rounds[2].b.size() >= 2 and e.rounds[1].b.size())[0]
	var tricks := {
		"higher level": func(e): e.rounds[2].b[0][4] += 3,
		"extra building": func(e): e.rounds[1].b.append(e.rounds[1].b[0].duplicate()),
		"other result": func(e): e.result.won = not e.result.won,
		"unpaid upgrade": func(e): e.acts.append([e.rounds.size(), "upgrade", 1]),
		"unknown building": func(e): e.playerIds[0] = "nope",
		"old rules": func(e): e.v = "r0-old",
	}
	for what in tricks:
		var e: Dictionary = base.duplicate(true)
		tricks[what].call(e)
		ok(not Echo.check(e).ok, "check missed: " + what)

# the Echo side rebuilds its recorded base every round and has no enemy AI
func _echo_side(all: Array) -> void:
	var ec := Echo.for_node(all.filter(func(e): return e.rounds.size() >= 6)[0])
	var foe := Echo.foe_setup(ec, 77)
	var ids := range(6).map(func(i): return GD.BUILDINGS[i].id)
	var st := Sim.newBattle(ids, foe.enemy, foe.opts)
	ok(st.sides[1].placed.is_empty() and st.sides[1].gold == 0, "Echo side starts empty, no gold")
	var r := Value.Rand.new(5)
	var seen := 0
	while st.phase != "over" and st.round < 40:
		Value.build(st, r, ids)
		Sim.startRound(st)
		var want: Dictionary = ec.rounds[mini(st.round, ec.rounds.size()) - 1]
		var got := Sim.snapshot(st.sides[1])
		ok(Echo.same(got.b, want.b) and got.towerLvl == want.towerLvl, "Echo base differs in round %d" % st.round)
		seen += 1
		while st.phase == "combat": Sim.tick(st, float(GD.CFG.dt))
		if st.phase == "build": ok(st.sides[1].gold == 0, "Echo has no gold")
	ok(seen >= 3, "rounds checked: %d" % seen)

# test runs meet Echoes; their own battles are recorded, saved and loaded, and replay
func _runs(all: Array, n: int) -> void:
	var own := []
	var met_any := 0
	var again := 0
	for s in range(1, n + 1):
		var recs := []
		var x := RunBot.play_random(Run.newRun(900000 + s), Value.Rand.new(900000 + s), {"pool": all + own, "on_echo": func(rec, _run): recs.append(rec), "each_step": saved})
		var met: Array = x.battles.filter(func(b): return b.echo != null).map(func(b): return b.echo)
		var once := {}
		for id in met: once[id] = true
		ok(once.size() == met.size(), "same Echo twice in one run")
		ok(met.all(func(id): return not id.begins_with("y" + Echo.base36(int(x.run.seed) & 0xFFFFFFFF) + ".")), "met an Echo of this same run")
		ok((x.run.echoesMet if x.run.get("echoesMet") != null else []) == met, "echoesMet lists the Echoes fought")
		ok(x.battles.all(func(b): return b.type == "battle" or b.echo == null), "Echo on an elite or boss stop")
		ok(x.battles.all(func(b): return b.floor > 0 or b.echo == null), "floor 1 is always the enemy (Evan: \"AI first floor\")")
		met_any += met.size()
		for rec in recs:
			# as the store writes and reads it, in a game that has not met these copies yet
			var e: Dictionary = Echo.unpack(Echo.pack(rec))
			for id in GD.DEF.keys():
				if "#" in id: GD.DEF.erase(id)
			again += int(e.setup.opts.get("echo") != null)
			var c := Echo.check(e)
			ok(c.ok, "recorded Echo does not replay: %s %s" % [rec.id, c.why])
			own.append(e.merged({"at": s}, true))
	ok(met_any > 0 and own.size() > 0, "Echoes met: %d" % met_any)
	ok(again > 0, "an Echo recorded from a battle against an Echo")
