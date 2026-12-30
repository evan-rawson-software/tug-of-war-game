# The Siege Cart as you see it (the rules are in sim/cart.gd): a battering ram under a roof on four wheels, in the colour of the team that
# pushes it, and round it the ground on which units count. Drawn from st.cart and the 'ram' events in st.fx; it changes neither.
# The model (assets/ink/stage/elite.glb, docs/ink-legend.md) has a ram at both ends, so it never has to turn.
extends Node3D

const L := preload("res://godot/battle/battle_lane.gd")
const Props := preload("res://godot/ui/stage/props.gd")
const RING := preload("res://godot/battle/shaders/cart_ring.gdshader")
const IDLE := Color("#9a96a4")    # nobody pushes it
const TALL := 3.5                 # how high over the ground its counts stand
const WHEEL := 0.6
const SIZE := 1.12
const ROLL := 2.4                 # its creak comes again after so many seconds under way
const WRECK := 2.6                # how long what is left of it lies there

var fx                            # battle_fx.gd
var way := L.Way.new()
var on := false                   # there is one
var x := 0.0                      # where it is drawn, in the world
var col := IDLE
var _body: Node3D; var _wheels: Array[MeshInstance3D] = []; var _log: MeshInstance3D; var _wreck: MeshInstance3D
var _cloth: Array[ShaderMaterial] = []; var _torn: Array[ShaderMaterial] = []     # the cart's, and the wreck's
var _dyed := Color.BLACK
var _ring: MeshInstance3D
var _mat: ShaderMaterial
var _turn := 0.0
var _show := 0.0                  # 0..1: it fades in where the next one starts
var _dust := 0.0
var _go := 0.0
var _run := 0.0
var _key := []
var _creak := 0.0
var _lies := 0.0                  # seconds the wreck still lies there
var _swing := 0.0

func setup() -> void:
	_body = Node3D.new(); _body.name = "Body"; add_child(_body)
	_part(_body, "cart", Vector3.ZERO, _cloth); _log = _part(_body, "ram", Vector3.ZERO, _cloth)
	for sx in [-1.12, 1.12]: for sz in [-0.98, 0.98]: _wheels.append(_part(_body, "wheel", Vector3(sx, WHEEL, sz), _cloth))
	_wreck = _part(self, "wreck", Vector3.ZERO, _torn); _wreck.scale = Vector3.ONE * SIZE
	_mat = ShaderMaterial.new(); _mat.shader = RING; _mat.render_priority = -6      # over the marks on the ground, under the units' shadows
	_ring = MeshInstance3D.new(); _ring.name = "Ring"; _ring.material_override = _mat; _ring.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_ring); clear()

func _part(to: Node3D, group: String, at: Vector3, cloth: Array[ShaderMaterial]) -> MeshInstance3D:
	var m := Props.put(to, "elite", group, at, 0.0, 1.0, {"cloth": IDLE})
	var q: Material = m.material_override
	while q is ShaderMaterial: cloth.append(q); q = q.next_pass
	return m

func _team_col(team: int) -> Color: return Color(L.TEAMS[team].main) if fx == null else fx.power.units.team_col(team)

# its cloth: the colour in the light, in shade and in shadow
func _dye(c: Color) -> void:
	if c.is_equal_approx(_dyed): return
	_dyed = c
	for m in _cloth: Props.dye(m, c)

func clear() -> void:
	on = false; _show = 0.0; _key = []; _lies = 0.0; visible = false

