# Co-op, 2 to 4 players: whole runs through coop.gd (the team stays together: one map stop, shared lives and tower, every player's own
# pool, votes and ready-ups) and battles on one lane, with one tower against one enemy base each.
# Then the size of the team's lane and the life of its tower, and a room that turns another version of the game away.
# Then the roll for the next stop. Arguments: first seed, runs with real battles, runs with coin-flip battles, separate battles;
# each for every team size. Or one word: votes (only the roll) or runs (all but the roll), to run them side by side (all.gd).
extends "res://godot/tests/test.gd"

const Coop := preload("res://godot/run/coop.gd")
const Value := preload("res://godot/bots/value_bot.gd")
const RunBot := preload("res://godot/bots/run_bot.gd")
const Ctl := preload("res://godot/battle_ui/battle_controller.gd")
const Room := preload("res://godot/net/net_room.gd")
const Tower := preload("res://godot/battle/battle_tower.gd")
const Session := preload("res://godot/net/coop_session.gd")
const StopCard := preload("res://godot/ui/core/stop_card.gd")

var counts := {"mid-run boss fights": 0, "upgrades": 0, "dares": 0, "new elements": 0, "shared events": 0, "sundered fields": 0}

func run() -> bool:
	var part := str(args[0]) if args.size() and str(args[0]) in ["votes", "runs"] else ""
	if part != "": args = args.slice(1)
	if part != "runs": _votes()
	Run.CFG().branching = false
	if part == "votes": return true
	var arg := func(i, def): return int(args[i]) if args.size() > i else def
	var first: int = arg.call(0, 1)
	var quick: int = arg.call(2, 6)
	for n in [2, 3, 4]:
		var won := 0
		if n < 4 or args.size() > 1:   # four play real battles in coop_net_test.gd
			for s in arg.call(1, 1): won += int(_play(n, first + s, false))
		for s in quick: won += int(_play(n, 1000 + first + s, true))
		print("%d players: %d runs won" % [n, won])
		for s in arg.call(3, 1): _battle(n, first + s)
	print("reached: ", counts)
	if quick >= 6:
		for k in counts: ok(counts[k] > 0, "never reached: " + k)
	for s in 2: _stand_in(first + s)
	_stand_in_tower()
	_events()
	_sizes()
	await process_frame   # nodes come into the tree now
	_versions()
	return true

# ---- the vote for the next stop: a roll weighted by the votes ----
const ROLLS := 1200
func _votes() -> void:
	Run.CFG().branching = true   # on a single path there is nothing to vote on
	# over many runs, each stop comes up as often as it has votes, on every floor, whoever cast them
	for votes in [[1, 2], [2, 1], [1, 2, 2], [2, 1, 2], [1, 2, 3], [1, 1, 2, 2], [1, 2, 2, 2], [1, 2, 3, 3], [4, 3, 2, 1], [1, null, 2, 2], [2, 2], [3, 3, 3, 3]]:
		var cast: Array = votes.filter(func(v): return v != null)
		for floor_ in [0, 7]:
			var got := {}
			var of := {}
			for s in ROLLS:
				var r = Coop.roll({"n": votes.size(), "seed": s * 7919 + 3, "votes": votes, "visited": range(floor_)})
				got[r.to] = got.get(r.to, 0) + 1
				of[r.by] = of.get(r.by, 0) + 1
				if votes[r.by] != r.to: ok(false, "the drawn vote isn't for the stop the team goes to")
			for id in range(1, 5):
				var p: float = cast.count(id) / float(cast.size())
				ok(absf(got.get(id, 0) / float(ROLLS) - p) <= 4.5 * sqrt(p * (1 - p) / float(ROLLS)), "votes %s: stop %d came up %.1f%% of the time, not %.1f%%" % [votes, id, got.get(id, 0) * 100.0 / ROLLS, p * 100])
			for k in votes.size(): ok(absf(of.get(k, 0) / float(ROLLS) - (0.0 if votes[k] == null else 1.0 / cast.size())) < 0.065, "votes %s: player %d's was drawn %d times" % [votes, k, of.get(k, 0)])
	ok(Coop.roll({"n": 2, "seed": 1, "votes": [null, null], "visited": []}) == null, "no votes, no roll")
	# floor after floor of one run the rolls go both ways, and the same run rolls the same again
	var rolls := range(200).map(func(f): return Coop.roll({"n": 2, "seed": 5, "votes": [1, 2], "visited": range(f)}).to)
	ok(rolls.count(1) > 70 and rolls.count(2) > 70, "one run's rolls lean to one player: %d of 200" % rolls.count(1))
	ok(rolls == range(200).map(func(f): return Coop.roll({"n": 2, "seed": 5, "votes": [1, 2], "visited": range(f)}).to), "the same run rolls the same")
	# in the run itself
	var host_won := 0
	for s in 60:
		for n in [2, 3, 4]:
			var c := _at_vote(s, n)
			var to: Array = Coop.reachable(c)
			for p in n - 1:
				ok(Coop.act(c, p, "vote", [to[mini(p, 1)]]) and c.phase == "vote" and c.at == null, "the team waits for the last vote")
			ok(Coop.act(c, n - 1, "vote", [to[1]]), "the last vote counts")
			ok(c.phase != "vote" and c.roll.step == 1 and c.roll.votes == range(n).map(func(p): return to[mini(p, 1)]) and c.at == c.roll.to and c.roll.votes[c.roll.by] == c.at, "%d players go where the roll says" % n)
			ok(range(n).all(func(p): return Coop.view(c, p).coop.roll == c.roll and Coop.view(c, p).at == c.at), "every player sees the same roll")
			ok(c.votes.all(func(v): return v == null), "and the votes are open again")
			if n == 2: host_won += int(c.at == to[0])
	ok(host_won > 15 and host_won < 45, "the host won %d of 60 split votes of two" % host_won)
	for n in [2, 3, 4]:
		var c := _at_vote(3, n)
		var to: Array = Coop.reachable(c)
		# changed and taken back: only what stands when the last vote is in counts
		Coop.act(c, 0, "vote", [to[0]]); Coop.act(c, 0, "vote", [to[1]])
		ok(c.votes[0] == to[1], "a vote can be changed")
		ok(Coop.act(c, 0, "unvote") and c.votes[0] == null, "and taken back")
		for p in range(1, n): Coop.act(c, p, "vote", [to[1]])
		ok(c.phase == "vote", "nobody goes while a vote is out")
		Coop.act(c, 0, "vote", [to[1]])
		ok(c.at == to[1] and c.roll.votes.all(func(v): return v == to[1]), "a team that agrees goes there")
		# a player who left has no vote, not even the one they had cast
		for early in [false, true]:
			var seen := {}
			for s in 40:
				c = _at_vote(s, n)
				if early: Coop.setAway(c, n - 1, true)
				else: Coop.act(c, n - 1, "vote", [to[0]])
				if not early: Coop.setAway(c, n - 1, true)
				ok(c.phase == "vote" and c.votes[n - 1] == null, "the one who left votes no more")
				for p in n - 1: Coop.act(c, p, "vote", [to[1]])
				ok(c.at == to[1] and c.roll.votes[n - 1] == null, "%d players, one gone: the others' stop" % n)
		# leaving as the last one to vote sends the others on
		c = _at_vote(4, n)
		for p in n - 1: Coop.act(c, p, "vote", [to[1]])
		ok(c.phase == "vote" and Coop.setAway(c, n - 1, true) and c.at == to[1], "the team goes on without the vote of the one who left")

