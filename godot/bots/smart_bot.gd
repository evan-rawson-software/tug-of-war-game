# The careful battle bot, for measuring balance: it builds around one strong spawner (its carry), puts auras where they touch it,
# and buys whatever adds the most strength for its gold, weighed by how well each building did in earlier test runs (godot/data/building_ratings.json).
# It plays side 0 (or `me`). run_bot.gd plays whole runs with it and sims.gd plays many at once.
extends RefCounted

const GD := preload("res://godot/sim/game_data.gd")
const Sim := preload("res://godot/sim/sim.gd")
const Value := preload("res://godot/bots/value_bot.gd")
const RATINGS := "res://godot/data/building_ratings.json"

# how the bot weighs things; sims.gd can change any of them
const DEFAULTS := {
	"strong": false,    # plays with better habits (STRONG) and newer ratings. The aim for win rates is set with it off
	"carry_up": 1.6,    # an upgrade of the carry counts this much against any other
	"up": 1.0,          # an upgrade's strength counts this much against a new building's
	"copy": 0.9,        # a second copy of a building counts this much
	"own": 1.5,         # the commander's own building counts this much, so that it is played
	"elements": true,   # weighs a spawner by how its element does against the units the enemy had last round
	"pick_up": true,    # back into the inventory with a building to make room for a stronger one, and into the base again when there is room
	"mine_to": 6,       # the last round it still digs the gold mine deeper
	"paths": {},        # building id -> "A" or "B": always that upgrade path
	"random_paths": false,
	"road": "match",    # Split Lane: how it shares its buildings out over the two roads (Sim.pickRoads)
	"tower": 0,         # upgrades the tower to this level (0: never, as the aim for win rates is set)
	"tower_from": 1,    # from this round on
	"tower_per": 1,     # at most this many levels a round
	"tower_hurt": 1.0,  # only while the tower's life is at or below this share
	"tower_el": "",     # the element it picks with the first level: a name, "none" to leave it unpicked, else the one that helps its bonuses most
	"tower_fa": "",     # the faction it picks at level 3, the same way
	"tower_fit": 0,     # goes past the first level only while picking a faction would switch on a bonus of this many buildings (2, 4 or 6) or more
}
const STRONG := {"carry_up": 1.0, "up": 0.45}

var o: Dictionary
var rating: Dictionary
var path_rand: Value.Rand   # for random_paths
var me := 0                 # the side it builds for: 0, or 2, 4 and 6 for the other players of a co-op battle

func _init(options := {}) -> void:
	GD.ensure()
	o = DEFAULTS.merged(STRONG if options.get("strong", false) else {}, true).merged(options, true)
	rating = o.ratings if o.has("ratings") else JSON.parse_string(FileAccess.get_file_as_string(RATINGS))["strong" if o.strong else "ordinary"]

func rate(def: Dictionary) -> float:
	return float(rating.get(Sim.base_id(def), 0.0))

# the strength it buys by. For a building sims.gd changed for a test, that is its strength before the change (old_units), or the bot
# would pour its gold into whatever got a buff and make the buff look bad
func power(def: Dictionary, level: int) -> float:
	var was = o.get("old_units", {}).get(Sim.base_id(def))
	if was == null: return Value.power(def, level)
	var now: Dictionary = GD.DEF[Sim.base_id(def)].unit
	var u: Dictionary = def.unit.merged({"n": was.n, "hp": was.hp * def.unit.hp / now.hp, "dmg": was.dmg * def.unit.dmg / now.dmg}, true)
	return Value.power({"unit": u}, level)

# how good a building is as the carry
func carry_val(def: Dictionary) -> float:
	return rate(def) + (power(def, 1) / def.cost if def.kind == "spawner" else 0.0)

func path_for(st: Dictionary, si: int, b: Sim.Building) -> String:
	var id := Sim.base_id(b.def)
	if o.paths.has(id): return o.paths[id]
	if o.random_paths: return "A" if path_rand.next() < 0.5 else "B"
	return Sim.bestPath(st, si, b)

# a building that isn't there yet, to ask what it would touch
static func ghost(def: Dictionary, at: Array) -> Dictionary:
	var f := Sim.foot(def, at[2])
	return {"uid": -1, "def": def, "x": at[0], "y": at[1], "w": f.x, "h": f.y, "rot": at[2], "path": null}

