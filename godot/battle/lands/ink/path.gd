# Sections of the path: ink lying on the floor. x from 0 to s.long along the lane, y from -s.hw to s.hw across it, everything inside that.
# Units fight here, most in the middle: there marks are thin and pale. line(), area(), leaf() and stone() see to it, and let a mark fade
# where the section ends, at the path's rim, round the towers and by the base (keep()), so a builder just draws. Bigger marks belong to
# the outer third. clear() asks for room near a tower: a thing half in there is left out. The deal turns a section over now and then, so what lies at y > 0 may lie on either side.
# s.pave(x, y, radius, how thick) shows stones of the paving, which is laid across all sections as one, and over what is drawn here.
extends RefCounted

const Draw := preload("res://godot/battle/lands/ink/kit.gd")

const SECTIONS := {
	"bare": {"len": 7.0, "tags": []},
	"kerb": {"len": 10.0, "tags": []},
	"cracks": {"len": 8.0, "tags": []},
	"ruts": {"len": 12.0, "tags": []},
	"swept": {"len": 11.0, "tags": []},
	"needles": {"len": 8.0, "tags": ["pines"]},
	"roots": {"len": 9.0, "tags": ["pines"]},
	"leaves": {"len": 9.0, "tags": ["bamboo"]},
	"canes": {"len": 8.0, "tags": ["bamboo"]},
	"moss": {"len": 9.0, "tags": ["bamboo", "water"]},
	"road": {"len": 11.0, "tags": ["ruins"]},
	"disc": {"len": 8.0, "tags": ["ruins"]},
	"steps": {"len": 7.0, "tags": ["ruins", "shrine"]},
	"puddles": {"len": 8.0, "tags": ["water"]},
	"stream": {"len": 8.0, "tags": ["water"]},
	"raked": {"len": 11.0, "tags": ["shrine"]},
	"ring": {"len": 10.5, "tags": ["shrine"]},
	"spiral": {"len": 7.5, "tags": ["shrine"]},
	"ribs": {"len": 10.0, "tags": ["bones"]},
	"bones": {"len": 8.0, "tags": ["bones"]},
	"tracks": {"len": 10.0, "tags": ["bones", "pines"]},
	"rift": {"len": 10.0, "tags": ["crags"]},
	"strata": {"len": 9.0, "tags": ["crags"]},
	"planks": {"len": 7.0, "tags": ["crags", "ruins"]},
}

const PALE := "#eee0b8"      # the paper, a wash paler
const SLAB := "#e0cfa6"
const BONE := "#efe5c8"

static func build(id: String, s: Draw.Site) -> void:
	if s.field.split() > 1: s.hw -= 1.1      # a split lane: each row lies between two chasms, or on a lane of its own
	match id:
		"bare": pass
		"kerb": _kerb(s)
		"cracks": for k in 3: crack(s, Vector2(s.rnd(0.1, 0.9) * s.long, s.hw * s.rnd(0.72, 1.0)), s.rnd(3.4, 6.0))
		"ruts": _ruts(s)
		"swept": _swept(s)
		"needles": _needles(s)
		"roots": _roots(s)
		"leaves": _leaves(s)
		"canes": _canes(s)
		"moss": _moss(s)
		"road": _road(s)
		"disc": _disc(s)
		"steps": _steps(s)
		"puddles": _puddles(s)
		"stream": _stream(s)
		"raked": _raked(s)
		"ring": _ring(s)
		"spiral": _spiral(s)
		"ribs": _ribs(s)
		"bones": _bones(s)
		"tracks": _tracks(s)
		"rift": _rift(s)
		"strata": _strata(s)
		"planks": _planks(s)

# ---------- drawing ----------
# how strongly a mark shows at p: 1 in the outer third, half in the middle, nothing at the section's ends, over the rim, by a tower or the base
static func keep(s: Draw.Site, p: Vector2) -> float:
	var y := absf(p.y)
	var k := lerpf(0.5, 1.0, smoothstep(0.34, 0.62, y / s.hw)) * smoothstep(-0.05, 0.4, p.x) * smoothstep(-0.05, 0.4, s.long - p.x) * smoothstep(0.0, 0.25, s.hw + 0.05 - y)
	var q := s.B.at * p; var hl: float = s.field.half_len(); var hw: float = s.field.half_wide()
	if s.hw < hw * 0.9 and s.field.split() < 2: k *= lerpf(0.7, 1.0, smoothstep(0.3, 0.6, absf(q.y) / hw))      # co-op: the sides of an inner row are the fight's middle
	if absf(q.x) > hl - 6.2: k *= smoothstep(5.0, 6.2, Vector2(absf(q.x) - hl, q.y).length())
	if absf(q.y) > hw - 1.3: k *= smoothstep(0.15, 0.5, float(s.field.rim(q.x, -1 if q.y < 0 else 1)) - s.field.apart(q.x) - absf(q.y))
	var b: Rect2 = s.field.base_box
	if b.has_area() and q.x < b.end.x + 3.4: k *= smoothstep(2.4, 3.4, maxf(q.x - b.end.x, maxf(b.position.y - q.y, q.y - b.end.y)))
	return k

# is there room for a thing r across at c, clear of the towers' rings and the base? What stands half in there is left out, not cut
static func clear(s: Draw.Site, c: Vector2, r: float) -> bool:
	var q := s.B.at * c; var b: Rect2 = s.field.base_box
	return Vector2(absf(q.x) - float(s.field.half_len()), q.y).length() > 5.4 + r and not (b.has_area() and b.grow(2.6 + r).has_point(q))

# a stroke like Brush.stroke, each point as strong and as wide as keep() lets it be. thin: how wide it is at its ends (0: runs out)
static func line(s: Draw.Site, p: Array, w: float, col: Color, dry := 0.0, press := 0.35, thin := 0.12) -> void:
	var B := s.B; var n := p.size(); var ks := []; var most := 0.0
	for q in p: ks.append(keep(s, q)); most = maxf(most, ks[-1])
	if n < 2 or most < 0.03: return
	var sd: float = s.r.call(); var ln := 0.0; var L := 0.0
	var g: Array = p.map(func(q): return B.at * q)
	for i in n - 1: L += g[i].distance_to(g[i + 1])
	for i in n:
		var t: Vector2 = (g[mini(i + 1, n - 1)] - g[maxi(i - 1, 0)]).normalized(); var o := Vector2(-t.y, t.x)
		if i: ln += g[i].distance_to(g[i - 1])
		var u := ln / maxf(L, 0.001); var q := u / press if u < press else (1.0 - u) / (1.0 - press); var k: float = ks[i]
		var ww: float = w * (thin + (1.0 - thin) * pow(clampf(q, 0, 1), 0.55)) * s.rnd(0.85, 1.15) * lerpf(0.55, 1.0, k)
		var b := B.v.size(); var c := Color(col, col.a * k)
		for e in [-1, 1]:
			var z: Vector2 = g[i] + o * ww * e
			B.v.append(Vector3(z.x, 0, z.y)); B.c.append(c); B.uv.append(Vector2(e, ln)); B.uv2.append(Vector2(dry, sd))
		if i: B.ind.append_array([b - 2, b, b - 1, b, b + 1, b - 1])

