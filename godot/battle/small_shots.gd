# The small things that fly and lie about in a fight, in the Ink Legend style: the archers' arrow, a siege engine's stone, a Chain hook's
# link and hook, and the three parts of a snare. Shapes only, the sizes battle_fx.gd and battle_snares.gd always gave them; the two older
# styles keep theirs. The lists are tower_arrow.gd's: [slot, corners, 1 for the shaded half]. A slot is a colour of ink_arrow.gdshader.
extends RefCounted

const Big := preload("res://godot/battle/tower_arrow.gd")
const GOLD := 5
const PALE := 4      # nearly white, a breath of the shot's own colour in it

# about 1.2 long, its middle at the origin, flying along +y; fatter than a real one, so its pen line leaves some wood to see
static func arrow() -> Array:
	var tip := Vector3(0, 0.72, 0); var f := []; var n := 4
	for i in n:
		var a := Vector3(cos(i * TAU / n) * 0.13, 0.36, sin(i * TAU / n) * 0.13); var b := Vector3(cos((i + 1) * TAU / n) * 0.13, 0.36, sin((i + 1) * TAU / n) * 0.13)
		f.append_array([[tip, a, b], [Vector3(0, 0.42, 0), a, b]])
	var out := [[Big.WOOD, Big._rod(0.045, -0.5, 0.42)], [Big.STEEL, Big._solid(f, Vector3(0, 0.46, 0))]]
	for i in 3:
		var b := Basis(Vector3.UP, i * TAU / 3.0)
		out.append([PALE, _slab(b, [Vector3(0, -0.22, 0.03), Vector3(0, -0.32, 0.17), Vector3(0, -0.62, 0.19), Vector3(0, -0.52, 0.03)], 0.012)])
	return out

# a thrown spear, 1.7 long along +y: a wooden shaft, a leaf of a blade of its own metal, a little sun below it (the Sunspear's)
static func spear() -> Array:
	var tip := Vector3(0, 0.98, 0); var f := []; var n := 4
	for i in n:
		var a := Vector3(cos(i * TAU / n) * 0.12, 0.58, sin(i * TAU / n) * 0.12); var b := Vector3(cos((i + 1) * TAU / n) * 0.12, 0.58, sin((i + 1) * TAU / n) * 0.12)
		f.append_array([[tip, a, b], [Vector3(0, 0.42, 0), a, b]])
	return [[Big.WOOD, Big._rod(0.034, -0.78, 0.44)], [Big.OWN, Big._solid(f, Vector3(0, 0.62, 0))], [GOLD, Big._rod(0.10, 0.34, 0.42), 1], [Big.BIND, Big._rod(0.05, -0.12, 0.08)]]

# a war hammer, 1 long along +y, its head at the top, its cheeks in the side's colour: what a hero throws (Hammer throw)
static func hammer() -> Array:
	return [[Big.WOOD, Big._rod(0.045, -0.42, 0.44)], [Big.BIND, Big._rod(0.06, -0.50, -0.38)], [Big.OWN, _box(Vector3(0, 0.36, 0), Vector3(0.13, 0.15, 0.15))],
		[GOLD, _box(Vector3(0.15, 0.36, 0), Vector3(0.025, 0.17, 0.17))], [Big.STEEL, _box(Vector3(0.27, 0.36, 0), Vector3(0.10, 0.19, 0.19)), 1], [Big.STEEL, _spike(Basis(Vector3.BACK, 1.75), Vector3(-0.12, 0.38, 0), 0.13, 0.36)]]

# lightning bolts standing round a circle of 1, a long and a short one in turn, all facing +z (battle_abilities.gd turns that to the camera): Thunderclap's shock
static func shock() -> Array:
	var out := []; var n := 13; var zig := [[0.0, 0.0, 0.035], [0.075, 0.36, 0.05], [-0.03, 0.44, 0.045], [0.03, 1.0, 0.0]]      # [to the side, up, half as wide]
	for i in n:
		var a := TAU * i / n; var h := 1.0 if i % 2 == 0 else 0.6; var way := 1.0 if cos(a) > 0 else -1.0
		for k in 3:
			var p: Array = zig[k]; var q: Array = zig[k + 1]
			out.append([Big.OWN if i % 2 == 0 else PALE, _slab(Basis(), [Vector3(p[0] * way - p[2], p[1] * h, 0), Vector3(p[0] * way + p[2], p[1] * h, 0), Vector3(q[0] * way + q[2], q[1] * h, 0), Vector3(q[0] * way - q[2] - 0.001, q[1] * h, 0)], 0.012, Vector3.BACK, Vector3(cos(a), 0, sin(a)) * 0.95)])
	return out

