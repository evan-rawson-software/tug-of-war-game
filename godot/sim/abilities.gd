# What units do on a timer: their abilities, each waiting for an enemy nearby. The same rules on order and speed as in sim.gd.
extends RefCounted

const GD := preload("res://godot/sim/game_data.gd")
const Sim := preload("res://godot/sim/sim.gd")
const HeroAbilities := preload("res://godot/sim/hero_abilities.gd")

static func abilities(st: Dictionary, u: Sim.Unit) -> void:
	var T: Dictionary = u.traits
	if Sim.truthy(T.get("challenge")) and u.chalCd <= 0:
		var r = u.rng + Sim.C("challengeR")
		var c = []
		for e in st.bySide[1 - u.side]:
			if not e.dead and e.strip == u.strip and not e.cloaked and not (e.vanishT > 0) and not (e.dugT > 0) and Sim.dist(e, u) <= r:
				c.append([Sim.dist(e, u), e])
		if c.size():
			var hit = Sim.ssort(c, func(a, b): return a[0] - b[0]).slice(0, int(Sim.C("splashCap"))).map(func(x): return x[1])
			var ids = []
			for e in hit:
				e.tauntT = Sim.C("challengeTime"); e.tauntBy = u; e.tt = 0
				ids.append(e.id)
			u.chalCd = Sim.C("challengeEvery")
			Sim.ab(st, "challenge", u, u, 0.5, {"r": r, "ids": ids})
	if Sim.truthy(T.get("consecrate")) and u.consCd <= 0 and Sim.foeNear(st, u, Sim.C("abNear")):
		var cv = float(T.consecrate)
		var holy = Sim.num(T.get("holy"))
		Sim.near(st, u.side, u, Sim.C("devotionR"), func(a):
			a.consP = maxf(a.consP if a.consT > 0 else 0.0, cv)
			a.consT = Sim.C("consTime")
			if holy: Sim.healBy(st, u, a, a.maxHp * holy))
		u.consCd = Sim.C("consEvery")
		Sim.ab(st, "consecrate", u, u, Sim.C("consTime"), {"r": Sim.C("devotionR")})
	if Sim.truthy(T.get("howl")) and u.howlCd <= 0 and Sim.foeNear(st, u, Sim.C("abNear")):
		var hv = float(T.howl)
		var all = Sim.truthy(T.get("packAll"))
		Sim.near(st, u.side, u, Sim.C("packR"), func(a):
			if all or a.traits.has("howl"):
				a.howlP = maxf(a.howlP if a.howlT > 0 else 0.0, hv)
				a.howlT = Sim.C("howlTime"))
		u.howlCd = Sim.C("howlEvery")
		Sim.ab(st, "howl", u, u, 0.6, {"r": Sim.C("packR")})
	# Brimstone stomp: the Greater Demon stomps; the nearest enemies around it (up to the splash cap) burn for a while
	if Sim.truthy(T.get("stomp")) and u.stompCd <= 0:
		var hit = Sim.nearestN(st, 1 - u.side, u, Sim.C("stompR"), int(Sim.C("splashCap")), null)
		if hit.size() > 0:
			for e in hit:
				Sim.setBurn(e, u, float(T.stomp), u.dmg * 0.15)
			u.stompCd = Sim.C("stompEvery")
			Sim.ab(st, "stomp", u, u, 0.5, {"r": Sim.C("stompR")})
	if Sim.truthy(T.get("bristle")) and u.bristleCd <= 0 and Sim.foeNear(st, u, Sim.C("abNear")):
		u.bristleT = Sim.C("bristleTime")
		u.bristleCd = Sim.C("bristleEvery")
		Sim.ab(st, "bristle", u, u, Sim.C("bristleTime"))
	# Hammer throw: at the enemy with the most health in reach, on the ground or in the air
	if Sim.truthy(T.get("hammer")) and u.hammerCd <= 0:
		var h: Dictionary = T.hammer
		var most: Sim.Unit = null
		for e: Sim.Unit in st.bySide[1 - u.side]:
			if e.dead or e.strip != u.strip or not Sim.aimable(e, true) or Sim.dist(e, u) > float(h.r): continue
			if most == null or e.hp > most.hp: most = e
		if most != null:
			u.hammerCd = float(h.every)
			var s := Sim.loose(st, u, u.owner, most, "siege")
			s.dmg = u.dmg * float(h.mult) * (1 + u.growth)
			s.stun = float(h.t)
			Sim.ab(st, "hammer", u, u, 0.5, {"b": Sim.pt(most), "air": s.dur, "fly": most.flying})
	if u.trHeroic: HeroAbilities.timed(st, u)
	if Sim.truthy(T.get("snare")) and u.snared != st.round and Sim.foeNear(st, u, Sim.C("snareNear")): laySnare(st, u)

