# The warnings before the last round (Evan, 2026-12-24: "ensure players are informed at 10 rounds left, 5 rounds left, and then 3, 2, 1
# rounds left"): the banner as each of those rounds begins, the line under the round, alone and in a team, at every combat speed; and
# that Victory, Defeat and the report say what decided a battle that ran out of rounds. The rule is in godot/tests/last_round_test.gd.
# Run: godot --headless --path . -s res://godot/battle_ui/tests/last_round_test.gd
extends "res://godot/tests/test.gd"

const Ctl := preload("res://godot/battle_ui/battle_controller.gd")
const SAYS := {21: "10 rounds left", 26: "5 rounds left", 28: "3 rounds left", 29: "2 rounds left", 30: "Last round"}
var scr
var ctl
var hud

func run() -> bool:
	await process_frame
	root.size = Vector2i(1920, 1080)
	scr = load("res://godot/battle_ui/battle_screen.tscn").instantiate(); root.add_child(scr)
	await process_frame
	ctl = scr.ctl; hud = scr.hud
	for n in [1, 2, 4]: await _warnings(n)
	for n in [2, 3, 4]: await _big_rounds(n)
	for n in [1, 2]:
		await _end(n, 0.75, 0.6, "%s 75%%, enemy 60%%" % ("you" if n == 1 else "your team"))
		await _end(n, 0.6, 0.75, "%s 60%%, enemy 75%%" % ("you" if n == 1 else "your team"))
	await _end(1, 0.601, 0.6, "you 60.1%, enemy 60.0%")
	await _end(1, 0.6, 0.6, "you 60%, enemy 60%")
	return true

# out of time, the report still says why, as after any other loss (critic pass 22)
func _reasons() -> void:
	var foe = ctl.foe()
	ctl.side().raw = 1000.0
	ctl.side().resisted = {"Slashing": 1000.0}
	var r: Dictionary = ctl.report()
	ok(r.beat == "Time ran out. Enemy Heavy armor halved your Slashing damage." and r.beat_short == "Out of time against Heavy armor that halved your Slashing damage", "armor, with nothing standing: " + r.beat)
	foe.gold = 1e6; foe.loadout = [GD.DEF.o_light, GD.DEF.e_frost]
	ctl.st.phase = "build"
	var b := {}
	for d in foe.loadout:
		for cell in foe.unlocked:
			if not b.has(d.id): var x = Sim.place(ctl.st, 1, d.id, cell.x, cell.y); if x != null: b[d.id] = x
	ctl.st.phase = "over"
	ok(b.size() == 2, "both stand")
	if b.size() < 2: return
	b.o_light.dmgDone = 500.0
	r = ctl.report()
	ok(r.beat == "Time ran out. Enemy Heavy armor halved your Slashing damage.", "armor: " + r.beat)
	ctl.side().resisted = {}
	r = ctl.report()
	ok(r.beat == "Time ran out. Most of the damage came from Ironhide Stockade, mostly Slashing damage. Heavy armor resists it." and r.beat_short == "Out of time against Ironhide Stockade", "the most damage: " + r.beat)
	b.e_frost.dmgDone = 900.0
	for s in ctl.st.sides: s.sent = 10; s.sentAir = 0
	r = ctl.report()
	ok(r.beat == "Time ran out. Frostwing Aerie sends flyers. None of your units could hit them." and r.beat_short == "Out of time against flyers that none of your units could hit", "flyers: " + r.beat)

func frames(n := 3) -> void:
	for i in n: await process_frame

func open(n: int, late := false) -> void:
	var s := Ctl.sample_setup(7)
	s.opts.late = late
	s.opts.coop = range(1, n).map(func(k): return {"ids": ["o_fire", "u_earth"], "enemy": Sim.rollEnemy(30 + k), "player": {}, "foe": {}})
	scr.start(s, {"record": {}})
	await frames()

