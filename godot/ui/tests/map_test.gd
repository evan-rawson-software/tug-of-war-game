# The wide run map scrolls and picks stops the same way by mouse, touch, keyboard and controller (core/war_map.gd,
# screens/map.gd), at the Steam Deck's, an ordinary and an ultrawide window's shape:
#   godot --headless --path . -s godot/ui/tests/map_test.gd
# Checks: it opens on the stops you can go to, all of them on screen; a drag, a flick, the wheel, the bar and the right
# stick scroll it, and none of them picks a stop or runs past its ends (a window nearly as wide as the map shows all of it); picking or moving to a stop brings it into view;
# the pop-up is on screen and covers no stop you can go to, and an elite's says what it gives; the places on the map stand clear of stops and roads; runs of other lengths and the Guide's boss note still fit.
# Saves go to user://map_test/.
extends SceneTree

const Run := preload("res://godot/run/run.gd")
const GD := preload("res://godot/sim/game_data.gd")

var main: Node
var s: Control
var fails := 0
var checks := 0
var where := ""

func ok(cond: bool, what: String) -> void:
	checks += 1
	if not cond:
		fails += 1
		printerr("FAIL (%s): %s" % [where, what])

func frames(n := 2) -> void:
	for i in n: await process_frame

func _init() -> void:
	Engine.max_fps = 0
	_go.call_deferred()

func _button(p: Vector2, down: bool, which := MOUSE_BUTTON_LEFT) -> void:
	var e := InputEventMouseButton.new()
	e.button_index = which; e.pressed = down; e.position = p; e.global_position = p
	e.button_mask = MOUSE_BUTTON_MASK_LEFT if down and which == MOUSE_BUTTON_LEFT else 0
	root.push_input(e, true)

func _move(p: Vector2, down := false) -> void:
	var e := InputEventMouseMotion.new()
	e.position = p; e.global_position = p
	e.button_mask = MOUSE_BUTTON_MASK_LEFT if down else 0
	root.push_input(e, true)

func click(p: Vector2) -> void:
	_move(p); await frames(1); _button(p, true); await frames(1); _button(p, false); await frames(1)

func drag(from: Vector2, to: Vector2, hold := 0.0) -> void:
	_move(from); await frames(2)   # a tooltip that was up goes away first
	_button(from, true); await frames(1)
	for i in 6: _move(from.lerp(to, (i + 1) / 6.0), true); await frames(1)
	if hold > 0: await create_timer(hold).timeout   # held still before letting go
	_button(to, false); await frames(1)

func finger(from: Vector2, to: Vector2) -> void:
	var scale: Vector2 = root.get_final_transform().get_scale()
	for i in 8:
		if i in [0, 7]:
			var t := InputEventScreenTouch.new()
			t.pressed = i == 0; t.position = (from if i == 0 else to) * scale
			Input.parse_input_event(t)
		else:
			var d := InputEventScreenDrag.new()
			d.position = from.lerp(to, i / 6.0) * scale
			Input.parse_input_event(d)
		await frames(2)

func pad(b: JoyButton) -> void:
	for down in [true, false]:
		var e := InputEventJoypadButton.new()
		e.button_index = b; e.pressed = down
		Input.parse_input_event(e); await frames(2)

func at(id) -> Vector2: return s._map.stop_pos(int(id)) - Vector2(s._view, 0)    # on the screen
func shows(id) -> bool: return Rect2(Vector2.ZERO, s.size).grow(-40).has_point(at(id))
func still() -> void:
	for i in 400:
		if is_nan(s._goal) and s._speed == 0: return
		await process_frame

func open(run: Dictionary) -> void:
	main.run = run; main.sel_node = null
	main.show_screen("title", {}, true); await frames(1)
	main.show_screen("map", {}, true); await frames(3)
	s = main.screen

func a_run(seed_: int, hops: int) -> Dictionary:
	var run := Run.newRun(seed_)
	run.phase = "map"
	for i in hops:
		var r := Run.reachable(run)
		if r.is_empty(): break
		Run.travel(run, r[(i * 7 + seed_) % r.size()]); run.phase = "map"
	return run