# the gold ring under a hero's feet, flat, 1 from its middle to its rim, with four points
static func crest() -> Array:
	var ring := PackedVector3Array(); var points := PackedVector3Array(); var n := 24
	for i in n: ring.append_array(_arc(TAU * i / n, TAU * (i + 1) / n, 0.93, 1.0, 0.0, 0.02))
	for i in 4:
		points.append_array(_slab(Basis(Vector3.UP, PI / 4 + i * PI / 2), [Vector3(0.86, 0, 0), Vector3(1.0, 0, -0.11), Vector3(1.24, 0, 0), Vector3(1.0, 0, 0.11)], 0.02, Vector3.UP, Vector3(0, 0.02, 0)))
	return [[GOLD, ring], [GOLD, points]]

# a boulder with a few flat faces, 1 from middle to rim
static func stone() -> Array:
	var ring := []; var n := 6
	for y in 2:
		for i in n:
			var a := (i + 0.5 * y) * TAU / n; var r: float = [0.98, 0.84, 0.93, 0.80, 1.0, 0.88][(i * 2 + y) % n]
			ring.append(Vector3(cos(a) * r * 0.92, [-0.40, 0.36][y] + 0.09 * sin(i * 2.4 + y), sin(a) * r * 0.92))
	var top := Vector3(0.10, 0.88, -0.06); var low := Vector3(-0.06, -0.86, 0.05); var out := [[], []]
	for i in n:      # some of its faces are in shade whichever way it has turned, or it is one flat blot from above
		var j := (i + 1) % n
		out[int(i % 3 == 1)].append([ring[n + i], ring[n + j], top]); out[int(i % 2 == 0)].append([ring[i], ring[j], ring[n + i]])
		out[1].append([ring[i], ring[j], low]); out[int(i % 3 == 0)].append([ring[j], ring[n + j], ring[n + i]])
	return [[Big.OWN, Big._solid(out[0], Vector3.ZERO)], [Big.OWN, Big._solid(out[1], Vector3.ZERO), 1]]

# one link, 1 long, along +y: a flat hoop with six corners
static func link() -> Array:
	var c := PackedVector3Array(); var n := 6
	for i in n:
		var q := []
		for k in 2:
			var a := (i + k + 0.5) * TAU / n; var o := Vector3(sin(a) * 0.62, cos(a), 0)
			q.append([o * 0.27 + Vector3(0, 0, 0.12), o * 0.52 + Vector3(0, 0, 0.12), o * 0.52 - Vector3(0, 0, 0.12), o * 0.27 - Vector3(0, 0, 0.12)])
		var f := []
		for j in 4:
			var l := (j + 1) % 4; f.append_array([[q[0][j], q[1][j], q[1][l]], [q[0][j], q[1][l], q[0][l]]])
		c.append_array(Big._solid(f))
	return [[Big.STEEL, c]]

# the hook at the chain's end, point first along +y: a shaft and three barbs bent back
static func hook() -> Array:
	var out := [[Big.BIND, Big._rod(0.10, -0.92, 0.0)], [Big.STEEL, _spike(Basis(), Vector3(0, -0.06, 0), 0.19, 0.46)]]
	for i in 3:
		var b := Basis(Vector3.UP, i * TAU / 3.0) * Basis(Vector3(0, 0, 1), -2.5)
		out.append([Big.STEEL, _spike(b, Vector3(0, 0.02, 0), 0.14, 0.66), i % 2])
	return out

