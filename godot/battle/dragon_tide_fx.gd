# What the Dragonkin and the Tidefolk do, as it is seen (the rules and every event: godot/sim/dragon_tide.gd; the list: docs/unit-abilities.md).
# battle_abilities.gd asks here first for each of its events: burst() as one starts, draw() every frame while it lives, state() for what lasts on
# a unit. Oren's wave is no unit's and rolls on its own here. It draws with battle_abilities.gd's brushes and the
# small shapes of small_shots.gd: fire is the Dragonkin's, water the Tidefolk's.
extends RefCounted

const L := preload("res://godot/battle/battle_lane.gd")
const Sim := preload("res://godot/sim/sim.gd")
const Units := preload("res://godot/battle/battle_units.gd")

const FIRE := Color("#ff6a1f")
const EMBER := Color("#ffb04a")
const RED := Color("#e8321a")
const WATER := Color("#2e9fc4")
const FOAM := Color("#e6f8ff")
const DEEP := Color("#2b3f78")       # Nereza's, and of the Abyssal Shrine
const INKY := Color("#3b2a5c")
const MOON := Color("#9db8ff")
const MIST := Color("#f4f1ea")
const HOARD := Color("#ffd23e")
# his wave: seconds from tower to tower, how high, how long, its colour
const OREN := [1.1, 2.9, 2.0, Color("#2f9fd0")]
const WET := 24                       # the most units one wave splashes about

var ab                                # battle_abilities.gd
var fx                                # battle_fx.gd
var _waves: Array = []                # [{f, k (OREN), side, t, x: where it is, wet: units it has splashed}]
var _bits: Array = []                 # small shapes in the air: [shape, place, speed, fall, age, life, size, colour, turn]
var _wrath: Array = []                # by side: whether it has Dragon's Wrath

func _init(a) -> void:
	ab = a; fx = a.fx

func clear() -> void:
	_waves.clear(); _bits.clear()

# ---------- brushes ----------
# throws small shapes up from p, n of them: at up to `far` sideways and `up` metres a second
func _throw(shape: String, p: Vector3, n: int, far: float, up: float, size: float, c: Color, life := 0.6, fall := -11.0, wide := 0.2) -> void:
	if fx.calm: n = ceili(n * 0.5)
	for i in n:
		if _bits.size() >= 160: return
		var a := randf() * TAU; var v := far * (0.45 + 0.55 * randf())
		_bits.append([shape, p + Vector3(cos(a), 0, sin(a)) * wide * randf(), Vector3(cos(a) * v, up * (0.6 + 0.5 * randf()), sin(a) * v), fall, 0.0, life * (0.7 + 0.5 * randf()), size * (0.7 + 0.6 * randf()), c, randf() * TAU])

# a flame at p that leans and flickers, h high; it faces the camera
func _flame(p: Vector3, h: float, c: Color, t: float, lean := 0.0) -> void:
	if h <= 0.03: return
	var w := t * (5.0 if fx.calm else 13.0) + p.x * 3.0 + p.z * 5.0
	fx.bits.flame.add_xf(Transform3D(fx._eye() * Basis(Vector3.BACK, lean + 0.12 * sin(w)) * Basis.from_scale(Vector3(h * (0.95 - 0.12 * sin(w * 1.3)), h * (1.0 + 0.14 * sin(w * 1.7)), h)), p), c)

# a tentacle from a to b, bent through m, r thick at its foot; `on`: how much of it is out, 0 to 1
func _tentacle(a: Vector3, m: Vector3, b: Vector3, r: float, n: int, c: Color, on := 1.0) -> void:
	if on <= 0.02: return
	var last := a
	for i in n:
		var q := on * (i + 1.0) / n; var p := a.lerp(m, q).lerp(m.lerp(b, q), q); var d := p - last; var ln := d.length()
		if ln < 1e-3: continue
		var th := maxf(0.07, r * pow(1.0 - 0.86 * (i + 0.5) / n, 0.9))
		fx.bits.joint.add_xf(Transform3D(Basis(Quaternion(Vector3.UP, d / ln)).scaled_local(Vector3(th, ln, th)), last), c)
		last = p

func _live(units, id): return ab._live(units, id)

static func _ease(k: float) -> float: return 1.0 - pow(1.0 - clampf(k, 0.0, 1.0), 3.0)

