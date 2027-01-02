# What stands on the run map besides its trees and hills, built with the ink battlefield's own kit (godot/battle/lands/ink/kit.gd) and seen from the
# front: villages, a mill and your side's camps in the meadows, old ruins and the harvest in the autumn woods, the enemy's works and old bones in the
# burnt land, and what sails the sea. map_sprites.gd takes their pictures, core/war_map.gd scatters them.
extends RefCounted

const Draw := preload("res://godot/battle/lands/ink/kit.gd")
const Far := preload("res://godot/battle/lands/ink/far.gd")
const YOURS := Draw.YOURS; const FOES := Draw.FOES
const GLOW := 14             # map_sprites.gd turns the kit's moss into embers for these pictures
# name -> how heavy its outline is
const ALL := {"village": 0.0027, "hamlet": 0.0027, "mill": 0.0026, "lookout": 0.0026, "ring": 0.0027, "camp": 0.0027, "ruin": 0.0027, "columns": 0.0027, "ricks": 0.0027, "chapel": 0.0027, "thrower": 0.0027,
	"foe_camp": 0.0027, "bones": 0.0026, "burnt": 0.0026, "gate": 0.0027, "pyre": 0.0027, "volcano": 0.0030, "ship": 0.0026, "foe_ship": 0.0026, "serpent": 0.0026, "light": 0.0026, "skerry": 0.0027}

