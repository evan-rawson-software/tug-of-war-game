# How a unit's rarity, level and roll show on its model (docs/unit-looks.md): one system for every unit, with nothing
# made by hand per unit. Three languages that never mix:
#   Rarity is METAL. Bronze is the plain model; Silver adds silver shoulder guards and a crest; Gold adds bigger gold
#   ones, a sunburst behind the head and a slow glint.
#   Level is POWER in the unit's element. 1 nothing; 2-3 the weapon kindles; 4-5 (the path) a rune ring at its feet, with
#   spear points for path A or round bosses for path B, motes and a weapon trail; 6-8 shards on the shoulders and more
#   of everything; 9 and up a mantle of shards behind the back. The steps are the buildings' own (building_models.gd).
#   Its building's ROLL is the FINISH. Below average the paint is worn and grimy, above it clean and polished with a
#   gleam now and then. A top roll (TOP) gets a bright edge round its whole shape, cut gems circling its head and a thin
#   shaft of light over it, at any level and rarity; a flawless one turns all of it to rainbow foil. Enemies and summons don't roll: plain paint.
# The pieces are built once per model, in the model's bind pose, and hang on the unit's own skeleton, so they cost no
# script time per frame. Where they go is read from the model: the vertices of the named bones (HEADS, ARMS, WEAPONS).
extends RefCounted

const L := preload("res://godot/battle/battle_lane.gd")
const METAL := preload("res://godot/battle/shaders/look_metal.gdshader")
const ENERGY := preload("res://godot/battle/shaders/look_energy.gdshader")
const TRAIL := preload("res://godot/battle/shaders/look_trail.gdshader")
const EDGE := preload("res://godot/battle/shaders/look_edge.gdshader")
const GEMS := preload("res://godot/battle/shaders/look_gems.gdshader")
const BEAM := preload("res://godot/battle/shaders/look_beam.gdshader")
const Run := preload("res://godot/run/run.gd")
const Ink := preload("res://godot/ink/ink.gd")

# how good a roll must be to look special, from 0 (the worst) to 1 (the best): 0.9 is the orange and holographic frames,
# about 1 building in 30. The best 1 in 10 would be 0.81
const TOP := 0.9
const MASTER := 3                 # Look.made for a top roll, and for a flawless one
const FLAWLESS := 4
const AMBER := "#ff9a24"          # a top roll's colour
const PEARL := "#fff0cf"          # the same with Colourblind-safe team colours, where orange is the enemy
const GEM_COUNT := [0, 0, 0, 3, 7]
static var safe := false

# how each element's shards are cut: [width, thickness, bend, zigzag]. Fire licks, frost is cut ice, storm is a bolt,
# earth is rough stone, shadow hooks, light is a thin ray, aether a slim crystal
const SHARD := [[1.0, 0.4, -0.16, 0.0], [0.95, 0.75, 0.0, 0.0], [0.75, 0.4, 0.0, 0.13], [1.35, 1.0, 0.04, 0.0], [0.85, 0.4, 0.26, 0.0], [0.5, 0.5, 0.0, 0.0], [0.8, 0.8, 0.0, 0.0]]
const TIERS := {"Bronze": 0, "Silver": 1, "Gold": 2, "Unique": 2}
const ELEMENTS := ["Fire", "Frost", "Storm", "Earth", "Shadow", "Light", "Aether"]
const AETHER := 6
# the elements as light: a step more saturated than battle_lane.gd's ECOL, which are made for tinting pale paint
const ECOL := {"Fire": "#ff7a1e", "Frost": "#4fe0f2", "Storm": "#7c74ff", "Earth": "#c98a3c", "Shadow": "#b52ce6", "Light": "#f6e8b6", "Aether": "#45f0b4"}
# the summons come from no building: the two giants are always grand, the rest plain
# the last boss himself wears it all
const SUMMONS := {"Bone Colossus": [2, 2], "Greater Demon": [2, 2], "The Ashen Warlord": [2, 4], "The Headsman": [2, 4]}

const HEADS := ["rhead", "head"]
const CHESTS := ["rchest", "chest", "torso", "body"]
const ARMS := [["rarm_L", "arm_L", "pad_L"], ["rarm_R", "arm_R", "pad_R"]]
const WEAPONS := ["weapon", "weapon_L", "weapon_R", "cleaver", "sword", "lance", "hammer", "axe", "pike", "staff", "club", "blade", "spear", "dagger",
	"dagger_L", "dagger_R", "gun", "limbU", "limbD", "barrel", "arm"]
const CLAWS := ["hand_L", "hand_R", "jaw"]

class Look:
	var tier := 0
	var stage := 0
	var path := ""
	var level := 1
	var made := 0                 # its roll: -2 worst, -1, 0 average (and no roll), 1, 2, MASTER, FLAWLESS
	var el := 5
	var own_el := false          # it was given no element: an Ink Legend model keeps the one it was made for
	var col := Color.WHITE
	# does its weapon leave a trail: with power, or with a flawless roll
	func trails() -> bool: return stage >= 2 or made >= 4

class Fit:                        # what was read from one model, and the pieces made for it (battle_units.gd Kind.fit)
	var mesh: ArrayMesh           # metal and energy surfaces, on the model's skin
	var trail: ArrayMesh          # the path the weapon's tip takes through the blow (null: it shoots or casts)
	var trail_a := 0.0            # the trail's stretch of the attack clip, in seconds
	var trail_b := 0.0

static func stage_of(level: int) -> int:
	return 0 if level < 2 else (1 if level < 4 else (2 if level < 6 else (3 if level < 9 else 4)))

# what a roll looks like: -2..2 for the ranks below TOP, then MASTER and FLAWLESS (the last rank)
static func made_of(roll) -> int:
	var rank := Run.rollRank(roll)
	if rank >= Run.CFG().rollRanks.size() - 1: return FLAWLESS
	return MASTER if Run.rollScore(roll) >= TOP else mini(rank - 2, 2)

static func special() -> Color:
	return Color(PEARL if safe else AMBER)

