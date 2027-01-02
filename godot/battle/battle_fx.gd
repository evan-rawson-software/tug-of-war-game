# Effects on the lane: sparks and glows, smoke and dust, lightning, the towers' big arrows,
# the casters' spell orbs, arrows and catapult stones in flight, bursts, ground fire and poison, blob shadows and rings.
# Everything is drawn in batches (one MultiMesh each), filled once a frame from plain lists: a whole battle's effects
# cost a handful of draw calls. Battle effects move on the battle's clock; campfire and tower smoke on the real one.
extends Node3D

const L := preload("res://godot/battle/battle_lane.gd")
const Big := preload("res://godot/battle/tower_arrow.gd")
const Small := preload("res://godot/battle/small_shots.gd")
const Units := preload("res://godot/battle/battle_units.gd")
const Weapon := preload("res://godot/battle/thrown_weapon.gd")
const RING := "loop"       # the bone Ixara's ring blade hangs on
const RING_SIZE := 1.35    # and how much larger it flies, to be seen
const TowerShot := preload("res://godot/battle/tower_shot.gd")
const Abilities := preload("res://godot/battle/battle_abilities.gd")
const Scars := preload("res://godot/battle/battle_scars.gd")
const Snares := preload("res://godot/battle/battle_snares.gd")
const Cart := preload("res://godot/battle/siege_cart.gd")
const Elements := preload("res://godot/battle/element_fx.gd")
const SPRITE := 0
const SPRITE_ADD := 1

# ---------- a batch of quads (or any mesh), one draw call ----------
class Batch:
	var mmi: MultiMeshInstance3D
	var mm: MultiMesh
	var buf := PackedFloat32Array()
	var n := 0
	var cap := 0
	var flat := false
	func _init(parent: Node3D, mesh: Mesh, mat: Material, start_cap: int, is_flat: bool) -> void:
		flat = is_flat
		mm = MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.mesh = mesh
		mmi = MultiMeshInstance3D.new(); mmi.multimesh = mm; mmi.material_override = mat
		mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mmi.custom_aabb = AABB(Vector3(-200, -20, -200), Vector3(400, 80, 400))
		parent.add_child(mmi)
		_grow(start_cap)
	func _grow(c: int) -> void:
		cap = c
		mm.instance_count = c
		buf.resize(c * 16)
	func begin() -> void:
		n = 0
	# a quad at p, size s (flat on the ground, or facing the camera)
	func add(p: Vector3, s: float, c: Color) -> void:
		if n >= cap: _grow(cap * 2)
		var o := n * 16
		buf[o] = s; buf[o + 1] = 0; buf[o + 2] = 0; buf[o + 3] = p.x
		buf[o + 4] = 0; buf[o + 5] = s; buf[o + 6] = 0; buf[o + 7] = p.y
		buf[o + 8] = 0; buf[o + 9] = 0; buf[o + 10] = s; buf[o + 11] = p.z
		buf[o + 12] = c.r; buf[o + 13] = c.g; buf[o + 14] = c.b; buf[o + 15] = c.a
		n += 1
	func add_xf(t: Transform3D, c: Color) -> void:
		if n >= cap: _grow(cap * 2)
		var o := n * 16
		var b := t.basis
		buf[o] = b.x.x; buf[o + 1] = b.y.x; buf[o + 2] = b.z.x; buf[o + 3] = t.origin.x
		buf[o + 4] = b.x.y; buf[o + 5] = b.y.y; buf[o + 6] = b.z.y; buf[o + 7] = t.origin.y
		buf[o + 8] = b.x.z; buf[o + 9] = b.y.z; buf[o + 10] = b.z.z; buf[o + 11] = t.origin.z
		buf[o + 12] = c.r; buf[o + 13] = c.g; buf[o + 14] = c.b; buf[o + 15] = c.a
		n += 1
	func end() -> void:
		mm.buffer = buf
		mm.visible_instance_count = n

class Part:
	var p: Vector3
	var v: Vector3
	var age := 0.0
	var life := 1.0
	var s0 := 1.0
	var s1 := 1.0
	var c: Color
	var a0 := 1.0
	var g := 0.0
	var drag := 0.0
	var real := false

var glow: Batch       # added light
var puff: Batch       # smoke and dust
var beam: Batch       # lightning
var shadows: Batch    # blob shadows (units)
var rings: Batch      # rings on the ground
var patches: Batch    # ground fire and poison
var arrows: Batch
var big: Batch         # the towers' big arrows (tower_arrow.gd)
var shells: Batch      # and what the others shoot (tower_shot.gd): a gun's shells and bangs, a spell's stars and rings
var bangs: Batch
var stars: Batch
var casts: Batch
var _leaving: Array = []      # the bangs and rings where shots leave: [{kind, p, d, s, t, col}]
var tower_kinds: Array = []   # how each player's shots look (TowerShot.kinds)
var stones: Batch
var links: Batch      # a Chain hook's chain, and the hook at its end
var hooks: Batch
var hammers: Batch    # a hero's hammer on its way (Hammer throw), the bolts of her Thunderclap, and the gold rings under heroes
var shocks: Batch
var crests: Batch
var bits := {}        # small things by name (small_shots.gd): the other heroes' leaf, ice, flake, lance, cog, cut; the Dragonkin's and Tidefolk's flame, coin, drop, joint, swell
var pops: Batch       # the burst of a unit that splits
var streaks: Batch    # what a unit that leaps out of its building draws behind it (entrances.gd)
var _glows: Array = []
var _puffs: Array = []
var _shots: Array = []
var _seen: Array = []
var team := 1         # how many players there are
var elements          # element_fx.gd: what a blow and a shot of each element look like
var power             # unit_power.gd: the bigger blows of high-level units
var calm := false     # Calm effects: softer flashes
var jolt := 0.0       # how far the ground shakes now, in world units (battle_view.gd moves the camera by it); never with Calm effects
signal heard(kind: String, at: Vector3)   # an effect with a sound started: an ability's name, tshot, tgun, tspell, zap, bolt, tower_hit, gate_gold, giant_up, or the Outpost's captured and captured_foe
var scars             # battle_scars.gd: the marks big attacks leave on the ground
var snares            # battle_snares.gd: the Shade Imps' snares on the road
var cart              # siege_cart.gd: the Siege Cart
signal ability_used(id: int)   # a unit's ability event started (the HUD's portrait replays its move)
var fx_usec := 0      # time spent in update() last frame
var abilities         # battle_abilities.gd: the units' ability effects and status markers
const GLOW_CAP := 900
const FAR_SHOT := 16.0   # a tower's shot that flies farther than this (Tower song) goes in an arc, with a long streak behind it
const PUFF_CAP := 420
const TOWER_STAGE := 3   # a tower with an element strikes with it as a unit of level 6 does

