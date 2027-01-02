# How the enemy builds: what it buys, where it puts it, the path it takes, and which road of a split lane its buildings send down.
# The test players and the stand-in for a co-op player who left use parts of it. The same rules on order as in sim.gd.
extends RefCounted

const GD := preload("res://godot/sim/game_data.gd")
const Sim := preload("res://godot/sim/sim.gd")

static func aiScore(st: Dictionary, def: Dictionary, info, ei: int = 1) -> float:
	var side: Sim.SideState = st.sides[ei if ei else 1]
	var s = 0.0
	var already = false
	for b in side.placed:
		if is_same(b.def, def):
			already = true; break
	if def.kind == "spawner":
		s = 3
		if info != null and info.n > 0:
			var off = 0.0
			var de = 0.0
			for a in Sim.ATYPES:
				off += (info.armor[a] / info.n) * float(GD.TYPE_TABLE[def.unit.dt][a])
			for d in Sim.DTYPES:
				de += (info.dmg[d] / info.n) / float(GD.TYPE_TABLE[d]["Unarmored" if side.twists.has("rust") else def.unit.at])
			var ring := Vector2.ONE + Sim.C("aiElements") * (Sim.elementFit(def.element, info) - Vector2.ONE)   # Evan, 2026-12-22: "Make sure the ai gets updated to choose elements by counters"
			s += 10 * (off * ring.x + de * ring.y - 2)
			var fly: float = info.fly / info.n
			var air: bool = def.unit.kind == "ranged" or def.unit.kind == "caster" or def.unit.kind == "flying" or Sim.truthy(def.unit.traits.get("reach"))
			if fly > 0.25:
				s += 4 if air else -4
	else:
		var nsp = 0
		for b in side.placed:
			if b.def.kind == "spawner": nsp += 1
		s = -5.0 if already else 2 + 1.5 * nsp
	if not already or def.faction == "Automata":   # Automata copies count for their own bonus
		for tag in [def.faction, def.element] if not already else ["Automata"]:
			var c: int = side.counts.get(tag, 0) + 1
			s += 4 if c in GD.steps(tag) else 1
	if already and def.kind == "spawner":
		var auto = side.lv("Automata")   # Assembly Line: a copy strengthens the others
		if auto >= 4 or (auto >= 2 and def.faction == "Automata"): s += 2
	return s

# the enemy tries every spot and every way round. It wants auras touching spawners; after that it packs snugly (each side against
# another building, or a tile that isn't open) and toward the middle, so big shapes still find room. The spot: (x, y, turn) or null
static func aiSpot(st: Dictionary, def: Dictionary, ei: int = 1):
	var side: Sim.SideState = st.sides[ei]
	var best = null
	var bs = -1e9
	var cx = (Sim.C("gridW") - 1) / 2
	var cy = (Sim.C("gridH") - 1) / 2
	var fake = Sim.Building.new()
	fake.uid = -1; fake.def = def
	var beasts: bool = def.kind == "spawner" and (side.lv("Beastkin") >= 4 or def.faction == "Beastkin")
	for rot in Sim.turns(def): for y in int(Sim.C("gridH")):
		for x in int(Sim.C("gridW")):
			if not Sim.canPlace(side, def, x, y, rot):
				continue
			fake.x = x; fake.y = y; fake.rot = rot
			var v = 0.0
			for n in Sim.neighbors(side, fake):
				if def.kind == "aura" and n.def.kind == "spawner": v += 1.5
				if def.kind == "spawner" and n.def.kind == "aura": v += 1.5
			var cs = Sim.tilesOf(fake)
			var snug = 0
			var far = 0.0
			for c in cs:
				far += absf(c.x - cx) + absf(c.y - cy)
				for o in Sim.SIDES:
					var k: Vector2i = c + o
					if (side.cells.has(k) or not side.unlocked.has(k)) and not cs.has(k):
						snug += 1
			v += Sim.leyPull(side, fake)
			# Open Range: these want room around them, not a snug fit
			if beasts: v += 0.2 * Sim.openAround(side, fake)
			else: v += 0.05 * snug
			v -= 0.05 * far / cs.size()
			if v > bs:
				bs = v
				best = Vector3i(x, y, rot)
	return best

