# A building's shape in 3D, for building_models.gd: the stone base cut to its tiles, bars along its outline (gold trim, the
# glow), where an old model made for a plain box goes on it, and the small yard pieces on the tiles a Classic model leaves
# empty. Model space as in building_models.gd: one tile = one unit, the origin the middle of the unturned box, front +z.
extends RefCounted

const Kit := preload("res://godot/battle/battle_kit.gd")
const Y0 := 0.165
# the boxes (width, depth) the older models were made for, before buildings had shapes
const OLD_BOX := {"h_fire": [1, 2], "h_frost": [2, 2], "h_storm": [1, 1], "h_earth": [1, 2], "h_shadow": [1, 1], "h_light": [1, 2],
	"d_fire": [2, 1], "d_frost": [2, 1], "d_storm": [1, 1], "d_earth": [2, 2], "d_shadow": [1, 2], "d_light": [2, 2],
	"e_fire": [1, 2], "e_frost": [2, 1], "e_storm": [1, 2], "e_earth": [2, 1], "e_shadow": [1, 1], "e_light": [2, 2],
	"o_fire": [2, 2], "o_frost": [1, 1], "o_storm": [2, 1], "o_earth": [1, 2], "o_shadow": [1, 2], "o_light": [2, 1],
	"u_fire": [1, 2], "u_frost": [1, 1], "u_storm": [2, 1], "u_earth": [2, 2], "u_shadow": [2, 2], "u_light": [1, 2],
	"de_fire": [1, 1], "de_frost": [1, 2], "de_storm": [2, 2], "de_earth": [1, 1], "de_shadow": [1, 1], "de_light": [2, 1],
	"b_fire": [2, 1], "b_frost": [2, 2], "b_storm": [2, 1], "b_earth": [2, 2], "b_shadow": [2, 1], "b_light": [1, 2],
	"a_fire": [2, 2], "a_frost": [2, 1], "a_storm": [2, 1], "a_earth": [2, 1], "a_shadow": [2, 1], "a_light": [1, 1]}
const STRETCH := 1.7          # an old model may be this much longer one way than the other after fitting
const TURN_WORTH := 0.8       # an old model turned a quarter (its front to the right) must be this much bigger to be worth it

static var _shapes := {}      # "id" -> shape_of()
static var _fits := {}

# {key: the rows joined with "/", w, h, cells: [Vector2i], has: {cell: true}, front: the front row's leftmost tile, back_l
# and back_r: the back row's leftmost and rightmost}
static func shape_of(def: Dictionary) -> Dictionary:
	var key := "/".join(PackedStringArray(def.shape))
	if _shapes.has(key): return _shapes[key]
	var s := {"key": key, "w": int(def.w), "h": int(def.h), "cells": [], "has": {}}
	for y in def.shape.size():
		for x in str(def.shape[y]).length():
			if def.shape[y][x] == "#": s.cells.append(Vector2i(x, y)); s.has[Vector2i(x, y)] = true
	s.back_l = s.cells[0]
	for c in s.cells:
		if c.y == 0: s.back_r = c
	for c in s.cells:
		if c.y == s.h - 1: s.front = c; break
	_shapes[key] = s
	return s

# the middle of a tile
static func at(s: Dictionary, c: Vector2i, y := 0.0) -> Vector3:
	return Vector3(c.x - (s.w - 1) / 2.0, y, c.y - (s.h - 1) / 2.0)

# every open side of every tile: [tile, outward direction, where it starts and ends along the side (from the tile's middle),
# set in by `inset`]. Sides run on where the building goes on, stop short at outer corners and reach on at inner ones, so
# they join up into the shape's outline.
static func sides(s: Dictionary, inset: float) -> Array:
	var out := []
	for c in s.cells:
		for o in [Vector2i(0, 1), Vector2i(1, 0), Vector2i(0, -1), Vector2i(-1, 0)]:
			if s.has.has(c + o): continue
			var along := Vector2i(o.y, -o.x)
			var ends := []
			for k in [-1, 1]:
				var n: Vector2i = c + along * k
				ends.append(0.5 - inset if not s.has.has(n) else (0.5 + inset if s.has.has(n + o) else 0.5))
			out.append([c, o, -float(ends[0]), float(ends[1])])
	return out

