# Runs the tests that need no screen, side by side, and says which failed. It exits with 1 when any did.
#   godot --headless --path . -s godot/tests/all.gd                 before a change goes in: every test, without the rare parts of what you didn't touch (RARE)
#   godot --headless --path . -s godot/tests/all.gd -- quick        while you work: the tests of the folders you changed (AREAS), and a few that always run
#   godot --headless --path . -s godot/tests/all.gd -- build        before a build: everything
#   godot --headless --path . -s godot/tests/all.gd -- cards run    the ones with these words in their names
# A number among the words is how many run at once (4). docs/tests.md says which to run when, and what was cut down and why.
# Each test writes to a folder of its own, so they don't meet each other's saves.
extends SceneTree

const Jobs := preload("res://godot/bots/jobs.gd")
const DIRS := ["godot/ui/tests", "godot/tests", "godot/battle_ui/tests"]
# tests that go faster in parts, or need words of their own: file name -> the arguments of each part
const PARTS := {
	"aether_ui_test": [["--instant"]],
	"coop_net_test": [["--only", "4 players, lockstep battles, one leaves"], ["--only", "3 players, lockstep"], ["--only", "2 players, lockstep"], ["--only", "instant"]],
	"coop_ui_test": [["--only", "real"], ["--only", "fades"]],
	"small_screen_test": [["--instant"]],
	"event_text_test": [["--instant"]],
	"commander_pick_test": [["--instant"]],
	"relic_cards_test": [["--instant"]],
	"bonus_window_test": [["--instant"]],
	"lead_tip_test": [["--instant"]],
	"endless_run_ui_test": [["--instant"]],
	"team_counts_test": [["--instant"]],
	"team_deck_test": [["--instant"]],
	"coop_test": [["runs"], ["votes"]],
	"coop_resume_test": [["teams"], ["cases"]],
	"coop_missing_test": [["stops"], ["battles", "2"], ["rest"]],
	"endless_start_ui_test": [["--instant"]],
	"echo_report_test": [["--instant"]],
	"echo_player_test": [["--instant"]],
	"echo_proof_test": [["honest", "0", "4"], ["hacks"], ["aims"], ["junk"]],
	"echoes_test": [[], ["replay", "0", "4"]],
	"ui_run_test": [["--instant"], ["--instant", "--real", "--runs", "1"], ["--instant", "--runs", "1", "--echoes"]],
}
# more of the same, slow and seldom the one that finds something: only before a build, or when the area they belong to changed
const RARE := {
	"coop_net_test": [["--only", "two drop out"], ["--only", "clock"]],
	"coop_ui_test": [["--only", "standin"]],
	"coop_missing_test": [["battles", "3"]],
	"echo_proof_test": [["honest", "1", "4"], ["honest", "2", "4"], ["honest", "3", "4"], ["steam"]],
	"echoes_test": [["replay", "1", "4"], ["replay", "2", "4"], ["replay", "3", "4"]],
	"ui_run_test": [["--instant", "--real", "--runs", "1", "--commander", "ilvane"], ["--instant", "--real", "--runs", "1", "--tier", "5", "--commander", "odrane"], ["--instant", "--real", "--runs", "1", "--echoes"]],
	"building_models_test": [[]],
	"unit_models_test": [[]],
}
# tests that start several copies of the game, which meet by the clock on the wall: they take that many places. All others run with
# --fixed-fps, so that their frames come as fast as the computer makes them (without a screen Godot waits for 145 a second)
const COPIES := {"4 players, lockstep battles, one leaves": 4, "two drop out": 4, "3 players, lockstep": 3, "2 players, lockstep": 2, "clock": 3, "instant": 2, "real": 2, "standin": 2, "fades": 1}
# started first: the ones that take longest
const LONG := ["coop_net_test", "coop_ui_test", "ui_run_test", "echoes_test", "coop_test", "coop_missing_test", "echo_proof_test"]

