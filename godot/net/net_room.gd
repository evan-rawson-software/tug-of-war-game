# A co-op room: the host's copy keeps the game, the others join and send their actions to it. It sits
# on top of a transport that only moves packets: enet_transport.gd (Direct IP, LAN, the tests) or
# steam_transport.gd (Steam lobbies and Steam networking messages). Host-authoritative: players 1-3 talk only to the
# host (player 0). Messages are Dictionaries (net_codec.gd); the room's own ones are:
#   hello {name, v}, welcome {p}, lobby {names, code, ready, leaders}, refused {why}, closed, ping, pong, bye, lready {on},
#   llead {who}: the commander this player leads with ("" until one is picked)
# After a run the room opens again (again): the lobby then also says who is back in it (back) and which player of that run each one
# was (was, -1 for someone new).
# and everything else is passed on through `message` for coop_session.gd.
# A player silent for SILENT seconds counts as gone (the guests answer every ping).
extends Node

const Codec := preload("res://godot/net/net_codec.gd")

signal lobby(names: Array, code: String, ready: Array, leaders: Array)   # the players in the room (before the run starts)
signal message(p: int, msg: Dictionary)                  # host: from player p; guest: from the host (p 0)
signal gone(p: int)                                      # host, after the start: player p left or went silent
signal me(p: int)                                        # guest: this copy's player number
signal closed(text: String)                              # guest: the room is gone (the host closed it, or lost)
signal error(text: String)                               # couldn't open or join

const MAX := 4
# Every copy fights the same battle by itself, so players need the same rules and numbers: the guest says which it has, and the host
# turns another version away. Raise the first part when the messages change; the rest follows the game's data and rules
static var _version := ""
static func version() -> String:
	if _version == "": _version = "5.%d.%s" % [preload("res://godot/steam/echo_store.gd").SIM_VERSION, FileAccess.get_sha256(preload("res://godot/sim/game_data.gd").PATH).substr(0, 10)]
	return _version
const LETTERS := "ABCDEFGHJKMNPQRSTUVWXYZ"
var PING := 2.0           # seconds between pings
var SILENT := 15.0        # seconds of silence before a player counts as gone (tests make it shorter)

var transport = null
var is_host := false
var my_p := -1
var code := ""
var started := false
var shut := false
var players: Array = []   # host: [{name, peer, seen, gone, ready, leader, was, back}]; index = player number, 0 is the host
var names: Array = []     # guest: the names the host last sent
var ready_flags: Array = []
var was: Array = []       # once the room is open again after a run: who each one was in it, by player number
var back: Array = []      # and whether they have pressed Play again
var _ping_t := 0.0
var _seen := 0            # guest: when the host was last heard
var _opened := false      # guest: reached the host at least once
var bytes_out := 0
var bytes_in := 0
var debug := OS.get_environment("TOW_NET_DEBUG") == "1"

func _dbg(what: String) -> void:
	if debug: print("[net %s %d ms] %s" % ["host" if is_host else "guest %d" % my_p, Time.get_ticks_msec(), what])

static func new_code() -> String:
	var s := ""
	for i in 4:
		s += LETTERS[randi() % LETTERS.length()]
	return s

static func clean_code(s: String) -> String:
	var out := ""
	for ch in s.to_upper():
		if ch >= "A" and ch <= "Z":
			out += ch
	return out.substr(0, 4)

static func clean_name(s: String) -> String:
	var t := s.strip_edges().substr(0, 16)
	return t if t != "" else "Player"

func _now() -> int:
	return Time.get_ticks_msec()

# ---------- host ----------
func host_room(name: String, t) -> void:
	transport = t
	is_host = true
	my_p = 0
	players = [{"name": clean_name(name), "peer": -1, "seen": _now(), "gone": false, "ready": true, "leader": "", "was": -1, "back": true}]
	t.opened.connect(_on_opened)
	t.peer_joined.connect(_on_join)
	t.peer_left.connect(_on_left)
	t.packet.connect(_host_packet)
	t.failed.connect(_on_failed)

func _on_opened(c: String) -> void:
	code = c
	_lobby()

