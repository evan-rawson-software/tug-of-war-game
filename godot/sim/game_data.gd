# The game's data, loaded from data/game_data.json. That file is generated from src/data.js by
# tools/export-godot-data.js, so the Godot port uses exactly the browser demo's numbers. Don't edit the JSON by hand.
extends RefCounted

const PATH := "res://godot/data/game_data.json"

static var loaded := false
static var TYPE_TABLE: Dictionary
static var CFG: Dictionary
static var COOP_CFG: Dictionary
static var FACTIONS: Array
static var ELEMENTS: Array
static var BONUS_INFO: Dictionary
static var SUMMONS: Dictionary
static var BUILDINGS: Array
static var START_CELLS: Array      # of Vector2i
static var UNLOCK_ORDER: Array     # of Vector2i
static var CARD_TEXT: Dictionary   # building id -> {a: ability name, d: what it does}, from src/cards.js SHORT
static var DEF: Dictionary         # building id -> definition
static var RUN: Dictionary         # the run layer's data from src/run.js: RUN_CFG, NAMES, RELICS, BOSS_RULES, MAP_STRAIGHT

static func ensure() -> void:
	if loaded:
		return
	var f := FileAccess.open(PATH, FileAccess.READ)
	assert(f != null, "missing " + PATH)
	var d: Dictionary = JSON.parse_string(f.get_as_text())
	TYPE_TABLE = d.TYPE_TABLE
	CFG = d.CFG
	COOP_CFG = d.COOP_CFG
	FACTIONS = d.FACTIONS
	ELEMENTS = d.ELEMENTS
	BONUS_INFO = d.BONUS_INFO
	SUMMONS = d.SUMMONS
	BUILDINGS = d.BUILDINGS
	START_CELLS = []
	for c in d.START_CELLS:
		START_CELLS.append(Vector2i(int(c[0]), int(c[1])))
	UNLOCK_ORDER = []
	for c in d.UNLOCK_ORDER:
		UNLOCK_ORDER.append(Vector2i(int(c[0]), int(c[1])))
	DEF = {}
	for b in BUILDINGS:
		# footprints are used as grid sizes, so keep them as whole numbers
		b.w = int(b.w)
		b.h = int(b.h)
		DEF[b.id] = b
	RUN = d.RUN
	CARD_TEXT = d.CARD_TEXT
	loaded = true

# a rules version string like the demo's, for Echo boards (filled in by the Steam layer)
static func rules_hash() -> String:
	ensure()
	return str(hash(JSON.stringify(CFG)))
