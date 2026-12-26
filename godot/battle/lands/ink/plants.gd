# What grows on the ink battlefield. A kind is made once and drawn many times: two meshes, what is seen of it from above, and what its
# outline and its shadow need (trunks, undersides). `turns`: here and there one has turned ochre. A new kind: a row in KINDS and a branch
# in grow(). Its foot is at 0, it is as tall as `high` at size 1.
extends RefCounted

const Kit := preload("res://godot/battle/battle_kit.gd")
const Draw := preload("res://godot/battle/lands/ink/kit.gd")
const KINDS := {
	"pine1": {"high": 3.4, "turns": true}, "pine2": {"high": 4.0, "turns": true}, "pine3": {"high": 2.9, "turns": true}, "pine4": {"high": 3.6, "turns": true},
	"cedar": {"high": 6.0, "turns": true},      # tall and narrow
	"bush": {"high": 0.9, "turns": true},       # a low cushion of needles
	"bamboo": {"high": 5.0},                    # a stand of six canes
	"shoots": {"high": 2.4},                    # young bamboo, half as tall
	"fern": {"high": 0.8},                      # a clump of bowing fronds
	"bare": {"high": 4.2},                      # a dead tree, black and crooked
	"weeper": {"high": 4.0, "turns": true},     # its branches hang down in strands
}
const PINES := ["pine1", "pine2", "pine3"]      # pine4 leans far out: for a rock standing alone

# [seen, outline and shadow]. turned: gone ochre
static func grow(kind: String, turned: bool) -> Array:
	var leaf := 11 if turned else 2
	match kind:
		"cedar": return _cedar(leaf)
		"bush": return _bush(leaf)
		"bamboo": return _bamboo()
		"shoots": return _bamboo(2.4, 5, 0.06)
		"fern": return _fern()
		"bare": return _bare()
		"weeper": return _weeper(leaf)
	return _pine(["pine1", "pine2", "pine3", "pine4"].find(kind), leaf)

# a leaf, or a strip of them: four corners seen from the front, in the tone a face looking along lit has. Its other side is not drawn
static func blade(I: Draw.Ink, p: Array, front: Vector3, lit: Vector3, pal: int, ds: Array, hull := 0.7) -> void:
	var g: Vector3 = (p[2] - p[0]).cross(p[3] - p[1]); var col := Color(pal / 31.0, I.r.call(), 0.0, 1)
	for i in ([0, 1, 2, 0, 2, 3] if g.dot(front) < 0.0 else [0, 2, 1, 0, 3, 2]): I._p(p[i], lit.normalized(), col, Vector2(0.5, 0.5), Vector2(1, 1), ds[i], hull)

# a ragged skirt of n needle boughs round c, falling to its rim: 8 n triangles for both meshes
static func skirt(K: Draw.Ink, H: Draw.Ink, c: Vector3, rad: float, fall: float, n: int, leaf: int, sq := 0.85) -> void:
	var rim := []; var ds := []; var a0 := K.rnd(0, TAU); var lob := K.rnd(0, TAU)
	for i in n * 2:
		var a := a0 + (i + K.rnd(-0.3, 0.3)) / (n * 2) * TAU; var u := Vector3(cos(a), 0, sin(a) * sq); var tip := i % 2 == 1
		var q := rad * (K.rnd(0.95, 1.3) if tip else K.rnd(0.62, 0.76)) * (1.0 + 0.16 * sin(a * 2.0 + lob))
		rim.append(c + u * q + Vector3(0, -fall * (K.rnd(0.9, 1.25) if tip else 0.62), 0)); ds.append((u + Vector3(0, -0.25 if tip else 0.2, 0)).normalized())
	for i in n:
		var p := [c, rim[i * 2], rim[i * 2 + 1], rim[(i * 2 + 2) % (n * 2)]]; var d := [Vector3.UP, ds[i * 2], ds[i * 2 + 1], ds[(i * 2 + 2) % (n * 2)]]
		var nn: Vector3 = (p[2] - p[0]).cross(p[3] - p[1]).normalized()
		if nn.y < 0.0: nn = -nn
		blade(K, p, nn, nn + Vector3(0, 0.35, 0) + ds[i * 2].cross(Vector3.UP) * K.rnd(-0.5, 0.5), leaf, d)
	H.cap(rim, c + Vector3(0, -fall * 0.7, 0), Vector3.DOWN, leaf, ds, 0.0, 0.8)

