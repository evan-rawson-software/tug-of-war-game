# The Steam achievements (godot/ui/core/achievements.gd): the list and its pictures; each rule, one battle or run that earns it and the nearest one that
# doesn't; real battles' facts; what was played before; offline and then Steam, with a stand-in for it; another player on the same computer; broken files.
extends "res://godot/tests/test.gd"

const A := preload("res://godot/ui/core/achievements.gd")
const Chronicle := preload("res://godot/ui/core/chronicle.gd")
const Fake := preload("res://godot/tests/fake_steam.gd")
const RunBot := preload("res://godot/bots/run_bot.gd")
const DIR := "user://achievements_test"

func battle(o := {}) -> Dictionary:
	return {"floor": 1, "type": "battle", "enemy": "", "won": true, "quit": false, "reloaded": false, "rounds": 12, "kills": 1, "damage": 1, "tower_life_left": 60, "tower_upgrades": 1,
		"overtime": true, "loadout": [], "best_building": "", "per_building": {"h_fire": {"best_level": 9}}}.merged(Chronicle.NO_FACTS).merged({"base": 5, "used": 5}, true).merged(o, true)

func pool(factions: Array, rank := 3) -> Array:
	return factions.map(func(f): return {"building": "h_fire", "head_start": 0, "faction": f, "element": "Fire", "rank": rank})

func record(o := {}) -> Dictionary:
	var r := Chronicle.new_record(Run.newRun(5), 0, false)
	r.merge({"result": "won", "lives_left": 2, "floor_reached": 13, "commander": "magra", "pool": pool(["Orcs", "Orcs"]), "build": {"faction": "Orcs", "element": "Fire"}}, true)
	return r.merged(o, true)

func service(name: String, client = null) -> Node:
	var s: Node = Fake.Service.new()
	s.save_dir = DIR + "/save"; s.local_dir = DIR + "/" + name
	s.reload_local()
	if client != null: Fake.Cloud.sign_in(s, client)
	return s

func wipe(dir: String) -> void:
	if not DirAccess.dir_exists_absolute(dir): return
	for d in DirAccess.get_directories_at(dir): wipe(dir.path_join(d))
	for f in DirAccess.get_files_at(dir): DirAccess.remove_absolute(dir.path_join(f))

func run() -> bool:
	wipe(DIR)
	the_list()
	battles()
	runs()
	real_battles()
	before()
	offline_then_steam()
	two_players()
	broken()
	wipe(DIR)
	return true

func the_list() -> void:
	var ids := A.LIST().map(func(a): return a.id)
	ok(ids.size() <= 100, "a new game may have 100 on Steam")
	var names := {}
	for a in A.LIST():
		ok(a.keys().all(func(k): return k in ["id", "name", "text", "hidden"]) and a.name != "" and a.text.ends_with(".") and a.text.length() <= 60, "%s: a name and one short line" % a.id)
		ok(a.id.to_upper() == a.id and not " " in a.id and not a.id.begins_with("ACH_"), a.id + ": an API name that Valve's test app doesn't know")
		names[a.name] = true
		for kind in ["", "_locked"]:
			var im := Image.load_from_file(ProjectSettings.globalize_path("res://godot/ui/achievements/%s%s.png" % [a.id, kind]))
			ok(im != null and im.get_size() == Vector2i(256, 256), "%s%s: a picture of 256 by 256" % [a.id, kind])
	ok(names.size() == ids.size(), "no name twice")
	# every rule is for one in the list, and every one in the list has a rule
	var e := A.new()
	for c in Run.COMMANDERS(): e._meet("commanders", c.id)
	for f in GD.FACTIONS: e._meet("factions", f)
	var all := e.of_battle(battle({"type": "elite", "bonus": 6, "dare": "duel", "unique": true, "mine": 8, "used": 3, "base": 20, "air": true, "tower_life_left": 1, "overtime": false, "giant": true, "per_building": {"n_ixara": {"best_level": 5}}}), true) \
		+ e.of_battle(battle({"type": "midboss", "full": true})) + e.of_battle(battle({"type": "boss", "tower_upgrades": 0})) + e.of_run(record({"endless": true, "floor_reached": 40})) \
		+ e.of_run(record({"tier": 5, "lives_left": 3, "players": 2, "pool": pool(GD.FACTIONS, 6)})) + e._sets()
	for id in ids: ok(id in all, id + " can be earned")
	for id in all: ok(id in ids, id + " is in the list")
	for id in A.SETS: ok(str(A.need(id)) in A.info(id).text or id == "COMMANDERS_ALL", id + " says how many")
	ok(str(A.TALL) in A.info("THREE_BUILDINGS").text and str(A.WIDE) in A.info("WIDE_BASE").text and str(A.MOTLEY) in A.info("MANY_FACTIONS").text and "%d%%" % Chronicle.COMEBACK in A.info("COMEBACK").text, "the texts have the rules' numbers")

