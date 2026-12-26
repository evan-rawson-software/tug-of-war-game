# What a player sees while an Endless run goes on: the boons in a reward, a market and on the top bar, the floor and the loops' rules, a new
# loop's banner, what the last boss gives, upgrades past Perfect, large numbers; a whole run played through the screens' own buttons past
# two last bosses; and none of it in a normal run.
# Run: godot --headless --path . -s godot/ui/tests/endless_run_ui_test.gd -- --instant
extends SceneTree

const Run := preload("res://godot/run/run.gd")
const Coop := preload("res://godot/run/coop.gd")
const GD := preload("res://godot/sim/game_data.gd")
const CT := preload("res://godot/ui/core/card_text.gd")
const Shots := preload("res://godot/ui/tools/endless_shots.gd")
const TOP := [25, 25]   # a Perfect roll

var main: Node
var BoonUI = null   # loaded later: they need the autoloads
var StopCard = null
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

func _init() -> void:
	OS.add_logger(catch)
	_go.call_deferred()

func go(run: Dictionary, new_loop := false) -> void:
	main.run = run
	main._loop_seen = Run.loopOf(run) - int(new_loop)
	main.sel_node = null
	main.go()
	await frames(4)

func words(at: Node) -> String:
	var out := []
	for l in at.find_children("*", "Label", true, false) + at.find_children("*", "RichTextLabel", true, false):
		if l.is_visible_in_tree(): out.append(l.get_parsed_text() if l is RichTextLabel else l.text)
	return "|".join(out)

func button(at: Node, text: String) -> Button:
	for b in at.find_children("*", "Button", true, false): if b.text.begins_with(text) and b.is_visible_in_tree() and not b.disabled: return b
	return null

func over(name: String) -> Control:
	for c in main.overlays.get_children(): if c.name.begins_with(name) and not c.is_queued_for_deletion(): return c
	return null

func _go() -> void:
	GD.ensure()
	var steam: Node = root.get_node("SteamService")
	steam.save_dir = "user://endless_ui/save"; steam.local_dir = "user://endless_ui/steam"; steam.delete_file("run")
	root.get_node("GameSettings").guide.done = true
	BoonUI = load("res://godot/ui/core/boon_ui.gd"); StopCard = load("res://godot/ui/core/stop_card.gd")
	main = load("res://godot/ui/main.tscn").instantiate()
	main.force_standin = true
	main.chronicle.path = "user://endless_ui/chronicle.json"
	root.add_child(main)
	await frames()
	main.instant = true
	texts()
	await reward()
	await market()
	await bar()
	await banner()
	await stops()
	await upgrades()
	await normal()
	await coop()
	await whole_run()
	ok(catch.errors.is_empty(), "no script errors: %s" % [catch.errors.slice(0, 4)])
	print("endless_run_ui_test: %d checks, %d failed" % [checks, fails])
	quit(1 if fails else 0)

func texts() -> void:
	for x in [[9999, ""], [10000, "10k"], [12345, "12.3k"], [45000, "45k"], [99960, "100k"], [123456, "123k"], [999600, "1m"], [1234567, "1.23m"], [12345678, "12.3m"]]:
		ok(CT.big(x[0]) == x[1], "%d reads %s (%s)" % [x[0], x[1], CT.big(x[0])])
	ok(CT.hp(975.4) == "975" and CT.num(1287.5) == "1287.5", "smaller numbers are as they were")
	for b in Run.BOONS():   # the total for several is the rule's own number, counted
		var gives: float = b.gives.values()[0]
		for n in [1, 3, 12]:
			var is_: int = roundi(gives * n * (100 if gives < 1 else 1))
			ok(BoonUI.sum(b.id, n).trim_suffix("%") == "+" + CT.whole(is_), "%d of %s: %s" % [n, b.name, BoonUI.sum(b.id, n)])
			ok(Run.boonSum({"boons": {b.id: n}}).values()[0] == gives * n, "as the battle counts it")
		ok(BoonUI.text(b.id) == b.text and BoonUI.COL.has(b.id), "%s: its own line and colour" % b.name)

