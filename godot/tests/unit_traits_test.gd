# How a unit shows its building's trait on the lane (godot/battle/unit_traits.gd, docs/unit-looks.md): every unit with every trait it can be
# found with wears that part and no other, in the right place and size for its body, on Ink Legend's models and Warband's; the part goes when
# the unit falls, a Shielded unit's bubble with its shield; a squad has one badge; and with Calm effects nothing of it moves.
extends "res://godot/tests/test.gd"

const View := preload("res://godot/battle/battle_view.tscn")
const Traits := preload("res://godot/battle/unit_traits.gd")
const Looks := preload("res://godot/battle/unit_looks.gd")
const L := preload("res://godot/battle/battle_lane.gd")
const Units := preload("res://godot/battle/battle_units.gd")

var view
var st: Dictionary

func run() -> bool:
	ok(Run.TRAITS().map(func(t): return t.id) == Traits.IDS, "a part for every trait")
	for t in Run.TRAITS(): ok(t.gives.keys() == [t.id], t.id + ": the unit carries the trait's own name")
	for id in Traits.IDS:
		var tris := 0
		for s in Traits.mesh(id).get_surface_count():
			var q: Array = Traits.mesh(id).surface_get_arrays(s)
			tris += (q[Mesh.ARRAY_INDEX].size() if q[Mesh.ARRAY_INDEX] != null and q[Mesh.ARRAY_INDEX].size() else q[Mesh.ARRAY_VERTEX].size()) / 3
		ok(tris > 40 and tris < 1000, "%s: %d triangles" % [id, tris])
		if "list" in args: print(id, " ", tris, " triangles")
	view = View.instantiate(); view.auto_draw = false; root.add_child(view)
	await process_frame
	for art in ["ink", "warband"]:
		view.units.clear(); view.units.kinds.clear(); view.units._slug_of.clear(); view.units.art_set = art
		for b in GD.BUILDINGS + GD.COMMANDER_BUILDINGS: _each(b, art)
	_shield()
	_split()
	await _badges()
	view.power.set_calm(true)
	for id in Traits.IDS: if id != "shielded": for m in [Traits.material(id), Traits.material(id).next_pass]: ok(m.get_shader_parameter("motion") == 0.0, id + " holds still with Calm effects")
	view.power.set_calm(false)
	ok(Traits.material("volatile").get_shader_parameter("motion") == 1.0, "and moves without")
	view.queue_free()
	return true

func fresh() -> void:
	st = Sim.newBattle([], Sim.rollEnemy(3), {})
	st.phase = "combat"
	view.state = st; view.units.clear()

# one unit of a building with this trait, on the lane; src: which building
func put(b: Dictionary, t: String, pos := 50.0, src := 0, element = null) -> Object:
	var e := {"id": b.id, "faction": b.faction, "element": b.element if element == null else element}
	if t != "": e.trait = t
	var d: Dictionary = Run.defFor(e)
	if src == 0:
		var h := Sim.Building.new(); h.uid = 100 + st.sides[0].placed.size(); h.def = d; h.level = 1
		st.sides[0].placed.append(h); src = h.uid
	return Sim.makeUnit(st, 0, d.unit, pos, src, b.faction, e.element, false, 0.0)

func frame(dt := 0.05) -> void: view.units.update(st, dt, 1.0, false, dt)
func count(id: String) -> int: return view.units.traits.lots[id].n if view.units.traits.lots.has(id) else 0
func total() -> int:
	var n := 0
	for id in Traits.IDS: n += count(id)
	return n