func _on_left(peer: int) -> void:
	_dbg("peer left %d" % peer)
	if not is_host:
		_end("Lost the connection to the host." if _opened else "Couldn't reach that room.")
		return
	var pl = _player_of(peer)
	if pl != null and not shut:   # closing the room parts with everyone
		_drop(pl)

func _on_failed(text: String) -> void:
	if is_host:
		if not started: error.emit(text)
	elif not shut:
		shut = true
		error.emit(text)

func _player_of(peer: int):
	for pl in players:
		if pl.peer == peer and not pl.gone:
			return pl
	return null

func _on_join(peer: int) -> void:
	if shut:
		transport.drop(peer); return
	if started or _live_count() >= MAX:
		_send(peer, {"t": "refused", "why": "started" if started else "full"})
		get_tree().create_timer(0.5).timeout.connect(_drop_peer.bind(peer))
		return
	var pl := {"name": "Player %d" % (players.size() + 1), "peer": peer, "seen": _now(), "gone": false, "ready": false, "leader": "", "was": -1, "back": true}
	players.append(pl)
	_send(peer, {"t": "welcome", "p": players.find(pl)})
	_lobby()

func _drop_peer(peer: int) -> void:
	if transport: transport.drop(peer)

func _live_count() -> int:
	var n := 0
	for pl in players:
		if not pl.gone: n += 1
	return n

func _host_packet(peer: int, b: PackedByteArray) -> void:
	var pl = _player_of(peer)
	if pl == null:
		return
	bytes_in += b.size()
	var m = Codec.decode(b)
	if m == null:
		return
	pl.seen = _now()
	if debug and m.get("t") != "pong": _dbg("from %s: %s" % [pl.name, str(m.get("t"))])
	match str(m.get("t", "")):
		"hello":
			if str(m.get("v", "")) != version():
				_send(peer, {"t": "refused", "why": "version"})
				pl.gone = true   # not _drop: that would hang up before the answer is out
				get_tree().create_timer(0.5).timeout.connect(_drop_peer.bind(peer))
				_lobby(); return
			pl.name = clean_name(str(m.get("name", "")))
			if pl.name == "Player": pl.name = "Player %d" % (players.find(pl) + 1)
			_lobby()
		"pong":
			pass
		"bye":
			_drop(pl)
		"lready":
			pl.ready = bool(m.get("on", false)) and pl.back   # not from someone still on the last run's end screen
			_lobby()
		"llead":
			pl.leader = str(m.get("who", "")).substr(0, 24)
			_lobby()
		_:
			message.emit(players.find(pl), m)

func _lobby() -> void:
	if started or not is_host:
		return
	# a player who left the lobby gives up their seat
	var keep := []
	for i in players.size():
		if i == 0 or not players[i].gone:
			keep.append(players[i])
	players = keep
	for i in range(1, players.size()):
		_send(players[i].peer, {"t": "welcome", "p": i})
	var n := players.map(func(x): return x.name)
	var r := players.map(func(x): return x.ready)
	var led := players.map(func(x): return x.leader)
	was = players.map(func(x): return x.was)
	back = players.map(func(x): return x.back)
	for i in range(1, players.size()):
		_send(players[i].peer, {"t": "lobby", "names": n, "code": code, "ready": r, "leaders": led, "was": was, "back": back})
	lobby.emit(n, code, r, led)

func _drop(pl: Dictionary) -> void:
	_dbg("drop " + str(pl.name))
	var p := players.find(pl)
	if p < 1 or pl.gone:
		return
	pl.gone = true
	if transport: transport.drop(pl.peer)
	if not started:
		_lobby(); return
	gone.emit(p)

func rename_host(n: String) -> void:
	if is_host:
		players[0].name = clean_name(n); _lobby()

# the run starts: nobody else can join; returns the players' names
func start() -> Array:
	started = true
	was = []; back = []
	for x in players: x.was = -1; x.back = true
	var keep := []
	for i in players.size():
		if i == 0 or not players[i].gone:
			keep.append(players[i])
	players = keep
	for i in range(1, players.size()):
		_send(players[i].peer, {"t": "welcome", "p": i})
	return players.map(func(x): return x.name)

