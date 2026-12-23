# The inventory's rules (godot/run/bag.gd): shapes turn, nothing overlaps or leaves the open tiles, buildings are only taken when
# they have a place, and old saves get one.
extends "res://godot/tests/test.gd"

const Bag := preload("res://godot/run/bag.gd")
const Value := preload("res://godot/bots/value_bot.gd")

const T := [[0, 0], [1, 0], [2, 0], [1, 1], [1, 2]]
const SHAPES := [[[0, 0]], [[0, 0], [0, 1]], [[0, 0], [1, 0], [2, 0]], [[0, 0], [0, 1], [1, 1]], [[0, 0], [1, 0], [2, 0], [0, 1], [2, 1]], T,
	[[0, 0], [0, 1], [0, 2], [0, 3], [1, 3]], [[0, 0], [1, 0], [2, 0], [0, 1], [2, 1], [0, 2], [1, 2], [2, 2]], [[0, 0], [1, 0], [2, 0], [3, 0], [4, 0]]]

var r := Value.Rand.new(12345)
var C := {}

func run() -> bool:
	C = Bag.cfg()
	_order()
	var was := GD.BUILDINGS.map(func(b): return b.cells)
	_taking(int(args[0]) if args.size() else 60)
	_start_shop(int(args[1]) if args.size() > 1 else 100)
	for i in was.size(): GD.BUILDINGS[i].cells = was[i]
	_selling()
	_room()
	_never_stuck()
	_smaller_grid()
	return true

func ware(b: Dictionary) -> Dictionary:
	return {"kind": "building", "id": b.id, "price": 10.0, "sold": false}
func random_shapes() -> void:
	for b in GD.BUILDINGS: b.cells = SHAPES[r.pick(SHAPES.size())]

# ---- the order the tiles open in, and shapes turned clockwise ----
func _order() -> void:
	var o := Bag.order()
	var at := {}
	for i in o.size(): at[o[i]] = i
	ok(o.size() == int(C.w * C.h) and at.size() == o.size(), "every tile opens once")
	ok(o.slice(0, Bag.start_open()).all(func(t): return t.x < C.start[0] and t.y < C.start[1]), "the start block opens first")
	for i in range(1, o.size()):
		ok([Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)].any(func(s): return at.get(o[i] + s, 999) < i), "tile %s opens beside an open one" % o[i])
	var t := Bag.shape({"cells": T})
	ok(Bag.shape({"w": 2, "h": 1}) == [Vector2i(0, 0), Vector2i(1, 0)], "w by h")
	ok(Bag.turned(t, 1) == [Vector2i(2, 0), Vector2i(0, 1), Vector2i(1, 1), Vector2i(2, 1), Vector2i(2, 2)], "a T turned clockwise points left")
	ok(Bag.turned(t, 4) == t, "four turns are none")
	ok(Bag.turns(Bag.shape({"w": 1, "h": 1})).size() == 1 and Bag.turns(Bag.shape({"w": 4, "h": 1})).size() == 2 and Bag.turns(t).size() == 4, "turns that differ")

