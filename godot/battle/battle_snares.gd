# The Shade Imps' snares on the road (Abilities.laySnare, springSnares): two iron jaws lying open round a plate, which snap shut round
# whoever steps in and hold it. The plate and the ring are in the side's colour, and the plates differ in shape too, so it never
# takes colour to tell them apart: yours is a round one, the enemy's a cross. Lying there, nothing of a snare moves.
# Drawn from st.snares and the 'snap' events in st.fx; it changes neither.
extends Node3D

const L := preload("res://godot/battle/battle_lane.gd")
const Big := preload("res://godot/battle/tower_arrow.gd")
const Small := preload("res://godot/battle/small_shots.gd")
const SIZE := 0.82         # a snare's radius, in world units
const WIDE := 1.3          # Wide snares: this much bigger
const LAY := 0.25          # seconds it takes to unfold, to shut, and to drop away once it is over
const SHUT := 0.09
const DROP := 0.35
const OPEN := 0.12         # how far the jaws are up while it lies open, and shut (radians)
const UP := 1.35
const GRIP := 0.55        # and shut they stand this far apart (of its radius), before and behind the one they hold, so they show

var _jaws; var _plates; var _crosses     # Batch (battle_fx.gd), one draw call each
var _lying: Array = []     # [the snare, how long it has been there]
var _going: Array = []     # snares that went without catching anything: [their place, side, size, seconds, owner]
var _shut: Array = []      # sprung ones, each a Dictionary: see snap()

func setup(batch, ink := false) -> void:
	if ink:
		var im := Big.material()
		_jaws = batch.new(self, Big.mesh(Small.jaw()), im, 32, false); _plates = batch.new(self, Big.mesh(Small.plate()), im, 16, false); _crosses = batch.new(self, Big.mesh(Small.cross()), im, 16, false)
		return
	var m := StandardMaterial3D.new(); m.vertex_color_use_as_albedo = true; m.vertex_color_is_srgb = true; m.roughness = 0.55; m.metallic = 0.15
	var p := StandardMaterial3D.new(); p.vertex_color_use_as_albedo = true; p.vertex_color_is_srgb = true; p.roughness = 1.0
	_jaws = batch.new(self, _jaw(), m, 32, false)
	_plates = batch.new(self, _plate(), p, 16, false)
	_crosses = batch.new(self, _cross(), p, 16, false)

func clear() -> void:
	_lying.clear(); _going.clear(); _shut.clear()

# ---------- its parts ----------
static func _add(st: SurfaceTool, m: PrimitiveMesh, at: Transform3D, c: Color) -> void:
	var a: Array = m.get_mesh_arrays()
	var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]; var n: PackedVector3Array = a[Mesh.ARRAY_NORMAL]
	for i in a[Mesh.ARRAY_INDEX]:
		st.set_color(c); st.set_normal((at.basis * n[i]).normalized()); st.add_vertex(at * v[i])

# one jaw, lying flat to the right of its hinge (the z axis) with its teeth up; radius 1
static func _jaw() -> Mesh:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var iron := Color("#2b2534"); var edge := Color("#6d6480"); var tooth := Color("#efe3c2")
	var n := 7
	for i in n:
		var a0 := -PI / 2 + PI * i / n; var a1 := a0 + PI / n; var mid := (a0 + a1) / 2
		var box := BoxMesh.new(); box.size = Vector3(0.17, 0.11, 2.0 * sin(PI / n / 2) + 0.05)
		_add(st, box, Transform3D(Basis(Vector3.UP, -mid), Vector3(cos(mid), 0.055, sin(mid)) * Vector3(0.97, 1, 0.97)), iron)
		var top := BoxMesh.new(); top.size = Vector3(0.07, 0.03, 2.0 * sin(PI / n / 2) + 0.03)
		_add(st, top, Transform3D(Basis(Vector3.UP, -mid), Vector3(cos(mid) * 1.02, 0.12, sin(mid) * 1.02)), edge)
		var t := CylinderMesh.new(); t.top_radius = 0.0; t.bottom_radius = 0.12; t.height = 0.46; t.radial_segments = 4; t.rings = 1
		_add(st, t, Transform3D(Basis(Vector3.UP, -mid) * Basis(Vector3.BACK, -0.75), Vector3(cos(mid) * 1.0, 0.27, sin(mid) * 1.0)), tooth)
	return st.commit()

static func _plate() -> Mesh:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var c := CylinderMesh.new(); c.top_radius = 0.46; c.bottom_radius = 0.54; c.height = 0.12; c.radial_segments = 16; c.rings = 1
	_add(st, c, Transform3D(Basis(), Vector3(0, 0.06, 0)), Color.WHITE)
	return st.commit()

