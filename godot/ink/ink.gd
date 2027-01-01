# The Ink Legend art set (docs/ink-legend.md): reads its models (assets/ink), puts together the mesh for a look, and makes its materials.
#
# A model's file holds a mesh for each group of parts: base (always), R_0..R_2 (one rarity), W_0..W_2 (one finish), blade_good and blade_worn, and
# E_<element>_0, _1, _2, _blade (its element's growths, by level). wear() joins those a look shows into one mesh, kept for every unit or
# building with that look, so each costs one mesh and two passes (its colour and its pen line; a top roll's border is a third).
extends RefCounted

const DIR := "res://assets/ink/"
const Pack := preload("res://godot/ink/pack.gd")
const FILL := preload("res://godot/ink/shaders/ink_unit.gdshader")
const FILL_B := preload("res://godot/ink/shaders/ink_building.gdshader")
const LINE := preload("res://godot/ink/shaders/ink_line.gdshader")
const LINE_B := preload("res://godot/ink/shaders/ink_line_building.gdshader")
const FOIL := preload("res://godot/ink/shaders/ink_foil.gdshader")
const PLAIN := {FILL: preload("res://godot/ink/shaders/ink_unit_plain.gdshader"), LINE: preload("res://godot/ink/shaders/ink_line_plain.gdshader"), FOIL: preload("res://godot/ink/shaders/ink_foil_plain.gdshader")}   # the same without instance uniforms
const ELEMENTS := ["Fire", "Frost", "Storm", "Earth", "Shadow", "Light", "Aether"]
const ECOL := {"Fire": "#ff7a1e", "Frost": "#4fe0f2", "Storm": "#7c74ff", "Earth": "#c98a3c", "Shadow": "#b52ce6", "Light": "#f6e8b6", "Aether": "#45f0b4"}
const EDEEP := {"Fire": "#c9240c", "Frost": "#1c86b4", "Storm": "#4b35d6", "Earth": "#7a4a24", "Shadow": "#5a1488", "Light": "#e2a52a", "Aether": "#2a62d8"}
const EHOT := {"Fire": "#fff0a0", "Frost": "#f2feff", "Storm": "#fffcd2", "Earth": "#e9b468", "Shadow": "#e79bff", "Light": "#fffdf0", "Aether": "#ffffff"}
const EINK := {"Fire": "#4d0b0a", "Frost": "#0d3557", "Storm": "#241257", "Earth": "#1d120d", "Shadow": "#c23cf0", "Light": "#7a4a08", "Aether": "#1b2560"}
const METAL := [["#c07238", "#6d3320", "#f2b583"], ["#aebfd2", "#566479", "#ffffff"], ["#ffc22a", "#a8590f", "#fff3b4"]]   # flat, shade, highlight
# each side's cloth, and its shade and shadow: blue, red, and the enemy's orange with colourblind-safe colours
const TEAMS := [["#2f72ea", "#1d3f9f", "#101d50"], ["#e03a2c", "#94182a", "#4a0c20"], ["#f39a12", "#a95a0c", "#4c260c"]]
const Players := preload("res://godot/run/player_colors.gd")
# a team's three colours. After TEAMS come co-op's players (player_colors.gd)
const NEUTRAL := ["#a39c92", "#6a645f", "#332f33"]   # -1: nobody's (the Sleeping Giant asleep)
static func cloth(team: int) -> Array: return NEUTRAL if team < 0 else TEAMS[team] if team < TEAMS.size() else Players.COLOURS[(team - TEAMS.size()) % 4].cloth
# a building's roofs, light, shade and shadow: its faction's colour (the interface's, palette.gd FCOL, in this look's steps; the Humans' greyer than the blue side)
const FACTIONS := {"Humans": ["#5a78a8", "#374a75", "#181d38"], "Dwarves": ["#c98f36", "#825828", "#33211a"], "Elves": ["#3da468", "#206649", "#0f2c2b"], "Orcs": ["#ad6038", "#6f3829", "#2c1618"],
	"Undead": ["#826db8", "#4c3f7c", "#201a3c"], "Demons": ["#b23540", "#6d1c33", "#2c0d1d"], "Beastkin": ["#a7b03c", "#68722d", "#2a2e1c"], "Automata": ["#389da3", "#1f626a", "#102b36"],
	"Dragonkin": ["#ecc63c", "#a87a1e", "#43290f"], "Tidefolk": ["#58cfe6", "#2a7fa6", "#12304e"]}
