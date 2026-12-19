# The units on the lane: every unit in the battle state drawn with its Blender model (assets/units, the light copies
# by default), with normal skeletal animation (an AnimationPlayer per unit, advanced by hand on the battle's clock so
# it pauses and speeds up with the fight). Instances are pooled per model and reused; nothing is made per frame.
# Timing follows src/unit-models.js and units3d.js: the walk plays as fast as the ground goes by, the attack clip is
# placed so its hit frame lands when the battle deals the damage (from u.cd and the moment cd jumps back up), a struck
# unit flinches and flashes (u.hit), a dodge leans aside, and a unit the battle removed plays its death, then sinks.
extends Node3D

# a unit's blow lands now, or its arrow or stone leaves now (the moment src/audio.js plays its attack sound):
# type (soldier, brute, archer, flyer, siege, caster), its building's element (casters sound like it), where, at what
signal attacked(type: String, element, from: Vector3, to: Vector3)

const L := preload("res://godot/battle/battle_lane.gd")
const UNIT_SHADER := preload("res://godot/battle/shaders/unit.gdshader")

const METRE := 1.2                               # world units per metre of the models (unit-models.js)
const SIZE := {"ironhide": 0.82}
const FPS := 24.0
# the attack frame (24 a second) on which the blow lands (unit-models-core.js HIT)
const HIT := {
	"winterguard_knight": 10, "pikeman": 10, "frostbreaker": 11, "nightblade": 9, "grunt": 10, "cinder_ghoul": 10, "wight": 11,
	"fallen_lancer": 10, "skeleton": 11, "flung_goblin": 10, "ironhide": 12, "greater_demon": 11, "bone_colossus": 13,
	"ember_archer": 12, "stormbow": 12, "headhunter": 12, "rimefiend": 12, "runecaster": 10, "flame_adept": 10, "pale_priest": 10,
	"storm_tyrant": 10, "frostwing": 10, "wyvern_rider": 10, "wraith": 10, "gargoyle": 10, "dawn_cannon": 9, "doomflinger": 11,
	"bonehurler": 11, "thunder_rider": 10, "paladin": 10, "firebrand": 10, "earthshaker": 13, "frost_wolf": 10, "shade_imp": 10,
}
const LAUNCH := ["arrow", "load", "flash", "barrel", "tip"]
const BRUTES := ["Ironhide", "Earthshaker", "Greater Demon", "Bone Colossus"]
const DEATH := {"soldier": 2.1, "brute": 2.3, "archer": 2.1, "caster": 2.1, "flyer": 2.3, "siege": 2.3}
const FALLBACK := {"flying": "frostwing", "siege": "doomflinger", "caster": "flame_adept", "ranged": "ember_archer"}
const BALL := {"dawn_cannon": "#34343a", "doomflinger": "#7fae4a", "bonehurler": "#e6dcc4"}

class Kind:
	var slug: String
	var scene: PackedScene
	var mats: Array = []          # one ShaderMaterial per surface, shared by every instance
	var hit := 0.4
	var attack_len := 1.0
	var die_len := 2.0
	var stride := 0.0
	var walk_len := 1.0
	var top := 2.0
	var launch := -1
	var scale := METRE
	var pool: Array = []

class Rec:
	var id: int
	var u
	var kind: Kind
	var node: Node3D
	var mi: MeshInstance3D
	var ap: AnimationPlayer
	var skel: Skeleton3D
	var side := 0
	var type := "soldier"
	var px := 0.0
	var pz := 0.0
	var cx := 0.0
	var cz := 0.0
	var x := 0.0
	var z := 0.0
	var yaw := 0.0
	var age := 0.0
	var dying := -1.0
	var t := 0.0
	var spd := 0.0
	var walk := 0.0
	var atk_t := 9.0
	var cd := 0.0
	var hit_prev := 0.0
	var hit_t := 9.0
	var dodge_t := 9.0
	var in_r := false
	var anim := ""
	var aw := 0.0
	var ca := -1.0
	var tg_pos := Vector3.ZERO
	var fx := Vector4(-1, -1, -1, -1)
	var seen := false
	var hp_f := -1.0
	var chip := 1.0
	var chip_t := 0.0
	var size := 1.0

