# Runs headless scripts of this project side by side, each in a process of its own.
#   var jobs := Jobs.new(4)
#   jobs.add("godot/bots/sims.gd", ["runs=5"])
# then call step() now and then until it says true; `failed` holds the ones that ended badly.
extends RefCounted

const LIMIT := 1200            # seconds a job may take before it is stopped

var at_once: int
var own_folders := false       # each job gets an empty user:// folder of its own, and its output is kept
var todo := []                 # {name, args, places}
var busy := {}                 # process id -> its job
var done := []                 # {name, code, seconds, said}
var failed := []

func _init(jobs: int) -> void:
	at_once = maxi(1, jobs)

# places: how many of the places at once it takes, for one that starts processes of its own. engine: what Godot itself is told
func add(script: String, args := [], places := 1, engine := []) -> void:
	todo.append({"name": " ".join([script] + args), "args": engine + ["-s", script, "--"] + args, "places": mini(places, at_once)})

func step() -> bool:
	for id in busy.keys():
		var j: Dictionary = busy[id]
		var seconds: float = (Time.get_ticks_msec() - j.start) / 1000.0
		if OS.is_process_running(id):
			if seconds < LIMIT: continue
			OS.kill(id)
		busy.erase(id)
		var d := {"name": j.name, "code": OS.get_process_exit_code(id) if seconds < LIMIT else -1, "seconds": seconds, "said": ""}
		if j.has("dir"):
			d.said = FileAccess.get_file_as_string(j.dir + "/said.txt")
			if ("SCRIPT ERROR" in d.said or "Resource file not found" in d.said) and d.code == 0: d.code = 1
			_wipe(j.dir)
		done.append(d)
		if d.code != 0: failed.append(d)
	var free: int = at_once - busy.values().reduce(func(a, j): return a + j.places, 0)
	while true:   # the first that fits: a big one waits while small ones go by
		var i := todo.find_custom(func(j): return j.places <= free)
		if i < 0: break
		free -= todo[i].places
		_start(todo.pop_at(i))
	if busy.is_empty(): return true
	OS.delay_msec(50)
	return false

func _start(j: Dictionary) -> void:
	j.start = Time.get_ticks_msec()
	var a := ["--headless", "--path", ProjectSettings.globalize_path("res://")]
	var was := {}
	if own_folders:
		j.dir = OS.get_temp_dir().path_join("tow-job-%d-%d" % [OS.get_process_id(), done.size() + busy.size()])
		DirAccess.make_dir_recursive_absolute(j.dir)
		a += ["--log-file", j.dir + "/said.txt"]
		for k in ["XDG_DATA_HOME", "XDG_CONFIG_HOME", "APPDATA"]:   # where user:// is, on Linux and Windows
			was[k] = OS.get_environment(k)
			OS.set_environment(k, j.dir)
	busy[OS.create_process(OS.get_executable_path(), a + j.args)] = j
	for k in was:
		if was[k] == "": OS.unset_environment(k)
		else: OS.set_environment(k, was[k])

static func _wipe(dir: String) -> void:
	for d in DirAccess.get_directories_at(dir): _wipe(dir.path_join(d))
	for f in DirAccess.get_files_at(dir): DirAccess.remove_absolute(dir.path_join(f))
	DirAccess.remove_absolute(dir)
