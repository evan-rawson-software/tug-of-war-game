# The elements' attack effects, to look at and to measure. Nothing here calls the effects: units strike and shots land by the battle's own
# rules, and the battle's own view draws what comes of it, so this shows what a player sees and runs on any version of them.
#   godot --path . --rendering-driver opengl3 res://godot/battle/tools/element_demo.tscn -- --art=ink --mode row|crowd|bench --out <dir>
#         [--size 1600x900] [--calm] [--seed 5] [--clip <seconds>, every frame, at --fps 30, as --fmt jpg|png; --only 60-120: just those of
#         its frames, so that several runs can share a clip] [--at 40,75: which frames to keep instead]
# row: the six elements side by side, all striking at the same moment, each a very sturdy opponent that doesn't hit back. The view is the
#   battle's, turned so that the row lies straight across the screen and as near as it can be with everybody in it.
#         [--what melee|arrow|orb|stone] [--unit <any unit>] [--foe cobblekin] [--level 5 | --levels 1,10: a row for each, the first the farthest]
#         [--elements Fire,Frost] [--aether: the seventh too] [--labels] [--ivl <seconds between blows>]
#         [--zoom 0.3: a battle's own is 1] [--real: as near, and from where, a battle is seen] [--bars] [--traits: the unit keeps its own]
#   Without --clip or --at: stills --after 1,3,6,10,16 frames from when the second blow lands (a level 4 unit and up: every few of them is a flourish).
# crowd: --n 80 units of every kind and element, as the game has it. [--level mix|1..10] [--tough 8: times their health] [--skip 1.5: seconds
#   of the fight before the first picture] [--zoom]
# bench: how long a frame takes with --n 60,120,200 units that can't fall, --level 1,mix,10: --frames 30 for each after --warm 60 more. Medians count.
#   Without a graphics card the units' models take nearly all of a picture's time and hide what the effects add to it. So the pictures timed show
#   the effects alone (fx and power; what the view's own scripts took is left out), and only --whole 2 more have the units, the land and the bars, too,
#   those with the scripts. The sun's shadows are off (--shadows: on; the effects cast none).
extends Node

const Sim := preload("res://godot/sim/sim.gd")
const GD := preload("res://godot/sim/game_data.gd")
const L := preload("res://godot/battle/battle_lane.gd")
const Looks := preload("res://godot/battle/unit_looks.gd")
const View := preload("res://godot/battle/battle_view.tscn")

# (a Grunt bends over whom it strikes, and its cape hides the blow)
const STRIKER := {"melee": "nightblade", "arrow": "ember_archer", "orb": "flame_adept", "stone": "bonehurler"}
const FOE := "cobblekin"      # short and stout: it hides little
const IVL := {"melee": 1.0, "arrow": 1.2, "orb": 1.2, "stone": 2.0}      # seconds between blows: long enough for one effect to be gone before the next
const GAP := {"melee": 4.4, "arrow": 5.0, "orb": 5.0, "stone": 5.6}      # metres from one column to the next
# where a striker stands from its opponent: up the screen and to the left, so that neither the shot nor what the blow does is behind anybody.
# In lane units for a shooter, alone or with a second row; for the others only which way, as they stand as near as their reach
const FROM := [Vector2(-7.0, -6.0), Vector2(-7.0, -4.0)]
const BESIDE := Vector2(-0.88, -0.47)
const DEEP := 8.2        # lane units across from one row to the next
const NEVER := 1e9       # seconds: a round that doesn't end, an opponent's next blow

var view
var st: Dictionary
var a := {"--out": "user://elements", "--mode": "row", "--what": "melee", "--clip": "0", "--fps": "30", "--fmt": "jpg", "--seed": "5"}
var lv := {}             # unit id -> [rarity, level, path]
var _defs := {}          # a unit's name as a slug -> its building