static func make(rarity: String, level: int, path, element, fallback := "", roll = null) -> Look:
	var k := Look.new()
	k.made = made_of(roll)
	k.tier = TIERS.get(rarity, 0); k.level = level; k.stage = stage_of(level)
	k.path = str(path) if path != null else ""
	k.el = maxi(0, ELEMENTS.find(str(element))) if element != null else 5
	k.own_el = element == null
	k.col = Color(ECOL[element]) if ECOL.has(element) else Color(L.FCOL.get(fallback, "#b8b2a8"))
	return k

# a unit's look: its building's rarity, level and path at the moment it came out
static func of(st: Dictionary, u) -> Look:
	if u.tamed and u.kin != null: return make(str(u.kin.def.rarity), int(u.kin.level), u.kin.path, u.se, str(u.sf), u.kin.def.get("roll"))
	if u.summon and not u.piece:      # (a small copy looks like the one it was: its building's)
		var s: Array = SUMMONS.get(u.name, [0, 0])
		var k := make("Bronze", 1, null, u.se, str(u.sf))
		k.tier = s[0]; k.stage = s[1]
		return k
	var sides: Array = st.get("sides", [])
	if u.owner < sides.size():
		for b in sides[u.owner].placed + sides[u.owner].stored:
			if b.uid == u.src: return make(str(b.def.rarity), int(b.level), b.path, u.se, str(u.sf), b.def.get("roll"))
	return make("Bronze", 1, null, u.se, str(u.sf))

# ---------- materials (shared by every unit) ----------
# one for each tier, and for each element at each stage and step of burning away: the pieces use no instance uniforms,
# because OpenGL has room for only 256 instances with them, and the bodies need those
const GONE := 6                   # steps of burning away
const FAINT := 5                  # steps of fading in a crowd
static var _mats := {}
static var _calm := false
static func _tune(m: ShaderMaterial, col: Color, stage: int, tier: int, gone: int) -> void:
	m.set_shader_parameter("elem_col", col)
	m.set_shader_parameter("look", Vector4(stage, 1.0, float(gone) / GONE, tier))
	m.set_shader_parameter("motion", 0.0 if _calm else 1.0)

static func metal(tier: int, gone := 0) -> ShaderMaterial:
	var k := "m%d %d" % [tier, gone]
	if not _mats.has(k):
		var m := ShaderMaterial.new(); m.shader = METAL
		var c: Array = [["#5a3418", "#b87a42", "#f0c290"], ["#26303f", "#6b7f9e", "#c3d2ea"], ["#7a3c06", "#eca01e", "#fff0a8"]][tier]
		m.set_shader_parameter("dark", Color(c[0])); m.set_shader_parameter("mid", Color(c[1])); m.set_shader_parameter("light", Color(c[2]))
		m.set_shader_parameter("glint", 1.0 if tier == 2 else 0.0)
		_tune(m, Color.WHITE, 0, tier, gone)
		_mats[k] = m
	return _mats[k]

static func energy(l: Look, gone := 0, faint := 0) -> ShaderMaterial:
	var k := "e%d %d %d %d" % [l.col.to_rgba32(), l.stage, gone, faint]
	if not _mats.has(k):
		var m := ShaderMaterial.new(); m.shader = ENERGY
		m.set_shader_parameter("flow", [1.5, 0.35, 1.1, 0.3, 0.7, 0.6, 0.45][l.el])
		m.render_priority = 1
		_tune(m, l.col, l.stage, 0, gone)
		m.set_shader_parameter("faint", float(faint) / FAINT)
		m.set_shader_parameter("dusk", 1.0 if l.el == 4 else 0.0)
		_mats[k] = m
	return _mats[k]

static func trail_mat() -> ShaderMaterial:
	if not _mats.has("t"):
		var m := ShaderMaterial.new(); m.shader = TRAIL; m.render_priority = 2
		_mats.t = m
	return _mats.t

# the edge round a top roll
static func edge(made: int, gone := 0, back := 0.35) -> ShaderMaterial:
	var k := "h%d %d %.2f %s" % [made, gone, back, safe]
	if not _mats.has(k):
		var m := ShaderMaterial.new(); m.shader = EDGE
		var c := special()
		m.set_shader_parameter("col", Vector3(c.r, c.g, c.b))
		m.set_shader_parameter("prism", 1.0 if made == FLAWLESS else 0.0)
		m.set_shader_parameter("gone", float(gone) / GONE)
		m.set_shader_parameter("back", back)
		m.set_shader_parameter("motion", 0.0 if _calm else 1.0)
		_mats[k] = m
	return _mats[k]

static func gem_mat() -> ShaderMaterial: return _plain("g", GEMS, 0)
static func beam_mat() -> ShaderMaterial: return _plain("b", BEAM, 4)
static func _plain(k: String, sh: Shader, first: int) -> ShaderMaterial:
	if not _mats.has(k):
		var m := ShaderMaterial.new(); m.shader = sh; m.render_priority = first
		m.set_shader_parameter("motion", 0.0 if _calm else 1.0)
		_mats[k] = m
	return _mats[k]

# Calm effects: nothing scrolls or glints
static func set_calm(on: bool) -> void:
	_calm = on
	Ink.set_calm(on)
	for m in _mats.values(): m.set_shader_parameter("motion", 0.0 if on else 1.0)
	_bodies = _bodies.filter(func(w): return w.get_ref() != null)
	for w in _bodies: w.get_ref().set_shader_parameter("motion", 0.0 if on else 1.0)

# a model's own paint (battle_units.gd kind()), so that Calm effects reach the stars on an Aether unit
static var _bodies: Array = []
static func body(m: ShaderMaterial) -> void:
	m.set_shader_parameter("motion", 0.0 if _calm else 1.0)
	_bodies.append(weakref(m))

