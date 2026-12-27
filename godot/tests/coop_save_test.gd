# Saved co-op runs (godot/net/coop_saves.gd): whole runs for two, three and four players, each played twice with the same choices, once in
# one go and once closed and opened again from its file at every place it is saved: both must be the same at every stop, with the same
# rewards, markets, events, rolls and battles. Then the files themselves (damaged, from another version, another account's) and who gets which seat.
#   godot --headless --path . -s godot/tests/coop_save_test.gd [-- first seed, runs for each team size]
extends "res://godot/tests/coop_test.gd"

const Saves := preload("res://godot/net/coop_saves.gd")
const RT := preload("res://godot/tests/scripted.gd")

const DIR := "user://coop_save_test"
var saves := Saves.new(DIR)
var fights := {}        # the same for the start of a fight; and how many had a dare on them
var seen := {}          # [players, kind of stop] -> how often the run was saved there and opened again

static func _put(path: String, text: String) -> void:
	var f := FileAccess.open(path, FileAccess.WRITE)
	f.store_string(text); f.close()

func run() -> bool:
	_clear()
	var first := int(args[0]) if args.size() else 4   # seeds that meet every kind of stop and dare below
	for n in [2, 3, 4]:
		for s in int(args[1]) if args.size() > 1 else 5: _twice(n, first + s)
		for kind in ["battle", "elite", "midboss", "boss"]:
			ok(fights.get([n, kind], 0) > 0, "%d players: never saved as a fight begins: %s" % [n, kind])
		for kind in ["start", "battle", "elite", "midboss", "shop", "upgrade", "event", "camp"]:
			ok(seen.get([n, kind], 0) > 0, "%d players: never saved after a %s" % [n, kind])
	print("saved and opened: ", seen, ", as a fight begins: ", fights)
	ok(fights.get("dare", 0) > 0 and fights.get("team dare", 0) > 0, "never into a fight with a Challenge or a team's dare on it")
	_files()
	_other_versions()
	_seats()
	_clear()
	await process_frame
	return true

func _clear() -> void:
	DirAccess.make_dir_recursive_absolute(DIR)
	for f in DirAccess.get_files_at(DIR): DirAccess.remove_absolute(DIR.path_join(f))

func _people(n: int) -> Array:
	return range(n).map(func(i): return {"name": ["Evan", "Sam", "Ana", "Lee"][i], "steam": 76561198000000001 + i, "key": "key%d" % i})

func _write(id: String, coop: Dictionary) -> bool: return saves.write(id, coop, _people(coop.n), "steam", false, "5.1.test")

func _twice(n: int, s: int) -> void:
	var a := _trace(n, s, false)
	var b := _trace(n, s, true)
	ok(a.size() > 12 and a.size() == b.size(), "%d players, run %d: %d saves and battles, %d when it is opened again each time" % [n, s, a.size(), b.size()])
	for i in mini(a.size(), b.size()):
		if a[i] != b[i]:
			var k := 0
			while a[i][1][k] == b[i][1][k]: k += 1
			ok(false, "%d players, run %d: another run from %s on: %s / %s" % [n, s, a[i][0], a[i][1].substr(maxi(0, k - 80), 160), b[i][1].substr(maxi(0, k - 80), 160)])
			return

# everything a run saved and the battles it set up, in order. again: at every save the run is thrown away and read back from the file
func _trace(n: int, s: int, again: bool) -> Array:
	var id := "run"
	var out := []
	var leads := range(n).map(func(p): return Run.COMMANDERS()[(s + p) % 4].id if s % 3 else null)
	var state := [Coop.newCoop(s * 1000 + n, ["Evan", "Sam", "Ana", "Lee"].slice(0, n), leads)]
	var fresh := [true]
	var dice := []
	var into_fight := [-1]
	var save := func():
		var c: Dictionary = state[0]
		out.append([_where(c), RT.canon(Coop.toSave(c))])
		fresh[0] = true
		if again: ok(_write(id, c), "written")
	stop_done = save
	var guard := 0
	while state[0].phase != "over":
		guard += 1
		if guard > 3000: ok(false, "stuck"); break
		if fresh[0]:   # the choices after a save hang on how far the run is, not on what came before it
			fresh[0] = false
			if again and saves.has(id):
				var r := saves.open(id)
				ok(r.why == Saves.OK, "opened: %s" % r.why)
				if r.why != Saves.OK: break
				state[0] = r.coop
				ok(r.coop.runs.all(func(x): return is_same(x.map, r.coop.map) and is_same(x.tower, r.coop.tower)), "one map and one tower for all")
				var at := _where(state[0]).get_slice(" ", 0)
				var into: bool = state[0].phase == "loadout"
				var tally := fights if into else seen
				tally[[n, at]] = tally.get([n, at], 0) + 1
				if into:
					var dares: Array = state[0].runs.map(func(x): return Run.dareAt(x, Run.node(x, x.at))).filter(func(x): return x != null)
					if dares.size(): fights.dare = fights.get("dare", 0) + 1
					if dares.any(func(x): return Run.EVENT(x.id) != null and Run.EVENT(x.id).get("team", false)): fights["team dare"] = fights.get("team dare", 0) + 1
			dice = range(n).map(func(p): return Value.Rand.new(hash([s, out.size(), p]) & 0xFFFFFF))
		var c: Dictionary = state[0]
		if c.phase == "battle":
			var b = Coop.battleSetup(c)
			out.append(["a battle", RT.canon(b)])
			var won: bool = hash([s, c.visited.size()]) % 100 < 88
			Coop.finishBattle(c, won)
			if c.phase != "over": save.call()
			continue
		var moved := false
		for p in n:
			var r: Dictionary = c.runs[p]
			if c.phase in ["prep", "vote"] and r.phase == "map":
				if c.votes[p] != null: continue
				var to := Coop.reachable(c)
				moved = Coop.act(c, p, "vote", [to[hash([s, c.visited.size(), p]) % to.size()]], save)
			else: moved = _step(c, p, dice[p])
			if moved: break
		if moved and c.phase == "loadout" and c.visited.size() != into_fight[0]: into_fight[0] = c.visited.size(); save.call()   # as coop_session.gd does
		if not moved: ok(false, "nobody can move in %s" % _where(c)); break
	stop_done = Callable()
	out.append(["the end", RT.canon(state[0].runs[0].battles) + str(state[0].result)])
	saves.remove(id)
	return out