func _go() -> void:
	var steam: Node = root.get_node("SteamService")
	steam.save_dir = "user://map_test/save"; steam.local_dir = "user://map_test/steam"
	steam.delete_file("run")
	root.get_node("GameSettings").guide.done = true
	main = load("res://godot/ui/main.tscn").instantiate()
	main.chronicle.path = "user://map_test/chronicle.json"
	root.add_child(main)
	await frames(4)
	for branching in [false, true]:   # the single path, and the map behind the switch
		Run.CFG().branching = branching
		for z in [Vector2i(1280, 800), Vector2i(1920, 1080), Vector2i(2560, 1080)]:
			where = "%dx%d, %s" % [z.x, z.y, "branching" if branching else "single path"]
			root.size = z; await frames(3)
			await opening()
			await scrolling()
			await picking()
	where = "dressing"
	await dressing()
	where = "other runs"
	await other_runs()
	await guide()
	print("MAP TEST: %d checks, %d failures" % [checks, fails])
	quit(1 if fails else 0)

func opening() -> void:
	for hops in [0, 3, 5, 8, 10, 11]:
		await open(a_run(100 + hops, hops))
		for id in Run.reachable(main.run): ok(shows(id), "after %d stops every next stop is on screen" % hops)
		ok(main.run.at == null or shows(main.run.at), "after %d stops your own stop is on screen" % hops)
	var gaps := []
	for id in s._map._pos:
		for m in s._map._node[id].next: gaps.append(s._map.stop_pos(int(m)).x - s._map.stop_pos(id).x)
	ok(gaps.min() > 110, "stops stand well apart (%d)" % gaps.min())

func scrolling() -> void:
	await open(a_run(7, 0))
	var w: float = s._map.size.x - s.size.x
	ok(s._view == 0, "a new run opens at the map's left end")
	var y := 130.0
	if w == 0:   # it all fits: nothing scrolls, and picking works as anywhere
		ok(s.size.x > 2400 and s._map.stop_ids().all(shows) and not s._bar.visible, "the whole map is on screen")
		await drag(Vector2(s.size.x * 0.8, y), Vector2(s.size.x * 0.8 - 400, y)); await still(); ok(s._view == 0, "a drag leaves it where it is")
		var one: int = s._buttons.keys()[-1]
		await click(at(one)); ok(s._sheet != null and int(main.sel_node) == one, "a click picks a stop")
		await click(Vector2(s.size.x - 60, s.size.y - 60)); ok(s._sheet == null, "a click elsewhere closes it")
		return
	ok(w > 500, "the map is wider than the screen")
	await drag(Vector2(s.size.x * 0.8, y), Vector2(s.size.x * 0.8 - 400, y), 0.6); await still()
	ok(absf(s._view - 400) < 8, "a drag moves the map with the pointer (%d)" % s._view)
	await drag(Vector2(400, y), Vector2(300, y))
	var v: float = s._view
	await still(); ok(s._view > v, "a flick runs on a little")
	var held: float = s._view
	await frames(20); ok(s._view == held, "and then it stands still")
	# from on top of a stop: the map moves and the stop isn't picked
	var id: int = s._buttons.keys().filter(func(k): return shows(k) and at(k).x > 500)[0]
	await drag(at(id), at(id) - Vector2(200, 0), 0.6)
	ok(s._sheet == null and main.sel_node == null, "a drag that starts on a stop doesn't pick it")
	await click(at(id)); ok(s._sheet != null, "a click after it does"); await still()
	await drag(Vector2(s.size.x - 60, s.size.y - 60), Vector2(s.size.x - 160, s.size.y - 60), 0.6)
	ok(s._sheet != null, "the pop-up stays while the map is dragged")
	await click(Vector2(s.size.x - 60, s.size.y - 60)); ok(s._sheet == null, "a click elsewhere closes it")
	await finger(Vector2(700, y), Vector2(1000, y)); await still()
	ok(s._view < held + 300, "a finger drags it back (%d)" % s._view)
	v = s._view
	_button(Vector2(900, y), true, MOUSE_BUTTON_WHEEL_DOWN); _button(Vector2(900, y), false, MOUSE_BUTTON_WHEEL_DOWN); await frames(1); await still()
	ok(s._view > v + 100, "the wheel scrolls it"); v = s._view
	_button(at(s._buttons.keys().filter(shows)[0]), true, MOUSE_BUTTON_WHEEL_UP); _button(at(s._buttons.keys().filter(shows)[0]), false, MOUSE_BUTTON_WHEEL_UP); await frames(1); await still()
	ok(s._view < v, "the wheel over a stop too")
	await click(at(s._buttons.keys().filter(shows)[0])); ok(s._sheet != null, "and a click still picks a stop after the wheel"); s._close_sheet(); await still()
	for i in 40: s.on_look(Vector2(1, 0), 0.1)
	ok(s._view == w and shows(main.run.map.floors[-1][0].id), "the right stick reaches the boss and stops there")
	s._bar.value = 0; ok(s._view == 0, "the bar scrolls it"); s._bar.value = 200; ok(s._view == 200, "the bar follows")
	await drag(Vector2(300, y), Vector2(1200, y)); await still(); ok(s._view == 0, "it never runs past its end")

