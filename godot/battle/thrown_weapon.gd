# A hero's own weapon in the air: Brunna's sledge (Hammer throw) and Ixara's ring blade. It is the unit's own model with every bone but the
# weapon's drawn in to nothing, so it has her look, level pieces and colours without a mesh of its own.
#   begin()                       before a frame's shots
#   put(r, bone, at, turn, grow)  unit r's weapon there this frame, its middle at `at`: as it stands in her rest pose, turned
#   done()                        after them: what wasn't put again goes back into its kind's pool
extends RefCounted

const NOTHING := 0.001

var units                      # battle_units.gd
var _out := {}                 # "unit bone n" -> [kind, node, still flying]
var _n := {}                   # how many of a unit's weapon this frame has: she may throw three
static var _mid := {}          # model + bone -> the middle of what hangs on that bone, in the model's rest pose

func _init(of) -> void: units = of

static func has(r, bone: String) -> bool: return r != null and r.skel != null and r.skel.find_bone(bone) >= 0

func begin() -> void:
	_n.clear()
	for q in _out.values(): q[2] = false

func put(r, bone: String, at: Vector3, turn: Basis, grow := 1.0) -> void:
	var who := "%d %s" % [r.id, bone]
	_n[who] = _n.get(who, 0) + 1
	var key := "%s %d" % [who, _n[who]]
	if not _out.has(key): _out[key] = [r.kind, _take(r, bone), true]
	var q: Array = _out[key]
	q[2] = true
	q[1].transform = Transform3D(turn.scaled_local(Vector3.ONE * r.kind.scale * r.size * grow), at)

func done() -> void:
	for k in _out.keys(): if not _out[k][2]: _back(k)

func clear() -> void:
	for k in _out.keys(): _back(k)

func _take(r, bone: String) -> Node3D:
	var n: Node3D = units.copy_of(r)
	var sk: Skeleton3D = n.find_child("Skeleton3D", true, false)
	var b := sk.find_bone(bone); var top := b
	while sk.get_bone_parent(top) >= 0: top = sk.get_bone_parent(top)
	sk.reset_bone_poses()
	sk.set_bone_pose_position(top, Vector3.ZERO); sk.set_bone_pose_scale(top, Vector3.ONE * NOTHING)
	var to := Transform3D(Basis(), -_middle(r, sk, bone)) * sk.get_bone_global_rest(b)
	sk.set_bone_pose(b, sk.get_bone_global_pose(sk.get_bone_parent(b)).affine_inverse() * to)
	return n

func _back(k: String) -> void:
	var q: Array = _out[k]
	_out.erase(k)
	(q[1].find_child("Skeleton3D", true, false) as Skeleton3D).reset_bone_poses()
	units.caught(q)

static func _middle(r, sk: Skeleton3D, bone: String) -> Vector3:
	var key: String = r.kind.slug + " " + bone
	if _mid.has(key): return _mid[key]
	var a: Array = r.mi.mesh.surface_get_arrays(0)
	var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]; var on = a[Mesh.ARRAY_BONES]; var w = a[Mesh.ARRAY_WEIGHTS]
	var per: int = on.size() / v.size(); var box := AABB(); var some := false
	var skin: Skin = r.mi.skin
	var mine := range(skin.get_bind_count()).map(func(i): return (String(skin.get_bind_name(i)) if skin.get_bind_name(i) != &"" else sk.get_bone_name(skin.get_bind_bone(i))) == bone)
	for i in v.size():
		for j in per:
			if w[i * per + j] > 0.5 and mine[on[i * per + j]]:
				box = box.expand(v[i]) if some else AABB(v[i], Vector3.ZERO); some = true
	_mid[key] = box.get_center() if some else sk.get_bone_global_rest(sk.find_bone(bone)).origin
	return _mid[key]