# a team on the map, past its starting shops
func _at_vote(s: int, n: int) -> Dictionary:
	var c := Coop.newCoop(s, ["A", "B", "C", "D"].slice(0, n))
	for r in c.runs:
		Run.addToPool(r, "h_fire")
		Run.leave(r)
	Coop.sync(c)
	ok(c.phase == "vote" and (Run.onePath(c.runs[0]) or Coop.reachable(c).size() > 1), "the team can vote")
	return c

# ---- one whole run; true when it was won ----
func _play(n: int, s: int, quick: bool) -> bool:
	var g := Value.Rand.new(s * 7 + n)
	# every player a commander, two of them now and then the same; none in every fifth run
	var leads := range(n).map(func(p): return null if s % 5 == 0 else Run.COMMANDERS()[(s + p * (s % 3)) % 4].id)
	var coop := Coop.newCoop(s * 1000 + n, ["Evan", "Sam", "Ana", "Lee"].slice(0, n), leads)
	ok(range(n).all(func(p): return coop.runs[p].get("commander") == leads[p] and coop.runs[p].crowns == (int(Run.CFG().startCrowns) if leads[p] == null else int(GD.commander(leads[p]).crowns))), "each player leads with their own commander")
	ok(Coop.view(coop, 1).coop.leaders == leads, "and everyone sees who leads")
	if s % 2 == 0: Coop.setAway(coop, n - 1, true)   # one player leaves at the start: the team still finishes
	var steps := 0
	var at = null
	while coop.phase != "over":
		steps += 1
		var phases := str(coop.phase, " ", coop.runs.map(func(x): return x.phase))
		if steps == 20000:
			ok(false, "co-op run %d is stuck in %s" % [s, phases])
			return false
		if coop.phase == "battle":
			_run_battle(coop, n, g, quick)
			continue
		var moved := false
		for p in n:
			if not coop.away[p] and _step(coop, p, g): moved = true
		if not moved:
			ok(false, "nobody can move in " + phases)
			return false
		if at != coop.at and Run.node(coop.runs[0], coop.at).type == "event":
			at = coop.at
			_same_event(coop)
			counts["shared events"] += 1
		# everyone is on the same stop, with the same lives and tower, and each has a pool of their own
		for x in coop.runs:
			ok(is_same(x.map, coop.map) and is_same(x.tower, coop.tower) and x.at == coop.at and x.lives == coop.lives, "shared state split in " + phases)
			ok(x.pool.size() > 0 or x.phase == "start-shop", "an empty pool in " + phases)
	ok(coop.runs.all(func(x): return x.phase == "over"), "a player is not at the end")
	var v = JSON.parse_string(JSON.stringify(Coop.view(coop, n - 1)))
	ok(v != null and v.get("coop") != null and v.coop.n == n, "a player's view can be sent")
	return coop.result == "won"

