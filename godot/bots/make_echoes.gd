# Makes godot/data/training_echoes.json: Echoes recorded by the simple bot, for battles against an Echo before other players' are
# there. Run it again whenever the rules or the numbers change (godot/tests/echoes_test.gd fails when they no longer replay):
#   godot --headless --path . -s godot/bots/make_echoes.gd -- [runs, 150] [processes, 4]
# With 4 processes it takes about 5 minutes.
extends SceneTree

const Jobs := preload("res://godot/bots/jobs.gd")
const RunBot := preload("res://godot/bots/run_bot.gd")
const Value := preload("res://godot/bots/value_bot.gd")
const Run := preload("res://godot/run/run.gd")
const Echo := preload("res://godot/steam/echo_store.gd")
const GD := preload("res://godot/sim/game_data.gd")

const ME := "godot/bots/make_echoes.gd"
const PER_FLOOR := 10      # placeholder: Echoes kept for each floor (the mid-run boss is under a twist, so his has none)
const FIRST := 500000      # the seeds start after this one
const PIECE := 5           # runs or checks a process does before the next one starts
const NAMES := ["Ashen Pilgrim", "Bramble Knight", "Copper Warden", "Dusk Tinker", "Ember Widow", "Fallow King", "Gloam Rider", "Hollow Bard",
	"Iron Abbess", "Juniper Hex", "Kestrel Duke", "Lantern Monk", "Moss Baron", "Nettle Queen", "Oakheart", "Pale Ferryman", "Quill Marshal",
	"Rook of Embers", "Saltmarsh Witch", "Thistle Captain", "Umber Sage", "Vesper Lark", "Wicker Prince", "Yew Sentinel", "Zephyr Smith"]

var jobs: Jobs
var files := []
var checking := false
var kept := []

func _initialize() -> void:
	GD.ensure()
	var a := OS.get_cmdline_user_args()
	if a.size() == 4 and a[0] == "play": return _play(int(a[1]), int(a[2]), a[3])
	if a.size() == 4 and a[0] == "check": return _check(int(a[1]), int(a[2]), a[3])
	jobs = Jobs.new(int(a[1]) if a.size() > 1 else 4)
	var runs := int(a[0]) if a.size() else 150
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("user://echo-maker"))
	for s in range(1, runs + 1, PIECE):
		files.append("user://echo-maker/%d.json" % s)
		jobs.add(ME, ["play", str(s), str(mini(PIECE, runs + 1 - s)), files[-1]])

func _play(from: int, count: int, file: String) -> void:
	var all := []
	for s in range(from, from + count):
		RunBot.play_random(Run.newRun(FIRST + s), Value.Rand.new(FIRST + s), {"training": true, "at": 0, "name": func(_run, _n): return NAMES[s % NAMES.size()],
			"on_echo": func(rec, _run): all.append(rec)})
	_write(file, all)
	quit()

# replays some of the kept Echoes: each must end as it was recorded
func _check(from: int, count: int, file: String) -> void:
	var list: Array = _read(file)
	for i in range(from, mini(from + count, list.size())):
		var c := Echo.check(list[i])
		if not c.ok: return _stop("%s does not replay: %s" % [list[i].id, c.why])
	quit()

static func _read(file: String) -> Variant:
	return JSON.parse_string(FileAccess.get_file_as_string(file))
static func _write(file: String, what) -> void:
	FileAccess.open(file, FileAccess.WRITE).store_string(JSON.stringify(what, "", false, true) + "\n")
func _stop(why: String) -> void:
	printerr(why)
	quit(1)

func _process(_dt: float) -> bool:
	if jobs == null or not jobs.step(): return false
	if jobs.failed.size():
		_stop("failed: " + ", ".join(jobs.failed.map(func(j): return j.name)))
	elif not checking:
		checking = true
		_keep()
		_write("user://echo-maker/kept.json", kept)
		for i in range(0, kept.size(), PIECE): jobs.add(ME, ["check", str(i), str(PIECE), "user://echo-maker/kept.json"])
		return false
	else:
		# one Echo to a line, so a change shows which ones it touched
		FileAccess.open(Echo.TRAINING_PATH, FileAccess.WRITE).store_string("{\"note\": \"Made by godot/bots/make_echoes.gd. Do not edit by hand.\",\n\"echoes\": [\n"
			+ ",\n".join(kept.map(func(e): return JSON.stringify(e, "", false, true))) + "\n]}\n")
		for f in files + ["user://echo-maker/kept.json"]: DirAccess.remove_absolute(ProjectSettings.globalize_path(f))
		quit()
	jobs = null
	return false

# for each floor, Echoes spread over the strengths, so most strengths find a match
func _keep() -> void:
	var by := {}
	var n := 0
	for f in files:
		for e in _read(f):
			by.get_or_add(int(e.floor), []).append(e)
			n += 1
	var floors := by.keys()
	floors.sort()
	var counts := []
	for f in floors:
		var c: Array = by[f]
		c.sort_custom(func(x, y): return x.strength < y.strength if x.strength != y.strength else x.id < y.id)
		var take := mini(PER_FLOOR, c.size())
		for i in take: kept.append(c[roundi(i * (c.size() - 1) / maxf(1, take - 1))])
		counts.append("%d: %d" % [f + 1, take])
	print("kept %d of %d Echoes; for each floor " % [kept.size(), n] + ", ".join(counts))
