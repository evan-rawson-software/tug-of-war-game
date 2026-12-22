# The Steam layer without Steam: SteamService in offline mode (saves, achievements, stats, rich presence,
# leaderboards and shared files fall back to local stores) and EchoStore (record, save, load, check, replay as the
# foe, training Echoes, matching). Exits with 1 on any failure.
# Run: godot --headless --path . -s godot/tests/steam_offline_test.gd [-- --quick]
# (--quick replays every fourth training Echo instead of all of them; the full run takes about three minutes)
extends SceneTree

const Sim := preload("res://godot/sim/sim.gd")
const GD := preload("res://godot/sim/game_data.gd")
const EchoStore := preload("res://godot/steam/echo_store.gd")
const ServiceScript := preload("res://godot/steam/steam_service.gd")

var fails := 0
var checks := 0
var tmp := "user://steam_offline_test"

func ok(cond: bool, what: String) -> void:
	checks += 1
	if not cond:
		fails += 1
		printerr("FAIL: ", what)

func _initialize() -> void:
	_run.call_deferred()

func _run() -> void:
	var t0 := Time.get_ticks_msec()
	_wipe(tmp)
	GD.ensure()
	var svc = root.get_node_or_null("SteamService")
	ok(svc != null, "SteamService autoload is registered")
	if svc == null:
		svc = ServiceScript.new()
		root.add_child(svc)
	svc.local_dir = tmp.path_join("steam")
	svc.save_dir = tmp.path_join("save")
	svc.reload_local()
	await test_service(svc)
	await test_leaderboards(svc)
	await test_echo_roundtrip(svc)
	test_tampering()
	test_training()
	await test_matching(svc)
	_wipe(tmp)
	print("steam offline test: %d checks, %d failed, %d ms" % [checks, fails, Time.get_ticks_msec() - t0])
	quit(1 if fails else 0)

# ---------- SteamService offline ----------
func test_service(svc) -> void:
	ok(not svc.is_online(), "offline here (no Steam)")
	ok(svc.offline_reason != "", "offline reason given: " + svc.offline_reason)
	ok(svc.get_player_name() != "", "player name")
	ok(svc.get_player_id() == 0, "offline player id is 0")
	ok(not svc.is_overlay_available() and not svc.open_overlay(), "no overlay offline")
	# cloud save, local fallback
	ok(svc.load_file("run") == "", "no run save yet")
	ok(svc.save_file("run", "{\"floor\":3}"), "run save written")
	ok(svc.save_file("settings", "{\"music\":0.5}"), "settings written")
	ok(svc.load_file("run") == "{\"floor\":3}", "run save read back")
	ok(svc.load_file("settings") == "{\"music\":0.5}", "settings read back")
	ok(svc.save_file("run", "{\"floor\":4}") and svc.load_file("run") == "{\"floor\":4}", "run save overwritten")
	ok(not svc.save_file("nope", "x"), "unknown slot refused")
	svc.delete_file("run")
	ok(svc.load_file("run") == "" and svc.load_file("settings") != "", "run save deleted, settings kept")
	# achievements and stats (placeholder names, only for this test)
	ok(svc.set_achievement("TEST_PLACEHOLDER"), "achievement set")
	ok(svc.set_stat("test_runs", 3) and svc.set_stat("test_best", 1.5), "stats set")
	ok(svc.store_stats(), "stats stored")
	svc.reload_local()
	ok(svc.is_achieved("TEST_PLACEHOLDER") and not svc.is_achieved("OTHER"), "achievement kept after reload")
	ok(int(svc.get_stat("test_runs")) == 3 and is_equal_approx(float(svc.get_stat("test_best")), 1.5), "stats kept after reload")
	ok(svc.clear_achievement("TEST_PLACEHOLDER") and not svc.is_achieved("TEST_PLACEHOLDER"), "achievement cleared")
	# rich presence
	svc.show_status("Battle", {"round": 3})
	ok(svc.presence.get("steam_display") == "#Status_Battle" and svc.presence.get("round") == "3", "rich presence remembered")
	svc.clear_rich_presence()
	ok(svc.presence.is_empty(), "rich presence cleared")

