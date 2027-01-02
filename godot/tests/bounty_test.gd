# Bounties (Evan, 2026-12-25: "killing enemy units gives gold and reducing the enemy tower to certain thresholds gives gold, maybe 25%
# intervals. The better the unit, the more gold it is worth to the opponent when it dies. Units killed by the tower give half gold."):
# what a unit is worth, who earns it, the tower's half, what pays nothing, the tower's marks and co-op's even shares.
extends "res://godot/tests/test.gd"

func run() -> bool:
	_worth()
	_kills()
	_free()
	_marks()
	_team()
	_battles()
	return true

func _battle(ids: Array, opts := {}) -> Dictionary:
	var st := Sim.newBattle(ids, Sim.rollEnemy(3), opts)
	for s in st.sides: open_all(s); s.gold = 10000.0
	return st

func _put(st: Dictionary, id: String, si := 0) -> Sim.Building:
	for y in 7: for x in 7: for r in Sim.turns(GD.DEF[id]):
		if Sim.canPlace(st.sides[si], GD.DEF[id], x, y, r): return Sim.place(st, si, id, x, y, r)
	return null

func _of(st: Dictionary, si: int) -> Array:
	return st.units.filter(func(u): return u.owner == si and not u.dead)

func _worth() -> void:
	var st := _battle(["o_earth", "h_light", "b_frost", "h_storm", "c_cradle", "h_fire"])
	var of := {}
	for id in ["o_earth", "h_light", "b_frost", "h_storm", "c_cradle"]: of[id] = _put(st, id)
	var w := func(id: String) -> int: return Sim.bountyOf(of[id])
	ok(w.call("o_earth") >= 1 and w.call("o_earth") < w.call("h_storm") and w.call("h_storm") < w.call("h_light") and w.call("h_light") < w.call("b_frost"), "the dearer the unit, the more it is worth")
	ok(w.call("c_cradle") > w.call("b_frost"), "a Titan, who comes every third round, is worth the most")
	var was: int = w.call("h_light")
	for i in 3: Sim.upgrade(st, 0, of.h_light.uid, "A")
	ok(w.call("h_light") == 2 * int(Sim.jround(was * (1 + 3 * GD.CFG.bountyStep) / 2)) and w.call("h_light") > was, "and more with each level")
	var lo := Sim.Building.new(); lo.def = GD.DEF.b_frost.merged({"roll": [-25, -25]}, true); lo.level = 4
	var hi := Sim.Building.new(); hi.def = GD.DEF.b_frost.merged({"roll": [25, 25]}, true); hi.level = 4
	ok(Sim.bountyOf(lo) < Sim.bountyOf(hi), "a better roll is worth more")
	for d in GD.BUILDINGS + GD.COMMANDER_BUILDINGS + GD.UNIQUE_BUILDINGS:
		ok(d.has("bounty") == d.has("unit"), d.id + ": whatever sends units says what one of them pays")
		if not d.has("unit"): continue
		var b := Sim.Building.new(); b.def = d
		ok(Sim.bountyOf(b) == int(d.bounty) and int(d.bounty) >= 2 and int(d.bounty) % 2 == 0, d.id + ": at level 1 it pays what the data says, and that can be halved")

# a unit of the enemy's falls: what each side has more
func _fall(st: Dictionary, u, by_tower: bool, att = null) -> Array:
	var had: Array = st.sides.map(func(s): return s.gold)
	Sim.kill(st, u, att, {"count": st.sides[1 - u.side].towerCount} if by_tower else {})
	return range(st.sides.size()).map(func(i): return st.sides[i].gold - had[i])

