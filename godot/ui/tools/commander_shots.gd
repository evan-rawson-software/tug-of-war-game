# Screenshots of the commanders: choosing one, and where they show in a run (not a test). Needs a display:
#   xvfb-run -a -s "-screen 0 1920x1080x24" godot --path . --rendering-driver opengl3 --windowed --resolution 1920x1080 \
#     -s godot/ui/tools/commander_shots.gd -- --instant --out /some/dir [--only name] [--size 1280x800] [--text 1.3]
extends SceneTree

const Run := preload("res://godot/run/run.gd")

var main: Node
var out := "user://shots_out"
var only := ""

func _init() -> void:
	_go.call_deferred()

func settle() -> void:
	for i in 300:
		await process_frame
		if main.pictures.pending() == 0 and i > 15: break
	await create_timer(0.8).timeout

func shot(name: String) -> void:
	await settle()
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(out.path_join(name + ".png"))
	print("shot ", name)

func want(name: String) -> bool: return only == "" or name in only.split(",")

func _go() -> void:
	var a := OS.get_cmdline_user_args()
	if "--out" in a: out = a[a.find("--out") + 1]
	if "--only" in a: only = a[a.find("--only") + 1]
	DirAccess.make_dir_recursive_absolute(out)
	if "--size" in a:
		var wh := a[a.find("--size") + 1].split("x")
		DisplayServer.window_set_size(Vector2i(int(wh[0]), int(wh[1])))
		await create_timer(0.4).timeout
	var steam: Node = root.get_node("SteamService")
	steam.save_dir = "user://commander_shots/save"; steam.local_dir = "user://commander_shots/steam"
	steam.delete_file("run"); steam.delete_file("progress")
	var gs: Node = root.get_node("GameSettings")
	gs.guide.done = true
	if "--text" in a: gs.access.text = {1.15: "large", 1.3: "xlarge"}.get(float(a[a.find("--text") + 1]), "normal")
	main = load("res://godot/ui/main.tscn").instantiate()
	main.chronicle.path = "user://commander_shots/chronicle.json"
	root.add_child(main)
	main.chronicle.clear_all()
	main.progress.load_from(steam, main.chronicle.store)
	await create_timer(0.4).timeout
	var P = main.progress
	if want("first"):
		main.start_new(); await shot("choice_first")
	for id in P.by: P.by[id] = {"open": {"magra": 3, "odrane": 1, "ilvane": 0, "hadrum": 5}[id], "last": {"magra": 2, "odrane": 1, "ilvane": 0, "hadrum": 4}[id]}
	for c in Run.COMMANDERS():
		if want("choice") or want(c.id):
			P.leader = c.id
			main.show_screen("commander", {}, true); await shot("choice_" + c.id)
	if want("sheet"):
		main.screen.find_child("Brings", true, false).pressed.emit(); await shot("choice_sheet")
		main.overlays_close_all()
	if want("locked"):
		P.leader = "ilvane"
		main.show_screen("commander", {}, true); main.screen.choose(4); await shot("choice_locked")
	for c in Run.COMMANDERS(): await _run_of(c.id)
	quit()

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
	main.show_pool(); await shot(id + "_inventory")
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
	await create_timer(3.0).timeout
	var scr = main.battle_node
	var ctl = scr.ctl
	scr.hud.hide_banner()
	ctl.side().gold = 400.0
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
