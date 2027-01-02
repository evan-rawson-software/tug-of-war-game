# Pictures of the achievements: the notes as they come, over a screen and over the title, and their page in Run history
#   xvfb-run -a -s "-screen 0 1920x1080x24" godot --path . --rendering-driver opengl3 --windowed --resolution 1920x1080 -s godot/ui/tools/achievement_shots.gd -- --out /some/dir [--deck] [--text 1.3] [--only page]
extends "res://godot/ui/tools/shot_tool.gd"

const Run := preload("res://godot/run/run.gd")

func take() -> void:
	if "--deck" in args: tail += "_deck"
	if opt("--text") != "": tail += "_text" + opt("--text")
	await open("user://achievement_shots", true)
	main.instant = true
	main.show_screen("title", {}, true); await settle()
	if want("start"):
		main._earned(["FIRST_STEP", "BEAT_ELITE", "BONUS_4", "BEAT_MIDBOSS", "WIN_RUN"], true)
		await wait(0.8); await shot("start"); await wait(6.0)
	var r: Dictionary = Run.newRun(424242, 0, "odrane")
	main.run = r
	main.chronicle.start_run(r)
	for id in ["h_fire", "h_storm", "h_earth", "h_frost"]: Run.addToPool(r, id)
	if want("note"):
		r.phase = "loadout"
		r.at = r.map.floors[0][0].id; r.visited = [r.at]
		Run.finishBattle(r, true)
		main.go(); await settle()
		main._earned(["FIRST_STEP", "COMMANDERS_3"])
		await wait(0.8); await shot("note"); await wait(6.0)
		main.achievement_note.get_children().map(func(c): c.free())
		r.phase = "over"; r.result = "won"
		main.show_screen("end", {}, true); await settle()
		main._earned(["WIN_RUN"]); await wait(0.8); await shot("end"); await wait(6.0)
	if want("page"):
		for id in ["FIRST_STEP", "BEAT_ELITE", "BONUS_4", "WIN_RUN", "UNIQUE", "COMEBACK", "COMMANDERS_3", "TIER_1", "COOP_BATTLE"]: main.achievements.got[id] = 1
		main.achievements.met = {"commanders": ["magra", "odrane", "pell", "oren"], "factions": ["Humans", "Orcs"]}
		main.show_screen("history", {"tab": "achievements"}, true); await settle()
		await shot("page")
		main.screen.on_look(Vector2(0, 1), 1.0); await wait(0.3)
		await shot("page_end")
