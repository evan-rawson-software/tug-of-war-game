# The Siege Cart as you see it (the rules are in sim/cart.gd): a battering ram under a roof on four wheels, in the colour of the team that
# pushes it, and round it the ground on which units count. Drawn from st.cart and the 'ram' events in st.fx; it changes neither.
# The model is a stand-in built here, with a ram at both ends, so it never has to turn.
extends Node3D

const L := preload("res://godot/battle/battle_lane.gd")
const Big := preload("res://godot/battle/tower_arrow.gd")
const RING := preload("res://godot/battle/shaders/cart_ring.gdshader")
const IDLE := Color("#b9ac92")    # nobody pushes it
const TALL := 3.5                 # how high over the ground its counts stand
const WHEEL := 0.56
const SIZE := 1.12

var fx                            # battle_fx.gd
var way := L.Way.new()
var on := false                   # there is one
var x := 0.0                      # where it is drawn, in the world
var col := IDLE
var _body; var _wheels            # Batch
var _ring: MeshInstance3D
var _mat: ShaderMaterial
var _turn := 0.0
var _show := 0.0                  # 0..1: it fades in where the next one starts
var _dust := 0.0
var _go := 0.0
var _run := 0.0
var _key := []

func setup(batch) -> void:
	var m := Big.material()
	_body = batch.new(self, Big.mesh(_parts()), m, 1, false); _wheels = batch.new(self, Big.mesh(_wheel()), m, 4, false)
	_mat = ShaderMaterial.new(); _mat.shader = RING; _mat.render_priority = -6      # over the marks on the ground, under the units' shadows
	_ring = MeshInstance3D.new(); _ring.name = "Ring"; _ring.material_override = _mat; _ring.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_ring); clear()

func clear() -> void:
	on = false; _show = 0.0; _key = []; visible = false

# ---------- the model ----------
static func _box(at: Vector3, s: Vector3, b := Basis()) -> PackedVector3Array:
	var p := []; for i in 8: p.append(at + b * (Vector3(i & 1, (i >> 1) & 1, (i >> 2) & 1) - Vector3.ONE * 0.5) * 1.0 if s == Vector3.ONE else at + b * ((Vector3(i & 1, (i >> 1) & 1, (i >> 2) & 1) - Vector3.ONE * 0.5) * s))
	var f := []
	for q in [[0, 1, 3, 2], [4, 5, 7, 6], [0, 1, 5, 4], [2, 3, 7, 6], [0, 2, 6, 4], [1, 3, 7, 5]]: f.append([p[q[0]], p[q[1]], p[q[2]]]); f.append([p[q[0]], p[q[2]], p[q[3]]])
	return Big._solid(f)

# a pole from a to b
static func _pole(a: Vector3, b: Vector3, r: float) -> PackedVector3Array:
	return Transform3D(Basis(Quaternion(Vector3.UP, (b - a).normalized())), a) * Big._rod(r, 0.0, a.distance_to(b))

static func _tip(at: Vector3, d: float) -> PackedVector3Array:
	var f := []; var n := 6
	for i in n:
		var p := at + Vector3(0, cos(i * TAU / n), sin(i * TAU / n)) * 0.36; var q := at + Vector3(0, cos((i + 1) * TAU / n), sin((i + 1) * TAU / n)) * 0.36
		f.append_array([[at + Vector3(d * 0.62, 0, 0), p, q], [at, p, q]])
	return Big._solid(f)

