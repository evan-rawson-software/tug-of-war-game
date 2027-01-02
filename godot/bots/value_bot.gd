# The simple battle bot: gold mine early, then whatever spawner copy or level adds the most strength for its gold. It plays the
# battles of the rules tests and records the training Echoes (make_echoes.gd). For measuring balance use smart_bot.gd.
extends RefCounted

const GD := preload("res://godot/sim/game_data.gd")
const Sim := preload("res://godot/sim/sim.gd")
const EnemyAi := preload("res://godot/sim/enemy_ai.gd")

# the bots' own random numbers, so a seed always plays the same
class Rand:
	var a: int
	func _init(seed_value: int) -> void:
		a = (seed_value * 7919 + 1) & 0xFFFFFFFF
	func next() -> float:
		a = (a * 1664525 + 1013904223) & 0xFFFFFFFF
		return float(a) / 4294967296.0
	func pick(n: int) -> int:
		return int(floorf(next() * n))

# the first place a building fits, as [x, y, turn], or null
static func spot(side: Sim.SideState, def: Dictionary) -> Variant:
	for t in Sim.turns(def):
		for y in int(GD.CFG.gridH):
			for x in int(GD.CFG.gridW):
				if Sim.canPlace(side, def, x, y, t): return [x, y, t]
	return null

# health times damage a second, on the scale that the bots' other weights were set for: units have a fifth less of both since 2026-12-28
static func might(hp: float, dmg: float, ivl: float) -> float: return 1.25 * sqrt(hp * dmg / ivl)

# a spawner's strength at a level
static var pen_k := 1.0   # what a Fenja who tames expects of her Pen: its Trappers, and one more of each catch
static func power(def: Dictionary, level: int) -> float:
	var u: Dictionary = def.unit
	if u.traits.has("titan"): return 0.45 * Sim.levelMult(level) * might(u.hp, u.dmg, u.ivl)   # it comes every third round
	if u.traits.has("muster"): return 2.5 * Sim.levelMult(level) * might(u.hp, u.dmg, u.ivl)   # as many as a middling base sends
	if u.traits.has("recast"): return 150.0 * Sim.levelMult(level)   # its neighbour's units: a good building's
	if u.traits.has("song"): return 2.1 * u.n * Sim.levelMult(level) * might(u.hp, u.dmg, u.ivl)   # with the tower shots they call, about as much for its gold as an ordinary building
	if u.traits.has("graves"): return 1.6 * u.n * Sim.levelMult(level) * might(u.hp, u.dmg, u.ivl)   # as many as after a middling round
	if u.traits.has("tamer"): return pen_k * u.n * Sim.levelMult(level) * might(u.hp, u.dmg, u.ivl)
	if u.traits.has("chimera"): return 1.56 * Sim.levelMult(level) * might(u.hp, u.dmg, u.ivl)   # with five different buildings
	if u.traits.has("hoard"): return 1.35 * Sim.levelMult(level) * might(u.hp, u.dmg, u.ivl)   # with a middling base's gold
	if u.traits.has("brood"): return 0.7 * Sim.levelMult(level) * might(u.hp, u.dmg, u.ivl)   # a Dragon every second round from the fourth on, with two or three others of its kind
	if Sim.isHero(def): return 155.0 * Sim.heroMult(level) * hero_k[mini(level, 5) - 1]   # as much for each: half of what they are is what they learn
	return u.n * Sim.levelMult(level) * might(u.hp, u.dmg, u.ivl)

static var hero_k := [1.1, 1.25, 1.35, 1.5, 1.7]   # what a hero's abilities add to its numbers
# places a building and, when a head start brings it in that high, picks its upgrade path
static func put(st: Dictionary, id: String, at: Array, path := Callable(), si := 0) -> Variant:
	var b = Sim.place(st, si, id, at[0], at[1], at[2])
	if b != null and Sim.needsPath(b, b.level):
		Sim.choosePath(st, si, b.uid, path.call(st, si, b) if path.is_valid() else EnemyAi.bestPath(st, si, b))
	return b

# one build phase for side 0
static func build(st: Dictionary, r: Rand, ids: Array) -> void:
	var side: Sim.SideState = st.sides[0]
	if st.round >= 2 and st.round <= 5 and side.mine < st.round - 1: Sim.upgradeMine(st, 0)
	for g in 30:
		# the best buy, the first of equals: [value, building id and its place, or the building to upgrade]
		var best = null
		for id in ids:
			var d: Dictionary = GD.DEF[id]
			var c := Sim.cost(side, d)
			if c > side.gold or Sim.usedUp(side, d): continue
			var at = spot(side, d)
			if at == null: continue
			var v := 60.0   # one of each aura
			if d.kind == "spawner": v = power(d, 1)
			elif side.placed.any(func(b): return Sim.base_id(b.def) == Sim.base_id(d)): v = 0.0
			v = v / c * (0.9 + 0.2 * r.next())
			if best == null or v > best[0]: best = [v, id, at]
		for b: Sim.Building in side.placed:
			if b.def.kind != "spawner": continue
			var c := Sim.upgradeCost(side, b)
			if c > side.gold: continue
			var v := 1.2 * (power(b.def, b.level + 1) - power(b.def, b.level)) / maxf(GD.CFG.priceStep, c)
			if best == null or v > best[0]: best = [v, b]
		if best == null: return
		if best.size() == 3: put(st, best[1], best[2])
		else: Sim.upgrade(st, 0, best[1].uid, EnemyAi.bestPath(st, 0, best[1]))

# plays a battle to its end (or max_rounds); true when side 0 won
static func fight(st: Dictionary, r: Rand, ids: Array, max_rounds := 60) -> bool:
	var dt := float(GD.CFG.dt)
	while st.phase != "over" and st.round < max_rounds:
		build(st, r, ids)
		Sim.startRound(st)
		while st.phase == "combat": Sim.tick(st, dt)
	return won(st)

static func won(st: Dictionary) -> bool:
	return st.winner == 0 if st.phase == "over" else st.sides[0].towerHp >= st.sides[1].towerHp
