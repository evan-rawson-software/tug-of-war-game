# A won run goes on in Endless (Evan, 2026-12-31: "Once a run is won, allow them to continue the run in endless mode"; Run.goOn): it is then
# the Endless run it would have been, with all you have, on every difficulty tier; its win counts once and for good; it can be saved
# while the choice is open and after it; and a team goes on once everyone still here wants to.
extends "res://godot/tests/test.gd"

const Coop := preload("res://godot/run/coop.gd")
const Saves := preload("res://godot/net/coop_saves.gd")
const Chronicle := preload("res://godot/ui/core/chronicle.gd")
const Progress := preload("res://godot/ui/core/progress.gd")
const RunBot := preload("res://godot/bots/run_bot.gd")
const RT := preload("res://godot/tests/scripted.gd")
const Files := preload("res://godot/tests/endless_progress_test.gd").Files

func run() -> bool:
	return _same() and _keeps() and _tiers() and _not_open() and _counted_once() and _forgotten() and _saves() and _whole() and _team() and _team_saves()

func one(r: Dictionary, type: String) -> Dictionary:
	for row in r.map.floors:
		for n in row: if n.type == type: return n
	return {}

# a run at its last boss, with something in every pocket
func at_boss(s: int, tier := 0, leader = null, endless := false) -> Dictionary:
	var r := Run.newRun(s, tier, leader, endless)
	for id in ["h_fire", "h_earth", "o_fire", "e_storm"]: Run.addToPool(r, id)
	r.relics = ["r_humans", "r_lone"]; r.slots = 1; r.crowns = 140.0
	r.shop = null; r.offer = null; r.lives = 2; r.battles = {"won": 7, "lost": 1}
	r.visited = r.map.floors.map(func(row): return row[0].id); r.at = r.visited[-1]
	r.phase = "loadout"
	return r
func won(s: int, tier := 0, leader = null) -> Dictionary:
	var r := at_boss(s, tier, leader)
	Run.battleSetup(r, r.pool.map(func(e): return e.key))
	Run.finishBattle(r, true)
	return r
# the last boss's rewards, all but the building
func take(r: Dictionary) -> void:
	if r.offer.get("boons") != null: Run.pick(r, "boon", 0)
	if r.offer.get("relics") != null: Run.pick(r, "relic", 0)
	Run.skip(r)

# without a tier it is, to the last number, the run that began in Endless and came this far the same way
func _same() -> bool:
	for s in 12:
		var lead = [null, "magra", "odrane", "pell"][s % 4]
		var a := won(s, 0, lead)
		var b := at_boss(s, 0, lead, true)
		Run.battleSetup(b, b.pool.map(func(e): return e.key))
		Run.finishBattle(b, true)
		ok(Run.canGoOn(a) and Run.goOn(a), "it goes on")
		for step in 2:
			var x := a.duplicate(); var y := b.duplicate()
			for k in ["log", "won"]: x.erase(k); y.erase(k)
			ok(RT.canon(x) == RT.canon(y), "run %d, step %d: the same as an Endless run" % [s, step])
			if step == 0: take(a); take(b)
		ok(Run.loopOf(a) == 2 and Run.floorsReached(a) == a.climbed and a.phase == "map", "on its second map")
	return true

func _keeps() -> bool:
	var r := won(5, 0, "odrane")
	var was: Dictionary = r.duplicate(true)
	ok(was.result == "won" and was.phase == "over" and was.crowns == 140.0, "the win itself gives nothing more than it did")
	Run.goOn(r)
	ok(r.pool == was.pool and r.relics == was.relics and r.slots == was.slots and r.lives == 2 and r.commander == "odrane" and r.battles == was.battles and r.seed == was.seed, "the deck, relics, lives and commander stay, and no battle counts twice")
	ok(r.phase == "reward" and r.offer.kind == "boss" and r.offer.boons.size() == 3 and r.offer.relics.size() == 3 and not r.offer.buildings.is_empty(), "the last boss's prize is next")
	ok(r.crowns == was.crowns + float(Run.CFG().winCrowns) + float(GD.RUN.ENDLESS.bossCrowns), "with his crowns")
	ok(r.won and r.result == null and int(r.stats.bosses) == 1, "it stays a won run, with one boss beaten")
	ok(not Run.goOn(r), "once")
	return true

