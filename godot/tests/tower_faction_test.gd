# The tower's faction, picked at level 3 (Sim.chooseFaction): when it can be picked, which ones it can take, what it counts for, and that
# saves of a base, Echoes and co-op keep it. The element, picked the same way, is in tower_element_test.gd.
extends "res://godot/tests/test.gd"

const Echo := preload("res://godot/steam/echo_store.gd")
const Ctl := preload("res://godot/battle_ui/battle_controller.gd")
const Coop := preload("res://godot/net/coop_session.gd")
const Bot := preload("res://godot/bots/smart_bot.gd")

var st: Dictionary
var you: Sim.SideState

func run() -> bool:
	_the_pick()
	_the_count()
	_replay()
	_coop()
	_the_bot()
	_screen()
	return true

func battle(ids := ["h_fire", "d_frost"], opts := {}) -> void:
	st = Sim.newBattle(ids, Sim.rollEnemy(5), opts)
	you = st.sides[0]
	you.gold = 1e6

func to_level(n: int) -> void:
	while you.towerLvl < n: Sim.upgradeTower(st, 0)

func build(id: String) -> Sim.Building:
	var at = spot(you, GD.DEF[id])
	return Sim.place(st, 0, id, at[0], at[1], at[2])

func _the_pick() -> void:
	var at := int(GD.CFG.towerFactionAt)
	ok(at == 3, "at level 3 (Evan, 2026-12-24)")
	battle()
	to_level(at - 1)
	ok(not Sim.needsFaction(you) and not Sim.chooseFaction(st, 0, "Humans") and you.towerFa == "", "no faction at level 2")
	to_level(at)
	ok(Sim.needsFaction(you) and Sim.towerFactions(you) == ["Humans", "Dwarves"], "level 3 wants one, of those you brought")
	for no in ["Orcs", "Fire", "", null]: ok(not Sim.chooseFaction(st, 0, no), "can't be picked: %s" % no)
	var gold := you.gold
	ok(Sim.startRound(st) and not Sim.chooseFaction(st, 0, "Humans"), "a round can start without one, and none is picked in combat")
	while st.phase == "combat": Sim.tick(st, 0.05)
	you.gold = gold
	ok(Sim.chooseFaction(st, 0, "Dwarves") and you.towerFa == "Dwarves" and you.gold == gold, "picked the round after, for free")
	ok(not Sim.needsFaction(you) and not Sim.chooseFaction(st, 0, "Humans") and you.towerFa == "Dwarves", "picked for good")
	ok(Sim.needsElement(you) and Sim.chooseElement(st, 0, "Fire") and you.towerFa == "Dwarves", "the element is a pick of its own")
	ok(st.sides[1].towerFa == "", "the enemy's tower has none")
	battle()
	ok(you.towerFa == "", "the next battle starts without one")

func _the_count() -> void:
	battle(["u_frost", "u_fire", "u_storm", "h_fire"])
	for id in ["u_frost", "u_fire", "u_storm"]: build(id)
	to_level(3)
	ok(you.counts.Undead == 3 and you.lv("Undead") == 2, "three Undead buildings")
	Sim.chooseFaction(st, 0, "Undead")
	ok(you.counts.Undead == 4 and you.lv("Undead") == 4, "with the tower that makes four, and the bonus of 4")
	Sim.chooseElement(st, 0, "Fire")
	ok(you.counts.Undead == 4 and you.counts.Fire == 2, "beside its element")
	var b := build("h_fire")
	ok(you.counts.Undead == 4 and you.counts.Humans == 1 and you.counts.Fire == 3, "still counted after placing")
	Sim.sell(st, 0, b.uid)
	ok(you.counts.Undead == 4 and not you.counts.has("Humans"), "and after selling")
	battle(["u_frost"], {"twists": ["banners"]})
	to_level(3)
	var ctl := Ctl.new(); ctl.st = st
	var x: Dictionary = ctl.faction_choices()[0]
	Sim.chooseFaction(st, 0, "Undead")
	ok(you.counts.Undead == 1 + int(st.twists.banners.n) and x.to == you.counts.Undead, "Gathered Banners: Undead %s, the screen said %s" % [you.counts.Undead, x.to])

# a battle recorded with a pick replays the same, and as an Echo its tower has the faction
func _replay() -> void:
	GD.ensure()
	var setup := {"playerIds": ["h_fire", "d_fire", "o_frost"], "enemy": Sim.rollEnemy(9), "opts": {"player": {"gold": 15000}}}
	var rec := Echo.begin({"run_seed": 1, "node_id": 1}, setup)
	st = Sim.newBattle(setup.playerIds, setup.enemy, setup.opts)
	you = st.sides[0]
	to_level(3)
	while st.phase != "over" and st.round < 60:
		if st.round == 2: ok(Sim.chooseFaction(st, 0, "Orcs"), "picked in round 2")
		for id in setup.playerIds:
			var at = spot(you, GD.DEF[id])
			if at != null: Sim.place(st, 0, id, at[0], at[1], at[2])
		Sim.startRound(st)
		while st.phase == "combat": Sim.tick(st, 0.05)
	rec = JSON.parse_string(JSON.stringify(Echo.finish(rec, st.winner == 0)))
	var c := Echo.check(rec)
	ok(c.ok, "it replays: " + str(c.why))
	ok(not rec.rounds[0].has("towerFa") and rec.rounds[1].towerFa == "Orcs", "each round's base says what the tower was")
	for no in ["Undead", "Elfs"]:
		for a in rec.acts: if a[1] == "faction": a[2] = no
		ok(not Echo.check(rec).ok, "one it can't take is refused: " + no)
	var foe := Echo.foe_setup(rec, 3)
	st = Sim.newBattle(["h_fire"], foe.enemy, foe.opts)
	Sim.startRound(st)
	ok(st.sides[1].towerFa == "" and st.sides[1].towerLvl == 3, "the Echo's tower in round 1")
	while st.phase == "combat": Sim.tick(st, 0.05)
	Sim.startRound(st)
	ok(st.sides[1].towerFa == "Orcs" and st.sides[1].counts.get("Orcs", 0) >= 1, "and from round 2 on")

