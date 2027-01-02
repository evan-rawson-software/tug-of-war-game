# The panel on your commander's portrait in the top bar (hud.gd, commander_ui.slip; Evan, 2027-01-02: "When I click on my portrait at the top
# left, a big empty panel opens"): it is only as tall as what is in it from the first frame it is drawn, with the ability, the building they
# start with and, alone, the tower's change. By real mouse moves and clicks, for every commander and nobody, on every screen of a run that
# has the bar, alone and in co-op, from a saved run, after the Bonuses and deck windows, and at the Steam Deck's size with the largest text.
# On a screen faster than the game's 60 steps a second the text was measured a frame too early: the steps are slowed down here to be like that.
# Run: godot --headless --path . -s godot/ui/tests/lead_tip_test.gd -- --instant
extends "res://godot/tests/test.gd"

const Coop := preload("res://godot/run/coop.gd")
const CUI := preload("res://godot/ui/core/commander_ui.gd")

var main: Node
var gs: Node
var seen := {}

func frames(n := 3) -> void:
	for i in n: await process_frame

func up(screen: String) -> void:
	for i in 2000:
		await process_frame
		if not main.busy and main.screen_name == screen and main.screen != null and main.screen.is_node_ready(): break
	ok(main.screen_name == screen, "%s is up (on %s)" % [screen, main.screen_name])
	await frames(4)
	seen[screen] = true

func mouse(at: Vector2, button := 0) -> void:   # button: 1 down, -1 up
	var e: InputEventMouse = InputEventMouseMotion.new()
	if button != 0:
		e = InputEventMouseButton.new()
		e.button_index = MOUSE_BUTTON_LEFT; e.pressed = button > 0
	e.position = root.get_final_transform() * at; e.global_position = e.position
	Input.parse_input_event(e)

func tip() -> Control:
	var t = main.hud._tip
	return t if t != null and is_instance_valid(t) and not t.is_queued_for_deletion() else null

# each frame it is on the screen it is as small as its text, and all of that is inside
func fits(at: String) -> void:
	await frames(2)   # the first of them ends before the panel is drawn
	for i in 5:
		var t := tip()
		ok(t != null and t.is_visible_in_tree() and t.modulate.a == 1.0, at + ": it shows")
		if t == null: return
		ok(absf(t.size.y - t.get_combined_minimum_size().y) < 2.0, "%s: no empty room in it (%d tall, its text needs %d)" % [at, t.size.y, t.get_combined_minimum_size().y])
		ok(root.get_visible_rect().encloses(t.get_global_rect()), "%s: it is on the screen (%s)" % [at, t.get_global_rect()])
		await frames(1)

func look(at: String) -> void:
	var c = Run.commander(main.run)
	var b: Button = main.hud._lead
	ok(b.is_visible_in_tree() == (c != null), at + ": the portrait is there when someone leads")
	if c == null: return
	var p := b.get_global_rect().get_center()
	mouse(root.get_visible_rect().size * Vector2(0.5, 0.995)); await frames(3)
	mouse(p); await fits(at + ", pointed at")
	mouse(p, 1); await frames(1); mouse(p, -1); await fits(at + ", clicked")
	var said: Array = tip().find_children("*", "Label", true, false).map(func(l): return l.text)
	ok(c.name in said and c.text in said and "Starts with: " + CUI.building(c).name in said, "%s: who they are, what they do and their building (%s)" % [at, said])
	ok((c.towerText in said) == (main.run.get("coop") == null), at + ": the tower's change, alone")
	for l in tip().find_children("*", "Label", true, false): ok(tip().get_global_rect().encloses(l.get_global_rect()) and l.get_line_count() == l.get_visible_line_count(), "%s: \"%s\" is all there" % [at, l.text])
	# a click leaves it open; the relics it lies over can still be read, and it goes then
	if main.hud._row.get_child_count():
		mouse(main.hud._row.get_child(0).get_global_rect().get_center()); await frames(4)
		ok(tip() != null and tip().name == "RelicTip", at + ": a relic under it shows its own")
	b.release_focus(); mouse(root.get_visible_rect().size * Vector2(0.5, 0.995)); await frames(3)
	ok(tip() == null, at + ": it goes")

# the run's screens one after another
func screens(at: String) -> void:
	var r: Dictionary = main.run
	main.go(); await up("start_shop"); await look(at + ", starting shop")
	for id in ["u_fire", "o_fire"]: Run.addToPool(r, id)
	r.relics = ["r_lone"]
	r.phase = "shop"; r.at = r.map.floors[0][0].id; r.shop = Run.makeShop(r)
	main.go(); await up("shop"); await look(at + ", market")
	r.phase = "reward"; r.shop = null; r.offer = Run.makeOffer(r, "win"); r.offer.gained = {"crowns": 0, "relic": null}
	main.go(); await up("offer"); await look(at + ", reward")
	r.phase = "event"; r.offer = null; r.event = Run.makeEvent(r)
	main.go(); await up("event"); await look(at + ", event")
	r.phase = "map"; r.event = null
	main.go(); await up("map"); await look(at + ", map")

func run() -> bool:
	await process_frame
	Engine.physics_ticks_per_second = 10
	var steam: Node = root.get_node("SteamService")
	steam.save_dir = "user://lead_tip/save"; steam.local_dir = "user://lead_tip/steam"
	steam.delete_file("run")
	gs = root.get_node("GameSettings")
	gs.guide.done = true
	main = load("res://godot/ui/main.tscn").instantiate()
	main.chronicle.path = "user://lead_tip/chronicle.json"
	root.add_child(main)
	await frames()
	main.run = Run.newRun(5); await screens("nobody")
	main.begin("magra", 0); await frames(); await screens("Magra")
	main.show_bonuses(); await frames(4); main.overlays_close_all(); await frames(4); await look("after the Bonuses window")
	main.show_pool(); await frames(4); main.overlays_close_all(); await frames(4); await look("after the deck window")
	main.save_run(); main.to_title(); await frames(4); main.continue_run(); await up("map"); await look("a saved run")
	for c in Run.COMMANDERS():
		main.run = Run.newRun(5, 0, c.id); main.go(); await up("start_shop"); await look(c.name)
	root.size = Vector2i(1280, 800); gs.access.text = "xlarge"; main.apply_theme(); await frames(4)
	for c in Run.COMMANDERS():
		main.run = Run.newRun(5, 0, c.id); main.go(); await up("start_shop"); await look(c.name + " on a Steam Deck")
	gs.access.text = "normal"; main.apply_theme(); root.size = Vector2i(1920, 1080); await frames(4)
	main.coop_open()
	var team := Coop.newCoop(77, ["Evan", "Sam"], ["hadrum", "odrane"])
	for r in team.runs: r.phase = "map"; r.relics = ["r_lone"]
	team.at = team.map.floors[0][0].id; Coop.link(team)
	var me: Dictionary = team.runs[0]
	me.phase = "shop"; me.shop = Run.makeShop(me)
	main._coop_view(Coop.view(team, 0)); await up("shop"); await look("co-op, market")
	me.phase = "reward"; me.offer = Run.makeOffer(me, "battle"); me.offer.gained = {"crowns": 55, "relic": null}
	main._coop_view(Coop.view(team, 0)); await up("offer"); await look("co-op, reward")
	main.coop_leave(); await frames()
	ok(seen.size() == 5, "every screen with the bar was seen (%s)" % [seen.keys()])
	return true
