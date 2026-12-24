# The pictures the game shows as files, taken of its own Ink Legend models: the title picture's armies and towers (tools/blender/ink/splash.py draws the sky
# and the ground behind them) and the two bosses' keeps on the run map. Needs a display:
#   godot --path . res://godot/ink/tools/ink_art.tscn -- --out <dir>        army.png, shade.png (where their shadows fall), boss.png, midboss.png
extends Node

const Ink := preload("res://godot/ink/ink.gd")
const Tower := preload("res://godot/battle/battle_tower.gd")
const L := preload("res://godot/battle/battle_lane.gd")
const SIZE := Vector2i(3360, 1440)
var out := "user://ink_art"
var vp: SubViewport
var cam: Camera3D
var world: Node3D
var spots: Array = []

func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	if "--out" in a: out = a[a.find("--out") + 1]
	DirAccess.make_dir_recursive_absolute(out)
	vp = SubViewport.new(); vp.size = SIZE; vp.own_world_3d = true; vp.msaa_3d = Viewport.MSAA_8X; vp.transparent_bg = true; vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS; add_child(vp)
	var we := WorldEnvironment.new(); we.environment = Environment.new(); we.environment.background_mode = Environment.BG_CLEAR_COLOR
	cam = Camera3D.new(); vp.add_child(cam); Ink.grade(we.environment, cam); vp.add_child(we)
	world = Node3D.new(); vp.add_child(world)
	if not "--map" in a: await _title()
	if not "--title" in a: await _keeps()
	get_tree().quit()

func _shot(name_: String) -> void:
	cam.current = true
	for k in 3: await RenderingServer.frame_post_draw
	vp.get_texture().get_image().save_png(out.path_join(name_)); print("ART ", name_)

# ---------- the title picture ----------
# slug, x, z, which way it faces (degrees; 0 looks at us), size, clip, where in it (0..1), look: [level 0..2, roll], how high
const BLUE := [
	["winterguard_knight", -2.5, 1.9, 48, 1.18, "idle", 0.1, [1, 1.0]], ["paladin", -6.7, 2.2, 52, 1.12, "attack", 0.32, [1, 1.0]],
	["thunder_rider", -4.6, 1.0, 66, 1.1, "walk", 0.3, [1, 1.0]], ["pikeman", -1.5, 0.2, 70, 1.05, "attack", 0.35, [0, 1.0]],
	["frostbreaker", -8.5, 1.2, 50, 1.1, "attack", 0.3, [1, 1.0]], ["ember_archer", -7.0, -0.4, 55, 1.05, "attack", 0.42, [1, 1.0]], ["stormbow", -3.0, -1.0, 60, 1.05, "attack", 0.42, [0, 1.0]],
	["earthshaker", -9.6, -1.4, 50, 1.1, "walk", 0.2, [1, 1.0]], ["pikeman", -2.3, -2.6, 70, 1.05, "walk", 0.1, [0, 1.0]], ["pikeman", -3.6, -3.2, 70, 1.05, "walk", 0.5, [0, 1.0]], ["winterguard_knight", -1.2, -1.9, 66, 1.05, "attack", 0.4, [0, 1.0]],
	["frostwing", -4.9, -2.2, 56, 1.0, "idle", 0.3, [1, 1.0], 3.7]]
const RED := [
	["the_ashen_warlord", 4.7, 0.4, -46, 1.12, "idle", 0.2, [1, 1.0]], ["grunt", 2.1, 1.7, -56, 1.15, "attack", 0.35, [1, 1.0]], ["shade_imp", 3.4, 2.5, -40, 1.12, "idle", 0.4, [0, 1.0]],
	["cinder_ghoul", 6.9, 2.0, -48, 1.12, "walk", 0.3, [1, 1.0]], ["ironhide", 9.0, 0.6, -46, 0.95, "idle", 0.3, [1, 1.0]], ["wraith", 7.1, -0.9, -50, 1.1, "idle", 0.2, [1, 1.0]],
	["headhunter", 3.0, -1.2, -60, 1.05, "attack", 0.42, [1, 1.0]], ["skeleton", 1.4, -0.2, -70, 1.0, "attack", 0.35, [0, 1.0]], ["skeleton", 1.7, -2.3, -70, 1.0, "walk", 0.2, [0, 1.0]], ["skeleton", 2.9, -3.0, -70, 1.0, "walk", 0.6, [0, 1.0]],
	["greater_demon", 9.7, -1.7, -48, 1.05, "idle", 0.4, [1, 1.0]],
	["wyvern_rider", 5.0, -2.2, -56, 1.0, "idle", 0.3, [1, 1.0], 3.6]]