static func build(id: String, K: Draw.Ink) -> void:
	match id:
		"village":
			house(K, Vector3(-2.6, 0, -1.6), 0.35, 1.0, 11); house(K, Vector3(0.3, 0, -2.2), -0.25, 1.15, 3); house(K, Vector3(3.0, 0, -1.0), -0.5, 0.95, 11)
			house(K, Vector3(-0.9, 0, 1.2), 0.2, 0.95, YOURS); house(K, Vector3(2.0, 0, 1.7), -0.3, 0.85, 3); _fence(K, Vector3(-3.6, 0, 2.2), Vector3(-1.9, 0, 3.0), 4)
			_rick(K, Vector3(-3.4, 0, 0.9), 0.6)
		"hamlet":
			house(K, Vector3(-1.5, 0, -0.5), 0.3, 1.1, 3); house(K, Vector3(1.4, 0, 0.1), -0.35, 0.95, 11); _fence(K, Vector3(-3.0, 0, 1.6), Vector3(0.2, 0, 2.2), 6)
		"mill": _mill(K)
		"lookout": _tower(K, YOURS)
		"ring":
			for k in 7:
				var a := k / 7.0 * TAU + 0.35; var h := 1.5 + 0.5 * sin(k * 2.3)
				K.push(Vector3(cos(a) * 2.6, 0, sin(a) * 1.9), a, 1.0, Vector3(0.0, 0, 0.07 * sin(k * 5.0))); Draw.box(K, Vector3.ZERO, Vector3(0.55, h, 0.85), 0, 0.09, 0.5); K.pop()
			Draw.box(K, Vector3(-0.1, 0, 0), Vector3(1.2, 0.45, 0.8), 0, 0.06, 0.4)
		"camp", "foe_camp":
			var pal := YOURS if id == "camp" else FOES
			Draw.tent(K, Vector3(-2.3, 0, -0.9), 0.45, 1.0, pal); Draw.tent(K, Vector3(1.0, 0, -1.8), -0.2, 1.1, pal); Draw.tent(K, Vector3(3.5, 0, 0.2), -0.55, 0.9, pal)
			Draw.banner(K, Vector3(-0.3, 0, 0.9), pal, 1.0, 5.2); _fire(K, Vector3(1.1, 0, 1.9), 0.8)
		"ruin":
			for q in [[-1, [2.4, 1.9, 1.5, 0.9]], [1, [2.9, 2.2, 1.0]]]:
				var y := 0.0
				for ln in q[1]:
					var x := 0.8
					while x < 0.8 + ln - 0.3: var w := minf(K.rnd(0.9, 1.3), 0.8 + ln - x); Draw.box(K, Vector3(q[0] * (x + w / 2), y, 0), Vector3(w * 0.97, 0.7, 0.85), 0, 0.05, 0.4); x += w
					y += 0.7
			Draw.box(K, Vector3(-0.1, 2.75, 0), Vector3(3.4, 0.62, 1.0), 0, 0.06, 0.4); Draw.box(K, Vector3(-0.8, 3.37, 0), Vector3(1.5, 0.45, 0.8), 0, 0.08, 0.4)
			for q in [[2.5, 1.5, 0.6], [-2.4, 1.7, 0.5], [1.1, 2.2, 0.4]]: K.push(Vector3(q[0], 0, q[1]), q[1]); Draw.box(K, Vector3.ZERO, Vector3(q[2] * 2, q[2] * 1.2, q[2] * 1.5), 0, 0.08, 0.4); K.pop()
		"columns":
			for q in [[-2.6, -0.6, 4.4, 1], [-0.5, -0.9, 4.4, 1], [1.7, -0.6, 2.3, 0], [3.5, 0.2, 3.3, 0]]:
				K.push(Vector3(q[0], 0, q[1])); Draw.box(K, Vector3.ZERO, Vector3(1.5, 0.4, 1.5), 1, 0.04, 0.4); var h: float = q[2]
				Far.turned(K, Vector3(0, 0.4, 0), [[h, 0.48], [h * 0.5, 0.54], [0.0, 0.64]], 8, 1, 0.35)
				if q[3]: Draw.box(K, Vector3(0, h + 0.4, 0), Vector3(1.5, 0.4, 1.4), 1, 0.05, 0.4)
				K.pop()
			Draw.box(K, Vector3(-1.5, 5.2, -0.75), Vector3(3.9, 0.55, 1.2), 1, 0.06, 0.4)
			K.push(Vector3(0.6, 0.5, 1.7), 0.35, 1.0, Vector3(0, 0, PI / 2)); Far.turned(K, Vector3.ZERO, [[1.2, 0.48], [-1.2, 0.54]], 8, 1, 0.35); K.pop()
		"ricks":
			for q in [[-2.1, -0.4, 1.0], [0.1, -1.2, 1.2], [2.3, -0.2, 0.95], [-0.5, 1.3, 0.8]]: _rick(K, Vector3(q[0], 0, q[1]), q[2])
			K.push(Vector3(2.0, 0, 1.9), -0.25, 0.9)      # a cart of straw
			Draw.box(K, Vector3(0, 0.75, 0), Vector3(2.6, 0.5, 1.3), 3, 0.03, 0.3); K.shard(Vector3(0, 1.95, 0), 0.95, 0.9, [[0.0, 0.3], [0.5, 1.0], [1.0, 1.25]], {"n": 7, "pal": 5, "line": 0.6, "sq": Vector2(1.25, 0.7), "rot": 0.0})
			for x in [-0.75, 0.8]: Far.wheel(K, Vector3(x, 0.62, 0.85), 0.6)
			K.beam(Vector3(1.3, 0.85, 0.3), Vector3(3.0, 0.3, 0.3), 0.08, 0.06, 3, 4); K.pop()
		"chapel":
			Draw.box(K, Vector3(0.8, 0, 0), Vector3(3.4, 2.2, 2.2), 1, 0.03, 0.4); gable(K, Vector3(0.8, 2.2, 0), 2.0, 1.45, 1.7, 2)
			Draw.box(K, Vector3(-1.7, 0, 0.1), Vector3(1.7, 3.9, 1.7), 1, 0.03, 0.4); _spire(K, Vector3(-1.7, 3.9, 0.1), 1.2, 2.7, 2)
			_hole(K, Vector3(-1.7, 0.0, 0.97), 0.62, 1.2); _hole(K, Vector3(-1.7, 2.5, 0.97), 0.36, 0.8)
			for x in [0.1, 1.6]: _hole(K, Vector3(x, 0.8, 1.13), 0.4, 0.9)
		"thrower": _thrower(K)
		"bones": _bones(K)
		"burnt":      # a tower that was held once: half of it gone, embers in its windows
			Far.turned(K, Vector3.ZERO, [[3.4, 1.35], [1.6, 1.45], [0.0, 1.75]], 9, 10, 0.5, 1.0, 0.05)
			for q in [[-0.95, 3.4, 0.3, 0.8, 1.8], [-0.45, 3.4, -0.7, 0.9, 1.1], [0.35, 3.4, -0.9, 0.9, 0.5], [-0.75, 3.4, 0.9, 0.6, 0.8]]: Draw.box(K, Vector3(q[0], q[1], q[2]), Vector3(q[3], q[4], 0.6), 10, 0.12, 0.5)
			_hole(K, Vector3(-0.2, 0.0, 1.72), 0.9, 1.5, 14); _hole(K, Vector3(0.35, 2.2, 1.45), 0.45, 0.8, 14)
			K.beam(Vector3(0.3, 2.9, 0.2), Vector3(2.2, 4.6, 0.5), 0.16, 0.12, 8, 4); K.beam(Vector3(1.9, 0, 1.3), Vector3(0.9, 2.7, 0.8), 0.15, 0.1, 8, 4)
			for q in [[2.5, 0.2, 0.7], [-2.5, 0.8, 0.55], [1.7, 1.7, 0.45]]: K.push(Vector3(q[0], 0, q[1]), q[0]); Draw.box(K, Vector3.ZERO, Vector3(q[2] * 2, q[2], q[2] * 1.4), 10, 0.1, 0.4); K.pop()
		"gate":
			for sd in [-1.0, 1.0]:
				for k in 5: var x: float = sd * (1.5 + k * 0.72); K.tube([Vector3(x, -0.1, -0.1 * k), Vector3(x, 2.0 + 0.3 * (k % 2), -0.1 * k), Vector3(x, 2.8 + 0.3 * (k % 2), -0.1 * k)], [0.36, 0.32, 0.0], 3, 6, 0.3, 1.0)
				K.beam(Vector3(sd * 1.3, 1.3, 0.35), Vector3(sd * 4.7, 1.25, -0.1), 0.1, 0.1, 8, 4)
				K.tube([Vector3(sd * 1.05, -0.1, 0), Vector3(sd * 1.05, 3.9, 0), Vector3(sd * 1.05, 4.7, 0)], [0.36, 0.3, 0.0], 3, 6, 0.3, 1.0)
				Draw.flap(K, Vector3(sd * 1.05 - 0.42, 3.4, 0.38), Vector3(sd * 1.05 + 0.42, 3.4, 0.38), Vector3(0, -2.0, 0.05), FOES, 1.0)
				K.tube([Vector3(sd * 2.2, 0, 1.6), Vector3(sd * 2.5, 1.5, 2.1)], [0.2, 0.0], 3, 5, 0.2, 0.9); K.tube([Vector3(sd * 3.5, 0, 1.4), Vector3(sd * 3.8, 1.4, 1.9)], [0.2, 0.0], 3, 5, 0.2, 0.9)
			K.beam(Vector3(-1.5, 3.35, 0), Vector3(1.5, 3.45, 0), 0.2, 0.2, 3, 5, 0.3, 1.0)
		"pyre": _fire(K, Vector3.ZERO, 2.2); Draw.banner(K, Vector3(-3.1, 0, -0.6), FOES, -1.0, 4.4); Draw.banner(K, Vector3(3.1, 0, -0.6), FOES, 1.0, 4.4)
		"volcano":
			K.shard(Vector3(0, 7.2, 0), 2.1, 7.2, [[0.0, 0.62], [0.05, 0.84], [0.3, 1.35], [0.6, 2.05], [1.0, 3.3]], {"n": 9, "pal": 10, "line": 0.9, "top": GLOW, "jag": 0.10})
			for q in [[-4.9, 1.2, 3.2, 1.3], [4.7, 1.0, 3.8, 1.35], [2.4, 3.2, 2.0, 1.1], [-2.6, 3.4, 2.3, 1.0]]: K.shard(Vector3(q[0], q[2], q[1]), q[3], q[2], [[0.0, 0.08], [0.2, 0.4], [1.0, 1.35]], {"n": 6, "pal": 10, "line": 0.8})
			for q in [[0.5, 0.45, 0.30], [-0.5, 0.20, 0.22], [1.15, 0.15, 0.2]]:      # lava down its sides
				var pts := []; var ws := []
				for k in 9: var u := k / 8.0; var y: float = 7.15 * (1.0 - u * (0.55 + q[1])); var rad: float = 2.1 * lerpf(0.72, 2.6, pow(1.0 - y / 7.2, 0.9)) ; var a: float = PI / 2 - q[0] * 0.55 + 0.10 * sin(k * 1.9 + q[0]); pts.append(Vector3(cos(a) * rad, y, sin(a) * rad + 0.05)); ws.append(q[2] * lerpf(1.25, 0.35, u))
				K.tube(pts, ws, GLOW, 5, 0.0, 0.7)
		"ship", "foe_ship": _ship(K, YOURS if id == "ship" else FOES)
		"serpent":
			for q in [[0.0, 1.0], [2.3, 0.72], [4.1, 0.45]]:
				var pts := []; var ws := []
				for k in 9: var a := k / 8.0 * PI; pts.append(Vector3(q[0] - cos(a) * 0.9 * q[1], sin(a) * 1.5 * q[1] - 0.25, 0.1 * sin(a))); ws.append(0.42 * q[1])
				Far.limb(K, pts, ws, 2, 7, 0.0, 0.3, 1.0)
				for k in 3: var a := (k + 1) / 4.0 * PI; var p := Vector3(q[0] - cos(a) * 1.15 * q[1], sin(a) * 1.85 * q[1] - 0.25, 0); K.shard(p + Vector3(0, 0.35 * q[1], 0), 0.2 * q[1], 0.5 * q[1], [[0.0, 0.0], [1.0, 1.0]], {"n": 4, "pal": 7, "line": 0.0})
			Far.limb(K, [Vector3(-1.7, -0.25, 0), Vector3(-1.9, 1.3, 0), Vector3(-2.3, 2.5, 0.1), Vector3(-3.0, 2.95, 0.2)], [0.5, 0.44, 0.38, 0.4], 2, 7, 0.0, 0.3, 1.0)
			K.push(Vector3(-3.25, 2.95, 0.25), 0.0, 1.0, Vector3(0, 0, 0.15)); K.loft([[Vector3(0.35, 0.45, 0.4), Vector3(0.35, 0.45, -0.4), Vector3(0.35, -0.3, -0.35), Vector3(0.35, -0.3, 0.35)], [Vector3(-1.1, 0.12, 0.2), Vector3(-1.1, 0.12, -0.2), Vector3(-1.1, -0.18, -0.16), Vector3(-1.1, -0.18, 0.16)]], [Vector3(0.35, 0.05, 0), Vector3(-1.1, -0.03, 0)], 2, 0.3, 1.0, true, -1, true)
			K.beam(Vector3(0.1, 0.4, 0.15), Vector3(0.9, 1.15, 0.2), 0.13, 0.0, 13, 4); K.beam(Vector3(0.1, 0.4, -0.15), Vector3(0.8, 1.25, -0.3), 0.13, 0.0, 13, 4); Draw.box(K, Vector3(-0.1, 0.05, 0.36), Vector3(0.24, 0.16, 0.06), GLOW, 0.0, 0.0, 0.3); K.pop()
		"light":
			for q in [[0, 0, 0.8, 2.1], [-1.8, 0.5, 0.45, 1.2], [1.9, 0.4, 0.5, 1.3]]: K.shard(Vector3(q[0], q[2], q[1]), q[3], q[2] + 0.5, [[0.0, 0.8], [0.4, 1.0], [1.0, 1.15]], {"n": 7, "jag": 0.1})
			for k in 3: var b := 1.05 - k * 0.15; Far.turned(K, Vector3(0, 0.7 + k * 1.35, 0), [[1.35, b - 0.13], [0.0, b]], 9, 4 if k != 1 else 7, 0.0)
			Draw.box(K, Vector3(0, 4.75, 0), Vector3(1.9, 0.25, 1.9), 8, 0.0); Far.turned(K, Vector3(0, 5.0, 0), [[0.85, 0.55], [0.0, 0.55]], 8, GLOW, 0.0); _spire(K, Vector3(0, 5.85, 0), 0.95, 0.95, 7)
		"skerry":
			for q in [[0, 0, 1.3, 0.8], [-1.5, 0.3, 0.7, 0.7], [1.4, 0.4, 0.55, 0.6]]: K.shard(Vector3(q[0], q[2], q[1]), q[3], q[2] + 0.2, [[0.0, 0.2], [0.35, 0.75], [1.0, 1.3]], {"n": 6})

