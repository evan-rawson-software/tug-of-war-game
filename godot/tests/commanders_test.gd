# The ten commanders (RUN.COMMANDERS): each one's passive, tower, base and building with both its paths, how they meet the battle
# twists, the dares, markets, co-op and the enemy, and that a run saved without one still plays.
extends "res://godot/tests/test.gd"

const DT := preload("res://godot/sim/dragon_tide.gd")
const TagCounts := preload("res://godot/ui/core/tag_counts.gd")

const Tower := preload("res://godot/battle/battle_tower.gd")
const Value := preload("res://godot/bots/value_bot.gd")

var st: Dictionary
var you: Sim.SideState

func run() -> bool:
	return _data() and _bases() and _heroes_fit() and _magra() and _muster() and _odrane() and _dais() and _ilvane() and _spire() and _hadrum() and _cradle() and _ysolt() and _grave() and _pell() and _casting() and _offers() and _ozrith() and _chimera() and _fenja() and _pen() and _veyra() and _oren() and _pier() and _team() and _runs() and _markets() and _counts()

func battle(who, ids: Array, opts := {}) -> void:
	st = Sim.newBattle(ids, Sim.rollEnemy(5), opts.merged({"player": {"rules": {"commander": who} if who != null else {}}}))
	you = st.sides[0]
	you.gold = 1e6

func put(id: String) -> Sim.Building:
	var at = spot(you, GD.DEF[id])
	return Sim.place(st, 0, id, at[0], at[1], at[2])

func to_level(b: Sim.Building, level: int, path := "A") -> void:
	while b.level < level: Sim.upgrade(st, 0, b.uid, path)

# fights the round and stops both armies' damage from ending the battle
func fight() -> void:
	Sim.startRound(st)
	while st.phase == "combat":
		Sim.tick(st, 0.05)
		for s in st.sides: s.towerHp = s.towerMaxHp
	you.gold = 1e6

func to_round(n: int) -> void:
	while st.round < n: fight()

func dummy(side: int, pos: float, hp := 1e6) -> Sim.Unit:
	return Sim.makeUnit(st, side, {"name": "Dummy", "kind": "melee", "hp": hp, "dmg": 0.0, "ivl": 1.0, "rng": 2.5, "spd": 0.0, "dt": "Slashing", "at": "Light", "traits": {}}, pos, 0, null, null, false, 0.0)

func _data() -> bool:
	ok(GD.RUN.COMMANDERS.map(func(c): return c.id) == ["magra", "odrane", "ilvane", "hadrum", "ysolt", "pell", "ozrith", "fenja", "veyra", "oren"], "ten commanders")
	for c in GD.RUN.COMMANDERS:
		var d: Dictionary = GD.DEF[c.building]
		ok(d.commander == c.id and not GD.BUILDINGS.any(func(b): return b.id == d.id), d.name + " is hers or his, and in no other list")
		ok(d.paths.size() == 2, d.name + " has two paths")
	for s in 200:
		var e := Sim.rollEnemy(s)
		ok(e.pool.all(func(id): return GD.DEF[id].get("commander") == null) if e.has("pool") else true, "no enemy brings one")
	return true

func _bases() -> bool:
	for c in GD.RUN.COMMANDERS:
		battle(c.id, ["h_fire"])
		var g := Sim.gridOf(you)
		var seen := {}
		for t in g[0] + g[1]: seen[t] = true
		ok(seen.size() == g[0].size() + g[1].size() and g[0].size() >= 12, c.id + ": each tile once")
		ok(you.unlocked.size() == g[0].size(), c.id + ": round 1 opens the first tiles")
		ok(spot(you, GD.DEF[c.building]) != null, c.id + ": the own building fits from the start")
		Sim.setUnlocked(you, 99)
		ok(you.unlocked.size() == g[0].size(), c.id + ": it never grows")
		ok(c.baseText.ends_with(" %d tiles." % g[0].size()), c.id + ": the card says how many tiles")
		ok(g[1].size() >= int(Sim.C("stakesTiles")), c.id + ": Surveyor's Stakes has tiles to open")
		ok(st.sides[1].cmd == null and st.sides[1].unlocked.size() != 0, "the enemy has the usual base")
		battle(c.id, ["h_fire"], {"twists": ["tight"]})
		ok(you.unlocked.size() == int(st.twists.tight.start) or you.unlocked.size() == GD.grid_for(int(st.twists.tight.start))[0].size(), c.id + ": Tight Quarters is as tight as ever")
		for s in 12:
			st = Sim.newBattle(["h_fire"], Sim.rollEnemy(s), {"seed": s, "twists": ["ley"], "player": {"rules": {"commander": c.id}}})
			Sim.setUnlocked(st.sides[0], 99)
			var row := int(st.twists.ley.row)
			ok(st.sides[0].unlocked.keys().any(func(t): return t.y == row), "%s reaches the glowing row %d" % [c.id, row])
	return true

# every building of the game, the heroes' too, has a place on every base, also in Tight Quarters; a hero with the commander's own beside it
func _heroes_fit() -> bool:
	for tw in [[], ["tight"], ["ley"]]:
		for c in [null] + GD.RUN.COMMANDERS:
			var who = null if c == null else c.id
			battle(who, ["h_fire"], {"twists": tw})
			for d in GD.BUILDINGS + GD.UNIQUE_BUILDINGS + GD.HERO_BUILDINGS:
				ok(spot(you, d) != null, "%s fits %s's base %s" % [d.name, who, tw])
			if c == null: continue
			put(c.building)
			for d in GD.HERO_BUILDINGS: ok(spot(you, d) != null, "%s fits beside %s, %s" % [d.name, GD.DEF[c.building].name, tw])
	return true

func _magra() -> bool:
	var v: Dictionary = GD.commander("magra").v
	battle(null, ["h_fire", "d_frost", "de_fire"])
	var usual := put("d_frost")
	ok(absf(Sim.upgradeCost(you, usual) * float(v.upgrades) - Sim.upgradeCost(_side("magra"), usual)) <= 1, "upgrades cost her more")
	battle("magra", ["h_fire", "d_frost", "de_fire"])
	ok(Sim.cost(you, GD.DEF.h_fire) == float(GD.DEF.h_fire.cost), "every building costs its price")
	ok(Sim.towerPower(st, you) == Sim.C("towerDmg") - 15, "her tower starts weak")
	var b := put("h_fire")
	var u: Dictionary = Sim.effectiveSpec(you, b)
	ok(near(u.hp, GD.DEF.h_fire.unit.hp * (1 + v.army)) and near(u.dmg, GD.DEF.h_fire.unit.dmg * (1 + v.army)), "one building: 3%% more health and damage: %s" % u.hp)
	open_all(you)
	var far: Sim.Building = null   # apart, so that the aura only counts as a building
	for y in int(Sim.C("gridH")): for x in int(Sim.C("gridW")):
		if far != null or not Sim.canPlace(you, GD.DEF.de_fire, x, y, 0): continue
		far = Sim.place(st, 0, "de_fire", x, y, 0)
		if Sim.has_same(Sim.auraTouch(you, far), b): Sim.sell(st, 0, far.uid); far = null
	put("d_frost")
	ok(far != null and you.placed.size() == 3 and near(Sim.effectiveSpec(you, b).hp / GD.DEF.h_fire.unit.hp, 1 + 3 * v.army), "three, an aura too: 9%%: %s" % Sim.effectiveSpec(you, b).hp)
	ok(Sim.towerPower(st, you) == Sim.C("towerDmg") - 15 + 9, "and her tower gains 3 for each")
	Sim.sell(st, 0, far.uid)
	ok(near(Sim.effectiveSpec(you, b).hp / GD.DEF.h_fire.unit.hp, 1 + 2 * v.army), "sold, it no longer counts")
	return true

func _side(who: String) -> Sim.SideState:
	return Sim.newBattle(["d_frost"], Sim.rollEnemy(5), {"player": {"rules": {"commander": who}}}).sides[0]

