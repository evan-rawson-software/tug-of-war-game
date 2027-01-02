# Dragonkin and Tidefolk (Evan, 2026-12-31): their bonuses at 2, 4 and 6, every building's ability and paths, both heroes, and Veyra. For either
# side. Oren's wave has its own (wave_test.gd).
#   godot --headless --path . -s godot/tests/dragon_tide_test.gd
extends "res://godot/tests/test.gd"

const DT := preload("res://godot/sim/dragon_tide.gd")
const HeroAbilities := preload("res://godot/sim/hero_abilities.gd")
var C: Dictionary
var st: Dictionary
var S := 0

func run() -> bool:
	GD.ensure()
	C = GD.CFG
	for side in 2:
		S = side
		_wrath(); _dragon(); _depths()
		_dragonkin(); _tidefolk()
		_kaelith(); _nereza()
	_whirlpool()
	_bases()
	_egg()
	_veyra()
	return true

func battle() -> void:
	st = Sim.newBattle([], {"pool": [], "opening": [], "seed": 5}, {"echo": {"rounds": []}})
	st.phase = "combat"; st.t = 0.0

func at(p: float) -> float: return p if S == 0 else float(C.laneLen) - p
func fwd() -> float: return 1.0 if S == 0 else -1.0

# a unit of `mine` (or the enemy's), standing still, p metres from its own end of the lane; o: more of its numbers
func put(mine: bool, p: float, traits := {}, o := {}) -> Sim.Unit:
	var kind: String = o.get("kind", "melee")
	var u := Sim.makeUnit(st, S if mine else 1 - S, {"name": o.get("name", "Test"), "kind": kind, "hp": o.get("hp", 1000.0), "dmg": o.get("dmg", 10.0), "ivl": o.get("ivl", 1.0),
		"rng": o.get("rng", 2.5 if kind == "melee" else 12.0), "spd": 0.0, "dt": "Magic", "at": "Light", "rad": 0.8, "traits": traits.duplicate(true)}, at(p if mine else C.laneLen - p), null, o.get("sf"), null, false, o.get("lat", 0.0))
	u.cd = 1e9
	Sim.indexUnits(st); st.posIndex.load(st)
	return u

func unit_traits(id: String, path := "") -> Dictionary:
	var b := Sim.Building.new()
	b.uid = 1; b.def = GD.DEF[id]; b.level = 4
	if path != "": b.path = path
	return Sim.effectiveSpec(Sim.newSide(0, [id]), b).traits
func adjacent(id: String, path := "") -> Dictionary:   # what an aura gives
	var s := {"traits": GD.DEF[id].aura.traits.duplicate(), "hp": 1.0, "dmg": 1.0, "ivl": 1.0}
	if path != "": Sim.auraPath(s, id + path, float(GD.DEF[id].paths[path].v))
	return s.traits
func saw(what: String) -> bool: return st.fx.any(func(f): return f.k == "ab" and f.a == what)
func play(secs: float) -> void:
	for i in roundi(secs / 0.05): Sim.tick(st, 0.05)
func hurt(u: Sim.Unit, share: float) -> void: Sim.dealDamage(st, null, u, u.maxHp * share, null, {})
func dealt(u: Sim.Unit, e: Sim.Unit) -> float:   # one blow, landed
	var had := e.hp + e.shield
	Sim.hitUnit(st, u, e)
	return had - e.hp - e.shield

func _wrath() -> void:
	for lv in [2, 4]:
		battle()
		st.sides[S].levels = {"Dragonkin": lv}
		var own := put(true, 50, {}, {"sf": "Dragonkin"}); var other := put(true, 50, {}, {"lat": 2.0})
		var most: float = C.wrath if lv == 2 else C.wrath4
		var side: Sim.SideState = st.sides[S]
		ok(DT.fury(st, side, own) == 1.0, "Dragon's Wrath: nothing at full health")
		for u in [own, other]: u.hp = u.maxHp * 0.25
		ok(near(DT.fury(st, side, own), 1 + 0.75 * most), "at a quarter of its health three quarters of it, at %d" % lv)
		ok(near(DT.fury(st, side, other), 1.0 if lv == 2 else 1 + 0.75 * most), "others only at 4")
		var e := put(false, C.laneLen - 51)
		ok(near(dealt(own, e), 10 * (1 + 0.75 * most)), "a blow carries it")
		ok(near(Sim.towerBlow(st, own).d, 10 * C.structOther * (1 + 0.75 * most)), "and one at the tower")

