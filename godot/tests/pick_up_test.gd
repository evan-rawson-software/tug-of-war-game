# Picking a building up in the build phase and placing it again, then or rounds later (Evan, 2026-12-26: "I want the ability to pick up
# any tower and put it back in the inventory. Placing it returns it to the level it was when it was picked up"): the rules (sim.gd lift, put,
# putBack), what the player does (battle_controller.gd), an Echo of it, and two and three copies of a co-op battle kept in step.
extends "res://godot/tests/test.gd"

const Ctl := preload("res://godot/battle_ui/battle_controller.gd")
const Session := preload("res://godot/net/coop_session.gd")
const Room := preload("res://godot/net/net_room.gd")
const Rows := preload("res://godot/battle_ui/partner_rows.gd")
const Echo := preload("res://godot/steam/echo_store.gd")

func run() -> bool:
	_rules()
	_away()
	_no_gain()
	_random()
	_record()
	_hand()
	_swap()
	_stuck()
	_coop()
	return true

# what mustn't change while a building is out of the base, but for what the base itself does
func _worth(st: Dictionary, side: Sim.SideState) -> String:
	var l := Sim.ssort(Sim.owned(side), func(a, b): return a.uid - b.uid)
	return str([side.gold, l.map(func(b): return [b.uid, b.def.id, b.level, b.path, b.spent, b.price, b.placedRound, b.dmgDone, b.kills, b.harvest, Sim.sellValue(st, b)]),
		side.loadout.map(func(d): return [Sim.cost(side, d), Sim.usedUp(side, d)])])

func _battle(ids: Array, seed_ := 3) -> Dictionary:
	var st := Sim.newBattle(ids, Sim.rollEnemy(seed_))
	st.sides[0].gold = 1e5
	open_all(st.sides[0])
	return st

func _rules() -> void:
	var st := _battle(["h_fire", "h_shadow", "o_earth"])
	var side: Sim.SideState = st.sides[0]
	var a = Sim.place(st, 0, "h_fire", 0, 0)
	ok(a != null, "placed")
	for i in 3: Sim.upgrade(st, 0, a.uid, "B")
	var at = null   # the aura beside it
	for y in 8: for x in 8: for r in Sim.turns(GD.DEF.h_shadow):
		if at == null and Sim.canPlace(side, GD.DEF.h_shadow, x, y, r) and Sim.tilesAt(GD.DEF.h_shadow, x, y, r).any(func(c): return Sim.SIDES.any(func(o): return Sim.tilesOf(a).has(c + o))): at = [x, y, r]
	var s = Sim.place(st, 0, "h_shadow", at[0], at[1], at[2])
	ok(Sim.auraTouch(side, s).has(a) and Sim.effectiveSpec(side, a).sup.size() == 1 and side.lv("Humans") == 2, "the aura reaches it, two Humans")
	var worth := _worth(st, side)
	var cells := side.cells.duplicate()
	ok(not Sim.put(st, 0, a.uid, 4, 4), "a building that wasn't picked up can't be put")
	ok(not Sim.lift(st, 0, 999) and Sim.lift(st, 0, a.uid) and not Sim.lift(st, 0, a.uid), "picked up, once")
	ok(_worth(st, side) == worth, "price of a copy, level, refund and gold are as they were")
	ok(side.placed == [s] and side.stored == [a] and side.lv("Humans") == 0, "it isn't in the base, and its bonus is off")
	ok(not Sim.tilesOf(a).any(func(c): return side.cells.has(c)) and side.cells.size() == Sim.tilesOf(s).size(), "its tiles are free")
	ok(Sim.auraTouch(side, s).is_empty() and Sim.auraTouch(side, a).is_empty() and Sim.effectiveSpec(side, a).sup.is_empty(), "nothing touches it")
	ok(Sim.place(st, 0, "h_fire", 4, 4) == null, "the copy isn't free to place a second time")
	ok(not Sim.upgrade(st, 0, a.uid, null) and a.level == 4, "no upgrades from the inventory")
	ok(not Sim.put(st, 0, a.uid, s.x, s.y, 0) and not Sim.put(st, 0, a.uid, 7, 7) and a.held, "only where it fits")
	ok(Sim.put(st, 0, a.uid, a.x, a.y, a.rot) and side.cells == cells and side.placed == [a, s] and side.lv("Humans") == 2 and _worth(st, side) == worth, "back where it stood: nothing has changed")
	Sim.lift(st, 0, a.uid)
	var far = null
	for y in 8: for x in 8:
		if Sim.canPlace(side, a.def, x, y, 1) and not Sim.tilesAt(a.def, x, y, 1).any(func(c): return Sim.SIDES.any(func(o): return Sim.tilesOf(s).has(c + o))): far = Vector2i(x, y)
	ok(Sim.put(st, 0, a.uid, far.x, far.y, 1) and Vector2i(a.x, a.y) == far and a.rot == 1 and Vector2i(a.w, a.h) == Sim.foot(a.def, 1), "somewhere else, turned")
	ok(Sim.tilesOf(a).all(func(c): return side.cells[c] == a.uid) and side.cells.size() == cells.size() and Sim.effectiveSpec(side, a).sup.is_empty() and _worth(st, side) == worth, "out of the aura's reach, the rest as it was")
	ok(Sim.startRound(st), "the round starts")
	ok(not Sim.lift(st, 0, a.uid), "nothing is picked up in a fight")
	_fight(st)
	ok(st.phase == "build" and Sim.sellValue(st, a) == floorf(a.spent * Sim.C("sellLater")), "sells for part now")
	Sim.lift(st, 0, a.uid)
	var gold := side.gold
	ok(Sim.sellValue(st, a) == floorf(a.spent * Sim.C("sellLater")) and Sim.sell(st, 0, a.uid) and side.stored.is_empty() and side.gold == gold + floorf(a.spent * Sim.C("sellLater")), "picked up it sells for the same")
	ok(not Sim.usedUp(side, a.def) and side.cells.size() == Sim.tilesOf(s).size() and Sim.startRound(st), "sold, its copy is free to buy again")

