# What a player keeps between runs: for each commander the highest difficulty tier they may choose with them (beating the last boss
# on it opens the next, for that commander alone; Evan, 2026-12-23: "Separate climbs") and the one they chose last, and who led last.
# It lives in the Steam cloud with the run save (SteamService slot "progress", user://save/ without Steam). The highest number wins
# between the cloud, this computer's copy and Run history, so playing offline or a lost file never takes one away.
# Files from before there were commanders (v 1) hold one `open` and `last` for everyone. They open nothing for a commander, and stay
# in the file as they were.
# Random (Run.RANDOM) draws evenly from the commanders who have the chosen tier open (can_lead), so it offers every tier somebody has; a win counts
# for whoever was drawn. It is remembered as the last choice like a commander.
# An Endless run has no tier and opens none. Its best is kept too, by the floor reached and then the battles won: one for each commander, and
# one for each team size in co-op on every player's own computer. It is noted as the run goes on, so a run given up counts.
extends RefCounted

const Run := preload("res://godot/run/run.gd")
const SLOT := "progress"

var leader := ""   # who led last; the first commander until someone has
var by := {}       # commander id -> {open (0: only the normal game), last, endless: whether that was the last choice instead}
var best := {}     # Endless: commander id, or a team's size as text -> {floor, won, seed: the run's}
var dice := {"last": 0, "endless": false}   # the Random card's last choice; it has no climb of its own
var old := {}      # the shared numbers of a v 1 file
var _svc: Node

func load_from(svc: Node, history: Dictionary) -> void:
	_svc = svc
	leader = Run.COMMANDERS()[0].id
	by = {}; old = {}; best = {}; dice = {"last": 0, "endless": false}
	for c in Run.COMMANDERS(): by[c.id] = {"open": 0, "last": 0, "endless": false}
	var from := [svc.load_file(SLOT), svc.load_local(SLOT)]
	var led := false
	var chose := {}
	for txt in from:   # the cloud's choices count before this computer's
		var j := JSON.new()   # a broken file is no error here
		if txt == "" or j.parse(txt) != OK or typeof(j.data) != TYPE_DICTIONARY: continue
		var d: Dictionary = j.data
		for k in ["open", "last"]:
			if d.has(k): old[k] = maxi(_num(old.get(k)), _num(d[k]))
		if not led and (by.has(d.get("leader")) or str(d.get("leader")) == Run.RANDOM):
			leader = d.leader; led = true
		var r = d.get("random")
		if not chose.has(Run.RANDOM) and typeof(r) == TYPE_DICTIONARY:
			dice = {"last": _num(r.get("last")), "endless": r.get("endless") == true}; chose[Run.RANDOM] = true
		_take(d.get("endless"))
		var each = d.get("commanders")
		if typeof(each) != TYPE_DICTIONARY: continue
		for id in by:
			var e = each.get(id)
			if typeof(e) != TYPE_DICTIONARY: continue
			by[id].open = maxi(by[id].open, _num(e.get("open")))
			if not chose.has(id):
				by[id].last = _num(e.get("last")); by[id].endless = e.get("endless") == true; chose[id] = true
	_take(history.get("totals", {}).get("endless"))
	var won = history.get("totals", {}).get("commanders")
	for id in by:
		var t = won.get(id) if typeof(won) == TYPE_DICTIONARY else null
		if typeof(t) == TYPE_DICTIONARY and _num(t.get("won")) > 0: by[id].open = maxi(by[id].open, 1 + _num(t.get("top_tier")))
		by[id].open = clampi(by[id].open, 0, Run.TIERS().size())
		by[id].last = clampi(by[id].last, 0, by[id].open)

	dice.last = clampi(dice.last, 0, open_for(Run.RANDOM))

static func _num(v) -> int:
	return int(v) if typeof(v) in [TYPE_FLOAT, TYPE_INT] else 0

# who can lead a run on this tier: all of them on Normal and in an Endless run (0)
func can_lead(tier: int) -> Array:
	return by.keys().filter(func(id): return by[id].open >= tier)

func _of(id) -> Dictionary: return dice if str(id) == Run.RANDOM else by.get(id, {})

func open_for(id) -> int:
	if str(id) == Run.RANDOM: return by.values().map(func(x): return x.open).max()
	return by[id].open if by.has(id) else 0

func last_for(id) -> int:
	return _of(id).get("last", 0)

func endless_for(id) -> bool:
	return _of(id).get("endless", false)

# an Endless run leaves the tier chosen before it as it was
func choose(id: String, tier: int, without_end := false) -> void:
	leader = id
	_of(id).endless = without_end
	if not without_end: _of(id).last = clampi(tier, 0, open_for(id))
	save()

# ---------- Endless ----------
# the better of what is known and these bests, each read with care: the file may be anyone's
func _take(from) -> void:
	if typeof(from) != TYPE_DICTIONARY: return
	for k in from:
		var x = from[k]
		if typeof(x) != TYPE_DICTIONARY or not (by.has(k) or str(k) in ["2", "3", "4"]): continue
		var b := {"floor": _num(x.get("floor")), "won": _num(x.get("won")), "seed": _num(x.get("seed"))}
		if beats(b, best.get(str(k))): best[str(k)] = b

static func beats(a: Dictionary, b) -> bool:
	return a.floor > 0 and (b == null or a.floor > b.floor or a.floor == b.floor and a.won > b.won)

# whose best an Endless run is up for: its commander's, or in co-op the team size's
static func _whose(run: Dictionary) -> String:
	return str(int(run.coop.n)) if run.get("coop") != null else str(run.get("commander"))

static func _done(run: Dictionary) -> Dictionary:
	return {"floor": Run.floorsReached(run), "won": int(run.battles.won), "seed": int(run.seed)}

# how far an Endless run is now
func reached(run: Dictionary) -> void:
	if not Run.endless(run): return
	var who := _whose(run)
	if not by.has(who) and run.get("coop") == null or not beats(_done(run), best.get(who)): return
	best[who] = _done(run)
	save()

# the best floor of a commander, or of a team of this size; 0 when there is none
func best_floor(who) -> int:
	return best[str(who)].floor if best.has(str(who)) else 0
func best_of(run: Dictionary) -> int: return best_floor(_whose(run))
# is this run the best one?
func is_best(run: Dictionary) -> bool: return best.get(_whose(run)) == _done(run)

# a run ended: the tier it opened for its commander, or 0 (always for a run from before there were any)
func beat(run: Dictionary) -> int:
	var id = run.get("commander")
	if Run.endless(run) or run.get("result") != "won" or not by.has(id) or Run.tierOf(run) < by[id].open or by[id].open >= Run.TIERS().size(): return 0
	by[id].open = mini(Run.tierOf(run) + 1, Run.TIERS().size())
	by[id].last = by[id].open
	save()
	return by[id].open

func save() -> void:
	if not _svc: return
	var d := {"format": "tugofwar.progress", "v": 2, "leader": leader, "commanders": by, "random": dice, "endless": best}
	d.merge(old)
	_svc.save_file(SLOT, JSON.stringify(d))
