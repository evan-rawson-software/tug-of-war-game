# The Classic art set's tower, drawn from the battle kit's simple shapes: seven levels (0 as it starts, to 6) and six
# states of repair (0 whole, 1 to 4 for life down to 80, 60, 40 and 20%, 5 fallen). It grows and breaks in the same order
# and to the same heights as the Warband models (tools/blender/v2/buildings/tower.py), so the crystal, the flames and the
# life bar stand in the same places with either set. The big breaks are on the corners the lane's camera sees: the front
# left of the enemy's tower (+x +z) and the back right of yours (-x -z).
#
# look(level, state, team, seed) -> {mesh, torches, fires, smokes, gem, bar}, in the model's metres (the lane draws it at
# 0.8), foot at the origin, front +z. torches: [[x, up, front]], fires the same with a size after, smokes and gem (where
# the crystal floats) without; bar: how high the life bar belongs, the same in every state. Looks are kept once made.
extends RefCounted

const Kit := preload("res://godot/battle/battle_kit.gd")
const WALL := [3.7, 4.4, 5.1, 5.3, 5.5, 5.7, 5.9]                 # the wall's top at each level
const GEM := [7.3, 8.15, 9.75, 10.0, 10.75, 11.1, 11.9]          # where the crystal floats
const STONE := ["#8f8372", "#a89b86", "#bdb09a", "#bdb09a", "#c8bfae", "#d3cbbc", "#e4dfd4"]
const SOOT := [0.0, 0.0, 0.12, 0.26, 0.42, 0.42]
const A1 := PI / 4
const A2 := PI / 4 - PI
const N := 20                                                     # how many sides the round walls and roofs have
const GOLD := "#e3b24f"
const WOOD := "#a5713f"
const WOOD_D := "#6a4428"
const INK := "#231c26"
const CHAR := "#3a3340"
const LIT := "#ffcf6b"

static var _made := {}
static var bake_usec := 0      # how long the last new look took to make

static func look(level: int, state: int, team: Dictionary, seed_value := 17) -> Dictionary:
	var lv := clampi(level, 0, 6)
	var d := clampi(state, 0, 5)
	var key := "%d|%d|%s|%s|%d" % [lv, d, team.main, team.get("glow", ""), seed_value]
	if not _made.has(key):
		var t0 := Time.get_ticks_usec()
		_made[key] = new()._draw(lv, d, team, seed_value)
		bake_usec = Time.get_ticks_usec() - t0
	return _made[key]

var K
var lv := 0
var d := 0
var H := 0.0
var cloth := ""
var st := ""
var stD := ""
var trim := ""
var _jag := PackedFloat32Array()

static func at(a: float, r: float, y: float) -> Vector3: return Vector3(sin(a) * r, y, cos(a) * r)
static func off(a: float, b: float) -> float: return absf(wrapf(a - b, -PI, PI))
static func near(a: float) -> float: return minf(off(a, A1), off(a, A2))
static func arr(v: Vector3, s := -1.0) -> Array: return [v.x, v.y, v.z] if s < 0 else [v.x, v.y, v.z, s]

func _sooty(hex: String, k := 1.0) -> String:
	return "#" + Color(hex).lerp(Color("#3a2c26"), SOOT[d] * k).to_html(false)

# how high the wall still stands at angle a
func _top(a: float) -> float:
	var i := posmod(roundi(a / TAU * N), N)
	if d == 5: return 1.75 + 0.06 * lv + _jag[i] * 1.15
	if d < 2: return 99.0
	var c := 0.5 if lv >= 3 and d < 4 else (0.3 if lv >= 3 else 0.0)      # beside the corner tower, not behind it
	var q := minf(off(a, A1 + c), off(a, A2 + c))
	var w: float = [0, 0, 0.55, 0.85, 1.15][d]
	if q > w: return 99.0
	return H + 0.55 - [0, 0, 0.95, 1.6, 2.7][d] * (0.45 + 0.55 * cos(q / w * PI / 2)) - _jag[i] * 0.45

