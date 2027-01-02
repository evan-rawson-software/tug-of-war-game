# Whole runs, step by step: the map's shape, runs played at random with real battles, the two acts, and old saves.
# Arguments: first seed, runs with real battles, runs with coin-flip battles, maps. The coin-flip runs reach every ending quickly.
extends "res://godot/tests/test.gd"

const Value := preload("res://godot/bots/value_bot.gd")
const RunBot := preload("res://godot/bots/run_bot.gd")
const Coop := preload("res://godot/run/coop.gd")

var counts := {}   # how often each choice came up
var ends := {}

func did(what: String) -> void:
	counts[what] = counts.get(what, 0) + 1

func run() -> bool:
	var arg := func(i, def): return int(args[i]) if args.size() > i else def
	var first: int = arg.call(0, 1)
	var real: int = arg.call(1, 3)
	var forced: int = arg.call(2, 80)
	if not (_data() and _maps(first, arg.call(3, 120), true) and _maps(first, arg.call(3, 120), false)): return false
	for s in real: _play(first + s, false)
	print("runs with real battles: ", ends)
	if real >= 3: ok(ends.has("lost to the boss") or ends.has("lost (out of lives)"), "no lost run")
	ends = {}
	for s in forced: _play(100000 + first + s, true)
	for s in 20: _play(200000 + first + s, true, true)
	print("runs with coin-flip battles: ", ends)
	print("reached: ", counts)
	if real >= 3 and forced >= 60:
		for k in ["won (beat the boss)", "lost to the boss", "lost (out of lives)"]: ok(ends.has(k), "ending never reached: " + k)
		for k in ["pathPicks", "enemyPaths", "dealsTaken", "startRerolls", "startBuys", "crownsKept", "picks", "skips",
				"rerolls", "shopBuys", "shopSells", "relicsBought", "slotBuys", "retags", "eventUps", "bargains", "stars", "vats", "upgradeNodes", "eliteRelics", "variantBattles",
				"relicBattles", "midbossFights", "midbossPrizes", "noRoom", "soldForRoom", "swaps"]:
			ok(counts.has(k), "never exercised: " + k)
	return _acts() and _lost_relic() and _spawner_first() and _superb_start()

# ---- the buildings: no economy buildings remain (Evan, 2026-12-18), and every one has its two upgrade paths ----
func _data() -> bool:
	ok(GD.BUILDINGS.size() == GD.FACTIONS.size() * GD.ELEMENTS.size() and GD.BUILDINGS.all(func(b): return b.kind in ["spawner", "aura"]), "an economy building remains")
	ok(GD.BUILDINGS.all(func(b): return not b.has("econ") and not b.has("upA") and b.paths.A.name and b.paths.A.text and b.paths.B.name and b.paths.B.text), "two upgrade paths each")
	ok(GD.BUILDINGS.filter(func(b): return b.kind == "spawner").size() == GD.FACTIONS.size() * 5, "five spawners in each faction")
	ok(not Run.CFG().has("upSpawnerHp") and not Run.CFG().has("upAuraHp"), "old run upgrade numbers")
	# an old save's pool entry with a version A or B loads as the plain building, and old battle ids still resolve
	ok(is_same(Run.defFor({"key": "k1", "id": "h_fire", "up": "A", "faction": "Humans", "element": "Fire"}), GD.DEF.h_fire), "an old entry's version is ignored")
	var v = Run.defForId("e_fire#B#Orcs#Fire")
	ok(v != null and v.faction == "Orcs" and not v.has("up") and v.unit.hp == GD.DEF.e_fire.unit.hp, "an old battle id with a version")
	return true

