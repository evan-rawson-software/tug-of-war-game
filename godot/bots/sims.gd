# Plays many whole runs with the careful bot and sums them up, to measure balance. It splits the runs over several processes.
# Run: godot --headless --path . -s godot/bots/sims.gd -- [name=value ...]
#   runs=100     how many runs (about 10 seconds each on one core)
#   from=1       the first seed; the same seed always plays the same run
#   jobs=4       processes at a time
#   out=FILE     where every run's record is kept, as JSON (default: user://sims/last.json); more than one FILE,FILE with
#   show=FILE    only sums up records made earlier
#   patch=JSON   other numbers for this test: {"CFG": {...}, "RUN": {...}, "DECK": {...}, "STAR": {"health": 30}, "h_fire": {"cost": 60, "unit": {"hp": 90}}}
#                "COOP": {"laneWiden": 0.4} changes co-op's numbers, "TWISTS": {"fog": {"on": false}} leaves a battle twist out, and "v" changes its numbers
#                "COMMANDERS": {"magra": {"crowns": 140, "v": {"upgrades": 1.3}}} changes a commander's
#   twist=ID     only this battle twist, on every battle that has one; "none" for no twists
#   seen=true    the bot buys by the patched units' new strength too; without it, by their old one (it overspends on a buff it sees)
#   fit=FILE     also works out each building's rating from these runs and saves it (use with random_picks=true, 400 runs or more);
#                copy it into godot/data/building_ratings.json under "ordinary" or "strong"
#   players=N    co-op runs of 2 to 4 players (coop_bot.gd), summed up as the host saw them; 1: alone under co-op's rules, to compare
#                commander=magra,ilvane names each player's ("hadrum," the second led by nobody, one name for all, "mix" at random);
#                good=true best=2 plays as a good team does: by types and bonuses, and the best of four plans in every battle
#   echoes=true  puts training Echoes on the battle stops (left out: as the game has it, ON in echo_store.gd)
# and anything in DEFAULTS of run_bot.gd and smart_bot.gd, such as strong=true, force=h_fire, ban=h_fire, upgrade_to=h_fire, relics=["r_lone"].
extends SceneTree

const GD := preload("res://godot/sim/game_data.gd")
const RunBot := preload("res://godot/bots/run_bot.gd")
const CoopBot := preload("res://godot/bots/coop_bot.gd")
const Jobs := preload("res://godot/bots/jobs.gd")
const SmartBot := preload("res://godot/bots/smart_bot.gd")
const MID := 5     # the mid-run boss's floor, counted from 0
const PIECE := 5   # runs a process plays before the next one starts, so all of them end at about the same time

var a := {"runs": 100, "from": 1, "jobs": 4, "out": "user://sims/last.json", "show": "", "patch": {}, "twist": "", "seen": false, "fit": "", "players": 0}
var bot := {}
var jobs: Jobs
var files := []

static func read_args(into: Dictionary, others: Dictionary) -> String:
	var known: Dictionary = RunBot.DEFAULTS.merged(SmartBot.DEFAULTS)
	for x in OS.get_cmdline_user_args():
		var k := x.get_slice("=", 0)
		var text := x.substr(k.length() + 1)
		var to: Dictionary = into if into.has(k) else others
		var was = into.get(k, known.get(k))
		if was == null or not x.contains("="): return "I don't know " + x
		if was is String: to[k] = text
		else:
			var v = JSON.parse_string(text)
			if v == null: return k + " needs a value like " + JSON.stringify(was)
			to[k] = v
	return ""

