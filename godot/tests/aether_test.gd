# Aether, the rare seventh element (Evan, 2026-12-22): "does +10% to all elements", "a 1% chance", "The tower cannot become this
# element"; and since 2026-12-30: "Instead of counting as another element, it counts as its own special element that has bonuses at 1, 2 and 3
# buildings. Aether cannot be chosen as a tower upgrade or in other situations unless its explicitly intended". The bonus: "Starlight".
extends "res://godot/tests/test.gd"

const TagCounts := preload("res://godot/ui/core/tag_counts.gd")
const Value := preload("res://godot/bots/value_bot.gd")
const RunBot := preload("res://godot/bots/run_bot.gd")
const A := GD.AETHER

func run() -> bool:
	_finding()
	_counting()
	_battle()
	_starlight()
	_tamed()
	_events()
	_looks()
	_tower()
	_everywhere()
	return true

func own(id: String, el = null, roll = null) -> Dictionary:
	var e := {"key": "a%d" % randi(), "id": id, "head": 0, "faction": GD.DEF[id].faction, "element": el if el != null else GD.DEF[id].element}
	if roll != null: e.roll = roll
	return e
func def(id: String, el = null) -> Dictionary: return Run.defFor(own(id, el))
func counts(list: Array, bonus = null) -> Dictionary: return Sim.tagCounts(list, bonus)

# ---------- how often it turns up, and that it stays Aether from the offer to the battle ----------
func _finding() -> void:
	ok(not GD.ELEMENTS.has(A) and GD.ELEMENTS.size() == 6 and GD.steps(A) == [1, 2, 3] and GD.steps("Fire") == [2, 4, 6], "it is no seventh among the six")
	ok(Run.CFG().aetherChance == 0.01 and Run.CFG().aetherMore == 0.05 and GD.CFG.aetherDmg == 1.1, "1% and 10%")
	var r := Run.newRun(11)
	var n := 0
	for i in 60000: n += int(Run.isAether(Run.rollFor(r)))
	ok(n > 500 and n < 700, "about 1%% of offers: %d of 60000" % n)
	# aetherMore comes on top once you own one, and only then
	ok(is_equal_approx(Run.aetherChance(r), 0.01), "no more before the first")
	r.pool.append({"key": "kA", "id": "o_earth", "faction": "Orcs", "element": A})
	n = 0
	for i in 20000: n += int(Run.isAether(Run.rollFor(r)))
	ok(is_equal_approx(Run.aetherChance(r), 0.06) and n > 1050 and n < 1350, "about 6%% once you own one: %d of 20000" % n)
	# a run is the same as it was but for the Aether marks
	var traits: float = Run.CFG().traitChance
	GD.RUN.RUN_CFG.traitChance = 0.0   # a building with a trait has a lower roll at most, and no Aether
	GD.RUN.RUN_CFG.aetherChance = 0.0
	var plain := Run.newRun(77)
	GD.RUN.RUN_CFG.aetherChance = 1.0
	var all := Run.newRun(77)
	ok(all.rng == plain.rng and all.shop.items.map(func(x): return x.id) == plain.shop.items.map(func(x): return x.id)
		and all.shop.items.map(func(x): return x.roll.slice(0, 2)) == plain.shop.items.map(func(x): return x.roll), "the same shop, all Aether")
	GD.RUN.RUN_CFG.traitChance = traits
	ok(all.shop.items.all(func(x): return Run.isAether(x.roll)), "every ware is Aether at 100%")
	# bought, saved, loaded, fought: still Aether, with its two-number roll
	var i := 0
	while GD.DEF[all.shop.items[i].id].kind != "spawner": i += 1
	var it: Dictionary = all.shop.items[i]
	var shown: Dictionary = Run.offerDef(it.id, it.roll)
	ok(shown.element == A and shown.faction == GD.DEF[it.id].faction and shown.cost == GD.DEF[it.id].cost, "the card on offer is Aether")
	ok(Run.shopBuy(all, i), "bought")
	var e: Dictionary = all.pool[-1]
	ok(e.element == A and (not e.has("roll") or e.roll.size() == 2) and is_same(Run.defFor(e), shown), "what you get is what was shown")
	var back := RunSave.fromSave(JSON.parse_string(JSON.stringify(all)))
	ok(Run.defFor(back.pool[-1]).id == shown.id and Run.isAether(back.shop.items[(i + 1) % 8].roll), "a saved run keeps it")
	GD.DEF.erase(shown.id)
	var again = Run.defForId(shown.id)
	ok(again != null and again.element == A and again.unit.hp == shown.unit.hp, "its battle id reads back: " + shown.id)
	# every other offer: rewards, losses, rerolls and markets
	all.phase = "map"; all.shop = null
	for kind in ["win", "elite", "midboss", "loss"]: ok(Run.makeOffer(all, kind).rolls.all(Run.isAether), kind + " offers")
	ok(Run.makeShop(all).items.all(func(x): return x.kind != "building" or Run.isAether(x.roll)), "markets")
	# enemies are never Aether
	for row in all.map.floors:
		for nd in row:
			if nd.get("enemy") != null: ok(nd.enemy.pool.all(func(id): return GD.DEF[id].element != A) and not nd.enemy.elements.has(A), "enemies don't roll")
	GD.RUN.RUN_CFG.aetherChance = 0.01

