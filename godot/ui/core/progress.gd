# What a player keeps between runs: for each commander the highest difficulty tier they may choose with them (beating the last boss
# on it opens the next, for that commander alone; Evan, 2026-12-23: "Separate climbs") and the one they chose last, and who led last.
# It lives in the Steam cloud with the run save (SteamService slot "progress", user://save/ without Steam). The highest number wins
# between the cloud, this computer's copy and Run history, so playing offline or a lost file never takes one away.
# Files from before there were commanders (v 1) hold one `open` and `last` for everyone. They open nothing for a commander, and stay
# in the file as they were.
extends RefCounted

const Run := preload("res://godot/run/run.gd")
const SLOT := "progress"

var leader := ""   # who led last; the first commander until someone has
var by := {}       # commander id -> {open (0: only the normal game), last}
var old := {}      # the shared numbers of a v 1 file
var _svc: Node

func load_from(svc: Node, history: Dictionary) -> void:
	_svc = svc
	leader = Run.COMMANDERS()[0].id
	by = {}; old = {}
	for c in Run.COMMANDERS(): by[c.id] = {"open": 0, "last": 0}
	var from := [svc.load_file(SLOT), svc.load_local(SLOT)]
	var led := false
	var chose := {}
	for txt in from:   # the cloud's choices count before this computer's
		var j := JSON.new()   # a broken file is no error here
		if txt == "" or j.parse(txt) != OK or typeof(j.data) != TYPE_DICTIONARY: continue
		var d: Dictionary = j.data
		for k in ["open", "last"]:
			if d.has(k): old[k] = maxi(_num(old.get(k)), _num(d[k]))
		if not led and by.has(d.get("leader")):
			leader = d.leader; led = true
		var each = d.get("commanders")
		if typeof(each) != TYPE_DICTIONARY: continue
		for id in by:
			var e = each.get(id)
			if typeof(e) != TYPE_DICTIONARY: continue
			by[id].open = maxi(by[id].open, _num(e.get("open")))
			if not chose.has(id):
				by[id].last = _num(e.get("last")); chose[id] = true
	var won = history.get("totals", {}).get("commanders")
	for id in by:
		var t = won.get(id) if typeof(won) == TYPE_DICTIONARY else null
		if typeof(t) == TYPE_DICTIONARY and _num(t.get("won")) > 0: by[id].open = maxi(by[id].open, 1 + _num(t.get("top_tier")))
		by[id].open = clampi(by[id].open, 0, Run.TIERS().size())
		by[id].last = clampi(by[id].last, 0, by[id].open)

static func _num(v) -> int:
	return int(v) if typeof(v) in [TYPE_FLOAT, TYPE_INT] else 0

func open_for(id) -> int:
	return by[id].open if by.has(id) else 0

func last_for(id) -> int:
	return by[id].last if by.has(id) else 0

func choose(id: String, tier: int) -> void:
	leader = id
	by[id].last = clampi(tier, 0, by[id].open)
	save()

# a run ended: the tier it opened for its commander, or 0 (always for a run from before there were any)
func beat(run: Dictionary) -> int:
	var id = run.get("commander")
	if run.get("result") != "won" or not by.has(id) or Run.tierOf(run) < by[id].open or by[id].open >= Run.TIERS().size(): return 0
	by[id].open = mini(Run.tierOf(run) + 1, Run.TIERS().size())
	by[id].last = by[id].open
	save()
	return by[id].open

func save() -> void:
	if not _svc: return
	var d := {"format": "tugofwar.progress", "v": 2, "leader": leader, "commanders": by}
	d.merge(old)
	_svc.save_file(SLOT, JSON.stringify(d))