# ---------- geometry ----------
class Geo:
	var v := PackedVector3Array()
	var n := PackedVector3Array()
	var c := PackedColorArray()
	var uv := PackedVector2Array()
	var b := PackedInt32Array()
	var w := PackedFloat32Array()
	var bone := 0
	var stage := 0          # shown from this power stage up
	func vert(p: Vector3, nn: Vector3, t: Vector2, k := 0.0, a := 1.0) -> void:
		v.append(p); n.append(nn); uv.append(t); c.append(Color(k, stage / 8.0, 0.0, a))
		b.append_array([bone, 0, 0, 0]); w.append_array([1.0, 0.0, 0.0, 0.0])
	func tri(p: Array, t: Array, k := 0.0, a := 1.0) -> void:
		var nn: Vector3 = (p[2] - p[0]).cross(p[1] - p[0]).normalized()
		for i in 3: vert(p[i], nn, t[i], k, a)
	# a cut blade: a diamond section from a wide shoulder near the base to a point, bent by `bend` at its middle
	func blade(base: Vector3, tip: Vector3, side: Vector3, wide: float, thick: float, bend := Vector3.ZERO, k := 0.0, a := 1.0) -> void:
		var d := tip - base; var ln := d.length()
		if ln < 1e-4: return
		d /= ln
		var s := (side - d * side.dot(d)).normalized(); var f := d.cross(s).normalized()
		var rows := [[0.0, 0.45], [0.28, 1.0], [0.65, 0.68], [1.0, 0.0]]
		var ring := []
		for r in rows:
			var o: Vector3 = base + d * ln * r[0] + bend * sin(PI * r[0])
			ring.append([o + s * wide * r[1], o + f * thick * r[1], o - s * wide * r[1], o - f * thick * r[1]])
		for i in 3:
			for j in 4:
				var q := (j + 1) % 4
				var t0 := float(rows[i][0]); var t1 := float(rows[i + 1][0])
				tri([ring[i][j], ring[i + 1][j], ring[i][q]], [Vector2(t0, j / 4.0), Vector2(t1, j / 4.0), Vector2(t0, (j + 1) / 4.0)], k, a)
				if i < 2: tri([ring[i][q], ring[i + 1][j], ring[i + 1][q]], [Vector2(t0, (j + 1) / 4.0), Vector2(t1, j / 4.0), Vector2(t1, (j + 1) / 4.0)], k, a)
	# a shard of power cut the way its element is (SHARD: width, thickness, bend, zigzag)
	func shard(base: Vector3, tip: Vector3, side: Vector3, wide: float, S: Array, curl: Vector3, a: float) -> void:
		var ln := base.distance_to(tip)
		if S[3] > 0.0:      # lightning: three short cuts, stepping aside
			var d := (tip - base) / 3.0; var j := curl.normalized() * ln * float(S[3])
			var p := [base, base + d + j, base + d * 1.9 - j * 0.6, tip + j * 0.4]
			for i in 3: blade(p[i], p[i + 1] + d * 0.12, side, wide * S[0] * (1.0 - 0.22 * i), wide * S[1], Vector3.ZERO, 1.0, a)
		else: blade(base, tip, side, wide * S[0], wide * S[1], curl.normalized() * ln * float(S[2]), 1.0, a)
	# a bent ring (a rim) of a square section round `ax`, from angle a0 to a1, its angle 0 along `up`
	func rim(o: Vector3, ax: Vector3, up: Vector3, r: float, t: float, a0 := 0.0, a1 := TAU, seg := 16) -> void:
		var x := up.normalized(); var y := ax.cross(x).normalized(); ax = ax.normalized()
		for i in seg:
			var p := []
			for q in 2:
				var an := lerpf(a0, a1, float(i + q) / seg); var dr := x * cos(an) + y * sin(an)
				p.append([o + dr * (r + t), o + dr * r + ax * t, o + dr * (r - t), o + dr * r - ax * t])
			for j in 4:
				var m := (j + 1) % 4
				tri([p[0][j], p[0][m], p[1][j]], [Vector2.ZERO, Vector2.ZERO, Vector2.ZERO]); tri([p[0][m], p[1][m], p[1][j]], [Vector2.ZERO, Vector2.ZERO, Vector2.ZERO])
	# a band of armour wrapped over a ball of radii r round o: from height angle e0 up to e1, across +-az round the side
	# sx, with a raised lip along its lower edge
	func lame(o: Vector3, r: Vector3, sx: float, e0: float, e1: float, az: float, lip: float) -> void:
		var at := func(i: int, j: int, k: float) -> Vector3:
			var e := lerpf(e0, e1, i / 2.0); var z := lerpf(-az, az, j / 8.0) * (1.0 - 0.25 * i / 2.0)
			return o + Vector3(sx * cos(e) * cos(z) * r.x, sin(e) * r.y, cos(e) * sin(z) * r.z) * k
		var nm := func(i: int, j: int) -> Vector3:
			var d: Vector3 = at.call(i, j, 1.0) - o
			return Vector3(d.x / (r.x * r.x), d.y / (r.y * r.y), d.z / (r.z * r.z)).normalized()
		for i in 2:
			for j in 8:
				for q in [[i, j], [i + 1, j], [i, j + 1], [i, j + 1], [i + 1, j], [i + 1, j + 1]]: vert(at.call(q[0], q[1], 1.0), nm.call(q[0], q[1]), Vector2.ZERO)
		for j in 8:
			var a: Vector3 = at.call(0, j, 1.0); var b2: Vector3 = at.call(0, j + 1, 1.0)
			var na: Vector3 = nm.call(0, j); var nb: Vector3 = nm.call(0, j + 1); var dn := Vector3(0, -lip * 1.6, 0)
			var A := [a + na * lip, a + dn, a - na * lip * 0.3]; var B := [b2 + nb * lip, b2 + dn, b2 - nb * lip * 0.3]
			for q in 2:
				tri([A[q], A[q + 1], B[q]], [Vector2.ZERO, Vector2.ZERO, Vector2.ZERO]); tri([B[q], A[q + 1], B[q + 1]], [Vector2.ZERO, Vector2.ZERO, Vector2.ZERO])
	# a boss: a little dome facing `out`
	func plate(o: Vector3, out: Vector3, top: Vector3, rx: float, ry: float, bulge: float) -> void:
		out = out.normalized(); var u := (top - out * top.dot(out)).normalized(); var s := out.cross(u)
		var at := func(i: int, j: int) -> Vector3:
			var rr := i / 2.0; var an := j / 10.0 * TAU
			return o + s * cos(an) * rx * rr + u * sin(an) * ry * rr + out * bulge * (1.0 - rr * rr)
		var nm := func(i: int, j: int) -> Vector3:
			var rr := i / 2.0; var an := j / 10.0 * TAU
			return (out + s * cos(an) * rr * 2.0 * bulge / rx + u * sin(an) * rr * 2.0 * bulge / ry).normalized()
		for i in 2:
			for j in 10:
				var f := [[i, j + 1], [i + 1, j], [i + 1, j + 1]]
				if i > 0: f = [[i, j], [i + 1, j], [i, j + 1]] + f
				for q in f: vert(at.call(q[0], q[1]), nm.call(q[0], q[1]), Vector2.ZERO)
	func commit(m: ArrayMesh, nm: String) -> void:
		if v.is_empty(): return
		var a := []; a.resize(Mesh.ARRAY_MAX)
		a[Mesh.ARRAY_VERTEX] = v; a[Mesh.ARRAY_NORMAL] = n; a[Mesh.ARRAY_COLOR] = c; a[Mesh.ARRAY_TEX_UV] = uv; a[Mesh.ARRAY_BONES] = b; a[Mesh.ARRAY_WEIGHTS] = w
		m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
		m.surface_set_name(m.get_surface_count() - 1, nm)

