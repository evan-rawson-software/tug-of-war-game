# What each building is counted as doing (Building.counts() in godot/sim/sim.gd), for the live damage list and the battle report:
# every blow lands in exactly one place, nothing counts past what the target had left, and a round's counts start over.
extends "res://godot/tests/test.gd"

const PT := preload("res://godot/tests/scripted.gd")
const DragonTide := preload("res://godot/sim/dragon_tide.gd")

static func all_of(s) -> Array:
	return Sim.owned(s) + s.sold + s.others()

static func sum(s, i: int) -> float:
	var x := 0.0
	for b in all_of(s): x += b.counts()[i]
	return x

func one_blow() -> void:
	var st := Sim.newBattle(["h_frost", "o_fire"], Sim.rollEnemy(1))
	var a = st.sides[0]; var e = st.sides[1]
	var foe = Sim.summon(st, 1, "skeleton", 50.0)
	foe.hp = 30.0; foe.maxHp = 100.0
	var me = Sim.summon(st, 0, "skeleton", 49.0)
	Sim.dealDamage(st, me, foe, 1000.0, null, {"el": ""})
	ok(foe.dead and absf(a.restCount.counts()[0] - 30.0) < 0.01, "a blow counts only for what the target had left (%.1f)" % a.restCount.counts()[0])
	ok(absf(e.restCount.counts()[1] - 30.0) < 0.01 and a.restCount.kills == 1, "and its target took as much, with one kill")
	var hurt = Sim.summon(st, 0, "skeleton", 49.0)
	hurt.hp = hurt.maxHp - 5.0
	Sim.healBy(st, me, hurt, 50.0)
	ok(absf(a.restCount.counts()[2] - 5.0) < 0.01, "healing counts only for what was missing")
	var shot_at = Sim.summon(st, 1, "skeleton", 10.0)
	shot_at.hp = 1.0
	st.sides[0].towerEl = ""
	Sim.towerShot(st, st.sides[0], shot_at)
	ok(absf(a.towerCount.counts()[0] - 1.0) < 0.01 and a.towerCount.kills == 1, "the tower's shot counts for the tower")

# scripted battles: the damage of a side's buildings, tower and the rest adds up to all it dealt
func whole_battles() -> void:
	for sd in [3, 4, 5]:
		var sc = PT.scenario(sd)
		var st = Sim.newBattle(sc.pool, Sim.rollEnemy(sd), sc.opts)
		for s in st.sides: s.towerHp = 1e7; s.towerMaxHp = 1e7

		while st.phase != "over" and st.round <= 8:
			PT.bot(st, sc.r, sc.pool)
			EnemyAi.aiBuildOne(st, 1)
			Sim.startRound(st)

			for s in st.sides:
				for b in all_of(s): ok(b.round_counts()[1] == 0.0, "seed %d: a new round starts from nothing" % sd)
			while st.phase == "combat": Sim.tick(st, float(GD.CFG.dt))
		for i in 2:
			var s = st.sides[i]
			var by := 0.0; var all := 0.0

			for b in all_of(s):
				by += b.dmgDone
				var c: Array = b.counts()
				ok(c.min() >= 0.0 and b.over <= b.dmgDone + b.supDone + 0.01, "seed %d: no count below nothing" % sd)
				for k in 4: ok(b.round_counts()[k] <= c[k] + 0.001 and b.round_counts()[k] >= -0.001, "seed %d: a round is part of the battle" % sd)
			for t in s.dealt: all += float(s.dealt[t])
			ok(absf(by - all) < 0.001 * maxf(1.0, all), "seed %d side %d: every blow is counted once (%.0f of %.0f)" % [sd, i, by, all])
			ok(sum(s, 1) > 0.0 and sum(s, 3) > 0, "seed %d side %d: damage taken and kills are counted" % [sd, i])

# a building sold while its unit lives: what the unit does next still counts for it, and for nothing else. Rising Tide's wave has a count of its own
func sold() -> void:
	var st := Sim.newBattle(["h_earth"], Sim.rollEnemy(1))
	var s = st.sides[0]
	s.gold = 9999.0
	for at in s.unlocked.keys(): if Sim.place(st, 0, "h_earth", at.x, at.y) != null: break
	var b = s.placed[0]; var uid: int = b.uid
	Sim.startRound(st)
	var u = st.units.filter(func(x): return x.src == uid)[0]
	st.phase = "build"; st.round += 1
	ok(Sim.sell(st, 0, uid) and s.placed.is_empty() and s.sold == [b], "a building that has fought is remembered once it is sold")
	var foe = Sim.summon(st, 1, "skeleton", 50.0); foe.hp = 500.0; foe.maxHp = 500.0
	Sim.dealDamage(st, u, foe, 40.0, null, {"el": ""})
	ok(b.counts()[0] > 0.0 and s.restCount.counts()[0] == 0.0, "its unit's blows still count for it")
	for at in s.unlocked.keys(): if Sim.place(st, 0, "h_earth", at.x, at.y) != null: break
	ok(Sim.sell(st, 0, s.placed[0].uid) and s.sold.size() == 1, "one sold before it fought leaves nothing")
	DragonTide.washed(st, s, 0.1, true, s.tagCount.Tidefolk)
	u.hp = u.maxHp * 0.5; DragonTide.washed(st, s, 0.1, true, s.tagCount.Tidefolk)
	ok(s.tagCount.Tidefolk.healed > 0.0 and s.restCount.healed == 0.0, "a wave of Rising Tide counts as its own")

func run() -> bool:
	one_blow()
	sold()
	whole_battles()
	return true
