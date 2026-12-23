# Autoload GameAudio: the game's sound set-up.
# - Buses: Master (with a compressor as a safety net), SFX ("Battle sounds" slider) and Music (sits about 6 dB under).
# - Sounds are files in godot/ui/sfx, made from scratch by tools/sound (no recordings, no credit needed): several takes of
#   each, and bank.json says how many and how loud. play(name, pan, vol) for the battle (sound_map.gd says which sound
#   a unit or an ability makes), ui(name) for the interface. They load on a thread while the Muster screen shows (progress()).
#   A sound is panned to where it happens, never the same take twice in a row, each play a little different in pitch and
#   loudness, and a crowd is held back per sound (CAP, GAPS) so it stays a battle and not a rattle.
# - Music: Tanner Helland's tracks (CC BY 4.0, credits in Settings > Credits and docs/credits.md), a playlist per scene
#   (music(scene): title, map, camp, battle, boss, victory, defeat, or "" for silence), crossfading between scenes.
extends Node

const MUSIC_MIX := 0.5
const FADE := 1.6
const GAP := 1.2
const MAX_VOICES := 24
const RESERVED := 5          # voices the battle's crowd leaves free, for the interface and the big moments
const MIN_GAP := 0.055
const PANS := [-0.6, -0.3, 0.0, 0.3, 0.6]
const SFX_DIR := "res://godot/ui/sfx/"

const SOURCE := "https://github.com/tannerhelland/free-music"
const LICENCE := ["CC BY 4.0", "https://creativecommons.org/licenses/by/4.0/"]
const TRACKS := {
	"menu": {"file": "menu.mp3", "title": "Find You", "where": "Title screen"},
	"map": {"file": "map.mp3", "title": "The Forest Awakes", "where": "Run map"},
	"camp": {"file": "camp.mp3", "title": "Home", "where": "Markets, events, rewards and upgrades"},
	"battle-1": {"file": "battle-1.mp3", "title": "Cyaron's Gate", "where": "Battles"},
	"battle-2": {"file": "battle-2.mp3", "title": "Dark Knight", "where": "Battles"},
	"boss": {"file": "boss.mp3", "title": "March of the Zargansk", "where": "Boss battle"},
	"victory": {"file": "victory.mp3", "title": "Find You (march remix)", "where": "Battle won"},
	"defeat": {"file": "defeat.mp3", "title": "Hidden Tears", "where": "Battle lost"},
}
const SCENES := {
	"title": {"list": ["menu"]}, "map": {"list": ["map"]}, "camp": {"list": ["camp"]},
	"battle": {"list": ["battle-1", "battle-2"], "shuffle": true}, "boss": {"list": ["boss"]},
	"victory": {"list": ["victory"], "once": true}, "defeat": {"list": ["defeat"], "once": true},
}
const MUSIC_DIR := "res://godot/ui/music/"
# how many of one sound may play at once (3 if it isn't here), and how long before it may start again, in seconds
const CAP := {"sword": 4, "bite": 4, "fire": 2, "heavy": 2, "fall": 2, "launch": 2, "crash": 2, "cannon": 2, "storm": 2, "shadow": 2, "light": 2,
	"howl": 1, "quake": 1, "bless": 1, "shield": 1, "blast": 2, "charge": 1, "bones": 1, "dive": 1, "thunder": 2, "tower_hit": 2, "ui_hover": 2}
const GAPS := {"fall": 0.12, "fire": 0.12, "storm": 0.12, "shadow": 0.1, "tower_hit": 0.18, "quake": 0.9, "howl": 1.2, "bless": 1.0, "shield": 0.5, "bones": 0.3, "dive": 0.6, "charge": 0.3, "thunder": 0.4}
const BIG := ["horn", "win", "loss", "tower_fall", "thunder", "cannon", "crash", "blast", "charge"]