# ---------- fitting the pieces to a model ----------
# the vertices each bone carries, in the bind pose: name -> {i: its place in the skin, box: AABB, tris: [[p, n] x 3 ...]}
static var _bones_of: Mesh       # the last model asked for: its two blows, its collar and its traits all want the same, and reading a mesh is slow
static var _bones_last := {}
static func _bones(mi: MeshInstance3D, sk: Skeleton3D) -> Dictionary:
	if mi.mesh == _bones_of: return _bones_last
	var names := []
	for i in mi.skin.get_bind_count():
		var nm := String(mi.skin.get_bind_name(i))
		names.append(nm if nm != "" else sk.get_bone_name(mi.skin.get_bind_bone(i)))
	var out := {}
	for i in names.size(): out[names[i]] = {"i": i, "box": null, "v": PackedVector3Array(), "n": PackedVector3Array()}
	for s in mi.mesh.get_surface_count():
		var a: Array = mi.mesh.surface_get_arrays(s)
		var vs: PackedVector3Array = a[Mesh.ARRAY_VERTEX]; var ns: PackedVector3Array = a[Mesh.ARRAY_NORMAL]
		var bs: PackedInt32Array = a[Mesh.ARRAY_BONES]; var ix: PackedInt32Array = a[Mesh.ARRAY_INDEX]
		var ws: PackedFloat32Array = a[Mesh.ARRAY_WEIGHTS]
		var per := bs.size() / vs.size()
		for k in ix:
			var bi := bs[k * per]
			if ws[k * per] < 0.5:
				for q in per: if ws[k * per + q] > 0.5: bi = bs[k * per + q]
			var e: Dictionary = out[names[bi]]
			e.v.append(vs[k]); e.n.append(ns[k])
			e.box = AABB(vs[k], Vector3.ZERO) if e.box == null else (e.box as AABB).expand(vs[k])
	_bones_of = mi.mesh; _bones_last = out
	return out

static func _first(B: Dictionary, names: Array) -> Dictionary:
	for nm in names: if B.has(nm) and B[nm].box != null: return B[nm]
	return {}

# the middle of the top of a bone's part, leaving out the thin things that stick out of it (a feather, a spike)
static func _crown(e: Dictionary) -> Vector3:
	var b := _core(e.v)
	var s := Vector3.ZERO; var n := 0
	for p in e.v: if p.y >= b.end.y - b.size.y * 0.2 and p.y <= b.end.y + 0.01: s += p; n += 1
	if n == 0: return Vector3(b.get_center().x, b.end.y, b.get_center().z)
	s /= n
	return Vector3(s.x, b.end.y, s.z)

# the box that holds all but the outermost few of some points
static func _core(v: PackedVector3Array, cut := 0.06) -> AABB:
	var lo := Vector3.ZERO; var hi := Vector3.ZERO
	for ax in 3:
		var q := PackedFloat32Array(); q.resize(v.size())
		for i in v.size(): q[i] = v[i][ax]
		q.sort()
		lo[ax] = q[int(q.size() * cut)]; hi[ax] = q[mini(q.size() - 1, int(q.size() * (1.0 - cut)))]
	return AABB(lo, hi - lo)

static func fit(mi: MeshInstance3D, sk: Skeleton3D, tier: int, el: int, top: float) -> Fit:
	var B := _bones(mi, sk)
	var F := Fit.new()
	var M := Geo.new(); var E := Geo.new()
	var siege: bool = B.has("wheel_FL")
	var chest := _first(B, ["body"] if siege else CHESTS)
	var head := {} if siege else _first(B, HEADS)
	if siege: _siege(M, E, B, chest, tier)
	elif not chest.is_empty(): _body(M, E, B, chest, head, tier, el, top)
	_sheath(E, B, el == 5)
	F.mesh = ArrayMesh.new()
	M.commit(F.mesh, "metal")
	E.commit(F.mesh, "energy")
	return F

