# Pictures and clips of how rarity and level show on the units (unit_looks.gd), from the battle's own view and camera.
#   godot --path . --rendering-driver opengl3 res://godot/battle/tools/looks_demo.tscn -- --out <dir> [--mode sheet|fight|crowd|bench]
#         [--units pikeman,paladin,winterguard_knight] [--calm] [--clip 6] [--size 1600x900] [--safe] [--full] [--aether <n>]
#         [--at 40,75]: which frames of a fight to keep
# sheet: each unit at levels 1, 3, 5, 7 and 10, standing and mid-blow, close up. fight: blue against red, those units at
# low, middle and high level in the normal battle framing (--clip: that many seconds of frames at 24 a second).
# rolls: each unit at one --level, a column for each roll from the worst to a flawless one (ROLLS). crowd, fight: --rolls
# gives the blue side's units rolls too, as likely as in a run (or --rolls top: one in three is a top roll).
# traits: each unit plain and with each trait (RUN.TRAITS), at one --level (--roll 0 to 6; --turn the way it faces, in degrees). --mode brawl: a fight in the normal framing
# with a trait on some squads (--tamed: and half of them tamed).
# split: each unit with Splitting falls (--with volatile: and that trait too), a picture --every seconds (0.05) of it.
# burst: a fight in the normal framing whose blue side has Splitting (--units, three: one of the first, two of each other); says when each splits
# tamed: each unit with a tamed one's collar (unit_collar.gd) in the battle's own view, half turned, facing right and left (--side 1: the red side's;
# --with <trait>: and that trait too; --anim attack --t 0.5: so far into that clip; --units all; --plain: without it). --row: all in one row (--real: as big as in a battle).
# champion: each unit beside itself as a champion, at one --level.
# pair: each unit at --level (and --roll 0 to 6, worst to flawless), as it is and as Aether beside it, close up. --aether: every n-th unit is an Aether one (1: all).
# buildings: each of --buildings, as it is and as Aether beside it, at --level. cardpics: their card pictures.
# --with <n>: every n-th unit has a trait, the five in turn.
# crowd: 60 units, all high level. bench: frame times with N units, plain against powerful.
extends Node

const Sim := preload("res://godot/sim/sim.gd")
const GD := preload("res://godot/sim/game_data.gd")
const L := preload("res://godot/battle/battle_lane.gd")
const Looks := preload("res://godot/battle/unit_looks.gd")
const View := preload("res://godot/battle/battle_view.tscn")

var view
var st: Dictionary
var a := {"--out": "user://looks", "--mode": "sheet", "--units": "ironhide,wyvern_rider,winterguard_knight", "--clip": "0", "--size": "1600x900", "--n": "60,120,200", "--level": "10"}
var _n := 0
var lv := {}                   # unit id -> [level, path, roll]
# one roll of each rank, worst to best
const ROLLS := [[-40, -40], [-20, -10], [0, 0], [10, 10], [25, 20], [35, 35], [40, 40]]

func _ready() -> void:
	GD.ensure()
	var args := OS.get_cmdline_user_args()
	for i in args.size():
		if args[i].begins_with("--"): a[args[i]] = args[i + 1] if i + 1 < args.size() and not args[i + 1].begins_with("--") else "1"
	var p: PackedStringArray = a["--size"].split("x")
	get_window().mode = Window.MODE_WINDOWED
	get_window().size = Vector2i(int(p[0]), int(p[1]))
	DirAccess.make_dir_recursive_absolute(a["--out"])
	view = View.instantiate(); add_child(view)
	view.auto_draw = false
	view.power.set_calm(a.has("--calm")); view.fx.calm = a.has("--calm")
	view.units.look_of = _look
	view.units.full_models = a.has("--full")
	if a.has("--safe"):
		view.units.set_safe(true); view.field.set_teams(["#2f7fd8", "#e39400"])
	st = Sim.newBattle(GD.BUILDINGS.slice(0, 6).map(func(b): return b.id), Sim.rollEnemy(3), {})
	Sim.startRound(st)
	st.units.clear(); st.bySide[0].clear(); st.bySide[1].clear()
	view.show_battle(st)
	view.camera.set_build_view(false, true); view.camera.reset_view(); view.camera.snap()
	await call("_" + a["--mode"])
	get_tree().quit()

