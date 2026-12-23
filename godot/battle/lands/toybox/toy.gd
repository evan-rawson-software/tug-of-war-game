# Toy Box modelling kit: bevelled blocks, turned (lathe) pieces, thick cut-outs and swept rails, merged into a few big meshes.
# One material for all (toy.gdshader): COLOR = paint, UV = (material kind, height of the ground it stands on), UV2 = wood grain.
extends RefCounted

const PLASTIC := 0.0
const PAINT := 1.0      # lacquered wood, a little grain
const WOOD := 2.0       # bare wood
const FELT := 3.0
const PLY := 4.0        # the cut edge of plywood
const BRASS := 5.0
const FIRE := 6.0
const TURF := 7.0       # flocked top of a ground plate, with jigsaw seams

static var _p := {}         # pieces made so far: [points, normals, grain, triangles, [shadow points, shadow triangles], how thick, how long]
static var _dark: StandardMaterial3D
var chunks := {}            # strip along x -> what stands there: [piece, transform, colour, (kind, ground), grain offset]
var shades := {}            # the same for what throws a shadow
var chunk_w := 1e9
var ground := 0.0
var cast := true            # small things don't throw a shadow
var r: Callable
var _stack: Array[Transform3D] = [Transform3D.IDENTITY]

static func xf(pos := Vector3.ZERO, rot := Vector3.ZERO, scl := Vector3.ONE) -> Transform3D:
	return Transform3D(Basis.from_euler(rot, EULER_ORDER_YXZ).scaled_local(scl), pos)
func push(pos := Vector3.ZERO, rot := Vector3.ZERO, scl := Vector3.ONE) -> void: _stack.push_back(_stack.back() * xf(pos, rot, scl))
func pop() -> void: _stack.pop_back()
# stands a piece on ground level y: its feet darken from there
func stand(x: float, y: float, z: float, ry := 0.0, s := 1.0) -> void: ground = y; push(Vector3(x, y, z), Vector3(0, ry, 0), Vector3.ONE * s)

func add(p: Array, col, kind := PLASTIC, pos := Vector3.ZERO, rot := Vector3.ZERO, scl := Vector3.ONE) -> void:
	var t: Transform3D = _stack.back() * xf(pos, rot, scl)
	var k := floori(t.origin.x / chunk_w)
	var it := [p, t, Color(col), Vector2(kind, ground), Vector2(r.call() * 40.0, r.call() * 40.0) if r.is_valid() else Vector2.ZERO]
	if chunks.has(k): chunks[k].append(it)
	else: chunks[k] = [it]
	if not cast: return
	var s := t.basis.x.length()
	if p[5] * s < 0.15 or p[6] * s < 0.45: return
	k = floori(t.origin.x / chunk_w / 2.0)
	if shades.has(k): shades[k].append(it)
	else: shades[k] = [it]

# everything into one mesh a strip, and a much plainer one a strip that only throws the shadows
func commit(mat: Material, parent: Node, shadow := true) -> Array:
	var jobs := []; for k in chunks: jobs.append([chunks[k], false])
	if shadow: for k in shades: jobs.append([shades[k], true])
	var arrs := []; arrs.resize(jobs.size())
	var one := func(i: int) -> void: arrs[i] = _merge_shade(jobs[i][0]) if jobs[i][1] else _merge(jobs[i][0])
	if chunks.size() > 1: WorkerThreadPool.wait_for_group_task_completion(WorkerThreadPool.add_group_task(one, jobs.size(), -1, true))
	else: for i in jobs.size(): one.call(i)
	if _dark == null: _dark = StandardMaterial3D.new(); _dark.cull_mode = BaseMaterial3D.CULL_DISABLED
	var out := []
	for i in jobs.size():
		var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrs[i])
		var mi := MeshInstance3D.new(); mi.mesh = m; mi.material_override = _dark if jobs[i][1] else mat
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY if jobs[i][1] else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		parent.add_child(mi); out.append(mi)
	chunks.clear(); shades.clear()
	return out

