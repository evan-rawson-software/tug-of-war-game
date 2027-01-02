# Checks the game's name, Not Another Step, and that the saves of players who had it as Tug Of War are still found: Godot names
# the folder of user:// after the game unless project.godot says otherwise (custom_user_dir_name).
extends "res://godot/tests/test.gd"

const NAME := "Not Another Step"
const OLD := "Tug Of War"

func run() -> bool:
	ok(ProjectSettings.get_setting("application/config/name") == NAME, "the window is called " + str(ProjectSettings.get_setting("application/config/name")))
	# where the game kept its files under its old name. Windows writes Godot with a capital, and doesn't tell the two apart
	var home := OS.get_data_dir().path_join("Godot" if OS.get_name() in ["Windows", "macOS"] else "godot").path_join("app_userdata").path_join(OLD)
	ok(OS.get_user_data_dir().to_lower() == home.to_lower(), "saves are looked for in %s, not in %s" % [OS.get_user_data_dir(), home])
	# a file an older version left there is the one the game reads
	var file := "title_test_%d.json" % OS.get_process_id()
	DirAccess.make_dir_recursive_absolute(home.path_join("save"))
	var f := FileAccess.open(home.path_join("save").path_join(file), FileAccess.WRITE)
	ok(f != null, "can't write in " + home)
	if f:
		f.store_string("kept"); f.close()
		ok(FileAccess.get_file_as_string("user://save/" + file) == "kept", "a save from before the new name isn't found")
		DirAccess.remove_absolute(home.path_join("save").path_join(file))
	# what players read
	ok(NAME in str(load("res://godot/ui/core/guide_steps.gd").CHAPTERS[0].steps[0].title), "the Guide doesn't greet with the new name")
	var old := RegEx.create_from_string("\"[^\"]*Tug [Oo]f War[^\"]*\"")
	var files := scripts("res://godot")
	ok(files.size() > 100, "only %d scripts read" % files.size())
	for p in files:
		var m := old.search(FileAccess.get_file_as_string(p))
		ok(m == null, "%s still says %s" % [p, m.get_string() if m else ""])
	# the builds: the files' names (no spaces: safe for Windows, Linux and Steam), and what Windows shows about the exe, which
	# Godot fills in only with modify_resources on (off, Task Manager says Godot Engine, with Godot's icon)
	var presets := ConfigFile.new()
	ok(presets.load("res://export_presets.cfg") == OK, "can't read export_presets.cfg")
	var paths := {"Linux": "build/linux/NotAnotherStep.x86_64", "Windows": "build/windows/NotAnotherStep.exe"}
	for i in 2:
		var p := "preset.%d" % i
		var kind := str(presets.get_value(p, "name"))
		ok(presets.get_value(p, "export_path") == paths.get(kind), "the %s build is called %s" % [kind, presets.get_value(p, "export_path")])
		if kind == "Windows":
			for key in ["product_name", "file_description"]:
				ok(presets.get_value(p + ".options", "application/" + key) == NAME, "the exe's %s isn't the game's name" % key)
			ok(presets.get_value(p + ".options", "application/modify_resources") == true, "the exe isn't given the game's name and icon")
	var all := FileAccess.get_file_as_string("res://export_presets.cfg").to_lower().replace(" ", "").replace("_", "").replace("-", "")
	ok(not "tugofwar" in all, "the builds still carry the old name")
	return true

# every script and scene of the game, without its tests
func scripts(dir: String) -> Array:
	var out := []
	for f in DirAccess.get_files_at(dir):
		if f.get_extension() in ["gd", "tscn"]: out.append(dir.path_join(f))
	for d in DirAccess.get_directories_at(dir):
		if d != "tests": out += scripts(dir.path_join(d))
	return out