# id, what earns it, and what just doesn't
func battles() -> void:
	for x in [["FIRST_STEP", {}, {"won": false}], ["BEAT_ELITE", {"type": "elite"}, {"type": "battle"}], ["BEAT_MIDBOSS", {"type": "midboss"}, {"type": "boss"}],
			["BONUS_4", {"bonus": 4}, {"bonus": 2}], ["BONUS_6", {"bonus": 6}, {"bonus": 4}], ["WIN_CHALLENGE", {"dare": "oath"}, {}], ["UNIQUE", {"unique": true}, {}],
			["HERO_5", {"per_building": {"n_ixara": {"best_level": 5}}}, {"per_building": {"n_ixara": {"best_level": 4}, "h_fire": {"best_level": 9}}}], ["MINE_5", {"mine": 5}, {"mine": 4}],
			["THREE_BUILDINGS", {"type": "boss", "used": 3}, {"type": "boss", "used": 4}], ["THREE_BUILDINGS", {"type": "elite", "used": 1}, {"type": "battle", "used": 3}],
			["WIDE_BASE", {"base": A.WIDE}, {"base": A.WIDE - 1}], ["ONLY_FLYERS", {"air": true}, {}], ["FULL_HEALTH", {"type": "midboss", "full": true}, {"type": "elite", "full": true}],
			["COMEBACK", {"tower_life_left": 10}, {"tower_life_left": 11}], ["COMEBACK", {"tower_life_left": 0}, {"tower_life_left": 0, "rounds": 0}],
			["BEFORE_OVERTIME", {"type": "elite", "overtime": false}, {"type": "elite"}], ["GIANT_ALLY", {"giant": true}, {}], ["NO_TOWER_UPGRADE", {"type": "boss", "tower_upgrades": 0}, {"type": "midboss", "tower_upgrades": 0}]]:
		ok(x[0] in A.of_battle(battle(x[1])) and not x[0] in A.of_battle(battle(x[2])), "%s: %s, not %s" % x)
		ok(A.of_battle(battle(x[1].merged({"won": false}))).is_empty(), x[0] + ": not when the battle is lost")
	ok("COOP_BATTLE" in A.of_battle(battle(), true) and not "COOP_BATTLE" in A.of_battle(battle()), "co-op")
	var old := battle(); for k in Chronicle.NO_FACTS: old.erase(k)
	ok(A.of_battle(old) == ["FIRST_STEP"], "a battle from before these were noted: %s" % [A.of_battle(old)])

