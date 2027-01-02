# The dares met at events (RUN.EVENTS: a harder next battle for a bigger prize) and the relic offers that lean toward what you
# own (run.gd drawRelics). And the Hollow Star, which turns one of your buildings to Aether for some of its health, and the Alchemist's Vat,
# which gives two of them a random trait for some of theirs.
extends "res://godot/tests/test.gd"

const Icons := preload("res://godot/ui/core/icons.gd")
const RunBot := preload("res://godot/bots/run_bot.gd")
const Value := preload("res://godot/bots/value_bot.gd")
const Coop := preload("res://godot/run/coop.gd")
const FROM := [1, 7, 9]   # the event floors that lead to battles, on the branching map (its switch is on here: the same kind of stop on every floor)

func fresh(seed_value: int, ids := ["u_shadow", "e_shadow", "o_shadow", "u_storm", "h_storm"]) -> Dictionary:
	var r := Run.newRun(seed_value)
	r.pool = []
	r.slots = 40
	for id in ids: Run.addToPool(r, id)
	Run.leave(r)
	return r

# the dares a player alone can meet
func alone() -> Array: return GD.RUN.EVENTS.filter(func(e): return not e.get("team", false))

# at the first stop of a floor, with this event before you
func at_event(r: Dictionary, id: String, f := 7) -> void:
	r.at = r.map.floors[f][0].id
	r.phase = "event"
	r.event = {"kind": "bargain", "id": id, "title": Run.EVENT(id).name}

# takes the dare, goes to its battle and returns the setup
func dare(r: Dictionary, id: String, f := 7, keys = null) -> Dictionary:
	at_event(r, id, f)
	var c := {"key": "yes"}
	if id == "oath": c.keys = keys if keys != null else r.pool.slice(0, 3).map(func(e): return e.key)
	ok(Run.eventChoose(r, c) and r.phase == "map" and r.dare.id == id, "%s is taken" % id)
	Run.travel(r, r.dare.stops[0])
	return Run.battleSetup(r, r.pool.map(func(e): return e.key))

func run() -> bool:
	Run.CFG().branching = true
	return _offers() and _switches() and _once() and _stops() and _gauntlet() and _oath() and _duel() and _headsman() and _aether() and _star() and _vat() and _hourglass() and _together() and _saved() and _proving() and _texts()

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
	r.relics = Run.RELICS().filter(func(x): return not x.has("team")).map(func(x): return x.id).slice(0, -1)   # alone there are no co-op relics
	ok(Run.drawRelics(r, 3, 2).size() == 1, "one relic left, one on offer")
	r.relics.append(Run.RELICS().filter(func(x): return not x.has("team"))[-1].id)
	ok(Run.drawRelics(r, 3, 2).is_empty(), "none left")
	ok(int(C.relicLean.win) == 2, "how many places lean")
	return true

# each dare can be taken out alone, and with all of them, the Hollow Star and the Alchemist's Vat out an event is one of the two old kinds
func _switches() -> bool:
	var w: Dictionary = Run.CFG().eventWeights
	var was := w.duplicate()
	for e in alone():
		w.merge(was, true)
		w[e.id] = 0
		var met := {}
		for s in 80:
			var r := fresh(s)
			r.at = r.map.floors[7][0].id
			var ev := Run.makeEvent(r)
			met[ev.get("id", ev.kind)] = true
		ok(not met.has(e.id) and met.size() == alone().size() + 3, "without %s: %s" % [e.id, met.keys()])
	for k in w: w[k] = 0 if k != "old" else 2
	var star: float = GD.RUN.STAR.weight
	GD.RUN.STAR.weight = 0
	var vat: float = GD.RUN.VAT.weight
	GD.RUN.VAT.weight = 0
	for s in 50: ok(Run.makeEvent(fresh(s)).kind in ["upgrade", "retag"], "the old events alone")
	GD.RUN.STAR.weight = star
	GD.RUN.VAT.weight = vat
	w.merge(was, true)
	return true

# takes the Challenge off a map, for tests about the other events
func plain(r: Dictionary) -> Dictionary:
	for row in r.map.floors:
		for n in row: n.erase("dare")
	return r

func _once() -> bool:
	var r := plain(fresh(3))
	r.at = r.map.floors[7][0].id
	var seen := []
	for k in 200:
		var ev := Run.makeEvent(r)
		if ev.kind == "bargain":
			ok(not seen.has(ev.id), "each dare once a run")
			seen.append(ev.id)
	ok(seen.size() == alone().size(), "every dare comes up")
	var t := plain(fresh(4))
	t.team = 2
	t.at = t.map.floors[7][0].id
	seen = []
	for k in 100:
		var ev := Run.makeEvent(t)
		if ev.kind == "bargain": seen.append(ev.id)
	seen.sort()
	ok(seen == ["duel", "oath", "sundered"], "a team meets the dares about your own deck and those made for one: %s" % [seen])
	var p := plain(fresh(5))
	dare(p, "hourglass")
	p.phase = "map"
	ok(not GD.RUN.EVENTS.any(func(e): return Run.eventOpen(p, e.id)), "one dare at a time")
	return true

func _stops() -> bool:
	for s in 30:
		for f in FROM:
			var r := fresh(s)
			for n in r.map.floors[f]:
				r.at = n.id
				var to: Array = Run.dareStops(r)
				ok(to.size() > 0 and to.all(func(x): return Run.isFight(x) and not (x.type in ["midboss", "boss"])), "floor %d leads to battles" % (f + 1))
		var b := fresh(s)
		b.at = b.map.floors[3][0].id
		ok(Run.dareStops(b).is_empty() and not GD.RUN.EVENTS.any(func(e): return Run.eventOpen(b, e.id)), "no dare right before a boss")
		# a stop on the way without a battle: the dare waits for the battle after it, and only that one
		var w := fresh(s)
		w.at = w.map.floors[7][0].id
		var via: Dictionary = Run.node(w, w.map.floors[7][0].next[0])
		via.type = "shop"; via.enemy = null
		var far: Array = Run.dareStops(w)
		ok(via.next.filter(func(id): return Run.isFight(Run.node(w, id))).all(func(id): return far.any(func(n): return n.id == id)), "past a market it is the battle after")
	return true