# ---- the map: every way from floor 1 to the boss has 7 to 9 battles (elites, the mid-run boss and the boss included). The single path
# (Evan, 2026-12-27: "Instead of a branching map, let's try a single path") and the branching map behind its switch ----
func _maps(first: int, n: int, branching: bool) -> bool:
	var C := Run.CFG()
	ok(not C.branching, "the game plays on a single path")
	C.branching = branching
	var orders := {}
	var lo := 99
	var hi := 0
	for s in range(first, first + n):
		var r := Run.newRun(s)
		var floors: Array = r.map.floors
		var top := floors.size() - 1
		var at := " (seed %d)" % s
		var boss: Dictionary = floors[top][0]
		var mid: Dictionary = floors[5][0]
		ok(floors.size() == 13, "a run is 13 floors (Evan, 2026-12-24: \"shorten the number of encounters by 4\")" + at)
		ok(floors[top].size() == 1 and boss.type == "boss", "a single boss on top" + at)
		# two acts (Evan, 2026-12-19: "Both"): the mid-run boss alone on floor 6 (index 5) with its own rule, never the final boss's;
		# no rest sites (Evan, 2026-12-27: "Remove rest sites"): Forges and markets right below each boss, at least one of each
		ok(floors[5].size() == 1 and mid.type == "midboss" and mid.get("enemy") != null and mid.enemy.name == Run.NAMES().midboss, "the mid-run boss is alone on floor 6" + at)
		for below in [[4, mid], [top - 1, boss]]:
			var kinds: Array = floors[below[0]].map(func(x): return x.type)
			ok((kinds.has("shop") and kinds.has("upgrade") and kinds.size() >= C.widthMin or not branching and kinds.size() == 1) and kinds.all(func(k): return k in ["shop", "upgrade"]), "Forges and markets below a boss, not %s%s" % [kinds, at])
			ok(floors[below[0]].all(func(x): return x.next == [below[1].id] and not x.has("dare")), "each leads on to the boss, and none is a dare" + at)
		ok(floors.all(func(row): return row.all(func(x): return x.type in ["battle", "elite", "shop", "event", "upgrade", "midboss", "boss"])), "no other kind of stop" + at)
		ok(Run.bossRule(mid.enemy.rule) != null and Run.bossRule(boss.enemy.rule) != null and mid.enemy.rule != boss.enemy.rule, "the mid-run boss has its own rule" + at)
		ok(range(top + 1).all(func(f): return floors[f].all(func(x): return (x.type == "midboss") == (f == 5))), "one mid-run boss floor" + at)
		if not branching:
			orders[_order(r, at)] = true
			var e := Run.newRun(s, 0, null, true)   # and the next map of an Endless run, right after a boss
			Run.nextLoop(e)
			_order(e, at + ", loop 2")
		# from the top down: the fewest and most battles on the way from each stop to the end
		var span := {}
		for f in range(top, -1, -1):
			for x in floors[f]:
				var b := 1 if Run.isFight(x) else 0
				ok(x.next.size() > 0 or x.type == "boss", "a dead end that is not the boss" + at)
				var on: Array = x.next.map(func(id): return span[id])
				span[x.id] = [b + on.map(func(p): return p[0]).min(), b + on.map(func(p): return p[1]).max()] if on.size() else [b, b]
		for x in floors[0]:
			lo = mini(lo, span[x.id][0])
			hi = maxi(hi, span[x.id][1])
		# the boss is built as if the two floors of Forges and markets weren't there
		var bf := top - 2
		var peak = boss.enemy.adv.peak
		ok(boss.enemy.adv.towerHp == C.advTowerHp * (bf + C.boss.extraSteps) and boss.enemy.adv.startLevel == C.boss.startLevel, "the boss's strength" + at)
		ok(peak == null or peak.level == C.boss.startLevel + 1 + floorf((bf - C.peakFrom) / C.peakEvery), "the boss's strongest spawner" + at)
		ok(mid.enemy.poolSize == C.midboss.poolSize and mid.enemy.tier == C.midboss.tier and mid.enemy.adv.towerHp == C.advTowerHp * (4 + C.midboss.extraSteps), "the mid-run boss's strength" + at)
		for row in floors:
			for x in row:
				if x.floor > 0: ok(floors[x.floor - 1].any(func(p): return x.id in p.next), "a stop with no way in" + at)
				if x.get("enemy") == null: continue
				var e: Dictionary = x.enemy
				# tougher after the mid-run boss (Evan, 2026-12-22: "Yes, make them tougher"; 2026-12-23: "Make them tougher"; 2026-12-24: "The run was too easy")
				ok((1 if e.adv.peak == null else int(e.adv.peak.level)) == (1 if x.floor < mid.floor else 2 if x.type in ["midboss", "boss"] else 2 + int(C.secondHalfPeak)), "the level the strongest spawner arrives at, floor %d%s" % [x.floor + 1, at])
				# the mid-run boss and an elite after him open with it, whatever else they open with (Evan, 2026-12-24: "Yes, make them tougher")
				if x.type == "midboss" or x.type == "elite" and x.floor > mid.floor: ok(e.opening[0] == e.adv.peak.id and e.opening[1] != e.opening[0] and e.pool.has(e.opening[1]), "the mid-run boss or a late elite opens with its strongest spawner" + at)
				else: ok(Run.BASE(e.opening[0]).unit.kind == "melee" or not e.pool.any(func(id): return Run.isSpawner(id) and Run.BASE(id).unit.kind == "melee"), "any other enemy opens with a melee spawner" + at)
				# a little less gold up to the mid-run boss (Evan, 2026-12-23: "Weaken enemies")
				ok(e.adv.income == (C.firstHalfIncome if x.floor <= mid.floor else 0.0), "the gold it earns a round, floor %d%s" % [x.floor + 1, at])
				# stronger units everywhere (at the last boss just enough to keep him as hard as before battles got longer, 2026-12-28), and more so after the mid-run boss (Evan, 2026-12-24: "The run was too easy"; 2026-12-25: "Yes, 20% stronger")
				var late: bool = x.floor > mid.floor
				ok(e.adv.units == (C.boss.units if x.type == "boss" else C.midboss.units if x.type == "midboss" else (C.elite.units if late else C.elite.early.units) if x.type == "elite" else Run._stage_for(Run.climb(Run.planOf(r), int(x.floor))).units), "its units' strength, floor %d%s" % [x.floor + 1, at])
				ok(e.pool.size() == e.poolSize, "an enemy with %d buildings, not %d" % [e.pool.size(), e.poolSize])
				ok(e.poolSize in (C.stages.map(func(t): return int(t.poolSize)) if x.type == "battle" else [int((C.midboss if x.type == "midboss" else C.boss if x.type == "boss" else C.elite.early if x.floor < mid.floor else C.elite).poolSize)]), "pool size of a stop of type " + x.type + at)
				ok(e.pool.filter(Run.isSpawner).size() >= 2, "an enemy has at least 2 spawners" + at)
				ok(e.factions.size() in [1, 2] and e.elements.size() >= 1, "scouting info" + at)
		# more forks (Evan: "More forks"): no two roads in a row without a choice, except into the bosses
		for f in top - 1:
			for x in floors[f]:
				var m = Run.node(r, x.next[0])
				ok(not branching or x.next.size() > 1 or m.next.size() > 1 or floors[f + 2].size() == 1, "two roads in a row with no fork, floor %d%s" % [f + 1, at])
		# and no two roads cross
		for f in top:
			var k: Dictionary = {}
			for i in floors[f + 1].size(): k[floors[f + 1][i].id] = i
			var ways: Array = floors[f].map(func(x): return x.next.map(func(id): return k[id]))
			for i in ways.size():
				for j in range(i + 1, ways.size()): ok(ways[i].max() <= ways[j].min(), "roads cross, floor %d%s" % [f + 1, at])
	ok(lo >= 7 and hi <= 9, "battles on a path: %d to %d" % [lo, hi])
	if not branching: ok(orders.size() > n * 0.75, "the stops come in another order every run: %d orders in %d" % [orders.size(), n])
	C.branching = false
	print("%d %s maps: %d to %d battles" % [n, "branching" if branching else "single-path", lo, hi])
	return true

# a single path is fair, whatever its order (make_map.gd pathTypes); returns the order
func _order(r: Dictionary, at: String) -> String:
	var floors: Array = r.map.floors
	ok(Run.onePath(r) and floors.size() == 13 and range(13).all(func(f): return floors[f][0].next.map(func(id): return Run.node(r, id).floor) == ([f + 1] if f < 12 else [])), "one stop after the other" + at)
	var t: Array = floors.map(func(row): return row[0].type)
	ok(t[0] == "battle" and t[5] == "midboss" and t[12] == "boss", "a battle first, and the bosses in their places" + at)
	var row := [0, 0]
	for f in 13:
		var fight: bool = Run.isFight(floors[f][0])
		row = [row[0] + 1, 0] if fight else [0, row[1] + 1]
		ok(maxi(row[0], row[1]) <= 2, "three fights or three other stops in a row at floor %d%s: %s" % [f + 1, at, t])
		if t[f] == "elite": ok(f >= int(Run.CFG().eliteFrom) and not t[f - 1] in ["midboss", "boss", "elite"], "an elite too soon at floor %d%s: %s" % [f + 1, at, t])
	for act in [t.slice(0, 5), t.slice(6, 12)]:
		ok(act.has("shop") and (act.has("upgrade") or act.size() == 5) and act.count("elite") == 1 and act.count("event") <= 1, "markets, Forges, events and elites%s: %s" % [at, act])
		ok(act[-1] in ["shop", "upgrade"] and act.rfind("event") < maxi(act.rfind("battle"), act.rfind("elite")), "an event with no battle before the boss%s: %s" % [at, act])
	ok(floors.filter(func(x): return x[0].has("dare")).size() == 1, "one Challenge" + at)
	return " ".join(t)

