# Pictures of the partners' counts in co-op (team_counts.gd): the starting shop, a market, a reward, an elite's relics and the deck
# window for teams of two to four, drawn from a team made up here. Not a test; needs a display:
#   xvfb-run -a -s "-screen 0 1920x1080x24" godot --path . --rendering-driver opengl3 --windowed --resolution 1920x1080 \
#     -s godot/ui/tools/team_shots.gd -- --instant --out /some/dir [--n 2] [--only shop] [--text xlarge] [--much]
# --much: decks of eight, as many different factions and elements as they hold
extends SceneTree

const Run := preload("res://godot/run/run.gd")
const Coop := preload("res://godot/run/coop.gd")

var main: Node
var out := "user://team_shots"

func _init() -> void:
	_go.call_deferred()

func arg(name: String, dflt: String) -> String:
	var a := OS.get_cmdline_user_args()
	return a[a.find(name) + 1] if name in a else dflt

func shot(name: String) -> void:
	if arg("--only", "") != "" and not name.contains(arg("--only", "")): return
	for i in 200:
		await process_frame
		if main.pictures.pending() == 0 and i > 20: break
	await create_timer(1.0).timeout
	await RenderingServer.frame_post_draw
	var img := root.get_texture().get_image()
	var path := out.path_join("%s_%s_%dp%s.png" % [img.get_width(), name, main.run.coop.n, "_" + arg("--text", "") if arg("--text", "") != "" else ""])
	img.save_png(path)
	print("shot ", path)

const DECKS := [["h_fire", "o_earth", "h_storm", "d_fire"], ["e_storm", "e_light", "d_fire", "h_fire", "o_fire"], ["u_shadow", "de_shadow", "u_frost"], ["d_frost", "e_storm", "o_frost", "e_frost", "u_frost", "d_fire"]]

# a team in the middle of a run, each with a deck
static func team(n: int, much := false) -> Dictionary:
	var c := Coop.newCoop(77, ["Evan", "Sam", "Robin the Unusually Long Name", "Kit"].slice(0, n), ["magra", "ilvane", "odrane", "hadrum"].slice(0, n))
	var all := ["h_fire", "o_earth", "u_shadow", "de_light", "e_storm", "d_frost", "b_fire", "a_earth"].filter(func(id): return Run.GD.DEF.has(id))
	for k in n:
		for id in (all if much else DECKS[k]): Run.addToPool(c.runs[k], id)
		c.runs[k].crowns = 140.0
	return c

func _go() -> void:
	out = arg("--out", out)
	DirAccess.make_dir_recursive_absolute(out)
	var steam: Node = root.get_node("SteamService")
	steam.save_dir = "user://team_shots/save"; steam.local_dir = "user://team_shots/steam"
	var gs: Node = root.get_node("GameSettings")
	gs.guide.done = true
	if arg("--text", "") != "": gs.access.text = arg("--text", "")
	main = load("res://godot/ui/main.tscn").instantiate()
	main.chronicle.path = "user://team_shots/chronicle.json"
	root.add_child(main)
	await process_frame
	for n in ([2, 3, 4] if arg("--n", "") == "" else [int(arg("--n", "2"))]):
		main.coop_open()
		var c := team(n, "--much" in OS.get_cmdline_user_args())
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
	quit()

func see(c: Dictionary) -> void:
	main._coop_view(Coop.view(c, 0))
	await process_frame
