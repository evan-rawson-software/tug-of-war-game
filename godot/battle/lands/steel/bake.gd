# Bakes every piece that stands or lies beside the road into pieces.res, a MeshLibrary that field.gd deals out from the seed. Run from the project's folder:
#   godot --headless --path . -s godot/battle/lands/steel/bake.gd
# A name can have parts: "x" (props.gdshader), "x+cloth" (cloth.gdshader), "x+cards" (cards.gdshader), "x+shade" (only its shadow is drawn).
extends SceneTree

const Forge := preload("res://godot/battle/lands/steel/forge.gd")
const Kit := preload("res://godot/battle/battle_kit.gd")
const OUT := "res://godot/battle/lands/steel/pieces.res"
var _r: Callable
var _n2 := FastNoiseLite.new()
var _lib := MeshLibrary.new()
var _all := 0

func _initialize() -> void:
	_n2.frequency = 0.14; _n2.fractal_octaves = 3; _n2.seed = 9
	for i in 4: one("kerb%d" % i, m_kerb, 0.35)
	for i in 3: one("rock%d" % i, func(f): m_rock(f, 2))
	for i in 3: one("stone%d" % i, func(f): m_rock(f, 1))
	for i in 2: one("peb%d" % i, func(f): m_rock(f, 1), 0.3)
	for i in 4: one("wall%d" % i, func(f): m_wall(f, 4, [2.0, 1.5, 2.3, 0.8][i]))
	for i in 3: one("stake%d" % i, m_stake, 1.0, -0.99)
	for i in 3: one("cheval%d" % i, m_cheval)
	for i in 2: one("spear%d" % i, m_spear, 0.5, -0.99)
	one("sword", m_sword, 0.3, -0.99)
	one("shield", func(f): m_shield(f, false), 0.1); one("shield_team", func(f): m_shield(f, true), 0.1)
	one("wheel", func(f): m_wheel(f, 0.7, 0.15), 0.2, -0.99)
	one("barrel", m_barrel, 0.7, -2.0); one("cart", m_cart); one("engine", m_engine); one("tower", m_tower); one("brazier", m_brazier)
	seeded("house", 7)
	var f = F(); var g = F(); m_house(f, g); f.shade(0.0, 0.8); g.shade(0.0, 0.3); f.add(g); keep("house", f.strip())
	for i in 2:
		seeded("tent", i); f = F(); g = F(); m_tent(f, g); f.shade(); g.shade(0.0, 1.0); f.add(g); keep("tent%d" % i, f.strip(-0.99))
	for i in 2:
		seeded("flag", i); f = F(); g = F(); m_banner(f, g, 0.62, 4.4, 1.35, 2.3); keep("banner%d" % i, f.shade().strip()); keep("banner%d+cloth" % i, g)
	for i in 2:
		seeded("standard", i); f = F(); g = F(); m_banner(f, g, 0.44, 3.3, 1.1, 1.7); keep("standard%d" % i, f.shade().strip()); keep("standard%d+cloth" % i, g)
	for i in 4:
		var h: float = [6.5, 7.6, 8.8, 5.6][i]
		seeded("pine", i); f = F(); g = F(); m_pine(f, g, h, [0.05, 0.08, 0.05, 0.25][i]); g.shade(0.0, h * 0.8); keep("pine%d" % i, f.shade(0.0, 2.0)); keep("pine%d+cards" % i, g)
		f = F(); f.tube([Vector3(0, h * 0.10, 0), Vector3(0, h * 0.97, 0)], [h * 0.23, 0.05], 7, f.BARK, DEAD, false); keep("pine%d+shade" % i, f)
	for i in 4:
		seeded("tree", i); f = F(); g = F(); m_tree(f, g, [7.0, 6.0, 8.0, 5.0][i]); g.shade(0.0, 2.0); keep("tree%d" % i, f.shade(0.0, 1.0)); keep("tree%d+cards" % i, g)
	print("saved ", error_string(ResourceSaver.save(_lib, OUT, ResourceSaver.FLAG_COMPRESS)), ", %d triangles in %d pieces" % [_all, _lib.get_item_list().size()])
	quit()

func seeded(name: String, i := 0) -> void: _r = Kit.rng(absi(hash(name)) % 900000 + 17 + i * 101)
func one(name: String, mk: Callable, high := 0.7, low := -0.6) -> void:
	seeded(name); var f = F(); mk.call(f); keep(name, f.shade(0.0, high).strip(low))
