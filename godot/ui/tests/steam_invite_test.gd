# Co-op through Steam with a stand-in for it (godot/tests/fake_steam.gd) and no overlay, as in a copy started from a zip:
# this copy is the whole game, its friends are bare sessions. Inviting from the room and joining from the game's own
# notice, a friend's room on the co-op screen, codes for friends-only and public rooms, a stranger, invites that come
# in a battle, in a run and in a room of your own, "Join game" in Steam's friends list, and a run begun over it.
#   godot --headless --path . -s godot/ui/tests/steam_invite_test.gd
# Steam itself isn't tested: that takes two computers signed in to Steam.
extends SceneTree

const Fake := preload("res://godot/tests/fake_steam.gd")
const Session := preload("res://godot/net/coop_session.gd")
const Run := preload("res://godot/run/run.gd")

class Battle extends Node:   # stands in for the battle screen
	var hud = null

var cloud := Fake.Cloud.new()
var main: Node
var me: Fake.Client
var fails := 0
var checks := 0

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

# a friend with the game open: a session of their own over their own Steam
func friend(name: String) -> Session:
	var svc: Node = cloud.service(name)
	svc.name = "Steam" + name
	root.add_child(svc)
	# entering the tree looks for the real Steam: sign in again
	Fake.Cloud.sign_in(svc, cloud.clients.values().filter(func(c): return c.name == name)[0])
	var s := Session.new()
	s.name = name
	s.steam = svc
	root.add_child(s)
	return s

func api(s: Session) -> Fake.Client: return s.steam.api()

func find(name: String) -> Control: return main.root.find_child(name, true, false)
func texts(n: Node = main.root) -> String:
	return " | ".join((n.find_children("*", "Label", true, false) + n.find_children("*", "Button", true, false)).filter(func(l): return l.is_visible_in_tree()).map(func(l): return l.text))
func in_room(n: int) -> bool: return main.coop != null and main.coop.names.size() == n

func out() -> void:
	if main.coop != null: main.coop_leave()
	await until(func(): return main.coop == null and cloud.lobby_of(me.id) == 0)
	main.show_screen("title", {}, true)
	await process_frame

