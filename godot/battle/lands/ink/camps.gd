# The enemy's camp behind its tower. x 0 is 2 m behind the tower, z from -6 to 6 is ground; the palisade side is z < -5 (the far side).
# The enemy's cloth is Draw.FOES.
extends RefCounted

const Draw := preload("res://godot/battle/lands/ink/kit.gd")

const SECTIONS := {"tents": {"len": 13.0}, "stockade": {"len": 13.0}, "engines": {"len": 13.0}, "war_drums": {"len": 13.0}}

static func build(id: String, s: Draw.Site) -> void:
	match id:
		"tents": _tents(s)
		"stockade": _stockade(s)
		"engines": _engines(s)
		"war_drums": _war_drums(s)

# sharp ridge tents, a palisade of cut trunks on the far side, a fire
static func _tents(s: Draw.Site) -> void:
	for t in [[7.2, -3.8, 0.25, 1.15], [10.8, -1.0, -0.2, 1.0], [8.6, 3.4, 0.1, 0.9]]: Draw.tent(s.K, Vector3(t[0], 0, t[1]), t[2], t[3], Draw.FOES)
	palisade(s, 0.5, 10.0, 11)
	hearth(s, Vector3(4.4, 0, 0.6))

# a wall of sharpened trunks across the ridge with a gate in it, stakes leaning out before it, a lookout and a tent behind
static func _stockade(s: Draw.Site) -> void:
	var K := s.K; var x0 := 2.0; var bow := func(z: float) -> float: return x0 + z * z * 0.05
	for sd in [-1.0, 1.0]:
		var n := 7 if sd < 0 else 6; var far := 6.1 if sd < 0 else 5.3
		for k in n:
			var z: float = sd * lerpf(1.95, far, float(k) / (n - 1)); var x: float = bow.call(z); var h := s.rnd(1.7, 2.4)
			K.tube([Vector3(x, -0.2, z), Vector3(x + 0.08, h, z + s.rnd(-0.06, 0.06)), Vector3(x + 0.1, h + 0.65, z)], [0.33, 0.29, 0.0], 3, 6, 0.3, 1.0)
		for y in [0.75, 1.45]: K.tube([Vector3(bow.call(sd * 1.7) - 0.3, y, sd * 1.7), Vector3(bow.call(sd * 3.6) - 0.3, y + 0.05, sd * 3.6), Vector3(bow.call(sd * far) - 0.3, y - 0.05, sd * far)], [0.09, 0.09, 0.09], 4 if y > 1.0 else 8, 4, 0.0, 0.7)
		# the gate's posts, a cloth on each
		K.tube([Vector3(x0, -0.2, sd * 1.5), Vector3(x0, 3.2, sd * 1.42), Vector3(x0 - 0.1, 4.0, sd * 1.75)], [0.38, 0.30, 0.0], 3, 6, 0.3, 1.1)
		for a in [0.9, 2.4]: K.shard(Vector3(x0, a, sd * 1.46), 0.43, 0.22, [[0.0, 0.9], [0.5, 1.0], [1.0, 0.9]], {"n": 6, "pal": 8, "jag": 0.02, "line": 0.0})
		Draw.flap(K, Vector3(x0 - 0.42, 2.7, sd * 1.45 - 0.36), Vector3(x0 - 0.42, 2.7, sd * 1.45 + 0.36), Vector3(-0.12, -1.7, 0), Draw.FOES, 1.0)
		for k in 3:       # stakes that point at whoever comes
			var z: float = sd * (2.5 + k * 1.25) + s.rnd(-0.15, 0.15); var x: float = bow.call(z) - 0.55
			K.tube([Vector3(x + 0.35, -0.1, z), Vector3(x - 0.75, 0.95, z + 0.05), Vector3(x - 1.25, 1.42, z + 0.08)], [0.15, 0.13, 0.0], 3, 5, 0.2, 0.9)
	K.beam(Vector3(x0 - 0.05, 2.95, -2.1), Vector3(x0 - 0.05, 3.1, 2.1), 0.20, 0.20, 3, 5, 0.3, 1.0)
	K.shard(Vector3(x0 - 0.3, 3.1, 0.0), 0.36, 0.85, [[0.0, 0.7], [0.3, 1.0], [0.6, 0.6], [1.0, 0.35]], {"n": 6, "pal": 13, "line": 0.0, "jag": 0.05, "rot": 0.0})
	for sd in [-1.0, 1.0]: K.tube([Vector3(x0 - 0.3, 2.95, sd * 0.25), Vector3(x0 - 0.35, 3.05, sd * 0.85), Vector3(x0 - 0.4, 3.55, sd * 1.05)], [0.13, 0.09, 0.0], 13, 5, 0.0, 0.8)
	# the lookout: a floor on four legs, a red cloth over it
	K.push(Vector3(6.8, 0, -4.2 + s.rnd(-0.3, 0.3)), s.rnd(-0.2, 0.3))
	for x in [-1.0, 1.0]: for z in [-1.0, 1.0]: K.beam(Vector3(x * 1.25, -0.1, z * 1.25), Vector3(x * 0.95, 3.9, z * 0.95), 0.15, 0.12, 3, 5, 0.2, 0.9)
	Draw.box(K, Vector3(0, 1.9, 0), Vector3(2.7, 0.22, 2.7), 3, 0.05)
	for z in [-1.0, 1.0]: K.beam(Vector3(-1.2, 0.2, z * 1.2), Vector3(1.1, 1.8, z * 1.1), 0.08, 0.08, 8, 4)
	_awning(K, Vector3(0, 3.75, 0), 1.75, 1.75, 1.15)
	K.pop()
	Draw.tent(K, Vector3(7.6, 0, 1.6), s.rnd(-0.5, -0.2), 1.0, Draw.FOES)
	hearth(s, Vector3(4.7, 0, -0.6))
	_logs(s, Vector3(4.9, 0, 4.2), 1.6)

