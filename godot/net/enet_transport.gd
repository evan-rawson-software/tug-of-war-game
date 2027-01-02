# Direct IP / LAN co-op over Godot's built-in ENet: the host listens on a UDP port, guests connect to "address:port".
# Also what the automated co-op tests use (several headless Godot processes on one machine).
# The transport only moves packets; godot/net/net_room.gd speaks the room protocol on top of it.
extends RefCounted

signal opened(code: String)          # host: listening; code is what guests type ("192.168.1.20:24642")
signal connected                     # guest: reached the host
signal peer_joined(peer: int)        # host: a guest connected
signal peer_left(peer: int)          # host: a guest left; guest: the host left (peer HOST)
signal packet(peer: int, bytes: PackedByteArray)
signal failed(text: String)

const DEFAULT_PORT := 24642          # "Tug" on a phone keypad is 884; this one is just free and easy to type
const HOST := 1                      # ENet's peer id for the host
const CONNECT_TIMEOUT := 8.0
const PATIENCE := 20000              # ms without an answer before ENet gives up by itself. By default that is about 5 seconds, which a copy that is loading
                                     # a battle on a slow computer can take: the room decides who is gone (net_room.gd SILENT, 15 seconds), so this is longer

var kind := "enet"
var is_host := false
var peer: ENetMultiplayerPeer = null
var code := ""
var _connecting := false
var _t := 0.0
var _up := false
var _there := {}                     # host: the guests ENet still knows; it complains when asked about another

func host(port: int = DEFAULT_PORT, max_guests: int = 3) -> void:
	is_host = true
	peer = ENetMultiplayerPeer.new()
	# more than fit: a player may come back before their old connection has ended, and the room itself tells the others that it is full
	var err := peer.create_server(port, max_guests + 4)
	if err != OK:
		peer = null
		_fail.call_deferred("Couldn't open port %d for the room (%s). Another copy of the game may be using it." % [port, error_string(err)])
		return
	peer.peer_connected.connect(func(id): _there[id] = true; _patient(id); peer_joined.emit(id))
	peer.peer_disconnected.connect(func(id): _there.erase(id); peer_left.emit(id))
	code = "%s:%d" % [local_address(), port]
	_up = true
	(func(): opened.emit(code)).call_deferred()

func join(address: String) -> void:
	is_host = false
	var a := parse_address(address)
	if a.is_empty():
		_fail.call_deferred("Type the host's address, like 192.168.1.20 or 192.168.1.20:%d." % DEFAULT_PORT)
		return
	peer = ENetMultiplayerPeer.new()
	var err := peer.create_client(a.host, a.port)
	if err != OK:
		peer = null
		_fail.call_deferred("Couldn't start connecting (%s)." % error_string(err))
		return
	peer.peer_disconnected.connect(func(id): if id == HOST: peer_left.emit(HOST))
	_connecting = true
	_t = 0.0

func _patient(id: int) -> void:
	var who: ENetPacketPeer = peer.get_peer(id)
	if who != null: who.set_timeout(32, PATIENCE, PATIENCE)   # 32: ENet's own number of tries

func _fail(text: String) -> void:
	failed.emit(text)

func host_peer() -> int:
	return HOST

var _in_poll := false
var _close_later := false

func poll(dt: float) -> void:
	if peer == null:
		return
	# a handler may close the transport while ENet is still inside poll(): closing then would free the host under it,
	# so the close waits until poll() has returned
	_in_poll = true
	peer.poll()
	_in_poll = false
	if _close_later:
		_close_later = false
		close()
	if peer == null:
		return
	if _connecting:
		_t += dt
		var s := peer.get_connection_status()
		if s == MultiplayerPeer.CONNECTION_CONNECTED:
			_connecting = false
			_up = true
			_patient(HOST)
			connected.emit()
		elif s == MultiplayerPeer.CONNECTION_DISCONNECTED or _t > CONNECT_TIMEOUT:
			_connecting = false
			close()
			failed.emit("Couldn't reach a room at that address. Check the address and that the host's room is open.")
			return
	while peer != null and not _close_later and peer.get_available_packet_count() > 0:
		var from := peer.get_packet_peer()
		var b := peer.get_packet()
		packet.emit(from, b)

func send(to: int, bytes: PackedByteArray) -> void:
	if peer == null or not _up:
		return
	if is_host:   # a guest who just dropped out may be gone for ENet before it says so
		var who: ENetPacketPeer = peer.get_peer(to) if _there.has(to) else null
		if who == null or who.get_state() != ENetPacketPeer.STATE_CONNECTED: return
	peer.set_transfer_mode(MultiplayerPeer.TRANSFER_MODE_RELIABLE)
	peer.set_target_peer(to)
	peer.put_packet(bytes)

func drop(who: int) -> void:
	if peer != null and is_host and _there.has(who) and peer.get_peer(who) != null and peer.get_peer(who).is_active(): # ENet may have given up on it a moment earlier
		peer.disconnect_peer(who)

func flush() -> void:
	if peer != null:
		peer.poll()

func close() -> void:
	if peer == null:
		return
	if _in_poll:
		_close_later = true
		return
	if peer.get_connection_status() != MultiplayerPeer.CONNECTION_DISCONNECTED:
		peer.poll()
	peer.close()
	peer = null
	_up = false

static func parse_address(s: String) -> Dictionary:
	s = s.strip_edges()
	if s == "":
		return {}
	var host := s
	var port := DEFAULT_PORT
	var i := s.rfind(":")
	if i > 0 and s.count(":") == 1:
		host = s.substr(0, i)
		port = int(s.substr(i + 1))
	if port <= 0 or port > 65535 or host == "":
		return {}
	return {"host": host, "port": port}

# the address friends on the same network type: the first private IPv4 address, else this machine's loopback
static func local_address() -> String:
	var best := ""
	for a in IP.get_local_addresses():
		if a.count(".") != 3 or a.begins_with("127.") or a.begins_with("169.254."):
			continue
		if a.begins_with("192.168.") or a.begins_with("10.") or a.begins_with("172."):
			return a
		if best == "":
			best = a
	return best if best != "" else "127.0.0.1"