func keep(name: String, f) -> void:
	var id := _lib.get_item_list().size(); _lib.create_item(id); _lib.set_item_name(id, name); _lib.set_item_mesh(id, f.mesh())
	_all += f.ind.size() / 3; print("%-16s %5d" % [name, f.ind.size() / 3])

func rr(a: float, b: float) -> float: return lerpf(a, b, _r.call())
func pick(a: Array): return a[int(_r.call() * a.size()) % a.size()]
func F(): return Forge.new(_r)
static func ss(a: float, b: float, x: float) -> float: return smoothstep(a, b, x)
static func grey(x: float) -> Color: return Color(x, x, x)

const TIMBER := Color(0.066, 0.051, 0.040)
const TIMBER2 := Color(0.086, 0.076, 0.066)
const GREY := Color(0.175, 0.178, 0.175)
const STONE := Color(0.150, 0.150, 0.143)
const STONE2 := Color(0.098, 0.104, 0.108)
const IRON := Color(0.26, 0.27, 0.29)
const DEAD := Color(0.062, 0.052, 0.046)
func tone(c: Color, k := 0.16) -> Color: var f := 1.0 + rr(-k, k); return Color(c.r * f, c.g * f * rr(0.97, 1.03), c.b * f * rr(0.94, 1.04))

# ---------- the pieces ----------
func m_rock(f, det: int) -> void: f.rock(Vector3(rr(0.8, 1.2), rr(0.55, 0.85), rr(0.75, 1.1)), det, tone(STONE if _r.call() < 0.6 else STONE2, 0.1), 11)
func m_kerb(f) -> void: f.block(rr(0.86, 1.12), 0.46, rr(0.46, 0.60), 0.10, f.ROCK, tone(GREY, 0.16), 0.065)

func m_wall(f, n: int, high: float) -> void:         # dry stone, three courses at its best
	var L := n * 0.72
	for row in 4:
		var y := 0.02 + row * 0.33; var x := -L / 2 + rr(-0.2, 0.2)
		while x < L / 2:
			var w := rr(0.5, 0.95)
			var top := high * (0.75 + 0.45 * sin((x / L + 0.5) * PI * 2.3 + high * 5.0))
			if row < 1 or float(row) < top + rr(-0.5, 0.4):
				f.push(Vector3(x + w / 2, y + 0.15, rr(-0.05, 0.05)), Vector3(rr(-0.06, 0.06), rr(-0.10, 0.10), rr(-0.05, 0.05)))
				f.block(w * 0.97, 0.32, rr(0.52, 0.66) - row * 0.05, 0.06, f.ROCK, tone(STONE if _r.call() < 0.7 else STONE2, 0.2), 0.035); f.pop()
			x += w
	for i in int(n * 0.9):
		f.push(Vector3(rr(-L / 2, L / 2), 0.08, pick([-1, 1]) * rr(0.5, 1.2)), Vector3(rr(-0.5, 0.5), rr(0, 6), rr(-0.4, 0.4)))
		f.block(rr(0.35, 0.7), 0.28, rr(0.3, 0.5), 0.06, f.ROCK, tone(STONE, 0.2), 0.04); f.pop()

func m_stake(f) -> void:                              # one palisade log, cut to a point
	var h := rr(2.3, 3.0); var ra := rr(0.13, 0.18); var b := rr(-0.08, 0.08)
	f.tube([Vector3(0, -0.5, 0), Vector3(b * 1.5, h, 0.02), Vector3(b * 1.6, h + 0.5, 0.03)], [ra, ra * 0.9, 0.012], 6, f.BARK, tone(TIMBER2, 0.2), false, Color(0, 0, 0, 0), 0.08)

func m_cheval(f) -> void:                             # sharpened stakes through a beam
	var L := rr(2.6, 3.4); f.rod(Vector3(-L / 2, 0.62, 0), Vector3(L / 2, 0.66, 0), 0.13, 0.12, 7, f.WOOD, TIMBER, 0.06)
	var n := 6
	for i in n:
		var x := (i + 0.5) / n * L - L / 2; var sd := 1.0 if i % 2 else -1.0; var u := Vector3(rr(-0.1, 0.1), 0.72, sd * 0.72)
		if _r.call() < 0.12: continue
		var a := Vector3(x, 0.63, 0)
		f.tube([a - u * 1.05, a + u * 1.35, a + u * 1.8], [0.085, 0.07, 0.008], 5, f.WOOD, tone(TIMBER2, 0.2))