# a flat patch: the corners go round its middle
static func area(s: Draw.Site, p: Array, col: Color, dry := 0.0) -> void:
	var B := s.B; var m := Vector2.ZERO; var sd: float = s.r.call()
	for q in p: m += q
	m /= p.size(); var b := B.v.size(); var n := p.size()
	for i in n + 1:
		var q: Vector2 = m if i == 0 else p[i - 1]; var g := B.at * q
		B.v.append(Vector3(g.x, 0, g.y)); B.c.append(Color(col, col.a * keep(s, q))); B.uv.append(Vector2(0.6 if i else 0.0, m.distance_to(q))); B.uv2.append(Vector2(dry, sd))
	for i in n: B.ind.append_array([b, b + 1 + i, b + 1 + (i + 1) % n])

# a band between two lines of points. run_out: it fades toward the lane's sides
static func strip(s: Draw.Site, a: Array, b: Array, col: Color, run_out := false) -> void:
	var B := s.B; var i := B.v.size()
	for k in a.size():
		for q in [a[k], b[k]]:
			var g: Vector2 = B.at * (q as Vector2)
			B.v.append(Vector3(g.x, 0, g.y)); B.c.append(Color(col, col.a * keep(s, q) * (smoothstep(0.0, 1.5, s.hw - absf(q.y)) if run_out else 1.0))); B.uv.append(Vector2.ZERO); B.uv2.append(Vector2.ZERO)
		if k: B.ind.append_array([i + k * 2 - 2, i + k * 2, i + k * 2 - 1, i + k * 2, i + k * 2 + 1, i + k * 2 - 1])

# a thin wash over most of the section in its theme's colour: what tells one battlefield's floor from another's at a glance
static func veil(s: Draw.Site, hex: String, a: float) -> void:
	var p := []; var f := s.rnd(0, TAU); var g := s.rnd(0, TAU)
	for k in 30:
		var q := Vector2.from_angle(k / 30.0 * TAU); var w := 0.86 + 0.13 * sin(k * 0.84 + f) + 0.09 * sin(k * 1.68 + g)
		p.append(Vector2(s.long * (0.5 + 0.5 * signf(q.x) * pow(absf(q.x), 0.7) * minf(w + 0.1, 1.0)), s.hw * 0.95 * minf(w, 1.0) * signf(q.y) * pow(absf(q.y), 0.6)))
	area(s, p, Draw.ink(a, hex))

# one touch of the brush from a to b: two triangles
static func leaf(s: Draw.Site, a: Vector2, b: Vector2, w: float, col: Color, fat := 0.4) -> void:
	var B := s.B; var m := a.lerp(b, fat); var o := (b - a).orthogonal().normalized() * w; var i := B.v.size(); var c := Color(col, col.a * keep(s, m))
	if c.a < 0.03: return
	for q in [[a, 0.0], [m + o, 0.9], [b, 0.0], [m - o, -0.9]]:
		var g: Vector2 = B.at * (q[0] as Vector2)
		B.v.append(Vector3(g.x, 0, g.y)); B.c.append(c); B.uv.append(Vector2(q[1], 0)); B.uv2.append(Vector2.ZERO)
	B.ind.append_array([i, i + 1, i + 2, i, i + 2, i + 3])

static func bend(p: Array, times := 2) -> Array:
	for t in times:
		var q := [p[0]]
		for i in p.size() - 1: q.append(p[i].lerp(p[i + 1], 0.25)); q.append(p[i].lerp(p[i + 1], 0.75))
		q.append(p[-1]); p = q
	return p

# n points round c, uneven by rough
static func blob(s: Draw.Site, c: Vector2, rx: float, ry: float, n: int, rough := 0.1, turn := 0.0) -> Array:
	var out := []; var a0 := s.rnd(0, TAU)
	for i in n:
		var a := a0 + (i + s.rnd(-0.2, 0.2) * minf(1.0, rough * 5.0)) / n * TAU
		out.append(c + (Vector2(cos(a) * rx, sin(a) * ry) * s.rnd(1.0 - rough, 1.0 + rough)).rotated(turn))
	return out

static func middle(p: Array) -> Vector2:
	var m := Vector2.ZERO
	for q in p: m += q
	return m / p.size()

# its outline, closed
static func loop(p: Array) -> Array: return p + [p[0]]

# the part of an outline that looks away from the sun (the lower right on screen), pressed harder
static func low(s: Draw.Site, p: Array, w: float, col: Color) -> void:
	var m := Vector2.ZERO; var got := []
	for q in p: m += q
	m /= p.size()
	for q in p:
		var u: Vector2 = s.B.at.basis_xform(q - m)
		if u.x * 0.8 + u.y * 0.55 > 0.1 * u.length(): got.append([(q - m).angle_to(s.B.at.basis_xform_inv(Vector2(0.8, 0.55))), q])
	got.sort_custom(func(a, b): return a[0] < b[0])
	if got.size() > 1: line(s, got.map(func(a): return a[1]), w, col, 0.0, 0.5)

# a flat stone let into the floor
static func stone(s: Draw.Site, p: Array, col: Color, w := 0.03) -> void:
	if not clear(s, middle(p), 0.3): return
	area(s, p, col); line(s, loop(p), w, Draw.ink(0.7, Draw.BROWN), 0.0, 0.5, 0.6); low(s, p, w * 1.9, Draw.ink(0.85, Draw.BROWN))

# ---------- sections that fit anywhere ----------
# old paving along one side
static func _kerb(s: Draw.Site) -> void:
	for k in 4: s.pave((k + 0.5) / 4.0 * s.long, s.hw * s.rnd(0.72, 0.95), s.rnd(1.8, 3.0), s.rnd(0.5, 1.0))

# a crack from a, first toward dir
static func crack(s: Draw.Site, a: Vector2, dir_a: float, w := 0.045, many := 5) -> void:
	var dir := Vector2.from_angle(dir_a); var p := [a]
	for k in many + int(s.rnd(0, 4)):
		dir = dir.rotated(s.rnd(-0.75, 0.75)); a += dir * s.rnd(0.25, 0.6)
		if absf(a.y) > s.hw: break
		p.append(a)
	if p.size() < 3: return
	p = bend(p, 1)
	line(s, p, w, Draw.ink(0.8, Draw.BROWN), 0.0, 0.12)
	var o: Vector2 = p[p.size() / 2]; var u: Vector2 = (o - p[p.size() / 2 - 1]).normalized()
	line(s, bend([o, o + u.rotated(0.9) * 0.4, o + u.rotated(0.5) * 0.95], 1), w * 0.6, Draw.ink(0.7, Draw.BROWN), 0.0, 0.05)

