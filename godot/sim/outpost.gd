# The Outpost, an elite's own twist (RUN.TWISTS `outpost`; Evan, 2026-12-29 and 30: "a longer distance between towers", then his yes to "Long lane with an
# outpost: whoever holds the halfway point spawns units there"). The rest is Claude's:
# - The lane is v.lane times as long, and the outpost stands halfway.
# - A team takes it by having units within v.r of it for v.take seconds with no enemy there. While both are there nothing moves; with nobody
#   there what was begun runs back. Whoever has it keeps it, also with nobody near, until the others take it. Units in Stealth or underground don't count,
#   so that nobody is kept off it by an enemy they can't see.
# - Each player picks up to v.n of their buildings (Building.ahead). As a round starts, the picked ones of the team that holds it send their units from there.
# st.outpost: team -1 nobody's, 0 or 1; by: who is taking it now, or -1; t: for how long; both: whether both teams are at it.
extends RefCounted

const Sim := preload("res://godot/sim/sim.gd")

static func on(st: Dictionary) -> bool:
	return st.twists.has("outpost")

static func begin() -> Dictionary:
	return {"team": -1, "by": -1, "t": 0.0, "both": false}

static func pos(st: Dictionary) -> float:
	return st.laneLen / 2

static func holds(st: Dictionary, team: int) -> bool:
	return on(st) and st.outpost.team == team

# how far it is taken, 0 to 1
static func share(st: Dictionary) -> float:
	return clampf(st.outpost.t / float(st.twists.outpost.take), 0.0, 1.0)

# a tick: whose army there is the bigger, and whether that takes it
static func step(st: Dictionary, dt: float) -> void:
	var v: Dictionary = st.twists.outpost
	var o: Dictionary = st.outpost
	var there: Array[float] = [0.0, 0.0]
	for s in 2:
		if not st.posIndex.inReach(1 - s, pos(st), float(v.r)): continue
		for u: Sim.Unit in st.bySide[s]:
			if absf(u.pos - pos(st)) <= float(v.r) and Sim.towerSees(u): there[s] += u.hp + u.shield
	var who := -1
	if there[0] > there[1] * float(v.more): who = 0
	elif there[1] > there[0] * float(v.more): who = 1
	o.both = there[0] > 0 and there[1] > 0
	if who < 0 and o.both: return   # an even fight: it stands still
	if who < 0 or who == o.team or (o.by >= 0 and who != o.by):
		o.t = maxf(0.0, o.t - dt * (1.0 if who < 0 else 2.0))   # what was begun runs back, sooner when the others are there
		if o.t == 0.0: o.by = -1
		if who < 0 or who == o.team or o.by >= 0: return
	o.by = who
	o.t += dt
	if o.t < float(v.take): return
	o.team = who; o.by = -1; o.t = 0.0
	st.fx.append({"k": "outpost", "s": who, "pos": pos(st), "lat": 0.0, "t": 0.8})

# ---------- the buildings that send their units there ----------
static func picked(side: Sim.SideState) -> Array:
	return side.placed.filter(func(b): return b.ahead > 0)

# picks a building or takes its pick back, for free, in the build phase. One too many: the earliest pick makes room
static func setAhead(st: Dictionary, si: int, uid: int, yes: bool) -> bool:
	var side: Sim.SideState = st.sides[si]
	var b := Sim.byUid(side, uid)
	if st.phase != "build" or not on(st) or b == null or b.held or b.def.kind != "spawner" or (b.ahead > 0) == yes: return false
	if yes: _pick(st, side, b)
	else: b.ahead = 0
	Sim.logAct(st, si, ["ahead", uid, int(yes)])
	return true

static func _pick(st: Dictionary, side: Sim.SideState, b: Sim.Building) -> void:
	var now := picked(side)
	if now.size() >= int(st.twists.outpost.n): now.reduce(func(m, x): return x if x.ahead < m.ahead else m).ahead = 0
	b.ahead = 1 + side.placed.reduce(func(m, x): return maxi(m, x.ahead), 0)

# a building that comes into the base takes a free place by itself, so a base always uses them
static func placed(st: Dictionary, side: Sim.SideState, b: Sim.Building) -> void:
	b.ahead = 0
	if on(st) and b.def.kind == "spawner" and picked(side).size() < int(st.twists.outpost.n): _pick(st, side, b)

# whether this building's units come from the outpost now
static func sends(st: Dictionary, side: Sim.SideState, b: Sim.Building) -> bool:
	return b.ahead > 0 and holds(st, side.team)

# The picks of the enemy, of the test players and of a player who left: the buildings whose units gain most by it, the strong ones (and those on foot before flyers)
static func pickBest(st: Dictionary, si: int) -> void:
	var side: Sim.SideState = st.sides[si]
	var l := []
	for b: Sim.Building in side.placed:
		if b.def.kind == "spawner": l.append([Sim.EnemyAi.roadWorth(side, b) / float(b.def.unit.spd), b])
	l = Sim.ssort(l, func(p, q): return q[0] - p[0]).slice(0, int(st.twists.outpost.n)).map(func(x): return x[1])
	for b in side.placed:
		if b.ahead > 0 and not Sim.has_same(l, b): setAhead(st, si, b.uid, false)
	for b in l: setAhead(st, si, b.uid, true)
