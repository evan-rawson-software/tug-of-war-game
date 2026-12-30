# Which sections a battlefield is made of. The ridge is cut across into sections, like the big map pieces of The Riftbreaker, in five
# layers that are dealt on their own: the path (path.gd), the rock and all that stands on the far side (far.gd) and the near one
# (near.gd), the mountains behind (back.gd), and the enemy's camp (camps.gd). One landmark (marks.gd) stands on the far side.
#
# Two sections of a side fit when the ends that meet are the same (ENDS): how far the rock and the path reach there. In between, a
# section's edge goes where it likes, but never in over the ground units walk on. A section may be mirrored, and is stretched a little to
# fill the lane, whatever its length.
#
# A battlefield has a theme, its landmark's, and a second one: most sections come from those two, so two battles look like two places
# and not twice the same mix. None comes twice while others are left.
#
# All of it comes from whole numbers, the enemy's seed and the stop's place in the run (`ground`, Run.battleSetup), so a team, a loaded
# run and a battle fought again have the same battlefield. A run goes through the landmarks in an order of its own, so two fights near each
# other never have the same one.
extends RefCounted

const Kit := preload("res://godot/battle/battle_kit.gd")
const Far := preload("res://godot/battle/lands/ink/far.gd")
const Near := preload("res://godot/battle/lands/ink/near.gd")
const Back := preload("res://godot/battle/lands/ink/back.gd")
const Path := preload("res://godot/battle/lands/ink/path.gd")
const Marks := preload("res://godot/battle/lands/ink/marks.gd")
const Camps := preload("res://godot/battle/lands/ink/camps.gd")

const THEMES := ["pines", "bamboo", "ruins", "water", "shrine", "bones", "crags"]
# how far the rock reaches out beyond the walking ground's edge, and how much of that is ledge, not path. "*" fits any
const ENDS := {"a": [0.4, 0.5], "b": [2.4, 1.0], "c": [4.6, 1.8]}
const BANNER := 3.8       # the stretch by each tower where the banners stand

# for the picture tools: {"far": [ids], "near": [ids], "path": [ids], "mark": id, "back": [ids], "camp": id, "theme": name}
static var force := {}

static func shape_of(layer: String, id: String) -> Dictionary:
	if id == "lookout": return Far.LOOKOUT
	return {"far": Far, "near": Near, "back": Back, "path": Path, "mark": Marks, "camp": Camps}[layer].SECTIONS[id]

