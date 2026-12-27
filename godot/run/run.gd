# Tug of War: the run layer (map, offers, rewards, shop, events, upgrade node, lives, crowns, enemies per node).
# The run is a plain Dictionary that saves as JSON. The same seed and the same choices always make the same run, so sorts go
# through Sim.ssort (stable) and building definitions are compared with is_same(). godot/tests/run_test.gd plays whole runs.
extends RefCounted

const GD := preload("res://godot/sim/game_data.gd")
const Sim := preload("res://godot/sim/sim.gd")
const M32 := 0xFFFFFFFF

static func CFG() -> Dictionary:
	GD.ensure()
	return GD.RUN.RUN_CFG
static func NAMES() -> Dictionary:
	return GD.RUN.NAMES
static func RELICS() -> Array:
	return GD.RUN.RELICS
static func RELIC(id):
	for r in GD.RUN.RELICS:
		if r.id == id:
			return r
	return null
static func BASE(id):
	return GD.DEF.get(id) if GD.DEF.has(id) and not GD.DEF[id].has("base") else _base_lookup(id)
static func _base_lookup(id):
	for b in GD.BUILDINGS + GD.COMMANDER_BUILDINGS + GD.UNIQUE_BUILDINGS:
		if b.id == id:
			return b
	return null

# numbers as people write them: 25 not 25.0
static func jstr(v) -> String:
	if typeof(v) == TYPE_FLOAT and v == floorf(v) and absf(v) < 1e15:
		return str(int(v))
	return str(v)

static func to_i32(x: int) -> int:
	x &= M32
	return x - 0x100000000 if x >= 0x80000000 else x

# ---- rng: the state is a signed 32-bit number on the run ----
static func rnd(run: Dictionary) -> float:
	var a = to_i32(int(run.rng))
	a = to_i32(a + 0x6D2B79F5)
	run.rng = a
	var u = a & M32
	var t = Sim.Rng.imul(u ^ (u >> 15), 1 | u)
	t = ((t + Sim.Rng.imul(t ^ (t >> 7), 61 | t)) & M32) ^ t
	return float((t ^ (t >> 14)) & M32) / 4294967296.0

static func ri(run: Dictionary, n) -> int:
	return int(floorf(rnd(run) * float(n)))

static func shuffle(run: Dictionary, src: Array) -> Array:
	var a = src.duplicate()
	var i = a.size() - 1
	while i > 0:
		var j = ri(run, i + 1)
		var t = a[i]; a[i] = a[j]; a[j] = t
		i -= 1
	return a

static func pickWeighted(run: Dictionary, items: Array, w: Callable):
	var tot = 0.0
	for x in items:
		tot += float(w.call(x))
	if tot <= 0:
		return items[ri(run, items.size())]
	var r = rnd(run) * tot
	for x in items:
		r -= float(w.call(x))
		if r < 0:
			return x
	return items[items.size() - 1]

static func drawWeighted(run: Dictionary, items: Array, n: int, w: Callable) -> Array:
	var left = items.duplicate()
	var out = []
	while out.size() < n and left.size():
		var x = pickWeighted(run, left, w)
		out.append(x)
		left.remove_at(_index_same(left, x))
	return out

static func _index_same(arr: Array, x) -> int:
	for i in arr.size():
		if is_same(arr[i], x) or (typeof(x) == TYPE_STRING and arr[i] == x):
			return i
	return -1

static func log_(run: Dictionary, s: String) -> void:
	run.log.append(s)
	if run.log.size() > 60:
		run.log.pop_front()

# ---- pool and variants ----
static func entry(run: Dictionary, key):
	for e in run.pool:
		if e.key == key:
			return e
	return null

# pool buildings an upgrade between battles can go to: all but those with a roll of the top rank
static func upgradable(run: Dictionary) -> Array:
	return run.pool.filter(func(e): return canUpgrade(e) or levelsUp(run, e)).map(func(e): return e.key)
static func canUpgrade(e) -> bool:
	return not isUnique(e.id) and rollRank(wholeRoll(e)) < CFG().rollRanks.size() - 1
# in an Endless run an upgrade never goes to waste: a building with the top roll starts every battle one level higher instead (e.head)
static func levelsUp(run: Dictionary, e) -> bool:
	return endless(run) and not isUnique(e.id) and not canUpgrade(e)

# every entry is one copy, with its own tags and stat roll; the same building can be owned more than once. head is only above 0
# in an Endless run (levelsUp) and in one saved before 2026-12-24, when an upgrade between battles was a level at the start of each: those levels stay.
# null when the deck is full; with `out` (a pool key) that building is then sold for it.
static func addToPool(run: Dictionary, id, roll = null, out = null):
	var b = BASE(id)
	if b == null:
		return null
	if deckFull(run):   # one more than it holds, since Dead Weight can come in the middle of an Endless run: one for one still goes
		if out == null or not canSwap(run, out, id): return null
		_sell(run, out)
	var e = {"key": "k" + jstr(run.nextKey), "id": id, "head": 0, "faction": b.faction, "element": GD.AETHER if isAether(roll) else b.element}
	if hasRoll(roll):
		e.roll = roll.slice(0, 2)
	if traitOf(roll) != "": e.trait = traitOf(roll)
	run.nextKey += 1
	run.pool.append(e)
	tune(run)
	return e

# ---- unique buildings (Evan, 2026-12-24: "I also like the idea of having rare unique buildings like in Diablo or path of exile"): each
# changes a rule and has a catch, so it suits some decks and not others. They have no stat roll and can't be upgraded between battles.
# About 2 runs in 3 (uniqueChance) hold one, picked by the run's seed alone, so nothing else a seed brings changes. It lies in the first
# market or elite reward you come to; from floor uniqueFrom on it may turn up in any other battle's (uniqueLate), and the mid-run
# boss has it if nothing else did. run.unique is the one you were offered, taken or not ----
static func isUnique(id) -> bool:
	var b = BASE(id)
	return b != null and b.get("unique", false)

static func uniqueOf(run: Dictionary) -> String:
	var r := Sim.Rng.new(mapSeed(run) ^ 0x5A17)
	var of: Array = GD.UNIQUE_BUILDINGS.filter(func(b): return not run.get("uniquesMet", []).has(b.id))   # an Endless run's earlier loops had those
	if r.next() >= float(CFG().uniqueChance) or of.is_empty(): return ""
	return of[int(r.next() * of.size())].id

# puts the run's unique in one place of the reward or market just drawn, when it is time; o.unique is that place
static func _hideUnique(run: Dictionary, o: Dictionary, sure: bool) -> void:
	var n = node(run, run.at)
	var id := uniqueOf(run)
	if id == "" or run.get("unique") != null or n == null or int(n.floor) > planOf(run).find("midboss"): return
	var r := Sim.Rng.new(mapSeed(run) ^ (0x71B3 + 977 * int(n.floor)))
	if not sure and (int(n.floor) < int(CFG().uniqueFrom) or r.next() >= float(CFG().uniqueLate)): return
	if o.has("items"):
		var free: Array = range(o.items.size()).filter(func(i): return o.items[i].kind == "building" and not o.items[i].get("cheap", false))
		if free.is_empty(): return
		o.unique = free[int(r.next() * free.size())]
		o.items[o.unique].merge({"id": id, "price": priceOf(id), "roll": null}, true)
	else:
		if o.buildings.is_empty(): return
		var free := range(o.buildings.size())
		var own := _ownCopies(run, o.kind)   # Pell: never in place of the only copy (_offerCopy)
		if o.buildings.filter(func(x): return own.has(x)).size() == 1: free = free.filter(func(i): return not own.has(o.buildings[i]))
		o.unique = free[int(r.next() * free.size())]
		o.buildings[o.unique] = id
		o.rolls[o.unique] = null
	run.unique = id

# ---- stat rolls: percent, one of the rollSteps steps up or down to rollMax (rollAt); [health, damage] for a spawner; an aura's two are averaged. On an offer a third
# number, 1, marks the rare building that comes as Aether; once yours, that is its element and the roll is two numbers. A fourth
# is the id of the trait it was found with (RUN.TRAITS); once yours, that is the copy's `trait` ----
static func hasRoll(roll) -> bool:
	return typeof(roll) == TYPE_ARRAY and roll.slice(0, 2).any(func(x): return int(x) != 0)

static func isAether(roll) -> bool:
	return typeof(roll) == TYPE_ARRAY and roll.size() > 2 and int(roll[2]) == 1

# ---- traits (the critic's pick from the loot research, 2026-12-24; the numbers are placeholders): one special on a building's units.
# A trait or a high roll, never both: a building found with one rolls RUN_CFG.traitRank at best. An upgrade can raise it later ----
static func TRAITS() -> Array:
	return GD.RUN.TRAITS

static func TRAIT(id):
	for t in GD.RUN.TRAITS:
		if t.id == id: return t
	return null

static func traitOf(roll) -> String:
	return str(roll[3]) if typeof(roll) == TYPE_ARRAY and roll.size() > 3 else ""

# the traits this building can be found with: none for one that sends no units or is unique
static func traitsFor(id) -> Array:
	var b = BASE(id)
	if b == null or b.kind != "spawner" or b.get("unique", false): return []
	return GD.RUN.TRAITS.filter(func(t): return not t.never.has(id))

# whether a building can carry this trait at all: Ozrith finds auras with one too, which they pass on to the buildings beside them
static func canCarry(id, trait_id: String) -> bool:
	var b = BASE(id)
	return traitsFor(id).any(func(t): return t.id == trait_id) or (b != null and b.kind == "aura" and not b.get("unique", false) and TRAIT(trait_id) != null)

# the roll brought down to this rank, a step at a time from the better of its two numbers
static func capRoll(roll: Array, rank: int) -> Array:
	var out := roll.duplicate()
	while rollRank(out) > rank:
		var k := 0 if int(out[0]) >= int(out[1]) else 1
		out[k] = rollAt(roundi(int(out[k]) * float(CFG().rollSteps) / float(CFG().rollMax)) - 1)
	return out

# a copy's place between the worst roll (0) and the best (1), and the rank it earns (0 red to 6 holographic); no roll is an average one
static func rollScore(roll) -> float:
	var m := float(CFG().rollMax)
	return (int(roll[0]) + int(roll[1]) + 2 * m) / (4 * m) if hasRoll(roll) and m > 0 else 0.5

static func _rankAt(score: float) -> int:
	var k := 0
	var rr: Array = CFG().rollRanks
	for i in rr.size():
		if score >= float(rr[i].at) - 1e-9: k = i
	return k

static func rollRank(roll) -> int:
	return _rankAt(rollScore(roll))

# the rank of one number on the card by its own roll; the top rank belongs to a whole copy, so one perfect number shows as orange
static func statRank(x) -> int:
	var m := float(CFG().rollMax)
	return mini(CFG().rollRanks.size() - 2, _rankAt((int(x) + m) / (2 * m) if m > 0 else 0.5))

# a building on offer, as it would be with the roll it is offered with
static func offerDef(id: String, roll = null):
	var b = BASE(id)
	return defFor({"id": id, "faction": b.faction, "element": GD.AETHER if isAether(roll) else b.element, "roll": roll, "trait": traitOf(roll)})

# the percent of each step from -rollSteps (the worst) to rollSteps (the best). As many steps as when rolls went to 40% (until
# 2026-12-25), so every colour turns up as often as it did and a seed offers the same colours
static func rollAt(step: int) -> int:
	return roundi(step * float(CFG().rollMax) / float(CFG().rollSteps))

static func isStep(x: int) -> bool:
	var m := float(CFG().rollMax)
	return x == 0 if m <= 0 else absf(x) <= m and rollAt(roundi(x * float(CFG().rollSteps) / m)) == x

# the roll of a building on offer. id: the building, which decides the traits it can have (none without it); a unique one has no roll
static func rollFor(run: Dictionary, id = null):
	var C = CFG()
	var n := int(C.rollSteps)
	var out = []
	for k in 2:
		out.append(rollAt(ri(run, 2 * n + 1) - n))
	# drawn from where the run's own numbers stand without moving them on, so a seed's run is otherwise the one it was before Aether
	var aether: bool = Sim.Rng.new(to_i32(int(run.rng)) ^ 0x41E7).next() < float(C.aetherChance)
	# the same way, so a seed's run is otherwise the one it was before traits
	var can := traitsFor(id) if id != null else []
	var traited: bool = commander(run) != null and Sim.truthy(commander(run).v.get("traited"))   # Ozrith: always one, whatever it rolled, also as Aether, and on auras too
	if traited and id != null: can = TRAITS().filter(func(t): return canCarry(id, t.id))
	var g := Sim.Rng.new(to_i32(int(run.rng)) ^ 0x7A17)
	if can.size() and (not aether and g.next() < float(C.traitChance) or traited):
		var t: Dictionary = can[int(g.next() * can.size())]
		out = (out if traited else capRoll(out, int(C.traitRank))) + [int(aether), t.id]
	elif aether: out.append(1)
	return null if isUnique(id) else out

# the least rank an upgrade between battles gives this roll
static func upgradeRank(e: Dictionary) -> int:
	return betterRolls(e).map(rollRank).min()

