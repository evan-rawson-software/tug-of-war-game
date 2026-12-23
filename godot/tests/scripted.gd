# Scripted battles for the speed benchmark and the motion test, and short fingerprints of a battle or of any saved state: the same
# seed always gives the same battle, so a fingerprint that changes says the rules play differently.
extends RefCounted

const Sim := preload("res://godot/sim/sim.gd")
const GD := preload("res://godot/sim/game_data.gd")
const Run := preload("res://godot/run/run.gd")
const RULES := ["lattice", "stakes", "pennant", "skyhook", "lone"]

class Lcg:
	var a: int
	func _init(seed_value: int) -> void:
		a = (seed_value * 99991) & 0xFFFFFFFF
	func next() -> float:
		a = (a * 1664525 + 1013904223) & 0xFFFFFFFF
		return float(a) / 4294967296.0

static func scenario(seed_value: int) -> Dictionary:
	var r = Lcg.new(seed_value)
	var ids = []
	for b in GD.BUILDINGS: ids.append(b.id)
	var i = ids.size() - 1
	while i > 0:
		var j = int(floorf(r.next() * (i + 1)))
		var t = ids[i]; ids[i] = ids[j]; ids[j] = t
		i -= 1
	var pool = ids.slice(0, 6)
	for k in 3:
		var b: Dictionary = GD.DEF[pool[k]]
		var roll = []
		for z in 2: roll.append((int(floorf(r.next() * 17)) - 8) * 5)
		pool.append(Run.defFor({"id": b.id, "faction": b.faction, "element": b.element, "roll": roll}, 2).id)
	var tags: Array = GD.FACTIONS + GD.ELEMENTS
	var player = {"head": {}, "rules": {}, "tagBonus": {}}
	var k1 = pool[int(floorf(r.next() * 9))]
	player.head[k1] = floorf(r.next() * 4)
	var k2 = pool[int(floorf(r.next() * 9))]
	player.head[k2] = floorf(r.next() * 5)
	for k in RULES:
		if r.next() < 0.3: player.rules[k] = 1
	var t1 = tags[int(floorf(r.next() * tags.size()))]
	player.tagBonus[t1] = floorf(r.next() * 5)
	var enemyOpts = {"startLevel": 1 + floorf(r.next() * 3), "rules": {}, "tagBonus": {}}
	if r.next() < 0.2: enemyOpts.rules.swarm = 1
	elif r.next() < 0.25: enemyOpts.rules.laststand = 1
	var t2 = tags[int(floorf(r.next() * tags.size()))]
	enemyOpts.tagBonus[t2] = floorf(r.next() * 5)
	var ai = {"delay": 1 + floorf(r.next() * 3), "mistake": floorf(r.next() * 30) / 100}
	return {"r": r, "pool": pool, "opts": {"player": player, "enemy": enemyOpts, "ai": ai}}

static func bot(st: Dictionary, r: Lcg, pool: Array) -> void:
	var side = st.sides[0]
	if st.round > 1 and r.next() < 0.5: Sim.upgradeMine(st, 0)
	if r.next() < 0.15: Sim.upgradeTower(st, 0)
	if Sim.needsElement(side): Sim.chooseElement(st, 0, GD.ELEMENTS[int(floorf(r.next() * 6))])
	for k in 20:
		var id: String = pool[int(floorf(r.next() * pool.size()))]
		var def: Dictionary = GD.DEF[id]
		if side.gold < float(def.cost): continue
		var q = r.next()
		var rot = 1 + int(floorf(q * 10)) if q < 0.3 else 0 # one to three turns
		var done = false
		for y in int(GD.CFG.gridH):
			if done: break
			for x in int(GD.CFG.gridW):
				if Sim.canPlace(side, def, x, y, rot):
					Sim.place(st, 0, id, x, y, rot)
					done = true
					break
	for b in side.placed.duplicate():
		if Sim.needsPath(b, b.level): Sim.choosePath(st, 0, b.uid, "A" if r.next() < 0.5 else "B")
		if r.next() < 0.3: Sim.upgrade(st, 0, b.uid, "A" if r.next() < 0.5 else "B")
	if st.round > 3 and side.placed.size() > 3 and r.next() < 0.1:
		Sim.sell(st, 0, side.placed[int(floorf(r.next() * side.placed.size()))].uid)

static func hexOf(v) -> String:
	return PackedFloat64Array([float(v)]).to_byte_array().hex_encode()

static func fp(st: Dictionary) -> String:
	var h = [0x811c9dc5]
	var add = func(s):
		var t = str(s)
		for i in t.length():
			h[0] = Sim.Rng.imul(h[0] ^ t.unicode_at(i), 16777619)
		h[0] = Sim.Rng.imul(h[0] ^ 124, 16777619)
	add.call(st.round); add.call(st.phase); add.call("-" if st.winner == null else st.winner)
	for s in st.sides:
		add.call(hexOf(s.towerHp)); add.call(hexOf(s.towerMaxHp)); add.call(hexOf(s.gold)); add.call(s.placed.size())
		for b in s.placed:
			add.call(b.def.id); add.call(b.level); add.call(b.path if b.path != null else "-")
	for u in st.units:
		add.call(u.id); add.call(hexOf(u.pos)); add.call(hexOf(u.lat)); add.call(hexOf(u.hp)); add.call(hexOf(u.shield))
	return "%x" % h[0]

# a value as text, the same for the same value: whole numbers without a point, others exactly, keys in order, no empty ones
static func canon(v) -> String:
	if v == null:
		return "null"
	match typeof(v):
		TYPE_BOOL: return "true" if v else "false"
		TYPE_INT: return str(v)
		TYPE_FLOAT:
			if v == floorf(v) and absf(v) < 9e15: return str(int(v))
			return "f" + PackedFloat64Array([v]).to_byte_array().hex_encode()
		TYPE_STRING, TYPE_STRING_NAME: return JSON.stringify(str(v))
		TYPE_ARRAY:
			var parts = []
			for x in v: parts.append(canon(x))
			return "[" + ",".join(parts) + "]"
		TYPE_DICTIONARY:
			var keys = []
			for k in v:
				if v[k] != null: keys.append(str(k))
			keys.sort()
			var parts = []
			for k in keys: parts.append(JSON.stringify(k) + ":" + canon(v[k]))
			return "{" + ",".join(parts) + "}"
	return "?"

static func fnv(s: String) -> String:
	var h = 0x811c9dc5
	for i in s.length():
		h = Sim.Rng.imul(h ^ s.unicode_at(i), 16777619)
	return "%x" % h