# a round wall from y0 up to y1, or as high as it still stands, its radius going from r0 to r1; hollow, dark inside
func _wall(r0: float, r1: float, y0: float, y1: float, hex: String, kind := "stone", rep := Vector2(6, 2)) -> void:
	var out := SurfaceTool.new(); out.begin(Mesh.PRIMITIVE_TRIANGLES)
	var ins := SurfaceTool.new(); ins.begin(Mesh.PRIMITIVE_TRIANGLES)
	var thick := 0.3
	var some := false
	for i in N:
		var a := float(i) / N * TAU; var b := float(i + 1) / N * TAU
		var ya := minf(y1, _top(a)); var yb := minf(y1, _top(b))
		if ya <= y0 and yb <= y0: continue
		some = true
		ya = maxf(ya, y0 + 0.01); yb = maxf(yb, y0 + 0.01)
		var ra := lerpf(r0, r1, (ya - y0) / (y1 - y0)); var rb := lerpf(r0, r1, (yb - y0) / (y1 - y0))
		_quad(out, at(a, r0, y0), at(b, r0, y0), at(b, rb, yb), at(a, ra, ya), at(a, 1, 0), at(b, 1, 0),
			Vector2(float(i) / N, 1), Vector2(float(i + 1) / N, 1), Vector2(float(i + 1) / N, 1 - (yb - y0) / (y1 - y0)), Vector2(float(i) / N, 1 - (ya - y0) / (y1 - y0)))
		_quad(out, at(a, ra, ya), at(b, rb, yb), at(b, rb - thick, yb), at(a, ra - thick, ya), Vector3.UP, Vector3.UP,
			Vector2(float(i) / N, 0), Vector2(float(i + 1) / N, 0), Vector2(float(i + 1) / N, 0.15), Vector2(float(i) / N, 0.15))
		if d >= 2:
			_quad(ins, at(b, r0 - thick, y0), at(a, r0 - thick, y0), at(a, ra - thick, ya), at(b, rb - thick, yb), at(b, -1, 0), at(a, -1, 0), Vector2.ZERO, Vector2.RIGHT, Vector2.ONE, Vector2.DOWN)
	if not some: return
	K.add(_done(out), hex, kind, Vector3.ZERO, Vector3.ZERO, Vector3.ONE, rep)
	if d >= 2: K.add(_done(ins), CHAR, "stone")

# indexed, as the kit's other shapes are: bake() drops the ones that aren't when it merges them
static func _done(s: SurfaceTool) -> Mesh:
	s.index()
	return s.commit()

static func _quad(s: SurfaceTool, p0: Vector3, p1: Vector3, p2: Vector3, p3: Vector3, na: Vector3, nb: Vector3, u0: Vector2, u1: Vector2, u2: Vector2, u3: Vector2) -> void:
	for q in [[p0, na, u0], [p2, nb, u2], [p1, nb, u1], [p0, na, u0], [p3, na, u3], [p2, nb, u2]]:   # clockwise from outside
		s.set_normal(q[1]); s.set_uv(q[2]); s.add_vertex(q[0])

# a ring of roof from radius r0 at y0 to r1 at y1, without the parts within gap of the two corners; dark inside
func _roof(r0: float, y0: float, r1: float, y1: float, gap := 0.0, hex := "", c1 := A1, c2 := A2) -> void:
	var s := SurfaceTool.new(); s.begin(Mesh.PRIMITIVE_TRIANGLES)
	var n := N
	for i in n:
		var a := (i - 0.5) / n * TAU; var b := (i + 0.5) / n * TAU; var m := float(i) / n * TAU
		if minf(off(m, c1), off(m, c2)) < gap: continue
		var up := Vector3(0, (r0 - r1) / maxf(0.05, y1 - y0), 0)
		_quad(s, at(a, r0, y0), at(b, r0, y0), at(b, r1, y1), at(a, r1, y1), (at(a, 1, 0) + up).normalized(), (at(b, 1, 0) + up).normalized(),
			Vector2(float(i) / n, 1), Vector2(float(i + 1) / n, 1), Vector2(float(i + 1) / n, 0), Vector2(float(i) / n, 0))
	K.add(_done(s), hex if hex != "" else cloth, "roof", Vector3.ZERO, Vector3.ZERO, Vector3.ONE, Vector2(8, 1.4))
	if gap > 0: K.add(Kit.cyl(maxf(0.02, r1 - 0.14), r0 - 0.14, y1 - y0, 14), INK, "wood", Vector3(0, (y0 + y1) / 2 - 0.04, 0))

func _around(n: int, r: float, y: float, a0: float, make: Callable) -> void:
	for i in n:
		var a := a0 + float(i) / n * TAU
		if y > _top(a) + 0.05: continue
		K.push(at(a, r, y), Vector3(0, a, 0)); make.call(i, a); K.pop()