# the best place for a building: auras and spawners together, the carry's surroundings kept free for auras, and near the middle.
# [x, y, turn] or null. paid: one from the inventory
static func spot(side: Sim.SideState, def: Dictionary, carry, paid := false) -> Variant:
	if not paid and Sim.cost(side, def) > side.gold: return null
	var best = null
	var bs := -1e9
	var aura: bool = def.kind == "aura"
	var mx: float = (GD.CFG.gridW - 1) / 2.0
	var my: float = (GD.CFG.gridH - 1) / 2.0
	for rot in Sim.turns(def):
		for y in int(GD.CFG.gridH):
			for x in int(GD.CFG.gridW):
				if not Sim.canPlace(side, def, x, y, rot): continue
				var g := ghost(def, [x, y, rot])
				var real := Sim.neighbors(side, g)
				var v := 0.0
				if not aura:
					for n in real:
						if n.def.kind == "aura": v += 2.0
				for n in Sim.auraTouch(side, g):
					if aura and n.def.kind == "spawner": v += 2.0 + (6.0 if carry != null and is_same(n, carry) else 0.0)
					elif not aura and n.def.kind == "aura" and not Sim.has_same(real, n): v += 2.0
				if carry != null and not aura and Sim.has_same(real, carry): v -= 1.5
				v += 1.2 * Sim.leyPull(side, g)
				if Sim.truthy(side.rules.get("hermit")) and not aura and (carry == null or not is_same(carry.def, def)):
					# Hermit's Lantern: away from the others, and never beside one that stands alone
					v -= 1.5 * real.filter(func(n): return n.def.kind != "aura").size()
				if Sim.truthy(side.rules.get("thread")) and not aura:   # Weaver's Spindle: beside buildings with another trait than its own
					for n in real:
						if n.def.kind == "spawner" and (n.def.has("trait") or def.has("trait")) and n.def.get("trait") != def.get("trait"): v += 2.0
				if Sim.truthy(side.rules.get("mason")): v += 1.6 * _rows(side, g)
				v -= 0.05 * (absf(x + (g.w - 1) / 2.0 - mx) + absf(y + (g.h - 1) / 2.0 - my))
				if v > bs:
					bs = v; best = [x, y, rot]
	return best

# Mason's Level: how much nearer a building here brings the rows it stands on to being full: 2 for each it fills, else the share it covers
static func _rows(side: Sim.SideState, g: Dictionary) -> float:
	var open := {}
	var full := {}
	for c in side.unlocked:
		open[c.y] = open.get(c.y, 0) + 1
		if side.cells.has(c): full[c.y] = full.get(c.y, 0) + 1
	var mine := {}
	for c in Sim.tilesAt(g.def, g.x, g.y, g.rot): mine[c.y] = mine.get(c.y, 0) + 1
	var v := 0.0
	for y in mine:
		if open.get(y, 0) >= int(GD.CFG.rowMin): v += 2.0 if full.get(y, 0) + mine[y] == open[y] else float(full.get(y, 0) + mine[y]) / open[y]
	return v

# the buildings to pick up so that this one has a place, those worth least together: [what they are worth, their uids, x, y, turn], or null.
# The carry and the auras beside it stay. worth: (building) -> number
static func way_for(side: Sim.SideState, def: Dictionary, carry, worth: Callable) -> Variant:
	var stay := {}
	if carry != null:
		stay[carry.uid] = true
		for n in Sim.auraTouch(side, carry):
			if n.def.kind == "aura": stay[n.uid] = true
	var v := {}
	for b: Sim.Building in side.placed: v[b.uid] = worth.call(b)
	var best = null
	for rot in Sim.turns(def):
		for y in int(GD.CFG.gridH):
			for x in int(GD.CFG.gridW):
				var out := []
				var sum := 0.0
				for c in Sim.tilesAt(def, x, y, rot):
					var u = side.cells.get(c)
					if not side.unlocked.has(c) or stay.has(u): sum = INF; break
					if u != null and not u in out: out.append(u); sum += v[u]
				if sum < (best[0] if best != null else INF): best = [sum, out, x, y, rot]
	return best

# places a building where way_for says, those in its way going back to the inventory. b: one from the inventory, or null for a new one
func swap_in(st: Dictionary, way: Array, def: Dictionary, b) -> bool:
	for u in way[1]: Sim.lift(st, me, u)
	if b != null: return Sim.put(st, me, b.uid, way[2], way[3], way[4])
	return Value.put(st, def.id, way.slice(2), path_for, me) != null

