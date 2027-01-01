# Oren Highwater's wave (dragon_tide.gd wave): once a round it throws every enemy 8 m back, stuns them for a second and heals his own units for 20% of their health. Who
# stays where they are, the lane's end, a split lane, the Sundered Field and the Sleeping Giant; what the Wavebreakers from his Pier make of
# it; and recorded battles. wave_net_test.gd plays it between copies of the game, battle_ui/tests/wave_button_test.gd presses the button.
extends "res://godot/tests/shots_test.gd"

const Echo := preload("res://godot/steam/echo_store.gd")
const OREN := {"rules": {"commander": "oren"}}

func run() -> bool:
	_when()
	_pushes()
	_stays()
	_heals()
	_strips()
	_asleep()
	for s in 3: _never_past(s)
	_breakers()
	_recorded()
	return true

# a lane with nobody on it yet, the round begun
func field(more := {}, player := OREN) -> Dictionary:
	var st := Sim.newBattle(["c_pier", "h_earth"], Sim.rollEnemy(3), {"player": player}.merged(more))
	Sim.startRound(st)
	st.units.clear(); Sim.indexUnits(st)
	for s in st.sides: s.towerCd = 1e9
	return st

# a unit who does nothing. pos counts from your tower
func stand(st: Dictionary, si: int, id: String, pos: float, lat := 0.0, more := {}) -> Sim.Unit:
	var d: Dictionary = GD.DEF[id]
	var spec: Dictionary = d.unit.duplicate(true)
	spec.merge(more, true)
	var u: Sim.Unit = Sim.makeUnit(st, si, spec, pos, null, d.faction, d.element, false, lat)
	u.spd = 0.0; u.cd = 1e9; u.maxHp = 1e5; u.hp = 5e4
	return u

func _when() -> void:
	var st := field()
	ok(Sim.DragonTide.canWave(st, 0) and Sim.DragonTide.wave(st, 0), "in a fight")
	ok(not Sim.DragonTide.canWave(st, 0) and not Sim.DragonTide.wave(st, 0), "once")
	Sim.endRound(st)
	ok(st.phase == "build" and not Sim.DragonTide.wave(st, 0), "not while building")
	Sim.startRound(st)
	ok(Sim.DragonTide.wave(st, 0), "and once more in the next round")
	st = field({}, {})
	ok(not Sim.DragonTide.canWave(st, 0) and not Sim.DragonTide.wave(st, 0), "nobody but Oren")

func _pushes() -> void:
	var st := field()
	var L: float = st.laneLen
	var by := Sim.cmdV(st.sides[0], "wave")
	ok(by == 8.0, "8 m: %s" % by)
	var flyer: Dictionary = GD.BUILDINGS.filter(func(b): return b.get("unit") != null and b.unit.kind == "flying")[0]
	var foes := [stand(st, 1, "o_earth", 3.0), stand(st, 1, "o_earth", 40.0, 5.0), stand(st, 1, flyer.id, 41.0), stand(st, 1, "o_earth", L - 3.0), stand(st, 1, "o_earth", L)]
	var mine := stand(st, 0, "h_earth", 39.0)
	tick(st)
	var was: Array = foes.map(func(e): return [e.pos, e.lat])
	var at := mine.pos
	foes[1].tg = mine
	ok(Sim.DragonTide.wave(st, 0), "it goes out")
	ok(range(5).all(func(i): return near(foes[i].pos, minf(L, was[i][0] + by)) and foes[i].lat == was[i][1]), "each 8 m back, flyers too, none past the end of the lane: %s, from %s" % [foes.map(func(e): return e.pos), was])
	ok(mine.pos == at and foes[1].tg == null, "his own stay, and nobody goes on striking who is out of reach now")
	ok(st.fx.any(func(f): return f.k == "wave"), "the screen hears of it")
	# whoever looks for a target finds them where they are now
	for e in foes: e.cd = 0.0
	var seen: Array = Sim.nearestN(st, 1, Sim.pt(mine), 12.0, 9, null)
	ok(seen.size() == 2 and foes[1] in seen and foes[2] in seen, "the lane's index knows: %d" % seen.size())
	tick(st, 5)
	ok(foes.all(func(e): return e.pos <= L), "nor later")

