# The inventory: a grid that holds every building copy you own, each in its real shape (Evan, 2026-12-21: "a new
# inventory that is a grid itself", then "Limited space"). Rules only, no nodes.
# run.bag = {open, bought, rubble, first}: how many of the grid's tiles are open, how often room was bought, and how many were
# open when the run began (older saves lack it: 20). They open in one fixed order, starting from the
# CFG.start corner block and growing out from it. Every pool entry has at = [x, y, r]: the top-left tile of its
# shape turned r quarter turns clockwise. A building only joins the pool when it has a place.
# "layout" below is {pool key: [x, y, r]} for the whole pool, plus "new" for a building being taken.
extends RefCounted

const GD := preload("res://godot/sim/game_data.gd")
const NEW := "new"

static func cfg() -> Dictionary:
	GD.ensure()
	return GD.RUN.BAG

static var _order: Array = []
# the grid's tiles in the order they open: the start block, then ring after ring: down its right side, then along its foot
static func order() -> Array:
	if _order.is_empty():
		var C := cfg()
		var out := []
		for y in int(C.h):
			for x in int(C.w):
				var ring := maxi(0, maxi(x - int(C.start[0]) + 1, y - int(C.start[1]) + 1))
				var k := y * 100 + x
				if ring > 0: k = ring * 10000 + (y if x == int(C.start[0]) - 1 + ring else 100 + x)
				out.append([k, Vector2i(x, y)])
		out.sort_custom(func(a, b): return a[0] < b[0])
		_order = out.map(func(v): return v[1])
	return _order

static func total() -> int:
	return int(cfg().w) * int(cfg().h)
static func start_open() -> int:
	return int(cfg().start[0]) * int(cfg().start[1])

static func new_bag() -> Dictionary:
	return {"open": start_open(), "first": start_open()}

# {Vector2i: true} for the open tiles
static func open_tiles(run: Dictionary) -> Dictionary:
	var out := {}
	var o := order()
	for i in mini(int(run.bag.open), o.size()): out[o[i]] = true
	for t in rubble(run): out.erase(t)
	return out

# difficulty tier Dead Weight: tiles that never open, as [Vector2i]. bag.rubble holds them as [[x, y]]
static func rubble(run: Dictionary) -> Array:
	return run.bag.get("rubble", []).map(func(t): return Vector2i(int(t[0]), int(t[1])))

# a lump of rubble somewhere in the start block, picked by the run's seed: shapes are rows of text, # for a tile
static func drop_rubble(run: Dictionary, shapes: Array) -> void:
	var g := RandomNumberGenerator.new()
	g.seed = int(run.seed) + 90001
	var cells := []
	var rows: Array = shapes[g.randi() % shapes.size()]
	for y in rows.size():
		for x in str(rows[y]).length():
			if rows[y][x] == "#": cells.append(Vector2i(x, y))
	cells = turned(cells, g.randi() % 4)
	var far := Vector2i.ZERO
	for c in cells: far = Vector2i(maxi(far.x, c.x), maxi(far.y, c.y))
	var at := Vector2i(g.randi() % (int(cfg().start[0]) - far.x), g.randi() % (int(cfg().start[1]) - far.y))
	run.bag.rubble = cells.map(func(c): return [c.x + at.x, c.y + at.y])

# opens n more tiles; the number that did open
static func grow(run: Dictionary, n: int) -> int:
	var was := int(run.bag.open)
	run.bag.open = mini(total(), was + n)
	return int(run.bag.open) - was

# the market's room for sale: how many tiles one buy opens (0 once the whole grid is open) and what it costs now
static func room_left(run: Dictionary) -> int:
	return mini(int(cfg().tiles), total() - int(run.bag.open))
static func room_price(run: Dictionary) -> float:
	return float(cfg().price) + float(cfg().priceStep) * float(run.bag.get("bought", 0))

