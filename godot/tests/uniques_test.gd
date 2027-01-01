# Unique buildings (Evan, 2026-12-24: "I also like the idea of having rare unique buildings like in Diablo or path of exile"): how a run
# hides its one, and that each does what its card says. The screens' side is in ui/tests/uniques_ui_test.gd.
extends "res://godot/tests/test.gd"

const Value := preload("res://godot/bots/value_bot.gd")
const RunBot := preload("res://godot/bots/run_bot.gd")
var st: Dictionary
var s: Sim.SideState

func run() -> bool:
	_hiding()
	_runs()
	_owning()
	_stag()
	_lantern()
	_parley()
	_beggar()
	return true

func entry(id: String, roll = null) -> Dictionary: return {"id": id, "faction": GD.DEF[id].faction, "element": GD.DEF[id].element, "roll": roll}

func _hiding() -> void:
	var ids := GD.UNIQUE_BUILDINGS.map(func(b): return b.id)
	ok(ids.size() > 0 and ids.all(func(id): return Run.isUnique(id) and not GD.BUILDINGS.has(GD.DEF[id])), "none of them an ordinary building")
	var n := {}
	for sd in 6000:
		var id := Run.uniqueOf({"seed": sd * 7 + 3})
		n[id] = n.get(id, 0) + 1
	ok(absf(1 - n[""] / 6000.0 - Run.CFG().uniqueChance) < 0.03, "about 2 runs in 3 hold one: %s" % n)
	ok(ids.all(func(id): return absf(n[id] / (6000.0 - n[""]) - 1.0 / ids.size()) < 0.04), "each as often as the others")
	# nothing else that a seed brings changes, and it goes into one place of the first market
	var found := 0
	for sd in range(1, 16):
		var with := market(sd, 0.67); var plain := market(sd, 0.0)
		ok(with.rng == plain.rng and with.shop.items.size() == plain.shop.items.size(), "the seed's own numbers don't move")
		var at = with.shop.get("unique")
		ok((at != null) == (Run.uniqueOf(with) != ""), "the first market has the run's unique")
		for i in with.shop.items.size():
			if at == null or i != at: ok(JSON.stringify(with.shop.items[i]) == JSON.stringify(plain.shop.items[i]), "the rest of the market is the same")
		if at == null: continue
		found += 1
		var it: Dictionary = with.shop.items[at]
		ok(it.id == Run.uniqueOf(with) and it.roll == null and it.price == Run.CFG().price.Unique and with.unique == it.id, "with no roll, at its own price")
		with.crowns = 500.0
		Run.shopReroll(with)
		ok(with.shop.items[at].id == with.unique, "a reroll leaves it there")
		var back := RunSave.fromSave(JSON.parse_string(JSON.stringify(with)))
		ok(back.unique == with.unique and back.shop.unique is int and back.shop.items[back.shop.unique].id == with.unique, "a saved run keeps it")
	ok(found > 5, "in %d of 15 markets" % found)

# a run at its first market, on the second floor
func market(sd: int, chance: float) -> Dictionary:
	Run.CFG().uniqueChance = chance
	var r := Run.newRun(sd)
	r.phase = "map"; r.shop = null
	r.at = r.map.floors[0][0].id
	var n = Run.node(r, r.map.floors[0][0].next[0])
	n.type = "shop"
	Run.travel(r, n.id)
	Run.CFG().uniqueChance = 0.67
	return r

# whole runs: one at most, offered up to the mid-run boss, and never an enemy's
func _runs() -> void:
	var seen := 0
	var floors := {}
	for sd in range(1, 6):
		var offers := []
		var g := Value.Rand.new(sd)
		var r := Run.newRun(sd * 911)
		var res := RunBot.play_random(r, g, {"until": 6, "each_step": func(x):
			for o in [x.get("offer"), x.get("shop")]:
				if o == null: continue
				var ids: Array = o.buildings if o.has("buildings") else o.items.filter(func(it): return it.kind == "building").map(func(it): return it.id)
				var here := ids.filter(Run.isUnique)
				ok(here.size() <= 1 and (here.is_empty() or here[0] == Run.uniqueOf(x) and x.unique == here[0]), "one in an offer, the run's own")
				if here.size() and (offers.is_empty() or offers[-1] != x.at): offers.append(x.at)
			return x})
		r = res.run
		ok(offers.size() <= 1, "offered once (%s)" % [offers])
		ok(r.pool.filter(func(e): return Run.isUnique(e.id)).size() <= 1, "owned once")
		if offers.size():
			seen += 1
			var f := int(Run.node(r, offers[0]).floor)
			floors[f] = floors.get(f, 0) + 1
			ok(f >= 1 and f <= Run.planOf(r).find("midboss"), "before the second half")
		for row in r.map.floors:
			for n in row:
				if n.get("enemy") != null: ok(not n.enemy.pool.any(Run.isUnique), "enemies have none")
	ok(seen >= 2, "seen in %d of 5 runs, on floors %s" % [seen, floors])

