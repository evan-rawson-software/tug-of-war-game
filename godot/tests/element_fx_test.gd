# Every blow and shot shows its element (Evan, 2026-12-29: "Build the elemental effects"): one hit of it (godot/battle/element_fx.gd) where a
# blow or a shot strikes, from level 1 on, bigger with the look's stage; none for a miss or a unit without an element; never more than MOST at
# once, and none that stays. That drawing changes nothing in the rules is entrances_test's _same_fight.
#   godot --headless --path . -s godot/tests/element_fx_test.gd
extends "res://godot/tests/tower_aim_test.gd"

const Fx := preload("res://godot/battle/element_fx.gd")
const Looks := preload("res://godot/battle/unit_looks.gd")
const FRAME := 1.0 / 30
const LEVELS := [1, 2, 4, 6, 9]      # the first of each stage

var v
var el                 # the view's element_fx.gd
var seen := {}         # every hit since watch() began -> how many seconds it was shown

func run() -> bool:
	v = View.instantiate(); root.add_child(v); v.auto_draw = false; v.overlay.visible = false
	el = v.fx.elements
	_numbers()
	_everyone()
	for e in Looks.ELEMENTS: _element(e)
	_levels()
	_missed()
	_plain()
	_tower()
	_calm()
	_flood()
	_clock()
	seen.clear(); el = null; v.free()
	await process_frame
	return true

func show(st: Dictionary) -> void:
	v.show_battle(st); seen.clear()
	v.alpha = 0.0; v.draw(0.0)

# plays sec real seconds, 30 frames a second, and calls each() after every one
func play(st: Dictionary, sec: float, each := Callable(), speed := 1.0) -> void:
	var acc := 0.0
	for i in roundi(sec / FRAME):
		acc += speed * FRAME
		while acc >= DT - 1e-6: tick(st); acc -= DT
		v.alpha = acc / DT
		v.draw(FRAME)
		for h in el.hits: seen[h] = seen.get(h, 0.0) + FRAME
		if each.is_valid(): each.call()

# what was drawn this frame, from the numbers the shader gets: [[what (0 a hit, 1 a shot's tail, 2 a whole shot), element, pieces, radius], ...]
func drawn() -> Array:
	return range(el._n).map(func(i): var o: int = i * 16; return [int(el._buf[o + 2]), int(el._buf[o + 13]), int(el._buf[o + 5]), el._buf[o + 1]])

# unit id of element e (null: none) against somebody who only stands there: [the battle, the unit, the other]
func duel(id: String, e, side := 0, level := 0) -> Array:
	var st := lane()
	var d: Dictionary = GD.DEF[id]
	var src = null
	if level:
		var s: Sim.SideState = st.sides[side]
		s.gold = 1e6; open_all(s); s.loadout.append(d); st.phase = "build"
		var at = spot(s, d); var b = Sim.place(st, side, id, at[0], at[1], at[2])
		b.level = level; src = b.uid; st.phase = "combat"
	var u: Sim.Unit = Sim.makeUnit(st, side, d.unit.duplicate(true), 45.0 if side == 0 else end - 45.0, src, d.faction, e, false, 0.0)
	u.cd = 0.0
	return [st, u, put(st, grunt(), 1 - side, end - 45.0 - minf(u.rng * 0.6, 12.0), 0.0, true)]

func shoots(u) -> bool: return u.rng > 4 and not u.traits.get("spray", false)

func _numbers() -> void:
	for a in [Fx.SIZE, Fx.SHOT]: ok(a.size() == 5 and range(4).all(func(i): return a[i + 1] > a[i]), "each stage is bigger: %s" % [a])
	for a in [Fx.COUNT, Fx.TAIL]: ok(a.size() == 5 and range(4).all(func(i): return a[i + 1] >= a[i]) and a.max() <= Fx.QUADS, "with as many pieces or more, up to %d: %s" % [Fx.QUADS, a])

# every unit there is, at level 1, with its own element
func _everyone() -> void:
	var side := 0
	var met := {}
	for b in GD.BUILDINGS + GD.COMMANDER_BUILDINGS + GD.UNIQUE_BUILDINGS:
		if b.get("unit") == null: continue
		side = 1 - side
		var kind := _strikes_with(b.id, b.element, side)
		met[kind] = met.get(kind, 0) + 1
	ok(met.size() == 5, "all ways to strike were met: %s" % [met])

# each element, with a blow, an arrow and an orb
func _element(e: String) -> void:
	for id in ["o_earth", "e_storm", "e_fire"]: _strikes_with(id, e, 0)