static func _body(M: Geo, E: Geo, B: Dictionary, chest: Dictionary, head: Dictionary, tier: int, el: int, tall: float) -> void:
	var cb := _core(chest.v, 0.03)
	var hb: AABB = _core(head.v, 0.03) if not head.is_empty() else AABB(cb.get_center() + Vector3(-0.15, cb.size.y * 0.4, -0.15), Vector3(0.3, 0.3, 0.3))
	var u := clampf(maxf(maxf(cb.size.y, hb.size.y * 1.1), 0.0 if B.has("rchest") else tall * 0.27), 0.32, 1.0)    # how big this body is: every piece is cut to it
	var back := Vector3(cb.get_center().x, 0, minf(cb.position.z, hb.position.z) - 0.02 * u)
	var S: Array = SHARD[el]
	for i in 2:
		var arm := {}; var ay := -1e9
		for nm in ARMS[i]:
			if B.has(nm) and B[nm].box != null and _crown(B[nm]).y > ay: arm = B[nm]; ay = _crown(arm).y
		var sx := 1.0 if i == 0 else -1.0
		var ab: AABB; var bare := arm.is_empty()
		if bare:      # a beast: the top of its chest on this side
			var near := PackedVector3Array()
			for p in chest.v: if (p.x - cb.get_center().x) * sx > cb.size.x * 0.12: near.append(p)
			ab = _core(near if near.size() else chest.v); arm = chest
		else:
			sx = signf(arm.box.get_center().x - cb.get_center().x)
			var high := PackedVector3Array(); var mid: float = _core(arm.v).get_center().y
			for p in arm.v: if p.y >= mid: high.append(p)
			ab = _core(high)
		if sx == 0.0: sx = 1.0
		M.bone = arm.i; E.bone = arm.i
		var o := Vector3(ab.get_center().x, ab.position.y, ab.get_center().z)
		if bare: o.y = ab.end.y - ab.size.y * 0.4
		var r := Vector3(maxf(0.12 * u, ab.size.x * 0.58), maxf(0.14 * u, (ab.end.y - o.y) * 1.1), clampf(ab.size.z * 0.58, 0.13 * u, 0.45 * u))
		if bare: r.x = minf(r.x, 0.3 * u)
		if tier >= 1:
			for q in tier + 1:
				var k := 1.0 + 0.07 * (tier - q)
				M.lame(o, r * k, sx, -0.15 + 0.42 * q, 0.55 + 0.42 * q, 1.15, r.y * 0.07)
			for h in ([[0.0, 1.0]] if tier == 1 else [[-0.55, 0.8], [0.0, 1.2], [0.55, 0.8]]):
				var d := Vector3(sx * cos(0.95), sin(0.95), h[0] * 0.8).normalized()
				var p0: Vector3 = o + d * r * 0.98; var ln: float = u * (0.3 if tier == 1 else 0.38) * h[1]
				M.blade(p0, p0 + (d + Vector3(sx * 0.25, 0.5, 0)).normalized() * ln, Vector3(0, 0, 1), ln * 0.2, ln * 0.12, Vector3(sx * ln * 0.12, -ln * 0.05, 0))
		# power: shards standing on the shoulders, inside the guards
		E.stage = 3
		var top := Vector3(o.x - sx * r.x * 0.25, o.y + r.y * 0.92, o.z)
		for q in [[-0.17, 0.85], [0.0, 1.2], [0.17, 0.85]]:
			var p0 := top + Vector3(0, -0.06 * u, q[0] * u)
			E.shard(p0, p0 + Vector3(sx * 0.42, 1.0, q[0] * 1.6).normalized() * u * 0.6 * q[1], Vector3(0, 0, 1), u * 0.09, S, Vector3(sx, 0, 0), 0.95)
	# the crest and the sunburst
	if tier >= 1 and not head.is_empty():
		M.bone = head.i
		var hc := _crown(head); var hz := minf(hb.size.z, 0.5 * u)
		var hs := u * (0.34 if tier == 1 else 0.26)
		for q in 3:
			var p0 := hc + Vector3(0, -0.03 * u, hz * (0.3 - 0.3 * q))
			M.blade(p0, p0 + Vector3(0, 1.0, -0.55 - 0.35 * q).normalized() * hs * [0.8, 1.25, 1.0][q], Vector3(0, 0, 1), hs * 0.26, hs * 0.1, Vector3(0, 0, -hs * 0.12))
	if tier == 1:      # Silver: a crescent behind the head, its horns up
		M.bone = chest.i
		var r := u * 0.47
		var o := Vector3(back.x, maxf(hb.get_center().y + 0.08 * u, cb.end.y + 0.08 * u), back.z)
		M.rim(o, Vector3(0, 0.25, 1), Vector3.UP, r, r * 0.085, 0.95, TAU - 0.95, 18)
		for sx in [-1.0, 1.0]:
			var p0 := o + Vector3(sx * sin(0.95), cos(0.95), -0.06) * r
			M.blade(p0 - Vector3(0, r * 0.12, 0), p0 + Vector3(-sx * 0.12, 0.62, -0.05) * r, Vector3(1, 0, 0), r * 0.13, r * 0.07, Vector3(sx * r * 0.1, 0, 0))
	if tier == 2:
		M.bone = chest.i
		var r := u * 0.52
		var o := Vector3(back.x, maxf(hb.get_center().y + 0.1 * u, cb.end.y + 0.1 * u), back.z)
		M.rim(o, Vector3(0, 0.25, 1), Vector3.UP, r, r * 0.075, 0, TAU, 20)
		for q in 11:
			var an := (q - 5) / 5.0 * 2.2
			var d := Vector3(sin(an), cos(an), -0.12)
			M.blade(o + d * r * 1.0, o + d * r * (1.75 if q % 2 == 1 else 1.42), Vector3(cos(an), -sin(an), 0), r * 0.13, r * 0.06)
	# power: a mantle of shards fanned out behind the back
	E.bone = chest.i; E.stage = 4
	var mo := Vector3(back.x, cb.end.y - 0.2 * u, back.z - 0.05 * u)
	for sx in [-1.0, 1.0]:
		for q in 4:
			var an := 0.42 + q * 0.4
			var d := Vector3(sx * sin(an), cos(an) + 0.1, -0.4).normalized()
			E.shard(mo + d * u * 0.22, mo + d * u * [1.35, 1.5, 1.3, 0.95][q], Vector3(sx * cos(an), -sin(an), 0), u * 0.13, S, Vector3(sx * cos(an), -sin(an), 0), 0.9)

	if B.has("rchest"): _mount(M, E, B, tier, S)