func reward() -> void:
	var r := Shots.a_run(1, 4, {"vigor": 2})
	Shots.boss_offer(r)
	r.offer.boons = ["vigor", "might", "tribute"]
	await go(r)
	ok("Boss defeated" in words(main.screen) and "Take 1 boon" in words(main.screen), "the last boss's reward starts with a boon")
	var sh = main.screen.shelf
	ok(sh.items.size() == 3 and button(main.screen, "Skip") == null, "three of them, and no skipping")
	ok(sh.tile(0).find_child("Count", true, false).text == "×2" and sh.tile(1).find_child("Count", true, false) == null, "the card says how many you have")
	ok("All your units: +10% health." in words(sh.inspector) and not "+10% health" in words(sh.tile(0)), "the sheet what one does")
	ok("Total: +20% → +30%" in words(sh.inspector), "and what they come to: %s" % words(sh.inspector))
	sh.select(1, false); await frames()
	ok(not "Total" in words(main.screen), "nothing to add up for the first")
	main.screen._take_index(1); await frames(4)
	ok(r.boons == {"vigor": 2, "might": 1} and "Take 1 relic" in words(main.screen), "then the relic")
	main.screen._take_index(0); await frames(4)
	ok("Take 1 building" in words(main.screen) and over("LoopBanner") == null, "then a building")
	button(main.screen, "Skip").pressed.emit(); await frames(5)
	ok(main.screen_name == "map" and over("LoopBanner") != null, "and then the next loop's map, with its banner")
	over("LoopBanner").close(); await frames()
	# an elite once every relic is yours
	r = Shots.a_run(2, 99)
	Shots.stand(r, "elite")
	r.phase = "loadout"
	Run.battleSetup(r, r.pool.map(func(e): return e.key))
	Run.finishBattle(r, true)
	await go(r)
	ok("Elite defeated" in words(main.screen) and "Take 1 boon" in words(main.screen), "an elite gives a boon when no relic is left")
	r.offer.unique = 0; r.unique = "q_stag"; r.offer.unique_seen = false
	ok(main._unique_shelf() == null, "a unique building waits until the boon is picked")

func market() -> void:
	var r := Shots.a_run(2, 99, {"haste": 1})
	Shots.stand(r, "shop")
	r.shop = Run.makeShop(r); r.phase = "shop"; r.crowns = 500.0
	await go(r)
	var wares: Array = range(r.shop.items.size()).filter(func(i): return r.shop.items[i].kind == "boon")
	ok(wares.size() == 3, "boons in place of the relics (%d)" % wares.size())
	var s: Control = main.screen
	ok(s._shelf.items.size() == r.shop.items.size(), "every ware has a card")
	var wide := 0.0
	for t in s._shelf.tiles: wide += t.custom_minimum_size.x
	ok(wide + s._shelf.get_theme_constant("h_separation") * (s._shelf.tiles.size() - 1) <= 1196, "on one row")
	var at: int = s._order.find(wares[0])
	var it: Dictionary = r.shop.items[wares[0]].duplicate()
	ok(Run.BOON(it.id).name in words(s._shelf.tile(at)) and "%d crowns" % it.price in words(s._shelf.tile(at)), "its name and price: %s" % words(s._shelf.tile(at)))
	var had: int = BoonUI.have(r, it.id)
	var cost := int(it.price)
	s._shelf.select(at, true); await frames()
	ok(BoonUI.text(it.id) in words(s._shelf.inspector), "and beside it what it does")
	button(s, "Buy: %d crowns" % cost).pressed.emit(); await frames(4)
	ok(BoonUI.have(r, it.id) == had + 1 and not r.shop.items[wares[0]].sold and r.shop.items[wares[0]].id != it.id and int(r.crowns) == 500 - cost, "bought, and another takes its place")
	ok("%d crowns" % (cost + 20) in words(main.screen._shelf.tile(main.screen._order.find(wares[1]))), "the next one costs more")
	ok(main.hud._boons.get_node(str(it.id)).find_child("Count", true, false).text == "×%d" % (had + 1), "and the top bar counts it")