# the burst of a unit that splits, seen flat on, 1 from its middle to its longest points: drops flying out all round, long and short in turn
static func pop() -> Array:
	var out := []; var n := 10
	for i in n:
		var b := Basis(Vector3.BACK, TAU * (i + 0.5) / n); var long := i % 2 == 0
		var at := b * Vector3(0, 0.62, 0); var r := 0.085 if long else 0.06; var f := []
		for j in 4:      # a drop: a long point outward, a blunt one back
			var p := at + b * Vector3(cos(j * TAU / 4) * r, 0, sin(j * TAU / 4) * r); var q := at + b * Vector3(cos((j + 1) * TAU / 4) * r, 0, sin((j + 1) * TAU / 4) * r)
			f.append_array([[b * Vector3(0, 1.0 if long else 0.86, 0), p, q], [b * Vector3(0, 0.50, 0), p, q]])
		out.append([Big.OWN if long else PALE, Big._solid(f, at)])
	return out

# ---------- the heroes' own (battle_abilities.gd) ----------
# a leaf, 1 long along +y, its face towards +z, one half of it in shade (Living armor, Rebirth)
static func leaf() -> Array:
	var out := []
	for k in 2:
		var w := 1.0 - 2.0 * k
		out.append([Big.OWN, _slab(Basis(), [Vector3(0, -0.5, 0), Vector3(0.23 * w, -0.16, 0.05), Vector3(0.21 * w, 0.14, 0.05), Vector3(0, 0.5, 0)], 0.02, Vector3.BACK), k])
	return out

# a crystal of ice standing on +y, 1 high (a Blizzard's); in bone it is a tooth (Collector)
static func ice() -> Array: return [[Big.OWN, _spike(Basis(), Vector3.ZERO, 0.19, 1.0)], [PALE, _spike(Basis(Vector3.UP, 0.5) * Basis(Vector3.BACK, -0.5), Vector3(0.08, 0, 0.05), 0.12, 0.55)]]

# a snowflake with six arms, 1 from its middle to their ends, its face towards +z
static func flake() -> Array:
	var out := []
	for i in 6:
		var b := Basis(Vector3.BACK, i * TAU / 6.0)
		out.append([PALE if i % 2 else Big.OWN, _slab(b, [Vector3(-0.10, 0, 0), Vector3(0.10, 0, 0), Vector3(0.24, 0.72, 0), Vector3(-0.24, 0.72, 0)], 0.03, Vector3.BACK)])
		out.append([PALE if i % 2 else Big.OWN, _slab(b, [Vector3(-0.24, 0.72, 0), Vector3(0.24, 0.72, 0), Vector3(0, 1.0, 0), Vector3(-0.001, 1.0, 0)], 0.03, Vector3.BACK)])
	return out

# a lance of sunlight, 1 long, flying along +y with its point at the origin like the towers' arrow (Sun lance)
static func lance() -> Array:
	var tip := Vector3.ZERO; var l := Vector3(-0.10, -0.27, 0); var r := Vector3(0.10, -0.27, 0); var up := Vector3(0, -0.24, 0.045); var dn := Vector3(0, -0.24, -0.045); var end := Vector3(0, -0.40, 0); var out := []
	for h in [[r, 0], [l, 1]]: out.append([GOLD, Big._solid([[tip, h[0], up], [tip, dn, h[0]], [end, h[0], up], [end, dn, h[0]]], Vector3(0, -0.24, 0)), h[1]])
	out.append([PALE, Big._rod(0.026, -0.92, -0.36)])
	for k in 3:      # rays bent back along it, each pair shorter
		for w in [-1.0, 1.0]: out.append([GOLD, _spike(Basis(Vector3.BACK, w * (PI - 0.42)), Vector3(0, -0.40 - 0.15 * k, 0), 0.03, 0.27 - 0.05 * k)])
	return out

# a gilded gearwheel, lying flat, 1 from its middle to the ends of its teeth (Rebuild)
static func cog() -> Array:
	var ring := PackedVector3Array(); var teeth := PackedVector3Array(); var n := 16
	for i in n: ring.append_array(_arc(TAU * i / n, TAU * (i + 1) / n, 0.42, 0.76, -0.10, 0.10))
	for i in 8: teeth.append_array(_slab(Basis(Vector3.UP, i * TAU / 8), [Vector3(0.72, 0, -0.17), Vector3(1.0, 0, -0.10), Vector3(1.0, 0, 0.10), Vector3(0.72, 0, 0.17)], 0.10, Vector3.UP))
	return [[GOLD, ring], [GOLD, teeth, 1]]

