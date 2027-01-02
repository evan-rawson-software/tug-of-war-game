# What a tower shoots at (Evan, 2026-12-25: "Players should be able to select their tower and change what it is attacking. [...] In coop, the tower
# should fire once per player but not always at the same exact time. Each player controls their own tower target"): the pick, what
# happens when it falls, hides or is out of reach, Ser Odrane's second shot, a team's shots and what they deal together, where
# they start, and recorded battles. tower_aim_net_test.gd plays it between copies of the game.
extends "res://godot/tests/shots_test.gd"

const Echo := preload("res://godot/steam/echo_store.gd")
const Tower := preload("res://godot/battle/battle_tower.gd")

func run() -> bool:
	_pick()
	_loses_it()
	_who()
	_odrane()
	_song()
	for n in [2, 3, 4]: _team(n)
	_whole_shots()
	_foe_shots()
	_bounty()
	_starts()
	_recorded()
	return true

# a lane with the player's tower ready to fire, for a team of n
func ready(n := 1, player := {}) -> Dictionary:
	var coop := range(n - 1).map(func(i): return {"ids": ["h_earth"], "enemy": Sim.rollEnemy(4 + i)})
	var st := Sim.newBattle(["h_earth"], Sim.rollEnemy(3), {"coop": coop, "player": player})
	Sim.startRound(st)
	st.units.clear(); Sim.indexUnits(st)
	for s in st.sides: s.towerCd = 0.0 if s.team == 0 else 1e9
	return st

# an enemy at pos from your tower, who does nothing
func foe(st: Dictionary, pos: float, hp := 1e5, id := "o_earth") -> Sim.Unit:
	var u: Sim.Unit = Sim.makeUnit(st, 1, GD.DEF[id].unit.duplicate(true), pos, null, GD.DEF[id].faction, GD.DEF[id].element, false, 0.0)
	u.spd = 0.0; u.cd = 1e9; u.hp = hp; u.maxHp = hp
	return u

# whom the next shot goes to
func next(st: Dictionary) -> Array:
	for s in st.sides: s.towerCd = 0.0 if s.team == 0 else 1e9
	st.shots.clear()
	tick(st)
	return st.shots.filter(func(s): return s.by == null).map(func(s): return s.tgt)

func _pick() -> void:
	var st := ready()
	var a := foe(st, 8.0); var b := foe(st, 20.0); var far := foe(st, 40.0)
	ok(next(st) == [a], "nobody picked: the nearest")
	ok(Sim.aimTower(st, 0, b.id) and next(st) == [b] and next(st) == [b], "the picked one, and again")
	ok(Sim.aimTower(st, 0, far.id) and next(st) == [a], "one out of reach can be picked: until it comes, the nearest")
	far.pos = 27.0; ok(next(st) == [far], "and then that one")
	ok(Sim.aimTower(st, 0, 0) and next(st) == [a], "back to the nearest")
	var own: Sim.Unit = put(st, grunt(), 0, 10.0, 0.0, true)
	ok(not Sim.aimTower(st, 0, own.id) and not Sim.aimTower(st, 0, 99999) and st.sides[0].aim == 0, "not one of your own, nor nobody")
	st.phase = "build"
	ok(not Sim.aimTower(st, 0, b.id), "only in a fight")
	ok(next(ready()) == [], "nobody there: no shot")

func _loses_it() -> void:
	var st := ready()
	var a := foe(st, 8.0); var b := foe(st, 20.0, 1.0)
	Sim.aimTower(st, 0, b.id)
	next(st); tick(st, flight("tower"))
	ok(b.dead, "the picked one falls")
	ok(next(st) == [a] and st.sides[0].aim == 0, "then the nearest again")
	var c := foe(st, 20.0)
	Sim.aimTower(st, 0, c.id)
	c.cloaked = true; ok(next(st) == [a] and st.sides[0].aim == c.id, "in Stealth: the nearest meanwhile")
	c.cloaked = false; ok(next(st) == [c], "and it again once it shows")
	c.dugT = 5.0; ok(next(st) == [a], "underground: the same")
	c.dugT = 0.0
	Sim.endRound(st); Sim.startRound(st)
	ok(st.sides[0].aim == c.id and next(st) == [c], "the pick lasts into the next round")

func _who() -> void:
	var st := ready()
	foe(st, 8.0)
	var fly := foe(st, 20.0, 1e5, GD.BUILDINGS.filter(func(b): return b.get("unit") != null and b.unit.kind == "flying")[0].id)
	ok(fly.flying and Sim.aimTower(st, 0, fly.id) and next(st) == [fly], "flyers can be picked")
	var hid := foe(st, 12.0); hid.cloaked = true
	ok(not Sim.aimTower(st, 0, hid.id) and st.sides[0].aim == fly.id, "one in Stealth can't be, and the old pick stays")
	var lord := foe(st, 24.0); lord.lord = true
	ok(Sim.aimTower(st, 0, lord.id) and next(st) == [lord], "the last boss can be picked once he is out")