func _gauntlet() -> bool:
	for s in 20:
		for f in FROM:
			var r := fresh(s)
			at_event(r, "gauntlet", f)
			var to: Array = Run.dareStops(r).map(func(n): return n.id)
			var were: Array = to.map(func(id): return [Run.node(r, id).type, Run.node(r, id).enemy])
			ok(Run.eventChoose(r, {"key": "yes"}), "thrown on floor %d" % (f + 1))
			ok(to.all(func(id): return Run.node(r, id).type == "elite" and Run.node(r, id).enemy.tier == "elite" and int(Run.node(r, id).floor) == f + 1 and Run.dareAt(r, Run.node(r, id)).id == "gauntlet"), "every next battle is an elite")
			Run.travel(r, to[0])
			ok(Run.finishBattle(r, true) and r.offer.relics.size() == 3 and r.offer.relicPicks == 2, "a win offers two picks")
			ok(range(1, to.size()).all(func(i): return [Run.node(r, to[i]).type, Run.node(r, to[i]).enemy] == were[i]) and r.dare == null, "the stops you didn't take are what they were")
			ok(Run.pick(r, "relic", 0) and r.offer.relics.size() == 2 and not Run.pick(r, "building", 0), "the first")
			ok(Run.pick(r, "relic", 1) and r.offer.relics == null and r.relics.size() == 2, "the second")
			ok(Run.skip(r) and r.phase == "map", "then the building")
		var t := fresh(s)   # with Spoils of War the new elite carries a relic too, and it is one of the three
		Run.setTier(t, 1)
		dare(t, "gauntlet")
		var worn = Run.node(t, t.at).enemy.get("relic")
		ok(worn != null and Run.finishBattle(t, true) and t.offer.relics.size() == 3 and worn in t.offer.relics, "the challenged elite carries a relic")
	return true

func _oath() -> bool:
	var r := fresh(6, ["u_shadow", "e_shadow", "h_storm", "d_light", "u_fire"])
	at_event(r, "oath")
	var k: Array = r.pool.map(func(e): return e.key)
	var aura: Array = r.pool.filter(func(e): return not Run.isSpawner(e.id)).map(func(e): return e.key)
	for bad in [null, [], k.slice(0, 2), k.slice(0, 4), [k[0], k[0], k[1]], [k[0], k[1], "k99"], "k1"]:
		ok(not Run.eventChoose(r, {"key": "yes", "keys": bad}) and r.phase == "event", "not sworn: %s" % [bad])
	if aura.size() >= 3: ok(not Run.oathOk(r, aura.slice(0, 3)), "one must send units")
	var rolls := [[25, 25], [-13, -13], [6, 16], [0, 3], [3, 0]]
	for i in 5: r.pool[i].roll = rolls[i].duplicate()
	var s := dare(r, "oath", 7, [k[0], k[1], k[2]])
	ok(s.playerIds == Run.battleDefs(r.pool.slice(0, 3)).map(func(d): return d.id) and s.opts.player.dare == "oath", "only the three fight")
	ok(Run.finishBattle(r, true) and r.rerolled.list.map(func(x): return x.key) == [k[1], k[2]] and Run.rollRank(r.pool[1].roll) > 1 and Run.rollRank(r.pool[2].roll) > 3, "a win rerolls them to a better colour")
	ok([0, 3, 4].all(func(i): return r.pool[i].roll == rolls[i]), "but for a perfect one, and the ones that stayed home")
	var l := fresh(6)
	dare(l, "oath")
	ok(Run.finishBattle(l, false) and l.get("rerolled") == null and l.dare == null, "a loss gives nothing, and the dare is over")
	# sold on the way: the ones left fight, and with no spawner among them all do
	var m := fresh(6)
	at_event(m, "oath")
	Run.eventChoose(m, {"key": "yes", "keys": m.pool.slice(0, 3).map(func(e): return e.key)})
	Run.travel(m, m.dare.stops[0])
	m.pool.remove_at(0)
	ok(Run.battleSetup(m, m.pool.map(func(e): return e.key)).playerIds.size() == 2, "the two left fight")
	m.inBattle = null
	m.pool = m.pool.slice(2)
	ok(Run.battleSetup(m, m.pool.map(func(e): return e.key)).playerIds.size() == m.pool.size() and m.dare == null, "none left: the oath is void")
	# who can swear it
	for x in [[["u_shadow", "e_shadow", "o_shadow"], false], [["u_shadow", "e_shadow", "o_shadow", "u_storm"], true]]:
		var few := fresh(7, x[0])
		few.at = few.map.floors[7][0].id
		ok(Run.eventOpen(few, "oath") == x[1], "with %d buildings" % x[0].size())
	var full := fresh(7)
	full.at = full.map.floors[7][0].id
	for i in 3: full.pool[i].roll = [25, 25]
	ok(not Run.eventOpen(full, "oath"), "not when fewer than three can rise")
	return true