# the tests of each area. `quick` runs those of every area with a change in it, and ALWAYS
const ALWAYS := ["cards_test", "controller_test", "first_frame_test", "coop_save_test"]
const AREAS := {
	"godot/sim/": ["mine_test", "heroes_test", "says_test", "roles_test", "battles_test", "factions_test", "dragon_tide_test", "elements_test", "relics_test", "traits_test", "twists_test", "elite_fights_test", "outpost_test", "cart_test", "giant_test", "blade_test", "targets_test", "holds_test", "counts_test", "empty_lane_test", "tower_aim_test", "pick_up_test", "land_test", "echoes_test"],
	"godot/data/": ["mine_test", "achievements_test", "heroes_test", "roles_test", "battles_test", "factions_test", "run_test", "events_test", "commanders_test", "copies_test", "tiers_test", "echoes_test", "stage_test"],
	"godot/run/": ["heroes_test", "run_test", "land_test", "events_test", "deck_test", "tiers_test", "elite_fights_test", "copies_test", "uniques_test", "endless_test", "go_on_test", "commanders_test", "coop_test"],
	"godot/net/": ["coop_net_test", "commander_pick_test", "coop_resume_test", "coop_missing_test", "tower_aim_net_test", "tower_picks_net_test", "tame_net_test", "speed_vote_test", "steam_invite_test", "go_on_ui_test"],
	"godot/steam/": ["steam_offline_test", "achievements_test", "echo_proof_test", "echoes_test", "steam_invite_test"],
	"godot/bots/": ["battles_test", "run_test"],
	"godot/ui/": ["team_deck_test", "achievements_test", "achievements_ui_test", "ui_run_test", "commander_pick_test", "ask_test", "go_on_ui_test", "map_test", "small_screen_test", "event_text_test", "relic_cards_test", "bonus_card_test", "bonus_window_test", "lead_tip_test", "uniques_ui_test", "hero_card_test", "card_paint_test"],
	"godot/battle_ui/": ["says_test", "player_colors_test", "bonus_signs_test", "hud_test", "screen_test", "cart_view_test", "blade_ui_test", "giant_ui_test", "controls_test", "build_box_test", "damage_list_test", "picking_test", "read_units_test", "report_test", "partners_test", "foe_gold_test"],
	"godot/battle/": ["places_test", "hero_fx_test", "dragon_tide_fx_test", "entrances_test", "element_fx_test", "skeletons_test", "screen_test", "player_colors_test", "shots_test", "unit_motion_test", "tower_looks_test", "lands_test", "scars_test", "warlord_test", "lane_looks_test"],
	"godot/ink/": ["ink_pack_test", "places_test", "lands_test", "player_colors_test", "lane_looks_test", "tower_looks_test", "unit_models_test", "building_models_test"],
	"project.godot": ["title_test"],
	"assets/": ["ink_pack_test", "unit_models_test", "building_models_test", "tower_looks_test", "sound_test", "relic_icons_test"],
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
	var quick := words == ["quick"]
	var rare := func(f): return words.size() > 0 and not quick   # which tests play their rare parts too: all of them before a build or by name
	if quick or words.is_empty():
		var touched := _touched()
		if quick: files = files.filter(func(f): return _name(f) in touched + ALWAYS)
		else: rare = func(f): return _name(f) in touched
		print("%d tests; the areas you changed have %d" % [files.size(), touched.size()])
	elif words != ["build"]: files = files.filter(func(f): return words.any(func(w): return w in f.get_file()))
	var rank := func(f): return LONG.find(_name(f)) if _name(f) in LONG else LONG.size()
	var order := range(files.size())
	order.sort_custom(func(a, b): return [rank.call(files[a]), a] < [rank.call(files[b]), b])
	for i in order:
		var t := _name(files[i])
		var parts: Array = PARTS.get(t, [] if RARE.has(t) else [[]])
		if rare.call(files[i]) or quick and not PARTS.has(t): parts = parts + RARE.get(t, [])
		for part in parts:
			var copies: int = COPIES.get(part[-1], 1) if t in ["coop_net_test", "coop_ui_test"] else 0
			jobs.add(files[i], part, maxi(1, copies), [] if copies else ["--fixed-fps", "60"])

static func _name(file: String) -> String: return file.get_file().trim_suffix(".gd")

# the tests of what differs from the game's main branch, committed or not
func _touched() -> Array:
	var main := _git(["merge-base", "origin/main", "HEAD"])
	var out := []
	for f in _git(["diff", "--name-only", main[0] if main.size() else "HEAD"]) + _git(["ls-files", "--others", "--exclude-standard"]):
		var name := _name(f)
		if f.ends_with("_test.gd"):
			if not name in out: out.append(name)
		elif not "/tests/" in f:
			for dir in AREAS: if f.begins_with(dir): out.append_array(AREAS[dir].filter(func(t): return not t in out))
	return out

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
		if j.code != 0: print("\n".join(j.said.split("\n").slice(0, 200)).indent("    "))
	if not end: return false
	print("%d of %d passed, %.0f s" % [said - jobs.failed.size(), said, (Time.get_ticks_msec() - from) / 1000.0])
	quit(1 if jobs.failed.size() or said == 0 else 0)
	jobs = null
	return false
