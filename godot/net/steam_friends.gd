# What the co-op screen shows of Steam friends: who has the game open (to invite) and the rooms they are in (to join). It asks Steam
# every few seconds and works without Steam's overlay. A friend whose Steam status is offline or invisible doesn't show;
# they can still type the room code.
extends RefCounted

const T := preload("res://godot/net/steam_transport.gd")

signal changed

const EVERY := 3.0

var playing: Array = []            # [{id, name, lobby}], by name
var rooms: Array = []              # [{lobby, name}]: rooms that can be joined, each under the first friend in it
var _svc: Node
var _open := {}                    # lobby -> whether it is one of this game's rooms, still waiting for players
var _t := EVERY
var _was := 0

func _init(svc: Node) -> void:
	_svc = svc
	svc.api().lobby_data_update.connect(_on_data)

func close() -> void:
	var st = _svc.api()
	if st != null and st.lobby_data_update.is_connected(_on_data): st.lobby_data_update.disconnect(_on_data)

func poll(dt: float) -> void:
	_t += dt
	if _t >= EVERY: look()

func look() -> void:
	_t = 0.0
	playing = T.friends_playing(_svc)
	var asked := {}
	for f in playing:
		if f.lobby != 0 and not asked.has(f.lobby):
			asked[f.lobby] = true
			_svc.api().requestLobbyData(f.lobby)   # answered by lobby_data_update
	for id in _open.keys():
		if not asked.has(id): _open.erase(id)
	_tell()

func _on_data(success: int, id: int, _member: int) -> void:
	var st = _svc.api()
	_open[id] = success != 0 and str(st.getLobbyData(id, T.KEY_GAME)) == "1" and str(st.getLobbyData(id, T.KEY_OPEN)) != "0"
	_tell()

func _tell() -> void:
	var seen := {}
	rooms = []
	for f in playing:
		if _open.get(f.lobby, false) and not seen.has(f.lobby):
			seen[f.lobby] = true
			rooms.append({"lobby": f.lobby, "name": f.name})
	var h := hash([playing, rooms])
	if h == _was: return
	_was = h
	changed.emit()