func _ready() -> void:
	var drawn: bool = Units.wanted_art() == "ink"      # Ink Legend's own smoke, small shots, chain, scars and snares
	var q := QuadMesh.new(); q.size = Vector2.ONE
	var flat := QuadMesh.new(); flat.size = Vector2.ONE; flat.orientation = PlaneMesh.FACE_Y
	glow = Batch.new(self, q, _sprite(SPRITE_ADD, "glow", true), 256, false)
	puff = Batch.new(self, q, _sprite(SPRITE, "puff_ink" if drawn else "puff", true), 128, false)
	shadows = Batch.new(self, flat, _sprite(SPRITE, "blob", false), 256, true)
	patches = Batch.new(self, flat, _sprite(SPRITE_ADD, "patch", false), 16, true)
	rings = Batch.new(self, flat, _sprite(SPRITE, "ring", false), 64, true)
	var bm := StandardMaterial3D.new(); bm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	bm.vertex_color_use_as_albedo = true; bm.vertex_color_is_srgb = true; bm.blend_mode = BaseMaterial3D.BLEND_MODE_ADD; bm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	var bx := BoxMesh.new(); bx.size = Vector3.ONE
	beam = Batch.new(self, bx, bm, 64, false)
	var am := StandardMaterial3D.new(); am.vertex_color_use_as_albedo = true; am.vertex_color_is_srgb = true
	var ink := Big.material()
	arrows = Batch.new(self, Big.mesh(Small.arrow()) if drawn else _arrow_mesh(), ink if drawn else am, 32, false)
	big = Batch.new(self, Big.mesh(), ink, 8, false)
	shells = Batch.new(self, Big.mesh(TowerShot.shell()), ink, 8, false); bangs = Batch.new(self, Big.mesh(TowerShot.bang()), ink, 8, false)
	stars = Batch.new(self, Big.mesh(TowerShot.star()), ink, 8, false); casts = Batch.new(self, Big.mesh(TowerShot.ring()), ink, 8, false)
	var sm := StandardMaterial3D.new(); sm.vertex_color_use_as_albedo = true; sm.vertex_color_is_srgb = true; sm.roughness = 0.9
	var ball := SphereMesh.new(); ball.radius = 1; ball.height = 2; ball.radial_segments = 10; ball.rings = 6
	stones = Batch.new(self, Big.mesh(Small.stone()) if drawn else ball, ink if drawn else sm, 16, false)
	var im := StandardMaterial3D.new(); im.vertex_color_use_as_albedo = true; im.vertex_color_is_srgb = true; im.roughness = 0.45; im.metallic = 0.2
	im.emission_enabled = true; im.emission = Color("#3c444c")   # pale steel with a dark edge: neither team's colour, and it reads on any ground
	var edge := StandardMaterial3D.new(); edge.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; edge.albedo_color = Color("#15181d"); edge.cull_mode = BaseMaterial3D.CULL_FRONT; edge.grow = true; edge.grow_amount = 0.05
	im.next_pass = edge
	links = Batch.new(self, Big.mesh(Small.link()) if drawn else _link_mesh(), ink if drawn else im, 32, false)
	hooks = Batch.new(self, Big.mesh(Small.hook()) if drawn else _hook_mesh(), ink if drawn else im, 4, false)
	hammers = Batch.new(self, Big.mesh(Small.hammer()), ink, 2, false); shocks = Batch.new(self, Big.mesh(Small.shock()), ink, 2, false); crests = Batch.new(self, Big.mesh(Small.crest()), ink, 4, true)
	pops = Batch.new(self, Big.mesh(Small.pop()), ink, 8, false)
	var small := {"leaf": Small.leaf(), "ice": Small.ice(), "flake": Small.flake(), "lance": Small.lance(), "cog": Small.cog(), "cut": Small.cut(),
		"flame": Small.flame(), "drop": Small.drop(), "coin": Small.coin(), "joint": Small.joint(), "swell": Small.swell()}
	for b in small: bits[b] = Batch.new(self, Big.mesh(small[b]), ink, 8, false)
	bits.spear = Batch.new(self, Big.mesh(Small.spear()), ink, 32, false); bits.harpoon = Batch.new(self, Big.mesh(Small.harpoon()), ink, 8, false)
	var tm := StandardMaterial3D.new(); tm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; tm.vertex_color_use_as_albedo = true; tm.vertex_color_is_srgb = true
	tm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; tm.depth_draw_mode = BaseMaterial3D.DEPTH_DRAW_DISABLED
	streaks = Batch.new(self, bx, tm, 32, false)
	shadows.mmi.material_override.render_priority = -5
	patches.mmi.material_override.render_priority = -4
	rings.mmi.material_override.render_priority = -3
	abilities = Abilities.new(self)
	elements = Elements.new(self)
	scars = Scars.new(); scars.name = "Scars"; scars.drawn = drawn; add_child(scars)
	snares = Snares.new(); snares.name = "Snares"; add_child(snares); snares.setup(Batch, drawn)
	cart = Cart.new(); cart.name = "Cart"; cart.fx = self; add_child(cart); cart.setup()

func _sprite(sh: int, tex: String, bb: bool) -> Material:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.vertex_color_use_as_albedo = true; m.vertex_color_is_srgb = true
	m.albedo_texture = load("res://godot/battle/textures/%s.png" % tex)
	m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	m.depth_draw_mode = BaseMaterial3D.DEPTH_DRAW_DISABLED
	if sh == SPRITE_ADD: m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	if bb:
		m.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
		m.billboard_keep_scale = true
	return m

