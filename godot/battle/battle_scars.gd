# The marks big attacks leave on the lane (Evan, 2026-12-22: "I want some big attacks to leave temporary scars on the
# battlefield"): burnt, smashed and frozen ground that fades away. docs/battle-scars.md says which attacks leave one.
# Looks only. They lie under the units, their shadows, rings and ability markers, and never glow once they have cooled,
# so nobody takes one for burning ground. One MultiMesh, one draw call. They age on the battle's clock: they wait while
# you build and speed up with the fight. A mark's place, size and
# turn come from the battle's own numbers, not from chance, so co-op players see the same field.
extends Node3D

const L := preload("res://godot/battle/battle_lane.gd")
const SHADER := preload("res://godot/battle/shaders/scar.gdshader")
const SHADER_INK := preload("res://godot/battle/shaders/scar_ink.gdshader")   # the same marks in Ink Legend
const DIR := "res://godot/battle/textures/scars/"

const BIG := 20.0           # seconds of battle a big mark lasts: as long as a round
const SMALL := 12.0         # a small one
const FADE := 0.4           # the last part of its life in which it fades
const COOL := 1.6           # seconds until it stops glowing
const MOST := 26            # marks on the lane at once; past that the oldest go early
const OPEN := 0.16          # seconds it takes to open
# kind: [its cells in the sheet, seconds, glow while fresh ("" for none), how strongly it covers, may turn any way]
const KINDS := {
	"scorch": [[0, 1], BIG, "#ff6a1f", 0.84, true],
	"crater": [[2, 3], BIG, "", 0.95, true],
	"pit": [[4, 5], SMALL, "", 0.88, true],
	"ice": [[6, 7], BIG, "", 0.80, true],
	"bolt": [[8, 9], BIG, "#a9c4ff", 0.95, true],
	"gash": [[10], BIG, "#8a5fd6", 0.92, false],
	"cleave": [[11], BIG, "#ff5a1a", 0.95, false],
}

class Scar:
	var kind: String
	var x: float
	var z: float
	var size: float         # its radius
	var yaw: float
	var cell: int
	var age := 0.0          # since it was struck, or struck again
	var open := 0.0
	var life: float
	var out := 1.0          # 1, then down to 0 when it has to make room

var list: Array[Scar] = []
var drawn := false          # in ink: battle_fx.gd says so before it adds this
var calm := false
var usec := 0
var _mm := MultiMesh.new()
var _mmi := MultiMeshInstance3D.new()
var _buf := PackedFloat32Array()
var _frozen := {}           # units that were frozen last frame
var _swings := {}           # the giants' blows so far, by unit id

func _ready() -> void:
	var m := ShaderMaterial.new(); m.shader = SHADER_INK if drawn else SHADER
	m.set_shader_parameter("paint", load(DIR + "scars.png")); m.set_shader_parameter("relief", load(DIR + "relief.png"))
	m.render_priority = -8      # over the road and the yards, under the Scorched Ground strip and all shadows
	var q := PlaneMesh.new(); q.size = Vector2(2, 2)
	_mm.transform_format = MultiMesh.TRANSFORM_3D; _mm.use_colors = true; _mm.use_custom_data = true; _mm.mesh = q
	_mm.instance_count = MOST * 2; _buf.resize(MOST * 2 * 20)
	_mm.visible_instance_count = 0
	_mmi.multimesh = _mm; _mmi.material_override = m; _mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_mmi.custom_aabb = AABB(Vector3(-60, -1, -30), Vector3(120, 2, 60))
	_mmi.visible = false
	add_child(_mmi)

func clear() -> void:
	list.clear(); _frozen.clear(); _swings.clear()