# what the enemy goes by with sight (difficulty tier Watchful Foes; Evan: "it reads your placed buildings and levels to counter
# what will spawn next round"): one round of units from every spawner in the bases it faces. null while they are empty
static func seenBase(st: Dictionary):
	var t := Sim.newTally()
	for s in st.sides:
		if s.team == 1: continue
		for b in s.placed:
			var u = Sim.effectiveSpec(s, b) if b.def.kind == "spawner" else null
			if u == null: continue
			var w: float = float(u.n) * float(u.hp) * float(u.dmg) / float(u.ivl)
			t.dmg[u.dt] += w
			t.armor[u.at] += w
			t.kind[u.kind] = t.kind.get(u.kind, 0.0) + w
			var el := Sim.elementIn(s, Sim.madeAs(s, b))   # as its units will have it
			t.el[el] = t.el.get(el, 0.0) + w
			if u.kind == "flying": t.fly += w
			t.n += w
	return t if t.n > 0 else null

static func seenArmy(st: Dictionary, si: int):
	var side: Sim.SideState = st.sides[si]
	if side.team == 1:
		if Sim.truthy(st.ai.get("sight")): return seenBase(st)
		return st.history.get(st.round - 1 - int(st.ai.delay))
	return st.history1.get(st.round - 1)

static func pathFit(st: Dictionary, si: int, b: Sim.Building, path: String) -> float:
	var paths = b.def.get("paths")
	var p = paths.get(path) if paths != null else null
	if p == null:
		return -1e9
	var f: Dictionary = p.get("fit") if p.get("fit") != null else {}
	var info = seenArmy(st, si)
	var s = Sim.num(f.get("base"))
	if info != null and info.n > 0:
		var k: Dictionary = info.get("kind", {})
		var n: float = info.n
		s += 4 * (Sim.num(f.get("fly")) * (info.fly / n) + Sim.num(f.get("melee")) * (Sim.num(k.get("melee")) / n) + Sim.num(f.get("ranged")) * ((Sim.num(k.get("ranged")) + Sim.num(k.get("caster"))) / n) +
			Sim.num(f.get("phys")) * ((info.dmg.Piercing + info.dmg.Slashing) / n) + Sim.num(f.get("magic")) * (info.dmg.Magic / n))
	return s

static func bestPath(st: Dictionary, si: int, b: Sim.Building) -> String:
	return "B" if pathFit(st, si, b, "B") > pathFit(st, si, b, "A") else "A"

static func aiBuild(st: Dictionary) -> void:
	for s in st.sides:
		if s.team == 1:
			aiBuildOne(st, s.idx)
			if Sim.riven(st): pickRoads(st, s.idx, "press")
			if Sim.Outpost.on(st): Sim.Outpost.pickBest(st, s.idx)

# ---------- Split Lane: who goes where ----------
# how much a building sends next, for weighing one road against the other
static func roadWorth(side: Sim.SideState, b: Sim.Building) -> float:
	var u = Sim.effectiveSpec(side, b) if b.def.kind == "spawner" else null
	return float(u.n) * sqrt(float(u.hp) * float(u.dmg) / float(u.ivl)) if u != null else 0.0

# what a team has on each road: its units there and what its bases send there next. but: a side whose base is left out
static func roadPower(st: Dictionary, team: int, but = null) -> Array:
	var out := [0.0, 0.0]
	for u in st.bySide[team]:
		if not u.dead: out[u.strip] += sqrt((u.hp + u.shield) * u.dmg / u.ivl)
	for s: Sim.SideState in st.sides:
		if s.team == team and s != but:
			for b in s.placed:
				if b.strip >= 0: out[b.strip] += roadWorth(s, b)
	return out

