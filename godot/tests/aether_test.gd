# Aether, the rare seventh element (Evan, 2026-12-22): "does +10% to all elements", "a 1% chance", "counts as 1 of your highest number
# of elements for bonus purposes. In the event of a tie, it counts as all tied elements", "The tower cannot become this element".
extends "res://godot/tests/test.gd"

const TagCounts := preload("res://godot/ui/core/tag_counts.gd")
const Value := preload("res://godot/bots/value_bot.gd")
const RunBot := preload("res://godot/bots/run_bot.gd")
const A := GD.AETHER

func run() -> bool:
	_finding()
	_counting()
	_battle()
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
	ok(not GD.ELEMENTS.has(A) and GD.ELEMENTS.size() == 6 and not GD.BONUS_INFO.has(A), "it is no seventh among the six")
	ok(Run.CFG().aetherChance == 0.01 and GD.CFG.aetherDmg == 1.1, "1% and 10%")
	var r := Run.newRun(11)
	var n := 0
	for i in 60000: n += int(Run.isAether(Run.rollFor(r)))
	ok(n > 500 and n < 700, "about 1%% of offers: %d of 60000" % n)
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
	ok(c.Fire == 3 and c.Frost == 1 and c.Orcs == 1 and not c.has(A) and not c.has("Earth"), "1 more of the highest: %s" % c)
	c = counts([def("h_fire"), def("d_fire"), def("e_frost"), def("u_frost"), ae])
	ok(c.Fire == 3 and c.Frost == 3, "a tie: both: %s" % c)
	c = counts([def("h_fire"), def("e_frost"), def("d_storm"), def("o_earth"), def("u_shadow"), def("h_light"), ae])
	ok(GD.ELEMENTS.all(func(el): return c[el] == 2), "one of each: all six reach 2: %s" % c)
	c = counts([ae, def("h_fire", A)])
	ok(GD.ELEMENTS.all(func(el): return not c.has(el)), "nothing else: nothing to add to: %s" % c)
	c = counts([ae], {"Fire": 1})
	ok(c.Fire == 2, "a relic's one is enough to join")
	c = counts([def("h_fire"), def("d_frost"), ae], {"Frost": 1})
	ok(c.Frost == 3 and c.Fire == 1, "relics count toward the highest: %s" % c)
	c = counts([def("h_fire"), ae, def("u_light", A)])
	ok(c.Fire == 3, "two different ones add two")
	c = counts([def("h_fire"), ae, Run.defFor(own("o_earth", A, [25, 0]))])
	ok(c.Fire == 2, "two copies of one building add one")
	c = counts([def("h_fire"), def("h_fire", A)])
	ok(c.Fire == 2 and c.Humans == 1, "an Aether copy adds to the plain copy of the same building: %s" % c)
	ok(Sim.topElements({"Fire": 3, "Frost": 3, "Orcs": 5}) == ["Fire", "Frost"] and Sim.topElements({"Orcs": 2}) == [], "the highest elements")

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
	# its units have the bonuses of the elements it counts for, at 2 as at 4
	var side := func(list: Array) -> Sim.SideState:
		var ids := Run.battleDefs(list).map(func(d): return d.id)
		var st := Sim.newBattle(ids, Sim.rollEnemy(3))
		st.sides[0].gold = 1e6
		for id in ids: ok(_put(st, id), "placed " + id)
		st.sides[0].set_meta("st", st)
		return st.sides[0]
	var unit := func(s: Sim.SideState, b: Sim.Building) -> Sim.Unit:
		return Sim.makeUnit(s.get_meta("st"), 0, b.def.unit, 5.0, b.uid, b.def.faction, b.def.element, false)
	var s: Sim.SideState = side.call([own("h_fire"), own("e_storm"), own("o_earth", A)])
	ok(s.top == ["Fire", "Storm"] and s.lv("Fire") == 2 and s.lv("Storm") == 2, "a tie of ones: both at 2 (%s)" % s.counts)
	var u: Sim.Unit = unit.call(s, s.placed[2])
	ok(Sim.has(s, "Fire", u) and Sim.has(s, "Storm", u) and not Sim.has(s, "Frost", u) and not Sim.has(s, "Orcs", u), "its units get both")
	u = unit.call(s, s.placed[0])
	ok(Sim.has(s, "Fire", u) and not Sim.has(s, "Storm", u), "the others keep their own")
	# what it summons is Aether too
	u = unit.call(s, s.placed[2])
	ok(Sim.summon(s.get_meta("st"), 0, "skeleton", 5.0, u).se == A, "its summons are Aether")
	# sold, it takes its count back; and the highest can change under it
	Sim.sell(s.get_meta("st"), 0, s.placed[0].uid)
	ok(s.top == ["Storm"] and s.counts.get("Storm") == 2 and not s.counts.has("Fire"), "it follows the highest: %s" % s.counts)
	# Gathered Banners doubles what it counts, once
	var tw := Sim.newBattle([def("h_fire").id, def("o_earth", A).id], Sim.rollEnemy(3), {"twists": ["banners"]})
	tw.sides[0].gold = 1e6
	for d in tw.sides[0].loadout.duplicate(): _put(tw, d.id)
	ok(tw.sides[0].counts.Fire == 2 + int(tw.twists.banners.n), "with Gathered Banners: %s" % tw.sides[0].counts)