var full_models := false          # true: the full models instead of the light copies
var recs := {}                    # unit id -> Rec
var kinds := {}                   # slug -> Kind
var fx_node                       # battle_fx.gd: arrows and stones fly there
var shadows                       # sprite batches (battle_fx.gd)
var rings
var selected := -1
var player_cols := false          # co-op: a ring in each player's colour
var _slug_of := {}

func slug_of(u) -> String:
	if _slug_of.has(u.name): return _slug_of[u.name]
	var s: String = String(u.name).to_lower().strip_edges().replace(" ", "_")
	if not ResourceLoader.exists(_path(s)):
		s = FALLBACK.get(u.kind, "grunt")
	_slug_of[u.name] = s
	return s

func _path(slug: String) -> String:
	return ("res://assets/units/%s.glb" if full_models else "res://assets/units/lod/%s.glb") % slug

static func type_of(u) -> String:
	if u.kind == "flying": return "flyer"
	if u.kind == "siege": return "siege"
	if u.kind == "caster": return "caster"
	if u.kind == "ranged": return "archer"
	return "brute" if u.name in BRUTES else "soldier"

# ---------- models ----------
func kind(slug: String) -> Kind:
	if kinds.has(slug): return kinds[slug]
	var k := Kind.new()
	k.slug = slug
	k.scene = load(_path(slug))
	k.scale = METRE * SIZE.get(slug, 1.0)
	var n: Node3D = k.scene.instantiate()
	var mi: MeshInstance3D = _mesh_of(n)
	for s in mi.mesh.get_surface_count():
		var sm: Material = mi.mesh.surface_get_material(s)
		var m := ShaderMaterial.new(); m.shader = UNIT_SHADER
		var nm := sm.resource_name.to_lower() if sm else ""
		m.set_shader_parameter("kind", 1 if nm.begins_with("team") else (2 if nm.begins_with("glow") else 0))
		if sm is BaseMaterial3D: m.set_shader_parameter("tex", sm.albedo_texture)
		k.mats.append(m)
	var ap: AnimationPlayer = n.find_child("AnimationPlayer", true, false)
	for a in ["idle", "walk"]:
		if ap.has_animation(a): ap.get_animation(a).loop_mode = Animation.LOOP_LINEAR
	k.attack_len = ap.get_animation("attack").length
	k.die_len = ap.get_animation("die").length
	k.walk_len = ap.get_animation("walk").length
	k.hit = minf(k.attack_len, HIT.get(slug, roundi(k.attack_len * FPS * 0.4)) / FPS)
	var sk: Skeleton3D = n.find_child("Skeleton3D", true, false)
	for b in LAUNCH:
		var i := sk.find_bone(b)
		if i >= 0: k.launch = i; break
	var aabb := mi.get_aabb()
	var head := sk.find_bone("head")
	k.top = minf(aabb.end.y, sk.get_bone_global_rest(head).origin.y + 0.45) if head >= 0 else aabb.end.y
	# how far one walk cycle carries a two-legged unit: a planted foot slides back one step while the other swings
	var fl := sk.find_bone("foot_L"); var fr := sk.find_bone("foot_R")
	if fl >= 0 and fr >= 0:
		add_child(n)
		ap.play("walk")
		var lo := [1e9, 1e9]; var hi := [-1e9, -1e9]
		for f in 13:
			ap.seek(k.walk_len * f / 12.0, true)
			for j in 2:
				var zz := sk.get_bone_global_pose([fl, fr][j]).origin.z
				lo[j] = minf(lo[j], zz); hi[j] = maxf(hi[j], zz)
		k.stride = 2 * maxf(hi[0] - lo[0], hi[1] - lo[1])
		remove_child(n)
	n.free()
	kinds[slug] = k
	return k

static func _mesh_of(n: Node) -> MeshInstance3D:
	if n is MeshInstance3D: return n
	for c in n.get_children():
		var m := _mesh_of(c)
		if m: return m
	return null

# makes a few of each unit the bases will send out ahead of the fight (no hitch when the first ones appear)
func prefetch(st: Dictionary, per_kind := 4) -> void:
	var names := {}
	for sd in st.sides:
		for b in sd.placed:
			if b.def.get("unit") != null: names[b.def.unit.name] = true
		for d in sd.loadout:
			if d is Dictionary and d.get("unit") != null: names[d.unit.name] = true
	for nm in names:
		var slug := slug_of({"name": nm, "kind": ""})
		var k := kind(slug)
		while k.pool.size() < per_kind: k.pool.append(_make(k))

