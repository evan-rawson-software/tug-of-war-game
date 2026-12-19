# The run map as a hand-painted diorama: the Campaign Diorama (src/screens3d.js sMap). Rolling painted ground that
# turns from green meadows through autumn to the Ashen Warlord's scorched end; winding roads (gold where you walked,
# glowing chevrons where you can go); a little camp at every stop and a painted badge over it so its kind reads at a
# glance (teal rings mark Echo battles); floor numbers on stone plaques; your warband, which walks the road when you
# travel. The board scrolls along its length (drag, wheel, right stick); the map screen puts a button over every stop.
extends Node3D

const Kit := preload("res://godot/battle/battle_kit.gd")
const Icons := preload("res://godot/ui/core/icons.gd")
const Pal := preload("res://godot/ui/theme/palette.gd")
const Minis := preload("res://godot/ui/core/minis.gd")
const Theme_ := preload("res://godot/ui/theme/ui_theme.gd")

const MAPS := 4.4          # distance between floors
const MAPW := 12.0         # width the stops spread over
const BOARDW := 19.0
const LAND := [
	{"at": 0.0, "g": ["#6c9a44", "#83ad52", "#5a8a3a"], "road": "#d8b27a"},
	{"at": 0.5, "g": ["#a7a446", "#c4a24a", "#8d8a3c"], "road": "#d1a66e"},
	{"at": 0.8, "g": ["#5a4a44", "#6b5a52", "#463a36"], "road": "#9a8270"},
]

var stage: Node3D
var floors: Array = []
var F := 1
var at = null
var reach: Array = []
var visited: Array = []
var sel = null
var pos := {}              # node id -> Vector3 (ground level)
var types := {}            # node id -> badge type
var badges := {}           # node id -> Sprite3D
var roads := {}            # "a>b" -> PackedVector3Array (a = -1 for the camp)
var camp := Vector3.ZERO
var top_z := 0.0
var focus_z := 0.0
var target_z := 0.0
var warband: Node3D
var _ring: MeshInstance3D
var _chev: Array = []      # [node, points, offset]
var _travel = null         # {pts, t, dur, done}
var _t := 0.0
var _road_pts: Array = []  # every road sample, for keeping trees off the roads
var _boss_rule := ""

func _ready() -> void:
	pass

static func _hash(id) -> int:
	var h := 0
	for c in str(id):
		h = (h * 31 + c.unicode_at(0)) & 0xFFFFFFFF
	return h - 0x100000000 if h >= 0x80000000 else h

func height(x: float, z: float) -> float:
	var u := clampf(-z / maxf(1.0, -top_z), 0, 1)
	var hill := sin(x * 0.55 + z * 0.21) * 0.22 + sin(x * 0.23 - z * 0.37 + 1.7) * 0.3 + sin(z * 0.11) * 0.15
	# flatter in the middle where the stops are, higher at the board's sides
	var side := smoothstep(MAPW * 0.45, BOARDW * 0.5, absf(x))
	return hill * (0.45 + 0.55 * side) + side * 0.6 + u * 0.0

func build(d: Dictionary) -> void:
	floors = d.floors
	F = floors.size()
	at = d.get("at")
	reach = d.get("reach", [])
	visited = d.get("visited", [])
	sel = d.get("sel")
	top_z = -(F - 1) * MAPS
	camp = Vector3(0, 0, MAPS * 0.95)
	for row in floors:
		for n in row:
			var ln: int = row.size()
			var h := _hash(n.id)
			var x := MAPW * ((float(n.col) + 0.5) / ln - 0.5) + ((absi(h >> 3) % 100) / 100.0 - 0.5) * 1.4 if ln > 1 else 0.0
			var z := -float(n.floor) * MAPS + ((absi(h >> 7) % 100) / 100.0 - 0.5) * 0.8
			pos[int(n.id)] = Vector3(x, height(x, z), z)
			types[int(n.id)] = "echo" if n.get("echo") != null else str(n.type)
	camp.y = height(camp.x, camp.z)
	_build_roads()
	_build_ground()
	_build_stops()
	_build_plaques()
	_build_dressing()
	_build_warband()
	_ring = MeshInstance3D.new()
	_ring.mesh = Kit.torus(1.15, 0.07, 24)
	var rm := StandardMaterial3D.new(); rm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; rm.albedo_color = Color("#ffd36a")
	_ring.material_override = rm
	add_child(_ring)
	refresh(d)
	focus_z = _start_focus()
	target_z = focus_z