func _owning() -> void:
	var r := Run.newRun(5)
	r.pool = []; r.phase = "map"; r.shop = null
	var e = Run.addToPool(r, "q_stag")
	for id in ["h_earth", "d_fire", "o_frost"]: Run.addToPool(r, id, [10, 10])
	ok(not Run.canUpgrade(e) and not Run.upgradable(r).has(e.key) and not Run.starCan(r).has(e), "no upgrade between battles, no Hollow Star")
	ok(Run.sellValue(r, e.key) == floorf(Run.CFG().price.Unique * Run.CFG().sellPct) and Run.canSell(r, e.key), "it can be sold")
	var d: Dictionary = Run.defFor(e.merged({"element": "Fire"}, true))
	GD.DEF.erase(d.id)
	var back = Run.defForId(d.id)
	ok(back != null and back.unique and back.element == "Fire" and Sim.base_id(back) == "q_stag", "one with a changed element reads back from a battle")
	# the battle knows the empty places
	r.at = null
	Run.travel(r, r.map.floors[0][0].id)
	var set_: Dictionary = Run.battleSetup(r, r.pool.map(func(x): return x.key))
	ok(set_.opts.player.rules.empty == Run.deckSize(r) - 4, "a battle counts the empty places in the deck")
	# an old save knows nothing of them
	r.erase("unique")
	ok(RunSave.fromSave(JSON.parse_string(JSON.stringify(r))).get("unique") == null, "an old save loads")

# ---------- what they do ----------
func battle(ids: Array, player := {}) -> void:
	var defs: Array = Run.battleDefs(ids.map(entry)).map(func(d): return d.id)
	st = Sim.newBattle(defs, Sim.rollEnemy(3), {"player": player})
	s = st.sides[0]
	s.gold = 1e7
	open_all(s)
	var foe: Sim.SideState = st.sides[1]
	foe.placed = []; foe.cells = {}; foe.loadout = []; foe.gold = 0; foe.counts = {}; foe.levels = {}
	for id in defs:
		var at = Value.spot(s, GD.DEF[id])
		ok(at != null and Sim.place(st, 0, id, at[0], at[1], at[2]) != null, "room for " + id)
func b(id: String) -> Sim.Building: return s.placed.filter(func(x): return Sim.base_id(x.def) == id)[0]
func path(id: String, p: String) -> void: b(id).path = p; b(id).level = 4
func spec(id: String) -> Dictionary: return Sim.effectiveSpec(s, b(id))

func _stag() -> void:
	battle(["q_stag"])
	ok(is_equal_approx(spec("q_stag").hp, 236) and is_equal_approx(spec("q_stag").dmg, 16) and spec("q_stag").n == 1, "a full deck: 1 plain stag")
	battle(["q_stag"], {"rules": {"empty": 3}})
	ok(is_equal_approx(spec("q_stag").hp, 236 * 1.6) and is_equal_approx(spec("q_stag").dmg, 16 * 1.6), "3 empty places: +60%")
	battle(["q_stag"], {"rules": {"empty": 7}})
	ok(is_equal_approx(spec("q_stag").hp, 236 * 1.6), "and no more than that")
	path("q_stag", "A"); ok(is_equal_approx(spec("q_stag").traits.shatter, 0.5), "Great antlers")
	path("q_stag", "B"); ok(is_equal_approx(spec("q_stag").traits.deathFreeze, 2), "Winter's end")
	Sim.startRound(st)
	var u: Sim.Unit = st.units.filter(func(x): return x.name == "White Stag")[0]
	var foes := func():   # one enemy beside it, not frozen yet
		var f = Sim.makeUnit(st, 1, Sim.effectiveSpec(s, b("q_stag")), u.pos + 1.0, 0, "Elves", "Fire", false)
		f.strip = u.strip; f.lat = u.lat; st.units.append(f); return f
	for turn in 2:
		var f: Sim.Unit = foes.call()
		u.hp = 1.0; Sim.kill(st, u, null, null)
		ok(f.frozenT > 1.9, "the enemies beside it freeze, fall %d" % (turn + 1))
		ok(u.dead == (turn == 1) and (u.dead or is_equal_approx(u.hp, u.maxHp)), "back at full health once a round, fall %d" % (turn + 1))
		f.dead = true

