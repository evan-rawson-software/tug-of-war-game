# The Siege Cart, an elite fight's rule (Evan, 2026-12-29; sim/cart.gd): who pushes it and how fast, that it stays where it is between rounds,
# what it takes from a tower and that it hurts nothing else, that units bring it along and walk round it, that co-op copies stay in step
# and that a recorded battle plays again the same.
extends "res://godot/tests/test.gd"

const Value := preload("res://godot/bots/value_bot.gd")
const Echo := preload("res://godot/steam/echo_store.gd")
const Cart := preload("res://godot/sim/cart.gd")
const IDS := ["h_fire", "h_frost", "o_fire", "e_earth", "d_frost", "u_shadow"]
const DT := 0.05

func run() -> bool:
	_push()
	_rounds()
	_ram()
	_whole()
	_bring()
	for n in [2, 4]: _team(n)
	_record()
	return true

func battle(s := 3, more := {}) -> Dictionary:
	return Sim.newBattle(IDS, Sim.rollEnemy(s), {"twists": ["cart"]}.merged(more))

# a fight with nobody in it but who is put there: they stand still and hurt nobody
func still(st: Dictionary) -> void:
	for s in st.sides: s.placed = []; s.cells = {}; s.towerDmgBonus = -1000.0
	Sim.startRound(st)
	st.units.clear(); Sim.indexUnits(st)

func man(st: Dictionary, side: int, pos: float, lat := 0.0, spd := 0.0, air := false):
	var u = Sim.makeUnit(st, side, {"name": "Grunt", "kind": "flying" if air else "melee", "n": 1, "hp": 1e6, "dmg": 0.0, "ivl": 1.0, "rng": 2.5, "spd": spd, "dt": "Slashing", "at": "Medium", "traits": {}}, pos, 0, "Orcs", "Earth", false, lat)
	return u

func ticks(st: Dictionary, n: int) -> void:
	for i in n:
		if st.phase == "combat": Sim.step(st, DT)

func _push() -> void:
	ok(Sim.newBattle(IDS, Sim.rollEnemy(3), {}).cart == null, "no cart in any other battle")
	var st := battle()
	var v: Dictionary = st.twists.cart
	ok(st.cart.pos == st.laneLen / 2.0 and st.cart.up, "it starts in the middle")
	still(st)
	ticks(st, 5)
	ok(st.cart.pos == st.laneLen / 2.0 and st.cart.lead == -1, "with nobody near it stands")
	man(st, 0, 57.0, 3.0)
	var was: float = st.cart.pos
	ticks(st, 20)
	ok(st.cart.lead == 0 and st.cart.n == [1, 0] and is_equal_approx(st.cart.pos - was, float(v.spd)), "one of yours pushes it at %.2f: %.2f" % [v.spd, st.cart.pos - was])
	man(st, 1, 64.0, -5.0); man(st, 1, 66.0, 5.0, 0.0, true); man(st, 1, 90.0)
	was = st.cart.pos
	ticks(st, 20)
	ok(st.cart.n == [1, 2] and st.cart.lead == 1 and is_equal_approx(was - st.cart.pos, float(v.spd)), "two of theirs, one in the air, push it back, whoever is far off doesn't count: %s" % [st.cart])
	man(st, 0, 60.0, 6.0)
	was = st.cart.pos
	ticks(st, 20)
	ok(st.cart.n == [2, 2] and st.cart.lead == -1 and st.cart.pos == was, "as many on both sides: it stands")
	for i in 30: man(st, 1, 60.0, -6.0 + i * 0.4)
	was = st.cart.pos
	ticks(st, 20)
	ok(is_equal_approx(was - st.cart.pos, float(v.top)), "never faster than %.1f: %.2f" % [v.top, was - st.cart.pos])

func _rounds() -> void:
	var st := battle()
	still(st)
	man(st, 0, 60.0, 4.0)
	ticks(st, 60)
	var at: float = st.cart.pos
	st.units.clear(); Sim.indexUnits(st)
	while st.phase == "combat": Sim.tick(st, DT)
	ok(st.phase == "build" and st.cart.pos == at and at > 60 and st.cart.lead == -1, "it stays where it was as the round ends")

func _ram() -> void:
	for team in 2:
		var st := battle()
		still(st)
		var foe = st.sides[1 - team]
		var before := [st.sides[0].towerHp, st.sides[1].towerHp]
		var share: float = Cart.blow(st, 1 - team)
		foe.towerHp += 500.0; foe.towerMaxHp += 600.0; foe.raised += 600.0   # a level bought in the battle makes no difference to the blow
		ok(Cart.blow(st, 1 - team) == share and share == roundf(before[1 - team] * float(st.twists.cart.hit)), "a share of what the tower began with: %s" % share)
		st.cart.pos = 5.0 if team == 1 else st.laneLen - 5.0
		var one = man(st, team, st.cart.pos, 5.0); var two = man(st, 1 - team, st.cart.pos + (30.0 if team == 1 else -30.0))
		var n: int = st.sides[1 - team].placed.size()
		ticks(st, 30)
		ok(not st.cart.up and st.cart.hits[team] == 1 and st.cart.hits[1 - team] == 0, "team %d's cart hits the tower and breaks" % team)
		ok(is_equal_approx(foe.towerHp, before[1 - team] + 500.0 - share) and st.sides[team].towerHp == before[team], "it takes that share, once, from that tower only: %s" % foe.towerHp)
		ok(one.hp == one.maxHp and two.hp == two.maxHp and st.sides[1 - team].placed.size() == n, "and hurts nobody else")
		ticks(st, 40)
		ok(st.cart.hits[team] == 1, "no second one this round")
		st.units.clear(); Sim.indexUnits(st)
		while st.phase == "combat": Sim.tick(st, DT)
		ok(st.cart.up and st.cart.pos == st.laneLen / 2.0, "the next round has a new one in the middle")
	var last := battle()   # it can fell a tower
	still(last)
	last.sides[1].towerHp = 50.0; last.cart.pos = last.laneLen - 5.0
	man(last, 0, last.cart.pos, 5.0); ticks(last, 30)
	ok(last.phase == "over" and last.winner == 0 and last.sides[1].towerHp == 0.0, "a tower can fall to it")

