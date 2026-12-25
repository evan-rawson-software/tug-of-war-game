# Shots strike when they arrive (Evan, 2026-12-23): nothing happens to the target before that; a shot whose target falls first comes
# down where it fell and hurts nobody (splash still strikes who stands there), not the enemy tower; and the game draws it so.
extends "res://godot/tests/test.gd"

const View := preload("res://godot/battle/battle_view.tscn")
const L := preload("res://godot/battle/battle_lane.gd")
const DT := 0.05

func _initialize() -> void:
	await process_frame      # nodes get ready once the tree runs
	super()

func run() -> bool:
	var shooters := []
	for b in GD.BUILDINGS + GD.COMMANDER_BUILDINGS + GD.UNIQUE_BUILDINGS:
		if b.get("unit") != null and b.unit.rng > 4 and not b.unit.traits.get("spray", false): shooters.append(b)
	ok(shooters.size() >= 12, "there are units that shoot: %d" % shooters.size())
	for b in shooters:
		for side in 2:
			_strikes(b, side)
			_falls_first(b, side)
	_at_once()
	_towers()
	_shooter_falls()
	_goblin()
	_volley()
	_misses()
	_ends()
	for speed in [1, 2, 4]: _drawn(shooters, speed)
	_big_arrow()
	return true

var end: float:   # where the enemy's tower stands
	get: return Sim.C("laneLen")

func lane() -> Dictionary:
	var st := Sim.newBattle(["h_earth"], Sim.rollEnemy(3))
	Sim.startRound(st)
	st.units.clear()
	Sim.indexUnits(st)
	for s in st.sides: s.towerCd = 1e9   # the towers hold their fire
	return st

# a unit of building b's on the lane; the ones to be shot at (idle) neither walk nor strike
func put(st: Dictionary, b: Dictionary, side: int, pos: float, lat := 0.0, idle := false, hp := 1e5) -> Sim.Unit:
	var u: Sim.Unit = Sim.makeUnit(st, side, b.unit.duplicate(true), pos if side == 0 else end - pos, null, b.faction, b.element, false, lat)
	u.cd = 0.0
	if idle:
		u.spd = 0.0; u.cd = 1e9; u.hp = hp; u.maxHp = hp
	return u

func tick(st: Dictionary, n := 1) -> void:
	for i in n: Sim.tick(st, DT)

func flight(kind: String) -> int:
	return roundi(Sim.shotTime(kind) / DT)

# who can be shot at by anyone: a Grunt
func grunt() -> Dictionary: return GD.DEF.o_earth if GD.DEF.o_earth.get("unit") != null else GD.DEF.h_earth

func _strikes(b: Dictionary, side: int) -> void:
	var st := lane()
	var u := put(st, b, side, 45.0)
	var e := put(st, grunt(), 1 - side, end - 45.0 - u.rng * 0.6, 0.0, true)
	var who := "%s, side %d" % [u.name, side]
	tick(st)
	ok(st.shots.size() == 1 and u.atk == 1, who + " sends one shot")
	var n := flight(u.kind)
	ok(n >= 2, who + "'s shot takes time")
	tick(st, n - 1)
	ok(e.hp == e.maxHp and e.slowT <= 0 and e.markT <= 0 and e.burnT <= 0 and e.weakT <= 0 and u.dmgDone == 0 and st.sides[side].dealt.values().all(func(x): return x == 0), who + " does nothing before it arrives")
	tick(st)
	ok(e.hp < e.maxHp, who + " strikes when it arrives")
	if u.traits.get("slow", false): ok(e.slowT > 0, who + " slows then")
	if u.traits.get("mark", false): ok(e.markT > 0, who + " marks then")