func _title() -> void:
	cam.fov = 24.0; cam.position = Vector3(0, 2.9, 23.0); cam.look_at(Vector3(0, 2.95, 0))
	for q in [[0, -8.6, 5], [1, 8.6, 5]]: _tower(q[0], q[1], -9.0, q[2])
	for u in BLUE: _unit(u, 0)
	for u in RED: _unit(u, 1)
	await _shot("army.png")
	# their shadows: flat blots on the ground, away from the sun behind them
	for c in world.get_children(): c.queue_free()
	for s in spots:
		var g := MeshInstance3D.new(); var d := CylinderMesh.new(); d.top_radius = s[2]; d.bottom_radius = s[2]; d.height = 0.002; d.radial_segments = 20; g.mesh = d
		var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.albedo_color = Color.BLACK; g.material_override = m
		g.scale = Vector3(1.25, 1, 0.8); g.position = Vector3(s[0], 0, s[1] + 0.12); world.add_child(g)
	await _shot("shade.png")

func _unit(u: Array, team: int) -> void:
	var q := Ink.unit_scene(Ink.unit_path(u[0], true)); var S: Ink.Source = q[1]
	var n: Node3D = q[0].instantiate(); world.add_child(n)
	var mi: MeshInstance3D = n.find_children("*", "MeshInstance3D", true, false)[0]
	Ink.wear(mi, S, team, S.meta.get("element", "Fire"), int(S.meta.get("tier", 0)), u[7][0], u[7][1])
	n.position = Vector3(u[1], u[8] if u.size() > 8 else 0.0, u[2]); n.rotation.y = deg_to_rad(u[3]); n.scale = Vector3.ONE * float(u[4])
	if u.size() < 9: spots.append([u[1], u[2], clampf(S.box.size.x * 0.32, 0.35, 1.2) * float(u[4])])
	var ap := n.find_child("AnimationPlayer", true, false) as AnimationPlayer
	ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL; ap.play(u[5]); ap.seek(ap.get_animation(u[5]).length * float(u[6]), true)

func _tower(side: int, x: float, z: float, lv: int) -> void:
	var t = Tower.new(side, L.TEAMS[side], SphereMesh.new(), [null, null]); world.add_child(t)
	t.position = Vector3(x, 0, z); t.keep.rotation.y = 0.5 if side == 0 else -0.5
	t._wear(lv, 0)
	var W: Dictionary = Tower.look(lv, 0, L.TEAMS[side], side, 0)
	Tower.dress(t.body, W); t._gem_at = Vector3(0, float(W.bar) * Tower.S, 0); t._gem = t._gem_at
	t._gem_moves(0.0, 0.9, {"calm": false}); t._studs.visible = false
	for f in t._flames: f.visible = false
	spots.append([x, z, 2.1])

# ---------- the run map ----------
func _keeps() -> void:
	vp.size = Vector2i(1024, 1024); cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	for q in [["boss", "h_frost", "Fire", 2, 2], ["midboss", "o_light", "Shadow", 1, 1]]:
		for c in world.get_children(): c.queue_free()
		var S := Ink.source(Ink.building_path(q[1], true)); var mi := MeshInstance3D.new(); world.add_child(mi)
		Ink.wear_building(mi, S, 1, q[2], q[3], q[4], 1.0, 0)
		var box := S.box; var el := deg_to_rad(28.0); var az := deg_to_rad(-28.0)
		cam.position = box.get_center() + Vector3(sin(az) * cos(el), sin(el), cos(az) * cos(el)) * 40.0; cam.look_at(box.get_center()); cam.size = box.size.length() * 1.05
		await _shot(q[0] + ".png")
