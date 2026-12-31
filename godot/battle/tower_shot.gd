# How each tower shoots (Evan, 2026-12-26: "Some towers should shoot arrows, others can shoot a gun or a spell, it should be based on the
# tower/class"). KINDS is the one setting a commander has for it; battle_fx.gd draws what it says and sound_map.gd EFFECT has the sound of each kind.
# Looks and sound only: every kind flies and strikes alike. The arrow is in tower_arrow.gd; here are the gun's shell and the spell's star,
# and what shows for a moment where they leave the tower: a bang and a ring. All are Ink Legend: flat colours, a pen line, one batch each.
extends RefCounted

const Arrow := preload("res://godot/battle/tower_arrow.gd")
enum { WOOD, BIND, STEEL, OWN, PALE, GOLD }      # the parts' colours (ink_arrow.gdshader); OWN is the element's, PALE nearly white with a touch of it

const USUAL := "arrow"         # the enemy's tower, and yours without a commander
# by commander: "arrow", "gun" or "spell". A new commander needs a line here (tower_shot_test.gd asks for it)
const KINDS := {
	"magra": "arrow",          # the war camp's great bows
	"odrane": "arrow",         # a knight's castle has archers on its walls
	"ilvane": "spell",         # the song of her harps
	"hadrum": "gun",           # dwarven powder
	"ysolt": "spell",          # a hand of bone casts it
	"pell": "gun",             # clockwork
	"ozrith": "spell",         # out of the maw between his horns
	"fenja": "arrow",          # hunters in the blinds on her wolf's shoulders
	"veyra": "spell",          # a dragon's fire, hotter as her tower falls
	"oren": "gun",             # the harbor's harpoon guns
}
const LONG := {"arrow": Arrow.LONG, "gun": 2.1, "spell": 1.9}        # how long the shot is, or how wide the star
const RISE := {"arrow": 0.6, "gun": 0.0, "spell": 0.9}               # how high it arcs: a gun shoots straight
const HEARD := {"arrow": "tshot", "gun": "tgun", "spell": "tspell"}  # its effect's name in sound_map.gd
const FLASH := {"gun": 0.10, "spell": 0.20}                          # how long the bang and the ring stay, in seconds

static func of(cmd) -> String: return USUAL if cmd == null else str(KINDS.get(str(cmd.id), USUAL))

# how each player's shots look: one entry for each, or for you alone
static func kinds(st: Dictionary) -> Array:
	return range(int(st.get("players", 1))).map(func(p): return of(st.sides[2 * p].cmd))

# the kind of one shot: side 0 or 1, and the player whose it is (-1: nobody's own). Only Ilvane's Spiresingers call a team's tower without being a player's own shot
static func kind(team: Array, side: int, player: int) -> String:
	if side != 0: return USUAL
	if player < 0: return KINDS.ilvane if team.size() != 1 else team[0]
	return team[player] if player < team.size() else USUAL

# ---------- the shapes: 1 long along +y, their flat side towards +z ----------
# a gun's shell, its point at the origin: a steel nose, a gold band, a casing in the shot's colour
static func shell() -> Array:
	return [[STEEL, _turned([[0.0, 0.0], [-0.12, 0.085], [-0.28, 0.145], [-0.42, 0.165]])], [GOLD, _turned([[-0.42, 0.0], [-0.42, 0.19], [-0.52, 0.19], [-0.52, 0.0]])],
		[OWN, _turned([[-0.52, 0.0], [-0.52, 0.165], [-0.90, 0.165], [-0.90, 0.0]])], [GOLD, _turned([[-0.90, 0.0], [-0.90, 0.19], [-1.0, 0.19], [-1.0, 0.0]])]]

# a spell's star round the origin: four long points and four short ones in the shot's colour, a pale one on top of it
static func star() -> Array: return [[OWN, _star(0.5, 0.30, 0.15, 0.09, 0.0)], [PALE, _star(0.27, 0.13, 0.085, 0.13, 0.0)]]

