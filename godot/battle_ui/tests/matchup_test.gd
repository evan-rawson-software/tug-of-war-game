# Good or bad against (godot/battle_ui/matchups.gd; Evan, 2026-12-23 and 2026-12-25): the word beside each enemy in the scouting list
# is what the battle's own sums come to, the list doesn't move for it, enemies not met yet and auras say nothing, the tags over the hand
# say the same, and pointing at an enemy marks the cards and buildings that beat it and dims those it beats.
# Run: godot --headless --path . -s res://godot/battle_ui/tests/matchup_test.gd
extends SceneTree

const GD := preload("res://godot/sim/game_data.gd")
const Sim := preload("res://godot/sim/sim.gd")
const Ctl := preload("res://godot/battle_ui/battle_controller.gd")
const Match := preload("res://godot/battle_ui/matchups.gd")

var fails := 0
func ok(c: bool, what: String) -> void:
	if c: return
	fails += 1; print("FAIL ", what)

func _init() -> void:
	_run.call_deferred()

func frames(n := 3) -> void:
	for i in n: await process_frame

# what a hit of 100 comes to in the battle itself
func hit(st: Dictionary, a: Dictionary, b: Dictionary) -> float:
	var us := []
	for i in 2:
		var x: Dictionary = [a, b][i]
		var u = Sim.summon(st, i, "skeleton", 30.0 + i)
		u.dt = x.dt; u.at = x.at; u.se = x.el; u.sf = null; Sim.setTraits(u, {}); u.maxHp = 1e6; u.hp = 1e6
		us.append(u)
	return Sim.dealDamage(st, us[0], us[1], 100.0, a.dt, {}) / 100.0

func sums() -> void:
	var st := Sim.newBattle(["h_frost", "o_fire"], Sim.rollEnemy(1))
	for dt in GD.TYPE_TABLE:
		for at in GD.TYPE_TABLE[dt]:
			for els in [["Fire", "Frost"], ["Frost", "Fire"], ["Fire", "Earth"], [null, "Fire"], ["Aether", "Fire"]]:
				var a := {"dt": dt, "at": "Light", "el": els[0]}; var b := {"dt": "Magic", "at": at, "el": els[1]}
				var want := hit(st, a, b)
				ok(absf(Match.deals(a, b) - want) < 0.001, "%s on %s, %s on %s: %.2f, the battle says %.2f" % [dt, at, els[0], els[1], Match.deals(a, b), want])
	var wolf := {"dt": "Slashing", "at": "Light", "el": "Frost"}; var pike := {"dt": "Piercing", "at": "Heavy", "el": "Earth"}
	ok(Match.verdict(wolf, pike) == "weak" and Match.verdict(pike, wolf) == "strong" and Match.verdict(wolf, wolf) == "" and Match.verdict({}, pike) == "", "wolves against pikemen, and against each other")
	var crow := {"dt": "Piercing", "at": "Unarmored", "el": null, "fly": true, "air": true}
	ok(Match.verdict(wolf.merged({"air": false}), crow) == "cant" and Match.beats(wolf.merged({"air": false}), crow) == -1 and Match.deals(wolf.merged({"air": true}), crow) == 2.0, "what can't hit flyers does a flyer no harm")
	var gargoyle := {"dt": "Siege", "at": "Heavy", "el": null, "fly": true, "air": true}   # it fights units like any other flyer (Evan, 2026-12-29)
	ok(Match.verdict(gargoyle, pike.merged({"air": false})) == "strong" and Match.verdict(pike.merged({"air": false}), gargoyle) == "cant" and Match.verdict(crow, gargoyle) == "", "a Gargoyle hits units, and those on foot can't hit it")
	for d in GD.BUILDINGS:   # the same as the battle's own word on who can hit flyers
		if d.get("unit") == null: continue
		var spec: Dictionary = d.unit.duplicate(true); spec.sup = []
		var u = Sim.makeUnit(st, 0, spec, 5.0, 0, null, d.element, true)
		var m := Match._unit(u.dt, u.at, u.se, str(u.kind), u.traits)
		ok(m.air == Sim.canHitAir(u) or Sim.truthy(d.unit.traits.get("wings")), "%s: %s" % [u.name, m])
	ok(Match.beats(wolf, pike) == -1 and Match.beats(pike, wolf) == 1 and Match.beats(wolf, wolf) == 0 and Match.beats({}, pike) == 0, "who beats whom")