# the roll of one of your buildings, with the health it gave to the Hollow Star
static func wholeRoll(e: Dictionary) -> Array:
	var roll = e.get("roll")
	return [int(roll[0]) + int(e.get("lost", 0)), int(roll[1])] if hasRoll(roll) else [int(e.get("lost", 0)), 0]

# every roll an upgrade can give this one, each as likely as the next: better by upgradeRanks colours, and neither of its two numbers lower
# than it was (Evan, 2026-12-26: "Upgrading a building should never cause one of its stats to decrease. The original stats need to be the
# minimum"). What it gave to the Hollow Star stays gone
static func betterRolls(e: Dictionary) -> Array:
	var was := wholeRoll(e)
	var need := mini(CFG().rollRanks.size() - 1, rollRank(was) + int(CFG().upgradeRanks))
	var n := int(CFG().rollSteps)
	var all := range(-n, n + 1).map(rollAt)
	var out := []
	for a in all:
		for b in all:
			if a >= was[0] and b >= was[1] and rollRank([a, b]) >= need: out.append([a - int(e.get("lost", 0)), b])
	return out

static func rollAll(run: Dictionary, ids: Array) -> Array:
	return ids.map(func(id): return rollFor(run, id))

static func applyRoll(d: Dictionary, roll: Array) -> void:
	if d.get("unit") != null:
		d.unit = d.unit.duplicate()
		d.unit.hp = float(d.unit.hp) * (100 + int(roll[0])) / 100
		d.unit.dmg = float(d.unit.dmg) * (100 + int(roll[1])) / 100
	else:
		d.supRoll = (200.0 + int(roll[0]) + int(roll[1])) / 200
	d.roll = roll.duplicate()

# a roll read back from a battle id: null when it isn't one this building could have rolled
static func readRoll(text: String):
	var parts := text.split("_")
	if parts.size() != 2:
		return null
	var out = []
	for p in parts:
		# health can lie lower: the Hollow Star takes some
		if not p.is_valid_int() or str(int(p)) != p or not isStep(int(p)) and not (out.is_empty() and isStep(int(p) + starCost())):
			return null
		out.append(int(p))
	return out

# `copy` (2, 3, ...) tells apart copies in one battle that are otherwise the same, since each copy is placed once
static func defFor(e, copy: int = 0):
	var base = BASE(e.id)
	if base == null:
		return null
	var roll = e.get("roll")
	var rolled := hasRoll(roll)
	var nth := copy if copy > 1 else 0
	var trait_id := str(e.get("trait", ""))
	if e.faction == base.faction and e.element == base.element and not rolled and not nth and trait_id == "":
		return base
	var parts = [base.id, "-", e.faction, e.element]
	if rolled or nth or trait_id != "":
		parts.append("_".join(roll.slice(0, 2).map(func(x): return str(int(x)))) if rolled else "")
	if nth or trait_id != "":
		parts.append(str(nth) if nth else "")
	if trait_id != "":
		parts.append(trait_id)
	if e.get("vat", false): parts.append("v")
	var id = "#".join(parts)
	if GD.DEF.has(id):
		return GD.DEF[id]
	var d: Dictionary = base.duplicate()
	d.id = id
	d.base = base.id
	d.faction = e.faction
	d.element = e.element
	if rolled:
		applyRoll(d, roll.slice(0, 2))
	if trait_id != "":
		d.trait = trait_id
		if d.get("unit") != null: d.unit = d.unit.merged({"traits": d.unit.traits.merged(TRAIT(trait_id).gives, true)}, true)
	if e.get("vat", false):   # on top of its roll, whatever that is or becomes
		d.vat = vatLeft()
		d.unit = d.unit.merged({"hp": float(d.unit.hp) * (100 - int(GD.RUN.VAT.health)) / 100}, true)
	GD.DEF[id] = d
	return d

# ---- commanders (RUN.COMMANDERS) ----
# run.commander is the id of the one who leads the run; runs from before there were any, and training runs, have none.
static func COMMANDERS() -> Array:
	return GD.RUN.COMMANDERS

static func commander(run: Dictionary):
	return GD.commander(run.get("commander"))

# levels every building arrives higher by
static func arriveUp(run: Dictionary) -> int:
	var c = commander(run)
	return int(c.v.get("levels", 0)) if c != null else 0

# the Singing Spire is of the element you own most of, as Ilvane's tower will be when a battle begins; a relic's one more counts too
static func tune(run: Dictionary) -> void:
	for e in run.pool:
		if Sim.sings(BASE(e.id)): e.element = Sim.mostElement(run.pool.map(func(x): return defFor(x)), tagBonus(run))

# Ilvane at a market: one building there becomes of another element
static func canRetune(run: Dictionary, i: int, key = null, element = null) -> bool:
	var it = run.shop.items[i] if run.phase == "shop" and run.get("shop") != null and i >= 0 and i < run.shop.items.size() else null
	if it == null or it.kind != "retune" or it.sold or run.crowns < it.price: return false
	if key == null: return true
	var e = entry(run, key)
	return e != null and not Sim.sings(BASE(e.id)) and (element == null or GD.ELEMENTS.has(element) and element != e.element)

static func shopRetune(run: Dictionary, i: int, key, element) -> bool:
	if key == null or element == null or not canRetune(run, i, key, element): return false
	var e = entry(run, key)
	log_(run, BASE(e.id).name + " is now " + element + " instead of " + e.element + ".")
	e.element = element
	run.crowns -= run.shop.items[i].price
	run.shop.items[i].sold = true
	tune(run)
	return true

# the battle definitions of the copies brought, each one its own
static func battleDefs(entries: Array) -> Array:
	var seen = {}
	var out = []
	for e in entries:
		var id = defFor(e).id
		seen[id] = seen.get(id, 0) + 1
		out.append(defFor(e, seen[id]))
	return out

static func defForId(id):
	if GD.DEF.has(id):
		return GD.DEF[id]
	var parts = str(id).split("#")
	if parts.size() < 4:
		return null
	var base = parts[0]
	var up = parts[1]
	var faction = parts[2]
	var element = parts[3]
	if BASE(base) == null or not GD.FACTIONS.has(faction) or not (GD.ELEMENTS.has(element) or element == GD.AETHER) or (up != "-" and up != "A" and up != "B"):
		return null
	var roll = null
	if parts.size() > 4 and parts[4] != "":
		roll = readRoll(parts[4])
		if roll == null:
			return null
	var copy := 0
	if parts.size() > 5 and parts[5] != "":
		if not parts[5].is_valid_int() or int(parts[5]) < 2 or int(parts[5]) > 99:
			return null
		copy = int(parts[5])
	var trait_id: String = parts[6] if parts.size() > 6 else ""
	if trait_id != "" and not canCarry(base, trait_id):
		return null
	var vat: bool = parts.size() > 7   # only the Alchemist's Vat writes there, with a trait it can give
	if vat and (parts[7] != "v" or parts.size() > 8 or not traitsFor(base).any(func(t): return t.id == trait_id)):
		return null
	var d = defFor({"id": base, "faction": faction, "element": element, "roll": roll, "trait": trait_id, "vat": vat}, copy)
	if d != null and d.id != id:
		GD.DEF[id] = d
	return d

static func headOf(e) -> int:
	return int(e.head) if e != null and Sim.truthy(e.get("head")) else 0

# an event of game_data.json RUN.EVENTS
static func EVENT(id):
	for e in GD.RUN.EVENTS:
		if e.id == id:
			return e
	return null

const ONE_OF := {"Humans": "Human", "Elves": "Elf", "Dwarves": "Dwarf", "Orcs": "Orc", "Demons": "Demon"}   # a faction's name before "building" or "units"
static func describeRelic(id) -> String:
	var r = RELIC(id)
	if r == null:
		return ""
	if r.get("rule"):
		return r.name + ": " + r.text
	return r.name + ": counts as 1 " + ONE_OF.get(r.tag, r.tag) + " building."

# the same without its name, as a sentence
static func relicRule(id) -> String:
	var r = RELIC(id)
	var t := describeRelic(id).trim_prefix(r.name + ": ") if r != null else ""
	return t.left(1).to_upper() + t.substr(1)

static func priceOf(id) -> float:
	return float(CFG().price[BASE(id).rarity])

static func sellValue(run: Dictionary, key) -> float:
	var e = entry(run, key)
	return floorf(priceOf(e.id) * float(CFG().sellPct)) if e != null else 0.0

# ---- map ----
static func nodeType(run: Dictionary, kind: String, f: int) -> String:
	var C = CFG()
	var battle = func() -> String:
		var chance := float(C.eliteChance)
		if loopOf(run) > 1: chance = maxf(chance, minf(float(ENDLESS().eliteMost), chance + float(ENDLESS().eliteStep) * (loopOf(run) - 1)))
		return "elite" if (f >= int(C.eliteFrom) and rnd(run) < chance) else "battle"
	var other = func() -> String:
		var w: Dictionary = C.otherWeights
		return pickWeighted(run, w.keys(), func(k): return w[k])
	if kind == "boss" or kind == "midboss" or kind == "camp":
		return kind
	if kind == "battle":
		return battle.call()
	if kind == "other":
		return other.call()
	return battle.call() if rnd(run) < float(C.mixedBattleChance) else other.call()

# single stops: the bosses and the rest sites right below them (nothing can fork into them); judged by the floor, since a
# rest site in a row of other stops is no single stop
const SINGLE := {"boss": 1, "midboss": 1, "camp": 1}
static func isSingle(n) -> bool:
	return n != null and SINGLE.has(CFG().floorPlan[int(n.floor)])
static func isFight(n) -> bool:
	return n != null and (n.type == "battle" or n.type == "elite" or n.type == "midboss" or n.type == "boss")
# a stop reached by a single road that also leaves by a single road, unless that second road goes into a single stop
static func gapAt(byId: Dictionary, n):
	if n.next.size() != 1:
		return null
	var m = byId[int(n.next[0])]
	return m if m.next.size() == 1 and not isSingle(byId[int(m.next[0])]) else null

static func _byId(floors: Array) -> Dictionary:
	var byId = {}
	for r in floors:
		for n in r:
			byId[int(n.id)] = n
	return byId

static func _idx(arr: Array, x) -> int:
	for i in arr.size():
		if is_same(arr[i], x):
			return i
	return -1

static func ensureForks(floors: Array) -> void:
	var byId = _byId(floors)
	var crosses = func(A: Array, B: Array, i: int, k: int) -> bool:
		for i2 in A.size():
			if i2 == i:
				continue
			for id in A[i2].next:
				var k2 = _idx(B, byId[int(id)])
				if (i - i2) * (k - k2) < 0:
					return true
		return false
	var addFork = func(f: int, n: Dictionary) -> bool:
		if f + 1 >= floors.size():
			return false
		var A: Array = floors[f]
		var B: Array = floors[f + 1]
		if B.size() < 2:
			return false
		var i = _idx(A, n)
		var k = _idx(B, byId[int(n.next[0])])
		for k2 in [k + 1, k - 1]:
			if k2 >= 0 and k2 < B.size() and not crosses.call(A, B, i, k2):
				n.next.append(B[k2].id)
				n.next = Sim.ssort(n.next, func(x, y): return _idx(B, byId[int(x)]) - _idx(B, byId[int(y)]))
				return true
		return false
	for f in range(0, floors.size() - 2):
		for n in floors[f]:
			var m = gapAt(byId, n)
			if m == null:
				continue
			if not addFork.call(f, n):
				addFork.call(f + 1, m)

static func makeMap(run: Dictionary) -> Dictionary:
	var C = CFG()
	var floors = []
	var id = 0
	var plan: Array = C.floorPlan
	for f in plan.size():
		var kind: String = plan[f]
		var w: int = 1 if SINGLE.has(kind) else int(C.widthMin) + ri(run, int(C.widthMax) - int(C.widthMin) + 1)
		var row = []
		for c in w:
			row.append({"id": id, "floor": f, "col": c, "type": nodeType(run, kind, f), "next": []})
			id += 1
		floors.append(row)
	sideCamps(run, floors)
	var best = null
	for tries in 400:
		for r in floors:
			for n in r:
				n.next = []
		layRoads(run, floors, float(GD.RUN.MAP_STRAIGHT) if tries < 20 else 0.5)
		ensureForks(floors)
		var gaps = forkGaps(floors)
		if best == null or gaps < best.gaps:
			var nx = []
			for r in floors:
				var rr = []
				for n in r:
					rr.append(n.next.duplicate())
				nx.append(rr)
			best = {"gaps": gaps, "next": nx}
		if not gaps:
			break
	for f in floors.size():
		for c in floors[f].size():
			floors[f][c].next = best.next[f][c]
	for row in floors:
		for n in row:
			if isFight(n):
				n.enemy = makeEnemy(run, n)
	# the mid-run boss's rule: one of the boss rules, never the final boss's, picked from its own enemy seed
	var flat = []
	for row in floors:
		flat.append_array(row)
	var boss = null
	for n in flat:
		if n.type == "boss":
			boss = n; break
	var others = GD.RUN.BOSS_RULES.filter(func(rr): return boss == null or rr.id != boss.enemy.rule)
	for n in flat:
		if n.type == "midboss" and others.size():
			n.enemy.rule = others[int(n.enemy.seed) % others.size()].id
	Sim.Twists.deal(mapSeed(run), floors, loopOf(run) > 1)
	provingGround(run, floors)
	return {"floors": floors}

