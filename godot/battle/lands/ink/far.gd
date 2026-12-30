# Sections of the far side: what stands on the brink behind the lane, seen from the front. See deal.gd for what a section says of itself,
# kit.gd Site for how it is built. `edge`: [share of its length, how far the rock reaches out, how much of that is ledge].
# The sun stands low to the left of the picture: a face that looks straight at the lane is black. What should be read there is turned
# toward the sun (sun()) or leaned back.
extends RefCounted

const Draw := preload("res://godot/battle/lands/ink/kit.gd")
const Plants := preload("res://godot/battle/lands/ink/plants.gd")

const SECTIONS := {
	"blades": {"len": 9.0, "ends": ["a", "b"], "tags": ["pines", "crags"], "edge": [[0.25, 1.6, 1.2], [0.6, 2.8, 2.2]]},
	"mist_gap": {"len": 7.0, "ends": ["a", "a"], "tags": [], "edge": [[0.3, 1.1, 0.7], [0.36, 0.1, 0.4], [0.7, 0.3, 0.5], [0.8, 1.2, 0.9]]},
	"open_bay": {"len": 10.0, "ends": ["c", "c"], "tags": [], "edge": [[0.2, 5.4, 3.4], [0.27, 1.6, 1.2], [0.5, 0.2, 0.5], [0.72, 1.3, 1.0], [0.78, 4.9, 3.0]]},
	"cart": {"len": 8.5, "ends": ["b", "c"], "tags": [], "edge": [[0.25, 4.0, 3.6], [0.6, 5.0, 4.3], [0.85, 5.4, 3.2]]},
	"watch": {"len": 9.0, "ends": ["a", "b"], "tags": [], "edge": [[0.25, 1.0, 1.0], [0.4, 3.4, 3.0], [0.75, 3.6, 3.2], [0.85, 1.4, 1.0]]},
	"slab": {"len": 7.5, "ends": ["b", "a"], "tags": [], "edge": [[0.3, 3.8, 3.2], [0.62, 3.2, 2.8], [0.68, 0.8, 0.8]]},
	# pines
	"pine_shelf": {"len": 11.0, "ends": ["a", "c"], "tags": ["pines"], "edge": [[0.16, 0.9, 0.8], [0.24, 3.8, 3.4], [0.58, 6.6, 4.5], [0.86, 5.6, 3.6]]},
	"cedar_row": {"len": 11.0, "ends": ["b", "b"], "tags": ["pines"], "edge": [[0.2, 3.4, 2.8], [0.45, 2.0, 1.8], [0.75, 3.8, 3.2]]},
	"fallen_trunk": {"len": 9.5, "ends": ["b", "a"], "tags": ["pines"], "edge": [[0.12, 4.2, 3.6], [0.5, 4.6, 4.0], [0.56, 1.8, 1.6], [0.8, 0.5, 0.6]]},
	"lone_pine": {"len": 9.0, "ends": ["b", "c"], "tags": ["pines", "crags"], "edge": [[0.2, 2.9, 1.8], [0.26, 0.4, 0.5], [0.66, 0.2, 0.4], [0.76, 4.0, 2.6]]},
	# bamboo
	"bamboo_tongue": {"len": 9.5, "ends": ["a", "a"], "tags": ["bamboo"], "edge": [[0.2, 0.8, 0.7], [0.28, 4.6, 4.2], [0.5, 6.9, 4.5], [0.7, 5.8, 4.4], [0.78, 0.7, 0.8]]},
	"bamboo_fence": {"len": 9.0, "ends": ["b", "b"], "tags": ["bamboo"], "edge": [[0.25, 3.4, 2.8], [0.55, 4.0, 3.4], [0.8, 2.0, 1.6]]},
	"bamboo_spout": {"len": 8.0, "ends": ["c", "b"], "tags": ["bamboo", "water"], "edge": [[0.3, 4.8, 4.2], [0.7, 4.4, 4.0], [0.84, 1.8, 1.2]]},
	# ruins
	"doorway": {"len": 11.0, "ends": ["a", "b"], "tags": ["ruins"], "edge": [[0.18, 2.6, 2.4], [0.5, 3.4, 3.2], [0.72, 3.6, 3.0], [0.8, 1.2, 1.0]]},
	"columns": {"len": 12.0, "ends": ["b", "b"], "tags": ["ruins"], "edge": [[0.15, 3.6, 3.2], [0.5, 4.4, 4.0], [0.7, 3.8, 3.6], [0.88, 1.2, 0.8]]},
	"stone_head": {"often": 0.5, "len": 9.5, "ends": ["c", "c"], "tags": ["ruins"], "edge": [[0.3, 6.2, 4.5], [0.65, 5.8, 4.5], [0.84, 2.6, 1.8]]},
	"old_stairs": {"len": 9.0, "ends": ["a", "c"], "tags": ["ruins", "crags"], "edge": [[0.2, 1.4, 1.2], [0.4, 3.0, 2.8], [0.7, 3.4, 3.0]]},
	# water
	"thin_fall": {"len": 9.0, "ends": ["a", "a"], "tags": ["water", "crags"], "edge": [[0.2, 1.4, 1.0], [0.3, 0.1, 0.4], [0.72, 0.0, 0.4], [0.82, 1.8, 1.4]]},
	"pool": {"len": 10.0, "ends": ["b", "c"], "tags": ["water"], "edge": [[0.2, 3.6, 3.2], [0.45, 5.6, 4.5], [0.75, 5.8, 4.5]]},
	"tarn": {"len": 10.0, "ends": ["c", "a"], "tags": ["water", "shrine"], "edge": [[0.1, 4.2, 2.6], [0.18, 1.2, 1.0], [0.5, 0.0, 0.5], [0.82, 0.6, 0.6]]},
	# shrine
	"lanterns": {"len": 9.0, "ends": ["b", "a"], "tags": ["shrine"], "edge": [[0.3, 3.0, 2.8], [0.62, 2.6, 2.4], [0.7, 0.9, 0.8]]},
	"small_roof": {"len": 9.0, "ends": ["a", "b"], "tags": ["shrine"], "edge": [[0.22, 1.0, 0.9], [0.3, 5.2, 4.5], [0.72, 5.8, 4.5], [0.8, 2.2, 1.6]]},
	"cloth_line": {"len": 12.0, "ends": ["b", "b"], "tags": ["shrine"], "edge": [[0.15, 3.2, 2.4], [0.4, 1.4, 1.4], [0.62, 1.8, 1.6], [0.85, 3.6, 2.6]]},
	"cairns": {"len": 7.5, "ends": ["c", "b"], "tags": ["shrine", "bones"], "edge": [[0.3, 5.2, 3.8], [0.6, 3.0, 2.4]]},
	# bones
	"ribs": {"len": 13.0, "ends": ["b", "c"], "tags": ["bones"], "edge": [[0.12, 4.6, 4.2], [0.45, 6.4, 4.5], [0.8, 6.6, 4.5]]},
	"skull": {"often": 0.6, "len": 10.5, "ends": ["a", "c"], "tags": ["bones"], "edge": [[0.2, 2.0, 1.8], [0.4, 5.4, 4.5], [0.75, 6.4, 4.5]]},
	"roped_trees": {"len": 10.0, "ends": ["b", "a"], "tags": ["bones"], "edge": [[0.2, 3.4, 3.0], [0.5, 1.0, 1.0], [0.75, 3.0, 2.8]]},
	# crags
	"needles": {"len": 8.0, "ends": ["a", "a"], "tags": ["crags"], "edge": [[0.35, 0.3, 0.4], [0.6, 1.4, 1.2]]},
	"balanced": {"len": 8.5, "ends": ["b", "b"], "tags": ["crags"], "edge": [[0.3, 3.8, 3.2], [0.6, 4.4, 3.8], [0.74, 1.0, 0.8]]},
	"arch": {"len": 12.0, "ends": ["a", "b"], "tags": ["crags"], "edge": [[0.12, 2.6, 2.4], [0.3, 3.0, 2.6], [0.38, 0.4, 0.5], [0.8, 0.5, 0.5]]},
	"broken_off": {"len": 10.0, "ends": ["c", "b"], "tags": ["crags", "ruins"], "edge": [[0.26, 5.6, 3.6], [0.31, 0.9, 0.7], [0.7, 0.2, 0.4], [0.82, 2.0, 1.2]]},
}

# the shelf The Outpost's lookout stands on: dealt only for that battle, always in the middle (deal.gd)
const LOOKOUT := {"len": 11.0, "ends": ["b", "b"], "edge": [[0.18, 4.0, 2.6], [0.5, 4.7, 3.0], [0.82, 4.0, 2.6]]}

const LUMP := [[0.0, 0.5], [0.3, 1.0], [1.0, 1.12]]

static func build(id: String, s: Draw.Site) -> void:
	match id:
		"lookout": _lookout(s)
		"blades": _blades(s)
		"mist_gap": _mist_gap(s)
		"open_bay": _open_bay(s)
		"cart": _cart(s)
		"watch": _watch(s)
		"slab": _slab(s)
		"pine_shelf": _pine_shelf(s)
		"cedar_row": _cedar_row(s)
		"fallen_trunk": _fallen_trunk(s)
		"lone_pine": _lone_pine(s)
		"bamboo_tongue": _bamboo_tongue(s)
		"bamboo_fence": _bamboo_fence(s)
		"bamboo_spout": _bamboo_spout(s)
		"doorway": _doorway(s)
		"columns": _columns(s)
		"stone_head": _stone_head(s)
		"old_stairs": _old_stairs(s)
		"thin_fall": _thin_fall(s)
		"pool": _pool(s)
		"tarn": _tarn(s)
		"lanterns": _lanterns(s)
		"small_roof": _small_roof(s)
		"cloth_line": _cloth_line(s)
		"cairns": _cairns(s)
		"ribs": _ribs(s)
		"skull": _skull(s)
		"roped_trees": _roped_trees(s)
		"needles": _needles(s)
		"balanced": _balanced(s)
		"arch": _arch(s)
		"broken_off": _broken_off(s)

# ---------- shapes of this side ----------
# which way along the section the sun stands: 1 or -1
static func sun(s: Draw.Site) -> float: return -signf(s.t.basis.x.x)

# the first z that is clear of the path from half a metres before u to half after it. turned: of a thing that stands turned so far
static func clear(s: Draw.Site, u: float, half := 0.0, turned_by := 0.0) -> float:
	var z := 0.0
	for k in 9: var x := (k - 4) / 4.0 * half; z = maxf(z, s.rim(u + x * cos(turned_by) / s.long) + x * sin(turned_by))
	return z + 0.32

