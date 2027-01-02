# The Golden Blade, an elite's own twist (Evan, 2027-01-02; sim/blade.gd): who takes it and what it gives, that a killer has it at once and nobody
# who can't hold it ever does, what is left of a holder that falls, whose building brings it in the next round, that co-op copies stay in step and
# that a recorded battle plays again the same.
extends "res://godot/tests/test.gd"

const Value := preload("res://godot/bots/value_bot.gd")
const Echo := preload("res://godot/steam/echo_store.gd")
const Blade := preload("res://godot/sim/blade.gd")
const IDS := ["h_fire", "h_frost", "o_fire", "e_earth", "d_frost", "u_shadow"]
const DT := 0.05

func run() -> bool:
	_take()
	_kill()
	_rest()
	_round()
	_hero()
	_whole()
	for n in [2, 4]: _team(n)
	_record()
	return true

func battle(s := 3, more := {}) -> Dictionary:
	return Sim.newBattle(IDS, Sim.rollEnemy(s), {"twists": ["blade"]}.merged(more))

# a fight with nobody in it but who is put there: they stand still and hurt nobody
func still(st: Dictionary) -> void:
	for s in st.sides: s.placed = []; s.cells = {}; s.towerDmgBonus = -1000.0
	Sim.startRound(st)
	st.units.clear(); Sim.indexUnits(st)

func man(st: Dictionary, side: int, pos: float, lat := 0.0, spd := 0.0, kind := "melee", traits := {}):
	return Sim.makeUnit(st, side, {"name": "Grunt", "kind": kind, "n": 1, "hp": 1000.0, "dmg": 10.0, "ivl": 1e6, "rng": 2.5, "spd": spd, "dt": "Slashing", "at": "Medium", "traits": traits}, pos, 0, "Orcs", "Earth", false, lat)

func ticks(st: Dictionary, n: int) -> void:
	for i in n:
		if st.phase == "combat": Sim.step(st, DT)

func _take() -> void:
	ok(not Sim.newBattle(IDS, Sim.rollEnemy(3), {}).has("blade"), "no blade in any other battle")
	var st := battle()
	var v: Dictionary = st.twists.blade
	ok(st.blade.pos == st.laneLen / 2.0 and st.blade.by == null and st.blade.own == -1, "it lies in the middle")
	still(st)
	var mid: float = st.laneLen / 2.0
	var bird = man(st, 0, mid, 0.0, 0.0, "flying"); var far = man(st, 0, mid - 9.0, 3.0)
	ticks(st, 3)
	ok(st.blade.by == null and not bird.blade, "nobody near, and a flyer can't take it")
	var near = man(st, 1, mid + 1.5, 4.0); var nearer = man(st, 0, mid - 1.0, -5.0)
	ticks(st, 1)
	ok(st.blade.by == nearer and nearer.blade and not near.blade, "the nearest on foot takes it, wherever it stands across the lane")
	ok(is_equal_approx(nearer.maxHp, 1000.0 * float(v.hp)) and is_equal_approx(nearer.hp, nearer.maxHp) and is_equal_approx(nearer.dmg, 10.0 * float(v.dmg)) and nearer.rad >= 1.6, "a giant: %s health, %s damage" % [nearer.maxHp, nearer.dmg])
	ok(far.maxHp == 1000.0 and st.blade.hands == 1, "nobody else is changed")
	ticks(st, 1)   # both have seen each other
	var had: float = nearer.hp
	ticks(st, 20)
	ok(is_equal_approx(had - nearer.hp, nearer.maxHp * float(v.burn)) and far.hp == 1000.0, "it burns him while he fights, %s of his health a second: %s left" % [v.burn, nearer.hp])
	near.dead = true; ticks(st, 5); had = nearer.hp; ticks(st, 20)
	ok(nearer.hp == had and nearer.blade, "and not with nobody to fight")

