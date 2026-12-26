# The landmarks: one stands on the far side of every battlefield, and gives it its theme (its first tag). As far.gd's sections, only bigger
# and taller: what you remember a battle by.
#
# The sun comes from the left of the picture and hardly from the front: what looks left or up is paper, what looks at the lane is ink.
# _sun() says which way along x that is, for a section may be mirrored. The camera looks down at 50 degrees: tops count more than fronts.
extends RefCounted

const Draw := preload("res://godot/battle/lands/ink/kit.gd")
const Plants := preload("res://godot/battle/lands/ink/plants.gd")

const SECTIONS := {
	"broken_bridge": {"len": 13.0, "ends": ["a", "a"], "tags": ["pines"], "edge": [[0.15, 0.8, 0.6], [0.22, 1.2, 1.2], [0.42, 1.2, 1.2], [0.5, 0.6, 0.5]]},
	"sky_arch": {"len": 15.0, "ends": ["b", "a"], "tags": ["pines", "crags"], "edge": [[0.14, 4.2, 2.6], [0.3, 3.6, 2.2], [0.38, 0.6, 0.6], [0.66, 0.2, 0.4], [0.72, 1.8, 1.2], [0.9, 1.4, 0.9]]},
	"great_falls": {"len": 15.0, "ends": ["b", "b"], "tags": ["water"], "edge": [[0.16, 3.0, 1.6], [0.27, 1.2, 0.9], [0.34, 0.1, 0.4], [0.66, 0.1, 0.4], [0.74, 1.4, 1.0], [0.88, 3.2, 1.8]]},
	"stone_keeper": {"len": 13.0, "ends": ["a", "b"], "tags": ["ruins", "shrine"], "edge": [[0.1, 1.0, 0.7], [0.18, 3.4, 2.2], [0.82, 3.6, 2.4], [0.88, 2.4, 1.4]]},
	"watchtower": {"len": 13.0, "ends": ["b", "a"], "tags": ["ruins"], "edge": [[0.12, 3.6, 2.4], [0.24, 6.6, 4.5], [0.72, 6.8, 4.5], [0.8, 3.0, 2.0], [0.85, 1.2, 0.8]]},
	"great_serpent": {"len": 16.0, "ends": ["a", "b"], "mirror": false, "tags": ["bones"], "edge": [[0.15, 1.4, 0.9], [0.4, 0.6, 0.5], [0.60, 1.4, 1.0], [0.66, 5.0, 4.2], [0.95, 5.2, 4.4]]},
	"rope_tree": {"len": 13.0, "ends": ["a", "b"], "tags": ["bones", "pines"], "edge": [[0.2, 2.2, 1.4], [0.3, 5.2, 4.0], [0.68, 5.4, 4.2], [0.76, 2.6, 1.6]]},
	"leaning_bell": {"len": 12.0, "ends": ["a", "a"], "tags": ["shrine"], "edge": [[0.12, 1.0, 0.7], [0.17, 5.4, 4.2], [0.83, 5.4, 4.2], [0.88, 1.2, 0.8]]},
	"cloud_shrine": {"len": 15.0, "ends": ["b", "a"], "tags": ["shrine", "crags"], "edge": [[0.1, 3.2, 2.0], [0.24, 3.2, 2.0], [0.3, 1.0, 0.7], [0.8, 0.4, 0.5]]},
	"cane_walk": {"len": 16.0, "ends": ["b", "b"], "tags": ["bamboo"], "edge": [[0.12, 3.8, 2.4], [0.26, 3.4, 2.0], [0.32, 0.5, 0.5], [0.64, 0.3, 0.4], [0.7, 2.6, 1.6], [0.9, 3.2, 1.8]]},
	"old_sword": {"len": 12.0, "ends": ["a", "b"], "tags": ["crags", "ruins"], "edge": [[0.24, 1.0, 0.7], [0.3, 3.4, 2.2], [0.48, 4.0, 2.6], [0.52, 1.2, 0.8], [0.56, 3.8, 2.4], [0.74, 3.2, 2.0], [0.8, 1.6, 1.0]]},
	"hung_stone": {"len": 15.0, "ends": ["b", "b"], "tags": ["crags"], "edge": [[0.1, 3.6, 2.4], [0.26, 3.8, 2.4], [0.3, 0.3, 0.4], [0.7, 0.3, 0.4], [0.74, 3.8, 2.4], [0.9, 3.6, 2.4]]},
}

static func build(id: String, s: Draw.Site) -> void:
	match id:
		"broken_bridge": _broken_bridge(s)
		"sky_arch": _sky_arch(s)
		"great_falls": _great_falls(s)
		"stone_keeper": _stone_keeper(s)
		"watchtower": _watchtower(s)
		"great_serpent": _great_serpent(s)
		"rope_tree": _rope_tree(s)
		"leaning_bell": _leaning_bell(s)
		"cloud_shrine": _cloud_shrine(s)
		"cane_walk": _cane_walk(s)
		"old_sword": _old_sword(s)
		"hung_stone": _hung_stone(s)

# ---------- shapes of this file ----------
# which way along the section's x the sun stands: 1 or -1
static func _sun(s: Draw.Site) -> float: return -signf(s.t.basis.x.x)

# a thick rough skin round a line of points: arches, limbs, bodies. sizes: [across, along the other way] at each point; across: the way
# the first of the two is measured. o: "n" corners, "jag", "sq" (2 round, 5 nearly a box), "line", "hull", "ends" (close both), "top"
static func _hide(K: Draw.Ink, pts: Array, sizes: Array, across: Vector3, pal: int, o := {}) -> void:
	var m: int = o.get("n", 7); var jag: float = o.get("jag", 0.1); var pw: float = o.get("sq", 2.0); var line: float = o.get("line", 0.5); var hull: float = o.get("hull", 1.0)
	var own := []; for i in m: own.append(K.rnd(1.0 - jag, 1.0 + jag))
	var rings := []
	for k in pts.size():
		var t: Vector3 = (pts[mini(k + 1, pts.size() - 1)] - pts[maxi(k - 1, 0)]).normalized()
		var sx := (across - t * across.dot(t)).normalized(); var sy := t.cross(sx); var ring := []
		for i in m:
			var a := (i + 0.5) / m * TAU; var c := cos(a); var e := sin(a)
			var q: float = own[i] * K.rnd(1.0 - jag * 0.5, 1.0 + jag * 0.5) / pow(pow(absf(c), pw) + pow(absf(e), pw), 1.0 / pw)
			ring.append(pts[k] + sx * c * q * float(sizes[k][0]) + sy * e * q * float(sizes[k][1]))
		rings.append(ring)
	K.loft(rings, pts, pal, line, hull, false)
	if o.get("ends", true):
		for e in [[0, 1], [-1, -2]]:
			var c: Vector3 = pts[e[0]]; var out: Vector3 = (c - pts[e[1]]).normalized()
			K.cap(rings[e[0]], c, out, o.get("top", pal), rings[e[0]].map(func(p): return ((p - c).normalized() + out * 0.6).normalized()), line, hull)

# a turned shape: rows of [height, radius] over c, from the top down
static func _turned(K: Draw.Ink, c: Vector3, rows: Array, n: int, pal: int, line := 0.3, hull := 1.0) -> void:
	_hide(K, rows.map(func(q): return c + Vector3(0, q[0], 0)), rows.map(func(q): return [q[1], q[1]]), Vector3.RIGHT, pal, {"n": n, "jag": 0.0, "line": line, "hull": hull})

# a roof with its corners swept up: w, d: how far it reaches from the middle at the eaves; h: how high it is. Black underneath
static func _roof(K: Draw.Ink, c: Vector3, w: float, d: float, h: float, pal: int, ridge := 0.35, up := 0.45) -> void:
	var rings := []
	for q in [[ridge, 1.0, 0.0], [ridge + (1.0 - ridge) * 0.42, 0.42, 0.05], [1.0, 0.0, 1.0]]:
		var ww: float = w * q[0]; var dd: float = d * (q[0] - ridge * 0.85); var y: float = h * q[1]; var u: float = up * q[2]; var ring := []
		for p in [[1, 1, 1], [0, 0.94, 0], [-1, 1, 1], [-0.94, 0, 0], [-1, -1, 1], [0, -0.94, 0], [1, -1, 1], [0.94, 0, 0]]: ring.append(c + Vector3(p[0] * ww, y + u * p[2], p[1] * dd))
		rings.append(ring)
	K.loft(rings, [c + Vector3(0, h, 0), c + Vector3(0, h * 0.42, 0), c], pal, 0.5, 1.1, true)
	K.cap(rings[2], c + Vector3(0, 0.1, 0), Vector3.DOWN, 8, rings[2].map(func(p): return (p - c).normalized()), 0.0, 0.6)
	for i in [0, 2, 4, 6]: K.tube([rings[0][i] + Vector3(0, 0.08, 0), rings[1][i] + Vector3(0, 0.08, 0), rings[2][i] + Vector3(0, 0.12, 0) + (rings[2][i] - c) * Vector3(0.06, 0, 0.06)], [0.09, 0.09, 0.12], 8, 4, 0.0, 0.6)
	K.beam(rings[0][0].lerp(rings[0][6], 0.5) + Vector3(0.18, 0.12, 0), rings[0][2].lerp(rings[0][4], 0.5) + Vector3(-0.18, 0.12, 0), 0.15, 0.15, 8, 4)

# a chain that sags from a to b: links as long as `size`, every other one turned
static func _chain(K: Draw.Ink, a: Vector3, b: Vector3, sag: float, size: float, pal := 8) -> void:
	var n := maxi(2, roundi(a.distance_to(b) / (size * 0.74)))
	var on := func(u: float) -> Vector3: return a.lerp(b, u) + Vector3(0, -sag * 4.0 * u * (1.0 - u), 0)
	for k in n:
		var p: Vector3 = on.call((k + 0.5) / n); var t: Vector3 = (on.call((k + 1.0) / n) - on.call(float(k) / n)).normalized()
		var e := t.cross(Vector3(0.1, 0.2, 1.0)).normalized(); var w := e if k % 2 else t.cross(e); var up := t.cross(w); var g := size * 0.115
		var rings := []; var mids := []
		for q in [[0.5, 0.18], [0.5, -0.18], [0.0, -0.32], [-0.5, -0.18], [-0.5, 0.18], [0.0, 0.32], [0.5, 0.18]]:
			var c: Vector3 = p + t * q[0] * size + w * q[1] * size; var o := (c - p).normalized(); mids.append(c)
			rings.append([c + o * g, c + up * g * 0.9 - o * g * 0.6, c - up * g * 0.9 - o * g * 0.6])
		K.loft(rings, mids, pal, 0.0, 0.55, false)

