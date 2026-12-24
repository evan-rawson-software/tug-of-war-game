# Stopping a co-op run and going on another day, for teams of two, three and four: every player a session of their own (coop_session.gd) with their
# own Steam (fake_steam.gd: a stand-in, Steam itself isn't tested) or over the local network. The whole team goes home at
# every place the run is saved and comes back for the next stop; who may come back and who may not; a friend who leaves
# first; a battle left half way; the host's game closed without a goodbye.
#   godot --headless --path . -s godot/tests/coop_resume_test.gd [-- teams | cases]
extends "res://godot/tests/test.gd"

const Fake := preload("res://godot/tests/fake_steam.gd")
const Session := preload("res://godot/net/coop_session.gd")
const Coop := preload("res://godot/run/coop.gd")
const Saves := preload("res://godot/net/coop_saves.gd")
const RT := preload("res://godot/tests/scripted.gd")
const NAMES := ["Evan", "Sam", "Ana", "Lee", "Kim"]

var cloud: Fake.Cloud
var svc := {}            # name -> their SteamService
var here := {}           # name -> their session
var said := {}           # name -> why they couldn't join, or why the room closed
var port := 27000 + OS.get_process_id() % 900

func run() -> bool:
	await process_frame
	var part: String = args[0] if args.size() else ""
	if part != "cases":
		for n in [2, 3, 4]: await _day_after_day(n, 40 + n)
	if part != "teams":
		await _who_may_come()
		await _friend_goes_first()
		await _host_drops()
		await _play_again()
		await _local_network()
	return true

func until(cond: Callable, sec := 10.0) -> bool:
	var end := Time.get_ticks_msec() + int(sec * 1000)
	while not cond.call():
		if Time.get_ticks_msec() > end: return false
		await process_frame
	return true

# a new evening: everyone starts the game again (their saves and Steam accounts stay)
func _evening() -> void:
	for k in here: here[k].queue_free()
	here = {}; said = {}
	await process_frame

func _new_team() -> void:
	await _evening()
	for k in svc: svc[k].queue_free()
	svc = {}
	cloud = Fake.Cloud.new()
	var dir := "user://coop_resume_test"
	for f in DirAccess.get_files_at(dir + "/Evan/coop") if DirAccess.dir_exists_absolute(dir + "/Evan/coop") else PackedStringArray(): DirAccess.remove_absolute(dir + "/Evan/coop/" + f)
	for k in NAMES:
		var s: Node = cloud.service(k)
		s.name = "Steam" + k; s.save_dir = dir + "/" + k; s.local_dir = dir + "/" + k + "/steam"
		root.add_child(s)
		Fake.Cloud.sign_in(s, cloud.clients.values().filter(func(c): return c.name == k)[0])
		svc[k] = s

func _session(k: String, key := "") -> Session:
	var s := Session.new()
	s.name = k
	s.steam = svc[k]
	s.identity = {"key": key if key != "" else "key of " + k, "steam": svc[k].get_player_id()}
	s.ended.connect(func(t): said[k] = t)
	s.failed.connect(func(t): said[k] = t)
	root.add_child(s)
	here[k] = s
	return s

func _saved() -> Array: return Saves.new("user://coop_resume_test/Evan/coop").list()

func _start(n: int, seed_v: int, order := []) -> Session:
	var h := _session("Evan")
	h.seed_override = seed_v
	h.lead("magra")
	h.host_steam("Evan")
	ok(await until(func(): return h.code != ""), "a room opens")
	for k in order if order.size() else NAMES.slice(1, n):
		var g := _session(k)
		g.lead(["hadrum", "ilvane", "magra"][NAMES.find(k) - 1])
		g.join_steam_lobby(k, h.steam_lobby())
		ok(await until(func(): return h.names.size() == here.size()), "%s is in" % k)
	await _all_ready(h)
	ok(h.start_run(), "the run starts")
	ok(await until(func(): return here.values().all(func(x): return not x.view.is_empty())), "on every copy")
	return h

func _all_ready(h: Session) -> void:
	for s in here.values(): if s != h: s.set_lobby_ready(true)
	ok(await until(h.can_start), "everyone is ready: %s %s" % [h.names, h.lobby_ready])

