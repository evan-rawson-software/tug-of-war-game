# The hero buildings (GD.HERO_BUILDINGS): one hero each, who learns an ability a level and never gets weaker, earns his levels as enemies die near
# him (hero_xp.gd) and keeps them, comes back each round and is never two; what each ability does, from both ends of the lane; and how they are offered: one of each a run, never to an enemy.
#   godot --headless --path . -s godot/tests/heroes_test.gd
extends "res://godot/tests/test.gd"

const HeroAbilities := preload("res://godot/sim/hero_abilities.gd")
var C: Dictionary
var st: Dictionary
var S := 0        # the hero's side
var saw := {}     # how often each ability event came

func run() -> bool:
	GD.ensure()
	C = GD.CFG
	_data()
	_building()
	_levels()
	for side in 2:
		S = side
		_corvin(); _brunna(); _linnea(); _drogath(); _morthen(); _ixara(); _saela(); _aurum()
	_offers()
	return true

# ---------- the data ----------
func _data() -> void:
	ok(GD.FACTIONS.all(func(f): return GD.HERO_BUILDINGS.filter(func(b): return b.faction == f).size() == 1), "one hero a faction")
	for b in GD.HERO_BUILDINGS:
		ok(b.rarity == "Gold" and int(b.unit.n) == 1 and b.abilities.size() == 5 and not b.has("paths"), b.id + ": Gold, one unit, five abilities, no paths")
		for a in b.abilities: ok(a.gives.size() > 0 and a.text.length() <= 75, "%s: %s gives something and says it in short" % [b.id, a.name])
		var side := Sim.newSide(0, [b.id])
		var was = null
		for L in range(1, 9):
			var s = Sim.effectiveSpec(side, _stub(b), L)
			if was != null: ok(s.hp >= was.hp and s.dmg >= was.dmg and s.ivl <= was.ivl and s.rng >= was.rng and s.spd >= was.spd, "%s: no level takes anything away" % b.id)
			ok(b.abilities.slice(0, L).all(func(a): return a.gives.keys().all(func(k): return s.traits.has(k))) and (L >= 5 or b.abilities[L].gives.keys().any(func(k): return not s.traits.has(k) or s.traits[k] != b.abilities[L].gives[k])), "%s knows %d abilities at level %d" % [b.id, mini(L, 5), L])
			was = s

func _stub(def: Dictionary) -> Sim.Building:
	var b := Sim.Building.new()
	b.uid = 1; b.def = def
	return b

