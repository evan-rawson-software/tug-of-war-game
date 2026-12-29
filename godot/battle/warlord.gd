# The Ashen Warlord, the last boss's second phase, as the battle draws him (battle_units.gd owns the rest of a unit). His
# own model (tools/blender/v2/units/the_ashen_warlord.py) carries his fire, crown and shoulders, so he wears none of
# the pieces unit_looks.gd makes. Here is what only he does:
#   - he walks out of the burst gate once (the `emerge` clip, on real time: the battle's clock stands still then) and
#     stands breathing until the next round starts. A battle loaded with him already out doesn't play it again.
#   - his blows alternate: the wide sweep (`attack`) and the overhead slam (`ability`), each landing when the rules say.
#   - he doesn't tip over at every scratch: small knocks run through his chest and head, and at each quarter of his life lost he
#     staggers and embers burst from him. Both fade out as a blow lands, so the blade is where it should be.
#   - embers rise from his crown, and the dragged blade throws sparks and ash as he walks.
# Looks only: it reads the battle and never changes it.
extends RefCounted

const Looks := preload("res://godot/battle/unit_looks.gd")
const SLUG := "the_ashen_warlord"
const FPS := 24.0
const FIRE := Color("#ff8a2e")
const PALE := Color("#ffd27a")
const ASH := Color("#6b615c")
const GROW_IN := 0.33             # seconds of `emerge` in which he comes up to his full size, inside the smoke
const STAGGER := 0.8              # seconds
# how much of a knock or a stagger each bone takes: [knock, stagger] in radians, backward
const BEND := {"chest": [0.7, 0.44], "head": [0.4, 0.36]}

var r                             # his Rec in battle_units.gd
var fx                            # battle_fx.gd, null in a portrait
var power                         # unit_power.gd
var tip := Vector3.ZERO           # the blade's far end, in the weapon bone's space
var emerged := false              # he came out in front of us and the round after it hasn't started
var stagger_t := 9.0
var _weapon := -1
var _crown := -1
var _bones := {}                  # bone name -> its index
var _wrote := {}                  # bone -> [what was read, what was written], to know a pose the clip hasn't touched since
var _knock := 0.0                 # a spring, in radians
var _speed := 0.0
var _twist := 0.0
var _rest := 0.0                  # till the next knock
var _quarter := 4
var _ember_t := 0.0
var _drag_t := 0.0
var _real := false                # effects on real time (the battle stands still)

# the point of a model's weapon (or another part) farthest from its bone, in that bone's space
static func far_end(mi: MeshInstance3D, sk: Skeleton3D, part := "weapon") -> Vector3:
	var i := sk.find_bone(part)
	if i < 0: return Vector3.ZERO
	var rest := sk.get_bone_global_rest(i).affine_inverse()
	var best := Vector3.ZERO
	for p in Looks._bones(mi, sk).get(part, {"v": []}).v:
		var q: Vector3 = rest * p
		if q.length_squared() > best.length_squared(): best = q
	return best

func _init(rec, tip_at: Vector3, fx_node, power_node) -> void:
	r = rec; tip = tip_at; fx = fx_node; power = power_node
	_weapon = r.skel.find_bone("weapon")
	for b in ["crown", "flame", "head"]:
		_crown = r.skel.find_bone(b)
		if _crown >= 0: break
	for b in BEND:
		var i: int = r.skel.find_bone(b)
		if i >= 0: _bones[b] = i
	_quarter = ceili(r.u.hp / r.u.maxHp * 4.0 - 1e-6)

func _calm() -> bool: return fx != null and fx.calm

# ---------- coming out ----------
func emerge() -> void:
	if not r.kind.clips.has("emerge"): return
	emerged = true
	r.abil_clip = "emerge"; r.abil_t = 0.0
	r.ap.play("emerge"); r.ap.seek(0.0, true)
	r.anim = "ability"

func coming() -> bool: return r.abil_t >= 0 and r.abil_clip == "emerge"

# how big he is drawn while he comes out of the smoke
func size() -> float:
	return lerpf(0.45, 1.0, smoothstep(0.0, GROW_IN, r.abil_t)) if coming() else 1.0

# where he is on the way, for his shadow; and whether his blade has come down where he takes his stand
func ground() -> Vector3:
	var p := at(r.skel.find_bone("body"))
	return Vector3(p.x, 0.035, p.z)
func stands() -> bool: return r.abil_t * FPS >= float(r.kind.marks.get("slam", 40))

# the seconds his model moves this frame: real ones from the gate's burst until the next round
func clock(st: Dictionary, sdt: float, rdt: float) -> float:
	if emerged and st.phase != "build":
		emerged = false
		if coming(): r.abil_t = -1.0   # the round started: he goes at once
	_real = emerged
	return minf(rdt, 0.1) if emerged else sdt

# a moment of `emerge` passed between two times: its frame comes from the meta json, else `f`
func _passed(what: String, f: int, was: float) -> bool:
	var at: float = float(r.kind.marks.get(what, f)) / FPS
	return was < at and r.abil_t >= at

