# The signs of the big bonuses (godot/battle_ui/bonus_signs.gd): every bonus at 6 that works in a fight counts what it does, and counting
# changes nothing; the signs come one at a time and seldom enough at every speed, with several sixes at once too; the numbers are right;
# yours, a teammate's and the enemy's each in their place, on the screen, none over another; the glow goes out again.
# Run: godot --headless --path . -s godot/battle_ui/tests/bonus_signs_test.gd
extends "res://godot/tests/test.gd"

const Screen_ := preload("res://godot/battle_ui/battle_screen.tscn")
const Ctl := preload("res://godot/battle_ui/battle_controller.gd")
const Signs := preload("res://godot/battle_ui/bonus_signs.gd")
const Shots := preload("res://godot/battle_ui/tools/bonus_shots.gd")
const Session := preload("res://godot/net/coop_session.gd")

var s
var ctl
var signs
var seen := []       # every sign that came up: [real time, battle time, sign]
var now := 0.0

var _bases := {}
# a battle that goes on, in which side 0 has six of each of these and the enemy of those
func battle(tags: Array, foes: Array, more := [], rules := {}, mates := []) -> Dictionary:
	var setup: Dictionary = Ctl.sample_setup(7).duplicate(true)
	setup.opts.player.rules = rules
	if mates.size(): setup.opts["coop"] = range(mates.size()).map(func(k): return {"ids": ["o_fire", "u_earth"], "enemy": Sim.rollEnemy(31 + k), "player": {}, "foe": {}})
	var st := Sim.newBattle(setup.playerIds, setup.enemy, setup.opts)
	for x in st.sides:
		for at in GD.UNLOCK_ORDER: x.unlocked[at] = true
		x.towerHp *= 100.0; x.towerMaxHp *= 100.0
		var want: Array = foes if x.team == 1 else (tags if x.idx == 0 else mates[x.idx / 2 - 1])
		var key := str([want, x.team, more if x.idx == 0 else []])
		if _bases.has(key): Sim.setBase(st, x.idx, {"b": _bases[key]})
		else: _bases[key] = Shots.base_of(st, x.idx, want, 3 + x.team, more if x.idx == 0 else [], 90)
	return st

func fight(st: Dictionary, rounds := 1) -> void:
	for i in rounds:
		Sim.startRound(st)
		while st.phase == "combat": Sim.tick(st, Sim.C("dt"))

# ---------- what is counted ----------
func counted() -> void:
	for t in GD.FACTIONS + GD.ELEMENTS: ok(Signs.SIGNS.has(t) != (t == "Dwarves"), "%s at 6 has a sign, but for the one that works while you build" % t)
	var every := {"Orcs": 3, "Demons": 3, "Beastkin": 3, "Automata": 2}
	for t in every:
		var st := battle([t], ["Humans"])
		ok(st.sides[0].lv(t) == 6, "six %s stand" % t)
		for r in range(1, 5):
			var had: int = st.units.size()
			Sim.startRound(st)
			ok(st.sides[0].big.has(t) == (r % every[t] == 0), "%s goes off every %d rounds: round %d" % [t, every[t], r])
			if t == "Orcs" and r == 3: ok(st.sides[0].big.Orcs == st.sides[0].placed.filter(func(b): return b.def.kind == "spawner").size(), "War Drums: one more for each building that spawns (%s, %d units in all)" % [st.sides[0].big, st.units.size() - had])
			while st.phase == "combat": Sim.tick(st, Sim.C("dt"))
	for t in ["Storm", "Fire", "Elves", "Shadow", "Frost", "Light", "Earth", "Humans", "Undead"]:
		var st := battle([t], ["Undead" if t != "Undead" else "Humans"])
		var got := 0.0
		for r in 8 if t == "Fire" else 4:   # (Fire's goes off when a unit falls to Wildfire, a few rounds in)
			fight(st)
			got += st.sides[0].big.get(t, 0.0)
			var most: float = st.sides[1].taken.values().reduce(func(a, b): return a + b, 0.0)
			if t in ["Storm", "Fire", "Elves", "Shadow"]: ok(got <= most, "%s: no more damage than the enemy took (%.0f, %.0f)" % [t, got, most])
		ok(got > 0.0, "%s at 6 counts what it does (%.0f)" % [t, got])
	var four := battle([], ["Humans"], ["o_fire", "o_earth", "o_frost", "o_storm"])
	fight(four, 3)
	ok(four.sides[0].lv("Orcs") == 4 and four.sides[0].big.is_empty(), "four of a kind have none")
	var st := battle(["Undead"], ["Humans"], ["q_lantern"]); fight(st, 4)
	ok(st.sides[0].big.get("q_lantern", 0.0) > 0, "Widow's Lantern counts who comes back")
	st = battle([], ["Humans"], ["q_beggar", "o_earth", "h_fire", "d_fire"]); fight(st, 1); Sim.startRound(st)
	ok(st.sides[0].big.get("q_beggar", 0.0) == st.sides[0].placed.filter(func(b): return b.def.rarity == "Bronze" and b.def.kind == "spawner").size(), "The Beggar King's Hall: one more for each Bronze building (%s)" % st.sides[0].big)
	for id in Signs.SIGNS: ok(Signs.title(id) != "", id + " has a name")
	# nothing in the battle reads it
	var a := battle(["Storm", "Orcs"], ["Undead"]); var b := battle(["Storm", "Orcs"], ["Undead"])
	for r in 3:
		Sim.startRound(a); Sim.startRound(b)
		while a.phase == "combat":
			Sim.tick(a, Sim.C("dt")); Sim.tick(b, Sim.C("dt"))
			for x in b.sides: x.big = {}
	ok(Session.battle_hash(a) == Session.battle_hash(b), "the counts change nothing in the battle")

