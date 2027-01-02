# The tower's element (Sim.chooseElement, towerShot): when it can be picked, what it counts for, what each element's shots do, and
# that saves of a base, Echoes and co-op keep it.
extends "res://godot/tests/test.gd"

const Echo := preload("res://godot/steam/echo_store.gd")
const Ctl := preload("res://godot/battle_ui/battle_controller.gd")
const Coop := preload("res://godot/net/coop_session.gd")
const CT := preload("res://godot/ui/core/card_text.gd")

var st: Dictionary
var you: Sim.SideState

func run() -> bool:
	_the_pick()
	_the_count()
	_the_shots()
	_replay()
	_coop()
	_screen()
	return true

func battle(ids := ["h_fire", "d_frost"], opts := {}) -> void:
	st = Sim.newBattle(ids, Sim.rollEnemy(5), opts)
	you = st.sides[0]
	you.gold = 1e6

# up to the level that takes an element, the first
func to_element() -> void:
	while you.towerLvl < int(GD.CFG.towerElementAt): Sim.upgradeTower(st, 0)

func _the_pick() -> void:
	battle()
	while you.towerLvl < int(GD.CFG.towerElementAt) - 1: Sim.upgradeTower(st, 0)
	ok(not Sim.needsElement(you) and not Sim.chooseElement(st, 0, "Fire") and you.towerEl == "", "no element before the first upgrade")
	Sim.upgradeTower(st, 0)
	ok(Sim.needsElement(you), "the first upgrade wants an element")
	for no in ["Water", "", "Humans", null]: ok(not Sim.chooseElement(st, 0, no), "not an element: %s" % no)
	var gold := you.gold
	ok(Sim.startRound(st) and not Sim.chooseElement(st, 0, "Fire"), "a round can start without one, and none is picked in combat")
	while st.phase == "combat": Sim.tick(st, 0.05)
	you.gold = gold
	ok(Sim.chooseElement(st, 0, "Fire") and you.towerEl == "Fire" and you.gold == gold, "picked the round after, for free")
	ok(not Sim.needsElement(you) and not Sim.chooseElement(st, 0, "Frost") and you.towerEl == "Fire", "picked for good")
	while Sim.upgradeTower(st, 0): pass
	ok(you.towerLvl == int(GD.CFG.towerMax) and you.towerEl == "Fire" and Sim.towerCost(you) == null, "every level after it keeps it")
	ok(st.sides[1].towerEl == "", "the enemy's tower has none")
	battle()
	ok(you.towerEl == "", "the next battle starts without one")

func _the_count() -> void:
	battle(["h_fire", "d_fire", "d_frost"])
	var at = spot(you, GD.DEF.h_fire)
	Sim.place(st, 0, "h_fire", at[0], at[1], at[2])
	to_element()
	ok(you.counts.get("Fire") == 1 and you.lv("Fire") == 0, "one Fire building")
	Sim.chooseElement(st, 0, "Fire")
	ok(you.counts.get("Fire") == 2 and you.lv("Fire") == 2, "with the tower that makes two")
	at = spot(you, GD.DEF.d_frost)
	var b = Sim.place(st, 0, "d_frost", at[0], at[1], at[2])
	ok(you.counts.get("Fire") == 2 and you.counts.get("Frost") == 1, "still counted after placing")
	Sim.sell(st, 0, b.uid)
	ok(you.counts.get("Fire") == 2, "and after selling")
	# with Gathered Banners a tag you have counts for more; the tower makes it one you have
	battle(["h_fire"], {"twists": ["banners"]})
	to_element()
	var said: Dictionary = {}
	for x in _choices(): said[x.el] = x.to
	Sim.chooseElement(st, 0, "Storm")
	ok(you.counts.get("Storm") == 1 + int(st.twists.banners.n) and said.Storm == you.counts.Storm, "Gathered Banners: Storm %s, the screen said %s" % [you.counts.get("Storm"), said.Storm])

func _choices() -> Array:
	var ctl := Ctl.new()
	ctl.st = st
	return ctl.element_choices()

func unit(side: int, pos: float, o := {}) -> Sim.Unit:
	var u := Sim.makeUnit(st, side, {"name": "Dummy", "kind": "melee", "hp": o.get("hp", 1000.0), "dmg": o.get("dmg", 0.0), "ivl": 1.0, "rng": 2.5, "spd": 0.0,
		"dt": "Slashing", "at": "Medium", "rad": 0.8, "traits": {}}, pos, null, null, null, false, o.get("lat", 0.0))
	return u