func test_leaderboards(svc) -> void:
	var h: int = await svc.find_leaderboard("test-board")
	ok(h != 0, "board made")
	ok(await svc.find_leaderboard("test-board") == h, "same board, same handle")
	ok(await svc.find_leaderboard("missing", false) == 0, "missing board not made without create")
	ok((await svc.download_around_user(h)).is_empty(), "no entry yet")
	var up: Dictionary = await svc.upload_score(h, 12, PackedInt32Array([1, 2, 3]), false)
	ok(up.ok and up.score == 12, "score uploaded")
	up = await svc.upload_score(h, 9, PackedInt32Array([4]), true)
	ok(up.ok and up.score == 12 and not up.changed, "keep_best keeps the higher score")
	up = await svc.upload_score(h, 9, PackedInt32Array([4]), false)
	ok(up.ok and up.score == 9, "newer score replaces")
	var around: Array = await svc.download_around_user(h)
	ok(around.size() == 1 and int(around[0].score) == 9 and around[0].details == [4] and around[0].global_rank == 1, "own entry downloaded")
	ok((await svc.download_range(h, 1, 10)).size() == 1, "range download")
	ok(await svc.upload_score(0, 1) == {"ok": false}, "bad handle refused")
	var bytes := "hello echo".to_utf8_buffer()
	var ugc: int = await svc.share_file("test.bin", bytes)
	ok(ugc != 0, "file shared")
	ok(await svc.attach_ugc(h, ugc), "file attached")
	around = await svc.download_around_user(h)
	ok(int(around[0].ugc_handle) == ugc, "entry carries the file")
	ok(await svc.fetch_ugc(ugc) == bytes, "shared file fetched")
	ok((await svc.fetch_ugc(987654)).is_empty(), "unknown file is empty")
	svc.reload_local()
	ok(await svc.find_leaderboard("test-board") == h, "boards kept after reload")

# ---------- Echoes ----------
class Lcg:
	var a: int
	func _init(s: int) -> void: a = (s * 99991) & 0xFFFFFFFF
	func next() -> float:
		a = (a * 1664525 + 1013904223) & 0xFFFFFFFF
		return float(a) / 4294967296.0

# a simple build bot, as the parity test's: places, upgrades, picks paths, now and then the mine and tower
static func bot(st: Dictionary, r: Lcg, pool: Array) -> void:
	var side = st.sides[0]
	if st.round > 1 and r.next() < 0.5: Sim.upgradeMine(st, 0)
	if r.next() < 0.15: Sim.upgradeTower(st, 0)
	for k in 12:
		var id: String = pool[int(floorf(r.next() * pool.size()))]
		var def: Dictionary = GD.DEF[id]
		if side.gold < float(def.cost): continue
		var q = r.next()
		var rot = 1 + int(q * 10) if q < 0.3 else 0 # one to three turns
		var done = false
		for y in int(GD.CFG.gridH):
			if done: break
			for x in int(GD.CFG.gridW):
				if Sim.canPlace(side, def, x, y, rot):
					Sim.place(st, 0, id, x, y, rot)
					done = true
					break
	for b in side.placed.duplicate():
		if Sim.needsPath(b, b.level): Sim.choosePath(st, 0, b.uid, "A" if r.next() < 0.5 else "B")
		if r.next() < 0.3: Sim.upgrade(st, 0, b.uid, "A" if r.next() < 0.5 else "B")

static func play(st: Dictionary, r: Lcg, pool: Array, each_round: Callable = Callable()) -> void:
	while st.phase != "over" and st.round < 60:
		bot(st, r, pool)
		Sim.startRound(st)
		if each_round.is_valid(): each_round.call(st)
		while st.phase == "combat":
			Sim.tick(st, float(GD.CFG.dt))

var recorded: Dictionary = {}

