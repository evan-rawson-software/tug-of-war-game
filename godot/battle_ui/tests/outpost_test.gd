# The Outpost on the battle screen (sim/outpost.gd; the rules are tested in tests/outpost_test.gd): picking a building for it by mouse, key and
# controller, the flags in the base, the chip under the round with who holds it, where the new units leap from,
# that no other battle shows any of it, and co-op copies kept in step.
# Run: godot --headless --path . -s res://godot/battle_ui/tests/outpost_test.gd
extends "res://godot/battle_ui/tests/riven_test.gd"

func run() -> bool:
	_net_args()
	_coop()
	await process_frame
	root.size = Vector2i(1920, 1080)
	scr = load("res://godot/battle_ui/battle_screen.tscn").instantiate(); root.add_child(scr)
	await process_frame
	ctl = scr.ctl; hud = scr.hud
	await _panel()
	await _hold()
	await _elsewhere()
	return true

func _setup(ids: Array, twist := true) -> Dictionary:
	var s := super(ids, false)
	s.opts.twists = ["outpost"] if twist else []
	return s

func _panel() -> void:
	await _open(["h_fire", "o_earth", "d_frost", "h_shadow"])
	ok(road_btn() == null, "nothing in hand: nothing to pick")
	var a := _put("h_fire"); var b := _put("o_earth"); var c := _put("d_frost")
	ctl.deselect(); await frames()
	ok(a.ahead > 0 and b.ahead > 0 and c.ahead == 0, "the first two are picked by themselves")
	ok(scr.board._roads.keys().filter(func(k): return k != 0).size() == 2 and scr.board._roads.has(a.uid), "each with a flag in the base")
	ctl.select_building(c.uid); await frames()
	ok(road_btn() != null and cap(road_btn()) == "Outpost" and hud.mid_panel.is_ancestor_of(road_btn()), "a building's box has the button")
	await key(KEY_L)
	ok(c.ahead > 0 and a.ahead == 0 and b.ahead > 0, "L picks it, and the earliest makes room")
	ok(scr.board._roads.has(c.uid) and not scr.board._roads.has(a.uid), "and the flags move")
	await trigger(); ok(c.ahead == 0, "a pull of RT takes it back")
	await click(road_btn().get_global_rect().get_center()); ok(c.ahead > 0, "and the button picks it again")
	ok(ctl.building(ctl.sel_uid) == c, "it stays selected")
	var acts: Array = ctl.record.acts.filter(func(x): return x[1] == "ahead")
	ok(acts.size() == 3 and acts[0] == [1, "ahead", c.uid, 1], "an Echo's record keeps it: " + str(acts))
	ctl.pick_card("h_shadow"); await frames()
	ok(ctl.sel_card == "h_shadow" and not ctl.can_ahead() and not ctl.flip_ahead(), "none with a card in hand")
	ctl.deselect()
	for x in ctl.side().placed: if x.def.kind != "spawner": ctl.select_building(x.uid); ok(not ctl.can_ahead(), "nor for an aura")
	ctl.deselect(); await frames()