# the battle of a run, really fought or (quick) by a coin flip, so that later floors get played too
func _run_battle(coop: Dictionary, n: int, g: Value.Rand, quick: bool) -> void:
	var s = Coop.battleSetup(coop)
	ok(s != null and s.opts.coop.size() == n - 1, "a battle has one enemy base per player")
	ok(s.enemy.get("mirror", false) or is_equal_approx(s.opts.enemy.units, Run.node(coop.runs[0], coop.at).enemy.adv.units), "a team's enemies don't get the share that solo's do")
	counts["sundered fields"] += int(s.opts.get("sunder", false))
	var node: Dictionary = Run.node(coop.runs[0], coop.at)
	if node.type == "midboss":
		counts["mid-run boss fights"] += 1
		ok(([s.opts.enemy] + s.opts.coop.map(func(x): return x.foe)).all(func(e): return e.get("rules", {}).has(node.enemy.rule)), "the mid-run boss's rule is on every base")
	for q in n:
		var es: Array = coop.ready[q].map(func(k): return Run.entry(coop.runs[q], k))
		var dared = Run.dareAt(coop.runs[q], node)
		if dared != null and dared.id == "oath": es = es.filter(func(e): return coop.runs[q].dare.keys.has(e.key))
		var ids := Run.battleDefs(es).map(func(d): return d.id)
		var head: Dictionary = s.opts.coop[q - 1].player.head if q else s.opts.player.head
		for i in es.size():
			ok(ids[i] in (s.opts.coop[q - 1].ids if q else s.playerIds) and not head.has(ids[i]), "a co-op building comes with its own roll, at level 1")
	ok(Run.dareAt(coop.runs[0], node) != null or is_equal_approx(StopCard.tower_life(node), Sim.newBattle(s.playerIds, s.enemy, s.opts).sides[1].towerHp), "the map says how much health the team's enemy tower has")
	var won := g.next() < 0.85
	var st = null
	if not quick:
		st = Sim.newBattle(s.playerIds, s.enemy, s.opts)
		_fight(st, n, g)
		won = st.winner == 0
	var lives: int = coop.lives
	Coop.finishBattle(coop, won)
	if coop.phase != "over": ok(coop.lives == (lives if won else lives - 1), "a lost battle takes one shared life")   # a lost boss ends the run without taking one

# one player's next choice, at random; true when it changed something
var stop_done := Callable()   # coop_save_test.gd: where the run is saved
func _step(coop: Dictionary, p: int, g: Value.Rand) -> bool:
	var act := func(what, a = []): return Coop.act(coop, p, what, a, stop_done)
	var r: Dictionary = coop.runs[p]
	if coop.phase == "prep":
		match r.phase:
			"start-shop":   # each player's own starting shop
				if g.next() < 0.15 and act.call("shopReroll"): return true
				var can := range(r.shop.items.size()).filter(func(i): return Run.buyBlock(r, i) == "")
				if can.is_empty(): return act.call("leave")
				var was: Array = coop.runs.map(func(x): return x.crowns)
				var done: bool = act.call("shopBuy", [can[g.pick(can.size())]])
				ok(range(coop.n).all(func(q): return coop.runs[q].crowns < was[q] if q == p else coop.away[q] or coop.runs[q].crowns == was[q]), "each player spends their own crowns")
				return done
			"reward":
				var o: Dictionary = r.offer
				if o.get("relics") != null and o.relics.size(): return act.call("pick", ["relic", g.pick(o.relics.size())])
				if o.get("prize") != null: return act.call("pick", ["prize", g.pick(o.prize.size())]) or act.call("pick", ["prize", -1])
				if g.next() < 0.1 and o.canSkip: return act.call("skip")
				var i := g.pick(o.buildings.size())
				if act.call("pick", ["building", i]): return true
				ok(Run.deckFull(r), "a building refused with a place for it")
				return g.next() < 0.5 and act.call("pick", ["building", i, r.pool[g.pick(r.pool.size())].key]) or act.call("skip")   # the deck is full: sell one for it, or skip
			"shop":
				if g.next() < 0.3: act.call("shopReroll")
				for i in r.shop.items.size():
					if r.shop.items[i].kind == "retune":   # Ilvane's
						for e in r.pool:
							if Run.canRetune(r, i, e.key, "Earth"): counts["new elements"] += int(act.call("shopRetune", [i, e.key, "Earth"]))
						ok(not act.call("shopRetune", [i, 3, "Earth"]) and not act.call("shopRetune", ["x"]) and not act.call("shopRetune", [i, r.pool[0].key, "Humans"]), "a malformed change is refused")
					if g.next() < 0.3: act.call("shopBuy", [i])
				return act.call("leave")
			"event":
				var ev: Dictionary = r.event
				if Coop._pact(r):
					if ev.get("yes", false): return false
					return act.call("leave") if g.next() < 0.1 else act.call("eventChoose", [{"key": "yes"}])
				if ev.kind == "bargain":
					ok(ev.id in ["oath", "duel"], "no dare changes the team's battle")
					counts.dares += 1
					return act.call("eventChoose", [{"key": "yes", "keys": RunBot.any_three(r, g)}])
				if ev.kind == "star":
					counts["stars"] = counts.get("stars", 0) + 1
					ok(not act.call("eventChoose", [{"key": 3}]) and not act.call("eventChoose", [{"tag": "Aether"}]), "a malformed choice is refused")
					return act.call("eventChoose", [{"key": ev.keys[g.pick(ev.keys.size())]}]) if g.next() < 0.7 else act.call("leave")
				if ev.kind == "vat":
					if ev.has("got"): return act.call("leave")
					counts["vats"] = counts.get("vats", 0) + 1
					ok(not act.call("eventChoose", [{"key": "yes", "keys": [3, 4]}]) and not act.call("eventChoose", [{"key": "yes"}]) and not act.call("eventChoose", [{"key": ev.keys[0], "keys": ev.keys.slice(0, 2)}]), "a malformed choice is refused")
					return act.call("eventChoose", [{"key": "yes", "keys": RunBot.any_two(r, g)}]) if g.next() < 0.7 else act.call("leave")
				if ev.kind == "upgrade" and ev.keys.size(): return act.call("eventChoose", [{"key": ev.keys[0]}])
				var e: Dictionary = r.pool.filter(func(x): return x.id != "c_spire" or r.pool.size() == 1)[0]
				return act.call("eventChoose", [{"key": e.key, "tag": ev.tags.filter(func(t): return t != e.faction and t != e.element)[0]}])
			"upgrade":
				var ups := Run.upgradable(r)
				if ups.is_empty(): return act.call("leave")
				counts["upgrades"] += 1
				var shown: Dictionary = Run.upgraded(Coop.view(coop, p), Run.entry(r, ups[0]))
				ok(act.call("upgradeNode", [ups[0]]) and Run.entry(coop.runs[p], ups[0]) == shown, "each player's own upgrades, as their own screen showed them")
				return true
	if coop.phase in ["prep", "vote"] and r.phase == "map" and coop.votes[p] == null:
		var to := Coop.reachable(coop)
		return act.call("vote", [to[g.pick(to.size())]])
	if coop.phase == "loadout" and coop.ready[p] == null:
		return act.call("ready", [Sim.ssort(r.pool, func(_a, _b): return g.next() - 0.5).map(func(e): return e.key).slice(0, 6)])
	return false

