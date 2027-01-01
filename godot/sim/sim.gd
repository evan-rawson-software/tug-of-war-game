# Tug of War battle rules and enemy AI: no nodes or drawing in this file.
#
# The same seed and the same actions must always play out the same, bit for bit: Echoes replay recorded battles, and co-op runs the
# same battle on every player's machine. So:
# - Godot's sort_custom doesn't keep equals in order, so every sort goes through ssort() (or, where speed matters, a built-in
#   sort on keys that end with the place in st.units, which gives the same order).
# - Godot's == on two Dictionaries compares contents, so building definitions are compared with is_same().
# - For speed, with the same results: per-team unit lists (st.bySide),
#   a position index for target search in big fights (PosIndex), trait flags and countdowns on the Unit (setTraits(),
#   Unit.countDown()), and packed arrays when units push apart. Each is explained where it is defined; a change to
#   iteration order or to the order of float operations changes battles, so run godot/tests/echoes_test.gd after touching them
#   (the training Echoes must still replay), and godot/tests/sim_bench.gd for the speed.
# A change to the rules themselves: raise SIM_VERSION in godot/steam/echo_store.gd and make the training Echoes again.
extends RefCounted

const GD := preload("res://godot/sim/game_data.gd")
const Rng := preload("res://godot/sim/rng.gd")
const Abilities := preload("res://godot/sim/abilities.gd")
const HeroAbilities := preload("res://godot/sim/hero_abilities.gd")
const EnemyAi := preload("res://godot/sim/enemy_ai.gd")
const Twists := preload("res://godot/sim/twists.gd")
const Cart := preload("res://godot/sim/cart.gd")
const Outpost := preload("res://godot/sim/outpost.gd")
const DragonTide := preload("res://godot/sim/dragon_tide.gd")

const DTYPES := ["Slashing", "Piercing", "Magic", "Siege"]
const ATYPES := ["Unarmored", "Light", "Medium", "Heavy"]
const SAFETY_MAX_UNITS := 1200
const POS_INDEX_MIN := 64   # units on the lane before target search uses the position index (PosIndex)

# the battle's objects (sim_types.gd)
const Types := preload("res://godot/sim/sim_types.gd")
const Unit := Types.Unit
const Shot := Types.Shot
const Building := Types.Building
const PosIndex := Types.PosIndex
const SideState := Types.SideState

# ---------- helpers ----------
static func jround(x: float) -> float:
	return floorf(x + 0.5)

static func truthy(v) -> bool:
	# whether a value from the data counts as set: not null, false, 0 or an empty text (an empty list or Dictionary does count)
	if v == null:
		return false
	match typeof(v):
		TYPE_BOOL: return v
		TYPE_INT: return v != 0
		TYPE_FLOAT: return v != 0.0 and not is_nan(v)
		TYPE_STRING: return v != ""
	return true

static func num(v, dflt: float = 0.0) -> float:
	# a trait as a number: true counts as 1, missing as dflt
	if v == null:
		return dflt
	if typeof(v) == TYPE_BOOL:
		return 1.0 if v else 0.0
	return float(v)

static func orf(v, dflt: float) -> float:
	# the number, or dflt when there is none or it is 0
	return float(v) if truthy(v) else dflt

# a sort that keeps equals in order (cmp returns a number: below 0 keeps a first)
static func ssort(arr: Array, cmp: Callable) -> Array:
	var n = arr.size()
	if n < 2:
		return arr.duplicate()
	var a = arr.duplicate()
	var b = []
	b.resize(n)
	var width = 1
	while width < n:
		var i = 0
		while i < n:
			var mid = mini(i + width, n)
			var hi = mini(i + 2 * width, n)
			var l = i
			var r = mid
			var k = i
			while l < mid and r < hi:
				if cmp.call(a[r], a[l]) < 0:
					b[k] = a[r]; r += 1
				else:
					b[k] = a[l]; l += 1
				k += 1
			while l < mid:
				b[k] = a[l]; l += 1; k += 1
			while r < hi:
				b[k] = a[r]; r += 1; k += 1
			i += 2 * width
		var t = a
		a = b
		b = t
		width *= 2
	return a

static func has_same(arr: Array, x) -> bool:
	for e in arr:
		if is_same(e, x):
			return true
	return false

static func C(key: String) -> float:
	return GD.CFG[key]

# one of the numbers of the side's commander (his or her `v` in game_data.json), or what it is without one
static func cmdV(side: SideState, key: String, dflt: float = 0.0) -> float:
	return dflt if side.cmd == null else num(side.cmd.v.get(key), dflt)

# a count bonus's number: four different buildings of the tag make it stronger ("evasion4" beside "evasion")
static func bonusC(side: SideState, tag: String, key: String) -> float:
	return GD.CFG[key + "4"] if side.lv(tag) >= 4 else GD.CFG[key]

static func zeroTypes() -> Dictionary:
	return {"Slashing": 0.0, "Piercing": 0.0, "Magic": 0.0, "Siege": 0.0, "Other": 0.0}

static func base_id(def: Dictionary) -> String:
	return def.get("base") if truthy(def.get("base")) else def.id

# one placement for each copy you own : every entry a side brings is one copy; selling it hands it back
static func usedUp(side: SideState, def: Dictionary) -> bool:
	for b in owned(side):
		if is_same(b.def, def):
			return true
	return false

# every building a side has paid for: those in its base and those back in its inventory
static func owned(side: SideState) -> Array:
	return side.placed if side.stored.is_empty() else side.placed + side.stored

# how many copies of a building (retagged and rolled ones included) stand in the base
static func copiesPlaced(side: SideState, def: Dictionary) -> int:
	var id := base_id(def)
	var n := 0
	for b in side.placed:
		if base_id(b.def) == id:
			n += 1
	return n

# an aura's stat roll scales the damage it adds (run.gd applyRoll)
static func supRoll(def: Dictionary) -> float:
	return float(def.get("supRoll", 1.0))

static func DEF() -> Dictionary:
	GD.ensure()
	return GD.DEF

# ---------- setup ----------
static func rollEnemy(seed_value) -> Dictionary:
	GD.ensure()
	var r = Rng.new(seed_value)
	var shuffle = func(src: Array) -> Array:
		var a = src.duplicate()
		var i = a.size() - 1
		while i > 0:
			var j = int(floorf(r.next() * (i + 1)))
			var t = a[i]; a[i] = a[j]; a[j] = t
			i -= 1
		return a
	var f: Array = shuffle.call(GD.FACTIONS).slice(0, 2)
	var cand_src = []
	for b in GD.BUILDINGS:
		if f.has(b.faction):
			cand_src.append(b)
	var cands: Array = shuffle.call(cand_src)
	var pool = []
	var aura = 0
	for b in cands:
		if pool.size() >= 6:
			break
		if b.kind == "aura":
			if aura >= 1:
				continue
			aura += 1
		pool.append(b.id)
	var spawners = []
	for id in pool:
		if GD.DEF[id].kind == "spawner":
			spawners.append(id)
	var melee = null
	for id in spawners:
		if GD.DEF[id].unit.kind == "melee":
			melee = id; break
	if melee == null and spawners.size():
		melee = spawners[0]
	var second = null
	for id in spawners:
		if id != melee:
			second = id; break
	if second == null:
		second = melee
	var elements = []
	for id in pool:
		var e = GD.DEF[id].element
		if not elements.has(e):
			elements.append(e)
	return {"seed": seed_value, "factions": f, "pool": pool, "elements": elements, "opening": [melee, second]}

# an enemy's deck: its pool, and for an Automata enemy a second copy of its cheapest Automata spawners (CFG.enemyTwins of them; none now)
static func enemyDeck(pool: Array) -> Array:
	var own := []
	for id in pool:
		var d = GD.DEF.get(id)
		if d != null and not truthy(d.get("base")) and d.faction == "Automata" and d.kind == "spawner": own.append(d)
	var costs := own.map(func(d): return float(d.cost))
	costs.sort()
	var twins := []
	for c in costs:
		for d in own:
			if float(d.cost) == c and twins.size() < int(C("enemyTwins")) and not twins.has(d): twins.append(d)
	var out := pool.duplicate()
	for d in twins:
		var id := "#".join([d.id, "-", d.faction, d.element, "", "2"])
		if not GD.DEF.has(id):
			var t: Dictionary = d.duplicate()
			t.id = id; t.base = d.id
			GD.DEF[id] = t
		out.append(id)
	return out

static func newSide(idx: int, loadoutIds: Array) -> SideState:
	var s = SideState.new()
	s.idx = idx
	s.team = idx & 1
	s.gold = C("startGold")
	s.towerHp = C("towerHp")
	s.towerMaxHp = C("towerHp")
	s.towerBase = C("towerHp")
	for id in loadoutIds:
		s.loadout.append(GD.DEF[id])
	s.dealt = zeroTypes()
	s.taken = zeroTypes()
	return s

# opts: { coop = [{ids, enemy, player, foe}], ai = {delay, mistake}, player = {...}, enemy = {...}, echo = {...}, record = {} }
static func newBattle(playerIds: Array, enemy: Dictionary, opts: Dictionary = {}) -> Dictionary:
	GD.ensure()
	var extra: Array = opts.get("coop", [])
	var n = 1 + extra.size()
	var sides = [newSide(0, playerIds), newSide(1, enemy.pool if truthy(opts.get("echo")) or truthy(enemy.get("mirror")) else enemyDeck(enemy.pool))]
	for k in extra.size():
		var c = extra[k]
		sides.append(newSide(2 + 2 * k, c.ids))
		sides.append(newSide(3 + 2 * k, c.enemy.pool if truthy(c.enemy.get("mirror")) else enemyDeck(c.enemy.pool)))
	var ai = {"delay": 1, "mistake": 0.15}
	ai.merge(opts.get("ai", {}), true)
	var st = {
		"round": 1, "phase": "build", "t": 0.0, "units": [], "sides": sides,
		"winner": null, "fx": [], "shots": [], "zones": [], "rubble": [], "snares": [], "history": {}, "history1": {},
		"rng": Rng.new(orf(enemy.get("seed"), 1.0) * 7919 + 13), "enemy": enemy, "nextUnit": 1, "depth": 0,
		"ai": ai, "time": 0.0, "players": n,
		# co-op's lane: wider and longer with every extra player
		"strips": n if n > 1 and truthy(opts.get("sunder")) else (int(Twists.info("riven").v.lanes) if opts.get("twists", []).has("riven") else int(orf(opts.get("strips"), 0.0))),   # a split lane (see stripAt)
		"laneHalf": C("laneHalf") * (1 + float(GD.COOP_CFG.laneWiden) * (n - 1)), "laneLen": C("laneLen") * (1 + float(GD.COOP_CFG.laneLengthen[n - 1])),
		"pal": [[], []], "tickN": 0, "echo": null, "rec": null, "burned": false, "timeUp": false, "emptyT": 0.0, "twists": Twists.rules(opts.get("twists", []), orf(enemy.get("seed"), 1.0)), "scorchT": 0.0,
		"bySide": [[], []], "terrorTeam": [false, false],
		"gunRng": Rng.new(orf(enemy.get("seed"), 1.0) * 6151 + 29),   # when the players' shots of a shared tower come (towerFires)
		"golds": [], "purse": [0, 0], "gates": [0, 0],   # bounties: what each team's gold leaves over (payTeam), and how many marks each team's tower has fallen past (gateBounty)
	}
	sides[1].foe = enemy
	if st.twists.has("giant") and not st.strips:   # he needs one whole lane
		st["giant"] = {"hp": 0.0, "max": 0.0, "dealt": [0.0, 0.0], "asleep": true, "side": -1, "round": 0, "unit": null, "pos": st.laneLen / 2, "joined": []}
	# both sides' one tower starts with a tower's life for every player (Evan, 2026-12-23, and the enemy's 2027-01-01), before anything a market, a level, a floor or a rule does to it
	for i in 2:
		var more: float = C("towerHp") * float(GD.COOP_CFG.towerGrow if i == 0 else GD.COOP_CFG.foeTowerGrow) * (n - 1)
		sides[i].towerBase += more; sides[i].towerHp += more; sides[i].towerMaxHp += more
	for k in extra.size():
		sides[3 + 2 * k].foe = extra[k].enemy
	var runOpts = [opts.get("player"), opts.get("enemy")]
	for c in extra:
		runOpts.append(c.get("player"))
		runOpts.append(c.get("foe"))
	for i in runOpts.size():
		var x = runOpts[i]
		if x == null:
			continue
		var s: SideState = sides[i]
		s.tagBonus = x.get("tagBonus")
		s.bonusIncome = orf(x.get("income"), 0.0)
		s.edge = 1 + orf(x.get("units"), 0.0)   # stronger units, health and damage
		s.grow = orf(x.get("grow"), 1.0)
		var up = x.get("up")   # boons (RUN.BOONS)
		if up != null:
			s.hpUp = 1 + orf(up.get("hp"), 0.0)
			s.dmgUp = 1 + orf(up.get("dmg"), 0.0)
			s.haste = 1 + orf(up.get("haste"), 0.0)
			s.gold += orf(up.get("gold"), 0.0)
			s.bonusIncome += orf(up.get("income"), 0.0)
		s.gold += orf(x.get("gold"), 0.0)
		if i < 2:
			s.towerHp += orf(x.get("towerHp"), 0.0)
			s.towerMaxHp += orf(x.get("towerHp"), 0.0)
			s.towerDmgBonus += orf(x.get("towerDmg"), 0.0)
		s.startLevel = int(orf(x.get("startLevel"), 1.0))
		s.peak = x.get("peak")
		s.head = (x.get("head") if x.get("head") != null else {}).duplicate()
		s.rules = (x.get("rules") if x.get("rules") != null else {}).duplicate()
		s.dare = x.get("dare")
		if truthy(s.rules.get("loan")): s.gold += C("loanGold")
		s.cmd = GD.commander(s.rules.get("commander"))
		if s.cmd != null and n == 1:   # a team's shared tower stays the usual one
			s.towerHp += cmdV(s, "towerHp")
			s.towerMaxHp += cmdV(s, "towerHp")
			s.towerDmgBonus += cmdV(s, "towerDmg")
			if cmdV(s, "towerEl"): s.towerEl = mostElement(s.loadout, s.tagBonus)
	sides[0].crew = n
	for s in sides:
		if s.idx > 1 and s.team == 0:   # their shots of the shared tower begin as strong as the first player's
			s.grow = sides[0].grow
			s.towerDmgBonus = sides[0].towerDmgBonus
		s.twists = st.twists
		if s.idx % 2: s.edge += teamFoe(n, truthy(sides[1].rules.get("warlord")))   # stronger enemies for bigger teams (Evan, 2026-12-23)
		if n > 1 and truthy(opts.get("sunder")):
			s.strip = s.idx >> 1
			if s.idx % 2: s.edge += float(GD.COOP_CFG.sunderFoe)
		for id in ["outpost", "cart", "giant"]:   # an elite's own twist; late: whose strongest building comes a level higher (after the mid-run boss)
			if s.idx % 2 and st.twists.has(id): s.edge += float(st.twists[id]["foe" if s.peak == null else "foeLate"]) * s.grow
		# he has two roads to fill, so what he earns less is made up for; never more than that (Evan, 2026-12-17: no extra enemy gold or income)
		if s.idx % 2 and s.twists.has("riven") and s.bonusIncome < 0: s.bonusIncome = minf(0.0, s.bonusIncome + float(s.twists.riven.income))
		if s.idx < 2 and s.grow != 1.0:   # towers as big as the armies that reach them, or one lost round would end a late battle
			for k in ["towerHp", "towerMaxHp", "towerBase"]: s.set(k, jround(s.get(k) * s.grow))
			s.towerDmgBonus = jround((C("towerDmg") + s.towerDmgBonus) * s.grow * 10) / 10 - C("towerDmg")
		if s.twists.has("veins"): s.gold += float(s.twists.veins.gold)
		if s.twists.has("crumble") and s.idx < 2: s.towerHp = jround(s.towerHp * float(s.twists.crumble.life))
		setUnlocked(s, 1)
		recount(s)
	if n > 1: _allied(sides)
	if st.has("giant"):
		st.giant.max = jround(float(st.twists.giant.hp) * n * giantK(st))
		st.giant.hp = st.giant.max
	for i in 2: st.gates[i] = gatesPassed(sides[i])
	st.cart = Cart.make(st)
	st.echo = opts.get("echo")
	if st.echo != null:
		sides[1].gold = 0.0
	if Outpost.on(st):
		st.laneLen *= float(st.twists.outpost.lane)
		st.outpost = Outpost.begin()
	st.rec = opts.get("record")
	if st.rec != null:
		st.rec.acts = []
		st.rec.rounds = []
	if st.echo == null:
		EnemyAi.aiBuild(st)
	return st

# the faction most of these buildings are of, copies once (most: up to this many, Pell's); of equals, the first in the list
static func topFaction(defs: Array, most := 1) -> String:
	var c := tagCounts(defs, {COPIES: most})
	return GD.FACTIONS.reduce(func(m, k): return k if c.get(k, 0) > c.get(m, 0) else m) if defs.size() else ""

# the relic Allied Standard (teams only): the faction its owner brought most of counts 1 higher for the whole team
static func _allied(sides: Array) -> void:
	var more := {}   # team -> {faction or element: how much}
	for s: SideState in sides:
		if not truthy(s.rules.get("allied")): continue
		var t: Dictionary = more.get_or_add(s.team, {})
		var top := topFaction(s.loadout, int(cmdV(s, "copies", 1.0)))
		if top != "": t[top] = t.get(top, 0) + int(C("allied"))
	for s: SideState in sides:
		if not more.has(s.team): continue
		s.tagBonus = s.tagBonus.duplicate() if s.tagBonus != null else {}
		for tag in more[s.team]: s.tagBonus[tag] = s.tagBonus.get(tag, 0) + more[s.team][tag]
		recount(s)

static func logAct(st: Dictionary, si: int, a: Array) -> void:
	if si == 0 and st.rec != null:
		st.rec.acts.append([st.round] + a)

# ---------- Echoes ----------
static func snapshot(side: SideState) -> Dictionary:
	var bl = []
	for b in side.placed:
		var e = [b.def.id, b.x, b.y, b.rot, b.level, b.harvest]
		if b.path != null:
			e.append(b.path)
		bl.append(e)
	var out := {"b": bl, "mine": side.mine, "towerLvl": side.towerLvl}
	if side.stored.size(): out.out = side.stored.map(func(b): return b.def.id)
	if side.towerEl != "": out.towerEl = side.towerEl
	if side.towerFa != "": out.towerFa = side.towerFa
	if side.pet >= 0: out.pet = side.pet
	return out

static func setBase(st: Dictionary, si: int, snap: Dictionary) -> void:
	var side: SideState = st.sides[si]
	var old = owned(side)
	var next = []
	side.cells = {}
	for e in snap.b:
		var id = e[0]
		var x = int(e[1])
		var y = int(e[2])
		var rot = int(e[3])
		var level = int(e[4])
		var harvest = e[5] if e.size() > 5 else 0
		var path = e[6] if e.size() > 6 else null
		var def = GD.DEF.get(id)
		if def == null:
			continue
		var wh = foot(def, rot)
		var rt = turnOf(def, rot)
		var b: Building = null
		for o in old:
			if is_same(o.def, def) and not has_same(next, o):   # the same one, moved or not: a copy stands once
				if o.x != x or o.y != y or o.rot != rt: o.stood = st.round
				b = o; b.held = false; b.x = x; b.y = y; b.w = wh.x; b.h = wh.y; b.rot = rt
				break
		if b == null:
			b = Building.new()
			b.uid = side.nextUid; side.nextUid += 1
			b.def = def; b.x = x; b.y = y; b.w = wh.x; b.h = wh.y; b.rot = rt
			b.level = level; b.placedRound = st.round; b.stood = st.round
			b.both = truthy(side.rules.get("both")) and def.kind == "spawner"
		b.level = level
		b.harvest = int(orf(harvest, 0.0))
		b.path = path if (path == "A" or path == "B") else null
		next.append(b)
		for c in tiles(def, rt):
			side.cells[Vector2i(x + c.x, y + c.y)] = b.uid
	side.placed = next
	side.stored = old.filter(func(o): return snap.get("out", []).has(o.def.id) and not has_same(next, o))
	for b in side.stored: b.held = true
	side.towerEl = str(snap.get("towerEl", ""))
	side.towerFa = str(snap.get("towerFa", ""))
	recount(side)
	while side.towerLvl < int(orf(snap.get("towerLvl"), 0.0)): raiseTower(side, side)
	st.gates[side.team] = maxi(st.gates[side.team], gatesPassed(side))   # as upgradeTower
	side.mine = int(orf(snap.get("mine"), 0.0))
	side.pet = mini(int(snap.get("pet", -1)), side.cages.size() - 1)   # Fenja's Echo tames one of your units, of those it killed

static func echoBase(st: Dictionary) -> Dictionary:
	var r: Array = st.echo.rounds
	if r.size():
		return r[mini(st.round, r.size()) - 1]
	return {"b": [], "mine": 0, "towerLvl": 0}

static func setUnlocked(side: SideState, round_n: int) -> void:
	side.now = round_n
	side.unlocked = {}
	var grid = gridOf(side)
	for c in grid[0]:
		side.unlocked[c] = true
	# Surveyor's Stakes: the base is stakesTiles ahead from the first round on
	for i in openedBy(side, round_n):
		side.unlocked[grid[1][i]] = true

# [the tiles open at the start, the others in the order they open]
static func gridOf(side: SideState) -> Array:
	if side.cmd != null: return _cmdGrid(side)
	var grid: Array = GD.grid_for(int(side.twists.tight.start)) if side.twists.has("tight") else [GD.START_CELLS, GD.UNLOCK_ORDER]
	# Ley Line: the base grows on the glowing side first, or the front row would open too late to matter
	var last := int(C("gridH")) - 1
	if side.twists.has("ley") and int(side.twists.ley.row) * 2 > last:
		return [grid[0], grid[1].map(func(c): return Vector2i(c.x, last - c.y))]
	return grid

# a commander's base. Tight Quarters is the same few tiles for everybody. Ley Line: the tiles on the
# glowing side open first, and a base that never reaches the glowing row (Odrane's) moves a row toward it
static func _cmdGrid(side: SideState) -> Array:
	var g: Array = GD.base_of(side.cmd)
	if side.twists.has("tight"):
		var first: Array = GD.grid_for(int(side.twists.tight.start))[0]
		return [first, (g[0] + g[1]).filter(func(c): return not first.has(c))]
	if side.twists.has("ley"):
		var row := int(side.twists.ley.row)
		var up := -1 if row * 2 < int(C("gridH")) - 1 else 1
		if not (g[0] + (g[1] if perRound(side) else [])).any(func(c): return c.y == row):
			g = [g[0].map(func(c): return c + Vector2i(0, up)), g[1].map(func(c): return c + Vector2i(0, up))]
		var near_row := func(c): return (c.y * 2 - int(C("gridH")) + 1) * up > 0
		return [g[0], g[1].filter(near_row) + g[1].filter(func(c): return not near_row.call(c))]
	return g

# how many tiles open each round
static func perRound(side: SideState) -> int:
	return int(C("unlockPerRound")) if side.cmd == null else int(side.cmd.per)

# how many of the others are open in this round
static func openedBy(side: SideState, round_n: int) -> int:
	return mini(gridOf(side)[1].size(), (round_n - 1) * perRound(side) + (int(C("stakesTiles")) if truthy(side.rules.get("stakes")) else 0))

# Ley Line: whether a building (or a ghost of one) stands on the glowing row
static func onLey(side: SideState, b) -> bool:
	return side.twists.has("ley") and not isHeld(b) and tilesOf(b).any(func(c): return c.y == int(side.twists.ley.row))

# how much the Ley Line speaks for a spot: a spawner wants the row, and as few of its tiles as it can so that more fit; auras leave it free
static func leyPull(side: SideState, b) -> float:
	if not side.twists.has("ley"): return 0.0
	var on: int = tilesOf(b).filter(func(c): return c.y == int(side.twists.ley.row)).size()
	if b.def.kind != "spawner": return -0.4 * on
	return 2.4 - 0.4 * on if on else 0.0

# how much more a building on the row is worth its gold: strength goes with the root of the damage
static func leyWorth(side: SideState, b) -> float:
	return sqrt(1 + float(side.twists.ley.dmg)) if onLey(side, b) else 1.0

# ---------- base building ----------
# a Turn button turns a building a quarter clockwise while placing; with shapes there are up to four ways round.
# _ways[id][turn] lists the tiles (Vector2i from the shape's box corner), row by row, worked out once per building.
static var _ways := {}
static func waysOf(def: Dictionary) -> Array:
	var got = _ways.get(def.id)
	if got != null:
		return got
	var c: Array = []
	for y in def.shape.size():
		var row: String = def.shape[y]
		for x in row.length():
			if row[x] == "#":
				c.append(Vector2i(x, y))
	var h: int = def.shape.size()
	var ways: Array = []
	for i in 4:
		if ways.has(c):
			break
		ways.append(c)
		# a quarter turn clockwise: (x, y) goes to (height - 1 - y, x)
		var w2 = h
		var mx = 0
		for p in c: mx = maxi(mx, p.x)
		h = mx + 1
		var t: Array = []
		for p in c: t.append(Vector2i(w2 - 1 - p.y, p.x))
		t.sort_custom(func(p, q): return p.y < q.y or (p.y == q.y and p.x < q.x))
		c = t
	_ways[def.id] = ways
	return ways

# how many ways round look different: 1, 2 or 4
static func turns(def: Dictionary) -> int:
	return waysOf(def).size()

# true (an old save's turned building) counts as one turn
static func turnOf(def: Dictionary, rot = 0) -> int:
	return (int(rot) if rot != null else 0) % waysOf(def).size()

static func tiles(def: Dictionary, rot = 0) -> Array:
	return waysOf(def)[turnOf(def, rot)]

static func tilesAt(def: Dictionary, x: int, y: int, rot = 0) -> Array:
	var out: Array = []
	for c in tiles(def, rot):
		out.append(Vector2i(x + c.x, y + c.y))
	return out

# the board tiles a placed building covers
static func tilesOf(b) -> Array:
	return tilesAt(b.def, b.x, b.y, b.rot)

# the box around the shape at this turn
static func foot(def: Dictionary, rot = 0) -> Vector2i:
	if turnOf(def, rot) % 2:
		return Vector2i(int(def.h), int(def.w))
	return Vector2i(int(def.w), int(def.h))

# side.unlocked holds only tiles of the board, so the board's edge needs no check of its own
static func canPlace(side: SideState, def: Dictionary, x: int, y: int, rot = 0) -> bool:
	var at = Vector2i(x, y)
	for c in tiles(def, rot):
		var k: Vector2i = at + c
		if side.cells.has(k) or not side.unlocked.has(k):
			return false
	return true

static func placeCost(side: SideState, def: Dictionary) -> float:
	return cost(side, def)

# how many of each faction and element these buildings count for (the deck's numbers come from here too). Copies of
# a building count once for each tag, whatever they rolled (a retagged copy still counts for its own new tag); bonus: what
# relics add. Aether is counted like any element, under its own name.
# bonus[COPIES] (Pell): copies count too, up to this many of one building. Automata copies always count for the Automata (assemblyMost)
const COPIES := "#copies"
static func tagCounts(defs: Array, bonus = null) -> Dictionary:
	var seen = {}
	var counts = {}
	var most: int = 1 if bonus == null else maxi(1, int(bonus.get(COPIES, 1)))
	for d in defs:
		for tag in [d.faction, d.element]:
			var k = base_id(d) + "#" + tag
			if seen.get(k, 0) >= (maxi(most, int(GD.CFG.assemblyMost)) if tag == "Automata" else most):
				continue
			seen[k] = seen.get(k, 0) + 1
			counts[tag] = counts.get(tag, 0) + 1
	if bonus != null:
		for k in bonus:
			if k != COPIES: counts[k] = counts.get(k, 0) + int(bonus[k])
	return counts

