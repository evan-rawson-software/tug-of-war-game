# How a struck unit gives way: its trunk, neck, head and arms are knocked back on a spring, on top of whatever move it is in,
# so a blow shows on it without spoiling the timing of its own. One spring a unit; a unit that wasn't struck costs nothing.
extends RefCounted

const STIFF := 190.0             # how fast it comes back up
const DAMP := 15.0               # and how soon it is still
const KICK := {"soldier": 9.5, "archer": 10.0, "caster": 10.0, "brute": 5.5, "siege": 4.0, "flyer": 9.0}
# bone -> how far it gives (radians at full): [back, turned aside, how much it lags behind the trunk]
const GIVE := {
	"spine": [0.16, 0.10, 0.0], "torso": [0.20, 0.14, 0.0], "chest": [0.20, 0.16, 0.0], "body": [0.10, 0.06, 0.0],
	"neck": [0.16, 0.12, 0.35], "neck1": [0.12, 0.10, 0.35], "head": [0.34, 0.26, 0.6], "rchest": [0.26, 0.16, 0.2], "rhead": [0.34, 0.2, 0.6],
	"arm_L": [-0.22, 0.12, 0.35], "arm_R": [-0.12, 0.08, 0.35], "tail": [-0.3, 0.3, 0.5], "tail1": [-0.3, 0.3, 0.5],
}

class Fit:                       # a model's bones that give: [bone, its parent, back, aside, lag]
	var bones: Array = []
class State:
	var x := 0.0                 # how far it is knocked back, 0..1 or so
	var v := 0.0
	var late := 0.0              # the same, a moment later: what the head and the arms do
	var side := 1.0
	var was := {}                # bone -> [its turn before, with the flinch]: undone where the clip leaves the bone alone

static func fit(sk: Skeleton3D) -> Fit:
	var F := Fit.new()
	var four := sk.find_bone("hfoot_L") >= 0 or sk.find_bone("hleg_L") >= 0      # its hind legs hang from its body: that would tip them
	for nm in GIVE:
		if four and nm == "body": continue
		var i := sk.find_bone(nm)
		if i >= 0 and sk.get_bone_parent(i) >= 0: F.bones.append([i, sk.get_bone_parent(i), GIVE[nm][0], GIVE[nm][1], GIVE[nm][2]])
	return F

# struck: how hard, 0..1
static func hit(s: State, type: String, power := 1.0) -> void:
	s.side = -s.side
	s.v = minf(s.v + KICK.get(type, 9.0) * power * (1.0 - 0.6 * clampf(s.x, 0.0, 1.0)), 14.0)

# moves the spring on; true while there is something to show
static func step(s: State, dt: float) -> bool:
	if s.x == 0.0 and s.v == 0.0 and s.late == 0.0: return false
	var left := minf(dt, 0.1)
	while left > 0.0:
		var h := minf(left, 1.0 / 120.0); left -= h
		s.v += (-STIFF * s.x - DAMP * s.v) * h; s.x += s.v * h
		s.late += (s.x - s.late) * minf(1.0, h * 22.0)
	if absf(s.x) < 0.004 and absf(s.v) < 0.05 and absf(s.late) < 0.004: s.x = 0.0; s.v = 0.0; s.late = 0.0
	return true

# after the clip has posed the skeleton
static func bend(s: State, F: Fit, sk: Skeleton3D, much := 1.0) -> void:
	if F == null: return      # (the training dummy has a kind of its own)
	for b in F.bones:
		var q := sk.get_bone_pose_rotation(b[0])
		var w = s.was.get(b[0])
		if w != null and w[1].is_equal_approx(q): q = w[0]      # the clip didn't move it: it still had the last flinch
		var x := lerpf(s.x, s.late, b[4]) * much
		if absf(x) < 0.002:
			if w != null: sk.set_bone_pose_rotation(b[0], q); s.was.erase(b[0])
			continue
		# back and aside are the unit's own: about its left-right axis and about its height
		var up := sk.get_bone_global_pose(b[1]).basis.get_rotation_quaternion()
		var turn := Quaternion(Vector3.RIGHT, -b[2] * x) * Quaternion(Vector3.UP, b[3] * x * s.side)
		var to := (up.inverse() * turn * up * q).normalized()
		sk.set_bone_pose_rotation(b[0], to)
		s.was[b[0]] = [q, to]
