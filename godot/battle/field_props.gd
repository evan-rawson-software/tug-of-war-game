# Props built of the modelling kit's shapes (battle_kit.gd): what stands about in the run's scenes (ui/stage/stage.gd) and on the pictures of the
# War Map (ui/tools/map_sprites.gd). Each one adds itself to the kit it is given; K.r rolls its small differences.
extends RefCounted

const Kit := preload("res://godot/battle/battle_kit.gd")

# the art style page's palette
const P := {
	"steel": "#b9c1c9", "steelD": "#7f8994", "gold": "#e3b24f", "leather": "#7c5233", "leatherD": "#5a3b25", "wood": "#a5713f",
	"woodD": "#6a4428", "stone": "#bdb09a", "stoneD": "#8f8372", "dark": "#3a3340", "ink": "#231c26", "grass": "#7db24b",
	"dirt": "#c99a63", "leaf": "#4f9a45", "leaf2": "#72b14c", "bark": "#6e4a2e", "rock": "#9b968d", "cream": "#f1e6cf",
	"hay": "#d8b85a", "moss": "#6f9a45", "water": "#5aa6c9", "bone": "#efe6d2", "sand": "#d9c08a", "leafD": "#3f7f3a",
	"birch": "#ece6d6", "berry": "#c8473b", "ember": "#ff7a2a", "cap": "#c8473b", "yard": "#b9aa8f",
}
const FLAGS := ["#e0c35a", "#c95f9b", "#4fa3a0"]

static func tent(K, hex: String) -> void:
	K.add(Kit.cyl(1.12, 1.18, 0.9, 12), P.cream, "cloth", Vector3(0, 0.45, 0), Vector3.ZERO, Vector3.ONE, Vector2(5, 1))
	K.add(Kit.cone(1.45, 1.4, 12), hex, "cloth", Vector3(0, 1.6, 0), Vector3.ZERO, Vector3.ONE, Vector2(6, 1))
	for i in 12:
		var a := (i + 0.5) / 12.0 * TAU
		K.add(Kit.cone(0.21, 0.26, 3), P.cream if i % 2 else hex, "cloth", Vector3(sin(a) * 1.36, 0.8, cos(a) * 1.36), Vector3(PI, -a, 0), Vector3(1, 1, 0.4))
	K.add(Kit.cyl(0.035, 0.045, 0.75, 5), P.woodD, "wood", Vector3(0, 2.55, 0)); K.add(Kit.ball(0.07, 6, 4), P.gold, "metal", Vector3(0, 2.94, 0))
	K.add(Kit.cone(0.12, 0.55, 3), hex, "cloth", Vector3(0.28, 2.72, 0), Vector3(0, 0, -PI / 2), Vector3(1, 1, 0.3))
	K.add(Kit.box(0.55, 0.78, 0.04), P.ink, "wood", Vector3(0, 0.39, 1.15))
	for sx in [-1, 1]: K.add(Kit.cone(0.3, 0.82, 3), P.cream, "cloth", Vector3(sx * 0.36, 0.42, 1.2), Vector3(0, sx * 0.4, 0), Vector3(1, 1, 0.25))
	for i in 4:
		var a := (i + 0.5) / 4.0 * TAU; var ex := sin(a); var ez := cos(a)
		K.seg(Vector3(ex * 1.42, 0.9, ez * 1.42), Vector3(ex * 2.25, 0.05, ez * 2.25), 0.015, P.cream, "cloth", 3)
		K.add(Kit.box(0.06, 0.18, 0.06), P.woodD, "wood", Vector3(ex * 2.27, 0.06, ez * 2.27))

