# How a tamed unit shows on the lane (godot/battle/unit_collar.gd, docs/unit-looks.md): every unit of the data gets a collar that fits its own
# model, on Ink Legend's models and Warband's: round its neck and not lost in it, on its body, above its legs, in its side's colours. It is there
# while the unit is tamed and stands, together with any trait's part, grows with a champion, and hangs still with Calm effects.
extends "res://godot/tests/test.gd"

const View := preload("res://godot/battle/battle_view.tscn")
const Traits := preload("res://godot/battle/unit_traits.gd")
const Collar := preload("res://godot/battle/unit_collar.gd")
const Looks := preload("res://godot/battle/unit_looks.gd")
const MARGIN := 0.32              # how much wider than its body a collar may be on each side (metres of the model)
const LOW := ["prow"]             # an engine wears it on the front of its frame, behind the skull there; half its height is its arm and mast

var view
var st: Dictionary

func run() -> bool:
	var tris: int = Collar.mesh().surface_get_arrays(0)[Mesh.ARRAY_VERTEX].size() / 3
	ok(Collar.mesh().get_surface_count() == 1 and tris > 100 and tris <= 600, "%d triangles" % tris)
	if "list" in args: print(tris, " triangles")
	view = View.instantiate(); view.auto_draw = false; root.add_child(view)
	await process_frame
	var all := []
	for b in GD.BUILDINGS + GD.COMMANDER_BUILDINGS + GD.UNIQUE_BUILDINGS: if b.get("unit") != null: all.append([b.unit, b])
	for q in GD.SUMMONS.values(): all.append([q, null])
	for art in ["ink", "warband"]:
		view.units.clear(); view.units.kinds.clear(); view.units._slug_of.clear(); view.units.art_set = art
		for q in all: _each(q[0], q[1], art)
	_sides()
	_grown()
	view.power.set_calm(true)
	for m in [Collar.material(), Collar.material().next_pass]: ok(m.get_shader_parameter("motion") == 0.0, "the bell hangs still with Calm effects")
	view.power.set_calm(false)
	ok(Collar.material().get_shader_parameter("motion") == 1.0, "and swings without")
	_worn()
	view.queue_free()
	return true

func fresh() -> void:
	st = Sim.newBattle([], Sim.rollEnemy(3), {})
	st.phase = "combat"
	view.state = st; view.units.clear()

func put(spec: Dictionary, b, tamed := true, side := 0) -> Object:
	var u = Sim.makeUnit(st, side, spec, 50.0, null, b.faction if b else "Undead", b.element if b else "Shadow", false, 0.0)
	if tamed: Sim.setTraits(u, u.traits.merged({"tamed": 1}, true))
	return u

func frame(dt := 0.05) -> void: view.units.update(st, dt, 1.0, false, dt)
func count() -> int: return view.units.collars.lot.n if view.units.collars.lot else 0
# the first collar drawn: where it lies, and its own numbers
func first() -> Array:
	var q: PackedFloat32Array = view.units.collars.lot.buf
	return [Transform3D(Vector3(q[0], q[4], q[8]), Vector3(q[1], q[5], q[9]), Vector3(q[2], q[6], q[10]), Vector3(q[3], q[7], q[11])), Vector4(q[12], q[13], q[14], q[15])]

