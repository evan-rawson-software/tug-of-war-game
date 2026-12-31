# The collar of a tamed unit (Fenja Wildwhistle's): a broad band in its new side's colour with gold rims, pale paw prints and a big round
# bell in front. The same on every unit and in every art set. (docs/unit-looks.md)
# One mesh and one MultiMesh, however many units wear it, made as the traits' parts are (unit_traits.gd). It rides on the neck or the head
# and takes its place and size from slices through the model there (fit()), so nothing is set by hand per unit.
extends Node3D

const Looks := preload("res://godot/battle/unit_looks.gd")
const Traits := preload("res://godot/battle/unit_traits.gd")
const Ink := preload("res://godot/ink/ink.gd")
const FILL := preload("res://godot/battle/shaders/collar_fill.gdshader")
const LINE := preload("res://godot/battle/shaders/collar_line.gdshader")

# whether a unit is somebody's tamed beast (Sim.comeTamed)
static func of(u) -> bool: return u.tamed

# ---------- where it goes on a model ----------
class Fit:
	var bone := -1                # the bone it rides on
	var seat := Transform3D()     # from that bone to the collar's middle: y along the neck, z to its front
	var way := Transform3D()      # from the skeleton to the model's root
	var half := Vector2.ONE       # half the band's inner width and depth
	var size := 0.1               # half the band's height; the rest is cut to it
	var how := ""                 # which rule found it: neck, throat, body, barrel

# how much bigger than what it goes round, and its size against its own radius, the least and the most (metres of the model)
const LOOSE := 1.08
const BAND := 0.34
const LEAST := 0.085
const MOST := 0.26
const SLICES := 9