# what they mean to break your walls with: a stone thrower on wheels, its arm drawn back, a great crossbow, stones in heaps
static func _engines(s: Draw.Site) -> void:
	var K := s.K
	K.push(Vector3(4.2, 0, -2.6 + s.rnd(-0.3, 0.3)), s.rnd(-0.12, 0.2), 1.15)      # it throws toward -x
	for z in [-1.0, 1.0]:
		K.beam(Vector3(-2.3, 0.75, z), Vector3(2.4, 0.75, z), 0.22, 0.22, 3, 4, 0.4, 1.1)
		K.beam(Vector3(-1.5, 0.8, z), Vector3(-0.35, 3.0, z * 0.9), 0.20, 0.17, 3, 4, 0.3, 1.0); K.beam(Vector3(1.0, 0.8, z), Vector3(-0.25, 3.0, z * 0.9), 0.20, 0.17, 3, 4, 0.3, 1.0)
		for x in [-1.6, 1.7]: _wheel(K, Vector3(x, 0.68, z * 1.42), 0.72)
	for x in [-1.9, 0.4, 2.1]: K.beam(Vector3(x, 0.8, -1.25), Vector3(x, 0.8, 1.25), 0.17, 0.17, 3, 4, 0.3, 0.9)
	K.beam(Vector3(-0.3, 2.95, -1.2), Vector3(-0.3, 2.95, 1.2), 0.24, 0.24, 8, 6, 0.0, 1.0)
	K.tube([Vector3(-0.9, 0.95, 0), Vector3(0.8, 2.0, 0), Vector3(2.5, 2.75, 0)], [0.26, 0.21, 0.15], 3, 5, 0.3, 1.1)      # the arm and its cup
	K.shard(Vector3(2.75, 3.1, 0), 0.62, 0.55, [[0.0, 1.0], [0.6, 0.8], [1.0, 0.3]], {"n": 7, "pal": 8, "jag": 0.03, "line": 0.0}); K.shard(Vector3(2.75, 3.6, 0), 0.5, 0.85, [[0.0, 0.5], [0.35, 1.0], [0.7, 0.95], [1.0, 0.5]], {"n": 6})
	for z in [-0.22, 0.22]: Draw.rope(K, Vector3(2.35, 2.6, z), Vector3(2.2, 0.85, z * 2.0), 0.05, 0.06, 4, 3)
	Draw.flap(K, Vector3(-0.72, 2.85, -0.75), Vector3(-0.72, 2.85, 0.75), Vector3(-0.35, -1.55, 0), Draw.FOES, 1.0)
	K.pop()
	# the great crossbow
	K.push(Vector3(3.6, 0, 3.4), s.rnd(-0.25, 0.1), 1.05)
	for q in [[0.9, -0.9], [0.9, 0.9], [-0.9, 0.0]]: K.beam(Vector3(q[0], 0, q[1]), Vector3(0, 1.25, 0), 0.13, 0.13, 3, 4, 0.2, 0.9)
	K.beam(Vector3(1.8, 1.25, 0), Vector3(-1.7, 1.6, 0), 0.19, 0.17, 3, 4, 0.3, 1.0)
	K.tube([Vector3(-0.35, 1.62, -1.95), Vector3(-1.15, 1.62, -1.1), Vector3(-1.45, 1.62, 0), Vector3(-1.15, 1.62, 1.1), Vector3(-0.35, 1.62, 1.95)], [0.07, 0.15, 0.2, 0.15, 0.07], 8, 5, 0.0, 1.0)
	K.tube([Vector3(-0.35, 1.62, -1.95), Vector3(1.0, 1.6, 0), Vector3(-0.35, 1.62, 1.95)], [0.035, 0.035, 0.035], 4, 3, 0.0, 0.5)
	K.beam(Vector3(1.0, 1.65, 0), Vector3(-2.3, 1.95, 0), 0.07, 0.07, 5, 4, 0.0, 0.7); K.tube([Vector3(-2.2, 1.94, 0), Vector3(-2.9, 2.0, 0)], [0.2, 0.0], 8, 4, 0.0, 0.7)
	K.pop()
	# stones in heaps, and a heap of logs
	for c in [Vector3(7.4, 0, 0.4), Vector3(5.6, 0, 5.0)]:
		for q in [[0.0, 0.0, 0.0], [1.0, 0.0, 0.1], [0.5, 0.0, 0.85], [-0.5, 0.0, 0.8], [0.45, 0.72, 0.42]]:
			K.shard(c + Vector3(q[0], q[1] + 0.82, q[2]), 0.56 * s.rnd(0.9, 1.1), 0.95, [[0.0, 0.45], [0.3, 1.0], [0.7, 1.0], [1.0, 0.5]], {"n": 6, "jag": 0.06})
	Draw.tent(K, Vector3(9.6, 0, -2.4), 0.3, 1.1, Draw.FOES); _logs(s, Vector3(8.0, 0, 4.3), 1.7)
	palisade(s, 3.0, 11.0, 9)
	Draw.banner(K, Vector3(6.3, 0, 2.2), Draw.FOES, -1.0, 3.8)

