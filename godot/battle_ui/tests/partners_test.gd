# The co-op partner buttons (godot/battle_ui/partner_rows.gd): one for each other player under the gold, that says whose base it opens,
# with the key, their gold and income, the buildings they still have to place and a tick once ready; the same width all round and clear of the
# lists around them; in a fight all keep their name and gold, more than one on low lines; and a player who left. And what each
# picked for the tower: yours by your tower, a partner's on their button, and the boxes of the pick are about your own bonuses alone.
# Run: godot --headless --path . -s res://godot/battle_ui/tests/partners_test.gd
# Pictures instead (needs a display): --windowed --resolution 1920x1080 ... -- --shots DIR [--size 1280x800] [--text 1.3] [--safe] [--n 3]
extends SceneTree

const LEADERS := ["magra", "odrane", "ilvane", "hadrum"]
const IDS := [["o_fire", "u_earth", "de_shadow", "e_light", "o_frost", "h_storm"], ["d_fire", "e_storm", "u_frost"], ["de_fire", "h_light", "o_earth", "e_frost"]]

# what the battle asks the room (godot/net/coop_session.gd)
const Session := preload("res://godot/net/coop_session.gd")
class Net:
	var ready: Array
	var away: Array
	var me := 0
	func _init(n: int) -> void:
		for i in n: ready.append(false); away.append(false); votes.append(1)
	func battle_team() -> Dictionary: return {"ready": ready, "away": away}
	func battle_is_ready() -> bool: return ready[me]
	func battle_ready_count() -> Array: return [ready.count(true), away.count(false)]
	func battle_request(_a: String, _args: Array) -> void: pass
	# the speed vote, answered at once by the session's own count
	var votes: Array
	func battle_speeds() -> Dictionary: return {"votes": range(votes.size()).map(func(p): return 0 if away[p] else votes[p]), "on": Session.tally(votes, away)}
	func vote_speed(v: int) -> void: votes[me] = v
	func battle_pace() -> float: return battle_speeds().on
	func battle_may_tick() -> bool: return true

var fails := 0
func ok(c: bool, what: String) -> void:
	if c: return
	fails += 1; print("FAIL ", what)

func _init() -> void:
	_run.call_deferred()

func frames(n := 3) -> void:
	for i in n: await process_frame

const UI := preload("res://godot/battle_ui/ui_skin.gd")
const GD := preload("res://godot/sim/game_data.gd")
const Match := preload("res://godot/battle_ui/matchups.gd")
var Ctl; var Sim; var Coop
var s; var ctl; var hud

func start(n: int, me := 0) -> Net:
	var set_: Dictionary = Ctl.sample_setup(7).duplicate(true)
	set_.opts.player.rules["commander"] = LEADERS[0]
	set_.opts["coop"] = range(n - 1).map(func(i): return {"ids": IDS[i].duplicate(), "enemy": Sim.rollEnemy(31 + i), "player": {"rules": {"commander": LEADERS[i + 1]}}, "foe": {}})
	ctl.st = {}
	ctl.me = 2 * me
	ctl.coop_names = ["Evan", "Sam", "Robin the Unusually Long Name", "Kit"].slice(0, n)
	var net := Net.new(n)
	net.me = me
	ctl.net = net
	s.start(set_, {"record": {}})
	return net

# in one place still? The plate's "Income" is a RichTextLabel, whose width can settle a pixel or two late, so that much doesn't count
func still(a: Rect2, b: Rect2) -> bool:
	return maxf(maxf(absf(a.position.x - b.position.x), absf(a.position.y - b.position.y)), maxf(absf(a.size.x - b.size.x), absf(a.size.y - b.size.y))) <= 2.5

func row(p: int) -> Control: return hud.partners.find_child("Partner%d" % p, true, false)
func income(side) -> String: return "+" + preload("res://godot/ui/core/card_text.gd").whole(Sim.incomePreview(side, ctl.st.round))
func shown(c: Node, what: String) -> Control: return c.find_child(what, true, false)