# {"theme", "second", "mark", "camp", "far": [], "near": [], "back": [], "path": [], "gorge": [], "sway", "prof": {-1: [[x, out, ledge]], 1: ...}}
# a placed section: {"layer", "id", "x0", "x1", "mir", "seed"}, and for the path "y0", "y1", "flip"
# hl, hw: half the lane's length and width. bands: how many rows of path sections lie side by side. post: The Outpost's lookout stands in the middle of the
# far side (battle/outpost_view.gd), so a bare shelf wide enough for it is laid there, and the landmark beside that
static func deal(seed_value: int, ground: int, hl: float, hw: float, bands: int, post := false) -> Dictionary:
	var r := Kit.rng((seed_value * 2654435761) & 0xFFFFFFFF if seed_value else 7)
	var more := hl - 26.75
	var used := {}
	var d := {"far": [], "near": [], "back": [], "path": [], "prof": {-1: [], 1: []}}
	d.mark = _landmark(ground, r)
	d.theme = force.get("theme", Marks.SECTIONS[d.mark].tags[0])
	d.second = _pick(THEMES.filter(func(t): return t != d.theme), r)
	d.camp = force.get("camp", _pick(Camps.SECTIONS.keys(), r))
	var end := 62.0 + more
	for side in [-1, 1]:
		var layer := "far" if side < 0 else "near"
		var g0: String = _pick(["a", "b", "b", "c"], r); var g1: String = _pick(["a", "b", "b", "c"], r)
		# what lies between the towers is dealt first: it gets the theme's own sections
		var parts: Array = [_gate(-hl - 1.4, g0)]
		var a := -hl - 1.4 + BANNER * 1.7; var b := hl + 1.4 - BANNER * 1.7
		if side < 0:
			var m: Dictionary = Marks.SECTIONS[d.mark]; var ln: float = m.len
			var at := lerpf(a + ln * 0.75, b - ln * 0.75, lerpf(0.12, 0.88, r.call()))
			var mir: bool = m.get("mirror", true) and r.call() < 0.5
			var e: Array = m.ends if not mir else [m.ends[1], m.ends[0]]
			var stand := [["mark", d.mark, at, ln, mir, e]]      # in the order they stand: what, where its middle is, how long
			if post:
				var w: float = Far.LOOKOUT.len / 2.0; var off := (w + ln / 2 + 7.0) * (1.0 if at > 0.0 else -1.0)
				if absf(at) < absf(off): at = clampf(off, a + ln / 2, b - ln / 2); stand[0][2] = at
				stand.insert(1 if at < 0.0 else 0, [layer, "lookout", 0.0, w * 2.0, false, Far.LOOKOUT.ends])
			var x := a; var g := g0
			for q in stand:
				parts += _fill(layer, x, q[2] - q[3] / 2, g, q[5][0], d, used, r)
				parts.append(_put(q[0], q[1], q[2] - q[3] / 2, q[2] + q[3] / 2, q[4], r)); x = parts[-1].x1; g = q[5][1]
			parts += _fill(layer, x, b, g, g1, d, used, r)
		else: parts += _fill(layer, a, b, g0, g1, d, used, r)
		parts.append(_gate(b, g1))
		parts += _fill(layer, hl + 1.4, end, g1, "*", d, used, r)
		parts = _fill(layer, -end, -hl - 1.4, "*", g0, d, used, r) + parts
		d[layer] = parts.filter(func(p): return p.id != "")
		d.prof[side] = _profile(parts)
	d.back = _fill("back", -88.0 - more, 96.0 + more, "*", "*", d, used, r)
	# rocks standing alone out in the gorge, on the near side
	d.gorge = []
	var gx: float = -hl - 14.0 + 10.0 * r.call()
	while gx < hl + 18.0:
		if r.call() < 0.8: d.gorge.append(_put("gorge", d.theme if r.call() < 0.7 else d.second, gx, gx + 9.0, r.call() < 0.5, r))
		gx += lerpf(15.0, 24.0, r.call())
	d.sway = r.call() * 900.0
	for j in bands:
		var row := _fill("path", -hl - 13.0, hl + 13.0, "*", "*", d, used, r)
		for p in row:
			if bands > 1 and p.id != "bare" and r.call() < 0.4: p.id = "bare"      # a wide floor needs more calm
			p.y0 = -hw + 2.0 * hw * j / bands; p.y1 = -hw + 2.0 * hw * (j + 1) / bands; p.flip = r.call() < 0.5
		d.path += row
	return d

# stop after stop, the landmarks in an order of the run's own, no two of a theme in a row
static func _landmark(ground: int, r: Callable) -> String:
	if force.has("mark"): return force.mark
	var ids: Array = Marks.SECTIONS.keys()
	if ground < 0: return _pick(ids, r)
	var q := Kit.rng(ground / 64 + 1); var row := []
	while ids.size():
		var last: String = Marks.SECTIONS[row[-1]].tags[0] if row.size() else ""
		var can := ids.filter(func(id): return Marks.SECTIONS[id].tags[0] != last)
		# the last one also meets the first
		if ids.size() <= 2 and can.size() > 1: can = can.filter(func(id): return Marks.SECTIONS[id].tags[0] != Marks.SECTIONS[row[0]].tags[0] or ids.size() == 2)
		var id = _pick(can if can.size() else ids, q)
		row.append(id); ids.erase(id)
	return row[(ground % 64) % row.size()]

static func _pick(a: Array, r: Callable) -> Variant: return a[mini(int(r.call() * a.size()), a.size() - 1)]

static func _put(layer: String, id: String, x0: float, x1: float, mir: bool, r: Callable) -> Dictionary:
	return {"layer": layer, "id": id, "x0": x0, "x1": x1, "mir": mir, "seed": int(r.call() * 0x7FFFFFFF)}

static func _gate(x: float, e: String) -> Dictionary: return {"layer": "", "id": "", "x0": x, "x1": x + BANNER * 1.7, "mir": false, "ends": [e, e]}

