# The ink battlefield's modelling kit. Ink: flat faces that know their own edges, in any frame. Brush: strokes of ink on the path.
# Site: what a section's builder gets (far.gd, near.gd, back.gd, path.gd, marks.gd, camps.gd): its place, its kit and its dice.
extends RefCounted

const INK := "#17151d"
const BROWN := "#4a3a2b"       # the thin ink on the path itself: softer than the outlines of what stands on it
# what a rock looks like down its height: [share of depth, share of radius]
const SPIRE := [[0.0, 0.50], [0.04, 0.72], [0.34, 1.0], [0.40, 1.34], [1.0, 1.9]]
const BLOCK := [[0.0, 0.90], [0.035, 1.0], [0.46, 1.12], [0.52, 1.36], [1.0, 1.6]]
const PEAK := [[0.0, 0.06], [0.12, 0.30], [0.34, 0.62], [0.40, 0.90], [1.0, 1.7]]
const BLADE := [[0.0, 0.05], [0.10, 0.42], [0.30, 0.86], [0.36, 1.12], [1.0, 1.6]]
# the tones (field.gd TONES)
const STONE := 0; const OCHRE := 1; const PINE := 2; const WOOD := 3; const CREAM := 4; const STRAW := 5; const YOURS := 6; const FOES := 7
const IRON := 8; const PALE := 9; const DEEP := 10; const TURNED := 11; const FALLS := 12; const BONE := 13; const MOSS := 14

static func ink(a: float, hex := INK) -> Color:
	var c := Color(hex); c.a = a; return c