# Skyhook Charm lets melee hit flyers: a card in hand says so as a placed building does (critic pass 20)
func skyhook() -> void:
	var crow := {"dt": "Piercing", "at": "Unarmored", "el": null, "fly": true, "air": true}
	for on in [false, true]:
		var setup: Dictionary = Ctl.sample_setup(7).duplicate(true)
		setup.playerIds = ["o_earth", "e_fire"]; setup.opts.player = {"rules": {"skyhook": true} if on else {}}
		var c = Ctl.new(); c.start(setup, {})
		ok((Match.deals(Match.of_def(c, GD.DEF.o_earth), crow) > 0) == on, "Grunts in hand against flyers, Skyhook Charm %s" % on)
		ok(not GD.DEF.o_earth.unit.traits.has("reach"), "the building itself is unchanged")
		c.side().gold = 10000.0; c.pick_card("o_earth")
		for cell in c.side().unlocked:
			if c.place_at(cell): break
		ok(c.side().placed.size() == 1 and (Match.deals(Match.of_def(c, GD.DEF.o_earth, c.side().placed[0]), crow) > 0) == on, "and once they are placed")

# the list goes by what the enemy units you have seen can do, not by their building's card: Skyhook Charm and the Dawn Cannon's
# level 4 path let some hit flyers (critic pass 22). A building not seen yet, or a path taken since, says nothing
func seen() -> void:
	var crow := {"dt": "Piercing", "at": "Unarmored", "el": null, "fly": true, "air": true}
	for on in [false, true]:
		var setup: Dictionary = Ctl.sample_setup(7).duplicate(true)
		setup.enemy.pool = ["o_earth"]; setup.enemy.opening = []
		var c = Ctl.new(); c.start(setup, {})
		var foe = c.foe()
		if on: foe.rules["skyhook"] = true
		if foe.placed.is_empty():
			foe.gold = 10000.0
			for cell in foe.unlocked:
				if Sim.place(c.st, 1, "o_earth", cell.x, cell.y) != null: break
		ok(foe.placed.size() > 0 and c.seen_lines().is_empty(), "a building not seen fighting says nothing")
		Sim.startRound(c.st)
		for when in ["on the lane", "once they are gone"]:
			var l: Array = c.seen_lines()
			ok(l.size() == 1 and l[0].name == GD.DEF.o_earth.unit.name, "the Grunts are in the list, " + when)
			ok((Match.deals(Match.of_seen(l[0]), crow) > 0) == on, "enemy Grunts against flyers, Skyhook Charm %s, %s" % [on, when])
			c.st.units = []
		foe.rules["skyhook"] = true
		ok((Match.deals(Match.of_seen(c.seen_lines()[0]), crow) > 0) == on, "and only what has been seen counts")
	for path in [null, "A", "B"]:   # B is Flak
		var setup: Dictionary = Ctl.sample_setup(7).duplicate(true)
		setup.enemy.pool = ["d_light"]; setup.enemy.opening = []
		var c = Ctl.new(); c.start(setup, {})
		c.foe().gold = 10000.0
		for cell in c.foe().unlocked:
			if c.foe().placed.is_empty(): Sim.place(c.st, 1, "d_light", cell.x, cell.y)
		c.foe().placed[0].level = 4; c.foe().placed[0].path = path
		Sim.startRound(c.st)
		var l: Array = c.seen_lines()
		ok(l.size() == 1 and Match.of_seen(l[0]).air == (path == "B"), "enemy Dawn Cannon with path %s" % path)
	# one unit that can among some that can't is enough
	var c = Ctl.new(); c.start(Ctl.sample_setup(7), {})
	c.st.units = []; c.foe().spawnLog = {}
	for air in [false, true, false]: Sim.setTraits(Sim.summon(c.st, 1, "skeleton", 40.0), {"reach": air})
	ok(c.seen_lines().size() == 1 and Match.of_seen(c.seen_lines()[0]).air, "one that can hit flyers is enough")