static func _parts() -> Array:
	var out := [[Big.WOOD, _box(Vector3(0, 0.78, 0), Vector3(2.7, 0.24, 1.36))]]
	for s in [-1.0, 1.0]:
		out.append([Big.BIND, _box(Vector3(s * 0.95, 0.60, 0), Vector3(0.16, 0.16, 1.9))])      # the axles
		for e in [-1.0, 1.0]: out.append([Big.WOOD, _box(Vector3(s * 1.05, 1.35, e * 0.56), Vector3(0.18, 1.0, 0.18)), 1])
		# the roof's two slopes, each with a band of the team's cloth across it
		var tilt := Basis(Vector3.RIGHT, s * 0.72); var mid := Vector3(0, 2.12, s * 0.56)
		out.append([Big.WOOD, _box(mid, Vector3(2.75, 0.13, 1.42), tilt), 1 if s < 0 else 0])
		out.append([Big.OWN, _box(mid + tilt * Vector3(0, 0.085, 0), Vector3(1.25, 0.07, 1.46), tilt)])
		for e in [-1.0, 1.0]: out.append([Big.BIND, _box(mid + tilt * Vector3(e * 1.22, 0.08, 0), Vector3(0.16, 0.08, 1.46), tilt)])
		out.append([Big.STEEL, _tip(Vector3(s * 2.0, 1.22, 0), s)])
		out.append([Big.BIND, _box(Vector3(s * 1.86, 1.22, 0), Vector3(0.24, 0.66, 0.66))])
	out.append([Big.WOOD, _pole(Vector3(-1.8, 1.22, 0), Vector3(1.8, 1.22, 0), 0.27)])
	out.append([Big.BIND, _box(Vector3(0, 2.62, 0), Vector3(2.8, 0.16, 0.2))])
	return out

static func _wheel() -> Array:
	var out := [[Big.WOOD, Transform3D(Basis(Vector3.RIGHT, PI / 2)) * _round(WHEEL, 0.20)], [Big.BIND, Transform3D(Basis(Vector3.RIGHT, PI / 2)) * _round(0.17, 0.32)]]
	for i in 3: out.append([Big.BIND, _box(Vector3.ZERO, Vector3(WHEEL * 1.72, 0.12, 0.25), Basis(Vector3.BACK, i * PI / 3))])
	return out
static func _round(r: float, wide: float) -> PackedVector3Array:
	var f := []; var n := 10
	for i in n:
		var p := Vector3(cos(i * TAU / n) * r, 0, sin(i * TAU / n) * r); var q := Vector3(cos((i + 1) * TAU / n) * r, 0, sin((i + 1) * TAU / n) * r); var h := Vector3(0, wide / 2, 0)
		f.append_array([[p - h, q - h, q + h], [p - h, q + h, p + h], [-h, p - h, q - h], [h, p + h, q + h]])
	return Big._solid(f)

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
	col = col.lerp(IDLE if lead < 0 else Color(L.TEAMS[lead].main) if fx == null else fx.power.units.team_col(lead), 1.0 - exp(-rdt * 10.0))
	_turn -= (x - was) / (WHEEL * SIZE)
	if on and fights and absf(x - was) > 1e-4 and not fx.calm:
		_dust -= sdt
		if _dust <= 0.0: _dust = 0.16; fx.puffs(Vector3(x - signf(x - was) * 1.3, 0.2, (randf() - 0.5) * 1.8), Color("#cbbca0"), 1, 0.4, 0.5, 0.5, 0.4, 0.35)
	_body.begin(); _wheels.begin()
	if _show > 0.01:
		var k := SIZE * (0.6 + 0.4 * _show)
		var at := Transform3D(Basis.from_scale(Vector3.ONE * k), Vector3(x, 0.0, 0))
		_body.add_xf(at, col)
		for sx in [-0.95, 0.95]: for sz in [-0.98, 0.98]: _wheels.add_xf(at * Transform3D(Basis(Vector3.BACK, _turn), Vector3(sx, WHEEL, sz)), col)
		fx.shadows.add_xf(Transform3D(Basis.from_scale(Vector3(5.4, 1, 3.6)), Vector3(x, 0.04, 0)), Color(1, 1, 1, 0.8 * _show))
	_body.end(); _wheels.end()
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
	rams.append([foe, float(f.d), 0.0])
var rams := []                    # [whose tower, how much, seconds ago], for the number over it (battle_overlay.gd)
