# Pictures of where the faction and element bonuses are told and where they aren't: building sheets in the starting shop, a reward, a market and
# the deck, the Bonuses window (bonus_window.gd) and its tooltip, and the same in a battle. Not a test; needs a display:
#   xvfb-run -a -s "-screen 0 1920x1080x24" godot --path . --rendering-driver opengl3 --windowed --resolution 1920x1080 \
#     -s godot/ui/tools/bonus_shots.gd -- --instant --out /some/dir [--only shop,window] [--deck] [--text xlarge]
extends "res://godot/ui/tools/shot_tool.gd"

const Run := preload("res://godot/run/run.gd")
const DECK := ["t_fire", "t_earth", "t_storm", "u_fire", "u_frost", "o_storm", "h_light"]

var run: Dictionary

func own(ids: Array) -> void:
	run.pool.clear()
	for i in ids.size(): Run.addToPool(run, ids[i], [5 - i * 3, 12 - i * 4])

func first(items: Array, id: String) -> void:
	var k: int = items.find_custom(func(i): return i.kind == "building")
	items[k].merge({"id": id, "price": Run.priceOf(id), "roll": [14, 10]}, true)

func see(name: String) -> void:
	if not want(name): return
	main.go(); await settle()
	await shot(name)

func take() -> void:
	out = "/tmp/shots"; by_part = true; least = 20; rest = 0.9
	if "--text" in args: tail = "_" + opt("--text")
	await open("user://bonus_shots", true)
	await wait(0.5)
	run = Run.newRun(424242, 0, "oren"); main.run = run
	own(["t_fire"]); first(run.shop.items, "t_light"); run.crowns = 200.0
	await see("1-start-shop")
	if want("1-tooltip"):
		main.go(); await settle()
		var c: Control = main.screen.find_child("Inspector", true, false).find_child("BringsTidefolk", true, false)
		var e := InputEventMouseMotion.new(); e.position = root.get_final_transform() * c.get_global_rect().get_center(); e.global_position = e.position
		Input.warp_mouse(e.position); Input.parse_input_event(e); await wait(1.5)
		await shot("1-tooltip")
	own(DECK)
	run.relics = ["r_humans", "r_lattice", "r_lone"]
	run.at = run.map.floors[2][0].id; run.phase = "reward"; run.shop = null
	run.offer = {"kind": "win", "buildings": ["t_light", "u_shadow", "q_whirlpool", "d_storm", "b_earth"], "rolls": [[10, 15], [-20, 5], null, [0, 0], [40, 40]], "canSkip": true, "skipValue": 15, "gained": {"crowns": 40, "relic": null}}
	await see("2-reward")
	if want("3-unique"):
		main.go(); await settle(); main.screen.shelf.select(2, false); await settle(); await shot("3-unique")
	run.offer = null; run.phase = "shop"; run.shop = Run.makeShop(run); first(run.shop.items, "t_light")
	await see("4-market")
	if want("5-deck"):
		main.go(); await settle(); main.show_pool(); await settle(); await shot("5-deck"); main.overlays_close_all()
	if not main.has_method("show_bonuses"): return
	run.phase = "map"; run.shop = null
	await see("6-map")
	if want("7-window") or want("8-window"):
		main.go(); await settle()
		main.show_bonuses(); await settle(); await shot("7-window")
		var w: Control = main.top_overlay()
		for tag in ["Undead", "Demons", "Storm", "Aether"]:
			w.show_tag(tag); await settle(0.2); await shot("8-window-" + tag.to_lower())
		w.close(); await wait(0.3)
	if want("9-battle-menu") or want("9-battle-window"):
		own(DECK + ["q_whirlpool"]); run.shop = null; run.phase = "loadout"
		run.at = run.map.floors.slice(2, 5).map(func(row): return row[0]).filter(Run.isFight)[0].id
		main.go(); await settle(3.0)
		var ctl = main.battle_node.ctl
		main.battle_node.hud.hide_banner()
		ctl.side().gold = 9000.0
		for d in ctl.side().loadout.duplicate():
			ctl.pick_card(d.id)
			var cells: Array = ctl.ok_cells().keys()
			if cells.size(): ctl.cell_tap(cells[0].x, cells[0].y)
		ctl.deselect()
		main.open_pause(); await settle(); await shot("9-battle-menu"); main.top_overlay().close(); await wait(0.3)
		main.show_bonuses(); await settle(); await shot("9-battle-window")