# the crescent a quick blade leaves in the air, round the origin at 1, from below to above on its right, its face towards +z (Riposte, Inferno)
static func cut() -> Array:
	var out := []; var n := 12
	for lay in [[Big.OWN, 0.0, 0.42, 0.02], [PALE, 0.06, 0.22, 0.05]]:
		var c := PackedVector3Array(); var last := []
		for i in n + 1:
			var a := 1.25 * (2.0 * i / n - 1.0); var d := Vector3(cos(a), sin(a), 0); var fat: float = lay[2] * pow(maxf(0.0, cos(a / 1.25 * PI / 2)), 0.7) + 0.002; var from: float = 1.0 - lay[1] * minf(1.0, fat * 6.0)
			var z := Vector3(0, 0, lay[3]); var q := [d * from + z, d * (from - fat) + z, d * (from - fat) - z, d * from - z]
			if i:      # no walls between the pieces, or the pen line would draw them
				var f := []
				for j in 4: f.append_array([[last[j], q[j], q[(j + 1) % 4]], [last[j], q[(j + 1) % 4], last[(j + 1) % 4]]])
				c.append_array(Big._solid(f))
			last = q
		out.append([lay[0], c])
	return out

# ---------- what the Dragonkin and the Tidefolk leave in the air (dragon_tide_fx.gd) ----------
# a flame, 1 high, its foot at the origin, its face towards +z
static func flame() -> Array:
	return [[Big.OWN, _flat([[0, -0.03], [0.19, 0.05], [0.27, 0.27], [0.20, 0.47], [0.24, 0.68], [0.09, 0.62], [0.02, 1.0], [-0.12, 0.60], [-0.26, 0.36], [-0.21, 0.07]], Vector2(0, 0.3), 0.05)],
		[GOLD, _flat([[0, 0.02], [0.11, 0.08], [0.14, 0.24], [0.06, 0.36], [0.01, 0.60], [-0.07, 0.34], [-0.13, 0.22], [-0.10, 0.07]], Vector2(0, 0.2), 0.09)]]

# a drop of water, 1 high, its middle at the origin, its face towards +z
static func drop() -> Array:
	return [[Big.OWN, _flat([[0, -0.44], [0.22, -0.36], [0.31, -0.14], [0.20, 0.10], [0, 0.56], [-0.20, 0.10], [-0.31, -0.14], [-0.22, -0.36]], Vector2(0, -0.1), 0.06)],
		[PALE, _flat([[-0.18, -0.18], [-0.09, -0.20], [-0.06, 0.02], [-0.10, 0.10]], Vector2(-0.11, -0.07), 0.10)]]

# a gold coin, 1 from its middle to its rim, its face towards +z
static func coin() -> Array:
	var out := []
	for lay in [[1.0, 0.10, 0], [0.62, 0.15, 1]]: out.append([GOLD, _flat(range(10).map(func(i): return [cos(i * TAU / 10) * lay[0], sin(i * TAU / 10) * lay[0]]), Vector2.ZERO, lay[1]), lay[2]])
	return out

# a dragon's right wing, spread along +x from its root at the origin, about 1.3 long, its face towards +z: the skin in its own colour, the bones gold
static func wing() -> Array:
	var wrist := [0.36, 0.56]; var tips := [[1.30, 0.34], [1.02, -0.18], [0.56, -0.36]]
	var out := [[Big.OWN, _flat([[0, -0.08], [0.05, 0.22], wrist, [0.80, 0.60], tips[0], [0.98, 0.16], tips[1], [0.70, 0.0], tips[2], [0.24, -0.06]], Vector2(0.46, 0.2), 0.025)]]
	for q in [[[0, 0], wrist, 0.035]] + tips.map(func(t): return [wrist, t, 0.02]):
		var a := Vector2(q[0][0], q[0][1]); var b := Vector2(q[1][0], q[1][1]); var w := (b - a).orthogonal().normalized() * float(q[2])
		out.append([GOLD, _flat([[a.x + w.x, a.y + w.y], [b.x + w.x * 0.2, b.y + w.y * 0.2], [b.x - w.x * 0.2, b.y - w.y * 0.2], [a.x - w.x, a.y - w.y]], (a + b) / 2, 0.055)])
	return out