# ---- taking, refusing, moving, selling: random shapes stand in for every building, so this holds whatever the roster looks like ----
func _taking(n: int) -> void:
	var full := 0
	var moved := 0
	var packed := 0
	for s in range(1, n + 1):
		random_shapes()
		var rn := Run.newRun(s)
		rn.phase = "shop"
		rn.crowns = 1e6
		rn.bag.open = Bag.start_open() + r.pick(Bag.total() - Bag.start_open() + 1)
		var wares := GD.BUILDINGS.map(ware)
		for i in range(wares.size() - 1, 0, -1):
			var j := r.pick(i + 1)
			var x = wares[i]; wares[i] = wares[j]; wares[j] = x
		rn.shop = {"items": wares}
		for i in wares.size():
			var at = Bag.spot(rn, wares[i].id)
			var had: int = rn.pool.size()
			var why := Run.buyBlock(rn, i)
			ok((why == "room") == (at == null) and Run.shopBuy(rn, i) == (at != null) and rn.pool.size() == had + int(at != null), "bought only with a place")
			if at == null: full += 1
		ok(Bag.valid(rn, Bag.layout_of(rn)), "whole layout")
		rn = saved(rn)
		# bad layouts change nothing
		var before := JSON.stringify(rn.pool)
		var l := Bag.layout_of(rn)
		var k: String = rn.pool[0].key
		for bad in [null, [0, 0], [-1, 0, 0], [0.5, 0, 0], ["0", 0, 0], [C.w - 1, C.h, 0]]:
			ok(not Run.arrange(rn, l.merged({k: bad}, true)) and JSON.stringify(rn.pool) == before, "bad layout refused: " + str(bad))
		ok(not Run.arrange(rn, null) and not Run.arrange(rn, {}) and JSON.stringify(rn.pool) == before, "no layout refused")
		if rn.pool.size() > 1:
			var other: Dictionary = rn.pool[1]
			var on := Bag.tiles_at(GD.DEF[other.id], l[other.key])
			if Bag.tiles_at(GD.DEF[rn.pool[0].id], l[other.key]).any(func(t): return t in on):
				ok(not Run.arrange(rn, l.merged({k: l[other.key]}, true)), "no two in one place")
		# selling one frees its tiles
		var free := Bag.taken(rn, Bag.layout_of(rn)).size()
		var size := Bag.shape(GD.DEF[rn.pool[0].id]).size()
		if Run.shopSell(rn, k):
			moved += 1
			ok(Bag.taken(rn, Bag.layout_of(rn)).size() == free - size, "a sale frees its tiles")
		# the player's own layout takes a building that has no place as things lie: pack finds one, then the buy sends it
		var left := -1
		for i in rn.shop.items.size():
			if left < 0 and not rn.shop.items[i].sold: left = i
		if left >= 0 and Run.buyBlock(rn, left) == "room":
			var all: Array = rn.pool.map(func(e): return GD.DEF[e.id]) + [GD.DEF[rn.shop.items[left].id]]
			var p = Bag.pack(all, rn.bag.open)
			if p != null:
				packed += 1
				var had: int = rn.pool.size()
				var nl := {"new": p[had]}
				for i in had: nl[rn.pool[i].key] = p[i]
				var on := Bag.tiles_at(all[0], p[0])
				if Bag.tiles_at(all[had], p[0]).any(func(t): return t in on):
					ok(not Run.shopBuy(rn, left, nl.merged({"new": p[0]}, true)) and rn.pool.size() == had, "a layout with an overlap buys nothing")
				ok(Run.shopBuy(rn, left, nl) and rn.pool.size() == had + 1 and Bag.valid(rn, Bag.layout_of(rn)), "bought with the player's layout")
		# a save from before the grid
		var old := saved(rn)
		old.erase("bag")
		for e in old.pool: e.erase("at")
		Run.upgradeSave(old)
		ok(Bag.valid(old, Bag.layout_of(old)) or int(old.bag.open) == Bag.total(), "an old save gets its places")
	ok(full > 0 and moved > 0 and packed > 0, "refused for room %d times, sold %d, rearranged to fit %d" % [full, moved, packed])