class Ink:
	var v := PackedVector3Array(); var n := PackedVector3Array(); var c := PackedColorArray(); var uv := PackedVector2Array(); var uv2 := PackedVector2Array()
	var d := PackedFloat32Array()
	var r: Callable
	var at := Transform3D.IDENTITY:      # the frame it models in; one that mirrors is fine
		set(t): at = t; _mir = t.basis.determinant() < 0.0
	var _mir := false
	var _kept: Array = []
	func _init(rr: Callable) -> void: r = rr
	func rnd(a: float, b: float) -> float: return lerpf(a, b, r.call())
	# a frame inside the one it has: push, model round (0, 0, 0), pop
	func push(p: Vector3, turn := 0.0, size := 1.0, lean := Vector3.ZERO) -> void:
		_kept.append(at); at = at * Transform3D(Basis.from_euler(Vector3(lean.x, turn, lean.z)).scaled(Vector3.ONE * size), p)
	func pop() -> void: at = _kept.pop_back()
	func _p(p: Vector3, nn: Vector3, col: Color, u: Vector2, u2: Vector2, dir: Vector3, w: float) -> void:      # all in the battlefield's frame
		v.push_back(p); n.push_back(nn); c.push_back(col); uv.push_back(u); uv2.push_back(u2)
		d.push_back(dir.x); d.push_back(dir.y); d.push_back(dir.z); d.push_back(w)
	# corners go round the face; out: roughly where it looks. ds: which way the outline swells at each corner
	func quad(p: Array, out: Vector3, pal: int, ds: Array, line := 0.5, hull := 1.0) -> void:
		var a: Vector3 = p[0]; var b: Vector3 = p[1]; var e: Vector3 = p[2]; var f: Vector3 = p[3]
		var nn := (e - a).cross(f - b)
		if nn.length_squared() < 1e-9: return
		var back := nn.dot(out) < 0
		nn = (at.basis * (-nn if back else nn)).normalized()
		var w := (a.distance_to(b) + e.distance_to(f)) / 2.0; var h := (b.distance_to(e) + f.distance_to(a)) / 2.0
		var col := Color(pal / 31.0, r.call(), line, 1); var u2 := Vector2(w, h); var bs := at.basis
		a = at * a; b = at * b; e = at * e; f = at * f
		var da: Vector3 = bs * (ds[0] as Vector3); var db: Vector3 = bs * (ds[1] as Vector3); var de: Vector3 = bs * (ds[2] as Vector3); var df: Vector3 = bs * (ds[3] as Vector3)
		if back == _mir:
			_p(a, nn, col, Vector2.ZERO, u2, da, hull); _p(e, nn, col, u2, u2, de, hull); _p(b, nn, col, Vector2(w, 0), u2, db, hull)
			_p(a, nn, col, Vector2.ZERO, u2, da, hull); _p(f, nn, col, Vector2(0, h), u2, df, hull); _p(e, nn, col, u2, u2, de, hull)
		else:
			_p(a, nn, col, Vector2.ZERO, u2, da, hull); _p(b, nn, col, Vector2(w, 0), u2, db, hull); _p(e, nn, col, u2, u2, de, hull)
			_p(a, nn, col, Vector2.ZERO, u2, da, hull); _p(e, nn, col, u2, u2, de, hull); _p(f, nn, col, Vector2(0, h), u2, df, hull)
	# a flat cap: rim points round a middle
	func cap(rim: Array, mid: Vector3, out: Vector3, pal: int, ds: Array, line := 0.5, hull := 1.0) -> void:
		var m := rim.size(); var g: float = r.call(); var col := Color(pal / 31.0, g, line, 1)
		var nn := Vector3.ZERO
		for i in m: nn += (rim[i] - mid).cross(rim[(i + 1) % m] - mid)
		nn = nn.normalized(); var flip := nn.dot(out) < 0
		if flip: nn = -nn
		var wn := (at.basis * nn).normalized()
		for i in m:
			var a: Vector3 = rim[i]; var b: Vector3 = rim[(i + 1) % m]
			var e := b - a; var hgt: float = (mid - a).cross(e.normalized()).length()
			var tri := [[a, Vector2(0, 0), ds[i]], [b, Vector2(0, 0), ds[(i + 1) % m]], [mid, Vector2(hgt, 0), out]]
			for k in ([0, 1, 2] if flip != _mir else [0, 2, 1]): _p(at * (tri[k][0] as Vector3), wn, col, tri[k][1] + Vector2(0, 500), Vector2(1000, 1000), at.basis * (tri[k][2] as Vector3), hull)
	# rings of points stacked up: rings[k][i]; caps on top (k = 0) if asked. pals: one per band
	func loft(rings: Array, mid_axis: Array, pal: int, line := 0.5, hull := 1.0, top := true, top_pal := -1, bottom := false) -> void:
		var m: int = rings[0].size()
		var ds := []
		for k in rings.size():
			var row := []
			for i in m:
				var o: Vector3 = rings[k][i] - mid_axis[k]
				if k == 0 and top: o = o.normalized() + Vector3.UP * 0.6
				row.append(o.normalized())
			ds.append(row)
		if top: cap(rings[0], mid_axis[0], Vector3.UP, pal if top_pal < 0 else top_pal, ds[0], line, hull)
		if bottom: cap(rings[-1], mid_axis[-1], mid_axis[-1] - mid_axis[-2], pal, ds[-1], line, hull)
		for k in rings.size() - 1:
			for i in m:
				var j := (i + 1) % m
				var ce: Vector3 = (rings[k][i] + rings[k][j] + rings[k + 1][i] + rings[k + 1][j]) / 4.0
				quad([rings[k][i], rings[k][j], rings[k + 1][j], rings[k + 1][i]], ce - (mid_axis[k] + mid_axis[k + 1]) / 2.0, pal, [ds[k][i], ds[k][j], ds[k + 1][j], ds[k + 1][i]], line, hull)
	# a wedge of rock standing on nothing: its top at c, going down depth. levels: [share of depth, share of radius]
	func shard(c0: Vector3, rad: float, depth: float, levels: Array, o := {}) -> void:
		var m: int = o.get("n", 6); var lean: Vector3 = o.get("lean", Vector3.ZERO); var sq: Vector2 = o.get("sq", Vector2.ONE); var rot: float = o.get("rot", r.call() * TAU)
		var tilt: Vector2 = o.get("tilt", Vector2.ZERO); var jag: float = o.get("jag", 0.17)
		var an := []; var rr := []
		for i in m: an.append((i + rnd(-0.28, 0.28)) / m * TAU); rr.append(rnd(0.78, 1.15))
		var rings := []; var mids := []
		for k in levels.size():
			var y: float = -levels[k][0] * depth; var ring := []
			var mc: Vector3 = c0 + Vector3(0, y, 0) + lean * levels[k][0] * depth
			for i in m:
				var q: float = rad * levels[k][1] * rr[i] * rnd(1.0 - jag, 1.0 + jag)
				var p := Vector2(cos(an[i]) * q * sq.x, sin(an[i]) * q * sq.y).rotated(rot)
				var yy := 0.0
				if k <= 1: yy = p.x * tilt.x + p.y * tilt.y
				elif k < levels.size() - 1: yy = rnd(-0.10, 0.10) * depth * levels[k][0] * 2.0
				ring.append(mc + Vector3(p.x, yy, p.y))
			rings.append(ring); mids.append(mc)
		loft(rings, mids, o.get("pal", 0), o.get("line", 0.5), o.get("hull", 1.0), true, o.get("top", -1))
	func beam(a: Vector3, b: Vector3, w0: float, w1: float, pal: int, sides := 4, line := 0.3, hull := 0.6) -> void:
		tube([a, b], [w0, w1], pal, sides, line, hull)
	func tube(pts: Array, ws: Array, pal: int, sides := 5, line := 0.0, hull := 0.6) -> void:
		var rings := []
		for k in pts.size():
			var t: Vector3 = (pts[mini(k + 1, pts.size() - 1)] - pts[maxi(k - 1, 0)]).normalized()
			var sx := t.cross(Vector3(0.13, 0.2, 1)).normalized(); var sy := t.cross(sx)
			var ring := []
			for i in sides:
				var a := (i + 0.5) / sides * TAU
				ring.append(pts[k] + (sx * cos(a) + sy * sin(a)) * ws[k])
			rings.append(ring)
		# top cap looks along the tube's start
		var m := sides; var ds := []
		for k in rings.size(): ds.append(range(m).map(func(i): return (rings[k][i] - pts[k]).normalized() if ws[k] > 0.001 else (pts[k] - pts[maxi(k - 1, 0)]).normalized()))
		cap(rings[0], pts[0], pts[0] - pts[1], pal, ds[0], line, hull)
		if ws[-1] > 0.02: cap(rings[-1], pts[-1], pts[-1] - pts[-2], pal, ds[-1], line, hull)
		for k in rings.size() - 1:
			for i in m:
				var j := (i + 1) % m
				quad([rings[k][i], rings[k][j], rings[k + 1][j], rings[k + 1][i]], (rings[k][i] + rings[k][j]) / 2.0 - pts[k] + (rings[k + 1][i] + rings[k + 1][j]) / 2.0 - pts[k + 1], pal, [ds[k][i], ds[k][j], ds[k + 1][j], ds[k + 1][i]], line, hull)
	func mesh() -> ArrayMesh:
		var arr := []; arr.resize(Mesh.ARRAY_MAX)
		arr[Mesh.ARRAY_VERTEX] = v; arr[Mesh.ARRAY_NORMAL] = n; arr[Mesh.ARRAY_COLOR] = c; arr[Mesh.ARRAY_TEX_UV] = uv; arr[Mesh.ARRAY_TEX_UV2] = uv2; arr[Mesh.ARRAY_CUSTOM0] = d
		var m := ArrayMesh.new()
		m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr, [], {}, Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)
		return m