static var old_units := {}   # what patch() changed, as it was
# other numbers for a test, merged over game_data.json
static func patch(p: Dictionary) -> String:
	GD.ensure()
	old_units.clear()
	for k in p:
		if GD.DEF.has(k) and GD.DEF[k].get("unit") != null: old_units[k] = GD.DEF[k].unit.duplicate()
		if k == "TWISTS":   # {"fog": {"on": false}}
			for id in p[k]: _merge(preload("res://godot/sim/twists.gd").info(id), p[k][id])
			continue
		if k == "COMMANDERS":   # {"magra": {"crowns": 140, "v": {"upgrades": 1.3}}}
			for c in GD.RUN.COMMANDERS:
				if p[k].has(c.id): _merge(c, p[k][c.id])
			continue
		var to = GD.CFG if k == "CFG" else GD.RUN.RUN_CFG if k == "RUN" else GD.RUN.DECK if k == "DECK" else GD.RUN.STAR if k == "STAR" else GD.RUN.VAT if k == "VAT" else GD.RUN.ENDLESS if k == "ENDLESS" else GD.COOP_CFG if k == "COOP" else GD.DEF.get(k)
		if to == null: return "no building " + k
		_merge(to, p[k])
	return ""
static func _merge(to: Dictionary, from: Dictionary) -> void:
	for k in from:
		if from[k] is Dictionary and to.get(k) is Dictionary: _merge(to[k], from[k])
		else: to[k] = from[k]

func _initialize() -> void:
	a.merge({"piece": ""})
	var why := read_args(a, bot)
	if why == "": why = patch(a.patch)
	if why != "": return stop(why)
	if a.twist != "":
		var elite: bool = a.twist == "none" or preload("res://godot/sim/twists.gd").isElite(a.twist)
		for t in GD.RUN.TWISTS:
			if a.twist == "none" or t.get("elite", false) == elite: t.on = t.id == a.twist   # an elite's own leaves the other battles' as they are, and the other way round
	if a.piece != "": # one of the processes
		var recs := []
		if not a.seen: bot.old_units = old_units
		for s in range(int(a.from), int(a.from + a.runs)): recs.append(CoopBot.new().play(s, int(a.players), bot) if a.players else RunBot.new(bot).play(s))
		FileAccess.open(a.piece, FileAccess.WRITE).store_string(JSON.stringify(recs))
		quit()
	elif a.show != "":
		show_all(a.show.split(","))
	else:
		DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("user://sims"))
		jobs = Jobs.new(int(a.jobs))
		var same := []
		for x in OS.get_cmdline_user_args():
			if x.get_slice("=", 0) not in ["runs", "from", "jobs", "out", "fit"]: same.append(x)
		for s in range(int(a.from), int(a.from + a.runs), PIECE):
			files.append("user://sims/piece-%d-%d.json" % [OS.get_process_id(), s])
			jobs.add("godot/bots/sims.gd", same + ["from=%d" % s, "runs=%d" % mini(PIECE, int(a.from + a.runs) - s), "piece=" + files[-1]])

func stop(why: String) -> void:
	printerr(why)
	quit(1)

func _process(_dt: float) -> bool:
	if jobs == null or not jobs.step(): return false
	if jobs.failed.size(): stop("failed: " + ", ".join(jobs.failed.map(func(j): return j.name)))
	else:
		var recs := []
		for f in files:
			recs.append_array(JSON.parse_string(FileAccess.get_file_as_string(f)))
			DirAccess.remove_absolute(ProjectSettings.globalize_path(f))
		FileAccess.open(a.out, FileAccess.WRITE).store_string(JSON.stringify(recs))
		show_all([a.out])
	jobs = null
	return false

# ---------- the summary ----------
static func share(list: Array, ok: Callable) -> float:
	return 100.0 * list.filter(ok).size() / maxi(1, list.size())
static func avg(list: Array, f: Callable) -> float:
	return list.reduce(func(s, x): return s + float(f.call(x)), 0.0) / maxi(1, list.size())

func show_all(from: Array) -> void:
	var runs := []
	for f in from: runs.append_array(JSON.parse_string(FileAccess.get_file_as_string(f)))
	print("\n".join(summary(runs)))
	if a.fit != "":
		var fitted := fit(runs)
		FileAccess.open(a.fit, FileAccess.WRITE).store_string(JSON.stringify(fitted))
		print("ratings saved in " + a.fit)
	quit()