# ---------- an event starts ----------
# false: it isn't one of these
func burst(name: String, f: Dictionary, s: Dictionary, units) -> bool:
	var A: Vector3 = s.a; var B: Vector3 = s.b; var low := Vector3(A.x, 0.25, A.z)
	match name:
		# Hearth of Cinders: fire springs up round whoever was hit
		"kindle": fx.flash(A, Color("#ffb15a"), 2.4, 0.2); fx.sparks(low, EMBER, 9, 4.5, 0.55, 0.11, -5, 1.4)
		# Abyssal Shrine
		"dread": fx.flash(A, Color("#8a6fe0"), 2.0, 0.18); fx.puffs(low, INKY, 6, 0.55, 0.7, 0.8, 0.7, 0.75)
		# Thunderdrake: it is struck out of the air (battle_units.gd lets it sink)
		"down":
			var r = _live(units, f.get("on"))
			if r != null: s.a = Vector3(r.x, units.top_of(r) * 0.6, r.z)
			fx.flash(s.a, Color("#efe6ff"), 2.4, 0.16); fx.sparks(s.a, Color("#e6f3ff"), 9, 5, 0.4, 0.1, -9, 0.6)
		# Steamcaller
		"boil": fx.puffs(low, MIST, 9, 0.7, 0.75, 0.9, 3.0, 0.85); _throw("drop", low, 7, 2.4, 5.5, 0.34, WATER)
		# Kaelith
		"breath": fx.flash(B, Color("#ffb15a"), 3.0, 0.25); fx.sparks(Vector3(B.x, 0.4, B.z), EMBER, 12, 5, 0.6, 0.12, -5, 1.2)
		"scales": fx.sparks(A, EMBER, 4, 3, 0.35, 0.09, -5, 1.0)
		"wings":
			var me = _live(units, f.get("id"))
			if me != null: units.leap(me)
			s.a = fx.way.at(float(f.pos), float(f.lat)); s.b = fx.way.at(float(f.b.pos), float(f.b.lat))
			fx.puffs(s.a + Vector3(0, 0.2, 0), ab._c("dust"), 7, 0.8, 0.7, 1.2, 0.5, 0.6); fx.sparks(s.a + Vector3(0, 0.4, 0), EMBER, 10, 4, 0.5, 0.11, -4, 1.2)
		"dragon", "dragonform":
			fx.flash(A, Color("#ffb15a"), 4.6, 0.35); fx.flash(A, Color("#fff1c0"), 2.2, 0.16); fx.sparks(low, EMBER, 20, 7, 0.8, 0.14, -4, 1.6)
			fx.puffs(low, Color("#4a3c38"), 6, 0.9, 1.0, 1.3, 1.0, 0.5); _throw("flame", low, 9, 3.6, 5.0, 0.55, FIRE, 0.7, -6.0); fx.shake(0.16)
		# Sunspear
		"sunthrow": fx.flash(A, Color("#fff1b0"), 1.5, 0.12)
		# Hoardguard
		"hoard": fx.flash(A, Color("#ffe9a0"), 2.8, 0.22); _throw("coin", A, 9, 2.6, 4.5, 0.17, Color.WHITE, 0.75)
		# Kobolds
		"fury": fx.puffs(low, Color("#5a2a20"), 3, 0.5, 0.5, 0.4, 0.6, 0.6)
		# Moonray
		"moonmend": fx.flash(A, Color("#dfe8ff"), 2.0, 0.2)
		# Nereza
		"grasp", "kraken":
			var r = _live(units, f.get("id")); var at := Vector3(r.x, 0.2, r.z) if r != null else low
			fx.puffs(at, INKY, 8, 0.8, 0.8, 1.1, 0.6, 0.75); _throw("drop", at, 6, 2.6, 4.5, 0.3, DEEP)
			if name == "kraken":
				for id in f.get("ids", []):
					var e = _live(units, id)
					if e != null: _throw("drop", Vector3(e.x, 0.2, e.z), 5, 2.6, 5.5, 0.34, WATER); fx.puffs(Vector3(e.x, 0.15, e.z), FOAM, 3, 0.6, 0.5, 0.8, 0.6, 0.7)
				fx.shake(0.14)
		"tentacle": fx.puffs(low, INKY, 3, 0.4, 0.45, 0.5, 0.4, 0.6); _throw("drop", low, 3, 2.0, 3.5, 0.24, DEEP, 0.45)
		# Wavebreakers, as Oren's wave carries them
		"surge": _throw("drop", low, 4, 1.8, 4.2, 0.26, WATER, 0.5)
		# Crushing Depths at 6: the Abyss closes over it
		"abyss": fx.flash(A, Color("#9fe4ff"), 2.6, 0.2); fx.puffs(low, FOAM, 5, 0.7, 0.6, 1.0, 0.8, 0.7); _throw("drop", low, 9, 2.8, 6.0, 0.32, WATER, 0.7)
		_: return false
	return true

