# The Golden Blade on the battle screen (sim/blade.gd; the rules are tested in tests/blade_test.gd): the sword in the lane, over its holder and before
# the tower, the giant growing and shrinking, the chip under the round, picking whose unit brings it by mouse, key and controller with the mark in the
# base, that no other battle shows any of it, and co-op copies kept in step.
# Run: godot --headless --path . -s res://godot/battle_ui/tests/blade_ui_test.gd
extends "res://godot/battle_ui/tests/riven_test.gd"

const L := preload("res://godot/battle/battle_lane.gd")

func run() -> bool:
	for x in [[[3], true], [["3"], false], [[3, 1], false], [[], false]]: ok(Ctl.net_args_ok("blade", x[0]) == x[1], "blade %s" % [x[0]])
	_coop()
	await process_frame
	root.size = Vector2i(1920, 1080)
	scr = load("res://godot/battle_ui/battle_screen.tscn").instantiate(); root.add_child(scr)
	await process_frame
	ctl = scr.ctl; hud = scr.hud
	await _lane()
	await _pick()
	await _elsewhere()
	return true

func _setup(ids: Array, twist := true) -> Dictionary:
	var s := super(ids, false)
	s.opts.twists = ["blade"] if twist else []
	return s

func _model() -> Node3D: return scr.view.blade._model

func _lane() -> void:
	await _open(["h_fire", "h_frost", "e_earth"])
	ok(Icons.TWIST.has("blade") and Sim.Twists.info("blade") != null, "it has its mark")
	var mid: float = L.wx(ctl.st.laneLen / 2.0)
	ok(scr.view.blade != null and scr.view.blade.visible and absf(_model().position.x - mid) < 0.1, "the sword stands in the middle")
	ok(hud.blade_chip != null and hud.blade_chip.is_visible_in_tree() and "Nobody" in hud.blade_chip.tooltip_text, "the chip says that nobody has it")
	_put("h_fire"); var k := _put("h_frost")
	ctl.select_building(k.uid); await frames()
	ok(road_btn() == null and not ctl.can_blade(), "nobody has it: nothing to pick")
	ctl.deselect(); ctl.start_round(); await frames(2)
	var heard := []; var hear := func(kind: String, _at: Vector3): if kind.begins_with("captured"): heard.append(kind)
	scr.view.fx.heard.connect(hear)
	var mine = ctl.st.units.filter(func(u): return u.side == 0 and not u.flying)[0]
	var theirs = ctl.st.units.filter(func(u): return u.side == 1 and not u.flying)
	Sim.Blade.take(ctl.st, mine)
	ctl.advance(1.0); await frames(3)
	var r = scr.view.units.recs[mine.id]
	ok(mine.blade and r.giant > 0.9 and r.big > 1.2, "its holder is drawn a giant: %.2f" % r.big)
	ok(Vector2(_model().position.x - r.x, _model().position.z - r.z).length() < 0.5 and _model().position.y > scr.view.units.top_of(r), "with the sword over him")
	ok("You have it" in hud.blade_chip.tooltip_text, hud.blade_chip.tooltip_text)
	if theirs.size():
		Sim.kill(ctl.st, mine, theirs[0], null)
		ctl.advance(0.1); await frames(2)
		ok("enemy has it" in hud.blade_chip.tooltip_text and heard == ["captured", "captured_foe"], "it changes hands, and each side is heard: %s %s" % [hud.blade_chip.tooltip_text, heard])
	scr.view.fx.heard.disconnect(hear)
	for px in [Vector2i(1280, 800), Vector2i(1920, 1080)]:
		for tx in [1.0, 1.3]:
			root.size = px; scr.set_access({"text": tx}); await frames(); hud = scr.hud
			var box: Rect2 = hud.blade_chip.get_global_rect()
			for n in ["tower_you", "tower_foe", "gold_panel", "console", "bonuses", "scouting"]:
				var c: Control = hud.get(n)
				ok(not c.is_visible_in_tree() or c.size.x < 3 or c.size.y < 3 or not c.get_global_rect().grow(-1).intersects(box), "%s, text %s: clear of %s" % [px, tx, n])
	scr.set_access({}); root.size = Vector2i(1920, 1080); await frames(); hud = scr.hud

