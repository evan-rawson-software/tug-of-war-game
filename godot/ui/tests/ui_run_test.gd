# Drives whole runs through the run screens' own buttons and logic, headless:
#   godot --headless --path . -s godot/ui/tests/ui_run_test.gd -- --instant [--runs 3]           (battle stand-in)
#   godot --headless --path . -s godot/ui/tests/ui_run_test.gd -- --instant --real [--runs 1]    (the real battle screen)
#   godot --headless --path . -s godot/ui/tests/ui_run_test.gd -- --instant --runs 1 --echoes     (with Echoes switched on; with --real too, each is proved)
#     with Echoes on, the run is always the same one, picked so that Echoes can be made and met; --from 500 picks another
# Checks: every screen opens, every step the screen offers goes through Run's rules, the run saves after each step,
# Continue brings back the same run, a battle left half way counts as a loss on Continue, Run history adds up.
# With --real, battles go through the real battle screen (godot/battle_ui), driven by its controller: place, upgrade,
# pick paths, start rounds until the battle ends, leave the report. It also checks the battle's numbers reach Run
# history, the shell's pause menu holds the battle and its Quit battle counts as a loss, the Guide's battle chapter
# runs on the battle screen's anchors, and that no script error happens anywhere.
# Saves go to user://ui_test/ so the player's own saves are untouched.
# One check alone, by its function's name:  ... ui_run_test.gd -- --instant --only pad_overlays
extends SceneTree

const Test := preload("res://godot/tests/test.gd")
const Run := preload("res://godot/run/run.gd")
const RunSave := preload("res://godot/run/run_save.gd")
const GD := preload("res://godot/sim/game_data.gd")
const CUI := preload("res://godot/ui/core/commander_ui.gd")
const UpgradeView := preload("res://godot/ui/core/upgrade_view.gd")
const CT := preload("res://godot/ui/core/card_text.gd")
const RollMark := preload("res://godot/ui/core/roll_mark.gd")
const EchoStore := preload("res://godot/steam/echo_store.gd")

var main: Node
var fails := 0
var fair_from := 1          # --from 500: the Echoes run looks for its map from here on, for another one
var real := false
var catch := Catch.new()
var battles := 0
var did_quit := false
var fought_kills := 0   # what the buildings of every battle killed: a run played at random can end without one
var did_guide := false
var did_hold := false
var did_mid := 0            # mid-run boss rewards taken

class Catch extends Logger:
	var errors := []
	func _log_error(function: String, file: String, line: int, code: String, rationale: String, editor_notify: bool, error_type: int, script_backtraces: Array) -> void:
		if error_type == ERROR_TYPE_WARNING: return
		if file.contains("steam") or code.contains("steam") or rationale.contains("steam"): return
		errors.append("%s:%d %s %s" % [file, line, code, rationale])
	func _log_message(message: String, error: bool) -> void:
		if error and (message.contains("SCRIPT ERROR") or message.contains("Parse Error")): errors.append(message)
var steps := 0
var rng := RandomNumberGenerator.new()

func ok(cond: bool, what: String) -> void:
	if not cond:
		fails += 1
		printerr("FAIL: ", what)

func frames(n := 2) -> void:
	for i in n:
		await process_frame

func _init() -> void:
	OS.add_logger(catch)
	_go.call_deferred()

func _go() -> void:
	var steam: Node = root.get_node("SteamService")
	steam.save_dir = "user://ui_test/save"
	steam.local_dir = "user://ui_test/steam"
	steam.delete_file("run")
	steam.delete_file("progress")
	var gs: Node = root.get_node("GameSettings")
	gs.guide.done = true
	real = "--real" in OS.get_cmdline_user_args()
	EchoStore.on = "--echoes" in OS.get_cmdline_user_args()
	main = load("res://godot/ui/main.tscn").instantiate()
	main.force_standin = not real
	main.chronicle.path = "user://ui_test/chronicle.json"
	root.add_child(main)
	main.chronicle.clear_all()
	main.progress.load_from(steam, main.chronicle.store)
	main.echo_store.own_dir = "user://ui_test/echoes"
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://ui_test/echoes/own.json"))
	await frames(4)
	ok(main.screen_name == "title", "starts on the title screen (got %s)" % main.screen_name)
	var runs: int = 1 if real else Run.COMMANDERS().size()   # one for each commander
	var args := OS.get_cmdline_user_args()
	if "--runs" in args: runs = int(args[args.find("--runs") + 1])
	if "--only" in args:
		await call(args[args.find("--only") + 1])
		if catch.errors.size(): fails += catch.errors.size(); printerr("ERROR ", "\nERROR ".join(catch.errors.slice(0, 12)))
		print("UI RUN TEST: only ", args[args.find("--only") + 1], ", %d failures" % fails)
		quit(1 if fails else 0)
		return
	var echoes := EchoStore.on
	if "--from" in args: fair_from = int(args[args.find("--from") + 1])
	if not real and not echoes: await start_shop_checks()
	if not real and not echoes: await deck_checks()
	if not real and not echoes: await sheet_checks()
	if not real and not echoes: await tier_checks()
	if not real and not echoes: await commander_checks()
	if "--tier" in args:   # every run on that difficulty tier
		for id in main.progress.by: main.progress.by[id] = {"open": int(args[args.find("--tier") + 1]), "last": int(args[args.find("--tier") + 1])}
	for r in runs:
		rng.seed = 1000 + r
		await play_run(1 if echoes else r)   # run 1 wins most of its battles, so it goes far enough to meet some
	ok(echoes or not FileAccess.file_exists("user://ui_test/echoes/own.json"), "a battle was kept as an Echo while they are off")
	if real and echoes: prove_echoes()
	if not real and not echoes:
		await pad_smoke()
		await pad_overlays()
		await pad_picks()
		await pad_land()
		await reroll_checks()
		await pad_back()
		await pad_held()
		await pad_shop_y()
		await pad_battle()
		# the second run wins most of its stand-in battles, so it reaches the mid-run boss
		ok(did_mid > 0, "a run played through the mid-run boss (%d)" % did_mid)
	# the screens that only open from menus
	main.show_screen("history"); await frames(3)
	ok(main.screen_name == "history", "Run history opens")
	main.screen.on_tab(1); await frames(2)
	main.open_settings(); await frames(2)
	var st = main.overlays.get_child(main.overlays.get_child_count() - 1)
	for t in ["sound", "access", "controls", "display", "credits"]:
		st._switch(t); await frames(1)
	st.close(); await frames(2)
	var store: Dictionary = main.chronicle.store
	ok(int(store.totals.runs_started) >= runs, "Run history counted the runs (%d)" % int(store.totals.runs_started))
	ok(store.runs.size() >= runs, "Run history kept the finished runs (%d)" % store.runs.size())
	if real and "--tier" in args and main.progress.last_for("magra") >= 4: await wild_check()
	if real:
		ok(battles > 0, "battles went through the battle screen (%d)" % battles)
		ok(int(store.totals.kills) == fought_kills and int(store.totals.damage) > 0, "Run history has the battles' kills and damage (%d of %d, %d)" % [int(store.totals.kills), fought_kills, int(store.totals.damage)])
		ok(did_quit and did_guide and did_hold, "the pause, quit and Guide checks ran (%s %s %s)" % [did_quit, did_guide, did_hold])
	if catch.errors.size():
		for e in catch.errors.slice(0, 12): printerr("ERROR ", e)
		fails += catch.errors.size()
	print("UI RUN TEST%s: %d runs, %d steps, %d battles on the battle screen, %d failures" % [" (real battles)" if real else "", runs, steps, battles, fails])
	quit(1 if fails else 0)

# the Echoes the real screens made, after a battle left, a save and a Continue on the way, are all proved from what they would share
func prove_echoes() -> void:
	var own: Array = main.echo_store.load_own()
	var files := own.filter(func(e): return e.get("file") != null)
	print("%d Echoes kept, %d of them to share" % [own.size(), files.size()])
	ok(files.size() > 0, "the run made an Echo to share")   # a run that is lost early makes only one
	for e in files:
		var p = load("res://godot/steam/echo_proof.gd").prove(EchoStore.unpack(EchoStore.pack(e.file)), {"strength": int(e.strength), "floor": int(e.floor)})
		ok(p.echo != null and EchoStore.same(p.echo.rounds, e.rounds), "an Echo from floor %d isn't proved: %s" % [int(e.floor), p.why])

# the first map with a road through three fights that may become Echoes (EchoStore.shares), one of them where an Echo can stand: the test
# leaves its second battle half way, and two losses more end the run, so with three there are always two to prove
# {dice: what to give seed(), seed: the run's, stops: the road's node ids}
func fair_road(who: String, tier: int) -> Dictionary:
	for dice in range(fair_from, fair_from + 500):
		seed(dice)
		var seed_v := randi() % 1000000000
		var stops := _fair(Run.newRun(seed_v, tier, who), 0, null, [])
		if stops.size(): return {"dice": dice, "seed": seed_v, "stops": stops}
	return {}

func _fair(run: Dictionary, f: int, from, stops: Array) -> Array:
	if f >= run.map.floors.size() or run.map.floors[f][0].type == "midboss":
		var fights := stops.map(func(id): return Run.node(run, id)).filter(func(n): return n.type in ["battle", "elite"] and EchoStore.shares(run, n))
		return stops if fights.size() >= 2 and fights.any(func(n): return EchoStore.can_meet(run, n)) else []
	for n in run.map.floors[f]:
		if from != null and not from.next.any(func(id): return int(id) == int(n.id)): continue
		if n.type == "event": continue   # a challenge taken there lies on the next fight, which then makes and meets none
		var got := _fair(run, f + 1, n, stops + [int(n.id)])
		if got.size(): return got
	return []

# while Echoes are off no screen speaks of them
func no_echo_words(where: String) -> void:
	for n in root.find_children("*", "Control", true, false):
		for t in [n.get("text"), n.tooltip_text]:
			ok(t == null or not str(t).to_lower().replace("echoing note", "").contains("echo"), "%s speaks of Echoes: %s" % [where, t])

# the save as it was while Echoes were on: one on every normal stop. Continue must bring back the map without them
func old_save_with_echoes() -> void:
	var steam: Node = root.get_node("SteamService")
	var old: Dictionary = JSON.parse_string(steam.load_file("run"))
	for row in old.map.floors:
		for n in row:
			if n.type == "battle":
				n.echo = EchoStore.for_node(EchoStore.training()[int(n.id) % 5])
				n.echoTried = true
	steam.save_file("run", JSON.stringify(old))

# the title's New run: it asks first while a run is saved
func new_run(nb: Button) -> void:
	nb.pressed.emit()
	ok((main.top_overlay() == null) == main.saved_summary().is_empty(), "New run asks only when it would delete a saved run")
	if main.top_overlay() != null: main.top_overlay().find_child("Yes", true, false).pressed.emit()

