# Co-op: each player's colour (godot/run/player_colors.gd) on their units, buildings, base, cards and minimap marks, the same from every seat and with
# every setting, and every player's units in the fight's list, the last round's and the battle report (damage_list.gd, battle_report.gd), for teams of two,
# three and four; alone everything stays blue.
# Run: godot --headless --path . -s res://godot/battle_ui/tests/player_colors_test.gd
extends "res://godot/battle_ui/tests/partners_test.gd"

const Players := preload("res://godot/run/player_colors.gd")
const Ink := preload("res://godot/ink/ink.gd")
const SMALL := [[Vector2i(1280, 800), 1.0], [Vector2i(1280, 800), 1.3], [Vector2i(1280, 720), 1.0], [Vector2i(1920, 1080), 1.0]]

class Catch extends Logger:
	var errors := []
	func _log_error(function: String, file: String, line: int, code: String, rationale: String, _n: bool, type: int, _b: Array) -> void:
		if type == ERROR_TYPE_SCRIPT: errors.append("%s:%d %s %s %s" % [file, line, function, code, rationale])

func _run() -> void:
	var catch := Catch.new(); OS.add_logger(catch)
	Ctl = load("res://godot/battle_ui/battle_controller.gd"); Sim = load("res://godot/sim/sim.gd"); Coop = load("res://godot/run/coop.gd")
	load("res://godot/sim/game_data.gd").ensure()
	told_apart()
	s = load("res://godot/battle_ui/battle_screen.tscn").instantiate(); root.add_child(s)
	ctl = s.ctl; hud = s.hud
	root.size = Vector2i(1280, 800)
	for n in [2, 3, 4]:
		for me in [0, n - 1]:
			for safe in [false, true]:
				s.set_access({"colorblind": safe})
				await painted(n, me, "%d players, seat %d%s" % [n, me + 1, ", colourblind-safe" if safe else ""])
		s.set_access({})
		await stats(n)
		await report(n)
	await strips()
	# alone, after a team's battle
	ctl.net = null; ctl.me = 0
	s.start(Ctl.sample_setup(7), {"record": {}}); fill(1); await fight()
	ok(s.board.team == 0 and s.shots.mine == 0 and wears(s.board) == Ink.TEAMS[0][0], "alone: your base is blue again")
	for r in s.view.units.recs.values(): ok(int(r.mi.get_meta("team")) == (1 if r.side else 0), "alone: %s is in its side's colour" % r.u.name)
	ok(hud.damage.sides == [0, 1] and hud.damage.parts.is_empty(), "alone: two lists and a bar in two colours")
	for e in catch.errors: ok(false, e)
	print("player colors test: %s" % ("OK" if fails == 0 else "%d failures" % fails))
	quit(1 if fails else 0)

# the four are told from each other and from the enemy's red and orange, for people who see all colours and those who don't
func told_apart() -> void:
	var see := {"all": Basis.IDENTITY, "protan": _m([0.152286, 1.052583, -0.204868, 0.114503, 0.786281, 0.099216, -0.003882, -0.048116, 1.051998]),
		"deutan": _m([0.367322, 0.860646, -0.227968, 0.280085, 0.672501, 0.047413, -0.011820, 0.042940, 0.968881]),
		"tritan": _m([1.255528, -0.076749, -0.178779, -0.078411, 0.930809, 0.147602, 0.004733, 0.691367, 0.303900])}
	var cols := range(4).map(Players.hex) + [Ink.TEAMS[1][0], Ink.TEAMS[2][0]]
	for k in see:
		var there := cols.map(func(h): return _lab(see[k], Color(h)))
		for i in 4:
			for j in range(i + 1, 6): ok(there[i].distance_to(there[j]) > 0.1, "%s: colour %d is told from %d (%.3f)" % [k, i + 1, j + 1, there[i].distance_to(there[j])])
static func _m(a: Array) -> Basis: return Basis(Vector3(a[0], a[3], a[6]), Vector3(a[1], a[4], a[7]), Vector3(a[2], a[5], a[8]))
static func _lab(m: Basis, c: Color) -> Vector3:   # OKLab
	var l := c.srgb_to_linear(); var v := (m * Vector3(l.r, l.g, l.b)).clamp(Vector3.ZERO, Vector3.ONE)
	var q := Vector3(0.4122 * v.x + 0.5363 * v.y + 0.0514 * v.z, 0.2119 * v.x + 0.6807 * v.y + 0.1074 * v.z, 0.0883 * v.x + 0.2817 * v.y + 0.6300 * v.z)
	q = Vector3(pow(q.x, 1 / 3.0), pow(q.y, 1 / 3.0), pow(q.z, 1 / 3.0))
	return Vector3(0.2105 * q.x + 0.7936 * q.y - 0.0041 * q.z, 1.9780 * q.x - 2.4286 * q.y + 0.4506 * q.z, 0.0259 * q.x + 0.7828 * q.y - 0.8087 * q.z)