# ---------- its building ----------
func _building() -> void:
	st = Sim.newBattle(["n_brunna", "o_earth"], Sim.rollEnemy(3), {})
	Sim.setBase(st, 1, {"b": []})
	st.sides[0].gold = 1e6
	Sim.setUnlocked(st.sides[0], 12)
	var at = _spot("n_brunna")
	var b: Sim.Building = Sim.place(st, 0, "n_brunna", at[0], at[1], at[2])
	ok(b != null, "placed")
	ok(not Sim.upgrade(st, 0, b.uid) and b.level == 1 and st.sides[0].gold > 9e5, "no gold buys him a level")
	Sim.startRound(st)
	var mine := func(): return st.units.filter(func(u): return u.hero and not u.dead)
	ok(mine.call().size() == 1 and mine.call()[0].bounty > 0, "one hero, who pays a bounty")
	var u: Sim.Unit = mine.call()[0]
	u.hp *= 0.3; var most := u.maxHp
	st.phase = "build"; st.round += 1
	b.level = 2; Sim.HeroXp.recorded(st.sides[0], b, 0)
	ok(not Sim.needsPath(b, 4), "no path to pick")
	Sim.startRound(st)
	ok(mine.call() == [u] and near(u.hp, u.maxHp) and u.maxHp > most and u.traits.has("chainN"), "whoever still stands isn't joined by another: he is healed, and knows what his building has learnt")
	Sim.spawnBuilding(st, 0, b, 0.0, true)
	ok(mine.call() == [u] and u.maxHp > most * 1.4, "one more time makes him stronger instead")
	var before := [u.maxHp, u.dmg]
	st.sides[0].rules.horn = 1; st.sides[0].towerHp = st.sides[0].towerMaxHp * 0.4
	Sim.blowHorns(st, st.laneLen)
	ok(near(u.maxHp, before[0] * 1.5) and near(u.dmg, before[1] * 1.5), "so does Last Horn, whose units come with half their health")
	Sim.kill(st, u, null, {})
	st.units = []; st.phase = "build"; st.round += 1
	Sim.startRound(st)
	ok(mine.call().size() == 1 and mine.call()[0] != u, "one who fell is back in the next round")

	# sold and placed again while he stands: still one, who learns with the new building
	u = mine.call()[0]
	st.phase = "build"; st.round += 1
	Sim.sell(st, 0, b.uid)
	b = Sim.place(st, 0, "n_brunna", at[0], at[1], at[2])
	Sim.startRound(st)
	ok(mine.call() == [u] and u.src == b.uid and Sim.heroOf(st, 0, b) == u, "his building sold and placed again sends no second one")

	# whatever would send one more of him makes him half as strong again, no more
	var war := func(ids: Array, rules: Dictionary, round_n := 1, levels := {}) -> Sim.Unit:
		for id in ids: Run.defForId(id)
		st = Sim.newBattle(ids, Sim.rollEnemy(3), {"player": {"rules": rules}})
		Sim.setBase(st, 1, {"b": []})
		st.sides[0].gold = 1e6
		for id in ids:
			var to = EnemyAi.aiSpot(st, GD.DEF[id], 0)
			var got: Sim.Building = Sim.place(st, 0, id, to.x, to.y, to.z)
			if round_n > 1: got.placedRound = 1
		st.round = round_n; st.sides[0].levels.merge(levels, true)
		Sim.startRound(st)
		ok(mine.call().size() == 1, "one hero: %s %s" % [ids, rules])
		return mine.call()[0]
	# and the Champion's Dais passes him by, for the strongest other building beside it, if there is one
	var alone: Sim.Unit = war.call(["n_brunna", "c_dais"], {})
	ok(not alone.champion and Sim.auraTouch(st.sides[0], st.sides[0].placed[1]).size() == 1 and Sim.champions(st.sides[0]).is_empty(), "a hero is no champion")
	st = Sim.newBattle(["n_brunna", "c_dais", "h_earth"], Sim.rollEnemy(3), {})
	st.sides[0].gold = 1e6
	var met := 0
	for x in int(C.gridW): for y in int(C.gridH): for t in 4:   # both beside one Dais
		if met or not Sim.canPlace(st.sides[0], GD.DEF.c_dais, x, y, t): continue
		var dais: Sim.Building = Sim.place(st, 0, "c_dais", x, y, t)
		for id in ["n_brunna", "h_earth"]: for p in int(C.gridW): for q in int(C.gridH): for r in 4:
			if st.sides[0].placed.any(func(o): return o.def.id == id) or not Sim.canPlace(st.sides[0], GD.DEF[id], p, q, r): continue
			var beside: Sim.Building = Sim.place(st, 0, id, p, q, r)
			if not beside in Sim.auraTouch(st.sides[0], dais): Sim.sell(st, 0, beside.uid)
		if st.sides[0].placed.size() == 3:
			met += 1
			ok(Sim.champions(st.sides[0]).keys().map(func(o): return o.def.id) == ["h_earth"], "the Dais takes the cheaper building beside the hero")
		else: for o in st.sides[0].placed.duplicate(): Sim.sell(st, 0, o.uid)
	ok(met == 1 and "(no Heroes)" in GD.DEF.c_dais.card.text, "a Dais beside both, and its text says so")

	# what the texts say of Heroes where an effect sends more units or copies some, played out: War Drums, Overclock, a Moonwell and the relics
	var half := "Heroes: +%d%% health and damage" % roundi(C.heroMore * 100)
	for x in [["War Drums", GD.BONUS_INFO.Orcs[3], {}, [], int(C.warDrumsEvery), {"Orcs": 6}], ["Overclock", GD.BONUS_INFO.Automata[3], {}, [], int(C.overclockEvery), {"Automata": 6}], ["a Moonwell", GD.DEF.e_light.card.text, {}, ["e_light"], 1, {}],
			["r_lone", "", {"lone": 1}, [], int(C.loneEvery), {}], ["r_bell", "", {"bell": 1}, [], 1, {}], ["r_conch", "", {"conch": 1}, [], 1, {}], ["r_egg", "", {"egg": 1}, [], 1, {}]]:
		var said: String = x[1] if x[1] != "" else Run.RELIC(x[0]).text
		var base: Sim.Unit = war.call(["n_brunna"], {}, x[4] + 1, x[5])   # with what else the bonus gives, in a round without the extra unit
		u = war.call(["n_brunna"] + x[3], x[2], x[4], x[5])
		var more: float = base.dmg * (1 + C.supportDmg if x[3].size() else 1.0)   # a Moonwell is an aura
		var plus: float = 1 + C.heroMore
		if x[0] == "r_egg": plus *= C.egg
		ok(near(u.maxHp, base.maxHp * plus) and near(u.dmg, more * plus), "%s: a hero has ×%.3f health, ×%.3f damage" % [x[0], u.maxHp / base.maxHp, u.dmg / more])
		ok(("Heroes: only %s%% less" % snappedf(100 * (1 - plus), 0.1) if x[0] == "r_egg" else half) in said, "%s says so: %s" % [x[0], said])
		if x[1] == "": ok("Heroes: " in Run.RELIC(x[0]).more, x[0] + ": in battle too")
	ok("living " + half in Run.RELIC("r_horn").text and "Living " + half in Run.RELIC("r_horn").more, "Last Horn: only he who still stands is stronger")
	# Weaver's Spindle gives him any trait beside him but Splitting
	for t in ["thorns", "splitting"]:
		u = war.call(["n_brunna", "h_earth#-#Humans#Earth###" + t], {"thread": 1})
		ok(Sim.neighbors(st.sides[0], st.sides[0].placed[0]).size() == 1 and u.traits.has(t) == (t == "thorns"), "the Spindle and %s: %s" % [t, u.traits.keys()])
	ok("(Heroes can't have Splitting)" in Run.RELIC("r_thread").text, "and it says so")
	# and a Casting Floor beside him spawns its own
	war.call(["n_brunna", "c_casting"], {})
	ok(Sim.neighbors(st.sides[0], st.sides[0].placed[0]).size() == 1 and Sim.recast(st.sides[0], st.sides[0].placed[1]) == null and "(no Heroes)" in GD.DEF.c_casting.card.text, "a Casting Floor doesn't copy him, and says so")
	# nobody tames one: Fenja, in the Glass Duel against her own deck
	for hero_ in [false, true]:
		st = Sim.newBattle(["h_earth"], Sim.rollEnemy(3), {"player": {"rules": {"commander": "fenja"}}})
		for s in st.sides: Sim.setBase(st, s.idx, {"b": []})
		Sim.startRound(st)
		var foe := Sim.makeUnit(st, 1, GD.DEF.n_brunna.unit, 50.0, 0, "Dwarves", "Storm", false)
		foe.hero = hero_; foe.bounty = 50
		Sim.kill(st, foe, Sim.makeUnit(st, 0, GD.DEF.h_earth.unit, 49.0, 0, "Humans", "Earth", false), {})
		ok(st.sides[0].catches.size() == (0 if hero_ else 1), "Fenja can tame %s" % ("no hero" if hero_ else "another unit"))

	# the shields one who arrives has come back each round for one who still stands, and don't pile up
	for x in [[["n_brunna", "a_light"], 0.4], [["n_brunna#-#Dwarves#Storm###shielded"], -1.0]]:
		u = war.call(x[0], {})
		var first := u.shield
		ok(first > 0 and (x[1] < 0 or near(first, u.maxHp * x[1])), "%s: he arrives with %s" % [x[0], first])
		for left in [0.0, first]:
			u.shield = left
			st.phase = "build"; st.round += 1
			Sim.startRound(st)
			ok(near(u.shield, first), "%s: again %s in the next round, with %s left: %s" % [x[0], first, left, u.shield])