func _muster() -> bool:
	battle("magra", ["c_muster", "h_fire", "d_frost", "h_earth", "u_fire", "o_fire"])
	open_all(you)
	var m := put("c_muster")
	ok(Sim.effectiveSpec(you, m).n == 1, "alone it sends one")
	put("h_fire")
	ok(Sim.effectiveSpec(you, m).n == 1, "two buildings, still one")
	put("d_frost")
	ok(Sim.effectiveSpec(you, m).n == 2, "three buildings, two")
	var plain: float = Sim.effectiveSpec(you, m).dmg
	to_level(m, int(Sim.C("pathLevel")), "A")
	var up: float = Sim.effectiveSpec(you, m).dmg
	m.path = null
	ok(near(up / Sim.effectiveSpec(you, m).dmg, 1 + 0.03 * 3) and plain > 0, "War songs: 3%% for each different building (%s)" % [up / Sim.effectiveSpec(you, m).dmg])
	m.path = "B"
	ok(near(Sim.effectiveSpec(you, m).traits.shieldWall, 0.25), "Thick hides")
	return true

func _odrane() -> bool:
	battle("odrane", ["h_fire"])
	var b := put("h_fire")
	ok(b.level == 2, "buildings arrive a level higher")
	ok(near(Sim.towerPower(st, you), Sim.C("towerDmg") * 0.75), "his shots are a quarter weaker")
	var usual := 0
	for who in [null, "odrane"]:
		battle(who, ["h_fire"])
		Sim.startRound(st)
		st.units.clear()
		var foes := [dummy(1, 6), dummy(1, 7), dummy(1, 8)]
		for i in 60: Sim.tick(st, 0.05)
		var hit: int = foes.filter(func(u): return u.hp < u.maxHp).size()
		if who == null: usual = hit
		else: ok(hit == 2 and usual == 1, "his tower shoots two at once: %d, usually %d" % [hit, usual])
	return true

func _dais() -> bool:
	for path in ["", "A", "B"]:
		battle("odrane", ["c_dais", "h_fire", "d_frost"])
		open_all(you)
		var d: Sim.Building = Sim.place(st, 0, "c_dais", 2, 2, 0)
		var near_by := []
		for id in ["h_fire", "d_frost"]:
			var best = null
			for t in Sim.turns(GD.DEF[id]):
				for y in int(Sim.C("gridH")):
					for x in int(Sim.C("gridW")):
						if best == null and Sim.canPlace(you, GD.DEF[id], x, y, t):
							var g: Sim.Building = Sim.place(st, 0, id, x, y, t)
							if Sim.has_same(Sim.auraTouch(you, d), g): best = g
							else: Sim.sell(st, 0, g.uid)
			near_by.append(best)
		if path != "": to_level(d, int(Sim.C("pathLevel")), path)
		var c := Sim.champions(you)
		ok(c.size() == (2 if path == "A" else 1), "path '%s': %d champions" % [path, c.size()])
		var spec: Dictionary = Sim.effectiveSpec(you, c.keys()[0])
		Sim.startRound(st)
		var units: Array = st.units.filter(func(u): return u.side == 0 and u.src == c.keys()[0].uid)
		ok(units.size() == 1 and units[0].champion and absf(units[0].maxHp - spec.hp * spec.n) < 1, "one giant with the health of all %d: %s, %s" % [spec.n, units.map(func(u): return u.maxHp), spec.hp * spec.n])
		if path == "B": ok(units[0].shield >= units[0].maxHp * 0.3 - 1, "Unbroken: it comes with a shield")
	# what each of the units had of its own, whatever its health, the giant has for all of them
	for x in [["o_earth", "shielded"], ["o_earth", "volatile"], ["u_fire", ""]]:
		var bs := _patch([["c_dais", ""], x], "odrane")
		ok(Sim.champions(you).has(bs[1]), "a champion")
		var one: Dictionary = Sim.effectiveSpec(you, bs[1])
		Sim.startRound(st)
		var big: Sim.Unit = st.units.filter(func(u): return u.src == bs[1].uid)[0]
		if x[1] == "shielded": ok(big.shield == one.n * one.traits.shielded, "the shields of all %d: %s" % [one.n, big.shield])
		else:
			var blast := "volatile" if x[1] != "" else "deathBurst"
			ok(big.traits[blast].dmg == one.n * one.traits[blast].dmg and big.traits[blast].r == one.traits[blast].r, "%s: the blasts of all %d: %s" % [blast, one.n, big.traits[blast]])
	return true

func _ilvane() -> bool:
	battle("ilvane", ["d_frost", "h_fire", "o_fire"])
	ok(you.towerEl == "Fire" and you.towerMaxHp == Sim.C("towerHp") - 500 and you.towerHp == you.towerMaxHp, "her tower is of the element she brings most of, with less life")
	ok(Sim.canRetune(st, you) and Sim.chooseElement(st, 0, "Frost") and you.towerEl == "Frost" and Sim.chooseElement(st, 0, "Fire"), "until round 1 starts another can be picked")
	ok(not Sim.chooseElement(st, 0, GD.AETHER), "but never Aether")
	put("h_fire")
	ok(you.counts.get("Fire") == 1, "before its first upgrade the tower doesn't count")
	to_round(2)
	ok(not Sim.canRetune(st, you) and not Sim.chooseElement(st, 0, "Frost"), "from round 2 on it stays")
	while you.towerLvl < int(Sim.C("towerElementAt")): Sim.upgradeTower(st, 0)
	ok(Tower.level_of(you) == int(Sim.C("towerElementAt")), "and it looks its level, for all its thin walls")
	ok(you.counts.get("Fire") == 2 and not Sim.needsElement(you), "with that upgrade it counts like everyone's, and nothing is left to pick")
	return true

func _spire() -> bool:
	battle("ilvane", ["c_spire", "h_fire", "o_fire"])
	var b := put("c_spire")
	ok(Sim.elementIn(you, b.def) == "Fire" and you.counts.get("Fire") == 1, "the Spire is of the tower's element")
	Sim.chooseElement(st, 0, "Storm")
	ok(you.counts.get("Storm") == 1 and you.counts.get("Fire") == null, "and follows it")
	ok(EnemyAi.seenBase(st).el.keys() == ["Storm"], "an enemy that sees her base sees that element: %s" % [EnemyAi.seenBase(st).el])
	for path in ["", "A", "B"]:
		battle("ilvane", ["c_spire", "h_fire", "o_fire"])
		b = put("c_spire")
		if path != "": to_level(b, int(Sim.C("pathLevel")), path)
		Sim.startRound(st)
		var u: Sim.Unit = st.units.filter(func(x): return x.side == 0 and x.src == b.uid)[0]
		ok(u.se == "Fire", "her singers too")
		st.units.clear()
		var a := dummy(1, 50.0); var c := dummy(1, 51.0)
		Sim.indexUnits(st)
		st.shots.clear()
		var every := 4 if path == "A" else 6
		for i in every - 1: Sim.hitUnit(st, u, a)
		ok(_tower_shots() == 0, "%d hits, no call yet" % (every - 1))
		Sim.hitUnit(st, u, a)
		ok(_tower_shots() == (2 if path == "B" else 1), "hit %d calls the tower, path '%s': %d shots" % [every, path, _tower_shots()])
		var before := a.hp + c.hp
		Sim.flyShots(st, 0.0, true)
		ok(a.hp + c.hp < before, "and they strike, far from the tower")
		pass
	return true

func _tower_shots() -> int:
	return st.shots.filter(func(s): return s.by == null).size()

func _hadrum() -> bool:
	battle("hadrum", ["h_earth"])
	ok(you.towerMaxHp == Sim.C("towerHp") + 1000 and Sim.towerPower(st, you) == Sim.C("towerDmg") - 15, "a tough, weak tower")
	for n in [1, 4, 8]: ok(Sim.baseIncome(n, you) == Sim.baseIncome(n), "the usual income in round %d" % n)
	you.gold = 9000.0
	for n in int(Sim.C("mineMax")):
		you.mine = n; st.sides[1].mine = n
		var gold := you.gold; var full: float = Sim.mineCost(st.sides[1])
		ok(Sim.mineCost(you) == Sim.priced(full / 2), "gold mine level %d: half of %s" % [n + 1, full])
		ok(Sim.upgradeMine(st, 0) and you.gold == gold - Sim.priced(full / 2), "and that is what he pays")
		you.gold = 9000.0
	ok(Sim.mineCost(you) == null, "then it is at its last level")
	return true

