# One side's great tower on the lane, and how it looks (Evan, 2026-12-22: "I want the tower to look better as it's
# upgraded", "I want the tower to look more visible damaged at 20% breakpoints in its health"). Looks only.
#
#   level 0..6   the upgrades bought in this battle, plus one for every 400 life it began with above the plain one's, 4000 or a co-op team's more (a tower
#                bought life for in markets, a tougher enemy's): see level_of(). What each level looks like: docs/tower.md.
#   stage 0..5   whole; its life down to 80, 60, 40 and 20%; fallen. An upgrade raises the most it can have without healing it, so
#                by itself it never breaks anything: the stage gets worse only when the tower loses life (stage_of()).
#
# Warband: assets/buildings/v2/tower_<level>.glb holds a mesh for each stage (d0..d5), tower_<level>.jpg their painting, meta/tower_<level>.json where its
# torches, fires, smoke and crystal go. Classic: classic_tower.gd draws the same looks. A file that fails is drawn the Classic way.
# Ink Legend (godot/ink/ink.gd): assets/ink/towers/tower_<level>.glb and its meta the same way, a picture of the sun's shadow for each stage
# (sun/tower_<level>_d<stage>.png), and bits.glb with the crystal, its ring and shards, the studs, the stones, the flame and what each element grows round the spire.
# Which tower it is (Evan, 2026-12-25: "Each commander has their own 3d tower model. In coop, there is a special tower model that looks like several smaller
# towers"): kind_of(). A commander's is assets/ink/towers/<id>_<level>.glb with its meta and sun pictures, a team's keep<players>_<level>.glb; without them, and in
# the other art sets, it is the usual tower_<level>. Each shot starts at a node ShotPoint1, in a keep ShotPoint1 to ShotPoint4 in player order: shot_from(player).
# battle_field.gd makes the two, battle_view.gd calls reset() for a new battle, update() each frame and burst() when the last
# boss's gate breaks. The effects run on the real clock: the battle's own stops the moment a tower falls.
extends Node3D

const L := preload("res://godot/battle/battle_lane.gd")
const Kit := preload("res://godot/battle/battle_kit.gd")
const BM := preload("res://godot/battle_ui/building_models.gd")
const GD := preload("res://godot/sim/game_data.gd")
const Looks := preload("res://godot/battle/unit_looks.gd")
const Classic := preload("res://godot/battle/classic_tower.gd")
const Ink := preload("res://godot/ink/ink.gd")
const DIR := "res://assets/buildings/v2/"
const INK_DIR := "res://assets/ink/towers/"
const LEVELS := 7
const STEP_LIFE := 400.0    # every this much life it begins with above a plain one looks a level higher
const STAGES := 6
const FALLEN := 5
const S := 0.8                # a model metre in the lane
const GOLD := "#e3b24f"
const STEPS := [0.8, 0.6, 0.4, 0.2]
const GEM_SIZE := [0.8, 0.92, 1.0, 1.12, 1.25, 1.38, 1.6]
# the wall's stone at each level (the first of tower.py's STONE), for what falls off it
const STONE := ["#a5967b", "#b2a58d", "#bdb3a0", "#c1b8a7", "#c8c0b1", "#d0c9bc", "#ded9d0"]
const TORCH := [[Vector3.ZERO, 1.0]]
const FIRE := [[Vector3(0, 0.15, 0), 1.75], [Vector3(0.38, 0.0, 0.2), 1.1], [Vector3(-0.3, 0.02, -0.3), 1.25], [Vector3(-0.22, -0.02, 0.36), 0.95]]
const CORNER := PI / 4        # the corner the camera sees: this far round from the enemy's gate, and opposite it on yours

var i := 0                    # the side
var T: Dictionary             # its colours: {main, trim, glow}
var level := -1
var stage := -1
var top := Vector3.ZERO       # where its shots leave from: the crystal
var bar := Vector3.ZERO       # what its life bar floats over: the crystal's place on the whole tower, whatever has fallen since
var chip := 1.0               # the pale strip on the life bar
var element_col = null        # an element's colour (a hex string) for the crystal, or null for the side's own
var cols: Array = [null]      # the same for each crystal of a keep, in player order: every player's tower takes its own element (Evan, 2026-12-28); the first is element_col
var hp := -1.0                # the share of its life last seen; -1: nothing yet
var swap_usec := 0            # how long the last change of look took

var keep: Node3D              # turned to the lane and scaled: everything measured in the model's metres hangs here
var body: MeshInstance3D
var crystal: MeshInstance3D
var _old: MeshInstance3D      # the walls going down
var _halo: MeshInstance3D
var _halo_mat: StandardMaterial3D
var _growth: MeshInstance3D   # Ink Legend: what the element the tower took grows round its spire
var _growths: Array = []      # and round the other spires of a keep, each its own player's
var _lean := Basis()          # and how far that spire leans
var _plain := {}              # the parts as they are without Ink Legend: [node, mesh, material]
var _gem_mat: StandardMaterial3D
var _ring: MeshInstance3D
var _shards: MultiMeshInstance3D
var _studs: MultiMeshInstance3D
var _flames: Array = []       # two batches: the outer flame and the inner
var _rocks: MultiMeshInstance3D
var _stones: Array = []       # [{p, v, b (basis), spin (axis * speed), s, c, age, hit}]
var _fires: Array = []        # [Vector3 (in the lane, from the tower's foot), size, its tongues]
var _smokes: Array = []
var _life := -1.0
var _shake := 0.0
var _chip_t := 0.0
var _smoke_t := 0.0
var _pop := 0.0
var _fall := -1.0
var _empty := false           # the last boss has left it
var _turn: Basis
var _art := ""
var kind := ""                # "" the usual tower, a commander's id, or keep2 to keep4 (kind_of())
var shot_points: Array = []   # ShotPoint1..: a Node3D where each shot starts, one for each player of a keep
var _gems: Array = []         # where the crystals are: [{to (where it belongs), at}]; the first is the one above
var _more := {}               # a keep's other crystals, their halos and rings: a batch for each part, so they cost as much as one
var tall: Array = []          # a keep's crystals when whole: its life bar clears them all, from any side
var _gem_k := 1.0             # how large they are beside the usual one
var _grow_at := Transform3D() # where an element's growth stands from its crystal

