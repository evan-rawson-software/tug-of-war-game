# What a unit's level shows round it on the lane (unit_looks.gd has the design): the rune rings, the motes, the weapon
# trails, the bigger blows, arrivals and deaths. The rings are one MultiMesh and the motes another, moved in their
# shaders; the trails are a few pooled ribbons. Busy lanes and far cameras thin it all out, and Calm effects keep only
# still rings and a few slow motes. Looks only: it reads the battle and never changes it.
extends Node3D

const L := preload("res://godot/battle/battle_lane.gd")
const Players := preload("res://godot/run/player_colors.gd")
const Looks := preload("res://godot/battle/unit_looks.gd")
const Traits := preload("res://godot/battle/unit_traits.gd")
const Collar := preload("res://godot/battle/unit_collar.gd")
const RING := preload("res://godot/battle/shaders/look_ring.gdshader")
const MOTES := preload("res://godot/battle/shaders/look_motes.gdshader")
const INK_RING := preload("res://godot/ink/shaders/ink_ring.gdshader")
const INK_MOTES := preload("res://godot/ink/shaders/ink_motes.gdshader")

const QUADS := 14                          # the most motes round one unit
const COUNT := [0, 0, 4, 8, 13]            # motes by stage
const TRAILS := 14                         # the most trails at once
const BUSY := 22.0                         # units with power (stage 2 and up) before the lane counts as busy
const BURSTS := 6                          # the most big-blow bursts in one frame

class Cloud:                               # a MultiMesh with a custom vec4 for each instance
	var mm := MultiMesh.new()
	var mmi := MultiMeshInstance3D.new()
	var buf := PackedFloat32Array()
	var n := 0
	var cap := 0
	func _init(parent: Node3D, mesh: Mesh, mat: Material, start: int) -> void:
		mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.use_custom_data = true; mm.mesh = mesh
		mmi.multimesh = mm; mmi.material_override = mat; mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mmi.custom_aabb = AABB(Vector3(-200, -20, -200), Vector3(400, 80, 400))
		parent.add_child(mmi)
		_grow(start)
	func _grow(c: int) -> void:
		cap = c; mm.instance_count = c; buf.resize(c * 20)
	func add(p: Vector3, sx: float, sy: float, c: Color, a: float, x: float, y: float, z: float, w: float) -> void:
		if n >= cap: _grow(cap * 2)
		var o := n * 20
		buf[o] = sx; buf[o + 1] = 0; buf[o + 2] = 0; buf[o + 3] = p.x
		buf[o + 4] = 0; buf[o + 5] = sy; buf[o + 6] = 0; buf[o + 7] = p.y
		buf[o + 8] = 0; buf[o + 9] = 0; buf[o + 10] = sx; buf[o + 11] = p.z
		buf[o + 12] = c.r; buf[o + 13] = c.g; buf[o + 14] = c.b; buf[o + 15] = a
		buf[o + 16] = x; buf[o + 17] = y; buf[o + 18] = z; buf[o + 19] = w
		n += 1
	func end() -> void:
		mm.visible_instance_count = n
		if n: mm.buffer = buf
		mmi.visible = n > 0

var rings: Cloud
var motes: Cloud
var gems: Cloud                            # what circles over the top rolls, and the light that stands over them
var beams: Cloud
var _tops := 0                             # how many of them stand on the lane
const MANY := 7.0                          # more than this many, and each one's light is fainter
var fx                                     # battle_fx.gd
var units                                  # battle_units.gd
var calm := false
var thin := 1.0                            # how much of it shows: 1 on an open lane, down to 0.35 on a packed one
var usec := 0
var _near := {}                            # how many units stand in each patch of the lane (CELL wide)
const CELL := 2.6
var _ring_mat: ShaderMaterial
var _mote_mat: ShaderMaterial
var _trails: Array = []                    # free ribbons
var _bursts := 0