# ---------- every frame, after the clip has moved him ----------
func frame(dt: float, was: float) -> void:
	if fx == null or dt <= 0: return
	if coming():
		if _passed("slam", 40, was): _slam()
		if _passed("roar", 52, was): _burst(at(_crown) , 18, 3.0)
	_ember_t -= dt; _drag_t -= dt
	if _ember_t <= 0 and not (coming() and r.abil_t < GROW_IN):
		_ember_t = 0.35 if _calm() else 0.05
		var p := at(_crown) + Vector3(randf() - 0.5, 0.25, randf() - 0.5) * 0.7
		_glow(p, PALE if randf() < 0.35 else FIRE, Vector3((randf() - 0.5) * 0.7, 1.3 + randf() * 1.2, (randf() - 0.5) * 0.7), 0.8 + randf() * 0.8, 0.13 + randf() * 0.09)
	if _drag_t <= 0 and (r.anim == "walk" or coming()) and _weapon >= 0:
		var p := at(_weapon, tip)
		if p.y < 0.75:
			p.y = 0.12
			_drag_t = 0.22 if _calm() else 0.06
			_ash(p, 1, 0.45, 0.9)
			if not _calm(): for i in 2: _glow(p, PALE, Vector3((randf() - 0.5) * 2.2, 1.0 + randf() * 1.8, (randf() - 0.5) * 2.2), 0.3 + randf() * 0.25, 0.07, -6.0)

# a place on him in the world: a bone, or a point in its space
func at(bone: int, p := Vector3.ZERO) -> Vector3:
	return r.node.transform * (r.skel.get_bone_global_pose(bone) * p) if bone >= 0 else Vector3(r.x, 2.0, r.z)

func _glow(p: Vector3, c: Color, v: Vector3, life: float, size_: float, fall := 0.0) -> void:
	fx._emit(fx._glows, fx.GLOW_CAP, p, v, life, size_, size_ * 0.25, c, 1.0, fall, 0.5, _real)

func _ash(p: Vector3, n: int, big: float, life: float) -> void:
	for i in n:
		var a := randf() * TAU
		fx._emit(fx._puffs, fx.PUFF_CAP, p + Vector3(cos(a), 0, sin(a)) * randf() * 0.3 * n ** 0.5, Vector3(cos(a) * 0.35 * n ** 0.5, 0.5 + randf() * 0.4, sin(a) * 0.35 * n ** 0.5), life * (0.7 + randf() * 0.6), big * 0.5, big * 1.3, ASH, 0.5, 0, 1.2, _real)

func _burst(p: Vector3, n: int, spd: float) -> void:
	for i in (n / 3 if _calm() else n):
		var a := randf() * TAU; var v := spd * (0.4 + randf() * 0.8)
		_glow(p, PALE if i % 3 == 0 else FIRE, Vector3(cos(a) * v, 1.0 + randf() * v, sin(a) * v), 0.5 + randf() * 0.6, 0.13, -5.0)

# the blade comes down before the gate
func _slam() -> void:
	var p := at(_weapon, tip) if _weapon >= 0 else Vector3(r.x - 2.0, 0, r.z)
	p.y = 0.15
	fx._emit(fx._glows, fx.GLOW_CAP, p, Vector3.ZERO, 0.4, 1.6, 2.4 if _calm() else 4.5, FIRE, 0.35 if _calm() else 0.9, 0, 0, _real)
	_burst(p, 36, 5.5)
	_ash(p, 5 if _calm() else 12, 1.2, 1.5)
	if power: power.ring(p, 3.4, FIRE)
	fx.heard.emit("quake", p)

# a blow of his has landed at a place (the sparks and the shock ring are unit_power.gd's); big: the slam
func landed(p: Vector3, big: bool) -> void:
	if fx and big: _ash(Vector3(p.x, 0.2, p.z), 3 if _calm() else 7, 0.9, 0.9)

func fall() -> void:
	if fx == null: return
	_real = true
	_burst(at(_crown), 30, 3.5)

# ---------- being struck ----------
func struck(hp: float) -> void:
	var q := ceili(hp * 4.0 - 1e-6)
	if q < _quarter and hp > 0:
		stagger_t = 0.0
		if fx:
			var p := at(_bones.get("chest", -1))
			_burst(p, 34, 4.5)
			_ash(p, 3 if _calm() else 8, 0.8, 1.2)
	_quarter = q
	if _rest > 0: return
	_rest = 0.2
	_speed += 2.4
	_twist = 1.0 if randf() < 0.5 else -1.0

# bends him back on top of the clip. hold: 0 as a blow lands (he keeps his blade where the clip has it) .. 1
func bend(dt: float, hold: float) -> void:
	_rest -= dt; stagger_t += dt
	for i in 2:   # the spring, in half steps: it stays calm at 4x speed
		_speed += (-260.0 * _knock - 17.0 * _speed) * dt * 0.5
		_knock += _speed * dt * 0.5
	if not is_finite(_knock) or absf(_knock) > 1.0: _knock = 0.0; _speed = 0.0
	var big := smoothstep(0.0, 0.12, stagger_t) * (1.0 - smoothstep(0.32, STAGGER, stagger_t)) if stagger_t < STAGGER else 0.0
	for b in _bones:
		var i: int = _bones[b]
		var q: Quaternion = r.skel.get_bone_pose_rotation(i)
		var w = _wrote.get(i)
		if w != null and q.is_equal_approx(w[1]): q = w[0]   # this clip has no key for the bone: bend from where it was, not further
		var k: float = (_knock * BEND[b][0] + big * BEND[b][1]) * hold
		var to := q * Quaternion.from_euler(Vector3(-k, _twist * k * 0.35, 0.0))
		_wrote[i] = [q, to]
		r.skel.set_bone_pose_rotation(i, to)