func _kill() -> void:
	var st := battle()
	var v: Dictionary = st.twists.blade
	still(st)
	var mid: float = st.laneLen / 2.0
	var a = man(st, 0, mid); var b = man(st, 1, mid + 30.0, 2.0, 0.0, "ranged"); var c = man(st, 1, mid + 3.0)
	ticks(st, 1)
	ok(a.blade, "he has it")
	b.hp = 400.0
	Sim.kill(st, a, b, null)
	ok(st.blade.by == b and b.blade and not c.blade and not a.blade, "who kills him has it at once, from any distance")
	ok(is_equal_approx(b.hp, 400.0 + 1000.0 * (float(v.hp) - 1)) and is_equal_approx(b.maxHp, 1000.0 * float(v.hp)), "and gains the health: %s" % b.hp)
	ok(is_equal_approx(a.maxHp, 1000.0) and is_equal_approx(a.dmg, 10.0), "the fallen one is what he was")
	Sim.kill(st, b, null, null)
	ok(st.blade.by == null and st.blade.pos == b.pos and st.blade.lat == b.lat, "killed by nobody, it lies where he fell")
	ticks(st, 2)
	ok(st.blade.by == null, "till somebody gets there")
	var d = man(st, 0, b.pos + 1.0)
	ticks(st, 1)
	ok(d.blade, "who takes it")
	var bird = man(st, 1, mid, 0.0, 0.0, "flying")
	Sim.kill(st, d, bird, null)
	ok(not bird.blade and st.blade.by == null and st.blade.pos == d.pos, "a flyer that kills him leaves it there")
	var e = man(st, 0, d.pos); ticks(st, 1)
	var gone = man(st, 1, mid); gone.dead = true
	Sim.kill(st, e, gone, null)
	ok(st.blade.by == null, "and so does a shot whose shooter has fallen")

# what gets up again, splits or is tamed is no giant
func _rest() -> void:
	var st := battle()
	still(st)
	var mid: float = st.laneLen / 2.0
	var a = man(st, 0, mid, 0.0, 0.0, "melee", {"splitting": 0.4}); ticks(st, 1)
	Sim.kill(st, a, null, null)
	var small: Array = st.units.filter(func(u): return u.piece)
	ok(small.size() == 2 and small.all(func(u): return is_equal_approx(u.maxHp, 400.0) and not u.blade), "its copies are copies of what it was")
	ticks(st, 1)
	ok(st.units.filter(func(u): return u.blade).size() == 1, "one of them may take it, and only one")

func _round() -> void:
	for si in 2:
		var st := battle()
		var side: Sim.SideState = st.sides[si]
		for s in st.sides: s.placed = []; s.cells = {}
		side.gold = 1e5; side.towerDmgBonus = -1000.0; st.sides[1 - si].towerDmgBonus = -1000.0
		var put := []
		for id in ["h_fire", "h_frost", "e_earth"] if si == 0 else ["h_frost", "h_fire"]:
			if not side.loadout.any(func(d): return d.id == id): side.loadout.append(GD.DEF[id])
			var at = Value.spot(side, GD.DEF[id]); put.append(Sim.place(st, si, id, at[0], at[1], at[2]))
		ok(Blade.bringer(st) == null and not Blade.pick(st, si, put[0].uid), "nobody's: nobody brings it")
		Sim.startRound(st); st.units.clear(); Sim.indexUnits(st)
		var a = man(st, si, st.laneLen / 2.0); a.hp = 800.0
		ticks(st, 1)
		while st.phase == "combat": Sim.step(st, DT)
		ok(st.phase == "build" and st.blade.own == si and st.blade.by == null and st.blade.log == [[1, si]], "side %d held it as the round ended: %s" % [si, st.blade.log])
		ok(not a.blade and is_equal_approx(a.maxHp, 1000.0) and a.hp <= 1000.0 and is_equal_approx(a.dmg, 10.0), "he is himself again")
		for b in side.placed.duplicate(): if not put.has(b): Sim.sell(st, si, b.uid)   # what the enemy has built meanwhile
		var first := Blade.bringer(st)
		ok(first != null and side.placed.has(first), "one of his buildings brings it")
		var other = put[0] if put[0] != first else put[1]
		ok(not Blade.pick(st, 1 - si, other.uid) and not Blade.pick(st, si, 999), "only he picks, and one he has")
		ok(Blade.pick(st, si, other.uid) and Blade.bringer(st) == other, "he picks another")
		if si == 0:
			ok(not Blade.pick(st, si, put[2].uid) and Blade.bringer(st) == other, "not a building that spawns nobody")
			Sim.lift(st, si, other.uid)
			ok(Blade.bringer(st) != other, "nor one he has picked up")
			Sim.put(st, si, other.uid, other.x, other.y, other.rot)
		Sim.startRound(st)
		var has: Array = st.units.filter(func(u): return u.blade)
		ok(has.size() == 1 and has[0].owner == si and has[0].src == other.uid and st.blade.by == has[0] and st.blade.own == -1, "its first unit starts the round with it")
	var st := battle()
	still(st)
	while st.phase == "combat": Sim.step(st, DT)
	ok(st.blade.own == -1 and st.blade.pos == st.laneLen / 2.0, "if nobody held it, it is in the middle again")