# the tier it was won on stays, its rules and its stronger enemies too, and each loop adds one it doesn't have yet
func _tiers() -> bool:
	var all: Array = Run.TIERS().map(func(t): return t.id)
	for tier in all.size() + 1:
		var r := won(7 + tier, tier, "magra")
		Run.goOn(r)
		ok(Run.tierRules(r).map(func(t): return t.id) == all.slice(0, tier) and Run.loopRule(r) == null, "tier %d: its rules at first" % tier)
		take(r)
		var had := all.slice(0, tier)
		var more: Array = GD.RUN.ENDLESS.rules.filter(func(id): return not id in had)
		for loop in range(2, 9):
			var ids := Run.tierRules(r).map(func(t): return t.id)
			ok(ids == had + more.slice(0, loop - 1), "tier %d, loop %d: %s" % [tier, loop, ids])
			var new = Run.loopRule(r)
			ok(new == null if loop - 2 >= more.size() else new.id == more[loop - 2], "and the loop's banner says the new one")
			for type in ["battle", "midboss", "boss"]:
				var n := one(r, type)
				var t := Run.tierFoe(r, n)
				ok(t.is_empty() == (tier == 0 or type == "boss"), "tier %d, %s: stronger enemies but for the last boss" % [tier, type])
				if type == "midboss" and tier: ok(near(t.dmg, tier * float(Run.CFG().tierFoe.dmg)), "as strong as the tier says")
				r.at = n.id; r.phase = "loadout"
				var b: Dictionary = Run.battleSetup(r, r.pool.map(func(e): return e.key))
				ok(b != null and near(b.opts.enemy.grow, Run.growth(r, int(n.floor))) and b.opts.enemy.has("up") == not t.is_empty(), "both count in the battle")
			r.inBattle = null; r.at = null; r.phase = "map"
			Run.nextLoop(r)
	return true

func _not_open() -> bool:
	var lost := at_boss(3)
	Run.finishBattle(lost, false)
	ok(not Run.canGoOn(lost) and not Run.goOn(lost) and lost.phase == "over" and lost.result == "lost", "a lost run is over")
	var r := won(3)
	Run.goOn(r); take(r)
	r.lives = 1
	r.at = one(r, "battle").id; r.visited = [r.at]; r.phase = "loadout"
	ok(Run.finishBattle(r, false) and r.phase == "over" and r.result == "lost" and not Run.canGoOn(r), "and so is this one in the end")
	ok(r.won and Run.floorsReached(r) == 14, "won all the same, on floor 14")
	ok(not Run.canGoOn(Run.newRun(1)) and not Run.canGoOn(Run.newRun(1, 0, null, true)), "nor one under way")
	return true