# Snare: once a round, as the enemy comes near, a Shade Imp lays a snare where it walks. It stays there, round after round, until an
# enemy on the ground steps in (springSnares). Not where its team has one already: the Imp walks on and tries again. A player has
# at most snareMax of them: with one more, the oldest goes
static func laySnare(st: Dictionary, u: Sim.Unit) -> void:
	var mine := 0
	for s in st.snares:
		if s.foe == u.side: continue
		if Sim.stripAt(st, s.lat) == u.strip and Sim.hyp(s.pos - u.pos, s.lat - u.lat) < Sim.C("snareGap"): return
		if s.owner == u.owner: mine += 1
	if mine >= int(Sim.C("snareMax")):
		for i in st.snares.size():
			if st.snares[i].owner == u.owner:
				st.snares.remove_at(i)
				break
	u.snared = st.round
	st.snares.append({"by": u, "owner": u.owner, "foe": 1 - u.side, "pos": u.pos, "lat": u.lat, "dmg": u.dmg * float(u.traits.snare), "wide": Sim.truthy(u.traits.get("wide"))})
	Sim.ab(st, "snare", u, u, 0.35)

# a snare lets a unit in the air or under the ground pass, and one that can't move already
static func snaggable(e: Sim.Unit) -> bool:
	return not e.dead and not e.flying and not (e.dugT > 0) and not (e.stunT > 0) and not (e.frozenT > 0)

# the enemies on the ground that stepped in a snare: it hurts the nearest one and holds it (Wide snares: up to 3 around it), and is
# gone. The last boss, a Titan and whoever is immune to stuns are hurt, not held. lo and hi: each team's ends on the lane
static func springSnares(st: Dictionary, lo: Array, hi: Array) -> void:
	var r: float = Sim.C("snareR")
	var i := 0
	while i < st.snares.size():
		var s: Dictionary = st.snares[i]
		i += 1
		if hi[s.foe] < s.pos - r or lo[s.foe] > s.pos + r: continue
		var best = null
		var bd := r
		var strip := Sim.stripAt(st, s.lat)
		for e in st.bySide[s.foe]:
			if absf(e.pos - s.pos) > r or not snaggable(e) or e.strip != strip: continue
			var d := Sim.hyp(e.pos - s.pos, e.lat - s.lat)
			if d < bd or (d == bd and best == null):
				bd = d; best = e
		if best == null: continue
		i -= 1
		st.snares.remove_at(i)
		var hit := [best]
		if s.wide:
			for e in Sim.nearestN(st, s.foe, s, Sim.C("snareWideR"), 1000, best):
				if hit.size() < int(Sim.C("splashCap")) and snaggable(e): hit.append(e)
		for e in hit:
			var held: bool = not e.lord and not e.trUnstoppable and not Sim.truthy(e.traits.get("titan"))
			if held: Sim.stun(e, Sim.C("snareHold"))
			Sim.ab(st, "snap", s.by, e, Sim.C("snareHold") if held else 0.35, {"on": e.id, "b": Sim.pt(s)})
			Sim.dealDamage(st, s.by, e, s.dmg, s.by.dt, {})

# Shadowstep: the hit does nothing, and the unit stands behind whoever struck it, or, when that was the tower or somebody it can't strike,
# behind the nearest enemy near it. For a moment nobody can aim at it. Not while it can't move. False when it stays where it is and is hit
static func blink(st: Dictionary, u: Sim.Unit, by) -> bool:
	if u.stunT > 0 or u.frozenT > 0 or u.dragT > 0: return false
	var air := Sim.canHitAir(u)
	var to: Sim.Unit = by if by != null and not by.dead and by.side != u.side and by.strip == u.strip and Sim.aimable(by, air) else null
	if to == null:
		var bd := Sim.C("sight")
		for e: Sim.Unit in st.bySide[1 - u.side]:
			if e.dead or e.strip != u.strip or not Sim.aimable(e, air): continue
			var d := Sim.dist(e, u)
			if d < bd: bd = d; to = e
	u.blinkCd = float(u.traits.blink)
	step_behind(st, u, to)
	return true