# how a rock of six sides stands so that one of them looks between the lane and the sun
static func facing(s: Draw.Site) -> float: return -sun(s) * 0.26 + s.rnd(-0.15, 0.15)

# rock standing in the gorge: its top d metres beyond the brink, at height y
static func crag(s: Draw.Site, u: float, d: float, y: float, rad: float, levels := Draw.BLOCK, o := {}) -> Vector3:
	var p := s.off(u, d + rad * 0.8, y, rad)
	s.K.shard(p, rad, 10.0 + y, levels, {"n": 6, "tilt": Vector2(s.rnd(-0.2, 0.2), s.rnd(-0.25, 0.0)), "sq": Vector2(1.1, 0.9), "rot": facing(s)}.merged(o, true))
	return p

# the place nearest to p on the ledge where something rad wide neither hangs over the brink nor lies on the path
static func onto(s: Draw.Site, p: Vector3, rad: float) -> Vector3:
	var u := p.x / s.long; return Vector3(p.x, p.y, maxf(minf(p.z, minf(s.brink(u - rad / s.long), s.brink(u + rad / s.long)) - rad * 0.8), clear(s, u, rad) + rad))

# a plant on the ledge, its foot well on the rock
static func grow(s: Draw.Site, kind: String, p: Vector3, size: float) -> void: s.plant(kind, onto(s, p, 0.45), size)

# a stone lying on the ledge, h high; none where there is no room for it
static func stone(s: Draw.Site, p: Vector3, rad: float, h: float, n := 6) -> void:
	p = onto(s, p, rad)
	if p.z > s.brink(p.x / s.long) - rad * 0.12: return
	s.K.shard(p + Vector3(0, h, 0), rad, h + 0.15, LUMP, {"n": n, "tilt": Vector2(s.rnd(-0.25, 0.25), s.rnd(-0.35, 0.0)), "sq": Vector2(1.15, 0.85)})

# turned on a wheel: [height, radius] from the top down, round c
static func turned(K: Draw.Ink, c: Vector3, prof: Array, n := 6, pal := 0, line := 0.3, hull := 1.0, worn := 0.0) -> void:
	var rings := []; var mids := []
	for q in prof:
		var ring := []
		for i in n:
			var a := (i + 0.5) / n * TAU
			ring.append(c + Vector3(cos(a) * q[1], q[0] + K.rnd(-worn, worn), sin(a) * q[1]) + Vector3(K.rnd(-worn, worn), 0, K.rnd(-worn, worn)))
		rings.append(ring); mids.append(c + Vector3(0, q[0], 0))
	K.loft(rings, mids, pal, line, hull)

# a limb of rock, bark or bone along pts, as thick as ws, its sides hewn unevenly
static func limb(K: Draw.Ink, pts: Array, ws: Array, pal: int, sides := 6, jag := 0.15, line := 0.4, hull := 1.0) -> void:
	var rings := []; var m := pts.size()
	for k in m:
		var t: Vector3 = (pts[mini(k + 1, m - 1)] - pts[maxi(k - 1, 0)]).normalized()
		var sx := t.cross(Vector3(0.13, 0.2, 1)).normalized(); var sy := t.cross(sx); var ring := []
		for i in sides:
			var a := (i + 0.5) / sides * TAU
			ring.append(pts[k] + (sx * cos(a) + sy * sin(a)) * ws[k] * K.rnd(1.0 - jag, 1.0 + jag))
		rings.append(ring)
	var ds := []
	for k in m: ds.append(range(sides).map(func(i): return (rings[k][i] - pts[k]).normalized() if ws[k] > 0.02 else (pts[k] - pts[maxi(k - 1, 0)]).normalized()))
	for e in [[0, 1], [m - 1, m - 2]]:
		if ws[e[0]] > 0.02: K.cap(rings[e[0]], pts[e[0]], pts[e[0]] - pts[e[1]], pal, ds[e[0]], line, hull)
	for k in m - 1:
		for i in sides:
			var j := (i + 1) % sides
			K.quad([rings[k][i], rings[k][j], rings[k + 1][j], rings[k + 1][i]], (rings[k][i] + rings[k][j]) / 2.0 - pts[k] + (rings[k + 1][i] + rings[k + 1][j]) / 2.0 - pts[k + 1], pal, [ds[k][i], ds[k][j], ds[k + 1][j], ds[k + 1][i]], line, hull)

# a flat patch lying on something: eye holes, dark doors
static func patch(K: Draw.Ink, c: Vector3, nn: Vector3, rx: float, ry: float, pal := 8, n := 7) -> void:
	nn = nn.normalized(); var sx := nn.cross(Vector3.UP).normalized(); var sy := sx.cross(nn); var rim := []
	for i in n: var a := (i + 0.3) / n * TAU; rim.append(c + sx * cos(a) * rx + sy * sin(a) * ry)
	K.cap(rim, c, nn, pal, rim.map(func(q): return (q - c).normalized()), 0.0, 0.0)

# a bowl of rock with dark water in it: its water at c, rx by rz, the rock under it depth deep
static func bowl(s: Draw.Site, c: Vector3, rx: float, rz: float, depth: float, lip := 0.16) -> void:
	var K := s.K; var n := 11; var rows := [[], [], [], []]; var ds := []
	for i in n:
		var a := (i + s.rnd(-0.2, 0.2)) / n * TAU; var u := Vector3(cos(a) * rx, 0, sin(a) * rz) * s.rnd(0.9, 1.1); var w := s.rnd(1.12, 1.3)
		rows[0].append(c + u); rows[1].append(c + u * w + Vector3(0, lip * s.rnd(0.6, 1.6), 0)); rows[2].append(c + u * w * 1.08 + Vector3(0, -minf(depth, 1.6) * s.rnd(0.8, 1.0), 0)); rows[3].append(c + u * w * 1.3 + Vector3(0, -depth, 0))
		ds.append(u.normalized())
	K.cap(rows[0], c, Vector3.UP, 2, ds, 0.0, 0.0)
	for k in 3:
		for i in n:
			var j := (i + 1) % n
			K.quad([rows[k][i], rows[k][j], rows[k + 1][j], rows[k + 1][i]], Vector3.UP - ds[i] * 0.3 if k == 0 else ds[i] + ds[j], 0, [ds[i], ds[j], ds[j], ds[i]], 0.35, 0.0 if k == 0 else 1.0)

# a pale ripple on water: part of a ring round c, from the angle a0 to a1
static func ripple(K: Draw.Ink, c: Vector3, rx: float, rz: float, a0: float, a1: float, w := 0.07) -> void:
	for i in 5:
		var p := []
		for q in [[i, 0], [i + 1, 0], [i + 1, 1], [i, 1]]:
			var a := lerpf(a0, a1, q[0] / 5.0); var th: float = w * sin(q[0] / 5.0 * PI) * q[1]; p.append(c + Vector3(cos(a) * (rx + th), 0.03, sin(a) * (rz + th)))
		K.quad(p, Vector3.UP, 12, [Vector3.UP, Vector3.UP, Vector3.UP, Vector3.UP], 0.0, 0.0)

# a stone lantern, plain and squat; its foot at p
static func lantern(s: Draw.Site, p: Vector3, size := 1.0, turn := 0.0, lean := Vector3.ZERO, whole := true) -> void:
	var K := s.K; K.push(p, turn, size, lean)
	turned(K, Vector3.ZERO, [[0.34, 0.46], [0.24, 0.62], [-0.1, 0.66]], 6, 0, 0.3, 0.9, 0.02)
	turned(K, Vector3.ZERO, [[1.45, 0.22], [0.85, 0.19], [0.3, 0.27]], 6, 0, 0.3, 0.9, 0.02)
	if whole:
		turned(K, Vector3.ZERO, [[1.72, 0.52], [1.6, 0.56], [1.42, 0.26]], 6, 0, 0.3, 0.9, 0.02)
		turned(K, Vector3.ZERO, [[2.22, 0.33], [1.7, 0.37]], 6, 5, 0.0, 0.7)
		for i in 6: var a := (i + 0.5) / 6.0 * TAU; K.beam(Vector3(cos(a) * 0.37, 1.7, sin(a) * 0.37), Vector3(cos(a) * 0.36, 2.24, sin(a) * 0.36), 0.06, 0.06, 0, 3, 0.0, 0.5)
		turned(K, Vector3.ZERO, [[2.92, 0.05], [2.72, 0.16], [2.62, 0.18], [2.36, 0.62], [2.18, 0.86], [2.12, 0.80]], 6, 0, 0.3, 1.0, 0.02)
	K.pop()

# rough stones piled up, k of them: how high it came out
static func cairn(s: Draw.Site, p: Vector3, k: int, rad: float) -> float:
	var y := 0.0; var a := p
	for i in k:
		var q := rad * (1.0 - 0.66 * i / k) * s.rnd(0.82, 1.12); var h := q * s.rnd(0.62, 0.95)
		y += h; a += Vector3(s.rnd(-0.16, 0.16), 0, s.rnd(-0.08, 0.08)) * rad
		s.K.shard(a + Vector3(0, y, 0), q, h * 1.1, [[0.0, 0.62], [0.3, 0.98], [1.0, 0.86]], {"n": 5, "line": 0.25, "sq": Vector2(1.2, 0.85), "tilt": Vector2(s.rnd(-0.2, 0.2), s.rnd(-0.2, 0.0))})
	return y

# a dead tree, h high, leaning by lean at its top: where its branches end
static func dead(s: Draw.Site, p: Vector3, h: float, lean: float, w := 0.3) -> Array:
	var K := s.K; var pts := []; var ws := []; var tips := []
	for i in 5: var u := i / 4.0; pts.append(p + Vector3(lean * u * u + (s.rnd(-0.2, 0.2) if i in [1, 2, 3] else 0.0), h * u - 0.2, s.rnd(-0.1, 0.1))); ws.append(w * [1.35, 0.95, 0.75, 0.5, 0.12][i])
	limb(K, pts, ws, 8, 5, 0.12, 0.0, 0.9)
	for q in [[2, 1.0, 0.42], [3, -1.0, 0.34], [3, 0.8, 0.22]]:
		var a: Vector3 = pts[q[0]]; var ln: float = h * q[2] * s.rnd(0.85, 1.15); var sd: float = q[1] * (1.0 if lean >= 0.0 else -1.0)
		var m := a + Vector3(sd * ln * 0.6, ln * 0.25, s.rnd(-0.4, 0.1)); var tip := m + Vector3(sd * ln * 0.35, ln * s.rnd(0.3, 0.7), s.rnd(-0.3, 0.2))
		K.tube([a, m, tip], [w * 0.42, w * 0.28, w * 0.06], 8, 4, 0.0, 0.8)
		K.tube([m, m + Vector3(sd * ln * 0.25, -ln * 0.12, -0.3)], [w * 0.2, w * 0.05], 8, 3, 0.0, 0.7)
		tips.append(m)
	return tips

