# The Steam achievements (docs/achievements.md): godot/data/achievements.json lists them, this says when each one is earned. They go by Run history's
# records (chronicle.gd): a battle's and a run's, alone or in co-op, where every player's copy looks at their own. So what was played before there
# were any counts too, as far as the records tell, and nothing here changes a run.
# What is earned stays in a file of its own (SteamService slot "achievements": Steam Cloud, and user://save/), not in Run history, which the player can
# clear. Steam is told at once, and again each time the game starts or earns one, of every one it doesn't have yet: so none is lost to playing offline.
# A computer can have several Steam accounts, and its files are everybody's: the file says whose it is, and what one player did there earns another nothing.
extends RefCounted

const GD := preload("res://godot/sim/game_data.gd")
const Sim := preload("res://godot/sim/sim.gd")
const Run := preload("res://godot/run/run.gd")
const Chronicle := preload("res://godot/ui/core/chronicle.gd")
const FILE := "res://godot/data/achievements.json"
const SLOT := "achievements"
const BOSSES := ["midboss", "boss"]
const TALL := 3           # THREE_BUILDINGS
const WIDE := 8           # WIDE_BASE
const MOTLEY := 8         # MANY_FACTIONS
# the ones that take more than one run: what `met` counts for them, and how many it takes
const SETS := {"COMMANDERS_3": "commanders", "COMMANDERS_ALL": "commanders", "FACTIONS_5": "factions"}

static var _list: Array = []

var got := {}             # id -> when (unix time)
var met := {"commanders": [], "factions": []}   # whom runs were won with
var whose := "0"          # the Steam ID these belong to; "0": nobody has signed in yet
var ours := true          # Run history is this player's too
var _svc: Node

static func LIST() -> Array:
	if _list.is_empty(): _list = JSON.parse_string(FileAccess.get_file_as_string(FILE))
	return _list

static func info(id: String):
	for a in LIST(): if a.id == id: return a
	return null

static func need(id: String) -> int:
	return {"COMMANDERS_3": 3, "COMMANDERS_ALL": Run.COMMANDERS().size(), "FACTIONS_5": 5}.get(id, 1)

# how far along one is that takes several runs, as [3, 10]; else null
func progress(id: String):
	return [mini(met[SETS[id]].size(), need(id)), need(id)] if SETS.has(id) else null

# ---------- what earns them ----------
# a battle that was won, as Run history has it (docs/chronicle.md, BattleRecord)
static func of_battle(b: Dictionary, coop := false) -> Array:
	if not b.get("won", false): return []
	var big: bool = b.type == "elite" or b.type in BOSSES
	var bonus := int(b.get("bonus", 0))
	var seen := int(b.rounds) > 0   # a battle that was really fought on this computer
	var did := {"FIRST_STEP": true, "COOP_BATTLE": coop,
		"BEAT_ELITE": b.type == "elite", "BEAT_MIDBOSS": b.type == "midboss",
		"BONUS_4": bonus >= 4, "BONUS_6": bonus >= 6,
		"WIN_CHALLENGE": b.get("dare", "") != "",
		"UNIQUE": b.get("unique", false),
		"HERO_5": b.per_building.keys().any(func(id): return Sim.isHero(GD.DEF.get(id, {})) and int(b.per_building[id].get("best_level", 0)) >= 5),
		"MINE_5": int(b.get("mine", 0)) >= 5,
		"THREE_BUILDINGS": big and int(b.get("used", 0)) in range(1, TALL + 1),
		"WIDE_BASE": int(b.get("base", 0)) >= WIDE,
		"ONLY_FLYERS": b.get("air", false),
		"FULL_HEALTH": b.type in BOSSES and b.get("full", false),
		"COMEBACK": seen and int(b.tower_life_left) <= Chronicle.COMEBACK,
		"BEFORE_OVERTIME": big and seen and not b.overtime,
		"GIANT_ALLY": b.get("giant", false),
		"NO_TOWER_UPGRADE": b.type == "boss" and seen and int(b.tower_upgrades) == 0}
	return did.keys().filter(func(id): return did[id])

# a run's record, and each battle of it. One that was won and then went on in Endless counted as won before it did
func of_run(r: Dictionary) -> Array:
	var coop := int(r.get("players", 1)) > 1
	var out := []
	for b in r.get("battles", []): out.append_array(of_battle(b, coop))
	if r.pool.any(func(p): return _perfect(int(p.get("rank", 0)))): out.append("PERFECT_ROLL")
	if r.get("endless", false):
		for n in [2, 4]: if int(r.floor_reached) > (n - 1) * Run.CFG().floorPlan.size(): out.append("LOOP_%d" % n)
	elif r.result == "won":
		out.append("WIN_RUN")
		if coop: out.append("COOP_RUN")
		if int(r.lives_left) >= int(Run.CFG().lives): out.append("FLAWLESS")
		if int(r.get("tier", 0)) >= 1: out.append("TIER_1")
		if int(r.get("tier", 0)) >= 5: out.append("TIER_5")
		if _factions(r.pool) >= MOTLEY: out.append("MANY_FACTIONS")
		_meet("commanders", str(r.get("commander", "")))
		_meet("factions", str(r.build.faction))
	return out

