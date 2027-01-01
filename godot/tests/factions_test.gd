# Beastkin and Automata (Evan, 2026-12-22): both faction bonuses and all twelve abilities do what their cards say. And every
# faction and element: four different buildings make its bonus stronger as well as army-wide.
extends "res://godot/tests/test.gd"

var C: Dictionary
var st: Dictionary
var s: Sim.SideState
var bs: Array   # the buildings battle() placed

func run() -> bool:
	C = GD.CFG
	_bonuses()
	_at_four()
	_masterwork()
	_overclock()
	_beastkin()
	_automata()
	_at_the_tower()
	_shatter()
	return true

# a battle with an empty enemy base and all tiles open; put: [[id, x, y, level, path], ...], a repeated id being one more copy of it
func battle(put: Array, player := {}) -> void:
	var ids := Run.battleDefs(put.map(func(p): return {"id": p[0], "faction": GD.DEF[p[0]].faction, "element": GD.DEF[p[0]].element})).map(func(d): return d.id)
	st = Sim.newBattle(ids, Sim.rollEnemy(3), {"player": player})
	s = st.sides[0]
	s.gold = 1e7
	open_all(s)
	var foe: Sim.SideState = st.sides[1]
	foe.placed = []; foe.cells = {}; foe.loadout = []; foe.gold = 0; foe.counts = {}; foe.levels = {}
	bs = []
	for i in put.size():
		var p: Array = put[i]
		var b = Sim.place(st, 0, ids[i], p[1], p[2])
		if b == null: b = Sim.place(st, 0, ids[i], p[1], p[2], 1)
		ok(b != null, "room for %s at %d,%d" % [ids[i], p[1], p[2]])
		if p.size() > 3: b.level = p[3]
		if p.size() > 4: b.path = p[4]
		bs.append(b)

# one unit put straight on the lane, which stands still, takes 100,000 damage and deals none unless told otherwise
func unit(side: int, o: Dictionary) -> Sim.Unit:
	var u := Sim.makeUnit(st, side, {"name": "Dummy", "kind": o.get("kind", "melee"), "hp": o.get("hp", 1e5), "dmg": o.get("dmg", 0.0), "ivl": o.get("ivl", 1.0), "rng": o.get("rng", 2.5),
		"spd": 0.0, "dt": "Slashing", "at": o.get("at", "Medium"), "rad": 0.8, "traits": {}}, o.pos, null, null, null, false, 0.0)
	u.cd = 0
	return u

# what makes a unit hit harder counts against the enemy tower as it does against units (critic pass 25: Trophies did nothing there)
func _at_the_tower() -> void:
	battle([["o_shadow", 2, 2, 4, "A"]])
	var u: Sim.Unit = field(1, 50.0)[0]
	var foe := unit(1, {"pos": 52.0})
	var both := func() -> Array: return [Sim.towerBlow(st, u).d, Sim.blow(st, u, foe).m]
	var was: Array = both.call()
	s.trophies = 10
	var now: Array = both.call()
	ok(near(now[0] / was[0], 1 + 10 * GD.DEF.o_shadow.paths.A.v) and near(now[0] / was[0], now[1] / was[1]), "Trophies: ten kills, +50%% on the tower too: %s, %s" % [was, now])

# Shatter: the fifth slow freezes, and never makes a longer freeze shorter
func _shatter() -> void:
	battle([["u_shadow", 2, 2]])
	s.levels = {"Frost": 6}
	var u := unit(0, {"pos": 50.0}); var e := unit(1, {"pos": 52.0})
	for had in [0.0, 3.0]:
		e.frozenT = had
		for i in int(C.shatterStacks): Sim.applyChill(st, u, e)
		ok(near(e.frozenT, maxf(had, C.shatterTime)), "frozen for %s: %s after the fifth slow" % [had, e.frozenT])

