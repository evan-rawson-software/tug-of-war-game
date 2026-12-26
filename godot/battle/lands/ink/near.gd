# Sections of the near side: what stands below the lane, seen from behind and from above. Nothing here may stand higher than about a
# metre over the path: it would hide the fight. See deal.gd and kit.gd Site. `edge` as in far.gd.
# The sun comes from the left, high up: what faces the camera straight is black, so a shape shows by its top and its slopes.
extends RefCounted

const Draw := preload("res://godot/battle/lands/ink/kit.gd")
const Plants := preload("res://godot/battle/lands/ink/plants.gd")

const SECTIONS := {
	"blocks": {"len": 8.5, "ends": ["a", "a"], "tags": [], "edge": [[0.22, 0.2, 0.3], [0.26, 1.9, 1.0], [0.55, 2.2, 1.2], [0.6, 0.5, 0.4]]},
	"spires": {"len": 9.5, "ends": ["a", "b"], "tags": ["pines", "crags"], "edge": [[0.4, 0.3, 0.4], [0.62, 0.6, 0.5], [0.66, 2.6, 1.3]]},
	"bare_wall": {"len": 6.0, "ends": ["b", "b"], "tags": [], "edge": [[0.35, 3.1, 1.4], [0.42, 1.0, 0.6], [0.7, 0.8, 0.5]]},
	"crumbled_bay": {"len": 9.0, "ends": ["b", "c"], "mirror": false, "tags": [], "edge": [[0.12, 1.4, 0.7], [0.2, 0.2, 0.35], [0.55, 0.0, 0.3], [0.68, 0.5, 0.4], [0.74, 2.2, 1.0], [0.82, 4.7, 2.0]]},
	"split_corner": {"len": 8.0, "ends": ["b", "a"], "tags": [], "edge": [[0.2, 3.3, 1.5], [0.25, 0.3, 0.4], [0.82, 0.0, 0.3]]},
	"low_path": {"len": 11.0, "ends": ["a", "a"], "tags": [], "edge": [[0.2, 1.1, 0.7], [0.45, 0.1, 0.3], [0.7, 0.2, 0.3], [0.85, 1.3, 0.8]]},
	"loading_stage": {"len": 8.5, "ends": ["b", "a"], "tags": [], "edge": [[0.18, 1.6, 0.9], [0.24, 0.4, 0.4], [0.76, 0.3, 0.4], [0.8, 1.4, 0.9]]},
	"tongue": {"len": 10.0, "ends": ["a", "b"], "tags": ["crags", "pines"], "edge": [[0.2, 0.9, 0.6], [0.32, 2.4, 1.4], [0.42, 6.4, 3.0], [0.55, 6.9, 3.4], [0.62, 3.6, 2.2], [0.7, 0.8, 0.6], [0.88, 1.0, 0.6]]},
	"arch": {"len": 11.0, "ends": ["c", "c"], "tags": ["crags"], "edge": [[0.12, 4.5, 2.0], [0.2, 2.2, 1.0], [0.27, 0.2, 0.35], [0.7, 0.1, 0.35], [0.8, 2.4, 1.0], [0.88, 4.6, 2.0]]},
	"needles": {"len": 9.0, "ends": ["b", "a"], "tags": ["crags", "pines"], "edge": [[0.3, 0.6, 0.5], [0.55, 0.1, 0.3], [0.6, 1.5, 0.8]]},
	"stacks": {"len": 7.5, "ends": ["a", "c"], "tags": ["crags"], "edge": [[0.3, 0.3, 0.4], [0.35, 1.6, 0.8], [0.62, 1.7, 0.8], [0.67, 3.3, 1.5]]},
	"rope_bridge": {"len": 10.0, "ends": ["b", "b"], "tags": ["pines", "crags"], "edge": [[0.25, 1.2, 0.8], [0.6, 0.2, 0.4], [0.85, 1.4, 0.8]]},
	"fallen_trunk": {"len": 10.0, "ends": ["a", "b"], "tags": ["pines"], "edge": [[0.3, 1.7, 1.0], [0.36, 0.2, 0.4], [0.75, 0.6, 0.5]]},
	"roots": {"len": 7.0, "ends": ["b", "b"], "tags": ["pines"], "edge": [[0.18, 1.8, 1.6], [0.3, 3.3, 3.1], [0.62, 3.3, 3.1], [0.76, 1.0, 0.8]]},
	"stairs": {"len": 9.5, "ends": ["b", "a"], "mirror": false, "tags": ["shrine", "ruins"], "edge": [[0.1, 0.5, 0.45], [0.7, 0.2, 0.35], [0.74, 1.7, 1.3], [0.92, 1.5, 1.1]]},
	"low_shrine": {"len": 9.0, "ends": ["b", "b"], "tags": ["shrine"], "edge": [[0.2, 0.9, 0.6], [0.4, 0.0, 0.3], [0.7, 0.2, 0.3], [0.84, 2.0, 1.0]]},
	"stone_hand": {"often": 0.25, "len": 9.0, "ends": ["b", "a"], "tags": ["ruins", "shrine"], "edge": [[0.16, 1.6, 1.0], [0.24, 2.4, 2.4], [0.7, 2.4, 2.4], [0.78, 0.6, 0.5]]},
	"old_masonry": {"len": 8.5, "ends": ["a", "a"], "tags": ["ruins"], "edge": [[0.12, 0.3, 0.3], [0.165, 3.0, 1.6], [0.5, 3.0, 1.8], [0.545, 1.7, 1.0], [0.72, 1.7, 1.0], [0.765, 0.2, 0.4]]},
	"colonnade": {"len": 11.0, "ends": ["a", "c"], "tags": ["ruins"], "edge": [[0.3, 0.2, 0.4], [0.62, 0.3, 0.4], [0.66, 2.0, 1.2], [0.85, 2.2, 1.2]]},
	"spring": {"len": 9.0, "ends": ["b", "b"], "tags": ["water"], "edge": [[0.12, 1.6, 0.9], [0.24, 0.3, 0.4], [0.6, 0.0, 0.3], [0.72, 0.4, 0.4], [0.78, 2.4, 1.1]]},
	"pool": {"len": 9.5, "ends": ["a", "a"], "tags": ["water", "shrine"], "edge": [[0.2, 0.2, 0.3], [0.5, 0.1, 0.3], [0.75, 0.2, 0.3], [0.8, 1.7, 0.9]]},
	"bamboo_ledge": {"len": 8.0, "ends": ["a", "b"], "tags": ["bamboo"], "edge": [[0.25, 1.5, 0.9], [0.32, 0.2, 0.4], [0.7, 0.1, 0.3]]},
	"bamboo_pipes": {"len": 9.0, "ends": ["b", "a"], "tags": ["bamboo", "water"], "edge": [[0.2, 1.6, 0.9], [0.34, 0.3, 0.4], [0.8, 0.2, 0.3]]},
	"terraces": {"len": 11.5, "ends": ["a", "a"], "tags": ["bamboo", "water"], "edge": [[0.15, 1.4, 0.9], [0.3, 0.3, 0.4], [0.75, 0.2, 0.4], [0.85, 1.5, 0.9]]},
	"great_ribs": {"often": 0.6, "len": 11.0, "ends": ["b", "b"], "tags": ["bones"], "edge": [[0.2, 1.4, 1.0], [0.5, 2.2, 1.6], [0.8, 1.2, 0.9]]},
	"horned_skull": {"often": 0.5, "len": 9.0, "ends": ["a", "b"], "tags": ["bones"], "edge": [[0.2, 1.3, 0.8], [0.3, 0.1, 0.3], [0.72, 0.1, 0.3], [0.78, 1.6, 0.9]]},
	"den": {"len": 8.5, "ends": ["a", "b"], "tags": ["bones", "crags"], "edge": [[0.12, 1.9, 1.1], [0.18, 0.8, 1.0], [0.32, 0.7, 1.0], [0.4, 0.2, 0.35], [0.66, 0.2, 0.35], [0.74, 1.8, 0.9]]},
}

const NEEDLE := [[0.0, 0.10], [0.05, 0.34], [0.22, 0.62], [0.27, 0.86], [0.55, 1.05], [1.0, 1.7]]
const SLAB := [[0.0, 0.94], [0.25, 1.02], [1.0, 0.96]]

static func build(id: String, s: Draw.Site) -> void:
	match id:
		"blocks": _blocks(s, 4)
		"spires": _spires(s)
		"bare_wall": _blocks(s, 1)
		"crumbled_bay": _crumbled_bay(s)
		"split_corner": _split_corner(s)
		"low_path": _low_path(s)
		"loading_stage": _loading_stage(s)
		"tongue": _tongue(s)
		"arch": _arch(s)
		"needles": _needles(s)
		"stacks": _stacks(s)
		"rope_bridge": _rope_bridge(s)
		"fallen_trunk": _fallen_trunk(s)
		"roots": _roots(s)
		"stairs": _stairs(s)
		"low_shrine": _low_shrine(s)
		"stone_hand": _stone_hand(s)
		"old_masonry": _old_masonry(s)
		"colonnade": _colonnade(s)
		"spring": _spring(s)
		"pool": _pool(s)
		"bamboo_ledge": _bamboo_ledge(s)
		"bamboo_pipes": _bamboo_pipes(s)
		"terraces": _terraces(s)
		"great_ribs": _great_ribs(s)
		"horned_skull": _horned_skull(s)
		"den": _den(s)

# ---------- shapes of this side ----------
# how far beyond the brink the wall may reach at a height, at most (field.gd _cliffs)
static func _wall(s: Draw.Site, u: float, y: float) -> float:
	var bay: float = s.field._noise1(11, (s.t * Vector3(u * s.long, 0, 0)).x, 0.35); var led := 0.35 + 2.0 * bay * bay
	return 0.7 if y > -1.6 else (1.0 + led * 1.1 if y > -4.6 else 1.7 + led * 1.9)

