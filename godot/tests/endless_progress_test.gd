# Endless runs and what is kept of them: the best floor of each commander and of each co-op team size outlives old, lost and broken files and
# runs given up, opens no difficulty tier, and leaves the normal runs' numbers in Run history alone.
extends "res://godot/tests/test.gd"

const Chronicle := preload("res://godot/ui/core/chronicle.gd")
const Progress := preload("res://godot/ui/core/progress.gd")

class Files extends Node:   # stands in for SteamService
	var cloud := ""
	var disk := ""
	var writes := 0
	func load_file(_slot) -> String: return cloud if cloud != "" else disk
	func load_local(_slot) -> String: return disk
	func save_file(_slot, text: String) -> bool:
		cloud = text; disk = text; writes += 1
		return true

func run() -> bool:
	return _choice() and _best() and _files() and _history()

func at(p: Progress, f: Files, h := {}) -> Progress:
	p.load_from(f, h)
	return p

# an Endless run of this commander, this far
func far(who, loop: int, stops: int, won: int, seed_v := 5) -> Dictionary:
	var r := Run.newRun(seed_v, 0, who, true)
	for i in loop - 1: Run.nextLoop(r)
	r.visited = range(stops)
	r.battles.won = won
	return r

func _choice() -> bool:
	var f := Files.new()
	var p := at(Progress.new(), f)
	ok(not p.endless_for("magra"), "the normal game first")
	p.by.magra.open = 2
	p.choose("magra", 2)
	p.choose("magra", 0, true)
	ok(p.endless_for("magra") and p.last_for("magra") == 2 and not p.endless_for("odrane"), "Endless is remembered for that commander, and the tier before it")
	p = at(Progress.new(), f)
	ok(p.leader == "magra" and p.endless_for("magra") and p.last_for("magra") == 2, "in the file too")
	p.choose("magra", 1)
	ok(not at(Progress.new(), f).endless_for("magra") and p.last_for("magra") == 1, "a tier again")
	p.choose("odrane", 0, true)
	ok(p.endless_for("odrane"), "open from the start")
	var r := Run.newRun(5, 0, "odrane", true)
	r.result = "won"   # never happens; it would open nothing
	ok(p.beat(r) == 0 and p.open_for("odrane") == 0, "it opens no tier")
	f.free()
	return true

func _best() -> bool:
	var f := Files.new()
	var p := at(Progress.new(), f)
	var said := f.writes
	p.reached(Run.newRun(5, 0, "magra"))
	p.reached(far("magra", 1, 0, 0))
	p.reached(far(null, 1, 4, 2))
	ok(p.best.is_empty() and f.writes == said, "nothing for a normal run, before the first floor, or without a commander")
	var a := far("magra", 1, 9, 6)
	p.reached(a)
	ok(p.best_floor("magra") == 9 and p.best_of(a) == 9 and p.is_best(a) and p.best_floor("odrane") == 0, "floor 9")
	said = f.writes
	p.reached(a)
	ok(f.writes == said, "written only when it grows")
	var b := far("magra", 2, 3, 6, 6)
	ok(Run.floorsReached(b) == 16, "floors count on")
	p.reached(b)
	ok(p.best_floor("magra") == 16 and p.is_best(b) and not p.is_best(a), "a later loop is further")
	p.reached(far("magra", 2, 3, 5, 7))
	ok(p.is_best(b), "as far with fewer wins isn't")
	p.reached(far("magra", 2, 3, 6, 7))
	ok(p.is_best(b), "nor just as good")
	var c := far("magra", 2, 3, 7, 8)
	p.reached(c)
	ok(p.is_best(c) and p.best_floor("magra") == 16, "battles won break the tie")
	# co-op: by team size
	for n in [2, 3, 4]:
		var t := far("magra", 1, n + 3, n)
		t.coop = {"n": n}
		p.reached(t)
		ok(p.best_floor(n) == n + 3 and p.is_best(t) and p.best_of(t) == n + 3, "a team of %d" % n)
	ok(p.best_floor("magra") == 16 and p.best.size() == 4, "apart from your own")
	var q := at(Progress.new(), f)
	ok(q.best == p.best and q.is_best(c), "kept in the file: %s" % f.cloud)
	f.free()
	return true

