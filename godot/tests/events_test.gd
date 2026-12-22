# The bargains met at events (RUN.EVENTS) and the relic offers that lean toward what you own (run.gd drawRelics).
extends "res://godot/tests/test.gd"

const TagCounts := preload("res://godot/ui/core/tag_counts.gd")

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
	return _offers() and _switches() and _once() and _vow() and _lender() and _recruiter() and _toll() and _gauntlet() and _texts()

func _offers() -> bool:
	var C := Run.CFG()
	var useful := 0
	var top := 0
	for s in 400:
		var r := fresh(s)
		ok(Run.relicWeight(r, Run.RELIC("r_shadow")) == 3 and Run.relicWeight(r, Run.RELIC("r_undead")) == 2 and Run.relicWeight(r, Run.RELIC("r_fire")) == 0, "a relic weighs as many buildings as you own of its tag")
		ok(Run.relicWeight(r, Run.RELIC("r_lattice")) == int(r.pool.any(func(e): return GD.DEF[e.id].kind == "aura")), "the Compass needs an aura")
		var got: Array = Run.drawRelics(r, 3, 2)
		ok(got.size() == 3 and got[0].id != got[1].id and got[1].id != got[2].id and got[0].id != got[2].id, "three different relics")
		var fit: int = got.filter(func(x): return Run.relicWeight(r, x) > 0).size()
		ok(fit >= 2, "two of them lean")
		useful += fit
		top += int(got.any(func(x): return x.id == "r_shadow"))
	ok(top > 100 and top < 320, "the relic of your biggest tag comes often, not always: %d of 400" % top)
	ok(useful < 1200, "the open place can still miss")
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
	for off in ["vow", "lender", "recruiter", "toll", "gauntlet"]:
		w.merge(was, true)
		w[off] = 0
		var met := {}
		for s in 200:
			var r := fresh(s)
			r.at = r.map.floors[7][0].id
			var ev := Run.makeEvent(r)
			met[ev.get("id", ev.kind)] = true
		ok(not met.has(off) and met.size() == 6, "without %s: %s" % [off, met.keys()])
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
	ok(seen.size() == 5, "all five come up")
	var t := fresh(4)
	t.team = true
	t.at = t.map.floors[7][0].id
	for k in 60: ok(not (Run.makeEvent(t).get("id") in ["toll", "gauntlet"]), "not in a team")
	return true

func _vow() -> bool:
	var r := fresh(5)
	at_event(r, "vow")
	ok(not Run.eventChoose(r, {"key": "no"}) and r.phase == "event", "only yes strikes it")
	ok(Run.eventChoose(r, {"key": "yes"}) and r.phase == "map" and r.pacts == ["vow"] and Run.relicRules(r).get("vow") == 1, "the vow is sworn")
	var ids: Array = Run.battleDefs(r.pool).map(func(d): return d.id)
	var st := Sim.newBattle(ids, Sim.rollEnemy(3), {"player": {"rules": Run.relicRules(r)}})
	var side: Sim.SideState = st.sides[0]
	side.gold = 99999
	Sim.setUnlocked(side, 99)
	for id in ids:
		var done := false
		for y in 7:
			for x in 7:
				if not done and Sim.canPlace(side, GD.DEF[id], x, y): done = Sim.place(st, 0, id, x, y) != null
	ok(side.placed.size() == 5, "all stand")
	# three Shadow count as four; Undead comes before Storm at two each, and counts as three
	ok(side.counts.Shadow == 4 and side.levels.Shadow == 4 and side.counts.Undead == 3 and side.levels.Undead == 2, "the two biggest count one more")
	ok(side.counts.Storm == 2 and side.levels.Storm == 0 and side.levels.Elves == 0, "the others stop")
	# the cards and the inventory count the same way, and say nothing of a tag that gives no bonus
	var shown: Dictionary = TagCounts.count(r)
	ok(shown.eShadow == 4 and shown.fUndead == 3 and shown.eStorm == 2, "the inventory counts as the battle does")
	ok(TagCounts.relic_brings(r, "r_shadow") == {"Shadow": [4, 5]} and TagCounts.relic_brings(r, "r_fire") == {}, "a relic's count under the vow")
	ok(TagCounts.brings(r, GD.DEF.d_shadow) == {"Shadow": [4, 5]}, "a building's count under the vow")
	ok(is_same(r, Run.dropLostRelics(r)) and r.pacts == ["vow"], "a save keeps it")
	return true

