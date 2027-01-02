# Checks what the cards say (each building's "card" and "paths" in godot/data/game_data.json) against the rules: every
# building has a short ability line, and every number on a card (short line, both paths), a bonus, a relic or a boss
# rule is the one the rules use, so a balance change that leaves a text behind fails here. Also the stat sheet's parts: the unit's
# name before its ability, no icon for spawners or unit types, the two paths side by side, and the drawn footprint.
extends "res://godot/tests/test.gd"

const CT := preload("res://godot/ui/core/card_text.gd")
const WORD := {"double": 2.0, "triple": 3.0, "third": 3.0, "half": 50.0}

var G: Dictionary
var st: Dictionary   # the battle the numbers are measured in

func run() -> bool:
	G = GD.CFG
	for b in GD.BUILDINGS:
		var c = b.get("card")
		ok(c != null, b.id + ": no short text")
		if c == null: continue
		ok(str(c.get("text", "")) != "", b.id + ": missing ability line")
		ok(c.text.length() <= 90, "%s: ability line is %d characters (keep it under 90)" % [b.id, c.text.length()])
		ok(CT.short(b) == [c.name, c.text], b.id + ": the card does not show its own short text")
	_numbers()
	_sheets()
	_bonus_lines()
	_counts()
	_footprints()
	# the training Echoes were made under these numbers, or the game would drop them
	var Store = load("res://godot/steam/echo_store.gd")
	var olds: Array = Store.data().echoes.filter(func(e): return e.v != Store.rules_version())
	ok(olds.is_empty() and Store.data().echoes.size() > 0, "the game would drop %d of its %d training Echoes: make them again with godot/bots/make_echoes.gd" % [olds.size(), Store.data().echoes.size()])
	# docs/numbers.md explains every number there is
	var doc := FileAccess.get_file_as_string("res://docs/numbers.md")
	for k in G.keys() + GD.RUN.RUN_CFG.keys() + GD.RUN.DECK.keys() + GD.COOP_CFG.keys(): ok("`%s`" % k in doc or ".%s`" % k in doc, "docs/numbers.md does not explain " + k)
	return true

# ---- every number on a card against the rules ----
# The numbers here come from the data or, where a rule keeps its number in sim.gd, from calling that rule (_measure), never from
# the text. A text's numbers (and double, triple, third, half) must be exactly these, in any order.
static func pc(x: float) -> float: return roundf(x * 100)

static func _list(a: Array) -> String:
	var b := a.map(func(x): return snappedf(x, 1e-6))
	b.sort()
	return ", ".join(b.map(func(x): return str(int(x)) if x == floorf(x) else str(x))) if b.size() else "no number"

var _num := RegEx.create_from_string("(?i)\\d+(?:\\.\\d+)?|\\b(?:double|triple|third|half)\\b")
var _comma := RegEx.create_from_string("(?<=\\d),(?=\\d{3})")   # "1,000"
func agree(where: String, text: String, want: Array) -> void:
	var said := _num.search_all(_comma.sub(text, "", true)).map(func(m): return WORD.get(m.get_string().to_lower(), m.get_string().to_float()))
	ok(_list(said) == _list(want), "%s: the text says %s, the rules say %s: \"%s\"" % [where, _list(said), _list(want), text])

