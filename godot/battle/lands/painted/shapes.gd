# The shapes of the Painted battlefield, sculpted from nothing. The game never runs this: bake.gd saves them all in shapes.res,
# field.gd only copies them about.
extends RefCounted

const Kit := preload("res://godot/battle/battle_kit.gd")
const SIDE := Color(1, 1, 1, 0)                   # the cloth of a side: solid.gdshader paints it in the copy's own colour

# ---------- sculpting: shapes are [verts, normals, edge (+ raised, - seam), indices] ----------
static func _smooth(v: PackedVector3Array, ind: PackedInt32Array, k := 1.0) -> Array:
	var n := PackedVector3Array(); n.resize(v.size()); var avg := PackedVector3Array(); avg.resize(v.size()); var cnt := PackedFloat32Array(); cnt.resize(v.size())
	for t in range(0, ind.size(), 3):
		var a := ind[t]; var b := ind[t + 1]; var c := ind[t + 2]
		var f := (v[c] - v[a]).cross(v[b] - v[a])
		n[a] += f; n[b] += f; n[c] += f
		avg[a] += v[b] + v[c]; avg[b] += v[c] + v[a]; avg[c] += v[a] + v[b]; cnt[a] += 2; cnt[b] += 2; cnt[c] += 2
	var e := PackedFloat32Array(); e.resize(v.size())
	for i in v.size():
		n[i] = n[i].normalized()
		if cnt[i] > 0:
			var d := v[i] - avg[i] / cnt[i]; var ln := (v[ind[0]] - v[ind[1]]).length()
			e[i] = clampf(d.dot(n[i]) / maxf(ln, 0.001) * 3.2 * k - 0.25, -1, 1)
	return [v, n, e, ind]

static func ico(n: int) -> Array:                 # unit ball, evenly cut: [verts, indices]
	var t := (1.0 + sqrt(5.0)) / 2.0
	var v0 := [Vector3(-1, t, 0), Vector3(1, t, 0), Vector3(-1, -t, 0), Vector3(1, -t, 0), Vector3(0, -1, t), Vector3(0, 1, t),
		Vector3(0, -1, -t), Vector3(0, 1, -t), Vector3(t, 0, -1), Vector3(t, 0, 1), Vector3(-t, 0, -1), Vector3(-t, 0, 1)]
	var f0 := [[0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11], [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6], [7, 1, 8],
		[3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9], [4, 9, 5], [2, 4, 11], [6, 2, 10], [8, 6, 7], [9, 8, 1]]
	var v := PackedVector3Array(); var ind := PackedInt32Array(); var at := {}
	var idx := func(p: Vector3) -> int:
		var k := Vector3i((p * 2000.0).round())
		if not at.has(k): at[k] = v.size(); v.append(p)
		return at[k]
	for f in f0:
		var a: Vector3 = v0[f[0]]; var b: Vector3 = v0[f[1]]; var c: Vector3 = v0[f[2]]
		var g := func(i: int, j: int) -> int: return idx.call((a + (b - a) * (float(i) / n) + (c - a) * (float(j) / n)).normalized())
		for i in n:
			for j in n - i:
				ind.append_array([g.call(i, j), g.call(i, j + 1), g.call(i + 1, j)])
				if j < n - i - 1: ind.append_array([g.call(i + 1, j), g.call(i, j + 1), g.call(i + 1, j + 1)])
	return [v, ind]

# a bulging boulder: a ball with broad planes pressed into it, its corners left fat
static func rock(sd: int, n: int, size: Vector3, planes := 9, press := 0.78, boxy := 2.0) -> Array:
	var r := Kit.rng(sd); var b := ico(n); var v: PackedVector3Array = b[0]
	var cuts := []
	for i in planes:
		var d := Vector3(r.call() - 0.5, (r.call() - 0.42) * (0.9 if boxy <= 2.0 else 0.45), r.call() - 0.5).normalized(); cuts.append([d, lerpf(0.52, 0.80, r.call()) * (1.0 if boxy <= 2.0 else 1.22)])
	var ns := FastNoiseLite.new(); ns.seed = sd; ns.frequency = 0.9; ns.fractal_type = FastNoiseLite.FRACTAL_NONE
	for i in v.size():
		var p := v[i]
		if boxy > 2.0: p /= pow(pow(absf(p.x), boxy) + pow(absf(p.y), boxy) + pow(absf(p.z), boxy), 1.0 / boxy)
		for c in cuts:
			var o: float = p.dot(c[0]) - c[1]
			if o > 0: p -= c[0] * o * press
		p *= 1.0 + 0.10 * ns.get_noise_3dv(v[i] * 1.4)
		v[i] = p * size
	return _smooth(v, b[1], 1.1)