func runs() -> void:
	for x in [["WIN_RUN", {}, {"result": "lost"}], ["FLAWLESS", {"lives_left": 3}, {}], ["TIER_1", {"tier": 1}, {}], ["TIER_5", {"tier": 5}, {"tier": 4}], ["COOP_RUN", {"players": 2}, {}],
			["MANY_FACTIONS", {"pool": pool(GD.FACTIONS.slice(0, A.MOTLEY))}, {"pool": pool(GD.FACTIONS.slice(0, A.MOTLEY - 1) + ["Humans"])}], ["PERFECT_ROLL", {"result": "in_progress", "pool": pool(["Orcs"], 6)}, {"pool": pool(["Orcs"], 5)}],
			["LOOP_2", {"endless": true, "floor_reached": 14}, {"endless": true, "floor_reached": 13}], ["LOOP_4", {"endless": true, "floor_reached": 40}, {"endless": true, "floor_reached": 39}]]:
		ok(x[0] in A.new().of_run(record(x[1])) and not x[0] in A.new().of_run(record(x[2])), "%s: %s, not %s" % [x[0], str(x[1]).left(80), str(x[2]).left(80)])
	# the ones that take several runs
	var e := A.new()
	var all := Run.COMMANDERS().map(func(c): return c.id)
	for i in all.size():
		var new := e.earn(e.of_run(record({"commander": all[i], "build": {"faction": GD.FACTIONS[mini(i, 6)], "element": "Fire"}})) + e.of_run(record({"commander": all[i]})))
		ok(("COMMANDERS_3" in new) == (i == 2) and ("COMMANDERS_ALL" in new) == (i == all.size() - 1), "commander %d: %s" % [i + 1, new])
		ok(("FACTIONS_5" in new) == (i == 4), "main faction %d: %s" % [i + 1, e.met.factions])
	ok(e.progress("COMMANDERS_ALL") == [all.size(), all.size()] and e.progress("WIN_RUN") == null, "how far along")
	e = A.new(); e.of_run(record({"commander": "", "result": "lost"})); ok(e.met.commanders.is_empty(), "nobody counts for nobody")

# what the battle screen notes, from battles that were really fought
func real_battles() -> void:
	var seen := {}
	for s in 4:
		var deck: Array = [["h_fire", "h_earth", "q_parley"], ["e_frost", "de_earth", "b_storm"], ["u_fire", "u_storm", "u_light", "u_earth"], ["n_ixara", "h_fire"]][s]
		var bot := RunBot.new({"tower": 1, "tower_from": 2})
		bot.r = RunBot.Value.Rand.new(s); bot.bot.path_rand = RunBot.Value.Rand.new(s + 7)
		var setup := {"playerIds": deck, "enemy": Sim.rollEnemy(s + 11), "opts": {"ai": {"delay": 5, "mistake": 0.5}, "twists": ["giant"] if s == 0 else []}}
		var st := Sim.newBattle(setup.playerIds, setup.enemy, setup.opts)
		open_all(st.sides[0])
		bot.bot.fight(st, deck, "")
		var x := Chronicle.facts(st, 0)
		var p: Sim.SideState = st.sides[0]
		ok(x.keys().all(func(k): return Chronicle.NO_FACTS.has(k)) and x.size() == Chronicle.NO_FACTS.size(), "the same facts as the blank ones")
		ok(x.base == p.placed.size() and x.used >= x.base and x.mine == p.mine, "deck %d: buildings and mine" % s)
		ok(x.air == (s == 1 and x.used > 0), "deck %d: only flyers %s" % [s, x.air])
		ok(x.unique == p.placed.any(func(b): return b.def.id == "q_parley"), "deck %d: the unique building" % s)
		ok(x.bonus == GD.FACTIONS.map(func(f): return p.lv(f)).max() or x.bonus == GD.ELEMENTS.map(func(f): return p.lv(f)).max(), "deck %d: bonus %d" % [s, x.bonus])
		ok(x.full == (st.sides[0].towerHp >= st.sides[0].towerMaxHp), "deck %d: tower whole" % s)
		ok(x.twists == st.twists.keys(), "its twists")
		for k in x: if x[k]: seen[k] = true
		if s == 0:
			st.giant.asleep = false; st.giant.side = 0
			ok(Chronicle.facts(st, 0).giant and Chronicle.facts(st, 0).giant != x.giant or x.giant, "the giant on your side")
			st.giant.side = 1; ok(not Chronicle.facts(st, 0).giant, "on theirs")
		# and they come through to the record
		var b := Chronicle.battle_summary({"floor": 0, "type": "elite", "enemy": {"name": "x"}}, true, "", [], {"rounds": [], "summary": x.merged({"rounds": 9})})
		ok(x.keys().all(func(k): return b[k] == x[k]), "Run history keeps them")
	ok(seen.has("air") and seen.has("bonus"), "the cases were met: %s" % [seen.keys()])