func _numbers() -> void:
	var S := _measure()
	var cap: float = G.splashCap
	var chill := pc(1 - G.chillSlow)
	var tr := func(id): return GD.DEF[id].unit.traits
	var au := func(id): return GD.DEF[id].aura
	var v := func(id, p): return GD.DEF[id].paths[p].v
	var share := func(id): return pc(tr.call(id).splash.pct)
	# building: [the short line, path A, path B]
	var RULES := {
		"h_fire": [[S.mark, S.markT], [cap], [v.call("h_fire", "B")]],
		"h_frost": [[G.challengeEvery, cap, G.challengeTime], [cap, v.call("h_frost", "A")], [pc(v.call("h_frost", "B"))]],
		"h_storm": [[tr.call("h_storm").charge], [cap], []],
		"h_earth": [[tr.call("h_earth").spears], [v.call("h_earth", "A")], [1 + v.call("h_earth", "B")]],
		"h_shadow": [[], [1 + v.call("h_shadow", "A")], []],
		"h_light": [[G.consEvery, pc(tr.call("h_light").consecrate), G.consTime], [pc(v.call("h_light", "A"))], [S.avenge, v.call("h_light", "B")]],
		"d_fire": [[cap], [v.call("d_fire", "A")], [pc(v.call("d_fire", "B"))]],
		"d_frost": [[S.sunder, S.sunderT], [cap - 1, pc(v.call("d_frost", "A"))], []],
		"d_storm": [[S.arcs, pc(au.call("d_storm").traits.chainPct)], [S.chainN, S.arcs], [pc(v.call("d_storm", "B"))]],
		"d_earth": [[tr.call("d_earth").quake], [S.after, cap, v.call("d_earth", "A")], [pc(v.call("d_earth", "B"))]],
		"d_shadow": [[S.weak, S.weakT], [pc(v.call("d_shadow", "A"))], [cap - 1]],
		"d_light": [[share.call("d_light"), cap - 1, G.breachEvery, tr.call("d_light").breach], [pc(v.call("d_light", "A"))], []],
		"e_fire": [[S.burnT], [cap], []],
		"e_frost": [[], [v.call("e_frost", "A")], [1 + v.call("e_frost", "B")]],
		"e_storm": [[S.pierce], [S.pierceN], [pc(v.call("e_storm", "B"))]],
		"e_earth": [[S.regen], [pc(v.call("e_earth", "A"))], [pc(v.call("e_earth", "B"))]],
		"e_shadow": [[tr.call("e_shadow").blink], [S.fin, S.finAt], [pc(v.call("e_shadow", "B")), S.dotT]],
		"e_light": [[pc(G.heroMore)], [pc(v.call("e_light", "A"))], [2]],
		"o_fire": [[share.call("o_fire"), cap - 1, S.fling], [], [v.call("o_fire", "B")]],
		"o_frost": [[G.howlEvery, pc(tr.call("o_frost").howl), G.howlTime], [], [pc(v.call("o_frost", "B"))]],
		"o_storm": [[G.harpoonEvery, tr.call("o_storm").harpoon], [1 + v.call("o_storm", "A")], [3, v.call("o_storm", "B")]],
		"o_earth": [[S.kill, S.killMax], [pc(v.call("o_earth", "A"))], [pc(v.call("o_earth", "B"))]],
		"o_shadow": [[], [pc(v.call("o_shadow", "A"))], [pc(v.call("o_shadow", "B")), S.dotT]],
		"o_light": [[G.bristleEvery, G.bristleTime, pc(tr.call("o_light").bristle)], [pc(v.call("o_light", "A"))], []],
		"u_fire": [[cap], [pc(v.call("u_fire", "A")), pc(v.call("u_fire", "A"))], [cap, pc(v.call("u_fire", "B")), S.ashT]],
		"u_frost": [[pc(G.skeletonPct)], [1 + v.call("u_frost", "A")], [cap, v.call("u_frost", "B")]],
		"u_storm": [[pc(tr.call("u_storm").lifesteal)], [pc(v.call("u_storm", "A"))], []],
		"u_earth": [[share.call("u_earth"), cap - 1], [cap], [v.call("u_earth", "B")]],
		"u_shadow": [[S.harvest, S.harvestMax], [pc(v.call("u_shadow", "A"))], [pc(v.call("u_shadow", "B"))]],
		"u_light": [[], [S.mendN, pc(v.call("u_light", "A"))], [pc(v.call("u_light", "B")), S.riteT]],
		"de_fire": [[pc(au.call("de_fire").dmgMult - 1), pc(1 - au.call("de_fire").hpMult)], [pc(v.call("de_fire", "A"))], [pc(v.call("de_fire", "B"))]],
		"de_frost": [[chill], [S.solid, v.call("de_frost", "A")], [pc(v.call("de_frost", "B"))]],
		"de_storm": [[share.call("de_storm"), cap - 1, S.ramp], [], [4, v.call("de_storm", "B")]],
		"de_earth": [[1 + tr.call("de_earth").breaker], [pc(v.call("de_earth", "A"))], [pc(v.call("de_earth", "B"))]],
		"de_shadow": [[G.snareHold, G.snareMax], [cap], [pc(v.call("de_shadow", "B"))]],
		"de_light": [[], [pc(v.call("de_light", "A"))], [1 + v.call("de_light", "B")]],
		"b_fire": [[], [v.call("b_fire", "A")], [v.call("b_fire", "B")]],
		"b_frost": [[roundf(1 / G.trampleSmall), G.trampleSlow], [v.call("b_frost", "A")], [pc(v.call("b_frost", "B"))]],
		"b_storm": [[pc(tr.call("b_storm").mob), pc(tr.call("b_storm").mob * G.mobCap)], [pc(v.call("b_storm", "A")), pc(v.call("b_storm", "A") * G.mobCap)], [pc(v.call("b_storm", "B")), S.ashT]],
		"b_earth": [[], [cap, v.call("b_earth", "A")], [pc(v.call("b_earth", "B"))]],
		"b_shadow": [[tr.call("b_shadow").pounce, tr.call("b_shadow").slip], [v.call("b_shadow", "A")], [tr.call("b_shadow").pounce + v.call("b_shadow", "B")]],
		"b_light": [[pc(au.call("b_light").pride)], [pc(v.call("b_light", "A"))], [pc(v.call("b_light", "B"))]],
		"a_fire": [[pc(G.meltAt), G.meltDmg], [pc(v.call("a_fire", "A"))], [v.call("a_fire", "B"), cap]],
		"a_frost": [[pc(G.lockStep), pc(G.lockStep * G.lockMax)], [5, v.call("a_frost", "A")], [pc(v.call("a_frost", "B"))]],
		"a_storm": [[1, cap - 1, pc(tr.call("a_storm").relay)], [pc(v.call("a_storm", "A"))], [4, v.call("a_storm", "B")]],
		"a_earth": [[2, 1], [pc(v.call("a_earth", "A"))], [cap, v.call("a_earth", "B")]],
		"a_shadow": [[], [pc(v.call("a_shadow", "A"))], [pc(v.call("a_shadow", "B"))]],
		"a_light": [[pc(au.call("a_light").traits.charged)], [v.call("a_light", "A")], [pc(v.call("a_light", "B"))]],
		"dr_fire": [[cap, au.call("dr_fire").traits.kindle], [v.call("dr_fire", "A")], [pc(v.call("dr_fire", "B")), 50]],
		"dr_frost": [[tr.call("dr_frost").pierceN, pc(tr.call("dr_frost").piercePct)], [pc(v.call("dr_frost", "A"))], [pc(v.call("dr_frost", "B"))]],
		"dr_storm": [[tr.call("dr_storm").down], [v.call("dr_storm", "A")], [pc(v.call("dr_storm", "B"))]],
		"dr_earth": [[50, pc(tr.call("dr_earth").hoardShield)], [pc(v.call("dr_earth", "A"))], [pc(v.call("dr_earth", "B"))]],
		"dr_shadow": [[pc(tr.call("dr_shadow").packFury), G.furyTime], [pc(v.call("dr_shadow", "A"))], []],
		"dr_light": [[tr.call("dr_light").firstThrow], [S.spear], [pc(v.call("dr_light", "B")), S.blindT]],
		"t_fire": [[tr.call("t_fire").boil, cap], [v.call("t_fire", "A")], [v.call("t_fire", "B")]],
		"t_frost": [[tr.call("t_frost").frostbite], [v.call("t_frost", "A")], [v.call("t_frost", "B")]],
		"t_storm": [[tr.call("t_storm").pierceN, pc(tr.call("t_storm").piercePct)], [pc(v.call("t_storm", "A")), S.dotT], [G.breachEvery, v.call("t_storm", "B")]],
		"t_earth": [[pc(tr.call("t_earth").shieldWall)], [S.crush, v.call("t_earth", "A")], [pc(v.call("t_earth", "B"))]],
		"t_shadow": [[au.call("t_shadow").traits.dread], [S.sunder, v.call("t_shadow", "A")], [pc(v.call("t_shadow", "B")), S.blindT]],
		"t_light": [[tr.call("t_light").moonmend.every, tr.call("t_light").moonmend.n, pc(tr.call("t_light").moonmend.pct)], [pc(v.call("t_light", "A"))], [pc(v.call("t_light", "B")), G.furyTime]],
	}
	# the new commanders' and unique buildings' (Dragonkin and Tidefolk)
	var hoard := func(x: float) -> Array: return [pc(x), 1000, pc(x * G.hoardGold)]
	RULES.merge({
		"c_nest": [hoard.call(tr.call("c_nest").hoard), hoard.call(v.call("c_nest", "A")), [v.call("c_nest", "B")]],
		"c_pier": [[tr.call("c_pier").surge], [v.call("c_pier", "A")], [pc(v.call("c_pier", "B"))]],
		"q_egg": [[G.hatchEvery, tr.call("q_egg").hatch, pc(tr.call("q_egg").brood), pc(tr.call("q_egg").brood * G.broodMax)], [pc(v.call("q_egg", "A")), pc(v.call("q_egg", "A") * G.broodMax)], [cap, v.call("q_egg", "B")]],
		"q_whirlpool": [[G.whirl], [v.call("q_whirlpool", "A")], [v.call("q_whirlpool", "B")]],
	})
	for b in GD.BUILDINGS + ["c_nest", "c_pier", "q_egg", "q_whirlpool"].map(func(id): return GD.DEF[id]):
		ok(RULES.has(b.id), b.id + ": add its numbers to RULES")
		if not RULES.has(b.id): continue
		var r: Array = RULES[b.id]
		agree(b.id + " short line", CT.short(b)[1], r[0])
		agree(b.id + " path A", b.paths.A.text, r[1])
		agree(b.id + " path B", b.paths.B.text, r[2])
		for k in ["A", "B"]:   # what the path changes in the short line: words that stand there, and only numbers the path itself names
			for x in b.paths[k].get("card", []):
				ok(b.card.text.count(x[0]) == 1, "%s path %s: \"%s\" stands once in \"%s\"" % [b.id, k, x[0], b.card.text])
				for n in _num.search_all(x[1]): ok(r[1 + int(k == "B")].any(func(w): return is_equal_approx(w, n.get_string().to_float())), "%s path %s: %s is the path's number" % [b.id, k, n.get_string()])
	for b in GD.COMMANDER_BUILDINGS + GD.UNIQUE_BUILDINGS:
		for k in b.paths: for x in b.paths[k].get("card", []): ok(b.card.text.count(x[0]) == 1, "%s path %s: \"%s\" stands once in \"%s\"" % [b.id, k, x[0], b.card.text])
	ok(CT.short(GD.DEF.q_whirlpool, ["B"])[1].contains("×3") and CT.short(GD.DEF.d_light, ["B"])[1].find("flyers") < 0 and CT.short(GD.DEF.de_fire, ["A", "B"])[1].contains("+55% damage."), "a picked path's numbers stand in the building's own line")
	# the new heroes, ability by ability, and the new commanders
	var gives := func(id, k): return GD.DEF[id].abilities.filter(func(x): return x.gives.has(k))[0].gives[k]
	var breath: Dictionary = gives.call("n_kaelith", "breath"); var grasp: Dictionary = gives.call("n_nereza", "grasp"); var kraken: Dictionary = gives.call("n_nereza", "kraken")
	var HEROES := {
		"n_kaelith": [[breath.every, cap, breath.t], [pc(gives.call("n_kaelith", "kingsWrath"))], [S.burnT], [cap], [50, pc(gives.call("n_kaelith", "dragonForm").heal), gives.call("n_kaelith", "dragonForm").mult]],
		"n_nereza": [[cap - 1, pc(gives.call("n_nereza", "splash").pct)], [S.crush, gives.call("n_nereza", "shortCircuit")], [pc(gives.call("n_nereza", "peck")), S.blindT], [grasp.every, grasp.n], [kraken.every, kraken.n, pc(kraken.mult), kraken.t]],
	}
	for id in HEROES: for i in 5: agree("%s ability %d" % [id, i + 1], GD.DEF[id].abilities[i].text, HEROES[id][i])
	var led := func(id): return GD.commander(id).v
	for x in [["veyra", [pc(led.call("veyra").dragon)], [-led.call("veyra").towerDmg, led.call("veyra").towerWrath]], ["magra", [pc(led.call("magra").army), pc(led.call("magra").upgrades - 1)], [-led.call("magra").towerDmg, led.call("magra").towerEach]],
			["hadrum", [pc(1 - led.call("hadrum").mineCost)], [led.call("hadrum").towerHp, -led.call("hadrum").towerDmg]], ["ozrith", [pc(led.call("ozrith").less)], [-led.call("ozrith").towerDmg, led.call("ozrith").towerKind]], ["oren", [pc(led.call("oren").quicken)], [led.call("oren").towerBreak, cap - 1]]]:
		agree(x[0], GD.commander(x[0]).text, x[1]); agree(x[0] + "'s tower", GD.commander(x[0]).towerText, x[2])
	# ---- the faction and element bonuses (at 2, at 4 and at 6), the relics and the boss rules ----
	var BONUS := {
		"Humans": [[pc(1 - G.discipline)], [pc(1 - G.discipline4)], [pc(G.veteran)]], "Elves": [[pc(G.swiftness - 1)], [pc(G.swiftness4 - 1)], [S.twiceEvery, S.twice]],
		"Dwarves": [[pc(1 - G.masterCraft)], [pc(1 - G.masterCraft4)], [G.masterworkTo]], "Orcs": [[S.warband], [S.warband4], [G.warDrumsEvery, G.warDrumsN, pc(G.heroMore)]],
		"Undead": [[pc(G.reanimChance), pc(G.skeletonPct)], [pc(G.reanimChance4), pc(G.skeletonPct)], [G.colossusDeaths]], "Demons": [[pc(1 - G.terror)], [pc(1 - G.terror4)], [G.hellgateEvery]],
		"Fire": [[pc(G.wildfirePct), cap - 1], [pc(G.wildfirePct4), cap - 1], []], "Frost": [[pc(1 - G.frostSlow)], [pc(1 - G.frostSlow4)], [G.shatterStacks, S.frozen]],
		"Storm": [[pc(G.chainChance), S.stormArcs, pc(G.chainPct)], [pc(G.chainChance4), S.stormArcs, pc(G.chainPct)], [G.thunderEvery]], "Earth": [[pc(G.stoneskin)], [pc(G.stoneskin4)], []],
		"Shadow": [[pc(G.evasion)], [pc(G.evasion4)], [S.ambush]], "Light": [[G.divineTime], [G.divineTime4], []],
		"Beastkin": [[pc(G.openStep), pc(G.openCap)], [pc(G.openStep4), pc(G.openCap4)], [G.stampedeEvery, G.stampedeTime]], "Automata": [[pc(G.assembly)], [pc(G.assembly4)], [G.overclockEvery, pc(G.heroMore)]],
		"Dragonkin": [[pc(G.wrath)], [pc(G.wrath4)], [G.dragonK]], "Tidefolk": [[pc(G.depth), pc(G.depthMax)], [pc(G.depth4), pc(G.depthMax4)], [G.abyss]],
		"Aether": [[pc(G.starStep), pc(G.starMax)], [pc(G.starStep), pc(G.starMax)], [pc(2 * G.starStep), pc(2 * G.starMax)]],
	}
	for k in GD.BONUS_INFO:
		ok(BONUS.has(k), k + ": add its bonus's numbers to BONUS")
		if not BONUS.has(k): continue
		agree(k + " bonus", GD.BONUS_INFO[k][1], BONUS[k][0])
		agree(k + " bonus at 4", GD.BONUS_INFO[k][2], BONUS[k][1])
		agree(k + " bonus at 6", GD.BONUS_INFO[k][3], BONUS[k][2])
	var RELICS := {"r_lattice": [G.latticeReach], "r_pennant": [pc(G.pennantStep)], "r_lone": [G.loneN, G.loneEvery, pc(G.heroMore)], "r_bell": [pc(G.heroMore)], "r_stakes": [GD.RUN.LAND.stakes],
		"r_both": [G.pathLevel], "r_hermit": [pc(G.hermit)], "r_mason": [pc(G.mason), G.rowMin], "r_twin": [pc(1 - G.twinCost)], "r_loan": [G.loanGold, G.loanBack], "r_satchel": [pc(G.satchel)],
		"r_vulture": [pc(G.vulture)], "r_keystone": [pc(G.keystone)], "r_horn": [pc(G.hornAt), pc(G.hornHp), pc(G.heroMore)],
		"r_drill": [pc(G.drill)], "r_hammer": [G.hammerFrom, pc(1 - G.hammerCost)],
		"r_scales": [G.scalesMin, pc(G.scales)], "r_motley": [pc(G.motley)], "r_gem": [pc(G.gem)], "r_nest": [pc(G.nest)], "r_acorn": [pc(G.acorn), pc(G.acornMax)],
		"r_egg": [G.eggN, pc(1 - G.egg), snappedf(100 * (1 - G.egg * (1 + G.heroMore * G.eggN)), 0.1)], "r_conch": [2, pc(G.heroMore)], "r_allied": [G.allied]}
	for r in GD.RUN.RELICS.filter(func(x): return x.has("rule")):
		agree(r.name, r.text, RELICS.get(r.id, []))
	for r in GD.RUN.RELICS:   # its rule, in large writing beside its card (docs/ui-wording.md)
		var line: String = load("res://godot/run/run.gd").relicRule(r.id)
		ok(line != "" and line.length() <= 110 and line.ends_with(".") and not line.begins_with(r.name), "%s: a sentence of 110 characters at most: \"%s\"" % [r.name, line])
	var BOSS := {"swarm": [G.swarmN, pc(G.swarmHp)], "laststand": [pc(G.lastStandAt), G.lastStandDmg]}
	for r in GD.RUN.BOSS_RULES: agree(r.name, r.text, BOSS.get(r.id, []))
	var TWISTS := {"tight": func(v): return [v.start, v.start], "ley": func(v): return [pc(v.dmg)], "fog": func(v): return [v.range], "scorch": func(v): return [pc(v.hp)],
		"strike": func(v): return [v.cost], "veins": func(v): return [v.gold], "banners": func(v): return [v.n], "crumble": func(v): return [pc(v.life)], "riven": func(v): return [v.lanes], "outpost": func(v): return [v.n], "cart": func(v): return [pc(v.hit)]}
	for t in GD.RUN.TWISTS: agree(t.name, t.text, TWISTS[t.id].call(t.v) if TWISTS.has(t.id) else [])
	# the traits a building can be found with (RUN.TRAITS), against what they give and, where sim.gd keeps the number, what they do
	var give := func(id): return GD.RUN.TRAITS.filter(func(t): return t.id == id)[0].gives[id]
	var TRAITS := {"thorns": [pc(give.call("thorns"))], "shielded": [give.call("shielded")], "volatile": [give.call("volatile").dmg, cap], "freezing": [give.call("freezing")], "vampiric": [pc(give.call("vampiric"))], "splitting": [Sim.SPLIT_N]}
	for t in GD.RUN.TRAITS:
		ok(TRAITS.has(t.id), t.id + ": add its numbers to TRAITS")
		agree(t.name, t.text, TRAITS.get(t.id, []))
		ok(t.text.length() <= 60 and t.name.length() <= 9, "%s: %d characters (one line on a sheet, one word on a card)" % [t.name, t.text.length()])
	agree("the boss's second phase", GD.RUN.BOSS_PHASE.text, [pc(G.gateAt)])

