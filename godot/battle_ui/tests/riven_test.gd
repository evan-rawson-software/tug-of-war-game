# Split Lane, the mid-run boss's battle (Evan, 2026-12-24: "the lane is split in two, you pick which lane you want your units from
# each building to spawn"): choosing the road of a card in hand, a placed building and one being moved, by mouse, key and controller;
# what the console, the base and the lists show of it; that no other battle shows any of it; and co-op copies kept in step.
# Run: godot --headless --path . -s res://godot/battle_ui/tests/riven_test.gd
extends "res://godot/tests/test.gd"

const Ctl := preload("res://godot/battle_ui/battle_controller.gd")
const Session := preload("res://godot/net/coop_session.gd")
const Room := preload("res://godot/net/net_room.gd")
const Icons := preload("res://godot/ui/core/icons.gd")
const Echo := preload("res://godot/steam/echo_store.gd")
var scr
var ctl
var hud

func run() -> bool:
	_net_args()
	_coop()
	await process_frame
	root.size = Vector2i(1920, 1080)
	scr = load("res://godot/battle_ui/battle_screen.tscn").instantiate(); root.add_child(scr)
	await process_frame
	ctl = scr.ctl; hud = scr.hud
	await _panel()
	await _marks()
	await _full_card()
	await _elsewhere()
	await _sundered()
	return true

func frames(n := 3) -> void:
	for i in n: await process_frame

func _setup(ids: Array, twist := true) -> Dictionary:
	var s := Ctl.sample_setup(7)
	s.playerIds = ids; s.opts.player.head = {}; s.opts.player.rules = {}
	s.opts.twists = ["riven"] if twist else []
	return s

func _open(ids: Array, twist := true) -> void:
	scr.start(_setup(ids, twist), {"record": {}})
	ctl.side().gold = 50000.0
	open_all(ctl.side())
	ctl.deselect()
	await frames()

func key(k: int) -> void:
	for down in [true, false]:
		var e := InputEventKey.new(); e.physical_keycode = k; e.keycode = k; e.pressed = down
		Input.parse_input_event(e)
		await frames(1)
	await frames(2)

func trigger() -> void:
	for v in [0.7, 1.0, 0.8, 0.0]:   # a pull says more than once that it is down
		var e := InputEventJoypadMotion.new(); e.axis = JOY_AXIS_TRIGGER_RIGHT; e.axis_value = v
		Input.parse_input_event(e)
		await frames(1)
	await frames(2)

func click(p: Vector2) -> void:
	for down in [true, false]:
		var e := InputEventMouseButton.new(); e.button_index = MOUSE_BUTTON_LEFT; e.position = p; e.global_position = p; e.pressed = down
		Input.parse_input_event(e)
		await frames(1)
	await frames(2)

func _put(id: String, l := -1) -> Sim.Building:
	ctl.pick_card(id)
	var p = spot(ctl.side(), GD.DEF[id])
	var at := Vector2i(p[0], p[1])
	if l >= 0: ctl.set_road(l)
	ok(ctl.place_at(at), "%s goes there" % id)
	return ctl.side().placed.back()

func road_btn() -> Button: return hud.command("Road")
func cap(b: Button) -> String: return (b.get_node("Cap") as RichTextLabel).text