# strips of torn cloth or paper along a rope from a to b
static func _strips(s: Draw.Site, a: Vector3, b: Vector3, sag: float, n: int, pals: Array, long := 0.9) -> void:
	Draw.rope(s.K, a, b, sag, 0.06, 4, 7)
	var on := (b - a).normalized()
	for k in n:
		var u := (k + 0.6) / (n + 0.2); var p := a.lerp(b, u) + Vector3(0, -sag * 4.0 * u * (1.0 - u), 0); var w := s.rnd(0.16, 0.24)
		Draw.flap(s.K, p - on * w, p + on * w, Vector3(s.rnd(-0.12, 0.12), -long * s.rnd(0.6, 1.2), 0), pals[k % pals.size()])

# a bridge of living rock over the gorge, and one broad old pine on its back, its roots hanging through
static func _sky_arch(s: Draw.Site) -> void:
	var K := s.K; var b := s.off(0.5, 4.0, 0.0, 3.0); var h := s.rnd(3.8, 4.4)
	var pts := []; var sz := []
	for q in [[-6.6, -13.0, 2.6], [-5.9, -5.0, 2.1], [-5.5, -0.6, 1.75], [-4.7, h * 0.60, 1.55], [-2.7, h * 0.93, 1.25], [0.2, h, 1.0], [2.9, h * 0.86, 1.05], [4.8, h * 0.45, 1.3], [5.6, -1.4, 1.55], [6.1, -6.0, 2.0], [6.8, -13.0, 2.5]]:
		pts.append(b + Vector3(q[0], q[1], K.rnd(-0.3, 0.3))); sz.append([q[2] * 1.25, q[2] * 0.95])
	_hide(K, pts, sz, Vector3(0, 0, 1), 0, {"n": 7, "jag": 0.13, "sq": 3.0, "ends": false, "hull": 1.3})
	# its back is stepped: broken slabs lie on it and stick out of its shoulders
	for q in [[-4.5, 0.86, 1.7, 0.9], [-2.2, 1.17, 1.6, 1.0], [1.5, 1.16, 1.5, 0.8], [4.3, 0.92, 1.3, 0.9], [-6.3, 0.12, 1.9, 14.0], [6.4, -0.1, 1.7, 14.0]]:
		K.shard(b + Vector3(q[0], h * q[1], K.rnd(-0.3, 0.3)), q[2] * s.rnd(0.9, 1.1), q[3] + 0.8, Draw.BLOCK, {"n": 6, "tilt": Vector2(-0.12 * q[0] / 4.0, s.rnd(-0.1, 0.1)), "sq": Vector2(1.0, 0.85)})
	s.plant("pine4", b + Vector3(-1.5, h * 1.13, 0.1), s.rnd(1.0, 1.15), 0.0 if s.chance(0.5) else PI)
	s.plant("bush", b + Vector3(4.4, h * 0.9, -0.3), 1.2); s.plant("bush", b + Vector3(-4.9, h * 0.84, -0.4), 1.3)
	for k in 6:       # roots
		var x := -2.6 + k * 0.62 + s.rnd(-0.15, 0.15); var y := h * 0.94 - 0.9; var ln := s.rnd(0.9, 2.6)
		K.tube([b + Vector3(x, y + 0.5, -1.0), b + Vector3(x + 0.1, y - ln * 0.4, -1.15), b + Vector3(x - 0.12, y - ln, -0.95)], [0.10, 0.07, 0.02], 8, 4, 0.0, 0.6)
	# what fell from it: one splinter still leaning in the gap
	K.shard(b + Vector3(s.rnd(-1.0, 1.6), -2.6, 1.0), 1.0, 12.0, Draw.SPIRE, {"n": 6, "tilt": Vector2(0.4, 0.0)})

# a river that comes over the mountains and falls into the gorge between black cliffs: one white sheet, broken once on a ledge
static func _great_falls(s: Draw.Site) -> void:
	var K := s.K; var L := _sun(s); var c := s.off(0.5, 5.4, 0.0, 3.0); var w := s.rnd(2.3, 2.7); var top := s.rnd(4.5, 5.3)
	# the cliffs. What is tall stands back from the lip, or its shadow would put the water out
	for sd in [-1.0, 1.0]:
		var t := s.rnd(0.5, 1.5) * (0.6 if sd == L else 1.0)
		for q in [[w + 1.3, 2.6, top + t, 1.9], [w + 1.25, 0.9, top * 0.60 + t * 0.4, 1.25], [w + 3.3, 1.7, top * 0.62 + t, 1.8], [w + 2.7, -0.3, 1.2 + t * 0.6, 1.3], [w + 4.7, 0.0, 0.3 + t * 0.7, 1.4]]:
			K.shard(c + Vector3(sd * (q[0] + s.rnd(-0.15, 0.2)), q[2], q[1]), q[3], q[2] + 14.0, Draw.BLOCK, {"n": 6, "tilt": Vector2(s.rnd(-0.15, 0.15), s.rnd(-0.12, 0.05)), "sq": Vector2(1.0, 0.95), "jag": 0.12})
	# the wall behind the water, and the river: a bend of it shows between the cliffs
	K.shard(c + Vector3(0, top - 0.12, 2.3), w + 0.9, top + 14.0, Draw.BLOCK, {"n": 8, "sq": Vector2(1.0, 0.85), "rot": 0.0, "jag": 0.04})
	var lip := c.z - 0.35
	K.quad([Vector3(c.x - w, top + 0.02, lip), Vector3(c.x + w, top + 0.02, lip), Vector3(c.x + w * 0.75, top + 0.3, lip + 2.2), Vector3(c.x - w * 0.55, top + 0.3, lip + 2.2)], Vector3.UP, 12, [Vector3.LEFT, Vector3.RIGHT, Vector3.RIGHT, Vector3.LEFT], 0.0, 1.0)
	K.shard(Vector3(c.x + w * 0.1, top + 0.55, lip + 2.7), w * 0.95, 2.0, Draw.BLOCK, {"n": 7, "sq": Vector2(1.0, 0.45), "rot": 0.0})
	var part := s.rnd(-0.2, 0.3) * w      # one tooth of rock parts it, on the side away from the sun
	for q in [[-w, part - 0.2, 1.3], [part + 0.2, w, 1.0]]:
		Draw.falls(K, Vector3(c.x + q[0], top, lip), Vector3(c.x + q[1], top, lip), top - 0.5, Vector3(0, 0, -q[2]), 4)
	K.shard(Vector3(c.x + part, top + 0.4, lip + 0.1), 0.42, 2.2, Draw.SPIRE, {"n": 5})
	# the ledge it strikes, the pool on it, and the long veil from there down into the mist
	K.shard(Vector3(c.x, 0.55, lip - 1.4), w * 1.12, 9.0, [[0.0, 0.98], [0.07, 1.0], [0.3, 0.7], [1.0, 0.5]], {"n": 9, "jag": 0.06, "sq": Vector2(1.0, 0.72), "rot": 0.0})
	var pool := []
	for k in 12: var a := k / 12.0 * TAU; pool.append(Vector3(c.x + cos(a) * w * 0.98, 0.66, lip - 1.5 + sin(a) * w * 0.62 * (1.0 if k % 2 else 0.9)))
	K.cap(pool, Vector3(c.x, 0.7, lip - 1.5), Vector3.UP, 12, pool.map(func(p): return (p - Vector3(c.x, 0.7, lip - 1.5)).normalized()), 0.0, 0.8)
	Draw.falls(K, Vector3(c.x - w * 0.80, 0.68, lip - 1.6 - w * 0.55), Vector3(c.x + w * 0.62, 0.68, lip - 1.6 - w * 0.62), 13.0, Vector3(0, 0, -0.7), 4)
	for k in 5:       # spray where it strikes
		K.shard(Vector3(c.x + lerpf(-0.8, 0.8, k / 4.0) * w, s.rnd(1.0, 1.5), lip - s.rnd(1.1, 1.6)), s.rnd(0.45, 0.75), 0.9, [[0.0, 0.4], [0.35, 1.0], [1.0, 0.8]], {"n": 6, "pal": 12, "line": 0.0, "hull": 0.6})
	for q in [[-1.05, -1.9, 0.6], [0.95, -2.2, 0.75]]: K.shard(Vector3(c.x + q[0] * w, 1.05, lip + q[1]), q[2], 2.0, Draw.BLOCK, {"n": 5})
	s.plant("pine4", c + Vector3(-L * (w + 1.5), top + 0.5, 2.8), 1.0, 0.0 if s.t.basis.x.x * L > 0 else PI); s.plant(s.pick(Plants.PINES), c + Vector3(L * (w + 3.4), top * 0.62, 1.8), 1.0); s.plant("bush", c + Vector3(-L * (w + 1.2), top * 0.62 + 0.2, 0.7), 1.2)

