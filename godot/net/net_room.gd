# A co-op room: the host's copy keeps the game, the others join and send their actions to it. It sits
# on top of a transport that only moves packets: enet_transport.gd (Direct IP, LAN, the tests) or
# steam_transport.gd (Steam lobbies and Steam networking messages). Host-authoritative: players 1-3 talk only to the
# host (player 0). Messages are Dictionaries (net_codec.gd); the room's own ones are:
#   hello {name, v, key, steam}, welcome {p}, lobby {names, code, ready, leaders, here, saved, endless}, refused {why, names}, closed, ping, pong, bye, lready {on},
#   llead {who}: the commander this player leads with ("" until one is picked)
# The host picks the kind of run, a normal or an Endless one (endless), and the lobby tells everyone.
# After a run the room opens again (again): the lobby then also says who is back in it (back) and which player of that run each one
# was (was, -1 for someone new).
# and everything else is passed on through `message` for coop_session.gd.
# A room for a saved run (`saved`, from coop_saves.gd) has that run's seats: whoever says hello gets the seat that was theirs, anyone else is
# turned away. `here` says which seats are taken; while one isn't, everybody who is here has to agree to start without that player
# (agree {on}; `agreed` says who does), and agreeing ends when somebody comes or goes.
# During a run a player's seat stays theirs (Evan, 2026-12-24: "If a player returns, the ai stops playing for them"): whoever left or lost the
# connection says hello again and gets it back (`returned`); anyone else is told that the run has started.
# A player silent for QUIET seconds is reported (`quiet`), and again when they are heard; after SILENT seconds the connection is given
# up and they count as gone (the guests answer every ping). While a battle
# opens the copies are loading and may not answer (loading): they are given SILENT seconds then.
extends Node

const Codec := preload("res://godot/net/net_codec.gd")

signal lobby(names: Array, code: String, ready: Array, leaders: Array)   # the players in the room (before the run starts)
signal message(p: int, msg: Dictionary)                  # host: from player p; guest: from the host (p 0)
signal gone(p: int, left: bool)                          # host, after the start: player p left, or their connection is lost
signal returned(p: int)                                  # host, after the start: a player who was gone is back in their seat
signal quiet(p: int, on: bool)                           # nothing has been heard from player p for a while (guest: the host, p 0), or again
signal me(p: int)                                        # guest: this copy's player number
signal closed(text: String)                              # guest: the room is gone (the host closed it, or lost)
signal error(text: String)                               # couldn't open or join

const MAX := 4
# Every copy fights the same battle by itself, so players need the same rules and numbers: the guest says which it has, and the host
# turns another version away. Raise the first part when the messages change; the rest follows the game's data and rules
static var _version := ""
static func version() -> String:
	if _version == "": _version = "8.%d.%s" % [preload("res://godot/steam/echo_store.gd").SIM_VERSION, FileAccess.get_sha256(preload("res://godot/sim/game_data.gd").PATH).substr(0, 10)]
	return _version
const Saves := preload("res://godot/net/coop_saves.gd")
const LETTERS := "ABCDEFGHJKMNPQRSTUVWXYZ"
var PING := 1.0           # seconds between pings
var QUIET := 5.0          # seconds of silence before the team hears of it
const BUSY := 12.0        # for this long after a battle opened, only SILENT counts
var SILENT := 15.0        # seconds of silence before a player counts as gone (tests make it shorter)