# strokes of the brush lying on the path, all in one mesh
class Brush:
	var v := PackedVector3Array(); var c := PackedColorArray(); var uv := PackedVector2Array(); var uv2 := PackedVector2Array(); var ind := PackedInt32Array()
	var r: Callable
	var at := Transform2D.IDENTITY      # the frame it draws in (x along the lane, y across it)
	func _init(rr: Callable) -> void: r = rr
	func rnd(a: float, b: float) -> float: return lerpf(a, b, r.call())
	# w: half the widest part; press: where along it the brush leans hardest (0..1); closed rings keep their width
	func stroke(p: Array, w: float, col: Color, dry := 0.0, press := 0.35, thin := 0.12) -> void:
		var n := p.size()
		if n < 2: return
		var s: float = r.call(); var ln := 0.0; var L := 0.0
		p = p.map(func(q): return at * q)
		for i in n - 1: L += p[i].distance_to(p[i + 1])
		for i in n:
			var t: Vector2 = (p[mini(i + 1, n - 1)] - p[maxi(i - 1, 0)]).normalized(); var o := Vector2(-t.y, t.x)
			if i: ln += p[i].distance_to(p[i - 1])
			var k := ln / maxf(L, 0.001)
			var q := k / press if k < press else (1.0 - k) / (1.0 - press)
			var ww: float = w * (thin + (1.0 - thin) * pow(clampf(q, 0, 1), 0.55)) * (0.85 + 0.3 * r.call())
			var b := v.size()
			for sd in [-1, 1]:
				var z: Vector2 = p[i] + o * ww * sd
				v.append(Vector3(z.x, 0, z.y)); c.append(col); uv.append(Vector2(sd, ln)); uv2.append(Vector2(dry, s))
			if i: ind.append_array([b - 2, b, b - 1, b, b + 1, b - 1])
	func fill(p: Array, col: Color, dry := 0.0) -> void:
		var m := Vector2.ZERO; var s: float = r.call()
		p = p.map(func(q): return at * q)
		for q in p: m += q
		m /= p.size(); var b := v.size()
		v.append(Vector3(m.x, 0, m.y)); c.append(col); uv.append(Vector2.ZERO); uv2.append(Vector2(dry, s))
		for q in p: v.append(Vector3(q.x, 0, q.y)); c.append(col); uv.append(Vector2(0.6, m.distance_to(q))); uv2.append(Vector2(dry, s))
		for i in p.size(): ind.append_array([b, b + 1 + i, b + 1 + (i + 1) % p.size()])
	func mesh() -> ArrayMesh:
		var arr := []; arr.resize(Mesh.ARRAY_MAX)
		arr[Mesh.ARRAY_VERTEX] = v; arr[Mesh.ARRAY_COLOR] = c; arr[Mesh.ARRAY_TEX_UV] = uv; arr[Mesh.ARRAY_TEX_UV2] = uv2; arr[Mesh.ARRAY_INDEX] = ind
		var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
		return m

