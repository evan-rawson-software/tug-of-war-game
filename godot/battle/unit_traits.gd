# How a unit shows the trait its building was found with (RUN.TRAITS): one simple part on its body, the same on every unit, and a thin
# ring at its feet, both in the trait's colour (trait_mark.gd). Thorns: a band of spikes. Shielded: a clear bubble, while it has any
# shield left. Volatile: three lit bombs. Freezing: ice on its shoulders. Vampiric: drops of blood that circle it. Splitting: a jagged crack
# round its middle, where it will come apart. (docs/unit-looks.md)
# A trait is one mesh and one MultiMesh, however many units have it. The parts ride on the chest bone and take their size from the
# model's own chest and shoulders (fit()), so nothing is set by hand per unit.
extends Node3D

const Looks := preload("res://godot/battle/unit_looks.gd")
const TraitMark := preload("res://godot/ui/core/trait_mark.gd")
const FILL := preload("res://godot/battle/shaders/trait_fill.gdshader")
const LINE := preload("res://godot/battle/shaders/trait_line.gdshader")
const SHELL := preload("res://godot/battle/shaders/trait_shell.gdshader")
const IDS := ["thorns", "shielded", "volatile", "freezing", "vampiric", "splitting"]
const CHEST := ["chest", "rchest", "torso", "body"]
const GONE := 0.18                # seconds the parts take to go when their unit falls, and the bubble to pop

# the trait a unit has, "" for none
static func of(u) -> String:
	for id in IDS: if u.traits.has(id): return id
	return ""

# ---------- where the parts go on a model ----------
class Fit:
	var bone := -1                # the bone they ride on
	var seat := Transform3D()     # from that bone to the middle of the chest, unturned
	var way := Transform3D()      # from the skeleton to the model's root
	var half := Vector3.ONE       # half the chest's width with the shoulders, its height and its depth
	var size := 0.4               # how big a part is
	var mid := Vector3.ZERO       # the bubble's middle, from the model's root, and its radii
	var shell := Vector3.ONE

# n: the model; mi: its mesh as it is drawn; box: the whole model's; crown: the top of its head
static func fit(n: Node3D, mi: MeshInstance3D, sk: Skeleton3D, box: AABB, crown: float, flyer: bool) -> Fit:
	var F := Fit.new()
	var B := Looks._bones(mi, sk)
	var nm := ""
	for c in CHEST: if nm == "" and B.has(c) and B[c].box != null: nm = c
	var cb: AABB = Looks._core(B[nm].v, 0.03) if nm != "" else box
	var wide := cb.size.x * 0.5
	var arms := false
	for pair in Looks.ARMS:
		for a in pair:
			if not B.has(a) or B[a].box == null: continue
			var ab := Looks._core(B[a].v, 0.05)
			wide = maxf(wide, maxf(absf(ab.position.x - cb.get_center().x), absf(ab.end.x - cb.get_center().x)) * 0.92); arms = true
	F.half = Vector3(wide, cb.size.y * 0.5, clampf(cb.size.z * 0.5, wide * 0.6, wide * 1.7))
	if nm == "rchest": F.half *= 1.2      # a rider is small for the beast it sits on
	F.size = clampf(sqrt(F.half.x * minf(F.half.z, F.half.x)) * (1.25 if nm == "rchest" else 1.0), 0.36, 0.72)      # a small unit's parts are big for it, so they read
	var c := cb.get_center()
	F.half.y = minf(F.half.y, maxf(0.2, (crown + 0.6 - c.y - F.size * 1.65) / 0.75))      # nothing stands high over a low, broad one
	F.bone = sk.find_bone(nm)
	var p: Node3D = sk
	while p != n and p != null: F.way = p.transform * F.way; p = p.get_parent_node_3d()
	F.seat = (sk.get_bone_global_rest(F.bone).affine_inverse() if F.bone >= 0 else Transform3D()) * Transform3D(Basis(), c)
	var low := maxf(0.0, box.position.y) if flyer else 0.0
	var ry := maxf(0.4, (maxf(crown, cb.end.y) + 0.12 - low) * 0.54)
	var rx := maxf(ry * (1.2 if flyer else 0.74), wide * (1.3 if arms else 1.6))
	var rz := rx if arms else maxf(rx, box.size.z * 0.5)
	F.shell = Vector3(rx, ry, rz)
	F.mid = Vector3(c.x, low + ry * 0.96, c.z if arms else box.get_center().z)
	return F

