# Units that stand chest to chest can hit each other, however big they are. Range is measured between middles and bodies push each other
# apart till they only touch, so a Titan and a Furnace Golem once stood face to face for whole rounds without a blow, and a building
# levelled past 200 health (a wider body) could no longer hurt the last boss.
# Every unit on foot and every summon against each other, at level 1 and grown wide, alone on the lane: both land blows.
extends "res://godot/tests/test.gd"


func run() -> bool:
	GD.ensure()
	var all := []
	for id in GD.DEF:
		var u = GD.DEF[id].get("unit")
		if u != null and u.kind == "melee": all.append(u)
	var big := all.filter(func(u): return u.has("rad"))
	for k in ["headsman", "warlord", "colossus", "greaterDemon", "giant"]: big.append(GD.SUMMONS[k])
	ok(big.size() >= 6, "there are big ones to try (%d)" % big.size())
	var n := 0
	for a in all + big:
		for b in big:
			for wide in [false, true]:
				var r := _duel(a, b, wide)
				ok(r[0] > 0 and r[1] > 0, "%s%s against %s: %d and %d blows" % ["a grown " if wide else "", a.name, b.name, r[0], r[1]])
				n += 1
	print("  %d duels" % n)
	return true

# both alone on the lane with life to spare and their abilities off, 6 seconds: how many blows each landed
func _duel(a: Dictionary, b: Dictionary, wide: bool) -> Array:
	var st := Sim.newBattle(["o_earth"], Sim.rollEnemy(1))
	Sim.startRound(st)
	for u in st.units: u.dead = true
	var two := []
	for i in 2:
		var spec: Dictionary = [a, b][i].duplicate(true)
		spec.traits = {}
		if wide or i == 1: spec.hp = maxf(spec.hp, 200.0)   # from 200 health a plain unit's body is wider
		var u = Sim.makeUnit(st, i, spec, 46.0 + 8.0 * i, 0, "Humans", "Earth", false, 0.0)
		u.hp = 1e6; u.maxHp = 1e6
		if not st.units.has(u): st.units.append(u)
		two.append(u)
	for i in 120:
		if st.phase != "combat": break
		Sim.tick(st, 0.05)
	return [two[0].atk, two[1].atk]