func _ready() -> void:
	_ring_mat = ShaderMaterial.new(); _ring_mat.shader = RING; _ring_mat.render_priority = -4
	set_teams(Color(L.TEAMS[0].main), Color(L.TEAMS[1].main))
	_mote_mat = ShaderMaterial.new(); _mote_mat.shader = MOTES; _mote_mat.render_priority = 3
	var q := QuadMesh.new(); q.size = Vector2.ONE; q.orientation = PlaneMesh.FACE_Y
	rings = Cloud.new(self, q, _ring_mat, 32)
	motes = Cloud.new(self, _mote_mesh(), _mote_mat, 32)
	gems = Cloud.new(self, Looks.gem_mesh(), Looks.gem_mat(), 8)
	beams = Cloud.new(self, Looks.beam_mesh(), Looks.beam_mat(), 8)
	for i in TRAILS:
		var m := MeshInstance3D.new(); m.visible = false; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(m); _trails.append(m)

static func _mote_mesh() -> ArrayMesh:
	var v := PackedVector3Array(); var uv := PackedVector2Array(); var u2 := PackedVector2Array(); var ix := PackedInt32Array()
	for i in QUADS:
		var o := v.size()
		for c in [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)]:
			v.append(Vector3(c.x - 0.5, c.y, 0)); uv.append(c); u2.append(Vector2(i, 0))
		ix.append_array([o, o + 1, o + 2, o, o + 2, o + 3])
	var a := []; a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = v; a[Mesh.ARRAY_TEX_UV] = uv; a[Mesh.ARRAY_TEX_UV2] = u2; a[Mesh.ARRAY_INDEX] = ix
	var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	return m

func set_calm(on: bool) -> void:
	calm = on
	Looks.set_calm(on); Traits.set_calm(on); Collar.set_calm(on)
	if _ring_mat == null: return
	_ring_mat.set_shader_parameter("motion", 0.0 if on else 1.0)
	_mote_mat.set_shader_parameter("motion", 0.0 if on else 1.0)

# the units are Ink Legend's: rings and motes are drawn as they are, in flat colour
var ink := false
func set_ink(on: bool) -> void:
	if on == ink: return
	ink = on
	_ring_mat.shader = INK_RING if on else RING; _mote_mat.shader = INK_MOTES if on else MOTES

func set_teams(a: Color, b: Color) -> void:
	_ring_mat.set_shader_parameter("teams", PackedColorArray([a, b] + range(4).map(Players.color)))   # by whose number (battle_units.gd whose())

# ---------- every frame ----------
func begin(recs: Dictionary) -> void:
	var t0 := Time.get_ticks_usec()
	var n := 0
	_near.clear(); _tops = 0
	for r in recs.values():
		if r.dying >= 0: continue
		if r.look.stage >= 2: n += 1
		if r.look.made >= Looks.MASTER: _tops += 1
		var c := Vector2i(floori(r.x / CELL), floori(r.z / CELL))
		_near[c] = _near.get(c, 0) + 1
	thin = lerpf(thin, clampf(BUSY / maxf(1.0, n), 0.35, 1.0), 0.1)
	rings.n = 0; motes.n = 0; gems.n = 0; beams.n = 0; _bursts = 0
	usec = Time.get_ticks_usec() - t0

# one unit's ring and motes. fade: 0..1 as it dies; rr: its foot circle's radius; top: its height
func mark(r, rr: float, top: float, fade: float) -> void:
	var k: Looks.Look = r.look
	# a top roll's gems don't thin out in a crowd: they are how you find it there
	if k.made >= Looks.MASTER and fade > 0.0 and r.kind.ink == null:   # (an Ink Legend model wears its roll as a foil border)
		var out := clampf((r.age - 0.15) / 0.5, 0.0, 1.0); out = 1.0 - pow(1.0 - out, 3.0)
		var best := 1.0 if k.made == Looks.FLAWLESS else 0.0; var sd := float(r.id % 97) / 97.0
		var high: float = top * r.kind.crown / r.kind.top
		gems.add(Vector3(r.x, high * (0.5 + 0.5 * out) + 0.12 + r.node.position.y, r.z), 1.0, 1.0, Looks.special(), fade * out, sd, best, lerpf(0.2, rr * 0.5 + 0.35, out), Looks.GEM_COUNT[k.made])
		beams.add(Vector3(r.x, high * 0.8, r.z), 1.0, 1.0, Looks.special(), fade * out * clampf(MANY / maxf(1.0, _tops), 0.5, 1.0) * (0.6 if calm else 1.0), sd, best, 5.0 + 1.6 * best, 0.42)
	if k.stage < 2 or fade <= 0.0: return
	# among a crowd the ring, the motes and the shards fade, so single units stay easy to pick out
	var want := clampf((_around(r.x, r.z) - 4.0) / 5.0, 0.0, 1.0)
	r.crowd = move_toward(r.crowd, want, 0.03)
	var step := roundi(r.crowd * Looks.FAINT)
	if step != r.faint and r.dying < 0:
		r.faint = step
		Looks.show(r.mi, r.dress, k, 0.0, step)
	fade *= 1.0 - 0.72 * r.crowd
	var grow := minf(1.0, r.age / 0.35)
	rings.add(Vector3(r.x, 0.045, r.z), rr * 3.1 * grow, 1.0, k.col, float(units.whose(r.u) if units else r.side) / 8.0, k.stage, 1.0 if k.path == "A" else (2.0 if k.path == "B" else 0.0), fade * lerpf(0.7, 1.0, thin), float(r.id % 63) * 0.1)
	var many: float = COUNT[k.stage] * (0.4 if calm else thin * (1.0 - 0.7 * r.crowd))
	if many >= 1.0 and not r.kind.own:   # (the last boss throws his own embers)
		motes.add(Vector3(r.x, 0.05 + (0.8 if r.type == "flyer" else 0.0), r.z), rr * 1.25, top * 1.05, k.col, 1.0, float(r.id % 101) / 101.0, k.el, floorf(many), fade * (0.55 if calm else 0.9))

