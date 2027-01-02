# The unique buildings on screen (GD.UNIQUE_BUILDINGS): the dark card with its crown and word at every width, the line on the sheet about what
# each depends on and the numbers that follow it, in a reward, a market, the deck and a battle; and the moment one is found: it shows
# once, after the relics, goes by itself or with any press, and is kept in the save. In co-op a partner hears of it.
# Run: godot --headless --path . -s godot/ui/tests/uniques_ui_test.gd -- --instant
extends SceneTree

const Run := preload("res://godot/run/run.gd")
const Coop := preload("res://godot/run/coop.gd")
const GD := preload("res://godot/sim/game_data.gd")
const Codec := preload("res://godot/net/net_codec.gd")
const Shots := preload("res://godot/ui/tools/team_shots.gd")
const FILL := ["d_fire", "d_storm", "e_storm", "e_fire", "h_fire", "h_storm", "o_storm", "o_fire"]   # none of the uniques' tags

var Uniques = null   # loaded later: they need the autoloads
var Kit = null
var Mark = null
var main: Node
var run: Dictionary
var fails := 0
var checks := 0
var catch := Catch.new()

class Catch extends Logger:
	var errors := []
	func _log_error(_f: String, file: String, line: int, code: String, why: String, _n: bool, type: int, _bt: Array[ScriptBacktrace]) -> void:
		if type == ERROR_TYPE_SCRIPT: errors.append("%s:%d %s %s" % [file, line, code, why])

func ok(cond: bool, what: String) -> void:
	checks += 1
	if cond: return
	fails += 1; print("FAIL ", what)

func frames(n := 3) -> void:
	for i in n: await process_frame

func up(name: String) -> void:
	for i in 2000:
		await process_frame
		if not main.busy and main.screen_name == name and main.screen != null: break
	await frames(4)

func _init() -> void:
	OS.add_logger(catch)
	_go.call_deferred()

func fill(n: int, more := []) -> void:
	run.pool.clear()
	for id in FILL.slice(0, n) + more: Run.addToPool(run, id)

func inspector() -> Control: return main.screen.find_child("Inspector", true, false)
func line(at: Node) -> String:
	var l = at.find_child("Depends", true, false)
	return l.get_parsed_text() if l != null else ""
func hp(at: Node) -> String:
	return at.find_child("Stats", true, false).get_child(0).get_child(1).text
func reveal() -> Control:
	for c in main.overlays.get_children(): if c.name == "UniqueReveal" and not c.is_queued_for_deletion(): return c
	return null

func offer(id: String, at := 3) -> void:
	run.at = run.map.floors.slice(2, 5).map(func(row): return row[0]).filter(Run.isFight)[0].id
	run.shop = null; run.event = null; run.phase = "reward"; run.unique = id
	run.offer = {"kind": "elite", "buildings": ["o_earth", "e_frost", "h_fire", "d_storm", "b_earth"], "rolls": [[10, 15], [-20, 5], [30, 30], [0, 0], [40, 40]], "canSkip": true, "skipValue": 15, "gained": {"crowns": 40, "relic": null}, "unique": at}
	run.offer.buildings[at] = id; run.offer.rolls[at] = null

func _go() -> void:
	GD.ensure()
	var steam: Node = root.get_node("SteamService")
	steam.save_dir = "user://uniques_ui/save"; steam.local_dir = "user://uniques_ui/steam"; steam.delete_file("run")
	root.get_node("GameSettings").guide.done = true
	Uniques = load("res://godot/ui/core/uniques.gd"); Kit = load("res://godot/ui/core/kit.gd"); Mark = load("res://godot/ui/core/roll_mark.gd")
	main = load("res://godot/ui/main.tscn").instantiate()
	main.chronicle.path = "user://uniques_ui/chronicle.json"
	root.add_child(main)
	await frames()
	main.instant = true
	main.run = Run.newRun(424242); run = main.run
	await cards()
	lines()
	await screens()
	await found()
	await battle()
	await coop()
	ok(catch.errors.is_empty(), "no script errors: %s" % [catch.errors.slice(0, 4)])
	print("uniques_ui_test: %d checks, %d failed" % [checks, fails])
	quit(1 if fails else 0)

