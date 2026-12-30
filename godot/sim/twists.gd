# Battle twists: one rule that both sides fight under (Evan, 2026-12-22, from the ideas for the critic's score: "Do all of them
# simultaneously"). Every battle and elite between the mid-run boss and the last boss has one, two on the tier Wild Lands, shown on the run map from the start.
# They are RUN.TWISTS in game_data.json: id, name, text, their numbers (v), and `on`: false leaves one out of new runs. Those marked `elite` are the
# elites' own (dealElites).
#
# Any battle can have any of them, one or several: give Sim.newBattle opts.twists = ["fog", "rust"]. A stop's twist is
# node.enemy.modifier, the second one node.enemy.second (Run.twists), and Run.battleSetup passes them on. What each one does is in sim.gd, where st.twists and side.twists hold
# {id: its numbers}; look for `twists.`.
extends RefCounted

const GD := preload("res://godot/sim/game_data.gd")
const Rng := preload("res://godot/sim/rng.gd")

static func info(id) -> Variant:
	for t in GD.RUN.get("TWISTS", []):
		if t.id == id: return t
	return null

# {id: its numbers} for a battle; an id that has left the game is dropped. The Ley Line's row comes from the enemy's seed, with random
# numbers of its own: a run, its save and every player of a co-op battle get the same one
static func rules(ids: Array, seed_value = 0) -> Dictionary:
	var out := {}
	for id in ids:
		var t = info(id)
		if t == null: continue
		out[id] = t.get("v", {})
		if id == "ley" and not out.ley.has("row"):
			var rows: Array = out.ley.rows
			out.ley = out.ley.merged({"row": int(rows[int(Rng.new(int(seed_value) ^ 0x1E711E).next() * rows.size())])})
	return out

# ---------- an elite's own twist ----------
# Every elite is fought under one of these, in place of the twist its stop would have (Evan, 2026-12-30: "Give one of the new mechanics to each elite
# fight"). They are the RUN.TWISTS marked `elite`: a new one needs only its entry there, and no other battle is dealt it. `on` false leaves it out;
# with none on, elites have the twist of their stop, as before.
# The run's seed shuffles them once, and an elite gets the next one: none comes again until every other one has been met.
static func pool(elite: bool) -> Array:
	return GD.RUN.get("TWISTS", []).filter(func(t): return t.get("on", true) and t.get("elite", false) == elite).map(func(t): return t.id)

static func isElite(id) -> bool:
	var t = info(id)
	return t != null and t.get("elite", false)

# the next elite's, or null when there are none. met: the ones this run has had or has on its map, in any order
static func nextElite(seed_value: int, met: Array) -> Variant:
	var r := Rng.new(seed_value ^ 0x2F6E2B1D)
	var best = null
	var least := INF
	for id in pool(true):
		var cost: float = met.count(id) + r.next() * 0.5
		if cost < least:
			least = cost; best = id
	return best

# gives a new map's elites theirs, floor by floor. met: those of an Endless run's earlier maps
static func dealElites(seed_value: int, floors: Array, met: Array) -> void:
	var had := met.duplicate()
	for row in floors:
		for n in row:
			if n.type != "elite": continue
			var id = nextElite(seed_value, had)
			if id == null: return
			n.enemy.modifier = id
			had.append(id)

# gives the stops of act two their twists. Its own random numbers, so the rest of a seed's run stays as it was. A stop gets the twist
# seen least on the roads that lead to it and on its own floor, so a run meets as many different ones as it can
# from_start: a later loop of an Endless run, where every battle has one, the last boss's too
static func deal(seed_value: int, floors: Array, from_start := false) -> void:
	var ids := pool(false)
	if ids.is_empty(): return
	var r := Rng.new(seed_value ^ 0x7A3D19C5)
	var before := {}   # stop id -> {twist: how near the last one on a road to it was, 1 for the stop right before}
	var used := {}
	var act := 2 if from_start else 1
	for row in floors:
		var here := {}
		for n in row:
			if act == 2 and (n.type in ["battle", "elite"] or from_start and n.type == "boss"):
				var seen: Dictionary = before.get(int(n.id), {})
				var best = null
				var least := INF
				for id in ids:
					var cost: float = 20.0 * here.get(id, 0) + 10.0 * seen.get(id, 0.0) + used.get(id, 0) + r.next()
					if cost < least:
						least = cost; best = id
				n.enemy.modifier = best
				here[best] = here.get(best, 0) + 1
				used[best] = used.get(best, 0) + 1
			for m in n.next:
				var to: Dictionary = before.get_or_add(int(m), {})
				for id in before.get(int(n.id), {}): to[id] = maxf(to.get(id, 0.0), before[int(n.id)][id] * 0.8)
				if n.get("enemy") != null and n.enemy.modifier != null: to[n.enemy.modifier] = 1.0
		if row[0].type == "midboss": act = 2
	_second(seed_value, floors, ids)

# two that never share a battle: both say which tiles open first
const APART := ["tight", "ley"]
# the tier Wild Lands: a second twist for every stop that was dealt one, kept on every map (Run.twists says when it counts). Other random
# numbers again, so the first ones stay as they were. It is one the run hasn't had yet while there are any
static func _second(seed_value: int, floors: Array, ids: Array) -> void:
	var r := Rng.new(seed_value ^ 0x3C6EF372)
	var used := {}
	var had := {}   # stop id -> the twists of the stops right before it
	for row in floors:
		for n in row:
			if n.get("enemy") != null and ids.has(n.enemy.modifier): used[n.enemy.modifier] = used.get(n.enemy.modifier, 0) + 1
	for f in floors.size():
		var here: Array = floors[f].filter(func(n): return n.get("enemy") != null).map(func(n): return n.enemy.modifier)
		for n in floors[f]:
			if n.get("enemy") == null or not ids.has(n.enemy.modifier): continue
			var near: Array = here + had.get(int(n.id), [])
			if f + 1 < floors.size(): near += floors[f + 1].filter(func(m): return n.next.any(func(x): return int(x) == int(m.id)) and m.get("enemy") != null).map(func(m): return m.enemy.modifier)
			var best = null
			var least := INF
			for id in ids:
				if id == n.enemy.modifier or id in APART and n.enemy.modifier in APART: continue
				var cost: float = 20.0 * near.count(id) + 10.0 * used.get(id, 0) + r.next()
				if cost < least:
					least = cost; best = id
			if best == null: continue
			n.enemy.second = best
			here.append(best)
			used[best] = used.get(best, 0) + 1
			for m in n.next: had.get_or_add(int(m), []).append(best)
