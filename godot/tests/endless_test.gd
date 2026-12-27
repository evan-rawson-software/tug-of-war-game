# Endless runs (RUN.ENDLESS, RUN.BOONS): the first map is the normal run's, the next ones go on from the last boss with stronger enemies
# without end, a loss there costs a life like any other, boons stack, upgrades never go to waste, and long runs survive saving, alone and
# as a team. Whole runs are played to their end, and one is pushed 25 maps far to see that no number breaks.
extends "res://godot/tests/test.gd"

const Coop := preload("res://godot/run/coop.gd")
const Value := preload("res://godot/bots/value_bot.gd")
const RunBot := preload("res://godot/bots/run_bot.gd")
const Codec := preload("res://godot/net/net_codec.gd")
var E: Dictionary

func run() -> bool:
	E = GD.RUN.ENDLESS
	return _first_map() and _loops() and _boss() and _boons() and _market() and _weight() and _upgrades() and _far() and _whole_runs() and _team()

func stops(r: Dictionary) -> Array:
	var out := []
	for row in r.map.floors: out.append_array(row)
	return out
func one(r: Dictionary, type: String) -> Dictionary:
	return stops(r).filter(func(n): return n.type == type)[0]
func at_stop(r: Dictionary, n: Dictionary) -> void:
	r.shop = null; r.offer = null; r.event = null; r.at = n.id; r.visited = [n.id]; r.phase = "loadout"
	if r.pool.is_empty():
		for id in ["h_fire", "h_earth", "o_fire"]: Run.addToPool(r, id)
# an Endless run that stands at the start of this loop
func at_loop(s: int, loop: int, leader = null) -> Dictionary:
	var r := Run.newRun(s, 0, leader, true)
	for id in ["h_fire", "h_earth", "o_fire"]: Run.addToPool(r, id)
	r.shop = null; r.phase = "map"
	while Run.loopOf(r) < loop: Run.nextLoop(r)
	return r
func keys(r: Dictionary) -> Array: return r.pool.map(func(e): return e.key)

func _first_map() -> bool:
	for s in 10:
		var a := Run.newRun(s, 0, "magra")
		var b := Run.newRun(s, 0, "magra", true)
		ok(not Run.endless(a) and Run.loopOf(a) == 1 and Run.tierRules(a).is_empty() and Run.floorsReached(a) == 0, "a normal run isn't one")
		ok(Run.endless(b) and JSON.stringify(a.map) == JSON.stringify(b.map) and JSON.stringify(a.shop) == JSON.stringify(b.shop) and a.rng == b.rng, "the first map and shop are the normal run's")
		ok(stops(b).all(func(n): return n.get("enemy") == null or not n.enemy.adv.has("grow")), "and so are its enemies")
		ok(Run.relicPrize(a, one(a, "boss")) == [0, 0] and Run.relicPrize(b, one(b, "boss"))[0] == 1, "only here the last boss has a prize")
	ok(Run.tierOf(Run.newRun(1, 3, null, true)) == 0, "it has no difficulty tier")
	return true

func _loops() -> bool:
	var plan: Array = Run.CFG().floorPlan
	var elites := [0, 0]
	for s in 10:
		var r := at_loop(s, 1)
		var maps := {}
		var was := 1.0
		for loop in range(1, 9):
			ok(Run.loopOf(r) == loop and int(r.climbed) == plan.size() * (loop - 1), "loop %d" % loop)
			ok(not maps.has(JSON.stringify(r.map)), "another map each loop")
			maps[JSON.stringify(r.map)] = true
			ok(Run.planOf(r).find("midboss") == plan.find("midboss") and r.map.floors.size() == plan.size() and (Run.onePath(r) or MakeMap.forkGaps(r.map.floors) == 0), "as long as the first")
			ok(Run.tierRules(r).map(func(t): return t.id) == E.rules.slice(0, loop - 1), "one more rule each loop, until there are none left")
			ok(Run.reachable(r) == r.map.floors[0].map(func(n): return n.id), "it begins on the first floor")
			if loop in [2, 8]: elites[int(loop == 8)] += stops(r).filter(func(n): return n.type == "elite").size()
			for n in stops(r):
				ok(Run.floorNo(r, n) == plan.size() * (loop - 1) + int(n.floor) + 1, "floors count on")
				if n.get("enemy") == null or loop == 1: continue
				var g: float = n.enemy.adv.grow
				ok(near(g, pow(1 + float(E.grow), Run.floorNo(r, n) - plan.size())) and g > was - 1e-9, "enemies grow with every floor")
				ok(Run.twist(n) != null, "every battle has a twist: " + n.type)
				ok(n.enemy.adv.income == 0 and (n.enemy.get("relic") != null) == (n.type in ["elite", "midboss"]), "relics on elites and the mid-run boss")
			if loop > 1: was = one(r, "boss").enemy.adv.grow
			Run.nextLoop(r)
	ok(elites[1] > elites[0] * 1.3, "more elites later: %s" % [elites])
	# the same choices make the same run
	ok(JSON.stringify(at_loop(5, 4)) == JSON.stringify(at_loop(5, 4)) and JSON.stringify(at_loop(5, 4).map) != JSON.stringify(at_loop(6, 4).map), "by the seed")
	var met := {}
	for s in 12:
		var r := at_loop(s, 1)
		for loop in 12:
			var id := Run.uniqueOf(r)
			if id != "":
				ok(not r.get("uniquesMet", []).has(id), "a unique comes once a run")
				r.unique = id
				met[loop] = true
			r.eventsMet = ["duel"]
			Run.nextLoop(r)
			ok(r.eventsMet.is_empty() and r.get("unique") == null and r.get("dare") == null, "events and uniques come round again")
	ok(met.size() > 3, "uniques in later loops too")
	return true

