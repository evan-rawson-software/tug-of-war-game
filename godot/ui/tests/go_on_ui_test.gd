# Continue in Endless on the end screen of a won run (Evan, 2026-12-31: "Once a run is won, allow them to continue the run in endless mode"):
# alone, through the title and a closed game, past the last boss's prize to Loop 2 and to the end of the run; and in co-op as the host and as
# a guest, where everyone still here has to want it: a friend who leaves, one who loses the connection, one who would rather play again, the
# host leaving, and the same choice on another day. The rules are in godot/tests/go_on_test.gd.
#   godot --headless --path . -s godot/ui/tests/go_on_ui_test.gd
extends "res://godot/ui/tests/play_again_test.gd"

const WarMap := preload("res://godot/ui/core/war_map.gd")

func parts() -> Array: return [_solo, _solo_new_run, _team_host, _team_guest, _leaves, _drops, _again_ends_it, _host_leaves, _another_day]

func button(name: String) -> Button: return find(name) as Button
func saves() -> Saves: return Saves.new(steam.save_dir + "/coop")
func solo_saved() -> Dictionary:
	var d = JSON.parse_string(steam.load_file("run"))
	return d if d is Dictionary else {}

# a solo run at its last boss, and he falls
func win(tier := 0) -> Dictionary:
	main.force_standin = true
	main.begin("odrane", tier)
	await frames()
	var r: Dictionary = main.run
	for id in ["h_fire", "o_earth", "e_storm"]: Run.addToPool(r, id)
	r.relics = ["r_humans", "r_lone"]; r.shop = null; r.lives = 2; r.battles = {"won": 7, "lost": 1}
	r.visited = r.map.floors.slice(0, -1).map(func(row): return row[0].id); r.at = r.visited[-1]; r.phase = "map"
	main.show_screen("map", {}, true)
	main.travel(r.map.floors[-1][0].id)
	ok(await until(func(): return main.screen_name == "standin" and not main.busy), "the last boss")
	main.finish_standin(true)
	ok(await until(func(): return main.screen_name == "end" and not main.busy), "falls")
	await frames()
	ok(Node.get_orphan_node_ids().map(func(i): return instance_from_id(i)).all(func(n): return not (n is HBoxContainer) or n.get_parent() != null or n.get_theme_constant("separation") != 24), "the end screen leaves no row without a place")
	return main.run

# his prize: a boon, a relic and a building, and then the map
func prize() -> void:
	ok(await until(func(): return main.screen_name == "offer" and not main.busy), "the last boss's prize (on %s)" % main.screen_name)
	ok("Boss defeated" in texts() and "Take 1 boon" in texts(), "starts with a boon: %s" % texts(main.screen))
	for i in 3:
		var was := str(main.run.offer)
		main.screen._take_index(0)
		ok(await until(func(): return str(main.run.offer) != was and not main.busy), "taken: %d" % i)
		await until(func(): return false, 0.4)   # by the clock: a press so soon after the last would be a double click
	ok(await until(func(): return main.screen_name == "map" and not main.busy), "then the map (on %s)" % main.screen_name)

func title() -> void:
	main.to_title()
	ok(await until(func(): return main.screen_name == "title" and not main.busy), "the title")
	await frames()

# and nothing of it is left for the next part
func close(all: Array) -> void:
	await super(all)
	for x in saves().list(): saves().remove(x.id)

func banner() -> Control:
	for c in main.overlays.get_children(): if c.name.begins_with("LoopBanner") and not c.is_queued_for_deletion(): return c
	return null

