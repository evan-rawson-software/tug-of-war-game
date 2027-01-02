# The game's data: every number, building, card text, relic and name, from data/game_data.json. Edit that file to change them;
# docs/numbers.md says what each number means. After a change to the numbers, make the training Echoes again (godot/bots/make_echoes.gd).
extends RefCounted

const PATH := "res://godot/data/game_data.json"
# Aether (Evan, 2026-12-22: "Add a special element that is rare and does +10% to all elements"): an offered building comes as Aether
# in place of its own element with a chance of RUN_CFG.aetherChance (run.gd rollFor). Since 2026-12-30 it counts for itself alone, with a
# bonus at 1, 2 and 3 buildings (sim.gd starlight), and nothing but those buildings adds to it: no tower, relic, commander or twist.
const AETHER := "Aether"
const STEPS := [2, 4, 6]          # how many different buildings of a faction or an element switch its bonus on, and make it stronger
const AETHER_STEPS := [1, 2, 3]
static func steps(tag: String) -> Array: return AETHER_STEPS if tag == AETHER else STEPS
# the highest of them that a count has reached, or 0
static func reached(tag: String, n: int) -> int:
	return steps(tag).reduce(func(at, x): return x if n >= x else at, 0)

static var loaded := false
static var TYPE_TABLE: Dictionary
static var CFG: Dictionary
static var COOP_CFG: Dictionary
static var FACTIONS: Array
static var ELEMENTS: Array         # the six; the rare seventh is AETHER, which nothing that goes through this list can roll, pick or become
static var ELEMENT_RING: Array     # each element beats the next one, the last beats the first (Sim.matchup)
static var BONUS_INFO: Dictionary
static var SUMMONS: Dictionary
static var BUILDINGS: Array
static var COMMANDER_BUILDINGS: Array   # each commander's own building (RUN.COMMANDERS): never on offer, never an enemy's, so not in BUILDINGS
static var UNIQUE_BUILDINGS: Array      # rare finds that change a rule (Run.uniqueOf): one a run at most, never an enemy's, no stat roll, so not in BUILDINGS either
static var HERO_BUILDINGS: Array        # one hero a faction (Sim.isHero): Gold, on offer beside BUILDINGS, one of each a run, never an enemy's
static var DEF: Dictionary         # building id -> definition
static var RUN: Dictionary         # the run layer's data: RUN_CFG, DECK (its size limit), RELICS, BOSS_RULES, TWISTS, NAMES, MAP_STRAIGHT
# worked out from the above
static var BEATS: Dictionary       # element -> the element it beats
static var BEATEN_BY: Dictionary   # element -> the element that beats it
static var START_CELLS: Array      # of Vector2i: the tiles open when a battle starts
static var UNLOCK_ORDER: Array     # of Vector2i: the order the others open in

static func ensure() -> void:
	if loaded:
		return
	var d := read()
	TYPE_TABLE = d.TYPE_TABLE
	CFG = d.CFG
	COOP_CFG = d.COOP_CFG
	FACTIONS = d.FACTIONS
	ELEMENTS = d.ELEMENTS
	ELEMENT_RING = d.ELEMENT_RING
	for i in ELEMENT_RING.size():
		var next = ELEMENT_RING[(i + 1) % ELEMENT_RING.size()]
		BEATS[ELEMENT_RING[i]] = next
		BEATEN_BY[next] = ELEMENT_RING[i]
	BONUS_INFO = d.BONUS_INFO
	SUMMONS = d.SUMMONS
	BUILDINGS = d.BUILDINGS
	DEF = {}
	COMMANDER_BUILDINGS = d.COMMANDER_BUILDINGS
	UNIQUE_BUILDINGS = d.UNIQUE_BUILDINGS
	HERO_BUILDINGS = d.HERO_BUILDINGS
	for b in BUILDINGS + COMMANDER_BUILDINGS + UNIQUE_BUILDINGS + HERO_BUILDINGS:
		_measure(b)
		if b.has("unit"): _walks(b.unit)
		DEF[b.id] = b
	for k in SUMMONS: _walks(SUMMONS[k])
	RUN = d.RUN
	_grid()
	loaded = true

# Everybody on foot walks at the same speed (Evan, 2027-01-01: "just spawn the tanks in front and make them all the same movement speed"), so only
# flyers have one of their own in the file
static func _walks(u: Dictionary) -> void:
	if u.kind != "flying": u.spd = CFG.walk

static func read() -> Dictionary:
	var f := FileAccess.open(PATH, FileAccess.READ)
	assert(f != null, "missing " + PATH)
	return JSON.parse_string(f.get_as_text())