# ---------- no theme ----------
# nothing but the brink and the mist, a few heads of rock deep below
static func _mist_gap(s: Draw.Site) -> void:
	for k in 3: crag(s, 0.18 + 0.3 * k + s.rnd(-0.08, 0.08), s.rnd(1.4, 3.0), -s.rnd(1.6, 3.4), s.rnd(0.7, 1.3))

# bare rock, so that the lookout's shape is clear: only stones, at both ends of it, and low rock beyond the brink
static func _lookout(s: Draw.Site) -> void:
	for u in [0.10, 0.90]: stone(s, s.verge(u, 0.6), s.rnd(0.5, 0.8), s.rnd(0.35, 0.6))
	for k in 2: crag(s, 0.2 + 0.6 * k, s.rnd(1.4, 2.4), -s.rnd(2.4, 3.6), s.rnd(0.8, 1.3))

# a bay bitten deep into the rock, a slim spire in it
static func _open_bay(s: Draw.Site) -> void:
	crag(s, 0.5 + s.rnd(-0.06, 0.06), 3.4, -2.6, 1.5, Draw.SPIRE, {"n": 7})
	crag(s, 0.62, 2.0, -3.6, 0.9, Draw.SPIRE)
	stone(s, s.verge(0.14, 0.7), 0.9, 0.7); stone(s, s.verge(0.07, 0.5), 0.5, 0.35)
	stone(s, s.verge(0.88, 0.75), 0.75, 0.5)
	if s.chance(0.6): s.plant("bush", s.verge(0.93, 0.6), s.rnd(0.9, 1.3))

# a two-wheeled cart left behind, one wheel off, its load still on it
static func _cart(s: Draw.Site) -> void:
	var K := s.K; var l := sun(s); var z := clear(s, 0.5, 2.9, -l * 0.35) + 1.5; var u := 0.5 * s.long
	K.push(Vector3(u, 0.0, z), -l * 0.35, 1.15, Vector3(0.0, 0, l * 0.16))
	for k in 5: K.beam(Vector3(-1.5, 1.0, -0.72 + k * 0.36), Vector3(1.55, 1.0, -0.72 + k * 0.36), 0.2, 0.2, 3, 4, 0.3, 0.7)
	for zz in [-0.95, 0.95]:
		K.beam(Vector3(-1.6, 1.02, zz), Vector3(3.1 * 1.0, 0.85, zz * 0.7), 0.11, 0.08, 3, 4, 0.0, 0.8)
		K.beam(Vector3(-1.55, 1.62, zz), Vector3(1.5, 1.62, zz), 0.08, 0.08, 3, 4, 0.0, 0.7)
		for x in [-1.5, 0.0, 1.45]: K.beam(Vector3(x, 0.95, zz), Vector3(x, 1.78, zz), 0.08, 0.07, 3, 4, 0.0, 0.7)
	wheel(K, Vector3(-0.1, 0.8, -1.25), 0.95)
	K.beam(Vector3(-0.1, 0.8, -1.45), Vector3(-0.1, 0.8, 1.3), 0.09, 0.09, 8, 4, 0.0, 0.7)
	for q in [[-0.8, 0.15, 0.72, 5], [0.45, 0.25, 0.8, 4], [-0.15, -0.35, 0.6, 13]]:
		K.shard(Vector3(q[0], 1.15 + q[2] * 1.15, q[1]), q[2], q[2] * 1.2, [[0.0, 0.5], [0.3, 0.95], [0.75, 1.05], [1.0, 0.9]], {"n": 7, "pal": q[3], "line": 0.0, "jag": 0.08})
	K.pop()
	K.push(Vector3(u - l * 2.6, 0.06, z - 1.1), 0.4, 1.15, Vector3(PI / 2 - 0.12, 0, 0)); wheel(K, Vector3.ZERO, 0.95); K.pop()
	stone(s, s.verge(0.86, 0.7), 0.8, 0.9); stone(s, s.verge(0.08, 0.6), 0.5, 0.4)

# a wheel in the x-y plane round c
static func wheel(K: Draw.Ink, c: Vector3, rad: float) -> void:
	var pts := []; var ws := []
	for k in 11: var a := k / 10.0 * TAU; pts.append(c + Vector3(cos(a), sin(a), 0) * rad); ws.append(0.1)
	K.tube(pts, ws, 3, 4, 0.0, 0.8)
	for k in 3: var a := k / 3.0 * PI + 0.3; var d := Vector3(cos(a), sin(a), 0) * rad; K.beam(c - d, c + d, 0.055, 0.055, 3, 3, 0.0, 0.6)
	K.beam(c - Vector3(0, 0, 0.16), c + Vector3(0, 0, 0.16), 0.17, 0.17, 8, 6, 0.0, 0.7)

# a look-out on stilts, half over the gorge, a ladder up to it
static func _watch(s: Draw.Site) -> void:
	var K := s.K; var l := sun(s); var z := s.brink(0.56, 1.6) + 0.2; var h := s.rnd(3.0, 3.8); var u := 0.56 * s.long
	K.shard(Vector3(u, -0.3, z + 0.6), 2.3, 10.0, Draw.BLOCK, {"n": 7, "jag": 0.08})
	K.push(Vector3(u, 0, z), -l * 0.3)
	for x in [-1.3, 1.3]:
		for zz in [-1.1, 1.3]: K.beam(Vector3(x * 1.2, -0.5, zz * 1.15), Vector3(x, h + (1.9 if zz > 0.0 else 1.5), zz), 0.14, 0.11, 3, 5, 0.0, 0.9)
		K.beam(Vector3(x * 1.17, 0.5, -1.2), Vector3(x, h - 0.2, 1.3), 0.08, 0.08, 3, 4, 0.0, 0.7)
	K.beam(Vector3(-1.5, 0.6, -1.25), Vector3(1.35, h - 0.2, -1.15), 0.08, 0.08, 3, 4, 0.0, 0.7)
	for k in 6: K.beam(Vector3(-1.75 + s.rnd(-0.15, 0.1), h, -1.25 + k * 0.52), Vector3(1.75 + s.rnd(-0.1, 0.15), h, -1.25 + k * 0.52), 0.27, 0.27, 3, 4, 0.3, 0.8)
	for zz in [-1.1, 1.3]: K.beam(Vector3(-1.4, h + 1.0, zz), Vector3(1.4, h + 0.95, zz), 0.07, 0.07, 3, 4, 0.0, 0.7)
	roof(K, Vector3(0, h + 1.75, 0.1), 1.9, 1.75, 0.95, 11)
	for x in [-0.32, 0.32]: K.beam(Vector3(x - l * 0.5, -0.05, -2.3), Vector3(x - l * 0.5, h + 0.5, -1.35), 0.07, 0.06, 3, 4, 0.0, 0.7)
	for k in 7: var a := (k + 0.7) / 7.6; K.beam(Vector3(-0.36 - l * 0.5, h * a, lerpf(-2.3, -1.42, a)), Vector3(0.36 - l * 0.5, h * a, lerpf(-2.3, -1.42, a)), 0.05, 0.05, 3, 3, 0.0, 0.6)
	K.pop()
	stone(s, s.verge(0.8, 0.5), 0.6, 0.5)
	if s.chance(0.6): s.plant("bush", s.verge(0.3, 0.6), 1.0)

# a hipped roof with sagging slopes, ribs down them and corners that lift: its eaves w by d (half), h high, their middle at c
static func roof(K: Draw.Ink, c: Vector3, w: float, d: float, h: float, pal: int, lift := 0.16) -> void:
	var rings := []; var mids := []
	for q in [[1.0, 0.42, 0.05, 0.0], [0.42, 0.66, 0.5, 0.0], [0.0, 1.0, 1.0, lift], [-0.13, 0.96, 0.95, lift]]:
		var ring := []
		for e in [[-1, -1], [0, -1], [1, -1], [1, 0], [1, 1], [0, 1], [-1, 1], [-1, 0]]:
			ring.append(c + Vector3(e[0] * w * q[1], h * q[0] + (q[3] if e[0] * e[1] != 0 else 0.0), e[1] * d * q[2]))
		rings.append(ring); mids.append(c + Vector3(0, h * q[0], 0))
	K.loft(rings, mids, pal, 0.0, 1.0)
	for k in 5:
		var x := (k - 2) / 2.0 * 0.9; var up := lift * absf(x)
		for e in [[1.0, 0.42, 0.05, 0.42, 0.66, 0.5, 0.0], [0.42, 0.66, 0.5, 0.0, 1.0, 1.02, up]]:
			K.beam(c + Vector3(x * w * e[1], h * e[0], -d * e[2]), c + Vector3(x * w * e[4], h * e[3] + e[6], -d * e[5]), 0.05, 0.05, pal, 3, 0.0, 0.45)
	K.beam(c + Vector3(-w * 0.5, h * 1.04, 0), c + Vector3(w * 0.5, h * 1.04, 0), 0.11, 0.11, 8, 4, 0.0, 0.8)

# a tall stone that once stood upright leans on a stump of rock, its tip lies broken off beside it
static func _slab(s: Draw.Site) -> void:
	var K := s.K; var l := sun(s); var z := clear(s, 0.4, 2.0) + 1.4; var u := (0.42 + 0.1 * l) * s.long; var h := s.rnd(4.6, 5.4)
	K.shard(Vector3(u - l * 2.6, 2.0, z + 0.7), 1.35, 6.0, Draw.BLOCK, {"n": 6, "jag": 0.1})
	K.push(Vector3(u, -0.3, z), -l * 0.25, 1.0, Vector3(0.12, 0, l * s.rnd(0.58, 0.7)))
	K.shard(Vector3(0, h, 0), 1.0, h + 0.4, [[0.0, 0.72], [0.03, 0.84], [1.0, 1.15]], {"n": 5, "sq": Vector2(1.05, 0.5), "jag": 0.05, "tilt": Vector2(0.5 * l, -0.2), "rot": 0.0, "line": 0.35})
	K.pop()
	K.push(onto(s, Vector3(u + l * 2.1, 0, z - 0.5), 1.0), l * 0.7); K.shard(Vector3(0, 0.62, 0), 0.95, 0.75, [[0.0, 0.7], [0.12, 0.85], [1.0, 1.0]], {"n": 5, "sq": Vector2(1.3, 0.7), "tilt": Vector2(-0.3, -0.12)}); K.pop()
	stone(s, Vector3(u + l * 0.7, 0, z - 1.2), 0.34, 0.25, 5)
	if s.chance(0.6): grow(s, "bush", Vector3(u - l * 3.6, 0, z - 0.2), s.rnd(0.8, 1.0))
	crag(s, 0.86, 1.2, -1.8, 1.0)

