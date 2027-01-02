# How the great towers look (godot/battle/battle_tower.gd): the level a tower is drawn at, the stage of damage at each fifth of its
# life, that an upgrade alone never breaks it, the last boss's empty tower and the fall; and that every model file holds its six
# stages, Warband's and Ink Legend's (with its crystal, ring, studs, flame and each element's growths). The drawing runs with no screen here: this checks what is shown, not how it looks.
extends "res://godot/tests/test.gd"

const Tower := preload("res://godot/battle/battle_tower.gd")
const Field := preload("res://godot/battle/battle_field.gd")
const Fx := preload("res://godot/battle/battle_fx.gd")
const BM := preload("res://godot/battle_ui/building_models.gd")
const L := preload("res://godot/battle/battle_lane.gd")
const Ink := preload("res://godot/ink/ink.gd")

var st: Dictionary
var field
var fx
var t := 0.0

func run() -> bool:
	_files()
	_ink_files()
	_levels()
	_stages()
	field = Field.new(); fx = Fx.new()
	root.add_child(field); root.add_child(fx)
	await process_frame
	for side in 2:
		_a_battle(side)
		_a_loaded_battle(side)
	_the_last_boss()
	_whose()
	_colours()
	# a look read ahead and never worn (the game crashed as it closed, 2027-01-01); nothing is read ahead without a screen, so a task of our own
	var got := {}
	Tower._ink_asked["test"] = [WorkerThreadPool.add_task(func(): got.read = true), got]
	field.free(); fx.free()
	ok(Tower._ink_asked.test[0] == -1 and got.has("read"), "a tower that goes waits for what was read ahead, and keeps it")
	Tower._ink_asked[Tower.ink_name(2)] = [-1, {}]
	Tower.trim([1, 2])
	ok(not Tower._ink_asked.has("test") and Tower._ink_asked.has(Tower.ink_name(2)), "the next battle lets go of it, unless one of its towers can come to wear it")
	Tower._ink_asked.clear()
	return true

func battle(o := {}) -> void:
	st = Sim.newBattle(["h_fire"], Sim.rollEnemy(5), o)
	if field: for tw in field.towers: tw.reset()

func draw(secs := 0.05) -> void:
	while secs > 0.0:
		t += 0.05; secs -= 0.05
		fx.begin_frame()
		for i in 2: field.towers[i].update(st.sides[i], 0.05, t, fx)
		fx.end_frame()

func _files() -> void:
	for lv in Tower.LEVELS:
		var M := Tower.model(lv)
		if M.is_empty(): ok(false, "tower_%d.glb or its meta json doesn't load" % lv); continue
		ok(M.mesh.size() == 6 and M.states.size() == 6, "level %d has its six stages" % lv)
		for d in 6:
			var at := " (level %d, stage %d)" % [lv, d]
			var box: AABB = M.mesh[d].get_aabb()
			ok(box.position.y > -0.6 and box.position.y < 0.3 and box.size.x < 7.0 and box.size.z < 7.5, "it stands on its own ground" + at)
			ok(M.paint[d].any(func(k): return k[1] == 1), "it shows its side's cloth" + at)
			var s: Dictionary = M.states[d]
			ok(s.gem.size() == 3 and s.fires.all(func(f): return f.size() == 4) and s.torches.size() == (2 if d < 4 else 0), "its points" + at)
			ok((d < 2) == s.smokes.is_empty() and (d < 3) == s.fires.is_empty(), "it smokes from stage 2 and burns from 3" + at)
			if lv > 0 and d < 5: ok(box.end.y > Tower.model(lv - 1).mesh[d].get_aabb().end.y, "it stands taller than the level before" + at)
			if d == 5: ok(box.end.y < M.gem * 0.6, "fallen, it is a stump" + at)
	ok(BM.failed.is_empty() or not BM.failed.keys().any(func(k): return "tower" in k), "no tower file failed")

