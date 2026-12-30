# Checks the battlefield and its sections (battle/lands/ink/, docs/battlefields.md): that they are dealt the same for a save and a co-op team
# and fit at every joint, that each of them gets its turn, that none stands where units walk or hides the fight, that a battle goes the same
# way on any battlefield, that it lies under the whole lane in every size of it, and that Ink Legend's colours can undo its light, in the
# battle and on the minimap (ink/ink.gd tone()). And Split Lane's two lanes: a gap between them, ground under every unit, and all of it in view.
extends "res://godot/tests/test.gd"

const Coop := preload("res://godot/run/coop.gd")
const L := preload("res://godot/battle/battle_lane.gd")
const View := preload("res://godot/battle/battle_view.tscn")
const Board := preload("res://godot/battle_ui/base_board.gd")
const Ink := preload("res://godot/ink/ink.gd")
const Deal := preload("res://godot/battle/lands/ink/deal.gd")
const Field := preload("res://godot/battle/lands/ink/field.gd")
const LAYERS := {"far": Deal.Far, "near": Deal.Near, "back": Deal.Back, "path": Deal.Path, "mark": Deal.Marks, "camp": Deal.Camps}

class Warnings extends Logger:
	var n := 0
	func _log_error(_f: String, _file: String, _line: int, _code: String, why: String, _notify: bool, type: int, _bt: Array[ScriptBacktrace]) -> void:
		if type == ERROR_TYPE_WARNING and "Ink Legend" in why: n += 1

func run() -> bool:
	_sections()
	_deals()
	_stops()
	_results()
	await process_frame
	await _built()
	await _field()
	await _two_lanes()
	return true

# what each section says of itself
func _sections() -> void:
	for layer in LAYERS:
		var all: Dictionary = LAYERS[layer].SECTIONS
		for id in all:
			var s: Dictionary = all[id]; var what := "%s %s: " % [layer, id]
			ok(s.len >= 5.0 and s.len <= (50.0 if layer == "back" else 17.0), what + "its length")
			for t in s.get("tags", []): ok(t in Deal.THEMES, what + "a theme nobody knows, %s" % t)
			for e in s.get("ends", ["*", "*"]): ok(e == "*" or Deal.ENDS.has(e), what + "an end nobody knows, %s" % e)
			var last := 0.0
			for q in s.get("edge", []):
				ok(q.size() == 3 and q[0] > last and q[0] < 1.0 and q[1] >= 0.0 and q[1] <= 7.0 and q[2] >= 0.2 and q[2] <= q[1] + 1.5, what + "its edge at %s" % [q])
				last = q[0]
	for t in Deal.THEMES:
		ok(Deal.Marks.SECTIONS.values().any(func(m): return m.tags[0] == t), "a landmark for " + t)
		for layer in ["far", "near", "path"]: ok(LAYERS[layer].SECTIONS.values().filter(func(s): return t in s.get("tags", [])).size() >= 2, "%s sections for %s" % [layer, t])