# ---------- pines ----------
# tall wedges in a clump, a pine behind them
static func _blades(s: Draw.Site) -> void:
	var big := s.rnd(0.95, 1.3)
	for k in 5:
		var u := 0.5 + (k - 2) * s.rnd(1.1, 1.7) * big / s.long; var rad := s.rnd(0.7, 1.25) * big * (1.4 - 0.26 * absf(k - 2))
		var h := maxf((s.rnd(1.6, 3.2) + (2.0 if k == 2 else 0.0) - absf(k - 2) * 0.7) * big, 0.5)
		s.K.shard(s.off(u, rad * 0.9 + s.rnd(0.0, 0.8), h, rad), rad, h + 8.0, Draw.BLADE, {"n": 5 + int(s.rnd(0, 2)), "tilt": Vector2(s.rnd(0.2, 0.6), s.rnd(-0.3, 0.0)), "lean": Vector3(0.16, 0, -0.02), "sq": Vector2(1.0, 0.8)})
	crag(s, 0.84, 0.6, -0.5, 1.3)
	s.plant(s.pick(Plants.PINES), s.off(0.84, 1.6, -0.6, 1.3), s.rnd(1.1, 1.5))
	if s.chance(0.6): s.plant("bush", s.verge(0.2, 0.6), s.rnd(0.9, 1.2))

# a wide shelf reaching far out, old pines standing on it
static func _pine_shelf(s: Draw.Site) -> void:
	var l := sun(s); var p := onto(s, Vector3(0.6 * s.long, 0, s.brink(0.6) - 1.6), 1.5); p.z = maxf(p.z, clear(s, 0.6, 2.4) + 1.8)
	s.K.shard(p + Vector3(0, 0.55, 0.2), 1.7, 6.0, Draw.BLOCK, {"n": 7, "tilt": Vector2(0.1 * l, -0.15), "sq": Vector2(1.25, 0.8)})
	s.plant("pine2", p + Vector3(0.2, 0.4, 0.2), s.rnd(1.5, 1.8)); grow(s, s.pick(Plants.PINES), s.verge(0.84, 0.6), s.rnd(1.0, 1.3))
	grow(s, s.pick(["pine1", "pine3"]), s.verge(0.36, 0.72), s.rnd(0.8, 1.0))
	grow(s, "bush", p + Vector3(l * 2.1, 0, -0.9), s.rnd(1.0, 1.3))
	stone(s, p + Vector3(-l * 2.2, 0, -1.2), 0.7, 0.55); stone(s, p + Vector3(-l * 3.0, 0, -0.7), 0.4, 0.3)

# cedars in a row, a low wall of loose stones before them
static func _cedar_row(s: Draw.Site) -> void:
	var skip := int(s.rnd(1, 4))
	for k in 5:
		var u := 0.1 + k * 0.2 + s.rnd(-0.02, 0.02)
		if k == skip: crag(s, u, 0.8, -1.2, 1.0); continue
		if k % 2: s.plant("cedar", s.verge(u, 0.78), s.rnd(0.85, 1.05)); continue
		var p := crag(s, u, 0.1, 0.3, 1.0); s.plant("cedar", p + Vector3(0, -0.15, 0), s.rnd(0.95, 1.25))
	var x := 0.06 * s.long
	while x < 0.94 * s.long:
		var w := s.rnd(0.9, 1.6); var u := (x + w / 2) / s.long; var zz := clear(s, u, 2.2) + 0.25
		if absf(u - 0.1 - skip * 0.2) > 0.07:
			Draw.box(s.K, Vector3(x + w / 2, -0.1, zz), Vector3(w * 1.0, s.rnd(0.42, 0.6), 0.5), 0, 0.06, 0.3)
			if s.chance(0.5): Draw.box(s.K, Vector3(x + w * 0.6, 0.42, zz + 0.02), Vector3(w * 0.6, 0.3, 0.42), 0, 0.06, 0.3)
		x += w

# a great trunk down on the ledge, its crown end out over the gorge, its roots in the air
static func _fallen_trunk(s: Draw.Site) -> void:
	var K := s.K; var l := sun(s); var z := clear(s, 0.2, 1.4) + 1.5; var a := Vector3(0.2 * s.long, 1.05, z); var b := Vector3(0.92 * s.long, 1.9, s.brink(0.92) + 2.2)
	for k in 6: var q := 0.4 + k * 0.12; b.z = maxf(b.z, a.z + (clear(s, lerpf(0.2, 0.92, q), 0.5) + 0.85 - a.z) / q)      # clear of the path all along
	var pts := [a]; var ws := [1.0]
	for k in 4: var u := (k + 1) / 4.0; pts.append(a.lerp(b, u) + Vector3(0, -0.35 * sin(u * PI), s.rnd(-0.12, 0.12))); ws.append([0.74, 0.62, 0.54, 0.40][k])
	limb(K, pts, ws, 3, 7, 0.08, 0.4, 1.1)
	patch(K, b + (b - pts[3]).normalized() * 0.03, b - pts[3], 0.2, 0.2, 8, 7)
	for k in 8:      # the roots, spread like a hand
		var g := k / 8.0 * TAU + s.rnd(-0.2, 0.2); var d := Vector3(0, sin(g), cos(g)); var ln := s.rnd(1.0, 1.7) * (0.35 if d.y < -0.3 or d.z < -0.5 else 1.0); var bend := s.rnd(-0.5, 0.5)
		K.tube([a + Vector3(0.35, 0, 0) + d * 0.5, a + Vector3(-0.2, 0, 0) + d * (0.7 + ln * 0.45), a + Vector3(-0.35 + s.rnd(-0.5, 0.4), 0, 0) + d.rotated(Vector3.RIGHT, bend) * (0.7 + ln)], [0.36, 0.2, 0.04], 3, 4, 0.0, 0.9)
	for q in [[1, 1.0, 0.5], [2, 0.5, -0.5], [3, 1.3, 0.3]]:      # stumps of its branches
		var p: Vector3 = pts[q[0]]; var tip := p + Vector3(0.6, 0.35 + q[1], q[2])
		K.tube([p, p.lerp(tip, 0.55) + Vector3(0.05, 0.12, 0), tip], [0.24, 0.16, 0.1], 3, 4, 0.0, 0.8)
	s.plant("bush", pts[2] + Vector3(-0.5, 0.45, 0.1), s.rnd(0.55, 0.7))
	if s.chance(0.7): grow(s, "pine3", s.verge(0.06, 0.6), s.rnd(0.75, 0.95))
	stone(s, Vector3(a.x + 1.6, 0, z - 1.1), 0.55, 0.4); stone(s, Vector3(a.x - 0.6 + 0.2 * l, 0, z - 1.0), 0.4, 0.3, 5)

# a bay with one free spire in it, a pine leaning far out from its top
static func _lone_pine(s: Draw.Site) -> void:
	var l := sun(s); var y := s.rnd(-0.6, 0.9); var p := crag(s, 0.47, 1.9, y, 1.7, Draw.SPIRE, {"n": 7})
	s.plant("pine4", p + Vector3(-l * 0.2, -0.2, 0.0), s.rnd(1.35, 1.6), 0.4)
	crag(s, 0.62, 1.4, y - 2.2, 0.9, Draw.SPIRE); crag(s, 0.33, 2.6, y - 3.0, 1.0, Draw.SPIRE)
	stone(s, s.verge(0.84, 0.6), 0.6, 0.5); s.plant("bush", s.verge(0.93, 0.8), s.rnd(0.9, 1.2))
	if s.chance(0.5): s.plant("pine3", s.verge(0.1, 0.85), s.rnd(0.7, 0.9))

# ---------- bamboo ----------
# a tongue of rock, a grove of bamboo at its end
static func _bamboo_tongue(s: Draw.Site) -> void:
	for q in [[0.36, 0.72, 0.95], [0.46, 0.9, 1.15], [0.6, 0.88, 1.25], [0.67, 0.62, 0.9]]: s.plant("bamboo", s.verge(q[0] + s.rnd(-0.02, 0.02), q[1]), q[2] * s.rnd(0.9, 1.1), s.rnd(0, TAU))
	stone(s, s.verge(0.4, 0.42), 0.75, 0.6); stone(s, s.verge(0.47, 0.35), 0.4, 0.28, 5)
	if s.chance(0.5): s.plant("bush", s.verge(0.58, 0.45), s.rnd(0.7, 0.9))
	crag(s, 0.16, 1.4, -1.6, 0.9); crag(s, 0.88, 1.2, -2.2, 1.1)

# bamboo behind a fence of lashed canes that has half fallen
static func _bamboo_fence(s: Draw.Site) -> void:
	var K := s.K; var n := 7; var gap := s.pick([3, 4]) as int; var posts := []
	for k in n: var u := 0.07 + 0.86 * k / (n - 1); posts.append(Vector3(u * s.long, 0, clear(s, u, 0.10 * s.long) + 0.2))
	for k in n:
		var p: Vector3 = posts[k]; var tip := p + Vector3(s.rnd(-0.12, 0.12), s.rnd(1.5, 1.8), s.rnd(-0.08, 0.08))
		if k == gap: tip = p + Vector3(0.7, 0.9, -0.1)
		K.beam(p - Vector3(0, 0.2, 0), tip, 0.11, 0.09, 3, 5, 0.0, 0.9)
		if k < n - 1 and k != gap:
			var q: Vector3 = posts[k + 1]; var drop := 0.55 if k + 1 == gap else 0.0
			for h in [0.55, 1.15]: K.beam(p + Vector3(-0.2, h, -0.08), q + Vector3(0.2, maxf(h - drop, 0.15), -0.08), 0.065, 0.055, 14, 4, 0.0, 0.8)
			for i in 4: var g := p.lerp(q, (i + 0.5) / 4.0); K.beam(g + Vector3(0, 0.1, 0), g + Vector3(s.rnd(-0.1, 0.1), s.rnd(1.2, 1.7) - drop, 0), 0.05, 0.04, 14, 3, 0.0, 0.7)
	for q in [[0.14, 0.9, 1.0], [0.3, 1.0, 1.25], [0.7, 0.92, 1.1], [0.84, 1.0, 0.85]]: s.plant("bamboo", s.verge(q[0] + s.rnd(-0.03, 0.03), q[1] - 0.05), q[2] * s.rnd(0.9, 1.1), s.rnd(0, TAU))