func _solo() -> void:
	at = "alone"
	var was_won := int(main.chronicle.store.totals.runs_won)
	main.progress.by.odrane.open = 2
	var r: Dictionary = await win(2)
	ok(main.progress.open_for("odrane") == 3 and int(main.chronicle.store.totals.runs_won) == was_won + 1 and "Unlocked for" in texts(), "the win counts at once, and opens the next tier")
	ok(button("GoOn") != null and button("GoOn").text == "Continue in Endless" and "New run" in texts(main.screen) and "Main menu" in texts(main.screen), "the end screen offers it: %s" % texts(main.screen))
	main.kbd_mode = true; main.focus_default()
	ok(button("GoOn").has_focus(), "the keyboard and a controller start on it")
	ok(solo_saved().get("result") == "won", "the run stays saved")
	# to the title, and the game closed in between
	await title()
	main.chronicle.load_store()
	ok("Continue run" in texts() and "Run won: 2 of 3 lives" in texts(), "the title knows it: %s" % texts(main.screen))
	main.continue_run()
	ok(await until(func(): return main.screen_name == "end") and button("GoOn") != null and "Run won" in texts(), "Continue leads back to the choice")
	ok(int(main.chronicle.store.totals.runs_won) == was_won + 1 and main.chronicle.store.runs[0].result == "won" and not "Unlocked" in texts(), "and nothing counts twice")
	r = main.run
	var deck: int = r.pool.size()
	button("GoOn").pressed.emit(); await frames()
	await prize()
	ok(Run.loopOf(main.run) == 2 and main.run.pool.size() == deck + 1 and main.run.relics.size() == 3 and int(main.run.lives) == 2 and Run.tierOf(main.run) == 2, "with everything it had")
	ok(banner() != null and "Loop 2" in texts(banner()) and Run.loopRule(main.run).name in texts(banner()), "Loop 2, and its rule: %s" % [texts(banner()) if banner() else "none"])
	if banner(): banner().close(); await frames()
	var marks: Array = main.hud._tier.get_children().filter(func(c): return not c.is_queued_for_deletion())
	ok(marks.size() == 3 and "Enemies: +20% damage" in marks[1].tooltip_text and not "Enemies:" in marks[2].tooltip_text, "the top bar: the tier's rules with its stronger enemies, then the loop's: %s" % [marks.map(func(m): return m.tooltip_text)])
	ok("Floor 13" in texts(main.hud), "and the floor")
	await title()
	ok("Endless run: floor 13, 2 of 3 lives" in texts(), "saved like any Endless run: %s" % texts(main.screen))
	main.continue_run()
	ok(await until(func(): return main.screen_name == "map" and not main.busy), "and goes on on the map")
	await frames()
	# and lost in the end
	main.run.lives = 1
	main.travel(Run.reachable(main.run)[0])
	ok(await until(func(): return main.screen_name == "standin" and not main.busy), "the next battle")
	main.finish_standin(false)
	ok(await until(func(): return main.screen_name == "end" and not main.busy), "is lost")
	await frames()
	ok("Floor 14" in texts() and "New best!" in texts() and "Run won" in texts(find("Line")) and button("GoOn") == null, "the end screen: how far, and that it was won: %s" % texts(main.screen))
	ok(int(main.chronicle.store.totals.runs_won) == was_won + 1 and int(main.chronicle.store.totals.runs_lost) == 0 and main.progress.open_for("odrane") == 3 and main.progress.best_floor("odrane") == 14, "the win and its tier stay, and the floor is the best")
	ok(steam.load_file("run") == "", "no save is left")
	main.show_screen("history", {}, true); await frames()
	ok("Won" in texts(main.screen) and "Floor 14" in texts(main.screen) and main.chronicle.store.runs.size() == 1, "Run history: one run, won, floor 14: %s" % texts(main.screen).substr(0, 200))
	await title()

func _solo_new_run() -> void:
	at = "alone, another run instead"
	await win()
	main.start_new(); await frames()
	ok(main.screen_name == "end" and "You won't be able to continue this run in Endless. The win still counts." in texts(asks()), "it asks first: %s" % texts(asks()))
	await answer("No")
	ok(asks() == null and main.screen_name == "end" and not main.saved_summary().is_empty(), "No leaves everything as it was")
	main.start_new(); await frames()
	await answer("Yes")
	ok(await until(func(): return main.screen_name == "commander"), "Yes: who leads the next one")
	main.begin("magra", 0); await frames()
	ok(solo_saved().get("result") == null and solo_saved().get("commander") == "magra" and main.chronicle.store.runs[0].result == "won", "a new run ends the old one, which stays won")
	await title()
	steam.save_file("run", SAVED)
	main.run = {}

