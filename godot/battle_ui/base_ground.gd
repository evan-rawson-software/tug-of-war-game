# The build area's ground and what stands round it (Evan, 2026-12-22: "Improve the look of the ground under the build
# section. And the build area in general needs an update"): the painted sheet under the tiles (base_ground.gdshader), the
# border with its corner posts, gate and the things lying beside it (one Blender model, tools/blender/v2/buildings/
# base_court.py), and on each tile not opened yet something that is in the way (base_wild.py), gone when it opens; the
# tiles that open next round are half cleared and staked out. In board space (base_board.gd), its foot on the ground.
# With Ink Legend art all of it is ink (tools/blender/ink/base_ink.py, base_ground_ink.gdshader): the same places and sizes, one mesh
# for the border, one for what lies on the closed tiles, one sheet of floor.
extends Node3D

const Kit := preload("res://godot/battle/battle_kit.gd")
const Parts := preload("res://godot/battle_ui/bone_parts.gd")
const BM := preload("res://godot/battle_ui/building_models.gd")
const SHADER := preload("res://godot/battle_ui/shaders/base_ground.gdshader")
const Ink := preload("res://godot/ink/ink.gd")
const INK_SHADER := preload("res://godot/battle_ui/shaders/base_ground_ink.gdshader")
const INK := "res://assets/ink/base/base.glb"      # its groups of parts: base (the border), INK_KINDS, next, flag
const DIR := "res://assets/buildings/v2/"
const PAINT := "res://godot/battle_ui/textures/base/"
const GLOW := "#ffb45a"
const LOOK := "court"                    # Mason's Court (his pick of three, 2026-12-22)
const KINDS := ["c0", "c1", "c2"]        # base_wild.py's bones
const INK_KINDS := ["c0", "c1", "c2", "c3"]      # base_ink.py's groups

static var _noise: Texture2D

var gw := 8
var gh := 8
var top := 0.32
var _floor: MeshInstance3D
var _mat: ShaderMaterial         # the painted floor (_painted())
var _land                        # the battlefield it lies on
var _ink_mat: ShaderMaterial     # the ink one
var _state: Image
var _state_tex: ImageTexture
var _border: MeshInstance3D
var _wild: MeshInstance3D
var _key := ""
var _row := false                # co-op: it stands in a row of bases (base_board.gd stand)

func build(w: int, h: int, y: float, team_hex: String) -> void:
	gw = w; gh = h; top = y
	var g := MeshInstance3D.new(); g.name = "Ground"; _floor = g
	var pm := PlaneMesh.new(); pm.size = Vector2(gw + 0.5, gh + 0.5); g.mesh = pm
	g.position.y = top - 0.015
	g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_state = Image.create(gw + 2, gh + 2, false, Image.FORMAT_RG8); _state.fill(Color(1, 0, 0))
	_state_tex = ImageTexture.create_from_image(_state)
	_ink_mat = ShaderMaterial.new(); _ink_mat.shader = INK_SHADER
	_ink_mat.set_shader_parameter("state", _state_tex); _ink_mat.set_shader_parameter("tiles", Vector2(gw, gh))
	add_child(g)
	_border = MeshInstance3D.new(); _border.name = "Border"; add_child(_border)
	_wild = MeshInstance3D.new(); _wild.name = "Wild"; add_child(_wild)
	_dress(team_hex)

# the older art sets' painted floor, made when it is first asked for: the builds don't have its paintings
func _painted() -> ShaderMaterial:
	if _mat != null: return _mat
	_mat = ShaderMaterial.new(); _mat.shader = SHADER
	_mat.set_shader_parameter("open_paint", load(PAINT + LOOK + "_open.png"))
	_mat.set_shader_parameter("wild_paint", load(PAINT + LOOK + "_wild.png"))
	if _noise == null:
		var fn := FastNoiseLite.new(); fn.frequency = 0.02; fn.fractal_octaves = 3; fn.seed = 4
		_noise = ImageTexture.create_from_image(fn.get_seamless_image(128, 128))
	_mat.set_shader_parameter("noise", _noise)
	_mat.set_shader_parameter("state", _state_tex)
	if is_instance_valid(_land) and _land.has_method("court"): _land.court(_mat)
	return _mat

static func inked() -> bool: return BM.art() == "ink" and ResourceLoader.exists(INK) and Ink.source(INK).groups.has("base")

# the floor and the border in the art set in use
func _dress(team_hex: String) -> void:
	var ink := inked()
	_floor.material_override = _ink_mat if ink else _painted()
	_border.material_override = _ink_for(team_hex, true) if ink else null
	_border.mesh = _ink_border(_row) if ink else Parts.mesh(DIR + "base_%s.glb" % LOOK, "all", func(_b): return true, team_hex, GLOW)

# in a row the next base stands where the mason's bench lies
func set_row(on: bool) -> void:
	if on == _row: return
	_row = on
	if inked(): _border.mesh = _ink_border(on)

