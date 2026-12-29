# Plays battles through the battle screen itself, headless: the screen, its board and HUD react to everything, and any
# script error fails the test. It uses the controller the screen uses (place on the tiles it offers, upgrade, pick
# paths, mine, tower, start rounds) and the screen's own input for part of it (keys and the controller's actions on the
# board's cursor), runs each battle to the report and leaves it, and checks the finished signal and the record.
# A co-op battle (two players) checks the HUD copes with the wider lane and the team tower.
# Run: godot --headless --path . -s res://godot/battle_ui/tests/screen_test.gd
extends SceneTree

const SCREEN := "res://godot/battle_ui/battle_screen.tscn"

class Catch extends Logger:
	var errors := []
	func _log_error(function: String, file: String, line: int, code: String, rationale: String, editor_notify: bool, error_type: int, script_backtraces: Array) -> void:
		if error_type == ERROR_TYPE_WARNING: return
		if file.contains("steam") or code.contains("steam"): return
		errors.append("%s:%d %s %s" % [file, line, code, rationale])
	func _log_message(message: String, error: bool) -> void:
		if error and (message.contains("SCRIPT ERROR") or message.contains("Parse Error")): errors.append(message)

var catch := Catch.new()
var done := {}

func _init() -> void:
	OS.add_logger(catch)
	_run.call_deferred()

func _run() -> void:
	var fails := 0
	var GD = load("res://godot/sim/game_data.gd"); GD.ensure()
	var Ctl = load("res://godot/battle_ui/battle_controller.gd")
	var Sim = load("res://godot/sim/sim.gd")
	for seed_v in [5, 9]:
		fails += await _battle(Ctl.sample_setup(seed_v), seed_v, false)
	# co-op: a second player on side 2 with its own loadout and enemy
	var co: Dictionary = Ctl.sample_setup(13)
	co.opts["coop"] = [{"ids": ["o_fire", "u_earth", "de_shadow", "e_light", "o_frost", "h_storm"], "enemy": Sim.rollEnemy(31), "player": {}, "foe": {}}]
	fails += await _battle(co, 13, true)
	fails += await _boss_row(Ctl, Sim)
	fails += _ink_base()
	for how in ["watch", "build on it", "fight on", "calm"]: fails += await _ashfall(Ctl, Sim, GD, how)
	if catch.errors.size():
		for e in catch.errors.slice(0, 12): print("ERROR ", e)
		fails += catch.errors.size()
	print("screen test: ", "OK" if fails == 0 else "%d failures" % fails)
	quit(1 if fails else 0)