func _where(c: Dictionary) -> String:
	return "%s at %d, %s" % ["start" if c.at == null else Run.node(c.runs[0], c.at).type, c.visited.size(), c.phase]

# ---- the files ----
func _files() -> void:
	_clear()
	var c := _at_vote(3, 3)
	ok(saves.list().is_empty() and saves.open("none").why == Saves.DAMAGED, "nothing saved yet")
	ok(_write("a", c) and saves.has("a"), "one run saved")
	var h: Dictionary = saves.list()[0].head
	ok(h.players.map(func(x): return x.name) == ["Evan", "Sam", "Ana"] and h.players[2].steam == 76561198000000003 and h.floor == 0 and h.floors == c.map.floors.size() and h.lives == 3 and h.kind == "steam" and not h.public, "the list says who and how far: %s" % [h])
	Coop.setAway(c, 2, true)
	_write("b", c)
	ok(saves.list().size() == 2, "a second run with the same friends is a second save")
	ok(saves.open("b").coop.away == [false, false, false], "someone who had left is awaited again")
	for p in 2: Coop.act(c, p, "vote", [Coop.reachable(c)[0]])
	ok(saves.open("b").coop.visited.is_empty() and Coop.toSave(_at_vote(3, 3)).votes == [null, null, null], "a save stays as it was written")
	ok(saves.list(76561198000000001).size() == 2 and saves.list(76561198000000009).is_empty(), "another Steam account on this computer sees none of them")
	# broken in every way: said so, never opened, and it can be removed; the others stay
	var good := FileAccess.get_file_as_string(DIR + "/a.json")
	var bad := {"empty": "", "cut": good.substr(0, good.length() / 2), "words": "hello", "list": "[1, 2]", "other": "{\"format\": 1}",
		"lives": good.replace("\"lives\":3", "\"lives\":9"), "state": good.replace(good.substr(good.find("\"state\"") + 60, 12), "AAAAAAAAAAAA"), "no state": "{\"format\":1,\"head\":{},\"sum\":\"\"}"}
	for k in bad:
		ok(bad[k] != good, "%s: a change was made" % k)
		_put(DIR + "/x.json", bad[k])
		var l := saves.list().filter(func(x): return x.id == "x")
		ok(l.size() == 1 and l[0].why == Saves.DAMAGED and l[0].when > 0 and saves.open("x").why == Saves.DAMAGED and not saves.open("x").has("coop"), "a damaged file (%s): %s" % [k, l])
	_put(DIR + "/x.json", good.replace("\"format\":1", "\"format\":4"))
	ok(saves.open("x").why == Saves.NEWER, "a later version's file")
	_put(DIR + "/x.json", good.replace("\"format\":1", "\"format\":0"))
	ok(saves.open("x").why == Saves.OLDER, "an older one's")
	ok(good.contains("\"format\":1") and not saves.list().filter(func(x): return x.id == "a")[0].head.fight, "on the map it is written so older versions can read it")
	var f := _at_vote(3, 3)
	for p in 3: Coop.act(f, p, "vote", [Coop.reachable(f)[0]])
	_write("f", f)
	ok(f.phase == "loadout" and FileAccess.get_file_as_string(DIR + "/f.json").contains("\"format\":2") and saves.open("f").head.fight and saves.open("f").coop.phase == "loadout", "at the start of a fight not, and it says so")
	saves.remove("f")
	ok(not saves.open("a").head.endless, "none of these is an Endless run")
	var e := Coop.newCoop(3, ["Evan", "Sam"], ["magra", "odrane"], true)
	e.phase = "vote"
	Coop.nextLoop(e)
	_write("e", e)
	var back: Dictionary = saves.open("e")
	ok(FileAccess.get_file_as_string(DIR + "/e.json").contains("\"format\":3") and back.head.endless and back.head.floor == 13, "an Endless run is written so that a game without them doesn't open it, with its floors counted on")
	ok(back.coop.loop == 2 and back.coop.climbed == 13 and back.coop.runs.all(func(r): return r.loop == 2 and r.climbed == 13 and r.endless) and JSON.stringify(back.coop.map) == JSON.stringify(e.map), "and goes on on its second map")
	saves.remove("e")
	_put(DIR + "/a.json", good.replace("\"fight\":false,", ""))   # as it was written before fights were saved
	ok(saves.open("a").why == Saves.DAMAGED, "the head is part of what is checked")
	_put(DIR + "/a.json", _old(good))
	ok(saves.open("a").why == Saves.OK and saves.open("a").coop.phase == "vote" and not saves.list().filter(func(x): return x.id == "a")[0].head.has("fight"), "a run saved before that goes on")
	_put(DIR + "/a.json.tmp", "half")   # the game stopped while it wrote
	ok(saves.list().size() == 3 and saves.open("a").why == Saves.OK, "a half-written copy doesn't count")
	saves.remove("x"); saves.remove("a")
	ok(saves.list().map(func(x): return x.id) == ["b"] and not FileAccess.file_exists(DIR + "/a.json.tmp"), "only what is removed goes")
	ok(not Saves.new("user://coop_save_test/b.json/no").write("a", c, _people(3), "enet", false, "x"), "a folder that can't be written is said")
	ok(Saves.new_id() != Saves.new_id(), "every run has a file of its own")