func _each(b: Dictionary, art: String) -> void:
	if b.get("unit") == null: return
	fresh()
	var plain = put(b, "")
	for i in 10: frame()
	ok(total() == 0 and view.units.recs[plain.id].special == "", "%s without a trait wears none" % b.unit.name)
	var can := Run.traitsFor(b.id)
	ok(can.size() >= 3 or b.get("unique", false), "%s has traits to be found with" % b.id)
	for t in can:
		fresh()
		var who := "%s %s, %s" % [art, b.unit.name, t.id]
		var u = put(b, t.id)
		for i in 10: frame()
		var r = view.units.recs[u.id]
		ok(r.special == t.id and count(t.id) == 1 and total() == 1, who + ": wears its part and no other")
		if count(t.id) != 1: continue
		# where its corners are, round the unit: on the ground or over it, no higher than a little over its head, and about its body
		var F: Traits.Fit = r.kind.trait_fit
		var q: PackedFloat32Array = view.units.traits.lots[t.id].buf
		var xf := Transform3D(Vector3(q[0], q[4], q[8]), Vector3(q[1], q[5], q[9]), Vector3(q[2], q[6], q[10]), Vector3(q[3], q[7], q[11]))
		var a: Array = Traits.mesh(t.id).surface_get_arrays(0)
		var lo := Vector3.ONE * 1e9; var hi := Vector3.ONE * -1e9
		for i in a[Mesh.ARRAY_VERTEX].size():
			var p: Vector3 = a[Mesh.ARRAY_VERTEX][i]
			if a[Mesh.ARRAY_CUSTOM0] != null and a[Mesh.ARRAY_CUSTOM0].size(): p = p * q[15] + Vector3(a[Mesh.ARRAY_CUSTOM0][i * 3], a[Mesh.ARRAY_CUSTOM0][i * 3 + 1], a[Mesh.ARRAY_CUSTOM0][i * 3 + 2]) * Vector3(q[12], q[13], q[14])
			p = xf * p - Vector3(r.x, 0, r.z)
			lo = lo.min(p); hi = hi.max(p)
		ok(lo.is_finite() and hi.is_finite() and (hi - lo).length() > 0.5, who + ": it can be seen")
		ok(lo.y > -0.25, "%s: %.2f under the ground" % [who, -lo.y])
		var body: AABB = r.kind.ink.box if r.kind.ink else view.units._mesh_of(r.node).get_aabb()
		var tall: float = maxf(r.kind.crown, body.end.y) * r.kind.scale
		ok(hi.y < tall + 1.0, "%s: %.2f over its head" % [who, hi.y - tall])
		var out: float = (maxf(body.size.x, body.size.z) * 0.5 + 1.0) * r.kind.scale
		ok(maxf(maxf(-lo.x, hi.x), maxf(-lo.z, hi.z)) < out, "%s: it reaches %.2f out, its body %.2f" % [who, maxf(maxf(-lo.x, hi.x), maxf(-lo.z, hi.z)), out])
		# it falls, and the part goes at once
		u.dead = true; st.units.erase(u)
		for i in 5: frame()
		ok(r.dying > 0.0 and total() == 0, who + ": gone with its unit")
	ok(view.units.get_children().size() < 40, "no nodes pile up")

func _shield() -> void:
	fresh()
	var u = put(GD.DEF.h_earth, "shielded")
	ok(u.shield > 0, "it comes with a shield")
	for i in 10: frame()
	ok(count("shielded") == 1, "a bubble while the shield holds")
	u.shield = 0.0
	for i in 5: frame()
	ok(count("shielded") == 0 and view.units.recs[u.id].special == "shielded", "none once it is spent")
	u.shield = 5.0
	for i in 5: frame()
	ok(count("shielded") == 1, "back with a new shield")