func _def(slug: String) -> Dictionary:
	for b in GD.BUILDINGS + GD.COMMANDER_BUILDINGS:
		if b.get("unit") != null and String(b.unit.name).to_lower().replace(" ", "_") == slug: return b
	for q in GD.UNIQUE_BUILDINGS: if q.get("unit") != null and String(q.unit.name).to_lower().replace(" ", "_") == slug: return q
	for q in GD.SUMMONS.values(): if String(q.name).to_lower().replace(" ", "_") == slug: return {"id": "", "rarity": "Bronze", "faction": "Undead", "element": "Shadow", "unit": q}
	return {}

func _aether(b: Dictionary) -> Dictionary:
	return load("res://godot/run/run.gd").defFor({"id": b.id, "faction": b.faction, "element": GD.AETHER})

func _stage_def(slug: String) -> Dictionary:
	if a.has("--trait"):
		var b := _def(slug)
		return load("res://godot/run/run.gd").defFor({"id": b.id, "faction": b.faction, "element": b.element, "trait": a["--trait"]})
	return _aether(_def(slug)) if a.has("--aether") else _def(slug)

func _look(u) -> Looks.Look:
	var q: Array = lv.get(u.id, [1, null])
	var b := _def(String(u.name).to_lower().replace(" ", "_"))
	return Looks.make(b.get("rarity", "Bronze"), q[0], q[1], u.se, str(u.sf), q[2] if q.size() > 2 else null)

func _put(slug: String, side: int, pos: float, lat: float, level: int, path, roll = null, aether = null) -> Object:
	var b := _def(slug)
	_n += 1
	if aether == null: aether = a.has("--aether") and _n % int(a["--aether"]) == 0
	var spec: Dictionary = b.unit.duplicate(true)
	spec.hp = float(spec.hp) * 1.6
	var u = Sim.makeUnit(st, side, spec, pos, null, b.faction, GD.AETHER if aether else b.element, false, lat)
	if roll == null and side == 0 and a.has("--rolls"):
		roll = [(randi() % 17 - 8) * 5, (randi() % 17 - 8) * 5]
		if a["--rolls"] == "top" and lv.size() % 6 == 2: roll = ROLLS[6 if lv.size() % 12 == 2 else 5]
	lv[u.id] = [level, path, roll]
	if int(a.get("--with", "0")) and _n % int(a["--with"]) == 0: _trait(u, GD.RUN.TRAITS[(_n / int(a["--with"])) % GD.RUN.TRAITS.size()].id)
	return u

func _shot(name: String) -> void:
	await get_tree().process_frame
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(a["--out"].path_join(name + ".png"))

func _sheet() -> void:
	view.overlay.visible = false
	var slugs: PackedStringArray = a["--units"].split(",")
	var levels := [1, 3, 5, 7, 10]
	var cam := Camera3D.new(); cam.fov = 24; add_child(cam); cam.current = true
	for s in slugs:
		st.units.clear(); view.units.clear(); view.fx.clear(); view.power.clear()
		var b := _def(s)
		var gap := 3.0 if b.unit.kind in ["melee", "caster", "ranged"] and float(b.unit.get("rad", 0) if b.unit.get("rad") else 0) < 1.4 else 4.6
		var us := []
		for i in levels.size():
			var u = _put(s, 0, 50.0 + (i - 2) * gap / L.SX, 0.0, levels[i], null if levels[i] < 4 else ("A" if i % 2 == 0 else "B"))
			u.cd = 5.0; us.append(u)
		cam.position = Vector3(0, 1.4, 0) + Vector3(0, sin(0.36), cos(0.36)) * gap * 6.7
		cam.look_at(Vector3(0, 1.4 if gap < 4.0 else 2.0, 0))
		for r in 30: view.units.update(st, 0.05, 1.0, false); view.draw(0.05)
		for r in view.units.recs.values(): r.yaw = deg_to_rad(28)
		view.fx.clear(); view.power.clear()
		view.draw(0.0)
		await _shot("sheet_%s" % s)
		if a.has("--back"):
			for r in view.units.recs.values(): r.yaw = deg_to_rad(200)
			view.draw(0.0)
			await _shot("back_%s" % s)

