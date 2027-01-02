# Settings > Controls: the battle camera's two options (GameSettings.controls), then the keys in short groups. The
# battle's keys come from godot/battle_ui/keys.gd, shown as they are printed on the player's own keyboard.
extends RefCounted

const Kit := preload("res://godot/ui/core/kit.gd")
const Keys := preload("res://godot/battle_ui/keys.gd")

# [what it does, keyboard and mouse, controller]; {Name} is a key of keys.gd, {w a s d} a letter by position
const GROUPS := [
	["Camera", [
		["Move", "{W}{A}{S}{D}, arrows, middle drag", "Right stick"],
		["Rotate", "Right drag, {ViewLeft} {ViewRight}", "LT + right stick"],
		["Zoom", "Mouse wheel", ""],
		["Your base", "{Base}", ""],
		["The fight", "{Fight}", ""],
		["Reset", "{ResetView}", "L3"],
	]],
	["Building", [
		["Pick a building", "1–9, 0, {PrevCard} {NextCard}", "LB RB"],
		["Place, select", "Click", "D-pad, A"],
		["Place more", "Shift+click", ""],
		["Select the one behind", "Click again", ""],
		["Turn", "{Turn}", "Y"],
		["Cancel", "Right-click, {Cancel}", "B"],
		["Upgrade", "{Upgrade}", ""],
		["Path A, path B", "{PathA}, {PathB}", ""],
		["Pick up", "{PickUp}", "X"],
		["Sell", "{Sell}", ""],
		["Lane, outpost or blade", "{Road}", "RT"],
		["Next unit", "{NextUnit}", "Y"],
		["Last round's damage", "{LastRound}", ""],
		["Gold mine, tower", "{GoldMine}, {TowerUpgrade}", ""],
		["Tower's element (Ilvane)", "{TowerElement}", ""],
		["Tame (Fenja)", "{Tame}", ""],
		["Fight", "{StartRound}", "Menu ☰"],
	]],
	["Fight", [
		["Speed", "1 2 4, {Speed}", "RT"],
		["Tower's target", "Click the tower or {Target}, then an enemy", "Y"],
		["Next target", "{PrevCard} {NextCard}", "LB RB"],
		["Next unit", "{NextUnit}", "X"],
	]],
	["Co-op", [
		["A teammate's base", "{Partner}", "R3"],
		["A teammate's deck", "{TeamDeck}", "R3, then X"],
	]],
	["Menus", [
		["Back, menu", "{Cancel}", "B"],
		["Settings", "", "View ⧉"],
		["Main button", "{StartRound}", "Menu ☰"],
		["Reroll", "{Turn}", "Y"],
		["Tabs", "{PrevCard} {NextCard}", "LB RB"],
	]],
	["Keyboard only", [
		["Next button, press", "Tab, Enter", "D-pad, A"],
		["Move the placing tile", "Shift+arrows", "D-pad"],
	]],
]

static func fill(body: VBoxContainer) -> void:
	var c: Dictionary = GameSettings.controls
	var r := _row(body, "Pan at the screen's edge")
	var g := ButtonGroup.new()
	for on in [false, true]:
		var b := Kit.btn("On" if on else "Off", "choice")
		b.name = "EdgeOn" if on else "EdgeOff"
		b.toggle_mode = true; b.button_group = g; b.button_pressed = c.edge_pan == on
		b.custom_minimum_size = Vector2(140, 52)
		b.pressed.connect(func(): GameSettings.set_value("controls", "edge_pan", on))
		r.add_child(b)
	r = _row(body, "Camera speed")
	var sl := HSlider.new(); sl.name = "CameraSpeed"
	sl.min_value = 50; sl.max_value = 200; sl.step = 10
	sl.value = int(c.camera_speed)
	sl.custom_minimum_size = Vector2(400, 44)
	sl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var val := Kit.label("%d%%" % int(c.camera_speed), "InkBold"); val.custom_minimum_size.x = 80
	sl.value_changed.connect(func(x):
		val.text = "%d%%" % int(x)
		GameSettings.set_value("controls", "camera_speed", int(x)))
	r.add_child(sl); r.add_child(val)
	for gr in GROUPS:
		var head := Kit.label(gr[0], "InkHeading")
		body.add_child(head)
		var t := GridContainer.new(); t.columns = 3
		t.add_theme_constant_override("h_separation", 28); t.add_theme_constant_override("v_separation", 6)
		for row in gr[1]:
			var what := Kit.label(row[0], "Ink"); what.custom_minimum_size.x = 300
			var keys := Kit.label(text(row[1]), "InkBold"); keys.custom_minimum_size.x = 380
			t.add_child(what); t.add_child(keys); t.add_child(Kit.label(row[2], "Ink"))
		body.add_child(t)
	body.add_child(Kit.label("PlayStation: ✕ ○ □ △ are A B X Y.", "InkSmall", true))

static func _row(body: VBoxContainer, name: String) -> HBoxContainer:
	var r := Kit.hbox(20)
	var l := Kit.label(name, "InkBold"); l.custom_minimum_size.x = 300
	r.add_child(l); body.add_child(r)
	return r

static func text(s: String) -> String:
	for id in Keys.KEY: s = s.replace("{%s}" % id, Keys.label(id))
	for k in [KEY_W, KEY_A, KEY_S, KEY_D]: s = s.replace("{%s}" % OS.get_keycode_string(k), Keys.key_label(k))
	return s
