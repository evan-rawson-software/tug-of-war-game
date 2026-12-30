# How a new unit comes onto the lane (Evan, 2026-12-29: "It's often not clear when new units are being spawned"). Every way a unit can
# appear has an entrance of its own, and all of them share three signs of being new: the unit is a flat cutout in its side's colour (in
# co-op its player's) that is drawn in from the feet up, a jagged burst in that colour opens at its feet, and in the middle of a fight a
# shaft of light in it stands over the crowd for a moment.
#   leap    sent by a building: out of that building, over your tower and onto the lane, one building after the other as they bounce. The
#           enemy's come from behind their tower, and in The Outpost's battle those sent there come down from its lookout. One more than the building sends by itself (a bonus, a relic, an aura) comes a beat later, in gold
#   rise    a Skeleton: up out of broken ground
#   stand   the Widow's Lantern: it falls backwards in time, onto its feet
#   build   a Cobblekin put together again: the stones fly together
#   tumble  a flung goblin: it is seen flying with the stone (battle_fx.gd), bounces and lands on its feet
#   giant   the Bone Colossus (bones and dark earth) and a Titan (stone): slowly up out of the ground, which shakes
#   gate    the Greater Demon: up out of a burning ring
#   drop    the Headsman: from high up, all his weight at once
#   pop     anything else
# The small copies of a unit that splits hop out of it (battle_units.gd _leap), and the last boss has his own (warlord.gd).
# Only drawn: in the rules a unit stands, fights and can be hit from its first moment, wherever its picture still is. So all of it is short,
# and at ×4 speed it takes a little longer than the battle's clock says, or nobody would see it (PACE).
extends RefCounted

const Sim := preload("res://godot/sim/sim.gd")
const L := preload("res://godot/battle/battle_lane.gd")
const MARK := preload("res://godot/ink/shaders/ink_burst.gdshader")
const SHAFT := preload("res://godot/ink/shaders/ink_shaft.gdshader")
const Power := preload("res://godot/battle/unit_power.gd")

const PACE := 1.7            # an entrance never runs faster than this many times its usual speed
const NEXT := 0.06           # seconds from one building's units to the next one's, as the buildings bounce (base_board.gd hop_spawners)
const FIRST := 0.08
const MOST := 7              # after so many buildings the rest go together
const LATER := 0.45          # how much later they come down from The Outpost, so that the camera is there
const EXTRA := 0.24          # how much later one more than usual comes
const LEAP := 0.34           # a leap's length, and a little more for every metre
const LEAP_M := 0.012
const HIGH := 2.6            # how high it goes, and for every metre
const HIGH_M := 0.10
const HIGHEST := 4.6
const DUR := {"rise": 0.5, "stand": 0.45, "build": 0.42, "tumble": 0.42, "giant": 0.95, "gate": 0.8, "drop": 0.42, "pop": 0.25}
const DRAWN := 0.36          # how long it takes to be drawn in
const EARLY := {"leap": 0.2, "giant": 0.4, "gate": 0.4}      # how long before it stands there that begins
const GOLD := Color("#ffc22a")
const EMBER := Color("#ff6a1f")
const BURST := 0.42          # a burst's life; a big one's
const BURST_BIG := 0.75
const SHINE := 0.55          # a shaft's
const MANY := 14             # more shafts than this at once, and the oldest go

class Come:
	var how := "pop"
	var wait := 0.0          # until it sets out: nothing of it shows
	var t := 0.0             # since then
	var dur := 0.3
	var from := Vector3.ZERO # a leap's start, on the world's own axes
	var at := Vector2.ZERO   # its own place on the ground, where it lands
	var high := 0.0
	var col := Color.WHITE
	var extra := false
	var gold := GOLD         # an extra one's streak: white for the yellow player, whose own colour is gold already
	var big := false
	var down := false        # it has landed
	func air() -> bool: return wait > 0.0 or (t < dur and how in ["leap", "tumble", "drop"])
	func k() -> float: return clampf(t / dur, 0.0, 1.0)
	func over() -> bool: return t >= dur + DRAWN - early() and t >= dur + 0.2
	func early() -> float: return EARLY.get(how, 0.0)