# rounds go by without it: no units come from it, those it sent fight on for it, and it comes back as it was
func _away() -> void:
	var st := _battle(["h_fire", "o_earth", "d_frost"])
	var side: Sim.SideState = st.sides[0]
	var a = Sim.place(st, 0, "h_fire", 0, 0)
	for i in 3: Sim.upgrade(st, 0, a.uid, "A")
	Sim.place(st, 0, "o_earth", 3, 3)
	Sim.startRound(st); _fight(st)
	var spent: float = a.spent
	var out: Array = st.units.filter(func(u): return u.side == 0 and u.src == a.uid)
	var did: float = a.dmgDone
	Sim.lift(st, 0, a.uid)
	for r in 2:
		ok(Sim.startRound(st) and a.held, "a round starts without it")
		ok(st.units.filter(func(u): return u.side == 0 and u.src == a.uid).size() == out.filter(func(u): return not u.dead).size(), "and it sends nobody")
		ok(st.units.filter(func(u): return u.side == 0 and not u.dead).size() > 0, "the others do")
		_fight(st)
		if st.phase != "build": break
	ok(out.is_empty() or a.dmgDone >= did, "what its units still do is counted as its own")
	if st.phase == "build":
		open_all(side)
		ok(Sim.put(st, 0, a.uid, 0, 0) and a.level == 4 and a.path == "A" and a.spent == spent and a.placedRound == 1, "back rounds later at its level, on its path")
		Sim.startRound(st)
		ok(st.units.any(func(u): return u.side == 0 and u.src == a.uid and not u.dead), "and it sends units again")