func _init(side: int, colours: Dictionary, flame_mesh: Mesh, flame_mats: Array) -> void:
	i = side; T = colours
	name = "Tower%d" % i
	position = Vector3(L.TOWER_X[i], 0, 0)
	_turn = Basis.from_euler(Vector3(0, PI / 2 if i == 0 else -PI / 2, 0))
	keep = Node3D.new(); keep.name = "Keep"; keep.basis = _turn.scaled(Vector3.ONE * S); add_child(keep)
	body = MeshInstance3D.new(); body.name = "Body"; keep.add_child(body)
	_old = MeshInstance3D.new(); _old.name = "Falling"; _old.visible = false; keep.add_child(_old)
	# a gold stud on the footing for each upgrade, round the side of the corner that faces the camera
	_studs = _batch(Kit.ball(0.17, 8, 6), Kit.material(GOLD, "metal"), 6, keep)
	for k in 6:
		var a: float = CORNER + (0.0 if i == 1 else PI) + 0.40 + k * 0.13
		_studs.multimesh.set_instance_transform(k, Transform3D(Basis(), Vector3(sin(a) * 2.13, 0.52, cos(a) * 2.13)))
	# the crystal in a soft halo; from level 4 a gold ring turns round it, at level 6 three shards
	var oct := SphereMesh.new(); oct.radius = 0.34; oct.height = 0.68; oct.radial_segments = 4; oct.rings = 1
	_gem_mat = StandardMaterial3D.new(); _gem_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	crystal = MeshInstance3D.new(); crystal.name = "Crystal"; crystal.mesh = oct; crystal.material_override = _gem_mat; add_child(crystal)
	var ball := SphereMesh.new(); ball.radius = 0.75; ball.height = 1.5; ball.radial_segments = 12; ball.rings = 6
	_halo_mat = StandardMaterial3D.new(); _halo_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	_halo_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; _halo_mat.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	var halo := MeshInstance3D.new(); halo.mesh = ball; halo.scale = Vector3(1, 1 / 1.55, 1); halo.material_override = _halo_mat
	halo.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	crystal.add_child(halo); _halo = halo
	_growth = MeshInstance3D.new(); _growth.name = "Growth"; _growth.visible = false; add_child(_growth)
	_ring = MeshInstance3D.new(); _ring.mesh = Kit.torus(0.62, 0.045, 20); _ring.material_override = Kit.material(GOLD, "metal"); add_child(_ring)
	_gems = [{"to": Vector3.ZERO, "at": Vector3.ZERO}]
	_points(1)
	_shards = _batch(oct, _gem_mat, 3, self, false, true)
	for k in 3: _shards.multimesh.set_instance_custom_data(k, Color(0, 0, 0))
	for m in flame_mats: _flames.append(_batch(flame_mesh, m, 8, self))
	# the stone that breaks off: a faceted lump, coloured one by one
	var rm := StandardMaterial3D.new(); rm.vertex_color_use_as_albedo = true; rm.vertex_color_is_srgb = true; rm.roughness = 1.0
	_rocks = _batch(Kit.new(3).lumpy(1.0, 0.3, 0), rm, 48, self, true)
	_rocks.multimesh.visible_instance_count = 0
	_rocks.custom_aabb = AABB(Vector3(-9, -1, -9), Vector3(18, 14, 18))

# own: each has a number of its own (which player's crystal it is, for the shaders' colours)
static func _batch(mesh: Mesh, mat: Material, n: int, on: Node3D, tinted := false, own := false) -> MultiMeshInstance3D:
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = tinted; mm.use_custom_data = own; mm.mesh = mesh; mm.instance_count = n
	var m := MultiMeshInstance3D.new(); m.multimesh = mm; m.material_override = mat
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	on.add_child(m)
	return m

# which tower a side has: yours is your commander's, a team's the keep with a small tower for each player; the enemy's is always the usual one
static func kind_of(st: Dictionary, side: int) -> String:
	if side != 0: return ""
	var n: int = st.get("players", 1); var cmd = st.sides[0].cmd
	return "keep%d" % n if n > 1 else ("" if cmd == null else str(cmd.id))

# where a player's shots start (0: the first player), from the field's middle
func shot_from(player := 0) -> Vector3: return position + shot_points[posmod(player, shot_points.size())].position

# the same for a team of n on a tower without a point for each of them: from points round its crystal
func muzzle(player := 0, n := 1) -> Vector3:
	if n < 2 or shot_points.size() >= n: return shot_from(player)
	var a := TAU * player / n + (PI / 2 if n == 2 else PI / 4)   # two stand side by side across the lane
	return shot_from(0) + Vector3(cos(a), -1.0, sin(a)) * 1.15

func _points(n: int) -> void:
	while shot_points.size() > n: shot_points.pop_back().free()
	while shot_points.size() < n:
		var q := Node3D.new(); q.name = "ShotPoint%d" % (shot_points.size() + 1); add_child(q); shot_points.append(q)
	while _gems.size() > n: _gems.pop_back()
	while _gems.size() < n: _gems.append({"to": Vector3.ZERO, "at": Vector3.ZERO})
	for k in ([] if n == 1 and _more.is_empty() else ["crystal", "halo", "ring"]):
		if not _more.has(k): _more[k] = _batch(null, null, 0, self, false, true); _more[k].name = "More" + k.capitalize()
		if _more[k].multimesh.instance_count != n - 1:
			_more[k].multimesh.instance_count = n - 1
			for q in n - 1: _more[k].multimesh.set_instance_custom_data(q, Color(q + 1, 0, 0))
	while _growths.size() > n - 1: _growths.pop_back().free()
	while _growths.size() < n - 1:
		var g := MeshInstance3D.new(); g.name = "Growth%d" % (_growths.size() + 2); g.visible = false; add_child(g); _growths.append(g)

