# The mountains behind the far side, in sections 25 to 50 metres long. z 0 is the lane's middle, as everywhere: from about s.hw + 14 to
# s.hw + 30 out. Behind them stand the pale ranks every battlefield has (field.gd _ranks). s.K for what is near and dark, s.F for pale.
# Each gives the skyline another shape, and is low at its ends, so any two look right side by side.
extends RefCounted

const Draw := preload("res://godot/battle/lands/ink/kit.gd")
const Plants := preload("res://godot/battle/lands/ink/plants.gd")

const SECTIONS := {
	"masses": {"len": 34.0, "tags": []},
	"needles": {"len": 32.0, "tags": ["crags", "pines"]},
	"table": {"len": 40.0, "tags": ["pines", "shrine"]},
	"horn": {"len": 30.0, "tags": ["bones", "crags"]},
	"thread_fall": {"len": 34.0, "tags": ["water"]},
	"sky_arch": {"len": 38.0, "tags": []},
	"terraces": {"len": 36.0, "tags": ["bamboo"]},
	"watch": {"len": 30.0, "tags": ["shrine", "ruins"]},
	"open_sky": {"len": 25.0, "tags": []},
}
# down a mountain's height, as kit.gd SPIRE, with fewer bands: [share of depth, share of radius]
const NEEDLE := [[0.0, 0.05], [0.12, 0.36], [0.50, 0.85], [1.0, 1.5]]
const MOUNT := [[0.0, 0.07], [0.16, 0.40], [0.44, 0.86], [1.0, 1.7]]
const MESA := [[0.0, 0.93], [0.05, 1.0], [0.42, 1.06], [0.48, 1.22], [1.0, 1.5]]
const STUB := [[0.0, 0.62], [0.06, 0.88], [0.42, 1.10], [1.0, 1.6]]
const STEP := [[0.0, 0.97], [0.05, 1.0], [1.0, 1.10]]

static func build(id: String, s: Draw.Site) -> void:
	match id:
		"masses": _masses(s)
		"needles": _needles(s)
		"table": _table(s)
		"horn": _horn(s)
		"thread_fall": _thread_fall(s)
		"sky_arch": _sky_arch(s)
		"terraces": _terraces(s)
		"watch": _watch(s)
		"open_sky": _open_sky(s)

# a point at share u of the length, d metres beyond the walking ground
static func _p(s: Draw.Site, u: float, d: float, y: float) -> Vector3: return Vector3(u * s.long, y, s.hw + d)

# a rock from the gorge's floor up to p
static func _rock(I: Draw.Ink, p: Vector3, rad: float, levels: Array, o := {}) -> void: I.shard(p, rad, 16.0 + p.y, levels, o)

# low pale peaks far behind, n of them
static func _behind(s: Draw.Site, n: int, y0: float, y1: float, d := 27.0) -> void:
	for k in n: _rock(s.F, _p(s, (k + s.rnd(0.15, 0.85)) / n, d + s.rnd(-2, 3), s.rnd(y0, y1)), s.rnd(2.6, 4.4), MOUNT, {"n": 5, "pal": 9, "line": 0.35})

# rings of rock along a line of points, the top one first: for what leans, bends or spans
static func _spur(I: Draw.Ink, pts: Array, ws: Array, n: int, pal := 0, jag := 0.12, line := 0.5, flat := 1.0) -> void:
	var rings := []; var a0 := I.rnd(0, TAU); var rr := range(n).map(func(_i): return I.rnd(1.0 - jag, 1.0 + jag))
	for k in pts.size():
		var ring := []
		for i in n:
			var a := a0 + i * TAU / n; var q: float = ws[k] * rr[i] * I.rnd(1.0 - jag * 0.6, 1.0 + jag * 0.6)
			ring.append(pts[k] + Vector3(cos(a) * q, I.rnd(-0.12, 0.12) * ws[k], sin(a) * q * flat))
		rings.append(ring)
	I.loft(rings, pts, pal, line)