# Run history and what a win opens: counted as the boss falls, and the rest when it ends
func _counted_once() -> bool:
	var c := Chronicle.new()
	c.path = "user://go_on_test/chronicle.json"
	for how in ["lost", "given up", "closed"]:
		c.clear_all()
		var f := Files.new()
		var p := Progress.new()
		p.load_from(f, {})
		p.by.magra.open = 1
		var r := at_boss(11, 1, "magra")
		r.stats.crownsEarned = 300.0
		c.start_run(r)
		c.add_time(r.seed, 600)
		Run.finishBattle(r, true)
		c.record_battle(r, Run.node(r, r.at), true, "", [])
		c.end_run(r)
		ok(p.beat(r) == 2, "the next tier opens")
		var was: Dictionary = c.store.totals.duplicate(true)
		ok(int(was.runs_won) == 1 and int(was.bosses_beaten) == 1 and int(was.crowns_earned) == 300 and int(was.relics_found) == 2 and int(was.play_seconds) == 600, "the win is counted: %s" % was)
		c.end_run(r)   # the end screen once more, as after Continue on the title
		ok(p.beat(r) == 0 and c.store.totals == was and c.store.runs.size() == 1, "once")
		if how == "closed": c.load_store(); r = saved(r)
		Run.goOn(r); c.go_on(r)
		ok(JSON.parse_string(JSON.stringify(c.store.totals)) == JSON.parse_string(JSON.stringify(was)) and c.store.runs.is_empty() and c.store.active.result == "in_progress" and c.store.active.endless, "going on counts nothing, and it is the same run in the list")
		ok(int(c.store.active.floor_reached) == 13 and int(c.store.active.battles_won) == 1, "with what it had")
		p.reached(r)
		ok(p.best_floor("magra") == 13, "it is up for the best floor")
		c.add_time(r.seed, 60)
		take(r)   # one relic more, and the boss's crowns
		for type in ["battle", "boss"]:
			var n := one(r, type)
			r.at = n.id; r.visited = r.map.floors.slice(0, int(n.floor) + 1).map(func(row): return row[0].id); r.phase = "loadout"
			if type == "boss" and how == "lost": r.lives = 1
			var wins: bool = type == "boss" and how != "lost"
			Run.finishBattle(r, wins)
			c.record_battle(r, n, wins, "", [])
			if r.phase == "reward": take(r) if r.offer.get("boons") != null else Run.skip(r)
		p.reached(r)
		if how == "lost": c.end_run(r); c.end_run(r)
		else:
			if how == "closed": c.save(); c.load_store()
			c.start_run(Run.newRun(99, 0, "magra"))   # another run begins
		var t: Dictionary = c.store.totals
		var rec: Dictionary = c.store.runs[0]
		ok(c.store.runs.size() == 1 and rec.result == "won" and rec.end_reason == ("no_lives" if how == "lost" else "new_run") and rec.endless and int(rec.floor_reached) == 26 and not rec.has("counted"), "%s: it stays a won run, with its floor: %s" % [how, [rec.result, rec.end_reason, rec.floor_reached]])
		ok(int(t.runs_won) == 1 and int(t.runs_lost) == 0 and int(t.runs_abandoned) == 0 and int(t.win_streak) == 1 and int(t.flawless_wins) == int(was.flawless_wins) and int(t.commanders.magra.won) == 1 and int(t.fastest_win_seconds) == 600, "%s: one run won, and no streak broken" % how)
		ok(int(t.runs_started) == (1 if how == "lost" else 2) and int(t.bosses_beaten) == (1 if how == "lost" else 2), "%s: runs begun and bosses beaten" % how)
		ok(int(t.crowns_earned) == int(rec.crowns_earned) and int(rec.crowns_earned) > 300 and int(t.relics_found) == rec.relics.size() and rec.relics.size() == 3 and int(t.play_seconds) == 660, "%s: crowns, relics and time once: %s, %s, %s" % [how, [t.crowns_earned, rec.crowns_earned], [t.relics_found, rec.relics.size()], t.play_seconds])
		ok(int(t.endless.magra.floor) == 26 and int(t.endless.magra.runs) == 1 and p.best_floor("magra") == 26, "%s: and it is the best in Endless" % how)
		ok(p.open_for("magra") == 2 and p.last_for("magra") == 2 and p.beat(r) == 0, "%s: the tier it opened stays open" % how)
		f.free()
	return true

# Run history was cleared, or is full of others, while the choice was open
func _forgotten() -> bool:
	var c := Chronicle.new()
	c.path = "user://go_on_test/chronicle.json"
	c.clear_all()
	var r := won(12, 0, "magra")
	r.stats.crownsEarned = 300.0
	Run.goOn(r); c.go_on(r)
	r.phase = "over"; r.result = "lost"
	c.end_run(r)
	var t: Dictionary = c.store.totals
	ok(c.store.runs.size() == 1 and c.store.runs[0].result == "won" and int(t.runs_won) == 0 and int(t.crowns_earned) == 0 and int(t.relics_found) == 0, "what was counted before isn't again")
	c.clear_all()
	return true

