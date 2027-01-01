# Traits: now and then a building is found with one special for its units (the critic's pick from the loot research, 2026-12-24).
# A trait or a high roll, never both.
extends "res://godot/tests/test.gd"

const RunBot := preload("res://godot/bots/run_bot.gd")
const RANK := 2

func run() -> bool:
	_finding()
	_owning()
	_ids()
	_battle()
	return true

func own(id: String, t = "", roll = null, extra := {}) -> Dictionary:
	var e := {"key": "t%d" % randi(), "id": id, "head": 0, "faction": GD.DEF[id].faction, "element": GD.DEF[id].element}
	if roll != null: e.roll = roll
	if t != "": e.trait = t
	return e.merged(extra, true)

# ---------- how often, on what, and never with a high roll ----------
func _finding() -> void:
	var C := Run.CFG()
	ok(int(C.traitRank) == RANK and C.rollRanks[RANK].name == "Average", "Average at best")
	for t in Run.TRAITS():
		ok(t.never.all(func(id): return GD.DEF.has(id)) and t.text != "" and t.gives.size() == 1, t.id)
		ok(Run.capRoll([25, 25], RANK).all(func(x): return x > 0) and Run.rollRank(Run.capRoll([25, -6], RANK)) == RANK, "a high roll comes down only as far as it must")
	var r := Run.newRun(11)
	var n := 0
	var seen := {}
	for i in 12000:
		var x: Array = Run.rollFor(r, "h_fire")
		if Run.traitOf(x) == "": ok(x.size() == 2 or Run.isAether(x), "a plain roll"); continue
		n += 1
		seen[x[3]] = seen.get(x[3], 0) + 1
		ok(Run.rollRank(x) <= RANK and not Run.isAether(x) and x.slice(0, 2).all(func(v): return Run.isStep(int(v))), "Average or worse: " + str(x))
	ok(absf(n / 12000.0 - float(C.traitChance)) < 0.015, "one in six: %d of 12000" % n)
	ok(seen.size() == Run.TRAITS().size() and seen.values().all(func(c): return absf(c * seen.size() / float(n) - 1) < 0.2), "each as often: " + str(seen))
	# the rest of a seed's run is what it was
	var was = C.traitChance
	C.traitChance = 0.0
	var plain := Run.newRun(77)
	C.traitChance = 1.0
	var all := Run.newRun(77)
	ok(all.rng == plain.rng and all.shop.items.map(func(x): return x.id) == plain.shop.items.map(func(x): return x.id), "the same shop")
	for k in all.shop.items.size():
		var it: Dictionary = all.shop.items[k]
		var b: Dictionary = GD.DEF[it.id]
		ok((Run.traitOf(it.roll) != "") == (b.kind == "spawner"), "only buildings that send units: " + it.id)
		if Run.rollRank(plain.shop.items[k].roll) <= RANK: ok(it.roll.slice(0, 2) == plain.shop.items[k].roll, "a modest roll stays")
	for b in GD.BUILDINGS:
		for t in Run.TRAITS():
			var can: bool = Run.traitsFor(b.id).any(func(x): return x.id == t.id)
			ok(can == (b.kind == "spawner" and not t.never.has(b.id)), "%s on %s" % [t.id, b.id])
	ok(GD.HERO_BUILDINGS.all(func(b): return not Run.traitsFor(b.id).any(func(t): return t.id == "splitting")), "there is only one of any hero: none can split")
	C.traitChance = was