func _slit(a: float, y: float, r: float, h := 0.8) -> void:
	if y + h / 2 > _top(a): return
	K.push(at(a, r, y), Vector3(0, a, 0))
	K.add(Kit.box(0.36, h, 0.18), stD, "stone")
	K.add(Kit.box(0.15, h - 0.24, 0.06), LIT if d < 4 else INK, "glow", Vector3(0, 0, 0.08))
	K.pop()

func _draw(level: int, state: int, T: Dictionary, seed_value: int) -> Dictionary:
	lv = level; d = state; H = WALL[lv]
	K = Kit.new(seed_value + lv * 7)
	var r: Callable = K.r
	for i in N: _jag.append(r.call())
	cloth = _sooty(T.main, 0.8); st = _sooty(STONE[lv]); stD = _sooty("#8f8372" if lv else "#746a5b"); trim = GOLD if lv >= 2 else (_sooty("#7f8994") if lv else WOOD_D)
	var P: float = H + 0.62         # the parapet's floor
	var rad := func(y: float) -> float: return lerpf(1.62, 1.42, (y - 1.05) / (H - 1.05))
	var out := {"torches": [], "fires": [], "smokes": [], "gem": [0.0, GEM[lv], 0.0], "bar": GEM[lv]}
	# all of it leans once it is nearly gone
	var lean := Transform3D.IDENTITY
	if d == 4:
		lean.basis.y = Vector3(0.05, 1, -0.05); lean.origin = Vector3(-0.05, 0, 0.05)
	# --- plinth, footing, the wall and its rings ---
	K.add(Kit.cyl(2.2, 2.38, 0.45, 14), stD, "cobble", Vector3(0, 0.22, 0), Vector3.ZERO, Vector3.ONE, Vector2(5, 1))
	K.add(Kit.cyl(1.92, 2.04, 0.62, 16), st, "stone", Vector3(0, 0.76, 0), Vector3.ZERO, Vector3.ONE, Vector2(6, 0.6))
	K.push_xf(lean)
	_wall(1.62, 1.42, 1.05, H, st)
	if d >= 2: K.add(Kit.cyl(1.3, 1.3, 0.1, 14), CHAR, "stone", Vector3(0, [0, 0, H - 0.9, H - 1.5, H * 0.42, 1.4][d], 0))
	if lv: K.add(Kit.cyl(1.66, 1.68, 0.16, 16), trim, "metal", Vector3(0, 1.2, 0))
	if lv and d < 4: _wall(rad.call(H * 0.62) + 0.06, rad.call(H * 0.62) + 0.05, H * 0.6, H * 0.6 + 0.16, stD)
	if lv >= 5 and d < 4: K.add(Kit.torus(rad.call(H * 0.62) + 0.03, 0.06, 18), GOLD, "metal", Vector3(0, H * 0.62, 0))
	if lv < 2 and d < 5:
		for i in 12 - 5 * lv:       # rough stones standing proud of the wall
			var a: float = r.call() * TAU; var y: float = 1.6 + r.call() * (H - 2.3)
			if off(a, 0) > 0.6 and y < _top(a): K.add(Kit.box(0.5, 0.26, 0.18), stD, "stone", at(a, rad.call(y), y), Vector3(0, a, 0))
	for q in [[1.5, H - 1.3], [-1.5, H - 1.3], [PI, H - 1.5], [2.1, 2.3], [-2.1, 2.3]]: _slit(q[0], q[1], rad.call(q[1]))
	_gate(out)
	# --- buttresses, then whole corner towers ---
	if lv == 1 or lv == 2:
		for a in [A1, -A1, A2, -A2]:
			var h := minf(H - 1.4, _top(a) - 0.5)
			K.push(at(a, 1.5, 0), Vector3(0, a, 0))
			K.add(Kit.box(0.5, h, 0.8), stD, "stone", Vector3(0, h / 2, 0.22), Vector3(-0.12, 0, 0), Vector3.ONE, Vector2(1, 2))
			if d < 5: K.add(Kit.box(0.46, 0.34, 0.5), st, "stone", Vector3(0, h - 0.05, 0.04), Vector3(-0.6, 0, 0))
			K.pop()
	# --- corbels, the parapet and its merlons ---
	if d < 5:
		_around(14, 1.5, H - 0.1, 0.1, func(_i, _a): K.add(Kit.box(0.22, 0.42, 0.36), stD, "stone"))
		_wall(1.48, 1.76, H, H + 0.3, st, "stone", Vector2(6, 0.4)); _wall(1.76, 1.76, H + 0.3, P, st, "stone", Vector2(6, 0.4))
		if lv >= 1 and d < 2: K.add(Kit.torus(1.77, 0.05 if lv < 5 else 0.08, 18), trim, "metal", Vector3(0, H + 0.32, 0))
		var gone: float = [0.0, 0.42, 0.7, 1.0, 1.25][d]
		_around(12, 1.62, P + 0.24, 0.13, func(_i, a):
			if near(a - (0.35 if lv >= 3 else 0.0)) < gone: return
			K.add(Kit.box(0.5, 0.5, 0.32), st, "stone")
			if lv >= 6: K.add(Kit.box(0.54, 0.09, 0.36), GOLD, "metal", Vector3(0, 0.28, 0)))
		if d < 4: K.add(Kit.cyl(1.5, 1.5, 0.05, 14), WOOD_D, "wood", Vector3(0, P - 0.12, 0))
	_corners(out)
	_banners()
	if d < 4: _roofs(P, out)
	elif d == 4: _burnt(P, out)
	_hurt(rad, P, out)
	K.pop()
	if d == 4:
		for k in ["fires", "smokes"]:
			for f in out[k]:
				var v := lean * Vector3(f[0], f[1], f[2]); f[0] = v.x; f[1] = v.y; f[2] = v.z
		out.gem = arr(lean * Vector3(out.gem[0], out.gem[1], out.gem[2]))
	_rubble()
	out["mesh"] = K.bake()
	return out