# nothing to be won by picking a building up and placing it again
func _no_gain() -> void:
	_six()
	# Magra's cheaper first building of the round, and her tower's strength by the buildings in the base
	var m := Sim.newBattle(["o_fire", "h_fire"], Sim.rollEnemy(4), {"player": {"rules": {"commander": "magra"}}})
	var side: Sim.SideState = m.sides[0]
	side.gold = 1e4
	var p = spot(side, GD.DEF.o_fire)
	var bare := Sim.towerPower(m, side)
	var first = Sim.place(m, 0, "o_fire", p[0], p[1], p[2])
	var next := Sim.cost(side, GD.DEF.h_fire)
	var strong := Sim.towerPower(m, side)
	Sim.lift(m, 0, first.uid)
	ok(Sim.cost(side, GD.DEF.h_fire) == next, "Magra's deal stays used")
	ok(strong > bare and Sim.towerPower(m, side) == bare, "and her tower counts only what stands")
	Sim.startRound(m); _fight(m)
	var deal := Sim.cost(side, GD.DEF.h_fire)
	Sim.put(m, 0, first.uid, p[0], p[1], p[2])
	ok(Sim.cost(side, GD.DEF.h_fire) == deal and Sim.sellValue(m, first) == floorf(first.spent * Sim.C("sellLater")), "placing it again isn't the round's first building, and it's no new one to sell for all of it")
	# Homecoming Bell rings for a new building only
	var b := Sim.newBattle(["h_fire"], Sim.rollEnemy(4), {"player": {"rules": {"bell": true}}})
	b.sides[0].gold = 1e4
	p = spot(b.sides[0], GD.DEF.h_fire)
	var one = Sim.place(b, 0, "h_fire", p[0], p[1], p[2])
	Sim.startRound(b)
	var twice: int = b.units.filter(func(u): return u.side == 0).size()
	_fight(b)
	Sim.lift(b, 0, one.uid); Sim.startRound(b); _fight(b)
	Sim.put(b, 0, one.uid, p[0], p[1], p[2])
	var were: int = b.units.filter(func(u): return u.side == 0).size()
	Sim.startRound(b)
	ok(b.units.filter(func(u): return u.side == 0).size() - were == twice / 2, "the bell doesn't ring again")
	# a Titan's Cradle placed in a round it sleeps keeps its ring for later
	var cr := Sim.newBattle(["c_cradle"], Sim.rollEnemy(4), {"player": {"rules": {"bell": true}}})
	cr.sides[0].gold = 1e5
	p = spot(cr.sides[0], GD.DEF.c_cradle)
	Sim.place(cr, 0, "c_cradle", p[0], p[1], p[2])
	Sim.startRound(cr)
	ok(cr.sides[0].rung.is_empty(), "no ring used up while it sleeps")
	# nor for one that was sold and placed again, with Veyra for all of its gold; another copy of it is a new one
	_fight(b)
	for again in 2:
		Sim.sell(b, 0, b.sides[0].placed[0].uid); Sim.place(b, 0, "h_fire", p[0], p[1], p[2])
		ok(not Sim.rings(b, b.sides[0], b.sides[0].placed[0]), "no bell on a building that was sold and placed again")
		were = b.units.filter(func(u): return u.side == 0).size()
		Sim.startRound(b)
		ok(b.units.filter(func(u): return u.side == 0).size() - were == twice / 2, "and it doesn't ring")
		_fight(b)
	# six Dwarves out and in again: no level comes of it, and no free upgrade
	var ids: Array = GD.BUILDINGS.filter(func(d): return d.faction == "Dwarves" and not d.get("unique", false)).map(func(d): return d.id)
	var w := _battle(ids)
	for id in ids:
		p = spot(w.sides[0], GD.DEF[id])
		if p != null: Sim.place(w, 0, id, p[0], p[1], p[2])
	var l: Array = w.sides[0].placed.map(func(x): return x.level)
	for x in w.sides[0].placed.duplicate(): Sim.lift(w, 0, x.uid); Sim.put(w, 0, x.uid, x.x, x.y, x.rot)
	ok(w.sides[0].placed.map(func(x): return x.level) == l and not w.sides[0].masterwork, "levels stay as they were: %s" % [l])
	# Twin Seal: the dearer copy in the inventory still counts for what the cheaper one is worth
	var t := _battle(["h_fire", "h_fire_x", "o_earth"].filter(func(id): return GD.DEF.has(id)))
	t.sides[0].rules.twin = true
	var c0 := Sim.cost(t.sides[0], GD.DEF.h_fire)
	var x = Sim.place(t, 0, "h_fire", 0, 0)
	var c1 := Sim.cost(t.sides[0], GD.DEF.h_fire)
	Sim.lift(t, 0, x.uid)
	ok(c1 < c0 and Sim.cost(t.sides[0], GD.DEF.h_fire) == c1, "a second copy costs the same whether the first stands or not")