# palette slots 16 to 31 (strokes.py PAL): light, middle, dark. A model's meta json may give its own under "palette"
const PAL := {"skin": ["#e9b48c", "#a8644e", "#4a2430"], "skinD": ["#b97a56", "#74402f", "#331a22"], "hide": ["#b98a5a", "#7a5136", "#33201f"], "bone": ["#f3e8c9", "#b9a68c", "#594a55"],
	"wood": ["#a86f42", "#6d4129", "#2a1920"], "stone": ["#b9b2bd", "#7d7689", "#3a3447"], "iron": ["#6f7488", "#444659", "#1f1d2c"], "cloth": ["#8a6a9c", "#553d6d", "#251a38"], "clothD": ["#4c4260", "#2f2743", "#17131f"],
	"leaf": ["#7fae46", "#477a3c", "#1e3a2c"], "hair": ["#d8a24a", "#96602a", "#40231f"], "brass": ["#e0a94e", "#93602c", "#3d2220"], "flesh": ["#d9574a", "#8e2a35", "#3f1020"], "dirt": ["#8d6b4c", "#5c4034", "#291b20"],
	"own": ["#f4ead5", "#b0a7bb", "#14111d"], "ownD": ["#807899", "#4f4769", "#14111d"]}
const SLOTS := ["skin", "skinD", "hide", "bone", "wood", "stone", "iron", "cloth", "clothD", "leaf", "hair", "brass", "flesh", "dirt", "own", "ownD"]

class Source:                     # one file, read once
	var path := ""
	var groups := {}              # name -> its surface arrays
	var meta := {}
	var pal := PackedVector3Array()
	var meshes := {}              # look -> ArrayMesh
	var box := AABB()             # of its body

static var _src := {}
static var _mats := {}
static var _calm := false

# ---------- the same colours in every picture ----------
# The flat colours must come out of a picture's tone curve and grading as they were picked, so the shaders undo both (ink_tone.gdshaderinc). They know whose
# picture it is by its camera: a picture made on the side (a portrait, a card, a report) is given one fixed curve by grade(), whatever ground the battle is on;
# the minimap's photograph has one of its own; every other camera sees with the curve tone() was last given.
const PIC := 0x40000000            # the layer in a picture's camera's cull mask that says so (nothing is ever on it)
const PIC_TONE := Vector4(0.95, 1.6, 1.16, 1.1)   # INK_TONE_PIC: the first battlefield's
static func tone_of(env: Environment) -> Vector4:
	var line := env.tonemap_mode == Environment.TONE_MAPPER_LINEAR
	if not line and env.tonemap_mode != Environment.TONE_MAPPER_FILMIC: push_warning("Ink Legend's colours can only undo the linear and the filmic tone curve")
	var a := env.adjustment_enabled
	return Vector4(env.tonemap_exposure, 0.0 if line else env.tonemap_white, env.adjustment_saturation if a else 1.0, env.adjustment_contrast if a else 1.0)
# call it when the battle's (or the menu scenes') environment has its light. map: the minimap photographer's
static func tone(env: Environment, map := false) -> void:
	var to := tone_of(env); var i := 1 if map else 0
	if to != _tone[i]: _tone[i] = to; RenderingServer.global_shader_parameter_set("ink_tone_map" if map else "ink_tone", to)
static var _tone := [Vector4.ZERO, Vector4.ZERO]
# makes a picture one that Ink Legend's colours come out of unchanged: the curve of its environment, and the mark on its camera. on: false gives it
# back the plain filmic curve the other art sets' pictures have
static func grade(env: Environment, cam: Camera3D, on := true) -> void:
	if not on:
		if cam.cull_mask & PIC: env.tonemap_exposure = 1.0; env.tonemap_white = 1.0; env.adjustment_enabled = false; cam.cull_mask &= ~PIC
		return
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.tonemap_exposure = PIC_TONE.x; env.tonemap_white = PIC_TONE.y
	env.adjustment_enabled = true; env.adjustment_saturation = PIC_TONE.z; env.adjustment_contrast = PIC_TONE.w
	cam.cull_mask |= PIC

static func has_unit(slug: String) -> bool: return ResourceLoader.exists(DIR + "units/lod/%s.glb" % slug)
static func has_building(id: String) -> bool: return ResourceLoader.exists(DIR + "buildings/lod/%s.glb" % id)
static func unit_path(slug: String, full: bool) -> String: return DIR + ("units/%s.glb" if full else "units/lod/%s.glb") % slug
static func building_path(id: String, full: bool) -> String: return DIR + ("buildings/%s.glb" if full else "buildings/lod/%s.glb") % id