static func _joined(parts: Array) -> Mesh:   # [mesh, Transform3D] each
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for p in parts:
		var a: Array = p[0].get_mesh_arrays()
		var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]; var nn: PackedVector3Array = a[Mesh.ARRAY_NORMAL]
		var nb: Basis = p[1].basis.inverse().transposed()
		for i in a[Mesh.ARRAY_INDEX]: st.set_color(Color.WHITE); st.set_normal((nb * nn[i]).normalized()); st.add_vertex(p[1] * v[i])
	return st.commit()

# one link of a chain, 1 long, along +y
static func _link_mesh() -> Mesh:
	var t := TorusMesh.new(); t.inner_radius = 0.3; t.outer_radius = 0.5; t.rings = 12; t.ring_segments = 6
	return _joined([[t, Transform3D(Basis(Vector3(0.62, 0, 0), Vector3(0, 0, 1), Vector3(0, -1, 0)), Vector3.ZERO)]])

# a grapnel, point first along +y: a shaft and three barbs bent back
static func _hook_mesh() -> Mesh:
	var shaft := CylinderMesh.new(); shaft.top_radius = 0.1; shaft.bottom_radius = 0.07; shaft.height = 0.9; shaft.radial_segments = 6
	var tip := CylinderMesh.new(); tip.top_radius = 0.0; tip.bottom_radius = 0.17; tip.height = 0.4; tip.radial_segments = 6
	var barb := CylinderMesh.new(); barb.top_radius = 0.0; barb.bottom_radius = 0.11; barb.height = 0.62; barb.radial_segments = 5
	var parts := [[shaft, Transform3D(Basis(), Vector3(0, -0.45, 0))], [tip, Transform3D(Basis(), Vector3(0, 0.15, 0))]]
	for i in 3:
		var b := Basis(Vector3.UP, i * TAU / 3.0) * Basis(Vector3(0, 0, 1), -2.5)
		parts.append([barb, Transform3D(b, Vector3(0, 0.02, 0) + b * Vector3(0, 0.3, 0))])
	return _joined(parts)

# an arrow: a wooden shaft, a steel tip, pale fletching, along +y
func _arrow_mesh() -> Mesh:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var parts := [[CylinderMesh.new(), Color("#7a5534"), Vector3.ZERO], [CylinderMesh.new(), Color("#c9ced3"), Vector3(0, 0.55, 0)], [BoxMesh.new(), Color("#e9e2d0"), Vector3(0, -0.38, 0)]]
	parts[0][0].top_radius = 0.03; parts[0][0].bottom_radius = 0.03; parts[0][0].height = 0.9; parts[0][0].radial_segments = 5
	parts[1][0].top_radius = 0.0; parts[1][0].bottom_radius = 0.07; parts[1][0].height = 0.2; parts[1][0].radial_segments = 5
	parts[2][0].size = Vector3(0.12, 0.16, 0.012)
	for p in parts:
		var a: Array = p[0].get_mesh_arrays()
		var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]; var nn: PackedVector3Array = a[Mesh.ARRAY_NORMAL]; var idx: PackedInt32Array = a[Mesh.ARRAY_INDEX]
		for i in idx:
			st.set_color(p[1]); st.set_normal(nn[i]); st.add_vertex(v[i] + p[2])
	return st.commit()

# a goblin's stone is down, or the battle is over
func _let_go(s: Dictionary) -> void:
	if s.has("rider"): s.riders.caught(s.rider); s.erase("rider")

func clear() -> void:
	for s in _shots: _let_go(s)
	_glows.clear(); _puffs.clear(); _shots.clear(); _leaving.clear(); _seen.clear(); jolt = 0.0
	if abilities: abilities.clear()
	if elements: elements.clear()
	if scars: scars.clear()
	if snares: snares.clear()
	if cart: cart.clear()

# something enormous sets its foot down, or falls: the picture shakes a little and settles
func shake(k: float) -> void:
	if not calm: jolt = maxf(jolt, k)

# ---------- particles ----------
func _emit(list: Array, cap: int, p: Vector3, v: Vector3, life: float, s0: float, s1: float, c: Color, a0: float, g: float, drag: float, real := false) -> void:
	if list.size() >= cap: list.pop_front()
	var q := Part.new()
	q.p = p; q.v = v; q.life = life; q.s0 = s0; q.s1 = s1; q.c = c; q.a0 = a0; q.g = g; q.drag = drag; q.real = real
	list.append(q)

func sparks(p: Vector3, col: Color, n: int, spd: float, life: float, size: float, grav := -6.0, up := 0.5) -> void:
	for i in n:
		var a := randf() * TAU; var e := randf() * PI - PI / 2; var v := spd * (0.4 + randf() * 0.8)
		_emit(_glows, GLOW_CAP, p, Vector3(cos(a) * cos(e) * v, absf(sin(e)) * v * up + v * 0.3, sin(a) * cos(e) * v), life * (0.6 + randf() * 0.6), size, size * 0.2, col, 1.0, grav, 2.0)

func flash(p: Vector3, col: Color, size: float, life: float) -> void:
	_emit(_glows, GLOW_CAP, p, Vector3.ZERO, life, size * 0.4, size * 0.6 if calm else size, col, 0.35 if calm else 0.9, 0, 0)

func puffs(p: Vector3, col: Color, n: int, size: float, life: float, spread := 0.4, rise := 0.8, a0 := 0.55) -> void:
	for i in n:
		var a := randf() * TAU
		_emit(_puffs, PUFF_CAP, p + Vector3(cos(a) * spread * randf(), 0, sin(a) * spread * randf()), Vector3(cos(a) * spread * 1.5, rise * (0.6 + randf() * 0.8), sin(a) * spread * 1.5), life * (0.7 + randf() * 0.6), size * 0.5, size * (1.2 + randf() * 0.5), col, a0, 0, 1.5)

func smoke(p: Vector3, col: Color, life: float, s0: float, s1: float, a0: float, v: Vector3) -> void:
	_emit(_puffs, PUFF_CAP, p, v, life, s0, s1, col, a0, 0.05, 0.4, true)

func ember(p: Vector3, col: Color, v: Vector3, life: float, size: float) -> void:
	_emit(_glows, GLOW_CAP, p, v, life, size, size * 0.3, col, 1.0, 0, 0.3, true)

