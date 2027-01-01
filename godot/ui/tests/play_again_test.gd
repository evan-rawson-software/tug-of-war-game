# Play again in co-op (Evan, 2026-12-24: "Yes, add the button") and the line when a teammate leaves ("Yes, tell players"): this copy
# is the whole game, its teammates are bare sessions, over localhost and over a stand-in for Steam (godot/tests/fake_steam.gd).
# Teams of two, three and four finish a run and start another: who presses first, who has left, a new friend in the free seat, the host
# leaving, and nothing of the old run in the new one. Whole runs one after the other are in coop_ui_test.gd and coop_net_test.gd.
#   godot --headless --path . -s godot/ui/tests/play_again_test.gd
# Steam itself isn't tested: that takes two computers signed in to Steam.
extends SceneTree

const Fake := preload("res://godot/tests/fake_steam.gd")
const Session := preload("res://godot/net/coop_session.gd")
const Coop := preload("res://godot/run/coop.gd")
const Run := preload("res://godot/run/run.gd")
const Saves := preload("res://godot/net/coop_saves.gd")
const NAMES := ["Ash", "Bryn", "Cato", "Dara"]
const SAVED := "{\"mine\":1}"

var cloud := Fake.Cloud.new()
var main: Node
var steam: Node
var port := 0
var at := ""
var fails := 0
var checks := 0
var catch := Catch.new()

class Catch extends Logger:
	var errors := []
	func _log_error(_function: String, file: String, line: int, code: String, rationale: String, _editor_notify: bool, error_type: int, _script_backtraces: Array) -> void:
		if error_type == ERROR_TYPE_SCRIPT: errors.append("%s:%d %s %s" % [file, line, code, rationale])

func _init() -> void:
	OS.add_logger(catch)
	_go.call_deferred()

func ok(cond: bool, what: String) -> void:
	checks += 1
	if not cond:
		fails += 1
		print("FAIL %s: %s" % [at, what])

func until(cond: Callable, sec := 10.0) -> bool:
	var end := Time.get_ticks_msec() + int(sec * 1000)
	while not cond.call():
		if Time.get_ticks_msec() > end: return false
		await process_frame
	return true

func frames(n := 3) -> void:
	for i in n: await process_frame

func find(name: String) -> Control: return main.root.find_child(name, true, false)
func texts(n: Node = main.root) -> String:
	return " | ".join((n.find_children("*", "Label", true, false) + n.find_children("*", "Button", true, false)).filter(func(l): return l.is_visible_in_tree()).map(func(l): return l.text))
func toasts() -> String: return texts(main.toast_box)

func session(name: String) -> Session:
	var s := Session.new()
	s.name = name
	root.add_child(s)
	return s

# a team of n in one room, this copy as player `me`; everyone ready and the run begun
func team(n: int, me: int) -> Array:
	port += 1
	var all := []
	for p in n: all.append(main.coop_open() if p == me else session(NAMES[p]))
	all[0].host_enet(NAMES[0], port)
	if me == 0: main.show_screen("coop", {}, true)
	for p in range(1, n):   # one after the other, so everyone has the seat of their name
		all[p].join_enet(NAMES[p], "127.0.0.1:%d" % port)
		if p == me: main.show_screen("coop", {}, true)
		ok(await until(func(): return all[0].names.size() == p + 1 and all[p].names.size() == p + 1), "%s gets in" % NAMES[p])
		all[p].lead(["", "ilvane", "odrane", "hadrum"][p])
	await begin(all)
	return all

func begin(all: Array) -> void:
	for s in all.slice(1): s.set_lobby_ready(true)
	ok(await until(all[0].can_start), "everyone gets ready (%s, %s)" % [all[0].names, all[0].lobby_ready])
	all[0].start_run()
	ok(await until(func(): return main.screen_name == "start_shop" and not main.busy and all.all(func(s): return s.started and s.view.phase == "start-shop")), "the run starts for everyone (on %s)" % main.screen_name)

