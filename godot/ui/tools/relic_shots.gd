# Pictures of every place that shows relics, beside the buildings' cards (not a test). Needs a display, like shots.gd:
#   xvfb-run -a -s "-screen 0 1920x1080x24" godot --path . --rendering-driver opengl3 --windowed --resolution 1920x1080 \
#     -s godot/ui/tools/relic_shots.gd -- --instant --out /some/dir [--deck] [--text xlarge] [--only offer,market,sheet]
# The words of --only: offer, buildings, market, wares, row, end, history, carries, sheet.
# wares: a market with a boon, Land, Bigger deck and New element, each chosen in turn, and one that is sold.
# sheet is every relic's card, and a building's, on one picture.
extends "res://godot/ui/tools/shot_tool.gd"

const Run := preload("res://godot/run/run.gd")
const GD := preload("res://godot/sim/game_data.gd")
const Kit := preload("res://godot/ui/core/kit.gd")
const Icons := preload("res://godot/ui/core/icons.gd")
const TagCounts := preload("res://godot/ui/core/tag_counts.gd")

func relics(ids: Array) -> void:
	main.run.offer = Run.makeOffer(main.run, "elite")
	main.run.offer.gained = {"crowns": 55, "relic": null}
	main.run.offer.relics = ids
	main.run.phase = "reward"
	main.go(); await settle()

func market(ids: Array, full: bool) -> void:
	main.run.offer = null
	main.run.crowns = 200.0
	main.run.shop = Run.makeShop(main.run)
	var items: Array = main.run.shop.items.filter(func(x): return not x.kind in ["relic", "retune"])
	for id in ids: items.append({"kind": "relic", "id": id, "price": 80.0, "sold": false})
	if full:
		items.append({"kind": "retune", "id": "retune", "price": 50.0, "sold": false})
		items[items.size() - 2].sold = true
	else: items[-1].cheap = true
	main.run.shop.items = items
	main.run.phase = "shop"
	main.go(); await settle()

func relic_card(id: String) -> Dictionary:
	return {"name": Run.RELIC(id).name, "icon": Icons.relic(id, 192), "relic": id, "brings": TagCounts.relic_brings(main.run, id), "whose": Run.RELIC(id).has("rule")}

func take() -> void:
	by_part = true; least = 20; rest = 0.5
	if "--deck" in args: tail = ".deck"
	await open("user://relic_shots", true)
	main.run = Run.newRun(424242)
	main.chronicle.start_run(main.run)
	for id in ["h_fire", "h_storm", "o_earth", "u_shadow", "de_light", "d_frost"]: Run.addToPool(main.run, id)
	if want("offer"):
		await relics(["r_humans", "r_storm", "r_lone"]); await shot("offer")
		main.screen.shelf.select(1, false); await settle(); await shot("offer2")
		await relics(["r_vulture", "r_scales", "r_undead"]); await shot("offer3")
	if want("buildings"):
		main.run.offer = Run.makeOffer(main.run, "elite"); main.run.offer.relics = null
		main.run.offer.gained = {"crowns": 55, "relic": null}
		main.run.phase = "reward"; main.go(); await settle(); await shot("buildings")
	if want("market"):
		await market(["r_fire", "r_bell"], false)
		for i in main.screen._shelf.items.size(): if main.screen._shelf.items[i].get("name") == "Ember Heart": main.screen._shelf.select(i, false)
		await settle(); await shot("market")
		await market(["r_twin", "r_automata"], true); await shot("market_full")
	if want("wares"):
		main.run.offer = null; main.run.crowns = 200.0; main.run.shop = Run.makeShop(main.run)
		var items: Array = main.run.shop.items.filter(func(x): return x.kind in ["building", "land", "slot"])
		for x in [["retune", "retune"], ["boon", "chest"], ["relic", "r_fire"]]: items.append({"kind": x[0], "id": x[1], "price": 50.0, "sold": false})
		main.run.boons = {"chest": 2}; main.run.shop.items = items; main.run.phase = "shop"; main.go(); await settle()
		for called in ["Land", "Bigger deck", "New element", "%s" % Run.BOON("chest").name]:
			main.screen._shelf.select(main.screen._shelf.items.find_custom(func(x): return x.get("name") == called), false)
			await settle(0.2); await shot("wares_" + called.to_snake_case().replace(" ", "_"))
		for x in items: x.sold = x.kind in ["land", "slot"]
		main.go(); await settle(); await shot("wares_sold")
	main.run.relics = ["r_lattice", "r_humans", "r_lone", "r_skyhook", "r_storm", "r_egg", "r_undead"]
	if want("row"):
		main.run.phase = "map"; main.go(); await settle()
		main.hud._row.get_child(1).grab_focus(); await wait(0.3)
		await shot("row")
	if want("end"):
		main.run.result = "won"; main.run.phase = "over"; main.go(); await settle(); await shot("end")
	if want("history"):
		main.show_screen("history", {}, true); await settle(); await shot("history")
	if want("carries"):
		main.run.result = null; main.run.phase = "map"; main.go(); await settle()
		for row in main.run.map.floors:
			for n in row:
				if n.type == "elite":
					n.enemy.relic = "r_orcs"
					main.screen._scout(n.id); await settle(); await shot("carries"); break
			if main.screen.get("_sheet") != null: break
	if want("sheet"):
		main.stage.visible = false
		for w in [240, 178, 138]:
			for c in main.overlays.get_children(): c.queue_free()
			var back := ColorRect.new(); back.color = Color("#6d7a4a"); main.overlays.add_child(Kit.full(back))
			var g := HFlowContainer.new()
			g.add_theme_constant_override("h_separation", 20); g.add_theme_constant_override("v_separation", 30)
			back.add_child(Kit.full(g)); g.offset_left = 30; g.offset_top = 30; g.offset_right = -20
			var ids: Array = GD.RUN.RELICS.map(func(r): return r.id)
			if w == 240: ids = ["r_lone", "r_fire", "r_humans", "r_frost", "r_undead", "r_nest", "r_satchel", "r_automata", "r_light", "r_keystone", "r_dragonkin", "r_shadow", "r_earth", "r_egg", "r_tidefolk", "r_orcs", "r_elves", "r_scales"]
			for i in ids.size():
				var o := relic_card(ids[i]).duplicate(); o.width = w; o.height = 300 if w == 240 else maxf(200, w * 1.52)
				if w != 240: o.foot = "80 crowns"
				g.add_child(load("res://godot/ui/core/tile.gd").new().setup(o))
			for id in ["h_fire", "u_shadow"]:
				var d: Dictionary = Run.offerDef(id, [0.1, 0.1])
				g.add_child(load("res://godot/ui/core/tile.gd").new().setup({"def": d, "width": w, "height": 300 if w == 240 else maxf(200, w * 1.52)}))
			await settle(); await shot("sheet%d" % w)