# the Challenge (Evan, 2026-12-23: "Yes, build it"): one event stop between the two bosses is a dare the map names from the
# start, on n.dare. There is a stop before it from which another road leaves, so it can be passed by. When a map has no such
# event, a market or an anvil makes room for one. The picks have their own numbers, so the rest of the run stays what its seed
# makes it. Co-op calls it again for the team, which only meets the dares about your own deck.
static func provingGround(run: Dictionary, floors: Array) -> void:
	if not GD.RUN.PROVING.on: return
	var can := []
	for f in range(planOf(run).find("midboss") + 1, floors.size() - 1):
		for n in floors[f]:
			n.erase("dare")
			if floors[f - 1].any(func(p): return p.next.size() > 1 and _has_num(p.next, n.id)): can.append(n)
	var spots := can.filter(func(n): return n.type == "event")
	if spots.is_empty(): spots = can.filter(func(n): return n.type == "shop" or n.type == "upgrade")
	if spots.is_empty(): return
	var rng = run.rng
	run.rng = to_i32(mapSeed(run) ^ 0x3c6ef372)
	var n: Dictionary = spots[ri(run, spots.size())]
	var w: Dictionary = CFG().eventWeights
	var elites := _nextFights(floors, n).all(func(x): return x.type == "elite")
	var ids: Array = GD.RUN.EVENTS.map(func(e): return e.id).filter(func(id):
		return float(w.get(id, 0)) > 0 and not (id == "gauntlet" and elites) and meant(run, id))
	if ids.size():
		n.type = "event"
		n.dare = pickWeighted(run, ids, func(k): return w[k])
	run.rng = rng

# the stops of the next battle on every way from this one
static func _nextFights(floors: Array, n: Dictionary) -> Array:
	var byId := _byId(floors)
	var at: Array = n.next.map(func(id): return byId[int(id)])
	var out := []
	while at.size():
		var next := []
		for x in at:
			if isFight(x): out.append(x)
			else: next.append_array(x.next.map(func(id): return byId[int(id)]))
		at = next
	return out

# the dare the Challenge holds: no other event of the run offers it
static func provingDare(run: Dictionary) -> String:
	for row in run.map.floors:
		for n in row:
			if n.has("dare"): return n.dare
	return ""

# a third rest site (Evan, 2026-12-21): one stop on a floor of act two that isn't all battles is a rest site too, so the paths
# through it have three (the two below the bosses are on every path)
static func sideCamps(run: Dictionary, floors: Array) -> void:
	var plan: Array = CFG().floorPlan
	var free = []
	for f in range(plan.find("midboss") + 1, plan.size()):
		if plan[f] == "other" or plan[f] == "mixed":
			free.append(f)
	for f in shuffle(run, free).slice(0, int(CFG().sideCamps)):
		floors[int(f)][ri(run, floors[int(f)].size())].type = "camp"

static func forkGaps(floors: Array) -> int:
	var byId = _byId(floors)
	var g = 0
	for f in range(0, floors.size() - 2):
		for n in floors[f]:
			if gapAt(byId, n) != null:
				g += 1
	return g

static func layRoads(run: Dictionary, floors: Array, straight: float) -> void:
	for f in floors.size() - 1:
		var A: Array = floors[f]
		var B: Array = floors[f + 1]
		var st = {"i": 0, "j": 0}
		var link = func():
			var a: Dictionary = A[st.i]
			if not a.next.has(B[st.j].id):
				a.next.append(B[st.j].id)
		link.call()
		while st.i < A.size() - 1 or st.j < B.size() - 1:
			if st.i == A.size() - 1:
				st.j += 1
			elif st.j == B.size() - 1:
				st.i += 1
			else:
				var r = rnd(run)
				if A[st.i].next.size() >= 2 or r < straight:
					st.i += 1; st.j += 1
				elif r < (1 + straight) / 2:
					st.i += 1
				else:
					st.j += 1
			link.call()

static func bossRule(id):
	for r in GD.RUN.BOSS_RULES:
		if r.id == id:
			return r
	return null

# the twist a stop's battle is fought under, or null (none while an Echo stands there)
static func twist(n: Dictionary):
	return Sim.Twists.info(n.enemy.get("modifier")) if n.get("enemy") != null and n.get("echo") == null else null

# ---- difficulty tiers (Evan: ascension style, one new rule per tier, and they stack). run.tier 0 is the normal game;
# tier n has the first n rules of RUN.TIERS. What a rule needs is with it there.
static func TIERS() -> Array:
	GD.ensure()
	return GD.RUN.TIERS
static func tierOf(run: Dictionary) -> int:
	return clampi(int(Sim.orf(run.get("tier"), 0.0)), 0, TIERS().size())
# how much more damage and health a stop's enemy units have on the run's tier (Evan, 2026-12-26: "Yes, stronger each tier"): CFG.tierFoe for
# each tier, only `early` of it before the mid-run boss, and nothing at the last boss. {} without a tier: a normal, an Endless or a co-op run
static func tierFoe(run: Dictionary, n: Dictionary) -> Dictionary:
	if tierOf(run) == 0 or endless(run) or n.type == "boss": return {}
	var F: Dictionary = CFG().tierFoe
	var k: float = tierOf(run) * (float(F.early) if int(n.floor) < planOf(run).find("midboss") else 1.0)
	return {"dmg": float(F.dmg) * k, "hp": float(F.hp) * k}
# the same in words: on the Commander screen and at the end of a run; and all of it, on the mark on the run's bar
static func tierFoeText(tier: int, all := false) -> String:
	if tier == 0: return ""
	var F: Dictionary = CFG().tierFoe
	return "Enemies: +%d%% damage, +%d%% health" % [roundi(float(F.dmg) * tier * 100), roundi(float(F.hp) * tier * 100)] + (". Half before the mid-run boss, none at the last boss." if all else "")
# the rules a run is under: its tier's, or in an Endless run one more for every loop behind you (RUN.ENDLESS)
static func tierRules(run: Dictionary) -> Array:
	if not endless(run): return TIERS().slice(0, tierOf(run))
	return ENDLESS()["teamRules" if run.get("team", false) else "rules"].slice(0, loopOf(run) - 1).map(tierById)
static func tierById(id: String):
	for t in TIERS():
		if t.id == id: return t
	return null
# the one of these with this id when the run has it, else null
static func tierRule(run: Dictionary, id: String):
	for t in tierRules(run):
		if t.id == id: return t
	return null

# ---- Endless (Evan, 2026-12-25: "Make an infinite run mode where it gets harder and harder until the player loses"; the rest is
# Claude's, docs/run-layer.md "Endless"). run.endless marks such a run, and run.loop counts its maps from 1. The first is a normal
# run's. After its last boss comes another map of the same kinds of stops, and so on until no life is left. An enemy's strength is
# the normal run's, counted on past its last boss (loopSteps), times ENDLESS.grow for every stop after that. ----
static func ENDLESS() -> Dictionary:
	GD.ensure()
	return GD.RUN.ENDLESS
static func endless(run: Dictionary) -> bool:
	return Sim.truthy(run.get("endless"))
static func loopOf(run: Dictionary) -> int:
	return maxi(1, int(run.get("loop", 1))) if endless(run) else 1
# the seed of what a map gets beside the run's own numbers: the run's on its first
static func mapSeed(run: Dictionary) -> int:
	return to_i32(to_i32(int(run.seed)) ^ Sim.Rng.imul(loopOf(run) - 1, 0x9E3779B1))
# a stop's floor, counted from 1 over every map of the run; and the floor you are on, or reached
static func floorNo(run: Dictionary, n) -> int:
	return int(run.get("climbed", 0)) + int(n.floor) + 1
# a stop's place in its run, for the battlefield (battle/lands/ink/deal.gd): the run's own number * 64 + how many stops deep. Looks only. It comes
# from the map, so nothing is saved, and a co-op team has the same one
static func groundOf(run: Dictionary, n) -> int:
	for m in run.map.floors[0]: if m.get("enemy") != null: return (int(m.enemy.seed) & 0xFFFFFF) * 64 + posmod(floorNo(run, n), 64)
	return posmod(floorNo(run, n), 64)
static func floorsReached(run: Dictionary) -> int:
	return int(run.get("climbed", 0)) + run.visited.size()
# how many times as strong the enemies of a stop are as the normal run's: no end to it
static func growth(run: Dictionary, f: int) -> float:
	return pow(1.0 + float(ENDLESS().grow), int(run.get("climbed", 0)) + f - planOf(run).size() + 1) if loopOf(run) > 1 else 1.0
# the climb steps of the maps behind you
static func loopSteps(run: Dictionary) -> int:
	return climb(CFG().floorPlan, CFG().floorPlan.size()) * (loopOf(run) - 1)

# past the last boss: the next map. Co-op gives the whole team one (coop.gd nextLoop), and each player's own part turns here
static func nextLoop(run: Dictionary) -> void:
	turnLoop(run)
	run.map = null
	run.map = makeMap(run)
	_spoils(run)
	log_(run, "Loop %d begins." % loopOf(run))
static func turnLoop(run: Dictionary) -> void:
	run.climbed = int(run.get("climbed", 0)) + run.map.floors.size()
	run.loop = loopOf(run) + 1
	run.at = null
	run.visited = []
	run.dare = null
	run.eventsMet = []
	if run.get("unique") != null:
		run.uniquesMet = run.get("uniquesMet", []) + [run.unique]
		run.erase("unique")

# boons (names and numbers are Claude's): they stack without limit, so there is always something to win and to spend crowns on.
# run.boons is {id: how many}
static func BOONS() -> Array:
	GD.ensure()
	return GD.RUN.BOONS
static func BOON(id):
	for b in BOONS():
		if b.id == id: return b
	return null
static func drawBoons(run: Dictionary, n: int) -> Array:
	return shuffle(run, BOONS().map(func(b): return b.id)).slice(0, n)
static func addBoon(run: Dictionary, id: String) -> void:
	if run.get("boons") == null: run.boons = {}
	run.boons[id] = int(run.boons.get(id, 0)) + 1
static func boonPrice(run: Dictionary) -> float:
	return float(ENDLESS().boonPrice) + float(ENDLESS().boonStep) * int(run.get("boonsBought", 0))
# what they add up to in a battle: {hp, dmg, haste, gold, income}
static func boonSum(run: Dictionary) -> Dictionary:
	var out := {}
	for id in run.get("boons", {}):
		var b = BOON(id)
		if b == null: continue
		for k in b.gives: out[k] = float(out.get(k, 0.0)) + float(b.gives[k]) * int(run.boons[id])
	return out

# the tier's marks on a new run. The map and everything rolled stay what the seed makes them without a tier
static func setTier(run: Dictionary, tier: int) -> void:
	run.tier = tier
	run.tier = tierOf(run)
	_spoils(run)

# Spoils of War: the relic each elite and the mid-run boss still ahead carries. One you got elsewhere meanwhile is no prize, so its
# carrier takes up another that suits it, or none when you have them all; the rest stay as they are
static func _spoils(run: Dictionary) -> void:
	var sp = tierRule(run, "spoils")
	if sp == null: return
	var here = node(run, run.at)
	for row in run.map.floors:
		for n in row:
			if n.type != "elite" and n.type != "midboss" or here != null and int(n.floor) <= int(here.floor): continue
			var has = n.enemy.get("relic")
			if RELIC(has) != null and not run.relics.has(has): continue
			var can: Array = (RELICS().filter(func(r): return n.enemy.factions.has(r.get("tag"))).map(func(r): return r.id) + sp.relics).filter(func(id): return not run.relics.has(id))
			if can.is_empty(): n.enemy.erase("relic")
			else: n.enemy.relic = can[int(n.enemy.seed) % can.size()]

# the boss rules a fight has: its own, and with Twin Crowns every one at the last boss
static func rulesAt(run: Dictionary, n: Dictionary) -> Array:
	if n.get("enemy") == null or n.enemy.get("rule") == null: return []
	if n.type == "boss" and tierRule(run, "twin") != null: return GD.RUN.BOSS_RULES.map(func(r): return r.id)
	return [n.enemy.rule]

# Weary Champions: the building that sits out the next battle (its pool key), or null. Once the others that send units are sold it
# fights after all
static func resting(run: Dictionary):
	var key = run.get("resting")
	return key if entry(run, key) != null and run.pool.any(func(e): return e.key != key and isSpawner(e.id)) else null
# the buildings that may sit out the battle after the one at this stop, by the rules below
static func canTire(run: Dictionary, n: Dictionary) -> Array:
	if tierRule(run, "weary") == null or int(n.floor) < planOf(run).find("midboss"): return []
	return run.pool.filter(func(e): return e.key != resting(run) and BASE(e.id).kind == "spawner" and run.pool.any(func(x): return x.key != e.key and isSpawner(x.id))).map(func(e): return e.key)