func _rolls() -> void:
	view.overlay.visible = false
	var lvl := int(a["--level"])
	var cam := Camera3D.new(); cam.fov = 24; add_child(cam); cam.current = true
	var picks: Array = Array(a.get("--only", "0,1,2,3,4,5,6").split(",")).map(func(x): return int(x))
	for s in a["--units"].split(","):
		st.units.clear(); view.units.clear(); view.fx.clear(); view.power.clear()
		var b := _def(s)
		var gap := 2.7 if b.unit.kind in ["melee", "caster", "ranged"] and float(b.unit.get("rad", 0) if b.unit.get("rad") else 0) < 1.4 else 4.2
		for i in picks.size():
			var u = _put(s, 0, 50.0 + (i - (picks.size() - 1) / 2.0) * gap / L.SX, 0.0, lvl, null if lvl < 4 else "A", ROLLS[picks[i]])
			u.cd = 5.0
		cam.position = Vector3(0, 1.5, 0) + Vector3(0, sin(0.36), cos(0.36)) * gap * picks.size() * 1.22
		cam.look_at(Vector3(0, 1.4 if gap < 4.0 else 2.0, 0))
		for r in 30: view.units.update(st, 0.05, 1.0, false); view.draw(0.05)
		for r in view.units.recs.values(): r.yaw = deg_to_rad(28)
		view.fx.clear(); view.power.clear()
		view.draw(0.0)
		if float(a["--clip"]) > 0:
			for f in int(float(a["--clip"]) * 24): view.draw(0.0); await _shot("f%04d" % f)
		else: await _shot("rolls_%s_%d" % [s, lvl])

# a unit's trait, as the rules give it
func _trait(u, id: String) -> void:
	var t = load("res://godot/run/run.gd").TRAIT(id)
	if t == null: return
	Sim.setTraits(u, u.traits.merged(t.gives, true))
	if u.traits.has("shielded"): u.shield = float(u.traits.shielded)

func _traits() -> void:
	view.overlay.visible = a.has("--badges")
	var cam := Camera3D.new(); cam.fov = 24; add_child(cam); cam.current = true
	var ids: Array = [""] + GD.RUN.TRAITS.map(func(t): return t.id); var level := int(a["--level"]) if a["--level"] != "10" else 1
	for s in a["--units"].split(","):
		st.units.clear(); view.units.clear(); view.fx.clear(); view.power.clear()
		var b := _def(s); var tall: float = view.units.kind(s).crown
		var gap: float = clampf(tall * 1.35, 2.6, 4.8) if not b.unit.kind in ["flying", "siege"] else 5.0
		for i in ids.size():
			var u = _put(s, 0, 50.0 + (i - (ids.size() - 1) / 2.0) * gap / L.SX, 0.0, level, null if level < 4 else "A", ROLLS[int(a["--roll"])] if a.has("--roll") else null)
			u.cd = 5.0; _trait(u, ids[i])
		var mid := Vector3(0, tall * 0.62 if b.unit.kind != "flying" else tall * 0.75, 0)
		cam.position = mid + Vector3(0, sin(0.45), cos(0.45)) * gap * ids.size() * (1.42 if get_window().size.x < get_window().size.y * 3.2 else 1.0)
		cam.look_at(mid)
		for r in 30: view.units.update(st, 0.05, 1.0, false); view.draw(0.05)
		for r in view.units.recs.values(): r.yaw = deg_to_rad(float(a.get("--turn", "28")))
		view.fx.clear(); view.power.clear()
		view.draw(0.0)
		await _shot("traits_%s" % s)