func test_echo_roundtrip(svc) -> void:
	var store = EchoStore.new(svc)
	store.own_dir = tmp.path_join("echoes")
	var made := 0
	for seed_value in range(11, 31):
		var pool := []
		for i in GD.BUILDINGS.size():
			if i % 6 == seed_value % 6: pool.append(GD.BUILDINGS[i].id)
		pool = pool.slice(0, 6)
		var setup := {"playerIds": pool, "enemy": Sim.rollEnemy(seed_value), "opts": {"ai": {"delay": 2, "mistake": 0.2},
			"player": {"tagBonus": {}, "rules": {}, "towerHp": 0, "towerDmg": 0, "head": {}}}}
		var run := {"pool": pool.map(func(id): return {"id": id, "head": 0}), "relics": [], "tower": {"bought": 0}, "lives": 3}
		var rec := EchoStore.begin({"run_seed": 900000 + seed_value, "node_id": 7, "floor": 2 + seed_value % 3, "strength": EchoStore.strength(run)}, setup)
		var st := Sim.newBattle(setup.playerIds, setup.enemy, setup.opts)
		play(st, Lcg.new(seed_value), pool)
		if st.phase != "over":
			continue
		EchoStore.finish(rec, st.winner == 0)
		var fp := EchoStore.fingerprint(st)
		ok(rec.acts.size() > 0 and rec.rounds.size() == rec.result.rounds, "recorded acts and rounds (seed %d)" % seed_value)
		ok(rec.strength > 0 and rec.id.begins_with("y") and rec.v == EchoStore.rules_version(), "record fields (seed %d)" % seed_value)
		# save it, load it, through JSON like a file from disk or Steam
		var up: Dictionary = await store.upload(rec)
		ok(up.ok and not up.queued, "offline upload keeps it on this device")
		var back = null
		for e in store.load_own():
			if e.id == rec.id: back = e
		ok(back != null, "own Echo loads back (seed %d)" % seed_value)
		var unpacked = EchoStore.unpack(EchoStore.pack(rec))
		ok(unpacked != null and EchoStore.same(unpacked, back), "packed file reads back (seed %d)" % seed_value)
		var c := EchoStore.check(back)
		ok(c.ok, "own Echo replays (seed %d): %s" % [seed_value, c.why])
		ok(c.ok and c.fingerprint == fp and (c.winner == 0) == rec.result.won, "replay ends the same (seed %d)" % seed_value)
		if c.ok and recorded.is_empty():
			recorded = back
		made += 1
	ok(made >= 5, "enough finished battles recorded: %d" % made)
	if recorded.is_empty():
		return
	# TOW_ECHO_DUMP=<file>: write one recorded Echo there, so the demo's src/echo.js can check it too
	if OS.get_environment("TOW_ECHO_DUMP") != "":
		var f := FileAccess.open(OS.get_environment("TOW_ECHO_DUMP"), FileAccess.WRITE)
		f.store_string(JSON.stringify(recorded, "", false, true))
		f.close()
	# replay it as the foe: its base each round is its recorded base, no gold, and the battle is repeatable
	var ids := []
	for i in 6: ids.append(GD.BUILDINGS[(i * 7) % GD.BUILDINGS.size()].id)
	var results := []
	for pass_n in 2:
		var fs := EchoStore.foe_setup(recorded, 77)
		var st := Sim.newBattle(ids, fs.enemy, fs.opts)
		ok(st.sides[1].placed.is_empty() and st.sides[1].gold == 0.0, "Echo side starts empty with no gold")
		var matched := [0]
		play(st, Lcg.new(5), ids, func(s):
			var want = recorded.rounds[mini(s.round, recorded.rounds.size()) - 1]
			var got := Sim.snapshot(s.sides[1])
			if EchoStore.same(got.b, want.b) and int(got.towerLvl) == int(want.towerLvl): matched[0] += 1
			else: ok(false, "Echo base differs in round %d" % s.round))
		ok(matched[0] >= 3, "Echo side matched its record in %d rounds" % matched[0])
		results.append([EchoStore.fingerprint(st), st.winner])
	ok(results[0] == results[1], "Echo battle plays the same twice")

func test_tampering() -> void:
	if recorded.is_empty():
		return
	var base: Dictionary = recorded
	var tamper := {
		"higher level": func(e): e.rounds[e.rounds.size() - 1].b[0][4] += 3,
		"extra building": func(e): e.rounds[e.rounds.size() - 1].b.append(e.rounds[e.rounds.size() - 1].b[0].duplicate()),
		"other result": func(e): e.result.won = not e.result.won,
		"unpaid upgrade": func(e): e.acts.append([e.rounds.size(), "upgrade", 1]),
		"unknown building": func(e): e.playerIds[0] = "nope",
		"old rules": func(e): e.v = "r0-old",
		"no rounds": func(e): e.rounds = [],
		"garbage act": func(e): e.acts.insert(0, [1, "launch"]),
	}
	for what in tamper:
		var e: Dictionary = base.duplicate(true)
		if e.rounds[e.rounds.size() - 1].b.is_empty() and what in ["higher level", "extra building"]:
			continue
		tamper[what].call(e)
		ok(not EchoStore.check(e).ok, "check refuses a changed Echo: " + what)
	ok(EchoStore.unpack(PackedByteArray([1, 2, 3])) == null, "junk file refused")