# both run on worker threads: numbers only
static func _merge(list: Array) -> Array:
	var v := PackedVector3Array(); var n := PackedVector3Array(); var c := PackedColorArray(); var uv := PackedVector2Array(); var uv2 := PackedVector2Array(); var ix := PackedInt32Array()
	var tot := 0; for it in list: tot += it[0][3].size()
	ix.resize(tot); var w := 0
	for it in list:
		var p: Array = it[0]; var t: Transform3D = it[1]; var o := v.size(); var m: int = p[0].size()
		v.append_array(t * (p[0] as PackedVector3Array))
		n.append_array(Transform3D(t.basis.inverse().transposed(), Vector3.ZERO) * (p[1] as PackedVector3Array))
		var cc := PackedColorArray(); cc.resize(m); cc.fill(it[2]); c.append_array(cc)
		var u := PackedVector2Array(); u.resize(m); u.fill(it[3]); uv.append_array(u)
		uv2.append_array(Transform2D(0.0, it[4]) * (p[2] as PackedVector2Array))
		for q in p[3] as PackedInt32Array: ix[w] = q + o; w += 1
	var arr := []; arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = v; arr[Mesh.ARRAY_NORMAL] = n; arr[Mesh.ARRAY_COLOR] = c; arr[Mesh.ARRAY_TEX_UV] = uv; arr[Mesh.ARRAY_TEX_UV2] = uv2; arr[Mesh.ARRAY_INDEX] = ix
	return arr
static func _merge_shade(list: Array) -> Array:
	var v := PackedVector3Array(); var ix := PackedInt32Array()
	for it in list:
		var p: Array = it[0][4]; var o := v.size()
		v.append_array((it[1] as Transform3D) * (p[0] as PackedVector3Array))
		for q in p[1] as PackedInt32Array: ix.append(q + o)
	var arr := []; arr.resize(Mesh.ARRAY_MAX); arr[Mesh.ARRAY_VERTEX] = v; arr[Mesh.ARRAY_INDEX] = ix
	return arr

# an open line with only the corners that matter
static func plain(p: PackedVector2Array, eps: float) -> PackedVector2Array:
	if p.size() < 3: return p
	var a := p[0]; var b := p[p.size() - 1]; var far := 0.0; var at := 0
	for i in range(1, p.size() - 1):
		var d := p[i].distance_to(Geometry2D.get_closest_point_to_segment(p[i], a, b))
		if d > far: far = d; at = i
	if far <= eps: return PackedVector2Array([a, b])
	var l := plain(p.slice(0, at + 1), eps); l.remove_at(l.size() - 1); l.append_array(plain(p.slice(at), eps)); return l

# ---------- finishing a piece: clockwise fronts, grain along its longest side ----------
# key "": a one-off, not kept. shade: its shadow's shape
static func fin(key: String, v: PackedVector3Array, n: PackedVector3Array, idx: PackedInt32Array, shade: Array) -> Array:
	for q in range(0, idx.size(), 3):
		var a := idx[q]; var b := idx[q + 1]; var c := idx[q + 2]
		if (v[b] - v[a]).cross(v[c] - v[a]).dot(n[a] + n[b] + n[c]) > 0.0: idx[q + 1] = c; idx[q + 2] = b
	var lo := v[0]; var hi := v[0]
	for q in v: lo = lo.min(q); hi = hi.max(q)
	var ax := (hi - lo).max_axis_index()
	var uv2 := PackedVector2Array(); uv2.resize(v.size())
	for q in v.size():
		var w := v[q]
		uv2[q] = Vector2(w[ax], w[(ax + 1) % 3] + 0.63 * w[(ax + 2) % 3])
	var l := [hi.x - lo.x, hi.y - lo.y, hi.z - lo.z]; l.sort()
	var out := [v, n, uv2, idx, shade, l[1], l[2]]
	if key != "": _p[key] = out
	return out

