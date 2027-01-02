# The gold mine (Evan, 2027-01-02: "Gold mine upgrades past about level 2 are not worth it"): what each level costs and brings, that a later one
# still pays back in time, what the HUD says of it, and that the enemy's mine is the one it always had.
extends "res://godot/tests/test.gd"

const LATE := 6   # every level pays back within this many rounds; battles take about 12

func run() -> bool:
	var st := Sim.newBattle(["h_earth"], Sim.rollEnemy(3))
	var you: Sim.SideState = st.sides[0]
	var foe: Sim.SideState = st.sides[1]
	var top := int(Sim.C("mineMax"))
	var cost := 0.0
	var gain := 0.0
	ok(Sim.mineIncome(you) == 0 and Sim.mineIncome(foe) == 0, "no mine, no income")
	for n in top:
		var c: float = Sim.mineCost(you); var g := Sim.mineGain(you); var income := Sim.incomePreview(you, 5)
		ok(c >= cost and g >= gain, "level %d costs and brings at least as much as the one before" % [n + 1])
		ok(Sim.minePays(you) * g >= c and (Sim.minePays(you) - 1) * g < c, "level %d pays back in %d rounds" % [n + 1, Sim.minePays(you)])
		ok(Sim.minePays(you) <= LATE, "level %d pays back in time (%d rounds)" % [n + 1, Sim.minePays(you)])
		you.gold = c
		ok(Sim.upgradeMine(st, 0) and you.gold == 0 and you.mine == n + 1, "level %d is bought" % [n + 1])
		ok(Sim.incomePreview(you, 5) == income + g, "and brings what it said")
		cost = c; gain = g
		# the enemy gets no extra gold (Evan, 2026-12-17)
		ok(Sim.mineCost(foe) == 600 + 300 * n and Sim.mineGain(foe) == 150, "the enemy's level %d: as ever" % [n + 1])
		foe.gold = 9000.0; Sim.upgradeMine(st, 1)
	ok(Sim.mineCost(you) == null and not Sim.upgradeMine(st, 0), "then it is at its last level")
	Sim.startRound(st)
	while st.phase == "combat": Sim.tick(st, float(GD.CFG.dt))
	for s in [you, foe]: ok(s.lastIncome.any(func(l): return l[0] == "Gold mine" and l[1] == Sim.mineIncome(s)), "the round pays it")
	return true