# ---- the numbers sim.gd keeps to itself, measured by playing them out ----
func field(player := {}, deck := ["u_shadow"]) -> void:
	st = Sim.newBattle(deck, Sim.rollEnemy(3), {"player": player})
	st.sides[0].gold = 1e6
	open_all(st.sides[0])

# a unit that hits for 100 and can't be killed; side 1 stands 2 m in front of side 0
func unit(side: int, traits := {}, lat := 0.0, pos := -1.0) -> Sim.Unit:
	return Sim.makeUnit(st, side, {"name": "Test", "kind": "melee", "hp": 1e6, "dmg": 100.0, "ivl": 1.0, "rng": 2.0, "spd": 1.0, "dt": "Slashing", "at": "Medium", "traits": traits},
		pos if pos >= 0 else 50.0 + 2 * side, null, null, null, false, lat)

# one blow of a on b: how many times the usual damage it does
func hit(a: Sim.Unit, b: Sim.Unit) -> float:
	var hp := b.hp
	Sim.hitUnit(st, a, b)
	return (hp - b.hp) / (a.dmg * float(GD.TYPE_TABLE[a.dt][b.at]))

# how many of five others beside or behind the target a blow with these traits hurts, and how much each, as a share of the blow
func others(traits: Dictionary, bonus := {}) -> Array:
	field()
	st.sides[0].levels = bonus
	var a := unit(0, traits)
	var b := unit(1)
	var near := range(5).map(func(i): return unit(1, {}, 0.0, 53.0 + 0.2 * i))
	for i in 60:   # often enough for a chance
		hit(a, b)
		var hurt := near.filter(func(x): return x.hp < x.maxHp)
		if hurt.size(): return [float(hurt.size()), (hurt[0].maxHp - hurt[0].hp) / (b.maxHp - b.hp) * (i + 1)]
	return [0.0, 0.0]