func picking() -> void:
	main.instant = true   # no glides, for speed
	for hops in [0, 5, 11]:
		await open(a_run(40 + hops, hops))
		for id in s._map.stop_ids():
			s._scout(id); await still(); await frames(1)
			ok(shows(id), "a picked stop is brought into view")
			var r: Rect2 = s._sheet.get_global_rect()
			ok(Rect2(Vector2(0, 96), s.size - Vector2(0, 96)).encloses(r), "the pop-up is on screen (%s)" % r)
			ok(not s._map.card.intersects(s._map.stop_rect(id)), "the pop-up doesn't cover its stop")
			for k in Run.reachable(main.run): ok(not s._map.card.intersects(s._map.stop_rect(int(k))), "nor a stop you can go to")
	await proving()
	await elites()
	main.instant = false
	# the controller walks from stop to stop to the far end, and the map comes along
	await open(a_run(3, 0))
	await pad(JOY_BUTTON_DPAD_RIGHT); main.focus_default(); await frames(1)
	for i in 30:
		await pad(JOY_BUTTON_DPAD_RIGHT)
		var f := root.gui_get_focus_owner()
		if f in s._buttons.values():
			await still(); ok(shows(s._buttons.find_key(f)), "the stop with the controller's focus is in view")
		if f == s._buttons[int(main.run.map.floors[-1][0].id)]: break
	var w: float = s._map.size.x - s.size.x
	ok(s._view > w * 0.75 or w == 0, "the controller scrolls by moving (%d)" % s._view)
	await pad(JOY_BUTTON_A); ok(s._sheet != null, "A opens a stop")
	await pad(JOY_BUTTON_B); ok(s._sheet == null and main.screen == s, "B closes it")
	root.get_node("GameSettings").pad_mode = false
	# the map drawn again in place keeps its place
	s._set_view(minf(700, w)); main.show_screen("map", {}, true); await frames(2); s = main.screen
	ok(s._view == minf(700, w), "the same map drawn again stays where it was")

# the Challenge's pop-up leaves the ways to it and on from it clear (it once stood on two of the three stops that led there)
func proving() -> void:
	var covered := 0
	var road := 0
	var n := 0
	for sd in 10:
		await open(a_run(200 + sd, 0))
		var m = s._map
		for id in m.stop_ids():
			if not m._node[id].has("dare"): continue
			n += 1
			s._scout(id); await frames(1)
			for r in m._roads:
				if r.x != id and r.y != id: continue
				if m.card.intersects(m.stop_rect(r.y if r.x == id else r.x)): covered += 1
				for p in m._roads[r]: if m.card.has_point(m._xf * p): road += 1
	ok(n >= 8 and covered <= 2 and road <= 16, "over %d Challenges the pop-ups hide %d stops joined to them and %d steps of road" % [n, covered, road])