# ---------- his levels ----------
func _levels() -> void:
	var X := Sim.HeroXp
	ok(range(1, 12).all(func(L): return X.level(X.needs(L)) == L and X.level(X.needs(L + 1) - 1) == L and X.needs(L + 1) - X.needs(L) >= X.needs(L) - X.needs(maxi(1, L - 1))), "each level takes as much experience as the last one or more")
	for side in 2:
		S = side
		for id in ["n_brunna", "n_linnea"]:
			battle()
			var s: Sim.SideState = st.sides[S]
			var b := _stub(GD.DEF[id]); s.placed.append(b); X.placed(s, b)
			var u := hero(id, 1); u.level = 1; u.src = b.uid; u.spd = 0.0001
			u.hp = u.maxHp * 0.5
			var hp := u.hp; var most := u.maxHp; var dmg := u.dmg
			var near_ := foe("melee", 46 + C.heroXpR - 1); near_.bounty = X.needs(2) - 1
			var far := foe("melee", 46 + C.heroXpR + 4); far.bounty = 500
			hurt(far, ally("melee", 46 + C.heroXpR + 2), 1e6)
			ok(X.of(s, b.def) == 0, "an enemy that dies far from him teaches him nothing")
			hurt(near_, null, 1e6)
			ok(X.of(s, b.def) == X.needs(2) - 1 and u.level == 1, "one near him its bounty, whoever killed it")
			hurt(foe("melee", 46 + C.heroXpR + 6), u, 1e6)
			ok(u.level == 2 and b.level == 2 and X.of(s, b.def) == X.needs(2) - 1 + C.heroXpLeast, "and his own kill counts from afar, a little even without a bounty")
			ok(u.maxHp > most and near(u.hp, hp + u.maxHp - most) and u.dmg > dmg, "a level gives the health it adds to what he has left, and damage")
			ok(GD.DEF[id].abilities[1].gives.keys().all(func(k): return u.traits.has(k)) and not GD.DEF[id].abilities[2].gives.keys().any(func(k): return u.traits.has(k)), "and the ability it teaches, at once")
			var spec = Sim.effectiveSpec(s, b); var one = Sim.effectiveSpec(s, b, 1)
			ok(near(u.maxHp / most, spec.hp / one.hp) and near(u.dmg / dmg, spec.dmg / one.dmg), "as strong as if he had come with it")
			var rich := foe("melee", 48); rich.bounty = X.needs(5) - X.of(s, b.def)
			hurt(rich, null, 1e6)
			ok(u.level == 5 and b.level == 5 and GD.DEF[id].abilities[4].gives.keys().all(func(k): return u.traits.has(k)), "several at once")
			hurt(u, null, 1e7)
			ok(u.dead, "he falls")
			hurt(foe("melee", 47), null, 1e6)
			ok(X.of(s, b.def) == X.needs(5), "and learns nothing while he is gone")
			Sim.spawnBuilding(st, S, b)
			var again: Sim.Unit = st.units.filter(func(x): return x.hero and not x.dead)[0]
			ok(again != u and again.level == 5 and again.traits.has(GD.DEF[id].abilities[4].gives.keys()[0]) and near(again.maxHp, Sim.effectiveSpec(s, b, 5).hp), "he comes back at the level he fell at")
	# what becomes of his building doesn't touch it: picked up, or sold and placed again; a head start counts as if he had earned it
	for lead in ["", "odrane"]:
		st = Sim.newBattle(["n_brunna"], Sim.rollEnemy(3), {"player": {"rules": {"commander": lead}}} if lead else {})
		var s: Sim.SideState = st.sides[0]
		s.gold = 1e6; Sim.setUnlocked(s, 12)
		var to = _spot("n_brunna"); var first := 1 + int(Sim.cmdV(s, "levels"))
		var b: Sim.Building = Sim.place(st, 0, "n_brunna", to[0], to[1], to[2])
		ok(b.level == first and X.of(s, b.def) == X.needs(first), "placed at level %d" % first)
		s.heroXp[Sim.base_id(b.def)] += X.needs(first + 2) - X.needs(first) + 5; b.level = first + 2
		Sim.lift(st, 0, b.uid); Sim.put(st, 0, b.uid, to[0], to[1], to[2])
		ok(b.level == first + 2, "picked up and put down at the same level")
		Sim.sell(st, 0, b.uid)
		b = Sim.place(st, 0, "n_brunna", to[0], to[1], to[2])
		ok(b.level == first + 2 and X.toward(s, b.def)[0] == 5, "sold and placed again: the hero he was")
		ok(Sim.newBattle(["n_brunna"], Sim.rollEnemy(3), {}).sides[0].heroXp.is_empty(), "every battle starts over")