func _dragon() -> void:
	battle()
	var side: Sim.SideState = st.sides[S]
	side.levels = {"Dragonkin": 6}
	var weak := put(true, 50); var strong := put(true, 50, {}, {"dmg": 30.0, "lat": 2.0})
	DT.crowns(st, side)
	ok(strong.dragon and not weak.dragon and near(strong.maxHp, 2000) and near(strong.hp, 2000) and near(strong.dmg, 60) and saw("dragon"), "Dragon form: the strongest, twice the health and damage")
	DT.crowns(st, side)
	ok(weak.dragon and near(strong.maxHp, 2000), "the next round another one, and never the same twice")
	_still_dragons(side)
	side.levels = {"Dragonkin": 4}
	var third := put(true, 50, {}, {"lat": -2.0})
	DT.crowns(st, side)
	ok(not third.dragon, "not at 4")

# one that comes back or leaves copies, and a tamed one: it is a Dragon already and has its health and damage, so it isn't made one again
func _still_dragons(side: Sim.SideState) -> void:
	var b := Sim.Building.new(); b.def = GD.DEF.q_lantern
	for how in ["lantern", "copy", "splitting", "tamed"]:
		for u in st.units: u.dead = true
		var u := put(true, 50, {how: 0.5} if how in ["copy", "splitting"] else {})
		DT.crowns(st, side)
		u.dead = true
		match how:
			"lantern": Sim.comeBack(st, u, b)
			"copy": Sim.copyOf(st, u)
			"splitting": Sim.split(st, u)
			"tamed": Sim._sendTamed(st, side, u, 1.0, -1)
		var now: Array = st.units.filter(func(x): return not x.dead)
		var was := now.map(func(x): return [x.maxHp, x.dmg])
		DT.crowns(st, side)
		ok(now.size() > 0 and now.all(func(x): return x.dragon) and now.all(func(x): return x.dragonK == Sim.C("dragonK")) and now.map(func(x): return [x.maxHp, x.dmg]) == was, "never twice: %s" % how)
	for u in st.units: u.dead = true

# Crushing Depths: what each hit adds, for good, up to the maximum; whose hits; and at 6 the Abyss, once
func _depths() -> void:
	for lv in [2, 4, 6]:
		battle()
		var side: Sim.SideState = st.sides[S]
		side.levels = {"Tidefolk": lv}
		var own := put(true, 20, {}, {"sf": "Tidefolk", "dmg": 100.0}); var other := put(true, 20, {}, {"lat": 2.0, "dmg": 100.0}); var e := put(false, 20, {}, {"hp": 1e5})
		var step: float = C.depth if lv == 2 else C.depth4; var most: float = C.depthMax if lv == 2 else C.depthMax4
		var first := dealt(own, e); var second := dealt(own, e)
		ok(near(second / first, 1 + step) and near(e.depth, 2 * step), "at %d each hit adds %.2f" % [lv, step])
		e.depth = 0.0; dealt(other, e)
		ok(near(e.depth, 0.0 if lv == 2 else step), "at %d %s" % [lv, "only its own units' hits" if lv == 2 else "every unit's"])
		Sim.dealDamage(st, own, e, 5.0, null, {"tick": true}); hurt(e, 0.01)
		ok(near(e.depth, 0.0 if lv == 2 else step), "burning and what no unit did add nothing")
		e.depth = 0.0; e.drowned = false; e.stunT = 0.0; st.fx.clear()
		for i in ceili(most / step) - 1: dealt(own, e)
		ok(e.stunT == 0, "no stun before the maximum")
		for i in 3: dealt(own, e)
		ok(near(e.depth, most), "never past the maximum: %.2f" % e.depth)
		ok((e.stunT > 0) == (lv == 6) and saw("abyss") == (lv == 6), "the Abyss only at 6")
		if lv == 6:
			ok(near(e.stunT, C.abyss) and side.big.get("Tidefolk", 0.0) == 1.0, "for its time, and counted")
			e.stunT = 0.0; dealt(own, e)
			ok(e.stunT == 0, "once for each enemy")
			var boss := put(false, 20, {"unstoppable": true}); boss.trUnstoppable = true
			for i in 6: dealt(own, boss)
			ok(boss.stunT == 0 and near(boss.depth, most), "whoever can't be stunned only takes more damage")

