# Moving a placed building in the build phase, and the round that waits until it is placed again (Evan, 2026-12-23): the rules
# (sim.gd lift, put, putBack), what the player does (battle_controller.gd) and two and three copies of a co-op battle kept in step.
extends "res://godot/tests/test.gd"

const Ctl := preload("res://godot/battle_ui/battle_controller.gd")
const Session := preload("res://godot/net/coop_session.gd")
const Room := preload("res://godot/net/net_room.gd")
const Rows := preload("res://godot/battle_ui/partner_rows.gd")
const Echo := preload("res://godot/steam/echo_store.gd")

func run() -> bool:
	_rules()
	_random()
	_record()
	_hand()
	_swap()
	_stuck()
	_coop()
	return true

# what mustn't change while a building moves
func _worth(st: Dictionary, side: Sim.SideState) -> String:
	return str([side.gold, side.counts, side.levels, side.placed.map(func(b): return [b.uid, b.def.id, b.level, b.path, b.spent, b.placedRound, b.dmgDone, b.kills, Sim.sellValue(st, b), Sim.upgradeCost(side, b)]),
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
	for y in 7: for x in 7: for r in Sim.turns(GD.DEF.h_shadow):
		if at == null and Sim.canPlace(side, GD.DEF.h_shadow, x, y, r) and Sim.tilesAt(GD.DEF.h_shadow, x, y, r).any(func(c): return Sim.SIDES.any(func(o): return Sim.tilesOf(a).has(c + o))): at = [x, y, r]
	var s = Sim.place(st, 0, "h_shadow", at[0], at[1], at[2])
	ok(Sim.auraTouch(side, s).has(a) and Sim.effectiveSpec(side, a).sup.size() == 1, "the aura reaches it")
	var worth := _worth(st, side)
	var cells := side.cells.duplicate()
	ok(not Sim.put(st, 0, a.uid, 4, 4), "a building that wasn't picked up can't be put")
	ok(not Sim.lift(st, 0, 999) and Sim.lift(st, 0, a.uid) and not Sim.lift(st, 0, a.uid), "picked up, once")
	ok(_worth(st, side) == worth, "price of a copy, bonuses, level, refund and gold are as they were")
	ok(not Sim.tilesOf(a).any(func(c): return side.cells.has(c)) and side.cells.size() == Sim.tilesOf(s).size(), "its tiles are free")
	ok(Sim.auraTouch(side, s).is_empty() and Sim.auraTouch(side, a).is_empty() and Sim.effectiveSpec(side, a).sup.is_empty(), "nothing touches it")
	ok(Sim.place(st, 0, "h_fire", 4, 4) == null, "the copy isn't free to place a second time")
	ok(not Sim.startRound(st) and st.phase == "build", "the round doesn't start")
	ok(not Sim.put(st, 0, a.uid, s.x, s.y, 0) and not Sim.put(st, 0, a.uid, 7, 7) and a.held, "only where it fits")
	ok(Sim.homeFree(side, a) and Sim.put(st, 0, a.uid, a.x, a.y, a.rot) and side.cells == cells and _worth(st, side) == worth, "back where it stood: nothing has changed")
	Sim.lift(st, 0, a.uid)
	var far = null
	for y in 7: for x in 7:
		if Sim.canPlace(side, a.def, x, y, 1) and not Sim.tilesAt(a.def, x, y, 1).any(func(c): return Sim.SIDES.any(func(o): return Sim.tilesOf(s).has(c + o))): far = Vector2i(x, y)
	ok(Sim.put(st, 0, a.uid, far.x, far.y, 1) and Vector2i(a.x, a.y) == far and a.rot == 1 and Vector2i(a.w, a.h) == Sim.foot(a.def, 1), "somewhere else, turned")
	ok(Sim.tilesOf(a).all(func(c): return side.cells[c] == a.uid) and side.cells.size() == cells.size() and Sim.effectiveSpec(side, a).sup.is_empty() and _worth(st, side) == worth, "out of the aura's reach, the rest as it was")
	# a round later it moves the same way, and sells for part, moved or not
	ok(Sim.startRound(st), "the round starts")
	ok(not Sim.lift(st, 0, a.uid), "nothing moves in a fight")
	_fight(st)
	ok(st.phase == "build" and Sim.sellValue(st, a) == floorf(a.spent * Sim.C("sellLater")), "sells for part now")
	Sim.lift(st, 0, a.uid)
	var gold := side.gold
	ok(Sim.sellValue(st, a) == floorf(a.spent * Sim.C("sellLater")) and Sim.sell(st, 0, a.uid) and side.gold == gold + floorf(a.spent * Sim.C("sellLater")), "picked up it sells for the same")
	ok(side.cells.size() == Sim.tilesOf(s).size() and Sim.startRound(st), "and the round is free to start")
	# Magra's cheaper first building of the round isn't won back by a move
	var m := Sim.newBattle(["o_fire", "h_fire"], Sim.rollEnemy(4), {"player": {"rules": {"commander": "magra"}}})
	m.sides[0].gold = 1e4
	var p = spot(m.sides[0], GD.DEF.o_fire)
	var first = Sim.place(m, 0, "o_fire", p[0], p[1], p[2])
	var next := Sim.cost(m.sides[0], GD.DEF.h_fire)
	Sim.lift(m, 0, first.uid)
	ok(Sim.cost(m.sides[0], GD.DEF.h_fire) == next, "Magra's deal stays used")

func _fight(st: Dictionary) -> void:
	while st.phase == "combat": Sim.tick(st, Sim.C("dt"))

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
			var b = side.placed[r.randi() % side.placed.size()]
			if not b.held: Sim.lift(st, 0, b.uid)
			else:
				var fits := []
				for t in Sim.turns(b.def): for y in 7: for x in 7: if Sim.canPlace(side, b.def, x, y, t): fits.append([x, y, t])
				if fits.size(): var f: Array = fits[r.randi() % fits.size()]; ok(Sim.put(st, 0, b.uid, f[0], f[1], f[2]), "it goes where it fits")
			var want := {}
			for q in side.placed: if not q.held: for c in Sim.tilesOf(q): want[c] = q.uid
			if want != side.cells: ok(false, "tiles and buildings disagree"); break
		ok(_worth(st, side) == worth, "nothing won or lost in 60 moves")
		var n := side.placed.size()
		var gone := side.placed.filter(func(b): return b.held).size()
		Sim.putBack(st, 0)
		ok(Sim.heldOf(side).is_empty() and side.placed.size() >= n - gone and Sim.startRound(st), "whatever is held, putBack lets the round start")

# an Echo keeps the moves and fights them again; as an enemy, its moved building is still the same one
func _record() -> void:
	var rec := {}
	var st := Sim.newBattle(["h_fire", "o_earth"], Sim.rollEnemy(5), {"record": rec})
	var side: Sim.SideState = st.sides[0]
	side.gold = 1000.0
	var b = Sim.place(st, 0, "h_fire", spot(side, GD.DEF.h_fire)[0], spot(side, GD.DEF.h_fire)[1])
	var was := Vector2i(b.x, b.y)
	Sim.startRound(st); _fight(st)
	Sim.lift(st, 0, b.uid)
	for c in side.unlocked: if c != was and Sim.canPlace(side, b.def, c.x, c.y): Sim.put(st, 0, b.uid, c.x, c.y); break
	Sim.startRound(st); _fight(st)
	ok(rec.acts.map(func(a): return a[1]) == ["place", "lift", "put"] and rec.rounds.size() == 2 and rec.rounds[0].b[0].slice(1, 3) != rec.rounds[1].b[0].slice(1, 3), "the moves are recorded: %s" % [rec.acts])
	var again := Sim.newBattle(["h_fire", "o_earth"], Sim.rollEnemy(5))
	again.sides[0].gold = 1000.0
	for a in rec.acts:
		if a[0] > again.round: Sim.startRound(again); _fight(again)
		ok(Echo._do_act(again, a), "played back: %s" % [a])
	ok(Echo.same(Sim.snapshot(again.sides[0]), rec.rounds[1]), "to the same base")
	var foe := Sim.newBattle(["h_fire"], Sim.rollEnemy(5))
	Sim.setBase(foe, 1, rec.rounds[0])
	var one = foe.sides[1].placed[0]
	Sim.setBase(foe, 1, rec.rounds[1])
	ok(is_same(foe.sides[1].placed[0], one) and one.x == side.placed[0].x and one.y == side.placed[0].y and Sim.tilesOf(one).all(func(c): return foe.sides[1].cells[c] == one.uid), "an Echo's building moves too")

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
	var gold: float = c.side().gold
	ok(not c.move(), "nothing selected, nothing to move")
	c.select_building(a.uid)
	ok(c.move() and a.held and c.sel_card == "h_fire" and c.sel_uid == 0 and is_same(c.carried(), a) and c.strip().mode == "moving", "it comes to hand")
	ok(c.price(a.def) == 0.0 and c.info().has("stats") and not c.ok_cells().is_empty(), "to place for free")
	c.side().gold = 0.0
	ok(not c.ok_cells().is_empty() and c.place_at(Vector2i(3, 3)) and not a.held and a.x == 3 and c.sel_card == "", "even with no gold at all")
	c.side().gold = gold
	# a cancelled move, turned meanwhile
	c.select_building(a.uid); c.move(); c.turn(); c.deselect()
	ok(not a.held and a.x == 3 and a.rot == 0 and not c.has_selection(), "Escape puts it back as it stood")
	# the round is held, says why, and hands it back
	c.select_building(a.uid); c.move(); c.pick_card("o_earth")
	ok(a.held and c.carried() == null and c.loadout_ids()[0] == "h_fire" and c.loadout_ids().size() == 3, "with another card picked it waits at the front of the hand")
	ok(c.hint_line().contains(a.def.name), "and the status line names it")
	said.clear()
	ok(not c.start_round() and c.st.phase == "build" and is_same(c.carried(), a) and said == ["refused"] and c.hint_line() == "Place %s to start the round." % a.def.name, "the round is held: " + c.hint_line())
	ok(not c.start_round() and c.place_at(Vector2i(0, 0)) and c.hint_line() == "", "placed again, nothing more to say (%s)" % c.hint_line())
	ok(c.start_round() and c.st.phase == "combat", "and the round starts")

func _swap() -> void:
	var c = _player(["h_fire", "o_earth", "d_frost"])
	var a = _put(c, "h_fire", Vector2i(0, 0))
	var b = _put(c, "o_earth", Vector2i(3, 3))
	c.select_building(a.uid); c.move()
	ok(c.in_the_way(Vector2i(b.x, b.y)) == [b.uid] and c.in_the_way(Vector2i(-1, 0)).is_empty() and c.in_the_way(Vector2i(6, 6)).is_empty(), "who is in the way; never off the board")
	ok(not c.place_at(Vector2i(6, 6)) and a.held, "not off the board")
	ok(c.place_at(Vector2i(b.x, b.y)) and not a.held and b.held and is_same(c.carried(), b), "put down on another it takes its place, and the other comes to hand")
	ok(c.place_at(Vector2i(0, 0)) and c.held().is_empty() and c.start_round(), "the two have changed places")
	# a new building never pushes one out
	c = _player(["h_fire", "o_earth", "d_frost"])
	a = _put(c, "h_fire", Vector2i(0, 0))
	c.pick_card("o_earth")
	ok(c.in_the_way(Vector2i(0, 0)).is_empty() and not c.place_at(Vector2i(0, 0)) and not a.held, "a new one doesn't")
	# selling one that is being moved, and Escape twice for two of them
	b = _put(c, "o_earth", Vector2i(3, 3))
	c.select_building(a.uid); c.move()
	c.select_building(b.uid); c.move()
	ok(c.held().size() == 2 and c.held_line(c.held()).contains(" and "), "two at once: " + c.held_line(c.held()))
	c.deselect(); ok(not b.held and is_same(c.carried(), a), "Escape: one goes back, the next comes to hand")
	c.deselect(); ok(c.held().is_empty() and a.x == 0 and b.x == 3, "and again: both are back")
	c.select_building(a.uid); c.move()
	var gold: float = c.side().gold
	ok(c.sell() and c.side().gold == gold + a.spent and c.held().is_empty() and c.sel_card == "" and c.loadout_ids().has("h_fire"), "sold out of the hand, in full in its first round")
	ok(c.start_round(), "nothing left to hold the round")

# its old place taken and no other: there is always a way on
func _stuck() -> void:
	var c = _player(["h_fire", "d_frost", "o_earth"])
	var s = c.side()
	var a = _put(c, "h_fire", Vector2i(0, 0))
	s.unlocked = {}
	for q in Sim.tilesOf(a): s.unlocked[q] = true
	c.select_building(a.uid); c.move()
	var small = GD.BUILDINGS.filter(func(d): return Sim.tiles(d).size() == 1)[0]
	s.loadout.append(small)
	c.pick_card(small.id)
	var t: Vector2i = Sim.tilesOf(a)[0]
	ok(c.place_at(t), "something new in its old place")
	c.pick_card(a.def.id); c.deselect()
	ok(a.held and c.sel_card == "", "Escape can't put it back there: it stays in hand")
	c.pick_card(a.def.id)
	ok(c.strip().text.contains("No room") and not c.strip().home and not c.start_round() and c.st.phase == "build", "no room for it: " + c.strip().text)
	ok(c.place_at(Vector2i(0, 0)) and not a.held and c.carried().def.id == small.id, "it can take its place back")
	ok(c.sell() and c.start_round(), "and the other can be sold")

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
		for s in c.st.sides: s.gold = 1000.0; if s.team == 0: open_all(s)
		c.deselect()
		x.attach(c)
		l.append(x)
	return l

func _in_step(l: Array, what: String) -> void:
	var h: Array = l.map(func(x): return Session.battle_hash(x.battle.ctl.st) + str(x.battle.ctl.st.sides.map(func(s): return [s.cells, s.placed.map(func(b): return b.held)])))
	ok(h.all(func(x): return x == h[0]), "the copies agree: " + what)

func _free(l: Array) -> void:
	for x in l: x.battle.ctl.net = null; x.room.free(); x.room = null; x.free()

func _coop() -> void:
	for mover in [0, 1]:   # the host moves, then the guest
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
		c.select_building(a.uid); c.move(); _deliver(l)
		_in_step(l, who + " picked one up")
		ok(a.held and is_same(c.carried(), a) and not l[mover].battle_is_ready() and not l[1 - mover].battle_team().ready[mover], who + " isn't ready any more, and the other sees it")
		ok(Rows.to_place(o.st.sides[c.me]) == c.loadout_ids().size(), "a partner's row counts it as still to place")
		o.start_round(); _deliver(l)
		ok(c.st.phase == "build" and o.st.phase == "build", "the round waits for " + who)
		c.start_round(); _deliver(l)
		ok(not l[mover].battle_is_ready() and c.st.phase == "build" and c.hint_line().contains(a.def.name), who + " can't be ready with it in hand")
		# taking the other one's place
		ok(c.place_at(Vector2i(3, 3)), "sent"); _deliver(l)
		_in_step(l, who + " swapped them")
		ok(not a.held and a.x == 3 and b.held and is_same(c.carried(), b), who + " has the second in hand")
		c.deselect(); _deliver(l)
		ok(b.held and c.sel_card == "" and c.hint_line().contains(b.def.name), "its place is taken: it waits")
		c.pick_card(b.def.id); c.place_at(Vector2i(0, 0)); _deliver(l)
		_in_step(l, "both placed again")
		ok(c.held().is_empty() and c.hint_line() == "" or c.lonely_aura(b), "nothing more to say: " + c.hint_line())
		# Ready pressed before the host's answer to Move
		c.select_building(b.uid); c.move()
		c.start_round(); _deliver(l)
		ok(c.st.phase == "build" and b.held and not l[mover].battle_is_ready(), "Ready pressed too soon doesn't count")
		c.deselect(); _deliver(l)
		# the same with an older word from the host, that nobody is ready, arriving in between
		c.select_building(b.uid); c.move()
		if mover == 1:
			c.start_round(); l[1].battle.ready[1] = [false, false]; _deliver(l)
			ok(b.held and l.all(func(x): return not x.battle_team().ready[1]), "nor does it when the messages cross")
		c.deselect(); _deliver(l)
		ok(not b.held and b.x == 0, "put back")
		c.start_round(); _deliver(l)
		_in_step(l, "the round started")
		ok(c.st.phase == "combat" and o.st.phase == "combat", "everything placed and everyone ready: the round starts")
		_free(l)
	# a player who leaves with a building in hand: their place is free, or something else stands there, or nothing fits any more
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
		c.select_building(a.uid); c.move(); _deliver(l)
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
		ok(l.all(func(x): return x.battle.ctl.st.phase == "combat") and Sim.heldOf(s).is_empty(), "the round starts without them, " + how)
		var got = s.placed.filter(func(b): return b.uid == a.uid)
		ok((how == "no room") == got.is_empty() and (how != "home free" or got[0].x == 0) and (how != "home taken" or Vector2i(got[0].x, got[0].y) != Vector2i(0, 0) or got[0].rot != 0), "it was put back, or sold: " + how)
		c.net = null
		_free(l)
