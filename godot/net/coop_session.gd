# One co-op run as this copy of the game takes part in it: the room (net_room.gd over ENet or Steam), the co-op state
# on the host (godot/run/coop.gd) and the view each player draws. The run flow:
# the host applies every player's actions to the one co-op state and sends each player their view; the
# others send their actions and draw the views they get. Host-authoritative throughout.
#
# Battles are lockstep, not mirrored (the host streams no unit positions): every copy runs the same battle
# on its own battle screen from the same setup, and every building action and round start goes through the host,
# which puts them in one order (seq) and sends them to everyone, so every copy applies the same actions in the same
# order between the same rounds. In a fight there is one more (IN_FIGHT): each player says what their shots of the tower go for ("aim", Evan, 2026-12-25:
# "Each player controls their own tower target"). The host applies one between two of its own ticks and sends it with the tick it stands at (n, Sim's tickN),
# and every copy applies it before that same tick. So that no copy can be past it already, a guest never runs further than the host has
# come: "bclear" says how far that is, and how many orders belong to it. A guest keeps LAG behind that, so that the messages' uneven way
# doesn't show, by running a little slower or faster (_guest_pace). The team votes on how fast it plays (Evan, 2026-12-24: "You
# should be able to vote for the combat speed in coop"): that changes when each copy runs its ticks, never what they do, so a
# vote needs no order and may come at any moment. So that everyone sees the same moment, the host runs slower while it is ahead of the
# slowest copy (a slower computer, a vote that took a while to arrive), and the guests with it, until they meet again. The base of a player who left is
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
# Endless after a win (Evan, 2026-12-31: "Once a run is won, allow them to continue the run in endless mode"): on the end screen everyone
# still here says whether they want to go on (the run's own action "goOn", coop.gd). Until then the file stays, as a won run, a friend who
# lost the connection can come back, and the first Play again ends the run for good.
#
# A player who is missing (Evan, 2026-12-24: "the game should be paused automatically when a player disconnects and only replaced by Ai if the
# other players all agree to continue without waiting. If a player returns, the ai stops playing for them"):
# - The host's copy keeps `missing`: who left, lost the connection or is on the way back in. While there is anyone, the run and the fight stand
#   still on every copy (held). A fight can stop anywhere: each copy's ticks are the same whenever they run.
# - Everyone who is here may agree to go on. Once all of them have, coop.away is set for the missing ones and the game plays for them
#   (ally_ai.gd; in battle from the next round on, _stand_in, when their tower's target goes back to the nearest too). Another player going missing asks again. A saved run asks the same in its room.
# - Whoever comes back gets their seat, their view, and during a battle its setup with every action so far (battle.log): their copy plays
#   the battle through from the start as fast as it can (catch_up), which gives the same battle as everywhere, and says `caught`. From then on
#   they play again: at once in a building phase, after the round when a fight is on. Until then the team stays paused, or the game goes on
#   playing for them.
# - A copy that hears nothing from the host stands still too (host_quiet); main.gd joins again when the connection is gone.
#
# Messages (besides the room's own, see net_room.gd):
#   guest -> host: act {name, args, pv}, bact {b, r, a, args}, bready {b, r, on}, bsum {b, r, ph, h}, speed {v}, bat {b, at}, again, goon {on},
#                  caught {b}
#   host -> guest: view {v, pv}, bstart {b, setup, names, away} and for someone back in {log, n}, bdo {b, seq, r, p, a, args, and n for one in a fight}, bround {b, seq, r, away},
#                  saved {at}, bno {b, a}, bteam {b, r, ready, away}, speeds {votes, on}, bclear {b, n, seq, on}, hold {h}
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
signal hold_changed                                      # the team waits for somebody, or no longer does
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
var lobby_leaders: Array = []      # the commander each player leads with, or Run.RANDOM, by player number
var my_leader := ""                # the one picked on this copy; sent as soon as the room is open
var draw_seen := false             # Random was picked, and this run has shown who it became (main.gd _show_drawn)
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
var _back_in_room := false         # Play again was pressed, and the next run hasn't begun

