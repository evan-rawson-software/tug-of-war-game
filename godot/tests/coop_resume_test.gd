# Stopping a co-op run and going on another day, for teams of two, three and four: every player a session of their own (coop_session.gd) with their
# own Steam (fake_steam.gd: a stand-in, Steam itself isn't tested) or over the local network. The whole team goes home at
# every place the run is saved and comes back for the next stop; who may come back and who may not; a friend who leaves
# first; a battle left half way; the host's game closed without a goodbye.
#   godot --headless --path . -s godot/tests/coop_resume_test.gd [-- teams | cases]
extends "res://godot/tests/test.gd"

const Fake := preload("res://godot/tests/fake_steam.gd")
const Session := preload("res://godot/net/coop_session.gd")
const Coop := preload("res://godot/run/coop.gd")
const Players := preload("res://godot/run/player_colors.gd")
const Saves := preload("res://godot/net/coop_saves.gd")
const RT := preload("res://godot/tests/scripted.gd")
const NAMES := ["Evan", "Sam", "Ana", "Lee", "Kim"]

var cloud: Fake.Cloud
var svc := {}            # name -> their SteamService
var here := {}           # name -> their session
var said := {}           # name -> why they couldn't join, or why the room closed
var win_all := false     # the bots' battles: else one in ten is lost
var port := 32000 + OS.get_process_id() % 700

func run() -> bool:
	await process_frame
	var part: String = args[0] if args.size() else ""
	if part != "cases":
		for n in [2, 3, 4]: await _day_after_day(n, 40 + n)
	if part != "teams":
		_where()
		await _who_may_come()
		await _friend_goes_first()
		await _host_drops()
		await _same_fight()
		await _local_network()
		await _endless()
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
	ok(here.values().all(func(x): return range(n).all(func(i): return x.view.coop.names[i] == NAMES[i] and x.view.coop.colours[i] == Players.hex(i))), "and everyone has the colour they had, on every screen")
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
		if s.is_host: s.settle_battle(win_all or hash([c.battle, v.seed]) % 10 < 9)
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
			if v.offer.get("boons") != null: s.act("pick", ["boon", me % v.offer.boons.size()])
			elif v.offer.get("relics") != null and v.offer.relics.size(): s.act("pick", ["relic", me % v.offer.relics.size()])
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
			for i in v.shop.items.size():
				if v.shop.items[i].kind == "relic" and not v.shop.items[i].sold and v.crowns >= v.shop.items[i].price: s.act("shopBuy", [i]); return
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
	ok(_kept(h), "a run that is over leaves no save, and a won one stays as won")
	var end := RT.canon(h.coop.runs)
	await _new_team()
	h = await _start(n, seed_v)
	var many := 0
	var evenings := 1
	while evenings < 60:
		var was: Array = h.saved_at
		var over := func(): return h.saved_at != was
		ok(await _play(h, over), "%d players, evening %d goes on" % [n, evenings])
		if h.view.coop.phase == "over":
			many += _saved().size()   # a won one is saved once more
			break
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
	ok(_kept(h), "%d players: and leaves no save, or a won one" % n)
	if h.coop.result == "won": await _goes_on(h, n)

# a won run is still saved, as won: it can go on in Endless
func _kept(h: Session) -> bool:
	return _saved().map(func(x): return x.head.won) == ([true] if h.coop.result == "won" else [])

# the team goes home from the end screen, and goes on in Endless another day
func _goes_on(h: Session, n: int) -> void:
	var id: String = _saved()[0].id
	ok(await until(func(): return here.values().all(func(s): return s.would_resume() == "here")), "%d players: everyone is told the win is saved" % n)
	h.leave()
	ok(await until(func(): return here.values().all(func(s): return s.over)), "everyone goes home after the win")
	await _evening()
	h = await _resume(n, id)
	ok(await until(func(): return here.values().all(func(s): return s.can_go_on())), "%d players: the win is there again, and they can go on" % n)
	for s in here.values(): s.go_on(true)
	ok(await until(func(): return here.values().all(func(s): return s.view.coop.phase == "prep" and Run.endless(s.view))), "%d players: on to Endless" % n)
	ok(_saved().size() == 1 and _saved()[0].head.endless and not _saved()[0].head.won, "%d players: saved as an Endless run" % n)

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