func _ready() -> void:
	GD.ensure()
	var args := OS.get_cmdline_user_args()
	for i in args.size():
		if args[i].begins_with("--"): a[args[i]] = args[i + 1] if i + 1 < args.size() and not args[i + 1].begins_with("--") else "1"
	if not a.has("--size"): a["--size"] = "1600x900"
	var p: PackedStringArray = a["--size"].split("x")
	get_window().mode = Window.MODE_WINDOWED
	get_window().size = Vector2i(int(p[0]), int(p[1]))
	DirAccess.make_dir_recursive_absolute(a["--out"])
	for b in GD.UNIQUE_BUILDINGS + GD.COMMANDER_BUILDINGS + GD.BUILDINGS:
		if b.get("unit") != null: _defs[slug(b.unit.name)] = b
	view = View.instantiate(); add_child(view)
	view.auto_draw = false
	view.set_access(a.has("--calm"), false)
	view.units.look_of = func(u): return Looks.make(lv[u.id][0], lv[u.id][1], lv[u.id][2], u.se, str(u.sf)) if lv.has(u.id) else Looks.make("Bronze", 1, null, u.se, str(u.sf))
	if a["--mode"] in ["row", "crowd", "bench"]: await call("_" + a["--mode"])
	else: push_error("--mode row, crowd or bench")
	get_tree().quit()

static func slug(n) -> String: return String(n).to_lower().replace(" ", "_")

# an empty lane in the middle of a round that never ends, between towers that never fall. The same one every time: the rules' dice come from its seed
func _battle() -> void:
	seed(int(a["--seed"]))
	st = Sim.newBattle(GD.BUILDINGS.slice(0, 6).map(func(b): return b.id), Sim.rollEnemy(3), {})
	Sim.startRound(st)
	st.units.clear(); st.bySide[0].clear(); st.bySide[1].clear(); st.fx.clear(); st.shots.clear()
	for s in st.sides.slice(0, 2): s.placed.clear(); s.towerHp = NEVER; s.towerMaxHp = NEVER; Sim.recount(s)      # nobody has a bonus either: it would add its own lightning or fire
	Sim.indexUnits(st); st.posIndex.load(st); st.posIndex.roundTime = NEVER
	lv.clear()
	view.show_battle(st)
	view.camera.set_build_view(false, true); view.camera.reset_view(); view.camera.snap()

func _put(b: Dictionary, side: int, pos: float, lat: float, el, level: int, path) -> Object:
	var u = Sim.makeUnit(st, side, b.unit.duplicate(true), pos, null, b.faction, el, false, lat)
	lv[u.id] = [b.rarity, level, path if level >= 4 else null]
	return u

func _path() -> String: return ["A", "B"][randi() % 2]

# ---------- row ----------
func _row() -> void:
	_battle()
	var what: String = a["--what"]
	if not STRIKER.has(what): push_error("--what melee, arrow, orb or stone"); return
	var who: String = a.get("--unit", STRIKER[what])
	if not _defs.has(who) or not _defs.has(a.get("--foe", FOE)): push_error("no such unit"); return
	var b: Dictionary = _defs[who]; var f: Dictionary = _defs[a.get("--foe", FOE)]
	var els := Array(a["--elements"].split(",")) if a.has("--elements") else GD.ELEMENTS.duplicate()
	if a.has("--aether"): els.append(GD.AETHER)
	var levels := Array(a.get("--levels", a.get("--level", "5")).split(",")).map(func(x): return int(x))
	var near: bool = float(b.unit.rng) <= 4.0
	var gap: float = float(a.get("--gap", GAP[what if near == (what == "melee") else ("melee" if near else "arrow")])) / L.SX
	var mid: float = st.laneLen / 2.0
	var strikers := []; var rows := []      # each row's pairs: [striker, opponent]
	for j in levels.size():
		var lat := (j - (levels.size() - 1) / 2.0) * DEEP
		rows.append([])
		for i in els.size():
			var at := mid + (i - (els.size() - 1) / 2.0) * gap
			# the same remainder for all, whatever it is taken by: a unit's number says when it makes its flourish and its other blow (battle_units.gd _swing)
			st.nextUnit = 420 * (strikers.size() + 1)
			var u = _put(b, 0, at, lat, els[i], levels[j], "A")
			st.nextUnit += 210
			var e = _put(f, 1, at, lat, null, 1, null)
			for x in [u, e]:
				x.hp = NEVER; x.maxHp = NEVER; x.spd = 0.0; x.shield = 0.0; x.cloaked = false
				if x == e or not a.has("--traits"): Sim.setTraits(x, {})
			var way: Vector2 = BESIDE * u.reachOf(e) * 0.98 if near else FROM[mini(1, levels.size() - 1)]      # their middle is the column's
			u.pos = at + way.x / 2.0; e.pos = at - way.x / 2.0
			u.lat = lat + way.y / 2.0; e.lat = lat - way.y / 2.0
			u.ivl = float(a.get("--ivl", IVL[what])); u.cd = 1.0; e.cd = NEVER; e.dmg = 0.0
			if not near: u.rng = maxf(u.rng, 12.0)
			u.tg = e; e.tg = u; u.tt = NEVER; e.tt = NEVER      # each stays with its own, whoever else is as near
			strikers.append(u); rows[j].append([u, e])
	view.overlay.visible = a.has("--bars")
	Sim.indexUnits(st)
	for k in 20: view.draw(0.02)      # their first pose, before the clock runs: how tall they are is known from here on
	_frame(rows)
	if a.has("--labels"): _names(els, levels, rows)
	var blows := [0]
	view.units.attacked.connect(func(_t, _e, _from, _to, _n): if near: blows[0] += 1)
	view.fx.landed.connect(func(_t, _at): if not near: blows[0] += 1)
	await _film(blows, strikers.size())