func _gate(out: Dictionary) -> void:
	var z := 1.55 if lv else 1.35
	K.push(Vector3(0, 0, z))
	var h := 2.3 if d < 5 else 1.5
	var w := 1.6 if lv else 1.25
	K.add(Kit.box(w, h, 0.9), st if lv else stD, "stone", Vector3(0, h / 2, 0), Vector3.ZERO, Vector3.ONE, Vector2(1.5, 2))
	var smashed := d >= 3
	if d < 5:
		if lv:
			for x in [-0.64, -0.22, 0.22, 0.64]:
				if not smashed or x < 0.3: K.add(Kit.box(0.28, 0.3, 0.3), st, "stone", Vector3(x, 2.62, 0.28))
			K.add(Kit.box(1.8, 0.2, 1.05), stD, "stone", Vector3(0, 2.38, 0))
		else: K.add(Kit.box(1.35, 0.2, 1.0), WOOD_D, "wood", Vector3(0, 2.36, 0))
	K.add(Kit.box(0.9, 1.15, 0.1), INK if smashed else (WOOD_D if lv else WOOD), "wood", Vector3(0, 0.92, 0.45))
	if d < 5: K.add(Kit.cyl(0.45, 0.45, 0.1, 12), INK if smashed else (WOOD_D if lv else WOOD), "wood", Vector3(0, 1.5, 0.45), Vector3(PI / 2, 0, 0))
	if d < 5: K.add(Kit.torus(0.55, 0.09, 12), stD, "stone", Vector3(0, 1.5, 0.47), Vector3(PI / 2, 0, 0))
	if not smashed:
		for y in [0.65, 1.2]: K.add(Kit.box(0.92, 0.07, 0.04), INK, "metal", Vector3(0, y, 0.51))
		if lv:
			for x in 5: K.add(Kit.box(0.05, 1.5, 0.04), CHAR, "metal", Vector3(-0.36 + x * 0.18, 1.1, 0.54))
	else:      # its doors lie in front
		for q in [[-0.5, 0.4], [0.5, -0.6]]: K.add(Kit.box(0.42, 0.08, 1.0), WOOD_D, "wood", Vector3(q[0], 0.12, 1.25), Vector3(0.1, q[1], 0.1))
	if lv >= 4 and d < 5:
		for sx in [-1, 1]: K.add(Kit.box(0.1, 2.0, 0.06), GOLD, "metal", Vector3(sx * 0.66, 1.3, 0.47))
	K.add(Kit.box(1.2, 0.22, 0.32), stD, "stone", Vector3(0, 0.34, 0.6)); K.add(Kit.box(1.3, 0.2, 0.32), stD, "stone", Vector3(0, 0.12, 0.88))
	if d < 4:
		for sx in [-1, 1]:
			var x: float = sx * (w / 2 + 0.2)
			K.add(Kit.box(0.4, 0.07, 0.07), INK, "metal", Vector3(x - sx * 0.12, 1.55, 0.52))
			K.seg(Vector3(x, 1.45, 0.56), Vector3(x + sx * 0.04, 1.85, 0.62), 0.05, WOOD, "wood", 5)
			out.torches.append(arr(Vector3(x + sx * 0.04, 1.92, z + 0.62)))
	K.pop()