func _boss() -> bool:
	for won in [true, false]:
		for loop in [1, 3]:
			var r := at_loop(7, loop)
			at_stop(r, one(r, "boss"))
			var crowns: float = r.crowns
			var set_: Dictionary = Run.battleSetup(r, keys(r))
			ok(set_.opts.enemy.rules.has("warlord") and (loop == 1 or near(set_.opts.player.grow, set_.opts.enemy.grow)), "the last boss with his second phase")
			ok(Run.finishBattle(r, won) and r.phase == "reward" and r.result == null, "the run goes on")
			ok(int(r.lives) == int(Run.CFG().lives) - int(not won), "a loss costs one life")
			if won:
				ok(r.offer.kind == "boss" and r.offer.boons.size() == int(E.boonChoices) and r.offer.relics.size() == 3 and r.crowns == crowns + float(Run.CFG().winCrowns) + float(E.bossCrowns) and int(r.stats.bosses) == 1, "his prize")
				ok(not Run.skip(r) and not Run.pick(r, "relic", 0) and not Run.pick(r, "building", 0) and not Run.pick(r, "boon", 9), "the boon comes first")
				var id: String = r.offer.boons[1]
				ok(Run.pick(r, "boon", 1) and r.boons == {id: 1} and not Run.pick(r, "boon", 0), "one boon")
				ok(not Run.skip(r) and Run.pick(r, "relic", 0) and r.phase == "reward", "then one relic")
			else: ok(r.offer.kind == "loss" and r.offer.get("boons") == null, "no prize for a loss")
			ok(Run.skip(r) and r.phase == "map" and Run.loopOf(r) == loop + 1 and r.at == null and r.visited.is_empty(), "then the next map")
	# Weary Champions: the building Ashfall burned did fight, and sits out the next loop's first battle if it did the most
	var w := at_loop(7, 4)
	at_stop(w, one(w, "boss"))
	var q: Dictionary = Run.battleSetup(w, keys(w))
	var b := Sim.newBattle(q.playerIds, q.enemy, q.opts)
	b.sides[0].gold = 1e4; open_all(b.sides[0])
	for i in 3:
		var at = spot(b.sides[0], GD.DEF[q.playerIds[i]])
		Sim.place(b, 0, q.playerIds[i], at[0], at[1], at[2]).dmgDone = [100.0, 300.0, 200.0][i]
	Sim.ashfall(b)
	ok(b.sides[0].burnt.def.id == q.playerIds[1] and Run.finishBattle(w, true, b.sides[0]) and w.resting == w.pool[1].key, "the burnt champion is weary too")
	var last := at_loop(7, 2)
	last.lives = 1
	at_stop(last, one(last, "boss"))
	ok(Run.finishBattle(last, false) and last.phase == "over" and last.result == "lost" and Run.floorsReached(last) == int(last.climbed) + 1, "the last life ends it")
	var n := Run.newRun(7)
	at_stop(n, one(n, "boss"))
	ok(Run.finishBattle(n, true) and n.phase == "over" and n.result == "won", "a normal run ends at its last boss as ever")
	return true

