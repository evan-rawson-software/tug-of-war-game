# The War Map (Evan, 2026-12-21, picked from three prototypes to replace the 3D run map): the whole run on one inked
# parchment sheet, left to right. The sheet is wider than the screen, so stops have room between them, and the map screen
# scrolls it (Evan, 2026-12-23: "The map looks too squished horizontally, make it wider and have it scroll from left to
# right"). A floor takes about 170 of its width; it got a fifth shorter with the run (Evan, 2026-12-24: "The map is too large"). Nothing on it moves by itself. It is painted by godot/ui/tools/paint_map.py: meadows up to the mountain pass where the mid-run boss sits, autumn woods, then the final
# boss's burnt land. Everything that depends on the run is drawn here: the roads (red where you walked, gold where you can
# go, dashed ink ahead, faint where you can't get any more), a badge for every stop, bigger ones in a ring of iron teeth and of flames for the two bosses
# (Evan, 2027-01-02: they were "completely different art style to the other map destinations"), your banner, a river with a bridge where a road crosses it, and
# villages, camps, ruins, hills and woods wherever no road or stop is: every run has its own. It is drawn once and again only when something changes.
# The map screen (screens/map.gd) lays a button over every stop at stop_pos(id), stop_radius(id) wide.
extends Control

const Icons := preload("res://godot/ui/core/icons.gd")
const Run := preload("res://godot/run/run.gd")
const DIR := "res://godot/ui/map/"
const ART := 0.5              # the pictures are painted at twice their size on a 1080p screen
const SHEET := Vector2(2720, 1080)   # the sheet, in the units everything here is placed in (paint_map.py WIDE)
const TOP := 104.0            # the sheet's top edge, under the top bar
const CY := 580.0             # the middle row
const LEFT := 190.0           # the first floor
const PASS := 1150.0          # the mid-run boss, in the pass through the sheet's mountains (paint_map.py PASS)
const RIGHT := 2526.0         # the last boss
const ASH := 1935.0           # where the woods end and the burnt land starts
# how far apart the floors stand, in steps: the two bosses take more room
const STEP := {"midboss": 1.5, "boss": 1.5}
# the places among the woods, for each land, how many of them a map has, and its trees
const SITES := [["village", "mill", "lookout", "camp", "hamlet", "ring"], ["columns", "chapel", "ricks", "thrower", "ruin", "camp"], ["burnt", "foe_camp", "bones", "gate", "pyre"]]
const TREES := [["pine0", "oak0", "oak1", "pine0"], ["autumn0", "autumn1", "autumn2", "autumn0", "pine0"], ["dead0", "dead1", "dead0", "rocks1"]]
const CELL := 8.0             # one dot of where.png
const SNUG := 0.92           # the narrowest the sheet is drawn to fit a wide window
const INK := Color("#3a2414")
const PAPER := Color("#f3e3b8")
const GOLD := Color("#ffd76a")
const WALKED := Color("#b3372a")

var hover = null
var card := Rect2()           # where the pop-up is, for the line that ties it to its stop
var _d := {}                  # floors, at, reach, visited, sel (the map screen's _map_data)
var _node := {}               # id -> the run's node
var _pos := {}                # id -> place on the sheet
var _roads := {}              # Vector2i(from, to) -> PackedVector2Array
var _state := {}              # id -> here | done | next | ahead | past | lost
var _props: Array = []        # [foot, texture name, size]
var _river: Array = []        # [PackedVector2Array down its middle, its half widths]
var _bridges: Array = []      # [where, which way the road goes, how long]
static var _where: Image      # what may stand where (paint_map.py where.png)
var _art := {}                # the pictures, kept while the map is up
var _walk = null              # your banner on its way: [road, how far]
var _xf := Transform2D.IDENTITY

func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	resized.connect(_fit)

# how wide the whole map is on a screen this size (the map screen makes it that wide and scrolls it). A window nearly as wide
# as the sheet shows all of it, a little narrower, rather than scroll a few steps
static func wide(view: Vector2) -> float: return SHEET.x if view.x < SHEET.x * SNUG else view.x