# A section's place. Its own frame, the same for both sides of the lane: x runs along the lane from 0 to long, y is up, z points away from
# the lane (z 0 is the lane's middle). It may be mirrored: model as if you stood on the lane
# looking out. K, F and B are already in this frame.
class Site:
	var K: Ink                   # what stands: outlines, shadows
	var F: Ink                   # far off: pale, thin lines, no shadow
	var B: Brush                 # ink lying on the path (path.gd: x along the lane, y across it, 0 the middle of the band)
	var long := 9.0              # metres along the lane. A section is stretched a little to fit: place things by share of it, u 0..1
	var hw := 6.0                # path.gd: half the band's width. Else half the width units walk on
	var far := false             # on the far side: seen from the front, so it may stand tall. The near side is seen from behind: keep it low
	var side := 1                # -1 the far side, 1 the near one
	var r: Callable
	var t := Transform3D.IDENTITY
	var field
	var plants: Array            # [kind, Transform3D] in the battlefield's frame
	var fires: Array             # [Vector3] in the battlefield's frame
	var paving: Array            # path.gd: [Vector2, radius, how thick], in the battlefield's frame
	func rnd(a: float, b: float) -> float: return lerpf(a, b, r.call())
	func chance(p: float) -> bool: return r.call() < p
	func pick(a: Array): return a[mini(int(r.call() * a.size()), a.size() - 1)]
	# where the rock ends, and where the path does, at u: metres from the lane's middle. over: the furthest within so many metres of it
	func brink(u: float, over := 0.0) -> float:
		var x: float = (t * Vector3(u * long, 0, 0)).x; var b: float = field.brink(x, side)
		if over > 0.0: b = maxf(b, maxf(field.brink(x - over, side), maxf(field.brink(x + over, side), maxf(field.brink(x - over / 2, side), field.brink(x + over / 2, side)))))
		return b
	func rim(u: float) -> float: return field.rim((t * Vector3(u * long, 0, 0)).x, side)
	# a point d metres beyond the brink (over: clear of it that far each way), and one d metres beyond the path's rim, on the ledge
	func off(u: float, d: float, y := 0.0, over := 0.0) -> Vector3: return Vector3(u * long, y, brink(u, over) + d)
	func ledge(u: float, d: float, y := 0.0) -> Vector3: return Vector3(u * long, y, rim(u) + d)
	# k: 0 at the path's rim, 1 at the brink
	func verge(u: float, k: float, y := 0.0) -> Vector3: return Vector3(u * long, y, lerpf(rim(u), brink(u), k))
	# plants.gd KINDS, drawn many at once: cheap
	func plant(kind: String, p: Vector3, size := 1.0, turn := INF) -> void:
		var q := t * p
		if turn == INF: turn = rnd(-0.6, 0.6)
		plants.append([kind, Transform3D(Basis.from_euler(Vector3(0, turn, 0)).scaled(Vector3.ONE * size), q)])
	func fire(p: Vector3) -> void: fires.append(t * p)      # a small camp fire's flame and smoke, standing at p
	# path.gd: the stones of the paving show round here. How thick: 0.3 a few, 1 all of them
	func pave(x: float, y: float, rad: float, thick := 0.8) -> void:
		var q := B.at * Vector2(x, y); paving.append([q, rad, thick])

