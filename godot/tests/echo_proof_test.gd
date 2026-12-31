# Echoes from other players (godot/steam/echo_proof.gd): the ones honest runs make are proved and come out the same, whoever leads them and on
# every difficulty, saved and loaded on the way, and hacked files are refused: quickly, and without an error.
# args: "honest K N" plays part K (from 0) of N of the honest runs, "hacks" ("vat": only its part about the Alchemist's Vat), "waves" (Oren's), "junk" (random changes), "steam" (through a stand-in for Steam's
# boards); nothing: all of it
extends "res://godot/tests/test.gd"

const Echo := preload("res://godot/steam/echo_store.gd")
const Proof := preload("res://godot/steam/echo_proof.gd")
const Journal := preload("res://godot/run/journal.gd")
const Value := preload("res://godot/bots/value_bot.gd")
const RunBot := preload("res://godot/bots/run_bot.gd")

func run() -> bool:
	Echo.on = true
	var what: String = args[0] if args.size() else ""
	if what == "" or what == "honest":
		var part := int(args[1]) if args.size() > 2 else 0
		var of := int(args[2]) if args.size() > 2 else 1
		for i in range(part, 1 + Run.COMMANDERS().size(), of): _honest(i)   # each a commander (or none) and a difficulty of its own
	if what in ["", "hacks", "vat"]: _vat()
	if what == "" or what == "hacks": _hacks()
	if what == "" or what == "waves": _waves()
	if what == "" or what == "junk": _junk()
	if what == "" or what == "steam": await _steam()
	return true

# the Echoes of one whole run, as main.gd makes them. Every step goes through a save. pool: Echoes to meet on the way
func echoes(s: int, tier := 0, leader = null, pool := [], until := 99, more := {}) -> Array:
	var out := []
	var r := Run.newRun(s * 7919, tier, leader)
	Journal.begin(r, Echo.rules_version())
	RunBot.play_random(r, Value.Rand.new(s), {"on_echo": func(rec, _run): out.append(rec.duplicate(true)), "each_step": saved, "pool": pool, "until": until}.merged(more))
	return out

static func claims(rec: Dictionary) -> Dictionary:
	return {"strength": int(rec.strength), "floor": int(rec.floor), "run_seed": int(rec.runSeed), "node_id": int(rec.id.get_slice(".", 1))}

static func through(rec: Dictionary) -> Dictionary:   # as another copy of the game gets it, which has met none of its buildings
	for id in GD.DEF.keys():
		if "#" in id: GD.DEF.erase(id)
	return Echo.unpack(Echo.pack(rec.file))

func _honest(i: int) -> void:
	var tier := i % (Run.TIERS().size() + 1)
	var leaders: Array = [null] + Run.COMMANDERS().map(func(c): return c.id)
	var who = leaders[i % leaders.size()]
	var list := echoes(40 + i, tier, who, Echo.training() if i % 2 else [])
	ok(list.size() > 0, "run %d made no Echo" % i)
	ok(list.all(func(rec): return rec.file != null), "run %d: every Echo has a file" % i)
	for rec in [list[0], list[-1]] if list.size() > 1 else list:   # proving the last one plays all the battles before it again
		var p = Proof.prove(through(rec), claims(rec))
		ok(p.echo != null, "honest Echo refused: run %d, tier %d, %s, floor %d: %s" % [i, tier, who, rec.floor, p.why])
		if p.echo == null: continue
		for k in ["id", "strength", "floor", "playerIds", "factions", "elements", "tagBonus", "rules", "tower", "rounds", "result"]:
			ok(Echo.same(p.echo[k], rec[k]), "run %d, floor %d: its %s came out different" % [i, rec.floor, k])
		ok(Echo.for_node(p.echo).rules.get("commander") == who, "run %d: the map knows who led it" % i)