# the four corners: little turrets on the parapet at level 2, round towers up from the ground from level 3
func _corners(out: Dictionary) -> void:
	if lv < 2: return
	var tall := lv >= 3
	var rr := 0.5 if tall else 0.36
	for i in 4:
		var a: float = [A1, A2, -A1, -A2][i]
		var seen := i < 2             # the two corners the camera sees go first
		var full := H + 1.15
		var top := full
		if d >= 2 and seen: top = full - ([0, 0, 0.35, 1.3, 2.7][d] if d < 5 else 0.0)
		elif d >= 3: top = full - [0, 0, 0, 0.35, 0.9, 0.0][d]
		if d == 5: top = 1.3 + 0.5 * _jag[i]
		var y0 := 0.3 if tall else H - 0.25
		var c := at(a, 1.84, 0)
		if not tall and d >= 4 and seen: continue
		if not tall and d == 5: continue
		K.push(c, Vector3(0, a, 0))
		K.add(Kit.cyl(rr, rr + (0.08 if tall else 0.0), top - y0, 12), st, "stone", Vector3(0, (y0 + top) / 2, 0), Vector3.ZERO, Vector3.ONE, Vector2(3, 2.4 if tall else 0.6))
		if not tall: K.add(Kit.cyl(rr, 0.06, 0.5, 10), stD, "stone", Vector3(0, y0 - 0.25, 0))
		else:
			K.add(Kit.cyl(rr + 0.1, rr + 0.16, 0.5, 12), stD, "stone", Vector3(0, 0.6, 0))
			for y in [H * 0.36, H * 0.7]:
				if y < top - 0.1: K.add(Kit.torus(rr + 0.03, 0.05, 12), GOLD if lv >= 5 else stD, "metal" if lv >= 5 else "stone", Vector3(0, y, 0))
			if H * 0.53 < top - 0.3: K.add(Kit.box(0.14, 0.5, 0.06), LIT if d < 4 else INK, "glow", Vector3(0, H * 0.53, rr + 0.03))
		if top < full:          # its broken end
			for k in 6:
				if (k + i) % 6 < 4:
					var b := k / 6.0 * TAU
					K.add(Kit.box(0.3, 0.3 + 0.55 * _jag[(k + i * 5) % N], 0.2), st, "stone", at(b, rr - 0.1, top + 0.1), Vector3(0, b, 0))
			K.add(Kit.cyl(rr - 0.15, rr - 0.15, 0.04, 10), INK, "stone", Vector3(0, top + 0.02, 0))
		elif d < 5:
			K.add(Kit.cyl(rr + 0.14, rr + 0.02, 0.26, 12), st, "stone", Vector3(0, full - 0.03, 0))
			var ch: float = 1.05 if not tall else [1.35, 1.45, 1.6, 1.75][lv - 3]
			var tip := Vector3(0.42, 0, -0.34) if (d == 1 and seen) or (d == 2 and not seen) else Vector3.ZERO
			K.push(Vector3(0, full + 0.1, 0), tip)
			K.add(Kit.cone(rr + 0.18, ch, 12), cloth, "roof", Vector3(0, ch / 2, 0), Vector3.ZERO, Vector3.ONE, Vector2(5, 1.4))
			K.add(Kit.cone(0.06, 0.34, 5), trim, "metal", Vector3(0, ch + 0.12, 0))
			if lv >= 5:
				K.add(Kit.cone((rr + 0.18) * 0.56, ch * 0.54, 12), GOLD, "metal", Vector3(0, ch * 0.76, 0))
				K.add(Kit.torus(rr + 0.17, 0.05, 12), GOLD, "metal", Vector3(0, 0.03, 0))
				K.push(Vector3(0, ch + 0.2, 0), Vector3(0, -a + 0.5, 0))
				K.add(Kit.cyl(0.03, 0.03, 0.9, 5), GOLD, "metal", Vector3(0, 0.45, 0))
				K.add(Kit.cone(0.28, 0.85, 3), cloth, "cloth", Vector3(0.44, 0.66, 0), Vector3(0, 0, -PI / 2), Vector3(1, 1, 0.14))
				K.pop()
			K.pop()
		K.pop()
		if d >= 2 and d < 5 and seen: out.smokes.append(arr(at(a, 1.5, top + 0.2)))
		if lv >= 6 and d < 4 and (d < 2 or not seen):      # a flying arch to the second storey
			var p := [at(a, 1.75, H + 1.2), at(a, 1.6, H + 1.9), at(a, 1.35, H + 2.35), at(a, 1.02, H + 2.55)]
			for k in 3: K.seg(p[k], p[k + 1], 0.13, st, "stone", 6)