# ---------- laying the map out ----------
func setup(d: Dictionary) -> void:
	_node.clear(); _pos.clear(); _roads.clear()
	var floors: Array = d.floors
	var xs := _floor_xs(floors)
	# a run saved on a longer map has its floors closer together: its stops stray less, so they never touch
	var near := INF
	for f in range(1, xs.size()): near = minf(near, xs[f] - xs[f - 1])
	var loose := clampf((near - 100) * 0.75, 12, 44)
	var path := floors.all(func(row): return row.size() == 1)
	var run = d.get("run")
	var bend_ := int(run.coop.seed if run.get("coop") != null else run.seed) % 1000 if run != null else 0   # every run winds its own way, and a team's the same way for all of them
	for row in floors:
		for n in row:
			var k: int = row.size()
			var id := int(n.id)
			var p := Vector2(xs[int(n.floor)], CY + (int(n.col) - (k - 1) / 2.0) * (212.0 if k <= 3 else 178.0))
			if k > 1: p += Vector2((_rnd(id, 1) - 0.5) * loose, (_rnd(id, 2) - 0.5) * 52)   # hand-placed, not on a grid
			elif path and not n.type in ["midboss", "boss"]: p += Vector2((_rnd(id + bend_, 1) - 0.5) * loose, _wind(int(n.floor), xs, bend_) + (_rnd(id + bend_, 2) - 0.5) * 60)
			_node[id] = n
			_pos[id] = p
	for id in _node:
		for m in _node[id].next:
			var a: Vector2 = _pos[id]
			var b: Vector2 = _pos[int(m)]
			var dx := (b.x - a.x) * 0.45
			var bend := (_rnd(id * 131 + int(m), 3) - 0.5) * 26
			var pts := PackedVector2Array()
			for i in 25: pts.append(a.bezier_interpolate(a + Vector2(dx, bend), b - Vector2(dx, bend), b, i / 24.0))
			_roads[Vector2i(id, int(m))] = pts
	_river = []; _bridges = []
	if path: _flow(xs, bend_)     # the branching map's many roads would need a row of bridges
	_scatter(bend_)
	refresh(d)
	_fit()

# how far above or below the middle a single path's stop stands: it winds over the sheet, and comes back to the middle for the first
# stop, the pass and the last boss
static func _wind(f: int, xs: Array, bend_: int) -> float:
	var x: float = xs[f]
	var room := clampf(minf(x - LEFT + 90, minf(absf(x - PASS), (RIGHT - x) * 0.65)) / 330.0, 0.0, 1.0)   # clear of the painted mountains
	return sin(f * 1.5 + bend_) * 215.0 * room

static func _floor_xs(floors: Array) -> Array:
	var at := [0.0]
	for f in range(1, floors.size()):
		var a: float = STEP.get(floors[f][0].type, 1.0) if floors[f].size() == 1 else 1.0
		var b: float = STEP.get(floors[f - 1][0].type, 1.0) if floors[f - 1].size() == 1 else 1.0
		at.append(at[-1] + maxf(maxf(a, b), 1.15 if f == 1 else 1.0))   # the first floor's stops start out big
	var mid := -1.0            # the mid-run boss stands in the pass, whatever the run's length
	for f in floors.size():
		if floors[f].size() == 1 and floors[f][0].type == "midboss": mid = at[f]
	if mid <= 0: return at.map(func(v): return LEFT + v * (RIGHT - LEFT) / at[-1])
	return at.map(func(v): return LEFT + v * (PASS - LEFT) / mid if v <= mid else PASS + (v - mid) * (RIGHT - PASS) / (at[-1] - mid))

# the same number every time for the same stop, so the map never changes between visits
static func _rnd(a: int, salt: int) -> float:
	var h := (a * 73856093) ^ (salt * 19349663)
	h = ((h >> 13) ^ h) * 1274126177 & 0x7FFFFFFF
	return (h % 1000) / 1000.0