# one hit for each blow, when it strikes, and nothing but its own shots in the air. Returns how it strikes
func _strikes_with(id: String, e: String, side: int) -> String:
	var q := duel(id, e, side); var st: Dictionary = q[0]; var u: Sim.Unit = q[1]; var foe_: Sim.Unit = q[2]
	var no := Fx.number(e); var shot := shoots(u)
	var who := "%s of %s, side %d" % [u.name, e, side]
	var breath: bool = u.rng > 4 and not shot      # a Firebrand's: it is all flame already (battle_abilities.gd), and has no hit on top
	var whole := 2 if u.kind in ["caster", "flying"] else 1
	show(st)
	ok(v.units.recs[u.id].look.stage == 0, who + " is of level 1")
	var bad := {}; var flew := [0]
	play(st, 5.0 if u.traits.get("tunnel", false) else 1.4, func():
		var air: int = st.shots.size()
		flew[0] += air
		var said := drawn(); var up := said.filter(func(x): return x[0] > 0)
		if seen.size() != (0 if breath else u.atk - air): bad["%d hits for %d blows, %d of them in the air" % [seen.size(), u.atk, air]] = true
		if up.size() != air or v.fx._shots.size() != air: bad["%d shots drawn, %d in the air" % [up.size(), air]] = true
		if up.any(func(x): return x[0] != whole): bad["a shot isn't drawn as %d: %s" % [whole, up]] = true
		if said.size() != up.size() + el.hits.size(): bad["%d drawn, %d hits and %d shots" % [said.size(), el.hits.size(), up.size()]] = true
		if said.any(func(x): return x[1] != no or x[2] > Fx.QUADS): bad["not its element, or too many pieces: %s" % [said]] = true)
	ok(bad.is_empty(), "%s: %s" % [who, bad.keys().slice(0, 3)])
	ok(u.atk >= 1 and foe_.hp < foe_.maxHp and (flew[0] > 0) == shot, who + " struck")
	ok(seen.size() >= 1 or breath, who + ": its hits are seen")
	ok(seen.keys().all(func(h): return h.el == no and h.stage == 0), who + ": its hits are of its element, of level 1")
	return "breath" if breath else "blow" if not shot else "tail" if whole == 1 else u.kind

# bigger with every stage; a flourish is bigger still
func _levels() -> void:
	for id in ["o_earth", "e_storm", "e_fire"]:
		var last := []; var air := []
		for i in LEVELS.size():
			var q := duel(id, "Fire", 0, LEVELS[i]); var st: Dictionary = q[0]
			show(st)
			var who := "%s of level %d" % [q[1].name, LEVELS[i]]
			var up := []
			play(st, 4.5, func(): up.append_array(drawn().filter(func(x): return x[0] > 0)))
			var hs := seen.keys()
			ok(hs.size() >= 2 and hs.all(func(h): return h.stage == i and h.n <= Fx.QUADS), who + ": its hits are of stage %d, of %d pieces at most: %s" % [i, Fx.QUADS, hs.map(func(h): return [h.stage, h.n])])
			hs.sort_custom(func(a, b): return a.r < b.r)
			var small = hs[0]; var top = hs[-1]
			if i >= 2: ok(top.r > small.r and top.n >= small.n, who + ": a flourish is bigger: %.2f, %.2f" % [small.r, top.r])
			if last.size(): ok(small.r > last[0] and small.n >= last[1], who + ": bigger than the stage below: %.2f and %d, %s" % [small.r, small.n, last])
			last = [small.r, small.n]
			if shoots(q[1]):
				ok(up.size() > 0 and up.all(func(x): return x[2] <= Fx.QUADS), who + ": its shots are drawn")
				if air.size(): ok(up[0][3] > air[3] and up[0][2] >= air[2], who + ": its shot too: %s, %s" % [up[0], air])
				air = up[0]

func _missed() -> void:
	for id in ["e_storm", "e_fire", "u_earth", "u_shadow"]:
		var q := duel(id, "Frost"); var st: Dictionary = q[0]; var u: Sim.Unit = q[1]
		u.blindT = 99.0; u.blindP = 1.0
		show(st)
		play(st, 1.6)
		ok(u.atk >= 1 and q[2].hp == q[2].maxHp and seen.is_empty(), "%s missed, and nothing is struck: %d hits" % [u.name, seen.size()])

# without an element: the sparks it had
func _plain() -> void:
	for x in [["o_earth", 4], ["e_storm", 1], ["e_fire", 1]]:
		var glows := []
		for e in [null, "Fire"]:
			var q := duel(x[0], e, 0, x[1]); var st: Dictionary = q[0]
			show(st)
			var most := [0]
			play(st, 1.6, func():
				most[0] = maxi(most[0], v.fx._glows.size())
				if e == null: ok(el._n == 0 and el.hits.is_empty(), "%s without an element shows none" % q[1].name))
			ok(q[1].atk >= 1 and (e == null) == seen.is_empty(), "%s struck" % q[1].name)
			glows.append(most[0])
		ok(glows[0] > glows[1], "%s: sparks instead of an element: %s" % [x[0], glows])

