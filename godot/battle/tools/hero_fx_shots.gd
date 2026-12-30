# A sheet for each hero (GD.HERO_BUILDINGS) with the effects of what he or she does, from a real fight at the battle's usual zoom (not a test):
#   xvfb-run -a -s "-screen 0 1920x1080x24" godot --path . --rendering-driver opengl3 -s godot/battle/tools/hero_fx_shots.gd -- --out <dir> [--hero n_corvin,n_saela]
#         [--see riposte,vanish] [--dark (on Scorched Ground)] [--calm] [--seed 5] [--zoom 1] [--at 0.05,0.18,0.35,0.6 (seconds after it starts, one picture each)]
# Each row is one effect: its name, then the pictures.
extends SceneTree

const CELL := Vector2i(470, 340)
# what to wait for, who else is there: [name, side (0 the hero's), metres ahead of the hero's start, lat, times its health], and times the hero's own health
const PLAYS := {
	"n_corvin": {"see": ["blink", "riposte", "vanish"], "cast": [["Pikeman", 0, 6, -2, 3], ["Winterguard Knight", 0, 7, 2, 3], ["Grunt", 1, 14, -1.5, 1], ["Grunt", 1, 14, 2, 1], ["Ember Archer", 1, 24, -2, 0.8], ["Ember Archer", 1, 25, 2, 0.8], ["Flame Adept", 1, 26, 0, 0.8], ["Ember Archer", 1, 27, 4, 1], ["Grunt", 1, 25, 0.6, 5], ["Grunt", 1, 26, -1, 5]]},
	"n_linnea": {"see": ["bark", "rebirth"], "cast": [["Pikeman", 0, 6, -2, 0.15], ["Winterguard Knight", 0, 6, 1.5, 0.2], ["Pikeman", 0, 5, 4, 0.15], ["Grunt", 1, 9, -1.5, 3], ["Grunt", 1, 9, 2, 3], ["Ironhide", 1, 10, 0, 1], ["Ember Archer", 1, 27, 2, 2]]},
	"n_drogath": {"see": ["trophy", "undying"], "tough": 0.5, "at": {"undying": [0.1, 0.3, 1.5, 3.6]}, "cast": [["Pikeman", 0, -4, -3, 3], ["Grunt", 1, 8, -1.5, 0.6], ["Grunt", 1, 8, 2, 0.6], ["Grunt", 1, 9, 0, 0.7], ["Ironhide", 1, 10, 1, 3], ["Earthshaker", 1, 11, -1, 3], ["Ember Archer", 1, 20, 2, 3], ["Ember Archer", 1, 20, -2, 3], ["Frostbreaker", 1, 10, 3, 3]]},
	"n_morthen": {"see": ["blizzard"], "at": {"blizzard": [0.1, 0.5, 1.6, 3.4]}, "cast": [["Pikeman", 0, 8, -2, 4], ["Winterguard Knight", 0, 8, 1.5, 4], ["Pikeman", 0, 8, 4, 4], ["Grunt", 1, 14, -1.5, 3], ["Grunt", 1, 14, 2, 3], ["Ironhide", 1, 15, 0, 3], ["Frost Wolf", 1, 14, 3.4, 4], ["Ember Archer", 1, 24, 2, 3]]},
	"n_ixara": {"see": ["blaze", "inferno"], "cast": [["Pikeman", 0, 8, -2, 4], ["Winterguard Knight", 0, 8, 1.5, 4], ["Grunt", 1, 13, -1.5, 1.2], ["Grunt", 1, 13, 2, 1.2], ["Frost Wolf", 1, 13, 0.4, 1.2], ["Grunt", 1, 14, 3.4, 3], ["Grunt", 1, 14, -3.4, 3], ["Pikeman", 1, 15, 0, 3], ["Ember Archer", 1, 24, 2, 1]]},
	"n_saela": {"see": ["lance", "sunburst"], "at": {"lance": [0.05, 0.13, 0.22, 0.32]}, "cast": [["Pikeman", 0, 9, -2, 2], ["Winterguard Knight", 0, 9, 1.5, 2], ["Pikeman", 0, 9, 4, 2], ["Grunt", 1, 12, -1.5, 4], ["Grunt", 1, 12, 2, 4], ["Ironhide", 1, 13, 0, 3], ["Wyvern Rider", 1, 15, -3, 4], ["Ember Archer", 1, 21, 2, 4]]},
	"n_aurum": {"see": ["field", "rebuild"], "tough": 0.12, "cast": [["Pikeman", 0, -3, -2, 4], ["Winterguard Knight", 0, -2, 2.5, 4], ["Ember Archer", 0, -9, 1, 4], ["Pikeman", 0, 1, 4, 4], ["Grunt", 1, 6, -1.5, 5], ["Earthshaker", 1, 7, 0.6, 6], ["Earthshaker", 1, 8, -2.6, 6], ["Ironhide", 1, 8, 2.6, 6], ["Frostbreaker", 1, 7, 3, 5], ["Grunt", 1, 7, 2, 5]]},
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
	DirAccess.make_dir_recursive_absolute(opt("--out", "user://hero_fx"))
	root.mode = Window.MODE_WINDOWED; root.size = Vector2i(1920, 1080); Engine.max_fps = 0
	view = load("res://godot/battle/battle_view.tscn").instantiate(); root.add_child(view)
	await process_frame
	view.auto_draw = false; view.show_banner = false; view.show_paused = false
	view.power.set_calm("--calm" in args); view.fx.calm = "--calm" in args
	for id in PLAYS:
		if opt("--hero", id).split(",").has(id): await _hero(id)
	quit()

func _put(name: String, side: int, pos: float, lat: float, tough: float) -> void:
	for b in GD.BUILDINGS:
		if b.get("unit") == null or b.unit.name != name: continue
		var spec: Dictionary = b.unit.duplicate(true); spec.hp = float(spec.hp) * tough
		Sim.makeUnit(st, side, spec, pos, null, b.faction, b.element, false, lat)
		return
	push_error("no unit " + name)

func _hero(id: String) -> void:
	var play: Dictionary = PLAYS[id]; var def: Dictionary = GD.DEF[id]
	seed(int(opt("--seed", "5"))); view.fx.clear(); view.units.clear(); view.power.clear(); acc = 0.0
	st = Sim.newBattle(["h_earth"], Sim.rollEnemy(int(opt("--seed", "5"))), {"twists": ["scorch"]} if "--dark" in args else {})
	Sim.startRound(st)
	st.units.clear(); st.bySide[0].clear(); st.bySide[1].clear()
	for s in st.sides: s.towerCd = 1e9
	var spec: Dictionary = def.unit.duplicate(true); spec.traits = {}; spec.hp = float(spec.hp) * play.get("tough", 1.0)
	for a in def.abilities: spec.traits.merge(a.gives.duplicate(true), true)      # all five
	var me = Sim.makeUnit(st, 0, spec, 42.0, null, def.faction, def.element, false, 0.0)
	me.hero = true; me.level = 5
	var b = Sim.Building.new(); b.def = def; b.uid = 77; b.level = 5; st.sides[0].placed.append(b); me.src = 77
	for c in play.cast: _put(c[0], c[1], 42.0 + c[2], c[3], c[4])
	view.show_battle(st)
	view.camera.set_build_view(false, true); view.camera.reset_view(); view.camera.zoom = float(opt("--zoom", "1")); view.camera.centre_on(Vector3.ZERO); view.camera.snap()
	view.draw(0.0); await process_frame
	var at := func(a: String) -> Array: return Array(opt("--at").split(",")).map(func(x): return float(x)) if opt("--at") != "" else play.get("at", {}).get(a, [0.05, 0.18, 0.35, 0.6])
	var left: Array = Array(opt("--see").split(",")) if opt("--see") != "" else play.see.duplicate()
	var rows := []; var old := []
	for f in 24 * 26:
		if left.is_empty() or st.phase != "combat": break
		_step()
		for e in st.fx:
			if e.k != "ab" or not e.a in left or old.any(func(o): return is_same(o, e)): continue
			left.erase(e.a); rows.append([e.a, await _film(e, at.call(e.a))]); break
		old = st.fx.duplicate()
	for a in left: print(id, ": ", a, " never came; ", st.phase, " t ", st.t, " his health ", me.hp, " of ", me.maxHp, " shield ", me.shield, " foes ", st.bySide[1].map(func(u): return [u.name, roundi(u.pos), u.dead]))
	if rows.is_empty(): return
	var sheet := Image.create(CELL.x * rows.map(func(r): return r[1].size()).max(), (CELL.y + 4) * rows.size(), false, Image.FORMAT_RGB8)
	for y in rows.size():
		for x in rows[y][1].size(): sheet.blit_rect(rows[y][1][x], Rect2i(Vector2i.ZERO, CELL - Vector2i(4, 0)), Vector2i(x * CELL.x, y * (CELL.y + 4)))
	var path := opt("--out", "user://hero_fx").path_join(id.substr(2) + ("-dark" if "--dark" in args else "") + ("-calm" if "--calm" in args else "") + ".png")
	sheet.save_png(path); print(path, "  rows: ", ", ".join(rows.map(func(r): return r[0])))

func _step(dt := 1.0 / 24.0) -> void:
	acc += dt
	while acc >= L.DT - 1e-6:
		if st.phase == "combat": Sim.tick(st, L.DT)
		acc -= L.DT
	view.alpha = acc / L.DT
	view.draw(dt)

# pictures of effect e, so many seconds after it began. Those that leave a unit elsewhere (a blink) are seen from between
func _film(e: Dictionary, at: Array) -> Array:
	var out := []; var gone := 0.0
	var p := Vector2(e.pos, e.lat)
	if e.get("b") != null and e.a in ["blink", "lance", "riposte"]: p = (p + Vector2(e.b.pos, e.b.lat)) / 2
	for t in at:
		while gone < t - 1e-6:
			var d := minf(1.0 / 24.0, t - gone); _step(d); gone += d
		await process_frame
		await RenderingServer.frame_post_draw
		var img := root.get_texture().get_image(); img.convert(Image.FORMAT_RGB8)
		var c: Vector2 = view.camera.unproject_position(view.way.at(p.x, p.y, 1.2)) * Vector2(img.get_size()) / Vector2(root.size)
		out.append(img.get_region(Rect2i((Vector2i(c) - CELL / 2).clamp(Vector2i.ZERO, img.get_size() - CELL), CELL)))
	return out
