# The relics that change how you play (Evan, 2026-12-25: "More relics", new kinds): what each one does in a battle, for either side, and
# what an offer holds: never more than one relic that counts as one more building.
#   godot --headless --path . -s godot/tests/relics_test.gd
extends "res://godot/tests/test.gd"

var C: Dictionary
var st: Dictionary

func run() -> bool:
	C = GD.CFG
	_stats()
	_gold()
	_spawns()
	_blows()
	_rounds()
	_offers()
	_second()
	return true

# a battle with these relics on your side, and gold and room for everything
func battle(rules: Array, ids: Array, foe := []) -> Sim.SideState:
	var on := {}
	for r in rules: on[r] = 1
	st = Sim.newBattle(ids, {"pool": foe, "opening": [], "seed": 5}, {"echo": {"rounds": []}, "player": {"rules": on}})
	var s: Sim.SideState = st.sides[0]
	s.gold = 1e6
	for y in int(C.gridH):
		for x in int(C.gridW): s.unlocked[Vector2i(x, y)] = true
	return s

func put(id: String, x: int, y: int, rot := 0) -> Sim.Building:
	var b = Sim.place(st, 0, id, x, y, rot)
	ok(b != null, "%s fits at %d, %d" % [id, x, y])
	return b

func level(b: Sim.Building, to: int, path := "A") -> void:
	while b.level < to: ok(Sim.upgrade(st, 0, b.uid, path), "an upgrade")

func unit(owner: int, p: float, faction = null, element = null, traits := {}) -> Sim.Unit:
	return Sim.makeUnit(st, owner, {"name": "Test", "kind": "melee", "hp": 1e6, "dmg": 100.0, "ivl": 1.0, "rng": 2.0, "spd": 1.0, "dt": "Slashing", "at": "Medium", "traits": traits},
		p, null, faction, element, false, 0.0)

func blow(a: Sim.Unit, b: Sim.Unit) -> float:
	var had := b.hp
	Sim.hitUnit(st, a, b)
	return had - b.hp

func start() -> void:
	st.phase = "combat"; st.t = 0.0
	Sim.indexUnits(st); st.posIndex.load(st)