func _falls_first(b: Dictionary, side: int) -> void:
	var st := lane()
	var u := put(st, b, side, 45.0)
	var at: float = end - 45.0 - u.rng * 0.6
	var e := put(st, grunt(), 1 - side, at, 0.0, true)
	var near_by := []
	for x in [[1.5, 0.0], [-1.0, 1.4], [0.0, -1.6], [2.0, 1.5]]: near_by.append(put(st, grunt(), 1 - side, at - x[0], x[1], true))
	u.tg = e; u.tt = 1.0
	tick(st)
	var who := "%s, side %d" % [u.name, side]
	ok(st.shots.size() == 1 and st.shots[0].tgt == e, who + " shoots at it")
	var life := [st.sides[0].towerHp, st.sides[1].towerHp]
	u.cd = 1e9
	e.dead = true
	tick(st, flight(u.kind) + 2)
	ok(st.shots.is_empty(), who + ": the shot comes down")
	ok([st.sides[0].towerHp, st.sides[1].towerHp] == life, who + ": it doesn't go for the tower")
	var hurt := near_by.filter(func(x): return x.hp < x.maxHp).size()
	if u.traits.get("splash") != null: ok(hurt > 0 and hurt <= int(GD.CFG.splashCap), who + ": its splash strikes who stands there, up to the cap: %d" % hurt)
	else: ok(hurt == 0, who + ": it hurts nobody else: %d" % hurt)

# blows from up close and a Firebrand's breath
func _at_once() -> void:
	for id in ["h_earth", "d_fire"]:
		var st := lane()
		var u := put(st, GD.DEF[id], 0, 45.0)
		var e := put(st, grunt(), 1, end - 45.0 - u.rng * 0.6, 0.0, true)
		tick(st)
		ok(st.shots.is_empty() and e.hp < e.maxHp, u.name + " strikes at once")

func _towers() -> void:
	for side in 2:
		var st := lane()
		for s in st.sides: s.towerCd = 0.0
		var e := put(st, grunt(), 1 - side, end - 10.0, 0.0, true, 25.0)
		var by := put(st, grunt(), 1 - side, end - 11.0, 1.0, true)
		var n := flight("tower")
		tick(st)
		ok(st.shots.size() == 1 and st.shots[0].tgt == e, "tower %d shoots at the nearest" % side)
		tick(st, n - 1)
		ok(e.hp == e.maxHp, "tower %d's shot is still on its way" % side)
		tick(st)
		ok(e.dead and by.hp == by.maxHp, "then it strikes, and nobody else")
		var foe: Sim.SideState = st.sides[1 - side]
		var life := foe.towerHp
		var u := put(st, GD.DEF.h_fire, 1 - side, end - 10.0)
		tick(st)
		ok(st.shots.any(func(s): return s.by == u and s.tgt == null) and st.sides[side].towerHp == st.sides[side].towerMaxHp, "a shot at the tower is on its way")
		tick(st, flight(u.kind))
		ok(st.sides[side].towerHp < st.sides[side].towerMaxHp and foe.towerHp == life, "and strikes it when it arrives")

func _shooter_falls() -> void:
	var st := lane()
	var s: Sim.SideState = st.sides[0]
	s.gold = 1e6; open_all(s); s.loadout.append(GD.DEF.h_fire)
	st.phase = "build"
	var b = Sim.place(st, 0, "h_fire", 2, 2)
	st.phase = "combat"
	ok(b != null, "a building to count for")
	if b == null: return
	var u := put(st, GD.DEF.h_fire, 0, 45.0)
	u.src = b.uid
	var e := put(st, grunt(), 1, end - 45.0 - 8.0, 0.0, true, 1.0)
	tick(st)
	u.dead = true
	tick(st, flight(u.kind))
	ok(e.dead and b.kills == 1 and b.dmgDone > 0, "a shot outlives its shooter, and its building gets the kill")

func _goblin() -> void:
	var st := lane()
	var u := put(st, GD.DEF.o_fire, 0, 45.0)
	u.atk = 1
	put(st, grunt(), 1, end - 45.0 - 12.0, 0.0, true)
	tick(st, flight(u.kind))
	ok(not st.units.any(func(x): return x.name == "Flung Goblin"), "the goblin is still on its stone")
	tick(st)
	ok(st.units.any(func(x): return x.name == "Flung Goblin"), "and gets off where it lands")

