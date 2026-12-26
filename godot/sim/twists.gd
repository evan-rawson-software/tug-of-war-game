# Battle twists: one rule that both sides fight under (Evan, 2026-12-22, from the ideas for the critic's score: "Do all of them
# simultaneously"). Every battle and elite between the mid-run boss and the last boss has one, shown on the run map from the start.
# They are RUN.TWISTS in game_data.json: id, name, text, their numbers (v), and `on`: false leaves one out of new runs.
#
# Any battle can have any of them, one or several: give Sim.newBattle opts.twists = ["fog", "rust"]. A stop's twist is
# node.enemy.modifier, and Run.battleSetup passes it on. What each one does is in sim.gd, where st.twists and side.twists hold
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

# gives the stops of act two their twists. Its own random numbers, so the rest of a seed's run stays as it was. A stop gets the twist
# seen least on the roads that lead to it and on its own floor, so a run meets as many different ones as it can
# from_start: a later loop of an Endless run, where every battle has one, the last boss's too
static func deal(seed_value: int, floors: Array, from_start := false) -> void:
	var ids: Array = GD.RUN.get("TWISTS", []).filter(func(t): return t.get("on", true)).map(func(t): return t.id)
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