# a colossal seated figure of stone, hooded, its face worn smooth. In its lap it holds a bowl that runs over
static func _stone_keeper(s: Draw.Site) -> void:
	var K := s.K; var L := _sun(s); var c := s.off(0.5, 1.5, 0.0, 3.0)
	for q in [[-3.7, 0.9, 1.4, 1.7], [3.7, 1.2, 0.7, 1.6], [0.0, 2.6, 0.9, 3.8], [5.2, -0.2, -0.8, 1.2], [-5.0, -0.2, -0.4, 1.2]]:
		K.shard(c + Vector3(q[0], q[2], q[1]), q[3], 14.0 + q[2], Draw.BLOCK, {"n": 6, "tilt": Vector2(s.rnd(-0.15, 0.15), s.rnd(-0.1, 0.1))})
	K.push(c + Vector3(0, 0.40, 0.9), -L * 0.62, 1.02)
	Draw.box(K, Vector3(0, -0.6, 0.3), Vector3(4.8, 0.9, 5.4), 10, 0.12); Draw.box(K, Vector3(0, 0.3, 0.9), Vector3(4.2, 1.5, 3.2), 0, 0.1)
	Draw.box(K, Vector3(0, 1.8, 2.1), Vector3(4.0, 2.7, 0.8), 0, 0.22)      # the seat's back
	# legs under a robe that falls straight from the knees
	for sd in [-1.0, 1.0]:
		_hide(K, [Vector3(sd * 0.85, 2.35, 0.9), Vector3(sd * 1.05, 2.45, -0.9), Vector3(sd * 1.10, 2.15, -1.75), Vector3(sd * 1.08, 1.1, -1.75), Vector3(sd * 1.12, 0.28, -1.85)], [[0.95, 0.85], [0.92, 0.75], [0.86, 0.72], [0.8, 0.62], [0.98, 0.78]], Vector3.RIGHT, 0, {"n": 8, "jag": 0.03, "sq": 2.8, "line": 0.25})
		_hide(K, [Vector3(sd * 1.1, 0.5, -2.2), Vector3(sd * 1.15, 0.4, -2.9)], [[0.55, 0.22], [0.42, 0.14]], Vector3.RIGHT, 0, {"n": 6, "jag": 0.05, "line": 0.2})
	# the body, the great sleeves, the hood
	_hide(K, [Vector3(0, 5.75, 0.55), Vector3(0, 5.35, 0.5), Vector3(0, 4.3, 0.55), Vector3(0, 2.6, 0.7)], [[0.8, 0.6], [1.95, 0.9], [1.7, 1.0], [1.55, 1.15]], Vector3.RIGHT, 0, {"n": 9, "jag": 0.03, "sq": 2.4, "line": 0.3, "ends": false})
	for sd in [-1.0, 1.0]:
		_hide(K, [Vector3(sd * 1.65, 5.35, 0.5), Vector3(sd * 2.15, 4.4, 0.25), Vector3(sd * 2.05, 3.35, -0.45), Vector3(sd * 1.05, 3.15, -1.5)], [[0.6, 0.6], [0.66, 0.62], [0.72, 0.62], [0.5, 0.42]], Vector3(0, 0, 1), 0, {"n": 7, "jag": 0.05, "line": 0.3})
		_hide(K, [Vector3(sd * 1.1, 3.1, -1.5), Vector3(sd * 0.55, 2.95, -2.05)], [[0.34, 0.24], [0.28, 0.16]], Vector3(0, 0, 1), 13, {"n": 6, "jag": 0.04, "line": 0.0})
	_hide(K, [Vector3(0, 8.25, 0.65), Vector3(0, 7.85, 0.35), Vector3(0, 7.1, 0.12), Vector3(0, 6.3, 0.2), Vector3(0, 5.6, 0.45)], [[0.12, 0.12], [0.62, 0.7], [0.95, 1.0], [0.98, 0.95], [1.25, 0.8]], Vector3.RIGHT, 0, {"n": 9, "jag": 0.02, "line": 0.35, "hull": 1.2})
	# the face: an oval in the hood's black mouth, tilted down
	K.push(Vector3(0, 6.75, -0.88), 0.0, 1.0, Vector3(0.22, 0, 0))
	for q in [[0.78, 0.98, 0.0, 8], [0.56, 0.78, -0.10, 13]]:
		var rim := []
		for k in 12: rim.append(Vector3(cos(k / 12.0 * TAU) * q[0], sin(k / 12.0 * TAU) * q[1] - (0.1 if q[3] == 13 else 0.0), q[2] + 0.12 * absf(cos(k / 12.0 * TAU))))
		K.cap(rim, Vector3(0, -0.02, q[2] - 0.14), Vector3(0, 0, -1), q[3], rim.map(func(p): return (p * Vector3(1, 1, 0)).normalized()), 0.0, 0.5)
	for sd in [-1.0, 1.0]: K.beam(Vector3(sd * 0.40, 0.0, -0.14), Vector3(sd * 0.14, -0.07, -0.21), 0.045, 0.03, 8, 3, 0.0, 0.0)      # eyes shut
	K.beam(Vector3(0, 0.12, -0.22), Vector3(0, -0.22, -0.30), 0.04, 0.08, 13, 4, 0.0, 0.3)
	K.pop()
	# the bowl, brim full: it has run over between the knees for longer than the path has been here
	_turned(K, Vector3(0, 3.0, -1.95), [[0.60, 1.18], [0.66, 1.50], [0.36, 1.40], [0.0, 0.72], [-0.25, 0.5]], 11, 0, 0.3, 1.3)
	var pond := []
	for k in 11: pond.append(Vector3(cos(k / 11.0 * TAU) * 1.06, 3.66, -1.95 + sin(k / 11.0 * TAU) * 1.06))
	K.cap(pond, Vector3(0, 3.67, -1.95), Vector3.UP, 2, pond.map(func(p): return (p - Vector3(0, 3.66, -1.95)).normalized()), 0.0, 0.0)
	K.quad([Vector3(-0.3, 3.70, -2.7), Vector3(0.3, 3.70, -2.7), Vector3(0.36, 3.69, -3.47), Vector3(-0.36, 3.69, -3.47)], Vector3.UP, 12, [Vector3.LEFT, Vector3.RIGHT, Vector3.RIGHT, Vector3.LEFT], 0.0, 0.5)
	Draw.falls(K, Vector3(-0.36, 3.69, -3.47), Vector3(0.36, 3.69, -3.47), 3.95, Vector3(0, 0, -0.45), 5)
	var foot := []
	for k in 10: foot.append(Vector3(cos(k / 10.0 * TAU) * s.rnd(1.2, 1.6), -0.36, -4.0 + sin(k / 10.0 * TAU) * s.rnd(0.6, 0.8)))
	K.cap(foot, Vector3(0, -0.34, -4.0), Vector3.UP, 12, foot.map(func(p): return (p - Vector3(0, -0.36, -4.0)).normalized()), 0.0, 0.8)
	K.pop()
	s.plant("bush", c + Vector3(L * 3.6, 1.2, 0.7), 1.3); s.plant("bush", c + Vector3(-L * 1.9, 6.6, 1.1), 0.9)
	s.plant(s.pick(Plants.PINES), c + Vector3(-L * 4.2, 0.9, 1.6), s.rnd(1.1, 1.35))