# each unit falls and splits, seen close: its pictures side by side in time (--every seconds)
func _split() -> void:
	var cam := Camera3D.new(); cam.fov = 24; add_child(cam); cam.current = true
	var gap: float = float(a.get("--every", "0.05")); var level := int(a["--level"]) if a["--level"] != "10" else 1
	for s in a["--units"].split(","):
		st.units.clear(); st.bySide[0].clear(); st.fx.clear(); view.units.clear(); view.fx.clear(); view.power.clear()
		var u = _put(s, 0, 50.0, 0.0, level, null if level < 4 else "A")
		u.cd = 9.0; _trait(u, "splitting"); if a.has("--with"): _trait(u, a["--with"])
		if a.has("--champion"): u.champion = true
		var tall: float = view.units.kind(s).crown * view.units.kind(s).scale * (1.5 if a.has("--champion") else 1.0)
		var mid := Vector3(0, tall * 0.5, 0)
		cam.position = mid + Vector3(0, sin(0.55), cos(0.55)) * maxf(9.0, tall * 4.6); cam.look_at(mid)
		st.phase = "combat"
		for i in 12: st.t += 0.05; view.draw(0.05)
		Sim.kill(st, u, null, null)
		st.units = st.units.filter(func(x): return not x.dead)
		for i in 14:
			st.t += gap; view.draw(gap)
			for f in st.fx: f.t -= gap
			st.fx = st.fx.filter(func(f): return f.t > 0)
			await _shot("split_%s_%02d" % [s, i])

func _burst() -> void:
	seed(int(a.get("--seed", "7")))
	var lvl := int(a["--level"]) if a["--level"] != "10" else 1
	var mine: Array = Array(a["--units"].split(","))
	for i in mine.size():
		for j in (1 if i == 0 else 2):
			var u = _put(mine[i], 0, 45.5 - j * 1.6, [0.0, -6.4, 5.4][i] + (j % 2) * 1.4, lvl, "A" if lvl >= 4 else null, [0, 0])
			u.src = 1000 + i; _trait(u, "splitting"); u.hp *= float(a.get("--big", "0.33")) if i == 0 else [0.4, 0.22][j]      # they fall one after another
			if a.has("--with"): _trait(u, a["--with"])
	for q in [["ironhide", 0.4, 1], ["wight", -6.0, 1], ["wight", 6.0, 1]]:
		for j in q[2]: _put(q[0], 1, 53.5 + j * 1.4, q[1] + (j % 2) * 1.6, 3, null).dmg *= float(a.get("--hard", "1.6"))
	view.fx.heard.connect(func(k, at): if k == "split": print("splits at %.2f s, %s" % [view._t, view.camera.unproject_position(at)]))
	view._t = 0.0
	await _film()

func _slugs() -> Array:
	if a["--units"] != "all": return Array(a["--units"].split(","))
	var out := []
	for u in (GD.BUILDINGS + GD.COMMANDER_BUILDINGS + GD.UNIQUE_BUILDINGS).filter(func(b): return b.get("unit") != null).map(func(b): return b.unit) + GD.SUMMONS.values():
		var s := String(u.name).to_lower().replace(" ", "_")
		if not s in out: out.append(s)
	return out