static func fit(n: Node3D, mi: MeshInstance3D, sk: Skeleton3D, box: AABB, crown: float) -> Fit:
	var F := Fit.new()
	var B := Looks._bones(mi, sk)
	var has := func(nm: String) -> bool: return B.has(nm) and B[nm].box != null
	var at := func(nm: String) -> Vector3: return sk.get_bone_global_rest(sk.find_bone(nm)).origin
	var p: Node3D = sk
	while p != n and p != null: F.way = p.transform * F.way; p = p.get_parent_node_3d()
	var low := maxf(0.0, box.position.y)
	var least := clampf((crown - low) * (0.075 if low > 0.8 else 0.052), LEAST, MOST * 0.6)      # a slim neck's collar is big for it, so it reads
	var on := ""; var o := Vector3.ZERO; var axis := Vector3.UP; var fore := Vector3.BACK; var c := Vector3.ZERO
	if has.call("neck"):          # a beast, not its rider: round the thick of its neck, mane and all
		var head := "nag" if has.call("nag") else "head"
		on = "neck"; F.how = "neck"
		o = at.call("neck"); axis = at.call(head) - o; var l := axis.length()
		axis = axis / l + Vector3.UP * 0.9      # held up a little more than the neck, so that the front and the bell show under the chin
		axis = Vector3(0, axis.y, axis.z).normalized(); fore = Vector3.RIGHT.cross(axis)
		var cut := slice(B, ["neck", "mane"], o, axis, fore, l * 0.3, l * 0.7)
		c = o + axis * cut[0] + Vector3.RIGHT * cut[1].get_center().x + fore * cut[1].get_center().y
		var nb: AABB = Looks._core(B.neck.v, 0.03)
		least = clampf(maxf(least, box.size.z * 0.038), LEAST, MOST * 0.6)      # a long beast is bigger than it is tall
		F.half = (cut[1].size * 0.5 * LOOSE).max(Vector2(nb.size.x * 0.46, nb.size.x * 0.38)).max(Vector2(least * 2.0, least * 1.6))
		for i in 4:                  # a broad head hung low would hide it: farther back
			if side_of(B[head].v, c, axis, fore, F.half.y) > F.half.x * 1.1: c -= Vector3(0, axis.y - 0.6, axis.z).normalized() * F.half.y * 0.25
		if has.call("chest"):        # a chest that swells round the neck there would swallow it
			var wide := side_of(B.chest.v, c, axis, fore, F.half.y * 0.5) * 0.86
			for nm in ["wool_L", "wool_R"]: if has.call(nm): wide = maxf(wide, side_of(B[nm].v, c, axis, fore, F.half.y))
			F.half.x = clampf(wide, F.half.x, F.half.x * 1.9); F.half.y = maxf(F.half.y, F.half.x * 0.72)
		F.size = clampf(sqrt(F.half.x * F.half.y) * BAND, least, MOST)
	elif (has.call("chest") or has.call("torso")) and has.call("head"):      # it rests on the shoulders, under the chin
		on = "head"; F.how = "throat"
		o = at.call("head"); var chest := "chest" if has.call("chest") else "torso"; var from: Vector3 = at.call(chest)
		axis = (o - from).normalized() + Vector3.UP * 0.8
		axis = Vector3(0, axis.y, axis.z).normalized(); fore = Vector3.RIGHT.cross(axis)
		var hb: AABB = Looks._core(B.head.v, 0.03); var cb: AABB = Looks._core(B[chest].v, 0.03)
		var cut := slice(B, ["head", "hood"], o, axis, fore, -0.05 * hb.size.y, 0.12 * hb.size.y)
		F.half = cut[1].size * 0.5 * LOOSE
		F.half.x = maxf(minf(F.half.x, cb.size.x * 0.6), minf(cb.size.x * 0.34, hb.size.x * 0.92))
		var deep: float = clampf(F.half.y, F.half.x * 0.85, F.half.x * 1.12)
		c = o + axis * cut[0] + fore * clampf(move_toward(cut[1].get_center().y, 0.0, maxf(0.0, F.half.y - deep)), deep * -0.6, deep * 0.6); F.half.y = deep      # a hood or a long jaw hangs over it
		F.size = clampf(sqrt(F.half.x * F.half.y) * BAND * 1.25, least, MOST)
		# how high the shoulders are where the band lies
		var up := PackedFloat32Array()
		for v in B[chest].v:
			var q: Vector3 = v - c; var e := (Vector2(q.x, q.dot(fore)) / (F.half + Vector2.ONE * F.size * 0.4)).length()
			if e > 0.75 and e < 1.2: up.append(q.dot(axis))
		if up.size(): up.sort(); c += axis * clampf(up[int(up.size() * 0.7)] + F.size * 0.6, F.size * -0.6, hb.size.y * 0.12)
	elif has.call("s0") and has.call("s1") and has.call("head"):      # a serpent, all coils: round the first of them, behind its head
		on = "s0"; F.how = "coil"
		o = at.call("s1"); axis = at.call("s0") - o; var l := axis.length()
		axis = axis / l + Vector3.UP * 1.2
		axis = Vector3(0, axis.y, axis.z).normalized(); fore = Vector3.RIGHT.cross(axis)
		F.half = Vector2.ONE * Looks._core(B.s0.v, 0.03).size.x * 0.62; c = o.lerp(at.call("s0"), 0.6)
		F.size = clampf(F.half.x * BAND, least, MOST)
	elif has.call("wheel_FL") and has.call("barrel"):      # a gun: round the barrel behind its mouth
		on = "barrel"; F.how = "barrel"
		var bb: AABB = Looks._core(B.barrel.v); var from: Vector3 = at.call("barrel"); o = from
		for i in 3:      # which way the barrel points: through the middle of a cut across it, near its mouth
			axis = (Vector3(0, o.y, o.z) - from).normalized() if i else Vector3.BACK; fore = Vector3.RIGHT.cross(axis)
			var cut := slice(B, ["barrel"], from, axis, fore, bb.size.z * 0.38, bb.size.z * 0.5)
			o = from + axis * cut[0] + fore * cut[1].get_center().y; F.half = cut[1].size * 0.5 * LOOSE
		if axis.y < 0.3: axis = Vector3(0, 0.3, axis.z).normalized(); fore = Vector3.RIGHT.cross(axis)      # a level barrel's sits a little askew, so that its front shows
		c = o; F.size = clampf(F.half.x * BAND * 1.2, least, MOST)
		axis = Vector3(0, maxf(axis.y, 0.25), axis.z).normalized(); fore = Vector3.RIGHT.cross(axis)      # a level barrel: tipped back, so that its front shows
	elif has.call("wheel_FL"):    # an engine: behind the skull or the ram at its front, as on a beast of burden
		on = "body"; F.how = "prow"
		var bb: AABB = Looks._core(B.body.v, 0.0); axis = Vector3(0, 0.6, 1).normalized(); fore = Vector3.RIGHT.cross(axis)
		o = Vector3(bb.get_center().x, 0, lerpf(bb.position.z, bb.end.z, 0.86))
		var cut := slice(B, ["body"], o, Vector3.BACK, Vector3.DOWN, -0.05, 0.05)
		c = o + Vector3.UP * -cut[1].get_center().y
		F.half = Vector2.ONE * minf(cut[1].size.x, cut[1].size.y) * 0.54; F.size = clampf(F.half.x * BAND, least, MOST)
	else:
		on = "body"; F.how = "body"
		var bb := Looks._core(B[on].v); c = bb.get_center()
		F.half = Vector2(bb.size.x, bb.size.z) * 0.5 * LOOSE
		F.size = clampf(sqrt(F.half.x * F.half.y) * BAND, least, MOST)
	F.half = F.half.max(Vector2.ONE * F.size * 1.25)
	F.bone = sk.find_bone(on)
	F.seat = sk.get_bone_global_rest(F.bone).affine_inverse() * Transform3D(Basis(Vector3.RIGHT, axis, fore), c)
	return F