# where a unit stands, so high over the ground; and how high its own look reaches: what stands out behind its shoulders from level 4 on, too
func _at(u, y := 0.0) -> Vector3: return view.way.at(u.pos, u.lat, y)
func _top(u) -> float:
	var r = view.units.recs[u.id]
	return maxf(view.units.top_of(r), r.kind.crown * r.kind.scale) * (1.0 + 0.07 * r.look.stage) + 0.3

# turned until the row lies across the screen, and as near as shows all of it
func _frame(rows: Array) -> void:
	var cam = view.camera; var pts := []
	for row in rows:
		for q in row:
			for u in q:
				var wide: float = view.units.kind(view.units.slug_of(u)).scale * (1.9 if u.kind in ["siege", "flying"] else 1.2)
				for x in [-wide, wide]: pts.append_array([_at(u) + Vector3(x, 0, 0.5), _at(u, _top(u) + (0.7 if a.has("--labels") else 0.0)) + Vector3(x, 0, 0)])
		if a.has("--labels") and rows.size() > 1: pts.append(_at(row[0][0]) + Vector3(-3.4, 0, 0))      # its level stands before it
	if a.has("--real"): cam.zoom = 1.0
	else:
		var right: Vector3 = cam.global_basis.x
		cam.turn = atan2(right.z, right.x)
		cam.zoom = float(a.get("--zoom", "0.22"))
	var sc := get_viewport().get_visible_rect().size
	cam.centre_on(_at(rows[0][0][0]).lerp(_at(rows.back().back()[1]), 0.5))
	while true:
		var box := Rect2(cam.goal_point(pts[0]), Vector2.ZERO)
		for p in pts: box = box.expand(cam.goal_point(p))
		cam.pan += (cam.ground_ahead(box.get_center()) - cam.ground_ahead(sc / 2.0)) * Vector3(1, 0, 1)
		if a.has("--real") or a.has("--zoom") or cam.zoom >= 1.0 or box.size.x < sc.x * 0.96 and box.size.y < sc.y * 0.9: break
		cam.zoom += 0.004
	cam.snap()

