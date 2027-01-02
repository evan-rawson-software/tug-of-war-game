# What the Dragonkin and the Tidefolk do (Evan, 2026-12-31: "Dragonkin and tide folk", "Dragon's Wrath", "Rising Tide"): their bonuses,
# abilities, commanders and unique buildings. Like abilities.gd: the same rules on order and speed as in sim.gd.
extends RefCounted

const GD := preload("res://godot/sim/game_data.gd")
const Sim := preload("res://godot/sim/sim.gd")
const HeroAbilities := preload("res://godot/sim/hero_abilities.gd")

# ---------- Dragon's Wrath ----------
# what a unit's own fury makes of its damage now: Dragon's Wrath (the more health it has lost, the more), King's wrath, Hot blood and Dragon form
static func fury(st: Dictionary, side: Sim.SideState, u: Sim.Unit) -> float:
	var m := 1.0
	var lost := clampf(1 - u.hp / u.maxHp, 0.0, 1.0)
	if lost > 0:
		if side.lv("Dragonkin") >= 2 and Sim.has(side, "Dragonkin", u): m += Sim.bonusC(side, "Dragonkin", "wrath") * lost
		if u.trFury:
			m *= 1 + Sim.num(u.traits.get("kingsWrath")) * lost
			if lost > 0.5: m *= 1 + Sim.num(u.traits.get("hotBlood"))
	if u.formRound == st.round and u.formRound: m *= float(u.traits.dragonForm.mult)
	return m

# As a round begins, the side's strongest unit that isn't one yet becomes a Dragon, for good: with 6 Dragonkin, and once more for Veyra
static func crowns(st: Dictionary, side: Sim.SideState) -> void:
	if side.lv("Dragonkin") >= 6 and crown(st, side, Sim.C("dragonK")): side.did("Dragonkin", 1)
	if Sim.cmdV(side, "dragon"): crown(st, side, 1 + Sim.cmdV(side, "dragon"))

static func crown(st: Dictionary, side: Sim.SideState, k: float) -> bool:
	var best: Sim.Unit = null
	var most := 0.0
	for u: Sim.Unit in st.units:
		if u.owner != side.idx or u.dead or u.dragon or u.lord or u.giant: continue
		var s := (u.hp + u.shield) * u.dmg / u.ivl
		if s > most: most = s; best = u
	if best == null: return false
	best.dragon = true
	best.dragonK = k
	best.maxHp *= k; best.hp *= k; best.shield *= k; best.dmg *= k
	best.vet *= k   # a hero stays one as he is renewed
	best.rad = maxf(best.rad, 1.5)
	Sim.ab(st, "dragon", best, best, 1.2)
	return true

# a unit was hurt and lives, below half its health: Hoardguard's shield and Kaelith's Dragon form, each once a round
static func cornered(st: Dictionary, u: Sim.Unit) -> void:
	var T: Dictionary = u.traits
	if u.guardRound == st.round: return
	if T.has("hoardShield"):
		u.guardRound = st.round
		u.shield += u.maxHp * float(T.hoardShield)
		var ids := []
		if Sim.truthy(T.get("hoardShare")):
			Sim.near(st, u.side, u, Sim.C("devotionR"), func(a):
				if a != u:
					a.shield = maxf(a.shield, a.maxHp * float(T.hoardShare))
					ids.append(a.id))
		Sim.ab(st, "hoard", u, u, 0.7, {"r": Sim.C("devotionR") if ids.size() else 0.0, "ids": ids})
	elif T.has("dragonForm"):
		u.guardRound = st.round
		u.formRound = st.round
		Sim.healBy(st, u, u, u.maxHp * float(T.dragonForm.heal))
		Sim.ab(st, "dragonform", u, u, 1.0)

# Pack fury: a fallen Kobold drives on those near it
static func packFury(st: Dictionary, u: Sim.Unit) -> void:
	var T: Dictionary = u.traits
	var ids := []
	Sim.near(st, u.side, u, Sim.C("pathR"), func(a):
		if a != u and a.traits.has("packFury"):
			hasten(a, float(T.packFury), Sim.C("furyTime"))
			if Sim.truthy(T.get("bloodFury")):
				a.riteP = maxf(a.riteP if a.riteT > 0 else 0.0, float(T.bloodFury))
				a.riteT = Sim.C("furyTime")
			ids.append(a.id))
	if ids.size(): Sim.ab(st, "fury", u, u, 0.5, {"ids": ids})