# mine: your side when the battle ended. Your last other spawner never leaves you without one
static func _tire(run: Dictionary, n: Dictionary, mine) -> void:
	if tierRule(run, "weary") == null: return
	var brought: Array = run.pool.filter(func(e): return e.key != resting(run))
	run.resting = null
	if mine == null or int(n.floor) < planOf(run).find("midboss"): return
	var defs := battleDefs(brought)
	var top := 0.0
	var key = null
	for i in brought.size():
		if BASE(brought[i].id).kind != "spawner": continue   # a Titan's Cradle rests like any other
		var d := 0.0
		for b in Sim.owned(mine) + ([mine.burnt] if mine.burnt != null else []):   # one you picked up fought too, and so did the one Ashfall took
			if b.def.id == defs[i].id: d += b.counts()[0]   # as the battle report ranks them
		if d > top:
			top = d; key = brought[i].key
	if run.pool.any(func(e): return e.key != key and isSpawner(e.id)): run.resting = key

static func spawnerPower(d: Dictionary) -> float:
	return float(d.unit.n) * sqrt(float(d.unit.hp) * float(d.unit.dmg) / float(d.unit.ivl))

static func _stage_for(f: int) -> Dictionary:
	for s in CFG().stages:
		if f <= int(s.toFloor):
			return s
	return CFG().stages[-1]   # a far loop of an Endless run

# what each floor of this run's own map holds. A run saved before the map got shorter (Evan, 2026-12-24) keeps its longer one,
# so ask this and not CFG().floorPlan about a run under way; there a floor of several stops is just "other"
static func planOf(run: Dictionary) -> Array:
	if run.get("map") == null: return CFG().floorPlan
	return run.map.floors.map(func(row): return row[0].type if row.size() == 1 else "other")

# the floor number an enemy's strength is worked out from: camp floors don't count
static func climb(plan: Array, f: int) -> int:
	var n = 0
	for i in mini(f, plan.size()):
		if plan[i] == "camp":
			n += 1
	return f - n

static func makeEnemy(run: Dictionary, node: Dictionary) -> Dictionary:
	var C = CFG()
	var plan := planOf(run)
	var mid := plan.find("midboss")
	var loop := loopOf(run)
	var f: int = climb(plan, int(node.floor)) + loopSteps(run)
	var st: Dictionary = C.boss if node.type == "boss" else (C.midboss if node.type == "midboss" else (C.elite if node.type == "elite" else _stage_for(f)))
	if st.has("early") and int(node.floor) < mid and loop == 1: st = st.merged(st.early, true)   # gentler elites before the mid-run boss
	if node.type == "midboss" and loop > 1: st = st.merged(ENDLESS().midboss, true)
	var size: int = int(st.poolSize)
	var nf: int = 2 if size >= 5 else (1 if rnd(run) < 0.5 else 2)
	var factions: Array = shuffle(run, GD.FACTIONS).slice(0, nf)
	var cs = []
	for b in GD.BUILDINGS:
		if factions.has(b.faction):
			cs.append(b)
	var cands = shuffle(run, cs)
	if Sim.truthy(st.get("maxElements")):
		var best = null
		var bv = -1.0
		for t in 12:
			var els: Array = shuffle(run, GD.ELEMENTS).slice(0, int(st.maxElements))
			var c = cands.filter(func(b): return els.has(b.element))
			var sp = 0
			for b in c:
				if b.kind == "spawner": sp += 1
			var other = c.size() - sp
			var v = mini(c.size(), size) * 10 + mini(sp, 6) * 3 - maxi(0, other - 2) * 5
			if v > bv:
				bv = v; best = c
		cands = best
	var pool = []
	var aura = 0
	for b in cands:
		if pool.size() >= size:
			break
		if b.kind == "aura":
			if aura >= 1:
				continue
			aura += 1
		pool.append(b.id)
	for b in cands:
		if pool.size() < size and not pool.has(b.id):
			pool.append(b.id)
	var spawners = pool.filter(func(id): return BASE(id).kind == "spawner")
	var melee = null
	for id in spawners:
		if BASE(id).unit.kind == "melee":
			melee = id; break
	if melee == null and spawners.size():
		melee = spawners[0]
	var second = null
	for id in spawners:
		if id != melee:
			second = id; break
	if second == null:
		second = melee
	var steps: int = f + int(Sim.orf(st.get("extraSteps"), 0.0))
	var startLevel: int = int(st.startLevel) if Sim.truthy(st.get("startLevel")) else int(Sim.orf(_stage_for(f).get("startLevel"), 1.0))
	var peakLv: int = 1 + int(floorf(float(f - int(C.peakFrom)) / float(C.peakEvery))) if f >= int(C.peakFrom) else 0
	if node.type != "boss" and (int(node.floor) > mid or loop > 1): peakLv += int(C.secondHalfPeak)
	peakLv += int(Sim.orf(st.get("peak"), 0.0))
	var sortedSp = Sim.ssort(spawners, func(a, b):
		var d = spawnerPower(BASE(b)) - spawnerPower(BASE(a))
		if d != 0:
			return d
		return -1.0 if a < b else 1.0)
	var peakId = sortedSp[0] if sortedSp.size() else null
	# the mid-run boss, and elites after him, open with it instead of getting to it when they can
	if st.get("peakOpens", false) and peakLv and peakId != null:
		if melee == peakId: melee = second
		second = melee; melee = peakId
	var name: String
	if node.type == "boss":
		name = NAMES().boss
	elif node.type == "midboss":
		name = NAMES().midboss
	elif node.type == "elite":
		name = NAMES().elites[factions[0]]
	else:
		name = NAMES().bands[factions[0]][ri(run, 2)]
	var seed_v = 1 + ri(run, 1e9)
	var fs = Sim.ssort(factions, func(a, b): return GD.FACTIONS.find(a) - GD.FACTIONS.find(b))
	var elements = []
	for el in GD.ELEMENTS:
		for id in pool:
			if BASE(id).element == el:
				elements.append(el); break
	var adv = {"towerHp": float(C.advTowerHp) * steps, "towerDmg": float(C.advTowerDmg) * steps, "startLevel": startLevel,
		"income": float(C.firstHalfIncome) if int(node.floor) <= mid and loop == 1 else 0.0,
		"units": float(st.get("units", 0.0)),
		"peak": {"id": peakId, "level": startLevel + peakLv} if (peakLv and peakId != null) else null}
	if loop > 1:
		adv.grow = growth(run, int(node.floor))
		adv.units = (1 + adv.units) * adv.grow - 1
	var rules: Array = GD.RUN.BOSS_RULES
	return {
		"name": name, "factions": fs, "elements": elements,
		"pool": pool, "opening": [melee, second], "seed": seed_v, "poolSize": size, "modifier": C.midboss.get("modifier") if node.type == "midboss" else null, "tier": st.tier,
		"rule": rules[seed_v % rules.size()].id if node.type == "boss" else null,
		"ai": st.ai.duplicate(),
		"adv": adv,
	}

static func node(run: Dictionary, id):
	if id == null:
		return null
	for row in run.map.floors:
		for n in row:
			if int(n.id) == int(id):
				return n
	return null

static func reachable(run: Dictionary) -> Array:
	if run.phase == "over":
		return []
	if run.at == null:
		return run.map.floors[0].map(func(n): return n.id)
	var n = node(run, run.at)
	return n.next.duplicate() if n != null else []

# ---- offers ----
static func buildingCands(run: Dictionary, kind: String) -> Array:
	var out = []
	for b in GD.BUILDINGS:
		if (kind != "loss" or b.rarity == "Bronze") and (kind != "midboss" or b.rarity == "Gold"):
			out.append(b)
	return out

static func drawBuildings(run: Dictionary, kind: String, avoid = null, count: int = 0) -> Array:
	var w: Dictionary = CFG().eliteWeights if (kind == "elite" or kind == "midboss") else CFG().weights
	var n: int = count if count else (int(CFG().midboss.goldChoices) if kind == "midboss" else int(CFG().offerSize))
	var c = buildingCands(run, kind)
	if avoid != null and c.size() - avoid.size() >= n:
		c = c.filter(func(b): return not avoid.has(b.id))
	return drawWeighted(run, c, n, func(b): return w[b.rarity]).map(func(b): return b.id)

# ---- relic offers: some places in an offer lean toward what you own, the others are open to every relic ----
# How much a relic has to do with your buildings: for a faction or element, how many different ones you own, Pell's copies too (0 once its last
# bonus is on); for a rule, 1 when your buildings can use it. It never looks at whether the relic would complete a bonus
static func relicWeight(run: Dictionary, r: Dictionary) -> int:
	var defs: Array = run.pool.map(func(e): return defFor(e))
	var counts := Sim.tagCounts(defs, {Sim.COPIES: copiesCount(run)})
	if r.get("tag"):
		var c: int = counts.get(r.tag, 0)
		return c if c < 6 else 0
	match r.rule:
		"lattice": return int(defs.any(func(d): return d.kind == "aura"))
		"skyhook": return int(defs.any(func(d): return d.kind == "spawner" and d.unit.kind == "melee"))
		"pennant":
			var kinds := {}
			for d in defs:
				if d.kind == "spawner": kinds[d.unit.kind] = true
			return int(kinds.size() >= 2)
		"twin": return int(defs.any(func(d): return defs.filter(func(x): return Sim.base_id(x) == Sim.base_id(d)).size() > 1))
		"vulture": return int(counts.get("Frost", 0) >= 2 or defs.any(hampers))
		"drill":
			var types := {}
			for d in defs:
				if d.kind == "spawner": types[d.unit.kind] = types.get(d.unit.kind, 0) + 1
			return int(types.size() and types.values().max() >= 3)
		"gem": return int(run.pool.filter(func(e): return isSpawner(e.id) and not isUnique(e.id) and rollRank(e.get("roll")) <= int(GD.CFG.gemRank)).size() >= 3)
		"thread": return int(run.pool.any(func(e): return e.get("trait")))
		"motley":
			var on := Sim.tagCounts(defs, tagBonus(run))
			return int(on.values().filter(func(n): return n >= 2).size() >= 3)
		"egg": return int(defs.filter(func(d): return d.kind == "spawner" and int(d.unit.n) == 1).size() >= 2)
	return 1

# whether a building's units slow, stun, freeze or burn enemies by themselves (Vulture's Eye)
static func hampers(d: Dictionary) -> bool:
	return d.kind == "spawner" and ["slow", "quake", "burn", "charge", "snare", "trail", "trample"].any(func(k): return Sim.truthy(d.unit.traits.get(k)))

# the relics a run can still be offered
static func freeRelics(run: Dictionary) -> Array:
	var sharing: bool = commander(run) != null and Sim.truthy(commander(run).v.get("share"))   # Ozrith's buildings share their traits already
	return RELICS().filter(func(r): return not run.relics.has(r.id) and (not r.get("team", false) or int(run.get("team", 0)) > 1) and not (sharing and r.get("rule", "") == "thread"))

# n relics you don't have, `lean` of them drawn by relicWeight, in no telling order; never the one called `but`
static func drawRelics(run: Dictionary, n: int, lean: int, but = null) -> Array:
	var free: Array = freeRelics(run).filter(func(r): return r.id != but)
	if int(CFG().relicTagMax) < n: return _mixed(run, free, n, lean, but)
	if lean <= 0:
		return shuffle(run, free).slice(0, n)
	var out := drawWeighted(run, free.filter(func(r): return relicWeight(run, r) > 0), mini(lean, n), func(r): return relicWeight(run, r))
	out.append_array(shuffle(run, free.filter(func(r): return _index_same(out, r) < 0)).slice(0, n - out.size()))
	return shuffle(run, out)

# an offer with no more than relicTagMax relics that count as one more building. Those are drawn by how many buildings you own of their
# faction or element; `lean` of the offer in all is of use to your buildings, and the rest can be any relic that changes a rule. Only
# when one kind runs out does the other fill its place
static func _mixed(run: Dictionary, free: Array, n: int, lean: int, but = null) -> Array:
	var most := int(CFG().relicTagMax) - int(but != null and RELIC(but) != null and RELIC(but).has("tag"))
	var tags := free.filter(func(r): return r.has("tag"))
	var rules := shuffle(run, free.filter(func(r): return r.has("rule")))
	var out := drawWeighted(run, tags.filter(func(r): return relicWeight(run, r) > 0), mini(most, n), func(r): return relicWeight(run, r))
	for r in rules:
		if out.size() < mini(lean, n) and relicWeight(run, r) > 0: out.append(r)
	for r in rules + shuffle(run, tags):
		if out.size() < n and _index_same(out, r) < 0: out.append(r)
	return shuffle(run, out)

static func makeOffer(run: Dictionary, kind: String) -> Dictionary:
	var buildings := drawBuildings(run, kind)
	_offerCopy(run, buildings, kind)
	return {"kind": kind, "buildings": buildings, "rolls": rollAll(run, buildings), "skipValue": float(CFG().skipValue), "canSkip": true}

# Pell: one of the buildings offered is a copy of one in the deck, any but a commander's own or a unique one
static func _offerCopy(run: Dictionary, buildings: Array, kind: String) -> void:
	var own := _ownCopies(run, kind)
	if buildings.is_empty() or own.is_empty() or buildings.any(func(id): return own.has(id)): return
	buildings[-1] = own.keys()[ri(run, own.size())]