func play_run(r: int) -> void:
	main.show_screen("title"); await frames(2)
	var nb := find_button(main.screen, "New run")
	ok(nb != null, "title has New run")
	await new_run(nb)
	await frames(3)
	ok(main.screen_name == "commander", "New run asks who leads (%s)" % main.screen_name)
	var a := OS.get_cmdline_user_args()   # --commander odrane: that one leads every run
	var who: String = a[a.find("--commander") + 1] if "--commander" in a else str(Run.COMMANDERS()[r % Run.COMMANDERS().size()].id)
	main.screen.find_child(who.capitalize(), true, false).pressed.emit(); await frames(1)
	var road := {}
	if EchoStore.on:   # a run that can make and meet Echoes, whatever the clock says: random maps often had one such fight
		road = fair_road(who, main.progress.last_for(who))
		ok(not road.is_empty(), "a map with enough fair fights")
		seed(int(road.dice))   # the run's own seed is the next one drawn
	find_button(main.screen, "New run").pressed.emit(); await frames(3)
	ok(road.is_empty() or int(main.run.seed) == int(road.seed), "the run is the one with fair fights")
	ok(main.run.commander == who and Run.tierOf(main.run) == main.progress.last_for(who), "the chosen one leads the run, on their own tier")
	ok(main.run.pool.size() == 1 and main.run.pool[0].id == Run.commander(main.run).building, "and brings a building")
	shown_ups = 0
	var guard := 0
	var did_continue := false
	var did_reload := false
	while guard < 400:
		guard += 1
		steps += 1
		await frames(2)
		var s: Control = main.screen
		var name: String = main.screen_name
		var run: Dictionary = main.run
		var rw = reroll_window()
		var ups: int = run.rerolled.n if run.get("rerolled") != null else 0
		ok((rw != null) == (ups > shown_ups) or name in ["battle", "standin", "end"], "how an upgrade came out shows once (%d of %d, %s)" % [shown_ups, ups, name])
		if rw != null:
			shown_ups = ups
			await frames(1)
			find_button(rw, "Continue").pressed.emit(); await frames(1)
		if name == "end":
			ok(run.phase == "over", "end screen only when the run is over")
			var won: bool = run.result == "won"
			ok(main.saved_summary().is_empty() != won, "a finished run leaves no save, and a won one stays: it can go on in Endless")
			ok((main.screen.find_child("GoOn", true, false) != null) == won, "a won run can go on in Endless")
			ok(run.get("won", false) or end_line().size() == (1 if won or main.beaten == "" else 2), "the end says the difficulty, and after a loss what beat you: %s" % [end_line()])
			var echoes := 0
			for row in run.map.floors:
				for nd in row:
					if nd.get("echo") != null: echoes += 1
			print("run %d: %s after %d steps, %d won / %d lost, %d Echo battles on the map, %d met" % [r, run.result, guard, int(run.battles.won), int(run.battles.lost), echoes, run.get("echoesMet", []).size() if run.get("echoesMet") != null else 0])
			ok(EchoStore.on or echoes == 0 and run.get("echoesMet") == null, "Echoes on the map only while they are on (%d)" % echoes)
			if won and r % 2 == 0:   # every other one that is won goes on, until it ends there
				main.screen.find_child("GoOn", true, false).pressed.emit(); await frames(3)
				ok(main.screen_name == "offer" and Run.endless(main.run), "on to the last boss's prize (%s)" % main.screen_name)
				continue
			return
		if not EchoStore.on: no_echo_words(name)
		# a saved copy always matches the run on screen
		var saved: Dictionary = main.load_saved()
		ok(not saved.is_empty() and saved.phase == run.phase and int(saved.seed) == int(run.seed), "the run is saved at %s" % name)
		if name == "battle":
			ok(real and main.battle_node != null, "the battle screen shows only in --real")
			await play_battle(r)
			continue
		# once per run: leave to the title and Continue
		if not did_continue and name == "map" and run.visited.size() >= 2:
			did_continue = true
			var before := JSON.stringify(run)
			main.to_title(); await frames(3)
			if not EchoStore.on: old_save_with_echoes()
			var cb := find_button(main.screen, "Continue run")
			ok(cb != null, "title offers Continue run")
			cb.pressed.emit(); await frames(3)
			ok(main.screen_name == "map", "Continue goes back to the map")
			var b: Dictionary = JSON.parse_string(before)
			ok(int(main.run.seed) == int(b.seed) and main.run.visited.size() == b.visited.size() and int(main.run.crowns) == int(b.crowns) and main.run.pool.size() == b.pool.size(), "Continue brings back the same run")
			ok(JSON.stringify(main.run.map) == JSON.stringify(RunSave.fromSave(b).map), "Continue brings back the same map")
			continue
		match name:
			"start_shop":
				var can: Array = range(run.shop.items.size()).filter(func(i): return Run.buyBlock(run, i) == "")
				if int(run.shop.rerolls) and r == 1:
					find_button(s, "Free reroll").pressed.emit()
				elif not can.is_empty() and (not Run.canStart(run) or rng.randf() < 0.8):
					s._buy(can[rng.randi_range(0, can.size() - 1)])
				else:
					await begin_run()
					ok(main.screen_name == "map", "the run begins on the map")
			"offer":
				var o = run.offer
				if o.kind == "midboss" and (o.get("relics") == null or o.relics.is_empty()):
					did_mid += 1
					var gold_only := true
					for id in o.get("buildings", []): gold_only = gold_only and GD.DEF[id].rarity in ["Gold", "Unique"]
					ok(gold_only, "the mid-run boss's prize is Gold buildings")
				if o.get("relics") == null or o.relics.is_empty():
					if s.shelf == null or s.shelf.items.is_empty():
						var skb := find_button(s, "Skip")
						ok(skb != null, "an empty prize can be skipped")
						if skb: skb.pressed.emit()
						continue
				if o.get("relics") != null and o.relics.size():
					s._take_index(0)
				elif (o.get("canSkip", false) or o.get("prize") != null) and rng.randf() < 0.15:   # also the way on when the deck is full
					find_button(s, "Leave it" if o.get("prize") != null else "Skip").pressed.emit()
				else:
					var n: int = s.shelf.items.size()
					var i := rng.randi_range(0, n - 1)
					s.shelf.select(i, true)
					await frames(1)
					s._take_index(i)
					await swap(rng)
			"map":
				var reach: Array = Run.reachable(run)
				ok(not reach.is_empty(), "the map has somewhere to go")
				var id = reach[rng.randi_range(0, reach.size() - 1)]
				for k in reach: if int(k) in road.get("stops", []): id = k
				s._scout(id); await frames(1)
				var word: String = {"shop": "Shop", "event": "Explore", "upgrade": "Upgrade"}.get(Run.node(run, id).type, "Fight") if not Run.node(run, id).has("dare") else "Enter"
				var tb := find_button(s._sheet, word)
				ok(tb != null, "a reachable stop offers %s" % word)
				ok(find_button(s._sheet, "Close") == null, "the pop-up has no Close button")
				ok(not reach.any(func(k): return s._map.card.intersects(s._map.stop_rect(int(k)))), "the pop-up hides none of the stops you can pick")
				tb.pressed.emit()
				await frames(3)
			"standin":
				# once per run: a battle left half way counts as a loss on Continue
				if not did_reload and r == 0:
					did_reload = true
					var lives := int(run.lives)
					var lost := int(run.battles.lost)
					ok(main.load_saved().get("inBattle") != null, "the save marks the battle as started")
					main.to_title(); await frames(3)
					find_button(main.screen, "Continue run").pressed.emit(); await frames(4)
					ok(int(main.run.battles.lost) == lost + 1, "a battle left half way counts as a loss")
					ok(int(main.run.lives) == maxi(0, lives - 1), "and costs a life")
					continue
				var win := rng.randf() < (0.97 if r == 1 else 0.75)
				find_button(s, "Victory" if win else "Defeat").pressed.emit()
			"shop":
				var items: Array = run.shop.items
				var bought := false
				if Run.hasReroll(run) and rng.randf() < 0.4:
					var rb: Button = s.find_child("Reroll", true, false)
					var cost := int(Run.shopRerollCost(run))
					ok(rb != null and rb.disabled == (int(run.crowns) < cost) and str(cost) in rb.text, "the market's reroll shows its price")
					if not rb.disabled:
						var c0 := int(run.crowns)
						var was := items.map(func(x): return x.id)
						rb.pressed.emit(); await frames(2)
						ok(int(main.run.crowns) == c0 - cost and main.run.shop.items.map(func(x): return x.id) != was and main.screen_name == "shop", "a market reroll")
						continue
				for i in items.size():
					if not items[i].sold and float(run.crowns) >= float(items[i].price) and rng.randf() < 0.6:
						var c0 := float(run.crowns)
						var price := float(items[i].price)
						s._buy(i); await frames(2)
						if main.deck_window() != null:
							ok(float(main.run.crowns) == c0, "with a full deck nothing is paid yet")
							c0 += await swap(rng)
						if items[i].kind == "retune" and main.screen_name == "retune":   # Ilvane: which building, which element
							var e: Dictionary = Run.entry(main.run, main.screen._keys[0])
							var to: String = GD.ELEMENTS.filter(func(t): return t != e.element)[0]
							main.screen._set_pick({"key": e.key, "axis": "element", "tag": to})
							find_button(main.screen, "Change").pressed.emit(); await frames(2)
							ok(e.element == to and main.screen_name == "shop", "the building changes its element")
						if items[i].kind == "land":   # which piece, and where it joins the base
							ok(main.screen_name == "land" and float(main.run.crowns) == c0, "land is placed before it is paid")
							var had: int = Run.baseOf(main.run).size()
							var h: Control = main.screen
							var open: Array = range(items[i].pieces.size()).filter(func(k): return int(items[i].pieces[k]) >= 0)
							h.take(open[rng.randi() % open.size()])
							var on: Array = h.Land.spots(h.Land.mask(h.base()), h.piece())
							var q: Array = on[rng.randi() % on.size()]
							while h._rot != q[3]: find_button(h, "Turn").pressed.emit()
							h._put(Vector2i(q[1], q[2]))
							find_button(h, "Buy").pressed.emit(); await frames(2)
							ok(Run.baseOf(main.run).size() == had + 4 and main.screen_name == "shop", "the piece joins the base")
						ok(float(main.run.crowns) == c0 - price, "buying takes the price")
						bought = true
						break
				if not bought and main.run.pool.size() > 3 and rng.randf() < 0.3:
					main.screen.deck.select(0, true); await frames(2)
					var sl := find_button(main.screen, "Sell")
					ok((sl != null) == Run.canSell(main.run, main.run.pool[0].key), "the market sells the chosen building")
					if sl:
						var n0: int = main.run.pool.size()
						sl.pressed.emit()
						ok(main.top_overlay() != null and main.run.pool.size() == n0, "selling asks first")
						main.top_overlay().find_child("Yes", true, false).pressed.emit(); await frames(2)
						ok(main.run.pool.size() == n0 - 1, "and then removes the building")
						continue
				if main.screen_name == "shop":
					find_button(main.screen, "Leave market").pressed.emit()
			"event":
				var ev: Dictionary = run.event
				if ev.kind == "bargain":
					if ev.id == "oath":
						for k in Run.oathCan(run).size():
							if main.screen._ok.disabled: main.screen._shelf.select(k, true); await frames(1)
							if main.screen._ok.disabled and main.screen._sworn.size() == 3: main.screen._shelf.select(k, true)   # three without a spawner: another one
					var deal := find_button(s, "Accept")
					ok(deal != null, "a bargain can be struck")
					deal.pressed.emit(); await frames(2)
					ok(main.run.phase == "map", "a bargain goes back to the map")
				elif ev.kind == "upgrade":
					if s._shelf: s._shelf.activated.emit(0)
					else: find_button(s, "Leave").pressed.emit()
				elif ev.kind == "star":
					var turn: Button = s._ok
					ok(not turn.disabled and s._keys.size() > 0, "the Hollow Star can be taken")
					s._shelf.select(rng.randi_range(0, s._keys.size() - 1), true); await frames(2)
					var key: String = s._keys[s._shelf.sel]
					turn.pressed.emit(); await frames(2)
					ok(main.run.phase == "map" and Run.entry(main.run, key).element == GD.AETHER, "the building turns to Aether")
				elif ev.kind == "vat":
					for k in 2: s._shelf.select(k, true)
					var two: Array = s._keys.slice(0, 2)
					ok(not s._ok.disabled, "two buildings can go into the Vat")
					s._ok.pressed.emit(); await frames(2)
					ok(main.run.phase == "event" and main.run.event.got == two and main.screen.find_child("Got", true, false).get_child_count() == 2, "what came out shows before you go on")
					find_button(main.screen, "Continue").pressed.emit(); await frames(2)
					ok(main.run.phase == "map", "and back to the map")
				else:
					var p = run.pool.filter(func(e): return e.id != "c_spire")[0]   # its element is the tower's
					s._set_pick({"key": p.key, "axis": "element", "tag": null}); await frames(2)
					var tag := "Fire" if p.element != "Fire" else "Frost"
					main.screen._set_pick({"key": p.key, "axis": "element", "tag": tag}); await frames(2)
					var b := find_button(main.screen, "Change")
					ok(b != null and not b.disabled, "the tag change can be confirmed")
					b.pressed.emit()
					await frames(2)
					ok(Run.entry(main.run, p.key).element == tag, "the tag changed")
			"anvil":
				if s._shelf: s._shelf.activated.emit(0)
				else: find_button(s, "Leave").pressed.emit()
			"title":
				ok(false, "fell back to the title mid-run")
				return
			_:
				ok(false, "unknown screen " + name)
				return
	ok(false, "run %d did not end (at %s, prize %s, deck %s)" % [r, main.screen_name, main.run.offer != null and main.run.offer.get("prize") != null, main.deck_window() != null])

# the window that shows how an upgrade came out (reroll_window.gd)
var shown_ups := 0
func reroll_window() -> Control:
	for c in main.overlays.get_children():
		if c.name.begins_with("RerollWindow") and not c.is_queued_for_deletion(): return c
	return null

# upgrades between battles: the anvil's shelf shows what each building would become and gives exactly that, with a controller too, however
# often it is opened; and the window after the Oath of Three, which nobody could see beforehand
func reroll_checks() -> void:
	var s := await pad_screen("anvil")
	var e: Dictionary = Run.entry(main.run, s._keys[0])
	ok(find_text(s, "Upgrade") and not find_text(s, "Rerolls to ") and not find_text(s, "level higher") and not find_text(s, "Starts at"), "no least colour any more, and no word of starting levels")
	var shown: Array = s._keys.map(func(k): return Run.upgraded(main.run, Run.entry(main.run, k)))
	for i in shown.size():
		var c: Dictionary = UpgradeView.of(main.run, Run.entry(main.run, s._keys[i]))
		s._shelf.select(i, false); await frames(2)
		for x in [s._shelf.tile(i), s.find_child("Inspector", true, false)]:
			ok(x.find_children("Change*", "HBoxContainer", true, false).size() == (c.rows.size() if c.unit or x != s.find_child("Inspector", true, false) else 0) and find_text(x, RollMark.word(c.to)), "%s: its new roll and numbers on %s" % [s._keys[i], x.name])
			for r in c.rows: ok(find_text(x, r.was.trim_suffix("%")) and find_text(x, r.now.trim_prefix("+")), "%s: %s → %s" % [s._keys[i], r.was, r.now])
		if c.unit and main.run.relics.is_empty(): ok(c.rows[0].now == str(roundi(Run.defFor(shown[i]).unit.hp)), "the health it will have")
	# Rough Diamond: a building whose roll gets too good for it loses the bonus, and its sheet says so, with what falls in red
	var had: Array = main.run.relics.duplicate()
	var pool: Array = main.run.pool
	main.run.pool = pool.duplicate(true)
	main.run.relics = ["r_gem"]
	for p in main.run.pool: p.roll = [3, 3]
	main.go(); await frames(3)
	var fell := 0
	for i in main.screen._keys.size():
		var c: Dictionary = UpgradeView.of(main.run, Run.entry(main.run, main.screen._keys[i]))
		main.screen._shelf.select(i, false); await frames(2)
		var ins: Node = main.screen.find_child("Inspector", true, false)
		ok(find_text(ins, "Loses Rough Diamond bonus") == c.unit, "%s: its sheet says the bonus goes" % main.screen._keys[i])
		for r in c.rows:
			if r.way >= 0: continue
			fell += 1
			for x in [main.screen._shelf.tile(i), ins]:
				ok(x.find_children("*", "Label", true, false).any(func(l): return l.text.trim_suffix("s").begins_with(r.now) and l.get_theme_color("font_color") == (RollMark.INK[0] if x == ins else UpgradeView.bright(-1))), "%s: %s → %s is red on %s" % [main.screen._keys[i], r.was, r.now, x.name])
	ok(fell > 0, "some number falls")
	main.run.relics = had
	main.run.pool = pool
	main.go(); await frames(3)
	s = main.screen
	s._shelf.select(0, false)
	main.go(); await frames(3)
	ok(main.screen._keys.map(func(k): return Run.upgraded(main.run, Run.entry(main.run, k))) == shown, "opened again, it shows the same")
	main.screen._shelf.tile(0).grab_focus(); await frames(2)
	await pad(JOY_BUTTON_A); await frames(3)
	ok(main.screen_name == "map" and focused() and e == shown[0], "pad: A upgrades to exactly what it showed: %s, %s" % [e, shown[0]])
	ok(reroll_window() == null, "and no window says it again")
	main.to_title(); await frames(3)
	find_button(main.screen, "Continue run").pressed.emit(); await frames(3)
	ok(main.screen_name == "map" and reroll_window() == null and Run.entry(main.run, e.key).roll.map(func(x): return int(x)) == e.roll, "nor after Continue, and the new roll is kept")
	# three at once, over the reward; Escape closes it too
	Run.upgrade(main.run, main.run.pool.slice(1, 4))
	main.run.offer = Run.makeOffer(main.run, "win"); main.run.phase = "reward"
	main.go(); await frames(3)
	var w := reroll_window()
	ok(w != null and w.find_children("RollMark", "", true, false).size() == 3, "the Oath's three side by side")
	for sz in [Vector2i(1920, 1080), Vector2i(1280, 800)]:
		root.size = sz; await frames(3)
		var box: Rect2 = w.get_child(1).get_child(0).get_global_rect()
		ok(root.get_visible_rect().encloses(box), "and they fit the screen at %s (%s)" % [sz, box])
	root.size = Vector2i(1920, 1080)
	w.close(); await frames(2)
	ok(reroll_window() == null and main.screen_name == "offer", "closed, over the reward")
	# nothing left to better
	for p in main.run.pool: p.roll = [25, 25]
	main.run.phase = "upgrade"; main.go(); await frames(3)
	ok(main.screen_name == "anvil" and find_button(main.screen, "Upgrade") == null and find_button(main.screen, "Leave") != null, "a Forge with only perfect rolls has nothing to upgrade, and can be left")
	root.get_node("GameSettings").pad_mode = false
	main.to_title(); await frames(3)

