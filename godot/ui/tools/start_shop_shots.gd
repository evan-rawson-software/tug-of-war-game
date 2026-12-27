# Screenshots of the starting shop only, for looking it over (not a test): opened, two bought, rerolled
# with a controller, and a three-player co-op run's shop with the team strip. Needs a display:
#   xvfb-run -a -s "-screen 0 1920x1080x24" godot --path . --rendering-driver opengl3 --windowed --resolution 1920x1080 \
#     -s godot/ui/tools/start_shop_shots.gd -- --instant --out /some/dir [--deck] [--guide] [--text large|xlarge]
# Saves go to user://start_shop_shots/ so the player's own saves are untouched.
extends "res://godot/ui/tools/shot_tool.gd"

const Run := preload("res://godot/run/run.gd")
const Coop := preload("res://godot/run/coop.gd")

func shot(name: String) -> void: await super("godot-" + name)

func take() -> void:
	out = "user://start_shop_shots"
	if "--deck" in args: tail = "-deck"
	if "--text" in args: tail += "-" + opt("--text")
	await open("user://start_shop_shots")
	main.run = Run.newRun(424242)
	main.go()
	await settle(1.0)
	if "--guide" in args:
		gs.guide = {"v": 1, "done": false, "seen": ["welcome"]}
		main.instant = false
		main.guide.on_screen("startShop")
		for k in 3:
			await settle(0.5)
			await shot("start-shop-guide-%d" % (k + 1))
			main.guide._next.pressed.emit()
		return
	await shot("start-shop-open")
	for i in [0, 3]: main.screen._buy(i); await settle(0.4)
	await settle()
	await shot("start-shop-two-bought")
	gs.pad_mode = true
	gs.input_mode_changed.emit(true)
	main.screen.on_alt()
	await settle()
	await shot("start-shop-rerolled-pad")
	gs.pad_mode = false
	gs.input_mode_changed.emit(false)
	main.run = {}
	var team := Coop.newCoop(77, ["Evan", "Bryn", "Cato"])
	main.coop_open()
	main._coop_view(Coop.view(team, 0))
	Coop.act(team, 0, "shopBuy", [1])
	for i in 8: Run.shopBuy(team.runs[1], i)
	Coop.act(team, 1, "leave")
	main._coop_view(Coop.view(team, 0))
	await settle(1.0)
	await shot("start-shop-coop")