# the saved run
var saves: Saves = null            # host: where its saves lie; the game's own save folder unless a test says otherwise
var save_id := ""                  # host: this run's file
var saved_at := []                 # the last save: [stops made (over every map of an Endless run), "vote" or, with a battle's rewards to pick, "prep"]; empty while there is none
var joined := {}                   # guest: how this room was joined, to join it again: {kind, to: the Steam lobby or the address, name}
var public := false                # a Steam room anyone can find
var identity = null                # tests: another {key, steam} than this copy's own
var _seats: Array = []             # host: who plays, by player number: {name, steam, key}
var _resumed: Dictionary = {}      # host: the saved run this room is for (coop_saves.gd open)
var _left_at := -1                 # host: the stop at which somebody last left
var _failed_once := false

# waiting for somebody
var missing: Dictionary = {}       # host: player number -> "left", "lost" or "back" (their copy is catching up)
var _agreed: Array = []            # host: who agrees to go on without them, by player number
var hold: Dictionary = {}          # what every copy shows: {who: [[p, how]], yes: [p], of: how many have to agree}; empty while nobody is missing
var host_quiet := false            # guest: nothing has been heard from the host for a while
var lost := false                  # guest: the connection to the host is gone, but the run isn't over

# the current battle (lockstep)
var battle := {}                   # {b, ctl, seq, ops: [], reqs: [], ready: {round: [bool]}, away: [], sums: {}, own_sums: {}}
var desyncs := 0
var battle_hashes: Array = []      # "b/round/phase hash" for every finished round on this copy (tests compare them)

# the speed vote. Everyone starts on ×1 and a vote stands for the rest of the run, so nobody has to vote and everybody always has one
const SPEEDS := [1, 2, 4]
var speed_votes: Array = []        # by player number, as the host has them
var team_speed := 1                # what the votes come to; the host works it out
var _my_speed := 0                 # guest: a vote on its way to the host (0: none)

# keeping together in a fight: how far ahead of the slowest copy the host may be, in seconds
const PACE_EVERY := 0.2            # how often the guests say how far they are
const PACE_FREE := 1.2             # up to here is only LAG and the messages' way
const PACE_FULL := 2.2             # from here on the host runs at PACE_LEAST of the speed. It never stands still, so nothing can hang on it
const PACE_LEAST := 0.25
# and how far the guests stay behind what the host has told them of, in seconds
const CLEAR_EVERY := 0.1           # how often the host says how far it is
const CLEAR_TICKS := 8             # or sooner, after this many ticks
const LAG := 0.3
const LAG_FREE := 0.1              # this much either way is as good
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
	joined = {"kind": kind, "to": address, "name": name}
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
	room.returned.connect(_on_returned)
	room.quiet.connect(_on_quiet)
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
	if is_host and not started and _all_agree(): start_run()

# a saved run's room: who isn't here yet
func not_here() -> Array:
	return range(room.here.size()).filter(func(p): return not room.here[p]) if room != null and not room.saved.is_empty() else []

# this player agrees to start without them, or takes it back. The run starts once everyone who is here agrees
func agree_start(on: bool) -> void:
	if room != null and not started: room.set_agree(on)

func _all_agree() -> bool:
	return not not_here().is_empty() and range(room.here.size()).all(func(p): return not room.here[p] or room.agreed[p])

func set_lobby_ready(on: bool) -> void:
	if room != null and not is_host:
		room.set_ready(on)

# until someone picks, and for a name this version doesn't know: the first of them
static func leader_id(who) -> String:
	return str(who) if str(who) == Run.RANDOM or Run.GD.commander(who) != null else str(Run.COMMANDERS()[0].id)

func lead(who: String) -> void:
	my_leader = who
	if room != null and not started and room.saved.is_empty(): room.set_leader(who)

# host: whether the run will be an Endless one. The others see it in the room (room.endless)
func set_endless(on: bool) -> void:
	if room != null and not started and room.saved.is_empty(): room.set_endless(on)

func can_start() -> bool:
	if not is_host or started or names.size() < 2:
		return false
	if not not_here().is_empty(): return _all_agree()
	for i in range(1, lobby_ready.size()):
		if not lobby_ready[i]: return false
	return true