func m_wheel(f, R: float, broken := 0.0) -> void:     # lies flat in xz... stands when turned
	var n := 14; var gone := int(n * broken)
	for i in n - gone:
		var a := i / float(n) * TAU; var b := (i + 1) / float(n) * TAU
		f.beam(Vector3(cos(a), 0, sin(a)) * R, Vector3(cos(b), 0, sin(b)) * R, 0.13 * R, 0.14 * R, f.WOOD, tone(TIMBER, 0.08), Vector3.UP, 0.0)
		f.beam(Vector3(cos(a), 0, sin(a)) * R * 1.085, Vector3(cos(b), 0, sin(b)) * R * 1.085, 0.03 * R, 0.13 * R, f.METAL, IRON * 0.7, Vector3.UP, 0.0)
	f.rod(Vector3(0, -0.2, 0) * R, Vector3(0, 0.2, 0) * R, 0.16 * R, 0.14 * R, 9, f.WOOD, TIMBER)
	f.rod(Vector3(0, 0.12, 0) * R, Vector3(0, 0.18, 0) * R, 0.17 * R, 0.17 * R, 9, f.METAL, IRON * 0.8)
	for i in 8:
		if i / 8.0 > 1.0 - broken and _r.call() < 0.7: continue
		var a := (i + 0.5) / 8.0 * TAU; f.beam(Vector3.ZERO, Vector3(cos(a), 0, sin(a)) * R, 0.085 * R, 0.07 * R, f.WOOD, tone(TIMBER2, 0.15), Vector3.UP, 0.01)

func m_cart(f) -> void:                               # a wagon down on one axle, its load spilled
	f.push(Vector3(0, 0.75, 0), Vector3(0.0, 0, -0.20))
	for i in 5: f.beam(Vector3(-1.6, 0, -0.7 + i * 0.35), Vector3(1.6 - rr(0, 0.3), 0, -0.7 + i * 0.35), 0.32, 0.06, f.WOOD, tone(TIMBER2, 0.2))
	for s in [-1, 1]:
		for y in [0.22, 0.52]:
			if s > 0 and y > 0.4: continue
			f.beam(Vector3(-1.6, y, s * 0.92), Vector3(1.6 - rr(0, 0.9), y, s * 0.92), 0.06, 0.24, f.WOOD, tone(TIMBER, 0.2))
		for x in [-1.5, 0.0, 1.4]: f.beam(Vector3(x, -0.1, s * 0.86), Vector3(x, 0.72, s * 0.92), 0.10, 0.10, f.WOOD, TIMBER)
	f.beam(Vector3(-1.62, 0.3, -0.9), Vector3(-1.62, 0.3, 0.9), 0.06, 0.5, f.WOOD, TIMBER)
	f.beam(Vector3(-0.8, -0.18, -1.1), Vector3(-0.8, -0.18, 1.1), 0.14, 0.14, f.WOOD, TIMBER); f.beam(Vector3(1.5, -0.1, 0), Vector3(3.4, -0.25, 0.3), 0.12, 0.12, f.WOOD, TIMBER)
	for s in [-1, 1]: f.push(Vector3(-0.8, -0.15, s * 1.12), Vector3(PI / 2, 0.3, 0)); m_wheel(f, 0.72); f.pop()
	f.pop()
	f.push(Vector3(1.8, 0.12, 1.5), Vector3(0.12, 0, 0.1)); m_wheel(f, 0.72, 0.2); f.pop()

func m_barrel(f) -> void:
	var c := tone(TIMBER2, 0.15)
	f.tube([Vector3(0, 0, 0), Vector3(0, 0.22, 0), Vector3(0, 0.45, 0), Vector3(0, 0.68, 0), Vector3(0, 0.9, 0)], [0.27, 0.325, 0.345, 0.325, 0.27], 12, f.WOOD, c, true, TIMBER * 0.7)
	for y in [0.12, 0.30, 0.60, 0.78]: f.tube([Vector3(0, y - 0.03, 0), Vector3(0, y + 0.03, 0)], [0.335 if absf(y - 0.45) < 0.2 else 0.305, 0.335 if absf(y - 0.45) < 0.2 else 0.305], 12, f.METAL, IRON * 0.6)

func m_spear(f) -> void:
	var h := rr(2.2, 2.9); f.rod(Vector3(0, -0.3, 0), Vector3(0, h, 0), 0.035, 0.03, 5, f.WOOD, TIMBER2 * 1.2)
	f.tube([Vector3(0, h, 0), Vector3(0, h + 0.14, 0), Vector3(0, h + 0.5, 0)], [0.03, 0.07, 0.004], 4, f.METAL, IRON * 1.4)