# every size of the lane: 1 to 4 players
const LANES := [[31.75, 5.95, 1], [34.15, 10.4, 1], [36.25, 14.9, 2], [38.35, 19.3, 3], [38.35, 19.3, 4]]
func _deals() -> void:
	var met := {}; var far := {}; var twice := 0; var all := 0
	for s in 150:
		var lane: Array = LANES[s % LANES.size()]
		var d := Deal.deal(s * 7919 + 1, -1, lane[0], lane[1], lane[2]); var what := "seed %d: " % s
		if s < 40: ok(str(Deal.deal(s * 7919 + 1, -1, lane[0], lane[1], lane[2])) == str(d), what + "dealt again, it is the same")
		met["mark " + d.mark] = true; met["camp " + d.camp] = true
		far[str(d.far.map(func(p): return p.id)) + str(d.near.map(func(p): return p.id))] = true
		for layer in ["far", "near", "path", "back"]:
			var row: Array = d[layer]; var seen := {}
			for i in row.size():
				var p: Dictionary = row[i]
				met["%s %s" % [p.layer, p.id]] = true
				var len_: float = LAYERS[p.layer].SECTIONS[p.id].len
				ok(p.id == "bare" or absf(log((p.x1 - p.x0) / len_)) < 0.36, what + "%s %s is stretched too far (%.1f for %.1f)" % [layer, p.id, p.x1 - p.x0, len_])
				if i and layer != "path": ok(row[i - 1].id != p.id or row[i - 1].x1 < p.x0 - 1.0, what + "%s beside itself" % p.id)
				if layer in ["far", "near"]: all += 1; twice += int(seen.has(p.id))
				seen[p.id] = true
		for side in [-1, 1]:
			var x := -1e9
			for q in d.prof[side]: ok(q[0] > x, what + "the edge goes back on itself"); x = q[0]
			ok(d.prof[side][0][0] <= -lane[0] - 20.0 and x >= lane[0] + 20.0, what + "the edge runs past both towers")
			# the ends that meet
			var row: Array = d["far" if side < 0 else "near"]
			for i in range(1, row.size()):
				var a: Dictionary = row[i - 1]; var b: Dictionary = row[i]
				if absf(a.x1 - b.x0) > 0.01: continue
				var ea := _end(a, 1); var eb := _end(b, 0)
				ok(ea == eb or ea == "*" or eb == "*", what + "%s and %s don't fit" % [a.id, b.id])
	# The Outpost's: its lookout has a bare shelf of its own in the middle, wide enough for it, and the landmark beside that
	for s in 60:
		var lane: Array = LANES[s % LANES.size()]; var hl: float = lane[0] * (1.0 if s % 2 else 1.4)
		var d := Deal.deal(s * 7919 + 1, -1, hl, lane[1], lane[2], true); var what := "outpost, seed %d: " % s
		var at: Array = d.far.filter(func(p): return p.x0 < 4.0 and p.x1 > -4.0)
		ok(at.size() == 1 and at[0].id == "lookout" and d.far.filter(func(p): return p.layer == "mark").size() == 1, what + str(at))
		for i in range(1, d.far.size()): ok(d.far[i].x0 > d.far[i - 1].x1 - 0.01, what + "%s runs into %s" % [d.far[i - 1].id, d.far[i].id])
		for q in d.prof[-1]: if absf(q[0]) < 3.2: ok(q[1] >= 3.9, what + "no rock under the lookout")
	ok(far.size() == 150, "150 battles, %d battlefields" % far.size())
	ok(twice <= all * 0.05, "sections that come twice in a battlefield: %d of %d" % [twice, all])
	for layer in LAYERS: for id in LAYERS[layer].SECTIONS: ok(met.has("%s %s" % [layer, id]), "%s %s never comes" % [layer, id])

func _end(p: Dictionary, i: int) -> String:
	var e: Array = LAYERS[p.layer].SECTIONS[p.id].get("ends", ["*", "*"])
	return e[1 - i] if p.mir else e[i]

func _next_fights(r: Dictionary, n: Dictionary) -> Array:
	var out := []
	for id in n.next:
		var m = Run.node(r, id)
		if Run.isFight(m): out.append(m)
		else: out += _next_fights(r, m)
	return out

# the stops of a run
func _stops() -> void:
	for s in 60:
		var r := Run.newRun(4000 + s)
		var mark := func(n) -> String: return Deal._landmark(Run.groundOf(r, n), Callable())
		for row in r.map.floors:
			for n in row:
				if not Run.isFight(n): continue
				for m in _next_fights(r, n): ok(mark.call(m) != mark.call(n), "seed %d: never the same landmark twice in a row" % (4000 + s))
		var again: Dictionary = r.duplicate(); again.map = JSON.parse_string(JSON.stringify(r.map))
		for n in r.map.floors[2]: ok(Run.groundOf(again, n) == Run.groundOf(r, n), "a loaded run has the same battlefields")
	var one := Run.newRun(31)
	for id in GD.BUILDINGS.slice(0, 3).map(func(b): return b.id): Run.addToPool(one, id)
	var first: Dictionary = one.map.floors[0][0]
	one.phase = "loadout"; one.at = first.id
	ok(Run.battleSetup(one, one.pool.map(func(p): return p.key)).enemy.ground == Run.groundOf(one, first), "the battle is told its battlefield")
	var c := Coop.newCoop(77, ["Ann", "Bo"])
	for q in c.runs: ok(Run.groundOf(q, q.map.floors[1][0]) == Run.groundOf(c.runs[0], c.runs[0].map.floors[1][0]), "a team has the same ones")