func _step_parts(list: Array, sdt: float, rdt: float) -> void:
	var n := 0
	for i in list.size():
		var q: Part = list[i]
		var dt := rdt if q.real else sdt
		q.age += dt
		if q.age >= q.life: continue
		var dr := maxf(0.0, 1.0 - q.drag * dt)
		q.v.x *= dr; q.v.z *= dr; q.v.y = q.v.y * dr + q.g * dt
		q.p += q.v * dt
		q.p.y = maxf(0.05, q.p.y)
		list[n] = q; n += 1
	list.resize(n)

func _draw_parts(list: Array, b: Batch) -> void:
	for q in list:
		var k: float = q.age / q.life
		var s := lerpf(q.s0, q.s1, k)
		var a: float = q.a0 * (1 - k) * (1 - k * 0.3) * minf(1.0, q.age * 30 + 0.3)
		b.add(q.p, s * 2.0, Color(q.c, a))

# ---------- shots ----------
# One entry per shot in the air (sim.gd's Shot, in `shot`), drawn where the rules have it: it follows its target, comes down where
# that fell, and lands as the rules strike. kind: arrow, stone, orb, or a tower's: big (its arrow), gun or spell; r: who shot it (null for a tower), look: its rarity and level
# (unit_looks.gd): from level 4 its shots leave a trail of its element
signal landed(type: String, at: Vector3)   # a unit's shot has struck; type: as in battle_units.gd's `attacked`

# where the lanes lie (battle_view.gd sets it)
var way := L.Way.new():
	set(w): way = w; scars.way = w; snares.way = w

func _launch(f: Dictionary, units, towers: Array) -> void:
	var s := {"shot": f.shot, "kind": "orb", "r": null, "look": null, "t": 0.0, "dur": f.shot.dur, "tower": false, "hh": 0.0, "type": "", "el": -1, "sd": randf()}
	s.to = units.spot(Vector3(f.b.pos, f.b.lat, 3 if f.shot.giant else 2 if f.shot.tgt == null else 1 if f.shot.tgt.flying else 0), f.s)
	s.off = Vector3.ZERO
	if f.shot.missed():   # a blinded unit's shot goes into the ground beside its target
		s.off = Vector3(0.0, -s.to.y + 0.1, 1.3 if s.to.z < 0.0 else -1.3)
		s.to += s.off
	if f.k == "tshot":
		var how: String = TowerShot.kind(tower_kinds, f.s, f.shot.gun >> 1 if f.shot.gun >= 0 else -1)
		s.tower = true; s.kind = "big" if how == "arrow" else how; s.s = TowerShot.LONG[how]; s.hh = TowerShot.RISE[how]
		if f.s < towers.size() and towers[f.s] != null and towers[f.s].visible:
			var gun: int = f.shot.gun >> 1 if f.shot.gun >= 0 else -1   # co-op: whose shot it is
			s.from = towers[f.s].muzzle(maxi(0, gun), team if gun >= 0 else 1)
			s.col = Color(str(L.ECOL.get(f.get("el", ""), towers[f.s].T.glow)))   # its element's, once it has one: in co-op that of the player whose shot it is
		else:   # the unit stage has no tower of its own: the shot comes from over its shoulder, in the colour of the singer who called it
			s.from = s.to + Vector3(-15.0 if f.s == 0 else 15.0, 8.0, -3.0)
			s.col = Color(L.ECOL.get(abilities.last_song, L.TEAMS[f.s].glow))
		s.el = Elements.number(f.get("el", ""))
		if f.shot.gun >= 0 and f.get("el", "") == "": s.col = Color(L.player_col(f.shot.gun >> 1))   # co-op: in its player's colour, as its flash is
		var gone: float = s.from.distance_to(s.to)
		if gone > FAR_SHOT:
			s.far = true; s.s = TowerShot.LONG[how] * 1.2; s.hh = 0.0 if how == "gun" else minf(5.0, gone * 0.1)
		flash(s.from, s.col if f.shot.gun < 0 else Color(L.player_col(f.shot.gun >> 1)), 1.6, 0.18)
		if how != "arrow": _leave(s)
		heard.emit(TowerShot.HEARD[how], s.from)
		_shots.append(s)
		return
	s.from = way.at(f.a.pos, f.a.lat, 2.6 if f.fly else 1.6)
	s.col = Color(L.TEAMS[f.s].glow); s.s = 0.28
	var r = units.recs.get(f.id)
	if r != null:
		s.r = r; s.look = r.look; s.type = r.type; s.grand = r.grand; s.el = power.element(r) if power else -1
		s.col = Color(L.ECOL.get(r.u.se, L.FCOL.get(r.u.sf, L.TEAMS[f.s].glow)))
		s.s = 0.28 * (1.0 + 0.12 * r.look.stage)
		if r.turned: s.from = units.spit(r, s.from)      # a Dragon breathes, whatever it was
		elif r.type == "archer" or r.type == "siege":
			var ball: bool = r.kind.slug == "dawn_cannon"
			s.from = units.muzzle(r)
			var far: float = s.from.distance_to(s.to)
			s.kind = "arrow" if r.type == "archer" else "stone"
			s.s = r.kind.scale * (1.0 + 0.08 * r.look.stage) * 0.85 if r.type == "archer" else (0.2 if ball else 0.3) * r.kind.scale
			s.hh = far * 0.12 if r.type == "archer" else far * 0.1 if ball else maxf(2.0, far * 0.3)
			if r.u.hero and r.type == "archer" and Weapon.has(r, RING): s.kind = "ring"; s.units = units      # Ixara: her ring blade, not an arrow
			if r.kind.slug == "sunspear": s.kind = "spear"
			if r.type == "siege": s.col = Color(units.BALL.get(r.kind.slug, "#8a8178"))
			if r.kind.slug == "harpoon_cannon": s.kind = "harpoon"; s.hh = far * 0.05; s.s = r.kind.scale * (1.0 + 0.08 * r.look.stage) * 1.1; s.units = units
			if f.shot.goblin: s.rider = units.thrown(r.u); s.riders = units
		elif r.type == "flyer": s.from = units.spit(r, s.from)
		elif (r.kind.moves or r.kind.slug in Units.MOUTHS) and r.kind.launch >= 0: s.from = units.muzzle(r)      # a hero's spell leaves its staff or its hand
		if f.shot.stun > 0.0:   # Hammer throw: the hammer itself, out of her hand (battle_abilities.gd brings it back)
			s.kind = "hammer"; s.type = "siege"; s.from = units.hand(r); s.hh = maxf(0.8, s.from.distance_to(s.to) * 0.22)
			units.arm(r, false); s.units = units
	_shots.append(s)