func m_sword(f) -> void:
	f.beam(Vector3(0, -0.3, 0), Vector3(0, 0.95, 0), 0.10, 0.025, f.METAL, IRON * 1.5, Vector3.FORWARD, 0.01, 0.0); f.beam(Vector3(-0.2, 0.96, 0), Vector3(0.2, 0.96, 0), 0.06, 0.06, f.METAL, IRON)
	f.rod(Vector3(0, 0.98, 0), Vector3(0, 1.22, 0), 0.028, 0.028, 6, f.HIDE, TIMBER); f.rock(Vector3.ONE * 0.055, 1, IRON, 0, f.METAL, 0.0)
func m_shield(f, mine: bool) -> void:               # round, planked, dished, iron rim and boss: lies face up
	var R := 0.52; var n := 12
	for i in 4:
		var z := (i - 1.5) * 0.26; var w := sqrt(maxf(0.02, R * R - z * z))
		f.beam(Vector3(-w, 0.05, z), Vector3(w, 0.05, z), 0.25, 0.05, f.TEAM_WOOD if mine and i % 2 else f.WOOD, tone(Color(0.18, 0.18, 0.18) if mine and i % 2 else (TIMBER if i % 2 else TIMBER2), 0.12))
	for i in n:
		var a := i / float(n) * TAU; var b := (i + 1) / float(n) * TAU
		f.beam(Vector3(cos(a) * R, 0.06, sin(a) * R), Vector3(cos(b) * R, 0.06, sin(b) * R), 0.07, 0.08, f.METAL, IRON, Vector3.UP, 0.01)
	f.push(Vector3(0, 0.08, 0)); f.rock(Vector3(0.14, 0.10, 0.14), 1, IRON * 1.2, 0, f.METAL, 0.0); f.pop()

func m_banner(f, cloth, dye: float, h: float, w: float, L: float) -> void:     # pole and crossbar into f, the cloth into the other forge
	f.rod(Vector3(0, -0.5, 0), Vector3(0, h, 0), 0.075, 0.05, 7, f.WOOD, TIMBER, 0.04)
	f.beam(Vector3(-0.15, h - 0.25, 0), Vector3(w + 0.1, h - 0.18, 0), 0.07, 0.07, f.WOOD, TIMBER)
	f.tube([Vector3(0, h, 0), Vector3(0, h + 0.12, 0), Vector3(0, h + 0.55, 0)], [0.04, 0.10, 0.004], 4, f.METAL, IRON * 1.3)
	for i in 4: var x := 0.12 + i * (w - 0.14) / 3; f.rod(Vector3(x, h - 0.32, 0), Vector3(x, h - 0.12, 0), 0.05, 0.05, 5, f.HIDE, TIMBER * 1.4)
	_flag(cloth, Vector3(0.08, h - 0.28, 0), Vector3(w, 0.07, 0), Vector3(0.10, -L, 0.16), dye)
func _flag(cloth, a: Vector3, across: Vector3, down: Vector3, dye: float) -> void:
	var ph := rr(0, 6)
	cloth.sheet(func(u, k): return a + across * u + down * k + Vector3(0, 0, sin(u * 7.0 + ph + k * 2.0) * 0.09 * (0.25 + k)), 8, 9, cloth.TEAM_CLOTH, func(u, k): return grey(dye * (0.80 + 0.25 * sin(u * 7.0 + ph + k * 2.0 + 0.8)) * (1.15 - 0.55 * k * k) * (0.55 if absf(k - 0.80) < 0.035 else 1.0)), Vector2(across.length(), down.length()))
	var per := 90; var n: int = cloth.uv2.size()      # how freely each point swings
	for i in range(n - per * 2, n): cloth.uv2[i].y = float(((i - (n - per * 2)) % per) / 9) / 9.0 * 0.98