# a hero comes back each round in the numbers of his building: with the blade and without
func _hero() -> void:
	var st := battle(3, {})
	for s in st.sides: s.placed = []; s.cells = {}; s.towerDmgBonus = -1000.0
	var side: Sim.SideState = st.sides[0]
	var id: String = GD.DEF.keys().filter(func(k): return Sim.isHero(GD.DEF[k]) and GD.DEF[k].unit.kind == "melee")[0]
	side.loadout.append(GD.DEF[id]); side.gold = 1e5
	var at = Value.spot(side, GD.DEF[id]); var b = Sim.place(st, 0, id, at[0], at[1], at[2])
	Sim.startRound(st)
	var h = st.units.filter(func(u): return u.src == b.uid)[0]
	var own := [h.maxHp, h.dmg]
	for u in st.units.duplicate(): if u != h: u.dead = true
	while st.phase == "combat": Sim.step(st, DT)
	if st.phase != "build": return
	st.blade.own = 0
	Sim.startRound(st)
	var v: Dictionary = st.twists.blade
	h = st.blade.by
	ok(h != null and h.hero and is_equal_approx(h.maxHp, own[0] * float(v.hp)) and is_equal_approx(h.dmg, own[1] * float(v.dmg)), "he brings it: %s of %s" % [h.maxHp if h else 0, own[0]])

# whole battles: one holder at most, never more than one giant, and it changes hands
func _whole() -> void:
	var hands := 0; var bad := 0
	for s in 4:
		var st := battle(s + 11)
		var g := Value.Rand.new(s)
		while st.phase != "over" and st.round < 40:
			Value.build(st, g, IDS)
			Sim.startRound(st)
			while st.phase == "combat":
				Sim.tick(st, DT)
				var has: Array = st.units.filter(func(u): return u.blade)
				if has.size() > 1 or (has.size() == 1) != (st.blade.by != null) or has.any(func(u): return u.dead or u.flying): bad += 1
		hands += st.blade.log.reduce(func(m, x): return m + x[0], 0)
		ok(st.phase == "over", "battle %d ends" % s)
	ok(bad == 0 and hands > 10, "taken %d times in 4 battles, never by two at once: %d" % [hands, bad])

func _team(n: int) -> void:
	var make := func() -> Dictionary:
		return Sim.newBattle(IDS, Sim.rollEnemy(n), {"twists": ["blade"], "coop": range(1, n).map(func(k): return {"ids": IDS, "enemy": Sim.rollEnemy(n * 10 + k)})})
	var l := [make.call(), make.call()]
	var v: Dictionary = l[0].twists.blade
	var plain := Sim.newBattle(IDS, Sim.rollEnemy(n), {"coop": range(1, n).map(func(k): return {"ids": IDS, "enemy": Sim.rollEnemy(n * 10 + k)})})
	ok(is_equal_approx(l[0].sides[1].edge - plain.sides[1].edge, float(v.foe) + float(v.foeTeam)) and l[0].sides[0].edge == plain.sides[0].edge, "%d players: the enemy's units are weaker beside it, yours as ever" % n)
	var g := Value.Rand.new(n)
	var mine := 0
	for r in 6:
		if l[0].phase != "build": break
		for p in n:
			var id: String = IDS[g.pick(IDS.size())]
			for st in l:
				var side: Sim.SideState = st.sides[2 * p]
				side.gold = 99990.0
				var at = Value.spot(side, GD.DEF[id])
				if at != null: Sim.place(st, 2 * p, id, at[0], at[1], at[2])
		var own: int = l[0].blade.own
		if own >= 0 and l[0].sides[own].team == 0:
			mine += 1
			var fit: Array = l[0].sides[own].placed.filter(func(b): return Blade.fits(l[0], l[0].sides[own], b))
			if fit.size():
				var uid: int = fit[g.pick(fit.size())].uid
				ok(range(0, 2 * n, 2).all(func(si): return si == own or not Blade.pick(l[0], si, uid) or Blade.bringer(l[0]) == null), "no teammate picks for player %d" % (own / 2 + 1))
				for st in l: ok(Blade.pick(st, own, uid), "player %d, whose unit had it, picks" % (own / 2 + 1))
		for st in l:
			Sim.startRound(st)
			while st.phase == "combat": Sim.tick(st, DT)
	var sig := func(st): return [st.round, st.blade.log, st.sides[0].towerHp, st.sides[1].towerHp, st.units.map(func(u): return [u.id, u.pos, u.lat, u.hp])]
	ok(sig.call(l[0]) == sig.call(l[1]), "%d players in step" % n)
	ok(l[0].blade.log.any(func(x): return x[0] > 0), "it was taken: %s" % [l[0].blade.log])

func _record() -> void:
	var foe := Sim.rollEnemy(4)
	var ends := []
	for i in 2:
		var st := Sim.newBattle(IDS, foe, {"twists": ["blade"], "ai": {}})
		Value.fight(st, Value.Rand.new(9), IDS)
		ends.append([Echo.fingerprint(st), st.blade.log])
	ok(ends[0] == ends[1], "the same battle comes out the same")