func refresh(d: Dictionary) -> void:
	_d = d
	_state.clear()
	var visited: Array = d.visited.map(func(v): return int(v))
	var reach: Array = d.reach.map(func(v): return int(v))
	var open := {}             # every stop you can still get to
	var todo: Array = reach.duplicate()
	while not todo.is_empty():
		var id: int = todo.pop_back()
		if open.has(id): continue
		open[id] = true
		for m in _node[id].next: todo.append(int(m))
	var here := -1 if d.at == null else int(d.at)
	for id in _node:
		_state[id] = "here" if id == here else ("done" if id in visited else ("next" if id in reach else ("ahead" if open.has(id) else "lost")))
	queue_redraw()

# ---------- the land ----------
# 0: nothing may stand there (the sea, the shore, the painted mountains), 128: low things only (a field), 255: anything
static func _ground(p: Vector2) -> int:
	if _where == null: _where = (load(DIR + "where.png") as Texture2D).get_image()
	var c := Vector2i((p / CELL).floor())
	return 0 if c.x < 0 or c.y < 0 or c.x >= _where.get_width() or c.y >= _where.get_height() else int(_where.get_pixelv(c).r8)

static func _land(x: float) -> int: return 0 if x < PASS else (1 if x < ASH else 2)

# a river through the meadows from sea to sea, always between two stops, and a bridge wherever a road crosses it
func _flow(xs: Array, bend_: int) -> void:
	var best := INF
	var x := 0.0
	for f in range(1, xs.size()):     # where it runs over the fewest fields
		var m: float = (xs[f] + xs[f - 1]) / 2.0
		if m < LEFT + 60 or m > PASS - 260: continue
		var cost := _rnd(f + bend_, 5) * 6.0
		for k in 90: if _ground(Vector2(m, 180 + k * 9)) == 128: cost += 1.0
		if cost < best: best = cost; x = m
	if best == INF: return
	var north := 150.0
	while north < CY and _ground(Vector2(x, north)) == 0: north += 4
	var south := 1030.0
	while south > CY and _ground(Vector2(x, south)) == 0: south -= 4
	north -= 24; south += 41          # the shore is 20 from where things may stand, and the south one has a cliff
	var pts := PackedVector2Array(); var ws := PackedFloat32Array()
	for i in 61:
		var u := i / 60.0
		var y := lerpf(north, south, u)
		var free := clampf((absf(y - CY) - 200) / 160.0, 0.0, 1.0)    # it may wander where no stops are
		pts.append(Vector2(x + sin(y * 0.021 + bend_) * lerpf(8, 30, free) + sin(y * 0.055 + bend_ * 2) * 4.0, y)); ws.append(lerpf(6, 13, u) + 2.2 * sin(y * 0.047 + bend_ * 3) + (10.0 * (u - 0.93) / 0.07 if u > 0.93 else 0.0))
	_river = [pts, ws]
	for k in _roads:
		var road: PackedVector2Array = _roads[k]
		for i in range(1, road.size()):
			for j in range(1, pts.size()):
				var hit = Geometry2D.segment_intersects_segment(road[i - 1], road[i], pts[j - 1], pts[j])
				if hit != null:
					var way := (road[i] - road[i - 1]).normalized()
					_bridges.append([hit, way, minf(ws[j] / maxf(0.3, absf(way.cross((pts[j] - pts[j - 1]).normalized()))) + 12.0, 42.0)])

