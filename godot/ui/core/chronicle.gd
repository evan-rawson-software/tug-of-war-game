# Run history (docs/chronicle.md): every run and lifetime totals, in user://chronicle.json with the
# demo's format (snake_case keys, format "tugofwar.chronicle", version 1). It only watches: the router calls
# start_run, record_battle, end_run and add_time; nothing here changes a run.
# Battle stats (kills, damage, tower life, overtime, per building) come from the battle screen: if the record it
# returns holds a "summary" with the BattleRecord fields, they are used; otherwise only rounds and the loadout are known.
extends RefCounted

const GD := preload("res://godot/sim/game_data.gd")
const Sim := preload("res://godot/sim/sim.gd")
const Run := preload("res://godot/run/run.gd")
const PATH := "user://chronicle.json"
const VERSION := 1
const KEEP_RUNS := 100
const COMEBACK := 10

var store := {}
var path := PATH      # tests point this somewhere else

static func blank_totals() -> Dictionary:
	return {"runs_started": 0, "runs_won": 0, "runs_lost": 0, "runs_abandoned": 0,
		"battles_won": 0, "battles_lost": 0, "battles_quit": 0, "elites_won": 0, "bosses_beaten": 0,
		"kills": 0, "damage": 0, "crowns_earned": 0, "relics_found": 0, "tower_upgrades": 0, "play_seconds": 0,
		"best_floor": 0, "fastest_win_seconds": 0, "win_streak": 0, "best_win_streak": 0,
		"flawless_wins": 0, "top_tier_won": 0, "overtime_wins": 0, "comeback_wins": 0, "max_building_level": 0,
		"wins_by_faction": {}, "wins_by_element": {}, "commanders": {}, "endless": {}, "buildings": {}}

static func new_store() -> Dictionary:
	return {"format": "tugofwar.chronicle", "version": VERSION, "runs": [], "active": null, "totals": blank_totals()}

func load_store() -> Dictionary:
	var s = null
	if FileAccess.file_exists(path):
		s = JSON.parse_string(FileAccess.get_file_as_string(path))
	if typeof(s) != TYPE_DICTIONARY or s.get("format") != "tugofwar.chronicle":
		store = new_store()
	else:
		var t := blank_totals()
		t.merge(s.get("totals", {}), true)
		store = {"format": "tugofwar.chronicle", "version": VERSION, "runs": s.get("runs", []) if typeof(s.get("runs")) == TYPE_ARRAY else [], "active": s.get("active"), "totals": t}
	return store

func save() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(path.get_base_dir()))
	var f := FileAccess.open(path, FileAccess.WRITE)
	if f:
		f.store_string(JSON.stringify(store))

func clear_all() -> void:
	store = new_store()
	save()

static func iso(ms: int) -> String:
	return Time.get_datetime_string_from_unix_time(int(ms / 1000)) + "Z"

static func now_ms() -> int:
	return int(Time.get_unix_time_from_system() * 1000.0)

static func base_of(id) -> String:
	return str(id).get_slice("#", 0)

static func _floor_of(run: Dictionary, id) -> int:
	for row in run.map.floors:
		for n in row:
			if int(n.id) == int(id): return int(n.floor)
	return -1

static func _most_of(pool: Array, field: String) -> String:
	var c := {}
	var best := ""
	var n := 0
	for p in pool:
		c[p[field]] = int(c.get(p[field], 0)) + 1
		if c[p[field]] > n:
			n = c[p[field]]; best = p[field]
	return best

static func new_record(run: Dictionary, now: int, partial: bool) -> Dictionary:
	return {"id": "run-%d-%d" % [int(run.seed), now], "seed": int(run.seed), "mode": "solo", "players": 1, "tier": int(run.get("tier", 0)), "commander": str(run.get("commander", "")), "endless": bool(run.get("endless", false)), "partial": partial,
		"started_at": iso(now), "ended_at": "", "play_seconds": 0, "result": "in_progress", "end_reason": "",
		"floor_reached": 0, "floors_total": 0 if run.get("endless", false) else run.map.floors.size(),
		"battles_won": 0, "battles_lost": 0, "elites_won": 0, "elites_fought": 0, "boss_fought": false,
		"lives_left": int(run.lives), "crowns_earned": 0, "relics": [], "kills": 0, "damage": 0, "tower_upgrades": 0, "overtime_battles": 0,
		"build": {"faction": "", "element": ""}, "pool": [], "buildings": {}, "battles": []}