# ---- one run at random, saved and loaded at every step ----
# old: a run saved on the 17-floor map (before Evan cut four floors, 2026-12-24), which keeps it to the end
const OLD_PLAN := ["battle", "battle", "other", "battle", "mixed", "supply", "midboss", "other", "battle", "battle", "mixed", "battle", "other", "battle", "battle", "supply", "boss"]
func _play(s: int, forced: bool, old := false) -> void:
	var g := Value.Rand.new(s)
	var now: Array = Run.CFG().floorPlan
	if old: Run.CFG().floorPlan = OLD_PLAN
	Run.CFG().branching = old or s % 3 == 0   # a run saved on a branching map plays on with it
	var r := Run.newRun(s * 31337, 4 if old else 0)   # tier 4 asks where the mid-run boss stands
	Run.CFG().floorPlan = now
	Run.CFG().branching = false
	if old:   # its Camps, one alone below each boss and one more on the way (until 2026-12-27), come back as Forges
		var strong := func(): return r.map.floors.map(func(row): return row.map(func(x): return Run.climb(Run.planOf(r), int(x.floor))))
		var was: Array = strong.call()
		_camps(r)
		RunSave.upgradeSave(r)
		ok(not "\"camp\"" in JSON.stringify(r.map) and [5, 15].all(func(f): return r.map.floors[f].map(func(x): return x.type) == ["upgrade"]), "no Camp left in an old run")
		ok(range(17).all(func(f): return strong.call()[f][0] == was[f][0]), "and its enemies stay as strong")
	if old: ok(r.map.floors.size() == 17 and Run.planOf(r).find("midboss") == 6, "the longer map stays as saved")
	ok(r.phase == "start-shop" and r.shop.start and r.offer == null and r.crowns == Run.CFG().startCrowns and r.shop.rerolls == Run.CFG().startRerolls, "how a run starts")
	var steps := 0
	while r.phase != "over":
		steps += 1
		if steps == 500:
			ok(false, "run %d is stuck in %s" % [s, r.phase])
			return
		r = saved(r)
		if g.next() < 0.3:   # as after a restart: the battle buildings made so far are gone and must be made again
			for id in GD.DEF.keys():
				if "#" in id: GD.DEF.erase(id)
		_sound(r)
		match r.phase:
			"start-shop": _start_shop(r, g)
			"reward": _reward(r, g)
			"map":
				var to := Run.reachable(r)
				ok(to.size() > 0 and Run.travel(r, to[g.pick(to.size())]), "travel")
			"shop": _market(r, g)
			"event": _event(r, g)
			"upgrade":
				var ups := Run.upgradable(r)
				if ups.size(): _upgrade(r, ups[g.pick(ups.size())], func(key): return Run.upgradeNode(r, key), "upgradeNodes")
				else: ok(Run.leave(r), "leave the upgrade stop")
			"loadout": _battle(r, g, forced)
			_:
				ok(false, "unknown phase " + r.phase)
				return
	_sound(r)
	var done: int = r.battles.won + r.battles.lost
	ok(r.map.floors.reduce(func(k, row): return k + row.filter(func(n): return n.get("lost", false)).size(), 0) == r.battles.lost, "the map marks the battles lost, no others")
	var at_boss: bool = Run.node(r, r.at).type == "boss"
	var lives := int(Run.CFG().lives)
	if at_boss: ok(done >= (10 if old else 7) and done <= (12 if old else 9), "%d battles in a completed run" % done)
	else: ok(r.result == "lost" and r.lives == 0 and r.battles.lost == lives, "a run lost before the boss is out of lives")   # nothing gives one back
	var how := "won (beat the boss)" if r.result == "won" else ("lost to the boss" if at_boss else "lost (out of lives)")
	ends[how] = ends.get(how, 0) + 1

# the Camps a run saved until 2026-12-27 has on its map
func _camps(r: Dictionary) -> void:
	var F: Array = r.map.floors
	for f in [5, 15]:
		F[f] = [F[f][0]]
		F[f][0].type = "camp"
		for x in F[f - 1]: x.next = [F[f][0].id]
	F[7].filter(func(x): return not x.has("dare"))[0].type = "camp"

# what holds at every moment of a run
func _sound(r: Dictionary) -> void:
	ok(r.lives >= 0 and r.lives <= Run.CFG().lives, "lives %s" % r.lives)
	ok(is_finite(r.crowns) and r.crowns >= 0, "crowns %s" % r.crowns)
	ok(_unique(r.pool.map(func(e): return e.key)), "pool keys are unique")
	ok(_unique(r.relics), "relics are unique")
	ok(r.pool.size() <= Run.deckSize(r) and int(r.slots) <= int(Run.DECK().most), "no more buildings than the deck holds")
	ok(is_finite(r.tower.hp) and is_finite(r.tower.dmg), "tower numbers")
	for e in r.pool:
		if e.get("roll") != null: ok(_good_roll(e.roll if e.element != GD.AETHER or int(e.roll[0]) >= -int(Run.CFG().rollMax) else [int(e.roll[0]) + Run.starCost(), e.roll[1]]), "a kept roll: %s" % [e.roll])
		var d = Run.defFor(e)
		ok(d != null and d.faction == e.faction and d.element == e.element, "a building keeps its tags in battle")
		ok(d.get("unit") == null or is_finite(d.unit.hp + d.unit.dmg), "unit numbers")
		ok(typeof(e.head) == TYPE_INT and e.head >= 0 and not e.has("up"), "whole levels from an old save, and no old version A or B")
		ok(e.head == 0, "nothing in a new run starts a battle above level 1")

static func _unique(a: Array) -> bool:
	return range(a.size()).all(func(i): return a.find(a[i]) == i)

# offered: a third number, 1, marks an Aether building (a kept roll has two)
static func _offered_roll(roll) -> bool:
	return roll is Array and (roll.size() == 2 or Run.isAether(roll) and roll.size() == 3 or roll.size() == 4 and Run.TRAIT(roll[3]) != null and not Run.isAether(roll) and Run.rollRank(roll) <= int(Run.CFG().traitRank)) and _good_roll(roll.slice(0, 2))

static func _good_roll(roll) -> bool:
	return roll is Array and roll.size() == 2 and roll.all(func(x): return Run.isStep(int(x)))

# the starting shop: buy at random, sometimes reroll or stop early, then begin
func _start_shop(r: Dictionary, g: Value.Rand) -> void:
	var C := Run.CFG()
	var it: Array = r.shop.items
	if not r.shop.has("checked"):
		r.shop.checked = true
		ok(it.size() == C.startStock and _unique(it.map(func(x): return x.id)) and it.all(func(x): return x.kind == "building" and x.price == C.price[GD.DEF[x.id].rarity] and not x.sold), "starting stock")
		ok(it.any(func(x): return Run.rollRank(x.roll) >= int(C.startRoll)) and it.all(func(x): return _offered_roll(x.roll)), "a Superb building in the starting stock")
		ok(not Run.leave(r) and not Run.canStart(r) and not Run.shopSell(r, "k1"), "a run cannot begin with nothing bought")
	var c0: float = r.crowns
	if r.shop.rerolls and g.next() < 0.2:
		var ids := func(sold): return r.shop.items.filter(func(x): return x.sold == sold).map(func(x): return x.id)
		var sold: Array = ids.call(true)
		var old: Array = ids.call(false)
		if Run.shopReroll(r):
			did("startRerolls")
			var now: Array = ids.call(false)
			ok(r.crowns == c0 and ids.call(true) == sold and now.size() == old.size(), "the starting reroll is free and keeps what was sold")
			ok(old.filter(func(id): return id in now).size() <= 1, "the starting reroll shows new buildings")   # the affordable spawner it may put back can be an old one
			ok(not Run.shopReroll(r), "one free reroll")
			return
	var can := []
	for i in it.size():
		var why := Run.buyBlock(r, i)
		if why == "": can.append(i)
		elif why == "spawner":
			did("spawnerBlocks")
			ok(not Run.isSpawner(it[i].id) and not Run.shopBuy(r, i), "a buy that would leave no crowns for a spawner is refused")
	if can.size() and not (Run.canStart(r) and g.next() < 0.1):
		var i: int = can[g.pick(can.size())]
		ok(Run.shopBuy(r, i) and r.crowns == c0 - it[i].price and not Run.shopBuy(r, i), "a starting buy")
		did("startBuys")
		return
	if r.crowns: did("crownsKept")
	ok(Run.leave(r) and r.phase == "map" and r.crowns == c0 and r.shop == null and Run.hasSpawner(r) and r.stats.crownsEarned == 0, "the run begins with a spawner in hand and the unspent crowns")