func _start_focus() -> float:
	if sel != null and pos.has(int(sel)): return pos[int(sel)].z - 1.5
	var zs := []
	for id in reach:
		if pos.has(int(id)): zs.append(pos[int(id)].z)
	if zs.is_empty():
		return (pos[int(at)].z if at != null and pos.has(int(at)) else camp.z) - 2.0
	return zs.max() - 3.0

# reachable stops, visited stops and the scouted one changed: redraw the badges and the ring
func refresh(d: Dictionary) -> void:
	at = d.get("at", at)
	reach = d.get("reach", reach)
	visited = d.get("visited", visited)
	sel = d.get("sel")
	var cur_floor := -1
	if at != null:
		for row in floors:
			for n in row:
				if int(n.id) == int(at): cur_floor = int(n.floor)
	for id in badges:
		var b: Sprite3D = badges[id]
		var r := _has(reach, id)
		var past := _has(visited, id) or (_floor_of(id) <= cur_floor and not r)
		b.texture = Icons.badge(types[id], 128, r)
		b.modulate = Color(1, 1, 1, 0.45) if past and not r else Color.WHITE
		b.pixel_size = (1.55 if r else 1.25) / 128.0
		if types[id] == "boss": b.pixel_size = 2.0 / 128.0
		elif types[id] == "midboss": b.pixel_size = 1.75 / 128.0
	if _ring:
		_ring.visible = sel != null and pos.has(int(sel))
		if _ring.visible: _ring.position = pos[int(sel)] + Vector3(0, 0.08, 0)
	_place_warband()
	_build_chevrons()

func _floor_of(id) -> int:
	for row in floors:
		for n in row:
			if int(n.id) == int(id): return int(n.floor)
	return -1

static func _has(arr: Array, id) -> bool:
	for v in arr:
		if int(v) == int(id): return true
	return false

func _curve(a: Vector3, b: Vector3, key: String) -> PackedVector3Array:
	var h := _hash(key)
	var mid := (a + b) / 2
	var d := b - a
	var side := Vector3(d.z, 0, -d.x).normalized()
	var ctrl := mid + side * (((absi(h) % 100) / 100.0 - 0.5) * 1.6)
	var out := PackedVector3Array()
	var n := 16
	for i in n + 1:
		var t := float(i) / n
		var p := a.lerp(ctrl, t).lerp(ctrl.lerp(b, t), t)
		p.y = height(p.x, p.z) + 0.04
		out.append(p)
	return out

func _build_roads() -> void:
	for n in floors[0]:
		roads["-1>%d" % int(n.id)] = _curve(camp, pos[int(n.id)], "c%d" % int(n.id))
	for row in floors:
		for n in row:
			for m in n.next:
				roads["%d>%d" % [int(n.id), int(m)]] = _curve(pos[int(n.id)], pos[int(m)], "%d>%d" % [int(n.id), int(m)])
	var walked := {}
	for i in visited.size():
		var a := -1 if i == 0 else int(visited[i - 1])
		walked["%d>%d" % [a, int(visited[i])]] = true
	var dirt := Kit.paint_tex("#c99a63", "dirt")
	for key in roads:
		var pts: PackedVector3Array = roads[key]
		for p in pts: _road_pts.append(p)
		var w: bool = walked.has(key)
		var u := clampf(-pts[0].z / maxf(1.0, -top_z), 0, 1)
		var base := Color(_land_road(u))
		_ribbon(pts, 0.46, base.darkened(0.45), 0.0, null)
		_ribbon(pts, 0.33, base.lightened(0.08) if not w else Color("#f0c56a"), 0.012, null)
		if w:
			var K := Kit.new(1)
			for i in range(1, pts.size() - 1, 2):
				K.add(Kit.ball(0.07, 6, 4), "#e3b24f", "metal", pts[i] + Vector3(0, 0.03, 0))
			var mi := MeshInstance3D.new(); mi.mesh = K.bake(); add_child(mi)

