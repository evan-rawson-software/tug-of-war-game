# The Golden Blade, an elite's own twist (RUN.TWISTS `blade`; Evan, 2027-01-02, from six ideas for combat events: "Also build the golden blade
# combat event"). The rest is Claude's:
# - A golden sword lies in the middle of the lane. The first unit on foot that gets there, of either side, takes it and becomes a giant: v.hp
#   times the health and v.dmg times the damage. Nobody goes out of their way for it: units walk as they always do.
# - It burns him while he fights: v.burn of his health a second. Without that whoever had it first kept it, and had it burned him on the way too,
#   bringing it would have been a loss (docs/run-layer.md).
# - Whoever kills the giant has the sword at once, from any distance. Killed by a tower, a flyer or nobody, he drops it where he falls, and the
#   next one on foot to get there takes it.
# - If a giant still stands as the round ends, he is himself again and his player has the sword: in the build phase they pick which building's first
#   unit brings it (pick; the strongest one on foot until they do). If nobody holds it, it lies in the middle again.
# st.blade: pos, lat: where it lies. by: who holds it (a Unit, or null). own: the side (SideState.idx) whose next round begins with it, or -1.
# uid: the building they picked, 0 for the strongest. hands: how often it was taken this round. log: for each round over, [hands, the team that held it at
# its end, or -1].
extends RefCounted

const Sim := preload("res://godot/sim/sim.gd")

static func on(st: Dictionary) -> bool:
	return st.has("blade")

static func begin(st: Dictionary) -> Dictionary:
	return {"pos": st.laneLen / 2, "lat": 0.0, "by": null, "own": -1, "uid": 0, "hands": 0, "log": []}

static func canHold(u: Sim.Unit) -> bool:
	return not u.dead and u.kind != "flying" and not u.dragon and not u.lord and not u.giant

# ---------- in the fight ----------
static func take(st: Dictionary, u: Sim.Unit) -> void:
	var b: Dictionary = st.blade
	st.fx.append({"k": "blade", "s": u.side, "id": u.id, "pos": b.pos, "lat": b.lat, "t": 0.6})
	b.by = u
	b.hands += 1
	u.blade = true
	u.bladeRad = u.rad
	u.rad = maxf(1.6, u.rad)
	strengthen(st, u)

static func strengthen(st: Dictionary, u: Sim.Unit) -> void:
	var v: Dictionary = st.twists.blade
	u.hp += u.maxHp * (float(v.hp) - 1)
	u.maxHp *= float(v.hp)
	u.dmg *= float(v.dmg)

# he is what he was before, with the health he has left up to all of his own
static func release(st: Dictionary, u: Sim.Unit) -> void:
	var v: Dictionary = st.twists.blade
	u.blade = false
	u.rad = u.bladeRad
	u.maxHp /= float(v.hp)
	u.hp = minf(u.hp, u.maxHp)
	u.dmg /= float(v.dmg)
	st.blade.by = null

# the giant falls. by: who killed him, or null
static func fell(st: Dictionary, u: Sim.Unit, by) -> void:
	release(st, u)
	st.blade.pos = u.pos
	st.blade.lat = u.lat
	if by != null and by.side != u.side and canHold(by): take(st, by)

# a tick, after the units have moved: it burns who has it, or whoever is there first takes it
static func step(st: Dictionary, dt: float) -> void:
	var b: Dictionary = st.blade
	if b.by != null:
		if fights(st, b.by): Sim.dealDamage(st, null, b.by, b.by.maxHp * float(st.twists.blade.burn) * dt, null, {"tick": true})
		return
	var r := float(st.twists.blade.r)
	var best: Sim.Unit = null
	var far := INF
	for s in 2:
		if not st.posIndex.inReach(1 - s, b.pos, r): continue
		for u: Sim.Unit in st.bySide[s]:
			var d := absf(u.pos - b.pos)
			if d <= r and d < far and canHold(u) and not u.cloaked and not (u.dugT > 0) and not u.dragOn and not (u.riseT > 0): best = u; far = d
	if best != null: take(st, best)

# whether he has somebody to fight, or the enemy tower
static func fights(st: Dictionary, u: Sim.Unit) -> bool:
	return u.tg != null and not u.tg.dead or absf(Sim.enemyTowerPos(st, u.side) - u.pos) <= u.rng

static func round_over(st: Dictionary) -> void:
	var b: Dictionary = st.blade
	b.log.append([b.hands, b.by.side if b.by != null else -1])
	b.hands = 0
	b.own = -1
	b.uid = 0
	if b.by != null:
		b.own = b.by.owner
		release(st, b.by)
	b.pos = st.laneLen / 2
	b.lat = 0.0

# ---------- whose unit brings it ----------
# a building whose first unit could, this round
static func fits(st: Dictionary, side: Sim.SideState, b: Sim.Building) -> bool:
	return not b.held and b.def.kind == "spawner" and b.def.unit.kind != "flying" and not Sim.sleeps(st, b) and not Sim.ebb(st, side, b)

# the building whose first unit brings the sword as the round starts, or null
static func bringer(st: Dictionary) -> Sim.Building:
	if not on(st) or st.blade.own < 0: return null
	var side: Sim.SideState = st.sides[st.blade.own]
	var best: Sim.Building = null
	var most := 0.0
	for b: Sim.Building in side.placed:
		if not fits(st, side, b): continue
		if b.uid == st.blade.uid: return b
		var w := worth(side, b)
		if w > most: best = b; most = w
	return best

# how strong one of its units is
static func worth(side: Sim.SideState, b: Sim.Building) -> float:
	var u = Sim.effectiveSpec(side, b)
	return sqrt(float(u.hp) * float(u.dmg) / float(u.ivl)) if u != null else 0.0

static func pick(st: Dictionary, si: int, uid: int) -> bool:
	if st.phase != "build" or not on(st) or st.blade.own != si: return false
	var b := Sim.byUid(st.sides[si], uid)
	if b == null or not fits(st, st.sides[si], b): return false
	st.blade.uid = uid
	Sim.logAct(st, si, ["blade", uid])
	return true

# as a round starts, once everybody is on the lane
static func bring(st: Dictionary, from: int) -> void:
	var b := bringer(st)
	var own: int = st.blade.own
	st.blade.own = -1
	if b == null: return
	for u: Sim.Unit in st.units:
		if u.owner == own and u.src == b.uid and (u.id >= from or u.hero) and canHold(u):
			st.blade.pos = u.pos
			st.blade.lat = u.lat
			take(st, u)
			return
