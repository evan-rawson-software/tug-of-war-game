# Lays out a run's map: its floors and stops, the roads between them, and what waits at each (makeMap). run.gd has the rules for walking it.
extends RefCounted

const GD := preload("res://godot/sim/game_data.gd")
const Run := preload("res://godot/run/run.gd")
const Sim := preload("res://godot/sim/sim.gd")

static func nodeType(run: Dictionary, kind: String, f: int) -> String:
	var C = Run.CFG()
	var battle = func() -> String:
		var chance := float(C.eliteChance)
		if Run.loopOf(run) > 1: chance = maxf(chance, minf(float(Run.ENDLESS().eliteMost), chance + float(Run.ENDLESS().eliteStep) * (Run.loopOf(run) - 1)))
		return "elite" if (f >= int(C.eliteFrom) and Run.rnd(run) < chance) else "battle"
	var other = func() -> String:
		var w: Dictionary = C.otherWeights
		return Run.pickWeighted(run, w.keys(), func(k): return w[k])
	if kind == "boss" or kind == "midboss":
		return kind
	if kind == "battle":
		return battle.call()
	if kind == "other":
		return other.call()
	if kind == "supply":
		return Run.pickWeighted(run, ["upgrade", "shop"], func(k): return C.otherWeights[k])
	return battle.call() if Run.rnd(run) < float(C.mixedBattleChance) else other.call()

# single stops: the bosses (nothing can fork into them)
const SINGLE := {"boss": 1, "midboss": 1}
static func isSingle(n) -> bool:
	return n != null and SINGLE.has(Run.CFG().floorPlan[int(n.floor)])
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

# a single path (Evan, 2026-12-27: "Instead of a branching map, let's try a single path"), or the branching map with `branching` on.
# The stops come in another order every run, but always fair: as many as in floorPlan, the bosses in the same places, a battle first,
# a market in each act, a Forge or a market right below each boss, never more than two fights or two other stops in a row (a boss is a
# fight too), an event only with a battle still to come before the boss (a dare it holds is about that one), and one elite in each act
# (Evan, 2026-12-30: "Yes, one in each half"), from floor eliteFrom on and not right after a boss
const MOST_IN_ROW := 2
static func pathTypes(run: Dictionary) -> Array:
	var C = Run.CFG()
	var plan: Array = C.floorPlan
	var mid := plan.find("midboss")
	var out := []
	for act in 2:
		var long: int = mid if act == 0 else plan.size() - mid - 2
		var fights: Array = C.pathFights[act]
		var n: int = int(fights[0]) + Run.ri(run, int(fights[1]) - int(fights[0]) + 1)
		var bag := []
		for i in n: bag.append("battle")
		bag.append("shop")
		bag.append_array(Run.shuffle(run, ["upgrade", "event"]).slice(0, long - n - 1))
		var after_boss: bool = act == 1 or Run.loopOf(run) > 1
		while true:
			bag = Run.shuffle(run, bag)
			if (act == 1 or bag[0] == "battle") and _fair(bag, after_boss) and _eliteSpots(bag, out.size(), after_boss).size(): break
		var spots := _eliteSpots(bag, out.size(), after_boss)
		bag[spots[Run.ri(run, spots.size())]] = "elite"
		out.append_array(bag)
		out.append("midboss" if act == 0 else "boss")
	return out

# the battles of an act that begins on floor `from` that can be its elite
static func _eliteSpots(stops: Array, from: int, after_boss: bool) -> Array:
	return range(stops.size()).filter(func(i): return stops[i] == "battle" and from + i >= int(Run.CFG().eliteFrom) and not (i == 0 and after_boss))

static func _fair(stops: Array, after_boss: bool) -> bool:
	if stops[-1] == "battle" or stops[-1] == "event" or stops.rfind("battle") < stops.rfind("event"): return false
	var row := [1 if after_boss else 0, 0]   # fights, and other stops, one after the other
	for t in stops:
		var k := 0 if t == "battle" else 1
		row[k] += 1
		row[1 - k] = 0
		if row[k] > MOST_IN_ROW: return false
	return true