# everyone comes back, in another order than the first time
func _resume(n: int, id: String) -> Session:
	var h := _session("Evan")
	ok(h.host_saved("Evan", id) == Saves.OK, "the saved run opens")
	ok(await until(func(): return h.code != ""), "its room too")
	var team := NAMES.slice(1, n)
	team.reverse()
	for k in team:
		ok(not h.can_start(), "it waits for %s" % k)
		_session(k).join_steam_lobby(k, h.steam_lobby())
		ok(await until(func(): return h.room.here.count(true) == here.size()), "%s is back" % k)
	ok(range(n).all(func(i): return h.names[i] == NAMES[i]) and team.all(func(k): return here[k].me == NAMES.find(k)), "each in their own seat: %s" % [h.names])
	ok(await until(func(): return here.values().all(func(s): return s.room.saved.get("floor", -1) == h.room.saved.floor)), "every copy knows which run it is")
	await _all_ready(h)
	ok(h.start_run(), "the run goes on")
	ok(await until(func(): return here.values().all(func(x): return not x.view.is_empty() and x.saved_at == h.saved_at)), "on every copy")
	return h

# one choice for everyone who has one to make; the same every time for the same place in the run
func _choices(s: Session) -> void:
	var v: Dictionary = s.view
	var c: Dictionary = v.coop
	var me: int = c.me
	if s._pend: return   # its last choice is still on its way
	if c.phase == "loadout":
		if not c.ready[me]: s.act("ready", [v.pool.map(func(e): return e.key)])
		return
	if c.phase == "battle":
		if s.is_host: s.settle_battle(hash([c.battle, v.seed]) % 10 < 9)
		return
	if c.phase == "over": return
	match str(v.phase):
		"map":
			if c.votes[me] == null:
				var to: Array = Coop.reachable({"phase": c.phase, "at": v.at, "map": v.map, "runs": [v]})
				s.act("vote", [to[(v.visited.size() + me) % to.size()]])
		"start-shop":
			var can: Array = range(v.shop.items.size()).filter(func(i): return Run.buyBlock(v, i) == "")
			if can.size(): s.act("shopBuy", [can[0]])
			else: s.act("leave")
		"reward":
			if v.offer.get("relics") != null and v.offer.relics.size(): s.act("pick", ["relic", me % v.offer.relics.size()])
			elif v.offer.get("prize") != null: s.act("pick", ["prize", -1])
			elif Run.deckFull(v): s.act("skip")
			else: s.act("pick", ["building", me % v.offer.buildings.size()])
		"event":
			if Coop._pact(v):
				if not v.event.get("yes", false): s.act("eventChoose", [{"key": "yes"}])
			else: s.act("leave")
		"upgrade":
			var u := Run.upgradable(v)
			if u.size(): s.act("upgradeNode", [u[0]])
			else: s.act("leave")
		"shop":
			for i in v.shop.items.size() if me == 0 else 0:   # one buys for the shared tower: its price climbs, so who comes first would count
				if v.shop.items[i].kind == "tower" and not v.shop.items[i].sold and v.crowns >= v.shop.items[i].price: s.act("shopBuy", [i]); return
			s.act("leave")
		_: s.act("leave")

# everyone plays until `stop` says so (or the run is over)
func _play(h: Session, stop: Callable) -> bool:
	return await until(func():
		if stop.call() or h.over or h.view.coop.phase == "over": return true
		for s in here.values(): if not s.over and s.started: _choices(s)
		return stop.call() or h.view.coop.phase == "over", 30.0)

