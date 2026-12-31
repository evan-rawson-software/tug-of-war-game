# On the simple (OpenGL) renderer no unit may lose its body: it has 256 places for instances with instance uniforms, and one that was
# ever given any keeps its place, whatever it wears later (ink.gd feel()).
#   godot --headless --path . -s godot/tests/places_test.gd
extends "res://godot/tests/test.gd"

const View := preload("res://godot/battle/battle_view.tscn")
const Ink := preload("res://godot/ink/ink.gd")
const BM := preload("res://godot/battle_ui/building_models.gd")
var v
var st: Dictionary

func _initialize() -> void:
	await process_frame
	super()

# does an instance take a place? by its material, or by a number it was handed
func own(m: Material) -> bool:
	while m is ShaderMaterial:
		if "instance uniform" in m.shader.code or m.shader in [Ink.FILL, Ink.LINE, Ink.FOIL]: return true
		m = m.next_pass
	return false
func takes(mi: MeshInstance3D) -> bool:
	return own(mi.material_override) or ["team_col", "elem_col", "fx", "look"].any(func(n): return mi.get_instance_shader_parameter(n) != null)
func taking() -> int: return v.units.recs.values().filter(func(r): return takes(r.mi)).size()
func copies() -> int: return v.units.recs.values().filter(func(r): return r.mi.material_override != r.mi.get_meta("worn")).size()
func pooled() -> int:
	var n := 0
	for k in v.units.kinds.values(): for q in k.pool: if takes(v.units._mesh_of(q)): n += 1
	return n
func draw(sec := 2.0) -> void: for i in roundi(sec * 20): v.draw(0.05)

func run() -> bool:
	var was: bool = Ink.spare; Ink.spare = true
	for id in ["u_fire", "dr_earth", "h_light"]:
		var S := Ink.source(Ink.building_path(id, false))
		ok(not own(Ink.material(S, 0, "Fire", 2, 2, 2.0, Ink.sun_of(S))), id + ": a building takes no place")
	v = View.instantiate(); root.add_child(v); v.auto_draw = false; v.overlay.visible = false
	st = Sim.newBattle(["u_fire", "dr_earth", "h_light"], Sim.rollEnemy(3), {})
	v.show_battle(st)
	var ids := ["u_fire", "dr_earth", "h_light", "b_frost"]
	for i in 260:
		var d: Dictionary = GD.DEF[ids[i % 4]]
		Sim.makeUnit(st, i % 2, d.unit.duplicate(true), 30.0 + i % 40, null, d.faction, d.element, false, float(i % 13) - 6.0)
	draw()
	ok(v.units.recs.size() == 260, "all 260 are on the lane")
	ok(taking() == 0 and pooled() == 0, "nobody takes a place, nor does a spare model (%d, %d)" % [taking(), pooled()])
	ok(copies() == 0, "while nothing happens to them they share their looks' materials")
	for i in 30: st.units[i].frozenT = 5.0
	draw(0.1)
	ok(copies() == 30, "the frozen ones wear copies (%d)" % copies())
	ok(st.units.slice(0, 30).all(func(u): return _all(v.units.recs[u.id].mi, 1.0)), "that are drawn frozen, in every pass")
	ok(st.units.slice(30).all(func(u): return _all(v.units.recs[u.id].mi, 0.0)), "and nobody else is")
	for u in st.units: u.frozenT = 5.0
	draw(0.1)
	ok(taking() == 0 and v.units.recs.values().all(func(r): return _all(r.mi, 1.0)), "all 260 can be frozen at once")
	Ink.set_calm(true)
	ok(v.units.recs.values().all(func(r): return r.mi.material_override.get_shader_parameter("motion") == 0.0), "Calm effects reaches the copies")
	Ink.set_calm(false)
	for u in st.units: u.frozenT = 0.0
	draw(0.1)
	ok(copies() == 0 and Ink._busy.is_empty(), "they hand their copies back")
	for u in st.units: u.frozenT = 5.0
	draw(0.1); v.units.clear()
	ok(Ink._busy.is_empty(), "also when they leave the lane in the middle of it")
	st.units.resize(8); v.show_battle(st); for u in st.units: u.frozenT = 0.0
	draw()
	ok(v.units.recs.values().all(func(r): return _all(r.mi, 0.0)), "and whoever comes next starts clean")
	Ink.spare = was
	v.free()
	await process_frame
	return true

func _all(mi: MeshInstance3D, frozen: float) -> bool:
	var m: ShaderMaterial = mi.material_override
	while m != null:
		var f = m.get_shader_parameter("fx")
		if (f.y if f != null else 0.0) != frozen: return false
		m = m.next_pass
	return true
