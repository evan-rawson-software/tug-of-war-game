# Land (land.gd): a run's base starts small and grows by pieces of four tiles, for crowns at a market and for gold in a battle.
extends "res://godot/tests/test.gd"

const Coop := preload("res://godot/run/coop.gd")
const Land := preload("res://godot/sim/land.gd")
const Smart := preload("res://godot/bots/smart_bot.gd")

func run() -> bool:
	_pieces()
	_bases()
	_market()
	_battle()
	_gold()
	_team()
	_old_save()
	_builder()
	return true

func _pieces() -> void:
	ok(Land.defs().size() == 7 and Land.defs().all(func(d): return d.cells.size() == 4), "seven pieces of four tiles")
	var turned := {}
	for d in Land.defs():
		for t in Sim.turns(d): turned[str(_sorted(Sim.tiles(d, t)))] = d.id
	ok(turned.size() == 19, "all 19 ways round of the seven, each once (%d)" % turned.size())
	# one of them by hand: a base of one tile in the corner
	var corner := Land.mask([Vector2i(0, 0)])
	ok(Land.count(Land.halo(corner)) == 2 and Land.halo(Land.mask([Vector2i(7, 3)])) == Land.mask([Vector2i(6, 3), Vector2i(7, 2), Vector2i(7, 4)]), "beside means a shared side, and the board's edges don't meet")
	ok(Land.halo(Land.mask([Vector2i(7, 7)])) == Land.mask([Vector2i(6, 7), Vector2i(7, 6)]) and Land.halo(Land.mask([Vector2i(0, 7)])) == Land.mask([Vector2i(1, 7), Vector2i(0, 6)]), "at the last row too")
	var bar: Dictionary = Land.defs()[0]
	ok(Land.joins(corner, bar, 1, 0, 0) and not Land.joins(corner, bar, 0, 0, 0) and not Land.joins(corner, bar, 2, 0, 0) and not Land.joins(corner, bar, 1, 1, 0) and not Land.joins(corner, bar, 5, 0, 0), "beside the base, not over it, apart from it, cornerwise or off the board")
	for d in Land.defs():
		for w in Land.spots(corner, d): ok(Land.joins(corner, d, w[1], w[2], w[3]), "%s: a spot is one that joins" % d.id)

func _sorted(a: Array) -> Array:
	var b := a.duplicate(); b.sort(); return b

func _run(seed_ := 7, who = null) -> Dictionary:
	var r := Run.newRun(seed_, 0, who)
	for i in r.shop.items.size(): Run.shopBuy(r, i)
	r.phase = "shop"; r.crowns = 1000.0; r.shop = Run.makeShop(r)
	return r

func _ware(r: Dictionary) -> int: return range(r.shop.items.size()).filter(func(i): return r.shop.items[i].kind == "land")[0]

func _bases() -> void:
	for c in [null] + GD.RUN.COMMANDERS:
		var r := Run.newRun(1, 0, null if c == null else c.id)
		var s: Dictionary = Run.battleSetup(_to_battle(r), r.pool.map(func(e): return e.key))
		var st := Sim.newBattle(s.playerIds, s.enemy, s.opts)
		var you: Sim.SideState = st.sides[0]
		var who: String = "nobody" if c == null else c.id
		ok(you.unlocked.size() in range(16, 27) and you.unlocked.size() == Run.baseOf(r).size(), "%s: a small base, the same at the market (%d)" % [who, you.unlocked.size()])
		ok(st.sides[1].unlocked.size() == GD.START_CELLS.size() and st.sides[1].land == null, who + ": the enemy keeps its base")

func _to_battle(r: Dictionary) -> Dictionary:
	if r.pool.is_empty():
		for id in ["h_fire", "e_frost", "o_earth"]: Run.addToPool(r, id)
	r.shop = null; r.phase = "map"
	Run.travel(r, Run.reachable(r)[0])
	return r