# the last boss, the giant once he is up, who can't be moved, and who is underground
func _stays() -> void:
	var st := field()
	var lord := stand(st, 1, "o_earth", 60.0); lord.lord = true
	var giant := stand(st, 1, "o_earth", 62.0); giant.giant = true
	var firm := stand(st, 1, "o_earth", 64.0, 0.0, {"traits": {"unstoppable": true}})
	var dug := stand(st, 1, "o_earth", 66.0); dug.dugT = 5.0
	var free := stand(st, 1, "o_earth", 68.0)
	Sim.DragonTide.wave(st, 0)
	ok([lord, giant, firm, dug].map(func(e): return e.pos) == [60.0, 62.0, 64.0, 66.0] and free.pos == 76.0, "the last boss, the giant, who can't be moved and who is underground stay: %s" % [st.units.map(func(e): return e.pos)])

func _heals() -> void:
	var st := field({"coop": [{"ids": ["h_earth"], "enemy": Sim.rollEnemy(4)}]})
	var tide := stand(st, 0, "c_pier", 30.0); var man := stand(st, 0, "h_earth", 32.0); var full := stand(st, 0, "h_earth", 34.0)
	var theirs := stand(st, 2, "h_earth", 36.0); var foe := stand(st, 1, "o_earth", 60.0)
	full.hp = full.maxHp * 0.95
	Sim.DragonTide.wave(st, 0)
	ok(near(foe.stunT, 1.0) and theirs.stunT == 0.0, "stunned for a second, his team is not")
	ok(near(tide.hp, 7e4) and near(man.hp, 7e4), "20%% of their health, whatever their faction: %s" % [[tide.hp, man.hp]])
	ok(full.hp == full.maxHp and full.shield == 0, "never more than full")
	ok(theirs.hp == 5e4 and foe.hp == 5e4, "not a partner's units, nor the enemy's")
	ok(foe.pos == 68.0, "in co-op it throws back the enemies of everybody")

func _strips() -> void:
	var st := field({"twists": ["riven"]})
	var foes := range(2).map(func(k): return stand(st, 1, "o_earth", 50.0, Sim.stripMid(st, k)))
	Sim.DragonTide.wave(st, 0)
	ok(range(2).all(func(k): return foes[k].pos == 58.0 and foes[k].strip == k and foes[k].lat == Sim.stripMid(st, k)), "Split Lane: on both lanes, and each stays on its own: %s" % [foes.map(func(e): return [e.pos, e.strip])])
	st = field({"sunder": true, "coop": [{"ids": ["h_earth"], "enemy": Sim.rollEnemy(4)}]})
	foes = range(2).map(func(k): return stand(st, 1 + 2 * k, "o_earth", 50.0, Sim.stripMid(st, k)))
	Sim.DragonTide.wave(st, 0)
	ok(foes.map(func(e): return e.pos) == [58.0, 50.0], "the Sundered Field: on his own lane only: %s" % [foes.map(func(e): return e.pos)])

