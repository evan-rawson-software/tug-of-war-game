# A round is over once nothing is left on the lane (Sim.tick; Evan, 2026-12-25: "end the round early if everything is dead"). Every
# battle here is played twice, once by the clock alone (Sim.step), and both must come out the same: gold, rounds, towers, cooldowns.
extends "res://godot/tests/test.gd"

const Session := preload("res://godot/net/coop_session.gd")
const Echo := preload("res://godot/steam/echo_store.gd")

var dt := 0.05
var cut := 0        # rounds that ended before their time
var spared := 0.0    # seconds nobody had to watch

func run() -> bool:
	dt = float(GD.CFG.dt)
	_same()
	_still_going()
	_shots()
	_horn()
	_last_round()
	return true

func team(s: int, n: int, with := {}) -> Dictionary:
	var o := with.duplicate(true)
	if n > 1: o.coop = range(1, n).map(func(k): return {"ids": ["h_fire", "o_earth"], "enemy": Sim.rollEnemy(s + k)})
	return Sim.newBattle(["h_fire", "o_fire", "u_earth"], Sim.rollEnemy(s), o)

# plays one round; seconds until nothing was left to watch
func play(st: Dictionary, by_clock := false) -> float:
	Sim.startRound(st)
	var t := 0.0
	while st.phase == "combat":
		if by_clock: Sim.step(st, dt)
		else: Sim.tick(st, dt)
		t += dt
	return t

# all that a round leaves behind
func left(st: Dictionary) -> Array:
	return [Session.battle_hash(st), Echo.fingerprint(st), st.time, st.t, st.rng.next(), st.scorchT, st.tickN, st.snares.size(), st.rubble.map(func(q): return [q.pos, q.t]), Sim.roundsLeft(st), st.timeUp, st.burned,
		st.sides.map(func(s): return [s.gold, s.towerHp, s.towerCd, s.thunderT, s.lastIncome, s.hornAt, s.placed.size()]), st.units.map(func(u): return [u.id, u.pos, u.hp, u.cd])]

func _same() -> void:
	var kinds := {"solo": team.bind(1), "Split Lane": team.bind(1, {"twists": ["riven"]}), "Scorched Ground": team.bind(1, {"twists": ["scorch"]}), "the last boss": team.bind(1, {"enemy": {"rules": {"warlord": true}}}),
		"The Burning Hourglass": team.bind(1, {"player": {"rules": {"hourglass": 0.05}}}), "two players": team.bind(2, {}), "four players": team.bind(4, {}), "The Sundered Field": team.bind(3, {"sunder": true})}
	for name in kinds:
		var was := cut
		for s in ([7, 8] if name == "four players" else [5, 6]):   # seeds whose lanes are empty at times
			var a: Dictionary = (kinds[name] as Callable).call(s)
			var b: Dictionary = (kinds[name] as Callable).call(s)
			for st in [a, b]:   # towers nobody gets past: lanes are often empty
				for x in 2: st.sides[x].towerDmgBonus += 400.0
			while a.phase != "over" and a.round < 10:
				for st in [a, b]:
					for x in st.sides:
						if x.team == 0: Sim.aiBuildOne(st, x.idx)
				var n: int = a.round
				var secs := play(a)
				var full := play(b, true)
				ok(secs <= full + 1e-6, "%s: never longer" % name)
				if secs < full - dt / 2: cut += 1; spared += full - secs
				var l := [left(a), left(b)]
				ok(l[0] == l[1], "%s, seed %d: round %d leaves the same behind\n%s\n%s" % [name, s, n, l[0], l[1]])
				if l[0] != l[1]: break
		ok(cut > was, "%s: some round ended early" % name)
	print("%d rounds cut short, %.1f s each" % [cut, spared / maxi(1, cut)])

# an empty lane as a round begins, with nobody left to build
func lane(o := {}) -> Dictionary:
	var st := team(5, 1, o)
	for s in st.sides: s.loadout = []; s.gold = 0.0; s.placed = []; s.cells = {}; s.towerCd = 1e9   # the towers hold their fire
	Sim.startRound(st)
	return st

func put(st: Dictionary, id: String, side: int, pos: float) -> Sim.Unit:
	var u = Sim.makeUnit(st, side, GD.DEF[id].unit, pos, 0, null, null, false, 0.0)
	u.spd = 0.0
	return u

func wait(st: Dictionary, secs: float) -> void:
	for i in roundi(secs / dt): Sim.tick(st, dt)

