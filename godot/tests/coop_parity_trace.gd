# The Godot half of the co-op parity test: the same scripted co-op runs as tests/parity/coop-trace.js, under godot/run/coop.gd.
# Run: godot --headless --path . -s godot/tests/coop_parity_trace.gd -- [first seed] [count] [--show seed step]
extends SceneTree

const Coop := preload("res://godot/run/coop.gd")
const Run := preload("res://godot/run/run.gd")
const GD := preload("res://godot/sim/game_data.gd")
const RT := preload("res://godot/tests/run_parity_trace.gd")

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
	return RT.canon(v)
static func fnv(s: String) -> String:
	return RT.fnv(s)

static func canonCoop(c: Dictionary) -> String:
	var runs = []
	for r in c.runs:
		var x: Dictionary = r.duplicate()
		x.map = "@" if is_same(r.map, c.map) else r.map
		x.tower = "@" if is_same(r.tower, c.tower) else r.tower
		x.visited = "@" if is_same(r.visited, c.visited) else r.visited
		runs.append(x)
	var cc: Dictionary = c.duplicate()
	cc.runs = runs
	cc.map = "@map" # the shared map is hashed at the start and the end of the run
	return canon(cc)

static func _num(v) -> String:
	return "undefined" if v == null else canon(v)

static func canonViews(c: Dictionary) -> String:
	var out = []
	for p in c.n:
		var v = Coop.view(c, p)
		out.append(canon(v.coop) + "|" + str(v.lives) + "|" + ("null" if v.at == null else str(int(v.at))) + "|" + ("null" if v.result == null else str(v.result)) + "|" + ("@" if is_same(v.map, c.map) else "x"))
	return ";".join(out)

static func act(c: Dictionary, p: int, name: String, args: Array, out: Array) -> bool:
	var ok = Coop.act(c, p, name, args)
	out.append("%d:%s=%d" % [p, name, 1 if ok else 0])
	return ok

static func shuffled(r: Lcg, src: Array) -> Array:
	var a = src.duplicate()
	var i = a.size() - 1
	while i > 0:
		var j = ri(r, i + 1)
		var t = a[i]; a[i] = a[j]; a[j] = t
		i -= 1
	return a

