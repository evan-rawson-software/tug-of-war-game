# One co-op run as this copy of the game takes part in it: the room (net_room.gd over ENet or Steam), the co-op state
# on the host (godot/run/coop.gd) and the view each player draws. The run flow:
# the host applies every player's actions to the one co-op state and sends each player their view; the
# others send their actions and draw the views they get. Host-authoritative throughout.
#
# Battles are lockstep, not mirrored (the host streams no unit positions): every copy runs the same battle
# on its own battle screen from the same setup, and every building action and round start goes through the host,
# which puts them in one order (seq) and sends them to everyone, so every copy applies the same actions in the same
# order between the same rounds. Nobody acts on a battle during combat. The team votes on how fast it plays (Evan, 2026-12-24: "You
# should be able to vote for the combat speed in coop"): that changes when each copy runs its ticks, never what they do, so a
# vote needs no order and may come at any moment. So that everyone sees the same moment, a copy that gets ahead of the
# slowest one (a slower computer, a vote that took a while to arrive) runs slower until they meet again. The base of a player who left is
# built on every copy as the round starts, from the same battle and by the same rules. After every round each
# guest sends a fingerprint of its battle (round, towers, gold, buildings, units); the host counts any that differ
# (`desyncs`). The host's battle result is the one the run uses.
#
# Play again (Evan, 2026-12-24: "Yes, add the button"): after a run everyone still here can go back to the room, each when they are done
# with the end screen. The first press opens the room again (net_room.gd again); whoever pressed waits there and picks a commander, and
# the next run starts as the first one did, once everyone is ready.
#
# Saving (Evan, 2026-12-24: "Allow coop games to be saved and resumed at a later date with the same people. Auto save after each
# encounter. The host should be the one who has the save"): the host's copy writes the run's file (coop_saves.gd) when the whole team is
# done with a stop, before the votes for the next one count, and as a battle ends, with the rewards still to pick, so a lost battle stays
# lost. A battle or a stop left half way starts over, as it was. The run's end removes the file. host_saved() opens a room for a saved run.
#
# Messages (besides the room's own, see net_room.gd):
#   guest -> host: act {name, args, pv}, bact {b, r, a, args}, bready {b, r, on}, bsum {b, r, ph, h}, speed {v}, bat {b, at}, again
#   host -> guest: view {v, pv}, bstart {b, setup, names, away}, bdo {b, seq, r, p, a, args}, bround {b, seq, r, away},
#                  saved {at}, bno {b, a}, bteam {b, r, ready, away}, speeds {votes, on}, bpace {b, at}
extends Node

const Coop := preload("res://godot/run/coop.gd")
const Run := preload("res://godot/run/run.gd")
const Sim := preload("res://godot/sim/sim.gd")
const Room := preload("res://godot/net/net_room.gd")
const Enet := preload("res://godot/net/enet_transport.gd")
const SteamT := preload("res://godot/net/steam_transport.gd")
const Saves := preload("res://godot/net/coop_saves.gd")

signal lobby_changed                                     # the room's players or code changed (before the run)
signal view_changed(v: Dictionary)                       # this player's view of the run
signal battle_started(setup: Dictionary, info: Dictionary)
signal battle_team_changed                               # who is ready in the battle, who left
signal saved                                             # the host's computer has the run as it is now
signal save_failed                                       # it couldn't be written (once a run)
signal ended(text: String)                               # the room is gone (closed, lost, or this player left)
signal failed(text: String)                              # couldn't host or join

var room: Room = null
var transport = null
var is_host := false
var me := -1
var _seat := -1                    # guest: the player number the room gave last; the one of a run (me) stays until its end screen closes
var names: Array = []
var lobby_ready: Array = []
var lobby_leaders: Array = []      # the commander each player leads with, by player number
var my_leader := ""                # the one picked on this copy; sent as soon as the room is open
var code := ""
var kind := ""                     # "enet" or "steam"
var coop: Dictionary = {}          # host only: the co-op state
var view: Dictionary = {}          # this player's latest view
var pv = 0                         # host: [per player]; guest: the step counter the host last sent
var _pend := 0                     # guest: when the last action went out (one at a time)
var _key := ""
var seed_override = null           # tests: the run's seed
var steam: Node = null             # tests: another SteamService than the game's own
var room_silent := 15.0            # seconds of silence before a player counts as gone (tests shorten it)
var started := false
var over := false                  # the room ended