static func _masses(s: Draw.Site) -> void:
	for g in [[0.2, 20.0, 1.0, 5.0], [0.78, 24.0, 1.2, 7.5]]:
		var c := Vector3(g[0] * s.long + s.rnd(-2, 2), 0, s.hw + g[1])
		for k in 7:
			var a := k * 2.4 + s.rnd(-0.3, 0.3); var dd: float = 0.0 if k == 0 else (2.6 + k * 0.95) * g[2]
			var p := c + Vector3(cos(a) * dd * 1.5, g[3] - k * s.rnd(1.1, 1.9), sin(a) * dd * 0.8)
			s.K.shard(p, (3.4 - k * 0.22) * g[2] * s.rnd(0.85, 1.15), 16.0 + p.y, Draw.PEAK if k < 3 else Draw.SPIRE, {"n": 7, "tilt": Vector2(s.rnd(0.0, 0.4), s.rnd(-0.3, 0)), "lean": Vector3(s.rnd(-0.06, 0.12), 0, 0)})
			if k >= 3 or s.chance(0.3): s.plant(s.pick(Plants.PINES), p + Vector3(0, -0.4 if k >= 3 else -3.0, -0.2 if k >= 3 else -1.6), s.rnd(1.1, 1.7))
	for k in 6: s.F.shard(Vector3((k + s.rnd(0.1, 0.9)) / 6.0 * s.long, -5.5 + s.rnd(-3.5, 3.0), s.hw + 15 + s.rnd(-2, 3)), 3.4 * s.rnd(0.55, 1.1), 12.0, Draw.PEAK, {"n": 6, "pal": 9, "line": 0.35})

# a comb of thin peaks, all bent the same way
static func _needles(s: Draw.Site) -> void:
	var n := 8 + int(s.rnd(0, 2)); var top := s.rnd(0.35, 0.65); var lean := s.rnd(0.08, 0.2)
	for k in n:
		var u := lerpf(0.10, 0.90, (k + s.rnd(-0.22, 0.22)) / (n - 1)); var h := lerpf(s.rnd(9.0, 11.5), -1.5, pow(absf(u - top) / 0.6, 0.8)) + (s.rnd(-1.0, 1.0) if k % 2 else s.rnd(-4.5, -2.5))
		_rock(s.K, _p(s, u, s.rnd(17.5, 20.5) + 2.0 * (k % 2), h), s.rnd(1.7, 2.5), NEEDLE, {"n": 5, "lean": Vector3(-lean, 0, 0.02), "sq": Vector2(1.0, 0.85)})
	for k in 3: s.plant(s.pick(Plants.PINES), _p(s, s.rnd(0.12, 0.88), s.rnd(15.5, 17.5), s.rnd(-5.0, -2.5)), s.rnd(1.1, 1.6))
	_behind(s, 4, 2.0, 7.0)

# a table mountain: sheer walls, cedars on its flat top, a piece broken off beside it
static func _table(s: Draw.Site) -> void:
	var c := _p(s, s.rnd(0.44, 0.52), 24.0, s.rnd(1.0, 3.5)); var w := s.rnd(0.155, 0.185) * s.long
	_rock(s.K, c, w, MESA, {"n": 10, "sq": Vector2(1.35, 0.72), "rot": 0.0, "jag": 0.07, "tilt": Vector2(0.02, -0.03)})
	_rock(s.K, c + Vector3(-w * 0.45, 1.3, 1.6), w * 0.46, MESA, {"n": 7, "sq": Vector2(1.3, 0.7), "rot": 0.0, "jag": 0.08})
	_rock(s.K, c + Vector3(w * 1.75, -s.rnd(2.2, 3.6), -1.5), w * 0.34, MESA, {"n": 6, "tilt": Vector2(-0.12, 0.0)})
	_rock(s.K, c + Vector3(-w * 1.7, -s.rnd(5.0, 6.5), -3.0), w * 0.36, STUB, {"n": 6, "tilt": Vector2(0.2, -0.1)})
	for q in [[-0.62, 1.3, 1.0], [-0.30, 1.3, 2.2], [0.25, 0.0, -1.5], [0.55, 0.0, 0.8], [0.9, 0.0, -0.6]]:
		if q[0] < 0.8 or s.chance(0.5): s.plant("cedar", c + Vector3(q[0] * w + s.rnd(-0.5, 0.5), q[1] - 0.1, q[2]), s.rnd(0.95, 1.5))
	_behind(s, 3, 0.0, 6.0)