func _reward(r: Dictionary, g: Value.Rand) -> void:
	var C := Run.CFG()
	var o: Dictionary = r.offer
	var gold := func(id): return GD.DEF[id].rarity == "Gold"
	if o.get("relics") != null and o.relics.size():   # an elite or the mid-run boss: one of the relics first, and nothing else can be taken until then
		ok(o.kind in ["elite", "midboss"] and o.relics.size() <= C.eliteRelicChoices and _unique(o.relics) and not o.relics.any(func(id): return id in r.relics), "the relics to pick from")
		ok(not Run.skip(r) and not (o.buildings.size() and Run.pick(r, "building", 0)), "the relic pick comes first")
		var i := g.pick(o.relics.size())
		var id: String = o.relics[i]
		var n: int = r.relics.size()
		ok(Run.pick(r, "relic", i) and r.relics.size() == n + 1 and id in r.relics and (o.relics == null or o.relicPicks > 0 and o.relics.size() == 2) and r.phase == "reward", "pick a relic")
		did("eliteRelics")
		return
	if o.get("prize") != null:   # a dare's building comes before the usual reward
		ok(not Run.skip(r) and not (o.buildings.size() and Run.pick(r, "building", 0)), "the prize comes first")
		var n: int = r.pool.size()
		var i := g.pick(o.prize.size())
		var id: String = o.prize[i].id
		if Run.pick(r, "prize", i): ok(r.pool.size() == n + 1 and r.pool[-1].id == id and o.prize == null and r.phase == "reward", "take the prize")
		else: ok(Run.deckFull(r) and Run.pick(r, "prize", -1) and r.pool.size() == n and r.phase == "reward", "no room for it: leave it")
		did("dareBuildings")
		return
	var one := func(id): return Run.isUnique(id)
	ok(o.buildings.filter(one).size() == int(o.has("unique")) and (not o.has("unique") or o.buildings[o.unique] == r.unique and o.rolls[o.unique] == null), "a unique has its place and no roll")
	if o.has("unique"): did("uniques")
	if o.kind == "loss": ok(o.buildings.all(func(id): return GD.DEF[id].rarity == "Bronze" or one.call(id)), "a loss offers only Bronze")
	if o.kind == "midboss" and not o.has("counted"):   # the mid-run boss's prize: a relic (taken above), then a Gold building
		o.counted = true
		did("midbossPrizes")
		var left := GD.BUILDINGS.filter(func(b): return b.rarity == "Gold").size()
		ok(o.buildings.all(func(id): return gold.call(id) or one.call(id)) and o.buildings.size() == mini(int(C.midboss.goldChoices), left), "the mid-run boss's prize is Gold buildings")
	ok(_unique(o.buildings), "no building twice in one offer")
	ok(o.rolls.size() == o.buildings.size() and range(o.rolls.size()).all(func(i): return _offered_roll(o.rolls[i]) or o.get("unique") == i), "every building on offer has its roll")
	if o.canSkip and g.next() < 0.12:
		ok(Run.skip(r), "skip")
		did("skips")
		return
	if o.buildings.size():
		var i := g.pick(o.buildings.size())
		var n: int = r.pool.size()
		if not Run.deckFull(r):
			ok(Run.pick(r, "building", i) and r.pool.size() == n + 1, "pick a building")
			did("picks")
			return
		did("noRoom")
		ok(not Run.pick(r, "building", i) and r.pool.size() == n and Run.needsRoom(r), "no room: refused, and nothing changed")
		var k := g.next()
		if n > 3 and k < 0.3:
			_sell(r, g, "soldForRoom")
			return
		if k < 0.6:
			var out: String = r.pool[g.pick(n)].key
			var c0: float = r.crowns
			var v := Run.sellValue(r, out)
			if Run.canSwap(r, out, o.buildings[i]):
				ok(Run.pick(r, "building", i, out) and r.pool.size() == n and Run.entry(r, out) == null and r.crowns == c0 + v and r.phase == "map", "sell one and take the other")
				did("swaps")
				return
			ok(not Run.pick(r, "building", i, out) and r.pool.size() == n and r.crowns == c0, "the last unit building stays")
	ok(Run.skip(r), "skip when nothing can be taken")
	did("skips")

func _sell(r: Dictionary, g: Value.Rand, what: String) -> void:
	var can: Array = r.pool.filter(func(e): return Run.canSell(r, e.key))
	var e: Dictionary = can[g.pick(can.size())]
	var c0: float = r.crowns
	var v := Run.sellValue(r, e.key)
	ok(Run.shopSell(r, e.key) and r.crowns == c0 + v and Run.entry(r, e.key) == null, "sell a building")
	did(what)

# any way to upgrade a building between battles: `how` takes the building's key and must succeed
func _upgrade(r: Dictionary, key: String, how: Callable, what: String) -> void:
	var e: Dictionary = Run.entry(r, key)
	var was: Array = e.roll.duplicate() if e.get("roll") != null else [0, 0]
	var els := [e.element, e.faction, e.head]
	var n: int = r.rerolled.n if r.get("rerolled") != null else 0
	var whole := Run.rollRank(Run.wholeRoll(e))
	var least := Run.upgradeRank(e)
	var shown: Dictionary = Run.upgraded(r, e)   # what the card says
	var rng = r.rng
	ok(Run.upgraded(r, e) == shown and r.rng == rng and Run.upgraded(saved(r), Run.entry(saved(r), key)).roll == shown.roll, "looking again, or after a save, shows the same")
	ok(how.call(key) and Run.rollRank(e.roll) >= least and Run.rollRank(Run.wholeRoll(e)) >= mini(6, whole + int(Run.CFG().upgradeRanks)) and _good_roll(Run.wholeRoll(e)) and r.phase == "map", "an upgrade gives a better colour: %s, %s to %s" % [what, was, e.roll])
	ok(e.roll == shown.roll and e == shown and r.rng != rng, "exactly the one that was shown: %s, %s" % [shown.roll, e.roll])
	ok([e.element, e.faction, e.head] == els and (r.rerolled.n if r.get("rerolled") != null else 0) == n, "and nothing else, and no window tells what you saw already (from %s)" % [was])
	did(what)

# what an upgrade can give each colour, and what it can't be given
func _upgrades() -> void:
	var r := _fresh(17)
	var e: Dictionary = r.pool[0]
	for x in [[[-25, -25], 2], [[-13, -9], 3], [[0, 0], 4], [[13, 6], 5], [[16, 16], 6], [[22, 25], 6], [[25, 25], 6]]:
		var all := Run.betterRolls({"roll": x[0]})
		ok(all.all(func(roll): return roll[0] >= x[0][0] and roll[1] >= x[0][1]), "%s: neither number comes back lower" % [x[0]])
		ok(Run.upgradeRank({"roll": x[0]}) == x[1] and all.size() > 0 and all.all(func(roll): return Run.rollRank(roll) >= x[1]) and all.any(func(roll): return Run.rollRank(roll) == x[1]), "%s comes back %d or better" % x)
	ok(Run.betterRolls({"roll": [22, 25]}) == [[25, 25]], "over orange there is only the perfect roll, and two over blue")
	e.roll = [25, 25]
	r.phase = "upgrade"
	ok(not Run.upgradable(r).has(e.key) and not Run.upgradeNode(r, e.key) and not Run.upgradeNode(r, "k99") and r.phase == "upgrade" and e.roll == [25, 25] and r.get("rerolled") == null, "a perfect roll can't be upgraded")
	_never_lower()
	_shown()
	# an Aether building stays one, and an aura's two rolls both change
	var a = Run.addToPool(r, "d_storm", [-25, -25, 1])
	ok(Run.upgradeNode(r, a.key) and a.element == GD.AETHER and a.roll.size() == 2 and float(Run.defFor(a).supRoll) > 0.75, "an Aether aura")
	_star_upgrades()
	_old_rolls()
	_old_gold()
	_old_tower()
	# a run saved when an upgrade was a level keeps those levels, through a save, into battle and an upgrade
	r = _fresh(18)
	e = r.pool[0]
	e.head = 2
	r.phase = "upgrade"
	r = saved(r)
	RunSave.upgradeSave(r)
	e = r.pool[0]
	ok(e.head == 2 and Run.upgradeNode(r, e.key) and e.head == 2 and Run.rollRank(e.roll) > 2, "an old save's levels stay")
	_go_to(r, "boss")
	var s: Dictionary = Run.battleSetup(r, r.pool.map(func(p): return p.key))
	ok(s.opts.player.head == {s.playerIds[0]: 2}, "and come into battle")