# ---------- every frame while it lives ----------
func draw(name: String, f: Dictionary, s: Dictionary, k: float, al: float, sdt: float, t: float, units) -> bool:
	var A: Vector3 = s.a; var B: Vector3 = s.b; var eye: Basis = fx._eye()
	match name:
		"kindle":
			var R := maxf(1.0, s.r); var q := _ease(minf(1.0, k * 1.8)); var h := sin(PI * minf(1.0, k + 0.12))
			ab._ring(A.x, A.z, R * L.SX * q, R * L.SZ * q, RED, (1 - k) * 1.1); ab._glow_ground(A.x, A.z, R * L.SX * q, R * L.SZ * q, FIRE, (1 - k) * 0.6)
			for i in 7:
				var a := i * TAU / 7 + 0.3; _flame(Vector3(A.x + cos(a) * R * L.SX * 0.8 * q, 0.02, A.z + sin(a) * R * L.SZ * 0.75 * q) + eye.z * 1.3, h * (1.15 + 0.45 * (i % 2)), FIRE, t)
		"dread":  # three arms of the deep come up round it and close over its head
			var r = _live(units, f.get("on")); var x: float = r.x if r != null else A.x; var z: float = r.z if r != null else A.z
			var size: float = r.size if r != null else 1.0; var top: float = units.top_of(r) if r != null else 2.0
			var R := (1.7 - 0.8 * _ease(k * 2.0)) * size; var on := _ease(k * 3.5) * minf(1.0, (1 - k) * 4.0)
			var near: Vector3 = eye.z * 0.9; fx.shadows.add(Vector3(x, 0.04, z), 3.6 * size * on, Color(1, 1, 1, 0.95)); ab._ring(x, z, R, R, Color("#7a5fe0"), al)
			for i in 3:
				var a := i * TAU / 3 + 0.5 + 0.5 * k; var out := Vector3(cos(a), 0, sin(a)) * size
				_tentacle(Vector3(x, 0, z) + out * 1.2 + near, Vector3(x, top * 1.3, z) + out * 1.9 + near, Vector3(x, top * 1.25, z) - out * 0.1 + near, 0.5 * size, 8, INKY, on)
		"down":  # a bolt from above, and strokes that press it to the ground
			var r = _live(units, f.get("on"))
			if r == null: return true
			var p := Vector3(r.x, units.top_of(r) * 0.7, r.z)
			if k < 0.6: fx._lightning(p + Vector3(0.7, 5.5, -0.5), p, ab.BOLT, 0.085, 1 - k / 0.6, int(floor(t * 14)) * 7 + 3, true)
			for i in 4:
				var q := clampf(k * 1.9 - i * 0.14, 0.0, 1.0); var at: Vector3 = p + eye.x * (i - 1.5) * 0.55 * r.size + eye.z * 0.8 + Vector3(0, 1.5 - 2.6 * q, 0)
				if q > 0.0 and q < 1.0: ab._stroke(at, at + Vector3(0, 0.95 * sin(PI * q), 0), 0.11, Color("#6a58d8"), 1.0)
			if k * s.t0 >= Units.FALLS:
				if not s.has("hit"): s.hit = true; fx.puffs(Vector3(r.x, 0.15, r.z), ab._c("dust"), 8, 0.7, 0.7, 1.2 * r.size, 0.4, 0.7)
				var o: float = (k * s.t0 - Units.FALLS) / (s.t0 - Units.FALLS); var R: float = r.size * (0.7 + 1.0 * _ease(o)); ab._ring(r.x, r.z, R, R * 0.9, ab._c("dust"), (1 - o) * 1.1)
		"boil":  # a jet of steam and water shoots up under them
			var R := maxf(1.0, s.r); var q := _ease(k); var up := 4.2 * _ease(minf(1.0, k * 3.5)) * minf(1.0, (1 - k) * 2.5)
			ab._ring(A.x, A.z, R * L.SX * q, R * L.SZ * q, WATER, (1 - k) * 1.1); ab._glow_ground(A.x, A.z, R * L.SX * q, R * L.SZ * q, Color("#ffb27a"), (1 - k) * 0.4)
			for i in 3: ab._stroke(Vector3(A.x + (i - 1) * 0.3, 0.1, A.z) + eye.z, Vector3(A.x + (i - 1) * 0.75, up * (1.0 if i == 1 else 0.75), A.z) + eye.z, 0.32 - 0.16 * k, Color("#bfeaf6"), al)
			if sdt > 0 and k < 0.6 and randf() < sdt * 40: ab._puff(Vector3(A.x + (randf() - 0.5) * 0.8, up * randf(), A.z + (randf() - 0.5) * 0.6), Vector3(randf() - 0.5, 2.2, 0), 0.7, 0.4, 1.0, MIST, 0.8)
		"breath":  # a stream of flames out of his mouth, and the ground burns where it falls
			var me = _live(units, f.get("id"))
			if me != null: A = units.spit(me, Vector3(me.x, units.top_of(me) * 0.72, me.z) + Vector3(sin(me.yaw), 0, cos(me.yaw)) * 0.5 * me.size)
			var to := Vector3(B.x, 0.5, B.z); var d := to - A; var lean := atan2(-d.dot(eye.x), d.dot(eye.y))
			for i in 9:
				var q := k * 2.6 - i * 0.13
				if q > 0.0 and q < 1.0: _flame(A + d * q + eye.z * 2.0, (0.45 + 1.1 * q) * minf(1.0, (1.0 - q) * 5.0), FIRE if i % 3 else Color("#ffa22e"), t + i, lean)
			var g := clampf((k - 0.22) / 0.78, 0.0, 1.0); var R := maxf(1.0, s.r)
			if g > 0.0:
				ab._ring(B.x, B.z, R * L.SX * _ease(g), R * L.SZ * _ease(g), RED, (1 - g) * 1.1); ab._glow_ground(B.x, B.z, R * L.SX * _ease(g), R * L.SZ * _ease(g), FIRE, (1 - g) * 0.6)
				for i in 6: _flame(Vector3(B.x + cos(i * 2.4) * R * L.SX * 0.7 * _ease(g), 0.02, B.z + sin(i * 2.4) * R * L.SZ * 0.7 * _ease(g)) + eye.z * 1.3, 1.5 * sin(PI * minf(1.0, g + 0.1)), FIRE, t + i)
		"scales":  # what strikes his scales is licked by their fire
			var r = _live(units, f.get("on"))
			if r != null:
				for i in 3: _flame(Vector3(r.x, units.top_of(r) * 0.22 * (i + 0.6), r.z) + eye.x * (i - 1) * 0.35 * r.size + eye.z * 1.7 * r.size, 0.95 * r.size * sin(PI * minf(1.0, k + 0.1)), FIRE, t + i)
		"wings":  # he flies over in an arc (battle_units.gd leap), trailing fire, and it bursts out where he lands
			var me = _live(units, f.get("id")); var land: float = Units.LEAP / s.t0
			if me != null and k < land:
				if sdt > 0: _throw("flame", Vector3(me.x, me.node.position.y + units.top_of(me) * 0.4, me.z), 1, 0.8, 1.0, 0.8, FIRE, 0.4, 1.0, 0.6)
			elif k >= land:
				if not s.has("hit"): s.hit = true; fx.scars.hit("scorch", B.x, B.z, fx.scars._wide(s.r) * 0.95); fx.flash(B + Vector3(0, 0.8, 0), Color("#ffb15a"), 3.2, 0.24); fx.sparks(B + Vector3(0, 0.3, 0), EMBER, 14, 6, 0.6, 0.12, -7, 1.3); fx.shake(0.12)
				var o: float = (k - land) / (1.0 - land); var R := maxf(1.0, s.r); var q := _ease(o)
				ab._ring(B.x, B.z, R * L.SX * q, R * L.SZ * q, RED, (1 - o) * 1.1); ab._glow_ground(B.x, B.z, R * L.SX * q, R * L.SZ * q, FIRE, (1 - o) * 0.6)
				for i in 8: _flame(Vector3(B.x + cos(i * TAU / 8) * R * L.SX * 0.85 * q, 0.02, B.z + sin(i * TAU / 8) * R * L.SZ * 0.85 * q), 1.2 * sin(PI * minf(1.0, o + 0.15)), FIRE, t + i)
		"dragon", "dragonform":  # fire winds up round it while it grows
			var r = _live(units, f.get("id"))
			if r == null: return true
			var top: float = units.top_of(r); var R: float = r.size * (0.8 + 1.5 * _ease(k))
			ab._ring(r.x, r.z, R, R * 0.92, RED, (1 - k) * 1.2, 0.07); ab._ring(r.x, r.z, R * 0.72, R * 0.66, HOARD, (1 - k) * 1.0); ab._glow_ground(r.x, r.z, R, R, FIRE, (1 - k) * 0.8)
			for i in 14:
				var q := clampf(k * 1.5 - i * 0.03, 0.0, 1.0); var a := i * TAU / 14 * 2.0 + q * 5.0
				_flame(Vector3(r.x + cos(a) * r.size * (1.15 - 0.3 * q), top * 1.05 * i / 14.0 * _ease(q), r.z + sin(a) * r.size * 0.95), 1.25 * r.size * sin(PI * minf(1.0, q + 0.06)), FIRE if i % 3 else Color("#ffa22e"), t + i)
		"sunthrow":  # its first spear at an enemy burns like the sun
			var q: float = k * s.t0 / maxf(0.05, float(f.get("air", 0.3))); var near: Vector3 = eye.z * 1.4; var to: Vector3 = B + near; var from: Vector3 = A + near
			if s.get("to") != null and s.to.dying < 0: to = Vector3(s.to.x, B.y, s.to.z) + near
			var way := func(w: float) -> Vector3: return from.lerp(to, w) + Vector3(0, sin(w * PI) * from.distance_to(to) * 0.1, 0)
			if q < 1.0:
				var p: Vector3 = way.call(q); var d: Vector3 = (way.call(minf(1.0, q + 0.03)) - way.call(maxf(0.0, q - 0.03))).normalized()
				fx.bits.lance.add_xf(fx.Big.pose(p + d * 0.7, d, 2.3), Color.WHITE); ab._glow(p, 1.5, Color("#ffe08a"), 0.8); ab._stroke(way.call(maxf(0.0, q - 0.3)), p, 0.13, Color("#ffc93c"), 0.9)
			else:
				if not s.has("hit"): s.hit = true; fx.flash(to, Color("#fff1b0"), 2.4, 0.2); fx.sparks(to, Color("#ffd24a"), 9, 5.5, 0.4, 0.11, -8, 1.1)
				fx.stars.add_xf(Transform3D((eye * Basis(Vector3.BACK, k)).scaled_local(Vector3.ONE * 1.5 * minf(1.0, (1 - k) * 5.0)), to), Color("#ffb928"))
		"hoard":  # his gold flies up and settles round him, and some on whoever he shares it with
			_coins(units, f.get("id"), k, 9, 1.0)
			for id in f.get("ids", []): _coins(units, id, k, 4, 0.7)
			if s.r > 0: ab._ring(A.x, A.z, s.r * L.SX * _ease(k), s.r * L.SZ * _ease(k), Color("#e0a020"), (1 - k) * 0.9)
		"fury":  # the ones who saw it fall see red
			for id in f.get("ids", []):
				var r = _live(units, id)
				if r == null: continue
				var R: float = r.size * (0.6 + 0.7 * _ease(k)); ab._ring(r.x, r.z, R, R * 0.9, RED, (1 - k) * 1.2)
				for i in 3:      # a shout: three short strokes over its head
					var a := (i - 1) * 0.6; var p: Vector3 = Vector3(r.x, units.top_of(r) + 0.15, r.z) + eye.z * 0.6; var d: Vector3 = eye.x * sin(a) + eye.y * cos(a)
					ab._stroke(p + d * (0.2 + 0.25 * k), p + d * (0.35 + 0.5 * _ease(k * 2.0)), 0.1, RED, minf(1.0, (1 - k) * 3.0))
		"moonmend":  # the moon rises over it, and its light falls on those it heals
			var me = _live(units, f.get("id")); var up := A
			if me != null: up = Vector3(me.x, units.top_of(me) + 0.9, me.z)
			var on := _ease(k * 4.0) * minf(1.0, (1 - k) * 4.0); up += eye.z * 0.8
			fx.bits.cut.add_xf(Transform3D((eye * Basis(Vector3.BACK, 2.6 + 0.5 * k)).scaled_local(Vector3(1, 1, 1) * 1.0 * on), up), MOON); ab._glow(up, 1.9 * on, Color("#dfe8ff"), 0.6)
			for id in f.get("ids", []):
				var r = _live(units, id)
				if r == null: continue
				var to: Vector3 = Vector3(r.x, units.top_of(r) * 0.6, r.z) + eye.z * 0.6
				ab._stroke(up, up.lerp(to, _ease(k * 3.0)), 0.12 * on, MOON, 0.75 * on)
				ab._ring(r.x, r.z, r.size * (0.7 + 0.5 * k), r.size * (0.65 + 0.45 * k), Color("#5f86ff"), (1 - k) * 1.1); ab._glow(to, 1.7 * r.size, Color("#dfe8ff"), sin(PI * k) * 0.6)
				for i in 3:      # short strokes rise round whoever is healed, as with the other healers
					var q := clampf(k * 1.4 - i * 0.12, 0.0, 1.0); var p: Vector3 = Vector3(r.x, 0.2 + units.top_of(r) * q, r.z) + eye.x * (i - 1) * 0.55 * r.size + eye.z
					if q > 0.0 and q < 1.0: fx._beam(p, p + Vector3(0, 0.55 * sin(PI * q), 0), 0.11, Color("#4fc63a", 0.95), fx.streaks)
		"grasp":  # an arm out to each of them, which hauls it in
			var me = _live(units, f.get("id"))
			if me == null: return true
			var age: float = k * s.t0; var air := Sim.C("hookAir"); var from: Vector3 = Vector3(me.x, 0.15, me.z) + Vector3(sin(me.yaw), 0, cos(me.yaw)) * 0.7 * me.size
			fx.shadows.add(Vector3(from.x, 0.04, from.z), 3.4 * minf(1.0, age * 8.0) * al, Color(1, 1, 1, 0.95))
			var n := 0
			for id in f.get("ids", []):
				var r = _live(units, id); n += 1
				if r == null: continue
				var on := clampf(age / air, 0.0, 1.0) if age < air or r.u.dragOn else clampf(1.0 - (age - air - Sim.C("hookTime")) * 5.0, 0.0, 1.0)
				var to := Vector3(r.x, units.top_of(r) * 0.42, r.z); var far: float = from.distance_to(to)
				_tentacle(from, from.lerp(to, 0.55) + Vector3(0, minf(3.2, 0.9 + far * 0.16) + 0.3 * sin(age * 14.0 + n), (n - 2) * 0.9), to, 0.5, clampi(int(far * 1.1), 7, 15), INKY, on)
				if on >= 1.0:      # it is wound round the waist of whoever it has
					var R: float = 0.62 * r.size; var last := to + Vector3(R, 0, 0)
					for i in 7:
						var p := to + Vector3(cos((i + 1) * TAU / 7) * R, 0.06 * i, sin((i + 1) * TAU / 7) * R); _tentacle(last, last.lerp(p, 0.5), p, 0.24, 1, INKY); last = p
				if sdt > 0 and r.u.dragOn: ab._puff(Vector3(r.x, 0.15, r.z + (randf() - 0.5) * 0.5), Vector3(0, 0.6, 0), 0.6, 0.3, 0.8, ab._c("dust"), 0.6)
		"kraken":  # a great arm bursts out of the ground beside each and comes down on it at once
			var i := 0
			for id in f.get("ids", []):
				var r = _live(units, id); i += 1
				if r == null: continue
				var w := 1.0 if i % 2 else -1.0; var out := _ease(k * 7.0) * minf(1.0, (1 - k) * 3.5); var top: float = units.top_of(r)
				var foot := Vector3(r.x + w * 1.7, 0, r.z + 0.35); var hit := smoothstep(0.10, 0.24, k); var curl := 0.25 * sin(k * 16.0 + i)
				fx.shadows.add(Vector3(foot.x, 0.045, foot.z), 3.0 * out, Color(1, 1, 1, 0.95)); ab._ring(foot.x, foot.z, 0.9 + 0.5 * _ease(k), 0.8 + 0.45 * _ease(k), WATER, (1 - k) * 1.1)
				var m := foot + Vector3(w * 0.7 * (1 - hit), lerpf(3.2, 2.9 + top * 0.35, hit), 0); var tip := foot.lerp(Vector3(r.x - w * 0.8, top * 0.75 + curl, r.z + 0.3), hit) + Vector3(-w * 0.4, 4.6, 0) * (1 - hit)
				_tentacle(foot, m, tip, 0.85, 10, DEEP, out)
				if hit >= 1.0:
					if not s.has(id): s[id] = true; fx.flash(Vector3(r.x, top * 0.6, r.z), FOAM, 2.2, 0.16); fx.puffs(Vector3(r.x, 0.2, r.z), FOAM, 4, 0.6, 0.6, 1.0, 0.5, 0.7)
					ab._ring(r.x, r.z, r.size * (0.6 + 1.6 * _ease((k - 0.24) / 0.76)), r.size * (0.55 + 1.4 * _ease((k - 0.24) / 0.76)), DEEP, (1 - k) * 1.2)
		"tentacle":  # one slaps down on the target and those beside it
			var w := 1.0 if int(f.s) else -1.0; var hit := smoothstep(0.05, 0.35, k); var foot: Vector3 = Vector3(A.x + w * 1.4, 0, A.z) + eye.z * 1.4; var out := _ease(k * 6.0) * minf(1.0, (1 - k) * 3.0)
			_tentacle(foot, foot + Vector3(0, 2.3, 0), foot + Vector3(-w * 2.2, 0.35, 0) * hit + Vector3(w * 0.3, 2.9, 0) * (1 - hit), 0.62, 9, INKY, out)
			if k > 0.3: var q := (k - 0.3) / 0.7; ab._ring(A.x, A.z, s.r * L.SX * _ease(q), s.r * L.SZ * 0.8 * _ease(q), Color("#6a4fb0"), (1 - q) * 0.95)
		"surge":
			var r = _live(units, f.get("id"))
			if r != null: var R: float = r.size * (0.6 + 0.9 * _ease(k)); ab._ring(r.x, r.z, R, R * 0.9, WATER, (1 - k) * 1.2)
		"abyss":  # a whirl opens under it, and water stands round it and falls in on it
			var r = _live(units, f.get("id"))
			if r == null: return true
			var top: float = units.top_of(r); var on := _ease(k * 4.0) * minf(1.0, (1 - k) * 3.0); var R: float = r.size * (1.9 - 0.9 * _ease(k))
			fx.shadows.add(Vector3(r.x, 0.045, r.z), 4.2 * r.size * on, Color(1, 1, 1, 0.95)); ab._ring(r.x, r.z, R, R * 0.9, WATER, on * 1.2, 0.08); ab._ring(r.x, r.z, R * 0.6, R * 0.55, FOAM, on * 0.9, 0.085)
			for i in 9:
				var a := i * TAU / 9 + k * 6.0; var h := top * (0.75 + 0.35 * (i % 2)) * on; var foot := Vector3(r.x + cos(a) * R, 0.05, r.z + sin(a) * R * 0.9)
				ab._stroke(foot + eye.z * 0.4, foot.lerp(Vector3(r.x, 0, r.z), 0.25) + Vector3(0, h, 0) + eye.z * 0.4, 0.17 * r.size, Color("#4fc0e6") if i % 3 else FOAM, on * 0.9)
		_: return false
	return true