# one word for each enemy (Evan, 2026-12-25): the same as the battle's own sums, and never the same word on both sides
func words() -> void:
	var list = load("res://godot/battle_ui/hud_lists.gd").make("scouting")
	var seen_ := {}
	for ring in [true, false]:
		for dt in GD.TYPE_TABLE:
			for at in GD.TYPE_TABLE[dt]:
				for els in [["Fire", "Frost"], ["Frost", "Fire"], ["Aether", "Fire"], [null, null]]:
					for dt2 in GD.TYPE_TABLE:
						for fly in [false, true]:
							var a := {"dt": dt, "at": at, "el": els[0], "air": false}; var b := {"dt": dt2, "at": "Medium", "el": els[1], "fly": fly, "air": true}
							var v := Match.verdict(a, b, ring); var back := Match.verdict(b, a, ring); seen_[v] = true
							var x := Match.deals(a, b, ring); var y := Match.deals(b, a, ring)
							ok((v == "cant") == fly, "%s against %s: %s, only a flyer can't be hit" % [a, b, v])
							ok(back == {"strong": "weak", "weak": "strong", "cant": "strong", "": ""}[v], "%s one way, %s the other: %s, %s" % [v, back, a, b])
							ok(v != "strong" or x > y * 1.59, "strong only when it hits much harder (%.2f, %.2f)" % [x, y])
							list.me = a; list._ring = ring; ok(list.fares(b) == v, "the list says the same")
	ok(seen_.size() == 4 and Match.WORDS.keys().all(func(k): return seen_.has(k)), "all four words come up (%s)" % str(seen_.keys()))
	ok(Match.verdict({"dt": "Magic", "at": "Medium", "el": "Fire"}, {"dt": "Magic", "at": "Medium", "el": "Frost"}) == "", "the element ring alone makes no word")
	for t in Match.WORDS.values(): ok(not "%" in t, "a word, no number: " + t)
	for safe in [false, true]:
		Match.UI.colorblind = safe
		var g := Match.colour(true); var b := Match.colour(false)
		ok((g.b > g.r and b.r > b.b) if safe else (g.g > g.r and b.r > b.g), "the colours, colourblind-safe %s" % safe)
	Match.UI.colorblind = false
	list.free()
	# an enemy's element: its +20% isn't green. Yours is
	var Tip = load("res://godot/ui/core/element_tip.gd")
	ok("[color" in Tip.bb("Fire") and not "color" in Tip.bb("Fire", 16.0, true, null, true) and "+20%" in Tip.bb("Fire", 16.0, true, null, true), "an enemy's element in plain writing")
	var c := Label.new(); Tip.put(c, "Fire"); var cols := []
	for foes in [false, true]:
		c.set_meta("foes", foes)
		var t: Control = c._make_custom_tooltip(c.tooltip_text)
		cols.append(t.find_children("*", "Label", true, false).filter(func(l): return l.has_theme_color_override("font_color")).size())
		t.free()
	ok(cols == [2, 0], "and drawn (%s)" % str(cols)); c.free()
	# an aura's own number has a plus, so a bad roll never makes it red
	var ctl = Ctl.new(); ctl.start(Ctl.sample_setup(7), {})
	var M := float(GD.RUN.RUN_CFG.rollMax)
	var bad: String = ctl._roll_num("30%", {"roll": [-M, -M]}, 2); var worse: String = ctl._roll_num("30", {"roll": [-M, -M]}, 0)
	var hue := func(t: String) -> Color: return Color(t.get_slice("=", 1).get_slice("]", 0))
	ok(hue.call(bad).s < 0.2 and hue.call(worse).s > 0.4, "a bad roll: grey on an aura's plus, red on a plain number (%s, %s)" % [bad, worse])