const KINDS := ["", "magra", "odrane", "ilvane", "hadrum", "ysolt", "pell", "ozrith", "fenja", "veyra", "oren", "keep2", "keep3", "keep4"]      # whose towers have models of their own
func _ink_files() -> void:
	var sun := {}
	for kd in KINDS: for lv in Tower.LEVELS:
		var M := Tower.ink_model(lv, kd)
		if M.is_empty() or Tower.ink_name(lv, kd) != "%s_%d" % [kd if kd != "" else "tower", lv]: ok(false, "ink %s_%d.glb, its meta json or bits.glb doesn't load" % [kd, lv]); continue
		ok(M.mesh.size() == 6 and M.states.size() == 6 and M.sun.size() == 6, "ink %s level %d has its six stages" % [kd, lv])
		var n := maxi(1, int(kd.trim_prefix("keep"))) if kd.begins_with("keep") else 1      # a keep has a crystal for each player
		for d in 6:
			var at := " (ink %s level %d, stage %d)" % [kd, lv, d]
			var box: AABB = M.mesh[d].get_aabb(); var old: AABB = Tower.model(lv).mesh[d].get_aabb() if not Tower.model(lv).is_empty() else box
			ok(box.position.y > -0.6 and box.position.y < 0.3 and box.size.x < (7.6 if n == 1 else 8.6) and box.size.z < (7.6 if n == 1 else 8.6) and box.position.z > -4.1, "it stands on its own ground and off the base behind it, %s" % box + at)
			ok(M.mesh[d].get_surface_count() == 1, "one mesh of one surface" + at)
			var a: Array = M.mesh[d].surface_get_arrays(0)
			for q in [Mesh.ARRAY_TANGENT, Mesh.ARRAY_COLOR, Mesh.ARRAY_TEX_UV]: ok(a[q] != null, "what its colours and lines are made from (array %d)" % q + at)
			var tris: int = (a[Mesh.ARRAY_INDEX] if a[Mesh.ARRAY_INDEX] != null else a[Mesh.ARRAY_VERTEX]).size() / 3
			ok(tris < (13000 if n == 1 else 20000), "light enough to draw, %d triangles" % tris + at)
			var team := false
			for uv in a[Mesh.ARRAY_TEX_UV]: if int(uv.x * 32) in [3, 13]: team = true; break
			ok(team, "it shows its side's cloth" + at)
			var s: Dictionary = M.states[d]
			ok(s.get("gems", [s.gem]).size() == n and s.get("gems", [s.gem])[0] == s.gem, "a crystal for each player" + at)
			ok(s.gem.size() == 3 and s.fires.all(func(f): return f.size() == 4) and s.torches.size() == (2 if d < 4 else 0), "its points" + at)
			ok((d < 2) == s.smokes.is_empty() and (d < 3) == s.fires.is_empty(), "it smokes from stage 2 and burns from 3" + at)
			ok(M.sun[d][0] != Ink._dark() and not sun.has(M.sun[d][0]), "a picture of its own shadow" + at)
			sun[M.sun[d][0]] = true
			if lv > 0 and d < 5: ok(box.end.y > Tower.ink_model(lv - 1, kd).mesh[d].get_aabb().end.y, "it stands taller than the level before" + at)
			if d == 5: ok(box.end.y < M.gem * 0.6, "fallen, it is a stump (%.1f of %.1f)" % [box.end.y, M.gem] + at)
			elif kd == "": ok(absf(box.end.y / old.end.y - 1.0) < 0.25, "about as tall as the Warband one (%.1f m, %.1f)" % [box.end.y, old.end.y] + at)
			else: ok(absf(M.gem / Tower.ink_model(lv).gem - 1.0) < 0.25, "about as tall as the usual one" + at)
	var B := Tower.ink_bits()
	for p in ["crystal", "ring", "shard", "stud", "stone", "flame"]: ok(B.get(p) is Mesh, "the ink towers' " + p)
	for e in Ink.ELEMENTS: for lv in [5, 6]: ok(B.get("E_%s_%d" % [e, lv]) is Mesh, "what %s grows round an ink tower at level %d" % [e, lv])

func _levels() -> void:
	battle()
	var s = st.sides[0]
	ok(Tower.level_of(s) == 0, "a plain tower is level 0")
	for n in int(GD.CFG.towerMax):
		s.gold = 1e6
		ok(Sim.upgradeTower(st, 0) and Tower.level_of(s) == n + 1, "upgrade %d shows" % (n + 1))
		ok(is_equal_approx(Tower.began(s), float(GD.CFG.towerHp)), "what it began with is still known")
	battle({"player": {"towerHp": 800.0}, "enemy": {"towerHp": 1900.0}})
	ok(Tower.level_of(st.sides[0]) == 2 and Tower.level_of(st.sides[1]) == 4, "life from markets, and the last boss's, show")
	st.sides[0].gold = 1e6; Sim.upgradeTower(st, 0)
	ok(Tower.level_of(st.sides[0]) == 3, "an upgrade on top of it")
	battle({"enemy": {"towerHp": 100000.0}})
	ok(Tower.level_of(st.sides[1]) == 6, "never past the last look")