# coins that rise round a unit and stay a moment as a turning ring
func _coins(units, id, k: float, n: int, much: float) -> void:
	var r = _live(units, id)
	if r == null: return
	var top: float = units.top_of(r); var on := _ease(k * 2.5); var out := minf(1.0, (1 - k) * 4.0)
	for i in n:
		var a := i * TAU / n + k * 4.0; var p := Vector3(r.x + cos(a) * 0.95 * r.size, top * (0.15 + 0.4 * on + 0.12 * (i % 2)), r.z + sin(a) * 0.85 * r.size)
		fx.bits.coin.add_xf(Transform3D((fx._eye() * Basis(Vector3.UP, k * 9.0 + i)).scaled_local(Vector3.ONE * 0.21 * much * r.size * on * out), p), Color.WHITE)
	ab._ring(r.x, r.z, r.size * (0.7 + 0.6 * _ease(k)), r.size * (0.65 + 0.55 * _ease(k)), Color("#e0a020"), (1 - k) * 1.2); ab._glow(Vector3(r.x, top * 0.5, r.z), 2.0 * r.size, HOARD, (1 - k) * 0.5)

# ---------- what lasts on a unit ----------
func look(st: Dictionary) -> void:
	_wrath = st.sides.map(func(s): return s is Object and s.lv("Dragonkin") >= 2) if st.has("sides") else []