# a file as the game wrote it before the start of a fight was saved: nothing about a fight in its head
func _old(text: String) -> String:
	var d: Dictionary = JSON.parse_string(text)
	d.head.erase("fight")
	d.sum = Saves._sum(d.head, d.state)
	return JSON.stringify(d)

# ---- a run from another version of the game goes on if everything in it is still there ----
func _other_versions() -> void:
	var open := func(change: Callable):
		var c := _at_vote(4, 2)
		Run.addToPool(c.runs[1], "o_earth")
		change.call(c)
		_write("v", c)
		return saves.open("v")
	ok(open.call(func(c): c.runs[1].relics = ["r_gone", Run.RELICS()[0].id]).coop.runs[1].relics == [Run.RELICS()[0].id], "a relic that left the game is dropped")
	ok(open.call(func(c): c.runs[1].pool[0].id = "gone").why == Saves.OLDER, "a building that left the game: it can't go on")
	ok(open.call(func(c): c.map.floors[0][0].extra[0].pool[0] = "gone").why == Saves.OLDER, "nor with an enemy's")
	ok(open.call(func(c): c.runs[0].commander = "gone").why == Saves.OLDER, "nor without its commander")
	ok(open.call(func(c): c.n = 3).why == Saves.OLDER, "nor with a player missing from it")
	ok(open.call(func(c): c.phase = "over").why == Saves.OLDER, "a run that is over isn't played on")

# ---- the same people ----
func _seats() -> void:
	var seats := _people(4).map(func(x): return x.merged({"taken": false}))
	var at := func(name: String, steam: int, key: String, sure: bool): return Saves.seat_for(seats, {"name": name, "steam": steam, "key": key}, sure)
	var ID := 76561198000000001
	# over Steam: the account, whatever they are called now
	ok(at.call("Samuel", ID + 1, "", true) == 1 and at.call("Evan", ID + 3, "key1", true) == 3, "Steam: the account counts, not the name or the computer")
	ok(at.call("Sam", ID + 7, "key1", true) == -1 and at.call("Sam", 0, "key1", true) == -1, "Steam: nobody else, whatever they say")
	ok(at.call("Evan", ID, "key0", true) == -1, "the host's seat is the host's")
	# local network: the game's own id, the account, then the name
	ok(at.call("Samuel", 0, "key1", false) == 1, "another name")
	ok(at.call("Bo", ID + 2, "new", false) == 2, "another computer, the same Steam account")
	ok(at.call("ana", 0, "new", false) == 2, "another computer, the same name")
	ok(at.call("Bo", 0, "new", false) == -1 and at.call("Player", 0, "", false) == -1, "a stranger")
	ok(at.call("Lee", 0, "key1", false) == 1, "the id goes before the name")
	seats[1].taken = true
	ok(at.call("Sam", ID + 1, "key1", false) == -1 and at.call("Sam", ID + 1, "", true) == -1, "a seat is taken once")
	for i in [2, 3]: seats[i].key = "one"   # two copies on one computer
	ok(at.call("Lee", 0, "one", false) == 3 and at.call("Bo", 0, "one", false) == 2, "two on one computer: each their own by name")