func _duel() -> bool:
	for s in 12:
		var r := fresh(s, ["u_shadow", "u_shadow", "e_shadow", "c_fire" if GD.DEF.has("c_fire") else "o_shadow", "h_storm"])
		r.pool[0].roll = [13, -6]
		r.pool[2].head = 2
		r.pool[3].faction = "Elves"
		r.relics = ["r_shadow", "r_lone"]
		var x := dare(r, "duel", FROM[s % 3])
		var tower: float = Run.node(r, r.at).enemy.adv.get("towerHp", 0)
		ok(x.enemy.pool == x.playerIds and x.enemy.name == Run.NAMES().mirror and x.opts.enemy.head == x.opts.player.head and x.opts.enemy.tagBonus.get("Shadow") == 1 and x.opts.enemy.rules.get("lone") == 1 and x.opts.enemy.towerHp == tower, "it brings your copies, rolls, head starts and relics to its own tower")
		var st := Sim.newBattle(x.playerIds, x.enemy, x.opts)
		ok(st.sides[1].loadout == st.sides[0].loadout, "no more than you have")
		var guard := 0
		while st.phase != "over" and guard < 4000:
			guard += 1
			if st.phase == "build": Sim.startRound(st)
			else: Sim.tick(st, 0.1)
			if guard == 1: ok(st.sides[1].placed.size() > 0, "it builds")
		ok(st.phase == "over" and st.winner == 1, "it fights")
		var had: Dictionary = r.pool[2].duplicate(true)
		ok(Run.finishBattle(r, true) and r.offer.prize.size() == 5, "a win offers a copy of each")
		if r.offer.get("relics") != null: Run.pick(r, "relic", 0)
		ok(not Run.pick(r, "building", 0) and not Run.skip(r), "the copy comes first")
		ok(not Run.pick(r, "prize", 5) and not Run.pick(r, "prize", -2), "one of yours")
		ok(Run.pick(r, "prize", 2) and r.pool.size() == 6, "taken")
		var c: Dictionary = r.pool[5]
		ok(c.key != had.key and c.id == had.id and c.head == had.head and c.faction == had.faction and c.element == had.element and c.get("roll") == had.get("roll"), "a true copy under a key of its own")
		ok(r.phase == "reward" and Run.skip(r), "then the usual reward")
	# a full deck: it can be left, or one sold for it
	var f := fresh(3)
	dare(f, "duel")
	Run.finishBattle(f, true)
	if f.offer.get("relics") != null: Run.pick(f, "relic", 0)
	f.slots = f.pool.size() - int(Run.DECK().size)
	ok(Run.needsRoom(f) and not Run.pick(f, "prize", 0) and Run.pick(f, "prize", -1) and f.pool.size() == 5 and f.offer.prize == null, "the deck is full: leave it")
	f = fresh(3)
	dare(f, "duel")
	Run.finishBattle(f, true)
	if f.offer.get("relics") != null: Run.pick(f, "relic", 0)
	f.slots = f.pool.size() - int(Run.DECK().size)
	var out: String = f.pool[1].key
	var id: String = f.offer.prize[0].id
	ok(Run.pick(f, "prize", 0, out) and f.pool.size() == 5 and Run.entry(f, out) == null and f.pool[-1].id == id and f.phase == "reward", "or sell one for it")
	return true

func _headsman() -> bool:
	var r := fresh(9)
	var x := dare(r, "headsman")
	var hp: float = x.opts.enemy.rules.headsman
	ok(hp == Run.CFG().headsmanHp + Run.CFG().headsmanGrow * int(Run.node(r, r.at).floor), "stronger on later floors")
	x.opts.enemy.towerHp = 100000.0
	x.opts.player.towerHp = 100000.0
	var st := Sim.newBattle(x.playerIds, x.enemy, x.opts)
	var seen := {}
	var guard := 0
	while st.round < 6 and guard < 4000:
		guard += 1
		if st.phase == "build":
			Sim.startRound(st)
			for u in st.units:
				if u.name == "The Headsman": seen.get_or_add(u.id, [st.round, u.maxHp, u.side])
		else: Sim.tick(st, 0.1)
	ok(seen.size() == 1 and seen.values()[0][0] == int(GD.CFG.headsmanRound) and seen.values()[0][2] == 1 and seen.values()[0][1] >= hp, "he comes once, in round 3, for the enemy: %s" % [seen])
	var c = load("res://godot/battle_ui/battle_controller.gd").new()
	c.start({"playerIds": x.playerIds, "enemy": x.enemy, "opts": x.opts}, {})
	ok(c.report().erows.all(func(e): return e.name != "The Headsman"), "no row for him before he comes")
	c.st = st
	st.headsman.dmgDone = 1e6; st.headsman.kills = 4
	for b in st.sides[1].placed: b.gate = 0.0   # whoever hurt the tower would be named before him
	st.units = st.units.filter(func(u): return not is_same(u, st.headsman))   # he fell
	st.phase = "over"; st.winner = 1
	var top: Dictionary = c.report().erows[0]
	ok(top.name == "The Headsman" and top.dmg == 1e6 and top.kills == 4 and "The Headsman" in c.report().beat, "the battle report lists what he did, also when he fell: " + c.report().beat)
	ok(Run.finishBattle(r, true) and r.offer.prize.size() == 3 and r.offer.prize.all(func(p): return GD.DEF[p.id].rarity == "Gold"), "Gold buildings")
	if r.offer.get("relics") != null: Run.pick(r, "relic", 0)
	ok(Run.pick(r, "prize", 0) and GD.DEF[r.pool[-1].id].rarity == "Gold" and r.phase == "reward", "one is yours")
	return true

# the rare seventh element in the dares
func _aether() -> bool:
	for all in [false, true]:   # one of the deck, or every building
		var r := fresh(12)
		for i in r.pool.size(): if all or i == 1: r.pool[i].element = GD.AETHER
		var x := dare(r, "duel")
		ok(x.enemy.elements.is_empty() == all and not x.enemy.elements.has(GD.AETHER) and x.enemy.pool == x.playerIds, "the duel's enemy brings your Aether: %s" % [x.enemy.elements])
		var st := Sim.newBattle(x.playerIds, x.enemy, x.opts)
		var seen := {}
		var guard := 0
		while st.phase != "over" and guard < 4000:
			guard += 1
			if st.phase == "build": Sim.startRound(st)
			else: Sim.tick(st, 0.1)
			for u in st.units: if u.side == 1: seen[u.se] = true
		ok(st.phase == "over" and seen.has(GD.AETHER), "it fights with them: %s" % [seen.keys()])
		ok(Run.finishBattle(r, true) and r.offer.prize[1].element == GD.AETHER, "a copy keeps it")
		if r.offer.get("relics") != null: Run.pick(r, "relic", 0)
		ok(Run.pick(r, "prize", 1) and r.pool[-1].element == GD.AETHER, "taken")
	var h := fresh(13)
	dare(h, "headsman")
	Run.CFG().aetherChance = 1.0
	Run.finishBattle(h, true)
	Run.CFG().aetherChance = 0.01
	if h.offer.get("relics") != null: Run.pick(h, "relic", 0)
	ok(h.offer.prize.all(func(p): return p.element == GD.AETHER) and Run.pick(h, "prize", 0) and h.pool[-1].element == GD.AETHER and h.pool[-1].roll.size() == 2, "a Gold building that comes as Aether stays Aether")
	return true

