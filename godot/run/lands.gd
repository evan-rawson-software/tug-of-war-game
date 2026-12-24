# Which battlefield a stop of the run is fought on (Evan, 2026-12-23: "implement all 5 of those and have it use different ones in
# various encounters so the battles feel a bit different"). Looks only: the rules never read it.
#
#   painted   a raised stone road through a painted valley        Humans, Beastkin
#   ink       a pale mountain path in ink                         Elves, Undead
#   toybox    a jigsaw road on a desk                             Dwarves, Automata
#   element   a stone bridge over a glowing drop                  Demons, and always the mid-run boss
#   steel     a wet road past a burnt farm                        Orcs, and always the last boss
#
# An enemy is met on its own ground (the lists below), unless that is where the fight before it on the road was: then on its next
# best. No road has the same battlefield twice in a row, the bosses' included, and the stops of one floor differ where they can.
#
# Nothing is saved: at() works it out from the map, so a run, its save, an older save and every player of a co-op team get the same
# one. Run.battleSetup puts it on setup.enemy.land, which battle_view.gd reads.
extends RefCounted

const Rng := preload("res://godot/sim/rng.gd")
const ALL := ["painted", "ink", "toybox", "element", "steel"]
const BOSS := {"midboss": "element", "boss": "steel"}
# a faction's ground, best first
const HOME := {
	"Humans": ["painted", "steel"], "Beastkin": ["painted", "ink"], "Elves": ["ink", "painted"], "Undead": ["ink", "steel"],
	"Dwarves": ["toybox", "element"], "Automata": ["toybox", "steel"], "Demons": ["element", "ink"], "Orcs": ["steel", "painted"],
}

# the battlefield of the stop n of a map
static func at(floors: Array, n: Dictionary) -> String:
	return str(deal(floors).get(int(n.id), "painted"))

# {stop id: battlefield} for every fight of a map
static func deal(floors: Array) -> Dictionary:
	var best := {}
	var least := INF
	for again in 40:      # now and then the roads into one stop come from all the others: dealt again
		var d := _once(floors, again)
		if d[1] < least: least = d[1]; best = d[0]
		if least == 0: break
	return best

# [the battlefields, how many roads have the same one twice in a row]
static func _once(floors: Array, again: int) -> Array:
	var clashes := 0
	var out := {}
	var ahead := _bosses_ahead(floors)
	var before := {}      # stop id -> {battlefield: how lately a road to it was there, 1 for the fight right before}
	for row in floors:
		var here := {}
		for n in row:
			var id := int(n.id)
			var seen: Dictionary = before.get(id, {})
			var land := ""
			if n.get("enemy") != null:
				land = BOSS.get(n.type, "")
				if land == "":
					var r := Rng.new(int(n.enemy.seed) ^ 0x51F0A2D ^ (again * 7919))
					var least := INF
					for l in ALL:
						var cost: float = _far_from_home(n.enemy.factions, l) + r.next() * (1.0 + 0.3 * again)
						var last: float = seen.get(l, 0.0)
						cost += 100.0 if last >= 1.0 or ahead.get(id, {}).has(l) else 3.0 * last
						cost += 1.5 * here.get(l, 0)
						if cost < least: least = cost; land = l
				if seen.get(land, 0.0) >= 1.0 or ahead.get(id, {}).has(land): clashes += 1
				out[id] = land
				here[land] = here.get(land, 0) + 1
			for m in n.next:
				var to: Dictionary = before.get_or_add(int(m), {})
				for l in seen:
					if l != land: to[l] = maxf(to.get(l, 0.0), seen[l] * (0.6 if land != "" else 1.0))
				if land != "": to[land] = 1.0
	return [out, clashes]

static func _far_from_home(factions: Array, land: String) -> float:
	var best := 3.0
	for f in factions:
		var i: int = HOME.get(f, []).find(land)
		if i >= 0: best = minf(best, 2.0 * i)
	return best

# {stop id: {battlefield of a boss that can be the very next fight}}
static func _bosses_ahead(floors: Array) -> Dictionary:
	var out := {}
	var next := {}        # stop id -> the bosses' grounds met from here on before any other fight, this stop's own included
	for f in range(floors.size() - 1, -1, -1):
		for n in floors[f]:
			var lands := {}
			for m in n.next: lands.merge(next.get(int(m), {}))
			out[int(n.id)] = lands
			next[int(n.id)] = lands if n.get("enemy") == null else ({BOSS[n.type]: true} if BOSS.has(n.type) else {})
	return out