# ---------- shapes many sections use. All of them stand in the frame K has: K.push(place, turn, size) first, K.pop() after ----------
# a box, its foot at a, size s (x, y, z). worn: how far its corners may be off
static func box(K: Ink, a: Vector3, s: Vector3, pal := 0, worn := 0.0, line := 0.4, hull := 1.0) -> void:
	var rings := []
	for y in [s.y, 0.0]:
		rings.append([[-1, -1], [1, -1], [1, 1], [-1, 1]].map(func(q): return a + Vector3(q[0] * s.x / 2, y, q[1] * s.z / 2) + Vector3(K.rnd(-worn, worn), K.rnd(-worn, worn) if y > 0 else 0.0, K.rnd(-worn, worn))))
	K.loft(rings, [a + Vector3(0, s.y, 0), a], pal, line, hull)

# steps going down from a, n of them, each w wide, run deep and drop high, toward dir (on the ground)
static func steps(K: Ink, a: Vector3, dir: Vector3, n: int, w := 2.0, run := 0.5, drop := 0.3, pal := 0) -> void:
	var turn := atan2(dir.x, dir.z)
	K.push(a, turn)
	for i in n: box(K, Vector3(K.rnd(-0.06, 0.06), -drop * (i + 1) - 0.5, run * (i + 0.5)), Vector3(w * K.rnd(0.94, 1.05), 0.5 + drop * 0.98, run * 1.06), pal, 0.03, 0.3, 0.8)
	K.pop()

# a line that sags between two points, as a tube
static func rope(K: Ink, a: Vector3, b: Vector3, sag: float, w := 0.055, pal := 4, n := 9) -> void:
	var pts := []; var ws := []
	for k in n: var u := float(k) / (n - 1); pts.append(a.lerp(b, u) + Vector3(0, -sag * 4.0 * u * (1.0 - u), 0)); ws.append(w)
	K.tube(pts, ws, pal, 4, 0.0, 0.5)

# falling water: a sheet from a to b (the ends of its lip) down by h, leaning out by lean. Tone 12 runs (ink.gdshader)
static func falls(K: Ink, a: Vector3, b: Vector3, h: float, lean: Vector3, bands := 4) -> void:
	var out := lean.normalized() if lean.length() > 0.01 else Vector3(0, 0, 1)
	for k in bands:
		var u0 := float(k) / bands; var u1 := float(k + 1) / bands
		var bend := func(p: Vector3, u: float) -> Vector3: return p + Vector3(0, -h * u, 0) + lean * sqrt(u)
		var p := [bend.call(a, u0), bend.call(b, u0), bend.call(b, u1), bend.call(a, u1)]
		var sd := (a - b).normalized()
		K.quad(p, out + Vector3(0, 0.2, 0), 12, [sd, -sd, -sd, sd], 0.0, 0.7)

# a hanging strip of cloth that ends in a torn point, seen from both sides
static func flap(K: Ink, a: Vector3, b: Vector3, fall: Vector3, pal: int, hull := 0.7) -> void:
	var m := (a + b) / 2.0
	var p := [a, b, b + fall * 0.72 + (m - b) * 0.15, a + fall * 0.8 + (m - a) * 0.05]
	var tip := m.lerp(a, 0.3) + fall * 1.12
	var nn: Vector3 = (b - a).cross(fall).normalized()
	for s in [-1, 1]:
		var off: Vector3 = nn * 0.02 * s; var ds := [a - m, b - m, b - m + fall * 0.4, a - m + fall * 0.4].map(func(q): return (q + nn * s * 0.02).normalized())
		K.quad(p.map(func(q): return q + off), nn * s, pal, ds, 0.0, hull)
		K.quad([p[3] + off, p[2] + off, tip + off, tip + off + (p[3] - tip) * 0.02], nn * s, pal, [ds[3], ds[2], fall.normalized(), fall.normalized()], 0.0, hull)