# the saved run
var saves: Saves = null            # host: where its saves lie; the game's own save folder unless a test says otherwise
var save_id := ""                  # host: this run's file
var saved_at := []                 # the last save: [stops made, "vote" or, with a battle's rewards to pick, "prep"]; empty while there is none
var public := false                # a Steam room anyone can find
var identity = null                # tests: another {key, steam} than this copy's own
var _seats: Array = []             # host: who plays, by player number: {name, steam, key}
var _resumed: Dictionary = {}      # host: the saved run this room is for (coop_saves.gd open)
var _left_at := -1                 # host: the stop at which somebody last left
var _failed_once := false

# the current battle (lockstep)
var battle := {}                   # {b, ctl, seq, ops: [], reqs: [], ready: {round: [bool]}, away: [], sums: {}, own_sums: {}}
var desyncs := 0
var battle_hashes: Array = []      # "b/round/phase hash" for every finished round on this copy (tests compare them)

# the speed vote. Everyone starts on ×1 and a vote stands for the rest of the run, so nobody has to vote and everybody always has one
const SPEEDS := [1, 2, 4]
var speed_votes: Array = []        # by player number, as the host has them
var team_speed := 1                # what the votes come to; the host works it out
var _my_speed := 0                 # guest: a vote on its way to the host (0: none)

# keeping together in a fight: how far ahead of the slowest copy this one may be, in seconds
const PACE_EVERY := 0.2            # how often the copies say how far they are
const PACE_FREE := 1.0             # up to here is only the messages' way
const PACE_FULL := 2.0             # from here on this copy runs at PACE_LEAST of the speed. It never stands still, so nothing can hang on it
const PACE_LEAST := 0.25
var paced := true                  # tests that run battles faster than the clock switch it off
var _pace_t := 0.0

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS

# ---------- hosting and joining ----------
func host_enet(name: String, port: int = Enet.DEFAULT_PORT) -> void:
	kind = "enet"
	var t = Enet.new()
	_open_room(name, t, true)
	t.host(port, Room.MAX - 1)

func join_enet(name: String, address: String) -> void:
	kind = "enet"
	var t = Enet.new()
	_open_room(name, t, false)
	t.join(address)

func host_steam(name: String, for_all := false) -> void:
	kind = "steam"
	public = for_all
	var t = SteamT.new(_steam_service())
	_open_room(name, t, true)
	t.host(Room.new_code(), public)

# a room for a saved run, opened the way it was played; without Steam, on the local network. OK, or why it can't be (coop_saves.gd)
func host_saved(name: String, id: String, port: int = Enet.DEFAULT_PORT) -> String:
	var r: Dictionary = _saves().open(id)
	if r.why != Saves.OK: return r.why
	_resumed = r
	if r.head.kind == "steam" and SteamT.available(_steam_service()): host_steam(name, r.head.public)
	else: host_enet(name, port)
	return r.why

func join_steam_code(name: String, room_code: String) -> void:
	kind = "steam"
	var t = SteamT.new(_steam_service())
	_open_room(name, t, false)
	code = Room.clean_code(room_code)
	if code.length() != 4:
		_fail.call_deferred("Room codes have 4 letters."); return
	t.join_code(code)

func join_steam_lobby(name: String, lobby_id: int) -> void:
	kind = "steam"
	var t = SteamT.new(_steam_service())
	_open_room(name, t, false)
	t.join_lobby(lobby_id)

func steam_invite(friend: int) -> bool:
	return transport != null and kind == "steam" and transport.invite(friend)

# the Steam lobby this room is in; 0 without one
func steam_lobby() -> int:
	return transport.lobby_id if transport != null and kind == "steam" else 0

func _saves() -> Saves:
	if saves == null: saves = Saves.new(_steam_service().save_dir.path_join("coop"))
	return saves