func _panel() -> void:
	await _open(["h_fire", "o_earth", "h_shadow", "d_frost"])
	ok(road_btn() == null, "nothing in hand: no road to pick")
	ctl.pick_card("h_fire"); await frames()
	ok(ctl.road() == 0 and road_btn() != null and cap(road_btn()) == "Lane", "a card in hand starts on the top lane")
	ok(hud.command("CancelPlacing") != null and hud.command("Turn") != null, "beside Turn and Cancel")
	await key(KEY_L)
	ok(ctl.road() == 1, "L: the bottom lane")
	await click(road_btn().get_global_rect().get_center())
	ok(ctl.road() == 0, "a click on the button: the top lane again")
	await trigger()
	ok(ctl.road() == 1, "a pull of RT flips it once")
	ok(ctl.place_at(Vector2i(0, 0)), "placed")
	var a: Sim.Building = ctl.side().placed[0]
	ok(a.strip == 1, "it takes the road it was placed with")
	# the next one starts on the emptier road
	ctl.pick_card("o_earth"); ok(ctl.road() == 0, "the next card starts on the emptier road")
	var b := _put("o_earth")
	ok(b.strip == 0, "and goes there when nobody says")
	# a placed one
	ctl.select_building(a.uid); await frames()
	ok(hud.mid_panel.is_ancestor_of(road_btn()), "a selected building shows its road")
	await key(KEY_L); ok(a.strip == 0, "L changes a placed one")
	await trigger(); ok(a.strip == 1, "so does RT")
	await click(road_btn().get_global_rect().get_center()); ok(a.strip == 0, "and the button")
	await click(hud.roads.get_node("Road1").get_global_rect().get_center()); ok(a.strip == 0, "the roads under the round only show it")
	ok(ctl.building(ctl.sel_uid) == a, "it stays selected")
	var mark := func(x) -> Vector2: return scr.view.camera.unproject_position(scr.board._roads[x.uid].global_position)
	await click(mark.call(b)); ok(a.strip == 0 and b.strip == 0, "and so do the markers in the base: one button switches it")
	ctl.select_building(a.uid); await key(KEY_L); ok(a.strip == 1 and b.strip == 0, "and back")
	var acts: Array = ctl.record.acts.filter(func(x): return x[1] == "lane")
	ok(acts.size() == 4 and acts[0] == [1, "lane", a.uid, 0], "an Echo's record keeps it: " + str(acts))
	# picked up
	ctl.pick_up(); await frames()
	ok(ctl.road() == 1 and road_btn() != null, "one picked up keeps its road, and can change it")
	ok(ctl.flip_road() and a.strip == 0, "it changes at once")
	ctl.place_at(Vector2i(0, 0)); ok(a.strip == 0 and not a.held, "and stays so")
	# an aura sends nobody
	ctl.pick_card("h_shadow"); await frames()
	ok(ctl.road() == -1 and road_btn() == null and not ctl.flip_road(), "an aura has no road")
	ctl.deselect()
	# the counts, by team
	a.strip = 0; b.strip = 1
	ctl.foe().placed.map(func(x): x.strip = 1)
	hud.refresh(); await frames()
	var theirs: int = ctl.foe().placed.filter(func(x): return x.def.kind == "spawner").size()
	ok(ctl.road_counts() == [[1, 0], [1, theirs]] and theirs > 0, "one each of yours, theirs on the bottom lane")
	ok(hud.roads.get_node("Road0").visible and hud.roads.get_node("Road1/Lines/Row/N1").text == str(theirs) and hud.roads.get_node("Road0/Lines/Row/N0").text == "1", "and the numbers show")
	# in a fight there is nothing to choose
	ctl.select_building(a.uid)
	ctl.start_round(); await frames()
	ok(hud.roads.get_node("Twist_riven").visible and road_btn() == null and not ctl.can_road(), "no choosing in a fight")
	ok(range(2).all(func(l): var r = hud.roads.get_node("Road%d" % l); return r.is_visible_in_tree() and range(2).all(func(t): return r.get_node("Lines/Row/N%d" % t).text == str(ctl.road_counts()[l][t]))), "but the numbers stay up, and can't be pressed")
	for px in [Vector2i(1280, 800), Vector2i(1280, 720), Vector2i(1920, 1080)]:
		for tx in [1.0, 1.3]:
			root.size = px; scr.set_access({"text": tx}); await frames(); hud = scr.hud
			var box: Rect2 = hud.roads.get_global_rect()
			for n in ["tower_you", "tower_foe", "gold_panel", "console", "bonuses", "scouting", "partners"]:
				var c: Control = hud.get(n)
				ok(not c.is_visible_in_tree() or c.size.x < 3 or c.size.y < 3 or not c.get_global_rect().grow(-1).intersects(box), "%s, text %s: the numbers are clear of %s" % [px, tx, n])
			ok(Rect2(Vector2.ZERO, px).encloses(box), "%s, text %s: and on the screen" % [px, tx])
	scr.set_access({}); await frames(); hud = scr.hud
	await _army()
	ok(not Sim.setLane(ctl.st, 0, a.uid, 1), "nor by the rules")