# puts what is in the inventory back into the base, the strongest first, where there is room or something weaker stands
func bring_back(st: Dictionary, carry, worth: Callable) -> void:
	var side: Sim.SideState = st.sides[me]
	for guard in 12:
		var did := false
		for b: Sim.Building in Sim.ssort(side.stored, func(p, q): return worth.call(q) - worth.call(p)):
			var at = spot(side, b.def, carry, true)
			if at != null: did = Sim.put(st, me, b.uid, at[0], at[1], at[2])
			else:
				var way = way_for(side, b.def, carry, worth)
				if way != null and way[0] * 1.05 < worth.call(b): did = swap_in(st, way, b.def, b)
			if did: break
		if not did: return

func put(st: Dictionary, def: Dictionary, carry) -> bool:
	var at = spot(st.sides[me], def, carry)
	return at != null and Value.put(st, def.id, at, path_for, me) != null

static func placed_of(side: Sim.SideState, def: Dictionary) -> Variant:
	for b: Sim.Building in side.placed:
		if is_same(b.def, def): return b
	return null

static func _room(side: Sim.SideState, def: Dictionary) -> bool:
	return Value.spot(side, def) != null

# the spawner it builds around: the one asked for, else the strongest for its gold
func carry_def(ids: Array, want := "") -> Variant:
	var list := Sim.ssort(ids.map(func(id): return GD.DEF[id]).filter(func(d): return d.kind == "spawner"), func(a, b): return carry_val(b) - carry_val(a))
	if want != "" and ids.has(want): return GD.DEF[want]
	return list[0] if list.size() else null

# the element whose bonus one more building takes furthest: one that switches a step on, the higher the better, else the one it has most of
static func tower_element(side: Sim.SideState) -> String:
	var worth := func(el: String) -> float:
		var c: int = Sim.sideCounts(side, el, side.towerFa)[el]
		return c + (10.0 if c in [2, 4, 6] else 0.0)
	return Sim.ssort(GD.ELEMENTS, func(a, b): return worth.call(b) - worth.call(a))[0]

# the faction to pick, by the same rule: [its name, the step it switches on or 0]
static func tower_faction(st: Dictionary, side: Sim.SideState) -> Array:
	var count := func(f: String) -> int: return Sim.sideCounts(side, side.towerEl, f)[f]
	var worth := func(f: String) -> float: return count.call(f) + (10.0 if count.call(f) in [2, 4, 6] else 0.0)
	var f: String = Sim.ssort(Sim.towerFactions(st, side.team), func(a, b): return worth.call(b) - worth.call(a))[0]
	return [f, count.call(f) if count.call(f) in [2, 4, 6] else 0]

func tower(st: Dictionary) -> void:
	var side: Sim.SideState = st.sides[me]
	var t: Sim.SideState = st.sides[side.team]   # a co-op team's one tower
	var upto := int(o.tower)
	if Sim.truthy(side.rules.get("spires")): upto = maxi(upto, 1 if st.round < 5 else int(GD.CFG.towerFactionAt))   # Twin Spires: its element, then its faction
	if Sim.truthy(side.rules.get("keystone")) and upto > 0: upto = mini(int(GD.CFG.towerMax), maxi(upto, 1 + st.round / 3))   # Keystone: a level every 3 rounds
	for i in int(o.tower_per):
		if int(o.tower_fit) and t.towerLvl >= 1 and t.towerLvl < int(GD.CFG.towerFactionAt) and tower_faction(st, side)[1] < int(o.tower_fit): break
		if t.towerLvl >= upto or st.round < int(o.tower_from) or t.towerHp > t.towerMaxHp * float(o.tower_hurt) or not Sim.upgradeTower(st, me): break
	if Sim.needsElement(side) and o.tower_el != "none": Sim.chooseElement(st, me, o.tower_el if o.tower_el != "" else tower_element(side))
	if Sim.needsFaction(t) and o.tower_fa != "none": Sim.chooseFaction(st, me, o.tower_fa if o.tower_fa != "" else tower_faction(st, side)[0])

# one build phase
func build(st: Dictionary, ids: Array, want := "") -> void:
	_buy(st, ids, want)
	if Sim.riven(st): Sim.pickRoads(st, me, o.road)