# an upgrade never lowers a number (Evan, 2026-12-26: "The original stats need to be the minimum"): from every roll there is, with and without
# what the Hollow Star took, every result it can have is at least as good in both; and so is what each way to upgrade gives
func _never_lower() -> void:
	var n := int(Run.CFG().rollSteps)
	var steps := range(-n, n + 1).map(Run.rollAt)
	var bad := []
	for a in steps:
		for b in steps:
			for lost in [0, Run.starCost()]:
				var e := {"id": "h_fire", "roll": [a - lost, b], "lost": lost}
				if not Run.canUpgrade(e): continue
				var can := Run.betterRolls(e)
				if can.is_empty() or can.any(func(x): return x[0] < e.roll[0] or x[1] < e.roll[1] or x == e.roll): bad.append(e)
	ok(bad.is_empty(), "no roll can come back with a lower number: %s" % [bad.slice(0, 5)])
	var ways := {
		"the Forge": func(r, key): r.phase = "upgrade"; return Run.upgradeNode(r, key),
		"an event": func(r, key): r.phase = "event"; r.event = Run.eventFor(r, {"kind": "upgrade", "title": ""}); return Run.eventChoose(r, {"key": key}),
		"the Oath of Three": func(r, _key): return Run.upgrade(r, r.pool),
	}
	for way in ways:
		for s in 60:
			var r := _fresh(2000 + s)
			r.pool = []
			for x in [["h_fire", [25, -25]], ["d_storm", [-22, 19]], ["e_shadow", [-9, 13]]]: Run.addToPool(r, x[0], x[1])
			var was: Array = r.pool.map(func(e): return Run.defFor(e))
			var key: String = r.pool[s % 3].key
			ok(ways[way].call(r, key), "%s upgrades" % way)
			for i in 3:
				var now: Dictionary = Run.defFor(r.pool[i])
				if now.get("unit") == null: ok(now.supRoll >= was[i].supRoll, "%s: the aura's effect is no lower" % way)
				else: ok(["hp", "dmg", "ivl", "rng", "spd", "n"].all(func(k): return now.unit[k] >= was[i].unit[k]), "%s: no stat is lower: %s, %s" % [way, was[i].roll, now.roll])

# what each building would become at a stop: its own numbers, as likely as any better roll, other ones at the next stop
func _shown() -> void:
	var ranks := {}
	var same := 0
	var moved := 0
	for s in 300:
		var r := _fresh(1000 + s)
		r.pool = []
		var es := ["h_fire", "h_storm", "d_frost", "e_shadow"].map(func(id): return Run.addToPool(r, id, [0, 0]))
		r.at = s % 30
		var first := es.map(func(e): return Run.upgraded(r, e).roll)
		for i in 4:
			var k := Run.rollRank(first[i])
			ranks[k] = ranks.get(k, 0) + 1
			for j in i: same += int(first[i] == first[j])
		r.at += 1
		moved += int(es.map(func(e): return Run.upgraded(r, e).roll) != first)
	var all := Run.betterRolls({"roll": [0, 0]})
	for k in [4, 5]:
		var want: float = 1200.0 * all.filter(func(x): return Run.rollRank(x) == k).size() / all.size()
		ok(absf(ranks.get(k, 0) - want) < 60, "colour %d shows as often as its rolls are many: %d, about %d" % [k, ranks.get(k, 0), want])
	ok(same < 80 and moved > 290, "each building has its own (%d of 1800 pairs alike), and the next stop has others (%d of 300)" % [same, moved])

# markets sold tower upgrades until 2026-12-25: a run that bought some keeps them, in battle too, and none are for sale
func _old_tower() -> void:
	var r := _fresh(19)
	r.tower = {"hp": 800.0, "dmg": 8.0, "bought": 3}
	r.phase = "shop"
	r.shop = Run.makeShop(r)
	ok(r.shop.items.all(func(x): return x.kind in ["building", "relic", "slot", "land", "retune"]), "nothing for the tower at a market")
	var wares := JSON.stringify(r.shop.items)
	r.shop.items.append_array([{"kind": "tower", "id": "hp", "amount": 400.0, "price": 125.0, "sold": false}, {"kind": "tower", "id": "dmg", "amount": 8.0, "price": 125.0, "sold": true}])
	r = saved(r)
	RunSave.upgradeSave(r)
	ok(JSON.stringify(r.shop.items) == JSON.stringify(JSON.parse_string(wares)) and r.tower == {"hp": 800.0, "dmg": 8.0, "bought": 3}, "the rest of the market and what it bought stay")
	ok(Run.leave(r), "and the run goes on")
	_go_to(r, "boss")
	var s: Dictionary = Run.battleSetup(r, r.pool.map(func(p): return p.key))
	var you = Sim.newBattle(s.playerIds, s.enemy, s.opts).sides[0]
	ok(you.towerMaxHp == float(GD.CFG.towerHp) + 800 and you.towerHp == you.towerMaxHp and you.towerDmgBonus == 8, "its tower is as strong as it was")

# a run saved when gold was ten times smaller (before 2026-12-26): its enemies earn what the rules say now
func _old_gold() -> void:
	var r := _fresh(63)
	var low := 0
	for row in r.map.floors: for n in row:
		if n.get("enemy") != null and n.enemy.adv.income: n.enemy.adv.income = -5.0; low += 1
	r = saved(r)
	ok(low > 0 and r.map.floors.all(func(row): return row.all(func(n): return n.get("enemy") == null or n.enemy.adv.income in [0.0, float(Run.CFG().firstHalfIncome)])), "an old save's enemies earn today's gold")

# a run saved when rolls went up to 40% goes on with today's: the same colours, smaller numbers, once and everywhere a roll is kept
func _old_rolls() -> void:
	var steps := range(-8, 9)
	for a in steps:
		for b in steps:
			var was: float = (5 * a + 5 * b + 80) / 160.0
			var rank: int = Run._rankAt(was)
			var r := _fresh(60)
			r.pool[0].roll = [5 * a, 5 * b]
			r.erase("rollMax")
			RunSave.upgradeSave(r)
			var now: Array = r.pool[0].roll
			ok(now == [Run.rollAt(a), Run.rollAt(b)] and (Run.rollRank(now) == rank or [a, b] == [-4, -4]), "%s, of rank %d, became %s, of rank %d" % [[5 * a, 5 * b], rank, now, Run.rollRank(now)])
	var o := _fresh(61)
	o.pool[0].merge({"roll": [-15, 40], "lost": 55, "element": GD.AETHER}, true)
	o.rerolled = {"n": 1, "list": [{"key": o.pool[0].key, "from": [-55, 0], "to": [-15, 40]}]}
	o.offer = {"kind": "win", "buildings": ["h_fire", "d_storm"], "rolls": [[20, -5, 1], null], "prize": [{"id": "h_frost", "roll": [35, 40]}, {"id": "u_fire"}]}
	o.shop = {"items": [{"kind": "building", "id": "h_fire", "roll": [-40, 10]}, {"kind": "tower", "id": "hp"}]}
	o.erase("rollMax")
	o = saved(o)
	for i in 2:   # reading it again changes nothing more
		RunSave.upgradeSave(o)
		ok(o.shop.items.size() == 1, "a market saved with tower upgrades for sale has none")
		ok(o.pool[0].roll == [-30, 25] and Run.wholeRoll(o.pool[0]) == [25, 25] and Run.readRoll("-30_25") == [-30, 25], "what the Hollow Star took is still the same: %s" % [o.pool[0].roll])
		ok(o.offer.rolls[0].slice(0, 2) == [13, -3] and Run.isAether(o.offer.rolls[0]) and o.offer.rolls[1] == null and o.offer.prize[0].roll == [22, 25] and o.shop.items[0].roll == [-25, 6] and o.rerolled.list[0] == {"key": o.pool[0].key, "from": [-55, 0], "to": [-30, 25]}, "offers, markets and the upgrade just made: %s, %s, %s" % [o.offer, o.shop, o.rerolled])
	ok([_fresh(62).rollMax, o.rollMax] == [Run.CFG().rollMax, Run.CFG().rollMax] and Run.readRoll("40_0") == null and Run.readRoll("5_0") == null and Run.readRoll("3_-22") == [3, -22], "only today's rolls are read")

