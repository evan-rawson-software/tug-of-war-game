# The Golden Blade as you see it (the rules are in sim/blade.gd): a sword as tall as a man, stuck in the middle of the lane, over the head of
# whoever holds it, and on its way from one to the next. While you build it stands before the tower of the side whose unit brings it next.
# Drawn from st.blade; it changes nothing there. The model is made here.
extends Node3D

const L := preload("res://godot/battle/battle_lane.gd")
const GOLD := Color("#ffd24a")
const FLY := 0.38        # seconds from one place to the next
const HOME := 5.0        # how far before the tower it waits for the next round
const LONG := 3.1        # from the pommel to the point
const SIZE := 1.35

signal taken(team: int, at: Vector3)

var fx
var units
var way
var _model: Node3D
var _id := 0             # who has it: a unit's id, 0 for nobody
var _spot := Vector3.ZERO
var _from := Transform3D.IDENTITY
var _t := FLY
var _first := true
var _glint := 0.0

func setup(f, u) -> void:
	fx = f; units = u
	_model = Node3D.new(); _model.name = "Sword"; add_child(_model)
	for x in parts():
		var m := MeshInstance3D.new(); m.mesh = x[0]; m.material_override = x[1]
		_model.add_child(m)

# ---------- the model: point up, its grip's middle at the origin ----------
static var _parts := []
static func parts() -> Array:
	if _parts.size(): return _parts
	var ink := StandardMaterial3D.new()
	ink.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; ink.albedo_color = Color("#1a0f08"); ink.cull_mode = BaseMaterial3D.CULL_FRONT
	ink.grow = true; ink.grow_amount = 0.045
	var made := func(c: Color, shine: float, st: SurfaceTool) -> Array:
		var m := StandardMaterial3D.new()
		m.albedo_color = c; m.roughness = 0.42; m.metallic = 0.15; m.emission_enabled = true; m.emission = c; m.emission_energy_multiplier = shine; m.cull_mode = BaseMaterial3D.CULL_DISABLED
		m.next_pass = ink
		st.generate_normals()
		return [st.commit(), m]
	var tool := func() -> SurfaceTool:
		var s := SurfaceTool.new(); s.begin(Mesh.PRIMITIVE_TRIANGLES); s.set_smooth_group(-1); return s
	# the blade: a ridge down its middle on both sides, broad at the guard, waisted, broad again before the point
	var b: SurfaceTool = tool.call()
	_ridged(b, [[0.34, 0.25], [0.75, 0.19], [1.75, 0.27], [2.55, 0.0]], 0.085)
	# the guard: two arms that rise at their ends
	var g: SurfaceTool = tool.call()
	for s in [1.0, -1.0]:
		_bar(g, Vector3(0, 0.26, 0), Vector3(0.44 * s, 0.30, 0), 0.13, 0.10)
		_bar(g, Vector3(0.40 * s, 0.28, 0), Vector3(0.66 * s, 0.50, 0), 0.10, 0.05)
	_bar(g, Vector3(0, -0.42, 0), Vector3(0, -0.26, 0), 0.13, 0.10)
	_bar(g, Vector3(0, -0.50, 0), Vector3(0, -0.42, 0), 0.07, 0.13)
	var h: SurfaceTool = tool.call()
	_bar(h, Vector3(0, -0.28, 0), Vector3(0, 0.22, 0), 0.075, 0.085)
	var r: SurfaceTool = tool.call()
	_gem(r, Vector3(0, 0.29, 0), 0.13, 0.17)
	_parts = [made.call(Color("#ffcf3f"), 0.55, b), made.call(Color("#e08f1c"), 0.35, g), made.call(Color("#7a2f1a"), 0.1, h), made.call(Color("#e8392c"), 0.8, r)]
	return _parts

# a flat blade: rows of [height, half its width], thick at the ridge
static func _ridged(s: SurfaceTool, rows: Array, thick: float) -> void:
	for i in rows.size() - 1:
		var a: Array = rows[i]; var c: Array = rows[i + 1]
		var ta: float = thick if a[1] > 0.0 else 0.0; var tc: float = thick if c[1] > 0.0 else 0.0
		for side in [1.0, -1.0]:
			for face in [1.0, -1.0]:
				var q := [Vector3(0, a[0], ta * face), Vector3(a[1] * side, a[0], 0), Vector3(c[1] * side, c[0], 0), Vector3(0, c[0], tc * face)]
				_quad(s, q, side * face < 0)

static func _quad(s: SurfaceTool, q: Array, flip: bool) -> void:
	for t in [[0, 1, 2], [0, 2, 3]]:
		if flip: t = [t[0], t[2], t[1]]
		for k in t: s.add_vertex(q[k])