static func _perfect(rank: int) -> bool: return rank >= Run.CFG().rollRanks.size() - 1

static func _factions(pool: Array) -> int:
	var seen := {}
	for p in pool: seen[p.get("faction", "")] = true
	seen.erase("")
	return seen.size()

func _meet(what: String, who: String) -> void:
	if who != "" and not met[what].has(who): met[what].append(who)

func _sets() -> Array:
	return SETS.keys().filter(func(id): return met[SETS[id]].size() >= need(id))

# the lifetime totals of Run history, for what was played before its last 100 runs or before there were achievements
func of_totals(t: Dictionary) -> Array:
	for id in t.get("commanders", {}): if int(t.commanders[id].get("won", 0)) > 0: _meet("commanders", id)
	for f in t.get("wins_by_faction", {}): _meet("factions", f)
	var far: int = t.get("endless", {}).values().reduce(func(m, x): return maxi(m, int(x.get("floor", 0))), 0)
	var per: int = Run.CFG().floorPlan.size()
	var did := {"FIRST_STEP": t.battles_won, "BEAT_ELITE": t.elites_won, "WIN_RUN": t.runs_won, "FLAWLESS": t.flawless_wins, "COMEBACK": t.comeback_wins,
		"TIER_1": t.top_tier_won, "TIER_5": int(t.top_tier_won) >= 5, "LOOP_2": far > per, "LOOP_4": far > 3 * per}
	return did.keys().filter(func(id): return did[id])

# ---------- earning ----------
# notes these, tells Steam, and returns the new ones, in the list's order
func earn(ids: Array) -> Array:
	ids = ids + _sets()
	var new := LIST().map(func(a): return a.id).filter(func(id): return ids.has(id) and not got.has(id))
	for id in new: got[id] = int(Time.get_unix_time_from_system())
	return new

# a run alone: the one in progress as Run history has it, or the one that has just ended, and the deck as it is now
func look(store: Dictionary, run := {}) -> Array:
	var was := met.duplicate(true)
	var ids := ["PERFECT_ROLL"] if run.get("pool", []).any(func(p): return _perfect(Run.rollRank(p.get("roll")))) else []
	if store.active != null: ids.append_array(of_run(store.active))
	elif not store.runs.is_empty(): ids.append_array(of_run(store.runs[0]))
	return _keep(earn(ids), was)

# a co-op run, which Run history doesn't keep: this player's view of it, and the battle just fought (chronicle.gd battle_summary), or null
func look_coop(run: Dictionary, b = null) -> Array:
	var was := met.duplicate(true)
	var r := Chronicle.new_record(run, 0, false)
	Chronicle.snapshot(r, run)
	r.players = int(run.coop.n)
	if run.get("result") != null: r.result = run.result
	if b != null: r.battles.append(b)
	return _keep(earn(of_run(r)), was)

func _keep(new: Array, was: Dictionary) -> Array:
	if new.size() or was != met: save()
	return new

# ---------- the file, and Steam ----------
# at the start: what the files and Steam have, and what Run history shows that isn't there yet. Returns those new ones
func load_from(svc: Node, history: Dictionary) -> Array:
	_svc = svc
	var me := str(svc.get_player_id())
	got = {}; met = {"commanders": [], "factions": []}; whose = me; ours = true
	_take(svc.load_file(SLOT), me)
	ours = _take(svc.load_local(SLOT), me)
	for a in LIST():
		if svc.has_achievement(a.id) and not got.has(a.id): got[a.id] = int(Time.get_unix_time_from_system())
	if not ours:
		save()
		return []
	var ids := of_totals(Chronicle.blank_totals().merged(history.get("totals", {}), true))
	for r in history.get("runs", []) + ([history.active] if history.get("active") != null else []): ids.append_array(of_run(r))
	var new := earn(ids)
	save()
	return new

# one file's, read with care: it may be anyone's. False when it is another player's, which counts for nothing here
func _take(text: String, me: String) -> bool:
	var j := JSON.new()   # a broken file is no error here
	if text == "" or j.parse(text) != OK or typeof(j.data) != TYPE_DICTIONARY: return true
	var d: Dictionary = j.data
	var owner := str(d.get("player", "0"))
	if owner != "0" and me != "0" and owner != me: return false
	if whose == "0": whose = owner   # offline: still the one who signed in here last
	if typeof(d.get("got")) == TYPE_DICTIONARY:
		for id in d.got: if info(id) != null and typeof(d.got[id]) == TYPE_FLOAT: got[id] = mini(int(d.got[id]), got.get(id, int(d.got[id])))
	if typeof(d.get("met")) == TYPE_DICTIONARY:
		for what in met:
			if typeof(d.met.get(what)) != TYPE_ARRAY: continue
			for who in d.met[what]:
				if who is String and ((GD.commander(who) != null) if what == "commanders" else GD.FACTIONS.has(who)): _meet(what, who)
	return true

func save() -> void:
	if _svc == null: return
	_svc.save_file(SLOT, JSON.stringify({"format": "tugofwar.achievements", "v": 1, "player": whose, "got": got, "met": met}))
	_svc.give_achievements(got.keys())
