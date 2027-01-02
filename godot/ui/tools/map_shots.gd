# Screenshots of the run map (not a test): at the start, middle and end of a run, with the bosses picked, in co-op, in Endless and whole.
# Needs a display:
#   xvfb-run -a -s "-screen 0 1920x1080x24" godot --path . --rendering-driver opengl3 --windowed --resolution 1920x1080 \   (both 1280x800 for the Steam Deck)
#     -s godot/ui/tools/map_shots.gd -- --instant --out /some/dir [--only start,mid,midboss,after,end,boss,coop,endless,branching,whole] [--seed 7]
extends "res://godot/ui/tools/shot_tool.gd"

const Run := preload("res://godot/run/run.gd")

func shot(name: String) -> void:
	for i in 8: await process_frame
	RenderingServer.render_loop_enabled = true
	for i in 6: await process_frame
	await super(name)
	RenderingServer.render_loop_enabled = false

func take() -> void:
	RenderingServer.render_loop_enabled = false
	await open("user://map_shots_" + opt("--size", "full"), true)
	for k in [["start", 0], ["mid", 4], ["midboss", 5, 5], ["after", 7], ["end", 11], ["boss", 12, 12]]:
		if want(k[0]): await _map(a_run(k[1]), k[0], k[2] if k.size() > 2 else -1)
	if want("coop"):
		var run := a_run(4)
		run.coop = {"n": 3, "me": 0, "names": ["Evan", "Sam", "Ana"], "leaders": ["magra", "odrane", "pell"], "phase": "map", "seed": run.seed, "votes": [null, null, null], "lives": 3}
		await _map(run, "coop")
	if want("endless"):
		var run := Run.newRun(int(opt("--seed", "7")), 0, "magra", true)
		run.phase = "map"; run.loop = 2
		await _map(hop(run, 9), "endless")
	if want("branching"):
		Run.CFG().branching = true
		await _map(a_run(2), "branching")
		Run.CFG().branching = false
	if want("whole"):
		resize(Vector2i(2720, 1080)); await wait(0.5)
		await _map(a_run(3), "whole")

func a_run(hops: int) -> Dictionary:
	var run := Run.newRun(int(opt("--seed", "7")), 0, "magra")
	run.phase = "map"
	return hop(run, hops)

func hop(run: Dictionary, hops: int) -> Dictionary:
	for i in hops: Run.travel(run, Run.reachable(run)[0]); run.phase = "map"
	return run

func _map(run: Dictionary, name: String, pick := -1) -> void:
	main.run = run
	main.sel_node = int(run.map.floors[pick][0].id) if pick >= 0 else null
	main.show_screen("title", {}, true); await process_frame
	main.show_screen("map", {}, true)
	await shot(name)