func _spot(id: String):
	for y in int(C.gridH):
		for x in int(C.gridW):
			if Sim.canPlace(st.sides[0], GD.DEF[id], x, y, 0): return [x, y, 0]
	return null

# ---------- the abilities ----------
func battle() -> void:
	st = Sim.newBattle(["h_earth"], Sim.rollEnemy(3), {})
	for s in st.sides: Sim.setBase(st, s.idx, {"b": []})
	Sim.startRound(st)
	saw = {}

func at(x: float) -> float: return x if S == 0 else C.laneLen - x

func hero(id: String, L: int, x := 46.0, o := {}) -> Sim.Unit:
	var b: Dictionary = GD.DEF[id]
	var spec: Dictionary = b.unit.duplicate(true)
	for a in Sim.known(b, L): spec.traits.merge(a.gives, true)
	spec.merge(o, true)
	var u := Sim.makeUnit(st, S, spec, at(x), null, null, null, false, 0.0)
	u.hero = true
	if spec.traits.has("flock"): st.sides[S].flock = u
	return u

func other(mine: bool, kind: String, x: float, o := {}) -> Sim.Unit:
	var spec := {"name": "Test " + kind, "kind": kind, "hp": 1e4, "dmg": 1.0, "ivl": 1.0, "rng": 2.0, "spd": 0.0001, "dt": "Slashing", "at": "Medium", "rad": 1.0, "traits": o.get("traits", {})}
	for k in o: if spec.has(k): spec[k] = o[k]
	return Sim.makeUnit(st, S if mine else 1 - S, spec, at(x), null, null, null, false, o.get("lat", 0.0))