# the Alchemist's Vat (Evan, 2026-12-26: "Build it")
func at_vat(r: Dictionary, f := 7) -> void:
	r.at = r.map.floors[f][0].id
	r.phase = "event"
	r.event = Run.eventFor(r, {"kind": "vat", "title": GD.RUN.VAT.name})
func dip(r: Dictionary, of: Array) -> bool:
	return Run.eventChoose(r, {"key": "yes", "keys": of.map(func(i): return r.pool[i].key)})

func _vat() -> bool:
	var V: Dictionary = GD.RUN.VAT
	var was := V.duplicate()
	const IDS := ["u_shadow", "h_fire", "o_shadow", "u_storm", "u_frost", "d_fire", "q_stag"]
	ok(GD.DEF.u_frost.kind == "aura" and Run.isUnique("q_stag"), "an aura and a unique among them")
	# who can go in: buildings that spawn units, without a trait, not Aether, not unique
	var r := star_deck(31, IDS)
	r.pool[2].trait = "thorns"
	r.pool[5].element = GD.AETHER
	ok(Run.vatCan(r) == [r.pool[0], r.pool[1], r.pool[3]] and Run.vatOpen(r), "what fits")
	r.pool[0].trait = "volatile"
	ok(Run.vatOpen(r), "two left")
	r.pool[3].trait = "volatile"
	ok(not Run.vatOpen(r), "not for one alone")
	var z := Run.newRun(5, 0, "ozrith")
	z.slots = 40
	for id in ["h_fire", "o_shadow", "u_storm", "u_frost"]: Run.addToPool(z, id, Run.rollFor(z, id))
	ok(Run.vatCan(z).size() <= 1 and not Run.vatOpen(z), "Ozrith finds everything with a trait already")
	# the card before you say yes: a commander's own building, without a roll, shows what it loses too
	var own := Run.newRun(5, 0, "ysolt")
	var dips: Dictionary = preload("res://godot/ui/core/upgrade_view.gd").dipped(own, own.pool[0]).rows[0]
	ok(own.pool[0].get("roll") == null and dips.way == -1, "the Vat's card shows the health a commander's own building loses: %s" % [dips])
	# how often: once a run, before a boss and beside a dare too, never at the Challenge, and not at all with weight 0
	for f in [4, 7]:
		r = star_deck(32)
		r.at = r.map.floors[f][0].id
		if f == 7: r.dare = {"id": "duel", "stops": [], "keys": []}
		var n := 0
		for k in 300: n += int(Run.makeEvent(r).kind == "vat")
		ok(n == 1, "once a run: %d" % n)
	V.weight = 0
	r = star_deck(33)
	r.at = r.map.floors[4][0].id
	for k in 200: ok(Run.makeEvent(r).kind != "vat", "taken out")
	V.weight = 1000
	for s in 20:
		r = fresh(s)
		for row in r.map.floors:
			for n in row:
				if n.has("dare"): r.at = n.id
		ok(Run.makeEvent(r).kind == "bargain", "the Challenge keeps its dare")
	V.weight = was.weight
	# taking it
	r = star_deck(34, IDS)
	r.pool[1].merge({"roll": [25, 25], "head": 2, "faction": "Elves"}, true)
	at_vat(r)
	ok(r.eventsMet == ["vat"] and r.event.keys == [0, 1, 2, 3, 5].map(func(i): return r.pool[i].key), "what can go in: %s" % [r.event])
	var before := JSON.stringify(r)
	var k := func(i): return r.pool[i].key
	for c in [[k.call(0)], [k.call(0), k.call(0)], [k.call(0), k.call(4)], [k.call(0), k.call(6)], [k.call(0), "k99"], [k.call(0), k.call(1), k.call(2)], [], null, "k1"]:
		ok(not Run.eventChoose(r, {"key": "yes", "keys": c}), "refused: %s" % [c])
	ok(not Run.eventChoose(r, {"key": k.call(0), "keys": [k.call(0), k.call(1)]}) and JSON.stringify(r) == before, "a refusal changes nothing")
	var had: Array = r.pool.map(func(e): return e.duplicate(true))
	var hp: Array = r.pool.map(func(e): return Run.defFor(e).unit.hp if Run.isSpawner(e.id) else 0.0)
	var back := saved(r)
	var other := saved(r)
	var rng: int = r.rng
	ok(dip(r, [1, 0]) and r.phase == "event" and r.event.got == [k.call(0), k.call(1)] and r.rng == rng and r.crowns == 500, "taken, and still there to see")
	for i in r.pool.size():
		var e: Dictionary = r.pool[i]
		if i > 1:
			ok(e == had[i], "the rest stays")
			continue
		ok(Run.traitsFor(e.id).any(func(t): return t.id == e.trait) and e == had[i].merged({"trait": e.trait, "vat": true}), "a trait it can have, and nothing else: %s" % e)
		var d: Dictionary = Run.defFor(e)
		ok(is_equal_approx(d.unit.hp, hp[i] * 0.85) and is_equal_approx(d.unit.dmg, Run.defFor(had[i]).unit.dmg) and Run.rollRank(d.get("roll")) == Run.rollRank(had[i].get("roll")), "15%% less health, whatever its roll: %s to %s" % [hp[i], d.unit.hp])
		ok(d.unit.traits.has_all(Run.TRAIT(e.trait).gives.keys()), "its units have it")
	ok(not dip(r, [2, 3]) and not Run.vatOpen(r), "once")
	# the same on another computer, after a save, and whichever goes in with it
	ok(dip(back, [0, 1]) and back.pool.map(func(e): return e.get("trait")) == r.pool.map(func(e): return e.get("trait")), "the same after a save, in any order")
	ok(dip(other, [0, 3]) and other.pool[0].trait == r.pool[0].trait, "and with another one beside it")
	ok(JSON.stringify(saved(r)) == JSON.stringify(saved(saved(r))) and saved(r).event.got == r.event.got and saved(r).phase == "event", "a save with the result before you")
	# one of them sold there
	Run.shopSell(back, back.pool[0].key)
	ok(back.event.got == [back.pool[0].key], "sold while you look")
	ok(Run.leave(r) and r.phase == "map" and r.event == null, "and on")
	# into battle, and back from its battle id
	Run.travel(r, Run.dareStops(r)[0].id)
	var x: Dictionary = Run.battleSetup(r, r.pool.map(func(p): return p.key))
	for i in 2:
		var id: String = x.playerIds[i]
		var d: Dictionary = GD.DEF[id]
		ok(id.ends_with("#%s#v" % r.pool[i].trait), id)
		GD.DEF.erase(id)
		var again = Run.defForId(id)
		ok(again != null and again.id == id and again.unit.hp == d.unit.hp and again.trait == d.trait, "its battle id reads back: " + id)
	for id in ["u_shadow#-#Undead#Shadow####v", "u_shadow#-#Undead#Shadow###thorns#x", "u_shadow#-#Undead#Shadow###thorns#v#v", "u_frost#-#Undead#Frost###thorns#v", "q_stag#-#Beastkin#Frost###thorns#v"]:
		ok(Run.defForId(id) == null, "no such building: " + id)
	# no upgrade brings the health back or lowers anything
	for s in 60:
		r = star_deck(100 + s, ["h_fire", "o_shadow"])
		var roll := [Run.rollAt(s % 17 - 8), Run.rollAt(s * 5 % 17 - 8)]
		r.pool[0].roll = roll.duplicate()
		at_vat(r)
		ok(dip(r, [0, 1]), "both")
		if Run.canUpgrade(r.pool[0]):
			var d0: Dictionary = Run.defFor(r.pool[0])
			var t: String = r.pool[0].trait
			ok(Run.upgrade(r, [r.pool[0]], null, true), "upgraded")
			var d1: Dictionary = Run.defFor(r.pool[0])
			ok(d1.unit.hp >= d0.unit.hp and d1.unit.dmg >= d0.unit.dmg and r.pool[0].trait == t, "never lower")
			ok(is_equal_approx(d1.unit.hp, GD.DEF.h_fire.unit.hp * (100 + int(r.pool[0].roll[0])) * 0.0085), "and still 15% short")
		# the Hollow Star can come after it: each takes its own
		var h: float = Run.defFor(r.pool[1]).unit.hp
		at_star(r)
		ok(Run.eventChoose(r, {"key": r.pool[1].key}) and r.pool[1].has("trait"), "then the Star")
		ok(is_equal_approx(Run.defFor(r.pool[1]).unit.hp, h * (100 - int(GD.RUN.STAR.health)) / 100.0), "both prices")
	# a copy won with the Glass Duel is a true one
	r = star_deck(35)
	at_vat(r)
	dip(r, [0, 1])
	Run.leave(r)
	r.dare = null
	dare(r, "duel")
	Run.finishBattle(r, true)
	if r.offer.get("relics") != null: ok(Run.pick(r, "relic", 0), "its relic first, from an elite")
	ok(Run.pick(r, "prize", 0) and Run.defFor(r.pool[-1]).id == Run.defFor(r.pool[0]).id, "the Glass Duel copies it as it is")
	# leaving costs nothing, and it doesn't come back
	r = star_deck(36)
	at_vat(r)
	var deck := JSON.stringify(r.pool)
	ok(Run.leave(r) and r.phase == "map" and JSON.stringify(r.pool) == deck and not Run.vatOpen(r), "left as it was")
	# every trait comes up, about as often as the next
	var got := {}
	for s in 400:
		r = star_deck(s, ["h_fire", "d_fire"])
		at_vat(r)
		dip(r, [0, 1])
		for e in r.pool: got[e.trait] = got.get(e.trait, 0) + 1
	var even: float = 800.0 / GD.RUN.TRAITS.size()
	ok(got.size() == GD.RUN.TRAITS.size() and got.values().all(func(n): return n > even * 0.7 and n < even * 1.3), "every trait: %s" % got)
	# a Casting Floor's units are another building's, but with its own trait and its own loss on top
	for t in GD.RUN.TRAITS:
		if t.never.has("c_casting") or t.never.has("h_fire"): continue
		var hps := []
		for v in [false, true]:
			var floor_: Dictionary = {"key": "k1", "id": "c_casting", "faction": GD.DEF.c_casting.faction, "element": GD.DEF.c_casting.element}
			if v: floor_.merge({"trait": t.id, "vat": true})
			var st := Sim.newBattle(Run.battleDefs([floor_, {"key": "k2", "id": "h_fire", "faction": "Humans", "element": "Fire"}]).map(func(d): return d.id), Run.newRun(1).map.floors[0][0].enemy, {})
			st.sides[0].gold = 9999.0
			for pid in st.sides[0].loadout.map(func(d): return d.id):   # the neighbour as close as it goes
				for q in 64:
					if Sim.place(st, 0, pid, q % 8, q / 8) != null: break
			var b = st.sides[0].placed[0]
			ok(Sim.recast(st.sides[0], b) != null, "beside a building")
			var spec: Dictionary = Sim.effectiveSpec(st.sides[0], b)
			hps.append(spec.hp)
			ok(spec.traits.has_all(t.gives.keys()) == v, "a Casting Floor's units %s %s" % ["with" if v else "without", t.id])
		ok(is_equal_approx(hps[1], hps[0] * 0.85), "and 15%% less health: %s" % [hps])
	return true