var fx                       # battle_fx.gd
var units                    # battle_units.gd
var calm := false
var bursts: Power.Cloud
var shafts: Power.Cloud
var usec := 0
var _marks: Array = []       # [where, age, life, size, colour, seed, kind]
var _lights: Array = []      # [where, age, height, width, colour]
var _order := {}             # this frame's: whose -> {building: its turn}
signal came(how: String, at: Vector3)   # for the ears: "leap" once for all that set out together, else as each one is there

func _init(f, u) -> void:
	fx = f; units = u
	var q := QuadMesh.new(); q.size = Vector2.ONE; q.orientation = PlaneMesh.FACE_Y
	var m := ShaderMaterial.new(); m.shader = MARK; m.render_priority = -2
	bursts = Power.Cloud.new(u, q, m, 32)
	var s := QuadMesh.new(); s.size = Vector2.ONE
	var n := ShaderMaterial.new(); n.shader = SHAFT; n.render_priority = 4
	shafts = Power.Cloud.new(u, s, n, 16)

func clear() -> void:
	_marks.clear(); _lights.clear(); _order.clear()

# ---------- one sets out ----------
# the event (Sim.ab) that brought unit id up, or null
func _event(id: int):
	for f in units._st.fx:
		if f.get("k") == "ab" and (f.get("up") == id or f.a in ["relight", "reassemble", "mirror", "wake"] and f.id == id): return f
	return null

func begin(r) -> void:
	var u = r.u
	if u.lord or u.giant: return
	var c := Come.new(); r.come = c
	c.col = units.team_col(units.whose(u))
	if u.piece: c.how = "piece"; c.dur = 0.0; return      # it hops out of the one that fell
	var f = _event(r.id)
	var name := str(u.name)
	if f != null and f.has("up"): c.how = "rise"
	elif f != null and f.a == "relight": c.how = "stand"
	elif f != null and f.a in ["reassemble", "mirror"]: c.how = "build"
	elif f != null and f.a == "wake" or name == "Bone Colossus": c.how = "giant"; c.big = true
	elif name == "Greater Demon": c.how = "gate"; c.big = true
	elif name == "The Headsman": c.how = "drop"; c.big = true
	elif name == "Flung Goblin": c.how = "tumble"
	elif not u.summon: c.how = "leap"
	c.dur = DUR.get(c.how, 0.25)
	if c.how == "leap": _leap(r, c)
	else: _start(r, c)

# the lookout of The Outpost, for one whose building sends its units there now
func _post(u):
	var st: Dictionary = units._st
	if not st.has("outpost") or st.outpost.team != u.side or u.src == null or absf(u.pos - st.laneLen / 2.0) > 14.0: return null
	var b = Sim.byUid(st.sides[u.owner], u.src)
	return Vector3(L.wx(st.laneLen / 2.0), 2.6, -st.laneHalf * L.SZ - 1.5) if b != null and b.ahead > 0 else null

# one that fell and is up again in the same moment, so that it never left the lane (a hero's Rebirth: "stand", or Rebuild: "build")
func again(r, how: String) -> void:
	var c := Come.new(); r.come = c
	c.how = how; c.col = units.team_col(units.whose(r.u)); c.dur = DUR[how]; c.at = Vector2(r.x, r.z)
	_start(r, c)

func _leap(r, c: Come) -> void:
	var u = r.u
	var home = units.home_of.call(u) if units.home_of.is_valid() else null
	var post = _post(u)
	c.from = post if post != null else home if home != null else Vector3(L.TOWER_X[0] - 4.5 if u.side == 0 else units.foe_x + 4.5, 1.0, r.z * 0.45)
	var far := Vector2(c.from.x - r.x, c.from.z - r.z).length()
	c.dur = LEAP + LEAP_M * far
	c.high = minf(HIGHEST, HIGH + HIGH_M * far)
	c.extra = u.extra
	if absf(c.col.h - GOLD.h) < 0.06: c.gold = Color.WHITE
	c.big = r.big > 1.0
	if not _order.has(u.owner): _order[u.owner] = {}
	var mine: Dictionary = _order[u.owner]
	if mine.is_empty(): came.emit("leap", Vector3(r.x, 1.0, r.z))
	if not mine.has(u.src): mine[u.src] = [mini(mine.size(), MOST), 0]
	var turn: Array = mine[u.src]
	c.wait = (LATER if post != null else 0.0) + FIRST + NEXT * turn[0] + 0.035 * mini(turn[1], 4) + (EXTRA if c.extra else 0.0)
	turn[1] += 1