func _each(spec: Dictionary, b, art: String) -> void:
	var who := "%s %s" % [art, spec.name]
	fresh()
	var plain = put(spec, b, false)
	for i in 10: frame()
	ok(count() == 0 and not Collar.of(plain), who + ": none on one that isn't tamed")
	fresh()
	var u = put(spec, b)
	for i in 10: frame()
	ok(count() == 1 and Collar.of(u), who + ": a tamed one wears it")
	if count() != 1: return
	var r = view.units.recs[u.id]; var k = r.kind; var F: Collar.Fit = k.collar_fit
	if "list" in args: print("%-28s %-7s half %.2f %.2f band %.2f" % [who, F.how, F.half.x, F.half.y, F.size])
	ok(F.bone >= 0 and F.how != "" and F.seat.is_finite() and F.half.is_finite(), who + ": it has a place")
	ok(F.size >= Collar.LEAST - 1e-6 and F.size <= Collar.MOST + 1e-6, "%s: its band is %.2f high" % [who, F.size * 2])
	# in the model's rest pose: its middle within the body's box, above its legs, no wider than its body and a little, and not smaller than its neck
	var box: AABB = k.ink.box if k.ink else view.units._mesh_of(r.node).get_aabb()
	var x: Transform3D = F.way * r.skel.get_bone_global_rest(F.bone) * F.seat; var c := x.origin
	ok(box.grow(0.05).has_point(c), "%s: its middle is at %s, outside its model" % [who, c])
	var low := maxf(0.0, box.position.y)
	ok(c.y > low + (k.crown - low) * (0.15 if F.how in LOW else 1.0 / 3.0), "%s: too low, %.2f of %.2f" % [who, c.y - low, k.crown - low])
	ok(c.y < k.crown, who + ": too high")
	ok(x.basis.y.y > 0.2 and x.basis.z.z > -0.01, who + ": it sits the right way up, its bell in front or below")
	var B := Looks._bones(view.units._mesh_of(r.node), r.skel)
	var body := 0.0
	for nm in ["chest", "torso", "body", "head"]: if B.has(nm) and B[nm].box != null: body = maxf(body, B[nm].box.size.x * 0.5)
	ok(F.half.x + F.size * 1.2 < body + MARGIN, "%s: it is %.2f wide, its body %.2f" % [who, F.half.x + F.size * 1.2, body])
	if F.how == "neck":
		var nb: AABB = Looks._core(B.neck.v, 0.05)
		ok(F.half.x > nb.size.x * 0.4, "%s: it is %.2f wide inside, its neck %.2f" % [who, F.half.x, nb.size.x * 0.5])
	# with every trait too
	for id in Traits.IDS:
		for t in Traits.IDS: u.traits.erase(t)
		u.traits[id] = 1; u.shield = 5.0 if id == "shielded" else 0.0
		view.units.clear()
		for i in 5: frame()
		ok(count() == 1 and view.units.traits.lots.has(id) and view.units.traits.lots[id].n == 1, "%s: the collar and %s together" % [who, id])
	# it moves with its bone, and goes when the unit falls
	r = view.units.recs[u.id]
	u.dead = true; st.units.erase(u)
	for i in 5: frame()
	ok(r.dying > 0.0 and count() == 0, who + ": gone with its unit")

func _sides() -> void:
	fresh()
	var b: Dictionary = GD.DEF.h_earth
	put(b.unit, b, true, 1)
	for i in 3: frame()
	ok(int(first()[1].w) % 2 == 1, "the right side's colours")
	view.units.recs.values()[0].u.cloaked = true
	frame()
	ok(int(first()[1].w) / 2 % 2 == 1, "see-through on a cloaked unit")
	var red: Vector3 = Collar.material().get_shader_parameter("team")[3]
	view.units.set_safe(true)
	ok(not red.is_equal_approx(Collar.material().get_shader_parameter("team")[3]), "colourblind-safe colours reach it")
	view.units.set_safe(false)
	ok(red.is_equal_approx(Collar.material().get_shader_parameter("team")[3]), "and go again")

func _grown() -> void:
	fresh()
	var b: Dictionary = GD.DEF.h_earth
	var u = put(b.unit, b)
	for i in 20: frame()
	var was: float = first()[0].basis.y.length()
	view.units.clear(); u.champion = true
	for i in 20: frame()
	ok(first()[0].basis.y.length() > was * 1.2, "a champion's is as much bigger as its body")

# the one for pictures
func _worn() -> void:
	var k = view.units.kind("grunt"); var n: Node3D = view.units._make(k)
	root.add_child(n)
	var c := Collar.wear(n.find_child("Skeleton3D", true, false), view.units.neck(k), 1)
	ok(c.visible and c.multimesh.instance_count == 1 and c.is_inside_tree(), "worn by a model on its own")
	n.free()