func state(r, u, top: float, size: float, sdt: float, t: float, units) -> void:
	if r.turned or u.dragon: _dragon(r, top, size, sdt)
	if u.depth > 0.0: _deep(r, u, top, size, sdt, t)
	if u.quickT > 0.0: _quick(r, u, top, size, t)
	if u.hp < u.maxHp * 0.95 and (u.trFury or u.owner < _wrath.size() and _wrath[u.owner] and Sim.has(units._st.sides[u.owner], "Dragonkin", u)):
		# Dragon's Wrath: the more it has lost, the hotter it glows
		var lost: float = 1.0 - u.hp / u.maxHp; var p: Vector3 = Vector3(r.x, top * 0.5, r.z) + fx._eye().z * 0.8 * size
		ab._glow(p, size * (1.3 + 0.7 * lost), Color("#ff5a14"), (0.12 + 0.55 * lost) * (1.0 if fx.calm else 0.88 + 0.12 * sin(t * 9.0 + r.id)))
		if lost > 0.5: _flame(Vector3(r.x, top * 0.78, r.z) + fx._eye().x * 0.3 * size * (1.0 if int(r.id) % 2 else -1.0) + fx._eye().z * 0.7 * size, (0.3 + 0.8 * (lost - 0.5)) * size, FIRE, t + r.id)
		if sdt > 0 and lost > 0.4 and randf() < sdt * 7.0 * lost: ab._emit(ab._on(r, top * 0.55, size, fx._eye().z, 0.4, 1.5), Vector3(0, 1.6, 0), 0.6, 0.2 * size, 0.04, EMBER, 0.95, 0, 0.5)

