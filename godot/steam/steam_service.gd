# SteamService (autoload): the game's only door to Steam. Everything else calls this node and never the GodotSteam
# singleton directly, so the game, the web build and headless tests run the same code with or without Steam.
#
# Online: the GodotSteam GDExtension is installed (addons/godotsteam/), its "Steam" singleton exists, this is not the
# web build, and the Steam client is running and logged in. Then Steam starts with APP_ID and callbacks run every frame.
# Offline: anything else. Every call still succeeds quietly: saves go to user://, leaderboards and shared files are kept
# in a small local store, achievements and stats are kept in a local progress file, rich presence is only remembered.
#
# Leaderboard and file calls are coroutines (use await). Steam answers them by signals that carry no request id, so
# this node runs one such request at a time, in order, each with a timeout.
# See godot/steam/README.md. To switch to the real app ID later: change APP_ID and steam_appid.txt (see README).
extends Node

signal online_changed(online: bool)
signal player_named(id: int)   # Steam has told us the name of a player name_of() asked for

# Valve's public test app (Spacewar) until the owner has his own app ID. Change this and steam_appid.txt together.
const APP_ID := 480
# With the real app ID set this to true: a copy started outside Steam then restarts through Steam and quits.
const RESTART_THROUGH_STEAM := false
# Stat API names and their types ("int" or "float"), as defined on the Steamworks site. Empty for now.
const STATS: Dictionary = {}
# The cloud-saved files: slot -> file name (same name in Steam Cloud and in user://save/).
const CLOUD_FILES := {"run": "run_save.json", "settings": "settings.json", "progress": "progress.json", "achievements": "achievements.json"}
const REQUEST_TIMEOUT_S := 20.0

# Steamworks enum values (k_ELeaderboard...), written out so this file parses without the extension
const SORT_DESCENDING := 2
const DISPLAY_NUMERIC := 1
const REQUEST_GLOBAL := 0
const REQUEST_AROUND_USER := 1
const REQUEST_FRIENDS := 2
const FILTER_NAME := 3        # k_ETextFilteringContextName
const RESULT_OK := 1          # Steam's EResult k_EResultOK
const UGC_READ_UNTIL_FINISHED := 0

var _steam = null             # the GodotSteam singleton when online, else null (untyped: calls are made dynamically)
var _online := false
var offline_reason := ""      # why the service is offline, for logs and the settings screen
var local_dir := "user://steam_offline"   # offline stores; tests point this somewhere else
var save_dir := "user://save"             # local copies of the cloud files (always written)
var presence: Dictionary = {}             # the rich presence last set (kept offline too)

var _filter := false          # Steam's text filter is ready
var _asked: Dictionary = {}   # Steam IDs whose names were asked for -> when (ticks, ms)
var _busy := false
var _answers: Dictionary = {}             # signal name -> its arguments, filled by the handlers below
var _progress: Dictionary = {}            # offline achievements and stats
var _boards: Dictionary = {}              # offline leaderboards and shared files

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS   # callbacks must run while the game is paused too
	start()

func _process(_delta: float) -> void:
	if _online:
		_steam.run_callbacks()

# Starts Steam if it can. Safe to call again (does nothing once online).
func start() -> bool:
	if _online:
		return true
	_load_local()
	var why := _why_not_steam()
	if why != "":
		_go_offline(why)
		return false
	var steam = Engine.get_singleton("Steam")
	if RESTART_THROUGH_STEAM and steam.has_method("restartAppIfNecessary") and steam.restartAppIfNecessary(APP_ID):
		get_tree().quit()
		return false
	var ok := false
	if steam.has_method("steamInitEx"):
		var r = steam.steamInitEx(APP_ID, false)
		ok = typeof(r) == TYPE_DICTIONARY and int(r.get("status", 1)) == 0
		if not ok:
			why = "Steam did not start: %s" % str(r.get("verbal", r) if typeof(r) == TYPE_DICTIONARY else r)
	elif steam.has_method("steamInit"):
		ok = bool(steam.steamInit(APP_ID, false))
		if not ok:
			why = "Steam did not start"
	else:
		why = "GodotSteam has no init call"
	if not ok:
		_go_offline(why)
		return false
	_steam = steam
	_online = true
	offline_reason = ""
	_filter = _steam.has_method("initFilterText") and bool(_steam.initFilterText())
	_connect_signals()
	online_changed.emit(true)
	return true

