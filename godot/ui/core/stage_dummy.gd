# The practice dummy on the unit stage (unit_stage_rig.gd): a straw body and head on a post, a wooden crossbar and a painted
# ring on its chest (in Ink Legend a straw man with a pot on his head). It is drawn by the battle's own unit code as one more kind of unit (battle_units.gd Kind), so it flinches,
# flashes, freezes, burns, shows its health and falls over as a unit on the lane does.
extends RefCounted

const Units := preload("res://godot/battle/battle_units.gd")
const BKit := preload("res://godot/battle/battle_kit.gd")
const NAME := "Practice Dummy"
const SLUG := "practice_dummy"

const Ink := preload("res://godot/ink/ink.gd")

static var _scene: PackedScene
static var _ink_scene: PackedScene      # Ink Legend's: a model (tools/blender/ink/stage_common.py), moved by the same clips
static var _ink: Ink.Source
static var _mats: Array = []

# the unit a battle makes of it: it stands where it is put and never strikes
static func spec(hp: float) -> Dictionary:
	return {"name": NAME, "n": 1, "hp": hp, "dmg": 0.0, "ivl": 1.0, "rng": 0.1, "spd": 0.0, "kind": "melee", "dt": "Slashing", "at": "Medium", "rad": 0.8, "traits": {}}

static func teach(units: Units) -> void:
	if units.kinds.has(SLUG): return
	if _scene == null: _make()
	var k := Units.Kind.new()
	k.slug = SLUG; k.scene = _scene; k.mats = _mats; k.art = units.art_set
	if units.art_set == "ink":
		if _ink_scene == null: _make_ink()
		k.scene = _ink_scene; k.ink = _ink; k.mats = []
	k.die_len = 0.7; k.top = 2.1; k.scale = 1.0
	units._slug_of[NAME] = SLUG
	units.kinds[SLUG] = k

static func _make() -> void:
	var K := BKit.new(5)
	K.add(BKit.cyl(0.07, 0.09, 1.0, 6), "#6a4428", "wood", Vector3(0, 0.45, 0))
	K.add(BKit.cyl(0.33, 0.27, 0.85, 9), "#dcb65e", "wood", Vector3(0, 1.15, 0))
	K.add(BKit.cyl(0.35, 0.35, 0.07, 9), "#8a5a30", "wood", Vector3(0, 0.93, 0))
	K.add(BKit.cyl(0.35, 0.35, 0.07, 9), "#8a5a30", "wood", Vector3(0, 1.4, 0))
	K.add(BKit.ball(0.24, 9, 7), "#e6c778", "cloth", Vector3(0, 1.8, 0))
	K.add(BKit.cyl(0.055, 0.055, 1.3, 6), "#6a4428", "wood", Vector3(0, 1.36, 0), Vector3(0, 0, PI / 2))
	for sx in [-1, 1]: K.add(BKit.ball(0.12, 7, 5), "#dcb65e", "cloth", Vector3(sx * 0.62, 1.36, 0))
	for z in [-1, 1]:      # a ring to aim at on both sides, so one shows from wherever it is seen
		for q in [[0.2, 0.05, "#c03a2c"], [0.13, 0.07, "#f3e6c8"], [0.06, 0.09, "#c03a2c"]]:
			K.add(BKit.cyl(q[0], q[0], q[1], 12), q[2], "cloth", Vector3(0, 1.16, z * 0.31), Vector3(PI / 2, 0, 0))
	K.add(BKit.box(0.9, 0.09, 0.14), "#6a4428", "wood", Vector3(0, 0.05, 0))
	K.add(BKit.box(0.14, 0.09, 0.9), "#6a4428", "wood", Vector3(0, 0.05, 0))
	var mesh: ArrayMesh = K.bake()
	# the units' own paint, so what a battle shows on a unit shows on it
	for s in mesh.get_surface_count():
		var from: ShaderMaterial = mesh.surface_get_material(s)
		var m := ShaderMaterial.new()
		m.shader = Units.UNIT_SHADER
		var tint = from.get_shader_parameter("tint")
		if tint != null: m.set_shader_parameter("tint", tint)
		m.set_shader_parameter("tex", from.get_shader_parameter("tex"))
		_mats.append(m)
	_scene = _pack(mesh)

static func _make_ink() -> void:
	var S := Ink.source("res://assets/ink/stage/common.glb")
	_ink = Ink.Source.new(); _ink.path = "practice_dummy"; _ink.groups = {"base": S.groups.dummy}; _ink.pal = S.pal; _ink.meta = {"palette": S.meta.palette, "element": "Light", "tier": 1}
	var mesh := Ink.mesh(_ink, "", 0, 0, 1); _ink.box = mesh.custom_aabb.grow(-1.2)
	_ink_scene = _pack(mesh)

# a unit's scene of one mesh, with the clips the battle plays
static func _pack(mesh: Mesh) -> PackedScene:
	var root := Node3D.new(); root.name = "Dummy"
	var mi := MeshInstance3D.new(); mi.name = "Body"; mi.mesh = mesh
	root.add_child(mi); mi.owner = root
	var ap := AnimationPlayer.new(); ap.name = "AnimationPlayer"
	root.add_child(ap); ap.owner = root
	var lib := AnimationLibrary.new()
	for c in [["idle", 1.0], ["walk", 1.0], ["attack", 1.0], ["die", 0.7]]:
		var a := Animation.new(); a.length = c[1]
		if c[0] != "die": a.loop_mode = Animation.LOOP_LINEAR
		var t := a.add_track(Animation.TYPE_VALUE)
		a.track_set_path(t, "Body:rotation")
		a.track_insert_key(t, 0.0, Vector3.ZERO)
		if c[0] == "die":      # it topples backward and bounces once
			for k in [[0.38, -1.5], [0.48, -1.34], [0.58, -1.5]]: a.track_insert_key(t, k[0], Vector3(k[1], 0, 0), 2.0 if k[0] < 0.4 else 1.0)
		lib.add_animation(c[0], a)
	ap.add_animation_library("", lib)
	var out := PackedScene.new(); out.pack(root)
	root.free()
	return out
