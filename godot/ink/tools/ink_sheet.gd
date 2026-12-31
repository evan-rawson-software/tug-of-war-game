# Pictures of an Ink Legend model, straight from its .glb (no import needed), with the game's own shaders. See tools/blender/ink/INK.md.
#   godot --path . res://godot/ink/tools/ink_sheet.tscn -- --glb assets/ink/units/grunt.glb --sheet turn --out /tmp/grunt.png [el=Fire tier=0 lev=1 roll=1 team=0 yaw=30 zoom=1 y=1 size=300x400 at=10 anim=attack]
# sheets: turn (five sides), elements (seven, at levels 1, 4 and 9), quality (finish and level, own element), top (all at its best), close (one big),
#   battle (blue and red at the battle's angle and size, all levels), clip (anim: eight frames of a move), moves (every move), beside (it and the knight, same size and angle),
#   review (the unit from three sides, at its best, beside the knight plain and at his best; below: battle size blue, red, level 10, the knight there; worn and red at level 5; the knight at level 10),
#   a building's review: as it stands, turned by one quarter and by two (at level 5), at its best; worn and red at level 5, from above, and the keep plain and at its best),
#   safe (blue against the colourblind-safe orange)
extends Node

const Ink := preload("res://godot/ink/ink.gd")
const View := preload("res://godot/battle/battle_view.gd")
const BACK := Color("#c3b190")
var o := {"sheet": "turn", "out": "/tmp/ink.png", "tier": "-1", "lev": "0", "roll": "1", "team": "0", "zoom": "1", "size": "300x400", "anim": "attack"}
var S: Ink.Source
var scene: Node
var vp: SubViewport
var cam: Camera3D
var world: Node3D
var top := 2.0
var wide := 1.0
var building := false

func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.contains("=") and not a.begins_with("--"): o[a.get_slice("=", 0)] = a.substr(a.find("=") + 1)
	var args := OS.get_cmdline_user_args()
	for i in args.size(): if args[i].begins_with("--") and i + 1 < args.size(): o[args[i].trim_prefix("--")] = args[i + 1]
	var W := View.world(self); W[1].queue_free()
	S = _read(o.glb)
	building = S.meta.has("shape")
	if not o.has("yaw"): o.yaw = "-28" if building else "30"
	if int(o.tier) < 0: o.tier = str(int(S.meta.get("tier", 0)))
	if not o.has("el"): o.el = S.meta.get("element", "Fire")
	top = S.box.end.y; wide = maxf(S.box.size.x, S.box.size.z)
	var cell: PackedStringArray = o.size.split("x"); var C := Vector2i(int(cell[0]), int(cell[1]))
	vp = SubViewport.new(); vp.size = C; vp.own_world_3d = true; vp.msaa_3d = Viewport.MSAA_4X; vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS; add_child(vp)
	var we := WorldEnvironment.new(); we.environment = Environment.new(); we.environment.background_mode = Environment.BG_COLOR
	cam = Camera3D.new(); Ink.grade(we.environment, cam); we.environment.background_color = BACK; vp.add_child(we)
	cam.fov = 24; vp.add_child(cam); world = Node3D.new(); vp.add_child(world)
	var rows := _plan(); var img := Image.create(C.x * rows[0].size(), C.y * rows.size(), false, Image.FORMAT_RGB8)
	for r in rows.size():
		for c in rows[r].size():
			_stage(rows[r][c])
			for k in 2: await RenderingServer.frame_post_draw
			var im := vp.get_texture().get_image(); im.convert(Image.FORMAT_RGB8); img.blit_rect(im, Rect2i(Vector2i.ZERO, C), Vector2i(c * C.x, r * C.y))
	img.save_png(o.out); print("SHEET ", o.out, " ", img.get_size(), " box ", S.box, " tris ", S.meta.get("tris"), " light ", S.meta.get("light"))
	get_tree().quit()