func _why_not_steam() -> String:
	if OS.has_feature("web"):
		return "web build"
	if "--no-steam" in OS.get_cmdline_user_args() or OS.get_environment("TOW_NO_STEAM") == "1":
		return "turned off (--no-steam or TOW_NO_STEAM=1)"
	if not Engine.has_singleton("Steam"):
		return "GodotSteam is not installed"
	return ""

func _go_offline(why: String) -> void:
	_steam = null
	_online = false
	offline_reason = why
	print_verbose("SteamService offline: ", why)

func _connect_signals() -> void:
	var wire := {
		"leaderboard_find_result": _on_find, "leaderboard_score_uploaded": _on_uploaded,
		"leaderboard_scores_downloaded": _on_downloaded, "leaderboard_ugc_set": _on_ugc_set,
		"file_share_result": _on_file_shared, "download_ugc_result": _on_ugc_downloaded,
		"persona_state_change": _on_persona,
	}
	for s in wire:
		if _steam.has_signal(s) and not _steam.is_connected(s, wire[s]):
			_steam.connect(s, wire[s])

func _on_find(handle, found) -> void: _answers["find"] = [handle, found]
func _on_uploaded(success, handle, score) -> void: _answers["upload"] = [success, handle, score]
func _on_downloaded(message, handle, entries) -> void: _answers["download"] = [message, handle, entries]
func _on_ugc_set(handle, result) -> void: _answers["attach"] = [handle, result]
func _on_file_shared(result, handle, file_name) -> void: _answers["share"] = [result, handle, file_name]
func _on_ugc_downloaded(result, data) -> void: _answers["ugc"] = [result, data]

# ---------- who is playing ----------
func is_online() -> bool:
	return _online

func get_player_name() -> String:
	if _online:
		return str(_steam.getPersonaName())
	var n := OS.get_environment("USERNAME") if OS.has_feature("windows") else OS.get_environment("USER")
	return n if n != "" else "Player"

# Steam ID (64 bit). Offline: 0, which the Echo code treats as "this player".
func get_player_id() -> int:
	return int(_steam.getSteamID()) if _online else 0

# Another player's name on Steam, or "" while this copy doesn't know it. Steam knows the names of friends and of people met; for anyone
# else it has to ask, and player_named says when the answer is there. As the player set Steam's text filter, so is the name
# (rude words as stars). It is their own text: EchoStore.clean_name() makes it safe to show.
func name_of(id: int) -> String:
	if not _online or id <= 0: return ""
	var n := str(_steam.getFriendPersonaName(id))
	if n == "" or n == "[unknown]":
		if not _asked.has(id) or Time.get_ticks_msec() - int(_asked[id]) > REQUEST_TIMEOUT_S * 1000.0:
			_asked[id] = Time.get_ticks_msec()
			_steam.requestUserInformation(id, true)   # true: the name only, not the picture
		return ""
	_asked.erase(id)
	if _filter:
		var f := str(_steam.filterText(FILTER_NAME, id, n))
		if f != "": return f
	return n

func _on_persona(id, _flags) -> void:
	if _asked.has(int(id)) and name_of(int(id)) != "": player_named.emit(int(id))

func is_overlay_available() -> bool:
	return _online and _steam.has_method("isOverlayEnabled") and bool(_steam.isOverlayEnabled())