# a rider's beast wears its own: a crest on its brow, a collar at its shoulders, and shards down its spine
static func _mount(M: Geo, E: Geo, B: Dictionary, tier: int, S: Array) -> void:
	var beast := _first(B, ["body"])
	if beast.is_empty(): return
	var bb := _core(beast.v, 0.04); var u := clampf(maxf(bb.size.y, bb.size.x), 0.4, 1.1)
	var brow := _first(B, ["nag", "head"] if B.has("nag") else (["head"] if B.has("rhead") else []))
	if tier >= 1 and not brow.is_empty():
		M.bone = brow.i
		var hb := _core(brow.v, 0.04); var hc := Vector3(hb.get_center().x, hb.end.y - 0.02, hb.get_center().z)
		for q in 3: M.blade(hc + Vector3(0, 0, (0.25 - 0.25 * q) * hb.size.z), hc + Vector3(0, u * [0.28, 0.42, 0.34][q], (0.1 - 0.5 * q) * hb.size.z), Vector3(0, 0, 1), u * 0.09, u * 0.04)
	M.bone = beast.i; E.bone = beast.i
	var c := bb.get_center()
	if tier >= 1:
		for sx in [-1.0, 1.0]:
			var o := Vector3(c.x, c.y, bb.end.z - bb.size.z * 0.28)
			for q in tier: M.lame(o, Vector3(bb.size.x * 0.56, bb.size.y * 0.58, u * 0.3) * (1.0 + 0.06 * (tier - q)), sx, -0.2 + 0.5 * q, 0.5 + 0.5 * q, 1.1, u * 0.02)
	E.stage = 3
	for q in 4:
		var z := lerpf(bb.position.z + 0.08 * u, c.z - bb.size.z * 0.18, q / 3.0)
		for sx in [-1.0, 1.0]:
			var p0 := Vector3(c.x + sx * bb.size.x * 0.18, bb.end.y - 0.1 * u, z)
			E.shard(p0, p0 + Vector3(sx * 0.6, 1.0, -0.5).normalized() * u * 0.42, Vector3(0, 0, 1), u * 0.075, S, Vector3(sx, 0, 0), 0.92)

# an engine: rims on its wheels, a figurehead on its front, a sunburst on its back; power stands along its frame
static func _siege(M: Geo, E: Geo, B: Dictionary, body: Dictionary, tier: int) -> void:
	var bb: AABB = body.box if not body.is_empty() else AABB(Vector3(-0.5, 0.3, -0.7), Vector3(1, 0.6, 1.4))
	for nm in ["wheel_FL", "wheel_FR", "wheel_BL", "wheel_BR"]:
		if tier < 1 or not B.has(nm) or B[nm].box == null: continue
		var wb: AABB = B[nm].box; var c := wb.get_center()
		var sx := signf(c.x - bb.get_center().x); var r := wb.size.y * 0.5
		M.bone = B[nm].i
		var o := c + Vector3(sx * (wb.size.x * 0.5 + 0.01), 0, 0)
		M.rim(o, Vector3(sx, 0, 0), Vector3.UP, r * 0.82, r * 0.12, 0, TAU, 14)
		M.plate(o, Vector3(sx, 0, 0), Vector3.UP, r * 0.32, r * 0.32, r * 0.25)
		if tier == 2:
			for q in 6:
				var an := q / 6.0 * TAU; var d := Vector3(0, cos(an), sin(an))
				M.blade(o + d * r * 0.3, o + d * r * 0.95, Vector3(sx, 0, 0), r * 0.08, r * 0.1)
	if body.is_empty(): return
	M.bone = body.i; E.bone = body.i
	var u := clampf(bb.size.x, 0.5, 1.2) * 0.8
	if tier >= 1:
		var f := Vector3(bb.get_center().x, bb.position.y + bb.size.y * 0.45, bb.end.z)
		for q in [-1.0, 0.0, 1.0]:
			M.blade(f + Vector3(q * u * 0.28, 0, -0.03), f + Vector3(q * u * 0.45, u * (0.35 if q == 0.0 else 0.15), u * (0.5 if q == 0.0 else 0.36)), Vector3(1, 0, 0), u * 0.1, u * 0.07, Vector3(0, u * 0.06, 0))
	if tier == 2:
		var o := Vector3(bb.get_center().x, bb.end.y + u * 0.1, bb.position.z); var r := u * 0.5
		M.rim(o, Vector3(0, 0, 1), Vector3.UP, r, r * 0.08, 0, TAU, 20)
		for q in 11:
			var an := (q - 5) / 5.0 * 2.0; var d := Vector3(sin(an), cos(an), 0)
			M.blade(o + d * r, o + d * r * (1.75 if q % 2 == 1 else 1.42), Vector3(cos(an), -sin(an), 0), r * 0.13, r * 0.06)
	for st in [3, 4]:
		E.stage = st
		for sx in [-1.0, 1.0]:
			for q in 3:
				var z := lerpf(bb.end.z - 0.1, bb.position.z + 0.1, (q + (0.0 if st == 3 else 0.5)) / 2.6)
				var p0 := Vector3(bb.get_center().x + sx * bb.size.x * 0.48, bb.position.y + bb.size.y * 0.6, z)
				E.blade(p0, p0 + Vector3(sx * 0.7, 1.0, -0.25).normalized() * u * (0.5 if st == 3 else 0.85), Vector3(0, 0, 1), u * 0.09, u * 0.05, Vector3.ZERO, 1.0, 0.9)