# a rounded block (half sizes h, corner radius rad), bulging, a little uneven
static func block(sd: int, h: Vector3, rad: float, rough := 0.05, seg := 4, bulge := 0.16) -> Array:
	var r := Kit.rng(sd); var v := PackedVector3Array(); var ind := PackedInt32Array(); var at := {}
	var ns := FastNoiseLite.new(); ns.seed = sd; ns.frequency = 0.8; ns.fractal_type = FastNoiseLite.FRACTAL_NONE
	var skew := Vector3(r.call() - 0.5, r.call() - 0.5, r.call() - 0.5) * rough * 3.0
	var ticks := [-1.0, -0.78, 0.0, 0.78, 1.0] if seg == 4 else [-1.0, 0.0, 1.0] if seg == 2 else [-1.0, -0.82, 0.82, 1.0]
	var m := ticks.size() - 1
	for ax in 3:
		for sg in [-1, 1]:
			for i in m:
				for j in m:
					var q := []
					for c in [[i, j], [i + 1, j], [i + 1, j + 1], [i, j + 1]]:
						var p := Vector3.ZERO; p[ax] = sg; p[(ax + 1) % 3] = ticks[c[0]]; p[(ax + 2) % 3] = ticks[c[1]]
						var k := Vector3i((p * 100.0).round())
						if not at.has(k):
							at[k] = v.size()
							var w := p * h; var inner := (h - Vector3.ONE * rad).max(Vector3.ZERO); var cl := w.clamp(-inner, inner)
							w = cl + (w - cl).normalized() * minf(rad, (w - cl).length()) if (w - cl).length() > 0.0001 else w
							var u := p[(ax + 1) % 3]; var t := p[(ax + 2) % 3]; w[ax] += sg * h[ax] * bulge * (1.0 - u * u) * (1.0 - t * t)
							w += w * ns.get_noise_3dv(w * 2.0) * rough * 4.0
							w += Vector3(w.y * skew.x, 0, w.y * skew.z)
							v.append(w)
						q.append(at[k])
					if sg > 0: ind.append_array([q[0], q[2], q[1], q[0], q[3], q[2]])
					else: ind.append_array([q[0], q[1], q[2], q[0], q[2], q[3]])
	return _smooth(v, ind, 0.9)

# a tube through pts [Vector3, radius], sides round it
static func tube(pts: Array, sides := 7, lumps := 0.0, caps := true) -> Array:
	var v := PackedVector3Array(); var ind := PackedInt32Array(); var m := pts.size()
	for i in m:
		var p: Vector3 = pts[i][0]; var d: Vector3 = (pts[mini(i + 1, m - 1)][0] - pts[maxi(i - 1, 0)][0]).normalized()
		var a := d.cross(Vector3(0.31, 0.2, 0.93)).normalized(); var b := a.cross(d)
		for k in sides:
			var t := k * TAU / sides; v.append(p + (a * cos(t) + b * sin(t)) * pts[i][1] * (1.0 + lumps * sin(k * 2.4 + i * 1.3)))
	for i in m - 1:
		for k in sides:
			var a := i * sides + k; var b := i * sides + (k + 1) % sides
			ind.append_array([a, b, a + sides, b, b + sides, a + sides])
	if not caps: return _smooth(v, ind, 0.5)
	var c0 := v.size(); v.append(pts[0][0]); v.append(pts[m - 1][0])
	for k in sides:
		ind.append_array([c0, (k + 1) % sides, k, c0 + 1, (m - 1) * sides + k, (m - 1) * sides + (k + 1) % sides])
	return _smooth(v, ind, 0.5)