func _who_am_i() -> Dictionary:
	if identity != null: return identity
	var gs := get_node_or_null("/root/GameSettings")
	var svc := _steam_service()
	return {"key": gs.coop_key() if gs != null else "", "steam": svc.get_player_id() if svc != null else 0}

func _steam_service() -> Node:
	return steam if steam != null else get_node_or_null("/root/SteamService")

func _fail(text: String) -> void:
	if over: return
	over = true
	failed.emit(text)
	_shut()

func _open_room(name: String, t, host: bool) -> void:
	transport = t
	is_host = host
	room = Room.new()
	room.name = "Room"
	room.SILENT = room_silent
	room.id = _who_am_i()
	if host: room.saved = _resumed.get("head", {})
	add_child(room)
	room.lobby.connect(_on_lobby)
	room.message.connect(_on_message)
	room.gone.connect(_on_gone)
	room.me.connect(func(p): _seat = p; if not started: me = p)
	room.closed.connect(_on_closed)
	room.error.connect(_fail)
	if host:
		me = 0
		names = [Room.clean_name(name)]
		room.host_room(name, t)
	else:
		room.join_room(name, t)

func _on_lobby(n: Array, c: String, r: Array, led: Array) -> void:
	lobby_leaders = led.map(leader_id)
	if not started and my_leader != "" and room.saved.is_empty() and me >= 0 and me < led.size() and led[me] != my_leader: room.set_leader(my_leader)
	names = n.duplicate()
	lobby_ready = r.duplicate()
	code = c
	lobby_changed.emit()

func set_lobby_ready(on: bool) -> void:
	if room != null and not is_host:
		room.set_ready(on)

# until someone picks, and for a name this version doesn't know: the first of them
static func leader_id(who) -> String:
	return str(who) if Run.GD.commander(who) != null else str(Run.COMMANDERS()[0].id)

func lead(who: String) -> void:
	my_leader = who
	if room != null and not started and room.saved.is_empty(): room.set_leader(who)

func can_start() -> bool:
	if not is_host or started or names.size() < 2:
		return false
	for i in range(1, lobby_ready.size()):
		if not lobby_ready[i]: return false
	return true

func start_run() -> bool:
	if not can_start():
		return false
	names = room.start()
	if kind == "steam": transport.lock()
	started = true
	_seats = room.players.map(func(x): return {"name": x.name, "steam": x.steam, "key": x.key})
	if _resumed.is_empty():
		coop = Coop.newCoop(seed_override if seed_override != null else randi() % 1000000000, names, room.leaders().map(leader_id))
		_new_save()
	else:
		coop = _resumed.coop
		coop.names = names.duplicate()
		save_id = _resumed.head.id
	pv = names.map(func(_x): return 0)
	speed_votes = names.map(func(_x): return 1)
	_changed()
	if not _resumed.is_empty():
		_resumed = {}
		_tell_saved()   # it lies there as it is
	return true

# the run is over on this copy, and its room still open
func run_over() -> bool:
	return started and not over and view.get("coop", {}).get("phase") == "over"

# Play again: this player goes back to the room, where nothing is left of the run
func play_again() -> void:
	if not run_over(): return
	if view.commander != null: my_leader = view.commander   # still picked, also after a resumed run
	started = false
	coop = {}; view = {}; battle = {}
	pv = 0; _pend = 0; _key = ""
	speed_votes = []; team_speed = 1; _my_speed = 0
	desyncs = 0; battle_hashes = []
	save_id = ""; saved_at = []; _left_at = -1   # the next run gets a save of its own
	if is_host:
		_open_again(0); return
	me = _seat
	names = []   # the host's answer brings the room as it is now
	room.send({"t": "again"})

func _open_again(p: int) -> void:
	if room.started and kind == "steam": transport.unlock()
	room.again(p)

# someone has pressed Play again, while this copy may still be on its end screen
func _open_since_run() -> bool:
	return not room.was.is_empty() and room.was.max() >= 0

# after a run, by its player numbers: who has left, and who has pressed Play again
func after_run() -> Dictionary:
	var c: Dictionary = view.get("coop", {})
	if c.is_empty(): return {"left": [], "back": []}
	var open := _open_since_run()
	return {"left": range(c.n).map(func(p): return not p in room.was if open else bool(c.away[p])),
		"back": range(c.n).map(func(p): return open and p in room.was and bool(room.back[room.was.find(p)]))}