func apart(list: Array, at: String) -> void:
	var screen := Rect2(Vector2.ZERO, hud.root.get_viewport_rect().size).grow(8)   # the console leans a little over the edge
	for i in list.size():
		var a: Rect2 = list[i].get_global_rect()
		ok(screen.encloses(a), "%s: %s is on the screen (%s in %s)" % [at, list[i].name, a, screen])
		for j in i: ok(not a.grow(-1).intersects(list[j].get_global_rect().grow(-1)), "%s: %s and %s stay apart" % [at, list[i].name, list[j].name])

func _run() -> void:
	Ctl = load("res://godot/battle_ui/battle_controller.gd"); Sim = load("res://godot/sim/sim.gd"); Coop = load("res://godot/run/coop.gd")
	load("res://godot/sim/game_data.gd").ensure()
	var args := OS.get_cmdline_user_args()
	s = load("res://godot/battle_ui/battle_screen.tscn").instantiate(); root.add_child(s)
	ctl = s.ctl; hud = s.hud
	if "--shots" in args: await _shots(args); quit(); return
	for size in [Vector2i(1920, 1080), Vector2i(1280, 800)]:
		root.size = size
		for text in [1.0, 1.3]:
			s.set_access({"text": text})
			for n in [2, 3, 4]:
				await _team(n, "%s, text %s, %d players" % [size, text, n])
	s.set_access({})
	# alone there is nobody to show
	ctl.net = null; ctl.me = 0
	s.start(Ctl.sample_setup(7), {"record": {}}); await frames()
	ok(not hud.partners.visible, "no rows in a battle of your own")
	# somebody else's seat: the others, never yourself
	start(3, 1); await frames()
	ok(row(0) != null and row(1) == null and row(2) != null, "player 2 sees players 1 and 3")
	# the room's word reaches the battle's screen at once: who is ready, who left
	var ses = load("res://godot/net/coop_session.gd").new()
	var told := [0]
	ses.battle = {"b": 1, "ctl": null, "ready": {}, "away": [false, false], "reqs": [], "ops": [], "seq": 0}
	ses.view = {"coop": {"names": ["A", "B"]}}
	var drawn := [0]
	var count := func(): drawn[0] += 1
	ctl.changed.connect(count)
	ses.attach(ctl)
	ctl.changed.disconnect(count)
	ok(drawn[0] > 0, "joining the session draws who is there and who left again")
	ctl.changed.connect(func(): told[0] += 1)
	ses.battle_team_changed.emit()
	ok(told[0] == 1, "the screen hears who is ready")
	ok(ses.battle_team().ready.size() == 2 and ses.battle_team().away.size() == 2, "and can ask")
	if ses is Node: ses.free()
	print("partners test: %s" % ("OK" if fails == 0 else "%d failures" % fails))
	quit(1 if fails else 0)