# reads a model's groups from its scene (n: the scene already made, else it is loaded here)
static func source(path: String, n: Node = null) -> Source:
	if _src.has(path): return _src[path]
	var s := Source.new(); s.path = path
	var own := n == null
	if own:
		var ps = load(path) if ResourceLoader.exists(path) else null
		if ps is PackedScene: n = ps.instantiate()
	if Pack.has(n):
		s.groups = Pack.open(n)
		if s.groups.has("base"): s.box = _box(s.groups.base[Mesh.ARRAY_VERTEX])
	elif n != null:               # (one that was never packed)
		for mi in n.find_children("*", "MeshInstance3D", true, false):
			if mi.mesh == null or mi.mesh.get_surface_count() == 0: continue
			s.groups[String(mi.name)] = mi.mesh.surface_get_arrays(0)
			if mi.name == "base": s.box = mi.mesh.get_aabb()
	if own and n != null: n.free()
	var mp := path.get_base_dir().trim_suffix("/lod") + "/meta/%s.json" % path.get_file().get_basename()
	if FileAccess.file_exists(mp):
		var j = JSON.parse_string(FileAccess.get_file_as_string(mp))
		if j is Dictionary: s.meta = j
	var P: Dictionary = s.meta.get("palette", {})
	for i in 3:
		for k in SLOTS: var c := Color((P.get(k, PAL[k]) as Array)[i]); s.pal.append(Vector3(c.r, c.g, c.b))
	_src[path] = s
	return s

static func _box(v: PackedVector3Array) -> AABB:
	var b := AABB(v[0], Vector3.ZERO)
	for p in v: b = b.expand(p)
	return b

# does a look show a group? el: the element's name; tier 0..2; lev 0..2; roll 0 worn, 1 good, 2 flawless
static func shows(g: String, S: Source, el: String, tier: int, lev: int, roll: int) -> bool:
	var s := g.split("_")
	match s[0]:
		"R": return int(s[1]) == tier
		"W": return int(s[1].left(1)) == roll
		"blade": return not (lev > 1 and S.groups.has("E_%s_blade" % el)) and (s[1] == "worn") == (roll == 0)
		"E": return s[1] == el and (lev > 1 if s[2] == "blade" else int(s[2]) <= lev)
	return true

# the mesh of one look: its groups in one surface, with each corner's place at rest in CUSTOM0
static func mesh(S: Source, el: String, tier: int, lev: int, roll: int) -> ArrayMesh:
	var key := "%s %d %d %d" % [el, tier, lev, roll]
	if S.meshes.has(key): return S.meshes[key]
	var a := []; a.resize(Mesh.ARRAY_MAX)
	for i in [Mesh.ARRAY_VERTEX, Mesh.ARRAY_NORMAL]: a[i] = PackedVector3Array()
	for i in [Mesh.ARRAY_TANGENT, Mesh.ARRAY_WEIGHTS]: a[i] = PackedFloat32Array()
	a[Mesh.ARRAY_COLOR] = PackedColorArray(); a[Mesh.ARRAY_TEX_UV] = PackedVector2Array(); a[Mesh.ARRAY_BONES] = PackedInt32Array()
	var ix := PackedInt32Array()
	for g in S.groups:
		if not shows(g, S, el, tier, lev, roll): continue
		var q: Array = S.groups[g]; var at: int = a[Mesh.ARRAY_VERTEX].size()
		for i in [Mesh.ARRAY_VERTEX, Mesh.ARRAY_NORMAL, Mesh.ARRAY_TANGENT, Mesh.ARRAY_COLOR, Mesh.ARRAY_TEX_UV, Mesh.ARRAY_BONES, Mesh.ARRAY_WEIGHTS]: if q[i] != null: a[i].append_array(q[i])
		var qi: PackedInt32Array = q[Mesh.ARRAY_INDEX]; var o := ix.size()
		ix.append_array(qi)
		if at > 0: for i in range(o, ix.size()): ix[i] += at
	a[Mesh.ARRAY_INDEX] = ix
	if a[Mesh.ARRAY_BONES].is_empty(): a[Mesh.ARRAY_BONES] = null; a[Mesh.ARRAY_WEIGHTS] = null
	var m := ArrayMesh.new()
	if ix.size():
		a[Mesh.ARRAY_CUSTOM0] = (a[Mesh.ARRAY_VERTEX] as PackedVector3Array).to_byte_array().to_float32_array()
		m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, Mesh.ARRAY_CUSTOM_RGB_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)
		m.custom_aabb = m.get_aabb().grow(1.2)
	S.meshes[key] = m
	return m