# one unit left, on either side, standing still, hidden or under the ground: the round goes on to its end
func _still_going() -> void:
	var full := float(GD.CFG.roundTime)
	for side in 2:
		for how in ["", "cloaked", "dugT"]:
			var st := lane()
			var u := put(st, "h_frost", side, 60.0)
			if how == "cloaked": u.cloaked = true
			elif how == "dugT": u.dugT = 1e3
			wait(st, full - 1.0)
			ok(st.phase == "combat" and st.round == 1, "a unit of side %d is left %s: %.1f" % [side, how, st.t])
			wait(st, 1.0)
			ok(st.phase == "build" and st.round == 2, "until the time is up")
	# only flyers that wait for their army: nothing more can happen, and they stay where they are
	for both in [false, true]:
		var w := lane()
		put(w, "h_frost", 0, 60.0).dead = true   # the army they wait for
		put(w, "h_frost", 1, 60.0).dead = true
		var f := put(w, "o_storm", 0, 40.0)
		if both: put(w, "o_storm", 1, 80.0)
		wait(w, Sim.EMPTY_PAUSE + 3 * dt)
		ok(w.phase == "build" and w.round == 2 and f.pos == 40.0, "waiting flyers%s don't hold up the round: %s, %.1f" % [" of both sides" if both else "", w.phase, w.t])
	# it falls: the last one is seen to fall, then the round is over
	var st := lane()
	var u := put(st, "h_frost", 1, 60.0)
	wait(st, 5.0)
	u.dead = true
	wait(st, Sim.EMPTY_PAUSE - dt)
	ok(st.phase == "combat" and st.t < 7.0, "a moment to see it fall")
	wait(st, 2 * dt)
	ok(st.phase == "build" and st.round == 2 and near(st.t, _full_t()), "then the round is over: %s" % st.t)

func _full_t() -> float:
	var t := 0.0
	while t < float(GD.CFG.roundTime): t += dt
	return t

# whoever shot is dead, but the shot isn't there yet: the tower is still hit, and the round waits for it
func _shots() -> void:
	var st := lane()
	var u := put(st, "h_fire", 0, float(st.laneLen) - 15.0)
	var hp: float = st.sides[1].towerHp
	while st.shots.is_empty(): Sim.tick(st, dt)
	u.dead = true
	st.emptyT = 100.0
	Sim.tick(st, dt)
	ok(st.phase == "combat" and st.shots.size() > 0 and st.units.is_empty() and st.sides[1].towerHp == hp, "an arrow in the air over an empty lane")
	while st.shots.size(): Sim.tick(st, dt)
	ok(st.phase == "combat" and st.sides[1].towerHp < hp, "strikes the tower")
	wait(st, Sim.EMPTY_PAUSE)
	ok(st.phase == "build" and st.round == 2, "and then the round is over")

# Last Horn: the last arrow brings the tower down to where it blows, and the round goes on with who comes
func _horn() -> void:
	var st := lane({"player": {"rules": {"horn": true}}})
	var s: Sim.SideState = st.sides[0]
	s.gold = 10000.0; s.loadout = [GD.DEF.h_frost]; st.phase = "build"
	var at = spot(s, GD.DEF.h_frost)
	ok(Sim.place(st, 0, "h_frost", at[0], at[1], at[2]) != null, "a building")
	Sim.startRound(st)
	for u in st.units: u.dead = true
	var u := put(st, "h_fire", 1, 15.0)
	s.towerHp = s.towerMaxHp * float(GD.CFG.hornAt) + 0.5
	while st.shots.is_empty(): Sim.tick(st, dt)
	u.dead = true
	while st.shots.size(): Sim.tick(st, dt)
	ok(s.hornAt == 1 and st.units.size() > 0, "the horn blows")
	wait(st, 5.0)
	ok(st.phase == "combat" and st.round == 1 and st.t < 12.0, "and they march")

# the last round ends early too, and goes to the tower with more left
func _last_round() -> void:
	for x in [[0.6, 0.5, 0], [0.5, 0.6, 1]]:
		var st := lane()
		st.round = int(GD.CFG.lastRound)
		for i in 2: st.sides[i].towerHp = st.sides[i].towerMaxHp * x[i]
		wait(st, Sim.EMPTY_PAUSE + dt)
		ok(st.phase == "over" and st.timeUp and st.winner == x[2] and st.round == int(GD.CFG.lastRound), "the last round: %s" % [x])