# whole battles: no building is lost, units never stand inside it, somebody rams something, and they end
func _whole() -> void:
	var rams := 0; var inside := 0; var lost := 0
	for s in 4:
		var st := battle(s + 11)
		var g := Value.Rand.new(s)
		while st.phase != "over" and st.round < 40:
			Value.build(st, g, IDS)
			var had: Array = st.sides.map(func(x): return x.placed.size())
			Sim.startRound(st)
			while st.phase == "combat":
				Sim.tick(st, DT)
				if st.cart.up and st.phase == "combat":
					for u in st.units:
						if not u.flying and not u.dead and absf(u.pos - st.cart.pos) < 1.0 and absf(u.lat) < 0.6 and st.t > 2.0: inside += 1
			if st.phase == "build": pass
			if st.sides[0].placed.size() < had[0]: lost += 1
		rams += st.cart.hits[0] + st.cart.hits[1]
		ok(st.phase == "over", "battle %d ends" % s)
	ok(rams >= 3 and lost == 0, "%d rams in 4 battles, %d buildings lost" % [rams, lost])
	ok(inside < 200, "units walk round it: %d ticks inside" % inside)

# with nobody to fight they stay level with it instead of leaving it behind, but whoever is ahead already goes on
func _bring() -> void:
	var st := battle()
	still(st)
	var crowd := []
	for i in 4: crowd.append(man(st, 0, 45.0, -5.0 + i * 3.0, 7.0))
	var ahead = man(st, 0, 75.0, 0.0, 7.0)
	ticks(st, 120)
	ok(crowd.all(func(u): return absf(u.pos - st.cart.pos) <= float(st.twists.cart.lead) + 0.5), "they bring it along: %s, the cart at %.1f" % [crowd.map(func(u): return snappedf(u.pos, 0.1)), st.cart.pos])
	ok(ahead.pos > 100.0, "one ahead of it goes on: %.1f" % ahead.pos)
	ticks(st, 200)
	ok(st.cart.hits[0] == 1, "up to the enemy tower")
	ok(crowd.all(func(u): return u.leash == INF), "and are free again")
	st = battle()   # a flyer that a Thunderdrake had on the ground behind the cart flies on once it is up again
	still(st)
	var f = man(st, 0, 30.0, 0.0, 9.0, true)
	f.flying = false; f.downT = 1.0
	ticks(st, 200)
	ok(f.flying and f.pos > st.cart.pos + float(st.twists.cart.lead) + 5.0, "a flyer that was brought down isn't held back: %.1f" % f.pos)

func _team(n: int) -> void:
	var make := func() -> Dictionary:
		return Sim.newBattle(IDS, Sim.rollEnemy(n), {"twists": ["cart"], "coop": range(1, n).map(func(k): return {"ids": IDS, "enemy": Sim.rollEnemy(n * 10 + k)})})
	var l := [make.call(), make.call()]
	var g := Value.Rand.new(n)
	for r in 4:
		if l[0].phase != "build": break
		for p in n:
			var id: String = IDS[g.pick(IDS.size())]
			for st in l:
				var side: Sim.SideState = st.sides[2 * p]
				side.gold = 99990.0
				var at = Value.spot(side, GD.DEF[id])
				if at != null: Sim.place(st, 2 * p, id, at[0], at[1], at[2])
		for st in l:
			Sim.startRound(st)
			while st.phase == "combat": Sim.tick(st, DT)
	var sig := func(st): return [st.round, st.cart, st.sides[0].towerHp, st.sides[1].towerHp, st.units.map(func(u): return [u.id, u.pos, u.lat, u.hp])]
	ok(sig.call(l[0]) == sig.call(l[1]), "%d players in step" % n)
	ok(l[0].cart.hits != [0, 0] or l[0].cart.pos != l[0].laneLen / 2.0, "it moved for %d players" % n)

func _record() -> void:
	var foe := Sim.rollEnemy(4)
	var setup := {"playerIds": IDS, "enemy": foe, "opts": {"twists": ["cart"], "ai": {}}}
	var ends := []
	for i in 2:
		var st := Sim.newBattle(IDS, foe, setup.opts.duplicate(true))
		var g := Value.Rand.new(9)
		Value.fight(st, g, IDS)
		ends.append([Echo.fingerprint(st), st.cart])
	ok(ends[0] == ends[1], "the same battle comes out the same")