func _stages() -> void:
	for p in [[1.0, 0], [0.801, 0], [0.8, 1], [0.601, 1], [0.6, 2], [0.4, 3], [0.2, 4], [0.001, 4], [0.0, 5]]:
		ok(Tower.stage_at(p[0]) == p[1], "stage at %s of its life" % p[0])

# one tower through a battle: upgraded, hurt step by step, healed, felled
func _a_battle(side: int) -> void:
	battle()
	var s = st.sides[side]; var tw = field.towers[side]
	var who := " (side %d)" % side
	draw()
	ok(tw.level == 0 and tw.stage == 0 and tw.crystal.visible and not tw._studs.visible, "whole and plain at the start" + who)
	var bar0: Vector3 = tw.bar
	for n in 6:
		st.sides[side].gold = 1e6
		Sim.upgradeTower(st, side); draw()
	ok(tw.level == 6 and s.towerHp == s.towerMaxHp, "six upgrades" + who)
	ok(tw.stage == 0 and tw._stones.is_empty(), "upgrades break nothing" + who)
	ok(tw._studs.visible and tw._studs.multimesh.visible_instance_count == 6 and tw.bar.y > bar0.y, "six studs, and the life bar above the taller tower" + who)
	s.towerHp -= 1.0; draw()
	ok(tw.stage == Tower.stage_at(s.towerHp / s.towerMaxHp), "the first blow shows what its bar says" + who)
	var bar1: Vector3 = tw.bar
	for f in [0.6, 0.4, 0.2]:
		s.towerHp = s.towerMaxHp * f + 1.0; draw(3.0)
		var was: int = tw.stage
		ok(tw._stones.is_empty(), "the stones are gone after a while" + who)
		s.towerHp = s.towerMaxHp * f; draw()
		ok(tw.stage == was + 1 and tw._stones.size() > 5, "a step at %s, and stone falls" % f + who)
	ok(tw.bar == bar1, "the life bar stays where it was" + who)
	ok(tw.crystal.visible and tw._studs.visible and tw.top.y < bar1.y, "nearly down: the crystal and the studs still show" + who)
	s.towerHp = s.towerMaxHp * 0.5; draw(3.0)
	ok(tw.stage == 2, "life back, walls back" + who)
	s.towerHp = s.towerMaxHp * 0.58; draw(3.0)
	s.towerHp += 1000.0; s.towerMaxHp += 1000.0; draw()   # as a level bought now
	ok(tw.stage == 1 and tw._stones.is_empty(), "an upgrade's health mends it quietly" + who)
	s.towerHp -= 1000.0; s.towerMaxHp -= 1000.0; draw(3.0)
	fx.calm = true
	s.towerHp = s.towerMaxHp * 0.1; draw()
	ok(tw.stage == 4 and tw._stones.size() > 0 and tw._stones.size() < 10 and tw.keep.position == Vector3.ZERO, "Calm effects: fewer stones and no shake" + who)
	fx.calm = false
	s.towerHp = 0.0; draw()
	ok(tw.stage == 5 and tw._old.visible and not tw.crystal.visible and not tw._studs.visible, "it falls" + who)
	draw(4.0)
	ok(not tw._old.visible and tw.body.basis == Basis() and tw._stones.is_empty(), "and lies there" + who)
	battle(); draw()
	ok(tw.level == 0 and tw.stage == 0 and tw._stones.is_empty() and tw.crystal.visible, "the next battle finds it whole" + who)

