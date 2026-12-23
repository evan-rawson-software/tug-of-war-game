# The bargains met at events (RUN.EVENTS) and the relic offers that lean toward what you own (run.gd drawRelics).
extends "res://godot/tests/test.gd"

const Icons := preload("res://godot/ui/core/icons.gd")

func fresh(seed_value: int, ids := ["u_shadow", "e_shadow", "o_shadow", "u_storm", "h_storm"]) -> Dictionary:
	var r := Run.newRun(seed_value)
	r.pool = []
	r.bag.open = 48
	for id in ids: Run.addToPool(r, id)
	Run.leave(r)
	return r

# at the first stop of a floor, with this event before you
func at_event(r: Dictionary, id: String, f := 7) -> void:
	r.at = r.map.floors[f][0].id
	r.phase = "event"
	r.event = {"kind": "bargain", "id": id, "title": Run.EVENT(id).name}

func run() -> bool:
	return _offers() and _switches() and _once() and _gauntlet() and _texts()

func _offers() -> bool:
	var C := Run.CFG()
	var useful := 0
	var top := 0
	for s in 120:
		var r := fresh(s)
		ok(Run.relicWeight(r, Run.RELIC("r_shadow")) == 3 and Run.relicWeight(r, Run.RELIC("r_undead")) == 2 and Run.relicWeight(r, Run.RELIC("r_fire")) == 0, "a relic weighs as many buildings as you own of its tag")
		ok(Run.relicWeight(r, Run.RELIC("r_lattice")) == int(r.pool.any(func(e): return GD.DEF[e.id].kind == "aura")), "the Compass needs an aura")
		var got: Array = Run.drawRelics(r, 3, 2)
		ok(got.size() == 3 and got[0].id != got[1].id and got[1].id != got[2].id and got[0].id != got[2].id, "three different relics")
		var fit: int = got.filter(func(x): return Run.relicWeight(r, x) > 0).size()
		ok(fit >= 2, "two of them lean")
		useful += fit
		top += int(got.any(func(x): return x.id == "r_shadow"))
	ok(top > 25 and top < 100, "the relic of your biggest tag comes often, not always: %d of 120" % top)
	ok(useful < 360, "the open place can still miss")
	var r := fresh(1)
	r.relics = Run.RELICS().map(func(x): return x.id).slice(0, 18)
	ok(Run.drawRelics(r, 3, 2).size() == 1, "one relic left, one on offer")
	r.relics.append(Run.RELICS()[18].id)
	ok(Run.drawRelics(r, 3, 2).is_empty(), "none left")
	ok(int(C.relicLean.win) == 2, "how many places lean")
	return true

# each event can be taken out alone, and with all of them out an event is one of the two old kinds
func _switches() -> bool:
	var w: Dictionary = Run.CFG().eventWeights
	var was := w.duplicate()
	for off in ["gauntlet"]:
		w.merge(was, true)
		w[off] = 0
		var met := {}
		for s in 60:
			var r := fresh(s)
			r.at = r.map.floors[7][0].id
			var ev := Run.makeEvent(r)
			met[ev.get("id", ev.kind)] = true
		ok(not met.has(off) and met.size() == 2, "without %s: %s" % [off, met.keys()])
	for k in w: w[k] = 0 if k != "old" else 2
	for s in 50: ok(Run.makeEvent(fresh(s)).kind in ["upgrade", "retag"], "the old events alone")
	w.merge(was, true)
	return true

func _once() -> bool:
	var r := fresh(3)
	r.at = r.map.floors[7][0].id
	var seen := []
	for k in 60:
		var ev := Run.makeEvent(r)
		if ev.kind == "bargain":
			ok(not seen.has(ev.id), "each bargain once a run")
			seen.append(ev.id)
	ok(seen.size() == GD.RUN.EVENTS.size(), "every bargain comes up")
	var t := fresh(4)
	t.team = true
	t.at = t.map.floors[7][0].id
	for k in 60: ok(Run.makeEvent(t).kind != "bargain", "not in a team")
	return true

func _gauntlet() -> bool:
	for s in 20:
		for f in [2, 7, 12]:
			var r := fresh(s)
			at_event(r, "gauntlet", f)
			var to: Array = Run.gauntletStops(r).map(func(n): return n.id)
			ok(to.size() > 0 and Run.eventChoose(r, {"key": "yes"}), "thrown on floor %d" % (f + 1))
			ok(to.all(func(id): return Run.node(r, id).type == "elite" and Run.node(r, id).enemy.tier == "elite" and int(Run.node(r, id).floor) == f + 1), "every next battle is an elite")
			Run.travel(r, to[0])
			ok(Run.finishBattle(r, true) and r.offer.relics.size() == 3 and r.offer.relicPicks == 2, "a win offers two picks")
			ok(Run.pick(r, "relic", 0) and r.offer.relics.size() == 2 and not Run.pick(r, "building", 0), "the first")
			ok(Run.pick(r, "relic", 1) and r.offer.relics == null and r.relics.size() == 2, "the second")
			ok(Run.skip(r) and r.phase == "map", "then the building")
		var t := fresh(s)   # with Spoils of War the new elite carries a relic too, and it is one of the three
		Run.setTier(t, 1)
		at_event(t, "gauntlet")
		Run.eventChoose(t, {"key": "yes"})
		Run.travel(t, Run.gauntletStops(t)[0].id)
		var worn = Run.node(t, t.at).enemy.get("relic")
		ok(worn != null and Run.finishBattle(t, true) and t.offer.relics.size() == 3 and worn in t.offer.relics, "the challenged elite carries a relic")
		var b := fresh(s)
		b.at = b.map.floors[4][0].id
		ok(Run.gauntletStops(b).is_empty() and not Run.eventOpen(b, "gauntlet"), "not right before the mid-run boss")
	return true

# the numbers a bargain's words say are the rules'
func _texts() -> bool:
	ok(("take %d relics" % int(Run.CFG().gauntletRelics)) in Run.EVENT("gauntlet").gain, "how many relics")
	for e in GD.RUN.EVENTS: ok(Run.CFG().eventWeights.has(e.id) and Icons.RULE_ICON.has(e.id), "a weight and an icon for " + e.name)
	return true