# a side's counts, with its tower as this element and this faction ("": none), each counting like one more building
static func sideCounts(side: SideState, towerEl: String, towerFa := "") -> Dictionary:
	var more: Dictionary = side.tagBonus.duplicate() if side.tagBonus != null else {}
	for tag in [towerEl, towerFa]:
		if tag != "": more[tag] = more.get(tag, 0) + 1
	if cmdV(side, "copies"): more[COPIES] = cmdV(side, "copies")
	var counts := tagCounts(side.placed.map(func(b): return b.def if not sings(b.def) else b.def.merged({"element": elementIn(side, b.def)}, true)), more)
	if side.twists.has("banners"):
		for k in counts:
			if k != GD.AETHER: counts[k] += int(side.twists.banners.n)   # only real Aether buildings count for Aether
	return counts

# the element a building is of in this battle: the Singing Spire's is the tower's, once that has one
static func elementIn(side: SideState, def: Dictionary) -> String:
	return side.towerEl if sings(def) and side.towerEl != "" else def.element

static func sings(def: Dictionary) -> bool:
	return def.get("unit") != null and truthy(def.unit.traits.get("song"))

# the element most of these buildings are of, copies once and the Singing Spire aside; of equals, the first in the list
static func mostElement(defs: Array, bonus = null) -> String:
	var n := tagCounts(defs.filter(func(d): return not sings(d)), bonus)
	return GD.ELEMENTS.reduce(func(best, el): return el if n.get(el, 0) > n.get(best, 0) else best)

# whether the tower counts as one more building of its element (Ilvane's has one before its first upgrade, which doesn't count yet)
static func towerCounts(side: SideState) -> bool:
	return side.towerEl != "" and (not cmdV(side, "towerEl") or side.towerLvl >= int(C("towerElementAt")))

static func recount(side: SideState) -> void:
	var counts := sideCounts(side, side.towerEl if towerCounts(side) else "", side.towerFa)
	side.counts = counts
	side.levels = {}
	for k in counts:
		side.levels[k] = GD.reached(k, counts[k])
	side.uniq = {}
	for b in side.placed:
		if b.def.get("unique", false): side.uniq[base_id(b.def)] = b
	if side.uniq.has("q_parley"):
		for f in GD.FACTIONS: side.levels[f] = mini(2, side.lv(f))

# whether the whole army has this bonus and not only its own units: from 4 buildings on, and a faction's at 2 under The Parley Stone
static func wide(side: SideState, tag: String) -> bool:
	return side.lv(tag) >= 4 or side.lv(tag) >= 2 and side.uniq.has("q_parley") and GD.FACTIONS.has(tag)

# The Beggar King's Hall: what the others cost, also while it is picked up, or its catch would be gone for two taps before each buy
static func beggar(side: SideState, def: Dictionary) -> float:
	return C("beggarCost") if def.rarity in ["Silver", "Gold"] and owned(side).any(func(b): return base_id(b.def) == "q_beggar") else 1.0

# lane: in a Split Lane battle, 0 or 1 (-1: the emptier one, laneFor)
static func place(st: Dictionary, si: int, defId: String, x: int, y: int, rot = 0, lane := -1):
	var side: SideState = st.sides[si]
	var def = GD.DEF.get(defId)
	if st.phase != "build" or def == null or not has_same(side.loadout, def) or usedUp(side, def):
		return null
	if not canPlace(side, def, x, y, rot):
		return null
	var price = placeCost(side, def)
	if side.gold < price:
		return null
	var wh = foot(def, rot)
	var rt = turnOf(def, rot)
	side.gold -= price
	var deal := dealOpen(side)
	var b = Building.new()
	b.uid = side.nextUid; side.nextUid += 1
	b.def = def; b.x = x; b.y = y; b.w = wh.x; b.h = wh.y; b.rot = rt
	b.level = 1; b.placedRound = st.round; b.stood = st.round; b.spent = price; b.price = price
	b.both = truthy(side.rules.get("both")) and def.kind == "spawner"
	if riven(st): b.strip = lane if lane == 0 or lane == 1 else laneFor(side)
	Outpost.placed(st, side, b)
	for c in tiles(def, rt):
		side.cells[Vector2i(x + c.x, y + c.y)] = b.uid
	side.placed.append(b)
	side.placedN += 1
	b.deal = deal
	side.dealUsed = true
	recount(side)
	if side.startLevel > b.level:
		b.level = side.startLevel
	if side.peak != null and base_id(def) == side.peak.id and int(side.peak.level) > b.level:
		b.level = int(side.peak.level)
	if truthy(side.head.get(def.id)):
		b.level += int(side.head[def.id])
	b.level += int(cmdV(side, "levels"))
	logAct(st, si, ["place", defId, x, y, rt] + ([b.strip] if riven(st) else []))
	return b

# ---------- Split Lane ----------
# The mid-run boss's battle (Evan, 2026-12-24: "the lane is split in two, you pick which lane you want your units from each building
# to spawn"). A twist of the battle like the others, but only his: RUN_CFG.midboss.modifier
static func riven(st: Dictionary) -> bool:
	return st.twists.has("riven")

# the lane a new building takes when nobody says: the one fewer of the side's spawners send units down
static func laneFor(side: SideState) -> int:
	var n := [0, 0]
	for b in side.placed:
		if b.def.kind == "spawner": n[b.strip] += 1
	return 1 if n[1] < n[0] else 0

# sends a building's units down the other lane from the next round on. Free, as often as you like, in the build phase
static func setLane(st: Dictionary, si: int, uid: int, lane: int) -> bool:
	var b := byUid(st.sides[si], uid)
	if st.phase != "build" or not riven(st) or b == null or b.def.kind != "spawner" or (lane != 0 and lane != 1) or b.strip == lane:
		return false
	b.strip = lane
	logAct(st, si, ["lane", uid, lane])
	return true

# every copy of b in the base, itself included. A Casting Floor is one more of the building whose units it spawns
static func copies(side: SideState, b: Building) -> Array:
	var id = base_id(madeAs(side, b))
	return side.placed.filter(func(o): return base_id(madeAs(side, o)) == id)

# Casting Floor: the strongest adjacent building that spawns units, whose units it spawns too, or null. Never another Casting Floor, and
# no building with a time of its own
static func recast(side: SideState, b: Building) -> Building:
	if b.held or b.def.get("unit") == null or not truthy(b.def.unit.traits.get("recast")): return null
	var best: Building = null
	for n in neighbors(side, b):
		if n.def.kind != "spawner" or truthy(n.def.unit.traits.get("recast")) or own_time(n) or isHero(n.def): continue
		if best == null or float(n.def.cost) * n.level > float(best.def.cost) * best.level: best = n
	return best

# the building whose units this one spawns: itself, but for a Casting Floor
static func madeAs(side: SideState, b: Building) -> Dictionary:
	var of := recast(side, b)
	return b.def if of == null else of.def

# the open tiles with nothing on them that touch b (Open Range)
static func openAround(side: SideState, b: Building) -> int:
	if b.held: return 0
	var seen = {}
	var cs = tilesOf(b)
	for c in cs:
		for o in SIDES:
			var k: Vector2i = c + o
			if side.unlocked.has(k) and not side.cells.has(k) and not cs.has(k): seen[k] = true
	return seen.size()

# what something costs, in steps of CFG.priceStep: gold is ten times finer than prices need (Evan, 2026-12-26: "multiply all gold values by 10
# so that we can have more fine control over how much bounty a unit gives")
static func priced(gold: float) -> float:
	return jround(gold / C("priceStep")) * C("priceStep")

static func cost(side: SideState, def: Dictionary) -> float:
	if cmdV(side, "third") and side.placedN % int(cmdV(side, "third")) == int(cmdV(side, "third")) - 1: return 0.0
	var twin := C("twinCost") if truthy(side.rules.get("twin")) and owned(side).any(func(b): return base_id(b.def) == base_id(def)) else 1.0   # the relic Twin Seal
	return priced(float(def.cost) * beggar(side, def) * twin * (cmdV(side, "first", 1.0) if dealOpen(side) else 1.0) * orf(cmdV(side, "cheap"), 1.0))

# Magra: whether the next building is the round's first, which costs less
static func dealOpen(side: SideState) -> bool:
	return cmdV(side, "first") > 0 and not side.dealUsed

static func byUid(side: SideState, uid) -> Building:
	for b in side.placed:
		if b.uid == uid:
			return b
	for b in side.stored:
		if b.uid == uid:
			return b
	return null

static func sellValue(st: Dictionary, b: Building, _side = null) -> float:
	var twin = cheapTwin(st, b)
	var less: float = 0.0 if twin == null else b.price - twin.price
	var paid: float = b.spent - less
	if _side != null and cmdV(_side, "fullSale"): return paid   # Veyra
	if b.placedRound != st.round: return floorf(paid * C("sellLater"))
	var old := maxf(0.0, b.aged - less)
	return paid - old + floorf(old * C("sellLater"))

# Twin Seal: a copy costs less only while the one that cost the full price stands. So selling that one gives back what the cheapest copy left
# cost, and that copy counts as paid in full from then on (sell): without this, selling the first and placing it again gave gold
static func cheapTwin(st: Dictionary, b: Building):
	var out = null
	for s: SideState in st.sides:
		if not truthy(s.rules.get("twin")) or not has_same(owned(s), b): continue
		for o: Building in owned(s):
			if not is_same(o, b) and base_id(o.def) == base_id(b.def) and o.price < b.price and (out == null or o.price < out.price): out = o
	return out

static func sell(st: Dictionary, si: int, uid: int) -> bool:
	var side: SideState = st.sides[si]
	var b = byUid(side, uid)
	if st.phase != "build" or b == null:
		return false
	side.gold += sellValue(st, b, side)
	var twin = cheapTwin(st, b)
	if twin != null:
		var less: float = b.price - twin.price
		twin.aged += less if b.placedRound != st.round else minf(b.aged, less)
		twin.spent += less; twin.price = b.price
	if b.deal and b.placedRound == st.round: side.dealUsed = false   # taken back: the next one is the first again
	for k in side.cells.keys():
		if side.cells[k] == uid:
			side.cells.erase(k)
	side.placed = side.placed.filter(func(p): return not is_same(p, b))
	side.stored = side.stored.filter(func(p): return not is_same(p, b))
	if b.placedRound != st.round or b.counts() != [0.0, 0.0, 0.0, 0]: side.sold.append(b)
	recount(side)
	logAct(st, si, ["sell", uid])
	return true

# ---------- picking up (Evan, 2026-12-26: "I want the ability to pick up any tower and put it back in the inventory. Placing it returns it to the level it was when it was picked up. This can replace the move building command") ----------
# lift takes a building out of the base into side.stored, put sets it down again, both for free. It keeps its level, path, damage, soul
# harvest, the round it was bought in and what was paid for it. In the inventory it does nothing: no units, no part in the bonuses or in
# anything else that counts buildings. But it is still that one copy, so with Twin Seal the next copy costs as much as if it stood. It may stay there for
# any number of rounds
static func lift(st: Dictionary, si: int, uid: int) -> bool:
	var side: SideState = st.sides[si]
	var b = byUid(side, uid)
	if st.phase != "build" or b == null or b.held:
		return false
	for c in tilesOf(b): side.cells.erase(c)
	b.held = true
	if b.liftRound != st.round or b.home.is_empty(): b.home = [b.x, b.y, b.rot, b.stood]
	b.liftRound = st.round
	side.placed = side.placed.filter(func(p): return not is_same(p, b))
	side.stored.append(b)
	recount(side)
	logAct(st, si, ["lift", uid])
	return true

static func put(st: Dictionary, si: int, uid: int, x: int, y: int, rot = 0) -> bool:
	var side: SideState = st.sides[si]
	var b = byUid(side, uid)
	if st.phase != "build" or b == null or not b.held or not canPlace(side, b.def, x, y, rot):
		return false
	var wh = foot(b.def, rot)
	b.stood = b.home[3] if b.liftRound == st.round and b.home.slice(0, 3) == [x, y, turnOf(b.def, rot)] else st.round   # set down where the round found it, it never moved
	b.x = x; b.y = y; b.w = wh.x; b.h = wh.y; b.rot = turnOf(b.def, rot)
	for c in tilesOf(b): side.cells[c] = uid
	b.held = false
	side.stored = side.stored.filter(func(p): return not is_same(p, b))
	Outpost.placed(st, side, b)
	var at := 0   # in the order they were bought, as ever: a building moved for nothing changes nothing
	while at < side.placed.size() and side.placed[at].uid < uid: at += 1
	side.placed.insert(at, b)
	recount(side)
	logAct(st, si, ["put", uid, x, y, b.rot])
	return true

# sets down what a player who left had in the inventory: where it stood, else wherever it fits. The rest stays there
static func putBack(st: Dictionary, si: int) -> void:
	var side: SideState = st.sides[si]
	for b in side.stored.duplicate():
		if put(st, si, b.uid, b.x, b.y, b.rot): continue
		var at = EnemyAi.aiSpot(st, b.def, si)
		if at != null: put(st, si, b.uid, at.x, at.y, at.z)

static func isHeld(b) -> bool:
	return b is Building and b.held

const SIDES := [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]
static func neighbors(side: SideState, b) -> Array:
	if isHeld(b): return []
	var set = {}
	for c in tilesOf(b):
		for o in SIDES:
			var u = side.cells.get(c + o)
			if u != null and u != b.uid:
				set[u] = true
	var ids = set.keys()
	ids.sort()  # Object.keys gives whole-number keys in ascending order
	var out = []
	for u in ids:
		var nb = byUid(side, u)
		if nb != null:
			out.append(nb)
	return out

static func widerNet(x) -> bool:
	return x != null and x.def.kind == "aura" and base_id(x.def) == "h_shadow" and x.path == "B"

static func tilesNear(a: Array, b: Array, reach: int) -> bool:
	for p in a:
		for q in b:
			if maxi(absi(p.x - q.x), absi(p.y - q.y)) <= reach:
				return true
	return false

const DIAGONALS := [Vector2i(-1, -1), Vector2i(1, -1), Vector2i(-1, 1), Vector2i(1, 1)]
static func auraTouch(side: SideState, b) -> Array:
	var ns = neighbors(side, b)
	if isHeld(b): return ns
	var lat = truthy(side.rules.get("lattice"))
	var anyWide = false
	for p in side.placed:
		if widerNet(p):
			anyWide = true; break
	if not lat and not widerNet(b) and not anyWide:
		return ns
	var set = {}
	for n in ns:
		set[n.uid] = true
	var mine = tilesOf(b)
	if lat:
		# Lattice Compass (Evan, 2026-12-19: "Reach 2 tiles"): a tile of each within latticeReach tiles, when one of the two is an aura
		var reach = int(C("latticeReach"))
		for n in side.placed:
			if is_same(n, b) or set.has(n.uid) or (n.def.kind != "aura" and b.def.kind != "aura"):
				continue
			if tilesNear(tilesOf(n), mine, reach):
				set[n.uid] = true
				ns.append(n)
	for m in mine: for o in DIAGONALS:
		var u = side.cells.get(m + o)
		if u == null or u == b.uid or set.has(u):
			continue
		var n = byUid(side, u)
		if n != null and ((lat and (n.def.kind == "aura" or b.def.kind == "aura")) or widerNet(n) or widerNet(b)):
			set[u] = true
			ns.append(n)
	return ns

# Masterwork (6 Dwarves): the first upgrade each round is free, up to a level: a high level's price is more than two rounds' gold. Only for six
# that fought the round before, so that a sixth Dwarf placed for the upgrade and sold or picked up again brings none
static func freeUpgrade(side: SideState, b: Building) -> bool:
	return side.masterwork and side.lv("Dwarves") >= 6 and b.level < int(C("masterworkTo"))

static func upgradeCost(side: SideState, b: Building) -> float:
	if freeUpgrade(side, b): return 0.0
	var c = float(b.def.cost) * (C("upBase") + C("upStep") * (b.level - 1))
	if isHero(b.def): c *= C("heroUp")
	var lv = side.lv("Dwarves")
	c *= beggar(side, b.def)
	if wide(side, "Dwarves") or (lv >= 2 and b.def.faction == "Dwarves"):
		c *= bonusC(side, "Dwarves", "masterCraft")
	if truthy(side.rules.get("hammer")) and b.level >= int(C("hammerFrom")): c *= C("hammerCost")   # the relic Old Smith's Hammer
	if side.twists.has("strike"): c *= float(side.twists.strike.cost)
	return priced(c * cmdV(side, "upgrades", 1.0))

static func needsPath(b: Building, L: int) -> bool:
	return not isHero(b.def) and L >= int(C("pathLevel")) and b.path == null and not b.both

static func upgrade(st: Dictionary, si: int, uid: int, path = null) -> bool:
	var side: SideState = st.sides[si]
	var b = byUid(side, uid)
	if st.phase != "build" or b == null:
		return false
	if b.held: return false   # not from the inventory
	var need = needsPath(b, b.level + 1)
	if need and path != "A" and path != "B":
		return false
	var c = upgradeCost(side, b)
	if side.gold < c:
		return false
	side.gold -= c
	b.spent += c
	if freeUpgrade(side, b): side.masterwork = false
	b.level += 1
	if need:
		b.path = path
	logAct(st, si, ["upgrade", uid, path] if need else ["upgrade", uid])
	return true

static func choosePath(st: Dictionary, si: int, uid: int, path) -> bool:
	var side: SideState = st.sides[si]
	var b = byUid(side, uid)
	if st.phase != "build" or b == null or b.held or not needsPath(b, b.level) or (path != "A" and path != "B"):
		return false
	b.path = path
	logAct(st, si, ["path", uid, path])
	return true

static func pathK(L: int) -> float:
	return 1 + C("pathGrow") * maxi(0, L - int(C("pathLevel")))

static func pathDef(b):
	if b == null or b.path == null or not truthy(b.def.get("paths")):
		return null
	var p = b.def.paths.get(b.path)
	return p if truthy(p) else null

static func pathVal(b, L: int = 0) -> float:
	var p = pathDef(b)
	if p == null or p.get("v") == null:
		return 0.0
	return float(p.v) * pathK(L if L else b.level) if truthy(p.get("grow")) else float(p.v)

static func mineCost(side: SideState):
	return null if side.mine >= int(C("mineMax")) or side.twists.has("veins") else priced((C("mineBaseCost") + C("mineStepCost") * side.mine) * cmdV(side, "mineCost", 1.0))

static func towerCost(side: SideState):
	return null if side.towerLvl >= int(C("towerMax")) else C("towerUpCost") + C("towerUpStep") * side.towerLvl

static func upgradeMine(st: Dictionary, si: int) -> bool:
	var s: SideState = st.sides[si]
	var c = mineCost(s)
	if st.phase != "build" or c == null or s.gold < c:
		return false
	s.gold -= c
	s.mine += 1
	logAct(st, si, ["mine"])
	return true

# In co-op each player buys levels of their own: every one adds its life to the shared tower, and its damage and picks to that player's shots and
# buildings alone (Evan, 2026-12-28: "I dont want those tower bonuses shared between the players but they should be able to each get their own")
static func upgradeTower(st: Dictionary, si: int) -> bool:
	var s: SideState = st.sides[si]
	var T: SideState = st.sides[s.team]
	var c = towerCost(s)
	if st.phase != "build" or c == null or s.gold < c:
		return false
	s.gold -= c
	raiseTower(T, s)
	st.gates[T.idx] = maxi(st.gates[T.idx], gatesPassed(T))   # a level raises the most it can have: a mark passed that way is nobody's bounty
	if s.towerEl != "": recount(s)   # Ilvane's counts for its element from level towerElementAt on
	logAct(st, si, ["tower"])
	return true

# one more level for side s on the tower of side T, its team's first
static func raiseTower(T: SideState, s: SideState) -> void:
	var g = towerGain(s)
	s.towerLvl += 1
	s.towerDmgBonus += g.dmg
	T.built += 1
	T.raised += g.hp
	T.towerMaxHp += g.hp

# From level towerElementAt on the tower takes an element (Evan, 2026-12-22, with the first upgrade since 2026-12-23): it counts toward that element's bonus and its shots
# carry the element's effect (towerShot). Picked once a battle, for good. In co-op each player picks their own, for their own bonuses and shots.
static func needsElement(side: SideState) -> bool:
	return side.towerEl == "" and side.towerLvl >= int(C("towerElementAt"))

# Ilvane's tower comes with the element you bring most of, and until the first round starts you may pick another
static func canRetune(st: Dictionary, side: SideState) -> bool:
	return cmdV(side, "towerEl") > 0 and st.players == 1 and st.phase == "build" and st.round == 1

static func chooseElement(st: Dictionary, si: int, el) -> bool:
	var s: SideState = st.sides[si]
	if st.phase != "build" or not (needsElement(s) or canRetune(st, s)) or not GD.ELEMENTS.has(el):
		return false
	s.towerEl = el
	recount(s)
	logAct(st, si, ["element", el])
	return true

# From level towerFactionAt on it also takes a faction (Evan, 2026-12-24: "At tower level 3 you should be able to pick a faction to gain +1 to its bonus"): it counts
# as one more building of it. Picked like the element, once a battle, for good, by each player for themselves.
static func needsFaction(side: SideState) -> bool:
	return side.towerFa == "" and side.towerLvl >= int(C("towerFactionAt"))

# the factions it can take: those of the buildings this player brought. One more of any other would do nothing
static func towerFactions(side: SideState) -> Array:
	return GD.FACTIONS.filter(func(f): return side.loadout.any(func(d): return d.faction == f))

static func chooseFaction(st: Dictionary, si: int, fa) -> bool:
	var s: SideState = st.sides[si]
	if st.phase != "build" or not needsFaction(s) or not towerFactions(s).has(fa):
		return false
	s.towerFa = fa
	recount(s)
	logAct(st, si, ["faction", fa])
	return true

static func towerGain(side: SideState) -> Dictionary:
	var k = 1.0
	for i in side.towerLvl:
		k *= C("towerUpDecay")
	return {"hp": jround(C("towerUpHp") * side.grow * k), "dmg": jround(C("towerUpDmg") * side.grow * k * 10) / 10}

static func baseIncome(round_n: int, side: SideState = null) -> float:
	var own := cmdV(side, "income") + cmdV(side, "growth") * (round_n - 1) if side != null else 0.0
	return C("baseIncome") + C("incomeGrowth") * (round_n - 1) + own

static func incomePreview(side: SideState, round_n: int = 1) -> float:
	return baseIncome(round_n if round_n else 1, side) + C("mineIncome") * side.mine + side.bonusIncome - owed(side)

# the relic Debtor's Purse: what it takes back each round
static func owed(side: SideState) -> float:
	return C("loanBack") if truthy(side.rules.get("loan")) else 0.0

# ---------- heroes ----------
# A hero building has one unit and never more: a hero who learns an ability at each level up to the 5th (Evan, 2026-12-29: "These buildings
# only spawn a single unit and that unit has abilities that unlock each level up to level 5"). `abilities` in the data holds them, each with
# the traits it gives; it has no upgrade paths
static func isHero(def: Dictionary) -> bool: return def.get("hero", false)

# what a hero knows at this level
static func known(def: Dictionary, L: int) -> Array: return def.abilities.slice(0, L)

# A hero who still stands as the round begins isn't joined by another: it is healed, has what its building has learnt since, and the shields
# one who arrives would have (more: Charged shells' and Unbroken's, as a share of its health), but never on top of what is left of the last ones
static func renew(st: Dictionary, u: Unit, spec: Dictionary, L: int, more := 0.0) -> void:
	var had := u.maxHp
	u.maxHp = float(spec.hp) * u.vet
	u.hp *= u.maxHp / had
	u.hp += (u.maxHp - u.hp) * C("heroHeal")
	u.dmg = float(spec.dmg) * u.vet
	u.star = starlight(st.sides[u.owner], u.se)
	u.ivl = float(spec.ivl)
	u.spd = float(spec.spd)
	setTraits(u, spec.traits)
	u.sup = spec.sup
	u.level = L
	var side: SideState = st.sides[u.owner]
	if truthy(u.traits.get("flock")): side.flock = u
	var was := u.shield
	u.shield = 0.0
	stoneskin(side, u)
	if truthy(u.traits.get("livingStone")): u.shield = maxf(u.shield, u.maxHp * float(u.traits.livingStone))
	if truthy(u.traits.get("shielded")): u.shield += float(u.traits.shielded)
	u.shield = maxf(u.shield + u.maxHp * more, was)
	ab(st, "renew", u, u, 0.6, {"up": int(u.maxHp > had)})

# by his name, since there is only one: he may still stand from before his building was sold and placed again, or be up again as himself (comeBack)
static func heroOf(st: Dictionary, si: int, b: Building) -> Unit:
	for u: Unit in st.units:
		if not u.dead and u.owner == si and not u.tamed and u.name == b.def.unit.name: return u
	return null

# whatever would send one more of him (War Drums, a Moonwell, a relic) makes him stronger instead, never weaker: Last Horn's half health isn't his
static func hearten(u: Unit, n: float, hpMult := 0.0) -> void:
	var k := 1 + C("heroMore") * n
	var h := k * maxf(1.0, hpMult)
	u.dmg *= k
	u.maxHp *= h
	u.hp *= h
	u.extra = true

# ---------- spawning ----------
static func levelMult(L: int) -> float:
	return (1 + C("upgradeStat") * (L - 1)) * (1 + C("levelUnitWorth") * (L - 1))

# a hero gains less health and damage with a level than others: he learns an ability with it, too
static func heroMult(L: int) -> float: return 1 + (levelMult(L) - 1) * C("heroGrow")

# how much more health and damage the enemy's units have against a team of n, as a share; the last boss has his own
static func teamFoe(n: int, boss := false) -> float: return float((GD.COOP_CFG.bossStats if boss else GD.COOP_CFG.foeStats)[n - 1])

# a unit's numbers as its building arrives at level L, before anything in the base changes them (for cards)
static func arrivalUnit(def: Dictionary, L: int) -> Dictionary:
	var k := heroMult(L) if isHero(def) else levelMult(L)
	return def.unit if L <= 1 else def.unit.merged({"hp": def.unit.hp * k, "dmg": def.unit.dmg * k}, true)

# those numbers u with the relic Broodmother's Egg: one more of them and each weaker; a hero is weaker too, and stronger in place of a second one (for cards)
static func hatched(def: Dictionary, u: Dictionary) -> Dictionary:
	var one := isHero(def)
	var k := C("egg") * (1 + C("heroMore") * C("eggN") if one else 1.0)
	return u.merged({"n": float(u.n) + (0.0 if one else C("eggN")), "hp": u.hp * k, "dmg": u.dmg * k}, true)

static func _apply(s: Dictionary, m: Dictionary) -> void:
	if m.has("traits"):
		s.traits.merge(m.traits, true)
	if truthy(m.get("hpMult")):
		s.hp *= float(m.hpMult)
	if truthy(m.get("dmgMult")):
		s.dmg *= float(m.dmgMult)

