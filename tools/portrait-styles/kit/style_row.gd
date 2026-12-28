# The sample portraits as cards of the commander screen, at the size and in the frames of the game, over its own scenery: --in DIR with order.json and <style>.png.
extends "res://godot/ui/tools/shot_tool.gd"
func take() -> void:
	const CUI := preload("res://godot/ui/core/commander_ui.gd")
	const Run := preload("res://godot/run/run.gd")
	least = 10; rest = 0.8
	await open("user://style_shots", true)
	await wait(0.4)
	main.instant = true
	main.show_screen("commander", {}, true)
	await settle()
	var s = main.screen
	var dir := opt("--in")
	var order: Array = JSON.parse_string(FileAccess.get_file_as_string(dir.path_join("order.json")))
	var magra: Dictionary = Run.COMMANDERS().filter(func(c): return c.id == "magra")[0]
	var size: Vector2 = s._cards["magra"][0].size
	var grid: Control = s._grid
	for n in s.get_children():
		if not n.is_ancestor_of(grid): n.visible = false
	for n in grid.get_parent().get_children():
		if n != grid and n.get_index() > grid.get_index(): n.visible = false
	grid.resized.disconnect(s._lay)
	for n in grid.get_children(): n.visible = false
	for i in order.size() + 1:
		if i > 0:
			var img := Image.load_from_file(dir.path_join(order[i - 1] + ".png")); img.generate_mipmaps()
			CUI._arts["magra"] = ImageTexture.create_from_image(img)
		var had := grid.get_child_count()
		s._card(magra)
		var b: Control = grid.get_child(had)
		for l in b.find_children("*", "Label", true, false):
			if l.text == "Magra": l.text = "Now" if i == 0 else str(i)
		var row := 0 if i < 6 else 1
		var col := i if i < 6 else i - 6
		var count := 6 if row == 0 else order.size() - 5
		b.size = size
		b.global_position = Vector2(960 - (count * size.x + (count - 1) * 22) / 2.0 + col * (size.x + 22), 190 + row * (size.y + 40)).round()
		for e in b.find_children("*", "NinePatchRect", true, false):
			if e.get_index() == 0 and e.get_parent() == b: e.visible = false
	await settle()
	await shot("cards")