# ---- the same event for the whole team, whatever each deck can take ----
func _same_event(coop: Dictionary) -> Dictionary:
	var here := range(coop.n).filter(func(p): return not coop.away[p])
	var first: Dictionary = coop.runs[0].event
	for p in here:
		var r: Dictionary = coop.runs[p]
		var ev: Dictionary = r.event
		ok(r.phase == "event" and [ev.kind, ev.title, ev.get("id")] == [first.kind, first.title, first.get("id")], "player %d got %s, the host %s" % [p + 1, ev, first])
		match ev.kind:
			"upgrade": ok(ev.keys.size() > 0 and ev.keys == Run.upgradable(r), "an upgrade for each one's own deck")
			"retag": ok(ev.keys == r.pool.map(func(e): return e.key), "a new faction or element for each one's own deck")
			"bargain": ok(r.eventsMet.count(ev.id) == 1 and (ev.id != "oath" or Run.oathCan(r).size() > int(Run.CFG().oathKeep)), "a dare each deck can take")
			"star": ok(r.eventsMet.count("star") == 1 and ev.keys.size() > 0 and ev.keys == Run.starCan(r).map(func(e): return e.key), "the Hollow Star for each one's own deck")
			"vat": ok(r.eventsMet.count("vat") == 1 and ev.keys.size() >= 2 and ev.keys == Run.vatCan(r).map(func(e): return e.key), "the Alchemist's Vat for each one's own deck")
	return first

# a team of n on its way to an event stop, everyone with a deck that can take anything
func _at_event(n: int, s: int, f := 7) -> Array:
	var coop := Coop.newCoop(s, ["Evan", "Sam", "Ana", "Lee"].slice(0, n))
	for r in coop.runs:
		r.slots = 4
		for id in ["h_fire", "o_earth", "d_frost", "u_storm", "u_shadow"]: Run.addToPool(r, id)
		Run.leave(r)
	var to: Dictionary = coop.map.floors[f][0]
	to.type = "event"; to.enemy = null
	coop.at = coop.map.floors[f - 1].filter(func(x): return x.next.any(func(id): return int(id) == int(to.id)))[0].id
	Coop.link(coop)
	coop.phase = "vote"
	return [coop, to]

func _events() -> void:
	var met := {}
	for n in [2, 3, 4]:
		for s in 140:
			var how: String = ["", "small", "full", "dared", "left", "aether", "traits"][s % 7]
			var x := _at_event(n, 100 * n + s)
			var coop: Dictionary = x[0]
			var odd: Dictionary = coop.runs[1 + s % (n - 1)]
			match how:   # one of the team can't take everything
				"small": odd.pool = odd.pool.slice(0, 2)
				"full", "left": for e in odd.pool: e.roll = [25, 25]
				"dared": odd.dare = {"id": "duel", "stops": [], "keys": []}
				"aether": for e in odd.pool: e.element = GD.AETHER
				"traits": for e in odd.pool.slice(1): e.trait = "thorns"
			if how == "left": odd.crowns = 0   # nor do their crowns hold it back
			if how == "left": coop.away[1 + s % (n - 1)] = true
			var held = x[1].get("dare")
			ok(Coop.travel(coop, x[1].id), "to the event")
			var ev := _same_event(coop)
			var id: String = ev.get("id", ev.kind)
			met.get_or_add(how, {})[id] = true
			if held != null and how in ["", "left"]: ok(id == held, "the dare the map shows")
			if ev.kind == "star": _star(coop, n)
			if ev.kind == "vat": _vat(coop, n)
			if id == "sundered":
				_together(coop, n, s, how)
				continue
			# everyone chooses alone: the first takes it, the others leave
			if ev.kind != "bargain" or n == 2 and how == "left": continue   # nobody else to choose
			ok(Coop.act(coop, 0, "eventChoose", [{"key": "yes", "keys": coop.runs[0].pool.slice(0, 3).map(func(e): return e.key)}]), "the host takes it")
			ok(coop.phase == "prep" and range(1, n).all(func(p): return coop.away[p] or coop.runs[p].phase == "event"), "the others still choose")
			for p in range(1, n): Coop.act(coop, p, "leave")
			ok(coop.phase == "vote" and coop.runs[0].dare.id == id and range(1, n).all(func(p): return coop.runs[p].get("dare") == null or how == "dared"), "only who took it has it")
			if how != "": continue
			for p in n: Coop.act(coop, p, "vote", [coop.runs[0].dare.stops[0]])
			if coop.phase != "loadout": continue   # a stop on the way there
			for p in n: Coop.act(coop, p, "ready", [coop.runs[p].pool.map(func(e): return e.key)])
			var b = Coop.battleSetup(coop)
			ok(b.playerIds.size() == (3 if id == "oath" else 5) and b.opts.coop.all(func(o): return o.ids.size() == 5 and not o.player.has("dare")), "the others fight as always")
			Coop.finishBattle(coop, true)
			ok(coop.runs[0].offer.get("dare") == id and range(1, n).all(func(p): return coop.runs[p].offer.get("dare") == null), "only who took it is paid")
	print("events met: ", met)
	ok(met[""].size() == 7 and met["left"].size() == 7, "every event for a team whose decks can take it, and someone who left holds none back")
	ok(not met["small"].has("oath") and met["small"].has("duel"), "no Oath when one has two buildings")
	ok(not met["full"].has("oath") and not met["full"].has("upgrade") and met["full"].has("retag"), "no upgrade when one has nothing to raise")
	ok(met["small"].has("sundered") and met["full"].has("sundered") and not met["dared"].has("sundered"), "the Sundered Field fits any deck, but not a second dare")
	ok(not met["dared"].has("oath") and not met["dared"].has("duel") and met["dared"].has("star") and met["dared"].has("vat"), "no second dare, but the Hollow Star and the Alchemist's Vat are none")
	ok(not met["aether"].has("vat") and not met["traits"].has("vat") and met["traits"].size() == 6, "no Alchemist's Vat when one has only Aether, or a single building without a trait")
	for how in ["aether"]: ok(not met[how].has("star") and met[how].size() == 5, "no Hollow Star when one has only Aether: %s %s" % [how, met[how].keys()])