func _make(k: Kind) -> Node3D:
	var n: Node3D = k.scene.instantiate()
	var mi := _mesh_of(n)
	for s in k.mats.size(): mi.set_surface_override_material(s, k.mats[s])
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var ap: AnimationPlayer = n.find_child("AnimationPlayer", true, false)
	ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	n.scale = Vector3.ONE * k.scale
	return n

func _acquire(u) -> Rec:
	var r := Rec.new()
	r.id = u.id; r.u = u; r.side = u.side
	r.kind = kind(slug_of(u))
	r.node = r.kind.pool.pop_back() if r.kind.pool.size() else _make(r.kind)
	r.mi = _mesh_of(r.node)
	r.ap = r.node.find_child("AnimationPlayer", true, false)
	r.skel = r.node.find_child("Skeleton3D", true, false)
	r.type = type_of(u)
	var seed_v := (int(u.id) * 2654435761) & 0xFFFFFFFF
	r.t = (seed_v % 1000) / 97.0
	r.cd = u.cd; r.hit_prev = u.hit
	r.cx = L.wx(u.pos); r.cz = L.wz(u.lat); r.px = r.cx; r.pz = r.cz; r.x = r.cx; r.z = r.cz
	r.yaw = PI / 2 if u.side == 0 else -PI / 2
	r.size = pow(maxf(0.8, u.rad) / 0.8, 0.8)
	add_child(r.node)
	r.node.visible = true
	var tc := Color(L.TEAMS[u.side].main)
	r.mi.set_instance_shader_parameter("team_col", Vector3(tc.r, tc.g, tc.b))
	var ec := Color(L.ECOL.get(u.se, L.FCOL.get(u.sf, "#b8b2a8")))
	r.mi.set_instance_shader_parameter("elem_col", Vector3(ec.r, ec.g, ec.b))
	r.ap.play("idle")
	r.ap.seek(fmod(r.t, r.kind.walk_len * 2.0), true)
	r.anim = "idle"
	return r

func _release(r: Rec) -> void:
	remove_child(r.node)
	r.ap.stop()
	r.kind.pool.append(r.node)

func clear() -> void:
	for r in recs.values(): _release(r)
	recs.clear()

# ---------- every frame ----------
# st: the battle; sdt: battle seconds since the last frame (0 while paused); alpha: how far into the next tick the
# drawing is (units are drawn between their last two places); ticked: the battle moved on since the last frame
func update(st: Dictionary, sdt: float, alpha: float, ticked: bool) -> void:
	_sdt = sdt
	anim_usec = 0
	for r in recs.values(): r.seen = false
	for u in st.units:
		if u.dead: continue
		var r: Rec = recs.get(u.id)
		if r == null:
			r = _acquire(u); recs[u.id] = r
		r.seen = true; r.u = u
		if ticked:
			r.px = r.x; r.pz = r.z
			r.cx = L.wx(u.pos); r.cz = L.wz(u.lat)
		var nx := lerpf(r.px, r.cx, alpha); var nz := lerpf(r.pz, r.cz, alpha)
		var mv := Vector2(nx - r.x, nz - r.z).length()
		r.x = nx; r.z = nz
		r.age += sdt
		_aim(r, u)
		_step(r, u, sdt, mv)
		_pose(r, u, sdt)
	for r in recs.values():
		if r.seen: continue
		if r.dying < 0:
			r.dying = 0.0
			r.ap.play("die", 0.15)
			r.anim = "die"
			r.fx = Vector4(-1, -1, -1, -1)
		r.dying += sdt
		if r.dying > DEATH[r.type]:
			recs.erase(r.id); _release(r)
			continue
		_pose(r, r.u, sdt)
	_marks()

# faces the target (else down the lane); in reach means the next blow lands when the cooldown ends
func _aim(r: Rec, u) -> void:
	var want := PI / 2 if u.side == 0 else -PI / 2
	var tg = u.tg
	if tg != null and not tg.dead:
		var dx: float = L.wx(tg.pos) - r.x; var dz: float = L.wz(tg.lat) - r.z
		if dx * dx + dz * dz > 0.01: want = atan2(dx, dz)
		r.in_r = Vector2(tg.pos - u.pos, tg.lat - u.lat).length() <= u.rng + 0.05
		r.tg_pos = Vector3(L.wx(tg.pos), 2.4 if tg.flying else 1.1, L.wz(tg.lat))
	else:
		var tp := 100.0 if u.side == 0 else 0.0
		r.in_r = absf(tp - u.pos) <= u.rng + 0.05
		var tw: float = L.TOWER_X[1 - u.side]
		r.tg_pos = Vector3(tw - (1.2 if u.side == 0 else -1.2), 2.8, L.wz(u.lat) * 0.3)
	var dy := wrapf(want - r.yaw, -PI, PI)
	r.yaw += dy * clampf(_sdt * 8.0 + (1.0 if r.age < 0.05 else 0.0), 0.0, 1.0)

