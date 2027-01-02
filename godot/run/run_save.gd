# Saved runs read back (main.gd, coop.gd): numbers that JSON made floats, relics that have left the game, and saves from older versions brought up
# to today's rules.
extends RefCounted

const Run := preload("res://godot/run/run.gd")

static func _wholeEnemy(en: Dictionary) -> void:
	en.seed = int(en.seed); en.poolSize = int(en.poolSize)
	if en.get("adv") != null:
		en.adv.startLevel = int(en.adv.startLevel)
		if en.adv.get("peak") != null: en.adv.peak.level = int(en.adv.peak.level)
		if en.adv.get("income"): en.adv.income = float(Run.CFG().firstHalfIncome)   # a save from before 2026-12-26 has it in the old, ten times smaller gold

# JSON gives every number back as a float: the run's ids and counters go back to whole numbers
static func fromSave(r: Dictionary) -> Dictionary:
	for k in ["seed", "rng", "lives", "nextKey", "at", "inBattle", "shopsSeen", "tier", "slots", "loop", "climbed", "boonsBought", "landN"]:
		if r.get(k) != null and typeof(r[k]) == TYPE_FLOAT: r[k] = int(r[k])
	r.visited = r.visited.map(func(x): return int(x))
	for id in r.get("boons", {}): r.boons[id] = int(r.boons[id])
	if r.get("stats", {}).get("bosses") != null: r.stats.bosses = int(r.stats.bosses)
	for o in [r.get("offer"), r.get("shop")]:
		if o != null and o.get("unique") != null: o.unique = int(o.unique)
	if r.get("tower") != null: r.tower.bought = int(r.tower.get("bought", 0))
	if r.get("battles") != null:
		r.battles.won = int(r.battles.won); r.battles.lost = int(r.battles.lost)
	if r.get("dare") != null:
		r.dare.stops = r.dare.stops.map(func(x): return int(x))
		for was in r.dare.get("was", {}).values(): _wholeEnemy(was.enemy)
	for row in r.map.floors:
		for n in row:
			n.id = int(n.id); n.floor = int(n.floor); n.col = int(n.col)
			n.next = n.next.map(func(x): return int(x))
			if n.get("enemy") != null: _wholeEnemy(n.enemy)
	for e in r.pool:
		e.head = int(e.get("head", 0))
	return r

# a saved run may hold, or be offered, a relic that has since left the game: drop it quietly
static func dropLostRelics(run: Dictionary) -> Dictionary:
	run.relics = (run.relics if run.get("relics") != null else []).filter(func(id): return Run.RELIC(id) != null)
	if run.get("offer") != null and run.offer.get("relics") != null:
		run.offer.relics = run.offer.relics.filter(func(id): return Run.RELIC(id) != null)
		if run.offer.relics.is_empty():
			run.offer.relics = null
	if run.get("shop") != null and run.shop.get("items") != null:
		run.shop.items = run.shop.items.filter(func(it): return it.kind != "relic" or Run.RELIC(it.id) != null)
	return run

# a save made during the old starting draft opens the starting shop instead
# (one from the grid inventory gets a deck with places for all it holds and for the room it bought, and one at a reward that still had head starts and
# rerolls gets more buildings to pick from instead)
static func upgradeSave(run: Dictionary) -> bool:
	_smallerRolls(run)
	var old: bool = run.phase == "start-pick"
	if old:
		run.pool = []
		Run.openStartShop(run)
	elif run.get("offer") != null and run.offer.has("rerollCost"):
		var o: Dictionary = run.offer
		var more: int = int(Run.CFG().offerSize) - o.buildings.size() if o.kind != "midboss" else 0
		if more > 0:
			if o.get("rolls") == null: o.rolls = o.buildings.map(func(_id): return null)
			var ids := Run.drawBuildings(run, o.kind, o.buildings, more)
			o.buildings.append_array(ids)
			o.rolls.append_array(Run.rollAll(run, ids))
		for k in ["upgrades", "rerolls", "rerollCost", "counterArmor", "counterId"]: o.erase(k)
	if run.get("slots") == null: _fromGrid(run)
	if run.get("land") == null: _oldBase(run)
	if run.get("shop") != null: run.shop.items = run.shop.items.filter(func(it): return it.kind != "tower")   # saved in a market, before 2026-12-25
	_noCamps(run)
	Run._spoils(run)   # a save from when a carried relic could be one you own
	return old

# a save from when a base never grew (until 2027-01-01) keeps about the room it had: the middle 6 by 6 as land
static func _oldBase(run: Dictionary) -> void:
	run.land = []; run.landN = 0
	var has := Run.baseOf(run)
	for y in range(1, 7): for x in range(1, 7): if not has.has(Vector2i(x, y)): run.land.append(x + 8 * y)

# a save from when the map had Camps (until 2026-12-27): each is a Forge now, also the one the run stands at
static func _noCamps(run: Dictionary) -> void:
	for row in run.map.floors:
		for n in row:
			if n.type == "camp": n.type = "upgrade"
	if run.phase == "camp": run.phase = "upgrade"

# a save from when rolls went up to 40% (until 2026-12-25): every roll keeps its step, so its colour, and is worth what that step is now
static func _smallerRolls(run: Dictionary) -> void:
	var was := float(run.get("rollMax", 40))
	run.rollMax = Run.CFG().rollMax
	if was == float(Run.CFG().rollMax) or was <= 0: return
	var now := func(roll, lost := 0) -> void:
		if typeof(roll) != TYPE_ARRAY: return
		for k in 2:
			var gone: int = lost if k == 0 else 0
			roll[k] = Run.rollAt(roundi((int(roll[k]) + gone) * float(Run.CFG().rollSteps) / was)) - gone
	for e in run.pool + (run.offer.get("prize", []) if run.get("offer") != null and run.offer.get("prize") != null else []): now.call(e.get("roll"), int(e.get("lost", 0)))
	if run.get("offer") != null and run.offer.get("rolls") != null: run.offer.rolls.map(now)
	if run.get("shop") != null: run.shop.items.map(func(it): now.call(it.get("roll")))
	if run.get("rerolled") != null:
		for x in run.rerolled.list:
			var e = Run.entry(run, x.key)
			for roll in [x.from, x.to]: now.call(roll, int(e.get("lost", 0)) if e != null else 0)

# a save from when the buildings lay in a grid (2026-12-22 to 24): each lot of room it bought is a place in the deck, and there are
# enough for everything it holds
static func _fromGrid(run: Dictionary) -> void:
	var bag = run.get("bag")
	run.erase("bag")
	run.slots = 0
	run.slots = maxi(mini(int(bag.get("bought", 0)) if bag != null else 0, int(Run.DECK().most)), run.pool.size() - Run.deckSize(run))
	for e in run.pool: e.erase("at")
	if run.get("shop") != null:
		for it in run.shop.items:
			if it.kind == "room": it.merge({"kind": "slot", "id": "slot", "price": Run.slotPrice(run), "sold": it.sold or int(run.slots) >= int(Run.DECK().most)}, true)