# a campfire; returns where the flames go (local)
static func fire(K) -> Vector3:
	var r: Callable = K.r
	for i in 8:
		var a := i / 8.0 * TAU
		K.add(K.lumpy(0.15 + r.call() * 0.05, 0.25, 0), P.stoneD, "stone", Vector3(sin(a) * 0.55, 0.09, cos(a) * 0.55))
	K.add(Kit.ball(0.3, 8, 5), P.ember, "glow", Vector3(0, 0.04, 0), Vector3.ZERO, Vector3(1, 0.35, 1))
	for i in 4:
		var a := i / 4.0 * PI + 0.3
		K.seg(Vector3(sin(a) * 0.42, 0.05, cos(a) * 0.42), Vector3(-sin(a) * 0.1, 0.42, -cos(a) * 0.1), 0.07, P.bark, "bark", 6)
	for sx in [-1, 1]:
		K.seg(Vector3(sx * 0.72, 0, 0), Vector3(sx * 0.72, 0.9, 0), 0.03, P.woodD, "wood", 4)
		K.seg(Vector3(sx * 0.72, 0.75, 0), Vector3(sx * 0.82, 0.95, 0), 0.025, P.woodD, "wood", 4)
	K.seg(Vector3(-0.85, 0.88, 0), Vector3(0.85, 0.88, 0), 0.025, P.woodD, "wood", 4)
	K.seg(Vector3(0, 0.88, 0), Vector3(0, 0.66, 0), 0.01, P.ink, "metal", 3)
	K.add(Kit.dome(0.2, 8, 4), P.dark, "metal", Vector3(0, 0.58, 0), Vector3(PI, 0, 0))
	for sz in [-1, 1]:
		K.add(Kit.cyl(0.13, 0.13, 1.2, 8), P.bark, "bark", Vector3(0, 0.13, sz * 1.35), Vector3(0, (r.call() - 0.5) * 0.4, PI / 2))
	return Vector3(0, 0.15, 0)

static func banner(K, hex: String) -> void:
	K.add(Kit.cyl(0.05, 0.065, 3.2, 6), P.woodD, "wood", Vector3(0, 1.6, 0))
	K.add(Kit.cone(0.1, 0.28, 6), P.gold, "metal", Vector3(0, 3.32, 0))
	K.add(Kit.box(0.95, 0.08, 0.08), P.woodD, "wood", Vector3(0.36, 2.98, 0))
	K.add(Kit.ball(0.06, 6, 4), P.gold, "metal", Vector3(0.84, 2.98, 0))
	K.add(Kit.box(0.72, 1.4, 0.04), hex, "cloth", Vector3(0.4, 2.22, 0))
	K.add(Kit.box(0.72, 0.07, 0.05), P.gold, "cloth", Vector3(0.4, 2.82, 0.01)); K.add(Kit.box(0.72, 0.07, 0.05), P.gold, "cloth", Vector3(0.4, 1.62, 0.01))
	for sx in [-1, 1]: K.add(Kit.cone(0.18, 0.4, 3), hex, "cloth", Vector3(0.4 + sx * 0.18, 1.32, 0), Vector3(PI, 0, 0), Vector3(1, 1, 0.12))
	K.add(Kit.cyl(0.17, 0.17, 0.03, 10), P.gold, "metal", Vector3(0.4, 2.3, 0.03), Vector3(PI / 2, 0, 0))

static func hay(K) -> void:
	var r: Callable = K.r
	K.add(Kit.dome(0.95, 12, 6), P.hay, "thatch", Vector3.ZERO, Vector3.ZERO, Vector3(1, 1.3, 1), Vector2(4, 1))
	K.add(Kit.torus(0.83, 0.035, 14), P.woodD, "wood", Vector3(0, 0.55, 0))
	for i in 2:
		K.push(Vector3(1.15 + i * 0.1, 0.25 + i * 0.5, 0.35 - i * 0.1), Vector3(0, r.call() * 0.6, 0))
		K.add(Kit.box(0.9, 0.48, 0.56), P.hay, "thatch", Vector3.ZERO, Vector3.ZERO, Vector3.ONE, Vector2(1.5, 1))
		K.add(Kit.box(0.04, 0.5, 0.58), P.woodD, "wood", Vector3(-0.22, 0, 0)); K.add(Kit.box(0.04, 0.5, 0.58), P.woodD, "wood", Vector3(0.22, 0, 0))
		K.pop()
		if r.call() < 0.5: break
	K.seg(Vector3(-0.75, 0, 0.6), Vector3(-0.95, 1.75, 0.2), 0.03, P.wood, "wood", 4)
	for dx in [-0.07, 0.0, 0.07]: K.seg(Vector3(-0.95 + dx, 1.75, 0.2), Vector3(-1.0 + dx, 2.1, 0.13), 0.012, P.steelD, "metal", 3)