# Pack fury, Surge and Moonrise: strokes of its own colour run behind whoever is hastened
func _quick(r, u, top: float, size: float, t: float) -> void:
	var on := minf(1.0, u.quickT * 4.0); var back := -Vector3(sin(r.yaw), 0, cos(r.yaw)); var c := Color("#ff5a2a") if u.sf == "Dragonkin" else Color("#38b6e0")
	for i in 3:
		var q := fmod(t * (1.3 if fx.calm else 3.0) + i * 0.37 + r.id * 0.13, 1.0); var p: Vector3 = Vector3(r.x, top * (0.22 + 0.27 * i), r.z) + back * size * (0.45 + 0.7 * q) + fx._eye().z * 0.3
		ab._stroke(p, p + back * size * 0.75 * sin(PI * q), 0.08 * size, c, on * sin(PI * q))

# Crushing Depths: dark water gathers under it, wider and deeper the more damage it takes, and drips off it
func _deep(r, u, top: float, size: float, sdt: float, t: float) -> void:
	var k: float = minf(1.0, u.depth / Sim.C("depthMax4")); var R: float = size * (0.75 + 0.75 * k)
	fx.shadows.add(Vector3(r.x, 0.05, r.z), R * 2.6, Color(1, 1, 1, 0.5 + 0.4 * k)); ab._ring(r.x, r.z, R * 0.66, R * 0.58, Color("#2a86c8"), 0.5 + 0.5 * k, 0.062)
	ab._ring(r.x, r.z, R, R * 0.88, WATER, 0.45 + 0.45 * k, 0.065)
	var q := fmod(t * (0.5 if fx.calm else 0.9) + r.id * 0.37, 1.0); ab._ring(r.x, r.z, R * (1.0 - 0.75 * q), R * 0.88 * (1.0 - 0.75 * q), FOAM, 0.55 * k * sin(PI * q), 0.07)   # it draws in
	if sdt > 0 and randf() < sdt * 5.0 * k: _throw("drop", Vector3(r.x, top * 0.7, r.z), 1, 0.5, 0.6, 0.2 * size, WATER, 0.5)