# the traits an upgrade path gives, "e_stormA"
func path_traits(k: String) -> Dictionary:
	var s := {"traits": {}, "spd": 1.0, "rng": 10.0}
	var b := Sim.Building.new()
	b.def = GD.DEF[k.left(-1)]
	b.path = k.right(1)
	b.level = 4
	var v := Sim.pathVal(b, 4)
	Sim.selfPath(s, b, 4)
	Sim.auraPath(s, k, v)
	return s.traits

# the blow (counted from 1) on which hurts() first says yes
func first(traits: Dictionary, hurts: Callable) -> float:
	field()
	var a := unit(0, traits)
	var b := unit(1)
	for n in range(1, 20):
		hit(a, b)
		if hurts.call(b): return float(n)
	return NAN

func _measure() -> Dictionary:
	var S := {}
	# what one blow leaves on the target, and what the next blows are worth
	var after := func(traits: Dictionary) -> Array:
		field()
		var a := unit(0, traits)
		var b := unit(1)
		hit(a, b)
		return [a, b]
	var p: Array = after.call({"mark": true})
	S.markT = p[1].markT
	S.mark = pc(hit(unit(0), p[1]) - 1)
	p = after.call({"shred": true})
	S.sunderT = p[1].vulnT
	S.sunder = pc(hit(p[0], p[1]) - 1)
	p = after.call({"weaken": true})
	S.weakT = p[1].weakT
	S.weak = pc(1 - hit(p[1], p[0]))
	S.burnT = after.call({"burn": true})[1].burnT
	S.dotT = after.call({"bleed": 0.5})[1].dotT
	ok(after.call({"poison": 0.5})[1].dotT == S.dotT, "Bleed and Poison darts last as long")
	p = after.call({})
	p[1].frozenT = 1.0
	S.frozen = hit(p[0], p[1])
	p = after.call({})
	p[0].ambush = true
	S.ambush = hit(p[0], p[1])
	p = after.call({})
	p[0].avengeT = 1.0
	S.avenge = hit(p[0], p[1])
	p = after.call({"ramp": true})
	p[0].ramp = 1
	S.ramp = pc(hit(p[0], p[1]) - 1)
	# Execute: the first tenth of a percent of health at which it no longer strikes harder
	p = after.call(path_traits("e_shadowA"))
	p[1].hp = p[1].maxHp / 100
	S.fin = hit(p[0], p[1])
	S.finAt = NAN
	for i in range(1, 1001):
		p[1].hp = p[1].maxHp * i / 1000.0
		if hit(p[0], p[1]) < S.fin - 1e-6:
			S.finAt = i / 10.0
			break
	# blows that do something every so often
	S.after = first({"aftershock": 1.0}, func(b): return b.stunT > 0)
	S.solid = first({"frozenSolid": 1.0}, func(b): return b.frozenT > 0)
	# Frost rounds: every 5th shot in a row freezes, also once Lock on's bonus is at its most
	field()
	var gun := unit(0, {"lock": true, "frostRound": 1.0})
	var aim := unit(1)
	var froze := []
	for n in range(1, 21):
		aim.frozenT = 0.0
		hit(gun, aim)
		if aim.frozenT > 0: froze.append(n)
	ok(froze == [5, 10, 15, 20], "Frost rounds freeze with shots %s" % [froze])
	# what else a blow hits
	S.pierce = pc(others({"pierce": true})[1])
	S.pierceN = others(path_traits("e_stormA").merged({"pierce": true}))[0]
	S.arcs = others({"chain1": true})[0]
	S.chainN = others(path_traits("d_stormA").merged({"chain1": true}))[0]
	S.stormArcs = others({}, {"Storm": 6.0})[0]
	# Dragonkin and Tidefolk: what a first throw is worth, how long blinding lasts, and which hit of Crushing claws stuns
	field()
	var a := unit(0, path_traits("dr_lightA").merged({"firstThrow": 2.0})); var thrown := unit(1)
	S.spear = hit(a, thrown)
	ok(near(hit(a, thrown), 1.0), "only the first throw at an enemy is worth more")
	S.blindT = after.call({"firstThrow": 2.0}.merged(path_traits("dr_lightB")))[1].blindT
	S.crush = first({"shortCircuit": 1.0}, func(b): return b.stunT > 0)
	# kills: Bloodlust, Ash cloud on the killer's side, Soul harvest
	field()
	a = unit(0, {"growOnKill": true})
	Sim.kill(st, unit(1), a, {})
	S.kill = pc(a.growth)
	for i in 100: Sim.kill(st, unit(1), a, {})
	S.killMax = pc(a.growth)
	# Shared blood: what a Wight heals, the most hurt ally nearby heals too
	field()
	var wight := unit(0, {"lifesteal": 0.3}.merged(path_traits("u_stormB")))
	var worst := unit(0)
	var scratched := unit(0)
	var enemy := unit(1)
	for u in [wight, worst, scratched]: u.maxHp = 1000.0; u.hp = 900.0
	worst.hp = 100.0
	Sim.hitUnit(st, wight, enemy)
	ok(wight.hp > 900 and near(worst.hp - 100, wight.hp - 900) and scratched.hp == 900, "Shared blood heals the most hurt ally as much as the Wight")
	# Net throw: every 3rd hit stuns, on the ground too
	field()
	var rider := unit(0, path_traits("o_stormB"))
	var netted := unit(1)
	for i in 2: Sim.hitUnit(st, rider, netted)
	ok(netted.stunT == 0, "Net throw waits for the 3rd hit")
	Sim.hitUnit(st, rider, netted)
	ok(near(netted.stunT, float(GD.DEF.o_storm.paths.B.v)), "Net throw's 3rd hit stuns")
	# Mirror image: one copy, and the copy leaves none
	field()
	var decoy := unit(0, path_traits("a_shadowB"))
	Sim.kill(st, decoy, unit(1), {})
	var copies: Array = st.units.filter(func(x): return x.owner == 0 and not x.dead)
	ok(copies.size() == 1 and near(copies[0].hp, decoy.maxHp * float(GD.DEF.a_shadow.paths.B.v)) and copies[0].bounty == 0, "a Decoy leaves a copy with less health")
	Sim.kill(st, copies[0], unit(1), {})
	ok(st.units.filter(func(x): return x.owner == 0 and not x.dead).is_empty(), "and the copy leaves none")
	# Wildfire: an enemy that dies burning bursts among its own, even once the Adept has fallen, and one that isn't burning doesn't
	for lit in [true, false]:
		field()
		var adept := unit(0, {"burn": true}.merged(path_traits("e_fireA")))
		var burning := unit(1)
		var beside: Array = range(4).map(func(_i): return unit(1))
		var friend := unit(0)
		if lit: Sim.setBurn(burning, adept, 3.0, 1.0)
		if lit: adept.dead = true
		Sim.kill(st, burning, null, {})
		ok(beside.filter(func(x): return x.hp < x.maxHp).size() == (int(GD.CFG.splashCap) if lit else 0) and friend.hp == friend.maxHp, "Wildfire: %s" % ("a burning enemy bursts" if lit else "no fire, no burst"))
	# Blood frenzy: one Grunt's kill counts for all of that player's, near or far, and for nobody else
	field()
	a = unit(0, {"growOnKill": true}.merged(path_traits("o_earthA")))
	var mate := unit(0, {"growOnKill": true}, 30.0)
	var other := unit(0)
	var theirs := unit(1, {"growOnKill": true})
	Sim.kill(st, unit(1), mate, {})
	ok(a.growth == 0 and pc(mate.growth) == S.kill, "a Grunt without Blood frenzy keeps its kill to itself")
	Sim.kill(st, unit(1), a, {})
	ok(pc(a.growth) == S.kill and pc(mate.growth) == S.kill + pc(GD.DEF.o_earth.paths.A.v), "Blood frenzy: +%s%% for the killer as ever, +%s%% for a Grunt far off" % [pc(a.growth), pc(mate.growth) - S.kill])
	ok(other.growth == 0 and theirs.growth == 0, "and nothing for other units or the enemy's Grunts")
	for i in 100: Sim.kill(st, unit(1), a, {})
	ok(pc(mate.growth) == S.killMax and pc(a.growth) == S.killMax, "never more than Bloodlust's most")
	field()
	a = unit(0)
	Sim.kill(st, unit(1, {"deathBurst": {"r": 3.0, "dmg": 1.0}, "ashCloud": 0.5}), a, {})
	S.ashT = a.blindT
	field()
	var b: Sim.Building = Sim.place(st, 0, "u_shadow", 1, 1)
	var dmg: float = Sim.effectiveSpec(st.sides[0], b).dmg
	b.harvest = 1
	S.harvest = pc(Sim.effectiveSpec(st.sides[0], b).dmg / dmg - 1)
	b.harvest = 1000
	S.harvestMax = pc(Sim.effectiveSpec(st.sides[0], b).dmg / dmg - 1)
	b.harvest = 1
	# Warband: stronger units, never more of them; at 2 only the Orcs' own
	field({}, ["o_light", "u_shadow"])
	var side: Sim.SideState = st.sides[0]
	var two := [Sim.place(st, 0, "o_light", 0, 0), Sim.place(st, 0, "u_shadow", 0, 4)]
	side.levels = {}
	var was := two.map(func(x): return Sim.effectiveSpec(side, x))
	for at in [["warband", 2.0], ["warband4", 4.0]]:
		side.levels = {"Orcs": at[1]}
		var now := two.map(func(x): return Sim.effectiveSpec(side, x))
		S[at[0]] = pc(now[0].dmg / was[0].dmg - 1)
		ok(pc(now[0].hp / was[0].hp - 1) == S[at[0]], "Warband adds as much health as damage")
		ok(now[0].n == was[0].n and now[1].n == was[1].n, "Warband spawns no more units")
		ok(pc(now[1].dmg / was[1].dmg - 1) == (0.0 if at[1] < 4 else S[at[0]]), "at 2 only Orc units get it, at 4 all do")
	# Double Strike: which attack lands twice, and how often it lands
	field()
	st.sides[0].levels = {"Elves": 6.0}
	a = unit(0)
	var foe := unit(1)
	S.twiceEvery = NAN; S.twice = NAN
	for i in range(1, 20):
		var nh: int = a.nh
		Sim.attack(st, a, foe)
		if a.nh > nh + 1:
			S.twiceEvery = float(i); S.twice = float(a.nh - nh)
			break
	# Flings goblins: shots for each goblin
	field()
	a = unit(0, {"launch": true})
	foe = unit(1)
	a.rng = 22.0
	for i in 12: Sim.attack(st, a, foe)
	Sim.flyShots(st, 0.0, true)
	S.fling = 12.0 / (st.bySide[0].size() - 1)
	# Mend: how many more a Mass mend reaches, and how long Dark rite lasts
	field()
	var hurt := range(6).map(func(i): return unit(0, {}, 0.1 * i))
	for x in hurt: x.hp /= 2
	Sim.attack(st, unit(0, {"heal": true, "massMend": 0.5, "darkRite": 0.5}), unit(1))
	var mended := hurt.filter(func(x): return x.hp > x.maxHp / 2)
	S.mendN = mended.size() - 1.0
	S.riteT = mended[0].riteT
	# Regrowth: health back in a second of battle, out of reach of anyone
	field()
	a = unit(0, {"regen": true})
	a.hp /= 2
	st.phase = "combat"
	for i in 20: Sim.tick(st, 0.05)
	S.regen = pc(a.hp / a.maxHp - 0.5)
	return S

