# Settings:
# Sound (Master, Music and Battle sliders, Mute), Accessibility (five options), Controls (settings_controls.gd: the camera
# options and the keys), Display (full screen, Steam), Credits (the music, fonts and libraries), Debug (the art set, Classic or
# Warband), and a button that replays the Guide. Every option is one row: its name, then its choices
# (docs/screen-rules.md). The frame keeps one size. Opens over any screen; B, Escape or Done close it.
extends Control

const Kit := preload("res://godot/ui/core/kit.gd")
const Pal := preload("res://godot/ui/theme/palette.gd")
const Icons := preload("res://godot/ui/core/icons.gd")

const TABS := [["sound", "Sound"], ["access", "Accessibility"], ["controls", "Controls"], ["display", "Display"], ["credits", "Credits"], ["debug", "Debug"]]
# Debug has only the art sets to choose from, and the builds leave the older two out
static func tabs() -> Array: return TABS.filter(func(x): return x[0] != "debug" or Units.older_art())
# each: key, name, [value, label] choices, and a short line only where the name doesn't say enough
const ACCESS := [
	["colors", "Team colours", [["standard", "Standard"], ["safe", "Colourblind-safe"]], ""],
	["text", "Text size", [["normal", "Normal"], ["large", "Large"], ["xlarge", "Extra large"]], ""],
	["bars", "Health bars", [["normal", "Normal"], ["large", "Large"]], ""],
	["speed", "Battle speed", [["normal", "Normal"], ["slower", "Slower"], ["slowest", "Slowest"]], ""],
	["calm", "Calm effects", [[false, "Off"], [true, "On"]], "No flashes, bouncing or shaking."],
]
const Units := preload("res://godot/battle/battle_units.gd")
const ControlsPage := preload("res://godot/ui/screens/settings_controls.gd")

var main: Node
var tab := "sound"
var _body: VBoxContainer
var _tabs := {}
var _done: Button

func _init() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP

func build(start := "") -> void:
	if start != "": tab = start
	var dim := ColorRect.new(); dim.color = Kit.VEIL; Kit.full(dim); add_child(dim)
	var c := CenterContainer.new(); Kit.full(c); c.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child(c)
	var frame := Kit.panel("DarkFrame")
	frame.custom_minimum_size = Vector2(1380, 860)   # one size, so switching tabs never moves it
	c.add_child(frame)
	var v := Kit.vbox(16)
	frame.add_child(v)
	var top := Kit.hbox(16)
	var gear := Kit.icon(Icons.run_icon("gear", 96), 52)
	top.add_child(gear)
	var t := Kit.label("Settings", "Heading")
	t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	top.add_child(t)
	_done = Kit.btn("Done", "gold", close, "back")
	top.add_child(_done)
	v.add_child(top)
	var row := Kit.hbox(20)
	row.size_flags_vertical = Control.SIZE_EXPAND_FILL
	v.add_child(row)
	var side := Kit.vbox(10)
	side.custom_minimum_size.x = 300
	var g := ButtonGroup.new()
	for tb in tabs():
		var b := Kit.btn(tb[1], "tab", func(): _switch(tb[0]))
		b.toggle_mode = true
		b.button_group = g
		b.button_pressed = tb[0] == tab
		b.custom_minimum_size = Vector2(280, 64)
		side.add_child(b)
		_tabs[tb[0]] = b
	side.add_child(Kit.spacer(0, 0, true))
	var replay := Kit.btn("Replay the Guide", "", func():
		GameSettings.guide = {"v": 1, "done": false, "seen": []}
		GameSettings.save()
		if main: main.toast("The Guide is back on.")
	)
	replay.custom_minimum_size = Vector2(280, 60)
	side.add_child(replay)
	row.add_child(side)
	var parch := Kit.panel("Parchment")
	parch.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var sc := ScrollContainer.new()
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	sc.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_body = Kit.vbox(18)
	_body.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sc.add_child(_body)
	parch.add_child(sc)
	row.add_child(parch)
	_fill()
	Kit.sfx("page")
	if not Kit.calm():
		frame.pivot_offset = Vector2(690, 430)
		frame.scale = Vector2(0.94, 0.94); frame.modulate.a = 0
		var tw := create_tween().set_parallel()
		tw.tween_property(frame, "scale", Vector2.ONE, 0.22).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		tw.tween_property(frame, "modulate:a", 1.0, 0.15)

func default_focus() -> Control:
	return _tabs.get(tab)

func handle(e: InputEvent) -> bool:
	if e.is_action_pressed("tow_tab_next") or e.is_action_pressed("tow_tab_prev"):
		var keys := tabs().map(func(x): return x[0])
		var i := keys.find(tab)
		i = (i + (1 if e.is_action_pressed("tow_tab_next") else -1) + keys.size()) % keys.size()
		_tabs[keys[i]].button_pressed = true
		_switch(keys[i])
		_tabs[keys[i]].grab_focus()
		return true
	return false

func close() -> void:
	if main: main.close_overlay(self)
	else: queue_free()

func _switch(k: String) -> void:
	if k == tab: return
	tab = k
	if _tabs.has(k) and not _tabs[k].button_pressed: _tabs[k].button_pressed = true
	_fill()

