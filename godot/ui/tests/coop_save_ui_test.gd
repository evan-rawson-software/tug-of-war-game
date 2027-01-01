# Saved co-op runs on the game's own screens: this copy is the whole game and the host, its friends are bare sessions over a stand-in for
# Steam (godot/tests/fake_steam.gd). A run is played to a save, left (what the menu says first), found again on the co-op screen, resumed with
# everyone back in their seat, and deleted; saves that can't be opened say why; a guest's game says where the run is.
#   godot --headless --path . -s godot/ui/tests/coop_save_ui_test.gd
# With a display (see shots.gd), -- --shots DIR also draws each screen [--deck: at the Steam Deck's size, --text xlarge].
extends SceneTree

const Fake := preload("res://godot/tests/fake_steam.gd")
const Session := preload("res://godot/net/coop_session.gd")
const Saves := preload("res://godot/net/coop_saves.gd")
const Coop := preload("res://godot/run/coop.gd")
const Run := preload("res://godot/run/run.gd")
const DIR := "user://coop_save_ui_test"

var cloud := Fake.Cloud.new()
var main: Node
var me: Fake.Client
var friends := {}
var svcs := {}
var fails := 0
var checks := 0
var shots := ""

func _init() -> void:
	_go.call_deferred()

func ok(cond: bool, what: String) -> void:
	checks += 1
	if not cond:
		fails += 1
		print("FAIL ", what)

func until(cond: Callable, sec := 8.0) -> bool:
	var end := Time.get_ticks_msec() + int(sec * 1000)
	while not cond.call():
		if Time.get_ticks_msec() > end: return false
		await process_frame
	return true

func shot(name: String) -> void:
	if shots == "": return
	RenderingServer.render_loop_enabled = true   # only for the picture: drawing without a graphics card holds the test up
	for i in 200:
		await process_frame
		if main.pictures.pending() == 0 and i > 4: break
	if name == "1 saved":   # it is gone again by now
		main._coop_saved(); await process_frame; await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(shots.path_join(name + ".png"))
	print("shot ", name)
	RenderingServer.render_loop_enabled = false

func friend(name: String) -> Session:
	if not svcs.has(name):
		var svc: Node = cloud.service(name)
		root.add_child(svc)
		Fake.Cloud.sign_in(svc, cloud.clients.values().filter(func(c): return c.name == name)[0])
		svcs[name] = svc
	if friends.has(name): friends[name].queue_free()
	var s := Session.new()
	s.steam = svcs[name]
	s.identity = {"key": name, "steam": svcs[name].get_player_id()}
	root.add_child(s)
	friends[name] = s
	return s

func find(name: String, under: Node = main.root) -> Control: return under.find_child(name, true, false)
func texts(n: Node = main.root) -> String:
	return " | ".join((n.find_children("*", "Label", true, false) + n.find_children("*", "Button", true, false)).filter(func(l): return l.is_visible_in_tree()).map(func(l): return l.text))
func press(name: String) -> void:
	var b := find(name) as Button
	ok(b != null and not b.disabled, "the button %s is there" % name)
	if b != null: b.pressed.emit()
func saves() -> Saves: return Saves.new(DIR + "/save/coop")

# what the menu says before you leave, for this copy
func leave_text() -> String:
	main.overlays_close_all()
	main.open_pause()
	press("LeaveCoop")
	return texts(main.top_overlay())

func start(names: Array) -> void:
	press("HostSteam")
	ok(await until(func(): return main.coop != null and main.coop.code != ""), "a room opens")
	main.coop.seed_override = 11
	for k in names:
		friend(k).join_steam_lobby(k, main.coop.steam_lobby())
		ok(await until(func(): return main.coop.names.has(k)), k + " is in")
		friends[k].set_lobby_ready(true)
	ok(await until(func(): return main.coop.can_start()), "all ready")
	press("StartRun")
	ok(await until(func(): return main.screen_name == "start_shop"), "the run starts")