func start_run() -> bool:
	if not can_start():
		return false
	var absent := not_here()
	names = room.start()
	if kind == "steam": transport.lock()
	started = true
	_seats = room.players.map(func(x): return {"name": x.name, "steam": x.steam, "key": x.key})
	if _resumed.is_empty():
		coop = Coop.newCoop(seed_override if seed_override != null else randi() % 1000000000, names, room.leaders().map(func(l): return Run.drawn(leader_id(l))), room.endless)   # a Random pick becomes somebody here, and every copy gets that one
		_new_save()
	else:
		coop = _resumed.coop
		coop.names = names.duplicate()
		room.endless = Run.endless(coop) and not coop.get("won", false)   # Play again goes on with another one
		save_id = _resumed.head.id
		saved_at = [Run.floorsReached(coop), coop.phase]   # it lies there as it is
	pv = names.map(func(_x): return 0)
	speed_votes = names.map(func(_x): return 1)
	if not absent.is_empty():
		_left_at = Run.floorsReached(coop)   # what the game picks for them here isn't saved before the next stop
		Coop.startWithout(coop, absent, _stop_done)
		_door()
	_changed()
	if not _resumed.is_empty():
		_resumed = {}
		room.all({"t": "saved", "at": saved_at})
		saved.emit()
	return true

# the run is over on this copy, and its room still open
func run_over() -> bool:
	return started and not over and view.get("coop", {}).get("phase") == "over"

# the team has won, and nobody has gone back to the room yet: it can still go on in Endless
func can_go_on() -> bool:
	return started and view.get("coop", {}).get("phase") == "over" and Run.canGoOn(view) and not _open_since_run()

# this player wants to go on in Endless, or no longer does
func go_on(on: bool) -> void:
	if can_go_on(): act("goOn", [on])

# Play again: this player goes back to the room, where nothing is left of the run
func play_again() -> void:
	if not run_over(): return
	if view.commander != null and my_leader != Run.RANDOM: my_leader = view.commander   # still picked, also after a resumed run
	if is_host: _end_save()
	started = false
	_back_in_room = true
	draw_seen = false
	coop = {}; view = {}; battle = {}
	pv = 0; _pend = 0; _key = ""
	speed_votes = []; team_speed = 1; _my_speed = 0
	desyncs = 0; battle_hashes = []
	missing = {}; _agreed = []; hold = {}
	save_id = ""; saved_at = []; _left_at = -1   # the next run gets a save of its own
	if is_host:
		_open_again(0); return
	me = _seat
	names = []   # the host's answer brings the room as it is now
	room.send({"t": "again"})

# host: a won run ends for good with the first Play again
func _end_save() -> void:
	if save_id == "": return
	_saves().remove(save_id)
	save_id = ""; saved_at = []

func _open_again(p: int) -> void:
	_end_save()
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
	saved_at = [Run.floorsReached(coop), coop.phase]
	room.all({"t": "saved", "at": saved_at})
	saved.emit()

# the whole team is done with a stop. When somebody left during it, the game has just picked for them: the save stays as it was before,
# so a team that stops here finds that friend's picks still open
func _stop_done() -> void:
	if saved_at.is_empty() or _left_at != Run.floorsReached(coop): _save()

# a battle ended, won or lost: it can't be fought again
func _battle_over(won: bool) -> void:
	Coop.finishBattle(coop, won)
	if coop.phase == "over" and not Coop.canGoOn(coop):
		if room != null: room.door = false
		_saves().remove(save_id)
		save_id = ""
		saved_at = []
	else: _save()

# where the team would be again if the run stopped now: "" (nowhere: nothing is saved), "here", "rewards" (the last battle's), the start of
# this "battle", before this "stop", or "earlier": before the last stop, which wasn't saved because somebody left during it (_stop_done)
func would_resume() -> String:
	if view.is_empty() or view.coop.phase == "over" and not can_go_on() or saved_at.is_empty(): return ""
	var phase: String = view.coop.phase
	if phase == "over": return "here"   # the win, with Endless still to come
	if saved_at[1] == "prep": return "rewards"
	if saved_at[1] == "loadout": return "battle"
	var since: int = Run.floorsReached(view) - int(saved_at[0])
	if since == 0: return "here"
	if since > 1 or phase == "vote": return "earlier"
	return "stop"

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
	lost = started and not "closed" in text and (view.get("coop", {}).get("phase", "over") != "over" or can_go_on())
	if would_resume() != "" and not lost: text += " The run is saved on %s's computer." % battle_names()[0]
	over = true
	battle = {}
	ended.emit(text)