# ---- the stat sheet (kit.gd sheet(): inspector, deck list, muster) ----
func _nodes(n: Node, out := []) -> Array:
	out.append(n)
	for c in n.get_children(): _nodes(c, out)
	return out

# what a card on offer brings your counts to (Evan, 2026-12-22: "Yes, show the count")
func _counts() -> void:
	var Kit = load("res://godot/ui/core/kit.gd")
	var Tile = load("res://godot/ui/core/tile.gd")
	var said := func(c: Control) -> Array: return _nodes(c).filter(func(n): return n is Label and n.name.begins_with("Brings")).map(func(n): return n.text)
	for b in GD.BUILDINGS:
		var brings := {b.faction: [3, 4], b.element: [1, 1]}
		var sheet: Control = Kit.sheet(b, {"brings": brings, "gold": true})
		ok(said.call(sheet) == [b.faction + " 3 → 4", b.element + " 1"], "%s: the sheet says %s" % [b.id, said.call(sheet)])
		# what it costs in battle is in the sheet and never on the card, where it read as the price in crowns (Evan, 2026-12-23)
		var costs := func(c: Control) -> bool: return _nodes(c).any(func(n): return n is Label and (str(int(b.cost)) in n.text or CT.whole(b.cost) in n.text))
		ok("Costs %s gold in battle" % CT.whole(b.cost) in _nodes(sheet).filter(func(n): return n is Label).map(func(n): return n.text), b.id + ": its sheet says what it costs in battle")
		sheet.free()
		var card: Control = Tile.new().setup({"def": b, "width": 138, "brings": brings})
		ok(said.call(card) == ["3 → 4", "1"], "%s: the card says %s" % [b.id, said.call(card)])
		ok(not costs.call(card), b.id + ": its card shows a gold cost")
		card.free()
		card = Tile.new().setup({"def": b, "width": 138, "brings": {b.faction: [0, 1], b.element: [0, 1]}})
		ok(said.call(card).is_empty(), b.id + ": a count for a tag you own none of")
		card.free()
	# a relic's card, and a count that falls
	for x in [[{"Storm": [3, 4]}, ["3 → 4"]], [{"Storm": [0, 1]}, []], [{}, []]]:
		var relic: Control = Tile.new().setup({"name": "Thunder Horn", "width": 138, "brings": x[0]})
		ok(said.call(relic) == x[1], "a relic's card says %s" % [said.call(relic)])
		relic.free()
	var falls: Label = Kit.brought("Storm", [4, 3], 22)
	ok(falls.text == "4 → 3" and not falls.has_theme_stylebox_override("normal"), "a count that falls is not on gold")
	falls.free()