# Opening volley: an arrow for each enemy in reach, up to the cap, drawn, and it hurts when it strikes
func _volley() -> void:
	var v = View.instantiate(); root.add_child(v); v.auto_draw = false; v.overlay.visible = false
	var st := lane()
	v.show_battle(st)
	var u := put(st, GD.DEF.h_fire, 0, 45.0, 0.0, true)
	Sim.setTraits(u, u.traits.merged({"volley": 1.0}))
	var foes := range(4).map(func(i): return put(st, grunt(), 1, end - 45.0 - 6.0 - i, i - 1.5, true))
	v.alpha = 0.0; v.draw(0.0)
	Sim.openingVolley(st)
	var cap := int(GD.CFG.splashCap)
	ok(st.shots.size() == cap and foes.all(func(e): return e.hp == e.maxHp), "a volley of %d arrows, and nobody is hurt yet" % st.shots.size())
	var n := flight(u.kind)
	for i in n:
		tick(st); v.draw(DT)
		if i < n - 1:
			ok(v.fx._shots.size() == cap and v.fx._shots.all(func(s): return s.kind == "arrow"), "its arrows are drawn: %d" % v.fx._shots.size())
			ok(foes.all(func(e): return e.hp == e.maxHp), "nobody is hurt before they strike")
	ok(foes.filter(func(e): return e.hp < e.maxHp).size() == cap and v.fx._shots.is_empty(), "then they do")
	v.queue_free()

# a blinded unit's shot hurts nobody, and is drawn coming down beside its target
func _misses() -> void:
	var v = View.instantiate(); root.add_child(v); v.auto_draw = false; v.overlay.visible = false
	for id in ["h_fire", "e_fire", "u_earth"]:
		var st := lane()
		v.show_battle(st)
		var u := put(st, GD.DEF[id], 0, 45.0)
		u.blindT = 9.0; u.blindP = 1.0
		var e := put(st, grunt(), 1, end - 45.0 - u.rng * 0.6, 2.0, true)
		v.alpha = 0.0; v.draw(0.0)
		var seen := 0
		for i in flight(u.kind) + 1:
			tick(st); v.draw(DT)
			u.cd = 1e9
			for s in v.fx._shots:
				seen += 1
				var off := Vector2(s.to.x - L.wx(e.pos), s.to.z - L.wz(e.lat)).length()
				ok(off > 1.0 and off < 2.0, u.name + "'s missed shot goes beside its target: %.2f" % off)
		ok(seen > 0 and e.hp == e.maxHp, u.name + "'s missed shot is drawn and hurts nobody")
	v.queue_free()

func _ends() -> void:
	# the round's time runs out: what is in the air strikes then
	var st := lane()
	var u := put(st, GD.DEF.u_earth, 0, 45.0)
	var e := put(st, grunt(), 1, end - 45.0 - 12.0, 0.0, true)
	st.t = float(GD.CFG.roundTime) - DT * 2.5
	tick(st)
	ok(st.shots.size() == 1 and e.hp == e.maxHp, "a stone in the air as the round ends")
	while st.phase == "combat": tick(st)
	ok(st.shots.is_empty() and e.hp < e.maxHp and st.round == 2, "strikes before the next build phase")
	# the battle ends: nothing more happens
	st = lane()
	u = put(st, GD.DEF.u_earth, 0, 45.0)
	e = put(st, grunt(), 1, end - 45.0 - 12.0, 0.0, true)
	tick(st)
	st.sides[1].towerHp = 0.0
	st.sides[1].rules = {}
	tick(st)
	ok(st.phase == "over" and st.shots.is_empty() and e.hp == e.maxHp, "a battle that is over drops them")

