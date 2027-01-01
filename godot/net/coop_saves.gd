# Saved co-op runs (Evan, 2026-12-24: "Allow coop games to be saved and resumed at a later date with the same people. Auto save after
# each encounter. The host should be the one who has the save"). One file for each run, in the host's save folder and nowhere
# else: not in Steam Cloud, where an older copy could bring a lost battle back. coop_session.gd writes it when the whole team is done with
# a stop, as a battle begins (Evan, 2026-12-25, asked whether leaving a fight should bring you back to that same fight: "Yes, same fight") and as it ends, and removes it when the run is over: one that is won stays until the team
# goes on in Endless or plays again.
# The file is JSON: a head the co-op screen lists (who, how far, when) and the state, which is Godot's own encoding of the co-op state,
# zipped, so every number comes back exactly as it was and the run draws the same rewards, markets and rolls again. `sum` tells a damaged file.
# It also says who may take which seat again (seat_for).
extends RefCounted

const Coop := preload("res://godot/run/coop.gd")
const Run := preload("res://godot/run/run.gd")
const Codec := preload("res://godot/net/net_codec.gd")
const Service := preload("res://godot/steam/steam_service.gd")

const FORMAT := 4   # raise it when an older game couldn't read the file. 2: the start of a battle; 3: an Endless run, which an older game would end at its last boss; 4: a run that is won and can go on in Endless; every other save is still written as 1
const OK := "ok"
const DAMAGED := "damaged"
const NEWER := "newer"
const OLDER := "older"

var dir := ""

func _init(folder: String) -> void:
	dir = folder

static func new_id() -> String:
	return "%d_%08x" % [int(Time.get_unix_time_from_system()), randi()]

func _path(id: String) -> String: return dir.path_join(id + ".json")

# game: the version that writes it (net_room.gd version()). players: [{name, steam, key}] by player number, the host first. Steam IDs are kept as text: JSON would round them
func write(id: String, coop: Dictionary, players: Array, kind: String, public: bool, game: String) -> bool:
	var state := Marshalls.raw_to_base64(Codec.encode(Coop.toSave(coop)))
	var head := {
		"id": id, "game": game, "when": int(Time.get_unix_time_from_system()), "kind": kind, "public": public,
		"players": players.map(func(x): return {"name": x.name, "steam": str(x.steam), "key": x.key}),
		"leaders": coop.runs.map(func(r): return r.get("commander")),
		"floor": Run.floorsReached(coop), "endless": Run.endless(coop), "floors": coop.map.floors.size(), "lives": int(coop.lives),
		"fight": coop.phase == "loadout",   # it goes on with the battle on that floor
		"won": coop.phase == "over",   # the team can still take it on into Endless
	}
	return Service._write_text(_path(id), JSON.stringify({"format": 4 if head.won else 3 if head.endless else (2 if head.fight else 1), "head": head, "state": state, "sum": _sum(head, state)}))

# the head as it reads back from the file: its numbers are floats by then
static func _sum(head: Dictionary, state: String) -> String:
	return (JSON.stringify(JSON.parse_string(JSON.stringify(head))) + state).sha256_text()

func has(id: String) -> bool: return id != "" and FileAccess.file_exists(_path(id))

func remove(id: String) -> void:
	for p in [_path(id), _path(id) + ".tmp"]:
		if FileAccess.file_exists(p): DirAccess.remove_absolute(p)

# {why, head, state}: why is OK, DAMAGED, NEWER (a later version of the game wrote it) or OLDER
func _read(id: String) -> Dictionary:
	var d = _json(FileAccess.get_file_as_string(_path(id)))
	if typeof(d) != TYPE_DICTIONARY or typeof(d.get("format")) != TYPE_FLOAT: return {"why": DAMAGED}
	if d.format > FORMAT or d.format < 1: return {"why": NEWER if d.format > FORMAT else OLDER}
	var h = d.get("head"); var st = d.get("state")
	if typeof(h) != TYPE_DICTIONARY or typeof(st) != TYPE_STRING or str(d.get("sum")) != _sum(h, st): return {"why": DAMAGED}
	h.id = id   # the file's name counts
	for x in h.players: x.steam = int(x.steam)
	for k in ["when", "floor", "floors", "lives"]: h[k] = int(h[k])
	return {"why": OK, "head": h, "state": st}

# without the engine's error for a file that isn't JSON
static func _json(txt: String):
	var j := JSON.new()
	return j.data if j.parse(txt) == Error.OK else null

# every saved run, newest first: [{id, why, when, head}]. me: the Steam ID signed in here (0 for none); a run another
# Steam account hosted on this computer isn't listed
func list(me := 0) -> Array:
	var out := []
	for f in DirAccess.get_files_at(dir) if DirAccess.dir_exists_absolute(dir) else PackedStringArray():
		if not f.ends_with(".json"): continue
		var id := f.trim_suffix(".json")
		var r := _read(id)
		if r.why == OK:
			var host: int = r.head.players[0].steam
			if me != 0 and host != 0 and host != me: continue
		out.append({"id": id, "why": r.why, "head": r.get("head"), "when": r.head.when if r.why == OK else int(FileAccess.get_modified_time(_path(id)))})
	out.sort_custom(func(a, b): return a.when > b.when if a.when != b.when else a.id > b.id)
	return out

# {why, head, coop}: the run, ready to go on
func open(id: String) -> Dictionary:
	if not has(id): return {"why": DAMAGED}
	var r := _read(id)
	if r.why != OK: return r
	var c = Codec.decode(Marshalls.base64_to_raw(r.state))
	if c == null: return {"why": DAMAGED}
	c = Coop.fromSave(c)
	if c == null: return {"why": OLDER, "head": r.head}
	return {"why": OK, "head": r.head, "coop": c}

# ---------- the same people ----------
# which seat of a saved run is this player's, or -1. seats: [{name, steam, key, taken}], seat 0 is the host's.
# Over Steam (sure) only the Steam account counts, whatever name they go by now. On a local network nobody vouches for anyone:
# first the id their copy of the game keeps, then their Steam account, then the name, for someone who sits at another computer
static func seat_for(seats: Array, who: Dictionary, sure: bool) -> int:
	var free := range(1, seats.size()).filter(func(i): return not seats[i].get("taken", false))
	var steam := func(i): return who.steam != 0 and seats[i].steam == who.steam
	var named := func(i): return str(seats[i].name).nocasecmp_to(who.name) == 0
	var key := func(i): return who.key != "" and seats[i].key == who.key
	var tests := [steam] if sure else [func(i): return key.call(i) and named.call(i), key, steam, named]
	for t in tests:
		for i in free:
			if t.call(i): return i
	return -1