func _saves() -> bool:
	for tier in [0, 3]:
		var a := won(21, tier, "ilvane")
		var b := saved(a)
		ok(Run.canGoOn(b), "the choice is still there after loading")
		Run.goOn(a); Run.goOn(b)
		for step in 6:
			b = saved(b)
			ok(JSON.stringify(a) == JSON.stringify(b) or RT.canon(saved(a)) == RT.canon(b), "tier %d, step %d: saved and loaded, the same run" % [tier, step])
			if a.phase == "reward":
				for r in [a, b]:
					if r.offer.get("boons") != null: Run.pick(r, "boon", 1)
					elif r.offer.get("relics") != null: Run.pick(r, "relic", 1)
					else: Run.skip(r)
			else:
				for r in [a, b]: Run.travel(r, Run.reachable(r)[0]); if r.phase == "loadout": Run.battleSetup(r, r.pool.map(func(e): return e.key)); Run.finishBattle(r, true)
		ok(Run.loopOf(b) == 2 and Run.tierOf(b) == tier and b.won, "on its second map")
	# a won run from a version whose map had 17 stops, or a branching one
	Run.CFG().branching = true
	var r := won(4)
	Run.CFG().branching = false
	ok(Run.goOn(r), "from a branching map too")
	take(r)
	ok(Run.onePath(r) and Run.floorsReached(r) == r.climbed, "onto a path")
	return true

# whole runs with the test player, won and then played to their end
func _whole() -> bool:
	var far := 0
	for s in range(1, 30):
		var x := RunBot.new({"go_on": true, "commander": "odrane", "relics": ["r_humans", "r_lone", "r_pennant", "r_skyhook"], "tower": 1.0, "tower_from": 2})
		var rec := x.play(s)
		ok(x.run.phase == "over" and x.run.result == "lost", "every run ends")
		if not rec.get("won", false): continue
		far += 1
		ok(rec.reached > 13 and rec.bosses >= 1, "run %d went on to floor %d" % [s, rec.reached])
		if far == 2: break
	ok(far == 2, "two of them were won")
	return true

# ---- a team ----
func team_won(n: int, s := 31) -> Dictionary:
	var c := Coop.newCoop(s, ["Evan", "Sam", "Ana", "Lee"].slice(0, n), range(n).map(func(p): return Run.COMMANDERS()[p].id))
	for r in c.runs:
		for id in ["h_fire", "o_earth", "e_storm"]: Run.addToPool(r, id)
		r.phase = "map"; r.shop = null
	c.visited = c.map.floors.map(func(row): return row[0].id); c.at = c.visited[-1]
	c.lives = 2; c.battle = 7; c.battles = {"won": 6, "lost": 1}; c.phase = "battle"
	Coop.link(c)
	Coop.finishBattle(c, true)
	return c