func _team(n: int, at: String) -> void:
	var net := start(n); await frames()
	hud.hide_banner()
	var P = hud.partners
	ok(P.visible and range(1, n).all(func(p): return row(p) != null) and row(0) == null, at + ": a row for each other player")
	for p in range(1, n):
		var side = ctl.st.sides[2 * p]
		var r := row(p)
		ok(shown(r, "Gold").text == preload("res://godot/ui/core/card_text.gd").whole(side.gold), at + ": their gold")
		ok(shown(r, "Income").text == income(side), at + ": and their income")
		ok(shown(r, "Ready").modulate.a == 0.0, at + ": no tick yet")
		var nm: Label = shown(r, "Name")
		ok(nm.text == ctl.coop_names[p] and shown(r, "Of").text == "'s base", at + ": it says whose base it opens")
		ok(nm.size.x >= UI.px(60) or nm.size.x >= nm.get_theme_font("font").get_string_size(nm.text, HORIZONTAL_ALIGNMENT_LEFT, -1, nm.get_theme_font_size("font_size")).x, at + ": enough of the name shows (%d)" % nm.size.x)
		ok(r.size.x <= hud.gold_panel.size.x + 1.0, at + ": it is no wider than the gold (%d, %d)" % [r.size.x, hud.gold_panel.size.x])
		ok((shown(r, "Key") is Label) == (p == 1), at + ": the key stands on the one it opens")
		var many: int = side.loadout.size()
		ok(P.to_place(side) == many, at + ": everything is still to place")
		ok((shown(r, "ToPlace").get_child(1) as Label).text == str(many), at + ": a house and how many")
	apart([hud.gold_panel, P, hud.scouting, hud.cmd_panel, hud.tower_foe, hud.foe_gold], at + ", building")
	await _enemies(n, at)
	ok(is_equal_approx(P.get_global_rect().end.x, hud.gold_panel.get_global_rect().end.x), at + ": in line with the gold")
	# a partner builds, spends and gets ready
	var was: Rect2 = P.get_global_rect()
	var one = ctl.st.sides[2]
	var id: String = one.loadout[0].id
	for c in one.unlocked:
		if Sim.canPlace(one, one.loadout[0], c.x, c.y): ok(ctl.apply_net(2, "place", [id, c.x, c.y, 0]), at + ": a partner places"); break
	net.ready[1] = true; ctl.changed.emit(); await frames()
	ok(P.to_place(one) == one.loadout.size() - 1 and shown(row(1), "Gold").text == preload("res://godot/ui/core/card_text.gd").whole(one.gold), at + ": it leaves their hand and costs them")
	ok(shown(row(1), "Ready").modulate.a == 1.0, at + ": the tick is up")
	one.gold = 99990.0; ctl.changed.emit(); await frames()
	ok(still(P.get_global_rect(), was), at + ": the rows keep their size and place (%s, %s)" % [was, P.get_global_rect()])
	# pointing at one says who it is
	row(1).mouse_entered.emit(); await frames()
	ok(hud.tip.visible and hud.tip_txt.text.contains("Sam"), at + ": the tooltip has the name")
	ok(not hud.tip.get_global_rect().intersects(P.get_global_rect()), at + ": beside the rows")
	row(1).mouse_exited.emit(); await frames()
	# one leaves
	net.away[n - 1] = true; ctl.changed.emit(); await frames()
	ok(shown(row(n - 1), "Gold") == null and shown(row(n - 1), "Ready") == null, at + ": of a player who left only the face stays")
	ok(still(Rect2(was.position, P.get_global_rect().size), was), at + ": and the row's place (%s, %s)" % [was, P.get_global_rect()])
	# the fight: faces side by side
	ctl.apply_round(net.away); await frames(4)
	ok(P.visible and range(1, n - 1).all(func(p): return shown(row(p), "Gold") != null and shown(row(p), "Name").size.x >= UI.px(40)), at + ": name and gold stay in a fight")
	ok(P.size.y < was.size.y if n > 2 else still(P.get_global_rect(), was), at + ": lower, or as it was with one")
	ok(row(1).size.x <= hud.gold_panel.size.x + 1.0, at + ": no wider than the gold in a fight")
	if n > 2:   # a bounty shows at once, and nothing else changes
		var r := row(1); one.gold = 12345.0; await frames()
		ok(row(1) == r and shown(r, "Gold").text == "12,345", at + ": their gold is live in a fight")
	apart([hud.gold_panel, P, hud.scouting, hud.cmd_panel, hud.tower_foe, hud.foe_gold], at + ", fighting")
	# a controller can stand on them
	hud.pad_mode = true; hud.refresh(); await frames()
	row(1).grab_focus()
	ctl.changed.emit(); await frames()
	ok(row(1).has_focus(), at + ": a controller stays on a row")
	hud.pad_mode = false; hud.refresh(); await frames()
	await _tower(n, at)

