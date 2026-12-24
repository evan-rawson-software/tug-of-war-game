# The Grim Steel modelling bench: chamfered blocks, bent and tapered tubes, cut boulders, sheets of cloth, cards. Everything goes into one mesh with
# a tangent along u, a tint (COLOR.rgb), height above its own foot (COLOR.a, for mud and contact shade) and its material (UV2.x, see props.gdshader:
# 0 wood 1 bark 2 rock 3 cloth 4 metal 5 thatch 6 char 7 hide, 8 9 10 cloth, hide and wood in a side's colour; UV2.y how burnt).
# Used by bake.gd only: the game loads pieces.res.
extends RefCounted

enum { WOOD, BARK, ROCK, CLOTH, METAL, THATCH, CHAR, HIDE, TEAM_CLOTH, TEAM_HIDE, TEAM_WOOD }
var v := PackedVector3Array(); var n := PackedVector3Array(); var t := PackedFloat32Array()
var uv := PackedVector2Array(); var uv2 := PackedVector2Array(); var c := PackedColorArray(); var ind := PackedInt32Array()
var X := Transform3D.IDENTITY      # where the next piece goes
var stack: Array = []
var r: Callable
var burn := 0.0

func _init(rnd: Callable) -> void: r = rnd
func push(pos := Vector3.ZERO, rot := Vector3.ZERO, s := 1.0) -> void:
	stack.push_back(X); X = X * Transform3D(Basis.from_euler(rot).scaled_local(Vector3.ONE * s), pos)
func pop() -> void: X = stack.pop_back()
func rr(a: float, b: float) -> float: return lerpf(a, b, r.call())

func _vert(p: Vector3, nn: Vector3, tt: Vector3, bt: Vector3, u: Vector2, layer: int, col: Color) -> void:
	v.append(X * p); var N := (X.basis * nn).normalized(); var T := (X.basis * tt).normalized()
	n.append(N); t.append_array([T.x, T.y, T.z, 1.0 if nn.cross(tt).dot(bt) >= 0 else -1.0])
	uv.append(u); uv2.append(Vector2(layer, burn)); c.append(col)

# a flat face from its corners (in order round it), textured so u runs along udir
func face(pts: Array, udir: Vector3, layer: int, col: Color, off := Vector2.ZERO, scl := 0.4) -> void:
	var nn: Vector3 = (pts[1] - pts[0]).cross(pts[2] - pts[0])
	if nn.length_squared() < 1e-12: return
	nn = nn.normalized()
	var tt := (udir - nn * nn.dot(udir)); tt = tt.normalized() if tt.length() > 0.05 else (Vector3.UP - nn * nn.y).normalized()
	var bt := nn.cross(tt)
	var o := v.size()
	for p in pts: _vert(p, nn, tt, bt, off + Vector2(p.dot(tt), p.dot(bt)) * scl, layer, col)
	for i in range(1, pts.size() - 1): ind.append_array([o, o + i + 1, o + i])

