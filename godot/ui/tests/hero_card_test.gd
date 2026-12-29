# The hero buildings on screen (GD.HERO_BUILDINGS): the star on the card at every width, the sheet with its five abilities and how many of
# them are learnt at each level, whole in a reward at a desktop's and the Steam Deck's size, and in battle the details, the Upgrade button and the hero's panel.
# Run: godot --headless --path . -s godot/ui/tests/hero_card_test.gd -- --instant
extends SceneTree

const Run := preload("res://godot/run/run.gd")
const GD := preload("res://godot/sim/game_data.gd")
const Sim := preload("res://godot/sim/sim.gd")

var Heroes = null   # loaded later: they need the autoloads
var Kit = null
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

func _go() -> void:
	GD.ensure()
	var steam: Node = root.get_node("SteamService")
	steam.save_dir = "user://hero_card/save"; steam.local_dir = "user://hero_card/steam"; steam.delete_file("run")
	root.get_node("GameSettings").guide.done = true
	Heroes = load("res://godot/ui/core/heroes.gd"); Kit = load("res://godot/ui/core/kit.gd")
	main = load("res://godot/ui/main.tscn").instantiate()
	main.chronicle.path = "user://hero_card/chronicle.json"
	root.add_child(main)
	await frames()
	main.instant = true
	main.run = Run.newRun(424242); run = main.run
	run.phase = "map"; main.go(); await up("map")
	await cards()
	sheets()
	await fits()
	await battle()
	ok(catch.errors.is_empty(), "no script errors: %s" % [catch.errors.slice(0, 4)])
	print("hero_card_test: %d checks, %d failed" % [checks, fails])
	quit(1 if fails else 0)

func cards() -> void:
	var Tile = load("res://godot/ui/core/tile.gd")
	for d in GD.HERO_BUILDINGS + [GD.DEF.d_storm]:
		for w in [214, 200, 152, 118]:
			var t = Tile.new()
			t.setup({"def": Run.offerDef(d.id, [0, 0]), "width": w, "brings": {d.faction: [0, 1], d.element: [1, 2]}})
			main.screen.add_child(t); await frames(2)
			ok((t.get_node_or_null("HeroStar") != null) == Sim.isHero(d), "%s, %d wide: a star on a hero's card only" % [d.name, w])
			t.queue_free()

func sheets() -> void:
	for d in GD.HERO_BUILDINGS:
		for level in [1, 3, 5, 8]:
			var sh: Control = Kit.sheet(d, {"level": level})
			var at := "%s at level %d" % [d.name, level]
			ok(sh.find_child("HeroWord", true, false) != null, at + ": the word Hero")
			ok(sh.find_child("UnitLead", true, false).text == d.unit.name, at + ": one of him, so no number")
			ok(sh.find_child("Paths", true, false) == null, at + ": no paths")
			var list: Node = sh.find_child("Abilities", true, false)
			ok(list != null and list.get_child_count() == 5, at + ": five abilities")
			for i in list.get_child_count():
				var row: Node = list.get_child(i)
				ok(row.get_child(0).get_child(0).text == "Lv %d" % (i + 1) and row.get_child(1).get_parsed_text() == "%s: %s" % [d.abilities[i].name, d.abilities[i].text], "%s: row %d" % [at, i + 1])
				ok(row.get_child(1).has_theme_color_override("default_color") == (i >= level), "%s: ability %d is %s" % [at, i + 1, "known" if i < level else "still to come"])
			sh.free()
	var plain: Control = Kit.sheet(GD.DEF.d_storm, {})
	ok(plain.find_child("Abilities", true, false) == null and plain.find_child("HeroWord", true, false) == null and plain.find_child("Paths", true, false) != null, "other buildings keep their paths")
	plain.free()