# whoever became a Dragon stands in a hot light, and embers rise round it
func _dragon(r, top: float, size: float, sdt: float) -> void:
	ab._glow_ground(r.x, r.z, size * 1.6, size * 1.5, FIRE, 0.4 * r.form)
	if sdt > 0 and randf() < sdt * (5 if fx.calm else 12): ab._emit(Vector3(r.x + (randf() - 0.5) * 1.8 * size, top * 0.8 * randf(), r.z + (randf() - 0.5) * size), Vector3(0, 2.0, 0), 0.8, 0.2 * size, 0.05, EMBER, 0.95, 0, 0.5)

# the Dragon bursts out of Kaelith (battle_units.gd), or is one no more; between rounds only the flames move
func turned(r, fighting: bool, units) -> void:
	var p := Vector3(r.x, units.top_of(r) * 0.45, r.z)
	_throw("flame", p, 12, 4.2, 4.5, 0.6, FIRE, 0.7, -6.0, 0.8)
	if fighting: fx.flash(p, Color("#ffb15a"), 4.6, 0.3); fx.sparks(p, EMBER, 14, 7, 0.7, 0.14, -4, 1.2); fx.shake(0.14)

# ---------- his wave ----------
func start(f: Dictionary, units) -> void:
	var W: Array = OREN
	var w := {"f": f, "k": W, "side": int(f.s), "t": 0.0, "wet": 0}
	w["col"] = W[3] if w.side == 0 else W[3].lerp(units.team_col(1).lightened(0.25), 0.85)   # the enemy's has their colour
	w.x = _reach(w, 0.0); _waves.append(w)
	fx.heard.emit("wave", Vector3(w.x, 1.0, 0.0))
	var x0: float = _reach(w, 0.0); var x1: float = _reach(w, 1.0)
	units.sweep(f, func(x: float) -> float: return clampf((x - x0) / (x1 - x0), 0.0, 1.0) * W[0])
	fx.shake(0.2)