func _tamed() -> void:
	view.overlay.visible = false
	var look: Dictionary = load("res://godot/battle/battle_camera.gd").lane_look(16.0 / 9.0)
	var cam := Camera3D.new(); cam.fov = 12; add_child(cam); cam.current = true
	var level := int(a["--level"]) if a["--level"] != "10" else 1; var side := int(a.get("--side", "0"))
	var out := Vector3(-cos(look.el) * cos(look.az), sin(look.el), cos(look.el) * sin(look.az)); var right := Vector3.UP.cross(out).normalized()
	var rows: Array = [_slugs()] if a.has("--row") else _slugs().map(func(s): return [s])
	for row in rows:
		for turn in ([90, -90] if a.has("--row") else [0]):
			st.units.clear(); view.units.clear(); view.fx.clear(); view.power.clear()
			var x := 0.0; var tall := 0.0; var low := 9.0; var at := {}; var yaw := {}
			for s in row:
				var k = view.units.kind(view.units.slug_of(_def(s).unit)); var box: AABB = k.ink.box if k.ink else AABB(Vector3(-1, 0, -1), Vector3(2, k.crown, 2))
				var w: float = minf(maxf(box.size.x, box.size.z) * 0.5 + 0.4, k.crown * (0.62 if box.position.y < 0.9 else 0.5)) * k.scale
				tall = maxf(tall, k.crown * k.scale + 0.7); low = minf(low, maxf(0.0, box.position.y - 0.4) * k.scale)
				for y in ([turn] if a.has("--row") else [28, 90, -90]):
					var u = _put(s, side, 50.0, 0.0, level, null if level < 4 else "A")
					u.cd = 5.0; x += w; at[u.id] = x; x += w; yaw[u.id] = y
					u.tamed = not a.has("--plain")
					if a.has("--with"): _trait(u, a["--with"])
			for i in 30: view.units.update(st, 0.05, 1.0, false); view.draw(0.05)
			for r in view.units.recs.values():
				var p: Vector3 = right * (at[r.id] - x * 0.5)
				r.yaw = deg_to_rad(yaw[r.id]) + (atan2(right.x, right.z) - PI / 2 if absf(yaw[r.id]) == 90 else 0.0); r.px = p.x; r.cx = p.x; r.pz = p.z; r.cz = p.z; r.ox = 0.0; r.oz = 0.0; r.t = 0.0
				if a.has("--anim"): view.units.play_ability(r.id, a["--anim"]); r.abil_t = 0.0
			view.fx.clear(); view.power.clear()
			view.units.update(st, 0.0, 1.0, false)
			if a.has("--anim"): for i in 20: view.units.update(st, float(a.get("--t", "0.4")) / 20.0, 1.0, false)
			for r in view.units.recs.values(): r.yaw = deg_to_rad(yaw[r.id]) + (atan2(right.x, right.z) - PI / 2 if absf(yaw[r.id]) == 90 else 0.0)
			var mid := Vector3(0, (tall + low) * 0.5, 0); var asp := float(get_window().size.x) / get_window().size.y
			cam.position = mid + out * maxf(x / asp, tall - low) * 0.5 / tan(deg_to_rad(6.0))
			if a.has("--row") and a.has("--real"): cam.position = mid + out * 34.0 * tan(deg_to_rad(look.fov * 0.5)) / tan(deg_to_rad(6.0))
			cam.look_at(mid)
			view.draw(0.0)
			await _shot("tamed_%s" % (row[0] if not a.has("--row") else ("right" if turn > 0 else "left")))

func _brawl() -> void:
	seed(int(a.get("--seed", "7")))
	a["--level"] = a["--level"] if a["--level"] != "10" else "1"
	var lvl := int(a["--level"])
	var mine := [["earthshaker", "thorns", 1], ["frost_wolf", "vampiric", 3], ["ember_archer", "freezing", 3], ["pikeman", "shielded", 3], ["grunt", "volatile", 4], ["paladin", "", 3]]
	var theirs := [["ironhide", 2], ["wight", 3], ["cinder_ghoul", 3], ["rimefiend", 2], ["grunt", 4], ["nightblade", 3]]
	for i in mine.size():
		for j in mine[i][2]:
			var u = _put(mine[i][0], 0, (39.0 if mine[i][0] == "ember_archer" else 45.5) - j * 1.1, (i - 2.5) * 2.7 + (j % 2) * 1.2, lvl, "A" if lvl >= 4 else null, [0, 0])
			u.src = 1000 + i; u.maxHp *= 1.5; u.hp = u.maxHp; _trait(u, mine[i][1])
			if a.has("--tamed") and i % 2 == 1: u.tamed = true
	for i in theirs.size():
		for j in theirs[i][1]: _put(theirs[i][0], 1, 55.0 + j * 1.2 + (6 if theirs[i][0] == "rimefiend" else 0), (i - 2.5) * 2.7 + (j % 2) * 1.2, 1, null)
	await _film()