# the run is over and player p plays again: the first one opens the room again, with everyone who is still here. Nobody is ready,
# whoever left gives up their seat, and new players can join
func again(p: int) -> void:
	if p < 0 or p >= players.size() or players[p].gone: return
	var pl: Dictionary = players[p]
	if started:
		started = false
		for i in players.size(): players[i].merge({"was": i, "back": false, "ready": i == 0}, true)
	pl.back = true
	_lobby()

func to(p: int, msg: Dictionary) -> void:
	if p > 0 and p < players.size() and not players[p].gone:
		_send(players[p].peer, msg)

func all(msg: Dictionary) -> void:
	var b := Codec.encode(msg)
	for i in range(1, players.size()):
		if not players[i].gone:
			bytes_out += b.size()
			transport.send(players[i].peer, b)

func is_gone(p: int) -> bool:
	return p < players.size() and p > 0 and players[p].gone

func leaders() -> Array:
	return players.map(func(x): return x.leader)

func player_names() -> Array:
	return players.map(func(x): return x.name) if is_host else names.duplicate()

# ---------- a player joining ----------
func join_room(name: String, t) -> void:
	transport = t
	is_host = false
	_seen = _now()
	_my_name = clean_name(name)
	t.connected.connect(_on_connected)
	t.packet.connect(_guest_packet)
	t.peer_left.connect(_on_left)
	t.failed.connect(_on_failed)

var _my_name := ""
func _on_connected() -> void:
	_opened = true
	_seen = _now()
	send({"t": "hello", "name": _my_name, "v": version()})

func _guest_packet(_peer: int, b: PackedByteArray) -> void:
	if shut:
		return
	if debug: _dbg("got %d bytes" % b.size())
	bytes_in += b.size()
	var m = Codec.decode(b)
	if m == null:
		return
	_seen = _now()
	match str(m.get("t", "")):
		"ping":
			send({"t": "pong"})
		"welcome":
			my_p = int(m.p); me.emit(my_p)
		"lobby":
			names = m.names; ready_flags = m.get("ready", []); code = str(m.get("code", code))
			was = m.get("was", []); back = m.get("back", [])
			lobby.emit(names, code, ready_flags, m.get("leaders", []))
		"refused":
			shut = true
			error.emit({"full": "That room is full (4 players).", "version": "That room runs a different version of the game."}.get(m.get("why"), "That room's run has already started."))
		"closed":
			_end("The host closed the room.")
		_:
			message.emit(0, m)

func _end(text: String) -> void:
	_dbg("end: " + text)
	if shut:
		return
	shut = true
	closed.emit(text)
	if transport: transport.close()

func send(msg: Dictionary) -> void:
	if debug and msg.get("t") != "pong": _dbg("send %s" % str(msg.get("t")))
	if transport and not shut:
		var b := Codec.encode(msg)
		bytes_out += b.size()
		transport.send(transport.host_peer(), b)

func set_ready(on: bool) -> void:
	send({"t": "lready", "on": on})

func set_leader(who: String) -> void:
	if is_host:
		players[0].leader = who; _lobby()
	else: send({"t": "llead", "who": who})

# ---------- both ----------
func _send(peer: int, msg: Dictionary) -> void:
	if transport:
		var b := Codec.encode(msg)
		bytes_out += b.size()
		transport.send(peer, b)

func _process(dt: float) -> void:
	if transport == null:
		return
	transport.poll(dt)
	_ping_t += dt
	if _ping_t < PING:
		return
	_ping_t = 0.0
	var now := _now()
	if is_host and not shut:
		for pl in players.slice(1):   # a copy: in the lobby, one who has gone silent leaves the list at once
			if pl.gone: continue
			_send(pl.peer, {"t": "ping"})
			if now - int(pl.seen) > SILENT * 1000.0:
				_drop(pl)
	elif not is_host and not shut and transport != null:
		if now - _seen > SILENT * 1000.0:
			_end("Lost the connection to the host." if _opened else "Couldn't reach that room. Check the code.")

func close() -> void:
	if transport == null:
		return
	if is_host:
		if not shut: all({"t": "closed"})
	elif not shut:
		send({"t": "bye"})
	shut = true
	var t = transport
	t.flush()
	# give the last message a moment to leave before the connection goes
	get_tree().create_timer(0.3).timeout.connect(func(): t.close())
	transport = null