# an old round watchtower, half of it gone down the mountain: you see its floors, and its roof hangs over the gap
static func _watchtower(s: Draw.Site) -> void:
	var K := s.K; var L := _sun(s); var c := s.verge(0.48, 0.74); var n := 14; var high := s.rnd(5.4, 6.1)
	var gap := atan2(-0.75, L * 0.8)         # it is open toward the sun and the lane
	var tall := []
	for i in n:
		var off := absf(wrapf((i + 0.5) / n * TAU - gap, -PI, PI)) / PI
		tall.append(clampi(roundi((smoothstep(0.12, 0.62, off) * 0.9 + 0.12 + K.rnd(-0.08, 0.08)) * 8.0), 1, 8))
	var ch := high / 8.0
	var at := func(i: int, y: float, rr: float) -> Vector3:
		var a := float(i) / n * TAU; var rad := rr + 0.75 * pow(1.0 - y / high, 2.0)
		return c + Vector3(cos(a) * rad, y - 0.1, sin(a) * rad)
	K.shard(c + Vector3(0, -0.12, 0.6), 3.3, 14.0, Draw.BLOCK, {"n": 9, "jag": 0.04, "rot": 0.0})
	for i in n:
		var j := (i + 1) % n; var h: int = tall[i]; var a := (i + 0.5) / n * TAU; var o := Vector3(cos(a), 0, sin(a))
		var y := 0.0; var tier := 0
		while tier < h:         # courses of two or three stones' height, each set a little in or out
			var up := mini(h, tier + s.pick([1, 2, 2, 3])); var y1 := up * ch; var push := K.rnd(-0.05, 0.07)
			K.quad([at.call(i, y, 2.75 + push), at.call(j, y, 2.75 + push), at.call(j, y1, 2.75 + push), at.call(i, y1, 2.75 + push)], o, 0, [o, o, o, o], 0.6, 1.0)
			K.quad([at.call(i, y, 2.12), at.call(j, y, 2.12), at.call(j, y1, 2.12), at.call(i, y1, 2.12)], -o, 10, [-o, -o, -o, -o], 0.6, 0.0)
			y = y1; tier = up
		K.quad([at.call(i, y, 2.82), at.call(j, y, 2.82), at.call(j, y, 2.08), at.call(i, y, 2.08)], Vector3.UP, 0, [o + Vector3.UP, o + Vector3.UP, Vector3.UP - o, Vector3.UP - o], 0.5, 1.0)
		for e in [[i, tall[(i + n - 1) % n], -1.0], [j, tall[(i + 1) % n], 1.0]]:      # the broken end where the next stretch is lower
			if e[1] < h:
				var out: Vector3 = Vector3(-sin(a), 0, cos(a)) * e[2]; var lo: float = e[1] * ch
				K.quad([at.call(e[0], lo, 2.75), at.call(e[0], y, 2.75), at.call(e[0], y, 2.12), at.call(e[0], lo, 2.12)], out, 0, [out + o, out + o, out - o, out - o], 0.5, 0.8)
	# the upper floor: planks that break off in the open
	var dir := Vector3(cos(gap), 0, sin(gap)); var cross := dir.cross(Vector3.UP); var fy := high * 0.46
	for k in 7:
		var z := (k - 3) * 0.58; var reach := sqrt(maxf(0.0, 5.0 - z * z)); var out := s.rnd(-0.6, 1.7)
		K.beam(c + cross * z - dir * reach + Vector3(0, fy, 0), c + cross * z + dir * minf(out, reach) + Vector3(0, fy - s.rnd(0.0, 0.25), 0), 0.24, 0.22, 3, 4, 0.3, 0.7)
	K.beam(c - cross * 2.3 + dir * 0.1 + Vector3(0, fy - 0.3, 0), c + cross * 2.3 + dir * 0.1 + Vector3(0, fy - 0.3, 0), 0.17, 0.17, 8, 4)
	# a gallery of posts on what is left, and the half of the roof they still carry
	var back := -dir
	for k in 4:
		var a := (k - 1.5) * 0.62; var p := c + (back * cos(a) + cross * sin(a)) * 2.4
		K.beam(p + Vector3(0, high * 0.9, 0), p + Vector3(0, high + 1.35, 0), 0.13, 0.11, 3, 5, 0.2, 0.8)
	var peak := c + dir * 0.35 + Vector3(0, high + 2.75, 0); var prev := []; var ridge := []; var gone := 5 if s.chance(0.5) else 3      # where the tiles are gone the rafters show
	for k in 8:
		var a := (k - 3.5) * 0.46; var u := (back * cos(a) + cross * sin(a)); var torn := s.rnd(0.0, 0.35) if k in [0, 7] else 0.0
		var e := c + u * (3.75 - torn - s.rnd(0.0, 0.5)) + Vector3(0, high + 0.75 + 0.2 * (k % 2), 0); var m := c + dir * 0.2 + u * 1.75 + Vector3(0, high + 1.75, 0)
		if prev.size() and k != gone:
			var o2 := (u + Vector3.UP).normalized()
			K.quad([prev[0], e, m, prev[1]], Vector3.UP + u, 2, [prev[2], u, o2, o2], 0.6, 1.0); K.quad([prev[1], m, peak, peak + (prev[1] - peak) * 0.02], Vector3.UP + u, 2, [o2, o2, Vector3.UP, Vector3.UP], 0.6, 1.0)
			K.quad([prev[0], e, m, prev[1]], Vector3.DOWN - u, 8, [prev[2], u, -o2, -o2], 0.0, 0.0); K.quad([prev[1], m, peak, peak + (prev[1] - peak) * 0.02], Vector3.DOWN - u, 8, [-o2, -o2, Vector3.UP, Vector3.UP], 0.0, 0.0)
		if k in [0, 7, gone, gone - 1]: ridge.append(e)
		prev = [e, m, u]
	for e in ridge: K.beam(peak + Vector3(0, 0.1, 0), e + (e - peak) * 0.12, 0.10, 0.08, 3, 4)
	K.beam(peak + Vector3(0, -0.4, 0), peak + Vector3(0, 1.0, 0), 0.12, 0.05, 8, 5)
	# the stones that came down, and a cloth nobody took in
	for k in 9:
		var u := s.rnd(0.12, 0.42) if L < 0 else s.rnd(0.58, 0.88)
		Draw.box(K, s.verge(u, s.rnd(0.15, 0.85), -0.05) , Vector3(s.rnd(0.5, 1.0), s.rnd(0.3, 0.7), s.rnd(0.4, 0.8)), 0, 0.12)
	var u := Vector3(-L * 0.62, 0, -0.78); var w := Vector3(-0.78, 0, L * 0.62) * 0.62; var hy := ch * 5.0
	Draw.flap(K, c + u * 2.98 + w + Vector3(0, hy, 0), c + u * 2.98 - w + Vector3(0, hy, 0), Vector3(0, -2.9, 0) + u * 0.45, 5)
	s.plant("pine1", c + Vector3(-L * 3.6, -0.3, 1.2), s.rnd(0.9, 1.1)); s.plant("bush", s.verge(0.5 + L * 0.32, 0.8), 1.0)

# the skeleton of a serpent longer than the lane is wide: its skull lies on the ledge, its ribs arch over the brink and dive into the mist.
# It always looks left, into the sun, so it is modelled the other way round: x from the section's far end
static func _great_serpent(s: Draw.Site) -> void:
	var K := s.K; var b := s.brink(0.45, 3.0); var m := s.long / 16.0; var h := s.rnd(5.0, 5.8)
	K.at = s.t * Transform3D(Basis.FLIP_X, Vector3(s.long, 0, 0))
	K.shard(Vector3(7.6 * m, -1.6, b + 4.6), 1.5, 15.0, Draw.SPIRE, {"n": 6}); K.shard(Vector3(12.4 * m, -0.4, b + 2.0), 1.2, 14.0, Draw.SPIRE, {"n": 6}); K.shard(Vector3(9.3 * m, -0.6, b + 4.4), 1.3, 13.0, Draw.BLOCK, {"n": 6})
	s.plant("bush", Vector3(s.long - 7.6 * m, -1.7, b + 4.4), 1.3)
	var z0 := 0.0; for u in [0.66, 0.72, 0.78, 0.84, 0.90, 0.96]: z0 = maxf(z0, s.rim(u) + 2.15)      # clear of the path, horns and all
	var way := [Vector3(2.4 * m, 1.0, z0), Vector3(3.4 * m, 1.8, z0 + 0.7), Vector3(4.2 * m, 3.9, b + 0.9), Vector3(6.0 * m, h, b + 1.5), Vector3(8.2 * m, h * 0.92, b + 1.8), Vector3(10.0 * m, 2.6, b + 2.0), Vector3(10.7 * m, -0.8, b + 2.2), Vector3(11.4 * m, -3.0, b + 3.8), Vector3(12.2 * m, 0.0, b + 5.0), Vector3(12.9 * m, 3.2, b + 5.0), Vector3(14.2 * m, 4.3, b + 4.6), Vector3(15.3 * m, 2.7, b + 4.0), Vector3(15.7 * m, 0.8, b + 3.6)]
	var at := func(u: float) -> Vector3:
		var f := clampf(u, 0.0, 0.9999) * (way.size() - 1); var i := int(f)
		return way[i].cubic_interpolate(way[i + 1], way[maxi(i - 1, 0)], way[mini(i + 2, way.size() - 1)], f - i)
	var n := 38; var pts := []; for k in n + 1: pts.append(at.call(float(k) / n))
	for k in n:
		var u := float(k) / n; var p: Vector3 = pts[k]; var q: Vector3 = pts[k + 1]; var t := (q - p).normalized()
		var side := (Vector3(0, 0, 1) - t * t.z).normalized(); var belly := t.cross(side); var w := 0.46 * (1.0 - 0.72 * u) * (0.75 + 0.5 * smoothstep(0.0, 0.2, u))
		# a joint of the spine with its thorn
		_hide(K, [p, p.lerp(q, 0.84)], [[w, w], [w * 0.7, w * 0.7]], side, 13, {"n": 5, "jag": 0.05, "line": 0.0, "hull": 1.0})
		if k % 2 == 0: K.tube([p.lerp(q, 0.4) - belly * w * 0.6, p.lerp(q, 0.95) - belly * w * 2.5], [w * 0.55, 0.0], 13, 3, 0.0, 0.8)
		if k > 5 and k < 31 and k % 2 == 0 and not s.chance(0.05):
			var big := (1.7 * sin(clampf((k - 3) / 20.0, 0.0, 1.0) * PI) if k < 18 else 1.0 * sin(clampf((k - 14) / 18.0, 0.0, 1.0) * PI)) + 0.3; var g := 0.10 + 0.07 * big
			for sd in [-1.0, 1.0]:
				var e: Vector3 = side * sd; var tr := t * -0.3 * big; var cut := 0.6 if s.chance(0.12) else 1.0
				K.tube([p + e * w * 0.6, p + e * big * 0.92 + belly * big * 0.35 + tr * 0.5, p + e * big * 0.98 + belly * big * 0.95 * cut + tr, p + e * big * 0.66 + belly * big * 1.4 + tr * 0.6].slice(0, 4 if cut == 1.0 else 3), [g, g, g * 0.8, 0.02], 13, 4, 0.0, 0.9)
	# the skull, looking along the ledge. Rows from the snout back: [x, y, half its breadth, half its height]
	K.push(Vector3(2.7 * m, 0.0, z0), 0.0, 1.3, Vector3(0, 0, 0.05))
	var rows := [[-2.7, 0.70, 0.40, 0.22], [-2.35, 0.86, 0.66, 0.36], [-1.3, 1.10, 0.70, 0.46], [-0.75, 1.30, 1.08, 0.50], [0.0, 1.38, 1.22, 0.52], [0.6, 1.20, 0.62, 0.40]]
	_hide(K, rows.map(func(q): return Vector3(q[0], q[1], 0)), rows.map(func(q): return [q[2], q[3]]), Vector3(0, 0, 1), 13, {"n": 8, "jag": 0.02, "sq": 2.6, "line": 0.25, "hull": 1.3})
	_hide(K, [Vector3(-2.35, 0.10, 0), Vector3(-1.0, 0.16, 0), Vector3(0.3, 0.7, 0)], [[0.5, 0.12], [0.85, 0.16], [0.95, 0.2]], Vector3(0, 0, 1), 13, {"n": 6, "jag": 0.03, "line": 0.2})
	for sd in [-1.0, 1.0]:
		# the sockets: black, with a brow that makes them angry
		var eye := Vector3(-0.72, 1.72, sd * 0.62); var ax := Vector3(0.9, 0.16, sd * 0.30); var ay := Vector3(-0.10, -0.30, sd * 0.62); var rim := []
		for k in 8: rim.append(eye + ax * cos(k / 8.0 * TAU) * 0.52 + ay * sin(k / 8.0 * TAU) * 0.46)
		K.cap(rim, eye, Vector3(0, 1, sd * 0.5), 8, rim.map(func(p): return (p - eye).normalized()), 0.0, 0.5)
		K.tube([eye + Vector3(-0.62, 0.02, -sd * 0.36), eye + Vector3(0.05, 0.20, -sd * 0.22), eye + Vector3(0.75, 0.14, sd * 0.26)], [0.07, 0.15, 0.09], 13, 4, 0.0, 0.8)
		K.shard(Vector3(-2.42, 1.17, sd * 0.24), 0.11, 0.1, [[0.0, 1.0], [1.0, 1.0]], {"n": 5, "pal": 8, "line": 0.0, "hull": 0.3})
		K.tube([Vector3(0.1, 1.6, sd * 0.8), Vector3(0.9, 2.1, sd * 1.25), Vector3(1.8, 2.2, sd * 1.45), Vector3(2.5, 1.9, sd * 1.35)], [0.27, 0.21, 0.13, 0.0], 13, 5, 0.2, 1.0)
		K.tube([Vector3(-2.35, 0.7, sd * 0.42), Vector3(-2.25, -0.02, sd * 0.46)], [0.15, 0.0], 13, 4, 0.0, 0.8)
		for k in 3: K.tube([Vector3(-1.85 + k * 0.42, 0.85, sd * 0.62), Vector3(-1.8 + k * 0.42, 0.40, sd * 0.66)], [0.10, 0.0], 13, 3, 0.0, 0.6)
	K.pop()
	s.plant("bush", s.verge(0.70, 0.8), 0.9)