# ---------- what it counts for ----------
func _counting() -> void:
	var ae := def("o_earth", A)
	var c := counts([def("h_fire"), def("d_fire"), def("e_frost"), ae])
	ok(c.Fire == 2 and c.Frost == 1 and c.Orcs == 1 and c[A] == 1 and not c.has("Earth"), "for itself alone: %s" % c)
	ok(counts([ae]) == {"Orcs": 1, A: 1}, "with nothing beside it")
	ok(counts([ae, def("h_fire", A), def("u_light", A)])[A] == 3, "three different ones")
	ok(counts([ae, Run.defFor(own("o_earth", A, [25, 0]))])[A] == 1, "two copies of one building count once")
	ok(counts([ae, Run.defFor(own("o_earth", A, [25, 0]))], {Sim.COPIES: 3})[A] == 2, "with Pell they both count")
	c = counts([def("h_fire"), def("h_fire", A)])
	ok(c.Fire == 1 and c[A] == 1 and c.Humans == 1, "beside a plain copy of the same building: %s" % c)
	ok(range(5).map(func(n): return GD.reached(A, n)) == [0, 1, 2, 3, 3] and range(8).map(func(n): return GD.reached("Fire", n)) == [0, 0, 2, 2, 4, 4, 6, 6], "the steps a count reaches")
	for x in GD.RUN.RELICS: ok(x.get("tag") != A, "no relic counts as one")

# ---------- in battle ----------
func _battle() -> void:
	var by := {}
	for a in [A] + GD.ELEMENTS + [null]:
		for b in [A] + GD.ELEMENTS + [null]: by[[a, b]] = Sim.matchup(a, b)
	for el in GD.ELEMENTS:
		ok(near(by[[A, el]], 1.1) and by[[el, A]] == 1.0, "10%% more against %s, and nothing back" % el)
	ok(by[[A, A]] == 1.0 and by[[A, null]] == 1.0 and by[[null, A]] == 1.0, "nothing against Aether itself or no element")
	# the same hit by the same unit
	var hit := func(el) -> float:
		var st := Sim.newBattle(["h_fire"], Sim.rollEnemy(3))
		var spec := {"name": "Dummy", "kind": "melee", "hp": 1000.0, "dmg": 100.0, "ivl": 1.0, "rng": 2.5, "spd": 0.0, "dt": "Magic", "at": "Heavy", "traits": {}}
		var u := Sim.makeUnit(st, 0, spec, 50.0, 0, "Orcs", el, false, 0.0)
		var t := Sim.makeUnit(st, 1, spec, 51.0, 0, "Elves", "Frost", false, 0.0)
		return Sim.dealDamage(st, u, t, 100.0, "Magic", {})
	ok(near(hit.call(A), 1.1 * hit.call(null)), "a hit is 10% harder")