# one great horn bent over the gorge, broken stubs round its foot
static func _horn(s: Draw.Site) -> void:
	var c := _p(s, s.rnd(0.36, 0.46), 21.0, 0.0); var h := s.rnd(10.0, 13.0); var b := s.rnd(5.5, 8.0)
	_spur(s.K, [c + Vector3(b, h, -0.8), c + Vector3(b * 0.62, h * 0.86, -0.6), c + Vector3(b * 0.22, h * 0.58, -0.2), c + Vector3(0, h * 0.18, 0), c + Vector3(-0.6, -5.0, 0), c + Vector3(-1.0, -16.0, 0)], [0.12, 1.25, 2.5, 3.6, 5.0, 7.0], 7)
	for q in [[-6.2, 0.5, -1.0, 2.5], [5.8, -2.0, -3.0, 2.2], [10.5, 1.5, 1.5, 2.3], [15.0, -3.0, -1.0, 1.9]]:
		_rock(s.K, c + Vector3(q[0] * s.rnd(0.9, 1.1), q[1] + s.rnd(-1.2, 1.2), q[2]), q[3], MOUNT if q[1] > 0.0 else STUB, {"n": 6, "tilt": Vector2(s.rnd(0.1, 0.4), -0.1), "lean": Vector3(-0.08, 0, 0)})
	s.plant(s.pick(Plants.PINES), c + Vector3(5.8, -2.6, -3.0), s.rnd(1.0, 1.4)); s.plant("bare", c + Vector3(-3.6, -3.4, -3.4), s.rnd(1.1, 1.5))
	_behind(s, 4, 0.0, 5.0)

# a mountain with a cleft down its face, a thread of water falling in it, over a ledge half way
static func _thread_fall(s: Draw.Site) -> void:
	var c := _p(s, s.rnd(0.44, 0.56), 21.5, 0.0); var h := s.rnd(5.0, 7.5); var K := s.K
	_rock(K, c + Vector3(0.3, h - 1.6, 1.8), 4.2, Draw.BLOCK, {"n": 7, "sq": Vector2(1.2, 0.8), "rot": 0.0, "tilt": Vector2(0.0, 0.15), "jag": 0.08})
	_rock(K, c + Vector3(-5.4, h + 2.6, 0.2), 4.9, MOUNT, {"n": 7, "lean": Vector3(-0.02, 0, 0)}); _rock(K, c + Vector3(5.6, h + 0.2, 0.0), 4.4, MOUNT, {"n": 7, "lean": Vector3(0.03, 0, 0)})
	_rock(K, c + Vector3(-10.0, h - 7.0, -1.0), 3.0, MOUNT, {"n": 6}); _rock(K, c + Vector3(10.4, h - 8.5, -0.5), 3.0, STUB, {"n": 6, "tilt": Vector2(-0.2, -0.1)})
	var z := -3.4; var y := h * 0.32
	_rock(K, c + Vector3(0.2, y, z + 0.9), 2.2, STUB, {"n": 6, "tilt": Vector2(0.0, 0.1)})
	Draw.falls(K, c + Vector3(-0.55, h - 1.6, z + 1.6), c + Vector3(0.75, h - 1.7, z + 1.6), h - 1.6 - y, Vector3(0, 0, -1.7), 4)
	Draw.falls(K, c + Vector3(-0.9, y + 0.1, z - 1.0), c + Vector3(1.1, y + 0.05, z - 1.0), y + 14.0, Vector3(0.2, 0, -1.6), 4)
	s.plant(s.pick(Plants.PINES), c + Vector3(-2.2, h - 1.8, 1.4), s.rnd(1.0, 1.4)); s.plant("weeper", c + Vector3(2.6, h - 1.8, 0.6), s.rnd(1.0, 1.3)); s.plant(s.pick(Plants.PINES), c + Vector3(10.4, h - 8.9, -0.6), s.rnd(1.1, 1.5))
	_behind(s, 3, 0.0, 6.0)