func m_tree(f, twigs, hgt: float) -> void:            # a bare black tree, leaning, forked again and again
	var tips := []
	var grow := func(me: Callable, a: Vector3, dir: Vector3, L: float, rad: float, dp: int) -> void:
		var pts := [a]; var rs := [rad]; var p := a; var d := dir; var m: int = [0, 2, 3, 3, 4][dp]
		for i in m:
			d = (d + Vector3(rr(-1, 1), rr(-0.35, 0.5), rr(-1, 1)) * (0.20 if dp == 4 else 0.30)).normalized(); p += d * L / m; pts.append(p); rs.append(rad * lerpf(1.0, 0.45, (i + 1.0) / m))
		if dp == 4: rs[0] = rad * 1.75; pts.insert(1, a.lerp(pts[1], 0.35)); rs.insert(1, rad * 1.1)
		f.tube(pts, rs, [3, 3, 3, 4, 6][dp], f.BARK, tone(DEAD, 0.12), false, Color(0, 0, 0, 0), 0.1 if dp > 2 else 0.0)
		if dp == 1:
			tips.append([p, d, L]); tips.append([pts[1], (d + Vector3(rr(-1, 1), 0.2, rr(-1, 1)) * 0.8).normalized(), L * 0.8]); return
		var n := 3 if dp == 4 else 2
		for i in n + int(_r.call() * 1.6):
			var k := rr(0.45, 1.0) if i else 1.0; var ix := clampf(k * (pts.size() - 1), 1, pts.size() - 1); var b: Vector3 = pts[int(ix)].lerp(pts[mini(int(ix) + 1, pts.size() - 1)], fmod(ix, 1.0))
			var sp := Vector3(rr(-1, 1), rr(0.0, 0.7), rr(-1, 1)).normalized()
			me.call(me, b, (d * 0.75 + sp * 0.95).normalized(), L * rr(0.55, 0.80), rs[int(ix)] * rr(0.6, 0.8), dp - 1)
	grow.call(grow, Vector3(0, -0.3, 0), Vector3(rr(-0.2, 0.2), 1, rr(-0.2, 0.2)).normalized(), hgt * 0.46, hgt * 0.036, 4)
	for t in tips:
		var s: Vector3 = t[1].cross(Vector3(rr(-1, 1), rr(-1, 1), rr(-1, 1))).normalized()
		twigs.card(t[0], t[1] * maxf(0.7, t[2] * 1.5), s * maxf(0.6, t[2] * 1.3), Rect2(0.5, 0, 0.5, 1), DEAD * 1.5, 0.06, 1)

func m_pine(f, boughs, hgt: float, thin: float) -> void:
	f.tube([Vector3(0, -0.4, 0), Vector3(0, hgt * 0.5, 0), Vector3(0.05, hgt, 0)], [hgt * 0.024, hgt * 0.014, 0.01], 5, f.BARK, DEAD * 1.3, false)
	var rows := int(hgt * 2.0)
	for i in rows:
		var k := float(i) / rows; var y := hgt * lerpf(0.14, 0.97, k); var R := hgt * 0.27 * pow(1.0 - k, 0.8) + 0.25; var n := 7 if k < 0.6 else 5
		var a0 := rr(0, 6)
		for j in n:
			if _r.call() < thin: continue
			var a := a0 + (j + rr(-0.2, 0.2)) / n * TAU; var d := Vector3(cos(a), rr(-0.05, 0.22) + k * 0.4, sin(a)).normalized(); var L := R * rr(0.8, 1.15)
			var c := tone(Color(0.052, 0.070, 0.056), 0.25); if _r.call() < 0.015: c = Color(0.11, 0.075, 0.045)
			boughs.card(Vector3(0, y, 0), d * L, Vector3(-sin(a), 0, cos(a)) * L * 0.92, Rect2(0, 0, 0.5, 1), c, 0.28, 2)