# a battle with these buildings of the deck placed
func _placed(list: Array, opts := {}, buildings = null) -> Dictionary:
	var ids := Run.battleDefs(list).map(func(d): return d.id)
	var st := Sim.newBattle(ids, Sim.rollEnemy(3), opts)
	st.sides[0].gold = 1e6
	for id in ids if buildings == null else ids.slice(0, buildings): ok(_put(st, id), "placed " + id)
	return st
func _unit(st: Dictionary, b: Sim.Building) -> Sim.Unit:
	return Sim.makeUnit(st, 0, b.def.unit, 5.0, b.uid, b.def.faction, b.def.element, false)

# ---------- its bonus ----------
func _starlight() -> void:
	var step := float(GD.CFG.starStep); var most := float(GD.CFG.starMax)
	var three := [own("o_earth", A), own("h_fire", A), own("e_shadow", A), own("de_earth")]
	for n in [1, 2, 3]:
		var st := _placed(three.slice(3 - n))   # n Aether ones and a Demon
		var s: Sim.SideState = st.sides[0]
		ok(s.lv(A) == n and s.lv("Earth") == 0, "%d of them: %s" % [n, s.levels])
		for r in [1, 4, 30]:
			s.now = r
			var k := 1 + minf(step * r, most) * (2 if n == 3 else 1)
			ok(near(Sim.starlight(s, A), k), "at %d in round %d: ×%.2f" % [n, r, k])
			ok(near(Sim.starlight(s, "Frost"), k if n >= 2 else 1.0) and near(Sim.starlight(s, null), k if n >= 2 else 1.0), "the others' at %d" % n)
			for b in s.placed:
				var mine: float = k if n >= 2 or b.def.element == A else 1.0
				var spec = Sim.effectiveSpec(s, b)
				s.levels[A] = 0
				var plain = Sim.effectiveSpec(s, b)
				s.levels[A] = n
				ok(near(spec.hp, plain.hp * mine) and near(spec.dmg, plain.dmg * mine) and near(spec.ivl, plain.ivl), "%s: health and damage, nothing else" % b.def.name)
	# a unit that lives on gets the next round's too, once, and what comes from it has its share
	var st := _placed(three)
	var s: Sim.SideState = st.sides[0]
	Sim.startRound(st)
	var u: Sim.Unit = st.units.filter(func(x): return x.owner == 0 and x.se == A)[0]
	var base := u.maxHp / (1 + 2 * step)
	ok(near(u.star, 1 + 2 * step) and near(u.hp, u.maxHp), "round 1: ×%.2f" % u.star)
	u.hp = u.maxHp / 2
	s.now = 2
	Sim.shine(s, u); Sim.shine(s, u)
	ok(near(u.maxHp, base * (1 + 4 * step)) and near(u.hp, u.maxHp / 2) and near(u.star, 1 + 4 * step), "round 2: as much as a new one, and as hurt as it was")
	var sk = Sim.summon(st, 0, "skeleton", 5.0, u)
	ok(sk.se == A and near(sk.maxHp, float(GD.SUMMONS.skeleton.hp) * s.edge * s.hpUp * (1 + 4 * step)), "what it summons is Aether, and as strong")
	u.maxHp = 5000.0
	var up = Sim.raise(st, u)
	ok(near(up.maxHp, 5000 * float(GD.CFG.skeletonPct)) and near(up.star, u.star), "a Skeleton has its share of what the unit had, not the bonus twice")
	s.now = 1
	Sim.shine(s, u)
	ok(u.maxHp == 5000.0, "nothing is ever taken away")
	# sold, it takes its count back
	Sim.sell(st, 0, s.placed[0].uid) if st.phase == "build" else null
	st = _placed(three)
	Sim.sell(st, 0, st.sides[0].placed[0].uid)
	ok(st.sides[0].lv(A) == 2 and st.sides[0].counts[A] == 2, "sold: %s" % st.sides[0].counts)
	# only its own buildings add to it
	st = _placed([own("o_earth", A), own("h_fire")], {"twists": ["banners"]})
	ok(st.sides[0].counts[A] == 1 and st.sides[0].counts.Fire == 1 + int(st.twists.banners.n), "Gathered Banners leaves it out: %s" % st.sides[0].counts)
	# neither the last boss nor the giant is anybody's Aether
	u = _unit(st, st.sides[0].placed[0])
	u.star = 1.0; u.giant = true
	Sim.shine(st.sides[0], u)
	ok(u.star == 1.0, "the giant stays as he is")
	# the same battle twice is the same battle
	var ends := []
	for i in 2:
		st = _placed(three)
		while st.phase != "over" and st.round < 6:
			Sim.startRound(st)
			while st.phase == "combat": Sim.tick(st, float(GD.CFG.dt))
		ends.append([st.round, st.sides[0].towerHp, st.sides[1].towerHp, st.units.size()])
	ok(ends[0] == ends[1], "%s" % [ends])

