# A hero's experience (hero buildings: Sim.isHero). Evan, 2027-01-02: "Hero units should not be able to be leveled up like other units by leveling
# the building. Hero units instead gain experience points over time as enemy units die around them. The experience points accumulate as level ups. When
# the Hero levels up they restore some hit points because they gain more max hp. After a Hero dies, it spawns again at the same experience level that it
# was at when it died, so heros will accumulate power over time in battle".
# It is his side's for the whole battle (SideState.heroXp), whatever happens to him or his building, and his building's level is always his own.
# Like abilities.gd: the same rules on order and speed as in sim.gd.
extends RefCounted

const GD := preload("res://godot/sim/game_data.gd")
const Sim := preload("res://godot/sim/sim.gd")

static func of(side: Sim.SideState, def: Dictionary) -> int: return int(side.heroXp.get(Sim.base_id(def), 0))

# what he needs in all to be of level L: CFG.heroXp for the 2nd, and for each one after it heroXpStep more than for the last
static func needs(L: int) -> int: return int(Sim.C("heroXp")) * (L - 1) + int(Sim.C("heroXpStep")) * (L - 1) * (L - 2) / 2

static func level(xp: int) -> int:
	var L := 1
	while xp >= needs(L + 1): L += 1
	return L

# how far he is from his level to the next: [what he has of it, what it takes]
static func toward(side: Sim.SideState, def: Dictionary) -> Array:
	var xp := of(side, def)
	var L := level(xp)
	return [xp - needs(L), needs(L + 1) - needs(L)]

# the same for the hero himself, as a share: for the bar under his health
static func share(st: Dictionary, h: Sim.Unit) -> float:
	var side: Sim.SideState = st.sides[h.owner]
	for id in side.heroXp:
		if GD.DEF[id].unit.name == h.name:
			var x := toward(side, GD.DEF[id])
			return float(x[0]) / x[1]
	return 0.0

# his building was placed, at the level a head start gives (Ser Odrane, The Oath of Three): he has the experience for it, or what he had earned before it was sold
static func placed(side: Sim.SideState, b: Sim.Building) -> void:
	side.heroXp[Sim.base_id(b.def)] = maxi(of(side, b.def), needs(b.level))
	b.level = level(of(side, b.def))

# a base set up from a record (Sim.setBase)
static func recorded(side: Sim.SideState, b: Sim.Building, xp: int) -> void:
	side.heroXp[Sim.base_id(b.def)] = maxi(xp, needs(b.level))

# what an enemy's death is worth to him: its bounty, so the better the unit, the more. One that carries none (a Skeleton, a free spawn) is worth a little
static func worth(u: Sim.Unit) -> int: return maxi(int(Sim.C("heroXpLeast")), u.bounty)

# u died: every hero of the other team near it gains, whoever killed it, and he who did from any distance
static func died(st: Dictionary, u: Sim.Unit, by) -> void:
	for s: Sim.SideState in st.sides:
		if s.team == u.side or s.heroXp.is_empty(): continue
		for h: Sim.Unit in st.bySide[s.team]:
			if not h.hero or h.dead or h.owner != s.idx: continue
			if h == by or h.strip == u.strip and Sim.dist(h, u) <= Sim.C("heroXpR"): gain(st, s, h, worth(u))

static func gain(st: Dictionary, side: Sim.SideState, h: Sim.Unit, n: int) -> void:
	for id in side.heroXp:
		if GD.DEF[id].unit.name != h.name: continue
		side.heroXp[id] += n
		var to := level(side.heroXp[id])
		if to == h.level: return
		var b: Sim.Building = null   # null while it is sold and he still stands
		for x in Sim.owned(side): if Sim.base_id(x.def) == id: b = x
		while h.level < to: _up(st, side, h, GD.DEF[id], b)
		return

# One level more, at once: health and damage grow as they do for one who arrives with it, what he has left by as much as the most he can have, and he knows the ability it teaches
static func _up(st: Dictionary, side: Sim.SideState, h: Sim.Unit, def: Dictionary, b) -> void:
	var k := Sim.heroMult(h.level + 1) / Sim.heroMult(h.level)
	h.level += 1
	var more := h.maxHp * (k - 1)
	h.maxHp += more
	h.hp += more
	h.dmg *= k
	var T: Dictionary = h.traits.duplicate()
	if Sim.truthy(T.get("volatile")): T.volatile = T.volatile.merged({"dmg": float(T.volatile.dmg) * k}, true)   # as in effectiveSpec
	if Sim.truthy(T.get("shielded")): T.shielded = float(T.shielded) * k
	if h.level <= def.abilities.size(): T.merge(def.abilities[h.level - 1].gives, true)
	Sim.setTraits(h, T)
	if Sim.truthy(T.get("flock")): side.flock = h
	if b != null:
		b.level = h.level
		if h.bounty: h.bounty = Sim.bountyOf(b)
	Sim.ab(st, "levelup", h, h, 1.0, {"up": h.level})