# the places, hills, woods and rocks, by land, where no road or stop is
func _scatter(bend_: int) -> void:
	_props.clear()
	var taken := {}            # squares (12 wide) that a road or the river crosses
	for line in _roads.values() + ([] if _river.is_empty() else [_river[0]]):
		for q in line:
			for x in range(-2, 3):
				for y in range(-2, 3): taken[Vector2i(int(q.x / 12) + x, int(q.y / 12) + y)] = true
	var r := RandomNumberGenerator.new()
	r.seed = 11 + int(_node.size()) + bend_ * 7919
	var boxes: Array = []      # what stands already: a tree may not hide it
	# room for a thing w wide and h tall with its foot at p
	var fits := func(p: Vector2, w: float, h: float, apart: float) -> bool:
		for c in [Vector2.ZERO, Vector2(-w / 2, 0), Vector2(w / 2, 0), Vector2(0, -h * 0.5), Vector2(-w / 2, -h * 0.5), Vector2(w / 2, -h * 0.5)]: if _ground(p + c) != 255: return false
		var box := Rect2(p - Vector2(w / 2, h), Vector2(w, h + 5))
		for o in _pos: if box.grow(stop_radius_of(id_type(o)) + 15).has_point(_pos[o]): return false
		for o in boxes: if box.grow(apart).intersects(o): return false
		for x in range(int(box.position.x / 12), int(box.end.x / 12) + 1):
			for y in range(int(box.position.y / 12), int(box.end.y / 12) + 1): if taken.has(Vector2i(x, y)): return false
		return true
	var ends := [[120.0, PASS], [PASS, ASH], [ASH, SHEET.x - 150]]
	for l in 3:
		var left: Array = SITES[l].duplicate()
		for i in 420:
			if left.is_empty(): break
			var z := _tex(left[0] + ".png").get_size() * ART * Vector2(0.62, 1)     # its shadow's room at both sides left out
			var p := Vector2(r.randf_range(ends[l][0], ends[l][1]), r.randf_range(250, 965))
			if not fits.call(p, z.x, z.y, 46.0): continue
			boxes.append(Rect2(p - Vector2(z.x / 2, z.y), z)); _props.append([p, left.pop_front(), 1.0])
	for i in 200:
		var p := Vector2(r.randf_range(130, SHEET.x - 150), r.randf_range(250, 970))
		if not fits.call(p, 112, 50, 30.0): continue
		boxes.append(Rect2(p - Vector2(56, 50), Vector2(112, 50)))
		_props.append([p, ["hill%d", "dune%d", "crag%d"][_land(p.x)] % (r.randi() % 2), 1.0])
		if boxes.size() >= 30: break
	# woods: each a patch of trees standing close, thinner at its rim; then a few on their own
	var feet := {}             # squares (24 wide) with trees in them
	var plant := func(p: Vector2, near: float) -> void:
		if _ground(p) != 255 or _ground(p + Vector2(0, -14)) == 0 or _ground(p + Vector2(0, -34)) == 128 or _props.size() > 470: return
		for y in range(0, 4): if taken.has(Vector2i(int(p.x / 12), int(p.y / 12) - y)): return
		for y in range(0, 2): for x in [-1, 1]: if taken.has(Vector2i(int(p.x / 12) + x, int(p.y / 12) - y)): return
		for o in _pos: if (_pos[o] as Vector2).distance_to(p + Vector2(0, -18)) < stop_radius_of(id_type(o)) + 30: return
		for o in boxes: if p.x > o.position.x - 14 and p.x < o.end.x + 14 and p.y > o.position.y + 6 and p.y < o.end.y + 46: return
		var sq := Vector2i(p / 24)
		for x in range(-1, 2):
			for y in range(-1, 2):
				for o in feet.get(sq + Vector2i(x, y), []): if ((o - p) * Vector2(1, 1.5)).length() < near: return
		if not feet.has(sq): feet[sq] = []
		feet[sq].append(p)
		var kinds: Array = TREES[_land(p.x)]
		_props.append([p, kinds[r.randi() % kinds.size()] if r.randf() > 0.04 else "rocks0", r.randf_range(0.82, 1.1)])
	for i in 40:
		var c := Vector2(r.randf_range(110, SHEET.x - 130), r.randf_range(225, 975))
		var big := Vector2(r.randf_range(45, 120), r.randf_range(28, 62)) * (0.8 if c.x > ASH else 1.0)
		for k in int(big.x * big.y / 140.0):
			var a := r.randf() * TAU
			plant.call(c + Vector2(cos(a), sin(a)) * big * sqrt(r.randf()), 23.0 if c.x < ASH else 34.0)
	for i in 420: plant.call(Vector2(r.randf_range(100, SHEET.x - 120), r.randf_range(215, 985)), 62.0)
	_props.sort_custom(func(a, b): return a[0].y < b[0].y)

func id_type(id: int) -> String: return str(_node[id].type)
static func stop_radius_of(type: String) -> float: return {"boss": 84.0, "midboss": 74.0}.get(type, 47.0)