func _land(s: Dictionary) -> void:
	var b: Vector3 = s.to
	_let_go(s)
	match s.kind:
		"arrow", "spear":
			puffs(Vector3(b.x, 0.3, b.z), Color("#c9b08a"), 2, 0.25, 0.4, 0.2, 0.4, 0.5)
			if s.el < 0: sparks(b, Color("#fff1c8"), 3, 2, 0.18, 0.05)
		"big":
			puffs(Vector3(b.x, 0.3, b.z), Color("#c9b08a"), 4, 0.35, 0.6, 0.4, 0.5, 0.6); flash(b, s.col, 1.3, 0.16)
			if s.el < 0: sparks(b, s.col, 10, 4.0, 0.35, 0.1)
		"gun":      # it goes off where it strikes
			puffs(Vector3(b.x, 0.3, b.z), Color("#b9a684"), 5, 0.45, 0.8, 0.6, 0.6, 0.6); sparks(b, Color("#ffcf7a"), 8, 5.5, 0.28, 0.09, -12); flash(b, s.col, 1.5, 0.12)
			if s.el < 0: sparks(b, s.col, 6, 3.5, 0.35, 0.1)
		"spell":    # its light goes up, slowly
			flash(b, s.col, 1.9, 0.2)
			if s.el < 0: sparks(b, s.col, 8, 3.0, 0.45, 0.11, 2.0)
			for i in 4 if s.el < 0 else 0: _emit(_glows, GLOW_CAP, Vector3(b.x + (randf() - 0.5) * 0.9, b.y, b.z + (randf() - 0.5) * 0.9), Vector3(0, 1.6 + randf(), 0), 0.55, 0.16, 0.03, s.col, 0.9, 0, 0.8)
		"harpoon":
			puffs(Vector3(b.x, 0.3, b.z), Color("#b49d7c"), 4, 0.45, 0.6, 0.6, 0.6, 0.6); sparks(b, Color("#fff1c8"), 8, 5, 0.3, 0.09, -10, 0.9); flash(b, Color.WHITE, 1.3, 0.12)
		"stone":
			puffs(Vector3(b.x, 0.3, b.z), Color("#b49d7c"), 7, 0.6, 0.8, 0.9, 0.7, 0.6); sparks(Vector3(b.x, 0.4, b.z), Color("#d8c7a6"), 8, 4, 0.5, 0.08, -12, 1.2)
			# by the rules' own place, so that every screen of a co-op battle has the hole in the same spot
			if s.shot.landed and not s.shot.missed(): scars.shell(way.at(s.shot.at.x, s.shot.at.y))
		"hammer": abilities.hammer_lands(b, s.r, s.units)
		_:
			if s.el < 0 or s.shot.missed(): sparks(b, s.col, 7, 3.0, 0.35, 0.08); flash(b, s.col, 0.9, 0.16)
	if s.tower: elements.hit(s.el, b, b - s.from, TOWER_STAGE)
	if s.has("far"):
		flash(b, Color.WHITE, 1.2, 0.12); flash(b, s.col, 2.6, 0.26); sparks(b, s.col, 14, 6, 0.45, 0.12, -7, 1.2)
		for i in 3: _emit(_glows, GLOW_CAP, Vector3(b.x + (randf() - 0.5) * 0.8, b.y + 0.3, b.z), Vector3((randf() - 0.5) * 0.6, 1.8, 0), 0.7, 0.2, 0.05, s.col, 0.9, 0, 0.6)
	if s.has("mark"): scars.ability(s.mark)
	if s.r != null:
		if power and not s.shot.missed(): power.blow(s.r, b, s.grand, b - s.from)
		if s.type != "archer" or not s.shot.missed(): landed.emit(s.type, b)   # an arrow in the ground has no thud