func _fight(st: Dictionary) -> void:
	while st.phase == "combat": Sim.tick(st, Sim.C("dt"))

# the bonuses at 6: one free upgrade a round for Dwarves, one building that spawns twice for Automata, however often they are picked up
func _six() -> void:
	for f in ["Dwarves", "Automata"]:
		var ids: Array = GD.BUILDINGS.filter(func(d): return d.faction == f and d.kind == "spawner").map(func(d): return d.id).slice(0, 6)
		var st := _battle(ids)
		var side: Sim.SideState = st.sides[0]
		side.tagBonus = {f: maxi(0, 6 - ids.size())}
		for id in ids:
			var p = spot(side, GD.DEF[id])
			if p != null: Sim.place(st, 0, id, p[0], p[1], p[2])
		side.tagBonus = {f: 6 - side.placed.size()}; Sim.recount(side)
		ok(side.lv(f) == 6, "six " + f)
		var again := func():
			for b in side.placed.duplicate(): Sim.lift(st, 0, b.uid)
			for b in side.stored.duplicate(): Sim.put(st, 0, b.uid, b.x, b.y, b.rot)
		if f == "Dwarves":
			again.call()
			ok(not side.masterwork and Sim.upgradeCost(side, side.placed[0]) > 0, "no free upgrade for picking six up before they have fought")
			Sim.startRound(st); _fight(st); open_all(side)
			if st.phase != "build": ok(false, "over too soon"); continue
			again.call()
			var a = side.placed[0]; var b = side.placed[1]
			ok(Sim.upgradeCost(side, a) == 0 and Sim.upgrade(st, 0, a.uid, "A"), "one after a round")
			var c := Sim.upgradeCost(side, b)
			for i in 3: again.call()
			ok(c > 0 and Sim.upgradeCost(side, b) == c and Sim.upgradeCost(side, a) > 0 and not side.masterwork, "and no second one for picking them all up")
			# out of the base as the round starts: none next round
			Sim.lift(st, 0, b.uid); Sim.startRound(st); _fight(st); open_all(side)
			if st.phase == "build":
				Sim.put(st, 0, b.uid, b.x, b.y, b.rot)
				ok(side.lv(f) == 6 and Sim.upgradeCost(side, b) > 0, "nor for a sixth that sat the round out")
		else:
			st.round = int(Sim.C("overclockEvery"))
			var top = Sim.overclocked(st, side)
			for i in 3: again.call()
			ok(top != null and is_same(Sim.overclocked(st, side), top), "the same building spawns twice")
			Sim.startRound(st)
			var n := {}
			for u in st.units: if u.side == 0 and not u.summon: n[u.src] = n.get(u.src, 0) + 1
			ok(side.placed.all(func(b): return Sim.sleeps(st, b) or n.get(b.uid, 0) == int(Sim.effectiveSpec(side, b).n) * (2 if is_same(b, top) else 1)), "it alone, and only twice")

# many moves in a row: the tiles always agree with the buildings, and nothing is won or lost
func _random() -> void:
	var r := RandomNumberGenerator.new()
	for s in 12:
		r.seed = s
		var ids := GD.BUILDINGS.map(func(d): return d.id).filter(func(_x): return r.randf() < 0.25)
		var st := _battle(ids, s + 1)
		var side: Sim.SideState = st.sides[0]
		for id in ids:
			var p = spot(side, GD.DEF[id])
			if p != null: Sim.place(st, 0, id, p[0], p[1], p[2])
		var worth := _worth(st, side)
		for k in 60:
			var l := Sim.owned(side)
			var b = l[r.randi() % l.size()]
			if not b.held: Sim.lift(st, 0, b.uid)
			else:
				var fits := []
				for t in Sim.turns(b.def): for y in 8: for x in 8: if Sim.canPlace(side, b.def, x, y, t): fits.append([x, y, t])
				if fits.size(): var f: Array = fits[r.randi() % fits.size()]; ok(Sim.put(st, 0, b.uid, f[0], f[1], f[2]), "it goes where it fits")
			var want := {}
			for q in side.placed: for c in Sim.tilesOf(q): want[c] = q.uid
			if want != side.cells or side.placed.any(func(q): return q.held) or not side.stored.all(func(q): return q.held): ok(false, "tiles and buildings disagree"); break
		ok(_worth(st, side) == worth, "nothing won or lost in 60 moves")
		var n := Sim.owned(side).size()
		Sim.putBack(st, 0)
		ok(Sim.owned(side).size() == n and _worth(st, side) == worth, "putBack loses nothing")
		ok(side.stored.all(func(b): return spot(side, b.def) == null), "and places what fits")
		var m := side.counts.duplicate()
		Sim.recount(side)
		ok(side.counts == m and Sim.startRound(st), "the bonuses are right, and the round starts")

