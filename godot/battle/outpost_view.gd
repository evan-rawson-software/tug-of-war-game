# The Outpost on the lane (sim/outpost.gd): the ground where it is won, across the whole lane, and beside it a lookout with the flag of whoever
# holds it. The ground is edged in its holder's colour, chalk while it is nobody's, and fills from the middle in the colour of whoever is taking it.
# As it changes hands the flag goes down and the other side's comes up. The lookout is a stand-in, put together from the battlefield's own
# shapes (lands/ink/kit.gd): docs/run-layer.md, The Outpost, says what models would replace it.
extends Node3D

const L := preload("res://godot/battle/battle_lane.gd")
const Draw := preload("res://godot/battle/lands/ink/kit.gd")
const Kit := preload("res://godot/battle/battle_kit.gd")
const GROUND := preload("res://godot/battle/lands/ink/outpost.gdshader")
const CHALK := Color("#f3ead2")
const POLE := 8.4            # how high the flag flies
const SWAP := 0.9            # seconds for one flag to go down and the next to come up

var field
var _ground: ShaderMaterial
var _flags: Array = []       # nobody's, yours, theirs
var _team := -1
var _t := SWAP               # since it changed hands
var _was := -1
var _fill := 0.0
var _time := 0.0

# st: the battle; f: the battlefield it stands on, laid out for it
func lay(st: Dictionary, f) -> void:
	field = f
	for c in get_children(): c.queue_free()
	_flags.clear()
	var x := L.wx(st.laneLen / 2)
	var hw: float = st.laneHalf * L.SZ
	position = Vector3(x, 0, 0)
	var pm := PlaneMesh.new(); pm.size = Vector2(float(st.twists.outpost.r) * 2 * L.SX, (hw + 0.7) * 2)
	_ground = f.shader_mat("outpost.gdshader", {"tex": f.png("ink.png"), "size": pm.size}); _ground.render_priority = -6
	var g := MeshInstance3D.new(); g.name = "Ground"; g.mesh = pm; g.material_override = _ground; g.position.y = 0.016
	g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(g)
	var K := Draw.Ink.new(Kit.rng(5))
	_lookout(K)
	var m := MeshInstance3D.new(); m.name = "Lookout"; m.mesh = K.mesh(); m.material_override = f.ink_mat()
	m.position = Vector3(0, 0, -hw - 1.5)
	add_child(m)
	for pal in [Draw.CREAM, Draw.YOURS, Draw.FOES]:
		var F := Draw.Ink.new(Kit.rng(9))
		_flag(F, pal)
		var n := MeshInstance3D.new(); n.mesh = F.mesh(); n.material_override = f.ink_mat(); n.visible = false; n.scale = Vector3.ONE * 1.5
		m.add_child(n); _flags.append(n)
	_team = st.outpost.team; _was = _team; _t = SWAP
	_show()

# a floor on four legs with a rail and a small roof on it, a ladder, sandbags at its foot, and the flag's pole through the middle
static func _lookout(K: Draw.Ink) -> void:
	for x in [-1.0, 1.0]: for z in [-1.0, 1.0]: K.beam(Vector3(x * 1.35, -0.4, z * 1.2), Vector3(x * 1.0, 3.3, z * 0.9), 0.17, 0.14, Draw.WOOD, 5, 0.2, 0.9)
	for z in [-1.0, 1.0]:
		K.beam(Vector3(-1.28, 0.3, z * 1.14), Vector3(1.08, 2.0, z * 1.0), 0.09, 0.09, Draw.IRON, 4)
		K.beam(Vector3(1.28, 0.3, z * 1.14), Vector3(-1.08, 2.0, z * 1.0), 0.09, 0.09, Draw.IRON, 4)
	Draw.box(K, Vector3(0, 2.1, 0), Vector3(2.9, 0.24, 2.6), Draw.WOOD, 0.05)
	for z in [-1.0, 1.0]:
		K.beam(Vector3(-1.35, 3.05, z * 1.15), Vector3(1.35, 3.05, z * 1.15), 0.10, 0.10, Draw.WOOD, 4)
		for x in [-1.2, -0.4, 0.4, 1.2]: K.beam(Vector3(x, 2.2, z * 1.15), Vector3(x, 3.2, z * 1.15), 0.08, 0.06, Draw.WOOD, 4)
	for x in [-1.0, 1.0]: K.beam(Vector3(x * 1.35, 3.05, -1.15), Vector3(x * 1.35, 3.05, 1.15), 0.10, 0.10, Draw.WOOD, 4)
	for sd in [-0.28, 0.28]: K.beam(Vector3(1.9 + sd * 0.1, -0.1, 1.5 + sd), Vector3(1.4, 2.4, 0.4 + sd), 0.07, 0.07, Draw.WOOD, 4)
	for k in 6: K.beam(Vector3(1.86 - k * 0.075, 0.25 + k * 0.36, 1.05 - k * 0.16), Vector3(1.86 - k * 0.075, 0.25 + k * 0.36, 1.65 - k * 0.16), 0.05, 0.05, Draw.WOOD, 4)
	for q in [[-1.9, 1.5], [-1.0, 1.75], [-0.1, 1.8], [-1.45, 1.6, 0.36], [-0.55, 1.75, 0.36]]:
		K.shard(Vector3(q[0], q[2] if q.size() > 2 else 0.0, q[1]), 0.52, 0.40, [[0.0, 0.82], [0.4, 1.0], [1.0, 0.7]], {"n": 6, "pal": Draw.STRAW, "jag": 0.03, "line": 0.0})
	K.tube([Vector3(0, 2.2, 0), Vector3(0.03, POLE * 0.6, 0), Vector3(0, POLE + 0.1, 0)], [0.11, 0.09, 0.06], Draw.IRON, 6, 0.0, 0.9)
	K.shard(Vector3(0, POLE + 0.35, 0), 0.17, 0.5, [[0.0, 0.1], [0.6, 1.0], [1.0, 0.3]], {"n": 4, "pal": Draw.STRAW})

