# The Outpost, an elite's own twist (Evan, 2026-12-30: "whoever holds the halfway point spawns units there"): how it is taken, held and lost, who may
# pick which buildings and when, where their units then stand, that the enemy uses it, that co-op copies stay in step and that a recorded battle plays
# again the same. The screen's side is in battle_ui/tests/outpost_test.gd, which elite has it in elite_fights_test.gd.
extends "res://godot/tests/test.gd"

const Value := preload("res://godot/bots/value_bot.gd")
const Echo := preload("res://godot/steam/echo_store.gd")
const IDS := ["h_fire", "h_frost", "o_fire", "e_earth", "d_frost", "u_shadow"]
const O := Sim.Outpost

func run() -> bool:
	_lane()
	_take()
	_pick()
	_spawn()
	_enemy()
	for n in [2, 4]: _team(n)
	_record()
	return true

func battle(s := 3, twists := ["outpost"], more := {}) -> Dictionary:
	return Sim.newBattle(IDS, Sim.rollEnemy(s), {"twists": twists}.merged(more))

func put(st: Dictionary, si: int, id: String):
	var side: Sim.SideState = st.sides[si]
	side.gold = 99990.0; Sim.setUnlocked(side, 9)
	var at = Value.spot(side, GD.DEF[id])
	return Sim.place(st, si, id, at[0], at[1], at[2]) if at != null else null

func _lane() -> void:
	var a := battle(); var b := battle(3, [])
	ok(is_equal_approx(a.laneLen, b.laneLen * a.twists.outpost.lane) and O.pos(a) == a.laneLen / 2, "a longer lane, the outpost halfway: %s" % a.laneLen)
	ok(not O.on(b) and not b.has("outpost") and a.outpost.team == -1, "no other battle has one, and it starts as nobody's")

# units put down by hand: [side, how far from the middle, health]
func stand(st: Dictionary, l: Array) -> Array:
	st.units = []
	var out := []
	for x in l:
		var u := Sim.makeUnit(st, x[0], GD.DEF.h_fire.unit, O.pos(st) + x[1], 0, "Humans", "Fire", false, null)
		u.hp = x[2]; u.shield = 0.0; out.append(u)
	return out

func pass_(st: Dictionary, secs: float) -> void:
	for i in roundi(secs / 0.05):
		st.erase("posIndex"); Sim.indexUnits(st)
		O.step(st, 0.05)

func _take() -> void:
	var st := battle()
	var v: Dictionary = st.twists.outpost
	stand(st, [[0, 0.0, 100.0]]); pass_(st, v.take - 0.1)
	ok(st.outpost.team == -1 and st.outpost.by == 0 and O.share(st) > 0.9, "alone there, it is nearly yours")
	pass_(st, 0.2)
	ok(st.outpost.team == 0 and st.outpost.by == -1 and O.share(st) == 0.0, "and then it is")
	ok(st.fx.any(func(f): return f.k == "outpost" and f.s == 0), "which the screen hears of")
	stand(st, []); pass_(st, 30)
	ok(st.outpost.team == 0, "nobody has to stay")
	stand(st, [[1, v.r + 1.0, 500.0]]); pass_(st, 10)
	ok(st.outpost.team == 0 and st.outpost.t == 0.0, "too far off to count")
	stand(st, [[1, v.r - 0.5, 100.0], [0, 0.0, 100.0]]); pass_(st, 10)
	ok(st.outpost.team == 0 and st.outpost.t == 0.0 and st.outpost.both, "an even fight changes nothing")
	stand(st, [[1, 0.0, 100.0], [0, 0.0, 10.0]]); pass_(st, v.take * 0.5)
	var half: float = O.share(st)
	ok(st.outpost.by == 1 and half > 0.4 and half < 0.6, "the bigger army takes it, also in a fight: %s" % half)
	stand(st, [[1, 0.0, 100.0], [0, 0.0, 100.0]]); pass_(st, 2)
	ok(is_equal_approx(O.share(st), half), "while it is even it stands still")
	stand(st, []); pass_(st, v.take)
	ok(O.share(st) == 0.0 and st.outpost.by == -1 and st.outpost.team == 0, "with nobody there it runs back")
	stand(st, [[1, 0.0, 100.0]]); pass_(st, v.take + 0.1)
	ok(st.outpost.team == 1, "and it changes hands")
	var hid: Sim.Unit = stand(st, [[0, 0.0, 100.0]])[0]
	hid.cloaked = true
	pass_(st, v.take + 1); ok(st.outpost.team == 1, "one in Stealth doesn't take it")

