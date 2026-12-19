# The pause menu (Escape, B with nothing to close, the HUD's Menu, or the battle screen's Quit): the run is saved after
# every step, so leaving a run screen is always safe. Resume, Settings, Your pool, Save and return to the title, Quit
# the game. In a battle it is the one pause and quit flow: the battle waits while it is open, and Quit battle asks once
# more, then ends the battle as a quit, which counts as a loss (the rules) and still shows the battle report.
extends Control

const Kit := preload("res://godot/ui/core/kit.gd")
const Icons := preload("res://godot/ui/core/icons.gd")

var main: Node
var _first: Button
var _frame: PanelContainer
var _body: VBoxContainer

func _init() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP

func in_battle() -> bool:
	return main != null and main.battle_node != null

func build() -> void:
	var dim := ColorRect.new(); dim.color = Color(0.02, 0.01, 0.01, 0.75); Kit.full(dim); add_child(dim)
	var c := CenterContainer.new(); Kit.full(c); c.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child(c)
	_frame = Kit.panel("DarkFrame")
	_frame.custom_minimum_size = Vector2(620, 0)
	c.add_child(_frame)
	_menu()
	if not Kit.calm():
		_frame.modulate.a = 0
		create_tween().tween_property(_frame, "modulate:a", 1.0, 0.15)
	Kit.sfx("page")

func _clear() -> void:
	if _body:
		_frame.remove_child(_body)
		_body.queue_free()
	_body = Kit.vbox(16)
	_body.alignment = BoxContainer.ALIGNMENT_CENTER
	_frame.add_child(_body)

func _menu() -> void:
	_clear()
	var v := _body
	var crest := Kit.icon(Icons.crest(360), 200)
	crest.custom_minimum_size = Vector2(300, 150)
	v.add_child(crest)
	v.add_child(Kit.label("Menu" if main != null and main.coop != null else "Paused", "Heading", false, HORIZONTAL_ALIGNMENT_CENTER))
	var buttons: Array
	if main != null and main.coop != null:   # co-op: nothing waits, and leaving leaves the room (src/run-ui.js confirmLeave)
		v.add_child(Kit.label("The team plays on while this menu is open.", "Sub", true, HORIZONTAL_ALIGNMENT_CENTER))
		_first = Kit.btn("Resume", "title_gold", close, "back")
		var lv := Kit.btn("Leave the co-op run", "title", _confirm_leave)
		lv.name = "LeaveCoop"
		buttons = [_first, Kit.btn("Settings", "title", func(): close(); main.open_settings()),
			Kit.btn("Your pool", "title", func(): close(); main.show_pool()), lv]
	elif in_battle():
		v.add_child(Kit.label("The battle waits while this menu is open.", "Sub", true, HORIZONTAL_ALIGNMENT_CENTER))
		_first = Kit.btn("Resume battle", "title_gold", close, "back")
		var q := Kit.btn("Quit battle", "title", _confirm_quit)
		q.name = "QuitBattle"
		buttons = [_first, Kit.btn("Settings", "title", func(): close(); main.open_settings()),
			Kit.btn("Your pool", "title", func(): close(); main.show_pool()), q]
	else:
		v.add_child(Kit.label("Your run is saved after every step.", "Sub", true, HORIZONTAL_ALIGNMENT_CENTER))
		_first = Kit.btn("Resume", "title_gold", close, "back")
		buttons = [_first,
			Kit.btn("Settings", "title", func(): close(); main.open_settings()),
			Kit.btn("Your pool", "title", func(): close(); main.show_pool()),
			Kit.btn("Save and return to title", "title", func(): close(); main.to_title()),
			Kit.btn("Quit the game", "title", func(): main.quit_game())]
	for b in buttons:
		b.custom_minimum_size = Vector2(520, 76)
		v.add_child(b)
	_refocus()

# Quit battle, asked once more: it counts as a loss and costs a life (the rules); the report still shows
func _confirm_quit() -> void:
	_clear()
	var v := _body
	v.add_child(Kit.label("Quit this battle?", "Heading", false, HORIZONTAL_ALIGNMENT_CENTER))
	var lives := int(main.run.get("lives", 0)) if main and not main.run.is_empty() else 0
	var l := Kit.label("It counts as a loss and costs a life (you have %d). The battle report still shows." % lives, "Sub", true, HORIZONTAL_ALIGNMENT_CENTER)
	l.custom_minimum_size.x = 520
	v.add_child(l)
	_first = Kit.btn("Keep fighting", "title_gold", _menu, "back")
	var go := Kit.btn("Quit battle", "red", func(): main.quit_battle())
	go.name = "ConfirmQuit"
	for b in [_first, go]:
		b.custom_minimum_size = Vector2(520, 76)
		v.add_child(b)
	_refocus()

# leaving a co-op run, asked once more (the demo's words)
func _confirm_leave() -> void:
	_clear()
	var v := _body
	v.add_child(Kit.label("Leave the co-op run?", "Heading", false, HORIZONTAL_ALIGNMENT_CENTER))
	var host: bool = main.coop.is_host
	var l := Kit.label("You're the host: the run lives on your copy of the game, so leaving ends it for everyone." if host else "The team goes on without you; your part plays on its own. You can't rejoin this run.", "Sub", true, HORIZONTAL_ALIGNMENT_CENTER)
	l.custom_minimum_size.x = 520
	v.add_child(l)
	_first = Kit.btn("Stay", "title_gold", _menu, "back")
	var go := Kit.btn("Close the room for everyone" if host else "Leave the room", "red", func(): close(); main.coop_leave())
	go.name = "ConfirmLeave"
	for b in [_first, go]:
		b.custom_minimum_size = Vector2(520, 76)
		v.add_child(b)
	_refocus()

func _refocus() -> void:
	if main != null and (GameSettings.pad_mode or main.kbd_mode):
		_first.grab_focus.call_deferred()

func default_focus() -> Control:
	return _first

func close() -> void:
	queue_free()
	if main: main.call_deferred("focus_default")