func test_training() -> void:
	var t0 := Time.get_ticks_msec()
	var tr := EchoStore.training()
	var quick := "--quick" in OS.get_cmdline_user_args()
	ok(EchoStore.rules_version() == EchoStore.data().get("rules"), "Godot game uses the demo's rules version (%s)" % EchoStore.rules_version())
	ok(tr.size() >= 40, "training Echoes loaded: %d" % tr.size())
	var bad := []
	for k in tr.size():
		if quick and k % 4 != 0: continue
		var e: Dictionary = tr[k]
		var c := EchoStore.check(e)
		if not c.ok: bad.append("%s %s" % [e.id, c.why])
	ok(bad.is_empty(), "training Echoes replay in Godot; refused: %s" % ", ".join(bad.slice(0, 5)))
	print("training Echoes: %d of %d checked, %d refused, %d ms" % [tr.size() if not quick else (tr.size() + 3) / 4, tr.size(), bad.size(), Time.get_ticks_msec() - t0])
	# a training Echo as the foe of a battle
	var ec: Dictionary = tr[tr.size() - 1]
	var ids := []
	for i in 6: ids.append(GD.BUILDINGS[i].id)
	var fs := EchoStore.foe_setup(ec, 9)
	var st := Sim.newBattle(ids, fs.enemy, fs.opts)
	play(st, Lcg.new(3), ids)
	ok(st.phase == "over" or st.round >= 60, "battle against a training Echo plays out")

func test_matching(svc) -> void:
	var store = EchoStore.new(svc)
	store.own_dir = tmp.path_join("echoes")
	var tr := EchoStore.training()
	var ec: Dictionary = tr[int(tr.size() / 2)]
	var info := {"floor": int(ec.floor), "strength": int(ec.strength), "run_seed": 1, "taken": [], "seed": 42}
	var m = EchoStore.match_echo(info, tr)
	ok(m != null and absi(int(m.floor) - int(ec.floor)) <= 1, "match finds an Echo near the floor")
	ok(EchoStore.match_echo(info, tr) == m, "match is the same for the same seed")
	info.taken = tr.map(func(e): return e.id)
	ok(EchoStore.match_echo(info, tr) == null, "every Echo already met: no match (enemy AI)")
	info.taken = []
	info.run_seed = int(ec.runSeed)
	m = EchoStore.match_echo(info, [ec])
	ok(m == null, "never an Echo from this run")
	var found = await store.find_echo({"floor": int(ec.floor), "strength": int(ec.strength), "run_seed": 1, "taken": [], "seed": 3})
	ok(found != null and store.last_why == "local pool", "offline find_echo uses the local pool")
	ok(EchoStore.board_name(3) == "echo-v%s-floor03" % EchoStore.rules_version().trim_prefix("r"), "board name " + EchoStore.board_name(3))
	var det := EchoStore.details_for(recorded, 1234) if not recorded.is_empty() else PackedInt32Array()
	if not recorded.is_empty():
		ok(det.size() == EchoStore.DETAIL_COUNT and det.size() <= 64, "detail ints fit a leaderboard entry")
		ok(EchoStore.id_from_details(Array(det)) == recorded.id, "Echo id rebuilt from details: " + recorded.id)
	# upload limit
	store._times = []
	for i in EchoStore.UPLOAD_LIMIT: store._times.append(int(Time.get_unix_time_from_system()))
	ok(not store._slot_free(), "upload limit reached after %d uploads" % EchoStore.UPLOAD_LIMIT)
	store._times = [int(Time.get_unix_time_from_system()) - EchoStore.UPLOAD_WINDOW_S - 1]
	ok(store._slot_free(), "upload slot frees after the window")

static func _wipe(dir: String) -> void:
	var abs_dir := ProjectSettings.globalize_path(dir)
	if not DirAccess.dir_exists_absolute(abs_dir):
		return
	for f in DirAccess.get_files_at(abs_dir):
		DirAccess.remove_absolute(abs_dir.path_join(f))
	for d in DirAccess.get_directories_at(abs_dir):
		_wipe(dir.path_join(d))
	DirAccess.remove_absolute(abs_dir)
