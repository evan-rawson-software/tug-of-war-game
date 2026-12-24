# Autoload GameSettings: the player's settings, kept between sessions through SteamService's cloud save ("settings"
# slot, with a local copy). Sound levels, the five Accessibility options (docs/accessibility.md), the Guide's progress, and which
# kind of input the player used last (controller prompts, docs/controls.md), the battle camera's Controls, and the Debug options (debug.art_set: the
# unit art, "ink", "warband" or "classic"; the command line's --art=ink wins over it, see art_set()).
# Other code reads it and listens to `changed(section)`; nothing here touches the rules.
extends Node

const Pal := preload("res://godot/ui/theme/palette.gd")

signal changed(section: String)
signal input_mode_changed(pad: bool)

const TEXT := {"normal": 1.0, "large": 1.15, "xlarge": 1.3}
const BARS := {"normal": 1.0, "large": 1.7}
const SPEED := {"normal": 1.0, "slower": 0.75, "slowest": 0.5}

var audio := {"master": 80, "sfx": 80, "music": 60, "muted": false}
var access := {"colors": "standard", "text": "normal", "bars": "normal", "speed": "normal", "calm": false}
var guide := {"v": 1, "done": false, "seen": []}
var display := {"fullscreen": true}
var controls := {"edge_pan": true, "camera_speed": 100}   # the battle camera: the mouse at the screen's edge moves it; percent
var debug := {"art_set": "ink", "art_v": 2}
var coop := {"name": "", "address": "", "key": ""}   # the co-op screen: the name you play under, the last address you joined, coop_key()
const ART_SETS := ["classic", "warband", "ink"]
var pad_mode := false       # true while the last input came from a controller
var loaded := false

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	add_child(preload("res://godot/ui/core/pad_repeat.gd").new())
	load_all()

func load_all() -> void:
	var txt := ""
	var svc := get_node_or_null("/root/SteamService")
	if svc:
		txt = svc.load_file("settings")
	var d = JSON.parse_string(txt) if txt != "" else null
	var had_debug: bool = typeof(d) == TYPE_DICTIONARY and typeof(d.get("debug")) == TYPE_DICTIONARY
	var old_v = d.debug.get("art_v", 1) if had_debug else 2
	if typeof(d) == TYPE_DICTIONARY:
		for k in ["audio", "access", "guide", "display", "controls", "debug", "coop"]:
			if typeof(d.get(k)) == TYPE_DICTIONARY:
				get(k).merge(d[k], true)
	for k in ["master", "sfx", "music"]:
		audio[k] = clampi(int(audio[k]), 0, 100)
	controls.edge_pan = bool(controls.edge_pan)
	controls.camera_speed = clampi(int(controls.camera_speed), 50, 200)
	if not TEXT.has(access.text): access.text = "normal"
	if not BARS.has(access.bars): access.bars = "normal"
	if not SPEED.has(access.speed): access.speed = "normal"
	if access.colors != "safe": access.colors = "standard"
	# settings saved before Ink Legend came (2026-12-24) had Warband as the art set nobody chose
	if not str(debug.get("art_set")) in ART_SETS or (had_debug and int(old_v) < 2 and debug.art_set == "warband"): debug.art_set = "ink"
	debug.art_v = 2
	loaded = true

func save() -> void:
	var svc := get_node_or_null("/root/SteamService")
	var d := {"format": "tugofwar.settings", "version": 1, "audio": audio, "access": access, "guide": guide, "display": display, "controls": controls, "debug": debug, "coop": coop}
	if svc:
		svc.save_file("settings", JSON.stringify(d))

func set_value(section: String, key: String, value) -> void:
	var d: Dictionary = get(section)
	if d.get(key) == value:
		return
	d[key] = value
	save()
	changed.emit(section)

# the co-op run this copy was last a guest in is over, or its room is gone
func forget_room() -> void:
	if coop.erase("last"): save()

# who this player is on a local network, where no Steam account says it: a number made up once, by which a saved co-op run knows them again
func coop_key() -> String:
	if str(coop.get("key", "")) == "":
		coop.key = Crypto.new().generate_random_bytes(12).hex_encode()
		save()
	return str(coop.key)

# ---------- what the rest of the game asks ----------
func text_scale() -> float: return TEXT.get(access.text, 1.0)
func bar_scale() -> float: return BARS.get(access.bars, 1.0)
func battle_speed() -> float: return SPEED.get(access.speed, 1.0)
func calm() -> bool: return bool(access.calm)
func motion() -> float: return 0.0 if access.calm else 1.0
func team() -> Dictionary: return Pal.TEAM_SAFE if access.colors == "safe" else Pal.TEAM_STANDARD

# the unit art set drawn: --art=classic|warband|ink on the command line, else the Debug setting
func art_override() -> String:
	for a in OS.get_cmdline_user_args() + OS.get_cmdline_args():
		if a.begins_with("--art=") and a.substr(6).to_lower() in ART_SETS: return a.substr(6).to_lower()
	return ""
func art_set() -> String:
	var o := art_override()
	return o if o != "" else str(debug.art_set)

# ---------- last input: controller or not ----------
func _input(e: InputEvent) -> void:
	var pad := pad_mode
	if e is InputEventJoypadButton and e.pressed:
		pad = true
	elif e is InputEventJoypadMotion and absf(e.axis_value) > 0.5:
		pad = true
	elif (e is InputEventMouseButton and e.pressed) or e is InputEventScreenTouch:
		pad = false
	elif e is InputEventMouseMotion and e.relative.length() > 6:
		pad = false
	if pad != pad_mode:
		pad_mode = pad
		input_mode_changed.emit(pad)