func _team() -> bool:
	for n in [2, 3, 4]:
		var c := team_won(n)
		ok(c.phase == "over" and c.result == "won" and Coop.canGoOn(c) and c.more.count(true) == 0, "%d players: won, and nobody has said anything" % n)
		ok(Coop.view(c, 1).coop.more == c.more and Run.canGoOn(Coop.view(c, 1)), "everyone sees that")
		for bad in [[], [1], ["true"], [null], [{}]]: ok(not Coop.act(c, 0, "goOn", bad), "nonsense: %s" % [bad])
		ok(not Coop.act(c, 9, "goOn", [true]) and not Coop.act(c, 0, "vote", [0]) and not Coop.act(c, 0, "goOn", [false]), "nor anything else")
		for p in n - 1: ok(Coop.act(c, p, "goOn", [true]) and c.phase == "over" and c.more[p], "%d of %d want to" % [p + 1, n])
		ok(Coop.act(c, 0, "goOn", [false]) and Coop.act(c, n - 1, "goOn", [true]) and c.phase == "over", "one takes it back")
		ok(Coop.act(c, 0, "goOn", [true]) and c.phase == "prep" and c.result == null and Run.endless(c) and c.won, "everyone wants to: it goes on")
		ok(not c.has("more") and c.lives == 2 and c.battles == {"won": 7, "lost": 1} and c.runs.all(func(r): return r.phase == "reward" and r.offer.boons.size() == 3 and r.lives == 2 and r.won), "each with their own prize, and the same lives: %s" % [[c.has("more"), c.lives, c.battles, c.runs.map(func(r): return [r.phase, r.offer.boons, r.lives, r.get("won")])]])
		ok(not Coop.act(c, 0, "goOn", [true]), "once")
		for p in n:
			Coop.act(c, p, "pick", ["boon", 0]); Coop.act(c, p, "pick", ["relic", 0]); Coop.act(c, p, "skip")
		ok(c.phase == "vote" and Run.loopOf(c) == 2 and c.runs.all(func(r): return is_same(r.map, c.map) and Run.loopOf(r) == 2) and Run.floorsReached(c) == 13, "then the team's next map")
		var e := Coop.newCoop(31, c.names, range(n).map(func(p): return Run.COMMANDERS()[p].id), true)
		e.visited = e.map.floors.map(func(row): return row[0].id); e.at = e.visited[-1]; Coop.link(e)
		Coop.nextLoop(e)
		ok(RT.canon(e.map) == RT.canon(c.map), "the one an Endless run of this team comes to")
	# somebody leaves: the others are asked again, and the game plays for the one who left
	var c := team_won(3)
	Coop.act(c, 0, "goOn", [true]); Coop.act(c, 1, "goOn", [true])
	ok(Coop.setAway(c, 2, true) and c.phase == "over" and c.more == [false, false, false], "one leaves, and it doesn't just go on without them")
	Coop.act(c, 0, "goOn", [true])
	ok(Coop.act(c, 1, "goOn", [true]) and c.phase == "prep" and c.runs[2].phase == "map", "the others can, and the game picks for the one who left")
	c = team_won(2)
	Coop.setAway(c, 1, true)
	ok(Coop.act(c, 0, "goOn", [true]) and c.phase == "prep", "alone as well")
	c = team_won(2)
	c.lives = 1; c.phase = "battle"; c.result = null
	for r in c.runs: r.phase = "loadout"; r.result = null
	Coop.finishBattle(c, false)
	ok(c.result == "lost" and not Coop.canGoOn(c) and not Coop.act(c, 0, "goOn", [true]), "not after a loss")
	return true

func _team_saves() -> bool:
	var dir := "user://go_on_test/coop"
	DirAccess.make_dir_recursive_absolute(dir)
	var saves := Saves.new(dir)
	var people := range(2).map(func(i): return {"name": ["Evan", "Sam"][i], "steam": 0, "key": "key%d" % i})
	var c := team_won(2)
	Coop.act(c, 1, "goOn", [true])
	ok(saves.write("w", c, people, "enet", false, "x") and FileAccess.get_file_as_string(dir + "/w.json").contains("\"format\":4"), "a won run is kept, in a file older versions leave alone")
	var h: Dictionary = saves.list()[0].head
	ok(h.won and not h.endless and not h.fight and h.floor == 13 and h.floors == 13, "the list says it is won: %s" % h)
	var back: Dictionary = saves.open("w")
	ok(back.why == Saves.OK and Coop.canGoOn(back.coop) and back.coop.more == [false, false], "it opens on the same choice, and everyone is asked")
	for p in 2: Coop.act(back.coop, p, "goOn", [true])
	Coop.act(c, 0, "goOn", [true])
	ok(back.coop.phase == "prep" and RT.canon(Coop.toSave(back.coop)) == RT.canon(Coop.toSave(c)), "and goes on the same")
	saves.write("w", c, people, "enet", false, "x")
	back = saves.open("w")
	ok(back.head.endless and not back.head.won and back.coop.won and back.coop.phase == "prep" and FileAccess.get_file_as_string(dir + "/w.json").contains("\"format\":3"), "from then on it is an Endless run like any other")
	var lost := team_won(2)
	lost.result = "lost"
	for r in lost.runs: r.result = "lost"
	saves.write("w", lost, people, "enet", false, "x")
	ok(saves.open("w").why == Saves.OLDER, "a lost one isn't played on")
	saves.remove("w")
	return true
