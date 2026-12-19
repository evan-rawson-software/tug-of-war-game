# The title screen: the lane, both towers and the armies marching in 3D behind, the Rope Crest and the game's name, and
# the menu: Continue (when a run is saved), New run (asks twice when it would replace a saved run), Run history,
# Settings, Quit. Wording from src/run-ui.js toTitle.
extends "res://godot/ui/core/screen.gd"

var _first: Button

func music() -> String: return "title"

func enter(_d := {}) -> void:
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
	col.offset_left = 110; col.offset_right = 760; col.offset_top = 60; col.offset_bottom = -40
	col.alignment = BoxContainer.ALIGNMENT_CENTER
	add_child(col)
	var crest := Kit.icon(Icons.crest(640), 260)
	crest.custom_minimum_size = Vector2(520, 260)
	col.add_child(crest)
	var t := Kit.label("Tug of War", "Title", false, HORIZONTAL_ALIGNMENT_CENTER)
	t.add_theme_font_size_override("font_size", 96)
	col.add_child(t)
	var s := Kit.label("PULL.  HOLD.  BREAK THEIR TOWER.", "Sub", false, HORIZONTAL_ALIGNMENT_CENTER)
	col.add_child(s)
	col.add_child(Kit.spacer(0, 22))
	var saved: Dictionary = main.saved_summary()
	var live := not saved.is_empty()
	var menu := Kit.vbox(14)
	menu.alignment = BoxContainer.ALIGNMENT_CENTER
	if live:
		var cb := Kit.btn("Continue run", "title_gold", main.continue_run, "main")
		cb.set_meta("tut", "continue")
		menu.add_child(cb)
		_first = cb
	var nb := Kit.btn("New run", "title" if live else "title_gold", null, "" if live else "main")
	nb.set_meta("tut", "newRun")
	if live:
		Kit.two_tap(nb, "Press again: replaces the saved run", main.new_run)
	else:
		nb.pressed.connect(main.new_run)
		_first = nb
	menu.add_child(nb)
	var co := Kit.btn("Co-op", "title", func(): main.show_screen("coop"))
	co.name = "CoopButton"
	co.tooltip_text = "One run together, 2 to 4 players: Steam friends or Direct IP"
	menu.add_child(co)
	var hb := Kit.btn("Run history", "title", func(): main.show_screen("history"))
	menu.add_child(hb)
	var sb := Kit.btn("Settings", "title", main.open_settings)
	sb.set_meta("tut", "settings")
	menu.add_child(sb)
	menu.add_child(Kit.btn("Quit", "title", main.quit_game))
	for b in menu.get_children():
		b.custom_minimum_size = Vector2(560, 84)
	col.add_child(menu)
	if live:
		var bt: Dictionary = saved.get("battles", {})
		var note := Kit.label("Saved run: %d/%d lives · %d wins. A new run replaces it." % [int(saved.lives), int(Run.CFG().lives), int(bt.get("won", 0))], "Sub", true, HORIZONTAL_ALIGNMENT_CENTER)
		col.add_child(note)
	# small print bottom right: what this build is, and Steam
	var info := Kit.label("Prototype · numbers are placeholders  ·  " + ("Steam: " + SteamService.get_player_name() if SteamService.is_online() else "Offline"), "Small", false, HORIZONTAL_ALIGNMENT_RIGHT)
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

func default_focus() -> Control:
	return _first

func on_back() -> bool:
	return true
