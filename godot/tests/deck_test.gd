# The deck's limit (run.gd DECK): a full deck takes nothing unless a building is sold for it, places are bought at markets, nobody
# is ever stuck, and saves from the grid inventory (2026-12-22 to 24) get a deck.
extends "res://godot/tests/test.gd"

const Value := preload("res://godot/bots/value_bot.gd")
const RunBot := preload("res://godot/bots/run_bot.gd")
const Coop := preload("res://godot/run/coop.gd")

var D := {}
var units := []   # ids that send units, and the auras
var auras := []

func run() -> bool:
	D = Run.DECK()
	var plain := GD.BUILDINGS.filter(func(b): return b.get("commander") == null)
	units = plain.filter(func(b): return Run.isSpawner(b.id)).map(func(b): return b.id)
	auras = plain.filter(func(b): return b.kind == "aura").map(func(b): return b.id)
	_limit()
	_swap()
	_swap_refused()
	_selling()
	_slots()
	_never_stuck()
	_start_shop(int(args[0]) if args.size() else 12)
	_coop()
	_old_saves()
	_round_trip()
	return true

func ware(id: String, price := 10.0) -> Dictionary:
	return {"kind": "building", "id": id, "price": price, "sold": false}
func text(rn: Dictionary) -> String:
	return JSON.stringify(rn)

# a run at a market with a deck of n buildings (-1: full), so many of them auras; the wares are one unit building and one aura
func deck(s: int, n := -1, aura := 2, tier := 0) -> Dictionary:
	var rn := Run.newRun(s, tier)
	rn.pool = []
	for i in (Run.deckSize(rn) if n < 0 else n):
		ok(Run.addToPool(rn, auras[i % auras.size()] if i < aura else units[i % units.size()]) != null, "a place for building %d" % (i + 1))
	rn.phase = "shop"
	rn.crowns = 1000.0
	rn.shop = {"items": [ware(units[-1]), ware(auras[-1])]}
	return rn

# puts a run at a reward: these buildings, or a dare's prize before them
func offer(rn: Dictionary, prize := false) -> void:
	rn.shop = null
	rn.phase = "reward"
	rn.offer = {"kind": "win", "buildings": [units[-1], auras[-1]], "rolls": [[8, -4], [0, 0]], "canSkip": true, "skipValue": 15.0}
	if prize: rn.offer.prize = [units[-1], auras[-1]].map(func(id): return {"id": id, "faction": GD.DEF[id].faction, "element": GD.DEF[id].element, "head": 1, "roll": [4, 4]})

# the ways to take a building: [name, run it before, take ware i and sell this key for it]
func ways() -> Array:
	return [["market", func(_rn): pass, func(rn, i, out): return Run.shopBuy(rn, i, out)],
		["reward", func(rn): offer(rn), func(rn, i, out): return Run.pick(rn, "building", i, out)],
		["prize", func(rn): offer(rn, true), func(rn, i, out): return Run.pick(rn, "prize", i, out)]]

# ---- a full deck refuses, everywhere, and nothing changes ----
func _limit() -> void:
	ok(int(D.size) > 1 and int(D.most) > 0 and Run.deckSize(Run.newRun(1)) == int(D.size), "a run begins with %d places" % int(D.size))
	for tier in [0, 2]:
		var size := int(D.size) - (int(Run.TIERS()[1].slots) if tier else 0)
		var st := Run.newRun(3, tier)
		st.crowns = 1e6
		st.shop.items = (units + auras).map(func(id): return ware(id))
		for i in st.shop.items.size():
			var had: int = st.pool.size()
			var was := text(st)
			ok(Run.buyBlock(st, i) == ("" if had < size else "full") and Run.shopBuy(st, i) == (had < size), "the starting shop sells %d" % size)
			if had == size: ok(not Run.shopBuy(st, i, st.pool[0].key) and text(st) == was, "and swaps nothing")
		ok(st.pool.size() == size and Run.deckFull(st) and Run.leave(st), "the starting shop fills the deck")
		for w in ways():
			var rn := deck(4, -1, 2, tier)
			w[1].call(rn)
			var was := text(rn)
			ok(rn.pool.size() == size and Run.deckFull(rn) and Run.needsRoom(rn) == (w[0] != "market"), "full at a " + w[0])
			for i in 2: ok(not w[2].call(rn, i, null) and text(rn) == was, "a full deck takes nothing at a " + w[0])
			rn = deck(4, size - 1, 2, tier)
			w[1].call(rn)
			ok(not Run.deckFull(rn) and not Run.needsRoom(rn) and w[2].call(rn, 0, null) and rn.pool.size() == size and Run.deckFull(rn), "the last place is filled at a " + w[0])