# Building shapes (Evan, 2026-12-21: "I want the buildings to have more interesting shapes and fitting them on the board should be
# part of the challenge"): `shape` is the tiles a building covers, one text per row, back row first and front row last, # for a tile.
# w and h are the size of the box around it, cells its tiles as [x, y] from the back left corner.
static func _measure(b: Dictionary) -> void:
	b.w = str(b.shape[0]).length()
	b.h = b.shape.size()
	b.cells = []
	for y in b.h:
		for x in b.w:
			if b.shape[y][x] == "#": b.cells.append([x, y])

# The base. CFG.base says which tiles are open: the enemy's (Evan, 2026-12-30: "Yes, 36 tiles"). Yours starts smaller, in your commander's
# shape (base_of) or as RUN.LAND.base, and grows by land (land.gd). Tight Quarters is the centred square of grid_for.
static func _grid() -> void:
	_grids.clear()
	var g := rows_of(CFG.base) if CFG.has("base") else grid_for(int(CFG.gridStart))
	START_CELLS = g[0]
	UNLOCK_ORDER = g[1]

# [the tiles open at the start, the order the others open in] when an s x s square is open at first
static var _grids := {}
static func grid_for(s: int) -> Array:
	if _grids.has(s): return _grids[s]
	var W := int(CFG.gridW)
	var H := int(CFG.gridH)
	var a := (W - s) / 2
	var b := (H - s) / 2
	var first := []
	var order := []
	for y in range(b, b + s):
		for x in range(a, a + s): first.append(Vector2i(x, y))
	var c := a + s - 1
	var d := b + s - 1
	while a > 0 or b > 0 or c < W - 1 or d < H - 1:   # a square that can't stand in the middle has a side with one ring more
		a -= 1; b -= 1; c += 1; d += 1
		var ring := []
		for x in range(a + 1, c): ring.append(Vector2i(x, b))
		for y in range(b + 1, d): ring.append(Vector2i(c, y))
		for x in range(c - 1, a, -1): ring.append(Vector2i(x, d))
		for y in range(d - 1, b, -1): ring.append(Vector2i(a, y))
		ring.append_array([Vector2i(a, b), Vector2i(c, b), Vector2i(c, d), Vector2i(a, d)])
		for p in ring:
			if p.x >= 0 and p.y >= 0 and p.x < W and p.y < H: order.append(p)
	_grids[s] = [first, order]
	return _grids[s]

# The base of a commander (RUN.COMMANDERS), as grid_for gives one: `base` holds a text for each row, back row first. 0 is a tile
# of the base, 2 and up one that only Surveyor's Stakes adds, the lowest first, and . one that never opens. `per` more tiles would open
# each round (Sim.perRound); it is 0 for everybody.
static var _bases := {}
static func base_of(c: Dictionary) -> Array:
	if not _bases.has(c.id): _bases[c.id] = rows_of(c.base)
	return _bases[c.id]

static func rows_of(rows: Array) -> Array:
	var first := []
	var later := []
	for y in rows.size():
		for x in str(rows[y]).length():
			var t: String = rows[y][x]
			if t == "0": first.append(Vector2i(x, y))
			elif t != ".": later.append([t.hex_to_int() * 100 + later.size(), Vector2i(x, y)])
	later.sort()
	return [first, later.map(func(p): return p[1])]

static func commander(id) -> Variant:
	for c in RUN.COMMANDERS:
		if c.id == id: return c
	return null

# A short text that changes when a number that decides battles or runs does, but not when only words do. Echoes carry it, so one
# recorded under other numbers is never fought. Always read from the file, so a test's own numbers don't count.
static func fingerprint() -> String:
	var d := read()
	var words := ["name", "text", "short", "more", "card", "look", "motto", "towerText", "baseText", "NAMES", "ENDLESS", "BOONS"]   # an Endless run makes and meets no Echoes
	var bare := func(v, me: Callable):
		if v is Array: return v.map(func(x): return me.call(x, me))
		if not v is Dictionary: return v
		var out := {}
		for k in v:
			if k not in words and not (k in ["cost", "gain"] and v[k] is String): out[k] = me.call(v[k], me)
		return out
	return JSON.stringify(bare.call([d.CFG, d.TYPE_TABLE, d.ELEMENT_RING, d.SUMMONS, d.BUILDINGS, d.COMMANDER_BUILDINGS, d.UNIQUE_BUILDINGS, d.HERO_BUILDINGS, d.RUN], bare), "", true, true).sha256_text().substr(0, 10)