func _boons() -> bool:
	var r := at_loop(3, 2)
	var there: Dictionary = stops(r).filter(func(n): return n.type == "battle")[0]
	there.enemy.modifier = null
	at_stop(r, there)
	var plain: Dictionary = Run.battleSetup(r, keys(r))
	ok(not plain.opts.player.has("up"), "no boons, no change")
	var a := Sim.newBattle(plain.playerIds, plain.enemy, plain.opts)
	for b in Run.BOONS():
		for k in 3: Run.addBoon(r, b.id)
	ok(Run.boonSum(r).size() == 5 and near(Run.boonSum(r).hp, 0.3), "three of each add up")
	var with: Dictionary = Run.battleSetup(r, keys(r))
	var c := Sim.newBattle(with.playerIds, with.enemy, with.opts)
	ok(near(c.sides[0].gold, a.sides[0].gold + 1800) and near(Sim.incomePreview(c.sides[0], 1), Sim.incomePreview(a.sides[0], 1) + 240), "gold")
	var one_of := func(st):
		var id: String = plain.playerIds[0]
		var at = Value.spot(st.sides[0], GD.DEF[id])
		return Sim.effectiveSpec(st.sides[0], Sim.place(st, 0, id, at[0], at[1], at[2]))
	var x: Dictionary = one_of.call(a)
	var y: Dictionary = one_of.call(c)
	ok(near(y.hp, x.hp * 1.3) and near(y.dmg, x.dmg * 1.3) and near(y.ivl, x.ivl / 1.24), "health, damage and attack speed")
	var u = Sim.summon(c, 0, "skeleton" if GD.SUMMONS.has("skeleton") else GD.SUMMONS.keys()[0], 5.0)
	ok(near(u.maxHp, float(GD.SUMMONS["skeleton" if GD.SUMMONS.has("skeleton") else GD.SUMMONS.keys()[0]].hp) * 1.3), "summoned units too")
	for i in 2: ok(near(a.sides[i].towerMaxHp, Sim.jround((float(GD.CFG.towerHp) + (0.0 if i == 0 else float(plain.opts.enemy.towerHp))) * plain.opts.enemy.grow)), "both towers grow")
	for type in ["battle", "midboss", "boss"]:
		var n := one(r, type)
		at_stop(r, n)
		var fight: Dictionary = Run.battleSetup(r, keys(r))
		ok(near(preload("res://godot/ui/core/stop_card.gd").tower_life(n), Sim.newBattle(fight.playerIds, fight.enemy, fight.opts).sides[1].towerMaxHp), "the map says how much health his tower has")
	# Magra's tower: what each building adds grows as her weaker shots do
	var m := Sim.newBattle(["h_fire", "h_earth"], Sim.rollEnemy(3), {"player": {"grow": 2.0, "rules": {"commander": "magra"}}})
	var bare := Sim.towerPower(m, m.sides[0])
	var p = Value.spot(m.sides[0], GD.DEF.h_fire)
	Sim.place(m, 0, "h_fire", p[0], p[1], p[2])
	var v: Dictionary = GD.commander("magra").v
	ok(near(bare, 2 * (float(GD.CFG.towerDmg) + v.towerDmg)) and near(Sim.towerPower(m, m.sides[0]), bare + 2 * v.towerEach), "all of Magra's tower grows")
	# with every relic owned, elites give a boon
	r.relics = Run.RELICS().map(func(q): return q.id)
	r.inBattle = null
	at_stop(r, stops(r).filter(func(n): return n.type == "elite")[0])
	ok(Run.finishBattle(r, true) and r.offer.get("relics") == null and r.offer.boons.size() == 3 and Run.pick(r, "boon", 0) and Run.skip(r) and r.phase == "map", "a boon once you have every relic")
	return true

func _market() -> bool:
	for s in 8:
		ok(not Run.makeShop(at_loop(s, 1)).items.any(func(it): return it.kind == "boon"), "no boons on the first map")
		var r := at_loop(s, 2)
		r.crowns = 1000.0; r.shop = Run.makeShop(r); r.phase = "shop"
		ok(r.shop.items.all(func(it): return it.kind != "tower"), "no tower upgrades")
		var i: int = range(r.shop.items.size()).filter(func(k): return r.shop.items[k].kind == "boon")[0]
		var paid := 0.0
		for k in 5:
			var it: Dictionary = r.shop.items[i].duplicate()
			ok(it.price == float(E.boonPrice) + k * float(E.boonStep) and not it.sold, "each one costs more")
			ok(Run.shopBuy(r, i) and r.shop.items[i].id != it.id, "and another takes its place")
			paid += it.price
		ok(near(r.crowns, 1000.0 - paid) and r.boons.values().reduce(func(t, v): return t + v, 0) == 5, "five bought")
		r.crowns = 10.0
		ok(not Run.shopBuy(r, i) and Run.leave(r), "not without the crowns")
	return true