func find_text(n: Node, t: String) -> bool:
	if (n is Label or n is RichTextLabel) and (n.get_parsed_text() if n is RichTextLabel else n.text).contains(t): return true
	return n.get_children().any(func(c): return find_text(c, t))

# with a full deck, any of yours goes for what was picked; the crowns its sale brings
func swap(rng: RandomNumberGenerator) -> float:
	await frames(2)
	var w = main.deck_window()
	if w == null: return 0.0
	var can: Array = main.run.pool.filter(func(e): return Run.canSwap(main.run, e.key, Run.Sim.base_id(w.take.def)))
	var e: Dictionary = can[rng.randi_range(0, can.size() - 1)]
	var v := Run.sellValue(main.run, e.key)
	var n: int = main.run.pool.size()
	w.deck.select(w.deck.keys.find(e.key), true); await frames(1)
	w._swap.pressed.emit(); await frames(2)
	ok(main.run.pool.size() == n and Run.entry(main.run, e.key) == null and main.deck_window() == null, "swapped one out")
	return v

# the words of the end screen's one line
func end_line() -> Array:
	var l: Node = main.screen.find_child("Line", true, false)
	return l.find_children("*", "Label", true, false).map(func(x): return x.text) if l != null else []

# the difficulty tiers: none to choose before a win, the unlock on the end screen, the choice, and the run it begins
func tier_checks() -> void:
	ok(main.progress.leader == "magra" and main.progress.by.values().all(func(x): return x.open == 0), "no tier is open at first")
	main.show_screen("title"); await frames(2)
	var nb := find_button(main.screen, "New run")
	await new_run(nb)
	await frames(3)
	ok(main.screen_name == "commander" and main.screen.id == "magra" and main.screen.tier == 0, "the first time Magra is chosen, on Normal")
	main.screen.find_child("Tier1", true, false).pressed.emit()
	ok(main.screen.tier == 0, "and nothing else is open")
	find_button(main.screen, "New run").pressed.emit(); await frames(3)
	ok(main.screen_name == "start_shop" and Run.tierOf(main.run) == 0 and main.run.commander == "magra", "then the starting shop opens (%s)" % main.screen_name)
	ok(int(main.run.crowns) == int(Run.commander(main.run).crowns) and main.run.pool.size() == 1, "with her building in the deck and her own crowns")
	ok(main.hud._tier.get_child_count() == 0, "a normal run shows no tier")
	main.run.result = "won"; main.run.phase = "over"
	main.go(); await frames(3)
	ok(main.screen.find_child("Unlocked", true, false) != null and main.progress.open_for("magra") == 1, "the win opens tier I and says so")
	ok(end_line() == ["Normal"], "a win names only the difficulty: %s" % [end_line()])
	var gs: Node = root.get_node("GameSettings")
	gs.access.text = "xlarge"; main.apply_theme()
	main.beaten = "Beaten by unarmored enemies that halved your Magic damage"
	main.run.result = "lost"; main.run.tier = 3
	main.show_screen("end"); await frames(4)
	ok(end_line() == ["Watchful Foes", main.beaten], "a loss on a tier names both: %s" % [end_line()])
	for c in main.screen.get_children():
		if c is PanelContainer: ok(not c.get_global_rect().intersects(main.screen.find_child("Line", true, false).get_global_rect()), "with the largest text the line stands above the boards")
	main.run.result = "won"; main.run.tier = 0
	main.show_screen("end", {"opened": 1}); await frames(4)
	var box: Rect2 = main.screen.find_child("Unlocked", true, false).get_global_rect()
	for c in main.screen.get_children():
		if c is PanelContainer: ok(not c.get_global_rect().intersects(box), "with the largest text it still stands between the two boards")
	gs.access.text = "normal"; main.apply_theme()
	new_run(find_button(main.screen, "New run")); await frames(3)
	ok(main.screen_name == "commander" and main.screen.id == "magra" and main.screen.tier == 1, "New run comes back to her, with the new tier chosen")
	main.screen.find_child("Tier3", true, false).pressed.emit()
	ok(main.screen.tier == 1, "a locked tier can't be chosen")
	main.screen.find_child("Odrane", true, false).pressed.emit()
	main.screen.find_child("Tier1", true, false).pressed.emit()
	ok(main.screen.id == "odrane" and main.screen.tier == 0, "it is open for her alone")
	main.screen.find_child("Magra", true, false).pressed.emit()
	ok(main.screen.tier == 1, "back to her, and her tier")
	main.screen.find_child("Tier0", true, false).pressed.emit()
	ok(main.screen.tier == 0, "the normal game can be chosen")
	main.progress.by.magra.open = Run.TIERS().size()
	main.show_screen("title"); main.start_new(true); await frames(2)
	main.screen.find_child("Tier5", true, false).pressed.emit()
	await press("tow_main"); await frames(2)
	ok(main.screen_name == "start_shop" and Run.tierOf(main.run) == 5 and main.hud._tier.get_child_count() == 5, "the top tier begins with its five rules in the top bar")
	main.to_title(); await frames(2)
	find_button(main.screen, "Continue run").pressed.emit(); await frames(3)
	ok(Run.tierOf(main.run) == 5 and Run.deckSize(main.run) == int(Run.DECK().size) - 1, "Continue keeps the tier")
	await begin_or_buy()
	main.run.slots = 4
	for id in ["h_fire", "h_storm"]: Run.addToPool(main.run, id)
	main.go(); await frames(3)
	main.show_pool(); await frames(2)
	ok(main.deck_window().deck.places[-1].get_child_count() == 1, "with Dead Weight's stones in a place of their own")
	main.overlays_close_all()
	for row in main.run.map.floors:
		if row[0].type in ["midboss", "boss"]:
			main.screen._scout(row[0].id); await frames(2)
			ok((main.screen.find_child("Carries", true, false) != null) == (row[0].type == "midboss"), "the relic shows on the mid-run boss only")
			ok(row[0].type != "midboss" or main.screen.find_child("Carries", true, false).find_children("*", "RichTextLabel", true, false).any(func(l): return l.get_parsed_text().begins_with("On offer: " + Run.RELIC(row[0].enemy.relic).name)), "and that it can be won")
			ok((main.screen.find_child("Types", true, false) != null) == (row[0].type == "boss"), "damage and armor types only for the last boss himself")
			main.screen._close_sheet(); await frames(1)
	main.to_title(); await frames(2)
	root.get_node("SteamService").delete_file("run")
	forget()

# as if nobody had ever played
func forget() -> void:
	main.chronicle.clear_all()
	for id in main.progress.by: main.progress.by[id] = {"open": 0, "last": 0}
	main.progress.leader = "magra"
	main.progress.save()

# every card whole on the screen, in two rows, clear of the others and of the difficulty, its name on it and its portrait in its own shape
func _cards_fit(where: String) -> void:
	var view := Rect2(Vector2.ZERO, main.screen.size)
	var boxes: Array = [main.screen.find_child("Tiers", true, false).get_global_rect(), main.screen.find_child("Inspector", true, false).get_global_rect()]
	var tops := {}
	for c in Run.COMMANDERS() + [CUI.RANDOM]:
		var card: Control = main.screen._cards[c.id][0]
		var box := card.get_global_rect()
		tops[box.position.y] = true
		ok(view.encloses(box) and boxes.all(func(b): return not b.intersects(box)), "%s's card has a place of its own on the screen %s (%s)" % [c.id, where, box])
		boxes.append(box)
		var names: Array = card.find_children("*", "Label", true, false)
		ok(names.size() == 1 and names[0].text == CUI.short(c), "%s's card has the name" % c.id)
		var wide: float = names[0].get_theme_font("font").get_string_size(names[0].text, HORIZONTAL_ALIGNMENT_LEFT, -1, names[0].get_theme_font_size("font_size")).x
		ok(box.encloses(names[0].get_global_rect()) and wide <= names[0].size.x, "%s's name fits the card %s (%d of %d)" % [c.id, where, wide, names[0].size.x])
		var bust: Control = card.find_child("Bust", true, false)
		ok(CUI.is_random(c) or CUI.has_art(c.id) and absf(bust.size.x / bust.size.y - 0.8) < 0.01, "%s's portrait isn't stretched %s (%s)" % [c.id, where, bust.size])
	ok(tops.size() == 2, "the cards stand in two rows")

# the commanders: the choice fits every window and text size, they show in the top bar, their buildings and levels show
# wherever buildings do, and Ilvane's market
func commander_checks() -> void:
	var gs: Node = root.get_node("GameSettings")
	var was: Vector2i = root.size
	for size_ in ["normal", "xlarge"]:
		gs.access.text = size_; main.apply_theme()
		for sz in [Vector2i(1920, 1080), Vector2i(1600, 900), Vector2i(1280, 800)]:
			root.size = sz
			main.show_screen("title"); main.start_new(true)
			await create_timer(0.5).timeout   # the sheet has slid in
			for c in Run.COMMANDERS() + [CUI.RANDOM]:
				main.screen.lead(c.id); await frames(4)
				var view := Rect2(Vector2.ZERO, main.screen.size)
				for n in ["Inspector", "Tiers", "Begin", c.id.capitalize()]:
					var box: Rect2 = main.screen.find_child(n, true, false).get_global_rect()
					ok(view.encloses(box), "%s stays on the screen at %s, %s text (%s in %s)" % [n, sz, size_, box, view])
				var sc: ScrollContainer = main.screen.find_child("Inspector", true, false).find_children("*", "ScrollContainer", true, false)[-1]
				if c.id == Run.RANDOM: _cards_fit("at %s, %s text" % [sz, size_])
				ok(sc.get_child(0).size.y <= sc.size.y + 1, "%s's sheet needs no scrolling at %s, %s text (%d in %d)" % [c.id, sz, size_, sc.get_child(0).size.y, sc.size.y])
	root.size = was; gs.access.text = "normal"; main.apply_theme()
	ok(main.guide._present("commanders"), "the Guide finds the cards")
	main.screen.lead("ysolt"); await frames(2)
	main.screen.find_child("Brings", true, false).pressed.emit(); await frames(3)
	ok(main.overlays.get_child_count() == 1, "their building's whole sheet opens")
	main.overlays_close_all()
	# Odrane: everything arrives a level higher, and says so
	main.begin("odrane", 0); await frames(3)
	ok(main.hud._lead.visible and main.hud._lead_id == "odrane", "his portrait is in the top bar")
	main.hud._show_lead(); await frames(1)
	ok(main.hud.find_child("CommanderTip", true, false) != null, "and says what he changes")
	main.hud._hide_tip()
	ok(main.starts_at() == 2 and main.starts_at(main.run.pool[0]) == 2 and main.pool_title(main.run.pool[0]).contains("level 2"), "his buildings start at level 2")
	# Ilvane: one building of another element at a market
	main.begin("ilvane", 0); await frames(3)
	await begin_or_buy()
	main.run.slots = 4
	main.run.pool = main.run.pool.filter(func(e): return e.id != "h_fire")   # a copy bought in the first shop would keep Fire's count up
	for id in ["h_fire", "h_storm"]: Run.addToPool(main.run, id)
	main.run.crowns = 100.0
	main.run.phase = "shop"; main.run.shop = Run.makeShop(main.run)
	main.go(); await frames(2)
	var w: int = range(main.run.shop.items.size()).filter(func(i): return main.run.shop.items[i].kind == "retune")[0]
	main.screen._shelf.select(main.screen._order.find(w), true); await frames(2)
	find_button(main.screen, "Choose").pressed.emit(); await frames(2)
	ok(main.screen_name == "retune" and find_button(main.screen, "Change").disabled, "the ware asks which building and which element")
	ok(main.screen._keys.all(func(k): return Run.entry(main.run, k).id != "c_spire"), "the Spire isn't among them")
	ok(main.screen.find_child("Tag_Humans", true, false) == null, "and no factions")
	main.screen.on_back(); await frames(2)
	ok(main.screen_name == "shop" and int(main.run.crowns) == 100, "Back keeps the crowns")
	main.screen._buy(w); await frames(2)
	var k: String = main.run.pool.filter(func(e): return e.id == "h_fire")[0].key
	main.screen._set_pick({"key": k, "axis": "element", "tag": "Frost"}); await frames(1)
	var fell := 0
	for t in GD.ELEMENTS:   # those that fall with the one chosen say so, the one the Spire leaves as well
		var n: Array = main.TagCounts.retag_brings(main.run, k, "element", t, "Frost")
		if n[1] >= n[0]: continue
		fell += 1
		ok(main.screen.find_child("Brings" + t, true, false).text == "%d → %d" % n, "%s falls %s" % [t, n])
	ok(fell > 0, "something falls")
	find_button(main.screen, "Change").pressed.emit(); await frames(2)
	ok(main.screen_name == "shop" and int(main.run.crowns) == 60 and Run.entry(main.run, k).element == "Frost" and main.run.shop.items[w].sold, "one building changes, once")
	# at the change-a-tag event the Spire keeps its element and may change its faction
	var spire: String = main.run.pool[0].key
	main.run.shop = null; main.run.phase = "event"; main.run.event = {"id": "banner", "kind": "tag", "title": "Banner", "text": ""}
	main.go(); await frames(2)
	main.screen._set_pick({"key": spire, "axis": null, "tag": null}); await frames(2)
	ok(GD.ELEMENTS.all(func(t): return main.screen.find_child("Tag_" + t, true, false).disabled) and not main.screen.find_child("Tag_Orcs", true, false).disabled, "an event changes the Spire's faction, never its element")
	main.run.phase = "map"; main.run.event = null
	# a run from before there were commanders: nobody in the top bar, the usual crowns, and winning it opens nothing
	main.new_run(); await frames(2)
	ok(not main.hud._lead.visible and int(main.run.crowns) == int(Run.CFG().startCrowns) and main.starts_at() == 1, "a run without a commander shows none")
	main.run.result = "won"; main.run.phase = "over"
	main.go(); await frames(2)
	ok(main.screen.find_child("Unlocked", true, false) == null and main.screen.find_child("Led", true, false) == null, "nor does its end")
	main.show_screen("history"); await frames(2)
	main.to_title(); await frames(2)
	root.get_node("SteamService").delete_file("run")
	forget()