# a skin of energy over the weapon (or the claws), brightest at its tip
static func _sheath(E: Geo, B: Dictionary, pale: bool) -> void:
	var parts := []
	for nm in WEAPONS: if B.has(nm) and B[nm].box != null: parts.append(B[nm])
	var claws := parts.is_empty()
	if claws: for nm in CLAWS: if B.has(nm) and B[nm].box != null: parts.append(B[nm])
	E.stage = 1
	for e in parts:
		E.bone = e.i
		var bx: AABB = e.box
		var ax := bx.get_longest_axis_index(); var ln := maxf(0.05, bx.size[ax])
		# the tip is the end farther from the hand (the body's middle line is close enough)
		var flip: bool = absf(bx.position[ax] - (0.9 if ax == 1 else 0.0)) > absf(bx.end[ax] - (0.9 if ax == 1 else 0.0))
		var grow := clampf(ln * 0.02, 0.012, 0.03)
		# a broad weapon (a cleaver, a shield, a cannon) takes a thinner coat, so its own paint still shows
		var broad := bx.size[0] + bx.size[1] + bx.size[2] - ln - minf(bx.size[0], minf(bx.size[1], bx.size[2]))
		var coat := clampf(0.3 / maxf(0.05, broad), 0.35, 1.0) * (0.7 if pale else 1.0)
		for i in range(0, e.v.size(), 3):
			for q in 3:
				var p: Vector3 = e.v[i + q]; var nn: Vector3 = e.n[i + q]
				var k: float = (p[ax] - bx.position[ax]) / ln
				if flip: k = 1.0 - k
				if claws: k = 0.8
				var ot: int = (ax + 1) % 3
				E.vert(p + nn * grow, nn, Vector2(k, p[ot] * 2.0), 0.0, smoothstep(0.15, 0.6, k) * 0.8 * coat)

# the ribbon the weapon's tip sweeps round the blow, read from the attack clip itself. `n` must be in the tree
static func sweep(F: Fit, n: Node3D, mi: MeshInstance3D, sk: Skeleton3D, ap: AnimationPlayer, hit: float, clip := "attack", ink := false) -> void:
	var B := _bones(mi, sk)
	var names := []
	for nm in WEAPONS: if B.has(nm) and B[nm].box != null: names.append(nm)
	if names.is_empty():
		for nm in ["hand_R", "hand_L"]: if B.has(nm) and B[nm].box != null: names.append(nm)
	if names.is_empty(): return
	F.trail_a = maxf(0.0, hit - 6.0 / 24.0); F.trail_b = minf(ap.get_animation(clip).length, hit + 4.0 / 24.0)
	var steps := 32
	var best := []; var far := 0.0
	ap.play(clip)
	for nm in names:
		var bi := sk.find_bone(nm)
		var bx: AABB = B[nm].box; var rest := sk.get_bone_global_rest(bi).affine_inverse()
		# the point of the weapon farthest from its own bone, and one part-way back along it
		var tip := Vector3.ZERO
		for p in B[nm].v:
			var q: Vector3 = rest * p
			if q.length() > tip.length(): tip = q
		var root := tip * 0.45
		if tip.length() < 0.3: root = tip * 0.1; tip = tip.normalized() * maxf(0.32, tip.length() * 1.3)
		var pts := []; var ln := 0.0
		for i in steps:
			ap.seek(lerpf(F.trail_a, F.trail_b, i / float(steps - 1)), true)
			var x := sk.get_bone_global_pose(bi)
			pts.append([x * root, x * tip])
			if i: ln += pts[i][1].distance_to(pts[i - 1][1])
		if ln > far: far = ln; best = pts
	if far < 0.5: return
	var v := PackedVector3Array(); var uv := PackedVector2Array(); var ix := PackedInt32Array()
	for i in steps:
		for j in 2: v.append(best[i][j]); uv.append(Vector2(i / float(steps - 1), j))
		if i:
			var o := (i - 1) * 2
			ix.append_array([o, o + 1, o + 2, o + 1, o + 3, o + 2])
	var a := []; a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = v; a[Mesh.ARRAY_TEX_UV] = uv; a[Mesh.ARRAY_INDEX] = ix
	F.trail = ArrayMesh.new(); F.trail.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	F.trail.surface_set_material(0, Ink.trail_mat() if ink else trail_mat())

# a mesh in one piece with its corners smoothed, so that grown a little along them it stays closed. skin: keep its bones
static func hull_of(mesh: Mesh, skin := true) -> ArrayMesh:
	var v := PackedVector3Array(); var nn := PackedVector3Array(); var b := PackedInt32Array(); var w := PackedFloat32Array()
	var ix := PackedInt32Array()
	var at := {}      # place -> its vertex here
	for s in mesh.get_surface_count():
		if mesh is ArrayMesh and (mesh as ArrayMesh).surface_get_primitive_type(s) != Mesh.PRIMITIVE_TRIANGLES: continue
		var a: Array = mesh.surface_get_arrays(s)
		var vs: PackedVector3Array = a[Mesh.ARRAY_VERTEX]; var ns: PackedVector3Array = a[Mesh.ARRAY_NORMAL]
		var per := 0
		if skin: per = (a[Mesh.ARRAY_BONES] as PackedInt32Array).size() / vs.size()
		var to := PackedInt32Array(); to.resize(vs.size())
		for i in vs.size():
			var q: Vector3 = vs[i].snappedf(0.002)
			var k = at.get(q)
			if k == null:
				k = v.size(); at[q] = k
				v.append(vs[i]); nn.append(Vector3.ZERO)
				if skin:
					for j in 4:
						b.append(a[Mesh.ARRAY_BONES][i * per + j]); w.append(a[Mesh.ARRAY_WEIGHTS][i * per + j])
			nn[k] += ns[i]
			to[i] = k
		var si = a[Mesh.ARRAY_INDEX]
		if si == null or si.is_empty(): ix.append_array(to)
		else: for i in si: ix.append(to[i])
	for i in nn.size(): nn[i] = nn[i].normalized() if nn[i].length_squared() > 1e-8 else Vector3.UP
	var o := []; o.resize(Mesh.ARRAY_MAX)
	o[Mesh.ARRAY_VERTEX] = v; o[Mesh.ARRAY_NORMAL] = nn; o[Mesh.ARRAY_INDEX] = ix
	if skin: o[Mesh.ARRAY_BONES] = b; o[Mesh.ARRAY_WEIGHTS] = w
	var m := ArrayMesh.new()
	if v.size(): m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, o)
	return m