# an Echo keeps it and fights it again; as an enemy, its building is still the same one after its rounds in the inventory
func _record() -> void:
	var rec := {}
	var ids := ["h_fire", "o_earth"]
	var st := Sim.newBattle(ids, Sim.rollEnemy(5), {"record": rec})
	var side: Sim.SideState = st.sides[0]
	side.gold = 10000.0
	var p = spot(side, GD.DEF.h_fire)
	var b = Sim.place(st, 0, "h_fire", p[0], p[1])
	Sim.startRound(st); _fight(st)
	Sim.lift(st, 0, b.uid)
	p = spot(side, GD.DEF.o_earth)
	Sim.place(st, 0, "o_earth", p[0], p[1], p[2])
	Sim.startRound(st); _fight(st)
	Sim.sell(st, 0, side.placed[0].uid)
	Sim.put(st, 0, b.uid, b.x, b.y, b.rot)
	Sim.startRound(st)
	ok(rec.acts.map(func(a): return a[1]) == ["place", "lift", "place", "sell", "put"] and rec.rounds.map(func(r): return [r.b.size(), r.get("out", [])]) == [[1, []], [1, ["h_fire"]], [1, []]], "it is recorded: %s %s" % [rec.acts, rec.rounds])
	var again := Sim.newBattle(ids, Sim.rollEnemy(5))
	again.sides[0].gold = 10000.0
	for a in rec.acts:
		if a[0] > again.round: Sim.startRound(again); _fight(again)
		ok(Echo._do_act(again, a), "played back: %s" % [a])
	Sim.startRound(again)
	ok(Echo.same(Sim.snapshot(again.sides[0]), rec.rounds[2]) and Echo.fingerprint(again) == Echo.fingerprint(st), "to the same base")
	var foe := Sim.newBattle(["h_fire"], Sim.rollEnemy(5))
	var them: Sim.SideState = foe.sides[1]
	Sim.setBase(foe, 1, rec.rounds[0])
	var one = them.placed[0]
	foe.round = 2; Sim.setBase(foe, 1, rec.rounds[1])
	ok(them.stored == [one] and one.held and them.placed.size() == 1, "an Echo's building goes to its inventory")
	foe.round = 3; Sim.setBase(foe, 1, rec.rounds[2])
	ok(them.placed == [one] and them.stored.is_empty() and not one.held and one.placedRound == 1 and Sim.tilesOf(one).all(func(c): return them.cells[c] == one.uid), "and comes back the same one")

# ---------- the player's side of it ----------
func _player(ids: Array):
	var c = Ctl.new()
	c.start({"playerIds": ids, "enemy": Sim.rollEnemy(7), "opts": {}})
	c.side().gold = 1e4
	open_all(c.side())
	c.deselect()
	return c

func _put(c, id: String, at: Vector2i, r := 0):
	c.pick_card(id); c.rot = r
	ok(c.place_at(at), "%s placed at %s" % [id, at])
	return c.side().placed.back()