func begin_or_buy() -> void:
	for i in main.run.shop.items.size():
		if Run.buyBlock(main.run, i) == "": Run.shopBuy(main.run, i)
	Run.leave(main.run)
	main.go(); await frames(3)

# Begin run, with whatever crowns are left
func begin_run() -> void:
	var b := find_button(main.screen, "Begin run")
	ok(b != null and not b.disabled, "the starting shop can begin the run")
	if b == null: return
	var left: float = main.run.crowns
	b.pressed.emit(); await frames(2)
	ok(main.run.phase == "map" and main.run.crowns == left, "one press begins the run, and the %d crowns left come along" % int(left))

# the deck (docs/deck.md): its cards and empty places, selling in the window, and one swapped out for a building on offer when it is full
func deck_checks() -> void:
	main.new_run(); await frames(2)
	main.run.shop = null; main.run.phase = "map"; main.run.pool = []; main.run.crowns = 100.0
	for id in ["h_earth", "e_shadow", "d_frost"]: Run.addToPool(main.run, id)
	var size := Run.deckSize(main.run)
	main.go(); await frames(2)
	ok(main.hud._deck.text == "Deck 3/%d" % size, "the top bar says how full the deck is (%s)" % main.hud._deck.text)
	main.show_pool(); await frames(3)
	var w = main.deck_window()
	ok(w.deck.tiles.size() == 3 and w.deck.places.size() == size - 3 and w.deck.columns == ceili(size / 2.0), "the window shows every building and every empty place, in two rows")
	ok(root.get_visible_rect().encloses(w.get_child(1).get_child(0).get_global_rect()), "and fits the screen")
	main.open_settings(); await frames(2)
	ok(main.overlays.get_child(-1).z_index > w.z_index, "Settings draws over it")
	main.overlays.get_child(-1).close(); await frames(3)
	# its numbers count your relics, as the Forge's do, in the market too (Evan, 2026-12-27: "Yes, include them")
	main.run.relics = ["r_gem", "r_nest", "r_egg"]
	for at in ["pool", "shop"]:
		if at == "shop":
			w.close(); main.run.phase = "shop"; main.run.shop = Run.makeShop(main.run); main.go(); await frames(3)
		else: main.go(); main.show_pool(); await frames(3)
		var deck = main.deck_window().deck if at == "pool" else main.screen.deck
		for i in main.run.pool.size():
			var forge: Dictionary = UpgradeView.of(main.run, main.run.pool[i])
			deck.select(i, true); await frames(2)
			var st: Node = deck.inspector.find_child("Stats", true, false)
			ok(st != null and find_text(st, forge.rows[0].was) and st.get_child(3).get_child(1).text == forge.rows[1].was, "%s: %s has the Forge's numbers, %s" % [at, main.run.pool[i].id, forge.rows.map(func(r): return r.was)])
			ok(find_text(deck.inspector, "%d× " % int(UpgradeView.sent(main.run, Run.defFor(main.run.pool[i]), 1).n)), "and how many of them come")
	# so does one on offer, in a market, a reward and a dare's prize: what it would have once it's yours (Evan, 2026-12-27: "Yes, show that")
	var says := func(d: Dictionary, at: String) -> void:
		var u: Dictionary = UpgradeView.sent(main.run, d, main.starts_at())
		var st: Node = main.screen.find_child("Stats", true, false)
		ok(u.hp != d.unit.hp and st != null and find_text(st, CT.hp(u.hp)) and st.get_child(3).get_child(1).text == CT.num(u.dmg), "%s: %s on offer shows %s health" % [at, d.id, CT.hp(u.hp)])
	main.run.shop.items[0] = main.run.shop.items[0].merged({"kind": "building", "id": "h_earth", "roll": [0, 0], "sold": false}, true)
	main.go(); await frames(3)
	main.screen._shelf.select(main.screen._order.find(0), true); await frames(2)
	says.call(Run.offerDef("h_earth", [0, 0]), "market")
	main.run.shop = null; main.run.phase = "reward"
	main.run.offer = Run.makeOffer(main.run, "win"); main.run.offer.relics = null; main.run.offer.buildings = ["h_earth"]; main.run.offer.rolls = [[0, 0]]
	main.go(); await frames(3)
	says.call(Run.offerDef("h_earth", [0, 0]), "reward")
	main.run.offer.merge({"dare": "duel", "prize": [main.run.pool[0].duplicate(true)]}, true)
	main.go(); await frames(3)
	says.call(Run.defFor(main.run.pool[0]), "prize")
	main.run.relics = []; main.run.offer = null; main.run.phase = "map"
	main.go(); await frames(2)
	main.show_pool(); await frames(3)
	w = main.deck_window()
	# selling asks first, the window stays open
	w.deck.select(0, true); await frames(2)
	var c0 := int(main.run.crowns)
	find_button(w, "Sell").pressed.emit()
	ok(main.run.pool.size() == 3, "selling asks first")
	main.top_overlay().find_child("Yes", true, false).pressed.emit(); await frames(3)
	w = main.deck_window()
	ok(int(main.run.crowns) == c0 + 20 and main.run.pool.size() == 2 and w != null and w.deck.tiles.size() == 2 and w.deck.places.size() == size - 2, "sold, and the window shows it gone")
	ok(int(main.load_saved().crowns) == c0 + 20, "the sale is saved")
	# a controller: along the cards, A goes on to Sell, B closes
	var gs: Node = root.get_node("GameSettings")
	gs.pad_mode = true
	w.deck.tile(0).grab_focus(); await frames(1)
	await press("ui_right")
	ok(w.deck.sel == 1, "pad: a card shows as it is reached")
	await press("ui_accept")
	ok(focus() != null and focus().name == "Sell", "pad: A goes on to its Sell button (%s)" % focus())
	await press("ui_cancel"); await frames(1)
	ok(main.deck_window() == null and main.run.pool.size() == 2, "pad: B closes it")
	gs.pad_mode = false
	# a reward with a full deck: one of yours goes for it, in one step
	var fill := func(): for id in ["o_frost", "h_storm", "e_fire", "d_shadow", "u_fire", "h_fire", "o_earth", "e_storm", "d_storm", "u_earth", "o_fire", "e_light"]: Run.addToPool(main.run, id)
	fill.call()
	ok(Run.deckFull(main.run), "a full deck")
	main.run.offer = Run.makeOffer(main.run, "win"); main.run.offer.buildings = ["de_frost", "de_light"]; main.run.offer.rolls = [[5, 5], [0, 0]]; main.run.phase = "reward"
	main.go(); await frames(3)
	find_button(main.screen, "Swap one out").pressed.emit(); await frames(3)
	w = main.deck_window()
	ok(w != null and w._swap.disabled and w._new.selected and find_button(w, "Skip") != null and find_button(w, "Sell") == null, "the one on offer stands beside the deck; Swap waits for a choice")
	main.run.relics = ["r_gem"]
	w.deck.select(0, false); await frames(1); w.deck.select(-1, false); await frames(2)
	ok(find_text(w.find_child("Stats", true, false), CT.hp(UpgradeView.sent(main.run, w.take.def, main.starts_at()).hp)), "with your relics counted")
	main.run.relics = []
	w.close(); await frames(2)
	ok(main.run.phase == "reward" and main.run.pool.size() == size, "closing it changes nothing")
	main.screen._take_building(0); await frames(3); w = main.deck_window()
	var out: Dictionary = main.run.pool[2]
	w.deck.select(2, true); await frames(2)
	ok(not w._swap.disabled and not w._new.selected and w._swap.text == "Swap  +%d" % int(Run.sellValue(main.run, out.key)), "a card chosen: Swap says what it comes to (%s)" % w._swap.text)
	c0 = int(main.run.crowns)
	var gain := int(Run.sellValue(main.run, out.key))
	w._swap.pressed.emit(); await frames(3)
	ok(main.run.phase == "map" and main.run.pool.size() == size and not main.run.pool.has(out) and main.run.pool[-1].id == "de_frost" and main.run.pool[-1].roll == [5, 5], "swapped")
	ok(int(main.run.crowns) == c0 + gain and main.deck_window() == null and main.screen_name == "map", "paid, and the window closes")
	# Skip in the window
	main.run.offer = Run.makeOffer(main.run, "loss"); main.run.offer.buildings = ["de_light"]; main.run.phase = "reward"
	main.go(); await frames(3)
	main.screen._take_building(0); await frames(3)
	c0 = int(main.run.crowns)
	find_button(main.deck_window(), "Skip").pressed.emit(); await frames(3)
	ok(main.run.phase == "map" and int(main.run.crowns) == c0 + 15 and main.deck_window() == null, "Skip leaves the building and pays")
	# a dare's prize
	main.run.phase = "reward"; main.run.offer = Run.makeOffer(main.run, "win")
	main.run.offer.merge({"dare": "headsman", "prize": [{"id": "h_frost", "roll": [0, 0], "faction": "Humans", "element": "Frost", "head": 0}]})
	main.go(); await frames(3)
	main.screen._take_prize(0); await frames(3); w = main.deck_window()
	ok(find_button(w, "Skip") == null, "a prize is left on its own screen")
	w.deck.select(0, true); await frames(1)
	w._swap.pressed.emit(); await frames(3)
	ok(main.run.phase == "reward" and main.run.offer.get("prize") == null and main.run.pool[-1].id == "h_frost" and main.deck_window() == null, "the prize swapped in, then the usual reward")
	# the market: the swap pays the price and gets the sale; a chosen building of yours sells
	main.run.offer = null; main.run.phase = "shop"; main.run.crowns = 100.0
	main.run.shop = {"items": [{"kind": "building", "id": "h_storm", "price": 40.0, "sold": false}, {"kind": "slot", "id": "slot", "price": Run.slotPrice(main.run), "sold": false}]}
	main.go(); await frames(3)
	var s = main.screen
	ok(not main.hud._deck.visible and s.deck.tiles.size() == size, "the market shows the deck itself")
	s._shelf.select(0, true); await frames(1)
	find_button(s, "Swap one out").pressed.emit(); await frames(3); w = main.deck_window()
	gain = int(Run.sellValue(main.run, main.run.pool[1].key))
	w.deck.select(1, true); await frames(1)
	ok(w._swap.text == "Swap  %+d" % (gain - 40), "market: the price and the sale in one figure (%s)" % w._swap.text)
	w._swap.pressed.emit(); await frames(3)
	ok(int(main.run.crowns) == 60 + gain and main.run.pool[-1].id == "h_storm" and main.run.shop.items[0].sold and main.screen_name == "shop" and main.deck_window() == null, "market: swapped")
	s = main.screen
	s.deck.select(0, true); await frames(1)
	ok(s._shelf.sel == -1 and find_button(s, "Sell") != null, "market: a building of yours shows with Sell, and lets the ware go")
	s._shelf.select(1, true); await frames(1)
	ok(s.deck.sel == -1 and find_button(s, "Sell") == null, "market: and the other way round")
	# a bigger deck
	main.run.crowns = 500.0
	main.go(); await frames(3)
	main.screen._shelf.select(1, true); await frames(1)
	find_button(main.screen, "Buy").pressed.emit(); await frames(3)
	ok(Run.deckSize(main.run) == size + 1 and main.screen.deck.places.size() == 1 and main.run.shop.items[1].sold, "market: one more place, once a market")
	main.to_title(); await frames(3)