# the sheet is as tall as the window under the top bar; on a much taller or wider window it is centred on the dark table
func _fit() -> void:
	var s := Vector2(clampf(size.x / SHEET.x, SNUG, 1.15), clampf((size.y - TOP) / (SHEET.y - TOP), 0.5, 1.15))
	var spare := Vector2(size.x - SHEET.x * s.x, size.y - TOP - (SHEET.y - TOP) * s.y) / 2
	_xf = Transform2D(Vector2(s.x, 0), Vector2(0, s.y), Vector2(spare.x, TOP + spare.y - TOP * s.y))
	queue_redraw()

func stop_pos(id: int) -> Vector2: return _xf * _pos[id]
func stop_ids() -> Array: return _pos.keys()
func stop_radius(id: int) -> float:
	if _node[id].type in ["boss", "midboss"]: return stop_radius_of(id_type(id))
	return 47.0 if _state[id] in ["next", "here"] else 37.0

# what a stop takes up on the screen
func stop_rect(id: int) -> Rect2: return Rect2(stop_pos(id), Vector2.ZERO).grow(stop_radius(id) + 4)

# ---------- where a pop-up of this size hides the least ----------
# It must leave the stop itself and the stops you can go to clear, then the stops and roads that lead to it and on from it, the
# nearest most, then the rest of the way to the boss; what you have passed doesn't count. Near the stop beats far from it.
# room: the part of the map that shows on the screen, under the top bar
func place_card(id: int, z: Vector2, room: Rect2, keep_off := Rect2()) -> Vector2:
	var on_way := {}           # every stop on a way through this one
	for ends in [[0, 1], [1, 0]]:
		var todo := [id]
		while not todo.is_empty():
			var x: int = todo.pop_back()
			for r in _roads:
				if r[ends[0]] == x and not on_way.has(r[ends[1]]):
					on_way[r[ends[1]]] = true
					todo.append(r[ends[1]])
	var weights := [[keep_off, 100.0]]   # the co-op team's strip under the top bar
	for k in _pos:
		if not room.intersects(stop_rect(k)): continue
		var w := 0.0
		if k == id: w = 100.0
		elif _state[k] in ["next", "here"]: w = 40.0
		elif _state[k] == "ahead": w = (4.0 + 10.0 / maxf(1.0, absf(_node[k].floor - _node[id].floor))) if on_way.has(k) else 5.0
		else: w = 0.15
		weights.append([stop_rect(k), w])
	var by_it := PackedVector2Array()   # its own roads, a point every few steps
	for r in _roads:
		if (r.x == id or r.y == id) and _road_state(r) in ["ahead", "next"]:
			for i in range(1, 25, 2): by_it.append(_xf * _roads[r][i])
	var me := stop_pos(id)
	var best := room.position
	var least := INF
	var y := room.position.y
	while y <= room.end.y - z.y - 16:
		var x := room.position.x + 24.0
		while x <= room.end.x - z.x - 24:
			var r := Rect2(x, y, z.x, z.y)
			var near := Vector2(clampf(me.x, x, x + z.x), clampf(me.y, y, y + z.y))
			var cost := maxf(0.0, me.distance_to(near) - stop_radius(id) - 14.0) / 30.0
			for q in weights:
				if cost >= least: break
				if r.intersects(q[0]): cost += q[1]
				elif q[1] < 100.0 and Geometry2D.get_closest_point_to_segment(q[0].get_center(), me, near).distance_to(q[0].get_center()) < q[0].size.x / 2: cost += 6.0   # its line would cross this stop
			for p in by_it:
				if cost >= least: break
				if r.has_point(p): cost += 0.3
			if cost < least:
				least = cost
				best = Vector2(x, y)
			x += 32.0
		y += 32.0
	return best

# ---------- travelling ----------
# your banner goes along the road to a stop, then done; false when there is no road to show
func walk(id: int, done: Callable) -> bool:
	var road = _roads.get(Vector2i(-1 if _d.at == null else int(_d.at), id))
	if road == null: return false
	_walk = [road, 0.0]
	var t := create_tween()
	t.tween_method(func(k: float): _walk[1] = k; queue_redraw(), 0.0, 1.0, 0.55).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	t.tween_callback(done)
	return true

# ---------- drawing ----------
func _tex(n: String) -> Texture2D:
	if not _art.has(n): _art[n] = load(DIR + n)
	return _art[n]