func _land_road(u: float) -> String:
	return LAND[0].road if u < 0.5 else (LAND[1].road if u < 0.8 else LAND[2].road)

func _ribbon(pts: PackedVector3Array, hw: float, col: Color, lift: float, tex) -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var along := 0.0
	var prev := pts[0]
	var L := []
	var R := []
	var V := []
	for i in pts.size():
		var p := pts[i]
		var t := (pts[mini(i + 1, pts.size() - 1)] - pts[maxi(i - 1, 0)]).normalized()
		var s := Vector3(t.z, 0, -t.x).normalized() * hw
		along += p.distance_to(prev); prev = p
		L.append(p - s + Vector3(0, lift, 0)); R.append(p + s + Vector3(0, lift, 0)); V.append(along * 0.5)
	for i in pts.size() - 1:
		var q := [[L[i], 0.0, V[i]], [R[i], 1.0, V[i]], [L[i + 1], 0.0, V[i + 1]], [R[i], 1.0, V[i]], [R[i + 1], 1.0, V[i + 1]], [L[i + 1], 0.0, V[i + 1]]]
		for v in [0, 2, 1, 3, 5, 4]:
			st.set_color(col)
			st.set_normal(Vector3.UP)
			st.set_uv(Vector2(q[v][1], q[v][2]))
			st.add_vertex(q[v][0])
	var mi := MeshInstance3D.new()
	mi.mesh = st.commit()
	var m := StandardMaterial3D.new()
	m.vertex_color_use_as_albedo = true
	m.vertex_color_is_srgb = true
	if tex: m.albedo_texture = tex
	m.roughness = 1.0
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	mi.material_override = m
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)

func _build_ground() -> void:
	var z0 := camp.z + 7.0
	var z1 := top_z - 9.0
	var step := 0.55
	var nx := int(BOARDW / step) + 1
	var nz := int((z0 - z1) / step) + 1
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var noise := FastNoiseLite.new(); noise.seed = 7; noise.frequency = 0.08
	var verts := []
	for j in nz:
		var row := []
		for i in nx:
			var x := -BOARDW / 2 + i * step
			var z := z0 - j * step
			var y := height(x, z)
			var u := clampf(-z / maxf(1.0, -top_z), -0.1, 1.05)
			var nv := noise.get_noise_2d(x, z)
			row.append([Vector3(x, y, z), _land_col(u, nv)])
		verts.append(row)
	for j in nz - 1:
		for i in nx - 1:
			var a = verts[j][i]; var b = verts[j][i + 1]; var c = verts[j + 1][i]; var dd = verts[j + 1][i + 1]
			for v in [a, c, b, b, c, dd]:
				st.set_color(v[1]); st.set_uv(Vector2(v[0].x, v[0].z) * 0.25); st.add_vertex(v[0])
	st.generate_normals()
	var mi := MeshInstance3D.new()
	mi.mesh = st.commit()
	var m := StandardMaterial3D.new()
	m.vertex_color_use_as_albedo = true
	m.vertex_color_is_srgb = true
	var nt := NoiseTexture2D.new(); nt.seamless = true; nt.width = 256; nt.height = 256
	var fn := FastNoiseLite.new(); fn.frequency = 0.04; fn.fractal_octaves = 4
	nt.noise = fn
	var grad := Gradient.new(); grad.set_color(0, Color(0.62, 0.62, 0.6)); grad.set_color(1, Color(0.95, 0.95, 0.92))
	nt.color_ramp = grad
	m.albedo_texture = nt
	m.uv1_scale = Vector3(1.5, 1.5, 1)
	m.albedo_color = Color(0.78, 0.75, 0.68)
	m.roughness = 1.0
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	mi.material_override = m
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)
	# the board's cut edge and the dark table it sits on
	var K := Kit.new(2)
	var Lz := z0 - z1
	var cz := (z0 + z1) / 2
	K.add(Kit.box(BOARDW + 0.4, 1.6, Lz + 0.4), "#6a4428", "wood", Vector3(0, -1.75, cz), Vector3.ZERO, Vector3.ONE, Vector2(4, 12))
	K.add(Kit.box(BOARDW + 0.9, 0.2, Lz + 0.9), "#e3b24f", "metal", Vector3(0, -2.45, cz))
	K.add(Kit.box(BOARDW * 4, 0.4, Lz + 80), "#231c26", "wood", Vector3(0, -2.8, cz), Vector3.ZERO, Vector3.ONE, Vector2(10, 20))
	var em := MeshInstance3D.new(); em.mesh = K.bake(); add_child(em)

