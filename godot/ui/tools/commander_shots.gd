# Screenshots of the commanders: choosing one, and where they show in a run (not a test). Needs a display:
#   xvfb-run -a -s "-screen 0 1920x1080x24" godot --path . --rendering-driver opengl3 --windowed --resolution 1920x1080 \
#     -s godot/ui/tools/commander_shots.gd -- --instant --out /some/dir [--only name] [--size 1280x800] [--text 1.3]
extends "res://godot/ui/tools/shot_tool.gd"

const Run := preload("res://godot/run/run.gd")

const CUI := preload("res://godot/ui/core/commander_ui.gd")

func shot(name: String) -> void:
	await settle()
	await super(name)

func take() -> void:
	least = 15; rest = 0.8
	if "--plain" in args: load("res://godot/ui/stage/stage.gd").menu_battle = false   # without the battle behind it, which is slow to draw here
	await open("user://commander_shots", true)
	await wait(0.4)
	var P = main.progress
	if want("first"):
		main.start_new(true); await shot("choice_first")
	for id in P.by: P.by[id] = {"open": {"magra": 3, "odrane": 1, "hadrum": 5}.get(id, 0), "last": {"magra": 2, "odrane": 1, "hadrum": 4}.get(id, 0)}
	for c in Run.COMMANDERS():
		if want("choice") or want(c.id):
			P.leader = c.id
			main.show_screen("commander", {}, true); await shot("choice_" + c.id)
	if want("sheet"):
		main.screen.find_child("Brings", true, false).pressed.emit(); await shot("choice_sheet")
		main.overlays_close_all()
	if want("random"):   # on Normal, on a tier that only some have, and who it becomes
		P.leader = "random"
		main.show_screen("commander", {}, true); main.screen.choose(0); await shot("choice_random")
		main.screen.choose(2); await shot("choice_random_tier")
		main.screen.choose(0)
		main.instant = false
		main.begin("random", 0); await wait(1.9); await super.shot("random_drawn")
		main.instant = true; main.overlays_close_all()
	if want("hover"):
		P.leader = "ilvane"
		main.show_screen("commander", {}, true); await settle()
		var c: Dictionary = CUI.GD.commander("ilvane")
		main.screen._tips._show(main.screen.find_child("Brings", true, false), "x", CUI.sheet_card.bind(CUI.building(c), main.pictures.picture(CUI.building(c))), null); await shot("choice_hover")
	if want("locked"):
		P.leader = "ilvane"
		main.show_screen("commander", {}, true); main.screen.choose(4); await shot("choice_locked")
	for c in Run.COMMANDERS(): await _run_of(c.id)

# a run led by this commander: the shop, the map, a battle's first build phase and what is their own in each
func _run_of(id: String) -> void:
	if not (want("run") or want("run_" + id)): return
	var r := Run.newRun(424242, 0, id)
	main.run = r
	main.chronicle.start_run(r)
	main.go(); await shot(id + "_shop")
	for i in r.shop.items.size(): Run.shopBuy(r, i)
	Run.leave(r)
	Run.addToPool(r, "h_fire"); Run.addToPool(r, "e_frost")
	main.go(); main.hud._show_lead(); await shot(id + "_map")
	main.hud._hide_tip()
	main.show_pool(); await shot(id + "_deck")
	main.overlays_close_all()
	r.crowns = 200.0
	r.shop = Run.makeShop(r); r.phase = "shop"
	if id == "ilvane":
		main.go()
		var w := range(r.shop.items.size()).filter(func(i): return r.shop.items[i].kind == "retune")
		main.screen._shelf.select(main.screen._order.find(w[0]), false); await shot(id + "_market")
		main.screen._buy(w[0])
		main.screen._set_pick({"key": main.screen._keys[0], "axis": "element", "tag": "Frost"}); await shot(id + "_retune")
	r.shop = null; r.phase = "map"
	Run.travel(r, Run.reachable(r)[0])
	main.go()
	await wait(3.0)
	var scr = main.battle_node
	var ctl = scr.ctl
	scr.hud.hide_banner()
	ctl.side().gold = 4000.0
	await shot(id + "_battle")
	if id == "ilvane": ctl.open_tower(); await shot(id + "_battle_element")
	for card in ctl.loadout_ids().slice(0, 3 if id != "magra" else 1):
		ctl.pick_card(card)
		for t in ctl.ok_cells().keys():
			if ctl.place_at(ctl.anchor_for(t.x, t.y)): break
	ctl.deselect(); scr.hud.refresh()
	for b in ctl.side().placed: if b.def.has("commander"): ctl.select_building(b.uid)
	scr.hud._show_tip(scr.hud.tower_btn); await shot(id + "_battle_base")
	main.battle_node.queue_free(); main.battle_node = null
	main._battle_layers(false)
	r.battles = {"won": 10, "lost": 1}
	r.result = "won"; r.phase = "over"
	main.progress.by[id].open = 0
	main.go(); await shot(id + "_end")
	if id == "hadrum": main.show_screen("history", {}, true); await shot("history")
