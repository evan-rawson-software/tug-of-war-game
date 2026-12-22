# The gold mine beside a base (Evan, 2026-12-22: "Make a better gold mine in blender"): tools/blender/v2/buildings/
# gold_mine.py, which shows its level, 0 boarded up to 8 with the hoist, the treasure and the great nuggets, and a gold
# stud on the eaves for each level. set_level() swaps the mesh; the lamp at its mouth is lit from level 1.
extends Node3D

const Parts := preload("res://godot/battle_ui/bone_parts.gd")
const PATH := "res://assets/buildings/v2/gold_mine.glb"
const GLOW := "#ffb045"
const MAX := 8

var level := -1
var _body: MeshInstance3D
var _lamp: OmniLight3D
var _team := ""

func _init() -> void:
	_body = MeshInstance3D.new(); _body.name = "Body"; add_child(_body)
	_lamp = OmniLight3D.new(); _lamp.name = "Lamp"; _lamp.light_color = Color("#ffb347"); _lamp.omni_range = 2.4
	_lamp.position = Vector3(0, 0.75, 1.35); _lamp.light_energy = 0.0; _lamp.visible = false
	add_child(_lamp)

func set_level(lv: int, team_hex: String) -> void:
	lv = clampi(lv, 0, MAX)
	if lv == level and team_hex == _team: return
	level = lv; _team = team_hex
	_body.mesh = mesh_at(lv, team_hex)
	_lamp.visible = lv > 0
	_lamp.light_energy = 0.0 if lv == 0 else 0.6 + 0.12 * lv

static func mesh_at(lv: int, team_hex: String) -> Mesh:
	return Parts.mesh(PATH, "lv%d" % lv, func(b: String): return shows(b, lv), team_hex, GLOW)

# is the part on this bone there at level lv?
static func shows(bone: String, lv: int) -> bool:
	if bone.begins_with("lv"): return lv >= int(bone.substr(2))
	if bone.begins_with("to"): return lv <= int(bone.substr(2))
	return true