# the giant sleeps in the middle: whoever is thrown back ends up before him or stays behind him, and still can't walk through
func _asleep() -> void:
	for from in [-9.0, -7.0, -3.0, -0.5, 0.5, 3.0, 5.0]:
		var st := field({"twists": ["giant"]})
		var g: Dictionary = st.giant
		g.hp = 1e9; g.max = 1e9
		var e := stand(st, 1, "o_earth", g.pos + from)
		var mine := stand(st, 0, "h_earth", g.pos - 14.0); mine.hp = 1e9; mine.maxHp = 1e9
		Sim.DragonTide.wave(st, 0)
		var before: bool = e.pos >= g.pos
		ok(near(e.pos, g.pos + from + 8.0) and (e.wall >= 0) == before, "from %s of him to %s, barred again: %s" % [from, e.pos - g.pos, e.wall])
		e.spd = 6.0; e.cd = 0.0
		var least := INF
		for i in 200: tick(st); least = minf(least, e.pos)
		ok(st.phase == "combat" and g.asleep, "he sleeps on")
		if before: ok(least >= g.pos and e.pos >= g.pos + float(st.twists.giant.half) - 1e-6, "from %s: it doesn't walk past him: %s" % [from, least - g.pos])
	# whole battles with the wave at any moment
func _never_past(s: int) -> void:
	var ids := ["c_pier", "h_earth", "d_frost", "o_shadow", "u_storm", "h_fire"]
	var st := Sim.newBattle(ids, Sim.rollEnemy(s + 1), {"player": {"rules": {"commander": "oren"}, "gold": 3000.0}, "twists": ["giant"]})
	var r := RandomNumberGenerator.new(); r.seed = s
	var past := 0; var sent := 0; var asleep := 0
	while st.phase != "over" and st.round < 8:
		_builds(st, ids)
		Sim.startRound(st)
		var at := r.randf_range(4.0, 24.0)
		while st.phase == "combat":
			if st.t >= at and Sim.DragonTide.wave(st, 0): sent += 1
			tick(st)
			if not st.giant.asleep: continue
			asleep += 1
			for u: Sim.Unit in st.units:
				if not u.flying and not u.dead and u.wall >= 0 and (u.pos > u.wall + 1e-6 if u.side == 0 else u.pos < u.wall - 1e-6): past += 1
	ok(sent > 3 and asleep > 100 and past == 0, "giant battle %d: %d waves, %d times past him" % [s, sent, past])

func _builds(st: Dictionary, ids: Array) -> void:
	for id in ids:
		if Sim.usedUp(st.sides[0], GD.DEF[id]): continue
		var at = spot(st.sides[0], GD.DEF[id])
		if at != null: Sim.place(st, 0, id, at[0], at[1], at[2])

# the Wavebreakers: blows in the 5 seconds after the wave, against as long without it
func _breakers() -> void:
	var by := func(path, wave: bool, secs: float) -> Array:
		var st := field()
		var traits: Dictionary = GD.DEF.c_pier.unit.traits.duplicate(true)
		var p: Dictionary = GD.DEF.c_pier.paths
		if path == "A": traits.surge = p.A.v
		if path == "B": traits.surf = p.B.v
		var u := stand(st, 0, "c_pier", 30.0, 0.0, {"traits": traits}); u.cd = 0.0
		var man := stand(st, 0, "h_earth", 30.0, 5.0); man.cd = 0.0
		var e := stand(st, 1, "o_earth", 32.0); var f := stand(st, 1, "o_earth", 32.0, 5.0)
		e.trUnstoppable = true; f.trUnstoppable = true   # they stay within reach
		if wave: Sim.DragonTide.wave(st, 0)
		var shield := u.shield
		tick(st, roundi(secs / DT))
		return [u.atk, man.atk, shield / u.maxHp]
	var usual: Array = by.call("", false, 5.0); var now: Array = by.call("", true, 5.0)
	ok(usual[0] >= 4 and absi(now[0] - 2 * usual[0]) <= 1, "twice as many blows for 5 seconds: %d, not %d" % [now[0], usual[0]])
	ok(now[1] == usual[1] and usual[1] > 0, "his other units strike as before: %d, %d" % [now[1], usual[1]])
	ok(absi(by.call("", true, 12.0)[0] - by.call("", false, 12.0)[0] - usual[0]) <= 1, "and no longer than that")
	ok(absi(by.call("A", true, 12.0)[0] - by.call("", false, 12.0)[0] - by.call("", false, 8.0)[0]) <= 1, "Long swell: 8 seconds")
	ok(now[2] == 0.0 and near(by.call("B", true, 1.0)[2], 0.3), "Surf: a 30% shield")
	# a Moonray beside them (Moonrise: 15% for 3 seconds) doesn't make the 5 seconds longer
	var w := stand(field(), 0, "c_pier", 30.0)
	Sim.DragonTide.hasten(w, 1.0, 5.0)
	for i in 80: w.countDown(0.05)
	Sim.DragonTide.hasten(w, 0.15, 3.0)
	ok(near(w.quickP, 1.0) and absf(w.quickT - 1.0) < 1e-6, "4 seconds in there is one left: %s" % w.quickT)
	for i in 21: w.countDown(0.05)
	Sim.DragonTide.hasten(w, 0.15, 3.0)
	ok(near(w.quickP, 0.15) and near(w.quickT, 3.0), "the weaker one counts after that")
	# as his Pier really makes them
	var st := Sim.newBattle(["c_pier"], Sim.rollEnemy(3), {"player": {"rules": {"commander": "oren"}, "gold": 9000.0}})
	_builds(st, ["c_pier"])
	Sim.startRound(st)
	var crew: Array = st.units.filter(func(u): return u.side == 0)
	Sim.DragonTide.wave(st, 0)
	ok(crew.size() == 3 and crew.all(func(u): return u.quickT == 5.0 and u.quickP == 1.0), "the Pier's three")