# ---------- one mesh out of many painted shapes ----------
class Paint:
	var v := PackedVector3Array(); var n := PackedVector3Array(); var c := PackedColorArray(); var uv := PackedVector2Array(); var uv2 := PackedVector2Array(); var i := PackedInt32Array()
	var at := Transform3D.IDENTITY
	func add(s: Array, xf: Transform3D, col: Color, moss := 0.0, foot := true, cloth := 0.0, edge_k := 1.0) -> void:
		var o := v.size(); var t := at * xf; var nb := t.basis.inverse().transposed(); var lo := 1e9; var hi := -1e9
		for p in s[0]:
			var q: Vector3 = t * p; v.append(q); lo = minf(lo, q.y); hi = maxf(hi, q.y); c.append(col)
		for p in s[1]: n.append((nb * p).normalized())
		var fl := t.basis.determinant() < 0
		for k in s[0].size():
			uv.append(Vector2(moss, clampf((v[o + k].y - lo) / 1.1, 0, 1) if foot else 1.0)); uv2.append(Vector2(s[2][k] * edge_k, cloth))
		for k in range(0, s[3].size(), 3):
			if fl: i.append_array([o + s[3][k], o + s[3][k + 2], o + s[3][k + 1]])
			else: i.append_array([o + s[3][k], o + s[3][k + 1], o + s[3][k + 2]])
	func mesh() -> ArrayMesh:
		var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = v; a[Mesh.ARRAY_NORMAL] = n; a[Mesh.ARRAY_COLOR] = c; a[Mesh.ARRAY_TEX_UV] = uv; a[Mesh.ARRAY_TEX_UV2] = uv2; a[Mesh.ARRAY_INDEX] = i
		var m := ArrayMesh.new(); if v.size(): m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
		return m
static func one(s: Array, col: Color, moss := 0.0, foot := true) -> ArrayMesh:
	var p := Paint.new(); p.add(s, Transform3D.IDENTITY, col, moss, foot); return p.mesh()
static func X(pos := Vector3.ZERO, rot := Vector3.ZERO, scl := Vector3.ONE) -> Transform3D: return Kit.xf(pos, rot, scl)

const STONE := "#a8987f"; const STONE_D := "#8a7d78"; const BARK := "#6e5a4a"; const WOOD := "#97795a"; const GOLD := "#d9a840"; const HIDE := "#b79c78"; const THORN := "#4e3c42"

# a crown of leaves: sprays on the skin of a few fat clumps [centre, radius]; kind: which sprays (0..3)
static func crown(clumps: Array, per: float, size: float, kinds: Array, sd: int) -> ArrayMesh:
	var r := Kit.rng(sd); var v := PackedVector3Array(); var n := PackedVector3Array(); var c := PackedColorArray(); var uv := PackedVector2Array(); var ind := PackedInt32Array()
	var mid := Vector3.ZERO; var lo := 1e9; var hi := -1e9
	for q in clumps: mid += q[0] / clumps.size(); lo = minf(lo, q[0].y - q[1]); hi = maxf(hi, q[0].y + q[1])
	for q in clumps:
		var rad: float = q[1]; var cnt := int(per * rad * rad); var ph: float = r.call() * TAU
		for i in cnt:
			var y := 1.0 - 1.72 * (i + 0.5) / cnt; var a := i * 2.39996 + ph; var s := sqrt(1.0 - y * y)
			var d := Vector3(cos(a) * s, y, sin(a) * s)
			var p: Vector3 = q[0] + d * rad * lerpf(0.86, 1.04, r.call()) * Vector3(1, 0.88, 1)
			var buried := false
			var near := 9.0
			for w in clumps:
				if w != q: near = minf(near, p.distance_to(w[0]) / w[1])
			buried = near < 0.80
			if buried: continue
			var f := (d + Vector3(r.call() - 0.5, r.call() - 0.35, r.call() - 0.5) * 0.75).normalized()
			var rt := f.cross(Vector3(0.13, 1, 0.21)).normalized().rotated(f, r.call() * TAU); var up := rt.cross(f)
			var hs: float = size * lerpf(0.78, 1.2, r.call()); var k: int = kinds[int(r.call() * kinds.size())]
			var nn := (d * 0.72 + (p - mid).normalized() * 0.5).normalized(); var cc := Color(r.call(), clampf((p.y - lo) / (hi - lo), 0, 1), smoothstep(1.35, 0.85, near), 1)
			var o := v.size(); var u0 := Vector2(k % 2, k / 2) * 0.5
			for m in [[-1, -1], [1, -1], [1, 1], [-1, 1]]:
				v.append(p + (rt * m[0] + up * m[1]) * hs - f * hs * 0.16); n.append(nn); c.append(cc)
				uv.append(u0 + Vector2(m[0] * 0.485 + 0.5, m[1] * 0.485 + 0.5) * 0.5)
			ind.append_array([o, o + 2, o + 1, o, o + 3, o + 2])
	var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = v; a[Mesh.ARRAY_NORMAL] = n; a[Mesh.ARRAY_COLOR] = c; a[Mesh.ARRAY_TEX_UV] = uv; a[Mesh.ARRAY_INDEX] = ind
	var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); return m