# each unit beside itself as a champion (the Champion's Dais), first standing, then as the blow lands
func _champion() -> void:
	view.overlay.visible = false
	var cam := Camera3D.new(); cam.fov = 24; add_child(cam); cam.current = true
	var slugs: PackedStringArray = a["--units"].split(",")
	var lvl := int(a["--level"])
	st.units.clear(); view.units.clear()
	for i in slugs.size():
		for j in 2:
			var u = _put(slugs[i], 0, 50.0 + ((i - (slugs.size() - 1) / 2.0) * 6.6 + [-1.7, 1.2][j]) / L.SX, 0.0, lvl, "A" if lvl >= 4 else null)
			u.cd = 5.0
			if j: u.champion = true; u.rad = 1.6
	cam.position = Vector3(0, 1.8, 0) + Vector3(0, sin(0.42), cos(0.42)) * maxf(13.0, 11.0 * slugs.size())
	cam.look_at(Vector3(0, 1.7, 0))
	for r in 30: view.units.update(st, 0.05, 1.0, false); view.draw(0.05)
	for pose in ["stand", "blow"]:
		for r in view.units.recs.values():
			r.yaw = deg_to_rad(38)
			if pose == "blow": r.cd = 0.0; r.u.cd = r.u.ivl     # its cooldown jumps back up: the blow lands now
		if pose == "blow":
			for i in 3: view.units.update(st, 0.015, 1.0, false)     # and the clip blends in
		view.fx.clear(); view.draw(0.0)
		await _shot("champion_" + pose)

func _pair() -> void:
	view.overlay.visible = false
	var cam := Camera3D.new(); cam.fov = 24; add_child(cam); cam.current = true
	for s in a["--units"].split(","):
		st.units.clear(); view.units.clear(); view.fx.clear(); view.power.clear()
		var b := _def(s); var level := int(a["--level"]); var big: bool = b.unit.kind in ["siege", "flying"] or float(b.unit.get("rad", 0) if b.unit.get("rad") else 0) >= 1.4
		var gap := 4.4 if big else 3.0
		for i in 2:
			var u = _put(s, int(a.get("--side", "0")), 50.0 + (i - 0.5) * gap / L.SX, 0.0, level, null if level < 4 else "A", ROLLS[int(a["--roll"])] if a.has("--roll") else null, i == 1)
			u.cd = 5.0
		cam.position = Vector3(0, 1.2, 0) + Vector3(0, sin(0.45), cos(0.45)) * gap * 3.4
		cam.look_at(Vector3(0, 1.25 if not big else 1.8, 0))
		for r in 30: view.units.update(st, 0.05, 1.0, false); view.draw(0.05)
		for r in view.units.recs.values(): r.yaw = deg_to_rad(28)
		view.fx.clear(); view.power.clear()
		view.draw(0.0)
		await _shot("pair_%s_%d" % [s, level])

func _buildings() -> void:
	view.overlay.visible = false; view.set_base_box(Rect2(-14, -14, 28, 28))
	for n in view.field.get_children(): if n.name.begins_with("Road"): n.visible = false
	var BM := load("res://godot/battle_ui/building_models.gd"); var S: float = load("res://godot/battle_ui/base_board.gd").BASE_S
	var stage := Node3D.new(); view.add_child(stage); stage.position = Vector3(0, 0, 60)      # clear grass
	var cam := Camera3D.new(); cam.fov = 24; add_child(cam); cam.current = true
	var level := int(a["--level"])
	for id in a.get("--buildings", "h_light,o_fire,u_shadow,b_fire").split(","):
		for c in stage.get_children(): c.free()
		var top := 1.0; var w := float(GD.DEF[id].w)
		for i in 2:
			var def: Dictionary = GD.DEF[id] if i == 0 else _aether(GD.DEF[id])
			var m: Node3D = BM.model(def, {"lv": level, "team": int(a.get("--side", "0")), "path": null if level < 4 else "A", "full": a.has("--full")})
			m.scale = Vector3.ONE * S; m.position.x = (i - 0.5) * (w + 0.7) * S; stage.add_child(m)
			top = float(m.get_meta("top")) * S
			BM.animate(m, 0.6)
		var t := stage.position + Vector3(0, top * 0.42, 0)
		cam.position = t + Vector3(0, sin(0.62), cos(0.62)) * maxf((w * 2 + 1.6) * S * 0.7, (top + 2.5) * 1.1) / (2 * tan(deg_to_rad(12)))
		cam.look_at(t)
		view.draw(0.0)
		for i in 3: await get_tree().process_frame
		await _shot("building_%s_%d" % [id, level])