func _battle(setup: Dictionary, seed_v: int, coop: bool) -> int:
	var fails := 0
	var scr = load(SCREEN).instantiate()
	root.add_child(scr)
	await process_frame
	var rec := {}
	scr.start(setup, {"record": rec})
	var ctl = scr.ctl
	var key := "b%d" % seed_v
	done[key] = null
	scr.finished.connect(func(w, r): done[key] = [w, r])
	if coop and ctl.players() != 2: print("FAIL: co-op players"); fails += 1
	if coop: scr.set_access({"calm": true, "battle_speed": 0.5, "text": 1.3, "bars": 1.7, "colorblind": true})
	var r := RandomNumberGenerator.new(); r.seed = seed_v
	# the keyboard and controller path once: a card by its number key, the cursor onto the board, A to place
	_key(scr, KEY_1)
	await process_frame
	if ctl.sel_card != ctl.loadout_ids()[0]: print("FAIL: key 1 picks the first card"); fails += 1
	_action(scr, "tow_tab_next")
	await process_frame
	if scr.board.cursor.x < 0: print("FAIL: the bumper should put the cursor on the board"); fails += 1
	var n0: int = ctl.side().placed.size()
	var ok: Dictionary = ctl.ok_cells()
	if ok.size():
		scr.board.set_cursor(ok.keys()[0])
		_action(scr, "ui_accept")
		await process_frame
		if ctl.side().placed.size() != n0 + 1: print("FAIL: A on a glowing tile places (%s)" % ctl.hint); fails += 1
	_action(scr, "tow_alt")
	_action(scr, "ui_cancel")
	await process_frame
	if ctl.sel_card != "": print("FAIL: B cancels placing"); fails += 1
	var rounds := 0
	while ctl.st.phase != "over" and rounds < 40:
		rounds += 1
		for b in ctl.side().placed.duplicate():
			ctl.select_building(b.uid)
			var s: Dictionary = ctl.strip()
			if s.pending: ctl.path_button("A" if r.randf() < 0.5 else "B")
			elif s.at_pick and s.can_upgrade: ctl.path_button("B")
			elif s.can_upgrade and r.randf() < 0.5: ctl.upgrade()
			await process_frame
		if r.randf() < 0.3: ctl.upgrade_mine()
		if r.randf() < 0.2: ctl.upgrade_tower()
		for k in 3:
			var ids: Array = ctl.loadout_ids()
			if ids.is_empty(): break
			ctl.pick_card(ids[r.randi() % ids.size()])
			if r.randf() < 0.3: ctl.turn()
			var cells: Array = ctl.ok_cells().keys()
			if cells.size():
				var c: Vector2i = cells[r.randi() % cells.size()]
				scr.board.set_hover(c)
				ctl.cell_tap(c.x, c.y)
			await process_frame
		if r.randf() < 0.2 and ctl.side().placed.size() > 2:
			ctl.select_building(ctl.side().placed[0].uid); ctl.sell()
		ctl.deselect()
		if rounds == 1: _action(scr, "tow_main")
		else: scr.hud.start_btn.emit_signal("pressed")
		await process_frame
		if ctl.st.phase != "combat": print("FAIL: the round didn't start"); fails += 1; break
		if rounds == 2: _action(scr, "tow_speed")
		var t := 0
		while ctl.st.phase == "combat" and t < 600:
			ctl.advance(0.5)
			t += 1
			if t % 8 == 0:
				_action(scr, "tow_inspect")
				scr.hud._unit_refresh()
			# a unit's ability move (its attack on Classic models), and the art set switched live and back
			if t == 5 and ctl.st.units.size():
				scr.view.play_ability(ctl.st.units[0].id)
			if t == 6 and rounds == 2 and root.has_node("GameSettings"):
				var gs = root.get_node("GameSettings")
				gs.debug.art_set = "warband"; scr.view.units.refresh_art()
				if scr.view.units.art_set != "warband": print("FAIL: the art set didn't switch"); fails += 1
			if t == 10 and rounds == 2 and root.has_node("GameSettings"):
				root.get_node("GameSettings").debug.art_set = "classic"; scr.view.units.refresh_art()
			await process_frame
		if rounds == 3 and ctl.st.phase == "build" and seed_v == 9:
			# quit from the build phase: confirm, then it counts as a loss
			scr.hud.open_quit()
			await process_frame
			scr.hud.dialog.find_child("ConfirmQuit", true, false).emit_signal("pressed")
			await process_frame
			if ctl.st.phase != "over" or ctl.won(): print("FAIL: quit should end the battle as a loss"); fails += 1
	# the report, then leave it
	var t2 := 0
	while scr.report == null and t2 < 400:
		t2 += 1
		await process_frame
		scr._process(0.1)
	if scr.report == null: print("FAIL: no report"); fails += 1
	else:
		fails += await _short_report(ctl)
		var b = scr.report.find_child("Continue", true, false)
		if b == null: print("FAIL: the report has no Continue in a run"); fails += 1
		else: b.emit_signal("pressed")
	await process_frame
	if done[key] == null: print("FAIL: finished wasn't sent"); fails += 1
	else:
		if done[key][0] != ctl.won(): print("FAIL: finished's won"); fails += 1
		if (done[key][1] as Dictionary).get("acts", []).is_empty(): print("FAIL: nothing recorded"); fails += 1
	print("battle %d%s: %s in round %d, %d errors so far" % [seed_v, " (co-op)" if coop else "", "won" if ctl.won() else "lost", ctl.st.round, catch.errors.size()])
	scr.queue_free()
	for i in 3: await process_frame
	# the battle takes everything it made with it (critic pass 13: about 220 command buttons and their parts stayed)
	var left := int(Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT))
	if left > 0: print("FAIL: %d nodes left behind after the battle" % left); fails += 1
	return fails