static func effectiveSpec(side: SideState, b: Building, levelOverride: int = 0):
	var u = b.def.get("unit")
	if u == null:
		return null
	var L = levelOverride if levelOverride else b.level
	var made := madeAs(side, b)   # a Casting Floor's are its neighbour's, as they rolled there, at its own level and with its own roll on top
	if not is_same(made, b.def):
		u = made.unit
		var roll = b.def.get("roll")
		if roll != null: u = u.merged({"hp": float(u.hp) * (1 + float(roll[0]) / 100), "dmg": float(u.dmg) * (1 + float(roll[1]) / 100)}, true)
		if b.def.has("vat"): u = u.merged({"hp": float(u.hp) * float(b.def.vat)}, true)   # and what it gave to the Alchemist's Vat
	var lvl = levelMult(L) if not isHero(b.def) else heroMult(L)
	var s = {"name": u.name, "n": float(u.n), "hp": float(u.hp) * lvl, "dmg": float(u.dmg) * lvl, "ivl": float(u.ivl), "rng": float(u.rng),
		"spd": float(u.spd), "kind": u.kind, "dt": u.dt, "at": u.at, "rad": u.get("rad", 0), "traits": u.traits.duplicate(), "sup": []}
	if isHero(b.def):
		for a in known(b.def, L): s.traits.merge(a.gives, true)
	if shares(side) or truthy(s.traits.get("chimera")) or not is_same(made, b.def): _spread(side, b, s.traits)   # a Casting Floor's own trait too
	if cmdV(side, "mimic"): mimic(side, b, s.traits)
	if cmdV(side, "traitK"):
		for x in GD.RUN.TRAITS:
			var has_it = s.traits.get(x.id)
			if has_it is Dictionary: s.traits[x.id] = has_it.merged({"dmg": float(has_it.dmg) * cmdV(side, "traitK")}, true)
			elif truthy(has_it): s.traits[x.id] = float(has_it) * cmdV(side, "traitK")
	if truthy(s.traits.get("volatile")): s.traits.volatile = s.traits.volatile.merged({"dmg": float(s.traits.volatile.dmg) * lvl}, true)   # it grows with the level, as health and damage do
	if truthy(s.traits.get("shielded")): s.traits.shielded = float(s.traits.shielded) * lvl   # so does this
	for n in auraTouch(side, b):
		if n.def.kind == "aura":
			var a = n.def.aura
			var boost = 1 + 0.1 * (n.level - 1)
			var ak: String = (base_id(n.def) + n.path) if n.path != null else ""
			var av = pathVal(n)
			if ak == "de_fireA":
				a = a.duplicate(); a.dmgMult = 1 + av
			elif ak == "de_fireB":
				a = a.duplicate(); a.dmgMult = 1 + av; a.hpMult = 1
			_apply(s, a)
			s.hp *= boost
			s.sup.append([n.uid, (supportMult(n.level) - 1) * supRoll(n.def)])
			auraPath(s, ak, av)
			if truthy(a.get("pride")):
				var kinds = {}
				for x in auraTouch(side, n):
					if x.def.kind == "spawner": kinds[base_id(x.def)] = true
				var pm = 1 + (av if ak == "b_lightA" else float(a.pride)) * kinds.size()
				s.hp *= pm
				s.dmg *= pm
				if ak == "b_lightB": s.ivl /= 1 + av * kinds.size()
	selfPath(s, b, L)
	if hasBoth(b, L):
		for p in ["A", "B"]:
			b.path = p
			selfPath(s, b, L)
		b.path = null
	if truthy(s.traits.get("lonely")):   # The White Stag: stronger for each empty place in the deck
		var lone := 1 + minf(C("lonelyMax"), float(s.traits.lonely) * num(side.rules.get("empty")))
		s.hp *= lone
		s.dmg *= lone
	DragonTide.baseStats(side, b, s)
	var hall = side.uniq.get("q_beggar")
	if hall != null and b.def.rarity == "Bronze":
		if hall.path == "A":
			s.hp *= 1 + pathVal(hall)
			s.dmg *= 1 + pathVal(hall)
		elif hall.path == "B": s.traits.shieldWall = maxf(num(s.traits.get("shieldWall")), minf(0.75, pathVal(hall)))
	var stone = side.uniq.get("q_parley")
	if stone != null and stone.path == "A":
		var pact := 1 + pathVal(stone) * GD.FACTIONS.filter(func(f): return side.lv(f) >= 2).size()
		s.hp *= pact
		s.dmg *= pact
	s.dmg *= 1 + supportTotal(s.sup)
	var lv = side.lv("Orcs")
	if wide(side, "Orcs") or (lv >= 2 and made.faction == "Orcs"):
		s.hp *= 1 + bonusC(side, "Orcs", "warband")
		s.dmg *= 1 + bonusC(side, "Orcs", "warband")
	var star := starlight(side, elementIn(side, made))
	s.hp *= star
	s.dmg *= star
	var beast = side.lv("Beastkin")
	if wide(side, "Beastkin") or (beast >= 2 and made.faction == "Beastkin"):
		s.dmg *= 1 + minf(bonusC(side, "Beastkin", "openCap"), bonusC(side, "Beastkin", "openStep") * openAround(side, b))
	var auto = side.lv("Automata")
	if wide(side, "Automata") or (auto >= 2 and made.faction == "Automata"):
		var ck = 1 + bonusC(side, "Automata", "assembly") * copies(side, b).size()
		s.hp *= ck
		s.dmg *= ck
	if b.harvest and truthy(s.traits.get("harvest")):   # for its Wraiths alone: a Casting Floor may spawn others by now
		var k = 1 + minf(1.0, orf(s.traits.get("hungerStep"), 0.02) * b.harvest)
		s.hp *= k
		s.dmg *= k
	if truthy(s.traits.get("trophyHunt")):
		var k := HeroAbilities.hunted(s.traits, b.harvest)
		s.hp *= k
		s.dmg *= k
	s.hp *= side.edge * side.hpUp
	s.dmg *= side.edge * side.dmgUp
	s.ivl /= side.haste
	# Muster: one unit for every 2 buildings in the base. War songs: stronger for each different one
	if truthy(s.traits.get("muster")): s.n += clampi(ceili(side.placed.size() / 2.0), 1, int(s.traits.muster)) - 1
	# Mass grave: one more for every few of its side's units that died in the last round
	if truthy(s.traits.get("graves")): s.n += mini(int(s.traits.graves.max), side.deathsLast / int(s.traits.graves.per))
	if truthy(s.traits.get("warSong")):
		var other = {}
		for x in side.placed: other[base_id(x.def)] = true
		s.dmg *= 1 + float(s.traits.warSong) * other.size()
	if truthy(side.rules.get("skyhook")) and s.kind == "melee":
		s.traits.reach = true
	if truthy(side.rules.get("pennant")):
		s.dmg *= 1 + C("pennantStep") * pennantKinds(side)
	var army := 1.0 + cmdV(side, "legion") * side.placed.size()
	if cmdV(side, "treasure"): army += minf(cmdV(side, "treasureMax"), cmdV(side, "treasure") * (side.saved if side.saved >= 0 else side.gold) / 100.0)
	if cmdV(side, "swell"): army += cmdV(side, "swell") * floorf(side.now / cmdV(side, "swellEvery", 3.0))
	s.hp *= army
	s.dmg *= army
	if cmdV(side, "small") and s.n > 0 and b.def.kind == "spawner" and b.def.shape.reduce(func(a, x): return a + x.count("#"), 0) <= int(cmdV(side, "small")): s.n += 1
	relicStats(side, b, s)
	if onLey(side, b):
		s.dmg *= 1 + float(side.twists.ley.dmg)
	s.rng = capRng(s.rng)
	return twisted(side, s)

# ---------- what the rule relics do to a building's units ----------
static func relicStats(side: SideState, b: Building, s: Dictionary) -> void:
	var r: Dictionary = side.rules
	if r.is_empty(): return
	var k := 1.0    # health and damage
	if hermit(side, b): k += C("hermit")
	if truthy(r.get("keystone")): k += C("keystone") * side.towerLvl
	if truthy(r.get("scales")) and evenLevels(side): k += C("scales")
	if truthy(r.get("motley")): k += C("motley") * activeBonuses(side)
	if truthy(r.get("gem")) and rough(b.def): k += C("gem")
	if truthy(r.get("nest")): k += C("nest") * num(r.nest)
	if truthy(r.get("acorn")): k += rooted(side.now, b)
	s.hp *= k
	s.dmg *= k
	if truthy(r.get("mason")): s.dmg *= 1 + C("mason") * fullRows(side).size()
	if truthy(r.get("drill")) and pennantKinds(side) == 1: s.ivl /= 1 + C("drill")

# Balanced Scales: at least scalesMin buildings in the base, all of the same level
static func evenLevels(side: SideState) -> bool:
	return side.placed.size() >= int(C("scalesMin")) and side.placed.all(func(b): return b.level == side.placed[0].level)

# Patchwork Cloak: how many factions and elements have a bonus on
static func activeBonuses(side: SideState) -> int:
	return side.levels.values().filter(func(v): return v > 0).size()

# Rough Diamond: a building with an Average roll or worse, or none (Run.rollRank, which this file can't ask)
static func rough(def: Dictionary) -> bool:
	if def.get("unique", false): return false
	var roll = def.get("roll")
	if roll == null or roll.is_empty(): return true
	var m := float(GD.RUN.RUN_CFG.rollMax)
	return m <= 0 or (int(roll[0]) + int(roll[1]) + 2 * m) / (4 * m) < float(GD.RUN.RUN_CFG.rollRanks[int(C("gemRank")) + 1].at) - 1e-9

# Deeproot Acorn: what the rounds a building has stood in one place give it
static func rooted(round_n: int, b: Building) -> float:
	return minf(C("acornMax"), C("acorn") * maxi(0, round_n - b.stood))

# Weaver's Spindle and Ozrith: whether buildings share the trait they were found with. An aura has nothing of its own to use one for: it only passes it on
static func shares(side: SideState) -> bool:
	return truthy(side.rules.get("thread")) or cmdV(side, "share") != 0

# the ids of the traits a building has with these beside it, in the order of RUN.TRAITS: its own, theirs if buildings share
# them, and every one in the base (all) for the Chimera Pit; none that this building may never have
static func traitsWith(side: SideState, def: Dictionary, near: Array, all: Array) -> Array:
	var has := {str(def.get("trait", "")): true}
	if def.kind == "spawner":
		if shares(side): for n in near: has[str(n.def.get("trait", ""))] = true
		if truthy(def.unit.traits.get("chimera")): for id in all: has[id] = true
	return GD.RUN.TRAITS.filter(func(x): return has.has(x.id) and (x.id == str(def.get("trait", "")) or not x.never.has(base_id(def)))).map(func(x): return x.id)

static func traitsOn(side: SideState, b: Building) -> Array:
	var on := traitsWith(side, b.def, neighbors(side, b), traitsIn(side))
	var made := madeAs(side, b)
	if is_same(made, b.def): return on
	# a Casting Floor's units: with the trait of the building they are copied from, and none that one may never have
	return GD.RUN.TRAITS.filter(func(x): return x.id == made.get("trait", "") or on.has(x.id) and not x.never.has(base_id(made))).map(func(x): return x.id)

# the different traits in a base, in the order of RUN.TRAITS
static func traitsIn(side: SideState) -> Array:
	return GD.RUN.TRAITS.map(func(x): return x.id).filter(func(id): return side.placed.any(func(b): return b.def.get("trait", "") == id))

# Ozrith (prototype): the abilities of the units of adjacent buildings, for those that spawn units
const NO_MIMIC := ["titan", "muster", "recast", "song", "graves", "tamer", "chimera", "hoard", "brood", "hatch", "lonely", "surge"]
static func mimic(side: SideState, b: Building, t: Dictionary) -> void:
	if b.def.kind != "spawner" or b.held: return
	for n in neighbors(side, b) if cmdV(side, "mimic") < 2 else side.placed:
		if n.def.kind != "spawner" or n.def.get("unit") == null: continue
		for k in n.def.unit.traits:
			if not NO_MIMIC.has(k) and not t.has(k): t[k] = n.def.unit.traits[k]

static func _spread(side: SideState, b: Building, t: Dictionary) -> void:
	if b.def.kind != "spawner": return
	var on := traitsOn(side, b)
	for x in GD.RUN.TRAITS:
		if on.has(x.id): t.merge(x.gives)

# Master's Blueprint: whether a building that spawns units has both of its paths
static func hasBoth(b: Building, L: int) -> bool:
	return b.both and not isHero(b.def) and L >= int(C("pathLevel"))

# Hermit's Lantern: a building that spawns units, with no building on any tile beside it
static func hermit(side: SideState, b: Building) -> bool:
	return truthy(side.rules.get("hermit")) and b.def.kind == "spawner" and not b.held and neighbors(side, b).is_empty()

# Mason's Level: the rows of the base with rowMin open tiles or more, and a building on every one of them
static func fullRows(side: SideState) -> Array:
	var open := {}
	var full := {}
	for c in side.unlocked:
		open[c.y] = open.get(c.y, 0) + 1
		if side.cells.has(c): full[c.y] = full.get(c.y, 0) + 1
	var out := open.keys().filter(func(y): return open[y] >= int(C("rowMin")) and full.get(y, 0) == open[y])
	out.sort()
	return out

# a unit's numbers under Thick Fog and Rust Moon
static func twisted(side: SideState, s: Dictionary) -> Dictionary:
	if not side.twists.has("fog") and not side.twists.has("rust"): return s
	var o = s.duplicate()
	if side.twists.has("fog"): o.rng = minf(o.rng, float(side.twists.fog.range))
	if side.twists.has("rust"): o.at = "Unarmored"
	return o

# the tower outranges every unit (Evan, first playtest)
static func capRng(r: float) -> float:
	return minf(r, C("towerRng") - C("rangeGap"))

static func auraPath(s: Dictionary, ak: String, v: float) -> void:
	var t: Dictionary = s.traits
	match ak:
		"d_stormA": t.chainN = 2; t.chainPct = v
		"d_stormB": s.ivl /= 1 + v
		"h_shadowA": t.backstab = maxf(num(t.get("backstab")), v)
		"e_earthA": t.regenRate = maxf(num(t.get("regenRate")), v)
		"e_earthB": t.bark = maxf(num(t.get("bark")), minf(0.75, v))
		"u_frostA": t.boneArmy = maxf(num(t.get("boneArmy")), v)
		"u_frostB": t.graveChill = maxf(num(t.get("graveChill")), v)
		"a_lightA": t.chargedN = v
		"a_lightB": t.liveShell = maxf(num(t.get("liveShell")), v)
		"q_parleyB": t.livingStone = maxf(num(t.get("livingStone")), v)
		"dr_fireA": t.kindle = maxf(num(t.get("kindle")), v)
		"dr_fireB": t.hotBlood = maxf(num(t.get("hotBlood")), v)
		"t_shadowA": t.dreadVuln = maxf(num(t.get("dreadVuln")), v)
		"t_shadowB": t.dreadBlind = maxf(num(t.get("dreadBlind")), minf(0.75, v))

static func selfPath(s: Dictionary, b: Building, L: int) -> void:
	if b.path == null:
		return
	var t: Dictionary = s.traits
	var v = pathVal(b, L)
	var k: String = base_id(b.def) + b.path
	match k:
		"h_fireA": t.volley = v
		"h_fireB": t.markBurn = v
		"h_frostA": t.deathFreeze = v
		"h_frostB": t.shieldWall = minf(0.75, v)
		"h_stormA": t.clap = v
		"h_stormB": t.rideThrough = true
		"h_earthA":
			var p = pathDef(b)
			t.spearsRe = float(p.v) / pathK(L if L else b.level)
		"h_earthB": t.skyguard = v
		"h_lightA": t.holy = v
		"h_lightB": t.avenger = v
		"d_fireA": t.molten = v
		"d_fireB": s.rng *= 1 + v
		"d_frostA": t.shatter = v
		"d_frostB": t.unstoppable = true
		"d_earthA": t.aftershock = v
		"d_earthB": t.livingStone = v
		"d_shadowA": t.binding = minf(0.6, v)
		"d_shadowB": t.spreadRune = true
		"d_lightA": t.splash = t.splash.merged({"pct": v}, true)
		"d_lightB": t.flak = true
		"e_fireA": t.wildfire = v
		"e_fireB": t.phoenix = true
		"e_frostA": t.frostbite = v
		"e_frostB": t.skyScreen = v
		"e_stormA": t.pierceN = 2; t.piercePct = v
		"e_stormB": s.rng *= 1 + v
		"e_shadowA": t.execute = v
		"e_shadowB": t.bleed = v
		"o_fireA": t.launchAll = true
		"o_fireB": t.pitch = v
		"o_frostA": t.packAll = true
		"o_frostB": t.hamstring = minf(0.6, v)
		"o_stormA": t.diveBomb = v
		"o_stormB": t.net = v
		"o_earthA": t.frenzy = v
		"o_earthB": t.warCry = v
		"o_shadowA": t.trophies = v
		"o_shadowB": t.poison = v
		"o_lightA": t.bristle = v
		"o_lightB": t.guard = true
		"u_fireA":
			var d = b.def.unit.traits.get("deathBurst")
			if not truthy(d):
				d = {"r": 3, "dmg": 30}
			t.deathBurst = {"r": float(d.r) * (1 + v), "dmg": float(d.dmg) * (1 + v)}
		"u_fireB": t.ashCloud = minf(0.6, v)
		"u_stormA": t.lifesteal = v
		"u_stormB": t.sharedBlood = true
		"u_earthA": t.shrapnel = v
		"u_earthB": t.plague = v
		"u_shadowA": t.hungerStep = v
		"u_shadowB": t.phase = minf(0.6, v)
		"u_lightA": t.massMend = minf(1.0, v)
		"u_lightB": t.darkRite = v
		"de_frostA": t.frozenSolid = v
		"de_frostB": t.pierce = true; t.piercePct = v
		"de_stormA": t.eye = true
		"de_stormB": t.shortCircuit = v
		"de_earthA": t.stoneForm = minf(0.6, v)
		"de_earthB": t.crushDive = v
		"de_shadowA": t.wide = true
		"de_shadowB": t.soulFeast = v
		"de_lightA": t.ironChains = v
		"de_lightB": t.hardLanding = v
		"b_fireA": t.embers = v
		"b_fireB": t.lastSpark = v
		"b_frostA": t.frostHoof = v
		"b_frostB": t.crush = v
		"b_stormA": t.mob = v
		"b_stormB": t.peck = minf(0.6, v)
		"b_earthA": t.caveIn = v
		"b_earthB": t.packed = v
		"b_shadowA": t.leap = v
		"b_shadowB": t.pounce = 2 + v
		"a_fireA": t.meltAt = v
		"a_fireB": t.deathBurst = {"r": 3, "dmg": v}
		"a_frostA": t.frostRound = v
		"a_frostB": t.relock = v
		"a_stormA": t.relay = v
		"a_stormB": t.shortCircuit = v
		"a_earthA": t.bond = v
		"a_earthB": t.looseStones = v
		"a_shadowA": t.mirror = minf(0.9, v)
		"a_shadowB": t.copy = minf(1.0, v)
		"c_musterA": t.warSong = v
		"c_musterB": t.shieldWall = minf(0.75, v)
		"c_spireA": t.song = v
		"c_spireB": t.echoNote = v
		"c_cradleA": t.deathStun = v
		"c_graveA": t.graves = {"per": C("graveDeep"), "max": v}
		"c_graveB": t.coins = v
		"c_castingA":
			s.hp *= 1 + v; s.dmg *= 1 + v
		"c_chimeraA":   # Many skins
			var skins: float = 1 + v * GD.RUN.TRAITS.filter(func(x): return truthy(t.get(x.id))).size()
			s.hp *= skins; s.dmg *= skins
		"c_chimeraB":   # Raw power
			for x in GD.RUN.TRAITS:
				var has = t.get(x.id)
				if has is Dictionary: t[x.id] = has.merged({"dmg": float(has.dmg) * v}, true)
				elif truthy(has): t[x.id] = float(has) * v
		"c_castingB": t.plated = v
		"c_cradleB": t.titan = v
		"dr_frostA": t.coldBreath = minf(0.6, v)
		"dr_frostB": t.brittle = v
		"dr_stormA": t.crash = v
		"dr_stormB": t.skybane = v
		"dr_earthA": t.hoardShield = v
		"dr_earthB": t.hoardShare = v
		"dr_shadowA": t.bloodFury = v
		"dr_shadowB": t.phoenix = true
		"dr_lightA": t.firstThrow = 2 + v
		"dr_lightB": t.glare = minf(0.75, v)
		"t_fireA": t.scald = v
		"t_fireB": t.boil = v
		"t_frostA": t.vanish = {"heal": 0.0, "t": v}
		"t_frostB": t.frostbite = v
		"t_stormA": t.bleed = v
		"t_stormB": t.breach = v
		"t_earthA": t.shortCircuit = v
		"t_earthB":
			t.regen = true
			t.regenRate = maxf(num(t.get("regenRate")), v)
		"t_lightA": t.moonShell = v
		"t_lightB": t.moonHaste = v
		"c_nestA": t.hoard = v
		"c_nestB": t.plunder = v
		"c_pierA": t.surge = v
		"c_pierB": t.surf = v
		"q_eggA": t.brood = v
		"q_eggB": t.sear = v
		"q_stagA": t.shatter = v
		"q_stagB":   # it falls twice, and freezes them both times
			t.deathFreeze = v
			t.phoenix = true

static func pennantKinds(side: SideState) -> int:
	var k = {}
	for p in side.placed:
		if p.def.kind == "spawner" and p.def.get("unit") != null:
			k[madeAs(side, p).unit.kind] = true   # a Casting Floor's units are its neighbour's
	return k.size()

static func has(side: SideState, tag: String, u: Unit) -> bool:
	if u.lord or u.giant: return false   # the boss himself is of no faction or element
	var lv = side.lv(tag)
	return wide(side, tag) or (lv >= 2 and (u.sf == tag or u.se == tag))

# Starlight, Aether's bonus (Evan, 2026-12-30: "it counts as its own special element that has bonuses at 1, 2 and 3 buildings", and "Starlight"):
# how many times its usual health and damage a unit of this element has in this round. It grows with the rounds of the battle, up to a
# limit: at 1 for Aether units, at 2 for the whole army, at 3 for all twice as fast and as far
static func starlight(side: SideState, el) -> float:
	var lv := side.lv(GD.AETHER)
	if lv < 1 or lv < 2 and (el == null or el != GD.AETHER): return 1.0
	return 1 + minf(C("starMax"), C("starStep") * side.now) * (2 if lv >= 3 else 1)

# brings a unit's health and damage up to this round's: a new one, or one that lived through the last. It never takes any away
static func shine(side: SideState, u: Unit) -> void:
	if u.lord or u.giant: return
	var k := starlight(side, u.se) / u.star
	if k <= 1: return
	u.maxHp *= k; u.hp *= k; u.dmg *= k; u.star *= k

# a round begins: what the screen shows of it. The units that carry it gleam, and at 3 the sign of the big bonuses says how much it is now
const GLEAMS := 24   # no more units than this
static func gleam(st: Dictionary, side: SideState) -> void:
	if side.lv(GD.AETHER) < 1: return
	var n := 0
	for u: Unit in st.units:
		if u.owner != side.idx or u.dead or u.star <= 1 or n >= GLEAMS: continue
		n += 1
		ab(st, "starlight", u, u, 0.9, {"much": (u.star - 1) / (2 * C("starMax"))})
	if side.lv(GD.AETHER) >= 3: side.did(GD.AETHER, 100 * (starlight(side, GD.AETHER) - 1))

static func makeUnit(st: Dictionary, si: int, spec: Dictionary, pos: float, src, sf, se, is_summon: bool, lat = null, strip := -1) -> Unit:
	var side: SideState = st.sides[si]
	var u = Unit.new()
	u.id = st.nextUnit; st.nextUnit += 1
	u.side = side.team
	u.owner = si
	u.pos = pos
	if st.strips:
		u.strip = strip if strip >= 0 else (side.strip if side.strip >= 0 else (stripAt(st, float(lat)) if lat != null else mini(st.strips - 1, int(st.rng.next() * st.strips))))
		u.lat = inStrip(st, u.strip, float(lat) if lat != null else stripMid(st, u.strip) + (st.rng.next() * 2 - 1) * (st.laneHalf / st.strips - 1))
	else: u.lat = float(lat) if lat != null else (st.rng.next() * 2 - 1) * (st.laneHalf - 1)
	var rad = spec.get("rad")
	u.rad = float(rad) if truthy(rad) else (1.2 if spec.kind == "siege" else (1.0 if float(spec.hp) >= 160 else 0.8))
	u.name = spec.name
	u.kind = spec.kind
	u.flying = spec.kind == "flying"
	u.hp = float(spec.hp)
	u.maxHp = float(spec.hp)
	u.dmg = float(spec.dmg)
	u.ivl = float(spec.ivl)
	u.rng = capRng(float(spec.rng))
	if side.twists.has("fog"): u.rng = minf(u.rng, float(side.twists.fog.range))
	u.sight = GD.CFG.sight
	u.spd = float(spec.spd)
	u.dt = spec.dt
	u.at = "Unarmored" if side.twists.has("rust") else spec.at
	setTraits(u, spec.traits if spec.get("traits") != null else {})
	u.src = int(orf(src, 0.0))
	u.sup = spec.get("sup")
	u.sf = sf
	u.se = se
	u.cd = st.rng.next() * 0.4
	u.cloaked = spec.get("traits") != null and truthy(spec.traits.get("cloak"))
	u.summon = is_summon
	stoneskin(side, u)
	if truthy(u.traits.get("livingStone")):
		u.shield = maxf(u.shield, u.maxHp * float(u.traits.livingStone))
	if truthy(u.traits.get("shielded")): u.shield += float(u.traits.shielded)
	st.units.append(u)
	u.ix = st.units.size() - 1
	u.p0 = u.pos
	st.bySide[u.side].append(u)
	if st.has("giant"): u.wall = walled(st, u)
	var px = st.get("posIndex")
	if px != null: px.join(u)
	if side.spawnTally != null:
		tally(side.spawnTally, u)
	if not side.spawnLog.has(u.name):
		side.spawnLog[u.name] = {"n": 0, "kind": u.kind, "dt": u.dt, "at": u.at, "el": u.se, "air": false}
	side.spawnLog[u.name].n += 1
	if canHitAir(u): side.spawnLog[u.name].air = true   # a path or a relic can give it to one building's and not to another's
	side.sent += 1
	if fightsAir(u): side.sentAir += 1
	return u

# Earth's shield, a share of its health: again for one that gets its real health only after makeUnit (a risen Skeleton, a big goblin)
static func stoneskin(side: SideState, u: Unit) -> void:
	if has(side, "Earth", u): u.shield = u.maxHp * bonusC(side, "Earth", "stoneskin")

static func setTraits(u: Unit, t: Dictionary) -> void:
	u.traits = t
	u.trRegen = truthy(t.get("regen"))
	u.trUnstoppable = truthy(t.get("unstoppable"))
	u.trConsecrate = truthy(t.get("consecrate"))
	u.trAbility = truthy(t.get("challenge")) or u.trConsecrate or truthy(t.get("howl")) or truthy(t.get("bristle")) or truthy(t.get("stomp")) or truthy(t.get("snare")) or truthy(t.get("hammer")) or HeroAbilities.TIMED.any(func(k): return t.has(k))
	u.trHeroic = HeroAbilities.ALL.any(func(k): return t.has(k))
	u.trPace = t.has("rage") or t.has("fireDance") or u.quickT > 0
	u.trStruck = DragonTide.STRUCK.any(func(k): return t.has(k))
	u.trCornered = DragonTide.CORNERED.any(func(k): return t.has(k))
	u.trFury = DragonTide.FURY.any(func(k): return t.has(k))
	u.trBackline = truthy(t.get("backline"))
	u.trPasses = truthy(t.get("passes"))
	u.trRideThrough = truthy(t.get("rideThrough"))
	u.trHook = truthy(t.get("hook"))
	u.trSkyScreen = truthy(t.get("skyScreen"))
	u.trGuard = truthy(t.get("guard"))
	u.trAir = truthy(t.get("reach")) or truthy(t.get("flak"))
	u.trFightsAir = fightsAir(u)
	u.trLure = truthy(t.get("lure"))
	u.trTrample = truthy(t.get("trample"))
	u.trBlink = truthy(t.get("blink"))
	u.trSneak = truthy(t.get("sneak"))
	u.trBeast = u.trTrample or truthy(t.get("tunnel")) or truthy(t.get("trail")) or truthy(t.get("leap")) or truthy(t.get("meltdown"))
	u.trSlow = u.trUnstoppable or (u.trBackline and u.kind == "flying") or u.trBeast
	u.trExt = u.trBackline or u.trRideThrough