# the whole sheet of every building shows in the deck window, both level 4 paths included, with nothing to scroll and the
# window inside the screen, at every text size
func sheet_checks() -> void:
	var gs: Node = root.get_node("GameSettings")
	var was: String = gs.access.text
	main.new_run(); await frames(2)
	main.run.shop = null; main.run.phase = "map"
	main.go(); await frames(2)
	for size in ["normal", "large", "xlarge"]:
		gs.access.text = size; main.apply_theme()
		for d in GD.BUILDINGS + GD.COMMANDER_BUILDINGS + GD.UNIQUE_BUILDINGS:
			main.run.pool = []; Run.addToPool(main.run, "h_fire"); Run.addToPool(main.run, d.id, [25, 25])   # the first so that this one can be sold
			main.run.pool[1].head = 1   # its sheet has a line more
			main.show_pool(); await frames(1)
			var w = main.deck_window()
			w.deck.select(1, true); await frames(4)
			var sc: ScrollContainer = w._side.get_child(-1).get_child(0)
			var need: float = sc.get_child(0).get_combined_minimum_size().y
			ok(need <= sc.size.y + 0.5, "%s text: all of %s's sheet shows (%d of %d)" % [size, d.name, sc.size.y, need])
			if d == GD.BUILDINGS[0]:
				var f: Rect2 = w.get_child(1).get_child(0).get_global_rect()
				ok(root.get_visible_rect().encloses(f), "%s text: the window fits the screen (%s)" % [size, f])
			w.close(); await frames(1)
	gs.access.text = was; main.apply_theme()
	main.to_title(); await frames(3)

# the starting shop's own rules on screen (docs/run-layer.md): the block, buying, the reroll, the crowns kept, an old save
func start_shop_checks() -> void:
	main.new_run(); await frames(3)
	var s = main.screen
	ok(main.screen_name == "start_shop" and int(main.run.crowns) == int(Run.CFG().startCrowns) and s._shelf.items.size() == 8, "a new run opens the starting shop with its crowns and 8 buildings")
	var bg: Button = s.find_child("BeginRun", true, false)
	ok(bg.disabled and bg.text == "Buy units first", "Begin is blocked with nothing bought (%s)" % bg.text)
	ok(not s.on_main() and main.run.phase == "start-shop", "and its shortcut does nothing")
	# an aura that would leave you unable to buy any spawner
	var own: Dictionary = main.run.duplicate(true)
	var spawner := ""; var aura := ""
	for id in GD.DEF:
		if spawner == "" and GD.DEF[id].kind == "spawner" and GD.DEF[id].rarity == "Gold": spawner = id
		if aura == "" and GD.DEF[id].kind == "aura" and GD.DEF[id].rarity == "Gold": aura = id
	main.run.shop.items = [{"kind": "building", "id": aura, "price": 90.0, "sold": false}, {"kind": "building", "id": spawner, "price": 90.0, "sold": false}]
	main.run.crowns = 160.0
	main.go(); await frames(2); s = main.screen
	s._shelf.select(0, true); await frames(2)
	var bb := buy_button(s)
	ok(bb.disabled and bb.text == "Buy units first", "an aura that would strand you can't be bought (%s)" % bb.text)
	s._buy(0); await frames(2)
	ok(main.run.pool.is_empty() and int(main.run.crowns) == 160, "and buying it changes nothing")
	main.run = own; main.go(); await frames(2); s = main.screen
	# buying: in place, with no fade, on the same card
	main.instant = false
	var k: int = range(8).filter(func(i): return Run.isSpawner(main.run.shop.items[i].id))[-1]
	s._shelf.select(k, true); await frames(2)
	bb = buy_button(s)
	var price := int(main.run.shop.items[k].price)
	ok(bb.text == "Buy: %d crowns" % price and not bb.disabled, "the buy button names the price (%s)" % bb.text)
	await Test.by_the_clock(0.3)   # a press right after a refresh is ignored (main.gd run_act)
	bb.pressed.emit()
	ok(not main.busy and main.curtain.color.a == 0.0 and main.screen_name == "start_shop", "buying redraws the shop in place, without the fade")
	await frames(2); s = main.screen
	ok(int(main.run.crowns) == int(Run.CFG().startCrowns) - price and main.run.pool.size() == 1 and main.run.shop.items[k].sold, "buying takes the price and adds the building")
	ok(s._shelf.sel == k and buy_button(s).text == "Sold", "the shelf stays on the card, now sold")
	ok(s.deck.keys == [main.run.pool[0].key], "your deck shows it")
	ok(int(main.load_saved().crowns) == int(Run.CFG().startCrowns) - price, "the buy is saved")
	# the reroll: the unsold wares change, once
	var ids: Array = main.run.shop.items.map(func(x): return x.id)
	await Test.by_the_clock(0.3)
	find_button(s, "Free reroll").pressed.emit()
	ok(not main.busy and main.curtain.color.a == 0.0 and main.screen_name == "start_shop", "rerolling too")
	await frames(2); s = main.screen
	var now: Array = main.run.shop.items.map(func(x): return x.id)
	ok(now != ids and now[k] == ids[k] and main.run.shop.items[k].sold, "the reroll changes the unsold wares only")
	ok(find_button(s, "Free reroll") == null, "the reroll button is gone once used")
	ok(s._shelf.sel == k, "the shelf keeps its place after the reroll")
	main.instant = true
	await begin_run()
	ok(main.screen_name == "map" and int(main.run.crowns) == int(Run.CFG().startCrowns) - price and main.run.get("shop") == null and int(main.load_saved().crowns) == int(Run.CFG().startCrowns) - price, "the run begins with the crowns not spent, in the save too")
	# four different buildings: the deck panel stays inside its column and above the bottom of the screen
	main.new_run(); await frames(3)
	var four := ["h_earth", "o_frost", "e_fire", "d_shadow"]
	for i in 4: main.run.shop.items[i] = {"kind": "building", "id": four[i], "price": 40.0, "sold": false}
	for i in 4: main.screen._buy(i); await frames(2)
	ok(main.run.pool.size() == 4 and int(main.run.crowns) == int(Run.CFG().startCrowns) - 160, "four Bronze buildings cost 160 crowns")
	var was: Vector2i = root.size
	for sz in [Vector2i(1920, 1080), Vector2i(1280, 800)]:
		root.size = sz; await frames(1)
		main.show_screen("start_shop"); await frames(3)
		var box: Rect2 = main.screen.find_child("Deck", true, false).get_global_rect()
		var view: Vector2 = main.screen.size
		ok(view.y < 1300 and box.end.x <= view.x - 676 + 1 and box.end.y <= view.y - 132 + 1, "eight cards and four bought buildings fit at %s (%s in %s)" % [sz, box, view])
	root.size = was
	# a save made during the old starting draft opens the shop on Continue
	var old: Dictionary = Run.newRun(77)
	old.phase = "start-pick"; old.crowns = 0.0; old.erase("shop")
	old.offer = {"kind": "start", "step": 3, "steps": 4, "buildings": ["h_fire", "d_frost"], "rerolls": {"buildings": 0}, "rerollCost": {"buildings": 0}}
	Run.addToPool(old, "e_storm")
	root.get_node("SteamService").save_file("run", JSON.stringify(old))
	main.run = {}
	main.show_screen("title"); await frames(3)
	find_button(main.screen, "Continue run").pressed.emit(); await frames(3)
	ok(main.screen_name == "start_shop" and int(main.run.crowns) == int(Run.CFG().startCrowns) and main.run.pool.is_empty() and main.run.shop.items.size() == 8, "a save from the starting draft opens the starting shop (%s)" % main.screen_name)
	ok(int(main.run.seed) == 77 and JSON.stringify(main.run.map) == JSON.stringify(RunSave.fromSave(JSON.parse_string(JSON.stringify(old))).map), "with the same map")
	# a save at a reward from before 2026-12-23 (three buildings, head starts, a counter, rerolls) opens on five buildings
	old = Run.newRun(78)
	old.phase = "reward"; old.shop = null; old.at = old.map.floors[0][0].id; old.visited = [old.at]
	Run.addToPool(old, "h_fire")
	old.offer = {"kind": "win", "buildings": ["e_storm", "d_frost", "h_fire"], "rolls": [[5, 5], [0, 0], [-5, 10]], "upgrades": [old.pool[0].key], "rerolls": {"buildings": 0, "upgrades": 0},
		"rerollCost": {"buildings": 10, "upgrades": 10}, "skipValue": 15, "canSkip": true, "gained": {"crowns": 25, "relic": null}}
	root.get_node("SteamService").save_file("run", JSON.stringify(old))
	main.run = {}
	main.show_screen("title"); await frames(3)
	find_button(main.screen, "Continue run").pressed.emit(); await frames(3)
	ok(main.screen_name == "offer" and main.screen.shelf.items.size() == 5 and main.run.offer.buildings.slice(0, 3) == ["e_storm", "d_frost", "h_fire"], "an old save's reward opens on five buildings (%s)" % main.screen_name)
	ok(find_button(main.screen, "Reroll") == null, "a reward has no reroll")
	main.screen._take_index(4); await frames(3)
	ok(main.screen_name == "map" and main.run.pool.size() == 2, "and one is taken")
	main.show_screen("title"); await frames(3)
	main.run = Run.newRun(77); main.go(); await frames(3)
	# the Guide: the shop's chapter finds its places, and someone who saw the old draft chapter still gets the map's
	var gs: Node = root.get_node("GameSettings")
	for a in ["startWares", "startReroll", "startBegin"]: ok(main.guide._present(a), "the Guide finds %s" % a)
	gs.guide.done = false; gs.guide.seen = ["welcome", "draft"]
	main.instant = false
	main.guide.on_screen("startShop"); await frames(4)
	ok(main.guide.active() and main.guide.chapter.id == "startShop", "the Guide explains the starting shop")
	main.guide.on_screen("map"); await frames(4)
	ok(main.guide.active() and main.guide.chapter.id == "map", "and the map after it")
	gs.guide.seen = ["welcome", "draft"]
	main.guide._end_chapter()
	gs.guide.seen = ["welcome", "draft"]
	main.guide.on_screen("map"); await frames(4)
	ok(main.guide.active() and main.guide.chapter.id == "map", "a player who only saw the old draft chapter gets the map's too")
	main.guide.skip_all()
	main.instant = true
	main.to_title(); await frames(3)

func buy_button(s: Node) -> Button:
	return find_in_inspector(s.find_child("Inspector*", true, false))

func find_in_inspector(n: Node) -> Button:
	for c in n.get_children():
		if c is Button and c.is_visible_in_tree(): return c
		var f := find_in_inspector(c)
		if f: return f
	return null

func find_label(n: Node, text: String) -> Label:
	for c in n.get_children():
		if c is Label and c.text == text: return c
		var f := find_label(c, text)
		if f: return f
	return null

# a controller drives the first steps of a run: the starting shop, A on a camp scouts it, Menu travels
func press(action: String) -> void:
	var e := InputEventAction.new()
	e.action = action
	e.pressed = true
	Input.parse_input_event(e)
	await frames(1)
	var u := InputEventAction.new()
	u.action = action
	u.pressed = false
	Input.parse_input_event(u)
	await frames(3)