# ---- the starting shop: buying auras first, greedily, still leaves room for a first unit whatever the shapes and the reroll bring ----
func _start_shop(n: int) -> void:
	var tries := 0
	for s in range(1, n + 1):
		random_shapes()
		var rn := Run.newRun(5000 + s)
		var sh: Array = rn.shop.items
		rn.crowns = 400.0
		for i in 5:
			var aura: Array = GD.BUILDINGS.filter(func(b): return b.kind == "aura" and not sh.any(func(x): return x.id == b.id))
			if aura.size(): sh[i].id = aura[0].id
			sh[i].price = 40.0
		for g in 2:
			for i in sh.size():
				if not Run.isSpawner(sh[i].id) and r.next() < 0.8: Run.shopBuy(rn, i)
			if g == 0: Run.shopReroll(rn)
			sh = rn.shop.items
		if Run.hasSpawner(rn): continue
		tries += 1
		var i := -1
		for j in sh.size():
			if i < 0 and not sh[j].sold and Run.isSpawner(sh[j].id) and sh[j].price <= rn.crowns: i = j
		ok(i >= 0 and Bag.spot(rn, sh[i].id) != null and Run.shopBuy(rn, i) and Run.canStart(rn), "the first unit has a place")
	ok(tries > n / 4, "greedy starting shops tried: %d" % tries)

# ---- selling: any time between battles, never the last building nor the last unit building ----
func _selling() -> void:
	var rn := Run.newRun(7)
	rn.phase = "shop"
	rn.crowns = 1e6
	rn.shop = {"items": GD.BUILDINGS.map(ware)}
	for i in rn.shop.items.size(): Run.shopBuy(rn, i)
	var out := GD.BUILDINGS.map(func(b): return b.id).filter(func(id): return not rn.pool.any(func(e): return e.id == id))
	rn.shop = null
	rn.phase = "reward"
	rn.offer = {"kind": "win", "buildings": out.slice(0, 3), "upgrades": [], "canSkip": true, "skipValue": 15.0}
	ok(Run.needsRoom(rn) and Run.canSell(rn), "can sell to make room")
	rn.offer.upgrades = rn.pool.map(func(e): return e.key)
	for phase in ["map", "shop", "event", "upgrade", "camp", "reward"]:
		rn.phase = phase
		ok(Run.canSell(rn), "can sell on " + phase)
	for phase in ["start-shop", "loadout", "over"]:
		rn.phase = phase
		ok(not Run.canSell(rn) and not Run.shopSell(rn, rn.pool[0].key), "no selling on " + phase)
	rn.phase = "reward"
	var units: Array = rn.pool.filter(func(e): return Run.isSpawner(e.id))
	for e in units.slice(1): ok(Run.shopSell(rn, e.key) and not e.key in rn.offer.upgrades, "sold, and out of the head starts on offer")
	ok(rn.pool.size() > 1 and not Run.shopSell(rn, units[0].key), "the last unit building stays")
	for e in rn.pool.filter(func(x): return not Run.isSpawner(x.id)): ok(Run.shopSell(rn, e.key), "the others sell")
	ok(rn.pool.size() == 1 and not Run.canSell(rn), "never the last building")

# ---- more room is bought at markets (Evan, 2026-12-22: "Buy it at markets"): a buy opens tiles, costs more each time and stays for
# sale until the whole grid is open ----
func _room() -> void:
	var rn := Run.newRun(9)
	ok(int(rn.bag.open) == Bag.start_open(), "opens at the start block")
	var first: Dictionary = rn.map.floors[0][0]
	first.type = "shop"
	rn.phase = "map"
	rn.shop = null
	ok(Run.travel(rn, first.id) and rn.phase == "shop", "a market")
	var i := 0
	while rn.shop.items[i].kind != "room": i += 1
	var it: Dictionary = rn.shop.items[i]
	rn.crowns = 0.0
	ok(it.amount == C.tiles and it.price == C.price and Run.buyBlock(rn, i) == "crowns" and not Run.shopBuy(rn, i), "room for sale, for crowns")
	rn.crowns = 1e5
	var n := 0
	while int(rn.bag.open) < Bag.total() and n < 99:
		if n and n % int(C.perShop) == 0:
			ok(it.sold and not Run.shopBuy(rn, i), "only %d a market" % int(C.perShop))
			it.sold = false; it.left = int(C.perShop); it.price = Bag.room_price(rn)   # the next market
		var open := int(rn.bag.open)
		var c: float = rn.crowns
		var p: float = it.price
		ok(not it.sold and p == C.price + n * C.priceStep, "price %s" % p)
		ok(Run.shopBuy(rn, i) and rn.crowns == c - p and int(rn.bag.open) == mini(Bag.total(), open + int(C.tiles)), "opened tiles")
		n += 1
	ok(it.sold and Run.buyBlock(rn, i) == "sold" and not Run.shopBuy(rn, i), "nothing left to open")
	Run.leave(rn)
	rn.at = null
	rn.visited = []
	rn.phase = "map"
	rn.map.floors[0][1].type = "shop"
	ok(Run.travel(rn, rn.map.floors[0][1].id) and not rn.shop.items.any(func(x): return x.kind == "room"), "no room for sale once the grid is open")
	var w := Run.newRun(4)
	for k in w.shop.items.size(): Run.shopBuy(w, k)
	Run.leave(w)
	_at_battle(w, "battle")
	var had := int(w.bag.open)
	ok(Run.finishBattle(w, true) and int(w.bag.open) == had, "a win opens no room")