# the ruts of carts that kept to one side, trailing off at both ends
static func _ruts(s: Draw.Site) -> void:
	var y0 := s.hw * s.rnd(0.50, 0.58); var f := s.rnd(0, TAU); var bow := s.rnd(-0.6, 0.6)
	for go in 2:
		for w in 2:
			var a := s.rnd(0.02, 0.10) + go * 0.1; var b := s.rnd(0.90, 0.98) - go * 0.15; var p := []
			for k in 15:
				var u := lerpf(a, b, k / 14.0)
				p.append(Vector2(u * s.long, y0 + w * 1.7 + go * (0.5 - 1.3 * u) + bow * sin(u * PI) + 0.14 * sin(u * 7.0 + f)))
			line(s, p, 0.26 - 0.10 * go, Draw.ink(0.75, "#a58d60"), 0.0, 0.5, 0.0)
			line(s, p.slice(1, 14).map(func(q): return q + Vector2(0, -0.17 + 0.05 * go)), 0.075 - 0.025 * go, Draw.ink(0.85, Draw.BROWN), 0.14, s.rnd(0.3, 0.7), 0.0)
			if go == 0: line(s, p.slice(2, 13).map(func(q): return q + Vector2(0, 0.27)), 0.06, Draw.ink(0.8, PALE), 0.0, 0.5, 0.0)
	for k in 4: var q := s.rnd(0.10, 0.2); stone(s, blob(s, Vector2(s.long * s.rnd(0.1, 0.9), y0 + s.pick([-0.55, 0.85, 2.3]) + s.rnd(-0.15, 0.15)), q * 1.3, q, 5, 0.2), Draw.ink(0.95, SLAB), 0.03)

# dust the wind has drawn over the stone in long pale sweeps
static func _swept(s: Draw.Site) -> void:
	var f := s.rnd(0, TAU); var bow := s.rnd(0.5, 1.0) * (1.0 if s.chance(0.5) else -1.0)
	for k in 7:
		var y := s.hw * lerpf(-0.82, 0.82, (k + s.rnd(0.25, 0.75)) / 7.0); var a := s.rnd(0.03, 0.3); var b := minf(a + s.rnd(0.5, 0.8), 0.97); var p := []
		for i in 11: var u := lerpf(a, b, i / 10.0); p.append(Vector2(u * s.long, clampf(y + bow * sin(u * PI * 1.3 + 0.3) + 0.12 * sin(u * 8.0 + f + k), -s.hw * 0.95, s.hw * 0.95)))
		line(s, p, s.rnd(0.35, 0.62), Draw.ink(0.7, PALE), 0.2, s.rnd(0.15, 0.4), 0.05)
		var e := s.rnd(0.35, 0.5); line(s, p.slice(1, 10).map(func(q): return q + s.B.at.basis_xform_inv(Vector2(0, e))), 0.04, Draw.ink(0.6, Draw.BROWN), 0.12, s.rnd(0.3, 0.6), 0.0)

# needles and ochre dust the wind has swept into drifts
static func _needles(s: Draw.Site) -> void:
	veil(s, "#b5863c", 0.26)
	for d in 4:
		var c := Vector2(s.long * [0.27, 0.66, 0.42, 0.8][d], s.hw * ([0.62, 0.80, -0.78, -0.62][d] + s.rnd(-0.05, 0.05))); var ln := s.rnd(1.5, 2.3); var bow: float = s.rnd(0.25, 0.6) * s.pick([-1, 1]); var p := []
		for k in 9: var u := k / 4.0 - 1.0; p.append(c + Vector2(u * ln, bow * (1.0 - u * u) + 0.1 * u))
		line(s, p, 0.5, Draw.ink(0.6, "#b88c48"), 0.0, 0.3, 0.05)
		for k in 19: _pair(s, p[int(s.rnd(0, 8.99))] + Vector2(s.rnd(-0.5, 0.4), s.rnd(-0.6, 0.6)), 1.0)
	for k in 14: _pair(s, Vector2(s.rnd(0.08, 0.92) * s.long, s.rnd(-0.6, 0.6) * s.hw), 0.9)

# two needles that grew together
static func _pair(s: Draw.Site, a: Vector2, k: float) -> void:
	var u := Vector2.from_angle(s.rnd(-0.8, 0.8)) * s.rnd(0.45, 0.75); var c := Draw.ink(k, s.pick(["#5c3f1d", "#8a5a1f", "#33261a"]))
	for i in 2: leaf(s, a, a + u.rotated(i * 0.32), 0.042, c, 0.3)

# a long root that surfaces along one side and goes under again, smaller ones leaving it
static func _roots(s: Draw.Site) -> void:
	veil(s, "#b5863c", 0.18)
	for j in 2:
		var p := []; var n := 15 if j == 0 else 9; var f := s.rnd(0, TAU); var a := 0.06 if j == 0 else s.rnd(0.1, 0.4); var b := 0.94 if j == 0 else a + 0.5; var w := s.rnd(0.20, 0.25) - 0.06 * j
		for k in n + 1: var u := lerpf(a, b, k / float(n)); p.append(Vector2(u * s.long, (s.hw * (0.76 if j == 0 else -0.78)) + 0.42 * sin(u * 8.0 + f) + 0.16 * sin(u * 19.0 + f * 2.0) + s.rnd(-0.06, 0.06)))
		var go := []; var i := 0
		while i < n - 2: var e := mini(i + 6 + int(s.rnd(0, 3)), n); go.append(p.slice(i, e + 1)); i = e
		for q in go:
			for k in 2:
				var c := [q[1 + int(s.rnd(0, q.size() - 2.01))]]; var side := (-1.0 if k == 0 or s.chance(0.5) else 0.6) * (1.0 if j == 0 else -1.0); var way := s.rnd(0.35, 0.75)
				for step in 4: c.append(c[-1] + Vector2.from_angle(side * way + s.rnd(-0.55, 0.55)) * s.rnd(0.45, 0.7)); way *= 0.8
				_root(s, c, w * 0.42, 0.02)
		for q in go: _root(s, bend(q, 1), w, 0.4)
	for k in 14: _pair(s, Vector2(s.rnd(0.08, 0.92) * s.long, s.rnd(-0.9, 0.9) * s.hw), 0.95)

static func _root(s: Draw.Site, p: Array, w: float, press: float) -> void:
	if not clear(s, p[0], 0.2) or not clear(s, p[-1], 0.2): return
	line(s, p, w + 0.07, Draw.ink(1.0), 0.0, press, 0.0); line(s, p, w, Draw.ink(1.0, "#a08058"), 0.0, press, 0.0)
	if w > 0.13: line(s, p.map(func(q): return q + s.B.at.basis_xform_inv(Vector2(0.4, 0.4)) * w), w * 0.4, Draw.ink(1.0, "#59442f"), 0.0, press, 0.0)

# sprays of long leaves as a brush paints them, and the pale shadows of canes across the lane
static func _leaves(s: Draw.Site) -> void:
	veil(s, "#8d9a6c", 0.34)
	for k in 3:
		var x := s.long * (0.16 + 0.25 * k) + s.rnd(-0.4, 0.4); var w := s.rnd(0.13, 0.22); var a := Vector2(x, -s.hw); var b := Vector2(x + s.rnd(1.6, 2.4), s.hw); var u := 0.0
		while u < 0.98:
			var e := minf(u + s.rnd(0.12, 0.18), 1.0)
			line(s, [a.lerp(b, u + 0.006), a.lerp(b, (u + e) / 2), a.lerp(b, e - 0.006)], w, Draw.ink(0.5, "#98936a"), 0.0, 0.5, 0.9)
			u = e
	for k in 9: _spray(s, Vector2(s.long * (k + s.rnd(0.3, 0.7)) / 9.0, (1.0 if k % 3 else -1.0) * s.hw * s.rnd(0.62, 0.84)), s.rnd(0, TAU), 1.0)
	for k in 6: _spray(s, Vector2(s.long * (k + s.rnd(0.2, 0.8)) / 6.0, s.hw * s.rnd(-0.5, 0.5)), s.rnd(0, TAU), 0.0)