# a chamfered block, w along x, h along y, d along z; rough: how far its corners wander. grain: the texture's v runs along this axis
func block(w: float, h: float, d: float, bev: float, layer: int, col: Color, rough := 0.0, grain := Vector3.RIGHT) -> void:
	var hs := Vector3(w, h, d) * 0.5
	var P := {}
	for sx in [-1, 1]: for sy in [-1, 1]: for sz in [-1, 1]:
		var s := Vector3(sx, sy, sz)
		var j := Vector3(rr(-1, 1), rr(-1, 1), rr(-1, 1)) * rough
		for a in 3:                       # each corner becomes three points, one on each face
			var q := hs - Vector3.ONE * bev; q[a] = hs[a]
			P[[s, a]] = q * s + j
	var off := Vector2(rr(0, 5), rr(0, 5))
	var gu := func(nn: Vector3) -> Vector3: return grain.cross(nn) if absf(grain.dot(nn)) < 0.9 else Vector3.UP.cross(nn) + Vector3.RIGHT * 0.3
	for a in 3:
		var b := (a + 1) % 3; var e := (a + 2) % 3
		for sg in [-1, 1]:
			var pts := []
			for k in [[-1, -1], [1, -1], [1, 1], [-1, 1]]:
				var s := Vector3.ZERO; s[a] = sg; s[b] = k[0]; s[e] = k[1]; pts.append(P[[s, a]])
			if sg < 0: pts.reverse()
			var nn := Vector3.ZERO; nn[a] = sg
			face(pts, gu.call(nn), layer, col, off)
	if bev <= 0: return
	for a in 3:                           # the twelve edges
		var b := (a + 1) % 3; var e := (a + 2) % 3
		for sb in [-1, 1]: for se in [-1, 1]:
			var s0 := Vector3.ZERO; s0[a] = -1; s0[b] = sb; s0[e] = se
			var s1 := s0; s1[a] = 1
			var pts := [P[[s0, b]], P[[s1, b]], P[[s1, e]], P[[s0, e]]]
			var nn := Vector3.ZERO; nn[b] = sb; nn[e] = se
			if (pts[1] - pts[0]).cross(pts[2] - pts[0]).dot(nn) < 0: pts.reverse()
			face(pts, gu.call(nn.normalized()), layer, col.lightened(0.10), off)
	for sx in [-1, 1]: for sy in [-1, 1]: for sz in [-1, 1]:
		var s := Vector3(sx, sy, sz)
		var pts := [P[[s, 0]], P[[s, 1]], P[[s, 2]]]
		if (pts[1] - pts[0]).cross(pts[2] - pts[0]).dot(s) < 0: pts.reverse()
		face(pts, Vector3.RIGHT, layer, col.lightened(0.10), off)

# a squared timber or plank from a to b, w wide and h thick (h along up)
func beam(a: Vector3, b: Vector3, w: float, h: float, layer: int, col: Color, up := Vector3.UP, bev := 0.02, rough := 0.01) -> void:
	if minf(w, h) < 0.13: bev = 0.0        # nobody sees the chamfer of a thin one
	var d := b - a; var L := d.length()
	if L < 1e-3: return
	var x := d / L; var z := x.cross(up)
	if z.length() < 0.05: z = x.cross(Vector3.RIGHT)
	z = z.normalized(); var y := z.cross(x)
	stack.push_back(X); X = X * Transform3D(Basis(x, y, z), (a + b) * 0.5)
	block(L, h, w, minf(bev, minf(w, h) * 0.3), layer, col, rough); pop()

# a round tapering tube along pts, rad at each point (0 closes it to a tip); u goes round, v along
func tube(pts: Array, rad: Array, sides: int, layer: int, col: Color, caps := true, capcol := Color(0, 0, 0, 0), wob := 0.0, vs := 0.4) -> void:
	var o := v.size(); var m := pts.size(); var along := rr(0, 4)
	var frame := Vector3.UP if absf((pts[m - 1] - pts[0]).normalized().y) < 0.9 else Vector3.RIGHT
	var bump := []; for i in sides: bump.append(1.0 + rr(-wob, wob))
	bump.append(bump[0])
	var turns := maxf(1.0, roundf(TAU * maxf(rad[0], rad[m / 2]) * 0.55))
	for i in m:
		var dir: Vector3 = (pts[mini(i + 1, m - 1)] - pts[maxi(i - 1, 0)]).normalized()
		var e1 := (frame - dir * dir.dot(frame)).normalized(); frame = e1
		var e2 := dir.cross(e1)
		if i: along += pts[i].distance_to(pts[i - 1]) * vs
		for k in sides + 1:
			var a := float(k) / sides * TAU
			var q := e1 * cos(a) + e2 * sin(a)
			_vert(pts[i] + q * rad[i] * bump[k], q, e2 * cos(a) - e1 * sin(a), dir, Vector2(float(k) / sides * turns * 0.5, along), layer, col)
	for i in m - 1:
		for k in sides:
			var a := o + i * (sides + 1) + k; var b := a + sides + 1
			ind.append_array([a, b, a + 1, a + 1, b, b + 1])
	if not caps: return
	for e in [0, m - 1]:
		if rad[e] < 0.004: continue
		var ring := []
		for k in sides: ring.append(X.affine_inverse() * v[o + e * (sides + 1) + k])
		if e == 0: ring.reverse()
		face(ring, Vector3.RIGHT + Vector3.FORWARD * 0.2, layer, col if capcol.a == 0 else capcol)