# where a shelf's outer edge is: w beyond the brink, or as far as the wall needs. from: a straight shelf, measured from that z
static func _lip(s: Draw.Site, u: float, y: float, w: float, from := 0.0) -> float:
	return from + w if from > 0.0 else s.brink(u) + maxf(w, _wall(s, u, y) + 0.6)

# a ledge lower down, grown out of the wall from u0 to u1, its top going from y0 to y1, w wide. top: its tone
static func _shelf(s: Draw.Site, u0: float, u1: float, y0: float, y1: float, w: float, top := 0, from := 0.0) -> void:
	var K := s.K; var n := maxi(2, roundi((u1 - u0) * s.long / 1.35)); var rows := []
	for k in n + 1:
		var t := float(k) / n; var u := lerpf(u0, u1, t + (s.rnd(-0.25, 0.25) / n if k > 0 and k < n else 0.0)); var y := lerpf(y0, y1, t); var x := u * s.long
		var z := _lip(s, u, y, w, from) + s.rnd(-0.22, 0.16) - (0.35 if k == 0 or k == n else 0.0); var a := s.rnd(1.3, 2.4); var e := (t - 0.5) * 0.7
		rows.append([Vector3(x, y, minf(s.brink(u) - 0.4, z - 1.0)), Vector3(x, y, z), Vector3(x + e * 0.3, y - s.rnd(0.25, 0.4), z + 0.14), Vector3(x + e + s.rnd(-0.2, 0.2), y - a, z + s.rnd(0.2, 0.5)),
			Vector3(x + e + s.rnd(-0.2, 0.2), y - a - 0.25, z + s.rnd(0.6, 1.1)), Vector3(x + e * 3.0, y - 12.0, z + 2.4)])
	var up := Vector3(0, 0.8, 0.6); var o := Vector3(0, 0, 1); var ds := [up, up, o, o, up, o]
	for i in n:
		for k in 5: K.quad([rows[i][k], rows[i + 1][k], rows[i + 1][k + 1], rows[i][k + 1]], Vector3(0, 0.7, 0.5), top if k == 0 else (0 if k < 3 else 10), [ds[k], ds[k], ds[k + 1], ds[k + 1]], 0.0 if k == 0 else (1.0 if k == 1 else 0.45), 0.0 if k == 0 else 1.2)
	for q in [[rows[0], -1.0], [rows[n], 1.0]]:      # its two ends
		var d := Vector3(q[1], 0, 0)
		for k in range(1, 5):
			var a: Vector3 = q[0][k]; var b: Vector3 = q[0][k + 1]
			K.quad([Vector3(a.x, a.y, q[0][0].z), a, b, Vector3(b.x, b.y, q[0][0].z)], d + Vector3(0, 0.2, 0), 0 if k < 3 else 10, [d, d + o, d + o, d], 0.45, 0.9)

# a thing turned on a wheel, m-sided: rows of [height, radius], the highest first
static func _turned(K: Draw.Ink, a: Vector3, rows: Array, m: int, pal := 0, line := 0.4, hull := 0.9, turn := 0.4) -> void:
	var rings := []; var mids := []
	for q in rows:
		var ring := []
		for i in m: var b := (i + turn) / m * TAU; ring.append(a + Vector3(cos(b) * q[1], q[0], sin(b) * q[1]))
		rings.append(ring); mids.append(a + Vector3(0, q[0], 0))
	K.loft(rings, mids, pal, line, hull)

# a limb of rock or wood through pts, flat on top: across says which way it is wide, ws half how wide, hs half how thick
static func _limb(K: Draw.Ink, pts: Array, across: Vector3, ws: Array, hs: Array, pal := 0, line := 0.5, jag := 0.08) -> void:
	var rings := []; var n := pts.size(); var ds := []
	for k in n:
		var t: Vector3 = (pts[mini(k + 1, n - 1)] - pts[maxi(k - 1, 0)]).normalized(); var up := across.cross(t).normalized()
		if up.dot(Vector3(0, 0.5, 1)) < 0.0: up = -up
		var ring := []
		for q in [[-0.8, 1.0], [0.8, 1.0], [1.05, 0.0], [0.6, -1.0], [-0.6, -1.0], [-1.05, 0.0]]:
			ring.append(pts[k] + across * q[0] * ws[k] * K.rnd(1.0 - jag, 1.0 + jag) + up * q[1] * hs[k] * K.rnd(1.0 - jag, 1.0 + jag))
		rings.append(ring); ds.append(ring.map(func(p: Vector3) -> Vector3: return (p - pts[k]).normalized()))
	K.loft(rings, pts, pal, line, 1.0, false)
	for e in [[0, 1], [n - 1, n - 2]]: K.cap(rings[e[0]], pts[e[0]], pts[e[0]] - pts[e[1]], pal, ds[e[0]], line, 1.0)

# a frame at p whose up runs along dir, to turn or lay things in. K.pop() after
static func _along(K: Draw.Ink, p: Vector3, dir: Vector3) -> void:
	K.push(p); var y := dir.normalized(); var x := y.cross(Vector3(0, 0, 1) if absf(y.z) < 0.9 else Vector3.RIGHT).normalized()
	K.at = K.at * Transform3D(Basis(x, y, x.cross(y)), Vector3.ZERO)

# a hole: black, however the light falls on it
static func _hole(K: Draw.Ink, rim: Array, out: Vector3, hull := 0.0) -> void:
	var mid := Vector3.ZERO; var had := K.n.size()
	for p: Vector3 in rim: mid += p / rim.size()
	K.cap(rim, mid, out, 8, rim.map(func(p: Vector3) -> Vector3: return (p - mid).normalized()), 0.0, hull)
	for i in range(had, K.n.size()): K.n[i] = Vector3.DOWN

# still water: a dark sheet inside rim, a few pale strokes of light along x on it
static func _still(K: Draw.Ink, rim: Array, long: float, wide: float) -> void:
	var mid := Vector3.ZERO
	for p: Vector3 in rim: mid += p / rim.size()
	K.cap(rim, mid, Vector3.UP, 2, rim.map(func(p: Vector3) -> Vector3: return (p - mid).normalized()), 0.0, 1.0)
	for q in [[-0.22, -0.55, 0.5], [0.12, 0.0, 0.72], [-0.1, 0.5, 0.42]]:
		var a := mid + Vector3((q[0] + K.rnd(-0.1, 0.1)) * long, 0.02, q[1] * wide); var h := Vector3(q[2] * long * 0.5, 0, 0); var w := Vector3(0, 0, 0.07)
		K.quad([a - h, a - w, a + h, a + w], Vector3.UP, 12, [Vector3.LEFT, Vector3.FORWARD, Vector3.RIGHT, Vector3.BACK], 0.0, 0.0)

# a stone lantern as tall as a man
static func _lantern(K: Draw.Ink, p: Vector3, size := 1.0, turn := 0.3) -> void:
	K.push(p, turn, size)
	_turned(K, Vector3.ZERO, [[0.95, 0.17], [0.25, 0.22], [0.2, 0.5], [0.0, 0.55]], 6)
	Draw.box(K, Vector3(0, 0.95, 0), Vector3(0.74, 0.14, 0.74)); Draw.box(K, Vector3(0, 1.09, 0), Vector3(0.44, 0.38, 0.44), 5, 0.0, 0.8)
	_turned(K, Vector3.ZERO, [[2.0, 0.05], [1.85, 0.12], [1.72, 0.34], [1.5, 0.78], [1.42, 0.74]], 4, 0, 0.5, 1.0, 0.5)
	K.pop()

# posts along a line with a slack rope between them
static func _rail(K: Draw.Ink, pts: Array, high := 0.95) -> void:
	for i in pts.size():
		var p: Vector3 = pts[i]
		K.beam(p + Vector3(0, -0.3, 0), p + Vector3(K.rnd(-0.08, 0.08), high + 0.1, K.rnd(-0.08, 0.08)), 0.11, 0.08, 3, 4)
		if i: Draw.rope(K, pts[i - 1] + Vector3(0, high - 0.05, 0), p + Vector3(0, high - 0.05, 0), 0.16, 0.05, 4, 5)

# a plant that leans: toward is where its top goes, for each metre it is tall
static func _leaning(s: Draw.Site, kind: String, p: Vector3, size: float, toward: Vector3) -> void:
	var up := (s.t.basis * (Vector3.UP + toward)).normalized(); var x := up.cross(Vector3(0, 0, 1)).normalized() * -1.0
	s.plants.append([kind, Transform3D(Basis(x, up, x.cross(up)).rotated(up, s.rnd(-0.6, 0.6)).scaled(Vector3.ONE * size), s.t * p)])

# a pine whose crown stays under the path: as big as it may be, down there
static func _low_pine(s: Draw.Site, p: Vector3, most := 1.1) -> void: s.plant(s.pick(Plants.PINES), p + Vector3(0, -0.15, 0), minf(most, (0.5 - p.y) / 3.9))

# a few lumps of rock at the foot of something
static func _rubble(s: Draw.Site, p: Vector3, spread: float, n: int, big := 0.5) -> void:
	for k in n: s.K.shard(p + Vector3(s.rnd(-1, 1) * spread, s.rnd(0.15, 0.4) * big * 2.0, s.rnd(-0.6, 0.6) * spread * 0.5), big * s.rnd(0.6, 1.15), big * 1.6, [[0.0, 0.7], [0.35, 1.0], [1.0, 1.1]], {"n": 5, "tilt": Vector2(s.rnd(-0.4, 0.4), s.rnd(0.0, 0.4))})