# ---------- saving (host) ----------
# a run that begins gets a file of its own, so it never replaces another one
func _new_save() -> void:
	save_id = Saves.new_id()
	saved_at = []
	_left_at = -1
	_failed_once = false

func _save() -> void:
	if save_id == "": return
	if not _saves().write(save_id, coop, _seats, kind, public, Room.version()):
		push_warning("co-op: the run couldn't be saved")
		if not _failed_once: save_failed.emit()
		_failed_once = true
		return
	_tell_saved()

func _tell_saved() -> void:
	saved_at = [coop.visited.size(), coop.phase]
	room.all({"t": "saved", "at": saved_at})
	saved.emit()

# the whole team is done with a stop. When somebody left during it, the game has just picked for them: the save stays as it was before,
# so a team that stops here finds that friend's picks still open
func _stop_done() -> void:
	if saved_at.is_empty() or _left_at != coop.visited.size(): _save()

# a battle ended, won or lost: it can't be fought again
func _battle_over(won: bool) -> void:
	Coop.finishBattle(coop, won)
	if coop.phase == "over":
		_saves().remove(save_id)
		save_id = ""
		saved_at = []
	else: _save()

# where the team would be again if the run stopped now: "" (nowhere: nothing is saved), "here", "rewards" (the last battle's), before this
# "battle" or "stop", or "earlier": before the last stop, which wasn't saved because somebody left during it (_stop_done)
func would_resume() -> String:
	if view.is_empty() or view.coop.phase == "over" or saved_at.is_empty(): return ""
	var phase: String = view.coop.phase
	if saved_at[1] == "prep": return "rewards"
	var since: int = view.visited.size() - int(saved_at[0])
	if since == 0: return "here"
	if since > 1 or phase == "vote": return "earlier"
	return "battle" if phase in ["loadout", "battle"] else "stop"

# leaving: the host's leaving closes the room for everyone; anyone else's part plays on by itself
func leave() -> void:
	if over: return
	over = true
	_shut()
	ended.emit("")

func _shut() -> void:
	if room != null:
		room.close()
	battle = {}

func _on_closed(text: String) -> void:
	if over: return
	if would_resume() != "": text += " The run is saved on %s's computer." % battle_names()[0]
	over = true
	battle = {}
	ended.emit(text)

# ---------- the run ----------
# this player's action on their run; the answer comes back as view_changed
func act(name: String, args: Array = []) -> bool:
	if over or not started and is_host: return false
	if is_host:
		if Coop.act(coop, 0, name, args, _stop_done):
			_changed(); return true
		return false
	if _pend and Time.get_ticks_msec() - _pend < 2500:
		return false  # one action at a time, so a double tap can't take two rewards
	_pend = Time.get_ticks_msec()
	room.send({"t": "act", "name": name, "args": args, "pv": pv})
	return true

func _changed() -> void:
	var k := "%s/%s/%d" % [coop.phase, str(coop.at), int(coop.battle)]
	if k != _key:
		_key = k
		pv = pv.map(func(v): return v + 1)   # a new step: old taps from the last one no longer count
	if coop.phase == "battle" and battle.is_empty():
		_start_battle()
	for p in range(1, coop.n):
		if not coop.away[p]:
			room.to(p, {"t": "view", "v": Coop.view(coop, p), "pv": pv[p]})
	_set_view(Coop.view(coop, 0))

func _set_view(v: Dictionary) -> void:
	view = v
	view_changed.emit(v)