# one shot at an enemy at 10 m with two beside it, one 6 m off, two of yours near and one far away
func shot(el: String) -> Dictionary:
	battle(["h_fire"])
	to_element()
	if el != "": Sim.chooseElement(st, 0, el)
	Sim.startRound(st)
	st.units = []
	Sim.indexUnits(st)
	var f := {"tgt": unit(1, 10), "a": unit(1, 11, {"lat": 1.0}), "b": unit(1, 11, {"lat": -1.0}), "off": unit(1, 16), "near": unit(0, 8), "hurt": unit(0, 4, {"lat": 3.0}), "far": unit(0, 60)}
	f.hurt.hp = 300.0; f.near.hp = 900.0; f.far.hp = 10.0
	f.dmg = float(GD.CFG.towerDmg) + you.towerDmgBonus
	f.done = Sim.towerShot(st, you, f.tgt)
	f.lost = func(k): return f[k].maxHp - f[k].hp
	return f

func _the_shots() -> void:
	var C: Dictionary = GD.CFG
	for el in [""] + GD.ELEMENTS:
		var f := shot(el)
		ok(near(f.lost.call("tgt"), f.dmg), "%s: the shot hits as hard as a plain one" % el)
		var others: float = f.lost.call("a") + f.lost.call("b") + f.lost.call("off")
		ok(near(f.done, f.dmg + others), "%s: the damage is counted" % el)
		if el not in ["Fire", "Storm"]: ok(others == 0, "%s: only the target is hurt" % el)
		ok((f.tgt.slowT > 0) == (el == "Frost") and (f.tgt.blindT > 0) == (el == "Shadow"), "%s: slows or blinds" % el)
		ok((f.near.shield > 0) == (el == "Earth") and f.hurt.shield == 0 and f.far.shield == 0, "%s: shields the unit nearest the target" % el)
		ok((f.hurt.hp > 300) == (el == "Light") and f.near.hp == 900 and f.far.hp == 10, "%s: heals the most hurt unit near the tower" % el)
		match el:
			"Fire": ok(near(f.lost.call("a"), f.dmg * C.towerSplash) and f.lost.call("off") == 0, "Fire splashes to the two beside the target")
			"Frost": ok(near(f.tgt.slowP, 1 - C.chillSlow) and f.tgt.slowT == C.chillTime, "Frost slows")
			"Shadow": ok(f.tgt.blindP == C.towerBlind and f.tgt.blindT == C.towerBlindTime, "Shadow blinds")
			"Earth":
				ok(near(f.near.shield, f.dmg * C.towerShield), "Earth's shield")
				for i in 100: Sim.towerShot(st, you, f.tgt); f.tgt.hp = 1000
				ok(near(f.near.shield, f.near.maxHp * C.towerShieldCap), "Earth's shield has a top")
				f.near.shield = 900.0
				Sim.towerShot(st, you, f.tgt)
				ok(f.near.shield == 900, "a bigger shield stays")
			"Light": ok(near(f.hurt.hp, 300 + f.dmg * C.towerMend), "Light's healing")
		if el != "": ok(CT.tower_shot(el).length() in range(20, 70), "%s: a line on what its shots do" % el)
	var arcs := 0
	for i in 400:
		battle(["h_fire"]) if i == 0 else null
		if i == 0: to_element(); Sim.chooseElement(st, 0, "Storm"); Sim.startRound(st); st.units = []; Sim.indexUnits(st); unit(1, 10, {"hp": 1e9}); unit(1, 14, {"hp": 1e9})
		var o: Sim.Unit = st.units[1]
		var was := o.hp
		Sim.towerShot(st, you, st.units[0])
		arcs += int(o.hp < was)
	ok(absf(arcs / 400.0 - float(C.towerArc)) < 0.08, "Storm arcs %d of 400 times" % arcs)
	# alone, with nobody to look after
	for el in ["Earth", "Light"]:
		battle(["h_fire"]); to_element(); Sim.chooseElement(st, 0, el); Sim.startRound(st)
		st.units = []; Sim.indexUnits(st)
		ok(Sim.towerShot(st, you, unit(1, 10)) > 0, "%s with no unit of yours near" % el)

