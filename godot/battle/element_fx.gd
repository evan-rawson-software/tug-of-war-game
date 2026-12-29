# The elemental attack effects (Evan, 2026-12-29: "What about adding some like, particle effects to some attacks, maybe elemental?", then "Build the elemental
# effects"): what a blow and a shot look like by the element of the unit that strikes, from level 1, small, and bigger with every step of its look.
#   Fire    a splash, tongues of flame, embers           Earth   rocks thrown up, dust, from level 6 slabs out of the ground
#   Frost   ice splinters, a frost flower, cold mist     Shadow  dark smoke and wisps that curl into a hole
#   Storm   forks of lightning that jump                 Light   a flash and rays that rise
#   Aether  stars and prisms that swing out
# A caster's or a flyer's shot is its element (a ball of fire, a splinter ...) with a tail of it; an arrow and a stone keep their shape and have the tail.
# A tower with an element strikes with it too. Everything is one MultiMesh, an instance for each hit and each shot; the shader (shaders/element.gdshader)
# moves and draws the pieces. Looks only: it reads the battle and never changes it.
extends RefCounted

const Looks := preload("res://godot/battle/unit_looks.gd")
const Ink := preload("res://godot/ink/ink.gd")
const SHADER := preload("res://godot/battle/shaders/element.gdshader")
const PIECES := preload("res://godot/battle/textures/elements.png")

const QUADS := 16                                # the most pieces one can have
const SIZE := [0.68, 0.75, 0.84, 0.94, 1.06]     # a hit's radius in world units, by the look's stage (levels 1, 2, 4, 6, 9)
const COUNT := [6, 7, 9, 11, 14]                 # and its pieces
const GRAND := 1.2                              # a flourish's is this much bigger
const TAIL := [5, 6, 8, 10, 12]                  # a shot's pieces, itself included
const SHOT := [0.36, 0.40, 0.46, 0.53, 0.60]     # and its radius
const LIFE := 0.46                               # seconds a hit lasts, and a little longer for each stage
const LIFE_STAGE := 0.03
const PACE := 1.7                                # it never runs faster than this many times its usual speed (x4 would show nothing)
const MOST := 56                                 # hits at once; beyond that a small one is left out and a big one takes the oldest one's place
const PACKED := 0.72                             # how big a hit is in the thick of a crowd

class Hit:
	var p: Vector3
	var d: Vector3
	var el := 0
	var r := 1.0
	var n := 4
	var stage := 0
	var low := 1.0       # how far down the ground is
	var t := 0.0
	var life := 0.5
	var sd := 0.0

var hits: Array = []
var calm := false
var mm := MultiMesh.new()
var mmi := MultiMeshInstance3D.new()
var _buf := PackedFloat32Array()
var _n := 0
var _cap := 0
static var _mesh: ArrayMesh
static var _mat: ShaderMaterial

func _init(parent: Node3D) -> void:
	if _mesh == null: _make()
	mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; mm.mesh = _mesh
	mmi.name = "Elements"; mmi.multimesh = mm; mmi.material_override = _mat; mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mmi.custom_aabb = AABB(Vector3(-200, -20, -200), Vector3(400, 80, 400)); mmi.visible = false
	parent.add_child(mmi)
	_grow(32)

static func _make() -> void:
	var v := PackedVector3Array(); var uv := PackedVector2Array(); var u2 := PackedVector2Array(); var ix := PackedInt32Array()
	for i in QUADS:
		var o := v.size()
		for c in [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)]: v.append(Vector3(c.x, c.y, 0)); uv.append(c); u2.append(Vector2(i, 0))
		ix.append_array([o, o + 1, o + 2, o, o + 2, o + 3])
	var a := []; a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = v; a[Mesh.ARRAY_TEX_UV] = uv; a[Mesh.ARRAY_TEX_UV2] = u2; a[Mesh.ARRAY_INDEX] = ix
	_mesh = ArrayMesh.new(); _mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	_mat = ShaderMaterial.new(); _mat.shader = SHADER; _mat.render_priority = 4
	_mat.set_shader_parameter("pieces", PIECES)
	# the models' own colours for the elements, light against the pale land and never a flat blue or red, which are the teams'
	var own := {"Storm": ["#7c74ff", "#fffcd2", "#fffcd2"], "Earth": ["#7a4a24", "#c98a3c", "#e9b468"], "Shadow": ["#2a1038", "#b52ce6", "#e79bff"], "Light": ["#ffcf4a", "#fff0b0", "#ffffff"],
		"Fire": ["#ff7a1e", "#ffbe1e", "#fff0a0"], "Frost": ["#4fe0f2", "#c4f6fc", "#ffffff"], "Aether": ["#2a62d8", "#45f0b4", "#ffffff"]}
	for i in 3: _mat.set_shader_parameter(["base", "light", "hot"][i], PackedVector3Array(Looks.ELEMENTS.map(func(e): var c := Color(own[e][i]); return Vector3(c.r, c.g, c.b))))

