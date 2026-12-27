# A split lane (sim.gd stripAt, the co-op dare The Sundered Field): every unit stays on its own strip, nothing one does reaches another
# strip, and only the towers reach all of them. Then a lane split for one player, whose buildings each send their units to a strip.
extends "res://godot/tests/test.gd"

const Value := preload("res://godot/bots/value_bot.gd")

func run() -> bool:
	_places()
	for n in [2, 3, 4]:
		for s in (2 if n == 2 else 1): _fight(n, s)
		_alone(n)
	_free()
	return true

func _places() -> void:
	for n in [2, 3, 4]:
		var st := battle(n, 5)
		var gap := float(GD.COOP_CFG.chasmHalf)
		ok(st.strips == n, "a strip each")
		ok(battle(n, 5, false).strips == 0, "none without the dare")
		for k in n:
			var mid := Sim.stripMid(st, k)
			ok(Sim.stripAt(st, mid) == k and Sim.inStrip(st, k, mid) == mid, "a strip's middle is on it")
			var lo := Sim.inStrip(st, k, -99.0); var hi := Sim.inStrip(st, k, 99.0)
			ok(Sim.stripAt(st, lo) == k and Sim.stripAt(st, hi - 1e-6) == k and hi - lo > 8.0, "room to fight on: %s" % (hi - lo))
			if k: ok(is_equal_approx(lo - Sim.inStrip(st, k - 1, 99.0), 2 * gap), "the chasm between two")
			else: ok(lo == -st.laneHalf, "out to the lane's edge")

func battle(n: int, s: int, sunder := true) -> Dictionary:
	var g := Value.Rand.new(s * 31 + n)
	var six := func(): return Sim.ssort(GD.BUILDINGS, func(_a, _b): return g.next() - 0.5).slice(0, 8).map(func(b): return b.id)
	var extra := range(1, n).map(func(k): return {"ids": six.call(), "enemy": Sim.rollEnemy(s * 31 + k)})
	return Sim.newBattle(six.call(), Sim.rollEnemy(s), {"coop": extra, "sunder": sunder})

func build(st: Dictionary, si: int, g: Value.Rand) -> void:
	var side: Sim.SideState = st.sides[si]
	for j in 12:
		var def: Dictionary = side.loadout[g.pick(side.loadout.size())]
		if side.gold < Sim.cost(side, def): continue
		var at = Value.spot(side, def)
		if at == null: continue
		var b = Sim.place(st, si, def.id, at[0], at[1], at[2])
		if b != null and Sim.needsPath(b, b.level): Sim.choosePath(st, si, b.uid, "A" if g.next() < 0.5 else "B")
	for b in side.placed.duplicate():
		if g.next() < 0.3: Sim.upgrade(st, si, b.uid, "A" if g.next() < 0.5 else "B")

func _fight(n: int, s: int) -> void:
	var st := battle(n, s)
	var g := Value.Rand.new(s)
	var off := 0; var across := 0; var both := {}
	while st.phase != "over" and st.round < 12:
		for k in n: build(st, 2 * k, g)
		Sim.startRound(st)
		while st.phase == "combat":
			Sim.tick(st, 0.05)
			for u: Sim.Unit in st.units:
				if u.strip != u.owner >> 1 or Sim.stripAt(st, u.lat) != u.strip or Sim.inStrip(st, u.strip, u.lat) != u.lat: off += 1
				if u.tg != null and u.tg.strip != u.strip: across += 1
				both[u.owner] = true
	ok(off == 0, "%d players: %d times off its strip" % [n, off])
	ok(across == 0, "%d players: %d times aimed over the chasm" % [n, across])
	ok(both.size() == 2 * n, "every base sent units")

# one strip full of both armies: whoever stands beside them on the next strip is never hurt, healed, slowed or counted
func _alone(n: int) -> void:
	for s in 2:
		var st := battle(n, 40 + s)
		var g := Value.Rand.new(s)
		for si in st.sides.size(): st.sides[si].gold = 30000.0 if si < 2 else 0.0
		for b in st.sides.slice(2): b.placed = []; b.loadout = []
		st.sides[0].towerHp = 1e9; st.sides[1].towerHp = 1e9; st.sides[0].towerMaxHp = 1e9; st.sides[1].towerMaxHp = 1e9
		st.sides[0].towerDmgBonus = -1e4; st.sides[1].towerDmgBonus = -1e4
		var idle := {"name": "Idle", "kind": "melee", "hp": 500.0, "dmg": 1.0, "ivl": 1.0, "rng": 2.0, "spd": 0.0, "dt": "Slashing", "at": "Medium", "traits": {}}
		var watch := []
		for k in 3:
			build(st, 0, g); build(st, 1, g)
			Sim.startRound(st)
			if k == 0:
				for x in range(5, int(st.laneLen), 8):
					for side in 2:
						var u := Sim.makeUnit(st, 2 + side, idle, x, 0, "Humans", "Earth", false, -99.0)
						u.shield = 0.0
						if x < 40 and side or x > 70 and not side: u.dead = true   # too near the others' own side to be left alone
						else: watch.append(u); u.hp = 400.0
						u.dmg = 0.0; u.rng = 0.0
			while st.phase == "combat":
				Sim.tick(st, 0.05)
				for u: Sim.Unit in watch: u.cd = 9.0
		ok(watch.size() > 8 and watch.all(func(u): return not u.dead and u.hp == 400.0 and not (u.slowT > 0 or u.stunT > 0 or u.burnT > 0 or u.frozenT > 0 or u.howlT > 0 or u.consT > 0)), "%d players: left alone beside a fight" % n)

# opts.strips: one player's lane split in two, each building sending its units where Building.strip says
func _free() -> void:
	var st := Sim.newBattle(["h_fire", "o_earth"], Sim.rollEnemy(3), {"strips": 2})
	st.sides[0].gold = 10000.0
	var a = Sim.place(st, 0, "h_fire", 2, 2, 0)
	var at = Value.spot(st.sides[0], GD.DEF.o_earth)
	var b = Sim.place(st, 0, "o_earth", at[0], at[1], at[2])
	a.strip = 0; b.strip = 1
	for e in st.sides[1].placed: e.strip = 1
	Sim.startRound(st)
	var seen := {}
	while st.phase == "combat":
		for u: Sim.Unit in st.units: seen[[u.side, u.src, u.strip]] = true
		Sim.tick(st, 0.05)
	ok(seen.has([0, a.uid, 0]) and seen.has([0, b.uid, 1]) and not seen.has([0, a.uid, 1]) and not seen.has([0, b.uid, 0]), "each building's units on its strip")
	ok(seen.keys().all(func(k): return k[0] == 0 or k[2] == 1), "the enemy's too")
