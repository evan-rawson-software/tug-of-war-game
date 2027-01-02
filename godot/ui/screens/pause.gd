# The pause menu (Escape, B with nothing to close, the HUD's Menu, or the battle screen's Quit): the run is saved after
# every step, so leaving a run screen is always safe. Resume, Settings, Main menu, Save and quit (the top bar has the
# Deck and the Bonuses). In a battle, where there is no top bar, it also has those, and it is the one pause and quit flow: the battle
# waits while it is open, and Quit battle asks first (ask.gd), then ends the battle as a quit, which counts as a loss (the
# rules) and still shows the battle report.
extends Control

const Kit := preload("res://godot/ui/core/kit.gd")
const Run := preload("res://godot/run/run.gd")

const WHERE := {"battle": "You'll resume at the start of this battle.", "stop": "You'll resume on the map, before this %s.",
	"rewards": "You'll resume at your last rewards.", "earlier": "You'll resume earlier on the map."}
const PLACES := {"shop": "market", "event": "event", "upgrade": "Forge"}

var main: Node
var _first: Button
var _frame: PanelContainer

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

func _menu() -> void:
	var v := Kit.vbox(16)
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	_frame.add_child(v)
	var coop: bool = main != null and main.coop != null
	v.add_child(Kit.logo(190))
	v.add_child(Kit.label("Menu" if coop else "Paused", "Heading", false, HORIZONTAL_ALIGNMENT_CENTER))
	if coop:   # nothing waits for this player
		v.add_child(Kit.label("The game doesn't pause in co-op.", "Sub", true, HORIZONTAL_ALIGNMENT_CENTER))
	_first = Kit.btn("Resume", "title_gold", close, "back")
	var buttons := [_first, Kit.btn("Settings", "title", func(): close(); main.open_settings())]
	if in_battle():
		buttons.append(Kit.btn("Deck", "title", func(): close(); main.show_pool()))
		buttons.append(Kit.btn("Bonuses", "title", func(): close(); main.show_bonuses()))
	if coop:   # leaving leaves the room
		var lv := Kit.btn("Leave run", "title")
		lv.name = "LeaveCoop"
		lv.pressed.connect(_ask_leave.bind(lv))
		buttons.append(lv)
	elif in_battle():
		var q := Kit.btn("Quit battle", "title")
		q.name = "QuitBattle"
		q.pressed.connect(_ask_quit.bind(q))
		buttons.append(q)
	else:
		buttons.append(Kit.btn("Main menu", "title", func(): close(); main.to_title()))
		buttons.append(Kit.btn("Save and quit", "title", func(): main.quit_game()))
	for b in buttons:
		b.custom_minimum_size = Vector2(520, 76)
		v.add_child(b)

# Quit battle counts as a loss and costs a life (the rules); the report still shows
func _ask_quit(by: Button) -> void:
	var lives := int(main.run.get("lives", 0)) if main and not main.run.is_empty() else 0
	var node = Run.node(main.run, main.run.at) if main and not main.run.is_empty() else null
	var ends: bool = lives <= 1 or (node != null and node.type == "boss")
	main.ask(by, {"title": "Quit this battle?", "text": "This ends your run." if ends else "You lose a life.", "yes": "Quit battle", "no": "Keep fighting", "do": main.quit_battle})

# leaving a co-op run
func _ask_leave(by: Button) -> void:
	var host: bool = main.coop.is_host
	# what is saved, and where the team would go on (coop_session.gd would_resume)
	var at: String = main.coop.would_resume()
	var says := ""
	if host: says = "You're the host, so this ends the run for everyone. Nothing is saved yet." if at == "" else "You're the host, so everyone leaves. The run is saved."
	else: says = "You can rejoin at any time."
	if host and WHERE.has(at): says += " " + (WHERE[at] % PLACES.get(Run.node(main.run, main.run.at).type, "battle") if at == "stop" else WHERE[at])
	main.ask(by, {"title": "Leave the run?", "text": says, "yes": "End the run" if host and at == "" else "Leave", "no": "Stay", "do": func(): close(); main.coop_leave()})

func default_focus() -> Control:
	return _first

func close() -> void:
	if main: main.close_overlay(self)
	else: queue_free()