var _sdt := 0.0
var anim_usec := 0              # of the last update, the time spent in the animation players (engine side)

# the animation clock (units3d.js step)
func _step(r: Rec, u, sdt: float, mv: float) -> void:
	var frozen: bool = u.frozenT > 0 or u.stunT > 0
	var dt := 0.0 if frozen else sdt
	r.t += dt
	if sdt > 0: r.spd = lerpf(r.spd, mv / sdt, minf(1.0, sdt * 10.0))
	if not frozen: r.walk = lerpf(r.walk, 1.0 if r.spd > 0.35 * r.size else 0.0, minf(1.0, sdt * 9.0))
	if u.cd > r.cd + 0.05:
		r.atk_t = 0.0
		_shoot(r, u)
		attacked.emit(r.type, u.get("se"), Vector3(r.x, 1.2, r.z), r.tg_pos)
	else:
		r.atk_t += dt
	r.cd = u.cd
	if u.hit > r.hit_prev + 0.02: r.hit_t = 0.0
	else: r.hit_t += sdt
	if u.hit < 0 and r.hit_prev >= 0: r.dodge_t = 0.0
	else: r.dodge_t += sdt
	r.hit_prev = u.hit

# where the attack clip is, in seconds, or -1 (unit-models-core.js attackTime): the hit frame falls on the moment the
# battle deals the damage; a unit that attacks faster than its clip plays it faster to fit
func _attack_time(k: Kind, cd: float, atk_t: float, ivl: float, in_r: bool) -> float:
	var D := k.attack_len; var H := k.hit
	var sp := maxf(1.0, D / maxf(0.2, (ivl if ivl > 0 else D) * 0.8))
	if atk_t >= 0 and atk_t * sp < D - H: return H + atk_t * sp
	if in_r and cd > 0 and cd * sp <= H: return H - cd * sp
	return -1.0

func _pose(r: Rec, u, sdt: float) -> void:
	var k := r.kind
	var s := k.scale
	if r.age < 0.3:
		var q := r.age / 0.3 - 1.0
		s *= maxf(0.05, 1.0 + 2.2 * q * q * q + 1.2 * q * q)
	var dying := r.dying >= 0
	var ap := r.ap
	var a0 := Time.get_ticks_usec()
	if dying:
		var D: float = DEATH[r.type]
		ap.advance(sdt * maxf(1.0, k.die_len / maxf(0.8, D - 0.5)))
	else:
		var frozen: bool = u.frozenT > 0 or u.stunT > 0
		var ca := _attack_time(k, u.cd, r.atk_t, u.ivl, r.in_r)
		if sdt > 0:
			r.aw = (1.0 if ca >= k.hit - 1e-6 else minf(1.0, r.aw + sdt / 0.08)) if ca >= 0 else maxf(0.0, r.aw - sdt / 0.12)
		if ca >= 0:
			if r.anim != "attack":
				ap.play("attack", 0.03 if ca >= k.hit - 1e-6 else 0.08)
				ap.seek(ca, false)
				ap.advance(0.0)
				r.anim = "attack"
			else:
				var d := ca - ap.current_animation_position
				if d >= 0.0 and d < 0.25: ap.advance(d)
				else: ap.seek(ca, true)
		else:
			var want := "walk" if r.walk >= 0.5 else "idle"
			if r.anim != want:
				ap.play(want, 0.12 if r.anim == "attack" else 0.18)
				r.anim = want
			var rate := 1.0
			if want == "walk" and k.stride > 0.15:
				rate = clampf(r.spd / k.scale / k.stride * k.walk_len, 0.65, 1.8)
			if not frozen: ap.advance(sdt * rate)
	anim_usec += Time.get_ticks_usec() - a0
	# the root: place, facing, size; a jolt back when struck, a lean aside on a dodge; sinking at the end of a death
	var h := 0.0; var d2 := 0.0; var y := 0.0
	if not dying:
		if r.hit_t < 0.5: h = r.hit_t / 0.05 if r.hit_t < 0.05 else exp(-9.0 * (r.hit_t - 0.05)) * cos(18.0 * (r.hit_t - 0.05))
		if r.dodge_t < 0.45: d2 = sin(minf(1.0, r.dodge_t / 0.45) * PI)
	else:
		var D: float = DEATH[r.type]
		var kk := clampf((r.dying - (D - 0.6)) / 0.6, 0.0, 1.0)
		y = -kk * kk * maxf(0.8, 0.45 * k.top) * s
	var fxx := sin(r.yaw); var fzz := cos(r.yaw)
	var back := 0.1 * h * s; var side := 0.22 * d2 * s
	r.node.position = Vector3(r.x - fxx * back - fzz * side, y, r.z - fzz * back + fxx * side)
	r.node.basis = Basis.from_euler(Vector3(-0.16 * h, r.yaw, 0.22 * d2), EULER_ORDER_YXZ).scaled(Vector3.ONE * s)
	# struck flash, frozen tint, cloak, and a pulse on glowing parts as a blow lands
	var f := Vector4.ZERO
	if not dying:
		f.x = clampf(u.hit / 0.15, 0.0, 1.0)
		f.y = 1.0 if u.frozenT > 0 else 0.0
		f.z = 1.0 if u.cloaked else 0.0
		if r.aw > 0 and r.anim == "attack":
			f.w = maxf(0.0, 1.0 - absf(ap.current_animation_position - k.hit) / 0.3) * r.aw
	if not f.is_equal_approx(r.fx):
		r.fx = f
		r.mi.set_instance_shader_parameter("fx", f)