# ---------- the run ----------
# this player's action on their run; the answer comes back as view_changed
func act(name: String, args: Array = []) -> bool:
	if over or not started and is_host or held(): return false
	if is_host:
		if name == "goOn" and not can_go_on(): return false
		if Coop.act(coop, 0, name, args, _stop_done):
			_went_on(name)
			_changed(); return true
		return false
	if _pend and Time.get_ticks_msec() - _pend < 2500:
		return false  # one action at a time, so a double tap can't take two rewards
	_pend = Time.get_ticks_msec()
	room.send({"t": "act", "name": name, "args": args, "pv": pv})
	return true

# host: everyone wanted it, so the run goes on: it is saved as after any battle, with the rewards to pick
func _went_on(name: String) -> void:
	if name != "goOn" or coop.phase == "over": return
	room.door = true
	_save()

func _changed() -> void:
	var k := "%s/%s/%d" % [coop.phase, str(coop.at), int(coop.battle)]
	if k != _key:
		_key = k
		pv = pv.map(func(v): return v + 1)   # a new step: old taps from the last one no longer count
		if coop.phase == "loadout" and saved_at != [Run.floorsReached(coop), "loadout"]: _save()   # a fight begins: from here on the run goes on with this fight
	if coop.phase == "battle" and battle.is_empty():
		_start_battle()
	for p in range(1, coop.n):
		room.to(p, {"t": "view", "v": Coop.view(coop, p), "pv": pv[p]})   # nothing goes out to someone who is gone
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
				if typeof(m.get("pv")) == TYPE_INT and m.pv == pv[p] and missing.is_empty() and not coop.away[p] and Coop.act(coop, p, str(m.get("name", "")), m.get("args", []), _stop_done):
					pv[p] += 1
					_went_on(str(m.get("name", "")))
					_changed()
				else:   # refused or out of date: send the current view back
					room.to(p, {"t": "view", "v": Coop.view(coop, p), "pv": pv[p]})
			"bact": _host_bact(p, m)
			"bready": _host_bready(p, m)
			"bsum": _host_bsum(p, m)
			"speed": _host_speed(p, m.get("v"))
			"goon": _agree(p, bool(m.get("on", false)))
			"caught":
				if battle.is_empty() or m.get("b") == battle.b: _caught(p)
			"bat":
				if not battle.is_empty() and m.get("b") == battle.b and typeof(m.get("at")) == TYPE_FLOAT: battle.at[p] = m.at
	elif started or t == "view" and (m.v.coop.phase != "over" or not _back_in_room):   # the rest is the last run's, sent before the host knew this player is done with it
		match t:
			"view":
				if not started:
					room.was = []
					_back_in_room = false
					if kind == "steam": joined = {"kind": kind, "to": str(transport.lobby_id), "name": m.v.coop.names[m.v.coop.me]}
				started = true
				pv = m.pv
				_pend = 0
				_set_view(m.v)
			"saved":
				saved_at = m.at
				saved.emit()
			"hold":
				hold = m.h
				hold_changed.emit()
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
			"bclear":
				if not battle.is_empty() and m.get("b") == battle.b:
					battle.clear = int(m.n); battle.clear_seq = int(m.seq); battle.clear_on = m.on; battle.clear_t = 0.0

# ---------- somebody is missing ----------
# the run and the fight stand still on this copy
func held() -> bool:
	return host_quiet or not hold.is_empty()

func _on_gone(p: int, left: bool) -> void:
	if over or not started or coop.is_empty(): return
	if coop.phase == "over":   # nothing to wait for; the end screen shows who has left
		Coop.setAway(coop, p, true)
		if Coop.canGoOn(coop) and room.started: _door()
		_changed(); return
	_miss(p, "left" if left else "lost")