func _go() -> void:
	var steam: Node = root.get_node("SteamService")
	steam.save_dir = "user://steam_invite_test/save"; steam.local_dir = "user://steam_invite_test/steam"
	steam.delete_file("run")
	root.get_node("GameSettings").guide.done = true
	root.get_node("GameSettings").coop.name = "Evan"
	me = cloud.client("Evan")
	Fake.Cloud.sign_in(steam, me)
	main = load("res://godot/ui/main.tscn").instantiate()
	main.instant = true
	main.force_standin = true
	main.chronicle.path = "user://steam_invite_test/chronicle.json"
	root.add_child(main)
	main.show_screen("title", {}, true)
	var sam := friend("Sam")
	api(sam).lobby_invite.connect(func(_who, lobby, _game): sam.join_steam_lobby("Sam", lobby))   # Sam presses Join at once

	# inviting from the room, with no overlay
	main.show_screen("coop", {}, true)
	find("HostSteam").pressed.emit()
	ok(await until(func(): return main.coop != null and main.coop.code.length() == 4), "a friends room opens")
	api(sam).app = 0
	main.screen._invite()
	await process_frame
	ok("Share the room code: " + main.coop.code in texts(), "with nobody in the game the list says to share the code: " + texts())
	api(sam).app = 480
	var row := "Invite%d" % api(sam).id
	ok(await until(func(): return find(row) != null), "a friend who opens the game shows up in the open list")
	me.refuse_invites = true
	find(row).pressed.emit()
	ok("Share the room code instead" in texts(), "an invite Steam refuses is said")
	me.refuse_invites = false
	find(row).pressed.emit()
	ok(find(row).text == "Invite again", "the button shows the invite went")
	ok(await until(func(): return in_room(2)), "the invited friend is in the room: %s" % [main.coop.names])
	ok(await until(func(): return find(row) == null), "a friend in the room is no longer in the list")
	ok(me.overlay_calls == 0, "nothing asks for the overlay")
	main.overlays_close_all()
	# a run begins over it, and the room is shut to others
	sam.set_lobby_ready(true)
	ok(await until(func(): return main.coop.can_start()), "the friend gets ready")
	find("StartRun").pressed.emit()
	ok(await until(func(): return main.screen_name == "start_shop" and not sam.view.is_empty()), "the run starts on both copies")
	var lobby: int = main.coop.steam_lobby()
	ok(cloud.lobbies[lobby].data.tow_open == "0" and not cloud.lobbies[lobby].joinable, "the room is shut")
	var ada := friend("Ada")
	ada.host_steam("Ada", false)
	await until(func(): return ada.code != "")
	ada.steam_invite(me.id)
	for i in 5: await process_frame
	ok(find("JoinInvite") == null and main.coop != null, "an invite doesn't disturb a co-op run")
	await out()
	sam.leave()

	# the notice in the game: on the title
	ada.steam_invite(me.id)
	ok(await until(func(): return find("JoinInvite") != null), "an invite shows in the game")
	ok("Ada invites you to co-op" in texts(), "it says who from: " + texts())
	find("JoinInvite").pressed.emit()
	ok(await until(func(): return in_room(2) and ada.names.size() == 2), "Join goes into the friend's room")
	ok(find("JoinInvite") == null, "the notice is gone")
	await out()
	ok(await until(func(): return ada.names.size() == 1), "leaving frees the seat")

	# declined, it stays away
	ada.steam_invite(me.id)
	await until(func(): return find("JoinInvite") != null)
	main.top_overlay().close()
	await process_frame
	main.show_screen("history", {}, true); main.show_screen("title", {}, true)
	for i in 5: await process_frame
	ok(find("JoinInvite") == null and main.coop == null, "a declined invite stays away")

	# in a run of your own: the run is saved, and a change of screen doesn't lose the notice
	main.run = Run.newRun(7)
	main.show_screen("map", {}, true)
	ada.steam_invite(me.id)
	await until(func(): return find("JoinInvite") != null)
	main.show_screen("map", {}, true)
	ok(await until(func(): return find("JoinInvite") != null and not find("JoinInvite").is_queued_for_deletion()), "the notice comes back on the next screen")
	ok("Your run is saved." in texts(), "it says the run is kept")
	# in a battle it waits for the end
	main.overlays_close_all()
	main.battle_node = Battle.new()
	ada.steam_invite(me.id)
	for i in 5: await process_frame
	ok(find("JoinInvite") == null and "after this battle" in texts(), "in a battle only a line says so")
	me.join_requested.emit(ada.steam_lobby(), api(ada).id)
	ok(main.coop == null, "accepting in Steam doesn't break off a battle")
	main.battle_node.free(); main.battle_node = null
	main.show_screen("map", {}, true)
	ok(await until(func(): return find("JoinInvite") != null), "the notice shows after the battle")
	find("JoinInvite").pressed.emit()
	ok(await until(func(): return in_room(2)), "and joins")
	await out()
	ok(not main.saved_summary().is_empty(), "the run is still there")

	# both opened a room, then one accepts the other's invite
	main.show_screen("coop", {}, true)
	find("HostSteam").pressed.emit()
	await until(func(): return main.coop != null and main.coop.code != "")
	ada.steam_invite(me.id)
	await until(func(): return find("JoinInvite") != null)
	find("JoinInvite").pressed.emit()
	ok(await until(func(): return in_room(2) and not main.coop.is_host), "from a room of your own into the friend's")
	ok(cloud.lobbies.size() == 1, "your own room is gone (%d rooms)" % cloud.lobbies.size())
	await out()

	# "Join game" in Steam's friends list
	me.join_game_requested.emit(api(ada).id, api(ada).rich.connect)
	ok(await until(func(): return in_room(2)), "Join game in Steam's friends list joins")
	await out()

	# the friend's room on the co-op screen, before and after its run starts
	main.show_screen("coop", {}, true)
	var jf := "JoinFriend%d" % ada.steam_lobby()
	ok(await until(func(): return find(jf) != null and find(jf).text == "Join Ada"), "a friend's room shows on the co-op screen: " + texts())
	find(jf).pressed.emit()
	ok(await until(func(): return in_room(2)), "its button joins")
	await out()
	ada.transport.lock()
	main.show_screen("coop", {}, true)
	await until(func(): return main.screen._friends._open.has(ada.steam_lobby()))
	ok(find(jf) == null, "a room whose run has started doesn't show")
	ada.leave()

	# codes: a friends room, which Steam's search never lists, a public one, a stranger's, a wrong one
	for public in [false, true]:
		var bo := friend("Bo%s" % public)
		bo.host_steam("Bo", public)
		await until(func(): return bo.code != "")
		main.show_screen("coop", {}, true)
		find("CodeField").text = bo.code
		find("JoinSteam").pressed.emit()
		ok(await until(func(): return in_room(2)), "the code of a %s room joins: %s" % ["public" if public else "friends", texts()])
		await out()
		if not public:
			cloud.strangers.append([me.id, api(bo).id])
			main.show_screen("coop", {}, true)
			find("CodeField").text = bo.code
			find("JoinSteam").pressed.emit()
			ok(await until(func(): return main.coop == null) and "host's Steam friends" in texts(), "a stranger's friends room says why: " + texts())
			ok(find("JoinFriend%d" % bo.steam_lobby()) == null, "and isn't listed")
	print("steam invite test: %d checks, %s" % [checks, "all pass" if fails == 0 else "%d failures" % fails])
	quit(1 if fails else 0)