# how far out to the sides something reaches in the collar's plane, near its middle
static func side_of(v: PackedVector3Array, c: Vector3, axis: Vector3, fore: Vector3, near: float) -> float:
	var out := 0.0
	for p in v:
		var q := p - c
		if absf(q.dot(axis)) < near and absf(q.dot(fore)) < near: out = maxf(out, absf(q.x))
	return out

# cuts across some bones' parts between lo and hi along the axis, and takes the narrowest: [how far along, its box across]
static func slice(B: Dictionary, skin: Array, o: Vector3, axis: Vector3, fore: Vector3, lo: float, hi: float) -> Array:
	var cuts := []
	for i in SLICES: cuts.append(PackedVector2Array())
	var step := (hi - lo) / (SLICES - 1)
	for nm in skin:
		if not B.has(nm) or B[nm].box == null: continue
		var v: PackedVector3Array = B[nm].v
		for i in range(0, v.size() - 2, 3):
			var q := [v[i] - o, v[i + 1] - o, v[i + 2] - o]; var t := [q[0].dot(axis), q[1].dot(axis), q[2].dot(axis)]
			var a := ceili((minf(t[0], minf(t[1], t[2])) - lo) / step); var b := floori((maxf(t[0], maxf(t[1], t[2])) - lo) / step)
			for k in range(maxi(a, 0), mini(b, SLICES - 1) + 1):
				var h := lo + k * step
				for j in 3:
					var m := (j + 1) % 3
					if (t[j] < h) == (t[m] < h): continue
					var x: Vector3 = q[j].lerp(q[m], (h - t[j]) / (t[m] - t[j]))
					cuts[k].append(Vector2(x.x, x.dot(fore)))
	var best := [0.0, Rect2(-0.12, -0.12, 0.24, 0.24)]; var least := 1e9
	for k in SLICES:
		if cuts[k].size() < 6: continue
		var r := Rect2(cuts[k][0], Vector2.ZERO)
		for q in cuts[k]: r = r.expand(q)
		if r.size.x + r.size.y < least: least = r.size.x + r.size.y; best = [lo + k * step, r]
	return best