# ---------- fits anywhere ----------
# blocks leaning on the wall
static func _blocks(s: Draw.Site, n: int) -> void:
	for g in n:
		var u := (g + s.rnd(0.3, 0.7)) / n; var rad := s.rnd(1.3, 2.7); var y := -s.rnd(1.4, 4.4) - g * 0.3; var d := rad * 0.55 + s.rnd(0.2, 1.6)
		var p := s.off(u, d, y, rad)
		s.K.shard(p, rad, 16.0 + y, Draw.BLOCK, {"n": 5 + int(s.rnd(0, 3)), "tilt": Vector2(s.rnd(-0.25, 0.12), s.rnd(-0.1, 0.22)), "sq": Vector2(1.2, 0.85), "rot": s.rnd(-0.4, 0.4)})
		if s.chance(0.5): s.plant(s.pick(Plants.PINES), p + Vector3(s.rnd(-0.4, 0.4), -0.15, 0), minf(s.rnd(0.75, 1.15), (d + 1.0 - y) / 4.6))

# the brink has come down here: its pieces lie on one another, down into the mist
static func _crumbled_bay(s: Draw.Site) -> void:
	for q in [[0.30, 0.9, -1.0, 1.15], [0.52, 1.0, -1.7, 1.35], [0.38, 2.5, -2.6, 1.5], [0.62, 3.2, -3.5, 1.6], [0.44, 4.6, -4.7, 1.5]]:
		s.K.shard(s.off(q[0] + s.rnd(-0.03, 0.03), q[1] + s.rnd(-0.2, 0.3), q[2] - s.rnd(0.0, 0.4), 0.8), q[3] * s.rnd(0.9, 1.1), 12.0 + q[2], Draw.BLOCK, {"n": 5, "tilt": Vector2(s.rnd(0.05, 0.5), s.rnd(0.1, 0.45)), "sq": Vector2(1.25, 0.85), "rot": s.rnd(-0.6, 0.6)})
	_rubble(s, s.off(0.45, 1.5, -1.6), 1.4, 3, 0.42)
	if s.chance(0.7): s.plant("bush", s.off(0.36, 2.4, -2.6, 0.8), s.rnd(0.9, 1.2))

# a corner of the path has cracked off. It stands apart now, its paving still on it
static func _split_corner(s: Draw.Site) -> void:
	var K := s.K; var c := s.off(0.52, 2.5, -s.rnd(0.35, 0.7), 1.0)
	K.shard(c, 1.75, 15.0, [[0.0, 1.0], [0.03, 1.04], [0.2, 0.86], [0.24, 1.05], [0.5, 1.1], [1.0, 1.5]], {"n": 7, "top": 1, "tilt": Vector2(0.05, s.rnd(0.10, 0.2)), "sq": Vector2(1.35, 0.95), "rot": 0.15, "jag": 0.09, "line": 0.7})
	K.shard(c + Vector3(2.3, -1.6 - s.rnd(0, 0.6), 0.9), 0.95, 13.0, Draw.BLOCK, {"n": 5, "tilt": Vector2(-0.5, 0.3)})
	K.shard(c + Vector3(-2.2, -2.6 - s.rnd(0, 0.6), 1.2), 1.2, 12.0, Draw.BLOCK, {"n": 6, "tilt": Vector2(0.3, 0.3)})
	s.plant("bush", c + Vector3(1.1, 0.0, 0.4), s.rnd(0.7, 0.95))
	if s.chance(0.6): s.plant("bare", c + Vector3(-1.9, -2.7, 1.3), 0.75)

# a second path under the first: a shelf along the wall with a rope to hold on to, planks over the place where it has gone
static func _low_path(s: Draw.Site) -> void:
	var K := s.K; var y := -s.rnd(2.0, 2.5); var z := maxf(s.brink(0.25), s.brink(0.75)) + 2.5
	_shelf(s, 0.03, 0.40, y + 0.7, y, 0.4, 1, z - 0.4); _shelf(s, 0.62, 0.97, y - 0.1, y - 0.9, 0.4, 1, z - 0.4)
	var x0 := 0.37 * s.long; var x1 := 0.65 * s.long; var n := 9
	for k in n:
		if k == 6 and s.chance(0.6): continue
		var x := lerpf(x0, x1, (k + 0.5) / n); Draw.box(K, Vector3(x, y - 0.05 - 0.25 * sin(k / 8.0 * PI) + s.rnd(-0.03, 0.03), z - 0.8 + s.rnd(-0.1, 0.1)), Vector3((x1 - x0) / n * 0.84, 0.14, 1.5), 3, 0.03, 0.3, 0.8)
	for d in [-1.3, -0.3]: K.beam(Vector3(x0 - 0.3, y - 0.12, z + d), Vector3(x1 + 0.3, y - 0.22, z + d), 0.13, 0.13, 3, 4)
	var posts := []
	for u in [0.07, 0.22, 0.37, 0.65, 0.8, 0.94]: posts.append(Vector3(u * s.long, lerpf(y + 0.7, y, u / 0.4) if u < 0.4 else lerpf(y - 0.1, y - 0.9, (u - 0.62) / 0.35), z - 0.12))
	_rail(K, posts, 0.85)
	s.plant("bush", Vector3(0.14 * s.long, y + 0.35, z - 1.4), 0.8)

# a stage of planks on stilts against the wall, where goods come up from below
static func _loading_stage(s: Draw.Site) -> void:
	var K := s.K; var y := -0.75; var z := maxf(s.brink(0.5), maxf(s.brink(0.28), s.brink(0.72))) - 0.1; var x := 0.5 * s.long; var w := 4.6; var n := 8; var d := 3.4
	for k in n: Draw.box(K, Vector3(x + (k + 0.5 - n / 2.0) * w / n, y - 0.12 + s.rnd(-0.02, 0.02), z + d / 2.0 + s.rnd(-0.12, 0.12)), Vector3(w / n * 0.88, 0.14, d), 3, 0.03, 0.35, 0.8)
	for zz in [0.7, d - 0.35]: K.beam(Vector3(x - w / 2.0 - 0.25, y - 0.27, z + zz), Vector3(x + w / 2.0 + 0.25, y - 0.27, z + zz), 0.15, 0.15, 3, 4)
	for sd in [-1, 1]:
		K.tube([Vector3(x + sd * (w / 2.0 - 0.15), y - 0.1, z + d - 0.35), Vector3(x + sd * (w / 2.0 + 0.55), -11.0, z + d + 0.5)], [0.17, 0.22], 3, 5, 0.2, 0.9)
		K.beam(Vector3(x + sd * (w / 2.0 - 0.1), y - 0.4, z + d - 0.4), Vector3(x + sd * 0.9, -4.2, z + 1.4), 0.12, 0.12, 3, 4)
	K.beam(Vector3(x - w / 2.0, -1.5, z + d - 0.25), Vector3(x + w / 2.0 + 0.3, -4.6, z + d + 0.1), 0.11, 0.11, 3, 4)
	K.beam(Vector3(x + w / 2.0, -1.5, z + d - 0.25), Vector3(x - w / 2.0 - 0.3, -4.6, z + d + 0.1), 0.11, 0.11, 3, 4)
	# what waits there
	for q in [[-1.55, 1.0, 1.05], [-0.55, 0.85, 0.85], [-1.45, 2.1, 0.75]]:
		K.push(Vector3(x + q[0], y + 0.02, z + q[1]), s.rnd(-0.3, 0.3)); Draw.box(K, Vector3.ZERO, Vector3(q[2], q[2] * 0.85, q[2]), 3, 0.02, 0.8)
		Draw.box(K, Vector3(0, -0.01, 0), Vector3(q[2] * 0.24, q[2] * 0.88, q[2] * 1.05), 8, 0.0, 0.0, 0.3); K.pop()
	for q in [[0.55, 0.8], [1.1, 1.3]]: _turned(K, Vector3(x + q[0], y + 0.02, z + q[1]), [[0.8, 0.3], [0.45, 0.42], [0.0, 0.32]], 7, 11, 0.3)
	# the hoist: a post with an arm, and a basket on its rope
	var p := Vector3(x + w / 2.0 - 0.45, y, z + d - 0.7); var tip := p + Vector3(1.0, 1.5, 1.7)
	K.beam(p, p + Vector3(0, 1.45, 0), 0.15, 0.12, 3, 5); K.beam(p + Vector3(-0.4, 1.25, -0.7), tip, 0.12, 0.09, 3, 4); K.beam(p + Vector3(0, 0.5, 0), p.lerp(tip, 0.55) + Vector3(0, 0.55, 0), 0.08, 0.08, 3, 4)
	var low := s.rnd(2.2, 4.0); K.beam(tip, tip + Vector3(0, -low, 0), 0.04, 0.04, 4, 4, 0.0, 0.4)
	_turned(K, tip + Vector3(0, -low - 0.75, 0), [[0.8, 0.07], [0.5, 0.52], [0.0, 0.38]], 7, 3, 0.5)

# ---------- crags ----------
# a long tongue of rock out over the mist
static func _tongue(s: Draw.Site) -> void:
	for q in [[0.27, 1.7, -2.4, 1.5], [0.72, 2.2, -3.4, 1.7], [0.82, 1.5, -1.6, 1.1]]:
		s.K.shard(s.off(q[0], q[1], q[2] - s.rnd(0.0, 0.8), 0.6), q[3], 12.0, Draw.BLOCK, {"n": 6, "tilt": Vector2(s.rnd(-0.3, 0.1), 0.25), "sq": Vector2(1.2, 0.85)})
	_low_pine(s, s.off(0.73, 2.4, -3.8, 0.6), 1.05)
	var e := s.off(0.5, -1.0); _rubble(s, e, 0.7, 2, 0.4)
	s.plant("bush", s.off(0.45, -0.6), 0.9)