# a battle recorded with a pick replays the same, and as an Echo its tower has the element
func _replay() -> void:
	GD.ensure()
	var setup := {"playerIds": ["h_fire", "d_fire", "o_frost"], "enemy": Sim.rollEnemy(9), "opts": {"player": {"gold": 15000}}}
	var rec := Echo.begin({"run_seed": 1, "node_id": 1}, setup)
	st = Sim.newBattle(setup.playerIds, setup.enemy, setup.opts)
	you = st.sides[0]
	to_element()
	while st.phase != "over" and st.round < 60:
		if st.round == 2: ok(Sim.chooseElement(st, 0, "Shadow"), "picked in round 2")
		for id in setup.playerIds:
			var at = spot(you, GD.DEF[id])
			if at != null: Sim.place(st, 0, id, at[0], at[1], at[2])
		Sim.startRound(st)
		while st.phase == "combat": Sim.tick(st, 0.05)
	rec = JSON.parse_string(JSON.stringify(Echo.finish(rec, st.winner == 0)))
	var c := Echo.check(rec)
	ok(c.ok, "it replays: " + str(c.why))
	ok(not rec.rounds[0].has("towerEl") and rec.rounds[1].towerEl == "Shadow", "each round's base says what the tower was")
	for a in rec.acts: if a[1] == "element": a[2] = "Light"
	ok(not Echo.check(rec).ok, "another element is another battle")
	for a in rec.acts: if a[1] == "element": a[2] = "Water"
	ok(not Echo.check(rec).ok, "and a made-up one is refused")
	var foe := Echo.foe_setup(rec, 3)
	st = Sim.newBattle(["h_fire"], foe.enemy, foe.opts)
	Sim.startRound(st)
	ok(st.sides[1].towerEl == "" and st.sides[1].towerLvl == 1, "the Echo's tower in round 1")
	while st.phase == "combat": Sim.tick(st, 0.05)
	Sim.startRound(st)
	ok(st.sides[1].towerEl == "Shadow" and st.sides[1].counts.get("Shadow", 0) >= 1, "and from round 2 on")

# co-op: every player upgrades the tower for themselves (Evan, 2026-12-28: "I dont want those tower bonuses shared between the players but they
# should be able to each get their own"). The levels' life goes to the one tower; damage, element and price are each player's own
func _coop() -> void:
	var C: Dictionary = GD.CFG
	battle(["h_fire"], {"coop": [{"ids": ["d_frost"], "enemy": Sim.rollEnemy(6)}]})
	var mate: Sim.SideState = st.sides[2]
	mate.gold = 1e6
	var life: float = you.towerMaxHp
	you.towerHp = 1000.0
	var shot := Sim.towerPower(st, mate)
	ok(shot == float(C.towerDmg) and Sim.towerPower(st, you) == shot, "both players' shots begin alike")
	to_element()
	ok(Sim.needsElement(you) and not Sim.needsElement(mate) and not Sim.chooseElement(st, 2, "Frost"), "your upgrade gives a teammate no pick")
	ok(Sim.towerPower(st, you) == shot + C.towerUpDmg and Sim.towerPower(st, mate) == shot, "and makes only your shots stronger")
	ok(you.towerMaxHp == life + C.towerUpHp and you.towerHp == 1000 + C.towerUpHp and mate.towerLvl == 0 and Sim.towerCost(mate) == C.towerUpCost, "the tower's life is everyone's, the price their own")
	ok(Sim.upgradeTower(st, 2) and mate.towerLvl == 1 and you.towerLvl == 1, "a teammate upgrades for themselves")
	ok(you.towerMaxHp == life + 2 * C.towerUpHp and you.towerHp == 1000 + 2 * C.towerUpHp and mate.towerMaxHp == mate.towerHp, "their level adds as much life, to the same tower, and to what it has left")
	var was := Coop.battle_hash(st)
	ok(Sim.chooseElement(st, 2, "Frost"), "the other player picks")
	ok(you.towerEl == "" and not you.counts.has("Frost") and mate.towerEl == "Frost" and mate.counts.get("Frost") == 1, "it counts for them alone")
	ok(Coop.battle_hash(st) != was, "the copies' check sees the pick")
	ok(Sim.chooseElement(st, 0, "Fire") and you.counts.get("Fire") == 1 and not mate.counts.has("Fire"), "and you pick your own")
	ok(st.sides[1].towerEl == "" and st.sides[3].towerEl == "", "not for the enemies")
	# in the fight each player's shots carry their own level and element
	Sim.startRound(st)
	st.units.clear()
	for s in st.sides: s.towerCd = 1e9
	var foe: Sim.Unit = Sim.summon(st, 1, "skeleton", 10.0)
	foe.hp = 1e6; foe.maxHp = 1e6; foe.spd = 0.0
	mate.towerLvl = 4; mate.towerDmgBonus += 30.0
	for p in [you, mate]:
		foe.hp = 1e6; foe.slowT = 0.0
		Sim.loose(st, null, 0, foe, "tower", p.idx, p.idx)
		ok(st.fx[-1].k == "tshot" and st.fx[-1].el == p.towerEl, "the shot drawn is of their own element")
		Sim.flyShots(st, 0.0, true)
		ok((foe.slowT > 0.0) == (p == mate), "only the Frost player's shot slows")
		var hit := 1e6 - foe.hp
		ok(absf(hit - Sim.towerPower(st, p) * Sim.matchup(p.towerEl, Sim.elementOf(foe)) * hit_k(foe)) < 0.5, "and hits as hard as their own levels make it: %.1f" % hit)
	ok(you.towerCount.counts()[0] > 0 and mate.towerCount.counts()[0] == 0, "the report has one tower for the team")
	# nobody's levels get dearer for a teammate's, and each stops at the top by themselves
	battle(["h_fire"], {"coop": [{"ids": ["d_frost"], "enemy": Sim.rollEnemy(6)}]})
	while Sim.towerCost(you) != null: Sim.upgradeTower(st, 0)
	st.sides[2].gold = 1e6
	ok(you.towerLvl == C.towerMax and Sim.towerCost(st.sides[2]) != null and Sim.upgradeTower(st, 2), "a teammate at the top leaves you all your levels")
	for a in [["Fire"], ["Light"]]: ok(Ctl.net_args_ok("chooseElement", a), "a pick over the network")
	for a in [[], ["Water"], [1], ["Fire", "Fire"], [null], ["Humans"]]: ok(not Ctl.net_args_ok("chooseElement", a), "refused over the network: %s" % [a])