# the host's run comes to its last battle and it is settled. Everyone has things from the way there
func finish(h: Session, won: bool) -> void:
	var c: Dictionary = h.coop
	for r in c.runs:
		r.phase = "map"; r.shop = null; r.relics = ["r_humans", "r_lone"]; r.crowns = 77.0
		for id in ["h_fire", "o_earth", "e_storm"]: Run.addToPool(r, id)
	c.at = c.map.floors[-1][0].id; c.visited = c.map.floors.map(func(row): return row[0].id)
	c.tower = {"hp": 400.0, "dmg": 20.0, "bought": 2}
	c.lives = 1; c.battle = 7; c.battles = {"won": 6, "lost": 1}; c.phase = "battle"
	Coop.link(c)
	h.vote_speed(4)
	h.settle_battle(won)
	ok(await until(func(): return main.screen_name == "end" and not main.busy), "the end screen shows (on %s)" % main.screen_name)
	await until(func(): return root.get_children().all(func(s): return not s is Session or s.over or s.view.is_empty() or s.view.coop.phase == "over"))   # nobody can press Play again before they have heard of it
	await frames()

# somebody has gone: the ones who are here agree to go on without them
func agree(all: Array) -> void:
	ok(await until(func(): return all.all(func(s): return s.held())), "everyone waits")
	for s in all: s.agree(true)
	ok(await until(func(): return all.all(func(s): return not s.held())), "until all agree")
	await frames()

# nothing of the last run is in this one
func fresh(all: Array, old: Dictionary) -> void:
	var h: Session = all[0]
	var c: Dictionary = h.coop
	ok(c.n == all.size() and h.names.size() == c.n, "everyone is in the new run")
	ok(int(c.seed) != int(old.seed), "the map is a new one")
	ok(c.at == null and c.visited.is_empty() and int(c.lives) == int(Run.CFG().lives) and c.battle == 0 and c.battles == {"won": 0, "lost": 0} and c.tower == {"hp": 0.0, "dmg": 0.0, "bought": 0}, "map, lives and tower start over")
	ok(c.votes.count(null) == c.n and c.ready.count(null) == c.n and c.away.count(false) == c.n and c.result == null and c.roll == null, "no votes, nobody away")
	for i in c.n:
		var r: Dictionary = c.runs[i]
		ok(r.relics.is_empty() and r.pool.size() == 1 and int(r.crowns) == int(Run.commander(r).crowns), "player %d starts with their commander's building and crowns only" % i)
	for i in all.size():
		var s: Session = all[i]
		ok(s.me == i and int(s.view.coop.me) == i and s.view.coop.names == c.names, "%s has their seat (%d)" % [s.name, s.me])
		ok(s.my_speed() == 1 and s.team_speed == 1 and s.battle.is_empty() and s.desyncs == 0 and s.after_run().back.count(true) == 0, "and starts at x1")
	ok(main.beaten == "" and main._coop_battle_info.is_empty() and main._rolled == 0 and main.sel_node == null, "this copy has nothing left over")

func close(all: Array) -> void:
	for i in range(all.size() - 1, -1, -1):
		if all[i] != null and is_instance_valid(all[i]) and all[i] != main.coop: all[i].leave()
	if main.coop != null: main.coop_leave()
	await create_timer(0.5).timeout
	for s in all: if s != null and is_instance_valid(s) and not s.is_queued_for_deletion(): s.queue_free()
	main.overlays_close_all()
	for t in main.toast_box.get_children(): t.queue_free()
	main.show_screen("title", {}, true)
	await frames()
	ok(main.run.is_empty() and main.coop == null, "back on the title")
	ok(steam.load_file("run") == SAVED, "the solo run saved before is still there")

func parts() -> Array: return [_host.bind(2), _host.bind(3), _host.bind(4), _guest, _host_goes, _left_in_run, _left_in_battle, _over_steam, _saved_run]