# sections side by side from x0 to x1, their ends matching each other's and the two given. The best of a few deals
static func _fill(layer: String, x0: float, x1: float, e0: String, e1: String, d: Dictionary, used: Dictionary, r: Callable) -> Array:
	var room := x1 - x0
	if room < 1.0: return []
	var all: Dictionary = {"far": Far, "near": Near, "back": Back, "path": Path}[layer].SECTIONS
	var must: Array = force.get(layer, []).filter(func(id): return not used.has(id)) if force.has(layer) else []
	# every section both ways round: [id, mirrored, its two ends, length, how likely]
	var ways := []
	for id in all:
		var s: Dictionary = all[id]; var w := _weight(s, d) * (0.0004 if used.has(id) else 1.0); var e: Array = s.get("ends", ["*", "*"])
		if id in must: w = 1e6
		ways.append([id, false, e[0], e[1], float(s.len), w])
		if s.get("mirror", true): ways.append([id, true, e[1], e[0], float(s.len), w])
	var best := []; var least := INF
	for again in 60:
		if least < 0.5 or (again >= 10 and (least < 3.0 or e1 == "*")): break
		var row := []; var sum := 0.0; var end := e0; var bad := 0.0; var mine := {}
		while true:
			var left := room - sum
			if row.size() and left < 3.0: break
			var can := []; var odds := PackedFloat32Array(); var all_w := 0.0
			for q in ways:
				if q[4] > left * 1.3 + 1.0 or not (end == q[2] or end == "*" or q[2] == "*"): continue
				if row.size() and row[-1][0] == q[0]: continue
				if left - q[4] < 3.0 and not _fits(q[3], e1): continue      # the last one meets the end
				var w: float = q[5]
				if mine.has(q[0]): w = 0.0004
				can.append(q); odds.append(w); all_w += w
			if can.is_empty(): bad += 3.0; break
			var t: float = r.call() * all_w; var c: Array = can[-1]
			for k in can.size():
				t -= odds[k]
				if t < 0.0: c = can[k]; break
			row.append(c); sum += c[4]; end = c[3]
			if used.has(c[0]) or mine.has(c[0]): bad += 1.5
			mine[c[0]] = true
			if must.has(c[0]): bad -= 5.0
		if row.is_empty(): continue
		if not _fits(end, e1): bad += 4.0
		var pull := absf(log(room / sum)); bad += 6.0 * pull + 30.0 * maxf(0.0, pull - 0.22)
		if bad < least: least = bad; best = row; best.append(room / sum)
	if best.is_empty(): return [{"layer": "", "id": "", "x0": x0, "x1": x1, "mir": false, "ends": [e0, e1]}]
	var k: float = best.pop_back(); var out := []; var x := x0
	for c in best:
		out.append(_put(layer, c[0], x, x + c[4] * k, c[1], r)); used[c[0]] = true
		x += c[4] * k
	return out

static func _fits(a: String, b: String) -> bool: return a == b or a == "*" or b == "*"

static func _weight(s: Dictionary, d: Dictionary) -> float:
	var tags: Array = s.get("tags", []); var often: float = s.get("often", 1.0)      # a showpiece comes less often
	if tags.is_empty(): return 1.3 * often
	return often * (7.0 if d.theme in tags else (3.0 if d.second in tags else 0.15))

# the edge of one side, from its sections': [[x, how far the rock reaches out, how much of it is ledge]], x rising
static func _profile(parts: Array) -> Array:
	var out := []
	for p in parts:
		var s: Dictionary = shape_of(p.layer, p.id) if p.id != "" else {}
		var e: Array = (s if p.id != "" else p).get("ends", ["*", "*"])
		var pts := [[0.0] + _end(e[0])]
		for q in s.get("edge", []): pts.append(q)
		pts.append([1.0] + _end(e[1]))
		if p.mir: pts.reverse()
		for q in pts:
			if q[1] < 0.0: continue      # a "*" end: whatever its neighbours have
			var u: float = 1.0 - q[0] if p.mir else q[0]
			var x := lerpf(p.x0, p.x1, u)
			if out.size() and x - out[-1][0] < 0.05: continue
			out.append([x, float(q[1]), float(q[2])])
	return out

static func _end(e: String) -> Array: return ENDS.get(e, [-1.0, 0.0])