# the elements' names over the far row, and before each row its level
func _names(els: Array, levels: Array, rows: Array) -> void:
	var cl := CanvasLayer.new(); cl.layer = 9; add_child(cl)
	var put := func(s: String, p: Vector3, col: Color, size: int, mid: bool) -> void:
		var l := Label.new(); l.text = s; cl.add_child(l)
		l.add_theme_font_size_override("font_size", size); l.add_theme_color_override("font_color", col)
		l.add_theme_color_override("font_outline_color", Color("#1d1512")); l.add_theme_constant_override("outline_size", size / 3)
		var want := l.get_combined_minimum_size()
		l.position = view.camera.unproject_position(p) - Vector2(want.x * (0.5 if mid else 0.0), want.y)
	var h := get_viewport().get_visible_rect().size.y
	var top: float = rows[0].map(func(q): return _top(q[0])).max()
	for i in els.size(): put.call(els[i], _at(rows[0][i][0], top), Color(L.ECOL[els[i]]).lightened(0.15), int(h * 0.036), true)
	if levels.size() > 1: for j in levels.size(): put.call("Level %d" % levels[j], _at(rows[j][0][0], 0.2) + Vector3(-3.3, 0, 0), Color("#f6ecd6"), int(h * 0.028), false)

# ---------- crowd ----------
func _crowd() -> void:
	_battle()
	_fill(int(a.get("--n", "80")), a.get("--level", "mix"), float(a.get("--tough", "8")))
	if a.has("--zoom"): view.camera.zoom = float(a["--zoom"]); view.camera.centre_on(Vector3(L.wx(st.laneLen / 2.0), 0, 0)); view.camera.snap()
	for i in roundi(float(a.get("--skip", "1.5")) / L.DT): Sim.tick(st, L.DT); view.alpha = 1.0; view.draw(L.DT)
	await _film([0], 1)

# both teams, every kind in turn (shuffled), so every element strikes on both sides. Whoever strikes from far stands behind
func _fill(n: int, level: String, tough: float) -> void:
	var bag := []; var mid: float = st.laneLen / 2.0
	for i in n:
		if i % 2 == 0:      # one kind for each of the two teams
			if bag.is_empty(): bag = GD.BUILDINGS.filter(func(b): return b.get("unit") != null); bag.shuffle()
		var b: Dictionary = bag.back() if i % 2 == 0 else bag.pop_back()
		var back := 1.5 + float(b.unit.rng) * 0.75 + randf() * (3.0 + n * 0.04)
		var u = _put(b, i % 2, mid - back if i % 2 == 0 else mid + back, randf_range(-6.3, 6.3), b.element, randi_range(1, 10) if level == "mix" else int(level), _path())
		u.maxHp *= tough; u.hp = u.maxHp
	Sim.indexUnits(st)

# ---------- pictures ----------
# Only the frames that are kept get drawn (without a graphics card one takes most of a second), and each is told how much of the battle's time has
# gone by, or the shaders' own clock would run as slowly as the drawing does. So a clip is as smooth as the game, and one can be made in parts (--only)
func _shot(name_: String, gone: float) -> void:
	RenderingServer.force_draw(true, gone)
	var g := get_viewport().get_texture().get_image(); var to: String = a["--out"].path_join(name_ + "." + a["--fmt"])
	if a["--fmt"] == "jpg": g.save_jpg(to, 0.93)
	else: g.save_png(to)

# the rules run the fight in their own ticks and the drawing goes between them, as in the game. blows: how many have landed so far (a box with
# one number, counted by whoever knows), many: how many land at once
func _film(blows: Array, many: int) -> void:
	RenderingServer.render_loop_enabled = false
	var secs := float(a["--clip"]); var dt := 1.0 / int(a["--fps"]); var acc := 0.0; var unseen := 0.0
	var at := Array(a["--at"].split(",")) if a.has("--at") else []
	var after := Array(a.get("--after", "1,3,6,10,16").split(",")).map(func(x): return int(x)) if at.is_empty() and many > 1 or a.has("--after") else []
	if secs <= 0 and at.is_empty() and after.is_empty(): at = ["10", "40", "70", "100"]
	var last: int = roundi(secs / dt) if secs > 0 else (300 if after.size() else int(at.back()) + 1)
	var from := int(a.get("--only", "0-").get_slice("-", 0)); var to := int(a["--only"].get_slice("-", 1)) if a.has("--only") else last
	var first := -1
	for f in mini(last, to):
		acc += dt; unseen += dt
		while acc >= L.DT - 1e-9: Sim.tick(st, L.DT); acc -= L.DT
		view.alpha = clampf(acc / L.DT, 0.0, 1.0)
		view.draw(dt)
		await get_tree().process_frame      # the poses and the labels reach the renderer
		if first < 0 and blows[0] > many: first = f - 1
		var name_ := ""
		if secs > 0: name_ = "f%04d" % f if f >= from else ""
		elif str(f) in at: name_ = "%s_%03d" % [a["--mode"], f]
		elif first >= 0 and f - first in after: name_ = "%s_hit%02d" % [a["--mode"], f - first]
		if name_ != "": _shot(name_, unseen); unseen = 0.0
		if secs <= 0 and first >= 0 and after.size() and f - first >= after.max(): break
	print("%d blows seen, %d at a time" % [blows[0], many] if many > 1 else "%d units left" % st.units.size())