func _banners() -> void:
	if lv < 1 or d == 5: return
	var where := [0.62, -0.62] if lv < 3 else [0.34, -0.34]
	if lv >= 2: where = where + [PI - 0.35, PI + 0.35]
	if lv >= 4: where = where + [PI / 2, -PI / 2]
	for a in where:
		var y := H - 0.35
		if y > _top(a) or (d >= 2 and near(a) < [0, 0, 0.3, 0.6, 1.3][d]): continue
		var h := 1.5 if lv < 4 else 2.0
		if d >= 3: h *= 0.6
		var w := 0.62 if lv < 3 else 0.5
		K.push(at(a, 1.52, 0), Vector3(0, a, 0))
		K.add(Kit.box(w + 0.18, 0.08, 0.08), trim, "metal", Vector3(0, y, 0.06))
		K.add(Kit.box(w, h, 0.04), cloth, "cloth", Vector3(0, y - h / 2, 0.07))
		K.add(Kit.box(w, 0.06, 0.05), trim, "cloth", Vector3(0, y - h + 0.1, 0.08))
		for sx in [-1, 1]: K.add(Kit.cone(w / 4, 0.36, 3), cloth, "cloth", Vector3(sx * w / 4, y - h - 0.17, 0.07), Vector3(PI, 0, 0), Vector3(1, 1, 0.25))
		K.add(Kit.cyl(0.16, 0.16, 0.04, 10), trim, "metal", Vector3(0, y - h * 0.45, 0.1), Vector3(PI / 2, 0, 0))
		K.pop()