static func _cross() -> Mesh:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for k in 2:
		var b := BoxMesh.new(); b.size = Vector3(1.5, 0.12, 0.3)
		_add(st, b, Transform3D(Basis(Vector3.UP, PI / 4 + k * PI / 2), Vector3(0, 0.06 + 0.004 * k, 0)), Color.WHITE)
	return st.commit()

# ---------- every frame ----------
# rings: the batch flat rings go in (battle_fx.gd)
func update(st: Dictionary, units, rings, sdt: float, rdt: float) -> void:
	var on: Array = st.get("snares", [])
	var dt := sdt if st.phase == "combat" else rdt     # one that is unfolding, shut or dropping as a round ends finishes
	var keep := []
	for q in _lying:
		if on.any(func(s): return is_same(s, q[0])): keep.append([q[0], q[1] + dt]); continue
		if not st.fx.any(func(f): return f.k == "ab" and f.a == "snap" and f.b.pos == q[0].pos and f.b.lat == q[0].lat):
			_going.append([_place(q[0]), 1 - int(q[0].foe), _size(q[0].wide), 0.0, int(q[0].owner)])
	for s in on:
		if not keep.any(func(q): return is_same(s, q[0])): keep.append([s, 0.0])
	_lying = keep
	_jaws.begin(); _plates.begin(); _crosses.begin()
	for q in _lying:
		var k := clampf(q[1] / LAY, 0.0, 1.0); k = 1.0 - (1.0 - k) * (1.0 - k)
		var side := 1 - int(q[0].foe)
		_draw(_place(q[0]), side, _col(units, side, int(q[0].owner)), _size(q[0].wide) * (0.5 + 0.5 * k), lerpf(UP, OPEN, k), rings, k)
	for q in _going: q[3] += dt
	_going = _going.filter(func(q): return q[3] < DROP)
	for q in _going: _draw(q[0], q[1], _col(units, q[1], q[4]), q[2] * (1.0 - q[3] / DROP), OPEN, rings, 1.0 - q[3] / DROP)
	_shut = _shut.filter(func(s): return s.t < s.hold + DROP)
	for s in _shut:
		s.t += dt
		var r = units.recs.get(s.on)
		if r != null and r.dying < 0:
			var to := Vector3(r.x, 0, r.z)
			s.at = (s.from as Vector3).lerp(to, clampf(s.t / SHUT, 0.0, 1.0))
			s.size = lerpf(s.size, SIZE * clampf(maxf(r.size, units.top_of(r) / 2.1), 0.9, 1.8), clampf(dt * 10.0, 0.0, 1.0))
		var out := clampf((s.t - s.hold) / DROP, 0.0, 1.0)
		_draw(s.at, s.side, _col(units, s.side, s.owner), s.size * (1.0 - out), lerpf(OPEN, UP, clampf(s.t / SHUT, 0.0, 1.0)), rings, 1.0 - out)
	_jaws.end(); _plates.end(); _crosses.end()

# a snare shut on a unit: from where it lay, for as long as it holds
func snap(f: Dictionary) -> void:
	var p := way.at(f.b.pos, f.b.lat)
	var owner_of := int(f.s)
	for q in _lying:
		if q[0].pos == f.b.pos and q[0].lat == f.b.lat: owner_of = int(q[0].owner)
	_shut.append({"owner": owner_of, "on": int(f.on), "side": int(f.s), "from": p, "at": p, "size": SIZE, "hold": float(f.t), "t": 0.0})

# in co-op each player's own colour on your side, as the units' rings have it
static func _col(units, side: int, owner_of: int) -> Color:
	return Color(L.player_col(owner_of >> 1)) if units.player_cols and side == 0 else units.team_col(side)

var way := L.Way.new()          # where the lanes lie (battle_view.gd sets it)
func _place(s: Dictionary) -> Vector3:
	return way.at(s.pos, s.lat)

static func _size(wide: bool) -> float:
	return SIZE * (WIDE if wide else 1.0)

func _draw(p: Vector3, side: int, c: Color, size: float, open: float, rings, a: float) -> void:
	if size <= 0.02: return
	var apart := GRIP * size * clampf((open - OPEN) / (UP - OPEN), 0.0, 1.0)
	for k in 2:   # the hinge runs along the lane, so that the shut jaws face the camera
		_jaws.add_xf(Transform3D((Basis(Vector3.UP, PI / 2 + k * PI) * Basis(Vector3.BACK, open)).scaled(Vector3.ONE * size), p + Vector3(0, 0.03, (2 * k - 1) * apart)), Color.WHITE)
	(_crosses if side else _plates).add_xf(Transform3D(Basis.from_scale(Vector3.ONE * size), p + Vector3(0, 0.02, 0)), c.darkened(0.15))
	rings.add_xf(Transform3D(Basis.from_scale(Vector3(size * 2.75, 1, size * 2.75)), p + Vector3(0, 0.07, 0)), Color(c.lightened(0.15), 0.9 * a))