# a bridge the rock has left standing across a bay
static func _arch(s: Draw.Site) -> void:
	var K := s.K; var L := s.long; var za := s.brink(0.1) - 0.9; var zb := s.brink(0.9) - 0.9; var ya := -s.rnd(0.5, 0.9)
	var pts := []; var hs := []; var ws := []
	for q in [[0.02, -1.9, 1.7, 1.25], [0.14, -0.75, 1.1, 1.15], [0.3, 0.0, 0.62, 0.95], [0.46, 0.12, 0.5, 0.85], [0.62, 0.0, 0.55, 0.9], [0.8, -0.8, 1.0, 1.1], [0.98, -2.1, 1.8, 1.3]]:
		pts.append(Vector3(q[0] * L, ya + q[1] - q[2] * 0.5 + 0.3, lerpf(za, zb, q[0]) + s.rnd(-0.25, 0.25) + 1.7 * sin(q[0] * PI))); hs.append(q[2]); ws.append(q[3])
	_limb(K, pts, Vector3(0, 0, 1), ws, hs, 0, 0.7, 0.13)
	for q in [[0.05, 1.0], [0.95, 0.8]]: K.shard(s.off(q[0], q[1], -2.4 - s.rnd(0, 0.8)), 1.7, 12.0, Draw.BLOCK, {"n": 6, "tilt": Vector2(0.0, 0.25)})
	K.shard(s.off(0.46, 1.6, -5.0, 1.0), 1.4, 9.0, Draw.BLOCK, {"n": 6, "tilt": Vector2(-0.2, 0.2)})
	s.plant("bush", pts[2] + Vector3(0, hs[2] - 0.05, 0.1), 0.75)
	if s.chance(0.6): _low_pine(s, s.off(0.95, 1.1, -2.7), 0.85)

# rock needles out in the gorge
static func _needles(s: Draw.Site) -> void:
	for q in [[0.46, 4.4, 0.0, 2.1], [0.22, 3.6, 1.6, 1.6], [0.72, 4.2, 0.9, 1.75], [0.32, 6.9, 2.7, 1.6], [0.62, 7.2, 2.4, 1.7], [0.92, 6.0, 3.0, 1.3]]:
		var p := s.off(q[0] + s.rnd(-0.03, 0.03), q[1] + s.rnd(-0.4, 0.4), 0.45 - q[2] - s.rnd(0.0, 0.6), 1.0)
		s.K.shard(p, q[3] * s.rnd(0.9, 1.1), 13.0 - q[2], NEEDLE, {"n": 5 + int(s.rnd(0, 2)), "tilt": Vector2(0.5, 0.3), "lean": Vector3(s.rnd(-0.06, 0.08), 0, 0.03), "sq": Vector2(1.0, 0.85)})
	for q in [[0.08, 2.4, -3.2], [0.88, 2.6, -2.9]]:
		var p := s.off(q[0], q[1], q[2], 1.0); s.K.shard(p, 1.2, 10.0, Draw.BLOCK, {"n": 6, "tilt": Vector2(-0.2, 0.2)})
		if s.chance(0.8): _low_pine(s, p, 0.8)

# stones lying on stones, worn round the middle like old books
static func _stacks(s: Draw.Site) -> void:
	for q in [[0.22, 2.2, -2.6, 5, 1.25], [0.5, 2.6, -0.3, 7, 1.35], [0.8, 1.5, -1.9, 5, 1.2]]:
		var p := s.off(q[0], q[1], q[2] - s.rnd(0.0, 0.5), 1.1); var y := 0.0; var drift := Vector3(s.rnd(-0.12, 0.12), 0, 0.10); var n: int = q[3]
		for k in n:
			var h := s.rnd(0.45, 0.85) * (1.0 + 0.1 * k); var rad: float = q[4] * s.rnd(0.78, 1.12) * (0.86 + 0.09 * k)
			s.K.shard(p + Vector3(s.rnd(-0.25, 0.25), -y, s.rnd(-0.15, 0.15)) + drift * k, rad, h if k < n - 1 else 10.0, SLAB, {"n": 6, "tilt": Vector2(s.rnd(-0.08, 0.08), s.rnd(0.0, 0.1)), "sq": Vector2(1.25, 0.95), "jag": 0.05, "line": 0.35}); y += h * 0.98
	s.plant("bush", s.off(0.22, 1.7, -2.7, 1.0), 0.9)
	if s.chance(0.5): s.plant("bush", s.off(0.82, 1.5, -2.0, 1.1), 0.7)

# ---------- pines ----------
# spires standing free in the gorge, pines on them
static func _spires(s: Draw.Site) -> void:
	var c := s.off(0.5, 9.5 + s.rnd(-1.0, 1.5), 0, 6.0)
	for k in 4:
		var a := s.rnd(-0.6, 0.6) + k * 1.7; var dd := 0.0 if k == 0 else s.rnd(2.4, 4.0) * 1.1
		var p := c + Vector3(cos(a) * dd * 1.3, -s.rnd(1.6, 2.8) - k * s.rnd(0.9, 1.6), sin(a) * dd)
		s.K.shard(p, (2.1 - k * 0.28) * 1.1 * s.rnd(0.85, 1.15), 16.0 + p.y, Draw.SPIRE, {"n": 6 + int(s.rnd(0, 2)), "tilt": Vector2(s.rnd(-0.35, 0.05), s.rnd(-0.1, 0.25)), "lean": Vector3(s.rnd(-0.08, 0.08), 0, 0.05)})
		if k < 2 or s.chance(0.6): s.plant(s.pick(Plants.PINES), p + Vector3(s.rnd(-0.3, 0.3), -0.2, 0), s.rnd(0.95, 1.4) * 1.1)

# from a shelf under the path a rope bridge leaves for a rock out in the mist
static func _rope_bridge(s: Draw.Site) -> void:
	var K := s.K; var L := s.long; var y := -1.5
	_shelf(s, 0.06, 0.42, y + 0.3, y, 2.4)
	var A := Vector3(0.26 * L, y + 0.05, _lip(s, 0.26, y, 2.4) - 0.2); var Z := Vector3(A.x + 6.2, y - 1.6, A.z + 5.4 + s.rnd(-0.4, 0.4))
	K.shard(Z + Vector3(1.4, 0.1, 1.1), 2.1, 12.0, Draw.BLOCK, {"n": 7, "tilt": Vector2(-0.08, 0.06), "jag": 0.08})
	K.shard(Z + Vector3(3.6, -2.4, 1.6), 1.3, 10.0, Draw.SPIRE, {"n": 6, "tilt": Vector2(-0.3, 0.2)})
	_low_pine(s, Z + Vector3(2.2, 0.0, 1.4), 1.0)
	var run := (Z - A) * Vector3(1, 0, 1); var cross := run.normalized().cross(Vector3.UP)
	var at := func(t: float) -> Vector3: return A.lerp(Z, t) + Vector3(0, -1.5 * sin(t * PI), 0)
	for d in [-0.75, 0.75]:
		var pts := []; var ws := []
		for k in 7: pts.append(at.call(k / 6.0) + cross * d + Vector3(0, 0.85, 0)); ws.append(0.055)
		K.tube(pts, ws, 4, 4, 0.0, 0.5)
		for e in [A, Z]: K.beam(e + cross * d + Vector3(0, -0.4, 0), e + cross * d + Vector3(0, 1.1, 0), 0.13, 0.11, 3, 4)
	var gone := 5 + int(s.rnd(0, 6))
	for k in 16:
		if k == gone or k == gone + 2: continue
		var q: Vector3 = at.call((k + 0.5) / 16.0); var tl := s.rnd(-0.07, 0.07)
		K.beam(q - cross * 0.85 + Vector3(0, tl, 0), q + cross * 0.85 - Vector3(0, tl, 0), 0.19, 0.19, 3, 4, 0.3, 0.7)

# a trunk that fell across two rocks, long ago
static func _fallen_trunk(s: Draw.Site) -> void:
	var K := s.K; var a := s.off(0.18, 2.6, -1.9, 1.5); var b := s.off(0.8, 4.2, -2.5, 1.5)
	for q in [[a, 1.7], [b, 1.8]]: K.shard(q[0], q[1], 13.0, Draw.BLOCK, {"n": 7, "tilt": Vector2(-0.05, 0.12), "sq": Vector2(1.15, 0.9), "jag": 0.09})
	var foot := a + Vector3(-1.5, 0.75, -0.3); var tip := b + Vector3(2.2, 0.25, 0.7); var pts := []; var ws := []
	for k in 6: var t := k / 5.0; pts.append(foot.lerp(tip, t) + Vector3(0, 0.12 * sin(t * PI), 0.2 * sin(t * 5.0))); ws.append(lerpf(0.62, 0.26, t))
	K.tube(pts, ws, 3, 7, 0.45, 1.0)
	for k in 5:      # its torn roots
		var g := k / 5.0 * TAU + 0.4; var d := Vector3(-0.55, sin(g), cos(g)); K.tube([foot + d * Vector3(0, 0.35, 0.35), foot + d * 0.75, foot + d * Vector3(0.9, 1.05, 1.25)], [0.2, 0.13, 0.03], 3, 4, 0.2, 0.7)
	for q in [[0.45, 0.8, -0.2], [0.62, 0.7, 0.5], [0.8, 0.6, -0.4]]:      # stumps of branches
		var p := foot.lerp(tip, q[0]); K.tube([p, p + Vector3(0.3, q[1], q[2])], [0.15, 0.08], 3, 4, 0.2, 0.7)
	_low_pine(s, a + Vector3(0.6, 0, 1.0), 0.6); _low_pine(s, b + Vector3(-0.8, 0, -1.0), 0.75)
	if s.chance(0.6): s.plant("bush", foot.lerp(tip, 0.3) + Vector3(0, 0.35, 0.1), 0.6)