# co-op: every player has levels and a pick of their own, for their own bonuses (Evan, 2026-12-29)
func _coop() -> void:
	battle(["h_fire"], {"coop": [{"ids": ["d_frost"], "enemy": Sim.rollEnemy(6)}]})
	var mate: Sim.SideState = st.sides[2]
	mate.gold = 1e6
	to_level(3)
	ok(mate.towerLvl == 0 and not Sim.needsFaction(mate) and not Sim.chooseFaction(st, 2, "Dwarves"), "your three levels give a teammate no pick")
	while mate.towerLvl < 3: Sim.upgradeTower(st, 2)
	ok(Sim.towerFactions(you) == ["Humans"] and Sim.towerFactions(mate) == ["Dwarves"], "each of their own buildings' factions")
	ok(not Sim.chooseFaction(st, 2, "Humans"), "not one that only a teammate has")
	var was := Coop.battle_hash(st)
	ok(Sim.chooseFaction(st, 2, "Dwarves"), "the other player picks")
	ok(you.towerFa == "" and not you.counts.has("Dwarves") and mate.towerFa == "Dwarves" and mate.counts.get("Dwarves") == 1, "it counts for them alone")
	ok(Coop.battle_hash(st) != was, "the copies' check sees the pick")
	ok(Sim.chooseFaction(st, 0, "Humans") and you.counts.get("Humans") == 1 and not mate.counts.has("Humans"), "and you pick your own")
	ok(st.sides[1].towerFa == "" and st.sides[3].towerFa == "", "not for the enemies")
	ok(Ctl.net_args_ok("chooseFaction", ["Undead"]), "a pick over the network")
	for a in [[], ["Fire"], [1], ["Undead", "Undead"], [null]]: ok(not Ctl.net_args_ok("chooseFaction", a), "refused over the network: %s" % [a])

# the test player picks the faction its bonuses gain most from, and with tower_fit saves its gold until that is worth it
func _the_bot() -> void:
	battle(["u_frost", "u_fire", "u_storm", "h_fire"])
	for id in ["u_frost", "u_fire", "u_storm", "h_fire"]: build(id)
	ok(EnemyAi.towerFaction(you) == ["Undead", 4], "the test player goes for 4 Undead, not 2 Humans")
	var bot := Bot.new({"tower": 3, "tower_per": 3, "tower_fit": 6})
	bot.tower(st)
	ok(you.towerLvl == 1 and you.towerFa == "", "with tower_fit 6 it stops at the first level")
	bot = Bot.new({"tower": 3, "tower_per": 3, "tower_fit": 4})
	bot.tower(st)
	ok(you.towerLvl == 3 and you.towerFa == "Undead", "with 4 it goes on and picks")

# the controller: the pick opens at level 3, can wait, and says what each count comes to
func _screen() -> void:
	var ctl := Ctl.new()
	ctl.start({"playerIds": ["h_fire", "d_fire", "h_frost"], "enemy": Sim.rollEnemy(5), "opts": {}})
	ctl.side().gold = 1e6
	ctl.pick_card("h_fire"); ctl.cell_tap(3, 3)
	ctl.upgrade_tower(); ctl.choose_element("Fire"); ctl.upgrade_tower()
	ok(not ctl.picking_faction() and not ctl.needs_faction(), "nothing to pick before it")
	ctl.upgrade_tower()
	ok(ctl.side().towerLvl == 3 and ctl.picking_faction() and not ctl.picking_element() and ctl.has_selection() and ctl.hint_line() == "", "level 3 opens the pick")
	var x: Array = ctl.faction_choices()
	ok(x.map(func(c): return c.fa) == ["Humans", "Dwarves"], "Humans and Dwarves")
	ok(x[0].from == 1 and x[0].to == 2 and x[0].on and "Discipline" in x[0].text and "2 in your deck." in x[0].tip, "Humans 1 to 2 switches Discipline on: %s" % x[0].text)
	ok(x[1].from == 0 and x[1].to == 1 and not x[1].on and "At 2" in x[1].text, "Dwarves 0 to 1 doesn't: %s" % x[1].text)
	ctl.deselect()
	ok(not ctl.picking_faction() and "faction" in ctl.hint_line(), "Later: a reminder stays")
	ctl.upgrade_tower()
	ok(ctl.picking_faction() and ctl.side().towerLvl == 3, "the Tower button opens it again and buys nothing")
	ctl.pick_card("d_fire")
	ok(not ctl.picking_faction(), "a card puts it away")
	ctl.deselect(); ctl.upgrade_tower()
	ok(ctl.choose_faction("Humans") and ctl.side().towerFa == "Humans" and not ctl.picking_faction() and ctl.hint_line() == "", "picked")
	var line: Dictionary = ctl.bonus_lines(ctl.side()).filter(func(l): return l.tag == "Humans")[0]
	ok(line.count == 2 and "Your tower counts as 1" in line.tip, "the bonus list counts it")
	ctl.upgrade_tower()
	ok(ctl.side().towerLvl == 4, "then the button upgrades again")
	# a tower that reached level 3 with neither: the element first, then the faction
	ctl.side().towerEl = ""; ctl.side().towerFa = ""
	ctl.upgrade_tower()
	ok(ctl.picking_element() and ctl.choose_element("Frost") and ctl.picking_faction(), "the element, then the faction")