# a block with rounded edges
static func box(w: float, h: float, d: float, b := 0.09, seg := 1) -> Array:
	var key := "b%s,%s,%s,%s,%d" % [w, h, d, b, seg]
	if _p.has(key): return _p[key]
	var H := Vector3(w, h, d) / 2.0
	b = minf(b, minf(H.x, minf(H.y, H.z)) * 0.999)
	var ln := []
	for ax in 3:
		var l := []
		for q in seg + 1: l.append(-H[ax] + b - b * tan((1.0 - float(q) / seg) * PI / 4))
		for q in seg + 1: l.append(H[ax] - b + b * tan(float(q) / seg * PI / 4))
		ln.append(l)
	var v := PackedVector3Array(); var n := PackedVector3Array(); var idx := PackedInt32Array()
	var inn := H - Vector3.ONE * b
	for ax in 3:
		var u := (ax + 1) % 3; var t := (ax + 2) % 3; var N := seg * 2 + 2
		for s in [-1.0, 1.0]:
			var o := v.size()
			for j in N:
				for i in N:
					var p := Vector3.ZERO; p[ax] = s * H[ax]; p[u] = ln[u][i]; p[t] = ln[t][j]
					var c := p.clamp(-inn, inn); var nn := (p - c).normalized()
					v.append(c + nn * b); n.append(nn)
			for j in N - 1:
				for i in N - 1:
					var a := o + j * N + i
					idx.append_array([a, a + 1, a + N, a + 1, a + N + 1, a + N])
	var cv := PackedVector3Array(); var ch := H - Vector3.ONE * b * 0.35
	for i in 8: cv.append(Vector3(ch.x if i & 1 else -ch.x, ch.y if i & 2 else -ch.y, ch.z if i & 4 else -ch.z))
	return fin(key, v, n, idx, [cv, PackedInt32Array([0, 1, 3, 0, 3, 2, 4, 5, 7, 4, 7, 6, 0, 1, 5, 0, 5, 4, 2, 3, 7, 2, 7, 6, 0, 2, 6, 0, 6, 4, 1, 3, 7, 1, 7, 5])])

# rounds the corners of an open line of [x, y, radius]
static func rp(pts: Array, seg := 3) -> PackedVector2Array:
	var out := PackedVector2Array()
	for i in pts.size():
		var p := Vector2(pts[i][0], pts[i][1]); var rad: float = pts[i][2] if pts[i].size() > 2 else 0.0
		if rad <= 0.0 or i == 0 or i == pts.size() - 1: out.append(p); continue
		var a := Vector2(pts[i - 1][0], pts[i - 1][1]); var b := Vector2(pts[i + 1][0], pts[i + 1][1])
		var pa := p + (a - p).limit_length(minf(rad, a.distance_to(p) * 0.5)); var pb := p + (b - p).limit_length(minf(rad, b.distance_to(p) * 0.5))
		for q in seg + 1:
			var k := float(q) / seg
			out.append(pa.lerp(p, k).lerp(p.lerp(pb, k), k))
	return out
# the same for a closed outline
static func rpc_(pts: Array, seg := 3) -> PackedVector2Array:
	var out := PackedVector2Array(); var m := pts.size()
	for i in m:
		var l := rp([pts[(i + m - 1) % m], pts[i], pts[(i + 1) % m]], seg)
		for q in range(1, l.size() - 1): out.append(l[q])
	return out
# rounds a closed outline all over (Chaikin)
static func soft(p: PackedVector2Array, it := 3) -> PackedVector2Array:
	for k in it:
		var o := PackedVector2Array(); var m := p.size()
		for i in m: o.append(p[i].lerp(p[(i + 1) % m], 0.25)); o.append(p[i].lerp(p[(i + 1) % m], 0.75))
		p = o
	return p

static func _nors(prof: PackedVector2Array) -> Array:   # each segment's normal to the right of its direction, and the two at each end
	var f := []
	for i in prof.size() - 1:
		var d := (prof[i + 1] - prof[i]).normalized(); f.append(Vector2(d.y, -d.x))
	var out := []
	for i in f.size():
		var a: Vector2 = f[i]; var b: Vector2 = f[i]
		if i > 0 and f[i - 1].dot(f[i]) > 0.6: a = (f[i - 1] + f[i]).normalized()
		if i < f.size() - 1 and f[i + 1].dot(f[i]) > 0.6: b = (f[i + 1] + f[i]).normalized()
		out.append([a, b])
	return out