# ---- sell one and take the other in one step ----
func _swap() -> void:
	for w in ways():
		for i in 2:
			var rn := deck(5)
			w[1].call(rn)
			var key: String = rn.pool[1].key
			var keep: Array = rn.pool.filter(func(e): return e.key != key).map(func(e): return e.key)
			var v := floorf(Run.priceOf(rn.pool[1].id) / 2)
			var c0: float = rn.crowns
			ok(Run.sellValue(rn, key) == v and w[2].call(rn, i, key), "a swap at a " + w[0])
			var e: Dictionary = rn.pool[-1]
			ok(rn.pool.size() == Run.deckSize(rn) and Run.entry(rn, key) == null and rn.pool.slice(0, -1).map(func(x): return x.key) == keep, "one goes, the others stay")
			ok(e.id == [units[-1], auras[-1]][i] and not e.key in keep + [key], "the new one is in, under a key of its own")
			ok(rn.crowns == c0 + v - (10.0 if w[0] == "market" else 0.0) and rn.stats.crownsEarned == v, "sold for half its price")
			ok(rn.phase == ("map" if w[0] == "reward" else rn.phase) and (w[0] != "market" or rn.shop.items[i].sold) and (w[0] != "prize" or rn.offer.prize == null and int(e.head) == 1), "and the ware is gone")
	# a deck of one place can still change its only building
	var size = D.size
	D.size = 1
	var one := deck(6, -1, 0)
	ok(not Run.canSell(one) and Run.shopBuy(one, 0, one.pool[0].key) and one.pool.size() == 1 and one.pool[0].id == units[-1], "the only building swapped")
	D.size = size

# ---- a swap that can't be done sells nothing ----
func _swap_refused() -> void:
	for w in ways():
		var rn := deck(7)
		w[1].call(rn)
		var was := text(rn)
		for bad in ["", "k0", "k999", "new", units[0]]: ok(not w[2].call(rn, 0, bad) and text(rn) == was, "no building %s to sell at a %s" % [bad, w[0]])
		for i in [-2, 2, 99]: ok(not w[2].call(rn, i, rn.pool[0].key) and text(rn) == was, "nothing on offer at %d" % i)
		# the last building that sends units goes only for another one
		rn = deck(8, -1, Run.deckSize(rn) - 1)
		w[1].call(rn)
		was = text(rn)
		var last: String = rn.pool[-1].key
		ok(not Run.canSwap(rn, last, auras[-1]) and not w[2].call(rn, 1, last) and text(rn) == was, "never without a unit building at a " + w[0])
		ok(Run.canSwap(rn, last, units[-1]) and w[2].call(rn, 0, last) and Run.hasSpawner(rn), "one unit building for another at a " + w[0])
	# the crowns must be there before the sale; and a ware sold stays sold
	var rn := deck(9)
	var it: Dictionary = rn.shop.items[0]
	rn.crowns = it.price - 1
	var was := text(rn)
	ok(Run.sellValue(rn, rn.pool[1].key) >= 1 and Run.buyBlock(rn, 0) == "crowns" and not Run.shopBuy(rn, 0, rn.pool[1].key) and text(rn) == was, "short of crowns: nothing is sold")
	rn.crowns = it.price
	it.sold = true
	was = text(rn)
	ok(not Run.shopBuy(rn, 0, rn.pool[1].key) and text(rn) == was, "sold already: nothing is sold")
	it.sold = false
	for phase in ["map", "loadout", "event", "start-shop", "over"]:
		rn.phase = phase
		was = text(rn)
		ok(not Run.canSwap(rn, rn.pool[1].key, it.id) and not Run.shopBuy(rn, 0, rn.pool[1].key) and text(rn) == was, "no swap on " + phase)