# ---- what the question before leaving says ----
func _where() -> void:
	var s := Session.new()
	for x in [[[2, "vote"], 2, "vote", "here"], [[2, "vote"], 3, "prep", "stop"],
			[[3, "loadout"], 3, "loadout", "battle"], [[3, "loadout"], 3, "battle", "battle"], [[2, "prep"], 2, "vote", "rewards"], [[2, "prep"], 3, "battle", "rewards"],
			[[2, "vote"], 3, "vote", "earlier"], [[2, "vote"], 4, "battle", "earlier"], [[2, "vote"], 4, "prep", "earlier"],   # somebody left at stop 3, so it wasn't saved
			[[], 3, "battle", ""], [[2, "prep"], 2, "over", ""]]:
		s.saved_at = x[0]
		s.view = {"visited": range(x[1]), "coop": {"phase": x[2]}}
		ok(s.would_resume() == x[3], "saved at %s, now %s in %s: %s" % [x[0], x[1], x[2], s.would_resume()])
		ok(x[3] in ["", "here"] or load("res://godot/ui/screens/pause.gd").WHERE.has(x[3]), "and it has words")
	s.free()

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
	ok(await until(func(): return h.held() and here.Ana.held()), "the others are asked")
	h.agree(true); here.Ana.agree(true)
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
	ok(h.would_resume() == "battle" and _saved()[0].head.fight, "a battle left half way starts over")
	h.act("ready", [h.view.pool.map(func(e): return e.key)])
	await until(func(): here.Sam.act("ready", [here.Sam.view.pool.map(func(e): return e.key)]); return h.coop.phase == "battle")
	ok(await until(func(): return here.Sam.view.coop.phase == "battle") and here.Sam.would_resume() == "battle", "the friend sees it too")
	var fight := RT.canon(h.battle.setup)
	var before := _saved()
	here.Sam.room.SILENT = 0.5
	h.process_mode = Node.PROCESS_MODE_DISABLED   # gone, without a goodbye
	ok(await until(func(): return here.Sam.over) and here.Sam.lost and said.Sam == "Lost the connection to the host.", "the friend is told: %s" % said.get("Sam", ""))
	ok(_saved()[0].id == before[0].id and _saved()[0].head.floor == 1, "the save is from the battle's start")
	cloud.leave(svc.Evan.get_player_id(), cloud.lobby_of(svc.Evan.get_player_id()))
	h.over = true
	await _evening()
	h = await _resume(2, before[0].id)
	ok(here.Sam.room.saved.fight and h.coop.phase == "loadout" and h.coop.battle == 0 and h.coop.battles == {"won": 0, "lost": 0}, "back at that battle, not on the map")
	ok(not h.act("vote", [Coop.reachable(h.coop)[0]]) and h.coop.votes == [null, null], "there is no other road to take")
	await _play_ready(h)
	ok(RT.canon(h.battle.setup) == fight and h.coop.battle == 1, "it is the very same battle")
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

# into the fight: everyone is ready, and nobody settles it
func _play_ready(h: Session) -> void:
	ok(await until(func():
		for s in here.values(): if not s.over and s.started and s.view.coop.phase == "loadout": _choices(s)
		return h.coop.phase == "battle" and here.values().all(func(s): return s.over or s.view.coop.phase == "battle")), "the battle begins")

# ---- leaving any fight on purpose, twice: the same fight again each time, on every kind of stop, also for a team that had lost a friend ----
func _same_fight() -> void:
	await _new_team()
	var h := await _start(3, 12)
	var met := {}
	for step in 40:
		if not await _play(h, func(): return h.coop.phase == "loadout") or h.view.coop.phase == "over": break
		var kind: String = Run.node(h.coop.runs[0], h.coop.at).type
		if met.has(kind):   # won, on to the next
			await _play_ready(h); h.settle_battle(true); continue
		met[kind] = true
		var gone: bool = met.size() == 2
		if gone:   # a friend leaves as it begins, the others go on: that changes nothing
			here.Ana.leave()
			ok(await until(func(): return h.held() and here.Sam.held()), "the others are asked")
			h.agree(true); here.Sam.agree(true)
			ok(await until(func(): return h.coop.away[2] and not here.Sam.held()), "and go on")
		var at = h.coop.at
		var lives: int = h.coop.lives
		var floor_: int = h.coop.visited.size()
		var fight := ""
		for i in 2:
			await _play_ready(h)
			if i: ok(RT.canon(h.battle.setup) == fight, "%s: the very same battle" % kind)
			fight = RT.canon(h.battle.setup)
			ok(here.values().all(func(s): return s.over or s.would_resume() == "battle"), "%s: everyone is told so" % kind)
			h.leave()
			await until(func(): return here.values().all(func(s): return s.over))
			await _evening()
			var l := _saved()
			ok(l.size() == 1 and l[0].head.fight and l[0].head.floor == floor_, "%s: saved at its start" % kind)
			h = await _resume(3, l[0].id)
			ok(h.coop.phase == "loadout" and h.coop.at == at and h.coop.lives == lives and h.coop.away == [false, false, false], "%s: back at it, with everyone" % kind)
		await _play_ready(h)
		h.settle_battle(true)
	ok(met.size() == 4 and h.coop.phase == "over", "every kind of fight: %s, %s" % [met.keys(), h.coop.phase])
	ok(_kept(h), "and no save is left, or a won one")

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