# a great fire, and round it the drums that will call the charge, war banners behind them
static func _war_drums(s: Draw.Site) -> void:
	var K := s.K; var c := Vector3(5.4, 0, -0.4)
	for k in 11:
		var a := k / 11.0 * TAU; K.shard(c + Vector3(cos(a) * 1.35, 0.42, sin(a) * 1.35), 0.40 * s.rnd(0.85, 1.15), 0.6, [[0.0, 0.7], [0.3, 1.0], [1.0, 1.1]], {"n": 5, "line": 0.0})
	for k in 7:
		var a := k / 7.0 * TAU + 0.2; K.beam(c + Vector3(cos(a) * 1.0, 0.1, sin(a) * 1.0), c + Vector3(-cos(a) * 0.12, 1.55, -sin(a) * 0.12), 0.15, 0.10, 8, 5, 0.0, 0.8)
	for q in [Vector3(0.0, 0.9, 0.1), Vector3(-0.35, 0.3, 0.3), Vector3(0.4, 0.35, -0.2), Vector3(0.1, 0.4, 0.55), Vector3(-0.1, 1.45, 0.0)]: s.fire(c + q)
	# standing drums: cream skins that look at the fire and up, sides in the enemy's red, on crossed legs
	for q in [[2.45, 0.95], [1.65, 1.0], [-1.7, 0.95], [-2.5, 1.05], [-0.72, 1.25], [0.72, 1.2]]:
		var a: float = q[0] + s.rnd(-0.08, 0.08); var g: float = q[1] * s.rnd(0.95, 1.08); var p := c + Vector3(cos(a) * 4.0, 0, sin(a) * 3.9)
		K.push(p, PI - a, g)      # its skin turned to the fire
		for z in [-1.0, 1.0]:
			K.beam(Vector3(-0.7, -0.05, z * 0.95), Vector3(0.40, 1.3, z * 0.80), 0.11, 0.10, 3, 4, 0.2, 0.9); K.beam(Vector3(0.95, -0.05, z * 0.95), Vector3(-0.15, 1.3, z * 0.80), 0.11, 0.10, 3, 4, 0.2, 0.9)
		var ax := Vector3(0.86, 0.5, 0.0); var mid := Vector3(0.1, 1.45, 0); var rows := []; var mids := []
		for b in [[0.62, 0.86], [0.44, 0.94], [0.0, 1.05], [-0.44, 0.94], [-0.62, 0.86]]:
			var ring := []; var m := mid + ax * float(b[0]); var up := Vector3(-0.5, 0.86, 0)
			for k in 10: ring.append(m + (up * cos(k / 10.0 * TAU) + Vector3(0, 0, 1) * sin(k / 10.0 * TAU)) * float(b[1]))
			rows.append(ring); mids.append(m)
		for e in [[0, 2, 5], [1, 4, Draw.FOES], [3, 5, 5]]: K.loft(rows.slice(e[0], e[1] + (1 if e[0] == 1 else 0)), mids.slice(e[0], e[1] + (1 if e[0] == 1 else 0)), e[2], 0.0, 1.1, false)
		for e in [0, 4]:
			var o := ax if e == 0 else -ax; var ds: Array = rows[e].map(func(v): return ((v - mids[e]).normalized() + o * 0.5).normalized())
			K.cap(rows[e], mids[e], o, 4, ds, 0.0, 1.0)
		var dot := []; for k in 7: dot.append(mids[0] + ax * 0.02 + (Vector3(-0.5, 0.86, 0) * cos(k / 7.0 * TAU) + Vector3(0, 0, 1) * sin(k / 7.0 * TAU)) * 0.34)
		K.cap(dot, mids[0] + ax * 0.02, ax, 8, dot.map(func(v): return (v - mids[0]).normalized()), 0.0, 0.0)
		K.pop()
	for q in [[4.2, -5.9, 3.9], [7.4, -5.6, 4.4], [9.9, -3.4, 4.6], [10.4, 0.2, 4.6]]: Draw.banner(K, Vector3(q[0], 0, q[1]), Draw.FOES, -1.0, q[2] * s.rnd(0.94, 1.05))
	Draw.tent(K, Vector3(10.4, 0, 3.6), -0.4, 1.0, Draw.FOES)
	palisade(s, 0.8, 11.0, 10)