# the element ring: how often battles are won with an army mostly of one element, and whether the enemy builds what beats yours.
# "beats yours" goes by the element you sent the most of, in battles where the enemy's pool holds one that beats it
static func elements(all: Array) -> Array:
	GD.ensure()
	var six := func(b): return b.el[0].keys().filter(func(k): return GD.ELEMENTS.has(k))   # Aether has no place in the ring
	var l := all.filter(func(b): return b.has("el") and six.call(b).size())
	if l.is_empty(): return []
	var most := func(b): return six.call(b).reduce(func(m, k): return k if m == null or b.el[0][k] > b.el[0][m] else m)
	var out := ["battles won by the element you sent the most of: " + ", ".join(GD.ELEMENTS.map(func(e):
		var x := l.filter(func(b): return most.call(b) == e)
		return "%s %.0f%% of %d" % [e, share(x, func(b): return b.won), x.size()]))]
	for part in [["early", l.filter(func(b): return b.floor < MID)], ["late", l.filter(func(b): return b.floor > MID)]]:
		var can: Array = part[1].filter(func(b): return b.el[2].has(GD.BEATEN_BY[most.call(b)]))
		var gold := func(b, e): return 100.0 * b.el[1].get(e, 0.0) / maxf(1.0, b.el[1].values().reduce(func(s, v): return s + v, 0.0))
		var pool := func(b, e): return 100.0 * b.el[2].count(e) / b.el[2].size()
		out.append("the enemy's pool has what beats your main element in %.0f%% of battles, %s; there it is %.0f%% of its pool and gets %.0f%% of its gold" % [
			100.0 * can.size() / maxi(1, part[1].size()), part[0], avg(can, func(b): return pool.call(b, GD.BEATEN_BY[most.call(b)])), avg(can, func(b): return gold.call(b, GD.BEATEN_BY[most.call(b)]))])
		var bad: Array = part[1].filter(func(b): return b.el[2].has(GD.BEATS[most.call(b)]))
		out.append("  what your main element beats is %.0f%% of its pool where it has it, and gets %.0f%% of its gold" % [
			avg(bad, func(b): return pool.call(b, GD.BEATS[most.call(b)])), avg(bad, func(b): return gold.call(b, GD.BEATS[most.call(b)]))])
	return out

# how relic offers suit the buildings owned when they come, and which events were met and taken
static func offers(runs: Array) -> Array:
	var out := []
	var all := []
	var met := {}
	for x in runs:
		all.append_array(x.get("offers", []))
		for e in x.get("events", []):
			var m: Array = met.get_or_add(e[0], [0, 0])
			m[0] += 1
			m[1] += int(e[1])
	for where in ["elite", "midboss", "first market", "market"]:
		var l := all.filter(func(z): return z.where == where and z.ids.size())
		if l.is_empty(): continue
		var each := []
		for z in l: each.append_array(z.fit)
		out.append("relics offered, %s: %.0f%% have to do with your buildings, %.0f%% help at once; %.0f%% of %d offers have nothing that helps at once, %.0f%% hold your top tag" % [where,
			share(each, func(f): return f[0]), share(each, func(f): return f[1]), share(l, func(z): return not z.fit.any(func(f): return f[1])), l.size(), share(l, func(z): return z.top)])
	for e in GD.RUN.EVENTS:
		var l := []
		for x in runs: l.append_array(x.battles.filter(func(b): return b.get("dare", "") == e.id))
		if l.size(): out.append("%s: %.0f%% of %d won" % [e.name, share(l, func(b): return b.won), l.size()])
	if met.size(): out.append("events met (taken): " + ", ".join(met.keys().map(func(k): return "%s %d (%d)" % [k, met[k][0], met[k][1]])))
	return out