func _lender() -> bool:
	var r := fresh(6)
	at_event(r, "lender")
	Run.eventChoose(r, {"key": "yes"})
	var ids: Array = Run.battleDefs(r.pool).map(func(d): return d.id)
	var st := Sim.newBattle(ids, Sim.rollEnemy(3), {"player": {"rules": Run.relicRules(r)}})
	var side: Sim.SideState = st.sides[0]
	ok(Sim.mineCost(side) == null and not Sim.upgradeMine(st, 0) and Sim.mineCost(st.sides[1]) != null, "your mine is shut, not theirs")
	for x in [[90.0, 22.0], [200.0, 50.0], [900.0, 50.0], [0.0, 0.0]]:
		side.gold = x[0]
		ok(Sim.interest(side) == x[1] and Sim.incomePreview(side, 1) == Sim.baseIncome(1) + x[1] and Sim.interest(st.sides[1]) == 0, "%s gold earns %s" % x)
		var before: float = side.gold
		st.round = 1
		Sim.endRound(st)
		ok(side.gold == before + Sim.baseIncome(1) + x[1], "paid at the end of the round")
	return true

func _recruiter() -> bool:
	for s in 60:
		var r := fresh(s)
		r.pacts = ["recruiter"]
		for kind in ["win", "elite"]:
			var o := Run.makeOffer(r, kind)
			ok(o.buildings.size() == 2 and not o.buildings.any(func(id): return GD.DEF[id].rarity == "Bronze"), "two, none Bronze")
			r.offer = o
			r.phase = "reward"
			r.crowns = 99.0
			ok(Run.reroll(r, "buildings") and o.buildings.size() == 2 and not o.buildings.any(func(id): return GD.DEF[id].rarity == "Bronze"), "a reroll too")
		ok(Run.makeOffer(r, "loss").buildings.size() == 3 and Run.makeOffer(r, "midboss").buildings.size() == 3, "a loss and the mid-run boss as before")
	return true

func _toll() -> bool:
	var r := fresh(7)
	at_event(r, "toll")
	r.event.relics = ["r_lone", "r_fire", "r_shadow"]
	ok(not Run.eventChoose(r, {"key": "yes"}) and not Run.eventChoose(r, {"key": "r_storm"}) and r.lives == 3, "only a relic on offer")
	ok(Run.eventChoose(r, {"key": "r_shadow"}) and r.lives == 2 and r.relics == ["r_shadow"] and r.phase == "map", "a life for a relic")
	r.lives = 1
	ok(not Run.eventOpen(r, "toll"), "never your last life")
	at_event(r, "toll")
	r.event.relics = ["r_lone"]
	ok(not Run.eventChoose(r, {"key": "r_lone"}) and r.lives == 1, "nor at the stall")
	return true

func _gauntlet() -> bool:
	for s in 60:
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
		var b := fresh(s)
		b.at = b.map.floors[4][0].id
		ok(Run.gauntletStops(b).is_empty() and not Run.eventOpen(b, "gauntlet"), "not right before the mid-run boss")
	return true

# the numbers a bargain's words say are the rules'
func _texts() -> bool:
	var g: Dictionary = Run.EVENT("lender")
	ok(("%d%%" % roundi(100 * GD.CFG.lenderPct)) in g.gain and ("up to %d" % int(GD.CFG.lenderCap)) in g.gain, "the key's numbers")
	ok(("take %d relics" % int(Run.CFG().gauntletRelics)) in Run.EVENT("gauntlet").gain and int(Run.CFG().recruiterFewer) == 1 and int(Run.CFG().tollLives) == 1 and int(GD.CFG.vowTags) == 2 and int(GD.CFG.vowMore) == 1, "the other numbers")
	for e in GD.RUN.EVENTS: ok(Run.describeRelic(e.id).begins_with(e.name + ": ") and Run.CFG().eventWeights.has(e.id), "a description and a weight for " + e.name)
	return true