# a giant of a dead tree, hollow, wound with old ropes; from its arms hang horned skulls and strips of cloth that knock in the wind
static func _rope_tree(s: Draw.Site) -> void:
	var K := s.K; var L := _sun(s); var c := s.verge(0.5, 0.62); var h := s.rnd(3.9, 4.5)
	var trunk := [c + Vector3(0.45 * L, h + 0.5, 0.1), c + Vector3(0.10 * L, h * 0.80, 0.0), c + Vector3(-0.25 * L, h * 0.45, 0), c + Vector3(-0.05 * L, 0.8, 0), c + Vector3(0, -0.4, 0)]
	_hide(K, trunk, [[0.95, 0.85], [1.15, 1.05], [1.12, 1.05], [1.4, 1.3], [2.0, 1.8]], Vector3.RIGHT, 13, {"n": 9, "jag": 0.10, "line": 0.8, "hull": 1.3})
	# its arms: each bends, and forks where it bends. [from, way, how long, how thick, forks still to come]
	var ends := []
	var arm := func(a: Vector3, d: Vector3, long: float, w: float, deep: int, go: Callable) -> void:
		var pts := [a]; var ws := [w]; var p := a; var dir := d.normalized()
		for k in 3:
			dir = (dir + Vector3(s.rnd(-0.35, 0.35), [-0.25, 0.45, 0.25][k] + s.rnd(-0.1, 0.1), s.rnd(-0.18, 0.18))).normalized(); p += dir * long / 3.0
			pts.append(p); ws.append(w * [0.70, 0.50, 0.36 if deep else 0.0][k])
		K.tube(pts, ws, 13, 6 if deep > 1 else (5 if deep else 4), 0.5 if deep > 1 else 0.0, 1.1)
		if deep == 0: ends.append(pts[1]); return
		var sd := signf(d.x) if absf(d.x) > 0.3 else 1.0
		go.call(pts[2], dir + Vector3(sd * 0.9, -0.35, s.rnd(-0.3, 0.2)), long * 0.66, ws[2] * 0.8, deep - 1, go)
		go.call(pts[3], dir + Vector3(-sd * 0.5, 0.35, s.rnd(-0.2, 0.3)), long * 0.6, ws[3] * 0.95, deep - 1, go)
		if deep > 1: go.call(pts[3], dir + Vector3(sd * 0.8, 0.1, 0), long * 0.55, ws[3] * 0.9, deep - 1, go)
	arm.call(trunk[1] + Vector3(-0.3 * L, 0.2, 0), Vector3(-1.0 * L, 0.25, -0.12), s.rnd(4.2, 4.8), 0.66, 2, arm)
	arm.call(trunk[0] + Vector3(0, -0.4, 0), Vector3(0.30 * L, 1.0, 0.05), s.rnd(3.4, 4.0), 0.82, 2, arm)
	arm.call(trunk[0] + Vector3(0.1 * L, -0.7, -0.1), Vector3(1.0 * L, 0.15, -0.15), s.rnd(3.6, 4.4), 0.46, 1, arm)
	K.tube([trunk[0] + Vector3(-0.35 * L, -0.5, 0.2), trunk[0] + Vector3(-0.8 * L, 0.5, 0.25), trunk[0] + Vector3(-0.7 * L, 1.3, 0.3)], [0.55, 0.36, 0.0], 13, 5, 0.6, 1.1)      # and one torn off
	# the hollow: black, with a lip of grown wood round it
	var f := Vector3(L * 0.60, 0, -0.80).normalized(); var x := f.cross(Vector3.UP); var hole := []; var lip := []
	for k in 14:
		var a := k / 14.0 * TAU; var y := 1.65 + 1.35 * sin(a); var w := 0.68 * cos(a) * (1.0 - 0.30 * sin(a)); var r := lerpf(1.72, 1.16, clampf(y / 2.0, 0, 1))
		var p := c + Vector3(-0.15 * L, y, 0) + x * w + f * sqrt(maxf(0.2, r * r - w * w)); hole.append(p); lip.append(p + f * 0.02)
	var mid := c + Vector3(-0.15 * L, 1.65, 0) + f * 1.45
	K.cap(hole, mid, f, 8, hole.map(func(p): return (p - mid).normalized()), 0.0, 0.0); lip.append(lip[0]); K.tube(lip, lip.map(func(_p): return 0.17), 13, 4, 0.4, 1.0)
	for k in 8:       # roots that grip the rock and hang over the brink
		var a := k / 8.0 * TAU + s.rnd(-0.2, 0.2); var u := Vector3(cos(a), 0, sin(a)); var out := s.rnd(2.8, 4.2); var e := c + u * out; e.z = maxf(e.z, s.rim(e.x / s.long) + 0.4)
		var over := e.z > s.brink(clampf(e.x / s.long, 0, 1)) - 0.3
		K.tube([c + u * 1.1 + Vector3(0, 0.8, 0), c.lerp(e, 0.62) + Vector3(0, 0.2, 0), e + Vector3(0, -2.4 if over else -0.15, 0)], [0.50, 0.30, 0.06], 13, 5, 0.5, 0.9)
	for q in [[0.70, 1.22], [0.76, 1.24], [0.83, 1.24]]:      # the ropes
		var ring := []; var tilt := s.rnd(-0.10, 0.10)
		for k in 13: var a := k / 12.0 * TAU; ring.append(c + Vector3((0.10 * (q[0] - 0.45) / 0.35 - 0.05) * L + cos(a) * q[1] * 1.04, h * q[0] + cos(a) * tilt, sin(a) * q[1]))
		K.tube(ring, ring.map(func(_p): return 0.13), 4, 4, 0.0, 0.8)
	# what hangs from the ends of the twigs, three skulls at most
	for i in mini(ends.size(), 9):
		var p: Vector3 = ends[i]
		if i % 2 == 1: continue
		var e := p + Vector3(0, -minf(s.rnd(1.0, 2.0), p.y * 0.45), 0); K.beam(p, e, 0.045, 0.045, 4, 3, 0.0, 0.5)
		if i % 4 == 0:
			K.shard(e + Vector3(0, 0.1, 0), 0.38, 0.9, [[0.0, 0.7], [0.3, 1.0], [0.6, 0.6], [1.0, 0.35]], {"n": 6, "pal": 4, "line": 0.0, "jag": 0.05, "rot": 0.0})
			for sd in [-1.0, 1.0]: K.tube([e + Vector3(sd * 0.25, -0.05, 0), e + Vector3(sd * 0.8, 0.05, 0), e + Vector3(sd * 0.95, 0.5, 0)], [0.12, 0.08, 0.0], 4, 4, 0.0, 0.6)
		else:
			for k in 3: Draw.flap(K, e + Vector3(-0.36 + k * 0.22, 0, 0), e + Vector3(-0.14 + k * 0.22, 0, 0), Vector3(s.rnd(-0.2, 0.2), -s.rnd(0.8, 1.4), 0), 5 if k == 1 else 4)