# what a plain shot does to this unit for each point of its strength
func hit_k(u: Sim.Unit) -> float:
	var had := u.hp
	var got: float = Sim.dealDamage(st, null, u, 100.0, null, {}) / 100.0
	u.hp = had
	return got

# the controller: the pick opens with the first upgrade, can wait, and says what each count comes to
func _screen() -> void:
	var ctl := Ctl.new()
	ctl.start({"playerIds": ["h_fire", "d_fire", "e_earth"], "enemy": Sim.rollEnemy(5), "opts": {}})
	ctl.side().gold = 1e6
	ok(not ctl.picking_element() and not ctl.needs_element(), "nothing to pick before it")
	ctl.pick_card("h_fire"); ctl.cell_tap(3, 3)
	ctl.upgrade_tower()
	ok(ctl.side().towerLvl == 1 and ctl.picking_element() and ctl.has_selection() and ctl.hint_line() == "", "the first upgrade opens the pick")
	var x: Dictionary = ctl.element_choices()[0]
	ok(x.el == "Fire" and x.from == 1 and x.to == 2 and x.on and "Wildfire 2" in x.tip and "You bring 2." in x.tip, "Fire 1 to 2 switches Wildfire on")
	x = ctl.element_choices()[1]
	ok(x.from == 0 and x.to == 1 and not x.on, "Frost 0 to 1 doesn't")
	ctl.deselect()
	ok(not ctl.picking_element() and "element" in ctl.hint_line(), "Later: a reminder stays")
	ctl.upgrade_tower()
	ok(ctl.picking_element() and ctl.side().towerLvl == 1, "the Tower button opens it again and buys nothing")
	ctl.pick_card("d_fire")
	ok(not ctl.picking_element(), "a card puts it away")
	ctl.deselect(); ctl.upgrade_tower(); ctl.start_round()
	ok(ctl.st.phase == "combat" and not ctl.picking_element(), "a round can start without a pick")
	while ctl.st.phase == "combat": ctl.advance(1.0)
	ok(not ctl.picking_element() and "element" in ctl.hint_line(), "and the reminder is back after it")
	ctl.upgrade_tower()
	ok(ctl.choose_element("Fire") and ctl.side().towerEl == "Fire" and not ctl.picking_element() and ctl.hint_line() == "", "picked")
	var line: Dictionary = ctl.bonus_lines(ctl.side()).filter(func(l): return l.tag == "Fire")[0]
	ok(line.count == 2 and "Your tower counts as 1" in line.tip, "the bonus list counts it")
	ctl.upgrade_tower()
	ok(ctl.side().towerLvl == 2, "then the button upgrades again")