# dialog: "Friends", "Community", "Players", "Settings", "OfficialGameGroup", "Stats", "Achievements"
func open_overlay(dialog: String = "Friends") -> bool:
	if not is_overlay_available():
		return false
	_steam.activateGameOverlay(dialog)
	return true

# ---------- co-op (godot/net/steam_transport.gd) ----------
# The GodotSteam singleton for the co-op transport's lobby and networking-message calls; null when offline. Only
# godot/net/steam_transport.gd uses it, so the rest of the game still never touches Steam directly.
func api():
	return _steam if _online else null

# A Steam lobby to join at start-up: Steam starts the game with "+connect_lobby <id>" when a friend accepts an invite
# while the game isn't running. 0 when there is none.
func launch_lobby() -> int:
	var id := lobby_in(" ".join(OS.get_cmdline_args()))
	if id == 0 and _online and _steam.has_method("getLaunchCommandLine"):
		id = lobby_in(str(_steam.getLaunchCommandLine()))
	return id

# the lobby in a "+connect_lobby <id>" line; 0 when there is none
static func lobby_in(line: String) -> int:
	var j := line.find("+connect_lobby ")
	if j < 0: return 0
	var id := line.substr(j + 15).strip_edges().split(" ")[0]
	return int(id) if id.is_valid_int() else 0

# ---------- achievements and stats ----------
# Offline they are kept in a local progress file, so account progress (building unlocks, difficulty tiers) can be
# built and tested now. Online, names must also exist on the Steamworks site or Steam refuses them.
func set_achievement(api_name: String) -> bool:
	var ok := true
	if _online:
		ok = bool(_steam.setAchievement(api_name))
	if not _progress.achievements.has(api_name):
		_progress.achievements[api_name] = true
		_save_json(_progress_path(), _progress)
	return ok

func is_achieved(api_name: String) -> bool:
	if _online:
		var r = _steam.getAchievement(api_name)
		if typeof(r) == TYPE_DICTIONARY and r.get("ret", false):
			return bool(r.get("achieved", false))
	return bool(_progress.achievements.get(api_name, false))

# Steam itself says this player has it. is_achieved() also believes the local file, which every account on this computer shares
func has_achievement(api_name: String) -> bool:
	if not _online: return false
	var r = _steam.getAchievement(api_name)
	return typeof(r) == TYPE_DICTIONARY and r.get("ret", false) and r.get("achieved", false)

# gives Steam all of these that it doesn't have yet. One it doesn't know (not defined on the Steamworks site, as none is on the test app) it refuses,
# and it is offered again the next time
func give_achievements(names: Array) -> void:
	var new := false
	for n in names:
		if has_achievement(n) or not set_achievement(n): continue
		new = true
	if new: store_stats()

# Steam shows its own pop-up for this one: it took it, and its overlay is there to show it
func shows_achievement(api_name: String) -> bool:
	return has_achievement(api_name) and is_overlay_available()

func clear_achievement(api_name: String) -> bool:
	var ok := true
	if _online:
		ok = bool(_steam.clearAchievement(api_name))
	_progress.achievements.erase(api_name)
	_save_json(_progress_path(), _progress)
	return ok

func set_stat(api_name: String, value) -> bool:
	var ok := true
	if _online:
		if STATS.get(api_name, "int" if typeof(value) == TYPE_INT else "float") == "int":
			ok = bool(_steam.setStatInt(api_name, int(value)))
		else:
			ok = bool(_steam.setStatFloat(api_name, float(value)))
	_progress.stats[api_name] = value
	_save_json(_progress_path(), _progress)
	return ok

func get_stat(api_name: String, default_value = 0):
	if _online and STATS.has(api_name):
		return _steam.getStatInt(api_name) if STATS[api_name] == "int" else _steam.getStatFloat(api_name)
	return _progress.stats.get(api_name, default_value)

# Sends changed stats and achievements to Steam (shows the achievement pop-up). Offline: already saved.
func store_stats() -> bool:
	return bool(_steam.storeStats()) if _online else true