func _tower() -> void:
	for side in 2:
		for e in ["", "Storm", "Aether"]:
			var st := lane(); st.sides[side].towerEl = e
			var t := put(st, grunt(), 1 - side, end - 15.0, 0.0, true)
			show(st)
			st.sides[side].towerCd = 0.0
			tick(st); st.sides[side].towerCd = 1e9
			ok(st.shots.size() == 1, "tower %d shoots" % side)
			var early := [false]
			play(st, 1.2, func(): if seen.size() and t.hp == t.maxHp: early[0] = true)
			ok(t.hp < t.maxHp and not early[0] and seen.size() == (1 if e else 0) and seen.keys().all(func(h): return h.el == Fx.number(e)), "tower %d, '%s': %s" % [side, e, seen.keys().map(func(h): return h.el)])

func _calm() -> void:
	for id in ["o_earth", "e_fire"]:
		for level in [1, 9]:
			var n := []; var shots := []
			for calm in [false, true]:
				v.set_access(calm, false)
				var q := duel(id, "Storm", 0, level); var up := []
				show(q[0])
				play(q[0], 1.6, func(): up.append_array(drawn().filter(func(x): return x[0] > 0)))
				ok(seen.size() > 0, "%s struck" % q[1].name)
				n.append(seen.keys().map(func(h): return h.n).min())
				if up.size(): shots.append(up[0][2])
			ok(n[1] < n[0] and (shots.is_empty() and id == "o_earth" or shots[1] < shots[0]), "%s of level %d: fewer pieces with Calm effects: %s, %s" % [id, level, n, shots])
	v.set_access(false, false)

# more blows in one tick than are ever shown: small ones are left out, a strong one takes the place of the oldest
func _flood() -> void:
	var st := lane()
	var strong := 5
	v.units.look_of = func(u): return Looks.make("Bronze", 9 if u.traits.has("strong") else 1, null, u.se)
	var foes := []
	for i in Fx.MOST + 14 + strong:
		var at := 20.0 + (i / 10) * 7.0; var lat := -6.0 + (i % 10) * 1.3
		var u := put(st, GD.DEF.o_earth, 0, at, lat); u.spd = 0.0
		if i >= Fx.MOST + 14: Sim.setTraits(u, {"strong": true})
		foes.append(put(st, grunt(), 1, end - at - 1.5, lat, true))
	show(st)
	var most := [0]; var blows := [0]
	play(st, 2.5, func(): most[0] = maxi(most[0], el.hits.size()); blows[0] = maxi(blows[0], foes.filter(func(f): return f.hp < f.maxHp).size()))
	ok(blows[0] > Fx.MOST and most[0] == Fx.MOST, "%d struck, %d hits at once" % [blows[0], most[0]])
	ok(seen.keys().any(func(h): return h.stage == 0) and seen.keys().filter(func(h): return h.stage == 4).size() >= strong, "every strong one is among them")
	v.units.look_of = Callable()

# how long a hit stays: its life; paused it stands still; at x4 it runs no faster than PACE; nothing stays for the next battle, nor when the fight ends
func _clock() -> void:
	for speed in [1, 2, 4]:
		var q := duel("o_earth", "Light"); var st: Dictionary = q[0]
		show(st)
		play(st, 0.1, Callable(), speed)
		ok(seen.size() == 1, "one blow")
		if seen.is_empty(): continue
		var h = seen.keys()[0]
		if speed == 1:
			var was: float = h.t; var clock: float = v._vclock
			for i in 40: v.draw(FRAME)
			ok(v._vclock == clock and h.t == was and h in el.hits and el._n == el.hits.size(), "paused, it stands still, and is still drawn")
		q[1].spd = 0.0; q[1].cd = 9.0; v.units.recs[q[1].id].cd = 9.0      # (no second blow)
		play(st, 1.5, Callable(), speed)
		var least: float = h.life / minf(speed, Fx.PACE)
		ok(seen[h] >= least - 2 * FRAME and seen[h] <= least + 4 * FRAME, "x%d: it stays %.2f s, and should %.2f" % [speed, seen[h], least])
		ok(el.hits.is_empty() and el._n == 0 and not el.mmi.visible, "x%d: then it is gone" % speed)
	for over in [false, true]:
		var q := duel("o_earth", "Light"); var st: Dictionary = q[0]
		show(st)
		if over: st.t = float(GD.CFG.roundTime) - DT * 2.5
		play(st, 0.15)
		ok(el.hits.size() == 1, "a hit")
		if over:
			ok(st.phase != "combat", "the round is over")
			for i in 40: v.draw(FRAME)
			ok(el.hits.is_empty(), "it doesn't stay for the build phase")
		else:
			v.show_battle(lane()); v.draw(0.0)
			ok(el.hits.is_empty() and el._n == 0, "another battle has nothing of it")