static func tree_shape(sd: int, tall: float, wide: float) -> Dictionary:   # {wood, leaf, core}: a stout crooked trunk, a crown of round clumps
	var r := Kit.rng(sd); var P := Paint.new(); var bend := Vector3(r.call() - 0.5, 0, r.call() - 0.5) * tall * 0.22
	var pts := [[Vector3(0, -0.5, 0), 0.62], [Vector3(0, 0.12, 0), 0.44], [bend * 0.2 + Vector3(0, tall * 0.17, 0), 0.31], [bend * 0.7 + Vector3(0, tall * 0.34, 0), 0.27], [bend + Vector3(0, tall * 0.54, 0), 0.2]]
	P.add(tube(pts, 7, 0.10, false), Transform3D.IDENTITY, Color(BARK), 0.3)
	for i in 4:
		var a: float = i * 1.7 + r.call(); P.add(tube([[Vector3(0, 0.34, 0), 0.2], [Vector3(cos(a) * 0.5, 0.06, sin(a) * 0.5), 0.16], [Vector3(cos(a) * 1.0, -0.22, sin(a) * 1.0), 0.05]], 4, 0.0, false), Transform3D.IDENTITY, Color(BARK), 0.5)
	var top := bend + Vector3(0, tall * 0.62, 0); var cl := [[top + Vector3(0, tall * 0.13, 0), wide * 0.60]]
	var m := 5
	for i in m:
		var a: float = i * TAU / m + r.call() * 0.5; var o: float = wide * lerpf(0.50, 0.66, r.call())
		var p := top + Vector3(cos(a) * o, lerpf(-0.13, 0.05, r.call()) * tall, sin(a) * o); cl.append([p, wide * lerpf(0.36, 0.50, r.call())])
		P.add(tube([[pts[3][0], 0.14], [p - Vector3(0, wide * 0.2, 0), 0.07]], 3, 0.0, false), Transform3D.IDENTITY, Color(BARK))
	return {"wood": P.mesh(), "leaf": crown(cl, 78.0 / (wide * wide), wide * 0.36, [0, 1, 0, 1, 3], sd + 1), "core": core_of(cl)}

# the dark inside of a crown, which also throws its shadow
static func core_of(cl: Array) -> ArrayMesh:
	var P := Paint.new(); var b := ico(1); var s := _smooth(b[0], b[1], 0.0)
	for q in cl: P.add(s, X(q[0], Vector3(0.3, q[0].x, 0), Vector3(1, 0.88, 1) * q[1] * 0.90), Color("#26352f"), 0.0, false, 0.0, 0.0)
	return P.mesh()

static func tuft_mesh(blades: int, tall: float, wide: float, spread: float, sd: int) -> ArrayMesh:
	var r := Kit.rng(sd); var v := PackedVector3Array(); var uv := PackedVector2Array(); var ind := PackedInt32Array()
	for i in blades:
		var a: float = i * 2.4 + r.call(); var d := Vector3(cos(a), 0, sin(a)); var s := Vector3(-d.z, 0, d.x)
		s = (s + Vector3(0.8 * signf(s.x + 0.001), 0, 0)).normalized()
		var h: float = tall * lerpf(0.65, 1.1, r.call()); var w: float = wide * lerpf(0.8, 1.2, r.call()); var o: Vector3 = d * spread * r.call(); var u := 0.0 if r.call() < 0.5 else 1.0
		var b := v.size(); var ln: float = lerpf(0.15, 0.55, r.call()) * h
		v.append_array([o, o + d * ln * 0.3 + Vector3(0, h * 0.5, 0) - s * w, o + d * ln * 0.3 + Vector3(0, h * 0.5, 0) + s * w, o + d * ln + Vector3(0, h, 0)])
		uv.append_array([Vector2(u, 0), Vector2(u, 0.5), Vector2(u, 0.5), Vector2(u, 1)])
		ind.append_array([b, b + 2, b + 1, b + 1, b + 2, b + 3])
	var ar := []; ar.resize(Mesh.ARRAY_MAX); ar[Mesh.ARRAY_VERTEX] = v; ar[Mesh.ARRAY_TEX_UV] = uv; ar[Mesh.ARRAY_INDEX] = ind
	var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, ar); return m