# a mark at a place on the lane (world x, z), size: its radius. A blow on ground that already has the same mark deepens
# that one instead of piling up another.
func hit(kind: String, x: float, z: float, size: float, yaw := INF) -> void:
	var K: Array = KINDS[kind]
	for s in list:
		if s.out < 1.0: continue
		var far := Vector2(s.x - x, s.z - z).length()
		if kind == "pit" and s.kind != "pit" and far < s.size and s.age < s.life * (1.0 - FADE): return   # wrecked already
		if s.kind == kind and far < 0.6 * maxf(size, s.size):
			s.age = 0.0; s.size = minf(maxf(s.size, size) * 1.06, size * 1.3)
			return
	var n := Scar.new()
	n.kind = kind; n.x = x; n.z = z; n.life = K[1]
	var r := _any(x, z)
	n.size = size * (0.92 + 0.16 * r)
	n.cell = K[0][int(r * 997.0) % K[0].size()]
	n.yaw = yaw if yaw != INF else fmod(r * 7919.0, 1.0) * TAU
	list.append(n)
	var live := 0
	for i in range(list.size() - 1, -1, -1):
		if list[i].out < 1.0: continue
		live += 1
		if live > MOST: list[i].out = 0.999
	while list.size() > MOST * 2: list.pop_front()

# 0..1 from a place, the same on every computer
static func _any(x: float, z: float) -> float:
	return fposmod(sin(roundf(x * 8.0) * 1.6237 + roundf(z * 8.0) * 9.7791) * 43758.5453, 1.0)

# ---------- which attacks leave one ----------
# r: a reach in lane metres, as the rules have it. The lane is drawn deeper than it is long; a mark is round, in between.
static func _wide(r: float) -> float:
	return r * (L.SX + L.SZ) * 0.5

func ability(f: Dictionary) -> void:
	var x := L.wx(float(f.pos)); var z := way.z(float(f.pos), float(f.lat))
	match str(f.a):
		"stomp": hit("scorch", x, z, _wide(float(f.r)) * 1.35)
		"cinder", "blaze": hit("scorch", x, z, _wide(float(f.r)) * 0.95)
		"quake": hit("crater", x, z, _wide(float(f.r)) * 1.3)
		"wake": hit("crater", x, z, 2.7)
		"tremor": hit("crater", x, z, _wide(float(f.r)) * 1.15)
		"trample": hit("ice", x, z, _wide(float(f.r)) * 1.2)
		"blizzard": hit("ice", x, z, _wide(float(f.r)) * 0.95)
		"charge": hit("bolt", L.wx(float(f.b.pos)), way.z(float(f.b.pos), float(f.b.lat)), 2.2)
		"hooked":   # the furrow of what a Chain hook dragged in, up to where it lies
			var b := _ground(f.b); var d := Vector2(x - b.x, z - b.z)
			if d.length() < 0.2: d = Vector2(1.0 if int(f.s) == 0 else -1.0, 0)
			d = d.normalized()
			hit("gash", x - d.x * 0.9, z - d.y * 0.9, 2.6, -d.angle())
		"breach":
			var b := _ground(f.b)
			hit("crater", b.x, b.z, 2.8)

var foe_x: float = L.TOWER_X[1]   # where the enemy's tower stands
var way := L.Way.new()            # and where the lanes lie
# where a blow at the tower meets the ground: at its foot
func _ground(p: Dictionary) -> Vector3:
	var x := clampf(L.wx(float(p.pos)), L.TOWER_X[0] + 2.9, foe_x - 2.9)
	return Vector3(x, 0, way.z(float(p.pos), float(p.lat)))

# the Storm bonus's thunderbolt
func thunder(x: float, z: float) -> void:
	hit("bolt", x, z, 3.0)

# a siege engine's shot comes down
func shell(to: Vector3) -> void:
	if to.x > L.TOWER_X[0] + 1.8 and to.x < foe_x - 1.8: hit("pit", to.x, to.z, 1.4)