func _dragonkin() -> void:
	# Hearth of Cinders
	battle()
	var u := put(true, 50, adjacent("dr_fire")); var foes := range(5).map(func(i): return put(false, C.laneLen - 51, {}, {"lat": i * 0.5 - 1}))
	Sim.hitUnit(st, u, foes[2])
	ok(foes.filter(func(e): return near(e.burnT, 3) and near(e.burnDps, 10 * C.kindleDps)).size() == 3, "Kindle: three enemies burn")
	for e in foes: e.burnT = 0
	Sim.hitUnit(st, u, foes[2])
	ok(foes.all(func(e): return e.burnT == 0), "only by the first hit of a round")
	st.round += 1
	Sim.hitUnit(st, u, foes[2])
	ok(foes[2].burnT > 0, "and again in the next")
	ok(near(adjacent("dr_fire", "A").kindle, GD.DEF.dr_fire.paths.A.v), "Lasting fire")
	u = put(true, 50, adjacent("dr_fire", "B"))
	u.hp = 600; ok(DT.fury(st, st.sides[S], u) == 1.0, "Hot blood: not above half health")
	u.hp = 400; ok(near(DT.fury(st, st.sides[S], u), 1 + GD.DEF.dr_fire.paths.B.v), "below it")
	# Rimescale
	battle()
	u = put(true, 40, unit_traits("dr_frost", "A"), {"kind": "caster"})
	foes = [0, 1.5, 3, 4.5].map(func(d): return put(false, C.laneLen - 50 - d))
	Sim.hitUnit(st, u, foes[0])
	ok(foes.map(func(e): return e.hp < 1000) == [true, true, true, false], "Breath: the target and two behind it")
	ok(foes.map(func(e): return near(e.slowP, GD.DEF.dr_frost.paths.A.v)) == [true, true, true, false], "Frost breath slows them")
	u = put(true, 40, unit_traits("dr_frost", "B"), {"kind": "caster"})
	var e: Sim.Unit = foes[0]
	var was := dealt(u, foes[3]); foes[3].slowT = 1.0
	ok(near(dealt(u, foes[3]) / was, 1 + GD.DEF.dr_frost.paths.B.v), "Brittle: more to slowed ones")
	# Thunderdrake
	battle()
	u = put(true, 40, unit_traits("dr_storm", "A"), {"kind": "flying"}); e = put(false, C.laneLen - 45, {}, {"kind": "flying"})
	var foot := put(true, 44)
	ok(e.flying and not Sim.aimable(e, false), "in the air nobody on foot reaches it")
	Sim.hitUnit(st, u, e)
	ok(not e.flying and e.kind == "flying" and Sim.aimable(e, Sim.canHitAir(foot)) and near(e.downT, 3) and near(e.stunT, 1) and saw("down"), "Down to earth: it has to land, and Crash stuns it")
	play(2.9); ok(not e.flying, "for three seconds")
	play(0.3); ok(e.flying, "then it is up again")
	var free := put(false, C.laneLen - 45, {"unstoppable": true}, {"kind": "flying"})
	Sim.hitUnit(st, u, free); ok(free.flying, "not one that nothing stops")
	u = put(true, 40, unit_traits("dr_storm", "B"), {"kind": "flying"})
	var walker := put(false, C.laneLen - 45)
	ok(near(dealt(u, free) / dealt(u, walker), 1 + GD.DEF.dr_storm.paths.B.v), "Talons: more to flyers")
	# Hoardguard
	battle()
	u = put(true, 50, unit_traits("dr_earth", "B")); var pal := put(true, 52)
	hurt(u, 0.4); ok(u.shield == 0, "Golden scales: not above half health")
	hurt(u, 0.2); ok(near(u.shield, 400) and near(pal.shield, 1000 * GD.DEF.dr_earth.paths.B.v), "below it a shield, and Shared hoard for who stands near")
	u.shield = 0; hurt(u, 0.1); ok(u.shield == 0, "once a round")
	st.round += 1; hurt(u, 0.1); ok(near(u.shield, 400), "again in the next")
	# Kobold
	battle()
	u = put(true, 50, unit_traits("dr_shadow", "A"), {"name": "Kobold"}); pal = put(true, 51, unit_traits("dr_shadow", "A"), {"name": "Kobold"}); var stranger := put(true, 51, {}, {"lat": 1.0})
	hurt(u, 2)
	ok(u.dead and near(pal.quickT, C.furyTime) and near(HeroAbilities.pace(pal), 1 / 1.4) and near(pal.riteP, GD.DEF.dr_shadow.paths.A.v) and stranger.quickT == 0, "Pack fury: the Kobolds near it attack faster, and with Blood fury harder")
	play(C.furyTime + 0.1); ok(HeroAbilities.pace(pal) == pal.ivl, "for a while")
	ok(Sim.truthy(unit_traits("dr_shadow", "B").phoenix), "Play dead")
	# Sunspear
	battle()
	u = put(true, 40, unit_traits("dr_light"), {"kind": "ranged"}); e = put(false, C.laneLen - 50); var e2 := put(false, C.laneLen - 50, {}, {"lat": 2.0})
	ok(near(dealt(u, e), 20) and near(dealt(u, e), 10) and near(dealt(u, e2), 20), "First throw: twice the damage, for each enemy once")
	u = put(true, 40, unit_traits("dr_light", "B"), {"kind": "ranged"})
	Sim.hitUnit(st, u, e); ok(near(e.blindP, GD.DEF.dr_light.paths.B.v) and near(e.blindT, 3), "Glare")
	ok(near(unit_traits("dr_light", "A").firstThrow, 3), "Blazing spear: three times")