# what the Hollow Star took from a building stays gone through upgrades, saves and copies: it gets no more than the better roll gives
func _star_upgrades() -> void:
	var cost := Run.starCost()
	for x in [["h_fire", [0, 0]], ["h_fire", [-13, 9]], ["h_fire", [22, 25]], ["d_storm", [6, 6]]]:
		for i in 6:
			var r := _fresh(40 + i)
			var plain: Dictionary = Run.addToPool(r, x[0], x[1])
			r.phase = "event"
			r.event = Run.eventFor(r, {"kind": "star", "title": ""})
			var twin := r.duplicate(true)
			ok(Run.eventChoose(r, {"key": plain.key}), "turned")
			r = saved(r)
			var e: Dictionary = Run.entry(r, plain.key)
			ok(Run.upgradeRank(e) >= Run.rollRank(e.get("roll")), "a card never promises less than it has")
			for go in 2:
				for z in [r, twin]: z.phase = "upgrade"
				var t: Dictionary = Run.entry(twin, plain.key)
				if not Run.canUpgrade(t):
					ok(not Run.canUpgrade(e) and not Run.upgradeNode(r, e.key), "nothing better to roll")
					break
				var least := Run.upgradeRank(e)
				ok(Run.upgradeNode(r, e.key) and Run.upgradeNode(twin, t.key), "both upgraded")
				var got: Array = e.roll if Run.hasRoll(e.get("roll")) else [0, 0]
				ok(got == [int(t.roll[0]) - cost, int(t.roll[1])] and Run.rollRank(got) >= least, "the same roll without the health it gave up: %s, %s" % [got, t.roll])
				ok(Run.defForId(Run.defFor(e).id) != null, "the screens and battle know it")

func _market(r: Dictionary, g: Value.Rand) -> void:
	var C := Run.CFG()
	if r.pool.size() > 4 and g.next() < 0.5: _sell(r, g, "shopSells")
	var it: Array = r.shop.items
	var cheap := it.filter(func(x): return x.get("cheap", false) and not x.sold)
	if r.shopsSeen == 1 and not r.shop.has("checked"):   # the first market: 2 cheap Bronze buildings and 1 cheap relic
		r.shop.checked = true
		var rules := Run.RELICS().filter(func(x): return x.get("rule")).map(func(x): return x.id)
		var relics := cheap.filter(func(x): return x.kind == "relic")
		ok(cheap.filter(func(x): return x.kind == "building" and GD.DEF[x.id].rarity == "Bronze" and x.price == C.firstShopCheap).size() == 2
			and relics.size() == 1 and relics[0].price == C.firstShopRelic, "the first market's deals")
		ok(relics.all(func(x): return x.id in rules) or rules.all(func(id): return id in r.relics), "the first market's cheap relic changes a rule")
	elif r.shopsSeen > 1: ok(cheap.is_empty(), "deals only in the first market")
	if g.next() < 0.4: _market_reroll(r)
	for i in it.size():
		var x: Dictionary = it[i]
		if x.sold or x.price > r.crowns or g.next() < 0.35: continue
		var deal: bool = x.get("cheap", false)
		if not Run.shopBuy(r, i): continue
		did("shopBuys")
		if x.kind != "building": did({"relic": "relicsBought", "slot": "slotBuys"}[x.kind])
		if deal:
			did("dealsTaken")
			if C.firstShopOneDeal: ok(not it.any(func(y): return y.get("cheap", false) and not y.sold), "one deal only: the others go back to full price")
			else: ok(not it.any(func(y): return y.get("dealGone", false)), "all deals stay open")
	ok(Run.leave(r), "leave the market")

# crowns swap the buildings still for sale, each for one of its kind, and nothing else changes (Evan, 2026-12-23)
func _market_reroll(r: Dictionary) -> void:
	var C := Run.CFG()
	var it: Array = r.shop.items
	var stays := func(x): return x.kind != "building" or x.sold or Run.isUnique(x.id)
	var was: Array = it.duplicate(true)
	var c0: float = r.crowns
	var cost := Run.shopRerollCost(r)
	var can: bool = c0 >= cost and not it.all(stays)
	ok(Run.shopReroll(r) == can, "a market reroll when you can pay and a building is left")
	if not can:
		ok(r.crowns == c0 and JSON.stringify(it) == JSON.stringify(was), "a refused reroll changes nothing")
		return
	did("rerolls")
	ok(r.crowns == c0 - cost and Run.shopRerollCost(r) == cost + C.rerollStep, "it is paid for, and the next one costs more")
	var ids := it.filter(func(x): return x.kind == "building").map(func(x): return x.id)
	ok(_unique(ids), "no building twice in one market")
	for i in it.size():
		if stays.call(was[i]): ok(JSON.stringify(it[i]) == JSON.stringify(was[i]), "what is not a building for sale stays")
		else:
			var deal: bool = was[i].get("cheap", false)
			ok(not was.any(func(x): return x.id == it[i].id) and _offered_roll(it[i].roll) and not it[i].sold and it[i].get("cheap", false) == deal, "a new building")
			ok(it[i].price == (C.firstShopCheap if deal else C.price[GD.DEF[it[i].id].rarity]) and (not deal or GD.DEF[it[i].id].rarity == "Bronze"), "at its own price, and a deal stays a deal")

func _event(r: Dictionary, g: Value.Rand) -> void:
	var ev: Dictionary = r.event
	if ev.kind == "bargain":
		if g.next() < 0.3: ok(Run.leave(r) and r.phase == "map", "leave a bargain")
		else:
			ok(Run.eventChoose(r, {"key": "yes", "keys": RunBot.any_three(r, g)}) and r.phase == "map", "strike a bargain: " + ev.id)
			did("bargains")
			did(ev.id)
		return
	if ev.kind == "vat":
		var two := RunBot.any_two(r, g)
		ok(Run.eventChoose(r, {"key": "yes", "keys": two}) and two.all(func(k): return Run.TRAIT(Run.entry(r, k).trait) != null) and r.phase == "event", "two buildings with a trait")
		ok(Run.leave(r) and r.phase == "map", "and on")
		did("vats")
		return
	var key: String = ev.keys[g.pick(ev.keys.size())]
	if ev.kind == "star":
		var c0: float = r.crowns
		var was: String = Run.entry(r, key).element
		ok(Run.eventChoose(r, {"key": key}) and Run.entry(r, key).element == GD.AETHER and was != GD.AETHER and r.crowns == c0, "a building turns to Aether")
		did("stars")
		return
	if ev.kind != "retag":
		_upgrade(r, key, func(k): return Run.eventChoose(r, {"key": k}), "eventUps")
		return
	var e: Dictionary = Run.entry(r, key)
	var tags: Array = ev.tags.filter(func(t): return t != e.faction and t != e.element)
	var tag: String = tags[g.pick(tags.size())]
	ok(Run.eventChoose(r, {"key": key, "tag": tag}) and tag in [e.faction, e.element], "a new tag")
	did("retags")

