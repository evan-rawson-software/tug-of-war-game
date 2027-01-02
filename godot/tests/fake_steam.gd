# A stand-in for Steam, for tests without a Steam client: a Cloud that several players' copies share, and one Client for
# each, with the calls and signals of the GodotSteam singleton that co-op uses, their arguments and answers as in
# GodotSteam 4.23.2 and the rules as Valve's pages give them: the lobby search never lists friends-only lobbies, a lobby's
# data is known only after requestLobbyData or joining, answers come later through run_callbacks, and messages from
# someone new wait until the session is accepted. There is no overlay. It says nothing about how Steam itself behaves.
#   var cloud := Fake.Cloud.new();  var svc := cloud.service("Ash")   (a SteamService that is online as Ash)
extends RefCounted

const Service := preload("res://godot/steam/steam_service.gd")

class Cloud extends RefCounted:
	var clients := {}      # Steam ID -> Client
	var lobbies := {}      # id -> {owner, type, joinable, max, data, members}
	var strangers := []    # pairs of IDs who aren't friends: [a, b]
	var next := 76561198000000001

	func client(name: String) -> Client:
		var c := Client.new()
		c.cloud = self; c.id = next; c.name = name
		next += 1
		clients[c.id] = c
		return c

	func service(name: String) -> Node:
		var s: Node = Service.new()
		sign_in(s, client(name))
		return s

	static func sign_in(s: Node, c: Client) -> void:
		s._steam = c
		s._online = true

	func friends(a: int, b: int) -> bool:
		return a != b and not strangers.has([a, b]) and not strangers.has([b, a])

	func lobby_of(who: int) -> int:
		for l in lobbies:
			if lobbies[l].members.has(who): return l
		return 0

	func leave(who: int, l: int) -> void:
		if not lobbies.has(l) or not lobbies[l].members.has(who): return
		lobbies[l].members.erase(who)
		for m in lobbies[l].members: clients[m].later("lobby_chat_update", [l, who, who, 2])
		if lobbies[l].members.is_empty(): lobbies.erase(l)
		elif lobbies[l].owner == who: lobbies[l].owner = lobbies[l].members[0]

