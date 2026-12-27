# Plays a missing teammate's own part of a co-op run (Evan, 2026-12-24: "Yes, let them resume", "Ai will play for missing allies"): their
# shops, rewards, relics, events, camps and upgrades. coop.gd asks it at every step while they are away; in battle their base is built by the
# enemy's own brain (EnemyAi.aiBuildOne). It plays for a deck that somebody comes back to:
# - it never sells a building, changes nothing it isn't sure helps, and accepts no dare on its own;
# - crowns buy buildings that are good for the deck, a place for them and relics that complete a bonus; the rest is kept. The tower is the
#   others' to pay for, because each upgrade makes the next one dearer for everybody.
# It has no vote for the next stop: the players who are here choose the way.
# The same run always gets the same choices. How well buildings do is measured (godot/data/building_ratings.json, made by godot/bots/sims.gd).
extends RefCounted

const Run := preload("res://godot/run/run.gd")
const Sim := preload("res://godot/sim/sim.gd")
const GD := preload("res://godot/sim/game_data.gd")
const RATINGS := "res://godot/data/building_ratings.json"

const GOOD := -0.05     # a market building must be worth this much; a reward costs nothing, so any will do
const STEPS := [2, 4, 6]   # how many of a faction or an element switch on a bonus

static var _rating := {}
static func rate(id: String) -> float:
	if _rating.is_empty(): _rating = JSON.parse_string(FileAccess.get_file_as_string(RATINGS)).ordinary
	return float(_rating.get(id, 0.0))

static func _defs(r: Dictionary) -> Array:
	return r.pool.map(func(e): return Run.defFor(e))
static func _counts(r: Dictionary) -> Dictionary:
	return Sim.tagCounts(_defs(r), Run.tagBonus(r))
static func _roll(roll) -> float:
	return sqrt((1 + roll[0] / 100.0) * (1 + roll[1] / 100.0)) if Run.hasRoll(roll) else 1.0
static func _shoots_up(id: String) -> bool:
	var u = GD.DEF[id].get("unit")
	return u != null and (u.kind in ["ranged", "caster", "flying"] or Sim.truthy(u.traits.get("reach")))

# what one more building does for this deck
static func worth(r: Dictionary, id: String, roll) -> float:
	var d: Dictionary = GD.DEF[id]
	var sp: Array = r.pool.filter(func(e): return Run.isSpawner(e.id))
	var v := rate(id) + 0.25 * (_roll(roll) - 1) + (0.05 if Run.isAether(roll) else 0.0) + (0.03 if Run.traitOf(roll) != "" else 0.0)
	if d.kind == "aura":
		if r.pool.any(func(e): return e.id == id): v -= 0.3
		if r.pool.size() - sp.size() >= 2: v -= 0.15
		if sp.size() < 2: v -= 0.3
	elif sp.size() < 2: v += 0.3
	if _shoots_up(id) and not sp.any(func(e): return _shoots_up(e.id)): v += 0.1
	if not r.pool.any(func(e): return e.id == id):   # another copy counts for no bonus
		var c := _counts(r)
		for t in [d.faction, d.element]:
			if int(c.get(t, 0)) + 1 in STEPS: v += 0.05
	return v

# the best of these [{id, roll}]: its place in the list
static func _best(r: Dictionary, of: Array) -> int:
	var w := of.map(func(x): return worth(r, x.id, x.get("roll")))
	return w.find(w.max())

# a relic, for the buildings they have: one that completes a bonus, then the one for the most buildings
static func relic(r: Dictionary, ids: Array) -> int:
	var c := _counts(r)
	var w := ids.map(func(id):
		var x: Dictionary = Run.RELIC(id)
		if x.get("tag"): return (10 if int(c.get(x.tag, 0)) + 1 in STEPS else 0) + int(c.get(x.tag, 0))
		return 3 if Run.relicWeight(r, x) > 0 else 0)
	return w.find(w.max())

# which building the upgrade on offer does most for: the strongest of those that send units, with a big gain before a small one
static func upgrade(r: Dictionary):
	var can := Run.upgradable(r)
	if can.is_empty(): return null
	var w := can.map(func(key):
		var e: Dictionary = Run.entry(r, key)
		return (1.0 if Run.isSpawner(e.id) else 0.0) + rate(e.id) + 0.5 * (_roll(Run.upgraded(r, e).get("roll")) - _roll(e.get("roll"))))
	return can[w.find(w.max())]