# ---------- the parts ----------
class Geo:
	var v := PackedVector3Array(); var n := PackedVector3Array(); var c := PackedColorArray(); var at := PackedVector3Array(); var id := PackedVector2Array()
	var col := Color.WHITE; var here := Vector3.ZERO; var k := 0.0
	func tri(a: Vector3, b: Vector3, d: Vector3, aa = null, ab = null, ad = null) -> void:
		var nn: Vector3 = (b - a).cross(d - a).normalized() if aa == null else ((b + ab) - (a + aa)).cross((d + ad) - (a + aa)).normalized()
		for q in [[a, aa], [d, ad], [b, ab]]: v.append(q[0]); n.append(nn); c.append(col); at.append(here if q[1] == null else q[1]); id.append(Vector2(k, 0))
	# a cone of `seg` sides from o along d
	func cone(o: Vector3, d: Vector3, r: float, seg := 5, flat_ := 1.0) -> void:
		var x := d.cross(Vector3.UP if absf(d.normalized().y) < 0.9 else Vector3.RIGHT).normalized(); var y := x.cross(d).normalized()
		for i in seg:
			var p := []
			for j in 2: var an := TAU * (i + j) / seg; p.append(o + (x * cos(an) + y * sin(an) * flat_) * r)
			tri(p[0], o + d, p[1]); tri(p[0], p[1], o)
	# a crystal: a prism with a point at each end (point: that one's colour, for a flame)
	func gem(o: Vector3, d: Vector3, r: float, seg := 5, point = null) -> void:
		var x := d.cross(Vector3.BACK).normalized(); var y := x.cross(d).normalized(); var w := o + d * 0.55
		for i in seg:
			var p := []; var q := []
			for j in 2:
				var an := TAU * (i + j) / seg; var e := (x * cos(an) + y * sin(an)) * r
				p.append(o + e * 0.55); q.append(w + e)
			tri(p[0], q[0], q[1]); tri(p[0], q[1], p[1]); tri(p[0], p[1], o - d * 0.1)
			var was := col
			if point != null: col = point
			tri(q[0], o + d, q[1]); col = was
	# a ball, or with `drip` a drop hanging from a point that high
	func ball(o: Vector3, r: float, drip := 0.0, seg := 10, rows := 6) -> void:
		var put := func(i: int, j: int) -> Vector3:
			var e := PI * i / rows - PI / 2; var an := TAU * j / seg; var up := sin(e) * r; var w := cos(e) * r
			if drip > 0.0 and up > 0.0: up = r * drip * (float(i) / rows - 0.5) * 2.0; w = r * pow(1.0 - (float(i) / rows - 0.5) * 2.0, 0.9)
			return o + Vector3(cos(an) * w, up, sin(an) * w)
		for i in rows:
			for j in seg:
				if i > 0: tri(put.call(i, j), put.call(i + 1, j), put.call(i, j + 1))
				if i < rows - 1: tri(put.call(i, j + 1), put.call(i + 1, j), put.call(i + 1, j + 1))
	func mesh() -> ArrayMesh:
		# the pen line grows along the corners' mean normals
		var sum := {}; var keys := []
		for i in v.size():
			var q := (v[i] + at[i] * 7.0).snappedf(0.002); keys.append(q); sum[q] = sum.get(q, Vector3.ZERO) + n[i]
		var t := PackedFloat32Array(); var a0 := PackedFloat32Array(); var c1 := PackedFloat32Array()
		for i in v.size():
			var m: Vector3 = sum[keys[i]].normalized()
			t.append_array([m.x, m.y, m.z, 1.0]); a0.append_array([at[i].x, at[i].y, at[i].z]); c1.append_array([c[i].r, c[i].g, c[i].b, c[i].a])
		var a := []; a.resize(Mesh.ARRAY_MAX)
		a[Mesh.ARRAY_VERTEX] = v; a[Mesh.ARRAY_NORMAL] = n; a[Mesh.ARRAY_TANGENT] = t; a[Mesh.ARRAY_TEX_UV] = id; a[Mesh.ARRAY_CUSTOM0] = a0; a[Mesh.ARRAY_CUSTOM1] = c1   # (not COLOR: OpenGL multiplies that by an instance colour nobody set)
		var m := ArrayMesh.new()
		m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, (Mesh.ARRAY_CUSTOM_RGB_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT) | (Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM1_SHIFT))
		return m