# the last boss's gate bursts: his doorstep is wrecked and the fire leaves burns all the way down the lane as it
# passes. The fire has just run from x = a to x = b; wide: half the lane's width in the world
func gate(a: float, b: float, wide: float) -> void:
	if a >= foe_x:
		hit("crater", foe_x - 2.2, 0.0, 4.2); hit("scorch", foe_x - 4.0, 0.0, 4.4)
	for i in 7:
		var x := lerpf(foe_x - 9.0, L.TOWER_X[0] + 7.0, i / 6.0)
		if x < a and x >= b: hit("scorch", x, (_any(x, i) - 0.5) * wide * 1.3, 2.6 + _any(i, x))

# a tower falls
func tower(side: int) -> void:
	hit("crater", L.TOWER_X[0] + 2.0 if side == 0 else foe_x - 2.0, 0.0, 5.0)

# what no event tells: units freezing solid, and the blows of the Ashen Warlord, the Bone Colossus and the Stone Titans
func _watch(units) -> void:
	for r in units.recs.values():
		if r.dying >= 0: continue
		var u = r.u
		if u.frozenT > 0:
			if not _frozen.has(r.id) and not u.flying: hit("ice", L.wx(u.pos), way.z(u.pos, u.lat), 1.5)
			_frozen[r.id] = true
		elif _frozen.has(r.id): _frozen.erase(r.id)
		if u.lord or u.name == "Bone Colossus" or u.nth > 0:
			var was: int = _swings.get(r.id, 0)
			_swings[r.id] = r.swings
			if r.swings <= was: continue
			var d := Vector2(r.tg_pos.x - r.x, r.tg_pos.z - r.z)
			if d.length() < 0.2: d = Vector2(-1.0 if u.side else 1.0, 0)
			if u.lord: hit("cleave", r.tg_pos.x, r.tg_pos.z, 3.1, -d.angle())
			else: hit("crater", r.tg_pos.x, r.tg_pos.z, 2.6)

# ---------- every frame ----------
# sdt: battle seconds; odt: seconds for a new mark to open (real ones when the battle has stopped, for a falling tower)
func update(units, sdt: float, odt: float) -> void:
	var t0 := Time.get_ticks_usec()
	_watch(units)
	var n := 0
	var o := 0
	for s in list:
		s.age += sdt; s.open = minf(1.0, s.open + odt / OPEN)
		if s.out < 1.0: s.out -= maxf(sdt, 0.0) / 1.5
		var left := clampf((s.life - s.age) / (s.life * FADE), 0.0, 1.0) * maxf(0.0, s.out)
		if left <= 0.0: continue
		list[n] = s; n += 1
		var K: Array = KINDS[s.kind]
		var heat := 0.0
		if K[2] != "": heat = pow(maxf(0.0, 1.0 - s.age / COOL), 1.6) * (0.4 if calm else 1.0)
		var c := cos(s.yaw) * s.size; var d := sin(s.yaw) * s.size
		var g := Color(K[2]) if K[2] != "" else Color.BLACK
		# a hair apart in height, oldest lowest, so the order they are drawn in never shows as flicker
		_buf[o] = c; _buf[o + 1] = 0; _buf[o + 2] = d; _buf[o + 3] = s.x
		_buf[o + 4] = 0; _buf[o + 5] = 1; _buf[o + 6] = 0; _buf[o + 7] = 0.024 + n * 0.0001
		_buf[o + 8] = -d; _buf[o + 9] = 0; _buf[o + 10] = c; _buf[o + 11] = s.z
		_buf[o + 12] = g.r; _buf[o + 13] = g.g; _buf[o + 14] = g.b; _buf[o + 15] = K[3]
		_buf[o + 16] = s.cell; _buf[o + 17] = left; _buf[o + 18] = heat; _buf[o + 19] = s.open
		o += 20
	list.resize(n)
	_mmi.visible = n > 0
	_mm.visible_instance_count = n
	if n: _mm.buffer = _buf
	usec = Time.get_ticks_usec() - t0
