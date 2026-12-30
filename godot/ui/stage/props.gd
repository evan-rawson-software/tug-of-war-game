# What stands at the stops of the run (place.gd). Two kinds: props modelled like the units and buildings (tools/blender/ink/stage_ink.py, one file a
# set in assets/ink/stage), which put() stands in a scene; and shapes of the battlefield's own kit (kit.gd), which dress() builds into the ground.
extends RefCounted

const Ink := preload("res://godot/ink/ink.gd")
const Draw := preload("res://godot/battle/lands/ink/kit.gd")
const DIR := "res://assets/ink/stage/"

# a prop of a set, with its foot at `at`. o: team: whose cloth it wears (0, 1), or cloth: a colour of its own; el: its element; tier: its metal (0 bronze,
# 1 silver, 2 gold)
static func put(parent: Node3D, set_: String, name_: String, at: Vector3, turn := 0.0, size := 1.0, o := {}) -> MeshInstance3D:
	var S := Ink.source(DIR + set_ + ".glb")
	var m := MeshInstance3D.new(); m.name = name_.to_pascal_case()
	m.mesh = Ink.mesh_of(S, name_, func(g): return g == name_)
	var mat := Ink.material(S, int(o.get("team", 0)), o.get("el", "Fire"), int(o.get("tier", 2)), 0, 1.0, Ink.sun_of(S))
	m.material_override = _dyed(mat, o.cloth) if o.has("cloth") else mat
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if o.get("shadow", true) else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	m.position = at; m.rotation.y = turn; m.scale = Vector3.ONE * size
	parent.add_child(m)
	return m

# the same with other cloth: its colour in the light, in shade, and in shadow
static func _dyed(mat: ShaderMaterial, c: Color) -> ShaderMaterial:
	var top: ShaderMaterial = null; var last: ShaderMaterial = null; var q := mat
	while q != null:
		var d: ShaderMaterial = q.duplicate()
		dye(d, c)
		if last != null: last.next_pass = d
		else: top = d
		last = d; q = q.next_pass
	return top

static func dye(m: ShaderMaterial, c: Color) -> void:
	m.set_shader_parameter("team", Vector3(c.r, c.g, c.b))
	for k in [["teamD", 1.08, 0.62], ["teamK", 1.0, 0.27]]: var e := Color.from_hsv(c.h, minf(1.0, c.s * k[1]), c.v * k[2]); m.set_shader_parameter(k[0], Vector3(e.r, e.g, e.b))

# a picture standing in the scene (a relic's, a faction's sign), px: how many metres high; always turned to the camera unless flat
static func picture(parent: Node3D, tex: Texture2D, at: Vector3, high: float, flat := false) -> Sprite3D:
	var p := Sprite3D.new(); p.texture = tex; p.position = at; p.pixel_size = high / maxf(1.0, tex.get_height())
	p.billboard = BaseMaterial3D.BILLBOARD_DISABLED if flat else BaseMaterial3D.BILLBOARD_ENABLED
	p.shaded = false; p.alpha_cut = SpriteBase3D.ALPHA_CUT_OPAQUE_PREPASS; p.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	parent.add_child(p); return p

# ---------- what is built into the ground of each place ----------
static func dress(place: String, field, K: Draw.Ink, B: Draw.Brush, plants: Array, paving: Array) -> void:
	match place:
		"anvil": paving.append([Vector2(-1.0, -1.0), 7.5, 1.0])
		"market": paving.append([Vector2(0.0, -0.5), 9.0, 0.9])
		"spoils": paving.append([Vector2(0.0, 0.0), 6.0, 0.7])