func cards() -> void:
	var Tile = load("res://godot/ui/core/tile.gd")
	run.phase = "map"; main.go(); await up("map")
	for d in GD.UNIQUE_BUILDINGS:
		for w in [214, 200, 152, 138, 118]:
			var t = Tile.new()
			t.setup({"def": Run.offerDef(d.id, null), "width": w, "foot": "60 crowns", "poor": w == 152, "brings": {d.faction: [0, 1], d.element: [1, 2]}})
			main.screen.add_child(t); await frames(2)
			var at := "%s, %d wide" % [d.name, w]
			ok(t.find_child("Crown", false, false) != null, at + ": a crown")
			var face := t._face.get_theme_stylebox("panel") as StyleBoxFlat
			ok(face.border_color.is_equal_approx(load("res://godot/ui/theme/palette.gd").RCOL.Unique) and load("res://godot/ui/core/card_paint.gd").contrast(t._ink, face.bg_color) >= 4.5, at + ": a gold frame on its faction's colour")
			ok(t.find_child("RollMark", true, false).rank == Mark.UNIQUE, at + ": no roll")
			var word = t.find_child("RollWord", true, false)
			ok((word.get_child(0).get_parsed_text() if word != null else "") == ("Unique" if Tile.has_word(w) else ""), at + ": its word")
			for l in t._face.find_children("*", "Label", true, false):
				if l.text != "" and not l.has_theme_stylebox_override("normal"): ok(l.get_theme_color("font_color").get_luminance() > 0.4, "%s: \"%s\" is light on dark" % [at, l.text])
			t.queue_free()
	ok(Mark.title(GD.DEF.q_stag) == "Unique" and Mark.title([40, 40]) == "Perfect roll", "what its picture says")

# the line on the sheet, and the numbers it goes with
func lines() -> void:
	var stag: Dictionary = GD.DEF.q_stag
	for n in 9:
		fill(n)
		var places: int = maxi(0, Run.deckSize(run) - n - 1)
		var sh: Control = Kit.sheet(stag, {"gold": true})
		ok(line(sh) == "Empty places in your deck: %d (+%d%%)" % [places, mini(60, 20 * places)], "the Stag on offer beside %d buildings: %s" % [n, line(sh)])
		ok(hp(sh) == str(roundi(stag.unit.hp * (1 + minf(0.6, 0.2 * places)))), "and its health with them: " + hp(sh))
		sh.free()
	for n in 8:
		fill(n, ["q_stag"])
		for gold in [false, true]:
			var sh: Control = Kit.sheet(stag, {"gold": gold})
			ok(line(sh).contains(": %d (" % (Run.deckSize(run) - n - 1)), "the Stag in a deck of %d: %s" % [n + 1, line(sh)])
			sh.free()
	var tell := func(have: int, brings := {}) -> String:
		run.pool.clear()
		for id in ["u_fire", "u_frost", "u_storm", "u_earth", "u_shadow", "u_light"].slice(0, have): Run.addToPool(run, id)
		var sh: Control = Kit.sheet(GD.DEF.q_lantern, {"gold": true, "brings": brings})
		var s := line(sh); sh.free()
		return s
	var B: Array = GD.BONUS_INFO.Undead
	ok(tell.call(0) == "At 2: %s: %s." % [B[0], B[1]], "the Lantern with no Undead says when units revive: " + tell.call(0))
	ok(tell.call(3) == "%s: %s." % [B[0], B[1]] and tell.call(4) == "%s: %s." % [B[0], B[2]] and tell.call(6) == tell.call(4), "and with some, what they do now")
	ok(tell.call(1, {"Undead": [1, 2]}) == "" and tell.call(3, {"Undead": [3, 4]}) == "" and tell.call(2, {"Undead": [2, 3]}) != "", "once, where the card switches that bonus on")
	run.pool.clear()
	for id in ["h_fire", "h_earth", "o_fire", "o_earth", "u_fire"]: Run.addToPool(run, id)
	var sheet := func(id):
		var sh: Control = Kit.sheet(GD.DEF[id], {"gold": true}); var s := line(sh); sh.free(); return s
	ok(sheet.call("q_parley") == "Faction bonuses in your deck: 2", "The Parley Stone counts factions: " + sheet.call("q_parley"))
	ok(sheet.call("q_beggar") == "Bronze buildings in your deck: %d" % run.pool.filter(func(e): return GD.DEF[e.id].rarity == "Bronze").size(), "the Beggar King counts Bronze: " + sheet.call("q_beggar"))
	ok(Uniques.stretched(GD.BONUS_INFO.Demons[1]).begins_with("Enemies near any of your units") and GD.FACTIONS.all(func(f): return Uniques.stretched(GD.BONUS_INFO[f][1]) != GD.BONUS_INFO[f][1]), "every faction's bonus reads as the whole army's under The Parley Stone")
	var was: Dictionary = main.run   # with no run, as on the commanders' screen
	main.run = {}
	for d in GD.UNIQUE_BUILDINGS:
		var sh: Control = Kit.sheet(d, {}); ok(line(sh) == "" and (d.get("unit") == null or hp(sh) == str(roundi(d.unit.hp))), d.name + " without a run"); sh.free()
	main.run = was

