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
	_flyers()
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

# An empty base on both sides, towers that hold their fire, two lanes: a split lane, or The Sundered Field's for two players
func bare(sunder: bool) -> Dictionary:
	var o := {"coop": [{"ids": ["h_fire"], "enemy": Sim.rollEnemy(6)}], "sunder": true} if sunder else {"twists": ["riven"]}
	var st := Sim.newBattle(["h_fire"], Sim.rollEnemy(5), o)
	for s in st.sides:
		s.loadout = []; s.gold = 0.0; s.placed = []; s.cells = {}; s.towerHp = 1e7; s.towerMaxHp = 1e7; s.towerDmgBonus = -1e6
	Sim.startRound(st)
	return st

func put(st: Dictionary, id: String, team: int, lane: int, x: float, spd = null) -> Sim.Unit:
	var u := Sim.makeUnit(st, team + (2 * lane if st.sides.size() > 2 else 0), GD.DEF[id].unit, x if team == 0 else st.laneLen - x, 0, null, null, false, null, lane)
	if spd != null: u.spd = spd
	return u

func wait(st: Dictionary, secs: float) -> void:
	for i in roundi(secs / 0.05): if st.phase == "combat": Sim.tick(st, 0.05)

# Flyers wait for the units on the ground of their own lane and round, never for those of another (Evan, 2026-12-27: "my frostwings spawned at the
# bottom lane in the first round are just sitting at my tower and not trying to progress", "Seems to happen with flying units in a lane with no ground units")
func _flyers() -> void:
	var flyers := GD.BUILDINGS.filter(func(b): return b.kind == "spawner" and b.unit.kind == "flying")
	ok(flyers.size() > 4, "the flyers")
	for sunder in [false, true]:
		var where := "The Sundered Field" if sunder else "Split Lane"
		for team in 2:
			for lane in 2:
				for b in flyers:
					var st := bare(sunder)
					put(st, "o_earth", team, 1 - lane, 6.0, 0.0)   # both armies on the ground are in the other lane
					put(st, "h_earth", 1 - team, 1 - lane, 6.0, 0.0)
					var u := put(st, b.id, team, lane, 6.0)
					wait(st, 18.0)
					ok(u.struck is Vector3 and u.struck.z == 2, "%s, %s of side %d alone in lane %d goes for the tower: at %.0f of %.0f" % [where, u.name, team, lane, u.pos, st.laneLen])
		# with its army in its own lane it still waits, out of the tower's reach, whatever the other lane does
		var st := bare(sunder)
		var front := put(st, "o_earth", 0, 0, 40.0, 0.0)
		var u := put(st, "o_storm", 0, 0, 6.0)
		wait(st, 8.0)
		ok(absf(u.pos - front.pos) < 1.0, "%s: beside its front unit: %.0f" % [where, u.pos])
		# the enemy at its own tower in the other lane is out of its reach: it stays where it waits
		front.pos = 20.0
		put(st, "h_earth", 1, 1, st.laneLen - 3.0, 0.0)
		wait(st, 3.0)
		ok(st.sides[1].siegeT.max() > 0 and absf(u.pos - 40.0) < 1.0, "%s: it doesn't go home for a fight in the other lane: %.0f" % [where, u.pos])
		# its army falls: it waits for the next round, and goes on alone when that sends nobody on the ground
		front.dead = true
		wait(st, 3.0)
		ok(absf(u.pos - 40.0) < 1.0, "%s: it waits for its army: %.0f" % [where, u.pos])
		while st.phase == "combat": Sim.tick(st, 0.05)
		Sim.startRound(st)
		wait(st, 3.0)
		ok(u.pos > 50.0, "%s: the next round sends nobody, so it goes on: %.0f" % [where, u.pos])
