# One placement for each copy you own, and stat rolls (Evan, 2026-12-21).
extends "res://godot/tests/test.gd"

const S := "h_fire"
const A := "h_shadow"

func run() -> bool:
	var run_ := Run.newRun(5)
	run_.pool = []
	var n := [0]
	var own := func(id, roll = null, extra := {}):
		n[0] += 1
		var e := {"key": "c%d" % n[0], "id": id, "head": 0, "faction": GD.DEF[id].faction, "element": GD.DEF[id].element}
		if roll != null: e.roll = roll
		e.merge(extra, true)
		run_.pool.append(e)
	own.call(S); own.call(S); own.call(S, [25, -25]); own.call(S, [25, -25], {"head": 2}); own.call(S, null, {"faction": "Orcs"}); own.call(A, [-25, -25]); own.call("h_earth")
	# every copy is its own building in battle, and its id says everything about it
	var defs := Run.battleDefs(run_.pool)
	var ids := defs.map(func(d): return d.id)
	var kinds := {}
	for id in ids: kinds[id] = true
	ok(kinds.size() == ids.size() and ids[0] == S, "copies told apart: " + str(ids))
	var was := JSON.stringify(defs)
	for id in GD.DEF.keys():
		if "#" in id: GD.DEF.erase(id)
	ok(JSON.stringify(ids.map(func(id): return Run.defForId(id))) == was, "ids read back the same after a restart")
	for bad in ["h_fire#-#Humans#Fire#28_0", "h_fire#-#Humans#Fire#5_0", "h_fire#-#Humans#Fire#40_0", "h_fire#-#Humans#Fire#10", "h_fire#-#Humans#Fire#1e1_0", "h_shadow#-#Humans#Shadow#5",
			"h_fire#-#Humans#Fire##1", "h_fire#-#Humans#Fire##x", "h_fire#-#Humans#Fire#NaN_0"]:
		ok(Run.defForId(bad) == null, "refused: " + bad)
	var u: Dictionary = GD.DEF[S].unit.duplicate()
	var d2: Dictionary = Run.defForId(ids[2])
	ok(near(d2.unit.hp, u.hp * 1.25) and near(d2.unit.dmg, u.dmg * 0.75) and d2.unit.ivl == u.ivl and d2.cost == GD.DEF[S].cost and GD.DEF[S].unit.hp == u.hp, "a roll changes health and damage only")
	# a battle: each copy goes down once, the price climbs over copies, and selling hands the copy back
	var st := Sim.newBattle(ids, Sim.rollEnemy(3), {"player": {"head": {ids[3]: 2}}})
	var side: Sim.SideState = st.sides[0]
	side.gold = 1e5
	open_all(side)
	var put := func(id):
		var p = spot(side, GD.DEF[id])
		return Sim.place(st, 0, id, p[0], p[1], p[2]) if p != null else null
	var b0 = put.call(ids[0])
	ok(b0 != null and put.call(ids[0]) == null and Sim.usedUp(side, GD.DEF[ids[0]]) and not Sim.usedUp(side, GD.DEF[ids[1]]), "one placement for each copy")
	ok(Sim.cost(side, GD.DEF[ids[1]]) == roundf(GD.DEF[S].cost * (1 + GD.CFG.copyStep)), "the second copy costs more")
	var b1 = put.call(ids[1])
	var b3 = put.call(ids[3])
	ok(b3 != null and b3.level == 3, "a head start goes to its own copy")
	ok(side.counts.get("Humans") == 1 and side.counts.get("Fire") == 1, "copies count once for bonuses")
	# the inventory counts tags as the battle does: relics that add one, and copies once whatever they rolled (critic pass 13)
	const TagCounts := preload("res://godot/ui/core/tag_counts.gd")
	var inv := Run.newRun(6)
	inv.pool = []
	inv.slots = 40
	for x in [["b_shadow", [25, 25]], ["b_shadow", [-19, -19]], ["b_light", null], ["b_earth", null], ["u_shadow", null], ["h_shadow", null]]:
		Run.addToPool(inv, x[0], x[1])
	inv.relics = Run.RELICS().filter(func(x): return x.get("tag") in ["Shadow", "Storm"]).map(func(x): return x.id)
	var shown: Dictionary = TagCounts.count(inv)
	var bt := Sim.newBattle(Run.battleDefs(inv.pool).map(func(d): return d.id), Sim.rollEnemy(3), {"player": {"tagBonus": Run.tagBonus(inv)}})
	var bs: Sim.SideState = bt.sides[0]
	bs.gold = 1e6
	open_all(bs)
	for d in bs.loadout:
		var at = spot(bs, d)
		ok(at != null and Sim.place(bt, 0, d.id, at[0], at[1], at[2]) != null, "placed " + d.name)
	ok(bs.placed.size() == inv.pool.size() and shown.size() == bs.counts.size(), "every building stands: %d of %d" % [bs.placed.size(), inv.pool.size()])
	for tag in bs.counts: ok(shown.get(("f" if tag in GD.FACTIONS else "e") + tag) == bs.counts[tag], "the inventory shows %s %s, the battle counts %s" % [tag, shown.get("e" + tag, shown.get("f" + tag)), bs.counts[tag]])
	ok(shown.eShadow == 4 and shown.eStorm == 1 and shown.fBeastkin == 3, "two rolled copies count once, a relic adds one: %s" % shown)
	# a card on offer says what it brings each count to, and a building waiting in the inventory counts already
	for x in [["de_shadow", null], ["b_shadow", [9, 9]], ["d_storm", null], ["e_frost", null]]:
		var d: Dictionary = Run.offerDef(x[0], x[1])
		var brings: Dictionary = TagCounts.brings(inv, d)
		var after: Dictionary = TagCounts.count(inv, d)
		for tag in [d.faction, d.element]:
			var k: String = ("f" if tag == d.faction else "e") + tag
			ok(brings[tag] == [shown.get(k, 0), after[k]], "%s brings %s to %s" % [x[0], tag, brings[tag]])
			ok(after[k] == shown.get(k, 0) + (0 if x[0] == "b_shadow" else 1), "%s: %s goes from %d to %d" % [x[0], tag, shown.get(k, 0), after[k]])
	# so does a relic (Evan, 2026-12-22: "Yes, show it there too"), and changing a building's faction or element
	for r in Run.RELICS():
		var rb: Dictionary = TagCounts.relic_brings(inv, r.id)
		var with := inv.duplicate(true)
		with.relics.append(r.id)
		var t = r.get("tag")
		var k: String = ("f" if t in GD.FACTIONS else "e") + str(t)
		if r.get("rule") == "allied":
			for tag in Sim.topTags(inv.pool.map(func(e): return Run.defFor(e))):
				k = ("f" if tag in GD.FACTIONS else "e") + tag
				ok(rb[tag] == [shown[k], shown[k] + 1] and TagCounts.count(with)[k] == shown[k] + 1, "%s brings %s" % [r.id, rb])
			continue
		ok(rb == ({} if not t else {t: [shown.get(k, 0), TagCounts.count(with)[k]]}), "%s brings %s" % [r.id, rb])
	for e in inv.pool:
		for axis in ["faction", "element"]:
			for tag in (GD.FACTIONS if axis == "faction" else GD.ELEMENTS):
				if tag == e[axis]: continue
				var changed := inv.duplicate(true)
				changed.event = {"kind": "retag", "keys": [e.key]}
				changed.phase = "event"
				ok(Run.eventChoose(changed, {"key": e.key, "tag": tag}), "%s becomes %s" % [e.id, tag])
				var then: Dictionary = TagCounts.count(changed)
				for x in [tag, e[axis]]:
					var k: String = axis[0] + x
					var said: Array = TagCounts.retag_brings(inv, e.key, axis, x, tag)
					ok(said == [shown.get(k, 0), then.get(k, 0)], "%s to %s: %s goes %s, really %s to %s" % [e.id, tag, x, said, shown.get(k, 0), then.get(k, 0)])
	# levels grow a rolled building in step: the roll stays the same share at every level
	var s1 = Sim.effectiveSpec(side, b3, 1)
	var s5 = Sim.effectiveSpec(side, b3, 5)
	var p1 = Sim.effectiveSpec(side, b1, 1)
	var p5 = Sim.effectiveSpec(side, b1, 5)
	ok(near(s1.hp / p1.hp, 1.25) and near(s5.hp / p5.hp, 1.25) and near(s5.dmg / p5.dmg, 0.75), "a roll holds at every level")
	Sim.sell(st, 0, b3.uid)
	ok(put.call(ids[4]) != null and side.counts.get("Orcs") == 1 and side.counts.get("Fire") == 1 and side.counts.get("Humans") == 1, "a retagged copy counts for its new tag")
	ok(Sim.sell(st, 0, b0.uid) and put.call(ids[0]) != null, "a sold copy can be placed again")
	ok(near(Sim.supRoll(GD.DEF[ids[5]]), 0.75) and Sim.supRoll(GD.DEF[A]) == 1, "an aura rolls the damage it adds")
	# rolls are spread evenly over the whole range
	var C := Run.CFG()
	var M := int(C.rollMax)
	var every := range(-int(C.rollSteps), int(C.rollSteps) + 1).map(Run.rollAt)
	var seen := {}
	var total := 0
	C.traitChance = 0.0   # a trait brings a high roll down (traits_test.gd)
	for s in range(1, 401):
		for it in Run.newRun(s).shop.items:
			for x in it.roll.slice(0, 2):   # a third number marks Aether
				seen[int(x)] = seen.get(int(x), 0) + 1
				total += 1
	var steps := every.size()
	ok(M == 25 and steps == 17 and seen.keys().all(func(x): return x in every) and seen.size() == steps and seen.values().all(func(c): return c > total * 0.7 / steps and c < total * 1.3 / steps), "even rolls " + str(seen))
	# how good a roll is: the seven ranks, and how often each turns up over every pair of rolls
	var odds := [0, 0, 0, 0, 0, 0, 0]
	for a in every:
		for b in every: odds[Run.rollRank([a, b])] += 1
	ok(odds == [37, 68, 79, 60, 35, 9, 1], "rank odds " + str(odds))
	var Looks = load("res://godot/battle/unit_looks.gd")
	ok(Looks.made_of(null) == 0 and Looks.made_of([M, M]) == Looks.FLAWLESS and Looks.made_of([M, every[-2]]) == Looks.MASTER and Looks.made_of([-M, -M]) == -2, "a roll's look: plain, special only at the top")
	ok(Run.rollRank(null) == 2 and Run.rollRank([M, M]) == 6 and Run.rollRank([-M, -M]) == 0 and Run.statRank(M) == 5 and Run.statRank(0) == 2 and Run.statRank(-M) == 0, "ranks")
	ok(near(Run.offerDef(S, [25, 0]).unit.hp, u.hp * 1.25) and Run.offerDef(S, [0, 0]).id == S, "a card on offer shows its rolled numbers")
	return true
