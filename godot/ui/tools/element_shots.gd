# Pictures of the element tooltips, for looking them over (not a test): on a card, a sheet, the inventory, an event's button and in
# battle, and what a controller shows instead. Needs a display:
#   xvfb-run -a -s "-screen 0 1920x1080x24" godot --path . --rendering-driver opengl3 --windowed --resolution 1920x1080 \
#     -s godot/ui/tools/element_shots.gd -- --instant --out /some/dir [--battle]
extends SceneTree

const Run := preload("res://godot/run/run.gd")
const GD := preload("res://godot/sim/game_data.gd")
const IDS := ["h_fire", "o_earth", "e_storm", "d_storm", "h_frost", "de_light", "u_shadow"]

var main: Node
var out := "user://element_shots"

func _init() -> void:
	_go.call_deferred()

func settle(sec := 0.5) -> void:
	for i in 400:
		await process_frame
		if main.pictures.pending() == 0 and i > 6: break
	await create_timer(sec).timeout

func shot(name: String) -> void:
	await RenderingServer.frame_post_draw
	var path := out.path_join(name + ".png")
	root.get_texture().get_image().save_png(path)
	print("shot ", path)

# holds the pointer still over a place on the screen until its tooltip shows
func hover(at: Vector2) -> void:
	for d in [Vector2(3, 3), Vector2(1, 1), Vector2.ZERO]:
		var e := InputEventMouseMotion.new()
		e.position = root.get_screen_transform() * (at + d)
		e.global_position = e.position
		e.relative = Vector2.ONE
		Input.parse_input_event(e)
		await process_frame
	await create_timer(1.2).timeout

func icon(under: Node, name := "Element") -> Vector2:
	return (under.find_child(name, true, false) as Control).get_global_rect().get_center()

func _go() -> void:
	var args := OS.get_cmdline_user_args()
	if "--out" in args: out = args[args.find("--out") + 1]
	DirAccess.make_dir_recursive_absolute(out)
	root.gui_embed_subwindows = true   # tooltips in the picture
	var steam: Node = root.get_node("SteamService")
	steam.save_dir = "user://element_shots/save"; steam.local_dir = "user://element_shots/steam"
	steam.delete_file("run")
	var gs: Node = root.get_node("GameSettings")
	gs.guide.done = true
	main = load("res://godot/ui/main.tscn").instantiate()
	main.chronicle.path = "user://element_shots/chronicle.json"
	root.add_child(main)
	main.run = Run.newRun(424242)
	var run: Dictionary = main.run
	run.pool.clear()
	for id in IDS: Run.addToPool(run, id)
	run.at = run.map.floors[0][0].id
	run.shop = null
	if "--battle" in args: await battle(gs)
	else: await menus(gs)
	quit()

func menus(gs: Node) -> void:
	var run: Dictionary = main.run
	run.phase = "reward"
	run.offer = {"kind": "win", "buildings": ["d_fire", "u_frost", "h_light"], "rolls": [[5, 10], [-10, 0], [20, 15]], "upgrades": [], "rerolls": {"buildings": 0, "upgrades": 0},
		"rerollCost": {"buildings": 10.0, "upgrades": null}, "canSkip": true, "skipValue": 20, "gained": {"crowns": 20, "relic": null}}
	main.go(); await settle(1.0)
	main.screen.shelf.select(0, false); await settle()
	await hover(icon(main.screen.shelf.tile(1)))
	await shot("card")
	var sheets: Array = main.screen.find_children("Ring", "", true, false)
	if sheets.size():
		await hover(icon(sheets[0].get_parent()))
		await shot("sheet")
		gs.pad_mode = true; gs.input_mode_changed.emit(true); await settle()
		await shot("sheet-controller")
		gs.pad_mode = false; gs.input_mode_changed.emit(false)
	main.show_pool(); await settle(0.8)
	var bag: Control = main.find_children("*", "", true, false).filter(func(n): return n.get("_pieces") is Dictionary and n.get("_pieces").size() > 0)[-1]
	var piece: Control = bag._pieces.values()[1]
	await hover(piece._el.get_global_rect().get_center())
	await shot("inventory")
	main.overlays_close_all()
	run.event = {"kind": "retag", "title": "Banner of Many Colours", "text": "", "keys": run.pool.map(func(e): return e.key)}
	run.phase = "event"
	main.go(); await settle(0.8)
	main.screen._set_pick({"key": run.pool[1].key, "axis": "element", "tag": "Storm"}); await settle()
	await hover(icon(main.screen, "Tag_Shadow"))
	await shot("event")

func battle(gs: Node) -> void:
	main.run.phase = "loadout"
	main.go(); await settle(3.0)
	var scr = main.battle_node
	var ctl = scr.ctl
	scr.hud.hide_banner()
	var hud: Node = scr.hud
	for i in 2:
		ctl.side().gold += 400
		ctl.pick_card(ctl.loadout_ids()[i])
		var cells: Array = ctl.ok_cells().keys()
		if cells.size(): ctl.cell_tap(cells[0].x, cells[0].y)
	ctl.select_building(ctl.side().placed[0].uid)
	await settle(0.8)
	await hover(icon_in(hud.details_head)); await shot("battle-building")
	ctl.deselect(); await settle()
	hud._show_tip(hud.command("Card_" + ctl.loadout_ids()[0])); await settle()
	await shot("battle-card")
	for k in 2:
		ctl.start_round()
		while not ctl.is_build() and ctl.st.phase != "over": ctl.advance(1.0); await process_frame
	ctl.start_round(); ctl.advance(3.0); await settle(0.6)
	hud.hide_banner()
	for i in 40:
		ctl.next_unit()
		if ctl.unit_info().get("side") == 1: break
	hud.refresh(); await settle(0.5)
	await hover(icon_in(hud.unit_whose)); await shot("battle-unit")
	for row in hud.scouting._box.get_children().slice(1, 2):
		row.mouse_entered.emit(); await settle(0.3)
		await shot("battle-scouting")

# where the element icon stands in a line of text: the pixel at which the line answers with its tooltip
func icon_in(r: RichTextLabel) -> Vector2:
	for x in range(0, int(r.size.x), 4):
		if "strong against" in r.get_tooltip(Vector2(x, r.size.y / 2)): return r.get_global_rect().position + Vector2(x + 8, r.size.y / 2)
	return r.get_global_rect().get_center()
