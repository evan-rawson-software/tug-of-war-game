# Pictures of the partners' counts in co-op (team_counts.gd): the starting shop, a market, a reward, an elite's relics and the deck
# window for teams of two to four, drawn from a team made up here. Not a test; needs a display:
#   xvfb-run -a -s "-screen 0 1920x1080x24" godot --path . --rendering-driver opengl3 --windowed --resolution 1920x1080 \
#     -s godot/ui/tools/team_shots.gd -- --instant --out /some/dir [--n 2] [--only shop] [--text xlarge] [--much]
# --much: decks of twelve, as many different factions and elements as they hold
extends "res://godot/ui/tools/shot_tool.gd"

const Run := preload("res://godot/run/run.gd")
const Coop := preload("res://godot/run/coop.gd")

const DECKS := [["h_fire", "o_earth", "h_storm", "d_fire"], ["e_storm", "e_light", "d_fire", "h_fire", "o_fire"], ["u_shadow", "de_shadow", "u_frost"], ["d_frost", "e_storm", "o_frost", "e_frost", "u_frost", "d_fire"]]

# a team in the middle of a run, each with a deck
static func team(n: int, much := false) -> Dictionary:
	var c := Coop.newCoop(77, ["Evan", "Sam", "Robin the Unusually Long Name", "Kit"].slice(0, n), ["magra", "ilvane", "odrane", "hadrum"].slice(0, n))
	var all := ["h_fire", "o_earth", "u_shadow", "de_light", "e_storm", "d_frost", "b_fire", "a_earth", "dr_shadow", "t_light", "h_storm", "o_frost"].filter(func(id): return Run.GD.DEF.has(id))
	for k in n:
		for id in (all if much else DECKS[k]): Run.addToPool(c.runs[k], id)
		c.runs[k].crowns = 140.0
	return c

func shot(name: String) -> void:
	if not want(name): return
	await settle()
	await super("%d_%s_%dp" % [root.get_texture().get_width(), name, main.run.coop.n])

func take() -> void:
	out = "user://team_shots"; by_part = true; least = 20; rest = 1.0
	if "--text" in args: tail = "_" + opt("--text")
	await open("user://team_shots")
	await process_frame
	for n in ([2, 3, 4] if opt("--n") == "" else [int(opt("--n"))]):
		main.coop_open()
		var c := team(n, "--much" in args)
		for r in c.runs: r.phase = "map"
		c.at = c.map.floors[0][0].id; Coop.link(c)
		var me: Dictionary = c.runs[0]
		me.shop = Run.makeShop(me); me.phase = "shop"
		await see(c); await shot("shop")
		main.show_pool(); await shot("deck"); main.overlays_close_all()
		await mates(c)
		for kind in ["battle", "elite"]:
			me.offer = Run.makeOffer(me, kind); me.offer.gained = {"crowns": 55, "relic": null}
			me.offer.relics = ["r_humans", "r_lattice", "r_lone"] if kind == "elite" else null
			me.phase = "reward"
			await see(c); await shot("offer" if kind == "battle" else "relics")
		main.coop_leave()
		await process_frame

# a teammate's deck and relics (team_deck.gd): on the map, with a building and with a relic of theirs chosen, and in a battle
const RELICS := [["r_lone"], ["r_elves", "r_gem", "r_nest"], ["r_skyhook", "r_undead", "r_lone", "r_lattice", "r_acorn", "r_egg", "r_scales"], []]
func mates(c: Dictionary) -> void:
	if not (range(c.n).any(func(p): return want("mate%d" % p)) or want("map") or want("fight")): return
	for k in c.n: c.runs[k].relics = RELICS[k].filter(func(id): return Run.RELIC(id) != null)
	if "--much" in args: c.runs[1].relics = Run.GD.RUN.RELICS.map(func(r): return r.id).slice(0, 30); c.runs[1].boons = {"vigor": 3, "haste": 12}; c.runs[1].slots = 4
	var was: String = c.runs[0].phase
	c.runs[0].phase = "map"; c.phase = "vote"
	await see(c); await shot("map")
	for p in range(1, c.n):
		main.show_team(p); await shot("mate%d" % p)
		if p == 1:
			main.deck_window()._choose("r_elves"); await shot("mate1_relic")
		main.overlays_close_all()
	if want("fight"): await battle(c)
	c.runs[0].phase = was; c.phase = "prep"

# the battle of this team, without a room: everyone else stands still
static func fight(main: Node, c: Dictionary) -> void:
	var ids := ["o_fire", "u_earth", "de_shadow", "e_light", "o_frost", "h_storm"]
	var set_: Dictionary = main.BattleCtl.sample_setup(7).duplicate(true)
	set_.opts["coop"] = range(c.n - 1).map(func(i): return {"ids": ids.slice(i, i + 4), "enemy": Run.Sim.rollEnemy(31 + i), "player": {"rules": {"commander": c.runs[i + 1].commander}}, "foe": {}})
	main._open_battle()
	main.battle_node.ctl.me = 0
	main.battle_node.ctl.coop_names = c.names
	main.battle_node.ctl.net = load("res://godot/battle_ui/tests/partners_test.gd").Net.new(c.n)
	main.battle_node.start(set_, {"record": {}})

func battle(c: Dictionary) -> void:
	await see(c)
	fight(main, c)
	await settle(2.5)
	main.battle_node.hud.hide_banner()
	main.battle_node.ctl.net.ready[1] = true; main.battle_node.ctl.changed.emit()   # the tick on the first one's face
	await shot("fight_build")
	main.battle_node.hud.partners.find_child("Deck1", true, false).get_parent().get_child(0).mouse_entered.emit()
	await shot("fight_tip")
	main.battle_node.hud.deck_pressed.emit(1); await shot("fight_deck"); main.overlays_close_all()
	main.run.phase = "loadout"   # as in a battle: nothing is for sale
	main.show_pool(); main.deck_window()._choose(main.run.relics[0]); await shot("fight_mine"); main.overlays_close_all()   # your own, from the battle's menu
	main.battle_node.ctl.apply_round(range(c.n).map(func(_p): return false)); await settle(2.0)
	main.battle_node.hud.hide_banner()
	await shot("fight_round")
	main._shut_battle()

func see(c: Dictionary) -> void:
	main._coop_view(Coop.view(c, 0))
	await process_frame