# ---------- materials ----------
static func _v(h: String) -> Vector3: var c := Color(h); return Vector3(c.r, c.g, c.b)
# a unit's scene with only its body left in it, for the skeleton and the clips, and the parts its looks are made of: [PackedScene, Source]
# (a full model is packed without a skeleton and clips: its light copy has the same ones)
static var _scenes := {}
static func unit_scene(path: String) -> Array:
	if _scenes.has(path): return _scenes[path]
	var n: Node = (load(path) as PackedScene).instantiate()
	var S := source(path, n)
	if Pack.has(n) and n.get_child_count() == 0: n.free(); n = (load(path.get_base_dir() + "/lod/" + path.get_file()) as PackedScene).instantiate()
	if Pack.has(n): n.remove_meta(Pack.KEY)
	for mi in n.find_children("*", "MeshInstance3D", true, false): if mi.name != "base": mi.free()
	var ps := PackedScene.new(); ps.pack(n); n.free()
	_scenes[path] = [ps, S]
	return _scenes[path]
# makes a unit's mesh instance one that show() dresses. team: cloth()
static func dress(mi: MeshInstance3D, S: Source, team: int) -> void:
	mi.set_meta("ink", S); mi.set_meta("team", team)
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	wear(mi, S, team, S.meta.get("element", "Light"), int(S.meta.get("tier", 0)), 0, 1.0)
# a unit's look (unit_looks.gd): el "" keeps the element it was made for; gone 0..1: how far it has burned away
static func show(mi: MeshInstance3D, el: String, tier: int, stage: int, made: int, gone := 0.0) -> void:
	var S: Source = mi.get_meta("ink"); mi.set_meta("gone", gone)
	wear(mi, S, int(mi.get_meta("team")), el if el != "" else str(S.meta.get("element", "Light")), tier, lev_of(stage), finish_of(made))
	if not spare: mi.set_instance_shader_parameter("look", Vector4(gone, 0, 0, 0))

# ---------- what happens to one unit ----------
# The simple (OpenGL) renderer, for machines without Vulkan, Metal or Direct3D 12, has room for 256 instances with instance uniforms (64 on some) and leaves out
# the bodies past that. Whoever was ever given one keeps its place until it is freed (Godot issue 110141), so there units never get any: while something happens
# to a unit it wears its own copy of the material its look shares. The usual renderer has room for 4096, and its units use instance uniforms.
static var spare := RenderingServer.get_current_rendering_method() == "gl_compatibility"
static var _free := {}            # a shared material -> its copies nobody wears
static var _busy := {}            # the ids of the copies somebody wears
const KEEP := 12                  # free copies kept of each
# fx: struck, frozen, cloaked, blow pulse (ink_head.gdshaderinc)
static func feel(mi: MeshInstance3D, fx: Vector4) -> void:
	mi.set_meta("fx", fx)
	if spare: _happen(mi)
	else: mi.set_instance_shader_parameter("fx", fx)
# it wears a copy from now on, whatever happens (the Sleeping Giant getting up dyes it: sleeper.gd)
static func hold(mi: MeshInstance3D) -> void:
	if mi.has_meta("held"): return
	mi.set_meta("held", true)
	if spare: _happen(mi)
# it goes off the lane: nothing happens to it any more
static func rest(mi: MeshInstance3D) -> void:
	if mi.has_meta("held"): mi.remove_meta("held")
	mi.set_meta("gone", 0.0)
	if not spare: mi.set_instance_shader_parameter("look", Vector4.ZERO)
	feel(mi, Vector4.ZERO)
# dressed: it has just been given a look
static func _happen(mi: MeshInstance3D, dressed := false) -> void:
	if not mi.has_meta("worn"): return
	var worn: ShaderMaterial = mi.get_meta("worn")
	var fx: Vector4 = mi.get_meta("fx", Vector4.ZERO); var gone: float = mi.get_meta("gone", 0.0); var own = mi.get_meta("own") if mi.has_meta("own") else null
	var on := fx != Vector4.ZERO or gone > 0.0 or mi.has_meta("held")
	if own != null and (not on or own[0] != worn):
		_busy.erase(own[1].get_instance_id())
		if not _free.has(own[0]): _free[own[0]] = []
		if _free[own[0]].size() < KEEP: _free[own[0]].append(own[1])
		mi.remove_meta("own"); own = null; dressed = true
	if on and own == null: own = [worn, _copy(worn)]; mi.set_meta("own", own); dressed = true
	if dressed: mi.material_override = own[1] if on else worn
	if not on: return
	_tell(own[1], fx, gone)
	if mi.material_override != own[1]: _tell(mi.material_override, fx, gone)      # (dyed)