# ---------- the rules of the look ----------
# the life it began the battle with, before any upgrade
static func began(sd) -> float:
	return float(sd.towerMaxHp) - float(sd.raised)

# the upgrades it shows: yours, or a team's shared out over its players, so that the last look takes everyone's
static func bought(sd) -> int: return ceili(float(sd.built) / int(sd.crew))

static func level_of(sd) -> int:
	return mini(bought(sd) + maxi(0, floori((began(sd) - float(sd.towerBase)) / (STEP_LIFE * (float(sd.grow) if "grow" in sd else 1.0)) + 1e-6)), LEVELS - 1)   # Ilvane's begins with less, which takes no step away

# the stage a share of its life means by itself
static func stage_at(f: float) -> int:
	if f <= 0.0: return FALLEN
	var n := 0
	for s in STEPS: if f <= s + 1e-9: n += 1
	return n

# the stage now. was: the stage before, -1 for none (a battle just shown: a tower nobody has touched is whole, whatever was added
# to the most it can have); life_was: its life then. empty: the last boss stands before it, and its life is his
static func stage_of(sd, was: int, life_was: float, empty := false) -> int:
	var life: float = sd.towerHp
	if empty: return FALLEN if life <= 0.0 else maxi(3, was)
	var by_life := stage_at(life / maxf(1.0, float(sd.towerMaxHp)))
	if was < 0: return 0 if life >= began(sd) - 0.01 else by_life
	if life < life_was - 1e-6: return maxi(was, by_life)
	if life > life_was + 1e-6: return mini(was, by_life)
	return was

# ---------- the looks ----------
static var _models := {}      # level -> {mesh: [Mesh x6], mats: [[Material key x surfaces] x6], states, gem} or {} when it failed
static var _asked := {}       # level -> true: being read on another thread

static func _path(lv: int) -> String: return DIR + "tower_%d.glb" % lv
static func _paint(lv: int) -> String: return DIR + "tower_%d.jpg" % lv

# reads a level's file ahead, on another thread, so that the upgrade itself doesn't wait for it
static func prefetch(lv: int, kd := "") -> void:
	if DisplayServer.get_name() == "headless": return   # the tests' stand-in renderer can lose a material made on another thread
	if lv < 0 or lv >= LEVELS: return
	if BM.art() == "ink":
		var n := ink_name(lv, kd)
		if not _inks.has(n) and not _ink_asked.has(n) and ResourceLoader.exists(_ink_path(n)): var got := {}; _ink_asked[n] = [WorkerThreadPool.add_task(func(): got.merge(_meshes(_ink_path(n)))), got]
		return
	if _models.has(lv) or _asked.has(lv) or BM.art() != "warband" or not ResourceLoader.exists(_path(lv)): return
	if ResourceLoader.load_threaded_request(_path(lv)) == OK: _asked[lv] = ResourceLoader.load_threaded_request(_paint(lv)) == OK

static func model(lv: int) -> Dictionary:
	if _models.has(lv): return _models[lv]
	var out := {}
	var ps = null; var tex: Texture2D = null
	if _asked.has(lv):
		ps = ResourceLoader.load_threaded_get(_path(lv))
		if _asked[lv]: tex = ResourceLoader.load_threaded_get(_paint(lv))
		_asked.erase(lv)
	elif ResourceLoader.exists(_path(lv)): ps = load(_path(lv))
	if tex == null and ResourceLoader.exists(_paint(lv)): tex = load(_paint(lv))
	var meta = JSON.parse_string(FileAccess.get_file_as_string(DIR + "meta/tower_%d.json" % lv)) if FileAccess.file_exists(DIR + "meta/tower_%d.json" % lv) else null
	if ps is PackedScene and tex and meta is Dictionary and meta.states.size() == STAGES:
		var tk := "t%d" % tex.get_instance_id()
		BM._wb_tex[tk] = tex
		var root: Node = ps.instantiate()
		out = {"mesh": [], "paint": [], "states": meta.states, "gem": float(meta.gem)}
		for d in STAGES:
			var mi := root.find_child("d%d" % d, true, false) as MeshInstance3D
			if mi == null: out = {}; break
			var ks := []
			for si in mi.mesh.get_surface_count():
				var m := mi.mesh.surface_get_material(si)
				var nm := m.resource_name.to_lower() if m else ""
				ks.append([tk, 1 if nm.begins_with("team") else (2 if nm.begins_with("glow") else 0)])
			out.mesh.append(mi.mesh); out.paint.append(ks)
		root.free()
	if out.is_empty(): BM.failed[_path(lv)] = "did not load"
	_models[lv] = out
	return out

# ---------- Ink Legend ----------
static var _inks := {}        # name (tower_3, magra_3) -> {mesh: [Mesh x6], src: [Ink.Source x6], sun: [[picture, box] x6], states, gem} or {} when it failed
static var _ink_asked := {}   # name -> [the task that reads and unpacks its file on another thread (-1: waited for), what it makes of it]
static var _bits := {}        # the parts of bits.glb: name -> Mesh ({} when it failed), "src": what their materials are made from
static var _kinds := {}       # kind -> whether all its levels are there
static func ink_name(lv: int, kd := "") -> String:
	if kd != "" and not _kinds.has(kd): _kinds[kd] = range(LEVELS).all(func(n): return ResourceLoader.exists(_ink_path("%s_%d" % [kd, n])))
	return "%s_%d" % [kd if kd != "" and _kinds[kd] else "tower", lv]
static func _ink_path(n: String) -> String: return INK_DIR + n + ".glb"
static func _meshes(path: String) -> Dictionary:
	var ps = load(path) if ResourceLoader.exists(path) else null; var out := {}
	if not ps is PackedScene: return out
	var root: Node = ps.instantiate()
	if Ink.Pack.has(root):
		var parts := Ink.Pack.open(root)
		for k in parts: out[k] = ArrayMesh.new(); out[k].add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, parts[k])
		out.suns = Ink.Pack.suns(root)
	else:
		for mi in root.find_children("*", "MeshInstance3D", true, false): out[String(mi.name)] = mi.mesh
	root.free()
	return out