static func barrel(K) -> void:
	K.add(Kit.cyl(0.34, 0.27, 0.4, 10), P.wood, "wood", Vector3(0, 0.2, 0), Vector3.ZERO, Vector3.ONE, Vector2(3, 0.5))
	K.add(Kit.cyl(0.27, 0.34, 0.4, 10), P.wood, "wood", Vector3(0, 0.6, 0), Vector3.ZERO, Vector3.ONE, Vector2(3, 0.5))
	K.add(Kit.torus(0.325, 0.03, 12), P.steelD, "metal", Vector3(0, 0.15, 0)); K.add(Kit.torus(0.325, 0.03, 12), P.steelD, "metal", Vector3(0, 0.65, 0))
	K.add(Kit.cyl(0.26, 0.26, 0.02, 10), P.woodD, "rings", Vector3(0, 0.8, 0))

static func crate(K) -> void:
	var r: Callable = K.r
	var s: float = 0.6 + r.call() * 0.25; var h := s / 2; var t := 0.07
	K.add(Kit.box(s, s, s), P.wood, "wood", Vector3(0, h, 0))
	for sx in [-1, 1]:
		for sz in [-1, 1]: K.add(Kit.box(t, s + 0.01, t), P.woodD, "wood", Vector3(sx * (h - t / 2 + 0.01), h, sz * (h - t / 2 + 0.01)))
	for sz in [-1, 1]: K.add(Kit.box(s * 1.25, t, 0.03), P.woodD, "wood", Vector3(0, h, sz * (h + 0.01)), Vector3(0, 0, 0.78))

static func wheel(K, rad: float, hex: String) -> void:
	K.add(Kit.torus(rad, 0.06, 12), hex, "wood", Vector3.ZERO, Vector3(PI / 2, 0, 0))
	K.add(Kit.cyl(0.09, 0.09, 0.16, 8), P.steelD, "metal", Vector3.ZERO, Vector3(PI / 2, 0, 0))
	for i in 6: K.add(Kit.box(0.05, rad * 2 - 0.1, 0.04), hex, "wood", Vector3.ZERO, Vector3(0, 0, i / 6.0 * PI))

static func cart(K) -> void:
	var r: Callable = K.r
	K.add(Kit.box(1.2, 0.18, 2.0), P.wood, "wood", Vector3(0, 0.75, 0), Vector3.ZERO, Vector3.ONE, Vector2(1, 1.5))
	K.add(Kit.box(1.2, 0.4, 0.08), P.woodD, "wood", Vector3(0, 1.02, -0.96))
	K.add(Kit.box(0.08, 0.4, 2.0), P.woodD, "wood", Vector3(-0.58, 1.02, 0)); K.add(Kit.box(0.08, 0.4, 2.0), P.woodD, "wood", Vector3(0.58, 1.02, 0))
	for sx in [-1, 1]:
		K.push(Vector3(sx * 0.68, 0.45, -0.2), Vector3(0, PI / 2, 0)); wheel(K, 0.45, P.woodD); K.pop()
		K.seg(Vector3(sx * 0.35, 0.7, 0.95), Vector3(sx * 0.3, 0.25, 2.3), 0.04, P.wood, "wood", 5)
	K.add(Kit.cyl(0.05, 0.05, 1.4, 5), P.ink, "metal", Vector3(0, 0.45, -0.2), Vector3(0, 0, PI / 2))
	K.add(Kit.dome(0.55, 10, 4), P.hay, "thatch", Vector3(0, 0.84, -0.35), Vector3.ZERO, Vector3(1, 0.9, 1.3))
	K.add(K.lumpy(0.25, 0.1, 1, true), P.cream, "cloth", Vector3(0.25, 1.05, 0.5), Vector3.ZERO, Vector3(1, 1.2, 0.8))
	K.add(Kit.cyl(0.05, 0.08, 0.1, 6), P.cream, "cloth", Vector3(0.25, 1.38, 0.5))