# on a screen too short for it the report scrolls, and its bar stands beside the last column with a gap (critic pass 15: it touched Kills)
func _short_report(ctl) -> int:
	var vp := SubViewport.new(); vp.size = Vector2i(1600, 620)
	root.add_child(vp)
	var rep = load("res://godot/battle_ui/battle_report.gd").new()
	vp.add_child(rep)
	rep.open(ctl, false)
	for i in 3: await process_frame
	var body: ScrollContainer = rep.find_child("Body", true, false)
	var bar := body.get_v_scroll_bar()
	var cols: Control = body.get_child(0).get_child(0)
	var bad := 0
	if not bar.visible: print("FAIL: the short report doesn't scroll"); bad = 1
	elif bar.get_global_rect().position.x - cols.get_global_rect().end.x < 8: print("FAIL: the report's scroll bar touches its last column"); bad = 1
	vp.free()
	return bad

# Ashfall on the screen: the burnt building stands until the camera is home, then burns down; building on its tiles or
# starting the round takes it away at once, and calm effects need no camera trip
func _ashfall(Ctl, Sim, GD, how: String) -> int:
	var setup: Dictionary = Ctl.sample_setup(5)
	setup.opts.enemy = {"rules": {"warlord": true, "laststand": true}}
	var scr = load(SCREEN).instantiate()
	root.add_child(scr)
	await process_frame
	scr.start(setup, {})
	var opens: String = scr.hud.banner_lbl.text
	scr.set_access({"calm": how == "calm"})
	var ctl = scr.ctl
	var bad := 0
	if opens != "Last Stand": print("FAIL: his fight opens with %s" % opens); bad += 1
	var s = ctl.side()
	s.gold = 30000.0
	for id in ctl.loadout_ids():
		for at in s.unlocked.keys():
			if Sim.place(ctl.st, 0, id, at.x, at.y) != null: break
	scr.board.sync()
	var top = s.placed.filter(func(b): return b.def.kind == "spawner")[0]
	top.dmgDone = 9000.0
	# the last boss's rules stand under the round, and Ashfall's names the building it would take
	scr.hud.refresh()
	var rules := func() -> Array: return scr.hud.rule_row.get_children().map(func(c): return str(c.name))
	if rules.call() != ["Rule_laststand", "Rule_ashfall"]: print("FAIL: the boss's rules show as %s" % [rules.call()]); bad += 1
	elif not scr.hud.rule_row.get_node("Rule_ashfall").tooltip_text.contains(top.def.name) or not scr.hud.rule_row.get_node("Rule_laststand").tooltip_text.contains("40%"): print("FAIL: the boss's rules don't say what they do"); bad += 1
	ctl.start_round()
	await process_frame
	ctl.st.sides[1].towerHp = ctl.st.sides[1].towerMaxHp * GD.CFG.gateAt - 1.0
	for i in 600:
		if ctl.is_build(): break
		await process_frame
	if rules.call() != ["Rule_laststand"]: print("FAIL: Ashfall has fallen and its sign still stands: %s" % [rules.call()]); bad += 1
	if s.burnt == null or s.burnt.uid != top.uid or scr.board._ash.is_empty(): print("FAIL: Ashfall (%s): it should stand, about to burn" % how); bad += 1
	if how == "calm":   # a top roll at level 9: its light is no part of the building to rim, and none of it is left when it burns
		var BM = scr.board.BM; var d: Dictionary = GD.DEF.h_fire.duplicate(); d.roll = [25, 25]
		var n: Node3D = BM.model(d, {"lv": 9, "path": "A", "rot": 0, "team": 0, "roll": 1.6})
		var li = n.get_node_or_null("Trim/Light"); var cr = n.get_node_or_null("Crown")
		if li == null or cr == null: print("FAIL: Ashfall: no light to put out"); bad += 1
		else:
			if li in load("res://godot/battle_ui/picking.gd")._parts(n): print("FAIL: the light in the trim counts as the building"); bad += 1
			BM.douse(n)
			if li.visible or cr.visible: print("FAIL: Ashfall: lights left on what burns"); bad += 1
		n.free()
	if how == "build on it":
		var other: String = ctl.loadout_ids()[0] if ctl.loadout_ids().size() else ""
		if other == "":
			Sim.sell(ctl.st, 0, s.placed[0].uid); other = ctl.loadout_ids()[0]
		s.gold = 30000.0
		for r in 4:
			for c in Sim.tilesOf(top): for t in Sim.tiles(GD.DEF[other], r):   # each of its tiles on each that burnt
				ctl.pick_card(other); ctl.rot = r
				var at: Vector2i = c - t
				if Sim.canPlace(s, GD.DEF[other], at.x, at.y, r) and scr.board._ash.size(): ctl.place_at(at)
		scr.board.sync()
	elif how == "fight on":
		ctl.start_round(); await process_frame
	if how in ["build on it", "fight on"]:
		if not scr.board._ash.is_empty(): print("FAIL: Ashfall (%s): it should be gone at once" % how); bad += 1
	var burned := false
	var was := Time.get_ticks_msec()
	while Time.get_ticks_msec() - was < 9000 and not scr.board._ash.is_empty():
		if scr.board._ash.t >= 0.0:
			burned = true
			var news = scr.hud.news.get_node_or_null("AshNews")
			if news == null or not news.find_children("*", "Label", true, false).any(func(l): return l.text.contains(top.def.name)): print("FAIL: Ashfall (%s): no word of what burned" % how); bad += 1; break
		await process_frame
	if how in ["watch", "calm"] and not burned: print("FAIL: Ashfall (%s): it should burn" % how); bad += 1
	if not scr.board._ash.is_empty(): print("FAIL: Ashfall (%s): it should have burned down" % how); bad += 1
	await create_timer(0.5).timeout
	if how == "calm":   # co-op: a player who comes back after he has come out doesn't see it a second time
		var st: Dictionary = ctl.st
		scr.start(setup, {"state": st}); await process_frame
		st.round += 1; scr._on_phase("combat", "build")
		if scr.hud.banner_lbl.text != "Round %d" % st.round: print("FAIL: the last boss comes out again for a player who rejoined: %s" % scr.hud.banner_lbl.text); bad += 1
	scr.queue_free()
	await process_frame
	return bad