# the splintered stump of a giant tree on the brink; its roots still hold the wall
static func _roots(s: Draw.Site) -> void:
	var K := s.K; var L := s.long; var c := Vector3(0.45 * L, 0, s.brink(0.45) - 1.2)
	var rings := []; var mids := []
	for q in [[0.5, 0.95], [0.25, 1.12], [-0.4, 1.7]]:
		var ring := []
		for i in 9: var g := i / 9.0 * TAU; var rr: float = q[1] * (1.0 + 0.16 * sin(g * 3.0 + 1.0)); ring.append(c + Vector3(cos(g) * rr * 1.15, q[0] + (s.rnd(-0.2, 0.1) if q[0] > 0.4 else 0.0), sin(g) * rr))
		rings.append(ring); mids.append(c + Vector3(0, q[0], 0))
	K.loft(rings, mids, 3, 0.7, 1.1)
	for k in 5: var g := k / 5.0 * TAU + s.rnd(0.0, 0.7); var d := Vector3(cos(g), 0, sin(g)); K.shard(c + d * 0.78 + Vector3(0, s.rnd(0.62, 0.98), 0), 0.34, 0.8, [[0.0, 0.1], [0.5, 0.7], [1.0, 1.0]], {"n": 4, "pal": 3, "sq": Vector2(1.0, 0.6), "rot": g + PI / 2.0})
	for q in [[-0.42, 0.24, -1.9, -0.10], [-0.24, 0.42, -3.4, -0.05], [-0.02, 0.30, -2.7, 0.07], [0.13, 0.46, -4.0, 0.06], [0.42, 0.33, -3.6, 0.05]]:      # how far along, how thick, how deep, where to
		var u: float = clampf(0.45 + q[0] * s.rnd(0.85, 1.1), 0.03, 0.97); var x := u * L; var zz := s.brink(u); var w: float = q[1]; var low: float = q[2] * s.rnd(0.8, 1.1); var bend: float = q[3] * L
		var over := Vector3(x, -0.2, zz + 0.1); var knee := Vector3(x + bend, low * 0.4, zz + 0.6); var foot := Vector3(x + bend * 0.4, low, zz + _wall(s, u, low) + 0.2)
		K.tube([c + Vector3(q[0] * 2.2, 0.12, 0.75), c.lerp(over, 0.62) * Vector3(1, 0, 1) + Vector3(-bend * 0.5, -0.08, 0), over, knee, foot], [w * 1.3, w * 1.1, w, w * 0.72, 0.05], 3, 5, 0.25, 0.9)
		K.tube([over.lerp(knee, 0.6), knee + Vector3(-signf(q[3]) * 0.7, -0.7, 0.35), knee + Vector3(-signf(q[3]) * 1.0, -1.9, 0.9)], [w * 0.6, w * 0.4, 0.03], 3, 4, 0.0, 0.7)
	K.shard(s.off(0.1, 1.6, -3.0, 0.7), 1.3, 11.0, Draw.BLOCK, {"n": 6, "tilt": Vector2(-0.2, 0.2)}); K.shard(s.off(0.86, 1.8, -3.4, 0.7), 1.5, 11.0, Draw.BLOCK, {"n": 6, "tilt": Vector2(-0.2, 0.2)})
	_low_pine(s, s.off(0.88, 2.0, -3.5, 0.7), 0.95)

# stairs cut into the wall, down to a lantern. They go down to the left, into the sun
static func _stairs(s: Draw.Site) -> void:
	var K := s.K; var L := s.long; var z := maxf(s.brink(0.3), s.brink(0.6)); var n := 8; var x0 := 0.71 * L; var x1 := 0.30 * L; var low := -2.8; var w := 2.3
	_shelf(s, 0.29, 0.71, low - 0.5, -0.6, w - 0.1, 0, z); _shelf(s, 0.015, 0.33, low, low, 3.7, 0, z)
	for k in n:
		var x := lerpf(x0, x1, (k + 0.5) / n); var y := low * (k + 1) / float(n)
		Draw.box(K, Vector3(x, y - 0.8, z + w / 2.0 - 0.15 + s.rnd(-0.05, 0.05)), Vector3((x0 - x1) / n * 1.04, 0.8, (w + 0.3) * s.rnd(0.96, 1.04)), 0, 0.03, 0.75)
	var posts := []
	for k in 4: var t := k / 3.0; posts.append(Vector3(lerpf(x0 - 0.3, x1 - 0.1, t), low * (t * 0.9 + 0.08), z + w - 0.12))
	_rail(K, posts, 0.6)
	_lantern(K, Vector3(0.15 * L, low, z + 2.4), 1.35, s.rnd(-0.3, 0.3))
	s.plant("bush", Vector3(0.05 * L, low, z + 1.6), s.rnd(0.8, 1.1)); _rubble(s, Vector3(0.26 * L, low, z + 3.0), 0.4, 1, 0.4)
	if s.chance(0.6): s.plant("bush", s.off(0.84, 0.6, -1.0), 0.8)

# a thatched roof on four posts over a stone, down on a ledge of its own
static func _low_shrine(s: Draw.Site) -> void:
	var K := s.K; var L := s.long; var y := -3.5; var z := maxf(s.brink(0.45), s.brink(0.6)); var c := Vector3(0.52 * L, y, z + 2.9)
	_shelf(s, 0.14, 0.9, y, y, 5.0, 0, z)
	K.push(c, s.rnd(-0.12, 0.12), 1.0)
	Draw.box(K, Vector3.ZERO, Vector3(3.3, 0.28, 2.7), 0, 0.04, 0.6); Draw.box(K, Vector3(0, 0.0, 1.55), Vector3(1.5, 0.15, 0.6), 0, 0.03, 0.5)
	for q in [[-1.2, -0.9], [1.2, -0.9], [-1.2, 0.9], [1.2, 0.9]]: K.beam(Vector3(q[0], 0.25, q[1]), Vector3(q[0] * 0.95, 1.9, q[1] * 0.95), 0.14, 0.12, 3, 5)
	K.shard(Vector3(0, 1.45, 0), 0.6, 1.3, [[0.0, 0.5], [0.2, 0.85], [1.0, 1.0]], {"n": 7, "jag": 0.05})
	var rings := []; var mids := []      # the roof: its corners swing up
	for q in [[2.95, 0.95, 0.06, 0.0], [2.45, 1.25, 0.62, 0.0], [1.95, 1.75, 1.2, 0.05], [1.72, 2.2, 1.7, 0.28], [1.58, 2.15, 1.65, 0.28]]:
		rings.append([[-1, -1], [0, -1], [1, -1], [1, 0], [1, 1], [0, 1], [-1, 1], [-1, 0]].map(func(e: Array) -> Vector3: return Vector3(e[0] * q[1], q[0] + (q[3] if e[0] != 0 and e[1] != 0 else 0.0) + s.rnd(-0.03, 0.03), e[1] * q[2])))
		mids.append(Vector3(0, q[0], 0))
	K.loft(rings, mids, 11, 0.55, 1.1)
	K.tube([Vector3(-1.15, 3.05, 0), Vector3(0, 2.98, 0), Vector3(1.15, 3.05, 0)], [0.13, 0.15, 0.13], 3, 5, 0.2, 0.8)
	Draw.rope(K, Vector3(-1.2, 1.5, 0.98), Vector3(1.2, 1.5, 0.98), 0.25, 0.08, 4, 5)
	for x in [-0.6, 0.0, 0.6]: Draw.flap(K, Vector3(x - 0.13, 1.28, 1.04), Vector3(x + 0.13, 1.28, 1.04), Vector3(0.03, -0.5, 0.05), 4)
	K.pop()
	_lantern(K, Vector3(c.x + (2.5 if s.chance(0.5) else -2.5), y, z + 4.0), 0.95)
	_low_pine(s, Vector3(0.2 * L, y, z + 1.9), 0.85); s.plant("bush", Vector3(0.84 * L, y, z + 2.2), 1.1)

# a hand of stone, big as a house, holds on to the brink. What it belongs to is down in the mist
static func _stone_hand(s: Draw.Site) -> void:
	var K := s.K; var L := s.long; var cx := 0.47 * L; var z := (s.brink(0.35) + s.brink(0.6)) / 2.0; var ax := Vector3(1, 0, 0)
	var broken := int(s.rnd(0, 4))
	for i in 4:
		var x := cx + (i - 1.5) * 1.16; var u := x / L; var zz := s.brink(u); var f: float = minf([1.05, 1.5, 1.4, 0.95][i], zz - s.rim(u) - 0.35); var w: float = [0.5, 0.56, 0.54, 0.46][i]
		var pts := [Vector3(x * 0.94 + cx * 0.06, -2.5, z + 2.2), Vector3(x, -0.75, zz + 1.45), Vector3(x, 0.42, zz + 0.75), Vector3(x, 0.52, zz + 0.05), Vector3(x + 0.03, 0.28, zz - f * 0.6), Vector3(x + 0.05, 0.02, zz - f)]
		if i == broken: pts = pts.slice(0, 3); _rubble(s, Vector3(x, 0.0, zz - 0.5), 0.35, 1, 0.42)
		_limb(K, pts, ax, [w * 1.05, w * 1.08, w, w * 1.03, w * 0.86, w * 0.6].slice(0, pts.size()), [0.5, 0.46, 0.4, 0.36, 0.32, 0.18].slice(0, pts.size()), 0, 0.7, 0.04)
	_limb(K, [Vector3(cx, -1.5, z + 1.75), Vector3(cx, -2.9, z + 3.1), Vector3(cx + 0.1, -4.4, z + 4.1), Vector3(cx + 0.4, -6.2, z + 4.9), Vector3(cx + 1.0, -13.0, z + 6.4)], ax, [2.25, 2.45, 2.1, 1.5, 1.8], [0.55, 0.75, 0.85, 0.9, 1.2], 0, 0.8, 0.05)
	_limb(K, [Vector3(cx + 1.6, -3.9, z + 3.4), Vector3(cx + 3.0, -3.0, z + 2.7), Vector3(cx + 3.7, -1.7, z + 1.9), Vector3(cx + 3.6, -0.75, z + 0.9)], ax, [0.75, 0.66, 0.55, 0.34], [0.6, 0.55, 0.45, 0.25], 0, 0.7, 0.04)
	s.plant("bush", Vector3(cx - 1.6, -3.0, z + 3.7), 0.75); s.plant("bush", Vector3(cx + 0.9, -4.0, z + 4.6), 0.6)