func _read(p: String) -> Ink.Source:
	var d := GLTFDocument.new(); var st := GLTFState.new()
	var path := p if p.is_absolute_path() else ProjectSettings.globalize_path("res://" + p)
	if d.append_from_file(path, st, 64) != OK: push_error("cannot read " + path); get_tree().quit(1)
	var n := d.generate_scene(st, 24.0); scene = n if scene == null else scene
	var lp := ProjectSettings.localize_path(path); var s := Ink.source(lp if lp.begins_with("res://") else path, n); s.set_meta("scene", n)
	if s.meta.has("shape") and not o.has("noguard"):      # one of its own units at the door, as the game shows it
		var D = preload("res://godot/sim/game_data.gd"); D.ensure(); var df = D.DEF.get(str(s.meta.id))
		var Defs = preload("res://godot/battle/tools/hero_defs.gd")
		for h in Defs.all() + Defs.drafts(): if h.id == str(s.meta.id): df = h
		if df != null and df.get("unit") != null: s.set_meta("guard", "res://assets/ink/units/lod/%s.glb" % String(df.unit.name).to_lower().replace(" ", "_"))
	return s

func _plan() -> Array:
	var b := {"el": o.el, "tier": int(o.tier), "lev": int(o.lev), "roll": float(o.roll), "team": int(o.team), "yaw": float(o.yaw), "zoom": float(o.zoom)}
	var q := func(d: Dictionary) -> Dictionary: var x := b.duplicate(); x.merge(d, true); return x
	match o.sheet:
		"turn": return [[30, 90, 180, 270, -30].map(func(y): return q.call({"yaw": y}))]
		"elements": return [0, 1, 2].map(func(l): return Ink.ELEMENTS.map(func(e): return q.call({"el": e, "lev": l, "roll": 1})))
		"top": return [Ink.ELEMENTS.map(func(e): return q.call({"el": e, "lev": 2, "roll": 2, "team": Ink.ELEMENTS.find(e) % 2}))]
		"quality": return [0, 1, 2].map(func(l): return [0, 1, 1.5, 2].map(func(r): return q.call({"lev": l, "roll": r})))
		"battle": return [[0, 0], [0, 1], [1, 0], [1, 1], [2, 0], [2, 1]].map(func(p): return [q.call({"battle": true, "lev": p[0], "team": p[1], "yaw": 90 if p[1] == 0 else -90})]) if false else [[0, 1, 2].map(func(l): return q.call({"battle": true, "lev": l, "team": 0, "yaw": 90})), [0, 1, 2].map(func(l): return q.call({"battle": true, "lev": l, "team": 1, "yaw": -90}))]
		"clip": return [range(8).map(func(i): return q.call({"anim": o.anim, "k": i / 7.0}))]
		"moves": return S.meta.get("actions", {"idle": 1, "walk": 1, "attack": 1, "ability": 1, "die": 1}).keys().map(func(a): return range(8).map(func(i): return q.call({"anim": a, "k": i / 7.0})))
		"beside": return [[q.call({}), q.call({"other": true})], [q.call({"lev": 2, "roll": 2}), q.call({"lev": 2, "roll": 2, "other": true})]]
		"review" when building: return [[q.call({}), q.call({"turn": 1, "yaw": 0}), q.call({"turn": 2, "lev": 1, "yaw": 0}), q.call({"lev": 2, "roll": 2})],
			[q.call({"lev": 1, "roll": 0, "team": 1, "yaw": 25}), q.call({"over": true, "yaw": 0}), q.call({"other": true}), q.call({"lev": 2, "roll": 2, "other": true})]]
		"review": return [[q.call({}), q.call({"yaw": 90}), q.call({"yaw": 200}), q.call({"lev": 2, "roll": 2}), q.call({"other": true}), q.call({"lev": 2, "roll": 2, "other": true})],
			[q.call({"battle": true, "yaw": 90}), q.call({"battle": true, "yaw": -90, "team": 1}), q.call({"battle": true, "yaw": 90, "lev": 2}), q.call({"battle": true, "yaw": 90, "other": true}), q.call({"lev": 1, "roll": 0, "team": 1, "yaw": -30}), q.call({"battle": true, "yaw": 90, "lev": 2, "other": true})]]
		"safe": return [[q.call({}), q.call({"team": 2, "yaw": -30})]]
	return [[b]]