# a tall old cedar: a bare foot, ragged tiers with gaps between them, a bent top
static func _cedar(leaf: int) -> Array:
	var r := Kit.rng(811); var K := Draw.Ink.new(r); var H := Draw.Ink.new(Kit.rng(5))
	var spine := func(y: float) -> Vector3: return Vector3(0.16 * sin(y * 0.9), y, 0.08 * sin(y * 1.3))
	for I in [K, H]:
		I.tube([Vector3(-0.05, -0.1, 0), spine.call(0.5), spine.call(2.6), spine.call(5.2)], [0.36, 0.21, 0.15, 0.05], 8, 5, 0.0, 0.8)
		I.tube([spine.call(1.15), Vector3(0.62, 1.42, 0.1)], [0.07, 0.0], 8, 3, 0.0, 0.7)
	# height, how wide, how far it falls, out to which side
	for q in [[1.95, 1.02, 0.42, -0.34, 12], [2.45, 1.22, 0.50, 0.36, 13], [3.02, 0.98, 0.42, -0.36, 11], [3.62, 1.08, 0.52, 0.22, 12], [4.12, 0.72, 0.38, -0.30, 9], [4.72, 0.78, 0.50, 0.14, 9], [5.22, 0.50, 0.36, -0.12, 7], [6.0, 0.34, 0.62, 0.05, 6]]:
		skirt(K, H, spine.call(q[0]) + Vector3(q[3], 0, K.rnd(-0.2, 0.2)), q[1], q[2], q[4], leaf)
	return [K.mesh(), H.mesh()]

# a low cushion: a few mounds of needles leaning on each other
static func _bush(leaf: int) -> Array:
	var r := Kit.rng(97); var K := Draw.Ink.new(r); var H := Draw.Ink.new(Kit.rng(5))
	for q in [[0.0, 0.72, -0.1, 0.72, 12], [-0.68, 0.46, 0.05, 0.52, 10], [0.66, 0.54, 0.05, 0.56, 10], [0.05, 0.38, 0.45, 0.50, 9]]:
		skirt(K, H, Vector3(q[0], q[1], q[2]), q[3] * 1.05, q[1] * 0.74, q[4], leaf)
		skirt(K, H, Vector3(q[0] - 0.06, q[1] + 0.2, q[2] - 0.03), q[3] * 0.58, 0.16, 8, leaf)
	return [K.mesh(), H.mesh()]

# a stand of canes: pale joints with ink between them, bare below, flat sprays of long leaves above
static func _bamboo(high := 5.0, many := 6, thick := 0.085) -> Array:
	var r := Kit.rng(41 + many); var K := Draw.Ink.new(r); var H := Draw.Ink.new(Kit.rng(5))
	for k in many:
		var a := k * 2.4 + 0.4; var foot := Vector3(cos(a), 0, sin(a) * 0.8) * (0.12 + 0.13 * k) * high / 5.0; var tall := high * (1.07 if k == 1 else K.rnd(0.66, 0.95))
		var bow := Vector3(cos(a) * 1.2, 0, sin(a) * 0.6) * K.rnd(0.35, 0.8) * high / 5.0
		var at := func(u: float) -> Vector3: return foot + Vector3(0, tall * u - 0.07 * high * u * u * u, 0) + bow * u * u
		_cane(K, H, at, thick * K.rnd(0.85, 1.15), 5)
		for i in 5:
			var u: float = [0.48, 0.64, 0.78, 0.90, 1.0][i]; var b := k * 1.9 + i * 2.6; var big := K.rnd(0.85, 1.2) * (0.55 + 0.45 * high / 5.0)
			_spray(K, H, at.call(u), Vector3(cos(b), 0, sin(b) * 0.8).normalized(), big, 2 if i % 2 else 3)
	return [K.mesh(), H.mesh()]

