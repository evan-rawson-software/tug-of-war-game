# Runs every test that needs no screen, side by side, and says which failed. It exits with 1 when any did.
#   godot --headless --path . -s godot/tests/all.gd [-- processes (4), or words: only the tests with one of them in their name]
# Each test writes to a folder of its own, so they don't meet each other's saves.
extends SceneTree

const Jobs := preload("res://godot/bots/jobs.gd")
const DIRS := ["godot/ui/tests", "godot/tests", "godot/battle_ui/tests"]   # the longest first
# tests that go faster in parts, or need words of their own: file name -> the arguments of each part
const PARTS := {
	"aether_ui_test": [["--instant"]],
	"coop_net_test": [["--only", "instant b"], ["--only", "instant,"], ["--only", "lockstep"], ["--only", "clock"]],
	"small_screen_test": [["--instant"]],
	"relic_cards_test": [["--instant"]],
	"endless_run_ui_test": [["--instant"]],
	"team_counts_test": [["--instant"]],
	"coop_test": [["runs"], ["votes"]],
	"coop_resume_test": [["teams"], ["cases"]],
	"coop_missing_test": [["stops"], ["battles", "2"], ["battles", "3"], ["battles", "4"], ["rest"]],
	"endless_start_ui_test": [["--instant"]],
	"echo_report_test": [["--instant"]],
	"echo_player_test": [["--instant"]],
	"echo_proof_test": [["honest", "0", "4"], ["honest", "1", "4"], ["honest", "2", "4"], ["honest", "3", "4"], ["hacks"], ["junk"], ["steam"]],
	"echoes_test": [[], ["replay", "0", "4"], ["replay", "1", "4"], ["replay", "2", "4"], ["replay", "3", "4"]],
	"ui_run_test": [["--instant"], ["--instant", "--real", "--runs", "1"], ["--instant", "--real", "--runs", "1", "--commander", "ilvane"], ["--instant", "--real", "--runs", "1", "--tier", "5", "--commander", "odrane"], ["--instant", "--runs", "1", "--echoes"], ["--instant", "--real", "--runs", "1", "--echoes"]],
}

var jobs: Jobs
var said := 0
var from := 0

func _initialize() -> void:
	var names := []
	var n := 4
	for a in OS.get_cmdline_user_args():
		if a.is_valid_int(): n = int(a)
		else: names.append(a.get_file().trim_suffix(".gd"))
	jobs = Jobs.new(n)
	jobs.own_folders = true
	from = Time.get_ticks_msec()
	for dir in DIRS:
		for f in DirAccess.get_files_at("res://" + dir):
			if not f.ends_with("_test.gd") or names.size() and not names.any(func(w): return w in f): continue
			for part in PARTS.get(f.trim_suffix(".gd"), [[]]): jobs.add(dir + "/" + f, part)

func _process(_dt: float) -> bool:
	if jobs == null: return false
	var end := jobs.step()
	while said < jobs.done.size():
		var j: Dictionary = jobs.done[said]
		said += 1
		print("%s %5.0f s  %s" % ["ok    " if j.code == 0 else "FAILED", j.seconds, j.name])
		if j.code != 0: print(j.said.indent("    "))
	if not end: return false
	print("%d of %d passed, %.0f s" % [said - jobs.failed.size(), said, (Time.get_ticks_msec() - from) / 1000.0])
	quit(1 if jobs.failed.size() or said == 0 else 0)
	jobs = null
	return false