# starts the round and keeps only the first k units of the first building, placed at pos
func field(k: int, pos: float) -> Array:
	Sim.startRound(st)
	st.units = st.units.filter(func(u): return u.src == bs[0].uid).slice(0, k)
	Sim.indexUnits(st)
	for i in st.units.size():
		var u: Sim.Unit = st.units[i]
		u.pos = pos
		u.lat = i * 1.7 - (k - 1) * 0.85
		u.cd = 0
	return st.units.duplicate()

# plays on for some seconds, or until something happens (true when it did)
func play(secs: float, until := Callable(), each := Callable()) -> bool:
	var t := 0.0
	while t < secs and st.phase == "combat":
		t += C.dt
		Sim.tick(st, float(C.dt))
		if each.is_valid(): each.call()
		if until.is_valid() and until.call(): return true
	return not until.is_valid()
func tick() -> void:
	Sim.tick(st, float(C.dt))
func saw(what: String) -> bool:
	return st.fx.any(func(f): return f.k == "ab" and f.a == what)
# every loss of health of a unit while the battle plays on
func blows(e: Sim.Unit, secs: float) -> Array:
	var d := []
	var h := [e.hp]
	play(secs, Callable(), func():
		if e.hp < h[0]:
			d.append(h[0] - e.hp)
			h[0] = e.hp)
	return d

func _bonuses() -> void:
	battle([["b_shadow", 2, 2], ["b_fire", 5, 5]])
	var b: Sim.Building = bs[0]
	var free := Sim.openAround(s, b)
	var base: float = b.def.unit.dmg
	ok(s.levels.get("Beastkin") == 2 and free > 0, "two Beastkin turn Open Range on")
	ok(near(Sim.effectiveSpec(s, b).dmg, base * (1 + minf(C.openCap, C.openStep * free))), "Open Range: %d empty tiles" % free)
	for k in s.unlocked.keys():
		if not s.cells.has(k): s.unlocked.erase(k)
	ok(Sim.openAround(s, b) == 0 and near(Sim.effectiveSpec(s, b).dmg, base), "Open Range: closed tiles do not count")
	battle([["b_shadow", 0, 0], ["h_earth", 4, 5]])
	ok(near(Sim.effectiveSpec(s, bs[0]).dmg, base), "no Open Range with one Beastkin")
	var far := func(lv):
		battle([["b_shadow", 2, 2]], {"tagBonus": {"Beastkin": lv}})
		st.round = 3
		var u: Sim.Unit = field(1, 10)[0]
		play(2)
		return u.pos - 10
	ok(near(far.call(5) / far.call(4), C.stampedeMult), "Stampede: twice as fast in round 3")
	battle([["a_earth", 0, 0], ["a_earth", 0, 2], ["a_earth", 0, 4]])
	var q = Sim.effectiveSpec(s, bs[0])
	var u: Dictionary = bs[0].def.unit
	ok(near(q.hp, u.hp * (1 + 3 * C.assembly)) and near(q.dmg, u.dmg * (1 + 3 * C.assembly)), "Assembly Line: three copies")
	battle([["a_earth", 0, 0], ["a_earth", 0, 2], ["a_earth", 0, 4], ["a_frost", 4, 4]])
	ok(s.counts.Automata == 4 and s.lv("Automata") == 4 and s.counts.Earth == 1 and s.counts.Frost == 1, "Automata copies count for the Automata alone: %s" % s.counts)
	ok(near(Sim.effectiveSpec(s, bs[0]).hp, u.hp * (1 + 3 * C.assembly4)) and near(Sim.effectiveSpec(s, bs[3]).hp, bs[3].def.unit.hp * (1 + C.assembly4)), "and three of one and one of another reach the bonus at 4")
	ok(Sim.tagCounts(range(8).map(func(_i): return GD.DEF.a_earth)).Automata == int(C.assemblyMost) and Sim.tagCounts(range(3).map(func(_i): return GD.DEF.h_fire)).Humans == 1, "up to six of one building, and nobody else's")
	# at 2 Elf units attack faster and walk as they did, at 4 all units do both
	var pace := func(id, lv, parley := false):
		battle([[id, 2, 2]])
		s.levels = {"Elves": lv}
		if parley: s.uniq["q_parley"] = bs[0]
		var e: Sim.Unit = field(1, 10)[0]
		e.cd = 100.0
		play(2)
		return [e.pos - 10, 100.0 - e.cd]
	for at in [["e_fire", 2, false, 1.0, C.swiftness], ["u_shadow", 2, false, 1.0, 1.0], ["u_shadow", 2, true, 1.0, C.swiftness], ["e_fire", 4, false, 1.0, C.swiftness4], ["u_shadow", 4, false, 1.0, C.swiftness4]]:
		var slow: Array = pace.call(at[0], 0)
		var fast: Array = pace.call(at[0], at[1], at[2])
		ok(near(fast[0] / slow[0], at[3]) and near(fast[1] / slow[1], at[4]), "Swiftness, %s: walks and attacks %s times as fast" % [str(at), [fast[0] / slow[0], fast[1] / slow[1]]])

