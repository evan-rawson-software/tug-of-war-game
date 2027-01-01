# Report on another player's Echo: on the map's pop-up the usual enemy takes the stop back, under the battle report the run goes on, both ask
# once more, and the player stays hidden. A training Echo has no such button.
#   godot --headless --path . -s godot/ui/tests/echo_report_test.gd -- --instant
extends "res://godot/tests/test.gd"

const Echo := preload("res://godot/steam/echo_store.gd")
const ID := "76561198000000001"

var main: Node

func frames(n: int) -> void:
	for i in n: await process_frame

func button() -> Button:
	return main.screen._sheet.find_child("Report", true, false)

func run() -> bool:
	await process_frame
	var steam: Node = root.get_node("SteamService")
	steam.save_dir = "user://echo_report_test/save"
	steam.local_dir = "user://echo_report_test/steam"
	root.get_node("GameSettings").guide.done = true
	Echo.on = true
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://echo_report_test/hidden.json"))
	main = load("res://godot/ui/main.tscn").instantiate()
	main.chronicle.path = "user://echo_report_test/chronicle.json"
	root.add_child(main)
	main.echo_store.own_dir = "user://echo_report_test"
	await frames(4)
	var r := Run.newRun(424242)
	main.run = r
	for i in r.shop.items.size():
		if r.pool.size() < 3: Run.shopBuy(r, i)
	Run.leave(r)
	var to = null
	for row in r.map.floors:
		for n in row:
			n.echoTried = true
			for id in n.next:
				if to == null and Run.node(r, id).type == "battle":
					to = Run.node(r, id)
					r.at = int(n.id)
	var theirs: Dictionary = Echo.for_node(Echo.training()[12])
	to.echo = theirs.duplicate(true)
	main.go(); await frames(3)
	main.screen._scout(to.id); await frames(2)
	ok(button() == null, "a training Echo can be reported")
	theirs.merge({"owner": ID, "training": false}, true)
	to.echo = theirs
	main.screen._open_sheet(); await frames(2)
	ok(button() != null, "another player's Echo can be reported")
	button().pressed.emit(); await frames(2)
	ok(to.get("echo") != null and main.top_overlay() != null, "it asks first")
	main.top_overlay().find_child("Yes", true, false).pressed.emit(); await frames(4)
	ok(to.get("echo") == null and main.echo_store.is_hidden(ID) and main.screen_name == "map", "the usual enemy takes the stop back")
	# under the battle report
	main.echo_store._hidden = []
	to.echo = theirs
	Run.travel(r, to.id)
	main.go(); await frames(4)
	var ctl = main.battle_node.ctl
	Sim.startRound(ctl.st)
	ctl.st.sides[1].towerHp = 0.0; ctl.st.winner = 0; ctl.st.phase = "over"
	for i in 600:
		if main.battle_node.report != null: break
		await create_timer(0.05).timeout
	var rep = main.battle_node.report
	var b: Button = rep.find_child("Report", true, false)
	b.pressed.emit(); await frames(1)
	ok(not main.echo_store.is_hidden(ID), "it asks first")
	main.top_overlay().find_child("Yes", true, false).pressed.emit(); await frames(2)
	ok(main.echo_store.is_hidden(ID) and b.disabled and b.text == "Hidden" and main.battle_node != null, "hidden, and the report stays")
	rep.find_child("Continue", true, false).pressed.emit(); await frames(4)
	ok(main.screen_name == "offer" and r.echoesMet == [theirs.id], "the run goes on (%s)" % main.screen_name)
	return true