var transport = null
var is_host := false
var my_p := -1
var code := ""
var started := false
var shut := false
var players: Array = []   # host: [{name, peer, seen, gone, ready, leader, key, steam, was, back}]; index = player number, 0 is the host
var saved: Dictionary = {}   # the head of the saved run this room is for (a guest gets what the room screen shows of it); empty for a new run
var endless := false         # the run this room is for is an Endless one: the host's pick, kept when the room opens again after a run
var agreed: Array = []       # who agrees to start without the ones who aren't here, by player number
var door := true             # host, during a run: players who are gone may come back in (not once it is over)
var _quiet := false          # guest: the host is silent
var _busy_until := 0         # guest: the host is loading until then
var _last := 0               # when this copy last ran; its own standstill isn't the others' silence
var here: Array = []         # who is in the room, by player number
var id := {"key": "", "steam": 0}   # who this player is: the id this copy of the game keeps, and their Steam account
var _at_door := {}           # host, a saved run: peer -> since when, for those who haven't said who they are yet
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
	players = [_seat(clean_name(name), -1)]
	players[0].merge({"ready": true, "key": id.key, "steam": id.steam}, true)
	if not saved.is_empty():
		players[0].leader = _led(0)
		for i in range(1, saved.players.size()): players.append(_empty_seat(i))
	here = players.map(func(x): return not x.gone)
	t.opened.connect(_on_opened)
	t.peer_joined.connect(_on_join)
	t.peer_left.connect(_on_left)
	t.packet.connect(_host_packet)
	t.failed.connect(_on_failed)

func _seat(name: String, peer: int) -> Dictionary:
	return {"name": name, "peer": peer, "seen": _now(), "gone": false, "ready": false, "leader": "", "key": "", "steam": 0, "was": -1, "back": true, "agree": false, "quiet": false, "busy": 0}

func _led(i: int) -> String:
	var l = saved.leaders[i]
	return l if l != null else ""

# a saved run's seat, waiting for the player it belongs to
func _empty_seat(i: int) -> Dictionary:
	var s := _seat(saved.players[i].name, 0)
	s.merge({"gone": true, "leader": _led(i), "key": saved.players[i].key, "steam": saved.players[i].steam}, true)
	return s

func _on_opened(c: String) -> void:
	code = c
	_lobby()

func _on_left(peer: int) -> void:
	_dbg("peer left %d" % peer)
	if not is_host:
		_end("Lost the connection to the host." if _opened else "Couldn't reach that room.")
		return
	var pl = _player_of(peer)
	_at_door.erase(peer)
	if pl != null:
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
		_drop_peer(peer); return
	if started or not saved.is_empty():
		_at_door[peer] = _now(); return
	if _live_count() >= MAX:
		_refuse(peer, {"why": "full"}); return
	var pl := _seat("Player %d" % (players.size() + 1), peer)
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
	if pl == null and not _at_door.has(peer):
		return
	bytes_in += b.size()
	var m = Codec.decode(b)
	if m == null:
		return
	if pl == null:
		_let_in(peer, m); return
	_heard(pl)
	if debug and m.get("t") != "pong": _dbg("from %s: %s" % [pl.name, str(m.get("t"))])
	match str(m.get("t", "")):
		"hello":
			if str(m.get("v", "")) != version():
				_refuse(peer, {"why": "version"})
				pl.gone = true   # not _drop: that would hang up before the answer is out
				_lobby(); return
			if started:   # the same connection, their game started again
				_welcome_back(players.find(pl)); return
			pl.merge(_who(peer, m), true)
			pl.name = clean_name(str(m.get("name", "")))
			if pl.name == "Player" and saved.is_empty(): pl.name = "Player %d" % (players.find(pl) + 1)
			_lobby()
		"pong":
			pass
		"bye":
			_drop(pl, true)
		"agree":
			pl.agree = bool(m.get("on", false))
			_lobby()
		"lready":
			pl.ready = bool(m.get("on", false)) and pl.back   # not from someone still on the last run's end screen
			_lobby()
		"llead":
			pl.leader = str(m.get("who", "")).substr(0, 24)
			_lobby()
		_:
			message.emit(players.find(pl), m)

# who says hello: over Steam their account is certain, else it is what they say
func _who(peer: int, m: Dictionary) -> Dictionary:
	var said = m.get("steam", 0)
	return {"key": str(m.get("key", "")).substr(0, 32), "steam": peer if transport.get("kind") == "steam" else (said if typeof(said) == TYPE_INT else 0)}