func pad_smoke() -> void:
	var gs: Node = root.get_node("GameSettings")
	gs.pad_mode = true
	main.show_screen("title"); await frames(3)
	var nb := find_button(main.screen, "New run")
	await new_run(nb)
	await frames(4)
	# who leads: the stick moves over both rows and each shows as it is reached, down to the difficulty, Menu begins
	var d = main.screen
	ok(main.screen_name == "commander" and root.gui_get_focus_owner() == d._cards[d.id][0], "pad: the chosen commander has the focus")
	d._cards.magra[0].grab_focus(); await frames(1)
	await press("ui_right")
	ok(d.id == "odrane" and root.gui_get_focus_owner() == d._cards.odrane[0], "pad: the stick moves to the next one (%s, %s)" % [d.id, root.gui_get_focus_owner()])
	await press("tow_tab_next")
	ok(d.id == "ilvane", "pad: RB too")
	var rows: Array = d._rows()
	ok(rows.size() == 2 and rows[0].size() + rows[1].size() == Run.COMMANDERS().size() + 1, "pad: the cards are in two rows")
	var on_mark := func(): return d._marks.any(func(m): return m[0] == root.gui_get_focus_owner())
	for i in rows[1].size():   # every column: down to the second row, to the difficulty, back to the same card, and up to the first row
		rows[0][i].grab_focus(); await frames(1)
		await press("ui_down")
		ok(root.gui_get_focus_owner() == rows[1][i] and d._cards[d.id][0] == rows[1][i], "pad: down from %s to the one below, who is chosen (%s)" % [rows[0][i].name, d.id])
		await press("ui_down")
		ok(on_mark.call(), "pad: down from the last row goes to the difficulty")
		await press("ui_up")
		ok(root.gui_get_focus_owner() == rows[1][i], "pad: and up again to the chosen one")
		await press("ui_up")
		ok(root.gui_get_focus_owner() == rows[0][i], "pad: up from %s to the one above" % rows[1][i].name)
		await press("ui_up")
		ok(root.gui_get_focus_owner() == rows[0][i], "pad: the first row is the end")
	for row in rows:   # along each row to its end, on to the building, and back
		row[0].grab_focus(); await frames(1)
		for i in range(1, row.size()):
			await press("ui_right")
			ok(root.gui_get_focus_owner() == row[i], "pad: right to %s" % row[i].name)
		await press("ui_right")
		if row[-1] == d._cards.random[0]:
			ok(root.gui_get_focus_owner() == d._go, "pad: right of Random, who brings none, is New run")
			continue
		ok(root.gui_get_focus_owner().name == "Brings", "pad: right of the last is their building")
		await press("ui_left")
		ok(root.gui_get_focus_owner() == row[-1], "pad: and left of it the chosen one")
	d._cards.magra[0].grab_focus(); await frames(1)
	await press("tow_tab_prev")
	ok(d.id == Run.RANDOM, "pad: LB steps from the first to the last")
	d._cards.hadrum[0].grab_focus(); await frames(1)
	await press("tow_main"); await frames(2)
	ok(main.run.commander == "hadrum", "pad: Menu begins the run")
	# the starting shop with a controller alone: A buys the focused card, the stick moves, Y rerolls, Menu begins
	ok(main.screen_name == "start_shop", "pad: the starting shop shows (%s)" % main.screen_name)
	var s = main.screen
	var guard := 0
	while not Run.canStart(main.run) and guard < 8:
		var at: int = s._shelf.sel
		ok(root.gui_get_focus_owner() == s._shelf.tile(at), "pad: the shelf's card %d has the focus" % at)
		var it: Dictionary = main.run.shop.items[at]
		if Run.isSpawner(it.id) and Run.buyBlock(main.run, at) == "":
			await press("ui_accept"); s = main.screen
			ok(it.sold and main.run.pool.size() == 2, "pad: A on the focused card buys it")
			ok(s._shelf.sel == at and root.gui_get_focus_owner() == s._shelf.tile(at), "pad: the focus stays on the card bought")
		else:
			guard += 1
			await press("ui_right")
			ok(s._shelf.sel != at, "pad: the stick moves along the shelf")
	ok(Run.canStart(main.run), "pad: a spawner was bought")
	await press("tow_alt"); s = main.screen
	ok(int(main.run.shop.rerolls) == 0 and find_button(main.screen, "Free reroll") == null, "pad: Y uses the free reroll")
	ok(root.gui_get_focus_owner() == s._shelf.tile(s._shelf.sel), "pad: the focus goes back to the shelf after the reroll")
	await press("tow_main")
	await frames(2)
	ok(main.screen_name == "map", "pad: Menu begins the run")
	main.focus_default(); await frames(1)
	await press("ui_accept")
	ok(main.screen._sheet != null, "pad: A on a camp scouts it")
	await press("ui_cancel")
	ok(main.screen._sheet == null, "pad: B closes the scouting sheet")
	main.focus_default(); await frames(1)
	await press("ui_accept")
	await press("tow_main")
	await frames(6)
	ok(main.screen_name != "map", "pad: Menu travels (%s)" % main.screen_name)
	await press("tow_settings")
	ok(main.overlays.get_child_count() == 1, "pad: View opens Settings")
	await press("tow_tab_next")
	await press("ui_cancel")
	await frames(2)
	ok(main.overlays.get_child_count() == 0, "pad: B closes Settings")
	await press("ui_cancel")
	ok(main.overlays.get_child_count() == 1 or main.screen_name == "standin", "pad: B on a run screen opens the pause menu")
	if main.overlays.get_child_count():
		await press("ui_cancel")
	gs.pad_mode = false
	main.to_title(); await frames(3)

# ---------- the controller's focus on every screen (critic pass 18) ----------
# a real button press, as a pad sends it
func pad(b: JoyButton) -> void:
	for down in [true, false]:
		var e := InputEventJoypadButton.new()
		e.button_index = b; e.pressed = down
		Input.parse_input_event(e); await frames(2)

func focus() -> Control: return root.gui_get_focus_owner()

# the focus is on something that is there to be pressed
func focused() -> bool:
	return focus() != null and focus().is_visible_in_tree() and not focus().is_queued_for_deletion()

# opens a run screen with a deck of six and crowns to spend, a controller in hand
func pad_screen(name: String) -> Control:
	root.get_node("GameSettings").pad_mode = true
	root.size = Vector2i(1920, 1080)
	if name in ["title", "commander"]:
		main.show_screen("title"); await frames(3)
		if name == "commander": main.show_screen("commander"); await frames(3)
		return main.screen
	main.new_run(0, "ilvane"); await frames(2)
	var run: Dictionary = main.run
	if name != "start_shop":
		run.slots = 4
		for id in ["h_fire", "h_storm", "o_earth", "e_storm", "d_frost"]: Run.addToPool(run, id)
		run.crowns = 300.0; run.shop = null
		run.at = run.map.floors[1][0].id; run.visited = [run.at]
		run.lives = 2
		match name:
			"map": run.phase = "map"
			"offer":
				run.phase = "reward"
				run.offer = {"kind": "win", "buildings": ["e_storm", "d_frost", "h_fire", "u_fire", "u_storm"], "rolls": [[5, 5], [0, 0], [-5, 10], [0, 0], [0, 0]], "skipValue": 15, "canSkip": true, "gained": {"crowns": 25, "relic": null}}
			"prize":
				run.phase = "reward"
				run.offer = {"kind": "win", "dare": "duel", "prize": [run.pool[1].duplicate(), run.pool[2].duplicate()], "buildings": [], "rolls": [], "skipValue": 15, "canSkip": true, "gained": {"crowns": 25, "relic": null}}
			"shop": run.phase = "shop"; run.shop = Run.makeShop(run)
			"anvil": run.phase = "upgrade"
			"smith": run.phase = "event"; run.event = {"kind": "upgrade", "title": "Smith", "text": "", "keys": Run.upgradable(run)}
			"tag": run.phase = "event"; run.event = {"id": "banner", "kind": "retag", "title": "Banner", "text": ""}
			"oath": run.phase = "event"; run.event = {"kind": "bargain", "id": "oath", "title": "Oath"}
			"star": run.phase = "event"; run.event = Run.eventFor(run, {"kind": "star", "title": "Star"})
			"vat", "vat_out":
				run.phase = "event"; run.event = Run.eventFor(run, {"kind": "vat", "title": "Vat"})
				if name == "vat_out": Run.eventChoose(run, {"key": "yes", "keys": run.event.keys.slice(0, 2)})
		main.go(); await frames(3)
	return main.screen

const DPAD := [JOY_BUTTON_DPAD_DOWN, JOY_BUTTON_DPAD_RIGHT, JOY_BUTTON_DPAD_UP, JOY_BUTTON_DPAD_LEFT]

# an overlay keeps the focus to itself, and closing it gives the focus back to what had it
func pad_overlays() -> void:
	var gs: Node = root.get_node("GameSettings")
	for name in ["title", "commander", "start_shop", "map", "offer", "shop", "anvil"]:
		await pad_screen(name)
		await pad(JOY_BUTTON_DPAD_RIGHT)
		var kinds := ["settings", "sheet"] if main.run.is_empty() else ["settings", "sheet", "pause", "pool"]
		for k in kinds:
			var was := focus()
			ok(focused(), "pad: %s has a focus before %s opens" % [name, k])
			match k:
				"settings": main.open_settings()
				"sheet": main.modal("", Control.new())
				"pause": main.open_pause()
				"pool": main.show_pool()
			await frames(3)
			var top: Control = main.top_overlay()
			ok(focused() and top.is_ancestor_of(focus()), "pad: %s over %s has the focus" % [k, name])
			var out := {}
			for i in 28:
				await pad(DPAD[(i / 7) % 4])
				if focus() == null or not top.is_ancestor_of(focus()): out[str(focus())] = i
			ok(out.is_empty(), "pad: the D-pad leaves %s for what is behind it on %s: %s" % [k, name, out])
			top.default_focus().grab_focus(); await frames(1)
			await pad(JOY_BUTTON_B)
			ok(main.overlays.get_child_count() == 0, "pad: B closes %s on %s" % [k, name])
			ok(focus() == was, "pad: closing %s on %s gives the focus back to %s (%s)" % [k, name, was, focus()])
			await pad(JOY_BUTTON_DPAD_DOWN); await pad(JOY_BUTTON_DPAD_UP)
			ok(focused(), "pad: the D-pad goes on after %s on %s" % [k, name])
	# Settings from the pause menu, then closed: still back where it was; and a focus that is lost comes back with the D-pad
	await pad_screen("map")
	var node := focus()
	await pad(JOY_BUTTON_B)
	ok(main.top_overlay() is Control and main.top_overlay().has_method("in_battle"), "pad: B on the map opens the pause menu")
	find_button(main.overlays, "Settings").grab_focus()
	await pad(JOY_BUTTON_A); await frames(2)
	ok(main.top_overlay() != null and main.top_overlay().has_method("handle"), "pad: its Settings button opens Settings")
	await pad(JOY_BUTTON_BACK); await frames(1)
	ok(focus() == node, "pad: and closing them comes back to the stop (%s)" % focus())
	focus().release_focus(); await pad(JOY_BUTTON_DPAD_RIGHT)
	ok(focused(), "pad: the D-pad brings a lost focus back")
	# the Guide's note holds the focus too, but for what it asks you to press
	gs.guide.done = false; gs.guide.seen = ["welcome", "startShop"]; main.instant = false
	main.guide.on_screen("map"); await frames(4)
	var strays := 0
	for i in 12:
		await pad(DPAD[i % 4])
		if focus() == null or not main.guide.is_ancestor_of(focus()): strays += 1
	ok(strays == 0, "pad: the D-pad stays in the Guide's note (%d)" % strays)
	for i in 12:
		if main.guide.chapter.steps[main.guide.step].has("until"): break
		main.guide._next.grab_focus()
		await pad(JOY_BUTTON_A); await frames(2)
	ok(focus() == main.guide._target and focus() in main.screen._buttons.values(), "pad: the glowing stop it asks for takes the focus (%s)" % focus())
	main.guide.skip_all(); await frames(2)
	ok(focused() and main.screen.is_ancestor_of(focus()), "pad: and after the Guide the map has it")
	main.instant = true; gs.guide.done = true
	gs.pad_mode = false
	main.to_title(); await frames(3)

# changing one building's faction or element: A picks the building and the change is made to that one, and the focus stays on
# the faction or element picked
func pad_picks() -> void:
	for name in ["tag", "retune"]:
		var s := await pad_screen("tag" if name == "tag" else "shop")
		if name == "retune":
			s._buy(range(main.run.shop.items.size()).filter(func(i): return main.run.shop.items[i].kind == "retune")[0]); await frames(3)
			s = main.screen
		ok(focus() == s._shelf.tile(0), "pad: %s starts on the first card" % name)
		for i in 2: await pad(JOY_BUTTON_DPAD_RIGHT)
		ok(focus() == s._shelf.tile(2), "pad: the D-pad moves along the cards")
		ok(s.pick.key == s._keys[s._shelf.sel], "pad: %s shows card %d chosen and would change %s" % [name, s._shelf.sel, s.pick.key])
		await pad(JOY_BUTTON_A)
		ok(s._shelf.sel == 2 and s.pick.key == s._keys[2], "pad: A chooses the card (%d, %s)" % [s._shelf.sel, s.pick.key])
		for i in 12:
			if s._side.is_ancestor_of(focus()): break
			await pad(JOY_BUTTON_DPAD_RIGHT)
		ok(s._side.is_ancestor_of(focus()) and s.pick.key == s._keys[2] and s._shelf.sel == 2, "pad: on the way to the elements the choice stays (%s)" % s.pick.key)
		s._side.find_child("Tag_Frost", true, false).grab_focus()
		await pad(JOY_BUTTON_A); await frames(2)
		ok(s.pick.tag == "Frost" and focused() and focus().name == "Tag_Frost", "pad: the focus stays on the element picked (%s)" % focus())
		var k: String = s.pick.key
		if name == "tag":   # as when a co-op view comes in: the pick is still there, and still the card that shows
			main.show_screen("event"); await frames(3); s = main.screen
			ok(s.pick.key == k and s.pick.tag == "Frost" and s._keys[s._shelf.sel] == k, "drawn again in place it keeps the pick (%s, card %d)" % [s.pick, s._shelf.sel])
		var but_spire := func(e): return e.id != "c_spire"   # it follows the elements you have most of
		var before: Array = main.run.pool.filter(but_spire).map(func(e): return "Frost" if e.key == k else e.element)
		await pad(JOY_BUTTON_START); await frames(2)
		ok(main.run.pool.filter(but_spire).map(func(e): return e.element) == before, "pad: Menu changes the one chosen, and no other")
	# the Hollow Star: the card reached is the one it turns; a second press only goes to the button, since it is for good
	var st := await pad_screen("star")
	ok(focus() == st._shelf.tile(0) and not st._ok.disabled, "pad: the star starts on the first card")
	for i in 2: await pad(JOY_BUTTON_DPAD_RIGHT)
	ok(st._shelf.sel == 2, "pad: a card shows as it is reached")
	await pad(JOY_BUTTON_A); await frames(1)
	ok(main.run.phase == "event" and focus() == st._ok and st._shelf.sel == 2, "pad: A goes on to the button (%s)" % focus())
	var tk: String = st._keys[2]
	main.show_screen("event"); await frames(3); st = main.screen   # drawn again in place, as in co-op
	ok(st._keys[st._shelf.sel] == tk and focus() == st._ok, "drawn again in place it keeps the card (%d) and the button (%s)" % [st._shelf.sel, focus()])
	await pad(JOY_BUTTON_A); await frames(2)
	ok(main.run.phase == "map" and main.run.pool.filter(func(e): return e.element == GD.AETHER).map(func(e): return e.key) == [tk], "pad: and that one turns")
	# the Alchemist's Vat: A chooses and lets go again, a third is refused, and what came out waits for one more press
	var vt := await pad_screen("vat")
	ok(focus() == vt._shelf.tile(0) and vt._ok.disabled, "pad: the Vat starts on the first card")
	await pad(JOY_BUTTON_START); await frames(1)
	ok(not main.run.event.has("got"), "pad: nothing goes in before two are chosen")
	await pad(JOY_BUTTON_A); await pad(JOY_BUTTON_DPAD_RIGHT); await pad(JOY_BUTTON_A); await pad(JOY_BUTTON_A)
	ok(vt._sworn == [vt._keys[0]], "pad: A again lets go of it (%s)" % [vt._sworn])
	await pad(JOY_BUTTON_A); await pad(JOY_BUTTON_DPAD_RIGHT); await pad(JOY_BUTTON_A); await frames(1)
	ok(vt._sworn == vt._keys.slice(0, 2) and vt._count.text == "2 / 2" and not vt._ok.disabled, "pad: two and no more (%s)" % [vt._sworn])
	var two: Array = vt._sworn.duplicate()
	main.show_screen("event"); await frames(3); vt = main.screen
	ok(vt._sworn == two and not vt._ok.disabled and focus() == vt._shelf.tile(2), "drawn again in place it keeps them (%s, %s)" % [vt._sworn, focus()])
	var hp: Array = two.map(func(k): return Run.defFor(Run.entry(main.run, k)).unit.hp)
	await pad(JOY_BUTTON_START); await frames(3)
	ok(main.run.event.got == two and range(2).all(func(i): return is_equal_approx(Run.defFor(Run.entry(main.run, two[i])).unit.hp, hp[i] * 0.85)), "pad: Menu puts them in")
	var out: Control = main.screen.find_child("Got", true, false)
	for i in 2:
		var e: Dictionary = Run.entry(main.run, two[i])
		var card: Control = out.get_child(i)
		ok(card.find_child("TraitBadge", true, false) != null and Run.TRAIT(e.trait).text in card.find_child("TraitLine", true, false).get_child(1).text, "its trait, with its badge and its line: " + e.trait)
		ok(card.find_child("ChangeHealth", true, false).get_children().filter(func(c): return c is Label).map(func(l): return l.text) == [main.Kit.CT.hp(hp[i]), "→", main.Kit.CT.hp(hp[i] * 0.85)], "and the health it paid")
	ok(focused() and focus().text == "Continue", "pad: the button has the focus (%s)" % focus())
	await pad(JOY_BUTTON_A); await frames(2)
	ok(main.run.phase == "map" and main.run.event == null, "pad: and on to the map")
	# a ware, then down onto the deck: the sheet is about the card under the focus again
	var s := await pad_screen("shop")
	s.deck.tile(1).grab_focus(); await frames(1)
	s._shelf.tile(2).grab_focus(); await frames(1)
	ok(s._shelf.sel == 2, "pad: a ware shows as it is reached")
	s.deck.tile(1).grab_focus(); await frames(1)
	ok(s._shelf.sel == -1 and s.deck.key() == main.run.pool[1].key, "pad: and the card when the focus comes back to it (%s, %s)" % [s._shelf.sel, s.deck.sel])
	root.get_node("GameSettings").pad_mode = false
	main.to_title(); await frames(3)