static func isPath(floors: Array) -> bool:
	return floors.all(func(row): return row.size() == 1)

# the branching map: three or four stops to a floor
static func _branches(run: Dictionary, floors: Array) -> void:
	var C = Run.CFG()
	var id = 0
	var plan: Array = C.floorPlan
	for f in plan.size():
		var kind: String = plan[f]
		var w: int = 1 if SINGLE.has(kind) else int(C.widthMin) + Run.ri(run, int(C.widthMax) - int(C.widthMin) + 1)
		var row = []
		for c in w:
			row.append({"id": id, "floor": f, "col": c, "type": nodeType(run, kind, f), "next": []})
			id += 1
		if kind == "supply" and row.all(func(n): return n.type == row[0].type):   # always a Forge and a market to choose from
			row[Run.ri(run, w)].type = "shop" if row[0].type == "upgrade" else "upgrade"
		floors.append(row)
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

static func makeMap(run: Dictionary) -> Dictionary:
	var C = Run.CFG()
	var floors = []
	var path := [] if C.branching else pathTypes(run)
	for f in path.size():
		floors.append([{"id": f, "floor": f, "col": 0, "type": path[f], "next": [f + 1] if f + 1 < path.size() else []}])
	if path.is_empty(): _branches(run, floors)
	for row in floors:
		for n in row:
			if Run.isFight(n):
				n.enemy = Run.makeEnemy(run, n)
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
	Sim.Twists.deal(Run.mapSeed(run), floors, Run.loopOf(run) > 1)
	Sim.Twists.dealElites(int(run.seed), floors, run.get("elitesMet", []))
	provingGround(run, floors)
	return {"floors": floors}

# the Challenge (Evan, 2026-12-23: "Yes, build it"): one event stop between the two bosses is a dare the map names from the
# start, on n.dare. There is a stop before it from which another road leaves, so it can be passed by; on a single path you can only leave it. When a map has no such
# event, a market or an anvil makes room for one. The picks have their own numbers, so the rest of the run stays what its seed
# makes it. Co-op calls it again for the team, which only meets the dares about your own deck. Never right below the boss, who would
# be the dare's battle.
static func provingGround(run: Dictionary, floors: Array) -> void:
	if not GD.RUN.PROVING.on: return
	var can := []
	var path := isPath(floors)
	for f in range(Run.planOf(run).find("midboss") + 1, floors.size() - 2):
		for n in floors[f]:
			n.erase("dare")
			if path or floors[f - 1].any(func(p): return p.next.size() > 1 and Run._has_num(p.next, n.id)): can.append(n)
	var spots := can.filter(func(n): return n.type == "event")
	if spots.is_empty(): spots = can.filter(func(n): return n.type == "shop" or n.type == "upgrade")
	if spots.is_empty(): return
	var rng = run.rng
	run.rng = Run.to_i32(Run.mapSeed(run) ^ 0x3c6ef372)
	var n: Dictionary = spots[Run.ri(run, spots.size())]
	var w: Dictionary = Run.CFG().eventWeights
	var elites := _nextFights(floors, n).all(func(x): return x.type == "elite")
	var ids: Array = GD.RUN.EVENTS.map(func(e): return e.id).filter(func(id):
		return float(w.get(id, 0)) > 0 and not (id == "gauntlet" and elites) and Run.meant(run, id))
	if ids.size():
		n.type = "event"
		n.dare = Run.pickWeighted(run, ids, func(k): return w[k])
	run.rng = rng

# the stops of the next battle on every way from this one
static func _nextFights(floors: Array, n: Dictionary) -> Array:
	var byId := _byId(floors)
	var at: Array = n.next.map(func(id): return byId[int(id)])
	var out := []
	while at.size():
		var next := []
		for x in at:
			if Run.isFight(x): out.append(x)
			else: next.append_array(x.next.map(func(id): return byId[int(id)]))
		at = next
	return out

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
				var r = Run.rnd(run)
				if A[st.i].next.size() >= 2 or r < straight:
					st.i += 1; st.j += 1
				elif r < (1 + straight) / 2:
					st.i += 1
				else:
					st.j += 1
			link.call()