static func snapshot(rec: Dictionary, run: Dictionary) -> void:
	rec.lives_left = int(run.lives)
	rec.crowns_earned = int(run.get("stats", {}).get("crownsEarned", 0))
	rec.relics = run.relics.duplicate()
	rec.pool = run.pool.map(func(p): return {"building": p.id, "head_start": int(p.get("head", 0)), "faction": p.faction, "element": p.element, "rank": Run.rollRank(p.get("roll"))})
	rec.build = {"faction": _most_of(run.pool, "faction"), "element": _most_of(run.pool, "element")}
	var f := -1
	for id in run.visited:
		f = maxi(f, _floor_of(run, id))
	rec.floor_reached = int(run.get("climbed", 0)) + f + 1   # an Endless run's floors count on from map to map

# what a battle was like for the player of side `me`, which the achievements go by (achievements.gd); added 2027-01-02, so older records have none of it
const NO_FACTS := {"base": 0, "used": 0, "bonus": 0, "mine": 0, "air": false, "unique": false, "full": false, "giant": false, "dare": "", "twists": []}
static func facts(st: Dictionary, me: int) -> Dictionary:
	var p: Sim.SideState = st.sides[me]
	var tower: Sim.SideState = st.sides[0]
	var fought: Array = Sim.owned(p) + p.sold   # sold ones had fought
	var spawners := fought.filter(func(b): return b.def.kind == "spawner")
	return {"base": p.placed.size(), "used": fought.size(), "mine": p.mine,
		"bonus": (GD.FACTIONS + GD.ELEMENTS).reduce(func(m, tag): return maxi(m, p.lv(tag)), 0),
		"air": not spawners.is_empty() and spawners.all(func(b): return b.def.unit.kind == "flying"),
		"unique": p.placed.any(func(b): return b.def.get("unique", false)),
		"full": tower.towerHp > 0 and tower.towerHp >= tower.towerMaxHp,
		"giant": st.has("giant") and not st.giant.asleep and st.giant.side == 0,
		"dare": str(p.dare) if p.dare != null else "", "twists": st.twists.keys()}

# one battle: what the battle screen reported (record.summary), else what the run knows
static func battle_summary(node: Dictionary, won: bool, how: String, loadout: Array, record) -> Dictionary:
	var b := {"floor": int(node.floor) + 1, "type": node.type, "enemy": node.echo.name if node.get("echo") != null else (node.enemy.name if node.get("enemy") != null else ""),
		"won": won, "quit": how == "quit", "reloaded": how == "reload", "rounds": 0, "kills": 0, "damage": 0, "tower_life_left": 0,
		"tower_upgrades": 0, "overtime": false, "loadout": loadout.map(func(x): return base_of(x)), "best_building": "", "per_building": {}}
	b.merge(NO_FACTS, true)
	if typeof(record) == TYPE_DICTIONARY:
		if typeof(record.get("rounds")) == TYPE_ARRAY:
			b.rounds = record.rounds.size()
		var s = record.get("summary")
		if typeof(s) == TYPE_DICTIONARY:
			for k in s:
				if b.has(k) and k not in ["floor", "type", "enemy", "won", "quit", "reloaded"]:
					b[k] = s[k]
	return b

func _add_building(t: Dictionary, id: String, f: Dictionary) -> void:
	if not t.buildings.has(id):
		t.buildings[id] = {"brought": 0, "wins_with": 0, "kills": 0, "damage": 0, "runs": 0}
	for k in f:
		t.buildings[id][k] = int(t.buildings[id].get(k, 0)) + int(f[k])

