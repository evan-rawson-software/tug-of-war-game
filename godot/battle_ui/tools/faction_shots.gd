# Pictures of building and unit models in the battle's own light, on the battle's own grass, for models the rules may not
# know yet (a new faction's art). Each building is drawn the way the base draws it (building_models.gd), each unit the
# way the lane does (battle_units.gd: its shader, its size), posed at chosen frames.
#   xvfb-run -a -s "-screen 0 1600x1000x24" godot --path . --rendering-driver opengl3 --windowed --resolution 1280x960 \
#     -s godot/battle_ui/tools/faction_shots.gd -- --art=warband --out /some/dir [--full] [--only b_fire,cinderfox] [--lineup]
extends SceneTree

const DEFS := [
	["b_fire", "Fire", ["#.", "##"], "Cinderfox"], ["b_earth", "Earth", ["##", "##"], "Burrowback"], ["b_shadow", "Shadow", ["##.", ".##"], "Duskpanther"],
	["b_storm", "Storm", ["#..", "###", "#.#"], "Stormcrow"], ["b_frost", "Frost", ["####", "####"], "Rimehorn"], ["b_light", "Light", ["#", "#"], ""],
	["a_frost", "Frost", ["###", ".#."], "Coldsteel Sentry"], ["a_earth", "Earth", ["###"], "Cobblekin"], ["a_light", "Light", ["#"], ""],
	["a_storm", "Storm", [".#.", "###", "#.#"], "Spark Drone"], ["a_shadow", "Shadow", ["####", ".##."], "Decoy"], ["a_fire", "Fire", ["#.#", "###", "###"], "Furnace Golem"],
	["c_dais", "Light", [".#.", "###"], ""], ["c_muster", "Storm", ["####", "#..."], "Clansman"],
	["c_spire", "Light", [".#.", "###"], "Spiresinger"], ["c_cradle", "Earth", ["###", "###", "#.#"], "Stone Titan"],
]
const POSES := [["idle", 0.0, 0.62], ["walk", 0.3, 0.62], ["attack", -1.0, 0.62], ["ability", -2.0, 0.62]]
var view
var stage: Node3D
var out := "/tmp/shots"

func _init() -> void:
	_go.call_deferred()

func _arg(k: String, d := "") -> String:
	var a := OS.get_cmdline_user_args()
	var i := a.find(k)
	return d if i < 0 else (a[i + 1] if i + 1 < a.size() and not a[i + 1].begins_with("--") else "1")