func _cradle() -> bool:
	for path in ["", "A", "B"]:
		battle("hadrum", ["c_cradle", "h_earth"])
		var b := put("c_cradle")
		var level := int(Sim.C("pathLevel")) if path != "" else 1
		if path != "": to_level(b, level, path)
		var hp := {}
		for n in 6:
			Sim.startRound(st)
			var mine: Array = st.units.filter(func(u): return u.side == 0 and u.src == b.uid and u.kind == "melee")
			if (n + 1) % 3: ok(mine.is_empty(), "round %d: it sleeps" % (n + 1))
			else:
				ok(mine.size() == 1 and mine[0].nth == (n + 1) / 3, "round %d: a Titan wakes" % (n + 1))
				if mine.size(): hp[n + 1] = mine[0].maxHp
				if n == 2 and path == "A":
					var foe := dummy(1, mine[0].pos + 1.0)
					foe.lat = mine[0].lat   # wherever in the lane it came out
					Sim.indexUnits(st)
					Sim.kill(st, mine[0], null, {})
					ok(foe.stunT > 0, "Last tremor stuns")
			while st.phase == "combat":
				Sim.tick(st, 0.05)
				for s in st.sides: s.towerHp = s.towerMaxHp
			st.units = st.units.filter(func(u): return u.src != b.uid)   # one that lived would march on
		ok(hp.size() == 2 and absf(hp[6] / hp[3] - (1.5 if path == "B" else 1.3)) < 0.01, "path '%s': the second is stronger: %s" % [path, hp])
	return true

# n of your own fall, by nobody's hand
func _lose(n: int, traits := {}) -> void:
	for i in n:
		var u := dummy(0, 40.0, 10.0)
		if traits.size(): Sim.setTraits(u, u.traits.merged(traits))
		Sim.indexUnits(st)
		Sim.kill(st, u, null, {})

func _ysolt() -> bool:
	battle("ysolt", ["h_earth", "c_grave"])
	ok(Sim.baseIncome(3, you) == Sim.baseIncome(3) - 200 and Sim.towerPower(st, you) == Sim.C("towerDmg") - 15, "less income and a weak tower")
	Sim.startRound(st)
	var gold: float = you.gold
	var seen: int = st.golds.size()
	_lose(7)
	ok(you.gold == gold + 210 and you.deathsRound == 7, "30 gold for each of hers that dies: %s" % (you.gold - gold))
	ok(st.golds.slice(seen).all(func(g): return g.n == 30 and g.team == 0 and g.own == 0), "and each is shown where it fell")
	ok(Sim.towerPower(st, you) == Sim.C("towerDmg") - 15 + 2, "+1 tower damage for every 3 of them")
	gold = you.gold
	var foe := dummy(1, 80.0, 10.0)
	Sim.indexUnits(st); Sim.kill(st, foe, null, {})
	ok(you.gold == gold and st.sides[1].gold == st.sides[1].gold, "an enemy's death brings what its bounty is, here nothing")
	_lose(200)
	ok(Sim.towerPower(st, you) == Sim.C("towerDmg") - 15 + 45, "45 at most")
	while st.phase == "combat":
		Sim.tick(st, 0.05)
		for s in st.sides: s.towerHp = s.towerMaxHp
	var line: Array = you.lastIncome.filter(func(l): return l[0] == "Fallen units")
	ok(line.size() == 1 and line[0][1] == 30 * you.deathsLast and you.deathsLast >= 207, "the round's income says what they brought: %s" % [you.lastIncome])
	return true

func _grave() -> bool:
	for path in ["", "A", "B"]:
		battle("ysolt", ["c_grave"])
		var b := put("c_grave")
		if path != "": to_level(b, int(Sim.C("pathLevel")), path)
		ok(Sim.effectiveSpec(you, b).n == 3, "three Paupers at first")
		for x in [[3, 3, 4], [4, 4, 4], [15, 6, 8], [23, 8, 10], [400, 8, 11]]:
			you.deathsLast = x[0]
			var want: int = x[2] if path == "A" else x[1]
			ok(Sim.effectiveSpec(you, b).n == want, "path '%s', %d fell: %s Paupers" % [path, x[0], Sim.effectiveSpec(you, b).n])
		you.deathsLast = 0
		var cards: int = Sim.bountyOf(b)
		Sim.startRound(st)
		var mine: Array = st.units.filter(func(u): return u.side == 0 and u.src == b.uid)
		ok(mine.size() == 3 and mine.all(func(u): return u.bounty == cards), "each has its bounty")
		var gold: float = you.gold
		Sim.indexUnits(st); Sim.kill(st, mine[0], null, {})
		ok(you.gold - gold == (50 if path == "B" else 30), "path '%s': a Pauper brings %s" % [path, you.gold - gold])
	battle(null, ["h_fire"])
	Sim.startRound(st)
	var had: float = you.gold
	_lose(5)
	ok(you.gold == had, "nobody else is paid for the fallen")
	return true

func _pell() -> bool:
	var r := Run.newRun(11, 0, "pell")
	for i in 3: Run.addToPool(r, "o_fire")
	Run.addToPool(r, "o_earth")
	ok(TagCounts.count(r).fOrcs == 4 and TagCounts.count(r).eFire == 3, "copies count in the deck: %s" % TagCounts.count(r))
	var plain := Run.newRun(11, 0, "magra")
	for i in 3: Run.addToPool(plain, "o_fire")
	ok(TagCounts.count(plain).eFire == 1, "but nobody else's do")
	ok(TagCounts.brings(r, GD.DEF.o_fire) == {"Orcs": [4, 5], "Fire": [3, 4]}, "and a card says so")
	# so relics that go by what you own count them too
	r.slots = 4
	Run.addToPool(r, "d_light"); Run.addToPool(r, "d_earth")
	ok(Run.relicWeight(r, Run.RELIC("r_orcs")) == 4 and Run.relicWeight(plain, Run.RELIC("r_orcs")) == 2, "a relic for Orcs suits four Orc buildings")
	for i in 3: Run.addToPool(r, "o_earth")
	ok(TagCounts.count(r).fOrcs == 7 and Run.relicWeight(r, Run.RELIC("r_orcs")) == 0, "and none once the last bonus is on")
	r.pool = r.pool.slice(0, 7)
	ok(TagCounts.relic_brings(r, "r_allied") == {"Orcs": [4, 5]}, "the Allied Standard strengthens the faction the deck shows most of: %s" % TagCounts.relic_brings(r, "r_allied"))
	var four := ["o_fire", "o_fire#-#Orcs#Fire##2", "o_fire#-#Orcs#Fire##3", "d_light", "d_earth"]
	for d in four: Run.defForId(d)
	for who in ["pell", "magra"]:
		st = Sim.newBattle(four, Sim.rollEnemy(5), {"player": {"rules": {"commander": who, "allied": 1}}, "coop": [{"ids": ["h_fire"], "enemy": Sim.rollEnemy(6)}]})
		ok(st.sides[2].counts == ({"Orcs": 1} if who == "pell" else {"Dwarves": 1}), "%s: and so for the whole team: %s" % [who, st.sides[2].counts])
	r.pool = r.pool.slice(0, 5); r.slots = 0
	var ids := Run.battleDefs(r.pool).map(func(d): return d.id)
	battle("pell", ids)
	Sim.setUnlocked(you, 99)
	var n := 0
	for d in you.loadout:
		if Sim.base_id(d) != "o_fire": continue
		ok(Sim.cost(you, d) == float(GD.DEF.o_fire.cost), "copy %d costs what the first did" % (n + 1))
		var at = spot(you, d)
		ok(at != null and Sim.place(st, 0, d.id, at[0], at[1], at[2]) != null, "and stands")
		n += 1
	ok(n == 3 and you.counts.get("Orcs") == 3 and you.counts.get("Fire") == 3 and you.lv("Fire") == 2, "copies count in the base: %s" % you.counts)
	# Twin Seal: a copy costs half, his and everybody else's (until 2026-12-29 copies cost others more, and with the relic less than his)
	st = Sim.newBattle(four, Sim.rollEnemy(5), {"player": {"rules": {"commander": "pell", "twin": 1}}, "coop": [{"ids": four, "enemy": Sim.rollEnemy(6), "player": {"rules": {"commander": "odrane", "twin": 1}}}]})
	for si in [0, 2]:
		var s = st.sides[si]
		Sim.setUnlocked(s, 99)
		s.gold = 1e6
		for i in 3:
			ok(Sim.cost(s, GD.DEF[four[i]]) == Sim.priced(GD.DEF.o_fire.cost * (0.5 if i else 1.0)), "side %d, copy %d with Twin Seal: %s" % [si, i + 1, Sim.cost(s, GD.DEF[four[i]])])
			var at = spot(s, GD.DEF[four[i]])
			ok(at != null and Sim.place(st, si, four[i], at[0], at[1], at[2]) != null, "and stands")
	battle("pell", ids); Sim.setUnlocked(you, 99)
	for d in you.loadout:
		if Sim.base_id(d) == "o_fire":
			var at = spot(you, d); Sim.place(st, 0, d.id, at[0], at[1], at[2])
	var bonus: Dictionary = {Sim.COPIES: 6}
	ok(Sim.tagCounts(range(8).map(func(_i): return GD.DEF.o_fire), bonus) == {"Orcs": 6, "Fire": 6}, "six of a kind at most")
	you.towerHp -= 500
	Sim.startRound(st)
	st.units.clear()
	while st.phase == "combat":
		Sim.tick(st, 0.05)
		st.units.clear()
	ok(you.towerHp == you.towerMaxHp - 300, "the tower repairs 200 a round: %s" % you.towerHp)
	you.towerHp = you.towerMaxHp - 50
	Sim.startRound(st)
	while st.phase == "combat":
		st.units.clear(); Sim.tick(st, 0.05)
	ok(you.towerHp == you.towerMaxHp, "and never past its full health")
	# the Burning Hourglass still burns it down in its twelve rounds: only what the enemy did is repaired
	st = Sim.newBattle(["o_fire"], Sim.rollEnemy(5), {"player": {"rules": {"commander": "pell", "hourglass": 1.0 / 12}}})
	you = st.sides[0]
	var life: float = you.towerHp
	for k in range(1, 13):
		if k == 3: you.towerHp -= 150
		st.phase = "combat"
		Sim.endRound(st)
		ok(absf(you.towerHp - life * (12 - k) / 12.0) < 0.01, "round %d of the Hourglass leaves %s" % [k, you.towerHp])
	ok(st.phase == "over" and st.winner == 1 and st.round == 12, "and the twelfth is the last")
	st = Sim.newBattle(["o_fire"], Sim.rollEnemy(5), {"player": {"rules": {"commander": "pell", "hourglass": 1.0 / 12}}})
	you = st.sides[0]
	you.gold = 1e6
	you.towerHp -= 150
	Sim.upgradeTower(st, 0)
	for k in range(1, 4):
		st.phase = "combat"
		Sim.endRound(st)
	ok(absf(you.towerHp - (life * 9 / 12.0 + GD.CFG.towerUpHp)) < 0.01, "a tower level's health isn't burned, and a blow is repaired: %s" % you.towerHp)
	return true