# the Hollow Star: the last one there takes it, the others leave; nothing passes between players
func _star(coop: Dictionary, n: int) -> void:
	var here := range(n).filter(func(p): return not coop.away[p])
	var by: int = here[-1]
	var r: Dictionary = coop.runs[by]
	var key: String = r.event.keys[-1]
	var had := range(n).map(func(p): return [coop.runs[p].crowns, JSON.stringify(coop.runs[p].pool)])
	for p in here:
		if p != by: ok(not Coop.act(coop, p, "eventChoose", [{"key": "nobody's"}]) and Coop.act(coop, p, "leave"), "left")
	ok(here.size() == 1 or r.phase == "event", "the last one still chooses")
	ok(Coop.act(coop, by, "eventChoose", [{"key": key}]) and coop.phase == "vote", "taken, and the team goes on")
	for p in n:
		var q: Dictionary = coop.runs[p]
		if p != by: ok([q.crowns, JSON.stringify(q.pool)] == had[p], "player %d keeps their crowns and deck" % [p + 1])
		else: ok(q.crowns == had[p][0] and Run.entry(q, key).element == GD.AETHER and q.pool.filter(func(e): return e.element == GD.AETHER).size() == 1, "one building of the one who took it")

# the Alchemist's Vat: the last one there takes it and sees what came out before the team goes on
func _vat(coop: Dictionary, n: int) -> void:
	var here := range(n).filter(func(p): return not coop.away[p])
	var by: int = here[-1]
	var keys: Array = coop.runs[by].event.keys.slice(-2)
	var had := range(n).map(func(p): return JSON.stringify(coop.runs[p].pool))
	for p in here: if p != by: ok(Coop.act(coop, p, "leave"), "left")
	var shown := keys.map(func(k): return Run.vatted(Coop.view(coop, by), Run.entry(coop.runs[by], k)))
	ok(Coop.act(coop, by, "eventChoose", [{"key": "yes", "keys": keys}]) and coop.phase == "prep" and Coop.view(coop, by).event.got == keys, "taken, and the team waits while they look")
	ok(keys.map(func(k): return Run.entry(coop.runs[by], k)) == shown, "the same traits on every computer")
	ok(Coop.act(coop, by, "leave") and coop.phase == "vote", "and the team goes on")
	for p in n: if p != by: ok(JSON.stringify(coop.runs[p].pool) == had[p], "player %d keeps their deck" % [p + 1])

# the Sundered Field: all of them or nobody
func _together(coop: Dictionary, n: int, s: int, how: String) -> void:
	var here := range(n).filter(func(p): return not coop.away[p])
	ok(not Coop.act(coop, 0, "eventChoose", [{"key": "no"}]) and not Coop.act(coop, 0, "eventChoose", ["yes"]) and not Coop.act(coop, 0, "eventChoose"), "a malformed yes is refused")
	for p in here:
		ok(range(n).all(func(q): return coop.runs[q].get("dare") == null and coop.runs[q].phase == "event"), "it waits for everyone")
		if s % 3 == 0 and p == here.back() and p:   # the last one says no
			ok(Coop.act(coop, p, "leave") and coop.phase == "vote" and range(n).all(func(q): return coop.runs[q].get("dare") == null and coop.runs[q].event == null), "one no is everyone's")
			ok(Coop.view(coop, 0).coop.no.by == p, "and the others are told whose")
			return
		ok(Coop.act(coop, p, "eventChoose", [{"key": "yes"}]), "accepted")
		if p != here.back(): ok(Coop.view(coop, p).coop.done[p] and not Coop.act(coop, p, "eventChoose", [{"key": "yes"}]), "once is enough")
	ok(coop.phase == "vote" and range(n).all(func(q): return coop.runs[q].dare.id == "sundered"), "%s: everyone has it: %s" % [how, coop.phase])
	var to: int = coop.runs[0].dare.stops[0]
	for p in here: Coop.act(coop, p, "vote", [to])
	if coop.phase != "loadout" or coop.at != to: return   # a stop on the way there
	var elite: bool = Run.node(coop.runs[0], to).type == "elite"
	for p in here: Coop.act(coop, p, "ready", [coop.runs[p].pool.map(func(e): return e.key)])
	var b = Coop.battleSetup(coop)
	ok(b.opts.sunder and Sim.newBattle(b.playerIds, b.enemy, b.opts).strips == n, "a strip for each player")
	ok(b.opts.player.dare == "sundered" and b.opts.coop.all(func(o): return o.player.dare == "sundered"), "everyone's battle shows it")
	Coop.finishBattle(coop, s % 2 == 0)
	for p in here:
		var o: Dictionary = coop.runs[p].offer
		ok(coop.runs[p].get("dare") == null, "it is over")
		if s % 2: ok(o.get("relics") == null and o.get("dare") == null, "a loss pays nothing")
		else:
			ok(o.relics.size() == 3 and int(o.get("relicPicks", 1)) == (2 if elite else 1), "a relic for each of them, on top of an elite's")
			ok(Coop.act(coop, p, "pick", ["relic", 0]) and coop.runs[p].relics.size() == 1, "and it can be taken")