# an elite's pop-up says what it is and the relics a win gives (Evan, 2026-12-24: "Yes, add it"), as many as the win then offers, and
# still fits with a relic of its own, a twist and a challenge
func elites() -> void:
	var all: Array = GD.RUN.RELICS.filter(func(r): return not r.get("team", false)).map(func(r): return r.id)   # those a run alone can be offered
	var n := 0
	for sd in [root.size.x % 7]:   # another map at each window
		for x in [["pick 1 of 3 relics", 0, "", 0], ["pick 1 of 3 relics", 1, "", 0], ["pick 1 of 3 relics", 5, "hourglass", 0], ["pick 2 of 3 relics", 0, "gauntlet", 0], ["pick 2 of 3 relics", 5, "gauntlet", 0], ["pick 2 of 3 relics", 1, "sundered", 0],
				["pick 1 of 2 relics", 0, "", 2], ["a relic", 0, "", 1], ["2 relics", 0, "gauntlet", 2], ["", 0, "", all.size()]]:
			var run := a_run(70 + sd, 0)
			while run.map.floors.all(func(row): return row.all(func(m): return m.type != "elite")): run = a_run(int(run.seed) + 100, 0)   # a single path may have none
			if x[1]: Run.setTier(run, x[1])
			var stops: Array = []
			for row in run.map.floors: stops += row.filter(func(m): return m.type == "elite")
			if x[3]: run.relics = all.slice(0, all.size() - x[3]) if x[3] < all.size() else all.duplicate()
			for stop in [stops[-(n % 2)]]:   # before and after the mid-run boss in turn
				n += 1
				if x[2] != "": run.dare = {"id": x[2], "stops": [stop.id]}
				if stop.enemy.get("modifier") == null: stop.enemy.modifier = GD.RUN.TWISTS[n % GD.RUN.TWISTS.size()].id
				if stop.enemy.get("second") == null: stop.enemy.second = "veins" if stop.enemy.modifier != "veins" else "restless"
				await open(run)
				s._scout(stop.id); await frames(1)
				var at := "%s, tier %d, %s" % [x[0], x[1], x[2]]
				var said: String = s._sheet.find_child("Elite", true, false).get_parsed_text()
				ok(said == ("Elite  Win: %s." % x[0] if x[0] != "" else "Elite"), "%s: the pop-up says \"%s\"" % [at, said])
				ok(s._sheet.find_child("Elite", true, false).get_line_count() == 1, at + ": in one line")
				var words := "\n".join(s._sheet.find_children("*", "RichTextLabel", true, false).map(func(l): return l.get_parsed_text()))
				ok(words.count("relics") == (1 if "relics" in x[0] else 0) and not "a relic for" in words, at + ": it counts the relics once: " + words)
				ok(Rect2(Vector2(0, 96), s.size - Vector2(0, 96)).encloses(s._sheet.get_global_rect()), "%s: the pop-up is on screen (%s)" % [at, s._sheet.get_global_rect()])
				ok(not s._map.card.intersects(s._map.stop_rect(stop.id)), at + ": and doesn't cover its stop")
				var won: Dictionary = run.duplicate(true)
				won.at = stop.id; won.phase = "loadout"
				ok(Run.finishBattle(won, true), at + ": won")
				var o = won.offer.get("relics")
				ok([won.offer.get("relicPicks", 1) if o != null else 0, o.size() if o != null else 0] == Run.relicPrize(run, stop), "%s: a win offers %s, the pop-up went by %s" % [at, o, Run.relicPrize(run, stop)])
	for row in main.run.map.floors:
		if row[0].type in ["battle", "midboss", "boss"]:
			s._scout(row[0].id); await frames(1)
			ok(s._sheet.find_child("Elite", true, false) == null, "no such line on a " + row[0].type)