# ---- an Endless run: past the last boss the stops of the next map count on, for the save, for who leaves and comes back, and for the way back in ----
func _endless() -> void:
	await _new_team()
	win_all = true
	var h := _session("Evan")
	h.seed_override = 21
	h.host_steam("Evan")
	await until(func(): return h.code != "")
	for k in ["Sam", "Ana"]:
		_session(k).join_steam_lobby(k, h.steam_lobby())
		await until(func(): return h.names.size() == here.size())
	await _all_ready(h)
	h.set_endless(true)
	ok(not h.can_start() and h.lobby_ready == [true, false, false], "another kind of run: everyone gets ready again")
	ok(await until(func(): return here.Sam.room.endless and here.Ana.room.endless), "everyone sees that it is Endless")
	here.Sam.set_endless(false)
	ok(here.Sam.room.endless and h.room.endless, "only the host picks")
	await _all_ready(h)
	ok(h.start_run() and Run.endless(h.coop) and h.coop.runs.all(func(r): return Run.endless(r)), "an Endless run starts")
	var last := Run.planOf(h.coop.runs[0]).size()
	await _play(h, func(): return h.saved_at == [last, "prep"])
	ok(h.coop.phase == "prep" and h.would_resume() == "rewards", "the last boss is beaten, and the run goes on: %s" % [h.saved_at])
	# a friend leaves at his rewards: the game picks for them, and that isn't saved, though a new map begins
	here.Sam.leave()
	ok(await until(func(): return h.held() and here.Ana.held()), "the others are asked")
	h.agree(true); here.Ana.agree(true)
	await _play(h, func(): return Run.loopOf(h.coop) == 2)
	ok(h.coop.visited.is_empty() and Run.floorsReached(h.coop) == last and h.saved_at == [last, "prep"] and h.would_resume() == "rewards", "a new map, saved as it was before: %s %s" % [h.saved_at, h.would_resume()])
	await _play(h, func(): return h.saved_at[0] > last)
	ok(h.saved_at[0] == last + 1 and h.coop.away == [false, true, false], "from its first stop on the save goes along: %s" % [h.saved_at])
	# they come back
	said.erase("Sam")
	here.Sam.queue_free()
	await until(func(): return cloud.lobby_of(svc.Sam.get_player_id()) == 0)
	_session("Sam").join_steam_lobby("Sam", h.steam_lobby())
	ok(await until(func(): return not here.Sam.view.is_empty() and h.coop.away == [false, false, false] and not h.held()), "the one who left is back (%s)" % said.get("Sam", ""))
	ok(Run.loopOf(here.Sam.view) == 2 and Run.floorsReached(here.Sam.view) == Run.floorsReached(h.coop) and RT.canon(here.Sam.view.map) == RT.canon(h.coop.map), "on the new map, with its floors")
	ok(await until(func(): return here.Sam.saved_at == h.saved_at) and here.Sam.would_resume() == h.would_resume(), "and knows where it is saved: %s" % here.Sam.would_resume())
	await _play(h, func(): return h.saved_at[0] >= last + 3 and h.saved_at[1] == "vote" and h.coop.away == [false, false, false])
	ok(await until(func(): return here.values().all(func(s): return s.would_resume() == "here")), "everyone knows it is saved here: %s, %s" % [h.saved_at, h.hold])
	ok(h.coop.roll.step == Run.floorsReached(h.coop), "rolls count on too")
	# another day
	var far := Run.floorsReached(h.coop)
	var l := _saved()
	ok(l.size() == 1 and l[0].head.floor == far and l[0].head.endless, "the list has its floor: %s" % [l.map(func(x): return x.head.floor)])
	ok(FileAccess.get_file_as_string("user://coop_resume_test/Evan/coop/%s.json" % l[0].id).contains("\"format\":3"), "a game from before Endless doesn't open it")
	var map := RT.canon(h.coop.map)
	h.leave()
	await until(func(): return here.values().all(func(s): return s.over))
	await _evening()
	h = await _resume(3, l[0].id)
	ok(here.Ana.room.saved.is_empty() or here.Ana.room.saved.endless, "its room says so")
	ok(Run.loopOf(h.coop) == 2 and Run.floorsReached(h.coop) == far and RT.canon(h.coop.map) == map and here.Sam.view.loop == 2, "it goes on on floor %d" % far)
	# until the last life, and once more
	await _play(h, func(): return h.coop.phase == "battle")
	while h.coop.phase != "over":
		h.settle_battle(false)
		await _play(h, func(): return h.coop.phase == "battle")
	ok(h.coop.result == "lost" and Run.floorsReached(h.coop) > far and _saved().is_empty(), "it ends with the last life, and leaves no save")
	await until(func(): return here.values().all(func(s): return s.run_over()))
	for s in here.values(): s.play_again()
	ok(await until(func(): return h.names.size() == 3 and h.room.back.count(true) == 3) and h.room.endless and here.Sam.room.endless, "Play again is for another Endless run")
	await _all_ready(h)
	ok(h.start_run() and Run.endless(h.coop) and Run.floorsReached(h.coop) == 0 and h.coop.loop == 1, "from the first floor")
	h.leave()
	win_all = false
	await _evening()