# the battlefield is drawn, never played: the same battle to the last unit
func _results() -> void:
	var prints := {}
	for g in [-1, 0, 77, 12345]:
		var en: Dictionary = Sim.rollEnemy(5)
		if g >= 0: en.ground = g
		var st: Dictionary = Sim.newBattle(["h_fire", "h_earth", "o_earth"], en, {})
		for q in 3:
			st.sides[0].gold = 5000.0
			for b in ["h_fire", "o_earth"]:
				for y in 8: for x in 8:
					if Sim.canPlace(st.sides[0], GD.DEF[b], x, y, 0): Sim.place(st, 0, b, x, y, 0)
			Sim.startRound(st)
			for k in 500:
				if st.phase == "combat": Sim.tick(st, L.DT)
		prints["%s %s %d %d" % [st.sides[0].towerHp, st.sides[1].towerHp, st.nextUnit, st.tickN]] = true
	ok(prints.size() == 1, "the same battle on every battlefield (%s)" % [prints.keys()])

# every section as it is built: what it weighs, and that nothing solid stands on the walking ground or, on the near side, between it and the camera
func _built() -> void:
	var f = Field.new(); root.add_child(f)
	await process_frame
	f.set_lane(7.0, 36.75)
	for layer in LAYERS:
		if layer == "path" or layer == "back": continue
		for id in LAYERS[layer].SECTIONS:
			if layer == "camp": Deal.force = {"camp": id}
			elif layer == "mark": Deal.force = {"mark": id}
			else: Deal.force = {layer: [id]}
			var tries := 0
			for sd in [3, 4, 5, 6, 7, 8]:
				f._dealt_seed = sd; f._deal()
				var list: Array = f._d.far + f._d.near + [{"layer": "camp", "id": f._d.camp, "x0": f.half_len() + 2.0, "x1": f.half_len() + 15.0, "mir": false, "seed": 5}]
				for p in list.filter(func(q): return q.layer == layer and q.id == id):
					tries += 1
					var K = f.Draw.Ink.new(f.Kit.rng(1)); var F = f.Draw.Ink.new(f.Kit.rng(1)); var B = f.Draw.Brush.new(f.Kit.rng(1)); var plants := []
					f._section(p, K, F, B, plants, [], [])
					var what := "%s %s, seed %d: " % [layer, id, sd]
					ok(K.v.size() / 3 <= (2800 if layer in ["mark", "camp"] else 1100), what + "%d triangles" % (K.v.size() / 3))
					ok(plants.size() <= 9, what + "%d plants" % plants.size())
					var on := 0; var over := 0
					for v in K.v:
						if v.y > 0.25 and v.y < 3.0 and absf(v.x) < f.half_len() - 1.0 and absf(v.z) < f.half_wide(): on += 1
						if layer == "near" and v.y > 1.6: over += 1
					ok(on == 0, what + "it stands where units walk")
					ok(over == 0, what + "it stands before the fight")
					for q in plants: if layer == "near": ok(q[1].origin.y + f.Plants.KINDS[q[0]].high * q[1].basis.y.length() < 1.6 + 0.9 * maxf(0.0, q[1].origin.z - f.brink(q[1].origin.x, 1)), what + "a %s hides the fight" % q[0])
			ok(tries > 0, "%s %s could be built" % [layer, id])
	Deal.force = {}
	f.queue_free(); await process_frame

