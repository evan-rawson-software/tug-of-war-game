# Pictures of the painted cards (docs/cards.md), for looking them over (not a test): every faction and element side by side, a market with a deck
# of many factions, one with prices too high and a card sold, the Forge, the deck and a reward. --size WxH the window; --text xlarge the writing; --only sheet,shop takes a few.
#   xvfb-run -a -s "-screen 0 1920x1080x24" godot --path . --rendering-driver opengl3 --windowed --resolution 1920x1080 \
#     -s godot/ui/tools/paint_shots.gd -- --instant --out /some/dir
extends "res://godot/ui/tools/shot_tool.gd"

const Run := preload("res://godot/run/run.gd")
const GD := preload("res://godot/sim/game_data.gd")
const ROLLS := [[25, 25], [13, 18], [-20, -18], [-3, 3], [23, 18], [-10, -8], [8, 10]]   # one of each rank
const DECK := ["h_storm", "d_frost", "e_shadow", "u_fire", "o_earth", "a_light", "b_fire", "de_storm", "t_light"]
const SHEET := ["h_fire", "d_frost", "e_earth", "o_light", "u_storm", "de_shadow", "b_fire+Aether", "a_frost", "dr_storm", "t_earth",
	"n_morthen", "n_kaelith", "q_stag", "q_egg", "q_lantern", "q_parley", "q_beggar", "q_whirlpool", "h_shadow", "d_light"]

func market(crowns: float, name: String) -> void:
	var run: Dictionary = main.run
	run.phase = "shop"; run.crowns = crowns; run.shop = Run.makeShop(run)
	var n := 0
	for it in run.shop.items:
		if it.kind != "building": continue
		it.id = ["t_storm", "dr_shadow", "a_light"][n % 3]; it.roll = ROLLS[(n + 4) % 7]; n += 1
	if crowns < 50: run.shop.items[1].sold = true
	main.go(); await settle(0.9); await shot(name)
	run.shop = null; run.phase = "map"

func take() -> void:
	least = 15; rest = 0.5
	await open("user://paint_shots%d" % OS.get_process_id())
	main.run = Run.newRun(424242)
	var run: Dictionary = main.run
	run.shop = null; run.phase = "map"
	for i in DECK.size(): Run.addToPool(run, DECK[i], ROLLS[i % 7])
	if want("sheet"): await sheet()
	if want("shop"): await market(200.0, "shop")
	if want("poor"): await market(25.0, "poor")
	if want("forge"):
		run.phase = "upgrade"; main.go(); await settle(0.9); await shot("forge"); run.phase = "map"
	if want("deck"):
		main.go(); await settle(0.3); main.show_pool(); await settle(0.8); await shot("deck"); main.overlays_close_all()
	if want("reward"):
		run.at = run.map.floors[0][0].id; run.phase = "reward"; run.slots = 1
		run.offer = {"kind": "win", "buildings": ["h_fire", "d_earth", "o_storm", "e_frost", "b_shadow"], "rolls": [[25, 25], [0, 5, 0, "thorns"], [-10, -5], [20, 10], [-20, -25]], "canSkip": true, "skipValue": 15, "gained": {"crowns": 25, "relic": null}}
		main.go(); await settle(0.9); await shot("reward")

func sheet() -> void:
	main.root.visible = false
	var layer := CanvasLayer.new(); layer.layer = 100; root.add_child(layer)
	var host := ColorRect.new(); host.color = Color("#2c2a33"); host.theme = main.root.theme; host.size = root.get_visible_rect().size; layer.add_child(host)
	for i in SHEET.size():
		var p: PackedStringArray = SHEET[i].split("+")
		var d: Dictionary = GD.DEF[p[0]].duplicate()
		if p.size() > 1: d.element = p[1]
		if not d.get("unique", false): d.roll = ROLLS[i % 7]
		var t: Control = load("res://godot/ui/core/tile.gd").new().setup({"def": d, "width": 166, "foot": "40 crowns", "brings": {d.faction: [1, 2], d.element: [2, 3]}})
		host.add_child(t)
		t.position = Vector2(28 + i % 10 * 186, 28 + i / 10 * 278)
		t.size = t.custom_minimum_size
	await settle(); await shot("sheet")
	layer.queue_free(); main.root.visible = true