# spring water led through a cane into a stone bowl
static func _bamboo_spout(s: Draw.Site) -> void:
	var K := s.K; var l := sun(s); var z := clear(s, 0.5, 2.0) + 1.3; var c := Vector3(0.5 * s.long, 0.62, z)
	bowl(s, c, 1.0, 0.85, 0.75, 0.14)
	var top := c + Vector3(-l * 0.1, 1.25, 0.1); var back := c + Vector3(-l * 0.29 * s.long, 1.95, 0.7)
	back.z = maxf(back.z, clear(s, back.x / s.long, 1.5) + 0.8)
	K.beam(back, top, 0.17, 0.15, 5, 6, 0.0, 1.0)
	for q in [0.12, 0.75]:
		var p := back.lerp(top, q)
		for d in [-0.35, 0.35]: K.beam(Vector3(p.x + d, -0.1, p.z + d * 0.4), Vector3(p.x - d * 0.35, p.y + 0.35, p.z - d * 0.2), 0.08, 0.06, 3, 4, 0.0, 0.8)
	Draw.falls(K, top + Vector3(-0.09, -0.02, 0), top + Vector3(0.09, -0.02, 0), 1.2, Vector3(l * 0.3, 0, -0.12), 2)
	K.shard(back + Vector3(-l * 0.7, -0.35, 0.7), 1.05, 7.0, Draw.BLOCK, {"n": 6, "rot": facing(s)}); K.shard(back + Vector3(-l * 1.4, -1.4, 0.9), 0.8, 6.0, Draw.BLOCK, {"n": 6, "rot": facing(s)})
	ripple(K, c + Vector3(l * 0.1, 0, 0), 0.45, 0.35, 2.4, 6.6, 0.09)
	for k in 5: stone(s, c + Vector3(cos(k * 1.1 + 2.6) * 1.75, -0.62, sin(k * 1.1 + 2.6) * 1.5), s.rnd(0.25, 0.42), s.rnd(0.2, 0.35), 5)
	for q in [[0.5 + l * 0.34, 0.8, 1.05], [0.5 + l * 0.2, 1.0, 1.25], [0.5 - l * 0.40, 0.8, 0.85]]: s.plant("bamboo", s.verge(q[0], q[1]), q[2] * s.rnd(0.9, 1.1), s.rnd(0, TAU))

# ---------- ruins ----------
# what is left of a wall, its doorway open on the mist
static func _doorway(s: Draw.Site) -> void:
	var K := s.K; var l := sun(s); var k0 := minf(1.0, s.long / 11.0); var z := clear(s, 0.48, 3.7 * k0, -l * 0.36) + 1.0; var u := 0.48 * s.long
	K.push(Vector3(u, 0, z), -l * 0.36)
	for q in [[-1, [2.4, 2.4, 1.7, 1.7, 1.0]], [1, [2.9, 2.2, 0.9]]]:      # the wall at both sides, in courses, each shorter than the one below
		var y := -0.15; var k := 0
		for ln in q[1]:
			var h := 0.68; var x := 0.78; var full: float = 0.78 + ln * k0 * s.rnd(0.9, 1.1)
			while x < full - 0.3:
				var w := minf(s.rnd(0.85, 1.35), full - x)
				Draw.box(K, Vector3(q[0] * (x + w / 2), y, s.rnd(-0.05, 0.05)), Vector3(w * 0.97, h, 0.85), 0, 0.05, 0.4)
				x += w
			y += h; k += 1
	Draw.box(K, Vector3(-0.35, 3.25, 0), Vector3(3.3, 0.6, 1.0), 0, 0.06, 0.4)      # the lintel, its other pier made up of two stones
	Draw.box(K, Vector3(1.1, 1.85, 0), Vector3(0.8, 1.42, 0.85), 0, 0.05, 0.4)
	Draw.box(K, Vector3(-0.7, 3.85, 0.02), Vector3(1.5, 0.42, 0.8), 0, 0.08, 0.4)
	for k in 2: Draw.box(K, Vector3(0.1 * k, -0.1, -0.66 - k * 0.42), Vector3(1.9 + 0.3 * k, 0.32 - 0.19 * k, 0.5), 0, 0.04, 0.3)
	K.pop()
	for q in [[2.9, -1.0, 0.5], [3.6, -0.5, 0.38], [-3.0, -0.9, 0.42]]: K.push(onto(s, Vector3(u + q[0] * l, 0, z + q[1]), q[2] * 1.3), s.rnd(0, 3)); Draw.box(K, Vector3(0, -0.1, 0), Vector3(q[2] * 2, q[2] * 1.3, q[2] * 1.5), 0, 0.08, 0.4); K.pop()
	if s.chance(0.7): grow(s, "bush", Vector3(u - l * 3.0, 0, z + 1.2), s.rnd(0.9, 1.2))
	crag(s, 0.9, 1.0, -1.4, 1.1)

# old columns: one whole, one broken off, one down in pieces
static func _columns(s: Draw.Site) -> void:
	var K := s.K; var l := sun(s); var z := clear(s, 0.4, 4.0) + 1.0
	for q in [[0.18, 5.2, true], [0.42, 2.3, false]]:
		var p := Vector3(q[0] * s.long, 0, z + 0.7); var h: float = q[1] * s.rnd(0.92, 1.1)
		K.push(p, s.rnd(0, 1), 1.0, Vector3(s.rnd(-0.03, 0.05), 0, s.rnd(-0.05, 0.05)))
		Draw.box(K, Vector3(0, -0.2, 0), Vector3(1.7, 0.5, 1.7), 0, 0.04, 0.4)
		turned(K, Vector3(0, 0.3, 0), [[h, 0.52], [h * 0.68, 0.56], [h * 0.34, 0.6], [0.2, 0.64], [0.0, 0.8]], 8, 0, 0.35, 1.0, 0.03 if q[2] else 0.0)
		if q[2]: turned(K, Vector3(0, h + 0.3, 0), [[0.55, 0.62], [0.45, 0.85], [0.0, 0.55]], 8, 0, 0.3); Draw.box(K, Vector3(0, h + 0.82, 0), Vector3(1.75, 0.35, 1.6), 0, 0.06, 0.4)
		else: turned(K, Vector3(0.08, h + 0.28, 0), [[0.34, 0.26], [0.0, 0.5]], 7, 0, 0.4, 1.0, 0.1)
		K.pop()
	var x := 0.52 * s.long + 0.6
	for k in 3:      # the drums of the fallen one
		var ln := s.rnd(1.0, 1.3); var turn := (-0.2 + 0.24 * k) * l + s.rnd(-0.1, 0.1)
		K.push(Vector3(x + ln / 2, 0.55, z - 0.2 + 0.35 * k), turn, 1.0, Vector3(0, 0, PI / 2)); turned(K, Vector3.ZERO, [[ln / 2, 0.56], [0.0, 0.62], [-ln / 2, 0.6]], 8, 0, 0.35, 1.0, 0.02)
		patch(K, Vector3(0, ln / 2 + 0.02, 0), Vector3(0.01, 1, 0), 0.2, 0.2, 8, 6); patch(K, Vector3(0, -ln / 2 - 0.02, 0), Vector3(0.01, -1, 0), 0.56, 0.56, 0, 8); K.pop()
		x += ln + 0.18
	grow(s, "bush", Vector3(0.3 * s.long, 0, z + 1.3), s.rnd(0.8, 1.1)); stone(s, s.verge(0.92, 0.5), 0.55, 0.45); crag(s, 0.86, 0.8, -1.2, 1.1)

# the head of some stone king, sunk to its chin and leaning
static func _stone_head(s: Draw.Site) -> void:
	var K := s.K; var l := sun(s); var g := s.rnd(1.45, 1.65); var z := clear(s, 0.46, 2.0) + 2.1; var u := 0.45 * s.long
	K.push(Vector3(u, -0.25 * g, z), -l * 0.5, g, Vector3(0.30, 0, l * s.rnd(0.10, 0.18)))
	var rings := []; var mids := []
	for q in [[3.05, 0.86, 0.9], [2.5, 1.06, 1.06], [1.35, 1.0, 1.0], [0.55, 0.86, 0.98], [-0.4, 0.66, 0.8]]:
		var ring := []
		for p in [[0.55, -0.92], [1.0, -0.42], [0.96, 0.45], [0.5, 0.85], [-0.5, 0.85], [-0.96, 0.45], [-1.0, -0.42], [-0.55, -0.92]]: ring.append(Vector3(p[0] * q[1], q[0], p[1] * q[2]))
		rings.append(ring); mids.append(Vector3(0, q[0], 0))
	K.loft(rings, mids, 0, 0.12)
	Draw.box(K, Vector3(0, 2.25, 0.02), Vector3(2.3, 0.42, 2.2), 0, 0.03, 0.3)      # its crown: a band with blunt points, one gone
	var gone := int(s.rnd(0, 3))
	for k in 3: Draw.box(K, Vector3(-0.78 + 0.78 * k, 2.6, -0.9), Vector3(0.5, 0.22 if k == gone else 0.75, 0.36), 0, 0.05, 0.25)
	Draw.box(K, Vector3(0, 1.92, -0.95), Vector3(1.7, 0.24, 0.34), 0, 0.03, 0.2)      # brow, eyes, nose, mouth
	for sd in [-1.0, 1.0]:
		K.quad([Vector3(0.18 * sd, 1.94, -1.0), Vector3(0.80 * sd, 1.94, -0.90), Vector3(0.74 * sd, 1.42, -0.90), Vector3(0.22 * sd, 1.42, -1.0)], Vector3(0, 0, -1), 8, [Vector3.UP, Vector3.UP, Vector3.DOWN, Vector3.DOWN], 0.0, 0.0)
		Draw.box(K, Vector3(0.47 * sd, 1.42, -0.95), Vector3(0.52, 0.2, 0.22), 0, 0.02, 0.0, 0.7)
		Draw.box(K, Vector3(1.04 * sd, 1.05, 0.05), Vector3(0.24, 1.0, 0.55), 0, 0.03, 0.2)
	K.loft([[Vector3(-0.13, 2.0, -1.12), Vector3(0.13, 2.0, -1.12), Vector3(0.15, 2.0, -0.85), Vector3(-0.15, 2.0, -0.85)], [Vector3(-0.2, 1.12, -1.48), Vector3(0.2, 1.12, -1.48), Vector3(0.32, 1.08, -0.85), Vector3(-0.32, 1.08, -0.85)]], [Vector3(0, 2.0, -1.0), Vector3(0, 1.1, -1.1)], 0, 0.15, 1.0, true, -1, true)
	K.quad([Vector3(-0.42, 0.78, -1.1), Vector3(0.42, 0.78, -1.1), Vector3(0.36, 0.64, -1.08), Vector3(-0.36, 0.64, -1.08)], Vector3(0, 0, -1), 8, [Vector3.UP, Vector3.UP, Vector3.DOWN, Vector3.DOWN], 0.0, 0.0)
	Draw.box(K, Vector3(0, 0.78, -0.98), Vector3(0.92, 0.15, 0.32), 0, 0.02, 0.0, 0.8); Draw.box(K, Vector3(0, 0.46, -0.95), Vector3(0.72, 0.18, 0.34), 0, 0.02, 0.0, 0.8)
	K.pop()
	for k in 5: var a := -2.8 + k * 0.65; stone(s, Vector3(u + cos(a) * 2.0 * g, 0, minf(z + sin(a) * 1.25 * g, z + 0.4)), s.rnd(0.4, 0.7), s.rnd(0.25, 0.45))
	grow(s, "bush", Vector3(u - l * 2.8, 0, z + 0.8), s.rnd(1.0, 1.3))
	if s.chance(0.6): grow(s, s.pick(Plants.PINES), s.verge(0.45 + l * 0.38, 0.95), s.rnd(0.7, 0.9))