# Splitting: the one that fell swells and is gone, its two copies are hidden in it, hop out to either side and come down small where the rules have them
func _split() -> void:
	for x in [["h_earth", false, false], ["e_frost", false, false], ["h_earth", true, false], ["h_earth", false, true]]:
		var U = view.units
		U.art_set = "ink"; U.kinds.clear(); U._slug_of.clear(); view.power.set_calm(x[2]); view.fx.calm = x[2]; view.fx.clear()
		fresh()
		var who := "%s%s%s" % [x[0], ", a champion" if x[1] else "", ", calm" if x[2] else ""]
		var u = put(GD.DEF[x[0]], "splitting")
		u.champion = x[1]; u.cd = 9.0
		var step := func(dt: float) -> void: st.t += dt; view.draw(dt); for f in st.fx: f.t -= dt
		for i in 12: step.call(0.05)
		var was = U.recs[u.id]; var tall: float = was.node.basis.y.length(); var high: float = was.kind.mid * tall
		Sim.kill(st, u, null, {}); st.units.erase(u)
		var two: Array = st.units.duplicate()
		step.call(0.03); step.call(0.03)
		ok(two.size() == 2 and was.splits and was.node.visible and was.node.basis.y.length() > tall * 0.95, who + ": it swells")
		ok(two.all(func(q): return not U.recs[q.id].node.visible), who + ": and hides the two")
		for i in 3: step.call(0.03)
		ok(not U.recs.has(u.id) and view.fx.pops.n == 1, who + ": it bursts")
		var a = U.recs[two[0].id]; var b = U.recs[two[1].id]; var up := 0.0
		for i in 20: step.call(0.02); up = maxf(up, minf(a.node.position.y - a.lift, b.node.position.y - b.lift))
		ok(up > 1.0 and Vector2(a.x - b.x, a.z - b.z).length() > 1.0, "%s: the two hop out %.1f high, %.1f apart" % [who, up, Vector2(a.x - b.x, a.z - b.z).length()])
		for i in 40: step.call(0.03)
		for r in [a, b]:
			ok(absf(r.x - L.wx(r.u.pos)) < 0.02 and absf(r.z - U.way.z(r.u.pos, r.u.lat)) < 0.02 and r.hop < 0.0, who + ": and end where the rules have them")
			ok(absf(r.node.basis.y.length() / tall - r.part) < 0.02 and r.part >= Units.PIECE.x and r.part <= Units.PIECE.y and U.top_of(r) < U.top_of(was) * 0.95, "%s: small (%.2f)" % [who, r.node.basis.y.length() / tall])
			ok(absf(r.node.position.y + r.kind.mid * r.node.basis.y.length() - (high if r.type == "flyer" else high * r.part)) < 0.05, who + ": a flyer as high as before, the rest on the ground")
			ok(r.look.tier == was.look.tier, who + ": in the look of its building")
	# fifty at once
	fresh(); view.fx.clear(); view.power.set_calm(false); view.fx.calm = false
	var many := []
	for i in 50: many.append(put(GD.DEF.h_earth, "splitting", 40.0 + (i % 10) * 2.0)); many[-1].lat = (i / 10 - 2) * 2.0
	for i in 6: st.t += 0.05; view.draw(0.05)
	for u in many: Sim.kill(st, u, null, {}); st.units.erase(u)
	for i in 5: st.t += 0.05; view.draw(0.05); for f in st.fx: f.t -= 0.05
	ok(st.units.size() == 100 and view.fx.pops.n == 50 and view.fx._glows.size() < 250 and view.fx._puffs.size() < 120, "fifty at once: %d glows, %d puffs" % [view.fx._glows.size(), view.fx._puffs.size()])
	view.fx.clear()

# a squad that stands together has one badge; two squads one each; a unit that has gone far ahead its own; none from far off
func _badges() -> void:
	fresh()
	var a := []
	for i in 3: a.append(put(GD.DEF.h_earth, "thorns", 49.0 + i * 0.6, 0 if i == 0 else a[0].src))
	var draw := func() -> int:
		for i in 6: frame()
		while view.units.recs.values().any(func(r): return r.come != null): frame()   # their badges show once they have landed
		view.camera.centre_on(Vector3.ZERO); view.camera.snap(); view.camera.force_update_transform()
		view.overlay.queue_redraw()
		for i in 2: await process_frame
		return view.overlay._had.size()
	view.camera.zoom = 0.4
	ok(await draw.call() == 1, "one badge for a squad: %d" % view.overlay._had.size())
	var had: Array = view.overlay._had.keys()
	ok(await draw.call() == 1 and view.overlay._had.keys() == had, "the same unit keeps it")
	put(GD.DEF.d_earth, "volatile", 50.0)
	ok(await draw.call() == 2, "another squad has its own")
	a[2].pos += 9.0
	for i in 4: view.units.update(st, 0.05, 1.0, true, 0.05)
	ok(await draw.call() == 3, "one far from its squad too: %d" % view.overlay._had.size())
	# five squads in one heap: once they have slid apart no badge covers another
	view.overlay.badges = true
	var ids := ["h_fire", "o_earth", "e_frost"]
	for i in 3: put(GD.DEF[ids[i]], ["freezing", "volatile", "vampiric"][i], 49.6 + i * 0.4)
	for i in 12: await draw.call()
	var T: Array = view.overlay._tops
	ok(T.size() == 6, "a badge each: %d" % T.size())
	for i in T.size():
		for j in i:
			var w: Vector2 = T[i][1].intersection(T[j][1]).size
			ok(w.x * w.y < 0.2 * T[i][1].get_area(), "%s covers %s by %s of %s" % [T[i][0], T[j][0], w, T[i][1].size])
	for i in 12:
		var u = put(GD.DEF.h_earth, "thorns", 40.0 + (i % 4) * 6.0, a[0].src)
		u.lat = (i / 4 - 1) * 5.0
	view.camera.zoom = 0.6
	ok(await draw.call() == 5, "in a crowd one for each building: %d" % view.overlay._had.size())
	view.overlay.badges = false
	ok(await draw.call() == 0, "none where they are switched off")
	view.overlay.badges = true
