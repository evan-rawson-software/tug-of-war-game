# Screenshots of the co-op room, for looking it over (not a test). This copy is the host and draws; the guests are bare sessions in the same
# process. Needs a display:
#   xvfb-run -a -s "-screen 0 1920x1080x24" godot --path . --rendering-driver opengl3 --windowed --resolution 1920x1080 \
#     -s godot/ui/tools/room_shots.gd -- --instant --out /some/dir [--only name,name] [--size 1280x800] [--text 1.3] [--port 24950]
extends "res://godot/ui/tools/shot_tool.gd"

const CoopSession := preload("res://godot/net/coop_session.gd")

func until(cond: Callable, sec := 20.0) -> void:
	var to := Time.get_ticks_msec() + int(sec * 1000)
	while not cond.call() and Time.get_ticks_msec() < to: await process_frame

# the pointer over this control, as the game sees it
func point(c: Control) -> void:
	var e := InputEventMouseMotion.new()
	e.position = root.get_final_transform() * c.get_global_rect().get_center()
	e.global_position = e.position
	Input.parse_input_event(e)
	for i in 4: await process_frame

func find(named: String) -> Control: return main.screen.find_child(named, true, false)

func take() -> void:
	least = 12; rest = 0.5
	if "--plain" in args: load("res://godot/ui/stage/stage.gd").menu_battle = false   # without the battle behind it, which is slow to draw here
	gs.coop.name = "Evan"
	await open("user://room_shots", true)
	var port := int(opt("--port", "24950"))
	main.coop_port = port
	main.show_screen("coop", {}, true); await wait(0.3)
	find("HostIp").pressed.emit(); await wait(0.5)
	var guests := []
	for g in [["Sam", "odrane"], ["Ana", "random"], ["Priya", "fenja"]]:
		var s := CoopSession.new()
		root.add_child(s)
		s.lead(g[1]); s.join_enet(g[0], "127.0.0.1:%d" % port)
		guests.append(s)
		var n := guests.size() + 1
		await until(func(): return main.coop.names.size() == n)
	guests[0].set_lobby_ready(true)
	main.coop.lead("hadrum"); await settle()
	if want("room"): await shot("room")
	for c in ["Veyra", "Magra", "Ozrith", "Random"]:
		if want(c.to_lower()) and find("Lead" + c) != null: await point(find("Lead" + c)); await settle(); await shot("room_" + c.to_lower())
	if want("mate") and find("Mate1") != null: await point(find("Mate1")); await settle(); await shot("room_mate")
	if want("building") and find("Starter") != null: await point(find("Starter")); await settle(); await shot("room_building")
	if want("chose_random") and find("LeadRandom") != null: main.coop.lead("random"); await settle(); await shot("room_chose_random")