func _go() -> void:
	port = 24000 + OS.get_process_id() % 100 * 20
	steam = root.get_node("SteamService")
	steam.save_dir = "user://play_again_test/save"; steam.local_dir = "user://play_again_test/steam"
	steam.save_file("run", SAVED)
	root.get_node("GameSettings").guide.done = true
	root.get_node("GameSettings").coop.name = "Ash"
	main = load("res://godot/ui/main.tscn").instantiate()
	main.chronicle.path = "user://play_again_test/chronicle.json"
	root.add_child(main)
	main.show_screen("title", {}, true)
	for part in parts():
		await part.call()
	ok(catch.errors.is_empty(), "script errors: %s" % [catch.errors.slice(0, 5)])
	print(get_script().resource_path.get_file() + ": %d checks, %d failed" % [checks, fails])
	quit(1 if fails else 0)

# this copy hosts
func _host(n: int) -> void:
	at = "host of %d" % n
	var all: Array = await team(n, 0)
	var h: Session = all[0]
	if n == 4:   # one leaves on the way, and the seats after theirs move up in the next room
		all[1].leave(); all.remove_at(1)
		await agree(all)
		ok(h.coop.away[1], "one leaves on the way")
	var old: Dictionary = h.coop
	await finish(h, n != 3)
	var b := func() -> Button: return find("PlayAgain")
	ok(b.call() != null and b.call().text == "Play again" and "Close the room" in texts(), "the end screen offers both (%s)" % texts(main.screen))
	main.kbd_mode = true; main.focus_default()
	ok((find("GoOn") if n != 3 else b.call()).has_focus(), "the keyboard and a controller start on Play again, or after a win on Continue in Endless (go_on_ui_test.gd)")
	# a guest is first
	all[1].play_again()
	ok(await until(func(): return b.call().text == "Play again (1/%d)" % all.size()), "a guest's press is counted (%s)" % b.call().text)
	ok(n == 3 or find("GoOn").disabled, "and ends the run for good")
	var mark := find("Player%d" % (2 if n == 4 else 1))
	ok(mark.find_child("Again", true, false) != null and main.screen.find_children("Again", "Control", true, false).size() == 1, "and stands by their name")
	ok(main.screen_name == "end" and b.call().has_focus() and h.started, "nobody is pulled out of the end screen")
	ok(await until(func(): return all[1].names.size() == all.size()), "the guest waits in the room: %s" % [all[1].names])
	ok(all[1].names == old.names.filter(func(x): return n != 4 or x != "Bryn") and not all[1].started, "with everyone still here")
	ok(not all[1].lobby_ready[1] and all[1].room.back == all.map(func(s): return s == all[1]), "nobody counts as ready")
	ok(all[1].lobby_leaders[1] == ("odrane" if n == 4 else "ilvane"), "their commander is still picked")
	all[1].set_lobby_ready(true)
	ok(await until(func(): return h.lobby_ready[1]), "they may get ready at once")
	if n == 3:   # one goes home from the end screen
		all[2].leave(); all.remove_at(2)
		ok(await until(func(): return b.call().text == "Play again (1/2)" and find("Player2").modulate.a < 1.0), "who leaves is dim and no longer counted (%s)" % b.call().text)
	elif n == 4:   # one is still looking at their end screen: the start waits for them
		pass
	main.screen.on_main()   # Enter, or the controller's button
	ok(await until(func(): return main.screen_name == "coop" and find("StartRun") != null), "Play again goes to the room")
	ok(find("LeadMagra") != null and find("Players") != null and h.code in texts(), "where commanders are picked, under the same code")
	ok(not h.started and main.run.is_empty() and not main.hud.visible and not main.team_strip.visible, "the run is gone")
	if n == 4:
		ok(not h.can_start() and find("StartRun").disabled, "the start waits for the one still on the end screen")
		ok(all[2].started and all[2].view.coop.phase == "over" and all[2].me == 3, "who keeps their run and their number there")
		all[2].play_again()
		ok(await until(func(): return all[2].me == 2 and all[2].names.size() == 3), "until they come too, in their new seat")
	if n > 2:   # the free seat is anyone's who has the code
		var eve := session("Eve")
		eve.join_enet("Eve", "127.0.0.1:%d" % port)
		ok(await until(func(): return h.names.size() == all.size() + 1), "a friend can take a free seat")
		all.append(eve)
	h.lead("hadrum")
	await begin(all)
	fresh(all, old)
	ok(h.coop.runs[0].commander == "hadrum", "with the commander picked for it")
	# and again
	old = h.coop
	await finish(h, false)
	ok((find("PlayAgain") as Button).text == "Play again" and all[1].after_run().back.count(true) == 0, "the second end starts its count over")
	main.coop_again(); main.coop_again()
	for s in all.slice(1): s.play_again()
	ok(await until(func(): return h.names.size() == all.size() and h.room.back.count(true) == all.size()), "everyone is back for a third")
	await begin(all)
	fresh(all, old)
	await close(all)

