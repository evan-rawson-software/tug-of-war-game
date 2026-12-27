# What the rules tests share. A test extends this file and has a run() that calls ok() for each check and ends with `return true`
# (a script error fails it too). It exits with 1 when anything failed.
# Run one: godot --headless --path . -s godot/tests/NAME_test.gd     Run them all: -s godot/tests/all.gd
extends SceneTree

const GD := preload("res://godot/sim/game_data.gd")
const Sim := preload("res://godot/sim/sim.gd")
const EnemyAi := preload("res://godot/sim/enemy_ai.gd")
const Run := preload("res://godot/run/run.gd")
const MakeMap := preload("res://godot/run/make_map.gd")
const RunSave := preload("res://godot/run/run_save.gd")

var checks := 0
var fails := 0
var args := PackedStringArray()   # what follows -- on the command line

# counts script errors: one inside a helper only stops that helper, and the test would go on as if nothing were wrong
class Errors extends Logger:
	var n := 0
	func _log_error(_f: String, _file: String, _line: int, _code: String, _why: String, _notify: bool, type: int, _bt: Array[ScriptBacktrace]) -> void:
		if type == ERROR_TYPE_SCRIPT: n += 1

func ok(cond: bool, what: String) -> void:
	checks += 1
	if cond: return
	fails += 1
	if fails <= 20: printerr("FAIL: ", what)

func near(a: float, b: float) -> bool:
	return absf(a - b) < 1e-9

func run() -> bool:
	await process_frame      # so that _initialize really waits for a run() that does
	return false

func _initialize() -> void:
	GD.ensure()
	args = OS.get_cmdline_user_args()
	var t := Time.get_ticks_msec()
	var errors := Errors.new()
	OS.add_logger(errors)
	if not await run(): ok(false, "the test stopped before its end")
	_done(t, errors)

# in a function of its own: after a test that waited for a frame, _initialize no longer finds its own variables' types right (4.7.2)
func _done(t: int, errors: Errors) -> void:
	ok(errors.n == 0, "%d script errors" % errors.n)
	print("%s: %d checks, %d failed, %.1f s" % [get_script().resource_path.get_file().trim_suffix(".gd"), checks, fails, (Time.get_ticks_msec() - t) / 1000.0])
	quit(1 if fails else 0)

# waits this many seconds of the clock on the wall. all.gd runs most tests with --fixed-fps: there create_timer() counts frames, which
# come as fast as the computer makes them, but what the game times by Time.get_ticks_msec() (a second press, a silent player) doesn't
static func by_the_clock(sec: float) -> void:
	var end := Time.get_ticks_msec() + int(sec * 1000)
	while Time.get_ticks_msec() < end: await Engine.get_main_loop().process_frame

# the first place a building fits, as [x, y, turn], or null
static func spot(side: Sim.SideState, def: Dictionary) -> Variant:
	for t in Sim.turns(def):
		for y in int(GD.CFG.gridH):
			for x in int(GD.CFG.gridW):
				if Sim.canPlace(side, def, x, y, t): return [x, y, t]
	return null

# opens the whole base
static func open_all(side: Sim.SideState) -> void:
	for y in int(GD.CFG.gridH):
		for x in int(GD.CFG.gridW): side.unlocked[Vector2i(x, y)] = true

# a run as it comes back from a save: the way main.gd saves and loads it
static func saved(run: Dictionary) -> Dictionary:
	return RunSave.fromSave(JSON.parse_string(JSON.stringify(run)))