func _kills() -> void:
	var st := _battle(["h_storm", "h_light"])
	_put(st, "h_light")
	st.sides[1].loadout = [GD.DEF.h_light, GD.DEF.h_storm]
	for b in st.sides[1].placed.duplicate(): Sim.sell(st, 1, b.uid)
	_put(st, "h_light", 1); _put(st, "h_storm", 1)
	Sim.startRound(st)
	var his := _of(st, 1)
	var n: int = his[0].bounty
	ok(his.size() == 2 and n > 0, "both his units carry a bounty")
	ok(_fall(st, his[0], false, _of(st, 0)[0]) == [float(n), 0.0], "killed by a unit: all of it, to the other side")
	ok(st.golds == [{"n": n, "team": 0, "pos": his[0].pos, "lat": his[0].lat, "air": false}], "and that is what is shown, where it fell")
	ok(_fall(st, his[0], false) == [0.0, 0.0], "it pays once")
	# by the tower: half, at once (Evan, 2026-12-26: "Tower kills should be worth 50% gold")
	for worth in [2, 10, 34, 34, 70]:
		var u = Sim.makeUnit(st, 1, Sim.effectiveSpec(st.sides[1], st.sides[1].placed[0]), 50.0, 0, null, null, false)
		u.bounty = worth
		var g: float = _fall(st, u, true)[0]
		ok(g == worth / 2.0 and st.golds.back().n == worth / 2, "%d gold: %s by the tower, and that is what is shown" % [worth, g])
	ok(st.golds.reduce(func(m, g): return m + g.n, 0) == int(st.sides[0].bounty) and st.sides[0].bounty == st.sides[0].bountyRound, "what was shown is what was earned")
	# a burn, a trap, whatever: with nobody to thank it still pays in full
	ok(_fall(st, his[1], false)[0] == float(his[1].bounty), "a unit that burns to death pays")
	# the enemy earns from yours
	var mine = _of(st, 0)[0]
	ok(_fall(st, mine, true) == [0.0, float(mine.bounty / 2)], "your loss is the enemy's gold, half by its tower")
	# the round's end: a line of its own, not paid twice
	var gold: float = st.sides[0].gold
	Sim.endRound(st)
	var got := 0.0
	for l in st.sides[0].lastIncome: if l[0] != "Bounties": got += l[1]
	ok(st.sides[0].gold == gold + got and st.sides[0].lastIncome.any(func(l): return l[0] == "Bounties" and l[1] == st.sides[0].bounty), "the round's end names the bounties and doesn't pay them again")
	Sim.startRound(st)
	ok(st.sides[0].bountyRound == 0.0 and st.sides[0].bounty > 0.0, "each round counts its own")

# what nobody paid for is worth nothing: no gold to farm, and no price on raising the dead
func _free() -> void:
	var st := _battle(["u_fire", "u_storm", "u_light", "u_earth", "u_shadow", "d_shadow"], {"player": {"rules": {"swarm": true, "bell": true}}})
	for id in ["u_fire", "u_storm", "u_light", "u_earth"]: _put(st, id)
	Sim.startRound(st)
	var paid := 0
	for b in st.sides[0].placed:
		var l := _of(st, 0).filter(func(u): return u.src == b.uid)
		ok(l.size() == 2 * (int(b.def.unit.n) + 1), "Swarm Lord and the bell send more")
		ok(l.filter(func(u): return u.bounty > 0).size() == int(b.def.unit.n), b.def.name + ": only the units it was paid for carry a bounty")
		for u in l: if u.bounty: paid += u.bounty
	for pass_ in 4:
		for u in _of(st, 0): Sim.kill(st, u, null, {})
	ok(st.nextUnit > 1 and int(st.sides[1].bounty) == paid, "however often they get up again, each unit pays once")
	ok(Sim.summon(st, 0, "greaterDemon", 5.0).bounty == 0, "summoned ones are worth nothing")
	# Champion's Dais: the one that stands for a group is worth the group
	var id := "c_dais"
	var c := _battle(["o_earth", id])
	var b := _put(c, "o_earth")
	var one := Sim.bountyOf(b)
	for y in 7: for x in 7: for r in Sim.turns(GD.DEF[id]):
		if c.sides[0].placed.size() == 1 and Sim.canPlace(c.sides[0], GD.DEF[id], x, y, r):
			var a = Sim.place(c, 0, id, x, y, r)
			if not Sim.auraTouch(c.sides[0], a).has(b): Sim.sell(c, 0, a.uid)
	Sim.startRound(c)
	ok(_of(c, 0).map(func(u): return [u.champion, u.bounty]) == [[true, one * int(b.def.unit.n)]], "a champion is worth the group it stands for")