static func _spray(s: Draw.Site, a: Vector2, dir: float, big: float) -> void:
	var c := Draw.ink(0.95, s.pick([Draw.INK, "#35443a", "#5f7052", "#a07f3c"] if big > 0.0 else ["#6f7d55", "#a98a48"]))
	for i in (3 + int(s.rnd(0, 2.4)) if big > 0.0 else 1 + int(s.chance(0.5))):
		var u := Vector2.from_angle(dir + (i - 1.5) * 0.42 + s.rnd(-0.12, 0.12)) * s.rnd(0.65, 1.05) * (1.0 + 0.25 * big)
		leaf(s, a + u * 0.1, a + u, 0.075 + 0.025 * big, c, 0.3)

# cut canes lying along one side
static func _canes(s: Draw.Site) -> void:
	veil(s, "#8d9a6c", 0.28)
	for k in 5:
		var ln := s.rnd(3.2, 4.8); var m := Vector2(s.long * s.rnd(0.4, 0.6), s.hw * (0.55 + 0.085 * k)); var u := Vector2.from_angle(s.rnd(-0.12, 0.12) if k != 3 else s.pick([-1, 1]) * s.rnd(0.35, 0.5)) * ln / 2
		_cane(s, m - u, m + u, s.rnd(0.12, 0.16), s.pick(["#a9ab77", "#cdb16c", "#8b9a6b"]))
	for k in 5: _spray(s, Vector2(s.long * s.rnd(0.1, 0.9), s.hw * s.rnd(0.45, 0.85)), s.rnd(0, TAU), 1.0)
	for k in 5: _spray(s, Vector2(s.long * s.rnd(0.1, 0.9), -s.hw * s.rnd(0.0, 0.85)), s.rnd(0, TAU), 0.0)

static func _cane(s: Draw.Site, a: Vector2, b: Vector2, w: float, hex: String) -> void:
	if not clear(s, a, 0.3) or not clear(s, b, 0.3): return
	var o := (b - a).orthogonal().normalized(); var ln := a.distance_to(b); var dn := s.B.at.basis_xform_inv(Vector2(0.4, 0.5)) * w; var all := [a, a.lerp(b, 0.5), b]
	line(s, all, w + 0.06, Draw.ink(1.0), 0.0, 0.5, 0.95); line(s, all, w, Draw.ink(1.0, hex), 0.0, 0.5, 0.95); line(s, all.map(func(q): return q + dn), w * 0.4, Draw.ink(0.6, "#4b5136"), 0.0, 0.5, 0.95)
	var x := s.rnd(0.3, 0.7)
	while x < ln - 0.2:
		var q := a.lerp(b, x / ln); line(s, [q - o * w * 1.55, q + o * w * 1.55], 0.045, Draw.ink(1.0), 0.0, 0.5, 1.0); x += s.rnd(0.6, 0.9)

# moss in cushions along one side, islands of it ahead
static func _moss(s: Draw.Site) -> void:
	veil(s, "#8d9a7c", 0.3)
	var pads := []; var dn := s.B.at.basis_xform_inv(Vector2(0.05, 0.08))
	for k in 9:
		var c := Vector2(s.long * (0.19 + 0.09 * k + s.rnd(-0.03, 0.03)), s.hw * (0.80 - (0.2 if k % 3 == 1 else 0.0) - s.rnd(0.0, 0.08))); var q := s.rnd(0.55, 0.95)
		if k > 6: c = Vector2(s.long * s.rnd(0.15, 0.85), s.hw * (0.38 if k == 7 else -0.76)); q *= 0.6
		var p := []; var f := s.rnd(0, TAU); var m := 14
		for i in m: var a := i / float(m) * TAU; p.append(c + Vector2(cos(a) * 1.35, sin(a) * 0.72) * q * (0.86 + 0.24 * absf(sin(a * 2.5 + f)) + s.rnd(0.0, 0.08)))
		if clear(s, c, q): pads.append(p)
	for p in pads: var m := middle(p); area(s, p.map(func(q): return q + (q - m).normalized() * 0.055 + dn), Draw.ink(1.0, "#26332d"))
	for p in pads: area(s, p, Draw.ink(1.0, "#6c7f64"))
	for p in pads: var m := middle(p); area(s, p.map(func(q): return m + (q - m) * 0.9 - dn * 1.3), Draw.ink(1.0, "#9aa57e"))
	for k in (34 if pads.size() else 0):
		var p: Array = pads[k % pads.size()]; var a: Vector2 = middle(p).lerp(p[int(s.rnd(0, 13.99))], s.rnd(0.1, 0.85)); leaf(s, a, a + s.B.at.basis_xform_inv(Vector2(s.rnd(-0.12, 0.12), -s.rnd(0.16, 0.3))), 0.045, Draw.ink(0.9, "#3a4a3e"), 0.2)

# a paved road between two rows of border stones
static func _road(s: Draw.Site) -> void:
	veil(s, "#c6bfa8", 0.4)
	for k in 5:
		var x := (k + 0.5) / 5.0 * s.long
		for sd in [-1, 1]: s.pave(x, sd * s.hw * 0.42, 1.75, s.rnd(0.7, 1.0))
		s.pave(x, 0.0, 1.3, 0.4)
	for sd in [-1, 1]:
		var x := 0.6
		while x < s.long - 1.5:
			var ln := s.rnd(1.4, 2.1)
			if s.chance(0.85):
				var m := Vector2(x + ln / 2, sd * s.hw * 0.885 + s.rnd(-0.07, 0.07)); var t := s.rnd(-0.06, 0.06); var p := []
				for q in [[-1, -0.7], [-0.86, -1], [0.88, -1], [1, -0.6], [1, 0.7], [0.85, 1], [-0.9, 1], [-1, 0.6]]: p.append(m + Vector2(q[0] * ln * 0.46, q[1] * 0.34).rotated(t))
				stone(s, p, Draw.ink(1.0, s.pick(["#d5cdb6", "#bcb8a6", "#a5a89d"])), 0.045)
			x += ln