# ---------- rich presence ----------
# Steam shows "steam_display" through the localization tokens uploaded on the Steamworks site (see README), e.g.
# show_status("Battle", {"round": 3}) -> "#Status_Battle" with %round% = 3.
func show_status(status: String, params: Dictionary = {}) -> void:
	clear_rich_presence()
	for k in params:
		set_rich_presence(str(k), str(params[k]))
	set_rich_presence("steam_display", "#Status_" + status)

func set_rich_presence(key: String, value: String) -> bool:
	presence[key] = value
	return bool(_steam.setRichPresence(key, value)) if _online else true

func clear_rich_presence() -> void:
	presence.clear()
	if _online:
		_steam.clearRichPresence()

# ---------- cloud save (small files) ----------
# Always writes the local copy in user://save/ too; reading prefers Steam Cloud when online and falls back to the
# local copy. Steam syncs the cloud files itself before the game starts and after it quits.
func save_file(slot: String, text: String) -> bool:
	var file_name: String = CLOUD_FILES.get(slot, "")
	if file_name == "":
		push_error("SteamService: unknown save slot " + slot)
		return false
	var ok := _write_text(save_dir.path_join(file_name), text)
	if _online and _cloud_enabled():
		var bytes := text.to_utf8_buffer()
		ok = bool(_steam.fileWrite(file_name, bytes, bytes.size())) and ok
	return ok

# Returns "" when there is no save.
func load_file(slot: String) -> String:
	var file_name: String = CLOUD_FILES.get(slot, "")
	if file_name == "":
		return ""
	if _online and _cloud_enabled() and _steam.fileExists(file_name):
		var r = _steam.fileRead(file_name, int(_steam.getFileSize(file_name)))
		if typeof(r) == TYPE_DICTIONARY and int(r.get("ret", 0)) > 0:
			return (r.buf as PackedByteArray).get_string_from_utf8()
	return load_local(slot)

# this computer's own copy, whatever the cloud has
func load_local(slot: String) -> String:
	var file_name: String = CLOUD_FILES.get(slot, "")
	if file_name == "":
		return ""
	var p := save_dir.path_join(file_name)
	return FileAccess.get_file_as_string(p) if FileAccess.file_exists(p) else ""

func delete_file(slot: String) -> void:
	var file_name: String = CLOUD_FILES.get(slot, "")
	if file_name == "":
		return
	if _online and _cloud_enabled() and _steam.fileExists(file_name):
		_steam.fileDelete(file_name)
	var p := save_dir.path_join(file_name)
	if FileAccess.file_exists(p):
		DirAccess.remove_absolute(p)

func _cloud_enabled() -> bool:
	return bool(_steam.isCloudEnabledForAccount()) and bool(_steam.isCloudEnabledForApp())

# ---------- leaderboards ----------
# Returns the board's handle, or 0 if Steam could not find or make it. Online, Steam makes a missing board
# (sorted high to low, plain numbers); offline, the local store does.
func find_leaderboard(board: String, create: bool = true) -> int:
	if not _online:
		if not _boards.boards.has(board):
			if not create:
				return 0
			_boards.next_handle += 1
			_boards.boards[board] = {"handle": _boards.next_handle, "entries": []}
			_save_json(_boards_path(), _boards)
		return int(_boards.boards[board].handle)
	await _lock()
	if create:
		_steam.findOrCreateLeaderboard(board, SORT_DESCENDING, DISPLAY_NUMERIC)
	else:
		_steam.findLeaderboard(board)
	var a = await _answer("find")
	_unlock()
	return int(a[0]) if a != null and int(a[1]) != 0 else 0