func _put(st: Dictionary, id: String) -> bool:
	var at = Value.spot(st.sides[0], GD.DEF[id])
	return at != null and Sim.place(st, 0, id, at[0], at[1], at[2]) != null

# The Glass Duel: an enemy that Fenja tames brings the Starlight it had, and gets no more than what the rounds since add
func _tamed() -> void:
	var st := Sim.newBattle(["h_earth"], Sim.rollEnemy(3), {"player": {"rules": {"commander": "fenja"}}})
	var s: Sim.SideState = st.sides[0]
	var was := Sim.makeUnit(st, 1, GD.DEF.h_earth.unit, 50.0, 0, "Humans", A, false)
	for lv in [0, 1]:
		s.levels = {A: lv}; s.now = 6
		was.star = 1.25; was.maxHp = 1250.0; was.dmg = 12.5
		Sim._sendTamed(st, s, was, 1.0, -1)
		var u: Sim.Unit = st.units[-1]
		ok(is_equal_approx(u.maxHp, 1300.0 if lv else 1250.0) and is_equal_approx(u.dmg, 13.0 if lv else 12.5), "a tamed unit's Starlight counts once: %s" % u.maxHp)


# ---------- events and relics that change an element ----------
func _events() -> void:
	var r := Run.newRun(5)
	r.pool = [own("h_fire"), own("d_fire"), own("o_earth", A), own("e_frost")]
	r.phase = "event"
	r.event = {"kind": "retag", "keys": r.pool.map(func(e): return e.key), "tags": GD.FACTIONS + GD.ELEMENTS}
	ok(not Run.eventChoose(r, {"key": r.pool[0].key, "tag": A}), "no event makes Aether")
	ok(TagCounts.count(r).eFire == 2 and TagCounts.count(r).eAether == 1, "counts for itself")
	ok(TagCounts.retag_brings(r, r.pool[2].key, "element", "Frost") == [1, 1], "asked without a change")
	ok(TagCounts.retag_brings(r, r.pool[2].key, "element", "Frost", "Frost") == [1, 2] and TagCounts.retag_brings(r, r.pool[2].key, "element", A, "Frost") == [1, 0], "a new element is one of those instead")
	var saved: Dictionary = r.duplicate(true)
	ok(Run.eventChoose(saved, {"key": r.pool[2].key, "tag": "Elves"}) and saved.pool[2].element == A and saved.pool[2].faction == "Elves", "a new faction leaves it Aether")
	ok(Run.eventChoose(r, {"key": r.pool[2].key, "tag": "Storm"}) and r.pool[2].element == "Storm" and TagCounts.count(r).eStorm == 1 and not TagCounts.count(r).has("eAether"), "a new element takes Aether's place")
	# what cards say it brings
	r.pool = [own("h_fire"), own("d_fire"), own("e_frost")]
	ok(TagCounts.brings(r, def("o_earth", A)) == {"Orcs": [0, 1], A: [0, 1]}, "a card: %s" % TagCounts.brings(r, def("o_earth", A)))
	r.pool.append(own("o_earth", A))
	ok(TagCounts.brings(r, def("o_earth", A)) == {"Orcs": [1, 1], A: [1, 1]}, "a second copy adds nothing")
	ok(TagCounts.brings(r, def("b_fire")) == {"Beastkin": [0, 1], "Fire": [2, 3]}, "and nothing else moves it")
	ok(TagCounts.relic_brings(r, "r_frost") == {"Frost": [1, 2]}, "nor does a relic")
	var info: Array = GD.BONUS_INFO[A]
	ok([[0, 1], [1, 2], [2, 3], [3, 4], [1, 1]].map(func(n): return TagCounts.bonus_line(A, n)) == ["[b]Starlight:[/b] %s." % info[1], "[b]Starlight:[/b] %s." % info[2], "[b]Supernova:[/b] %s." % info[3].get_slice(": ", 1), "", "[b]At 2: Starlight:[/b] %s." % info[2]], "what each one switches on, or the next would")