# Which road each of a side's buildings takes, by one of these plans:
#   press   the enemy's: he sends two thirds (riven.share) down the road you guard least, and looks again every second round (riven.hold).
#           He chooses as the round ends, before you do, so his roads are on show while you pick yours
#   match   the test player's, and for a co-op player who left: shares his army out as the enemy has
#   even, one   half on each, all on one: to compare with (smart_bot.gd, `road`)
# 399 mid-run bosses saved from runs (2026-12-24): a test player who matches him wins 72%, one who splits evenly 73%, one who sends all
# down one road 42%; without the split 71%
static func pickRoads(st: Dictionary, si: int, plan: String) -> void:
	var side: Sim.SideState = st.sides[si]
	var foe := roadPower(st, 1 - side.team)
	var all: float = foe[0] + foe[1]
	var share := 0.5   # the top lane's
	match plan:
		"press":
			if (st.round - 1) % int(st.twists.riven.hold) == 0:
				side.lean = 1 if foe[1] < foe[0] or (foe[0] == foe[1] and int(Sim.orf(st.enemy.get("seed"), 1.0)) % 2 == 1) else 0
			share = float(st.twists.riven.share) if side.lean == 0 else 1 - float(st.twists.riven.share)
		"match": share = foe[0] / all if all > 0 else 0.5
		"one": share = 1.0
	var mine := roadPower(st, side.team, side) if plan != "press" else [0.0, 0.0]
	var total: float = mine[0] + mine[1]
	var l := []
	for b in side.placed:
		if b.def.kind == "spawner":
			l.append([roadWorth(side, b), b])
			total += l[-1][0]
	for x in Sim.ssort(l, func(a, b): return b[0] - a[0]):   # the strongest first, each to the road that lacks most
		var k := 0 if share * total - mine[0] >= (1 - share) * total - mine[1] else 1
		Sim.setLane(st, si, x[1].uid, k)
		mine[k] += x[0]

# ei may also be the side of a co-op player who left (battle_controller.gd _stand_in): it goes by what the enemy sent last round
static func aiBuildOne(st: Dictionary, ei: int) -> void:
	var side: Sim.SideState = st.sides[ei]
	var team := ei & 1
	var pool: Array = side.loadout
	var r = st.rng
	var foe = side.foe if side.foe != null else st.enemy
	var sight: bool = team == 1 and Sim.truthy(st.ai.get("sight"))
	var info = st.history1.get(st.round - 1) if team == 0 else seenBase(st) if sight else st.history.get(st.round - 1 - int(st.ai.delay))
	var pickPaths = func():
		for b in side.placed.duplicate():
			if Sim.needsPath(b, b.level):
				Sim.choosePath(st, ei, b.uid, bestPath(st, ei, b))
	var aiUp = func(b): Sim.upgrade(st, ei, b.uid, bestPath(st, ei, b))
	var tryPlace = func(id) -> bool:
		var def: Dictionary = GD.DEF[id]
		if side.gold < Sim.cost(side, def):
			return false
		var sp = aiSpot(st, def, ei)
		var ok: bool = Sim.place(st, ei, id, sp.x, sp.y, sp.z) != null if sp != null else false
		if ok:
			pickPaths.call()
		return ok
	pickPaths.call()
	for id in foe.opening:
		var have = false
		for b in side.placed:
			if Sim.base_id(b.def) == id:
				have = true; break
		if not have and st.round <= 3:
			tryPlace.call(id)
	if st.round == 1 and not side.twists.has("veins"):   # with a full war chest it spends the rest at once
		return
	var mine = Sim.armyValue(st, team)
	var theirs = Sim.armyValue(st, 1 - team)
	var ratio: float = mine / theirs if theirs > 0 else (2.0 if mine > 0 else 1.0)
	var mc = Sim.mineCost(side)
	var saving = false
	# with sight it rushes while your mine is ahead of its own, and else digs even when a little behind in units
	var dig := 1.0
	if sight: dig = INF if st.sides[ei ^ 1].mine > side.mine else float(st.ai.dig)
	if ratio >= dig and mc != null and side.mine < st.round:
		if side.gold >= mc:
			Sim.upgradeMine(st, ei)
		elif ratio >= 1.15 and side.gold + Sim.incomePreview(side, st.round) >= mc:
			saving = true
	if info != null and side.placed.size() >= 4:
		var sp = []
		for b in side.placed:
			if b.def.kind == "spawner" and b.placedRound <= st.round - 2:
				sp.append([aiScore(st, b.def, info, ei), b])
		var ws = Sim.ssort(sp, func(a, b): return a[0] - b[0])
		var worst = ws[0] if ws.size() else null
		var bp = []
		for d in pool:
			if d.kind == "spawner" and not Sim.usedUp(side, d): bp.append(aiScore(st, d, info, ei))
		var bps = Sim.ssort(bp, func(a, b): return b - a)
		var bestPool = bps[0] if bps.size() else null
		# JS: bestPool > worst[0] + 8 with bestPool undefined is false
		if worst != null and worst[0] < -1 and bestPool != null and bestPool > worst[0] + 8:
			Sim.sell(st, ei, worst[1].uid)
	if saving:
		return
	var strength = func(b, L): return float(b.def.unit.n) * Sim.levelMult(L)
	var upGain = func(b): return (strength.call(b, b.level + 1) - strength.call(b, b.level)) / strength.call(b, 1)
	for guard in 18:
		var ups = []
		for b in side.placed:
			if b.def.kind == "spawner":
				var x = [Sim.upgradeCost(side, b), aiScore(st, b.def, info, ei), b]
				if x[0] <= side.gold and x[1] > 0:
					ups.append(x)
		var opts = []
		for d in pool:
			var at = aiSpot(st, d, ei) if not Sim.usedUp(side, d) and Sim.cost(side, d) <= side.gold else null
			if at != null:
				var sc = aiScore(st, d, info, ei)
				if d.kind == "spawner" and side.twists.has("ley"): sc *= Sim.leyWorth(side, {"def": d, "x": at.x, "y": at.y, "rot": at.z})
				if sc > 0:
					opts.append([sc, d])
		opts = Sim.ssort(opts, func(a, b): return b[0] - a[0])
		var pick = opts[0] if opts.size() else null
		if pick != null and opts.size() > 1 and r.next() < float(st.ai.mistake):
			pick = opts[mini(opts.size() - 1, 1 + int(floorf(r.next() * 2)))]
		var upv = Sim.ssort(ups.map(func(x): return [x[1] * upGain.call(x[2]) * Sim.leyWorth(side, x[2]) / maxf(Sim.C("priceStep"), x[0]), x[2]]), func(a, b): return b[0] - a[0])
		var bestUp = upv[0] if upv.size() else null
		var newVal: float = pick[0] / Sim.cost(side, pick[1]) if pick != null else -1.0
		if bestUp != null and bestUp[0] > newVal:
			aiUp.call(bestUp[1])
			continue
		if pick == null or not tryPlace.call(pick[1].id):
			break
	for guard in 6:
		var ups = []
		for b in side.placed:
			var x = [Sim.upgradeCost(side, b), aiScore(st, b.def, info, ei), b]
			if x[0] <= side.gold:
				ups.append(x)
		ups = Sim.ssort(ups, func(a, b): return b[1] - a[1])
		if not ups.size():
			break
		aiUp.call(ups[0][2])