# two peaks and the bow of rock that still joins them
static func _sky_arch(s: Draw.Site) -> void:
	var a := _p(s, 0.26, 21.0, s.rnd(6.0, 8.5)); var b := _p(s, 0.72, 22.5, s.rnd(4.0, 6.5)); var K := s.K
	_rock(K, a, 4.6, MOUNT, {"n": 7, "lean": Vector3(-0.10, 0, 0)}); _rock(K, b, 4.2, MOUNT, {"n": 7, "lean": Vector3(0.12, 0, 0)})
	var p0 := a + Vector3(-0.4, -a.y - 1.2, 0); var p1 := b + Vector3(0.4, -b.y - 1.6, 0); var rise := s.rnd(3.2, 4.4)
	var pts := []; var ws := []
	for k in 7:
		var u := k / 6.0; pts.append(p0.lerp(p1, u) + Vector3(0, rise * 4.0 * u * (1.0 - u) + K.rnd(-0.25, 0.25), 0)); ws.append(lerpf(1.15, 2.0, pow(absf(u * 2.0 - 1.0), 1.5)) * K.rnd(0.9, 1.1))
	K.tube(pts, ws, 0, 6, 0.4, 1.0)
	_rock(K, a + Vector3(-5.6, -s.rnd(5.5, 7.5), -1.5), 2.8, STUB, {"n": 6, "tilt": Vector2(0.3, -0.1)}); _rock(K, b + Vector3(5.4, -s.rnd(4.0, 6.0), -1.0), 2.7, MOUNT, {"n": 6})
	s.plant("pine4", pts[4] + Vector3(0, 1.0, 0), s.rnd(0.9, 1.2)); s.plant(s.pick(Plants.PINES), a + Vector3(-5.6, -8.0, -1.6), s.rnd(1.1, 1.5))
	if s.chance(0.6): s.plant("bush", pts[2] + Vector3(0, 1.1, 0), s.rnd(1.0, 1.5))
	_behind(s, 3, -2.0, 3.0)

# a hill cut into steps long ago, bamboo standing on them
static func _terraces(s: Draw.Site) -> void:
	var c := _p(s, s.rnd(0.46, 0.54), 26.0, 0.0); var y := s.rnd(4.5, 6.5); var w := 0.078 * s.long; var x := 0.0; var spots := []
	var moss: Array = s.pick([[1, 3], [0, 2, 3], [2, 4]])
	for k in 6:
		var rad := w * (1.0 + k * 0.33); var p := c + Vector3(x, y, -1.25 * k)
		_rock(s.K, p, rad, STEP, {"n": 8, "sq": Vector2(1.45, 0.6), "rot": 0.0, "jag": 0.04, "top": 14 if k in moss else -1, "line": 0.45})
		spots.append(p + Vector3((1.0 if k % 2 else -1.0) * rad * s.rnd(0.85, 1.05), -0.1, -rad * 0.18))
		y -= s.rnd(1.7, 2.3); x += s.rnd(-0.5, 0.5) * w
	for k in 5: s.plant("bamboo" if k != 3 else "shoots", spots[k], s.rnd(0.9, 1.35))
	_rock(s.K, c + Vector3(-0.40 * s.long, -s.rnd(1.0, 3.0), 0), 2.8, STUB, {"n": 6, "tilt": Vector2(0.2, -0.1)}); _rock(s.K, c + Vector3(0.40 * s.long, -s.rnd(3.0, 5.0), -1.0), 2.6, STUB, {"n": 6, "tilt": Vector2(-0.2, -0.1)})
	_behind(s, 4, 3.0, 8.0, 28.0)

# four walls or four eaves: square rings, [height, half the width] from the top down
static func _square(K: Draw.Ink, a: Vector3, rows: Array, pal: int, lift := 0.0) -> void:
	var rings := []
	for k in rows.size():
		var q: Array = rows[k]; var up := lift if k == rows.size() - 1 else 0.0
		rings.append([[-1, -1], [1, -1], [1, 1], [-1, 1]].map(func(e): return a + Vector3(e[0] * q[1], q[0] + up, e[1] * q[1])))
	K.loft(rings, rows.map(func(q): return a + Vector3(0, q[0], 0)), pal, 0.2, 0.8, true, -1, lift > 0.0)