static func _flower_mesh() -> ArrayMesh:
	var P := Paint.new(); var up := Vector3(0, 1, 0)
	var kite := func(a: Vector3, b: Vector3, c: Vector3, d: Vector3) -> Array: return [PackedVector3Array([a, b, c, d]), PackedVector3Array([up, up, up, up]), PackedFloat32Array([0, 0, 0, 0]), PackedInt32Array([0, 1, 2, 0, 2, 3])]
	P.add(kite.call(Vector3(-0.03, 0, 0.03), Vector3(0, 0.36, 0.02), Vector3(0.03, 0, 0), Vector3(0, 0, 0)), Transform3D.IDENTITY, Color("#5f7d44"))
	for i in 5: P.add(kite.call(Vector3(0.02, 0.0, 0), Vector3(0.12, 0.05, -0.08), Vector3(0.23, 0.03, 0), Vector3(0.12, 0.05, 0.08)), X(Vector3(0, 0.37, 0), Vector3(0, i * TAU / 5, 0)), Color.WHITE, 0.0, false)
	return P.mesh()

# beds in a cliff rock: it steps in and out as it rises
static func _strata(s: Array) -> Array:
	var v: PackedVector3Array = s[0]
	for i in v.size():
		var p := v[i]; var k := 1.0 + 0.075 * sin(p.y * 7.0 + sin(p.x * 3.0 + p.z * 2.0) * 0.9); v[i] = Vector3(p.x * k * (1.0 - 0.06 * p.y), p.y if p.y < 0.55 else 0.55 + (p.y - 0.55) * 0.25, p.z * k * (1.0 - 0.10 * p.y))
	return _smooth(v, s[3], 1.5)

static func _banner(P: Paint) -> void:
	P.add(tube([[Vector3(0, -0.4, 0), 0.15], [Vector3(0.03, 1.7, 0), 0.12], [Vector3(-0.02, 3.55, 0), 0.10]], 6, 0.05), Transform3D.IDENTITY, Color(WOOD).darkened(0.1))
	P.add(tube([[Vector3(-0.86, 3.22, 0.08), 0.05], [Vector3(-0.78, 3.24, 0.08), 0.09], [Vector3(0.78, 3.30, 0.08), 0.09], [Vector3(0.86, 3.30, 0.08), 0.05]], 6), Transform3D.IDENTITY, Color(WOOD), 0.0, false)
	P.add(rock(3, 1, Vector3(0.17, 0.22, 0.17), 4), X(Vector3(-0.02, 3.72, 0)), Color(GOLD), 0.0, false)
	for sx in [-1, 1]: P.add(rock(4, 1, Vector3.ONE * 0.12, 3), X(Vector3(sx * 0.9, 3.27, 0.08)), Color(GOLD), 0.0, false)
	# the cloth hangs in two fat folds and ends in a tongue
	for lay in 2:
		var v := PackedVector3Array(); var ind := PackedInt32Array(); var nx := 6; var ny := 6
		for j in ny + 1:
			for i in nx + 1:
				var u := i / float(nx) * 2 - 1; var t := j / float(ny); var ln := 1.75 + 0.42 * (1.0 - absf(u)) if lay == 1 else 1.95 + 0.5 * (1.0 - absf(u))
				var wd := 0.60 if lay == 1 else 0.72
				v.append(Vector3(u * wd * (1.0 - 0.10 * t), 3.24 - t * ln, 0.17 + lay * 0.035 + 0.09 * sin(u * 5.0 + 0.6) * t + 0.16 * t * t))
		for j in ny:
			for i in nx:
				var a := j * (nx + 1) + i; ind.append_array([a, a + 1, a + nx + 1, a + 1, a + nx + 2, a + nx + 1])
		P.add(_smooth(v, ind, 0.4), Transform3D.IDENTITY, SIDE if lay else Color(GOLD), 0.0, false, 0.6, 0.6)
	P.add(block(9, Vector3(0.25, 0.25, 0.07), 0.05, 0.03, 3), X(Vector3(0, 2.46, 0.30), Vector3(-0.1, 0, PI / 4)), Color(GOLD).lightened(0.15), 0.0, false)