func _land_col(u: float, n: float) -> Color:
	var a := 0 if u < LAND[1].at else (1 if u < LAND[2].at else 2)
	var b := mini(2, a + 1)
	var span: float = 1.0 if a == 2 else (LAND[b].at - LAND[a].at)
	var w: float = 0.0 if a == 2 else smoothstep(LAND[b].at - span * 0.25, LAND[b].at + 0.04, u)
	var k := 1 if n > 0.25 else (2 if n < -0.25 else 0)
	var c := Color(LAND[a].g[k])
	if w > 0: c = c.lerp(Color(LAND[b].g[k]), w)
	return c

# the little camp at each stop, all baked together, and a badge over it
func _build_stops() -> void:
	var K := Kit.new(9)
	var bf: Node3D = stage._bf
	for row in floors:
		for n in row:
			var id := int(n.id)
			var p: Vector3 = pos[id]
			var tp: String = types[id]
			var en = n.get("enemy")
			var fcol := "#9c2f26"
			if en != null and en.get("factions") != null and en.factions.size():
				fcol = Minis.hexs(Pal.FCOL.get(en.factions[0], Color("#9c2f26")))
			K.add(Kit.cyl(1.05, 1.15, 0.1, 16), "#b9aa8f", "cobble", p + Vector3(0, 0.03, 0), Vector3.ZERO, Vector3.ONE, Vector2(3, 3))
			K.push(p + Vector3(0, 0.08, 0), Vector3(0, (_hash(id) % 60) / 10.0, 0))
			match tp:
				"battle", "echo":
					K.push(Vector3(-0.35, 0, -0.2), Vector3.ZERO, Vector3.ONE * 0.42); bf.tent(K, "#2f6f78" if tp == "echo" else fcol); K.pop()
					K.push(Vector3(0.55, 0, 0.25), Vector3.ZERO, Vector3.ONE * 0.36); bf.banner(K, "#4fb3b8" if tp == "echo" else fcol); K.pop()
				"elite":
					K.push(Vector3(-0.4, 0, -0.15), Vector3.ZERO, Vector3.ONE * 0.5); bf.tent(K, "#4d2346"); K.pop()
					K.push(Vector3(0.5, 0, 0.35), Vector3.ZERO, Vector3.ONE * 0.32); bf.tent(K, fcol); K.pop()
					K.push(Vector3(0.6, 0, -0.5), Vector3.ZERO, Vector3.ONE * 0.42); bf.banner(K, "#4d2346"); K.pop()
				"boss":
					K.push(Vector3(0, 0, -0.2), Vector3.ZERO, Vector3.ONE * 0.36); bf.tower(K, {"main": "#5a1a1e", "trim": "#2e1114", "glow": "#ff6a3a"}); K.pop()
					for sx in [-1, 1]:
						K.add(Kit.cone(0.5, 2.6, 5), "#4a3a3a", "stone", Vector3(sx * 1.6, 1.2, 0.2), Vector3(0, 0, sx * 0.15))
						K.add(Kit.cone(0.35, 1.6, 5), "#3a2e30", "stone", Vector3(sx * 2.2, 0.7, -0.6))
				"midboss":
					# The Iron Regent's keep: a dark tower between two walls with spiked crenels, iron banners
					K.push(Vector3(0, 0, -0.15), Vector3.ZERO, Vector3.ONE * 0.3); bf.tower(K, {"main": "#4a3036", "trim": "#2a1a1e", "glow": "#ffb04a"}); K.pop()
					for sx in [-1, 1]:
						K.add(Kit.box(0.9, 0.7, 0.3), "#6a5f60", "stone", Vector3(sx * 0.95, 0.35, 0.15))
						for i in 3: K.add(Kit.box(0.18, 0.2, 0.32), "#5a5052", "stone", Vector3(sx * (0.62 + i * 0.3), 0.8, 0.15))
					K.push(Vector3(0.95, 0, 0.6), Vector3.ZERO, Vector3.ONE * 0.38); bf.banner(K, "#7A2836"); K.pop()
					K.push(Vector3(-0.95, 0, 0.6), Vector3.ZERO, Vector3.ONE * 0.38); bf.banner(K, "#7A2836"); K.pop()
				"camp":
					# the Vigil Fire: a tent, logs round a fire
					K.push(Vector3(-0.45, 0, -0.3), Vector3.ZERO, Vector3.ONE * 0.45); bf.tent(K, "#3F7A4E"); K.pop()
					for i in 4:
						var a := i / 4.0 * TAU + 0.4
						K.add(Kit.cyl(0.07, 0.07, 0.5, 6), "#6a4428", "bark", Vector3(0.5 + cos(a) * 0.32, 0.07, 0.35 + sin(a) * 0.32), Vector3(PI / 2, a, 0))
					K.add(Kit.ball(0.16, 6, 4), "#ff7a2a", "glow", Vector3(0.5, 0.2, 0.35), Vector3.ZERO, Vector3(1, 1.4, 1))
				"shop":
					for sx in [-1, 1]:
						for sz in [-1, 1]:
							K.add(Kit.cyl(0.04, 0.05, 1.1, 5), "#6a4428", "wood", Vector3(sx * 0.6, 0.55, sz * 0.35))
					K.add(Kit.box(1.3, 0.35, 0.75), "#a5713f", "wood", Vector3(0, 0.25, 0))
					for i in 4:
						K.add(Kit.box(0.33, 0.04, 0.95), "#c8473b" if i % 2 == 0 else "#f1e6cf", "cloth", Vector3(-0.5 + i * 0.33, 1.15, 0), Vector3(0.25, 0, 0))
					K.push(Vector3(0.8, 0, 0.5), Vector3.ZERO, Vector3.ONE * 0.8); bf.barrel(K); K.pop()
				"event":
					for i in 5:
						var a := i / 5.0 * TAU
						K.add(Kit.box(0.24, 0.8 + (i % 2) * 0.3, 0.16), "#bdb09a", "stone", Vector3(sin(a) * 0.75, 0.4, cos(a) * 0.6), Vector3(0, a, 0))
					K.add(Kit.ball(0.16, 6, 4), "#b9a4e6", "glow", Vector3(0, 0.5, 0))
				"upgrade":
					K.add(Kit.cyl(0.25, 0.3, 0.35, 8), "#6e4a2e", "bark", Vector3(0, 0.17, 0))
					K.add(Kit.box(0.6, 0.15, 0.22), "#3a3440", "metal", Vector3(0, 0.42, 0))
					K.add(Kit.cone(0.1, 0.28, 4), "#3a3440", "metal", Vector3(0.42, 0.44, 0), Vector3(0, 0, -PI / 2), Vector3(1, 1, 0.6))
					K.add(Kit.box(0.7, 0.5, 0.6), "#8f8372", "stone", Vector3(-0.6, 0.25, -0.4))
					K.add(Kit.ball(0.2, 6, 4), "#ff7a2a", "glow", Vector3(-0.6, 0.52, -0.35), Vector3.ZERO, Vector3(1.2, 0.4, 1))
			K.pop()
			var b := Sprite3D.new()
			b.billboard = BaseMaterial3D.BILLBOARD_ENABLED
			b.no_depth_test = true
			b.render_priority = 10
			b.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
			b.position = p + Vector3(0, {"boss": 4.4, "midboss": 3.2}.get(tp, 2.3), 0)
			b.shaded = false
			b.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			add_child(b)
			badges[id] = b
			b.set_meta("y0", b.position.y)
			if tp == "echo":
				var ring := MeshInstance3D.new(); ring.mesh = Kit.torus(1.25, 0.06, 28)
				var rm := StandardMaterial3D.new(); rm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; rm.albedo_color = Pal.TEAL
				ring.material_override = rm; ring.position = p + Vector3(0, 0.1, 0); add_child(ring)
	# your camp, below the first floor
	K.push(camp + Vector3(0, 0, 0.4))
	K.add(Kit.cyl(1.5, 1.6, 0.1, 16), "#b9aa8f", "cobble", Vector3(0, 0.03, 0))
	K.push(Vector3(-0.8, 0.05, -0.1), Vector3(0, 0.5, 0), Vector3.ONE * 0.45); bf.tent(K, "#3d6fd6"); K.pop()
	K.push(Vector3(0.9, 0.05, 0.2), Vector3(0, -0.4, 0), Vector3.ONE * 0.4); bf.tent(K, "#f1e6cf"); K.pop()
	K.push(Vector3(0.1, 0.05, 0.9), Vector3.ZERO, Vector3.ONE * 0.5); bf.fire(K); K.pop()
	K.pop()
	var mi := MeshInstance3D.new(); mi.mesh = K.bake(); add_child(mi)
	stage._flames(camp + Vector3(0.1, 0.2, 1.3), 0.6)

