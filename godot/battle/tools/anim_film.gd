# Films every move of units on plain ground, from the battle's own angle and by its own rules, to judge and compare animations.
#   xvfb-run godot --path . --rendering-driver opengl3 res://godot/battle/tools/anim_film.tscn -- --out <dir> [--units grunt,skeleton | all] [--part 0/4]
#         [--size 480x360] [--level 1] [--strip] [--side 0] [--foe: show the opponent] [--plain: without its ability in the fight, so that the rows line up] [--walk 6: how far it walks up]
#         [--move clap4: a hero's own move in place of its ability; without it all its moves, one after the other (a strip has a row for each)]
# Each unit: it walks up, strikes (or shoots) a sturdy opponent for a while, is struck, dodges, does its ability move, stands, falls.
# Writes <dir>/<unit>/f0000.png ... at 24 a second (--strip: one sheet a unit, <dir>/<unit>.png, a row for each part).
extends Node

const Sim := preload("res://godot/sim/sim.gd")
const GD := preload("res://godot/sim/game_data.gd")
const L := preload("res://godot/battle/battle_lane.gd")
const Looks := preload("res://godot/battle/unit_looks.gd")
const Heroes := preload("res://godot/battle/tools/hero_defs.gd")
const View := preload("res://godot/battle/battle_view.tscn")
const FPS := 24

var a := {"--out": "/tmp/film", "--units": "all", "--part": "0/1", "--size": "480x360", "--level": "1", "--side": "0"}
var view
var st: Dictionary
var vp: SubViewport
var cam: Camera3D
var lv := {}

func _ready() -> void:
	GD.ensure()
	var args := OS.get_cmdline_user_args()
	for i in args.size():
		if args[i].begins_with("--"): a[args[i]] = args[i + 1] if i + 1 < args.size() and not args[i + 1].begins_with("--") else "1"
	var C := Vector2i(int(a["--size"].get_slice("x", 0)), int(a["--size"].get_slice("x", 1)))
	DirAccess.make_dir_recursive_absolute(a["--out"])
	vp = SubViewport.new(); vp.size = C; vp.own_world_3d = true; vp.msaa_3d = Viewport.MSAA_4X; vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS; add_child(vp)
	view = View.instantiate(); vp.add_child(view); view.auto_draw = false
	view.units.look_of = func(u):
		var b := _def(String(u.name).to_lower().replace(" ", "_"))
		return Looks.make(b.get("rarity", "Bronze"), lv.get(u.id, 1), "A" if lv.get(u.id, 1) >= 4 else null, u.se, str(u.sf), null)
	view.units.full_models = true
	st = Sim.newBattle(GD.BUILDINGS.slice(0, 6).map(func(b): return b.id), Sim.rollEnemy(3), {})
	Sim.startRound(st); _none(); view.show_battle(st)
	view.field.visible = false; view.overlay.visible = false; view.bounty.visible = false; view.overlay.get_parent().visible = false
	var g := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(160, 60); pm.subdivide_width = 0; g.mesh = pm
	var sh := Shader.new()      # flat sand with a line every metre of the lane, to see feet slide
	sh.code = "shader_type spatial; render_mode unshaded; varying vec3 w; void vertex(){ w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; } void fragment(){ float k = step(0.97, fract(w.x)) ; vec3 c = mix(vec3(0.60,0.47,0.27), vec3(0.52,0.40,0.23), k); ALBEDO = c; }"
	var m := ShaderMaterial.new(); m.shader = sh; g.material_override = m; g.position.y = -0.01; view.add_child(g)
	cam = Camera3D.new(); cam.fov = 12; view.add_child(cam); cam.current = true
	var all := []
	for b in GD.BUILDINGS + GD.COMMANDER_BUILDINGS + GD.UNIQUE_BUILDINGS + Heroes.all() + Heroes.drafts(): if b.get("unit") != null: all.append(_slug(b.unit.name))
	for q in GD.SUMMONS.values(): all.append(_slug(q.name))
	var want: Array = []
	for s in (all if a["--units"] == "all" else Array(a["--units"].split(","))): if not s in want: want.append(s)
	var k := int(a["--part"].get_slice("/", 0)); var n := int(a["--part"].get_slice("/", 1))
	for i in want.size(): if i % n == k: await _film(want[i])
	get_tree().quit()

static func _slug(s) -> String: return String(s).to_lower().replace(" ", "_")

func _def(slug: String) -> Dictionary:
	for b in GD.BUILDINGS + GD.COMMANDER_BUILDINGS + GD.UNIQUE_BUILDINGS + Heroes.all() + Heroes.drafts(): if b.get("unit") != null and _slug(b.unit.name) == slug: return b
	for q in GD.SUMMONS.values(): if _slug(q.name) == slug: return {"id": "", "rarity": "Bronze", "faction": "Undead", "element": "Shadow", "unit": q}
	return {}

func _none() -> void:
	st.units.clear(); st.bySide[0].clear(); st.bySide[1].clear()

func _put(slug: String, side: int, pos: float, lat := 0.0) -> Object:
	var b := _def(slug); var spec: Dictionary = b.unit.duplicate(true)
	var u = Sim.makeUnit(st, side, spec, pos, null, b.faction, b.element, false, lat)
	u.hp = 1e7; u.maxHp = 1e7
	if a.has("--plain"): u.traits = {}
	return u