var bank := {}          # name -> [AudioStream], its takes
var mix := {}           # name -> how loud, in decibels
var _built := 0
var _total := 1
var _thread: Thread
var _voices: Array[AudioStreamPlayer] = []
var _last_at := {}
var _last_take := {}
var _decks: Array[AudioStreamPlayer] = []
var _cur := 0
var _scene := ""
var _step := 0
var _deck_key := ["", ""]
var _tweens: Array = [null, null]
var _streams := {}
var _gap_timer: SceneTreeTimer
var r := RandomNumberGenerator.new()

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_buses()
	for i in MAX_VOICES:
		var p := AudioStreamPlayer.new(); p.bus = "SFX"; add_child(p); _voices.append(p)
	for i in 2:
		var d := AudioStreamPlayer.new(); d.bus = "Music"; d.volume_db = -80; add_child(d); _decks.append(d)
		d.finished.connect(_on_track_end.bind(i))
	var gs := get_node_or_null("/root/GameSettings")
	if gs:
		gs.changed.connect(func(s): if s == "audio": apply_levels())
	apply_levels()
	if OS.has_feature("headless") or DisplayServer.get_name() == "headless":
		_total = 1; _built = 1   # no sound card in tests: nothing to load
		return
	var list := sounds()
	_total = maxi(1, list.size())
	_thread = Thread.new()
	_thread.start(_load_bank.bind(list))

func _exit_tree() -> void:
	if _thread and _thread.is_started():
		_thread.wait_to_finish()

func _buses() -> void:
	for name in ["SFX", "Music"]:
		if AudioServer.get_bus_index(name) < 0:
			AudioServer.add_bus()
			var i := AudioServer.bus_count - 1
			AudioServer.set_bus_name(i, name)
			AudioServer.set_bus_send(i, "Master")
	for i in PANS.size():
		if AudioServer.get_bus_index("SFX%d" % i) >= 0: continue
		AudioServer.add_bus()
		var b := AudioServer.bus_count - 1
		AudioServer.set_bus_name(b, "SFX%d" % i)
		AudioServer.set_bus_send(b, "SFX")
		var pn := AudioEffectPanner.new(); pn.pan = PANS[i]
		AudioServer.add_bus_effect(b, pn)
	if AudioServer.get_bus_effect_count(0) == 0:
		# only stops the loudest moments from clipping: a compressor here ducked the whole battle under every hit
		var lim := AudioEffectHardLimiter.new()
		lim.ceiling_db = -1.0; lim.release = 0.12
		AudioServer.add_bus_effect(0, lim)

static func level(v) -> float:
	return pow(clampf(float(v), 0, 100) / 100.0, 1.7)

func _db(g: float) -> float:
	return linear_to_db(maxf(g, 0.00001))

func apply_levels() -> void:
	var gs := get_node_or_null("/root/GameSettings")
	var a: Dictionary = gs.audio if gs else {"master": 80, "sfx": 80, "music": 60, "muted": false}
	AudioServer.set_bus_mute(0, bool(a.muted))
	AudioServer.set_bus_volume_db(0, _db(level(a.master)))
	AudioServer.set_bus_volume_db(AudioServer.get_bus_index("SFX"), _db(level(a.sfx)))
	AudioServer.set_bus_volume_db(AudioServer.get_bus_index("Music"), _db(level(a.music) * MUSIC_MIX))
	var quiet := bool(a.muted) or int(a.music) <= 0 or int(a.master) <= 0
	# pause the music while it can't be heard, so nothing streams for nothing
	for d in _decks:
		d.stream_paused = quiet

# 0..1: how much of the sound bank is ready (the Muster screen's "Tuning the drums" step)
func progress() -> float:
	return clampf(float(_built) / float(_total), 0, 1)

func ready_() -> bool:
	return _built >= _total

# ---------- playing ----------
func play(name: String, pan := 0.0, vol := 1.0) -> bool:
	if not bank.has(name):
		return false
	var gs := get_node_or_null("/root/GameSettings")
	if gs and gs.audio.muted:
		return false
	var now := Time.get_ticks_msec() / 1000.0
	if now - float(_last_at.get(name, -9.0)) < float(GAPS.get(name, MIN_GAP)):
		return false
	var same := 0
	var free: AudioStreamPlayer = null
	var busy := 0
	for p in _voices:
		if p.playing:
			busy += 1
			if p.get_meta("n", "") == name: same += 1
		elif free == null:
			free = p
	var first := name.begins_with("ui_") or name in BIG
	if free == null or same >= int(CAP.get(name, 3)) or (not first and busy >= MAX_VOICES - RESERVED):
		return false
	var list: Array = bank[name]
	var k := r.randi() % list.size()
	if list.size() > 1 and k == int(_last_take.get(name, -1)): k = (k + 1) % list.size()
	_last_take[name] = k
	var tune := name.begins_with("ui_") or name in ["horn", "win", "loss", "bless"]   # these have notes: keep them in tune
	free.stream = list[k]
	free.pitch_scale = 1.0 if tune else 0.93 + r.randf() * 0.14
	free.volume_db = float(mix.get(name, -6.0)) + _db(vol) - (0.0 if first else r.randf() * 2.0) - (0.0 if first else 8.7 * log(1 + 0.03 * busy))
	free.bus = "SFX%d" % clampi(roundi(pan / 0.3) + 2, 0, PANS.size() - 1)
	free.set_meta("n", name)
	free.play()
	_last_at[name] = now
	return true