func _stats() -> void:
	var s := battle(["both"], ["h_fire"])
	var b := put("h_fire", 0, 0)
	level(b, int(C.pathLevel) - 1)
	ok(Sim.needsPath(b, b.level + 1) and not Sim.upgrade(st, 0, b.uid), "the first path is a pick, as without it")
	level(b, int(C.bothLevel) - 1, "B")
	var t: Dictionary = Sim.effectiveSpec(s, b).traits
	ok(not t.has("volley") and t.has("markBurn"), "one path below the level")
	level(b, int(C.bothLevel))
	t = Sim.effectiveSpec(s, b).traits
	ok(t.has("volley") and t.has("markBurn") and b.path == "B", "both paths from it on")

	s = battle(["hermit"], ["h_fire", "h_storm"])
	b = put("h_fire", 0, 0)
	var plain: Dictionary = Sim.effectiveSpec(s, b)
	s.rules.erase("hermit")
	var without: Dictionary = Sim.effectiveSpec(s, b)
	ok(near(plain.hp, without.hp * (1 + C.hermit)) and near(plain.dmg, without.dmg * (1 + C.hermit)), "alone: more health and damage")
	s.rules.hermit = 1
	put("h_storm", 1, 0)
	ok(near(Sim.effectiveSpec(s, b).hp, without.hp), "nothing with a building beside it")

	s = battle(["drill"], ["h_fire", "e_storm", "h_storm"])
	b = put("h_fire", 0, 0)
	ok(near(Sim.effectiveSpec(s, b).ivl, GD.DEF.h_fire.unit.ivl / (1 + C.drill)), "one unit type: faster")
	put("h_storm", 4, 4)
	ok(near(Sim.effectiveSpec(s, b).ivl, GD.DEF.h_fire.unit.ivl), "two types: not")

	s = battle(["keystone"], ["h_fire"])
	b = put("h_fire", 0, 0)
	var hp: float = Sim.effectiveSpec(s, b).hp
	ok(Sim.upgradeTower(st, 0) and near(Sim.effectiveSpec(s, b).hp, hp * (1 + C.keystone)), "a tower upgrade strengthens units")
	Sim.upgradeTower(st, 0)
	var e: Sim.SideState = st.sides[1]
	e.rules.keystone = 1
	Sim.setBase(st, 1, Sim.snapshot(s))
	ok(near(Sim.effectiveSpec(e, e.placed[0]).hp, hp * (1 + 2 * C.keystone)), "an Echo's too")

	# Brotherhood Banner
	s = battle(["lone"], ["h_fire", twin_of("h_fire"), "h_storm"])
	b = put("h_fire", 0, 0); hp = Sim.effectiveSpec(s, b).hp
	put("h_storm", 3, 0); ok(near(Sim.effectiveSpec(s, b).hp, hp), "one of each: nothing")
	var c := put("h_fire#test", 3, 3)
	for x in [b, c]: ok(near(Sim.effectiveSpec(s, x).hp, hp * (1 + C.lone)), "two of it: both are stronger")

	# Mason's Level
	for id in GD.DEF:
		var d: Dictionary = GD.DEF[id]
		if d.get("unit") == null: continue
		ok(Sim.large(d) == (d.cells.size() >= C.masonMin), "%s: %d tiles" % [id, d.cells.size()])
	var small: String = GD.DEF.keys().filter(func(id): return GD.DEF[id].kind == "spawner" and GD.DEF[id].rarity == "Bronze" and not Sim.large(GD.DEF[id]))[0]
	var big: String = GD.DEF.keys().filter(func(id): return GD.DEF[id].rarity == "Bronze" and Sim.large(GD.DEF[id]))[0]
	for id in [small, big]:
		s = battle(["mason"], [id]); b = put(id, 0, 0)
		var got: Dictionary = Sim.effectiveSpec(s, b)
		s.rules.erase("mason")
		ok(near(got.dmg / Sim.effectiveSpec(s, b).dmg, 1 + C.mason if id == big else 1.0) and near(got.hp, Sim.effectiveSpec(s, b).hp), "%s: %s" % [id, got.dmg])

func _gold() -> void:
	var s := battle(["twin"], ["h_fire", "h_fire#2"] if GD.DEF.has("h_fire#2") else ["h_fire", twin_of("h_fire")])
	ok(near(Sim.cost(s, s.loadout[0]), GD.DEF.h_fire.cost), "the first costs the same")
	put(s.loadout[0].id, 0, 0)
	ok(near(Sim.cost(s, s.loadout[1]), Sim.priced(GD.DEF.h_fire.cost * C.twinCost)), "the copy costs less")
	# the full price stays in the base whichever copy is sold, so selling the first and placing it again gives no gold
	put(s.loadout[1].id, 3, 0)
	var had: float = s.gold
	Sim.sell(st, 0, s.placed[0].uid)
	put(s.loadout[0].id, 0, 0)
	ok(near(s.gold, had), "sold and placed again: %s gold, then %s" % [had, s.gold])
	ok(near(s.placed[0].spent + s.placed[1].spent, GD.DEF.h_fire.cost + Sim.priced(GD.DEF.h_fire.cost * C.twinCost)), "and both have cost what they cost before")
	for b in s.placed: b.placedRound = 0
	had = s.gold
	var first: Sim.Building = s.placed[0] if s.placed[0].price > s.placed[1].price else s.placed[1]
	Sim.sell(st, 0, first.uid)
	put(first.def.id, first.x, first.y)
	ok(s.gold <= had, "nor in a later round")
	# a copy bought today doesn't turn yesterday's half refund into a whole one
	var full := []
	for order in [[0, 1, 2], [2, 1, 0], [1, 0, 2]]:
		s = battle(["twin"], ["h_frost", twin_of("h_frost"), twin_of("h_frost#test")])
		var l: Array = range(3).map(func(i): return put(s.loadout[i].id, 0, 0) if i == 0 else Sim.place(st, 0, s.loadout[i].id, spot(s, s.loadout[i])[0], spot(s, s.loadout[i])[1], spot(s, s.loadout[i])[2]))
		l[0].placedRound = 0
		had = s.gold
		for i in order: ok(Sim.sell(st, 0, l[i].uid), "sold")
		full.append(s.gold - had)
	ok(full.max() - full.min() <= 2 and full.max() <= GD.DEF.h_frost.cost * (C.sellLater + 2 * C.twinCost), "in whatever order they are sold: %s" % [full])

	s = battle(["hammer"], ["h_fire"])
	var q := put("h_fire", 0, 0)
	var price := func(rules: Dictionary) -> float:
		var was = s.rules
		s.rules = rules
		var c := Sim.upgradeCost(s, q)
		s.rules = was
		return c
	level(q, int(C.hammerFrom) - 1)
	ok(near(price.call(s.rules), price.call({})), "the first levels cost the same")
	level(q, int(C.hammerFrom))
	ok(absf(price.call(s.rules) - price.call({}) * C.hammerCost) <= C.priceStep / 2, "the later ones less")