# one choice of the run's own part; false when there is nothing to choose
static func step(r: Dictionary) -> bool:
	match r.phase:
		"reward": return _reward(r)
		"start-shop": return _start(r)
		"shop": return _market(r)
		"event": return _event(r)
		"upgrade":
			var k = upgrade(r)
			return k != null and Run.upgradeNode(r, k) or Run.leave(r)
		"camp":   # a life for the team while one is missing
			if Run.campOptions(r).life: return Run.campChoose(r, "life")
			var k = upgrade(r)
			return k != null and Run.campChoose(r, "upgrade", k) or Run.campChoose(r, "shop")
	return false

# the boon they have least of
static func boon(r: Dictionary, ids: Array) -> int:
	var w := ids.map(func(id): return int(r.get("boons", {}).get(id, 0)))
	return w.find(w.min())

static func _reward(r: Dictionary) -> bool:
	var o = r.offer
	if o != null and o.get("boons") != null: return Run.pick(r, "boon", boon(r, o.boons))
	if o != null and o.get("relics") != null and o.relics.size():
		if not Run.pick(r, "relic", relic(r, o.relics)): o.relics = null
		return true
	if o != null and o.get("prize") != null: return Run.pick(r, "prize", _best(r, o.prize)) or Run.pick(r, "prize", -1)
	if o != null and o.buildings.size():
		var i := _best(r, range(o.buildings.size()).map(func(k): return {"id": o.buildings[k], "roll": o.rolls[k] if o.get("rolls") != null else null}))
		if Run.pick(r, "building", i): return true
	if not Run.skip(r): Run.afterOffer(r)   # a full deck: the crowns
	return true

# buildings it can pay for, the best first; the rest of the crowns go into the run
static func _start(r: Dictionary) -> bool:
	while _buy(r, -INF, not Run.hasSpawner(r)): pass
	return Run.leave(r)

# the best building on sale worth more than `above`; true when it bought one
static func _buy(r: Dictionary, above: float, spawner := false) -> bool:
	var it: Array = r.shop.items
	var can := range(it.size()).filter(func(i): return it[i].kind == "building" and Run.buyBlock(r, i) == "" and (not spawner or Run.isSpawner(it[i].id)))
	if can.is_empty(): return false
	var i: int = can[_best(r, can.map(func(k): return it[k]))]
	return worth(r, it[i].id, it[i].get("roll")) > above and Run.shopBuy(r, i)

static func _market(r: Dictionary) -> bool:
	var it: Array = r.shop.items
	var dear := func(x): return x.kind == "building" and not x.sold and worth(r, x.id, x.get("roll")) > GOOD
	for i in it.size():   # a place in the deck, when there is a good building to put in it
		if it[i].kind == "slot" and Run.deckFull(r) and it.any(func(x): return dear.call(x) and x.price + it[i].price <= r.crowns): Run.shopBuy(r, i)
	while _buy(r, GOOD): pass
	for i in it.size():
		if it[i].kind == "relic" and Run.RELIC(it[i].id).get("tag") and int(_counts(r).get(Run.RELIC(it[i].id).tag, 0)) + 1 in STEPS and Run.buyBlock(r, i) == "": Run.shopBuy(r, i)
	for i in it.size():
		if it[i].kind == "boon" and Run.buyBlock(r, i) == "": Run.shopBuy(r, i)
	return Run.leave(r)

static func _event(r: Dictionary) -> bool:
	var ev = r.event
	if ev != null and ev.kind == "upgrade":
		var k = upgrade(r)
		if k != null and Run.eventChoose(r, {"key": k}): return true
	if ev != null and ev.kind == "retag":   # only when it completes a bonus and none is lost
		var n := func(p: Array): return Sim.tagCounts(p.map(func(e): return Run.defFor(e)), Run.tagBonus(r)).values().reduce(func(t, c): return t + STEPS.filter(func(s): return c >= s).size(), 0)
		var now: int = n.call(r.pool)
		var c := _counts(r)
		for e in r.pool:
			for tag in ev.tags:
				if not int(c.get(tag, 0)) + 1 in STEPS or tag in [e.faction, e.element] or e.element == GD.AETHER: continue
				var turned: Array = r.pool.map(func(x): return x if not is_same(x, e) else x.merged({("faction" if tag in GD.FACTIONS else "element"): tag}, true))
				if n.call(turned) > now and Run.eventChoose(r, {"key": e.key, "tag": tag}): return true
	return Run.leave(r)   # a dare, the Hollow Star and the Alchemist's Vat cost something for good or risk a life: theirs to choose