# both armies' health on each lane, under its numbers (Evan, 2026-12-27: "Yes, show army health")
func bars() -> Array: return hud.lane_bars.map(func(b): return b.army)
func _army() -> void:
	var st: Dictionary = ctl.st
	st.units = []; hud._lanes_refresh()
	ok(bars() == [[0.0, 0.0], [0.0, 0.0]] and hud.lane_bars.all(func(b): return b.is_visible_in_tree()), "a fight with nobody out: two empty bars")
	var mine := Sim.makeUnit(st, 0, GD.DEF.h_fire.unit, 20.0, 0, "Humans", "Fire", false, null, 0)
	var foes := range(6).map(func(i): return Sim.makeUnit(st, 1, GD.DEF.o_earth.unit, 60.0, 0, "Orcs", "Earth", false, null, 1))
	mine.hp = 0.4; foes[0].dead = true; hud._lanes_refresh()
	ok(bars() == [[mine.hp, 0.0], [0.0, foes.slice(1).reduce(func(t, u): return t + u.hp, 0.0)]], "six of theirs against none of yours on the bottom lane, the dead one left out: %s" % str(bars()))
	ok("Army health: 1 against 0" in hud.roads.get_node("Road0").tooltip_text, "its tip says it: " + hud.roads.get_node("Road0").tooltip_text)
	# one that comes without a building stands in the lane where it appears
	var s := Sim.makeUnit(st, 0, GD.DEF.h_fire.unit, 20.0, 0, "Humans", "Fire", true, Sim.stripMid(st, 1), -1)
	hud._lanes_refresh()
	ok(bars()[1][0] == s.hp and bars()[0][0] == mine.hp, "a summoned one counts where it stands")
	var all: Array = [0.0, 0.0]
	for l in bars(): for i in 2: all[i] += l[i]
	hud.damage.refresh(ctl, hud.shots, false)
	ok(is_equal_approx(hud.damage.army[0], all[0]) and is_equal_approx(hud.damage.army[1], all[1]), "together they are the Army health of the console")
	# while building: as long as somebody is out there
	st.phase = "build"; hud._lanes_refresh(); ok(hud.lane_bars.all(func(b): return b.visible), "still there while building")
	st.units = []; hud._lanes_refresh(); ok(hud.lane_bars.all(func(b): return not b.visible), "and gone once the lanes are empty")
	st.phase = "combat"; hud.refresh()

# The Sundered Field: one for each player's lane, clear of everything else
func _sundered() -> void:
	for n in [2, 4]:
		var x := _setup(["h_fire", "o_earth", "d_frost"], false)
		x.opts.sunder = true
		x.opts.coop = range(n - 1).map(func(k): return {"ids": ["o_fire", "u_earth"], "enemy": Sim.rollEnemy(31 + k), "player": {}, "foe": {}})
		scr.start(x, {"record": {}}); await frames(); hud = scr.hud
		ok(hud.strips != null and not hud.strips.visible and hud.roads == null, "%d players: nobody out yet, no bars" % n)
		for p in range(1, n): Sim.makeUnit(ctl.st, 2 * p + 1, GD.DEF.o_earth.unit, 60.0, 0, "Orcs", "Earth", false)
		for phase in ["build", "combat"]:
			ctl.st.phase = phase
			for px in [Vector2i(1280, 800), Vector2i(1280, 720), Vector2i(1920, 1080)]:
				for tx in [1.0, 1.3]:
					root.size = px; scr.set_access({"text": tx}); await frames(); hud = scr.hud
					var at := "%d players, %s, %s, text %s: " % [n, phase, px, tx]
					ok(hud.lane_bars.size() == n and hud.strips.is_visible_in_tree() and range(n).all(func(p): return (hud.lane_bars[p].army[1] > 0.0) == (p > 0)), at + "a bar for each lane, in the players' order")
					var box: Rect2 = hud.strips.get_global_rect()
					for c in ["tower_you", "tower_foe", "gold_panel", "foe_gold", "console", "bonuses", "scouting", "partners"]:
						var o: Control = hud.get(c)
						ok(not o.is_visible_in_tree() or o.size.x < 3 or o.size.y < 3 or not o.get_global_rect().grow(-1).intersects(box), at + "clear of " + c)
					ok(root.get_visible_rect().encloses(box), at + "on the screen")
	scr.set_access({}); root.size = Vector2i(1920, 1080); await frames(); hud = scr.hud

