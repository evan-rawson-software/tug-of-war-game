# The Siege Cart, a fight's own rule (Evan, 2026-12-29, of four new mechanics: "1, 3 and 4. No tunnel"; "the side with more units beside it
# pushes it into the other's tower"). A twist of the battle like Split Lane: RUN.TWISTS "cart" holds its numbers, st.cart the cart itself.
#
# It starts in the middle of the lane. The team with more units in its ring pushes it toward the other tower, faster the more of them there are
# than of the enemy's; with as many on both sides it stands. It stays where it is between rounds. At a tower it hits that tower for a share of
# its health and breaks, and the next one stands in the middle when the next round begins. It hurts nobody else: no unit, no building.
#
# Nobody attacks it and nobody goes for it. But whoever walks up the lane with nobody to fight stays level with it and pushes, instead of
# leaving it behind (Unit.leash), so an army that has won the middle brings it along.
extends RefCounted

const Sim := preload("res://godot/sim/sim.gd")

# the cart of a new battle, or null
static func make(st: Dictionary) -> Variant:
	if not st.twists.has("cart"): return null
	# lead: who pushes it now, 0 or 1, or -1. n: both teams' units in its ring. hits: how often each team has rammed the other's tower
	return {"pos": st.laneLen / 2.0, "up": true, "lead": -1, "n": [0, 0], "spd": 0.0, "hits": [0, 0], "at": st.laneLen / 2.0}

# its ring is as wide as the lane, so on co-op's wider one it is wider
static func reach_across(st: Dictionary) -> float: return st.laneHalf + 2.0
static func beside(st: Dictionary, u) -> bool:
	var x: float = (u.pos - st.cart.pos) / float(st.twists.cart.r)
	var y: float = u.lat / reach_across(st)
	return x * x + y * y <= 1.0

# what one ram takes: a share of the health the tower began the battle with, whatever levels it has got since
static func blow(st: Dictionary, team: int) -> float:
	var t = st.sides[team]
	return roundf((t.towerMaxHp - t.raised) * float(st.twists.cart.hit))

# one tick, after the units have moved
static func step(st: Dictionary, dt: float) -> void:
	var c: Dictionary = st.cart
	var v: Dictionary = st.twists.cart
	if not c.up: return
	c.n[0] = 0; c.n[1] = 0
	for u in st.units:
		if not u.dead and not (u.dugT > 0) and beside(st, u): c.n[u.side] += 1
	var more: int = c.n[0] - c.n[1]
	c.lead = -1 if more == 0 else (0 if more > 0 else 1)
	c.spd = 0.0 if more == 0 else minf(float(v.top), float(v.spd) + float(v.each) * (absi(more) - 1))
	c.pos += c.spd * dt * (1 if more > 0 else -1)
	var gate := float(v.gate)
	if c.pos <= gate or c.pos >= st.laneLen - gate:
		_ram(st, c)
		return
	for u in st.units:
		if u.dead: continue
		if u.flying:
			u.leash = INF   # one that a Thunderdrake had on the ground would be held back for the rest of the round
			continue
		_round(u, c, dt)
		var ahead: float = (u.pos - c.pos) * (1 if u.side == 0 else -1)
		u.leash = c.pos + float(v.lead) * (1 if u.side == 0 else -1) if ahead <= float(v.lead) else INF

# it stands in nobody's way: whoever walks into it is led round it
const LONG := 2.6
const WIDE := 1.7
static func _round(u, c: Dictionary, dt: float) -> void:
	if absf(u.pos - c.pos) >= LONG or absf(u.lat) >= WIDE or u.dugT > 0 or u.dragOn: return
	var way := 1.0 if u.lat > 0 or (u.lat == 0 and u.id % 2 == 0) else -1.0
	u.lat = way * minf(WIDE, absf(u.lat) + 5.0 * dt)

static func _ram(st: Dictionary, c: Dictionary) -> void:
	var team: int = c.lead
	var foe = st.sides[1 - team]
	var d := minf(blow(st, 1 - team), foe.towerHp)
	foe.towerHp -= d
	c.up = false; c.n = [0, 0]; c.spd = 0.0
	c.hits[team] += 1
	unleash(st)
	st.fx.append({"k": "ram", "s": team, "pos": c.pos, "lat": 0.0, "d": d, "t": 0.8})

static func unleash(st: Dictionary) -> void:
	for u in st.units: u.leash = INF

# as a round ends: a new one for one that broke
static func round_over(st: Dictionary) -> void:
	st.cart.lead = -1; st.cart.spd = 0.0; st.cart.n = [0, 0]
	if not st.cart.up:
		st.cart.up = true
		st.cart.pos = st.laneLen / 2.0
	st.cart.at = st.cart.pos   # where the coming round finds it
	unleash(st)