# one build phase over: the round is fought to its end and the next one begins
func next_round() -> void:
	Sim.startRound(st)
	st.units.clear(); Sim.indexUnits(st)
	ok(play(float(C.roundTime) + 5, func(): return st.phase == "build"), "the round ends")

# Masterwork (6 Dwarves): the first upgrade each round is free, once, and only for six that fought the round before
func _masterwork() -> void:
	var six := {"tagBonus": {"Dwarves": 5}}   # with the one Dwarf building below, 6
	battle([["d_fire", 0, 0], ["u_shadow", 0, 4]], six)
	var d: Sim.Building = bs[0]
	var o: Sim.Building = bs[1]
	ok(s.lv("Dwarves") == 6 and Sim.upgradeCost(s, o) > 0, "nothing is free before six have fought")
	next_round()
	ok(Sim.upgradeCost(s, o) == 0 and Sim.upgradeCost(s, d) == 0, "the first upgrade is free, for any building")
	s.gold = 0.0
	var worth := Sim.sellValue(st, o, s)
	ok(Sim.upgrade(st, 0, o.uid) and o.level == 2 and s.gold == 0, "a free upgrade needs no gold")
	ok(Sim.sellValue(st, o, s) == worth, "and brings none back when the building is sold")
	ok(Sim.upgradeCost(s, o) > 0 and not Sim.upgrade(st, 0, o.uid), "the second one costs what it did")
	next_round()
	ok(Sim.upgradeCost(s, o) == 0, "free again the next round")
	ok(Sim.upgrade(st, 0, o.uid) and o.level == int(C.masterworkTo), "up to level %d" % int(C.masterworkTo))
	next_round()
	ok(Sim.upgradeCost(s, o) > 0 and Sim.upgradeCost(s, d) == 0, "past it, only the buildings under it")
	o.level = 2
	# a sixth Dwarf that comes and goes
	s.gold = 1e6
	Sim.sell(st, 0, d.uid)
	ok(Sim.upgradeCost(s, o) > 0, "with five Dwarves nothing is free")
	next_round()
	open_all(s)
	var again = Sim.place(st, 0, d.def.id, 0, 0)
	ok(again != null and s.lv("Dwarves") == 6 and Sim.upgradeCost(s, o) > 0, "a sixth placed just now brings no free upgrade")
	Sim.sell(st, 0, again.uid)
	next_round()
	ok(Sim.upgradeCost(s, o) > 0, "nor does it once it was sold again")