static func summary(runs: Array) -> Array:
	var all := []
	for x in runs: all.append_array(x.battles)
	var early := all.filter(func(b): return b.floor < MID)
	var late := all.filter(func(b): return b.floor > MID)
	var won := func(b): return b.won
	var w := share(runs, func(x): return x.result == "won")
	var out := ["runs won: %.1f%% of %d (within %.1f either way)" % [w, runs.size(), 1.96 * sqrt(w * (100 - w) / maxi(1, runs.size()))],
		"battles won: %.0f%% before the mid-run boss, %.0f%% after it; %d never ended" % [share(early, won), share(late, won), all.filter(func(b): return b.stuck).size()]]
	for kind in ["battle", "elite", "midboss", "boss"]:
		var l := all.filter(func(b): return b.type == kind)
		if l.size(): out.append("  %s: %.0f%% won of %d, %.1f rounds" % [kind, share(l, won), l.size(), avg(l, func(b): return b.rounds)])
	for t in GD.RUN.TWISTS:
		var l := all.filter(func(b): return t.id in b.get("twists", [b.get("twist")]))
		if l.size(): out.append("  %s: %.0f%% won of %d, %.1f rounds" % [t.name, share(l, won), l.size(), avg(l, func(b): return b.rounds)])
	var echoes := all.filter(func(b): return b.get("echo", false))
	if echoes.size(): out.append("  against Echoes: %.0f%% won of %d" % [share(echoes, won), echoes.size()])
	var both := func(name: String, f: Callable): out.append("%s: %.1f early, %.1f late" % [name, avg(early, f), avg(late, f)])
	both.call("rounds", func(b): return b.rounds)
	both.call("buildings placed", func(b): return b.placed[0])
	both.call("the enemy's buildings", func(b): return b.placed[1])
	both.call("highest level", func(b): return b.level[0])
	both.call("the enemy's highest level", func(b): return b.level[1])
	both.call("tiles built on", func(b): return b.tiles[0])
	out.append("overtime in %.0f%% of battles; gold left over %.0f; buildings owned at the end %.1f, places for %.1f" % [share(all, func(b): return b.overtime), avg(all, func(b): return b.gold_left),
		avg(runs, func(x): return x.pool.size()), avg(runs, func(x): return x.size)])
	var bags := runs.filter(func(x): return x.has("cards"))
	if bags.size(): out.append("deck, for each run: %.1f of %.1f buildings seen while it was full, %.1f rewards skipped for that, %.1f buildings sold for a better one, %.1f places bought" % [
		avg(bags, func(x): return x.cards[1]), avg(bags, func(x): return x.cards[0]), avg(bags, func(x): return x.full), avg(bags, func(x): return x.sold), avg(bags, func(x): return x.slots)])
	var paid := runs.filter(func(x): return x.has("spent"))
	if paid.size():
		var on := {}
		for x in paid: for k in x.spent: on[k] = on.get(k, 0.0) + x.spent[k]
		out.append("crowns spent at markets, for each run: %s; %.0f left at the end" % [", ".join(on.keys().map(func(k): return "%s %.0f" % [k, on[k] / paid.size()])), avg(paid, func(x): return x.left)])
	out.append_array(offers(runs))
	var up := all.filter(func(b): return b.get("tower_lvl", 0) > 0)
	if up.size():
		var five := all.filter(func(b): return b.tower_lvl >= int(GD.CFG.towerElementAt))
		out.append("tower upgraded in %.0f%% of battles, to level %d in %.0f%%, of which %.0f%% won: %s" % [100.0 * up.size() / all.size(), int(GD.CFG.towerElementAt), 100.0 * five.size() / all.size(), share(five, won),
			", ".join(GD.ELEMENTS.map(func(el): return "%s %d" % [el, five.filter(func(b): return b.tower_el == el).size()]))])
		var three := all.filter(func(b): return b.get("tower_fa", "") != "")
		if three.size(): out.append("and a faction picked in %.0f%%, of which %.0f%% won: %s" % [100.0 * three.size() / all.size(), share(three, won),
			", ".join(GD.FACTIONS.map(func(f): return "%s %d" % [f, three.filter(func(b): return b.tower_fa == f).size()]))])
	out.append_array(elements(all))
	var saw := runs.filter(func(x): return x.get("aether", [0])[0] > 0)
	out.append("runs offered an Aether building: %.0f%% (%.0f%% of them won); owning one at the end: %.0f%% (%.0f%% won)" % [share(runs, func(x): return x in saw), share(saw, func(x): return x.result == "won"),
		share(runs, func(x): return x.get("aether", [0, 0])[1] > 0), share(runs.filter(func(x): return x.get("aether", [0, 0])[1] > 0), func(x): return x.result == "won")])
	out.append("most Aether buildings in one battle: " + ", ".join(range(4).map(func(n):
		var l := runs.filter(func(x): return mini(3, int(x.get("aether", [0, 0, 0])[2])) == n)
		return "%d%s in %.1f%% of runs (%.0f%% won)" % [n, "+" if n == 3 else "", share(runs, func(x): return x in l), share(l, func(x): return x.result == "won")])))
	for t in [4, 6]: out.append("a bonus of %d in %.0f%% of battles" % [t, share(all, func(b): return b.tags.values().any(func(v): return v >= t))])
	# which building does the most damage in the battles won: few names there means every run plays the same
	var top := {}
	for b in all.filter(won):
		var id = null
		for k in b.by:
			if id == null or b.by[k].dmg > b.by[id].dmg: id = k
		if id != null: top[id] = top.get(id, 0) + 1
	var n: float = maxi(1, top.values().reduce(func(s, v): return s + v, 0))
	var kinds := exp(-top.values().reduce(func(s, v): return s + v / n * log(v / n), 0.0))
	var order := top.keys()
	order.sort_custom(func(x, y): return top[x] > top[y])
	out.append("the top building does %.0f%% of the damage; as many as %.1f buildings share that place: %s" % [100 * avg(all.filter(won), func(b): return b.top_share), kinds,
		", ".join(order.slice(0, 5).map(func(id): return "%s %.0f%%" % [GD.DEF[id].name, 100 * top[id] / n]))])
	out.append("")
	out.append("%-22s %8s %6s %7s %6s" % ["building", "battles", "won", "damage", "level"])
	var rows := []
	for d in GD.BUILDINGS + GD.COMMANDER_BUILDINGS:
		var l := all.filter(func(b): return b.by.has(d.id))
		if l.is_empty(): continue
		rows.append([share(l, won), "%-22s %8d %5.0f%% %6.0f%% %6.1f" % [d.name, l.size(), share(l, won), 100 * avg(l, func(b): return b.by[d.id].dmg / maxf(1.0, b.by.values().reduce(func(s, v): return s + v.dmg, 0.0))),
			avg(l, func(b): return b.by[d.id].level)]])
	rows.sort_custom(func(x, y): return x[0] > y[0])
	return out + rows.map(func(x): return x[1])