# Run history from before there were achievements
func before() -> void:
	var s := Chronicle.new_store()
	ok(A.new().load_from(service("none"), s) == [], "a new player has none")
	s.totals.merge({"battles_won": 30, "elites_won": 2, "runs_won": 3, "flawless_wins": 1, "comeback_wins": 0, "top_tier_won": 1, "commanders": {"magra": {"won": 2, "top_tier": 1}, "pell": {"won": 1, "top_tier": 0}, "oren": {"won": 0}},
		"wins_by_faction": {"Orcs": 3}, "endless": {"magra": {"runs": 1, "floor": 20, "won": 9, "seed": 1}}}, true)
	s = JSON.parse_string(JSON.stringify(s))   # as it comes from the file
	wipe(DIR)
	var e := A.new()
	var new := e.load_from(service("old"), s)
	ok(new == ["FIRST_STEP", "BEAT_ELITE", "WIN_RUN", "FLAWLESS", "TIER_1", "LOOP_2"], "from the totals: %s" % [new])
	ok(e.met == {"commanders": ["magra", "pell"], "factions": ["Orcs"]}, "and who won: %s" % e.met)
	ok(A.new().load_from(service("old"), s) == [], "only once")
	wipe(DIR)
	s = Chronicle.new_store()
	var r := record({"commander": "fenja", "pool": pool(["Elves"])}); r.erase("players"); r.pool[0].erase("rank"); r.battles = [battle({"type": "boss", "tower_upgrades": 0})]
	s.runs = [r]
	new = A.new().load_from(service("old"), JSON.parse_string(JSON.stringify(s)))
	ok(new == ["FIRST_STEP", "WIN_RUN", "NO_TOWER_UPGRADE"], "from a run's own record: %s" % [new])
	# clearing the history takes nothing away
	e = A.new()
	e.load_from(service("old"), Chronicle.new_store())
	ok(e.got.size() == 3 and e.met.commanders == ["fenja"], "they stay when the history is cleared")
	# the run in progress, then its end, as main.gd asks
	wipe(DIR)
	var c := Chronicle.new(); c.path = DIR + "/chronicle.json"; c.load_store()
	e = A.new(); e.load_from(service("old"), c.store)
	var run := Run.newRun(77, 0, "magra")
	c.start_run(run)
	ok(e.look(c.store, run) == [], "nothing yet")
	run.at = run.map.floors[0][0].id; run.visited = [run.at]
	c.record_battle(run, Run.node(run, run.at), true, "", [], {"rounds": [], "summary": battle({"bonus": 4})})
	ok(e.look(c.store, run) == ["FIRST_STEP", "BONUS_4"], "a battle won")
	run.pool[0].roll = [int(Run.CFG().rollMax), int(Run.CFG().rollMax)]
	ok(e.look(c.store, run) == ["PERFECT_ROLL"], "a Perfect building, at once")
	run.result = "won"; c.end_run(run)
	ok(e.look(c.store, run) == ["WIN_RUN", "FLAWLESS"], "and the run")
	ok(e.look(c.store, run) == [], "nothing twice")