# ---------- on the screen ----------
func up(st: Dictionary, me := 0) -> void:
	ctl.me = me
	ctl.st = st
	s.view.show_battle(st)
	s._lay_bases()
	for b in s.boards: b.start_over()
	s.hud.start_battle(); signs = s.hud.signs
	if not signs.struck.is_connected(_saw): signs.struck.connect(_saw)
	seen.clear(); now = 0.0
	ctl._last_phase = st.phase

func _saw(x: Dictionary) -> void: seen.append([now, ctl.st.time, x])

# a fight at this speed, frame by frame, as the battle screen goes through it
func watch(rounds: int, speed: int) -> void:
	var acc := 0.0
	for r in rounds:
		Sim.startRound(ctl.st); s.hud.refresh()
		while ctl.st.phase == "combat":
			now += 0.05; acc += 0.05 * speed
			while acc >= 0.05 and ctl.st.phase == "combat": Sim.tick(ctl.st, 0.05); acc -= 0.05
			signs.step(0.05)
			placed()
		s.hud.refresh()
		for i in 60: now += 0.05; signs.step(0.05)      # and a little building

func placed() -> void:
	var on := Rect2(Vector2.ZERO, s.hud.root.size)
	for x in signs.live:
		var at: Vector2 = signs.place(x)
		if not on.grow(-4).has_point(at): ok(false, "%s stands on the screen (%s)" % [x.key, at])
		for y in signs.live:
			if is_same(x, y): break
			var d: Vector2 = (signs.place(y) - at).abs()
			if maxf(d.x, d.y) < signs._px(x) * 0.95: ok(false, "%s and %s stand apart (%s)" % [x.key, y.key, d])

func pace(what: String, secs: float) -> void:
	var last := -1e9
	var by := {}
	for x in seen:
		ok(x[0] - last >= Signs.PAUSE - 0.06, "%s: one after another (%.2f s)" % [what, x[0] - last])
		last = x[0]
		var id := "%d %s" % [x[2].side, x[2].key]
		if x[2].sum:
			if by.has(id): ok(x[0] - by[id][0] >= Signs.AGAIN - 0.06 and x[1] - by[id][1] >= Signs.AGAIN - 0.3, "%s: %s again only after a while" % [what, id])
			by[id] = x
	print("%s: %d signs in %.0f s: %s" % [what, seen.size(), secs, seen.map(func(x): return x[2].text)])