func _on_message(p: int, m: Dictionary) -> void:
	var t := str(m.get("t", ""))
	if is_host:
		if t == "again":
			if not room.started or coop.get("phase") == "over": _open_again(p)
			return
		if not started or _open_since_run(): return   # the room is open again: the numbers are new ones
		match t:
			"act":
				if typeof(m.get("pv")) == TYPE_INT and m.pv == pv[p] and Coop.act(coop, p, str(m.get("name", "")), m.get("args", []), _stop_done):
					pv[p] += 1
					_changed()
				else:   # refused or out of date: send the current view back
					room.to(p, {"t": "view", "v": Coop.view(coop, p), "pv": pv[p]})
			"bact": _host_bact(p, m)
			"bready": _host_bready(p, m)
			"bsum": _host_bsum(p, m)
			"speed": _host_speed(p, m.get("v"))
			"bat":
				if not battle.is_empty() and m.get("b") == battle.b and typeof(m.get("at")) == TYPE_FLOAT: battle.at[p] = m.at
	elif started or t == "view" and m.v.coop.phase != "over":   # the rest is the last run's, sent before the host knew this player is done with it
		match t:
			"view":
				if not started: room.was = []
				started = true
				pv = m.pv
				_pend = 0
				_set_view(m.v)
			"saved":
				saved_at = m.at
				saved.emit()
			"bstart": _guest_bstart(m)
			"bdo", "bround": _guest_op(m)
			"bno":
				if not battle.is_empty() and m.get("b") == battle.b and battle.ctl != null: battle.ctl.net_refused(str(m.get("a", "")))
			"bteam":
				if not battle.is_empty() and m.get("b") == battle.b:
					battle.ready[int(m.r)] = m.ready
					battle.away = m.away
					battle_team_changed.emit()
			"speeds":
				speed_votes = m.votes
				team_speed = int(m.on)
				if me >= 0 and me < speed_votes.size() and speed_votes[me] == _my_speed: _my_speed = 0
				battle_team_changed.emit()
			"bpace":
				if not battle.is_empty() and m.get("b") == battle.b: battle.pace = float(m.at)

func _on_gone(p: int) -> void:
	if over or not started or coop.is_empty(): return
	_left_at = coop.visited.size()
	Coop.setAway(coop, p, true, _stop_done)
	_count_speed()
	if not battle.is_empty():
		battle.away[p] = true
		_host_check_ready()
		_host_team()
	_changed()

# ---------- battles (lockstep) ----------
func _new_battle(b: int, away: Array) -> Dictionary:
	return {"b": b, "ctl": null, "seq": 0, "ops": [], "reqs": [], "ready": {}, "away": away.duplicate(), "sums": {}, "own_sums": {},
		"done": false, "won": null, "at": {}, "said": -1.0, "pace": INF}   # at: how far each guest is (host); pace: how far the slowest copy is

func _start_battle() -> void:
	var s = Coop.battleSetup(coop)
	if s == null: return
	battle = _new_battle(int(coop.battle), coop.away)
	room.all({"t": "bstart", "b": battle.b, "setup": s, "names": coop.names, "away": coop.away})
	battle_started.emit(s, {"b": battle.b, "p": 0, "names": coop.names.duplicate(), "away": coop.away.duplicate(), "host": true})

func _guest_bstart(m: Dictionary) -> void:
	battle = _new_battle(int(m.b), m.away)
	var s: Dictionary = m.setup
	_register_defs(s)
	battle_started.emit(s, {"b": battle.b, "p": me, "names": m.names, "away": m.away, "host": false})

# retagged buildings have their own definitions ("base#-#Faction#Element"): every copy registers them from the ids
static func _register_defs(s: Dictionary) -> void:
	var ids: Array = s.get("playerIds", []).duplicate()
	for c in s.get("opts", {}).get("coop", []):
		ids.append_array(c.get("ids", []))
	for id in ids:
		Run.defForId(id)

# the battle screen's controller for this battle (main.gd hands it over when the screen starts)
func attach(ctl) -> void:
	if battle.is_empty(): return
	battle.ctl = ctl
	ctl.net = self
	ctl.coop_names = battle_names()
	ctl.phase_changed.connect(_on_phase)
	if not battle_team_changed.is_connected(_tell_battle): battle_team_changed.connect(_tell_battle)
	_tell_battle()   # the first drawing came before this: it showed a teammate who left as still there
	_pump()

# the battle screen shows who is ready and who left
func _tell_battle() -> void:
	if not battle.is_empty() and battle.ctl != null and not battle.ctl.st.is_empty(): battle.ctl.changed.emit()