func _odrane() -> void:
	var st := ready(1, {"rules": {"commander": "odrane"}})
	var a := foe(st, 8.0); var b := foe(st, 14.0); var c := foe(st, 20.0)
	ok(next(st) == [a, b], "Odrane: the two nearest")
	Sim.aimTower(st, 0, c.id); ok(next(st) == [c, a], "Odrane: the picked one and the nearest other")
	Sim.aimTower(st, 0, a.id); ok(next(st) == [a, b], "Odrane: never the same one twice")

# the Spiresingers' shots go where the singer strikes, whatever is picked
func _song() -> void:
	for n in [1, 2]:
		var st := ready(n)
		var a := foe(st, 8.0); var b := foe(st, 70.0)
		Sim.aimTower(st, 0, a.id)
		for s in st.sides: s.towerCd = 1e9
		var d: Dictionary = GD.COMMANDER_BUILDINGS.filter(func(x): return x.get("unit") != null and x.unit.traits.has("song"))[0]
		var u: Sim.Unit = Sim.makeUnit(st, 0, d.unit.duplicate(true), 62.0, null, d.faction, d.element, false, 0.0)
		u.spd = 0.0
		var got := []
		for i in 400:
			tick(st)
			for s in st.shots: if s.by == null and not s in got: got.append(s)
			if got.size(): break
		ok(got.size() > 0 and got.all(func(s): return s.tgt == b and s.gun == -1), "%d players: the song's shot goes to the singer's own target" % n)

func _team(n: int) -> void:
	var st := ready(n)
	var foes := range(n + 1).map(func(i): return foe(st, 8.0 + i * 4))
	var at := []; at.resize(n); for p in n: at[p] = []
	for p in range(1, n): ok(Sim.aimTower(st, 2 * p, foes[p].id), "player %d picks" % (p + 1))
	var together := 0
	for i in 1200:
		var had: Array = st.shots.duplicate()
		tick(st)
		var now: Array = st.shots.filter(func(s): return not s in had)
		if now.size() > 1: together += 1
		for s in now:
			var p: int = s.gun >> 1
			at[p].append(st.tickN)
			ok(s.tgt == foes[p] and s.owner == 0, "%d players: player %d's shot goes to their own target" % [n, p + 1])
		st.t = 1.0   # the round goes on
	for p in n:
		ok(absf(at[p].size() - 1200 * 0.05 / Sim.C("towerIvl")) < 5, "%d players: player %d shoots as often as one tower does (%d)" % [n, p + 1, at[p].size()])
	ok(range(1, n).all(func(p): return at[p][0] != at[0][0]) or at.map(func(l): return l[0]).max() > at.map(func(l): return l[0]).min(), "they don't all start at once: %s" % [at.map(func(l): return l[0])])
	ok(together < at[0].size() * 0.5 * n, "and seldom shoot in the same moment (%d of %d)" % [together, at[0].size()])
	var gaps := {}
	for i in range(1, at[0].size()): gaps[at[0][i] - at[0][i - 1]] = true
	ok(gaps.size() > 1, "nor always as far apart: %s" % [gaps.keys()])
	Sim.aimTower(st, 2, 0); ok(st.sides[0].aim == 0 and (n < 3 or st.sides[4].aim == foes[2].id), "one player's pick is theirs alone")

# every player's shot deals what a tower of your own does, with its upgrades and its element (Evan, 2026-12-26: "Each coop tower attack does full
# single player equivalent damage")
func _whole_shots() -> void:
	var dealt := []
	for n in [1, 2, 3, 4]:
		var st := ready(n)
		var e := foe(st, 10.0, 1e7)
		for i in 2400: tick(st); st.t = 1.0
		dealt.append(e.maxHp - e.hp)
	ok(range(4).all(func(i): return absf(dealt[i] / dealt[0] / (i + 1) - 1.0) < 0.03), "as much damage a second for each player as alone: %s" % [dealt.map(func(d): return roundi(d / 120.0))])
	for el in ["", "Fire", "Frost", "Storm", "Earth", "Shadow", "Light"]:
		var hits := []
		for n in [1, 2, 3, 4]:
			var st := ready(n)
			var e := foe(st, 10.0, 1e7)
			for tw in st.sides: if tw.team == 0: tw.towerDmgBonus = 38.0; tw.towerEl = el
			var got := {}
			for i in 200:
				var had: float = e.hp; var shots: int = st.shots.size()
				tick(st); st.t = 1.0
				if e.hp < had and shots - st.shots.size() <= 1: got[roundi(had - e.hp)] = true
			hits.append(got.keys().min())
		ok(hits.all(func(h): return h == hits[0]) and hits[0] > 60, "%s: a shot with upgrades hits as hard in every team: %s" % [el if el else "no element", hits])