static func twin_of(id: String) -> String:
	var d: Dictionary = GD.DEF[id].duplicate()
	d.base = Sim.base_id(d); d.id = id + "#test"
	GD.DEF[d.id] = d
	return d.id

func _spawns() -> void:
	var s := battle(["bell"], ["h_fire"])
	var open := s.unlocked.duplicate()
	put("h_fire", 0, 0)
	Sim.startRound(st)
	var n: int = GD.DEF.h_fire.unit.n
	ok(s.sent == 2 * n, "a new building spawns twice: %d" % s.sent)
	Sim.endRound(st)
	Sim.startRound(st)
	ok(s.sent == 3 * n, "and once from then on")
	# no way to ring twice for one building: not by selling it and placing it again, in that round or a later one, nor by picking it up
	Sim.endRound(st); s.unlocked = open.duplicate(); Sim.sell(st, 0, s.placed[0].uid); put("h_fire", 0, 0); Sim.startRound(st)
	ok(s.sent == 4 * n, "sold and placed again it spawns once: %d" % s.sent)
	Sim.endRound(st); Sim.lift(st, 0, s.placed[0].uid); Sim.startRound(st); Sim.endRound(st)
	s.unlocked = open.duplicate(); ok(Sim.put(st, 0, s.stored[0].uid, 3, 3), "set down"); Sim.startRound(st)
	ok(s.sent == 5 * n, "picked up, and set down in a later round, too: %d" % s.sent)

	s = battle(["horn"], ["h_fire"])
	put("h_fire", 0, 0)
	Sim.startRound(st)
	Sim.tick(st, C.dt)
	ok(s.sent == n and s.hornAt == 0, "no horn while the tower stands well")
	s.towerHp = s.towerMaxHp * C.hornAt
	Sim.tick(st, C.dt)
	ok(s.sent == 2 * n and s.hornAt == 1, "at half health they spawn again")
	Sim.tick(st, C.dt)
	ok(s.sent == 2 * n, "once a battle")

func _blows() -> void:
	battle(["vulture"], ["h_fire"])
	start()
	var a := unit(0, 50.0); var b := unit(1, 51.0)
	var plain := blow(a, b)
	b.hp = b.maxHp * C.vultureAt
	ok(near(blow(a, b), plain), "nothing more at the mark itself")
	ok(near(blow(a, b), plain * (1 + C.vulture)), "more below it")
	b.hp = b.maxHp
	var c := unit(1, 51.0)
	a.traits = {"splash": {"r": 3.0, "pct": 0.5}}
	c.hp = c.maxHp * 0.3
	var hp := c.hp
	ok(near(blow(a, b), plain), "none for a hurt neighbour")
	ok(near(hp - c.hp, plain * 0.5 * (1 + C.vulture)), "which takes more of the splash itself: %s" % (hp - c.hp))
	a.traits = {}
	a.hp = a.maxHp * 0.3
	ok(near(blow(b, a), 100 * float(GD.TYPE_TABLE.Slashing.Medium)), "the enemy hasn't the relic")

	# Balanced Scales
	var s := battle(["scales"], ["h_fire"])
	start()
	a = unit(0, 50.0); b = unit(1, 51.0)
	s.towerHp = 1000.0; st.sides[1].towerHp = 1000.0
	plain = blow(a, b)
	st.sides[1].towerHp = 1001.0; ok(near(blow(a, b), plain * (1 + C.scales)), "behind: more damage")
	st.sides[1].towerHp = 999.0; ok(near(blow(a, b), plain), "ahead: not")