func foe(kind: String, x: float, o := {}) -> Sim.Unit: return other(false, kind, x, o)
func ally(kind: String, x: float, o := {}) -> Sim.Unit: return other(true, kind, x, o)

func play(secs: float, until := Callable()) -> bool:
	for i in roundi(secs / C.dt):
		if st.phase != "combat": break
		var old: Array = st.fx.duplicate()
		Sim.tick(st, C.dt)
		for f in st.fx: if f.k == "ab" and not old.any(func(o): return is_same(o, f)): saw[f.a] = saw.get(f.a, 0) + 1
		if until.is_valid() and until.call(): return true
	return false
func hurt(u: Sim.Unit, by, d: float) -> void: Sim.dealDamage(st, by, u, d, null, {})
func n(a: String) -> int: return saw.get(a, 0)

func _corvin() -> void:
	battle()
	var u := hero("n_corvin", 5, 46, {"dmg": 100.0})
	foe("melee", 49, {"lat": 3.0})
	var a := foe("ranged", 60, {"hp": 150.0}); var b := foe("ranged", 66, {"hp": 1e5})
	play(0.3)
	ok(u.tg == a and u.behind, "Shadowstep: to the back line")
	var hp := u.hp
	u.blinkCd = 0; u.riposte = false
	hurt(u, b, 50.0)
	ok(u.hp == hp and u.riposte, "a dodge readies Riposte")
	ok(near(Sim.blow(st, u, b).m, 3.0) and not u.riposte, "×3, once")
	u.hp = u.maxHp * 0.5
	Sim.dealDamage(st, u, a, 1e6, u.dt, {})
	ok(a.dead and near(u.hp, u.maxHp * 0.75) and u.vanishT > 1.4 and u.sneakOn, "a kill heals and hides him")
	play(0.2)
	ok(u.tg == b and absf(u.pos - b.pos) < 4, "Kill chain: on to the next")

func _brunna() -> void:
	battle()
	var u := hero("n_brunna", 1)
	var e := range(4).map(func(i): return foe("melee", 47.5 + i * 0.4, {"lat": 0.2 * i, "rad": 0.4}))
	play(12, func(): return n("clap4") > 0)
	ok(e.filter(func(x): return x.stunT > 0).size() == 3 and u.nh == 4, "Thunderclap: the 4th hit stuns three")
	battle()
	u = hero("n_brunna", 5)
	var weak := foe("melee", 48); var big := foe("ranged", 52, {"hp": 9e4})
	ok(play(3, func(): return big.hp < 9e4 and big.stunT > 0) and n("hammer") == 1 and weak != null, "Hammer throw: at the most health")
	Sim.stun(u, 5)
	ok(not (u.stunT > 0), "Unshakable")
	st.sides[1 - S].levels["Frost"] = 6
	for i in 2 * int(C.shatterStacks): Sim.applyChill(st, weak, u)
	ok(not (u.slowT > 0) and not (u.frozenT > 0), "Unshakable: nor do six Frost buildings freeze her")