# a battle's reward: buildings and nothing else (Evan, 2026-12-23), five of them after a win, an elite and a loss; and an old save
# at a reward that still had head starts, a counter to what beat you and rerolls
func _rewards() -> void:
	var C := Run.CFG()
	for kind in ["win", "elite", "loss"]:
		var r := _fresh(15)
		var o := Run.makeOffer(r, kind)
		ok(o.buildings.size() == C.offerSize and o.keys().all(func(k): return k in ["kind", "buildings", "rolls", "skipValue", "canSkip"]), "a reward is buildings: " + kind)
	for kind in ["win", "elite", "midboss", "loss"]:
		var r := _fresh(16)
		r.phase = "reward"
		r.offer = Run.makeOffer(r, kind)
		var was: Array = r.offer.buildings.slice(0, 3)
		r.offer.merge({"buildings": was.duplicate(), "rolls": r.offer.rolls.slice(0, 3), "upgrades": [r.pool[0].key], "rerolls": {"buildings": 1, "upgrades": 0},
			"rerollCost": {"buildings": 15.0, "upgrades": 10.0}, "counterArmor": "Heavy", "counterId": was[0]}, true)
		r = saved(r)
		RunSave.upgradeSave(r)
		var o: Dictionary = r.offer
		ok(o.buildings.slice(0, 3) == was and _unique(o.buildings) and o.buildings.size() == (C.midboss.goldChoices if kind == "midboss" else C.offerSize) and o.rolls.size() == o.buildings.size()
			and not o.has("upgrades") and not o.has("rerollCost") and not o.has("counterId"), "an old save's reward: " + kind)
		r.slots = 40
		ok(not Run.pick(r, "upgrade", 0) and Run.pick(r, "building", o.buildings.size() - 1) and r.phase == "map", "and it can be taken")

func _battle(r: Dictionary, g: Value.Rand, forced: bool) -> void:
	# the whole deck comes, spawners first
	var es := Sim.ssort(r.pool, func(a, b):
		var d := int(Run.isSpawner(b.id)) - int(Run.isSpawner(a.id))
		return d if d else g.next() - 0.5)
	var keys := es.map(func(e): return e.key)
	ok(Run.battleSetup(r, []) == null and Run.battleSetup(r, keys + ["k0"]) == null and Run.battleSetup(r, [keys[0], keys[0]]) == null, "bad decks are refused")
	var setup = Run.battleSetup(r, keys)
	ok(setup != null, "battle setup")
	var ids: Array = setup.playerIds
	var me: Dictionary = setup.opts.player
	var dared = Run.dareAt(r, Run.node(r, r.at))
	if dared != null and dared.id == "oath": es = es.filter(func(e): return r.dare.keys.has(e.key))   # only the three sworn in
	ok(_unique(ids) and ids.size() == es.size(), "every copy is its own in battle")
	for i in es.size(): ok(me.head.get(ids[i], 0) == Run.headOf(es[i]), "levels from an old save come into battle")
	if ids.any(func(id): return "#" in id): did("variantBattles")
	if r.relics.size(): did("relicBattles")
	if Run.node(r, r.at).type == "midboss": did("midbossFights")
	var st := Sim.newBattle(ids, setup.enemy, setup.opts)
	ok(st.sides[0].towerMaxHp == GD.CFG.towerHp + r.tower.hp, "the tower's starting life")
	for k in me.tagBonus: ok(st.sides[0].counts.get(k, 0) >= me.tagBonus[k], "a tag relic counts")
	ok(Run.finishBattle(r, g.next() < 0.8 if forced else _fight(st, g, ids, me.head)), "finish the battle")

# a real battle; true when it was won
func _fight(st: Dictionary, g: Value.Rand, ids: Array, head: Dictionary) -> bool:
	while st.phase != "over" and st.round < 60:
		Value.build(st, g, ids)
		for sd: Sim.SideState in st.sides:
			for b: Sim.Building in sd.placed:
				ok(b.level < GD.CFG.pathLevel or b.path != null or b.both, "a building at level %d without a path (side %d)" % [b.level, sd.idx])
				if b.path != null: did("enemyPaths" if sd.idx else "pathPicks")
				if sd.idx == 0 and b.placedRound == st.round: ok(b.level >= 1 + head.get(b.def.id, 0), "the level it arrives at")
		Sim.startRound(st)
		while st.phase == "combat": Sim.tick(st, 0.05)
	for sd: Sim.SideState in st.sides: ok(is_finite(sd.gold) and is_finite(sd.towerHp), "gold and tower life are numbers")
	return Value.won(st)

# ---- the two acts, step by step: the mid-run boss's prize and loss, and an old run that stood at a Camp ----
func _fresh(seed_value: int) -> Dictionary:
	var r := Run.newRun(seed_value)
	for k in 2:
		for i in r.shop.items.size(): Run.shopBuy(r, i)
	ok(Run.leave(r) and r.phase == "map", "begin")
	return r

# puts the run right below the last stop of this type and travels to it
func _go_to(r: Dictionary, type: String) -> Dictionary:
	var fs: Array = r.map.floors
	var f := fs.size() - 1
	while fs[f][0].type != type: f -= 1
	r.at = fs[f - 1][0].id
	r.phase = "map"
	ok(Run.travel(r, fs[f][0].id), "travel to " + type)
	return fs[f][0]