class Client extends RefCounted:
	signal lobby_created(connect: int, lobby_id: int)
	signal lobby_joined(lobby: int, permissions: int, locked: bool, response: int)
	signal lobby_match_list(lobbies: Array)
	signal lobby_chat_update(lobby_id: int, changed_id: int, making_change_id: int, chat_state: int)
	signal lobby_data_update(success: int, lobby_id: int, member_id: int)
	signal lobby_invite(inviter: int, lobby: int, game: int)
	signal join_requested(lobby_id: int, steam_id: int)
	signal join_game_requested(user: int, connect: String)
	signal persona_state_change(steam_id: int, flags: int)
	signal network_messages_session_request(remote_steam_id: int)
	signal network_messages_session_failed(reason: int, remote_steam_id: int, connection_state: int, debug_message: String)

	var cloud: Cloud
	var id := 0
	var name := ""
	var app := 480                 # the game this friend has open; 0 for none
	var line := ""                 # the launch command line
	var overlay_calls := 0         # what the game asked of the overlay, which isn't there
	var refuse_invites := false
	var rich := {}
	var unmet := []                # players whose names this copy has to ask Steam for
	var asked := []                # and those it has asked for
	var overlay := false           # whether the overlay is there
	var defined := []              # the achievements set up on the Steamworks site; any other is refused
	var earned := []               # the ones this player has
	var stored := 0                # how often they were sent off
	var files = null               # Steam Cloud: a Dictionary of file name -> bytes; null: it is off
	var _queue := []
	var _known := {}               # lobbies whose data this copy has
	var _filters := {}
	var _inbox := []               # [from, bytes]
	var _open := {}                # sessions accepted, or opened by writing first

	func later(sig: String, a: Array) -> void: _queue.append([sig, a])

	func run_callbacks() -> void:
		var q := _queue
		_queue = []
		for e in q: callv("emit_signal", [e[0]] + e[1])

	func getSteamID() -> int: return id
	func getPersonaName() -> String: return name
	func isOverlayEnabled() -> bool: return overlay
	func getAchievement(what: String) -> Dictionary: return {"ret": what in defined, "achieved": what in earned}
	func setAchievement(what: String) -> bool:
		if not what in defined: return false
		if not what in earned: earned.append(what)
		return true
	func storeStats() -> bool: stored += 1; return true
	func activateGameOverlay(_d: String) -> void: overlay_calls += 1
	func activateGameOverlayInviteDialog(_l: int) -> void: overlay_calls += 1
	func getLaunchCommandLine() -> String: return line
	func setRichPresence(k: String, v: String) -> bool: rich[k] = v; return true
	func clearRichPresence() -> void: rich.clear()
	func isCloudEnabledForAccount() -> bool: return files != null
	func isCloudEnabledForApp() -> bool: return files != null
	func fileExists(what: String) -> bool: return files.has(what)
	func getFileSize(what: String) -> int: return files[what].size()
	func fileRead(what: String, _size: int) -> Dictionary: return {"ret": files[what].size(), "buf": files[what]}
	func fileWrite(what: String, bytes: PackedByteArray, _size: int) -> bool: files[what] = bytes; return true

	func _mine() -> Array: return cloud.clients.keys().filter(func(o): return cloud.friends(id, o))
	func getFriendCount(_flags: int) -> int: return _mine().size()
	func getFriendByIndex(i: int, _flags: int) -> int: return _mine()[i]
	func getFriendPersonaName(who: int) -> String: return "[unknown]" if who in unmet or not cloud.clients.has(who) else cloud.clients[who].name
	func requestUserInformation(who: int, _name_only: bool) -> bool:   # the answer is there after answer_name()
		asked.append(who)
		return who in unmet
	func answer_name(who: int) -> void:
		unmet.erase(who)
		later("persona_state_change", [who, 1])
	func initFilterText() -> bool: return true
	func filterText(_context: int, _who: int, text: String) -> String: return text.replace("darn", "****")
	func getFriendGamePlayed(who: int) -> Dictionary:
		var c: Client = cloud.clients[who]
		if c.app == 0: return {}
		var l := cloud.lobby_of(who)
		return {"id": c.app, "ip": "0.0.0.0", "game_port": 0, "query_port": 0, "lobby": l if l != 0 else "No valid lobby"}

	func createLobby(type: int, most: int) -> void:
		var l := 109775240000000000 + cloud.next
		cloud.next += 1
		cloud.lobbies[l] = {"owner": id, "type": type, "joinable": true, "max": most, "data": {}, "members": [id]}
		_known[l] = true
		later("lobby_created", [1, l])
		later("lobby_joined", [l, 0, false, 1])
	func setLobbyData(l: int, k: String, v: String) -> bool:
		if not cloud.lobbies.has(l) or cloud.lobbies[l].owner != id: return false
		cloud.lobbies[l].data[k] = v
		return true
	func getLobbyData(l: int, k: String) -> String:
		return cloud.lobbies[l].data.get(k, "") if cloud.lobbies.has(l) and _known.has(l) else ""
	func requestLobbyData(l: int) -> bool:
		if cloud.lobbies.has(l): _known[l] = true
		later("lobby_data_update", [1 if cloud.lobbies.has(l) else 0, l, l])
		return true
	func setLobbyJoinable(l: int, on: bool) -> bool: cloud.lobbies[l].joinable = on; return true
	func getLobbyOwner(l: int) -> int: return cloud.lobbies[l].owner if cloud.lobbies.has(l) else 0
	func getNumLobbyMembers(l: int) -> int: return cloud.lobbies[l].members.size() if cloud.lobbies.has(l) else 0
	func getLobbyMemberByIndex(l: int, i: int) -> int: return cloud.lobbies[l].members[i]
	func addRequestLobbyListStringFilter(k: String, v: String, _c: int) -> void: _filters[k] = v
	func addRequestLobbyListDistanceFilter(_d: int) -> void: pass
	func requestLobbyList() -> void:
		var found := []
		for l in cloud.lobbies:
			var x: Dictionary = cloud.lobbies[l]
			if x.type in [2, 3] and x.joinable and x.members.size() < x.max and _filters.keys().all(func(k): return x.data.get(k, "") == _filters[k]):
				found.append(l); _known[l] = true
		_filters = {}
		later("lobby_match_list", [found])
	func joinLobby(l: int) -> void:
		var x = cloud.lobbies.get(l)
		var why := 1
		if x == null: why = 2
		elif not x.joinable or (x.type == 1 and not cloud.friends(id, x.owner) and not x.get("asked", []).has(id)): why = 3
		elif x.members.size() >= x.max: why = 4
		if why == 1:
			for m in x.members: cloud.clients[m].later("lobby_chat_update", [l, id, id, 1])
			x.members.append(id); _known[l] = true
		later("lobby_joined", [l, 0, false, why])
	func leaveLobby(l: int) -> void: cloud.leave(id, l)
	func inviteUserToLobby(l: int, who: int) -> bool:
		if refuse_invites or not cloud.lobbies.has(l): return false
		cloud.lobbies[l].get_or_add("asked", []).append(who)
		if cloud.clients[who].app == app: cloud.clients[who].later("lobby_invite", [id, l, app])
		return true

	func acceptSessionWithUser(who: int) -> bool: _open[who] = true; return true
	func closeSessionWithUser(who: int) -> bool: _open.erase(who); return true
	func sendMessageToUser(to: int, data: PackedByteArray, _flags: int, _channel: int) -> int:
		_open[to] = true
		var c: Client = cloud.clients[to]
		c._inbox.append([id, data])
		if not c._open.has(id): c.later("network_messages_session_request", [id])
		return 1
	func receiveMessagesOnChannel(_channel: int, _most: int) -> Array:
		var got := _inbox.filter(func(m): return _open.has(m[0]))
		_inbox = _inbox.filter(func(m): return not _open.has(m[0]))
		return got.map(func(m): return {"payload": m[1], "size": m[1].size(), "remote_steam_id": m[0], "channel": 3})