# ---- selling: any time between battles, never the last building nor the last unit building ----
func _selling() -> void:
	var rn := deck(10)
	offer(rn)
	ok(Run.needsRoom(rn) and Run.canSell(rn), "can sell to make room")
	for phase in ["map", "shop", "event", "upgrade", "camp", "reward"]:
		rn.phase = phase
		ok(Run.canSell(rn), "can sell on " + phase)
	for phase in ["start-shop", "loadout", "over"]:
		rn.phase = phase
		ok(not Run.canSell(rn) and not Run.shopSell(rn, rn.pool[0].key), "no selling on " + phase)
	rn.phase = "reward"
	var senders: Array = rn.pool.filter(func(e): return Run.isSpawner(e.id))
	for e in senders.slice(1): ok(Run.shopSell(rn, e.key) and not Run.deckFull(rn) and not Run.needsRoom(rn), "sold, and its place is free")
	ok(rn.pool.size() > 1 and not Run.shopSell(rn, senders[0].key), "the last unit building stays")
	for e in rn.pool.filter(func(x): return not Run.isSpawner(x.id)): ok(Run.shopSell(rn, e.key), "the others sell")
	ok(rn.pool.size() == 1 and not Run.canSell(rn), "never the last building")

# ---- places are bought at markets: one a market, each dearer than the last, until there are no more ----
func _slots() -> void:
	var slots := func(rn): return rn.shop.items.filter(func(x): return x.kind == "slot")
	for tier in [0, 2]:
		var rn := deck(11, -1, 2, tier)
		var first: Dictionary = rn.map.floors[0][0]
		first.type = "shop"
		rn.phase = "map"
		ok(Run.travel(rn, first.id) and rn.phase == "shop", "a market")
		for n in int(D.most):
			if n: rn.shop = Run.makeShop(rn)   # the next market
			var s: Array = slots.call(rn)
			ok(s.size() == 1 and not s[0].sold and s[0].price == D.price + n * D.priceStep and s[0].price == Run.slotPrice(rn), "place %d costs %s" % [n + 1, s[0].price])
			var i: int = rn.shop.items.find(s[0])
			var size := Run.deckSize(rn)
			rn.crowns = s[0].price - 1
			ok(Run.buyBlock(rn, i) == "crowns" and not Run.shopBuy(rn, i) and Run.deckSize(rn) == size, "for crowns")
			rn.crowns = 1000.0
			Run.shopReroll(rn)
			ok(slots.call(rn).size() == 1 and is_same(rn.shop.items[i], s[0]) and not s[0].sold, "a reroll leaves it")
			rn.crowns = 1000.0
			ok(Run.deckFull(rn) and Run.shopBuy(rn, i) and rn.crowns == 1000.0 - s[0].price and int(rn.slots) == n + 1 and Run.deckSize(rn) == size + 1, "a full deck gets a place")
			ok(Run.buyBlock(rn, i) == "sold" and not Run.shopBuy(rn, i) and slots.call(rn).size() == 1, "one a market")
			ok(Run.addToPool(rn, units[0]) != null and Run.deckFull(rn) and Run.addToPool(rn, units[0]) == null, "for one building")
			rn = saved(rn)
		rn.shop = Run.makeShop(rn)
		ok(slots.call(rn).is_empty() and int(rn.slots) == int(D.most), "none for sale after %d" % int(D.most))
	var w := deck(12, 2)
	_at_battle(w, "battle")
	ok(Run.finishBattle(w, true) and Run.deckSize(w) == int(D.size), "a win gives no place")

func _at_battle(rn: Dictionary, type: String) -> void:
	var b: Dictionary = rn.map.floors[0].filter(func(x): return x.get("enemy") != null)[0]
	b.type = type
	rn.shop = null
	rn.phase = "loadout"
	rn.at = b.id
	rn.visited.append(b.id)