func _tidefolk() -> void:
	battle()
	var u := put(true, 40, unit_traits("t_fire", "A"), {"kind": "caster"}); var foes := range(4).map(func(i): return put(false, C.laneLen - 50, {}, {"lat": i - 1.5}))
	for i in 3: Sim.hitUnit(st, u, foes[1])
	ok(foes.filter(func(e): return e.hp < 1000).size() == 1, "Scald: three hits on one")
	Sim.hitUnit(st, u, foes[1])
	ok(foes.filter(func(e): return e.hp < 1000).size() == 3 and foes.filter(func(e): return e.burnT > 0).size() == 3, "the fourth hits three, and Burning steam burns them")
	ok(unit_traits("t_fire", "B").boil == 3, "High pressure")
	# Icefin
	battle()
	u = put(true, 40, unit_traits("t_frost", "A")); put(true, 58); put(false, C.laneLen - 60)
	var bow := put(false, C.laneLen - 70, {}, {"kind": "ranged", "hp": 10.0})
	Sim.tick(st, 0.05)
	ok(absf(u.pos - bow.pos) <= u.rng and u.tg == bow, "Cold ambush: behind the back line")
	u.vanishT = 0
	bow.hp = 1000; bow.maxHp = 1000
	Sim.hitUnit(st, u, bow)
	ok(near(bow.frozenT, 1) and not Sim.aimable(u, true), "the first hit freezes, and nobody can aim at it for a second")
	u.vanishT = 0; bow.hp = 1
	Sim.hitUnit(st, u, bow)
	ok(bow.dead and near(u.vanishT, 1.5), "Slip away: out of sight after a kill")
	ok(near(unit_traits("t_frost", "B").frostbite, 2), "Deep cold")
	# Harpoon Cannon
	battle()
	u = put(true, 40, unit_traits("t_storm", "A"), {"kind": "siege", "rng": 20.0})
	foes = [0, 2, 4, 5].map(func(d): return put(false, C.laneLen - 55 - d))
	Sim.hitUnit(st, u, foes[0])
	ok(foes.map(func(e): return e.hp < 1000) == [true, true, true, false] and foes[0].dotT > 0, "Skewer: two more behind the target, and Barbs")
	ok(not Sim.canHitAir(u), "it can't hit flyers")
	u = put(true, 40, unit_traits("t_storm", "B"), {"kind": "siege"})
	var blows := range(3).map(func(_i): return Sim.towerBlow(st, u).d)
	ok(near(blows[2] / blows[0], 3), "Hull breaker: every third shot at the tower")
	# Shellback
	battle()
	u = put(true, 50, unit_traits("t_earth", "B"))
	bow = put(false, C.laneLen - 60, {}, {"kind": "ranged"}); var axe := put(false, C.laneLen - 51)
	ok(near(dealt(bow, u) / dealt(axe, u), 0.6), "Shell: less from ranged units")
	u.hp = 500; Sim.indexUnits(st); play(1); ok(absf(u.hp - 530) < 2, "Regrowth: %s" % u.hp)
	ok(near(unit_traits("t_earth", "A").shortCircuit, 1), "Crushing claws")
	# Abyssal Shrine
	battle()
	u = put(true, 50, adjacent("t_shadow", "A").merged(adjacent("t_shadow", "B"))); var e := put(false, C.laneLen - 51)
	Sim.hitUnit(st, u, e)
	ok(near(e.stunT, 1) and near(e.vulnT, 3) and near(e.blindP, 0.3) and saw("dread"), "Dread: the first hit stuns, with both paths' marks")
	e.stunT = 0; Sim.hitUnit(st, u, e); ok(e.stunT == 0, "only the first of the round")
	# Moonray
	battle()
	u = put(true, 50, unit_traits("t_light", "A").merged(unit_traits("t_light", "B")), {"kind": "flying"}); u.trAbility = true
	var pals := range(4).map(func(i): return put(true, 48 + i, {}, {"lat": 2.0}))
	for i in 4: pals[i].hp = 500 + 100 * i
	put(false, C.laneLen - 58)
	Sim.tick(st, 0.05)
	ok(near(pals[0].hp, 580) and near(pals[2].hp, 780) and near(pals[3].hp, 800), "Moon tide: the three most hurt")
	ok(near(pals[0].shield, 100) and near(pals[0].quickP, 0.15) and pals[3].quickT == 0, "Moonshell and Moonrise with it")
	play(3.8); ok(near(pals[0].hp, 580), "not before its time")
	play(0.3); ok(near(pals[0].hp, 660), "every four seconds")