# a Casting Floor and these round it, wherever they fit beside it
func _cast(ids: Array) -> Array:
	battle("pell", ["c_casting"] + ids)
	Sim.setUnlocked(you, 99)
	var c: Sim.Building = Sim.place(st, 0, "c_casting", 3, 3, 0)
	var out := [c]
	for id in ids:
		var got = null
		for t in Sim.turns(GD.DEF[id]):
			for y in int(Sim.C("gridH")):
				for x in int(Sim.C("gridW")):
					if got != null or not Sim.canPlace(you, GD.DEF[id], x, y, t): continue
					var g: Sim.Building = Sim.place(st, 0, id, x, y, t)
					if Sim.has_same(Sim.neighbors(you, c), g): got = g
					else: Sim.sell(st, 0, g.uid)
		ok(got != null, id + " stands beside it")
		out.append(got)
	return out

func _casting() -> bool:
	var bs := _cast([])
	ok(Sim.recast(you, bs[0]) == null and Sim.effectiveSpec(you, bs[0]).name == "Blank" and Sim.effectiveSpec(you, bs[0]).n == 2, "alone it spawns Blanks")
	bs = _cast(["o_earth", "d_light"])
	ok(is_same(Sim.recast(you, bs[0]), bs[2]), "it copies the dearer one")
	to_level(bs[1], 3)
	ok(is_same(Sim.recast(you, bs[0]), bs[1]), "or the higher one, once that is worth more")
	var a: Dictionary = Sim.effectiveSpec(you, bs[0]); var o: Dictionary = Sim.effectiveSpec(you, bs[1], 1)
	ok(a.name == "Grunt" and a.n == 4 and near(a.hp, o.hp) and near(a.dmg, o.dmg) and a.traits.get("growOnKill"), "the same units, at its own level: %s, %s" % [a.hp, o.hp])
	ok(Sim.copies(you, bs[1]).size() == 2 and Sim.copies(you, bs[0]).size() == 2 and Sim.copies(you, bs[2]).size() == 1, "and it is a copy of it (Assembly Line)")
	Sim.startRound(st)
	var made: Array = st.units.filter(func(u): return u.side == 0 and u.src == bs[0].uid)
	ok(made.size() == 4 and made.all(func(u): return u.name == "Grunt" and u.sf == "Orcs" and u.se == "Earth"), "they are of its faction and element")
	ok(made.all(func(u): return u.bounty == Sim.bountyOf(bs[0], GD.DEF.o_earth) and u.bounty >= GD.DEF.o_earth.bounty), "they pay the bounty of the units they are, at its own level")
	for path in ["A", "B"]:
		bs = _cast(["o_earth"])
		var was: Dictionary = Sim.effectiveSpec(you, bs[0], int(Sim.C("pathLevel")))
		to_level(bs[0], int(Sim.C("pathLevel")), path)
		var now: Dictionary = Sim.effectiveSpec(you, bs[0])
		ok(near(now.hp / was.hp, 1.15 if path == "A" else 1.0) and near(now.dmg / was.dmg, 1.15 if path == "A" else 1.0), "path %s" % path)
		Sim.startRound(st)
		var u: Sim.Unit = st.units.filter(func(x): return x.side == 0 and x.src == bs[0].uid)[0]
		ok(near(u.shield, u.maxHp * 0.3 if path == "B" else 0.0), "path %s: a shield of %s" % [path, u.shield])
	ok(EnemyAi.seenBase(st).el.keys() == ["Earth"], "an enemy that sees the base reads the element of what it sends: %s" % [EnemyAi.seenBase(st).el])
	# relics that count unit types count what it sends, not the Blanks it would send alone
	bs = _cast(["h_fire"])
	ok(Sim.pennantKinds(you) == 1, "a base of archers only: %d type" % Sim.pennantKinds(you))
	var slow: float = Sim.effectiveSpec(you, bs[1]).ivl
	you.rules.drill = 1
	ok(near(slow / Sim.effectiveSpec(you, bs[1]).ivl, 1.35), "so the Drillmaster's Whistle works")
	var c = load("res://godot/battle_ui/battle_controller.gd").new()
	c.st = st
	ok(c.Result.new(c)._credit_row(bs[0], you).dt == GD.DEF.h_fire.unit.dt, "the battle report shows the damage type of what it sends")
	Sim.sell(st, 0, bs[1].uid)
	ok(Sim.pennantKinds(you) == 1 and Sim.recast(you, bs[0]) == null, "and its own Blanks count when it stands alone")
	# what it reaped while it sent Wraiths is for Wraiths
	bs = _cast(["u_shadow", "o_earth"])
	var hp: float = Sim.effectiveSpec(you, bs[0]).hp
	bs[0].harvest = 10
	ok(near(Sim.effectiveSpec(you, bs[0]).hp, hp * 1.2), "its Wraiths harvest too")
	Sim.sell(st, 0, bs[1].uid)
	ok(near(Sim.effectiveSpec(you, bs[0]).hp, Sim.effectiveSpec(you, bs[2], 1).hp), "but no Grunt has a share in that")
	# traits: its units' own, which its card shows (battle_hud.gd), and with the Weaver's Spindle never one they may not have
	bs = _patch([["c_casting", ""], ["de_frost", "thorns"], ["o_fire", "freezing"]], "pell")
	to_level(bs[1], 9)
	ok(is_same(Sim.recast(you, bs[0]), bs[1]) and Sim.traitsOn(you, bs[0]) == ["thorns"], "a Rimefiend's trait comes with it: %s" % [Sim.traitsOn(you, bs[0])])
	you.rules.thread = 1
	ok(Sim.traitsOn(you, bs[0]) == ["thorns"] and not Sim.effectiveSpec(you, bs[0]).traits.has("freezing"), "Rimefiends never get Freezing: %s" % [Sim.traitsOn(you, bs[0])])
	# rolls: the neighbour's units as they rolled there, with its own roll on top
	bs = _cast(["o_earth"])
	var plain: float = Sim.effectiveSpec(you, bs[0]).hp
	var fine: Dictionary = GD.DEF.c_casting.duplicate(true)
	fine.roll = [10, -5]
	bs[0].def = fine
	ok(near(Sim.effectiveSpec(you, bs[0]).hp, plain * 1.1), "its own roll counts")
	Sim.lift(st, 0, bs[0].uid)
	ok(Sim.recast(you, bs[0]) == null, "picked up it copies nobody")
	return true