# keep_best true: Steam keeps the higher score. false: the new score always replaces the player's entry.
# Returns {ok, score, changed}.
func upload_score(handle: int, score: int, details: PackedInt32Array = PackedInt32Array(), keep_best: bool = false) -> Dictionary:
	if handle == 0:
		return {"ok": false}
	if not _online:
		var bd = _board_by_handle(handle)
		if bd == null:
			return {"ok": false}
		var me = _local_entry(bd)
		if me != null and keep_best and int(me.score) >= score:
			return {"ok": true, "score": int(me.score), "changed": false}
		if me == null:
			me = {"steam_id": 0, "ugc_handle": 0}
			bd.entries.append(me)
		me.score = score
		me.details = Array(details)
		_save_json(_boards_path(), _boards)
		return {"ok": true, "score": score, "changed": true}
	await _lock()
	_steam.uploadLeaderboardScore(score, keep_best, details, handle)
	var a = await _answer("upload")
	_unlock()
	if a == null or int(a[0]) == 0:
		return {"ok": false}
	var r: Dictionary = a[2] if typeof(a[2]) == TYPE_DICTIONARY else {}
	return {"ok": true, "score": int(r.get("score", score)), "changed": bool(r.get("score_changed", true))}

# Entries around the player's own: before (negative or 0) to after. Each entry: {score, steam_id, global_rank,
# ugc_handle, details}. Empty if the player has no entry (Steam returns none then).
func download_around_user(handle: int, before: int = -10, after: int = 10) -> Array:
	return await _download(handle, before, after, REQUEST_AROUND_USER)

# Entries by global rank, first to last (1-based, inclusive).
func download_range(handle: int, first: int = 1, last: int = 100) -> Array:
	return await _download(handle, first, last, REQUEST_GLOBAL)

func _download(handle: int, a0: int, a1: int, kind: int) -> Array:
	if handle == 0:
		return []
	if not _online:
		var bd = _board_by_handle(handle)
		if bd == null:
			return []
		var list: Array = bd.entries.duplicate(true)
		list.sort_custom(func(x, y): return int(x.score) > int(y.score))
		for i in list.size():
			list[i].global_rank = i + 1
		if kind == REQUEST_AROUND_USER:
			var at := -1
			for i in list.size():
				if int(list[i].steam_id) == 0:
					at = i
			return [] if at < 0 else list.slice(maxi(0, at + a0), at + a1 + 1)
		return list.slice(maxi(0, a0 - 1), a1)
	await _lock()
	_steam.downloadLeaderboardEntries(a0, a1, kind, handle)
	var a = await _answer("download")
	_unlock()
	if a == null or typeof(a[2]) != TYPE_ARRAY:
		return []
	var out := []
	for e in a[2]:
		out.append({"score": int(e.get("score", 0)), "steam_id": int(e.get("steam_id", 0)), "global_rank": int(e.get("global_rank", 0)),
			"ugc_handle": int(e.get("ugc_handle", 0)), "details": Array(e.get("details", []))})
	return out

# Writes a file to Steam Remote Storage and shares it. Returns its UGC handle, or 0.
func share_file(file_name: String, bytes: PackedByteArray) -> int:
	if not _online:
		_boards.next_handle += 1
		var h: int = _boards.next_handle
		if not _write_bytes(_ugc_path(h), bytes):
			return 0
		_boards.files[str(h)] = file_name
		_save_json(_boards_path(), _boards)
		return h
	if not _cloud_enabled() or not _steam.fileWrite(file_name, bytes, bytes.size()):
		return 0
	await _lock()
	_steam.fileShare(file_name)
	var a = await _answer("share")
	_unlock()
	return int(a[1]) if a != null and int(a[0]) == RESULT_OK else 0

# Attaches a shared file to the player's own entry on a board.
func attach_ugc(handle: int, ugc: int) -> bool:
	if handle == 0 or ugc == 0:
		return false
	if not _online:
		var bd = _board_by_handle(handle)
		var me = _local_entry(bd) if bd != null else null
		if me == null:
			return false
		me.ugc_handle = ugc
		_save_json(_boards_path(), _boards)
		return true
	await _lock()
	_steam.attachLeaderboardUGC(ugc, handle)
	var a = await _answer("attach")
	_unlock()
	return a != null and int(a[1]) == RESULT_OK