# what shows as it sets out (a leap's shows as it lands)
func _start(r, c: Come) -> void:
	var at := Vector3(r.x, 0.0, r.z)
	match c.how:
		"rise":
			_burst(at, 1.5 * r.size, c.col); _shaft(at, 4.6, 1.1, c.col)
		"stand":
			_burst(at, 1.5 * r.size, c.col); _shaft(at, 4.6, 1.1, c.col); came.emit("stand", at)
		"giant":
			var bone: bool = r.u.summon
			_burst(at, 3.4, c.col, BURST_BIG); _shaft(at, 8.5, 2.6, c.col)
			fx.puffs(at + Vector3(0, 0.3, 0), Color("#4a4050") if bone else Color("#d9c9a4"), 14, 1.3, 1.3, 1.6, 0.8, 0.8)
			if bone:
				fx.sparks(at + Vector3(0, 0.5, 0), Color("#efe6d2"), 26, 7.0, 1.0, 0.2, -10, 2.4); fx.flash(at + Vector3(0, 1.0, 0), Color("#5fe39a"), 5.0, 0.4)
				fx.shake(0.32); came.emit("giant", at)
		"gate":
			_burst(at, 3.3, EMBER, BURST_BIG, 1.0); _shaft(at, 8.5, 2.6, c.col)
			fx.flash(at + Vector3(0, 0.6, 0), Color("#ff8a3a"), 5.5, 0.4); fx.sparks(at + Vector3(0, 0.3, 0), Color("#ffb04a"), 30, 7.0, 1.0, 0.16, -5, 2.2)
			fx.puffs(at + Vector3(0, 0.3, 0), Color("#3c3030"), 10, 1.2, 1.2, 1.5, 1.4, 0.7); fx.shake(0.24); came.emit("gate", at)
		"tumble": _shaft(at, 6.0, 1.3, c.col)      # as it gets off its stone: most come down behind somebody bigger
		"drop": pass
		"build": pass
		_: _burst(at, 1.3 * r.size, c.col); came.emit("pop", at)

func _land(r, c: Come) -> void:
	var at := Vector3(c.at.x, 0.0, c.at.y)
	var size: float = 1.25 * r.size
	match c.how:
		"leap":
			_burst(at, size * (1.35 if c.extra else 1.0) * (1.4 if c.big else 1.0), c.col, BURST_BIG if c.big else BURST, 2.0 if c.extra else 0.0)
			if r.type != "flyer": fx.puffs(at + Vector3(0, 0.15, 0), Color("#c9b08a"), 2, 0.45 * r.size, 0.45, 0.6, 0.35, 0.6)
			if c.extra: fx.sparks(at + Vector3(0, 0.9, 0), c.gold, 5 if calm else 9, 3.4, 0.5, 0.11, -3, 1.5)
			if r.u.tamed:      # the cage she brought it in flies apart
				fx.sparks(at + Vector3(0, 0.8, 0), Color("#8a5f38"), 14, 4.6, 0.6, 0.15, -11, 1.4); fx.puffs(at + Vector3(0, 0.4, 0), Color("#a98a5c"), 4, 0.6, 0.6, 0.8, 0.5, 0.6)
			if units.power: units.power.arrive(r)
			if c.big: fx.shake(0.14)
		"tumble":
			_burst(at, size, c.col); came.emit("tumble", at)
			fx.puffs(at + Vector3(0, 0.15, 0), Color("#c9b08a"), 4, 0.5, 0.5, 0.7, 0.35, 0.6)
		"build": _burst(at, size, c.col); _shaft(at, 4.2, 1.0, c.col); fx.puffs(at + Vector3(0, 0.2, 0), Color("#c9b08a"), 5, 0.5, 0.5, 0.8, 0.4, 0.6)
		"drop":
			_burst(at, 3.4, c.col, BURST_BIG); _shaft(at, 8.0, 2.2, c.col); fx.shake(0.3); came.emit("drop", at)
			fx.puffs(at + Vector3(0, 0.2, 0), Color("#d9c9a4"), 14, 1.1, 1.0, 2.0, 0.6, 0.8); fx.sparks(at + Vector3(0, 0.3, 0), Color("#7a5a38"), 18, 6.5, 0.7, 0.18, -13, 1.6)