# the buildings that would do for it, {} for any other commander
static func _ownCopies(run: Dictionary, kind: String) -> Dictionary:
	var c = commander(run)
	var own := {}
	if c == null or not c.v.get("offerCopy"): return own
	for e in run.pool:
		if isUnique(e.id) or BASE(e.id).get("commander") != null: continue
		if kind != "midboss" or BASE(e.id).rarity == "Gold": own[e.id] = true   # his reward is Gold buildings only
	return own

# ---- the deck: a plain set of buildings with a limit (Evan, 2026-12-24: "We should bring back the deck size limitation"; full means
# "Sell or skip"). Everything in it comes to every battle. run.slots counts the places bought at markets ----
static func DECK() -> Dictionary:
	GD.ensure()
	return GD.RUN.DECK
static func deckSize(run: Dictionary) -> int:
	var heavy = tierRule(run, "weight")
	return int(DECK().size) + int(run.slots) - (int(heavy.slots) if heavy != null else 0)
static func deckFull(run: Dictionary) -> bool:
	return run.pool.size() >= deckSize(run)
static func slotPrice(run: Dictionary) -> float:
	return float(DECK().price) + float(DECK().priceStep) * int(run.slots)

# the buildings a reward offers now
static func _offered(run: Dictionary) -> Array:
	if run.phase != "reward" or run.offer == null:
		return []
	if run.offer.get("relics") != null and run.offer.relics.size() or run.offer.get("boons") != null:
		return []
	if run.offer.get("prize") != null:
		return run.offer.prize.map(func(p): return p.id)
	return run.offer.buildings if run.offer.get("buildings") != null else []
static func needsRoom(run: Dictionary) -> bool:
	return deckFull(run) and _offered(run).size() > 0

static func afterOffer(run: Dictionary) -> void:
	run.offer = null
	run.phase = "map"
	var here = node(run, run.at)
	if endless(run) and here != null and here.type == "boss" and not run.get("team", false): nextLoop(run)

# out: the building sold for the one taken, when the deck is full
static func pick(run: Dictionary, what: String, i: int, out = null) -> bool:
	var o = run.offer
	if o == null or run.phase != "reward":
		return false
	if what == "boon":   # an Endless run's, before anything else
		var id = o.boons[i] if o.get("boons") != null and i >= 0 and i < o.boons.size() else null
		if id == null or BOON(id) == null: return false
		addBoon(run, id)
		o.boons = null
		log_(run, "Took the boon " + BOON(id).name + ".")
		return true
	if o.get("boons") != null: return false
	if what == "relic":
		var id = o.relics[i] if o.get("relics") != null and i >= 0 and i < o.relics.size() else null
		if id == null or run.relics.has(id):
			return false
		run.relics.append(id)
		tune(run)
		_spoils(run)
		var g: Dictionary = (o.get("gained") if o.get("gained") != null else {}).duplicate()
		g.relic = id
		o.gained = g
		o.relicPicks = int(Sim.orf(o.get("relicPicks"), 1.0)) - 1
		o.relics = o.relics.filter(func(x): return x != id) if o.relicPicks > 0 and o.relics.size() > 1 else null
		log_(run, "Took the relic " + RELIC(id).name + ".")
		return true
	if o.get("relics") != null and o.relics.size():
		return false
	if what == "prize":   # a dare's building, before the usual reward; -1 leaves it
		if o.get("prize") == null or i < -1 or i >= o.prize.size(): return false
		if i >= 0:
			var p: Dictionary = o.prize[i]
			var e = addToPool(run, p.id, p.get("roll"), out)
			if e == null: return false
			e.faction = p.faction; e.element = p.element; e.head = int(p.head)
			if p.has("lost"): e.lost = int(p.lost)
			if p.has("trait"): e.trait = p.trait
			if p.has("vat"): e.vat = p.vat
			log_(run, "Won " + BASE(p.id).name + " from an event.")
		o.prize = null
		return true
	if o.get("prize") != null:
		return false
	if what != "building" or i < 0 or i >= o.buildings.size():
		return false
	var rolls = o.get("rolls")
	if addToPool(run, o.buildings[i], rolls[i] if rolls != null and i < rolls.size() else null, out) == null:
		return false
	log_(run, "Added " + BASE(o.buildings[i]).name + " to your deck.")
	afterOffer(run)
	return true

static func skip(run: Dictionary) -> bool:
	var o = run.offer
	if o == null or not o.canSkip or run.phase != "reward" or o.get("boons") != null or (o.get("relics") != null and o.relics.size()) or o.get("prize") != null:
		return false
	gain(run, o.skipValue)
	log_(run, "Skipped the reward for " + jstr(o.skipValue) + " " + NAMES().currency + ".")
	afterOffer(run)
	return true

static func gain(run: Dictionary, n) -> void:
	run.crowns += float(n)
	run.stats.crownsEarned += float(n)

# ---- travel, battles ----
static func travel(run: Dictionary, id) -> bool:
	if run.phase != "map" or not _has_num(reachable(run), id):
		return false
	var n = node(run, id)
	run.at = int(id)
	run.visited.append(int(id))
	if isFight(n):
		run.phase = "loadout"
	elif n.type == "camp":
		run.phase = "camp"
	elif n.type == "shop":
		run.shop = makeShop(run)
		_hideUnique(run, run.shop, true)
		run.phase = "shop"
	elif n.type == "event":
		if not run.get("team", false): run.event = makeEvent(run)   # co-op deals one event to the whole team (coop.gd)
		run.phase = "event"
	else:
		run.phase = "upgrade"
	return true

static func _has_num(arr: Array, x) -> bool:
	for v in arr:
		if int(v) == int(x):
			return true
	return false

static func tagBonus(run: Dictionary) -> Dictionary:
	var t = {}
	for id in run.relics:
		var r = RELIC(id)
		if r != null and r.get("tag"):
			t[r.tag] = t.get(r.tag, 0) + 1
	if copiesCount(run) > 1: t[Sim.COPIES] = copiesCount(run)
	return t

# how many copies of a building count toward bonuses: 1, but Pell's do too, up to 6 (Sim.tagCounts)
static func copiesCount(run: Dictionary) -> int:
	var c = commander(run)
	return maxi(1, int(c.v.get("copies", 1))) if c != null else 1

static func relicRules(run: Dictionary) -> Dictionary:
	var t = {}
	for id in run.relics:
		var r = RELIC(id)
		if r != null and r.get("rule"):
			t[r.rule] = 1
	if t.has("nest"): t.nest = run.relics.size()   # Magpie's Nest counts itself too
	return t

# a saved run may hold, or be offered, a relic that has since left the game: drop it quietly
static func dropLostRelics(run: Dictionary) -> Dictionary:
	run.relics = (run.relics if run.get("relics") != null else []).filter(func(id): return RELIC(id) != null)
	if run.get("offer") != null and run.offer.get("relics") != null:
		run.offer.relics = run.offer.relics.filter(func(id): return RELIC(id) != null)
		if run.offer.relics.is_empty():
			run.offer.relics = null
	if run.get("shop") != null and run.shop.get("items") != null:
		run.shop.items = run.shop.items.filter(func(it): return it.kind != "relic" or RELIC(it.id) != null)
	return run

static func battleSetup(run: Dictionary, keys: Array):
	if run.phase != "loadout" or not keys.size():
		return null
	var seen = {}
	for k in keys:
		if seen.has(k):
			return null
		seen[k] = true
	var entries = []
	for k in keys:
		var e = entry(run, k)
		if e == null:
			return null
		entries.append(e)
	var n = node(run, run.at)
	if n == null or n.get("enemy") == null:
		return null
	if resting(run) != null and entries.size() > 1:
		entries = entries.filter(func(e): return e.key != run.resting)
	var dare = dareAt(run, n)
	if dare != null and dare.id == "oath":
		var sworn := entries.filter(func(e): return run.dare.keys.has(e.key))
		if sworn.any(func(e): return isSpawner(e.id)): entries = sworn
		else:   # they were sold on the way
			_endDare(run)
			dare = null
	var en: Dictionary = n.enemy
	run.inBattle = n.id
	var enemyOpts: Dictionary = en.adv.duplicate()
	var tough := tierFoe(run, n)
	if not tough.is_empty(): enemyOpts.up = tough
	var rules := rulesAt(run, n)
	if rules.size():
		enemyOpts.rules = {}
		for id in rules: enemyOpts.rules[id] = true
	if n.type == "boss":
		enemyOpts.rules = enemyOpts.get("rules", {}).merged({GD.RUN.BOSS_PHASE.id: true})
	var relic = RELIC(en.get("relic"))
	if relic != null and relic.get("tag"): enemyOpts.tagBonus = {relic.tag: 1}
	elif relic != null: enemyOpts.rules = (enemyOpts.get("rules", {}) as Dictionary).merged({relic.rule: 1})
	var ai: Dictionary = en.ai.duplicate()
	var sight = tierRule(run, "sight")
	if sight != null: ai.merge({"sight": true, "dig": sight.dig})
	tune(run)
	var defs = battleDefs(entries)
	var s = {
		"playerIds": defs.map(func(d): return d.id),
		"enemy": {"name": en.name, "factions": en.factions.duplicate(), "elements": en.elements.duplicate(), "pool": en.pool.duplicate(),
			"opening": en.opening.duplicate(), "seed": en.seed, "tier": en.tier},
		"opts": {
			"ai": ai,
			"player": {"tagBonus": tagBonus(run), "rules": relicRules(run), "towerHp": run.tower.hp, "towerDmg": run.tower.dmg, "head": headStarts(entries, defs)},
			"enemy": enemyOpts,
			"twists": [en.modifier] if en.get("modifier") != null else [],
		},
	}
	if commander(run) != null: s.opts.player.rules.commander = run.commander
	if not run.get("boons", {}).is_empty(): s.opts.player.up = boonSum(run)
	if enemyOpts.has("grow"): s.opts.player.grow = enemyOpts.grow   # both towers grow
	if entries.any(func(e): return e.id == "q_stag"): s.opts.player.rules.empty = maxi(0, deckSize(run) - run.pool.size())
	if dare != null:
		s.opts.player.dare = dare.id
		match dare.id:
			"duel":   # your deck as you bring it: copies, rolls, head starts and relics, against the same tower and wits
				s.enemy.merge(mirror(run, defs), true)
				for k in ["startLevel", "peak", "units", "grow", "up"]: enemyOpts.erase(k)
				s.opts.player.erase("grow")
				if s.opts.player.has("up"): enemyOpts.up = s.opts.player.up
				enemyOpts.head = headStarts(entries, defs)
				var tags := tagBonus(run)
				tags.erase(Sim.COPIES)   # that is the commander's, who stays yours
				for t in enemyOpts.get("tagBonus", {}): tags[t] = tags.get(t, 0) + enemyOpts.tagBonus[t]
				enemyOpts.tagBonus = tags
				enemyOpts.rules = (enemyOpts.get("rules", {}) as Dictionary).merged(relicRules(run))
				if s.opts.player.rules.has("empty"): enemyOpts.rules.empty = s.opts.player.rules.empty
			"headsman": enemyOpts.rules = (enemyOpts.get("rules", {}) as Dictionary).merged({"headsman": (float(CFG().headsmanHp) + float(CFG().headsmanGrow) * (floorNo(run, n) - 1)) * float(enemyOpts.get("grow", 1.0)) * (1 + float(tough.get("hp", 0.0)))})   # his damage grows by itself (Sim.summon)
			"sundered": s.opts.sunder = true   # the whole battle's (Coop.battleSetup)
			"hourglass": s.opts.player.rules.hourglass = 1.0 / float(CFG().hourglassRounds)
	var ec = n.get("echo")
	if ec != null and ec.playerIds.all(func(id): return defForId(id) != null):
		s.enemy = {"name": ec.name, "factions": ec.factions.duplicate(), "elements": ec.elements.duplicate(), "pool": ec.playerIds.duplicate(),
			"opening": [], "seed": en.seed, "tier": en.tier, "echo": ec.id}
		s.opts.enemy = {"tagBonus": ec.tagBonus.duplicate(), "rules": (ec.get("rules") if ec.get("rules") != null else {}).duplicate(),
			"towerHp": ec.tower.hp, "towerDmg": ec.tower.dmg}
		s.opts.twists = []   # an Echo fights with the base it had, built under the usual rules
		s.opts.echo = {"id": ec.id, "name": ec.name, "owner": ec.get("owner"), "playerIds": ec.playerIds.duplicate(), "tagBonus": ec.tagBonus.duplicate(),
			"tower": ec.tower.duplicate(), "rounds": ec.rounds}
	s.enemy.ground = groundOf(run, n)   # which battlefield it is drawn on
	return s