# a bell taller than any man in a frame of whole trunks, crossed over the beam. The rock has given way under one foot, the frame leans, the bell hangs true
static func _leaning_bell(s: Draw.Site) -> void:
	var K := s.K; var L := _sun(s); var c := s.verge(0.5, 0.64); var lean := 0.13 * L; var w := 3.0; var h := s.rnd(6.3, 6.8)
	Draw.box(K, c + Vector3(0, -0.5, 0), Vector3(8.2, 0.78, 3.4), 0, 0.08); Draw.box(K, c + Vector3(0.2 * L, 0.28, 0), Vector3(7.2, 0.35, 2.6), 0, 0.1)
	K.push(c + Vector3(0, 0.5, 0), 0.0, 1.0, Vector3(0, 0, lean))
	for sd in [-1.0, 1.0]:
		for e in [-1.0, 1.0]: K.tube([Vector3(sd * (w + 0.5), -0.6, e * 1.25), Vector3(sd * (w + 0.12), h * 0.5, e * 0.62), Vector3(sd * (w - 0.1), h - 0.3, e * 0.14), Vector3(sd * (w - 0.2), h + 1.35, e * -0.62)], [0.40, 0.32, 0.27, 0.17], 3, 6, 0.35, 1.1)
		K.beam(Vector3(sd * (w + 0.2), h * 0.42, -1.3), Vector3(sd * (w + 0.2), h * 0.42, 1.3), 0.17, 0.17, 3, 4, 0.3, 0.9)
		for k in 3: K.shard(Vector3(sd * (w - 0.08), h * 0.90 - k * 0.24, 0), 0.52, 0.2, [[0.0, 0.85], [0.3, 1.0], [0.7, 1.0], [1.0, 0.85]], {"n": 7, "pal": 4, "jag": 0.02, "line": 0.1, "rot": 0.0})
	_hide(K, [Vector3(-w - 1.9, h - 0.05, 0), Vector3(-w * 0.5, h + 0.14, 0), Vector3(w * 0.4, h + 0.04, 0), Vector3(w + 1.5, h + 0.16, 0)], [[0.40, 0.38], [0.50, 0.47], [0.52, 0.48], [0.44, 0.42]], Vector3(0, 0, 1), 3, {"n": 7, "jag": 0.06, "line": 0.4, "hull": 1.3, "top": 5})
	for sd in [-1.0, 1.0]: _strips(s, Vector3(sd * (w + 1.3), h - 0.35, -0.1), Vector3(sd * (w + 0.35), h * 0.52, -0.75), 0.25, 3, [4, 5, 4], 0.95)
	K.pop()
	# the bell
	var top := c + Vector3(-lean * h * 0.98, h + 0.15, 0); var bh := 3.7; var foot := top + Vector3(0, -1.0 - bh, 0)
	for sd in [-1.0, 1.0]: K.tube([top + Vector3(sd * 0.2, 0.2, 0), top + Vector3(sd * 0.32, -0.55, 0), top + Vector3(0, -1.05, 0)], [0.13, 0.13, 0.13], 4, 4, 0.0, 0.8)
	_turned(K, foot, [[bh, 0.35], [bh - 0.22, 0.95], [bh - 0.9, 1.22], [bh * 0.42, 1.38], [0.62, 1.55]], 14, 14, 0.35, 1.2)
	_turned(K, foot, [[0.66, 1.56], [0.56, 1.70], [0.34, 1.70], [0.0, 1.92]], 14, 5, 0.2, 1.2)
	_turned(K, foot, [[bh * 0.60, 1.34], [bh * 0.57, 1.42], [bh * 0.51, 1.42], [bh * 0.48, 1.36]], 14, 5, 0.0, 0.8)
	for k in 10: var a := (k + 0.5) / 10.0 * TAU; K.shard(foot + Vector3(cos(a) * 1.22, bh * 0.76, sin(a) * 1.22), 0.17, 0.3, [[0.0, 0.5], [0.5, 1.0], [1.0, 0.5]], {"n": 5, "pal": 5, "line": 0.0, "hull": 0.5})
	# the ram that strikes it, on two ropes, and the props somebody set
	var y := foot.y + 0.95; var ram := foot * Vector3(1, 0, 1) + Vector3(-L * 2.2, y, -0.2)
	K.beam(ram, ram + Vector3(-L * 2.6, 0.1, -0.1), 0.24, 0.27, 3, 6, 0.4, 1.0); K.beam(ram + Vector3(-L * 0.05, 0, 0), ram + Vector3(-L * 0.35, 0.01, 0), 0.30, 0.30, 8, 6, 0.0, 0.9)
	for q in [0.6, 2.1]: K.beam(ram + Vector3(-L * q, 0.2, 0), Vector3(ram.x - L * q + L * 0.2, c.y + h + 0.3, c.z), 0.05, 0.05, 4, 3, 0.0, 0.5)
	for q in [[-1.0, -0.6], [-1.0, 0.7]]: K.beam(c + Vector3(q[0] * -L * -(w + 3.0), 0.0, q[1] * 1.5), c + Vector3(-L * (w + 0.6 + lean * L * 3.0), h * 0.55, q[1] * 0.3), 0.2, 0.17, 3, 5, 0.3, 0.9)
	s.plant("bush", s.verge(0.5 + 0.36 * L, 0.7), 1.1); s.plant(s.pick(["weeper", "pine1"]), s.off(0.5 - 0.30 * L, 0.8, -0.6, 1.5), s.rnd(0.9, 1.1))

# steps on stone stumps climb from the ledge to a needle of rock, and on it a small old shrine under two roofs
static func _cloud_shrine(s: Draw.Site) -> void:
	var K := s.K; var m := s.long / 15.0; var top := s.rnd(2.7, 3.3); var c := Vector3(10.2 * m, top, s.brink(0.68, 3.5) + 4.6)
	K.shard(c, 3.0, 17.0, [[0.0, 0.92], [0.03, 1.0], [0.16, 0.86], [0.42, 0.95], [0.47, 1.3], [1.0, 1.8]], {"n": 8, "jag": 0.08, "rot": 0.0, "tilt": Vector2.ZERO, "hull": 1.3})
	for q in [[2.9, -1.4, 1.0, 1.5], [-2.4, -2.2, 2.0, 1.4], [1.2, -3.8, -2.0, 1.4], [3.9, -4.4, 0.0, 1.3]]: K.shard(c + Vector3(q[0], q[1], q[2]), q[3], 12.0, Draw.BLOCK, {"n": 6})
	# the way up
	var a := Vector3(2.7 * m, 0.0, s.verge(0.18, 0.75).z); var b := c + Vector3(-2.5, 0.05, -1.2); var n := 15; var bow := func(u: float) -> Vector3: return a.lerp(b, u) + Vector3(0, -0.35 * sin(u * PI), 0.9 * sin(u * PI))
	for k in n:
		var u := (k + 0.5) / n; var p: Vector3 = bow.call(u); var t: Vector3 = (bow.call(u + 0.03) - bow.call(u - 0.03)) * Vector3(1, 0, 1)
		K.push(p, atan2(-t.z, t.x)); Draw.box(K, Vector3(s.rnd(-0.03, 0.03), -0.42, s.rnd(-0.06, 0.06)), Vector3(0.62, 0.42, 2.1 * s.rnd(0.92, 1.06)), 0, 0.04, 0.35, 1.0); K.pop()
		if k in [3, 7, 11]: K.shard(p + Vector3(0, -0.4, 0), 0.95, 15.0, [[0.0, 0.9], [0.05, 0.8], [0.4, 1.0], [1.0, 1.9]], {"n": 6})
	for sd in [-1.0, 1.0]:      # two stone lamps at the foot
		var p := a + Vector3(-0.7, 0, sd * 1.5); p.z = maxf(p.z, s.rim(p.x / s.long) + 0.5)
		Draw.box(K, p, Vector3(0.6, 0.3, 0.6), 0, 0.03); Draw.box(K, p + Vector3(0, 0.3, 0), Vector3(0.3, 1.0, 0.3), 0, 0.02); Draw.box(K, p + Vector3(0, 1.3, 0), Vector3(0.58, 0.5, 0.58), 4, 0.0); _turned(K, p + Vector3(0, 1.8, 0), [[0.45, 0.05], [0.08, 0.55], [0.0, 0.5]], 4, 10, 0.2)
	# the shrine
	var L := _sun(s)
	K.push(c + Vector3(0.1, 0.0, 0.1), -L * 0.30)
	Draw.box(K, Vector3(0, -0.1, 0), Vector3(4.3, 0.5, 3.7), 10, 0.05)
	for x in [-1.5, 1.5]: for z in [-1.2, 1.2]: K.beam(Vector3(x, 0.3, z), Vector3(x, 2.5, z), 0.17, 0.15, 3, 5, 0.2, 0.9)
	Draw.box(K, Vector3(0, 0.4, 0.5), Vector3(2.5, 1.9, 1.5), 4, 0.0, 0.2); Draw.box(K, Vector3(0, 0.4, -0.28), Vector3(1.0, 1.5, 0.12), 8, 0.0, 0.0, 0.4)
	_roof(K, Vector3(0, 2.35, 0), 2.75, 2.45, 1.25, 2, 0.42, 0.45)
	Draw.box(K, Vector3(0, 3.3, 0), Vector3(1.7, 0.75, 1.2), 4, 0.0, 0.2)
	_roof(K, Vector3(0, 3.95, 0), 1.75, 1.55, 1.15, 2, 0.45, 0.38)
	K.shard(Vector3(0, 5.95, 0), 0.2, 0.9, [[0.0, 0.1], [0.35, 1.0], [0.6, 0.5], [1.0, 0.9]], {"n": 6, "pal": 5, "line": 0.0})
	K.pop()
	var g := c + Vector3(-2.5, 0, 0)
	_strips(s, g + Vector3(0.0, 2.0, -2.0), g + Vector3(-0.2, 2.0, 0.5), 0.3, 4, [4, 5], 0.7)
	for z in [-2.0, 0.5]: K.beam(g + Vector3(0, -0.1, z), g + Vector3(0, 2.3, z), 0.12, 0.10, 3, 5)
	s.plant("pine4", c + Vector3(3.1, -1.6, 1.0), s.rnd(0.95, 1.1), 0.0 if s.t.basis.x.x > 0 else PI); s.plant("bush", c + Vector3(-0.6, -0.2, -2.6), 0.9); s.plant("bush", c + Vector3(-2.4, -2.3, 1.9), 1.2)

