# Pictures of another player's Echo (Echoes are switched on for them only): the map's pop-up with the player and their commander, Report pressed,
# and with --battle the build phase and the battle report. --name X and --commander ID say whose it is. Not a test.
#   xvfb-run -a -s "-screen 0 1920x1080x24" godot --path . --rendering-driver opengl3 --windowed --resolution 1920x1080 \
#     -s godot/ui/tools/echo_shots.gd -- --instant --out DIR [--deck] [--battle]
extends "res://godot/ui/tools/shots.gd"

const Echo := preload("res://godot/steam/echo_store.gd")
const Sim := preload("res://godot/sim/sim.gd")

func take() -> void:
	least = 20; rest = 0.9
	if "--deck" in args: tail = ".deck"
	Echo.on = true
	await open("user://shots")
	await wait(0.5)
	var run := Run.newRun(424242)
	main.run = run
	for i in run.shop.items.size():
		if run.pool.size() < 3: Run.shopBuy(run, i)
	Run.leave(run)
	var ec: Dictionary = Echo.for_node(Echo.training()[12])
	ec.owner = "76561198000000001"
	ec.training = false
	ec.name = opt("--name", "Sam_the_Great")
	ec.rules.commander = opt("--commander", "odrane")
	# the first usual battle after the first floor, one step away
	var to = null
	for row in run.map.floors:
		for n in row:
			for id in n.next:
				if to == null and Run.node(run, id).type == "battle":
					to = Run.node(run, id)
					run.at = int(n.id)
	to.echo = ec
	for row in run.map.floors:
		for n in row: n.echoTried = true
	if "--battle" in args:   # only the report, which takes long to draw without a graphics card
		await _battle(run, to)
		return
	main.go()
	await settle()
	main.screen._scout(to.id)
	await settle()
	await shot("1 map")
	main.screen._sheet.find_child("Report", true, false).pressed.emit()
	await wait(0.4)
	await shot("2 map, pressed once")
	main.screen._sheet.find_child("Report", true, false).pressed.emit()
	await wait(0.6)
	await shot("3 map, reported")

func _battle(run: Dictionary, to: Dictionary) -> void:
	Run.travel(run, to.id)
	main.go()
	await wait(4.0)
	await shot("4 battle opens")
	var ctl = main.battle_node.ctl
	for r in 3:
		for id in ctl.loadout_ids():
			for y in 8:
				for x in 8: Sim.place(ctl.st, 0, id, x, y)
		if ctl.st.phase == "build": Sim.startRound(ctl.st)
		while ctl.st.phase == "combat": Sim.tick(ctl.st, 0.05)
	ctl.st.sides[1].towerHp = 0.0
	ctl.st.winner = 0
	ctl.st.phase = "over"
	await wait(5.0)
	await shot("5 battle report")
