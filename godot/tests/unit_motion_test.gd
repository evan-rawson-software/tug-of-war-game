# Units never teleport, in the rules or on the screen (Evan, 2026-12-21: "I notice sometimes my units teleport
# backwards"). First the rules, then the drawing:
# 1. In every tick a unit moves no farther than its own speed allows, except by the displacements the rules intend (Set
#    spears' knockback, an assassin's step to the back line, bodies pushing each other apart), a dive happens once, and a Frostwing with nobody
#    to fight flies on in every tick (2027-01-01: "I dont want them sitting still waiting for other units to move towards the enemy tower").
# 2. battle_units.gd drawn at 60 frames a second, at 1x, 2x and 4x speed and with pauses: no unit's place ever pops (even
#    those intended displacements are slid), none is drawn going back while the battle moves it forward, and a unit that
#    stands still in the rules ends up drawn where the rules have it.
# 3. A battle scene that goes takes every model it made with it.
# Run: godot --headless --path . -s godot/tests/unit_motion_test.gd -- [battles] [drawn battles]
extends SceneTree

const Sim := preload("res://godot/sim/sim.gd")
const GD := preload("res://godot/sim/game_data.gd")
const PT := preload("res://godot/tests/scripted.gd")
const L := preload("res://godot/battle/battle_lane.gd")
const Units := preload("res://godot/battle/battle_units.gd")
const DIVERS := ["e_frost", "b_storm"]   # and a flyer that doesn't dive
# the most a unit may be drawn moving in one frame beyond its own speed, in lane metres: a slide's first frame takes
# about a fifth of a knockback or a shove (more at 2x and 4x). 0.25 until 2026-12-25: in a crowd several bodies can shove one
# unit in the same tick, 1.3 m at most in 24 battles, which is a first step of 0.26
const POP := 0.3

var bad := {}
var count := {"drags": 0, "dives": 0, "onward": 0, "knocks": 0, "steps": 0, "ticks": 0, "frames": 0}
var worst := 0.0

func fail(what: String, name: String, where: String, by: float) -> void:
	var b: Dictionary = bad.get_or_add("%s, %s" % [what, name], {"n": 0, "max": 0.0, "first": where})
	b.n += 1; b.max = maxf(b.max, by)

func battle(seed_value: int) -> Array:
	var sc = PT.scenario(seed_value)
	var spawners = (GD.BUILDINGS + GD.COMMANDER_BUILDINGS + GD.UNIQUE_BUILDINGS).filter(func(b): return b.kind == "spawner")
	var pool: Array = []
	for id in [DIVERS[seed_value % 2], spawners[seed_value % spawners.size()].id] + Array(sc.pool):
		if not id in pool and pool.size() < 6: pool.append(id)
	return [Sim.newBattle(pool, Sim.rollEnemy(seed_value), sc.opts), sc, pool]

# a Frostwing that nothing holds and that has nobody to fight, not at the enemy tower or the sleeping giant yet
func loose(st: Dictionary, u) -> bool:
	return not u.dead and u.flying and u.trBackline and u.tg == null and u.wait == null and maxf(maxf(u.frozenT, u.stunT), maxf(u.riseT, u.dragT)) <= 0 \
		and absf((u.wall if u.wall >= 0 else Sim.enemyTowerPos(st, u.side)) - u.pos) > u.rng