static func _tell(m: ShaderMaterial, fx: Vector4, gone: float) -> void:
	while m != null: m.set_shader_parameter("fx", fx); m.set_shader_parameter("look", Vector4(gone, 0, 0, 0)); m = m.next_pass
static func _copy(of: ShaderMaterial) -> ShaderMaterial:
	var top: ShaderMaterial = null
	if _free.get(of, []).size(): top = _free[of].pop_back()
	else:
		var last: ShaderMaterial = null; var m := of
		while m != null:
			var c: ShaderMaterial = m.duplicate(); c.next_pass = null
			if last: last.next_pass = c
			else: top = c
			last = c; m = m.next_pass
	if _busy.size() > 600: for i in _busy.keys(): if not is_instance_id_valid(i): _busy.erase(i)
	_busy[top.get_instance_id()] = true
	return top

# which cloth() a side wears: 0 yours, 1 the enemy's, 2 and up a co-op player's (player_colors.gd)
static func team_no(side: int, safe: bool) -> int: return 0 if side <= 0 else (TEAMS.size() + side - Players.FIRST if side >= Players.FIRST else (2 if safe else 1))
# finish: 0 worn, 1 good, 1.5 a top roll, 2 flawless. live: it flashes, freezes and burns by instance uniforms (spare). sun: a building's shadow picture and its box, else null
static func material(S: Source, team: int, el: String, tier: int, lev: int, finish: float, sun = null, turn := 0, fa := "", live := false) -> ShaderMaterial:
	var key := "%s %d %d %s %d %s %d %d %.1f" % [fa, int(live), turn, S.path if not S.meta.get("palette", {}).is_empty() or sun != null else "", team, el, tier, lev, finish]
	if _mats.has(key): return _mats[key]
	var b := sun != null
	var top: ShaderMaterial = null; var last: ShaderMaterial = null
	for sh in [FILL_B if b else FILL, LINE_B if b else LINE] + ([FOIL] if finish > 1.2 else []):
		var m := ShaderMaterial.new(); m.shader = sh if live else PLAIN.get(sh, sh)
		var t: Array = cloth(team); var e := el if ECOL.has(el) else "Light"
		for q in [["team", t[0]], ["teamD", t[1]], ["teamK", t[2]], ["met", METAL[tier][0]], ["metD", METAL[tier][1]], ["metH", METAL[tier][2]], ["el", ECOL[e]], ["elD", EDEEP[e]], ["elH", EHOT[e]], ["elI", EINK[e]]]: m.set_shader_parameter(q[0], _v(q[1]))
		var f: Array = FACTIONS.get(fa, t)
		for i in 3: m.set_shader_parameter(["fac", "facD", "facK"][i], _v(f[i]))
		m.set_shader_parameter("team_cloth", 1.0 if fa == "" or has_banner(S) else 0.0)
		m.set_shader_parameter("pal", S.pal); m.set_shader_parameter("eid", float(ELEMENTS.find(e))); m.set_shader_parameter("rar", float(tier)); m.set_shader_parameter("lev", float(lev)); m.set_shader_parameter("rol", finish)
		m.set_shader_parameter("motion", 0.0 if _calm else 1.0)
		if b and sh == FILL_B: m.set_shader_parameter("shd", sun[0]); m.set_shader_parameter("sun_box", sun[1]); m.set_shader_parameter("turn", turn)
		if b and sh == FOIL:
			for q in [["px", 9.0], ["mx", 0.085], ["back", 3.4], ["flat_out", 1.0]]: m.set_shader_parameter(q[0], q[1])
		if last != null: last.next_pass = m
		else: top = m
		last = m
	_mats[key] = top
	return top

# the streak behind a blow
static func trail_mat() -> ShaderMaterial:
	if not _mats.has("trail"):
		var m := ShaderMaterial.new(); m.shader = load("res://godot/ink/shaders/ink_trail.gdshader"); m.render_priority = 2
		_mats["trail"] = m
	return _mats["trail"]