# canes as thick as a man, a hut hung among them, and a swaying walk of canes from one stand to the other
static func _cane_walk(s: Draw.Site) -> void:
	var K := s.K; var L := _sun(s); var m := s.long / 16.0
	var A := Vector3(3.2 * m, 0, s.off(0.2, 1.1).z); var Z := Vector3(12.6 * m, 0, s.off(0.8, 1.4).z)
	K.shard(A + Vector3(0, -0.15, 0.6), 2.6, 15.0, Draw.BLOCK, {"n": 7}); K.shard(Z + Vector3(0, -0.15, 0.6), 2.4, 15.0, Draw.BLOCK, {"n": 7})
	var cane := func(p: Vector3, bow: Vector3, high: float, w: float) -> void:
		var pts := []; var ws := []
		for i in 6: var u := i / 5.0; pts.append(p + Vector3(0, high * u, 0) + bow * u * u); ws.append(lerpf(w, w * 0.45, u))
		K.tube(pts, ws, 14, 4, 0.2, 0.9)
		for i in 2:       # its joints, and near the top a few long leaves
			var u := 0.22 + i * 0.3; var q: Vector3 = p + Vector3(0, high * u, 0) + bow * u * u; K.shard(q, w * 1.35, 0.14, [[0.0, 1.0], [1.0, 1.0]], {"n": 4, "pal": 5, "line": 0.0, "hull": 0.4, "jag": 0.0})
		for i in 7:
			var u := 0.62 + 0.055 * i; var q: Vector3 = p + Vector3(0, high * u, 0) + bow * u * u; var a := s.rnd(0, TAU); var d := Vector3(cos(a), 0, sin(a)); var ln := s.rnd(1.1, 1.9)
			for e in 2:
				var dd := d.rotated(Vector3.UP, e * 0.7); var sw := dd.cross(Vector3.UP) * 0.2; var tip := q + dd * ln + Vector3(0, -s.rnd(0.3, 0.8), 0); var md := q.lerp(tip, 0.45) + Vector3(0, 0.15, 0)
				K.quad([q, md + sw, tip, md - sw], Vector3.UP, 14 if e == 0 else 2, [d, sw, dd, -sw], 0.0, 0.8); K.quad([q, md + sw, tip, md - sw], Vector3.DOWN, 14, [d, sw, dd, -sw], 0.0, 0.0)
	for a in [0.05, 0.75, 1.6, 2.5, 3.2, 4.1]: cane.call(A + Vector3(cos(a) * 2.1, -0.4, 0.5 + sin(a) * 1.6), Vector3(cos(a) * s.rnd(0.6, 1.8), 0, sin(a) * 0.9), s.rnd(7.4, 9.4), s.rnd(0.17, 0.22))
	for k in 5: var a := k * 1.25; cane.call(Z + Vector3(cos(a) * 1.4, -0.4, 0.5 + sin(a) * 1.2), Vector3(cos(a) * s.rnd(0.5, 1.5), 0, sin(a) * 0.8), s.rnd(6.4, 8.4), s.rnd(0.16, 0.2))
	# the hut and its floor; a ladder down to the ledge
	var y := 2.7; var hut := A + Vector3(0, y, 0.5)
	for k in 6: K.beam(hut + Vector3(-1.9, 0, (k - 2.5) * 0.52), hut + Vector3(1.9, 0, (k - 2.5) * 0.52), 0.24, 0.24, 3, 4, 0.3, 0.8)
	_turned(K, hut + Vector3(0, 0.1, 0.1), [[1.4, 1.05], [0.0, 1.1]], 8, 5, 0.4)
	_turned(K, hut + Vector3(0, 1.25, 0.1), [[1.75, 0.10], [1.35, 0.55], [0.55, 1.35], [0.0, 1.95], [-0.12, 1.75]], 9, 5, 0.7, 1.2)
	Draw.box(K, hut + Vector3(L * 0.45, 0.15, -0.98), Vector3(0.7, 1.05, 0.2), 8, 0.0, 0.0, 0.3)
	for x in [-0.35, 0.35]: K.beam(hut + Vector3(x - L * 1.0, 0.7, -1.5), hut + Vector3(x - L * 1.0, -y - 0.1, -1.95), 0.07, 0.07, 14, 4)
	for k in 6: var p := hut + Vector3(-L * 1.0, 0.25 - k * 0.5, -1.62 - k * 0.055); K.beam(p + Vector3(-0.45, 0, 0), p + Vector3(0.45, 0, 0), 0.055, 0.055, 14, 4)
	# the walk
	var q0 := hut + Vector3(1.8, 0.05, 0.2); var q1 := Z + Vector3(-1.2, 1.7, 0.4); var on := func(u: float) -> Vector3: return q0.lerp(q1, u) + Vector3(0, -1.5 * 4.0 * u * (1.0 - u), 0)
	for k in 18:
		if s.chance(0.08): continue
		var p: Vector3 = on.call((k + 0.5) / 18.0); K.beam(p + Vector3(s.rnd(-0.08, 0.08), 0, -0.75), p + Vector3(s.rnd(-0.08, 0.08), 0, 0.75), 0.15, 0.15, 5 if k % 3 else 14, 4, 0.2, 0.7)
	for z in [-0.75, 0.75]:
		var o := Vector3(0, 0, z); var pts := []; for k in 9: pts.append(on.call(k / 8.0) + o + Vector3(0, 0.95, 0))
		K.tube(pts, pts.map(func(_p): return 0.06), 4, 4, 0.0, 0.6)
		for k in [1, 3, 5, 7]: K.beam(pts[k], pts[k] + Vector3(0, -0.95, 0), 0.04, 0.04, 4, 3, 0.0, 0.4)
	for k in 5: K.beam(Z + Vector3(-1.4, 1.65, 0.4 + (k - 2) * 0.45), Z + Vector3(1.3, 1.65, 0.4 + (k - 2) * 0.45), 0.22, 0.22, 3, 4, 0.3, 0.8)
	s.plant("bamboo", A + Vector3(-2.6, -0.4, 1.0), 1.35); s.plant("bamboo", Z + Vector3(2.4, -0.6, 0.8), 1.3)

# a sword no hand could lift, driven through the ridge long ago: the rock is split where it went in
static func _old_sword(s: Draw.Site) -> void:
	var K := s.K; var L := _sun(s); var c := s.verge(0.52, 0.75); c.z = s.brink(0.45, 1.0) - 0.6
	# the split rock: slabs heaved up away from the blade
	for q in [[-2.1, 0.5, 0.9, 1.5, 0.45], [2.1, 0.7, 1.2, 1.5, -0.45], [-3.6, 0.9, 0.35, 1.2, 0.5], [3.6, 1.1, 0.5, 1.3, -0.45], [-1.2, 2.2, 0.7, 1.4, 0.3], [1.4, 2.5, 0.9, 1.5, -0.3], [-1.6, -0.9, 0.45, 0.8, 0.35], [1.8, -0.8, 0.55, 0.8, -0.4]]:
		var p := c + Vector3(q[0], q[2] * s.rnd(0.85, 1.25), q[1]); p.z = maxf(p.z, s.rim(clampf(p.x / s.long, 0.0, 1.0)) + q[3] * 0.9)
		K.shard(p, q[3], 13.0, Draw.BLOCK, {"n": 6, "tilt": Vector2(-q[4], s.rnd(-0.1, 0.1)), "rot": 0.0, "sq": Vector2(0.9, 1.0)})
	K.push(c + Vector3(L * 0.5, 0.2, 0.5), L * -0.95, 1.0, Vector3(0.34, 0, s.rnd(0.24, 0.32) * L))
	var t := 0.20; var g := s.rnd(6.4, 7.0); var prev := []
	for k in 8:       # the blade: one edge, a straight back, broadest low down; a dark groove along it, the edge notched
		var u := k / 7.0; var y := lerpf(-1.6, g, u); var back := lerpf(0.80, 0.62, u); var edge := lerpf(1.35, 0.72, u * u) - (s.rnd(0.0, 0.22) if k in [2, 3, 4, 5] else 0.0); var row := []
		for sd in [-1.0, 1.0]: row.append([Vector3(-L * edge, y + (s.rnd(-0.2, 0.2) if k > 0 and k < 7 else 0.0), 0), Vector3(-L * edge * 0.45, y, sd * t), Vector3(L * back * 0.70, y, sd * t), Vector3(L * back, y, sd * t * 0.8)])
		if prev.size():
			for e in 2:
				var o := Vector3(0, 0, [-1.0, 1.0][e])
				for i in 3:
					var da := Vector3(-L, 0, 0) if i == 0 else o; var db := Vector3(L, 0, 0) if i == 2 else o
					K.quad([prev[e][i], prev[e][i + 1], row[e][i + 1], row[e][i]], o + Vector3((i - 1) * L, 0, 0) * 0.4, [9, 0, 9][i], [da, db, db, da], [0.0, 0.0, 0.0][i], 1.4 if i != 1 else 0.0)
				if k > 1: K.quad([prev[e][2] + o * 0.03 - Vector3(L * 0.34, 0, 0), prev[e][2] + o * 0.03 - Vector3(L * 0.08, 0, 0), row[e][2] + o * 0.03 - Vector3(L * 0.08, 0, 0), row[e][2] + o * 0.03 - Vector3(L * 0.34, 0, 0)], o, 8, [o, o, o, o], 0.0, 0.0)
			K.quad([prev[0][3], prev[1][3], row[1][3], row[0][3]], Vector3(L, 0, 0), 9, [Vector3(L, 0, 0), Vector3(L, 0, 0), Vector3(L, 0, 0), Vector3(L, 0, 0)], 0.0, 1.0)
		prev = row
	# an iron plate for a guard, a grip long enough for two giant hands, in rags, and a ring at its end
	_hide(K, [Vector3(0, g + 0.32, 0), Vector3(0, g + 0.18, 0), Vector3(0, g - 0.12, 0)], [[1.05, 0.62], [1.28, 0.80], [1.12, 0.66]], Vector3.RIGHT, 8, {"n": 10, "jag": 0.03, "line": 0.3, "hull": 1.4})
	for k in 6: K.shard(Vector3(0, g + 2.85 - k * 0.45, 0), 0.34 + 0.04 * (k % 2), 0.47, [[0.0, 0.88], [0.3, 1.0], [0.75, 1.0], [1.0, 0.88]], {"n": 7, "pal": 5 if k in [1, 4] else 4, "line": 0.1, "jag": 0.03})
	var ring := []; for k in 11: ring.append(Vector3(sin(k / 10.0 * TAU) * 0.68, g + 3.45 + cos(k / 10.0 * TAU) * 0.68, 0))
	K.tube(ring, ring.map(func(_p): return 0.19), 8, 5, 0.0, 1.1)
	for k in 3: Draw.flap(K, Vector3(-L * 0.25, g + 3.0 - k * 0.35, -0.1), Vector3(-L * 0.25, g + 2.5 - k * 0.35, 0.1), Vector3(-L * s.rnd(1.6, 2.8), -s.rnd(0.2, 1.4), -0.3), [4, 5, 4][k])
	K.pop()
	# those who came to look left stones
	for k in 3:
		var p := s.verge(0.24 + k * 0.045 if L < 0 else 0.76 - k * 0.045, 0.5 + 0.15 * k); var y := 0.0
		for j in 3 + int(s.rnd(0, 2)): var rr := 0.42 - 0.08 * j; K.shard(p + Vector3(s.rnd(-0.05, 0.05), y + 0.26, 0), rr, 0.28, [[0.0, 0.8], [0.4, 1.0], [1.0, 0.85]], {"n": 6, "line": 0.0, "hull": 0.7}); y += 0.25
	s.plant("bare", c + Vector3(-L * 4.0, 0.3, 1.2), s.rnd(0.9, 1.1)); s.plant("bush", c + Vector3(L * 3.6, 0.4, 0.9), 1.1)

