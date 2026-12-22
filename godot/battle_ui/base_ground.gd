# The build area's ground and what stands round it (Evan, 2026-12-22: "Improve the look of the ground under the build
# section. And the build area in general needs an update"): the painted sheet under the tiles (base_ground.gdshader), the
# border with its corner posts, gate and the things lying beside it (one Blender model, tools/blender/v2/buildings/
# base_<look>.py), and on each tile not opened yet something that is in the way (base_wild.py), gone when it opens; the
# tiles that open next round are half cleared and staked out. In board space (base_board.gd), its foot on the ground.
extends Node3D

const Kit := preload("res://godot/battle/battle_kit.gd")
const Parts := preload("res://godot/battle_ui/bone_parts.gd")
const BM := preload("res://godot/battle_ui/building_models.gd")
const SHADER := preload("res://godot/battle_ui/shaders/base_ground.gdshader")
const DIR := "res://assets/buildings/v2/"
const PAINT := "res://godot/battle_ui/textures/base/"
const GLOW := "#ffb45a"
const LOOKS := {
	"court": {"kinds": ["c0", "c1", "c2"], "tone": Vector3(0.90, 0.90, 0.90), "wild": Vector3.ONE, "bias": -0.13},
	"yard": {"kinds": ["y0", "y1", "y2"], "tone": Vector3(0.96, 0.96, 0.96), "wild": Vector3(0.95, 0.98, 0.9), "bias": 0.0},
	"terrace": {"kinds": ["t0", "t1", "t2"], "tone": Vector3(0.92, 0.88, 0.86), "wild": Vector3.ONE, "bias": -0.05},
}

static var look := "yard"
static var _noise: Texture2D

var gw := 7
var gh := 7
var top := 0.32
var _mat: ShaderMaterial
var _state: Image
var _state_tex: ImageTexture
var _border: MeshInstance3D
var _wild: MeshInstance3D
var _key := ""

static func wanted_look() -> String:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--base-look="): look = a.trim_prefix("--base-look=")
	return look

func build(w: int, h: int, y: float, team_hex: String) -> void:
	gw = w; gh = h; top = y
	var id := wanted_look()
	var g := MeshInstance3D.new(); g.name = "Ground"
	var pm := PlaneMesh.new(); pm.size = Vector2(gw + 0.5, gh + 0.5); g.mesh = pm
	g.position.y = top - 0.015
	g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_mat = ShaderMaterial.new(); _mat.shader = SHADER
	_mat.set_shader_parameter("open_paint", load(PAINT + id + "_open.png"))
	_mat.set_shader_parameter("wild_paint", load(PAINT + id + "_wild.png"))
	_mat.set_shader_parameter("tone", LOOKS[id].tone); _mat.set_shader_parameter("wild_tone", LOOKS[id].wild)
	_mat.set_shader_parameter("bias", LOOKS[id].bias)
	if _noise == null:
		var fn := FastNoiseLite.new(); fn.frequency = 0.02; fn.fractal_octaves = 3; fn.seed = 4
		_noise = ImageTexture.create_from_image(fn.get_seamless_image(128, 128))
	_mat.set_shader_parameter("noise", _noise)
	_state = Image.create(gw + 2, gh + 2, false, Image.FORMAT_RG8); _state.fill(Color(1, 0, 0))
	_state_tex = ImageTexture.create_from_image(_state)
	_mat.set_shader_parameter("state", _state_tex)
	g.material_override = _mat
	add_child(g)
	_border = MeshInstance3D.new(); _border.name = "Border"; add_child(_border)
	_border.mesh = Parts.mesh(DIR + "base_%s.glb" % id, "all", func(_b): return true, team_hex, GLOW)
	_wild = MeshInstance3D.new(); _wild.name = "Wild"; add_child(_wild)

# unlocked, cells: the side's own (tile -> anything); soon: the tiles that open next round
func sync(unlocked: Dictionary, cells: Dictionary, soon: Dictionary, team_hex: String) -> void:
	var id := look
	_border.mesh = Parts.mesh(DIR + "base_%s.glb" % id, "all", func(_b): return true, team_hex, GLOW)
	var key := ""
	var parts := []
	var r := Kit.rng(23)
	for y in gh:
		for x in gw:
			var c := Vector2i(x, y)
			var a: float = r.call(); var b: float = r.call()      # the same for a tile whatever the others do
			var open: float = 1.0 if unlocked.has(c) else (0.42 if soon.has(c) else 0.0)
			_state.set_pixel(x + 1, y + 1, Color(open, 1.0 if cells.has(c) else 0.0, 0))
			key += "o" if open == 1.0 else ("s" if open > 0 else "w")
			if open == 1.0: continue
			var kind: String = "next" if open > 0 else LOOKS[id].kinds[int(a * 3) % 3]
			var xf := Transform3D(Basis(Vector3.UP, 0.0 if open > 0 else b * TAU), Vector3(x - (gw - 1) / 2.0, top - 0.02, y - (gh - 1) / 2.0))
			BM._wb_parts(parts, {"parts": Parts.parts(DIR + "base_wild.glb", kind, func(n): return n == kind)}, xf, team_hex, GLOW)
	_state_tex.update(_state)
	key += team_hex
	if key == _key: return
	_key = key
	_wild.mesh = BM._bake(parts) if parts.size() else null