# the line that says what a bonus does, on a relic and at the Turncoat's Oath: the step it brings you to, else the next one. Each
# step says in its first words who gets it: at 2 only that faction's or element's own, at 4 all of yours (critic pass 20)
const FOLK := {"Humans": "Human", "Dwarves": "Dwarf", "Elves": "Elf", "Orcs": "Orc", "Undead": "Undead", "Demons": "Demon", "Beastkin": "Beastkin", "Automata": "Automata"}
func _bonus_lines() -> void:
	var T = load("res://godot/ui/core/tag_counts.gd")
	for tag in GD.BONUS_INFO:
		var i: Array = GD.BONUS_INFO[tag]
		var own := RegEx.create_from_string("\\b%s (units|buildings)\\b" % FOLK.get(tag, tag))
		ok(own.search(i[1]) != null and not (" your units" in i[1]), "%s at 2 doesn't say that only its own get it: %s" % [tag, i[1]])
		ok(own.search(i[2]) == null and ("all your " in i[2].to_lower() or "any of your units" in i[2]), "%s at 4 doesn't say that all of yours get it: %s" % [tag, i[2]])
		for k in [1, 2, 3]: ok(i[k].length() <= 100, "%s: a line of %d characters" % [tag, i[k].length()])
		var at: Array = GD.steps(tag)   # 2, 4 and 6; Aether's 1, 2 and 3
		var line := func(n: int): return T.bonus_line(tag, [n - 1, n])
		ok(line.call(at[0]) == "[b]%s:[/b] %s." % [i[0], i[1]], tag + " at 2: " + line.call(at[0]))
		var four: String = line.call(at[1])
		ok(four == "[b]%s:[/b] %s." % [i[0], i[2]], "%s at 4: %s" % [tag, four])
		ok(line.call(at[2]) == "[b]%s:[/b] %s." % [i[3].get_slice(": ", 0), i[3].trim_prefix(i[3].get_slice(": ", 0) + ": ")], tag + " at 6: " + line.call(at[2]))
		var last: Array = load("res://godot/ui/core/bonus_tip.gd").rows(tag)[-1]
		ok("%s: %s" % [last[1], last[2]] == i[3], "%s: the Bonuses window has the whole line at 6: %s" % [tag, last])
		ok(T.bonus_line(tag, [at[0], at[0]]) == four.replace("[b]", "[b]At %d: " % at[1]) and T.bonus_line(tag, [0, 0]).begins_with("[b]At %d: " % at[0]) and line.call(at[2] + 1) == "" and T.bonus_now(tag, at[2] - 1) == four, tag + ": the step ahead, and none after 6")
	for r in GD.RUN.RELICS:
		if r.get("tag"): ok(not ("bonus" in load("res://godot/run/run.gd").describeRelic(r.id)), r.name + " leaves the bonus to that line")
	# the words of docs/word-list.md: none of the old ones comes back
	var old := RegEx.create_from_string("(?i)\\b(spawners?|touching|dare|temper|(?<!per )seconds?|arrives?|enemy tower life)\\b|\\d m\\b")
	var say := func(where: String, t): ok(old.search(str(t)) == null, "%s: \"%s\" has an old word (docs/word-list.md)" % [where, t])
	for b in GD.BUILDINGS + GD.COMMANDER_BUILDINGS + GD.UNIQUE_BUILDINGS:
		for t in [b.card.text, b.paths.A.text, b.paths.B.text]: say.call(b.id, t)
	for k in GD.BONUS_INFO: say.call(k, " ".join(GD.BONUS_INFO[k]))
	for x in GD.RUN.RELICS + GD.RUN.TWISTS + GD.RUN.TIERS + GD.RUN.BOSS_RULES + GD.RUN.EVENTS + GD.RUN.TRAITS: say.call(x.id, " ".join(["text", "short", "more", "gain", "cost"].map(func(f): return str(x.get(f, "")))))
	# "What even is a stop?" (Evan, 2027-01-01): a place on the map goes by what it is
	var stop := RegEx.create_from_string("(?i)\\bstops?\\b")
	var strip = load("res://godot/ui/core/team_strip.gd"); var pause = load("res://godot/ui/screens/pause.gd")
	var said: Array = pause.WHERE.values() + pause.PLACES.values() + strip.DOING.values()
	for c in load("res://godot/ui/core/guide_steps.gd").CHAPTERS: for x in c.steps: said.append(" ".join(["title", "text", "doText"].map(func(k): return x.get(k, ""))))
	for v in [null, 3]: said.append(strip.wait_line({"phase": "map", "map": {"floors": [[{}, {}]]}, "coop": {"phase": "vote", "me": 0, "votes": [v]}}))
	for t in said: ok(stop.search(t) == null, "\"%s\" speaks of a stop" % t)
	for what in strip.DOING:   # a teammate who isn't done here: what they are doing
		ok(strip.state_of({"away": [false, false], "phase": "prep", "done": [true, false], "pact": [false, false], "votes": [null, null], "doing": ["map", what]}, 1) == strip.DOING[what], what + ": the team strip says it")