# the Hollow Star (Evan, 2026-12-24: "Add an event to turn a buildings element into aether")
func star_deck(s: int, ids := ["u_shadow", "e_shadow", "o_shadow", "u_storm", "h_storm"]) -> Dictionary:
	var r := plain(fresh(s, ids))
	r.crowns = 500
	return r

func at_star(r: Dictionary, f := 7) -> void:
	r.at = r.map.floors[f][0].id
	r.phase = "event"
	r.event = Run.eventFor(r, {"kind": "star", "title": GD.RUN.STAR.name})

func _star() -> bool:
	var S: Dictionary = GD.RUN.STAR
	var was := S.duplicate()
	# who can be offered it
	var r := star_deck(21)
	ok(Run.starOpen(r), "open")
	for e in r.pool.slice(1): e.element = GD.AETHER
	ok(Run.starOpen(r) and Run.starCan(r) == [r.pool[0]], "one building left to turn")
	r.pool[0].element = GD.AETHER
	ok(not Run.starOpen(r), "a deck of nothing but Aether has none")
	Run.addToPool(r, "c_spire")
	ok(Sim.sings(GD.DEF.c_spire) and not Run.starOpen(r), "the Singing Spire has your tower's element")
	# how often: once a run, before a boss and beside a dare too, never at the Challenge, and not at all with weight 0
	for f in [4, 7]:
		r = star_deck(22)
		r.at = r.map.floors[f][0].id
		if f == 4: ok(Run.dareStops(r).is_empty(), "a boss comes next")
		else: r.dare = {"id": "duel", "stops": [], "keys": []}
		var n := 0
		for k in 300:
			var ev := Run.makeEvent(r)
			ok(ev.kind != "bargain", "no dare here")
			n += int(ev.kind == "star")
		ok(n == 1, "once a run: %d" % n)
	S.weight = 0
	r = star_deck(23)
	r.at = r.map.floors[4][0].id
	for k in 200: ok(Run.makeEvent(r).kind != "star", "taken out")
	S.weight = 1000
	for s in 40:
		r = fresh(s)
		r.crowns = 500
		for row in r.map.floors:
			for n in row:
				if n.has("dare"): r.at = n.id
		ok(Run.makeEvent(r).kind == "bargain", "the Challenge keeps its dare")
	S.weight = was.weight
	# taking it
	r = star_deck(24)
	Run.addToPool(r, "c_spire")
	r.pool[1].merge({"roll": [13, -6], "head": 2}, true)
	r.pool[1].faction = "Elves"
	r.pool[2].element = GD.AETHER
	at_star(r)
	ok(r.eventsMet == ["star"] and r.event.keys == [0, 1, 3, 4].map(func(i): return r.pool[i].key), "what can be turned: %s" % [r.event])
	var before := JSON.stringify(r)
	for c in [{"key": r.pool[2].key}, {"key": r.pool[5].key}, {"key": "k999"}, {"key": null}, {}, null]: ok(not Run.eventChoose(r, c), "refused: %s" % [c])
	ok(JSON.stringify(r) == before, "a refusal changes nothing")
	var e: Dictionary = r.pool[1]
	var rest := func(): return JSON.stringify(r.pool.filter(func(x): return not is_same(x, e) and x.id != "c_spire"))
	var others: String = rest.call()
	var had := e.duplicate(true)
	ok(Run.eventChoose(r, {"key": e.key}) and r.phase == "map" and r.event == null, "taken")
	ok(r.crowns == 500, "no crowns")
	ok(is_same(Run.entry(r, had.key), e) and e == had.merged({"element": GD.AETHER, "roll": [13 - int(S.health), -6], "lost": int(S.health)}, true), "only its element and its health are new: %s" % e)
	ok(rest.call() == others, "the rest of the deck stays (the Spire follows your main element)")
	ok(not Run.starOpen(r), "and that was the star of this run")
	# into battle, and back from its battle id
	Run.travel(r, Run.dareStops(r)[0].id)
	var x: Dictionary = Run.battleSetup(r, r.pool.map(func(p): return p.key))
	var id: String = x.playerIds.filter(func(i): return Sim.base_id(GD.DEF[i]) == had.id)[0]
	var d: Dictionary = GD.DEF[id]
	ok(d.element == GD.AETHER and d.faction == "Elves" and d.roll == [13 - int(S.health), -6], "it fights as Aether: " + id)
	GD.DEF.erase(id)
	var again = Run.defForId(id)
	ok(again != null and again.element == GD.AETHER and again.unit.hp == d.unit.hp and again.unit.dmg == d.unit.dmg, "its battle id reads back")
	# a copy won with the Glass Duel keeps it
	r = star_deck(25)
	at_star(r)
	Run.eventChoose(r, {"key": r.pool[1].key})
	dare(r, "duel")
	ok(Run.finishBattle(r, true) and r.offer.prize[1].element == GD.AETHER, "the Glass Duel copies it as it is")
	# leaving costs nothing, and it doesn't come back
	r = star_deck(26)
	at_star(r)
	var deck := JSON.stringify(r.pool)
	ok(Run.leave(r) and r.phase == "map" and r.event == null and r.crowns == 500 and JSON.stringify(r.pool) == deck and not Run.starOpen(r), "left as it was")
	# the health it takes: the same points whatever the roll, below the worst roll too, and read back from the battle id
	for roll in [null, [-25, -25], [25, 0], [int(S.health), 0], [25, 25]]:
		r = star_deck(27, ["u_shadow", "e_light", "o_shadow"])
		if roll != null: for x2 in r.pool: x2.roll = roll.duplicate()
		var h: int = roll[0] if roll != null else 0
		for i2 in 2:   # one that spawns units, one aura
			at_star(r)
			var b0: Dictionary = Run.defFor(r.pool[i2])
			ok(Run.eventChoose(r, {"key": r.pool[i2].key}), "taken")
			var b1: Dictionary = Run.defFor(r.pool[i2])
			if i2 == 0: ok(is_equal_approx(b1.unit.hp, GD.DEF.u_shadow.unit.hp * (100 + h - int(S.health)) / 100.0) and b1.unit.hp > 0 and b1.unit.dmg == b0.unit.dmg, "%s: health %s to %s" % [roll, b0.unit.hp, b1.unit.hp])
			else: ok(is_equal_approx(float(b1.get("supRoll", 1.0)), float(b0.get("supRoll", 1.0)) - int(S.health) / 200.0), "%s: an aura loses half as much" % [roll])
			var saw: String = b1.id
			GD.DEF.erase(saw)
			ok(Run.defForId(saw) != null and Run.defForId(saw).get("roll") == b1.get("roll"), "read back: " + saw)
	ok(Run.readRoll("0_-45") == null and Run.readRoll("-%d_0" % (45 + int(S.health))) == null and Run.readRoll("45_0") == null, "no other roll lies outside the range")
	# saved while it is before you, and after
	r = star_deck(28)
	r.pool[3].roll = [9, 25]
	at_star(r)
	var back := saved(r)
	ok(back.event.keys == r.event.keys, "a save in the middle")
	ok(Run.eventChoose(back, {"key": back.pool[3].key}) and Run.eventChoose(r, {"key": r.pool[3].key}), "taken after a save")
	ok(JSON.stringify(saved(back)) == JSON.stringify(saved(r)), "a save changes nothing")
	ok(Run.defFor(saved(r).pool[3]).id == Run.defFor(r.pool[3]).id and not Run.starOpen(saved(r)), "Aether after a save, and once a run")
	# every building can be turned, and stays what it was but for its element
	var all: Array = (GD.BUILDINGS + GD.RUN.COMMANDERS.map(func(c): return GD.DEF[c.building])).filter(func(b): return not Sim.sings(b)).map(func(b): return b.id)
	ok(all.size() == GD.BUILDINGS.size() + GD.RUN.COMMANDERS.size() - 1, "the ordinary ones and the commanders' own, without the Spire: %d" % all.size())
	var kinds := {}
	for k in range(0, all.size(), 6):
		r = star_deck(30 + k, all.slice(k, k + 6))
		for p in r.pool:
			var b: Dictionary = Run.defFor(p)
			at_star(r)
			ok(Run.eventChoose(r, {"key": p.key}), "%s can be turned" % p.id)
			r.eventsMet = []
			var t: Dictionary = Run.defFor(p)
			ok(t.element == GD.AETHER and t.id != b.id and [t.cost, t.cells if t.has("cells") else null, t.faction, t.rarity, t.name] == [b.cost, b.cells if b.has("cells") else null, b.faction, b.rarity, b.name], "%s is what it was" % p.id)
		Run.travel(r, Run.dareStops(r)[0].id)
		x = Run.battleSetup(r, r.pool.map(func(p): return p.key))
		x.opts.twists = []   # a twist's own skeletons are nobody's building
		var st := Sim.newBattle(x.playerIds, x.enemy, x.opts)
		var side: Sim.SideState = st.sides[0]
		open_all(side)
		side.gold = 1e6
		for i in x.playerIds:
			var at = spot(side, GD.DEF[i])
			ok(at != null and Sim.place(st, 0, i, at[0], at[1], at[2]) != null, "placed " + i)
		var guard := 0
		while st.phase != "over" and st.round < 6 and guard < 3000:
			guard += 1
			if st.phase == "build": Sim.startRound(st)
			else: Sim.tick(st, 0.1)
			for u in st.units:
				if u.side == 0 and not kinds.has(u.name): kinds[u.name] = u.se
	for name in ["Bone Colossus", "Greater Demon"]: kinds.erase(name)   # the army's own at 6 of a faction: no building sends them
	ok(kinds.size() > 40 and kinds.values().all(func(el): return el == GD.AETHER), "%d kinds of unit, all Aether, those they summon too: %s" % [kinds.size(), kinds.keys().filter(func(k): return kinds[k] != GD.AETHER)])
	S.merge(was, true)
	return true