func _market() -> void:
	var r := _run()
	var i := _ware(r)
	var it: Dictionary = r.shop.items[i]
	var L: Dictionary = GD.RUN.LAND
	ok(it.pieces.size() == int(L.choices) and it.price == float(L.crowns), "a choice of pieces, at the first price")
	ok(Run.buyBlock(r, i) == "place" and not Run.shopBuy(r, i) and r.crowns == 1000, "it isn't bought without a place")
	var base := Land.mask(Run.baseOf(r))
	var d: Dictionary = Land.defs()[int(it.pieces[0])]
	var w: Array = Land.spots(base, d)[0]
	ok(not Run.shopLand(r, i, 0, 2, 3, 0) and not Run.shopLand(r, i, 9, w[1], w[2], w[3]) and not Run.shopLand(r, 99, 0, w[1], w[2], w[3]) and r.land.is_empty(), "nothing on the base itself, and no piece that isn't there")
	r.crowns = float(L.crowns) - 1
	ok(not Run.shopLand(r, i, 0, w[1], w[2], w[3]), "not without the crowns")
	r.crowns = 1000.0
	ok(Run.shopLand(r, i, 0, w[1], w[2], w[3]) and r.crowns == 1000 - float(L.crowns) and r.land.size() == 4 and Run.baseOf(r).size() == Land.count(base) + 4, "a piece joins the base for its price")
	ok(not Run.shopLand(r, i, 0, w[1], w[2], w[3]) and it.price == float(L.crowns) + float(L.crownStep), "each piece once, and the next costs more")
	var rng := RandomNumberGenerator.new(); rng.seed = 3
	while not it.sold:
		var k := 1 if int(it.pieces[1]) >= 0 else 2
		var on := Land.spots(Land.mask(Run.baseOf(r)), Land.defs()[int(it.pieces[k])])
		var q: Array = on[rng.randi() % on.size()]
		ok(Run.shopLand(r, i, k, q[1], q[2], q[3]), "the others too")
	ok(r.land.size() == 12 and {}.merged({}).is_empty() and _sorted(r.land).size() == _sorted(_unique(r.land)).size(), "no tile twice")
	r.shop = Run.makeShop(r)
	ok(r.shop.items[_ware(r)].price == float(L.crowns) + 3 * float(L.crownStep), "the next market goes on from there")
	# it stays: the battle after has it, and so does the saved run
	var back: Dictionary = JSON.parse_string(JSON.stringify(r))
	ok(Run.baseOf(back) == Run.baseOf(r), "the save keeps it")
	var s: Dictionary = Run.battleSetup(_to_battle(r), r.pool.map(func(e): return e.key))
	ok(Sim.newBattle(s.playerIds, s.enemy, s.opts).sides[0].unlocked.size() == Land.count(base) + 12, "every battle starts with it")
	# all of the board is the most there is
	r = _run(8)
	r.land = range(64).filter(func(k): return not Run.baseOf(r).has(Vector2i(k % 8, k / 8)))
	ok(not Run.landLeft(r) and Run.makeShop(r).items.all(func(x): return x.kind != "land"), "no land for sale when none is left")

func _unique(a: Array) -> Array:
	var d := {}
	for x in a: d[x] = true
	return d.keys()

func _fight(extra := {}, twists := []) -> Dictionary:
	var st := Sim.newBattle(["h_fire", "e_frost"], Sim.rollEnemy(3), {"seed": 3, "twists": twists, "player": {"land": [], "gold": 5000.0}.merged(extra, true)})
	return st

func _battle() -> void:
	var L: Dictionary = GD.RUN.LAND
	var st := _fight()
	var you: Sim.SideState = st.sides[0]
	var d := Land.offered(you)
	var w: Array = Land.spots(Land.mask(you.unlocked), d)[0]
	var other: Dictionary = Land.defs()[(int(d.piece) + 1) % 7]
	ok(Land.room(you) and Sim.cost(you, d) == float(L.gold), "one piece for sale, at the first price")
	ok(Sim.place(st, 0, other.id, w[1], w[2], w[3]) == null and Sim.place(st, 0, d.id, 2, 3, 0) == null, "only the one for sale, only beside the base")
	var g: float = you.gold
	var n := you.unlocked.size()
	ok(Sim.place(st, 0, d.id, w[1], w[2], w[3]) != null and you.gold == g - float(L.gold) and you.unlocked.size() == n + 4 and you.placed.is_empty(), "it joins for its gold and is no building")
	ok(Sim.cost(you, Land.offered(you)) == float(L.gold) + float(L.goldStep), "the next costs more")
	ok(Sim.place(st, 1, Land.defs()[0].id, 0, 0) == null, "the enemy buys none")
	# a building stands on it, and the rounds leave it there
	var spot = null
	for c in Sim.tilesAt(d, w[1], w[2], w[3]):
		for t in 4:
			for q in Sim.tiles(GD.DEF.h_fire, t):
				if spot == null and Sim.canPlace(you, GD.DEF.h_fire, c.x - q.x, c.y - q.y, t): spot = [c.x - q.x, c.y - q.y, t]
	ok(spot != null and Sim.place(st, 0, "h_fire", spot[0], spot[1], spot[2]) != null, "a building goes on it")
	Sim.startRound(st)
	ok(Sim.place(st, 0, Land.offered(you).id, 0, 0) == null, "none during combat")
	while st.phase == "combat": Sim.tick(st, 0.05)
	ok(st.phase == "over" or you.unlocked.size() == n + 4, "it stays for the battle")
	# the seven all come by
	var seen := {}
	you.landN = 0
	for r in 60:
		you.now = r
		var first: String = Land.offered(you).id
		seen[first] = true
		you.landN += 1
		ok(Land.offered(you).id != first, "another piece after each you buy")
	ok(seen.size() == 7, "every piece comes up")
	# Surveyor's Stakes, Tight Quarters
	you = _fight({"rules": {"stakes": 1}}).sides[0]
	for i in int(L.stakes):
		ok(Land.price(you) == 0, "Surveyor's Stakes: piece %d is free" % (i + 1)); you.landN += 1
	ok(Land.price(you) == float(L.gold), "then the first price")
	st = _fight({}, ["tight"])
	ok(not Land.sells(st.sides[0]) and st.sides[0].unlocked.size() == GD.base_of({"id": "", "base": L.base})[0].size() and st.sides[1].unlocked.size() == 25, "Tight Quarters: no land to buy, 5 by 5 for the enemy")
	# what is on the board is in the acts, so a battle can be played again from them
	st = _fight()
	w = Land.spots(Land.mask(st.sides[0].unlocked), Land.offered(st.sides[0]))[3]
	st.acts = []
	Sim.place(st, 0, Land.offered(st.sides[0]).id, w[1], w[2], w[3])
	ok(st.acts.is_empty() or st.acts[0][0] == "place" or st.acts[0].has("place"), "an act like a building's")