# the base itself in Ink Legend (base_ground.gd, tools/blender/ink/base_ink.py): its file has every part, in the old base's place and size, light enough, and
# the ground is dressed in it: something on every closed tile, pegs round those that open next, nothing on open ones
func _ink_base() -> int:
	var bad := []
	var G = load("res://godot/battle_ui/base_ground.gd"); var Board = load("res://godot/battle_ui/base_board.gd"); var Ink = load("res://godot/ink/ink.gd"); var BM = load("res://godot/battle_ui/building_models.gd")
	var S = Ink.source(G.INK); var tris := {}
	for k in ["base", "next", "flag"] + G.INK_KINDS:
		if not S.groups.has(k): bad.append("no %s in %s" % [k, G.INK]); continue
		var a: Array = S.groups[k]; tris[k] = a[Mesh.ARRAY_INDEX].size() / 3
		if a[Mesh.ARRAY_TANGENT] == null or a[Mesh.ARRAY_COLOR] == null or a[Mesh.ARRAY_TEX_UV] == null: bad.append("%s has no pen line, shading or palette slots" % k)
		if k == "base" or k == "flag": continue
		for v in a[Mesh.ARRAY_VERTEX]: if absf(v.x) > 0.5 or absf(v.z) > 0.5 or v.y > 0.45: bad.append("%s reaches out of its tile (%s)" % [k, v]); break
	if tris.size() < 3 + G.INK_KINDS.size():
		for b in bad: print("FAIL: ink base: ", b)
		return bad.size()
	var heaps := 0
	for k in G.INK_KINDS: heaps += tris[k]
	if tris.base + 55 * heaps / G.INK_KINDS.size() > 13000: bad.append("too many triangles %s" % [tris])
	if S.meta.get("palette", {}).is_empty() or Ink.sun_of(S)[0] == Ink._dark(): bad.append("no palette, or no picture of its shadows")
	# the border stands round the tiles, low in front, and leaves the gold mine its place
	for v in S.groups.base[Mesh.ARRAY_VERTEX]:
		if maxf(absf(v.x), absf(v.z)) < 4.0 and v.y > Board.TOP + 0.02: bad.append("the border stands on a tile (%s)" % v); break
		if v.z > 3.8 and absf(v.x) < 3.7 and v.y > Board.TOP + 0.16: bad.append("the front is too high (%s)" % v); break
		if v.x < -5.0 and v.z > 0.2 and v.z < 3.7: bad.append("something stands where the gold mine does (%s)" % v); break
	var gs := root.get_node_or_null("/root/GameSettings"); var was = gs.debug.art_set if gs else ""
	if gs: gs.debug.art_set = "ink"
	if G.inked():
		var g = G.new(); root.add_child(g); g.build(8, 8, Board.TOP, BM.TEAM[0])
		var open := {}; var soon := {Vector2i(0, 0): true, Vector2i(1, 0): true}
		for y in range(1, 8): for x in 8: open[Vector2i(x, y)] = true
		g.sync(open, {}, soon, BM.TEAM[0])
		if g._floor.material_override.shader != G.INK_SHADER or g._border.mesh == null or g._border.mesh.surface_get_array_index_len(0) != tris.base * 3: bad.append("the ground isn't dressed in it")
		var n: int = g._wild.mesh.surface_get_array_index_len(0) / 3 - tris.next * 2; var most: int = G.INK_KINDS.map(func(k): return tris[k]).max()
		if n <= 0 or n > 6 * most: bad.append("two staked out tiles and six closed ones come to %d triangles more than the pegs" % n)
		if g._border.get_aabb().size.x < 8.0 or g._wild.get_aabb().position.x < -4.0: bad.append("not where the tiles are")
		for y in 1: for x in 8: open[Vector2i(x, y)] = true
		g.sync(open, {}, {}, BM.TEAM[1])
		if g._wild.mesh != null: bad.append("something lies on open tiles")
		if g._border.material_override == G._ink_for(BM.TEAM[0], true): bad.append("the enemy's border isn't in the enemy's colour")
		if gs:
			gs.debug.art_set = "warband"; g.sync(open, {}, {}, BM.TEAM[0])
			if g._floor.material_override.shader != G.SHADER or g._border.material_override != null: bad.append("Warband lost its own ground")
		g.free()
	elif gs: bad.append("the art set is ink and the ground isn't")
	if gs: gs.debug.art_set = was
	for b in bad: print("FAIL: ink base: ", b)
	return bad.size()

# once he has come out of his gate, the last boss has a row of his own beside his buildings
func _boss_row(Ctl, Sim) -> int:
	var setup: Dictionary = Ctl.sample_setup(5)
	setup.opts.enemy = {"rules": {"warlord": true}}
	var ctl = Ctl.new()
	ctl.start(setup, {})
	Sim.gateBreaks(ctl.st)
	ctl.st.phase = "over"; ctl.st.winner = 1
	var rep = load("res://godot/battle_ui/battle_report.gd").new()
	root.add_child(rep)
	rep.open(ctl, true)
	await process_frame
	var bad := 0
	if not rep.find_child("EnemyDamage", true, false).find_children("*", "Control", true, false).any(func(l): return ctl.st.lord.name in str(l.get_meta("text", ""))): print("FAIL: the report has no row for the last boss"); bad = 1
	rep.free()
	return bad

func _key(scr, code: int) -> void:
	var e := InputEventKey.new(); e.keycode = code; e.physical_keycode = code; e.pressed = true
	scr._unhandled_input(e)

func _action(scr, name: String) -> void:
	var e := InputEventAction.new(); e.action = name; e.pressed = true
	scr._unhandled_input(e)
