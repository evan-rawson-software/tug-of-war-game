# Building shapes (Evan, 2026-12-21): every shape is one piece, turns come round, placing follows the tiles and not the box, and
# sets of six fit the base if you plan.
extends "res://godot/tests/test.gd"

func run() -> bool:
	var W := int(GD.CFG.gridW)
	var H := int(GD.CFG.gridH)
	for d in GD.BUILDINGS:
		ok(d.shape.size() == d.h and d.shape.all(func(r): return r.length() == d.w and r.replace("#", "").replace(".", "") == ""), d.id + ": rows are even and give w and h")
		var c := Sim.tiles(d, 0)
		var seen := {c[0]: true}
		var todo := [c[0]]
		while todo.size():
			var p: Vector2i = todo.pop_back()
			for s in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
				if p + s in c and not seen.has(p + s):
					seen[p + s] = true
					todo.append(p + s)
		ok(seen.size() == c.size(), d.id + ": one piece")
		ok(Sim.turns(d) in [1, 2, 4], d.id + ": 1, 2 or 4 ways round")
		for t in 4:
			var q := Sim.tiles(d, t)
			var f := Sim.foot(d, t)
			var xs := q.map(func(p): return p.x)
			var ys := q.map(func(p): return p.y)
			ok(q.size() == c.size() and xs.min() == 0 and ys.min() == 0 and xs.max() == f.x - 1 and ys.max() == f.y - 1, "%s: turn %d fills its box" % [d.id, t])
			# a quarter turn clockwise takes (x, y) to (height - 1 - y, x)
			ok(_sorted(q.map(func(p): return Vector2i(f.y - 1 - p.y, p.x))) == _sorted(Sim.tiles(d, t + 1)), "%s: turn %d leads to the next one" % [d.id, t])
	# a base of 8 by 8, and no building of more than 7 tiles (Evan, 2026-12-26: "make the big buildings (6 or more squares) use one fewer square each",
	# "make their shapes a little bit simpler too", "maybe 1 extra row and 1 extra column")
	ok(W == 8 and H == 8, "the base is 8 by 8")
	ok((GD.BUILDINGS + GD.COMMANDER_BUILDINGS + GD.UNIQUE_BUILDINGS).all(func(d): return d.cells.size() <= 7 and _no_hole(d)), "no shape has a hole or more than 7 tiles")
	for c in GD.RUN.COMMANDERS:
		ok(c.base.size() == H and c.base.all(func(r): return r.length() == W), c.id + ": the base is as big as the board")
	# what stands in the gap of a horseshoe touches it, and a Moonwell triggers what it touches again
	var set1 := ["e_light", "de_earth", "h_storm", "d_storm"]
	var st := battle(set1, true)
	var s: Sim.SideState = st.sides[0]
	ok(Sim.place(st, 0, "e_light", 1, 1) != null and s.cells.size() == 7, "the Moonwell covers 7 tiles")
	ok(Sim.place(st, 0, "de_earth", 2, 2) == null, "not on top of a building")
	var g = Sim.place(st, 0, "de_earth", 1, 1)
	ok(g != null and Sim.neighbors(s, g).size() == 1 and g in Sim.retriggered(s), "a Gargoyle Perch stands in its corner and is triggered again")
	var u = Sim.place(st, 0, "h_storm", 4, 4, 2)
	ok(u != null and u.rot == 2 and s.cells.get(Vector2i(4, 4)) == u.uid and not s.cells.has(Vector2i(5, 5)), "the horseshoe turned half way round opens to the front")
	var rod = Sim.place(st, 0, "d_storm", 5, 5)
	ok(rod != null and u in Sim.auraTouch(s, rod), "a Lightning Rod fits in the horseshoe and touches it")
	var snap = JSON.parse_string(JSON.stringify(Sim.snapshot(s)))
	var b2 := battle(set1, true)
	Sim.setBase(b2, 0, snap)
	ok(_sorted(b2.sides[0].cells.keys()) == _sorted(s.cells.keys()) and JSON.parse_string(JSON.stringify(Sim.snapshot(b2.sides[0]))) == snap, "a recorded base comes back the same, turns included")
	snap.b[2][3] = true
	var b3 := battle(set1, true)
	Sim.setBase(b3, 0, snap)
	ok(b3.sides[0].placed[2].rot == 1 and b3.sides[0].placed[2].w == 2, "an old save with true for turned still loads, as one turn")
	Sim.sell(st, 0, u.uid)
	ok(not s.cells.has(Vector2i(4, 4)) and Sim.canPlace(s, GD.DEF.h_storm, 4, 4, 2), "selling frees the tiles")
	# the opening board: 6 by 6 in the middle, and shapes may not hang over its edge
	s = battle(["de_frost"]).sides[0]
	var lg: Dictionary = GD.DEF.de_frost
	ok(Sim.canPlace(s, lg, 1, 1) and Sim.canPlace(s, lg, 2, 1) and not Sim.canPlace(s, lg, 3, 1) and not Sim.canPlace(s, lg, 0, 1) and Sim.canPlace(s, lg, 1, 1, 1), "the long gallery fits the opening board, both ways, and may not hang over it")
	# Surveyor's Stakes: 6 more tiles from the first round, and never past the whole board
	var open := func(rules): return Sim.newBattle(["h_fire"], Sim.rollEnemy(3), {"player": {"rules": rules}}).sides[0].unlocked.size()
	ok(open.call({"stakes": 1}) == open.call({}) + int(GD.CFG.stakesTiles) and open.call({}) == 36, "Surveyor's Stakes opens more tiles")
	ok(GD.START_CELLS.size() + GD.UNLOCK_ORDER.size() == W * H and _sorted(GD.START_CELLS + GD.UNLOCK_ORDER) == _sorted(range(W * H).map(func(i): return Vector2i(i % W, i / W))), "every tile opens once")
	return _puzzle(W, H)