func bar() -> void:
	var r := Shots.a_run(3, 4, {"tribute": 3, "vigor": 1})
	Shots.stand(r, "midboss")
	await go(r)
	var hud: Control = main.hud
	ok(hud._boons.get_children().map(func(b): return str(b.name)) == ["vigor", "tribute"], "one icon a kind, in the game's order")
	ok(hud._floor.visible and hud._floor.get_child(1).text == "Floor %d" % Run.floorsReached(r) and Run.floorsReached(r) > 26, "the floor counts on over the loops (%s)" % hud._floor.get_child(1).text)
	ok(hud._tier.get_children().filter(func(c): return not c.is_queued_for_deletion()).size() == 2, "two loops' rules")
	var b: Button = hud._boons.get_node("tribute")
	for by in [b.mouse_entered, b.focus_entered, b.pressed]:
		hud._hide_tip()
		by.emit()
		ok(hud._tip != null and "Tribute" in words(hud._tip) and "+240 gold each round" in words(hud._tip), "its tip says what all of them give")
	hud._hide_tip()

func press(e: InputEvent) -> void:
	root.push_input(e)
	await frames(2)

func banner() -> void:
	var ways := {"mouse": func():
		var e := InputEventMouseButton.new(); e.button_index = MOUSE_BUTTON_LEFT; e.pressed = true; e.position = Vector2(900, 900); return e,
		"keyboard": func():
		var e := InputEventKey.new(); e.keycode = KEY_ENTER; e.pressed = true; return e,
		"controller": func():
		var e := InputEventJoypadButton.new(); e.button_index = JOY_BUTTON_B; e.pressed = true; return e}
	var rules: Array = GD.RUN.ENDLESS.rules
	var loop := 1
	for way in ways:
		loop += 1
		var r := Shots.a_run(loop, 2)
		await go(r, true)
		var w := over("LoopBanner")
		var rule: Dictionary = Run.tierById(rules[loop - 2])
		ok(w != null and "Loop %d" % loop in words(w) and rule.name in words(w) and rule.text in words(w), "loop %d's banner says its rule: %s" % [loop, words(w) if w else ""])
		if w == null: continue
		ok(r.at == null and main.screen._buttons.has(int(Run.reachable(r)[0])) and main.screen._map._state[int(Run.reachable(r)[0])] == "next", "the first stops are next")
		var card: Control = w.get_child(0)
		for id in Run.reachable(r): ok(not Rect2(card.global_position, card.size).intersects(Rect2(main.screen._map.stop_pos(int(id)) - Vector2(105, 60), Vector2(210, 160))), "clear of the first stops and their votes")
		main.go(); await frames(4)   # the map drawn again, as by a vote
		ok(over("LoopBanner") == w, "it stays, and doesn't come twice")
		var wheel := InputEventMouseButton.new(); wheel.button_index = MOUSE_BUTTON_WHEEL_DOWN; wheel.pressed = true; wheel.position = Vector2(900, 900)
		w._t = 1.0
		await press(wheel)
		ok(over("LoopBanner") != null, "the wheel only scrolls")
		await press(ways[way].call())
		ok(over("LoopBanner") == null and main.overlays.get_children().filter(func(c): return not c.is_queued_for_deletion()).is_empty(), "closed with the " + way)
		main.go(); await frames(4)
		ok(over("LoopBanner") == null, "and never again")
	# not after loading
	main.to_title(); await frames(4)
	main.continue_run(); await frames(5)
	ok(main.screen_name == "map" and Run.loopOf(main.run) == loop and over("LoopBanner") == null, "nor after a Continue")
	# past the last rule
	var r2 := Shots.a_run(7, 2)
	await go(r2, true)
	ok(over("LoopBanner") != null and "Enemies keep getting stronger." in words(over("LoopBanner")) and not Run.tierRules(r2).back().name in words(over("LoopBanner")), "after the last rule there is none to name")
	# the team goes on without this player's press
	Run.travel(r2, Run.reachable(r2)[0])
	main.go(); await frames(5)
	ok(over("LoopBanner") == null, "it goes with the map")