# a cloth on a cross of sticks, sagging between its corners
static func _awning(K: Draw.Ink, c: Vector3, w: float, d: float, h: float) -> void:
	var top := c + Vector3(0, h, 0); var rim := []; var low := []
	for q in [[1, 1], [0, 0.86], [-1, 1], [-0.86, 0], [-1, -1], [0, -0.86], [1, -1], [0.86, 0]]:
		var e := Vector3(q[0] * w, 0.12 if absf(q[0] * q[1]) == 1.0 else -0.1, q[1] * d); rim.append(c + e); low.append(c + e * 1.04 + Vector3(0, -0.42, 0))
	var mid := rim.map(func(p): return top.lerp(p, 0.55) + Vector3(0, -0.14, 0)); var peak := rim.map(func(p): return top.lerp(p, 0.06))
	K.loft([peak, mid], [top, top + Vector3(0, -h * 0.6, 0)], 4, 0.0, 1.0); K.loft([mid, rim], [top + Vector3(0, -h * 0.6, 0), c], Draw.FOES, 0.0, 1.0, false); K.loft([rim, low], [c, c + Vector3(0, -0.4, 0)], 5, 0.0, 1.0, false)
	K.beam(top + Vector3(0, -0.3, 0), top + Vector3(0, 0.6, 0), 0.07, 0.03, 8, 4)