static func _source(path: String, palette: Dictionary) -> Ink.Source:
	var s := Ink.Source.new(); s.path = path; s.meta = {"palette": palette}
	for k in 3: for n in Ink.SLOTS: s.pal.append(Ink._v(palette.get(n, Ink.PAL[n])[k]))
	return s

static func ink_model(lv: int, kd := "") -> Dictionary:
	var n := ink_name(lv, kd)
	if _inks.has(n): return _inks[n]
	var out := {}; var j := INK_DIR + "meta/%s.json" % n; var M := {}
	if _ink_asked.has(n): _wait(_ink_asked[n]); M = _ink_asked[n][1]; _ink_asked.erase(n)
	else: M = _meshes(_ink_path(n))
	var meta = JSON.parse_string(FileAccess.get_file_as_string(j)) if FileAccess.file_exists(j) else null
	if ink_bits().has("crystal") and meta is Dictionary and meta.states.size() == STAGES and range(STAGES).all(func(d): return M.has("d%d" % d)):
		out = {"mesh": [], "src": [], "sun": [], "states": meta.states, "gem": float(meta.gem), "tier": int(meta.tier), "stone": meta.palette.own,
			"gem_k": float(meta.get("gem_k", 1.0)), "studs": meta.get("studs", [2.10, 0.27]), "growth": meta.get("growth", [0, 0, 0, 1])}
		for d in STAGES:
			var b: Array = meta.states[d].sun
			out.mesh.append(M["d%d" % d]); out.src.append(_source("%s_d%d" % [n, d], meta.palette))
			out.sun.append([M.suns[d] if d < M.get("suns", []).size() else Ink._dark(), Vector4(b[0], b[1], b[2], b[3])])
	else: BM.failed[_ink_path(n)] = "did not load"
	_inks[n] = out
	return out

static func _wait(ask: Array) -> void:
	if ask[0] >= 0: WorkerThreadPool.wait_for_task_completion(ask[0]); ask[0] = -1

# A task nobody waits for keeps its meshes until the engine has closed, after the renderer they belong to: the game then crashed as it
# quit. So a tower that goes waits for the looks read ahead and never worn (long done by then); what they read stays for the next battle.
func _exit_tree() -> void:
	for n in _ink_asked: _wait(_ink_asked[n])

static func ink_bits() -> Dictionary:
	if _bits.is_empty(): _bits = _meshes(INK_DIR + "bits.glb"); _bits.src = _source("tower_bits", {"stone": Ink.PAL.stone})
	return _bits
# which of Ink.TEAMS a side's cloth is: blue, red, or the orange of colourblind-safe colours
static func _team_of(c: Color) -> int: return 0 if c.b > c.r else (2 if c.g > c.r * 0.5 else 1)
# the towers are drawn three times as large as a building, and so are the most and the least their pen lines may be
static func _pen(m: ShaderMaterial, px: float, k := 3.0) -> ShaderMaterial:
	for q in [["px", px], ["mn", 0.0035 * k], ["mx", 0.022 * k]]: m.next_pass.set_shader_parameter(q[0], q[1])
	return m

# lets go of the levels no tower of the coming battle starts at or grows to next: each one's painting is several MB
static func trim(levels: Array, kinds: Array = [""]) -> void:
	var stay := range(levels.size()).map(func(k): return ink_name(mini(levels[k], LEVELS - 1), kinds[k % kinds.size()]))
	for n in _inks.keys():
		if n in stay or _inks[n].is_empty(): continue
		for m in Ink._mats.keys(): if (n + "_d") in str(m): Ink._mats.erase(m)
		_inks.erase(n)
	for n in _ink_asked.keys(): if _ink_asked[n][0] < 0 and not n in stay: _ink_asked.erase(n)      # read ahead in an earlier battle and never worn
	for lv in _models.keys():
		if lv in levels or _models[lv].is_empty(): continue
		for ks in _models[lv].paint:
			for k in ks:
				BM._wb_tex.erase(k[0])
				for m in BM._mats.keys(): if str(m).begins_with("w,%s," % k[0]): BM._mats.erase(m)
		_models.erase(lv)

# a look in model metres (0.8 of them to a metre in the lane; foot at the origin, gate toward +z): {mesh, mats: a material for each
# surface ([]: the mesh has its own), torches [Vector3], fires [[Vector3, size]], smokes [Vector3], gem Vector3, bar (the crystal's height on
# the whole tower), art; Ink Legend also: gems (every crystal's place), gem_k, studs, growth (docs/tower.md)}. turn (Ink Legend, whose sun is painted on): how many quarter turns clockwise it stands in; el: the element it took, or ""
static func look(lv: int, st: int, colours: Dictionary, side := 0, turn := 0, el := "", kd := "") -> Dictionary:
	var v := func(p): return Vector3(p[0], p[1], p[2])
	var N := ink_model(lv, kd) if BM.art() == "ink" else {}
	if not N.is_empty():
		var q: Dictionary = N.states[st]
		var m := Ink.material(N.src[st], _team_of(Color(colours.main)), el if el != "" else "Light", N.tier, 0 if el == "" else (1 if lv < 6 else 2), 1.0, N.sun[st], turn)
		if el == "": for k in WARM: m.set_shader_parameter(k, WARM[k])      # lamplight in its windows until it takes an element
		return {"mesh": N.mesh[st], "art": "ink", "bar": N.gem, "mats": [_pen(m, 2.7)], "gem": v.call(q.gem), "gems": q.get("gems", [q.gem]).map(v), "tall": N.states[0].get("gems", []).map(v), "gem_k": N.gem_k, "studs": N.studs, "growth": N.growth,
			"torches": q.torches.map(v), "smokes": q.smokes.map(v), "fires": q.fires.map(func(p): return [v.call(p), float(p[3])]),
			"lean": Basis(Vector3(q.lean[0], q.lean[1], q.lean[2]), q.lean[3]) if q.has("lean") else Basis()}
	var M := model(lv) if BM.art() == "warband" else {}
	var s: Dictionary = Classic.look(lv, st, colours, 17 + side * 31) if M.is_empty() else M.states[st]
	var out := {"mesh": s.mesh if M.is_empty() else M.mesh[st], "art": "classic" if M.is_empty() else "warband", "bar": s.bar if M.is_empty() else M.gem, "mats": [],
		"gem": v.call(s.gem), "torches": s.torches.map(v), "smokes": s.smokes.map(v), "fires": s.fires.map(func(p): return [v.call(p), float(p[3])])}
	if not M.is_empty(): out.mats = M.paint[st].map(func(k): return BM._mat(["w", k[0], str(k[1]), ["", colours.main, BM.EGLOW.Light][k[1]]]))
	return out

