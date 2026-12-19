# A speed benchmark for godot/sim/sim.gd: plays a few big scripted battles and prints the time per combat tick.
# Both sides get a lot of extra gold and the whole grid every build phase, and towers that hold out, so the lane fills
# with hundreds of units.
# The battles are deterministic, so the fingerprint printed for each must stay the same when the sim is optimised
# (a cheap extra check on fights much larger than the parity battles).
# Run: godot --headless --path . -s godot/tests/sim_bench.gd -- [first seed] [count] [rounds]   (defaults 3 2 12: about 9,600 ticks, up to about 340 units)
extends SceneTree

const Sim := preload("res://godot/sim/sim.gd")
const GD := preload("res://godot/sim/game_data.gd")
const PT := preload("res://godot/tests/parity_trace.gd")

func _init() -> void:
	GD.ensure()
	var args = OS.get_cmdline_user_args()
	var first = int(args[0]) if args.size() > 0 else 3
	var count = int(args[1]) if args.size() > 1 else 2
	var rounds = int(args[2]) if args.size() > 2 else 12
	var all_ticks = 0
	var all_us = 0
	var big_ticks = 0
	var big_us = 0
	var unit_ticks = 0
	for seed_value in range(first, first + count):
		var sc = PT.scenario(seed_value)
		var st = Sim.newBattle(sc.pool, Sim.rollEnemy(seed_value), sc.opts)
		# towers that hold out, so armies pile up over the rounds instead of one side winning early
		for side in st.sides:
			side.towerHp = 1e7; side.towerMaxHp = 1e7
		var peak = 0
		var ticks = 0
		var us = 0
		while st.phase != "over" and st.round <= rounds:
			# big armies: extra gold for both sides, then the scripted player and the enemy AI build with it
			# and the whole grid open from the start
			for side in st.sides:
				Sim.setUnlocked(side, 20)
			st.sides[0].gold += 1500.0
			PT.bot(st, sc.r, sc.pool)
			st.sides[1].gold += 1500.0
			Sim.aiBuildOne(st, 1)
			Sim.startRound(st)
			while st.phase == "combat":
				var n = st.units.size()
				var t0 = Time.get_ticks_usec()
				Sim.tick(st, float(GD.CFG.dt))
				var t1 = Time.get_ticks_usec() - t0
				ticks += 1; us += t1
				peak = maxi(peak, n)
				if n >= 200:
					big_ticks += 1; big_us += t1; unit_ticks += n
		all_ticks += ticks; all_us += us
		print("seed %d: %d rounds, %d ticks, peak %d units, %.2f ms/tick, fp %s" % [seed_value, st.round, ticks, peak, us / 1000.0 / maxi(1, ticks), PT.fp(st)])
	print("all ticks: %d, %.2f ms/tick" % [all_ticks, all_us / 1000.0 / maxi(1, all_ticks)])
	print("ticks with 200+ units: %d (avg %d units), %.2f ms/tick" % [big_ticks, unit_ticks / maxi(1, big_ticks), big_us / 1000.0 / maxi(1, big_ticks)])
	quit()
