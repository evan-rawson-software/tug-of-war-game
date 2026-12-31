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
		for kind in ["battle", "elite"]:
			me.offer = Run.makeOffer(me, kind); me.offer.gained = {"crowns": 55, "relic": null}
			me.offer.relics = ["r_humans", "r_lattice", "r_lone"] if kind == "elite" else null
			me.phase = "reward"
			await see(c); await shot("offer" if kind == "battle" else "relics")
		main.coop_leave()
		await process_frame

func see(c: Dictionary) -> void:
	main._coop_view(Coop.view(c, 0))
	await process_frame