# ---------- every frame ----------
func update(st: Dictionary, sdt: float, rdt: float) -> void:
	var c = st.get("cart")
	visible = c != null
	if c == null: on = false; return
	var to := L.wx(c.pos)
	if c.up and (not on or absf(to - x) > 4.0):      # a new one
		x = to; _show = 0.0
	on = c.up
	var fights: bool = st.phase == "combat"
	var was := x
	if on: x = lerpf(x, to, 1.0 - exp(-(sdt if fights else rdt) * 16.0)) if absf(to - x) > 0.002 else to
	_show = move_toward(_show, 1.0 if on else 0.0, rdt * (3.0 if on else 8.0))
	var lead: int = c.lead if fights else -1
	col = col.lerp(IDLE if lead < 0 else _team_col(lead), 1.0 - exp(-rdt * 10.0))
	_turn -= (x - was) / (WHEEL * SIZE)
	if on and fights and absf(x - was) > 1e-4 and not fx.calm:
		_dust -= sdt
		if _dust <= 0.0: _dust = 0.16; fx.puffs(Vector3(x - signf(x - was) * 1.3, 0.2, (randf() - 0.5) * 1.8), Color("#cbbca0"), 1, 0.4, 0.5, 0.5, 0.4, 0.35)
		_creak -= rdt
		if _creak <= 0.0: _creak = ROLL; fx.heard.emit("cartroll", Vector3(x, 1.0, 0))
	_swing = move_toward(_swing, 0.0 if lead < 0 else (0.18 if lead == 0 else -0.18), sdt * 0.5)
	_body.visible = _show > 0.01
	_dye(col)
	if _body.visible:
		_body.position = Vector3(x, 0, 0); _body.scale = Vector3.ONE * SIZE * (0.6 + 0.4 * _show)
		_log.position.x = _swing + (sin(_turn * 1.3) * 0.06 if lead >= 0 else 0.0)
		for w in _wheels: w.rotation.z = _turn
		fx.shadows.add_xf(Transform3D(Basis.from_scale(Vector3(5.4, 1, 3.6)), Vector3(x, 0.04, 0)), Color(1, 1, 1, 0.8 * _show))
	if _lies > 0.0: _lies = maxf(0.0, _lies - (sdt if fights else rdt))
	_wreck.visible = _lies > 0.0
	_wreck.position.y = -1.6 * (1.0 - minf(1.0, _lies / 0.5))      # at the end it sinks into the ground
	_ground(st, lead, sdt)

func _ground(st: Dictionary, lead: int, sdt: float) -> void:
	var r := Vector2(float(st.twists.cart.r) * L.SX, (st.laneHalf + 2.0) * L.SZ)
	if _key != [r, st.laneHalf]:
		_key = [r, st.laneHalf]
		var pm := PlaneMesh.new(); pm.size = Vector2(r.x * 2.0, st.laneHalf * L.SZ * 2.0); _ring.mesh = pm
		_mat.set_shader_parameter("radius", r); _mat.set_shader_parameter("half_lane", st.laneHalf * L.SZ)
	_go = 0.0 if lead < 0 else (1.0 if lead == 0 else -1.0)
	_run = fmod(_run + sdt * (0.0 if lead < 0 else 0.8 + st.cart.spd * L.SX * 1.6), 1.35)
	_ring.position = Vector3(x, 0.021, 0); _ring.visible = _show > 0.02
	_mat.set_shader_parameter("col", col); _mat.set_shader_parameter("go", _go); _mat.set_shader_parameter("run", _run); _mat.set_shader_parameter("show", _show)

# it hits a tower and breaks
func ram(f: Dictionary) -> void:
	var foe := 1 - int(f.s)
	var at := Vector3(L.wx(float(f.pos)), 1.2, 0)
	fx.flash(at, Color("#ffd27a"), 3.0 if fx.calm else 6.0, 0.35)
	fx.sparks(at, Color("#ffd9a0"), 26, 8.0, 0.8, 0.14)
	fx.puffs(at, Color("#8b6a45"), 12, 1.0, 1.2, 1.4, 1.4, 0.7)
	fx.puffs(at + Vector3(0, 0.6, 0), Color("#cbbca0"), 8, 1.4, 1.5, 1.6, 1.4, 0.6)
	fx.scars.hit("crater", at.x, 0.0, 3.0)
	if not fx.calm: fx.jolt = maxf(fx.jolt, 0.3)
	_wreck.position = Vector3(at.x, 0, 0); _lies = WRECK
	for m in _torn: Props.dye(m, _team_col(int(f.s)))      # in the colour of the team that broke it, also once the round is over
	rams.append([foe, float(f.d), 0.0])
var rams := []                    # [whose tower, how much, seconds ago], for the number over it (battle_overlay.gd)