# past the starting shops, onto the map
func to_map() -> void:
	var h = main.coop
	for r in h.coop.runs:
		for id in ["h_fire", "o_earth", "d_frost"]: Run.addToPool(r, id)
		Run.leave(r)
	Coop.sync(h.coop, h._stop_done); h._changed()
	ok(await until(func(): return main.screen_name == "map"), "the map shows")

func put(id: String, text: String) -> void:
	var f := FileAccess.open(DIR + "/save/coop/%s.json" % id, FileAccess.WRITE)
	f.store_string(text); f.close()   # closed now: a file only opened in passing stays open, half written, until later

# everybody votes for the same stop
func vote(k := 0) -> void:
	var h = main.coop
	var to: int = Coop.reachable(h.coop)[k]
	ok(Run.isFight(Run.node(h.coop.runs[0], to)), "the first stop is a battle")
	ok(await until(func(): return range(1, h.coop.n).all(func(p): return h.coop.away[p] or friends[h.coop.names[p]].pv == h.pv[p])), "everybody sees the map")   # a tap from before it is refused
	for s in friends.values(): if s.started and not s.over: s.act("vote", [to])
	await until(func(): return h.coop.votes.count(null) <= 1)
	main.travel(to)

# everyone is ready, and the battle screen opens
func fight() -> bool:
	return await until(func():
		for s in friends.values(): if not s.over and not s.view.is_empty() and s.view.coop.phase == "loadout": s.act("ready", [s.view.pool.map(func(e): return e.key)])
		return main.battle_node != null, 20.0)

func out() -> void:
	press("Yes")
	ok(await until(func(): return main.coop == null and main.screen_name == "title"), "back on the title")
	await until(func(): return cloud.lobby_of(me.id) == 0)