# steps cut into a rock that lead up to nothing
static func _old_stairs(s: Draw.Site) -> void:
	var K := s.K; var l := sun(s); var n := 8; var h := s.rnd(0.40, 0.46); var z := clear(s, 0.5, 2.9, -l * 0.3) + 0.1; var u := 0.5 * s.long
	K.push(Vector3(u, 0, z), -l * 0.3)
	for i in n: Draw.box(K, Vector3(s.rnd(-0.06, 0.06), -0.2, 0.32 + i * 0.46), Vector3(1.9 * s.rnd(0.95, 1.05), h * (i + 1) + 0.2, 0.5), 0, 0.035, 0.3)
	K.shard(Vector3(-0.0, h * n + 0.02, n * 0.46 + 1.3), 1.7, 14.0, Draw.BLOCK, {"n": 7, "jag": 0.06})
	for q in [[-1.75, 0.55, 1.1, 1.15], [1.75, 0.62, 1.4, 1.1], [-1.9, 0.98, 2.7, 1.3], [1.95, 1.05, 3.1, 1.2]]: K.shard(Vector3(q[0], h * n * q[1] * s.rnd(0.9, 1.1), q[2]), q[3], 13.0, Draw.BLOCK, {"n": 6, "tilt": Vector2(-0.18 * signf(q[0]), -0.2)})
	var top := Vector3(0.2, h * n, n * 0.46 + 1.5)
	K.pop()
	var at := Vector3(u, 0, z) + top.rotated(Vector3.UP, -l * 0.3)
	if s.chance(0.5): lantern(s, at, 0.85, 0.3)
	else: s.plant("pine3", at + Vector3(0, -0.1, 0.2), s.rnd(0.9, 1.1))
	crag(s, 0.5 + l * 0.36, 0.7, -0.7, 1.2); stone(s, s.verge(0.5 - l * 0.33, 0.5), 0.6, 0.45)

# a cleft rock standing out in the gorge, a thin fall dropping from it into the mist
static func _thin_fall(s: Draw.Site) -> void:
	var K := s.K; var l := sun(s); var z := s.brink(0.5, 3.0) + 7.2; var h := s.rnd(3.6, 4.6); var x := 0.5 * s.long
	var tall := [[0.0, 0.92], [0.04, 1.0], [0.5, 1.05], [0.55, 1.25], [1.0, 1.4]]
	for q in [[-1.8, 0.0, 1.35, 0.2, 0.15], [1.7, -0.9, 1.2, 0.0, -0.1], [0.0, -0.3, 1.3, 1.3, 0.0], [-3.0, -3.4, 1.0, 0.4, 0.2], [2.9, -4.6, 1.0, -0.2, -0.2]]:
		K.shard(Vector3(x + q[0], h + q[1], z + q[3]), q[2], 14.0, tall, {"n": 6, "rot": facing(s), "tilt": Vector2(q[4], -0.15), "jag": 0.09})
	var lip := Vector3(x, h - 0.32, z - 0.75)
	K.quad([lip + Vector3(-0.55, 0.06, 1.3), lip + Vector3(0.55, 0.06, 1.3), lip + Vector3(0.55, 0, 0), lip + Vector3(-0.55, 0, 0)], Vector3.UP, 12, [Vector3.LEFT, Vector3.RIGHT, Vector3.RIGHT, Vector3.LEFT], 0.0, 0.5)
	Draw.falls(K, lip + Vector3(-0.55, 0, 0), lip + Vector3(0.55, 0, 0), h + 11.0, Vector3(0, 0, -1.1), 7)
	s.plant(s.pick(Plants.PINES), Vector3(x - 1.7, h - 0.2, z + 0.4), s.rnd(0.9, 1.2))
	if s.chance(0.6): s.plant("bush", Vector3(x + 1.6, h - 1.05, z + 0.1), 1.1)
	stone(s, s.verge(0.5 + l * 0.38, 0.6), 0.5, 0.4)

# a spring that falls from a rock into a pool on the ledge
static func _pool(s: Draw.Site) -> void:
	var K := s.K; var l := sun(s); var z := clear(s, 0.52, 2.4) + 2.0; var u := 0.54 * s.long; var c := Vector3(u, 0.16, z)
	bowl(s, c, 2.3, 1.55, 0.3, 0.2)
	var h := s.rnd(2.5, 3.3)
	for q in [[-0.1, 0.0, 1.45, 2.6], [-1.9, -1.0, 1.2, 2.2], [1.8, -1.3, 1.25, 2.3], [-3.1, -1.9, 0.9, 1.4]]: K.shard(Vector3(u + q[0] * l, h + q[1], z + q[3]), q[2], 9.0, Draw.BLOCK, {"n": 6, "rot": facing(s), "jag": 0.08, "tilt": Vector2(0.12 * signf(-q[0]), -0.12)})
	var lip := Vector3(u - 0.1 * l, h - 0.12, z + 1.2)
	K.quad([lip + Vector3(-0.5, 0.18, 1.2), lip + Vector3(0.5, 0.18, 1.2), lip + Vector3(0.5, 0, 0), lip + Vector3(-0.5, 0, 0)], Vector3.UP, 12, [Vector3.LEFT, Vector3.RIGHT, Vector3.RIGHT, Vector3.LEFT], 0.0, 0.5)
	Draw.falls(K, lip + Vector3(-0.5, 0, 0), lip + Vector3(0.5, 0, 0), h - 0.3, Vector3(0, 0, -0.7), 4)
	for k in 7: var a := -2.9 + k * 0.46 + s.rnd(-0.1, 0.1); stone(s, c + Vector3(cos(a) * 2.75, -0.16, sin(a) * 1.85), s.rnd(0.28, 0.6), s.rnd(0.25, 0.5), 5)
	for q in [[1.0, 0.65, 3.3, 6.0], [1.5, 0.95, 2.6, 4.4], [1.45, 0.95, 5.2, 6.4]]: ripple(K, Vector3(u - 0.1 * l, c.y, z + 0.25), q[0], q[1], q[2], q[3], 0.1)
	s.plant("bush", s.verge(0.54 + l * 0.36, 0.75), s.rnd(0.9, 1.2)); s.plant("bush", Vector3(u - l * 1.9, h - 1.1, z + 2.2), s.rnd(0.7, 1.0))

# still water in a hollow below the brink, stepping stones across it to a rock
static func _tarn(s: Draw.Site) -> void:
	var K := s.K; var l := sun(s); var y := -1.1; var c := Vector3(0.52 * s.long, y, s.brink(0.52, 3.0) + 2.7)
	bowl(s, c, 3.2, 1.9, 9.0, 0.2)
	for k in 5: var a := k / 4.0; turned(K, c + Vector3(lerpf(-1.9, 1.5, a) + s.rnd(-0.15, 0.15), 0, lerpf(-1.3, 0.75, a) + 0.25 * sin(k * 2.0)), [[0.2, 0.34], [-0.05, 0.42]], 7, 0, 0.2, 0.9, 0.05)
	for q in [[2.6, 1.4, 3.4, 5.0], [2.2, 1.1, 5.2, 6.5], [1.7, 0.7, 0.6, 2.0]]: ripple(K, c, q[0], q[1], q[2], q[3], 0.1)
	var p := c + Vector3(2.6, 0.75, 1.3)
	K.shard(p, 1.2, 9.0, Draw.BLOCK, {"n": 7, "jag": 0.08})
	if s.chance(0.6): lantern(s, p, 0.95, 0.4)
	else: cairn(s, p, 5, 0.7)
	crag(s, 0.2, 4.0, -0.2, 1.2); s.plant(s.pick(Plants.PINES), s.off(0.2, 5.0, -0.4, 1.2), s.rnd(1.0, 1.3))
	stone(s, s.verge(0.07, 0.6), 0.7, 0.6)

# ---------- shrine ----------
# stone lanterns in a row, one of them down
static func _lanterns(s: Draw.Site) -> void:
	var l := sun(s); var down := s.pick([0, 2]) as int
	for k in 3:
		var u: float = [0.16, 0.38, 0.6][k]; var p := Vector3(u * s.long, 0, clear(s, u, 1.1) + 0.95)
		if k != down: lantern(s, p, s.rnd(1.15, 1.35), s.rnd(0, 1), Vector3(s.rnd(-0.05, 0.05), 0, s.rnd(-0.07, 0.07))); continue
		lantern(s, p, 1.25, 0.2, Vector3(0.05, 0, 0.12), false)
		s.K.push(onto(s, p + Vector3(l * 1.25, 0.72, -0.1), 0.95), 0.5, 1.25, Vector3(0, 0, -l * 1.9)); turned(s.K, Vector3.ZERO, [[0.4, 0.05], [0.24, 0.2], [-0.02, 0.62], [-0.22, 0.86], [-0.3, 0.78]], 6, 0, 0.3, 1.0, 0.02); s.K.pop()
	crag(s, 0.82, 1.0, -0.9, 1.3); crag(s, 0.94, 2.4, -2.4, 1.0)
	s.plant("pine3", s.off(0.82, 1.9, -1.0, 1.3), s.rnd(0.9, 1.2))
	if s.chance(0.6): s.plant("bush", s.verge(0.27, 0.8), 0.8)