# this unit attacks faster by this share for so many seconds; a weaker one counts only once the stronger has worn off
static func hasten(u: Sim.Unit, p: float, secs: float) -> void:
	if u.quickT > 0 and p < u.quickP: return   # or it would make the stronger one last longer
	u.quickT = maxf(u.quickT, secs) if p == u.quickP else secs
	u.quickP = p
	u.trPace = true

# Thunderdrake: a flyer it strikes has to land, and walks and fights on the ground until it is over: everybody can reach it there
static func bringDown(st: Dictionary, u: Sim.Unit, e: Sim.Unit) -> void:
	if e.dead or e.kind != "flying" or e.trUnstoppable: return
	if e.flying:
		e.flying = false
		e.tt = 0.0
		if st.has("giant"):
			e.wall = Sim.walled(st, e)
			if e.wall >= 0: e.pos = Sim._bar(st, e, e.pos)   # it was over him: it lands on its own side
		if Sim.truthy(u.traits.get("crash")): Sim.stun(e, float(u.traits.crash))
		Sim.ab(st, "down", u, e, 0.5, {"on": e.id})
	e.downT = maxf(e.downT, float(u.traits.down))

# what a blow of u's that landed on tgt does besides (hitUnit). fresh: its first of the round
static func struck(st: Dictionary, u: Sim.Unit, tgt: Sim.Unit, b: Dictionary, base: float) -> void:
	var T: Dictionary = u.traits
	var cap := int(Sim.C("splashCap"))
	var at := Sim.pt(tgt)
	if u.sparked != st.round and (T.has("kindle") or T.has("dread")):
		u.sparked = st.round
		if T.has("kindle"):   # Hearth of Cinders
			for e in Sim.nearestN(st, tgt.side, at, Sim.C("kindleR"), cap, null): Sim.setBurn(e, u, float(T.kindle), u.dmg * Sim.C("kindleDps"))
			Sim.ab(st, "kindle", u, at, 0.5, {"r": Sim.C("kindleR")})
		if T.has("dread"):   # Abyssal Shrine
			Sim.stun(tgt, float(T.dread))
			if T.has("dreadVuln"): tgt.vulnT = maxf(tgt.vulnT, float(T.dreadVuln))
			if T.has("dreadBlind"): HeroAbilities.blind(tgt, float(T.dreadBlind))
			Sim.ab(st, "dread", u, at, 0.6, {"on": tgt.id})
	if T.has("down"): bringDown(st, u, tgt)
	if T.has("coldBreath"): Sim.applySlow(tgt, Sim.C("chillTime"), float(T.coldBreath))
	if T.has("glare") and b.has("first"): HeroAbilities.blind(tgt, float(T.glare))
	if T.has("boil") and u.nh % int(T.boil) == 0:   # Steamcaller: the whole blow for each of them
		var hit := Sim.nearestN(st, tgt.side, at, Sim.C("boilR"), cap - 1, tgt)
		if T.has("scald"):
			for e in hit + [tgt]: Sim.setBurn(e, u, float(T.scald), u.dmg * Sim.C("scaldDps"))
		for e in hit: Sim.dealDamage(st, u, e, base, u.dt, {})
		Sim.ab(st, "boil", u, at, 0.6, {"r": Sim.C("boilR")})
	if T.has("breath") and u.nh % int(T.breath.every) == 0:   # Kaelith
		for e in Sim.nearestN(st, tgt.side, at, float(T.breath.r), cap, null): Sim.setBurn(e, u, float(T.breath.t), u.dmg * float(T.breath.dps))
		Sim.ab(st, "breath", u, u, 0.7, {"b": at, "r": float(T.breath.r)})
	if T.has("sear"):   # The Golden Egg's Molten breath
		for e in Sim.nearestN(st, tgt.side, at, Sim.C("kindleR"), cap, null): Sim.setBurn(e, u, float(T.sear), u.dmg * Sim.C("searDps"))
	if T.has("tentacle"): Sim.ab(st, "tentacle", u, at, 0.4, {"r": float(T.splash.r)})