# a turned piece: the profile (radius, height) goes from the bottom up
static func lathe(key: String, prof: PackedVector2Array, seg := 16) -> Array:
	key = "l%s,%d" % [key, seg]
	if _p.has(key): return _p[key]
	var ns := _nors(prof)
	var v := PackedVector3Array(); var n := PackedVector3Array(); var idx := PackedInt32Array()
	for s in prof.size() - 1:
		var o := v.size()
		for e in 2:
			var q := prof[s + e]; var m: Vector2 = ns[s][e]
			for i in seg + 1:
				var a := float(i) / seg * TAU
				v.append(Vector3(sin(a) * q.x, q.y, cos(a) * q.x)); n.append(Vector3(sin(a) * m.x, m.y, cos(a) * m.x) + Vector3(0, 1e-5, 0))
		for i in seg:
			if prof[s].x > 1e-4: idx.append_array([o + i, o + i + 1, o + seg + 1 + i])
			if prof[s + 1].x > 1e-4: idx.append_array([o + i + 1, o + seg + 2 + i, o + seg + 1 + i])
	# its shadow: eight sides or fewer, and the corners that matter
	var big := 0.0; for q in prof: big = maxf(big, q.x)
	var sp := plain(prof, big * 0.12); var ss := mini(seg, 8); var sv := PackedVector3Array(); var si := PackedInt32Array()
	for j in sp.size():
		for i in ss: sv.append(Vector3(sin(float(i) / ss * TAU) * sp[j].x, sp[j].y, cos(float(i) / ss * TAU) * sp[j].x))
		if j == 0: continue
		for i in ss:
			var a := (j - 1) * ss + i; var b := (j - 1) * ss + (i + 1) % ss
			if sp[j - 1].x > 1e-4: si.append_array([a, b, a + ss])
			if sp[j].x > 1e-4: si.append_array([b, b + ss, a + ss])
	return fin(key, v, n, idx, [sv, si])

static func ball(rad: float, ws := 16, hs := 9) -> Array:
	var p := PackedVector2Array()
	for i in hs + 1:
		var a := float(i) / hs * PI; p.append(Vector2(sin(a), -cos(a)) * rad if i > 0 and i < hs else Vector2(0, -cos(a) * rad))
	return lathe("ball%s,%d" % [rad, hs], p, ws)
# an egg standing on its big end at y 0; tip: how pointed
static func egg(rad: float, h: float, tip := 0.35, ws := 18, hs := 11) -> Array:
	var p := PackedVector2Array()
	for i in hs + 1:
		var a := float(i) / hs * PI; var y := 0.5 - 0.5 * cos(a)
		p.append(Vector2(sin(a) * rad * (1.0 + tip * (0.5 - y) * 1.1) if i > 0 and i < hs else 0.0, y * h))
	return lathe("egg%s,%s,%s,%d" % [rad, h, tip, hs], p, ws)
static func dome(rad: float, h: float, ws := 20, hs := 7) -> Array:
	var p := PackedVector2Array()
	for i in hs + 1: var a := float(i) / hs * PI / 2; p.append(Vector2(cos(a) * rad if i < hs else 0.0, sin(a) * h))
	return lathe("dome%s,%s,%d" % [rad, h, hs], p, ws)
# a cylinder or cone frustum with a rounded rim, standing on y 0, open below
static func cyl(rb: float, rt: float, h: float, b := 0.08, ws := 16) -> Array:
	return lathe("c%s,%s,%s,%s" % [rb, rt, h, b], rp([[rb, 0], [rt, h, b], [0, h]], 2), ws)

