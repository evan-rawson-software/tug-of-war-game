# Co-op over Steam: a Steam lobby holds the room (friends-only or public), its lobby data carries the room's 4-letter
# code so friends can also join by typing it, Steam friend invites and the overlay's "Join game" bring friends in, and
# the game's messages go host <-> guest through Steam networking messages (ISteamNetworkingMessages, reliable,
# channel CHANNEL), relayed by Steam so nobody types an IP address.
# The transport only moves packets; godot/net/net_room.gd speaks the room protocol on top of it, exactly as over ENet.
# Peers are 64-bit Steam IDs. Everything goes through SteamService.api(); when Steam is offline `available()` is false
# and the co-op screen offers Local network instead.
# Not tested against a running Steam client (there is none where it was written); see the report in the commit log.
extends RefCounted

const Room := preload("res://godot/net/net_room.gd")

signal opened(code: String)
signal connected
signal peer_joined(peer: int)
signal peer_left(peer: int)
signal packet(peer: int, bytes: PackedByteArray)
signal failed(text: String)

const CHANNEL := 3                    # our own channel, apart from anything else on 0
const SEND_RELIABLE := 8              # k_nSteamNetworkingSend_Reliable
const SEND_AUTO_RESTART := 32         # k_nSteamNetworkingSend_AutoRestartBrokenSession
const LOBBY_FRIENDS := 1              # k_ELobbyTypeFriendsOnly
const LOBBY_PUBLIC := 2               # k_ELobbyTypePublic
const COMPARE_EQUAL := 0              # k_ELobbyComparisonEqual
const DISTANCE_WORLDWIDE := 3         # k_ELobbyDistanceFilterWorldwide
const ENTER_OK := 1                   # k_EChatRoomEnterResponseSuccess
const MEMBER_ENTERED := 1             # k_EChatMemberStateChangeEntered
const MEMBER_GONE := 2 | 4 | 8 | 16   # left, disconnected, kicked, banned
const KEY_GAME := "tow"               # lobby data: marks our lobbies (app 480 is shared by every developer testing on it)
const KEY_CODE := "tow_code"          # lobby data: the room code
const KEY_VERSION := "tow_v"
const JOIN_TIMEOUT := 15.0

var kind := "steam"
var is_host := false
var lobby_id := 0
var host_id := 0
var code := ""
var service: Node = null
var _steam = null
var _members := {}                    # host: Steam ID -> true for guests in the lobby
var _wired := false
var _joining := false
var _t := 0.0

func _init(svc: Node) -> void:
	service = svc
	_steam = svc.api() if svc != null and svc.has_method("api") else null

static func available(svc: Node) -> bool:
	return svc != null and svc.has_method("api") and svc.api() != null

func why_not() -> String:
	if service == null:
		return "Steam isn't available."
	if service.api() == null:
		return "Steam isn't running (%s). Use Local network, or start the game from Steam." % str(service.get("offline_reason"))
	return ""

func my_id() -> int:
	return int(_steam.getSteamID()) if _steam != null else 0

func _wire() -> void:
	if _wired or _steam == null:
		return
	_wired = true
	var w := {
		"lobby_created": _on_created, "lobby_joined": _on_joined, "lobby_match_list": _on_match_list,
		"lobby_chat_update": _on_chat_update, "network_messages_session_request": _on_session_request,
		"network_messages_session_failed": _on_session_failed,
	}
	for s in w:
		if _steam.has_signal(s) and not _steam.is_connected(s, w[s]):
			_steam.connect(s, w[s])

func _unwire() -> void:
	if not _wired or _steam == null:
		return
	_wired = false
	for s in ["lobby_created", "lobby_joined", "lobby_match_list", "lobby_chat_update", "network_messages_session_request", "network_messages_session_failed"]:
		for c in _steam.get_signal_connection_list(s):
			if c.callable.get_object() == self:
				_steam.disconnect(s, c.callable)

# ---------- host ----------
# public: anyone can find it by its code; else only the host's Steam friends can join (by invite, the friends list or the code)
func host(room_code: String, public := false) -> void:
	is_host = true
	code = room_code
	if _steam == null:
		_fail.call_deferred(why_not()); return
	_wire()
	_steam.createLobby(LOBBY_PUBLIC if public else LOBBY_FRIENDS, 4)
	_joining = true
	_t = 0.0

func _on_created(result: int, id: int) -> void:
	if not is_host or lobby_id != 0:
		return
	_joining = false
	if result != 1:
		failed.emit("Steam couldn't make the room (error %d). Try again, or use Local network." % result)
		return
	lobby_id = id
	_steam.setLobbyData(id, KEY_GAME, "1")
	_steam.setLobbyData(id, KEY_CODE, code)
	_steam.setLobbyData(id, KEY_VERSION, Room.version())
	_steam.setLobbyJoinable(id, true)
	# friends see "Join game" in their Steam friends list
	_steam.setRichPresence("connect", "+connect_lobby %d" % id)
	host_id = my_id()
	opened.emit(code)

# the overlay's invite dialog for this room
func invite() -> bool:
	if _steam == null or lobby_id == 0:
		return false
	_steam.activateGameOverlayInviteDialog(lobby_id)
	return true

# the run started: nobody new can join
func lock() -> void:
	if _steam != null and lobby_id != 0 and is_host:
		_steam.setLobbyJoinable(lobby_id, false)