func _at_battle(rn: Dictionary, type: String) -> void:
	var b: Dictionary = rn.map.floors[0].filter(func(x): return x.get("enemy") != null)[0]
	b.type = type
	rn.shop = null
	rn.phase = "loadout"
	rn.at = b.id
	rn.visited.append(b.id)

# ---- never stuck: with a full inventory every kind of reward can still be left ----
func _never_stuck() -> void:
	var stuck := 0
	for s in range(1, 21):
		for kind in ["win", "elite", "midboss", "loss"]:
			var rn := Run.newRun(s)
			rn.crowns = 1e6
			rn.shop.items = GD.BUILDINGS.map(ware)
			for i in rn.shop.items.size(): Run.shopBuy(rn, i)
			_at_battle(rn, kind if kind in ["elite", "midboss"] else "battle")
			ok(Run.finishBattle(rn, kind != "loss") and rn.phase == "reward", "a reward")
			if rn.offer.get("relics") != null and rn.offer.relics.size(): ok(Run.pick(rn, "relic", 0), "the relic needs no room")
			if Run.needsRoom(rn):
				stuck += 1
				ok(Run.canSell(rn), "can sell")
			ok(Run.skip(rn) and rn.phase == "map", "can always skip: " + kind)
	ok(stuck > 20, "full inventories met: %d" % stuck)

# ---- a save from the grid of 8 by 6 with 20 tiles open (until 2026-12-23): nothing moves, and it gets the bigger start on top of
# what it bought ----
func _smaller_grid() -> void:
	var now := C.duplicate()
	C.merge({"w": 8.0, "h": 6.0, "start": [5.0, 4.0]}, true)
	Bag._order = []
	var runs := []
	for bought in 5:
		var rn := Run.newRun(20 + bought, bought % 3)
		rn.bag.merge({"open": 20 + 6 * bought, "bought": bought}, true)
		rn.bag.erase("first")
		rn.phase = "shop"
		rn.crowns = 1e6
		rn.shop = {"items": GD.BUILDINGS.map(ware)}
		for i in rn.shop.items.size(): Run.shopBuy(rn, i)
		runs.append(rn)
	C.merge(now, true)
	Bag._order = []
	for bought in 5:
		var rn := saved(runs[bought])
		var places := func(): return rn.pool.map(func(e): return e.at.map(func(v): return int(v)))
		var were: Array = places.call()
		Run.upgradeSave(rn)
		ok(rn.pool.size() > 3 and int(rn.bag.open) == mini(Bag.total(), Bag.start_open() + 6 * bought) and int(rn.bag.bought) == bought, "an older save gets the bigger start")
		ok(Bag.valid(rn, Bag.layout_of(rn)) and places.call() == were, "and nothing moved")
		var had := JSON.stringify(rn)
		Run.upgradeSave(rn)
		ok(JSON.stringify(rn) == had, "it gets it once")