func _build_plaques() -> void:
	var K := Kit.new(4)
	for f in F:
		var z := -f * MAPS
		var x := -BOARDW / 2 + 1.0
		var y := height(x, z)
		K.add(Kit.box(1.1, 0.25, 0.9), "#8f8372", "stone", Vector3(x, y + 0.12, z))
		K.add(Kit.box(1.18, 0.08, 0.98), "#e3b24f", "metal", Vector3(x, y + 0.02, z))
		var l := Label3D.new()
		l.text = str(f + 1)
		l.font = Theme_.font("display_black")
		l.font_size = 120
		l.pixel_size = 0.005
		l.modulate = Color("#fff0c0")
		l.outline_modulate = Color("#3a2208")
		l.outline_size = 18
		l.position = Vector3(x, y + 0.27, z)
		l.rotation = Vector3(-PI / 2 + 0.25, 0, 0)
		l.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(l)
	var mi := MeshInstance3D.new(); mi.mesh = K.bake(); add_child(mi)

func _near_road(x: float, z: float, d: float) -> bool:
	for p in _road_pts:
		if absf(p.x - x) < d and absf(p.z - z) < d: return true
	for id in pos:
		var p: Vector3 = pos[id]
		if absf(p.x - x) < 1.6 and absf(p.z - z) < 1.6: return true
	return absf(camp.x - x) < 2.4 and absf(camp.z - z) < 2.4