# ---------- every frame ----------
# x, z: where it stands by the rules
func step(r, x: float, z: float, sdt: float, rdt: float) -> void:
	var c: Come = r.come
	c.at = Vector2(x, z)
	var dt := minf(sdt, rdt * PACE) if rdt > 0.0 else sdt
	if c.wait > 0.0:
		c.wait -= dt
		if c.wait > 0.0: return
		dt = -c.wait; c.wait = 0.0
	c.t += dt
	if c.t >= c.dur and not c.down: c.down = true; _land(r, c)
	if c.over(): r.come = null

# how far from its own place it is drawn: along the ground, and up
func off(r) -> Vector3:
	var c: Come = r.come
	var k := c.k()
	if k >= 1.0: return Vector3.ZERO
	match c.how:
		"leap":
			var left := 1.0 - k
			var up := (0.45 if calm else 1.0) * c.high * 4.0 * k * left
			return Vector3((c.from.x - c.at.x) * left, c.from.y * left + up, (c.from.z - c.at.y) * left)
		"rise": return Vector3(0, -r.kind.top * r.kind.scale * r.tall * pow(1.0 - k, 2.0), 0)
		"giant", "gate":
			var q := smoothstep(0.08, 1.0, k)
			return Vector3(0, -units.top_of(r) * 1.02 * (1.0 - q), 0)
		"tumble":
			var q := fmod(k * 1.6, 1.0); var hi := 1.7 if k < 0.625 else 0.5
			return Vector3((-1.4 if r.u.side == 0 else 1.4) * (1.0 - k), hi * 4.0 * q * (1.0 - q), 0)
		"drop": return Vector3(0, 15.0 * (1.0 - k * k), 0)
	return Vector3.ZERO

# its size against its own, and how much taller than wide it is drawn
func shape(r) -> Vector2:
	var c: Come = r.come
	var k := c.k(); var after := c.t - c.dur
	var s := 1.0; var tall := 1.0
	match c.how:
		"leap": s = lerpf(0.35, 1.0, minf(1.0, k * 2.0)); tall = 1.0 + 0.16 * sin(PI * k)
		"tumble": s = 0.9 + 0.1 * k
		"build": s = 0.0 if k < 0.45 else 1.0
		"pop": s = maxf(0.05, k)
	if after >= 0.0 and after < 0.2 and not calm and c.how in ["leap", "tumble", "drop", "build", "pop"]: tall = 1.0 - 0.26 * sin(PI * after / 0.2)
	return Vector2(s, tall)

# a somersault, as an angle about its own middle
func roll(r) -> float:
	var c: Come = r.come
	return 0.0 if c.how != "tumble" or calm else TAU * (1.0 - c.k()) * (-1.0 if r.u.side == 0 else 1.0)

func hidden(r) -> bool: return r.come.wait > 0.0

# how much of it is still a cutout: 1 all of it
func flat(r) -> float:
	var c: Come = r.come
	return 1.0 - clampf((c.t - c.dur + c.early()) / DRAWN, 0.0, 1.0)