static func _cane(K: Draw.Ink, H: Draw.Ink, at: Callable, w: float, joints: int) -> void:
	var sides := 3
	for k in joints:
		var a: Vector3 = at.call(float(k) / joints); var b: Vector3 = at.call(float(k + 1) / joints); var w0 := w * lerpf(1.0, 0.4, float(k) / joints); var w1 := w0 * 0.86
		for i in sides:
			var u0 := Vector3(cos((i + 0.25) / sides * TAU), 0, sin((i + 0.25) / sides * TAU)); var u1 := Vector3(cos((i + 1.25) / sides * TAU), 0, sin((i + 1.25) / sides * TAU))
			var p := [a + u0 * w0, a + u1 * w0, b + u1 * w1, b + u0 * w1]; var o := (u0 + u1).normalized(); var col := Color(14 / 31.0, 0.3, 1.0, 1); var h := a.distance_to(b)
			var g: Vector3 = (p[2] - p[0]).cross(p[3] - p[1]); var uv := [Vector2(50, 0), Vector2(50, 0), Vector2(50, h), Vector2(50, h)]
			for j in ([0, 1, 2, 0, 2, 3] if g.dot(o) < 0.0 else [0, 2, 1, 0, 3, 2]): K._p(p[j], (o * 0.6 + Vector3(-0.3, 0.8, 0)).normalized(), col, uv[j], Vector2(100, h), o, 0.6)
	H.tube([at.call(0.0), at.call(0.5), at.call(1.0)], [w, w * 0.7, w * 0.35], 14, sides, 0.0, 0.7)

# n long leaves from one point, spread flat like a hand, their tips hanging
static func _spray(K: Draw.Ink, H: Draw.Ink, p: Vector3, d: Vector3, big: float, n: int, wide := 0.10) -> void:
	for e in n:
		var dd := d.rotated(Vector3.UP, (e - (n - 1) / 2.0) * 0.48 + K.rnd(-0.16, 0.16)); var side := dd.cross(Vector3.UP) * wide * big; var ln := K.rnd(0.75, 1.1) * big
		var tip := p + dd * ln + Vector3(0, -K.rnd(0.3, 0.85) * ln, 0); var m := p.lerp(tip, 0.42) + Vector3(0, 0.10 * big, 0)
		var q := [p, m + side, tip, m - side]; var ds := [-dd, side.normalized(), dd, -side.normalized()]
		blade(K, q, Vector3.UP, Vector3.UP + dd * K.rnd(0.2, 0.7), 14, ds)
		blade(H, q.map(func(v): return v + Vector3(0, -0.05, 0)), Vector3.DOWN, Vector3.DOWN, 14, ds, 0.6)

# a dead tree: a wrung trunk on clawing roots, elbows for branches, one of them broken off
static func _bare() -> Array:
	var r := Kit.rng(63); var K := Draw.Ink.new(r); var H := Draw.Ink.new(Kit.rng(5))
	var limb := func(p: Array, w0: float, w1: float, sides: int) -> void:
		var pts := []; var ws := []
		for i in p.size(): pts.append(Vector3(p[i][0], p[i][1], p[i][2] if p[i].size() > 2 else 0.0)); ws.append(lerpf(w0, w1, float(i) / (p.size() - 1)))
		for I in [K, H]: I.tube(pts, ws, 8, sides, 0.0, 0.7)
	limb.call([[-0.05, -0.1], [0.10, 0.55], [0.50, 1.15, 0.1], [0.28, 1.75, 0.05], [-0.22, 2.25, -0.1], [-0.10, 2.85, -0.1], [0.32, 3.3]], 0.36, 0.09, 5)
	for q in [[-0.62, 0.25], [0.55, 0.38], [0.1, -0.55]]: limb.call([[0.02, 0.42], [q[0] * 0.6, 0.22, q[1] * 0.6], [q[0], -0.12, q[1]]], 0.17, 0.04, 3)
	limb.call([[0.46, 1.15, 0.1], [1.05, 1.45, 0.3], [1.30, 2.05, 0.25], [1.95, 2.25, 0.4], [2.15, 2.75, 0.3]], 0.17, 0.0, 4)
	limb.call([[1.30, 2.05, 0.25], [1.15, 2.6, 0.1], [1.45, 3.0, 0.0]], 0.08, 0.0, 3)
	limb.call([[1.95, 2.25, 0.4], [2.45, 2.15, 0.55], [2.75, 1.85, 0.6]], 0.06, 0.0, 3)
	limb.call([[-0.18, 2.25, -0.1], [-0.85, 2.45, 0.15], [-1.05, 3.05, 0.1], [-1.65, 3.25, 0.25]], 0.14, 0.0, 4)
	limb.call([[-0.85, 2.45, 0.15], [-1.35, 2.25, 0.35], [-1.60, 2.5, 0.4]], 0.07, 0.0, 3)
	limb.call([[-1.05, 3.05, 0.1], [-0.85, 3.5, 0.0], [-1.05, 3.85, 0.0]], 0.07, 0.0, 3)
	limb.call([[0.32, 3.3], [0.20, 3.75, 0.1], [0.50, 4.2, 0.1]], 0.09, 0.0, 3)
	limb.call([[0.30, 3.25], [0.85, 3.45, -0.2], [1.00, 3.85, -0.2]], 0.07, 0.0, 3)
	limb.call([[0.30, 1.75, 0.05], [-0.18, 1.72, 0.3]], 0.13, 0.09, 4)
	return [K.mesh(), H.mesh()]