func _field() -> void:
	var v = View.instantiate(); root.add_child(v)
	v.auto_draw = false
	v.set_base_box(Board.world_box())
	var counts := []; var looks := {}
	for players in [1, 4, 3, 2, 1, 4, 3, 2, 1]:
		var en: Dictionary = Sim.rollEnemy(11 + players); en.ground = 640 + counts.size()
		var o := {"twists": ["scorch", "fog"] if players == 2 else []}
		if players > 1: o.coop = range(players - 1).map(func(i): return {"ids": ["o_fire", "u_earth"], "enemy": Sim.rollEnemy(31 + i), "player": {}, "foe": {}})
		var st: Dictionary = Sim.newBattle(["h_fire", "o_earth"], en, o)
		if players == 3: st.strips = 3
		v.show_battle(st)
		var what := "%d players: " % players
		var f = v.field
		looks[f._d.mark] = true
		_tones(v, what)
		var x1: float = L.foe_x(st.laneLen)
		ok(f.towers[0].global_position.is_equal_approx(Vector3(L.TOWER_X[0], 0, 0)) and f.towers[1].global_position.is_equal_approx(Vector3(x1, 0, 0)), what + "the towers stand at the ends of the lane")
		for side in [-1, 1]:
			var least := INF; var most := 0.0
			for k in 201:
				var x := lerpf(L.TOWER_X[0], x1, k / 200.0); var e: float = f.reach(x, side)
				ok(e >= L.wz(st.laneHalf) + 0.5, what + "the rock is as wide as the lane at %.0f" % x)
				ok(f.rim(x - f.mid(), side) <= e and f.rim(x - f.mid(), side) >= L.wz(st.laneHalf) - 1.0, what + "the path's rim at %.0f" % x)
				least = minf(least, e); most = maxf(most, e)
			ok(most - least > 1.8, what + "the lane's edge isn't straight (%.1f)" % (most - least))
		ok(f.road.get_parent() != null and f.road.mesh != null and f.road in f.map_parts(), what + "there is a road, and the minimap has it")
		var box: AABB = f.road.global_transform * f.road.get_aabb()
		ok(box.position.x <= L.TOWER_X[0] and box.end.x >= x1, what + "it runs from tower to tower")
		for i in 3: v.draw(0.05)
		f.set_teams(["#2f7fd8", "#e39400"]); f.set_teams(["#3d6fd6", "#cc4538"])
		v.set_access(players == 4, false)
		await process_frame; await process_frame
		if players == 1: counts.append([v.find_children("*", "", true, false).size(), Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT)])
	ok(looks.size() >= 3, "another battle, another landmark (%s)" % [looks.keys()])
	ok(counts[1][0] <= counts[0][0] * 1.3 and counts[2][0] <= counts[1][0] * 1.3 and counts[2][1] <= counts[1][1], "laid again and again, nothing piles up (%s)" % [counts])
	v.queue_free(); await process_frame

# Split Lane: the lanes part at one tower and meet at the other, with nothing between them, for 1 to 4 players. Only Split Lane has that
func _two_lanes() -> void:
	var v = View.instantiate(); root.add_child(v)
	v.auto_draw = false
	v.set_base_box(Board.world_box())
	for players in [1, 2, 3, 4]: await _split(v, players, false)
	for players in [2, 3, 4]: await _split(v, players, true)
	v.show_battle(Sim.newBattle(["h_fire", "o_earth"], Sim.rollEnemy(5), {}))
	ok(v.way.gap == 0.0 and v.field.apart(0.0) == 0.0 and v.way.z(50.0, -3.0) == L.wz(-3.0) and v.camera.way.gap == 0.0, "the next battle has one lane again")
	v.queue_free(); await process_frame