func hero(id: String, L: int) -> Dictionary:
	var t := {}
	for a in GD.DEF[id].abilities.slice(0, L): t.merge(a.gives, true)
	return t.duplicate(true)

func _kaelith() -> void:
	battle()
	var u := put(true, 50, hero("n_kaelith", 5)); var foes := range(4).map(func(i): return put(false, C.laneLen - 52, {}, {"lat": i - 1.5}))
	for i in 2: Sim.hitUnit(st, u, foes[1])
	ok(foes.all(func(e): return e.burnT == 0), "Fire breath: not yet")
	Sim.hitUnit(st, u, foes[1]); ok(foes.filter(func(e): return e.burnT > 0).size() == 3 and saw("breath"), "every third hit burns three")
	u.hp = 600; ok(near(DT.fury(st, st.sides[S], u), 1.2), "King's wrath")
	Sim.hitUnit(st, foes[3], u); ok(foes.all(func(e): return e.burnT > 0), "Burning scales: who strikes him burns")
	u.hp = 450; hurt(u, 0.05)
	ok(near(u.hp, 900) and u.formRound == st.round and near(DT.fury(st, st.sides[S], u), 1.5 * 1.05) and saw("dragonform"), "Dragon form: healed, and half as much damage again")
	hurt(u, 0.6); ok(u.hp < 400, "once a round")
	st.round += 1; u.hp = u.maxHp; ok(near(DT.fury(st, st.sides[S], u), 1), "and over with it")
	battle()
	u = put(true, 40, hero("n_kaelith", 4)); put(true, 58); put(false, C.laneLen - 60)
	var bow := put(false, C.laneLen - 70, {}, {"kind": "ranged"})
	Sim.tick(st, 0.05)
	ok(absf(u.pos - bow.pos) <= u.rng and bow.burnT > 0 and saw("wings"), "Wings: he leaps to the back line, and it burns")