# whether any of the above is there to do, for setTraits
const STRUCK := ["kindle", "dread", "down", "coldBreath", "glare", "boil", "breath", "sear", "tentacle"]
const CORNERED := ["hoardShield", "dragonForm"]
const FURY := ["kingsWrath", "hotBlood"]

# ---------- Rising Tide ----------
# Every tideEvery seconds of a round (The Whirlpool: tideFast) a wave heals the side's units, at 6 it strikes every enemy as well
static func tide(st: Dictionary, side: Sim.SideState, dt: float) -> void:
	side.tideT += dt
	var pool = side.uniq.get("q_whirlpool")
	if side.tideT < Sim.C("tideFast" if pool != null else "tideEvery") - 1e-6: return
	side.tideT = 0.0
	st.fx.append({"k": "tide", "s": side.team, "o": side.idx, "t": 1.2, "strip": side.strip, "high": side.lv("Tidefolk") >= 6})
	washed(st, side, Sim.bonusC(side, "Tidefolk", "tide"), false, side.tagCount.Tidefolk)
	if pool != null and pool.path == "A":
		for e: Sim.Unit in st.bySide[1 - side.team]:
			if not e.dead and (side.strip < 0 or e.strip == side.strip): Sim.applySlow(e, 2.0, Sim.pathVal(pool))
	var strike := (Sim.C("tideDmg") if side.lv("Tidefolk") >= 6 else 0.0) + (0.0 if pool == null else Sim.pathVal(pool) if pool.path == "B" else Sim.C("whirl"))   # High tide, The Whirlpool, Riptide
	if strike:
		for e: Sim.Unit in st.bySide[1 - side.team].duplicate():
			if e.dead or (side.strip >= 0 and e.strip != side.strip): continue
			var left := e.hp + e.shield
			side.did("Tidefolk", minf(left, Sim.dealDamage(st, null, e, (minf(e.maxHp, Sim.C("tideLord") * side.grow) if e.lord or e.giant else e.maxHp) * strike, null, {"count": side.tagCount.Tidefolk})))

# a wave of the side's heals its units for this share of their health
static func washed(st: Dictionary, side: Sim.SideState, pct: float, all: bool, count: Sim.Building) -> void:
	for u: Sim.Unit in st.bySide[side.team]:
		if u.dead or u.owner != side.idx or not (all or Sim.has(side, "Tidefolk", u)): continue
		var x := u.maxHp * pct
		var got := minf(x, u.maxHp - u.hp)
		if got > 0:
			u.hp += got
			count.healed += got

# ---------- Oren Highwater ----------
# Once a round, in the middle of the fight, his wave throws every enemy back and heals his units
static func canWave(st: Dictionary, si: int) -> bool:
	var s: Sim.SideState = st.sides[si]
	return st.phase == "combat" and Sim.cmdV(s, "wave") > 0 and s.waveRound != st.round

static func wave(st: Dictionary, si: int) -> bool:
	if not canWave(st, si): return false
	var s: Sim.SideState = st.sides[si]
	s.waveRound = st.round
	var px = st.get("posIndex")
	var dir := 1 if s.team == 0 else -1
	for e: Sim.Unit in st.bySide[1 - s.team]:
		if e.dead or e.lord or e.giant or e.trUnstoppable or e.dugT > 0 or (s.strip >= 0 and e.strip != s.strip): continue
		e.pos = clampf(e.pos + dir * Sim.cmdV(s, "wave"), 0.0, st.laneLen)
		e.tg = null; e.tt = 0.0; e.wait = null
		if st.has("giant"): e.wall = Sim.walled(st, e)
		if px != null: px.moved(e)
		Sim.stun(e, Sim.cmdV(s, "waveStun"))
	washed(st, s, Sim.cmdV(s, "waveHeal"), true, s.restCount)
	for u: Sim.Unit in st.bySide[s.team]:
		if u.dead or u.owner != si or not u.traits.has("surge"): continue
		hasten(u, 1.0, float(u.traits.surge))
		if u.traits.has("surf"): u.shield = maxf(u.shield, u.maxHp * float(u.traits.surf))
		Sim.ab(st, "surge", u, u, 0.6)
	st.fx.append({"k": "wave", "s": s.team, "o": si, "t": 1.6, "strip": s.strip})
	Sim.logAct(st, si, ["wave", st.tickN])
	return true