func _marks() -> void:
	await _open(["h_fire", "o_earth", "h_shadow", "d_frost"])
	var a := _put("h_fire", 0)
	var b := _put("o_earth", 1)
	var s := _put("h_shadow")
	ctl.deselect(); await frames()
	var r: Dictionary = scr.board._roads
	ok(r.has(a.uid) and r.has(b.uid) and not r.has(s.uid) and not r.has(0), "a marker on each building that sends units")
	ok(r[a.uid].texture != r[b.uid].texture, "each road has its own")
	var cam: Camera3D = scr.view.camera
	var at := func(p: Vector3) -> Vector2: return cam.unproject_position(p)
	# the top lane is up the screen, and the arrow turns with the view
	for turn in [0.0, PI / 2, PI]:
		cam.turn = turn; cam.snap(); await frames(2)
		var m: Sprite3D = r[a.uid]
		var road: Vector2 = (at.call(m.global_position - Vector3(0, 0, 1)) - at.call(m.global_position + Vector3(0, 0, 1))).normalized()
		var arrow: Vector2 = (at.call(m.global_position + m.global_basis.y * 0.5) - at.call(m.global_position)).normalized()
		ok(road.dot(arrow) > 0.9, "turned %d degrees: the top lane's arrow points to it (%s, %s)" % [rad_to_deg(turn), road, arrow])
		var icon: Control = hud.roads.get_node("Road0/Lines/Row/Icon")
		ok(Vector2.UP.rotated(icon.rotation).dot(arrow) > 0.95, "and so does the one under the round")
		if turn == 0.0: ok(arrow.y < -0.95, "up, in the usual view")
	cam.reset_view(); cam.snap()
	# the ghost
	ctl.pick_card("d_frost"); scr.board.set_hover(Vector2i(2, 5)); await frames()
	ok(r.has(0) and r[0].get_meta("lane") == ctl.road(), "the ghost has one")
	ctl.flip_road(); await frames()
	ok(r[0].get_meta("lane") == ctl.road(), "and it follows the choice")
	ctl.deselect(); await frames()
	ok(not r.has(0), "gone with the ghost")
	# the enemy's, once scouted
	ctl.side().scout = [ctl.foe().placed[0].uid]; hud.refresh(); await frames()
	var row: Array = hud.scouting._scout_rows(ctl).filter(func(x): return x.get("road", -1) >= 0)
	ok(row.size() == 1 and row[0].road == ctl.foe().placed[0].strip, "a scouted building says its road")
	scr.board.view_side = ctl.foe(); scr.board.start_over(); await frames()
	ok(scr.board._roads.size() == ctl.foe().placed.filter(func(x): return x.def.kind == "spawner").size(), "the enemy's base shows theirs")
	scr.board.view_side = null; scr.board.start_over()

# with any number of cards the button is there, and no button twice
func _full_card() -> void:
	var ids: Array = GD.BUILDINGS.filter(func(d): return d.kind == "spawner" and Sim.turns(d) > 1).slice(0, 9).map(func(d): return d.id)
	for n in [9, 8, 7, 6, 5]:
		await _open(ids.slice(0, n))
		ctl.pick_card(ids[0]); await frames()
		ok(hud.command("Turn") != null and hud._cmds.filter(func(e): return e != null).size() == hud._cmds.filter(func(e): return e != null).map(func(e): return e.btn).reduce(func(l, b): return l if l.has(b) else l + [b], []).size(), "%d cards: Turn is there, no button twice" % n)
		await click(road_btn().get_global_rect().get_center())
		ok(ctl.road() == 1, "%d cards: the button switches the lane" % n)