# a shock ring on the ground
func ring(p: Vector3, size: float, c: Color) -> void:
	if not calm: _shocks.append([Vector3(p.x, 0.07, p.z), 0.0, size, c])

# how many units are about a place, weighted by how much of each patch is close by
func _around(x: float, z: float) -> float:
	var fx_ := x / CELL - 0.5; var fz := z / CELL - 0.5
	var i := floori(fx_); var j := floori(fz); var u := fx_ - i; var v := fz - j
	return 2.0 * (_near.get(Vector2i(i, j), 0) * (1 - u) * (1 - v) + _near.get(Vector2i(i + 1, j), 0) * u * (1 - v) + _near.get(Vector2i(i, j + 1), 0) * (1 - u) * v + _near.get(Vector2i(i + 1, j + 1), 0) * u * v)

func end() -> void:
	rings.end(); motes.end(); gems.end(); beams.end()

# ---------- trails ----------
# the ribbon of unit r's blow: at 0..1 through its sweep (outside that: let go)
# (mesh: another blow's than its attack's)
func trail(r, at: float, mesh: ArrayMesh = null) -> void:
	if at < 0.0 or at > 1.6:
		drop(r); return
	if r.trail == null:
		if mesh == null and r.kind.fit != null: mesh = r.kind.fit.trail
		if _trails.is_empty() or mesh == null: return
		r.trail = _trails.pop_back()
		r.trail.mesh = mesh
		r.trail.set_instance_shader_parameter("elem_col", Vector3(r.look.col.r, r.look.col.g, r.look.col.b))
		r.trail.visible = true
	r.trail.transform = r.node.transform
	r.trail.set_instance_shader_parameter("look", Vector4(at, (0.6 if r.kind.own else 1.0) * maxf([0, 0, 0.6, 0.8, 1.0][r.look.stage], 0.85 if r.look.made == Looks.FLAWLESS else 0.0) * (0.5 if calm else 1.0), 1.0 if r.look.made == Looks.FLAWLESS else 0.0, 0))

func drop(r) -> void:
	if r.trail == null: return
	r.trail.visible = false
	_trails.append(r.trail); r.trail = null

# ---------- moments ----------
# the element a unit strikes with (element_fx.gd's number), -1 for one that has none
func element(r) -> int: return -1 if r.look.own_el else r.look.el