static func summon(st: Dictionary, si: int, key: String, pos: float, parent = null, lat = null):
	if st.units.size() > SAFETY_MAX_UNITS:
		return null
	var spec: Dictionary = GD.SUMMONS[key].duplicate()
	spec.traits = GD.SUMMONS[key].traits.duplicate()
	spec.hp *= st.sides[si].edge * st.sides[si].hpUp
	spec.dmg *= st.sides[si].edge * st.sides[si].dmgUp
	spec.ivl = float(spec.ivl) / st.sides[si].haste
	var u := makeUnit(st, si, spec, pos, parent.src if parent != null else 0, parent.sf if parent != null else null, parent.se if parent != null else null, true, lat, parent.strip if parent != null else -1)
	shine(st.sides[si], u)
	return u

# Champion's Dais: the strongest spawners it touches (Second champion: two), each sending one champion -> the shield it comes with
static func champions(side: SideState) -> Dictionary:
	var out = {}
	for a in side.placed:
		if a.def.get("aura") == null or not truthy(a.def.aura.get("champion")): continue
		var sp = ssort(auraTouch(side, a).filter(func(n): return n.def.kind == "spawner"), func(p, q): return float(q.def.cost) * q.level - float(p.def.cost) * p.level)
		for b in sp.slice(0, 2 if a.path == "A" else 1): out[b] = maxf(out.get(b, 0.0), pathVal(a) if a.path == "B" else 0.0)
	return out

# a champion's numbers: those of n units in one, the shields and blasts they have whatever their health included
static func asGiant(spec: Dictionary, n: float) -> void:
	spec.hp *= n
	spec.dmg *= n
	if truthy(spec.traits.get("shielded")): spec.traits.shielded = float(spec.traits.shielded) * n
	for k in ["volatile", "deathBurst"]:
		if truthy(spec.traits.get(k)): spec.traits[k] = spec.traits[k].merged({"dmg": float(spec.traits[k].dmg) * n}, true)

# Slumber: a Titan wakes only every titanEvery-th round, and each is stronger than the one before
const TITAN_EVERY := 3
static func sleeps(st: Dictionary, b: Building) -> bool:
	if b.def.get("unit") == null: return false
	return truthy(b.def.unit.traits.get("titan")) and st.round % TITAN_EVERY != 0 or st.round < hatches(b.def, st.round)

# The Golden Egg: the round its next Dragon comes in, this one or a later one; 0 for any other building
static func hatches(def: Dictionary, round_n: int) -> int:
	var first := int(num(def.unit.traits.get("hatch")))
	if first == 0 or round_n <= first: return first
	return round_n + (round_n - first) % int(C("hatchEvery"))

# Who takes the blows for the others: the role Tank, and everybody else who fights up close with tankHp health or more (an Earthshaker, a Furnace Golem)
static func tanky(def: Dictionary) -> bool:
	var d: Dictionary = GD.DEF.get(base_id(def), def)   # without its roll
	return d.get("role", "") == "Tank" or (d.unit.kind == "melee" and d.unit.hp >= C("tankHp"))

# Where a unit comes onto the lane: near its tower, whoever is tanky tankAhead m before the others. All walk at one speed, so the tanks meet the enemy first
static func arrivesAt(st: Dictionary, side: SideState, tank: bool) -> float:
	var at: float = 2 + st.rng.next() * 4 + (C("tankAhead") if tank else 0.0)
	return at if side.team == 0 else st.laneLen - at

# free: one more time than its building was paid for (a relic, an aura, Overclock): its units carry no bounty. wave: the relic Tidecaller's Conch. woken: a sleeping Titan comes too (Last Horn)
static func spawnBuilding(st: Dictionary, si: int, b: Building, hpMult: float = 0.0, free := false, wave := false, woken := false) -> void:
	var side: SideState = st.sides[si]
	var hero: Unit = heroOf(st, si, b) if isHero(b.def) else null
	if hero != null and free: return hearten(hero, 1.0, hpMult)
	var spec = effectiveSpec(side, b)
	if spec == null or (sleeps(st, b) and not woken):
		return
	var nth := maxi(1, st.round / TITAN_EVERY)   # which Titan this is
	if truthy(spec.traits.get("titan")):
		var grown = 1 + float(spec.traits.titan) * (nth - 1)
		spec.hp *= grown
		spec.dmg *= grown
	if hpMult:
		spec.hp *= hpMult
	var own := 0.0 if free else float(spec.n)      # how many it sends by itself: the rest are extra
	var paid := 0.0 if free else float(spec.n)   # how many of its units carry a bounty: not those a bonus or a relic adds
	if truthy(side.rules.get("egg")):   # the relic Broodmother's Egg
		spec.n += C("eggN")
		spec.hp *= C("egg")
		spec.dmg *= C("egg")
	if lonely(st, side, b) and b.loneRound != st.round:
		spec.n += C("loneN")
		b.loneRound = st.round
	if side.uniq.has("q_beggar") and b.def.rarity == "Bronze" and st.round % int(C("beggarEvery")) == 0 and b.hallRound != st.round:
		spec.n += C("beggarN")
		side.did("q_beggar", C("beggarN"))
		b.hallRound = st.round
	if side.lv("Orcs") >= 6 and st.round % int(C("warDrumsEvery")) == 0 and b.drumRound != st.round:   # War Drums: once a round, like the banner
		spec.n += C("warDrumsN")
		side.did("Orcs", C("warDrumsN"))
		b.drumRound = st.round
	if truthy(side.rules.get("swarm")) and b.def.kind == "spawner":
		spec.n += C("swarmN")
		spec.hp *= C("swarmHp")
	# Charged shells: the first unit it sends each round (Spare shells: the first 2) gets a shield
	var shells = orf(spec.traits.get("chargedN"), 1.0) if truthy(spec.traits.get("charged")) and b.shellRound != st.round else 0.0
	if shells: b.shellRound = st.round
	if wave:   # the relic Tidecaller's Conch: the round it waited is paid for too
		spec.n *= 2
		paid *= 2
		own *= 2
	var champ = champions(side)
	var giant: bool = champ.has(b)
	var made := madeAs(side, b)
	var worth := bountyOf(b, made)
	var more := 0.0
	if isHero(b.def):   # never a second one: what more would come makes him stronger, also as the Dais's champion
		more = spec.n - 1
		spec.n = 1.0
		paid = minf(paid, 1.0)
	if giant:
		worth *= int(paid)   # one that is worth the whole group
		paid = minf(paid, 1.0)
		asGiant(spec, spec.n)
		spec.n = 1.0
		spec.rad = maxf(1.6, num(spec.rad))
	if isHero(b.def):
		if hero != null:
			if hero.summon:   # up again as himself: his building's once more
				hero.summon = false
				hero.bounty = worth if paid else 0
			hero.hero = true; hero.src = b.uid
			renew(st, hero, spec, b.level, (float(spec.traits.charged) if shells else 0.0) + champ.get(b, 0.0))
			if shells: ab(st, "charged", hero, hero, 0.5)
			if more > 0: hearten(hero, more)
			return
		spec.hp *= 1 + C("heroMore") * more
		spec.dmg *= 1 + C("heroMore") * more
	var i = 0
	var ahead := not woken and Outpost.sends(st, side, b)   # the Outpost: from there. What Last Horn calls comes to the tower
	while i < spec.n:
		var tank := tanky(made)
		var pos := arrivesAt(st, side, tank)
		if ahead: pos += (Outpost.pos(st) - 6) * (1 if side.team == 0 else -1)
		elif cmdV(side, "ride"): pos += cmdV(side, "ride") * st.laneLen * (1 if side.team == 0 else -1)
		var u = makeUnit(st, si, spec, pos, b.uid, made.faction, elementIn(side, made), false, null, b.strip)
		u.tank = tank
		if i < paid: u.bounty = worth
		u.extra = i >= own
		u.level = b.level
		u.star = starlight(side, u.se)   # effectiveSpec has it
		u.hero = isHero(b.def)
		if truthy(u.traits.get("flock")): side.flock = u
		if truthy(spec.traits.get("titan")):
			u.nth = nth
			ab(st, "wake", u, u, 0.9, {"n": u.nth})
			side.did("c_cradle", 1)
		if giant:
			u.champion = true
			u.shield += u.maxHp * champ[b]
		if truthy(spec.traits.get("plated")): u.shield += u.maxHp * float(spec.traits.plated)
		if i < shells:
			u.shield += u.maxHp * float(spec.traits.charged)
			ab(st, "charged", u, u, 0.5)
		i += 1

static func lastStand(st: Dictionary, as_: SideState) -> float:
	var t: SideState = st.sides[as_.team]
	if truthy(as_.rules.get("laststand")) and t.towerHp < t.towerMaxHp * C("lastStandAt"):
		return C("lastStandDmg")
	return 1.0

static func lonely(st: Dictionary, side: SideState, b: Building) -> bool:
	if not (truthy(side.rules.get("lone")) and b.def.kind == "spawner" and st.round % int(C("loneEvery")) == 0):
		return false
	return copiesPlaced(side, b.def) == 1

static func retrigList(side: SideState) -> Array:
	var out = []
	for a in side.placed:
		var aura = a.def.get("aura")
		if aura == null or not truthy(aura.get("retrigger")):
			continue
		var sp = auraTouch(side, a).filter(func(n): return n.def.kind == "spawner")
		if not sp.size():
			continue
		var order = ssort(sp, func(p, q): return float(q.def.cost) * q.level - float(p.def.cost) * p.level)
		var best = order[0]
		var moon = 1 + pathVal(a) if a.path == "A" else 0.0
		out.append([best, moon])
		if a.path == "B" and order.size() > 1:
			out.append([order[1], 0.0])
	return out

static func retriggered(side: SideState) -> Array:
	return retrigList(side).map(func(x): return x[0])

# Overclock (6 Automata): the building that spawns twice this round, the one with the most put into it, or null
static func overclocked(st: Dictionary, side: SideState) -> Building:
	if side.lv("Automata") < 6 or st.round % int(C("overclockEvery")) != 0: return null
	var best: Building = null
	for b in side.placed:
		if b.def.kind != "spawner" or sleeps(st, b) or ebb(st, side, b): continue
		if best == null or float(b.def.cost) * b.level > float(best.def.cost) * best.level: best = b
	return best

# ---------- Fenja: taming ----------
# What she may tame after a round: the strongest enemies she killed in it, one of each kind, the strongest first. In co-op each player's own
# kills, and those of the shared tower
static func cagesOf(side: SideState) -> Array:
	var out := []
	for u in ssort(side.catches, func(p, q): return q.bounty - p.bounty if q.bounty != p.bounty else p.id - q.id):
		if out.size() < int(cmdV(side, "tame")) and not out.any(func(o): return o.name == u.name): out.append(u)
	return out

static func tameCost(side: SideState, i: int) -> float:
	return priced(side.cages[i].bounty * cmdV(side, "tamePrice") * tameFactor(side, i))

# the kind she tamed for the last round costs more, so that the strongest isn't always the one to take, and one from a level 1 building
# less (Evan, 2026-12-29: "Build it")
static func tameFactor(side: SideState, i: int) -> float:
	return (1 + cmdV(side, "tameAgain") if tameAgain(side, i) else 1.0) * (1 - cmdV(side, "tameSmall") if tameSmall(side, i) else 1.0)
static func tameAgain(side: SideState, i: int) -> bool:
	return side.cages[i].name == side.petWas
static func tameSmall(side: SideState, i: int) -> bool:
	return side.cages[i].kin != null and side.cages[i].kin.level == 1

# In the build phase: pays for the enemy in cage i, or gets the gold back when it is the one she has. She has one a round, so another gives its price back first
static func tame(st: Dictionary, si: int, i: int) -> bool:
	var side: SideState = st.sides[si]
	if st.phase != "build" or i < 0 or i >= side.cages.size(): return false
	var back := tameCost(side, side.pet) if side.pet >= 0 else 0.0
	if i == side.pet:
		side.pet = -1
		side.gold += back
	else:
		if side.gold + back < tameCost(side, i): return false
		side.gold += back - tameCost(side, i)
		side.pet = i
	logAct(st, si, ["tame", i])
	return true

static func tamedOf(st: Dictionary, side: SideState) -> Array:
	return st.bySide[side.team].filter(func(u): return u.tamed and not u.dead and u.owner == side.idx)

static func tamers(side: SideState) -> Array:
	return side.placed.filter(func(b): return b.def.get("unit") != null and truthy(b.def.unit.traits.get("tamer")))

# how many of the enemy she paid for come: hers (tameN), and one more for each Whistler's Pen (Twins: two)
static func tamedCome(side: SideState) -> int:
	return tamers(side).reduce(func(n, b): return n + _litter(b), int(cmdV(side, "tameN")))

static func _litter(b: Building) -> int:
	return int(pathVal(b)) if b.path == "A" else 1

# as a round starts
static func comeTamed(st: Dictionary, side: SideState) -> void:
	side.petWas = ""
	if side.pet >= 0 and side.pet < side.cages.size():
		var caught: Unit = side.cages[side.pet]
		side.petWas = caught.name
		var k := 1.0
		var pens := tamers(side)
		for b in pens:
			if b.path == "B": k += pathVal(b)
		for n in int(cmdV(side, "tameN")): _sendTamed(st, side, caught, k, side.strip if side.strip >= 0 else caught.strip)
		for b in pens:
			for n in _litter(b): _sendTamed(st, side, caught, k * float(b.def.unit.traits.tamer), b.strip if b.strip >= 0 else side.strip)
	side.pet = -1
	side.cages = []

# with the health, damage, abilities, faction and element it had. Nobody earns anything for it, and it can't be tamed again
static func _sendTamed(st: Dictionary, side: SideState, was: Unit, k: float, strip: int) -> void:
	if st.units.size() > SAFETY_MAX_UNITS: return
	var u := makeUnit(st, side.idx, {"name": was.name, "kind": was.kind, "hp": was.maxHp * k * side.hpUp, "dmg": was.dmg * k * side.dmgUp, "ivl": was.ivl / side.haste,
		"rng": was.rng, "spd": was.spd, "dt": was.dt, "at": was.at, "rad": was.rad, "traits": was.traits.duplicate()}, arrivesAt(st, side, was.tank), 0, was.sf, was.se, false, null, strip)
	u.tamed = true
	u.tank = was.tank
	u.dragon = was.dragon
	u.star = was.star   # what Starlight gave it over there (the Glass Duel) is in its health and damage already
	shine(side, u)
	u.kin = was.kin
	u.champion = was.champion
	u.nth = was.nth

# Homecoming Bell: whether a building spawns twice this round, the one it was placed in. Each of your deck does so once a battle: sold and placed again, it isn't a new one
static func rings(st: Dictionary, side: SideState, b: Building) -> bool:
	return truthy(side.rules.get("bell")) and b.placedRound == st.round and not side.rung.has(b.def.id)

static func triggerSide(st: Dictionary, si: int) -> void:
	var side: SideState = st.sides[si]
	for b in side.placed.duplicate():
		if b.def.kind == "spawner":
			if ebb(st, side, b): continue
			spawnBuilding(st, si, b, 0.0, false, waves(side, b))
			if st.t == 0.0 and rings(st, side, b) and not sleeps(st, b):   # a Titan or an egg still asleep keeps its ring
				side.rung[b.def.id] = true
				spawnBuilding(st, si, b, 0.0, true, waves(side, b))
	for x in retrigList(side):
		if not ebb(st, side, x[0]): spawnBuilding(st, si, x[0], x[1], true, waves(side, x[0]))
	var over := overclocked(st, side)
	if over != null:
		var n: int = st.units.size()
		spawnBuilding(st, si, over, 0.0, true, waves(side, over))
		side.did("Automata", st.units.size() - n if not isHero(over.def) else 1)   # a hero is stronger for it, and no more of him come

# Tidecaller's Conch: whether a building's units come in waves, twice as many each time it spawns, whatever makes it spawn
static func waves(side: SideState, b: Building) -> bool:
	return truthy(side.rules.get("conch")) and not own_time(b)

# Tidecaller's Conch: whether a building waits this round, for a Moonwell and Overclock too. A Titan and The Golden Egg keep their own time. The waves begin again as the last boss comes out (gateBreaks): nobody faces him with an empty lane
static func ebb(st: Dictionary, side: SideState, b: Building) -> bool:
	return truthy(side.rules.get("conch")) and (st.round - st.get("wave0", 1)) % 2 != 0 and b.def.kind == "spawner" and not own_time(b)

# whether a building has rounds of its own to send units in: the Titan's Cradle and The Golden Egg
static func own_time(b: Building) -> bool:
	return b.def.get("unit") != null and (truthy(b.def.unit.traits.get("titan")) or truthy(b.def.unit.traits.get("hatch")))

static func supportMult(L: int) -> float:
	return 1 + C("supportDmg") + C("supportStep") * (L - 1)

static func supportTotal(sup) -> float:
	var a = 0.0
	if sup != null:
		for x in sup:
			a += x[1]
	return minf(C("supportCap"), a)

# The last round (Evan, 2026-12-24): a battle still going when it ends goes to the tower with the larger share of its health left,
# counted against what it began the battle with: a level raises the most a tower can have without healing it, so an unhurt tower is at 100%
# whatever its level. A tie is yours, as when both towers fall at once
static func roundsLeft(st: Dictionary) -> int:   # the round under way counts
	return maxi(0, int(C("lastRound")) - st.round + 1)

static func towerShare(side: SideState) -> float:
	return clampf(side.towerHp / (side.towerMaxHp - side.raised), 0.0, 1.0)

static func timeIsUp(st: Dictionary) -> bool:
	if st.round < int(C("lastRound")): return false
	st.timeUp = true
	st.phase = "over"
	st.shots.clear()
	st.winner = 0 if towerShare(st.sides[0]) >= towerShare(st.sides[1]) else 1
	return true

static func overtimePush(round_n: int) -> float:
	return 0.0 if round_n < int(C("overtimeFrom")) else C("overtimePush") * (round_n - int(C("overtimeFrom")) + 1)

static func startRound(st: Dictionary) -> bool:
	if st.phase != "build":
		return false
	if st.rec != null:
		st.rec.rounds.append(snapshot(st.sides[0]))
	if st.echo != null:
		setBase(st, 1, echoBase(st))
	st.phase = "combat"
	st.t = 0.0
	indexUnits(st)
	st.posIndex.load(st)
	for side in st.sides:
		if cmdV(side, "wash"):
			for e in st.bySide[1 - side.team].duplicate():
				if not e.dead and not e.lord and not e.giant: dealDamage(st, null, e, e.maxHp * cmdV(side, "wash"), null, {"count": side.restCount})
	for side in st.sides:
		var si: int = side.idx
		var tm: int = side.team
		side.saved = side.gold
		side.saved0 = side.gold
		side.bountyRound = 0.0
		side.tollRound = 0.0
		side.deathsRound = 0
		side.spawnTally = newTally()
		side.masterwork = side.lv("Dwarves") >= 6   # for the next build phase
		side.big = {}
		side.spawnLog = {}
		for b in owned(side) + side.sold + side.others(): b.was = b.counts()
		for u in st.units:
			if u.owner == si:
				Abilities.unhook(u)
				u.hookOn = true; u.pull = null
				u.sneakOn = true; u.behind = false
				if not truthy(u.traits.get("eye")):
					u.ramp = 0
				shine(side, u)
				if side.lv("Earth") >= 6 and not u.lord:
					side.did("Earth", u.maxHp * bonusC(side, "Earth", "stoneskin") - u.shield)
					u.shield = maxf(u.shield, u.maxHp * bonusC(side, "Earth", "stoneskin"))
				if truthy(u.traits.get("livingStone")):
					u.shield = maxf(u.shield, u.maxHp * float(u.traits.livingStone))
		triggerSide(st, si)
		if cmdV(side, "tame"): comeTamed(st, side)
		DragonTide.crown(st, side)
		side.tideT = 0.0
		side.waveT = cmdV(side, "autoWave") - cmdV(side, "firstWave", cmdV(side, "autoWave"))
		gleam(st, side)
		if side.lv("Demons") >= 6 and st.round % int(C("hellgateEvery")) == 0:
			var front: float = 2.0 if tm == 0 else st.laneLen - 2
			var lead = null   # Split Lane: it comes on the road of whoever is furthest ahead
			for u in st.bySide[tm]:
				if not u.dead and (side.strip < 0 or u.strip == side.strip) and (u.pos > front if tm == 0 else u.pos < front):
					front = u.pos; lead = u
			var g = summon(st, si, "greaterDemon", front, null, stripMid(st, lead.strip) if riven(st) and lead != null else null)
			if g != null:
				g.sf = "Demons"
				side.did("Demons", 1)
		if side.lv("Beastkin") >= 6 and st.round % int(C("stampedeEvery")) == 0: side.did("Beastkin", 1)   # Stampede: tick() runs it
		# the event The Headsman's Purse: he comes once, with the health the run gave him
		if truthy(side.rules.get("headsman")) and st.round == int(C("headsmanRound")):
			var h = summon(st, si, "headsman", 4.0 if tm == 0 else st.laneLen - 4, null, 0.0)
			if h != null:
				h.maxHp = float(side.rules.headsman)
				h.hp = h.maxHp
				st["headsman"] = h   # for the battle report: no building sent him
	palRefresh(st)
	openingVolley(st)
	return true

# Opening volley: archers with it loose once at every enemy in range as a round starts
static func openingVolley(st: Dictionary) -> void:
	for u in st.units.duplicate():
		if u.dead or not truthy(u.traits.get("volley")):
			continue
		var hit = []
		for e in st.bySide[1 - u.side]:
			if not e.dead and e.strip == u.strip and not e.cloaked and not (e.vanishT > 0) and not (e.dugT > 0) and dist(e, u) <= u.rng:
				hit.append([dist(e, u), e])
		var sorted = ssort(hit, func(a, b): return a[0] - b[0]).slice(0, int(C("splashCap")))
		for x in sorted:
			var e: Unit = x[1]
			var shot := loose(st, u, u.owner, e, u.kind)
			shot.dmg = u.dmg * float(u.traits.volley)

# ---------- a split lane ----------
# A chasm as long as the lane splits it into st.strips strips (0: the lane is whole), counted from lat -laneHalf, and nothing gets over it, in
# the air or shot. A unit stays on the strip it came on (Unit.strip): its building's (Building.strip), else its side's
# (SideState.strip). Whatever one unit does to others stops at its strip: every loop over units asks for the same one. Only
# the towers, one at each end for all, reach every strip.
# opts.sunder, co-op's Sundered Field (GD.RUN.EVENTS): a strip for each player and the enemy base they face, sides 2p and 2p + 1.
# opts.strips = k: k strips, and any side's units on any of them, as Building.strip says.
static func stripMid(st: Dictionary, k: int) -> float:
	return st.laneHalf * ((2.0 * k + 1) / st.strips - 1)

static func stripAt(st: Dictionary, lat: float) -> int:
	return clampi(int((lat / st.laneHalf + 1) / 2 * st.strips), 0, st.strips - 1) if st.strips else 0

# lat, kept off the chasm and inside strip k. No lane is there to be left at its outer edges
static func inStrip(st: Dictionary, k: int, lat: float) -> float:
	var w: float = st.laneHalf / st.strips
	var mid := stripMid(st, k)
	var gap := float(GD.COOP_CFG.chasmHalf)
	return clampf(lat, mid - w + (gap if k > 0 else 0.0), mid + w - (gap if k < st.strips - 1 else 0.0))

# each strip's own front lines, and whether they have met: [front, met]
static func stripFronts(st: Dictionary, px: PosIndex) -> Array:
	var out := []
	for k in st.strips: out.append([[null, null], false])
	for u in st.units:
		if u.dead or u.flying or u.dugT > 0 or u.dragOn: continue
		var f: Array = out[u.strip][0]
		if f[u.side] == null or (u.pos > f[u.side] if u.side == 0 else u.pos < f[u.side]): f[u.side] = u.pos
	for x in out:
		var f: Array = x[0]
		x[1] = f[0] != null and f[1] != null and f[1] - f[0] <= px.meetGap
	return out

# ---------- combat ----------
static func canHitAir(u: Unit) -> bool:
	return u.kind == "ranged" or u.kind == "caster" or u.kind == "flying" or u.flying or u.trAir

# whether it fights flyers
static func fightsAir(u: Unit) -> bool:
	return u.trAir or canHitAir(u)

static func aimable(e: Unit, air: bool) -> bool:
	return not e.cloaked and not (e.vanishT > 0) and not (e.dugT > 0) and (not e.flying or air)

static func heal(u: Unit, x: float) -> void:
	if u.dead or not (x > 0):
		return
	u.hp = minf(u.maxHp, u.hp + x)

# heal, by a unit: its building is credited with the life given back
static func healBy(st: Dictionary, by: Unit, u: Unit, x: float) -> void:
	var had := u.hp
	heal(u, x)
	if u.hp > had: countOf(st.sides[by.owner], by).healed += u.hp - had

# where what a unit does is counted: its building, also once it is sold, or the side's tameCount, champCount or restCount
static func countOf(side: SideState, u: Unit) -> Building:
	var b = byUid(side, u.src) if u.src else null
	if b != null: return b
	if u.tamed: return side.tameCount
	if u.giant: return side.giantCount
	if u.src:
		for x in side.sold: if x.uid == u.src: return x
	return side.champCount if u.lord or (not u.src and u.name == GD.SUMMONS.headsman.name) else side.restCount

static func applySlow(tgt: Unit, time: float, pct: float) -> void:
	if tgt.trUnstoppable:
		return
	if not (tgt.slowT > 0) or pct >= tgt.slowP:
		tgt.slowP = pct
	tgt.slowT = maxf(tgt.slowT, time)

static func stun(tgt: Unit, t: float) -> void:
	if not tgt.trUnstoppable:
		tgt.stunT = maxf(tgt.stunT, t)

static func freeze(tgt: Unit, t: float) -> void:
	if not tgt.trUnstoppable:
		tgt.frozenT = maxf(tgt.frozenT, t)

# For speed only: st.bySide holds each team's units in st.units order, so loops that want one team's units skip the
# other team's (same units, same order, so same results), and u.ix is the unit's place in st.units. makeUnit appends
# to both; this rebuilds them at the start of every round and whenever the end of a tick drops dead units, and
# tick() calls it too if st.units was replaced or changed some other way. terrorTeam says whether a team has any side
# with Demons (2), which can't change mid-round, so terror() can skip its scan.
static func indexUnits(st: Dictionary) -> void:
	var by: Array = [[], []]
	var i := 0
	for u in st.units:
		u.ix = i
		i += 1
		by[u.side].append(u)
	st["bySide"] = by
	st["indexed"] = st.units
	var px = st.get("posIndex")
	if px == null:
		px = PosIndex.new()
		px.load(st)
		st["posIndex"] = px
		for u in st.units: px.join(u)
	px.known = -1
	indexTerror(st)

static func indexStale(st: Dictionary) -> bool:
	var by = st.get("bySide")
	return by == null or not is_same(st.get("indexed"), st.units) or by[0].size() + by[1].size() != st.units.size()

static func indexTerror(st: Dictionary) -> void:
	var tt := [false, false]
	for s: SideState in st.sides:
		if s.lv("Demons") >= 2:
			tt[s.team] = true
	st["terrorTeam"] = tt

static func palRefresh(st: Dictionary) -> void:
	var p = [[], []]
	for u in st.units:
		if u.trConsecrate and not u.dead:
			p[u.side].append(u)
	st.pal = p

