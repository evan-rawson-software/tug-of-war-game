# Screenshots of the inventory (docs/inventory.md), for looking it over (not a test). Run like godot/ui/tools/shots.gd:
#   xvfb-run -a -s "-screen 0 1920x1080x24" godot --path . --rendering-driver opengl3 --windowed --resolution 1920x1080 \
#     -s godot/ui/tools/bag_shots.gd -- --instant --out /some/dir [--only name] [--deck]
extends SceneTree

const Run := preload("res://godot/run/run.gd")
const GD := preload("res://godot/sim/game_data.gd")
const Bag := preload("res://godot/run/bag.gd")

var main: Node
var out := "user://shots_out"
var only := ""
var deck := false

func _init() -> void:
	_go.call_deferred()

func settle() -> void:
	for i in 400:
		await process_frame
		if main.pictures.pending() == 0 and i > 20: break
	await create_timer(0.7).timeout

func shot(name: String) -> void:
	if only != "" and not name.contains(only): return
	await RenderingServer.frame_post_draw
	var path := out.path_join(name + (".deck" if deck else "") + ".png")
	root.get_texture().get_image().save_png(path)
	print("shot ", path)

func at(x: int, y: int, bag: Control) -> Vector2:
	return bag.global_position + bag._org() + (Vector2(x, y) + Vector2(0.5, 0.5)) * bag.cell

func mouse(p: Vector2, down = null, btn := MOUSE_BUTTON_LEFT) -> void:
	var e: InputEventMouse
	if down == null:
		e = InputEventMouseMotion.new()
	else:
		e = InputEventMouseButton.new(); e.button_index = btn; e.pressed = down
	e.position = root.get_final_transform() * p; e.global_position = e.position
	root.push_input(e)
	await process_frame

# rolls of all seven ranks
const ROLLS := [[40, 40], [20, 28], [-32, -28], [-4, 4], [36, 28], [-16, -12], [12, 16]]
var _nth := 0

func own(ids: Array, heads := {}) -> void:
	for id in ids:
		var e = Run.addToPool(main.run, id, ROLLS[_nth % ROLLS.size()])
		_nth += 1
		if e == null: print("no room for ", id)
		elif heads.has(id): e.head = heads[id]

func _go() -> void:
	var args := OS.get_cmdline_user_args()
	if "--out" in args: out = args[args.find("--out") + 1]
	if "--only" in args: only = args[args.find("--only") + 1]
	deck = "--deck" in args
	DirAccess.make_dir_recursive_absolute(out)
	GD.ensure()
	if deck:
		DisplayServer.window_set_size(Vector2i(1280, 800))
		await create_timer(0.5).timeout
	var steam: Node = root.get_node("SteamService")
	steam.save_dir = "user://shots/save"; steam.local_dir = "user://shots/steam"
	steam.delete_file("run")
	root.get_node("GameSettings").guide.done = true
	main = load("res://godot/ui/main.tscn").instantiate()
	main.chronicle.path = "user://shots/chronicle.json"
	root.add_child(main)
	await create_timer(0.5).timeout
	if not Run.newRun(1).has("bag"): quit(1); return
	main.run = Run.newRun(424242)
	main.run.crowns = 140.0
	main.run.shop = null
	main.run.phase = "map"
	main.run.bag.open = Bag.start_open() + 6
	own(["h_storm", "d_frost", "e_shadow", "u_fire", "d_storm", "h_earth", "o_frost"], {"u_fire": 1})
	main.go(); await settle()
	main.show_pool(); await settle()
	var inv = main.inventory()
	inv.bag.choose(main.run.pool[1].key); await settle()
	await shot("1_inventory")
	# dragging a piece over free tiles, then over others
	var k: String = main.run.pool[2].key
	var a: Array = main.run.pool[2].at
	var from := at(int(a[0]) + int(inv.bag._pieces[k].tiles[0].x), int(a[1]) + int(inv.bag._pieces[k].tiles[0].y), inv.bag)
	await mouse(from); await mouse(from, true)
	await mouse(from + Vector2(20, 10)); await mouse(at(5, 4, inv.bag) + Vector2(10, 6)); await settle()
	await shot("2_drag")
	await mouse(at(1, 1, inv.bag)); await settle()
	await shot("3_drag_over_others")
	await mouse(at(1, 1, inv.bag), false); await settle()
	await shot("4_dropped_on_others")
	inv.close(); await settle()
	# a big deck: the whole grid open and as many buildings as fit
	var kept: Array = main.run.pool.duplicate(true)
	main.run.bag.open = Bag.total()
	own(["h_storm", "d_frost", "e_shadow", "u_fire", "d_storm", "h_earth", "o_frost", "u_earth", "de_light", "e_light", "o_fire", "h_light", "e_frost", "o_shadow"], {"u_fire": 1, "h_storm": 2})
	main.go(); await settle()
	main.show_pool(); await settle()
	await shot("4b_big_deck")
	main.inventory().close(); await settle()
	main.run.pool = kept
	# a reward with no room for it: the inventory opens with the building waiting
	main.run.bag.open = 28     # as few as this deck fits in
	Bag.settle(main.run)
	main.run.offer = Run.makeOffer(main.run, "win")
	main.run.offer.buildings = ["u_earth", "de_light", "e_light"]
	main.run.offer.gained = {"crowns": 25, "relic": null}
	main.run.phase = "reward"
	main.go(); await settle()
	await shot("5_reward")
	main.screen._take_building(0); await settle()
	await shot("6_make_room")
	main.inventory().close()
	# the market, with a piece carried to the stall, and a ware waiting for room
	main.run.offer = null
	main.run.phase = "shop"
	main.run.shop = Run.makeShop(main.run)
	main.go(); await settle()
	await shot("7_market")
	var b: Control = main.screen.bag
	b.choose(main.run.pool[1].key); await settle()
	await shot("8_market_piece")
	var o: Array = main.run.pool[1].at
	var fr := at(int(o[0]) + int(b._pieces[main.run.pool[1].key].tiles[0].x), int(o[1]), b)
	await mouse(fr); await mouse(fr, true); await mouse(fr + Vector2(20, 10)); await mouse(fr + Vector2(560, 0)); await settle()
	await shot("8b_market_carry")
	await mouse(fr, false)
	# a ware that waits for its place beside the counts
	for i in main.run.shop.items.size():
		var it: Dictionary = main.run.shop.items[i]
		if it.kind == "building" and main.screen.bag.new_id == "" and Bag.spot(main.run, it.id) == null: main.screen._buy(i)
	await settle()
	await shot("8c_market_room")
	# the starting shop
	main.run = Run.newRun(424242)
	main.go(); await settle()
	for i in 2: Run.shopBuy(main.run, i)
	main.go(); await settle()
	await shot("9_start_shop")
	quit()