func m_house(f, thatch) -> void:                      # a burnt farmhouse: stone to the sills, one gable and the chimney standing, roof fallen in
	var W := 8.0; var D := 5.2
	var top := func(x: float, z: float) -> float:
		var h := 1.5 + 0.8 * _n2.get_noise_2d(x * 2.0 + 31.0, z * 2.0)
		if x < -W / 2 + 0.6: h = 2.1 + (1.0 - absf(z) / (D / 2)) * 2.5 + _n2.get_noise_1d(z * 9.0) * 0.5       # the gable
		if x > W / 2 - 0.5: h = 1.1 + 0.9 * ss(0.5, -2.5, z)
		if z > 0 and absf(x - 0.6) < 0.75: h = 0.15                                                                 # the door
		if z > 0 and x > 1.4: h *= 0.62
		return h
	for wl in [[Vector3(-W / 2, 0, -D / 2), Vector3(W / 2, 0, -D / 2)], [Vector3(-W / 2, 0, D / 2), Vector3(W / 2, 0, D / 2)], [Vector3(-W / 2, 0, -D / 2), Vector3(-W / 2, 0, D / 2)], [Vector3(W / 2, 0, -D / 2), Vector3(W / 2, 0, D / 2)]]:
		var a: Vector3 = wl[0]; var b: Vector3 = wl[1]; var L := a.distance_to(b); var dir := (b - a) / L; var row := 0
		while row < 13:
			var x := -0.3 + (0.35 if row % 2 else 0.0); var y := row * 0.37
			while x < L:
				var w := rr(0.55, 1.05); var p := a + dir * (x + w / 2); var t: float = top.call(p.x, p.z)
				if y + 0.2 < t:
					f.burn = clampf((y / maxf(t, 0.5)) * 0.95 - 0.12 + rr(-0.1, 0.2), 0.0, 0.9)
					f.push(p + Vector3(0, y + 0.18, 0) + Vector3(rr(-0.03, 0.03), 0, rr(-0.03, 0.03)), Vector3(0, -atan2(dir.z, dir.x) + rr(-0.04, 0.04), rr(-0.03, 0.03)))
					f.block(w * 0.98, 0.355, 0.55, 0.055, f.ROCK, tone(STONE, 0.22) * 1.12, 0.03); f.pop()
				x += w
			row += 1
	f.burn = 0.35                                      # the chimney
	for row in 15:
		for s in 4:
			var a := s * PI / 2; f.push(Vector3(W / 2 - 1.0, row * 0.36 + 0.18, -D / 2 + 0.85) + Vector3(cos(a), 0, sin(a)) * 0.42, Vector3(0, -a + rr(-0.05, 0.05), 0))
			f.block(0.46, 0.35, 0.92 + 0.12 * (row % 2), 0.05, f.ROCK, tone(STONE2, 0.2) * 1.1, 0.03); f.pop()
	f.burn = 0.95                                      # rafters and beams, black
	for i in 5:
		var x := -W / 2 + 0.9 + i * 1.35; var up: float = 3.9 - 0.25 * i * _r.call()
		if i != 3: f.beam(Vector3(x, 1.5, D / 2 * 0.98), Vector3(x + rr(-0.2, 0.2), up, 0), 0.20, 0.22, f.WOOD, TIMBER)
		if i < 3: f.beam(Vector3(x, 1.7, -D / 2), Vector3(x, up, 0), 0.20, 0.22, f.WOOD, TIMBER)
	f.beam(Vector3(-W / 2 - 0.3, 4.05, 0), Vector3(0.6, 3.85, 0.1), 0.26, 0.28, f.WOOD, TIMBER); f.beam(Vector3(0.9, 3.0, 0.2), Vector3(3.3, 0.25, 1.6), 0.26, 0.28, f.WOOD, TIMBER)
	for i in 14:
		var a := Vector3(rr(-3.4, 3.6), rr(0.1, 0.5), rr(-2.0, 2.0)); f.beam(a, a + Vector3(rr(-2, 2), rr(0.0, 1.0), rr(-1.4, 1.4)), rr(0.12, 0.24), rr(0.08, 0.2), f.WOOD, TIMBER)
	for i in 26: f.push(Vector3(rr(-3.6, 5.6), 0.1, rr(-1.8, 4.6)), Vector3(rr(-0.6, 0.6), rr(0, 6), rr(-0.6, 0.6))); f.burn = rr(0, 0.8); f.block(rr(0.3, 0.8), 0.3, rr(0.3, 0.5), 0.06, f.ROCK, tone(STONE, 0.2), 0.04); f.pop()
	for i in 26:                                       # what is left of the thatch: ragged bundles sagging over the rafters
		thatch.burn = rr(0.15, 0.95); var sgn := 1.0 if i % 2 == 0 else -1.0; var ph := rr(0, 6); var u0 := -W / 2 - 0.4 + pow(_r.call(), 1.3) * 3.9; var len := rr(0.35, 1.0) * (1.05 - (u0 + 4.4) * 0.10); var k0 := rr(0.0, 0.45); var wd := rr(0.45, 0.8); var lift := rr(0.0, 0.16); var cc := tone(Color(0.150, 0.122, 0.080), 0.3)
		thatch.sheet(func(u, k): return Vector3(u0 + u * wd + 0.10 * sin(k * 5.0 + ph), 4.28 + lift + 0.10 * sin(u * PI) - (k0 + k * len) * 2.6 - 0.25 * k * k * (1.0 + sin(ph)), sgn * (0.05 + (k0 + k * len) * (D / 2 + 0.35))), 3, 5, thatch.THATCH, func(u, k): return cc * (1.0 - 0.45 * k), Vector2(1.2, 3))