func _refuse(peer: int, why: Dictionary) -> void:
	_send(peer, why.merged({"t": "refused"}))
	get_tree().create_timer(0.5).timeout.connect(_drop_peer.bind(peer))   # not at once: the answer has to get out first

func _heard(pl: Dictionary) -> void:
	pl.seen = _now()
	if pl.quiet:
		pl.quiet = false
		quiet.emit(players.find(pl), false)

func _welcome_back(p: int) -> void:
	players[p].seen = _now()
	players[p].quiet = false
	_send(players[p].peer, {"t": "welcome", "p": p})
	returned.emit(p)

# a saved run, or one that is being played: someone at the door said who they are
func _let_in(peer: int, m: Dictionary) -> void:
	if m.get("t") != "hello": return
	_at_door.erase(peer)
	if str(m.get("v", "")) != version():
		_refuse(peer, {"why": "version"}); return
	var who := _who(peer, m)
	who.name = clean_name(str(m.get("name", "")))
	# a seat whose player has gone silent is free too: their game may have been started again before the old connection ended
	var i := Saves.seat_for(players.map(func(x): return x.merged({"taken": not x.gone and not x.quiet})), who, transport.get("kind") == "steam") if not started or door else -1
	if i < 0:
		_refuse(peer, {"why": "started"} if started else {"why": "seat", "names": saved.players.map(func(x): return x.name)}); return
	var old: int = players[i].peer
	if started: who.erase("name")   # the run knows them by the name it began with
	players[i].merge(who.merged({"peer": peer, "seen": _now(), "gone": false, "ready": false}), true)
	if started:
		if old > 0 and old != peer: _drop_peer(old)
		_welcome_back(i); return
	_no_agreement()
	_lobby()

func _no_agreement() -> void:
	for x in players: x.agree = false

func _lobby() -> void:
	if started or not is_host:
		return
	# a player who left the lobby gives up their seat; a saved run's seat waits for them
	if saved.is_empty(): players = players.filter(func(x): return is_same(x, players[0]) or not x.gone)
	else:
		for i in range(1, players.size()):
			if players[i].gone: players[i] = _empty_seat(i)
	for i in range(1, players.size()):
		if not players[i].gone: _send(players[i].peer, {"t": "welcome", "p": i})
	here = players.map(func(x): return not x.gone)
	var n := players.map(func(x): return x.name)
	var r := players.map(func(x): return x.ready)
	var led := players.map(func(x): return x.leader)
	agreed = players.map(func(x): return x.agree and not x.gone)
	was = players.map(func(x): return x.was)
	back = players.map(func(x): return x.back)
	var show := {} if saved.is_empty() else {"floor": saved.floor, "floors": saved.floors, "lives": saved.lives, "fight": saved.get("fight", false), "endless": saved.get("endless", false)}
	for i in range(1, players.size()):
		if here[i]: _send(players[i].peer, {"t": "lobby", "names": n, "code": code, "ready": r, "leaders": led, "here": here, "agreed": agreed, "saved": show, "endless": endless, "was": was, "back": back})
	lobby.emit(n, code, r, led)

func _drop(pl: Dictionary, left := false) -> void:
	_dbg("drop " + str(pl.name))
	var p := players.find(pl)
	if p < 1 or pl.gone or shut:   # shut: the host closed the room, and the others going now is only that
		return
	pl.gone = true
	pl.quiet = false
	if transport: transport.drop(pl.peer)
	if not started:
		_no_agreement()
		_lobby(); return
	gone.emit(p, left)

func rename_host(n: String) -> void:
	if is_host:
		players[0].name = clean_name(n); _lobby()

# the run starts: nobody else can join; returns the players' names, with those of a saved run who aren't here
func start() -> Array:
	started = true
	door = true
	var all_seats := not saved.is_empty()
	was = []; back = []
	for x in players: x.was = -1; x.back = true
	saved = {}   # its seats are taken; a room that opens again later is one for a new run
	if not all_seats: players = players.filter(func(x): return is_same(x, players[0]) or not x.gone)
	for i in range(1, players.size()):
		if not players[i].gone: _send(players[i].peer, {"t": "welcome", "p": i})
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
	send({"t": "hello", "name": _my_name, "v": version(), "key": id.key, "steam": id.steam})