# a slab in the building's shape from y0 up to y1, set in from its open edges
static func slab(s: Dictionary, inset: float, y0: float, y1: float) -> Mesh:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	# corners in order round the quad; m: its tile's middle. Each tile shows the same three courses of the painted stone
	# (it is shaded from top to bottom, so it can't run on over the whole shape)
	var quad := func(p: Array, n: Vector3, m: Vector3) -> void:
		var flip: bool = (p[1] - p[0]).cross(p[2] - p[0]).dot(n) >= 0   # Godot's front faces wind clockwise
		for i in ([0, 2, 1, 0, 3, 2] if flip else [0, 1, 2, 0, 2, 3]):
			var v: Vector3 = p[i]
			st.set_normal(n)
			var q := v - m
			st.set_uv(Vector2(0.5, 0.42) + (Vector2(q.x, q.z) if n.y > 0.5 else Vector2(q.x + q.z, -q.y)) * 0.5)
			st.add_vertex(v)
	var i := 0.5 - inset
	for c in s.cells:
		var m := at(s, c, y1)
		var rect := func(x0: float, x1: float, z0: float, z1: float) -> void:
			quad.call([m + Vector3(x0, 0, z0), m + Vector3(x1, 0, z0), m + Vector3(x1, 0, z1), m + Vector3(x0, 0, z1)], Vector3.UP, m)
		rect.call(-i, i, -i, i)
		if inset <= 0: continue
		var L: bool = s.has.has(c + Vector2i(-1, 0)); var R: bool = s.has.has(c + Vector2i(1, 0))
		var B: bool = s.has.has(c + Vector2i(0, -1)); var F: bool = s.has.has(c + Vector2i(0, 1))
		if L: rect.call(-0.5, -i, -i, i)
		if R: rect.call(i, 0.5, -i, i)
		if B: rect.call(-i, i, -0.5, -i)
		if F: rect.call(-i, i, i, 0.5)
		if L and B and s.has.has(c + Vector2i(-1, -1)): rect.call(-0.5, -i, -0.5, -i)
		if R and B and s.has.has(c + Vector2i(1, -1)): rect.call(i, 0.5, -0.5, -i)
		if L and F and s.has.has(c + Vector2i(-1, 1)): rect.call(-0.5, -i, i, 0.5)
		if R and F and s.has.has(c + Vector2i(1, 1)): rect.call(i, 0.5, i, 0.5)
	for e in sides(s, inset):
		var o := Vector3(e[1].x, 0, e[1].y); var al := Vector3(e[1].y, 0, -e[1].x)
		var a := at(s, e[0]) + o * i + al * float(e[2]); var b := at(s, e[0]) + o * i + al * float(e[3])
		quad.call([a + Vector3.UP * y0, b + Vector3.UP * y0, b + Vector3.UP * y1, a + Vector3.UP * y1], o, at(s, e[0]))
	return st.commit()

# a bar along the whole outline, its middle `inset` in from the edge: [[Mesh, Transform3D]]
static func bars(s: Dictionary, inset: float, y: float, thick: float, high: float) -> Array:
	var out := []
	for e in sides(s, inset):
		var o := Vector3(e[1].x, 0, e[1].y); var al := Vector3(e[1].y, 0, -e[1].x)
		var ln: float = e[3] - e[2] + thick
		var mid: Vector3 = at(s, e[0], y) + o * (0.5 - inset) + al * ((e[3] + e[2]) / 2.0)
		out.append([Kit.box(ln if e[1].x == 0 else thick, high, thick if e[1].x == 0 else ln), Transform3D(Basis(), mid)])
	return out