# ---------- from the offer to the deck, a save, an upgrade ----------
func _owning() -> void:
	var C := Run.CFG()
	var was = C.traitChance
	C.traitChance = 1.0
	var r := Run.newRun(77)
	var i := 0
	while GD.DEF[r.shop.items[i].id].kind != "spawner": i += 1
	var it: Dictionary = r.shop.items[i]
	var shown: Dictionary = Run.offerDef(it.id, it.roll)
	ok(shown.trait == it.roll[3] and shown.unit.traits.has(shown.trait), "the card on offer has it")
	ok(Run.shopBuy(r, i), "bought")
	var e: Dictionary = r.pool[-1]
	ok(e.trait == shown.trait and (not e.has("roll") or e.roll.size() == 2) and is_same(Run.defFor(e), shown), "what you get is what was shown")
	var back := saved(r)
	ok(back.pool[-1].trait == e.trait and Run.defFor(back.pool[-1]).id == shown.id and JSON.stringify(Run.offerDef(back.shop.items[i - 1].id, back.shop.items[i - 1].roll)) == JSON.stringify(Run.offerDef(r.shop.items[i - 1].id, r.shop.items[i - 1].roll)), "a saved run keeps it")
	# an upgrade rolls higher and leaves the trait
	e.roll = [-25, -25]
	Run.upgrade(r, [e])
	ok(e.trait == shown.trait and e.roll.size() == 2 and Run.rollRank(e.roll) >= 2, "upgraded, the trait stays")
	# every other offer
	r.phase = "map"; r.shop = null
	for kind in ["win", "elite", "midboss", "loss"]:
		var o := Run.makeOffer(r, kind)
		for k in o.buildings.size(): ok((Run.traitOf(o.rolls[k]) != "") == Run.isSpawner(o.buildings[k]) or Run.isAether(o.rolls[k]), kind + " offers")
	ok(Run.makeShop(r).items.all(func(x): return x.kind != "building" or (Run.traitOf(x.roll) != "") == Run.isSpawner(x.id) or Run.isAether(x.roll)), "markets")
	C.traitChance = was

# ---------- its battle id says it, and a made-up one is refused ----------
func _ids() -> void:
	var u: Dictionary = GD.DEF.h_fire.unit
	var before := JSON.stringify(u)
	var pool := [own("h_fire", "thorns"), own("h_fire", "thorns"), own("h_fire", "freezing", [6, -6]), own("h_fire"), own("h_fire", "volatile", [25, 25], {"element": GD.AETHER, "head": 1})]
	var defs := Run.battleDefs(pool)
	var ids := defs.map(func(d): return d.id)
	var uniq := {}
	for id in ids: uniq[id] = true
	ok(uniq.size() == ids.size(), "copies told apart: " + str(ids))
	var kept := JSON.stringify(defs)
	for id in GD.DEF.keys():
		if "#" in id: GD.DEF.erase(id)
	ok(JSON.stringify(ids.map(func(id): return Run.defForId(id))) == kept, "ids read back the same after a restart")
	ok(JSON.stringify(u) == before and not u.traits.has("thorns"), "the plain building is untouched")
	ok(near(Run.defForId(ids[0]).unit.hp, u.hp) and Run.defForId(ids[0]).unit.traits.thorns == 0.5, "a trait changes no other number")
	for bad in ["h_fire#-#Humans#Fire###nothing", "h_fire#-#Humans#Fire###", "q_stag#-#Beastkin#Frost###thorns", "o_light#-#Orcs#Light###thorns"]:
		var d = Run.defForId(bad)
		ok(d == null or not d.has("trait"), "refused: " + bad)

# ---------- in battle ----------
func fight(mine: Dictionary) -> Dictionary:
	var st := Sim.newBattle([Run.defFor(mine).id], Sim.rollEnemy(3), {})
	var side: Sim.SideState = st.sides[0]
	side.gold = 1e5
	open_all(side)
	var d: Dictionary = Run.defFor(mine)
	var p = spot(side, d)
	var b = Sim.place(st, 0, d.id, p[0], p[1], p[2])
	return {"st": st, "b": b, "spec": Sim.effectiveSpec(side, b, 1), "side": side}