# an enemy with this deck, for the Glass Duel
static func mirror(run: Dictionary, defs: Array) -> Dictionary:
	var c := Sim.tagCounts(defs)
	var most := func(tags: Array): return Sim.ssort(tags.filter(func(t): return c.get(t, 0) > 0), func(a, b): return c[b] - c[a])
	var sp := Sim.ssort(defs.filter(func(d): return d.kind == "spawner"), func(a, b): return spawnerPower(b) - spawnerPower(a))
	var front := sp.filter(func(d): return d.unit.kind == "melee")
	var first: Dictionary = front[0] if front.size() else sp[0]
	var rest := sp.filter(func(d): return not is_same(d, first))
	return {"mirror": true, "name": NAMES().mirror, "factions": most.call(GD.FACTIONS).slice(0, 2), "elements": most.call(GD.ELEMENTS),
		"pool": defs.map(func(d): return d.id), "opening": [first.id, rest[0].id if rest.size() else first.id]}

static func headStarts(entries: Array, defs: Array) -> Dictionary:
	var h = {}
	for i in entries.size():
		if headOf(entries[i]):
			h[defs[i].id] = headOf(entries[i])
	return h

static func settleReload(run: Dictionary) -> bool:
	if run.get("inBattle") == null or run.phase != "loadout" or run.at == null or int(run.inBattle) != int(run.at):
		run.inBattle = null
		return false
	log_(run, "You left the game during a battle, so it counts as a loss.")
	return finishBattle(run, false)

# mine: your side when the battle ended (st.sides[0]), for the tier Weary Champions; null when there was no battle to read
# the relics a win at this stop gives: [how many you pick, of how many]. The map's pop-up says it, so both read it here
static func relicPrize(run: Dictionary, n: Dictionary) -> Array:
	var C = CFG()
	var dare = dareAt(run, n)
	dare = dare.id if dare != null else ""
	if n.type != "elite" and n.type != "midboss" and n.type != "boss" and dare != "sundered" or n.type == "boss" and not endless(run): return [0, 0]
	var of := mini(int(C.eliteRelicChoices), freeRelics(run).size())
	return [mini(int(C.gauntletRelics) if dare == "gauntlet" or dare == "sundered" and n.type == "elite" else 1, of), of]

static func finishBattle(run: Dictionary, won: bool, mine = null) -> bool:
	if run.phase != "loadout":
		return false
	var n = node(run, run.at)
	if n == null or n.get("enemy") == null:
		return false
	var C = CFG()
	run.inBattle = null
	_tire(run, n, mine)
	var dare = dareAt(run, n)
	var sworn: Array = run.dare.keys if dare != null and dare.id == "oath" else []
	var prize := relicPrize(run, n)
	if run.get("dare") != null: _endDare(run, n.id)
	dare = dare.id if dare != null else ""
	if won:
		run.battles.won += 1
	else:
		run.battles.lost += 1
	var foe: String = n.echo.name if n.get("echo") != null else n.enemy.name
	if n.get("echo") != null:
		if run.get("echoesMet") == null:
			run.echoesMet = []
		if not run.echoesMet.has(n.echo.id):
			run.echoesMet.append(n.echo.id)
	if n.type == "boss" and not endless(run):
		run.result = "won" if won else "lost"
		run.phase = "over"
		run.offer = null
		log_(run, "Defeated " + foe + ". The run is won." if won else "Fell to " + foe + ". The run is over.")
		return true
	if n.type == "boss" and won: run.stats.bosses = int(run.stats.get("bosses", 0)) + 1
	if n.type == "midboss" and won:
		run.stats.midbossWon = int(Sim.orf(run.stats.get("midbossWon"), 0.0)) + 1
	if won:
		var elite: bool = n.type == "elite"
		var boss: bool = n.type == "boss"
		var mid: bool = n.type == "midboss" or boss
		var c = float(C.winCrowns) + (float(C.eliteCrowns) if elite else float(ENDLESS().bossCrowns) if boss else (float(C.midboss.crowns) if mid else 0.0)) + (float(C.hourglassCrowns) if dare == "hourglass" else 0.0)
		gain(run, c)
		var relics = []
		if prize[1]:
			var worn = n.enemy.get("relic")   # Spoils of War: the one it carried is among them, in the open place
			var held: bool = worn != null and not run.relics.has(worn)
			relics = drawRelics(run, int(C.eliteRelicChoices) - int(held), int(C.relicLean.win), worn).map(func(r): return r.id)
			if held: relics.append(worn)
		run.offer = makeOffer(run, "midboss" if mid else ("elite" if elite else "win"))
		_hideUnique(run, run.offer, elite or mid)
		run.offer.gained = {"crowns": c, "relic": null}
		if boss: run.offer.kind = "boss"
		if boss or endless(run) and (elite or mid) and prize[1] == 0:   # and in place of a relic once you have them all
			run.offer.boons = drawBoons(run, int(ENDLESS().boonChoices))
		if relics.size():
			run.offer.relics = relics
			if prize[0] > 1: run.offer.relicPicks = prize[0]
		match dare:
			"oath":
				upgrade(run, run.pool.filter(func(e): return sworn.has(e.key) and (canUpgrade(e) or levelsUp(run, e))))
			"duel": run.offer.prize = run.pool.filter(func(e): return not isUnique(e.id)).map(func(e): return e.duplicate(true))   # there is only one of a unique
			"headsman":
				var gold := drawBuildings(run, "midboss")
				var rolls := rollAll(run, gold)
				run.offer.prize = range(gold.size()).map(func(i): return {"id": gold[i], "roll": rolls[i], "faction": BASE(gold[i]).faction, "element": GD.AETHER if isAether(rolls[i]) else BASE(gold[i]).element, "head": 0}.merged({"trait": traitOf(rolls[i])} if traitOf(rolls[i]) != "" else {}))
		if dare != "": run.offer.dare = dare
		log_(run, "Beat " + foe + (", the mid-run boss" if mid and not boss else "") + " (+" + jstr(c) + " " + NAMES().currency + ").")
	else:
		run.lives = maxi(0, int(run.lives) - 1)
		if Sim.truthy(C.lossCrowns):
			gain(run, C.lossCrowns)
		log_(run, "Lost a life to " + foe + (" (+" + jstr(C.lossCrowns) + " " + NAMES().currency + ")" if Sim.truthy(C.lossCrowns) else "") + ".")
		if run.lives <= 0:
			run.result = "lost"
			run.phase = "over"
			run.offer = null
			log_(run, "No lives left. The run is over.")
			return true
		run.offer = makeOffer(run, "loss")
		if n.type != "midboss" and n.type != "boss": _hideUnique(run, run.offer, false)
		run.offer.gained = {"crowns": C.lossCrowns, "relic": null}
	run.phase = "reward"
	return true

# ---- shop ----
# buildings, relics, a place in the deck and Ilvane's new element. No upgrades for the tower (Evan, 2026-12-25: "Remove tower upgrades
# from the shop"); run.tower keeps what a run bought before then.
static func makeShop(run: Dictionary) -> Dictionary:
	var C = CFG()
	var first: bool = not Sim.truthy(run.get("shopsSeen"))
	run.shopsSeen = int(Sim.orf(run.get("shopsSeen"), 0.0)) + 1
	var deals: int = int(C.firstShopDeals) if first else 0
	var items = drawBuildings(run, "shop", null, int(C.shopBuildings) - deals).map(func(id): return {"kind": "building", "id": id, "price": priceOf(id), "sold": false})
	if deals:
		var ids = items.map(func(x): return x.id)
		var cheap = drawBuildings(run, "loss", ids, deals).filter(func(id): return not ids.has(id)).map(func(id): return {"kind": "building", "id": id, "price": float(C.firstShopCheap), "sold": false, "cheap": true})
		items = cheap + items
	for it in items:
		it.roll = rollFor(run, it.id)
	var free = freeRelics(run)
	var picked: Array
	if first: # the cheap relic changes a rule, one your buildings can use when the first market leans; the other is open
		var rules: Array = shuffle(run, free.filter(func(r): return Sim.truthy(r.get("rule"))))
		if int(C.relicLean.first):
			rules = Sim.ssort(rules, func(a, b): return mini(1, relicWeight(run, b)) - mini(1, relicWeight(run, a)))
		var rule = rules[0] if rules.size() else null
		picked = (rules.slice(0, 1) + shuffle(run, free.filter(func(r): return not is_same(r, rule)))).slice(0, int(C.shopRelics))
	else:
		picked = drawRelics(run, int(C.shopRelics), int(C.relicLean.shop))
	for k in picked.size():
		var r = picked[k]
		if first and k == 0:
			items.append({"kind": "relic", "id": r.id, "price": float(C.firstShopRelic), "sold": false, "cheap": true})
		else:
			items.append({"kind": "relic", "id": r.id, "price": float(C.relicPrice), "sold": false})
	if loopOf(run) > 1:   # one boon, and one more in place of each relic you have already
		for id in drawBoons(run, 1 + maxi(0, int(C.shopRelics) - picked.size())):
			items.append({"kind": "boon", "id": id, "price": boonPrice(run), "sold": false})
	if int(run.slots) < int(DECK().most):
		items.append({"kind": "slot", "id": "slot", "price": slotPrice(run), "sold": false})
	var c = commander(run)
	if c != null and c.v.get("retune"):
		items.append({"kind": "retune", "id": "retune", "price": float(c.v.retune), "sold": false})
	return {"items": items}

# ---- the starting shop: buildings only, at the usual prices. You need at least one spawner to fight, so a buy
# that would leave you without one and unable to afford one is refused, and a reroll always leaves one you can afford. ----
# (a Titan's Cradle sends its first Titan in round 3: it can't hold a lane by itself, so it doesn't count)
static func isSpawner(id) -> bool:
	return BASE(id).kind == "spawner" and not Sim.truthy(BASE(id).unit.traits.get("titan"))

static func hasSpawner(run: Dictionary) -> bool:
	return run.pool.any(func(e): return isSpawner(e.id))

static func _spawnerFor(run: Dictionary, crowns: float, but = null) -> bool:
	return run.shop.items.any(func(it): return not is_same(it, but) and not it.sold and isSpawner(it.id) and it.price <= crowns)

static func _putWare(run: Dictionary, it: Dictionary, id) -> void:
	it.id = id
	it.price = priceOf(id)
	it.roll = rollFor(run, id)

static func stockStart(run: Dictionary) -> void:
	var free: Array = run.shop.items.filter(func(it): return not it.sold)
	var was: Array = free.map(func(it): return it.id).filter(func(id): return id != null)
	var ids = drawBuildings(run, "start", was if was.size() else null, free.size())
	for k in ids.size():
		_putWare(run, free[k], ids[k])
	if not hasSpawner(run) and not _spawnerFor(run, run.crowns):
		var c = buildingCands(run, "start").filter(func(b): return isSpawner(b.id) and priceOf(b.id) <= run.crowns)
		if c.size():
			var it = free[ri(run, free.size())]
			_putWare(run, it, c[ri(run, c.size())].id)

# a commander brings a building of his or her own, so fewer crowns
static func startCrowns(run: Dictionary) -> float:
	var c = commander(run)
	return float(CFG().startCrowns if c == null else c.crowns)

static func openStartShop(run: Dictionary) -> void:
	var C = CFG()
	run.phase = "start-shop"
	run.offer = null
	run.crowns = startCrowns(run)
	run.shop = {"start": true, "rerolls": int(C.startRerolls), "items": []}
	for k in int(C.startStock):
		run.shop.items.append({"kind": "building", "id": null, "price": 0.0, "sold": false})
	stockStart(run)

# why a ware can't be bought right now: "sold", "crowns", "spawner" (the starting shop only, see above), "full" (the deck is; a buy
# that names a building to sell for it still goes through), or "" when it can
static func buyBlock(run: Dictionary, i: int) -> String:
	var it = run.shop.items[i] if run.get("shop") != null and i >= 0 and i < run.shop.items.size() else null
	if it == null or it.sold:
		return "sold"
	if run.crowns < it.price:
		return "crowns"
	if run.shop.get("start", false) and not isSpawner(it.id) and not hasSpawner(run) and (not _spawnerFor(run, run.crowns - it.price, it) \
			or run.pool.size() + 1 >= deckSize(run)):
		return "spawner"
	if it.kind == "building" and deckFull(run):
		return "full"
	return ""

static func canStart(run: Dictionary) -> bool:
	return run.phase == "start-shop" and hasSpawner(run)

# the starting shop's reroll is free, once; a market's costs crowns, more each time, and starts over at the next one
# (Evan, 2026-12-23: "the market should have rerolls but the enemy rewards shouldnt")
static func shopRerollCost(run: Dictionary) -> float:
	return 0.0 if run.shop.get("start", false) else float(run.shop.get("rerollCost", CFG().rerollBase))
# has it a reroll left, and buildings to swap?
static func hasReroll(run: Dictionary) -> bool:
	return (run.phase == "shop" or run.phase == "start-shop" and int(run.shop.rerolls) > 0) and run.shop.items.any(func(it): return it.kind == "building" and not it.sold and not isUnique(it.id))