static var _meshes := {}
static func mesh(id: String) -> Mesh:
	if _meshes.has(id): return _meshes[id]
	var g := Geo.new(); var hue := TraitMark.colour(id)
	match id:
		"shielded":
			var s := SphereMesh.new(); s.radius = 1.0; s.height = 2.0; s.radial_segments = 28; s.rings = 16
			_meshes[id] = s
			return s
		"thorns":     # a band round the chest with eight spikes, long and short in turn
			var up := 0.35
			g.col = Color("#6d4129")
			for i in 16:
				var A := Vector3(cos(TAU * i / 16.0), up, sin(TAU * i / 16.0)); var C := Vector3(cos(TAU * (i + 1) / 16.0), up, sin(TAU * (i + 1) / 16.0))
				var da := Vector3(A.x, 0, A.z); var dc := Vector3(C.x, 0, C.z)
				var ring := func(d: Vector3) -> Array: return [d * 0.28 + Vector3(0, 0.0, 0), Vector3(0, 0.17, 0) + d * 0.1, d * -0.05, Vector3(0, -0.17, 0) + d * 0.1]
				var P: Array = ring.call(da); var Q: Array = ring.call(dc)
				for j in 4:
					var m := (j + 1) % 4
					g.tri(P[j], P[m], Q[j], A, A, C); g.tri(P[m], Q[m], Q[j], A, C, C)
			for i in 8:
				var an := TAU * (i + 0.5) / 8.0; var d := Vector3(cos(an), 0, sin(an))
				g.col = hue; g.k = i; g.here = Vector3(d.x, up, d.z)
				g.cone(d * 0.12, (d + Vector3(0, 0.42 if i % 2 else 0.2, 0)).normalized() * (1.75 if i % 2 else 1.35), 0.3)
		"volatile":   # three bombs, their fuses lit
			for i in 3:
				var an := TAU * i / 3.0 + PI / 2 + PI / 3; var d := Vector3(cos(an), 0, sin(an))
				g.k = i; g.here = Vector3(d.x * 0.9, 0.1, d.z * 0.9)
				var o := d * 0.5
				g.col = Color("#4a4560"); g.ball(o, 0.62)
				g.col = Color("#8f86a8"); g.cone(o + Vector3(0, 0.52, 0), Vector3(0, 0.36, 0), 0.26, 6)
				g.col = Color("#ff7a1a", 0.5); g.gem(o + Vector3(0, 0.78, 0), Vector3(0, 0.95, 0), 0.34, 6, Color("#ffe66a", 0.5))
		"freezing":   # a cluster of ice on each shoulder
			for sx in [-1.0, 1.0]:
				g.here = Vector3(sx * 0.72, 0.75, 0); g.k = sx
				for q in [[0.28, 1.7, 0.0, 0.32], [0.95, 1.2, 0.55, 0.25], [0.75, 1.3, -0.6, 0.27], [1.6, 0.85, 0.05, 0.22]]:
					g.col = hue if q[1] < 1.6 else Color("#dcfaff")
					g.gem(Vector3(sx * q[0] * 0.18, -0.12, q[2] * 0.35), Vector3(sx * q[0], 1.0, q[2]).normalized() * q[1], q[3])
		"vampiric":   # four drops of blood
			for i in 4:
				var an := TAU * i / 4.0 + 0.4; var d := Vector3(cos(an), 0, sin(an))
				g.k = i; g.here = Vector3(d.x, 0.55, d.z)
				var o := d * 0.75
				g.col = Color("#e3224f"); g.ball(o, 0.34, 2.6)
				g.col = Color("#ffd3dc", 0.0); g.ball(o + Vector3(-0.13, 0.02, 0.24), 0.1, 0.0, 6, 4)
		"splitting":  # a jagged band over its shoulders and under its chest: the crack it will break along
			var n := 14
			var at := func(i: int) -> Vector3:   # round the chest from side to side, squarer than a circle, so it clears the shoulders
				var c := cos(TAU * i / n); var s := sin(TAU * i / n)
				return Vector3(signf(c) * pow(absf(c), 0.7) * 1.06, signf(s) * pow(absf(s), 0.7) * 1.12, 0)
			var ring := func(i: int) -> Array:
				var d: Vector3 = at.call(i).normalized(); var z := 0.32 if i % 2 else -0.32
				return [d * 0.30 + Vector3(0, 0, z), Vector3(0, 0, z + 0.30) + d * 0.08, d * -0.05 + Vector3(0, 0, z), Vector3(0, 0, z - 0.30) + d * 0.08]
			g.col = hue
			for i in n:
				var A: Vector3 = at.call(i); var C: Vector3 = at.call(i + 1); var P: Array = ring.call(i); var Q: Array = ring.call(i + 1)
				for j in 4: var m := (j + 1) % 4; g.tri(P[j], Q[j], P[m], A, C, A); g.tri(P[m], Q[j], Q[m], A, C, C)
	_meshes[id] = g.mesh()
	return _meshes[id]

static var _mats := {}
static func material(id: String) -> ShaderMaterial:
	if _mats.has(id): return _mats[id]
	var m := ShaderMaterial.new()
	if id == "shielded":
		m.shader = SHELL; m.render_priority = 2; m.set_shader_parameter("col", TraitMark.colour(id))
	else:
		m.shader = FILL
		var l := ShaderMaterial.new(); l.shader = LINE; m.next_pass = l
		for q in [m, l]: q.set_shader_parameter("turning", 0.9 if id == "vampiric" else 0.0); q.set_shader_parameter("motion", 0.0 if _calm else 1.0)
	_mats[id] = m
	return m

