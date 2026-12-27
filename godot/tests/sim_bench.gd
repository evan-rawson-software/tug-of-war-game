# A speed benchmark for godot/sim/sim.gd: plays big scripted battles and prints the time per combat tick.
# Two kinds of battle, so both shapes of a big fight are measured:
# - "build": the scripted battles of scripted.gd, but both sides get a lot of extra gold and the whole grid every build
#   phase, and towers that hold out, so the lane fills with hundreds of units (often one side's army piles up).
# - "clash": two even armies of about 150 units each, topped up every round from each side's spawner units, meeting
#   in the middle of the lane.
# The battles are deterministic, so the fingerprint printed for each must stay the same when the sim is optimised
# (a cheap extra check on fights much larger than those).
# Run: godot --headless --path . -s godot/tests/sim_bench.gd -- [first seed] [count] [rounds]
#   (defaults 3 2 12: about 9,600 "build" ticks with up to about 340 units, and 2 x 2,400 "clash" ticks)
extends SceneTree

const Sim := preload("res://godot/sim/sim.gd")
const EnemyAi := preload("res://godot/sim/enemy_ai.gd")
const GD := preload("res://godot/sim/game_data.gd")
const PT := preload("res://godot/tests/scripted.gd")

var big_ticks := 0
var big_us := 0
var unit_ticks := 0

func timed_tick(st: Dictionary) -> int:
	var n: int = st.units.size()
	var t0 = Time.get_ticks_usec()
	Sim.tick(st, float(GD.CFG.dt))
	var us = Time.get_ticks_usec() - t0
	if n >= 200:
		big_ticks += 1; big_us += us; unit_ticks += n
	return us

func build_battle(seed_value: int, rounds: int) -> Array:
	var sc = PT.scenario(seed_value)
	var st = Sim.newBattle(sc.pool, Sim.rollEnemy(seed_value), sc.opts)
	# towers that hold out, so armies pile up over the rounds instead of one side winning early
	for side in st.sides:
		side.towerHp = 1e7; side.towerMaxHp = 1e7
	var peak = 0
	var ticks = 0
	var us = 0
	while st.phase != "over" and st.round <= rounds:
		# and the whole grid open from the start
		for side in st.sides:
			Sim.setUnlocked(side, 20)
		# big armies: extra gold for both sides, then the scripted player and the enemy AI build with it
		st.sides[0].gold += 15000.0
		PT.bot(st, sc.r, sc.pool)
		st.sides[1].gold += 15000.0
		EnemyAi.aiBuildOne(st, 1)
		Sim.startRound(st)
		while st.phase == "combat":
			peak = maxi(peak, st.units.size())
			us += timed_tick(st)
			ticks += 1
	print("build seed %d: %d rounds, %d ticks, peak %d units, %.2f ms/tick, fp %s" % [seed_value, st.round, ticks, peak, us / 1000.0 / maxi(1, ticks), PT.fp(st)])
	return [ticks, us]

# a unit spec for makeUnit, from a spawner's unit (as effectiveSpec would give at level 1 with nothing around it)
static func spec_of(def: Dictionary) -> Dictionary:
	var u: Dictionary = def.unit
	return {"name": u.name, "n": float(u.n), "hp": float(u.hp), "dmg": float(u.dmg), "ivl": float(u.ivl), "rng": float(u.rng),
		"spd": float(u.spd), "kind": u.kind, "dt": u.dt, "at": u.at, "traits": u.traits.duplicate(), "sup": []}

func clash_battle(seed_value: int, ticks_wanted: int) -> Array:
	var sc = PT.scenario(seed_value)
	var enemy = Sim.rollEnemy(seed_value)
	var st = Sim.newBattle(sc.pool, enemy, sc.opts)
	for side in st.sides:
		side.towerHp = 1e7; side.towerMaxHp = 1e7
	var r = PT.Lcg.new(seed_value * 31 + 7)
	var pools = [[], []]
	for id in sc.pool:
		if GD.DEF[id].kind == "spawner": pools[0].append(GD.DEF[id])
	for id in enemy.pool:
		if GD.DEF[id].kind == "spawner": pools[1].append(GD.DEF[id])
	var L = float(GD.CFG.laneLen)
	var peak = 0
	var ticks = 0
	var us = 0
	while ticks < ticks_wanted and st.phase != "over":
		Sim.startRound(st)
		# top each army up to 150 units, spread over its own half of the lane
		for si in 2:
			var have = 0
			for u in st.units:
				if u.side == si: have += 1
			while have < 150 and pools[si].size():
				var def: Dictionary = pools[si][int(floorf(r.next() * pools[si].size()))]
				var pos: float = 2 + r.next() * 40 if si == 0 else L - 2 - r.next() * 40
				Sim.makeUnit(st, si, spec_of(def), pos, 0, def.faction, def.element, false)
				have += 1
		while st.phase == "combat" and ticks < ticks_wanted:
			peak = maxi(peak, st.units.size())
			us += timed_tick(st)
			ticks += 1
	print("clash seed %d: %d ticks, peak %d units, %.2f ms/tick, fp %s" % [seed_value, ticks, peak, us / 1000.0 / maxi(1, ticks), PT.fp(st)])
	return [ticks, us]

func _init() -> void:
	GD.ensure()
	var args = OS.get_cmdline_user_args()
	var first = int(args[0]) if args.size() > 0 else 3
	var count = int(args[1]) if args.size() > 1 else 2
	var rounds = int(args[2]) if args.size() > 2 else 12
	var tot = [0, 0, 0, 0]
	for seed_value in range(first, first + count):
		var a = build_battle(seed_value, rounds)
		tot[0] += a[0]; tot[1] += a[1]
	for seed_value in range(first, first + count):
		var a = clash_battle(seed_value, 2400)
		tot[2] += a[0]; tot[3] += a[1]
	print("build ticks: %d, %.2f ms/tick" % [tot[0], tot[1] / 1000.0 / maxi(1, tot[0])])
	print("clash ticks: %d, %.2f ms/tick" % [tot[2], tot[3] / 1000.0 / maxi(1, tot[2])])
	print("all ticks with 200+ units: %d (avg %d units), %.2f ms/tick" % [big_ticks, unit_ticks / maxi(1, big_ticks), big_us / 1000.0 / maxi(1, big_ticks)])
	quit()