static func step(c: Dictionary, r: Lcg, out: Array) -> bool:
	if c.phase == "battle":
		var s = Coop.battleSetup(c)
		out.append("setup " + fnv(canon(s)))
		var st = {"sides": []}   # a made-up battle for the loss rewards to read
		for k in c.n: st.sides.append_array([null, {"placed": Run.node(c.runs[0], c.at).enemy.pool.map(func(id): return {"def": GD.DEF[id], "dmgDone": ri(r, 400)})}])
		var ok = Coop.finishBattle(c, r.next() < 0.66, st)
		out.append("finish=" + ("1" if ok else "0"))
		return ok
	if r.next() < 0.006:
		var pa = 1 + ri(r, c.n - 1)
		if c.away.filter(func(a): return a).size() < 2:
			var ok = Coop.setAway(c, pa, true)
			out.append("%d:away=%d" % [pa, 1 if ok else 0])
			return true
	var here = []
	for q in c.n:
		if not c.away[q]: here.append(q)
	var p: int = here[ri(r, here.size())]
	var run = c.runs[p]
	var o = run.offer
	var x0 = r.next()
	if x0 < 0.03:
		var nm = ["vote", "ready", "unready", "pick", "leave", "shopBuy", "bogus"][ri(r, 7)]
		return act(c, p, nm, [ri(r, 5)], out) or true
	if c.phase == "loadout":
		if c.ready[p] != null and r.next() < 0.15: return act(c, p, "unready", [], out)
		if c.ready[p] != null: return act(c, p, "vote", [0], out) or true
		var keys = shuffled(r, run.pool.map(func(e): return e.key)).slice(0, 6)
		if r.next() < 0.05: keys.append(keys[0])
		return act(c, p, "ready", [keys], out) or true
	if c.phase != "prep" and c.phase != "vote": return false
	var ph = run.phase
	if ph == "reward":
		if o.get("relics") != null and o.relics.size(): return act(c, p, "pick", ["relic", ri(r, o.relics.size())], out)
		var x = r.next()
		if x < 0.15 and act(c, p, "reroll", ["buildings"], out): return true
		if x < 0.2 and act(c, p, "reroll", ["upgrades"], out): return true
		if x < 0.3 and o.canSkip: return act(c, p, "skip", [], out)
		if x < 0.55 and o.upgrades.size() and act(c, p, "pick", ["upgrade", ri(r, o.upgrades.size())], out): return true
		if o.buildings.size() and act(c, p, "pick", ["building", ri(r, o.buildings.size())], out): return true
		return act(c, p, "skip", [], out) if o.canSkip else act(c, p, "pick", ["building", 0], out)
	if ph == "map":
		var nx = Coop.reachable(c)
		if c.votes[p] != null and r.next() < 0.2: return act(c, p, "unvote", [], out)
		return act(c, p, "vote", [nx[ri(r, nx.size())]], out)
	if ph == "start-shop":
		var x = r.next()
		if x < 0.15 and act(c, p, "shopReroll", [], out): return true
		if x < 0.8: return act(c, p, "shopBuy", [ri(r, run.shop.items.size())], out) or true
		return act(c, p, "leave", [], out) or true
	if ph == "shop":
		var x = r.next()
		if x < 0.55: return act(c, p, "shopBuy", [ri(r, run.shop.items.size())], out) or true
		if x < 0.65 and run.pool.size(): return act(c, p, "shopSell", [run.pool[ri(r, run.pool.size())].key], out) or true
		return act(c, p, "leave", [], out)
	if ph == "event":
		var ev = run.event
		for k in 4:
			var key = ev.keys[ri(r, ev.keys.size())]
			var tag = ev.tags[ri(r, ev.tags.size())] if ev.get("tags") != null else null
			if act(c, p, "eventChoose", [{"key": key, "tag": tag}], out): return true
		return act(c, p, "leave", [], out)
	if ph == "camp":
		var x = r.next()
		var u = Run.upgradable(run)
		if x < 0.4 and act(c, p, "campChoose", ["life"], out): return true
		if x < 0.7 and u.size() and act(c, p, "campChoose", ["head", u[ri(r, u.size())]], out): return true
		if x < 0.85: return act(c, p, "campChoose", ["shop"], out)
		return act(c, p, "leave", [], out)
	if ph == "upgrade":
		var u = Run.upgradable(run)
		if u.size() and act(c, p, "upgradeNode", [u[ri(r, u.size())]], out): return true
		return act(c, p, "leave", [], out)
	return false

func _init() -> void:
	GD.ensure()
	var args = OS.get_cmdline_user_args()
	var first = int(args[0]) if args.size() > 0 else 1
	var count = int(args[1]) if args.size() > 1 else 20
	var show = [int(args[3]), int(args[4])] if args.size() > 4 and args[2] == "--show" else []
	for seed_value in range(first, first + count):
		var lines = []
		var n = 2 + seed_value % 3
		var names = ["Ash", " Bryn ", "", "Dov the Very Long Named"].slice(0, n)
		var c = Coop.newCoop(seed_value * 1000003, names)
		var r = Lcg.new(seed_value)
		lines.append("%d map %s" % [seed_value, fnv(canon(c.map))])
		lines.append("%d 0 %d %s %s" % [seed_value, n, fnv(canonCoop(c)), fnv(canonViews(c))])
		var idle = 0
		for k in range(1, 3001):
			if c.phase == "over": break
			var out = []
			var ok = step(c, r, out)
			lines.append("%d %d %s %d %s %s %s" % [seed_value, k, c.phase, 1 if ok else 0, " ".join(out), fnv(canonCoop(c)), fnv(canonViews(c))])
			if show.size() and show[0] == seed_value and show[1] == k: print(canonCoop(c))
			idle = 0 if ok else idle + 1
			if idle > 50: break
		lines.append("%d map %s" % [seed_value, fnv(canon(c.map))])
		lines.append("%d end %s %d-%d battle %d" % [seed_value, str(c.result), c.battles.won, c.battles.lost, c.battle])
		if not show.size(): print("\n".join(lines))
	quit()