func _build_dressing() -> void:
	var K := Kit.new(21)
	var r := Kit.rng(5)
	var bf: Node3D = stage._bf
	var n := int(18 + F * 9)
	var placed := 0
	var tries := 0
	while placed < n and tries < n * 25:
		tries += 1
		var x: float = (r.call() - 0.5) * (BOARDW - 0.8)
		var z: float = camp.z + 5.0 - r.call() * (camp.z + 5.0 - top_z + 6.0)
		if _near_road(x, z, 0.9): continue
		placed += 1
		var u := clampf(-z / maxf(1.0, -top_z), 0, 1)
		var y := height(x, z)
		K.push(Vector3(x, y, z), Vector3(0, r.call() * TAU, 0), Vector3.ONE * (0.55 + r.call() * 0.3))
		if u > 0.8:
			_dead_tree(K, r)
		elif u > 0.5:
			_round_tree(K, r, ["#c98a3a", "#b5662c", "#d9a441", "#8d8a3c"][int(r.call() * 4)])
		else:
			var k: float = r.call()
			if k < 0.4: bf.pine(K)
			elif k < 0.75: bf.round_tree(K)
			elif k < 0.85: bf.birch(K)
			else: bf.bush(K)
		K.pop()
	for i in int(F * 3):
		var x: float = (r.call() - 0.5) * (BOARDW - 1)
		var z: float = camp.z - r.call() * (camp.z - top_z)
		if _near_road(x, z, 0.6): continue
		K.push(Vector3(x, height(x, z), z), Vector3(0, r.call() * TAU, 0), Vector3.ONE * 0.6)
		if r.call() < 0.5: bf.rocks(K)
		else: bf.flowers(K)
		K.pop()
	var mi := MeshInstance3D.new(); mi.mesh = K.bake(); add_child(mi)