func _linnea() -> void:
	battle()
	var u := hero("n_linnea", 5, 36)
	var front := ally("melee", 45, {"hp": 1000.0}); var back := ally("melee", 38, {"hp": 1000.0})
	foe("melee", 47)
	play(0.2)
	ok(front.shield > 240 and back.shield == 0, "Living armor: the front ally first")
	front.hp = 500; back.hp = 600
	play(3)
	ok(front.hp > 500 and back.hp > 600, "Mend and Bloom")
	var all := range(4).map(func(i): return ally("melee", 40, {"hp": 100.0, "lat": i - 1.5}))
	for a in all: hurt(a, null, 1e4)
	ok(all.filter(func(a): return not a.dead and near(a.hp, 50)).size() == 3 and n("rebirth") == 0, "Rebirth: the first three")
	u.upRound = 0
	hurt(u, null, 1e6)
	ok(u.dead, "never her")

func _drogath() -> void:
	battle()
	var u := hero("n_drogath", 5)
	var b := _stub(GD.DEF.n_drogath)
	st.sides[S].placed.append(b); u.src = b.uid
	ok(near(HeroAbilities.pace(u), u.ivl), "whole, he is as quick as ever")
	u.hp = u.maxHp * 0.5
	ok(near(HeroAbilities.pace(u), u.ivl / 1.3), "Rage: half of it at half his health")
	var dmg := u.dmg; var most := u.maxHp
	for i in 20: Sim.dealDamage(st, u, foe("melee", 48, {"hp": 1.0}), 1e4, u.dt, {})
	ok(absf(u.dmg / dmg - 1.6) < 1e-6 and absf(u.maxHp / most - 1.6) < 1e-6 and b.harvest == 15, "Collector: 4% a kill, up to 60%")
	ok(near(Sim.effectiveSpec(st.sides[S], b, 5).dmg / Sim.effectiveSpec(st.sides[S], _stub(b.def), 5).dmg, 1.6), "and he has it again when he comes back")
	hurt(u, null, 1e6); hurt(u, null, 1e6)
	ok(not u.dead and u.invT > 3.9, "Too angry to die")
	u.invT = 0
	hurt(u, null, 1e6)
	ok(u.dead, "once a round")

func _morthen() -> void:
	battle()
	var u := hero("n_morthen", 5)
	var e := range(3).map(func(i): return foe("melee", 58, {"lat": i - 1.0}))
	play(0.1)
	ok(n("blizzard") == 1 and st.zones.size() == 1 and e.all(func(x): return x.frozenT > 1.8), "Blizzard and Deep freeze")
	play(3)
	ok(e.all(func(x): return x.slowT > 0 and x.hp < 1e4) and n("blizzard") == 1, "it slows and hurts")
	Sim.dealDamage(st, u, e[0], 1e6, u.dt, {})
	ok(st.units.any(func(x): return x.side == S and x.summon), "Raise dead")

func _ixara() -> void:
	battle()
	var u := hero("n_ixara", 5, 46, {"hp": 1e5})
	var e := range(7).map(func(i): return foe("melee", 56, {"lat": i - 3.0}))
	play(1.0)
	ok(n("inferno") == 1 and e.filter(func(x): return x.burnT > 0).size() >= 6, "Inferno: six at once, all of them burn")
	play(14)
	ok(near(HeroAbilities.pace(u), u.ivl / 1.8), "Fire dance: to 80%")
	var a := foe("melee", 40, {"hp": 1000.0}); var b := foe("melee", 41, {"hp": 1000.0})
	Sim.setBurn(a, u, 3, 1)
	hurt(a, null, 1e6)
	ok(a.dead and b.hp < 850, "Combustion")