static func well(K) -> void:
	K.add(Kit.cyl(0.8, 0.85, 0.75, 12), P.stone, "cobble", Vector3(0, 0.37, 0), Vector3.ZERO, Vector3.ONE, Vector2(4, 1))
	K.add(Kit.torus(0.78, 0.09, 14), P.stoneD, "stone", Vector3(0, 0.76, 0))
	K.add(Kit.cyl(0.66, 0.66, 0.05, 12), P.water, "water", Vector3(0, 0.6, 0))
	for sx in [-1, 1]: K.add(Kit.box(0.13, 1.8, 0.13), P.wood, "wood", Vector3(sx * 0.72, 1.25, 0))
	for sz in [-1, 1]: K.add(Kit.box(1.9, 0.07, 0.95), P.wood, "roof", Vector3(0, 2.38, sz * 0.36), Vector3(sz * 0.62, 0, 0), Vector3.ONE, Vector2(2, 1))
	K.add(Kit.box(1.95, 0.1, 0.1), P.woodD, "wood", Vector3(0, 2.67, 0))
	K.add(Kit.cyl(0.07, 0.07, 1.6, 6), P.woodD, "wood", Vector3(0, 1.75, 0), Vector3(0, 0, PI / 2))
	K.seg(Vector3(0.85, 1.75, 0), Vector3(0.85, 1.45, 0.25), 0.03, P.woodD, "wood", 4)
	K.seg(Vector3(0.85, 1.45, 0.25), Vector3(1.05, 1.45, 0.25), 0.03, P.woodD, "wood", 4)
	K.seg(Vector3(0, 1.72, 0.05), Vector3(0, 1.0, 0.05), 0.012, P.cream, "cloth", 3)
	K.add(Kit.cyl(0.13, 0.1, 0.22, 8), P.wood, "wood", Vector3(0, 0.9, 0.05), Vector3.ZERO, Vector3.ONE, Vector2(2, 1))

static func battlefield(K) -> void:
	var r: Callable = K.r
	K.push(Vector3(0, 0.7, 0), Vector3((r.call() - 0.5) * 0.4, r.call() * 3, (r.call() - 0.5) * 0.4))
	K.add(Kit.box(0.12, 1.1, 0.04), P.steel, "metal", Vector3(0, -0.1, 0)); K.add(Kit.box(0.42, 0.08, 0.08), P.gold, "metal", Vector3(0, 0.48, 0))
	K.add(Kit.cyl(0.04, 0.04, 0.25, 5), P.leather, "wood", Vector3(0, 0.62, 0)); K.add(Kit.ball(0.05, 5, 4), P.gold, "metal", Vector3(0, 0.76, 0))
	K.pop()
	var sc: String = FLAGS[int(r.call() * 3)]
	K.push(Vector3(0.75, 0.06, 0.3), Vector3(0.15, 0, 0.1))
	K.add(Kit.cyl(0.42, 0.42, 0.06, 12), sc, "wood"); K.add(Kit.torus(0.42, 0.035, 12), P.steelD, "metal"); K.add(Kit.ball(0.1, 6, 4), P.steel, "metal", Vector3(0, 0.03, 0))
	K.pop()
	K.seg(Vector3(-0.9, 0.05, -0.4), Vector3(-0.2, 0.05, -0.65), 0.03, P.wood, "wood", 4)
	K.seg(Vector3(-0.1, 0.05, -0.68), Vector3(0.4, 0.05, -0.85), 0.03, P.wood, "wood", 4)
	K.add(Kit.cone(0.06, 0.25, 4), P.steel, "metal", Vector3(0.55, 0.05, -0.9), Vector3(0, 0, -PI / 2))
	K.add(Kit.dome(0.2, 8, 4), P.steelD, "metal", Vector3(-0.55, 0.02, 0.55), Vector3(0.5, 0, 0.6))
	for i in 4: K.add(Kit.capsule(0.035, 0.3, 4), P.bone, "cloth", Vector3((r.call() - 0.5) * 1.4, 0.05, (r.call() - 0.5) * 1.2), Vector3(PI / 2, r.call() * 3, 0))
	K.add(Kit.ball(0.13, 7, 5), P.bone, "cloth", Vector3(-0.5, 0.1, 0.4))