func _guest_packet(_peer: int, b: PackedByteArray) -> void:
	if shut:
		return
	if debug: _dbg("got %d bytes" % b.size())
	bytes_in += b.size()
	var m = Codec.decode(b)
	if m == null:
		return
	_seen = _now()
	if _quiet:
		_quiet = false
		quiet.emit(0, false)
	match str(m.get("t", "")):
		"ping":
			send({"t": "pong"})
		"welcome":
			my_p = int(m.p); me.emit(my_p)
		"lobby":
			here = m.get("here", []); agreed = m.get("agreed", []); saved = m.get("saved", {}); endless = m.get("endless", false)
			names = m.names; ready_flags = m.get("ready", []); code = str(m.get("code", code))
			was = m.get("was", []); back = m.get("back", [])
			lobby.emit(names, code, ready_flags, m.get("leaders", []))
		"refused":
			shut = true
			error.emit({"full": "That room is full (4 players).", "version": "That room runs a different version of the game.",
				"seat": "That saved run is only for %s." % " and ".join([", ".join(m.get("names", []).slice(0, -1)), str(m.get("names", [""])[-1])])}.get(m.get("why"), "That room's run has already started."))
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

# this player's word on starting a saved run without the ones who aren't here
func set_agree(on: bool) -> void:
	if is_host:
		players[0].agree = on; _lobby()
	else: send({"t": "agree", "on": on})

# a battle opens on every copy (or on player p's), which may not answer for a moment
func loading(p := -1) -> void:
	_busy_until = _now() + int(BUSY * 1000)
	for i in players.size():
		if p < 0 or p == i: players[i].busy = _busy_until

func set_leader(who: String) -> void:
	if is_host:
		players[0].leader = who; _lobby()
	else: send({"t": "llead", "who": who})

# host: a normal or an Endless run. Whoever was ready was ready for the other one
func set_endless(on: bool) -> void:
	if not is_host or started or on == endless: return
	endless = on
	for x in players.slice(1): x.ready = false
	_lobby()

# ---------- both ----------
func _send(peer: int, msg: Dictionary) -> void:
	if transport:
		var b := Codec.encode(msg)
		bytes_out += b.size()
		transport.send(peer, b)

func _process(dt: float) -> void:
	if transport == null:
		return
	var now := _now()
	if _last > 0 and now - _last > 1000:   # this copy stood still, so it heard nobody
		for pl in players: pl.seen = int(pl.seen) + now - _last
		_seen += now - _last
	_last = now
	transport.poll(dt)
	if transport == null: return
	_ping_t += dt
	if _ping_t < PING:
		return
	_ping_t = 0.0
	now = _now()
	if is_host and not shut:
		for pl in players.slice(1):   # a copy: in the lobby, one who has gone silent leaves the list at once
			if pl.gone: continue
			_send(pl.peer, {"t": "ping"})
			var silent := now - int(pl.seen)
			if silent > SILENT * 1000.0:
				_drop(pl)
			elif started and not pl.quiet and silent > QUIET * 1000.0 and now > int(pl.busy):
				pl.quiet = true
				quiet.emit(players.find(pl), true)
		for peer in _at_door.keys():
			if now - int(_at_door[peer]) > SILENT * 1000.0: _at_door.erase(peer); _drop_peer(peer)
	elif not is_host and not shut and transport != null:
		if now - _seen > SILENT * 1000.0:
			_end("Lost the connection to the host." if _opened else "Couldn't reach that room. Check the code.")
		elif my_p >= 0 and not _quiet and now - _seen > QUIET * 1000.0 and now > _busy_until:
			_quiet = true
			quiet.emit(0, true)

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