# a leaning tree whose crown hangs down in long strands, black behind them
static func _weeper(leaf: int) -> Array:
	var r := Kit.rng(29); var K := Draw.Ink.new(r); var H := Draw.Ink.new(Kit.rng(5))
	for I in [K, H]:
		I.tube([Vector3(-0.1, -0.1, 0), Vector3(0.12, 0.7, 0), Vector3(-0.12, 1.6, 0.05), Vector3(0.25, 2.6, 0), Vector3(0.15, 3.5, 0)], [0.36, 0.22, 0.18, 0.13, 0.05], 8, 5, 0.0, 0.8)
		I.tube([Vector3(-0.08, 1.7, 0.05), Vector3(-0.7, 2.4, 0.15), Vector3(-1.0, 2.8, 0.1)], [0.12, 0.08, 0.04], 8, 3, 0.0, 0.7)
	# a crown's middle, how wide, how many strands, how long they are
	for q in [[0.2, 3.9, -0.05, 1.05, 14, 2.2], [-1.15, 3.05, 0.15, 0.82, 11, 1.7], [1.3, 3.2, 0.2, 0.74, 10, 1.9]]:
		var c := Vector3(q[0], q[1], q[2]); var rad: float = q[3]; var n: int = q[4]; var a0 := K.rnd(0, TAU)
		skirt(K, H, c + Vector3(0, 0.1, 0), rad * 0.92, 0.40 * rad, 9, leaf)
		for k in n:
			var a := a0 + (k + K.rnd(-0.25, 0.25)) / n * TAU; var d := Vector3(cos(a), 0, sin(a) * 0.85); var sd := Vector3(-d.z, 0, d.x).normalized() * K.rnd(0.10, 0.19)
			var top := c + d * rad * K.rnd(0.72, 0.95) + Vector3(0, -0.2 * rad, 0); var h: float = q[5] * K.rnd(0.5, 1.05); var low := top + d * 0.3 + Vector3(0, -h, 0); var mid := top.lerp(low, 0.35) + d * 0.16
			var tone := d * 0.7 + Vector3(0, K.rnd(0.2, 1.3), 0); var sn := sd.normalized()
			for I in [K, H]:
				var f := 1.0 if I == K else -1.0; var back := Vector3.ZERO if I == K else -d * 0.06
				blade(I, [top - sd * 0.6 + back, top + sd * 0.6 + back, mid + sd + back, mid - sd + back], d * f, tone, leaf, [-sn, sn, sn, -sn], 0.8)
				blade(I, [mid - sd + back, mid + sd + back, low + sd * 0.05 + back, low - sd * 0.05 + back], d * f, tone, leaf, [-sn, sn, Vector3.DOWN, Vector3.DOWN], 0.8)
	return [K.mesh(), H.mesh()]