# ---------- its parts ----------
# a pitched roof, its ridge along x: eaves w by d (half), h high, over c
static func gable(K: Draw.Ink, c: Vector3, w: float, d: float, h: float, pal: int) -> void:
	for sd in [1.0, -1.0]:
		var a := c + Vector3(-w, h, 0); var b := c + Vector3(w, h, 0); var e := c + Vector3(w, -0.18, d * sd); var f := c + Vector3(-w, -0.18, d * sd)
		K.quad([a, b, e, f], Vector3(0, d, sd * h), pal, [Vector3(-0.5, 1, 0), Vector3(0.5, 1, 0), Vector3(0.6, -0.2, sd), Vector3(-0.6, -0.2, sd)], 0.45)
		K.quad([a + Vector3(0, -0.14, 0), f + Vector3(0, -0.14, 0), e + Vector3(0, -0.14, 0), b + Vector3(0, -0.14, 0)], Vector3(0, -d, -sd * h), 8, [Vector3(-0.5, 1, 0), Vector3(-0.6, -0.4, sd), Vector3(0.6, -0.4, sd), Vector3(0.5, 1, 0)], 0.0, 0.0)
	for sd in [-1.0, 1.0]: var x := c + Vector3(sd * (w - 0.22), 0, 0); K.quad([x + Vector3(0, h * 0.94, 0), x + Vector3(0, 0, d * 0.82), x, x + Vector3(0, 0, -d * 0.82)], Vector3(sd, 0, 0), 4, [Vector3.UP, Vector3(sd, 0, 1), Vector3(sd, -1, 0), Vector3(sd, 0, -1)], 0.0, 0.0)