func m_tower(f) -> void:                              # a timber watchtower, broken off and leaning, its platform on the ground
	var c := TIMBER2; f.burn = 0.45
	var P := [Vector3(-1.3, 0, -1.3), Vector3(1.3, 0, -1.3), Vector3(1.3, 0, 1.3), Vector3(-1.3, 0, 1.3)]; var H := [5.6, 4.4, 2.3, 3.6]; var q := []
	for i in 4: var tp: Vector3 = P[i] * 0.80 + Vector3(-0.10 * H[i], H[i], 0.05 * H[i]); q.append(tp); f.beam(P[i] + Vector3(0, -0.5, 0), tp, 0.27, 0.27, f.WOOD, tone(c, 0.1), Vector3.FORWARD, 0.03)
	var at := func(i: int, y: float) -> Vector3: return P[i].lerp(q[i], y / H[i])
	for i in 4:
		var j := (i + 1) % 4; var m := minf(H[i], H[j])
		for y in [0.9, 2.1, 3.3]:
			if y < m: f.beam(at.call(i, y), at.call(j, y), 0.16, 0.17, f.WOOD, tone(c, 0.15))
		if m > 2.1: f.beam(at.call(i, 0.9), at.call(j, 2.1), 0.10, 0.14, f.WOOD, tone(c, 0.15))
		if m > 3.4: f.beam(at.call(j, 2.1), at.call(i, 3.3), 0.10, 0.14, f.WOOD, tone(c, 0.15))
	f.burn = 0.3
	f.push(Vector3(3.1, 0.75, 1.2), Vector3(0.12, 0.5, -0.42))
	for i in 9: f.beam(Vector3(-1.5, 0, -1.5 + i * 0.37), Vector3(1.5 - rr(0, 0.5), 0, -1.5 + i * 0.37), 0.33, 0.07, f.WOOD, tone(c, 0.25))
	for s in [-1, 1]: f.beam(Vector3(s * 1.2, -0.12, -1.6), Vector3(s * 1.2, -0.12, 1.7), 0.18, 0.18, f.WOOD, TIMBER)
	for i in 4: f.beam(Vector3(-1.5, 0, -1.4 + i * 0.95), Vector3(-1.55, rr(0.6, 1.1), -1.4 + i * 0.95), 0.1, 0.1, f.WOOD, c)
	f.beam(Vector3(-1.53, 0.7, -1.4), Vector3(-1.53, 0.8, 1.5), 0.08, 0.12, f.WOOD, c); f.pop()
	for i in 9: var a := Vector3(rr(-2, 4.5), 0.12, rr(-1.5, 3.4)); var an := rr(0, 6); f.beam(a, a + Vector3(cos(an) * rr(1, 2.4), rr(0, 0.3), sin(an) * 1.6), rr(0.1, 0.25), 0.1, f.WOOD, tone(c, 0.2))