# whether every empty tile of the box can be reached from outside it
static func _no_hole(d: Dictionary) -> bool:
	var got := {Vector2i(-1, -1): true}
	var todo := [Vector2i(-1, -1)]
	while todo.size():
		var p: Vector2i = todo.pop_back()
		for o in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
			var q: Vector2i = p + o
			if q.x < -1 or q.y < -1 or q.x > d.w or q.y > d.h or got.has(q) or q in Sim.tiles(d, 0): continue
			got[q] = true
			todo.append(q)
	return got.size() + d.cells.size() == (d.w + 2) * (d.h + 2)

static func _sorted(a: Array) -> Array:
	var b := a.duplicate()
	b.sort()
	return b

func battle(ids: Array, open := false) -> Dictionary:
	var st := Sim.newBattle(ids, Sim.rollEnemy(3))
	st.sides[0].gold = 1e6
	if open: open_all(st.sides[0])
	return st

# ---- the puzzle: random sets of six (picked as often as the shop and rewards offer each rarity), one of each ----
var _left := 0
func _puzzle(W: int, H: int) -> bool:
	var bit := func(p: Vector2i): return 1 << (p.y * W + p.x)
	var open := func(r): return (GD.START_CELLS + GD.UNLOCK_ORDER.slice(0, (r - 1) * int(GD.CFG.unlockPerRound))).reduce(func(m, c): return m | bit.call(c), 0)
	var spots := {}
	for d in GD.BUILDINGS:
		spots[d.id] = []
		for t in Sim.turns(d):
			var f := Sim.foot(d, t)
			for y in H - f.y + 1:
				for x in W - f.x + 1: spots[d.id].append(Sim.tiles(d, t).reduce(func(m, c): return m | bit.call(c + Vector2i(x, y)), 0))
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	var weight := {"Bronze": 5.0, "Silver": 2.2, "Gold": 1.0}
	var n := int(args[0]) if args.size() else 200
	var by := {}
	var never := 0
	for k in n:
		var six := []
		while six.size() < 6:
			var rest := GD.BUILDINGS.filter(func(d): return not d.id in six)
			six.append(rest[rng.rand_weighted(PackedFloat32Array(rest.map(func(d): return weight[d.rarity])))].id)
		six.sort_custom(func(a, b): return GD.DEF[a].cells.size() > GD.DEF[b].cells.size())
		var r := 1
		while r <= 9:
			_left = 20000
			if _fits(six, 0, open.call(r), spots): break
			r += 1
		if r > 9: never += 1
		else: by[r] = by.get(r, 0) + 1
	ok(never == 0, "every set of six fits once the board is open")
	ok(range(1, 5).reduce(func(a, r): return a + by.get(r, 0), 0) >= 0.9 * n, "nine sets in ten fit by round 4")
	print("sets of six that fit, by the first round they do: ", by)
	return true

func _fits(six: Array, i: int, free: int, spots: Dictionary) -> bool:
	if i == six.size(): return true
	_left -= 1
	if _left < 0: return false
	for m in spots[six[i]]:
		if m & free == m and _fits(six, i + 1, free & ~m, spots): return true
	return false