# stands behind this enemy, whom it strikes next, and nobody can aim at it for a moment
static func step_behind(st: Dictionary, u: Sim.Unit, to: Sim.Unit, how := "blink") -> void:
	var from := Sim.pt(u)
	if to != null:
		var dir := 1 if u.side == 0 else -1
		u.pos = clampf(to.pos + dir * minf(u.rng, u.rad + to.rad) * 0.9, 0, st.laneLen)
		u.lat = to.lat
		u.tg = to; u.tt = Sim.C("blinkHold")
		var px = st.get("posIndex")
		if px != null: px.moved(u)
	u.vanishT = maxf(u.vanishT, Sim.C("blinkHide"))
	if how != "": Sim.ab(st, how, u, from, 0.35, {"b": Sim.pt(u)})

# Shadowstep, once a round: as soon as the lines have met, behind the nearest enemy that fights from the back line, one that no other
# Nightblade is on if there is one. It keeps the step until there is somebody to go for, and fights on like any other until then
static func sneak(st: Dictionary, u: Sim.Unit) -> void:
	var best: Sim.Unit = null
	var bd := INF
	for e: Sim.Unit in st.bySide[1 - u.side]:
		if e.dead or e.strip != u.strip or not e.kind in ["ranged", "caster", "siege"] or not Sim.aimable(e, false): continue
		var d := Sim.dist(e, u)
		if d > Sim.C("sneakR"): continue
		if st.bySide[u.side].any(func(o): return o != u and o.trSneak and not o.dead and o.tg == e): d += Sim.C("sneakR")
		if d < bd: bd = d; best = e
	if best == null: return
	u.sneakOn = false; u.behind = true
	var from := Sim.pt(u)
	step_behind(st, u, best, "blink" if not u.traits.has("wings") else "")
	if u.traits.has("wings"):   # Kaelith leaps, and whoever he lands beside burns
		for e in Sim.nearestN(st, 1 - u.side, u, float(u.traits.wings.r), int(Sim.C("splashCap")), null): Sim.setBurn(e, u, 3, u.dmg * float(u.traits.wings.dps))
		Sim.ab(st, "wings", u, from, 0.6, {"b": Sim.pt(u), "r": float(u.traits.wings.r)})

# Tunnel: near the enemy front line, once the lines have met, a Burrowback digs in and comes up behind it. True while it is underground.
static func tunnel(st: Dictionary, u: Sim.Unit, front: Array, met: bool, dt: float) -> bool:
	var dir = 1 if u.side == 0 else -1
	if u.dugT > 0:
		u.dugT -= dt
		var k = minf(1, 1 - u.dugT / Sim.C("digTime"))
		u.pos = u.digA + (u.digB - u.digA) * maxf(0, k)
		if u.dugT > 0: return true
		u.dugT = 0; u.tg = null; u.tt = 0
		u.sight = maxf(u.sight, Sim.C("sight") + 2 * Sim.C("digPast"))   # two that dig in at once come up further apart than they look: each turns back for the other
		Sim.ab(st, "surface", u, u, 0.5)
		if Sim.truthy(u.traits.get("packed")): u.shield = maxf(u.shield, u.maxHp * float(u.traits.packed))
		if Sim.truthy(u.traits.get("caveIn")):
			for e in Sim.nearestN(st, 1 - u.side, u, 3, int(Sim.C("splashCap")), null): Sim.stun(e, float(u.traits.caveIn))
		return false
	var ef = front[1 - u.side]
	if u.dug or not met or ef == null or (ef - u.pos) * dir < 0 or (ef - u.pos) * dir > Sim.C("digNear"): return false
	u.dug = true
	u.dugT = Sim.C("digTime")
	u.digA = u.pos
	u.digB = maxf(0, minf(st.laneLen, ef + Sim.C("digPast") * dir))
	Sim.ab(st, "dig", u, u, 0.4)
	return true

# Chain hook: once the lines have met, a Fallen Lancer throws his chain at the strongest enemy in reach that fights from behind (ranged,
# caster or siege) and drags it to stand before him. He keeps the hook until there is one, and gets it back each round.
# Never bosses, whoever can't be stunned, flyers or anyone he couldn't aim at; no one twice at once, nor twice in a round.
static func hookable(st: Dictionary, u: Sim.Unit, e: Sim.Unit) -> bool:
	return not e.dead and e.kind != "melee" and e.kind != "flying" and not e.flying and not e.lord and not e.trUnstoppable and not (e.dragT > 0) and e.dragged != st.round and Sim.aimable(e, false)