# one piece of a tentacle, 1 long along +y and 1 thick, a little thinner at its far end
static func joint() -> Array:
	var f := []; var n := 6; var rings := [[-0.12, 0.40], [0.12, 0.52], [0.80, 0.47], [1.08, 0.30]]
	var at := func(k: int, i: int) -> Vector3: return Vector3(cos(i * TAU / n) * rings[k][1], rings[k][0], sin(i * TAU / n) * rings[k][1])
	for i in n:
		for k in 3: f.append_array([[at.call(k, i), at.call(k, i + 1), at.call(k + 1, i + 1)], [at.call(k, i), at.call(k + 1, i + 1), at.call(k + 1, i)]])
		f.append([Vector3(0, -0.12, 0), at.call(0, i), at.call(0, i + 1)]); f.append([Vector3(0, 1.08, 0), at.call(3, i), at.call(3, i + 1)])
	return [[Big.OWN, _solid_by(f)]]

# a wave rolling towards +x: 1 high, across the lane from z -1 to 1, its foam at the top and at its foot. Its edge runs in bows, so it never looks like a wall
static func swell() -> Array:
	var cut := [[-1.5, 0.0], [-0.75, 0.34], [-0.25, 0.80], [0.10, 1.0], [0.42, 0.86], [0.52, 0.64], [0.24, 0.60], [0.14, 0.30], [0.36, 0.0]]
	var n := 16; var body := PackedVector3Array(); var back := PackedVector3Array(); var foam := PackedVector3Array(); var foot := PackedVector3Array()
	var at := func(j: int, i: int) -> Vector3:
		var z := 2.0 * j / n - 1.0; var up := (0.80 + 0.20 * sin(j * 0.9)) * pow(maxf(0.0, 1.0 - z * z), 0.45)
		return Vector3(float(cut[i][0]) + 0.16 * sin(j * 1.3 + 0.6) - 0.8 * z * z, float(cut[i][1]) * up, z)
	for j in n:
		for i in cut.size() - 1:
			var a: Vector3 = at.call(j, i); var b: Vector3 = at.call(j, i + 1); var c: Vector3 = at.call(j + 1, i + 1); var d: Vector3 = at.call(j + 1, i)
			var to := foam if i in [2, 3, 4] else foot if i == 7 else back if i == 0 else body
			to.append_array([a, c, b, a, d, c])
	return [[Big.OWN, back, -1.4], [Big.OWN, body, -0.75], [PALE, foam, -0.4], [PALE, foot]]      # (below 0: a step lighter, so its back isn't a dark wall)

# a flat shape facing +z, this thick to either side: its corners in a row round `mid`, from where all of them can be seen
static func _flat(p: Array, mid: Vector2, thick: float) -> PackedVector3Array:
	var f := []; var m := Vector3(mid.x, mid.y, 0); var w := Vector3(0, 0, thick)
	for i in p.size():
		var a := Vector3(p[i][0], p[i][1], 0); var b := Vector3(p[(i + 1) % p.size()][0], p[(i + 1) % p.size()][1], 0)
		f.append_array([[m + w, a + w, b + w], [m - w, a - w, b - w], [a + w, a - w, b - w], [a + w, b - w, b + w]])
	return Big._solid(f, m)

# a solid along +y, each face turned away from the point of its middle line at its own height
static func _solid_by(faces: Array) -> PackedVector3Array:
	var c := PackedVector3Array()
	for f in faces:
		var y: float = (f[0].y + f[1].y + f[2].y) / 3.0
		c.append_array(Big._solid([f], Vector3(0, clampf(y, 0.1, 0.8), 0)))
	return c