# ---- a run played one stop an evening, against the same run played in one go ----
func _day_after_day(n: int, seed_v: int) -> void:
	await _new_team()
	var h := await _start(n, seed_v)
	var one := [0]
	h.saved.connect(func(): one[0] += 1)
	ok(await _play(h, func(): return false) and h.view.coop.phase == "over", "%d players: a run in one go" % n)
	ok(_saved().is_empty(), "a run that is over leaves no save")
	var end := RT.canon(h.coop.runs)
	await _new_team()
	h = await _start(n, seed_v)
	var many := 0
	var evenings := 1
	while evenings < 60:
		var was: Array = h.saved_at
		var over := func(): return h.saved_at != was
		ok(await _play(h, over), "%d players, evening %d goes on" % [n, evenings])
		if h.view.coop.phase == "over": break
		var l := _saved()
		ok(l.size() == 1, "one run, one save: %d" % l.size())
		if l.is_empty(): return
		many += 1
		h.leave()
		ok(await until(func(): return here.values().all(func(s): return s.over)), "everyone goes home")
		ok(NAMES.slice(1, n).all(func(k): return said[k].ends_with("The run is saved on Evan's computer.")), "and knows it is saved: %s" % [said])
		await _evening()
		h = await _resume(n, l[0].id)
		evenings += 1
		ok(RT.canon(Coop.toSave(h.coop)) == RT.canon(Coop.toSave(Saves.new("user://coop_resume_test/Evan/coop").open(l[0].id).coop)), "it goes on as it was saved")
	print("%d players: %d evenings, %s" % [n, evenings, h.coop.result])
	ok(evenings > 12 and one[0] == many, "%d players: %d saves, %d in one go" % [n, many, one[0]])
	ok(RT.canon(h.coop.runs) == end, "%d players: the run ends as it does in one go" % n)
	ok(_saved().is_empty(), "%d players: and leaves no save" % n)

# ---- who may come back ----
func _who_may_come() -> void:
	await _new_team()
	var h := await _start(3, 5)
	await _play(h, func(): return h.saved_at == [1, "vote"])
	var id: String = _saved()[0].id
	h.leave()
	await until(func(): return here.values().all(func(s): return s.over))
	await _evening()
	h = _session("Evan")
	h.host_saved("Evan the Great", id)
	await until(func(): return h.code != "")
	ok(h.names == ["Evan the Great", "Sam", "Ana"] and h.room.here == [true, false, false] and not h.can_start(), "the friends' seats wait: %s %s" % [h.names, h.room.here])
	ok(h.lobby_leaders == ["magra", "hadrum", "ilvane"], "with their commanders: %s" % [h.lobby_leaders])
	_session("Kim").join_steam_lobby("Sam", h.steam_lobby())   # says a friend's name
	ok(await until(func(): return said.has("Kim")) and said.Kim == "That saved run is only for Evan, Sam and Ana.", "a stranger is turned away: %s" % said.get("Kim", ""))
	ok(h.room.here.count(true) == 1 and not h.over, "and takes nobody's seat")
	# another name, another computer: the same Steam account
	_session("Ana", "a new computer").join_steam_lobby("Anabel", h.steam_lobby())
	ok(await until(func(): return h.room.here == [true, false, true]) and h.names[2] == "Anabel", "a friend with a new name and a new computer: %s" % [h.names])
	here.Ana.set_lobby_ready(true)
	ok(await until(func(): return h.lobby_ready[2]) and not h.can_start() and not h.start_run(), "it doesn't start without the third")
	here.Ana.lead("magra")
	for i in 5: await process_frame
	ok(h.lobby_leaders[2] == "ilvane", "nobody changes their commander")
	here.Ana.leave()
	ok(await until(func(): return h.room.here == [true, false, false]) and h.names[2] == "Ana", "one who goes again leaves the seat open")
	h.leave()
	ok(Saves.new("user://coop_resume_test/Evan/coop").open(id).why == Saves.OK, "a room that closes before the run goes on changes nothing")
	await _evening()
	h = await _resume(3, id)
	# a new run with the same friends doesn't touch the old one
	h.leave()
	await until(func(): return here.values().all(func(s): return s.over))
	await _evening()
	h = await _start(3, 6)
	await _play(h, func(): return h.saved_at.size() > 0)
	ok(_saved().size() == 2 and _saved().any(func(x): return x.id == id), "a new run is a second save: %s" % [_saved().size()])
	h.leave()

