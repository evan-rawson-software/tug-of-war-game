# The Godot half of the parity test: the same scripted battles as tests/parity/trace.js, under godot/sim/sim.gd.
# Run: godot --headless --path . -s godot/tests/parity_trace.gd -- [first seed] [count]
extends SceneTree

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
		for z in (2 if b.get("unit") != null else 1): roll.append((int(floorf(r.next() * 17)) - 8) * 5)
		pool.append(Run.defFor({"id": b.id, "faction": b.faction, "element": b.element, "roll": roll}, 2).id)
	var tags: Array = GD.FACTIONS + GD.ELEMENTS
	var player = {"head": {}, "rules": {}, "tagBonus": {}}
	# JavaScript works out the key before the value, so take the random numbers in that order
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

func _init() -> void:
	GD.ensure()
	var args = OS.get_cmdline_user_args()
	var first = int(args[0]) if args.size() > 0 else 1
	var count = int(args[1]) if args.size() > 1 else 20
	var dump = [int(args[3]), int(args[4])] if args.size() > 4 and args[2] == "--dump" else []
	var out = []
	var t0 = Time.get_ticks_msec()
	for seed_value in range(first, first + count):
		var sc = scenario(seed_value)
		var st = Sim.newBattle(sc.pool, Sim.rollEnemy(seed_value), sc.opts)
		while st.phase != "over" and st.round < 40:
			bot(st, sc.r, sc.pool)
			out.append("%d %d b %s" % [seed_value, st.round, fp(st)])
			if dump.size() and dump[0] == seed_value and dump[1] == st.round:
				for s in st.sides:
					var bl = []
					for b in s.placed: bl.append("%s@%d,%d L%d%s" % [b.def.id, b.x, b.y, b.level, b.path if b.path != null else ""])
					print("side ", s.idx, " ", hexOf(s.gold), " ", " ".join(bl))
			Sim.startRound(st)
			var n = 0
			while st.phase == "combat":
				Sim.tick(st, float(GD.CFG.dt))
				n += 1
				if dump.size() and dump[0] == seed_value and dump[1] == st.round and n < 400:
					var ul = []
					for u in st.units: ul.append("%d:%s:%s:%s:%s" % [u.id, hexOf(u.pos), hexOf(u.lat), hexOf(u.hp), hexOf(u.cd)])
					print("t%d %d %s" % [n, st.units.size(), " ".join(ul)])
			out.append("%d %d c %s" % [seed_value, st.round - (0 if st.phase == "over" else 1), fp(st)])
		out.append("%d end %d %s" % [seed_value, st.round, str(st.winner)])
	if not dump.size():
		print("\n".join(out))
	printerr("godot sim: %d battles in %d ms" % [count, Time.get_ticks_msec() - t0])
	quit()