func _marks() -> void:
	var st := _battle(["h_storm"])
	var g := float(GD.CFG.gateGold)
	Sim.startRound(st)
	var e: Sim.SideState = st.sides[1]
	var me: Sim.SideState = st.sides[0]
	ok(st.gates == [0, 0], "no mark passed yet")
	var to := func(f: float) -> float:
		e.towerHp = e.towerMaxHp * f
		var had := me.gold
		Sim.gateBounty(st)
		return me.gold - had
	ok(to.call(0.76) == 0.0 and to.call(0.75) == g and to.call(0.74) == 0.0, "at 75% of its health, once")
	ok(to.call(0.9) == 0.0 and to.call(0.7) == 0.0, "not again after its health went up")
	ok(to.call(0.2) == 2 * g and st.golds.back() == {"n": int(2 * g), "team": 0, "pos": st.laneLen, "lat": 0.0, "gate": true}, "two marks in one blow pay both")
	ok(to.call(0.0) == 0.0, "nothing for its fall")
	var had := e.gold
	me.towerHp = me.towerMaxHp * 0.5
	Sim.gateBounty(st)
	ok(e.gold - had == 2 * g, "the enemy earns the same from yours")
	# a tower that begins hurt, and one that burns down by itself
	var h := _battle(["h_storm"], {"player": {"rules": {"hourglass": 0.3}}})
	Sim.startRound(h)
	h.sides[1].bounty = 0.0
	Sim.endRound(h)
	ok(h.sides[0].towerHp < h.sides[0].towerMaxHp * 0.75 and h.gates[0] == 1, "the Hourglass burned past a mark")
	Sim.startRound(h)
	Sim.gateBounty(h)
	ok(h.sides[1].bounty == 0.0, "nobody earns what the Hourglass burned")
	# a level's health can lift it over a mark again: that mark has paid and won't a second time
	var t := _battle(["h_storm"])
	t.sides[0].gold = 1e6
	t.sides[0].towerHp = t.sides[0].towerMaxHp * 0.74
	Sim.gateBounty(t)
	ok(t.sides[1].bounty == g and Sim.upgradeTower(t, 0) and Sim.gatesPassed(t.sides[0]) == 0, "an upgrade lifts it back over a mark")
	Sim.startRound(t)
	t.sides[0].towerHp = t.sides[0].towerMaxHp * 0.74
	Sim.gateBounty(t)
	ok(t.sides[1].bounty == g, "which pays nobody twice")
	t.sides[0].towerHp = t.sides[0].towerMaxHp * 0.5
	Sim.gateBounty(t)
	ok(t.sides[1].bounty == 2 * g, "the next mark pays as ever")

# a team shares every bounty evenly, and all of the tower's go to each
func _team() -> void:
	for n in [2, 3, 4]:
		var extra := []
		for k in n - 1: extra.append({"ids": ["h_storm"], "enemy": Sim.rollEnemy(4 + k)})
		var st := _battle(["h_storm"], {"coop": extra})
		Sim.startRound(st)
		var worth := 0
		for i in 23:
			var u = Sim.makeUnit(st, 1 + 2 * (i % n), GD.SUMMONS.skeleton.merged({"n": 1}), 50.0, 0, null, null, false)
			u.bounty = 2 + 2 * (i % 4)
			worth += u.bounty
			_fall(st, u, false)
		var got: Array = range(n).map(func(p): return st.sides[2 * p].bounty)
		ok(got.all(func(x): return x == floorf(float(worth) / n)), "%d players: the same for everyone, and no gold lost or made up" % n)
		ok(range(n).all(func(p): return st.sides[2 * p + 1].bounty == 0.0), "none for the other team")
		st.sides[1].towerHp = st.sides[1].towerMaxHp * 0.6
		Sim.gateBounty(st)
		ok(range(n).all(func(p): return st.sides[2 * p].bounty == got[p] + GD.CFG.gateGold), "the tower's mark pays each player")

# whole battles: the books always balance
func _battles() -> void:
	var Value := preload("res://godot/bots/value_bot.gd")
	for s in range(1, 7):
		var foe := Sim.rollEnemy(s)
		var ids: Array = Sim.rollEnemy(s + 50).pool
		var st := Sim.newBattle(ids, foe)
		Value.fight(st, Value.Rand.new(s), ids, 12)
		for t in 2:
			var shown: int = st.golds.reduce(func(m, g): return m + (g.n if g.team == t else 0), 0)
			ok(float(shown) == st.sides[t].bounty and shown > 0, "seed %d, side %d: every coin earned was shown" % [s, t])