static func dress(mi: MeshInstance3D, W: Dictionary) -> void:
	mi.mesh = W.mesh
	if W.mats.is_empty(): for k in mi.get_surface_override_material_count(): mi.set_surface_override_material(k, null)
	for k in W.mats.size(): mi.set_surface_override_material(k, W.mats[k])

# where a point of the model is, from the tower's foot
func _at(p: Vector3) -> Vector3: return keep.basis.orthonormalized() * p * S

func _wear(lv: int, st: int) -> void:
	var t0 := Time.get_ticks_usec()
	var W := look(lv, st, T, i, TURN[i], _el(), kind)
	dress(body, W)
	level = lv; stage = st
	if (W.art == "ink") != (_art == "ink"): _ink_parts(W.art == "ink")
	_art = W.art; _lean = W.get("lean", Basis())
	_fires = W.torches.map(func(p): return [_at(p), 1.0, TORCH]) + W.fires.map(func(f): return [_at(f[0]), f[1], FIRE])
	_smokes = W.smokes.map(_at)
	var gems: Array = W.get("gems", [W.gem]); _gem_k = W.get("gem_k", 1.0)
	_points(gems.size())
	for k in gems.size(): _gems[k].to = _at(gems[k])
	var g: Array = W.get("growth", [0, 0, 0, 1]); _grow_at = Transform3D(Basis().scaled(Vector3.ONE * float(g[3])), Vector3(g[0], g[1], g[2]))
	if W.has("studs"): _place_studs(float(W.studs[0]), float(W.studs[1]))
	bar = position + Vector3(0, float(W.bar) * S, 0)
	tall = W.get("tall", []).map(func(p): return position + _at(p))
	_paint_gem()
	swap_usec = Time.get_ticks_usec() - t0
	prefetch(lv + 1, kind)

# the art set, the side's colours or the crystal's element changed: the same look again
func refresh() -> void:
	_wear(maxi(0, level), maxi(0, stage))
	_studs.visible = stage < FALLEN

# hexes: one for each player of a keep, or one
func set_elements(hexes: Array) -> void:
	cols = hexes; element_col = hexes[0]
	_paint_gem()
	if _art == "ink": body.set_surface_override_material(0, look(level, stage, T, i, TURN[i], _el(), kind).mats[0])

const INK_GEM := [["#e6f8ff", "#66c0ff", "#1c49b8"], ["#ffe9c4", "#ff8a48", "#b81f1c"], ["#fff4cc", "#ffb62e", "#a8560c"]]   # the crystal before it takes an element, blue, red and orange
const WARM := {"el": Vector3(1.0, 0.62, 0.14), "elH": Vector3(1.0, 0.85, 0.36)}
const TURN := [3, 1]          # how each stands, in quarter turns clockwise: yours faces right, the enemy's left
# the element of the whole tower: a keep's walls and windows have one only when its players all picked the same
func _el() -> String: return _el_of(element_col) if cols.all(func(c): return c == element_col) else ""
static func _el_of(hex) -> String: var e = Looks.ECOL.find_key(hex) if hex != null else null; return e if e != null else ""

# the parts the game moves by itself, drawn with ink or as they were
func _ink_parts(on: bool) -> void:
	var B := ink_bits() if on else {}
	if on and not B.has("crystal"): return
	for q in [[crystal, "crystal"], [_shards, "shard"], [_ring, "ring"], [_studs, "stud"], [_rocks, "stone"], [_flames[0], "flame"], [_halo, "halo"]]:
		var n: GeometryInstance3D = q[0]; var mm := n is MultiMeshInstance3D
		if not _plain.has(q[1]): _plain[q[1]] = [n.multimesh.mesh if mm else n.mesh, n.material_override]
		var mesh: Mesh = _plain[q[1]][0]; var mat: Material = _plain[q[1]][1]
		if on:
			if q[1] == "halo": mesh = QuadMesh.new(); mesh.size = Vector2(3.0, 3.0); mesh.custom_aabb = AABB(Vector3.ONE * -1.8, Vector3.ONE * 3.6); mat = ShaderMaterial.new(); mat.shader = HALO; mat.render_priority = -1
			else: mesh = B[q[1]]; mat = _ink_mat(q[1])
		if mm: n.multimesh.mesh = mesh
		else: n.mesh = mesh
		n.material_override = mat
	_ring.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if on else GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	_halo.scale = Vector3.ONE if on else Vector3(1, 1 / 1.55, 1)
	_flames[1].visible = not on       # an ink flame has its bands in itself
	if on: return
	for k in 6:
		var a: float = CORNER + (0.0 if i == 1 else PI) + 0.40 + k * 0.13
		_studs.multimesh.set_instance_transform(k, Transform3D(Basis(), Vector3(sin(a) * 2.13, 0.52, cos(a) * 2.13)))

# in ink: on the footing, r from its middle and y up
func _place_studs(r: float, y: float) -> void:
	for k in 6:
		var a: float = CORNER + (0.0 if i == 1 else PI) + 0.40 + k * 0.13 * 2.10 / r
		_studs.multimesh.set_instance_transform(k, Transform3D(Basis(Vector3.UP, -a), Vector3(sin(a) * r, y, cos(a) * r)))