static func _tent(P: Paint) -> void:
	var sides := 9; var prof := [[2.05, -0.1], [1.92, 0.55], [1.80, 1.02], [1.98, 1.12], [1.22, 1.72], [0.62, 2.42], [0.22, 3.15]]
	for k in sides:                                                       # gores in turn: the side's cloth and pale hide, each swelling between its ropes
		var v := PackedVector3Array(); var ind := PackedInt32Array(); var m := 3
		for j in prof.size():
			for i in m + 1:
				var t := i / float(m); var a := (k + t) * TAU / sides; var sag: float = sin(t * PI) * (0.10 if j < 3 else -0.07 if j > 3 else 0.12) * minf(1.0, prof[j][0])
				var scal := (sin(t * PI) * -0.16) if j == 3 else 0.0
				v.append(Vector3(cos(a) * (prof[j][0] + sag), prof[j][1] + scal, sin(a) * (prof[j][0] + sag)))
		for j in prof.size() - 1:
			for i in m: var a := j * (m + 1) + i; ind.append_array([a, a + 1, a + m + 1, a + 1, a + m + 2, a + m + 1])
		var up := _smooth(v, ind, 0.5); var c := SIDE if k % 2 == 0 else Color(HIDE)
		if k == 2: c = Color("#2a2028")                                # the way in
		P.add(up, Transform3D.IDENTITY, c, 0.0, true, 0.0, 0.7)
		var an := k * TAU / sides; var pts := []
		for j in range(3, prof.size()): pts.append([Vector3(cos(an) * (prof[j][0] + 0.02), prof[j][1] + 0.02, sin(an) * (prof[j][0] + 0.02)), 0.055])
		P.add(tube(pts, 3, 0.0, false), Transform3D.IDENTITY, Color(GOLD).darkened(0.12), 0.0, false)
		P.add(tube([[Vector3(cos(an) * 1.98, 1.1, sin(an) * 1.98), 0.04], [Vector3(cos(an) * 2.75, -0.05, sin(an) * 2.75), 0.04]], 3, 0.0, false), Transform3D.IDENTITY, Color("#8d7355"), 0.0, false)
	P.add(tube([[Vector3(0, 2.8, 0), 0.10], [Vector3(0, 4.0, 0), 0.07], [Vector3(0, 4.15, 0), 0.02]], 5), Transform3D.IDENTITY, Color(WOOD), 0.0, false)
	P.add(rock(3, 2, Vector3(0.28, 0.18, 0.28), 4), X(Vector3(0, 3.2, 0)), Color(GOLD), 0.0, false)

# the landmark: a broken moon gate of great blocks, the stone sun that hung in it half sunk at its foot
static func _ruin(r: RandomNumberGenerator) -> ArrayMesh:
	var P := Paint.new()
	var B := [block(5, Vector3(0.62, 0.42, 0.62), 0.16, 0.05, 3), block(6, Vector3(0.62, 0.42, 0.62), 0.16, 0.06, 3), block(7, Vector3(0.62, 0.42, 0.62), 0.18, 0.05, 3)]
	var st := Color(STONE).lightened(0.06)
	for sx in [-1, 1]:
		P.add(B[0], X(Vector3(sx * 2.25, 0.25, 0), Vector3.ZERO, Vector3(1.55, 1.0, 1.6)), st.darkened(0.08), 0.5)
		for j in 3: P.add(B[j], X(Vector3(sx * 2.25 + r.randf_range(-0.05, 0.05), 0.98 + j * 0.80, 0), Vector3(0, r.randf_range(-0.06, 0.06), 0), Vector3(1.12, 1.0, 1.15)), st * r.randf_range(0.92, 1.04), 0.25, false)
	for i in 11:
		var a := PI * (i + 0.5) / 11.0
		if i in [7, 8]: continue                                                     # fallen out
		P.add(B[i % 3], X(Vector3(-cos(a) * 2.25, 3.35 + sin(a) * 2.2, 0), Vector3(0, 0, -(a - PI / 2)), Vector3(0.62, 1.25 if i == 5 else 1.02, 1.12)), st * r.randf_range(0.92, 1.05), 0.8, false)
	for q in [[1.4, 0.3, 2.2, 0.5, 0.3], [3.5, 0.2, 1.5, 1.2, 0.1], [-3.6, 0.1, 1.2, 0.4, 0.2], [4.3, 0.1, -0.4, 2.0, -0.2]]:
		P.add(B[1], X(Vector3(q[0], q[1], q[2]), Vector3(q[4], q[3], q[4] * 0.7), Vector3(0.72, 0.9, 0.9)), st * 0.95, 0.9)
	P.add(tube([[Vector3(0, 0, -0.16), 1.0], [Vector3(0, 0, -0.10), 1.16], [Vector3(0, 0, 0.10), 1.16], [Vector3(0, 0, 0.16), 1.0]], 14), X(Vector3(0.2, 0.62, 0.5), Vector3(-0.42, 0.25, 0.2)), Color("#c2a05c"), 0.35)
	for i in 8: P.add(block(7, Vector3(0.62, 0.42, 0.62), 0.18, 0.05, 3), X(Vector3(0.2, 0.62, 0.5) + Vector3(cos(i * TAU / 8) * 0.8, sin(i * TAU / 8) * 0.74, 0.2 + sin(i * TAU / 8) * 0.34), Vector3(-0.42, 0.25, i * TAU / 8), Vector3(0.24, 0.16, 0.12)), Color("#d9bb74"), 0.0, false)
	return P.mesh()