# the gems' mesh: as many as a flawless roll has, each a long cut stone, UV2.x its number
static var _gems: ArrayMesh
static func gem_mesh() -> ArrayMesh:
	if _gems: return _gems
	var v := PackedVector3Array(); var n := PackedVector3Array(); var u := PackedVector2Array()
	for g in GEM_COUNT[FLAWLESS]:
		for i in 4:
			var a := Vector3(cos(i * PI / 2), 0, sin(i * PI / 2)) * 0.62; var c := Vector3(cos((i + 1) * PI / 2), 0, sin((i + 1) * PI / 2)) * 0.62
			for t in [Vector3(0, 1.0, 0), Vector3(0, -1.0, 0)]:
				var p := [a, t, c] if t.y > 0 else [a, c, t]
				var nn: Vector3 = (a + c + t * 0.5).normalized()
				for q in p: v.append(q); n.append(nn); u.append(Vector2(g, 0))
	var a := []; a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = v; a[Mesh.ARRAY_NORMAL] = n; a[Mesh.ARRAY_TEX_UV2] = u
	_gems = ArrayMesh.new(); _gems.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	return _gems

static var _beam: ArrayMesh
static func beam_mesh() -> ArrayMesh:
	if _beam: return _beam
	var a := []; a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = PackedVector3Array([Vector3(-0.5, 0, 0), Vector3(0.5, 0, 0), Vector3(0.5, 1, 0), Vector3(-0.5, 1, 0)])
	a[Mesh.ARRAY_TEX_UV] = PackedVector2Array([Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)])
	a[Mesh.ARRAY_INDEX] = PackedInt32Array([0, 1, 2, 0, 2, 3])
	_beam = ArrayMesh.new(); _beam.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	return _beam

# a top roll's gems and light on their own, for something that stands still (a building, a portrait): put it at their
# height. wide: how far out the gems circle; tall: of the light (0: none)
static func crown(made: int, wide: float, tall: float, seed_v := 0.0) -> Node3D:
	var n := Node3D.new(); n.name = "Crown"; n.add_to_group("off_map")   # (map_pictures.gd)
	for q in [[gem_mesh(), gem_mat(), Color(seed_v, 0, wide, GEM_COUNT[made]), 1.0], [beam_mesh(), beam_mat(), Color(seed_v, 0, tall, 0.42), 0.75]]:
		if q[0] == _beam and tall <= 0.0: continue
		var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.use_custom_data = true
		mm.mesh = q[0]; mm.instance_count = 1
		mm.set_instance_transform(0, Transform3D.IDENTITY)
		var c: Color = q[2]; c.g = 1.0 if made == FLAWLESS else 0.0
		mm.set_instance_color(0, Color(special(), q[3])); mm.set_instance_custom_data(0, c)
		var o := MultiMeshInstance3D.new(); o.multimesh = mm; o.material_override = q[1]
		o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		o.custom_aabb = AABB(Vector3(-wide - 0.5, -0.5, -wide - 0.5), Vector3(wide * 2 + 1, 1 + tall, wide * 2 + 1))
		n.add_child(o)
	return n

# hangs the pieces on one model (its own copy of the scene): a second mesh on the same skeleton
static func dress(mi: MeshInstance3D, F: Fit) -> MeshInstance3D:
	if F == null or F.mesh == null or F.mesh.get_surface_count() == 0: return null
	var o := MeshInstance3D.new(); o.name = "Look"
	o.mesh = F.mesh; o.skin = mi.skin; o.transform = mi.transform
	o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.get_parent().add_child(o)
	o.skeleton = mi.skeleton
	return o

# sets a dressed model to a look. gone 0..1: how far it has burned away; faint 0..FAINT: how far its shards have faded
static func show(mi: MeshInstance3D, o: MeshInstance3D, k: Look, gone := 0.0, faint := 0) -> void:
	if mi.has_meta("ink"):
		Ink.show(mi, "" if k.own_el else ELEMENTS[k.el], k.tier, k.stage, k.made, gone)
		return
	mi.set_instance_shader_parameter("look", Vector4(gone, k.tier, k.stage, k.made + (0.4 if _calm else 0.0)))
	_outline(mi, k.made, gone)
	mi.set_instance_shader_parameter("aether", 1.0 if k.el == AETHER else 0.0)
	if o == null: return
	var step := clampi(ceili(gone * GONE), 0, GONE)
	o.visible = (k.tier > 0 or k.stage > 0) and step < GONE
	if not o.visible: return
	for i in o.mesh.get_surface_count():
		var m := metal(k.tier, step) if o.mesh.surface_get_name(i) == "metal" else energy(k, step, faint)
		if o.get_surface_override_material(i) != m: o.set_surface_override_material(i, m)

# the edge of a top roll: one more mesh on the unit's skeleton, only for those that have it
static func _outline(mi: MeshInstance3D, made: int, gone: float) -> void:
	var o: MeshInstance3D = mi.get_parent().get_node_or_null("Edge")
	if made < MASTER:
		if o: o.visible = false
		return
	if o == null:
		o = MeshInstance3D.new(); o.name = "Edge"
		o.mesh = hull(mi.mesh); o.skin = mi.skin; o.transform = mi.transform
		o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.get_parent().add_child(o)
		o.skeleton = mi.skeleton
	var step := clampi(ceili(gone * GONE), 0, GONE)
	o.visible = step < GONE
	o.material_override = edge(made, step)
# a unit model's hull, made once (about 5 ms), when a top roll first needs it
static var _hulls := {}           # the mesh's path -> its hull
static func hull(m: Mesh) -> ArrayMesh:
	var k := m.resource_path if m.resource_path != "" else str(m.get_instance_id())
	if not _hulls.has(k): _hulls[k] = hull_of(m)
	return _hulls[k]