# Dead Weight comes with a later loop: a deck that was full holds one too many then, and swapping still gives the new one for the old
func _weight() -> bool:
	var r := at_loop(5, E.rules.size())
	while not Run.deckFull(r): Run.addToPool(r, "h_storm")
	Run.nextLoop(r)
	var n: int = r.pool.size()
	ok(n == Run.deckSize(r) + 1 and Run.addToPool(r, "o_earth") == null, "one too many, and no room")
	at_stop(r, stops(r).filter(func(x): return x.type == "battle")[0])
	Run.finishBattle(r, true)
	r.offer.buildings[0] = "o_earth"
	var old: String = r.pool[0].key
	ok(Run.pick(r, "building", 0, old) and r.pool.size() == n and Run.entry(r, old) == null and r.pool[-1].id == "o_earth", "the one sold makes place for the one taken")
	return true

func _upgrades() -> bool:
	var top: int = Run.CFG().rollRanks.size() - 1
	var n := Run.newRun(4)
	var r := at_loop(4, 2)
	for q in [n, r]:
		q.pool = []
		var e = Run.addToPool(q, "h_fire", [int(Run.CFG().rollMax), int(Run.CFG().rollMax)])
		ok(Run.rollRank(e.roll) == top, "a Perfect building")
		q.phase = "upgrade"
	ok(Run.upgradable(n).is_empty() and not Run.upgradeNode(n, n.pool[0].key), "a normal run has no upgrade past Perfect")
	for k in 3:
		r.phase = "upgrade"
		var next := Run.upgraded(r, r.pool[0])
		ok(Run.upgradeNode(r, r.pool[0].key) and int(r.pool[0].head) == k + 1 and Run.rollRank(r.pool[0].roll) == top and int(next.head) == k + 1, "Endless: a level at the start of battles")
	# the Oath of Three too
	var o := at_loop(4, 2)
	for e in o.pool.slice(0, 2): e.roll = [int(Run.CFG().rollMax), int(Run.CFG().rollMax)]
	at_stop(o, stops(o).filter(func(x): return x.type == "battle")[0])
	o.dare = {"id": "oath", "stops": [int(o.at)], "keys": keys(o)}
	ok(Run.finishBattle(o, true) and o.rerolled.list.size() == 3 and o.pool.map(func(e): return int(e.head)) == [1, 1, 0], "the Oath's Perfect ones a level, the other a better roll")
	Run.addToPool(r, "q_stag")
	ok(not Run.upgradable(r).has(r.pool[1].key), "a unique still can't be upgraded")
	at_stop(r, stops(r).filter(func(x): return x.type == "battle")[0])
	var set_: Dictionary = Run.battleSetup(saved(r), keys(r))
	var st := Sim.newBattle(set_.playerIds, set_.enemy, set_.opts)
	var at = Value.spot(st.sides[0], GD.DEF[set_.playerIds[0]])
	ok(Sim.place(st, 0, set_.playerIds[0], at[0], at[1], at[2]).level == 4, "it arrives at level 4")
	return true

# far past where anybody gets: numbers stay finite, saves stay small, battles end
func _far() -> bool:
	var r := at_loop(11, 25)
	for b in Run.BOONS():
		for k in 40: Run.addBoon(r, b.id)
	var text := JSON.stringify(r)
	ok(text.length() < 150000, "a save of loop 25 is %d characters" % text.length())
	ok(JSON.stringify(saved(saved(r))) == JSON.stringify(saved(r)) and saved(r).boons == r.boons, "and reads back the same")
	for type in ["battle", "midboss", "boss"]:
		at_stop(r, one(r, type))
		var set_: Dictionary = Run.battleSetup(r, keys(r))
		var st := Sim.newBattle(set_.playerIds, set_.enemy, set_.opts)
		Value.fight(st, Value.Rand.new(3), set_.playerIds)
		ok(st.phase == "over" and is_finite(st.sides[0].towerHp) and is_finite(st.sides[1].towerHp) and st.sides[1].towerMaxHp > 1e6, "a battle on floor %d ends (%s)" % [Run.floorNo(r, one(r, type)), type])
	return true