func rod(a: Vector3, b: Vector3, ra: float, rb: float, sides: int, layer: int, col: Color, wob := 0.0) -> void: tube([a, b], [ra, rb], sides, layer, col, true, Color(0, 0, 0, 0), wob)

# a boulder: a ball of points pulled about by noise, then cut flat by a few planes, so it has broad faces and worn corners
static var _ico := {}
static func ico(det: int) -> Array:
	if _ico.has(det): return _ico[det]
	var g := (1.0 + sqrt(5.0)) / 2.0
	var P := [Vector3(-1, g, 0), Vector3(1, g, 0), Vector3(-1, -g, 0), Vector3(1, -g, 0), Vector3(0, -1, g), Vector3(0, 1, g), Vector3(0, -1, -g), Vector3(0, 1, -g), Vector3(g, 0, -1), Vector3(g, 0, 1), Vector3(-g, 0, -1), Vector3(-g, 0, 1)]
	for i in 12: P[i] = P[i].normalized()
	var F := [[0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11], [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6], [7, 1, 8], [3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9], [4, 9, 5], [2, 4, 11], [6, 2, 10], [8, 6, 7], [9, 8, 1]]
	for q in det:
		var mid := {}; var G := []
		for f in F:
			var m := []
			for k in 3:
				var a: int = f[k]; var b: int = f[(k + 1) % 3]; var key := Vector2i(mini(a, b), maxi(a, b))
				if not mid.has(key): mid[key] = P.size(); P.append((P[a] + P[b]).normalized())
				m.append(mid[key])
			G.append_array([[f[0], m[0], m[2]], [f[1], m[1], m[0]], [f[2], m[2], m[1]], [m[0], m[1], m[2]]])
		F = G
	_ico[det] = [P, F]
	return _ico[det]
static var _bump: FastNoiseLite
func rock(s: Vector3, det: int, col: Color, cuts := 9, layer := ROCK, amt := 0.22) -> void:
	if _bump == null: _bump = FastNoiseLite.new(); _bump.frequency = 0.9
	var B := ico(det); var P: Array = []; var off := Vector3(rr(-50, 50), rr(-50, 50), rr(-50, 50))
	var planes := []
	for i in cuts: planes.append([Vector3(rr(-1, 1), rr(-0.5, 1), rr(-1, 1)).normalized(), rr(0.62, 0.88)])
	for p in B[0]:
		var q: Vector3 = p * (1.0 + _bump.get_noise_3dv(p + off) * amt * 2.0)
		for pl in planes:
			var ov: float = q.dot(pl[0]) - pl[1]
			if ov > 0: q -= pl[0] * ov * 0.93
		P.append(q * s)
	var N := []; N.resize(P.size()); N.fill(Vector3.ZERO)
	for f in B[1]:
		var nn: Vector3 = (P[f[1]] - P[f[0]]).cross(P[f[2]] - P[f[0]])
		for k in 3: N[f[k]] += nn
	var o := v.size(); var u0 := Vector2(rr(0, 5), rr(0, 5))
	for i in P.size():
		var nn: Vector3 = N[i].normalized(); if nn.dot(P[i]) < 0: nn = -nn
		var d: Vector3 = B[0][i]
		var tt := Vector3(nn.z, 0, -nn.x) if absf(nn.y) < 0.98 else Vector3.RIGHT
		_vert(P[i], nn, tt.normalized(), Vector3.UP, u0 + Vector2(P[i].x + P[i].y * 0.6, P[i].z + P[i].y * 0.7) * 0.34, layer, col)
	var flip: bool = (P[B[1][0][1]] - P[B[1][0][0]]).cross(P[B[1][0][2]] - P[B[1][0][0]]).dot(P[B[1][0][0]]) > 0
	for f in B[1]:
		if flip: ind.append_array([o + f[0], o + f[2], o + f[1]])
		else: ind.append_array([o + f[0], o + f[1], o + f[2]])