func _sheets() -> void:
	var Kit = load("res://godot/ui/core/kit.gd")   # loaded here: it needs the autoloads
	var kind_tip := RegEx.create_from_string("Spawner:|(Melee|Ranged|Caster|Siege|Flying): ")
	var size := RegEx.create_from_string("\\d ?[×x] ?\\d")
	for b in GD.BUILDINGS + GD.UNIQUE_BUILDINGS:
		# partners were removed (Evan, 2026-12-21)
		ok(not (b.has("adj") or b.has("adjText") or b.has("auraAdj")), b.id + ": the data has a partner field again")
		var sheet: Control = Kit.sheet(b)
		var all := _nodes(sheet)
		var words := all.map(func(n): return (n.text if n is Label or n is RichTextLabel else "") + " " + (n.tooltip_text if n is Control else ""))
		ok(not "\n".join(words).to_lower().contains("partner"), b.id + ": the card still speaks of partners")
		# Evan, 2026-12-22: "don't display icons for Spawner or unit type" (what it is good for is another matter, and has one: docs/roles.md)
		ok(not all.any(func(n): return n is TextureRect and kind_tip.search(n.tooltip_text) != null and n.tooltip_text != Kit.CT.role_tip(b)), b.id + ": an icon for the spawner or the unit type")
		ok(size.search("\n".join(words)) == null, b.id + ": the size is written out")
		ok(all.any(func(n): return n.name == "Footprint" and n is TextureRect and n.texture != null), b.id + ": no drawn footprint")
		var at := func(what: String): return words.find_custom(func(w): return w.strip_edges().begins_with(what))
		var ability: int = at.call(CT.ability_bb(b))
		ok(ability >= 0, b.id + ": the sheet does not say its ability")
		if b.get("unit") != null:
			var name_: int = at.call(CT.unit_lead(b))
			ok(CT.unit_lead(b).ends_with(b.unit.name) and name_ >= 0 and name_ < ability, b.id + ": the unit's name does not come before its ability")
			# Evan, 2026-12-23: "it is hard to tell what the damage and armor types of the units spawned by the building are"
			for t in [[b.unit.dt, CT.dmg_tip(b.unit.dt)], [b.unit.at, CT.arm_tip(b.unit.at)]]:
				ok(all.any(func(n): return n is HBoxContainer and n.tooltip_text == t[1] and n.get_child(0).texture != null and n.get_child(1).text == t[0]), "%s: the sheet does not name %s beside its icon" % [b.id, t[0]])
		# the two paths in one row, "or" between them (upgrade paths: Evan, 2026-12-19, at level 4 in battle you pick path A or B)
		var row: Array = sheet.find_child("Paths", true, false).get_children().filter(func(n): return n is HBoxContainer)
		var parts: Array = row[0].get_children() if row.size() == 1 else []
		ok(parts.size() == 3 and parts[1] is Label and parts[1].text == "or", b.id + ": the two paths are not side by side")
		for i in parts.size() / 2 + 1 if parts.size() else 0:
			var path: Dictionary = b.paths["AB"[i]]
			var said := _nodes(parts[i * 2]).filter(func(n): return n is Label or n is RichTextLabel).map(func(n): return n.text)
			ok(said.size() == 2 and said[0] == path.name and said[1].begins_with(path.text), "%s: path %s does not say its name and what it does" % [b.id, "AB"[i]])
		sheet.free()
		# a building that starts every battle at level 3 shows its numbers at level 3
		var high: Control = Kit.sheet(b, {"level": 3})
		var texts := _nodes(high).map(func(n): return n.text if n is Label or n is RichTextLabel else "")
		if b.get("unit") != null:
			var up := Sim.levelMult(3)
			ok(up > 1.0 and str(roundi(b.unit.hp * up)) in texts and CT.num(b.unit.dmg * up) in texts, b.id + ": the sheet at level 3 shows level 1 numbers")
			ok(CT.num(b.unit.ivl) + "s" in texts, b.id + ": attack speed has no line of its own")
		else:
			ok(texts.any(func(t): return t.contains("+" + CT.pct1(Sim.supportMult(3) - 1))), b.id + ": the sheet at level 3 shows level 1 numbers")
		high.free()