# any other battle: none of it
func _elsewhere() -> void:
	await _open(["h_fire", "o_earth", "d_frost"], false)
	ctl.pick_card("h_fire"); scr.board.set_hover(Vector2i(1, 1)); await frames()
	ok(ctl.road() == -1 and road_btn() == null and hud.roads == null and hud.lane_bars.is_empty(), "no road, no button, no counts")
	await key(KEY_L); await trigger()
	ok(ctl.lane == 0 and not ctl.flip_road(), "the key and RT do nothing")
	ok(ctl.place_at(Vector2i(0, 0)) and ctl.record.acts[0] == [1, "place", "h_fire", 0, 0, 0], "placing is recorded as before")
	var b = ctl.side().placed[0]
	ctl.select_building(b.uid); await frames()
	ok(road_btn() == null and scr.board._roads.is_empty() and not Sim.setLane(ctl.st, 0, b.uid, 1), "nor for a placed one")
	ok(Icons.TWIST.has("riven") and Sim.Twists.info("riven") != null, "the twist has its mark")

func _net_args() -> void:
	for x in [["lane", [3, 0], true], ["lane", [3, 1], true], ["lane", [3, 2], false], ["lane", [3, -1], false], ["lane", [3], false], ["lane", ["3", 1], false], ["lane", [3, true], false], ["lane", [3, 1.0], false],
			["place", ["h_fire", 0, 0, 0], true], ["place", ["h_fire", 0, 0, 0, 1], true], ["place", ["h_fire", 0, 0, 0, 2], false], ["place", ["h_fire", 0, 0, 0, null], false], ["place", ["h_fire", 0, 0, 0, 1, 1], false], ["place", ["h_fire", 0, 0], false]]:
		ok(Ctl.net_args_ok(x[0], x[1]) == x[2], "%s %s" % [x[0], x[1]])

# ---------- co-op: copies in one process ----------
class Wire extends Room:
	var line := []
	var n := 2
	func all(m: Dictionary) -> void:
		for p in range(1, n): to(p, m)
	func to(p: int, m: Dictionary) -> void: line.append([p, m.duplicate(true)])
	func send(m: Dictionary) -> void: line.append([0, m.duplicate(true)])

func _deliver(l: Array) -> void:
	for g in 20:
		for x in l:
			var q: Array = x.room.line
			x.room.line = []
			for m in q: l[m[0]]._on_message(x.me, m[1])
		for x in l: x._process(0.0)
		if l.all(func(x): return x.room.line.is_empty()): return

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
		c.start({"playerIds": ["h_fire", "o_earth"], "enemy": Sim.rollEnemy(7), "opts": {"twists": ["riven"], "coop": [{"ids": ["o_fire", "u_earth"], "enemy": Sim.rollEnemy(31), "player": {}, "foe": {}}]}})
		for s in c.st.sides: s.gold = 10000.0; if s.team == 0: open_all(s)
		c.deselect(); x.attach(c); l.append(x)
	var lanes := func() -> Array: return l.map(func(x): return x.battle.ctl.st.sides.map(func(s): return s.placed.map(func(b): return b.strip)))
	for p in 2:
		var c = l[p].battle.ctl
		c.pick_card(c.loadout_ids()[0]); c.set_road(1); c.place_at(Vector2i(0, 0)); _deliver(l)
		ok(c.side().placed.size() == 1 and c.side().placed[0].strip == 1, "player %d places on the bottom lane" % (p + 1))
		c.start_round(); _deliver(l) if p == 0 else null
		c.select_building(c.side().placed[0].uid); c.flip_road(); _deliver(l)
		ok(c.side().placed[0].strip == 0 or c.st.phase == "combat", "player %d changes it" % (p + 1))
		ok(lanes.call()[0] == lanes.call()[1], "both copies agree")
	ok(l[0].battle_is_ready() or l[0].battle.ctl.st.phase == "combat", "changing a road doesn't take Ready back, like an upgrade")
	var n: Array = l[0].battle.ctl.road_counts()
	ok(n[0][0] + n[1][0] == 2, "the counts are the team's")
	for x in l: _in_fight(x)
	ok(Session.battle_hash(l[0].battle.ctl.st) == Session.battle_hash(l[1].battle.ctl.st), "in step to the end of the round")
	for x in l: x.battle.ctl.net = null; x.room.free(); x.room = null; x.free()

func _in_fight(x) -> void:
	var st: Dictionary = x.battle.ctl.st
	if st.phase == "build": Sim.startRound(st)
	while st.phase == "combat": Sim.tick(st, Sim.C("dt"))