func run() -> bool:
	var t0 := Time.get_ticks_msec()
	counted(); print("counted ", Time.get_ticks_msec() - t0)
	s = Screen_.instantiate(); root.add_child(s); await process_frame; ctl = s.ctl
	s.start(Ctl.sample_setup(7), {}); s.set_process(false); s.view.auto_draw = false
	await process_frame
	for px in [Vector2i(1280, 800), Vector2i(1600, 900)]:
		root.size = px; await process_frame; await process_frame
		for speed in [1, 4] if px.x == 1280 else [2]:
			up(battle(["Storm", "Orcs"], ["Undead"], ["q_beggar"])); await process_frame
			var from := now
			watch(6, speed)
			var what := "%dx%d ×%d" % [px.x, px.y, speed]
			pace(what, now - from)
			var mine := seen.filter(func(x): return x[2].mine)
			ok(mine.filter(func(x): return x[2].key == "Orcs").size() == 2, what + ": War Drums in rounds 3 and 6")
			ok(mine.filter(func(x): return x[2].key == "q_beggar").size() == 3, what + ": the Hall in rounds 2, 4 and 6")
			ok(mine.any(func(x): return x[2].key == "Storm"), what + ": Thunderhead shows")
			for k in ["Orcs", "Storm", "q_beggar"]: ok(mine.filter(func(x): return x[2].key == k and x[2].name != "").size() == 1, "%s: %s says its name once a battle" % [what, k])
			ok(seen.all(func(x): return x[2].mine or x[2].name == ""), what + ": nobody else's says it")
			for x in mine.filter(func(x): return x[2].key == "Orcs"): ok(x[2].uids.size() >= 5, "the Orc buildings are behind it (%d)" % x[2].uids.size())
	# many at once
	up(battle(["Storm", "Fire", "Orcs"], ["Undead", "Light"])); watch(4, 1); pace("five sixes", now)
	ok(seen.size() <= now / 3.0, "still calm with many: %d in %.0f s" % [seen.size(), now])
	# the numbers: a running one shows the sum so far
	up(battle(["Storm"], ["Undead"])); Sim.startRound(ctl.st)
	while seen.is_empty() and ctl.st.phase == "combat": Sim.tick(ctl.st, 0.05); signs.step(0.05)
	ok(seen.size() == 1 and seen[0][2].text == CT_whole(ctl.st.sides[0].big.Storm) and ctl.st.t < 3.2, "the first bolt shows at once")
	# taken up again in the middle of a round: nothing old
	up(ctl.st); signs.step(0.05); signs.step(0.05)
	ok(seen.is_empty(), "what went off before a battle is taken up again isn't shown")
	fight(ctl.st); up(ctl.st); signs.step(0.05)
	ok(seen.is_empty(), "nor what went off in the last round")
	watch(1, 1)
	var bolts := seen.filter(func(x): return x[2].mine)   # (the enemy's Bone Colossus may rise first)
	ok(bolts.size() and bolts[0][2].key == "Storm", "and the next round's shows from its first bolt (%s)" % [seen.map(func(x): return x[2].text)])
	ctl.st.phase = "over"; signs.step(0.05); ok(signs.live.is_empty() and not signs.visible, "none over the ending")
	# the glow, and out again; with Calm effects none
	var b = s.board
	var uids: Array = ctl.side().placed.map(func(x): return x.uid)
	b.strike(uids, Color.ORANGE)
	ok(lit(b) == uids.size() and uids.size() > 5, "the buildings glow (%d of %d)" % [lit(b), uids.size()])
	b.strike(uids.slice(0, 2), Color.RED)
	ok(lit(b) == 2, "another sign takes over")
	b._process(b.STRIKE + 0.1)
	ok(lit(b) == 0, "and it goes out")
	b.calm = true; b.strike(uids, Color.ORANGE); ok(lit(b) == 0, "Calm effects: no glow"); b.calm = false
	# a team: yours, Sam's and the enemy's, each once
	ctl.coop_names = ["Evan", "Sam"]
	for me in [0, 2]:
		up(battle(["Orcs"], ["Undead"], [], {}, [["Orcs"]]), me); await process_frame; await process_frame
		watch(3, 1); pace("co-op, player %d" % (me / 2 + 1), now)
		var drums := seen.filter(func(x): return x[2].key == "Orcs")
		ok(drums.size() == 2 and drums.filter(func(x): return x[2].mine).size() == 1 and drums[0][2].mine and drums[0][2].side == me, "War Drums of both: yours first, each once (%s)" % [drums.map(func(x): return x[2].side)])
		ok(seen.any(func(x): return x[2].foe and x[2].key == "Undead"), "the enemy's Bone Colossus shows")
		var theirs: Array = seen.filter(func(x): return x[2].foe)
		var gold: Rect2 = s.hud.foe_gold.get_global_rect()
		ok(theirs.size() > 0 and theirs.all(func(x): return s.hud.signs.place(x[2]).y - s.hud.signs._px(x[2]) / 2.0 >= gold.end.y), "under the enemy's gold and income, not on them")
	return true

func CT_whole(x: float) -> String: return Signs.CT.whole(x)

func lit(b) -> int:
	return b.models.values().filter(func(r): return Signs_picking._parts(r.node).any(func(m): return m.material_overlay != null)).size()
const Signs_picking := preload("res://godot/battle_ui/picking.gd")