func _rounds() -> void:
	battle(["satchel"], ["h_fire"])
	start()
	var a := unit(0, 50.0); var b := unit(1, 60.0)
	a.hp = 10.0; b.hp = 10.0
	Sim.endRound(st)
	ok(near(a.hp, minf(a.maxHp, 10.0 + a.maxHp * C.satchel)) and b.hp == 10.0, "yours heal at the end of the round, not the enemy's")

func _offers() -> void:
	var most := int(Run.CFG().relicTagMax)
	for seed_v in 40:
		var r := Run.newRun(seed_v + 1)
		for id in ["h_fire", "h_storm", "h_earth", "o_earth"]: Run.addToPool(r, id)
		for n in [2, 3]:
			var got := Run.drawRelics(r, n, 2)
			ok(got.size() == n and got.filter(func(x): return x.has("tag")).size() <= most, "at most %d of the counting kind" % most)
		# with every rule owned the others fill the offer
		r.relics = Run.RELICS().filter(func(x): return x.has("rule")).map(func(x): return x.id)
		ok(Run.drawRelics(r, 3, 2).size() == 3, "an offer is never short while relics are left")

# the second set (Evan, 2026-12-26: "Make more relics")
func _second() -> void:
	var with := func(s: Sim.SideState, b: Sim.Building, rule: String) -> Array:   # [health, damage] with the relic against without
		var a: Dictionary = Sim.effectiveSpec(s, b)
		var was = s.rules.get(rule); s.rules.erase(rule)
		var c: Dictionary = Sim.effectiveSpec(s, b)
		s.rules[rule] = was
		return [a.hp / c.hp, a.dmg / c.dmg]
	var both := func(got: Array, k: float, why: String) -> void: ok(near(got[0], k) and near(got[1], k), "%s: %s" % [why, got])

	# Patchwork Cloak
	var s := battle(["motley"], ["h_fire", "h_storm", "d_fire"])
	var b := put("h_fire", 0, 0)
	both.call(with.call(s, b, "motley"), 1.0, "no bonus yet")
	put("h_storm", 3, 0); put("d_fire", 3, 3)
	ok(Sim.activeBonuses(s) == 2, "Humans and Fire")
	var got: Array = with.call(s, b, "motley")
	ok(near(got[0], 1 + 2 * C.motley) and near(got[1], 1.0), "two bonuses: health alone: %s" % [got])

	# Rough Diamond
	for x in [[[0, 0], true], [[-25, -25], true], [[25, 25], false], [null, true]]:
		var d = Run.defFor({"id": "h_fire", "faction": "Humans", "element": "Fire", "roll": x[0]})
		ok(Sim.rough(d) == x[1] and x[1] == (Run.rollRank(x[0]) <= int(C.gemRank)), "roll %s" % [x[0]])
	for a in range(-8, 9): for e in range(-8, 9):
		var roll := [Run.rollAt(a), Run.rollAt(e)]
		ok(Sim.rough({"roll": roll}) == (Run.rollRank(roll) <= int(C.gemRank)), "as the word on its card says: %s" % [roll])
	ok(not Sim.rough(GD.DEF.q_stag), "a unique has no roll")
	s = battle(["gem"], ["h_fire"])
	both.call(with.call(s, put("h_fire", 0, 0), "gem"), 1 + C.gem, "an average building")

	# Magpie's Nest
	var r := Run.newRun(3)
	r.relics = ["r_nest", "r_fire", "r_bell"]
	ok(Run.relicRules(r).nest == 3, "counts every relic, itself too")
	s = battle(["nest"], ["h_fire"]); b = put("h_fire", 0, 0)
	for n in 8:
		s.rules.nest = n
		got = with.call(s, b, "nest")
		ok(near(got[0], 1.0) and near(got[1], 1 + (n / int(C.nestPer)) * C.nest), "%d relics: %s" % [n, got])

	# Deeproot Acorn
	s = battle(["acorn"], ["h_fire"])
	b = put("h_fire", 0, 0)
	both.call(with.call(s, b, "acorn"), 1.0, "just placed")
	st.round = 4; Sim.setUnlocked(s, 4)
	for y in int(C.gridH): for x in int(C.gridW): s.unlocked[Vector2i(x, y)] = true
	both.call(with.call(s, b, "acorn"), 1 + 3 * C.acorn, "three rounds in place")
	Sim.lift(st, 0, b.uid); Sim.put(st, 0, b.uid, 0, 0)
	both.call(with.call(s, b, "acorn"), 1 + 3 * C.acorn, "picked up and set down where it was")
	Sim.lift(st, 0, b.uid); Sim.put(st, 0, b.uid, 3, 0)
	both.call(with.call(s, b, "acorn"), 1.0, "moved")
	Sim.lift(st, 0, b.uid); Sim.put(st, 0, b.uid, 0, 0)
	both.call(with.call(s, b, "acorn"), 1 + 3 * C.acorn, "and back again before a round was fought")
	Sim.lift(st, 0, b.uid); st.round = 5; Sim.put(st, 0, b.uid, 0, 0); st.round = 4
	both.call(with.call(s, b, "acorn"), 1.0, "but not after a round in the hand")
	b.stood = 1; b.home = []; b.liftRound = 0
	Sim.lift(st, 0, b.uid); Sim.put(st, 0, b.uid, 3, 0)
	Sim.setUnlocked(s, 30)
	both.call(with.call(s, b, "acorn"), 1 + C.acornMax, "no more than the most")

	# Broodmother's Egg
	for id in ["h_fire", "h_storm", "o_earth", "n_brunna"]:
		var n := []
		for rule in [[], ["egg"]]:
			battle(rule, [id]); put(id, 0, 0); start(); Sim.triggerSide(st, 0)
			n.append(st.units.filter(func(u): return u.owner == 0))
		ok(n[1].size() == n[0].size(), "%s: no more in round 1" % id)
		n.clear()
		for rule in [[], ["egg"]]:
			battle(rule, [id]); put(id, 0, 0); start(); st.round = int(C.eggEvery); st.units.clear(); Sim.triggerSide(st, 0)
			n.append(st.units.filter(func(u): return u.owner == 0))
		var more: int = int(C.eggN) if n[0].size() >= C.eggMin else 0
		ok(n[1].size() == n[0].size() + more and near(n[1][0].maxHp, n[0][0].maxHp), "%s: %d, then %d" % [id, n[0].size(), n[1].size()])

	# Last Horn: a Titan that sleeps this round comes too, as strong as the last one that woke
	for x in [[1, 1.0], [2, 1.0], [4, 1.0], [7, 1.3]]:
		s = battle(["horn"], ["h_fire", "c_cradle"]); put("h_fire", 0, 0); b = put("c_cradle", 3, 3)
		var one: Dictionary = Sim.effectiveSpec(s, b)
		st.round = x[0]; start(); s.towerHp = s.towerMaxHp * C.hornAt - 1
		Sim.tick(st, float(C.dt))
		var l: Array = st.units.filter(func(u): return u.src == b.uid)
		ok(l.size() == 1 and near(l[0].maxHp, one.hp * C.hornHp * x[1]) and l[0].nth >= 1, "round %d: the Titan wakes: %s" % [x[0], l.map(func(u): return [u.maxHp, u.nth])])
		ok(st.units.filter(func(u): return u.owner == 0).size() > 1, "with the others")