static func _spire(K: Draw.Ink, c: Vector3, w: float, h: float, pal: int) -> void:
	K.shard(c + Vector3(0, h, 0), w, h, [[0.0, 0.03], [0.55, 0.52], [1.0, 1.25]], {"n": 8, "pal": pal, "line": 0.3, "jag": 0.0})

# a dark doorway or window on a wall that looks at us
static func _hole(K: Draw.Ink, p: Vector3, w: float, h: float, pal := 8) -> void:
	K.quad([p + Vector3(-w / 2, h * 0.75, 0.03), p + Vector3(w / 2, h * 0.75, 0.03), p + Vector3(w / 2, 0, 0.03), p + Vector3(-w / 2, 0, 0.03)], Vector3(0, 0, 1), pal, [Vector3.ZERO, Vector3.ZERO, Vector3.ZERO, Vector3.ZERO], 0.0, 0.0)
	K.quad([p + Vector3(-w * 0.1, h, 0.03), p + Vector3(w * 0.1, h, 0.03), p + Vector3(w / 2, h * 0.74, 0.03), p + Vector3(-w / 2, h * 0.74, 0.03)], Vector3(0, 0, 1), pal, [Vector3.ZERO, Vector3.ZERO, Vector3.ZERO, Vector3.ZERO], 0.0, 0.0)