# an ability event for the visuals: { k = "ab", a = name, id, s, pos, lat, t, ... }. Visuals only: nothing reads it back
static func ab(st: Dictionary, a: String, u: Unit, at, t: float, x: Dictionary = {}) -> void:
	var e = {"k": "ab", "a": a, "id": u.id, "s": u.side, "pos": at.pos, "lat": at.lat, "t": t}
	e.merge(x, true)
	st.fx.append(e)

static func pt(e) -> Dictionary:
	return {"pos": e.pos, "lat": e.lat}

# an enemy the unit can see within r (Consecrate, Howl, Bristle and Challenge wait for one)
static func foeNear(st: Dictionary, u: Unit, r: float) -> bool:
	# any one will do, so in a big fight the position index's nearby enemies are enough (see PosIndex)
	var px = st.get("posIndex")
	if px != null and not px.inReach(u.side, u.pos, r):
		return false
	var foes: Array = px.near(st.bySide, 1 - u.side, u.pos, r) if px != null and px.active else st.bySide[1 - u.side]
	for e in foes:
		if not e.dead and e.strip == u.strip and not e.cloaked and not (e.vanishT > 0) and not (e.dugT > 0) and dist(e, u) <= r:
			return true
	return false

static func zoneAt(st: Dictionary, u: Unit, at: Dictionary, secs: float, poison: bool) -> void:
	var z = null
	for q in st.zones:
		if q.by == u:
			z = q; break
	if z == null:
		z = {"by": u, "owner": u.owner, "foe": 1 - u.side}
		st.zones.append(z)
	z.pos = at.pos; z.lat = at.lat; z.r = C("zoneR"); z.t = secs; z.dps = u.dmg * C("zoneDps"); z.poison = poison; z.fxT = 0.0

# a patch of fire a Cinderfox leaves (Ember trail, Last spark). A patch on burning ground of the same base renews it instead of adding one
static func emberAt(st: Dictionary, u: Unit, at, secs: float, r: float) -> void:
	var z = null
	for q in st.zones:
		if q.get("ember", false) and q.owner == u.owner and hyp(q.pos - at.pos, q.lat - at.lat) <= 1.2:
			z = q; break
	if z == null:
		z = {"by": u, "owner": u.owner, "foe": 1 - u.side, "pos": at.pos, "lat": at.lat, "r": 0.0, "t": 0.0, "dps": 0.0, "poison": false, "fxT": 0.0, "ember": true}
		st.zones.append(z)
	z.by = u
	z.r = maxf(z.r, r); z.t = maxf(z.t, secs); z.dps = maxf(z.dps, u.dmg * C("trailDps"))
	ab(st, "embertrail", u, at, secs, {"r": r})

# Trample: an enemy on the ground small enough for the Rimehorn to walk through
static func small(u: Unit, e: Unit) -> bool:
	return not e.flying and e.maxHp < u.maxHp * C("trampleSmall")

static func enemyTowerPos(st: Dictionary, si: int) -> float:
	return st.laneLen if si == 0 else 0.0

static func hyp(x: float, y: float) -> float:
	return sqrt(x * x + y * y)

static func dist(a, b) -> float:
	return hyp(a.pos - b.pos, a.lat - b.lat)

# The n nearest units of side si within r of c. On a tie the earlier unit wins.
# Keeps a short sorted list while scanning, which is quicker than sorting them all.
static func nearestN(st: Dictionary, si: int, c, r: float, n: int, skip) -> Array:
	var out: Array = []
	if n <= 0:
		return out
	var ds: Array[float] = []
	var cp: float = c.pos
	var cl: float = c.lat
	var strip := stripAt(st, cl)
	for e in st.bySide[si]:
		if e.dead or e == skip or e.strip != strip:
			continue
		var d := hyp(e.pos - cp, e.lat - cl)
		if d <= r:
			var k := out.size()
			if k == n and d >= ds[n - 1]:
				continue
			while k > 0 and ds[k - 1] > d:
				k -= 1
			ds.insert(k, d)
			out.insert(k, e)
			if out.size() > n:
				ds.resize(n)
				out.resize(n)
	return out

# units added during the loop are visited too
static func near(st: Dictionary, si: int, c, r: float, fn: Callable) -> void:
	var list: Array = st.bySide[si]
	var strip := stripAt(st, c.lat)
	var i = 0
	while i < list.size():
		var e: Unit = list[i]
		i += 1
		if not e.dead and e.strip == strip and hyp(e.pos - c.pos, e.lat - c.lat) <= r:
			fn.call(e)

# over: how much of d went past what the target had left
static func credit(as_: SideState, u: Unit, d: float, over := 0.0) -> void:
	var b := countOf(as_, u)
	b.dmgDone += d
	b.over += over
	if u.lord or not u.src: u.dmgDone += d
	if u.sup == null or not u.sup.size():
		return
	var raw = 0.0
	for x in u.sup:
		raw += x[1]
	var B = supportTotal(u.sup)
	if not (raw > 0):
		return
	for x in u.sup:
		var a = byUid(as_, x[0])
		if a != null:
			var part: float = (B / (1 + B)) * (x[1] / raw)
			a.supDone += d * part
			a.over += over * part

# ---------- elements ----------
# Elements beat each other in a ring (Evan, 2026-12-22: "Elements should have a rock paper scissors effect but only maybe plus or
# minus 20 percent"; the ring is GD.ELEMENT_RING): what damage of element a is multiplied by when it hits a unit of element b.
# null or "" is no element. Aether stands outside the ring.
static func matchup(a, b) -> float:
	if a == null or b == null: return 1.0
	if a == GD.AETHER: return C("aetherDmg") if GD.ELEMENTS.has(b) else 1.0   # strong against all six, and none of them against it
	if GD.BEATS.get(a) == b: return 1 + C("elementEdge")
	if GD.BEATS.get(b) == a: return 1 - C("elementEdge")
	return 1.0

# a unit's element in the ring. The last boss himself has none: his se is only his look
static func elementOf(u: Unit):
	return null if u.lord else u.se

# how units of an element do against an army (a tally): (what their damage is multiplied by, how much longer they last), on average
static func elementFit(el, t) -> Vector2:
	var f := Vector2.ONE
	if t == null or not (t.n > 0): return f
	for e in t.el:
		var w: float = t.el[e] / t.n
		f.x += w * (matchup(el, e) - 1)
		f.y += w * (1 / matchup(e, el) - 1)
	return f

# fl: {direct: a blow that can be dodged, wildfire: Fire's splash, el: the damage's element when it isn't att's ("" for none:
# damage that is a share of a blow the ring already counted for), count: the Building credited where there is no att}
static func dealDamage(st: Dictionary, att, tgt: Unit, amount: float, dtype, fl: Dictionary) -> float:
	if tgt.dead or tgt.invT > 0 or tgt.dugT > 0 or amount <= 0:
		return 0.0
	var ts: SideState = st.sides[tgt.owner]
	if fl.get("direct", false) and has(ts, "Shadow", tgt) and st.rng.next() < bonusC(ts, "Shadow", "evasion"):
		dodged(ts, tgt)
		return 0.0
	var phys: bool = dtype == "Piercing" or dtype == "Slashing"
	var T: Dictionary = tgt.traits
	if fl.get("direct", false) and truthy(T.get("phase")) and phys and st.rng.next() < float(T.phase):
		dodged(ts, tgt)
		return 0.0
	if tgt.trBlink and tgt.blinkCd <= 0 and not fl.get("tick", false) and Abilities.blink(st, tgt, att):
		dodged(ts, tgt)
		return 0.0
	var m: float = float(GD.TYPE_TABLE[dtype][tgt.at]) if truthy(dtype) else 1.0
	if not st.has("evenRing"): m *= matchup(fl.el if fl.has("el") else (elementOf(att) if att != null else null), elementOf(tgt))
	if tgt.vulnT > 0: m *= 1.25
	if tgt.frozenT > 0: m *= 2
	if has(ts, "Humans", tgt): m *= bonusC(ts, "Humans", "discipline")
	if truthy(T.get("bark")) and phys: m *= 1 - float(T.bark)
	if truthy(T.get("stoneForm")): m *= 1 - float(T.stoneForm)
	if tgt.consT > 0:
		m *= 1 - tgt.consP
	if tgt.lord: m *= 1 + overtimePush(st.round)   # his life is the tower's, so overtime counts
	if att != null:
		if (tgt.slowT > 0 or tgt.stunT > 0 or tgt.frozenT > 0 or tgt.burnT > 0) and not fl.get("tick", false) and st.sides[att.owner].rules.has("vulture"): m *= 1 + C("vulture")   # each enemy hit for itself
		if att.weakT > 0: m *= 0.75
		m *= terror(st, att)
		if truthy(T.get("shieldWall")) and (att.kind == "ranged" or att.kind == "caster"): m *= 1 - float(T.shieldWall)
	var dmg = amount * m
	var total = dmg
	if tgt.shield > 0:
		var a = minf(tgt.shield, dmg)
		tgt.shield -= a
		dmg -= a
	tgt.hp -= dmg
	if not fl.get("tick", false): tgt.hit = 0.15   # burning and bleeding take a little every step: they don't strike
	var key: String = dtype if truthy(dtype) else "Other"
	ts.taken[key] += total
	var over := maxf(0.0, -tgt.hp)
	var hurt := countOf(ts, tgt)
	hurt.taken += total - over
	if att != null:
		var by := countOf(st.sides[att.owner], att)
		var as_: SideState = st.sides[att.owner]
		as_.dealt[key] += total
		as_.raw += amount
		if truthy(dtype) and float(GD.TYPE_TABLE[dtype][tgt.at]) < 1: as_.resisted[dtype] = as_.resisted.get(dtype, 0.0) + amount
		credit(as_, att, total, over)
	elif fl.has("count"):
		fl.count.dmgDone += total
		fl.count.over += over
	if tgt.trCornered and tgt.hp > 0 and tgt.hp < tgt.maxHp * 0.5: DragonTide.cornered(st, tgt)
	if tgt.hp <= 0:
		if truthy(T.get("undying")) and tgt.angryRound != st.round:   # Too angry to die
			tgt.angryRound = st.round
			tgt.hp = 1
			tgt.invT = float(T.undying)
			ab(st, "undying", tgt, tgt, tgt.invT)
		elif has(ts, "Light", tgt) and not tgt.divine:
			tgt.divine = true
			tgt.hp = 1
			tgt.invT = bonusC(ts, "Light", "divineTime")
			st.fx.append({"k": "burst", "pos": tgt.pos, "lat": tgt.lat, "t": 0.4, "c": "#F2E3A0"})
			if ts.lv("Light") >= 6 and st.depth < 5:
				st.depth += 1
				near(st, tgt.side, tgt, 6, func(a):
					var had: float = a.hp
					a.hp = minf(a.maxHp, a.hp + C("radiant"))
					countOf(ts, tgt).healed += a.hp - had)
				near(st, 1 - tgt.side, tgt, 6, func(e): dealDamage(st, tgt, e, C("radiant"), "Magic", {}))
				ts.did("Light", 1)
				st.depth -= 1
		else:
			kill(st, tgt, att, fl)
	return total

static func dodged(ts: SideState, u: Unit) -> void:
	if ts.lv("Shadow") >= 6: u.ambush = true
	if truthy(u.traits.get("riposte")): u.riposte = true
	u.hit = -0.25

# what an attacker's damage is multiplied by while enemies with Terror are near it; the strongest Terror counts
static func terror(st: Dictionary, att: Unit) -> float:
	if not st.terrorTeam[1 - att.side]:
		return 1.0   # no side on the other team has Demons (2): nothing can frighten
	var m := 1.0
	for e in st.bySide[1 - att.side]:
		if e.dead or e.strip != att.strip:
			continue
		var side: SideState = st.sides[e.owner]
		if has(side, "Demons", e) and dist(e, att) <= C("terrorRange"):
			if side.lv("Demons") >= 4:
				return C("terror4")
			m = C("terror")
	return m

# Frozen last stand, Winter's end: the enemies round one that falls freeze
static func freezeAround(st: Dictionary, u: Unit) -> void:
	if not truthy(u.traits.get("deathFreeze")): return
	for e in nearestN(st, 1 - u.side, u, 3, int(C("splashCap")), null): freeze(e, float(u.traits.deathFreeze))

static func kill(st: Dictionary, tgt: Unit, att, fl) -> void:
	if tgt.dead:
		return
	var ts: SideState = st.sides[tgt.owner]
	if truthy(tgt.traits.get("phoenix")) and not tgt.summon:
		var pb = byUid(ts, tgt.src) if tgt.src else null
		if pb != null and pb.phoenixRound != st.round:
			pb.phoenixRound = st.round
			tgt.hp = tgt.maxHp
			tgt.invT = 0.3
			st.fx.append({"k": "burst", "pos": tgt.pos, "lat": tgt.lat, "t": 0.4, "c": "#8FD3F5" if tgt.traits.get("deathFreeze") else "#F28A3C"})
			freezeAround(st, tgt)
			return
	if HeroAbilities.upAgain(st, tgt): return
	tgt.dead = true
	if tgt.bounty:
		for s in st.sides:
			if s.team != ts.team and cmdV(s, "tame") and (not _partners(st, s, fl) if att == null else att.owner == s.idx):
				var b = byUid(ts, tgt.src)
				if b != null: tgt.kin = {"def": madeAs(ts, b), "level": tgt.level if tgt.level else b.level, "path": b.path}
				s.catches.append(tgt)
		payKill(st, tgt, att == null and fl != null and fl.has("count") and is_same(fl.count, st.sides[1 - tgt.side].towerCount))
	if not tgt.piece:
		ts.deathsRound += 1
		ts.deathsAll += 1
	var toll := (0.0 if tgt.piece or tgt.giant else cmdV(ts, "toll")) + num(tgt.traits.get("coins"))   # Ysolt: every one of hers that dies, whatever it was but for the Sleeping Giant, and Burial coins
	if toll:
		ts.gold += toll
		ts.tollRound += toll
		st.golds.append({"n": int(toll), "team": ts.team, "own": ts.idx, "pos": tgt.pos, "lat": tgt.lat, "air": tgt.flying})
	for s in st.sides:
		if s.lv("Undead") >= 6:
			s.colossus += 1
			if s.colossus >= int(C("colossusDeaths")):
				s.colossus -= int(C("colossusDeaths"))
				var c = summon(st, s.idx, "colossus", 3.0 if s.team == 0 else st.laneLen - 3, null)
				if c != null:
					c.sf = "Undead"
					s.did("Undead", 1)
	if att == null and fl != null and fl.has("count"): fl.count.kills += 1
	if att != null and att.dead:
		# a shot that outlived its shooter, its blast as it died (Volatile), or what it sent back with its last breath (Thorns): the building still gets the kill
		countOf(st.sides[att.owner], att).kills += 1
	if att != null and not att.dead:
		var as_: SideState = st.sides[att.owner]
		att.kills += 1
		var b = byUid(as_, att.src) if att.src else null
		countOf(as_, att).kills += 1
		var T: Dictionary = att.traits
		if truthy(T.get("growOnKill")):
			att.growth = minf(1.5, att.growth + 0.15)
			if truthy(T.get("frenzy")):   # Blood frenzy: every other Grunt this player has gains too, wherever it stands and whichever building sent it
				for a in st.bySide[att.side]:
					if a != att and not a.dead and a.owner == att.owner and truthy(a.traits.get("growOnKill")): a.growth = minf(1.5, a.growth + float(T.frenzy))
		if att.trHeroic: HeroAbilities.killed(st, att, b)
		if truthy(T.get("harvest")) and b != null:
			b.harvest += 1
			ab(st, "harvest", att, tgt, 0.6)
		if truthy(T.get("trophies")):
			as_.trophies += 1
		if truthy(T.get("plunder")) and tgt.bounty:   # Coinwyrm: like the bounty, only for units a building was paid for
			as_.gold += float(T.plunder)
			as_.bounty += float(T.plunder)
			as_.bountyRound += float(T.plunder)
			st.golds.append({"n": int(T.plunder), "team": as_.team, "own": as_.idx, "pos": tgt.pos, "lat": tgt.lat, "air": tgt.flying})
		if truthy(T.get("warCry")):
			near(st, att.side, att, C("pathR"), func(a): if a.name == att.name: healBy(st, att, a, a.maxHp * float(T.warCry)))
		if truthy(T.get("summonOnKill")):
			var sk = summon(st, att.owner, "skeleton", tgt.pos, att, tgt.lat)
			if sk != null:
				ab(st, "grave", att, tgt, 0.9, {"up": sk.id})
			if sk != null and truthy(T.get("shrapnel")):
				var nt: Dictionary = sk.traits.duplicate()
				nt.deathBurst = {"r": 3, "dmg": T.shrapnel}
				setTraits(sk, nt)
		if fl != null and fl.get("wildfire", false) and as_.lv("Fire") >= 6 and st.depth < 6:
			st.depth += 1
			st.fx.append({"k": "burst", "pos": tgt.pos, "lat": tgt.lat, "t": 0.35, "c": "#F28A3C"})
			for e in nearestN(st, tgt.side, tgt, 3, int(C("splashCap")), tgt):
				var left: float = e.hp + e.shield
				as_.did("Fire", minf(left, dealDamage(st, att, e, C("conflagPct") * tgt.maxHp, "Magic", {"wildfire": true})))
			st.depth -= 1
	var TT: Dictionary = tgt.traits
	if truthy(TT.get("volatile")) and st.depth < 6:
		st.depth += 1
		st.fx.append({"k": "burst", "pos": tgt.pos, "lat": tgt.lat, "t": 0.35, "c": "#F28A3C"})
		ab(st, "cinder", tgt, tgt, 0.5, {"r": TT.volatile.r})
		for e in nearestN(st, 1 - tgt.side, tgt, float(TT.volatile.r), int(C("splashCap")), null):
			dealDamage(st, tgt, e, float(TT.volatile.dmg), "Magic", {})
		st.depth -= 1
	if truthy(TT.get("deathBurst")) and st.depth < 6:
		st.depth += 1
		st.fx.append({"k": "burst", "pos": tgt.pos, "lat": tgt.lat, "t": 0.35, "c": "#F28A3C"})
		ab(st, "cinder", tgt, tgt, 0.5, {"r": TT.deathBurst.r})
		for e in nearestN(st, 1 - tgt.side, tgt, float(TT.deathBurst.r), int(C("splashCap")), null):
			dealDamage(st, tgt, e, float(TT.deathBurst.dmg), "Magic", {})
			if truthy(TT.get("ashCloud")):
				HeroAbilities.blind(e, float(TT.ashCloud))
		st.depth -= 1
	# Wildfire: an enemy that dies burning from a Flame Adept bursts, which can set off the next one
	if tgt.burnT > 0 and tgt.burnBy != null and truthy(tgt.burnBy.traits.get("wildfire")) and st.depth < 6:
		var lit: Unit = tgt.burnBy
		st.depth += 1
		ab(st, "blaze", tgt, tgt, 0.6, {"r": C("wildfireR")})
		for e in nearestN(st, tgt.side, tgt, C("wildfireR"), int(C("splashCap")), tgt): dealDamage(st, lit, e, lit.dmg * float(lit.traits.wildfire), lit.dt, {})
		st.depth -= 1
	if tgt.burnT > 0 and st.depth < 6: HeroAbilities.combust(st, tgt)
	if truthy(TT.get("lastSpark")): emberAt(st, tgt, tgt, float(TT.lastSpark), C("zoneR"))
	if truthy(TT.get("copy")): copyOf(st, tgt)
	if truthy(TT.get("reassemble")) and not tgt.reborn: reassemble(st, tgt)
	if truthy(TT.get("deathStun")):
		ab(st, "tremor", tgt, tgt, 0.7, {"r": 4.0})
		for e in nearestN(st, 1 - tgt.side, tgt, 4, int(C("splashCap")), null): stun(e, float(TT.deathStun))
	freezeAround(st, tgt)
	if truthy(TT.get("packFury")): DragonTide.packFury(st, tgt)
	if truthy(TT.get("graveChill")):
		for e in nearestN(st, 1 - tgt.side, tgt, 3, int(C("splashCap")), null):
			applySlow(e, float(TT.graveChill), 1 - C("chillSlow"))
	for p in st.pal[tgt.side]:
		if not p.dead and p != tgt and p.strip == tgt.strip and truthy(p.traits.get("avenger")) and dist(p, tgt) <= C("devotionR"):
			p.avengeT = maxf(p.avengeT, float(p.traits.avenger))
	# Bone feast: a Bone Colossus near any unit that dies (either side) draws its bones in and heals
	for c in st.units:
		if c != tgt and not c.dead and c.strip == tgt.strip and truthy(c.traits.get("feast")) and dist(c, tgt) <= C("feastR") and c.hp < c.maxHp:
			healBy(st, c, c, c.maxHp * float(c.traits.feast))
			ab(st, "feast", c, tgt, 0.5, {"b": {"pos": c.pos, "lat": c.lat}})
	for e in st.bySide[1 - tgt.side]:
		if not e.dead and e.strip == tgt.strip and truthy(e.traits.get("soulFeast")) and dist(e, tgt) <= C("pathR"):
			healBy(st, e, e, e.maxHp * float(e.traits.soulFeast))
	if truthy(TT.get("splitting")): split(st, tgt)
	if not tgt.summon:
		var sk = null
		var lamp = ts.uniq.get("q_lantern")
		if truthy(TT.get("summonOnDeath")):
			sk = raise(st, tgt) if lamp == null else comeBack(st, tgt, lamp)
		elif has(ts, "Undead", tgt) and st.rng.next() < bonusC(ts, "Undead", "reanimChance"):
			sk = raise(st, tgt) if lamp == null else comeBack(st, tgt, lamp)
		if sk != null and lamp == null and truthy(TT.get("boneArmy")):
			sk.maxHp *= 1 + float(TT.boneArmy)
			sk.hp = sk.maxHp
			stoneskin(ts, sk)
		# Restless Dead: every unit that falls rises as a skeleton for the other side (a skeleton that falls stays down)
		if st.twists.has("restless"):
			var w = summon(st, tgt.owner ^ 1, "skeleton", tgt.pos, null, tgt.lat)
			if w != null:
				w.maxHp = float(st.twists.restless.hp)
				w.hp = w.maxHp
				w.dmg = float(st.twists.restless.dmg)
				w.star = 1.0
				shine(st.sides[w.owner], w)
				stoneskin(st.sides[w.owner], w)
				ab(st, "rise", w, w, 0.9, {"up": w.id})

# whether a kill without a unit to its name is a partner's: of their Rising Tide or Thunderhead
static func _partners(st: Dictionary, s: SideState, fl) -> bool:
	return fl != null and fl.has("count") and st.sides.any(func(o): return o != s and o.tagCount.values().any(func(c): return is_same(fl.count, c)))

# Reanimation and Undying: a fallen unit gets up as a Skeleton with this share of its health and damage (never less than a plain
# Skeleton's) and its own armor, the same whichever of the two raised it: both together add nothing (Evan, 2026-12-26: "Make them last longer")
static func raise(st: Dictionary, u: Unit):
	var sk = summon(st, u.owner, "skeleton", u.pos, u, u.lat)
	if sk == null: return null
	ab(st, "rise", sk, sk, 0.9, {"up": sk.id})   # so that players see it get up (Evan, 2026-12-26: "I dont see any skeletons being created")
	sk.maxHp = maxf(sk.maxHp, u.maxHp * C("skeletonPct"))
	sk.hp = sk.maxHp
	sk.dmg = maxf(sk.dmg, u.dmg / u.ivl * sk.ivl * C("skeletonPct"))
	sk.at = u.at
	stoneskin(st.sides[u.owner], sk)
	return sk

# Widow's Lantern: a unit that would rise as a Skeleton rises as itself, hurt, once
static func comeBack(st: Dictionary, u: Unit, lamp: Building):
	if st.units.size() > SAFETY_MAX_UNITS: return null
	var tr: Dictionary = u.traits.duplicate()
	tr.cloak = false
	tr.erase("splitting")   # it has split already
	var r = makeUnit(st, u.owner, {"name": u.name, "kind": u.kind, "hp": u.maxHp, "dmg": u.dmg, "ivl": u.ivl, "rng": u.rng, "spd": u.spd, "dt": u.dt, "at": u.at, "rad": u.rad, "traits": tr, "sup": u.sup},
		u.pos, u.src, u.sf, u.se, true, u.lat, u.strip)
	r.shield = 0.0
	r.hp = r.maxHp * (pathVal(lamp) if lamp.path == "A" else C("lanternHp"))
	if lamp.path == "B": r.invT = pathVal(lamp)
	r.star = u.star; r.dragon = u.dragon
	r.champion = u.champion
	r.nth = u.nth
	r.tamed = u.tamed; r.kin = u.kin
	r.hero = u.hero; r.level = u.level   # a hero is one at once, not from the next round on,
	r.vet = u.vet
	# and what it can do once a round stays used up: Rebuild, Rebirth, Too angry to die, Golden scales and Dragon form, which goes on, Kindle
	# and Dread, a snare, the chain, and Kaelith's leap
	r.upRound = u.upRound; r.upN = u.upN
	r.angryRound = u.angryRound; r.guardRound = u.guardRound; r.formRound = u.formRound
	r.sparked = u.sparked; r.snared = u.snared; r.hookOn = u.hookOn
	if tr.has("wings"): r.sneakOn = u.sneakOn; r.behind = u.behind
	if truthy(tr.get("flock")): st.sides[u.owner].flock = r
	ab(st, "relight", r, r, 0.6)
	st.sides[u.owner].did("q_lantern", 1)
	return r

# Splitting: a fallen unit leaves SPLIT_N small copies of itself, each with this share of its health, its damage and what grows with them.
# They don't split again, pay no bounty and count for nothing that Ysolt gains from her dead; else they are units like it
const SPLIT_N := 2
static func copyOf(st: Dictionary, u: Unit) -> void:   # Mirror image: a copy with less health takes its place, and leaves none itself
	if st.units.size() > SAFETY_MAX_UNITS: return
	var tr: Dictionary = u.traits.duplicate()
	for x in ["copy", "splitting", "cloak", "coins", "summonOnDeath"]: tr.erase(x)
	var r = makeUnit(st, u.owner, {"name": u.name, "kind": u.kind, "hp": u.maxHp * float(u.traits.copy), "dmg": u.dmg, "ivl": u.ivl, "rng": u.rng, "spd": u.spd, "dt": u.dt, "at": u.at, "rad": u.rad, "traits": tr, "sup": u.sup},
		u.pos, u.src, u.sf, u.se, true, u.lat, u.strip)
	r.star = u.star; r.dragon = u.dragon
	r.champion = u.champion
	r.nth = u.nth
	r.growth = u.growth
	r.tamed = u.tamed; r.kin = u.kin
	ab(st, "mirror", r, r, 0.6)

static func split(st: Dictionary, u: Unit) -> void:
	if st.units.size() > SAFETY_MAX_UNITS: return
	var part := float(u.traits.splitting)
	var tr: Dictionary = u.traits.duplicate()
	for x in ["splitting", "cloak", "coins", "reassemble", "summonOnDeath", "copy"]: tr.erase(x)
	if truthy(tr.get("shielded")): tr.shielded = float(tr.shielded) * part
	for x in ["volatile", "deathBurst"]:
		if truthy(tr.get(x)): tr[x] = tr[x].merged({"dmg": float(tr[x].dmg) * part}, true)
	var ids := []
	for i in SPLIT_N:
		var r = makeUnit(st, u.owner, {"name": u.name, "kind": u.kind, "hp": u.maxHp * part, "dmg": u.dmg * part, "ivl": u.ivl, "rng": u.rng, "spd": u.spd, "dt": u.dt, "at": u.at, "rad": u.rad * SPLIT_SIZE, "traits": tr, "sup": u.sup},
			u.pos, u.src, u.sf, u.se, true, u.lat + u.rad * (i * 2 - 1) * 0.8, u.strip)
		r.star = u.star; r.dragon = u.dragon
		r.piece = true
		r.champion = u.champion
		r.nth = u.nth
		r.growth = u.growth
		r.tamed = u.tamed; r.kin = u.kin
		ids.append(r.id)
	ab(st, "split", u, u, 0.5, {"ids": ids})