func rules(seed_value: int) -> void:
	var b := battle(seed_value)
	var st: Dictionary = b[0]
	var dt := float(GD.CFG.dt)
	var knock := float(GD.CFG.spearsKnock)
	var dived := {}
	while st.phase != "over" and st.round < 9:
		PT.bot(st, b[1].r, b[2]); Sim.startRound(st)
		while st.phase == "combat":
			var was := {}
			for u in st.units:
				u.rad = 1e-9   # bodies almost without width don't push, so what is left is the unit's own move
				was[u.id] = [u.pos, u.lat, loose(st, u), u.dugT > 0, u.dragT > 0]
			var old: Array = st.fx.duplicate()
			Sim.tick(st, dt)
			count.ticks += 1
			var where := "battle %d, round %d, %.2f s" % [seed_value, st.round, st.t]
			var spears := []
			var steps := {}   # Shadowstep and Cold ambush: there at once, and drawn as a shadow that slides over
			for f in st.fx:
				if f.k != "ab" or old.any(func(o): return is_same(o, f)): continue
				if f.a == "spears": spears.append(f)
				if f.a == "blink": steps[f.id] = true
				if f.a == "dive":
					count.dives += 1
					if dived.has(f.id): fail("dives a second time", f.a, where, 0)
					dived[f.id] = true
			for u in st.units:
				var w = was.get(u.id)
				if w == null: continue
				var own: float = u.spd * float(GD.CFG.stampedeMult) * dt + 1e-6
				var dp: float = (u.pos - w[0]) * (1 if u.side == 0 else -1)
				var dl: float = u.lat - w[1]
				if w[2] and loose(st, u):
					count.onward += 1
					if dp <= 0 and not (u.alone and dp < 0): fail("doesn't fly on", u.name, where, -dp)   # the last of its army turns back for who is past it
				var d := sqrt(dp * dp + dl * dl)
				if d <= own + 0.012: continue   # two on exactly the same spot (a goblin flung onto another) are set a centimetre apart
				if steps.has(u.id): count.steps += 1; continue
				if w[3] and dp > 0: continue   # Tunnel: carried forward under the ground, unseen
				if w[4] and u.dragged == st.round:   # Chain hook: dragged along, in even steps (and with a Lancer who is thrown back himself)
					if d > (float(GD.CFG.hookR) + 8.0) / float(GD.CFG.hookTime) * dt + knock: fail("dragged too fast", u.name, where, d)
					count.drags += 1
					continue
				var hits: int = spears.filter(func(f): return f.s != u.side and absf(f.b.pos - u.pos) <= own + knock).size()
				if hits and dp < 0 and d <= own + hits * knock:
					count.knocks += 1
					continue
				fail("jumps back" if dp < 0 else "jumps forward", u.name, where, d)

# the battle as the game draws it: battle_controller.gd's clock and battle_view.gd's draw(), without the rest of the scene
func drawing(seed_value: int, view) -> void:
	var b := battle(seed_value)
	var st: Dictionary = b[0]
	var dt := float(GD.CFG.dt)
	var frame := 1.0 / 60.0
	var speed: int = [1, 2, 4][seed_value % 3]
	var rng := RandomNumberGenerator.new(); rng.seed = seed_value
	var clock := -1.0
	var vclock := -1.0
	view.clear()
	while st.phase != "over" and st.round < 7:
		PT.bot(st, b[1].r, b[2]); Sim.startRound(st)
		var acc := 0.0
		var pause := 0
		var hauled := {}   # when each unit was last on a Chain hook
		while st.phase == "combat":
			var alpha := 1.0
			if pause > 0: pause -= 1
			else:
				if rng.randf() < 0.01: pause = 5
				acc += frame * speed
				while acc >= dt and st.phase == "combat":
					Sim.tick(st, dt); acc -= dt
				if st.phase != "combat": acc = 0.0
				alpha = clampf(acc / dt, 0.0, 1.0)
			var c: float = st.round * 1000.0 + st.t
			var ticked := c != clock
			clock = c
			var vc := c - (1.0 - alpha) * L.DT
			var sdt := 0.0 if vclock < 0 else clampf(vc - vclock, 0.0, 0.5)
			vclock = vc
			var was := {}
			for r in view.recs.values(): was[r.id] = [r.x, r.z, r.u.pos, r.age, r.u.dugT > 0]
			var pos0 := {}
			view.update(st, sdt, alpha, ticked)
			count.frames += 1
			var where := "drawn battle %d at %dx, round %d, %.2f s" % [seed_value, speed, st.round, st.t]
			for r in view.recs.values():
				var w = was.get(r.id)
				if w == null or r.dying >= 0 or r.age < 0.3: continue   # still popping in: a crowd sent out together spreads
				var dx: float = (r.x - w[0]) / L.SX * (1 if r.side == 0 else -1)
				var dz: float = (r.z - w[1]) / L.SZ
				var d: float = sqrt(dx * dx + dz * dz) - r.u.spd * float(GD.CFG.stampedeMult) * maxf(frame * speed, dt)
				if (r.u.dugT > 0 or w[4]) and dx > -0.05: continue
				if r.u.dragOn: hauled[r.id] = st.t
				for f in st.fx: if f.k == "ab" and f.a == "blink" and f.id == r.id: hauled[r.id] = st.t + 0.4   # a shadow, sliding over
				if st.t - hauled.get(r.id, -9.0) < dt * 2.1 + frame * speed: continue   # Chain hook: it goes a metre and a half a tick, evenly
				worst = maxf(worst, d)
				if d > POP * speed: fail("drawn popping back" if dx < 0 else "drawn popping forward", r.u.name, where, d)
				if not ticked and dx < -0.02 and r.u.pos == w[2] and absf(r.x - L.wx(r.u.pos)) > absf(w[0] - L.wx(r.u.pos)) + 0.02:
					fail("drawn moving away from its place", r.u.name, where, -dx)