func _nereza() -> void:
	battle()
	var u := put(true, 45, hero("n_nereza", 5), {"kind": "caster"})
	var front := put(false, C.laneLen - 52)
	var bows := range(4).map(func(i): return put(false, C.laneLen - 66, {}, {"kind": "ranged", "lat": i - 1.5}))
	Sim.tick(st, 0.05)
	ok(bows.filter(func(e): return e.dragBy == u).size() == 3 and saw("grasp"), "Grasp: three of the back line")
	ok(front.dragT == 0 and saw("kraken") and [front, bows[0], bows[1], bows[2], bows[3]].filter(func(e): return e.hp < 1000 and e.stunT > 0).size() == 5, "Kraken: five enemies, struck and stunned")
	play(0.8)
	ok(bows.filter(func(e): return absf(absf(e.pos - at(66)) - 12) < 1).size() == 3 and bows.all(func(e): return (e.pos - u.pos) * fwd() > 0), "pulled twelve metres, never past her: %s" % str(bows.map(func(e): return absf(e.pos - at(66)))))
	battle()
	u = put(true, 45, hero("n_nereza", 3), {"kind": "caster"}); front = put(false, C.laneLen - 52); var by := put(false, C.laneLen - 52, {}, {"lat": 1.5})
	for i in 3: Sim.hitUnit(st, u, front)
	ok(by.hp < 1000 and front.stunT == 0 and near(front.blindP, 0.25), "Tentacles and Ink cloud")
	Sim.hitUnit(st, u, front); ok(near(front.stunT, 1), "Drag under: every fourth hit")

func _whirlpool() -> void:
	S = 0
	for path in ["", "A", "B"]:
		battle()
		var side: Sim.SideState = st.sides[0]
		side.levels = {"Tidefolk": 4}
		var b := Sim.Building.new(); b.def = GD.DEF.q_whirlpool; b.level = 4; b.path = path if path != "" else null
		side.uniq = {"q_whirlpool": b}
		var me := put(true, 20); var e := put(false, 20, {}, {"hp": 1e6}); var beside := [put(false, 20, {}, {"lat": 1.0}), put(false, 20, {}, {"lat": -1.0}), put(false, 20, {}, {"lat": 2.0})]
		dealt(me, e)
		ok(near(e.depth, C.depth4 * (3 if path == "B" else 2)), "The Whirlpool: each hit counts %s" % ("3 times" if path == "B" else "twice"))
		ok(beside.filter(func(x): return near(x.depth, 2 * C.depth4)).size() == (2 if path == "A" else 0) and beside.all(func(x): return x.hp == x.maxHp), "Flood: for two nearby as well")
		for i in 9: dealt(me, e)
		ok(e.depth > 2 * C.depthMax4, "and there is no maximum: %.2f" % e.depth)