# ---------- ruins ----------
# the corner of something that was built here: courses of squared stone, half of them gone
static func _old_masonry(s: Draw.Site) -> void:
	var K := s.K; var L := s.long
	for part in [[0.18, 0.5, 5], [0.53, 0.72, 3]]:
		var x0: float = part[0] * L; var x1: float = part[1] * L; var z := s.brink((part[0] + part[1]) / 2.0) + 0.25; var y := 0.0
		for row in part[2]:
			var h := s.rnd(0.62, 0.8); y -= h; var n := maxi(2, roundi((x1 - x0) / 1.25)); var sh: float = 0.5 if row % 2 else 0.0; var step := (x1 - x0) / n
			for k in n:
				if row > 1 and s.chance(0.16 * (row - 1)): continue
				if row == 0 and k == n - 1: continue
				Draw.box(K, Vector3(x0 + (k + 0.5 + sh * 0.5) * step, y, z + 0.1 + row * 0.24 + s.rnd(-0.06, 0.08)), Vector3(step * 0.97, h * 0.97, 1.3), 1 if s.chance(0.3) else 0, 0.05, 0.7, 0.9)
	# a column gone over the side, its foot still in its place
	_along(K, Vector3(0.30 * L, -0.1, s.brink(0.3) - 0.35), Vector3(0.42, -0.30, 1.0))
	_turned(K, Vector3.ZERO, [[4.6, 0.42], [4.55, 0.46], [2.4, 0.5], [2.35, 0.5], [0.4, 0.55], [0.35, 0.78], [0.0, 0.82]], 8, 1, 0.6); K.pop()
	K.shard(s.off(0.86, 1.4, -1.9, 0.6), 1.4, 12.0, Draw.BLOCK, {"n": 6, "tilt": Vector2(-0.2, 0.2)})
	_along(K, s.off(0.84, 1.5, -1.4, 0.6), Vector3(0.8, 0.1, 0.6)); _turned(K, Vector3(0, -0.5, 0), [[1.0, 0.55], [0.0, 0.55]], 8, 1, 0.6); K.pop()
	s.plant("bush", s.off(0.9, 1.0, -1.9, 0.5), 0.85)

# what is left of a row of columns on a terrace below the path; one lies across the end
static func _colonnade(s: Draw.Site) -> void:
	var K := s.K; var L := s.long; var y := -2.7; var z := maxf(s.brink(0.25), s.brink(0.5)); var u1 := 0.70
	_shelf(s, 0.05, u1, y - 0.3, y - 0.3, 3.9, 0, z)
	Draw.box(K, Vector3((0.07 + u1) / 2.0 * L, y - 0.45, z + 2.2), Vector3((u1 - 0.09) * L, 0.45, 2.7), 0, 0.05, 0.8)
	var n := 5; var down := 3 if s.chance(0.5) else 1
	for k in n:
		var x := lerpf(0.12, u1 - 0.05, k / float(n - 1)) * L; var h: float = [2.5, 1.1, 3.1, 0.7, 2.0][k] * s.rnd(0.85, 1.1)
		if k == down: h = 0.45
		_turned(K, Vector3(x, y, z + 2.75), [[h, 0.36], [h * 0.4, 0.42], [0.22, 0.45], [0.2, 0.62], [0.0, 0.65]], 8, 1 if k % 2 else 0, 0.6, 1.0, s.rnd(0, 1))
		if h > 2.4: Draw.box(K, Vector3(x, y + h, z + 2.75), Vector3(1.0, 0.22, 1.0), 0, 0.05, 0.6)
	K.push(Vector3(lerpf(0.12, u1 - 0.05, down / 4.0) * L + 0.5, y + 0.05, z + 2.9), 0.75, 1.0, Vector3(1.42, 0, 0)); _turned(K, Vector3.ZERO, [[3.6, 0.38], [1.9, 0.42], [1.85, 0.42], [0.0, 0.46]], 8, 1, 0.6); K.pop()
	K.shard(s.off(0.86, 2.2, -3.2, 1.0), 1.7, 11.0, Draw.BLOCK, {"n": 6, "tilt": Vector2(-0.15, 0.2)}); _low_pine(s, s.off(0.86, 2.3, -3.3, 1.0), 0.9)
	s.plant("bush", Vector3(0.09 * L, y - 0.3, z + 1.0), 1.0)

# a stream breaks out of the wall and comes down over three steps of rock, each further out, then into the mist
static func _spring(s: Draw.Site) -> void:
	var K := s.K; var L := s.long; var z := maxf(s.brink(0.35), s.brink(0.6)); var w := s.rnd(0.62, 0.8); var x := 0.36 * L
	var mouth := s.brink(0.36) + 0.62; _hole(K, [Vector3(x - w - 0.1, -1.3, mouth + 0.1), Vector3(x - w * 0.6, -0.5, mouth), Vector3(x + w * 0.7, -0.45, mouth), Vector3(x + w + 0.15, -1.3, mouth + 0.1)], Vector3(0, 0.3, 1), 1.0)
	for k in 3:
		var y: float = [-1.35, -2.9, -4.7][k]; var out: float = [2.1, 4.1, 6.2][k]; var u: float = [0.36, 0.47, 0.6][k]; var to: float = [0.42, 0.55, 0.6][k]; var back: float = [mouth - 0.1, z + 2.75, z + 4.8][k]
		_shelf(s, u - 0.17 - 0.02 * k, u + 0.2 + 0.03 * k, y, y, out, 0, z)
		var a := Vector3(u * L, y + 0.06, back); var b := Vector3(to * L, y + 0.05, z + out + 0.24); var ww := w * (1.0 + 0.12 * k); var d := Vector3(ww, 0, 0)      # it runs across the step, and over
		K.quad([a - d * 1.1, a + d * 1.1, b + d, b - d], Vector3.UP, 12, [Vector3.LEFT, Vector3.RIGHT, Vector3.RIGHT, Vector3.LEFT], 0.0, 0.7)
		if k < 2: Draw.falls(K, b - d, b + d, y - [-2.9, -4.7][k], Vector3(0.05 * L, 0, 0.75), 3)
		else: Draw.falls(K, b - d, b + d, 8.0, Vector3(0, 0, 3.2), 5)
		var sd := -1.0 if k == 1 else 1.0; K.shard(b + Vector3(sd * (ww + 0.5), 0.32, -0.5), 0.55, 1.2, Draw.BLOCK, {"n": 5, "tilt": Vector2(0.2, 0.2)})
	K.shard(s.off(0.12, 1.7, -2.6 - s.rnd(0, 0.6), 0.6), 1.4, 11.0, Draw.BLOCK, {"n": 6, "tilt": Vector2(-0.15, 0.2)}); s.plant("bush", s.off(0.12, 1.7, -2.9, 0.6), 1.1)
	_low_pine(s, Vector3(0.79 * L, -4.7, z + 4.0), 0.95)

# a still pool on a ledge, fed from the wall; it runs over on one side. A stone with a rope round it stands by
static func _pool(s: Draw.Site) -> void:
	var K := s.K; var L := s.long; var y := -2.6; var z := maxf(s.brink(0.3), s.brink(0.6)); var c := Vector3(0.46 * L, y, z + 2.9)
	_shelf(s, 0.08, 0.93, y, y, 5.2, 14, z)
	var rim := []; var m := 12
	for i in m: var g := i / float(m) * TAU; rim.append(c + Vector3(cos(g) * 2.7, 0, sin(g) * 1.65) * (1.0 + 0.09 * sin(g * 3.0 + 0.7)) + Vector3(0, 0.07, 0))
	_still(K, rim, 2.6, 0.95)
	for i in m:      # the stones round it, but where the water comes in and goes out
		if i in [2, 3, 8, 9]: continue
		var g := (i + 0.5) / m * TAU; K.shard(c + Vector3(cos(g) * 2.95, s.rnd(0.22, 0.42), sin(g) * 1.9), s.rnd(0.5, 0.72), 0.8, [[0.0, 0.7], [0.3, 1.0], [1.0, 1.05]], {"n": 5, "tilt": Vector2(0, 0.1), "sq": Vector2(1.2, 0.9), "line": 0.4})
	var fx := c.x - 0.5; var fz := s.brink(fx / L)
	Draw.box(K, Vector3(fx + 0.5, -0.95, fz + 0.45), Vector3(1.7, 0.4, 1.3), 0, 0.1, 0.6)
	Draw.falls(K, Vector3(fx, -0.55, fz + 1.1), Vector3(fx + 1.0, -0.55, fz + 1.1), -y - 0.6, Vector3(0, 0, c.z - 1.2 - fz - 1.1), 3)
	var o := c + Vector3(0.7, 0.06, 1.5)
	K.quad([o + Vector3(-0.5, 0, 0), o + Vector3(0.5, 0, 0), o + Vector3(0.5, -0.02, 1.0), o + Vector3(-0.5, -0.02, 1.0)], Vector3.UP, 12, [Vector3.LEFT, Vector3.RIGHT, Vector3.RIGHT, Vector3.LEFT], 0.0, 0.7)
	Draw.falls(K, o + Vector3(-0.5, -0.02, 1.0), o + Vector3(0.5, -0.02, 1.0), 9.0, Vector3(0, 0, 2.6), 4)
	var p := Vector3(0.83 * L, y, z + 2.4); K.shard(p + Vector3(0, 1.75, 0), 0.72, 1.9, [[0.0, 0.45], [0.12, 0.85], [0.6, 1.0], [1.0, 1.05]], {"n": 7, "jag": 0.06, "tilt": Vector2(-0.3, 0.2)})
	_turned(K, p + Vector3(0, 0.95, 0), [[0.2, 0.74], [0.1, 0.86], [0.0, 0.76]], 8, 4, 0.0)
	for k in 3: var g := 0.5 + k * 0.75; var e := p + Vector3(cos(g) * 0.84, 1.0, sin(g) * 0.84); var side := Vector3(-sin(g), 0, cos(g)) * 0.13; Draw.flap(K, e - side, e + side, Vector3(cos(g) * 0.12, -0.55, sin(g) * 0.12), 4)
	s.plant("bush", Vector3(0.14 * L, y, z + 2.0), 1.1)