func m_engine(f) -> void:                             # a trebuchet that has broken its back: long frame, one tall trestle down, the arm across it
	var c := TIMBER2
	for s in [-1, 1]: f.beam(Vector3(-3.2, 0.42, s * 1.15), Vector3(3.2, 0.34, s * 1.15), 0.34, 0.36, f.WOOD, tone(c, 0.1), Vector3.UP, 0.04)
	for x in [-3.0, -1.0, 1.0, 2.9]: f.beam(Vector3(x, 0.40, -1.4), Vector3(x, 0.40, 1.4), 0.28, 0.26, f.WOOD, tone(c, 0.12), Vector3.UP, 0.03)
	for x in [-1.7, 1.5]: f.beam(Vector3(x, 0.45, -1.15), Vector3(0.0, 3.3, -1.0), 0.26, 0.26, f.WOOD, tone(c, 0.12), Vector3.FORWARD, 0.03)
	f.beam(Vector3(-1.0, 1.75, -1.1), Vector3(0.95, 1.75, -1.1), 0.16, 0.2, f.WOOD, c)
	f.beam(Vector3(-1.7, 0.45, 1.15), Vector3(-0.5, 2.0, 1.7), 0.26, 0.26, f.WOOD, c, Vector3.FORWARD, 0.03); f.beam(Vector3(1.6, 0.4, 1.2), Vector3(3.6, 0.2, 2.6), 0.26, 0.26, f.WOOD, c, Vector3.FORWARD, 0.03)
	f.beam(Vector3(-2.6, 0.9, 0.9), Vector3(0.1, 3.35, -0.9), 0.34, 0.40, f.WOOD, tone(c, 0.05), Vector3.UP, 0.04); f.beam(Vector3(0.1, 3.35, -0.9), Vector3(1.5, 3.9, -1.7), 0.30, 0.36, f.WOOD, c, Vector3.UP, 0.04)
	f.rod(Vector3(0.0, 3.3, -1.7), Vector3(0.0, 3.3, -0.4), 0.11, 0.11, 8, f.METAL, IRON * 0.45)
	f.push(Vector3(-3.0, 0.75, 1.1), Vector3(0.2, 0.3, 0.35)); f.block(1.4, 1.3, 1.2, 0.07, f.WOOD, TIMBER, 0.03)
	for x in [-0.55, 0.55]: f.beam(Vector3(x, 0.67, -0.62), Vector3(x, 0.67, 0.62), 0.12, 0.05, f.METAL, IRON * 0.7); f.beam(Vector3(x, 0.67, 0.62), Vector3(x, -0.6, 0.62), 0.12, 0.05, f.METAL, IRON * 0.7, Vector3.BACK)
	f.pop()
	f.beam(Vector3(2.2, 0.16, -2.2), Vector3(7.0, 0.10, -0.6), 0.26, 0.28, f.WOOD, tone(c, 0.05), Vector3.UP, 0.04)       # the arm's long end, in the mud
	for s in [-1, 1]: f.push(Vector3(2.3, 0.75, s * 1.55), Vector3(PI / 2 + s * 0.10, rr(0, 3), 0)); m_wheel(f, 0.85); f.pop()
	f.push(Vector3(-4.6, 0.12, 2.6), Vector3(0.1, 0, 0.12)); m_wheel(f, 0.85, 0.3); f.pop()
	for i in 5: f.push(Vector3(-4.0 + rr(-1.4, 1.2), 0.25, rr(-0.8, 1.6) - 1.0)); f.rock(Vector3.ONE * rr(0.28, 0.4), 2, tone(STONE, 0.1), 4); f.pop()

func m_tent(f, hide) -> void:                         # a hide tent over a ridge pole, a broad stripe in the side's colour
	var L := 3.4; var H := 2.2; var ph := rr(0, 6)
	for x in [-L / 2, L / 2]:
		for s in [-1, 1]: f.beam(Vector3(x, -0.2, s * 1.35), Vector3(x, H + 0.35, -s * 0.16), 0.09, 0.09, f.WOOD, TIMBER, Vector3.RIGHT)
	f.beam(Vector3(-L / 2 - 0.3, H, 0), Vector3(L / 2 + 0.3, H, 0), 0.1, 0.1, f.WOOD, TIMBER)
	for s in [-1, 1]:
		hide.sheet(func(u, k): return Vector3((u - 0.5) * L * (1.0 + 0.05 * k), H + 0.03 - k * H * 1.0 - 0.20 * sin(u * PI) * sin(k * PI * 0.9) - 0.03 * sin(u * 25.0 + ph), s * (0.03 + k * 1.5 - 0.16 * sin(k * PI) + 0.05 * sin(u * 19.0 + ph) * k)), 14, 6, hide.HIDE,
			func(u, k): return (grey(0.41) if u > 0.36 and u < 0.64 else Color(0.150, 0.118, 0.086)) * (0.92 + 0.18 * sin(u * 25.0 + ph + 1.0)), Vector2(3, 2))
	for i in hide.v.size(): if absf(hide.uv[i].x / 1.5 - 0.5) < 0.14: hide.uv2[i].x = hide.TEAM_HIDE
	hide.sheet(func(u, k): return Vector3(-L / 2 + 0.05, H - k * H, (u - 0.5) * 2.9 * k), 5, 6, hide.HIDE, func(u, k): return Color(0.10, 0.08, 0.06) * (0.35 if absf(u - 0.5) < 0.11 else 1.0), Vector2(2, 2))

func m_brazier(f) -> void:
	for i in 3: var a := i / 3.0 * TAU; f.rod(Vector3(cos(a) * 0.42, 0, sin(a) * 0.42), Vector3(-cos(a) * 0.22, 1.2, -sin(a) * 0.22), 0.035, 0.03, 5, f.METAL, IRON * 0.6)
	f.tube([Vector3(0, 0.72, 0), Vector3(0, 0.85, 0), Vector3(0, 1.10, 0)], [0.12, 0.32, 0.40], 10, f.METAL, IRON * 0.5, true, Color(0.05, 0.03, 0.02))
