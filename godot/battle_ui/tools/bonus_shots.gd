# Pictures and films of the big bonuses going off (godot/battle_ui/bonus_signs.gd): a fight between two bases put together for it.
#   xvfb-run -a -s "-screen 0 1600x900x24" godot --path . --rendering-driver opengl3 --audio-driver Dummy --windowed \
#     -s godot/battle_ui/tools/bonus_shots.gd -- --out DIR [--size 1280x800] [--tags Storm,Orcs] [--foe Humans] [--round 3] [--secs 0.6,1.5,4] [--speed 1]
#     [--level 4] [--ahead 1: the enemy's levels over yours] [--coop Orcs:Storm] [--calm] [--uniques q_beggar] [--foes u_light,h_storm] [--aether 3: so many of yours are Aether] [--near -30 --zoom 0.8] [--film 12 [--home 9]]
# --tags and --foe: what your base and the enemy's have six of; --uniques, --foes: these buildings first, and only these with --tags "" --foe ""; --coop: the same for each partner; --secs: a picture this many seconds
# into the fight; --near: the view goes to that place along the lane; --film: nothing but the fight, for Godot's --write-movie; --home: when the view goes to your base, as H does
extends SceneTree

const Sim := preload("res://godot/sim/sim.gd")
const GD := preload("res://godot/sim/game_data.gd")
const Run := preload("res://godot/run/run.gd")
var scr
var ctl
var out := "/tmp/shots"

func _init() -> void: _go.call_deferred()

func arg(k: String, d := "") -> String:
	var a := OS.get_cmdline_user_args()
	var i := a.find(k)
	return d if i < 0 else (a[i + 1] if i + 1 < a.size() and not a[i + 1].begins_with("--") else "1")

# a base with six different buildings of each tag, as far as they fit: the best of some tries
static func base_of(st: Dictionary, si: int, tags: Array, level: int, more: Array, tries := 200, seed_v := 5) -> Array:
	var side = st.sides[si]
	var r := RandomNumberGenerator.new(); r.seed = seed_v
	var best := []; var top := -1
	var defs: Array = GD.DEF.values().filter(func(d): return not d.has("commander") and not d.get("unique", false) and (d.faction in tags or d.element in tags))
	for go in tries:
		var rows := more.map(func(id): return [id])
		var left := defs.duplicate()
		for i in left.size(): var j := r.randi() % left.size(); var x = left[i]; left[i] = left[j]; left[j] = x
		left.sort_custom(func(a, b): return int(a.faction in tags) + int(a.element in tags) > int(b.faction in tags) + int(b.element in tags))
		var base := []
		var have := {}
		for d in more.map(func(id): return GD.DEF[id]) + left:
			if tags.size() and tags.all(func(t): return have.get(t, 0) >= 6): break
			if not d.id in more and not ((d.faction in tags and have.get(d.faction, 0) < 6) or (d.element in tags and have.get(d.element, 0) < 6)): continue
			Sim.setBase(st, si, {"b": base})
			var spots := []
			for q in Sim.turns(d): for at in side.unlocked: if Sim.canPlace(side, d, at.x, at.y, q): spots.append([at.y * 10 + at.x + r.randf() * 6, at, q])
			if spots.is_empty(): continue
			spots.sort_custom(func(a, b): return a[0] < b[0])
			base.append([d.id, spots[0][1].x, spots[0][1].y, spots[0][2], level, 0])
			for t in [d.faction, d.element]: have[t] = have.get(t, 0) + 1
		var got: int = tags.reduce(func(n, t): return n + mini(6, have.get(t, 0)), 0)
		if got > top: top = got; best = base
		if top >= 6 * tags.size(): break
	Sim.setBase(st, si, {"b": best})
	return best

func wait(s: float) -> void: await create_timer(s).timeout

# goes on to this second of the round without drawing it, but for the last moment
func run_to(t: float) -> void:
	scr.set_process(false)
	while ctl.st.phase == "combat" and ctl.st.t < t - 0.2 * ctl.speed: ctl.advance(0.05); scr.hud.signs.step(0.05); scr.board._process(0.05)
	await process_frame      # the time that took is no part of the fight
	scr.set_process(true)
	while ctl.st.phase == "combat" and ctl.st.t < t: await process_frame
	await process_frame