func _go() -> void:
	var args := OS.get_cmdline_user_args()
	if "--shots" in args: shots = args[args.find("--shots") + 1]; DirAccess.make_dir_recursive_absolute(shots); RenderingServer.render_loop_enabled = false
	if "--deck" in args: DisplayServer.window_set_size(Vector2i(1280, 800)); await create_timer(0.5).timeout
	var steam: Node = root.get_node("SteamService")
	steam.save_dir = DIR + "/save"; steam.local_dir = DIR + "/steam"
	steam.delete_file("run")
	for x in saves().list(): saves().remove(x.id)
	var gs := root.get_node("GameSettings")
	gs.guide.done = true
	gs.coop.name = "Evan"
	if "--text" in args: gs.access.text = args[args.find("--text") + 1]
	if shots != "": root.scaling_3d_scale = 0.4
	me = cloud.client("Evan")
	Fake.Cloud.sign_in(steam, me)
	main = load("res://godot/ui/main.tscn").instantiate()
	main.force_standin = true
	main.chronicle.path = DIR + "/chronicle.json"
	root.add_child(main)
	main.instant = true   # its _ready asks the command line
	main.run = Run.newRun(3); main.save_run(); main.run = {}   # a run of your own is saved too
	var own: String = steam.load_file("run")

	main.show_screen("coop", {}, true)
	await process_frame
	ok(find("Saved") == null and find("Resume") == null, "nothing saved, nothing shown")
	await start(["Sam", "Ana"])
	ok("Nothing is saved yet" in leave_text(), "before the first save the menu says so: " + texts(main.top_overlay()))
	ok(find("Yes").text == "End the run", "and what it does")
	main.overlays_close_all()
	await to_map()
	ok(find("SavedNote") != null, "a word says it is saved")
	await shot("1 saved")
	ok(saves().list().size() == 1, "and it is")
	var t := leave_text()
	ok(t.contains("so everyone leaves. The run is saved. |") and find("Yes").text == "Leave", "on the map: " + t)
	await shot("2 leaving")
	main.overlays_close_all()
	await vote()
	ok(await until(func(): return main.coop.coop.phase in ["loadout", "battle"]), "to a battle")
	ok("You'll resume at the start of this battle." in leave_text(), "in a battle: " + texts(main.top_overlay()))
	main.overlays_close_all()
	ok(await until(func():
		for s in friends.values(): if s.view.coop.phase == "loadout": s.act("ready", [s.view.pool.map(func(e): return e.key)])
		return main.screen_name == "standin"), "the battle opens")
	ok("You'll resume at the start of this battle." in leave_text(), "in the fight: " + texts(main.top_overlay()))
	main.overlays_close_all()
	main.finish_standin(true)
	ok(await until(func(): return main.screen_name == "offer"), "its rewards")
	ok("at your last rewards" in leave_text(), "at the rewards: " + texts(main.top_overlay()))
	main.overlays_close_all()
	friends.Ana.leave()
	ok(await until(func(): return find("HoldTitle") != null and find("HoldTitle").text == "Ana left") and find("HoldContinue").text == "Continue (0/2)", "one of two friends left: the game waits: " + texts(main.top_overlay()))
	press("HoldContinue")
	ok(await until(func(): return find("HoldContinue").text == "Continue (1/2)") and not main.coop.coop.away[2], "until both agree")
	friends.Sam.agree(true)
	ok(await until(func(): return main.coop.coop.away[2] and find("HoldTitle") == null) and "The AI is playing for Ana." in texts(), "they do: " + texts())
	friends.Sam.leave()
	ok(await until(func(): return find("HoldTitle") != null and find("HoldContinue").text == "Continue (0/1)"), "alone now")
	press("HoldContinue")
	ok(await until(func(): return find("HoldTitle") == null and main.coop.coop.away == [false, true, true]), "going on alone")
	ok("at your last rewards" in leave_text(), "what the game picked for them isn't saved")
	await out()
	ok(friends.values().all(func(s): return s.over), "everyone is out")
	ok(steam.load_file("run") == own, "your own run is untouched")
	ok(find("CoopButton") != null, "the title")

	# another day, a second run with one friend, then a third: each is a save of its own, the newest on top
	for team in [["Sam"], ["Ana", "Lee", "Sam"]]:
		main.show_screen("coop", {}, true)
		await process_frame
		friends = {}
		await start(team)
		await to_map()
		leave_text(); await out()
	main.show_screen("coop", {}, true)
	await process_frame
	ok(saves().list().size() == 3, "three saves: %d" % saves().list().size())
	var ids: Array = saves().list().map(func(x): return x.id)
	ok("Floor 0 of 13" in texts(find("Saved")) and "Saved runs (3)" in texts(find("Saved")), "the newest is on top: " + texts(find("Saved")))
	for x in main.toast_box.get_children(): x.queue_free()   # the notices of the runs just played
	await shot("3 co-op screen")
	press("AllSaves")
	await process_frame
	var list: Control = main.top_overlay()
	ok(list.find_children("Resume", "Button", true, false).size() == 3 and "Floor 1 of 13" in texts(list), "all of them in the list: " + texts(list))
	await shot("4 saved runs")

	# deleting asks first
	var d: Button = list.find_children("Delete", "Button", true, false)[1]
	var gone: String = ids[1]
	d.pressed.emit()
	ok(saves().list().size() == 3 and main.top_overlay() != list, "deleting asks first: " + texts(main.top_overlay()))
	await shot("4b delete")
	press("Yes")
	await process_frame
	ok(saves().list().size() == 2 and not saves().has(gone), "then it goes, and only that one")

	# the first run, resumed
	main.show_screen("coop", {}, true)
	await process_frame
	press("AllSaves")
	await process_frame
	main.top_overlay().find_children("Resume", "Button", true, false).back().pressed.emit()
	ok(await until(func(): return main.coop != null and main.coop.code != ""), "a room for it opens")
	friends = {}
	ok(find("StartRun") == null and find("ContinueWithout").text == "Continue without them (0/1)" and "If you continue, the AI plays for them." in texts(find("Progress")), "it waits for both: " + texts(main.screen))
	ok(find("Leaders") == null and "Floor 1 of 13" in texts(find("Progress")), "how far it got, and no commander to pick")
	friend("Ana").join_steam_lobby("Ana", main.coop.steam_lobby())
	ok(await until(func(): return find("ContinueWithout").text == "Continue without Sam (0/2)") and "If you continue, the AI plays for Sam." in texts(find("Progress")), "then for one: " + texts(main.screen))
	press("ContinueWithout")
	ok(await until(func(): return find("ContinueWithout").text == "Wait") and not main.coop.started, "one agrees")
	press("ContinueWithout")
	ok(await until(func(): return find("ContinueWithout").text == "Continue without Sam (0/2)"), "and would rather wait")
	friends.Ana.set_lobby_ready(true)
	ok(texts(find("Players")).count("Waiting") == 1 and not "Open" in texts(find("Players")), "whose seat waits: " + texts(find("Players")))
	friend("Kim")
	friend("Lee")
	await shot("5 waiting for a friend")
	main.screen._invite()
	ok(await until(func(): return find("Invite%d" % svcs.Sam.get_player_id()) != null), "friends can be invited")
	var rows: Array = main.top_overlay().find_children("Invite*", "Button", true, false)
	ok(rows.size() == 3 and rows[0].name == "Invite%d" % svcs.Sam.get_player_id(), "the one it waits for comes first: %s" % [rows.map(func(x): return x.name)])
	main.overlays_close_all()
	var no := [""]
	friends.Kim.failed.connect(func(w): no[0] = w)
	friends.Kim.join_steam_lobby("Kim", main.coop.steam_lobby())
	ok(await until(func(): return no[0] != "") and no[0] == "That saved run is only for Evan, Sam and Ana.", "nobody else gets in: " + no[0])
	friends.erase("Kim"); friends.erase("Lee")
	friend("Sam").join_steam_lobby("Sam", main.coop.steam_lobby())
	ok(await until(func(): return main.coop.names == ["Evan", "Sam", "Ana"] and find("StartRun") != null and find("StartRun").text == "Waiting for ready"), "everyone is back")
	friends.Sam.set_lobby_ready(true)
	ok(await until(func(): return find("StartRun") != null and not find("StartRun").disabled) and find("StartRun").text == "Resume run", "and ready")
	await shot("6 everyone is back")
	press("StartRun")
	ok(await until(func(): return main.screen_name == "offer" and friends.Sam.view.get("phase") == "reward"), "at the rewards it was left at (%s)" % main.screen_name)
	ok(main.run.coop.names == ["Evan", "Sam", "Ana"] and main.run.battles.won == 1 and main.run.visited.size() == 1, "the same run")
	await shot("7 resumed")

	# into the next battle, out of it by the menu, and back: the same battle, not the map (Evan, 2026-12-25: "Yes, same fight")
	main.force_standin = false   # on the real battle screen
	var h = main.coop
	var near := func(): return Coop.reachable(h.coop).filter(func(i): return Run.isFight(Run.node(h.coop.runs[0], i)))
	while true:   # past the stops that lie before it
		for r in h.coop.runs: r.phase = "map"; r.offer = null; r.shop = null; r.event = null
		Coop.sync(h.coop, h._stop_done); h._changed()
		if near.call().size(): break
		Coop.travel(h.coop, Coop.reachable(h.coop)[0])
	ok(await until(func(): return main.screen_name == "map"), "on to the map")
	var floors: String = "Floor %d of 13" % (h.coop.visited.size() + 1)
	ok(not "Battle restarts" in texts(), "nothing about a battle there")
	await preload("res://godot/tests/test.gd").by_the_clock(1.1)   # the list goes by the second a run was saved in
	await vote(Coop.reachable(h.coop).find(near.call()[0]))
	ok(await fight(), "the battle opens")
	var foe: String = Run.node(main.run, main.run.at).enemy.name
	ok("You'll resume at the start of this battle." in leave_text(), "in the fight: " + texts(main.top_overlay()))
	await shot("9 leaving a battle")
	await out()
	main.show_screen("coop", {}, true)
	await process_frame
	ok(floors in texts(find("Saved")) and "Battle restarts" in texts(find("Saved")), "the co-op screen says so: " + texts(find("Saved")))
	find("Saved").find_children("Resume", "Button", true, false)[0].pressed.emit()
	ok(await until(func(): return main.coop != null and main.coop.code != ""), "its room opens")
	friends = {}
	for k in ["Sam", "Ana"]:
		friend(k).join_steam_lobby(k, main.coop.steam_lobby())
		ok(await until(func(): return main.coop.room.here.count(true) == friends.size() + 1), k + " is back")
		friends[k].set_lobby_ready(true)
	ok(await until(func(): return find("StartRun") != null and not find("StartRun").disabled) and "Battle restarts" in texts(find("Progress")), "and the room: " + texts(find("Progress")))
	ok(friends.Sam.room.saved.get("fight", false), "the friends' too")
	await shot("10 the battle restarts")
	press("StartRun")
	ok(await fight() and main.run.coop.phase == "battle" and Run.node(main.run, main.run.at).enemy.name == foe and main.battle_node.ctl.st.round == 1, "straight into that battle, from its start (%s)" % main.screen_name)
	await shot("11 back in the battle")
	main.force_standin = true
	main.coop_leave()
	await until(func(): return main.coop == null and cloud.lobby_of(me.id) == 0)

	# saves that can't be opened
	var good := FileAccess.get_file_as_string(DIR + "/save/coop/%s.json" % ids[0])
	put("zz", "half a fi")
	put("zy", good.replace("\"format\":1", "\"format\":5"))
	main.show_screen("coop", {}, true)
	await process_frame
	press("AllSaves")
	await process_frame
	ok("This save is damaged." in texts(main.top_overlay()) and "newer version" in texts(main.top_overlay()) and main.top_overlay().find_children("Resume", "Button", true, false).size() == 2, "saves that can't be opened say why: " + texts(main.top_overlay()))
	await shot("8 broken saves")
	main.overlays_close_all()
	main.screen._resume("zz")
	ok(main.coop == null and find("Error").text == "This save is damaged.", "and open no room")

	# as a guest: where the run is
	var sam := friend("Sam")
	sam.saves = Saves.new(DIR + "/sam")
	sam.host_steam("Sam")
	await until(func(): return sam.code != "")
	main.show_screen("coop", {"steam_lobby": sam.steam_lobby()}, true)
	ok(await until(func(): return sam.names.size() == 2), "in a friend's room")
	main.coop.set_lobby_ready(true)
	ok(await until(sam.can_start) and sam.start_run(), "their run starts")
	ok(await until(func(): return main.screen_name == "start_shop"), "here too")
	ok("You can rejoin at any time." in leave_text(), "nothing saved yet: " + texts(main.top_overlay()))
	for r in sam.coop.runs: Run.addToPool(r, "h_fire"); Run.leave(r)
	Coop.sync(sam.coop, sam._stop_done); sam._changed()
	ok(await until(func(): return main.screen_name == "map"), "the map")
	ok("You can rejoin at any time." in leave_text(), "saved: " + texts(main.top_overlay()))
	main.overlays_close_all()
	sam.leave()
	ok(await until(func(): return main.screen_name == "title") and "The run is saved on Sam's computer." in texts(), "the host goes: " + texts())
	ok(saves().list().size() == 4 and steam.load_file("run") == own, "and this computer's saves are as they were")
	print("co-op save UI test: %d checks, %s" % [checks, "all pass" if fails == 0 else "%d failed" % fails])
	quit(1 if fails else 0)