# the scouting list in co-op: one list of every enemy base's units, each once, since they all share your lane
func _enemies(n: int, at: String) -> void:
	var L = hud.scouting
	var words := func() -> Array: return L.find_children("*", "Label", true, false).filter(func(l): return not l.is_queued_for_deletion()).map(func(l): return l.text)
	var tip_of := func(row: Control) -> String:
		row.mouse_entered.emit(); await frames()
		var t: String = hud.tip_txt.text
		row.mouse_exited.emit(); await frames()
		return t
	ok(words.call() == ["Enemy mines", "Lv 0"], at + ": nobody met yet, only the mines: %s" % [words.call()])
	for p in n: ctl.st.sides[2 * p + 1].mine = p
	ctl.changed.emit(); await frames()
	ok(words.call() == ["Enemy mines", "Lv 0-%d" % (n - 1)], at + ": the lowest and the highest mine: %s" % [words.call()])
	var t: String = await tip_of.call(L._box.get_child(0))
	ok(t.contains("Lv " + ", ".join(range(n - 1, -1, -1))) and t.contains("in total"), at + ": the tooltip has them all: " + t)
	for p in n: ctl.st.sides[2 * p + 1].mine = 2
	ctl.changed.emit(); await frames()
	ok(words.call()[1] == "Lv 2", at + ": all alike, one number")
	for p in n: ctl.st.sides[2 * p + 1].mine = 0
	var names: Array = GD.BUILDINGS.filter(func(d): return d.get("unit") != null and d.unit.kind == "melee").map(func(d): return d.unit.name)
	var crow := {"n": 3, "kind": "flying", "dt": "Piercing", "at": "Light", "el": null}
	var one := {"n": 1, "kind": "melee", "dt": "Slashing", "at": "Heavy", "el": "Frost"}
	for many in [1, 4, 9]:   # units each base sent
		for p in n:
			var log := {}
			for i in many: log[names[p * 4 + i]] = one.duplicate()   # some come from two bases
			ctl.st.sides[2 * p + 1].spawnLog = log
		ctl.st.sides[2 * n - 1].spawnLog["Stormcrow"] = crow
		ctl.changed.emit(); await frames(4)
		var rows: Array = L._foes().map(func(r): return r.get_meta("foe"))
		ok(rows.size() <= L.MAX_ROWS and rows.size() >= mini(2, many), "%s: %d each, %d rows" % [at, many, rows.size()])
		ok(rows.any(func(f): return f.fly), "%s: %d each, a flyer only a partner's enemy sends is on the list" % [at, many])
		var seen: Array = L._foes().map(func(r): return r.find_children("*", "Label", true, false)[0].text)
		ok(seen.all(func(x): return seen.count(x) == 1), "%s: %d each, each unit once: %s" % [at, many, seen])
		ok(L._box.get_children().filter(func(r): return not r.is_queued_for_deletion()).size() == 1 + rows.size(), at + ": no line and no heads between them")
		ok(not words.call().any(func(w): return w.contains("Facing")) and not (await tip_of.call(L._foes()[0])).contains("facing"), at + ": nor whose they are")
		apart([hud.gold_panel, hud.partners, L, hud.cmd_panel, hud.tower_foe, hud.foe_gold], "%s, %d enemies each" % [at, many])
	# the tags on the cards know them too
	var ids: Array = ctl.loadout_ids().filter(func(id): return GD.DEF[id].get("unit") != null and Match.verdict(Match.of_def(ctl, GD.DEF[id]), Match._unit("Piercing", "Light", null, "flying", {})) == "cant")
	for id in ids: ok(hud.against[id].tag != null and hud.against[id].tag.get_child(0).get_children().any(func(c): return "how" in c and c.how == "cant"), "%s: %s says it can't hit the flyer" % [at, id])
	# the same unit from two bases: one row with both counted, or two when it differs, each with what sets it apart
	for p in n: ctl.st.sides[2 * p + 1].spawnLog = {names[0]: one.merged({"n": 2 + p}, true)} if p < 2 else {}
	ctl.changed.emit(); await frames(4)
	ok(words.call().slice(2) == [names[0], "×5"], at + ": counted together: %s" % [words.call()])
	ctl.st.sides[3].spawnLog[names[0]].el = "Fire"; ctl.changed.emit(); await frames(4)
	ok(words.call().slice(2) == [names[0], "×3", names[0], "×2"], at + ": of two elements, a row each: %s" % [words.call()])
	ok(L._foes().map(func(r): return r.get_child(1).texture) == [UI.icon_tex("e_Fire"), UI.icon_tex("e_Frost")], at + ": with its element")
	ok(ctl.foe().spawnLog[names[0]].n == 2, at + ": and the battle's own counts stay")
	# where each fights alone, only yours
	ctl.st.strips = n; ctl.changed.emit(); await frames()
	ok(ctl.sundered() and words.call().slice(2) == [names[0], "×2"] and words.call()[0] == "Enemy mine", at + ": alone on a strip, only your own enemy: %s" % [words.call()])
	ctl.st.strips = 0
	# the Split Lane boss: every player's units are on both lanes
	ctl.st.strips = 2; ctl.st.twists["riven"] = true; ctl.changed.emit(); await frames()
	if ctl.riven(): ok(ctl.lane_foes().size() == n, at + ": all of them in a split lane fight")
	else: ok(false, at + ": the split lane stands in the test")
	ctl.st.twists.erase("riven"); ctl.st.strips = 0
	for p in n: ctl.st.sides[2 * p + 1].spawnLog = {}
	ctl.changed.emit(); await frames()