# a cliff with an old watchtower on its edge: two rooms, two wide roofs, nobody in it
static func _watch(s: Draw.Site) -> void:
	var c := _p(s, s.rnd(0.40, 0.55), 20.5, s.rnd(-1.0, 1.0)); var K := s.K
	_rock(K, c, 4.0, Draw.BLOCK, {"n": 8, "sq": Vector2(1.15, 0.9), "rot": 0.0, "jag": 0.07, "lean": Vector3(0.05, 0, 0.06)})
	_rock(K, c + Vector3(5.6, -s.rnd(3.0, 4.2), 0.5), 3.0, STUB, {"n": 7, "tilt": Vector2(-0.15, -0.1)}); _rock(K, c + Vector3(-6.0, s.rnd(1.0, 3.5), 3.0), 3.6, MOUNT, {"n": 7}); _rock(K, c + Vector3(-10.0, -7.0, 0), 2.4, STUB, {"n": 6})
	K.push(c + Vector3(-0.4, -0.05, -0.4), 0.5, s.rnd(1.05, 1.25))
	_square(K, Vector3.ZERO, [[0.9, 1.25], [0.0, 1.5]], 0); _square(K, Vector3(0, 0.9, 0), [[1.7, 0.9], [0.0, 1.0]], 3)
	_square(K, Vector3(0, 2.3, 0), [[1.15, 0.6], [0.45, 1.05], [0.0, 1.95]], 8, 0.14)
	_square(K, Vector3(0, 3.4, 0), [[1.2, 0.6], [0.0, 0.65]], 3); _square(K, Vector3(0, 4.4, 0), [[1.6, 0.05], [0.6, 0.6], [0.0, 1.45]], 8, 0.14)
	K.beam(Vector3(0, 5.9, 0), Vector3(0, 6.9, 0), 0.07, 0.03, 8, 3)
	K.pop()
	s.plant("pine4", c + Vector3(2.6, -0.1, -0.5), s.rnd(0.8, 1.0)); s.plant(s.pick(Plants.PINES), c + Vector3(5.6, -4.2, 0.4), s.rnd(1.0, 1.4)); s.plant(s.pick(Plants.PINES), c + Vector3(-10.0, -7.3, 0), s.rnd(1.1, 1.5))
	_behind(s, 4, 1.0, 6.0)

# nothing but mist, and two small rocks far out in it
static func _open_sky(s: Draw.Site) -> void:
	for u in [s.rnd(0.15, 0.4), s.rnd(0.6, 0.85)]: _rock(s.F, _p(s, u, s.rnd(19.0, 24.0), s.rnd(-6.5, -3.5)), s.rnd(1.6, 2.4), STUB, {"n": 6, "pal": 9, "line": 0.35, "tilt": Vector2(0.3, -0.1)})

# a pier of old masonry from the mist up to a, wider at its foot, broken off unevenly: rough is how much. flat: how deep for its width
static func _pier(I: Draw.Ink, a: Vector3, w: float, rough: float, flat := 0.85, lean := 0.0) -> void:
	var rings := []; var mids := []; var high := 16.0 + a.y
	for q in [[0.0, 0.92], [0.16, 1.0], [0.17, 1.10], [0.38, 1.20], [0.39, 1.34], [1.0, 1.7]]:
		var mid := a + Vector3(-lean * high * q[0], -high * q[0], 0); mids.append(mid)
		rings.append([[-1, -1], [1, -1], [1, 1], [-1, 1]].map(func(e): return mid + Vector3(e[0] * w * q[1] + I.rnd(-0.07, 0.07) * w, I.rnd(-1.0, 0.25) * rough if q[0] == 0.0 else 0.0, e[1] * w * flat * q[1])))
	I.loft(rings, mids, 0, 0.35)

# a great hewn beam from a to b, half as thick as thick, cut from three blocks: how ragged each end is
static func _slab(I: Draw.Ink, a: Vector3, b: Vector3, thick: float, rag_a: float, rag_b: float) -> void:
	var way := (b - a).normalized(); var up := Vector3(-way.y, way.x, 0) * signf(way.x); var rings := []; var mids := []
	for q in [[0.0, 0.92, rag_a], [0.04, 1.0, 0.1], [0.36, 1.0, 0.1], [0.37, 0.93, 0.1], [0.68, 0.95, 0.2], [0.69, 0.86, 0.2], [1.0, 0.8, rag_b]]:
		var m: Vector3 = a.lerp(b, q[0]); mids.append(m)
		rings.append([[-1, -1], [1, -1], [1, 1], [-1, 1]].map(func(e): return m + (up * e[0] + Vector3(0, 0, e[1] * 1.45)) * thick * q[1] * I.rnd(0.94, 1.06) + way * I.rnd(-q[2], q[2])))
	I.loft(rings, mids, 0, 0.35, 1.0, true, -1, true)
