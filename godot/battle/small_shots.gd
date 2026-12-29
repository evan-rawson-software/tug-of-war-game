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