func start_run(run: Dictionary) -> void:
	var now := now_ms()
	if store.active != null and int(store.active.seed) != int(run.seed):
		_close(store.active, "abandoned", "new_run", now)
	if store.active != null and int(store.active.seed) == int(run.seed):
		return
	store.active = new_record(run, now, false)
	store.totals.runs_started += 1
	save()

func _active_for(run: Dictionary, now: int) -> Dictionary:
	if store.active != null and int(store.active.seed) == int(run.seed):
		return store.active
	if store.active != null:
		_close(store.active, "abandoned", "new_run", now)
	store.active = new_record(run, now, true)
	store.totals.runs_started += 1
	return store.active

# call after Run.finishBattle with the node fought; how: "" (played out), "quit" or "reload"
func record_battle(run: Dictionary, node: Dictionary, won: bool, how: String, loadout: Array, record = null) -> void:
	var now := now_ms()
	var rec := _active_for(run, now)
	var t: Dictionary = store.totals
	var b := battle_summary(node, won, how, loadout, record)
	b.floor += int(run.get("climbed", 0))
	rec.battles.append(b)
	if won: rec.battles_won += 1
	else: rec.battles_lost += 1
	if node.type == "elite":
		rec.elites_fought += 1
		if won:
			rec.elites_won += 1; t.elites_won += 1
	if node.type == "boss":
		rec.boss_fought = true
		if won and rec.get("endless", false): t.bosses_beaten += 1   # a normal run's counts when the run is won
	rec.kills += int(b.kills); rec.damage += int(b.damage); rec.tower_upgrades += int(b.tower_upgrades)
	if b.overtime: rec.overtime_battles += 1
	if won: t.battles_won += 1
	else: t.battles_lost += 1
	if b.quit: t.battles_quit += 1
	t.kills += int(b.kills); t.damage += int(b.damage); t.tower_upgrades += int(b.tower_upgrades)
	if won and b.overtime: t.overtime_wins += 1
	if won and typeof(record) == TYPE_DICTIONARY and record.get("summary") != null and int(b.tower_life_left) <= COMEBACK: t.comeback_wins += 1
	for id in b.loadout:
		if not rec.buildings.has(id):
			rec.buildings[id] = {"brought": 0, "kills": 0, "damage": 0, "best_level": 0}
		var first: bool = int(rec.buildings[id].brought) == 0
		rec.buildings[id].brought += 1
		_add_building(t, id, {"brought": 1, "wins_with": 1 if won else 0, "runs": 1 if first else 0})
	for id in b.per_building:
		var x: Dictionary = b.per_building[id]
		if not rec.buildings.has(id):
			rec.buildings[id] = {"brought": 0, "kills": 0, "damage": 0, "best_level": 0}
		rec.buildings[id].kills += int(x.get("kills", 0)); rec.buildings[id].damage += int(x.get("damage", 0))
		rec.buildings[id].best_level = maxi(int(rec.buildings[id].best_level), int(x.get("best_level", 0)))
		_add_building(t, id, {"kills": int(x.get("kills", 0)), "damage": int(x.get("damage", 0))})
		t.max_building_level = maxi(int(t.max_building_level), int(x.get("best_level", 0)))
	snapshot(rec, run)
	save()

# a run that was won goes on in Endless (Run.goOn): the same record is open again, and ends as won however far it gets. What the totals
# have of it already is kept in `counted`, so that only the rest is added when it ends
func go_on(run: Dictionary) -> void:
	var now := now_ms()
	if store.active != null: _close(store.active, "abandoned", "new_run", now)
	var at: int = range(store.runs.size()).filter(func(i): return int(store.runs[i].seed) == int(run.seed) and store.runs[i].result == "won").reduce(func(a, i): return i if a < 0 else a, -1)
	var rec: Dictionary = store.runs.pop_at(at) if at >= 0 else new_record(run, now, true)   # the history was cleared since
	if at < 0: snapshot(rec, run)
	rec.merge({"endless": true, "won": true, "floors_total": 0, "result": "in_progress", "end_reason": "", "ended_at": "",
		"counted": {"crowns": int(rec.crowns_earned), "relics": rec.relics.size(), "seconds": int(rec.play_seconds)}}, true)
	store.active = rec
	save()