# a war banner on a tall bowed pole: a long narrow cloth in the side's colour, a cream head and an ink bar across it
static func banner(K: Ink, at: Vector3, pal: int, flip: float, h := 4.6) -> void:
	K.tube([at, at + Vector3(0.05 * flip, h * 0.5, 0), at + Vector3(0.28 * flip, h, 0)], [0.10, 0.08, 0.05], 8, 5, 0.0, 0.8)
	K.shard(at + Vector3(0, 0.35, 0), 0.42, 0.45, [[0.0, 0.7], [0.3, 1.0], [1.0, 1.1]], {"n": 6, "line": 0.0})
	var top := at + Vector3(0.24 * flip, h - 0.25, 0.04)
	K.beam(top + Vector3(-0.12 * flip, 0, 0), top + Vector3(1.25 * flip, 0.16, 0), 0.06, 0.04, 8, 4)
	K.shard(at + Vector3(0.28 * flip, h + 0.42, 0), 0.13, 0.5, [[0.0, 0.05], [0.7, 1.0], [1.0, 0.3]], {"n": 4, "pal": 5})
	# the cloth: five bands down its length with a bend in it, ending in two tails
	var a := top + Vector3(0.10 * flip, -0.02, 0.0); var w := 1.0 * flip
	var prev := [a, a + Vector3(w, 0.12, 0)]
	for k in 6:
		var t := (k + 1) / 6.0; var bow := sin(t * 3.4) * 0.22; var cx := a + Vector3(0.10 * t * flip, -t * (h * 0.66), bow)
		var now := [cx, cx + Vector3(w * (1.0 - 0.06 * t), 0.10, -bow * 0.5)]
		var pl := 4 if k == 0 else (5 if k == 4 else pal)
		for s in [-1, 1]:
			var nn := Vector3(0, 0, s); var off: Vector3 = nn * 0.03
			K.quad([prev[0] + off, prev[1] + off, now[1] + off, now[0] + off], nn, pl, [Vector3(-flip, 0, s * 0.2), Vector3(flip, 0, s * 0.2), Vector3(flip, 0, s * 0.2), Vector3(-flip, 0, s * 0.2)], 0.0, 1.0)
			if k == 5:
				var mid: Vector3 = (now[0] + now[1]) / 2.0
				for q in [[now[0], mid], [mid, now[1]]]:
					var tip: Vector3 = q[0].lerp(q[1], 0.4) + Vector3(0.06, -0.62, 0)
					K.quad([q[0] + off, q[1] + off, tip + off + Vector3(0.02, 0, 0), tip + off], nn, pal, [Vector3(-1, 0, 0), Vector3(1, 0, 0), Vector3.DOWN, Vector3.DOWN], 0.0, 1.0)
		prev = now

static func tent(K: Ink, at: Vector3, ry: float, s: float, pal: int) -> void:
	K.push(at, ry, s)
	var w := 1.55; var l := 1.9; var h := 2.7
	# a swooping ridge, higher at the front; each slope in two strips so it sags like cloth
	var rf := Vector3(0, h, l + 0.35); var rm := Vector3(0, h - 0.45, 0); var rb := Vector3(0, h - 0.25, -l)
	for sd in [-1, 1]:
		var hang := func(p: Vector3, k: float) -> Vector3: return Vector3(sd * w * k, p.y * (1.0 - k) - 0.35 * sin(k * PI), p.z * (1.0 - 0.10 * k))
		for q in [[rf, rm], [rm, rb]]:
			for b in [[0.0, 0.52, 4], [0.52, 0.58, 8], [0.58, 0.93, pal], [0.93, 1.07, 5]]:
				var out := Vector3(sd, 0.6, 0)
				K.quad([hang.call(q[0], b[0]), hang.call(q[1], b[0]), hang.call(q[1], b[1]), hang.call(q[0], b[1])], out, b[2], [Vector3(sd * 0.3, 1, signf(q[0].z)), Vector3(sd * 0.3, 1, signf(q[1].z)), Vector3(sd, 0.1, signf(q[1].z)), Vector3(sd, 0.1, signf(q[0].z))], 0.0, 0.9)
		for zz in [rf, rb]:      # the gable, black inside at the front
			var e: Vector3 = hang.call(zz, 1.0) * Vector3(1, 1, 0.92); var f: Vector3 = zz * Vector3(1, 0.95, 0.92)
			K.quad([Vector3(0, 0, e.z), e, hang.call(zz, 0.45) * Vector3(1, 0.97, 0.92), f], Vector3(0, 0, signf(zz.z)), 8 if zz.z > 0 else 4, [Vector3.UP, Vector3(sd, 0, 0), Vector3(sd, 0.5, 0), Vector3.UP], 0.0, 0.0)
	K.tube([rb + Vector3(0, 0.0, -0.3), rm + Vector3(0, 0.05, 0), rf + Vector3(0, 0.1, 0.7)], [0.05, 0.06, 0.05], 8, 4)
	K.beam(Vector3(0, 0, l + 0.3), rf + Vector3(0, 0.5, 0), 0.07, 0.05, 8, 5)
	K.pop()