# a wheel of planks standing across z
static func _wheel(K: Draw.Ink, c: Vector3, rad: float) -> void:
	var rings := []; var mids := []
	for z in [0.13, -0.13]:
		var ring := []; for k in 10: ring.append(c + Vector3(cos(k / 10.0 * TAU) * rad, sin(k / 10.0 * TAU) * rad, z))
		rings.append(ring); mids.append(c + Vector3(0, 0, z))
	K.loft(rings, mids, 8, 0.0, 1.0, false)
	for e in [0, 1]:
		var o := Vector3(0, 0, 1.0 - 2.0 * e); K.cap(rings[e], mids[e], o, 3, rings[e].map(func(p): return (p - mids[e]).normalized()), 0.6, 1.0)
	K.beam(c + Vector3(0, 0, 0.26), c + Vector3(0, 0, -0.26), 0.16, 0.16, 8, 5, 0.0, 0.7)

# cut trunks in a heap
static func _logs(s: Draw.Site, p: Vector3, long: float) -> void:
	for q in [[-0.52, 0.27], [0.02, 0.26], [0.55, 0.27], [-0.25, 0.72], [0.28, 0.72]]:
		s.K.beam(p + Vector3(-long * s.rnd(0.85, 1.1), q[1], q[0]), p + Vector3(long * s.rnd(0.85, 1.1), q[1], q[0]), 0.27, 0.25, 3, 6, 0.3, 0.9)

static func palisade(s: Draw.Site, x0: float, x1: float, n: int) -> void:
	var z := func(x: float) -> float: return -minf(s.field.rim((s.t * Vector3(x, 0, 0)).x, -1) - 0.3, 7.4)
	for k in n:
		var x := lerpf(x0, x1, float(k) / (n - 1)); var h := s.rnd(1.7, 2.7); var zz: float = z.call(x)
		s.K.tube([Vector3(x, -0.2, zz), Vector3(x + s.rnd(-0.1, 0.1), h, zz + 0.12), Vector3(x + 0.05, h + 0.6, zz + 0.2)], [0.24, 0.20, 0.0], 3, 5, 0.25, 0.8)
	s.K.beam(Vector3(x0 - 0.3, 1.1, z.call(x0) + 0.32), Vector3(x1 + 0.3, 1.2, z.call(x1) + 0.32), 0.10, 0.10, 8, 4)

static func hearth(s: Draw.Site, p: Vector3) -> void:
	for k in 7:
		var a := k / 7.0 * TAU; s.K.shard(p + Vector3(cos(a) * 0.62, 0.22, sin(a) * 0.62), 0.24, 0.3, [[0.0, 0.7], [0.3, 1.0], [1.0, 1.1]], {"n": 5, "line": 0.0, "hull": 0.6})
	for k in 3:
		var a := k * 1.05; s.K.beam(p + Vector3(cos(a) * 0.5, 0.05, sin(a) * 0.5), p + Vector3(-cos(a) * 0.12, 0.5, -sin(a) * 0.12), 0.09, 0.07, 8, 5)
	s.fire(p)