# a building found with this trait
func _found(id: String, trait_id := "") -> Dictionary:
	return Run.defFor({"id": id, "faction": Run.BASE(id).faction, "element": Run.BASE(id).element, "trait": trait_id}) if trait_id != "" else GD.DEF[id]

# these buildings ([id, trait]) in his base, each beside the first, which stands in the middle
func _patch(list: Array, who = "ozrith", rules := {}) -> Array:
	battle(who, list.map(func(x): return _found(x[0], x[1]).id))
	you.rules = you.rules.merged(rules)
	Sim.setUnlocked(you, 99)
	var out := []
	for x in list:
		var d := _found(x[0], x[1])
		var got = Sim.place(st, 0, d.id, 3, 3, 0) if out.is_empty() else null
		for t in Sim.turns(d):
			for y in int(Sim.C("gridH")):
				for xx in int(Sim.C("gridW")):
					if got != null or not Sim.canPlace(you, d, xx, y, t): continue
					var g: Sim.Building = Sim.place(st, 0, d.id, xx, y, t)
					if Sim.has_same(Sim.neighbors(you, out[0]), g): got = g
					else: Sim.sell(st, 0, g.uid)
		ok(got != null, x[0] + " stands beside it")
		out.append(got)
	return out

# Ozrith: the units of every building can do what all the others' can
func _ozrith() -> bool:
	var v: Dictionary = GD.commander("ozrith").v
	battle("ozrith", ["h_fire", "h_storm", "d_light", "de_fire", "o_frost", "c_chimera", "q_egg", "n_aurum"])
	open_all(you)
	ok(Sim.towerPower(st, you) == Sim.C("towerDmg") + v.towerDmg, "his tower starts weak")
	var archers := put("h_fire")
	ok(near(Sim.effectiveSpec(you, archers).hp, GD.DEF.h_fire.unit.hp * (1 - v.less)) and near(Sim.effectiveSpec(you, archers).dmg, GD.DEF.h_fire.unit.dmg * (1 - v.less)), "his units are weaker")
	ok(Sim.pool(you).size() == 1 and Sim.effectiveSpec(you, archers).traits == GD.DEF.h_fire.unit.traits, "alone it has only its own")
	var riders := put("h_storm"); var cannon := put("d_light"); var aura := put("de_fire"); var pit := put("c_chimera"); var egg := put("q_egg")
	var t: Dictionary = Sim.effectiveSpec(you, archers).traits
	ok(t.mark and t.charge == 1 and t.breach == 3 and t.splash.pct == GD.DEF.d_light.unit.traits.splash.pct, "wherever the others stand: %s" % t)
	ok(Sim.effectiveSpec(you, riders).traits.has("mark") and Sim.effectiveSpec(you, cannon).traits.has("charge"), "and both ways")
	ok(not t.has("chimera") and not t.has("hatch") and not t.has("brood"), "not what is about the building itself")
	ok(Sim.pool(you).map(func(x): return x[0].id) == ["h_fire", "h_storm", "d_light"], "three give something: %s" % [Sim.pool(you).map(func(x): return x[0].id)])
	ok(Sim.towerPower(st, you) == Sim.C("towerDmg") + v.towerDmg + 6 * v.towerKind, "his tower: +5 for each different building: %s" % Sim.towerPower(st, you))
	to_level(riders, int(Sim.C("pathLevel")), "A")
	ok(Sim.effectiveSpec(you, riders).traits.has("clap") and not Sim.effectiveSpec(you, archers).traits.has("clap"), "what a path adds stays with its own building")
	var hero := put("n_aurum")
	ok(hero != null and Sim.effectiveSpec(you, hero).traits.has("charge") and Sim.pool(you).size() == 3, "a hero gets them too and gives none")
	# its own stays as it is there
	battle("ozrith", ["u_earth", "d_light"]); open_all(you)
	var bones := put("u_earth"); put("d_light")
	ok(Sim.effectiveSpec(you, bones).traits.splash.pct == GD.DEF.u_earth.unit.traits.splash.pct, "a splash of its own isn't replaced")
	# sold, it is gone; a second of the same gives no more
	Sim.sell(st, 0, you.placed[1].uid)
	ok(not Sim.effectiveSpec(you, bones).traits.has("breach"), "sold, the others lose it")
	# howls and packs: for everyone who has it, whatever its name
	battle("ozrith", ["o_frost", "dr_shadow", "h_fire"]); open_all(you)
	for id in ["o_frost", "dr_shadow", "h_fire"]: put(id)
	Sim.startRound(st)
	var mine: Array = st.units.filter(func(u): return u.side == 0)
	ok(mine.all(func(u): return u.traits.has("howl") and u.traits.has("packFury")), "all of them come out with it")
	Sim.indexUnits(st); DT.packFury(st, mine[0])
	ok(mine.slice(1).any(func(u): return u.quickT > 0 and u.name != mine[0].name), "a fallen one drives on others than its own kind")
	battle("magra", ["h_fire", "h_storm"]); open_all(you)
	var plain := put("h_fire"); put("h_storm")
	ok(Sim.pool(you).is_empty() and not Sim.effectiveSpec(you, plain).traits.has("charge"), "nobody else's are shared")
	# what he finds is like everyone's: a trait now and then, and the Weaver's Spindle, which shares those with the buildings beside
	var r := Run.newRun(11, 0, "ozrith")
	var traited := 0
	for i in 200:
		if Run.traitOf(Run.rollFor(r, "o_fire")) != "": traited += 1
		Run.ri(r, 7)
	ok(traited > 10 and traited < 80, "a trait now and then: %d of 200" % traited)
	ok(Run.freeRelics(r).any(func(x): return x.id == "r_thread"), "he can find the Spindle")
	var bs := _patch([["o_earth", "thorns"], ["d_fire", "freezing"], ["h_fire", ""]], "magra", {"thread": true})
	ok(Sim.traitsOn(you, bs[0]) == ["thorns", "freezing"] and Sim.traitsOn(you, bs[2]).has("thorns"), "the Spindle: both ways: %s" % [Sim.traitsOn(you, bs[0])])
	var got: Dictionary = Sim.effectiveSpec(you, bs[0]).traits
	ok(got.thorns == 0.5 and got.freezing == 3, "and so do its units")
	bs = _patch([["o_light", ""], ["o_earth", "thorns"]], "magra", {"thread": true})
	ok(Sim.traitsOn(you, bs[0]).is_empty() and not Sim.effectiveSpec(you, bs[0]).traits.has("thorns"), "never one a building may not have")
	bs = _patch([["o_earth", "thorns"], ["d_fire", "freezing"]], "magra")
	ok(Sim.traitsOn(you, bs[0]) == ["thorns"], "without it nothing is shared")
	return true