# 150 more gold at the start for every battle won, up to ten wins' worth, and none for the enemy
func _gold() -> void:
	var C: Dictionary = Run.CFG()
	for won in [0, 1, 4, 30]:
		var r := Run.newRun(3)
		r.battles.won = won
		var s: Dictionary = Run.battleSetup(_to_battle(r), r.pool.map(func(e): return e.key))
		var st := Sim.newBattle(s.playerIds, s.enemy, s.opts)
		ok(st.sides[0].gold == GD.CFG.startGold + minf(won * float(C.winGold), float(C.winGoldMost)), "%d wins: %s gold at the start" % [won, st.sides[0].gold])
		ok(st.sides[1].gold <= GD.CFG.startGold, "the enemy has no more")
		Run.finishBattle(r, true)
		if r.offer != null: ok(r.offer.gained.gold == (float(C.winGold) if won < 10 else 0.0), "the reward says so (%s)" % r.offer.gained.gold)

func _team() -> void:
	var c := Coop.newCoop(5, ["A", "B"])
	ok(c.runs.size() == 2 and c.runs.all(func(r): return r.land.is_empty()) and not is_same(c.runs[0].land, c.runs[1].land), "each player has a base of their own")

func _old_save() -> void:
	var r := _run()
	r.erase("land"); r.erase("landN")
	var up: Dictionary = JSON.parse_string(JSON.stringify(r))
	RunSave.upgradeSave(up)
	var has := Run.baseOf(up)
	ok(_unique(has).size() == has.size() and GD.START_CELLS.all(func(k): return has.has(k)), "a run saved before keeps its room")

# whoever plays for somebody buys land when nothing more fits, and then builds on it
func _builder() -> void:
	var ids := ["h_fire", "e_frost", "o_earth", "u_storm", "d_light", "de_fire", "b_frost", "a_storm"]
	for s in 4:
		var st := Sim.newBattle(ids, Sim.rollEnemy(s), {"seed": s, "player": {"land": [], "gold": 9000.0}})
		var you: Sim.SideState = st.sides[0]
		for id in ids:
			var q = Smart.spot(you, GD.DEF[id], null)
			if q != null: Sim.place(st, 0, id, q[0], q[1], q[2])
		var left := ids.filter(func(id): return not Sim.usedUp(you, GD.DEF[id])).map(func(id): return GD.DEF[id])
		var at := Land.best_for(you, left)
		ok(left.size() > 0 and at.size() == 3, "eight buildings don't fit a small base (%d left)" % left.size())
		ok(Sim.place(st, 0, Land.offered(you).id, at[0], at[1], at[2]) != null and left.any(func(d): return Smart.spot(you, d, null) != null), "the land it picks makes room for one of them")
		var had := you.placed.size()
		you.foe = {"opening": []}
		for i in 6:
			st.round = i + 2; you.gold = 9000.0
			EnemyAi.standIn(st, 0)
		ok(you.landN > 1 and you.placed.size() > had and st.sides[1].landN == 0, "so does the AI that plays for a player who left (%d pieces, %d buildings)" % [you.landN, you.placed.size()])