# a great round slab, cracked through, a piece of it gone
static func _disc(s: Draw.Site) -> void:
	veil(s, "#c6bfa8", 0.36)
	var c := Vector2(s.long * 0.5, s.hw * 0.51); var R := minf(s.hw * 0.46, s.long * 0.4); var gone := s.rnd(0.6, 2.2); var gap := s.rnd(0.32, 0.46); var a0 := gone + gap; var n := 26
	if not clear(s, c, R): return
	var arc := func(r: float) -> Array:
		return range(n + 1).map(func(k): return c + Vector2.from_angle(a0 + (TAU - gap * 2.0) * k / n) * r * (1.0 + 0.012 * sin(k * 1.9)))
	var out: Array = arc.call(R); var bite := [[-0.75, 0.88], [-0.6, 0.66], [-0.15, 0.73], [0.05, 0.54], [0.45, 0.62], [0.7, 0.86]].map(func(q): return c + Vector2.from_angle(gone + gap * q[0]) * R * q[1])
	area(s, out + bite, Draw.ink(0.95, "#cfc9b6")); strip(s, arc.call(R * 0.80), arc.call(R * 0.62), Draw.ink(0.8, "#a9aba0"))
	line(s, loop(out + bite), 0.075, Draw.ink(0.95), 0.0, 0.5, 0.6); low(s, out, 0.14, Draw.ink(1.0))
	line(s, arc.call(R * 0.80).slice(1, n), 0.045, Draw.ink(0.8, Draw.BROWN), 0.0, 0.5, 0.4); line(s, arc.call(R * 0.62).slice(1, n), 0.045, Draw.ink(0.8, Draw.BROWN), 0.0, 0.5, 0.4)
	for k in 7:
		var u := Vector2.from_angle(a0 + (TAU - gap * 2.0) * (k + s.rnd(0.2, 0.8)) / 7.0); line(s, [c + u * R * 0.63, c + u.rotated(0.04) * R * 0.98], 0.04, Draw.ink(0.8, Draw.BROWN), 0.0, 0.5, 0.8)
	for k in 2: crack(s, c + Vector2.from_angle(gone) * R * 0.52, gone + PI + (k - 0.5) * 1.3, 0.07, 6)
	for k in 5:
		var q := c + Vector2.from_angle(gone + s.rnd(-0.35, 0.35)) * R * s.rnd(0.78, 1.1); stone(s, blob(s, q, s.rnd(0.18, 0.34), s.rnd(0.14, 0.22), 5, 0.2, s.rnd(0, 3)), Draw.ink(1.0, "#cfc9b6"), 0.035)

# low steps across the lane, long stones hollowed by feet where most walk
static func _steps(s: Draw.Site) -> void:
	var worn := s.rnd(0.15, 0.3)
	var edge := func(x: float, v: float) -> float: return x + worn * exp(-v * v * 6.0) + 0.05 * sin(v * 9.0 + x)
	for j in 3:
		var x := s.long * (0.24 + 0.25 * j); var v := -0.96 + s.rnd(0.0, 0.05); var shade := []
		for k in 13: var q := k / 6.0 - 1.0; shade.append(Vector2(edge.call(x, q) + 0.2, q * s.hw * 0.97))
		line(s, shade, 0.24, Draw.ink(0.4, "#a58d60"), 0.0, 0.5, 0.9)
		while v < 0.93:
			var e := minf(v + s.rnd(0.24, 0.36), 0.97); var g := 0.006; var w := s.rnd(0.78, 0.9); var a: float = edge.call(x, v + g); var m := (v + e) / 2.0; var b: float = edge.call(x, e - g)
			var p := [Vector2(a, (v + g) * s.hw), Vector2(edge.call(x, m), m * s.hw), Vector2(b, (e - g) * s.hw), Vector2(b - w, (e - g) * s.hw), Vector2(a - w, (v + g) * s.hw)]
			if clear(s, p[1], 0.7) and not s.chance(0.14): area(s, p, Draw.ink(0.75, s.pick(["#e6d8b2", "#dfcda2", "#d6c598"]))); line(s, [p[2], p[3], p[4]], 0.025, Draw.ink(0.45, Draw.BROWN), 0.0, 0.5, 0.6); line(s, [p[0], p[1], p[2]], 0.055, Draw.ink(0.8, Draw.BROWN), 0.0, s.rnd(0.3, 0.7), 0.5)
			v = e

# ---------- water ----------
# rain that stayed: a pale rim, a dark bank, one glint
static func _puddles(s: Draw.Site) -> void:
	veil(s, "#8f9f94", 0.4)
	for q in [[0.27, 0.76, 1.0], [0.68, 0.66, 0.75], [0.52, -0.78, 0.8], [0.45, 0.88, 0.4], [0.85, 0.86, 0.45]]:
		var k: float = q[2] * s.rnd(0.85, 1.15); _pool(s, Vector2(s.long * (q[0] + s.rnd(-0.06, 0.06)), s.hw * (q[1] as float)), 1.35 * k, 0.72 * k)

static func _pool(s: Draw.Site, c: Vector2, rx: float, ry: float) -> void:
	if not clear(s, c, rx): return
	var p := []; var f := s.rnd(0, TAU); var m := 18
	for k in m:
		var a := k / float(m) * TAU; p.append(c + Vector2(cos(a) * rx, sin(a) * ry) * (1.0 + 0.13 * sin(a * 2.0 + f) + 0.10 * sin(a * 3.0 + f * 1.7)))
	area(s, p.map(func(q): return c + (q - c) * 1.0 + (q - c).normalized() * 0.13), Draw.ink(0.85, "#efe4c4")); area(s, p, Draw.ink(0.95, "#8ba6a5"))
	area(s, p.map(func(q): return c + (q - c) * 0.62 + Vector2(0.1, 0.05)), Draw.ink(0.7, "#6d8b8d"))
	var up := s.B.at.basis_xform_inv(Vector2(0, -1)); var bank := []; var i0 := 0
	for k in m: if (p[k] - c).angle_to(up) > -1.35 and (p[(k + m - 1) % m] - c).angle_to(up) <= -1.35 or (p[k] - c).angle_to(up) < 1.35 and (p[(k + m - 1) % m] - c).angle_to(up) >= 1.35: i0 = k
	for k in 8: bank.append(p[(i0 + k) % m])
	line(s, bank, 0.06, Draw.ink(0.9), 0.0, 0.4, 0.05)
	line(s, [c + Vector2(-0.45 * rx, 0.12 * ry), c + Vector2(-0.1 * rx, 0.2 * ry), c + Vector2(0.3 * rx, 0.1 * ry)], 0.055, Draw.ink(0.95, "#f4eeda"), 0.0, 0.5, 0.0)

# a dry stream bed across the lane, its stones worn flat
static func _stream(s: Draw.Site) -> void:
	veil(s, "#8f9f94", 0.3)
	var f := s.rnd(0, TAU); var half := s.long * 0.225; var n := 18
	var mid := func(v: float) -> float: return s.long * 0.5 + s.long * 0.12 * sin(v * 2.6 + f)
	var edge := func(v: float, e: int, k: float) -> Vector2: return Vector2(mid.call(v) + e * half * k * (1.0 + 0.20 * sin(v * 5.0 + f * e) + 0.09 * sin(v * 13.0 + f)), v * s.hw * 0.98)
	var rows := []
	for k in [1.0, 0.62]:
		var b := [[], []]
		for i in n + 1: for e in 2: b[e].append(edge.call(i / float(n) * 2.0 - 1.0, e * 2 - 1, k))
		rows.append(b)
	strip(s, rows[0][0], rows[0][1], Draw.ink(0.9, "#b9ab84"), true); strip(s, rows[1][0], rows[1][1], Draw.ink(0.85, "#97a095"), true)
	for e in 2:
		for q in [[0, 7], [6, 13], [12, 19]]: line(s, rows[0][e].slice(q[0], q[1]), 0.10 if (e == 0) == (s.B.at.x.x > 0) else 0.05, Draw.ink(0.95), 0.0, s.rnd(0.3, 0.7), 0.1)
	for k in 5:      # where water ran last
		var v := -0.9 + 0.36 * k + s.rnd(-0.05, 0.05); var o := s.rnd(-0.3, 0.3); var p := []
		for i in 5: var w := v + i * 0.07; p.append(Vector2(mid.call(w) + o * half, w * s.hw))
		line(s, p, 0.04, Draw.ink(0.7, "#eef0e0"), 0.0, 0.5, 0.0)
	for k in 9:
		var v := s.rnd(0.45, 0.93) * (1 if k % 2 else -1); var q := s.rnd(0.18, 0.40)
		stone(s, blob(s, Vector2(mid.call(v) + s.rnd(-0.9, 0.9) * half, v * s.hw), q * 1.2, q * 0.8, 6, 0.14, s.rnd(0, 3)), Draw.ink(1.0, s.pick(["#d6d0ba", "#a3aca2", "#c8bd9c"])), 0.04)
	for k in 3: stone(s, blob(s, Vector2(mid.call(0.0) + (k - 1) * half * 0.85, s.hw * s.rnd(-0.07, 0.07)), 0.55, 0.48, 7, 0.1), Draw.ink(1.0, "#ddd2b3"), 0.045)

