# Magra's sample portraits on the real commander screen: every png of --in DIR in her card, one picture each; --row puts eight of them on the eight cards.
extends "res://godot/ui/tools/shot_tool.gd"
func take() -> void:
	const CUI := preload("res://godot/ui/core/commander_ui.gd")
	least = 10; rest = 0.6
	await open("user://style_shots", true)
	await wait(0.5)
	main.instant = true
	var dir := opt("--in")
	var names := [""] + Array(DirAccess.get_files_at(dir)).filter(func(f): return f.ends_with(".png"))
	for f in names:
		if f != "":
			var img := Image.load_from_file(dir.path_join(f)); img.generate_mipmaps()
			CUI._arts["magra"] = ImageTexture.create_from_image(img)
		main.show_screen("commander", {}, true)
		await settle()
		await shot("current" if f == "" else f.get_basename())
