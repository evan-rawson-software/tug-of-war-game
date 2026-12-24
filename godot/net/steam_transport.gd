# Co-op over Steam: a Steam lobby holds the room (friends-only or public), its lobby data carries the room's 4-letter
# code so friends can also join by typing it, invites go straight to a friend who has the game open (never through
# Steam's overlay, which a copy started outside Steam doesn't have), and the game's messages go host <-> guest through Steam networking messages (ISteamNetworkingMessages, reliable,
# channel CHANNEL), relayed by Steam so nobody types an IP address.
# The transport only moves packets; godot/net/net_room.gd speaks the room protocol on top of it, exactly as over ENet.
# Peers are 64-bit Steam IDs. Everything goes through SteamService.api(); when Steam is offline `available()` is false
# and the co-op screen offers Local network instead.
# Tested with a stand-in for Steam (godot/tests/fake_steam.gd); a room, its code and the messages also between two
# real computers (Evan, 2026-12-24).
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
const KEY_OPEN := "tow_open"          # lobby data: "0" once the run has started
const FRIENDS := 4                    # k_EFriendFlagImmediate: the player's own friends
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
var _asked := {}                      # guest, joining by code: friends' lobbies whose data is on its way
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

# friends who have the game open now: [{id, name, lobby}], lobby 0 when they are in none
static func friends_playing(svc: Node) -> Array:
	var out := []
	if not available(svc): return out
	var st = svc.api()
	for i in maxi(0, int(st.getFriendCount(FRIENDS))):
		var id := int(st.getFriendByIndex(i, FRIENDS))
		var g = st.getFriendGamePlayed(id)
		if typeof(g) != TYPE_DICTIONARY or int(g.get("id", 0)) != svc.APP_ID: continue
		var l = g.get("lobby", 0)   # a text when there is none
		out.append({"id": id, "name": str(st.getFriendPersonaName(id)), "lobby": l if typeof(l) == TYPE_INT else 0})
	out.sort_custom(func(a, b): return a.name.naturalnocasecmp_to(b.name) < 0)
	return out

func _wires() -> Dictionary:
	return {
		"lobby_created": _on_created, "lobby_joined": _on_joined, "lobby_match_list": _on_match_list,
		"lobby_chat_update": _on_chat_update, "lobby_data_update": _on_data,
		"network_messages_session_request": _on_session_request, "network_messages_session_failed": _on_session_failed,
	}

func _wire() -> void:
	if _wired or _steam == null:
		return
	_wired = true
	var w := _wires()
	for s in w:
		if _steam.has_signal(s) and not _steam.is_connected(s, w[s]):
			_steam.connect(s, w[s])

func _unwire() -> void:
	if not _wired or _steam == null:
		return
	_wired = false
	for s in _wires():
		if not _steam.has_signal(s): continue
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
	_steam.setLobbyData(id, KEY_OPEN, "1")
	_steam.setLobbyJoinable(id, true)
	# friends see "Join game" in their Steam friends list
	_steam.setRichPresence("connect", "+connect_lobby %d" % id)
	host_id = my_id()
	opened.emit(code)

# invites one friend: their game shows it (main.gd), and so does their Steam chat. False when Steam won't send it
func invite(friend: int) -> bool:
	return _steam != null and lobby_id != 0 and bool(_steam.inviteUserToLobby(lobby_id, friend))

# the run started: nobody new can join
func lock() -> void:
	if _steam != null and lobby_id != 0 and is_host:
		_steam.setLobbyJoinable(lobby_id, false)
		_steam.setLobbyData(lobby_id, KEY_OPEN, "0")

# during a run: somebody is missing and may come back in (net_room.gd turns anyone else away)
func door(open: bool) -> void:
	if _steam != null and lobby_id != 0 and is_host: _steam.setLobbyJoinable(lobby_id, open)

# the run is over and the room is open again
func unlock() -> void:
	if _steam != null and lobby_id != 0 and is_host:
		_steam.setLobbyJoinable(lobby_id, true)
		_steam.setLobbyData(lobby_id, KEY_OPEN, "1")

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
	if not lobbies.is_empty():
		join_lobby(int(lobbies[0])); return
	# Steam's search never lists friends-only rooms: look through the ones friends are in
	for f in friends_playing(service):
		if f.lobby != 0 and not _asked.has(f.lobby) and _steam.requestLobbyData(f.lobby):
			_asked[f.lobby] = true
	if _asked.is_empty(): _no_room()

func _on_data(_success: int, id: int, _member: int) -> void:
	if is_host or not _joining or not _asked.has(id):
		return
	_asked.erase(id)
	if str(_steam.getLobbyData(id, KEY_GAME)) == "1" and str(_steam.getLobbyData(id, KEY_CODE)) == code:
		_asked.clear()
		join_lobby(id)
	elif _asked.is_empty(): _no_room()

func _no_room() -> void:
	_joining = false
	_asked.clear()
	failed.emit("No room with that code. A friends room only lets in the host's Steam friends.")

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
		var why := {2: "That room is gone.", 3: "That room's run has started, or it's only for the host's Steam friends.", 4: "That room is full (4 players).", 6: "You can't join that room."}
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
			if not _asked.is_empty():
				_no_room(); return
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
	_asked.clear()
	_joining = false
	_unwire()
