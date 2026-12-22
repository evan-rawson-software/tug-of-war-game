# What a player keeps between runs: the highest difficulty tier they may choose (Evan: beating the last boss on it opens the
# next) and the one they chose last. It lives in the Steam cloud with the run save (SteamService slot "progress", user://save/
# without Steam). The highest number wins between the cloud, this computer's copy and Run history, so playing offline, a lost
# file or a win from before there were tiers never takes one away.
extends RefCounted

const Run := preload("res://godot/run/run.gd")
const SLOT := "progress"

var open := 0      # 0: only the normal game
var last := 0
var _svc: Node

func load_from(svc: Node, history: Dictionary) -> void:
	_svc = svc
	open = 0; last = 0
	var from := [svc.load_file(SLOT), svc.load_local(SLOT)]
	for i in 2:
		var j := JSON.new()   # a broken file is no error here
		if from[i] == "" or j.parse(from[i]) != OK or typeof(j.data) != TYPE_DICTIONARY: continue
		var d: Dictionary = j.data
		open = maxi(open, _num(d.get("open")))
		if i == 0 or last == 0: last = _num(d.get("last"))
	var t: Dictionary = history.get("totals", {})
	if _num(t.get("runs_won")) > 0: open = maxi(open, 1 + _num(t.get("top_tier_won")))
	open = clampi(open, 0, Run.TIERS().size())
	last = clampi(last, 0, open)

static func _num(v) -> int:
	return int(v) if typeof(v) in [TYPE_FLOAT, TYPE_INT] else 0

func choose(tier: int) -> void:
	last = clampi(tier, 0, open)
	save()

# a run ended: the tier it opened, or 0
func beat(run: Dictionary) -> int:
	if run.get("result") != "won" or Run.tierOf(run) < open or open >= Run.TIERS().size(): return 0
	open = Run.tierOf(run) + 1
	last = open
	save()
	return open

func save() -> void:
	if _svc: _svc.save_file(SLOT, JSON.stringify({"format": "tugofwar.progress", "v": 1, "open": open, "last": last}))