# the number of an element, -1 for none
static func number(el) -> int: return Looks.ELEMENTS.find(str(el)) if el != null else -1

func _grow(c: int) -> void:
	_cap = c; mm.instance_count = c; _buf.resize(c * 16)

# a blow of element el lands at p, going the way d. stage: 0 to 4; big: a flourish; crowd: 0 to 1, how packed it is there; k: how much bigger than usual
func hit(el: int, p: Vector3, d: Vector3, stage: int, big := false, crowd := 0.0, k := 1.0) -> void:
	if el < 0: return
	if hits.size() >= MOST:
		if stage < 2 and not big: return
		hits.pop_front()
	var h := Hit.new()
	h.el = el; h.p = p; h.stage = stage; h.d = Vector3(d.x, 0, d.z).normalized()
	h.r = SIZE[stage] * (GRAND if big else 1.0) * lerpf(1.0, PACKED, crowd) * k * (0.85 if calm else 1.0)
	h.n = maxi(4, roundi(COUNT[stage] * (1.15 if big else 1.0) * lerpf(1.0, 0.7, crowd) * (0.6 if calm else 1.0)))
	h.low = p.y - 0.1 if p.y < 2.0 else 0.3      # one that flies, or a tower, is struck in the air: nothing comes out of the ground there
	h.life = LIFE + LIFE_STAGE * stage; h.sd = randf()
	hits.append(h)

# a shot of element el in flight, this frame. d: the way it goes (of length 1), v: how fast, t: how long it has flown, far: how many metres; whole: it is the element itself
func shot(el: int, p: Vector3, d: Vector3, v: float, t: float, far: float, stage: int, sd: float, whole: bool) -> void:
	if el >= 0: _add(p, d, SHOT[stage], roundi(TAIL[stage] * (0.6 if calm else 1.0)), stage, 2.0 if whole else 1.0, v, sd, el, t, far)

func _add(p: Vector3, d: Vector3, r: float, n: float, stage: float, what: float, x: float, sd: float, el: float, t: float, far: float) -> void:
	if _n >= _cap: _grow(_cap * 2)
	var o := _n * 16
	_buf[o] = d.x; _buf[o + 1] = r; _buf[o + 2] = what; _buf[o + 3] = p.x
	_buf[o + 4] = d.y; _buf[o + 5] = n; _buf[o + 6] = x; _buf[o + 7] = p.y
	_buf[o + 8] = d.z; _buf[o + 9] = stage; _buf[o + 10] = 1.0 if calm else 0.0; _buf[o + 11] = p.z
	_buf[o + 12] = sd; _buf[o + 13] = el; _buf[o + 14] = t; _buf[o + 15] = far
	_n += 1

func begin() -> void: _n = 0

# dt: battle seconds, rdt: real ones
func step(dt: float, rdt: float) -> void:
	dt = minf(dt, rdt * PACE)
	var n := 0
	for h: Hit in hits:
		h.t += dt
		if h.t >= h.life: continue
		hits[n] = h; n += 1
		_add(h.p, h.d, h.r, h.n, h.stage, 0.0, h.low, h.sd, h.el, h.t / h.life, 0.0)
	hits.resize(n)

func end() -> void:
	mm.visible_instance_count = _n; mmi.visible = _n > 0
	if _n: mm.buffer = _buf

func clear() -> void: hits.clear()