# one jaw of a snare, lying flat to the right of its hinge (the z axis) with its teeth up; radius 1
static func jaw() -> Array:
	var iron := PackedVector3Array(); var edge := PackedVector3Array(); var teeth := PackedVector3Array(); var n := 7
	for i in n:
		var a0 := -PI / 2 + PI * i / n; var a1 := a0 + PI / n; var mid := (a0 + a1) / 2.0
		iron.append_array(_arc(a0, a1, 0.86, 1.06, 0.0, 0.11)); edge.append_array(_arc(a0, a1, 0.95, 1.06, 0.11, 0.15))
		teeth.append_array(_spike(Basis(Vector3.UP, -mid) * Basis(Vector3.BACK, 0.75), Vector3(cos(mid) * 0.97, 0.08, sin(mid) * 0.97), 0.135, 0.50))
	return [[Big.BIND, iron], [Big.STEEL, edge, 1], [PALE, teeth]]

static func plate() -> Array: return [[Big.OWN, Big._rod(0.52, 0.0, 0.13)]]
static func cross() -> Array:
	var out := []
	for k in 2: out.append([Big.OWN, _slab(Basis(Vector3.UP, PI / 4 + k * PI / 2), [Vector3(-0.75, 0, -0.16), Vector3(0.75, 0, -0.16), Vector3(0.75, 0, 0.16), Vector3(-0.75, 0, 0.16)], 0.07, Vector3.UP, Vector3(0, 0.07 + 0.012 * k, 0))])
	return out

# a flat four-cornered piece, this thick to either side of it
static func _slab(b: Basis, p: Array, thick: float, across := Vector3.RIGHT, at := Vector3.ZERO) -> PackedVector3Array:
	var w := across * thick; var f := []
	for j in [[0, 1, 2], [0, 2, 3]]:
		f.append(j.map(func(k): return at + b * (p[k] + w))); f.append(j.map(func(k): return at + b * (p[k] - w)))
	for j in 4:
		var k := (j + 1) % 4
		f.append([at + b * (p[j] + w), at + b * (p[j] - w), at + b * (p[k] - w)]); f.append([at + b * (p[j] + w), at + b * (p[k] - w), at + b * (p[k] + w)])
	return Big._solid(f)

# a box round `at`, this far to each side of it
static func _box(at: Vector3, r: Vector3) -> PackedVector3Array:
	return _slab(Basis(), [Vector3(0, -r.y, -r.z), Vector3(0, r.y, -r.z), Vector3(0, r.y, r.z), Vector3(0, -r.y, r.z)], r.x, Vector3.RIGHT, at)

# four-sided, its foot at `at`, along b's y
static func _spike(b: Basis, at: Vector3, r: float, long: float) -> PackedVector3Array:
	var f := []; var tip := at + b * Vector3(0, long, 0)
	for i in 4:
		var p := at + b * Vector3(cos(i * TAU / 4) * r, 0, sin(i * TAU / 4) * r); var q := at + b * Vector3(cos((i + 1) * TAU / 4) * r, 0, sin((i + 1) * TAU / 4) * r)
		f.append_array([[tip, p, q], [at, p, q]])
	return Big._solid(f, at + b * Vector3(0, long * 0.3, 0))

# a piece of a flat hoop, between two angles, two radii and two heights
static func _arc(a0: float, a1: float, r0: float, r1: float, y0: float, y1: float) -> PackedVector3Array:
	var q := []
	for a in [a0, a1]: q.append([Vector3(cos(a) * r0, y0, sin(a) * r0), Vector3(cos(a) * r1, y0, sin(a) * r1), Vector3(cos(a) * r1, y1, sin(a) * r1), Vector3(cos(a) * r0, y1, sin(a) * r0)])
	var f := [[q[0][0], q[0][1], q[0][2]], [q[0][0], q[0][2], q[0][3]], [q[1][0], q[1][1], q[1][2]], [q[1][0], q[1][2], q[1][3]]]
	for j in 4:
		var l := (j + 1) % 4; f.append_array([[q[0][j], q[1][j], q[1][l]], [q[0][j], q[1][l], q[0][l]]])
	return Big._solid(f)