func _cardpics() -> void:
	view.visible = false; view.overlay.visible = false
	var cl := CanvasLayer.new(); cl.layer = 9; add_child(cl)
	var bg := ColorRect.new(); bg.color = Color("#efe2c4"); bg.set_anchors_preset(Control.PRESET_FULL_RECT); cl.add_child(bg)
	var P: Node = load("res://godot/ui/core/pictures.gd").new(); add_child(P)
	var x := 10.0
	for id in a.get("--buildings", "h_light,o_fire,u_shadow,b_fire").split(","):
		for i in 2:
			var r := TextureRect.new(); r.position = Vector2(x, 10 + i * 230); bg.add_child(r)
			r.texture = P.picture(GD.DEF[id] if i == 0 else _aether(GD.DEF[id]))
		x += 262
	while P.pending(): await get_tree().process_frame
	await _shot("cardpics")

func _draw(dt: float) -> void:
	st.t += dt
	view.draw(maxf(dt, 0.0))
	view.camera.snap()

func _fight() -> void:
	seed(5)
	var slugs: PackedStringArray = a["--units"].split(",")
	var levels := [2, 5, 10]
	for i in slugs.size():
		for j in 3:
			for side in 2:
				var x := 43.0 - j * 3.5 if side == 0 else 57.0 + j * 3.5
				_put(slugs[(i + j) % slugs.size()], side, x, (i - (slugs.size() - 1) / 2.0) * 4.2, levels[(i + (j if side == 0 else 2 - j)) % 3], ["A", "B"][(i + j + side) % 2])
	await _film()

# one unit at levels 2, 5 and 10 (far to near), each striking its own plain, very sturdy opponent; with --rolls, at one
# --level with its worst, an average, a top and a flawless roll
func _duel() -> void:
	seed(4)
	var s: String = a["--units"].get_slice(",", 0)
	var far: bool = float(_def(s).unit.rng) > 5
	var rolls: bool = a.has("--rolls")
	for i in 4 if rolls else 3:
		var lat := (i - 1.5) * 3.6 if rolls else (i - 1) * 4.4
		var u = _put(s, 0, 47.5 if not far else 41.0, lat, int(a["--level"]), "A" if int(a["--level"]) >= 4 else null, ROLLS[[0, 2, 5, 6][i]]) if rolls else _put(s, 0, 47.5 if not far else 41.0, lat, [2, 5, 10][i], [null, "A", "B"][i])
		var e = _put("pikeman", 1, 52.0, lat, 1, null)
		u.hp = 1e6; u.maxHp = 1e6; e.hp = 1e6; e.maxHp = 1e6; e.dmg = 0.0; e.spd = 0.0; e.traits = {}; u.lat = lat; e.lat = lat
	a["--zoom"] = a.get("--zoom", "0.34")
	await _film()

# the building sheets' little stage (unit_stage.gd) at levels 1, 5 and 10: stills on top, one moving below
func _cards() -> void:
	view.visible = false; view.overlay.visible = false
	var cl := CanvasLayer.new(); cl.layer = 9; add_child(cl)
	var bg := ColorRect.new(); bg.color = Color("#efe2c4"); bg.set_anchors_preset(Control.PRESET_FULL_RECT); cl.add_child(bg)
	var Stage := load("res://godot/ui/core/unit_stage.gd")
	var off := Control.new(); off.position = Vector2(-50, -50); bg.add_child(off)   # nobody points here, so the stills stay still
	var x := 20.0
	for s in a["--units"].split(","):
		var y := 20.0
		for lv_ in [1, 5, 10]:
			var c: Control = Stage.new().setup(_stage_def(s), off, lv_, null if lv_ < 4 else "A")
			c.position = Vector2(x, y); c.size = Vector2(236, 184); bg.add_child(c); y += 200
		x += 250
	var m: Control = Stage.new().setup(_stage_def(a["--units"].get_slice(",", 0)), null, 10, "B")
	m.position = Vector2(20, 640); m.size = Vector2(236, 184); bg.add_child(m)
	var k := get_window().size.x / 1920.0
	var im := Image.create(236 * 6, 184, false, Image.FORMAT_RGBA8)
	for f in 170:
		await get_tree().process_frame
		if f % 6 == 0 and f / 6 > 18 and f / 6 <= 24:
			await RenderingServer.frame_post_draw
			var g := get_viewport().get_texture().get_image(); g.convert(Image.FORMAT_RGBA8)
			im.blit_rect(g, Rect2i(Vector2i(Vector2(20, 640) * k), Vector2i(236, 184)), Vector2i(236 * (f / 6 - 19), 0))
	await _shot("cards")
	im.save_png(a["--out"].path_join("cards_live.png"))