# ---------- shapes ----------
# the tiles a building covers, [Vector2i] from (0, 0): its own cell list when it has one, else its whole w by h
static func shape(def: Dictionary) -> Array:
	var list = def.get("cells")
	var out := []
	if list is Array and not list.is_empty():
		for c in list: out.append(Vector2i(int(c[0]), int(c[1])))
	else:
		for y in int(def.get("h", 1)):
			for x in int(def.get("w", 1)): out.append(Vector2i(x, y))
	return _zero(out)

static func _zero(cells: Array) -> Array:
	var lo := Vector2i(999, 999)
	for c in cells: lo = Vector2i(mini(lo.x, c.x), mini(lo.y, c.y))
	var out := cells.map(func(c): return c - lo)
	out.sort_custom(func(a, b): return a.y < b.y or (a.y == b.y and a.x < b.x))
	return out

# r quarter turns clockwise
static func turned(cells: Array, r: int) -> Array:
	var out := cells
	for i in posmod(r, 4): out = _zero(out.map(func(c): return Vector2i(-c.y, c.x)))
	return out

# the turns that look different (a square has 1, a line 2)
static func turns(cells: Array) -> Array:
	var seen := []
	var out := []
	for r in 4:
		var t := turned(cells, r)
		if not (t in seen):
			seen.append(t); out.append(r)
	return out

static func def_of(e: Dictionary) -> Dictionary:
	return GD.DEF[e.id]

static func tiles_at(def: Dictionary, at) -> Array:
	var p := Vector2i(int(at[0]), int(at[1]))
	return turned(shape(def), int(at[2])).map(func(c): return c + p)

# ---------- fitting ----------
# {Vector2i: key} for the tiles a layout covers
static func taken(run: Dictionary, layout: Dictionary, but := "") -> Dictionary:
	var out := {}
	for e in run.pool:
		if e.key == but or layout.get(e.key) == null: continue
		for t in tiles_at(def_of(e), layout[e.key]): out[t] = e.key
	return out

static func layout_of(run: Dictionary) -> Dictionary:
	var out := {}
	for e in run.pool: out[e.key] = e.get("at")
	return out

static func fits(open: Dictionary, used: Dictionary, tiles: Array) -> bool:
	for t in tiles:
		if not open.has(t) or used.has(t): return false
	return true

# the snuggest free place for a shape: the one whose edges touch the most walls and neighbours, first found on a tie
static func _snug(open: Dictionary, used: Dictionary, cells: Array) -> Variant:
	var best = null
	var bv := -1
	var C := cfg()
	for r in turns(cells):
		var sh := turned(cells, r)
		for y in int(C.h):
			for x in int(C.w):
				var tiles := sh.map(func(c): return c + Vector2i(x, y))
				if not fits(open, used, tiles): continue
				var v := 0
				for t in tiles:
					for d in [Vector2i(0, -1), Vector2i(1, 0), Vector2i(0, 1), Vector2i(-1, 0)]:
						var n: Vector2i = t + d
						if not (n in tiles) and (used.has(n) or not open.has(n)): v += 1
				if v > bv:
					bv = v; best = [x, y, r]
	return best

# where a new building would go by itself, or null when there is no place for it as the inventory lies now
static func spot(run: Dictionary, id) -> Variant:
	return _snug(open_tiles(run), taken(run, layout_of(run)), shape(GD.DEF[id]))

# with this building in the place it would go to by itself, would each of `others` still find a place?
static func leaves_room(run: Dictionary, id, others: Array) -> bool:
	var at = spot(run, id)
	if at == null: return false
	var open := open_tiles(run)
	var used := taken(run, layout_of(run))
	for t in tiles_at(GD.DEF[id], at): used[t] = NEW
	return others.all(func(o): return _any_place(open, used, shape(GD.DEF[o])))
static func _any_place(open: Dictionary, used: Dictionary, cells: Array) -> bool:
	var C := cfg()
	for r in turns(cells):
		var sh := turned(cells, r)
		for y in int(C.h):
			for x in int(C.w):
				if fits(open, used, sh.map(func(c): return c + Vector2i(x, y))): return true
	return false

