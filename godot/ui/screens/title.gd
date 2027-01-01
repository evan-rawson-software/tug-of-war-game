# The title screen: the lane, both towers and the armies marching in 3D behind, the logo, and the menu: Continue (grey
# while no run is saved), New run (main.gd start_new asks first when it would replace a saved run), Online Co-op, Run history, Settings, Quit.
# Every option keeps its words and its place, saved run or not (Evan, 2026-12-31: "I dont like menu options changing").
# The buttons keep their full size and the logo takes the room that's left, so the last button always shows.
extends "res://godot/ui/core/screen.gd"

const LATE_S := 0.6        # after the splash, presses meant for it are dropped this long

var _first: Button
var _late := 0.0

func music() -> String: return "title"

func enter(d := {}) -> void:
	if d.get("after_splash", false): _late = LATE_S
	guide_screen = "newRun"
	main.stage.show_scene("title", {}, "title")
	# a dark band on the left so the menu reads over the scene
	var band := TextureRect.new()
	var g := GradientTexture2D.new()
	g.fill_from = Vector2(0, 0); g.fill_to = Vector2(1, 0)
	var gr := Gradient.new(); gr.set_color(0, Color(0.06, 0.04, 0.03, 0.88)); gr.set_color(1, Color(0.06, 0.04, 0.03, 0.0))
	gr.add_point(0.55, Color(0.06, 0.04, 0.03, 0.7))
	g.gradient = gr; g.width = 256; g.height = 4
	band.texture = g
	band.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	band.stretch_mode = TextureRect.STRETCH_SCALE
	band.set_anchors_and_offsets_preset(Control.PRESET_LEFT_WIDE)
	band.offset_right = 1080
	band.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(band)
	var col := Kit.vbox(14)
	col.set_anchors_and_offsets_preset(Control.PRESET_LEFT_WIDE)
	col.offset_left = 110; col.offset_right = 760; col.offset_top = 24; col.offset_bottom = -34
	col.alignment = BoxContainer.ALIGNMENT_CENTER
	add_child(col)
	var logo := Kit.logo(200)
	logo.size_flags_vertical = Control.SIZE_EXPAND_FILL
	logo.size_flags_stretch_ratio = 1.0
	col.add_child(logo)
	var saved: Dictionary = main.saved_summary()
	var live := not saved.is_empty()
	var menu := Kit.vbox(12)
	menu.alignment = BoxContainer.ALIGNMENT_CENTER
	var cb := Kit.btn("Continue run", "title_gold" if live else "title", main.continue_run, "main" if live else "")
	cb.set_meta("tut", "continue")
	if not live:
		cb.disabled = true
		cb.focus_mode = Control.FOCUS_NONE
		cb.mouse_default_cursor_shape = Control.CURSOR_ARROW
	menu.add_child(cb)
	var nb := Kit.btn("New run", "title" if live else "title_gold", main.start_new, "" if live else "main")
	nb.set_meta("tut", "newRun")
	menu.add_child(nb)
	_first = cb if live else nb
	var co := Kit.btn("Online Co-op", "title", func(): main.show_screen("coop"))
	co.name = "CoopButton"
	co.tooltip_text = "2 to 4 players, over Steam or your local network"
	menu.add_child(co)
	var hb := Kit.btn("Run history", "title", func(): main.show_screen("history"))
	menu.add_child(hb)
	var sb := Kit.btn("Settings", "title", main.open_settings)
	sb.set_meta("tut", "settings")
	menu.add_child(sb)
	menu.add_child(Kit.btn("Quit", "title", main.quit_game))
	for b in menu.get_children():
		b.custom_minimum_size = Vector2(560, 78)
	col.add_child(menu)
	# the gold one's frame is a little taller: both get its height, whichever is gold
	var tall := maxf(cb.get_combined_minimum_size().y, nb.get_combined_minimum_size().y)
	for b in [cb, nb]: b.custom_minimum_size.y = tall
	var words: String = main.saved_line(saved) if live else " "   # its line stays, so the options don't move
	col.add_child(Kit.label(words.left(1).to_upper() + words.substr(1), "Sub", true, HORIZONTAL_ALIGNMENT_CENTER))
	# who is signed in to Steam, bottom right
	if SteamService.is_online():
		var info := Kit.label("Steam: " + SteamService.get_player_name(), "Small", false, HORIZONTAL_ALIGNMENT_RIGHT)
		info.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
		info.offset_left = -900; info.offset_top = -56; info.offset_right = -36; info.offset_bottom = -20
		add_child(info)
	if not Kit.calm():
		var i := 0
		for b in menu.get_children():
			b.modulate.a = 0
			var tw := create_tween()
			tw.tween_interval(0.08 * i)
			tw.tween_property(b, "modulate:a", 1.0, 0.25)
			i += 1

# The splash leaves by itself, so a press to hurry it along can land here: it must not start a run
func _process(dt: float) -> void:
	_late -= minf(dt, 0.1)   # the first picture of the battle can take a while, and presses wait behind it

func _input(e: InputEvent) -> void:
	if _late <= 0.0 or not is_press(e): return
	GameSettings._input(e)   # it still tells what you play with
	get_viewport().set_input_as_handled()

func default_focus() -> Control:
	return _first

func on_back() -> bool:
	return true