func _on_quiet(p: int, on: bool) -> void:
	if not is_host:
		host_quiet = on and started and not run_over()
		hold_changed.emit(); return
	if over or not started or coop.is_empty() or coop.phase == "over": return
	if on: _miss(p, "lost")
	elif missing.has(p) or coop.away[p]: _caught(p)   # the connection held: their copy got everything meanwhile

# p isn't there: everyone waits, unless the game plays for them already. Who had agreed to go on without somebody else is asked again
func _miss(p: int, how: String) -> void:
	_door()
	if coop.away[p]: return
	if not missing.has(p) or missing[p] == "back": _agreed = []
	missing[p] = how
	_tell_hold()

func _here() -> Array:
	return range(coop.n).filter(func(p): return not missing.has(p) and not coop.away[p])

func _tell_hold() -> void:
	if missing.is_empty(): _agreed = []
	hold = {} if missing.is_empty() else {"who": missing.keys().map(func(p): return [p, missing[p]]), "yes": _here().filter(func(p): return p in _agreed), "of": _here().size()}
	room.all({"t": "hold", "h": hold})
	hold_changed.emit()

# Steam lets people into the lobby only while there is a seat to come back to
func _door() -> void:
	if kind == "steam": transport.door(range(1, coop.n).any(func(p): return room.is_gone(p)))

# this player agrees to go on without waiting, or would rather wait
func agree(on: bool) -> void:
	if over or hold.is_empty(): return
	if is_host: _agree(0, on)
	else: room.send({"t": "goon", "on": on})

func i_agree() -> bool: return me in hold.get("yes", [])

func _agree(p: int, on: bool) -> void:
	if missing.is_empty() or not p in _here(): return
	_agreed.erase(p)
	if on: _agreed.append(p)
	if not _here().all(func(q): return q in _agreed):
		_tell_hold(); return
	_left_at = Run.floorsReached(coop)
	for q in missing.keys():
		if missing[q] == "back": continue   # they are nearly there
		missing.erase(q)
		Coop.setAway(coop, q, true, _stop_done)
		if not battle.is_empty(): battle.away[q] = true
	_count_speed()
	_tell_hold()
	_team_changed()

func _team_changed() -> void:
	if not battle.is_empty():
		_host_check_ready()
		_host_team()
	_changed()

# p is back in the room: they get the run, and during a battle everything that has happened in it
func _on_returned(p: int) -> void:
	if over or not started or coop.is_empty(): return
	_door()
	if not coop.away[p] and not missing.has(p): _agreed = []   # their game started again before anyone noticed
	if not coop.away[p]:
		missing[p] = "back"
	_tell_hold()
	pv[p] += 1
	room.to(p, {"t": "view", "v": Coop.view(coop, p), "pv": pv[p]})
	if not saved_at.is_empty(): room.to(p, {"t": "saved", "at": saved_at})
	room.to(p, {"t": "speeds", "votes": speed_votes, "on": team_speed})
	if coop.phase == "battle" and not battle.is_empty() and not battle.done:
		room.loading(p)
		room.to(p, {"t": "bstart", "b": battle.b, "setup": battle.setup, "names": coop.names, "away": battle.away, "log": battle.log, "n": battle.ctl.st.tickN if battle.ctl != null else 0})
	else: _caught(p)

# p plays their own part again
func _caught(p: int) -> void:
	missing.erase(p)
	if not battle.is_empty():
		battle.away[p] = false
		battle.at[p] = maxf(battle.at.get(p, 0.0), _slowest())
	if coop.away[p]:
		Coop.setAway(coop, p, false, _stop_done)
		_count_speed()
	_tell_hold()
	_team_changed()

# ---------- battles (lockstep) ----------
# seq: the last order given (host) or applied (guest). ops: a guest's orders still to come
# setup, log (host): what a player who comes back needs; at: how far each guest is; pace: how far the slowest copy is
# late (guest): this copy is behind the others and hurries
# clear (guest): the tick the host has come to, with the orders up to clear_seq; clear_on: its fight goes on; clear_t: seconds since it said so.
#   On the host they are what it said last. off (guest): this copy's fight is under way (_guest_pace)
func _new_battle(b: int, away: Array) -> Dictionary:
	return {"b": b, "ctl": null, "seq": 0, "ops": [], "reqs": [], "ready": {}, "away": away.duplicate(), "sums": {}, "own_sums": {},
		"done": false, "won": null, "at": {}, "said": -1.0, "pace": INF, "setup": {}, "log": [], "late": false,
		"clear": 0, "clear_seq": 0, "clear_on": false, "clear_t": 0.0, "off": false}