# is this a whole, legal layout of the pool (and of the new building, when one is being taken)?
static func valid(run: Dictionary, layout, new_id = null) -> bool:
	if typeof(layout) != TYPE_DICTIONARY: return false
	var open := open_tiles(run)
	var used := {}
	var all: Array = run.pool.map(func(e): return [e.key, def_of(e)])
	if new_id != null: all.append([NEW, GD.DEF[new_id]])
	for k in all:
		var at = layout.get(k[0])
		if not (at is Array) or at.size() != 3: return false
		for v in at:
			if not (typeof(v) == TYPE_INT or typeof(v) == TYPE_FLOAT) or float(v) != floorf(float(v)) or absf(float(v)) > 99: return false
		var tiles := tiles_at(k[1], at)
		if not fits(open, used, tiles): return false
		for t in tiles: used[t] = true
	return true

static func apply(run: Dictionary, layout: Dictionary) -> void:
	for e in run.pool: e.at = _ints(layout[e.key])
static func _ints(at) -> Array:
	return [int(at[0]), int(at[1]), int(at[2])]

# the player moved things about (screens send the whole layout once everything has a place)
static func arrange(run: Dictionary, layout) -> bool:
	if not valid(run, layout): return false
	apply(run, layout)
	return true

# the place for a building being taken: the player's layout when they sent one, else the snuggest free place.
# Moves the rest where the layout says and returns the new one's [x, y, r]; null (and nothing moved) when it has none.
static func make_place(run: Dictionary, id, layout = null) -> Variant:
	if layout == null: return spot(run, id)
	if not valid(run, layout, id): return null
	apply(run, layout)
	return _ints(layout[NEW])

# packs these buildings into an empty grid with n open tiles (`but` rubble): [[x, y, r]] in the order given, or null when no try fits.
# Biggest first, then other orders; for bots and for saves from before the grid.
static func pack(defs: Array, open_n: int, tries := 40, but := []) -> Variant:
	var open := {}
	for i in mini(open_n, order().size()): open[order()[i]] = true
	for t in but: open.erase(t)
	var by: Array = range(defs.size())
	var size := defs.map(func(d): return shape(d).size())
	by.sort_custom(func(a, b): return size[a] > size[b] or (size[a] == size[b] and a < b))
	for t in tries:
		var used := {}
		var out := []
		out.resize(defs.size())
		var ok := true
		for i in by:
			var at = _snug(open, used, shape(defs[i]))
			if at == null:
				ok = false
				# the one that didn't fit goes first next time
				by.erase(i); by.push_front(i)
				break
			out[i] = at
			for c in tiles_at(defs[i], at): used[c] = true
		if ok: return out
	return null

# a save from before the grid: everything gets a place, with as many tiles open as that takes
static func settle(run: Dictionary) -> void:
	if run.get("bag") == null: run.bag = new_bag()
	run.bag.open = int(run.bag.open)
	# a save from when the grid began smaller gets the tiles a run begins with now, on top of what it bought
	grow(run, maxi(0, start_open() - int(run.bag.get("first", 20))))
	run.bag.first = start_open()
	if valid(run, layout_of(run)):
		apply(run, layout_of(run))
		return
	var defs: Array = run.pool.map(func(e): return def_of(e))
	while true:
		var at = pack(defs, run.bag.open, 40, rubble(run))
		if at != null:
			for i in run.pool.size(): run.pool[i].at = at[i]
			return
		if int(run.bag.open) >= total(): break
		grow(run, 2)
	# more than the whole grid holds: the last ones wait outside it until the player makes room
	var used := {}
	for e in run.pool:
		e.at = _snug(open_tiles(run), used, shape(def_of(e)))
		if e.at != null:
			for c in tiles_at(def_of(e), e.at): used[c] = true