# a run that met the Alchemist's Vat: the proof gives the same buildings the same traits, and no others
func _vat() -> void:
	var was: float = GD.RUN.VAT.weight
	GD.RUN.VAT.weight = 1000
	var dips := func(rec): return rec.file.steps.filter(func(s): return s[0] == "eventChoose" and s[1].has("keys") and s[1].keys.size() == 2)
	var rec = null
	for s in range(60, 120):   # it comes first of all events, so the way there is short
		var with := echoes(s, 0, null, [], 2).filter(func(x): return dips.call(x).size() and x.playerIds.any(func(id): return id.ends_with("#v")))
		if with.size():
			rec = with[-1]
			break
	ok(rec != null, "a run that took it")
	if rec != null:
		var p = Proof.prove(through(rec), claims(rec))
		ok(p.echo != null and Echo.same(p.echo.playerIds, rec.playerIds) and p.echo.playerIds.filter(func(id): return id.ends_with("#v")).size() == 2, "proved with its two buildings: %s %s" % [p.why, rec.playerIds])
		var f: Dictionary = through(rec)
		dips.call({"file": f})[0][1].keys = ["k1", "k99"]
		refused(f, "puts a building it doesn't own into the Vat")
		f = through(rec)
		var i: int = f.steps.find(dips.call({"file": f})[0])
		f.steps.insert(i + 1, f.steps[i].duplicate(true))
		refused(f, "goes into the Vat twice")
	GD.RUN.VAT.weight = was

# Oren's wave in the middle of the fights of a whole run: each is played again at its tick, and one that couldn't have been is refused
func _waves() -> void:
	var waving := func(st: Dictionary, r: Value.Rand, ids: Array) -> bool:
		while st.phase != "over" and st.round < 60:
			Value.build(st, r, ids)
			Sim.startRound(st)
			var at := 3.0 + 18.0 * r.next()
			while st.phase == "combat":
				if st.t >= at: Sim.DragonTide.wave(st, 0)
				Sim.tick(st, 0.05)
		return Value.won(st)
	var rec = echoes(52, 0, "oren", [], 5, {"fight": waving})[-1]
	var sent := func(acts: Array) -> Array: return range(acts.size()).filter(func(i): return acts[i][1] == "wave")
	var fights: Array = rec.file.steps.filter(func(s): return s[0] == "fight")
	ok(fights.size() > 1 and fights.all(func(s): return sent.call(s[1]).size() > 1), "waves in every fight: %s" % [fights.map(func(s): return sent.call(s[1]).size())])
	var p = Proof.prove(through(rec), claims(rec))
	ok(p.echo != null and Echo.same(p.echo.rounds, rec.rounds) and Echo.same(p.echo.acts, rec.acts) and Echo.same(p.echo.result, rec.result), "an honest run with waves passes: %s" % p.why)
	for fight in [0, -1]:   # the first one of the run, and the Echo's own
		var hack := func(what: String, change: Callable):
			var f: Dictionary = through(rec)
			var acts: Array = f.steps.filter(func(s): return s[0] == "fight")[fight][1]
			change.call(acts, sent.call(acts)[1])
			refused(f, "a wave " + what)
		hack.call("twice in a round", func(a, i): a.insert(i + 1, [a[i][0], "wave", a[i][2] + 1]))
		hack.call("twice in a tick", func(a, i): a.insert(i + 1, a[i].duplicate()))
		hack.call("in the round before", func(a, i): a[i][2] = a[sent.call(a)[0]][2])
		hack.call("after the round is over", func(a, i): a[i][2] += 26 * 20)
		hack.call("before the first tick", func(a, i): a[i][2] = 0)
		for bad in [[], [null], ["x"], [1.5], [-1], [5, 5], [1e300]]: hack.call("with %s for its tick" % [bad], func(a, i): a[i] = [a[i][0], "wave"] + bad)
	rec = echoes(47, 0, "odrane", [], 2)[-1]
	var f: Dictionary = through(rec)
	ok(Proof.prove(f).echo != null, "an honest run of Odrane's")
	f.steps[-1][1].append([rec.rounds.size(), "aim", 0, 0])
	refused(f, "a target at a tick there isn't")
	f = through(rec)
	f.steps[-1][1].insert(f.steps[-1][1].filter(func(a): return a[0] == 1).size(), [1, "wave", 0])   # as the first fight begins
	refused(f, "a wave under another commander")
	ok(Proof.prove(f).why.contains("wave refused"), "because of the wave: %s" % Proof.prove(f).why)