func _round_tree(K, r: Callable, hex: String) -> void:
	K.add(Kit.cyl(0.13, 0.19, 0.9, 6), "#6e4a2e", "bark", Vector3(0, 0.45, 0))
	K.add(K.lumpy(0.78, 0.14, 1, true), hex, "leaf", Vector3(0, 1.45, 0))
	K.add(K.lumpy(0.5, 0.14, 1, true), Color(hex).darkened(0.15).to_html(false), "leaf", Vector3(0.42, 1.2, 0.2))

func _dead_tree(K, r: Callable) -> void:
	K.add(Kit.cyl(0.1, 0.2, 1.6, 5), "#3b2e2c", "wood", Vector3(0, 0.8, 0))
	for i in 3:
		var a: float = i * 2.1 + r.call()
		K.seg(Vector3(0, 1.0 + i * 0.25, 0), Vector3(cos(a) * 0.6, 1.5 + i * 0.25, sin(a) * 0.6), 0.05, "#3b2e2c", "wood", 4)

func _build_warband() -> void:
	warband = Node3D.new()
	add_child(warband)
	var K := Kit.new(3)
	for j in 3:
		var off: Vector3 = [Vector3(0, 0, 0), Vector3(-0.35, 0, 0.3), Vector3(0.35, 0, 0.3)][j]
		K.add(Kit.capsule(0.13, 0.22, 7), "#3d6fd6", "cloth", off + Vector3(0, 0.3, 0))
		K.add(Kit.ball(0.12, 8, 6), "#e9b48f", "cloth", off + Vector3(0, 0.62, 0))
		K.add(Kit.cone(0.13, 0.15, 8), "#b9c1c9", "metal", off + Vector3(0, 0.74, 0))
	K.add(Kit.cyl(0.025, 0.03, 1.5, 5), "#6a4428", "wood", Vector3(0.12, 0.75, 0))
	K.add(Kit.box(0.42, 0.55, 0.03), "#3d6fd6", "cloth", Vector3(0.34, 1.2, 0))
	K.add(Kit.box(0.42, 0.04, 0.035), "#e3b24f", "cloth", Vector3(0.34, 1.46, 0.002))
	var mi := MeshInstance3D.new(); mi.mesh = K.bake(); warband.add_child(mi)
	warband.scale = Vector3.ONE * 1.25

func _place_warband() -> void:
	if warband == null or _travel != null: return
	var p: Vector3 = camp + Vector3(0.8, 0, -0.9) if at == null else pos[int(at)] + Vector3(0.9, 0, 0.7)
	p.y = height(p.x, p.z) + 0.05
	warband.position = p