# what a run's map is dressed with (war_map.gd _scatter, _flow): every land's places, one river with its bridge, and nothing in the way of a stop or a road
func dressing() -> void:
	Run.CFG().branching = false
	for seed_ in [3, 41, 77, 205, 512, 999]:
		await open(a_run(seed_, 0))
		var m = s._map; var had := {}
		for o in m._props: had[o[1]] = true
		for l in 3: ok(m.SITES[l].filter(func(x): return had.has(x)).size() >= 4, "seed %d: land %d has its places" % [seed_, l])
		ok(m._bridges.size() >= 1, "seed %d: a bridge where the road meets the river" % seed_)
		for o in m._props:
			if had.size() and not (o[1] in m.SITES[0] + m.SITES[1] + m.SITES[2]): continue
			var z: Vector2 = m._tex(o[1] + ".png").get_size() * m.ART * Vector2(0.62, 1)
			var box := Rect2(o[0] - Vector2(z.x / 2, z.y), z)
			ok(m._pos.values().all(func(p): return not box.grow(36).has_point(p)), "seed %d: %s stands clear of every stop" % [seed_, o[1]])
			ok(m._roads.values().all(func(r): return Array(r).all(func(p): return not box.has_point(p))), "seed %d: and of the road" % seed_)
	Run.CFG().branching = true

func other_runs() -> void:
	# a run saved before a floor stood between the battles and the mid-run boss: that one taken out
	for drop in [[4], [4, 7, 8]]:
		var run := a_run(9, 0)
		for f in drop: _drop_floor(run, f)
		await open(run)
		var mid := -1.0; var last := -1.0
		for row in run.map.floors:
			ok(s._map.stop_pos(row[0].id).x > last, "floors go left to right"); last = s._map.stop_pos(row[0].id).x
			if row[0].type == "midboss": mid = last
		ok(absf(mid - pass_x()) < 2, "the mid-run boss stands in the pass")

	# a run saved when it had 17 floors (Evan cut four on 2026-12-24)
	var plan: Array = Run.CFG().floorPlan
	Run.CFG().floorPlan = ["battle", "battle", "other", "battle", "mixed", "supply", "midboss", "other", "battle", "battle", "mixed", "battle", "other", "battle", "battle", "supply", "boss"]
	var olds := range(30, 36).map(func(sd): return _one_forge(a_run(sd, 0)))
	Run.CFG().floorPlan = plan
	for run in olds:
		await open(run)
		var ids: Array = s._map.stop_ids()
		ok(run.map.floors.size() == 17 and absf(s._map.stop_pos(run.map.floors[6][0].id).x - pass_x()) < 2, "a 17-floor run has the mid-run boss in the pass")
		for i in ids.size():
			for k in i:
				ok(s._map.stop_pos(ids[i]).distance_to(s._map.stop_pos(ids[k])) > s._map.stop_radius(ids[i]) + s._map.stop_radius(ids[k]) + 6, "its stops don't touch")

# with one stop below each boss, as when it was a Camp (until 2026-12-27; a Forge once loaded)
func _one_forge(run: Dictionary) -> Dictionary:
	var F: Array = run.map.floors
	for f in [5, 15]:
		F[f] = [F[f][0]]
		F[f][0].type = "upgrade"
		for n in F[f - 1]: n.next = [F[f][0].id]
	return run

func pass_x() -> float: return (s._map._xf * Vector2(s._map.PASS, 0)).x   # on the sheet as it is drawn on this window

func _drop_floor(run: Dictionary, f: int) -> void:
	var rows: Array = run.map.floors
	f = mini(f, rows.size() - 2)
	for n in rows[f - 1]: n.next = [rows[f + 1][0].id]
	rows.remove_at(f)
	for i in rows.size():
		for n in rows[i]: n.floor = i

func guide() -> void:
	where = "guide"
	await open(a_run(5, 0))
	s.bring_into_view(s._buttons[int(main.run.map.floors[-1][0].id)])
	await still(); ok(shows(main.run.map.floors[-1][0].id), "the Guide's boss is brought into view")
