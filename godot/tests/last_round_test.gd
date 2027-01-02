# The last round (Sim.timeIsUp; Evan, 2026-12-24: round 30 is the last of every battle, won by the tower with the larger share of its
# health left): solo and in co-op, on a split lane, against the last boss before and after his gate bursts, with tower levels,
# with The Burning Hourglass, and a battle that would never end. Its warnings are in godot/battle_ui/tests/last_round_test.gd.
extends "res://godot/tests/test.gd"

const Session := preload("res://godot/net/coop_session.gd")
const Echo := preload("res://godot/steam/echo_store.gd")
const LAST := 30

func run() -> bool:
	ok(int(GD.CFG.lastRound) == LAST, "round 30 is the last")
	var solo := func(o := {}): return Sim.newBattle(["h_fire"], Sim.rollEnemy(5), o)
	var team := func(n: int, o := {}):
		o.coop = range(1, n).map(func(k): return {"ids": ["h_fire"], "enemy": Sim.rollEnemy(5 + k)})
		return Sim.newBattle(["h_fire"], Sim.rollEnemy(5), o)
	var kinds := {"solo": solo, "Split Lane": solo.bind({"twists": ["riven"]}), "two players": team.bind(2), "four players": team.bind(4), "The Sundered Field": team.bind(3, {"sunder": true})}
	for name in kinds:
		for x in [[0.6, 0.5, 0], [0.5, 0.6, 1], [0.6, 0.6, 0], [1.0, 1.0, 0], [0.0001, 0.0002, 1]]:
			var st: Dictionary = kinds[name].call()
			at(st, LAST - 1, x[0], x[1])
			play(st)
			ok(st.phase == "build" and st.round == LAST and not st.timeUp, "%s: the round before goes on to the last" % name)
			at(st, LAST, x[0], x[1])
			play(st)
			ok(st.phase == "over" and st.timeUp and st.winner == x[2] and st.round == LAST, "%s: %s of your tower against %s" % [name, x[0], x[1]])
	_a_tower_falls(solo)
	_levels(solo)
	_boss()
	_hourglass()
	_endless()
	return true

# the build phase of round r with an empty lane, and both towers at these shares
func at(st: Dictionary, r: int, you: float, foe: float) -> void:
	st.phase = "build"; st.round = r; st.units = []; Sim.indexUnits(st)
	for s in st.sides: s.placed = []; s.cells = {}; s.gold = 0.0
	st.sides[0].towerHp = st.sides[0].towerMaxHp * you
	st.sides[1].towerHp = st.sides[1].towerMaxHp * foe

func play(st: Dictionary) -> void:
	Sim.startRound(st)
	while st.phase == "combat": Sim.tick(st, Sim.C("dt"))

# a tower that falls in the last round still settles it, whatever the shares
func _a_tower_falls(solo: Callable) -> void:
	var st: Dictionary = solo.call()
	at(st, LAST, 0.9, 0.1)
	Sim.startRound(st)
	st.sides[0].towerHp = 0.0
	Sim.tick(st, Sim.C("dt"))
	ok(st.phase == "over" and st.winner == 1 and not st.timeUp, "your tower fell in the last round")

# a level adds to what the tower has left and to the most it can have: an unhurt tower stays at 100%, a hurt one's share grows, and the last
# round goes by the share its bar shows
func _levels(solo: Callable) -> void:
	for lv in [0, 1, 5]:
		var st: Dictionary = solo.call()
		at(st, LAST, 1.0, 1.0)
		st.sides[0].gold = 99990.0
		for i in lv: ok(Sim.upgradeTower(st, 0), "a level")
		ok(is_equal_approx(Sim.towerShare(st.sides[0]), 1.0), "level %d, unhurt: %.3f" % [lv, Sim.towerShare(st.sides[0])])
		play(st)
		ok(st.winner == 0 and st.timeUp, "level %d: a tie is yours" % lv)
	for lv in [0, 1]:   # 50 against 53%: a level in round 30 turns it
		var st: Dictionary = solo.call()
		at(st, LAST, 0.5, 0.53)
		var s: Sim.SideState = st.sides[0]
		s.gold = 99990.0
		for i in lv: ok(Sim.upgradeTower(st, 0) and is_equal_approx(Sim.towerShare(s), s.towerHp / s.towerMaxHp) and Sim.towerShare(s) > 0.55, "a hurt tower's share grows: %.3f" % Sim.towerShare(s))
		play(st)
		ok(st.winner == (0 if lv else 1) and st.timeUp, "level %d at the end of round 30" % lv)

func _boss() -> void:
	for you in [0.6, 0.4]:
		# the gate bursts in the last round: no second phase, and what is left of his tower counts
		var st := Sim.newBattle(["h_fire"], Sim.rollEnemy(5), {"enemy": {"rules": {"warlord": true}}})
		at(st, LAST, you, 0.6)
		Sim.startRound(st)
		st.sides[1].towerHp = 1.0
		Sim.tick(st, Sim.C("dt"))
		ok(st.phase == "over" and st.timeUp and st.get("lord") == null and st.winner == (0 if you > 0.5 else 1), "the gate in the last round, %s" % you)
		# it burst before: his health is the tower's
		st = Sim.newBattle(["h_fire"], Sim.rollEnemy(5), {"enemy": {"rules": {"warlord": true}}})
		at(st, LAST - 1, you, 0.6)
		Sim.startRound(st)
		st.sides[1].towerHp = 1.0
		Sim.tick(st, Sim.C("dt"))
		ok(st.phase == "build" and st.round == LAST and st.get("lord") != null, "in the round before he comes out")
		st.lord.dmg = 0.0; st.lord.spd = 0.0
		st.sides[0].placed = []; st.sides[1].placed = []
		play(st)
		ok(st.phase == "over" and st.timeUp and st.winner == (0 if you > 0.5 else 1), "he has half left, you %s" % you)

func _hourglass() -> void:
	var st := Sim.newBattle(["h_fire"], Sim.rollEnemy(5), {"player": {"rules": {"hourglass": 0.1}}})
	at(st, LAST, 0.05, 0.01)
	play(st)
	ok(st.winner == 1 and st.burned and not st.timeUp, "it burns down before the towers are compared")
	at(st, LAST, 0.5, 0.45)
	st.burned = false
	play(st)
	ok(st.winner == 1 and st.timeUp, "and burns in the last round too")

# towers that can't be hurt: the battle ends anyway, alike on every copy and in an Echo's replay
func _endless() -> void:
	for n in [1, 3]:
		var l := []
		for copy in 2:
			var st := Sim.newBattle(["h_fire", "o_earth"], Sim.rollEnemy(9), {"coop": range(1, n).map(func(k): return {"ids": ["o_fire", "u_earth"], "enemy": Sim.rollEnemy(9 + k)})})
			for i in 2: st.sides[i].towerHp = 1e9 * (i + 1); st.sides[i].towerMaxHp = 1e9 * (i + 1)
			st.round = LAST - 6   # the first rounds would only take time
			while st.phase != "over" and st.round < 60:
				for s in st.sides:
					if s.team == 0: EnemyAi.aiBuildOne(st, s.idx)
				play(st)
			l.append(st)
		ok(l[0].round == LAST and l[0].timeUp and l[0].winner != null, "%d players: over after round 30" % n)
		ok(Session.battle_hash(l[0]) == Session.battle_hash(l[1]) and Echo.fingerprint(l[0]) == Echo.fingerprint(l[1]), "%d players: the same on both copies" % n)