func _step_shots(st: Dictionary, sdt: float, rdt: float, units) -> void:
	var fighting: bool = st.phase == "combat"
	var n := 0
	for i in _shots.size():
		var s: Dictionary = _shots[i]
		var shot = s.shot
		# as far as the rules have it, plus the part of a tick the drawing is on. A battle or round that ends lets it finish its way
		if shot.landed: s.t = s.dur
		elif fighting: s.t = maxf(s.t, minf(s.dur * 0.999, s.dur - shot.t + units.part() * L.DT))
		else: s.t += rdt
		if shot.tgt != null:
			var r = units.recs.get(shot.tgt.id)
			if r != null and r.dying < 0: s.to = Vector3(r.x + s.off.x, s.to.y, r.z + s.off.z)
		var k: float = minf(1.0, s.t / s.dur)
		if k >= 1.0:
			_land(s); continue
		var A: Vector3 = s.from; var B: Vector3 = s.to
		match s.kind:
			"arrow", "spear", "harpoon", "stone":
				var at := func(kk: float) -> Vector3:
					var p := A.lerp(B, kk); p.y = A.y + (B.y - A.y) * kk + 4.0 * s.hh * kk * (1 - kk); return p
				var p: Vector3 = at.call(k)
				if s.kind != "stone":
					var d: Vector3 = at.call(minf(1.0, k + 0.03)) - p
					if d.length_squared() < 1e-8: d = (B - A)
					var basis := Basis(Quaternion(Vector3.UP, d.normalized())).scaled(Vector3.ONE * s.s)
					if s.kind == "harpoon":      # its rope runs out behind it
						bits.harpoon.add_xf(Transform3D(basis, p), Color.WHITE)
						if s.r.dying < 0:
							var last: Vector3 = units.muzzle(s.r); var end: Vector3 = p - d.normalized() * s.s * 0.95
							for q in range(1, 6): var o := q / 5.0; var c: Vector3 = units.muzzle(s.r).lerp(end, o) - Vector3(0, 0.5 * sin(PI * o) * (1.0 - k), 0); _beam(last, c, 0.07, Color("#7a5a38"), streaks); last = c
					elif s.kind == "spear": bits.spear.add_xf(Transform3D(basis, p), Color("#d9823b"))      # copper
					else: arrows.add_xf(Transform3D(basis, p), Color.WHITE)
					_element(s, p, d, k)
				else:
					stones.add_xf(Transform3D(Basis(Vector3.UP, s.t * 10.0).scaled(Vector3.ONE * s.s), p), s.col)
					_element(s, p, at.call(minf(1.0, k + 0.03)) - p, k)
					if s.has("rider"):      # head over heels, on top of its stone
						var who: Node3D = s.rider[1]; var mid: float = s.rider[0].mid * s.rider[0].scale
						who.basis = (Basis(Vector3.UP, atan2(B.x - A.x, B.z - A.z)) * Basis(Vector3.RIGHT, 0.5 if calm else TAU * k)).scaled(Vector3.ONE * s.rider[0].scale)
						who.position = p + Vector3(0, s.s + 0.3, 0) - who.basis.orthonormalized() * Vector3(0, mid, 0)
				if s.look.stage >= 2: _tail(s, p, sdt)
			"hammer":
				var p: Vector3 = _way(s, k)
				abilities.hammer_flies(p, B - A, s.t, s.r, s.units); _comet(s, k)
			"ring":      # it spins flat as it flies, tipped towards the camera
				var p: Vector3 = _way(s, k); var d: Vector3 = _way(s, minf(1.0, k + 0.03)) - p
				var flat := Basis(Vector3.RIGHT, -0.9) * Basis(Vector3.BACK, s.t * (12.0 if calm else 26.0))
				s.units.weapons.put(s.r, RING, p, flat, RING_SIZE)
				_element(s, p, d if d.length_squared() > 1e-8 else B - A, k)
				if s.look.stage >= 2: _tail(s, p, sdt)
			"big":
				var p := _way(s, k); var d := _way(s, minf(1.0, k + 0.02)) - _way(s, maxf(0.0, k - 0.02))
				if d.length_squared() > 1e-10: p += d.normalized() * s.s * (1.0 - k)      # it leaves with its feathers at the crystal, and strikes with its point
				big.add_xf(Big.pose(p, d, s.s), s.col)
				_comet(s, k)
			"gun", "spell":
				var p := _way(s, k); var d := _way(s, minf(1.0, k + 0.02)) - _way(s, maxf(0.0, k - 0.02))
				if s.kind == "gun":
					if d.length_squared() > 1e-10: p += d.normalized() * s.s * (1.0 - k)
					shells.add_xf(Big.pose(p, d, s.s), s.col); _comet(s, k)
				else:      # the star turns as it flies, its face to the camera, two threads of light winding behind it
					stars.add_xf(Transform3D((_eye() * Basis(Vector3.BACK, s.t * 16.0)).scaled_local(Vector3.ONE * s.s), p), s.col); glow.add(p, s.s * 1.5, Color(s.col, 0.35 if calm else 0.6)); _threads(s, k)
			"orb":
				var p := A.lerp(B, k); p.y += sin(k * PI) * 0.4
				if s.el >= 0:
					glow.add(p, s.s * 3.0, Color(s.col, 0.35)); _element(s, p, (B - A) + Vector3(0, cos(k * PI) * PI * 0.4, 0), k, true)
				else: glow.add(p, s.s * 2, Color(s.col, 1.0)); glow.add(p, s.s * 0.8, Color("#fff6e0", 0.6))
				if sdt > 0 and s.el < 0:
					_emit(_glows, GLOW_CAP, p, Vector3(randf() - 0.5, randf() - 0.2, randf() - 0.5), 0.25, s.s * 0.5, 0.02, s.col, 0.8, 0, 1)
				if s.look != null and s.look.stage >= 2: _tail(s, p, sdt)
		_shots[n] = s; n += 1
	_shots.resize(n)

# what its element does round a unit's shot in the air; whole: it is all there is of it. d: the way it goes
func _element(s: Dictionary, p: Vector3, d: Vector3, k: float, whole := false) -> void:
	if s.el < 0: return
	var ln: float = s.from.distance_to(s.to)
	elements.shot(s.el, p, d.normalized() if d.length_squared() > 1e-10 else Vector3.RIGHT, ln / maxf(0.05, s.dur), s.t, k * ln, s.look.stage, s.sd, whole)

# where a tower's arrow is at k (0..1) of its flight
func _way(s: Dictionary, k: float) -> Vector3:
	var p: Vector3 = s.from.lerp(s.to, k); p.y += sin(k * PI) * s.hh
	return p

# the streak behind a tower's arrow, in its colour, so the eye can follow it back to the tower; one that crosses the lane shines more
func _comet(s: Dictionary, k: float) -> void:
	var far: bool = s.has("far"); var n := 10 if far else 5
	var ln: float = maxf(0.1, s.from.distance_to(s.to)); var to: float = k * (1.0 - s.s / ln)      # it starts at the feathers
	if to <= 0.0: return
	var from := maxf(0.0, to - (0.6 if far else 4.5 / ln)); var last := Vector3.ZERO; var thick := 0.34 if far else 0.22
	for i in n + 1:
		var p := _way(s, lerpf(from, to, float(i) / n))
		if i > 0:
			var w := float(i) / n
			_beam(last, p, thick * w, Color(s.col, (0.28 if calm else 0.5) * w)); _beam(last, p, thick * 0.3 * w, Color(1, 1, 1, (0.75 if far else 0.5) * w))
		last = p
	if far: glow.add(last, 1.8, Color(s.col, 0.35 if calm else 0.6))

# the two threads of light that wind round a spell's way, wider and fainter the longer ago it passed
func _threads(s: Dictionary, k: float) -> void:
	var ln: float = maxf(0.1, s.from.distance_to(s.to)); var back := minf(k, (0.6 if s.has("far") else 6.5 / ln)); var n := 22
	var y: Vector3 = (s.to - s.from) / ln; var x := y.cross(Vector3.UP); x = x.normalized() if x.length_squared() > 1e-6 else Vector3.RIGHT; var z := x.cross(y)
	for side in 2:
		var last := Vector3.ZERO
		for i in n + 1:
			var w := float(i) / n; var at := lerpf(k - back, k, w); var a: float = at * ln * 1.5 + side * PI
			var p: Vector3 = _way(s, at) + (x * cos(a) + z * sin(a)) * s.s * (0.10 + 0.22 * (1.0 - w))
			if i > 0: _beam(last, p, 0.17 * w + 0.03, Color(s.col, (0.4 if calm else 0.75) * w)); _beam(last, p, 0.06 * w, Color(1, 1, 1, 0.55 * w))
			last = p