# this copy is a guest, and first in the room
func _guest() -> void:
	at = "guest"
	var all: Array = await team(3, 1)
	var old: Dictionary = all[0].coop
	await finish(all[0], true)
	ok("Leave the room" in texts(), "a guest leaves, the room stays")
	all[2].play_again()
	ok(await until(func(): return find("PlayAgain").text == "Play again (1/3)"), "another guest's press reaches this one")
	find("PlayAgain").pressed.emit()
	ok(await until(func(): return main.screen_name == "coop" and find("ReadyButton") != null), "Play again goes to the room")
	ok("Waiting for Ash to start" in texts() and texts(find("Players")).count("Not ready") == 3, "the host isn't back yet: %s" % texts(find("Players")))
	# a last word of the old run changes nothing here
	main.coop._on_message(0, {"t": "view", "v": Coop.view(old, 1), "pv": 9}); main.coop._on_message(0, {"t": "speeds", "votes": [4, 4, 4], "on": 4})
	ok(main.screen_name == "coop" and not main.coop.started and main.run.is_empty() and main.coop.team_speed == 1, "news of the old run is ignored")
	all[0].play_again()
	ok(await until(func(): return texts(find("Players")).count("Not ready") == 2), "now the host is")
	await begin(all)
	fresh(all, old)
	await close(all)

# the host closes the room, or drops out, before and after Play again
func _host_goes() -> void:
	at = "the host leaves"
	var all: Array = await team(2, 1)
	await finish(all[0], false)
	all[0].leave()
	ok(await until(func(): return main.coop == null), "the room is gone")
	ok(main.screen_name == "end" and "Run lost" in texts() and "Main menu" in texts(main.screen) and find("PlayAgain") == null, "the end screen stays, with the way out (%s)" % texts(main.screen))
	ok("Ash closed the room." in toasts() and find("Player0").modulate.a < 1.0 and find("Player1").modulate.a == 1.0, "and says who left (%s)" % toasts())
	main.to_title(); await frames()
	await close(all)
	all = await team(2, 1)
	await finish(all[0], true)
	main.coop_again()
	ok(await until(func(): return find("ReadyButton") != null), "back in the room")
	all[0].leave()
	ok(await until(func(): return main.coop == null and main.screen_name == "coop" and find("HostIp") != null), "without the host: hosting and joining")
	ok("The host closed the room." in texts(), "and why")
	await close(all)
	all = await team(2, 1)
	all[0].leave()
	ok(await until(func(): return main.screen_name == "title"), "in a run it ends the run")
	ok("Ash closed the room. The run is over." in toasts(), "and says so (%s)" % toasts())
	await close(all)