func _hourglass() -> bool:
	var r := fresh(10)
	var x := dare(r, "hourglass")
	x.opts.enemy.towerHp = 100000.0
	var st := Sim.newBattle(x.playerIds, x.enemy, x.opts)
	var p: Sim.SideState = st.sides[0]
	var life := p.towerHp
	var n := int(Run.CFG().hourglassRounds)
	p.gold = 99990
	for k in range(1, n + 1):
		if k == 7: ok(Sim.upgradeTower(st, 0) and absf(p.towerHp - life / 2 - p.raised) < 0.01, "a tower level half way through")
		var more: float = p.raised if k >= 7 else 0.0
		ok(st.phase == "build", "round %d begins" % k)
		st.phase = "combat"
		Sim.endRound(st)
		ok(absf(p.towerHp - life * (n - k) / float(n) - more) < 0.01, "a twelfth of what it began with burns away, tower levels or not")
	while st.phase == "build":
		st.phase = "combat"
		Sim.endRound(st)
	ok(st.phase == "over" and st.winner == 1 and st.burned and st.round == n + ceili(p.raised * n / life), "what the level added lasts it a little longer: round %d" % st.round)
	var had: float = r.crowns
	ok(Run.finishBattle(r, true) and r.crowns == had + r.offer.gained.crowns and r.offer.gained.crowns >= Run.CFG().hourglassCrowns + Run.CFG().winCrowns, "the crowns")
	return true