func shot(n: String) -> void:
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(out.path_join(n + ".png"))
	print("shot ", n, " round ", ctl.st.round, " t %.2f" % ctl.st.t, " ", ctl.st.sides.map(func(s): return s.big))

func _go() -> void:
	await process_frame
	out = arg("--out", out); DirAccess.make_dir_recursive_absolute(out)
	GD.ensure()
	var px := arg("--size", "1280x800").split("x")
	root.size = Vector2i(int(px[0]), int(px[1]))
	scr = load("res://godot/battle_ui/battle_screen.tscn").instantiate(); root.add_child(scr)
	await process_frame
	ctl = scr.ctl
	var setup: Dictionary = ctl.sample_setup(int(arg("--seed", "7"))).duplicate(true)
	setup.opts.player.rules = {}
	var mates := Array(arg("--coop").split(":", false))
	if mates.size():
		setup.opts["coop"] = range(mates.size()).map(func(k): return {"ids": ["o_fire", "u_earth", "de_shadow"], "enemy": Sim.rollEnemy(31 + k), "player": {}, "foe": {}})
		ctl.coop_names = ["Evan", "Sam", "Robin", "Kit"].slice(0, mates.size() + 1)
	scr.start(setup, {"record": {}})
	if arg("--calm") != "": scr.set_access({"calm": true})
	var level := int(arg("--level", "4"))
	var plan := {0: arg("--tags", "Storm,Orcs"), 1: arg("--foe", "Humans")}
	for k in mates.size(): plan[2 * k + 2] = mates[k]; plan[2 * k + 3] = arg("--foe", "Humans")
	for si in plan:
		var s = ctl.st.sides[si]
		for i in GD.UNLOCK_ORDER.size(): s.unlocked[GD.UNLOCK_ORDER[i]] = true
		var base := base_of(ctl.st, si, Array(plan[si].split(",", false)), level + (int(arg("--ahead", "1")) if si % 2 else 0), Array(arg("--uniques" if si == 0 else "--foes").split(",", false)))
		if si == 0 and arg("--aether") != "":
			var left := int(arg("--aether"))
			for b in base:
				if left > 0 and GD.DEF[b[0]].kind == "spawner":
					b[0] = Run.defFor({"id": b[0], "faction": GD.DEF[b[0]].faction, "element": GD.AETHER}).id
					left -= 1
			Sim.setBase(ctl.st, si, {"b": base})
		s.towerHp *= 60.0; s.towerMaxHp *= 60.0   # it comes to round N, whoever is ahead
		print("side %d: %s" % [si, s.counts.keys().filter(func(t): return s.counts[t] >= 4).map(func(t): return "%s %d" % [t, s.counts[t]])])
	# the fight it comes to: the rounds before it, run through
	while ctl.st.round < int(arg("--round", "3")) and ctl.st.phase != "over":
		Sim.startRound(ctl.st)
		while ctl.st.phase == "combat": Sim.tick(ctl.st, Sim.C("dt"))
	ctl.deselect()
	ctl.set_speed(int(arg("--speed", "1")))
	for b in scr.boards: b.quiet = true; b.sync(); b.quiet = false
	await wait(float(arg("--before", "2.5")))
	scr.hud.hide_banner()
	if arg("--film") == "": await shot("0_build")
	if arg("--film") != "": print("film from %d" % Engine.get_process_frames())
	ctl.start_round()
	if arg("--near") != "":   # the view on your base and the ground before it
		for i in 3: await process_frame
		scr.view.camera.look_at_point(Vector3(float(arg("--near")), 0, 0), float(arg("--zoom", "1")))
	if arg("--film") != "":
		var secs := float(arg("--film")); var home := float(arg("--home", str(secs)))
		await wait(home)
		if home < secs: scr.view.camera.look_at_base(); await wait(secs - home)
		quit(); return
	var n := 1
	for t in arg("--secs", "0.6,1.5,4").split(","):
		await run_to(float(t))
		await shot("%d_%ss" % [n, t]); n += 1
	quit()