# a broad flag flying from the pole's top (its own origin), with two tails and a dark bar beside the pole
static func _flag(K: Draw.Ink, pal: int) -> void:
	var h := 1.55; var prev := [Vector3(0.06, 0, 0), Vector3(0.06, -h, 0)]
	for k in 6:
		var t := (k + 1) / 6.0
		var bow := sin(t * 5.2) * 0.26 * t; var drop := t * t * 0.22
		var now := [Vector3(0.06 + t * 2.7, -drop, bow), Vector3(0.06 + t * 2.6, -h - drop * 0.6, bow * 1.2)]
		for s in [-1, 1]:
			var off := Vector3(0, 0, 0.03 * s)
			var d := Vector3(0, 0.2, s)
			K.quad([prev[0] + off, now[0] + off, now[1] + off, prev[1] + off], Vector3(0, 0, s), Draw.IRON if k == 0 else pal, [d, d, d, d], 0.0, 1.0)
			if k == 5:
				var mid: Vector3 = (now[0] + now[1]) / 2.0
				for q in [[now[0], mid], [mid, now[1]]]:
					var tip: Vector3 = (q[0] + q[1]) / 2.0 + Vector3(0.75, 0.0, bow * 0.4)
					K.quad([q[0] + off, tip + off + Vector3(0, 0.02, 0), tip + off, q[1] + off], Vector3(0, 0, s), pal, [d, d, d, d], 0.0, 1.0)
		prev = now

func _show() -> void:
	var k := clampf(_t / SWAP, 0.0, 1.0)
	var up := (k - 0.5) * 2.0
	for i in 3:
		var n: MeshInstance3D = _flags[i]
		n.visible = i == (_was if k < 0.5 else _team) + 1
		n.position = Vector3(0, lerpf(4.9, POLE - 0.1, smoothstep(0.0, 1.0, absf(up))), 0)

func _col(team: int) -> Color: return CHALK if team < 0 else Color(field.teams[team])

func tick(st: Dictionary, dt: float) -> void:
	if _ground == null or not st.has("outpost"): return
	_time += dt
	var o: Dictionary = st.outpost
	if o.team != _team: _was = _team; _team = o.team; _t = 0.0; _fill = 0.0
	if _t < SWAP: _t = minf(SWAP, _t + dt); _show()
	for n in _flags: n.rotation.y = sin(_time * 1.7) * 0.10
	var share := clampf(o.t / float(st.twists.outpost.take), 0.0, 1.0)
	_fill = move_toward(_fill, share, dt * 1.6)
	_ground.set_shader_parameter("owner_col", _col(_team))
	_ground.set_shader_parameter("owned", 0.0 if _team < 0 else 1.0)
	_ground.set_shader_parameter("taker_col", _col(o.by))
	_ground.set_shader_parameter("fill", _fill if o.by >= 0 else 0.0)
	_ground.set_shader_parameter("flash", (1.0 - _t / SWAP) * (0.4 if field.calm else 1.0))