# a small wooden shrine at the end of its own tongue of rock, a rope with strips of cloth before it
static func _small_roof(s: Draw.Site) -> void:
	var K := s.K; var l := sun(s); var g := s.rnd(1.05, 1.2) * minf(1.0, s.long / 9.0); var u := 0.51 * s.long; var z := maxf(s.brink(0.52, 1.5) - 1.9, clear(s, 0.51, 2.5 * g, -l * 0.42) + 2.2 * g)
	K.shard(Vector3(u, -0.05, z + 0.7), 2.3 * g, 9.0, Draw.BLOCK, {"n": 7, "jag": 0.06})
	K.push(Vector3(u, 0, z), -l * 0.42, g)
	Draw.box(K, Vector3(0, -0.4, 0), Vector3(3.3, 0.85, 2.9), 0, 0.05, 0.4); Draw.box(K, Vector3(0, -0.3, -1.65), Vector3(1.5, 0.5, 0.6), 0, 0.04, 0.3)
	Draw.box(K, Vector3(0, 0.45, 0.1), Vector3(1.9, 1.75, 1.5), 3, 0.0, 0.2)
	K.quad([Vector3(-0.5, 0.55, -0.67), Vector3(0.5, 0.55, -0.67), Vector3(0.5, 1.75, -0.67), Vector3(-0.5, 1.75, -0.67)], Vector3(0, 0, -1), 8, [Vector3.LEFT, Vector3.RIGHT, Vector3.RIGHT, Vector3.LEFT], 0.0, 0.0)
	for x in [-1.2, 1.2]: K.beam(Vector3(x, 0.4, -1.15), Vector3(x, 2.25, -1.15), 0.12, 0.11, 3, 5, 0.0, 0.8)
	Draw.rope(K, Vector3(-1.2, 2.0, -1.3), Vector3(1.2, 2.0, -1.3), 0.28, 0.09, 4, 7)
	for k in 4: var x := -0.8 + k * 0.52; Draw.flap(K, Vector3(x, 1.86 - 0.14 * (1.0 - absf(x)), -1.34), Vector3(x + 0.26, 1.86 - 0.14 * (1.0 - absf(x)), -1.34), Vector3(0, -s.rnd(0.45, 0.75), -0.1), 4)
	roof(K, Vector3(0, 2.2, -0.1), 2.15, 1.9, 1.25, 2, 0.28)
	K.pop()
	for k in 3: var q := (k + 0.3) / 3.0; turned(K, Vector3(u + l * (0.5 + 0.35 * q), 0, lerpf(z - 2.6, clear(s, 0.5, 0.8) + 0.4, q)), [[0.09, 0.42], [-0.05, 0.48]], 7, 0, 0.2, 0.8, 0.05)
	grow(s, "pine1", Vector3(u - l * 0.27 * s.long, 0, z + 1.3), s.rnd(1.0, 1.3))
	if s.chance(0.6): lantern(s, onto(s, Vector3(u + l * 1.9, 0, z - 1.9), 0.6), 0.75, 0.3)

# ragged strips of cloth on a line between crooked poles
static func _cloth_line(s: Draw.Site) -> void:
	var K := s.K; var tops := []
	for q in [[0.07, 0.7, 3.4], [0.36, 0.65, 4.2], [0.65, 0.65, 3.9], [0.93, 0.7, 3.2]]:
		var p := s.verge(q[0], q[1]); p.z = maxf(p.z, clear(s, q[0], 0.9) + 0.25); var tip := p + Vector3(s.rnd(-0.5, 0.5), q[2] * s.rnd(0.9, 1.1), s.rnd(-0.2, 0.3))
		K.tube([p - Vector3(0, 0.2, 0), p.lerp(tip, 0.5) + Vector3(s.rnd(-0.15, 0.15), 0, 0), tip], [0.15, 0.12, 0.07], 3, 5, 0.0, 0.9)
		for k in 2: stone(s, p + Vector3(s.rnd(-0.15, 0.15) + k * 0.5 - 0.25, 0, 0.15 - 0.2 * k), 0.36, 0.34, 5)
		tops.append(p.lerp(tip, 0.95))
	for k in 3:
		var a: Vector3 = tops[k]; var b: Vector3 = tops[k + 1]; var sag := s.rnd(0.35, 0.6)
		if k == 2 and s.chance(0.35): b = Vector3(b.x - 0.5, 0.1, clear(s, 0.87) + 0.3); sag = 0.3      # one line is down
		Draw.rope(K, a, b, sag, 0.05, 4, 7)
		for i in 5:
			if s.chance(0.2): continue
			var g := (i + 0.6) / 5.4; var p := a.lerp(b, g) - Vector3(0, sag * 4.0 * g * (1.0 - g), 0); var ln := minf(s.rnd(0.6, 2.3), p.y - 0.3)
			if ln > 0.3: Draw.flap(K, p, p + (b - a).normalized() * s.rnd(0.28, 0.56), Vector3(-0.3 * sun(s), -ln, -0.15), 5 if s.chance(0.35) else 4, 0.9)

# piles of flat stones
static func _cairns(s: Draw.Site) -> void:
	for q in [[0.32, 0.62, 6, 1.0], [0.55, 0.45, 5, 0.65], [0.14, 0.45, 4, 0.55], [0.72, 0.6, 3, 0.5]]:
		if q[2] < 5 and s.chance(0.25): continue
		var p := s.verge(q[0] + s.rnd(-0.02, 0.02), q[1]); p.z = maxf(p.z, clear(s, q[0], 0.9) + q[3] * 1.1); var h := cairn(s, p, q[2], q[3] * s.rnd(1.0, 1.25))
		if q[2] == 6: s.K.beam(p + Vector3(0.1, h - 0.5, 0), p + Vector3(0.35, h + 1.5, 0), 0.06, 0.04, 3, 4, 0.0, 0.8); Draw.flap(s.K, p + Vector3(0.3, h + 0.9, 0), p + Vector3(0.36, h + 1.45, 0), Vector3(-1.1 * sun(s), -0.25, -0.1), 5, 0.9)
	crag(s, 0.86, 1.4, -1.2, 1.1)

# ---------- bones ----------
# the ribs of something huge, its back still in the rock
static func _ribs(s: Draw.Site) -> void:
	var K := s.K; var l := sun(s); var n := 7; var z := clear(s, 0.5, 5.0) + 2.2; var x0 := 0.14 * s.long; var x1 := 0.86 * s.long; var spine := []; var ws := []
	var up := func(k: float) -> float: return 0.7 + 2.9 * sin(clampf(k * 0.82 + 0.16, 0.0, 1.0) * PI)
	for k in n + 2: var q := k / float(n + 1); spine.append(Vector3(lerpf(x0, x1, q), up.call(q), z + 0.5 * sin(q * 3.0))); ws.append((0.33 if k % 2 else 0.26) * (0.45 + 0.6 * sin(clampf(q * 0.9 + 0.12, 0.0, 1.0) * PI)))
	limb(K, spine, ws, 13, 6, 0.12, 0.3, 1.0)
	var gone := int(s.rnd(1, n - 1))
	for k in n:
		var a: Vector3 = spine[k + 1]; var wide := 0.55 + 0.45 * sin((k + 0.8) / n * PI); var w := 0.21 * wide
		K.beam(a, a + Vector3(-l * 0.25, 0.75 * wide, 0), 0.17, 0.05, 13, 4, 0.0, 0.8)
		for sd in [-1.0, 1.0]:
			var ln := 1.0 if k != gone or sd > 0.0 else 0.45
			var pts := []; var rw := []; var bow := 2.0 * wide; var back := l * 0.5
			for i in 6:
				var g := i / 5.0 * ln; var t := g * PI * 0.86
				pts.append(Vector3(a.x + back * g * 1.2, lerpf(a.y, -0.25, 0.5 - 0.5 * cos(g * PI)), a.z + sd * bow * sin(t))); rw.append(w * lerpf(1.25, 0.7, g))
			K.tube(pts, rw, 13, 3, 0.0, 0.9)
	K.shard(Vector3(x0 - 0.3, 0.9, z + 0.4), 1.2, 7.0, Draw.BLOCK, {"n": 6}); K.shard(Vector3(x1 + 0.2, 0.7, z + 0.3), 1.0, 7.0, Draw.BLOCK, {"n": 6})

# a horned skull as big as a hut, its back in the rock
static func _skull(s: Draw.Site) -> void:
	var K := s.K; var l := sun(s); var g := s.rnd(1.45, 1.65); var z := clear(s, 0.52, 2.6) + 2.5 * g; var u := 0.56 * s.long
	for q in [[0.2, 2.1, 1.9, 1.5], [-2.2, 1.2, 1.5, 0.9], [2.3, 0.9, 1.4, 1.1]]: K.shard(Vector3(u + q[0], q[1] * s.rnd(0.9, 1.2), z + q[3] * 1.3), q[2], 9.0, Draw.BLOCK, {"n": 7, "jag": 0.10})
	K.push(Vector3(u, 0.1, z), -l * 0.5, g, Vector3(-0.10, 0, l * 0.06))
	var rings := []; var mids := []
	for q in [[1.1, 0.4, 1.45, 0.6], [0.6, 0.86, 1.78, 0.35], [0.05, 1.08, 1.72, 0.22], [-0.4, 0.78, 1.36, 0.16], [-1.15, 0.52, 1.08, 0.12], [-1.95, 0.56, 0.86, 0.12], [-2.3, 0.36, 0.55, 0.2]]:
		var w: float = q[1]; var t: float = q[2]; var b: float = q[3]; var ring := []
		for p in [[0.42, 1.0], [1.0, 0.76], [0.94, 0.30], [0.5, 0.0]]: ring.append(Vector3(p[0] * w, lerpf(b, t, p[1]), q[0]))
		var other := ring.map(func(p): return p * Vector3(-1, 1, 1)); other.reverse()
		rings.append(ring + other); mids.append(Vector3(0, (t + b) / 2, q[0]))
	var ds := []
	for k in rings.size(): ds.append(rings[k].map(func(p): return (p - mids[k]).normalized()))
	K.cap(rings[-1], mids[-1], Vector3(0, 0, -1), 13, ds[-1], 0.0)
	for k in rings.size() - 1:
		for i in 8: var j := (i + 1) % 8; K.quad([rings[k][i], rings[k][j], rings[k + 1][j], rings[k + 1][i]], ds[k][i] + ds[k][j] + ds[k + 1][i] + ds[k + 1][j], 13, [ds[k][i], ds[k][j], ds[k + 1][j], ds[k + 1][i]], 0.18)
	for i in [0, 6]:      # its eyes, cut into the slopes of its brow
		var e := [rings[2][i], rings[2][i + 1], rings[3][i + 1], rings[3][i]]; var m: Vector3 = (e[0] + e[1] + e[2] + e[3]) / 4.0; var o: Vector3 = Vector3(signf(m.x) * 0.6, 0.7, -0.3) * 0.04
		K.quad(e.map(func(p): return p.lerp(m, 0.2) + o), o, 8, [o, o, o, o], 0.0, 0.0)
	for sd in [-1.0, 1.0]:
		patch(K, Vector3(0.2 * sd, 0.80, -2.16), Vector3(0.25 * sd, 0.75, -0.6), 0.10, 0.2)
		limb(K, [Vector3(0.6 * sd, 1.55, 0.55), Vector3(1.4 * sd, 1.95, 0.65), Vector3(2.2 * sd, 2.2, 0.35), Vector3(2.65 * sd, 2.85, 0.05), Vector3(2.55 * sd, 3.65, -0.1)], [0.34, 0.30, 0.24, 0.15, 0.015], 13, 6, 0.06, 0.25, 1.0)
		for k in 5: var a := Vector3((0.50 + 0.02 * k) * sd, 0.30, -0.75 - k * 0.32); K.shard(a, 0.10 if k < 4 else 0.13, 0.42 if k < 4 else 0.75, [[0.0, 1.2], [0.5, 0.8], [1.0, 0.1]], {"n": 4, "pal": 13, "line": 0.0, "hull": 0.7, "jag": 0.05})
	K.pop()
	for k in 3: stone(s, Vector3(u + [-2.4, 1.7, 2.6][k] * g * 0.8, 0, maxf(z - [2.2, 2.6, 1.4][k], clear(s, 0.5, 3.0) + 0.3)), s.rnd(0.35, 0.6), s.rnd(0.3, 0.5), 5)
	grow(s, "bush", Vector3(u - l * 3.4, 0, z + 0.4), s.rnd(0.9, 1.2))