# ---- a friend who says goodbye before the others ----
func _friend_goes_first() -> void:
	await _new_team()
	var h := await _start(3, 7)
	await _play(h, func(): return h.saved_at == [1, "prep"])
	ok(h.would_resume() == "rewards" and h.view.phase == "reward", "after a battle its rewards are kept")
	var offer := RT.canon(h.coop.runs[1].offer)
	for k in ["Evan", "Ana"]:
		while here[k].view.phase == "reward":
			_choices(here[k])
			await process_frame
	here.Sam.leave()
	ok(await until(func(): return h.coop.away[1] and h.coop.phase == "vote"), "the game picks for the one who left: %s" % h.coop.phase)
	ok(h.saved_at == [1, "prep"] and h.would_resume() == "rewards", "but that isn't saved: %s" % [h.saved_at])
	var id: String = _saved()[0].id
	ok(RT.canon(Saves.new("user://coop_resume_test/Evan/coop").open(id).coop.runs[1].offer) == offer, "their rewards are still there to pick")
	# the others play on: from the next stop on, the save goes along
	await _play(h, func(): return h.saved_at[0] == 2)
	ok(h.saved_at[0] == 2 and h.coop.away == [false, true, false], "a team that plays on saves its next stop")
	h.leave()
	await until(func(): return here.values().all(func(s): return s.over))
	await _evening()
	h = await _resume(3, id)
	ok(h.coop.away == [false, false, false] and h.coop.visited.size() == 2, "the one who left is back in")
	h.leave()

# ---- in a battle: the host's game stops without a word ----
func _host_drops() -> void:
	await _new_team()
	var h := await _start(2, 9)
	await _play(h, func(): return h.saved_at == [0, "vote"])
	ok(h.would_resume() == "here", "on the map nothing is lost")
	await until(func(): return here.Sam.would_resume() == "here")
	# the first battle begins
	await _play(h, func(): return h.coop.phase == "loadout" or h.coop.phase == "battle")
	ok(h.would_resume() == "battle", "a battle left half way starts over")
	h.act("ready", [h.view.pool.map(func(e): return e.key)])
	await until(func(): here.Sam.act("ready", [here.Sam.view.pool.map(func(e): return e.key)]); return h.coop.phase == "battle")
	ok(await until(func(): return here.Sam.view.coop.phase == "battle") and here.Sam.would_resume() == "battle", "the friend sees it too")
	var before := _saved()
	here.Sam.room.SILENT = 0.5
	h.process_mode = Node.PROCESS_MODE_DISABLED   # gone, without a goodbye
	ok(await until(func(): return here.Sam.over) and said.Sam == "Lost the connection to the host. The run is saved on Evan's computer.", "the friend is told: %s" % said.get("Sam", ""))
	ok(_saved()[0].id == before[0].id and _saved()[0].head.floor == 0, "the save is from before the battle")
	cloud.leave(svc.Evan.get_player_id(), cloud.lobby_of(svc.Evan.get_player_id()))
	h.over = true
	await _evening()
	h = await _resume(2, before[0].id)
	ok(h.coop.phase == "vote" and h.coop.battle == 0 and h.coop.battles == {"won": 0, "lost": 0}, "back on the map, before it")
	# a battle that was lost stays lost, also when the host stops right after it
	await _play(h, func(): return h.coop.phase == "battle")
	h.settle_battle(false)
	h.leave()
	await until(func(): return here.Sam.over)
	await _evening()
	h = await _resume(2, before[0].id)
	ok(h.coop.lives == 2 and h.coop.battles.lost == 1 and h.coop.runs.all(func(r): return r.phase == "reward"), "a lost battle stays lost")
	while h.coop.lives > 1:
		await _play(h, func(): return h.coop.phase == "battle")
		h.settle_battle(false)
	await _play(h, func(): return h.coop.phase == "battle")
	h.settle_battle(false)
	ok(h.coop.phase == "over" and _saved().is_empty(), "the last life lost: the run is gone")
	ok(h.would_resume() == "", "and nothing says it is saved")
	h.leave()
	ok(await until(func(): return here.Sam.over) and said.Sam == "The host closed the room.", "nor to the friend: %s" % said.Sam)

