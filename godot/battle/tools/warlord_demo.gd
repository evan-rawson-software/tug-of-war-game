# Pictures and clips of the Ashen Warlord (warlord.gd) in the battle's own view, played by the battle's own rules.
#   godot --path . --rendering-driver opengl3 res://godot/battle/tools/warlord_demo.tscn -- --art=warband --out <dir> --mode <mode>
#         [--cam battle|gate|close|front] [--clip 4] [--every 6] [--size 1600x900] [--calm] [--players 2] [--speed 1] [--n 40] [--zoom 0.5]
# Modes: emerge (his gate bursts and he walks out), walk (down an empty lane), blows (his two blows on sturdy dummies),
# stagger (the same, a quarter of his life gone every 1.5 s), die, crowd (n units of both sides round him), poses (a sheet
# of each of his clips, close up).
# --clip: that many seconds, a frame 24 times a second (f0000.png ...); else a still every `every` frames. The camera battle is the
# fight's normal framing, gate what the battle screen shows as the gate bursts, close and front near him.
extends Node

const Sim := preload("res://godot/sim/sim.gd")
const GD := preload("res://godot/sim/game_data.gd")
const L := preload("res://godot/battle/battle_lane.gd")
const Warlord := preload("res://godot/battle/warlord.gd")
const View := preload("res://godot/battle/battle_view.tscn")

var view
var st: Dictionary
var cam: Camera3D
var a := {"--out": "user://warlord", "--mode": "emerge", "--cam": "battle", "--clip": "0", "--every": "8", "--size": "1600x900", "--n": "40", "--players": "1", "--speed": "1"}

func _ready() -> void:
	GD.ensure()
	var args := OS.get_cmdline_user_args()
	for i in args.size():
		if args[i].begins_with("--"): a[args[i]] = args[i + 1] if i + 1 < args.size() and not args[i + 1].begins_with("--") else "1"
	var p: PackedStringArray = a["--size"].split("x")
	get_window().mode = Window.MODE_WINDOWED
	get_window().size = Vector2i(int(p[0]), int(p[1]))
	DirAccess.make_dir_recursive_absolute(a["--out"])
	seed(5)
	view = View.instantiate(); add_child(view)
	view.auto_draw = false; view.show_paused = false; view.show_banner = false
	view.power.set_calm(a.has("--calm")); view.fx.calm = a.has("--calm")
	cam = Camera3D.new(); cam.fov = 30; add_child(cam)
	_battle()
	await call("_" + a["--mode"])
	get_tree().quit()

func _battle() -> void:
	var extra := []
	for k in int(a["--players"]) - 1: extra.append({"ids": ["h_fire"], "enemy": Sim.rollEnemy(9 + k), "player": {}, "foe": {}})
	st = Sim.newBattle(["h_fire"], Sim.rollEnemy(5), {"coop": extra, "enemy": {"rules": {"warlord": true}, "towerHp": 1700}})
	st.enemy["name"] = "The Ashen Warlord"
	view.show_battle(st)
	view.camera.set_build_view(false, true); view.camera.reset_view(); view.camera.snap()
	Sim.startRound(st)

# a few of both sides on the lane, and then the blow that brings his tower to half its life
func _gate(units := 10) -> void:
	_fill(units)
	for i in 12: Sim.tick(st, L.DT); view.draw(L.DT)
	st.sides[1].towerHp = st.sides[1].towerMaxHp * float(GD.CFG.gateAt) - 1
	Sim.tick(st, L.DT)

# past all that: the next round has begun, and he is on an empty lane
func _fight(at := -1.0) -> void:
	_gate(0)
	view.draw(0.0)
	Sim.startRound(st)
	st.units = st.units.filter(func(u): return u.lord)
	for s in st.bySide: s.clear()
	Sim.indexUnits(st)
	if at >= 0: st.lord.pos = at
	view._gate_t = view.GATE_TIME; view.fx.clear(); view.units.clear()   # the fire is out
	view.draw(0.0)

func _dummy(side: int, pos: float, lat: float, hp := 1e6):
	var b: Dictionary = GD.DEF["h_earth"]
	var spec: Dictionary = b.unit.duplicate(true)
	spec.merge({"traits": {}, "sup": [], "feed": null, "dmg": 1.0, "spd": 0.0, "hp": hp}, true)
	return Sim.makeUnit(st, side, spec, pos, null, b.faction, b.element, false, lat)