# a sheet: f(u, w) gives a point, nu x nw squares
func sheet(f: Callable, nu: int, nw: int, layer: int, col: Callable, size: Vector2, both := true) -> void:
	for sd in ([1, -1] if both else [1]):
		var o := v.size()
		for j in nw + 1: for i in nu + 1:
			var a := float(i) / nu; var b := float(j) / nw; var e := 0.02
			var p: Vector3 = f.call(a, b)
			var du: Vector3 = f.call(a + e, b) - f.call(a - e, b); var dv: Vector3 = f.call(a, b + e) - f.call(a, b - e)
			var nn: Vector3 = du.cross(dv).normalized() * float(sd)
			_vert(p + nn * 0.008, nn, du, dv, Vector2(a * size.x, b * size.y) * 0.5, layer, col.call(a, b))
		for j in nw: for i in nu:
			var a := o + j * (nu + 1) + i; var b := a + nu + 1
			if sd > 0: ind.append_array([a, b, a + 1, a + 1, b, b + 1])
			else: ind.append_array([a, a + 1, b, a + 1, b + 1, b])

# a card seen from both sides: its left middle at a, out along d, wide across s; rect: which part of the picture
func card(a: Vector3, d: Vector3, s: Vector3, rect: Rect2, col: Color, droop := 0.0, segs := 2) -> void:
	var o := v.size(); var L := d.length()
	for i in segs + 1:
		var k := float(i) / segs
		var p := a + d * k + Vector3.DOWN * droop * L * k * k
		var dir := (d / L + Vector3.DOWN * droop * 2 * k).normalized()
		for w in [-1, 1]:
			_vert(p + s * 0.5 * w, dir.cross(s).normalized() * -1.0 if dir.cross(s).y < 0 else dir.cross(s).normalized(), dir, s, Vector2(rect.position.x + rect.size.x * k, rect.position.y + rect.size.y * (0.5 + 0.5 * w)), 0, col)
	for i in segs:
		var b := o + i * 2
		ind.append_array([b, b + 1, b + 2, b + 1, b + 3, b + 2])

# how high up mud and shade climb. foot: the height that counts as the ground
func shade(foot := 0.0, high := 0.7): for i in v.size(): c[i].a = clampf((v[i].y - foot) / high, 0.0, 1.0); return self
# what faces the ground is never seen by a camera that looks down
func strip(low := -0.6):
	var keep := PackedInt32Array()
	for i in range(0, ind.size(), 3):
		if (n[ind[i]] + n[ind[i + 1]] + n[ind[i + 2]]).y / 3.0 > low: keep.append_array([ind[i], ind[i + 1], ind[i + 2]])
	var to := {}; var q = get_script().new(r)
	for i in keep:
		if not to.has(i):
			to[i] = q.v.size(); q.v.append(v[i]); q.n.append(n[i]); q.t.append_array(t.slice(i * 4, i * 4 + 4)); q.uv.append(uv[i]); q.uv2.append(uv2[i]); q.c.append(c[i])
		q.ind.append(to[i])
	return q
func add(o) -> void:
	var k := v.size(); v.append_array(o.v); n.append_array(o.n); t.append_array(o.t); uv.append_array(o.uv); uv2.append_array(o.uv2); c.append_array(o.c)
	for i in o.ind: ind.append(i + k)
func mesh() -> ArrayMesh:
	var a := []; a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = v; a[Mesh.ARRAY_NORMAL] = n; a[Mesh.ARRAY_TANGENT] = t; a[Mesh.ARRAY_TEX_UV] = uv; a[Mesh.ARRAY_TEX_UV2] = uv2; a[Mesh.ARRAY_COLOR] = c; a[Mesh.ARRAY_INDEX] = ind
	var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES)
	return m
