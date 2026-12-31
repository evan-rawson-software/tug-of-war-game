# Sheets of what the Dragonkin and the Tidefolk do, from real fights at the battle's usual zoom (not a test):
#   xvfb-run -a -s "-screen 0 1920x1080x24" godot --path . --rendering-driver opengl3 -s godot/battle/tools/dragon_tide_shots.gd -- --out <dir> [--see kindle,tide] [--calm] [--dark] [--zoom 1] [--wide]
# Each picture is one effect (--zoom 0.5: from twice as near), at the moments its row in PLAYS gives (seconds after it starts). --wide: the whole screen instead of a cut
extends SceneTree

const CELL := Vector2i(470, 340)
const FOES := [["o_earth", 1, 6, -1.5, 5], ["o_earth", 1, 6.5, 1.5, 5], ["h_fire", 1, 13, 0.5, 5], ["o_light", 1, 8, 0, 5]]
# name: [what to wait for (an ability event or an fx kind; "" for the start), when, who: [building, side, metres ahead, lat, times its health, more traits]]
const PLAYS := {
	"kindle": ["kindle", [0.05, 0.2, 0.4], [["dr_shadow", 0, 3, 0, 5, {"kindle": 3.0}]] + FOES],
	"dread": ["dread", [0.1, 0.3, 0.5], [["t_earth", 0, 3, 0, 5, {"dread": 1.0}]] + FOES],
	"down": ["down", [0.06, 0.2, 0.4, 1.2, 3.1, 3.4], [["dr_storm", 0, 0, -3, 5, {}], ["e_frost", 1, 9, 3, 60, {}]]],
	"boil": ["boil", [0.06, 0.2, 0.42], [["t_fire", 0, 0, 0, 5, {"boil": 2.0}]] + FOES],
	"breath": ["breath", [0.1, 0.25, 0.45, 0.6], [["n_kaelith", 0, 3, 0, 3, {"breath": {"every": 3, "r": 3.5, "t": 3, "dps": 0.4}}]] + FOES],
	"scales": ["scales", [0.06, 0.16, 0.26], [["n_kaelith", 0, 3, 0, 3, {"scales": 0.3}]] + FOES],
	"wings": ["wings", [0.08, 0.2, 0.34, 0.5], [["n_kaelith", 0, 0, 0, 3, {"sneak": true, "wings": {"r": 4.0, "dps": 0.6}}], ["h_earth", 0, 4, 0, 9]] + FOES],
	"dragonform": ["dragonform", [0.1, 0.3, 0.6, 1.4, 2.2], [["n_kaelith", 0, 3, 0, 0.6, {"dragonForm": {"heal": 0.5, "mult": 1.5}}]] + FOES],
	"dragon": ["", [0.1, 0.35, 0.8, 1.6, 2.3], [["h_earth", 0, 0, 0, 5, {}], ["dr_storm", 0, 2, 3, 5, {}], ["dr_shadow", 0, 3, -2, 5]] + FOES],
	"wrath": ["", [0.3, 0.8, 1.4], [["dr_earth", 0, 3, 3, 1, {}], ["dr_shadow", 0, 3, 0, 3, {}], ["dr_shadow", 0, 3, -2, 3, {}]] + FOES],
	"sunthrow": ["sunthrow", [0.05, 0.14, 0.24, 0.32], [["dr_light", 0, 0, 0, 5, {}]] + FOES],
	"hoard": ["hoard", [0.08, 0.25, 0.5], [["dr_earth", 0, 3, 0, 0.35, {"hoardShare": 0.2}], ["dr_shadow", 0, 2, 2, 5], ["dr_shadow", 0, 2, -2, 5]] + FOES],
	"fury": ["fury", [0.06, 0.2, 0.4, 0.9], [["dr_shadow", 0, 3, 0, 0.3, {}], ["dr_shadow", 0, 2, 2, 5, {}], ["dr_shadow", 0, 2, -2, 5, {}], ["dr_shadow", 0, 1, 0.5, 5, {}]] + FOES],
	"moonmend": ["moonmend", [0.08, 0.25, 0.45], [["t_light", 0, -3, 0, 3, {}], ["t_earth", 0, 3, 1.5, 3, {}], ["t_earth", 0, 3, -1.5, 3, {}]] + FOES],
	"grasp": ["grasp", [0.1, 0.25, 0.45, 0.68], [["n_nereza", 0, -2, 0, 3, {"grasp": {"every": 8.0, "n": 3, "r": 32.0, "pull": 12.0}}], ["t_earth", 0, 3, 0, 9], ["h_fire", 1, 20, -2, 5], ["h_fire", 1, 21, 0, 5], ["h_fire", 1, 20, 3, 5]] + FOES],
	"kraken": ["kraken", [0.08, 0.2, 0.4, 0.75], [["n_nereza", 0, -4, 0, 3, {"kraken": {"every": 10.0, "n": 5, "mult": 0.1, "t": 1.0}}], ["t_earth", 0, 3, 0, 9]] + FOES],
	"tentacle": ["tentacle", [0.05, 0.14, 0.25, 0.34], [["n_nereza", 0, -4, 0, 3, {"splash": {"r": 3.0, "pct": 0.5}, "tentacle": true}], ["t_earth", 0, 3, 0, 9]] + FOES],
	"tide": ["tide", [0.35, 0.6, 0.85], [["t_earth", 0, 3, 0, 5], ["c_pier", 0, 3, 2, 5], ["c_pier", 0, 3, -2, 5]] + FOES],
	"high": ["tide", [0.35, 0.6, 0.85], [["t_earth", 0, 3, 0, 5], ["c_pier", 0, 3, 2, 5], ["c_pier", 0, 3, -2, 5]] + FOES],
	"wave": ["wave", [0.25, 0.45, 0.6, 0.8, 1.2], [["t_earth", 0, 3, 0, 5], ["c_pier", 0, 3, 2, 5, {}], ["c_pier", 0, 3, -2, 5, {}]] + FOES],
}