static func shopReroll(run: Dictionary) -> bool:
	if not hasReroll(run) or run.crowns < shopRerollCost(run):
		return false
	if run.phase == "start-shop":
		run.shop.rerolls = int(run.shop.rerolls) - 1
		stockStart(run)
		return true
	run.crowns -= shopRerollCost(run)
	run.shop.rerollCost = shopRerollCost(run) + float(CFG().rerollStep)
	var stock: Array = run.shop.items.filter(func(it): return it.kind == "building" and not isUnique(it.id))   # a unique stays
	var seen := stock.map(func(it): return it.id)
	for deal in [false, true]: # a cheap Bronze building makes place for another cheap one
		var left := stock.filter(func(it): return not it.sold and it.get("cheap", false) == deal)
		if left.is_empty(): continue
		var ids := drawBuildings(run, "loss" if deal else "shop", seen, left.size())
		seen += ids
		for i in left.size():
			left[i].id = ids[i]
			left[i].roll = rollFor(run, ids[i])
			if not deal: left[i].price = priceOf(ids[i])
	return true

# a save made during the old starting draft opens the starting shop instead
# (one from the grid inventory gets a deck with places for all it holds and for the room it bought, and one at a reward that still had head starts and
# rerolls gets more buildings to pick from instead)
static func upgradeSave(run: Dictionary) -> bool:
	_smallerRolls(run)
	var old: bool = run.phase == "start-pick"
	if old:
		run.pool = []
		openStartShop(run)
	elif run.get("offer") != null and run.offer.has("rerollCost"):
		var o: Dictionary = run.offer
		var more: int = int(CFG().offerSize) - o.buildings.size() if o.kind != "midboss" else 0
		if more > 0:
			if o.get("rolls") == null: o.rolls = o.buildings.map(func(_id): return null)
			var ids := drawBuildings(run, o.kind, o.buildings, more)
			o.buildings.append_array(ids)
			o.rolls.append_array(rollAll(run, ids))
		for k in ["upgrades", "rerolls", "rerollCost", "counterArmor", "counterId"]: o.erase(k)
	if run.get("slots") == null: _fromGrid(run)
	if run.get("shop") != null: run.shop.items = run.shop.items.filter(func(it): return it.kind != "tower")   # saved in a market, before 2026-12-25
	_spoils(run)   # a save from when a carried relic could be one you own
	return old

# a save from when rolls went up to 40% (until 2026-12-25): every roll keeps its step, so its colour, and is worth what that step is now
static func _smallerRolls(run: Dictionary) -> void:
	var was := float(run.get("rollMax", 40))
	run.rollMax = CFG().rollMax
	if was == float(CFG().rollMax) or was <= 0: return
	var now := func(roll, lost := 0) -> void:
		if typeof(roll) != TYPE_ARRAY: return
		for k in 2:
			var gone: int = lost if k == 0 else 0
			roll[k] = rollAt(roundi((int(roll[k]) + gone) * float(CFG().rollSteps) / was)) - gone
	for e in run.pool + (run.offer.get("prize", []) if run.get("offer") != null and run.offer.get("prize") != null else []): now.call(e.get("roll"), int(e.get("lost", 0)))
	if run.get("offer") != null and run.offer.get("rolls") != null: run.offer.rolls.map(now)
	if run.get("shop") != null: run.shop.items.map(func(it): now.call(it.get("roll")))
	if run.get("rerolled") != null:
		for x in run.rerolled.list:
			var e = entry(run, x.key)
			for roll in [x.from, x.to]: now.call(roll, int(e.get("lost", 0)) if e != null else 0)

# a save from when the buildings lay in a grid (2026-12-22 to 24): each lot of room it bought is a place in the deck, and there are
# enough for everything it holds
static func _fromGrid(run: Dictionary) -> void:
	var bag = run.get("bag")
	run.erase("bag")
	run.slots = 0
	run.slots = maxi(mini(int(bag.get("bought", 0)) if bag != null else 0, int(DECK().most)), run.pool.size() - deckSize(run))
	for e in run.pool: e.erase("at")
	if run.get("shop") != null:
		for it in run.shop.items:
			if it.kind == "room": it.merge({"kind": "slot", "id": "slot", "price": slotPrice(run), "sold": it.sold or int(run.slots) >= int(DECK().most)}, true)

static func shopBuy(run: Dictionary, i: int, out = null) -> bool:
	if (run.phase != "shop" and run.phase != "start-shop") or run.shop == null:
		return false
	var why := buyBlock(run, i)
	if why != "" and not (why == "full" and out != null):
		return false
	var it = run.shop.items[i]
	if it.kind == "building":
		if addToPool(run, it.id, it.get("roll"), out) == null:
			return false
		log_(run, "Bought " + BASE(it.id).name + ".")
	elif it.kind == "relic":
		if run.relics.has(it.id):
			return false
		run.relics.append(it.id)
		tune(run)
		_spoils(run)
		log_(run, "Bought the relic " + RELIC(it.id).name + ".")
	elif it.kind == "boon":
		addBoon(run, it.id)
		run.boonsBought = int(run.get("boonsBought", 0)) + 1
		run.crowns -= it.price
		var left: Array = BOONS().map(func(b): return b.id).filter(func(id): return not run.shop.items.any(func(x): return x.kind == "boon" and x.id == id))
		var was: String = it.id
		it.id = left[ri(run, left.size())] if left.size() else it.id   # another takes its place, and the next one costs more
		for x in run.shop.items:
			if x.kind == "boon": x.price = boonPrice(run)
		log_(run, "Bought the boon " + BOON(was).name + ".")
		return true
	elif it.kind == "slot": # one more place in the deck; the next market asks more for its own
		run.slots = int(run.slots) + 1
		log_(run, "Your deck holds %d buildings now." % deckSize(run))
	else:
		return false
	run.crowns -= it.price
	it.sold = true
	if it.get("cheap") and CFG().firstShopOneDeal:
		for x in run.shop.items:
			if x.get("cheap") and not x.sold:
				x.cheap = false
				x.dealGone = true
				x.price = float(CFG().relicPrice) if x.kind == "relic" else priceOf(x.id)
	return true

# selling: any time between battles once the run has begun (a full deck means selling or skipping, and the sims count on it),
# but not while a battle is being set up. With a key: is this one for sale? Your last unit building is not.
static func canSell(run: Dictionary, key = null) -> bool:
	return run.pool.size() > int(CFG().minPool) and not (run.phase in ["start-shop", "loadout", "over"]) \
		and (key == null or not isSpawner(entry(run, key).id) or run.pool.any(func(e): return e.key != key and isSpawner(e.id)))
# can this one go for a building being taken? The deck must keep one that sends units
static func canSwap(run: Dictionary, key, id) -> bool:
	return entry(run, key) != null and run.phase in ["shop", "reward"] and (isSpawner(id) or run.pool.any(func(e): return e.key != key and isSpawner(e.id)))

static func shopSell(run: Dictionary, key) -> bool:
	var e = entry(run, key)
	if e == null or not canSell(run, key):
		return false
	_sell(run, key)
	return true

static func _sell(run: Dictionary, key) -> void:
	var e = entry(run, key)
	var v = sellValue(run, key)
	gain(run, v)
	run.pool = run.pool.filter(func(x): return not is_same(x, e))
	if run.get("event") != null and run.event.get("keys") != null:
		run.event.keys = run.event.keys.filter(func(k): return k != key)
		if run.event.has("got"): run.event.got = run.event.got.filter(func(k): return k != key)
	tune(run)
	log_(run, "Sold " + BASE(e.id).name + " for " + jstr(v) + " " + NAMES().currency + ".")

# ---- upgrades between battles (Evan, 2026-12-24: "instead of having it start at a certain level, have it reroll it's stats at a higher
# rarity"): health and damage roll again, at least upgradeRanks colours better, and neither ever comes back lower ----
# Where you pick the building (the Forge, the Camp, the smith's event) you see what each would become first (Evan, 2026-12-26: "I should see
# the new numbers for the upgraded versions of the buildings so I can judge which one to pick"): upgraded() says it, and that is what it gets.
# run.rerolled is the last upgrade nobody saw beforehand (the Oath of Three's), for the screens: its number in the run (n), and each
# building's key with its old and new roll
static func upgrade(run: Dictionary, es: Array, where = null, seen := false) -> bool:
	if es.is_empty() or not es.all(func(e): return e != null and (canUpgrade(e) or levelsUp(run, e))):
		return false
	var list := []
	var to := es.map(func(e): return upgraded(run, e)) if seen else []   # before the run's numbers move on
	for e in es:
		if not canUpgrade(e):
			e.head = headOf(e) + 1
			var kept: Array = e.roll.slice(0, 2)
			list.append({"key": e.key, "from": kept, "to": kept.duplicate(), "level": 1 + int(e.head) + arriveUp(run)})
			log_(run, "%s was upgraded%s: it starts battles at level %d now." % [BASE(e.id).name, " at the " + where if where != null else "", list[-1].level])
			continue
		var was: Array = e.roll.slice(0, 2) if hasRoll(e.get("roll")) else [0, 0]
		var can := betterRolls(e)
		var i := ri(run, can.size())   # drawn when seen too, so the rest of a seed's run is the same either way
		e.roll = to[list.size()].roll if seen else can[i]
		list.append({"key": e.key, "from": was, "to": e.roll.duplicate()})
		log_(run, "%s was upgraded%s: its roll is %s now, was %s." % [BASE(e.id).name, " at the " + where if where != null else "", CFG().rollRanks[rollRank(e.roll)].name, CFG().rollRanks[rollRank(was)].name])
	if seen: return true
	var last = run.get("rerolled")
	run.rerolled = {"n": int(last.n) + 1 if last != null else 1, "list": list}
	return true

# this building as an upgrade at the stop you are on makes it: its new roll, or in an Endless run a starting level more. Each building has
# numbers of its own, made from where the run's stand (without moving them on), the stop and its key. Nothing there changes those, so
# closing the screen, saving or quitting can't bring another result
static func upgraded(run: Dictionary, e: Dictionary) -> Dictionary:
	if not canUpgrade(e): return e.merged({"head": headOf(e) + 1}, true)
	var can := betterRolls(e)
	return e.merged({"roll": can[int(_ownNumbers(run, e).next() * can.size())]}, true)
static func _ownNumbers(run: Dictionary, e: Dictionary, for_ := 0) -> Sim.Rng:
	var at := int(run.at) + 1 if run.get("at") != null else 0
	var own := Sim.Rng.imul(str(e.key).substr(1).to_int(), 0x9E3779B1) ^ Sim.Rng.imul(at, 0x85EBCA6B) ^ for_
	return Sim.Rng.new(to_i32(int(run.rng)) ^ own)

# ---- events and the upgrade node ----
# The dares (RUN.EVENTS): a harder next battle for a bigger prize, to take or to leave. eventWeights says how often each comes up
# beside the "old" events below (an upgrade or a new tag); 0 takes one out of the game. A run meets each of them once, and has one
# dare at a time. run.dare is the one taken: its id, the stops where that battle can be, and what it needs until then.
# run.team is how many players a co-op team has (none: alone). A team meets only the dares about your own deck, because the battle and
# the tower are the team's, and those made for one ("team" in RUN.EVENTS), which are all of theirs or nobody's (coop.gd)
const TEAM_DARES := ["oath", "duel"]
static func meant(run: Dictionary, id: String) -> bool:
	if EVENT(id).get("team", false): return int(run.get("team", 0)) > 1
	return not run.get("team", false) or id in TEAM_DARES
static func eventOpen(run: Dictionary, id: String) -> bool:
	if run.get("eventsMet") != null and run.eventsMet.has(id) or run.get("dare") != null:
		return false
	var to := dareStops(run)
	if to.is_empty(): return false
	if not meant(run, id): return false
	match id:
		"gauntlet": return to.any(func(n): return n.type != "elite")
		"oath":
			var can := oathCan(run)
			return can.size() > int(CFG().oathKeep) and can.any(func(e): return isSpawner(e.id)) and can.filter(func(e): return canUpgrade(e) or levelsUp(run, e)).size() >= int(CFG().oathKeep)
		"duel": return run.pool.any(func(e): return isSpawner(e.id))
		"headsman": return prizeCands(run).size() > 0
	return true

# the stops of the next battle on every way from here, or none when one of them is a boss
static func dareStops(run: Dictionary) -> Array:
	var at: Array = reachable(run)
	var out := []
	while at.size():
		var next := []
		for id in at:
			var n: Dictionary = node(run, id)
			if isFight(n):
				if n.type in ["midboss", "boss"]: return []
				out.append(n)
			else:
				for to in n.next:
					if not _has_num(next, to): next.append(to)
		at = next
	return out

# the dare on this stop, if you go there next: its entry of RUN.EVENTS, else null
static func dareAt(run: Dictionary, n):
	if n == null or run.get("dare") == null or not _has_num(run.dare.stops, n.id): return null
	return EVENT(run.dare.id)

# the buildings that can swear the Oath of Three: all but one that sits out the next battle
static func oathCan(run: Dictionary) -> Array:
	return run.pool.filter(func(e): return e.key != resting(run))
static func oathOk(run: Dictionary, keys) -> bool:
	if typeof(keys) != TYPE_ARRAY or keys.size() != int(CFG().oathKeep): return false
	var can := oathCan(run)
	var got := can.filter(func(e): return keys.has(e.key))
	return got.size() == keys.size() and got.any(func(e): return isSpawner(e.id))