static func house(K: Draw.Ink, at: Vector3, turn: float, s: float, pal: int) -> void:
	K.push(at, turn, s)
	Draw.box(K, Vector3.ZERO, Vector3(2.3, 1.25, 1.7), 4, 0.02, 0.0); gable(K, Vector3(0, 1.25, 0), 1.42, 1.2, 1.25, pal)
	_hole(K, Vector3(-0.35, 0, 0.86), 0.5, 0.95); _hole(K, Vector3(0.55, 0.45, 0.86), 0.38, 0.45)
	Draw.box(K, Vector3(0.75, 1.9, -0.35), Vector3(0.4, 1.0, 0.4), 0, 0.02, 0.0)
	K.pop()

static func _fence(K: Draw.Ink, a: Vector3, b: Vector3, n: int) -> void:
	for k in n: var p := a.lerp(b, k / float(n - 1)); K.beam(p, p + Vector3(0, 0.75, 0), 0.07, 0.06, 3, 4)
	K.beam(a + Vector3(0, 0.5, 0), b + Vector3(0, 0.5, 0), 0.05, 0.05, 3, 4)

static func _rick(K: Draw.Ink, p: Vector3, s: float) -> void:
	K.shard(p + Vector3(0, 1.9 * s, 0), 1.05 * s, 1.9 * s, [[0.0, 0.08], [0.25, 0.62], [0.65, 1.0], [1.0, 0.85]], {"n": 8, "pal": 5, "line": 0.9, "jag": 0.06})