# units of the first building die; what stands after
func after_death(ids: Array, p = null) -> Array:
	battle(ids)
	if p != null: path("q_lantern", p)
	Sim.startRound(st)
	var was: Array = st.units.filter(func(u): return u.src == s.placed[0].uid)
	for u in was: Sim.kill(st, u, null, null)
	return [was, st.units.filter(func(u): return not u.dead and u.summon)]

func _lantern() -> void:
	GD.CFG.reanimChance = 1.0
	var r := after_death(["u_fire", "u_earth"])
	ok(r[1].size() == r[0].size() and r[1].all(func(u): return u.name == GD.SUMMONS.skeleton.name), "without it, Skeletons")
	r = after_death(["u_fire", "q_lantern"])
	ok(r[1].size() == r[0].size() and r[1].all(func(u): return u.name == r[0][0].name and is_equal_approx(u.hp, u.maxHp * 0.75) and is_equal_approx(u.maxHp, r[0][0].maxHp) and u.dmg == r[0][0].dmg), "with it, themselves at 75% health")
	for u in r[1]: Sim.kill(st, u, null, null)
	ok(not st.units.any(func(u): return not u.dead and u.summon), "once")
	battle(["n_morthen", "q_lantern"])   # a hero is still one when he comes back, and has nothing twice that he may do once a round
	b("n_morthen").level = 3
	Sim.startRound(st)
	var h: Sim.Unit = st.units.filter(func(u): return u.hero)[0]
	h.traits.flock = 0.2; s.flock = h; h.upRound = st.round; h.upN = 2
	Sim.kill(st, h, null, null)
	var back: Array = st.units.filter(func(u): return not u.dead and u.summon)
	ok(back.size() == 1 and back[0].hero and back[0].level == 3 and back[0].upRound == st.round and back[0].upN == 2 and s.flock == back[0], "a hero comes back as the hero he was")
	battle(["n_kaelith", "q_lantern"])   # also in Kaelith's Dragon form, and as the veteran he was
	b("n_kaelith").level = 5; s.levels.Undead = 4
	Sim.startRound(st)
	h = st.units.filter(func(u): return u.hero)[0]
	h.vet = 1.3; h.sneakOn = false
	Sim.dealDamage(st, null, h, h.maxHp * 0.6, null, {})
	ok(h.formRound == st.round, "he takes Dragon form")
	Sim.kill(st, h, null, null)
	var him: Sim.Unit = st.units.filter(func(u): return not u.dead and u.summon)[0]
	Sim.dealDamage(st, null, him, him.maxHp * 0.5, null, {})
	ok(is_equal_approx(him.hp, him.maxHp * 0.25) and him.formRound == st.round and not him.sneakOn and is_equal_approx(him.vet, 1.3), "the form stays and heals him once a round, he leaps once, and he stays a veteran")
	Sim.endRound(st); Sim.startRound(st)
	him.hp = him.maxHp; Sim.dealDamage(st, null, him, him.maxHp * 0.6, null, {})
	ok(him.sneakOn and is_equal_approx(him.hp, him.maxHp * 0.9), "both again in the next round")
	battle(["dr_earth", "q_lantern"])   # a Hoardguard's shield, and the same for the once a round of other units
	s.levels.Undead = 4
	Sim.startRound(st)
	h = st.units.filter(func(u): return u.src == s.placed[0].uid)[0]
	Sim.dealDamage(st, null, h, h.maxHp * 0.6, null, {}); h.snared = st.round; h.sparked = st.round; h.hookOn = false; h.angryRound = st.round
	Sim.kill(st, h, null, null)
	him = st.units.filter(func(u): return not u.dead and u.summon)[0]
	Sim.dealDamage(st, null, him, him.maxHp * 0.5, null, {})
	ok(him.shield == 0 and him.snared == st.round and him.sparked == st.round and him.angryRound == st.round and not him.hookOn, "once a round is once a round")
	r = after_death(["u_fire", "q_lantern"], "A"); ok(r[1].all(func(u): return is_equal_approx(u.hp, u.maxHp)), "Bright flame: full health")
	r = after_death(["u_fire", "q_lantern"], "B"); ok(r[1].size() and r[1].all(func(u): return is_equal_approx(u.invT, 2)), "Last light: 2s")
	GD.CFG.reanimChance = 0.3
	r = after_death(["h_earth", "q_lantern"]); ok(r[1].is_empty(), "units that don't revive stay down")