# the line between battles, for a guest who hears it from the host
func _left_in_run() -> void:
	at = "left between battles"
	var all: Array = await team(3, 1)
	all[2].leave(); all.remove_at(2)
	await agree(all)
	ok(await until(func(): return toasts() != ""), "a line comes")
	ok(toasts() == "The AI is playing for Cato.", "with their name (%s)" % toasts())
	ok(all[0].coop.runs[2].phase == "map" and main.screen_name == "start_shop", "it is true: they have been moved on, and nobody else")
	all[0]._changed(); await create_timer(0.3).timeout
	ok(main.toast_box.get_child_count() == 1, "it comes once")
	await close(all)

# the line in a battle: while building, and in the fight; for the host and for a guest
func _left_in_battle() -> void:
	for me in [0, 1]:
		at = "left in a battle, " + ["host", "guest"][me]
		var all: Array = await team(4, me)
		var h: Session = all[0]
		h.paced = false
		for r in h.coop.runs:
			for id in ["h_fire", "o_earth", "e_storm"]: Run.addToPool(r, id)
			r.phase = "map"; r.shop = null
		h.coop.at = null
		Coop.travel(h.coop, h.coop.map.floors[0][0].id)
		h.coop.ready = h.coop.runs.map(func(r): return r.pool.map(func(e): return e.key))
		Coop.sync(h.coop); h._changed()
		ok(await until(func(): return main.battle_node != null), "the battle opens")
		await create_timer(2.5).timeout   # the round's banner is over
		var hud = main.battle_node.hud
		var ctl = main.battle_node.ctl
		all[3].leave(); all.remove_at(3)
		await agree(all)
		ok(await until(func(): return hud.news.get_child_count() == 1), "a line comes while building")
		ok(texts(hud.news) == "The AI is playing for Dara." and toasts() == "", "with their name (%s)" % texts(hud.news))
		await frames()
		var free: Array = [hud.tower_you, hud.tower_foe, hud.root.get_node("RoundPlaque"), hud.gold_panel, hud.partners, hud.bonuses, hud.twist_chips]
		for x in free: ok(not x.is_visible_in_tree() or x.size.y < 4 or not hud.news.get_global_rect().grow(-1).intersects(x.get_global_rect().grow(-1)), "clear of %s" % x.name)
		ok(hud.news.get_global_rect().end.y < root.get_visible_rect().size.y * 0.2, "and of the field (%s)" % hud.news.get_global_rect())
		if me == 0:   # the round starts without them, and their base is built
			for s in all.slice(1, 3): h._ready_list(1)[s.me] = true
			ctl.start_round()
			ok(await until(func(): return ctl.st.phase == "combat"), "the round doesn't wait for them")
			ok(ctl.st.sides[6].placed.size() > 0, "and their base is played")
			await create_timer(2.5).timeout
			all[2].leave(); all.remove_at(2)
			await agree(all)
			ok(await until(func(): return "The AI is playing for Cato." in texts(hud.news)), "a line comes in the fight")
			ok(await until(func(): return hud.news.get_child_count() == 0, 12.0), "and goes by itself")
			await until(func(): return main.battle_node.ctl.st.phase == "over", 0.1)
		await close(all)

# the same over Steam: the lobby opens again too, and its code works
func _over_steam() -> void:
	at = "Steam"
	var me := cloud.client("Ash")
	Fake.Cloud.sign_in(steam, me)
	var sam := _friend("Sam"); var ada := _friend("Ada")
	var h: Session = main.coop_open()
	h.host_steam("Ash", true)
	main.show_screen("coop", {}, true)
	ok(await until(func(): return h.code.length() == 4), "a room opens")
	var code := h.code
	sam.join_steam_code("Sam", code)
	ok(await until(func(): return h.names.size() == 2), "a friend is in")
	var all := [h, sam]
	await begin(all)
	var lobby: Dictionary = cloud.lobbies[h.steam_lobby()]
	ok(not lobby.joinable and lobby.data.tow_open == "0", "a run shuts the lobby")
	var old: Dictionary = h.coop
	await finish(h, true)
	ok(not lobby.joinable, "it stays shut until someone plays again")
	sam.play_again()
	ok(await until(func(): return find("PlayAgain").text == "Play again (1/2)"), "the friend is first")
	ok(lobby.joinable and lobby.data.tow_open == "1" and cloud.lobbies.size() == 1, "the same lobby is open again")
	main.coop_again()
	ok(await until(func(): return find("StartRun") != null) and h.code == code, "the same code")
	ada.join_steam_code("Ada", code)
	ok(await until(func(): return h.names == ["Ash", "Sam", "Ada"]), "works for another friend: %s" % [h.names])
	all.append(ada)
	await begin(all)
	fresh(all, old)
	ok(not lobby.joinable, "and the second run shuts it too")
	await close(all)
	steam._steam = null; steam._online = false