func offline_then_steam() -> void:
	wipe(DIR)
	var cloud := Fake.Cloud.new()
	var evan := cloud.client("Evan")
	evan.files = {}
	var s := Chronicle.new_store(); s.totals.battles_won = 1
	A.new().load_from(service("pc"), s)
	ok(evan.earned.is_empty(), "earned offline")
	# Valve's test app knows none of ours: it refuses them, and they stay here
	var e := A.new()
	var svc := service("pc", evan)
	ok(e.load_from(svc, s) == [] and e.got.has("FIRST_STEP") and evan.stored == 0, "refused, and kept")
	ok(not svc.shows_achievement("FIRST_STEP"), "so the game shows its own")
	# the real app: the next start hands over what Steam lacks
	evan.defined = A.LIST().map(func(a): return a.id)
	e = A.new(); e.load_from(svc, s)
	ok(evan.earned == ["FIRST_STEP"] and evan.stored == 1, "Steam gets it at the next start: %s" % [evan.earned])
	e.load_from(svc, s)
	ok(evan.stored == 1, "and once")
	s.totals.elites_won = 1
	ok(e._keep(e.earn(["BEAT_ELITE"]), e.met) == ["BEAT_ELITE"] and "BEAT_ELITE" in evan.earned, "a new one goes at once")
	ok(not svc.shows_achievement("BEAT_ELITE"), "without the overlay the game shows its own")
	evan.overlay = true
	ok(svc.shows_achievement("BEAT_ELITE") and not svc.shows_achievement("WIN_RUN"), "with it Steam does")
	# another computer: from the cloud, and from Steam alone
	wipe(DIR + "/save")
	e = A.new()
	ok(e.load_from(svc, Chronicle.new_store()) == [] and e.got.has("BEAT_ELITE"), "the cloud's file")
	wipe(DIR + "/save"); evan.files = {}
	e = A.new()
	ok(e.load_from(svc, Chronicle.new_store()) == [] and e.got.keys().size() == 2, "without it, what Steam has")
	svc.free()

func two_players() -> void:
	wipe(DIR)
	var cloud := Fake.Cloud.new()
	var all := A.LIST().map(func(a): return a.id)
	var evan := cloud.client("Evan"); evan.files = {}; evan.defined = all
	var sam := cloud.client("Sam"); sam.files = {}; sam.defined = all
	var s := Chronicle.new_store(); s.totals.runs_won = 1; s.totals.battles_won = 9; s.totals.commanders = {"magra": {"won": 1, "top_tier": 0}}
	A.new().load_from(service("pc", evan), s)
	ok(evan.earned == ["FIRST_STEP", "WIN_RUN"], "one player's")
	var e := A.new()
	ok(e.load_from(service("pc", sam), s) == [] and sam.earned.is_empty() and e.got.is_empty() and e.met.commanders.is_empty(), "another on the same computer gets nothing of them")
	ok(e._keep(e.earn(["BEAT_ELITE"]), e.met) == ["BEAT_ELITE"] and sam.earned == ["BEAT_ELITE"] and evan.earned.size() == 2, "but what they earn themselves")
	e = A.new()
	ok(e.load_from(service("pc", evan), s) == [] and e.got.keys() == ["FIRST_STEP", "WIN_RUN"] and not "BEAT_ELITE" in evan.earned, "and the first one has their own again")
	# offline it is whoever signed in last
	e = A.new()
	e.load_from(service("pc"), s)
	ok(e.got.has("WIN_RUN") and e.whose == str(evan.id), "offline")

func broken() -> void:
	for text in ["", "{", "[]", "7", "{\"got\": 3, \"met\": []}", "{\"got\": {\"NOPE\": 1, \"WIN_RUN\": \"x\", \"FLAWLESS\": null}, \"met\": {\"commanders\": [\"nobody\", 3, null, \"magra\", \"magra\"], \"factions\": {\"a\": 1}}}"]:
		wipe(DIR)
		var svc := service("pc")
		svc.save_file(A.SLOT, text)
		var e := A.new()
		ok(e.load_from(svc, Chronicle.new_store()) == [] and e.got.is_empty() and e.met.commanders in [[], ["magra"]] and e.met.factions.is_empty(), "nonsense earns nothing: %s (%s)" % [text, e.met])
		svc.free()