# ---------- abilities on a timer (hero_abilities.gd timed) ----------
static func timed(st: Dictionary, u: Sim.Unit) -> void:
	var T: Dictionary = u.traits
	# Moonray: the most hurt allies near it
	if HeroAbilities.due(st, u, "moonmend"):
		var hurt := Sim.hurtNear(st, u).slice(0, int(T.moonmend.n))
		if hurt.size():
			HeroAbilities.used(st, u, "moonmend")
			for a in hurt:
				Sim.healBy(st, u, a, a.maxHp * float(T.moonmend.pct))
				if T.has("moonShell"): a.shield = maxf(a.shield, a.maxHp * float(T.moonShell))
				if T.has("moonHaste"): hasten(a, float(T.moonHaste), Sim.C("furyTime"))
			Sim.ab(st, "moonmend", u, u, 0.6, {"ids": hurt.map(func(a): return a.id)})
	# Nereza's Grasp: her tentacles drag enemies out of their back line
	if HeroAbilities.due(st, u, "grasp"):
		var got := []
		for e: Sim.Unit in st.bySide[1 - u.side]:
			if e.dead or e.strip != u.strip or e.lord or e.trUnstoppable or e.flying or e.dragT > 0 or not e.kind in ["ranged", "caster", "siege"] or not Sim.aimable(e, true): continue
			var d := Sim.dist(e, u)
			if d <= float(T.grasp.r): got.append([d, e])
		if got.size():
			HeroAbilities.used(st, u, "grasp")
			var dir := 1 if u.side == 0 else -1
			var ids := []
			for x in Sim.ssort(got, func(a, b): return a[0] - b[0]).slice(0, int(T.grasp.n)):
				var e: Sim.Unit = x[1]
				e.dragBy = u
				e.dragT = Sim.C("hookAir") + Sim.C("hookTime")
				e.dragOn = false
				e.dragTo = clampf(e.pos - dir * float(T.grasp.pull), 0.0, st.laneLen)
				if (e.dragTo - u.pos) * dir < u.rad + e.rad: e.dragTo = e.pos if (e.pos - u.pos) * dir < u.rad + e.rad else u.pos + dir * (u.rad + e.rad)   # never past her
				ids.append(e.id)
			Sim.ab(st, "grasp", u, u, 0.9, {"ids": ids})
	# Nereza's Kraken: the enemies with the most health, wherever they are
	if HeroAbilities.due(st, u, "kraken") and Sim.foeNear(st, u, u.rng + Sim.C("abNear")):
		var all := []
		for e: Sim.Unit in st.bySide[1 - u.side]:
			if not e.dead and e.strip == u.strip and Sim.aimable(e, true): all.append(e)
		if all.size():
			HeroAbilities.used(st, u, "kraken")
			var hit := Sim.ssort(all, func(a, b): return b.hp - a.hp).slice(0, int(T.kraken.n))
			Sim.ab(st, "kraken", u, u, 1.0, {"ids": hit.map(func(e): return e.id)})
			for e in hit:
				Sim.dealDamage(st, u, e, u.dmg * (1 + u.growth) * float(T.kraken.mult), u.dt, {})
				if not e.dead: Sim.stun(e, float(T.kraken.t))

# ---------- numbers that come from the base (effectiveSpec) ----------
static func baseStats(side: Sim.SideState, b: Sim.Building, s: Dictionary) -> void:
	var T: Dictionary = s.traits
	if T.has("hoard"):   # Coinwyrm: the gold in the base
		var k := 1 + minf(float(T.hoard) * Sim.C("hoardGold"), float(T.hoard) * spentIn(side) / 1000.0)
		s.hp *= k; s.dmg *= k
	if T.has("brood"):   # The Golden Egg: the other Dragonkin
		var n := side.placed.filter(func(o): return o != b and o.def.faction == "Dragonkin").size()
		var k := 1 + float(T.brood) * mini(int(Sim.C("broodMax")), n)
		s.hp *= k; s.dmg *= k

# the gold a side has put into the buildings in its base. An Echo's cost it nothing here: those count for their price
static func spentIn(side: Sim.SideState) -> float:
	var g := 0.0
	for o in side.placed: g += o.spent if o.spent > 0 else float(o.def.cost)
	return g