func _chimera() -> bool:
	battle("ozrith", ["c_chimera", "h_fire", "de_fire"]); open_all(you)
	var pit := put("c_chimera")
	var base: float = GD.DEF.c_chimera.unit.hp * (1 - float(GD.commander("ozrith").v.less))
	ok(near(Sim.effectiveSpec(you, pit).hp / base, 1.05), "alone: 5%")
	put("h_fire"); put("de_fire")
	var one: Dictionary = Sim.effectiveSpec(you, pit)
	ok(near(one.hp / base, 1.15) and near(one.dmg / one.hp, GD.DEF.c_chimera.unit.dmg / GD.DEF.c_chimera.unit.hp), "three different buildings: 15%%: %s" % (one.hp / base))
	var L := int(Sim.C("pathLevel"))
	var plain: Dictionary = Sim.effectiveSpec(you, pit, L)
	to_level(pit, L, "A")
	ok(near(Sim.effectiveSpec(you, pit).hp / plain.hp, 1.24 / 1.15), "Many skins: 8% for each")
	pit.path = "B"
	var b: Dictionary = Sim.effectiveSpec(you, pit)
	ok(near(plain.ivl / b.ivl, 1.12) and near(b.hp, plain.hp), "Raw power: 4% faster for each")
	return true

# Fenja: an enemy unit worth this much, killed by one of hers, or by blow
func _kill(name_: String, bounty: int, att = null, si := 1, blow := {}) -> Sim.Unit:
	var u := dummy(si, 40.0, 100.0)
	u.name = name_; u.bounty = bounty; u.sf = "Orcs"; u.se = "Fire"; u.dmg = 12.0; u.spd = 5.0
	Sim.indexUnits(st); Sim.kill(st, u, att, blow)
	return u

func _end_round() -> void:
	while st.phase == "combat":
		Sim.tick(st, 0.05)
		for s in st.sides: s.towerHp = s.towerMaxHp

# Veyra: each round her strongest unit becomes a Dragon, besides the one that 6 Dragonkin make
func _veyra() -> bool:
	var k := 1 + float(GD.commander("veyra").v.dragon)
	for six in [false, true]:
		battle("veyra", ["h_earth", "h_storm", "o_earth"]); open_all(you)
		for id in ["h_earth", "h_storm", "o_earth"]: put(id)
		if six: you.levels = {"Dragonkin": 6}
		Sim.startRound(st)
		var mine: Array = st.units.filter(func(u): return u.side == 0)
		var now: Array = mine.filter(func(u): return u.dragon)
		ok(now.size() == (2 if six else 1), "one a round, two with 6 Dragonkin: %d" % now.size())
		ok(now.map(func(u): return u.dragonK).max() == (Sim.C("dragonK") if six else k) and now.map(func(u): return u.dragonK).min() == k, "hers gains 30%")
		var was: Dictionary = Sim.effectiveSpec(you, Sim.byUid(you, now[-1].src))
		for u in now: ok(near(u.maxHp, Sim.effectiveSpec(you, Sim.byUid(you, u.src)).hp * u.dragonK) and near(u.hp, u.maxHp), "health %s" % u.maxHp)
		ok(st.units.filter(func(u): return u.side == 1 and u.dragon).is_empty(), "the enemy has none")
	battle("magra", ["h_earth"]); put("h_earth"); Sim.startRound(st)
	ok(st.units.all(func(u): return not u.dragon), "nor has anyone else")
	battle("veyra", ["h_fire"])
	var b := put("h_fire"); to_round(2)
	ok(Sim.sellValue(st, b, you) == floorf(b.spent * Sim.C("sellLater")), "she sells like everyone")
	return true

# [the blows of one unit who stands before another that can't fall, in the seconds from `from` to `to` of a round, and the unit]. more: traits; kill: it has just killed
func _blows(who, id: String, from: float, to: float, more := {}, kill := false) -> Array:
	battle(who, [id]); Sim.startRound(st)
	st.units.clear(); Sim.indexUnits(st); st.t = from
	for s in st.sides: s.towerCd = 1e9
	var d: Dictionary = GD.DEF[id]; var spec: Dictionary = d.unit.duplicate(true); spec.traits = spec.traits.merged(more, true)
	var u := Sim.makeUnit(st, 0, spec, 30.0, null, d.faction, d.element, false, 0.0); u.spd = 0.0; u.cd = 0.0
	var e := dummy(1, 32.0, 1e9); e.at = "Heavy"
	Sim.indexUnits(st)
	if kill:
		var fell := dummy(1, 31.0, 1.0); Sim.indexUnits(st); Sim.dealDamage(st, u, fell, 50.0, null, {"el": ""})
		ok(fell.dead, "it fell")
	while st.t < to: Sim.tick(st, 0.05)
	return [u.atk, u]

func _oren() -> bool:
	var q := float(GD.commander("oren").v.quicken)
	ok(q == 0.02, "2% a second")
	var n := [_blows("oren", "h_earth", 0.0, 5.0)[0], _blows("oren", "h_earth", 20.0, 25.0)[0], _blows("magra", "h_earth", 20.0, 25.0)[0]]
	ok(n[1] > n[0] and n[1] >= floori(n[2] * 1.35), "at 20 seconds 40%% faster than at first: %s" % [n])
	battle("oren", ["h_earth", "o_earth"]); put("h_earth"); Sim.startRound(st)
	var mine: Sim.Unit = st.bySide[0][0]; var foe := dummy(1, 90.0)
	st.t = 10.0
	ok(near(Sim.quickened(st, mine), 1 + 10 * q) and Sim.quickened(st, foe) == 1.0, "his own, no enemy")
	fight()
	Sim.startRound(st)
	ok(st.t == 0.0 and Sim.quickened(st, mine) == 1.0, "each round begins anew")
	var c := Sim.newBattle(["h_earth"], Sim.rollEnemy(5), {"player": {"rules": {"commander": "oren"}}, "coop": [{"ids": ["o_earth"], "enemy": Sim.rollEnemy(6), "player": {}, "foe": {}}]})
	Sim.startRound(c); c.t = 10.0
	var theirs := Sim.makeUnit(c, 2, GD.DEF.o_earth.unit, 20.0, null, "Orcs", "Earth", false)
	ok(Sim.quickened(c, theirs) == 1.0, "nor his partner's")
	return true

# Surge: after a kill a Wavebreaker strikes twice as fast
func _pier() -> bool:
	var P: Dictionary = GD.DEF.c_pier.paths
	var by := func(more: Dictionary, kill: bool, secs: float) -> int: return _blows("magra", "c_pier", 0.0, secs, more, kill)[0]
	var usual: int = by.call({}, false, 5.0); var now: int = by.call({}, true, 5.0)
	ok(usual >= 4 and absi(now - 2 * usual) <= 2, "twice as many blows for 5 seconds: %d, not %d" % [now, usual])
	ok(absi(by.call({}, true, 12.0) - by.call({}, false, 12.0) - usual) <= 1, "and no longer than that")
	ok(absi(by.call({"surge": P.A.v}, true, 12.0) - by.call({}, false, 12.0) - by.call({}, false, 8.0)) <= 2, "Long swell: 8 seconds")
	var w: Sim.Unit = _blows("magra", "c_pier", 0.0, 0.0, {"surf": P.B.v}, true)[1]
	ok(near(w.shield, 0.3 * w.maxHp) and _blows("magra", "c_pier", 0.0, 0.0, {}, true)[1].shield == 0.0, "Surf: a 30% shield")
	# a Moonray beside them (Moonrise: 15% for 3 seconds) doesn't make the 5 seconds longer
	w = dummy(0, 30.0)
	DT.hasten(w, 1.0, 5.0)
	for i in 80: w.countDown(0.05)
	DT.hasten(w, 0.15, 3.0)
	ok(near(w.quickP, 1.0) and absf(w.quickT - 1.0) < 1e-6, "4 seconds in there is one left: %s" % w.quickT)
	for i in 21: w.countDown(0.05)
	DT.hasten(w, 0.15, 3.0)
	ok(near(w.quickP, 0.15) and near(w.quickT, 3.0), "the weaker one counts after that")
	battle("oren", ["c_pier"]); put("c_pier"); Sim.startRound(st)
	ok(st.bySide[0].size() == 3 and st.bySide[0].all(func(u): return u.traits.surge == 5), "his Pier sends three")
	return true

