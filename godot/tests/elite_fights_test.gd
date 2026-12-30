# Checks which elite has which twist of its own (sim/twists.gd, RUN.TWISTS marked `elite`): every elite has one, none comes again before the others have
# been met, and the events, tiers and co-op that touch an elite or make one. With stand-in twists, so that it holds for however many there are.
extends "res://godot/tests/test.gd"

const Twists := preload("res://godot/sim/twists.gd")
const Coop := preload("res://godot/run/coop.gd")

var real: Array

func give(n: int) -> void:
	GD.RUN.TWISTS = real.filter(func(t): return not t.get("elite", false))
	for i in n: GD.RUN.TWISTS.append({"id": "own%d" % i, "name": "Own %d" % i, "text": "", "on": true, "elite": true, "v": {}})

func elites(map: Dictionary) -> Array:
	var out := []
	for row in map.floors: out += row.filter(func(n): return n.type == "elite")
	return out
func own(n: Dictionary) -> bool: return Twists.isElite(n.enemy.get("modifier"))

# a run on seed s's single path whose elites are at least n
func with_elites(n: int, tier := 0) -> Dictionary:
	var s := 1
	while elites(Run.newRun(s).map).size() < n: s += 1
	return Run.newRun(s, tier)

func run() -> bool:
	GD.ensure()
	real = GD.RUN.TWISTS
	_dealt()
	_gauntlet()
	_wild_and_sundered()
	_endless()
	GD.RUN.TWISTS = real
	return true

func _dealt() -> void:
	give(0)
	var plain := {}
	for s in 60: plain[s] = Run.newRun(s)
	ok(plain.values().all(func(r): return elites(r.map).all(func(n): return not own(n))), "with none of them on, elites are what they were")
	for k in [1, 2, 3]:
		give(k)
		var first := {}
		var two := 0
		for s in 60:
			var r := Run.newRun(s)
			var e := elites(r.map)
			ok(e.all(own), "every elite has one of %d" % k)
			ok(r.rng == plain[s].rng and JSON.stringify(r.shop) == JSON.stringify(plain[s].shop), "nothing else of the run moves")
			for i in r.map.floors.size():
				var n: Dictionary = r.map.floors[i][0]
				if n.type != "elite": ok(JSON.stringify(n) == JSON.stringify(plain[s].map.floors[i][0]), "nor any other stop")
			if e.is_empty(): continue
			first[e[0].enemy.modifier] = first.get(e[0].enemy.modifier, 0) + 1
			if e.size() == 2:
				two += 1
				ok((e[0].enemy.modifier != e[1].enemy.modifier) == (k > 1), "two elites, two different ones")
			ok(Run.twists(r, e[0]).size() == 1, "it is the only twist there")
		ok(two > 0 and first.size() == k, "each comes first now and then: %s" % first)
	give(3)
	var met := []
	for i in 9:
		met.append(Twists.nextElite(77, met))
		if i % 3 == 2: ok(range(3).all(func(x): return met.slice(i - 2, i + 1).has("own%d" % x)), "all three before one comes again: %s" % [met])
	GD.RUN.TWISTS[-1].on = false
	ok(range(9).all(func(s): return elites(Run.newRun(s).map).all(func(n): return n.enemy.modifier != "own2")), "one that is off is left out")

# The Thrown Gauntlet makes an elite of a battle: it gets one the run hasn't on its map, and a stop you didn't take is what it was
func _gauntlet() -> void:
	give(3)
	var made := 0
	for s in 40:
		for tier in [0, 4]:
			var r := Run.newRun(s, tier)
			r.phase = "event"
			for f in range(1, r.map.floors.size() - 2):
				var here: Dictionary = r.map.floors[f][0]
				var to: Dictionary = r.map.floors[f + 1][0]
				if to.type != "battle": continue
				var x: Dictionary = r.duplicate(true)
				x.at = here.id; x.visited = range(f + 1); x.event = {"kind": "bargain", "id": "gauntlet", "title": ""}
				if not Run.eventChoose(x, {"key": "yes"}): continue
				var n: Dictionary = Run.node(x, to.id)
				var others := elites(x.map).filter(func(m): return m.id != n.id).map(func(m): return m.enemy.modifier)
				made += 1
				ok(n.type == "elite" and own(n) and (others.size() > 2 or not others.has(n.enemy.modifier)), "a new elite's own: %s beside %s" % [n.enemy.modifier, others])
				ok(n.enemy.get("second") == to.enemy.get("second"), "the second twist of its stop stays")
				Run._endDare(x)
				ok(JSON.stringify(Run.node(x, to.id)) == JSON.stringify(to), "without the dare it is the battle it was")
				break
	ok(made > 20, "%d Gauntlets" % made)

func _wild_and_sundered() -> void:
	give(3)
	var r := with_elites(2, 4)
	var e := elites(r.map)
	ok(Run.twists(r, e[0]).size() == 1 and Run.twists(r, e[1]).size() == 2 and not Twists.isElite(e[1].enemy.second), "Wild Lands: in act two one more, a usual one")
	r.team = 2
	r.dare = {"id": "sundered", "stops": [e[1].id]}
	ok(Run.twists(r, e[1]).size() == 1 and not Run.twists(r, e[1])[0].get("elite", false), "The Sundered Field: not its own")
	r.dare = {"id": "oath", "stops": [e[1].id]}
	ok(Run.twists(r, e[1]).size() == 2, "another dare leaves both")

# over the maps of an Endless run, alone and as a team, after a save too
func _endless() -> void:
	give(3)
	for team in [false, true]:
		var c: Dictionary = Coop.newCoop(9, ["A", "B"], [], true) if team else {}
		var r: Dictionary = c.runs[0] if team else Run.newRun(9, 0, null, true)
		var met := []
		for loop in 8:
			var e := elites(r.map)
			ok(e.all(own), "loop %d" % (loop + 1))
			met += e.map(func(n): return n.enemy.modifier)
			for x in c.runs if team else [r]: x.visited = range(r.map.floors.size())
			if team: Coop.nextLoop(c)
			else:
				Run.nextLoop(r)
				r = RunSave.fromSave(JSON.parse_string(JSON.stringify(r)))
			ok(r.elitesMet == met, "it remembers those it met")
		ok(met.size() > 4, "%d elites" % met.size())
		for i in met.size() / 3:
			var x := met.slice(3 * i, 3 * i + 3)
			ok(x[0] != x[1] and x[1] != x[2] and x[0] != x[2], "all three before one comes again: %s" % [met])
