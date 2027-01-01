# Plays whole co-op runs without a screen, to measure co-op's balance: a careful player (run_bot.gd) for each of the team, on the shared
# map of coop.gd, with real battles on the shared lane. sims.gd plays many of them with players=N. The same seed always plays the same run.
extends RefCounted

const GD := preload("res://godot/sim/game_data.gd")
const Sim := preload("res://godot/sim/sim.gd")
const EnemyAi := preload("res://godot/sim/enemy_ai.gd")
const Run := preload("res://godot/run/run.gd")
const Coop := preload("res://godot/run/coop.gd")
const Value := preload("res://godot/bots/value_bot.gd")
const RunBot := preload("res://godot/bots/run_bot.gd")

var coop: Dictionary
var team: Array = []     # a RunBot for each player
var recs: Array = []

# options.missing: this many of the players, the last ones, aren't there: the game plays for them (ally_ai.gd, and the enemy's brain in battle)
# one run; returns the host's record, as RunBot.play does. n = 1 plays alone under co-op's rules (no dare that changes the
# team's battle), to compare with
func play(seed_value: int, n: int, options := {}) -> Dictionary:
	var led: PackedStringArray = str(options.get("commander", "")).split(",")   # "hadrum,": the host's, then each teammate's, nobody where it is empty; one name is for all
	var lead := func(p): return led[p if led.size() > 1 and p < led.size() else 0]
	coop = Coop.newCoop(seed_value * 31337, range(n).map(func(i): return "P%d" % i), range(n).map(func(p): return lead.call(p) if lead.call(p) != "" else null), options.get("endless", false))
	for p in n:
		var b := RunBot.new(options.merged({"commander": lead.call(p)}, true))
		b.bot.me = 2 * p
		b.r = Value.Rand.new(seed_value + 1000003 * p)
		b.bot.path_rand = Value.Rand.new(seed_value + 77777 + 1000003 * p)
		b.run = coop.runs[p]
		b.run.relics.append_array(b.o.relics)
		team.append(b)
		recs.append(RunBot.new_record(seed_value))
	for p in range(n - int(options.get("missing", 0)), n): coop.away[p] = true
	var far: bool = options.get("endless", false) or options.get("go_on", false)
	for step in 5000 if not far else 200000:
		if options.get("go_on", false) and Coop.canGoOn(coop):
			for p in n: if not coop.away[p]: Coop.act(coop, p, "goOn", [true])
		if coop.phase == "over" or int(coop.get("loop", 1)) > int(options.get("loops", 30)): break
		if coop.phase == "battle":
			_battle()
			continue
		for p in n:
			if not coop.away[p]: _step(p)
		Coop.sync(coop)
	assert(coop.phase == "over" or far, "a co-op run never ended")
	return team[0].close_record(recs[0])

func _step(p: int) -> void:
	var b: RunBot = team[p]
	if coop.phase == "prep" and Coop._pact(b.run):   # all of theirs or nobody's
		if b.run.event.get("yes", false): return
		var yes := b.dare_worth(b.run.event.id) > 0
		recs[p].events.append([b.run.event.id, yes])
		Coop.act(coop, p, "eventChoose" if yes else "leave", [{"key": "yes"}] if yes else [])
	elif coop.phase == "prep" and b.at_stop(recs[p]): pass
	elif coop.phase in ["prep", "vote"] and b.run.phase == "map":
		if coop.votes[p] == null: Coop.act(coop, p, "vote", [b.way()])
	elif coop.phase == "loadout" and coop.ready[p] == null:
		var ok := Coop.act(coop, p, "ready", [b.run.pool.map(func(e): return e.key)])
		assert(ok, "a player could not ready up")

# as battle_controller.gd does it for a player who isn't there
static func _stand_in(st: Dictionary, si: int) -> void:
	var s = st.sides[si]
	if s.foe == null:
		s.foe = {"opening": Run.mirror({}, s.loadout).opening if s.loadout.any(func(d): return d.kind == "spawner") else []}
	EnemyAi.standIn(st, si)

func _battle() -> void:
	var setup: Dictionary = Coop.battleSetup(coop)
	var node: Dictionary = Run.node(coop.runs[0], coop.at)
	var st := Sim.newBattle(setup.playerIds, setup.enemy, setup.opts)
	var ids: Array = [setup.playerIds] + setup.opts.coop.map(func(x): return x.ids)
	var dt := float(GD.CFG.dt)
	var early := []        # the host's part of the team's army after each of the first rounds are bought
	var met := -1.0        # when the armies first met, in seconds of fighting
	while st.phase != "over" and st.round < 60:
		for p in team.size():
			if coop.away[p]: _stand_in(st, 2 * p)
			else: team[p].bot.build(st, ids[p])
		Sim.startRound(st)
		if st.round <= 12:
			var army := range(team.size()).map(func(p): return Sim.armyValue(st, 2 * p))
			early.append(snappedf(army[0] / maxf(1.0, army.reduce(func(a, x): return a + x, 0.0)), 0.001))
		while st.phase == "combat":
			for p in team.size(): if not coop.away[p]: team[p].bot.aim(st)
			for p in team.size(): if not coop.away[p]: team[p].bot.wave(st)
			Sim.tick(st, dt)
			if met < 0:
				var px: Sim.PosIndex = st.posIndex
				if px.front[1] - px.front[0] <= px.meetGap and px.front[0] > -1e8 and px.front[1] < 1e8: met = st.time
	var won := Value.won(st)
	var did := func(s): return Sim.owned(s).reduce(func(a, b): return a + b.dmgDone, 0.0)
	var share: float = did.call(st.sides[0]) / maxf(1.0, range(team.size()).reduce(func(a, p): return a + did.call(st.sides[2 * p]), 0.0))   # the host's part of the team's damage
	for p in team.size():
		recs[p].battles.append(team[p].sum_up(st, node, won, [], team[p].bot.carry_def(ids[p])))
		recs[p].aether[2] = maxi(recs[p].aether[2], st.sides[team[p].bot.me].counts.get("Aether", 0))
	recs[0].battles[-1].merge({"met": met, "time": st.time, "share": share, "early": early})
	Coop.finishBattle(coop, won)
	if not won and coop.phase == "over": recs[0].died = {"floor": int(node.floor), "type": node.type}