# a low fern: long fronds bowing out from one point
static func _fern() -> Array:
	var r := Kit.rng(17); var K := Draw.Ink.new(r); var H := Draw.Ink.new(Kit.rng(5))
	for k in 10:
		var a := k / 10.0 * TAU + K.rnd(-0.2, 0.2); var d := Vector3(cos(a), 0, sin(a)); var ln := K.rnd(0.7, 1.2); var h := K.rnd(0.45, 0.85); var sd := d.cross(Vector3.UP); var sn := sd.normalized(); var green := K.rnd(0.0, 0.7)
		var at := func(u: float) -> Vector3: return d * ln * u + Vector3(0, 0.05 + h * sin(u * 2.5), 0)
		# each piece starts wide and ends narrow: the frond comes out toothed
		for q in [[0.0, 0.42, 0.07, 0.07], [0.38, 0.70, 0.19, 0.06], [0.62, 1.05, 0.15, 0.01]]:
			var p0: Vector3 = at.call(q[0]); var p1: Vector3 = at.call(q[1]); var n := (p1 - p0).cross(sd); if n.y < 0.0: n = -n
			for I in [K, H]:
				var o := Vector3.ZERO if I == K else Vector3(0, -0.05, 0); var f := 1.0 if I == K else -1.0
				blade(I, [p0 - sd * q[2] + o, p0 + sd * q[2] + o, p1 + sd * q[3] + o, p1 - sd * q[3] + o], n * f, Vector3(-0.2, 1, 0) + d * green, 14, [-sn, sn, sn, -sn], 0.6)
	return [K.mesh(), H.mesh()]

static func _pine(kind: int, leaf: int) -> Array:
	var r := Kit.rng(700 + kind * 31); var K := Draw.Ink.new(r); var H := Draw.Ink.new(Kit.rng(5))
	var h: float = [3.4, 4.0, 2.9, 3.6][kind]; var bend: float = [0.7, -0.5, 1.2, 1.9][kind]
	var spine := func(t: float) -> Vector3: return Vector3(bend * (t * t * 0.9 + 0.22 * sin(t * 5.0)), h * t, 0.25 * sin(t * 4.0))
	var pts := []; var ws := []
	for k in 7: pts.append(spine.call(k / 6.0)); ws.append(lerpf(0.20, 0.05, k / 6.0))
	for I in [K, H]: I.tube(pts, ws, 8, 5, 0.0, 0.8)
	var n: int = [6, 7, 5, 8][kind]
	for k in n:
		var t := lerpf(0.42, 1.0, float(k) / (n - 1)); var a: Vector3 = spine.call(t)
		var sd := 1.0 if k % 2 else -1.0; var out := (1.0 - t) * K.rnd(1.3, 2.0) + 0.1
		if k == n - 1: out = 0.0
		var c := a + Vector3(sd * out, K.rnd(0.0, 0.25), K.rnd(-0.7, 0.7) * (1.1 - t))
		if out > 0.3: for I in [K, H]: I.tube([a + Vector3(0, -0.25, 0), a.lerp(c, 0.55) + Vector3(0, -0.12, 0), c], [0.08, 0.06, 0.03], 8, 4, 0.0, 0.6)
		pad(K, H, c, lerpf(1.35, 0.72, t) * K.rnd(0.9, 1.15), sd * 0.10, leaf)
	return [K.mesh(), H.mesh()]

static func pad(K: Draw.Ink, H: Draw.Ink, c: Vector3, s: float, tip: float, leaf: int) -> void:
	var m := 26; var rim := []; var ds := []; var sh := []; var turn := K.rnd(0, TAU); var long := K.rnd(0.62, 0.8)
	for i in m:
		var a := (i + K.rnd(-0.25, 0.25)) / m * TAU; var q := s * (K.rnd(0.98, 1.25) if i % 2 == 0 else K.rnd(0.78, 0.92))
		q *= 1.0 + 0.13 * sin(a * 3.0 + turn)
		var u := Vector3(cos(a), 0, sin(a) * long)
		rim.append(c + u * q + Vector3(0, u.x * tip * s - 0.05 * (i % 2), 0)); ds.append((u + Vector3(0, 0.1, 0)).normalized())
		sh.append(c + u * q * 0.55 + Vector3(0, 0.17 * s + u.x * tip * s, 0))
	K.cap(sh, c + Vector3(0, 0.20 * s, 0), Vector3.UP, leaf, ds, 0.0, 0.6)
	for i in m: K.quad([sh[i], sh[(i + 1) % m], rim[(i + 1) % m], rim[i]], Vector3.UP + ds[i] * 0.4, leaf, [Vector3.UP, Vector3.UP, ds[(i + 1) % m], ds[i]], 0.0, 0.8)
	H.cap(rim, c + Vector3(0, -0.14 * s, 0), Vector3.DOWN, leaf, ds, 0.0, 0.8)