func _hand() -> void:
	var c = _player(["h_fire", "o_earth", "d_frost"])
	var said := []
	c.acted.connect(func(what, _uid): said.append(what))
	var a = _put(c, "h_fire", Vector2i(0, 0))
	for i in 3: c.select_building(a.uid); c.upgrade("A")
	var gold: float = c.side().gold
	c.deselect()
	ok(not c.pick_up(), "nothing selected, nothing to pick up")
	c.select_building(a.uid)
	ok(c.pick_up() and a.held and c.sel_card == "h_fire" and c.sel_uid == 0 and is_same(c.carried(), a) and c.strip().mode == "picked", "it comes to hand")
	ok(c.price(a.def) == 0.0 and c.card_level("h_fire") == 4 and c.card_path("h_fire") == "A" and c.info().has("stats") and not c.ok_cells().is_empty(), "to place for free, at its level")
	c.side().gold = 0.0
	ok(not c.ok_cells().is_empty() and c.place_at(Vector2i(3, 3)) and not a.held and a.x == 3 and a.level == 4 and c.sel_card == "", "even with no gold at all")
	c.side().gold = gold
	# Escape leaves it in the hand, first in line, and the round can start without it
	c.select_building(a.uid); c.pick_up(); c.turn(); c.deselect()
	ok(a.held and not c.has_selection() and c.loadout_ids() == ["h_fire", "o_earth", "d_frost"], "Escape leaves it in the hand")
	c.pick_card("o_earth"); ok(c.carried() == null and c.place_at(Vector2i(0, 0)), "another can be placed meanwhile")
	said.clear()
	ok(c.start_round() and c.st.phase == "combat" and not said.has("refused"), "and the round starts")
	_fight(c.st); c._check_phase()
	ok(c.is_build() and c.loadout_ids()[0] == "h_fire" and c.report().rows.any(func(r): return r.name.contains(a.def.name) or r.name.contains(a.def.unit.name)), "a round later it is still there, and in the report")
	open_all(c.side()); gold = c.side().gold
	c.pick_card("h_fire")
	ok(is_same(c.carried(), a) and c.place_at(Vector2i(3, 3)) and a.level == 4 and a.path == "A" and c.side().gold == gold, "placed from the hand at its level")

func _swap() -> void:
	var c = _player(["h_fire", "o_earth", "d_frost"])
	var a = _put(c, "h_fire", Vector2i(0, 0))
	var b = _put(c, "o_earth", Vector2i(3, 3))
	c.select_building(a.uid); c.pick_up()
	ok(c.in_the_way(Vector2i(b.x, b.y)) == [b.uid] and c.in_the_way(Vector2i(-1, 0)).is_empty() and c.in_the_way(Vector2i(7, 7)).is_empty(), "who is in the way; never off the board")
	ok(not c.place_at(Vector2i(7, 7)) and a.held, "not off the board")
	ok(c.place_at(Vector2i(b.x, b.y)) and not a.held and b.held and is_same(c.carried(), b), "put down on another it takes its place, and the other comes to hand")
	ok(c.place_at(Vector2i(0, 0)) and c.held().is_empty() and c.start_round(), "the two have changed places")
	# a new building never pushes one out
	c = _player(["h_fire", "o_earth", "d_frost"])
	a = _put(c, "h_fire", Vector2i(0, 0))
	c.pick_card("o_earth")
	ok(c.in_the_way(Vector2i(0, 0)).is_empty() and not c.place_at(Vector2i(0, 0)) and not a.held, "a new one doesn't")
	# two in the hand; the one not chosen isn't taken up by itself
	b = _put(c, "o_earth", Vector2i(3, 3))
	c.select_building(a.uid); c.pick_up()
	c.select_building(b.uid); c.pick_up()
	ok(c.held() == [a, b] and is_same(c.carried(), b) and c.place_at(Vector2i(3, 3)) and c.sel_card == "" and a.held, "two at once, one placed: the other waits in the hand")
	c.pick_card("h_fire")
	var gold: float = c.side().gold
	ok(c.sell() and c.side().gold == gold + a.spent and c.held().is_empty() and c.sel_card == "" and c.loadout_ids().has("h_fire"), "sold out of the hand, in full in its first round")

