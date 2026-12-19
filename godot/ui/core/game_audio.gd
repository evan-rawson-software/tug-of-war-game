# Autoload GameAudio: the game's sound set-up, ported from src/audio.js and src/music.js.
# - Buses: Master (with a compressor as a safety net), SFX ("Battle sounds" slider) and Music (sits about 6 dB under).
# - Sounds are made in code, as in the demo (no files, no credit needed): the demo's 14 battle sounds (play(name, pan,
#   vol); names in SOUNDS) and the interface's own: ui_hover, ui_click, ui_confirm, ui_back, ui_coin, ui_page,
#   ui_whoosh, ui_deny, ui_chime. The bank is built on a thread while the Muster screen loads (progress()).
# - Music: Tanner Helland's tracks (CC BY 4.0, credits in Settings > Credits and docs/credits.md), a playlist per scene
#   (music(scene): title, map, camp, battle, boss, victory, defeat, or "" for silence), crossfading between scenes.
extends Node

const SR := 24000
const VARIANTS := 3
const MUSIC_MIX := 0.5
const FADE := 1.6
const GAP := 1.2
const MAX_VOICES := 10
const MIN_GAP := 0.045

const SOURCE := "https://github.com/tannerhelland/free-music"
const LICENCE := ["CC BY 4.0", "https://creativecommons.org/licenses/by/4.0/"]
const TRACKS := {
	"menu": {"file": "menu.mp3", "title": "Find You", "where": "Title screen"},
	"map": {"file": "map.mp3", "title": "The Forest Awakes", "where": "Run map and picking buildings for a battle"},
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
# how loud each sound sits in the mix (src/audio.js LOUD), and how many of one may play at once
const LOUD := {"sword": 0.05, "club": 0.085, "twang": 0.045, "arrowHit": 0.04, "claw": 0.055, "launch": 0.055, "crash": 0.1, "fire": 0.06,
	"frost": 0.05, "storm": 0.055, "earth": 0.07, "shadow": 0.055, "light": 0.05, "arcane": 0.055,
	"ui_hover": 0.012, "ui_click": 0.05, "ui_confirm": 0.05, "ui_back": 0.045, "ui_coin": 0.05, "ui_page": 0.035, "ui_whoosh": 0.03, "ui_deny": 0.05, "ui_chime": 0.05}
const LOUD_ALL := 2.5
const CAP := {"launch": 2, "crash": 2, "ui_hover": 2}
const SOUNDS := ["sword", "club", "twang", "arrowHit", "claw", "launch", "crash", "fire", "frost", "storm", "earth", "shadow", "light", "arcane"]
const UI_SOUNDS := ["ui_hover", "ui_click", "ui_confirm", "ui_back", "ui_coin", "ui_page", "ui_whoosh", "ui_deny", "ui_chime"]

var bank := {}          # name -> [AudioStreamWAV]
var mix := {}           # name -> gain
var _built := 0
var _total := 1
var _thread: Thread
var _voices: Array[AudioStreamPlayer] = []
var _last_at := {}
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
	_total = SOUNDS.size() + UI_SOUNDS.size()
	if OS.has_feature("headless") or DisplayServer.get_name() == "headless":
		_total = 1; _built = 1   # no sound card in tests: nothing to build
		return
	_thread = Thread.new()
	_thread.start(_build_bank)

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
	if AudioServer.get_bus_effect_count(0) == 0:
		var c := AudioEffectCompressor.new()
		c.threshold = -14; c.ratio = 12; c.attack_us = 3000; c.release_ms = 250
		AudioServer.add_bus_effect(0, c)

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
func play(name: String, _pan := 0.0, vol := 1.0) -> bool:
	if not bank.has(name):
		return false
	var gs := get_node_or_null("/root/GameSettings")
	if gs and gs.audio.muted:
		return false
	var now := Time.get_ticks_msec() / 1000.0
	if now - float(_last_at.get(name, -9.0)) < MIN_GAP:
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
	if free == null or same >= int(CAP.get(name, 3)):
		return false
	var list: Array = bank[name]
	free.stream = list[r.randi() % list.size()]
	free.pitch_scale = 0.93 + r.randf() * 0.14
	free.volume_db = _db(float(mix.get(name, 0.5)) * vol * (0.82 + r.randf() * 0.18) / (1 + 0.18 * busy))
	free.set_meta("n", name)
	free.play()
	_last_at[name] = now
	return true

# the interface's sounds: a press, a hover, a confirm, a back step...
func ui(name: String) -> void:
	play("ui_" + name)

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

# ================= the sound bank (src/audio.js MAKE, sample for sample) =================
func _build_bank() -> void:
	var names: Array = SOUNDS + UI_SOUNDS
	for name in names:
		var list := []
		for v in VARIANTS:
			var rr := _Rng.new((v + 1) * 7919)
			var x: PackedFloat32Array = call("_mk_" + name, rr)
			if v == 0:
				_mix_for.call_deferred(name, _loudness(x))
			list.append(_wav(x))
		_add.call_deferred(name, list)

func _add(name: String, list: Array) -> void:
	bank[name] = list
	_built += 1

func _mix_for(name: String, lp_: Vector2) -> void:
	mix[name] = minf(LOUD_ALL * float(LOUD.get(name, 0.05)) / maxf(lp_.x, 1e-4), 0.95 / maxf(lp_.y, 1e-4))

static func _loudness(d: PackedFloat32Array) -> Vector2:
	var n := mini(d.size(), roundi(0.15 * SR))
	var e := 0.0
	var pk := 0.0
	for i in d.size():
		if i < n: e += d[i] * d[i]
		pk = maxf(pk, absf(d[i]))
	return Vector2(sqrt(e / maxf(1, n)), pk)

static func _wav(x: PackedFloat32Array) -> AudioStreamWAV:
	var b := PackedByteArray()
	b.resize(x.size() * 2)
	for i in x.size():
		b.encode_s16(i * 2, clampi(int(x[i] * 32767.0), -32768, 32767))
	var w := AudioStreamWAV.new()
	w.format = AudioStreamWAV.FORMAT_16_BITS
	w.mix_rate = SR
	w.stereo = false
	w.data = b
	return w

class _Rng:
	var s: int
	func _init(seed_v: int) -> void:
		s = seed_v & 0xFFFFFFFF
	func f() -> float:
		s = (s + 0x6D2B79F5) & 0xFFFFFFFF
		var t := s
		t = _imul(t ^ (t >> 15), 1 | t)
		t = ((t + _imul(t ^ (t >> 7), 61 | t)) & 0xFFFFFFFF) ^ t
		return float((t ^ (t >> 14)) & 0xFFFFFFFF) / 4294967296.0
	static func _imul(a: int, b: int) -> int:
		return ((a & 0xFFFFFFFF) * (b & 0xFFFFFFFF)) & 0xFFFFFFFF

# ---- tools ----
static func _buf(sec: float) -> PackedFloat32Array:
	var x := PackedFloat32Array(); x.resize(ceili(sec * SR)); return x
static func _noise(n: int, rr: _Rng) -> PackedFloat32Array:
	var x := PackedFloat32Array(); x.resize(n)
	for i in n: x[i] = rr.f() * 2 - 1
	return x
static func _lp(x: PackedFloat32Array, fc: float) -> PackedFloat32Array:
	var a := 1 - exp(-TAU * fc / SR); var y := 0.0
	for i in x.size(): y += a * (x[i] - y); x[i] = y
	return x
static func _hp(x: PackedFloat32Array, fc: float) -> PackedFloat32Array:
	var a := 1 - exp(-TAU * fc / SR); var y := 0.0
	for i in x.size(): y += a * (x[i] - y); x[i] -= y
	return x
static func _bp(x: PackedFloat32Array, f0: float, q: float, f1 := -1.0) -> PackedFloat32Array:
	if f1 < 0: f1 = f0
	var x1 := 0.0; var x2 := 0.0; var y1 := 0.0; var y2 := 0.0; var n := x.size()
	for i in n:
		var f := f0 * pow(f1 / f0, float(i) / n); var w := TAU * minf(f, SR * 0.45) / SR; var al := sin(w) / (2 * q); var cw := cos(w); var a0 := 1 + al
		var y := (al * x[i] - al * x2 + 2 * cw * y1 - (1 - al) * y2) / a0
		x2 = x1; x1 = x[i]; y2 = y1; y1 = y; x[i] = y
	return x
static func _mix_in(dst: PackedFloat32Array, src: PackedFloat32Array, gain := 1.0, at := 0.0) -> PackedFloat32Array:
	var o := roundi(at * SR)
	var i := 0
	while i < src.size() and i + o < dst.size():
		dst[i + o] += src[i] * gain; i += 1
	return dst
static func _env(x: PackedFloat32Array, fn: Callable) -> PackedFloat32Array:
	for i in x.size(): x[i] *= fn.call(float(i) / SR)
	return x
static func _clip(x: PackedFloat32Array, k: float) -> PackedFloat32Array:
	var d := tanh(k)
	for i in x.size(): x[i] = tanh(x[i] * k) / d
	return x
static func _finish(x: PackedFloat32Array, peak: float) -> PackedFloat32Array:
	var m := 0.0
	for i in x.size(): m = maxf(m, absf(x[i]))
	var g := peak / m if m > 0 else 0.0
	var fade := mini(x.size(), roundi(0.006 * SR))
	for i in x.size(): x[i] *= g
	for i in fade: x[x.size() - 1 - i] *= float(i) / fade
	x[0] *= 0.5
	return x
static func _att(t: float, a: float) -> float:
	return t / a if t < a else 1.0
static func _partials(x: PackedFloat32Array, f0: float, P: Array, rr: _Rng, start := 0.0) -> PackedFloat32Array:
	for p in P:
		var f: float = f0 * p[0] * (1 + (rr.f() - 0.5) * 0.012); var ph := rr.f() * TAU; var a: float = p[1] * (0.8 + rr.f() * 0.4); var dec: float = p[2]
		for i in range(roundi(start * SR), x.size()):
			var t := float(i) / SR - start
			x[i] += a * sin(TAU * f * t + ph) * exp(-dec * t) * _att(t, 0.002)
	return x
static func _sweep(x: PackedFloat32Array, fn: Callable, amp: Callable, start := 0.0) -> PackedFloat32Array:
	var ph := 0.0
	for i in range(roundi(start * SR), x.size()):
		var t := float(i) / SR - start
		ph += TAU * fn.call(t) / SR
		x[i] += sin(ph) * amp.call(t)
	return x
static func _grains(x: PackedFloat32Array, rr: _Rng, count: int, from: float, to: float, flo: float, fhi: float, ln: float, amp: float, fall: float) -> PackedFloat32Array:
	for k in count:
		var at := from + (to - from) * pow(rr.f(), fall); var n := roundi(ln * (0.5 + rr.f()) * SR)
		var g := _bp(_noise(n, rr), flo + (fhi - flo) * rr.f(), 2.5)
		g = _env(g, func(t): return exp(-t * 4 / ln))
		x = _mix_in(x, g, amp * (1 - (at - from) / (to - from + 1e-6) * 0.7) * (0.5 + rr.f() * 0.5), at)
	return x

# ---- the battle sounds ----
func _mk_sword(rr: _Rng) -> PackedFloat32Array:
	var x := _buf(0.4)
	x = _partials(x, 1250 + rr.f() * 350, [[1, 1, 20], [1.003, 0.6, 22], [1.47, 0.7, 26], [2.09, 0.55, 30], [2.76, 0.45, 36], [3.9, 0.3, 44], [5.3, 0.2, 55]], rr)
	x = _mix_in(x, _env(_hp(_noise(roundi(0.012 * SR), rr), 2500), func(t): return exp(-t * 350)), 2.2)
	x = _mix_in(x, _env(_lp(_noise(roundi(0.06 * SR), rr), 900), func(t): return exp(-t * 70)), 1.6)
	return _finish(x, 0.9)
func _mk_club(rr: _Rng) -> PackedFloat32Array:
	var x := _buf(0.5)
	x = _sweep(x, func(t): return 45 + 115 * exp(-t * 18), func(t): return exp(-t * 9) * _att(t, 0.003))
	x = _mix_in(x, _env(_lp(_noise(x.size(), rr), 520), func(t): return exp(-t * 20) * _att(t, 0.002)), 2.6)
	x = _mix_in(x, _env(_bp(_noise(roundi(0.1 * SR), rr), 1700, 1.2), func(t): return exp(-t * 45)), 0.9)
	return _finish(_clip(x, 1.6), 0.95)
func _mk_twang(rr: _Rng) -> PackedFloat32Array:
	var x := _buf(0.34); var f := 165 + rr.f() * 45; var N := roundi(SR / f); var line := _lp(_noise(N, rr), 3500)
	for i in x.size():
		var j := i % N; var k := (i + 1) % N
		var v := line[j]; line[j] = (line[j] + line[k]) * 0.5 * 0.993; x[i] = v * _att(float(i) / SR, 0.001)
	x = _mix_in(x, _env(_bp(_noise(roundi(0.16 * SR), rr), 700, 1.4, 2600), func(t): return sin(PI * minf(1, t / 0.16)) * 0.5), 0.5, 0.01)
	return _finish(_hp(x, 70), 0.8)
func _mk_arrowHit(rr: _Rng) -> PackedFloat32Array:
	var x := _buf(0.16)
	x = _sweep(x, func(t): return 300 - 120 * t, func(t): return exp(-t * 55) * _att(t, 0.001))
	x = _mix_in(x, _env(_bp(_noise(x.size(), rr), 1300, 2), func(t): return exp(-t * 70)), 1.4)
	x = _mix_in(x, _env(_hp(_noise(roundi(0.01 * SR), rr), 3000), func(t): return exp(-t * 400)), 0.8)
	return _finish(x, 0.75)
func _mk_claw(rr: _Rng) -> PackedFloat32Array:
	var x := _buf(0.42)
	for at in [0.0, 0.03 + rr.f() * 0.015]:
		x = _mix_in(x, _env(_bp(_noise(roundi(0.05 * SR), rr), 3200 + rr.f() * 900, 2.5), func(t): return exp(-t * 60) * _att(t, 0.001)), 2.0 if at > 0 else 2.8, at)
	x = _mix_in(x, _env(_bp(_noise(roundi(0.3 * SR), rr), 450, 0.9, 1400), func(t): return pow(sin(PI * minf(1, t / 0.3)), 2)), 0.55, 0.07)
	x = _mix_in(x, _env(_lp(_noise(roundi(0.07 * SR), rr), 320), func(t): return exp(-t * 40) * _att(t, 0.01)), 1.4, 0.2)
	return _finish(x, 0.8)
func _mk_launch(rr: _Rng) -> PackedFloat32Array:
	var x := _buf(0.45)
	x = _mix_in(x, _env(_bp(_noise(roundi(0.2 * SR), rr), 330, 4), func(t): return exp(-t * 28) * _att(t, 0.001)), 3)
	x = _sweep(x, func(t): return 150 - 40 * t, func(t): return exp(-t * 24) * _att(t, 0.002) * 0.8)
	x = _mix_in(x, _env(_hp(_noise(roundi(0.02 * SR), rr), 2500), func(t): return exp(-t * 200)), 0.7)
	var cr := _buf(0.32); var ph := 0.0
	for i in cr.size():
		var t := float(i) / SR
		ph += (85 + 25 * sin(t * 23 + rr.f() * 0.2) + (rr.f() - 0.5) * 30) / SR
		cr[i] = (fmod(ph, 1.0) * 2 - 1) * sin(PI * t / 0.32) * (0.6 + 0.4 * sin(t * 70))
	x = _mix_in(x, _bp(cr, 950, 3), 0.5, 0.06)
	return _finish(x, 0.85)
func _mk_crash(rr: _Rng) -> PackedFloat32Array:
	var x := _buf(0.8)
	x = _sweep(x, func(t): return 38 + 75 * exp(-t * 14), func(t): return exp(-t * 6) * _att(t, 0.003))
	x = _mix_in(x, _env(_lp(_noise(x.size(), rr), 850), func(t): return exp(-t * 7) * _att(t, 0.003)), 2.4)
	x = _grains(x, rr, 14, 0.03, 0.55, 1600, 4200, 0.018, 0.5, 1.6)
	return _finish(_clip(x, 1.8), 0.95)
func _mk_fire(rr: _Rng) -> PackedFloat32Array:
	var x := _buf(0.55)
	x = _mix_in(x, _env(_lp(_noise(x.size(), rr), 1300), func(t): return _att(t, 0.012) * exp(-t * 6)), 1.6)
	x = _mix_in(x, _env(_lp(_noise(roundi(0.08 * SR), rr), 260), func(t): return exp(-t * 40) * _att(t, 0.003)), 3)
	x = _mix_in(x, _env(_bp(_noise(x.size(), rr), 380, 0.7), func(t): return _att(t, 0.02) * exp(-t * 5)), 1.4)
	for k in 28:
		var i := roundi((0.02 + rr.f() * 0.45) * SR); var a := (rr.f() * 2 - 1) * 0.9 * exp(-float(i) / SR * 4)
		for j in 3:
			if i + j < x.size(): x[i + j] += a * (1 - j / 3.0)
	return _finish(x, 0.8)
func _mk_frost(rr: _Rng) -> PackedFloat32Array:
	var x := _buf(0.62); var f := 1.0 + (rr.f() - 0.5) * 0.06
	var hz := [2093, 2637, 3136, 4186]
	for k in 4:
		x = _partials(x, hz[k] * f, [[1, 0.5, 8 + k * 2]], rr, k * 0.03)
	x = _env(x, func(t): return 0.75 + 0.25 * sin(t * TAU * 17))
	x = _mix_in(x, _env(_hp(_noise(roundi(0.3 * SR), rr), 4500), func(t): return exp(-t * 14)), 0.5)
	x = _mix_in(x, _env(_hp(_noise(roundi(0.008 * SR), rr), 3000), func(t): return exp(-t * 500)), 1.4)
	return _finish(x, 0.72)
func _mk_storm(rr: _Rng) -> PackedFloat32Array:
	var x := _buf(0.32); var f := 120.0; var ph := 0.0; var nxt := 0.0
	for i in x.size():
		var t := float(i) / SR
		if t >= nxt:
			f = 60 + rr.f() * 340; nxt = t + 0.006 + rr.f() * 0.014
		ph += f / SR
		x[i] = (1.0 if fmod(ph, 1.0) < 0.5 else -1.0) * exp(-t * 9) * _att(t, 0.001) * 0.55
	var c := _hp(_noise(x.size(), rr), 2200); var on := 1.0
	for i in c.size():
		if i % 96 == 0: on = 1.0 if rr.f() < 0.55 else 0.0
		c[i] *= on * exp(-float(i) / SR * 12)
	x = _mix_in(x, c, 0.9)
	return _finish(_lp(_clip(x, 1.4), 5200), 0.78)
func _mk_earth(rr: _Rng) -> PackedFloat32Array:
	var x := _buf(0.55)
	x = _sweep(x, func(t): return 40 + 35 * exp(-t * 12), func(t): return exp(-t * 9) * _att(t, 0.004))
	x = _grains(x, rr, 30, 0.0, 0.38, 500, 1500, 0.02, 0.55, 1.4)
	return _finish(_clip(x, 1.3), 0.9)
func _mk_shadow(rr: _Rng) -> PackedFloat32Array:
	var x := _buf(0.5)
	for hz in [110.0, 113.4, 55.2]:
		var ph := rr.f()
		for i in x.size():
			ph += hz / SR; x[i] += (fmod(ph, 1.0) * 2 - 1) * 0.4
	var y := 0.0
	for i in x.size():
		var t := float(i) / SR; var fc := 250 + 1300 * exp(-pow(t - 0.07, 2) / 0.004); var a := 1 - exp(-TAU * fc / SR)
		y += a * (x[i] - y); x[i] = y
	x = _env(x, func(t): return _att(t, 0.03) * exp(-t * 7))
	x = _mix_in(x, _env(_bp(_noise(x.size(), rr), 1500, 1), func(t): return _att(t, 0.05) * exp(-t * 8)), 0.35)
	return _finish(x, 0.75)
func _mk_light(rr: _Rng) -> PackedFloat32Array:
	var x := _buf(0.6); var f := 880 + rr.f() * 110
	x = _partials(x, f, [[1, 1, 6], [2.0, 0.5, 9], [3.0, 0.3, 12], [4.2, 0.2, 16]], rr)
	x = _sweep(x, func(t): return 1500 + 9000 * t, func(t): return sin(PI * t / 0.16) * 0.25 if t < 0.16 else 0.0)
	return _finish(x, 0.68)
func _mk_arcane(rr: _Rng) -> PackedFloat32Array:
	var x := _buf(0.36)
	x = _sweep(x, func(t): return (950 - 630 * minf(1, t / 0.3)) * (1 + 0.04 * sin(t * TAU * 30)), func(t): return exp(-t * 9) * _att(t, 0.005))
	x = _sweep(x, func(t): return 2 * (950 - 630 * minf(1, t / 0.3)), func(t): return exp(-t * 12) * _att(t, 0.005) * 0.3)
	return _finish(x, 0.75)

# ---- the interface's sounds (new for the port; made the same way) ----
func _mk_ui_hover(rr: _Rng) -> PackedFloat32Array:
	var x := _buf(0.05)
	x = _mix_in(x, _env(_bp(_noise(x.size(), rr), 2400, 3), func(t): return exp(-t * 120) * _att(t, 0.001)), 1)
	return _finish(x, 0.5)
func _mk_ui_click(rr: _Rng) -> PackedFloat32Array:
	# a knock on oak
	var x := _buf(0.14)
	x = _sweep(x, func(t): return 230 - 90 * minf(1, t / 0.05), func(t): return exp(-t * 45) * _att(t, 0.001))
	x = _mix_in(x, _env(_bp(_noise(roundi(0.05 * SR), rr), 1100, 2.2), func(t): return exp(-t * 90)), 1.3)
	x = _mix_in(x, _env(_hp(_noise(roundi(0.006 * SR), rr), 3500), func(t): return exp(-t * 600)), 0.6)
	return _finish(x, 0.8)
func _mk_ui_confirm(rr: _Rng) -> PackedFloat32Array:
	# a brass bell struck once, over the knock
	var x := _mk_ui_click(rr)
	var y := _buf(0.6)
	y = _partials(y, 784 + rr.f() * 20, [[1, 1, 7], [2.0, 0.35, 10], [2.76, 0.4, 13], [5.4, 0.15, 20]], rr, 0.01)
	y = _mix_in(y, x, 0.8)
	return _finish(y, 0.7)
func _mk_ui_back(rr: _Rng) -> PackedFloat32Array:
	var x := _buf(0.16)
	x = _sweep(x, func(t): return 150 - 60 * minf(1, t / 0.08), func(t): return exp(-t * 35) * _att(t, 0.002))
	x = _mix_in(x, _env(_bp(_noise(roundi(0.06 * SR), rr), 700, 1.8), func(t): return exp(-t * 70)), 1.1)
	return _finish(x, 0.75)
func _mk_ui_coin(rr: _Rng) -> PackedFloat32Array:
	var x := _buf(0.5)
	for k in 3:
		var at := k * 0.06 + rr.f() * 0.02
		x = _partials(x, 2350 + rr.f() * 400, [[1, 1, 22], [1.52, 0.6, 26], [2.4, 0.4, 30]], rr, at)
	x = _mix_in(x, _env(_hp(_noise(roundi(0.01 * SR), rr), 4000), func(t): return exp(-t * 400)), 0.8)
	return _finish(x, 0.6)
func _mk_ui_page(rr: _Rng) -> PackedFloat32Array:
	var x := _buf(0.26)
	x = _mix_in(x, _env(_bp(_noise(x.size(), rr), 900, 0.8, 3600), func(t): return pow(sin(PI * minf(1, t / 0.26)), 2)), 1)
	return _finish(x, 0.5)
func _mk_ui_whoosh(rr: _Rng) -> PackedFloat32Array:
	var x := _buf(0.45)
	x = _mix_in(x, _env(_bp(_noise(x.size(), rr), 300, 0.7, 1600), func(t): return pow(sin(PI * minf(1, t / 0.45)), 3)), 1)
	return _finish(x, 0.55)
func _mk_ui_deny(rr: _Rng) -> PackedFloat32Array:
	var x := _buf(0.3)
	for at in [0.0, 0.11]:
		var y := _buf(0.12)
		y = _sweep(y, func(t): return 110.0, func(t): return exp(-t * 40) * _att(t, 0.002))
		x = _mix_in(x, y, 1, at)
	x = _mix_in(x, _env(_lp(_noise(x.size(), rr), 400), func(t): return exp(-t * 25)), 0.6)
	return _finish(x, 0.7)
func _mk_ui_chime(rr: _Rng) -> PackedFloat32Array:
	# a rising three-note brass chime (a run starts, a relic is taken)
	var x := _buf(1.0)
	var notes := [523.25, 659.25, 783.99]
	for k in 3:
		x = _partials(x, notes[k], [[1, 1, 5], [2.0, 0.4, 8], [3.0, 0.2, 11]], rr, k * 0.09)
	return _finish(x, 0.7)