# each building's rating: a ridge fit of battle won against the floor, the kind of battle and which buildings were brought
static func fit(runs: Array) -> Dictionary:
	var ids := (GD.BUILDINGS + GD.COMMANDER_BUILDINGS).map(func(b): return b.id)
	var kinds := ["battle", "elite", "midboss", "boss"]
	const FLOORS := 20
	var first := FLOORS + kinds.size()
	var n := first + ids.size()
	var m := []
	for i in n:
		var row := PackedFloat64Array()
		row.resize(n + 1)
		row[i] = 1.0 if i < first else 8.0
		m.append(row)
	for x in runs:
		for b in x.battles:
			var on := [mini(int(b.floor), FLOORS - 1), FLOORS + kinds.find(b.type)]
			for id in b.brought: on.append(first + ids.find(id))
			for i in on:
				for j in on: m[i][j] += 1.0
				if b.won: m[i][n] += 1.0
	for i in n:
		for k in n:
			if k == i: continue
			var f: float = m[k][i] / m[i][i]
			if f != 0.0:
				for j in range(i, n + 1): m[k][j] -= f * m[i][j]
	var c := range(ids.size()).map(func(i): return m[first + i][n] / m[first + i][first + i])
	var mid := avg(c, func(v): return v)
	var out := {}
	for i in ids.size(): out[ids[i]] = snappedf(c[i] - mid, 0.001)
	return out