func refused(file, what: String, claim := {}) -> void:
	var t := Time.get_ticks_msec()
	var p = Proof.prove(file, claim)
	ok(p.echo == null, "got through: " + what)
	if "say" in args: print("%-60.60s %s (%d ms)" % [what, p.why, Time.get_ticks_msec() - t])

# one way of cheating after another, each on an honest file
func _hacks() -> void:
	var list := echoes(47, 0, "odrane", [], 2)
	var rec: Dictionary = list[-1]
	var fresh := func() -> Dictionary: return through(rec)
	ok(Proof.prove(fresh.call(), claims(rec)).echo != null, "the honest one passes")
	var find := func(f: Dictionary, name: String) -> int:
		for i in f.steps.size():
			if f.steps[i][0] == name: return i
		return -1
	var hack := func(what: String, change: Callable):
		var f: Dictionary = fresh.call()
		change.call(f)
		refused(f, what)
	# what an Echo used to be able to say of itself
	var old: Dictionary = rec.duplicate(true)
	old.erase("file")
	refused(old, "an Echo that describes itself")
	for x in [["tower", {"hp": 1e6, "dmg": 1e4}], ["tagBonus", {"Fire": 6}], ["rules", {"stakes": 1}], ["strength", 1], ["name", "Rude name"], ["setup", rec.setup], ["junk", range(5000)]]:
		hack.call("says its " + x[0], func(f): f[x[0]] = x[1])
	# the run
	hack.call("another seed", func(f): f.seed += 1)
	hack.call("a seed no run has", func(f): f.seed = 4000000000)
	hack.call("another commander", func(f): f.leader = "magra")
	hack.call("no commander", func(f): f.leader = null)
	hack.call("a commander there isn't", func(f): f.leader = "nobody")
	hack.call("a difficulty there isn't", func(f): f.tier = 50)
	hack.call("other rules", func(f): f.v = "r1-old")
	hack.call("buys what it can't pay", func(f): f.steps.insert(1, ["shopBuy", 0]); for i in 8: f.steps.insert(1, ["shopBuy", i]))
	hack.call("rerolls the first shop again and again", func(f): f.steps.insert(0, ["shopReroll"]); f.steps.insert(0, ["shopReroll"]))
	hack.call("takes a reward twice", func(f): var i: int = find.call(f, "pick"); f.steps.insert(i, f.steps[i].duplicate()))
	hack.call("takes a reward that isn't offered", func(f): f.steps[find.call(f, "pick")][2] = 9)
	hack.call("takes a relic nobody offers", func(f): f.steps.insert(find.call(f, "pick"), ["pick", "relic", 0]))
	hack.call("sells the same building twice", func(f): var i: int = find.call(f, "go"); f.steps.insert(i, ["shopSell", "k1"]); f.steps.insert(i, ["shopSell", "k1"]))
	hack.call("goes where no road leads", func(f): f.steps[find.call(f, "go")][1] = 30)
	hack.call("upgrades away from a Forge", func(f): f.steps.insert(find.call(f, "go"), ["upgradeNode", "k1"]))
	hack.call("skips its first battle", func(f): f.steps.remove_at(find.call(f, "fight")))
	hack.call("says it won the first battle", func(f): f.steps[find.call(f, "fight")] = ["met", true])
	hack.call("says a building was worn out", func(f): f.steps[find.call(f, "fight")] = ["left", "k1"])
	hack.call("ends without a battle", func(f): f.steps.pop_back())
	hack.call("ends with a battle nobody saw", func(f): f.steps[-1] = ["met", true])
	hack.call("an unknown step", func(f): f.steps.insert(3, ["gain", 1000]))
	# its battle
	var act := func(what: String, a: Array): hack.call(what, func(f): f.steps[-1][1].insert(0, a))
	act.call("places a building it doesn't own", [1, "place", "de_light", 3, 3, 0])
	act.call("places a perfect Aether copy", [1, "place", "h_fire#-#Humans#Aether#25_25", 3, 3, 0])
	act.call("places outside its base", [1, "place", rec.playerIds[0], 0, 0, 0])
	act.call("a building there isn't", [1, "place", "x".repeat(70), 3, 3, 0])
	act.call("upgrades nothing", [1, "upgrade", 77])
	act.call("upgrades the tower for nothing", [1, "tower"])
	hack.call("upgrades without the gold", func(f): var i: int = f.steps[-1][1].size(); for k in 30: f.steps[-1][1].insert(1, [1, "upgrade", 1]))
	hack.call("acts after the battle", func(f): f.steps[-1][1].append([30, "mine"]))
	hack.call("acts in an earlier round", func(f): f.steps[-1][1].append([1, "mine"]))
	hack.call("acts in round 1,000", func(f): f.steps[-1][1].append([1000, "mine"]))
	hack.call("an upgrade in the inventory", func(f): f.steps[-1][1] = [[1, "lift", 1], [1, "upgrade", 1]])
	hack.call("fought against an Echo there isn't", func(f): f.steps[-1].append("tnobody.1"))
	var far: Dictionary = Echo.training().filter(func(e): return absi(int(e.floor) - int(rec.floor)) > 1)[0]
	hack.call("fought against a training Echo from far away", func(f): f.steps[-1].append(far.id))
	# what the board says of it
	for k in claims(rec):
		var c := claims(rec)
		c[k] += 1
		refused(fresh.call(), "the board says another " + k, c)
	# files made to freeze or crash the game
	hack.call("a million steps", func(f): var a := []; a.resize(1000000); a.fill(["leave"]); f.steps = a)
	hack.call("a hundred thousand actions", func(f): var a := []; a.resize(100000); a.fill([1, "mine"]); f.steps[-1][1] = a)
	for x in [null, 5, "x", [], {}, [[]], INF, -INF, NAN, 1e300, -1, 0.5, true]:
		for at in [["seed"], ["tier"], ["steps"], ["steps", 0], ["steps", 2, 1], ["steps", -1, 1], ["steps", -1, 1, 0], ["steps", -1, 1, 0, 0], ["steps", -1, 1, 0, 1], ["steps", -1, 1, 0, 2]]:
			var f: Dictionary = fresh.call()
			var o = f
			for k in at.slice(0, -1): o = o[k]
			if Echo.same(o[at[-1]], x): continue
			if at == ["tier"] and typeof(x) == TYPE_INT and x in range(Run.TIERS().size() + 1): continue   # a real difficulty: if the same run plays on it, somebody could have
			o[at[-1]] = x
			refused(f, "%s where %s should be" % [x, at])
	for x in [null, 5, "x", [], {}, true]: refused(x, "%s for a file" % [x])
	var junk := PackedByteArray(); junk.resize(50000 * 1024)
	for x in [["a file that unpacks to 50 MB", junk.compress(FileAccess.COMPRESSION_GZIP)], ["half a file", Echo.pack(rec.file).slice(0, 300)],
			["50,000 brackets", "[".repeat(50000).to_utf8_buffer()], ["a deep file", ("{\"a\":".repeat(5000)).to_utf8_buffer()], ["noise", PackedByteArray(range(256))]]:
		var t := Time.get_ticks_msec()
		ok(Echo.unpack(x[1]) == null, "unpacked: " + x[0])
		ok(Time.get_ticks_msec() - t < 500, "%s took %d ms" % [x[0], Time.get_ticks_msec() - t])