# everyone picks the tower's element and faction for themselves (Evan, 2026-12-28), and sees what the others picked
func _tower(n: int, at: String) -> void:
	start(n); await frames()
	hud.hide_banner()
	for k in range(0, 2 * n, 2):
		var side = ctl.st.sides[k]
		side.gold = 9000.0
		for d in side.loadout.slice(0, 3):
			for c in side.unlocked:
				if Sim.canPlace(side, d, c.x, c.y): ctl.apply_net(k, "place", [d.id, c.x, c.y, 0]); break
	ctl.deselect(); await frames()
	var was: Rect2 = hud.partners.get_global_rect()
	var mark := func(p: int, what: String): return shown(row(p), what)
	ok(range(1, n).all(func(p): return mark.call(p, "Element") == null and mark.call(p, "Faction") == null), at + ": nobody has picked")
	# a partner goes first: it shows on their button, and neither opens a pick for you nor counts for you
	var counts: Dictionary = ctl.side().counts.duplicate()
	for q in 3: ctl.apply_net(2, "upgradeTower", [])
	ok(not ctl.needs_element() and not ctl.needs_faction() and ctl.side().towerLvl == 0, at + ": a partner's upgrades ask nothing of you")
	var fa: String = Sim.towerFactions(ctl.st.sides[2])[-1]
	ok(ctl.apply_net(2, "chooseElement", ["Storm"]) and ctl.apply_net(2, "chooseFaction", [fa]), at + ": they pick")
	await frames()
	ok(mark.call(1, "Element").texture == UI.icon_tex("e_Storm") and mark.call(1, "Faction").texture == UI.icon_tex("f_" + fa), at + ": their picks are on their button")
	ok(range(2, n).all(func(p): return mark.call(p, "Element") == null), at + ": and on nobody else's")
	ok(not hud.tower_you.find_child("Element", true, false).visible and not hud.box.tags.tower.panel.find_child("Element", true, false).visible and ctl.side().counts == counts, at + ": not by your tower, nor in your bonuses")
	ok(still(hud.partners.get_global_rect(), was), at + ": the rows keep their size (%s, %s)" % [was, hud.partners.get_global_rect()])
	ok(row(1).size.x <= hud.gold_panel.size.x + 1.0, at + ": no wider than the gold with them")
	row(1).mouse_entered.emit(); await frames()
	ok(hud.tip_txt.text.contains("Tower Lv 3: Storm, " + fa), at + ": the tooltip says it: " + hud.tip_txt.text)
	row(1).mouse_exited.emit(); await frames()
	# yours
	ok(ctl.apply_net(0, "upgradeTower", []), at + ": your first upgrade"); ctl.changed.emit(); await frames()
	ok(ctl.picking_element() and hud.tower_pick.is_visible_in_tree(), at + ": your pick is open")
	var want := 0
	for x in ctl.element_choices():
		var box: Control = hud.tower_pick.get_node("Box" + x.el)
		ok(not x.has("mates") and box.get_node_or_null("Mates") == null and not range(1, n).any(func(p): return x.tip.contains(ctl.coop_names[p])), at + ": only what it brings you to")
		if x.el == "Fire": want = x.to
		var t: RichTextLabel = box.get_node("Text")
		ok(t.get_content_height() <= t.size.y + 1.0, "%s: %s's words fit (%d of %d)" % [at, x.el, t.get_content_height(), t.size.y])
	ctl.apply_net(0, "chooseElement", ["Fire"]); await frames()
	ok(int(ctl.side().counts.Fire) == want and hud.box.tags.tower.panel.find_child("Element", true, false).texture == UI.icon_tex("e_Fire"), at + ": you get it, and it stands by your tower's level")
	ok(not hud.tower_you.find_child("Element", true, false).visible, at + ": not beside the life the whole team shares")
	ok(ctl.st.sides[2].towerEl == "Storm" and mark.call(1, "Element").texture == UI.icon_tex("e_Storm"), at + ": theirs stays")
	# your faction: of your own deck only
	for q in 2: ctl.apply_net(0, "upgradeTower", [])
	await frames()
	ok(ctl.picking_faction() and ctl.faction_choices().map(func(x): return x.fa) == Sim.towerFactions(ctl.side()), at + ": the factions you brought")
	ctl.apply_net(0, "chooseFaction", [ctl.faction_choices()[0].fa]); await frames()
	# in the fight they stay on a row of its full height, and the tooltip of a low one has them
	ctl.apply_round([]); await frames(4)
	ok((mark.call(1, "Element") != null) == (n == 2) and shown(row(1), "Name").size.x >= UI.px(20), at + ": in the fight, and the name still shows")
	row(1).mouse_entered.emit(); await frames()
	ok(hud.tip_txt.text.contains("Tower Lv 3: Storm, " + fa), at + ": the tooltip says it in the fight")
	row(1).mouse_exited.emit(); await frames()
	apart([hud.gold_panel, hud.partners, hud.scouting, hud.cmd_panel, hud.tower_foe, hud.foe_gold], at + ", fighting with picks")