# Calm effects: the fuses and the drops hold still
static var _calm := false
static func set_calm(on: bool) -> void:
	_calm = on
	for id in _mats: if id != "shielded": for q in [_mats[id], _mats[id].next_pass]: q.set_shader_parameter("motion", 0.0 if on else 1.0)

# ---------- all the units of a battle ----------
class Lot:                        # one trait's instances
	var mm := MultiMesh.new()
	var mmi := MultiMeshInstance3D.new()
	var buf := PackedFloat32Array()
	var n := 0
	var cap := 0
	func _init(shape: Mesh, mat: Material, room: int) -> void:
		mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; mm.mesh = shape
		mmi.multimesh = mm; mmi.material_override = mat; mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mmi.custom_aabb = AABB(Vector3(-200, -20, -200), Vector3(400, 80, 400)); mmi.visible = false
		grow(room)
	func grow(c: int) -> void: cap = c; mm.instance_count = c; buf.resize(c * 16)
	func add(b: Basis, o: Vector3, q: Vector3, w: float) -> void:
		if n >= cap: grow(cap * 2)
		var i := n * 16; var x := b.x; var y := b.y; var z := b.z
		buf[i] = x.x; buf[i + 1] = y.x; buf[i + 2] = z.x; buf[i + 3] = o.x
		buf[i + 4] = x.y; buf[i + 5] = y.y; buf[i + 6] = z.y; buf[i + 7] = o.y
		buf[i + 8] = x.z; buf[i + 9] = y.z; buf[i + 10] = z.z; buf[i + 11] = o.z
		buf[i + 12] = q.x; buf[i + 13] = q.y; buf[i + 14] = q.z; buf[i + 15] = w
		n += 1

var lots := {}
var usec := 0

func begin() -> void:
	usec = 0
	for q in lots.values(): q.n = 0

func _lot(id: String) -> Lot:
	if not lots.has(id): lots[id] = Lot.new(mesh(id), material(id), 16); add_child(lots[id].mmi)
	return lots[id]

# one unit's part. r: battle_units.gd Rec; F: its model's Fit; sdt: battle seconds since the last frame
func mark(r, F: Fit, sdt: float) -> void:
	var t0 := Time.get_ticks_usec()
	var node: Transform3D = r.node.transform
	var left: float = 1.0 - r.dying / GONE if r.dying >= 0 and not r.splits else 1.0
	if r.special == "shielded":
		r.shell = move_toward(r.shell, 1.0 if r.dying < 0 and r.u.shield > 0 else 0.0, sdt / GONE)
		if r.shell > 0.0:
			var up: bool = r.dying < 0 and r.u.shield > 0      # it swells out, and pops outward
			node = node.translated_local(F.mid)
			_lot("shielded").add(node.basis.scaled_local(F.shell * (0.75 + 0.25 * r.shell if up else 1.2 - 0.2 * r.shell)), node.origin, Vector3(r.shell, 0, 0), 0.0)
	elif left > 0.0:
		var x: Transform3D = node * F.way * (r.skel.get_bone_global_pose(F.bone) if F.bone >= 0 else Transform3D()) * F.seat
		_lot(r.special).add(x.basis, x.origin, F.half * left, F.size * left * (-1.0 if r.u.cloaked else 1.0))
	usec += Time.get_ticks_usec() - t0

func end() -> void:
	for q in lots.values():
		q.mm.visible_instance_count = q.n
		if q.n: q.mm.buffer = q.buf
		q.mmi.visible = q.n > 0

# the part on a model that stands on its own (a portrait)
static func wear(sk: Skeleton3D, F: Fit, id: String) -> Node3D:
	var lot := Lot.new(mesh(id), material(id), 1)
	lot.mmi.name = "Trait"; lot.mmi.visible = true; lot.mmi.custom_aabb = AABB(Vector3.ONE * -4, Vector3.ONE * 8)
	if id == "shielded":
		lot.add(Basis.from_scale(F.shell), F.mid, Vector3(1, 0, 0), 0.0)
		lot.mm.buffer = lot.buf
		sk.get_parent().add_child(lot.mmi)
		return lot.mmi
	lot.add(F.seat.basis, F.seat.origin, F.half, minf(F.size, 0.36))      # seen so close, a big unit's part would hide its face
	lot.mm.buffer = lot.buf
	var on := BoneAttachment3D.new(); on.name = "TraitSeat"
	sk.add_child(on); on.bone_idx = F.bone; on.add_child(lot.mmi)
	return lot.mmi