func _battle() -> void:
	for t in Run.TRAITS():
		var id := "h_earth"
		var a := fight(own(id, t.id))
		ok(a.spec.traits.has(t.id), t.id + " reaches the unit")
		var five = Sim.effectiveSpec(a.side, a.b, 5)
		if t.id == "volatile": ok(near(five.traits.volatile.dmg / a.spec.traits.volatile.dmg, five.hp / a.spec.hp) and a.spec.traits.volatile.dmg == 18, "the explosion grows with the level")
		elif t.id == "shielded": ok(near(five.traits.shielded / a.spec.traits.shielded, five.hp / a.spec.hp) and a.spec.traits.shielded == 32, "so does the shield")
		else: ok(five.traits[t.id] == a.spec.traits[t.id], t.id + " is the same at every level")
	# two units facing each other, one of each side
	var duel := func(t: String) -> Array:
		var a := fight(own("h_earth", t))
		var st: Dictionary = a.st
		st.phase = "combat"; st.units.clear()
		var x: Sim.Unit = Sim.makeUnit(st, 0, a.spec, 48.0, a.b.uid, "Humans", "Earth", false, 0.0)
		var y: Sim.Unit = Sim.makeUnit(st, 1, Sim.effectiveSpec(a.side, a.b, 1).merged({"traits": {}}, true), 49.0, 0, "Humans", "Earth", false, 0.0)
		return [st, x, y]
	var d: Array = duel.call("shielded")
	ok(d[1].shield == 32 and d[2].shield == 0, "a shield of 32")
	d = duel.call("thorns")
	var had: float = d[2].hp
	Sim.hitUnit(d[0], d[2], d[1])
	ok(d[2].hp < had and near(had - d[2].hp, (d[1].maxHp - d[1].hp) * 0.5), "50%% back: lost %s, dealt %s" % [had - d[2].hp, d[1].maxHp - d[1].hp])
	d = duel.call("thorns")
	d[2].rng = 6.0
	had = d[2].hp
	Sim.hitUnit(d[0], d[2], d[1])
	ok(d[2].hp == had, "nothing back to a ranged attacker")
	d = duel.call("vampiric")
	d[1].hp = d[1].maxHp * 0.5
	had = d[1].hp
	Sim.hitUnit(d[0], d[1], d[2])
	ok(near(d[1].hp - had, (d[2].maxHp - d[2].hp) * 0.45), "heals for 45% of its damage")
	d = duel.call("freezing")
	Sim.hitUnit(d[0], d[1], d[2], {"m": 1.0, "lock": 0, "spear": false})
	ok(d[2].frozenT == 3.0, "its first hit freezes for 3s")
	d[2].frozenT = 0.0
	for k in 5: Sim.hitUnit(d[0], d[1], d[2], {"m": 1.0, "lock": 0, "spear": false})
	ok(d[2].frozenT == 0, "and only that one")
	d = duel.call("freezing")
	d[2].invT = 1.0
	Sim.hitUnit(d[0], d[1], d[2])
	d[2].invT = 0.0
	ok(d[2].frozenT == 0, "a blow that doesn't land freezes nobody")
	Sim.hitUnit(d[0], d[1], d[2])
	ok(d[2].frozenT == 3.0, "and the next one, its first hit, does")
	d = duel.call("volatile")
	had = d[2].hp
	Sim.kill(d[0], d[1], d[2], {})
	ok(d[1].dead and d[2].hp < had, "explodes when it dies")
	d = duel.call("volatile")
	d[2].hp = 1.0
	Sim.kill(d[0], d[1], d[2], {})
	ok(d[2].dead and d[0].sides[0].placed[0].kills == 1, "its building gets the kill")
	d = duel.call("splitting")
	var part: float = d[1].traits.splitting; var fell: int = d[0].sides[0].deathsRound
	Sim.kill(d[0], d[1], d[2], {})
	var two: Array = d[0].units.filter(func(u): return u.piece)
	ok(two.size() == 2 and two.all(func(u): return u.side == 0 and u.name == d[1].name and near(u.hp, d[1].maxHp * part) and near(u.dmg, d[1].dmg * part) and u.rad < d[1].rad), "two small copies: %d" % two.size())
	ok(two.all(func(u): return not u.traits.has("splitting") and not u.bounty) and d[0].sides[0].deathsRound == fell + 1, "that don't split again and pay nothing")
	Sim.kill(d[0], two[0], d[2], {})
	ok(d[0].units.filter(func(u): return u.piece and not u.dead).size() == 1 and d[0].sides[0].deathsRound == fell + 1, "and their deaths count for nothing")
	_splits()