# raked gravel: lines that part round two set stones
static func _raked(s: Draw.Site) -> void:
	var rocks := [[Vector2(s.long * s.rnd(0.27, 0.33), s.hw * 0.63), s.rnd(0.60, 0.72)], [Vector2(s.long * s.rnd(0.66, 0.73), s.hw * 0.52), s.rnd(0.42, 0.52)]]
	if not clear(s, rocks[0][0], 2.2) or not clear(s, rocks[1][0], 2.2): return
	var top := []; var under := []; var n := 9; var h := s.hw * 0.084
	for k in 17: var u := k / 16.0; var e := 1.0 - pow(absf(u * 2.0 - 1.0), 5.0); var x := lerpf(0.02, 0.98, u) * s.long; top.append(Vector2(x, s.hw * (0.57 - 0.39 * e + s.rnd(-0.03, 0.03)))); under.append(Vector2(x, s.hw * (0.57 + 0.39 * e + s.rnd(-0.02, 0.02))))
	strip(s, top, under, Draw.ink(0.7, "#e2dcc8"))
	for j in n:
		var y := s.hw * 0.57 + (j - (n - 1) / 2.0) * h; var p := []; var a := s.rnd(0.05, 0.09); var b := s.rnd(0.91, 0.95)
		for k in 19:
			var q := Vector2(lerpf(a, b, k / 18.0) * s.long, y)
			for r in rocks:
				var d: Vector2 = q - r[0]; var g: float = r[1] * 1.25 * exp(-d.x * d.x / (r[1] * r[1] * 3.0)); var far := smoothstep(2.6, 0.6, absf(d.y)); q.y = r[0].y + signf(d.y + 0.001) * lerpf(absf(d.y), sqrt(d.y * d.y + g * g), far)
			p.append(q)
		line(s, p, 0.055, Draw.ink(0.9, "#8b8674"), 0.0, 0.5, 0.4)
	for r in rocks:
		line(s, loop(blob(s, r[0], r[1] * 1.45, r[1] * 1.0, 16, 0.0)), 0.05, Draw.ink(0.9, "#8b8674"), 0.0, 0.5, 0.9)
		var p := blob(s, r[0], r[1] * 1.05, r[1] * 0.68, 7, 0.12); var c := middle(p); area(s, p, Draw.ink(1.0, "#6f8184")); area(s, p.map(func(q): return c + (q - c) * 0.72 - s.B.at.basis_xform_inv(Vector2(0.1, 0.09)) * r[1]), Draw.ink(1.0, "#c9c6b6"))
		line(s, loop(p), 0.06, Draw.ink(1.0), 0.0, 0.5, 0.8); low(s, p, 0.12, Draw.ink(1.0))

# a wide ring of set stones, some sunk, some gone
static func _ring(s: Draw.Site) -> void:
	veil(s, PALE, 0.42)
	var c := Vector2(s.long / 2, 0); var R := minf(s.long * 0.40, s.hw * 0.72); var n := 16; var gone := int(s.rnd(0, n))
	for k in n:
		if k == gone or s.chance(0.06): continue
		var a0 := (k + s.rnd(0.04, 0.10)) / n * TAU; var a1 := (k + s.rnd(0.90, 0.96)) / n * TAU; var o := R + s.rnd(0.42, 0.60); var i := R - s.rnd(0.38, 0.52); var p := []
		for q in [[a0, i], [(a0 + a1) / 2, i * 0.99], [a1, i], [a1, o * 0.985], [(a0 + a1) / 2, o * 1.01], [a0, o * 0.985]]: p.append(c + Vector2.from_angle(q[0] + s.rnd(-0.01, 0.01)) * q[1])
		stone(s, p, Draw.ink(1.0, s.pick(["#d5cdb6", "#b9b8a8", "#a2a9a2"])), 0.05)
	var inner := []
	for k in 25: inner.append(c + Vector2.from_angle(k / 24.0 * TAU) * R * 0.70)
	for q in [[0, 10], [11, 19]]: line(s, inner.slice(q[0], q[1]), 0.05, Draw.ink(0.7, Draw.BROWN), 0.0, 0.5, 0.0)

# a spiral worn into the stone
static func _spiral(s: Draw.Site) -> void:
	veil(s, PALE, 0.42)
	var c := Vector2(s.long * 0.5, s.hw * 0.50); var R := minf(s.hw * 0.43, s.long * 0.4); var p := []; var a0 := s.rnd(0, TAU); var n := 52
	if not clear(s, c, R): return
	var slab := blob(s, c, R * 1.13, R * 1.10, 14, 0.035); area(s, slab, Draw.ink(0.9, "#cbc6b2")); line(s, loop(slab), 0.05, Draw.ink(0.85), 0.0, 0.5, 0.6); low(s, slab, 0.11, Draw.ink(1.0))
	for k in n + 1: var u := k / float(n); p.append(c + Vector2.from_angle(a0 + u * TAU * 2.5) * R * lerpf(0.06, 0.96, u))
	line(s, p, 0.20, Draw.ink(0.9, "#98a097"), 0.0, 0.7, 0.3); line(s, p.map(func(q): return q + (c - q).normalized() * 0.13), 0.065, Draw.ink(0.9, "#2f2a26"), 0.0, 0.7, 0.2)
	crack(s, c + Vector2.from_angle(a0 + 2.0) * R * 1.05, a0 + 2.0 + PI, 0.05, 3)

# something huge lies just under the floor: a spine along the side, ribs reaching in
static func _ribs(s: Draw.Site) -> void:
	veil(s, "#d8cdb0", 0.4)
	for u in [0.15, 0.5, 0.85]: if not clear(s, Vector2(s.long * u, s.hw * 0.75), 0.6): return
	var n := 8; var y0 := s.hw * 0.83
	var at := func(u: float) -> Vector2: return Vector2(lerpf(0.08, 0.92, u) * s.long, y0 + 0.3 * sin(u * 3.0) - 0.2)
	for k in n:
		var u := (k + 0.9) / (n + 1.0); var a: Vector2 = at.call(u); var ln := s.hw * 0.60 * sin(lerpf(0.55, 2.6, u)) * s.rnd(0.85, 1.05); var w := 0.17 * sin(lerpf(0.7, 2.5, u)); var p := []
		for i in 8: var q := i / 7.0; p.append(a + Vector2(-0.95 * sin(q * 2.4) * ln * 0.32 + q * q * ln * 0.45, -q * ln))
		var cut := int(s.rnd(3, 6)) if s.chance(0.3) else 0
		for part in ([p] if cut == 0 else [p.slice(0, cut + 1), p.slice(cut + 1)]):
			line(s, part, w + 0.075, Draw.ink(1.0), 0.0, 0.1, 0.4); line(s, part, w, Draw.ink(1.0, BONE), 0.0, 0.1, 0.25)
	for k in 12:
		var u := k / 11.0; var q: Vector2 = at.call(u); var k2 := 0.5 + 0.5 * sin(u * PI); var p := []
		for e in [[-0.9, -0.5], [0.0, -1.1], [0.9, -0.5], [0.8, 0.6], [0.0, 1.1], [-0.8, 0.6]]: p.append(q + Vector2(e[0] * 0.33, e[1] * 0.36) * k2 * s.rnd(0.9, 1.1))
		area(s, p, Draw.ink(1.0, BONE)); line(s, loop(p), 0.05, Draw.ink(1.0), 0.0, 0.5, 0.9); leaf(s, p[1], p[4], 0.035, Draw.ink(0.8, Draw.BROWN), 0.5)