# the Hollow Star (Evan, 2026-12-24: "Add an event to turn a buildings element into aether"; Claude's name): one of your buildings
# becomes Aether for the rest of the run, and loses some of its health for good (RUN.STAR). A run meets it once
static func starCost() -> int:   # in points of its health roll; an aura, which has one effect from both rolls, loses half as much of it
	return int(GD.RUN.STAR.health)
# that building once it is Aether
static func starTurned(e: Dictionary) -> Dictionary:
	var roll: Array = e.roll if hasRoll(e.get("roll")) else [0, 0]
	var left := [int(roll[0]) - starCost(), int(roll[1])]
	return e.merged({"element": GD.AETHER, "roll": left if hasRoll(left) else null, "lost": starCost()}, true)
# all but those that are Aether already, uniques (they have no roll to give from), and the Singing Spire, which has your tower's element
static func starCan(run: Dictionary) -> Array:
	return run.pool.filter(func(e): return e.element != GD.AETHER and not Sim.sings(BASE(e.id)) and not isUnique(e.id))
static func starOpen(run: Dictionary) -> bool:
	return not (run.get("eventsMet") != null and run.eventsMet.has("star")) and starCan(run).size() > 0

# the Alchemist's Vat (Evan, 2026-12-26: "Build it"; Claude's name): two of your buildings (RUN.VAT.count) each gain a random trait and lose
# part of their health for good. `vat` on the pool entry takes it off after the roll, so no upgrade brings it back and the roll keeps its colour.
# A run meets it once
static func vatLeft() -> float:   # of a building's health
	return 1 - float(GD.RUN.VAT.health) / 100
# those that can carry a trait and have none; never an Aether one, as in what you find
static func vatCan(run: Dictionary) -> Array:
	return run.pool.filter(func(e): return e.element != GD.AETHER and str(e.get("trait", "")) == "" and traitsFor(e.id).size() > 0)
static func vatOpen(run: Dictionary) -> bool:
	return not (run.get("eventsMet") != null and run.eventsMet.has("vat")) and vatCan(run).size() >= int(GD.RUN.VAT.count)
static func vatOk(run: Dictionary, keys) -> bool:
	return typeof(keys) == TYPE_ARRAY and keys.size() == int(GD.RUN.VAT.count) and vatCan(run).filter(func(e): return keys.has(e.key)).size() == keys.size()
# that building as it comes out. Its trait is drawn from numbers of its own (see upgraded), so neither which other goes in with it nor
# loading a save changes it
static func vatted(run: Dictionary, e: Dictionary) -> Dictionary:
	var can := traitsFor(e.id)
	return e.merged({"trait": can[int(_ownNumbers(run, e, 0x7A17).next() * can.size())].id, "vat": true}, true)
static func _dip(run: Dictionary, ev: Dictionary, choice: Dictionary) -> bool:
	if ev.has("got") or choice.get("key") != "yes" or not vatOk(run, choice.get("keys")): return false
	ev.got = []
	for e in run.pool:
		if not choice.keys.has(e.key): continue
		e.merge(vatted(run, e), true)
		ev.got.append(e.key)
		log_(run, "%s gained %s and lost %s%% health." % [BASE(e.id).name, TRAIT(e.trait).name, jstr(GD.RUN.VAT.health)])
	return true   # the event goes on until you leave, so you see what each got, after loading a save too

# the Headsman's Purse: Gold buildings, as the mid-run boss gives them
static func prizeCands(run: Dictionary) -> Array:
	return buildingCands(run, "midboss")

# the battle is over, or the dare is void: a stop you didn't take is what it was before
static func _endDare(run: Dictionary, at = null) -> void:
	for id in run.dare.get("was", {}):
		var n = node(run, int(id))
		if n != null and (at == null or int(id) != int(at)): n.merge(run.dare.was[id], true)
	run.dare = null

static func makeEvent(run: Dictionary) -> Dictionary:
	return eventFor(run, drawEvent([run]))

# which event a stop holds, as {kind, title, id for a dare}: one that every deck in runs can take, drawn with the first run's
# numbers. Alone that is your own run; co-op gives the team's, so everyone meets the same one.
static func drawEvent(runs: Array) -> Dictionary:
	var run: Dictionary = runs[0]
	var w: Dictionary = CFG().eventWeights
	var here = node(run, run.at)
	var held: String = here.dare if here != null and here.has("dare") else ""   # the Challenge: a dare, the one the map shows unless a deck can't take it
	var kept := provingDare(run) if held == "" else ""
	var ids: Array = GD.RUN.EVENTS.map(func(e): return e.id).filter(func(id): return float(w.get(id, 0)) > 0 and id != kept and runs.all(func(r): return eventOpen(r, id)))
	var deals := {"star": GD.RUN.STAR, "vat": GD.RUN.VAT}   # no dares: they change your buildings
	if held == "": ids.append_array(deals.keys().filter(func(k): return float(deals[k].weight) > 0 and runs.all(starOpen if k == "star" else vatOpen)))
	if ids.size():
		var id: String = held if held in ids else pickWeighted(run, ids if held != "" else ["old"] + ids, func(k): return deals[k].weight if deals.has(k) else w[k])
		if deals.has(id): return {"kind": id, "title": deals[id].name}
		if id != "old": return {"kind": "bargain", "id": id, "title": EVENT(id).name}
	var N = NAMES()
	if runs.all(func(r): return upgradable(r).size() > 0) and rnd(run) < float(CFG().eventUpgradeChance):
		return {"kind": "upgrade", "title": N.upgradeEvents[ri(run, N.upgradeEvents.size())]}
	return {"kind": "retag", "title": N.retagEvents[ri(run, N.retagEvents.size())]}

# that event as one player meets it, with the choices of their own deck
static func eventFor(run: Dictionary, drawn: Dictionary) -> Dictionary:
	var ev := drawn.duplicate()
	match ev.kind:
		"bargain":
			if run.get("eventsMet") == null:
				run.eventsMet = []
			run.eventsMet.append(ev.id)
		"star":
			if run.get("eventsMet") == null: run.eventsMet = []
			run.eventsMet.append("star")
			ev.merge({"text": "Transform a building into Aether.",
				"keys": starCan(run).map(func(e): return e.key)})
		"vat":
			if run.get("eventsMet") == null: run.eventsMet = []
			run.eventsMet.append("vat")
			ev.merge({"text": "%s buildings each gain a random trait and lose %s%% health." % [jstr(GD.RUN.VAT.count), jstr(GD.RUN.VAT.health)],
				"keys": vatCan(run).map(func(e): return e.key)})
		"upgrade": ev.merge({"text": "Reroll a building for better stats.",
			"keys": upgradable(run)})
		"retag": ev.merge({"text": "Choose one building in your deck and change either its faction or its element to a tag you choose.",
			"keys": run.pool.map(func(e): return e.key), "tags": GD.FACTIONS + GD.ELEMENTS})
	return ev

static func eventChoose(run: Dictionary, choice) -> bool:
	var ev = run.event
	if run.phase != "event" or ev == null or choice == null:
		return false
	if ev.kind == "bargain":
		if not _strike(run, ev, choice):
			return false
		run.event = null
		run.phase = "map"
		return true
	if ev.kind == "vat": return _dip(run, ev, choice)
	var e = entry(run, choice.get("key"))
	if e == null:
		return false
	if ev.kind == "retag":
		var tag = choice.get("tag")
		var isF: bool = GD.FACTIONS.has(tag)
		var isE: bool = GD.ELEMENTS.has(tag)
		if not isF and not isE:
			return false
		if (isF and e.faction == tag) or (isE and e.element == tag) or (isE and Sim.sings(BASE(e.id))):
			return false
		var was: String = e.faction if isF else e.element
		if isF:
			e.faction = tag
		else:
			e.element = tag
		tune(run)
		log_(run, BASE(e.id).name + " is now " + tag + " instead of " + was + ".")
	elif ev.kind == "star":
		if not e in starCan(run):
			return false
		log_(run, BASE(e.id).name + " is now " + GD.AETHER + " instead of " + e.element + ".")
		e.merge(starTurned(e), true)
		tune(run)
	elif ev.kind == "upgrade":
		if not ev.keys.has(e.key) or not upgrade(run, [e], null, true):
			return false
	else:
		return false
	run.event = null
	run.phase = "map"
	return true

# takes a dare: key is "yes", and for the Oath of Three keys are the buildings sworn in
static func _strike(run: Dictionary, ev: Dictionary, choice: Dictionary) -> bool:
	if choice.get("key") != "yes" or ev.id == "oath" and not oathOk(run, choice.get("keys")):
		return false
	var to := dareStops(run)
	if to.is_empty(): return false
	var dare := {"id": ev.id, "stops": to.map(func(n): return int(n.id))}
	if ev.id == "oath": dare.keys = choice.keys.duplicate()
	if not run.get("team", false):
		for n in to: n.erase("echo")
	if ev.id == "gauntlet":
		dare.was = {}
		for n in to:
			if n.type == "elite": continue
			dare.was[str(int(n.id))] = {"type": n.type, "enemy": n.enemy}
			n.type = "elite"
			var mod = n.enemy.get("modifier")   # what the map says of this stop stays true
			n.enemy = makeEnemy(run, n)
			n.enemy.modifier = mod
		_spoils(run)
	run.dare = dare
	log_(run, "Accepted " + ev.title + ".")
	return true

static func upgradeNode(run: Dictionary, key) -> bool:
	if run.phase != "upgrade":
		return false
	var e = entry(run, key)
	if not upgrade(run, [e], NAMES().upgradeNode, true):
		return false
	run.phase = "map"
	return true

# ---- a rest site (Evan, 2026-12-19: "Both"): a life back, a free upgrade, or a market ----
static func campOptions(run: Dictionary) -> Dictionary:
	return {"life": run.lives < int(CFG().lives), "upgrade": upgradable(run).size() > 0, "shop": true}

static func campChoose(run: Dictionary, choice: String, key = null) -> bool:
	if run.phase != "camp":
		return false
	var C = CFG()
	if choice == "life":
		if run.lives >= int(C.lives):
			return false
		run.lives = mini(int(C.lives), int(run.lives) + int(C.campLife))
		log_(run, "Rested at the " + NAMES().camp + ": a life back (" + str(run.lives) + " of " + jstr(C.lives) + ").")
	elif choice == "upgrade":
		if not upgrade(run, [entry(run, key)], NAMES().camp, true):
			return false
	elif choice == "shop":
		run.shop = makeShop(run)
		_hideUnique(run, run.shop, true)
		run.shop.camp = true
		run.phase = "shop"
		log_(run, "Traded at the " + NAMES().camp + ".")
		return true
	else:
		return false
	run.phase = "map"
	return true

static func leave(run: Dictionary) -> bool:
	if run.phase == "start-shop": # the run begins, with the crowns you didn't spend (Evan, 2026-12-23)
		if not canStart(run):
			return false
		run.shop = null
		run.phase = "map"
		return true
	if run.phase != "shop" and run.phase != "event" and run.phase != "upgrade" and run.phase != "camp":
		return false
	run.shop = null
	run.event = null
	run.phase = "map"
	return true

static func _wholeEnemy(en: Dictionary) -> void:
	en.seed = int(en.seed); en.poolSize = int(en.poolSize)
	if en.get("adv") != null:
		en.adv.startLevel = int(en.adv.startLevel)
		if en.adv.get("peak") != null: en.adv.peak.level = int(en.adv.peak.level)
		if en.adv.get("income"): en.adv.income = float(CFG().firstHalfIncome)   # a save from before 2026-12-26 has it in the old, ten times smaller gold

# JSON gives every number back as a float: the run's ids and counters go back to whole numbers
static func fromSave(r: Dictionary) -> Dictionary:
	for k in ["seed", "rng", "lives", "nextKey", "at", "inBattle", "shopsSeen", "tier", "slots", "loop", "climbed", "boonsBought"]:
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

# ---- new run ----
# without_end: an Endless run, which has no tier of its own
static func newRun(seed_value = null, tier := 0, leader = null, without_end := false) -> Dictionary:
	GD.ensure()
	var s: int
	if seed_value == null:
		s = randi() % 1000000000
	else:
		s = Sim.Rng.to_u32(seed_value)
	var C = CFG()
	var run = {
		"v": 1, "seed": s, "rollMax": CFG().rollMax, "rng": to_i32(s ^ 0x5bd1e995), "phase": "start-shop", "lives": int(C.lives), "crowns": float(C.startCrowns),
		"pool": [], "slots": 0, "nextKey": 1, "relics": [], "tower": {"hp": 0.0, "dmg": 0.0, "bought": 0},
		"map": null, "at": null, "visited": [], "offer": null, "shop": null, "event": null,
		"battles": {"won": 0, "lost": 0}, "result": null, "log": [], "stats": {"crownsEarned": 0.0}, "inBattle": null,
	}
	if without_end: run.merge({"endless": true, "loop": 1, "climbed": 0, "boons": {}})
	run.map = makeMap(run)
	if tier > 0 and not without_end: setTier(run, tier)
	if GD.commander(leader) != null:
		run.commander = leader
		addToPool(run, commander(run).building)
	openStartShop(run)
	return run