# the enemy's tower: one whole shot for every player too, all at the nearest (Evan, 2027-01-01: "Add the shots")
func _foe_shots() -> void:
	for n in [1, 2, 3, 4]:
		var st := ready(n)
		for s in st.sides: s.towerCd = 0.0 if s.idx == 1 else 1e9
		var spec: Dictionary = GD.DEF.h_earth.unit.duplicate(true)
		var near := Sim.makeUnit(st, 0, spec, st.laneLen - 8.0, null, null, null, false, 0.0)
		var far := Sim.makeUnit(st, 0, spec, st.laneLen - 14.0, null, null, null, false, 0.0)
		for u in [near, far]: u.spd = 0.0; u.cd = 1e9; u.hp = 1e7; u.maxHp = 1e7
		var shots := 0
		var hits := {}
		for i in 1200:
			var had: Array = st.shots.duplicate()
			var hp: float = near.hp
			tick(st); st.t = 1.0
			var now: Array = st.shots.filter(func(s): return not s in had)
			ok(now.all(func(s): return s.by == null and s.owner == 1 and s.tgt == near), "%d players: the enemy's tower shoots at the nearest" % n)
			shots += now.size()
			if near.hp < hp: hits[roundi(hp - near.hp)] = true
		ok(absf(shots - n * 1200 * 0.05 / Sim.C("towerIvl")) < 3, "%d players: the enemy's tower shoots once for each (%d)" % [n, shots])
		ok(hits.size() == 1 and far.hp == far.maxHp, "%d players: each a whole shot: %s" % [n, hits.keys()])

# a kill by any player's shot is the tower's: half the bounty, shared by the team
func _bounty() -> void:
	for n in [1, 2, 3, 4]:
		var st := ready(n)
		var e := foe(st, 10.0, 1.0)
		foe(st, 20.0)   # so that the round goes on
		e.bounty = 8 * n
		var had: Array = st.sides.map(func(s): return s.gold)
		for i in 60: tick(st)
		var got := range(n).map(func(p): return st.sides[2 * p].gold - had[2 * p])
		ok(e.dead and got.all(func(g): return g == 4), "%d players: half its gold, shared evenly: %s" % [n, got])

# where the game draws them from: a point of each player's, or the ones the model names
func _starts() -> void:
	for n in [1, 2, 4]:
		var v = View.instantiate(); root.add_child(v); v.auto_draw = false
		var st := ready(n)
		v.show_battle(st); v.fx.team = n; v.draw(0.05)
		var tw = v.field.towers[0]
		var from: Array = range(n).map(func(p): return tw.muzzle(p, n))
		ok(n > 1 or from[0] == tw.top, "alone: from the crystal")
		ok(range(n).all(func(p): return from.count(from[p]) == 1), "%d players: a point each" % n)
		foe(st, 15.0)
		for i in 40:
			tick(st); v.draw(0.05)
			for s in v.fx._shots:
				if s.tower and s.shot.gun >= 0: ok(s.from.distance_to(tw.muzzle(s.shot.gun >> 1, n)) < 0.4, "%d players: player %d's arrow leaves from their point" % [n, (s.shot.gun >> 1) + 1])
		tw._points(n)
		for p in n: tw.shot_points[p].position = Vector3(p, 2, 3)
		ok(range(n).all(func(p): return tw.muzzle(p, n) == tw.position + Vector3(p, 2, 3)), "the model's own points come first")
		v.free()

# a recorded battle holds the picks, and plays the same again
func _recorded() -> void:
	var ids := ["h_fire", "h_earth", "o_earth", "d_frost"]
	var setup := {"playerIds": ids, "enemy": Sim.rollEnemy(9), "opts": {"player": {}}}
	var rec := Echo.begin({"run_seed": 5, "node_id": 3, "floor": 2, "name": "", "at": 0}, setup)
	var st := Sim.newBattle(setup.playerIds, setup.enemy, setup.opts)
	var picks := 0
	while st.phase != "over" and st.round < 60:
		for id in ids:
			var at = spot(st.sides[0], GD.DEF[id])
			if at != null: Sim.place(st, 0, id, at[0], at[1], at[2])
		Sim.startRound(st)
		while st.phase == "combat":
			if st.tickN % 37 == 0:
				var l: Array = st.bySide[1].filter(func(e): return Sim.towerSees(e) and e.pos < 30)
				if l.size() and Sim.aimTower(st, 0, l[st.tickN % l.size()].id): picks += 1
			Sim.tick(st, 0.05)
	ok(picks > 5 and rec.acts.any(func(a): return a[1] == "aim"), "picks are recorded (%d)" % picks)
	rec = JSON.parse_string(JSON.stringify(Echo.finish(rec, st.winner == 0)))
	var c := Echo.check(rec)
	ok(c.ok and c.fingerprint == Echo.fingerprint(st), "and it plays the same again: " + str(c.why))
	for a in rec.acts: if a[1] == "aim": a[2] = 99999; break
	ok(not Echo.check(rec).ok, "a target that isn't there is refused")