# a gun's bang and smoke, or the ring a spell leaves through
func _leave(s: Dictionary) -> void:
	var d: Vector3 = (_way(s, 0.05) - s.from).normalized()
	_leaving.append({"kind": s.kind, "p": s.from, "d": d, "s": s.s, "t": 0.0, "col": s.col})
	if s.kind != "gun": return
	for i in 2 if calm else 5:
		var v := d * (1.2 + randf() * 2.6) + Vector3(randf() - 0.5, 0.5 + randf() * 0.7, randf() - 0.5)
		_emit(_puffs, PUFF_CAP, s.from + d * (0.3 + randf() * 0.9), v, 0.55 + randf() * 0.4, 0.3, 0.8, Color("#f1ebe0"), 0.85, 0, 2.2)

# which way the camera looks: what turns its face to it
func _eye() -> Basis:
	var c := get_viewport().get_camera_3d()
	return c.global_basis if c != null else Basis(Vector3.RIGHT, -PI / 4)

func _draw_leaving(sdt: float) -> void:
	for q in _leaving:
		var k: float = q.t / TowerShot.FLASH[q.kind]
		var size: float = q.s * ((0.75 + 0.45 * k) * (0.6 if calm else 1.0) if q.kind == "gun" else 0.45 + 0.95 * k)
		if q.kind == "gun": bangs.add_xf(Big.pose(q.p + q.d * 0.15, q.d, size), q.col)
		else: casts.add_xf(Transform3D((_eye() * Basis(Vector3.RIGHT, PI / 2) * Basis(Vector3.UP, k * 1.4)).scaled_local(Vector3.ONE * size), q.p), q.col)
		q.t += sdt
	_leaving = _leaving.filter(func(q): return q.t < TowerShot.FLASH[q.kind])

# the streak of its element a powerful unit's shot leaves
func _tail(s: Dictionary, p: Vector3, sdt: float) -> void:
	var st: int = s.look.stage; var big := 0.11 + 0.035 * st
	if s.el < 0: glow.add(p, big * 4.0, Color(s.look.col, 0.5 if calm else 0.8))
	if not s.has("way"): s.way = [s.from]
	var way: Array = s.way
	if sdt > 0: way.append(p)
	var left := 1.2 + 0.7 * st      # how long the streak is
	var a := p
	for i in range(way.size() - 1, -1, -1):
		var b: Vector3 = way[i]; var d := a.distance_to(b)
		if d < 1e-3: continue
		if d > left: b = a.lerp(b, left / d)
		var k := left / (1.2 + 0.7 * st)
		_beam(b, a, big * 0.65 * k, Color(s.look.col, 0.55 * k)); _beam(b, a, big * 0.22 * k, Color(1, 1, 1, 0.5 * k))
		left -= d; a = b
		if left <= 0.0: break
	if sdt > 0 and not calm and st >= 3 and s.el < 0: _emit(_glows, GLOW_CAP, p, Vector3((randf() - 0.5) * 0.8, 0.2, (randf() - 0.5) * 0.8), 0.35, big * 0.7, 0.02, s.look.col, 0.8, 0, 1)

# lightning: a jagged bolt from a to b whose kinks change a few times a second, so it crackles
# solid: with a body of its colour round it, which shows on pale ground too
func _lightning(a: Vector3, b: Vector3, col: Color, thick: float, alpha: float, seed_v: int, solid := false) -> void:
	var n := 6
	var pts := []
	var s := seed_v
	var L2 := a.distance_to(b); var j := minf(0.9, L2 * 0.09)
	for i in n + 1:
		var p := a.lerp(b, float(i) / n)
		if i > 0 and i < n:
			var r3 := Vector3.ZERO
			for c in 3:
				s = (s * 16807 + 11) % 2147483647
				r3[c] = (float(s) / 2147483647.0 - 0.5) * j * 2
			p += r3
		pts.append(p)
	for i in n:
		_beam(pts[i], pts[i + 1], thick * 3, Color(col, alpha * 0.25))
		if solid: _beam(pts[i], pts[i + 1], thick * 2.2, Color(col, alpha * 0.9), streaks)
		_beam(pts[i], pts[i + 1], thick, Color(1, 1, 1, alpha))

func _beam(a: Vector3, b: Vector3, thick: float, c: Color, into := beam) -> void:
	var d := b - a; var ln := d.length()
	if ln < 1e-4: return
	var basis := Basis(Quaternion(Vector3.UP, d / ln)).scaled_local(Vector3(thick, ln, thick))
	into.add_xf(Transform3D(basis, (a + b) / 2), c)

# ---------- reading the battle's effects ----------
func _on_fx(f: Dictionary, units, towers: Array) -> void:
	if f.k in ["tide", "wave"]: abilities.sea.start(f, units); return
	if f.k in ["zap", "bolt", "horn", "ram"]: heard.emit(f.k, way.at(f.pos if f.has("pos") else f.b.pos, f.lat if f.has("lat") else f.b.lat, 1.0))
	match f.k:
		"ab":
			abilities.start(f, units)
			# a Breach shot wrecks the ground when it strikes; its shot was sent off just before
			var shot = _shots.back() if f.has("air") and f.a == "breach" and _shots.size() else null
			if shot != null and shot.r != null and shot.r.id == f.id: shot.mark = f
			else: scars.ability(f)
		"shot", "tshot": _launch(f, units, towers)
		"zap":
			var p := way.at(f.b.pos, f.b.lat, 1.0)
			var hero: bool = f.get("hero", false)
			sparks(p, Color("#cfe8ff"), 12 if hero else 6, 4, 0.3, 0.09); flash(p, Color("#9fd0ff"), 1.2 if hero else 0.9, 0.15)
		"bolt":
			var x := L.wx(f.pos); var z := way.z(f.pos, f.lat)
			flash(Vector3(x, 0.6, z), Color("#cfe8ff"), 3.2, 0.3); sparks(Vector3(x, 0.3, z), Color("#e6f3ff"), 18, 7, 0.45, 0.11, -9, 1)
			puffs(Vector3(x, 0.2, z), Color("#b9ad98"), 6, 0.7, 0.8, 1.2, 0.6, 0.5)
			scars.thunder(x, z)
		"ram": cart.ram(f)
		"horn":   # the relic Last Horn, over the tower that blows it
			var at := Vector3(L.wx(f.pos), 3.0, 0)
			flash(at, Color("#ffd86a"), 4.5, 0.6); sparks(at, Color("#ffe9a8"), 30, 7, 0.9, 0.13, -3, 2)
		"burst":
			var x := L.wx(f.pos); var z := way.z(f.pos, f.lat); var c := Color(f.c); var fire: bool = f.c == "#F28A3C"
			flash(Vector3(x, 0.9, z), c, 1.8, 0.25); sparks(Vector3(x, 0.6, z), c, 16 if fire else 12, 5.0 if fire else 3.0, 0.5 if fire else 0.8, 0.1, -3.0 if fire else 1.5, 1.4)
			if fire: puffs(Vector3(x, 0.5, z), Color("#5b4e4a"), 4, 0.6, 0.9, 0.5, 1.2, 0.45)