# a battle shown for the first time in the middle of it
func _a_loaded_battle(side: int) -> void:
	battle()
	var s = st.sides[side]; var tw = field.towers[side]
	s.towerHp = s.towerMaxHp * 0.35; draw()
	ok(tw.stage == 3 and tw._stones.is_empty(), "a hurt tower is shown hurt, quietly (side %d)" % side)
	battle({"enemy" if side else "player": {"towerHp": 400.0}})
	s = st.sides[side]; s.gold = 1e6
	for n in 5: Sim.upgradeTower(st, side)
	draw()
	ok(tw.level == 6 and tw.stage == 0, "an untouched one whole, whatever its bar says (side %d)" % side)

func _the_last_boss() -> void:
	battle({"enemy": {"rules": {"warlord": true}, "towerHp": 1900.0}})
	var s = st.sides[1]; var tw = field.towers[1]
	draw()
	s.towerHp = s.towerMaxHp * GD.CFG.gateAt; draw()
	ok(tw.level == 4 and tw.stage == 2 and tw.crystal.visible, "the last boss's tower at half its life")
	Sim.gateBreaks(st)
	tw.burst(); draw()
	ok(tw.stage == 3 and not tw.crystal.visible, "he leaves it broken, its crystal gone")
	s.towerHp = s.towerMaxHp * 0.05; draw()
	ok(tw.stage == 3, "his wounds aren't its")
	s.towerHp = 0.0; draw()
	ok(tw.stage == 5, "it comes down when he does")
	ok(field.towers[0].stage == 0, "yours stands")

# whose tower stands on your side, and where its shots start
func _whose() -> void:
	battle(); ok(Tower.kind_of(st, 0) == "" and Tower.kind_of(st, 1) == "", "no commander: the usual tower")
	for c in GD.RUN.COMMANDERS:
		battle({"player": {"rules": {"commander": c.id}}, "enemy": {"rules": {"commander": c.id}}})
		ok(Tower.kind_of(st, 0) == c.id and Tower.kind_of(st, 1) == "", c.id + ": a tower of their own, the enemy's as ever")
	for n in [2, 3, 4]:
		battle({"player": {"rules": {"commander": "magra"}}, "coop": range(n - 1).map(func(k): return {"ids": ["h_fire"], "enemy": Sim.rollEnemy(9 + k)})})
		ok(Tower.kind_of(st, 0) == "keep%d" % n and Tower.kind_of(st, 1) == "", "%d players share a keep" % n)
	ok(Tower.ink_name(3, "nobody") == "tower_3" and not Tower.ink_model(3, "nobody").is_empty(), "one without a model of its own has the usual one")
	_keep()
	for tw in field.towers: tw.kind = ""
	battle(); draw()
	var tw = field.towers[0]
	ok(tw.get_node("ShotPoint1") == tw.shot_points[0] and tw.shot_from(0).is_equal_approx(tw.top) and tw.shot_from(3).is_equal_approx(tw.top), "its shots start at ShotPoint1, whoever asks")
	st.sides[0].towerHp = st.sides[0].towerMaxHp * 0.15; draw(4.0)
	ok(tw.shot_from(0).is_equal_approx(tw.top) and tw.shot_from(0).y < tw.bar.y, "and it comes down with the crystal")

# a keep: every player's small tower takes its own element, and its look counts everyone's levels
func _keep() -> void:
	battle({"coop": range(2).map(func(k): return {"ids": ["h_fire"], "enemy": Sim.rollEnemy(9 + k)})})
	var tw = field.towers[0]; tw.kind = "keep3"; tw.reset()
	var team := [st.sides[0], st.sides[2], st.sides[4]]
	for s in team: s.gold = 1e6
	var show := func(): for i in 12: tw.update(st.sides[0], 0.05, 1.0, fx, team.slice(1))
	show.call()
	ok(tw.level == 0 and tw.shot_points.size() == 3, "a plain keep")
	Sim.upgradeTower(st, 2); Sim.chooseElement(st, 2, "Frost"); show.call()
	ok(tw.level == 1 and tw.cols[0] == null and tw.element_col == null, "one player's upgrade shows")
	if tw._art != "ink": return
	ok(_gem_of(tw, 1).is_equal_approx(Color(Ink.ECOL.Frost)) and _gem_of(tw, 0).is_equal_approx(Color(Tower.INK_GEM[0][1])), "their crystal alone takes its element")
	ok(tw._el() == "", "the walls have none while the players differ")
	Sim.upgradeTower(st, 0); Sim.chooseElement(st, 0, "Fire"); Sim.upgradeTower(st, 4); show.call()
	ok(tw.level == 1 and Tower.began(st.sides[0]) == st.sides[0].towerBase, "an upgrade each is one look, and not taken for a tougher tower")
	for s in team: while s.towerLvl < 6: Sim.upgradeTower(st, s.idx)
	show.call()
	ok(tw.level == 6 and tw._growth.visible and tw._growth.mesh == Tower.ink_bits().E_Fire_6 and tw._growths[0].visible and tw._growths[0].mesh == Tower.ink_bits().E_Frost_6 and not tw._growths[1].visible,
		"at the last look each element grows round its own spire")
	Sim.chooseElement(st, 4, "Fire"); st.sides[2].towerEl = "Fire"; show.call()
	ok(tw._el() == "Fire", "all of one element: the walls too")