# a six-sided rod from a to b, ra and rb thick
static func _bar(s: SurfaceTool, a: Vector3, b: Vector3, ra: float, rb: float) -> void:
	var d := (b - a).normalized()
	var u := d.cross(Vector3.BACK).normalized(); var v := Vector3.BACK
	for i in 6:
		var p := TAU * i / 6.0; var q := TAU * (i + 1) / 6.0
		var x := u * cos(p) + v * sin(p); var y := u * cos(q) + v * sin(q)
		_quad(s, [a + x * ra, a + y * ra, b + y * rb, b + x * rb], false)
		for t in [[a, a + y * ra, a + x * ra], [b, b + x * rb, b + y * rb]]: for k in t: s.add_vertex(k)

static func _gem(s: SurfaceTool, at: Vector3, r: float, deep: float) -> void:
	for face in [1.0, -1.0]:
		for i in 6:
			var p := TAU * i / 6.0; var q := TAU * (i + 1) / 6.0
			var t := [at + Vector3(0, 0, deep * face), at + Vector3(cos(p), sin(p), 0) * r, at + Vector3(cos(q), sin(q), 0) * r]
			if face > 0: t = [t[0], t[2], t[1]]
			for k in t: s.add_vertex(k)

# ---------- every frame ----------
# where it is now when it isn't on its way
func _place(st: Dictionary) -> Transform3D:
	var b: Dictionary = st.blade
	var r = units.recs.get(_id) if _id else null
	if r != null:
		var at := Vector3(r.x, units.top_of(r) + 1.25, r.z)
		var lean: float = -0.18 if r.side == 0 else 0.18
		lean += (-1.15 if r.side == 0 else 1.15) * r.aw      # it strikes as he does
		return Transform3D(Basis(Vector3(0, 0, 1), lean), at)
	var x := L.wx(HOME if st.sides[b.own].team == 0 else st.laneLen - HOME) if b.own >= 0 else L.wx(b.pos)
	var z: float = 0.0 if b.own >= 0 else way.z(b.pos, b.lat)
	return Transform3D(Basis(Vector3(0, 0, 1), PI - 0.16), Vector3(x, 1.75, z))   # its point in the ground

func tick(st: Dictionary, sdt: float, rdt: float) -> void:
	visible = st.has("blade") and st.phase != "over" or _id != 0 and st.has("blade")
	if not visible: return
	var b: Dictionary = st.blade
	var id: int = b.by.id if b.by != null else 0
	var key := Vector3(id, b.pos if id == 0 else 0.0, b.own)
	if id and units.recs.get(id) == null: return
	if key != _spot or _first:
		_from = _model.transform; _t = 0.0 if not _first else FLY
		_spot = key; _id = id
		if id and not _first: taken.emit(units.recs[id].side, _from.origin)
		_first = false
	var to := _place(st)
	var dt := sdt if st.phase == "combat" else rdt
	_t = minf(FLY, _t + dt)
	var k := _t / FLY
	if k < 1.0:
		var e := smoothstep(0.0, 1.0, k)
		var p := _from.origin.lerp(to.origin, e) + Vector3.UP * 4.0 * k * (1.0 - k) * (1.0 + 0.12 * _from.origin.distance_to(to.origin))
		var q := _from.basis.get_rotation_quaternion().slerp(to.basis.get_rotation_quaternion(), e)
		_model.transform = Transform3D(Basis(q) * Basis(Vector3(0, 0, 1), -TAU * e), p)
		if dt > 0.0: fx.sparks(p, GOLD, 2, 1.6, 0.45, 0.13, -1.0)
		if k + dt / FLY >= 1.0 and id:
			fx.flash(to.origin, GOLD, 3.0 if fx.calm else 5.0, 0.35); fx.sparks(to.origin, GOLD, 22, 6.0, 0.7, 0.14, -3.0)
	else: _model.transform = to
	_model.scale = Vector3.ONE * SIZE
	if id == 0 and k >= 1.0:      # where it stands: a pool of light and a ring, so that it is seen in any crowd
		units.light.add(Vector3(to.origin.x, 0.046, to.origin.z), 5.2, Color(GOLD, 0.55))
		fx.rings.add(Vector3(to.origin.x, 0.05, to.origin.z), 2.6, Color(GOLD, 0.95))
		fx.shadows.add(Vector3(to.origin.x, 0.035, to.origin.z), 1.5, Color(1, 1, 1, 0.8))
	_glint -= rdt
	if _glint <= 0.0 and not fx.calm:
		_glint = 0.9
		fx.sparks(_model.transform * Vector3(0, 1.4, 0), GOLD, 2, 0.8, 0.8, 0.10, -0.4)