# ---------- the tower's picks ----------
# the element whose bonus one more building takes furthest: one that switches a step on, the higher the better, else the one it has most
# of: [its name, the step it switches on or 0]
static func towerElement(side: Sim.SideState) -> Array:
	return _pick(GD.ELEMENTS, func(el: String) -> int: return Sim.sideCounts(side, el, side.towerFa)[el])

# the faction to pick, by the same rule
static func towerFaction(side: Sim.SideState) -> Array:
	return _pick(Sim.towerFactions(side), func(f: String) -> int: return Sim.sideCounts(side, side.towerEl, f)[f])

static func _pick(of: Array, count: Callable) -> Array:
	var n := of.map(func(x): return count.call(x))
	var worth := n.map(func(c): return c + (10 if c in GD.STEPS else 0))
	var k := worth.find(worth.max())
	return [of[k], n[k] if n[k] in GD.STEPS else 0]

# ---------- a co-op player who isn't there ----------
# builds their base with their buildings and their gold. A tower level only once its element switches on a bonus of 4 or 6; what
# they had left to pick is picked
static func _makeRoom(st: Dictionary, side: Sim.SideState) -> void:
	for guard in 3:
		if not Sim.Land.sells(side): return
		var left := side.loadout.filter(func(d): return not Sim.usedUp(side, d))
		if left.is_empty() or left.any(func(d): return aiSpot(st, d, side.idx) != null): return
		var at: Array = Sim.Land.best_for(side, left)
		if at.is_empty() or side.gold < Sim.Land.price(side) + left.map(func(d): return Sim.cost(side, d)).min(): return
		Sim.place(st, side.idx, Sim.Land.offered(side).id, at[0], at[1], at[2])

static func standIn(st: Dictionary, si: int) -> void:
	var side: Sim.SideState = st.sides[si]
	if side.towerLvl < int(GD.CFG.towerElementAt) and towerElement(side)[1] >= 4: Sim.upgradeTower(st, si)
	if Sim.needsElement(side): Sim.chooseElement(st, si, towerElement(side)[0])
	if Sim.needsFaction(side): Sim.chooseFaction(st, si, towerFaction(side)[0])
	_makeRoom(st, side)
	aiBuildOne(st, si)
	if Sim.riven(st): pickRoads(st, si, "match")
	if Sim.Outpost.on(st): Sim.Outpost.pickBest(st, si)