# ---- Play again after a resumed run: the next one is a run and a save of its own ----
func _play_again() -> void:
	await _new_team()
	var h := await _start(3, 12)
	await _play(h, func(): return h.saved_at == [0, "vote"])
	var id: String = _saved()[0].id
	h.leave()
	await until(func(): return here.values().all(func(s): return s.over))
	await _evening()
	h = await _start(3, 13)   # another run, which stays saved all along
	await _play(h, func(): return h.saved_at == [0, "vote"])
	var other: String = _saved().filter(func(x): return x.id != id)[0].id
	var kept := FileAccess.get_file_as_string("user://coop_resume_test/Evan/coop/%s.json" % other)
	h.leave()
	await until(func(): return here.values().all(func(s): return s.over))
	await _evening()
	h = await _resume(3, id)
	while h.view.coop.phase != "over":
		await _play(h, func(): return h.coop.phase == "battle")
		if h.coop.phase == "battle": h.settle_battle(false)
	ok(_saved().map(func(x): return x.id) == [other], "the resumed run is over and gone")
	ok(await until(func(): return here.Sam.run_over() and here.Ana.run_over()), "for everyone")
	here.Sam.play_again()
	ok(here.Sam.would_resume() == "", "nothing is left of its save")
	h.play_again()
	ok(await until(func(): return h.names.size() == 3 and here.Sam.names.size() == 3) and h.room.saved.is_empty() and here.Sam.room.saved.is_empty(), "the room is one for a new run")
	here.Ana.leave()
	ok(await until(func(): return h.names == ["Evan", "Sam"]), "a seat is given up again")
	here.erase("Ana")
	h.lead("odrane")
	await _all_ready(h)
	ok(h.start_run() and await until(func(): return here.Sam.view.get("coop", {}).get("phase") == "prep" and here.Sam.started), "a second run")
	ok(h.coop.runs[0].commander == "odrane" and h.save_id not in [id, other] and h.would_resume() == "" and here.Sam.would_resume() == "", "with nothing saved yet")
	await _play(h, func(): return h.saved_at == [0, "vote"])
	ok(_saved().size() == 2 and _saved().any(func(x): return x.id == h.save_id and x.head.players.size() == 2), "then in a save of its own")
	ok(FileAccess.get_file_as_string("user://coop_resume_test/Evan/coop/%s.json" % other) == kept, "and the other run's is as it was")
	h.leave()

# ---- without Steam ----
func _local_network() -> void:
	await _new_team()
	for k in svc: svc[k]._online = false
	var h := _session("Evan")
	h.host_enet("Evan", port)
	for k in ["Sam", "Ana"]:
		_session(k).join_enet(k, "127.0.0.1:%d" % port)
		await until(func(): return h.names.size() == here.size())
	await _all_ready(h)
	h.start_run()
	await until(func(): return here.values().all(func(x): return not x.view.is_empty()))
	await _play(h, func(): return h.saved_at == [0, "vote"])
	h.leave()
	await until(func(): return here.values().all(func(s): return s.over))
	await _evening()
	var id: String = _saved()[0].id
	h = _session("Evan")
	ok(h.host_saved("Evan", id, port + 1) == Saves.OK and h.kind == "enet", "it opens on the local network again")
	_session("Sam").join_enet("Sammy", "127.0.0.1:%d" % (port + 1))
	_session("Ana", "a new computer").join_enet("ana", "127.0.0.1:%d" % (port + 1))
	ok(await until(func(): return h.room.here == [true, true, true]) and h.names == ["Evan", "Sammy", "ana"], "one with a new name, one at a new computer: %s" % [h.names])
	_session("Kim").join_enet("Kim", "127.0.0.1:%d" % (port + 1))
	ok(await until(func(): return said.has("Kim")) and "only for Evan, Sam and Ana" in said.Kim, "a stranger is turned away: %s" % said.get("Kim", ""))
	here.erase("Kim")
	await _all_ready(h)
	ok(h.start_run() and await until(func(): return here.Ana.view.get("coop", {}).get("names", []) == ["Evan", "Sammy", "ana"]), "and it goes on, with the new names")
	h.leave()
	await _evening()
