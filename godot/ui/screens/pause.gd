# The pause menu (Escape, B with nothing to close, the HUD's Menu, or the battle screen's Quit): the run is saved after
# every step, so leaving a run screen is always safe. Resume, Settings, Main menu, Save and quit (the top bar has the
# Deck). In a battle, where there is no top bar, it also has the Deck, and it is the one pause and quit flow: the battle
# waits while it is open, and Quit battle asks once more, then ends the battle as a quit, which counts as a loss (the
# rules) and still shows the battle report.
extends Control

const Kit := preload("res://godot/ui/core/kit.gd")
const Run := preload("res://godot/run/run.gd")

const WHERE := {"battle": "You'll resume on the map, before this battle.", "stop": "You'll resume on the map, before this stop.",
	"rewards": "You'll resume at your last rewards.", "earlier": "You'll resume on the map, before the last stop."}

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
	var dim := ColorRect.new(); dim.color = Kit.VEIL; Kit.full(dim); add_child(dim)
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
	var coop: bool = main != null and main.coop != null
	v.add_child(Kit.logo(190))
	v.add_child(Kit.label("Menu" if coop else "Paused", "Heading", false, HORIZONTAL_ALIGNMENT_CENTER))
	if coop:   # nothing waits for this player
		v.add_child(Kit.label("The game doesn't pause in co-op.", "Sub", true, HORIZONTAL_ALIGNMENT_CENTER))
	_first = Kit.btn("Resume", "title_gold", close, "back")
	var buttons := [_first, Kit.btn("Settings", "title", func(): close(); main.open_settings())]
	if in_battle():
		buttons.append(Kit.btn("Deck", "title", func(): close(); main.show_pool()))
	if coop:   # leaving leaves the room
		var lv := Kit.btn("Leave run", "title", _confirm_leave)
		lv.name = "LeaveCoop"
		buttons.append(lv)
	elif in_battle():
		var q := Kit.btn("Quit battle", "title", _confirm_quit)
		q.name = "QuitBattle"
		buttons.append(q)
	else:
		buttons.append(Kit.btn("Main menu", "title", func(): close(); main.to_title()))
		buttons.append(Kit.btn("Save and quit", "title", func(): main.quit_game()))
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
	var node = Run.node(main.run, main.run.at) if main and not main.run.is_empty() else null
	var ends: bool = lives <= 1 or (node != null and node.type == "boss")
	var l := Kit.label("This ends your run." if ends else "You lose a life.", "Sub", true, HORIZONTAL_ALIGNMENT_CENTER)
	l.custom_minimum_size.x = 520
	v.add_child(l)
	_first = Kit.btn("Keep fighting", "title_gold", _menu, "back")
	var go := Kit.btn("Quit battle", "red", func(): main.quit_battle())
	go.name = "ConfirmQuit"
	for b in [_first, go]:
		b.custom_minimum_size = Vector2(520, 76)
		v.add_child(b)
	_refocus()

# leaving a co-op run, asked once more
func _confirm_leave() -> void:
	_clear()
	var v := _body
	v.add_child(Kit.label("Leave the run?", "Heading", false, HORIZONTAL_ALIGNMENT_CENTER))
	var host: bool = main.coop.is_host
	# what is saved, and where the team would go on (coop_session.gd would_resume)
	var at: String = main.coop.would_resume()
	var says := ""
	if host: says = "You're the host, so this ends the run for everyone. Nothing is saved yet." if at == "" else "You're the host, so everyone leaves. The run is saved."
	else: says = "You can't rejoin." if at == "" else "You can come back when %s resumes the run." % main.run.coop.names[0]
	if host and WHERE.has(at): says += " " + WHERE[at]
	var l := Kit.label(says, "Sub", true, HORIZONTAL_ALIGNMENT_CENTER)
	l.custom_minimum_size.x = 520
	v.add_child(l)
	_first = Kit.btn("Stay", "title_gold", _menu, "back")
	var go := Kit.btn("End the run" if host and at == "" else "Leave", "red", func(): close(); main.coop_leave())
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
	if main: main.close_overlay(self)
	else: queue_free()
