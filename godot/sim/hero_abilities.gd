# What the heroes learn (hero buildings: Sim.isHero), apart from what other units do too. Like abilities.gd: the same rules on order and speed.
extends RefCounted

const GD := preload("res://godot/sim/game_data.gd")
const Sim := preload("res://godot/sim/sim.gd")
const DragonTide := preload("res://godot/sim/dragon_tide.gd")

# those that come every so many seconds, once an enemy is near
const TIMED := ["barkGift", "blizzard", "inferno", "sunburst", "field", "moonmend", "grasp", "kraken"]

const ALL := TIMED + ["riposte", "vanish", "rechain", "rebirth", "rage", "trophyHunt", "undying", "deepFreeze", "fireDance", "combust", "flock", "lance", "rebuild"]

# whether this one is due.
static func due(st: Dictionary, u: Sim.Unit, key: String) -> bool:
	return Sim.truthy(u.traits.get(key)) and st.time >= u.ready.get(key, 0.0)

static func used(st: Dictionary, u: Sim.Unit, key: String) -> void: u.ready[key] = st.time + float(u.traits[key].every)

static func timed(st: Dictionary, u: Sim.Unit) -> void:
	var T: Dictionary = u.traits
	DragonTide.timed(st, u)
	# Living armor: the ally furthest ahead that hasn't as much of a shield already
	if due(st, u, "barkGift") and Sim.foeNear(st, u, u.rng + Sim.C("abNear")):
		var best: Sim.Unit = null
		var dir := 1 if u.side == 0 else -1
		for a: Sim.Unit in st.bySide[u.side]:
			if a.dead or a == u or a.flying or a.strip != u.strip or a.shield >= a.maxHp * float(T.barkGift.pct): continue
			if best == null or (a.pos - best.pos) * dir > 0: best = a
		if best != null:
			used(st, u, "barkGift")
			best.shield = best.maxHp * float(T.barkGift.pct)
			Sim.ab(st, "bark", u, best, 0.6, {"on": best.id, "b": Sim.pt(u)})
	# Blizzard: where most enemies stand together
	if due(st, u, "blizzard"):
		var z: Dictionary = T.blizzard
		var at := thickest(st, u, float(z.r))
		if at != null:
			used(st, u, "blizzard")
			st.zones.append({"by": u, "owner": u.owner, "foe": 1 - u.side, "pos": at.pos, "lat": at.lat, "r": float(z.r), "t": float(z.t), "dps": u.dmg * (1 + u.growth) * float(z.dps), "poison": false, "fxT": 0.0, "n": int(z.n), "slow": float(z.slow)})
			var ids := []
			if Sim.truthy(T.get("deepFreeze")):
				for e in Sim.nearestN(st, 1 - u.side, at, float(z.r), int(z.n), null):
					Sim.freeze(e, float(T.deepFreeze))
					ids.append(e.id)
			Sim.ab(st, "blizzard", u, Sim.pt(at), float(z.t), {"r": float(z.r), "ids": ids})
	# Inferno: a glaive for each of the nearest
	if due(st, u, "inferno"):
		var at := aimed(st, u, u.rng, int(T.inferno.n))
		if at.size() > 1:   # her own throw is enough for one
			used(st, u, "inferno")
			for e in at:
				var s := Sim.loose(st, u, u.owner, e, u.kind)
				s.blows.append({"m": 1 + u.growth, "lock": 0, "spear": false})
			Sim.ab(st, "inferno", u, u, 0.6, {"ids": at.map(func(e): return e.id)})
	if due(st, u, "sunburst"):
		var b: Dictionary = T.sunburst
		var hit := aimed(st, u, u.rng, int(b.n))
		if hit.size():
			used(st, u, "sunburst")
			var hurt := Sim.hurtNear(st, u).slice(0, int(b.n))
			Sim.ab(st, "sunburst", u, u, 0.7, {"ids": hit.map(func(e): return e.id), "heals": hurt.map(func(a): return a.id)})
			for a in hurt: Sim.healBy(st, u, a, u.dmg * float(b.mult))
			for e in hit:
				blind(e, float(b.blind))
				Sim.dealDamage(st, u, e, u.dmg * (1 + u.growth) * float(b.mult), u.dt, {})
	if due(st, u, "field") and Sim.foeNear(st, u, Sim.C("abNear")):
		used(st, u, "field")
		var give := u.maxHp * float(T.field.pct)
		Sim.near(st, u.side, u, Sim.C("devotionR"), func(a): if a != u: a.shield = maxf(a.shield, give))
		Sim.ab(st, "field", u, u, 0.8, {"r": Sim.C("devotionR")})

# it misses this share of its attacks for 3 seconds; a stronger blindness counts only while it lasts
static func blind(e: Sim.Unit, p: float) -> void:
	e.blindP = maxf(e.blindP if e.blindT > 0 else 0.0, p)
	e.blindT = 3