# ---- a player who left: their base goes on being built, the same on every copy ----
func _stand_in(s: int) -> void:
	var coop := Coop.newCoop(s * 77, ["Evan", "Sam"], ["magra", Run.COMMANDERS()[s % 4].id])
	for r in coop.runs:
		for id in ["h_fire", "o_earth", "e_light", "d_frost", "u_storm"]: Run.addToPool(r, id)
		Run.leave(r)
	Coop.sync(coop)
	var early: bool = s % 2 == 0   # gone before the battle, or in its third round
	if early: Coop.setAway(coop, 1, true)
	for p in 2: Coop.act(coop, p, "vote", [coop.map.floors[0][0].id])
	for p in 2: Coop.act(coop, p, "ready", [coop.runs[p].pool.map(func(e): return e.key)])
	var setup = Coop.battleSetup(coop)
	var copies := []
	for me in [0, 2]:
		var c := Ctl.new()
		c.me = me
		c.start(setup)
		copies.append([c, Value.Rand.new(s)])
	var st: Dictionary = copies[0][0].st
	var side: Sim.SideState = st.sides[2]
	while st.phase != "over" and st.round < 12:
		var away := [false, early or st.round >= 3]
		var had := side.placed.size()
		for c in copies:
			Value.build(c[0].st, c[1], setup.playerIds)
			c[0].apply_round(away)
			ok(c[0].st.phase == "combat", "the round starts")
			while c[0].st.phase == "combat": Sim.tick(c[0].st, float(GD.CFG.dt))
		ok(Session.battle_hash(st) == Session.battle_hash(copies[1][0].st), "the copies differ after round %d" % st.round)
		if away[1]:
			ok(side.placed.size() > 0, "nobody builds the base of the player who left")
		else: ok(had == 0 and side.placed.is_empty(), "a player who is there builds for themselves")
	ok(side.placed.size() >= 3 and side.placed.any(func(b): return b.level > 1), "it grows (%d buildings)" % side.placed.size())
	ok(side.placed.all(func(b): return b.level < GD.CFG.pathLevel or b.path != null or b.both), "with its paths picked")

# ---- and the tower: what they left unpicked is picked, and a first level bought once its element switches on a bonus of 4 ----
func _stand_in_tower() -> void:
	var fire: Array = GD.BUILDINGS.filter(func(d): return d.element == "Fire" and d.kind == "spawner").map(func(d): return d.id).slice(0, 4)
	for left in [0, 1, 3]:
		var st := Sim.newBattle(["h_fire"], Sim.rollEnemy(1), {"coop": [{"ids": fire, "enemy": Sim.rollEnemy(2)}]})
		var side: Sim.SideState = st.sides[2]
		side.foe = {"opening": []}
		side.gold = 1e6
		for id in fire.slice(0, 3):
			var at = Value.spot(side, GD.DEF[id])
			Sim.place(st, 2, id, at[0], at[1], at[2])
		ok(side.counts.Fire == 3, "three Fire buildings")
		for k in left: Sim.upgradeTower(st, 2)
		EnemyAi.standIn(st, 2)
		ok(side.towerLvl == maxi(1, left) and side.towerEl == "Fire" and side.counts.Fire >= 4, "gone at tower level %d: Fire, for the bonus of 4" % left)
		ok((side.towerFa != "") == (left == 3) and st.sides[0].towerLvl == 0 and st.sides[0].towerEl == "", "and a faction at level 3, all for themselves")
	var st := Sim.newBattle(["h_fire"], Sim.rollEnemy(1), {"coop": [{"ids": ["d_frost", "o_earth"], "enemy": Sim.rollEnemy(2)}]})
	st.sides[2].foe = {"opening": []}
	EnemyAi.standIn(st, 2)
	ok(st.sides[2].towerLvl == 0, "no level that switches on nothing much")