# ---------- bench ----------
func _bench() -> void:
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); Engine.max_fps = 0
	var frames := int(a.get("--frames", "30")); var warm := int(a.get("--warm", "60")); var whole := int(a.get("--whole", "2"))
	print("%s, %s, %s; seed %s; %d frames each after %d, and %d whole ones; milliseconds: median (mean)" % [RenderingServer.get_video_adapter_name(), RenderingServer.get_current_rendering_method(), a["--size"], a["--seed"], frames, warm, whole])
	print("units level |  view scripts  |  of them fx    | effects drawn alone: ms, calls, triangles | whole frame: ms, calls, triangles | glows")
	var t0 := Time.get_ticks_msec()
	view.sun.shadow_enabled = a.has("--shadows")
	# every model there is, on the lane once: what the first case would else pay for all of them
	_battle(); _fill(120, "10", 1.0)
	for i in 3: view.draw(L.DT); await get_tree().process_frame
	for n in a.get("--n", "60,120,200").split(","):
		for level in a.get("--level", "1,mix,10").split(","):
			_battle(); _fill(int(n), level, 1.0)
			for u in st.units: u.maxHp = NEVER; u.hp = NEVER
			for i in 40: Sim.tick(st, L.DT)      # two seconds of the fight nobody draws: they walk up to each other
			view.units.clear(); view.fx.clear(); view.power.clear()
			var cpu := []; var fx := []; var glows := []; var alone := [[], [], []]; var full := [[], [], []]
			for f in warm + frames + whole:
				if f % 3 == 0: Sim.tick(st, L.DT)
				view.alpha = (f % 3) / 3.0
				RenderingServer.render_loop_enabled = f >= warm - 3      # (the effects build up without a picture: it is the drawing that takes long)
				var all: bool = f >= warm + frames
				view.units.visible = all; view.field.visible = all; view.overlay.visible = all
				var t := Time.get_ticks_usec()
				view.draw(1.0 / 60.0)
				var mine: int = view.cpu_usec
				await get_tree().process_frame      # the picture has been drawn when this comes back
				if f < warm: continue
				var into := full if all else alone
				into[0].append(Time.get_ticks_usec() - t - (0 if all else mine)); into[1].append(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)); into[2].append(Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME))
				if not all: cpu.append(mine); fx.append(view.fx.fx_usec); glows.append(view.fx.glow.n)
			print("%5s %5s | %6.2f (%6.2f) | %6.2f (%6.2f) | %8.1f (%6.1f) %6d %10d         | %8.0f %6d %10d       | %5d%s" % [n, level, _mid(cpu) / 1000.0, _mean(cpu) / 1000.0, _mid(fx) / 1000.0, _mean(fx) / 1000.0,
				_mid(alone[0]) / 1000.0, _mean(alone[0]) / 1000.0, _mid(alone[1]), _mid(alone[2]), _mid(full[0]) / 1000.0, _mid(full[1]), _mid(full[2]), _mid(glows), "" if st.units.size() == int(n) else "  (%d units now)" % st.units.size()])
	print("took %.0f s" % ((Time.get_ticks_msec() - t0) / 1000.0))

static func _mid(x: Array) -> float:
	var y := x.duplicate(); y.sort()
	return (y[(y.size() - 1) / 2] + y[y.size() / 2]) / 2.0 if y.size() else 0.0
static func _mean(x: Array) -> float: return x.reduce(func(p, q): return p + q, 0.0) / maxi(1, x.size())