static func _stump(r: RandomNumberGenerator) -> ArrayMesh:      # of a giant
	var P := Paint.new()
	P.add(tube([[Vector3(0, -0.5, 0), 1.75], [Vector3(0, 0.1, 0), 1.38], [Vector3(0.03, 0.7, 0), 1.10], [Vector3(0.05, 1.25, 0), 1.08], [Vector3(0.05, 1.36, 0), 0.98]], 12, 0.05), Transform3D.IDENTITY, Color(BARK), 0.25)
	P.add(tube([[Vector3(0.05, 1.33, 0), 0.92], [Vector3(0.05, 1.42, 0), 0.86], [Vector3(0.05, 1.43, 0), 0.5]], 12), Transform3D.IDENTITY, Color("#c49a66"), 0.0, false)
	P.add(tube([[Vector3(0.1, 1.42, 0.05), 0.50], [Vector3(0.1, 1.455, 0.05), 0.46]], 10), Transform3D.IDENTITY, Color("#a87c50"), 0.0, false)
	P.add(tube([[Vector3(0.1, 1.45, 0.05), 0.24], [Vector3(0.1, 1.48, 0.05), 0.20]], 8), Transform3D.IDENTITY, Color("#cfa873"), 0.0, false)
	for i in 6:
		var a := i * 1.05 + r.randf_range(-0.2, 0.2); var o := Vector3(cos(a), 0, sin(a)); var ln := r.randf_range(2.0, 3.0)
		P.add(tube([[o * 0.8 + Vector3(0, 0.55, 0), 0.42], [o * 1.4 + Vector3(0, 0.12, 0), 0.32], [o * ln + Vector3(0, -0.35, 0), 0.10]], 6), Transform3D.IDENTITY, Color(BARK), 0.5)
	return P.mesh()

static func _thorns(r: RandomNumberGenerator) -> ArrayMesh:
	var P := Paint.new()
	for i in 7:
		var a := r.randf_range(0, TAU); var d := Vector3(cos(a), 0, sin(a) * 0.8); var ln := r.randf_range(1.8, 3.4); var h := r.randf_range(0.8, 1.9); var pts := []; var o := Vector3(r.randf_range(-0.8, 0.8), 0, r.randf_range(-0.8, 0.8))
		for k in 7:
			var t := k / 6.0; pts.append([o + d * ln * (t - 0.3) + Vector3(sin(t * 6 + a) * 0.30, sin(t * PI) * h - 0.25, cos(t * 5 + a) * 0.28), 0.165 - 0.125 * absf(t * 2 - 1)])
		P.add(tube(pts, 4, 0.0, false), Transform3D.IDENTITY, Color(THORN).lightened(r.randf_range(0, 0.12)), 0.0)
		for k in range(1, 6):
			for j in 1 + k % 2:
				var c: Vector3 = pts[k][0]; var u := Vector3(r.randf_range(-1, 1), r.randf_range(0.1, 1), r.randf_range(-1, 1)).normalized()
				P.add(tube([[c, 0.10], [c + u * 0.52, 0.006]], 3, 0.0, false), Transform3D.IDENTITY, Color("#7d6558"), 0.0, false)
	return P.mesh()