# a recorded battle holds the waves and plays the same again; one that never was is refused
func _recorded() -> void:
	var ids := ["c_pier", "h_earth", "o_earth", "d_frost"]
	var setup := {"playerIds": ids, "enemy": Sim.rollEnemy(9), "opts": {"player": OREN.duplicate(true)}}
	var rec := Echo.begin({"run_seed": 5, "node_id": 3, "floor": 2, "name": "", "at": 0}, setup)
	var st := Sim.newBattle(setup.playerIds, setup.enemy, setup.opts)
	var sent := []
	while st.phase != "over" and st.round < 60:
		_builds(st, ids)
		Sim.startRound(st)
		if st.round == 2: Sim.DragonTide.wave(st, 0); sent.append(st.round)   # before the round's first tick
		while st.phase == "combat":
			if st.tickN % 31 == 0 and st.bySide[1].size(): Sim.aimTower(st, 0, st.bySide[1][0].id)   # targets between them, now and then in the same tick
			if st.t > 7.0 and st.round != 3 and Sim.DragonTide.wave(st, 0): sent.append(st.round)
			Sim.tick(st, 0.05)
	var held: Array = rec.acts.filter(func(a): return a[1] == "wave")
	ok(sent.size() > 2 and held.map(func(a): return a[0]) == sent and held.all(func(a): return a.size() == 3), "they are recorded: %s" % [held])
	rec = JSON.parse_string(JSON.stringify(Echo.finish(rec, st.winner == 0)))
	var c := Echo.check(rec)
	ok(c.ok and c.fingerprint == Echo.fingerprint(st), "and it plays the same again: " + str(c.why))
	var at: int = range(rec.acts.size()).filter(func(i): return rec.acts[i][1] == "wave")[0]
	var other := func(what: String, change: Callable) -> void:
		var e: Dictionary = rec.duplicate(true)
		change.call(e)
		ok(not Echo.check(e).ok, "refused: " + what)
	other.call("twice in a round", func(e): e.acts.insert(at + 1, [e.acts[at][0], "wave", e.acts[at][2] + 40]))
	other.call("twice in a tick", func(e): e.acts.insert(at + 1, e.acts[at].duplicate()))
	other.call("at a tick of another round", func(e): e.acts[at][2] = 0)
	other.call("without a tick", func(e): e.acts[at].resize(2))
	other.call("under another commander", func(e): e.setup.opts.player.rules.commander = "magra")