func _start_battle() -> void:
	var s = Coop.battleSetup(coop)
	if s == null: return
	battle = _new_battle(int(coop.battle), coop.away)
	battle.setup = s
	room.loading()
	room.all({"t": "bstart", "b": battle.b, "setup": s, "names": coop.names, "away": coop.away})
	battle_started.emit(s, {"b": battle.b, "p": 0, "names": coop.names.duplicate(), "away": coop.away.duplicate(), "host": true})

func _guest_bstart(m: Dictionary) -> void:
	battle = _new_battle(int(m.b), m.away)
	var s: Dictionary = m.setup
	_register_defs(s)
	room.loading()
	battle.late = m.has("log")
	if battle.late:
		battle.ops = m.log
		battle.clear = int(m.n)
		battle.clear_seq = m.log.size()
	battle_started.emit(s, {"b": battle.b, "p": me, "names": m.names, "away": m.away, "host": false, "late": battle.late})

# guest: is this copy behind the host? An action it hasn't come to yet says so as well as the host's clock
func _behind() -> bool:
	return int(battle.ctl.st.tickN) < battle.clear or not battle.ops.is_empty()

# Back in the middle of a battle: plays it through on a controller without a screen, a few milliseconds a frame, up to where the others are.
# Returns the battle as it stands then; empty when it ended or the room closed meanwhile
func catch_up(setup: Dictionary, ctl) -> Dictionary:
	var b := battle
	b.ctl = ctl
	ctl.start(setup)
	ctl.phase_changed.connect(_on_phase)
	while is_same(battle, b) and not over:
		var until := Time.get_ticks_msec() + 24
		while Time.get_ticks_msec() < until:
			_pump()
			if ctl.st.phase != "combat": break
			for i in 8:
				if ctl.st.phase == "combat" and battle_may_tick(): Sim.tick(ctl.st, Sim.C("dt"))
			ctl._check_phase()
			if not _behind(): break
		if ctl.st.phase == "over" or not _behind(): break
		await get_tree().process_frame
	ctl.phase_changed.disconnect(_on_phase)
	if not is_same(battle, b) or over: return {}
	if ctl.st.phase == "over":
		room.send({"t": "caught", "b": b.b})
		return {}
	b.ctl = null
	return ctl.st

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

# how fast this copy runs its fight just now: the team's speed, less while it is ahead of the slowest copy, more on the way back in
func battle_pace() -> float:
	if held() and not battle.get("late", false): return 0.0
	if battle.get("late", false): return team_speed * (8.0 if _behind() else 1.0)
	if not paced or battle.is_empty() or battle.ctl == null: return team_speed
	if not is_host: return _guest_pace()
	var ahead: float = (battle_at() - battle.pace) / team_speed   # in seconds of real time
	return team_speed * clampf(remap(ahead, PACE_FREE, PACE_FULL, 1.0, PACE_LEAST), PACE_LEAST, 1.0)

# A guest stays LAG behind the host. A fight begins once the host is that far into it, so that it runs through from there on
func _guest_pace() -> float:
	var dt: float = Sim.C("dt")
	var tick: float = float(battle.ctl.st.tickN) + battle.ctl.acc / dt
	var host: float = battle.clear + (minf(battle.clear_t, LAG) * team_speed / dt if battle.clear_on else 0.0)   # and what it has run since it said so
	var lag: float = (host - tick) * dt / team_speed
	if not battle.off:
		if lag < LAG - LAG_FREE / 2 and (battle.clear_on or int(battle.ctl.st.tickN) >= battle.clear): return 0.0
		battle.off = true
	if not battle.clear_on: return team_speed   # the host's round is over: nothing left to keep away from
	if lag < LAG - LAG_FREE: return team_speed * lerpf(0.4, 1.0, clampf(lag / (LAG - LAG_FREE), 0.0, 1.0))
	if lag > LAG + LAG_FREE: return team_speed * (1.0 + minf((lag - LAG - LAG_FREE) * 0.6, 0.25 if lag < 1.5 else 2.0))
	return team_speed