func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color("#1b1310"))
	draw_texture_rect(_tex("sheet.webp"), _xf * Rect2(Vector2.ZERO, SHEET), false)
	_water()
	for o in _props: _sprite(o[1] + ".png", _xf * (o[0] as Vector2), float(o[2]))
	for b in _bridges: _bridge(b)
	for pass_ in ["lost", "ahead", "walked", "next"]:
		for k in _roads:
			if _road_state(k) == pass_: _road(k, pass_)
	if _d.get("sel") != null and card.has_area():
		var to := stop_pos(int(_d.sel))
		var from := to.clamp(card.position + Vector2(30, 6), card.end - Vector2(30, 6))
		if from.distance_to(to) > stop_radius(int(_d.sel)) + 30:
			for w in [[INK, 11.0], [GOLD, 5.0]]: draw_line(from, to, w[0], w[1], true)
	for id in _pos: _stop(id)
	_banner()

func _sprite(n: String, foot: Vector2, s := 1.0, col := Color.WHITE) -> void:
	var t := _tex(n)
	var z := t.get_size() * ART * s
	draw_texture_rect(t, Rect2(foot - Vector2(z.x / 2, z.y), z), false, col)

# the river: ink banks pressed hard and let go, flat water, a deeper run that leans from one bank to the other, and ripples
func _water() -> void:
	if _river.is_empty(): return
	var pts: PackedVector2Array = _river[0]; var ws: PackedFloat32Array = _river[1]; var n := pts.size()
	var side := func(i: int, k: float) -> Vector2: return _xf * (pts[i] + (pts[maxi(i - 1, 0)] - pts[mini(i + 1, n - 1)]).normalized().orthogonal() * k)     # k to the right of its middle
	for q in [[INK, 0], [Color("#86c6bf"), 1], [Color("#4f9aa6"), 2]]:
		var left := PackedVector2Array(); var right := PackedVector2Array()
		for i in range([2, 0, 3][q[1]], n - [3, 0, 2][q[1]]):
			var lean := sin(i * 0.45) * ws[i] * 0.34
			left.append(side.call(i, [-ws[i] - 3.0 - 1.4 * sin(i * 0.7), -ws[i], lean - ws[i] * 0.5][q[1]])); right.append(side.call(i, [ws[i] + 3.0 + 1.4 * sin(i * 0.9 + 2), ws[i], lean + ws[i] * 0.5][q[1]]))
		var tint := PackedColorArray()      # it runs out into the sea at both ends
		for i in left.size(): tint.append(Color(q[0], minf(1.0, minf(i, left.size() - 1 - i) / (2.0 if q[1] == 0 else 4.0))))
		var back := tint.duplicate(); back.reverse(); right.reverse()
		for edge in [left, right]: draw_polyline_colors(edge, tint if edge == left else back, 1.2, true)      # soft edges
		left.append_array(right); tint.append_array(back)
		draw_polygon(left, tint)
	for i in range(4, n - 5, 3):      # a ripple here and there: a short bow across the stream
		if _rnd(i, 7) < 0.45: continue
		var k := (_rnd(i, 8) - 0.5) * ws[i]; var w := ws[i] * lerpf(0.25, 0.42, _rnd(i, 9))
		draw_polyline(PackedVector2Array([side.call(i, k - w), side.call(i, k) + Vector2(0, 3), side.call(i, k + w)]), Color("#eef5e6", 0.9), 1.8, true)

# planks laid across the river where a road crosses it, with a rail on both sides
func _bridge(b: Array) -> void:
	var c: Vector2 = _xf * (b[0] as Vector2); var d: Vector2 = b[1]; var o := d.orthogonal(); var l: float = b[2]
	draw_line(c - d * (l + 3), c + d * (l + 3), INK, 34, true)
	draw_line(c - d * l, c + d * l, Color("#b98d55"), 27, true)
	var n := int(l / 4)
	for i in range(-n, n + 1): draw_line(c + d * i * 4.0 - o * 13, c + d * i * 4.0 + o * 13, Color(INK, 0.75 if i % 2 == 0 else 0.3), 1.6, true)
	for s in [-1, 1]:
		draw_line(c - d * (l + 5) + o * 15 * s, c + d * (l + 5) + o * 15 * s, INK, 7, true); draw_line(c - d * (l + 3) + o * 15 * s, c + d * (l + 3) + o * 15 * s, Color("#8a6238"), 3, true)
		for e in [-1, 1]: draw_circle(c + d * (l + 4) * e + o * 15 * s, 5.5, INK, true, -1, true); draw_circle(c + d * (l + 4) * e + o * 15 * s, 3.2, Color("#d9b071"), true, -1, true)

