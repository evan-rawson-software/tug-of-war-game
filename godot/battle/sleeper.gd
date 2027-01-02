# The Sleeping Giant while he sleeps (Sim.wakeGiant): he lies across the lane on his back and snores, and flinches as he is struck. Awake he
# is a unit like any other (battle_units.gd), but for his first two seconds, in which he gets up out of this very pose: stir() and rising().
# His clips sleep, flinch and wake are in tools/blender/ink/moves/sleeping_giant.py. Looks only: it reads the battle and never changes it.
extends Node3D

const L := preload("res://godot/battle/battle_lane.gd")
const Ink := preload("res://godot/ink/ink.gd")
const TEAM_WIDER := 0.5      # how much longer he is for every lane's width more that a team's lane has
const AWAY := 1.08            # his middle lies this far behind the spot he gets up on (metres of the model; AWAY in his moves)
const TURN := [0.52, 0.94]    # the part of getting up in which he steps round to face the other side

var units
var fx
var _k = null                 # his Kind
var _node: Node3D
var _ap: AnimationPlayer
var _g := {}                  # st.giant
var _t := 0.0
var _had := 0.0               # the damage he had at the last look
var _calm := 0.0              # how long till he flinches again
var _z := []                  # the Zs over him
var _s := 1.0

func _init(u, f) -> void: units = u; fx = f

func _gone() -> void:
	if _node: _node.queue_free(); _node = null
	for z in _z: z.queue_free()
	_z.clear()

func show_battle(st: Dictionary) -> void:
	_g = {}; _gone()
	if not st.has("giant") or not st.giant.asleep: return
	_g = st.giant
	_k = units.kind("sleeping_giant")
	_node = units._make(_k); add_child(_node)
	Ink.dress(units._mesh_of(_node), _k.ink, -1)
	_s = size(_k, st)
	_had = _g.dealt[0] + _g.dealt[1]
	_node.transform = lying(_g.pos, _s)
	_ap = _node.find_child("AnimationPlayer", true, false)
	_ap.get_animation("sleep").loop_mode = Animation.LOOP_LINEAR
	_ap.play("sleep"); _ap.advance(0.0)
	for i in 3:
		var z := Label3D.new(); z.text = "Z"; z.billboard = BaseMaterial3D.BILLBOARD_ENABLED; z.font_size = 96; z.outline_size = 26; z.pixel_size = 0.011
		z.modulate = Color("#fff4d0"); z.outline_modulate = Color("#241d2c"); z.no_depth_test = true
		add_child(z); _z.append(z)

static func size(k, st: Dictionary) -> float:
	return k.scale * (1.0 + TEAM_WIDER * (float(st.laneHalf) / L.LANE_HALF - 1.0))

# how much bigger he is on a team's lane once he is up, so that he doesn't shrink to a child of himself as he rises
static func awake(st: Dictionary) -> float: return 1.0 + 0.35 * TEAM_WIDER * (float(st.laneHalf) / L.LANE_HALF - 1.0)

# across the lane, his head at the far side
static func lying(pos: float, s: float) -> Transform3D:
	return Transform3D(Basis.from_scale(Vector3.ONE * s), Vector3(L.wx(pos), 0.0, AWAY * s))

# how he gets up, in the time the rules give him: left is what remains of it. was: the clip he slept in, and where in it (units.asleep)
static func stir(r, left: float, st: Dictionary, was: Array) -> void:
	var ap: AnimationPlayer = r.ap
	if r.anim != "wake":
		if was.size() and left > float(st.twists.giant.rise) - 0.25: ap.play(was[0]); ap.seek(was[1], true)
		ap.play("wake", 0.15)
	var to: float = _risen(left, st) * float(r.kind.clips.wake)
	var d := to - ap.current_animation_position
	if d >= 0.0 and d < 0.25: ap.advance(d)
	else: ap.seek(to, true)