func _pick() -> void:
	var st := battle()
	var n := int(st.twists.outpost.n)
	var bs := range(3).map(func(i): return put(st, 0, IDS[i]))   # as many as the smallest base surely has room for
	var on := func() -> Array: return bs.map(func(b): return b.ahead > 0)
	ok(n == 2 and on.call() == [true, true, false], "the first two placed are picked: %s" % [on.call()])
	var gold: float = st.sides[0].gold
	ok(O.setAhead(st, 0, bs[2].uid, true) and on.call() == [false, true, true] and st.sides[0].gold == gold, "one more, for free, and the earliest makes room: %s" % [on.call()])
	ok(O.setAhead(st, 0, bs[1].uid, false) and on.call() == [false, false, true], "a pick can be taken back")
	ok(not O.setAhead(st, 0, bs[2].uid, true) and not O.setAhead(st, 0, 999, true), "nothing to change, no such building")
	var aura = put(st, 0, "u_shadow")
	ok(aura == null or aura.def.kind == "spawner" or (aura.ahead == 0 and not O.setAhead(st, 0, aura.uid, true)), "one that sends nobody can't be picked")
	Sim.sell(st, 0, bs[2].uid); var e = put(st, 0, IDS[2])
	ok(e != null and e.ahead > 0, "a new one takes a free place")
	Sim.startRound(st)
	ok(not O.setAhead(st, 0, bs[0].uid, true), "not while they fight")
	var plain := battle(3, [])
	var p = put(plain, 0, IDS[0])
	ok(p.ahead == 0 and not O.setAhead(plain, 0, p.uid, true), "any other battle has nothing to pick")

# the picked ones of the team that holds it stand there as the round begins, everyone else at home
func _spawn() -> void:
	for team in [-1, 0, 1]:
		var st := battle()
		for i in 4: put(st, 0, IDS[i])
		st.outpost.team = team
		Sim.startRound(st)
		for si in 2:
			var ahead: Array = O.picked(st.sides[si]).map(func(b): return b.uid)
			var mine: Array = st.units.filter(func(u): return u.side == si)
			ok(mine.size() > 0 and ahead.size() in [2 - si, 2], "side %d sends units" % si)
			for u in mine:
				var home: float = u.pos if si == 0 else st.laneLen - u.pos
				var there: bool = absf(u.pos - O.pos(st)) < 9.0
				ok(there == (team == si and ahead.has(u.src)) and (there or home < 12.0), "held by %d: side %d's stand %s from home" % [team, si, home])

func _enemy() -> void:
	var used := 0
	for s in 6:
		var st := battle(s)
		var g := Value.Rand.new(s)
		for r in 5:
			if st.phase == "over": break
			Value.build(st, g, IDS)
			Sim.startRound(st)
			var l: Array = O.picked(st.sides[1]); used += l.size()
			ok(l.size() == mini(2, st.sides[1].placed.filter(func(b): return b.def.kind == "spawner").size()), "the enemy uses all its places: %d" % l.size())
			while st.phase == "combat": Sim.tick(st, 0.05)
	ok(used > 20, "it picks")

func _team(n: int) -> void:
	var l := []
	for k in 2:
		var coop := range(n - 1).map(func(i): return {"ids": IDS, "enemy": Sim.rollEnemy(20 + i), "player": {}, "foe": {}})
		l.append(battle(8, ["outpost"], {"coop": coop, "ai": {}}))
	var g := Value.Rand.new(5)
	for r in 6:
		if l[0].phase == "over": break
		for p in n:
			for st in l: put(st, 2 * p, IDS[(r + p) % IDS.size()])
			for b in l[0].sides[2 * p].placed.duplicate():
				if b.def.kind == "spawner" and g.next() < 0.4:
					var yes: bool = b.ahead == 0
					for st in l: O.setAhead(st, 2 * p, b.uid, yes)
			ok(O.picked(l[0].sides[2 * p]).size() <= 2, "each player their own two")
		for st in l:
			Sim.startRound(st)
			while st.phase == "combat": Sim.tick(st, 0.05)
	var sig := func(st): return [st.round, st.sides[0].towerHp, st.sides[1].towerHp, st.outpost, st.units.map(func(u): return [u.id, u.pos, u.lat, u.hp]), st.sides.map(func(s): return s.placed.map(func(b): return [b.uid, b.ahead]))]
	ok(sig.call(l[0]) == sig.call(l[1]), "%d players in step" % n)

func _record() -> void:
	var foe := Sim.rollEnemy(4)
	var setup := {"playerIds": IDS, "enemy": foe, "opts": {"twists": ["outpost"], "ai": {}}}
	var rec := Echo.begin({"run_seed": 1}, setup)
	var st := Sim.newBattle(IDS, foe, setup.opts)
	var g := Value.Rand.new(9)
	while st.phase != "over" and st.round < 60:
		Value.build(st, g, IDS)
		for b in st.sides[0].placed: if b.def.kind == "spawner" and g.next() < 0.3: O.setAhead(st, 0, b.uid, b.ahead == 0)
		Sim.startRound(st)
		while st.phase == "combat": Sim.tick(st, 0.05)
	ok(rec.acts.any(func(a): return a[1] == "ahead"), "picks are recorded")
	var res := Echo.check(JSON.parse_string(JSON.stringify(Echo.finish(rec, st.winner == 0))))
	ok(res.ok, "it plays again the same: " + str(res.why))
