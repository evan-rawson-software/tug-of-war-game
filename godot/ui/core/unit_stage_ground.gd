# The unit stage's ground in Ink Legend: a bare piece of the mountain path the battles are fought on (godot/battle/lands/ink/), its paving, washes and
# grass drawn with the battlefield's own brush. The stage is one picture with a tone curve of its own (ink.gd grade()), so these shaders undo that one.
extends "res://godot/battle/battle_field.gd"

const Draw := preload("res://godot/battle/lands/ink/kit.gd")
const SHEET := "res://godot/battle/lands/ink/ink.png"
const HALF := Vector2(30, 14)

# it is always the bare field
func _init() -> void: bare = true
func _build_road() -> void: pass

func _build_ground() -> void:
	var tex: Texture2D = load(SHEET)
	var pm := PlaneMesh.new(); pm.size = HALF * 2.0
	_add(pm, _mat("unit_stage_paper.gdshader", tex))
	var r := Kit.rng(77); var B := Draw.Brush.new(r)
	for i in 34:      # long dry washes along the lane
		var x0 := B.rnd(-HALF.x, HALF.x - 6.0); var z := B.rnd(-9.0, 9.0); var ln := B.rnd(5.0, 12.0)
		B.stroke(range(8).map(func(k): return Vector2(x0 + ln * k / 7.0, z + sin(k * 0.6 + i) * 0.25)), B.rnd(0.25, 0.7), Draw.ink(0.16, "#7d6c55"), 0.45, 0.3, 0.5)
	_paving(B, r)
	for i in 60:      # pebbles: a dark side and a light one
		var c := Vector2(B.rnd(-24, 24), B.rnd(-7, 7)); var s := B.rnd(0.05, 0.13); var a := B.rnd(0, TAU)
		var p := range(6).map(func(k): return c + Vector2.from_angle(a + k / 6.0 * TAU) * s * B.rnd(0.8, 1.2) * Vector2(1.3, 0.8))
		B.fill(p, Draw.ink(1.0, "#a89f92")); B.stroke(p + [p[0]], 0.016, Draw.ink(0.9), 0.0, 0.4); B.stroke([p[0] + Vector2(s, s * 0.8), p[0] + Vector2(s * 2.4, s * 1.0)], s * 0.4, Draw.ink(0.22, Draw.BROWN), 0.0, 0.3)
	var m := _add(B.mesh(), _mat("unit_stage_stroke.gdshader", tex)); m.position.y = 0.012; (m.material_override as ShaderMaterial).render_priority = -10
	_tufts(r)

func _mat(file: String, tex: Texture2D) -> ShaderMaterial:
	var m := ShaderMaterial.new(); m.shader = load("res://godot/ui/core/" + file); m.set_shader_parameter("tex", tex); return m
func _add(mesh: Mesh, mat: Material) -> MeshInstance3D:
	var mi := MeshInstance3D.new(); mi.mesh = mesh; mi.material_override = mat; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(mi); return mi

# patches of old paving, as on the lane: a unit that walks is seen to walk by them
func _paving(B: Draw.Brush, r: Callable) -> void:
	for i in range(-14, 14):
		for j in range(-5, 5):
			var c := Vector2((i + 0.5 * (j & 1) + B.rnd(-0.1, 0.1)) * 1.65, (j + 0.5 + B.rnd(-0.08, 0.08)) * 1.15)
			if sin(i * 0.9 + 1.3) + sin(j * 1.7 + i * 0.31) + B.rnd(-0.6, 0.6) < 0.35: continue
			var w := B.rnd(0.62, 0.76); var h := B.rnd(0.42, 0.52); var p := []
			for q in [[-1, -0.6], [-0.75, -1], [0.7, -1], [1, -0.65], [1, 0.6], [0.72, 1], [-0.7, 1], [-1, 0.62]]: p.append(c + Vector2(q[0] * w, q[1] * h) + Vector2(B.rnd(-0.05, 0.05), B.rnd(-0.05, 0.05)))
			B.fill(p, Draw.ink(0.55, "#e0cfa6" if r.call() < 0.6 else "#bfae87")); B.stroke(p + [p[0]], 0.022, Draw.ink(0.65, Draw.BROWN), 0.0, 0.5, 0.5)
			B.stroke([p[3], p[4], p[5], p[6]], 0.05, Draw.ink(0.8, Draw.BROWN), 0.0, 0.5)

func _tufts(r: Callable) -> void:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 46:
		var c := Vector3(lerpf(-25, 25, r.call()), 0, lerpf(-7.5, 7.5, r.call())); var col := Color("#17151d" if r.call() < 0.6 else "#8f7446"); var s: float = lerpf(0.35, 0.6, r.call())
		if absf(c.z) < 1.9: c.z = signf(c.z) * lerpf(1.9, 4.0, r.call())
		for k in 6:
			var a: float = lerpf(-1.0, 1.0, k / 5.0) + (r.call() - 0.5) * 0.3; var h: float = (0.6 + 0.5 * r.call() - 0.2 * absf(a)) * s; var b := c + Vector3(a * 0.10, 0, (r.call() - 0.5) * 0.2) * s; var t := b + Vector3(a * 0.55 * s, h, 0.05)
			for q in [b + Vector3(-0.04, 0, 0), t, b + Vector3(0.04, 0, 0)]: st.set_color(col); st.add_vertex(q)
	_add(st.commit(), _mat("unit_stage_grass.gdshader", null))