func _crowd() -> void:
	seed(5)
	_fill(int(a["--n"].get_slice(",", 0)))
	await _film()

func _fill(n: int) -> void:
	var defs := GD.BUILDINGS.filter(func(b): return b.get("unit") != null)
	var levels := [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
	while st.units.size() < n:
		var i: int = st.units.size(); var side := i % 2
		var b: Dictionary = defs[randi() % defs.size()]
		_put(String(b.unit.name).to_lower().replace(" ", "_"), side, randf_range(24, 47) if side == 0 else randf_range(53, 76), randf_range(-6, 6), int(a["--level"]) if a["--level"] != "mix" else levels[randi() % 10], ["A", "B"][randi() % 2])

# the battle's own rules run the fight; the pictures come every clip frame, or a few stills
func _film() -> void:
	var secs := float(a["--clip"])
	var fps := int(a.get("--fps", "24"))
	var dt := 1.0 / fps
	var n := int((secs if secs > 0 else float(a.get("--secs", "6"))) * fps)
	var acc := 0.0
	var stills: PackedStringArray = a.get("--at", "40,75,110,140").split(",")
	if a.has("--zoom"): view.camera.zoom = float(a["--zoom"])
	view.camera.centre_on(Vector3.ZERO); view.camera.snap()
	var near_ := Vector3.ZERO
	if a.has("--closer"): view.camera.zoom = 0.27; view.camera.centre_on(Vector3(-2.0, 0, -2.6)); near_ = view.camera.pan
	for f in n:
		acc += dt
		while acc >= L.DT and st.phase == "combat":
			Sim.tick(st, L.DT); acc -= L.DT
		view.alpha = acc / L.DT
		if a.has("--closer"):      # from the usual view to a close one, that many seconds in
			var k := smoothstep(0.0, 1.5, f * dt - float(a["--closer"]))
			view.camera.zoom = lerpf(1.0, 0.27, k); view.camera.pan = Vector3.ZERO.lerp(near_, k); view.camera.snap()
		view.draw(dt)
		if secs > 0: await _shot("f%04d" % f)
		elif str(f) in stills: await _shot("%s_%d" % [a["--mode"], f])

func _bench() -> void:
	view.auto_draw = false
	for n in a["--n"].split(","):
		for powered in [false, true]:
			a["--level"] = "10" if powered else "1"
			seed(5)
			st.units.clear(); st.bySide[0].clear(); st.bySide[1].clear(); view.units.clear(); view.fx.clear()
			var us := 0; var tr := 0; var ov := 0; var frames := 0; var t0 := 0
			for f in 60:
				_fill(int(n))
				if f % 3 == 0: Sim.tick(st, L.DT)
				view.alpha = (f % 3) / 3.0
				if f == 20: t0 = Time.get_ticks_usec()
				view.draw(1.0 / 60.0)
				if f >= 20: us += view.cpu_usec; tr += view.units.traits.usec; ov += view.overlay.draw_usec; frames += 1
				await get_tree().process_frame
			var wall := Time.get_ticks_usec() - t0
			print("%s units, %s: scripts %.2f ms a frame (traits %.2f), bars %.2f ms, frame %.1f ms, draw calls %d, triangles %d, glows %d" % [n, "all level 10" if powered else "all level 1", us / 1000.0 / frames, tr / 1000.0 / frames, ov / 1000.0 / frames, wall / 1000.0 / frames,
				Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME), view.fx.glow.n])
	print("on ", RenderingServer.get_video_adapter_name())