# the roof, whole or with holes at the two corners, then leaning
func _roofs(P: float, out: Dictionary) -> void:
	var gap: float = [0.0, 0.42, 0.66, 0.9][d]
	var c := 0.62 if lv >= 3 else 0.0      # the hole opens beside the corner tower, where it can be seen
	var top: float = GEM[lv] - 0.6
	var tipped := d == 3
	var base := P + (0.0 if lv < 2 else 0.7)
	var tilt := Kit.xf(Vector3(0, base - 0.12, 0), Vector3(0.2, 0, -0.18)) * Transform3D(Basis(), Vector3(0, -base, 0))
	if lv >= 2:
		_roof(1.78, P + 0.06, 1.05, P + 0.72, gap, "", A1 + c, A2 + c)
		if not tipped: K.add(Kit.torus(1.42, 0.05, 18), GOLD, "metal", Vector3(0, P + 0.4, 0))
	if tipped: K.push_xf(tilt)
	if lv == 0:
		for a in [A1, -A1, A2, -A2]: K.add(Kit.cyl(0.07, 0.07, 1.1, 6), WOOD, "wood", at(a, 1.0, P + 0.5))
		_roof(1.5, P + 0.85, 0.08, top, gap)
	elif lv == 1:
		_roof(1.68, P + 0.04, 1.32, P + 0.42, gap); _roof(1.4, P + 0.4, 0.1, top, gap)
	else:
		var hh := 0.8 if lv < 4 else 1.25
		var dr := 0.98 if lv < 4 else 1.08
		var y := P + 0.66
		K.add(Kit.cyl(dr - 0.04, dr, hh, 16), st, "stone", Vector3(0, y + hh / 2, 0), Vector3.ZERO, Vector3.ONE, Vector2(5, 0.7))
		for i in 6:
			var a := i / 6.0 * TAU
			K.push(at(a, dr, y + hh * 0.52), Vector3(0, a, 0)); K.add(Kit.box(0.28, hh * 0.62, 0.08), stD, "stone"); K.add(Kit.box(0.14, hh * 0.44, 0.05), LIT, "glow", Vector3(0, 0, 0.04)); K.pop()
		y += hh
		var w := 1.32
		if lv >= 4:       # the second storey's battlement
			w = 1.02
			K.add(Kit.cyl(dr + 0.2, dr - 0.04, 0.3, 16), st, "stone", Vector3(0, y, 0)); K.add(Kit.torus(dr + 0.2, 0.05, 16), GOLD, "metal", Vector3(0, y + 0.1, 0))
			for i in 10:
				if (i * 7) % 10 < d * 2.5: continue
				var a := i / 10.0 * TAU + 0.3
				K.add(Kit.box(0.32, 0.34, 0.2), st, "stone", at(a, dr + 0.1, y + 0.32), Vector3(0, a, 0))
			y += 0.16
		_roof(w, y, w * 0.5, lerpf(y, top, 0.5), [0.0, 0.2, 0.36, 0.6][d], "", A1 + 0.75, A2 + 0.75)
		_roof(w * 0.54, lerpf(y, top, 0.48), 0.1, top, 0.0, GOLD if lv >= 5 else "")
		K.add(Kit.torus(w - 0.02, 0.05 if lv < 5 else 0.09, 16), GOLD, "metal", Vector3(0, y + 0.02, 0))
		if lv >= 6:
			for i in 8:
				var a := i / 8.0 * TAU
				if (i * 3) % 8 < d * 2: continue
				K.add(Kit.cone(0.1, 1.3, 4), GOLD, "metal", at(a, dr + 0.3, y + 0.55), Vector3(cos(a) * 0.2, 0, -sin(a) * 0.2))
	# the crown and the cradle
	var s: float = [0.75, 0.9, 1.0, 1.1, 1.2, 1.3, 1.5][lv]
	K.add(Kit.ball(0.13 * s, 8, 6), trim, "metal", Vector3(0, top + 0.05, 0))
	for i in 4:
		var a := i / 4.0 * TAU + PI / 4
		K.seg(Vector3(0, top, 0), at(a, 0.4 * s, GEM[lv]), 0.04 * s, trim, "metal", 4)
	K.add(Kit.torus(0.4 * s, 0.035 * s, 12), trim, "metal", Vector3(0, GEM[lv], 0))
	if tipped:
		K.pop()
		out.gem = arr(tilt * Vector3(0, GEM[lv], 0))
	if d >= 1:         # rafters showing in the holes
		for c0 in [A1 + c, A2 + c]:
			for k in ([0.0] if d == 1 else [-0.3, 0.0, 0.3]): K.seg(at(c0 + k, 1.6, P + 0.02), at(c0 + k * 0.5, 0.75, P + (0.75 if lv > 1 else 1.3)), 0.06, CHAR, "wood", 5)

# the roof burnt to its rafters
func _burnt(P: float, out: Dictionary) -> void:
	var t := P + (1.5 if lv < 2 else 2.0 + 0.12 * lv)
	K.seg(Vector3(0, P - 0.9, 0), Vector3(0.1, t + 0.25, 0.1), 0.11, CHAR, "wood", 6)
	for i in 9:
		var a := i / 9.0 * TAU + 0.1; var k: float = [1.0, 0.55, 0.8, 0.45, 1.0, 0.62, 0.9, 0.5, 0.75][i]
		K.seg(at(a, 1.55, P - 0.05), at(a, 1.55 * (1 - k) + 0.05, P + (t - P) * k), 0.07, CHAR, "wood", 5)
	for a in [0.4, 2.9]:
		K.push(at(a, 1.1, P + 0.5), Vector3(0, a, 0)); K.add(Kit.box(0.8, 0.9, 0.05), cloth, "cloth", Vector3.ZERO, Vector3(-0.85, 0, 0.2)); K.pop()
	out.gem = [0.0, t + 0.85, 0.0]
	out.smokes.append([0.0, t, 0.0])

