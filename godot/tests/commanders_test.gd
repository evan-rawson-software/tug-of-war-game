# The four commanders (RUN.COMMANDERS): each one's passive, tower, base and building with both its paths, how they meet the battle
# twists, the dares, markets, co-op and the enemy, and that a run saved without one still plays.
extends "res://godot/tests/test.gd"

const TagCounts := preload("res://godot/ui/core/tag_counts.gd")

const Tower := preload("res://godot/battle/battle_tower.gd")
const Value := preload("res://godot/bots/value_bot.gd")

var st: Dictionary
var you: Sim.SideState

func run() -> bool:
	return _data() and _bases() and _magra() and _muster() and _odrane() and _dais() and _ilvane() and _spire() and _hadrum() and _cradle() and _team() and _runs() and _markets() and _counts()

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
	ok(GD.RUN.COMMANDERS.map(func(c): return c.id) == ["magra", "odrane", "ilvane", "hadrum"], "four commanders")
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
		to_round(2)
		ok(you.unlocked.size() == g[0].size() + int(c.per), c.id + ": %d more in round 2" % c.per)
		Sim.setUnlocked(you, 99)
		ok(you.unlocked.size() == seen.size(), c.id + ": and in time all of them")
		ok(st.sides[1].cmd == null and st.sides[1].unlocked.size() != 0, "the enemy has the usual base")
		battle(c.id, ["h_fire"], {"twists": ["tight"]})
		ok(you.unlocked.size() == int(st.twists.tight.start) or you.unlocked.size() == GD.grid_for(int(st.twists.tight.start))[0].size(), c.id + ": Tight Quarters is as tight as ever")
		for s in 12:
			st = Sim.newBattle(["h_fire"], Sim.rollEnemy(s), {"seed": s, "twists": ["ley"], "player": {"rules": {"commander": c.id}}})
			Sim.setUnlocked(st.sides[0], 99)
			var row := int(st.twists.ley.row)
			ok(st.sides[0].unlocked.keys().any(func(t): return t.y == row), "%s reaches the glowing row %d" % [c.id, row])
	return true

func _magra() -> bool:
	battle("magra", ["h_fire", "d_frost"])
	var full: float = GD.DEF.h_fire.cost
	ok(Sim.cost(you, GD.DEF.h_fire) == Sim.jround(full * 0.75), "the first building costs a quarter less")
	var gold: float = you.gold
	var b := put("h_fire")
	ok(gold - you.gold == Sim.jround(full * 0.75) and Sim.cost(you, GD.DEF.d_frost) == float(GD.DEF.d_frost.cost), "and only the first")
	Sim.sell(st, 0, b.uid)
	ok(you.gold == gold and Sim.cost(you, GD.DEF.h_fire) == Sim.jround(full * 0.75), "taken back, the price is back")
	b = put("d_frost")
	battle(null, ["d_frost"])
	var usual := put("d_frost")
	ok(absf(Sim.upgradeCost(you, usual) * float(GD.commander("magra").v.upgrades) - Sim.upgradeCost(_side("magra"), usual)) <= 1, "upgrades cost her more")
	battle("magra", ["h_fire", "d_frost"])
	ok(Sim.towerPower(st, you) == Sim.C("towerDmg") - 15, "her tower starts weak")
	put("h_fire"); put("d_frost")
	ok(Sim.towerPower(st, you) == Sim.C("towerDmg") - 15 + 6, "and gains 3 for each building")
	to_round(2)
	ok(Sim.dealOpen(you), "a new round, a new discount")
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
	return true

func _ilvane() -> bool:
	battle("ilvane", ["d_frost", "h_fire", "o_fire"])
	ok(you.towerEl == "Fire" and you.towerMaxHp == Sim.C("towerHp") - 1500 and you.towerHp == you.towerMaxHp, "her tower is of the element she brings most of, with less life")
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
		var every := 5 if path == "A" else 8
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
	for n in [1, 4, 8]: ok(Sim.baseIncome(n, you) == Sim.baseIncome(n) - 15 + 5 * (n - 1), "income in round %d" % n)
	ok(Sim.incomePreview(st.sides[1], 3) == Sim.baseIncome(3) + st.sides[1].bonusIncome + Sim.C("mineIncome") * st.sides[1].mine, "the enemy's is the usual")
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
					Sim.indexUnits(st)
					Sim.kill(st, mine[0], null, {})
					ok(foe.stunT > 0, "Last tremor stuns")
			while st.phase == "combat":
				Sim.tick(st, 0.05)
				for s in st.sides: s.towerHp = s.towerMaxHp
			st.units = st.units.filter(func(u): return u.src != b.uid)   # one that lived would march on
		ok(hp.size() == 2 and absf(hp[6] / hp[3] - (1.5 if path == "B" else 1.3)) < 0.01, "path '%s': the second is stronger: %s" % [path, hp])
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
	ok(Sim.baseIncome(1, st.sides[0]) == Sim.baseIncome(1) - 15 and Sim.baseIncome(1, st.sides[2]) == Sim.baseIncome(1), "but the income is each player's own")
	return true

func _runs() -> bool:
	for c in GD.RUN.COMMANDERS:
		var r := Run.newRun(7, 0, c.id)
		ok(r.commander == c.id and r.pool.size() == 1 and r.pool[0].id == c.building and r.crowns == float(c.crowns), c.id + " starts with the own building and %d crowns" % c.crowns)
		for t in 5:
			var x := Run.newRun(7, t + 1, c.id)
			ok(x.pool.size() == 1 and x.tier == t + 1, "%s on tier %d" % [c.id, t + 1])
		var back = Run.fromSave(JSON.parse_string(JSON.stringify(r)))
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
		for t in GD.FACTIONS + GD.ELEMENTS:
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
	ok(said == truth.call(r, y, Sim.topElements(Sim.tagCounts(y.pool.map(func(p): return Run.defFor(p)), {}))), "the Hollow Star: %s" % said)
	return true