# old bamboo, thick as a leg, on a ledge over the mist
static func _bamboo_ledge(s: Draw.Site) -> void:
	var K := s.K; var L := s.long; var y := -3.3; var z := maxf(s.brink(0.4), s.brink(0.65)); var n := 9
	_shelf(s, 0.08, 0.95, y + 0.15, y - 0.25, 4.6, 14, z)
	for k in n:
		var u := (k + 0.5) / n; var foot := Vector3(lerpf(0.16, 0.88, u) * L, y - 0.1, z + (2.5 if k % 2 else 3.9) + s.rnd(-0.3, 0.3)); var h := s.rnd(2.5, 3.15)
		var bow := Vector3((u - 0.5) * 2.4 + s.rnd(-0.7, 0.7), 0, s.rnd(-0.5, 0.25)); var at := func(t: float) -> Vector3: return foot + Vector3(0, h * (t - 0.12 * t * t), 0) + bow * t * t
		K.tube([at.call(0.0), at.call(0.35), at.call(0.7), at.call(1.0)], [0.16, 0.145, 0.115, 0.04], 14, 5, 0.35, 0.8)
		for j in 3:      # a spray of three leaves each
			var p: Vector3 = at.call(0.6 + 0.2 * j); var g := s.rnd(0.0, TAU) if j < 2 else atan2(bow.x, bow.z)
			for e in 3:
				var d := Vector3(sin(g + (e - 1) * 0.75), 0, cos(g + (e - 1) * 0.75)); var sd := d.cross(Vector3.UP) * 0.115; var tip := p + d * s.rnd(0.75, 1.1) + Vector3(0, -s.rnd(0.25, 0.55), 0); var m := p.lerp(tip, 0.45) + Vector3(0, 0.16, 0)
				K.quad([p, m + sd, tip, m - sd], Vector3.UP, 14, [d, sd, d, -sd], 0.0, 0.7)
	_leaning(s, "bamboo", Vector3(0.3 * L, y - 0.1, z + 1.7), 0.62, Vector3(-0.1, 0, 0.1)); _leaning(s, "bamboo", Vector3(0.75 * L, y - 0.1, z + 1.6), 0.6, Vector3(0.15, 0, 0.1))
	_rubble(s, Vector3(0.45 * L, y, z + 3.0), 2.4, 2, 0.5)
	K.shard(s.off(0.08, 1.5, -1.7, 0.6), 1.2, 12.0, Draw.BLOCK, {"n": 6, "tilt": Vector2(-0.2, 0.2)})

# split bamboo carries a thread of water down the wall into a stone basin
static func _bamboo_pipes(s: Draw.Site) -> void:
	var K := s.K; var L := s.long; var y := -3.7; var z := maxf(s.brink(0.45), s.brink(0.7))
	_shelf(s, 0.1, 0.92, y, y - 0.2, 4.2, 14, z)
	var runs := [[Vector3(0.24 * L, -0.55, z + 0.9), Vector3(0.62 * L, -1.15, z + 1.7)], [Vector3(0.68 * L, -1.55, z + 1.9), Vector3(0.36 * L, -2.25, z + 2.9)]]
	for q in runs:
		var a: Vector3 = q[0]; var b: Vector3 = q[1]; var d := (b - a).normalized(); var sd := d.cross(Vector3.UP).normalized()
		K.beam(a, b, 0.24, 0.2, 14, 6, 0.0, 0.9)
		for e in [0.0, 0.33, 0.66, 0.97]: var j := a.lerp(b, e); K.beam(j - d * 0.05, j + d * 0.05, 0.28, 0.28, 14, 6, 0.5, 0.8)
		K.quad([a + Vector3(0, 0.23, 0) - sd * 0.12, a + Vector3(0, 0.23, 0) + sd * 0.12, b + Vector3(0, 0.21, 0) + sd * 0.11, b + Vector3(0, 0.21, 0) - sd * 0.11], Vector3.UP, 12, [-sd, sd, sd, -sd], 0.0, 0.4)
		for e in [0.12, 0.84]:      # crossed stakes carry it
			var j := a.lerp(b, e); for k in [-1, 1]: K.beam(Vector3(j.x + k * 0.45, y - 0.1, j.z - k * 0.2), Vector3(j.x - k * 0.28, j.y + 0.35, j.z + k * 0.1), 0.08, 0.07, 3, 4)
		var low := -1.45 if q == runs[0] else y + 0.5; Draw.falls(K, b + d * 0.05 - sd * 0.13, b + d * 0.05 + sd * 0.13, b.y - low, d * 0.35, 2)
	var c: Vector3 = runs[1][1] + Vector3(-0.35, 0, 0.1); _turned(K, Vector3(c.x, y - 0.05, c.z), [[0.62, 0.62], [0.6, 0.86], [0.0, 0.62]], 9, 0, 0.5)
	K.cap(range(9).map(func(i: int) -> Vector3: return Vector3(c.x + cos((i + 0.4) / 9.0 * TAU) * 0.66, y + 0.6, c.z + sin((i + 0.4) / 9.0 * TAU) * 0.66)), Vector3(c.x, y + 0.6, c.z), Vector3.UP, 12, range(9).map(func(i: int) -> Vector3: return Vector3(cos((i + 0.4) / 9.0 * TAU), 0, sin((i + 0.4) / 9.0 * TAU))), 0.0, 0.0)
	_leaning(s, "bamboo", Vector3(0.82 * L, y - 0.15, z + 3.0), 0.72, Vector3(0.12, 0, 0.12)); _leaning(s, "bamboo", Vector3(0.16 * L, y - 0.15, z + 2.4), 0.7, Vector3(-0.1, 0, 0.1))

# fields cut into the slope, one below the other: three steps, water standing in some
static func _terraces(s: Draw.Site) -> void:
	var K := s.K; var L := s.long; var z := maxf(s.brink(0.35), s.brink(0.65)); var dry := 1 + int(s.rnd(0, 2))
	for k in 3:
		var u0: float = [0.12, 0.05, 0.16][k] + s.rnd(-0.02, 0.02); var u1: float = [0.80, 0.90, 0.97][k]; var y: float = [-1.1, -2.3, -3.5][k]; var w: float = [2.0, 4.0, 6.0][k]
		_shelf(s, u0, u1, y, y, w, 14, z)
		if k != dry:      # still water, a hand below the wall round it
			var a := (u0 + 0.05) * L; var b := (u1 - 0.05) * L; var n := 5; var up := []; var low := []
			for i in n + 1: var x := lerpf(a, b, i / float(n)); up.append(Vector3(x, y + 0.05, z + w - 1.75 + s.rnd(-0.08, 0.08))); low.append(Vector3(x, y + 0.05, z + w - 0.5 + s.rnd(-0.12, 0.06)))
			low.reverse(); _still(K, up + low, (b - a) * 0.6, 0.42)
			var g := lerpf(a, b, s.rnd(0.25, 0.75)); var o := z + w + 0.3; K.quad([Vector3(g, y + 0.09, o - 0.9), Vector3(g + 0.6, y + 0.09, o - 0.9), Vector3(g + 0.6, y + 0.05, o), Vector3(g, y + 0.05, o)], Vector3.UP, 12, [Vector3.LEFT, Vector3.RIGHT, Vector3.RIGHT, Vector3.LEFT], 0.0, 0.5)
			Draw.falls(K, Vector3(g, y + 0.05, o), Vector3(g + 0.6, y + 0.05, o), 1.2 if k < 2 else 7.0, Vector3(0, 0, 0.5 if k < 2 else 3.0), 2 + k)
		else: for i in 7: K.shard(Vector3(lerpf(u0 + 0.08, u1 - 0.08, i / 6.0) * L, y + 0.95, z + w - 1.0 + s.rnd(-0.12, 0.12)), 0.52, 1.0, [[0.0, 0.62], [0.32, 0.36], [1.0, 1.0]], {"n": 6, "pal": 11, "line": 0.45, "jag": 0.05})      # sheaves
	_leaning(s, "bamboo", Vector3(0.93 * L, -4.2, z + 4.2), 0.78, Vector3(0.1, 0, 0.1)); _leaning(s, "bamboo", Vector3(0.09 * L, -4.6, z + 5.0), 0.7, Vector3(-0.1, 0, 0.15))

# ---------- bones ----------
# ribs as big as ships' come up out of the mist and hold the cliff
static func _great_ribs(s: Draw.Site) -> void:
	var K := s.K; var L := s.long; var n := 6; var gone := 1 + int(s.rnd(0, 4))
	for k in n:
		var u := lerpf(0.1, 0.9, k / float(n - 1)); var x := u * L; var z := s.brink(u); var big := 1.0 - 0.09 * absf(k - 2.5); var f := s.rnd(-0.2, 0.2)
		var pts := [Vector3(x + 0.9, -12.0, z + 4.4), Vector3(x + 0.5, -7.0, z + 6.0 * big), Vector3(x + 0.2, -3.6, z + 5.8 * big), Vector3(x, -1.0 - (1.0 - big), z + 4.2 * big), Vector3(x - 0.1 + f * 0.5, 0.35 * big, z + 2.1 * big), Vector3(x - 0.1 + f, 0.42, z + 0.5), Vector3(x - 0.1 + f, 0.05, z - 0.25)]
		var ws := [0.55, 0.52, 0.46, 0.42, 0.34, 0.22, 0.05]
		if k == gone: pts = pts.slice(0, 4); ws = ws.slice(0, 4)
		K.tube(pts, ws, 13, 5, 0.35, 1.0)
	for q in [[0.3, 2.0, -3.0, 1.4], [0.72, 1.8, -2.4, 1.3]]: K.shard(s.off(q[0], q[1], q[2] - s.rnd(0, 0.8), 0.8), q[3], 11.0, Draw.BLOCK, {"n": 6, "tilt": Vector2(-0.2, 0.2)})
	if s.chance(0.6): s.plant("bush", s.off(0.72, 1.8, -2.7, 0.8), 1.0)