# one unit standing still is knocked back in one tick: drawn as a slide of several frames, and it settles where it is
func knocked(view) -> void:
	var st: Dictionary = battle(1)[0]
	st.phase = "combat"; st.t = 0.0
	var spec: Dictionary = GD.DEF["h_earth"].unit.duplicate(true)
	spec.merge({"traits": {}, "sup": [], "feed": null}, true)
	var u = Sim.makeUnit(st, 0, spec, 50.0, 0, "Humans", "Earth", false, 0.0)
	view.clear()
	var most := 0.0; var frames := 0
	for i in 60:
		var ticked := i % 3 == 0
		if ticked: st.t += L.DT
		if i == 30: u.pos -= float(GD.CFG.spearsKnock)
		var x: float = view.recs[u.id].x if i else L.wx(50.0)
		view.update(st, 1.0 / 60.0, (i % 3) / 3.0, ticked)
		var step: float = absf(view.recs[u.id].x - x) / L.SX
		most = maxf(most, step)
		if step > 0.02: frames += 1
	if most > 0.45 or frames < 6: fail("a knockback pops", u.name, "%d frames" % frames, most)
	if absf(view.recs[u.id].x - L.wx(u.pos)) > 0.01: fail("doesn't settle", u.name, "after a knockback", absf(view.recs[u.id].x - L.wx(u.pos)) / L.SX)
	st.units.clear()

func _init() -> void:
	_run.call_deferred()

func _run() -> void:
	GD.ensure()
	for k in GD.SUMMONS: GD.SUMMONS[k].rad = 1e-9   # a unit summoned half way through a tick must not push the others either
	var args := OS.get_cmdline_user_args()
	var n := int(args[0]) if args.size() > 0 else 8
	var m := int(args[1]) if args.size() > 1 else 4
	for s in range(1, n + 1): rules(s)
	var orphans := Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT)
	var view = Units.new()
	root.add_child(view)
	knocked(view)
	for s in range(1, m + 1): drawing(s, view)
	view.clear()
	var pooled := 0
	for k in view.kinds.values(): pooled += k.pool.size()
	view.free()
	await process_frame
	await process_frame   # a skeleton's own helper node goes at the end of the frame
	# a battle that ends takes its pooled models with it (critic pass 12: about 290 nodes a battle were left behind)
	var left := Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT) - orphans
	if left > 0 or pooled == 0: fail("left behind after a battle", "nodes", "%d models were pooled" % pooled, left)
	for k in bad: print("%s: %d times, up to %.1f m (first: %s)" % [k, bad[k].n, bad[k].max, bad[k].first])
	for k in ["dives", "onward", "knocks", "steps"]:
		if count[k] == 0 and n > 0: bad[k] = true; print("the battles never showed: ", k)
	if bad.is_empty():
		print("unit motion: %d battles, %d ticks, no teleports; %d dives; Frostwings flew on in all %d ticks with nobody to fight; %d knockbacks" % [n, count.ticks, count.dives, count.onward, count.knocks])
		print("drawing: %d battles, %d frames, no pops (largest step past a unit's own speed %.2f m)" % [m, count.frames, worst])
	else: print("unit motion: FAILED")
	quit(0 if bad.is_empty() else 1)