func _buy(st: Dictionary, ids: Array, want: String) -> void:
	var side: Sim.SideState = st.sides[me]
	if side.burnt != null: ids = ids.filter(func(id): return Sim.has_same(side.loadout, GD.DEF[id]))   # Ashfall took one: another leads now
	var defs := ids.map(func(id): return GD.DEF[id])
	var seen = Sim.seenArmy(st, me) if o.elements else null
	var ring := func(d: Dictionary) -> float:
		var f := Sim.elementFit(d.element, seen)
		return f.x * f.y
	var spawners := Sim.ssort(defs.filter(func(d): return d.kind == "spawner"), func(a, b): return carry_val(b) - carry_val(a))
	var cd = carry_def(ids, want)
	if cd == null: return
	if st.round >= 2 and st.round <= o.mine_to and side.mine < mini(6 if Sim.truthy(side.rules.get("shaft")) else 4, st.round - 1): Sim.upgradeMine(st, me)
	var even: bool = Sim.truthy(side.rules.get("scales"))
	if side.placed.size(): tower(st)
	var worth := func(b: Sim.Building) -> float:
		return (power(b.def, b.level) * (1.0 + rate(b.def)) * ring.call(b.def) if not Sim.sleeps(st, b) else 1.0) if b.def.kind == "spawner" else 40.0
	for g in 40:
		var carry = placed_of(side, cd)
		if side.stored.size(): bring_back(st, carry, worth)
		if carry == null:
			if side.gold >= Sim.cost(side, cd) and put(st, cd, null): continue
			# can't afford it in the first round: the cheapest other spawner holds the lane meanwhile
			if st.round <= 1 and side.gold < Sim.cost(side, cd):
				var cheap := Sim.ssort(spawners.filter(func(d): return not is_same(d, cd) and Sim.cost(side, d) <= side.gold and placed_of(side, d) == null),
					func(a, b): return Sim.cost(side, a) - Sim.cost(side, b))
				if cheap.size() and put(st, cheap[0], null): continue
			return
		# Balanced Scales: a level for all of them at once or for none
		if even and side.placed.size() >= int(GD.CFG.scalesMin):
			var low: int = side.placed.reduce(func(m, b): return mini(m, b.level), 99)
			var late: Array = side.placed.filter(func(b): return b.level == low)
			var sum: float = late.reduce(func(m, b): return m + Sim.upgradeCost(side, b), 0.0)
			if late.size() < side.placed.size() or sum <= side.gold and (side.placed.size() >= 4 or st.round > 4):
				if sum > side.gold: return
				for b in late: Sim.upgrade(st, me, b.uid, path_for(st, me, b))
				continue
		# everything it could buy: [worth for its gold, what to do]
		var opts := []
		var here := {}
		for b: Sim.Building in side.placed: here[Sim.base_id(b.def)] = true
		for d in defs:
			if d.kind != "aura" or here.has(Sim.base_id(d)) or Sim.cost(side, d) > side.gold: continue
			var at = spot(side, d, carry)
			if at == null: continue
			var touch := Sim.auraTouch(side, ghost(d, at))
			if not Sim.has_same(touch, carry): continue
			var more := 0.6 * (_spawners(touch) - 1) if Sim.truthy(side.rules.get("lattice")) else 0.0
			if d.aura.get("champion") and int(carry.def.unit.n) > 1: more += 2.0
			if d.has("commander"): more += 1.0
			opts.append([(3.0 + more) / Sim.cost(side, d) * 100.0, func(): return put(st, d, placed_of(side, cd))])
		var lone: bool = Sim.truthy(side.rules.get("lone"))
		for d in spawners:
			var c := Sim.cost(side, d)
			if c > side.gold or Sim.usedUp(side, d): continue
			var k: float = (0.25 if lone else float(o.copy)) if here.has(Sim.base_id(d)) else (1.15 if lone else 1.0)
			if d.has("commander"): k *= o.own
			if even: k *= 1.5 if side.placed.size() < 4 else 1.0 if carry.level == 1 else 0.3
			if Sim.truthy(side.rules.get("motley")) and _brings(side, d) == 2: k *= 1.3   # Patchwork Cloak: one more bonus
			if Sim.truthy(side.rules.get("bell")): k *= 1.4    # it comes twice this round
			if Sim.truthy(side.rules.get("drill")) and d.unit.kind != cd.unit.kind and Sim.pennantKinds(side) == 1: k *= 0.35   # it would end the bonus
			var w: float = power(d, 1) * (1.0 + rate(d)) * ring.call(d)
			if o.pick_up and not _room(side, d):
				var way = way_for(side, d, carry, worth)
				if way != null and w > way[0] * 1.05: opts.append([(w - way[0]) / c * k, func(): return swap_in(st, way, d, null)])
				continue
			opts.append([w / c * k, func(): return put(st, d, placed_of(side, cd))])
		var up := func(b: Sim.Building): return func(): return Sim.upgrade(st, me, b.uid, path_for(st, me, b))
		for b: Sim.Building in side.placed:
			if b.def.kind != "spawner" or even: continue
			var c := Sim.upgradeCost(side, b)
			if c > side.gold: continue
			var gain: float = (power(b.def, b.level + 1) - power(b.def, b.level)) * o.up * Sim.leyWorth(side, b)
			if Sim.truthy(side.rules.get("both")) and is_same(b, carry) and b.level < int(GD.CFG.pathLevel): gain *= 1.25   # both paths are near
			opts.append([gain * (o.carry_up if is_same(b, carry) else 1.0) * (1.0 + rate(b.def)) / maxf(1.0, c) * ring.call(b.def), up.call(b)])
		for b: Sim.Building in side.placed:
			if b.def.kind != "aura" or even: continue
			var touch := Sim.auraTouch(side, b)
			if not Sim.has_same(touch, carry): continue
			var c := Sim.upgradeCost(side, b)
			if c > side.gold or Sim.supportTotal(Sim.effectiveSpec(side, carry).sup) >= GD.CFG.supportCap - 1e-9: continue
			var more := 0.3 * (_spawners(touch) - 1) if Sim.truthy(side.rules.get("lattice")) else 0.0
			opts.append([power(carry.def, carry.level) * GD.CFG.supportStep / maxf(1.0, c) * 0.8 * (1.0 + more), up.call(b)])
		var did := false
		for op in Sim.ssort(opts, func(a, b): return b[0] - a[0]):
			if op[1].call():
				did = true
				break
		if not did: break
	if Sim.truthy(side.rules.get("trunk")): _pack(st, defs)