static func _risen(left: float, st: Dictionary) -> float: return 1.0 - clampf(left / maxf(0.1, float(st.twists.giant.rise)), 0.0, 1.0)

# where he is while he does it: he comes from where he lay to his place and turns to the other side, and his side's colour runs into his cloth
static func rising(r, left: float, st: Dictionary) -> void:
	if left <= 0.0:
		if r.mi.has_meta("dye"):
			if r.mi.material_override == r.mi.get_meta("dye")[0]: r.mi.material_override = r.mi.get_meta("dye")[1]
			r.mi.remove_meta("dye")
		return
	Ink.hold(r.mi)
	var q := _risen(left, st)
	var k := smoothstep(TURN[0], TURN[1], q)
	var to: Transform3D = r.node.transform
	var one: float = to.basis.get_scale().y
	var s := lerpf(size(r.kind, st), one, smoothstep(0.1, 0.9, q))
	r.node.transform = Transform3D(Basis(Vector3.UP, r.yaw * k).scaled(Vector3.ONE * s), lying(r.u.pos, s).origin.lerp(to.origin, k))
	# (every unit in one look shares its material, so he gets a copy to dye; whatever dresses him anew meanwhile puts the shared one back on)
	var dye: Array = r.mi.get_meta("dye", [null, null])
	if r.mi.material_override != dye[0]:
		dye = [null, r.mi.material_override]
		var last: ShaderMaterial = null; var n: ShaderMaterial = dye[1]
		while n != null:
			var c: ShaderMaterial = n.duplicate()
			if last: last.next_pass = c
			else: dye[0] = c
			last = c; n = n.next_pass
		r.mi.material_override = dye[0]; r.mi.set_meta("dye", dye)
	_dye(dye[0], dye[1], smoothstep(0.12, 0.62, q))

static func _dye(m: ShaderMaterial, full: ShaderMaterial, k: float) -> void:
	while m != null:
		for i in 3:
			var c: String = ["team", "teamD", "teamK"][i]
			m.set_shader_parameter(c, Ink._v(Ink.NEUTRAL[i]).lerp(full.get_shader_parameter(c), k))
		m = m.next_pass

# where his bar hangs
func top() -> Vector3:
	return Vector3(L.wx(_g.pos), 1.72 * _s + 0.6, 0) if _g.size() else Vector3.ZERO

func update(st: Dictionary, rdt: float) -> void:
	if _node == null:
		if st.has("giant") and st.giant.asleep: show_battle(st)   # he fell, and is back to be won again
		if _node == null: return
	if not _g.asleep: _gone(); fx.heard.emit("giant_up", Vector3(L.wx(_g.pos), 0, 0)); return
	_t += rdt; _calm -= rdt
	var now: float = _g.dealt[0] + _g.dealt[1]
	if now > _had + _g.max * 0.004 and _calm <= 0.0:
		_calm = 0.95
		_ap.play("flinch", 0.06); _ap.seek(0.0, false)
	_had = now
	_ap.advance(rdt)
	if not _ap.is_playing() or _ap.current_animation == "": _ap.play("sleep", 0.12); _ap.advance(0.0)
	units.asleep = [_ap.current_animation, _ap.current_animation_position]
	var x := L.wx(_g.pos)
	units.shadows.add(Vector3(x, 0.034, -0.9 * _s), 2.5 * _s, Color(1, 1, 1, 0.85)); units.shadows.add(Vector3(x, 0.034, 0.6 * _s), 2.2 * _s, Color(1, 1, 1, 0.7))
	for i in _z.size():
		var q := fmod(_t / 4.0 + i / 3.0, 1.0)
		_z[i].position = Vector3(x + 0.5 + q * 0.9 + 0.2 * sin(q * 9.0), 1.45 * _s + q * 2.6, -1.35 * _s)
		_z[i].scale = Vector3.ONE * (0.6 + 1.0 * q); _z[i].modulate.a = sin(PI * q); _z[i].outline_modulate.a = sin(PI * q)