# two dead trees, ropes between them with old bones and rags hung on them
static func _roped_trees(s: Draw.Site) -> void:
	var K := s.K; var a := s.verge(0.2, 0.6); var b := s.verge(0.76, 0.6); a.z = maxf(a.z, clear(s, 0.2, 1.6) + 0.5); b.z = maxf(b.z, clear(s, 0.76, 0.6) + 0.5)
	dead(s, a, s.rnd(4.8, 5.6), 1.0, 0.36); dead(s, b, s.rnd(4.0, 4.8), -0.9, 0.32)
	for q in [[3.1, 2.7, 0.7], [2.2, 3.2, 1.1]]:
		var p := a + Vector3(0.45, q[0], 0); var e := b + Vector3(-0.4, q[1], 0); var sag: float = q[2] * s.rnd(0.8, 1.1)
		Draw.rope(K, p, e, sag, 0.06, 4, 7)
		for i in 4:
			var g := (i + 0.7 + (0.35 if q[0] < 3 else 0.0)) / 4.8; var c := p.lerp(e, g) - Vector3(0, sag * 4.0 * g * (1.0 - g), 0)
			if (i + int(q[0])) % 2: Draw.flap(K, c - Vector3(0.2, 0, 0), c + Vector3(0.24, 0, 0), Vector3(-0.15 * sun(s), -s.rnd(0.7, 1.2), -0.1), 5, 0.9)
			else:
				var ln := s.rnd(0.4, 0.8); K.beam(c, c - Vector3(0, ln, 0), 0.025, 0.025, 4, 3, 0.0, 0.5)
				K.tube([c - Vector3(0, ln, 0), c - Vector3(0, ln + 0.12, 0), c - Vector3(0, ln + 0.6, 0), c - Vector3(0, ln + 0.75, 0)], [0.14, 0.07, 0.06, 0.13], 13, 4, 0.0, 0.8)
	for q in [a, b]:
		for k in 2: K.shard(q + Vector3(0, 1.0 + k * 0.2, 0), 0.42, 0.19, [[0.0, 0.85], [0.5, 1.0], [1.0, 0.85]], {"n": 6, "pal": 4, "jag": 0.02, "line": 0.1})
		stone(s, q + Vector3(0.7, 0, -0.1), 0.45, 0.35); stone(s, q + Vector3(-0.6, 0, 0.2), 0.6, 0.5)
	crag(s, 0.48, 1.6, -1.8, 1.1)

# ---------- crags ----------
# needles of rock rising out of the gorge
static func _needles(s: Draw.Site) -> void:
	var g := s.rnd(0.9, 1.15)
	for q in [[0.5, 2.2, 5.6, 0.95], [0.34, 1.4, 3.2, 0.75], [0.66, 1.2, 2.2, 0.7], [0.2, 2.8, 1.2, 0.8], [0.8, 2.6, 3.6, 0.7], [0.45, 0.6, 0.7, 0.55]]:
		crag(s, q[0] + s.rnd(-0.03, 0.03), q[1], q[2] * g * s.rnd(0.85, 1.15), q[3] * g, [[0.0, 0.06], [0.10, 0.45], [0.35, 0.8], [0.40, 1.0], [1.0, 1.6]], {"n": 5, "lean": Vector3(s.rnd(-0.06, 0.06), 0, 0), "sq": Vector2.ONE})

# a boulder balanced on the end of a pillar
static func _balanced(s: Draw.Site) -> void:
	var K := s.K; var l := sun(s); var h := s.rnd(2.6, 3.4); var p := Vector3(0.46 * s.long, 0, clear(s, 0.46, 1.6) + 1.9); var g := s.rnd(1.4, 1.65)
	K.shard(p + Vector3(0, h, 0), 1.0, h + 7.0, [[0.0, 0.62], [0.03, 0.9], [0.2, 1.1], [0.27, 1.5], [1.0, 2.6]], {"n": 6, "jag": 0.12, "tilt": Vector2(0.2 * l, -0.1), "rot": facing(s)})
	K.push(p + Vector3(l * 0.45, h - 0.24, 0), 0.0, g, Vector3(0.12, 0, -l * s.rnd(0.26, 0.4)))
	K.shard(Vector3(0, 1.5, 0), 1.0, 1.65, [[0.0, 0.82], [0.12, 1.0], [0.8, 0.98], [1.0, 0.62]], {"n": 5, "jag": 0.07, "sq": Vector2(1.35, 0.95), "tilt": Vector2(0.15 * l, -0.12), "rot": 0.25 * l})
	K.pop()
	stone(s, p + Vector3(-l * 2.5, 0, -0.8), 0.7, 0.6); stone(s, p + Vector3(l * 2.4, 0, -0.9), 0.45, 0.35, 5)
	if s.chance(0.6): grow(s, "bush", p + Vector3(-l * 2.6, 0, 0.5), s.rnd(0.8, 1.1))
	crag(s, 0.85, 1.6, -1.7, 1.2)

# an arch of living rock that springs from the ledge and comes down in the gorge. The camera looks a little from the left: turned the
# other way its far foot stands nearer, or no sky would show through it
static func _arch(s: Draw.Site) -> void:
	var K := s.K; var a := Vector3(0.18 * s.long, 0, clear(s, 0.18, 1.6) + 1.3); var b := Vector3(0.8 * s.long, -5.0, s.brink(0.8, 1.5) + (2.8 if sun(s) > 0.0 else 1.0)); var h := s.rnd(5.0, 5.9); var ws := [1.75, 1.35, 1.0, 0.85, 0.95, 1.4, 2.0]; var pts := []
	for k in 7:
		var u := k / 6.0; var q := a.lerp(b, u * 0.75 + 0.25 * smoothstep(0.0, 1.0, u)); q.y = lerpf(-0.6, -5.0, smoothstep(0.55, 1.0, u)) + h * pow(sin(clampf(u * 0.86 + 0.07, 0, 1) * PI), 0.72) * 1.0
		if k == 0: q.y = -0.8
		if k == 6: q.y = -6.0
		pts.append(q)
	limb(K, pts, ws, 0, 7, 0.14, 0.45, 1.0)
	K.shard(a + Vector3(-1.5, 0.9, 0.3), 1.0, 7.0, Draw.BLOCK, {"n": 6})
	K.shard(b + Vector3(1.6, 3.2, 0.5), 1.5, 12.0, Draw.BLOCK, {"n": 7}); K.shard(b + Vector3(-1.7, 2.0, -0.4), 1.2, 12.0, Draw.BLOCK, {"n": 6})
	s.plant(s.pick(Plants.PINES), pts[3] + Vector3(0.2, 0.6, 0), s.rnd(0.8, 1.05)); s.plant("bush", b + Vector3(1.6, 3.1, 0.3), 1.2)
	stone(s, a + Vector3(1.9, 0, -0.9), 0.5, 0.4)

# the ledge has broken away: the piece stands on its own, tilted and lower, a bent tree still on it
static func _broken_off(s: Draw.Site) -> void:
	var K := s.K; var l := sun(s); var z := s.brink(0.55, 2.4) + 3.6; var u := 0.55 * s.long
	K.shard(Vector3(u, -0.7, z), 2.5, 12.0, [[0.0, 0.95], [0.03, 1.0], [0.3, 0.85], [0.36, 1.1], [1.0, 1.5]], {"n": 8, "tilt": Vector2(-0.14 * l, -0.16), "jag": 0.09, "sq": Vector2(1.2, 0.85)})
	for q in [[-0.9, -0.55, -0.6], [0.35, -0.35, -0.2]]: K.push(Vector3(u + q[0], q[1] - 0.15, z + q[2]), s.rnd(-0.3, 0.3), 1.0, Vector3(0.12, 0, l * 0.1)); Draw.box(K, Vector3.ZERO, Vector3(1.3, 0.55, 0.9), 0, 0.06, 0.4); K.pop()      # paving that went with it
	s.plant(s.pick(["bare", "pine3"]), Vector3(u + 1.3, -0.85, z + 0.6), s.rnd(1.0, 1.25))
	crag(s, 0.38, 1.0, -2.4, 0.9); crag(s, 0.78, 2.6, -2.8, 1.1, Draw.SPIRE)
	for q in [[0.1, 0.4, 0.55], [0.2, 0.72, 0.8]]: var p := onto(s, s.verge(q[0], q[1]), q[2] * 1.2); K.push(p, s.rnd(0, 2)); Draw.box(K, Vector3(0, -0.1, 0), Vector3(q[2] * 1.9, q[2], q[2] * 1.4), 0, 0.09, 0.4); K.pop()