# random changes to honest files. One that still passes is a run somebody could have played, so all it needs is to come out within the rules
func _junk() -> void:
	var list := echoes(47, 0, "odrane", [], 3)
	var r := Value.Rand.new(5)
	var words := ["pick", "go", "fight", "met", "left", "leave", "shopBuy", "shopSell", "skip", "k1", "k3", "A", "building", "relic", "Fire", null, true]
	var passed := 0
	for n in 150:
		var f := through(list[n % list.size()])
		for k in 1 + r.pick(3):
			var a: Array = f.steps
			while true:
				var i := r.pick(a.size())
				if typeof(a[i]) == TYPE_ARRAY and a[i].size() and r.next() < 0.85:
					a = a[i]
					continue
				match r.pick(5):
					0: a.remove_at(i)
					1: a.insert(i, a[r.pick(a.size())])
					2: a[i] = words[r.pick(words.size())]
					3: a[i] = r.pick(60) - 5
					4: a[i] = a[r.pick(a.size())]
				break
			if f.steps.is_empty(): break
		var p = Proof.prove(f)
		if p.echo == null: continue
		passed += 1
		ok(p.echo.playerIds.size() <= 13 and p.echo.rounds.size() <= int(GD.CFG.lastRound), "a changed file made an Echo out of bounds")
	print("%d of 150 files with random changes still are runs somebody could have played" % passed)