static func _fire(K: Draw.Ink, p: Vector3, s: float) -> void:
	for k in 7: var a := k / 7.0 * TAU; K.beam(p + Vector3(cos(a) * s * 0.75, 0, sin(a) * s * 0.75), p + Vector3(-cos(a) * 0.1 * s, s * 0.9, -sin(a) * 0.1 * s), 0.13 * s, 0.07 * s, 8, 4, 0.0, 0.7)
	for q in [[0.0, 0.15, 1.9, 0.42], [-0.38, 0.2, 1.3, 0.3], [0.4, 0.1, 1.45, 0.32]]: K.shard(p + Vector3(q[0] * s, (0.35 + q[2]) * s, q[1] * s), q[3] * s, q[2] * s, [[0.0, 0.0], [0.5, 0.6], [0.8, 1.0], [1.0, 0.6]], {"n": 5, "pal": GLOW, "line": 0.0, "lean": Vector3(q[0] * 0.3, 0, 0)})

static func _mill(K: Draw.Ink) -> void:
	Far.turned(K, Vector3.ZERO, [[3.6, 0.95], [1.8, 1.2], [0.0, 1.55]], 8, 4, 0.3); _spire(K, Vector3(0, 3.6, 0), 1.05, 1.5, YOURS)
	_hole(K, Vector3(0.1, 0, 1.5), 0.7, 1.3); _hole(K, Vector3(0.1, 2.0, 1.16), 0.4, 0.6)
	var hub := Vector3(-0.1, 3.55, 1.35); K.beam(Vector3(0, 3.6, 0.2), hub + Vector3(0, 0, 0.2), 0.16, 0.14, 8, 6)
	for k in 4:
		var a := k * PI / 2 + 0.42; var d := Vector3(cos(a), sin(a), 0); var o := Vector3(-sin(a), cos(a), 0)
		K.beam(hub, hub + d * 2.7, 0.08, 0.05, 3, 4)
		for b in [[0.55, 1.55, 4], [1.55, 2.6, 4]]: K.quad([hub + d * b[0], hub + d * b[1], hub + d * b[1] + o * 0.68, hub + d * b[0] + o * 0.60], Vector3(0, 0, 1), b[2], [-d, d, d + o, -d + o], 0.0, 0.8)
	_fence(K, Vector3(1.6, 0, 1.5), Vector3(3.6, 0, 1.0), 4)

static func _tower(K: Draw.Ink, pal: int) -> void:
	for x in [-1.15, 1.15]:
		for z in [-1.0, 1.0]: K.beam(Vector3(x * 1.25, 0, z * 1.25), Vector3(x, 4.1, z), 0.17, 0.14, 3, 5, 0.2, 1.0)
	K.beam(Vector3(-1.35, 0.5, 1.2), Vector3(1.1, 3.0, 1.05), 0.09, 0.09, 3, 4); K.beam(Vector3(1.35, 0.5, 1.2), Vector3(-1.1, 3.0, 1.05), 0.09, 0.09, 3, 4)
	Draw.box(K, Vector3(0, 3.1, 0), Vector3(3.1, 0.3, 2.7), 3, 0.03, 0.4); Draw.box(K, Vector3(0, 3.4, 1.2), Vector3(3.0, 0.65, 0.16), 3, 0.03, 0.4)
	_spire(K, Vector3(0, 4.1, 0), 1.75, 1.7, pal); K.beam(Vector3(0, 5.6, 0), Vector3(0, 7.2, 0), 0.07, 0.05, 8, 4)
	Draw.flap(K, Vector3(0.05, 7.1, 0), Vector3(0.05, 6.3, 0), Vector3(1.7, 0.1, 0.1), pal, 1.0)