# the nearest enemies it can aim at within r
static func aimed(st: Dictionary, u: Sim.Unit, r: float, n: int) -> Array:
	var c := []
	var air := Sim.canHitAir(u)
	for e: Sim.Unit in st.bySide[1 - u.side]:
		if not e.dead and e.strip == u.strip and Sim.aimable(e, air):
			var d := Sim.dist(e, u)
			if d <= r: c.append([d, e])
	return Sim.ssort(c, func(a, b): return a[0] - b[0]).slice(0, n).map(func(x): return x[1])

# of the enemies in reach, the one with the most others round it (the nearest of those), or null
static func thickest(st: Dictionary, u: Sim.Unit, r: float) -> Sim.Unit:
	var best: Sim.Unit = null
	var most := 0
	for e: Sim.Unit in aimed(st, u, u.rng, 12):
		var n := Sim.nearestN(st, e.side, e, r, 12, null).size()
		if n > most: most = n; best = e
	return best

# Rage, Fire dance and whatever hastens it (DragonTide.hasten): seconds until its next attack
static func pace(u: Sim.Unit) -> float:
	var k := 1.0
	if Sim.truthy(u.traits.get("rage")): k += float(u.traits.rage) * (1 - u.hp / u.maxHp)
	if Sim.truthy(u.traits.get("fireDance")): k += minf(float(u.traits.fireDance.max), float(u.traits.fireDance.step) * u.ramp)
	if u.quickT > 0: k += u.quickP
	return u.ivl / k

# what its own kill gives it. b: its building, or null
static func killed(st: Dictionary, u: Sim.Unit, b) -> void:
	var T: Dictionary = u.traits
	if Sim.truthy(T.get("vanish")):
		Sim.healBy(st, u, u, u.maxHp * float(T.vanish.heal))
		u.vanishT = maxf(u.vanishT, float(T.vanish.t))
		Sim.ab(st, "vanish", u, u, float(T.vanish.t))
	if Sim.truthy(T.get("rechain")): u.sneakOn = true
	# Collector: its building keeps the count, so that he has it again when he comes back
	if Sim.truthy(T.get("trophyHunt")) and b != null and b.harvest * float(T.trophyHunt.step) < float(T.trophyHunt.max) - 1e-6:
		var was := hunted(T, b.harvest)
		b.harvest += 1
		var k := hunted(T, b.harvest) / was
		u.maxHp *= k; u.hp *= k; u.dmg *= k
		Sim.ab(st, "trophy", u, u, 0.6)

static func hunted(T: Dictionary, n: int) -> float: return 1 + minf(float(T.trophyHunt.max), float(T.trophyHunt.step) * n)

# whether it gets up again as it would fall: Rebuild, or Rebirth by a hero near it
static func upAgain(st: Dictionary, u: Sim.Unit) -> bool:
	if Sim.truthy(u.traits.get("rebuild")) and u.upRound != st.round:
		u.upRound = st.round
		_up(st, u, float(u.traits.rebuild), "rebuild", u)
		return true
	if u.summon or u.piece: return false
	for h: Sim.Unit in st.bySide[u.side]:
		if h.trHeroic and not h.dead and h != u and h.strip == u.strip and Sim.truthy(h.traits.get("rebirth")) and Sim.dist(h, u) <= float(h.traits.rebirth.r):
			if h.upRound != st.round: h.upRound = st.round; h.upN = 0
			if h.upN >= int(h.traits.rebirth.n): continue
			h.upN += 1
			_up(st, u, float(h.traits.rebirth.hp), "rebirth", h)
			return true
	return false

static func _up(st: Dictionary, u: Sim.Unit, share: float, how: String, by: Sim.Unit) -> void:
	u.hp = u.maxHp * share
	u.invT = 0.5
	u.burnT = 0; u.dotT = 0
	Sim.ab(st, how, by, u, 0.8, {"on": u.id, "b": Sim.pt(by)})

# Combustion: an enemy that dies burning bursts while she lives, which can set off the next one
static func combust(st: Dictionary, u: Sim.Unit) -> void:
	for h: Sim.Unit in st.bySide[1 - u.side]:
		if h.dead or not h.trHeroic or h.strip != u.strip or not Sim.truthy(h.traits.get("combust")): continue
		st.depth += 1
		Sim.ab(st, "blaze", u, u, 0.6, {"r": Sim.C("wildfireR")})
		for e in Sim.nearestN(st, u.side, u, Sim.C("wildfireR"), int(Sim.C("splashCap")), u): Sim.dealDamage(st, h, e, u.maxHp * float(h.traits.combust), "Magic", {})
		st.depth -= 1
		return