# ---- the lane grows with the team, and each side's one tower starts with a tower's life for every player ----
func _sizes() -> void:
	var base: float = GD.CFG.towerHp
	var solo := Sim.newBattle(["h_fire"], Sim.rollEnemy(1), {"player": {"towerHp": 400}})
	ok(solo.laneHalf == GD.CFG.laneHalf and solo.laneLen == GD.CFG.laneLen and solo.sides[0].towerMaxHp == base + 400 and solo.sides[0].towerBase == base, "solo's lane and tower stay as they are")
	ok(solo.sides[1].edge == 1.0, "solo's enemy is as strong as ever")
	var was: Dictionary = solo
	for n in [2, 3, 4]:
		# a market's life, a commander's and an upgrade's come on top once, not once a player
		var extra := range(1, n).map(func(k): return {"ids": ["o_fire"], "enemy": Sim.rollEnemy(1 + k), "player": {"towerHp": 400, "rules": {"commander": "ilvane"}}, "foe": {"towerHp": 300}})
		var st := Sim.newBattle(["h_fire"], Sim.rollEnemy(1), {"coop": extra, "player": {"towerHp": 400, "rules": {"commander": "ilvane"}}, "enemy": {"towerHp": 300}})
		ok(st.laneHalf > was.laneHalf and st.laneLen > was.laneLen, "%d players: a wider and longer lane than for one less" % n)
		var t: Sim.SideState = st.sides[0]
		ok(t.towerBase == base * n and t.towerHp == base * n + 400 and t.towerMaxHp == t.towerHp, "%d players: the tower begins with %s life" % [n, t.towerHp])
		var e: Sim.SideState = st.sides[1]
		ok(e.towerBase == base * n and e.towerMaxHp == base * n + 300 and e.towerHp == e.towerMaxHp, "%d players: the enemy's tower too, with %s" % [n, e.towerHp])
		ok(Tower.level_of(e) == 0, "%d players: and it looks like the plain one it is" % n)
		var more: float = 1 + float(GD.COOP_CFG.foeStats[n - 1])
		ok(range(st.sides.size()).all(func(i): return st.sides[i].edge == (more if i % 2 else 1.0)), "%d players: only the enemy's units are %s times as strong" % [n, more])
		var last := Sim.newBattle(["h_fire"], Sim.rollEnemy(1), {"coop": extra, "enemy": {"rules": {"warlord": true}}})
		ok(range(last.sides.size()).all(func(i): return is_equal_approx(last.sides[i].edge, 1.0 + (GD.COOP_CFG.bossStats[n - 1] if i % 2 else 0.0))), "%d players: the last boss has his own share" % n)
		var later := Sim.newBattle(["h_fire"], Sim.rollEnemy(1), {"coop": extra, "late": true})
		ok(range(later.sides.size()).all(func(i): return is_equal_approx(later.sides[i].edge, 1.0 + (GD.COOP_CFG.foeLate[n - 1] if i % 2 else 0.0))), "%d players: the enemy's units are %s stronger after the mid-run boss" % [n, GD.COOP_CFG.foeLate[n - 1]])
		_big_rounds(n, extra)
		var other := Sim.newBattle(["h_fire"], Sim.rollEnemy(1), {"coop": extra})   # its own battle: these units would be in the way below
		for i in 2:
			var one = Sim.summon(solo, i, "skeleton", 50.0)
			var two = Sim.summon(other, i, "skeleton", 50.0)
			ok(is_equal_approx(two.maxHp, one.maxHp * other.sides[i].edge) and is_equal_approx(two.dmg, one.dmg * other.sides[i].edge), "%d players: a summoned unit too, side %d" % [n, i])
		t.gold = 10000.0
		ok(Sim.upgradeTower(st, 0) and t.towerMaxHp == base * n + 400 + GD.CFG.towerUpHp, "%d players: an upgrade adds what it adds in solo" % n)
		ok(Tower.level_of(t) == 2, "%d players: only what was bought shows on the tower" % n)
		# both armies start at their own ends, and the enemy's tower is hit at the far one
		Sim.place(st, 0, "h_fire", 2, 2, 0)
		Sim.startRound(st)
		ok(st.units.all(func(u): return u.pos <= 6.0 + GD.CFG.tankAhead if u.side == 0 else u.pos >= st.laneLen - 6.0 - GD.CFG.tankAhead), "%d players: units come out at their own end" % n)
		var u = Sim.makeUnit(st, 0, {"name": "Test", "kind": "melee", "hp": 1e6, "dmg": 50.0, "ivl": 0.5, "rng": 2.0, "spd": 8.0, "dt": "Slashing", "at": "Heavy", "traits": {}}, GD.CFG.laneLen, 0, null, null, false, 0.0)
		for x in st.units: if x != u: x.dead = true
		var hp: float = st.sides[1].towerHp
		for i in 10: Sim.tick(st, 0.05)
		ok(st.sides[1].towerHp == hp and u.pos > GD.CFG.laneLen, "%d players: nothing to hit where solo's lane ends" % n)
		for i in 380: Sim.tick(st, 0.05)
		ok(st.sides[1].towerHp < hp and u.pos > st.laneLen - 3.0, "%d players: the tower is hit at the end of the lane" % n)
		was = st

# after the mid-run boss each of the enemy's buildings spawns one more unit every so many rounds: never yours, never before him, never alone
func _big_rounds(n: int, extra: Array) -> void:
	var every := int(GD.COOP_CFG.foeSurge[n - 1])
	ok(every > 1, "%d players: some rounds are bigger, not all" % n)
	for late in [true, false]:
		var st := Sim.newBattle(["h_fire"], Sim.rollEnemy(1), {"coop": extra, "late": late})
		for s in st.sides:
			for b in s.placed.duplicate(): Sim.sell(st, s.idx, b.uid)
			Sim.place(st, s.idx, s.loadout.filter(func(d): return d.kind == "spawner")[0].id if s.idx % 2 else "h_fire" if s.idx == 0 else "o_fire", 2, 2, 0)
		var sent := func(r: int) -> Array:
			st.round = r
			return st.sides.map(func(s):
				st.units.clear()
				for b in s.placed: Sim.spawnBuilding(st, s.idx, b); Sim.spawnBuilding(st, s.idx, b)   # a second time the same round, as a Moonwell makes it
				return st.units.size())
		var usual: Array = sent.call(1)
		ok(usual.all(func(x): return x > 0), "%d players: every side spawns" % n)
		for r in range(1, 2 * every + 1):
			var more := int(late and r % every == 0)
			ok(Sim.surging(st) == (late and st.round % every == 0), "%d players: whether round %d is a big one" % [n, st.round])
			var now: Array = sent.call(r)
			ok(range(now.size()).all(func(i): return now[i] == usual[i] + (more if i % 2 else 0)), "%d players, %s: round %d sends %s, usually %s" % [n, "late" if late else "early", r, now, usual])
	var coop := Coop.newCoop(77, range(n).map(func(i): return "P%d" % i))
	for row in coop.map.floors:
		for nd in row:
			if not Run.isFight(nd): continue
			coop.at = int(nd.id); coop.phase = "battle"
			for p in n: coop.ready[p] = coop.runs[p].pool.map(func(e): return e.key)
			Coop.link(coop)
			var setup = Coop.battleSetup(coop)
			if setup == null: continue
			ok(setup.opts.late == (int(nd.floor) > Run.planOf(coop.runs[0]).find("midboss")), "%d players: floor %d is %s the mid-run boss" % [n, int(nd.floor), "past" if setup.opts.late else "up to"])