# Splitting with what else a unit can have: every unit splits once, and a small copy has the small share of whatever grows with its health and damage
func _splits() -> void:
	var fall := func(more: Dictionary, with := {}) -> Array:   # [state, the unit, its copies, all that came of it]
		var a := fight(own("h_earth", "splitting"))
		var st: Dictionary = a.st
		st.phase = "combat"; st.units.clear()
		for k in with: st.sides[0][k] = with[k]
		var x: Sim.Unit = Sim.makeUnit(st, 0, a.spec.merged({"traits": a.spec.traits.merged(more)}, true), 48.0, a.b.uid, "Humans", "Earth", false, 0.0)
		x.champion = true; x.nth = 2
		Sim.kill(st, x, null, {})
		return [st, x, st.units.filter(func(u): return u.piece), st.units.filter(func(u): return u != x)]
	var part: float = Run.TRAIT("splitting").gives.splitting
	var d: Array = fall.call({"volatile": {"r": 3, "dmg": 200}, "deathBurst": {"r": 3, "dmg": 100}, "shielded": 40.0, "coins": 50})
	ok(d[2].size() == 2 and d[2].all(func(u): return near(u.traits.volatile.dmg, 200 * part) and near(u.traits.deathBurst.dmg, 100 * part) and near(u.shield, 40 * part) and not u.traits.has("coins")), "small explosions and shields, and no coins")
	ok(d[1].traits.volatile.dmg == 200 and d[2].all(func(u): return u.champion and u.nth == 2), "of a champion, small champions")
	var lamp := {"uniq": {"q_lantern": Sim.Building.new()}}
	d = fall.call({"summonOnDeath": 1}, lamp)
	var back: Array = d[3].filter(func(u): return not u.piece)
	ok(d[2].size() == 2 and back.size() == 1 and back[0].name == d[1].name and not back[0].traits.has("splitting"), "the Widow's Lantern brings it back whole, and it doesn't split again")
	d = fall.call({"summonOnDeath": 1})
	ok(d[3].filter(func(u): return u.name == "Skeleton").size() == 1, "one Skeleton rises, as without the trait")
	Sim.kill(d[0], d[2][0], null, {})
	ok(d[0].units.filter(func(u): return u.name == "Skeleton").size() == 1, "and none from a small copy")
	d = fall.call({"reassemble": true})
	ok(d[0].rubble.size() == 1 and d[2].all(func(u): return not u.traits.has("reassemble")), "a Cobblekin leaves one heap of rubble")
	# Ysolt's gold and what her tower gets come from her own dead only
	var y: Dictionary = fight(own("h_earth", "splitting"))
	var ys: Dictionary = y.st
	ys.phase = "combat"; ys.units.clear()
	ys.sides[0].cmd = GD.RUN.COMMANDERS.filter(func(c): return c.id == "ysolt")[0]
	var gold: float = ys.sides[0].gold
	Sim.kill(ys, Sim.makeUnit(ys, 0, y.spec, 48.0, y.b.uid, "Humans", "Earth", false, 0.0), null, {})
	var once: float = ys.sides[0].gold - gold
	for u in ys.units.filter(func(u): return u.piece): Sim.kill(ys, u, null, {})
	ok(once > 0 and ys.sides[0].gold - gold == once, "Ysolt gets gold for the unit, not for its copies: %s, %s" % [once, ys.sides[0].gold - gold])