# Downloads a shared file by its UGC handle. Returns its bytes, empty on failure.
func fetch_ugc(ugc: int) -> PackedByteArray:
	if ugc == 0:
		return PackedByteArray()
	if not _online:
		var p := _ugc_path(ugc)
		return FileAccess.get_file_as_bytes(p) if FileAccess.file_exists(p) else PackedByteArray()
	await _lock()
	_steam.ugcDownload(ugc, 0)
	var a = await _answer("ugc")
	_unlock()
	if a == null or int(a[0]) != RESULT_OK or typeof(a[1]) != TYPE_DICTIONARY:
		return PackedByteArray()
	var size := int(a[1].get("size", 0))
	if size <= 0:
		return PackedByteArray()
	return _steam.ugcRead(ugc, size, 0, UGC_READ_UNTIL_FINISHED)

# ---------- one Steam request at a time ----------
func _lock() -> void:
	while _busy:
		await get_tree().process_frame
	_busy = true

func _unlock() -> void:
	_busy = false

# Waits for the named answer; null after REQUEST_TIMEOUT_S.
func _answer(key: String):
	_answers.erase(key)
	var t0 := Time.get_ticks_msec()
	while not _answers.has(key):
		if Time.get_ticks_msec() - t0 > REQUEST_TIMEOUT_S * 1000.0:
			push_warning("SteamService: no answer from Steam for " + key)
			return null
		await get_tree().process_frame
	return _answers[key]

# ---------- local stores ----------
func _progress_path() -> String: return local_dir.path_join("progress.json")
func _boards_path() -> String: return local_dir.path_join("leaderboards.json")
func _ugc_path(h: int) -> String: return local_dir.path_join("shared/%d.bin" % h)

# Loads the offline stores (call again after changing local_dir).
func _load_local() -> void:
	_progress = _read_json(_progress_path(), {})
	if typeof(_progress.get("achievements")) != TYPE_DICTIONARY: _progress.achievements = {}
	if typeof(_progress.get("stats")) != TYPE_DICTIONARY: _progress.stats = {}
	_boards = _read_json(_boards_path(), {})
	if typeof(_boards.get("boards")) != TYPE_DICTIONARY: _boards.boards = {}
	if typeof(_boards.get("files")) != TYPE_DICTIONARY: _boards.files = {}
	_boards.next_handle = int(_boards.get("next_handle", 0))

func reload_local() -> void:
	_load_local()

func _board_by_handle(handle: int):
	for k in _boards.boards:
		if int(_boards.boards[k].handle) == handle:
			return _boards.boards[k]
	return null

func _local_entry(bd: Dictionary):
	for e in bd.entries:
		if int(e.steam_id) == 0:
			return e
	return null

static func _read_json(path: String, fallback):
	if not FileAccess.file_exists(path):
		return fallback
	var v = JSON.parse_string(FileAccess.get_file_as_string(path))
	return v if typeof(v) == typeof(fallback) else fallback

func _save_json(path: String, v) -> bool:
	return _write_text(path, JSON.stringify(v))

# write to a temporary file, then move it over the old one, so a crash never leaves half a save
static func _write_text(path: String, text: String) -> bool:
	return _write_bytes(path, text.to_utf8_buffer())

static func _write_bytes(path: String, bytes: PackedByteArray) -> bool:
	DirAccess.make_dir_recursive_absolute(path.get_base_dir())
	var tmp := path + ".tmp"
	var f := FileAccess.open(tmp, FileAccess.WRITE)
	if f == null:
		return false
	f.store_buffer(bytes)
	f.close()
	return DirAccess.rename_absolute(tmp, path) == OK
