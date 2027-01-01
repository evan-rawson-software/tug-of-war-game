# Every sound the game asks for has its files, and every unit has a sound of its own weapon.
#   godot --headless --path . -s godot/tests/sound_test.gd
extends SceneTree

const GD := preload("res://godot/sim/game_data.gd")
const Sounds := preload("res://godot/ui/core/sound_map.gd")
var bad := 0
var n := 0

func ok(is_ok: bool, what: String) -> void:
	n += 1
	if not is_ok: bad += 1; print("FAILED: ", what)

func _initialize() -> void:
	GD.ensure()
	var Audio = load("res://godot/ui/core/game_audio.gd")
	var list: Dictionary = Audio.sounds()
	ok(list.size() > 40, "bank.json lists the sounds")
	for name in list:
		var clips: Array = Audio.clips_of(list[name])
		ok(clips.reduce(func(sum, c): return sum + int(c[0]), 0) == int(list[name].takes), name + ": its clips add up to its takes")
		ok(list[name].db == clips[0][1] and clips.all(func(c): return c[1] > -30.0 and c[1] < 6.0), name + ": every clip has its loudness")
		ok(clips.size() == 1 or clips.all(func(c): return int(c[0]) > 1), name + ": clips have takes to change between")
		ok(not ResourceLoader.exists(Audio.path_of(name, int(list[name].takes))), name + ": no file is left over")
		if clips.size() > 1: _draws(Audio, name, clips.map(func(c): return int(c[0])))
		for i in int(list[name].takes):
			var x = load(Audio.path_of(name, i))
			ok(x is AudioStream and x.get_length() > 0.02 and x.get_length() < 6.0, "%s take %d loads" % [name, i])
	var asked := ["horn", "win", "loss", "fall", "tower_hit", "tower_fall"]
	asked.append_array(Sounds.UNIT.values() + Sounds.KIND.values() + Sounds.ELEMENT.values())
	for d in [Sounds.ABILITY, Sounds.EFFECT, Sounds.LANDING, Sounds.ARRIVAL]:
		for k in d:
			asked.append(d[k][0])
			if d[k].size() > 2: ok(d[k][2] > 0.0 and load(Audio.path_of(d[k][0], 0)).get_length() > d[k][2] + 0.5, k + " starts inside its clip")
	asked.append_array(Audio.CAP.keys() + Audio.GAPS.keys() + Audio.BIG)
	for name in asked: ok(list.has(name), "a file for " + name)
	# the interface: every sfx("..."), ui("...") and _audio("ui", "...") in the code
	var re := RegEx.create_from_string("(?:sfx|GameAudio\\.ui)\\(\"(\\w+)\"\\)|_audio\\(\"ui\", \"(\\w+)\"")
	for f in _scripts("res://godot"):
		for m in re.search_all(FileAccess.get_file_as_string(f)):
			var name: String = m.get_string(1) + m.get_string(2)
			ok(list.has("ui_" + name), "a file for ui_%s (%s)" % [name, f.get_file()])
	for name in ["click", "confirm", "back", "hover", "coin", "page", "place", "upgrade", "chime"]: ok(list.has("ui_" + name), "a file for ui_" + name)
	# units: every melee unit and every summon is on the list, so no new wolf clangs like a sword
	for b in GD.BUILDINGS + GD.COMMANDER_BUILDINGS + GD.UNIQUE_BUILDINGS:
		if b.get("unit") != null and b.unit.kind == "melee": ok(Sounds.UNIT.has(b.unit.name), b.unit.name + " has a sound")
	for k in GD.SUMMONS: ok(Sounds.UNIT.has(GD.SUMMONS[k].name), GD.SUMMONS[k].name + " has a sound")
	print("sound test: %d checks, %d failed" % [n, bad])
	quit(1 if bad else 0)

# Evan, 2027-01-01: "if multiple are chosen, when the sound is played the game will randomly play one of them": each clip as often as the others, no file twice running
func _draws(Audio, name: String, takes: Array) -> void:
	var rng := RandomNumberGenerator.new(); rng.seed = 7
	var heard := []; heard.resize(takes.size()); heard.fill(0)
	var files := {}; var last := []; var again := 0
	for i in 3000:
		var d: Array = Audio.draw(takes, last, rng)
		if d == last: again += 1
		heard[d[0]] += 1; files[d] = true; last = d
	ok(again == 0, name + ": no file twice running")
	ok(files.size() == takes.reduce(func(sum, t): return sum + t, 0), name + ": every file is drawn")
	for h in heard: ok(absf(h * takes.size() / 3000.0 - 1.0) < 0.12, "%s: its clips are equally likely (%s)" % [name, heard])

func _scripts(dir: String) -> Array:
	var out := []
	for f in DirAccess.get_files_at(dir):
		if f.ends_with(".gd"): out.append(dir + "/" + f)
	for d in DirAccess.get_directories_at(dir): out.append_array(_scripts(dir + "/" + d))
	return out