# a boulder that somebody chained between two pillars over the gorge, and what for nobody knows
static func _hung_stone(s: Draw.Site) -> void:
	var K := s.K; var L := _sun(s); var m := s.long / 15.0; var z := s.brink(0.5, 5.0) - 0.2; var h := s.rnd(6.0, 6.7); var mid := Vector3(7.5 * m, s.rnd(1.7, 2.3), z + 1.0)
	var tops := []
	for sd in [-1.0, 1.0]:
		var p := Vector3((7.5 + sd * 4.9) * m, 0, z); var broke: float = 0.72 if sd == L else 1.0; var hh := h * broke; var out: float = sd * 0.75
		Draw.box(K, p + Vector3(0, -0.4, 0), Vector3(2.9, 0.85, 2.8), 0, 0.08); K.shard(p + Vector3(0, -0.2, 0.4), 1.9, 14.0, Draw.BLOCK, {"n": 6, "jag": 0.06})
		# a square pillar of three great blocks, leaning away from the weight
		for k in 3:
			var u0 := k / 3.0; var u1 := (k + 1) / 3.0; var wd := lerpf(0.98, 0.78, u0); var j := Vector3(s.rnd(-0.07, 0.07), 0, s.rnd(-0.07, 0.07))
			_hide(K, [p + j + Vector3(out * u1, 0.4 + hh * u1 - 0.05, 0), p + j + Vector3(out * u0, 0.4 + hh * u0, 0)], [[wd * 0.95, wd * 0.95], [wd, wd]], Vector3(1, 0, 0.35), 0, {"n": 8, "jag": 0.02, "sq": 5.0, "line": 0.6, "hull": 1.2})
		var t := p + Vector3(out, 0.4 + hh, 0)
		if broke == 1.0: Draw.box(K, t + Vector3(0, 0, 0), Vector3(2.5, 0.6, 2.3), 0, 0.08); Draw.box(K, t + Vector3(0, 0.6, 0), Vector3(1.7, 0.5, 1.6), 10, 0.08); K.shard(t + Vector3(0, 2.4, 0), 0.7, 1.4, [[0.0, 0.05], [0.8, 1.0], [1.0, 0.9]], {"n": 4, "jag": 0.0})
		else: K.shard(t + Vector3(0, 0.75, 0), 0.85, 1.0, [[0.0, 0.5], [0.4, 0.9], [1.0, 1.0]], {"n": 6, "tilt": Vector2(0.6 * sd, 0.2)})
		for y in [0.52, 0.90]:      # iron collars where the chains hold
			var q := p + Vector3(out * y, 0.4 + hh * y, 0); _hide(K, [q + Vector3(0, 0.2, 0), q + Vector3(0, -0.2, 0)], [[1.02, 1.02], [1.04, 1.04]], Vector3(1, 0, 0.35), 8, {"n": 8, "jag": 0.0, "sq": 5.0, "line": 0.0, "hull": 1.0})
			tops.append([q + Vector3(-sd * 0.95, 0, -0.1), sd, y])
	for q in tops: _chain(K, q[0], mid + Vector3(q[1] * 2.7, 1.05 if q[2] > 0.7 else -0.35, -0.3), 0.3, 0.95)
	_chain(K, mid + Vector3(0.7 * L, -1.4, -0.6), mid + Vector3(1.2 * L, -6.6, -0.2), 0.0, 0.95)
	# the boulder: broken out of some mountain, a pine still on it. Two turns of iron hold it
	K.shard(mid + Vector3(0, 2.4, 0), 2.35, 5.4, [[0.0, 0.50], [0.10, 0.74], [0.30, 1.0], [0.50, 1.06], [0.70, 0.76], [1.0, 0.16]], {"n": 7, "jag": 0.13, "hull": 1.6, "line": 0.8, "tilt": Vector2(0.18 * L, 0.0), "sq": Vector2(1.12, 0.95)})
	K.shard(mid + Vector3(-1.5 * L, 0.7, -0.9), 1.1, 2.6, [[0.0, 0.6], [0.15, 0.9], [0.5, 1.0], [1.0, 0.1]], {"n": 6}); K.shard(mid + Vector3(1.3 * L, 0.2, -0.8), 1.2, 3.0, [[0.0, 0.7], [0.12, 0.95], [0.5, 0.9], [1.0, 0.1]], {"n": 6})
	for y in [1.05, -0.35]:
		var ring := []; var rr := 2.22 if y > 0 else 2.3; var tip := 0.42 * L if y > 0 else -0.3 * L
		for k in 15: var a := k / 14.0 * TAU; ring.append(mid + Vector3(cos(a) * rr * 1.08, y + cos(a) * tip, sin(a) * rr * 0.92))
		K.tube(ring, ring.map(func(_p): return 0.16), 8, 4, 0.0, 0.9)
	s.plant(s.pick(["pine1", "pine3"]), mid + Vector3(0.2, 2.25, 0.1), s.rnd(0.75, 0.9)); s.plant("bush", mid + Vector3(-1.4 * L, 0.95, -1.0), 0.9)
	s.plant("bare", Vector3((7.5 - L * 6.6) * m, 0, z + 0.6), s.rnd(0.8, 1.0)); s.plant("bush", Vector3((7.5 + L * 6.4) * m, -0.1, z + 0.3), 1.1)

# a lone pillar out in the gorge, joined to the path by a rope bridge that has lost its middle, an old gate at the path's end of it
static func _broken_bridge(s: Draw.Site) -> void:
	var K := s.K; var bx := 0.3 * s.long; var x := bx + 11.0
	var z0 := s.brink(0.3, 2.2); var z1 := z0 + 7.5
	K.shard(Vector3(bx, 0.02, z0 - 0.2), 2.9, 14.0, Draw.BLOCK, {"n": 7, "sq": Vector2(1.1, 0.9), "rot": 0.0, "jag": 0.03})
	K.shard(Vector3(x - 1.0, 1.0, z1 + 2.6), 3.0, 17.0, Draw.SPIRE, {"n": 7, "tilt": Vector2(0.10, -0.05), "jag": 0.08})
	K.shard(Vector3(x - 4.6, -2.4, z1 + 3.4), 1.8, 13.0, Draw.SPIRE, {"n": 6, "tilt": Vector2(0.3, -0.1)})
	K.shard(Vector3(x + 2.6, -3.4, z1 + 1.8), 1.5, 12.0, Draw.SPIRE, {"n": 6, "tilt": Vector2(0.3, -0.1)})
	s.plant("pine4", Vector3(x - 1.6, 0.9, z1 + 3.3), 2.0, 0.5); s.plant("pine2", Vector3(x - 4.6, -2.6, z1 + 3.4), 1.0, -0.4)
	# the old gate: two whole trunks leaned together and lashed where they cross, a rope ring and torn ochre strips
	var g := z0 - 0.3; var cr := Vector3(bx, 4.7, g)
	for q in [[2.5, -1.05, 0.0], [-2.6, 0.85, -0.16]]:
		var foot := Vector3(bx + q[0], -0.2, g + q[2]); var tip := Vector3(bx + q[1], 6.6, g - q[2] * 0.45 - 0.05)
		K.tube([foot, foot.lerp(tip, 0.35) + Vector3(-q[0] * 0.06, 0, 0), foot.lerp(tip, 0.7), tip], [0.30, 0.23, 0.19, 0.09], 3, 6, 0.3, 0.9)
		K.shard(foot + Vector3(0, 0.55, 0), 0.55, 0.7, [[0.0, 0.8], [0.2, 1.0], [1.0, 1.15]], {"n": 5, "line": 0.2})
	for k in 3: K.shard(cr + Vector3(-0.02, 0.36 - k * 0.24, -0.05), 0.50, 0.2, [[0.0, 0.85], [0.3, 1.0], [0.7, 1.0], [1.0, 0.85]], {"n": 8, "pal": 4, "jag": 0.02, "line": 0.1, "rot": 0.0})
	var ring := []; var rw := []
	for k in 13: ring.append(cr + Vector3(sin(k / 12.0 * TAU) * 0.72, -1.25 + cos(k / 12.0 * TAU) * 0.72, -0.30)); rw.append(0.10)
	K.tube(ring, rw, 4, 5, 0.0, 0.8)
	for k in 5:       # strips of cloth, each torn at another length
		var a := cr + Vector3(1.15 - k * 0.5, -0.75 - absf(k - 2) * 0.42, -0.34 + 0.1 * absf(k - 2)); var ln: float = [1.0, 1.5, 0.7, 1.7, 0.9][k]
		if k != 2: Draw.flap(K, a, a + Vector3(-0.36, 0.03, 0), Vector3(-0.16, -ln, -0.10), 5)
	# the bridge: ropes that sag, planks to a third of the way, and at the other side the few that still hang on
	var A := Vector3(bx + 1.4, 0.0, z0 + 1.5); var Z := Vector3(x - 3.2, 0.9, z1 + 1.6); var run := (Z - A) * Vector3(1, 0, 1); var cross := run.normalized().cross(Vector3.UP)
	var sag := func(t: float) -> Vector3: return A.lerp(Z, t) + Vector3(0, -2.5 * sin(t * PI), 0)
	for d in [-0.9, 0.9]:
		var pts := []; var wss := []; var low := []
		for k in 12: pts.append(sag.call(k / 11.0) + cross * d + Vector3(0, 1.0, 0)); wss.append(0.055); low.append(sag.call(k / 11.0) + cross * d * 0.9)
		K.tube(pts, wss, 4, 4, 0.0, 0.5); K.tube(low, wss, 4, 4, 0.0, 0.5)
		for e in [A, Z]: K.beam(e + cross * d + Vector3(0, -0.4, 0), e + cross * d + Vector3(0, 1.5, 0), 0.13, 0.11, 3, 5)
	for k in 19:
		if k in [7, 9, 10, 11, 12, 14]: continue
		var q: Vector3 = sag.call((k + 0.4) / 19.0); var tl := s.rnd(-0.1, 0.1) if k < 13 else s.rnd(0.1, 0.5)
		K.beam(q - cross * 1.05 + Vector3(0, tl, 0), q + cross * 1.05 - Vector3(0, tl, 0), 0.20, 0.20, 3, 4, 0.3, 0.7)