static func _ink_border(row: bool) -> ArrayMesh:
	var S := Ink.source(INK); var name_ := "base_row" if row else "base"
	if not S.groups.has(name_):
		var g: Array = S.groups.base.duplicate(); var v: PackedVector3Array = g[Mesh.ARRAY_VERTEX]; var ix := PackedInt32Array(); var all: PackedInt32Array = g[Mesh.ARRAY_INDEX]
		for i in range(0, all.size(), 3):
			var c := (v[all[i]] + v[all[i + 1]] + v[all[i + 2]]) / 3.0
			if c.x > -BENCH or absf(c.z) > 4.0: ix.append_array(all.slice(i, i + 3))
		g[Mesh.ARRAY_INDEX] = ix; S.groups[name_] = g
	return Ink.mesh_of(S, name_, func(n): return n == name_)
const BENCH := 4.72              # from the base's middle: what lies further out on that side is his

# the ink material of the border (with the shadows it throws on itself) or of loose pieces, in the colour the art set gives this side
static func _ink_for(team_hex: String, border: bool) -> ShaderMaterial:
	var S := Ink.source(INK)
	var side := Ink.team_no(BM.side_of(team_hex), team_hex == BM.SAFE_FOE)
	return Ink.material(S, side, "Fire", 2, 0, 1.0, Ink.sun_of(S) if border else [Ink._dark(), Vector4(0, 1, 0, 5)], 0 if border else 1)

# the Mixed Ranks Pennant (base_board.gd), its foot at the origin; null without Ink Legend
static func flag(team_hex: String) -> MeshInstance3D:
	if not inked() or not Ink.source(INK).groups.has("flag"): return null
	var m := MeshInstance3D.new(); m.mesh = Ink.mesh_of(Ink.source(INK), "flag", func(g): return g == "flag"); m.material_override = _ink_for(team_hex, false)
	return m

# the battlefield it lies on (battle/lands/land.gd) may tone its painted floor. The ink one needs none of it: like all of Ink Legend it
# undoes the tone curve of the picture it is in, so its colours are the same on every battlefield
func on_land(field) -> void:
	_land = field
	if _mat != null and field.has_method("court"): field.court(_mat)

# unlocked, cells: the side's own (tile -> anything); soon: the tiles that open next round
func sync(unlocked: Dictionary, cells: Dictionary, soon: Dictionary, team_hex: String) -> void:
	_dress(team_hex)
	var ink := inked()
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
			var kind: String = "next" if open > 0 else (INK_KINDS[int(a * 4) % 4] if ink else KINDS[int(a * 3) % 3])
			var xf := Transform3D(Basis(Vector3.UP, 0.0 if open > 0 else b * TAU), Vector3(x - (gw - 1) / 2.0, top - 0.02, y - (gh - 1) / 2.0))
			if ink: parts.append([Ink.source(INK).groups.get(kind), xf])
			else: BM._wb_parts(parts, {"parts": Parts.parts(DIR + "base_wild.glb", kind, func(n): return n == kind)}, xf, team_hex, GLOW)
	_state_tex.update(_state)
	key += team_hex + ("ink" if ink else "")
	if key == _key: return
	_key = key
	_wild.material_override = _ink_for(team_hex, false) if ink else null
	_wild.mesh = null if parts.is_empty() else (_join(parts) if ink else BM._bake(parts))

# groups of an Ink Legend model, each where it lies, as one mesh. parts: [[surface arrays or null, Transform3D]]
static func _join(parts: Array) -> ArrayMesh:
	var a := []; a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = PackedVector3Array(); a[Mesh.ARRAY_NORMAL] = PackedVector3Array(); a[Mesh.ARRAY_TANGENT] = PackedFloat32Array()
	a[Mesh.ARRAY_COLOR] = PackedColorArray(); a[Mesh.ARRAY_TEX_UV] = PackedVector2Array()
	var ix := PackedInt32Array()
	for p in parts:
		if p[0] == null: continue
		var q: Array = p[0]; var xf: Transform3D = p[1]; var turn := Transform3D(xf.basis, Vector3.ZERO); var at: int = a[Mesh.ARRAY_VERTEX].size()
		a[Mesh.ARRAY_VERTEX].append_array(xf * (q[Mesh.ARRAY_VERTEX] as PackedVector3Array)); a[Mesh.ARRAY_NORMAL].append_array(turn * (q[Mesh.ARRAY_NORMAL] as PackedVector3Array))
		var t: PackedFloat32Array = q[Mesh.ARRAY_TANGENT].duplicate()       # the way the pen line grows
		for i in range(0, t.size(), 4): var v := xf.basis * Vector3(t[i], t[i + 1], t[i + 2]); t[i] = v.x; t[i + 1] = v.y; t[i + 2] = v.z
		a[Mesh.ARRAY_TANGENT].append_array(t); a[Mesh.ARRAY_COLOR].append_array(q[Mesh.ARRAY_COLOR]); a[Mesh.ARRAY_TEX_UV].append_array(q[Mesh.ARRAY_TEX_UV])
		for i in (q[Mesh.ARRAY_INDEX] as PackedInt32Array): ix.append(at + i)
	if ix.is_empty(): return null
	a[Mesh.ARRAY_INDEX] = ix
	var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); m.custom_aabb = m.get_aabb().grow(0.3)
	return m