const SPLIT_SIZE := 0.7   # how big a copy is

# Reassemble: a fallen Cobblekin leaves rubble; when a second falls near it in time, one rises between them at full health.
# One that rose this way leaves no rubble.
static func reassemble(st: Dictionary, u: Unit) -> void:
	var best = -1
	var bd = C("rubbleR")
	for i in st.rubble.size():
		var q = st.rubble[i]
		if q.owner == u.owner and stripAt(st, q.lat) == u.strip:
			var d = hyp(q.pos - u.pos, q.lat - u.lat)
			if d <= bd:
				bd = d; best = i
	if best < 0:
		st.rubble.append({"owner": u.owner, "pos": u.pos, "lat": u.lat, "t": C("rubbleTime")})
		return
	var b = st.rubble[best]
	st.rubble.remove_at(best)
	if st.units.size() > SAFETY_MAX_UNITS:
		return
	var k = 1 + num(u.traits.get("bond"))
	var tr: Dictionary = u.traits.duplicate()
	tr.cloak = false
	tr.erase("splitting")   # both have split already
	var r = makeUnit(st, u.owner, {"name": u.name, "kind": u.kind, "hp": u.maxHp * k, "dmg": u.dmg * k, "ivl": u.ivl, "rng": u.rng, "spd": u.spd, "dt": u.dt, "at": u.at, "rad": u.rad, "traits": tr, "sup": u.sup},
		(u.pos + b.pos) / 2, u.src, u.sf, u.se, true, (u.lat + b.lat) / 2, u.strip)
	r.star = u.star; r.dragon = u.dragon
	r.reborn = true
	r.tamed = u.tamed; r.kin = u.kin
	ab(st, "reassemble", r, r, 0.6)
	if truthy(u.traits.get("looseStones")):
		for e in nearestN(st, 1 - u.side, r, 3, int(C("splashCap")), null): stun(e, float(u.traits.looseStones))

static func applyChill(st: Dictionary, att: Unit, tgt: Unit) -> void:
	var ss: SideState = st.sides[att.owner]
	if has(ss, "Frost", att): applySlow(tgt, C("frostTime"), 1 - bonusC(ss, "Frost", "frostSlow"))
	else: applySlow(tgt, C("chillTime"), 1 - C("chillSlow"))
	if st.sides[att.owner].lv("Frost") >= 6 and not tgt.trUnstoppable:   # who can't be slowed or frozen doesn't take ×2 damage as if it were
		tgt.chill += 1
		if tgt.chill >= int(C("shatterStacks")):
			tgt.chill = 0
			tgt.frozenT = maxf(tgt.frozenT, C("shatterTime"))   # it may be frozen for longer already
			ss.did("Frost", 1)

static func setBurn(tgt: Unit, u: Unit, secs: float, dps: float) -> void:
	if not (tgt.burnT > 0) or dps >= tgt.burnDps:
		tgt.burnDps = dps
		tgt.burnBy = u
	tgt.burnT = maxf(tgt.burnT, secs)

# bleeding and poison: every hit's share is dealt whole, so what an earlier one still had to deal is spread over the 3 seconds that begin again
static func setDot(tgt: Unit, u: Unit, dps: float) -> void:
	tgt.dotDps = dps + tgt.dotDps * maxf(0.0, tgt.dotT) / 3
	tgt.dotBy = u
	tgt.dotT = 3

# what one blow of u's at tgt carries, settled as it is struck or shot: {m: what u's damage is multiplied by, lock:
# Lock on's count, ambush, again: it is Ambush's or Double Strike's, for the screen}. What depends on how the target is when it lands is in hitUnit()
static func blow(st: Dictionary, u: Unit, tgt: Unit) -> Dictionary:
	var as_: SideState = st.sides[u.owner]
	var T: Dictionary = u.traits
	var m = 1 + u.growth
	m *= opener(u)
	m *= DragonTide.fury(st, as_, u)
	if truthy(T.get("skybane")) and tgt.kind == "flying": m *= 1 + float(T.skybane)
	if truthy(T.get("brittle")) and (tgt.slowT > 0 or tgt.frozenT > 0): m *= 1 + float(T.brittle)
	var thrown := false
	if truthy(T.get("firstThrow")) and not u.met.has(tgt.id):
		u.met[tgt.id] = true
		m *= float(T.firstThrow)
		thrown = true
		ab(st, "sunthrow", u, u, 0.35, {"b": pt(tgt), "fly": tgt.flying, "air": shotTime(u.kind)})
	# Crushing dive: the first blow on each enemy (on the tower: towerBlow())
	if truthy(T.get("crushDive")) and not u.met.has(tgt.id):
		u.met[tgt.id] = true
		m *= 1 + float(T.crushDive)
		ab(st, "gdive", u, u, 0.5)
	var ambush := u.ambush
	if u.riposte:
		m *= float(T.riposte)
		u.riposte = false
		ab(st, "riposte", u, u, 0.3, {"b": pt(tgt)})
	if truthy(T.get("lance")) and u.atk % int(T.lance.every) == int(T.lance.every) - 1:
		m *= float(T.lance.mult)
		ab(st, "lance", u, u, 0.3, {"b": pt(tgt), "fly": tgt.flying, "air": shotTime(u.kind)})
	if u.flying: m *= lead(as_)
	if ambush:
		m *= C("ambushDmg")
		u.ambush = false
	# Harpoon: every harpoonEvery-th javelin at a flyer deals T.harpoon times the damage
	if truthy(T.get("harpoon")) and tgt.flying:
		u.harpN += 1
		if u.harpN % int(C("harpoonEvery")) == 0:
			m *= float(T.harpoon)
			ab(st, "harpoon", u, u, 0.25, {"b": pt(tgt), "fly": true, "air": shotTime(u.kind)})
	if truthy(T.get("ramp")): m *= 1 + 0.1 * u.ramp
	if truthy(T.get("pounce")) and not u.met.has(tgt.id):
		u.met[tgt.id] = true
		m *= float(T.pounce)
		u.vanishT = maxf(u.vanishT, num(T.get("slip")))
		ab(st, "pounce", u, u, 0.35, {"b": pt(tgt)})
	if truthy(T.get("mob")):
		# Mob: every other Stormcrow on this target
		var mn = 0
		for a in st.bySide[u.side]:
			if a != u and not a.dead and a.tg == tgt and truthy(a.traits.get("mob")): mn += 1
		if mn:
			m *= 1 + float(T.mob) * minf(C("mobCap"), mn)
			ab(st, "mob", u, tgt, 0.25, {"n": mn})
	if truthy(T.get("lock")):
		# Lock on: shots in a row at one enemy
		if u.lockId == tgt.id:
			u.lockN = mini(int(C("lockMax")), u.lockN + 1)
			u.lockRow += 1
		else:
			u.lockId = tgt.id
			u.lockN = int(floorf(u.lockN * float(T.relock))) if truthy(T.get("relock")) else 0
			u.lockRow = 0
		if u.lockN:
			m *= 1 + C("lockStep") * u.lockN
			ab(st, "lockon", u, tgt, 0.25, {"n": u.lockN})
	if u.melt: m *= C("meltDmg")
	if truthy(T.get("liveShell")) and u.shield > 0: m *= 1 + float(T.liveShell)
	var spear: bool = truthy(T.get("spears")) and u.spearOn
	if spear: m *= float(T.spears)
	if truthy(T.get("skyguard")) and tgt.flying: m *= 1 + float(T.skyguard)
	if truthy(T.get("skyScreen")) and tgt.flying: m *= 1 + float(T.skyScreen)
	if u.avengeT > 0: m *= 2
	if u.riteT > 0: m *= 1 + u.riteP
	if truthy(T.get("trophies")): m *= 1 + float(T.trophies) * as_.trophies
	if u.howlT > 0: m *= 1 + u.howlP
	m *= 1 + overtimePush(st.round)
	m *= lastStand(st, as_)
	var out := {"m": m, "lock": u.lockRow, "spear": spear}
	if ambush: out["ambush"] = true
	if thrown: out["first"] = true
	return out

# Lead the flock: what the damage of a side's flyers is multiplied by
static func lead(side: SideState) -> float: return 1.0 if side.flock == null or side.flock.dead else 1 + num(side.flock.traits.get("flock"))

# the hurt allies near it, the most hurt first
static func hurtNear(st: Dictionary, u: Unit) -> Array:
	var hurt = []
	for a in st.bySide[u.side]:
		if not a.dead and a != u and a.strip == u.strip and dist(a, u) <= 12 and a.hp < a.maxHp: hurt.append(a)
	return ssort(hurt, func(a, b):
		var dd: float = a.hp / a.maxHp - b.hp / b.maxHp
		return dd if dd != 0 else float(a.id - b.id))

# a blow lands on tgt; b: what it carries, or nothing for one struck and landing now
static func hitUnit(st: Dictionary, u: Unit, tgt: Unit, b: Dictionary = {}) -> void:
	if u.rng > 4: answer(tgt, u)
	if b.is_empty(): b = blow(st, u, tgt)
	var as_: SideState = st.sides[u.owner]
	var T: Dictionary = u.traits
	var m = b.m
	if truthy(T.get("execute")) and tgt.hp < tgt.maxHp * 0.3:
		m *= 1 + num(T.execute)
		ab(st, "execute", u, tgt, 0.3)
	var melee = u.rng <= 4
	if melee and tgt.markT > 0: m *= 1.3
	var base = u.dmg * m
	var tpos = tgt.pos
	var tside = tgt.side
	var tp = {"pos": tgt.pos, "lat": tgt.lat}
	var left := tgt.hp + tgt.shield
	var done = dealDamage(st, u, tgt, base, u.dt, {"direct": true})
	if done <= 0:
		return
	if b.has("again"): as_.did("Elves", minf(left, done))
	if b.has("ambush"): as_.did("Shadow", minf(left, done) * (1 - 1 / C("ambushDmg")))
	u.nh += 1
	var splashCap = int(C("splashCap"))
	if u.trStruck: DragonTide.struck(st, u, tgt, b, base)
	# Tower song: every so many hits the tower shoots at the same enemy, however far it is. Echoing note: and at more near it
	if truthy(T.get("song")) and u.nh % int(T.song) == 0 and not towerGone(st, u.side):
		ab(st, "song", u, u, 0.7, {"b": pt(tp)})
		if not tgt.dead: loose(st, null, as_.team, tgt, "tower", -1, as_.idx)
		for e in nearestN(st, tside, tp, 8, int(num(T.get("echoNote"))), tgt): loose(st, null, as_.team, e, "tower", -1, as_.idx)
	if b.spear:
		# Set spears landed: knock the target back (flyers stay put), then wait for Bristling line if it has it
		u.spearOn = false
		if truthy(T.get("spearsRe")): u.spearT = float(T.spearsRe)
		if not tgt.dead and not tgt.flying:
			tgt.pos = maxf(0, minf(st.laneLen, tgt.pos + (1 if u.side == 0 else -1) * C("spearsKnock")))
			var px = st.get("posIndex")
			if px != null: px.moved(tgt)
		ab(st, "spears", u, u, 0.35, {"b": pt(tgt)})
	if truthy(T.get("mark")):
		tgt.markT = 3
		if truthy(T.get("markBurn")): setBurn(tgt, u, float(T.markBurn), u.dmg * 0.15)
	if truthy(T.get("shred")): tgt.vulnT = 3
	if truthy(T.get("weaken")):
		tgt.weakT = 3
		if truthy(T.get("spreadRune")):
			for e in nearestN(st, tside, tp, 3, splashCap - 1, tgt): e.weakT = 3
	if truthy(T.get("slow")) or has(as_, "Frost", u): applyChill(st, u, tgt)
	if truthy(T.get("binding")): applySlow(tgt, C("chillTime"), float(T.binding))
	if truthy(T.get("hamstring")): applySlow(tgt, C("chillTime"), float(T.hamstring))
	if truthy(T.get("quake")):
		for e in nearestN(st, tside, tp, C("quakeR"), splashCap, null): applySlow(e, float(T.quake), 1 - C("chillSlow"))
		ab(st, "quake", u, tp, 0.5, {"r": C("quakeR")})
	if truthy(T.get("aftershock")) and u.nh % 3 == 0:
		for e in nearestN(st, tside, tp, C("quakeR"), splashCap, null): stun(e, float(T.aftershock))
	if truthy(T.get("clap4")) and u.nh % int(T.clap4.every) == 0:   # Thunderclap: whoever stands round her
		var c4: Dictionary = T.clap4
		for e in nearestN(st, tside, u, float(c4.r), int(c4.n), null):
			if truthy(c4.dmg):
				dealDamage(st, u, e, base * float(c4.dmg), u.dt, {})
				st.fx.append({"k": "zap", "a": pt(u), "b": pt(e), "t": 0.35, "hero": true})
			if not e.dead: stun(e, float(c4.t))
		ab(st, "clap4", u, u, 0.6, {"r": float(c4.r), "big": truthy(c4.dmg)})
	if truthy(T.get("burn")): setBurn(tgt, u, 3.0 if typeof(T.burn) == TYPE_BOOL else float(T.burn), u.dmg * 0.15)
	var landed: bool = not u.hasHit   # its first hit is the first that lands: a dodge doesn't use up a stun or a freeze
	u.hasHit = true
	if landed and truthy(T.get("charge")):
		stun(tgt, float(T.charge))
		ab(st, "charge", u, u, 0.3, {"b": tp})
		if truthy(T.get("clap")):
			for e in nearestN(st, tside, tp, 2, splashCap - 1, tgt): stun(e, float(T.clap))
	if landed and truthy(T.get("frostbite")):
		freeze(tgt, float(T.frostbite))
		if truthy(T.get("slip")): u.vanishT = maxf(u.vanishT, float(T.slip))   # Icefin
	if truthy(T.get("frozenSolid")) and u.nh % 4 == 0: freeze(tgt, float(T.frozenSolid))
	if landed and truthy(T.get("freezing")): freeze(tgt, float(T.freezing))
	if truthy(T.get("bleed")): setDot(tgt, u, done * float(T.bleed) / 3)
	if truthy(T.get("poison")): setDot(tgt, u, done * float(T.poison) / 3)
	if truthy(T.get("net")) and u.nh % 3 == 0: stun(tgt, float(T.net))
	if truthy(T.get("lifesteal")):
		healBy(st, u, u, done * float(T.lifesteal))
		ab(st, "drain", u, tp, 0.4, {"b": pt(u)})
		if truthy(T.get("sharedBlood")):
			var hurt := hurtNear(st, u)
			if hurt.size():
				healBy(st, u, hurt[0], done * float(T.lifesteal))
				ab(st, "mend", u, u, 0.35, {"b": pt(hurt[0])})
	if truthy(T.get("vampiric")):
		healBy(st, u, u, done * float(T.vampiric))
		ab(st, "drain", u, tp, 0.4, {"b": pt(u)})
	if melee and truthy(tgt.traits.get("thorns")) and not u.dead:
		dealDamage(st, tgt, u, done * float(tgt.traits.thorns), null, {"el": ""})
	if melee and truthy(tgt.traits.get("scales")) and not u.dead:   # Kaelith's Burning scales
		setBurn(u, tgt, 3, tgt.dmg * float(tgt.traits.scales))
		ab(st, "scales", tgt, u, 0.4, {"on": u.id})
	if melee and truthy(tgt.traits.get("bristle")) and tgt.bristleT > 0 and not u.dead:
		dealDamage(st, tgt, u, done * float(tgt.traits.bristle), null, {"el": ""})
	if not melee and truthy(tgt.traits.get("mirror")) and not u.dead:
		dealDamage(st, tgt, u, done * float(tgt.traits.mirror), null, {"el": ""})
	if truthy(T.get("peck")):
		HeroAbilities.blind(tgt, float(T.peck))
	if truthy(T.get("frostRound")) and b.lock % 5 == 4: freeze(tgt, float(T.frostRound))
	if truthy(T.get("shortCircuit")) and u.nh % 4 == 0: stun(tgt, float(T.shortCircuit))
	# the k nearest other living units on the target's side, from where the target stood
	var others = func(k: int) -> Array:
		return nearestN(st, tside, tp, INF, k, tgt)
	if truthy(T.get("splash")): splash(st, u, tside, tp, base, splashCap - 1, tgt)
	if truthy(T.get("spray")):
		var dir = 1 if u.side == 0 else -1
		var c = []
		for e in st.bySide[tside]:
			if not e.dead and e != tgt and e.strip == u.strip and (e.pos - u.pos) * dir >= -0.5 and dist(e, u) <= u.rng + 1 and aimable(e, true):
				c.append([dist(e, u), e])
		for x in ssort(c, func(a, b): return a[0] - b[0]).slice(0, splashCap - 1):
			dealDamage(st, u, x[1], base, u.dt, {})
		ab(st, "spray", u, u, 0.3, {"b": tp, "r": u.rng})
		if truthy(T.get("molten")): zoneAt(st, u, tp, float(T.molten), false)
	if truthy(T.get("shatter")):
		for e in nearestN(st, tside, tp, 3, splashCap - 1, tgt): dealDamage(st, u, e, base * float(T.shatter), u.dt, {})
	if has(as_, "Fire", u):
		for e in nearestN(st, tside, tp, C("wildfireR"), splashCap - 1, tgt): dealDamage(st, u, e, base * bonusC(as_, "Fire", "wildfirePct"), u.dt, {"wildfire": true})
	if truthy(T.get("chain1")) or truthy(T.get("chainN")):
		var n = int(T.chainN) if truthy(T.get("chainN")) else 1
		for o in others.call(mini(n, splashCap - 1)):
			if dist(o, tp) <= 10:
				dealDamage(st, u, o, base * orf(T.get("chainPct"), 0.4), u.dt, {})
				st.fx.append({"k": "zap", "a": tp, "b": {"pos": o.pos, "lat": o.lat}, "t": 0.35 if u.hero else 0.2, "hero": u.hero})
	if truthy(T.get("relay")):
		# Relay: one more jump for every other drone nearby, up to the splash cap
		var rn = 0
		for a in st.bySide[u.side]:
			if a != u and not a.dead and a.strip == u.strip and truthy(a.traits.get("relay")) and dist(a, u) <= C("relayR"): rn += 1
		if rn:
			for o in others.call(mini(rn, splashCap - 1)):
				if dist(o, tp) <= 10:
					dealDamage(st, u, o, base * float(T.relay), u.dt, {})
					st.fx.append({"k": "zap", "a": tp, "b": {"pos": o.pos, "lat": o.lat}, "t": 0.2})
					ab(st, "relay", u, tp, 0.2, {"b": pt(o)})
	if has(as_, "Storm", u) and st.rng.next() < bonusC(as_, "Storm", "chainChance"):
		for o in others.call(2):
			if dist(o, tp) <= 10:
				dealDamage(st, u, o, base * C("chainPct"), u.dt, {})
				st.fx.append({"k": "zap", "a": tp, "b": {"pos": o.pos, "lat": o.lat}, "t": 0.2})
	if truthy(T.get("pierce")):
		var dir = 1 if u.side == 0 else -1
		var c = []
		for e in st.bySide[tside]:
			if not e.dead and e != tgt and e.strip == u.strip and (e.pos - tpos) * dir >= 0 and dist(e, tp) <= 6:
				c.append([dist(e, tp), e])
		for x in ssort(c, func(a, b): return a[0] - b[0]).slice(0, mini(int(orf(T.get("pierceN"), 1.0)), splashCap - 1)):
			ab(st, "pierce", u, tp, 0.2, {"b": pt(x[1])})
			if T.has("coldBreath"): applySlow(x[1], C("chillTime"), float(T.coldBreath))
			dealDamage(st, u, x[1], base * orf(T.get("piercePct"), 0.6), u.dt, {})

# a blow or shot with splash strikes the ground at tp: the enemies nearest to it, and what it leaves burning or poisoned there
static func splash(st: Dictionary, u: Unit, tside: int, tp: Dictionary, base: float, n: int, skip) -> void:
	var T: Dictionary = u.traits
	for e in nearestN(st, tside, tp, float(T.splash.r), n, skip):
		dealDamage(st, u, e, base * float(T.splash.pct), u.dt, {})
	if truthy(T.get("pitch")) or truthy(T.get("plague")):
		zoneAt(st, u, tp, float(T.pitch) if truthy(T.get("pitch")) else float(T.plague), not truthy(T.get("pitch")))

# what Dive bomb and Backstab make of its first attack, on a unit, the tower or the sleeping giant: any of them uses it up
static func opener(u: Unit) -> float:
	return (1 + num(u.traits.get("diveBomb"))) * (1 + num(u.traits.get("backstab"))) if u.first else 1.0

# one blow of u's at the enemy tower, settled as it is struck or shot: {d: its damage, breach: a Breach shot}
static func towerBlow(st: Dictionary, u: Unit) -> Dictionary:
	var T: Dictionary = u.traits
	var at := {"pos": enemyTowerPos(st, u.side), "lat": u.lat * 0.4}
	var out := {"d": u.dmg * (1 + u.growth) * (C("structSiege") if u.dt == "Siege" else C("structOther")), "breach": false}
	# Breach shot: every breachEvery-th shell at the tower deals T.breach times the damage
	if truthy(T.get("breach")):
		u.breachN += 1
		if u.breachN % int(C("breachEvery")) == 0:
			out.d *= float(T.breach)
			out.breach = true
			ab(st, "breach", u, u, 0.45, {"b": at, "air": shotTime(u.kind)})
	if truthy(T.get("breaker")): out.d *= 1 + float(T.breaker)
	if truthy(T.get("crushDive")) and not u.towerHit:
		out.d *= 1 + float(T.crushDive)
		ab(st, "gdive", u, u, 0.5)
	u.towerHit = true
	out.d *= opener(u)
	out.d *= DragonTide.fury(st, st.sides[u.owner], u)
	if truthy(T.get("ramp")): out.d *= 1 + 0.1 * u.ramp
	if u.flying: out.d *= lead(st.sides[u.owner])
	if truthy(T.get("lance")) and u.atk % int(T.lance.every) == int(T.lance.every) - 1: out.d *= float(T.lance.mult)
	if u.weakT > 0: out.d *= 0.75
	if u.melt: out.d *= C("meltDmg")
	if truthy(T.get("liveShell")) and u.shield > 0: out.d *= 1 + float(T.liveShell)
	if truthy(T.get("trophies")): out.d *= 1 + float(T.trophies) * st.sides[u.owner].trophies
	out.d *= 1 + overtimePush(st.round)
	out.d *= lastStand(st, st.sides[u.owner])
	return out

static func hitTower(st: Dictionary, u: Unit, d: float) -> void:
	var as_: SideState = st.sides[u.owner]
	var es: SideState = st.sides[1 - u.side]
	var over := clampf(d - es.towerHp, 0.0, d)
	es.towerHp -= d
	u.hasHit = true
	as_.towerDmgTotal += d
	as_.dealt[u.dt] += d
	es.taken[u.dt] += d
	countOf(as_, u).gate += d - over
	credit(as_, u, d, over)

# ---------- the Sleeping Giant ----------
# An elite's battle (Evan, 2026-12-30, from four ideas for new battle mechanics: "it blocks the middle, then joins whoever does more damage to
# it"). A twist of the battle like Split Lane: opts.twists has "giant", its numbers are v in RUN.TWISTS. st.giant is
#   {pos, hp, max, dealt: [each team's damage to him], asleep, side: the team he joined (-1: none yet), round he woke in, unit: him, once awake,
#   joined: [team, round] for each time he got up}
# Asleep he lies across the whole lane. Nobody walks past, and whoever has nobody to fight strikes him in place of the enemy tower (Unit.wall).
# He is no unit then: nothing but plain damage does anything to him. When his health is gone he gets up as a unit of the team that took
# more of it (a tie is yours) and fights like any other, units and the tower, till he falls. Nobody earns gold for him.
# Once that round is over he sleeps in the middle again (sleepGiant), so the side that lost him can win him yet.
static func giantK(st: Dictionary) -> float:   # as strong as the enemy's units are at this stop, whomever he joins
	return st.sides[1].edge

# where a unit has to stop for him, or -1: he is up, or it stands behind him already
static func walled(st: Dictionary, u: Unit) -> float:
	var g: Dictionary = st.giant
	var half := float(st.twists.giant.half)
	if not g.asleep or (not u.flying and (u.pos > g.pos if u.side == 0 else u.pos < g.pos)): return -1.0
	return g.pos - half if u.side == 0 else g.pos + half

# keeps a unit on its own side of him. One that a step of its own took past him (a Nightblade behind who struck it) goes on from there
static func _bar(st: Dictionary, u: Unit, pos: float) -> float:
	if u.flying: return pos
	if pos > st.giant.pos if u.side == 0 else pos < st.giant.pos:
		u.wall = -1.0
		return pos
	return minf(pos, u.wall) if u.side == 0 else maxf(pos, u.wall)

# what a unit with nobody to fight strikes: the giant asleep before it, or the enemy tower
static func frontOf(st: Dictionary, u: Unit) -> float:
	return st.giant.pos if u.wall >= 0 else enemyTowerPos(st, u.side)

# one blow at him, settled as it is struck or shot, like towerBlow
static func giantBlow(st: Dictionary, u: Unit) -> Dictionary:
	var T: Dictionary = u.traits
	var d: float = u.dmg * (1 + u.growth) * float(GD.TYPE_TABLE[u.dt][GD.SUMMONS.giant.at]) * opener(u) * DragonTide.fury(st, st.sides[u.owner], u)
	if truthy(T.get("crushDive")) and not u.met.has(0): d *= 1 + float(T.crushDive)   # the first hit on each target; 0 is no unit's id
	u.met[0] = true
	if truthy(T.get("ramp")): d *= 1 + 0.1 * u.ramp
	if u.flying: d *= lead(st.sides[u.owner])
	if truthy(T.get("lance")) and u.atk % int(T.lance.every) == int(T.lance.every) - 1: d *= float(T.lance.mult)
	if u.weakT > 0: d *= 0.75
	if u.melt: d *= C("meltDmg")
	if truthy(T.get("liveShell")) and u.shield > 0: d *= 1 + float(T.liveShell)
	if truthy(T.get("trophies")): d *= 1 + float(T.trophies) * st.sides[u.owner].trophies
	return {"d": d * (1 + overtimePush(st.round)) * lastStand(st, st.sides[u.owner])}

static func hitGiant(st: Dictionary, u: Unit, d: float) -> void:
	var g: Dictionary = st.giant
	if not g.asleep or g.hp <= 0: return   # a shot that came too late
	var over := clampf(d - g.hp, 0.0, d)
	g.hp -= d
	g.dealt[u.side] += d - over
	u.hasHit = true
	st.sides[u.owner].dealt[u.dt] += d
	credit(st.sides[u.owner], u, d, over)

# he fell: once that round is over he lies asleep in the middle again, whole, to be won by whoever takes more of him this time
static func sleepGiant(st: Dictionary) -> void:
	var g: Dictionary = st.giant
	g.asleep = true
	g.hp = g.max
	g.dealt = [0.0, 0.0]
	g.side = -1
	g.unit = null
	for u in st.units:
		if not u.dead: u.wall = walled(st, u)

static func wakeGiant(st: Dictionary) -> void:
	var g: Dictionary = st.giant
	var v: Dictionary = st.twists.giant
	g.asleep = false
	g.hp = 0.0
	g.side = 0 if g.dealt[0] >= g.dealt[1] else 1
	g.round = st.round
	g.joined.append([g.side, st.round])
	for u in st.units:
		u.wall = -1.0
		u.tt = 0.0
	var spec: Dictionary = GD.SUMMONS.giant.duplicate()
	spec.hp = jround(spec.hp * giantK(st) * st.players)
	spec.dmg *= giantK(st) * (1 + float(v.team) * (st.players - 1))
	var u := makeUnit(st, g.side, spec, g.pos, 0, null, null, true, 0.0)
	u.giant = true
	u.shield = 0.0
	u.trSlow = true
	u.riseT = float(v.rise)
	u.invT = u.riseT
	g.unit = u
	ab(st, "wake", u, u, 0.9, {"n": 5})   # the ground bursts, as round the Cradle's Titans