func _colours() -> void:
	battle(); draw()
	var tw = field.towers[0]
	var gs = root.get_node_or_null("GameSettings")
	ok(gs != null, "the settings, which name the art set")
	if gs == null: return
	var art = gs.debug.art_set
	for a in ["classic", "warband", "ink"]:
		gs.debug.art_set = a; field.refresh_art(); draw()
		ok(BM.art() == a and tw._art == a and tw.body.mesh != null, "the %s art at once" % a)
		if a != "classic": _painted(tw, a)
	gs.debug.art_set = art; field.refresh_art()

# the colour of the cloth on a tower's walls: of the part painted as cloth (Warband), of the one material's team colour (Ink Legend)
func _cloth(tw) -> Color:
	for k in tw.body.mesh.get_surface_count():
		var m = tw.body.get_surface_override_material(k)
		if not m is ShaderMaterial: continue
		var c = m.get_shader_parameter("team") if tw._art == "ink" else (m.get_shader_parameter("col") if m.get_shader_parameter("kind") == 1 else null)
		if c != null: return Color(c.x, c.y, c.z)
	return Color.BLACK

func _gem(tw) -> Color:
	if tw._art != "ink": return tw._gem_mat.albedo_color
	return _gem_of(tw, 0)
func _gem_of(tw, n: int) -> Color: var c: Vector3 = tw.crystal.material_override.get_shader_parameter("md")[n]; return Color(c.x, c.y, c.z)

func _painted(tw, art: String) -> void:
	var ink := art == "ink"; var foe = field.towers[1]
	ok(_cloth(tw).is_equal_approx(Color(Ink.TEAMS[0][0] if ink else L.TEAMS[0].main)), "%s: its side's cloth" % art)
	ok(_cloth(foe).is_equal_approx(Color(Ink.TEAMS[1][0] if ink else L.TEAMS[1].main)), "%s: the enemy's cloth" % art)
	field.set_teams(["#2f7fd8", "#e39400"])
	ok(_cloth(tw).is_equal_approx(Color(Ink.TEAMS[0][0] if ink else "#2f7fd8")), "%s: the colourblind-safe cloth at once" % art)
	ok(_cloth(foe).is_equal_approx(Color(Ink.TEAMS[2][0] if ink else "#e39400")), "%s: and the enemy's" % art)
	field.set_teams([L.TEAMS[0].main, L.TEAMS[1].main])
	ok(_cloth(foe).is_equal_approx(Color(Ink.TEAMS[1][0] if ink else L.TEAMS[1].main)), "%s: and back" % art)
	st.sides[0].towerEl = "Fire"; draw()
	ok(_gem(tw).is_equal_approx(Color("#ff7a1e")), "%s: the element it took colours the crystal" % art)
	if ink:
		ok(tw.body.get_surface_override_material(0).get_shader_parameter("el") == Ink._v(Ink.ECOL.Fire), "ink: and its windows")
		for n in 6: st.sides[0].gold = 1e6; Sim.upgradeTower(st, 0)
		draw(); ok(tw.level == 6 and tw._growth.visible and tw._growth.mesh == Tower.ink_bits().E_Fire_6, "ink: and grows round the spire of a great tower")
	st.sides[0].towerEl = ""; draw()
	ok(_gem(tw).is_equal_approx(Color(Tower.INK_GEM[0][1] if ink else L.TEAMS[0].glow)), "%s: and with none it has its side's colour" % art)
	ok(not tw._growth.visible, "%s: nothing grows on a tower without an element" % art)