# ---- never stuck: with a full deck every kind of reward can still be left ----
func _never_stuck() -> void:
	for s in range(1, 9):
		for kind in ["win", "elite", "midboss", "loss", "prize"]:
			var rn := deck(s, -1, s % 4)
			_at_battle(rn, kind if kind in ["elite", "midboss"] else "battle")
			ok(Run.finishBattle(rn, kind != "loss") and rn.phase == "reward", "a reward")
			if rn.offer.get("relics") != null and rn.offer.relics.size(): ok(Run.pick(rn, "relic", 0), "the relic needs no place")
			if kind == "prize":
				offer(rn, true)
				ok(Run.needsRoom(rn) and not Run.skip(rn) and Run.pick(rn, "prize", -1) and rn.phase == "reward", "the prize can be left")
			ok(Run.needsRoom(rn) and Run.canSell(rn), "can sell")
			ok(Run.skip(rn) and rn.phase == "map" and rn.pool.size() == Run.deckSize(rn), "can always skip: " + kind)
	# whole runs with a tiny deck
	var size = D.size
	for n in [2, 3]:
		D.size = n
		var x := RunBot.play_random(Run.newRun(900 + n, 5, "ilvane" if n == 3 else null), Value.Rand.new(900 + n), {"each_step": func(rn):
			ok(rn.pool.size() <= Run.deckSize(rn), "never more than the deck holds")
			return saved(rn)})
		ok(x.run.phase == "over", "a whole run with a deck of %d" % n)
	D.size = size

# ---- the starting shop: buying auras first, greedily, still leaves a place and the crowns for a first unit building ----
func _start_shop(n: int) -> void:
	var size = D.size
	var g := Value.Rand.new(12345)
	var tries := 0
	for places in [1, 2, 3, 4, int(size)]:
		D.size = places
		for who in [null] + Run.COMMANDERS().map(func(c): return c.id):
			for s in range(1, n + 1):
				var rn := Run.newRun(5000 + s, [0, 2][s % 2], who)
				if Run.deckSize(rn) < 1 + int(who != null and not Run.hasSpawner(rn)): continue   # smaller than any first deck
				var sh: Array = rn.shop.items
				rn.crowns = 400.0
				for i in 5: sh[i].merge({"id": auras[i], "price": 40.0}, true)
				for k in 2:
					for i in sh.size():
						if not Run.isSpawner(sh[i].id) and g.next() < 0.8: Run.shopBuy(rn, i)
					if k == 0: Run.shopReroll(rn)
				if Run.hasSpawner(rn): continue
				tries += 1
				var i: int = sh.find_custom(func(x): return not x.sold and Run.isSpawner(x.id) and x.price <= rn.crowns)
				ok(i >= 0 and Run.shopBuy(rn, i) and Run.leave(rn), "a place for the first unit building (%d places, %s, seed %d)" % [Run.deckSize(rn), who, s])
	D.size = size
	ok(tries > n * 5, "greedy starting shops tried: %d" % tries)

# ---- co-op: each player's own deck, and what comes over the network is checked ----
func _coop() -> void:
	var c := Coop.newCoop(13, ["A", "B"])
	for r in c.runs:
		while not Run.deckFull(r): Run.addToPool(r, units[r.pool.size() % units.size()])
		offer(r)
	var r: Dictionary = c.runs[1]
	var other := JSON.stringify(c.runs[0].pool)
	var was := text(r)
	for bad in [null, 3, [r.pool[0].key], {"new": [0, 0, 0]}, "k999"]: ok(not Coop.act(c, 1, "pick", ["building", 0, bad]) and text(r) == was, "refused: %s" % [bad])
	var key: String = r.pool[0].key
	ok(Coop.act(c, 1, "pick", ["building", 0, key]) and Run.entry(r, key) == null and Run.deckFull(r) and JSON.stringify(c.runs[0].pool) == other, "a swap in your own deck")
	r = c.runs[0]
	r.merge({"phase": "shop", "offer": null, "crowns": 100.0, "shop": {"items": [ware(units[-1])]}}, true)
	was = text(r)
	for bad in [null, 3, ["k1"], "k999"]: ok(not Coop.act(c, 0, "shopBuy", [0, bad]) and text(r) == was, "refused at the market: %s" % [bad])
	ok(Coop.act(c, 0, "shopBuy", [0, r.pool[0].key]) and r.shop.items[0].sold and Run.deckFull(r), "a swap at the market")
	ok(not Coop.act(c, 0, "arrange", [{}]), "nothing to arrange any more")