func _film(slug: String) -> void:
	seed(4); _none(); view.units.clear(); view.fx.clear(); view.power.clear(); lv.clear()
	st.t = 0.0; st.zones.clear()
	var side := int(a["--side"]); var dir := 1.0 if side == 0 else -1.0
	var d := _def(slug); var rng: float = d.unit.rng
	var at := 50.0
	var u = _put(slug, side, at - dir * float(a.get("--walk", "6")), 0.0)
	lv[u.id] = int(a["--level"])
	var e = _put("pikeman", 1 - side, at + dir * (rng + 0.5 if rng < 4 else rng), 0.0)
	e.dmg = 0.0; e.spd = 0.0; e.traits = {}
	var k = view.units.kind(view.units.slug_of(d.unit))
	var look: Dictionary = load("res://godot/battle/battle_camera.gd").lane_look(16.0 / 9.0)
	var out := Vector3(-cos(look.el) * cos(look.az), sin(look.el), cos(look.el) * sin(look.az))
	var tall: float = maxf(1.8, k.crown * k.scale); var span: float = maxf(3.9, tall * 1.7)
	var mid: Vector3 = view.way.at(at, 0.0); mid.y = tall * 0.46
	cam.position = mid + out * span * 0.5 / tan(deg_to_rad(6.0)); cam.look_at(mid)
	var dt := 1.0 / FPS; var acc := 0.0; var marks := {}; var ims := []; var f := 0
	var hits := 0; var phase := "walk"; var left := 999; var dead := false
	var ab := float(k.ability_len)
	var todo: Array = [a["--move"]] if a.has("--move") else k.moves.keys(); var began := []; todo = todo.duplicate()
	if todo: ab = float(k.clips[todo[0]])
	while f < 1100:
		acc += dt
		while acc >= L.DT:
			st.phase = "combat"; Sim.tick(st, L.DT); acc -= L.DT
			if phase in ["ability", "stand", "die"] and not u.dead: u.cd = maxf(u.cd, 0.9)
			for x in st.units.duplicate(): if x != u and x != e: _drop(x)
			if e.dead or not e in st.units: push_warning("the opponent of %s fell" % slug)
		if phase == "walk" and (view.units.recs.has(u.id) and u.cd > 0.05 and view.units.recs[u.id].swings > 0):
			phase = "blows"; marks.blows = f; left = int(maxf(2.4, u.ivl * 2.2) * FPS)
		left -= 1
		if left <= 0:
			match phase:
				"blows": phase = "struck"; marks.struck = f; left = 34
				"struck":
					phase = "ability"; marks.ability = f; left = int((ab if ab > 0 else 0.2) * FPS) + 8
					if todo: began.append([f, left]); view.units.play_ability(u.id, todo.pop_front())
					elif ab > 0: view.play_ability(u.id)
				"ability" when todo: left = int(k.clips[todo[0]] * FPS) + 8; began.append([f, left]); view.units.play_ability(u.id, todo.pop_front())
				"ability": phase = "stand"; marks.stand = f; left = 46
				"stand":
					phase = "die"; marks.die = f; left = int(view.units.DEATH[view.units.type_of(u)] * FPS) + 4; _drop(u)
				"die": break
		if phase == "struck":
			if left == 32 or left == 24: u.hit = 0.15
			if left == 12: u.hit = -0.2
		view.alpha = acc / L.DT; st.t += 0.0
		view.draw(dt)
		if not a.has("--foe") and view.units.recs.has(e.id): view.units.recs[e.id].node.visible = false
		if phase == "walk" and view.units.recs.has(u.id):      # it follows the unit until it stands
			mid.x = view.units.recs[u.id].x + dir * 0.25; mid.z = view.units.recs[u.id].z; cam.position = mid + out * span * 0.5 / tan(deg_to_rad(6.0))
		await RenderingServer.frame_post_draw
		var im := vp.get_texture().get_image(); im.convert(Image.FORMAT_RGB8); ims.append(im); f += 1
	marks.walk = 0
	var folder: String = a["--out"].path_join(slug)
	if a.has("--strip"):
		# rows: the walk over one loop; its blows, two frames apart, the hit in the 5th picture (attack, then attack2); struck and dodging; the ability; standing; its fall
		var C := vp.size; var beat: float = u.ivl * FPS; var loop_: float = k.walk_len * FPS / (k.walk_len / maxf(0.01, k.stride) * u.spd * L.SX / k.scale if k.stride > 0.15 else 1.0)
		var h1: float = marks.blows + beat if u.ivl < 2.6 else marks.blows + 0.0
		var rows := [[maxf(8, marks.blows - loop_ - 1), loop_ / 10.0], [h1 - 8, 2.0], [h1 + beat - 8, 2.0], [marks.struck, 3.4], [marks.ability, (marks.stand - marks.ability) / 10.0], [marks.stand, 4.6], [marks.die, (ims.size() - marks.die) / 10.0]]
		if began: rows.remove_at(4)
		for i in began.size(): rows.insert(4 + i, [began[i][0], began[i][1] / 10.0])
		var sheet := Image.create(C.x * 10, C.y * rows.size(), false, Image.FORMAT_RGB8)
		for r in rows.size(): for c in 10: sheet.blit_rect(ims[clampi(roundi(rows[r][0] + rows[r][1] * c), 0, ims.size() - 1)], Rect2i(Vector2i.ZERO, C), Vector2i(c * C.x, r * C.y))
		sheet.save_png(folder + ".png")
	else:
		DirAccess.make_dir_recursive_absolute(folder)
		for i in ims.size(): ims[i].save_png(folder.path_join("f%04d.png" % i))
	print("FILM ", slug, " frames ", ims.size(), " ", marks, " type ", view.units.type_of(u), " spd ", u.spd, " ivl ", u.ivl, " stride %.2f" % k.stride, " walk %.2f" % k.walk_len, " attack %.2f hit %.2f" % [k.attack_len, k.hit], " ability %.2f" % ab)

func _drop(x) -> void:
	x.dead = true; st.units.erase(x)
	for q in st.bySide: q.erase(x)