# where a camera looking down by el and round by az (radians) goes to have a building fill the picture, by the real size of
# its shape: [target, distance]. tops: the model's height on each tile (building_models.gd meta "tops")
static func frame(def: Dictionary, tops: Dictionary, az: float, el: float, fov_deg: float, aspect: float) -> Array:
	var s := shape_of(def)
	var back := Vector3(sin(az) * cos(el), sin(el), cos(az) * cos(el))
	var right := Vector3(cos(az), 0, -sin(az)); var up := back.cross(right)
	var lo := Vector3.ONE * INF; var hi := -lo
	for c in s.cells:
		for q in [Vector2(-0.45, -0.45), Vector2(0.45, -0.45), Vector2(-0.45, 0.45), Vector2(0.45, 0.45)]:
			for y in [0.0, float(tops.get(c, 1.0))]:
				var v := at(s, c, y) + Vector3(q.x, 0, q.y) * (1.0 if y == 0.0 else 0.6)
				var k := Vector3(v.dot(right), v.dot(up), v.dot(back))
				lo = lo.min(k); hi = hi.max(k)
	var half := (hi - lo) / 2; var mid := (hi + lo) / 2
	return [right * mid.x + up * mid.y + back * mid.z, maxf(half.y, half.x / aspect) / tan(deg_to_rad(fov_deg / 2)) + half.z * 0.6]

# ---------- an old model on the shape ----------
# {xf: from the old model's space (its origin on the plinth's top) to this one, sy: how much its height shrinks, empty: the
# tiles it leaves free}. It goes on the run or block of tiles where it is biggest, the smallest such one, nearest the middle.
static func fit(id: String, def: Dictionary) -> Dictionary:
	var s := shape_of(def)
	var key: String = id + s.key      # (a lent model stands on more than one building's tiles)
	if _fits.has(key): return _fits[key]
	var box: Array = OLD_BOX.get(id, [1, 1])
	var best := {}; var bk := [-1.0, 0, 0.0]
	for bh in range(1, s.h + 1):
		for bw in range(1, s.w + 1):
			for y in s.h - bh + 1:
				for x in s.w - bw + 1:
					var full: bool = true
					for yy in bh:
						for xx in bw:
							if not s.has.has(Vector2i(x + xx, y + yy)): full = false
					if not full: continue
					var mid := Vector2(x + (bw - 1) / 2.0 - (s.w - 1) / 2.0, y + (bh - 1) / 2.0 - (s.h - 1) / 2.0)
					for turned in [false, true]:
						if turned and box[0] == box[1]: continue
						var sx := minf(1.0, float(bh if turned else bw) / box[0]); var sz := minf(1.0, float(bw if turned else bh) / box[1])
						sx = minf(sx, sz * STRETCH); sz = minf(sz, sx * STRETCH)
						var k := [snappedf(sx * sz * box[0] * box[1] * (TURN_WORTH if turned else 1.0), 0.001), -bw * bh, -snappedf(mid.length(), 0.001)]
						if k[0] > bk[0] or (k[0] == bk[0] and (k[1] > bk[1] or (k[1] == bk[1] and k[2] > bk[2]))):
							bk = k
							best = {"at": mid, "sx": sx, "sz": sz, "turned": turned, "rect": Rect2i(x, y, bw, bh)}
	var sy := sqrt(best.sx * best.sz)
	var b := Basis.from_scale(Vector3(best.sx, sy, best.sz))
	if best.turned: b = Basis(Vector3.UP, PI / 2) * b
	var out := {"xf": Transform3D(b, Vector3(best.at.x, Y0, best.at.y)), "sy": sy, "empty": s.cells.filter(func(c): return not (best.rect as Rect2i).has_point(c))}
	_fits[key] = out
	return out

# ---------- the yard ----------
static func _p(hex: String, k: String) -> Array: return ["p", hex, k]