func _parley() -> void:
	var two := ["h_earth", "h_fire", "o_fire", "o_earth", "a_earth"]
	battle(two + ["e_frost"])
	var plain := spec("e_frost")
	battle(two + ["e_frost", "q_parley"])
	var more := spec("e_frost")
	ok(is_equal_approx(more.hp / plain.hp, 1 + float(GD.CFG.warband)), "the Orc bonus reaches an Elf's units (%.3f)" % (more.hp / plain.hp))
	var elf := Sim.makeUnit(st, 0, more, 5.0, b("e_frost").uid, "Elves", "Frost", false)
	ok(Sim.has(s, "Humans", elf) and not Sim.has(s, "Fire", elf), "Humans' too, but no element's")
	path("q_parley", ""); var lvl: float = spec("e_frost").hp / more.hp
	path("q_parley", "A"); var on := GD.FACTIONS.filter(func(f): return s.lv(f) >= 2).size()
	ok(on == 2 and is_equal_approx(spec("e_frost").hp, more.hp * (1 + 0.06 * on) * lvl), "Alliance: +6%% for each of %d" % on)
	battle(["h_earth", "h_fire", "h_storm", "h_frost", "u_fire", "q_parley"])
	ok(s.counts.Humans == 5 and s.lv("Humans") == 2, "never above 2")
	battle(["d_fire", "d_storm", "h_fire", "q_parley"])
	ok(Sim.upgradeCost(s, b("h_fire")) == Sim.priced(GD.DEF.h_fire.cost * GD.CFG.upBase * GD.CFG.masterCraft), "Dwarf prices for every building")
	battle(["h_earth", "d_earth", "e_earth", "b_earth", "q_parley"]); ok(s.lv("Earth") == 4, "elements still go up")

func _beggar() -> void:
	var bronze: Array = GD.BUILDINGS.filter(func(d): return d.rarity == "Bronze" and d.kind == "spawner")
	var gold: Array = GD.BUILDINGS.filter(func(d): return d.rarity == "Gold" and d.kind == "spawner")
	battle([bronze[0].id, gold[0].id, "q_beggar"])
	ok(Sim.upgradeCost(s, b(gold[0].id)) == Sim.priced(gold[0].cost * GD.CFG.upBase * 1.5) and Sim.upgradeCost(s, b(bronze[0].id)) == Sim.priced(bronze[0].cost * GD.CFG.upBase), "Gold costs half as much again, Bronze the same")
	ok(Sim.cost(s, gold[1]) == Sim.priced(gold[1].cost * 1.5) and Sim.cost(s, bronze[1]) == bronze[1].cost, "to build as well")
	Sim.lift(st, 0, b("q_beggar").uid)
	ok(Sim.upgradeCost(s, b(gold[0].id)) == Sim.priced(gold[0].cost * GD.CFG.upBase * 1.5) and Sim.cost(s, gold[1]) == Sim.priced(gold[1].cost * 1.5), "picking the Hall up doesn't make them cheaper")
	Sim.sell(st, 0, s.stored[0].uid)
	ok(Sim.cost(s, gold[1]) == gold[1].cost, "selling it does")
	for round_n in [2, 3]:
		battle([bronze[0].id, gold[0].id, "q_beggar"])
		st.round = round_n
		Sim.startRound(st)
		var n := func(d): return st.units.filter(func(u): return u.src == b(d.id).uid).size()
		ok(n.call(bronze[0]) == bronze[0].unit.n + int(round_n == 2) and n.call(gold[0]) == gold[0].unit.n, "round %d: Bronze spawns %d more" % [round_n, int(round_n == 2)])
	path("q_beggar", "")   # the same level without the path
	var plain := [spec(bronze[0].id).hp, spec(gold[0].id).hp]
	path("q_beggar", "A"); ok(is_equal_approx(spec(bronze[0].id).hp, plain[0] * 1.1) and is_equal_approx(spec(gold[0].id).hp, plain[1]), "Rags to riches: Bronze only")
	path("q_beggar", "B"); ok(is_equal_approx(spec(bronze[0].id).traits.shieldWall, 0.5) and not spec(gold[0].id).traits.has("shieldWall"), "Thick skins: Bronze only")