# what the game draws: every arrow, stone and orb heads for its target, or for where that fell, and is gone when the rules struck
func _drawn(shooters: Array, speed: int) -> void:
	var v = View.instantiate(); root.add_child(v); v.auto_draw = false; v.overlay.visible = false
	var seen := {}
	for b in shooters:
		for side in 2:
			var st := lane()
			v.show_battle(st)
			var u := put(st, b, side, 45.0)
			u.dmg = 1e4
			var e := put(st, grunt(), 1 - side, end - 45.0 - u.rng * 0.6, 2.0, true, 5.0)
			var where := Vector2(L.wx(e.pos), L.wz(e.lat))
			var who := "%s, side %d, speed %d" % [u.name, side, speed]
			var acc := 0.0
			for f in 60:
				acc += speed / 60.0
				while acc >= DT:
					tick(st); acc -= DT
					if e.dead: u.cd = 1e9
				v.alpha = acc / DT
				v.draw(1.0 / 60.0)
				for s in v.fx._shots:
					if s.kind == "arrow" or s.kind == "stone" or s.kind == "orb":
						seen[who] = true
						ok(Vector2(s.to.x, s.to.z).distance_to(where) < 0.7, who + ": the drawn shot goes to its target, not to %s" % s.to)
				if e.dead: ok(v.fx._shots.is_empty(), who + ": it has landed once its target is dead")
				else: ok(v.fx._shots.size() == st.shots.size(), who + ": as many are drawn as there are: %d, %d" % [v.fx._shots.size(), st.shots.size()])
			ok(e.dead and seen.has(who), who + ": it was drawn, and it killed")
			# somebody else kills the target while the shot is in the air
			st = lane()
			v.show_battle(st)
			u = put(st, b, side, 45.0)
			e = put(st, grunt(), 1 - side, end - 45.0 - u.rng * 0.6, 2.0, true, 5.0)
			var drawn := 0
			for f in 30:
				if f < 12 and f % 3 == 0 and st.phase == "combat":
					tick(st)
					u.cd = 1e9
					if f == 0: e.dead = true
				v.alpha = (f % 3) / 3.0
				v.draw(1.0 / 60.0)
				for s in v.fx._shots:
					drawn += 1
					ok(Vector2(s.to.x, s.to.z).distance_to(where) < 0.7, who + ": it comes down where its target fell, not at %s" % s.to)
			ok(drawn > 0, who + ": and it is drawn on its way there")
	v.queue_free()

# a tower shoots a big arrow, for either side: it leaves the crystal, points the way it flies, strikes with its point, and has the colour of its tower's element
func _big_arrow() -> void:
	const Big := preload("res://godot/battle/tower_arrow.gd")
	var v = View.instantiate(); root.add_child(v); v.auto_draw = false; v.overlay.visible = false
	var cols := {}
	for el in ["", "Fire", "Shadow"]:
		for side in 2:
			var st := lane(); st.sides[side].towerEl = el
			v.show_battle(st)
			var e := put(st, grunt(), 1 - side, end - 20.0, 2.0, true)
			for i in 3: v.draw(DT)
			st.sides[side].towerCd = 0.0
			var last = null; var far := 0.0; var from := Vector3.ZERO; var to := Vector3.ZERO; var n := 0
			for i in flight("tower"):
				tick(st); st.sides[side].towerCd = 1e9
				for part in [0.25, 0.75]:
					v.alpha = part; v.draw(DT / 2)
					if v.fx._shots.is_empty(): continue
					var s: Dictionary = v.fx._shots[0]; from = s.from; to = s.to
					ok(s.kind == "big" and v.fx.big.n == 1, "side %d %s: its shot is the big arrow" % [side, el])
					cols["%d %s" % [side, el]] = Color(s.col)
					var b: PackedFloat32Array = v.fx.big.buf      # its length's direction and its point
					var y := Vector3(b[1], b[5], b[9]); var p := Vector3(b[3], b[7], b[11])
					ok(is_equal_approx(snappedf(y.length(), 0.01), Big.LONG), "it is as long as it should be: %.2f" % y.length())
					if last != null and p.distance_to(last) > 0.05: n += 1; ok((p - last).normalized().dot(y.normalized()) > 0.97, "it points the way it flies: %.3f" % (p - last).normalized().dot(y.normalized()))
					ok(p.distance_to(from) >= Big.LONG * 0.9, "no part of it is behind the tower")
					last = p; far = p.distance_to(to)
			ok(n >= 2 and far < from.distance_to(to) * 0.35, "side %d %s: it was drawn on its way to the target: %d, %.1f left" % [side, el, n, far])
			tick(st)
			ok(e.hp < e.maxHp, "and it hurt")
	ok(cols["0 Fire"] == cols["1 Fire"] and cols["0 Fire"] != cols["0 Shadow"] and cols["0 "] != cols["1 "] and cols["0 "] != cols["0 Fire"], "its colour is its element's, or its side's: %s" % cols)
	v.queue_free()