func stops() -> void:
	var r := Shots.a_run(3, 4)
	var boss: Dictionary = r.map.floors.back()[0]
	var own: Array = GD.RUN.RELICS.filter(func(q): return not q.has("team"))   # alone there are no co-op relics
	for x in [[4, "pick 1 of 3 boons and 1 of 3 relics"], [own.size() - 1, "pick 1 of 3 boons and a relic"], [99, "pick 1 of 3 boons"]]:
		r.relics = own.slice(0, x[0]).map(func(q): return q.id)
		ok(StopCard.win_line(r, boss) == x[1], "%d relics: %s" % [x[0], StopCard.win_line(r, boss)])
	await go(r)
	main.screen._scout(boss.id); await frames()
	var said := words(main.screen._sheet)
	ok("Win: pick 1 of 3 boons." in said and Run.twist(boss) != null and Run.twist(boss).name in said, "the last boss: his prize and his twist: %s" % said)
	main.screen._close_sheet()
	for row in r.map.floors:
		for n in row:
			if n.type == "elite": ok(StopCard.win_line(r, n) == "pick 1 of 3 boons", "an elite once you have every relic")

func upgrades() -> void:
	var r := Shots.a_run(2, 2)
	var p: Dictionary = r.pool[1]
	p.roll = TOP.duplicate()
	Shots.stand(r, "upgrade"); r.phase = "upgrade"
	await go(r)
	var at: int = main.screen._keys.find(p.key)
	ok(at >= 0 and main.screen._shelf.tile(at)._foot.text == "→ Lv 2" and main.screen._shelf.tile(at).find_child("To", true, false) == null, "a Perfect one's card says its new level")
	ok(main.screen._shelf.tile(0).find_child("To", true, false) != null, "another's the roll")
	main.screen._shelf.select(at, false); await frames()
	ok("Starts battles at Lv 2" in words(main.screen) and not "Rerolls" in words(main.screen), "and so does its sheet")
	button(main.screen, "Upgrade").pressed.emit(); await frames(5)
	var w := over("RerollWindow")
	ok(w != null and "Starts battles at" in words(w) and "Lv 1" in words(w) and "Lv 2" in words(w), "the window after it: %s" % [words(w) if w else ""])
	ok(p.roll == TOP and Run.headOf(p) == 1 and main.starts_at(p) == 2, "its roll stays")
	if w: w.close(); await frames()
	r.phase = "camp"
	await go(r)
	ok("1 building: better stats, or +1 starting level if Perfect" in words(main.screen), "the camp, when some are Perfect")
	for e in r.pool: e.roll = TOP.duplicate()
	r.phase = "camp"
	await go(r)
	ok("1 building starts battles 1 level higher" in words(main.screen), "the camp, when all are Perfect")
	r.phase = "map"
	await go(r)
	for row in r.map.floors:
		for n in row:
			if n.type == "upgrade" and main.sel_node == null: main.screen._scout(n.id)
	await frames()
	ok("1 building starts battles 1 level higher." in words(main.screen._sheet), "and the Forge on the map")
	main.screen._close_sheet()