# ---- the footprint's tiles ----
func _footprints() -> void:
	var tiles := func(def, turned := 0) -> String:
		var c: Array = CT.cells_of(def, turned)
		c.sort()
		return " ".join(c.map(func(p): return "%d,%d" % [p.x, p.y]))
	ok(tiles.call({"w": 2, "h": 3}) == "0,0 0,1 0,2 1,0 1,1 1,2", "a building with no shape fills its rectangle")
	ok(tiles.call({"w": 1, "h": 2}, 1) == "0,0 1,0", "a turned 1 by 2 lies flat")
	var L := {"shape": ["#.", "##"]}   # as the data draws it
	GD._measure(L)
	ok(tiles.call(L) == "0,0 0,1 1,1", "footprint not read from " + str(L.shape))
	ok(tiles.call({"cells": [[0, 0], [0, 1], [1, 1]]}) == "0,0 0,1 1,1", "footprint not read from a list of tiles")
	var Kit = load("res://godot/ui/core/kit.gd")
	var Tile = load("res://godot/ui/core/tile.gd")
	# and drawn on every card, whichever shelf it is on (Evan, 2026-12-28), clear of the trait's corner and of the pips
	for b in GD.BUILDINGS + GD.COMMANDER_BUILDINGS + GD.UNIQUE_BUILDINGS:
		for w in [112, 138, 150, 200]:
			var card: Control = Tile.new().setup({"def": b, "width": w})
			var plan: Array = _nodes(card).filter(func(n): return n.name == "Plan")
			var full: Vector2 = Kit.Icons.footprint_size(CT.cells_of(b), 10)
			ok(plan.size() == 1 and plan[0].get_child(0).texture != null and is_equal_approx(plan[0].get_child(0).custom_minimum_size.aspect(), full.aspect()) and plan[0].get_child(0).tooltip_text == CT.cells_tip(CT.cells_of(b)), "%s: its card %d wide doesn't show its shape" % [b.id, w])
			if plan.size() == 1:
				var sz: Vector2 = plan[0].get_child(0).custom_minimum_size
				ok(sz.x <= w * 0.42 and sz.y <= w * 0.36 and sz.x / card.def.shape[0].length() >= 7, "%s: its shape is %s on a card %d wide" % [b.id, sz, w])
			card.free()
	ok(tiles.call(L, 1) == "0,0 0,1 1,0", "a turned L")