func _fenja() -> bool:
	var v: Dictionary = GD.commander("fenja").v
	battle("fenja", ["h_earth", "c_pen"])
	st.sides[1].gold = 0.0; st.sides[1].loadout = []; st.sides[1].placed = []
	ok(Sim.towerPower(st, you) == Sim.C("towerDmg") + int(v.towerDmg), "a weak tower")
	ok(you.cages.is_empty() and not Sim.tame(st, 0, 0), "nobody to tame in round 1")
	Sim.startRound(st)
	var hers := dummy(0, 30.0)
	_kill("Weak", 4, hers); _kill("Mid", 30, hers); _kill("Mid", 36, hers); _kill("Big", 86, hers); _kill("Shot", 50)
	var none := dummy(1, 40.0, 10.0); Sim.indexUnits(st); Sim.kill(st, none, hers, {})   # nobody paid for it
	_end_round()
	ok(you.cages.map(func(u): return [u.name, u.bounty]) == [["Big", 86], ["Shot", 50], ["Mid", 36]], "the three strongest kinds she killed: %s" % [you.cages.map(func(u): return [u.name, u.bounty])])
	var cost := func(w: float) -> float: return Sim.priced(w * float(v.tamePrice))
	ok(Sim.tameCost(you, 0) == cost.call(86) and Sim.tameCost(you, 2) == cost.call(36), "each for its worth")
	you.gold = 1000.0
	ok(Sim.tame(st, 0, 2) and you.gold == 1000.0 - cost.call(36) and you.pet == 2, "she pays for one")
	ok(Sim.tame(st, 0, 0) and you.gold == 1000.0 - cost.call(86) and you.pet == 0, "another in its place gives the first one's gold back")
	ok(Sim.tame(st, 0, 0) and you.gold == 1000.0 and you.pet == -1, "and the same again gives it up")
	you.gold = cost.call(50)
	ok(not Sim.tame(st, 0, 0) and Sim.tame(st, 0, 1) and not Sim.tame(st, 0, 0) and you.pet == 1, "only what she can pay for")
	ok(not Sim.tame(st, 0, 3) and not Sim.tame(st, 0, -1), "and only what is there")
	Sim.startRound(st)
	var mine: Array = Sim.tamedOf(st, you)
	ok(mine.size() == int(v.tameN) and mine[0].name == "Shot" and mine[0].maxHp == 100.0 and mine[0].dmg == 12.0 and mine[0].sf == "Orcs" and mine[0].se == "Fire" and mine[0].bounty == 0, "it comes as it was")
	ok(Sim.towerPower(st, you) == Sim.C("towerDmg") + int(v.towerDmg) + int(v.towerTame) * mine.size(), "and helps her tower")
	ok(not Sim.tame(st, 0, 0) and you.cages.is_empty(), "none are tamed in a fight")
	var foe := dummy(1, 60.0, 50.0); Sim.indexUnits(st)
	Sim.dealDamage(st, mine[0], foe, 20.0, "Slashing", {})
	ok(you.tameCount.dmgDone > 0 and you.restCount.dmgDone == 0, "what it does counts as the tamed units'")
	for u in mine: u.spd = 0.0
	_end_round()
	ok(Sim.tamedOf(st, you).size() == mine.size() and you.cages.is_empty(), "it stays while it lives")
	Sim.startRound(st)
	var gold: float = st.sides[1].gold
	for u in mine: Sim.kill(st, u, foe, {})
	ok(st.sides[1].gold == gold and Sim.towerPower(st, you) == Sim.C("towerDmg") + int(v.towerDmg), "and pays the enemy nothing when it falls")
	# the kind she tamed for the last round costs more, one from a level 1 building less
	battle("fenja", ["h_earth", "c_pen"])
	st.sides[1].gold = 0.0; st.sides[1].loadout = []; st.sides[1].placed = []
	var prices := []
	for pick in ["Big", "Big", "Shot", "", "Big"]:
		Sim.startRound(st)
		var by := dummy(0, 30.0)
		_kill("Big", 86, by); _kill("Shot", 50, by); _kill("Mid", 40, by)
		_end_round()
		for u in you.cages: u.kin = {"def": GD.DEF.h_fire, "level": 1 if u.name == "Mid" else 3, "path": null}
		prices.append(range(3).map(func(i): return Sim.tameCost(you, i)))
		you.gold = 1e6
		if pick != "":
			var i: int = you.cages.map(func(u): return u.name).find(pick)
			var due: float = Sim.tameCost(you, i)
			ok(Sim.tame(st, 0, i) and you.gold == 1e6 - due and Sim.tame(st, 0, i) and you.gold == 1e6 and Sim.tame(st, 0, i), "the dearer price is paid, and comes back")
	var again := 1 + float(v.tameAgain)
	var small := 1 - float(v.tameSmall)
	ok(prices == [[86 * 1.0, 50 * 1.0, 40 * small], [86 * again, 50 * 1.0, 40 * small], [86 * again, 50 * 1.0, 40 * small], [86 * 1.0, 50 * again, 40 * small], [86 * 1.0, 50 * 1.0, 40 * small]].map(func(r): return r.map(cost)), "dearer right after, and only then: %s" % [prices])
	battle("magra", ["h_earth"])
	Sim.startRound(st); _kill("Big", 80, dummy(0, 30.0)); _end_round()
	ok(you.cages.is_empty(), "nobody else tames")
	# co-op: her own kills and the shared tower's, not a partner's
	st = Sim.newBattle(["h_fire"], Sim.rollEnemy(5), {"player": {"rules": {"commander": "fenja"}}, "coop": [{"ids": ["d_frost"], "enemy": Sim.rollEnemy(6), "player": {"rules": {"commander": "fenja"}}}]})
	Sim.startRound(st)
	_kill("Hers", 50, dummy(0, 30.0)); _kill("Theirs", 60, dummy(2, 30.0)); _kill("Shot", 70, null, 3, {"count": st.sides[0].towerCount})
	_end_round()
	ok(st.sides[0].cages.map(func(u): return u.name).slice(0, 2) == ["Shot", "Hers"] and st.sides[2].cages.map(func(u): return u.name).slice(0, 2) == ["Shot", "Theirs"], "in co-op each has their own kills and the tower's")
	Sim.startRound(st)   # and what the waves and lightning of their own bonuses at 6 kill
	_kill("Hers", 50, null, 3, {"count": st.sides[0].tagCount.Storm}); _kill("Theirs", 60, null, 3, {"count": st.sides[2].tagCount.Storm})
	_end_round()
	ok([0, 2].map(func(i): return st.sides[i].cages.map(func(u): return u.name)) == [["Hers"], ["Theirs"]], "Thunderhead kills for whose it is")
	return true

func _pen() -> bool:
	for path in ["", "A", "B"]:
		battle("fenja", ["c_pen"])
		var b := put("c_pen")
		if path != "": to_level(b, int(Sim.C("pathLevel")), path)
		Sim.startRound(st)
		ok(Sim.tamedOf(st, you).is_empty(), "with nobody tamed the Pen spawns only Trappers")
		_kill("Big", 90, dummy(0, 30.0)); _end_round()
		you.gold = 1e6
		Sim.tame(st, 0, you.cages.map(func(u): return u.name).find("Big"))
		Sim.startRound(st)
		var got: Array = Sim.tamedOf(st, you)
		var up: float = 1 + (Sim.pathVal(b) if path == "B" else 0.0)
		ok(got.size() == int(GD.commander("fenja").v.tameN) + (2 if path == "A" else 1), "path '%s': %d of it" % [path, got.size()])
		var half: float = b.def.unit.traits.tamer
		var hp: Array = got.map(func(u): return snappedf(u.maxHp, 0.01)); hp.sort()
		ok(hp == Array(range(got.size())).map(func(i): return snappedf(100.0 * up * (half if i < got.size() - 2 else 1.0), 0.01)), "path '%s': hers whole, the Pen's at half health: %s" % [path, hp])
		ok(got.all(func(u): return absf(u.dmg / 12.0 - u.maxHp / 100.0) < 0.001), "path '%s': and as much of its damage" % path)
	return true

