# Pictures of how a co-op team's Echo would look, with made-up players (Evan, 2026-12-26: "If the answer is all of them, can you show me
# what that would look like?"). Looks only: nothing records, shares or finds such an Echo yet. Not a test.
#   xvfb-run -a -s "-screen 0 1920x1080x24" godot --path . --rendering-driver opengl3 --windowed --resolution 1920x1080 \
#     -s godot/ui/tools/coop_echo_shots.gd -- --instant --out DIR --map | --battle [--n 4] [--look columns] [--deck] [--fight] [--sizes]
extends "res://godot/ui/tools/team_shots.gd"

const Echo := preload("res://godot/steam/echo_store.gd")
const StopCard := preload("res://godot/ui/core/stop_card.gd")
const Small := preload("res://godot/ui/tools/small_text.gd")
const Tests := preload("res://godot/battle_ui/tests/partners_test.gd")

const THEM := [
	[["Sam_the_Great", "odrane"], ["MossyKettle", "ilvane"]],
	[["Sam_the_Great", "odrane"], ["MossyKettle", "ilvane"], ["", "pell"]],
	[["Sam_the_Great", "odrane"], ["MossyKettle", "ilvane"], ["xX_TheUnstoppableForce_Xx", "ysolt"], ["Dobbs", null]],
]
const FACTIONS := [["Humans", "Elves", "Undead"], ["Humans", "Elves", "Undead", "Automata"], ["Humans", "Elves", "Dwarves", "Orcs", "Undead", "Demons"]]
var deck := false

static func them(n: int) -> Array:
	return THEM[n - 2].map(func(x): return {"name": x[0], "commander": x[1], "away": x[0] == ""})

func snap(name: String) -> void:
	await RenderingServer.frame_post_draw
	var path := out.path_join(name + (".deck" if deck else "") + ".png")
	root.get_texture().get_image().save_png(path)
	if "--sizes" in OS.get_cmdline_user_args():
		FileAccess.open(path.get_basename() + ".json", FileAccess.WRITE).store_string(JSON.stringify(Small.walk(root).map(func(t): t.rect = str(t.rect); return t), "", false))
	print("shot ", path)

func _go() -> void:
	var args := OS.get_cmdline_user_args()
	out = arg("--out", out)
	deck = "--deck" in args
	DirAccess.make_dir_recursive_absolute(out)
	await create_timer(0.3).timeout
	if deck: DisplayServer.window_set_size(Vector2i(1280, 800))
	await create_timer(0.5).timeout
	root.get_node("GameSettings").guide.done = true
	var sizes: Array = [2, 3, 4] if arg("--n", "") == "" else [int(arg("--n", "2"))]
	if "--battle" in args: await _battles(sizes)
	else: await _maps(sizes)
	quit()

func _maps(sizes: Array) -> void:
	StopCard.look = arg("--look", "pairs")
	var steam: Node = root.get_node("SteamService")
	steam.save_dir = "user://team_shots/save"; steam.local_dir = "user://team_shots/steam"
	main = load("res://godot/ui/main.tscn").instantiate()
	main.chronicle.path = "user://team_shots/chronicle.json"
	root.add_child(main)
	await process_frame
	for n in sizes:
		main.coop_open()
		var c := team(n)
		c.names = ["Evan", "Robin", "Ana", "Kit"].slice(0, n)
		for r in c.runs: r.phase = "map"
		# one step before a usual battle in the first half
		var to = null
		for row in c.map.floors:
			for nd in row:
				for id in nd.next:
					var x = Run.node(c.runs[0], id)
					if to == null and x.type == "battle" and int(x.floor) >= 1: to = x; c.at = int(nd.id)
		to.echo = Echo.for_node(Echo.training()[12])
		to.echo.merge({"team": them(n), "name": "", "factions": FACTIONS[n - 2], "tower": {"hp": 0}}, true)
		c.phase = "vote"
		Coop.link(c)
		await see(c)
		for i in 200:
			await process_frame
			if main.pictures.pending() == 0 and i > 20: break
		main.screen._scout(to.id)
		await create_timer(1.2).timeout
		await snap("map %d %s" % [n, StopCard.look])
		main.coop_leave()
		await process_frame

func _battles(sizes: Array) -> void:
	var Ctl = load("res://godot/battle_ui/battle_controller.gd")
	var Sim = load("res://godot/sim/sim.gd")
	Run.GD.ensure()
	var s = load("res://godot/battle_ui/battle_screen.tscn").instantiate()
	root.add_child(s)
	await process_frame
	s.hud.quit_btn.text = "Menu"
	for n in sizes:
		var set_: Dictionary = Ctl.sample_setup(7).duplicate(true)
		set_.playerIds = ["h_fire", "o_earth", "e_storm", "d_frost"]
		set_.opts.player = {"rules": {"commander": "magra"}}
		var led := ["magra", "hadrum", "pell", "ozrith"]
		set_.opts["coop"] = range(n - 1).map(func(i): return {"ids": Tests.IDS[i].duplicate(), "enemy": Sim.rollEnemy(31 + i), "player": {"rules": {"commander": led[i + 1]}}, "foe": {}})
		s.ctl.st = {}
		s.ctl.me = 0
		s.ctl.coop_names = ["Evan", "Robin", "Ana", "Kit"].slice(0, n)
		s.ctl.net = Tests.Net.new(n)
		s.start(set_, {"record": {}})
		var foe = s.ctl.st.sides[1]
		foe.towerHp = 4000.0 * n; foe.towerMaxHp = 4000.0 * n; foe.towerBase = 4000.0 * n   # the tower that team had
		s.ctl.st["echo_team"] = them(n)
		s.hud.refresh()
		await create_timer(3.5).timeout
		s.hud.hide_banner()
		await create_timer(0.8).timeout
		await snap("battle %d" % n)
		if not "--fight" in OS.get_cmdline_user_args(): continue
		for r in 2:
			for i in n:
				s.ctl.st.sides[2 * i].gold = 700.0
				Sim.aiBuildOne(s.ctl.st, 2 * i)
			s.ctl.deselect(); s.board.sync()
			Sim.startRound(s.ctl.st)
			while r == 0 and s.ctl.st.phase == "combat": Sim.tick(s.ctl.st, 0.05)
			s.ctl._check_phase()
		for i in 170: Sim.tick(s.ctl.st, 0.05)
		await create_timer(1.0).timeout
		s.hud.hide_banner(); s.hud.refresh()
		await create_timer(0.8).timeout
		await snap("fight %d" % n)