# where on the lane it is at k of its way
func _reach(w: Dictionary, k: float) -> float:
	var a: float = fx.way.x0 + 2.4; var b: float = fx.way.x1 - 2.4
	return lerpf(a, b, k) if w.side == 0 else lerpf(b, a, k)

# dt: the battle's seconds, or real ones once a round is over
func frame(st: Dictionary, units, dt: float) -> void:
	for w in _waves:
		var was: float = w.x; w.t += dt
		var k: float = w.t / w.k[0]; w.x = _reach(w, minf(1.0, k))
		if k < 1.0: _roll(w, k, dt)
		if dt > 0: _wet(w, was, st, units)
	_waves = _waves.filter(func(w): return w.t < w.k[0])
	var n := 0; var eye: Basis = fx._eye()
	for q in _bits:
		q[4] += dt
		if q[4] >= q[5]: continue
		q[2].y += q[3] * dt; q[1] += q[2] * dt; q[1].y = maxf(0.08, q[1].y)
		var o: float = q[4] / q[5]; var turn := Basis(Vector3.BACK, 0.25 * sin(q[8])) if q[0] == "flame" else Basis(Vector3.UP, q[8] + q[4] * 12.0) if q[0] == "coin" else Basis(Vector3.BACK, atan2(-q[2].dot(eye.x), q[2].dot(eye.y)))
		fx.bits[q[0]].add_xf(Transform3D((eye * turn).scaled_local(Vector3.ONE * q[6] * minf(1.0, (1.0 - o) * 3.0)), q[1]), q[7])
		_bits[n] = q; n += 1
	_bits.resize(n)

# the crest across its lane or lanes, a sheen of water behind it and lines of foam
func _roll(w: Dictionary, k: float, dt: float) -> void:
	var way = fx.way; var dir := 1.0 if w.side == 0 else -1.0; var strip := int(w.f.get("strip", -1)); var c: Color = w.col
	var high: float = w.k[1] * smoothstep(0.0, 0.10, k) * (1.0 - smoothstep(0.90, 1.0, k)); var long: float = w.k[2]
	if fx.calm: high *= 0.8
	for i in way.lanes:
		if strip >= 0 and i != strip: continue
		var lat: float = ((2.0 * i + 1.0) / way.lanes - 1.0) * way.half; var wide: float = way.half * L.SZ / way.lanes * 0.97
		var z: float = way.z(w.x / L.SX + 50.0, lat); var turn := Basis(Vector3.UP, atan2(-way.slope(w.x) * way.side(i), 1.0) + (0.0 if dir > 0 else PI))
		fx.bits.swell.add_xf(Transform3D(turn.scaled_local(Vector3(long, maxf(0.02, high), wide)), Vector3(w.x, 0.0, z)), c)
		for j in 3:      # foam left on the ground, in bows
			var x: float = w.x - dir * long * (2.0 + 1.1 * j); var last := Vector3.ZERO
			for q in 7:
				var o := q / 3.0 - 1.0; var p := Vector3(x + 0.22 * sin(q * 2.1 + j * 1.7 + k * 9.0) - dir * 0.4 * o * o, 0.07, z + o * wide * 0.9)
				if q > 0: fx._beam(last, p, (0.10 + 0.05 * long) * (1.0 - 0.2 * j), Color(FOAM if j != 1 else c, (0.8 - 0.22 * j) * minf(1.0, high * 2.4)), fx.streaks)
				last = p
		if dt > 0 and high > 0.9 and randf() < dt * 30 * high:
			var o := Vector3(w.x + dir * 0.3, high * 0.9, z + (randf() * 2.0 - 1.0) * wide * 0.85)
			ab._puff(o, Vector3(dir * 5.0, 1.2, 0), 0.5, 0.35, 0.9, FOAM, 0.8); _throw("drop", o, 1, 1.5, 2.5, 0.3, c, 0.5)

# whoever it has just gone over: those it heals shine, and the enemies it strikes are splashed
func _wet(w: Dictionary, was: float, st: Dictionary, units) -> void:
	if w.x == was or w.wet >= WET: return
	var lo := minf(was, w.x); var hi := maxf(was, w.x); var strip := int(w.f.get("strip", -1))
	for r in units.recs.values():
		if r.x < lo or r.x >= hi or r.dying >= 0 or strip >= 0 and r.u.strip != strip: continue
		if r.side == w.side:
			if r.u.owner != int(w.f.o): continue
			fx.sparks(Vector3(r.x, 0.4, r.z), Color("#8ff0c8"), 4, 1.6, 0.6, 0.1 * r.size, 2.4, 1.4); ab._glow(Vector3(r.x, units.top_of(r) * 0.5, r.z), 1.8 * r.size, ab._c("heal"), 0.5)
		else: _throw("drop", Vector3(r.x, 0.5, r.z), 3, 1.8, 3.6, 0.28, w.col, 0.45); fx.puffs(Vector3(r.x, 0.3, r.z), FOAM, 1, 0.5, 0.45, 0.4, 0.8, 0.6)
		w.wet += 1
		if w.wet >= WET: return