func _offers() -> bool:
	for who in ["pell", "magra"]:
		var with := 0; var boss := 0
		for s in 60:
			var r := Run.newRun(s, 0, who)
			for id in ["h_fire", "d_light"]: Run.addToPool(r, id)
			var o := Run.makeOffer(r, "battle")
			ok(o.buildings.size() == o.rolls.size() and not o.buildings.has("c_casting"), "never the commander's own")
			var twice := {}
			for id in o.buildings: twice[id] = true
			ok(twice.size() == o.buildings.size(), "five different ones")
			with += int(o.buildings.any(func(id): return id in ["h_fire", "d_light"]))
			boss += int(Run.makeOffer(r, "midboss").buildings.all(func(id): return GD.DEF[id].rarity == "Gold"))
		ok(with == 60 if who == "pell" else with < 45, "%s: %d of 60 rewards offer a copy" % [who, with])
		ok(boss == 60, "the mid-run boss gives Gold ones only")
	# a unique building hides in place of another one, never of the copy
	var met := 0
	for s in 120:
		var r := Run.newRun(s, 0, "pell")
		Run.addToPool(r, "h_fire")
		var n: Dictionary = r.map.floors.slice(2, 5).map(func(row): return row[0]).filter(Run.isFight)[0]
		n.type = "elite"
		r.at = n.id; r.phase = "loadout"
		ok(Run.finishBattle(r, true) and r.offer.buildings.has("h_fire"), "seed %d: the reward still has the copy: %s" % [s, r.offer.buildings])
		met += int(r.offer.buildings.any(Run.isUnique))
	ok(met > 40, "with a unique one in %d of them" % met)
	return true

# two players, each led by their own: the passives and bases are each player's, the shared tower stays the usual one
func _team() -> bool:
	st = Sim.newBattle(["h_fire"], Sim.rollEnemy(5), {"player": {"rules": {"commander": "hadrum"}},
		"coop": [{"ids": ["d_frost", "c_spire"], "enemy": Sim.rollEnemy(6), "player": {"rules": {"commander": "ilvane"}}}]})
	var a: Sim.SideState = st.sides[0]
	var b: Sim.SideState = st.sides[2]
	ok(a.cmd.id == "hadrum" and b.cmd.id == "ilvane" and st.sides[1].cmd == null and st.sides[3].cmd == null, "each player has their own")
	battle(null, ["h_fire"])
	var alone := Sim.towerPower(st, you)
	st = Sim.newBattle(["h_fire"], Sim.rollEnemy(5), {"player": {"rules": {"commander": "hadrum"}}, "coop": [{"ids": ["d_frost"], "enemy": Sim.rollEnemy(6)}]})
	ok(Sim.towerPower(st, st.sides[0]) == alone and st.sides[0].towerEl == "" and not Sim.canRetune(st, st.sides[0]), "the shared tower is the usual one")
	ok(Sim.mineCost(st.sides[0]) * 2 == Sim.mineCost(st.sides[2]), "but the price of a gold mine is each player's own")
	return true

func _runs() -> bool:
	for c in GD.RUN.COMMANDERS:
		var r := Run.newRun(7, 0, c.id)
		ok(r.commander == c.id and r.pool.size() == 1 and r.pool[0].id == c.building and r.crowns == float(c.crowns), c.id + " starts with the own building and %d crowns" % c.crowns)
		for t in 5:
			var x := Run.newRun(7, t + 1, c.id)
			ok(x.pool.size() == 1 and x.tier == t + 1, "%s on tier %d" % [c.id, t + 1])
		var back = RunSave.fromSave(JSON.parse_string(JSON.stringify(r)))
		ok(back.commander == c.id and Run.commander(back).id == c.id, "a save keeps who leads")
	var a := Run.newRun(7)
	ok(not a.has("commander") and a.pool.is_empty() and a.crowns == float(Run.CFG().startCrowns) and Run.commander(a) == null, "a run without one is the usual run")
	ok(Run.commander({"commander": "nobody"}) == null and Run.commander({"commander": null}) == null, "a commander there isn't is none")
	var seen := {}
	for s in 60:
		var r := Run.newRun(s, 0, "magra")
		for it in r.shop.items: seen[it.id] = true
	ok(not GD.COMMANDER_BUILDINGS.any(func(b): return seen.has(b.id)), "no shop sells a commander's building")
	return true

func _markets() -> bool:
	for who in ["ilvane", "magra"]:
		var r := Run.newRun(11, 0, who)
		r.shop = Run.makeShop(r); r.phase = "shop"; r.crowns = 500.0
		var at := -1
		for i in r.shop.items.size(): if r.shop.items[i].kind == "retune": at = i
		ok((at >= 0) == (who == "ilvane"), "%s: the ware is Ilvane's" % who)
		if at < 0: continue
		var e = Run.addToPool(r, "h_fire")
		ok(r.pool[0].element == "Fire", "her Spire takes the element she owns most of")
		ok(not Run.canRetune(r, at, r.pool[0].key) and not Run.shopRetune(r, at, e.key, "Fire") and not Run.shopRetune(r, at, e.key, GD.AETHER) and not Run.shopRetune(r, at, e.key, null), "not the Spire, not the same, not Aether")
		var price: float = r.shop.items[at].price
		ok(Run.shopRetune(r, at, e.key, "Frost") and e.element == "Frost" and r.pool[0].element == "Frost" and r.crowns == 500 - price, "a building changes, and the Spire with it")
		ok(not Run.shopRetune(r, at, e.key, "Fire"), "once a market")
		var before: int = r.shop.items.size()
		if Run.shopReroll(r): ok(r.shop.items.size() == before and r.shop.items[at].kind == "retune" and r.shop.items[at].sold, "a reroll leaves it as it is")
	return true

# the counts on a card, a relic and an event are those you get once the Spire has retuned itself (critic pass 22)
func _counts() -> bool:
	var fresh := func(ids: Array) -> Dictionary:
		var r := Run.newRun(11, 0, "ilvane")
		r.slots = 20
		for id in ids: Run.addToPool(r, id)
		return r
	# what moved between two runs, as the cards say it: {tag: [now, then]}
	var truth := func(was: Dictionary, now: Dictionary, always: Array) -> Dictionary:
		var out := {}
		var a := TagCounts.count(was); var b := TagCounts.count(now)
		for t in GD.FACTIONS + GD.ELEMENTS + [GD.AETHER]:
			var k: String = ("f" if t in GD.FACTIONS else "e") + t
			if t in always or a.get(k, 0) != b.get(k, 0): out[t] = [a.get(k, 0), b.get(k, 0)]
		return out
	var r: Dictionary = fresh.call(["h_fire", "e_fire", "u_shadow", "b_shadow"])
	ok(r.pool[0].element == "Fire" and TagCounts.count(r).eFire == 3, "the Spire counts as Fire")
	var said := TagCounts.brings(r, GD.DEF.h_shadow)
	ok(said == {"Humans": [1, 2], "Shadow": [2, 4], "Fire": [3, 2]}, "a Shadow building takes the Spire with it: %s" % said)
	for b in GD.BUILDINGS:   # whatever is offered
		var x: Dictionary = r.duplicate(true)
		Run.addToPool(x, b.id)
		said = TagCounts.brings(r, b)
		ok(said == truth.call(r, x, [b.faction, b.element]), "%s brings %s, really %s" % [b.id, said, truth.call(r, x, [b.faction, b.element])])
	for id in ["r_shadow", "r_fire", "r_storm"]:
		var x: Dictionary = r.duplicate(true)
		x.phase = "reward"; x.offer = {"kind": "elite", "relics": [id], "buildings": []}
		ok(Run.pick(x, "relic", 0), "took " + id)
		said = TagCounts.relic_brings(r, id)
		ok(said == truth.call(r, x, [Run.RELIC(id).tag]), "%s brings %s, really %s" % [id, said, truth.call(r, x, [Run.RELIC(id).tag])])
		ok(x.pool[0].element == ("Shadow" if id == "r_shadow" else "Fire"), "and the Spire has turned with it")
	var key = r.pool[1].key   # h_fire
	for to in ["Shadow", "Storm"]:   # the event and Ilvane's own ware
		var x: Dictionary = r.duplicate(true)
		x.phase = "event"; x.event = {"kind": "retag", "keys": [key]}
		ok(Run.eventChoose(x, {"key": key, "tag": to}), "becomes " + to)
		for t in [to, "Fire"]:
			said = {t: TagCounts.retag_brings(r, key, "element", t, to)}
			ok(said[t] == [TagCounts.count(r).get("e" + t, 0), TagCounts.count(x).get("e" + t, 0)], "to %s: %s" % [to, said])
	var y: Dictionary = r.duplicate(true)
	y.pool[1].merge(Run.starTurned(y.pool[1]), true)
	Run.tune(y)
	said = TagCounts.star_brings(r, key)
	ok(said == truth.call(r, y, [GD.AETHER]), "the Hollow Star: %s" % said)
	return true