static func _thrower(K: Draw.Ink) -> void:
	for z in [-0.9, 0.9]:
		K.beam(Vector3(-2.3, 0.75, z), Vector3(2.4, 0.75, z), 0.22, 0.22, 3, 4, 0.4, 1.1)
		K.beam(Vector3(-1.4, 0.8, z), Vector3(-0.2, 3.1, z * 0.9), 0.20, 0.17, 3, 4, 0.3, 1.0); K.beam(Vector3(1.1, 0.8, z), Vector3(-0.1, 3.1, z * 0.9), 0.20, 0.17, 3, 4, 0.3, 1.0)
		for x in [-1.6, 1.7]: Far.wheel(K, Vector3(x, 0.68, z * 1.3), 0.72)
	K.beam(Vector3(-0.15, 3.05, -1.1), Vector3(-0.15, 3.05, 1.1), 0.24, 0.24, 8, 6, 0.0, 1.0)
	K.tube([Vector3(1.9, 1.5, 0), Vector3(-0.15, 3.05, 0), Vector3(-2.9, 5.0, 0)], [0.28, 0.24, 0.13], 3, 5, 0.3, 1.1); Draw.box(K, Vector3(2.0, 0.9, 0), Vector3(1.0, 1.0, 1.0), 8, 0.05)
	Draw.rope(K, Vector3(-2.9, 5.0, 0), Vector3(-2.2, 2.9, 0), 0.03, 0.05, 4, 3); K.shard(Vector3(-2.2, 3.1, 0), 0.5, 0.9, [[0.0, 0.5], [0.35, 1.0], [0.7, 0.95], [1.0, 0.5]], {"n": 6})
	for q in [[3.9, 0.5], [4.8, 0.9], [4.3, 1.3]]: K.shard(Vector3(q[0], 0.8, q[1]), 0.5, 0.85, [[0.0, 0.5], [0.3, 1.0], [0.7, 1.0], [1.0, 0.6]], {"n": 6})

static func _bones(K: Draw.Ink) -> void:      # a great beast that lay down here long ago
	var n := 6; var spine := []; var ws := []
	for k in n + 2: var q := k / float(n + 1); spine.append(Vector3(lerpf(-2.4, 4.6, q), 0.5 + 2.5 * sin(clampf(q * 0.85 + 0.12, 0, 1) * PI), -0.3)); ws.append(0.26 * (0.5 + 0.6 * sin(q * PI)))
	Far.limb(K, spine, ws, 13, 6, 0.12, 0.3, 1.0)
	for k in n:
		var a: Vector3 = spine[k + 1]; var wide := 0.5 + 0.5 * sin((k + 0.8) / n * PI)
		for sd in [-1.0, 1.0]:
			var pts := []; var rw := []
			for i in 6: var g := i / 5.0; pts.append(Vector3(a.x + 0.3 * g, lerpf(a.y, -0.1, 0.5 - 0.5 * cos(g * PI)), a.z + sd * 1.8 * wide * sin(g * PI * 0.86))); rw.append(0.2 * wide * lerpf(1.25, 0.7, g))
			K.tube(pts, rw, 13, 4, 0.0, 0.9)
	K.push(Vector3(-3.9, 0.1, 0.6), 0.35, 1.0)      # its skull, turned to us
	K.loft([[Vector3(-0.75, 1.9, -0.6), Vector3(0.75, 1.9, -0.6), Vector3(0.95, 1.6, 0.5), Vector3(-0.95, 1.6, 0.5)], [Vector3(-1.0, 1.1, -0.8), Vector3(1.0, 1.1, -0.8), Vector3(0.95, 0.95, 0.95), Vector3(-0.95, 0.95, 0.95)], [Vector3(-0.5, 0.0, -0.6), Vector3(0.5, 0.0, -0.6), Vector3(0.5, 0.0, 1.35), Vector3(-0.5, 0.0, 1.35)]], [Vector3(0, 1.75, 0), Vector3(0, 1.0, 0), Vector3(0, 0, 0.3)], 13, 0.2)
	for sd in [-1.0, 1.0]:
		K.quad([Vector3(0.2 * sd, 1.5, 0.76), Vector3(0.78 * sd, 1.52, 0.74), Vector3(0.7 * sd, 1.05, 0.98), Vector3(0.25 * sd, 1.0, 1.0)], Vector3(0, 0.2, 1), 8, [Vector3.ZERO, Vector3.ZERO, Vector3.ZERO, Vector3.ZERO], 0.0, 0.0)
		Far.limb(K, [Vector3(0.7 * sd, 1.7, -0.2), Vector3(1.5 * sd, 2.0, -0.2), Vector3(2.0 * sd, 2.7, 0.0), Vector3(1.9 * sd, 3.5, 0.2)], [0.3, 0.26, 0.17, 0.02], 13, 6, 0.06, 0.2, 1.0)
	K.pop()