# the box that asks, or null
func asks() -> Control:
	return main.top_overlay()
func answer(name: String) -> void:
	var from := Time.get_ticks_msec()
	await until(func(): return Time.get_ticks_msec() - from > 300)   # it doesn't take the second press of a double one
	asks().find_child(name, true, false).pressed.emit(); await frames()

# a friend says whether they want to go on, once they have what the host last showed: until then the host takes a guest's word for an old one
func want(s: Session, on: bool, all: Array) -> void:
	var host: Array = all.filter(func(x): return x.is_host)
	await until(func(): return s.is_host or host.is_empty() or s._pend == 0 and s.pv == host[0].get("pv")[s.view.coop.me])
	s.go_on(on)

# everyone on the end screen wants to
func all_go(all: Array) -> void:
	for s in all: await want(s, true, all)
	ok(await until(func(): return all.all(func(s): return s.view.coop.phase == "prep")), "once everyone wants to, it goes on: %s" % [all.map(func(s): return s.view.coop.phase)])
	ok(all.all(func(s): return Run.endless(s.view) and s.view.result == null and s.view.phase == "reward" and s.view.offer.boons.size() == 3), "with a prize for everyone")
# the team takes what it won, and meets on the next map
func to_loop_2(all: Array) -> void:
	for s in all:
		for a in [["pick", ["boon", 0]], ["pick", ["relic", 0]], ["skip", []]]:
			var n := str(s.view.offer)
			s._pend = 0
			s.act(a[0], a[1])
			ok(await until(func(): return str(s.view.offer) != n), "%s takes the %s" % [s.name, a])
	ok(await until(func(): return all.all(func(s): return s.view.coop.phase == "vote" and Run.loopOf(s.view) == 2)), "Loop 2 for everyone")

func stops_of(run: Dictionary) -> Dictionary:
	var m := WarMap.new()
	m.setup({"run": run, "floors": run.map.floors, "at": run.at, "reach": [], "visited": run.visited, "sel": null})
	var out: Dictionary = m._pos.duplicate()
	m.free()
	return out

func _team_host() -> void:
	for n in [2, 3]:
		at = "host of %d" % n
		var all: Array = await team(n, 0)
		var h: Session = all[0]
		await finish(h, true)
		ok(button("GoOn") != null and button("GoOn").text == "Continue in Endless" and button("PlayAgain").text == "Play again", "both are offered: %s" % texts(main.screen))
		ok(saves().list().size() == 1 and saves().list()[0].head.won and h.would_resume() == "here", "and the run is kept")
		await want(all[1], true, all)
		ok(await until(func(): return button("GoOn").text == "Continue in Endless (1/%d)" % n), "a friend's word is counted: %s" % button("GoOn").text)
		ok(find("Player1").find_child("Again", true, false) != null and main.screen.find_children("Again", "Control", true, false).size() == 1, "with a tick by their name")
		await want(all[1], false, all)
		ok(await until(func(): return button("GoOn").text == "Continue in Endless"), "and can be taken back")
		button("GoOn").pressed.emit()
		ok(await until(func(): return button("GoOn").text == "Continue in Endless (1/%d)" % n) and h.view.coop.more[0], "this player's own")
		button("GoOn").pressed.emit()
		ok(await until(func(): return not h.view.coop.more[0]), "too")
		button("GoOn").pressed.emit()
		for s in all.slice(1): await want(s, true, all)
		ok(await until(func(): return main.screen_name == "offer" and not main.busy), "everyone wants to: on to the prize")
		ok(h.saved_at == [13, "prep"] and saves().list().size() == 1 and saves().list()[0].head.endless and not saves().list()[0].head.won, "saved at once, as an Endless run: %s" % [h.saved_at])
		await to_loop_2(all)
		ok(await until(func(): return main.screen_name == "map" and banner() != null), "and the map, with its banner")
		banner().close()
		await frames()
		var x: float = main.screen._map.stop_pos(int(Run.reachable(main.run)[0])).x - main.screen._view
		ok(x > 0 and x < main.screen.size.x, "it opens on the first stop, though this player waited for the others on the old map: %d of %d" % [x, main.screen.size.x])
		ok(all.all(func(s): return stops_of(s.view) == stops_of(h.view)), "and every player's road winds the same way")
		ok(h.coop.lives == 1 and h.coop.battles == {"won": 7, "lost": 1} and main.progress.best_floor(n) == 13, "the same lives and battles, and the team's best floor")
		ok(not h.room.endless, "a next room is for a normal run, as this one was")
		await close(all)