# no room for it: it can take the place of what is there, or wait
func _stuck() -> void:
	var c = _player(["h_fire", "d_frost", "o_earth"])
	var s = c.side()
	var a = _put(c, "h_fire", Vector2i(0, 0))
	s.unlocked = {}
	for q in Sim.tilesOf(a): s.unlocked[q] = true
	c.select_building(a.uid); c.pick_up()
	var small = GD.BUILDINGS.filter(func(d): return Sim.tiles(d).size() == 1)[0]
	s.loadout.append(small)
	c.pick_card(small.id)
	ok(c.place_at(Sim.tilesOf(a)[0]), "something new in its old place")
	c.pick_card(a.def.id)
	ok(c.strip().text.contains("No room"), "no room for it: " + c.strip().text)
	ok(c.place_at(Vector2i(0, 0)) and not a.held and c.carried().def.id == small.id and c.start_round(), "it can take its place back, and the round starts with the other in the hand")

# ---------- co-op ----------
# two or three copies of the game in one process: what a copy sends waits in a line until deliver()
class Wire extends Room:
	var copies: Array      # [session], the host first
	var mine := 0
	var line := []
	func all(m: Dictionary) -> void:
		for p in range(1, copies.size()): to(p, m)
	func to(p: int, m: Dictionary) -> void: line.append([p, m.duplicate(true)])
	func send(m: Dictionary) -> void: line.append([0, m.duplicate(true)])

func _deliver(l: Array) -> void:
	for g in 20:
		for x in l:
			var q: Array = x.room.line
			x.room.line = []
			for m in q: l[m[0]]._on_message(x.me, m[1])
		for x in l: x._process(0.0)
		if l.all(func(x): return x.room.line.is_empty()): return

func _team(n: int) -> Array:
	var ids := [["h_fire", "o_earth"], ["o_fire", "u_earth", "d_frost"], ["d_fire", "e_storm"]]
	var opts := {"coop": range(n - 1).map(func(i): return {"ids": ids[i + 1], "enemy": Sim.rollEnemy(31 + i), "player": {}, "foe": {}})}
	var l := []
	for p in n:
		var x := Session.new()
		x.is_host = p == 0; x.me = p; x.started = true
		x.coop = {"names": ["A", "B", "C"].slice(0, n), "phase": "battle"} if p == 0 else {}
		x.view = {"coop": {"names": ["A", "B", "C"].slice(0, n)}}
		var w := Wire.new(); w.copies = l; x.room = w
		x.battle = x._new_battle(1, range(n).map(func(_i): return false))
		var c = Ctl.new()
		c.me = 2 * p
		c.start({"playerIds": ids[0], "enemy": Sim.rollEnemy(7), "opts": opts.duplicate(true)})
		for s in c.st.sides: s.gold = 10000.0; if s.team == 0: open_all(s)
		c.deselect()
		x.attach(c)
		l.append(x)
	return l

func _in_step(l: Array, what: String) -> void:
	var h: Array = l.map(func(x): return Session.battle_hash(x.battle.ctl.st) + str(x.battle.ctl.st.sides.map(func(s): return [s.cells, s.stored.map(func(b): return b.uid)])))
	ok(h.all(func(x): return x == h[0]), "the copies agree: " + what)

func _free(l: Array) -> void:
	for x in l: x.battle.ctl.net = null; x.room.free(); x.room = null; x.free()