func _road_state(k: Vector2i) -> String:
	if _state[k.x] in ["done", "here"] and _state[k.y] in ["done", "here"]:
		var v: Array = _d.visited.map(func(x): return int(x))
		var i := v.find(k.x)
		if i >= 0 and i + 1 < v.size() and v[i + 1] == k.y: return "walked"
	if _state[k.x] == "here": return "next"
	return "ahead" if _state[k.x] in ["next", "ahead"] else "lost"

# how far from a stop's middle its road begins: a boss's ring is open between its teeth
func _edge(id: int) -> float: return stop_radius(id) * 0.84 if _node[id].type in ["boss", "midboss"] and not _state[id] in ["next", "here"] else stop_radius(id) + 5

func _road(k: Vector2i, st: String) -> void:
	var pts := PackedVector2Array()
	for p in _roads[k]: pts.append(_xf * p)
	pts = _cut(pts, _edge(k.x), _edge(k.y))
	if pts.size() < 2: return
	match st:
		"lost": _dashes(pts, 7, 8, Color(INK, 0.24), 3)
		"ahead":   # a pale track under the dashes, so that they read on any ground
			draw_polyline(pts, Color(PAPER, 0.5), 11, true)
			_dashes(pts, 11, 8, Color(INK, 0.95), 4.6)
		"walked":
			draw_polyline(pts, Color(INK, 0.9), 11, true)
			draw_polyline(pts, WALKED, 6, true)
		"next":
			draw_polyline(pts, INK, 15, true)
			draw_polyline(pts, GOLD, 9, true)

func _stop(id: int) -> void:
	var p := stop_pos(id)
	var proving: bool = _node[id].has("dare")   # the Challenge: its own mark, and its dare's badge like a stop a dare lies on
	var t: String = "echo" if _node[id].get("echo") != null else "proving" if proving else str(_node[id].type)
	var s: String = _state[id]
	var sel: bool = _d.get("sel") != null and int(_d.sel) == id
	var lit: bool = s == "next" or sel or hover == id
	if t in ["boss", "midboss"]:
		var R := stop_radius(id)
		if lit:
			draw_circle(p, R + 12, Color("#ffe08a", 0.35), true, -1, true)
			draw_circle(p, R + 5, GOLD, true, -1, true)
			if sel: draw_arc(p, R + 9, 0, TAU, 80, Color("#fffbe8"), 6, true)
		draw_texture_rect(Icons.boss_seal(t, s == "done"), Rect2(p - Vector2(R, R), Vector2(R, R) * 2), false, Color(1, 1, 1, 0.42 if s == "lost" else 1.0))
		if s == "done": _tick(p + Vector2(0.64, 0.64) * R, 17, _node[id].get("lost", false))
		elif t == "boss": _twists(id, [p + Vector2(0.66, -0.66) * R, p + Vector2(0.94, 0.02) * R], 62.0)   # the last boss of an Endless run's later loops has one too
		return
	var r := stop_radius(id)
	var a := 0.42 if s == "lost" else 1.0
	var face := Color(Icons.BADGE.get(t, Icons.BADGE.battle)[0])
	if lit:
		draw_circle(p, r + 13, Color("#ffe08a", 0.35), true, -1, true)
		draw_circle(p, r + 7, GOLD, true, -1, true)
		if sel: draw_arc(p, r + 11, 0, TAU, 64, Color("#fffbe8"), 6, true)   # the one the pop-up is about
	draw_circle(p + Vector2(0, 3), r + 1, Color(0.1, 0.05, 0.02, 0.35 * a), true, -1, true)
	draw_circle(p, r, Color(INK, a), true, -1, true)
	draw_circle(p, r - 3, Color(GOLD if proving else PAPER, a), true, -1, true)
	draw_circle(p, r - 6, Color(face.lerp(Color("#8d7a5c"), 0.45) if s == "done" else face, a), true, -1, true)
	var z := Vector2.ONE * r * 1.22
	draw_texture_rect(Icons.map_glyph(t), Rect2(p - z / 2, z), false, Color(1, 1, 1, a))
	if s != "done": _twists(id, [p + Vector2(r, -r) * 0.72, p + Vector2(1.12, 0.42) * r], 54.0 if r > 40 else 47.0, a)   # on its shoulder, a second one under it
	var dare = Run.dareAt(_d.run, _node[id]) if _d.get("run") != null else null   # and a dare's, on the other one
	if proving: dare = Run.EVENT(_node[id].dare)
	if dare != null and s != "done":
		var w := Vector2.ONE * (56.0 if r > 40 else 48.0)
		draw_texture_rect(Icons.dare(dare.id, 96), Rect2(p + Vector2(-r, -r) * 0.72 - w / 2, w), false, Color(1, 1, 1, a))
	if s == "done": _tick(p + Vector2(r * 0.72, r * 0.68), 12, _node[id].get("lost", false))