# Overclock (6 Automata): every overclockEvery rounds the building with the most put into it spawns twice, whatever its faction
func _overclock() -> void:
	var sent := func(at, round_n, put):
		battle(put, {"tagBonus": {"Automata": at}})
		st.round = round_n
		var over = Sim.overclocked(st, s)
		Sim.startRound(st)
		var n: Array = bs.map(func(x): return st.units.filter(func(u): return u.src == x.uid).size())
		ok(over == null or n[bs.find(over)] == 2 * int(Sim.effectiveSpec(s, over).n), "what it says spawns twice does")
		return n
	var put := [["a_earth", 0, 0], ["u_shadow", 0, 4, 3, "A"]]
	var every := int(Sim.C("overclockEvery"))
	var once: Array = sent.call(0, every, put)
	ok([1, every + 1, 2 * every + 1].all(func(r): return sent.call(5, r, put) == once), "no Overclock in other rounds")
	ok([every, 2 * every].all(func(r): return sent.call(5, r, put) == [once[0], 2 * once[1]]), "Overclock: the best building spawns twice every %d rounds, got %s for %s" % [every, sent.call(5, every, put), once])
	ok(sent.call(4, every, put) == once, "no Overclock with five Automata")

# the bonus at 4 against the bonus at 2, each worth what the numbers say
func _at_four() -> void:
	battle([["u_shadow", 2, 2]])
	var b: Sim.Building = bs[0]
	var unit4 := func(tag): s.levels = {tag: 4}; return Sim.effectiveSpec(s, b)
	s.levels = {}
	var plain = Sim.effectiveSpec(s, b)
	var price := Sim.upgradeCost(s, b)
	ok(near(unit4.call("Orcs").hp, plain.hp * (1 + C.warband4)) and near(unit4.call("Orcs").dmg, plain.dmg * (1 + C.warband4)), "Warband at 4")
	ok([4, 6].all(func(at): s.levels = {"Orcs": at}; return Sim.effectiveSpec(s, b).n == plain.n), "Warband spawns no more units")
	ok(near(unit4.call("Beastkin").dmg, plain.dmg * (1 + minf(C.openCap4, C.openStep4 * Sim.openAround(s, b)))), "Open Range at 4")
	s.levels = {"Dwarves": 4}
	ok(absf(Sim.upgradeCost(s, b) - price * C.masterCraft4) <= C.priceStep / 2.0, "Master Craft at 4")
	battle([["a_earth", 0, 0], ["a_earth", 0, 2]])
	s.levels = {"Automata": 4}
	ok(near(Sim.effectiveSpec(s, bs[0]).hp, bs[0].def.unit.hp * (1 + 2 * C.assembly4)), "Assembly Line at 4")
	# War Drums at 6: every 3rd round each building spawns 1 more, once a round even where a Moonwell makes it spawn again
	var sent := func(at, round_n, put): battle(put, {"tagBonus": {"Orcs": at}}); st.round = round_n; Sim.startRound(st); return bs.map(func(x): return st.units.filter(func(u): return u.src == x.uid).size())
	var two := [["u_shadow", 0, 0], ["o_light", 0, 4]]   # an Orc building of its own: the relics' 5 make it 6
	var n: Array = two.map(func(x): return int(GD.DEF[x[0]].unit.n))
	ok([1, 2, 4, 5].all(func(r): return sent.call(5, r, two) == n), "no War Drums in other rounds")
	ok([3, 6].all(func(r): return sent.call(5, r, two) == n.map(func(x): return x + int(C.warDrumsN))), "War Drums: 1 more from each building in rounds 3 and 6, got %s for %s" % [sent.call(5, 3, two), n])
	ok(sent.call(4, 3, two) == n, "no War Drums with five Orcs")
	var moon := [["o_light", 2, 0], ["e_light", 2, 2]] if GD.DEF.e_light.get("aura", {}) != null and GD.DEF.e_light.get("aura", {}).get("retrigger") else []
	ok(moon.size() == 2, "the Moonwell is where it was")
	if moon.size(): ok(sent.call(5, 3, moon)[0] - sent.call(5, 2, moon)[0] == int(C.warDrumsN), "a Moonwell doesn't add a second one")
	for lv in [2, 4]:
		var k := "4" if lv == 4 else ""
		var at := " at %d" % lv
		battle([["u_shadow", 2, 2]])
		s.levels = {"Earth": lv, "Humans": lv, "Light": lv, "Demons": lv, "Frost": lv, "Shadow": lv}
		field(0, 0)
		st.units.clear(); Sim.indexUnits(st)
		var u := Sim.makeUnit(st, 0, {"name": "Dummy", "kind": "melee", "hp": 1000.0, "dmg": 0.0, "ivl": 1.0, "rng": 2.5, "spd": 0.0, "dt": "Slashing", "at": "Medium", "traits": {}}, 50.0, null, "Earth", "Humans", false, 0.0)
		var e := unit(1, {"pos": 52.0})
		ok(near(u.shield, 1000 * C["stoneskin" + k]), "Stoneskin" + at)
		u.shield = 0
		Sim.dealDamage(st, null, u, 100, "Slashing", {})
		ok(near(1000 - u.hp, 100 * C["discipline" + k]), "Discipline" + at)
		u.sf = "Demons"
		ok(near(Sim.terror(st, e), C["terror" + k]), "Terror" + at)
		u.se = "Frost"
		Sim.applyChill(st, u, e)
		ok(near(1 - e.slowP, C["frostSlow" + k]), "Chill" + at)
		u.sf = "Light"
		Sim.dealDamage(st, null, u, 1e6, "Slashing", {})
		ok(not u.dead and near(u.invT, C["divineTime" + k]), "Divine Shield" + at)
		u.sf = "Shadow"
		var dodged := 0
		for i in 4000:
			u.hp = 1e9; u.invT = 0
			if Sim.dealDamage(st, null, u, 1, "Slashing", {"direct": true}) == 0: dodged += 1
		ok(absf(dodged / 4000.0 - C["evasion" + k]) < 0.03, "Evasion%s: %d of 4000 dodged" % [at, dodged])
	# Swiftness, by how soon it can strike again
	var far := func(lv):
		battle([["u_shadow", 2, 2]], {"tagBonus": {"Elves": lv}})
		var u: Sim.Unit = field(1, 10)[0]
		u.cd = 100.0
		play(2)
		return 100.0 - u.cd
	ok(near(far.call(4) / far.call(0), C.swiftness4), "Swiftness at 4")