# may this copy run its next tick? A guest only what the host has run, and with every order that belongs before it
func battle_may_tick() -> bool:
	if is_host or battle.is_empty() or battle.ctl == null: return true
	_pump()
	return int(battle.ctl.st.tickN) < battle.clear and battle.seq + battle.ops.size() >= battle.clear_seq

# how far into the battle this copy is, in seconds of battle time
func battle_at() -> float:
	var st: Dictionary = battle.ctl.st
	if st.is_empty(): return 0.0
	if st.phase == "over": return INF   # nobody waits for a copy that is done
	return (int(st.round) - 1) * Sim.C("roundTime") + (float(st.t) if st.phase == "combat" else 0.0)

# host: how far the slowest copy is, of those who are here
func _slowest() -> float:
	var at := battle_at() if battle.ctl != null else 0.0
	for p in range(1, battle.away.size()):
		if not battle.away[p] and not missing.has(p): at = minf(at, battle.at.get(p, 0.0))
	return at

func _tell_pace(dt: float) -> void:
	_pace_t += dt
	if _pace_t < PACE_EVERY: return
	_pace_t = 0.0
	if not is_host:
		if battle.said != battle_at():
			battle.said = battle_at()
			room.send({"t": "bat", "b": battle.b, "at": battle.said})
		return
	battle.pace = _slowest()

# host: how far its battle is, for the guests to follow. now: the round has just ended, and they needn't wait for the next word
func _tell_clear(dt: float, now := false) -> void:
	var st: Dictionary = battle.ctl.st
	if st.is_empty(): return
	battle.clear_t += dt
	var on: bool = st.phase == "combat"
	if st.tickN == battle.clear and on == battle.clear_on or not now and battle.clear_t < CLEAR_EVERY and st.tickN - battle.clear < CLEAR_TICKS: return
	battle.clear = st.tickN; battle.clear_on = on; battle.clear_t = 0.0
	room.all({"t": "bclear", "b": battle.b, "n": st.tickN, "seq": battle.seq, "on": on})

func _host_bact(p: int, m: Dictionary) -> void:
	if battle.is_empty() or m.get("b") != battle.b or typeof(m.get("r")) != TYPE_INT or typeof(m.get("args", [])) != TYPE_ARRAY: return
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
	if battle.is_empty() or battle.ctl == null or not missing.is_empty(): return
	var r := _round()
	if not _in_build(r): return
	var c: Array = battle_ready_count()
	if c[1] == 0 or c[0] < c[1]: return
	_order({"t": "bround", "b": battle.b, "r": r, "away": battle.away.duplicate()})
	battle.ctl.apply_round(battle.away)
	battle_team_changed.emit()

# the next thing that happens in the battle, for every copy
func _order(m: Dictionary) -> void:
	battle.seq += 1
	m.seq = battle.seq
	battle.log.append(m)
	room.all(m)

func _guest_op(m: Dictionary) -> void:
	if battle.is_empty() or m.get("b") != battle.b: return
	battle.ops.append(m)
	if battle.ops.size() > 1 and int(battle.ops[-2].seq) > int(m.seq): battle.ops.sort_custom(func(x, y): return int(x.seq) < int(y.seq))
	_pump()

# host: a target picked in the fight. It counts from the tick the host stands at; one that comes too late (the round is over, that
# enemy has fallen) is let go without a word on the screen
const IN_FIGHT := ["aim"]
func _host_fight(q: Dictionary) -> void:
	var st: Dictionary = battle.ctl.st
	if st.phase == "combat" and battle.ctl.apply_net(2 * int(q.p), q.a, q.args):
		_order({"t": "bdo", "b": battle.b, "r": int(st.round), "p": q.p, "a": q.a, "args": q.args, "n": st.tickN})
	elif q.p != 0: room.to(q.p, {"t": "bno", "b": battle.b, "a": q.a})

