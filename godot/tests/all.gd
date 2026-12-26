# Runs the tests that need no screen, side by side, and says which failed. It exits with 1 when any did.
#   godot --headless --path . -s godot/tests/all.gd                 every test: before a change to rules, numbers, saves or co-op goes in, and before a build
#   godot --headless --path . -s godot/tests/all.gd -- quick        the ones for the folders you changed (QUICK), for everything else
#   godot --headless --path . -s godot/tests/all.gd -- cards run    the ones with these words in their names
# A number among the words is how many run at once (4). docs/tests.md says what each test is for and which ones were dropped.
# Each test writes to a folder of its own, so they don't meet each other's saves.
extends SceneTree

const Jobs := preload("res://godot/bots/jobs.gd")
const DIRS := ["godot/ui/tests", "godot/tests", "godot/battle_ui/tests"]
# tests that go faster in parts, or need words of their own: file name -> the arguments of each part
const PARTS := {
	"aether_ui_test": [["--instant"]],
	"coop_net_test": [["--only", "4 players, lockstep"], ["--only", "3 players, lockstep"], ["--only", "2 players, lockstep"], ["--only", "clock"], ["--only", "instant"]],
	"coop_ui_test": [["--only", "real"], ["--only", "standin"], ["--only", "fades"]],
	"small_screen_test": [["--instant"]],
	"relic_cards_test": [["--instant"]],
	"endless_run_ui_test": [["--instant"]],
	"team_counts_test": [["--instant"]],
	"coop_test": [["runs"], ["votes"]],
	"coop_resume_test": [["teams"], ["cases"]],
	"coop_missing_test": [["stops"], ["battles", "2"], ["battles", "3"], ["rest"]],
	"endless_start_ui_test": [["--instant"]],
	"echo_report_test": [["--instant"]],
	"echo_player_test": [["--instant"]],
	"echo_proof_test": [["honest", "0", "4"], ["honest", "1", "4"], ["honest", "2", "4"], ["honest", "3", "4"], ["hacks"], ["junk"], ["steam"]],
	"echoes_test": [[], ["replay", "0", "4"], ["replay", "1", "4"], ["replay", "2", "4"], ["replay", "3", "4"]],
	"ui_run_test": [["--instant"], ["--instant", "--real", "--runs", "1"], ["--instant", "--real", "--runs", "1", "--commander", "ilvane"], ["--instant", "--real", "--runs", "1", "--tier", "5", "--commander", "odrane"], ["--instant", "--runs", "1", "--echoes"], ["--instant", "--real", "--runs", "1", "--echoes"]],
}
# tests that start several copies of the game, which meet by the clock on the wall: they take that many places. All others run with
# --fixed-fps, so that their frames come as fast as the computer makes them (without a screen Godot waits for 145 a second)
const COPIES := {"4 players, lockstep": 4, "3 players, lockstep": 3, "2 players, lockstep": 2, "clock": 3, "instant": 2, "real": 2, "standin": 2, "fades": 1}
# started first: the ones that take longest
const LONG := ["coop_net_test", "coop_ui_test", "ui_run_test", "coop_test", "coop_missing_test", "echoes_test", "coop_missing_ui_test"]

# what `quick` runs: these always, and those of every folder with a change in it
const ALWAYS := ["cards_test", "controller_test", "first_frame_test", "coop_save_test"]
const QUICK := {
	"godot/sim/": ["battles_test", "factions_test", "elements_test", "relics_test", "traits_test", "twists_test", "targets_test", "counts_test", "empty_lane_test", "tower_aim_test", "pick_up_test", "echoes_test"],
	"godot/data/": ["battles_test", "factions_test", "run_test", "events_test", "commanders_test", "copies_test", "tiers_test", "echoes_test", "stage_test"],
	"godot/run/": ["run_test", "events_test", "deck_test", "tiers_test", "copies_test", "uniques_test", "endless_test", "commanders_test", "coop_test"],
	"godot/net/": ["coop_net_test", "coop_resume_test", "coop_missing_test", "tower_aim_net_test", "speed_vote_test", "steam_invite_test"],
	"godot/steam/": ["steam_offline_test", "echo_proof_test", "echoes_test", "steam_invite_test"],
	"godot/bots/": ["battles_test", "run_test"],
	"godot/ui/": ["ui_run_test", "map_test", "small_screen_test", "relic_cards_test", "bonus_card_test", "uniques_ui_test"],
	"godot/battle_ui/": ["hud_test", "screen_test", "controls_test", "build_box_test", "damage_list_test", "picking_test", "read_units_test", "report_test"],
	"godot/battle/": ["screen_test", "shots_test", "unit_motion_test", "tower_looks_test", "lands_test", "scars_test", "warlord_test"],
	"godot/ink/": ["lands_test", "tower_looks_test"],
	"assets/": ["unit_models_test", "building_models_test", "tower_looks_test", "sound_test", "relic_icons_test"],
}

var jobs: Jobs
var said := 0
var from := 0

func _initialize() -> void:
	var words := []
	var n := 4
	for a in OS.get_cmdline_user_args():
		if a.is_valid_int(): n = int(a)
		else: words.append(a.get_file().trim_suffix(".gd"))
	jobs = Jobs.new(n)
	jobs.own_folders = true
	from = Time.get_ticks_msec()
	var files := []
	for dir in DIRS:
		for f in DirAccess.get_files_at("res://" + dir):
			if f.ends_with("_test.gd"): files.append(dir + "/" + f)
	if "quick" in words: files = _quick(files)
	elif words.size(): files = files.filter(func(f): return words.any(func(w): return w in f.get_file()))
	var rank := func(f): return LONG.find(_name(f)) if _name(f) in LONG else LONG.size()
	var order := range(files.size())
	order.sort_custom(func(a, b): return [rank.call(files[a]), a] < [rank.call(files[b]), b])
	for i in order:
		for part in PARTS.get(_name(files[i]), [[]]):
			var copies: int = COPIES.get(part[-1], 1) if _name(files[i]) in ["coop_net_test", "coop_ui_test"] else 0
			jobs.add(files[i], part, maxi(1, copies), [] if copies else ["--fixed-fps", "60"])

static func _name(file: String) -> String: return file.get_file().trim_suffix(".gd")

# the tests for what differs from the game's main branch, committed or not
func _quick(files: Array) -> Array:
	var changed := []
	var main := _git(["merge-base", "origin/main", "HEAD"])
	for l in [_git(["diff", "--name-only", main[0] if main.size() else "HEAD"]), _git(["ls-files", "--others", "--exclude-standard"])]: changed += l
	var want := ALWAYS.duplicate()
	for f in changed:
		if f.ends_with("_test.gd"): want.append(_name(f))
		elif not "/tests/" in f:
			for dir in QUICK: if f.begins_with(dir): want += QUICK[dir]
	files = files.filter(func(f): return _name(f) in want)
	print("quick: %d files changed, %d tests" % [changed.size(), files.size()])
	return files

static func _git(args: Array) -> Array:
	var out := []
	OS.execute("git", ["-C", ProjectSettings.globalize_path("res://")] + args, out)
	return Array("".join(out).split("\n", false))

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