func screens() -> void:
	var size := Run.deckSize(run)
	fill(size - 3)
	offer("q_stag"); main.go(); await up("offer")
	ok(main.screen.shelf.sel == 3 and line(inspector()) == "Empty places in your deck: 2 (+40%)", "a reward opens on it: " + line(inspector()))
	run.offer = null; run.phase = "shop"; run.unique = "q_lantern"
	run.shop = Run.makeShop(run)
	run.shop.items[1].merge({"id": "q_lantern", "price": Run.priceOf("q_lantern"), "roll": null}, true); run.shop.unique = 1
	main.go(); await up("shop")
	ok(line(inspector()).begins_with("At 2: "), "a market opens on it: " + line(inspector()))
	ok("%d crowns" % Run.priceOf("q_lantern") in main.screen._shelf.tile(main.screen._shelf.sel)._foot.text, "with its price")
	run.shop.items[1].sold = true; main.go(); await up("shop")
	fill(size - 5, ["q_stag", "q_lantern"])
	run.shop = null; run.phase = "map"; main.go(); await up("map")
	main.show_pool(); await frames(4)
	main.deck_window().deck.select(size - 5, true); await frames(3)
	ok(line(main.deck_window()) == "Empty places in your deck: 3 (+60%)", "the deck's sheet: " + line(main.deck_window()))
	main.deck_window().close(); await frames(2)
	for e in run.pool: ok(main.upgrade_sheet(e) != null and Run.canUpgrade(e) == not Run.isUnique(e.id), e.id + ": upgraded only with a roll")
	main.chronicle.clear_all(); main.chronicle.start_run(run); main.chronicle.snapshot(main.chronicle.store.active, run)
	main.show_screen("history"); await up("history")

func press(e: InputEvent) -> void:
	e.pressed = true
	root.push_input(e); await frames(2)