func _build_chevrons() -> void:
	for c in _chev:
		if is_instance_valid(c[0]): c[0].queue_free()
	_chev.clear()
	var from := -1 if at == null else int(at)
	var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.albedo_color = Color("#ffcf5a")
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	for id in reach:
		var key := "%d>%d" % [from, int(id)]
		if not roads.has(key): continue
		for k in 4:
			var c := MeshInstance3D.new()
			c.mesh = Kit.cone(0.13, 0.26, 3)
			c.material_override = m
			c.scale = Vector3(1, 1, 0.25)
			add_child(c)
			_chev.append([c, roads[key], k / 4.0])

func _along(pts: PackedVector3Array, t: float) -> Array:
	var f := clampf(t, 0, 1) * (pts.size() - 1)
	var i := mini(int(f), pts.size() - 2)
	var p := pts[i].lerp(pts[i + 1], f - i)
	return [p, (pts[i + 1] - pts[i]).normalized()]

func tick(dt: float, still: bool) -> void:
	_t += dt
	focus_z = lerpf(focus_z, target_z, 1.0 - exp(-dt * 6.0))
	var cam: Camera3D = stage.camera
	var vp := get_viewport().get_visible_rect().size
	var asp := vp.x / maxf(1.0, vp.y)
	var k := maxf(1.0, 1.25 / asp)
	var d := 23.0 * k
	var el := deg_to_rad(52.0)
	var az := 0.0 if still else sin(_t * 0.2) * 0.03
	var tgt := Vector3(0, 0, focus_z)
	cam.position = tgt + Vector3(sin(az) * cos(el), sin(el), cos(az) * cos(el)) * d
	cam.look_at(tgt)
	for c in _chev:
		var a := _along(c[1], fmod(c[2] + (0.0 if still else _t * 0.35), 1.0))
		c[0].position = a[0] + Vector3(0, 0.08, 0)
		var dir: Vector3 = a[1]
		c[0].basis = Basis.looking_at(Vector3(dir.x, 0, dir.z).normalized(), Vector3.UP) * Basis.from_euler(Vector3(-PI / 2, 0, 0))
	for id in reach:
		if badges.has(int(id)):
			var b: Sprite3D = badges[int(id)]
			b.position.y = b.get_meta("y0") + (0.0 if still else sin(_t * 2.6 + int(id)) * 0.12)
	if _ring and _ring.visible and not still:
		_ring.rotation.y = _t * 1.2
	if _travel != null:
		_travel.t += dt
		var p: float = minf(1.0, _travel.t / _travel.dur)
		var a := _along(_travel.pts, p * p * (3 - 2 * p))
		warband.position = a[0] + Vector3(0, absf(sin(_travel.t * 10)) * 0.06, 0)
		var dir: Vector3 = a[1]
		if Vector2(dir.x, dir.z).length() > 0.01:
			warband.rotation.y = atan2(dir.x, dir.z)
		target_z = warband.position.z - 2.0
		if p >= 1.0:
			var done: Callable = _travel.done
			_travel = null
			done.call()

# scrolling the board (drag, wheel, right stick): dz in world units, + toward your camp
func scroll(dz: float) -> void:
	target_z = clampf(target_z + dz, top_z - 1.0, camp.z - 1.0)

func focus_on(id) -> void:
	if id != null and pos.has(int(id)):
		target_z = clampf(pos[int(id)].z - 1.0, top_z - 1.0, camp.z - 1.0)

# where a stop is on screen, for the button laid over it; null when it is off screen
func screen_pos(id):
	var p: Vector3 = (pos[int(id)] if id != -1 else camp) + Vector3(0, 1.4, 0)
	var cam: Camera3D = stage.camera
	if cam.is_position_behind(p): return null
	return cam.unproject_position(p)

func node_ids() -> Array:
	return pos.keys()

# walk the warband along the road to a stop, then call done; false when there's nothing to animate
func travel(id, done: Callable, still := false) -> bool:
	var from := -1 if at == null else int(at)
	var key := "%d>%d" % [from, int(id)]
	if still or not roads.has(key):
		return false
	var pts: PackedVector3Array = roads[key].duplicate()
	pts.insert(0, warband.position)
	_travel = {"pts": pts, "t": 0.0, "dur": 1.7, "done": done}
	return true