# ---------- the collar ----------
const SEG := 16
const GOLD := "#ffc22a"
const BELL := 1.45               # its radius, in half band heights (and in collar_fill.gdshader)
static var _mesh: Mesh
static func mesh() -> Mesh:
	if _mesh: return _mesh
	var g := Traits.Geo.new()
	var gold := Color(GOLD); var team := Color(1, 1, 1, -1.0)
	# across the band: out and up in half band heights, and the colour of the strip to the next corner
	var P := [[0.0, -0.8, gold], [0.95, -1.22, gold], [1.2, -0.85, gold], [0.98, -0.68, team], [0.36, 0.72, gold], [0.52, 0.85, gold], [0.3, 1.22, gold], [0.0, 0.95, team]]
	for i in SEG:
		var a := Vector3(sin(TAU * i / SEG), 0, cos(TAU * i / SEG)); var b := Vector3(sin(TAU * (i + 1) / SEG), 0, cos(TAU * (i + 1) / SEG))
		for j in P.size():
			var m := (j + 1) % P.size()
			g.col = P[j][2]
			var pa: Vector3 = a * P[j][0] + Vector3(0, P[j][1], 0); var qa: Vector3 = a * P[m][0] + Vector3(0, P[m][1], 0)
			var pb: Vector3 = b * P[j][0] + Vector3(0, P[j][1], 0); var qb: Vector3 = b * P[m][0] + Vector3(0, P[m][1], 0)
			g.tri(pa, pb, qa, a, b, a); g.tri(qa, pb, qb, a, b, b)
	g.k = 1; g.here = Vector3(0, 0, 1); g.col = gold
	g.ball(Vector3(0, -BELL, 0), BELL, 0.0, 10, 7)
	_mesh = g.mesh()
	return _mesh

static var _mat: ShaderMaterial
static func material() -> ShaderMaterial:
	if _mat: return _mat
	_mat = ShaderMaterial.new(); _mat.shader = FILL
	var l := ShaderMaterial.new(); l.shader = LINE; _mat.next_pass = l
	set_calm(_calm); set_safe(_safe)
	return _mat

# Calm effects: the bell hangs still
static var _calm := false
static func set_calm(on: bool) -> void:
	_calm = on
	if _mat: for q in [_mat, _mat.next_pass]: q.set_shader_parameter("motion", 0.0 if on else 1.0)

# the colourblind-safe pair of team colours
static var _safe := false
static func set_safe(on: bool) -> void:
	_safe = on
	if _mat == null: return
	var c := PackedVector3Array()
	for side in 2 + Ink.Players.COLOURS.size(): for h in Ink.cloth(Ink.team_no(side, on)): var q := Color(h); c.append(Vector3(q.r, q.g, q.b))
	_mat.set_shader_parameter("team", c)
	var rims := PackedVector3Array()
	for side in 2 + Ink.Players.COLOURS.size(): var q := Color(GOLD if side != 1 or not on else "#fff0c4"); rims.append(Vector3(q.r, q.g, q.b))
	_mat.set_shader_parameter("rim", rims)

# ---------- all the units of a battle ----------
var lot: Traits.Lot
var usec := 0

func begin() -> void:
	usec = 0
	if lot: lot.n = 0

# one unit's collar. r: battle_units.gd Rec; F: its model's Fit; whose: battle_units.gd whose()
func mark(r, F: Fit, whose := 0) -> void:
	var left: float = 1.0 - r.dying / Traits.GONE if r.dying >= 0 and not r.splits else 1.0
	if left <= 0.0: return
	var t0 := Time.get_ticks_usec()
	if lot == null: lot = Traits.Lot.new(mesh(), material(), 16); add_child(lot.mmi)
	var x: Transform3D = r.node.transform * F.way * r.skel.get_bone_global_pose(F.bone) * F.seat
	lot.add(x.basis, x.origin, Vector3(F.half.x, F.half.y, F.size) * left, flags(whose, r.u.cloaked, r.id))
	usec += Time.get_ticks_usec() - t0

static func flags(side: int, cloaked := false, id := 0) -> float: return float(side + (8 if cloaked else 0) + 16 * (id % 16))

func end() -> void:
	if lot == null: return
	lot.mm.visible_instance_count = lot.n
	if lot.n: lot.mm.buffer = lot.buf
	lot.mmi.visible = lot.n > 0

# the collar on a model that stands on its own (a portrait, a card)
static func wear(sk: Skeleton3D, F: Fit, side := 0) -> Node3D:
	var one := Traits.Lot.new(mesh(), material(), 1)
	one.mmi.name = "Collar"; one.mmi.visible = true; one.mmi.custom_aabb = AABB(Vector3.ONE * -4, Vector3.ONE * 8)
	one.add(F.seat.basis, F.seat.origin, Vector3(F.half.x, F.half.y, F.size), flags(side))
	one.mm.buffer = one.buf
	var on := BoneAttachment3D.new(); on.name = "CollarSeat"
	sk.add_child(on); on.bone_idx = F.bone; on.add_child(one.mmi)
	return one.mmi