# the battle twists' badges
func _twists(id: int, at: Array, w: float, a := 1.0) -> void:
	var tw := Run.twists(_d.run if _d.get("run") != null else {}, _node[id])
	for i in tw.size(): draw_texture_rect(Icons.twist(tw[i].id, 96), Rect2(at[i] - Vector2(w, w) / 2, Vector2(w, w)), false, Color(1, 1, 1, a))

# a stop you have passed: a green tick, or for a battle you lost a red cross
func _tick(p: Vector2, r: float, lost := false) -> void:
	draw_circle(p, r, INK, true, -1, true)
	draw_circle(p, r - 2.5, Color("#9c2f26" if lost else "#4f8a3a"), true, -1, true)
	if lost:
		for way in [-1.0, 1.0]: draw_line(p + Vector2(-0.34 * way, -0.34) * r, p + Vector2(0.34 * way, 0.34) * r, Color("#fff6dc"), 3, true)
		return
	draw_polyline(PackedVector2Array([p + Vector2(-r * 0.4, 0), p + Vector2(-r * 0.1, r * 0.35), p + Vector2(r * 0.45, -r * 0.35)]), Color("#fff6dc"), 3, true)

func _banner() -> void:
	if _walk != null:
		_sprite("banner.png", _xf * _at(_walk[0], _walk[1] * _length(_walk[0])) + Vector2(6, 14))
	elif _d.at != null:
		_sprite("banner.png", stop_pos(int(_d.at)) + Vector2(stop_radius(int(_d.at)) * 0.8 if _node[int(_d.at)].type == "midboss" else 6.0, 14))
	else:   # before the first stop your banner stands on the shore, facing the first floor
		_sprite("banner.png", _xf * Vector2(LEFT - 78, CY + 40), 1.1)

static func _length(pts: PackedVector2Array) -> float:
	var l := 0.0
	for i in range(1, pts.size()): l += pts[i].distance_to(pts[i - 1])
	return l

static func _at(pts: PackedVector2Array, d: float) -> Vector2:
	for i in range(1, pts.size()):
		var s := pts[i].distance_to(pts[i - 1])
		if d <= s: return pts[i - 1].lerp(pts[i], d / maxf(s, 0.001))
		d -= s
	return pts[-1]

static func _cut(pts: PackedVector2Array, from: float, to: float) -> PackedVector2Array:
	var l := _length(pts)
	var out := PackedVector2Array()
	if l <= from + to + 4: return out
	for i in 25: out.append(_at(pts, lerpf(from, l - to, i / 24.0)))
	return out

func _dashes(pts: PackedVector2Array, on: float, off: float, col: Color, w: float) -> void:
	var l := _length(pts)
	var d := 0.0
	while d < l:
		draw_line(_at(pts, d), _at(pts, minf(d + on, l)), col, w, true)
		d += on + off