func _beastkin() -> void:
	battle([["b_fire", 2, 2]])
	field(1, 40)
	var ember := func(): return st.zones.any(func(z): return z.get("ember", false))
	var e := unit(1, {"pos": 52.0})
	ok(play(3, ember) and e.pos == 52, "Ember trail: burning ground near an enemy")
	play(2)
	ok(e.hp < 1e5, "and it hurts")
	battle([["b_fire", 2, 2]])
	field(1, 10)
	play(2)
	ok(st.zones.is_empty(), "no trail with nobody near")
	battle([["b_fire", 2, 2, 4, "B"]])
	var u: Sim.Unit = field(1, 40)[0]
	unit(1, {"pos": 41.0, "dmg": 1e6})
	play(2, func(): return u.dead)
	ok(st.zones.any(func(z): return z.get("ember", false) and z.t > 2.5), "Last spark")

	battle([["b_frost", 1, 2]])
	u = field(1, 40)[0]
	e = unit(1, {"pos": 46.0, "hp": 100.0, "at": "Heavy"})
	var big := unit(1, {"pos": 60.0, "hp": 5000.0})
	ok(play(8, func(): return e.slowT > 0 or e.dead) and saw("trample"), "Trample slows a small enemy")
	play(9)
	ok(u.pos > 50 and u.pos < big.pos, "Rimehorn walks past it and stops at a big one, at %.1f" % u.pos)

	var each := func(k):
		battle([["b_storm", 2, 2]])
		field(k, 50)
		var t := unit(1, {"pos": 52.0, "at": "Heavy"})
		play(2)
		return (1e5 - t.hp) / k
	ok(each.call(4) > each.call(1) * 1.2, "Mob: four crows on one target hit harder each")

	battle([["b_earth", 2, 2]])
	u = field(1, 45)[0]
	e = unit(1, {"pos": 48.0, "dmg": 5.0})
	var back := unit(1, {"pos": 62.0, "kind": "ranged", "rng": 15.0, "dmg": 5.0, "ivl": 0.3})
	ok(play(4, func(): return u.dugT > 0) and saw("dig"), "Tunnel: digs in")
	var hp := u.hp
	play(1)
	ok(u.hp == hp, "nothing hurts it underground")
	ok(play(2, func(): return not (u.dugT > 0)) and u.pos > e.pos + 2 and saw("surface"), "comes up behind the front line")
	play(6)
	ok(back.hp < 1e5 and not (u.dugT > 0), "and goes for the back line, once")

	battle([["b_shadow", 2, 2]])
	field(1, 49)
	var d := blows(unit(1, {"pos": 50.0}), 3)
	ok(d.size() > 1 and near(d[0], d[1] * 2), "Pounce: the first hit is double: " + str(d.slice(0, 2)))
	battle([["b_shadow", 2, 2, 4, "A"]])
	u = field(1, 44)[0]
	unit(1, {"pos": 50.0})
	tick(); tick()
	ok(u.pos > 48, "Long leap")

	battle([["b_light", 3, 2], ["h_earth", 0, 2], ["e_shadow", 4, 2], ["e_shadow", 2, 4]])
	ok(near(Sim.effectiveSpec(s, bs[1]).hp, bs[1].def.unit.hp * (1 + 2 * bs[0].def.aura.pride)), "Pride counts two different spawners, copies once")