# ---------- guests ----------
func join_code(room_code: String) -> void:
	is_host = false
	code = room_code
	if _steam == null:
		_fail.call_deferred(why_not()); return
	_wire()
	_steam.addRequestLobbyListStringFilter(KEY_CODE, room_code, COMPARE_EQUAL)
	_steam.addRequestLobbyListStringFilter(KEY_GAME, "1", COMPARE_EQUAL)
	_steam.addRequestLobbyListDistanceFilter(DISTANCE_WORLDWIDE)
	_steam.requestLobbyList()
	_joining = true
	_t = 0.0

func _on_match_list(lobbies: Array) -> void:
	if is_host or lobby_id != 0 or not _joining:
		return
	if lobbies.is_empty():
		_joining = false
		failed.emit("No room with that code. Check the code with the host.")
		return
	join_lobby(int(lobbies[0]))

# an invite or "Join game": the lobby's Steam ID is known
func join_lobby(id: int) -> void:
	is_host = false
	if _steam == null:
		_fail.call_deferred(why_not()); return
	_wire()
	_joining = true
	_t = 0.0
	_steam.joinLobby(id)

func _on_joined(id: int, _permissions: int, _locked: bool, response: int) -> void:
	if is_host or lobby_id != 0:
		return
	_joining = false
	if response != ENTER_OK:
		var why := {2: "That room is gone.", 4: "That room is full (4 players).", 6: "You can't join that room."}
		failed.emit(why.get(response, "Couldn't join that room (Steam answer %d)." % response))
		return
	if str(_steam.getLobbyData(id, KEY_VERSION)) not in ["", Room.version()]:
		_steam.leaveLobby(id)
		failed.emit("That room runs a different version of the game.")
		return
	lobby_id = id
	host_id = int(_steam.getLobbyOwner(id))
	code = str(_steam.getLobbyData(id, KEY_CODE))
	connected.emit()

# ---------- both ----------
func _on_chat_update(id: int, changed_id: int, _by: int, state: int) -> void:
	if id != lobby_id:
		return
	if is_host:
		if state & MEMBER_ENTERED and changed_id != host_id and not _members.has(changed_id):
			_members[changed_id] = true
			peer_joined.emit(changed_id)
		elif state & MEMBER_GONE and _members.has(changed_id):
			_members.erase(changed_id)
			_steam.closeSessionWithUser(changed_id)
			peer_left.emit(changed_id)
	elif changed_id == host_id and state & MEMBER_GONE:
		peer_left.emit(host_id)

func _is_member(id: int) -> bool:
	if lobby_id == 0:
		return false
	for i in int(_steam.getNumLobbyMembers(lobby_id)):
		if int(_steam.getLobbyMemberByIndex(lobby_id, i)) == id:
			return true
	return false

func _on_session_request(remote: int) -> void:
	# only players in our room may open a session with us
	if (is_host and _is_member(remote)) or (not is_host and remote == host_id):
		_steam.acceptSessionWithUser(remote)

func _on_session_failed(_reason: int, remote: int, _state: int, _debug: String) -> void:
	if is_host and _members.has(remote):
		_members.erase(remote)
		peer_left.emit(remote)
	elif not is_host and remote == host_id:
		peer_left.emit(host_id)

func host_peer() -> int:
	return host_id

func _fail(text: String) -> void:
	failed.emit(text)

static func _sender(m: Dictionary) -> int:
	var v = m.get("remote_steam_id", m.get("identity", 0))
	if typeof(v) == TYPE_STRING:
		var digits := ""
		for ch in str(v):
			if ch >= "0" and ch <= "9": digits += ch
		return int(digits) if digits != "" else 0
	return int(v)

func poll(dt: float) -> void:
	if _steam == null:
		return
	if _joining:
		_t += dt
		if _t > JOIN_TIMEOUT:
			_joining = false
			failed.emit("Steam didn't answer. Check that Steam is online and try again.")
	if lobby_id == 0:
		return
	var got = _steam.receiveMessagesOnChannel(CHANNEL, 64)
	if typeof(got) != TYPE_ARRAY:
		return
	for m in got:
		if typeof(m) != TYPE_DICTIONARY:
			continue
		var from := _sender(m)
		if is_host and not _members.has(from):
			if _is_member(from):
				_members[from] = true
				peer_joined.emit(from)
			else:
				continue
		elif not is_host and from != host_id:
			continue
		var p = m.get("payload", PackedByteArray())
		if typeof(p) == TYPE_STRING:
			p = (p as String).to_utf8_buffer()
		packet.emit(from, p)

func send(to: int, bytes: PackedByteArray) -> void:
	if _steam == null or lobby_id == 0 or to == 0:
		return
	_steam.sendMessageToUser(to, bytes, SEND_RELIABLE | SEND_AUTO_RESTART, CHANNEL)

func drop(who: int) -> void:
	if _steam != null and is_host:
		_members.erase(who)
		_steam.closeSessionWithUser(who)

func flush() -> void:
	pass   # Steam sends on its own thread

func close() -> void:
	if _steam == null:
		return
	if lobby_id != 0:
		if is_host:
			_steam.setRichPresence("connect", "")
			for id in _members.keys():
				_steam.closeSessionWithUser(id)
		elif host_id != 0:
			_steam.closeSessionWithUser(host_id)
		_steam.leaveLobby(lobby_id)
	lobby_id = 0
	_members.clear()
	_joining = false
	_unwire()