# ---------- shots ----------
# A shot does nothing until it strikes (Evan, 2026-12-23: "it should happen only when the projectile actually strikes the target"):
# not its damage, nor what comes with it. It is in the air for CFG.shotTime and follows its target. If the target falls first, the
# shot comes down where it fell and hurts nobody, but one with splash still strikes who stands there. A shot flies on when its shooter
# falls. Those still in the air as the round's time runs out strike then (tick()). Blows from up close (range 4 or less), a
# Firebrand's breath, lightning and the abilities without a shot act at once, as before.
static func shotTime(kind: String) -> float:
	return float(GD.CFG.shotTime.get(kind, GD.CFG.shotTime.ranged))

# by: the Unit that shoots, or null for side owner's tower; tgt: a Unit, or null for the enemy tower
static func loose(st: Dictionary, by, owner: int, tgt, kind: String, gun := -1, whose := -1) -> Shot:
	var s := Shot.new()
	s.by = by; s.owner = owner; s.tgt = tgt; s.gun = gun; s.whose = whose if whose >= 0 else owner
	s.dur = shotTime(kind)
	s.t = s.dur
	st.shots.append(s)
	var b: Dictionary = pt(tgt) if tgt != null else {"pos": frontOf(st, by), "lat": by.lat * (0.8 if by.wall >= 0 else 0.4)}
	s.giant = tgt == null and by.wall >= 0
	if by != null: st.fx.append({"k": "shot", "id": by.id, "a": pt(by), "b": b, "s": by.side, "t": 0.12, "fly": by.flying, "shot": s})
	else: st.fx.append({"k": "tshot", "s": owner, "b": b, "t": 0.15, "fly": tgt.flying, "shot": s, "el": st.sides[s.whose].towerEl})
	return s

# the shots in the air fly on; those that arrive strike, in the order they were shot. all: every one of them arrives now
static func flyShots(st: Dictionary, dt: float, all := false) -> void:
	var up := []
	for s: Shot in st.shots:
		s.t -= dt
		if all or s.t <= 1e-6:
			s.t = 0.0
			s.landed = true
			land(st, s)
		else: up.append(s)
	st.shots = up

static func land(st: Dictionary, s: Shot) -> void:
	var u := s.by
	var tgt := s.tgt
	s.at = Vector2(tgt.pos, tgt.lat) if tgt != null else Vector2(st.giant.pos, u.lat * 0.8) if s.giant else Vector2(enemyTowerPos(st, u.side), u.lat * 0.4)
	if u == null:
		var side: SideState = st.sides[s.owner]
		if not tgt.dead: side.dealt.Other += towerShot(st, st.sides[s.whose], tgt)
		return
	if s.giant:
		for b in s.blows: hitGiant(st, u, b.d)
	elif tgt == null:
		for i in s.blows.size(): hitTower(st, u, s.blows[i].d)
	elif s.dmg > 0:
		dealDamage(st, u, tgt, s.dmg, u.dt, {})
		if s.stun and not tgt.dead: stun(tgt, s.stun)
	elif not tgt.dead:
		for b in s.blows:
			if not tgt.dead: hitUnit(st, u, tgt, b)
	elif s.blows.size() and truthy(u.traits.get("splash")):
		splash(st, u, tgt.side, pt(tgt), u.dmg * s.blows[0].m, int(C("splashCap")), null)
	if s.goblin:
		var at: Dictionary = pt(tgt) if tgt != null else {"pos": s.at.x, "lat": s.at.y}
		fling(st, u, at)

static func fling(st: Dictionary, u: Unit, at: Dictionary) -> void:
	var g = summon(st, u.owner, "gobling", at.pos + (-1 if u.side == 0 else 1), u, at.lat)
	if g == null: return
	ab(st, "fling", u, g, 0.5)

# tgt is a Unit, or null for the enemy tower
static func attack(st: Dictionary, u: Unit, tgt) -> void:
	var as_: SideState = st.sides[u.owner]
	var hits = 2 if (as_.lv("Elves") >= 6 and (u.atk + 1) % int(C("doubleEvery")) == 0 and not u.lord) else 1
	var tower: bool = tgt == null
	var giant: bool = tower and u.wall >= 0   # who sleeps before it
	if tower and not giant and not u.flying: st.sides[u.side].siegeT[u.strip] = st.time + C("siegeTime")
	var T: Dictionary = u.traits
	u.struck = Vector3(st.giant.pos, u.lat * 0.8, 3) if giant else Vector3(enemyTowerPos(st, u.side), u.lat, 2) if tower else Vector3(tgt.pos, tgt.lat, 1 if tgt.flying else 0)
	var shot: Shot = loose(st, u, u.owner, tgt, u.kind) if u.rng > 4 and (tower or not truthy(T.get("spray"))) else null
	for i in hits:
		if u.blindT > 0 and st.rng.next() < u.blindP:
			continue
		if tower:
			var b := giantBlow(st, u) if giant else towerBlow(st, u)
			if shot != null: shot.blows.append(b)
			elif giant: hitGiant(st, u, b.d)
			else: hitTower(st, u, b.d)
		elif not tgt.dead:
			# Snipe: a back-line marksman shooting a ranged unit, caster or siege
			if truthy(T.get("backline")) and u.kind == "ranged" and tgt.kind != "melee" and not tgt.flying:
				ab(st, "snipe", u, u, 0.25, {"b": pt(tgt)})
			var b := blow(st, u, tgt)
			if i > 0: b["again"] = true   # Double Strike's
			if shot != null: shot.blows.append(b)
			else: hitUnit(st, u, tgt, b)
	if truthy(T.get("heal")):
		var hurt := hurtNear(st, u)
		var lim = 3 if truthy(T.get("massMend")) else 1
		for i in mini(lim, hurt.size()):
			var a: Unit = hurt[i]
			healBy(st, u, a, u.dmg * 0.8 * (float(T.massMend) if i else 1.0))
			ab(st, "mend", u, u, 0.35, {"b": pt(a)})
			if truthy(T.get("darkRite")):
				a.riteT = 2
				a.riteP = float(T.darkRite)
	if shot != null and truthy(T.get("launch")) and (u.atk % 2 == 1 or truthy(T.get("launchAll"))): shot.goblin = true
	u.first = false
	u.cloaked = false
	u.atk += 1
	u.ramp += 1

# A shot from range tells a unit who shot it, for foeTime seconds: with nothing in reach that can hurt it, it goes for the shooter, however
# far off it stands (pickTarget). Of several shooters, the nearest. Someone it can't aim at (a flyer, for most units on foot) it lets be.
static func answer(u: Unit, by: Unit) -> void:
	if by.rng <= 4 or by.dead or not aimable(by, canHitAir(u)): return
	if by != u.foeBy and foeOf(u) != null and dist(u.foeBy, u) <= dist(by, u): return
	u.foeBy = by
	u.foeT = C("foeTime")

# the shooter it remembers, if it can still go for it
static func foeOf(u: Unit) -> Unit:
	return u.foeBy if u.foeT > 0 and not u.foeBy.dead and aimable(u.foeBy, canHitAir(u)) and not (u.over(u.foeBy) and dist(u.foeBy, u) > u.rng) else null

static func pickTarget(st: Dictionary, u: Unit, met: bool):
	u.wait = null
	if u.trPasses:
		return null
	# Challenge: a taunted unit goes for the Knight that challenged it while it lives and can be aimed at
	if u.tauntT > 0 and u.tauntBy != null and not u.tauntBy.dead and aimable(u.tauntBy, canHitAir(u)) and not (u.over(u.tauntBy) and dist(u.tauntBy, u) > u.rng):
		return u.tauntBy
	var backline: bool = u.trBackline
	var rideThrough: bool = u.trRideThrough
	var skyScreen: bool = u.trSkyScreen
	var past: bool = u.dug or u.behind   # a Burrowback or a Nightblade behind the enemy front line
	var backPref = backline or (rideThrough and not u.first) or past
	var air = canHitAir(u)
	var ext = 10.0 if (backline and u.flying and (met or u.dived)) or (met and ((rideThrough and not u.first) or past)) else 0.0
	var acq: float = maxf(u.rng + ext, u.sight)
	var px = st.get("posIndex")
	var foe := foeOf(u) if u.foeT > 0 else null
	if px != null and not px.inReach(u.side, u.pos, acq):
		return foe   # no enemy anywhere near, but someone may be shooting from further off
	var urng: float = u.rng
	var reach: float = u.rng + ext
	var upos: float = u.pos
	var ulat: float = u.lat
	var strip: int = u.strip
	var best = null; var bd := 1e9
	var guard = null; var gd := 1e9
	var lure = null; var ld := 1e9
	var side_step: float = px.sideStep if px != null else C("sideStep")
	var picky: bool = u.flying or u.cloaked   # it may be safe from some of them: it doesn't turn round for those (letsGo)
	var barred: bool = u.wall >= 0 and not u.flying   # the giant sleeps in its way: those behind him only from where it stands (Unit.over)
	var ranged: bool = urng > 4   # Lure: whoever attacks from range shoots it first
	var back = null; var kd := 1e9
	var seek = null; var sd := 1e9
	var hid = null; var hd := 1e9   # the one it would go for if it could be aimed at: out of sight after a Shadowstep or a Pounce, or in a tunnel (see Unit.wait)
	var fly = null; var fd := 1e9
	# the enemies to look at: all of them in st.units order, or in a big fight only those the position index says may be
	# in reach (in another order, so a tie on distance goes to the unit earlier in st.units, as the full scan gives)
	var foes: Array = px.near(st.bySide, 1 - u.side, upos, acq) if px != null and px.active else st.bySide[1 - u.side]
	# the hottest loop in the sim: cheapest test first, aimable() and dist() written out.
	# (The loop variable is left untyped on purpose: a typed one is checked on every step, which costs more here.)
	for e in foes:
		if e.dead:
			continue
		var dx: float = e.pos - upos
		if absf(dx) > acq or e.strip != strip:
			continue
		if e.cloaked or (e.flying and not air):
			continue
		var dy: float = e.lat - ulat
		var d: float = sqrt(dx * dx + dy * dy)
		if d > acq and absf(dx) > u.sight:   # it sees across the whole lane: nobody walks past an enemy
			continue
		if barred and d > urng and u.over(e):
			continue
		var c: float = absf(dx) + side_step * absf(dy)   # front first: one level with it at the side, before one straight ahead that is further on
		if e.vanishT > 0 or e.dugT > 0:
			if (c < hd or (c == hd and e.ix < hid.ix)) and not (picky and u.letsGo(e)) and not (u.trTrample and small(u, e)):
				hd = c; hid = e
			continue
		if (c < sd or (c == sd and e.ix < seek.ix)) and not (picky and u.letsGo(e)):
			sd = c; seek = e
		if d <= urng:
			if d < bd or (d == bd and e.ix < best.ix):
				bd = d; best = e
			if e.trGuard and (d < gd or (d == gd and e.ix < guard.ix)):
				gd = d; guard = e
			if ranged and e.trLure and (d < ld or (d == ld and e.ix < lure.ix)):
				ld = d; lure = e
		if backPref and e.kind != "melee" and e.kind != "flying" and d <= reach and (d < kd or (d == kd and e.ix < back.ix)):
			kd = d; back = e
		if skyScreen and e.flying and d <= reach and (d < fd or (d == fd and e.ix < fly.ix)):
			fd = d; fly = e
	if lure != null:
		if not (lure.lureT > 0):
			lure.lureT = 3
			ab(st, "lure", lure, lure, 0.5)
		return lure
	if guard != null: return guard
	if fly != null: return fly
	if back != null: return back
	if foe != null:
		# whoever shoots it, before one in reach that can't hurt it, or one it still has to walk to that is no nearer or can't either
		if best != null: return foe if picky and u.safeFrom(best) and not u.safeFrom(foe) else best
		return foe if seek == null or (picky and u.safeFrom(seek)) or absf(foe.pos - upos) + side_step * absf(foe.lat - ulat) < sd else seek
	if best != null: return best
	if seek == null: u.wait = hid
	return seek

# Where a flyer goes with nobody to fight. It fights with its army and doesn't go for the enemy tower alone (Evan, 2026-12-25: "The flyers in
# particular just fly into the enemy tower and die. They should keep fighting the enemies that can't attack them"): up to its front unit on the
# ground, or back to it when the front lines fight close by; home while its own tower is struck; else it waits where it is, out of the enemy
# tower's reach. Once one on the ground strikes the tower, so does it. With only flyers left on the lane it goes after the enemies it can strike,
# however far they have walked past it (Evan, 2026-12-26: "if only flyers are left, the enemy just marches towards the tower and the flyers
# kind of slowly go with it"), and with none of those for the tower. It only waits while somebody of its army lives on the ground in its own lane
# (Evan, 2026-12-27, in a split lane: "my frostwings spawned at the bottom lane [...] are just sitting at my tower", and 2026-12-28: "when my
# opponents wave only had wyvern riders left they just stood still and didnt go towards my tower").
static func flyerGoal(st: Dictionary, u: Unit, front, met: bool, lord: bool) -> void:
	var tower := enemyTowerPos(st, u.side)
	var s: SideState = st.sides[u.side]
	u.line = front if front != null else -1.0
	# whoever it is after when the next of its army walk out of the base, it stays after till they are near
	u.alone = front == null or (u.alone and u.tg != null and absf(front - u.pos) > C("flyBack"))
	u.sight = C("sight") + (u.rng if u.alone else 0.0)   # it looks further than it strikes, or it would lose whoever walks out of its reach
	u.goal = tower
	if lord or u.wall >= 0: return   # with nobody to fight it strikes the sleeping giant (Unit.onward)
	if u.alone and u.tg == null:
		var past := pastIt(st, u)
		if past != null:
			u.goal = past.pos
			return
	if s.siegeT.max() > st.time or (front == null and not onFoot(st, u)): return   # the tower is the same one from every lane
	var gap: float = absf(tower - u.pos)
	var lead := C("towerRng") + 1.0   # how near the tower it may wait
	if front != null:
		var ahead: bool = u.pos > front if u.side == 0 else u.pos < front
		if not ahead or (met and absf(front - u.pos) <= C("flyBack")):
			u.goal = front
			return
		lead = minf(lead, absf(tower - front))
	if st.sides[1 - u.side].siegeT[u.strip] > st.time:   # from another lane it couldn't reach whoever strikes it
		u.goal = st.laneLen - tower
		return
	u.goal = u.pos if gap >= lead else absf(tower - lead)

# whether somebody of its army lives on the ground in its lane, also in a tunnel or on a hook, where the front line doesn't count them
static func onFoot(st: Dictionary, u: Unit) -> bool:
	for a: Unit in st.bySide[u.side]:
		if not a.dead and not a.flying and a.strip == u.strip: return true
	return false

# the enemy it can strike that is nearest its own tower, when that one is already past it: an army of only flyers turns back for it, however far
static func pastIt(st: Dictionary, u: Unit) -> Unit:
	var out: Unit = null
	var air := canHitAir(u)
	for e: Unit in st.bySide[1 - u.side]:
		if e.dead or e.strip != u.strip or not aimable(e, air): continue
		if (e.pos < u.pos if u.side == 0 else e.pos > u.pos) and (out == null or (e.pos < out.pos if u.side == 0 else e.pos > out.pos)): out = e
	return out

# One tick of the fight. Once nobody is left alive on the lane, on either side, and no shot is on its way, the rest of the round goes by
# at once (Evan, 2026-12-25: "end the round early if everything is dead"), EMPTY_PAUSE seconds later, so the last one is seen to fall.
# The ticks of that rest are still played, all in this one: cooldowns, rubble and gold end up as if the clock had run out, and
# whatever puts a unit on the lane in it would go on from there.
const EMPTY_PAUSE := 1.0   # here and not in game_data.json: it changes what you watch, never how a battle comes out
static func tick(st: Dictionary, dt: float) -> void:
	step(st, dt)
	if st.phase != "combat" or not stillLane(st) or st.shots.size():
		st.emptyT = 0.0
		return
	st.emptyT += dt
	if st.emptyT < EMPTY_PAUSE - 1e-6: return
	while st.phase == "combat" and stillLane(st): step(st, dt)
	st.emptyT = 0.0

# nobody on the lane: nothing more can happen this round
static func stillLane(st: Dictionary) -> bool:
	for u in st.units:
		if not u.dead: return false
	return true

static func step(st: Dictionary, dt: float) -> void:
	if st.phase != "combat":
		return
	st.t += dt
	st.time += dt
	if indexStale(st):
		indexUnits(st)
	var px: PosIndex = st.posIndex
	var L: float = px.laneLen
	# each team's front unit on the ground, and (for target search) where the team begins and ends
	var front = [null, null]
	var step: float = px.top * C("stampedeMult") * dt + 1e-6   # the furthest a unit can walk this tick
	if px.known != st.units.size(): findEnds(st, px)   # else the last tick worked them out when it put the units back in their places
	px.known = -1
	for s in 2:
		px.lo[s] -= step
		px.hi[s] += step
		if absf(px.front[s]) < 1e8: front[s] = px.front[s]
	var met: bool = front[0] != null and front[1] != null and front[1] - front[0] <= px.meetGap
	var fronts: Array = stripFronts(st, px) if st.strips else []
	if px.holy: palRefresh(st)
	st.tickN += 1
	burnZones(st, dt, px.splashCap)
	if st.shots.size(): flyShots(st, dt)
	if st.twists.has("scorch"): scorch(st, dt, L)
	var elvesLv: Array[int] = px.elves
	var lord = st.get("lord")   # the last boss, once he is out of his tower
	wearOff(st.rubble, dt)
	# Stampede: which sides run at double speed now (6 Beastkin, the first seconds of every third round)
	for s: SideState in st.sides:
		if s.lv("Tidefolk") >= 2: DragonTide.tide(st, s, dt)
		if cmdV(s, "autoWave"):
			s.waveT += dt
			if s.waveT >= cmdV(s, "autoWave") - 1e-6:
				s.waveT = 0.0
				s.waveRound = 0
				DragonTide.wave(st, s.idx)
	var stampede: Array[bool] = []
	var drums: bool = st.round % int(C("stampedeEvery")) == 0 and st.t < C("stampedeTime")
	for s: SideState in st.sides:
		stampede.append(drums and s.lv("Beastkin") >= 6)
	var units: Array = st.units   # the same array all tick (summons are appended to it): visited as they come
	# the position index for target search, in big fights only (below that a full scan is as quick)
	if units.size() >= POS_INDEX_MIN:
		px.build(st.bySide, L, step)
	var abReach: float = px.abReach
	var ui = 0
	while ui < units.size():
		var u: Unit = units[ui]
		ui += 1
		if u.dead:
			continue
		if st.strips:
			var own: Array = fronts[u.strip]
			front = own[0]; met = own[1]
		if u.flying: flyerGoal(st, u, front[u.side], met, lord != null)
		var foe: int = 1 - u.side
		var elf: int = elvesLv[u.owner]
		var swift: float = px.swift[u.owner]
		var q := 0
		if stampede[u.owner] or (lord != null and u.side == 0): u.countDown(dt)   # quick() doesn't know about a Stampede, or that the tower stands empty
		else: q = u.quick(dt, abReach, elf, swift, px.lo[foe], px.hi[foe], L)
		if q == 5:
			Abilities.abilities(st, u)
			q = u.aim(dt, elf, swift, px.lo[foe], px.hi[foe], L)
		if q == 4:
			u.tg = pickTarget(st, u, met)
			u.tt = 0.15
			q = u.act(dt, elf, swift, L)
		if q > 0:
			if q > 1:
				attack(st, u, u.tg if q == 2 else null)
				u.cd = u.ivl if not u.trPace else HeroAbilities.pace(u)
			if u.pos < 0 or u.pos > L:   # flung or summoned past the end of the lane: back in, also when it only stands there
				u.pos = clampf(u.pos, 0, L)
				px.moved(u)
			continue
		if u.burnT > 0:
			u.burnT -= dt
			dealDamage(st, u.burnBy if u.burnBy != null and not u.burnBy.dead else null, u, u.burnDps * dt, null, {"el": elementOf(u.burnBy), "tick": true})   # still its element once whoever lit it has fallen
			if u.dead: continue
		if u.dotT > 0:
			u.dotT -= dt
			dealDamage(st, u.dotBy if u.dotBy != null and not u.dotBy.dead else null, u, u.dotDps * dt, null, {"el": "", "tick": true})   # a share of the blow
			if u.dead: continue
		if u.trBeast and truthy(u.traits.get("meltdown")):
			# Meltdown: below its mark it hits harder and burns itself down
			if not u.melt and u.hp < u.maxHp * orf(u.traits.get("meltAt"), C("meltAt")):
				u.melt = true
				ab(st, "meltdown", u, u, 0.6)
			if u.melt:
				dealDamage(st, null, u, u.maxHp * C("meltBurn") * dt, null, {"tick": true})
				if u.dead: continue
		if u.trRegen and u.hp < u.maxHp: healBy(st, u, u, u.maxHp * orf(u.traits.get("regenRate"), 0.02) * dt)
		if u.trUnstoppable:
			u.frozenT = 0; u.stunT = 0; u.slowT = 0
		if u.riseT > 0:
			u.riseT -= dt
			continue
		if u.dragT > 0:
			var hauled := Abilities.drag(st, u, dt)
			px.moved(u)
			if hauled: continue
		if u.frozenT > 0:
			u.frozenT -= dt
			continue
		if u.stunT > 0:
			u.stunT -= dt
			continue
		if u.trHook:
			if u.pull != null and (u.pull.dead or u.pull.dragBy != u):
				if not u.pull.dragOn and u.pull.dead:   # it fell before the chain got there: he pulls the chain back in
					u.hookOn = true
				u.pull = null
			if u.hookOn and u.pull == null and met: Abilities.hook(st, u)
			if u.pull != null: continue   # he stands and pulls
		if u.trSneak and u.sneakOn and met: Abilities.sneak(st, u)
		if u.trAbility:
			Abilities.abilities(st, u)
		if u.trBeast and truthy(u.traits.get("tunnel")):
			var under = Abilities.tunnel(st, u, front, met, dt)
			px.moved(u)
			if under: continue
		var elv: int = elvesLv[u.owner] if not u.lord else 0   # has(side, "Elves", u), written out
		var f = 1 - u.slowP if u.slowT > 0 else 1.0
		if stampede[u.owner] and not u.lord: f *= C("stampedeMult")
		u.cd -= dt * f * (px.swift[u.owner] if elv >= 3 or (elv >= 2 and (u.sf == "Elves" or u.se == "Elves")) else 1.0)
		var dir = 1 if u.side == 0 else -1
		var tp: float = u.wall if u.wall >= 0 else L if u.side == 0 else 0.0   # enemyTowerPos(u.side), or the giant asleep before it
		u.tt = u.tt - dt
		var tgt = u.tg
		if tgt == null or tgt.dead or tgt.cloaked or u.tt <= 0:
			tgt = pickTarget(st, u, met)
			# the empty tower can't be hurt: whoever would strike it, or has gone past him, turns on the boss
			if tgt == null and lord != null and u.side == 0 and ((lord.pos - u.pos) * dir < 9 or absf(tp - u.pos) <= u.rng):
				tgt = lord
			u.tg = tgt
			u.tt = 0.15
		# a dive (or a flight ahead, with no army to wait behind) that has begun is never undone
		var hold: bool = u.flying and not u.dived and front[u.side] != null and u.trBackline and not met
		if u.trBackline and u.flying:
			if hold:
				u.holding = true
			else:
				u.dived = true
				if u.holding:
					u.holding = false
					ab(st, "dive", u, u, 0.5)
		var holdAt: float = front[u.side] if front[u.side] != null else (6.0 if u.side == 0 else L - 6)
		var pos0: float = u.pos
		var lat0: float = u.lat
		if u.trTrample and tgt != null and small(u, tgt):
			# Trample: a small enemy doesn't stop it; it hits what it passes and walks on, to the tower's edge
			var there: bool = absf(tp - u.pos) <= u.rng
			var hits: bool = dist(tgt, u) <= u.reachOf(tgt)
			if u.cd <= 0 and (hits or there):   # at the tower's edge it strikes the tower while the small ones keep out of its reach
				attack(st, u, tgt if hits else null)
				u.cd = u.ivl if not u.trPace else HeroAbilities.pace(u)
			if not there:
				u.walks = true
				u.pos += dir * u.spd * f * C("trampleSpd") * dt
		elif tgt != null:
			var d: float = hyp(tgt.pos - u.pos, tgt.lat - u.lat)   # dist(tgt, u)
			if u.trBeast and d > u.rng and u.cd <= 0 and truthy(u.traits.get("leap")) and d <= float(u.traits.leap) and not u.met.has(tgt.id):
				# Long leap: lands beside a new enemy and pounces
				var lk = (d - 1.5) / d
				u.pos += (tgt.pos - u.pos) * lk
				u.lat += (tgt.lat - u.lat) * lk
				d = 1.5
			if d <= u.reachOf(tgt):
				if u.cd <= 0:
					attack(st, u, tgt)
					u.cd = u.ivl if not u.trPace else HeroAbilities.pace(u)
			elif (u.flying or u.cloaked) and u.letsGo(tgt):
				u.tg = null
				u.onward(u.spd * f * dt)
			else:
				var k = u.spd * f * dt / d
				u.walks = true
				u.pos += (tgt.pos - u.pos) * k
				u.lat += (tgt.lat - u.lat) * k
		elif absf(tp - u.pos) <= u.rng:
			if u.cd <= 0:
				attack(st, u, null)
				u.cd = u.ivl if not u.trPace else HeroAbilities.pace(u)
		else:
			u.onward(u.spd * f * dt)
		if u.pos < 0: u.pos = 0
		if u.pos > L: u.pos = L
		if u.trBeast:
			if u.trTrample and u.trampT <= 0: Abilities.trample(st, u)
			if truthy(u.traits.get("trail")):
				# Ember trail: a patch of fire every trailGap m it runs near enemies
				u.trailD += absf(u.pos - pos0)
				if u.trailD >= C("trailGap"):
					u.trailD = 0
					if foeNear(st, u, C("abNear")):
						var at = {"pos": pos0, "lat": lat0}
						emberAt(st, u, at, C("trailTime") + num(u.traits.get("embers")), C("trailR"))
		if hold:
			# a waiting flyer stays behind its front line; when that line falls back it flies straight back at its own speed
			var s = u.spd * f * dt
			if u.side == 0 and u.pos > holdAt:
				if pos0 > holdAt: u.lat = lat0
				u.pos = maxf(holdAt, pos0 - s)
			elif u.side == 1 and u.pos < holdAt:
				if pos0 < holdAt: u.lat = lat0
				u.pos = minf(holdAt, pos0 + s)
		px.moved(u)
	px.active = false
	var living := pushApart(st, px, units)
	if st.snares.size(): Abilities.springSnares(st, px.lo, px.hi)
	if st.twists.has("outpost"): Outpost.step(st, dt)
	fireTowers(st, dt, px, lord)
	if st.cart != null: Cart.step(st, dt)
	if st.t >= px.roundTime and st.shots.size(): flyShots(st, dt, true)
	blowHorns(st, L)
	wearOff(st.fx, dt)
	var fell := false
	for u in st.units:
		if u.dead: fell = true; break
	if fell:
		for u in st.units:
			# the fallen let go of whom they fought: two that held on to each other would stay in memory for good
			if u.dead: u.tg = null; u.foeBy = null; u.tauntBy = null; u.burnBy = null; u.dotBy = null; u.wait = null; u.pull = null; u.dragBy = null
		st.units = st.units.filter(func(u): return not u.dead)
		indexUnits(st)
	else: px.known = living
	settle(st, px, lord)

