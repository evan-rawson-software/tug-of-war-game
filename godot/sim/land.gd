# Land (Evan, 2027-01-01: "The tetris aspect of the game is not exciting enough. The run should start with a smaller base and players should be
# able to expand it by spending crowns outside of the fight or gold in the battle"). The rest is Claude's (RUN.LAND):
# - A run begins with a small base in its commander's shape (GD.base_of, or LAND.base without one). Enemies keep the base they always had (CFG.base).
# - Land comes as the seven pieces of four tiles that Tetris has. One goes anywhere on the board where it shares a side with the base and
#   covers none of it. It turns like a building and never mirrors.
# - At a market a piece costs crowns and stays for the run (run.land). In a build phase there is one piece to buy for gold, another one each round
#   and after each you buy. That one lasts for the battle, and each costs more than the one before.
# - Nothing ever takes land away.
# In a battle a side with land for sale has side.land, the tiles it added to its base (null: a side without, as every enemy is), and a piece goes
# through Sim.place like a building: it is a definition of its own (kind "land"), so that the hand, the ghost on the board, the Turn button, the
# host's orders in co-op and the recorded Echoes all take it as it comes.
extends RefCounted

const GD := preload("res://godot/sim/game_data.gd")
const Rng := preload("res://godot/sim/rng.gd")
const Sim := preload("res://godot/sim/sim.gd")

const SHAPES := [["####"], ["##", "##"], ["###", ".#."], ["###", "#.."], ["###", "..#"], [".##", "##."], ["##.", ".##"]]

static func CFG() -> Dictionary: return GD.RUN.LAND

static var _defs := []
# the pieces as definitions, which GD.DEF has too
static func defs() -> Array:
	GD.ensure()
	if _defs.is_empty() or not GD.DEF.has(_defs[0].id):
		_defs = []
		for i in SHAPES.size():
			var d := {"id": "land%d" % i, "name": "Land", "kind": "land", "shape": SHAPES[i], "cost": 0.0, "rarity": "Land", "faction": "", "element": "", "piece": i}
			GD._measure(d)
			_defs.append(d); GD.DEF[d.id] = d
	return _defs

static func is_one(def) -> bool: return def != null and def.get("kind") == "land"

# ---------- a base as 64 bits, a tile (x, y) being bit y * 8 + x ----------
static func bit(c: Vector2i) -> int: return 1 << (c.y * 8 + c.x)
static func mask(cells) -> int:
	var m := 0
	for c in cells: m |= bit(c)
	return m
const LEFT := 0x0101010101010101
static func halo(m: int) -> int:   # the tiles that share a side with these
	var left := m & ~LEFT; var right := m & ~(LEFT << 7)
	return (((left >> 1) & 0x7FFFFFFFFFFFFFFF) | (right << 1) | (m << 8) | ((m >> 8) & 0x00FFFFFFFFFFFFFF)) & ~m
static func count(m: int) -> int:
	var n := 0
	while m != 0: m &= m - 1; n += 1
	return n
# every place on the board a shape has, as [bits, x, y, turn]
static var _ways := {}
static func ways(def: Dictionary) -> Array:
	var key: String = "/".join(def.shape)
	if not _ways.has(key):
		var out := []
		for t in Sim.turns(def):
			var f := Sim.foot(def, t)
			for y in int(GD.CFG.gridH) - f.y + 1:
				for x in int(GD.CFG.gridW) - f.x + 1: out.append([mask(Sim.tilesAt(def, x, y, t)), x, y, t])
		_ways[key] = out
	return _ways[key]

# the places where a piece can join a base of these tiles
static func spots(base: int, def: Dictionary) -> Array:
	var near := halo(base)
	return ways(def).filter(func(w): return w[0] & base == 0 and w[0] & near != 0)

static func joins(base: int, def: Dictionary, x: int, y: int, rot: int) -> bool:
	var cells := Sim.tilesAt(def, x, y, rot)
	if cells.any(func(c): return c.x < 0 or c.y < 0 or c.x >= int(GD.CFG.gridW) or c.y >= int(GD.CFG.gridH)): return false
	var m := mask(cells)
	return m & base == 0 and m & halo(base) != 0

# ---------- in a battle ----------
static func sells(side) -> bool:
	return side.land != null and not side.twists.has("tight")

# the piece for sale now: after each you buy in a round it is another one than before
static func offered(side) -> Dictionary:
	var r := Rng.new((int(side.landSeed) * 31 + side.now * 977 + side.idx * 389) & 0xFFFFFFFF)
	r.next()
	var n := SHAPES.size()
	return defs()[(int(r.next() * n) + side.landN * (1 + int(r.next() * (n - 1)))) % n]

static func price(side) -> float:
	var free: int = int(CFG().stakes) if Sim.truthy(side.rules.get("stakes")) else 0
	return 0.0 if side.landN < free else float(CFG().gold) + float(CFG().goldStep) * (side.landN - free)

static func fits(side, def: Dictionary, x: int, y: int, rot: int) -> bool:
	return sells(side) and joins(mask(side.unlocked), def, x, y, rot)

static func room(side) -> bool: return sells(side) and spots(mask(side.unlocked), offered(side)).size() > 0

static func place(st: Dictionary, si: int, def: Dictionary, x: int, y: int, rot: int) -> bool:
	var side = st.sides[si]
	if st.phase != "build" or not sells(side) or def.id != offered(side).id or side.gold < price(side) or not fits(side, def, x, y, rot): return false
	side.gold -= price(side)
	side.landN += 1
	for c in Sim.tilesAt(def, x, y, rot):
		side.land.append(c)
		side.unlocked[c] = true
	Sim.logAct(st, si, ["place", def.id, x, y, Sim.turnOf(def, rot)])
	return true

# ---------- who plays for somebody: the test players and, for a co-op player who left, enemy_ai.gd standIn ----------
# where the land on offer makes a place for one of these buildings: [x, y, turn], or []. Of several, the one that leaves it the most
# places, and then the one that lies closest to the base
static func best_for(side, defs: Array) -> Array:
	var open := mask(side.unlocked)
	var free := open & ~mask(side.cells)
	var best := []
	var most := 0.0
	for w in spots(open, offered(side)):
		var now: int = free | w[0]
		var n := 0.0
		for d in defs:
			for q in ways(d): if q[0] & now == q[0] and q[0] & w[0] != 0: n += 1.0
		if n > 0: n += snug(open, w[0])
		if n > most: most = n; best = [w[1], w[2], w[3]]
	return best

# how closely a piece lies to a base: the sides they share, by 10
static func snug(base: int, piece: int) -> float:
	var n := 0
	for c in 64:
		if piece & (1 << c): n += count(halo(1 << c) & base)
	return n * 0.1