func _put(st: Dictionary, id: String) -> bool:
	var at = Value.spot(st.sides[0], GD.DEF[id])
	return at != null and Sim.place(st, 0, id, at[0], at[1], at[2]) != null

# ---------- events and relics that change an element ----------
func _events() -> void:
	var r := Run.newRun(5)
	r.pool = [own("h_fire"), own("d_fire"), own("o_earth", A), own("e_frost")]
	r.phase = "event"
	r.event = {"kind": "retag", "keys": r.pool.map(func(e): return e.key), "tags": GD.FACTIONS + GD.ELEMENTS}
	ok(not Run.eventChoose(r, {"key": r.pool[0].key, "tag": A}), "no event makes Aether")
	ok(TagCounts.count(r).eFire == 3, "counts as Fire")
	ok(TagCounts.retag_brings(r, r.pool[2].key, "element", "Frost") == [1, 1], "asked without a change")
	ok(TagCounts.retag_brings(r, r.pool[2].key, "element", "Frost", "Frost") == [1, 2] and TagCounts.retag_brings(r, r.pool[2].key, "element", "Fire", "Frost") == [3, 2], "a new element is one of those instead")
	var saved: Dictionary = r.duplicate(true)
	ok(Run.eventChoose(saved, {"key": r.pool[2].key, "tag": "Elves"}) and saved.pool[2].element == A and saved.pool[2].faction == "Elves", "a new faction leaves it Aether")
	ok(Run.eventChoose(r, {"key": r.pool[2].key, "tag": "Storm"}) and r.pool[2].element == "Storm" and TagCounts.count(r).eStorm == 1 and TagCounts.count(r).eFire == 2, "a new element takes Aether's place")
	# what cards say it brings
	r.pool = [own("h_fire"), own("d_fire"), own("e_frost")]
	ok(TagCounts.brings(r, def("o_earth", A)) == {"Orcs": [0, 1], "Fire": [2, 3]}, "a card: %s" % TagCounts.brings(r, def("o_earth", A)))
	r.pool.append(own("u_frost"))
	ok(TagCounts.brings(r, def("o_earth", A)) == {"Orcs": [0, 1], "Fire": [2, 3], "Frost": [2, 3]}, "a card at a tie")
	r.pool.append(own("o_earth", A))
	ok(TagCounts.brings(r, def("o_earth", A)) == {"Orcs": [1, 1], "Fire": [3, 3], "Frost": [3, 3]}, "a second copy adds nothing")
	ok(TagCounts.brings(r, def("b_fire")) == {"Beastkin": [0, 1], "Fire": [3, 4], "Frost": [3, 2]}, "breaking the tie takes Aether from the other")
	ok(TagCounts.relic_brings(r, "r_frost") == {"Frost": [3, 4], "Fire": [3, 2]}, "a relic that breaks the tie")
	r.pool = [own("h_fire"), own("o_earth", A)]
	ok(TagCounts.relic_brings(r, "r_frost") == {"Frost": [0, 2]}, "a relic that makes a tie brings Aether along: %s" % TagCounts.relic_brings(r, "r_frost"))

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
	ok(you.counts.Fire == 2 and you.counts.Frost == 2 and you.top == ["Fire", "Frost"], "a tie before the tower picks")
	while you.towerLvl < int(GD.CFG.towerElementAt): Sim.upgradeTower(st, 0)
	ok(not Sim.chooseElement(st, 0, A) and Sim.needsElement(you), "the tower can't be Aether")
	ok(Sim.sideCounts(you, "Fire") == {"Humans": 1, "Fire": 3, "Dwarves": 1, "Frost": 1, "Orcs": 1}, "what a pick would do: %s" % Sim.sideCounts(you, "Fire"))
	ok(Sim.chooseElement(st, 0, "Fire") and you.counts.Fire == 3 and you.counts.Frost == 1 and you.top == ["Fire"], "the tower's element breaks the tie, and Aether goes with it")

func _everywhere() -> void:
	# whole runs where every building offered is Aether, and where a few are
	for c in [1.0, 0.3]:
		GD.RUN.RUN_CFG.aetherChance = c
		var out := RunBot.play_random(Run.newRun(900 + int(c * 10)), Value.Rand.new(4), {"each_step": func(x): return RunSave.fromSave(JSON.parse_string(JSON.stringify(x)))})
		ok(out.battles.size() > 0 and out.battles.all(func(b): return b.over), "a whole run with Aether at %s" % c)
		GD.RUN.RUN_CFG.aetherChance = 0.01