# where each team begins and ends on the lane, and its front unit on the ground
static func findEnds(st: Dictionary, px: PosIndex) -> void:
	for s in 2:
		var lo := 1e9
		var hi := -1e9
		var fr := -1e9 if s == 0 else 1e9
		for u in st.bySide[s]:
			if u.dead: continue
			var p: float = u.pos
			if p < lo: lo = p
			if p > hi: hi = p
			if u.flying or u.dugT > 0 or u.dragOn: continue
			if s == 0:
				if p > fr: fr = p
			elif p < fr: fr = p
		px.lo[s] = lo
		px.hi[s] = hi
		px.front[s] = fr

# fire and poison on the ground
static func burnZones(st: Dictionary, dt: float, splashCap: int) -> void:
	var i: int = st.zones.size() - 1
	while i >= 0:
		var z = st.zones[i]
		z.t -= dt
		var src = z.by if z.by != null and not z.by.dead else null
		for e in nearestN(st, z.foe, z, z.r, z.get("n", splashCap), null):
			if z.has("slow"): applySlow(e, 0.5, z.slow)   # a Blizzard
			dealDamage(st, src, e, z.dps * dt, null, {"el": elementOf(z.by), "tick": true})
		z.fxT -= dt
		if z.fxT <= 0:
			z.fxT = 0.6
			st.fx.append({"k": "burst", "pos": z.pos, "lat": z.lat, "t": 0.3, "c": "#8FC85A" if z.poison else "#F28A3C" if not z.has("slow") else "#A9DDF5"})
		if z.t <= 0:
			st.zones.remove_at(i)
		i -= 1

# the twist Scorched Ground: twice a second, whoever walks on the middle of the lane burns
static func scorch(st: Dictionary, dt: float, L: float) -> void:
	var burn: Dictionary = st.twists.scorch
	st.scorchT += dt
	if st.scorchT >= 0.5:
		st.scorchT -= 0.5
		for ui in st.units.size():
			var u: Unit = st.units[ui]
			if not u.dead and not u.flying and not u.giant and absf(u.pos - L / 2) <= float(burn.half): dealDamage(st, null, u, u.maxHp * float(burn.hp) * 0.5, null, {"tick": true})

# what lasts a while and then goes: `t` is the seconds left
static func wearOff(list: Array, dt: float) -> void:
	for i in range(list.size() - 1, -1, -1):
		list[i].t -= dt
		if list[i].t <= 0: list.remove_at(i)

# units take up space: bodies on the same layer push each other apart. Whoever walks up from behind never shoves a fight along the lane
# (Evan, 2026-12-28: "They should not be moving like that toward the tower"): eight on one used to carry it 18 m in 7 seconds. Returns how many live
static func pushApart(st: Dictionary, px: PosIndex, units: Array) -> int:
	var L: float = px.laneLen
	var W: float = st.laneHalf
	# The living units sorted by position, ties in st.units order. For speed the
	# built-in sort orders [pos, place in st.units] pairs (no GDScript comparator), and the pushing below works on
	# packed copies of pos, lat, rad, flying and id, written back to the units at the end: the same arithmetic in the
	# same order, without a property lookup per read.
	# With no two units in exactly the same spot the positions alone are sorted, and each one leads back to its unit.
	var at := {}
	var ps := PackedFloat64Array()
	for u in units:
		if not u.dead:
			ps.append(u.pos)
			at[u.pos] = u
	var n := ps.size()
	var keys: Array = []
	if at.size() == n:
		ps.sort()
	else:
		for u in units:
			if not u.dead: keys.append([u.pos, u.ix])
		keys.sort()
	var arr: Array = []
	arr.resize(n)
	var P := PackedFloat64Array()
	var Q := PackedFloat64Array()
	var R := PackedFloat64Array()
	var F := PackedByteArray()
	var I := PackedInt64Array()
	var M := PackedByteArray()
	P.resize(n); Q.resize(n); R.resize(n); F.resize(n); I.resize(n); M.resize(n)
	var odd := false   # a tunnelling, trampling or dragged unit is about: check who may pass through whom
	for k in n:
		var u: Unit = at[ps[k]] if keys.is_empty() else units[keys[k][1]]
		arr[k] = u
		P[k] = u.pos; Q[k] = u.lat; R[k] = u.rad; F[k] = 1 if u.flying else 0; I[k] = u.id; M[k] = 1 if u.walks else 0
		if u.trTrample or u.dugT > 0 or u.dragOn: odd = true
	for ai in n:
		# unit a's values in locals while it is compared with the units after it (only this loop changes them)
		var ap: float = P[ai]
		var aq: float = Q[ai]
		var ar: float = R[ai]
		var af: int = F[ai]
		var aid: int = I[ai]
		var am: int = M[ai]
		for bj in range(ai + 1, n):
			var bp: float = P[bj]
			if bp - ap > 3.4: break
			if af != F[bj]: continue
			if odd and passes(arr[ai], arr[bj]): continue
			var need: float = ar + R[bj]
			var dx: float = bp - ap
			var dy: float = Q[bj] - aq
			var d2: float = dx * dx + dy * dy
			if d2 >= need * need: continue
			var d: float = sqrt(d2)
			if d < 1e-4:
				dy = (1 if aid < I[bj] else -1) * 0.01
				dx = 0.005
				d = hyp(dx, dy)
			var push: float = (need - d) / 2
			var ux: float = dx / d
			var uy: float = dy / d
			if am == M[bj]:
				ap -= ux * push; aq -= uy * push; P[bj] = bp + ux * push; Q[bj] += uy * push
			else:
				# one of them walks into the other, which stands and fights: that one makes some room to the side, but isn't moved up or down
				# the lane. Whoever walks goes round it, also when it came up straight behind it
				var by := 0.0 if absf(uy) > 0.15 else (push if uy > 0 or (uy == 0 and aid < I[bj]) else -push)
				if am:
					ap -= ux * push * 2; aq -= uy * push * 1.5 + by; Q[bj] += uy * push * 0.5
				else:
					P[bj] = bp + ux * push * 2; Q[bj] += uy * push * 1.5 + by; aq -= uy * push * 0.5
		P[ai] = ap
		Q[ai] = aq
	var lo0 := 1e9; var hi0 := -1e9; var fr0 := -1e9   # for the next tick: see front above
	var lo1 := 1e9; var hi1 := -1e9; var fr1 := 1e9
	for k in n:
		var u: Unit = arr[k]
		var lat: float = Q[k]
		var pos: float = P[k]
		if st.strips: lat = inStrip(st, u.strip, lat)
		elif lat > W: lat = W
		elif lat < -W: lat = -W
		if pos < 0: pos = 0
		elif pos > L: pos = L
		if u.wall >= 0: pos = _bar(st, u, pos)
		u.lat = lat
		u.pos = pos
		if u.side == 0:
			if pos < lo0: lo0 = pos
			if pos > hi0: hi0 = pos
			if pos > fr0 and not F[k] and not (u.dugT > 0) and not u.dragOn: fr0 = pos
		else:
			if pos < lo1: lo1 = pos
			if pos > hi1: hi1 = pos
			if pos < fr1 and not F[k] and not (u.dugT > 0) and not u.dragOn: fr1 = pos
	px.lo[0] = lo0; px.hi[0] = hi0; px.front[0] = fr0
	px.lo[1] = lo1; px.hi[1] = hi1; px.front[1] = fr1
	return n

# both sides' towers shoot, and the storm of 6 Storm strikes
static func fireTowers(st: Dictionary, dt: float, px: PosIndex, lord) -> void:
	var L: float = px.laneLen
	for side: SideState in st.sides:
		side.towerCd -= dt
		if side.team == 1 and (side.idx != 1 or lord != null): pass   # one tower for all the enemy's bases, and none once the last boss is out
		elif px.lo[1] <= px.towerRng if side.team == 0 else L - px.hi[0] <= px.towerRng: towerFires(st, side, px.towerIvl)
		else: side.gunRest = true
		if px.storm[side.idx] >= 6:
			side.thunderT += dt
			if side.thunderT >= C("thunderEvery"):
				side.thunderT = 0
				var top = null
				for e in st.bySide[1 - side.team]:
					if not e.dead and (top == null or e.hp > top.hp) and (side.strip < 0 or e.strip == side.strip): top = e
				if top != null:
					st.fx.append({"k": "bolt", "pos": top.pos, "lat": top.lat, "t": 0.3})
					var bolt: float = C("thunderDmg") + (0.0 if top.lord else C("thunderPct") * top.maxHp)
					var left: float = top.hp + top.shield
					var done := dealDamage(st, null, top, bolt, "Magic", {"count": side.tagCount.Storm})
					side.dealt.Magic += done
					side.did("Storm", minf(left, done))
					side.thunderDmg += bolt

# the relic Last Horn: once a battle, as the tower falls to hornAt of its health
static func blowHorns(st: Dictionary, L: float) -> void:
	for side: SideState in st.sides:
		var T: SideState = st.sides[side.team]
		if side.hornAt == 0 and side.rules.has("horn") and T.towerHp > 0 and T.towerHp <= T.towerMaxHp * C("hornAt"):
			side.hornAt = st.round
			for b in side.placed.duplicate():
				if b.def.kind == "spawner": spawnBuilding(st, side.idx, b, C("hornHp"), true, false, true)
			st.fx.append({"k": "horn", "s": side.team, "pos": 0.0 if side.team == 0 else L, "lat": 0.0, "t": 0.8})

# whether the battle or the round is over
static func settle(st: Dictionary, px: PosIndex, lord) -> void:
	var p: SideState = st.sides[0]
	var e: SideState = st.sides[1]
	if lord != null: e.towerHp = 0.0 if lord.dead else lord.hp
	gateBounty(st)
	if st.has("giant") and st.giant.asleep and st.giant.hp <= 0: wakeGiant(st)
	if lord == null and p.towerHp > 0 and e.towerHp <= e.towerMaxHp * C("gateAt") and truthy(e.rules.get("warlord")):
		gateBreaks(st)
		return
	if p.towerHp <= 0 or e.towerHp <= 0:
		st.phase = "over"
		st.shots.clear()
		if e.towerHp <= 0 and p.towerHp > 0: st.winner = 0
		elif p.towerHp <= 0 and e.towerHp > 0: st.winner = 1
		else: st.winner = 0 if p.towerHp >= e.towerHp else 1
		p.towerHp = maxf(0, p.towerHp)
		e.towerHp = maxf(0, e.towerHp)
		return
	if st.t >= px.roundTime:
		endRound(st)

# ---------- what a tower shoots at ----------
# The nearest enemy in its reach, or the one its player picked (Evan, 2026-12-25: "Players should be able to select their tower and change
# what it is attacking"). A pick stands until that enemy falls or another is picked. While it is out of reach, underground or in Stealth the
# tower shoots at the nearest, and at the pick again as soon as it can. The enemy's tower never has one.
static func towerSees(e: Unit) -> bool:
	return not (e.dead or e.cloaked or e.vanishT > 0 or e.dugT > 0)

# who can be picked: any enemy the tower could shoot at if it were near enough
static func canAim(st: Dictionary, si: int, id: int) -> bool:
	return st.bySide[1 - st.sides[si].team].any(func(e): return e.id == id and towerSees(e))

# a pick in the middle of a fight; id 0: back to the nearest. In co-op it is only for this player's own shots
static func aimTower(st: Dictionary, si: int, id: int) -> bool:
	if st.phase != "combat" or (id != 0 and not canAim(st, si, id)): return false
	if st.sides[si].aim != id:
		st.sides[si].aim = id
		logAct(st, si, ["aim", id, st.tickN])
	return true

# the picked enemy, or null when there is none or it has fallen
static func aimed(st: Dictionary, side: SideState) -> Unit:
	if side.aim:
		for e in st.bySide[1 - side.team]:
			if e.id == side.aim: return e if not e.dead else null
	return null

# whom a side's tower shoots at now, but not `but`: null when nobody is in reach
static func towerTarget(st: Dictionary, side: SideState, but: Unit = null) -> Unit:
	var home: float = 0.0 if side.team == 0 else st.laneLen
	var rng: float = C("towerRng")
	var picked := aimed(st, side)
	if picked != null and picked != but and towerSees(picked) and absf(picked.pos - home) <= rng: return picked
	var best: Unit = null
	var bd := 1e9
	for e in st.bySide[1 - side.team]:
		if e == but or not towerSees(e): continue
		var d := absf(e.pos - home)
		if d <= rng and d < bd:
			bd = d; best = e
	return best

# One tick of a tower with an enemy in its reach. In co-op the shared tower shoots once for every player, each at their own target and in
# their own time (Evan, 2026-12-25: "In coop, the tower should fire once per player but not always at the same exact time. Each player
# controls their own tower target"). Every shot is a whole one (Evan, 2026-12-26: "Each coop tower attack does full single player equivalent damage").
static func towerFires(st: Dictionary, side: SideState, ivl: float) -> void:
	if side.aim and aimed(st, side) == null: side.aim = 0
	if side.towerCd > 0: return
	var tgt := towerTarget(st, side)
	if tgt == null:
		side.gunRest = true
		return
	if st.players > 1 and side.team == 0:
		if side.gunRest:   # after a rest they don't all start at once
			side.gunRest = false
			side.towerCd = ivl * C("gunStagger") * st.gunRng.next()
			return
		side.towerCd = maxf(side.towerCd, -C("dt")) + ivl * (1 + C("gunWobble") * (2 * st.gunRng.next() - 1))
		loose(st, null, side.team, tgt, "tower", side.idx, side.idx)
		return
	side.towerCd = ivl
	loose(st, null, side.idx, tgt, "tower")
	side.shotN += 1
	if st.players == 1 and cmdV(side, "towerBreak") and side.shotN % int(cmdV(side, "towerBreak")) == 0:   # Oren: two more beside it
		for e in nearestN(st, 1 - side.team, tgt, C("breakR"), int(C("splashCap")) - 1, tgt):
			if towerSees(e): loose(st, null, side.idx, e, "tower")
	if st.players == 1 and cmdV(side, "towerShots") > 1:   # Odrane: at the next nearest too
		var also := towerTarget(st, side, tgt)
		if also != null: loose(st, null, side.idx, also, "tower")

# what a tower's shot deals now
static func towerPower(st: Dictionary, side: SideState) -> float:
	var dmg: float = C("towerDmg") + side.towerDmgBonus
	return dmg if st.players > 1 else (dmg + side.grow * (cmdV(side, "towerEach") * side.placed.size() + minf(cmdV(side, "towerDeadMax"), floorf(side.deathsAll / cmdV(side, "towerDead", 1.0)))
		+ cmdV(side, "towerWrath") * (1 - clampf(side.towerHp / side.towerMaxHp, 0.0, 1.0))   # Veyra
		+ (cmdV(side, "towerTame") * tamedOf(st, side).size() if cmdV(side, "towerTame") else 0.0)
		+ (cmdV(side, "towerTrait") * traitsIn(side).size() if cmdV(side, "towerTrait") else 0.0))) * cmdV(side, "towerPart", 1.0)

# the last boss's tower is empty once he has come out (st.lord)
static func towerGone(st: Dictionary, team: int) -> bool:
	return team == 1 and st.get("lord") != null

# One shot of a tower at a unit, with what its element adds (in co-op the level and element are those of the player whose shot it is): Fire, Frost and Storm do a little of what their bonus does to an attack; Earth, Shadow and Light, whose bonuses protect units, protect the ones near the tower. Returns the damage done.
static func towerShot(st: Dictionary, side: SideState, tgt: Unit) -> float:
	var dmg := towerPower(st, side)
	var at := {"pos": tgt.pos, "lat": tgt.lat}
	var foe: int = tgt.side
	var count: Building = st.sides[side.team].towerCount
	var fl := {"el": side.towerEl, "count": count}   # its shots are of its element
	var done := dealDamage(st, null, tgt, dmg, null, fl)
	match side.towerEl:
		"Fire":
			for e in nearestN(st, foe, at, C("wildfireR"), int(C("splashCap")) - 1, tgt): done += dealDamage(st, null, e, dmg * C("towerSplash"), null, fl)
		"Frost":
			applySlow(tgt, C("chillTime"), 1 - C("chillSlow"))
		"Storm":
			if st.rng.next() < C("towerArc"):
				for e in nearestN(st, foe, at, 10, 2, tgt):
					done += dealDamage(st, null, e, dmg * C("chainPct"), null, fl)
					st.fx.append({"k": "zap", "a": at, "b": pt(e), "t": 0.2})
		"Shadow":
			tgt.blindP = maxf(tgt.blindP if tgt.blindT > 0 else 0.0, C("towerBlind"))
			tgt.blindT = maxf(tgt.blindT, C("towerBlindTime"))
		"Earth", "Light":
			var u = towerWard(st, side, at)
			if u != null:
				if side.towerEl == "Earth": u.shield = maxf(u.shield, minf(u.maxHp * C("towerShieldCap"), u.shield + dmg * C("towerShield")))
				else:
					var had: float = u.hp
					heal(u, dmg * C("towerMend"))
					count.healed += u.hp - had
				st.fx.append({"k": "burst", "pos": u.pos, "lat": u.lat, "t": 0.3, "c": "#C9A66B" if side.towerEl == "Earth" else "#F2E3A0"})
	return done

# the unit an Earth or Light tower looks after: of its team's units in the tower's range, the nearest to the enemy it shot, or the most hurt
static func towerWard(st: Dictionary, side: SideState, at: Dictionary):
	var home: float = 0.0 if side.team == 0 else st.laneLen
	var best = null
	var bs := 1e9
	for u in st.bySide[side.team]:
		if u.dead or u.dugT > 0 or absf(u.pos - home) > C("towerRng"): continue
		var s: float = hyp(u.pos - at.pos, u.lat - at.lat)
		if side.towerEl == "Light":
			if u.hp >= u.maxHp: continue
			s = u.hp / u.maxHp
		if s < bs:
			bs = s; best = u
	return best

# The last boss's second phase (GD.RUN.BOSS_PHASE), once a fight: when his tower is down to gateAt of its life the gate bursts,
# the fire takes every unit on the lane, both sides', and the round ends there, so both sides build again on an empty lane.
# He stands before the gate himself from then on (st.lord), and what was left of the tower's life is his: the empty tower
# neither shoots nor can be hurt.
static func gateBreaks(st: Dictionary) -> void:
	var e: SideState = st.sides[1]
	e.towerHp = e.towerMaxHp * C("gateAt")
	if timeIsUp(st): return   # no round is left for him to fight in
	st.units = []
	for s: SideState in st.sides: s.flock = null   # the fire takes the hero who leads the flyers, too
	st.shots.clear()
	st.rubble.clear()
	indexUnits(st)
	var spec: Dictionary = GD.SUMMONS.warlord.duplicate()
	spec.hp = e.towerHp
	spec.dmg *= e.grow
	var u = makeUnit(st, 1, spec, st.laneLen - 6, 0, null, "Fire", true, 0.0)
	u.lord = true
	u.shield = 0.0
	st["lord"] = u
	endRound(st)
	st["wave0"] = st.round

# whether two units on the same layer walk through each other: one is underground or dragged along by a chain, or a Rimehorn tramples a small enemy
static func passes(a: Unit, b: Unit) -> bool:
	if a.dugT > 0 or b.dugT > 0 or a.dragOn or b.dragOn: return true
	return a.side != b.side and ((a.trTrample and small(a, b)) or (b.trTrample and small(b, a)))

# ---------- bounties ----------
# Evan, 2026-12-25: "killing enemy units gives gold and reducing the enemy tower to certain thresholds gives gold, maybe 25% intervals. The
# better the unit, the more gold it is worth to the opponent when it dies. Units killed by the tower give half gold."
# Both teams earn them, at once, whatever a unit dies of. Only units a building was paid for carry one, and each pays once: Skeletons and
# all that rises again, summoned units and the spawns a bonus or a relic adds are worth nothing, so nobody can farm them or loses by raising them.

# what the other team earns for one of a building's units: the building's own "bounty" (game_data.json, for level 1 and an average roll),
# CFG.bountyStep of it more for each level, and more or less for its roll. An even number of gold, so that a tower's half is a whole one
# (made: the building whose units these are, which for a Casting Floor is its neighbour)
static func bountyOf(b: Building, made = null) -> int:
	var of: Dictionary = b.def if made == null else made
	var w := float(of.bounty) * (1 + C("bountyStep") * (b.level - 1))
	var roll = b.def.get("roll")
	if roll != null: w *= (200.0 + int(roll[0]) + int(roll[1])) / 200
	return maxi(2, 2 * int(jround(w / 2)))

static func payKill(st: Dictionary, u: Unit, by_tower: bool) -> void:
	var to: int = 1 - u.side
	# a tower's kill pays the share CFG.towerKill (Evan, 2026-12-26: "Tower kills should be worth 50% gold").
	# A co-op team shares each bounty evenly, whoever struck the blow. The gold or two that doesn't come out even stays in the team's purse
	# for the next one, so that none is lost or made up and what is shown is always what was earned
	st.purse[to] += int(jround(u.bounty * C("towerKill"))) if by_tower else u.bounty
	var n: int = st.purse[to] / st.players
	st.purse[to] %= int(st.players)
	if n: pay(st, to, n, {"pos": u.pos, "lat": u.lat, "air": u.flying})

# n gold for every player of a team. st.golds is only for what draws the battle, in the order they came: how much, which team earned it, and
# where: pos and lat, and air for a flyer's or gate for a tower's. (st.fx won't do: a round's end empties it in the same tick)
static func pay(st: Dictionary, team: int, n: int, at: Dictionary) -> void:
	for s: SideState in st.sides:
		if s.team != team: continue
		var more := int(n * cmdV(s, "bountyK", 1.0))
		s.gold += more
		s.bounty += more
		s.bountyRound += more
	st.golds.append({"n": n, "team": team}.merged(at))

# how many of CFG.gateMarks (shares of its health) a tower is down to
static func gatesPassed(tower: SideState) -> int:
	var n := 0
	for m in GD.CFG.gateMarks:
		if tower.towerHp <= tower.towerMaxHp * float(m) + 1e-6: n += 1
	return n

# the first time a tower is down to a mark, the other team earns CFG.gateGold, each player all of it. A tower that falls pays nothing: the battle is over
static func gateBounty(st: Dictionary) -> void:
	for i in 2:
		var t: SideState = st.sides[i]
		if t.towerHp <= 0: continue
		var n := gatesPassed(t)
		if n <= st.gates[i]: continue
		pay(st, 1 - i, int(C("gateGold")) * (n - st.gates[i]), {"pos": st.laneLen * i, "lat": 0.0, "gate": true})
		st.gates[i] = n

# ---------- round end, income ----------
static func newTally() -> Dictionary:
	return {"dmg": zeroTypes(), "armor": {"Unarmored": 0.0, "Light": 0.0, "Medium": 0.0, "Heavy": 0.0},
		"kind": {"melee": 0.0, "ranged": 0.0, "caster": 0.0, "siege": 0.0, "flying": 0.0}, "el": {}, "fly": 0.0, "n": 0.0}

static func tally(t: Dictionary, u: Unit) -> void:
	var w = u.maxHp * (u.dmg / u.ivl)
	t.dmg[u.dt] += w
	t.armor[u.at] += w
	t.kind[u.kind] = t.kind.get(u.kind, 0.0) + w
	var el = elementOf(u)
	if el != null: t.el[el] = t.el.get(el, 0.0) + w
	if u.flying: t.fly += w
	t.n += w

static func armyValue(st: Dictionary, si: int) -> float:
	var v = 0.0
	for u in st.units:
		if u.side == si and not u.dead and not u.lord:
			v += (u.hp + u.shield) / 10 + 3 * (u.dmg / u.ivl)
	return v

static func _addTally(t: Dictionary, x: Dictionary) -> void:
	for k in ["dmg", "armor", "kind", "el"]:
		for j in x[k]:
			t[k][j] = t[k].get(j, 0.0) + x[k][j]
	t.fly += x.fly
	t.n += x.n

static func endRound(st: Dictionary) -> void:
	# the event The Burning Hourglass: your tower burns down, and can fall to it
	var hot: SideState = st.sides[0]
	if truthy(hot.rules.get("hourglass")):
		hot.towerHp = maxf(0.0, hot.towerHp - (hot.towerMaxHp - hot.raised) * float(hot.rules.hourglass))   # of the life it began with: a level bought later never makes it burn faster
		if hot.towerHp < 1.0:   # the last share, whatever the sums before it rounded to
			hot.towerHp = 0.0
			st.burned = true
			st.phase = "over"
			st.winner = 1
			return
		st.gates[0] = maxi(st.gates[0], gatesPassed(hot))   # it burned past a mark by itself: nobody earned that
	if timeIsUp(st): return
	for side in st.sides:
		var si: int = side.idx
		var lines = [["Base income", baseIncome(st.round, side)]]
		if side.mine: lines.append(["Gold mine", C("mineIncome") * side.mine])
		if side.bonusIncome: lines.append(["Bonus income", side.bonusIncome])
		if owed(side): lines.append(["Debtor's Purse", -owed(side)])
		side.lastIncome = lines
		var sum = 0.0
		for l in lines: sum += l[1]
		side.gold += sum
		if side.bountyRound: lines.append(["Bounties", side.bountyRound])   # it has those already (pay)
		if side.tollRound: lines.append(["Fallen units", side.tollRound])   # and these (kill)
		side.deathsLast = side.deathsRound
		if cmdV(side, "mend") and st.players == 1:   # Pell. What the Burning Hourglass has burned stays burned, or it would never burn down
			var whole: float = side.towerMaxHp if not truthy(side.rules.get("hourglass")) else (side.towerMaxHp - side.raised) * (1 - float(side.rules.hourglass) * st.round)
			side.towerHp = maxf(side.towerHp, minf(whole, side.towerHp + cmdV(side, "mend") * side.grow))
		if side.rules.has("satchel"):   # Surgeon's Satchel
			for u in st.units:
				if u.owner == si and not u.dead and not u.lord and not u.giant:
					var back := clampf(u.maxHp - u.hp, 0.0, u.maxHp * C("satchel"))
					countOf(side, u).healed += back
					u.hp += back
		if side.lv("Humans") >= 6:
			for u in st.units:
				if u.owner == si and not u.dead and not u.lord and not u.giant:
					side.did("Humans", 1)
					u.maxHp *= 1 + C("veteran"); u.hp *= 1 + C("veteran"); u.dmg *= 1 + C("veteran"); u.vet *= 1 + C("veteran")
	var t: Dictionary = st.sides[0].spawnTally if st.sides[0].spawnTally != null else newTally()
	for s in st.sides:
		if s.idx > 0 and s.team == 0 and s.spawnTally != null:
			_addTally(t, s.spawnTally)
	for u in st.units:
		if u.side == 0 and not u.dead:
			tally(t, u)
	st.history[st.round] = t
	var t1 = newTally()
	for s in st.sides:
		if s.team == 1 and s.spawnTally != null:
			_addTally(t1, s.spawnTally)
	st.history1[st.round] = t1
	st.round += 1
	st.phase = "build"
	if st.cart != null: Cart.round_over(st)
	if st.has("giant") and not st.giant.asleep and st.giant.unit.dead: sleepGiant(st)
	st.fx.clear()
	st.zones.clear()
	for s in st.sides:
		s.cages = cagesOf(s)
		s.catches = []
		s.dealUsed = false
		s.saved = -1.0
		if cmdV(s, "rise") and st.round % int(cmdV(s, "rise")) == 0:
			for b in s.placed: b.level += 1
		if cmdV(s, "interest"): s.gold += minf(cmdV(s, "interestMax", 1e9), priced((s.saved0) * cmdV(s, "interest")))
		setUnlocked(s, st.round)
	if st.echo != null:
		st.sides[1].gold = 0.0
	else:
		EnemyAi.aiBuild(st)
