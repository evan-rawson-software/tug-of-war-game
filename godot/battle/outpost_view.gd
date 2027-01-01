# The Outpost on the lane (sim/outpost.gd): the ground where it is won, across the whole lane, and beside it a lookout with the flag of whoever
# holds it. The ground is edged in its holder's colour, chalk while it is nobody's, and fills from the middle in the colour of whoever is taking it.
# As it changes hands the flag goes down and the other side's comes up. The lookout and the flag are models (tools/blender/ink/stage_elite.py).
extends Node3D

const L := preload("res://godot/battle/battle_lane.gd")
const BM := preload("res://godot/battle_ui/building_models.gd")
const Props := preload("res://godot/ui/stage/props.gd")
const GROUND := preload("res://godot/battle/lands/ink/outpost.gdshader")
const CHALK := Color("#f3ead2")
const POLE := 8.32           # where the flag hangs from the lookout's pole, 0.62 behind its middle
const SWAP := 0.9            # seconds for one flag to go down and the next to come up

signal taken(team: int, at: Vector3)   # it changes hands, as its flag goes down: whose it is now, and where it stands

var field
var _ground: ShaderMaterial
var _flags: Array = []       # nobody's, yours, theirs
var _foe                     # the enemy's colour the flags were made for
var _team := -1
var _t := SWAP               # since it changed hands
var _was := -1
var _fill := 0.0
var _time := 0.0

# st: the battle; f: the battlefield it stands on, laid out for it
func lay(st: Dictionary, f) -> void:
	field = f; _foe = field.teams[1]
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
	var tower := Props.put(self, "elite", "lookout", Vector3(0, 0, -hw - 1.6))
	for o in [{"cloth": Color("#efe3c8")}, {"team": 0}, {"team": Props.Ink.team_no(1, _foe == BM.SAFE_FOE)}]:
		var n := Props.put(tower, "elite", "flag", Vector3.ZERO, 0.0, 1.0, o); n.visible = false
		_flags.append(n)
	_team = st.outpost.team; _was = _team; _t = SWAP
	_show()

func _show() -> void:
	var k := clampf(_t / SWAP, 0.0, 1.0)
	var up := (k - 0.5) * 2.0
	for i in 3:
		var n: MeshInstance3D = _flags[i]
		n.visible = i == (_was if k < 0.5 else _team) + 1
		n.position = Vector3(0, lerpf(4.9, POLE, smoothstep(0.0, 1.0, absf(up))), -0.62)

func _col(team: int) -> Color: return CHALK if team < 0 else Color(field.teams[team])

func tick(st: Dictionary, dt: float) -> void:
	if _ground == null or not st.has("outpost"): return
	if field.teams[1] != _foe: lay(st, field)   # colourblind-safe colours switched on or off
	_time += dt
	var o: Dictionary = st.outpost
	if o.team != _team: _was = _team; _team = o.team; _t = 0.0; _fill = 0.0; taken.emit(_team, global_position)
	if _t < SWAP: _t = minf(SWAP, _t + dt); _show()
	for n in _flags: n.rotation.y = sin(_time * 1.7) * 0.10
	var share := clampf(o.t / float(st.twists.outpost.take), 0.0, 1.0)
	_fill = move_toward(_fill, share, dt * 1.6)
	_ground.set_shader_parameter("owner_col", _col(_team))
	_ground.set_shader_parameter("owned", 0.0 if _team < 0 else 1.0)
	_ground.set_shader_parameter("taker_col", _col(o.by))
	_ground.set_shader_parameter("fill", _fill if o.by >= 0 else 0.0)
	_ground.set_shader_parameter("flash", (1.0 - _t / SWAP) * (0.4 if field.calm else 1.0))