func _team_guest() -> void:
	at = "guest"
	var all: Array = await team(3, 1)
	await finish(all[0], true)
	ok(button("GoOn") != null and GameSettings_last(), "a guest has it too")
	button("GoOn").pressed.emit()
	ok(await until(func(): return button("GoOn").text == "Continue in Endless (1/3)"), "and says so to the others")
	ok(all[0].coop.more == [false, true, false], "the host has heard")
	await want(all[0], true, all); await want(all[2], true, all)
	ok(await until(func(): return main.screen_name == "offer" and not main.busy), "on to the prize")
	await to_loop_2(all)
	ok(await until(func(): return main.screen_name == "map"), "and the map")
	await close(all)

func GameSettings_last() -> bool: return root.get_node("GameSettings").coop.has("last")

# one would rather stop, and leaves: the others are asked again, and the AI plays for them
func _leaves() -> void:
	at = "one leaves"
	var all: Array = await team(3, 0)
	var h: Session = all[0]
	await finish(h, true)
	button("GoOn").pressed.emit(); await want(all[1], true, all)
	ok(await until(func(): return button("GoOn").text == "Continue in Endless (2/3)"), "two want to")
	all[2].leave(); all.remove_at(2)
	ok(await until(func(): return button("GoOn") != null and button("GoOn").text == "Continue in Endless" and find("Player2").modulate.a < 1.0), "the third leaves, and it waits for their word again: %s" % button("GoOn").text)
	ok(h.coop.phase == "over", "nothing goes on by itself")
	button("GoOn").pressed.emit(); await want(all[1], true, all)
	ok(await until(func(): return main.screen_name == "offer"), "then the two go on")
	ok(h.coop.away == [false, false, true] and h.coop.runs[2].phase == "map" and not h.held(), "the AI plays for the third")
	await to_loop_2(all)
	await close(all)

# the connection breaks on the end screen: they can come back to the same choice
func _drops() -> void:
	at = "one drops out"
	var all: Array = await team(2, 0)
	var h: Session = all[0]
	await finish(h, true)
	all[1].room.transport.close()   # gone without a word
	all[1].queue_free(); all.remove_at(1)
	ok(await until(func(): return h.coop.away[1], 30.0) and find("Player1").modulate.a < 1.0 and button("GoOn") != null, "a friend is gone")
	var back := session(NAMES[1])
	back.join_enet(NAMES[1], "127.0.0.1:%d" % port)
	ok(await until(func(): return not back.view.is_empty() and not h.coop.away[1]), "and comes back in")
	ok(back.view.coop.phase == "over" and back.can_go_on() and back.me == 1 and await until(func(): return find("Player1").modulate.a == 1.0), "to the same choice")
	all.append(back)
	await all_go(all)
	await to_loop_2(all)
	await close(all)
	# this copy is the one that loses the host
	all = await team(2, 1)
	await finish(all[0], true)
	main.coop._on_closed("Lost the connection to the host.")
	ok(main._rejoin.size() > 0 and main._rejoin.saved, "this copy tries to get back in")
	ok(await until(func(): return main.screen_name == "end" and button("GoOn") != null and main.coop != null and main.coop.can_go_on(), 30.0), "and is on the end screen again (on %s)" % main.screen_name)
	all[1] = main.coop
	button("GoOn").pressed.emit(); await want(all[0], true, all)
	ok(await until(func(): return main.screen_name == "offer"), "where it can still go on")
	await close(all)