# a blow (or a shot) of a unit lands: what its element does there, bigger with its level, and a shock ring for the strongest; big: its flourish; way: where it came from
func blow(r, at: Vector3, big: bool, way := Vector3.ZERO) -> void:
	var s: int = r.look.stage
	if fx == null: return
	var el := element(r)
	if el >= 0:
		if way == Vector3.ZERO: way = at - Vector3(r.x, at.y, r.z)
		fx.elements.hit(el, at, way, s, big, clampf((_around(at.x, at.z) - 4.0) / 8.0, 0.0, 1.0), clampf(r.size, 0.8, 1.35))
	if _bursts >= BURSTS or (s < 2 and r.look.made < Looks.MASTER): return
	if r.look.made >= Looks.MASTER: fx.sparks(at, _own(r), roundi((7 if r.look.made == Looks.FLAWLESS else 4) * (0.5 if calm else 1.0)), 2.8, 0.4, 0.09, -5.0, 1.0)
	if s < 2: return
	if not big and randf() > thin: return
	_bursts += 1
	var c: Color = r.look.col
	if el < 0: fx.sparks(at, c, roundi((3 + 2 * s) * (1.6 if big else 1.0) * (0.5 if calm else thin)), 2.6 + 0.5 * s, 0.35, 0.07 + 0.012 * s, -5.0, 0.9)
	if big and el < 0: fx.flash(at, c, 0.9 + 0.3 * s, 0.22)
	if big and s >= 3: _shocks.append([Vector3(at.x, 0.07, at.z), 0.0, 0.9 + 0.45 * (s - 2), c])

# it steps onto the lane
func arrive(r) -> void:
	var s: int = r.look.stage
	if fx == null or calm: return
	var p := Vector3(r.x, 0.15, r.z)
	if r.look.made >= Looks.MASTER:
		fx.sparks(p + Vector3(0, 0.8, 0), _own(r), 14, 2.6, 0.7, 0.1, 1.0, 1.6)
		_shocks.append([Vector3(r.x, 0.075, r.z), 0.0, 1.5, _own(r)])
	if s < 2: return
	fx.sparks(p, r.look.col, roundi((4 + 3 * s) * thin), 2.4, 0.6, 0.09, 2.5, 1.8)
	if s >= 3: _shocks.append([Vector3(r.x, 0.07, r.z), 0.0, 1.0 + 0.4 * (s - 2), r.look.col])
	if s >= 4: _pillars.append([Vector3(r.x, 0, r.z), 0.0, r.look.col])

# it falls: its element leaves it
func fall(r, top: float) -> void:
	var s: int = r.look.stage
	if fx == null: return
	if r.look.made >= Looks.MASTER: fx.sparks(Vector3(r.x, top, r.z), _own(r), 6 if calm else 12, 2.2, 0.8, 0.1, -4.0, 1.5)
	if s < 2: return
	var n := roundi((3 + 3 * s) * (0.4 if calm else thin))
	for i in n:
		var a := randf() * TAU
		fx._emit(fx._glows, fx.GLOW_CAP, Vector3(r.x + cos(a) * 0.35, top * (0.15 + 0.6 * randf()), r.z + sin(a) * 0.35), Vector3(cos(a) * 0.5, 1.0 + randf() * 0.9, sin(a) * 0.5), 0.9 + randf() * 0.7, 0.1 + 0.015 * s, 0.02, r.look.col, 0.95, 0.4, 0.6)
	if s >= 3 and not calm: _shocks.append([Vector3(r.x, 0.07, r.z), 0.0, 0.8 + 0.5 * (s - 2), r.look.col])

# a top roll's own colour; a flawless one's is another each time
func _own(r) -> Color:
	return Color.from_hsv(randf(), 0.5, 1.0) if r.look.made == Looks.FLAWLESS else Looks.special()

var _shocks: Array = []                    # [place, age, size, colour]
var _pillars: Array = []                   # [place, age, colour]

func moments(sdt: float) -> void:
	var keep := []
	for q in _shocks:
		q[1] += sdt
		var k: float = q[1] / 0.45
		if k >= 1.0: continue
		var s: float = q[2] * 2.0 * (1.0 - pow(1.0 - k, 3.0))
		fx.rings.add(q[0], s, Color(q[3], (1.0 - k) * 0.85))
		keep.append(q)
	_shocks = keep
	keep = []
	for q in _pillars:
		q[1] += sdt
		var k: float = q[1] / 0.7
		if k >= 1.0: continue
		var a := sin(PI * minf(1.0, k * 1.15 + 0.05)); var w := 0.55 * (1.0 - k * 0.6)
		fx._beam(q[0], q[0] + Vector3(0, 7.0, 0), w, Color(q[2], 0.32 * a)); fx._beam(q[0], q[0] + Vector3(0, 7.0, 0), w * 0.35, Color(1, 1, 1, 0.4 * a))
		keep.append(q)
	_pillars = keep

func clear() -> void:
	_shocks.clear(); _pillars.clear(); thin = 1.0