# land: the D-pad moves the piece, LB and RB change it, Y turns it, Menu buys it where it lies
func pad_land() -> void:
	var s := await pad_screen("shop")
	main.run.crowns = 200.0
	s._buy(range(main.run.shop.items.size()).filter(func(i): return main.run.shop.items[i].kind == "land")[0]); await frames(3)
	s = main.screen
	ok(main.screen_name == "land" and focus() == s.board, "pad: land starts on the board")
	s._put(Vector2i(2, 2)); var at: Vector2i = s._at
	await pad(JOY_BUTTON_DPAD_DOWN); ok(s._at == at + Vector2i.DOWN and focus() == s.board, "pad: the D-pad moves the piece")
	ok(s._ok.disabled, "on the base itself it can't be bought")
	await pad(JOY_BUTTON_RIGHT_SHOULDER); ok(s._k == 1, "pad: RB takes the next piece")
	await pad(JOY_BUTTON_LEFT_SHOULDER); ok(s._k == 0, "pad: LB the one before")
	while s.Sim.turns(s.piece()) < 2: await pad(JOY_BUTTON_RIGHT_SHOULDER)
	var r: int = s._rot
	await pad(JOY_BUTTON_Y); ok(s._rot != r, "pad: Y turns it")
	s._nearest(Vector2(0, 0)); s._fill()
	var had: int = Run.baseOf(main.run).size()
	await pad(JOY_BUTTON_START); await frames(3)
	ok(Run.baseOf(main.run).size() == had + 4 and main.screen_name == "shop", "pad: Menu buys it")
	root.get_node("GameSettings").pad_mode = false
	main.to_title(); await frames(3)

# B goes back where a button wears its badge, and nowhere gives up what a stop offers
func pad_back() -> void:
	for name in ["title", "commander", "start_shop", "map", "offer", "prize", "shop", "anvil", "smith", "tag", "oath", "star", "vat", "vat_out", "history", "retune", "land"]:
		var s: Control
		if name in ["history", "retune", "land"]:
			s = await pad_screen("title" if name == "history" else "shop")
			if name == "history": main.show_screen("history")
			else: s._buy(range(main.run.shop.items.size()).filter(func(i): return main.run.shop.items[i].kind == name)[0])
			await frames(3)
			s = main.screen
		else: s = await pad_screen(name)
		var badge := s.find_children("PadGlyph", "", true, false).filter(func(g): return g.is_visible_in_tree() and g.get_parent().get_meta("pad") == "back").map(func(g): return g.get_parent().text)
		var phase = main.run.get("phase")
		await pad(JOY_BUTTON_B); await frames(2)
		var paused: bool = main.top_overlay() != null
		ok(main.run.get("phase") == phase, "pad: B on %s gives something up" % name)
		if name == "history": ok(main.screen_name == "title", "pad: B on Run history goes back to the title")
		elif badge.is_empty(): ok(is_instance_valid(s) and paused == s.can_pause(), "pad: B on %s, without a badge, opens the menu or does nothing" % name)
		else: ok(not paused and not is_instance_valid(s), "pad: B on %s does what its badge says (%s)" % [name, badge[0]])
		main.overlays_close_all()
	root.get_node("GameSettings").pad_mode = false
	main.to_title(); await frames(3)

# held, the D-pad and the left stick repeat; a stick that trembles while it is held doesn't step by itself, and a slider keeps
# its own pace
func pad_held() -> void:
	var s := await pad_screen("start_shop")
	for how in ["D-pad", "stick"]:
		s._shelf.tile(0).grab_focus(); await frames(1)
		var seen := [0]
		var count := func(_c): seen[0] += 1
		root.gui_focus_changed.connect(count)
		var ev := func(v: float) -> void:
			var e: InputEvent
			if how == "D-pad": e = InputEventJoypadButton.new(); e.button_index = JOY_BUTTON_DPAD_RIGHT; e.pressed = v > 0
			else: e = InputEventJoypadMotion.new(); e.axis = JOY_AXIS_LEFT_X; e.axis_value = v
			Input.parse_input_event(e)
		ev.call(0.9); await frames(1)
		if how == "stick": for i in 12: ev.call(0.9 - 0.05 * (i % 9)); await frames(1)
		ok(seen[0] == 1, "pad: pushing the %s is one step (%d)" % [how, seen[0]])
		var t := 0.0
		while seen[0] < 5 and t < 8.0: await frames(1); t += root.get_process_delta_time()
		ok(seen[0] == 5 and t > 0.5, "pad: holding the %s repeats, after a moment (%d steps in %.1f s)" % [how, seen[0], t])
		ev.call(0.0); await frames(2)
		var n: int = seen[0]
		await create_timer(0.7).timeout
		ok(seen[0] == n, "pad: letting the %s go stops it" % how)
		root.gui_focus_changed.disconnect(count)
	main.open_settings(); await frames(3)
	var sl: HSlider = main.top_overlay().find_children("*", "HSlider", true, false)[1]
	var vol := sl.value
	sl.value = 20; sl.grab_focus()
	var e := InputEventJoypadButton.new(); e.button_index = JOY_BUTTON_DPAD_RIGHT; e.pressed = true
	Input.parse_input_event(e); await create_timer(1.0).timeout
	e = e.duplicate(); e.pressed = false; Input.parse_input_event(e); await frames(2)
	ok(sl.value > 21 and sl.value < 45, "pad: holding right moves a slider on (%d)" % sl.value)
	sl.value = vol
	main.overlays_close_all()
	root.get_node("GameSettings").pad_mode = false
	main.to_title(); await frames(3)

# in a shop Y rerolls, wherever the focus is
func pad_shop_y() -> void:
	var badges := func() -> Array:
		return main.screen.find_children("PadGlyph", "", true, false).filter(func(g): return g.is_visible_in_tree() and g.get_parent().get_meta("pad") == "alt").map(func(g): return str(g.get_parent().name))
	for name in ["shop", "start_shop"]:
		var s := await pad_screen(name)
		ok(badges.call() == ["Reroll"], "pad: %s opens with Y on the reroll (%s)" % [name, badges.call()])
		Run.addToPool(main.run, "h_fire"); main.go(); await frames(3); s = main.screen
		s.deck.tile(0).grab_focus(); await frames(3)
		ok(badges.call() == ["Reroll"], "pad: and on your deck (%s)" % [badges.call()])
		var was: Array = main.run.shop.items.map(func(x): return x.id)
		await pad(JOY_BUTTON_Y); await frames(2)
		ok(main.run.shop.items.map(func(x): return x.id) != was, "pad: Y rerolls")
	root.get_node("GameSettings").pad_mode = false
	main.to_title(); await frames(3)

# a battle on the real battle screen, fought with the controller alone
func pad_battle() -> void:
	await pad_screen("map")
	main.force_standin = false
	for row in main.run.map.floors:
		for n in row:
			if n.type == "battle" and main.run.phase == "map": main.run.at = n.id; main.run.phase = "loadout"
	main.go(); await frames(4)
	var scr = main.battle_node
	var ctl = scr.ctl
	# the prompts are the controller's from the start, the tooltips' too
	var keyed := func() -> Array:
		var out := []
		for x in scr.hud._cmds:
			if x != null and (x.btn.get_node("Key").text != "" or "color=#ffe08a](" in x.btn.get_meta("tip")): out.append(str(x.btn.name))
		return out
	ok(scr.hud.prompt_lbl.text.contains("D-pad") and keyed.call().is_empty(), "pad: a battle opens with the controller's prompts (%s)" % [keyed.call()])
	ctl.pick_card(ctl.loadout_ids()[1]); await frames(1)
	ok(keyed.call().is_empty(), "pad: no keys while placing (%s)" % [keyed.call()])
	var at: Vector2i = ctl.ok_cells().keys()[0]
	ctl.cell_tap(at.x, at.y); ctl.select_building(ctl.side().placed[0].uid); await frames(1)
	ok(scr.hud.command("Upgrade") != null and keyed.call().is_empty(), "pad: nor on a building (%s)" % [keyed.call()])
	var move := InputEventMouseMotion.new(); move.relative = Vector2(30, 0)
	Input.parse_input_event(move); await frames(2)
	ok("Upgrade" in keyed.call() and scr.hud.prompt_lbl.text == "", "the mouse brings the keys back")
	await pad(JOY_BUTTON_LEFT_STICK); ok(keyed.call().is_empty(), "pad: and the controller takes them away")
	# upgrading it with A: the paths take the button's place at level 3 and the focus goes to them, rich or poor
	for poor in [false, true]:
		var b = ctl.building(ctl.sel_uid)
		b.level = 1; b.path = null; ctl.side().gold = 99990.0; ctl.changed.emit()
		scr.hud.command("Upgrade").grab_focus()
		await pad(JOY_BUTTON_A)
		ok(b.level == 2 and focus() == scr.hud.command("Upgrade"), "pad: A upgrades and stays on Upgrade (%s)" % focus())
		if poor: ctl.side().gold = load("res://godot/sim/sim.gd").upgradeCost(ctl.side(), b)
		await pad(JOY_BUTTON_A); await frames(2)
		ok(b.level == 3 and focused() and focus() == scr.hud.command("PathA"), "pad: at level 3 the focus goes to the paths (%s)" % focus())
		if not poor:
			await pad(JOY_BUTTON_A); await frames(2)
			ok(b.path == "A" and focus() == scr.hud.command("Upgrade"), "pad: and from the path back to Upgrade (%s)" % focus())
	ctl.sell(); await frames(1)
	# after one is placed the next ghost starts beside it where it fits, not in the red on top of it; one that fits stays put
	ctl.side().gold = 99990.0
	scr.board.set_cursor(Vector2i(2, 2))
	for i in 2:
		await pad(JOY_BUTTON_RIGHT_SHOULDER)
		ok(scr.board.ghost_fits, "pad: the ghost starts where building %d fits (%s)" % [i + 1, scr.board.cursor])
		var c0: Vector2i = scr.board.cursor
		await pad(JOY_BUTTON_RIGHT_SHOULDER); await pad(JOY_BUTTON_LEFT_SHOULDER)
		ok(scr.board.cursor == c0, "pad: and going through the cards and back it is where it was (%s, %s)" % [c0, scr.board.cursor])
		await pad(JOY_BUTTON_A)
		ok(ctl.side().placed.size() == i + 1, "pad: A places it")
		ok(scr.board.cursor == c0, "pad: the cursor stays on the building placed")
	for b in ctl.side().placed.duplicate(): ctl.select_building(b.uid); ctl.sell()
	ctl.deselect(); await frames(1)
	# the pause menu keeps the focus to itself, and the board has the D-pad again after it
	scr.board.set_cursor(Vector2i(2, 2))
	main.open_pause(); await frames(3)
	for i in 8:
		await pad(DPAD[i % 2])
		ok(focus() != null and main.top_overlay().is_ancestor_of(focus()), "pad: the pause menu keeps the focus in a battle (%s)" % focus())
	await pad(JOY_BUTTON_B); await pad(JOY_BUTTON_DPAD_RIGHT)
	ok(focus() == null and scr.board.cursor == Vector2i(3, 2), "pad: then the D-pad moves on the board again (%s, %s)" % [focus(), scr.board.cursor])
	# held on the board the D-pad goes on over the tiles; one pull of the trigger, many events, is one speed further
	scr.board.set_cursor(Vector2i(0, 2))
	var hold := InputEventJoypadButton.new(); hold.button_index = JOY_BUTTON_DPAD_RIGHT; hold.pressed = true
	Input.parse_input_event(hold)
	var t0 := Time.get_ticks_msec()
	while scr.board.cursor.x < 4 and Time.get_ticks_msec() - t0 < 8000: await frames(1)
	ok(scr.board.cursor.x == 4, "pad: holding right goes on over the board (%s)" % scr.board.cursor)
	hold = hold.duplicate(); hold.pressed = false; Input.parse_input_event(hold); await frames(1)
	ctl.start_round(); await frames(1); ctl.set_speed(1)
	for v in [0.3, 0.6, 0.8, 0.95, 1.0, 0.7, 0.0]:
		var pull := InputEventJoypadMotion.new(); pull.axis = JOY_AXIS_TRIGGER_RIGHT; pull.axis_value = v
		Input.parse_input_event(pull); await frames(1)
	ok(ctl.speed == 2, "pad: a pull of RT is one speed (%d)" % ctl.speed)
	ctl.set_speed(1)
	# Menu closes the report, as its badge says
	ctl.quit_battle()
	for i in 400:
		if scr.report != null: break
		await frames(1); scr._process(0.1)
	await frames(2)
	var go: Control = scr.report.find_child("Continue", true, false)
	ok(focus() == go and go.has_node("PadGlyph") and go.get_node("PadGlyph").visible, "pad: the report starts on Continue, with Menu's badge")
	main.open_settings(); await frames(2); await pad(JOY_BUTTON_START)
	ok(main.battle_node != null, "pad: not from under Settings")
	await pad(JOY_BUTTON_B); await pad(JOY_BUTTON_START); await frames(3)
	ok(main.battle_node == null and main.screen != null, "pad: Menu continues from the report")
	main.force_standin = not real
	root.get_node("GameSettings").pad_mode = false
	main.to_title(); await frames(3)