static func _ship(K: Draw.Ink, pal: int) -> void:
	var rows := []; var mids := []
	for q in [[1.15, 1.0, 0.75, 1.0], [0.55, 0.92, 0.66, 0.5], [-0.15, 0.72, 0.4, 0.0]]:
		var ring := []
		for e in [[-3.0, 0.0, 0.9], [-1.9, 0.9, 0.15], [0.4, 1.0, 0.0], [2.2, 0.85, 0.2], [3.1, 0.0, 0.95], [2.2, -0.85, 0.2], [0.4, -1.0, 0.0], [-1.9, -0.9, 0.15]]: ring.append(Vector3(e[0] * q[1], q[0] + e[2] * q[3], e[1] * q[2] * 1.15))
		rows.append(ring); mids.append(Vector3(0, q[0], 0))
	K.loft(rows, mids, 3, 0.5, 1.0, true, 8)
	K.beam(Vector3(0.1, 0.9, 0), Vector3(0.1, 6.2, 0), 0.13, 0.08, 8, 5); K.beam(Vector3(-1.9, 5.3, 0.25), Vector3(2.0, 5.3, 0.25), 0.08, 0.08, 8, 4)
	var prev := [Vector3(-1.8, 5.25, 0.3), Vector3(1.9, 5.25, 0.3)]
	for k in 4:      # a full square sail
		var t := (k + 1) / 4.0; var now := [Vector3(-1.8 - 0.1 * t, 5.25 - 3.3 * t, 0.3 + 1.0 * sin(t * 2.6)), Vector3(1.9 + 0.1 * t, 5.25 - 3.3 * t, 0.3 + 1.0 * sin(t * 2.6))]
		for s in [-1.0, 1.0]: K.quad([prev[0], prev[1], now[1], now[0]].map(func(p): return p + Vector3(0, 0, 0.03 * s)), Vector3(0, 0.25, s), pal if k % 2 == 0 else 4, [Vector3(-1, 0.3, 0), Vector3(1, 0.3, 0), Vector3(1, -0.3, 0), Vector3(-1, -0.3, 0)], 0.0, 0.9)
		prev = now
	Draw.flap(K, Vector3(0.1, 6.2, 0), Vector3(0.1, 5.7, 0), Vector3(1.5, 0.2, 0.1), pal, 0.9)
	K.tube([Vector3(-2.9, 1.9, 0), Vector3(-3.4, 2.7, 0), Vector3(-3.1, 3.3, 0)], [0.2, 0.15, 0.03], 3, 5, 0.0, 0.9); K.tube([Vector3(3.0, 2.0, 0), Vector3(3.5, 2.9, 0)], [0.18, 0.04], 3, 5, 0.0, 0.9)
