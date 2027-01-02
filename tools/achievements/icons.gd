# Turns the drawings of icons.py into pixels, four times as large as they end up: -- FOLDER with the .svg files
extends SceneTree

func _initialize() -> void:
	var dir: String = OS.get_cmdline_user_args()[0]
	for f in DirAccess.get_files_at(dir):
		if not f.ends_with(".svg"): continue
		var im := Image.new()
		if im.load_svg_from_string(FileAccess.get_file_as_string(dir.path_join(f)), 4.0) != OK: printerr("no picture: ", f)
		im.save_png(dir.path_join(f.trim_suffix(".svg") + ".png"))
	quit()