# ---- a save from the grid inventory: places for the room it bought and for all it holds, once ----
func old_save(s: int, n: int, bought: int, tier: int) -> Dictionary:
	var rn := Run.newRun(s, tier)
	rn.erase("slots")
	rn.bag = {"open": mini(60, 30 + 6 * bought), "first": 30}
	if bought: rn.bag.bought = bought
	if tier >= 2: rn.bag.rubble = [[0, 0], [1, 0], [2, 0], [3, 0], [0, 1], [1, 1], [2, 1], [3, 1]]
	rn.pool = []
	for i in n:
		var b: Dictionary = GD.DEF[units[i % units.size()]]
		rn.pool.append({"key": "k%d" % (i + 1), "id": b.id, "head": i % 2, "faction": b.faction, "element": b.element, "at": [i % 10, i / 10, i % 4]})
	rn.nextKey = n + 1
	rn.phase = "shop"
	rn.crowns = 1000.0
	rn.shop = {"items": [ware(units[-1]), {"kind": "room", "id": "room", "amount": 6.0, "price": 40.0 + 15 * bought, "left": 2, "sold": false}, ware(auras[-1])]}
	return rn

func _old_saves() -> void:
	for tier in [0, 2]:
		var base := int(D.size) - (int(Run.TIERS()[1].slots) if tier else 0)
		for bought in [0, 1, int(D.most), int(D.most) + 2]:
			for n in [1, base, base + 1, base + int(D.most) + 5]:
				for sold in [false, true]:
					var rn := old_save(30, n, bought, tier)
					rn.shop.items[1].sold = sold
					var pool: Array = saved(rn).pool
					for e in pool: e.erase("at")
					rn = saved(rn)
					RunSave.upgradeSave(rn)
					var what := " (%d buildings, room bought %d times, tier %d)" % [n, bought, tier]
					ok(not rn.has("bag") and JSON.stringify(rn.pool) == JSON.stringify(pool), "the same buildings, off the grid" + what)
					ok(int(rn.slots) == maxi(mini(bought, int(D.most)), n - base) and Run.deckSize(rn) >= n, "places for all of it: %d%s" % [rn.slots, what])
					var it: Dictionary = rn.shop.items[1]
					ok(it.kind == "slot" and it.id == "slot" and it.price == Run.slotPrice(rn) and it.sold == (sold or int(rn.slots) >= int(D.most)), "the market's room is a place" + what)
					var had := text(rn)
					RunSave.upgradeSave(rn)
					ok(text(rn) == had, "once" + what)
					rn = saved(rn)
					RunSave.upgradeSave(rn)
					ok(text(rn) == had, "and not again after the next save" + what)
					if not it.sold:
						var size := Run.deckSize(rn)
						ok(Run.shopBuy(rn, 1) and Run.deckSize(rn) == size + 1, "it can be bought" + what)
					var full := Run.deckFull(rn)
					ok(Run.shopBuy(rn, 0, rn.pool[0].key if full else null), "and the run goes on" + what)
	# at every other place a save can be, and one from before the grid
	for phase in ["map", "reward", "loadout", "start-pick"]:
		var rn := old_save(31, 3, 1, 0)
		rn.shop = null
		rn.phase = phase
		if phase == "reward": rn.offer = Run.makeOffer(rn.merged({"slots": 0}), "win")
		rn = saved(rn)
		ok(RunSave.upgradeSave(rn) == (phase == "start-pick") and int(rn.slots) == 1 and not rn.has("bag"), "saved at " + phase)
	var plain := old_save(32, int(D.size) + 2, 0, 0)
	plain.erase("bag")
	for e in plain.pool: e.erase("at")
	plain = saved(plain)
	RunSave.upgradeSave(plain)
	ok(int(plain.slots) == 2 and Run.deckFull(plain), "a save from before the grid")

func _round_trip() -> void:
	var rn := deck(14, -1, 2, 2)
	rn.shop = Run.makeShop(rn)
	ok(Run.shopBuy(rn, rn.shop.items.find_custom(func(x): return x.kind == "slot")), "a place")
	var back := saved(rn)
	ok(text(back) == text(saved(back)) and typeof(back.slots) == TYPE_INT and Run.deckSize(back) == Run.deckSize(rn) and back.pool.size() == rn.pool.size(), "a save keeps the deck")
	var had := text(back)
	ok(not RunSave.upgradeSave(back) and text(back) == had, "and there is nothing to bring up to date")
	for x in [rn, back]: ok(Run.shopBuy(x, 0) and Run.deckFull(x) and not Run.shopBuy(x, 1) and Run.shopBuy(x, 1, x.pool[0].key), "and plays on the same")
	ok(text(saved(rn)) == text(saved(back)), "to the same run")