func _close(rec: Dictionary, result: String, reason: String, now: int) -> void:
	var t: Dictionary = store.totals
	var had: Dictionary = rec.get("counted", {})
	rec.erase("counted")
	if rec.get("won", false): result = "won"
	rec.result = result; rec.end_reason = reason; rec.ended_at = iso(now)
	t.crowns_earned += int(rec.crowns_earned) - int(had.get("crowns", 0)); t.relics_found += rec.relics.size() - int(had.get("relics", 0)); t.play_seconds += int(rec.play_seconds) - int(had.get("seconds", 0))
	if rec.get("endless", false): _endless(t, rec)   # no run won or lost, and no streak: it can only end one way
	elif result == "won":
		t.runs_won += 1; t.win_streak += 1; t.best_win_streak = maxi(int(t.best_win_streak), int(t.win_streak)); t.bosses_beaten += 1
		if int(rec.lives_left) >= 3: t.flawless_wins += 1
		t.top_tier_won = maxi(int(t.top_tier_won), int(rec.get("tier", 0)))
		if str(rec.get("commander", "")) != "":   # progress.gd reads these back when its own file is lost
			var led: Dictionary = t.commanders.get(rec.commander, {"won": 0, "top_tier": 0})
			t.commanders[rec.commander] = {"won": int(led.won) + 1, "top_tier": maxi(int(led.top_tier), int(rec.get("tier", 0)))}
		if int(rec.play_seconds) > 0 and (int(t.fastest_win_seconds) == 0 or int(rec.play_seconds) < int(t.fastest_win_seconds)):
			t.fastest_win_seconds = int(rec.play_seconds)
		if rec.build.faction != "": t.wins_by_faction[rec.build.faction] = int(t.wins_by_faction.get(rec.build.faction, 0)) + 1
		if rec.build.element != "": t.wins_by_element[rec.build.element] = int(t.wins_by_element.get(rec.build.element, 0)) + 1
	else:
		t.win_streak = 0
		if result == "lost": t.runs_lost += 1
		else: t.runs_abandoned += 1
	if not rec.get("endless", false): t.best_floor = maxi(int(t.best_floor), int(rec.floor_reached))
	store.runs.push_front(rec)
	if store.runs.size() > KEEP_RUNS: store.runs.resize(KEEP_RUNS)
	if is_same(store.active, rec): store.active = null

# the best Endless run of its commander, by the floor and then the battles won (progress.gd reads these back when its own file is lost)
func _endless(t: Dictionary, rec: Dictionary) -> void:
	var was: Dictionary = t.endless.get(rec.commander, {"runs": 0, "floor": 0, "won": 0, "seed": 0})
	was.runs = int(was.runs) + 1
	if int(rec.floor_reached) > int(was.floor) or int(rec.floor_reached) == int(was.floor) and int(rec.battles_won) > int(was.won):
		was.merge({"floor": int(rec.floor_reached), "won": int(rec.battles_won), "seed": int(rec.seed)}, true)
	t.endless[rec.commander] = was

func end_run(run: Dictionary) -> void:
	if not store.runs.is_empty() and int(store.runs[0].seed) == int(run.seed) and store.active == null:
		return
	var now := now_ms()
	var rec := _active_for(run, now)
	snapshot(rec, run)
	var reason := ("boss_won" if run.result == "won" else "boss_lost") if rec.boss_fought and not rec.get("endless", false) else "no_lives"
	_close(rec, "won" if run.result == "won" else "lost", reason, now)
	save()

func add_time(seed_v, sec: int) -> void:
	if store.active != null and int(store.active.seed) == int(seed_v):
		store.active.play_seconds += sec