func _whole_runs() -> bool:
	var far := 0
	for s in [1, 2, 3]:   # one from the start with its saves read back, one surely past the last boss, one from the third map
		var o := {"each_step": func(x): return saved(x)} if s % 2 else {}
		var r := at_loop(100 + s, 1) if s < 3 else at_loop(100 + s, 3)
		if s < 3: r = Run.newRun(100 + s, 0, "hadrum", true)
		if s == 2: r.lives = 3; r.boons = {"might": 12, "vigor": 12}   # one that surely gets past the last boss
		var x := RunBot.play_random(r, Value.Rand.new(s), o)
		far = maxi(far, Run.floorsReached(x.run))
		ok(x.run.phase == "over" and x.run.result == "lost" and x.run.lives == 0, "a run ends when the lives are gone")
	ok(far > 13, "one got past the last boss: floor %d" % far)
	return true

func _team() -> bool:
	for n in [2, 4]:
		var plain := Coop.newCoop(9, range(n).map(func(i): return "P%d" % i), ["magra", "hadrum"])
		var c := Coop.newCoop(9, range(n).map(func(i): return "P%d" % i), ["magra", "hadrum"], true)
		ok(not plain.has("endless") and JSON.stringify(plain.map) == JSON.stringify(c.map), "a team's first map is the normal run's")
		for loop in [2, 3]:
			for r in c.runs:
				r.shop = null; r.phase = "map"
				if not Run.hasSpawner(r): Run.addToPool(r, "h_fire")
			var boss: Dictionary = c.map.floors[-1][0]
			c.at = c.map.floors[-2][0].id; c.visited = c.map.floors.slice(0, -1).map(func(row): return row[0].id)
			c.phase = "vote"
			Coop.link(c)
			for p in n: ok(Coop.act(c, p, "vote", [boss.id]), "a vote for the last boss")
			var step: int = c.roll.step
			ok(c.phase == "loadout" and step == int(c.climbed) + 13, "the roll's step counts on (%d)" % step)
			for p in n: Coop.act(c, p, "ready", [c.runs[p].pool.map(func(e): return e.key)])
			var set_: Dictionary = Coop.battleSetup(c)
			if loop == 3: ok(near(set_.opts.enemy.grow, set_.opts.coop[0].foe.grow) and near(set_.opts.player.grow, set_.opts.coop[0].player.grow), "everybody's enemy grows alike")
			var q: Dictionary = c.runs[0]
			q.dare = {"id": "duel", "stops": [int(boss.id)]}
			var glass: Dictionary = Coop.battleSetup(c)
			q.dare = null
			var a := Sim.newBattle(set_.playerIds, set_.enemy, set_.opts)
			var g := Sim.newBattle(glass.playerIds, glass.enemy, glass.opts)
			ok(glass.enemy.get("mirror", false) and range(2).all(func(i): return a.sides[i].towerMaxHp == g.sides[i].towerMaxHp), "a Glass Duel of the first player's leaves the towers as they are")
			ok(Coop.finishBattle(c, loop == 2) and c.phase == "prep" and int(c.lives) == (3 if loop == 2 else 2), "the run goes on")
			if loop == 2: ok(c.runs.all(func(r): return r.offer.boons.size() == 3), "a boon for each player")
			for p in range(1, n):
				Coop.act(c, p, "pick", ["boon", p % 3]); Coop.act(c, p, "pick", ["relic", 0]); Coop.act(c, p, "skip")
				ok(c.runs[p].phase == "map" and int(c.loop) == loop - 1, "it waits for the others")
			var held = Coop.fromSave(Codec.decode(Codec.encode(Coop.toSave(c))))   # saved while one still chooses
			for t in [c, held]:
				Coop.act(t, 0, "pick", ["boon", 0]); Coop.act(t, 0, "pick", ["relic", 0]); Coop.act(t, 0, "skip")
				ok(int(t.loop) == loop and t.at == null and t.visited.is_empty() and int(t.climbed) == 13 * (loop - 1) and t.phase == "vote", "then the next map for all")
				ok(t.runs.all(func(r): return is_same(r.map, t.map) and int(r.loop) == loop and r.at == null), "the same one")
				ok(stops(t).all(func(x): return x.get("enemy") == null or x.extra.size() == n - 1), "with a base for each player")
			ok(JSON.stringify(c.map) == JSON.stringify(held.map), "a saved run goes on with the same map")
			ok(Run.tierRules(c.runs[0]).map(func(t): return t.id) == E.teamRules.slice(0, loop - 1), "a team's rules")
			var v := Coop.view(c, 1)
			ok(int(v.loop) == loop and Run.reachable(v).size() > 0 and v.boons.size() == 1, "every player sees it")
	return true