# Play again: this run is over for everyone
func _again_ends_it() -> void:
	at = "one plays again"
	for first in [0, 1]:
		var all: Array = await team(2, 0)
		var h: Session = all[0]
		await finish(h, true)
		all[1 - first].go_on(true)
		ok(await until(func(): return h.coop.more.count(true) == 1), "one wants to go on")
		if first == 0:
			button("PlayAgain").pressed.emit(); await frames()
			ok(main.screen_name == "end" and h.can_go_on() and asks() != null and "Your team won't be able to continue this run in Endless." in texts(asks()), "it asks first")
			await answer("Yes")
		else: all[1].play_again()
		if first == 1:
			ok(await until(func(): return button("GoOn") != null and button("GoOn").disabled and button("PlayAgain").text == "Play again (1/2)") and main.screen.find_children("Again", "Control", true, false).size() == 1, "the other plays again, and going on is grey: %s" % texts(main.screen))
			ok(not h.can_go_on() and not h.act("goOn", [true]) and h.coop.phase == "over", "nor possible")
			button("PlayAgain").pressed.emit()
			ok(asks() == null, "nothing is left to ask about")
			ok(await until(func(): return main.screen_name == "coop"), "back in the room (on %s)" % main.screen_name)
		else:
			ok(await until(func(): return not all[1].can_go_on()), "the host plays again, and it is no longer offered")
			all[1].go_on(true); all[1].act("goOn", [true])
			all[1].play_again()
		ok(saves().list().is_empty() and h.save_id == "", "the won run's save is gone")
		ok(await until(func(): return h.names.size() == 2 and h.room.back.count(true) == 2), "both are in the room")
		await begin(all)
		ok(not Run.endless(h.coop) and h.coop.visited.is_empty(), "for a new run")
		await close(all)

func _host_leaves() -> void:
	at = "the host leaves"
	var all: Array = await team(2, 1)
	await finish(all[0], true)
	all[0].leave()
	ok(await until(func(): return main.coop == null), "the room is gone")
	await frames()
	ok(main.screen_name == "end" and "Run won" in texts() and button("GoOn") == null and "Main menu" in texts(main.screen), "the end screen stays, without it: %s" % texts(main.screen))
	ok("saved on Ash's computer" in toasts(), "and says where the run is: %s" % toasts())
	await title()
	await close(all)

# the host keeps the won run, and the team goes on another day
func _another_day() -> void:
	at = "another day"
	var all: Array = await team(2, 0)
	await finish(all[0], true)
	await super.close(all)
	ok(saves().list().size() == 1, "one saved run")
	var id: String = saves().list()[0].id
	main.show_screen("coop", {}, true); await frames()
	ok("Won" in texts(main.screen) and "Floor 13 of 13" in texts(main.screen) and find("Resume") != null, "the list says it is won: %s" % texts(main.screen))
	port += 1
	var h: Session = main.coop_open()
	ok(h.host_saved("Ash", id, port) == Saves.OK, "it opens")
	main.show_screen("coop", {}, true)
	var bryn := session("Bryn")
	bryn.join_enet("Bryn", "127.0.0.1:%d" % port)
	ok(await until(func(): return h.room.here == [true, true] and bryn.room.saved.get("won", false)), "with its friend, who sees it too")
	ok("Won" in texts(find("Progress")), "the room says so")
	bryn.set_lobby_ready(true)
	ok(await until(h.can_start) and h.start_run(), "everyone is there")
	ok(await until(func(): return main.screen_name == "end" and button("GoOn") != null and bryn.can_go_on()), "on the same choice (on %s)" % main.screen_name)
	await all_go([h, bryn])
	ok(await until(func(): return main.screen_name == "offer"), "and on")
	await to_loop_2([h, bryn])
	await close([h, bryn])