# a gun's bang, seen from the side and from the front alike: a spray of spikes round +y from the muzzle at the origin
static func bang() -> Array:
	var out := []
	for k in 2:
		var n: int = [7, 5][k]; var f := []
		for i in n:
			var a := TAU * i / n + k; var lean: float = [0.95, 0.55][k] * (1.0 if i % 2 else 0.72); var ln: float = [0.72, 0.62][k] * (1.0 if i % 2 == 0 else 0.78)
			f.append([Basis(Vector3(cos(a), 0, sin(a)), lean) * Vector3.UP, ln])
		f.append([Vector3.UP, [1.0, 0.8][k]])
		for q in f: out.append([[OWN, PALE][k], _spike(q[0], q[1], [0.13, 0.10][k])])
	return out

# the ring that opens round the crystal as a spell leaves it, facing along +y, with four points on it
static func ring() -> Array:
	var f := []; var n := 24
	for i in n:
		var a := TAU * i / n; var b := TAU * (i + 1) / n
		var q := func(t: float, r: float, y: float): return Vector3(cos(t) * r, y, sin(t) * r)
		var c := [[0.44, 0.0], [0.40, 0.025], [0.36, 0.0], [0.40, -0.025]]
		for j in 4:
			var u: Array = c[j]; var w: Array = c[(j + 1) % 4]
			var p := [q.call(a, u[0], u[1]), q.call(b, u[0], u[1]), q.call(b, w[0], w[1]), q.call(a, w[0], w[1])]
			var mid: Vector3 = q.call((a + b) / 2, 0.40, 0.0)
			f.append([p[0], p[1], p[2], mid]); f.append([p[0], p[2], p[3], mid])
	var c := PackedVector3Array()
	for t in f: c.append_array(_out(t[0], t[1], t[2], t[3]))
	var out := [[OWN, c]]
	for i in 4: out.append([PALE, _spike(Basis(Vector3.UP, i * TAU / 4) * Vector3.RIGHT, 0.16, 0.05, 0.40)])
	return out

static func _out(a: Vector3, b: Vector3, c: Vector3, mid: Vector3) -> PackedVector3Array:      # one face, turned away from mid
	return PackedVector3Array([a, b, c] if (c - a).cross(b - a).dot((a + b + c) / 3.0 - mid) > 0 else [a, c, b])

# a shape turned round y: [y, radius] from its front to its back
static func _turned(way: Array) -> PackedVector3Array:
	var c := PackedVector3Array(); var n := 8; var mid := Vector3(0, (way[0][0] + way[-1][0]) / 2.0, 0)
	for i in n:
		var a := i * TAU / n; var b := (i + 1) * TAU / n; var u := Vector3(cos(a), 0, sin(a)); var w := Vector3(cos(b), 0, sin(b))
		for j in way.size() - 1:
			var p := [u * way[j][1], w * way[j][1], w * way[j + 1][1], u * way[j + 1][1]]
			for k in 4: p[k].y = way[j][0] if k < 2 else way[j + 1][0]
			if way[j][1] > 0: c.append_array(_out(p[0], p[1], p[2], mid))
			if way[j + 1][1] > 0: c.append_array(_out(p[0], p[2], p[3], mid))
	return c

# a flat star of eight points in the plane of x and y, thick in its middle
static func _star(far: float, near: float, notch: float, thick: float, turn: float) -> PackedVector3Array:
	var c := PackedVector3Array(); var n := 16
	var r := func(i: int) -> Vector3: return Vector3.UP.rotated(Vector3.BACK, turn + TAU * i / n) * (notch if i % 2 else far if i % 4 == 0 else near)
	for i in n:
		for z in [thick, -thick]: c.append_array(_out(r.call(i), r.call((i + 1) % n), Vector3(0, 0, z), Vector3.ZERO))
	return c

# a spike from the origin (or `from` along it) out along dir
static func _spike(dir: Vector3, ln: float, wide: float, from := 0.0) -> PackedVector3Array:
	var c := PackedVector3Array(); var x := dir.cross(Vector3.BACK if absf(dir.z) < 0.9 else Vector3.UP).normalized(); var z := dir.cross(x)
	var base := dir * from; var belly := base + dir * ln * 0.38; var mid := belly
	for i in 4:
		var p := belly + (x * cos(i * PI / 2) + z * sin(i * PI / 2)) * wide; var q := belly + (x * cos((i + 1) * PI / 2) + z * sin((i + 1) * PI / 2)) * wide
		c.append_array(_out(p, q, base + dir * ln, mid)); c.append_array(_out(p, q, base, mid))
	return c