# Split Lane's two lanes, or The Sundered Field's one for each player
func _split(v, players: int, sunder: bool) -> void:
	var walk := float(GD.COOP_CFG.chasmHalf)
	var o := {"sunder": true} if sunder else {"twists": ["riven"]}
	if players > 1: o.coop = range(players - 1).map(func(i): return {"ids": ["o_fire", "u_earth"], "enemy": Sim.rollEnemy(31 + i), "player": {}, "foe": {}})
	var en: Dictionary = Sim.rollEnemy(3 + players); en.ground = 128 + players
	var st: Dictionary = Sim.newBattle(["h_fire", "o_earth"], en, o)
	v.show_battle(st)
	v.camera.snap()
	var what := "%s, %d players: " % ["The Sundered Field" if sunder else "Split Lane", players]
	var f = v.field; var w = v.way; var x0: float = L.TOWER_X[0]; var x1: float = L.foe_x(st.laneLen); var n: int = st.strips
	ok(w.lanes == (players if sunder else 2) and w.gap > 2.0, what + "a lane for every strip, with gaps between")
	ok(f.whose.size() == (players if sunder else 0), what + "each player's in their colour")
	for k in n: ok(w.lane(Sim.stripMid(st, k)) == k and w.lane(Sim.inStrip(st, k, -99.0)) == k and w.lane(Sim.inStrip(st, k, 99.0)) == k, what + "the drawing's lanes are the rules' strips")
	for g in n - 1:
		for side in [-1, 1]:
			for x in [x0, x1]: ok(f.hole(x - f.mid(), side, g) == 0.0, what + "one piece of ground at each tower")
			var lat := Sim.inStrip(st, g if side < 0 else g + 1, -99.0 * side)
			for j in 201:
				var pos: float = st.laneLen * j / 200.0; var x := L.wx(pos)
				if x < x0 or x > x1: continue
				var off: float = (w.z(pos, lat) - w.seam(g, x)) * side      # from the gap's middle to the nearest units
				ok(f.lip(x - f.mid(), side, g) <= off + 0.45 and f.hole(x - f.mid(), side, g) <= off - 0.3, what + "ground under the units beside gap %d at %.0f" % [g, x])
			ok(f.hole(0.0, side, g) > w.gap * 0.55, what + "open space halfway (%.1f)" % f.hole(0.0, side, g))
	for side in [-1, 1]:
		for j in 201:
			var pos: float = st.laneLen * j / 200.0; var x := L.wx(pos)
			if x >= x0 and x <= x1: ok(f.reach(x, side) >= absf(w.z(pos, side * st.laneHalf)) + 0.5, what + "and at the outer edge at %.0f" % x)
	# a unit walks in its own lane, in even steps
	for k in n:
		for lat in [Sim.inStrip(st, k, -99.0), Sim.inStrip(st, k, 99.0)]:
			var last: Vector3 = w.at(0.0, lat)
			for j in range(1, int(st.laneLen * 4)):
				var at: Vector3 = w.at(j * 0.25, lat)
				var between: bool = (k == 0 or at.z > w.seam(k - 1, at.x)) and (k == n - 1 or at.z < w.seam(k, at.x))
				ok(between and last.distance_to(at) < 0.25 * L.SX * 1.25, what + "an even walk at %.1f" % (j * 0.25))
				last = at
	for p in v.camera._battle_points(): ok(Rect2(0, 0, 1, 1).has_point(v.camera.battle_point(p)), what + "the camera shows every lane (%s)" % p)
	# units and their marks are drawn on their lanes
	for k in n: Sim.makeUnit(st, 0, GD.DEF.h_fire.unit, st.laneLen / 2.0, 0, "Humans", "Fire", false, Sim.stripMid(st, k), k)
	v.draw(0.05)
	for r in v.units.recs.values():
		var k: int = r.u.strip
		ok((k == 0 or r.z > w.seam(k - 1, r.x) + w.gap) and (k == n - 1 or r.z < w.seam(k, r.x) - w.gap), what + "a unit halfway stands on its lane (%.1f)" % r.z)
	await process_frame

# its picture's tone curve is one the ink shaders can undo, and the one they were last told of
func _tones(v, what: String) -> void:
	var said := Warnings.new(); OS.add_logger(said)
	var map: Environment = Environment.new(); map.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	v.field.map_light(map)
	var t := Ink.tone_of(v.env); var m := Ink.tone_of(map)
	OS.remove_logger(said)
	ok(said.n == 0, what + "a tone curve Ink Legend's colours can't undo")
	for q in [t, m]: ok(q.is_finite() and q.x > 0.0 and q.z > 0.0 and q.w > 0.0 and (q.y == 0.0 or q.y >= 1.0), what + "an odd curve, %s" % q)
	ok(Ink._tone[0] == t, what + "the ink shaders still undo another picture's curve")