func _coop() -> void:
	for mover in [0, 1]:   # the host picks up, then the guest
		var l := _team(2)
		var c = l[mover].battle.ctl
		var o = l[1 - mover].battle.ctl
		var who := "the host" if mover == 0 else "a guest"
		var ids: Array = c.loadout_ids()
		c.pick_card(ids[0]); c.place_at(Vector2i(0, 0)); c.stop_placing(); _deliver(l)
		c.pick_card(ids[1]); c.place_at(Vector2i(3, 3)); c.stop_placing(); _deliver(l)
		var a = c.side().placed[0]; var b = c.side().placed[1]
		# ready, then a building picked up: no longer ready, and the other's Ready doesn't start the round
		c.deselect(); c.start_round(); _deliver(l)
		ok(l[mover].battle_is_ready(), who + " is ready")
		c.select_building(a.uid); c.pick_up(); _deliver(l)
		_in_step(l, who + " picked one up")
		ok(a.held and is_same(c.carried(), a) and not l[mover].battle_is_ready() and not l[1 - mover].battle_team().ready[mover], who + " isn't ready any more, and the other sees it")
		ok(Rows.to_place(o.st.sides[c.me]) == c.loadout_ids().size(), "a partner's row counts it as still to place")
		o.start_round(); _deliver(l)
		ok(c.st.phase == "build" and o.st.phase == "build", "the round waits for " + who)
		o.start_round(); _deliver(l)   # not ready again
		# Ready pressed right after Pick up, before the host's answer, counts
		c.deselect(); c.place_at(Vector2i(0, 0)); c.pick_card(a.def.id); c.place_at(Vector2i(0, 0)); _deliver(l)
		c.start_round(); _deliver(l); c.select_building(a.uid); c.pick_up(); c.start_round(); _deliver(l)
		ok(a.held and l[mover].battle_is_ready() and l[1 - mover].battle_team().ready[mover] and c.st.phase == "build", who + " is ready again with it in the hand")
		c.start_round(); _deliver(l)
		_in_step(l, who + " thought better of it")
		# taking the other one's place
		ok(c.place_at(Vector2i(3, 3)), "sent"); _deliver(l)
		_in_step(l, who + " swapped them")
		ok(not a.held and a.x == 3 and b.held and is_same(c.carried(), b), who + " has the second in hand")
		# Ready with one in the hand: the round starts without it
		c.deselect(); o.start_round(); c.start_round(); _deliver(l)
		_in_step(l, "the round started")
		ok(c.st.phase == "combat" and o.st.phase == "combat" and b.held, "everyone ready: the round starts with one still in the hand of " + who)
		for x in l: _fight(x.battle.ctl.st); x.battle.ctl._check_phase()
		_deliver(l)
		_in_step(l, "a round later")
		for x in l: open_all(x.battle.ctl.st.sides[2 * mover])
		c.pick_card(b.def.id); c.place_at(Vector2i(0, 0)); _deliver(l)
		_in_step(l, "placed again")
		ok(not b.held and b.x == 0 and c.held().is_empty(), "it stands again")
		# sold, then put down over the other before the host has answered: the sale counts, and the other just comes to hand
		c.select_building(b.uid); c.pick_up(); _deliver(l)
		c.sell(); c.pick_card(b.def.id); c.place_at(Vector2i(a.x, a.y)); _deliver(l)
		_in_step(l, "sold and placed at once")
		ok(Sim.byUid(c.side(), b.uid) == null and c._sent == 0 and (not a.held or is_same(c.carried(), a)), "sold, and nothing is stuck: %s" % [[c._sent, a.held, c.sel_card]])
		_free(l)
	# a player who leaves with a building in the hand: their place is free, or something else stands there, or nothing fits any more
	for how in ["home free", "home taken", "no room"]:
		var l := _team(3)
		var c = l[2].battle.ctl
		c.pick_card("d_fire"); c.place_at(Vector2i(0, 0)); c.stop_placing(); _deliver(l)
		var a = c.side().placed[0]
		if how == "no room":
			for x in l:
				var s = x.battle.ctl.st.sides[4]
				s.unlocked = {}
				for q in Sim.tilesOf(a): s.unlocked[q] = true
		c.select_building(a.uid); c.pick_up(); _deliver(l)
		if how != "home free":
			for x in l:   # one tile of it, by hand
				var s = x.battle.ctl.st.sides[4]
				s.cells[Vector2i(0, 0) if how == "home taken" else Sim.tilesOf(a)[0]] = 99
		for p in 2: l[p].battle.ctl.start_round()
		_deliver(l)
		ok(l[0].battle.ctl.st.phase == "build", "the others wait")
		l[0].battle.away[2] = true
		l.resize(2); l[0].room.copies = l; l[1].room.copies = l
		l[0]._host_check_ready(); _deliver(l)
		_in_step(l, "a player left, " + how)
		var s = l[1].battle.ctl.st.sides[4]
		ok(l.all(func(x): return x.battle.ctl.st.phase == "combat"), "the round starts without them, " + how)
		var got = Sim.byUid(s, a.uid)
		ok(got.held == (how == "no room") and (how != "home free" or got.x == 0) and (how != "home taken" or Vector2i(got.x, got.y) != Vector2i(0, 0) or got.rot != 0), "it was put back, or stays in the hand: " + how)
		c.net = null
		_free(l)