# ---------- through Steam ----------
# the two calls the store needs of SteamService for boards, answered from here
class Boards extends Node:
	var boards := {}   # name -> entries
	var files := {}
	var fetched := []
	var who := 1
	var names := {}    # Steam ID -> name, once Steam knows it
	func is_online() -> bool: return true
	func name_of(id: int) -> String: return names.get(id, "")
	func get_player_id() -> int: return who
	func find_leaderboard(name: String, create := true) -> int:
		await get_tree().process_frame
		if not boards.has(name):
			if not create: return 0
			boards[name] = []
		return boards.keys().find(name) + 1
	func download_around_user(_h: int, _a := 0, _b := 0) -> Array: return []
	func download_range(h: int, _a := 0, _b := 0) -> Array:
		await get_tree().process_frame
		return boards.values()[h - 1].duplicate(true)
	func share_file(_name: String, bytes: PackedByteArray) -> int:
		files[files.size() + 1] = bytes
		return files.size()
	func upload_score(h: int, score: int, details := PackedInt32Array(), _best := false) -> Dictionary:
		var b: Array = boards.values()[h - 1]
		for e in b.duplicate():
			if e.steam_id == who: b.erase(e)
		b.append({"steam_id": who, "score": score, "details": Array(details), "ugc_handle": 0, "global_rank": 1})
		return {"ok": true}
	func attach_ugc(h: int, ugc: int) -> bool:
		boards.values()[h - 1][-1].ugc_handle = ugc
		return true
	func fetch_ugc(ugc: int) -> PackedByteArray:
		await get_tree().process_frame
		fetched.append(ugc)
		return files.get(ugc, PackedByteArray())

# names as people have them on Steam, and what is shown
func _names() -> void:
	for x in [["Sam", "Sam"], ["  Sam  ", "Sam"], ["a\tb\r\n\nc", "a b c"], ["", null], ["   ", null], ["\u3164\u200b", null], ["\u202eevil", "evil"], ["x".repeat(500), "x".repeat(32)],
			["Мария", "Мария"], ["山田太郎", "山田太郎"], ["🐉 Dragon 🐉", "🐉 Dragon 🐉"], ["Zoe\u0308", "Zoe\u0308"], ["%s %d {0}", "%s %d {0}"], ["[img]res://icon.png[/img]", "[img]res://icon.png[/img]"],
			["Z" + "\u0337\u0322\u031b\u0353".repeat(20) + "algo", "Z\u0337\u0322algo"], ["\u0337\u0337", null]]:
		var want: String = x[1] if x[1] != null else Echo.NOBODY
		ok(Echo.clean_name(x[0]) == want, "%s is shown as %s" % [x[0].c_escape().left(60), Echo.clean_name(x[0])])