func battle_names() -> Array:
	return coop.names.duplicate() if is_host else view.get("coop", {}).get("names", names).duplicate()

func _round() -> int:
	return int(battle.ctl.st.round) if battle.get("ctl") != null and not battle.ctl.st.is_empty() else 1

func _in_build(r: int) -> bool:
	var c = battle.get("ctl")
	return c != null and not c.st.is_empty() and c.st.phase == "build" and int(c.st.round) == r

# the controller asks: a building action of this player, or "ready" for the round
func battle_request(a: String, args: Array) -> void:
	if battle.is_empty() or battle.ctl == null: return
	var r := _round()
	if a == "ready":
		var on := not battle_is_ready()
		_ready_list(r)[me] = on
		if is_host:
			_host_check_ready(); _host_team()
		else:
			room.send({"t": "bready", "b": battle.b, "r": r, "on": on})
		battle_team_changed.emit()
		return
	if is_host:
		battle.reqs.append({"p": 0, "r": r, "a": a, "args": args})
		_pump()
	else:
		room.send({"t": "bact", "b": battle.b, "r": r, "a": a, "args": args})

func _ready_list(r: int) -> Array:
	if not battle.ready.has(r):
		var l := []
		for i in battle.away.size(): l.append(false)
		battle.ready[r] = l
	return battle.ready[r]

func battle_is_ready() -> bool:
	if battle.is_empty() or me < 0: return false
	var l: Array = _ready_list(_round())
	return me < l.size() and bool(l[me])

# [ready players, players still in]
func battle_ready_count() -> Array:
	if battle.is_empty(): return [0, 0]
	var l: Array = _ready_list(_round())
	var n := 0; var live := 0
	for i in l.size():
		if battle.away[i]: continue
		live += 1
		if l[i]: n += 1
	return [n, live]

# who is ready for this round and who has left, by player number (the battle's partner rows show it)
func battle_team() -> Dictionary:
	if battle.is_empty(): return {"ready": [], "away": []}
	return {"ready": _ready_list(_round()), "away": battle.away}

# ---------- the speed of the fight ----------
# the speed with the most votes; a tie goes to the slower one, so with two players both have to want the faster speed.
# A player who left has no vote
static func tally(votes: Array, away: Array) -> int:
	var best := 1; var most := 0
	for v in SPEEDS:
		var n := range(votes.size()).filter(func(p): return votes[p] == v and not (p < away.size() and away[p])).size()
		if n > most: best = v; most = n
	return best

# this player's vote
func vote_speed(v: int) -> void:
	if over or not started or not v in SPEEDS or v == my_speed(): return
	if is_host: _host_speed(0, v); return
	_my_speed = v
	room.send({"t": "speed", "v": v})
	battle_team_changed.emit()   # it shows at once; the fight changes when the host says so

func my_speed() -> int:
	if _my_speed: return _my_speed
	return int(speed_votes[me]) if me >= 0 and me < speed_votes.size() else 1

# {votes, on}: every player's vote by player number (0: they left), and the speed the fight runs at
func battle_speeds() -> Dictionary:
	var gone: Array = battle.get("away", [])
	var votes := range(gone.size()).map(func(p): return 0 if gone[p] else (int(speed_votes[p]) if p < speed_votes.size() else 1))
	if me >= 0 and me < votes.size(): votes[me] = my_speed()
	return {"votes": votes, "on": team_speed}

func _host_speed(p: int, v) -> void:
	if typeof(v) != TYPE_INT or not v in SPEEDS or p >= speed_votes.size() or coop.away[p]: return
	speed_votes[p] = v
	_count_speed()

func _count_speed() -> void:
	team_speed = tally(speed_votes, coop.away)
	room.all({"t": "speeds", "votes": speed_votes, "on": team_speed})
	battle_team_changed.emit()

# how fast this copy runs its fight just now: the team's speed, less while it is ahead of the slowest copy
func battle_pace() -> float:
	if not paced or battle.is_empty() or battle.ctl == null: return team_speed
	var ahead: float = (battle_at() - battle.pace) / team_speed   # in seconds of real time
	return team_speed * clampf(remap(ahead, PACE_FREE, PACE_FULL, 1.0, PACE_LEAST), PACE_LEAST, 1.0)