func _hold() -> void:
	ok(hud.post != null and hud.post.is_visible_in_tree() and "Nobody" in hud.post.chip.tooltip_text, "the chip says that nobody holds it")
	ctl.start_round(); await frames()
	ok(road_btn() == null and not ctl.can_ahead(), "no picking in a fight")
	var heard := []; var hear := func(kind: String, _at: Vector3): if kind.begins_with("captured"): heard.append(kind)
	scr.view.fx.heard.connect(hear)
	for x in [[0, "You hold"], [1, "The enemy holds"]]:
		ctl.st.outpost.merge({"team": x[0], "by": -1, "t": 0.0}, true); await frames()
		ok(x[1] in hud.post.chip.tooltip_text and hud.post._s[0] == x[0] and hud.news.get_child_count() == 0, "%s: %s" % [x[0], hud.post.chip.tooltip_text])
	scr.view.fx.heard.disconnect(hear)
	ok(heard == ["captured", "captured_foe"], "each side is heard once as it takes it: %s" % [heard])
	for px in [Vector2i(1280, 800), Vector2i(1280, 720), Vector2i(1920, 1080)]:
		for tx in [1.0, 1.3]:
			root.size = px; scr.set_access({"text": tx}); await frames(); hud = scr.hud
			var box: Rect2 = hud.post.chip.get_global_rect()
			for n in ["tower_you", "tower_foe", "gold_panel", "console", "bonuses", "scouting"]:
				var c: Control = hud.get(n)
				ok(not c.is_visible_in_tree() or c.size.x < 3 or c.size.y < 3 or not c.get_global_rect().grow(-1).intersects(box), "%s, text %s: clear of %s" % [px, tx, n])
	scr.set_access({}); root.size = Vector2i(1920, 1080); await frames(); hud = scr.hud
	var flag := func() -> Vector3: return scr.view.outpost._flags[2].material_override.get_shader_parameter("team")
	var red: Vector3 = flag.call()
	scr.set_access({"colorblind": true}); await frames(); hud = scr.hud
	ok(flag.call() != red, "the enemy's flag follows the colourblind-safe colours: %s, %s" % [red, flag.call()])
	scr.set_access({}); await frames(); hud = scr.hud
	# the next round's units leap from the lookout
	while ctl.st.phase == "combat": ctl.advance(1.0); await frames(1)
	if ctl.st.phase == "over": return
	ctl.st.outpost.merge({"team": 0, "by": -1, "t": 0.0}, true)
	var picked: Array = Sim.Outpost.picked(ctl.side()).map(func(b): return b.uid)
	ctl.start_round(); await frames(2)
	var mid: float = scr.view.outpost.position.x
	var seen := 0
	for r in scr.view.units.recs.values():
		if r.come == null or r.come.how != "leap" or r.u.side != 0: continue
		seen += 1
		ok((absf(r.come.from.x - mid) < 0.1) == picked.has(r.u.src), "from the outpost or from home: %s" % r.come.from)
	ok(seen > 0 and scr.view.outpost._team == 0, "%d leap, and the flag is yours" % seen)

func _elsewhere() -> void:
	await _open(["h_fire", "o_earth", "d_frost"], false)
	var a := _put("h_fire")
	ctl.select_building(a.uid); await frames()
	ok(not ctl.can_ahead() and road_btn() == null and hud.post == null and scr.view.outpost == null and scr.board._roads.is_empty(), "no other battle has any of it")
	await key(KEY_L); await trigger(); ok(a.ahead == 0, "the key and RT do nothing")
	ok(Icons.TWIST.has("outpost") and Sim.Twists.info("outpost") != null, "the twist has its mark")

func _net_args() -> void:
	for x in [["ahead", [3, 0], true], ["ahead", [3, 1], true], ["ahead", [3, 2], false], ["ahead", [3], false], ["ahead", ["3", 1], false], ["ahead", [3, true], false]]:
		ok(Ctl.net_args_ok(x[0], x[1]) == x[2], "%s %s" % [x[0], x[1]])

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
		c.start({"playerIds": ["h_fire", "o_earth"], "enemy": Sim.rollEnemy(7), "opts": {"twists": ["outpost"], "coop": [{"ids": ["o_fire", "u_earth"], "enemy": Sim.rollEnemy(31), "player": {}, "foe": {}}]}})
		for s in c.st.sides: s.gold = 10000.0; if s.team == 0: open_all(s)
		c.deselect(); x.attach(c); l.append(x)
	var picks := func() -> Array: return l.map(func(x): return x.battle.ctl.st.sides.map(func(s): return s.placed.map(func(b): return b.ahead)))
	for p in 2:
		var c = l[p].battle.ctl
		c.pick_card(c.loadout_ids()[0]); c.place_at(Vector2i(0, 0)); _deliver(l)
		ok(c.side().placed.size() == 1 and c.side().placed[0].ahead > 0, "player %d places one, and it is picked" % (p + 1))
		c.select_building(c.side().placed[0].uid); c.flip_ahead(); _deliver(l)
		ok(c.side().placed[0].ahead == 0, "player %d takes it back" % (p + 1))
		ok(picks.call()[0] == picks.call()[1], "both copies agree")
		c.flip_ahead(); _deliver(l)
	for x in l: _in_fight(x)
	ok(Session.battle_hash(l[0].battle.ctl.st) == Session.battle_hash(l[1].battle.ctl.st), "in step to the end of the round")
	for x in l: x.battle.ctl.net = null; x.room.free(); x.room = null; x.free()