# nothing of it in a normal run
func normal() -> void:
	var r := Run.newRun(424242, 2, "magra")
	Run.leave(r); r.phase = "map"; r.shop = null
	await go(r)
	ok(not main.hud._floor.visible and not main.hud._boons.visible and main.hud._tier.get_children().filter(func(c): return not c.is_queued_for_deletion()).size() == 2, "the top bar: no floor and no boons, and its tier's marks")
	ok(over("LoopBanner") == null, "no banner")
	var boss: Dictionary = r.map.floors.back()[0]
	main.screen._scout(boss.id); await frames()
	ok(not "Win:" in words(main.screen._sheet), "no prize on the last boss")
	main.screen._close_sheet()
	r.pool[0].roll = TOP.duplicate()
	r.phase = "camp"
	await go(r)
	ok("All buildings have perfect stats" in words(main.screen), "a Perfect building can't be upgraded")

func coop() -> void:
	var c := Coop.newCoop(77, ["Evan", "Sam"], ["magra", "ilvane"], true)
	for p in 2:
		c.runs[p].phase = "map"; c.runs[p].shop = null
	Coop.nextLoop(c)
	c.phase = "vote"
	var v := Coop.view(c, 1)
	ok(int(v.loop) == 2 and Run.floorsReached(v) == 13 and int(v.map.floors[0][0].id) in Run.reachable(v).map(func(i): return int(i)), "a player's view of the team's second map")
	var said := Run.tierRules(v).map(func(t): return t.id)
	ok(said == [GD.RUN.ENDLESS.teamRules[0]], "with the team's own first rule (%s)" % [said])

# a whole run through the buttons: every stand-in battle is won until the third loop, and then lost
func whole_run() -> void:
	main.run = Run.newRun(99, 0, "odrane", true)
	main._rerolls_known()
	main.go(); await frames(4)
	var banners := []
	var kinds := {}
	for step in 600:
		await frames(2)
		var run: Dictionary = main.run
		var w := over("LoopBanner")
		if w != null:
			banners.append(Run.loopOf(run))
			w.close(); await frames(1)
		w = over("RerollWindow")
		if w != null: w.close(); await frames(1)
		if main.screen_name == "end": break
		var s: Control = main.screen
		kinds[main.screen_name] = true
		match main.screen_name:
			"start_shop":
				var can: Array = range(run.shop.items.size()).filter(func(i): return Run.buyBlock(run, i) == "")
				if can.is_empty() or run.pool.size() > 3: main.run_act("leave")
				else: s._buy(can[0])
			"map":
				var reach: Array = Run.reachable(run)
				ok(not reach.is_empty(), "somewhere to go on floor %d" % Run.floorsReached(run))
				if reach.is_empty(): return
				main.travel(reach[step % reach.size()])
			"standin": button(s, "Victory" if Run.loopOf(run) < 3 else "Defeat").pressed.emit()
			"offer":
				if run.offer.get("boons") == null and run.offer.get("prize") == null and (run.offer.get("relics") == null or run.offer.relics.is_empty()) and Run.deckFull(run): button(s, "Skip").pressed.emit()
				elif run.offer.get("prize") != null: button(s, "Leave it").pressed.emit()
				else: s._take_index(0)
			"shop":
				var can: Array = range(run.shop.items.size()).filter(func(i): return run.shop.items[i].kind != "retune" and Run.buyBlock(run, i) == "")
				if can.is_empty(): button(s, "Leave market").pressed.emit()
				else: s._buy(can.back())
			"anvil": s._shelf.activated.emit(0)
			"camp":
				if s._shelf != null: s._shelf.activated.emit(0)
				else: main.show_screen("camp", {"upgrade": true}, true) if Run.campOptions(run).upgrade else main.run_act("leave")
			_: button(s, "Leave").pressed.emit()
	ok(main.screen_name == "end" and main.run.result == "lost" and Run.loopOf(main.run) == 3, "the run ends in its third loop (%s, loop %d)" % [main.screen_name, Run.loopOf(main.run)])
	ok(banners == [2, 3], "with a banner for each new loop: %s" % [banners])
	ok(main.run.boons.values().reduce(func(a, b): return a + b, 0) >= 2, "and boons from both bosses: %s" % [main.run.boons])
	print("a whole run: floor %d, %s, %s" % [Run.floorsReached(main.run), main.run.boons, kinds.keys()])