# ---------- scenery pieces ----------
static func rocks(K) -> void:
	var r: Callable = K.r
	var n := 2 + int(r.call() * 4)
	for i in n:
		var s: float = 0.3 + r.call() * 0.5
		var p := Vector3((r.call() - 0.5) * 1.6, s * 0.35, (r.call() - 0.5) * 1.6)
		K.add(K.lumpy(s, 0.24), P.stoneD if r.call() < 0.3 else P.rock, "stone", p, Vector3(r.call(), r.call() * 6, r.call()), Vector3(1, 0.55 + r.call() * 0.4, 0.8 + r.call() * 0.5))
		if r.call() < 0.4:
			K.add(K.lumpy(s * 0.7, 0.14, 1, true), P.moss, "leaf", p + Vector3(0, s * 0.4, 0), Vector3.ZERO, Vector3(1.1, 0.3, 1.1))

static func pine(K) -> void:
	var r: Callable = K.r
	var s: float = 0.9 + r.call() * 0.6
	K.push(Vector3.ZERO, Vector3.ZERO, Vector3.ONE * s)
	K.add(Kit.cyl(0.11, 0.18, 1.0, 6), P.bark, "bark", Vector3(0, 0.5, 0))
	for i in 4:
		K.add(Kit.cone(1.05 - i * 0.22, 1.0, 9), P.leaf2 if i % 2 else P.leaf, "leaf", Vector3((r.call() - 0.5) * 0.08, 1.0 + i * 0.55, (r.call() - 0.5) * 0.08), Vector3((r.call() - 0.5) * 0.12, r.call() * 6, (r.call() - 0.5) * 0.12))
	K.add(Kit.cone(0.22, 0.5, 6), P.leaf2, "leaf", Vector3(0, 3.05, 0))
	K.pop()

static func round_tree(K) -> void:
	var r: Callable = K.r
	var s: float = 0.8 + r.call() * 0.5
	K.push(Vector3.ZERO, Vector3.ZERO, Vector3.ONE * s)
	K.add(Kit.cyl(0.14, 0.22, 1.6, 7), P.bark, "bark", Vector3(0, 0.8, 0), Vector3.ZERO, Vector3.ONE, Vector2(1, 1.5))
	for sx in [-1, 1]: K.seg(Vector3(0, 1.2, 0), Vector3(sx * 0.5, 1.75, (r.call() - 0.5) * 0.4), 0.06, P.bark, "bark", 4)
	var n := 5 + int(r.call() * 3)
	for i in n:
		var a: float = float(i) / n * TAU + r.call()
		var d: float = 0.45 + r.call() * 0.2 if i else 0.0
		var y: float = 1.85 + r.call() * 0.4 if i else 2.4
		var sz: float = 0.5 + r.call() * 0.25 if i else 0.75
		var hex: String = P.leaf2 if y > 2.1 else (P.leaf if r.call() < 0.5 else P.leafD)
		K.add(K.lumpy(sz, 0.14, 1, true), hex, "leaf", Vector3(sin(a) * d, y, cos(a) * d))
	K.pop()

static func birch(K) -> void:
	var r: Callable = K.r
	var s: float = 0.85 + r.call() * 0.45
	K.push(Vector3.ZERO, Vector3.ZERO, Vector3.ONE * s)
	K.add(Kit.cyl(0.1, 0.15, 2.0, 6), P.birch, "bark", Vector3(0, 1.0, 0), Vector3.ZERO, Vector3.ONE, Vector2(1, 2))
	for i in 3:
		K.add(K.lumpy(0.5 - i * 0.08, 0.14, 1, true), "#a7cc5c" if i == 2 else "#8fbf4f", "leaf", Vector3((r.call() - 0.5) * 0.2, 2.0 + i * 0.55, (r.call() - 0.5) * 0.2), Vector3.ZERO, Vector3(1, 1.35, 1))
	K.pop()

# what falls off a tower that is badly hurt
static func rubble(K) -> void:
	var r: Callable = K.r
	for i in 14:
		var a: float = r.call() * TAU; var d: float = 2.3 + r.call() * 1.4; var s: float = 0.18 + r.call() * 0.22
		var rot := Vector3(r.call() * 0.5, r.call() * 6, r.call() * 0.5)
		if r.call() < 0.4:
			K.add(Kit.box(s * 2.2, s * 2, s * 1.6), P.stone, "stone", Vector3(sin(a) * d, s, cos(a) * d), rot)
		else:
			K.add(K.lumpy(s, 0.3, 0), P.stone if r.call() < 0.5 else P.stoneD, "stone", Vector3(sin(a) * d, s * 0.6, cos(a) * d), rot)