# what a great beast left: its skull and long bones at the sides, splinters between
static func _bones(s: Draw.Site) -> void:
	veil(s, "#d8cdb0", 0.36)
	_skull(s, Vector2(s.long * s.rnd(0.42, 0.58), s.hw * 0.60), s.rnd(1.15, 1.4))
	for q in [[0.15, 0.70], [0.86, 0.76], [0.3, -0.74], [0.75, -0.66]]:
		var c := Vector2(s.long * (q[0] + s.rnd(-0.05, 0.05)), s.hw * (q[1] + s.rnd(-0.04, 0.04))); var u := Vector2.from_angle(s.rnd(-0.6, 0.6)) * s.rnd(0.75, 1.05)
		if s.chance(0.6): _bone(s, c - u, c + u, s.rnd(0.09, 0.12))
		else:      # a rib
			var p := []
			for i in 7: var k := i / 3.0 - 1.0; p.append(c + u * k * 1.1 + u.orthogonal() * 0.45 * (1.0 - k * k))
			line(s, p, 0.19, Draw.ink(1.0), 0.0, 0.3, 0.3); line(s, p, 0.12, Draw.ink(1.0, BONE), 0.0, 0.3, 0.15)
	for k in 14:
		var a := Vector2(s.rnd(0.1, 0.9) * s.long, s.hw * s.rnd(-0.85, 0.85)); var u := Vector2.from_angle(s.rnd(0, TAU)) * s.rnd(0.2, 0.42)
		leaf(s, a - u * 0.14, a + u * 1.14, 0.105, Draw.ink(0.95, Draw.BROWN), 0.5); leaf(s, a, a + u, 0.055, Draw.ink(1.0, BONE), 0.5)

static func _bone(s: Draw.Site, a: Vector2, b: Vector2, w: float) -> void:
	if not clear(s, (a + b) / 2.0, 1.0): return
	var u := (b - a).normalized(); var o := u.orthogonal(); var p := [a.lerp(b, 0.08) - o * w]
	for e in [[a, -1.0], [b, 1.0]]:
		var q: Vector2 = e[0]; var d: float = e[1]
		if d > 0: p.append(b.lerp(a, 0.08) - o * w)
		var knob := [q - o * w * 2.1 - u * d * w * 0.6, q - o * w * 1.7 + u * d * w * 1.1, q + u * d * w * 0.3, q + o * w * 1.7 + u * d * w * 1.1, q + o * w * 2.1 - u * d * w * 0.6]
		if d > 0: p += knob; p.append(b.lerp(a, 0.08) + o * w); p.append(a.lerp(b, 0.08) + o * w)
		else: knob.reverse(); p = knob + p
	area(s, p, Draw.ink(1.0, BONE)); line(s, loop(p), 0.04, Draw.ink(0.95), 0.0, 0.5, 0.8)

# seen from above: a long snout, horns swept back
static func _skull(s: Draw.Site, c: Vector2, k: float) -> void:
	if not clear(s, c, 1.4): return
	var t: float = s.rnd(0.9, 1.9) * s.pick([-1, 1]); var at := func(x: float, y: float) -> Vector2: return c + (Vector2(x, y) * k).rotated(t)
	for e in [-1, 1]:
		var h := bend([at.call(e * 0.24, -0.35), at.call(e * 0.52, -0.62), at.call(e * 0.62, -1.05), at.call(e * 0.38, -1.5)], 1)
		line(s, h, 0.15 * k + 0.05, Draw.ink(1.0), 0.0, 0.05, 0.25); line(s, h, 0.14 * k - 0.02, Draw.ink(1.0, "#b9a67c"), 0.0, 0.05, 0.05)
	var p := []
	for q in [[0.0, 1.05], [0.15, 0.95], [0.19, 0.5], [0.40, 0.16], [0.42, -0.22], [0.24, -0.5]]: p.append(at.call(q[0], q[1]))
	for q in [[-0.24, -0.5], [-0.42, -0.22], [-0.40, 0.16], [-0.19, 0.5], [-0.15, 0.95]]: p.append(at.call(q[0], q[1]))
	area(s, p, Draw.ink(1.0, BONE)); line(s, loop(p), 0.06, Draw.ink(1.0), 0.0, 0.5, 0.9); low(s, p, 0.09, Draw.ink(1.0))
	for e in [-1, 1]:
		leaf(s, at.call(e * 0.33, -0.16), at.call(e * 0.13, 0.26), 0.11 * k, Draw.ink(1.0), 0.4); leaf(s, at.call(e * 0.09, 0.72), at.call(e * 0.05, 0.92), 0.04 * k, Draw.ink(1.0), 0.5)
	line(s, [at.call(0.0, -0.45), at.call(0.03, -0.1), at.call(-0.02, 0.4)], 0.03, Draw.ink(0.8, Draw.BROWN), 0.0, 0.2, 0.0)

# a beast's prints, three long toes and a heel, cross the lane; where it turned, its claws went in
static func _tracks(s: Draw.Site) -> void:
	veil(s, "#d8cdb0", 0.32)
	var a := Vector2(s.long * 0.10, -s.hw * 0.80); var b := Vector2(s.long * 0.66, s.hw * 0.50); var u := (b - a).normalized(); var o := u.orthogonal()
	for k in 6:
		var q := a.lerp(b, k / 5.0) + o * (0.55 if k % 2 else -0.55) + Vector2(s.rnd(-0.1, 0.1), s.rnd(-0.1, 0.1)); var v := u.rotated(s.rnd(-0.15, 0.15)); var c := Draw.ink(1.0, "#7f6642")
		area(s, blob(s, q, 0.20, 0.24, 7, 0.08, v.angle()), c)
		for i in 3:
			var d := v.rotated((i - 1) * 0.62); var ln := 1.0 if i == 1 else 0.8
			leaf(s, q - d * 0.1, q + d * ln, 0.115, c, 0.6); leaf(s, q + d * (ln + 0.04), q + d * (ln + 0.32), 0.055, Draw.ink(1.0), 0.3)
	for j in 2:
		var c := Vector2(s.long * (0.76 if j == 0 else 0.36), s.hw * (0.66 if j == 0 else 0.76)); var dir := s.rnd(-0.6, -0.2) + j * 0.8; var n := 4 - j; var d := Vector2.from_angle(dir)
		for k in n:
			var m := c + d.orthogonal() * (k - 1.5) * 0.44 + d * (s.rnd(-0.15, 0.15) + 0.22 * k); var ln := s.rnd(1.1, 1.5) * (1.0 if k in [1, 2] else 0.8) * (1.0 - 0.25 * j); var p := []
			for i in 7: var q := i / 6.0; p.append(m + d * (q - 0.5) * 2.0 * ln + d.orthogonal() * 0.14 * sin(q * PI))
			line(s, p.map(func(q): return q + s.B.at.basis_xform_inv(Vector2(0.06, 0.08))), 0.14, Draw.ink(0.9, PALE), 0.0, 0.3, 0.0); line(s, p, 0.14, Draw.ink(1.0), 0.0, 0.3, 0.0)