# Calm effects: nothing sways, licks or sweeps
static func set_calm(on: bool) -> void:
	if on == _calm: return
	_calm = on; _free.clear()
	for m in _mats.values() + _busy.keys().filter(func(i): return is_instance_id_valid(i)).map(func(i): return instance_from_id(i)):
		var q: ShaderMaterial = m
		while q != null: q.set_shader_parameter("motion", 0.0 if on else 1.0); q = q.next_pass

# battle after battle, and behind the main menu for hours: past so many looks they are all let go (what is on screen keeps its own)
static func trim(most := 240) -> void:
	var n := 0
	for s in _src.values(): n += s.meshes.size()
	if n > most: for s in _src.values(): s.meshes.clear()

# ---------- a look ----------
static func lev_of(stage: int) -> int: return [0, 0, 1, 1, 2][clampi(stage, 0, 4)]
static func finish_of(made: int) -> float: return 0.0 if made < 0 else (1.0 if made < 3 else (1.5 if made == 3 else 2.0))
static func roll_of(finish: float) -> int: return 0 if finish < 0.5 else (1 if finish < 1.2 else 2)
# dresses a mesh instance: its mesh and its material
static func wear(mi: MeshInstance3D, S: Source, team: int, el: String, tier: int, lev: int, finish: float) -> void:
	var m := mesh(S, el, tier, lev, roll_of(finish))
	if mi.mesh != m: mi.mesh = m
	var w := material(S, team, el, tier, lev, finish, null, 0, "", not spare); mi.set_meta("worn", w)
	if spare: _happen(mi, true)
	else: mi.material_override = w

# fa: its faction, whose colour its roofs take; "": the side's all over (the mine, the towers, the walls)
# a building has a shadow picture beside its model (meta json: sun = [x, up, z, width] of the box it holds). turn: quarter turns clockwise
static func sun_of(S: Source) -> Array:
	if S.has_meta("sun"): return S.get_meta("sun")
	var p := S.path.get_base_dir().trim_suffix("/lod") + "/sun/%s.png" % S.path.get_file().get_basename(); var tex: Texture2D = null
	if ResourceLoader.exists(p): tex = load(p)
	elif FileAccess.file_exists(p): tex = ImageTexture.create_from_image(Image.load_from_file(ProjectSettings.globalize_path(p)))
	if tex == null: tex = _dark()
	var b: Array = S.meta.get("sun", [0, 0.95, 0, 4.7]); var out := [tex, Vector4(b[0], b[1], b[2], b[3])]
	S.set_meta("sun", out); return out
static var _none: Texture2D
static func _dark() -> Texture2D:
	if _none == null: var i := Image.create(4, 4, false, Image.FORMAT_L8); _none = ImageTexture.create_from_image(i)
	return _none
static func wear_building(mi: MeshInstance3D, S: Source, team: int, el: String, tier: int, lev: int, finish: float, turn := 0, fa := "") -> void:
	mi.mesh = mesh(S, el, tier, lev, roll_of(finish)); mi.material_override = material(S, team, el, tier, lev, finish, sun_of(S), turn, fa)

# whether a building's own cloth is about one banner's worth, which then wears the side's colour. One with none, or draped all over, gets a banner beside it
# (building_trim.gd) and its cloth is its faction's. Its light copy says it for both
const BANNER := [0.09, 1.4]
static func has_banner(S: Source) -> bool:
	if not S.has_meta("banner"):
		var q := source(DIR + "buildings/lod/" + S.path.get_file()); var b: Array = q.groups.get("base", []); var area := 0.0
		if b.size():
			var v: PackedVector3Array = b[Mesh.ARRAY_VERTEX]; var uv: PackedVector2Array = b[Mesh.ARRAY_TEX_UV]; var ix: PackedInt32Array = b[Mesh.ARRAY_INDEX]
			for i in range(0, ix.size(), 3): if int(uv[ix[i]].x * 32.0) in [3, 4]: area += (v[ix[i + 1]] - v[ix[i]]).cross(v[ix[i + 2]] - v[ix[i]]).length() / 2
		S.set_meta("banner", area > BANNER[0] and area < BANNER[1])
	return S.get_meta("banner")

# the mesh of the groups of a model that want(name) picks (the gold mine's levels: gold_mine.gd); key names that choice
static func mesh_of(S: Source, key: String, want: Callable) -> ArrayMesh:
	if not S.meshes.has(key):
		var q := Source.new()
		for g in S.groups: if want.call(g): q.groups[g] = S.groups[g]
		S.meshes[key] = mesh(q, "", 0, 0, 1)
	return S.meshes[key]