# the interface's sounds: a press, a hover, a confirm, a back step...
func ui(name: String) -> void:
	play("ui_" + name)

# the end of a battle: the tower comes down (not after a quit), then the horns, then the music under their last note
func ending(won: bool, quit := false) -> void:
	if not bank.has("tower_fall"):   # still being chosen: the music starts at once, with a bell or a knock over it
		music("victory" if won else "defeat"); play("win" if won else "loss")
		return
	music("")
	if not quit:
		play("tower_fall")
		await get_tree().create_timer(0.8).timeout
	if _scene != "": return
	play("win" if won else "loss")
	await get_tree().create_timer(1.9).timeout
	if _scene == "": music("victory" if won else "defeat")

# ---------- music ----------
func music(scene: String) -> void:
	if scene == _scene:
		return
	_scene = scene
	if scene == "":
		_fade(_cur, -80, FADE)
		_deck_key[_cur] = ""
		return
	var sc: Dictionary = SCENES[scene]
	_step = r.randi() % sc.list.size() if sc.get("shuffle", false) else 0
	_start_track(sc.list[_step % sc.list.size()])

func scene() -> String:
	return _scene

func playing() -> String:
	return _deck_key[_cur] if _decks[_cur].playing else ""

func _stream(key: String) -> AudioStream:
	if not _streams.has(key):
		var path: String = MUSIC_DIR + TRACKS[key].file
		_streams[key] = load(path) if ResourceLoader.exists(path) else null
		if _streams[key] is AudioStreamMP3:
			_streams[key].loop = false
	return _streams[key]

func _fade(i: int, db: float, secs: float) -> void:
	if _tweens[i]:
		_tweens[i].kill()
	var t := create_tween()
	t.tween_property(_decks[i], "volume_db", db, secs)
	if db <= -79:
		t.tween_callback(_decks[i].stop)
	_tweens[i] = t

func _start_track(key: String) -> void:
	if _deck_key[_cur] == key and _decks[_cur].playing:
		return
	_fade(_cur, -80, FADE)
	_cur = 1 - _cur
	var d := _decks[_cur]
	var s := _stream(key)
	_deck_key[_cur] = key
	if s == null:
		return
	d.stream = s
	d.volume_db = -40
	d.play()
	_fade(_cur, 0, FADE)

func _on_track_end(i: int) -> void:
	if i != _cur or _scene == "":
		return
	var sc: Dictionary = SCENES[_scene]
	if sc.get("once", false):
		_deck_key[i] = ""
		return
	_step += 1
	var want := _scene
	await get_tree().create_timer(GAP).timeout
	if _scene == want:
		_deck_key[_cur] = ""
		_start_track(sc.list[_step % sc.list.size()])

# the credits shown in Settings: [title, author, where], once per title
func credits() -> Array:
	var seen := {}
	var out := []
	for k in TRACKS:
		var t: Dictionary = TRACKS[k]
		if seen.has(t.title): continue
		seen[t.title] = true
		out.append([t.title, "Tanner Helland", t.where])
	return out

# ---------- the sounds' files ----------
# name -> {takes, db}
static func sounds() -> Dictionary:
	var d = JSON.parse_string(FileAccess.get_file_as_string(SFX_DIR + "bank.json"))
	return d if d is Dictionary else {}

static func path_of(name: String, take: int) -> String:
	return SFX_DIR + "%s_%d.ogg" % [name, take]

func _load_bank(list: Dictionary) -> void:
	for name in list:
		var takes := []
		for i in int(list[name].takes):
			var x = load(path_of(name, i))
			if x is AudioStream: takes.append(x)
		_add.call_deferred(name, takes, float(list[name].db))

func _add(name: String, takes: Array, db: float) -> void:
	if not takes.is_empty():
		bank[name] = takes
		mix[name] = db
	_built += 1