# a dare on an elite and under a twist: both count
func _together() -> bool:
	for s in 10:
		for e in alone():
			var r := fresh(s)
			var n: Dictionary = Run.node(r, r.map.floors[7][0].next[0])
			if n.type != "elite":
				n.type = "elite"
				n.enemy = Run.makeEnemy(r, n)
			n.enemy.modifier = "fog"
			var x := dare(r, e.id)
			if Run.node(r, r.at).id != n.id: continue
			ok(x.opts.twists == ["fog"] and Run.twist(n).id == "fog" and Run.dareAt(r, n).id == e.id, "the twist stays")
			ok(Run.finishBattle(r, true) and r.offer.kind == "elite" and r.offer.relics.size() == 3, "the elite's relic too")
	return true

func _saved() -> bool:
	for e in alone():
		var r := fresh(11)
		at_event(r, e.id)
		Run.eventChoose(r, {"key": "yes", "keys": r.pool.slice(0, 3).map(func(p): return p.key)})
		var back: Dictionary = RunSave.fromSave(JSON.parse_string(JSON.stringify(r)))
		for x in [r, back]:
			Run.travel(x, x.dare.stops[0])
			Run.battleSetup(x, x.pool.map(func(p): return p.key))
			Run.finishBattle(x, true)
		ok(JSON.stringify(RunSave.fromSave(JSON.parse_string(JSON.stringify(r)))) == JSON.stringify(RunSave.fromSave(JSON.parse_string(JSON.stringify(back)))), "%s is the same after a save" % e.id)
	return true