var _other: Ink.Source
func _stage(q: Dictionary) -> void:
	for c in world.get_children(): c.queue_free()
	var s := S
	if q.has("other"):
		if _other == null: _other = _read("assets/ink/buildings/h_frost.glb" if building else "assets/ink/units/winterguard_knight.glb")
		s = _other; q.tier = int(s.meta.get("tier", 2)); q.el = s.meta.get("element", "Frost")
	var n: Node3D = (s.get_meta("scene") as Node3D).duplicate(); world.add_child(n)
	var first: MeshInstance3D = null
	for mi in n.find_children("*", "MeshInstance3D", true, false):
		if mi.name == "base": first = mi
		else: mi.visible = false
	Ink.wear(first, s, q.team, q.el, q.tier, q.lev, q.roll) if not building else Ink.wear_building(first, s, q.team, q.el, q.tier, q.lev, q.roll, q.get("turn", 0))
	n.rotation.y = deg_to_rad(q.yaw) - q.get("turn", 0) * PI / 2
	if s.has_meta("guard"):
		var gs := GLTFState.new(); var gd := GLTFDocument.new(); var gp: String = s.get_meta("guard")
		if FileAccess.file_exists(gp) and gd.append_from_file(ProjectSettings.globalize_path(gp), gs, 64) == OK:
			var gn := gd.generate_scene(gs, 24.0); var G := Ink.source(gp, gn); n.add_child(gn); var gm: MeshInstance3D = null
			for mi in gn.find_children("*", "MeshInstance3D", true, false):
				if mi.name == "base": gm = mi
				else: mi.visible = false
			Ink.wear(gm, G, q.team, q.el, q.tier, q.lev, q.roll); var ga: Array = s.meta.guard
			gn.position = Vector3(ga[0], ga[1], ga[2]); gn.rotation.y = 0.35; gn.scale = Vector3.ONE * float(ga[3]) / maxf(0.5, G.box.end.y)
			var gap := gn.find_child("AnimationPlayer", true, false) as AnimationPlayer
			if gap: gap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL; gap.play("idle"); gap.seek(0.0, true)
	var ap := n.find_child("AnimationPlayer", true, false) as AnimationPlayer
	if ap != null:
		var a: String = q.get("anim", o.get("pose", "idle"))
		if ap.has_animation(a):
			var len_ := ap.get_animation(a).length; ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL; ap.play(a); ap.seek(float(q.get("k", 0.0)) * len_ if not o.has("at") else float(o.at) / 24.0, true)
	var g := MeshInstance3D.new(); var disc := CylinderMesh.new(); disc.top_radius = maxf(1.15, wide * 0.72 if not building else wide * 0.86) ; disc.bottom_radius = disc.top_radius; disc.height = 0.01; disc.radial_segments = 48; g.mesh = disc; g.position.y = -0.02 if not building else -0.171
	var gm := StandardMaterial3D.new(); gm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; gm.albedo_color = Color("#dccda8"); g.material_override = gm; world.add_child(g)
	var aim := Vector3(0, float(o.get("y", top * 0.52 if not building else top * 0.36)), 0)
	var need := maxf(top * 1.45, wide * 1.55) if not building else maxf(top * 1.42, wide * 1.5)
	var pitch := deg_to_rad(float(o.get("pitch", "14" if not building else "34")))
	if q.get("over", false): pitch = deg_to_rad(80.0)
	if q.get("battle", false): pitch = deg_to_rad(42.0); need = 2000.0 / 1000.0 * 4.2 * vp.size.y / 400.0 if not building else need * 2.0
	var d: float = need / q.zoom * 0.5 / tan(deg_to_rad(cam.fov * 0.5)) * maxf(1.0, 1.0)
	cam.position = aim + Vector3(0, sin(pitch), cos(pitch)) * d; cam.look_at(aim, Vector3.UP); cam.current = true