func _saela() -> void:
	battle()
	var u := hero("n_saela", 5)
	var e := foe("melee", 52); var pal := ally("melee", 50, {"hp": 100.0})
	pal.hp = 20
	play(0.1)
	e.blindT = 0; e.blindP = 0.6   # a stronger blindness that is over
	Sim.hitUnit(st, u, e)
	ok(near(e.blindP, 0.3) and e.blindT == 3, "Blinding light: 30%, whatever blinded it before")
	ok(n("sunburst") == 1 and e.hp < 1e4 and e.blindT > 0 and pal.hp > 40, "Sunburst")
	var wing := ally("flying", 45)
	ok(near(Sim.blow(st, wing, e).m, 1.2) and near(Sim.blow(st, pal, e).m, 1.0), "Lead the flock: flyers only")
	u.atk = 3
	ok(near(Sim.blow(st, u, e).m, 3.6), "Sun lance")
	hurt(u, null, 1e6)
	ok(near(Sim.blow(st, wing, e).m, 1.0), "nobody leads them once she has fallen")
	battle()
	hero("n_saela", 3)
	Sim.gateBreaks(st)
	ok(near(Sim.lead(st.sides[S]), 1.0), "nor once the last boss's gate has burst")

func _aurum() -> void:
	battle()
	var u := hero("n_aurum", 5)
	var pal := ally("ranged", 44); var e := foe("melee", 49); var gun := foe("ranged", 56, {"rng": 14.0, "dmg": 100.0})
	play(0.1)
	ok(e.tauntBy == u and absf(pal.shield - u.maxHp * 0.1) < 1e-6 and u.shield == 0, "Taunt, and Guardian field for the others")
	Sim.hitUnit(st, gun, u)
	ok(gun.hp < 1e4, "Mirror plating")
	hurt(u, null, 1e6)
	ok(not u.dead and near(u.hp, u.maxHp * 0.5), "Rebuild")
	u.invT = 0
	hurt(u, null, 1e6)
	ok(u.dead, "once a round")

# ---------- how they are offered ----------
func _offers() -> void:
	var gold := {false: 0, true: 0}; var all := 0
	for i in 400:
		var run := Run.newRun(5000 + i)
		if i % 2: run.pool.append({"id": "n_saela", "key": 900})
		var ids: Array = Run.drawBuildings(run, "elite")
		ok(not (i % 2 and ids.has("n_saela")), "one of each hero a run")
		for id in ids:
			all += 1
			if GD.DEF[id].rarity == "Gold": gold[Sim.isHero(GD.DEF[id])] += 1
		if i < 40:
			for row in run.map.floors:
				for nd in row: if nd.get("enemy") != null: ok(not nd.enemy.pool.any(func(id): return Sim.isHero(GD.DEF[id])), "enemies have none")
	var w: Dictionary = Run.CFG().eliteWeights
	var many := func(r: String) -> int: return GD.BUILDINGS.filter(func(b): return b.rarity == r).size()
	var share: float = w.Gold * many.call("Gold") / (w.Gold * many.call("Gold") + w.Silver * many.call("Silver") + w.Bronze * many.call("Bronze"))
	ok(absf(float(gold[false] + gold[true]) / all - share) < 0.05, "Gold comes as often as without them: %.2f, %.2f" % [float(gold[false] + gold[true]) / all, share])
	ok(gold[true] > gold[false] * 0.6 and gold[true] < gold[false] * 1.4, "about half of it are heroes: %s" % gold)
	var met := 0
	for i in 300:   # the Headsman's Purse: a Gold building beside the usual reward
		var run := Run.newRun(9000 + i)
		var n: Dictionary = run.map.floors[0][0]
		run.at = n.id; run.phase = "loadout"
		run.dare = {"id": "headsman", "stops": [n.id]}
		Run.finishBattle(run, true)
		if run.offer.buildings.any(Run.onlyOne): met += 1
		ok(run.offer.prize.size() == 3 and not run.offer.prize.any(func(p): return Run.onlyOne(p.id) and run.offer.buildings.has(p.id)), "no hero is both a prize and in the reward")
	ok(met > 5, "rewards with a hero in them: %d" % met)
	ok(Run.onlyOne("n_saela") and not Run.onlyOne("a_fire"), "nothing copies a hero")