func _acts() -> bool:
	var C := Run.CFG()
	var golds := (GD.BUILDINGS + GD.HERO_BUILDINGS).filter(func(b): return b.rarity == "Gold").map(func(b): return b.id)
	# a save from the old starting draft opens the starting shop, on the same map
	var r := Run.newRun(21)
	var map := JSON.stringify(r.map)
	r.merge({"phase": "start-pick", "crowns": 0.0, "shop": null, "pool": [{"key": "k1", "id": "h_fire", "head": 0, "faction": "Humans", "element": "Fire"}], "offer": {"kind": "start", "buildings": ["o_fire"]}}, true)
	ok(RunSave.upgradeSave(r) and r.phase == "start-shop" and r.pool.is_empty() and r.offer == null and r.crowns == C.startCrowns and r.shop.items.size() == C.startStock
		and JSON.stringify(r.map) == map and not RunSave.upgradeSave(r), "a save from the old starting draft")
	# a won mid-run boss: crowns, a pick of 3 relics first, then a pick of Gold buildings
	r = _fresh(11)
	_go_to(r, "midboss")
	ok(r.phase == "loadout" and Run.battleSetup(r, r.pool.map(func(e): return e.key)).opts.enemy.get("rules", {}).size() == 1, "the mid-run boss's battle has its rule")
	var c0: float = r.crowns
	var lives: int = r.lives
	ok(Run.finishBattle(r, true) and r.phase == "reward" and r.lives == lives, "the mid-run boss is beaten")
	var o: Dictionary = r.offer
	ok(o.kind == "midboss" and r.crowns == c0 + C.winCrowns + C.midboss.crowns and r.stats.midbossWon == 1, "the mid-run boss's crowns")
	ok(o.relics.size() == C.eliteRelicChoices and o.buildings.size() == C.midboss.goldChoices and o.buildings.all(func(id): return id in golds or Run.isUnique(id)), "relics, then Gold buildings")
	ok(not Run.pick(r, "building", 0) and not Run.skip(r), "the relic comes first")
	var relic: String = o.relics[1]
	ok(Run.pick(r, "relic", 1) and relic in r.relics and r.phase == "reward", "the relic is taken")
	r.slots = 40
	ok(Run.pick(r, "building", 2) and r.pool.any(func(e): return e.id == o.buildings[2]) and r.phase == "map", "the Gold building is taken")
	# owning every Gold building changes nothing: another copy of any of them can be the prize
	r = _fresh(12)
	r.slots = 40
	for id in golds:
		if not r.pool.any(func(e): return e.id == id):
			r.pool.append({"key": "k%d" % r.nextKey, "id": id, "head": 0, "faction": GD.DEF[id].faction, "element": GD.DEF[id].element})
			r.nextKey += 1
	_go_to(r, "midboss")
	Run.finishBattle(r, true)
	Run.pick(r, "relic", 0)
	var n: int = r.pool.size()
	ok(r.offer.buildings.size() == C.midboss.goldChoices and Run.pick(r, "building", 0) and r.pool.size() == n + 1, "a second copy of a Gold building")
	# a lost mid-run boss: a life and the normal loss pick, and the run goes on
	r = _fresh(13)
	_go_to(r, "midboss")
	ok(Run.finishBattle(r, false) and r.lives == C.lives - 1 and r.phase == "reward" and r.offer.kind == "loss" and not r.stats.has("midbossWon"), "the mid-run boss is lost")
	_rewards()
	_upgrades()
	# a run saved at a Camp (until 2026-12-27) stands at a Forge; from there it goes on to the boss
	r = _fresh(14)
	var boss: Dictionary = r.map.floors[-1][0]
	r.at = r.map.floors[-2][0].id
	Run.node(r, r.at).type = "camp"; r.phase = "camp"; r.lives = 1
	r = saved(r); RunSave.upgradeSave(r)
	ok(r.phase == "upgrade" and Run.node(r, r.at).type == "upgrade" and r.lives == 1, "a Camp is a Forge now, and gives no life")
	var e1: Dictionary = r.pool[1]
	e1.roll = [0, -3]
	ok(Run.upgradeNode(r, e1.key) and Run.rollRank(e1.roll) >= 3 and r.phase == "map" and Run.reachable(r) == [boss.id], "it upgrades, and leads on to the boss")
	ok(Run.travel(r, boss.id) and r.phase == "loadout", "on to the boss")
	return true

# ---- a save or an Echo that holds a relic that has left the game (Kinship Rune) still loads and plays ----
# every starting shop has a Superb building or better you can buy, whoever leads, in Endless and for each player of a team; the same seed
# has the same one, the rest of the stock is what it was, and the reroll promises nothing
func _superb_start() -> bool:
	var C := Run.CFG()
	var want := int(C.startRoll)
	ok(C.rollRanks[want].name == "Superb", "startRoll is Superb")
	var high := func(r: Dictionary) -> Array: return r.shop.items.filter(func(x): return Run.rollRank(x.roll) >= want)
	var by_chance := 0
	var bare := 0
	var k := 0
	for leader in [""] + GD.RUN.COMMANDERS.map(func(c): return c.id):
		for s in 12:
			k += 1
			var r := Run.newRun(k, 0, leader, s % 2 == 1)
			var at := " (%s, seed %d)" % [leader, k]
			ok(high.call(r).size() > 0 and high.call(r).all(func(x): return x.price <= r.crowns), "a Superb building you can buy" + at)
			ok(JSON.stringify(r) == JSON.stringify(Run.newRun(k, 0, leader, s % 2 == 1)), "the same seed, the same stock" + at)
			C.startRoll = 0
			var was := Run.newRun(k, 0, leader, s % 2 == 1)
			C.startRoll = want
			var other: Array = range(r.shop.items.size()).filter(func(i): return JSON.stringify(r.shop.items[i]) != JSON.stringify(was.shop.items[i]))
			if high.call(was).size(): by_chance += 1
			ok(other.size() == (0 if high.call(was).size() else 1) and r.rng == was.rng, "only one building rolls again, and only when none is Superb" + at)
			for i in other:
				var x: Dictionary = r.shop.items[i]
				ok(x.id == was.shop.items[i].id and x.price == was.shop.items[i].price and Run.rollRank(x.roll) == want and Run.traitOf(x.roll) == Run.traitOf(was.shop.items[i].roll) \
					and Run.isAether(x.roll) == Run.isAether(was.shop.items[i].roll), "it is the same building with a Superb roll" + at)
			ok(Run.shopReroll(r) and r.shop.items.size() == C.startStock, "the free reroll" + at)
			if high.call(r).is_empty(): bare += 1
	ok(by_chance > 0 and bare > 0, "some have one by chance, and a reroll may have none (%d, %d)" % [by_chance, bare])
	for s in 5:
		for x in Coop.newCoop(s, ["Evan", "Bryn", "Cato"], [null, "magra", "ozrith"]).runs: ok(high.call(x).size() > 0, "each player of a team has their own")
	return true

# the starting shop keeps the crowns for a first spawner. With today's crowns random runs hardly ever come to it, so it has a check of its own
func _spawner_first() -> bool:
	for s in range(1, 200):
		var r := Run.newRun(s)
		var it: Array = r.shop.items
		var aura := range(it.size()).filter(func(i): return it[i].kind == "building" and not Run.isSpawner(it[i].id))
		var prices := it.filter(func(x): return x.kind == "building" and Run.isSpawner(x.id)).map(func(x): return x.price)
		if aura.is_empty() or prices.is_empty(): continue
		r.crowns = it[aura[0]].price + prices.min() - 1
		ok(Run.buyBlock(r, aura[0]) == "spawner" and not Run.shopBuy(r, aura[0]), "a buy that would leave no crowns for a spawner is refused")
		r.crowns += 1
		ok(Run.buyBlock(r, aura[0]) == "" and Run.shopBuy(r, aura[0]), "one that leaves enough is not")
		return true
	ok(false, "no starting shop with a support building")
	return true

func _lost_relic() -> bool:
	var r := Run.newRun(21)
	r.relics = ["r_kinship", "r_lone"]
	r.offer = {"kind": "elite", "relics": ["r_fire", "r_kinship", "r_lattice"], "buildings": ["h_fire"]}
	r.shop = {"items": [{"kind": "relic", "id": "r_kinship", "price": 1.0, "sold": true}, {"kind": "relic", "id": "r_fire", "price": 1.0, "sold": false}, {"kind": "slot", "id": "slot", "price": 1.0, "sold": false}]}
	RunSave.dropLostRelics(r)
	ok(r.relics == ["r_lone"] and r.offer.relics == ["r_fire", "r_lattice"] and r.shop.items.map(func(x): return x.id) == ["r_fire", "slot"], "a lost relic is dropped")
	r.offer.relics = ["r_kinship"]
	RunSave.dropLostRelics(r)
	ok(r.offer.relics == null, "an offer of only a lost relic is cleared")
	ok(Run.RELIC("r_kinship") == null, "Kinship Rune is not offered")
	var st := Sim.newBattle(["h_fire", "h_earth"], Sim.rollEnemy(5), {"player": {"rules": {"kinship": 1}}, "enemy": {"rules": {"kinship": 1}}})
	Sim.place(st, 0, "h_fire", 3, 2)
	Sim.startRound(st)
	while st.phase == "combat": Sim.tick(st, GD.CFG.dt)
	ok(st.phase in ["build", "over"], "an old rule on a side is ignored")
	return true