# the moment one is found
func found() -> void:
	var gs: Node = root.get_node("GameSettings")
	main.instant = false
	fill(5)
	offer("q_stag"); run.offer.relics = ["r_humans", "r_lattice"]
	main._unique_seen = ""
	main.go(); await up("offer")
	ok(reveal() == null and not run.offer.has("unique_seen"), "not while its relics are to be picked")
	run.offer.relics = []
	main.go(); await up("offer")
	var r := reveal()
	ok(r != null and main.top_overlay() == r and r.find_child("RollWord", true, false) != null, "then it shows over everything")
	ok(run.offer.unique_seen and main.load_saved().offer.get("unique_seen", false), "and the save knows")
	var pool: int = run.pool.size()
	await create_timer(0.25).timeout
	var e := InputEventKey.new(); e.keycode = KEY_ENTER; e.physical_keycode = KEY_ENTER
	await press(e)
	ok(reveal() == null and run.pool.size() == pool and run.offer != null, "any key skips it and does nothing else")
	main.go(); await up("offer")
	ok(reveal() == null, "it doesn't come back")
	main._unique_seen = ""; main.run = main.load_saved(); run = main.run   # another day
	main.go(); await up("offer")
	ok(reveal() == null, "nor after Continue")
	for calm in [false, true]:
		gs.access.calm = calm
		run.offer.erase("unique_seen"); main._unique_seen = ""
		main._show_unique(); await frames(2)
		ok(reveal() != null, "again, for a new one")
		var secs := 0.0
		while reveal() != null and secs < 8.0: await process_frame; secs += root.get_process_delta_time()
		ok(secs < (1.9 if calm else 3.2) and secs > (0.9 if calm else 1.5), "it goes by itself after about 2 seconds, sooner with Calm effects: %.1f" % secs)
	gs.access.calm = false
	main.instant = true
	offer("q_lantern"); main._unique_seen = ""; main.go(); await up("offer")
	ok(reveal() == null and run.offer.unique_seen, "tests and pictures skip it")

func battle() -> void:
	fill(Run.deckSize(run) - 5, ["q_lantern", "q_stag"])
	run.offer = null; run.phase = "loadout"; main.go()
	for i in 600: await process_frame; if main.battle_node != null and main.battle_node.get("ctl") != null and main.battle_node.ctl.get("st") != null: break
	await frames(10)
	var ctl = main.battle_node.ctl
	var stag = ctl.side().loadout.filter(func(d): return d.id == "q_stag")[0]
	var u: Dictionary = ctl.card_unit(stag)
	ok(int(ctl.side().rules.empty) == 3 and is_equal_approx(float(u.hp), 236 * 1.6) and is_equal_approx(float(u.dmg), 16 * 1.6), "its card in battle has the numbers it will fight with: %s" % [u.hp])
	ok(ctl.def_of_unit("White Stag").get("id") == "q_stag", "the console knows whose unit it is")
	for id in ["q_stag", "q_lantern"]:
		ctl.select_card(id); await frames(4)
		var head: String = main.battle_node.hud.details_head.get_parsed_text()
		ok("Unique" in head and GD.DEF[id].name in head, id + ": the console says Unique")
	main.battle_node.queue_free(); main.battle_node = null
	main.to_title(); await frames(4)

func coop() -> void:
	var c: Dictionary = Coop.newCoop(77, ["Ann", "Bo"])
	main.coop_open()
	main.run = {}
	var see := func(): main._coop_view(Codec.decode(Codec.encode(Coop.view(c, 0))))
	see.call(); await frames(4)
	ok(main.run.coop.uniques == [null, null], "nobody has found one yet")
	var said := []
	var hear := func() -> Array: return main.find_children("*", "Label", true, false).filter(func(l): return l.text.contains(" found ") and l.is_visible_in_tree()).map(func(l): return l.text)
	c.runs[1].unique = "q_stag"
	see.call(); await frames(2)
	said = hear.call()
	ok(said == ["Bo found The White Stag"], "Ann hears what Bo found: %s" % [said])
	see.call(); await frames(2)
	ok(hear.call().size() == 1, "once")
	c.runs[0].unique = "q_lantern"
	see.call(); await frames(2)
	ok(not hear.call().any(func(t): return "Lantern" in t), "not of her own")