func _automata() -> void:
	battle([["a_fire", 2, 2]])
	var u: Sim.Unit = field(1, 50)[0]
	unit(1, {"pos": 52.0})
	play(1)
	ok(not u.melt, "no Meltdown at full health")
	u.hp = u.maxHp * 0.29
	tick()
	var h := u.hp
	play(1)
	ok(u.melt and u.hp < h, "Meltdown burns it")

	battle([["a_frost", 2, 2]])
	field(1, 40)
	var d := blows(unit(1, {"pos": 50.0}), 18)
	ok(d.size() > 13 and near(d[1] / d[0], 1.1) and near(d[12] / d[0], 2) and near(d[13] / d[0], 2), "Lock on: 10% a shot, up to 100%")

	for k in [2, 1]:
		battle([["a_storm", 2, 2]])
		field(k, 48)
		unit(1, {"pos": 52.0})
		var b := unit(1, {"pos": 56.0})
		play(1)
		ok((b.hp < 1e5) == (k == 2), "Relay: two drones, the hit jumps" if k == 2 else "one drone alone does not")

	battle([["a_earth", 2, 2]])
	var two := field(2, 50)
	for x in two: x.hp = 1.0
	unit(1, {"pos": 51.0, "dmg": 1000.0, "ivl": 0.2})
	ok(play(5, func(): return st.units.any(func(x): return x.reborn)), "Reassemble: one rises")
	var again: Array = st.units.filter(func(x): return x.reborn)
	ok(again.size() == 1 and again[0].maxHp == two[0].maxHp, "at full health")
	play(6, func(): return again[0].dead)
	play(1)
	ok(not st.units.any(func(x): return x.name == "Cobblekin") and st.rubble.is_empty(), "and only once")

	battle([["a_shadow", 1, 2], ["h_earth", 1, 5]])
	u = field(1, 44)[0]
	u.spd = 0
	var w := unit(0, {"pos": 48.0})
	unit(1, {"pos": 58.0, "kind": "ranged", "rng": 16.0, "dmg": 5.0})
	play(1)
	ok(w.hp == 1e5 and u.hp < u.maxHp, "Lure: the archer shoots the Decoy behind")

	battle([["a_light", 3, 3], ["h_earth", 0, 3]])
	Sim.startRound(st)
	var us: Array = st.units.filter(func(x): return x.src == bs[1].uid)
	ok(near(us[0].shield, us[0].maxHp * GD.DEF.a_light.aura.traits.charged) and us[1].shield == 0, "Charged shells: only the first unit")