static func hook(st: Dictionary, u: Sim.Unit) -> void:
	var dir := 1 if u.side == 0 else -1
	var r := Sim.C("hookR")
	var best: Sim.Unit = null
	var bs := 0.0
	for e in st.bySide[1 - u.side]:
		var d: float = (e.pos - u.pos) * dir
		if d < Sim.C("hookMin") or d > r or e.strip != u.strip or not hookable(st, u, e) or Sim.dist(e, u) > r: continue
		var s: float = e.hp * e.dmg / e.ivl   # the strongest: its health times its damage a second
		if s > bs:   # a tie: the one that came first
			bs = s; best = e
	if best == null: return
	u.hookOn = false
	u.cloaked = false
	if Sim.truthy(u.traits.get("ironChains")): u.shield = maxf(u.shield, u.maxHp * float(u.traits.ironChains))
	u.pull = best
	best.dragBy = u
	best.dragT = Sim.C("hookAir") + Sim.C("hookTime")
	best.dragOn = false
	best.dragged = st.round
	Sim.ab(st, "hook", u, u, Sim.C("hookAir") + Sim.C("hookTime") + 0.15, {"b": Sim.pt(best), "to": best.id, "air": Sim.C("hookAir")})

static func unhook(e: Sim.Unit) -> void:
	e.dragT = 0.0; e.dragBy = null; e.dragOn = false; e.dragTo = -1.0

# one step of whoever a chain is after. True while it is dragged: then it can do nothing else. It gets free when the Lancer falls
static func drag(st: Dictionary, e: Sim.Unit, dt: float) -> bool:
	var u: Sim.Unit = e.dragBy
	if u == null or u.dead:
		unhook(e)
		return false
	e.dragT -= dt
	var T := Sim.C("hookTime")
	if e.dragT > T: return false   # the chain is still on its way
	if not e.dragOn:
		e.dragOn = true
		e.dragA = e.pos; e.dragB = e.lat
	var k := clampf(1 - e.dragT / T, 0, 1)
	var grasped := e.dragTo >= 0   # Nereza's tentacles: straight up the lane, and she goes on with what she does
	var to: float = e.dragTo if grasped else u.pos + (1 if u.side == 0 else -1) * (u.rng - 0.1)   # just within his reach
	e.pos = clampf(e.dragA + (to - e.dragA) * k, 0, st.laneLen)
	if not grasped: e.lat = e.dragB + (u.lat - e.dragB) * k
	if e.dragT > 1e-6: return true
	var from := {"pos": e.dragA, "lat": e.dragB}
	unhook(e)
	e.tg = null; e.tt = 0
	if grasped: return true
	u.pull = null
	u.tg = e; u.tt = Sim.C("hookHold")   # he goes for it, whoever stands nearer
	if Sim.truthy(u.traits.get("hardLanding")): Sim.dealDamage(st, u, e, u.dmg * (1 + float(u.traits.hardLanding)), u.dt, {})
	Sim.ab(st, "hooked", u, e, 0.4, {"b": from})
	return true

# Trample: small enemies under its feet (up to the splash cap) are slowed; the first time it tramples each one, Frozen hooves and Crushing hooves act
static func trample(st: Dictionary, u: Sim.Unit) -> void:
	var hit = []
	for e in st.bySide[1 - u.side]:
		if not e.dead and e.strip == u.strip and not (e.dugT > 0) and Sim.small(u, e):
			var d = Sim.dist(e, u)
			if d <= u.rad + e.rad + 0.6: hit.append([d, e])
	if hit.is_empty(): return
	u.trampT = 0.5
	for x in Sim.ssort(hit, func(a, b): return a[0] - b[0]).slice(0, int(Sim.C("splashCap"))):
		var e: Sim.Unit = x[1]
		Sim.applySlow(e, Sim.C("trampleSlow"), 1 - Sim.C("chillSlow"))
		if u.met.has(e.id): continue
		u.met[e.id] = true
		if Sim.truthy(u.traits.get("frostHoof")): Sim.freeze(e, float(u.traits.frostHoof))
		if Sim.truthy(u.traits.get("crush")): Sim.dealDamage(st, u, e, u.dmg * float(u.traits.crush), u.dt, {})
	Sim.ab(st, "trample", u, u, 0.5, {"r": u.rad + 1})
