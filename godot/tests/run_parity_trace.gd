# The Godot half of the run parity test: the same scripted runs as tests/parity/run-trace.js, under godot/run/run.gd.
# Run: godot --headless --path . -s godot/tests/run_parity_trace.gd -- [first seed] [count] [--show seed step]
extends SceneTree

const Run := preload("res://godot/run/run.gd")
const Bag := preload("res://godot/run/bag.gd")
const GD := preload("res://godot/sim/game_data.gd")
const Rng := preload("res://godot/sim/rng.gd")

class Lcg:
	var a: int
	func _init(seed_value: int) -> void:
		a = (seed_value * 7777) & 0xFFFFFFFF
	func next() -> float:
		a = (a * 1664525 + 1013904223) & 0xFFFFFFFF
		return float(a) / 4294967296.0

static func ri(r: Lcg, n: int) -> int:
	return int(floorf(r.next() * n))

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
		h = Rng.imul(h ^ s.unicode_at(i), 16777619)
	return "%x" % h

static func step(run: Dictionary, r: Lcg, out: Array) -> bool:
	var o = run.offer
	if run.phase == "reward":
		if o.get("relics") != null and o.relics.size(): return Run.pick(run, "relic", ri(r, o.relics.size()))
		var x = r.next()
		if x < 0.15 and Run.reroll(run, "buildings"): return true
		if x < 0.2 and Run.reroll(run, "upgrades"): return true
		if x < 0.3 and o.canSkip: return Run.skip(run)
		if x < 0.55 and o.upgrades.size() and Run.pick(run, "upgrade", ri(r, o.upgrades.size())): return true
		if o.buildings.size() and Run.pick(run, "building", ri(r, o.buildings.size())): return true
		return Run.skip(run) if o.canSkip else Run.pick(run, "building", 0)
	if run.phase == "map":
		if run.pool.size(): # move a building about in the inventory: most tries don't fit
			var l = Bag.layout_of(run)
			var k = run.pool[ri(r, run.pool.size())].key
			var mx = ri(r, 9) - 1
			var my = ri(r, 7) - 1
			l[k] = [mx, my, ri(r, 4)]
			out.append("move " + ("1" if Run.arrange(run, l) else "0"))
		var nx = Run.reachable(run)
		return Run.travel(run, nx[ri(r, nx.size())])
	if run.phase == "loadout":
		var beat = Run.beatArmor({"placed": Run.node(run, run.at).enemy.pool.map(func(id): return {"def": GD.DEF[id], "dmgDone": ri(r, 400)})})   # a made-up battle's losing armor
		out.append("beat " + (beat if beat != null else "null"))
		var keys = []
		for e in run.pool: keys.append(e.key)
		var i = keys.size() - 1
		while i > 0:
			var j = ri(r, i + 1)
			var t = keys[i]; keys[i] = keys[j]; keys[j] = t
			i -= 1
		var s = Run.battleSetup(run, keys.slice(0, 1 + ri(r, keys.size())))
		out.append("setup " + fnv(canon(s)))
		return Run.finishBattle(run, r.next() < 0.62)
	if run.phase == "start-shop":
		var x = r.next()
		if x < 0.15 and Run.shopReroll(run): return true
		if x < 0.2 and Run.leave(run): return true
		for k in 4:
			if Run.shopBuy(run, ri(r, run.shop.items.size())): return true
		for i in run.shop.items.size():
			if Run.shopBuy(run, i): return true
		return Run.leave(run)
	if run.phase == "shop":
		for k in 3: Run.shopBuy(run, ri(r, run.shop.items.size()))
		if r.next() < 0.2 and run.pool.size(): Run.shopSell(run, run.pool[ri(r, run.pool.size())].key)
		return Run.leave(run)
	if run.phase == "event":
		var ev = run.event
		for k in 4:
			var key = ev.keys[ri(r, ev.keys.size())]
			var tag = ev.tags[ri(r, ev.tags.size())] if ev.get("tags") != null else null
			if Run.eventChoose(run, {"key": key, "tag": tag}): return true
		return Run.leave(run)
	if run.phase == "camp":
		var x = r.next()
		var u = Run.upgradable(run)
		if x < 0.33 and Run.campChoose(run, "life"): return true
		if x < 0.66 and u.size() and Run.campChoose(run, "head", u[ri(r, u.size())]): return true
		return Run.campChoose(run, "shop")
	if run.phase == "upgrade":
		var u = Run.upgradable(run)
		if u.size() and Run.upgradeNode(run, u[ri(r, u.size())]): return true
		return Run.leave(run)
	return false

func _init() -> void:
	GD.ensure()
	var args = OS.get_cmdline_user_args()
	var first = int(args[0]) if args.size() > 0 else 1
	var count = int(args[1]) if args.size() > 1 else 20
	var show = [int(args[3]), int(args[4])] if args.size() > 4 and args[2] == "--show" else []
	var lines = []
	for seed_value in range(first, first + count):
		var run = Run.newRun(seed_value * 1000003)
		var r = Lcg.new(seed_value)
		lines.append("%d 0 %s" % [seed_value, fnv(canon(run))])
		for n in range(1, 301):
			if run.phase == "over": break
			var out = []
			var ok = step(run, r, out)
			lines.append("%d %d %s %d %s %s" % [seed_value, n, run.phase, 1 if ok else 0, " ".join(out), fnv(canon(run))])
			if show.size() and show[0] == seed_value and show[1] == n: print(canon(run))
			if not ok and run.phase != "over": break
		lines.append("%d end %s %d-%d" % [seed_value, str(run.result), run.battles.won, run.battles.lost])
	if not show.size(): print("\n".join(lines))
	quit()