# ---------- how it looks and sounds ----------
func _looks() -> void:
	var Looks := preload("res://godot/battle/unit_looks.gd"); var BM := preload("res://godot/battle_ui/building_models.gd")
	var k := Looks.make("Bronze", 1, null, A)
	ok(k.el == Looks.AETHER and Looks.ELEMENTS[Looks.AETHER] == A and Looks.SHARD.size() == Looks.ELEMENTS.size(), "a unit's look knows Aether")
	for lv in [1, 10]: Looks.energy(Looks.make("Gold", lv, "A", A))
	BM._load()
	var anims := func(d: Dictionary) -> Array: return BM._build("h_earth", d, 0).moving.map(func(m): return m[0])
	ok("drift" in anims.call(def("h_earth", A)) and not "drift" in anims.call(GD.DEF.h_earth), "stars circle an Aether building at level 1, and no other")
	ok(preload("res://godot/ui/core/sound_map.gd").ELEMENT.has(A), "an Aether caster is heard")

# ---------- the tower, co-op, whole runs ----------
func _tower() -> void:
	var ids := [Run.defFor(own("h_fire")).id, Run.defFor(own("d_frost")).id, Run.defFor(own("o_earth", A)).id]
	var st := Sim.newBattle(ids, Sim.rollEnemy(5), {})
	var you: Sim.SideState = st.sides[0]
	you.gold = 1e6
	for id in ids: ok(_put(st, id), "%s is placed" % id)
	while you.towerLvl < int(GD.CFG.towerElementAt): Sim.upgradeTower(st, 0)
	ok(not Sim.chooseElement(st, 0, A) and Sim.needsElement(you), "the tower can't be Aether")
	ok(Sim.sideCounts(you, "Fire") == {"Humans": 1, "Fire": 2, "Dwarves": 1, "Frost": 1, "Orcs": 1, A: 1}, "what a pick would do: %s" % Sim.sideCounts(you, "Fire"))
	ok(Sim.chooseElement(st, 0, "Fire") and you.counts.Fire == 2 and you.counts[A] == 1, "the tower's element is one more of its own, and no Aether")

func _everywhere() -> void:
	# whole runs where every building offered is Aether, and where a few are
	for c in [1.0, 0.3]:
		GD.RUN.RUN_CFG.aetherChance = c
		var out := RunBot.play_random(Run.newRun(900 + int(c * 10)), Value.Rand.new(4), {"each_step": func(x): return RunSave.fromSave(JSON.parse_string(JSON.stringify(x)))})
		ok(out.battles.size() > 0 and out.battles.all(func(b): return b.over), "a whole run with Aether at %s" % c)
		GD.RUN.RUN_CFG.aetherChance = 0.01