# every deck on its base, as far as there is room
func fill(n: int) -> void:
	for p in n:
		for si in [2 * p, 2 * p + 1]:
			var side = ctl.st.sides[si]
			side.gold = 9000.0
			for d in side.loadout.duplicate():
				var done := false
				for r in 4:
					for c in side.unlocked: if not done and Sim.canPlace(side, d, c.x, c.y, r): done = Sim.place(ctl.st, si, d.id, c.x, c.y, r, 0) != null
	hud.refresh(true); s.board.sync()

func fight() -> void:
	ctl.apply_round([]); hud.hide_banner()
	for i in 60: Sim.tick(ctl.st, Sim.C("dt"))
	await frames(4)

# the cloth of a base's first building
func wears(b) -> String:
	var m: ShaderMaterial = b.models.values()[0].node.get_node("Model/Still").material_override
	var c: Vector3 = m.get_shader_parameter("team")
	return "#" + Color(c.x, c.y, c.z).to_html(false)

func painted(n: int, me: int, at: String) -> void:
	start(n, me); fill(n); ctl.deselect(); await frames()
	for p in n:
		var b = s.boards[p]
		ok(b.team == Players.FIRST + p and wears(b) == Players.hex(p), "%s: player %d's buildings are %s (%s)" % [at, p + 1, Players.COLOURS[p].name, wears(b)])
		ok(b._mine._team == Players.hex(p), at + ": and so is the flag on their mine")
		ok(s.view.field.bases[p].col == Players.hex(p), at + ": and the line round their base")
		ok(Coop.color(p) == Color(Players.hex(p)), at + ": and their frame in the HUD")
	ok(s.shots.mine == Players.FIRST + me, at + ": your cards have your colour")
	await fight()
	var seen := {}
	for r in s.view.units.recs.values():
		var want: int = Ink.team_no(1, s.view.units.safe_teams) if r.side else Ink.TEAMS.size() + (r.u.owner >> 1)
		ok(int(r.mi.get_meta("team")) == want, "%s: %s of side %d wears its owner's colour" % [at, r.u.name, r.u.owner])
		seen[r.u.owner] = true
	for p in n: ok(seen.has(2 * p), "%s: player %d has units on the lane" % [at, p + 1])
	var u = ctl.st.units.filter(func(x): return x.side == 0 and x.owner != ctl.me and not x.dead)[0]
	ctl.select_unit(u.id); hud.refresh(true)
	ok(hud.unit_whose.text.contains(ctl.partner_name(u.owner >> 1)) and hud.unit_whose.text.contains(Coop.text_hex(u.owner >> 1)), at + ": an ally's unit says whose it is")
	ctl.select_unit(-1); hud.refresh(true)

