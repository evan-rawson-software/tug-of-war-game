# Settings (src/audio.js openSettings, src/access.js, docs/accessibility.md, docs/controls.md, docs/credits.md):
# Sound (Master, Music and Battle sounds sliders, all sound off), Accessibility (the five options, each a row of
# choices), Controls (the controller, keyboard and mouse layout), Display (full screen, Steam status), Credits (the
# music, fonts and libraries), Debug (testing switches: the unit art set, Classic or Warband), and a button that
# replays the Guide. Opens over any screen; B, Escape or Done close it.
extends Control

const Kit := preload("res://godot/ui/core/kit.gd")
const Pal := preload("res://godot/ui/theme/palette.gd")
const Icons := preload("res://godot/ui/core/icons.gd")

const TABS := [["sound", "Sound"], ["access", "Accessibility"], ["controls", "Controls"], ["display", "Display"], ["credits", "Credits"], ["debug", "Debug"]]
const ACCESS := [
	["colors", "Team colours", [["standard", "Standard"], ["safe", "Colourblind-safe"]], "Colourblind-safe: your side blue, the enemy orange, everywhere a side is shown."],
	["text", "Text size", [["normal", "Normal"], ["large", "Large"], ["xlarge", "Extra large"]], "All interface text at 100%, 115% or 130%."],
	["bars", "Health bars", [["normal", "Normal"], ["large", "Large"]], "Unit health bars 1.7× bigger, with a dark rim; tower bars taller."],
	["speed", "Battle speed", [["normal", "Normal"], ["slower", "Slower"], ["slowest", "Slowest"]], "Battle time runs at ×1, ×0.75 or ×0.5 of real time. The result never changes."],
	["calm", "Calm effects", [[false, "Off"], [true, "On"]], "No hit flashes, flinches, pop-in bounce, pulsing or shaking."],
]
const CONTROLS := [
	["D-pad, left stick", "Arrow keys", "Move the focus"],
	["A", "Enter, Space, click", "Press the focused thing"],
	["B", "Escape", "Back: close a dialog, deselect; the pause menu on run screens"],
	["X", "", "Battle: next unit's stats. Elsewhere: the screen's info button"],
	["Y", "R", "Second action: Reroll, Turn while placing"],
	["", "Shift+click", "Battle: place a building and keep placing more"],
	["LB / RB", "", "Switch tabs and filters; pick the previous or next building in battle"],
	["LT", "", "Battle: switch 3D and flat lane"],
	["RT", "", "Battle: fast-forward"],
	["Menu (☰)", "", "The screen's main action: Travel, Start battle, Continue"],
	["View (⧉)", "", "Open or close Settings"],
	["Right stick", "Drag, mouse wheel", "Scroll the map; turn 3D scenes"],
]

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
	var dim := ColorRect.new(); dim.color = Color(0.02, 0.01, 0.01, 0.72); Kit.full(dim); add_child(dim)
	var c := CenterContainer.new(); Kit.full(c); c.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child(c)
	var frame := Kit.panel("DarkFrame")
	frame.custom_minimum_size = Vector2(1380, 860)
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
	for tb in TABS:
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
		if main: main.toast("The Guide will show again on each screen.")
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
		var keys := TABS.map(func(x): return x[0])
		var i := keys.find(tab)
		i = (i + (1 if e.is_action_pressed("tow_tab_next") else -1) + keys.size()) % keys.size()
		_tabs[keys[i]].button_pressed = true
		_switch(keys[i])
		_tabs[keys[i]].grab_focus()
		return true
	return false

func close() -> void:
	queue_free()
	if main: main.call_deferred("focus_default")

func _switch(k: String) -> void:
	if k == tab: return
	tab = k
	if _tabs.has(k) and not _tabs[k].button_pressed: _tabs[k].button_pressed = true
	_fill()

func _h(text: String) -> void:
	_body.add_child(Kit.label(text, "InkHeading"))

func _note(text: String) -> void:
	_body.add_child(Kit.label(text, "InkSmall", true))

func _fill() -> void:
	for ch in _body.get_children(): ch.queue_free()
	match tab:
		"sound": _sound()
		"access": _access()
		"controls": _controls()
		"display": _display()
		"credits": _credits()
		"debug": _debug()

func _sound() -> void:
	_h("Sound")
	var a: Dictionary = GameSettings.audio
	for s in [["master", "Master volume"], ["music", "Music"], ["sfx", "Battle sounds"]]:
		var r := Kit.hbox(20)
		var l := Kit.label(s[1], "InkBold"); l.custom_minimum_size.x = 260
		r.add_child(l)
		var sl := HSlider.new()
		sl.min_value = 0; sl.max_value = 100; sl.step = 1
		sl.value = int(a[s[0]])
		sl.custom_minimum_size = Vector2(560, 44)
		sl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		sl.editable = not a.muted
		var val := Kit.label(str(int(a[s[0]])), "InkBold"); val.custom_minimum_size.x = 60
		sl.value_changed.connect(func(x):
			val.text = str(int(x))
			GameSettings.set_value("audio", s[0], int(x)))
		if s[0] != "music":
			sl.drag_ended.connect(func(_c): _sample())
		r.add_child(sl); r.add_child(val)
		_body.add_child(r)
	var mute := Kit.btn("Sound is off: press to turn it on" if a.muted else "Turn all sound off", "", func():
		GameSettings.set_value("audio", "muted", not GameSettings.audio.muted)
		if not GameSettings.audio.muted: _sample()
		_fill())
	_body.add_child(mute)
	_note("Let go of the Master or Battle sounds slider to hear a sample.")