const HALO := preload("res://godot/battle/shaders/ink_halo.gdshader")
const GEM := preload("res://godot/battle/shaders/ink_gem.gdshader")
# [mesh, material] of an ink flame, bands and all: the towers' and the camps' (lands/ink/field.gd)
static func ink_flame() -> Array:
	return [ink_bits().flame, _pen(Ink.material(ink_bits().src, 0, "Fire", 2, 0, 1.0, [Ink._dark(), Vector4(0, 1, 0, 5)]), 2.0)]

func _ink_mat(part: String) -> Material:
	var S: Ink.Source = ink_bits().src
	match part:
		"ring", "stud": return _pen(Ink.material(S, 0, "Light", 2, 0, 1.0), 2.4)
		"flame": return ink_flame()[1]
	var m := ShaderMaterial.new(); m.shader = GEM; m.next_pass = ShaderMaterial.new(); m.next_pass.shader = Ink.LINE_B; _pen(m, 2.7)
	if part == "stone": m.set_shader_parameter("own", 1.0)
	return m

func _paint_gem() -> void:
	var c := Color(str(element_col) if element_col != null else T.glow)
	_gem_mat.albedo_color = c.darkened(0.35) if stage == 4 else c
	_halo_mat.albedo_color = Color(c, _halo_mat.albedo_color.a)
	if _art != "ink":
		_growth.visible = false; _same_gems(); return
	# in ink: three flat steps, the element's own or the side's. The shaders hold them for four crystals, and each knows which one it is
	var steps := [PackedVector3Array(), PackedVector3Array(), PackedVector3Array()]; var light := PackedVector3Array()
	var B := ink_bits()
	for n in 4:
		var e := _el_of(cols[n]) if n < cols.size() else ""
		var q: Array = ([Ink.EHOT[e], Ink.ECOL[e], Ink.EDEEP[e]] if e != "" else INK_GEM[_team_of(Color(T.main))]).map(func(h): return Color(h))
		for k in 3: steps[k].append(Vector3(q[k].r, q[k].g, q[k].b))
		var l: Color = q[0].lerp(q[1], 0.5)
		light.append(Vector3(l.r, l.g, l.b))
		var g: MeshInstance3D = _growth if n == 0 else _growths[n - 1] if n <= _growths.size() else null
		if g == null: continue
		var kit := "E_%s_%d" % [e, clampi(level, 5, 6)]
		g.visible = e != "" and level >= 5 and stage < 4 and B.has(kit)
		if g.visible: g.mesh = B[kit]; g.material_override = _pen(Ink.material(B.src, 0, e, 2, 1, 1.0, [Ink._dark(), Vector4(0, 1, 0, 5)], TURN[i]), 2.4)
	for g in [crystal, _shards]:
		var m: ShaderMaterial = g.material_override
		for k in 3: m.set_shader_parameter(["hi", "md", "lo"][k], steps[k])
		m.set_shader_parameter("dim", 1.0 if stage == 4 else 0.0)
	_halo.material_override.set_shader_parameter("col", light)
	_same_gems()

# every crystal of a keep is dressed as the first, in the colours of its own player
func _same_gems() -> void:
	var one := {"crystal": crystal, "halo": _halo, "ring": _ring}
	for p in _more: _more[p].multimesh.mesh = one[p].mesh; _more[p].material_override = one[p].material_override; _more[p].cast_shadow = one[p].cast_shadow

# ---------- a battle ----------
func reset() -> void:
	hp = -1.0; chip = 1.0; _life = -1.0; _shake = 0.0; _chip_t = 0.0; _pop = 0.0; _fall = -1.0
	_empty = false
	_old.visible = false; body.basis = Basis(); keep.basis = _turn.scaled(Vector3.ONE * S)
	_stones.clear(); _rocks.multimesh.visible_instance_count = 0

# the last boss's gate bursts: he comes out, and the tower stands empty and broken until he falls
func burst() -> void: _empty = true

# sd: the side whose tower it is; mates: a co-op team's other players, in order
func update(sd, rdt: float, t: float, fx, mates := []) -> void:
	var f: float = clampf(sd.towerHp / sd.towerMaxHp, 0.0, 1.0)
	var first := hp < 0.0
	# hurt: a shake and a little dust
	if not first and f < hp - 1e-6:
		if _life > sd.towerHp + 1e-6 and not _empty:
			if _shake < 0.12:
				var a := randf() * TAU
				fx.puffs(position + Vector3(cos(a) * 1.4, 0.8 + randf() * 3, sin(a) * 1.4), Color("#cbbca0"), 2, 0.5, 0.6, 0.4, 0.5, 0.5)
				fx.heard.emit("tower_hit", position + Vector3(0, 2, 0))
			_shake = 0.22
		_chip_t = 0.35
	if first or f > hp + 1e-6: chip = f
	hp = f
	if _chip_t > 0: _chip_t -= rdt
	else: chip = maxf(f, chip - rdt * 0.5)
	# its look
	var lv := level_of(sd); var st := stage_of(sd, -1 if first else stage, _life, _empty)
	_life = sd.towerHp
	if lv != level or st != stage or first:
		var was := stage; var lv_was := level
		if not first and st == FALLEN and was < FALLEN: _collapse(fx)
		elif not first and st > was: _break_off(st, fx)
		_wear(lv, st)
		if first: snap_gems()
		elif lv > lv_was and st < FALLEN: _raised(fx)
	var n := bought(sd)
	_studs.visible = n > 0 and st < FALLEN
	_studs.multimesh.visible_instance_count = mini(n, 6)
	var els := ([sd] + mates).map(func(s): return Looks.ECOL.get(s.towerEl))      # the element each took with their first upgrade
	if els != cols: set_elements(els)
	# moving
	_shake = maxf(0.0, _shake - rdt)
	var j: float = 0.0 if fx.calm else _shake * 0.3
	keep.position = Vector3((randf() - 0.5) * j, 0, (randf() - 0.5) * j)
	if _pop > 0.0:
		_pop = maxf(0.0, _pop - rdt / 0.35)
		keep.basis = _turn.scaled(Vector3(1, 1, 1) * S * (1.0 + 0.07 * sin(_pop * PI)))
	if _fall >= 0.0: _sink(rdt, fx)
	_gem_moves(rdt, t, fx)
	_burn(rdt, t, fx)
	if _stones.size(): _step_stones(rdt)