func _fill(n: int, lo := 28.0, hi := 72.0) -> void:
	var defs := GD.BUILDINGS.filter(func(b): return b.get("unit") != null)
	for i in n:
		var b: Dictionary = defs[randi() % defs.size()]; var side := i % 2
		var spec: Dictionary = b.unit.duplicate(true); spec.hp = float(spec.hp) * 1.5
		var w := float(st.laneHalf) - 1.0
		Sim.makeUnit(st, side, spec, randf_range(lo, 48.0) if side == 0 else randf_range(52.0, hi), null, b.faction, b.element, false, randf_range(-w, w))

# ---------- the modes ----------
func _emerge() -> void:
	_gate()
	if a["--cam"] == "gate":
		view.camera.look_at_point(Vector3(L.TOWER_X[1] - 4.0, 0, -7.0), 0.55); view.camera.snap()
	await _film(4.5)

func _walk() -> void:
	_fight(70.0)
	await _film(4.0)

func _blows() -> void:
	_fight(54.0)
	for i in 3: _dummy(0, 48.5, (i - 1) * 1.9)
	await _film(6.0, func(_dt): st.lord.hp = st.lord.maxHp)

func _stagger() -> void:
	_fight(54.0)
	for i in 3: _dummy(0, 48.5, (i - 1) * 1.9)
	var t := [0.0]
	await _film(6.0, func(dt: float):
		t[0] += dt
		if t[0] >= 1.5: t[0] = 0.0; st.lord.hp -= st.lord.maxHp / 4.05; st.lord.hit = 0.15)

func _die() -> void:
	_fight(54.0)
	for i in 5: _dummy(0, 48.5, (i - 2) * 1.6)
	var t := [0.0]
	await _film(4.5, func(dt: float):
		t[0] += dt
		if t[0] >= 0.8 and st.phase == "combat": st.lord.hp = 0.0; st.lord.dead = true)

func _crowd() -> void:
	_fight(60.0)
	_fill(int(a["--n"]))
	await _film(7.0)

# every clip of his at six moments, on the gate's side of the lane
func _poses() -> void:
	_fight(50.0)
	view.overlay.visible = false
	for i in 8: view.draw(0.05)
	var r = view.units.recs[st.lord.id]
	r.age = 9.0
	for c in r.kind.clips:
		for i in 7:
			r.boss.emerged = false
			view.fx.clear(); view.power.clear(); view.draw(0.0)
			r.ap.play(c); r.ap.seek(float(r.kind.clips[c]) * i / 6.0, true)
			await _shot("%s_%d" % [c, i], true)

# ---------- filming ----------
func _film(secs: float, each := Callable()) -> void:
	var clip := float(a["--clip"])
	var dt := 1.0 / 24.0; var acc := 0.0
	if a.has("--zoom"): view.camera.zoom = float(a["--zoom"]); view.camera.centre_on(Vector3(L.wx(st.lord.pos) if st.get("lord") != null else 18.0, 0, 0))
	view.camera.snap()
	for f in int((clip if clip > 0 else secs) * 24):
		if each.is_valid(): each.call(dt)
		acc += dt * float(a["--speed"])
		while acc >= L.DT and st.phase == "combat":
			Sim.tick(st, L.DT); acc -= L.DT
		if st.phase != "combat": acc = L.DT
		view.alpha = acc / L.DT
		view.draw(dt)
		if clip > 0 or f % int(a["--every"]) == 0: await _shot("f%04d" % f)

func _shot(name: String, posed := false) -> void:
	_look()
	if not posed: await get_tree().process_frame
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(a["--out"].path_join(name + ".png"))

func _look() -> void:
	if a["--cam"] in ["battle", "gate"] : return
	var r = view.units.recs.get(st.lord.id) if st.get("lord") != null else null
	if r != null:
		var p := Vector3(r.x, 3.0, r.z)
		var from := Vector3(-0.55, 0.55, 0.8) if a["--cam"] == "close" else Vector3(-1.0, 0.18, 0.25)
		cam.look_at_from_position(p + from.normalized() * 15.0, p)
	cam.current = true