# a run that was saved and resumed: the next one is a new run, open to anyone, with a save of its own
func _saved_run() -> void:
	at = "saved"
	var saves := Saves.new(steam.save_dir + "/coop")
	for x in saves.list(): saves.remove(x.id)
	var all: Array = await team(2, 0)
	await _to_map(all[0])
	ok(saves.list().size() == 1, "the run is saved: %d" % saves.list().size())
	var id: String = saves.list()[0].id
	all[1].leave(); all.remove_at(1)
	await agree(all)
	ok(await until(func(): return "The AI is playing for Bryn." in toasts()), "a line comes")
	await close(all)
	port += 1
	var h: Session = main.coop_open()
	ok(h.host_saved("Ash", id, port) == Saves.OK, "it opens again")
	main.show_screen("coop", {}, true)
	var bryn := session("Bryn")
	bryn.join_enet("Bryn", "127.0.0.1:%d" % port)
	ok(await until(func(): return h.room.here == [true, true]), "with its friend")
	bryn.set_lobby_ready(true)
	ok(await until(h.can_start) and h.start_run(), "it goes on")
	ok(await until(func(): return main.screen_name == "map" and not main.busy), "on the map")
	var old: Dictionary = h.coop
	await finish(h, false)
	ok(saves.list().is_empty(), "over, it leaves no save")
	bryn.play_again()
	ok(await until(func(): return find("PlayAgain").text == "Play again (1/2)"), "the friend is first")
	main.coop_again()
	ok(await until(func(): return find("StartRun") != null) and h.room.saved.is_empty() and h.my_leader == old.runs[0].commander, "the room is one for a new run, the same commander picked")
	var eve := session("Eve")
	eve.join_enet("Eve", "127.0.0.1:%d" % port)
	ok(await until(func(): return h.names == ["Ash", "Bryn", "Eve"]), "and open to others: %s" % [h.names])
	all = [h, bryn, eve]
	await begin(all)
	fresh(all, old)
	ok(all.all(func(s): return s.would_resume() == ""), "nothing of it is saved yet")
	await _to_map(h)
	ok(saves.list().size() == 1 and saves.list()[0].id != id and saves.list()[0].head.players.size() == 3, "its first save is a new one, for this team")
	ok(await until(func(): return eve.would_resume() == "here"), "and everyone knows")
	bryn.leave(); all.erase(bryn)
	await agree(all)
	ok(h.coop.away[1], "one of two leaving is only that")
	h = null
	await close(all)
	for x in saves.list(): saves.remove(x.id)

func _to_map(h: Session) -> void:
	for r in h.coop.runs:
		for id in ["h_fire", "o_earth", "d_frost"]: Run.addToPool(r, id)
		Run.leave(r)
	Coop.sync(h.coop, h._stop_done); h._changed()
	ok(await until(func(): return main.screen_name == "map" and not main.busy), "the map shows")

func _friend(name: String) -> Session:
	var svc: Node = cloud.service(name)
	svc.name = "Steam" + name
	root.add_child(svc)
	Fake.Cloud.sign_in(svc, cloud.clients.values().filter(func(c): return c.name == name)[0])   # entering the tree looks for the real Steam
	var s := session(name)
	s.steam = svc
	return s