# ---------- crags ----------
# the floor has split along one side
static func _rift(s: Draw.Site) -> void:
	veil(s, "#a9a797", 0.36)
	var n := 17; var up := []; var dn := []; var y := s.hw * 0.72; var f := s.rnd(0, TAU)
	for k in n + 1:
		var u := k / float(n); var w := 0.30 * pow(sin(u * PI), 0.7) * s.rnd(0.6, 1.25); var q := Vector2(lerpf(0.05, 0.95, u) * s.long + s.rnd(-0.12, 0.12), y + s.hw * 0.09 * sin(u * 6.0 + f) + s.rnd(-0.16, 0.16))
		up.append(q - Vector2(0, w)); dn.append(q + Vector2(0, w * 0.8))
	for i in n:
		var b := s.B.v.size()
		for q in [up[i], up[i + 1], dn[i + 1], dn[i]]:
			var g: Vector2 = s.B.at * (q as Vector2); s.B.v.append(Vector3(g.x, 0, g.y)); s.B.c.append(Draw.ink(keep(s, q))); s.B.uv.append(Vector2.ZERO); s.B.uv2.append(Vector2.ZERO)
		s.B.ind.append_array([b, b + 1, b + 2, b, b + 2, b + 3])
	line(s, dn.slice(1, n).map(func(q): return q + Vector2(0, 0.07)), 0.06, Draw.ink(0.9, "#efe4c4"), 0.0, 0.5, 0.1); line(s, up.slice(1, n).map(func(q): return q - Vector2(0, 0.16)), 0.03, Draw.ink(0.7, Draw.BROWN), 0.0, 0.5, 0.0)
	for k in 5:
		var i := 2 + k * 3; var inward := k % 2 == 0
		crack(s, up[i] if inward else dn[i], (-PI / 2 if inward else PI / 2) + s.rnd(-0.6, 0.6), 0.06, 4 if inward else 2)

# bare rock shows through at one side: tilted plates of it, and chips about
static func _strata(s: Draw.Site) -> void:
	veil(s, "#a9a797", 0.36)
	for u in [0.2, 0.5, 0.8]: if not clear(s, Vector2(s.long * u, s.hw * 0.75), 1.2): return
	var n := 6; var rows := []
	for j in 4:
		var p := []
		for k in n + 1:
			var u := k / float(n); var sw := pow(sin(lerpf(0.10, 0.92, u) * PI), 0.45)
			p.append(Vector2((lerpf(0.09, 0.85, u) + (s.rnd(-0.045, 0.045) if k % n else 0.0)) * s.long + j * 0.3, s.hw * (0.73 + sw * [-0.31, -0.14, 0.04, 0.17][j] + (s.rnd(-0.045, 0.045) if k % n else 0.0))))
		rows.append(p)
	for j in 3:
		for k in n:
			var q := [rows[j][k], rows[j][k + 1], rows[j + 1][k + 1], rows[j + 1][k]]
			strip(s, [q[0], q[1]], [q[3], q[2]], Draw.ink(1.0, s.pick([["#e2d5b2", "#d8ccac"], ["#c9c0a4", "#d0c6aa"], ["#a9aa99", "#b5b3a0"]][j])))
			if j < 2 and k > 0: line(s, [q[0], q[0].lerp(q[3], 0.5) + Vector2(0.06, 0), q[3]], 0.045, Draw.ink(0.8, Draw.BROWN), 0.0, s.rnd(0.1, 0.9), 0.2)
			if j == 2: for i in 2: var a: Vector2 = q[0].lerp(q[1], s.rnd(0.1, 0.9)); leaf(s, a, a.lerp(q[3].lerp(q[2], 0.5), s.rnd(0.5, 0.9)), 0.06, Draw.ink(0.8, Draw.BROWN), 0.2)
	line(s, rows[0], 0.07, Draw.ink(0.8, Draw.BROWN), 0.0, 0.4, 0.4); line(s, rows[1], 0.045, Draw.ink(0.8, Draw.BROWN), 0.0, 0.6, 0.2); line(s, rows[2], 0.06, Draw.ink(0.8, Draw.BROWN), 0.0, 0.3, 0.3); line(s, rows[3], 0.11, Draw.ink(0.8, Draw.BROWN), 0.0, 0.5, 0.3)
	for k in 9:
		var c := Vector2(s.rnd(0.1, 0.9) * s.long, s.hw * (s.rnd(0.24, 0.42) if k < 6 else -s.rnd(0.5, 0.9))); var q := s.rnd(0.14, 0.32); stone(s, blob(s, c, q * 1.2, q * 0.8, 4, 0.25, s.rnd(0, 3)), Draw.ink(1.0, s.pick(["#a4aba4", "#d3ccb6"])), 0.035)

# a hole in the floor at one side, decked over with planks
static func _planks(s: Draw.Site) -> void:
	var c := Vector2(s.long * 0.5, s.hw * 0.7); var hole := blob(s, c, s.long * 0.36, s.hw * 0.17, 13, 0.16)
	if not clear(s, c, s.long * 0.36): return
	area(s, hole, Draw.ink(1.0)); line(s, loop(hole.map(func(q): return q + (q - c).normalized() * 0.13)), 0.035, Draw.ink(0.7, Draw.BROWN), 0.0, 0.5, 0.4)
	var x := s.long * 0.17
	while x < s.long * 0.81:
		var w := s.rnd(0.30, 0.42)
		if not s.chance(0.12):
			var t := s.rnd(-0.07, 0.07); var h := s.hw * 0.225 * s.rnd(0.9, 1.1); var m := Vector2(x + w / 2, c.y + s.rnd(-0.12, 0.12)); var p := []
			for e in [[-1, -1], [1, -1], [1, 1], [-1, 1]]: p.append(m + Vector2(e[0] * (w / 2 - 0.02), e[1] * h + s.rnd(-0.05, 0.05)).rotated(t))
			area(s, p, Draw.ink(1.0, s.pick(["#b0905f", "#9c7d52", "#bfa274"]))); line(s, loop(p), 0.035, Draw.ink(0.95), 0.0, 0.5, 0.9)
			line(s, [p[0].lerp(p[1], 0.5) + Vector2(0, 0.2), m, p[2].lerp(p[3], 0.4) - Vector2(0, 0.25)], 0.02, Draw.ink(0.6, Draw.BROWN), 0.0, 0.5, 0.2)
			for e in [0.12, 0.88]: leaf(s, p[0].lerp(p[3], e) + Vector2(w * 0.4, -0.05), p[0].lerp(p[3], e) + Vector2(w * 0.4, 0.05), 0.04, Draw.ink(0.9), 0.5)
		x += w
