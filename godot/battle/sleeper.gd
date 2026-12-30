# The Sleeping Giant while he sleeps (Sim.wakeGiant): he lies across the lane on his back, breathes, and flinches as he is struck. Awake he
# is a unit like any other (battle_units.gd), which gets up out of this very pose (rising). Looks only: it reads the battle and never changes it.
# His model is a stand-in, a Titan's, till he has one of his own.
extends Node3D

const L := preload("res://godot/battle/battle_lane.gd")
const Ink := preload("res://godot/ink/ink.gd")
const TEAM_WIDER := 0.45      # how much longer he is for every lane's width more that a team's lane has
const STONE := Color("#8f8a80")

var units
var fx
var _k = null                 # his Kind
var _node: Node3D
var _g := {}                  # st.giant
var _t := 0.0
var _hurt := 0.0              # a jolt, 1 as he is struck hard
var _had := 0.0               # the damage he had at the last look
var _z := []                  # the Zs over him
var _s := 1.0

func _init(u, f) -> void: units = u; fx = f

func show_battle(st: Dictionary) -> void:
	_g = {}
	if _node: _node.queue_free(); _node = null
	for z in _z: z.queue_free()
	_z.clear()
	if not st.has("giant") or not st.giant.asleep: return
	_g = st.giant
	_k = units.kind("sleeping_giant")
	_node = units._make(_k); add_child(_node)
	if _k.ink: Ink.dress(units._mesh_of(_node), _k.ink, -1)
	units._mesh_of(_node).set_instance_shader_parameter("team_col", Vector3(STONE.r, STONE.g, STONE.b))
	_s = size(_k, st)
	_had = _g.dealt[0] + _g.dealt[1]
	_node.transform = lying(_k, _g.pos, _s)
	for i in 3:
		var z := Label3D.new(); z.text = "Z"; z.billboard = BaseMaterial3D.BILLBOARD_ENABLED; z.font_size = 96; z.outline_size = 26; z.pixel_size = 0.011
		z.modulate = Color("#fff4d0"); z.outline_modulate = Color("#241d2c"); z.no_depth_test = true
		add_child(z); _z.append(z)

static func size(k, st: Dictionary) -> float:
	return k.scale * (1.0 + TEAM_WIDER * (float(st.laneHalf) / L.LANE_HALF - 1.0))

# on his back across the lane, his head at the far side
static func lying(k, pos: float, s: float) -> Transform3D:
	var b := Basis(Vector3.RIGHT, -PI / 2).scaled(Vector3.ONE * s)
	return Transform3D(b, Vector3(L.wx(pos), 0.42 * s, k.top * s * 0.5))

# how he gets up, as the rules give him time to: left is what remains of it. Slowly at first, and he sways as he stands
static func rising(r, left: float, st: Dictionary) -> Transform3D:
	var q := 1.0 - clampf(left / maxf(0.1, float(st.twists.giant.rise)), 0.0, 1.0)
	return lying(r.kind, r.u.pos, r.node.basis.get_scale().y).interpolate_with(r.node.transform, smoothstep(0.12, 0.9, q))

# where his bar hangs
func top() -> Vector3:
	return Vector3(L.wx(_g.pos), 3.0 * _s / 2.0 + 0.8, 0) if _g.size() else Vector3.ZERO

func update(st: Dictionary, rdt: float) -> void:
	if _node == null: return
	if not _g.asleep:
		_node.queue_free(); _node = null
		for z in _z: z.queue_free()
		_z.clear()
		return
	_t += rdt
	var now: float = _g.dealt[0] + _g.dealt[1]
	if now > _had + _g.max * 0.004 and _hurt < 0.3: _hurt = 1.0
	_had = now
	_hurt = maxf(0.0, _hurt - rdt * 3.0)
	var at := lying(_k, _g.pos, _s)
	var breath := 1.0 + 0.045 * sin(_t * 1.7)
	at.basis = at.basis * Basis.from_scale(Vector3(1, 1, breath)) * Basis(Vector3.UP, 0.05 * _hurt * sin(_t * 40.0))
	_node.transform = at
	var ap: AnimationPlayer = _node.find_child("AnimationPlayer", true, false)
	if ap.current_animation != "idle": ap.play("idle")
	ap.advance(rdt * 0.25)
	units.shadows.add(Vector3(L.wx(_g.pos), 0.034, 0), 5.0 * _s / 2.0, Color(1, 1, 1, 0.8))
	for i in _z.size():
		var q := fmod(_t / 3.2 + i / 3.0, 1.0)
		_z[i].position = Vector3(L.wx(_g.pos) + 0.5 + q * 0.9 + 0.2 * sin(q * 9.0), 1.6 * _s / 2.0 + q * 2.6, -_k.top * _s * 0.42)
		_z[i].scale = Vector3.ONE * (0.5 + 0.9 * q); _z[i].modulate.a = sin(PI * q); _z[i].outline_modulate.a = sin(PI * q)