# an archer's arrow or a siege engine's shot leaves from the model's launch bone as the blow starts
func _shoot(r: Rec, u) -> void:
	if fx_node == null or not (r.type == "archer" or r.type == "siege"): return
	var from := Vector3(r.x, 1.4, r.z)
	if r.kind.launch >= 0:
		from = r.node.global_transform * r.skel.get_bone_global_pose(r.kind.launch).origin
	if r.type == "archer":
		fx_node.arrow(from, r.tg_pos, 0.22, r.kind.scale)
	else:
		var hh := from.distance_to(r.tg_pos) * 0.1 if r.kind.slug == "dawn_cannon" else maxf(2.0, from.distance_to(r.tg_pos) * 0.3)
		fx_node.stone(from, r.tg_pos, 0.5, (0.2 if r.kind.slug == "dawn_cannon" else 0.3) * r.kind.scale, Color(BALL.get(r.kind.slug, "#8a8178")), hh)

# blob shadows under every unit, and the rings: shields, invulnerable, the selected unit, co-op players
func _marks() -> void:
	if shadows == null: return
	for r in recs.values():
		var D: float = DEATH[r.type]
		var fade := 1.0 - clampf((r.dying - (D - 0.8)) / 0.8, 0.0, 1.0) if r.dying >= 0 else 1.0
		var base := {"brute": 1.9, "siege": 2.1, "flyer": 1.3}.get(r.type, 1.5) as float
		var ss: float = base * r.size * fade
		shadows.add(Vector3(r.x, 0.035, r.z), ss, Color(1, 1, 1, 0.9 if r.type != "flyer" else 0.6))
		if r.dying >= 0: continue
		var u = r.u
		var rr: float = ({"brute": 0.95, "siege": 1.05}.get(r.type, 0.75) as float) * r.size
		if player_cols and u.side == 0:
			rings.add(Vector3(r.x, 0.05, r.z), rr * 1.12 * 2, Color(L.PLAYER_COLS[(u.owner >> 1) % 4]))
		if u.shield > 0: rings.add(Vector3(r.x, 0.052, r.z), rr * 0.9 * 2, Color("#C9C2B0"))
		if u.invT > 0: rings.add(Vector3(r.x, 0.054, r.z), rr * 1.05 * 2, Color("#F2E3A0"))
		if u.id == selected: rings.add(Vector3(r.x, 0.056, r.z), rr * 1.25 * 2, Color("#D9A441"))

func top_of(r: Rec) -> float:
	return r.kind.top * r.kind.scale