# what counts the base: Coinwyrm Nest and The Golden Egg
func _bases() -> void:
	st = Sim.newBattle(["c_nest", "q_egg", "dr_shadow", "dr_light", "h_earth"], Sim.rollEnemy(3), {})
	var s: Sim.SideState = st.sides[0]
	s.gold = 1e6; open_all(s)
	var nest: Sim.Building = Sim.place(st, 0, "c_nest", 0, 0)
	var u: Dictionary = nest.def.unit
	ok(near(Sim.effectiveSpec(s, nest).hp, u.hp * (1 + 0.05 * 0.75)), "Hoard: its own price counts")
	var egg: Sim.Building = Sim.place(st, 0, "q_egg", 6, 0)
	Sim.place(st, 0, "dr_shadow", 3, 0); Sim.place(st, 0, "dr_light", 0, 3); Sim.place(st, 0, "h_earth", 3, 3)
	var gold := DT.spentIn(s)
	ok(gold == 750 + 500 * 4 and near(Sim.effectiveSpec(s, nest).dmg, u.dmg * (1 + 0.05 * gold / 1000)), "and every other's")
	nest.spent = 1e5; ok(near(Sim.effectiveSpec(s, nest).dmg, u.dmg * 1.6), "up to 60%")
	ok(near(Sim.effectiveSpec(s, egg).hp, egg.def.unit.hp * 1.3), "The Golden Egg: three other Dragonkin")
	for r in range(1, 9):
		st.round = r
		ok(Sim.sleeps(st, egg) == (r not in [4, 6, 8]) and Sim.hatches(egg.def, r) == [4, 4, 4, 4, 6, 6, 8, 8][r - 1], "a Dragon every second round from the fourth on (%d)" % r)

# the rounds The Golden Egg sends a Dragon in, whatever else says when buildings spawn
func _egg() -> void:
	for rule in ["", "conch"]:
		ok(_dragons(["q_egg", "h_earth"], {rule: 1} if rule != "" else {}) == [[4, 1], [6, 1], [8, 1]], "a Dragon in rounds 4, 6 and 8, %s" % ("with Tidecaller's Conch too" if rule != "" else "one each"))
	ok(_dragons(["q_egg", "c_casting"], {"commander": "pell"}) == [[4, 1], [6, 1], [8, 1]], "a Casting Floor beside it makes no Dragons")

# [round, how many Dragons come] over eight rounds of a base with these side by side
func _dragons(ids: Array, rules: Dictionary) -> Array:
	st = Sim.newBattle(ids, {"pool": [], "opening": [], "seed": 5}, {"player": {"rules": rules}, "echo": {"rounds": []}})
	st.sides[0].gold = 1e6; open_all(st.sides[0])
	for i in ids.size(): Sim.place(st, 0, ids[i], i, 0)
	var out := []
	while st.round < 9:
		Sim.startRound(st)
		var n: int = st.units.filter(func(u): return u.name == "Dragon").size()
		if n: out.append([st.round, n])
		st.units.clear(); Sim.indexUnits(st)
		Sim.endRound(st)
	return out

func _veyra() -> void:
	for who in ["", "veyra"]:
		st = Sim.newBattle(["dr_shadow"], Sim.rollEnemy(3), {"player": {"rules": {"commander": who} if who != "" else {}}})
		var s: Sim.SideState = st.sides[0]
		s.gold = 1e5; open_all(s)
		var b: Sim.Building = Sim.place(st, 0, "dr_shadow", 2, 2)
		Sim.upgrade(st, 0, b.uid)
		st.round += 1
		ok(Sim.sellValue(st, b, s) == floorf(b.spent * C.sellLater), "sold a round later, by %s" % (who if who != "" else "nobody"))
		var had := s.gold; var worth := b.spent
		Sim.sell(st, 0, b.uid)
		ok(s.gold == had + floorf(worth * C.sellLater), "and paid out")
		if who == "": continue
		var full := Sim.towerPower(st, s)
		ok(near(full, C.towerDmg - 15), "her tower shoots softer")
		s.towerHp = s.towerMaxHp / 3
		ok(near(Sim.towerPower(st, s), full + 30), "and harder as it falls")