func _files() -> bool:
	var f := Files.new()
	f.cloud = "{\"commanders\": {\"magra\": {\"open\": 2.0, \"last\": 1.0}}, \"endless\": {\"magra\": {\"floor\": 20.0, \"won\": 9.0, \"seed\": 3.0}, \"2\": {\"floor\": 8, \"won\": 4}, \"hadrum\": {\"floor\": 5, \"won\": 9}}}"
	f.disk = "{\"endless\": {\"magra\": {\"floor\": 20, \"won\": 11, \"seed\": 4}, \"2\": {\"floor\": 7, \"won\": 9}, \"odrane\": {\"floor\": 3, \"won\": 2}}}"
	var p := at(Progress.new(), f, {"totals": {"endless": {"hadrum": {"floor": 12.0, "won": 1.0, "runs": 3.0}, "ilvane": {"floor": 2, "won": 1}}}})
	ok(p.best.magra == {"floor": 20, "won": 11, "seed": 4} and p.best_floor(2) == 8 and p.best_floor("odrane") == 3 and p.best_floor("hadrum") == 12 and p.best_floor("ilvane") == 2, "the better one of the cloud, this computer and Run history: %s" % p.best)
	ok(p.open_for("magra") == 2 and not p.endless_for("magra"), "and the tiers are as they were")
	# a file from before there was Endless, and older still
	f.cloud = "{\"v\": 2, \"open\": 4, \"last\": 3, \"leader\": \"ilvane\", \"commanders\": {\"ilvane\": {\"open\": 3, \"last\": 2}}}"; f.disk = f.cloud
	p = at(Progress.new(), f)
	ok(p.leader == "ilvane" and p.open_for("ilvane") == 3 and p.last_for("ilvane") == 2 and p.best.is_empty() and not p.endless_for("ilvane"), "an old file")
	p.reached(far("ilvane", 1, 4, 3))
	var kept: Dictionary = JSON.parse_string(f.cloud)
	ok(kept.open == 4 and kept.last == 3 and kept.commanders.ilvane.open == 3 and kept.endless.ilvane.floor == 4, "keeps what was in it")
	for bad in ["[]", "3", "{\"magra\": 7}", "{\"magra\": {\"floor\": \"x\"}}", "{\"magra\": {\"floor\": -4}}", "{\"nobody\": {\"floor\": 9}, \"5\": {\"floor\": 9}, \"1\": {\"floor\": 9}}"]:
		f.cloud = "{\"endless\": %s}" % bad; f.disk = ""
		ok(at(Progress.new(), f).best.is_empty(), "nonsense is no best: " + bad)
		ok(at(Progress.new(), f, {"totals": {"endless": JSON.parse_string(bad)}}).best.is_empty(), "in Run history neither")
	f.free()
	return true

# Run history: an Endless run is kept and marked, and the normal runs' counts don't move
func _history() -> bool:
	var c := Chronicle.new()
	c.path = "user://endless_progress_test/chronicle.json"
	c.clear_all()
	var play := func(r: Dictionary, result: String):
		c.start_run(r)
		r.result = result; r.phase = "over"
		c.end_run(r)
	play.call(Run.newRun(1, 0, "magra"), "won")
	play.call(Run.newRun(2, 0, "magra"), "won")
	var r := Run.newRun(3, 0, "magra", true)
	c.start_run(r)
	var fight := func(type: String, won: bool):
		for row in r.map.floors:
			for n in row:
				if n.type != type or r.at == n.id: continue
				r.at = n.id; r.visited = range(0); r.phase = "loadout"
				for up in r.map.floors.slice(0, int(n.floor) + 1): r.visited.append(int(up[0].id) if up != row else int(n.id))
				ok(Run.finishBattle(r, won), "a battle")
				c.record_battle(r, n, won, "", [])
				return
	fight.call("boss", true)
	ok(c.store.active.endless and int(c.store.active.floor_reached) == 13 and int(c.store.active.floors_total) == 0 and int(c.store.totals.bosses_beaten) == 3, "the last boss beaten: %s" % int(c.store.totals.bosses_beaten))
	while r.phase == "reward":
		if r.offer.get("boons") != null: Run.pick(r, "boon", 0)
		elif r.offer.get("relics") != null and r.offer.relics.size(): Run.pick(r, "relic", 0)
		else: Run.skip(r)
	ok(Run.loopOf(r) == 2 and r.visited.is_empty(), "the next map")
	c.snapshot(c.store.active, r)
	ok(int(c.store.active.floor_reached) == 13, "still floor 13 until the next stop")
	fight.call("boss", false)
	ok(int(c.store.active.battles[-1].floor) == 26 and int(c.store.active.floor_reached) == 26, "floors count on: %s" % c.store.active.battles[-1].floor)
	r.lives = 0; r.result = "lost"; r.phase = "over"
	c.end_run(r)
	c.load_store()
	var t: Dictionary = c.store.totals
	var rec: Dictionary = c.store.runs[0]
	ok(rec.endless and rec.result == "lost" and rec.end_reason == "no_lives" and int(rec.floor_reached) == 26 and not c.store.runs[1].endless, "kept with its floor")
	ok(int(t.runs_won) == 2 and int(t.runs_lost) == 0 and int(t.win_streak) == 2 and int(t.best_floor) == 0 and int(t.runs_started) == 3 and int(t.bosses_beaten) == 3 and int(t.commanders.magra.won) == 2, "the normal runs' numbers are as they were")
	ok(int(t.endless.magra.floor) == 26 and int(t.endless.magra.won) == 1 and int(t.endless.magra.runs) == 1, "its best")
	var early := far("magra", 1, 2, 1, 9)
	c.start_run(early); c.snapshot(c.store.active, early)
	c.start_run(Run.newRun(10, 0, "magra"))
	t = c.store.totals
	ok(c.store.runs[0].result == "abandoned" and int(t.runs_abandoned) == 0 and int(t.win_streak) == 2 and int(t.endless.magra.floor) == 26 and int(t.endless.magra.runs) == 2, "one given up breaks no streak")
	var f := Files.new()
	ok(at(Progress.new(), f, c.store).best.magra == {"floor": 26, "won": 1, "seed": 3}, "a lost progress file gets its best back from here")
	f.free()
	play.call(Run.newRun(11, 0, "magra"), "lost")
	ok(int(c.store.totals.win_streak) == 0 and int(c.store.totals.runs_lost) == 1, "a normal loss still counts")
	return true