# the numbers a dare's words say are the rules'
# the Challenge: one dare between the two bosses that the map names from the start, with a road to it and one around it
func _proving() -> bool:
	var plan: Array = Run.CFG().floorPlan
	var seen := {}
	var made := 0
	for s in 120:
		var r := Run.newRun(s)
		var spots := []
		for row in r.map.floors:
			for n in row:
				if n.has("dare"): spots.append(n)
		ok(spots.size() == 1, "one on map %d" % s)
		var n: Dictionary = spots[0]
		seen[n.dare] = seen.get(n.dare, 0) + 1
		ok(n.type == "event" and n.floor > plan.find("midboss") and n.floor < plan.rfind("supply"), "an event between the bosses, not right below the last")
		var before: Array = r.map.floors[n.floor - 1].filter(func(p): return p.next.has(n.id))
		ok(before.any(func(p): return p.next.size() > 1), "a stop before it has another road")
		ok(Run.provingDare(r) == n.dare, "the run knows its dare")
		# without it the same seed makes the same map, but for that one stop
		GD.RUN.PROVING.on = false
		var q := Run.newRun(s)
		GD.RUN.PROVING.on = true
		var was: Dictionary = Run.node(q, n.id)
		made += int(was.type != "event")
		ok(Run.provingDare(q) == "" and q.rng == r.rng and was.next == n.next, "nothing else moves")
		was.type = "event"; was.dare = n.dare
		ok(str(q.map) == str(r.map), "the rest of the map is the same")
		# you get what the map says
		var g := fresh(s)
		var m: Dictionary = Run.node(g, n.id)
		g.at = before[0].id; g.phase = "map"
		ok(Run.travel(g, m.id) and g.event.kind == "bargain" and g.event.id == m.dare, "the stop holds the dare on the map")
		if s < 30:
			var back := RunSave.fromSave(JSON.parse_string(JSON.stringify(g)))
			ok(Run.node(back, n.id).dare == n.dare and back.event.id == n.dare, "a save keeps it")
	ok(seen.size() == alone().size() and seen.values().min() > 10, "every dare comes: %s" % seen)
	ok(made < 32, "it is mostly an event the map had: %d of 120 took a market or an anvil" % made)
	# on a single path too, where you can only leave it
	Run.CFG().branching = false
	seen = {}
	for s in 120:
		var r := fresh(s)
		var spots: Array = r.map.floors.map(func(row): return row[0]).filter(func(n): return n.has("dare"))
		ok(spots.size() == 1 and spots[0].type == "event" and spots[0].floor > plan.find("midboss"), "one on path %d" % s)
		var n: Dictionary = spots[0]
		seen[n.dare] = seen.get(n.dare, 0) + 1
		ok(MakeMap._nextFights(r.map.floors, n).all(func(x): return x.type in ["battle", "elite"]), "its battle comes before the boss")
		r.at = r.map.floors[n.floor - 1][0].id; r.phase = "map"
		ok(Run.travel(r, n.id) and r.event.kind == "bargain" and r.event.id == n.dare, "the stop holds the dare on the map")
		ok(Run.leave(r) and r.phase == "map" and r.get("dare") == null, "and can be left")
	ok(seen.size() == alone().size() and seen.values().min() > 10, "every dare comes on a path: %s" % seen)
	Run.CFG().branching = true
	# no other event of the run offers the same dare
	var r := fresh(7)
	var kept := Run.provingDare(r)
	for i in 200:
		r.at = r.map.floors[1][0].id
		r.eventsMet = []
		var ev := Run.makeEvent(r)
		ok(ev.get("id", "") != kept, "that one waits at the Challenge")
	# a deck that can't take it gets another dare
	r = fresh(11, ["u_shadow", "e_shadow"])
	var at: Dictionary
	for row in r.map.floors:
		for n in row:
			if n.has("dare"): at = n
	at.dare = "oath"; r.at = at.id
	var ev := Run.makeEvent(r)
	ok(ev.kind == "bargain" and ev.id != "oath", "two buildings can't swear the Oath: " + str(ev.get("id")))
	# co-op: a dare the team can take, on the map they share
	for s in 40:
		var c: Dictionary = Coop.newCoop(s, ["A", "B"])
		var d := []
		for row in c.map.floors:
			for n in row:
				if n.has("dare"): d.append(n.dare)
		ok(d.size() == 1 and Run.meant({"team": 2}, d[0]), "one for the team")
	return true

func _texts() -> bool:
	var C := Run.CFG()
	for x in [["gauntlet", "%d relics" % int(C.gauntletRelics)], ["oath", "those %d" % int(C.oathKeep)], ["headsman", "round %d" % int(GD.CFG.headsmanRound)], ["hourglass", "%d crowns" % int(C.hourglassCrowns)], ["hourglass", "%d rounds" % int(C.hourglassRounds)]]:
		var e: Dictionary = Run.EVENT(x[0])
		ok(x[1] in e.gain + e.cost, "%s says %s" % x)
	ok(C.upgradeRanks >= 1 and "better stats" in Run.EVENT("oath").gain, "a better roll")
	for e in GD.RUN.EVENTS: ok(C.eventWeights.has(e.id) and Icons.RULE_ICON.has(e.id) and e.text != "", "a weight, a mark and a line for " + e.name)
	return true