# what flies along with it: a leap's streak, and the stones of a Cobblekin
func along(r) -> void:
	var c: Come = r.come
	if c.wait > 0.0 or c.t >= c.dur: return
	var k := c.k()
	if c.how == "leap":
		var col := Color(c.gold if c.extra else c.col, 0.8)
		var last := Vector3.ZERO; var n := 4
		for i in n + 1:
			var q := maxf(0.0, k - 0.32 * (1.0 - float(i) / n))
			var p := Vector3(lerpf(c.from.x, c.at.x, q), c.from.y * (1.0 - q) + (0.45 if calm else 1.0) * c.high * 4.0 * q * (1.0 - q) + 0.7 * r.size, lerpf(c.from.z, c.at.y, q))
			if i > 0: streak(last, p, 0.34 * r.size * float(i) / n, col)
			last = p
	elif c.how == "build" and not r.u.hero:   # (Aurum's own pieces: battle_abilities.gd)
		var q := minf(1.0, k / 0.5)
		for i in 9:
			var a := i * 2.399; var far := (1.5 + 0.7 * fmod(i * 0.618, 1.0)) * (1.0 - q * q)
			var p := Vector3(r.x + cos(a) * far, 0.15 + (0.3 + 1.3 * fmod(i * 0.377, 1.0)) * q + sin(q * PI) * 0.7, r.z + sin(a) * far)
			var s := (0.22 + 0.16 * fmod(i * 0.733, 1.0)) * (1.0 if k < 0.5 else maxf(0.0, 1.0 - (k - 0.5) * 6.0))
			if s > 0.01: fx.stones.add_xf(Transform3D(Basis(Vector3(cos(a), 0.4, sin(a)).normalized(), k * 8.0 + i).scaled(Vector3(s, s * 0.8, s * 1.15)), p), Color("#8d8a86") if i % 3 else Color("#6c6a70"))
	elif c.how == "giant" and r.kind.slug == "bone_colossus":      # bones and clods, thrown up all round it
		fx.abilities._rubble(Vector3(r.x, 0, r.z), k, 16, 3.0, 0.0, Color("#efe6d2"), Color("#57493f"))
	elif c.how == "gate":
		var a := sin(PI * minf(1.0, k * 1.1))
		fx.patches.add(Vector3(r.x, 0.05, r.z), 6.4, Color("#ff6a1f", 0.9 * a))
		for i in 3: fx._emit(fx._glows, fx.GLOW_CAP, Vector3(r.x, 0.2, r.z) + Vector3.RIGHT.rotated(Vector3.UP, randf() * TAU) * 1.9, Vector3(0, 3.2 + randf() * 2.0, 0), 0.5, 0.34, 0.05, Color("#ff8a2e") if i else Color("#ffd27a"), 0.9 if not calm else 0.4, 0, 0.5)

func streak(a: Vector3, b: Vector3, thick: float, col: Color) -> void:
	var d := b - a; var ln := d.length()
	if ln < 1e-4 or thick < 0.01: return
	fx.streaks.add_xf(Transform3D(Basis(Quaternion(Vector3.UP, d / ln)).scaled_local(Vector3(thick, ln, thick)), (a + b) / 2), col)

func _burst(at: Vector3, size: float, col: Color, life := BURST, kind := 0.0) -> void:
	_marks.append([Vector3(at.x, 0.075, at.z), 0.0, life, size, col, randf() * 6.0, kind])

func _shaft(at: Vector3, high: float, wide: float, col: Color) -> void:
	_lights.append([at, 0.0, high, wide, col])
	if _lights.size() > MANY: _lights.pop_front()

func draw(sdt: float, rdt: float) -> void:
	var t0 := Time.get_ticks_usec()
	_order.clear()
	var dt := minf(sdt, rdt * PACE) if rdt > 0.0 else sdt
	bursts.n = 0; shafts.n = 0
	var j := 0
	for q in _marks:
		q[1] += dt
		if q[1] >= q[2]: continue
		bursts.add(q[0], q[3] * 2.6, 1.0, q[4], 0.5 if calm else 0.95, q[1] / q[2], q[5], q[6], 0.0)
		_marks[j] = q; j += 1
	_marks.resize(j)
	j = 0
	for q in _lights:
		q[1] += dt
		if q[1] >= SHINE: continue
		var k: float = q[1] / SHINE
		shafts.add(q[0], q[3], q[2], q[4], 0.35 if calm else 0.8, k, 0.0, 0.0, 0.0)
		_lights[j] = q; j += 1
	_lights.resize(j)
	bursts.end(); shafts.end()
	usec = Time.get_ticks_usec() - t0