func _shots(args: PackedStringArray) -> void:
	var out: String = args[args.find("--shots") + 1]
	DirAccess.make_dir_recursive_absolute(out)
	var gs := root.get_node_or_null("GameSettings")
	if "--safe" in args and gs != null: gs.access["colors"] = "safe"
	s.set_access({"text": float(args[args.find("--text") + 1]) if "--text" in args else 1.0, "colorblind": "--safe" in args})
	if "--size" in args:
		var z: PackedStringArray = args[args.find("--size") + 1].split("x")
		DisplayServer.window_set_size(Vector2i(int(z[0]), int(z[1]))); root.size = Vector2i(int(z[0]), int(z[1]))
		await create_timer(0.5).timeout
	var pre := "%d%s%s_" % [root.size.x, "_text" + args[args.find("--text") + 1] if "--text" in args else "", "_safe" if "--safe" in args else ""]
	for n in [int(args[args.find("--n") + 1])] if "--n" in args else [2, 3, 4]:
		var net := start(n)
		for k in [2, 4]:
			var side = ctl.st.sides[k] if k < ctl.st.sides.size() else null
			if side == null: continue
			for d in side.loadout.slice(0, 2):
				for c in side.unlocked:
					if Sim.canPlace(side, d, c.x, c.y): ctl.apply_net(k, "place", [d.id, c.x, c.y, 0]); break
		for x in [[0, 3, "Fire"], [2, 3, "Storm"], [4, 1, "Frost"]]:
			if x[0] >= ctl.st.sides.size(): continue
			ctl.st.sides[x[0]].gold += 400.0 * x[1]
			for q in x[1]: ctl.apply_net(x[0], "upgradeTower", [])
			ctl.apply_net(x[0], "chooseElement", [x[2]])
			if x[1] == 3: ctl.apply_net(x[0], "chooseFaction", [Sim.towerFactions(ctl.st.sides[x[0]])[0]])
		net.ready[1] = true
		ctl.foe().gold = 99990.0; Sim.upgradeMine(ctl.st, 1)
		if n == 4: net.away[3] = true
		for id in ["h_fire", "o_earth"]:
			ctl.pick_card(id)
			var cells: Array = ctl.ok_cells().keys()
			if cells.size(): ctl.apply_net(0, "place", [id, cells[0].x, cells[0].y, 0])
		ctl.deselect()
		await create_timer(3.5).timeout
		hud.hide_banner(); await frames()
		await _grab(out.path_join(pre + "%dp_build.png" % n))
		if n == 3: row(1).mouse_entered.emit(); await frames(); await _grab(out.path_join(pre + "3p_tip.png")); row(1).mouse_exited.emit()
		ctl.apply_round(net.away)
		await create_timer(7.0).timeout
		hud.hide_banner(); await frames()
		await _grab(out.path_join(pre + "%dp_fight.png" % n))

func _grab(path: String) -> void:
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(path)
	print("shot ", path)