# a small piece in the faction's style on each empty tile of a Classic building, two kinds by turns: adds [Mesh, Transform3D, paint]
static func yard(out: Array, s: Dictionary, cells: Array, faction: String, el_glow: String, rock: Mesh) -> void:
	for i in cells.size():
		var c: Vector2i = cells[i]
		var o := at(s, c, Y0)
		var odd := i % 2 == 1
		var flip := -1.0 if (c.x + c.y) % 2 else 1.0   # neighbours don't look the same
		var add := func(mesh: Mesh, paint: Array, pos: Vector3, rot := Vector3.ZERO, scl := Vector3.ONE) -> void:
			out.append([mesh, Transform3D(Basis(), o) * Kit.xf(Vector3(pos.x * flip, pos.y, pos.z), Vector3(rot.x, rot.y * flip, rot.z * flip), scl), paint])
		match faction:
			"Dwarves":
				add.call(rock, _p("#9b968d", "stone"), Vector3(-0.2, 0.1, -0.18), Vector3(0, 0.6, 0), Vector3(0.5, 0.45, 0.45))
				if odd: # an anvil on its block
					add.call(Kit.cyl(0.11, 0.13, 0.16, 8), _p("#6a4428", "wood"), Vector3(0.12, 0.08, 0.12))
					add.call(Kit.box(0.1, 0.08, 0.09), _p("#55545c", "metal"), Vector3(0.12, 0.2, 0.12))
					add.call(Kit.box(0.26, 0.07, 0.13), _p("#b9c1c9", "metal"), Vector3(0.12, 0.27, 0.12))
					add.call(Kit.cone(0.05, 0.13, 6), _p("#b9c1c9", "metal"), Vector3(0.3, 0.27, 0.12), Vector3(0, 0, -PI / 2))
				else: # barrels
					for q in [Vector3(0.05, 0, 0.16), Vector3(0.25, 0, -0.04)]:
						add.call(Kit.cyl(0.095, 0.095, 0.24, 10), _p("#a5713f", "wood"), q + Vector3(0, 0.12, 0))
						for y in [0.06, 0.18]: add.call(Kit.cyl(0.101, 0.101, 0.025, 10), _p("#55545c", "metal"), q + Vector3(0, y, 0))
			"Elves":
				var h := 0.34 if odd else 0.26
				add.call(Kit.cyl(0.03, 0.05, h, 6), _p("#6e4a2e", "bark"), Vector3(-0.08, h / 2, -0.08))
				add.call(Kit.ball(0.21, 9, 6), _p("#4f9a45", "leaf"), Vector3(-0.08, h + 0.12, -0.08), Vector3.ZERO, Vector3(1, 0.85, 1))
				add.call(Kit.ball(0.14, 8, 5), _p("#72b14c", "leaf"), Vector3(0.04, h + 0.24, -0.02))
				add.call(rock, _p("#c9c0a8", "stone"), Vector3(0.22, 0.05, 0.2), Vector3(0, 0.4, 0), Vector3(0.28, 0.24, 0.24))
				add.call(rock, _p("#c9c0a8", "stone"), Vector3(-0.2, 0.03, 0.24), Vector3(0, 1.7, 0), Vector3(0.18, 0.16, 0.2))
			"Orcs":
				if odd: # a hide tent
					add.call(Kit.cone(0.3, 0.42, 5), _p("#a5713f", "thatch"), Vector3(0, 0.21, -0.04), Vector3(0, 0.63, 0))
					add.call(Kit.cone(0.09, 0.24, 3), _p("#2a1d14", "cloth"), Vector3(0, 0.12, 0.19), Vector3(-0.35, PI / 6, 0))
					for sx in [-1, 1]: add.call(Kit.cyl(0.012, 0.012, 0.16, 4), _p("#6a4428", "wood"), Vector3(sx * 0.025, 0.46, -0.04), Vector3(0, 0, sx * 0.4))
				else: # spiked stakes
					for k in 4: add.call(Kit.cone(0.045, 0.4 + 0.06 * (k % 2), 6), _p("#6e4a2e", "bark"), Vector3(-0.24 + k * 0.16, 0.18, 0.16 - 0.05 * k), Vector3(0.35, 0, 0.06 * (k - 1.5)))
					add.call(Kit.box(0.62, 0.035, 0.035), _p("#5a3a22", "wood"), Vector3(0, 0.13, 0.06), Vector3(0, 0.3, 0))
					add.call(Kit.ball(0.07, 8, 5), _p("#e6dcc4", "cloth"), Vector3(0.12, 0.07, -0.2))
			"Undead":
				for q in ([[-0.18, -0.12, 0.3], [0.16, 0.02, 0.22]] if odd else [[0.02, -0.12, 0.34]]): # gravestones
					add.call(Kit.box(0.2, q[2], 0.06), _p("#77727e", "stone"), Vector3(q[0], q[2] / 2, q[1]), Vector3(-0.08, 0.15, 0.05))
					add.call(Kit.cyl(0.1, 0.1, 0.06, 12), _p("#77727e", "stone"), Vector3(q[0], q[2], q[1] - 0.012), Vector3(PI / 2 - 0.08, 0, 0))
				add.call(Kit.ball(0.065, 8, 5), _p("#efe6d2", "cloth"), Vector3(-0.2, 0.06, 0.2)) # a skull and bones
				for a in [0.5, -0.6]: add.call(Kit.cyl(0.018, 0.018, 0.26, 5), _p("#efe6d2", "cloth"), Vector3(0.12, 0.025, 0.24), Vector3(PI / 2, a, 0))
			"Beastkin":
				if odd: # a drying rack with a hide
					for x in [-0.28, 0.28]: add.call(Kit.cyl(0.02, 0.025, 0.5, 5), _p("#6a4f30", "wood"), Vector3(x, 0.25, -0.08), Vector3(0, 0, x * 0.3))
					add.call(Kit.cyl(0.02, 0.02, 0.66, 5), _p("#6a4f30", "wood"), Vector3(0, 0.48, -0.08), Vector3(0, 0, PI / 2))
					add.call(Kit.box(0.36, 0.32, 0.02), _p("#a98a5c", "cloth"), Vector3(0, 0.31, -0.08))
				else: # long grass round a stone
					add.call(rock, _p("#a39678", "stone"), Vector3(-0.06, 0.06, 0), Vector3(0, 0.4, 0), Vector3.ONE * 0.17)
					for j in 9:
						var gx := sin(j * 2.4) * 0.3; var gz := cos(j * 1.7) * 0.26
						add.call(Kit.cone(0.02, 0.22 + 0.03 * (j % 4), 4), _p("#d8b85a" if j % 2 else "#8A9430", "cloth"), Vector3(gx, 0.12, gz), Vector3(gz, 0, -gx))
			"Automata":
				if odd: # crates of scrap and a lamp
					add.call(Kit.box(0.28, 0.24, 0.28), _p("#8b979c", "metal"), Vector3(-0.12, 0.12, -0.08), Vector3(0, 0.2, 0))
					add.call(Kit.box(0.2, 0.16, 0.2), _p("#4a5458", "metal"), Vector3(0.18, 0.08, 0.12), Vector3(0, -0.4, 0))
					add.call(Kit.cyl(0.02, 0.02, 0.46, 5), _p("#4a5458", "metal"), Vector3(0.2, 0.23, -0.2))
					add.call(Kit.box(0.07, 0.09, 0.07), ["g", "#8fe0e4"], Vector3(0.2, 0.48, -0.2))
				else: # a gear on its axle
					add.call(Kit.cyl(0.2, 0.2, 0.06, 12), _p("#c99a48", "metal"), Vector3(0, 0.22, -0.04), Vector3(PI / 2 - 0.2, 0, 0))
					for j in 8:
						var a := j / 8.0 * TAU
						add.call(Kit.box(0.07, 0.07, 0.055), _p("#c99a48", "metal"), Vector3(sin(a) * 0.22, 0.22 + cos(a) * 0.22, -0.04 - cos(a) * 0.04), Vector3(-0.2, 0, -a))
					add.call(Kit.cyl(0.05, 0.05, 0.1, 8), _p("#1c2224", "metal"), Vector3(0, 0.22, -0.03), Vector3(PI / 2 - 0.2, 0, 0))
			"Dragonkin":
				if odd: # a clutch of eggs in a ring of stones
					for j in 7: add.call(rock, _p("#8a7355", "stone"), Vector3(sin(j * 0.9) * 0.27, 0.05, cos(j * 0.9) * 0.27), Vector3(0, j, 0), Vector3.ONE * 0.12)
					for q in [Vector3(-0.08, 0.13, 0.03), Vector3(0.09, 0.12, 0.06), Vector3(0.01, 0.14, -0.1)]: add.call(Kit.ball(0.1, 9, 6), _p("#d8a83a" if q.x < 0.05 else "#b5532e", "cloth"), q, Vector3(q.x, 0, -q.x * 2), Vector3(1, 1.3, 1))
				else: # a heap of gold
					add.call(Kit.cone(0.3, 0.24, 9), _p("#e3b24f", "metal"), Vector3(-0.02, 0.11, -0.04))
					for j in 6: add.call(Kit.cyl(0.05, 0.05, 0.02, 9), _p("#f0cf85", "metal"), Vector3(sin(j * 2.2) * 0.29, 0.02, cos(j * 2.2) * 0.27), Vector3(0.3 * sin(j), 0, 0.2))
					add.call(Kit.cyl(0.07, 0.04, 0.16, 8), _p("#c99a48", "metal"), Vector3(0.12, 0.2, 0.08), Vector3(0.4, 0, -0.5))
			"Tidefolk":
				if odd: # a tide pool with a shell at its edge
					add.call(Kit.cyl(0.27, 0.3, 0.06, 12), _p("#6d8c97", "stone"), Vector3(0, 0.03, 0))
					add.call(Kit.cyl(0.22, 0.22, 0.02, 12), ["g", "#4fc6e0"], Vector3(0, 0.055, 0))
					add.call(Kit.cone(0.1, 0.24, 7), _p("#f0dcc4", "cloth"), Vector3(0.2, 0.12, 0.16), Vector3(0.5, 0, -0.9))
				else: # branching coral
					for q in [[-0.1, 0.0, 0.42, 0.25, "#e2745c"], [0.08, -0.06, 0.5, -0.15, "#e2745c"], [0.18, 0.12, 0.3, -0.5, "#d9a05a"], [-0.2, 0.14, 0.26, 0.55, "#d9a05a"]]:
						add.call(Kit.cyl(0.025, 0.05, q[2], 6), _p(q[4], "cloth"), Vector3(q[0], q[2] / 2, q[1]), Vector3(0, 0, q[3]))
						add.call(Kit.ball(0.05, 7, 5), _p(q[4], "cloth"), Vector3(q[0] - sin(q[3]) * q[2] / 2, q[2] * 0.96, q[1]))
			"Demons":
				if odd: # an ember pit
					add.call(Kit.cyl(0.22, 0.27, 0.09, 10), _p("#3a2a2e", "stone"), Vector3(0, 0.045, 0))
					add.call(Kit.cyl(0.17, 0.17, 0.02, 10), ["g", "#ff6a2a"], Vector3(0, 0.09, 0))
					for q in [Vector3(-0.05, 0.12, 0.03), Vector3(0.06, 0.12, -0.04)]: add.call(rock, _p("#2e161b", "stone"), q, Vector3(0, q.x * 20, 0), Vector3.ONE * 0.13)
				else: # horns out of the ground
					for q in [[-0.16, 0.05, 0.46, 0.35], [0.14, -0.08, 0.36, -0.3], [0.05, 0.22, 0.22, -0.5]]:
						add.call(Kit.cone(0.07, q[2], 6), _p("#e6dcc4", "cloth"), Vector3(q[0], q[2] / 2 - 0.02, q[1]), Vector3(0, 0, q[3]))
						add.call(Kit.cyl(0.075, 0.09, 0.05, 6), _p("#2e161b", "stone"), Vector3(q[0] * 1.2, 0.025, q[1]))
			_: # Humans: a fence along the back and crates, or a hay stack
				for sx in [-1, 0, 1]: add.call(Kit.box(0.045, 0.26, 0.045), _p("#6a4428", "wood"), Vector3(sx * 0.32, 0.13, -0.3))
				for y in [0.11, 0.2]: add.call(Kit.box(0.7, 0.035, 0.025), _p("#a5713f", "wood"), Vector3(0, y, -0.3))
				if odd:
					add.call(Kit.cyl(0.16, 0.16, 0.26, 12), _p("#d8b85a", "thatch"), Vector3(0.05, 0.16, 0.08), Vector3(PI / 2, 0.5, 0))
				else:
					add.call(Kit.box(0.23, 0.2, 0.23), _p("#a5713f", "wood"), Vector3(-0.12, 0.1, 0.06), Vector3(0, 0.2, 0))
					add.call(Kit.box(0.18, 0.16, 0.18), _p("#a5713f", "wood"), Vector3(0.14, 0.08, 0.16), Vector3(0, -0.3, 0))
					add.call(Kit.box(0.15, 0.13, 0.15), _p("#7c5233", "wood"), Vector3(-0.1, 0.265, 0.06), Vector3(0, 0.6, 0))