# the crystals where they belong at once, not on their way there
func snap_gems() -> void:
	for g in _gems: g.at = g.to
	top = position + _gems[0].at

func _gem_moves(rdt: float, t: float, fx) -> void:
	var on := not _empty and stage < FALLEN
	var ring := on and level >= 4 and stage < 4
	var glow := 0.22 + 0.08 * sin(t * 3 + i)
	if stage == 4: glow *= 0.5 if fx.calm else (0.25 + 0.75 * maxf(0.0, sin(t * 11.0) * sin(t * 4.3 + 1.0)))
	_halo_mat.albedo_color.a = glow
	if _art == "ink": _halo.material_override.set_shader_parameter("pulse", clampf(glow * 2.6, 0.0, 1.0))
	_shards.visible = on and level >= 6
	if _shards.multimesh.instance_count < 3 * _gems.size():
		_shards.multimesh.instance_count = 3 * _gems.size()
		for k in 3 * _gems.size(): _shards.multimesh.set_instance_custom_data(k, Color(k / 3, 0, 0))
	_shards.multimesh.visible_instance_count = 3 * _gems.size()
	var c: float = GEM_SIZE[maxi(0, level)] * _gem_k
	var up := (keep.basis.orthonormalized() * _lean).scaled(Vector3.ONE * S)
	crystal.visible = on; _ring.visible = ring
	if not on: for g in [_growth] + _growths: g.visible = false
	for p in _more: _more[p].visible = on and _gems.size() > 1 and (p != "ring" or ring)
	for n in _gems.size():
		var g: Dictionary = _gems[n]
		g.at = g.at.lerp(g.to, 1.0 - exp(-rdt * 5.0))
		shot_points[n].position = g.at
		if not on: continue
		(_growths[n - 1] if n else _growth).transform = Transform3D(up, g.at) * _grow_at
		var q: Vector3 = g.at + Vector3(0, sin(t * 2 + i + n * 1.7) * 0.1 * _gem_k, 0)
		var spun := Transform3D(Basis(Vector3.UP, t * 1.3 + n).scaled(Vector3(c, c * 1.55, c)), q)
		_place("crystal", n, spun)
		if n: _place("halo", n, spun * _halo.transform)
		if ring: _place("ring", n, Transform3D(Basis(Vector3.UP, t * 0.7 + n) * Basis(Vector3.RIGHT, 0.42).scaled(Vector3.ONE * c), q))
		if _shards.visible:
			for k in 3:
				var a := t * 1.1 + k * TAU / 3 + n
				_shards.multimesh.set_instance_transform(n * 3 + k, Transform3D(Basis(Vector3.UP, -t * 2).scaled(Vector3(0.36, 0.6, 0.36) * _gem_k), q + Vector3(cos(a) * 1.35, sin(t * 1.7 + k) * 0.18, sin(a) * 1.35) * _gem_k))
	top = position + _gems[0].at

# a part of the n-th crystal: the first has its own nodes, the others stand in a batch
func _place(part: String, n: int, to: Transform3D) -> void:
	if n: _more[part].multimesh.set_instance_transform(n - 1, to)
	else: (crystal if part == "crystal" else _ring).transform = to

# the torches at the gate and the fires in the walls (the campfires' flicker), and their smoke
func _burn(rdt: float, t: float, fx) -> void:
	var tongues := 0
	for f in _fires: tongues += f[2].size()
	for j in 2:
		var mm: MultiMesh = _flames[j].multimesh
		if mm.instance_count < tongues: mm.instance_count = tongues
		mm.visible_instance_count = tongues
		var n := 0
		for f in _fires:
			for at in f[2]:      # [where, how big]: a torch has one tongue, a fire a few; the pale one stands on the camera's side of the other
				var k: float = (0.8 + 0.25 * sin(t * (9 + j * 3) + n * 2 + j) + 0.1 * sin(t * 23 + j)) * (0.45 if j == 0 else 0.3) * f[1] * at[1]
				mm.set_instance_transform(n, Transform3D(Basis(Vector3.UP, t * 2 + j).scaled(Vector3(k, k * 1.25, k)), f[0] + at[0] * f[1] + Vector3(-0.09, -0.12, 0.09) * j * f[1] * at[1] + Vector3(0, 0.1, 0)))
				n += 1
	if stage < 2 or _smokes.is_empty(): return
	_smoke_t -= rdt
	if _smoke_t > 0: return
	_smoke_t = [0, 0, 0.34, 0.2, 0.11, 0.24][stage]
	var p: Vector3 = position + _smokes[randi() % _smokes.size()] + Vector3((randf() - 0.5) * 0.7 - 0.4, 0.5, (randf() - 0.5) * 0.7 + 0.4)
	fx.smoke(p, Color(["", "", "#7a6f6a", "#4a4140", "#332b2f", "#574d4a"][stage]), 3.0, 0.5, [0, 0, 1.0, 1.5, 1.9, 1.6][stage], [0, 0, 0.5, 0.75, 0.9, 0.6][stage], Vector3(0.5, 2.6, -0.1))
	if stage == 4 and randf() < (0.3 if fx.calm else 0.8):
		var e: Array = _fires[randi() % _fires.size()]
		fx.ember(position + e[0] + Vector3((randf() - 0.5) * 0.5, 0.4, (randf() - 0.5) * 0.5), Color("#ffb04a"), Vector3(0.2, 1.6, 0), 1.0, 0.07)

# a new level: a small pop and a ring of gold motes rising round it
func _raised(fx) -> void:
	if not fx.calm: _pop = 1.0
	for k in 7 if fx.calm else 20:
		var a := k * TAU / (7.0 if fx.calm else 20.0)
		fx.ember(position + Vector3(cos(a) * 1.9, 0.4 + randf() * 2.5, sin(a) * 1.9), Color("#ffd36a"), Vector3(0, 1.8 + randf() * 1.4, 0), 0.8 + randf() * 0.5, 0.1)