func _sample() -> void:
	var n := ["sword", "club", "twang", "claw", "fire", "launch"]
	GameAudio.play(n[randi() % n.size()])

func _access() -> void:
	_h("Accessibility")
	_note("None of these change the rules: a battle plays out the same with any of them.")
	for o in ACCESS:
		var r := Kit.vbox(6)
		r.add_child(Kit.label(o[1], "InkBold"))
		var h := Kit.hbox(10)
		var g := ButtonGroup.new()
		for ch in o[2]:
			var b := Kit.btn(ch[1], "choice")
			b.toggle_mode = true
			b.button_group = g
			b.button_pressed = GameSettings.access[o[0]] == ch[0]
			b.custom_minimum_size = Vector2(200, 52)
			b.pressed.connect(func(): GameSettings.set_value("access", o[0], ch[0]))
			h.add_child(b)
		r.add_child(h)
		r.add_child(Kit.label(o[3], "InkSmall", true))
		_body.add_child(r)

func _controls() -> void:
	_h("Controls")
	_note("Every screen works with a controller, a mouse or touch, and the keyboard. On a controller a gold glow shows what is in focus, and buttons with a shortcut show its button.")
	var g := GridContainer.new(); g.columns = 3
	g.add_theme_constant_override("h_separation", 28); g.add_theme_constant_override("v_separation", 10)
	for hdr in ["Controller", "Keyboard and mouse", "What it does"]:
		g.add_child(Kit.label(hdr, "InkBold"))
	for row in CONTROLS:
		g.add_child(Kit.label(row[0], "Ink"))
		g.add_child(Kit.label(row[1] if row[1] != "" else "-", "Ink"))
		var w := Kit.label(row[2], "Ink", true); w.custom_minimum_size.x = 520
		g.add_child(w)
	_body.add_child(g)
	_note("PlayStation: ✕ ○ □ △ stand for A B X Y. On Steam Deck the layout is the same as an Xbox controller.")

func _display() -> void:
	_h("Display")
	var fs := Kit.btn("Full screen: on" if GameSettings.display.fullscreen else "Full screen: off", "", func():
		GameSettings.set_value("display", "fullscreen", not GameSettings.display.fullscreen)
		_apply_window()
		_fill())
	_body.add_child(fs)
	_h("Steam")
	var on: bool = SteamService.is_online()
	_body.add_child(Kit.label(("Connected as %s. Saves go to Steam Cloud." % SteamService.get_player_name()) if on else ("Playing offline (%s). Saves stay on this computer." % SteamService.offline_reason), "Ink", true))

static func _apply_window() -> void:
	if DisplayServer.get_name() == "headless": return
	DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN if GameSettings.display.fullscreen else DisplayServer.WINDOW_MODE_WINDOWED)

const ART_CHOICES := [["classic", "Classic"], ["warband", "Warband"]]

func _debug() -> void:
	_h("Debug options")
	_note("Testing switches for the people making the game. They only change how things look, never the rules or your saves.")
	var r := Kit.vbox(6)
	r.add_child(Kit.label("Art set (debug)", "InkBold"))
	var h := Kit.hbox(10)
	var g := ButtonGroup.new()
	var over: String = GameSettings.art_override()
	for ch in ART_CHOICES:
		var b := Kit.btn(ch[1], "choice")
		b.name = "Art_" + ch[0]
		b.toggle_mode = true
		b.button_group = g
		b.button_pressed = GameSettings.debug.art_set == ch[0]
		b.custom_minimum_size = Vector2(200, 52)
		b.pressed.connect(func(): GameSettings.set_value("debug", "art_set", ch[0]); _fill())
		h.add_child(b)
	r.add_child(h)
	var units = load("res://godot/battle/battle_units.gd")
	var have: int = units.count_art("warband")
	var all: int = units.HIT.size()
	var t := "Classic: the unit models the game shipped with. Warband: the new Warcraft-style models and moves (assets/units/v2). "
	t += ("Warband has no models yet, so every unit still shows its Classic model." if have == 0 else
		("Warband has models for %d of %d units; the rest show their Classic model." % [have, all] if have < all else "Warband has models for every unit."))
	t += " The buildings and towers switch with them (Warband: the new Blender buildings and keep, assets/buildings/v2)."
	t += " Takes effect at once on the lane."
	if over != "": t += " Started with --art=%s, which wins over this setting until the game restarts." % over
	r.add_child(Kit.label(t, "InkSmall", true))
	_body.add_child(r)

func _credits() -> void:
	_h("Music")
	for c in GameAudio.credits():
		_body.add_child(Kit.rich("[b]%s[/b] by %s\n[color=#6b5638]%s[/color]" % c, "InkRich"))
	_body.add_child(Kit.rich("All music by Tanner Helland, from %s, under %s (%s). Changes: silence trimmed, loudness levelled, re-encoded as smaller MP3 files." % [GameAudio.SOURCE, GameAudio.LICENCE[0], GameAudio.LICENCE[1]], "InkRich"))
	_h("Fonts")
	_body.add_child(Kit.rich("[b]Cinzel[/b] by The Cinzel Project Authors and [b]Alegreya Sans[/b] by The Alegreya Sans Project Authors, under the SIL Open Font License 1.1.", "InkRich"))
	_h("Software")
	_body.add_child(Kit.rich("Made with the Godot Engine (MIT licence). Steam features through GodotSteam (MIT licence) and Valve's Steamworks SDK. The battle sounds and the interface sounds are made in code.", "InkRich"))