# a tag over each card in the hand: whom it's strong against and whom it can't hit, else whom it's weak against
func tags(hud, ctl) -> void:
	var log: Dictionary = ctl.foe().spawnLog
	var many := {"Stormcrow": {"n": 4, "kind": "flying", "dt": "Piercing", "at": "Light", "el": null}}
	for k in ["Grunt", "Wolf", "Knight", "Bear", "Imp", "Golem"]: many[k] = {"n": 1, "kind": "melee", "dt": "Slashing", "at": "Heavy" if many.size() % 2 else "Light", "el": "Frost"}
	for foes in [log, many, {}]:
		for px in [Vector2i(1920, 1080), Vector2i(1280, 800)]:
			root.size = px; ctl.foe().spawnLog = foes; ctl.deselect(); hud.refresh(true); await frames(4)
			var H: Rect2 = hud.box.hand.get_global_rect(); var before := Rect2()
			for id in ctl.loadout_ids():
				var me := Match.of_def(ctl, GD.DEF[id]); var by := {"strong": 0, "cant": 0, "weak": 0, "": 0}
				for f in ctl.seen_lines(): by[Match.verdict(me, Match.of_seen(f), Match.ring_on(ctl))] += 1
				var t = hud.against[id].tag
				ok((t != null) == (by.strong + by.cant + by.weak > 0), "%s: a tag only when there's a word for someone (%s)" % [id, by])
				if t == null: continue
				var marks: Array = t.get_child(0).get_children().filter(func(c): return "how" in c).map(func(c): return c.how)
				ok(marks == (["weak"] if by.strong + by.cant == 0 else ["strong", "cant"].filter(func(k): return by[k] > 0)), "%s: %s of %s" % [id, marks, by])
				var faces: int = t.get_child(0).get_children().filter(func(c): return "shots" in c).size()
				ok(faces >= marks.size() and faces <= by.strong + by.cant + by.weak, "%s: a face for every mark at least (%d)" % [id, faces])
				var r: Rect2 = t.get_global_rect(); var c: Rect2 = hud.cards[id].button.get_global_rect()
				ok(r.end.y <= c.position.y + 3 and r.position.y > c.position.y - 60 and absf(r.get_center().x - c.get_center().x) < 2, "%s: over its card (%s, %s)" % [id, r, c])
				ok(not r.intersects(before), "%s: clear of the tag before it (%s, %s)" % [id, before, r]); before = r
				ok(t.mouse_filter == Control.MOUSE_FILTER_IGNORE, "and it lets the mouse through")
			var pick: String = ctl.loadout_ids()[0]
			ctl.pick_card(pick); await frames(4)
			ok(hud.against[pick].tag == null, "the picked card has none: the enemy list says it all")
			for id in hud.against: if hud.against[id].tag != null: ok(not hud.against[id].tag.get_global_rect().intersects(hud.mid_panel.get_global_rect()), "%s: the box over the hand leaves room for the tags" % id)
	# the longest names still leave the middle of the screen free
	root.size = Vector2i(1280, 800); ctl.foe().spawnLog = log; hud.refresh(true); await frames(4)
	for d in GD.BUILDINGS:
		if d.get("unit") == null: continue
		hud.scouting.compare(Match.of_def(ctl, d), d)
		ok(hud.scouting.position.x - hud.scouting.beside() > 1280 * 0.7, "%s's column is no wider than it should be (%d)" % [d.unit.name, hud.scouting.beside()])
	root.size = Vector2i(1920, 1080); ctl.foe().spawnLog = log; ctl.deselect(); hud.refresh(true); await frames(4)