func _pick() -> void:
	await _open(["h_fire", "h_frost", "e_earth", "o_earth"])
	var a := _put("h_fire"); var b := _put("h_frost"); var aura := _put("e_earth")
	ctl.deselect()
	ctl.st.blade.own = 0; ctl.changed.emit(); scr.board.sync(); await frames(90)
	var first = ctl.bringer()
	ok(first in [a, b] and scr.board._roads.has(first.uid) and scr.board._roads[first.uid].texture.resource_path.ends_with("blade_1.svg"), "the strongest one is marked")
	ok(_model().position.x < L.wx(10.0), "the sword waits before your tower: %.1f" % _model().position.x)
	var other = b if first == a else a
	ctl.select_building(other.uid); await frames()
	ok(road_btn() != null and cap(road_btn()) == "Blade" and hud.mid_panel.is_ancestor_of(road_btn()), "a building's box has the button")
	await click(road_btn().get_global_rect().get_center())
	ok(ctl.bringer() == other and scr.board._roads.has(other.uid) and not scr.board._roads.has(first.uid), "a press gives it the blade, and the mark moves")
	ok(ctl.building(ctl.sel_uid) == other, "it stays selected")
	ctl.select_building(first.uid); await frames(); await key(KEY_L)
	ok(ctl.bringer() == first, "L does the same")
	ctl.select_building(other.uid); await frames(); await trigger()
	ok(ctl.bringer() == other, "and RT")
	ok(ctl.record.acts.filter(func(x): return x[1] == "blade").size() == 3, "an Echo's record keeps them")
	ctl.select_building(aura.uid); await frames()
	ok(road_btn() == null and not ctl.can_blade(), "not for an aura")
	ctl.deselect(); ctl.start_round(); await frames(3)
	ok(ctl.st.blade.by != null and ctl.st.blade.by.src == other.uid and not ctl.can_blade(), "its unit starts the round with it")
	ok(scr.board._roads.is_empty(), "and the mark is gone")

func _elsewhere() -> void:
	await _open(["h_fire", "h_frost"], false)
	var a := _put("h_fire")
	ctl.select_building(a.uid); await frames()
	ok(not ctl.can_blade() and road_btn() == null and hud.blade_chip == null and scr.view.blade == null and scr.board._roads.is_empty(), "no other battle has any of it")

func _coop() -> void:
	var l := []
	for p in 2:
		var x := Session.new()
		x.is_host = p == 0; x.me = p; x.started = true
		x.coop = {"names": ["A", "B"], "phase": "battle"} if p == 0 else {}
		x.view = {"coop": {"names": ["A", "B"]}}
		x.room = Wire.new()
		x.battle = x._new_battle(1, [false, false])
		var c = Ctl.new()
		c.me = 2 * p
		c.start({"playerIds": ["h_fire", "h_frost"], "enemy": Sim.rollEnemy(7), "opts": {"twists": ["blade"], "coop": [{"ids": ["h_fire", "h_frost"], "enemy": Sim.rollEnemy(31), "player": {}, "foe": {}}]}})
		for s in c.st.sides: s.gold = 10000.0; if s.team == 0: open_all(s)
		c.deselect(); x.attach(c); l.append(x)
	for p in 2:
		var c = l[p].battle.ctl
		for i in 2:
			c.pick_card(["h_fire", "h_frost"][i])
			var cells: Array = c.ok_cells().keys()
			c.place_at(c.anchor_for(cells[0].x, cells[0].y)); _deliver(l)
		c.deselect()
		ok(c.side().placed.size() == 2, "player %d places two" % (p + 1))
	for x in l: x.battle.ctl.st.blade.own = 2   # player 2's unit had it
	for p in 2:
		var c = l[p].battle.ctl
		var not_it = c.side().placed.filter(func(b): return b != c.bringer())[0]
		c.select_building(not_it.uid)
		ok(c.can_blade() == (p == 1), "only player 2 can pick")
		c.give_blade(); _deliver(l)
		if p == 1: ok(l.all(func(x): return Sim.Blade.bringer(x.battle.ctl.st).uid == not_it.uid), "both copies have the pick")
	for x in l: _in_fight(x)
	ok(Session.battle_hash(l[0].battle.ctl.st) == Session.battle_hash(l[1].battle.ctl.st), "in step to the end of the round")
	for x in l: x.battle.ctl.net = null; x.room.free(); x.room = null; x.free()