func _steam() -> void:
	await process_frame
	var steam := Boards.new()
	root.add_child(steam)
	var dir := "user://echo_proof_test"
	for f in ["own.json", "hidden.json", "upload_queue.json"]: DirAccess.remove_absolute(ProjectSettings.globalize_path(dir.path_join(f)))
	var store = Echo.new(steam)
	store.own_dir = dir
	var list := []
	for s in range(47, 60):   # a run with an Echo after the first, for the cheat who poses with it
		list = echoes(s, 0, "odrane", [], 6)
		if list.size() > 1: break
	ok(list.size() > 1, "a run with two Echoes")
	var rec: Dictionary = list[0]
	var f := int(rec.floor)
	var info := {"strength": int(rec.strength), "run_seed": 123, "taken": [], "seed": 9}
	# an honest player and three who cheat, on one board
	steam.who = 76561198000000002
	ok((await store.upload(rec)).ok, "an honest Echo is shared")
	var weak: Dictionary = list[-1].duplicate(true)   # a later, stronger one that poses as this floor's
	weak.strength = rec.strength; weak.floor = rec.floor
	steam.who = 76561198000000003
	await store.upload(weak)
	var forged: Dictionary = rec.duplicate(true)
	forged.file.steps[-1][1].insert(0, [1, "tower"])
	steam.who = 76561198000000004
	await store.upload(forged)
	var early: Dictionary = rec.duplicate(true)       # an honest file dated next year, to be picked first for ever
	early.at = (Time.get_unix_time_from_system() + 400 * 86400) * 1000
	steam.who = 76561198000000005
	await store.upload(early)
	var none: Dictionary = rec.duplicate(true)
	none.file = null
	ok((await store.upload(none)).board == "", "an Echo without a file stays here")
	steam.who = 1
	ok(store.find_echo(info.merged({"floor": f})) == null or store.last_why == "local pool", "nothing is ready before it was proved")
	# fetching and proving goes on over many frames, none of them long; the map never waits
	var late := [0.0, 0]
	var from := Time.get_ticks_usec()
	store.scout(info, [f])
	while store._scouting:
		await process_frame
		var now := Time.get_ticks_usec()
		late[0] = maxf(late[0], (now - from) / 1000.0); late[1] += 1
		from = now
	print("proving took %d frames, the longest %.0f ms" % [late[1], late[0]])
	ok(late[1] > 30, "it was done in %d frames" % late[1])
	ok(store._ready_ones.size() == 1 and store._ready_ones[0].owner == "76561198000000002", "only the honest Echo is ready")
	ok(store._refused.size() <= 2 and not steam.fetched.has(4), "the one dated next year isn't even downloaded")
	var ec = store.find_echo(info.merged({"floor": f}))
	ok(ec != null and ec.owner == "76561198000000002" and ec.name == Echo.NOBODY and Echo.same(ec.rounds, rec.rounds), "the honest Echo stands on the map")
	ok(Echo.for_node(ec).owner == ec.owner, "the map knows whose it is")
	# its name is the player's on Steam, whatever the file says; one that comes after the proof is there when the Echo is met
	store._ready_ones = [ec]
	steam.names[76561198000000002] = "Bob\nthe [b]Bold[/b]"
	ok(store.find_echo(info.merged({"floor": f})).name == "Bob the [b]Bold[/b]", "the player's name on Steam")
	_names()
	# reported: never again, also after a restart, and not even downloaded
	store.hide_player(ec.owner)
	var again = Echo.new(steam)
	again.own_dir = dir
	steam.fetched.clear()
	await again.scout(info, [f])
	ok(again._ready_ones.is_empty() and not steam.fetched.has(1), "a reported player's Echo came back")
	# a file that failed isn't downloaded twice
	steam.fetched.clear()
	await again.scout(info, [f])
	ok(steam.fetched.is_empty(), "refused files were downloaded again")
	steam.queue_free()