# how far into the battle this copy is, in seconds of battle time
func battle_at() -> float:
	var st: Dictionary = battle.ctl.st
	if st.is_empty(): return 0.0
	if st.phase == "over": return INF   # nobody waits for a copy that is done
	return (int(st.round) - 1) * Sim.C("roundTime") + (float(st.t) if st.phase == "combat" else 0.0)

func _tell_pace(dt: float) -> void:
	_pace_t += dt
	if _pace_t < PACE_EVERY: return
	_pace_t = 0.0
	if not is_host:
		if battle.said != battle_at():
			battle.said = battle_at()
			room.send({"t": "bat", "b": battle.b, "at": battle.said})
		return
	var slowest := battle_at()
	for p in range(1, battle.away.size()):
		if not battle.away[p]: slowest = minf(slowest, battle.at.get(p, 0.0))
	if slowest != battle.pace:
		battle.pace = slowest
		room.all({"t": "bpace", "b": battle.b, "at": slowest})

func _host_bact(p: int, m: Dictionary) -> void:
	if battle.is_empty() or m.get("b") != battle.b or typeof(m.get("r")) != TYPE_INT: return
	battle.reqs.append({"p": p, "r": m.r, "a": str(m.get("a", "")), "args": m.get("args", [])})
	_pump()

func _host_bready(p: int, m: Dictionary) -> void:
	if battle.is_empty() or m.get("b") != battle.b or typeof(m.get("r")) != TYPE_INT: return
	if int(m.r) < _round() and battle.ctl != null and battle.ctl.st.phase != "build": return
	var l: Array = _ready_list(int(m.r))
	if p < l.size(): l[p] = bool(m.get("on", false))
	_host_check_ready()
	_host_team()

func _host_team() -> void:
	if battle.is_empty(): return
	var r := _round()
	room.all({"t": "bteam", "b": battle.b, "r": r, "ready": _ready_list(r), "away": battle.away})
	battle_team_changed.emit()

func _host_check_ready() -> void:
	if battle.is_empty() or battle.ctl == null: return
	var r := _round()
	if not _in_build(r): return
	# whoever still has a building to place again isn't ready, also when their Ready was on its way before they had it in hand
	# (what a player who left was moving is put back as the round starts)
	var l := _ready_list(r)
	var early := range(l.size()).filter(func(p): return l[p] and not battle.away[p] and Sim.heldOf(battle.ctl.st.sides[2 * p]).size())
	if early.size():
		for p in early: l[p] = false
		_host_team()
	var c: Array = battle_ready_count()
	if c[1] == 0 or c[0] < c[1]: return
	battle.seq += 1
	room.all({"t": "bround", "b": battle.b, "seq": battle.seq, "r": r, "away": battle.away})
	battle.ctl.apply_round(battle.away)
	battle_team_changed.emit()

func _guest_op(m: Dictionary) -> void:
	if battle.is_empty() or m.get("b") != battle.b: return
	battle.ops.append(m)
	_pump()

# applies whatever can be applied now: the host its queued requests, a guest the host's ordered actions
func _pump() -> void:
	if battle.is_empty() or battle.ctl == null: return
	var ctl = battle.ctl
	if is_host:
		var keep := []
		for q in battle.reqs:
			var r: int = q.r
			if _in_build(r):
				var ok: bool = ctl.apply_net(2 * int(q.p), q.a, q.args)
				if ok:
					battle.seq += 1
					room.all({"t": "bdo", "b": battle.b, "seq": battle.seq, "r": r, "p": q.p, "a": q.a, "args": q.args})
				elif q.p != 0:
					room.to(q.p, {"t": "bno", "b": battle.b, "a": q.a})
			elif r < _round() or ctl.st.phase == "over":
				if q.p != 0: room.to(q.p, {"t": "bno", "b": battle.b, "a": "late"})
			else:
				keep.append(q)   # the host's own battle hasn't reached that build phase yet
		battle.reqs = keep
		return
	battle.ops.sort_custom(func(x, y): return int(x.seq) < int(y.seq))
	while not battle.ops.is_empty():
		var op: Dictionary = battle.ops[0]
		var r := int(op.r)
		if not _in_build(r):
			if ctl.st.phase == "over" or r < _round():
				battle.ops.pop_front(); continue   # can't happen when in step; skipped
			break
		battle.ops.pop_front()
		if op.t == "bround":
			_ready_list(r).fill(false)
			ctl.apply_round(op.away)
		else:
			ctl.apply_net(2 * int(op.p), str(op.a), op.args)