# ends round r - 1, so that round r begins as it does in the game
func begin(r: int, you: float, foe: float) -> void:
	var st: Dictionary = ctl.st
	st.round = r - 1; st.units = []; Sim.indexUnits(st)
	for s in st.sides: s.placed = []; s.cells = {}; s.gold = 0.0
	st.phase = "combat"; ctl._check_phase()
	for i in 2: st.sides[i].towerHp = st.sides[i].towerMaxHp * [you, foe][i]
	Sim.endRound(st)
	for s in st.sides: s.placed = []; s.cells = {}
	ctl._check_phase()

func _warnings(n: int) -> void:
	await open(n)
	for r in range(18, 31):
		begin(r, 0.75, 0.6)
		var who := "round %d, %d players: " % [r, n]
		hud.refresh()
		ok(hud.last_chip.visible == SAYS.has(r), who + "the line under the round")
		ok(hud.round_title.text == ("Round %d / 30" % r if r > 20 else "Round %d" % r), who + hud.round_title.text)
		if not SAYS.has(r): ok(hud.banner_lbl.text == "Round %d" % r, who + "an ordinary banner"); continue
		ok(hud.banner.visible and hud.banner_lbl.text == SAYS[r], who + hud.banner_lbl.text)
		ok(hud.last_label.text.begins_with(SAYS[r]) and hud.last_label.text.ends_with(("You lead" if n == 1 else "Your team leads") + ", 75% to 60%"), who + hud.last_label.text)
		ok(("higher health %" in hud.banner_sub.text) == (r in [21, 30]), who + hud.banner_sub.text)
		await frames(2)
		var chip: Rect2 = hud.last_chip.get_global_rect()
		for c in [hud.tower_you, hud.tower_foe, hud.root.get_node("RoundPlaque"), hud.overtime_chip]: ok(not chip.intersects(c.get_global_rect()), who + "covers nothing: " + c.name)
		ok(chip.end.y < 1080 * 0.25, who + "above the fight")
		for speed in [1, 4]:   # in the fight it stays, however fast that goes
			ctl.speed = speed
			ctl.st.phase = "combat"; ctl._check_phase(); hud.refresh()
			ok(hud.last_chip.visible, who + "in the fight at ×%d" % speed)
			ctl.st.phase = "build"; ctl._last_phase = "build"
		ctl.speed = 1
	begin(28, 0.6, 0.75); hud.refresh()
	ok("Enemy leads, 75% to 60%" in hud.last_label.text, hud.last_label.text)
	begin(28, 1.0, 1.0); hud.refresh()
	ok("Tied at 100%: you win ties" in hud.last_label.text, hud.last_label.text)

# co-op after the mid-run boss: a round in which the enemy spawns more says so as its build phase begins, and no other does
func _big_rounds(n: int) -> void:
	for late in [true, false]:
		await open(n, late)
		for r in range(2, 13):
			begin(r, 1.0, 1.0)
			var big: bool = late and r % int(GD.COOP_CFG.foeSurge[n - 1]) == 0
			ok(hud.banner_lbl.text == "Round %d" % r and hud.banner_sub.text == ("Enemy buildings spawn +1 unit this round" if big else "Build phase"), "%d players, round %d, %s: %s" % [n, r, "late" if late else "early", hud.banner_sub.text])

func _end(n: int, you: float, foe: float, said: String) -> void:
	await open(n)
	begin(30, you, foe)
	ctl.st.phase = "combat"; ctl._check_phase()
	Sim.endRound(ctl.st); ctl._check_phase(); hud.refresh()
	var won := you >= foe
	ok(ctl.won() == won and hud.banner_lbl.text == ("Victory" if won else "Defeat"), "who won")
	for l in [hud.banner_sub, hud.round_sub]: ok(l.text == "Tower health: " + said, l.text)
	ok(not hud.last_chip.visible, "no warning once it's over")
	var r: Dictionary = ctl.report()
	ok(r.beat == ("" if won else "Time ran out. The enemy tower had more health left.") and r.beat_short == ("" if won else "Time ran out"), "the report: " + r.beat)
	if not won: _reasons()
	await frames(2)