# a stage worse: stone comes off the corner that faces the camera and the one behind, in a cloud of dust
func _break_off(st: int, fx) -> void:
	var h := bar.y - 2.6
	for k in 6 if fx.calm else 14:
		var a: float = CORNER + (PI if k % 4 == 3 else 0.0) + randfn(0.0, 0.35)
		_stone(_at(Vector3(sin(a) * 1.8, 0, cos(a) * 1.8)) * _side() + Vector3(0, h * (0.62 + randf() * 0.42), 0), 1.0 + randf() * 1.8, 0.13 + randf() * 0.15 + 0.02 * st, k)
	for k in 5 if fx.calm else 9:
		var a: float = CORNER + randfn(0.0, 0.5)
		var p := position + _at(Vector3(sin(a) * 1.9, 0, cos(a) * 1.9)) * _side() + Vector3(0, h * (0.35 + 0.75 * randf()), 0)
		fx.smoke(p, Color("#cbbca0"), 1.0 + randf() * 0.6, 0.45, 1.5 + randf() * 0.6, 0.85, Vector3((randf() - 0.5) * 1.2, -0.5 + randf(), (randf() - 0.5) * 1.2))

# the camera sees the front left corner of the enemy's tower and the back right one of yours: opposite points of the model
func _side() -> Vector3: return Vector3.ONE if i == 1 else Vector3(-1, 1, -1)

func _stone(p: Vector3, spd: float, s: float, k: int) -> void:
	if _stones.size() >= _rocks.multimesh.instance_count: return
	var out := Vector3(p.x, 0, p.z).normalized().rotated(Vector3.UP, randfn(0.0, 0.4))
	var c := Color(STONE[maxi(0, level)])
	if k % 5 == 4: c = Color(T.main)
	if _art == "ink": c = Color(Ink.TEAMS[_team_of(c)][0]) if k % 5 == 4 else Color(ink_model(level, kind).stone[0 if k % 3 else 1])
	else: c = c.lerp(Color("#7d7480"), 0.3).darkened(0.42 + randf() * 0.2)      # they take the sun, the painted walls mostly don't
	_stones.append({"p": p, "v": out * spd + Vector3(0, 1.0 + randf() * 2.2, 0), "b": Basis(Vector3(randf(), randf(), randf() + 0.1).normalized(), randf() * TAU).scaled(Vector3(s, s * 0.75, s * 0.9)),
		"ax": Vector3(randf() - 0.5, randf() - 0.5, randf() - 0.5 + 0.01).normalized(), "w": 4.0 + randf() * 7.0, "s": s, "c": c, "age": 0.0, "hit": false})

const STONE_LIFE := 2.4
func _step_stones(rdt: float) -> void:
	var dt := minf(rdt, 0.05)
	var mm := _rocks.multimesh
	var n := 0
	for q in _stones:
		q.age += dt
		if q.age >= STONE_LIFE: continue
		q.v.y -= 15.0 * dt
		q.p += q.v * dt
		q.b = Basis(q.ax, q.w * dt) * q.b
		if q.p.y < q.s * 0.6 and q.v.y < 0:
			q.p.y = q.s * 0.6
			if q.hit: q.v = Vector3.ZERO; q.w = 0.0
			else: q.hit = true; q.v = Vector3(q.v.x * 0.45, -q.v.y * 0.32, q.v.z * 0.45); q.w *= 0.5
		var k := clampf((STONE_LIFE - q.age) / 0.4, 0.0, 1.0)      # sinks away at the end
		mm.set_instance_transform(n, Transform3D(q.b, q.p - Vector3(0, (1.0 - k) * q.s * 1.6, 0)))
		mm.set_instance_color(n, q.c)
		_stones[n] = q; n += 1
	_stones.resize(n)
	mm.visible_instance_count = n

# no life left: the walls go down into their own dust, over the heap they leave
const FALL_TIME := 1.15
func _collapse(fx) -> void:
	if fx.scars: fx.scars.tower(i)
	_old.mesh = body.mesh
	for k in body.mesh.get_surface_count(): _old.set_surface_override_material(k, body.get_surface_override_material(k))
	_old.transform = Transform3D(); _old.visible = true
	_fall = 0.0
	var h := bar.y
	for k in 10 if fx.calm else 30:
		var a := randf() * TAU
		_stone(Vector3(cos(a) * 1.4, h * (0.2 + 0.7 * randf()), sin(a) * 1.4), 1.5 + randf() * 2.8, 0.16 + randf() * 0.24, k)
	if crystal.visible:
		for k in 6 if fx.calm else 18:
			fx.ember(top, _gem_mat.albedo_color, Vector3(randf() - 0.5, randf() * 0.8, randf() - 0.5) * 5.0, 0.7 + randf() * 0.5, 0.13)

func _sink(rdt: float, fx) -> void:
	var was := _fall
	_fall += minf(rdt, 0.05) / FALL_TIME
	var k := minf(_fall, 1.0)
	var h := bar.y / S
	var sway := 0.0 if fx.calm else 0.05 * (1.0 - k)
	_old.position = Vector3((randf() - 0.5) * sway, -k * k * h * 0.95, (randf() - 0.5) * sway)
	_old.basis = Basis(Vector3(1, 0, 0.4).normalized(), k * k * 0.22)
	body.basis = Basis().scaled(Vector3(1, clampf(0.25 + k * 1.1, 0.25, 1.0), 1))      # the heap grows as they come down
	for n in roundi((k - was) * (26 if fx.calm else 56)):
		var a := randf() * TAU; var r := 0.6 + 1.9 * sqrt(randf())
		fx.smoke(position + Vector3(cos(a) * r, 0.3 + (1.0 - k) * randf() * 3.0, sin(a) * r), Color("#b9aa90").lerp(Color("#6d625c"), randf() * 0.6), 1.5 + randf() * 1.3, 0.7, 2.4 + randf(), 0.9, Vector3(cos(a) * 1.7, 0.4 + randf() * 0.9, sin(a) * 1.7))
	if _fall >= 1.0: _fall = -1.0; _old.visible = false; _old.mesh = null; body.basis = Basis()