func _h(text: String) -> void:
	_body.add_child(Kit.label(text, "InkHeading"))

# one option: its name on the left, its choices on the right, an optional short line under them
func _option(name: String, choices: Array, now, cb: Callable, line := "") -> void:
	var r := Kit.hbox(20)
	var l := Kit.label(name, "InkBold")
	l.custom_minimum_size = Vector2(230, 52)
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	l.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	r.add_child(l)
	var v := Kit.vbox(4)
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	r.add_child(v)
	var h := Kit.hbox(10)
	v.add_child(h)
	var g := ButtonGroup.new()
	for ch in choices:
		var b := Kit.btn(ch[1], "choice")
		b.toggle_mode = true
		b.button_group = g
		b.button_pressed = now == ch[0]
		b.custom_minimum_size = Vector2(190, 52)
		b.name = "Opt_" + str(ch[0])
		b.pressed.connect(func(): cb.call(ch[0]))
		h.add_child(b)
	if line != "": v.add_child(Kit.label(line, "InkSmall", true))
	_body.add_child(r)

func _fill() -> void:
	for ch in _body.get_children(): ch.queue_free()
	match tab:
		"sound": _sound()
		"access": _access()
		"controls": ControlsPage.fill(_body)
		"display": _display()
		"credits": _credits()
		"debug": _debug()

func _sound() -> void:
	var a: Dictionary = GameSettings.audio
	for s in [["master", "Master"], ["music", "Music"], ["sfx", "Battle"]]:
		var r := Kit.hbox(20)
		var l := Kit.label(s[1], "InkBold"); l.custom_minimum_size.x = 230
		r.add_child(l)
		var sl := HSlider.new()
		sl.min_value = 0; sl.max_value = 100; sl.step = 1
		sl.value = int(a[s[0]])
		sl.custom_minimum_size = Vector2(440, 44)
		sl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		sl.editable = not a.muted
		var val := Kit.label(str(int(a[s[0]])), "InkBold"); val.custom_minimum_size.x = 60
		sl.value_changed.connect(func(x):
			val.text = str(int(x))
			GameSettings.set_value("audio", s[0], int(x)))
		if s[0] != "music":
			sl.drag_ended.connect(func(_c): _sample())
		r.add_child(sl); r.add_child(val)
		if a.muted: r.modulate.a = 0.45
		_body.add_child(r)
	_option("Mute", [[false, "Off"], [true, "On"]], a.muted, func(on):
		GameSettings.set_value("audio", "muted", on)
		if not on: _sample()
		_fill())

func _sample() -> void:
	var n := ["sword", "heavy", "bow", "bite", "fire", "spear"]
	GameAudio.play(n[randi() % n.size()])

func _access() -> void:
	for o in ACCESS:
		_option(o[1], o[2], GameSettings.access[o[0]], func(x): GameSettings.set_value("access", o[0], x), o[3])

func _display() -> void:
	_option("Full screen", [[false, "Off"], [true, "On"]], GameSettings.display.fullscreen, func(on):
		GameSettings.set_value("display", "fullscreen", on)
		_apply_window())
	var on: bool = SteamService.is_online()
	var r := Kit.hbox(20)
	var l := Kit.label("Steam", "InkBold"); l.custom_minimum_size.x = 230
	r.add_child(l)
	var st := Kit.label(SteamService.get_player_name() if on else "Offline. Saves stay on this computer.", "Ink", true)
	st.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	r.add_child(st)
	_body.add_child(r)

static func _apply_window() -> void:
	if DisplayServer.get_name() == "headless": return
	DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN if GameSettings.display.fullscreen else DisplayServer.WINDOW_MODE_WINDOWED)

const ART_CHOICES := [["ink", "Ink Legend"], ["warband", "Warband"], ["classic", "Classic"]]

func _debug() -> void:
	var over: String = GameSettings.art_override()
	_option("Art set", ART_CHOICES, GameSettings.debug.art_set, func(x): GameSettings.set_value("debug", "art_set", x),
		("Started with --art=%s, which wins until the game restarts." % over) if over != "" else "")

func _credits() -> void:
	_h("Music")
	for c in GameAudio.credits():
		_body.add_child(Kit.rich("[b]%s[/b] by %s\n[color=#6b5638]%s[/color]" % c, "InkRich"))
	_body.add_child(Kit.rich("All music by Tanner Helland, from %s, under %s (%s). Changes: silence trimmed, loudness levelled, re-encoded as smaller MP3 files." % [GameAudio.SOURCE, GameAudio.LICENCE[0], GameAudio.LICENCE[1]], "InkRich"))
	_h("Fonts")
	_body.add_child(Kit.rich("[b]Cinzel[/b] by The Cinzel Project Authors and [b]Alegreya Sans[/b] by The Alegreya Sans Project Authors, under the SIL Open Font License 1.1.", "InkRich"))
	_h("Software")
	_body.add_child(Kit.rich("Made with the Godot Engine (MIT licence). Steam features through GodotSteam (MIT licence) and Valve's Steamworks SDK. The battle sounds and the interface sounds are made in code.", "InkRich"))
