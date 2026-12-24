# Somebody is missing in a co-op run (Evan, 2026-12-24: "the game should be paused automatically when a player disconnects and only replaced by
# Ai if the other players all agree to continue without waiting"): this lies over the paused game until they are back or everyone here has
# pressed Continue. It also shows while this copy itself is getting back in. main.gd puts it up and takes it down (_hold_panel_sync).
extends Control

const Kit := preload("res://godot/ui/core/kit.gd")

var main: Node
var _body: VBoxContainer
var _first: Control
var _sig := ""

static func _list(names: Array) -> String:
	return str(names[0]) if names.size() == 1 else ", ".join(names.slice(0, -1)) + " and " + str(names[-1])
static func ai_line(names: Array) -> String:
	return "The AI will play for %s." % _list(names)
static func go_text(of: int, yes: int, names: Array) -> String:
	return "Continue without %s (%d/%d)" % [names[0] if names.size() == 1 and str(names[0]).length() < 10 else "them", yes, of]

func _init() -> void:
	name = "HoldPanel"
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP

func build() -> void:
	var dim := ColorRect.new(); dim.color = Kit.VEIL; Kit.full(dim); add_child(dim)
	var c := CenterContainer.new(); Kit.full(c); c.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child(c)
	var frame := Kit.panel("DarkFrame")
	frame.custom_minimum_size = Vector2(760, 0)
	c.add_child(frame)
	_body = Kit.vbox(18)
	frame.add_child(_body)
	refresh()
	Kit.sfx("page")

# hold: coop_session.gd hold; names: the team's, by player number; back: this copy is the one getting back in
func refresh() -> void:
	var s = main.coop
	var back: bool = main.getting_back()
	var hold: Dictionary = s.hold if s != null and not back else {}
	var names: Array = s.battle_names() if not hold.is_empty() else []
	var sig := str([back, hold, names, s.code if s != null else ""])
	if sig == _sig: return
	_sig = sig
	var f := get_viewport().gui_get_focus_owner() if is_inside_tree() else null
	var had := f != null and is_ancestor_of(f)
	for c in _body.get_children():
		_body.remove_child(c); c.queue_free()
	var row := Kit.hbox(18)
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	var menu := Kit.btn("Menu", "", func(): main.open_pause())
	menu.name = "HoldMenu"
	if hold.is_empty():   # this copy lost the host, or is catching up with the others
		_line("Connection lost" if not main.catching_up() else "Rejoining", "Heading", "HoldTitle")
		_line("Reconnecting…" if not main.catching_up() else "Catching up with the battle…", "Sub")
		if not main.run.is_empty(): _first = menu
		else:
			_first = Kit.btn("Leave", "", func(): main.stop_rejoining())
			_first.name = "StopRejoining"
		row.add_child(_first)
	else:
		var of := func(how: Array): return hold.who.filter(func(x): return x[1] in how).map(func(x): return names[x[0]])
		var out: Array = of.call(["left", "lost"])
		var coming: Array = of.call(["back"])
		if out.size(): _line("%s %s" % [_list(out), "left" if of.call(["lost"]).is_empty() else "disconnected"], "Heading", "HoldTitle")
		if coming.size(): _line("%s %s rejoining" % [_list(coming), "is" if coming.size() == 1 else "are"], "Sub" if out.size() else "Heading", "" if out.size() else "HoldTitle")
		if out.size():
			_line("If you continue, the AI plays for %s." % (out[0] if out.size() == 1 else "them"), "Sub")
			var yes: bool = s.i_agree()
			var wait := Kit.btn("Wait", "" if yes else "gold", func(): s.agree(false))
			wait.name = "HoldWait"
			var go := Kit.btn("Continue (%d/%d)" % [hold.yes.size(), hold.of], "gold" if yes else "", func(): s.agree(true))
			go.name = "HoldContinue"
			for b in [wait, go]:
				b.custom_minimum_size = Vector2(290, 76)
				row.add_child(b)
			_first = wait
		else: _first = menu
		row.add_child(menu)
		if s.kind == "steam" and s.code != "" and out.size(): _line("Room code %s" % s.code, "Sub", "HoldCode")
	_body.add_child(row)
	if had or (GameSettings.pad_mode or main.kbd_mode) and main.top_overlay() == self: _first.grab_focus.call_deferred()

func _line(text: String, kind: String, called := "") -> void:
	var l := Kit.label(text, kind, true, HORIZONTAL_ALIGNMENT_CENTER)
	l.custom_minimum_size.x = 700
	if called != "": l.name = called
	_body.add_child(l)

func default_focus() -> Control: return _first

# Escape and B: the menu, where you can leave
func close() -> void:
	if not main.run.is_empty(): main.open_pause()