func _run() -> void:
	GD.ensure()
	sums()
	words()
	skyhook()
	seen()
	root.size = Vector2i(1920, 1080)
	var s = load("res://godot/battle_ui/battle_screen.tscn").instantiate(); root.add_child(s)
	var ctl = s.ctl; var hud = s.hud
	s.start(Ctl.sample_setup(7), {"record": {}}); await frames()
	var list = hud.scouting
	# nothing met yet: nothing to say
	ctl.pick_card(ctl.side().loadout[0].id); await frames()
	ok(list.beside() == 0.0, "no enemy met yet: nothing said")
	# two enemies met last round
	ctl.foe().spawnLog = {"Pikeman": {"n": 2, "kind": "melee", "dt": "Piercing", "at": "Heavy", "el": "Earth"}, "Paladin": {"n": 1, "kind": "melee", "dt": "Slashing", "at": "Heavy", "el": "Light"}}
	var spawner := ""; var aura := ""
	for d in ctl.side().loadout:
		if d.get("unit") != null: spawner = d.id
		else: aura = d.id
	ctl.deselect(); hud.refresh(); await frames()
	var was: Rect2 = list.get_global_rect()
	ok(list.beside() == 0.0 and list._foes().size() == 2, "nothing picked: nothing said")
	ctl.pick_card(spawner); await frames()
	ok(list.beside() > 0 and list.me == Match.of_def(ctl, GD.DEF[spawner]), "a card picked is compared")
	ok(list.get_global_rect() == was, "and the list stays where it was")
	for r in list._foes(): ok(list.fares(r.get_meta("foe")) == Match.verdict(list.me, r.get_meta("foe")), "a row's word")
	ok(was.position.x - list.beside() > 0 and list.beside() < was.size.x, "the words stay narrower than the list")
	ok(is_equal_approx(list.get_theme_stylebox("panel").expand_margin_left, list.beside()), "and the panel's picture reaches behind them")
	if aura != "":
		ctl.pick_card(aura); await frames()
		ok(list.beside() == 0.0, "an aura has nothing to compare")
	# pointing at a card in the hand, without picking it
	ctl.deselect(); await frames()
	var btn: Button = hud.cards[spawner].button
	btn.mouse_entered.emit(); await frames()
	ok(list.beside() > 0, "pointing at a card is enough")
	var tip: String = hud.tip_txt.text
	ok(not tip.contains("strong vs") and not tip.contains("weak to " + "Piercing") and tip.contains(str(GD.DEF[spawner].unit.dt)), "its tooltip names its types and leaves the rest to the words")
	btn.mouse_exited.emit(); await frames()
	ok(list.beside() == 0.0, "and they go again")
	await tags(hud, ctl); list = hud.scouting
	# the other way round
	var placed = null
	ctl.side().gold = 99990.0
	ctl.pick_card(spawner); var cells: Array = ctl.ok_cells().keys(); ctl.cell_tap(cells[0].x, cells[0].y)
	for b in ctl.side().placed: placed = b
	ctl.deselect(); await frames()
	for r in list._foes().size():
		var foe: Dictionary = list._foes()[r].get_meta("foe")
		list._foes()[r].mouse_entered.emit(); await frames()
		for id in hud.cards:
			var b: Button = hud.cards[id].button
			if not b.is_inside_tree(): continue
			var how := Match.beats(Match.of_def(ctl, GD.DEF[id]), foe)
			var edge := b.get_node_or_null("Answer")
			ok((edge != null and edge.visible) == (how > 0), "%s: an edge only when it beats %s" % [id, foe])
			ok((b.modulate.r < 0.45) == (how < 0), "%s: dark only when %s beats it" % [id, foe])
		var h := Match.beats(Match.of_def(ctl, placed.def, placed), foe)
		ok(s.board._answers.get(s.board.models[placed.uid].node, 0) == h, "the building in the base is marked the same")
		list._foes()[r].mouse_exited.emit(); await frames()
	ok(s.board._answers.is_empty() and hud.cards.values().all(func(c): return c.button.get_node_or_null("Answer") == null or not c.button.get_node("Answer").visible), "the marks go when the pointer leaves")
	# with a controller: the card LB and RB pick, the building under the board's cursor, and a row that holds the focus
	hud.pad_mode = true; hud.refresh(); await frames()
	ctl.deselect(); s.board.set_cursor(Sim.tilesOf(placed)[0]); s._hover_building(); await frames(1)
	ok(list.me == Match.of_def(ctl, placed.def, placed), "the building under a controller's cursor is compared")
	s.board.set_cursor(Vector2i(-1, -1))
	list._foes()[0].grab_focus(); await frames()
	ok(list.pointed == list._foes()[0].get_meta("foe") and hud._foe == list.pointed, "a row with the focus counts as pointed at")
	list._foes()[0].release_focus(); await frames()
	ok(list.pointed.is_empty(), "and no longer after it")
	hud.pad_mode = false; hud.refresh(); await frames()
	# an enemy unit picked in a fight does the same
	ctl.start_round()
	var u = Sim.summon(ctl.st, 1, "skeleton", 40.0)
	u.dt = "Slashing"; u.at = "Heavy"; u.se = null
	ctl.select_unit(u.id); await frames()
	ok(hud._foe.get("at", "") == "Heavy" and hud._foe.has("fly") and list.beside() == 0.0, "an enemy unit picked is the one compared with, and a fight shows no words")
	ctl.select_unit(-1); await frames()
	ok(hud._foe.is_empty(), "and none after it")
	print("matchup test: %s" % ("OK" if fails == 0 else "%d failures" % fails))
	quit(1 if fails else 0)
