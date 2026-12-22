# Runs headless scripts of this project side by side, each in a process of its own.
#   var jobs := Jobs.new(4)
#   jobs.add("godot/bots/sims.gd", ["runs=5"])
# then call step() now and then until it says true; `failed` holds what went wrong.
extends RefCounted

var at_once: int
var todo := []       # {name, args, log, env}
var busy := {}       # process id -> its job
var done := []       # {name, code, seconds, log}
var failed := []

func _init(jobs: int) -> void:
	at_once = maxi(1, jobs)

# log: where its output goes ("" keeps none)
func add(script: String, args := [], log := "") -> void:
	var a := ["--headless", "--path", ProjectSettings.globalize_path("res://")]
	if log != "": a += ["--log-file", ProjectSettings.globalize_path(log)]
	todo.append({"name": " ".join([script] + args), "args": a + ["-s", script, "--"] + args, "log": log})

func step() -> bool:
	for id in busy.keys():
		if OS.is_process_running(id): continue
		var j: Dictionary = busy[id]
		busy.erase(id)
		done.append({"name": j.name, "code": OS.get_process_exit_code(id), "seconds": (Time.get_ticks_msec() - j.start) / 1000.0, "log": j.log})
		if done[-1].code != 0: failed.append(done[-1])
	while busy.size() < at_once and todo.size():
		var j: Dictionary = todo.pop_front()
		j.start = Time.get_ticks_msec()
		busy[OS.create_process(OS.get_executable_path(), j.args)] = j
	if busy.is_empty(): return true
	OS.delay_msec(50)
	return false