# the skull of something with horns, on a ledge it did not climb down to
static func _horned_skull(s: Draw.Site) -> void:
	var K := s.K; var L := s.long; var y := -3.3; var z := maxf(s.brink(0.4), s.brink(0.6))
	_shelf(s, 0.1, 0.92, y, y, 5.0, 0, z)
	K.push(Vector3(0.5 * L, y + 0.15, z + 2.2), s.rnd(-0.45, 0.1), 1.45, Vector3(0.12, 0, 0.06))
	var rings := []; var mids := []
	for q in [[-1.25, 0.35, 0.75, 0.2], [-0.95, 0.85, 1.15, 0.0], [-0.3, 1.08, 1.32, 0.0], [0.2, 1.12, 1.18, 0.1], [0.62, 0.66, 0.82, 0.15], [1.45, 0.5, 0.62, 0.12], [2.1, 0.52, 0.48, 0.1], [2.4, 0.26, 0.3, 0.12]]:
		var h: float = q[2] - q[3]; rings.append([[-0.45, 1.0], [0.45, 1.0], [0.92, 0.62], [1.0, 0.25], [0.6, 0.0], [-0.6, 0.0], [-1.0, 0.25], [-0.92, 0.62]].map(func(e: Array) -> Vector3: return Vector3(e[0] * q[1], q[3] + e[1] * h, q[0])))
		mids.append(Vector3(0, (q[2] + q[3]) / 2.0, q[0]))
	K.loft(rings, mids, 13, 0.45, 1.1, false)
	K.cap(rings[-1], mids[-1], Vector3(0, 0, 1), 13, rings[-1].map(func(p: Vector3) -> Vector3: return (p - mids[-1]).normalized()), 0.3)
	for sd in [-1, 1]:
		var i := [1, 2] if sd > 0 else [0, 7]; var a: Vector3 = rings[3][i[0]]; var b: Vector3 = rings[3][i[1]]; var c: Vector3 = rings[4][i[1]]; var d: Vector3 = rings[4][i[0]]
		var e := (a + b + c + d) / 4.0; var out := (c - a).cross(d - b).normalized(); out *= signf(out.dot(Vector3(sd, 1, 0.3))); var eye := []      # the sockets, black
		for p: Vector3 in [a, a.lerp(b, 0.5), b, b.lerp(c, 0.5), c, c.lerp(d, 0.5), d, d.lerp(a, 0.5)]: eye.append(e + (p - e).limit_length(0.36) * 0.95 + out * 0.05)
		_hole(K, eye, out, 0.6)
		K.quad([Vector3(sd * 0.08, 0.60, 1.95), Vector3(sd * 0.30, 0.56, 1.9), Vector3(sd * 0.26, 0.50, 2.22), Vector3(sd * 0.08, 0.50, 2.25)], Vector3.UP, 8, [Vector3.UP, Vector3.UP, Vector3.UP, Vector3.UP], 0.0, 0.3)
		K.tube([Vector3(sd * 0.7, 1.05, -0.45), Vector3(sd * 1.5, 1.45, -0.5), Vector3(sd * 2.25, 1.25, 0.0), Vector3(sd * 2.55, 0.95, 0.85), Vector3(sd * 2.35, 1.0, 1.55)], [0.34, 0.30, 0.22, 0.14, 0.02], 13, 6, 0.4, 1.0)
		for k in 3: K.beam(Vector3(sd * 0.46, 0.2, 1.2 + k * 0.4), Vector3(sd * 0.5, -0.22, 1.24 + k * 0.4), 0.09, 0.02, 13, 4)
	K.pop()
	_rubble(s, Vector3(0.2 * L, y, z + 3.6), 0.8, 2, 0.5); s.plant("bush", Vector3(0.86 * L, y, z + 2.6), 1.1)
	if s.chance(0.6): s.plant("bare", Vector3(0.16 * L, y - 0.2, z + 1.9), 0.72)

# a cave's black mouth on a ledge, a rope ladder down to it, and what is left of its meals
static func _den(s: Draw.Site) -> void:
	var K := s.K; var L := s.long; var y := -3.3; var z := maxf(s.brink(0.4), s.brink(0.6)); var x := 0.5 * L; var o := z + _wall(s, 0.5, -3.0) * 0.6 + 0.7
	_shelf(s, 0.12, 0.93, y, y, o - z + 3.0, 0, z)
	var mouth := []; var stones := []
	for q in [[-1.45, 0.0], [-1.5, 1.1], [-0.95, 1.95], [0.1, 2.3], [1.1, 1.85], [1.5, 0.95], [1.4, 0.0]]: mouth.append(Vector3(x + q[0], y + q[1], o - q[1] * 0.35)); stones.append(Vector3(x + q[0] * 1.32, y + q[1] * 1.12, o - q[1] * 0.35 - 0.2))
	Draw.box(K, Vector3(x, y - 0.2, o - 1.9), Vector3(4.2, 2.3, 2.6), 0, 0.1, 0.5)
	_hole(K, mouth, Vector3(0, 0.3, 1), 1.0)
	for k in stones.size():
		var p: Vector3 = stones[k]; K.shard(p + Vector3(0, 0.35, 0), 0.62 * s.rnd(0.9, 1.2), 0.95 if k > 0 and k < 6 else 1.6, [[0.0, 0.75], [0.3, 1.0], [1.0, 0.85]], {"n": 5, "tilt": Vector2(-0.25 * signf(p.x - x), 0.35), "sq": Vector2(1.0, 0.9)})
	# the ladder
	var a := Vector3(0.24 * L, 0.05, s.brink(0.24) + 0.05); var b := Vector3(0.26 * L, y + 0.15, maxf(a.z + 0.9, o + 0.4)); var sd := Vector3(0.42, 0, 0)
	for e in [-1, 1]:
		K.beam(a + sd * e + Vector3(0, -0.3, -0.35), a + sd * e + Vector3(0.05 * e, 0.75, -0.3), 0.12, 0.1, 3, 4)
		K.tube([a + sd * e + Vector3(0, 0.3, -0.3), a + sd * e + Vector3(0, -0.1, 0.3), a.lerp(b, 0.5) + sd * e + Vector3(0, 0, 0.1), b + sd * e], [0.05, 0.05, 0.05, 0.05], 4, 4, 0.0, 0.6)
	for k in 7: var q := a.lerp(b, (k + 0.7) / 7.4) + Vector3(0, 0, 0.12); var tl := s.rnd(-0.06, 0.06); K.beam(q - sd * 1.25 + Vector3(0, tl, 0), q + sd * 1.25 - Vector3(0, tl, 0), 0.075, 0.075, 3, 4)
	# ribs still standing, a thigh bone, a horn
	for k in 4: var p := Vector3(0.66 * L + k * 0.42, y, o + 1.75 - k * 0.1); var h := 1.5 - 0.2 * absf(k - 1.2); K.tube([p, p + Vector3(0.05, h * 0.65, 0.42), p + Vector3(0.1, h, 0.05), p + Vector3(0.1, h * 0.95, -0.4)], [0.13, 0.12, 0.09, 0.02], 13, 4, 0.2, 0.9)
	var t := Vector3(x - 1.2, y + 0.2, o + 1.9); var e := t + Vector3(1.9, 0.05, 0.45); K.beam(t, e, 0.14, 0.14, 13, 5, 0.2, 0.9)
	for q: Vector3 in [t, e]: for k in [-1, 1]: K.shard(q + Vector3(0, 0.2, 0.15 * k), 0.2, 0.36, [[0.0, 0.6], [0.5, 1.0], [1.0, 0.6]], {"n": 5, "pal": 13, "line": 0.1})
	if s.chance(0.6): s.plant("bush", Vector3(0.87 * L, y, o + 0.6), 1.0)

# ---------- out in the gorge ----------
# rocks standing alone in the mist before the lane, dealt apart from the sections (deal.gd): they grow what the theme grows
static func gorge(theme: String, s: Draw.Site) -> void:
	var c := s.off(0.5, s.rnd(8.5, 14.0), 0, 7.0); var big := s.rnd(0.85, 1.25); var n := 2 + int(s.rnd(0, 3))
	var needles := theme in ["crags", "water"] and s.chance(0.7)
	for k in n:
		var a := s.rnd(-0.6, 0.6) + k * 1.9; var dd := 0.0 if k == 0 else s.rnd(2.4, 4.2) * big
		var p := c + Vector3(cos(a) * dd * 1.4, -s.rnd(1.8, 3.2) - k * s.rnd(0.9, 1.6), sin(a) * dd)
		var rad := (2.1 - k * 0.3) * big * s.rnd(0.85, 1.15)
		s.K.shard(p, rad * (0.8 if needles else 1.0), 16.0 + p.y, Draw.PEAK if needles else Draw.SPIRE, {"n": 6 + int(s.rnd(0, 2)), "tilt": Vector2(s.rnd(-0.35, 0.05), s.rnd(-0.1, 0.25)), "lean": Vector3(s.rnd(-0.08, 0.08), 0, 0.05)})
		if needles: continue
		var on := p + Vector3(s.rnd(-0.3, 0.3), -0.2, 0)
		match theme:
			"bamboo": s.plant("bamboo" if k == 0 else "shoots", on, s.rnd(0.6, 0.75) if k == 0 else 0.9)
			"bones": s.plant("bare", on, s.rnd(0.6, 0.85))
			"ruins":
				if k == 0: s.K.shard(on + Vector3(0, 1.5, 0), 0.62, 1.9, [[0.0, 0.9], [0.06, 1.0], [0.94, 1.05], [1.0, 1.3]], {"n": 8, "tilt": Vector2(0.35, 0.1), "jag": 0.02})
				else: s.plant("bush", on, s.rnd(0.9, 1.3))
			"shrine": s.plant("cedar" if k == 0 else "bush", on, s.rnd(0.5, 0.65) if k == 0 else 1.1)
			_: if k < 2 or s.chance(0.5): s.plant(s.pick(Plants.PINES), on, s.rnd(0.9, 1.3) * big)