# everyone's units in the fight's list and in the last round's
func stats(n: int) -> void:
	for px in SMALL:
		root.size = px[0]; s.set_access({"text": px[1]})
		var me := n - 1; var at := "%d players, %s, text %s" % [n, px[0], px[1]]
		start(n, me); fill(n); ctl.deselect(); await fight()
		var list = hud.damage
		for sd in ctl.st.sides: for b in sd.placed: b.dmgDone += 60000.0 + 100 * b.uid
		list._sorted = -list.SORT_EVERY; hud.refresh(true); await frames()
		var order: Array = [me] + range(n).filter(func(p): return p != me)
		ok(list.sides == order.map(func(p): return Players.FIRST + p) + [1], "%s: you first, then your teammates, the enemy last (%s)" % [at, list.sides])
		for i in n:
			var mine: Array = ctl.st.sides[2 * order[i]].placed.filter(func(b): return b.def.kind != "aura")
			ok(list.rows[i].size() == mini(3, mine.size()) and list.rows[i].all(func(r): return mine.any(func(b): return b.def.name == r.key)), "%s: player %d's best units" % [at, order[i] + 1])
			ok(is_equal_approx(list.totals[i], mine.reduce(func(t, b): return t + b.round_counts()[0], 0.0)), at + ": and what all of theirs did")
			ok(list.rows[i].is_empty() or list._tip(list.rows[i][0]).contains(ctl.partner_name(order[i])) == (i > 0), at + ": a row says whose it is, but not that it's yours")
		ok(list.rows[n].size() > 0, at + ": the enemy's too")
		ok(absf(list.parts.reduce(func(t, q): return t + q[0], 0.0) - list.army[0]) < 0.01, at + ": the players' parts of the bar make up the team's")
		inside(list, at)
		ok(hud.mid_panel.get_global_rect().encloses(list.get_global_rect()) and root.get_visible_rect().encloses(hud.mid_panel.get_global_rect()), at + ": the plate holds it")
		var f: Font = load("res://godot/battle_ui/ui_skin.gd").font("bold")
		var box: float = minf(list._line_h(), 40.0)
		ok(list._column(0).y > box + f.get_string_size("99,999", HORIZONTAL_ALIGNMENT_LEFT, -1, list._name_px()).x, "%s: a face and a number fit a column (%.0f)" % [at, list._column(0).y])
		# while building
		Ctl.last_open = true
		while ctl.st.phase == "combat": Sim.tick(ctl.st, Sim.C("dt"))
		ctl.st.phase = "build"; ctl.st.round = maxi(4, ctl.st.round); ctl._check_phase()
		for sd in ctl.st.sides: for b in ctl.fought[sd.idx]: b.dmgDone = b.was[0] + b.over + 50.0
		hud.refresh(true); await frames(4)
		var last = hud.box.last_list
		ok(last.is_visible_in_tree() and last.rows.size() == n + 1 and last.rows.all(func(q): return q.size() > 0), "%s: everyone is in the last round's list (%s)" % [at, last.rows.map(func(q): return q.size())])
		inside(last, at + ", last round")
		var R: Rect2 = hud.box.last_pop.get_global_rect()
		ok(root.get_visible_rect().encloses(R), "%s: it is on the screen (%s)" % [at, R])
		for c in [hud.map_panel, hud.bonuses, hud.command("LastRound"), hud.quit_btn]: ok(not R.grow(-1).intersects(c.get_global_rect()), "%s: clear of %s" % [at, c.name])
	root.size = Vector2i(1280, 800); s.set_access({})

func inside(list, at: String) -> void:
	var h: Array = list._hits.filter(func(x): return x.visible)
	for i in h.size():
		ok(Rect2(Vector2.ZERO, list.size).grow(1.0).encloses(h[i].get_rect()), "%s: a row sticks out (%s in %s)" % [at, h[i].get_rect(), list.size])
		for j in i: ok(not h[i].get_rect().grow(-1).intersects(h[j].get_rect()), at + ": rows don't overlap")

# after the battle: a button for each player, and that player's list
func report(n: int) -> void:
	start(n, 1); fill(n); await fight()
	for sd in ctl.st.sides: for b in sd.placed: b.dmgDone += 100.0
	ctl.st.phase = "over"; ctl.st.winner = 0
	var rep = load("res://godot/battle_ui/battle_report.gd").new(); hud.root.add_child(rep); rep.open(ctl, false); await frames()
	var tabs: Array = rep.find_child("Players", true, false).get_children()
	ok(tabs.map(func(b): return b.text) == ["You"] + range(n).filter(func(p): return p != 1).map(func(p): return ctl.partner_name(p)), "%d players, report: a button for everyone, you first" % n)
	for p in n:
		rep.find_child("Player%d" % p, true, false).pressed.emit(); await frames()
		var said: Array = rep.find_child("ReportDamage", true, false).find_children("Row*", "Control", true, false).map(func(x): return str(x.get_meta("text")))
		for b in ctl.st.sides[2 * p].placed: ok(said.any(func(t): return t.contains(b.def.name)), "%d players, report: %s of player %d" % [n, b.def.name, p + 1])
		ok(rep.find_children("Scroll", "", false, false).size() == 1 and rep.shown == p, "one scroll at a time")
	ok(root.gui_get_focus_owner() == rep.find_child("Player%d" % (n - 1), true, false), "the focus stays on the button pressed")
	rep.free()

# The Sundered Field: the bar is your own strip's, in your colour, and your allies' numbers are there all the same
func strips() -> void:
	start(2, 1); fill(2); await fight()
	ctl.st["strips"] = 2; hud.damage.refresh(ctl, s.shots, false)
	ok(hud.damage.sides.size() == 3 and hud.damage.rows[1].size() > 0, "on strips: your ally's units too")
	ok(is_zero_approx(hud.damage.parts[1][0]) and is_equal_approx(hud.damage.parts[0][0], hud.damage.army[0]), "but only your own life in the bar")