func find_button(n: Node, prefix: String) -> Button:
	for c in n.get_children():
		if c is Button and c.text.begins_with(prefix) and c.is_visible_in_tree():
			return c
		var f := find_button(c, prefix)
		if f: return f
	return null

# ---------- the real battle screen ----------
func play_battle(r: int) -> void:
	var scr = main.battle_node
	var ctl = scr.ctl
	var run: Dictionary = main.run
	var lost0 := int(run.battles.lost)
	var won0 := int(run.battles.won)
	var hist0: int = main.chronicle.store.active.battles.size() if main.chronicle.store.active != null else 0
	battles += 1
	ok(main.ui.layer > scr.hud.layer, "the shell's layer is over the battle HUD in battle")
	ok(not main.holder.visible, "the run screens hide in battle")
	var rr := RandomNumberGenerator.new(); rr.seed = 50 + battles
	var rounds := 0
	var quit_now := not did_quit and battles == 2
	while ctl.st.phase != "over" and rounds < 90:   # one played at random can last past round 60
		rounds += 1
		if not did_guide and rounds == 1:
			await guide_check(scr, ctl)
		await build_turn(scr, ctl, rr)
		if quit_now and rounds == 2:
			# the one pause and quit flow: the battle screen's Menu opens the shell's pause menu, Quit battle asks again
			scr.hud.quit_btn.pressed.emit(); await frames(2)
			var pz = main.overlays.get_child(main.overlays.get_child_count() - 1) if main.overlays.get_child_count() else null
			ok(pz != null and pz.has_method("in_battle") and pz.in_battle(), "Menu in battle opens the shell's pause menu")
			var qb := find_button(main.overlays, "Quit battle")
			ok(qb != null, "the pause menu offers Quit battle")
			if qb:
				qb.pressed.emit(); await frames(2)
				var cq: Node = main.top_overlay().find_child("Yes", true, false)
				ok(cq != null, "Quit battle asks again")
				if cq: cq.pressed.emit(); await frames(2)
			ok(ctl.st.phase == "over" and not ctl.won() and ctl.st.get("quit", false), "Quit battle ends the battle as a quit")
			ok(ctl.report().beat_short == "You left the battle", "a quit says so in the few words for the end of a run")
			ok(main.overlays.get_child_count() == 0, "the pause menu closes")
			did_quit = true
			break
		var was: int = ctl.st.round
		scr.hud.start_btn.pressed.emit()
		await frames(1)   # a slow frame plays up to two seconds: units left at a tower can end the battle in it
		ok(ctl.st.phase != "build" or ctl.st.round > was, "Start round starts the round (%s, round %d, %s, %s)" % [ctl.st.phase, ctl.st.round, ctl.held().size(), ctl.hint])
		if battles == 1 and rounds == 1:
			for a in ["lane", "roundTimer", "speed"]: ok(main.guide._present(a), "the Guide finds %s in combat" % a)
		if not did_hold and rounds == 1:
			# the shell's pause menu holds the battle
			ctl.advance(0.5)
			main.open_pause(); await frames(1)
			var t0: float = ctl.st.t
			await frames(5)
			ok(ctl.st.t == t0, "the battle waits while the pause menu is open")
			main.overlays.get_child(0).close(); await frames(2)
			did_hold = true
		var t := 0
		while ctl.st.phase == "combat" and t < 800:
			ctl.advance(0.5)
			t += 1
			if t % 20 == 0: await frames(1)
		await frames(1)
	ok(ctl.st.phase == "over", "the battle ends within 90 rounds (round %d, %s)" % [ctl.st.round, ctl.st.phase])
	var t2 := 0
	while scr.report == null and t2 < 400:
		t2 += 1
		await frames(1)
		scr._process(0.1)
	ok(scr.report != null, "the battle report opens")
	if scr.report == null: return
	await frames(1)
	ok(main.guide._present("reportDamage"), "the Guide finds the report's damage table")
	var cb = scr.report.find_child("Continue", true, false)
	ok(cb != null, "the report has Continue")
	var won: bool = ctl.won()
	var was_quit: bool = ctl.st.get("quit", false)
	for b in Run.Sim.owned(ctl.side()): fought_kills += b.kills
	cb.pressed.emit()
	await frames(3)
	ok(main.battle_node == null, "leaving the report closes the battle screen")
	ok((main.beaten == "") == won, "a lost battle is remembered for the end of a run, a won one isn't: " + main.beaten)
	ok(main.ui.layer == 5 and main.holder.visible, "the run screens come back")
	ok(int(main.run.battles.won) == won0 + (1 if won else 0) and int(main.run.battles.lost) == lost0 + (0 if won else 1), "the run counts the battle")
	var act = main.chronicle.store.active
	var last: Dictionary = {}
	if act != null and act.battles.size() > hist0: last = act.battles[act.battles.size() - 1]
	elif not main.chronicle.store.runs.is_empty(): last = main.chronicle.store.runs[0].battles[-1]
	ok(not last.is_empty() and int(last.rounds) >= 1 and int(last.tower_life_left) >= 0 and last.has("per_building"), "Run history has the battle's summary")
	if was_quit: ok(bool(last.get("quit", false)), "Run history marks the quit")
	elif not last.is_empty() and int(last.kills) == 0 and last.per_building.is_empty(): ok(false, "Run history has per-building numbers")
	print("  battle %d: %s in round %d, kills %d, damage %d, tower life %d%%" % [battles, "quit" if was_quit else ("won" if won else "lost"), int(last.get("rounds", 0)), int(last.get("kills", 0)), int(last.get("damage", 0)), int(last.get("tower_life_left", 0))])

# Wild Lands through the real battle screen: a battle after the mid-run boss has two twists, on its pop-up and under the round
func wild_check() -> void:
	main.new_run(main.progress.last_for("magra")); await frames(2)
	for i in main.run.shop.items.size():
		if Run.buyBlock(main.run, i) == "": Run.shopBuy(main.run, i)
	Run.leave(main.run)
	main.run.slots = 4
	for id in ["h_fire", "h_earth", "e_storm", "o_earth"]: Run.addToPool(main.run, id)
	var mid: int = Run.CFG().floorPlan.find("midboss")
	var stop = null
	for row in main.run.map.floors.slice(mid + 1): for n in row: if stop == null and n.type == "battle": stop = n
	var two: Array = Run.twists(main.run, stop).map(func(t): return "Twist_" + t.id)
	ok(two.size() == 2, "a battle after the mid-run boss has two twists: %s" % [two])
	main.run.at = main.run.map.floors[int(stop.floor) - 1][0].id
	main.run.lives = 3
	main.go(); await frames(2)
	main.screen._scout(stop.id); await frames(2)
	ok(two.all(func(t): return main.screen.find_child(t, true, false) != null), "its pop-up says both")
	main.travel(stop.id); await frames(3)
	ok(main.battle_node != null and two.all(func(t): return main.battle_node.hud.twist_chips.find_child(t, true, false) != null), "and so does the battle")
	ok(main.battle_node.ctl.loadout_ids().size() == main.run.pool.size(), "with every building")
	await play_battle(0)

func build_turn(scr, ctl, rr: RandomNumberGenerator) -> void:
	for b in ctl.side().placed.duplicate():
		ctl.select_building(b.uid)
		var s: Dictionary = ctl.strip()
		if s.pending: ctl.path_button("A" if rr.randf() < 0.5 else "B")
		elif s.at_pick and s.can_upgrade: ctl.path_button("A" if rr.randf() < 0.5 else "B")
		elif s.can_upgrade and rr.randf() < 0.6: ctl.upgrade()
	if rr.randf() < 0.25: ctl.upgrade_mine()
	if rr.randf() < 0.2: ctl.upgrade_tower()
	for k in 4:
		var ids: Array = ctl.loadout_ids()
		if ids.is_empty(): break
		ctl.pick_card(ids[rr.randi() % ids.size()])
		if rr.randf() < 0.3: ctl.turn()
		var cells: Array = ctl.ok_cells().keys()
		if cells.size():
			var c: Vector2i = cells[rr.randi() % cells.size()]
			ctl.cell_tap(c.x, c.y)
	ctl.deselect()
	await frames(1)

# the Guide's battle chapters on the battle screen's anchors: build (with the tap on a tile and on Start round),
# then the combat chapter's anchors
func guide_check(scr, ctl) -> void:
	did_guide = true
	var gs: Node = root.get_node("GameSettings")
	var g = main.guide
	var steps = load("res://godot/ui/core/guide_steps.gd")
	for ch in steps.CHAPTERS:
		if ch.screen in ["build"]:
			for st in ch.steps:
				if st.has("target") and not st.target in ["placed", "startRound", "bonuses"]:   # (the bonuses come with the first building)
					ok(g._present(st.target), "the Guide finds %s on the battle screen" % st.target)
	gs.guide.done = false
	gs.guide.seen = ["welcome", "startShop", "map"]
	main.instant = false
	g.on_screen("build")
	await frames(4)
	ok(g.active() and g.chapter.id == "build", "the Guide's build chapter starts in battle")
	var guard := 0
	var dropped := false
	while g.active() and guard < 30:
		guard += 1
		var st: Dictionary = g.chapter.steps[g.step]
		if st.get("until", "") == "picked":   # nothing is in hand at the start: it waits for you to pick one, and a controller is on the first
			ok(ctl.sel_card == "" and not g._next.visible, "the Guide waits until a building is picked")
			var was: bool = gs.pad_mode
			gs.pad_mode = true; scr.hud.pad_mode = true; main.focus_default(); await frames(1)
			var first: Button = scr.hud.cards[ctl.page_ids()[0]].button
			ok(focus() == first, "pad: the first building has the focus (%s)" % focus())
			await pad(JOY_BUTTON_A); await frames(3)
			ok(ctl.sel_card == ctl.page_ids()[0] and g.chapter.steps[g.step].get("until", "") == "placed", "pad: A picks it, and the Guide goes on to the base")
			ok(scr.board.cursor.x >= 0 and focus() == null, "pad: with the cursor there (%s)" % focus())
			gs.pad_mode = was; scr.hud.pad_mode = was
		elif st.get("until", "") == "placed" and not dropped:
			dropped = true
			ctl.deselect(); await frames(45)
			ok(g.chapter.steps[g.step].get("until", "") == "picked", "put back, the Guide asks for one again")
		elif st.get("until", "") == "placed":
			var cells: Array = ctl.ok_cells().keys()
			if cells.size(): ctl.cell_tap(cells[0].x, cells[0].y)
			await frames(3)
		elif st.get("advance", "") == "tap":
			ok(g._target == scr.hud.start_btn, "the Guide's last build step points at Start round")
			break
		else:
			ok(g._anchor_rect().size != Vector2.ZERO or not st.has("target"), "the Guide frames %s" % st.get("target", "a note"))
			g._next.pressed.emit()
			await frames(2)
	ok(g.active() and g.chapter.steps[g.step].get("target", "") == "startRound", "the Guide reaches Start round")
	g.skip_all()
	main.instant = true
	gs.guide.done = true