# a thick cut-out of an outline (x, y), its thickness along z, both faces with rounded edges
# (key "": made new each time). back, front: with that face
static func cut(key: String, outline: PackedVector2Array, depth: float, b := 0.08, bseg := 2, back := true, front := true) -> Array:
	if key != "": key = "x%s,%s,%s" % [key, depth, b]
	if _p.has(key): return _p[key]
	if Geometry2D.is_polygon_clockwise(outline): outline = outline.duplicate(); outline.reverse()
	var m := outline.size(); var nor := PackedVector2Array(); var mit := PackedFloat32Array()
	for i in m:
		var e0 := (outline[i] - outline[(i + m - 1) % m]).normalized(); var e1 := (outline[(i + 1) % m] - outline[i]).normalized()
		var a := Vector2(e0.y, -e0.x); var s := (a + Vector2(e1.y, -e1.x)).normalized()
		nor.append(s); mit.append(1.0 / maxf(0.5, s.dot(a)))
	var v := PackedVector3Array(); var n := PackedVector3Array(); var idx := PackedInt32Array()
	var rows := []   # [inset, z, normal out, normal z]
	if back: for q in range(bseg, 0, -1): var a := float(q) / bseg * PI / 2; rows.append([b * (1 - cos(a)), -depth / 2 + b * (1 - sin(a)), cos(a), -sin(a)])
	rows.append([0.0, -depth / 2 + (b if back else 0.0), 1.0, 0.0])
	for q in bseg + 1: var a := float(q) / bseg * PI / 2; rows.append([b * (1 - cos(a)), depth / 2 - b * (1 - sin(a)), cos(a), sin(a)])
	for w in rows:
		for i in m:
			var p: Vector2 = outline[i] - nor[i] * mit[i] * w[0]
			v.append(Vector3(p.x, p.y, w[1])); n.append(Vector3(nor[i].x * w[2], nor[i].y * w[2], w[3]))
	for j in rows.size() - 1:
		for i in m:
			var a := j * m + i; var c := j * m + (i + 1) % m
			idx.append_array([a, c, a + m, c, c + m, a + m])
	var cap := PackedVector2Array()
	for i in m: cap.append(outline[i] - nor[i] * mit[i] * b)
	var tri := Geometry2D.triangulate_polygon(cap)
	if tri.is_empty(): tri = Geometry2D.triangulate_polygon(outline)      # a sharp corner folds over itself: keep the outline's own triangles
	for s in [-1.0, 1.0]:
		if not (front if s > 0 else back): continue
		var o := v.size()
		for q in cap: v.append(Vector3(q.x, q.y, s * depth / 2)); n.append(Vector3(0, 0, s))
		for t in tri: idx.append(o + t)
	# its shadow: a sharp-edged slab, a little thinner
	var sp := plain(outline, 0.05); var sm := sp.size(); var sv := PackedVector3Array(); var si := PackedInt32Array()
	for s in [-1.0, 1.0]: for q in sp: sv.append(Vector3(q.x, q.y, s * (depth / 2 - b * 0.4)))
	for i in sm: var j := (i + 1) % sm; si.append_array([i, j, i + sm, j, j + sm, i + sm])
	var st := Geometry2D.triangulate_polygon(sp); si.append_array(st)
	for t in st: si.append(t + sm)
	return fin(key, v, n, idx, [sv, si])

# a section (sideways, up; closed, counted clockwise seen from behind) run along a path
static func sweep(path: PackedVector3Array, sec: PackedVector2Array, close := true) -> Array:
	if close: sec = sec.duplicate(); sec.append(sec[0])
	var ns := _nors(sec); var m := path.size()
	var v := PackedVector3Array(); var n := PackedVector3Array(); var idx := PackedInt32Array()
	for s in sec.size() - 1:
		for i in m:
			var d := (path[mini(i + 1, m - 1)] - path[maxi(i - 1, 0)]).normalized()
			var right := d.cross(Vector3.UP).normalized(); var up := right.cross(d)
			for e in 2:
				var q := sec[s + e]; var w: Vector2 = ns[s][e]
				v.append(path[i] + right * q.x + up * q.y); n.append(-right * w.x - up * w.y)
		var o := s * m * 2
		for i in m - 1:
			var a := o + i * 2
			idx.append_array([a, a + 1, a + 2, a + 1, a + 3, a + 2])
	if close:
		var cap := sec.slice(0, sec.size() - 1); var tri := Geometry2D.triangulate_polygon(cap)
		for e in [0, m - 1]:
			var d := (path[1] - path[0]).normalized() if e == 0 else (path[m - 1] - path[m - 2]).normalized()
			var right := d.cross(Vector3.UP).normalized(); var up := right.cross(d); var o := v.size()
			for q in cap: v.append(path[e] + right * q.x + up * q.y); n.append(-d if e == 0 else d)
			for t in tri: idx.append(o + t)
	# its shadow: a ribbon as wide as the section, flat on the ground
	var lo := sec[0]; var hi := sec[0]; for q in sec: lo = lo.min(q); hi = hi.max(q)
	var sv := PackedVector3Array(); var si := PackedInt32Array()
	for i in m:
		var d := (path[mini(i + 1, m - 1)] - path[maxi(i - 1, 0)]).normalized(); var right := d.cross(Vector3.UP).normalized()
		if i: var o := sv.size(); si.append_array([o - 2, o - 1, o, o - 1, o + 1, o])
		sv.append(path[i] + right * lo.x + Vector3(0, lo.y, 0)); sv.append(path[i] + right * hi.x + Vector3(0, lo.y, 0))
	return fin("", v, n, idx, [sv, si])