# every shape by its name. _s: a plain one that only throws the shadow
static func all() -> Dictionary:
	var o := {}; var r := RandomNumberGenerator.new(); r.seed = 7; var I := Transform3D.IDENTITY; var P: Paint
	for i in 3:
		var big := [31 + i * 5, Vector3(1.15, 0.95, 1.0)]
		o["rock%d" % i] = one(rock(big[0], 3, big[1], 10), Color(STONE).lerp(Color(STONE_D), 0.4), 0.95)
		o["rock%d_s" % i] = one(rock(big[0], 1, big[1] * 0.97, 10), Color.WHITE)
		o["pebble%d" % i] = one(rock(big[0], 2, big[1], 10), Color(STONE).lerp(Color(STONE_D), 0.4), 0.95)
		o["cliff%d" % i] = one(_strata(rock(61 + i * 9, 4, Vector3.ONE, 9, 0.85, 4.5)), Color("#8f8276"))
		o["cliff%d_s" % i] = one(_strata(rock(61 + i * 9, 2, Vector3.ONE * 0.94, 9, 0.85, 4.5)), Color.WHITE)
		o["block%d" % i] = one(block(11 + i, Vector3.ONE, 0.62, 0.05, 4, 0.10), Color("#a08d70"))
		var t := tree_shape(71 + i * 3, [5.2, 5.8, 4.6][i], [2.3, 2.1, 2.5][i])
		for k in t: o["tree%d_%s" % [i, k]] = t[k]
	for i in 2:
		var cl := [[Vector3(0, 0.45, 0), 0.85], [Vector3(0.75, 0.3, 0.2), 0.6], [Vector3(-0.6, 0.32, 0.35), 0.62], [Vector3(-0.1, 0.35, -0.6), 0.6]] if i == 0 else [[Vector3(0, 0.55, 0), 0.75], [Vector3(-0.65, 0.3, -0.1), 0.6], [Vector3(0.4, 0.28, 0.5), 0.55]]
		o["bush%d_leaf" % i] = crown(cl, 24.0, 0.46, [2, 3] if i else [0, 1], 91 + i); o["bush%d_core" % i] = core_of(cl)
		o["tuft%d" % i] = tuft_mesh(6 + i * 2, 0.62, 0.095, 0.28, 8 + i)
		o["thorn%d" % i] = _thorns(r)
	o.reed = tuft_mesh(8, 1.25, 0.07, 0.32, 5)
	o.flower = _flower_mesh()
	o.ruin = _ruin(r); o.stump = _stump(r)
	P = Paint.new(); _banner(P); o.banner = P.mesh()
	P = Paint.new(); _tent(P); o.tent = P.mesh()
	o.post = one(tube([[Vector3(0, -0.4, 0), 0.17], [Vector3(0, 0.6, 0), 0.15], [Vector3(0, 1, 0), 0.12], [Vector3(0, 1.1, 0), 0.05]], 6, 0.05), Color(WOOD), 0.3)
	o.rail = one(tube([[Vector3(-0.5, 0, 0), 0.07], [Vector3(0, 0, 0), 0.10], [Vector3(0.5, 0, 0), 0.07]], 5), Color(WOOD).lightened(0.06), 0.2, false)       # 1 long
	o.stake = one(tube([[Vector3(0, -0.2, 0), 0.26], [Vector3(0, 2.0, 0), 0.23], [Vector3(0, 2.5, 0), 0.17], [Vector3(0, 3.05, 0), 0.01]], 6, 0.06), Color(BARK).lerp(Color(WOOD), 0.3), 0.15)
	P = Paint.new()
	for i in 5: var a := i * TAU / 5; P.add(tube([[Vector3(cos(a) * 0.62, 0.06, sin(a) * 0.62), 0.11], [Vector3(cos(a) * -0.05, 0.62, sin(a) * -0.05), 0.08]], 5), I, Color("#4a342e"), 0.0, false)
	o.logs = P.mesh()
	o.flame = one(tube([[Vector3(0, 0, 0), 0.16], [Vector3(0.02, 0.18, 0), 0.33], [Vector3(-0.03, 0.45, 0), 0.30], [Vector3(0.05, 0.85, 0), 0.16], [Vector3(0.12, 1.30, 0), 0.015]], 8), Color.WHITE)
	return o