# every hero's sheet in a reward's inspector shows whole: plain, with a trait and with bonuses switched on
func fits() -> void:
	run.at = run.map.floors.slice(2, 5).map(func(row): return row[0]).filter(Run.isFight)[0].id
	run.shop = null; run.event = null; run.phase = "reward"
	run.offer = {"kind": "elite", "buildings": ["n_brunna", "e_frost", "h_fire"], "rolls": [[10, 15], [-20, 5], [30, 30]], "canSkip": true, "skipValue": 15, "gained": {"crowns": 40, "relic": null}}
	for size in [Vector2i(1920, 1080), Vector2i(1280, 800)]:
		root.size = size
		main.go(); await up("offer")
		var sc: ScrollContainer = main.screen.find_child("Inspector", true, false).find_children("*", "ScrollContainer", true, false)[0]
		ok(sc.find_child("Abilities", true, false) != null, "a reward shows the hero's sheet")
		for c in sc.get_children(): if c is VBoxContainer: sc.remove_child(c); c.queue_free()
		for d in GD.HERO_BUILDINGS:
			var f := [1, 2]; var e := [3, 4]
			for x in [["plain", [6, 6], {}], ["one bonus", [6, 6], {d.faction: f}], ["two bonuses", [6, 6], {d.faction: f, d.element: e}], ["a trait", [0, 5, 0, "thorns"], {}], ["a trait and a bonus", [0, 5, 0, "volatile"], {d.faction: f}], ["a trait and two bonuses", [0, 5, 0, "volatile"], {d.faction: f, d.element: e}]]:
				var def: Dictionary = Run.offerDef(d.id, x[1])
				var sh: Control = Kit.sheet(def, {"picture": main.pictures.picture(def), "brings": x[2], "gold": true, "mine": run})
				sh.size_flags_horizontal = Control.SIZE_EXPAND_FILL
				sc.add_child(sh); await frames(2)
				var over: float = sh.get_combined_minimum_size().y - sc.size.y
				if "--say" in OS.get_cmdline_user_args(): print("%s %s, %s: %d" % [size, d.name, x[0], over])
				ok(over <= 0, "%dx%d, %s with %s: %d too high" % [size.x, size.y, d.name, x[0], over])
				ok(sh.get_combined_minimum_size().x <= sc.size.x, "%dx%d, %s with %s: %d too wide" % [size.x, size.y, d.name, x[0], sh.get_combined_minimum_size().x - sc.size.x])
				sc.remove_child(sh); sh.queue_free()
	root.size = Vector2i(1920, 1080)
	run.offer = null

func battle() -> void:
	run.pool.clear()
	for id in ["n_brunna", "n_corvin", "b_fire"]: Run.addToPool(run, id)
	run.phase = "loadout"; main.go()
	for i in 600: await process_frame; if main.battle_node != null and main.battle_node.get("ctl") != null and main.battle_node.ctl.get("st") != null: break
	await frames(10)
	var ctl = main.battle_node.ctl; var hud = main.battle_node.hud
	var def: Dictionary = GD.DEF.n_brunna
	ok(ctl.def_of_unit(def.unit.name).get("id") == "n_brunna", "the console knows whose unit she is")
	ctl.side().gold = 99990.0
	ctl.pick_card("n_brunna"); await frames(4)
	var says := func(tag: String) -> Array: return ctl.info().chips.map(func(c): return [c.t.replace("[b]", "").replace("[/b]", "").replace("[color=#f0cf85]", "").replace("[/color]", ""), c.tip]).filter(func(c): return tag == "" or tag in c[0])
	ok(def.abilities[0].text in ctl.info().ability and says.call("").map(func(c): return c[0]) == ["Lv 2–5 abilities"], "in hand: what she can do, and what comes: %s" % [says.call("")])
	var spot: Array = ctl.ok_cells().keys()
	ctl.cell_tap(spot[spot.size() / 2].x, spot[spot.size() / 2].y)
	var b = ctl.side().placed[0]
	ctl.select_building(b.uid); await frames(3)
	while b.level < 7:
		var next: Dictionary = def.abilities[b.level] if b.level < 5 else {}
		ok(not ctl.info().picking and hud.command("PathA") == null and hud.command("Upgrade") != null, "level %d: no path to pick" % b.level)
		var knows: Array = def.abilities.slice(0, b.level).map(func(a): return [a.name, a.text]) if b.level > 1 else []
		ok(says.call("").filter(func(c): return c in knows).size() == knows.size() and not says.call("").any(func(c): return next.size() and c[0] == next.name), "level %d: a chip for each ability she knows: %s" % [b.level, says.call("")])
		ok(hud.details_ability.visible == (b.level == 1), "level %d: a line for one ability, chips for more" % b.level)
		var tip: String = hud._cmds.filter(func(c): return c != null and c.btn == hud.command("Upgrade"))[0].tip
		ok(next.is_empty() or "[b]%s:[/b] %s" % [next.name, next.text] in tip and next.name in hud.box.gain_txt.text, "level %d: the Upgrade button says what the next one teaches" % b.level)
		ctl.side().gold = 99990.0; ctl.upgrade(); await frames(3)
	b.level = 3
	ctl.deselect(); ctl.start_round(); await frames(20)
	var her = ctl.st.units.filter(func(u): return u.hero)
	ok(her.size() == 1, "one of her")
	ctl.sel_unit = her[0].id
	var u: Dictionary = ctl.unit_info()
	ok(u.name == def.unit.name and u.ability == "" and u.chips.filter(func(c): return c.tip in def.abilities.slice(0, 3).map(func(a): return a.text)).size() == 3, "her panel: a chip for each of her three abilities: %s" % [u.chips.map(func(c): return c.t)])
	main.battle_node.queue_free(); main.battle_node = null
	main.to_title(); await frames(4)