var Sim; var GD; var L
var view; var st: Dictionary; var acc := 0.0
var args := OS.get_cmdline_user_args()

func _initialize() -> void: _go.call_deferred()

func opt(k: String, d := "") -> String:
	var i := args.find(k)
	return args[i + 1] if i >= 0 and i + 1 < args.size() else d

func _go() -> void:
	Sim = load("res://godot/sim/sim.gd"); GD = load("res://godot/sim/game_data.gd"); L = load("res://godot/battle/battle_lane.gd"); GD.ensure()
	DirAccess.make_dir_recursive_absolute(opt("--out", "user://dragon_tide"))
	root.mode = Window.MODE_WINDOWED; root.size = Vector2i(1920, 1080); Engine.max_fps = 0
	view = load("res://godot/battle/battle_view.tscn").instantiate(); root.add_child(view)
	await process_frame
	view.auto_draw = false; view.power.set_calm("--calm" in args); view.fx.calm = "--calm" in args
	for id in PLAYS:
		if opt("--see", id).split(",").has(id): await _play(id)
	quit()

func _play(id: String) -> void:
	var row: Array = PLAYS[id]
	seed(5); view.fx.clear(); view.units.clear(); view.power.clear(); acc = 0.0
	st = Sim.newBattle(["h_earth"], Sim.rollEnemy(5), {"twists": ["scorch"]} if "--dark" in args else {})
	Sim.startRound(st)
	st.units.clear(); st.bySide[0].clear(); st.bySide[1].clear()
	for s in st.sides: s.towerCd = 1e9
	var side = st.sides[0]
	if id in ["dragon"]: side.levels["Dragonkin"] = 6
	elif id == "wrath": side.levels["Dragonkin"] = 4
	elif id in ["tide", "high"]: side.levels["Tidefolk"] = 6 if id == "high" else 2; side.tideT = 4.0
	elif id == "wave": side.cmd = GD.RUN.COMMANDERS.filter(func(c): return c.id == "oren")[0]
	for c in row[2]:
		var def: Dictionary = GD.DEF[c[0]]; var spec: Dictionary = def.unit.duplicate(true); spec.hp = float(spec.hp) * c[4]
		if c.size() > 5: spec.traits.merge(c[5], true)
		elif def.get("unit", {}).get("name", "") == "Fallen Lancer": spec.traits.erase("hook")
		var u = Sim.makeUnit(st, c[1], spec, 55.0 + c[2], null, def.faction, def.element, false, float(c[3])); u.hero = def.get("hero", false)
		if id == "wrath" and c[1] == 0: u.hp = u.maxHp * [0.9, 0.5, 0.2][st.units.size() % 3]; u.dmg = 0.1
		if id == "hoard" and st.units.size() == 1: u.hp = u.maxHp * 0.51
	view.show_battle(st)
	view.camera.set_build_view(false, true); view.camera.reset_view(); view.camera.zoom = float(opt("--zoom", "1")); view.camera.centre_on(Vector3.ZERO); view.camera.snap()
	if id == "dragon": view.draw(0.0); Sim.DragonTide.crown(st, side)
	view.draw(0.0); await process_frame
	var hit = null
	for f in 24 * 12:
		if row[0] == "": break
		if id == "wave" and f == 24: Sim.DragonTide.wave(st, 0)
		else: _step()
		for e in st.fx: if (e.a if e.k == "ab" else e.k) == row[0]: hit = e
		if hit != null: break
	if hit == null and row[0] != "": print(id, " never came"); return
	var p := Vector2(60.0, 0.0)
	if hit != null and hit.has("pos"): p = Vector2(hit.pos, hit.lat)
	if hit != null and hit.get("b") != null: p = (p + Vector2(hit.b.pos, hit.b.lat)) / 2
	if id == "grasp": p.x += 9.0
	var shots := []; var gone := 0.0
	for t in row[1]:
		while gone < t - 1e-6:
			var d := minf(1.0 / 24.0, t - gone); _step(d); gone += d
		await process_frame
		await RenderingServer.frame_post_draw
		var img := root.get_texture().get_image(); img.convert(Image.FORMAT_RGB8)
		if "--wide" in args: shots.append(img); continue
		var c: Vector2 = view.camera.unproject_position(view.way.at(p.x, p.y, 1.2)) * Vector2(img.get_size()) / Vector2(root.size)
		shots.append(img.get_region(Rect2i((Vector2i(c) - CELL / 2).clamp(Vector2i.ZERO, img.get_size() - CELL), CELL)))
	var sz: Vector2i = shots[0].get_size(); var down := "--wide" in args
	var sheet := Image.create(sz.x * (1 if down else shots.size()), sz.y * (shots.size() if down else 1), false, Image.FORMAT_RGB8)
	for i in shots.size(): sheet.blit_rect(shots[i], Rect2i(Vector2i.ZERO, sz), Vector2i(0, i * sz.y) if down else Vector2i(i * sz.x, 0))
	if down: sheet.resize(sz.x / 2, sz.y * shots.size() / 2)
	var path := opt("--out", "user://dragon_tide").path_join(id + ("-calm" if "--calm" in args else "") + ".png")
	sheet.save_png(path); print(path)

func _step(dt := 1.0 / 24.0) -> void:
	acc += dt
	while acc >= L.DT - 1e-6:
		if st.phase == "combat": Sim.tick(st, L.DT)
		acc -= L.DT
	view.alpha = acc / L.DT
	view.draw(dt)