func _process(dt: float) -> void:
	if not battle.is_empty() and battle.ctl != null:
		_pump()
		if is_host: _host_check_ready()
	if not battle.is_empty() and battle.ctl != null and room != null and not over: _tell_pace(dt)

# the round ended (or the battle did): fingerprints, and on the host the run moves on at once
func _on_phase(_from: String, to: String) -> void:
	if battle.is_empty() or battle.ctl == null: return
	var st: Dictionary = battle.ctl.st
	if to == "build" or to == "over":
		var h := battle_hash(st)
		var key := "%d/%s" % [int(st.round), to]
		battle_hashes.append("%d/%s %s" % [battle.b, key, h])
		if is_host:
			battle.own_sums[key] = h
			for p in battle.sums.get(key, {}):
				if battle.sums[key][p] != h: desyncs += 1
		else:
			room.send({"t": "bsum", "b": battle.b, "r": int(st.round), "ph": to, "h": h})
	if to == "build":
		_pump()
		if is_host: _host_team()
	if to == "over" and is_host and not battle.done:
		battle.done = true
		var won: bool = st.winner == 0 and not st.get("quit", false)
		battle.won = won
		_battle_over(won)
		_changed()

func _host_bsum(p: int, m: Dictionary) -> void:
	if battle.is_empty() or m.get("b") != battle.b: return
	var key := "%d/%s" % [int(m.get("r", 0)), str(m.get("ph", ""))]
	if battle.own_sums.has(key):
		if battle.own_sums[key] != str(m.get("h", "")):
			desyncs += 1
			push_warning("co-op: player %d's battle is out of step with the host's at %s" % [p, key])
	else:
		if not battle.sums.has(key): battle.sums[key] = {}
		battle.sums[key][p] = str(m.get("h", ""))

# this copy's battle screen closed (its report's Continue): the run screens take over again
func battle_closed() -> void:
	if not battle.is_empty() and battle.ctl != null and battle.ctl.phase_changed.is_connected(_on_phase):
		battle.ctl.phase_changed.disconnect(_on_phase)
	if is_host and not battle.is_empty() and not battle.done and coop.phase == "battle":
		# the host left the battle early (it shouldn't happen; the quit leaves the room): settle it as a loss
		battle.done = true
		_battle_over(false)
		_changed()
	if battle.get("ctl") != null: battle.ctl.net = null
	battle = {}

# instant battles (tests, and the stand-in): the host settles the battle without a battle screen
func settle_battle(won: bool) -> void:
	if not is_host or coop.is_empty() or coop.phase != "battle": return
	battle = {}
	_battle_over(won)
	_changed()

# a fingerprint of a battle: round, phase, winner, every side's tower, gold and buildings, every unit
static func battle_hash(st: Dictionary) -> String:
	var parts := PackedStringArray([str(st.round), str(st.phase), "-" if st.winner == null else str(st.winner)])
	for s in st.sides:
		parts.append("%s,%s,%s,%d,%d" % [_hx(s.towerHp), _hx(s.towerMaxHp), _hx(s.gold), s.placed.size(), s.towerLvl] + s.towerEl + s.towerFa)
		for b in s.placed:
			parts.append("%s:%d:%s:%d,%d" % [b.def.id, b.level, b.path if b.path != null else "-", b.x, b.y] + ("/%d" % b.strip if b.strip >= 0 else ""))
	for u in st.units:
		parts.append("%d:%s:%s:%s" % [u.id, _hx(u.pos), _hx(u.lat), _hx(u.hp)])
	parts.append(str(st.rng.a))
	return "%08x" % hash("|".join(parts))

static func _hx(v) -> String:
	return PackedFloat64Array([float(v)]).to_byte_array().hex_encode()