# ---- a guest with other rules or numbers can't join: the two copies would fight different battles ----
class Wire:
	signal opened(code: String)
	signal connected
	signal peer_joined(peer: int)
	signal peer_left(peer: int)
	signal packet(peer: int, bytes: PackedByteArray)
	signal failed(text: String)
	var other: Wire
	var hung_up := false
	func send(_to: int, b: PackedByteArray) -> void: other.packet.emit(1, b)
	func drop(_who: int) -> void: hung_up = true
	func host_peer() -> int: return 1
	func poll(_dt: float) -> void: pass
	func flush() -> void: pass
	func close() -> void: pass

func _versions() -> void:
	for same in [true, false]:
		var host := Room.new(); var guest := Room.new()
		var a := Wire.new(); var b := Wire.new()
		a.other = b; b.other = a
		for x in [host, guest]: root.add_child(x)
		var said := []
		guest.error.connect(func(t): said.append(t))
		host.host_room("Evan", a); guest.join_room("Sam", b)
		a.opened.emit("ABCD"); a.peer_joined.emit(1)
		if same: b.connected.emit()   # its room says hello
		else: a.packet.emit(1, Room.Codec.encode({"t": "hello", "name": "Sam", "v": "older"}))
		ok(host._live_count() == (2 if same else 1) and said.size() == (0 if same else 1), "a guest with %s version: %s" % ["the same" if same else "another", said])
		for x in [host, guest]: x.queue_free()

# ---- a separate battle: random buildings for everyone ----
func _battle(n: int, s: int) -> void:
	var g := Value.Rand.new(s * 31 + n)
	var six := func(): return Sim.ssort(GD.BUILDINGS, func(_a, _b): return g.next() - 0.5).slice(0, 6).map(func(b): return b.id)
	var extra := range(1, n).map(func(k): return {"ids": six.call(), "enemy": Sim.rollEnemy(s * 31 + k)})
	var st := Sim.newBattle(six.call(), Sim.rollEnemy(s), {"coop": extra})
	_fight(st, n, g)
	for sd: Sim.SideState in st.sides: ok(sd.placed.size() > 0, "side %d never built" % sd.idx)

# plays a co-op battle to its end with random builders, and checks what holds in every one
func _fight(st: Dictionary, n: int, g: Value.Rand) -> void:
	ok(st.sides.size() == 2 * n and st.laneHalf > GD.CFG.laneHalf and st.laneLen > GD.CFG.laneLen, "a co-op battle has two sides per player and a wider, longer lane")
	var ticks := 0
	var out := 0
	while st.phase != "over" and st.round < 60:
		for k in n: _build(st, 2 * k, g)
		Sim.startRound(st)
		while st.phase == "combat":
			Sim.tick(st, 0.05)
			ticks += 1
			if ticks == 200000:
				ok(false, "a co-op battle is stuck")
				return
			for u: Sim.Unit in st.units:
				if absf(u.lat) > st.laneHalf + 1e-6 or u.pos < 0.0 or u.pos > st.laneLen or st.sides[u.owner].team != u.side: out += 1
		for sd: Sim.SideState in st.sides:
			ok(sd.idx < 2 or (sd.raised == 0 and sd.towerMaxHp == GD.CFG.towerHp), "only the first two sides hold towers")
			ok(is_finite(sd.gold) and is_finite(sd.towerHp), "gold and tower life are numbers")
	ok(out == 0, "units outside the lane or with the wrong owner: %d" % out)
	for k in n:
		for b: Sim.Building in st.sides[2 * k].placed: ok(b.level < GD.CFG.pathLevel or b.path != null or b.both, "a co-op player's building with no path")

func _build(st: Dictionary, si: int, g: Value.Rand) -> void:
	var side: Sim.SideState = st.sides[si]
	if st.round > 1 and g.next() < 0.5: Sim.upgradeMine(st, si)
	if g.next() < 0.1: Sim.upgradeTower(st, si)
	if g.next() < 0.5: Sim.chooseElement(st, si, GD.ELEMENTS[g.pick(6)])
	for k in 20:
		var def: Dictionary = side.loadout[g.pick(side.loadout.size())]
		if side.gold < Sim.cost(side, def): continue
		var at = Value.spot(side, def)
		if at == null: continue
		var b = Sim.place(st, si, def.id, at[0], at[1], at[2])
		if b != null and Sim.needsPath(b, b.level): Sim.choosePath(st, si, b.uid, "A" if g.next() < 0.5 else "B")   # a head start can bring it in at level 4
	for b: Sim.Building in side.placed.duplicate():
		if g.next() < 0.3: Sim.upgrade(st, si, b.uid, ["A", "B", EnemyAi.bestPath(st, si, b)][g.pick(3)])