func begin_frame() -> void:
	glow.begin(); puff.begin(); beam.begin(); shadows.begin(); rings.begin(); patches.begin(); arrows.begin(); big.begin(); shells.begin(); bangs.begin(); stars.begin(); casts.begin(); stones.begin(); links.begin(); hooks.begin(); hammers.begin(); shocks.begin(); crests.begin(); pops.begin(); streaks.begin(); elements.begin()
	for b in bits.values(): b.begin()

# st: the battle; sdt battle seconds this frame; rdt real seconds; t: real clock (for crackle)
func update(st: Dictionary, sdt: float, rdt: float, t: float, units, towers: Array) -> void:
	# start the new effects (an effect is new if it was not in the list last frame)
	# the battle only appends effects and drops expired ones, keeping the order: walk both lists once
	var t0 := Time.get_ticks_usec()
	var fxl: Array = st.fx
	var j := 0
	for f in fxl:
		var old := false
		while j < _seen.size():
			if is_same(f, _seen[j]):
				old = true; j += 1; break
			j += 1
		if not old: _on_fx(f, units, towers)
	_seen = fxl.duplicate()
	jolt = maxf(0.0, jolt - rdt * 0.6)
	units.weapons.begin()
	_step_shots(st, sdt, rdt, units)
	_draw_leaving(sdt if st.phase == "combat" else rdt)
	scars.calm = calm
	scars.update(units, sdt, sdt if st.phase == "combat" else rdt)
	snares.update(st, units, rings, sdt, rdt)
	cart.update(st, sdt, rdt)
	abilities.frame(fxl, units, sdt, t, sdt if st.phase == "combat" else rdt)
	units.weapons.done()
	abilities.sea.frame(st, units, sdt if st.phase == "combat" else rdt)
	abilities.marks(st, units, sdt, t)
	elements.calm = calm; elements.step(sdt if st.phase == "combat" else rdt, rdt)
	_step_parts(_glows, sdt, rdt)
	_step_parts(_puffs, sdt, rdt)
	for f in fxl:
		var al: float = minf(1.0, f.t * 8.0)
		if f.k != "zap" and f.k != "bolt" and f.k != "burst": continue
		var sd := int(floor(t * 14.0)) * 7 + roundi(float(f.pos if f.get("pos") != null else (f.b.pos if f.get("b") != null else 0.0)) * 13.0)
		if f.k == "zap" and f.get("hero", false):      # a hero's lightning leaps over the heads between them
			var a := way.at(f.a.pos, f.a.lat, 1.6); var b := way.at(f.b.pos, f.b.lat, 1.2); var top := (a + b) / 2 + Vector3(0, minf(2.0, 0.7 + 0.35 * a.distance_to(b)), 0)
			_lightning(a, top, Abilities.BOLT, 0.075, al, sd + 1, true); _lightning(top, b, Abilities.BOLT, 0.075, al, sd + 2, true)
		elif f.k == "zap":
			_lightning(way.at(f.a.pos, f.a.lat, 1.1), way.at(f.b.pos, f.b.lat, 1.0), Color("#9fd0ff"), 0.05, al, sd + 1)
		elif f.k == "bolt":
			_lightning(way.at(f.pos, f.lat) + Vector3(1.2, 16, -0.8), way.at(f.pos, f.lat, 0.1), Color("#a9d6ff"), 0.12, al, sd + 3)
		elif f.k == "burst":
			rings.add(way.at(f.pos, f.lat, 0.06), (0.5 + (0.4 - f.t) * 6) * 2, Color(Color(f.c), minf(1.0, f.t * 6)))
	# ground fire and poison: a glowing patch that breathes, and embers or bubbles rising off it
	for z in st.zones:
		var p := way.at(z.pos, z.lat, 0.04)
		var poison: bool = z.poison
		var snow: bool = z.has("slow")   # a Blizzard: battle_abilities.gd draws the storm over it
		var c := Color("#8FC85A") if poison else Color("#F28A3C") if not snow else Color("#8fd0f4")
		var a := clampf(z.t * 2.0, 0.0, 1.0) * (0.55 + 0.12 * sin(t * 6.0 + p.x))
		patches.add(p, z.r * L.SZ * 2.2, Color(c, a))
		if not snow and sdt > 0 and randf() < sdt * 22.0:
			var q := p + Vector3((randf() - 0.5) * z.r * 1.4, 0.1, (randf() - 0.5) * z.r * 1.2)
			_emit(_glows, GLOW_CAP, q, Vector3(0, 1.2 + randf(), 0), 0.7, 0.12, 0.03, c.lightened(0.3), 1.0, 0, 0.5)
	_draw_parts(_glows, glow)
	_draw_parts(_puffs, puff)
	fx_usec = Time.get_ticks_usec() - t0

func end_frame() -> void:
	glow.end(); puff.end(); beam.end(); shadows.end(); rings.end(); patches.end(); arrows.end(); big.end(); shells.end(); bangs.end(); stars.end(); casts.end(); stones.end(); links.end(); hooks.end(); hammers.end(); shocks.end(); crests.end(); pops.end(); streaks.end(); elements.end()
	for b in bits.values(): b.end()