# cracks, holes, fires
func _hurt(rad: Callable, P: float, out: Dictionary) -> void:
	if d == 0: return
	if d < 5:
		var at_a := [A1 - 0.5, A2 + 0.5, A1 + 0.55, A2 - 0.55, -A1, -A2]
		for i in mini(2 + 2 * d, 6):
			var a: float = at_a[i]; var y := minf(H - 0.1, _top(a) - 0.1)
			var p := at(a, rad.call(y) + 0.03, y)
			for k in 5:
				a += (0.13 if k % 2 else -0.13) * (0.6 + _jag[(i * 5 + k) % N]); y -= 0.36
				if y < 1.6: break
				var q := at(a, rad.call(y) + 0.03, y)
				K.seg(p, q, 0.07 - 0.009 * k, INK, "stone", 4)
				if k % 2: K.seg(q, at(a + 0.24, rad.call(y - 0.25) + 0.02, y - 0.25), 0.03, INK, "stone", 4)
				p = q
	if d == 2 or d == 3 or d == 4:       # a hole through the wall low on each side
		for a in [A1 - 0.62, A2 - 0.62]:
			K.push(at(a, rad.call(2.35) - 0.1, 2.35), Vector3(0, a, 0))
			var s := 0.42 + 0.09 * (d - 2)
			K.add(K.lumpy(s, 0.25, 0), INK, "stone", Vector3.ZERO, Vector3.ZERO, Vector3(1, 1.15, 0.45))
			for k in 7:
				var b := k / 7.0 * TAU
				K.add(Kit.box(0.24, 0.2, 0.2), stD, "stone", Vector3(cos(b) * s * 1.05, sin(b) * s * 1.2, 0.1), Vector3(0, 0, b + _jag[k]))
			K.pop()
	if d == 3:
		for a in [A1, A2]: out.fires.append(arr(at(a, 1.15, P + 0.25), 0.8))
	if d == 4:
		for a in [A1, A2]: out.fires.append(arr(at(a + 0.2, 1.05, H - 1.0), 1.35)); out.fires.append(arr(at(a - 0.75, 1.3, P - 0.1), 0.9))
		out.fires.append([0.1, P, 0.1, 1.5])
	if d == 5:
		for a in [A1 - 0.6, A2 - 0.6]: out.fires.append(arr(at(a, 1.2, 1.5), 1.1))
		out.fires.append([0.0, 1.8, 0.0, 1.3])
		out.smokes = [[0.0, 2.0, 0.0], arr(at(A1, 1.4, 1.0)), arr(at(A2, 1.4, 1.0))]
		out.gem = [0.0, 1.0, 0.0]

func _rubble() -> void:
	var r: Callable = K.r
	if d == 0: return
	var n: int = [0, 7, 14, 22, 32, 60][d]
	for i in n:
		var a: float = (A1 if i % 2 else A2) + (r.call() - 0.5) * 2.2
		if d == 5 or i % 5 == 0: a = r.call() * TAU
		if off(a, 0) < 0.4 and d < 5: a += 0.8
		var s: float = 0.14 + r.call() * (0.12 + 0.035 * d)
		var q: float = 2.05 + r.call() * 0.85 if d < 5 else 2.9 * sqrt(r.call())
		var y: float = s * 0.7 if d < 5 else maxf(s * 0.6, 1.7 * (1.0 - q / 2.7) + s)
		var rot := Vector3(r.call() * 0.8, r.call() * 6, r.call() * 0.8)
		if r.call() < 0.55: K.add(Kit.box(snappedf(s * 2.4, 0.1), snappedf(s * 1.8, 0.1), snappedf(s * 1.7, 0.1)), st if i % 3 else stD, "stone", at(a, q, y), rot)
		else: K.add(K.lumpy(s, 0.3, 0), st if i % 2 else stD, "stone", at(a, q, y), rot)
	if d < 2: return
	# fallen roofs: the corner caps, or at the end the great one in pieces
	if d < 5:
		if lv >= 2:
			for a in [A1 - 0.35, A2 - 0.35]: K.add(Kit.cone(0.5, 1.0, 9), cloth, "roof", at(a, 2.55, 0.42), Vector3(1.7, a + 0.6, 0.3), Vector3.ONE, Vector2(5, 1.4))
		return
	for q in [[A1, 1.75, 0.95, 1.0], [A2, 1.7, 0.95, 1.0], [A1 + 1.6, 2.1, 0.45, 0.55], [A2 + 1.5, 2.1, 0.45, 0.55]]:
		var s: float = q[3] * (0.9 + 0.05 * lv)
		K.push(at(q[0], q[1], q[2]), Vector3(1.1, q[0] + 0.7, 0.35), Vector3.ONE * s)
		_roof(1.05, -0.5, 0.06, 1.0, 0.35)
		if lv >= 2: K.add(Kit.cone(0.07, 0.4, 5), GOLD, "metal", Vector3(0, 1.1, 0))
		K.pop()
	for i in 8:
		var a: float = r.call() * TAU; var p := at(a, r.call() * 1.4, 1.2)
		K.seg(p, p + Vector3(r.call() - 0.5, 0.8 + r.call() * 0.6, r.call() - 0.5) * 1.3, 0.07, CHAR, "wood", 5)