# the highest step of 2, 4 or 6 that one more of this building would switch on for you, or 0
static func _brings(side: Sim.SideState, d: Dictionary) -> int:
	if (side.placed + side.stored).any(func(b): return Sim.base_id(b.def) == Sim.base_id(d)): return 0
	var out := 0
	for tag in [d.faction, d.element]:
		var n: int = side.counts.get(tag, 0) + 1
		if n in [2, 4, 6]: out = maxi(out, n)
	return out

# Traveler's Trunk: buys buildings only for the bonus they bring, and packs them away again: each is set down where something else stands, picked up, and what stood there put back
func _pack(st: Dictionary, defs: Array) -> void:
	var side: Sim.SideState = st.sides[me]
	for d in Sim.ssort(defs, func(a, b): return Sim.cost(side, a) - Sim.cost(side, b)):
		if Sim.usedUp(side, d) or Sim.cost(side, d) > side.gold or _brings(side, d) < 4: continue
		if Value.spot(side, d) != null and Value.put(st, d.id, Value.spot(side, d), path_for, me) != null: continue   # there is room: it stays
		var way = way_for(side, d, null, func(_b): return 1.0)
		if way == null: continue
		var was: Array = way[1].map(func(u): var b = Sim.byUid(side, u); return [u, b.x, b.y, b.rot])
		for x in was: Sim.lift(st, me, x[0])
		var b = Value.put(st, d.id, way.slice(2), path_for, me)
		if b != null: Sim.lift(st, me, side.placed[-1].uid)
		for x in was: Sim.put(st, me, x[0], x[1], x[2], x[3])

static func _spawners(list: Array) -> int:
	return list.filter(func(n): return n.def.kind == "spawner").size()

# plays a battle to its end (or max_rounds); true when side 0 won
func fight(st: Dictionary, ids: Array, want := "", max_rounds := 60) -> bool:
	var dt := float(GD.CFG.dt)
	while st.phase != "over" and st.round < max_rounds:
		build(st, ids, want)
		Sim.startRound(st)
		while st.phase == "combat": Sim.tick(st, dt)
	return Value.won(st)