# applies whatever can be applied now: the host its queued requests, a guest the host's ordered actions
func _pump() -> void:
	if battle.is_empty() or battle.ctl == null: return
	var ctl = battle.ctl
	if is_host:
		var keep := []
		for q in battle.reqs:
			var r: int = q.r
			if str(q.a) in IN_FIGHT: _host_fight(q)
			elif _in_build(r):
				var ok: bool = ctl.apply_net(2 * int(q.p), q.a, q.args)
				if ok:
					_order({"t": "bdo", "b": battle.b, "r": r, "p": q.p, "a": q.a, "args": q.args})
				elif q.p != 0:
					room.to(q.p, {"t": "bno", "b": battle.b, "a": q.a})
			elif r < _round() or ctl.st.phase in ["combat", "over"] and r == _round():   # answered now, not when the round is over
				if q.p != 0: room.to(q.p, {"t": "bno", "b": battle.b, "a": "late"})
			else:
				keep.append(q)   # the host's own battle hasn't reached that build phase yet
		battle.reqs = keep
		return
	while not battle.ops.is_empty():
		var op: Dictionary = battle.ops[0]
		var r := int(op.r)
		var there: bool = ctl.st.phase == "combat" and ctl.st.tickN == int(op.n) if op.has("n") else _in_build(r)
		if not there:
			if ctl.st.phase == "over" or r < _round() or op.has("n") and ctl.st.tickN > int(op.n):
				battle.ops.pop_front(); battle.seq = int(op.seq); continue   # can't happen when in step; skipped
			break
		battle.ops.pop_front()
		battle.seq = int(op.seq)
		if op.t == "bround":
			_ready_list(r).fill(false)
			ctl.apply_round(op.away)
		else:
			ctl.apply_net(2 * int(op.p), str(op.a), op.args)

func _process(dt: float) -> void:
	if not battle.is_empty() and battle.ctl != null:
		_pump()
		if is_host: _host_check_ready()
		elif battle.late and not _behind() and not battle.ctl.coop_names.is_empty():   # back where the others are
			battle.late = false
			room.send({"t": "caught", "b": battle.b})
	if not battle.is_empty() and battle.ctl != null and room != null and not over:
		_tell_pace(dt)
		if is_host: _tell_clear(dt)
		else: battle.clear_t += dt

# the round ended (or the battle did): fingerprints, and on the host the run moves on at once
func _on_phase(_from: String, to: String) -> void:
	if battle.is_empty() or battle.ctl == null: return
	var st: Dictionary = battle.ctl.st
	battle.off = false
	if is_host: _tell_clear(0.0, true)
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

# a fingerprint of a battle: round, phase, winner, every side's tower, its target and next shot, gold and buildings, every unit
static func battle_hash(st: Dictionary) -> String:
	var parts := PackedStringArray([str(st.round), str(st.phase), "-" if st.winner == null else str(st.winner)])
	for s in st.sides:
		parts.append("%s,%s,%s,%d,%d" % [_hx(s.towerHp), _hx(s.towerMaxHp), _hx(s.gold), s.placed.size(), s.towerLvl] + s.towerEl + s.towerFa + ",%d,%s,%d" % [s.aim, _hx(s.towerCd), s.pet])
		for b in s.placed:
			parts.append("%s:%d:%s:%d,%d" % [b.def.id, b.level, b.path if b.path != null else "-", b.x, b.y] + ("/%d" % b.strip if b.strip >= 0 else ""))
		for b in s.stored: parts.append("%s:%d in hand" % [b.def.id, b.level])
	for u in st.units:
		parts.append("%d:%s:%s:%s" % [u.id, _hx(u.pos), _hx(u.lat), _hx(u.hp)])
	parts.append("%s %s" % [st.rng.a, st.gunRng.a])
	if st.has("blade"): parts.append("blade %d,%d,%d" % [st.blade.own, st.blade.uid, st.blade.by.id if st.blade.by != null else 0])
	return "%08x" % hash("|".join(parts))

static func _hx(v) -> String:
	return PackedFloat64Array([float(v)]).to_byte_array().hex_encode()