func _go() -> void:
	await process_frame
	out = _arg("--out", out)
	DirAccess.make_dir_recursive_absolute(out)
	var only := _arg("--only").split(",", false)
	var full := _arg("--full") != ""
	var L = load("res://godot/battle/battle_lane.gd")
	var BM = load("res://godot/battle_ui/building_models.gd")
	var BB = load("res://godot/battle_ui/base_board.gd")
	view = load("res://godot/battle/battle_view.gd").new()
	root.add_child(view)
	view.auto_draw = false
	view.units.full_models = full
	view.set_base_box(Rect2(-14, -14, 28, 28))
	view.field.build_scenery(3)
	view.overlay.visible = false
	for n in view.field.get_children(): if n.name.begins_with("Road"): n.visible = false
	stage = Node3D.new(); view.add_child(stage)
	var at := Vector3(0, 0, 60)      # clear grass in front of the lane
	stage.position = at
	var S: float = BB.BASE_S
	var cam := Camera3D.new(); cam.fov = 24; root.add_child(cam); cam.current = true
	if _arg("--lineup") != "":
		# the new buildings in two rows, with a row of the current ones in front
		var GD = load("res://godot/sim/game_data.gd"); GD.ensure()
		var rows := [[], [], []]
		for d in DEFS.filter(func(x): return not x[0].begins_with("c_")): rows[0 if d[0].begins_with("b_") else 1].append({"faction": "Beastkin" if d[0].begins_with("b_") else "Automata", "id": d[0], "name": d[0], "element": d[1], "shape": d[2], "kind": "spawner" if d[3] != "" else "aura", "w": d[2][0].length(), "h": d[2].size(), "rarity": "Bronze", "unit": {"name": d[3]} if d[3] != "" else null})
		for id in ["h_storm", "d_fire", "e_frost", "o_storm", "de_storm"]: rows[2].append(GD.DEF[id])
		for r in 3:
			var x := -11.5
			for def in rows[r]:
				if def.get("unit") == null: def = def.duplicate(); def.erase("unit")
				var m: Node3D = BM.model(def, {"lv": 1, "team": 0, "full": full}); m.scale = Vector3.ONE * S; stage.add_child(m)
				x += def.shape[0].length() * S / 2; m.position = Vector3(x, 0, (r - 1) * 5.0); x += def.shape[0].length() * S / 2 + 0.75
		_aim(cam, at + Vector3(-0.4, 0, 0.3), 46.0, 0.0, 42.0)
		await _shot("lineup")
		quit(); return
	for d in DEFS:
		var slug: String = d[3].to_lower().replace(" ", "_")
		if only.size() and not (d[0] in only) and not (slug in only): continue
		if (only.is_empty() or d[0] in only) and ResourceLoader.exists("res://assets/buildings/v2/%s.glb" % d[0]):
			for c in stage.get_children(): c.free()
			var def := {"id": d[0], "name": d[0], "element": d[1], "shape": d[2], "kind": "spawner" if d[3] != "" else "aura", "w": d[2][0].length(), "h": d[2].size(), "rarity": "Bronze"}
			if d[3] != "" and ResourceLoader.exists("res://assets/units/v2/lod/%s.glb" % slug): def["unit"] = {"name": d[3]}
			var m: Node3D = BM.model(def, {"lv": 1, "team": 0, "full": full})
			m.scale = Vector3.ONE * S
			stage.add_child(m)
			var w: float = maxf(def.w, def.h) * S
			var top: float = float(m.get_meta("top")) * S
			for v in [["", 26.0, 40.0], ["_top", 0.0, 52.0], ["_back", 205.0, 38.0]]:
				_aim(cam, at + Vector3(0, top * 0.4, 0), maxf(w * 1.32, top * 1.45) / (2 * tan(deg_to_rad(12))), v[1], v[2])
				await _shot("%s%s" % [d[0], v[0]])
		if d[3] != "" and (only.is_empty() or slug in only) and ResourceLoader.exists("res://assets/units/v2/%s.glb" % slug):
			for c in stage.get_children(): c.free()
			var k = view.units.kind(slug)
			var meta: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/units/v2/meta/%s.json" % slug))
			var gap: float = maxf(2.0, k.top * k.scale * 1.05)
			var i := 0
			for p in POSES:
				var n: Node3D = view.units._make(k)
				var mi: MeshInstance3D = view.units._mesh_of(n)
				var tc := Color(L.TEAMS[0].main); var ec := Color(L.ECOL[d[1]])
				mi.set_instance_shader_parameter("team_col", Vector3(tc.r, tc.g, tc.b)); mi.set_instance_shader_parameter("elem_col", Vector3(ec.r, ec.g, ec.b))
				for o in n.find_children("*", "MeshInstance3D", true, false): o.visible = o == mi      # the plain model, without its rarity and level pieces (looks_demo.gd shows those)
				stage.add_child(n)
				n.position = Vector3([-1.6, -0.65, 0.3, 1.65][i] * gap * 1.25, 0, 0); n.rotation.y = p[2]
				var ap: AnimationPlayer = n.find_child("AnimationPlayer", true, false)
				var t: float = p[1]
				if t == -1.0: t = float(meta.hit) / 24.0 - 0.02
				if t == -2.0: t = float(meta.abilityHit) / 24.0 + 0.08 if meta.get("abilityHit") != null else 0.2
				if ap.has_animation(p[0]): ap.play(p[0]); ap.seek(t, true); ap.pause()
				i += 1
			var h: float = k.top * k.scale
			_aim(cam, at + Vector3(0, h * 0.42, 0), gap * 5.7 / (2 * tan(deg_to_rad(12)) * 1.333), 0.0, 24.0)
			await _shot(slug)
	quit()

func _aim(cam: Camera3D, t: Vector3, d: float, yaw: float, pitch: float) -> void:
	var y := deg_to_rad(yaw); var p := deg_to_rad(pitch)
	cam.position = t + Vector3(sin(y) * cos(p), sin(p), cos(y) * cos(p)) * d
	cam.look_at(t)

func _shot(nm: String) -> void:
	for i in 3: await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(out + "/" + nm + ".png")
	print("SHOT ", nm)
