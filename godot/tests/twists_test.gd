# Checks the battle twists (sim/twists.gd): where a run puts them, that each can be left out, that a battle passes them on, and what
# each one does to both sides alike. Also that a run without them is the run it was.
extends "res://godot/tests/test.gd"

const Twists := preload("res://godot/sim/twists.gd")
const Bot := preload("res://godot/bots/value_bot.gd")
const Smart := preload("res://godot/bots/smart_bot.gd")
const Coop := preload("res://godot/run/coop.gd")
const Session := preload("res://godot/net/coop_session.gd")

func battle(ids: Array, mine := ["h_fire", "h_earth", "o_earth"]) -> Dictionary:
	return Sim.newBattle(mine, Sim.rollEnemy(5), {"twists": ids})
func nums(id: String) -> Dictionary: return Twists.info(id).v

# places a building of side si wherever it fits and returns it
func put(st: Dictionary, id: String, at = null, si := 0) -> Sim.Building:
	st.sides[si].gold = 1e6
	if at == null: at = Bot.spot(st.sides[si], GD.DEF[id])
	return Sim.place(st, si, id, at[0], at[1], at[2])

func strip(map: Dictionary) -> String:
	var m: Dictionary = map.duplicate(true)
	for row in m.floors: for n in row: if n.get("enemy") != null: n.enemy.modifier = null; n.enemy.erase("second")
	return JSON.stringify(m)

func run() -> bool:
	GD.ensure()
	var all: Array = GD.RUN.TWISTS
	_map(all)
	_battles()
	_whole(all)
	return true

func _map(all: Array) -> void:
	var ids := all.map(func(t): return t.id)
	ok(ids.size() >= 8 and all.all(func(t): return t.name != "" and t.text != "" and t.text.length() < 75), "every twist has a name and a short text")
	var repeats := 0
	var fights := 0
	for s in 40:
		var r := Run.newRun(900 + s)
		var act := 1
		for row in r.map.floors:
			var here := {}
			for n in row:
				var tw = Run.twist(n)
				if n.type == "midboss":   # Split Lane is his, and only his
					ok(tw != null and tw.id == "riven", "the mid-run boss splits the lane")
					continue
				var own: bool = n.type == "elite" and Twists.pool(true).size() > 0   # elites have their own, in act one too (elite_fights_test.gd)
				if own:
					ok(tw != null and tw.id in Twists.pool(true), "seed %d floor %d: an elite has one of its own" % [s, n.floor])
					continue
				ok((tw != null) == (act == 2 and n.type in ["battle", "elite"]), "seed %d floor %d: a twist on every fight of act two and nowhere else" % [s, n.floor])
				if tw == null: continue
				ok(tw.on, "only twists that are on are dealt")
				ok(not here.has(tw.id), "two stops of one floor have different twists")
				here[tw.id] = true
				fights += 1
				for m in n.next:
					var t2 = Run.twist(Run.node(r, m))
					if t2 != null and t2.id == tw.id: repeats += 1
			if row[0].type == "midboss": act = 2
		ok(strip(r.map) == strip(Run.newRun(900 + s).map), "the same seed gives the same map")
	ok(repeats == 0, "%d of %d fights are followed by the same twist" % [repeats, fights])
	# an off switch each, and all of them off leaves the rest of the map as it is
	var with := Run.newRun(77)
	var was := all.map(func(t): return t.on)
	all[0].on = false
	var less := Run.newRun(77)
	ok(less.map.floors.all(func(row): return row.all(func(n): return Run.twist(n) == null or Run.twist(n).id != all[0].id and n.enemy.get("second") != all[0].id)), "a twist that is off is not dealt")
	for t in all: t.on = false
	var none := Run.newRun(77)
	ok(none.map.floors.all(func(row): return row.all(func(n): return Run.twist(n) == null or n.type == "midboss")), "all off: no twists but the mid-run boss's own")
	ok(strip(with.map) == strip(none.map) and with.rng == none.rng and JSON.stringify(with.shop) == JSON.stringify(none.shop), "twists change nothing else in a run")
	for i in all.size(): all[i].on = was[i]
	# the battle gets the stop's twist, in co-op too; an Echo's battle doesn't
	var stop = null
	for row in with.map.floors: for n in row: if stop == null and Run.twist(n) != null: stop = n
	with.shop = null
	for id in ["h_fire", "h_earth"]: Run.addToPool(with, id)
	with.at = stop.id; with.phase = "loadout"
	var setup: Dictionary = Run.battleSetup(with, with.pool.map(func(e): return e.key))
	ok(setup.opts.twists == [stop.enemy.modifier] and Sim.newBattle(setup.playerIds, setup.enemy, setup.opts).twists.has(stop.enemy.modifier), "the stop's twist reaches its battle")
	var old: Dictionary = JSON.parse_string(JSON.stringify(stop))
	old.enemy.erase("modifier")
	ok(Run.twist(old) == null, "a run saved before there were twists has none")
	old.enemy.modifier = "gone"
	ok(Run.twist(old) == null and Sim.newBattle(["h_fire"], Sim.rollEnemy(3), {"twists": ["gone"]}).twists.is_empty(), "a twist that has left the game is dropped")
	stop.echo = {"name": "Someone"}
	ok(Run.twist(stop) == null, "no twist where an Echo stands")
	var c := Coop.newCoop(5, ["A", "B"])
	ok(c.map.floors.any(func(row): return row.any(func(n): return Run.twist(n) != null)), "co-op maps have twists")

func _battles() -> void:
	var plain := battle([])
	# Tight Quarters
	var st := battle(["tight"])
	for s in st.sides: ok(s.unlocked.size() == 9 and s.unlocked.has(Vector2i(3, 3)), "Tight Quarters: 9 tiles in the middle")
	Sim.setUnlocked(st.sides[0], 3)
	ok(st.sides[0].unlocked.size() == 9 + 2 * int(GD.CFG.unlockPerRound), "Tight Quarters: the base still grows")
	Sim.setUnlocked(st.sides[0], 40)
	ok(st.sides[0].unlocked.size() == int(GD.CFG.gridW * GD.CFG.gridH) and GD.START_CELLS.size() == 36, "Tight Quarters: to the whole base")
	_ley_line()
	# Thick Fog and Rust Moon, on both sides' units
	st = battle(["fog", "rust"], ["h_fire", "e_storm"])
	put(st, "h_fire"); put(st, "e_storm")
	Sim.startRound(st)
	ok(st.units.size() > 2 and st.units.any(func(u): return u.side == 1), "both sides sent units")
	ok(st.units.all(func(u): return u.rng <= nums("fog").range and u.at == "Unarmored"), "Thick Fog and Rust Moon together: short reach and no armor")
	ok(Sim.effectiveSpec(st.sides[0], st.sides[0].placed[0]).rng == nums("fog").range, "Thick Fog: the console says so too")
	ok(GD.DEF.h_fire.unit.rng > nums("fog").range and GD.DEF.h_fire.unit.at != "Unarmored", "a twist leaves the building's own numbers alone")
	# Scorched Ground
	st = battle(["scorch"])
	Sim.startRound(st)
	st.units.clear(); Sim.indexUnits(st)
	var spec := {"name": "Test", "kind": "melee", "hp": 1000.0, "dmg": 0.0, "ivl": 1.0, "rng": 2.0, "spd": 0.0, "dt": "Slashing", "at": "Medium", "traits": {}}
	var a := Sim.makeUnit(st, 0, spec, 50, null, null, null, false, 0)
	var b := Sim.makeUnit(st, 1, spec, 58, null, null, null, false, 0)
	var out := Sim.makeUnit(st, 0, spec, 30, null, null, null, false, 0)
	var fly := Sim.makeUnit(st, 0, spec.merged({"kind": "flying"}, true), 50, null, null, null, false, 5)
	for i in 41: Sim.tick(st, 0.05)
	ok(a.hp < 1000 and near(a.hp, b.hp) and absf(1000 - a.hp - 2000 * nums("scorch").hp) < 21, "Scorched Ground: burns both sides alike (%s left)" % a.hp)
	ok(out.hp == 1000 and fly.hp == 1000, "Scorched Ground: not off the strip, and not flyers")
	# Masons' Strike
	st = battle(["strike"])
	var m := put(st, "h_earth")
	ok(near(Sim.upgradeCost(st.sides[0], m), nums("strike").cost * Sim.upgradeCost(plain.sides[0], m)), "Masons' Strike: dearer upgrades")
	# Empty Veins
	st = battle(["veins"])
	ok(st.sides[0].gold == GD.CFG.startGold + nums("veins").gold and Sim.mineCost(st.sides[0]) == null and not Sim.upgradeMine(st, 0), "Empty Veins: more gold, no mine")
	ok(st.sides[1].placed.size() > plain.sides[1].placed.size() and st.sides[1].mine == 0, "Empty Veins: the enemy spends its gold at once")
	# Restless Dead
	st = battle(["restless"])
	Sim.startRound(st)
	var u := Sim.makeUnit(st, 0, spec, 50, null, null, null, false, 0)
	Sim.kill(st, u, null, null)
	var sk: Sim.Unit = st.units[-1]
	ok(sk.name == "Skeleton" and sk.side == 1 and sk.hp == nums("restless").hp and sk.dmg == nums("restless").dmg, "Restless Dead: a skeleton for the other side")
	var n: int = st.units.size()
	Sim.kill(st, sk, null, null)
	ok(st.units.size() == n, "Restless Dead: a skeleton stays down")
	# Gathered Banners
	st = battle(["banners"])
	put(st, "h_earth")
	ok(st.sides[0].counts == {"Humans": 2, "Earth": 2} and st.sides[0].lv("Humans") == 2 and st.sides[1].counts.values().min() >= 2, "Gathered Banners: one counts as two, for both sides")
	# Crumbling Walls
	st = battle(["crumble"])
	for i in 2: ok(st.sides[i].towerHp == plain.sides[i].towerHp * nums("crumble").life and st.sides[i].towerMaxHp == plain.sides[i].towerMaxHp, "Crumbling Walls: both towers start hurt")

# whole battles under each twist end, and come out the same twice (co-op needs that)
# the Ley Line: its row comes from the enemy's seed, is the same for every side, and both the enemy and the test player build toward it
func _ley_line() -> void:
	var dmg: float = GD.DEF.h_earth.unit.dmg
	var seen := {}
	for i in 60:
		var enemy: Dictionary = Sim.rollEnemy(5)
		enemy.seed = 5000 + i * 77
		var st := Sim.newBattle(["h_earth"], enemy, {"twists": ["ley"]})
		var row: int = st.twists.ley.row
		seen[row] = seen.get(row, 0) + 1
		var sent: Dictionary = JSON.parse_string(JSON.stringify(enemy))   # as a save or a co-op player gets it
		ok(Sim.newBattle(["h_fire"], sent, {"twists": ["rust", "ley"]}).twists.ley.row == row, "Ley Line: the same seed lights the same row")
		if seen[row] > 1: continue
		for si in 2:
			var side: Sim.SideState = st.sides[si]
			ok(side.twists.ley.row == row, "Ley Line: one row for both sides")
			side.loadout = st.sides[0].loadout; side.placed = []; side.cells = {}
			Sim.setUnlocked(side, 40)
			var mine = Smart.spot(side, GD.DEF.h_earth, null)
			ok(Sim.onLey(side, Smart.ghost(GD.DEF.h_earth, mine)), "Ley Line: the test player builds on row %d" % row)
			var on := put(st, "h_earth", mine, si)
			ok(near(Sim.effectiveSpec(side, on).dmg, dmg * (1 + nums("ley").dmg)), "Ley Line: more damage on row %d" % row)
			Sim.sell(st, si, on.uid)
			ok(near(Sim.effectiveSpec(side, put(st, "h_earth", [1, 4 if row < 3 else 0, 0], si)).dmg, dmg), "Ley Line: not away from row %d" % row)
		Sim.setUnlocked(st.sides[0], 3)
		ok(range(1, 6).all(func(x): return st.sides[0].unlocked.has(Vector2i(x, row))), "Ley Line: row %d is open by round 3" % row)
		ok(st.sides[0].unlocked.size() == GD.START_CELLS.size() + 2 * int(GD.CFG.unlockPerRound), "Ley Line: no more tiles than usual")
		st.sides[1].placed = []; st.sides[1].cells = {}
		var at = EnemyAi.aiSpot(st, GD.DEF.h_earth)
		ok(Sim.onLey(st.sides[1], Smart.ghost(GD.DEF.h_earth, [at.x, at.y, at.z])), "Ley Line: the enemy builds on row %d" % row)
	ok(seen.size() == nums("ley").rows.size(), "Ley Line: every one of its rows comes up")
	ok(nums("ley").rows.all(func(y): return absi(int(y) - 3) >= 2), "Ley Line: never the middle three, where the bonus comes for free")
	ok(not nums("ley").has("row"), "Ley Line: a battle leaves the game's numbers alone")

func _whole(all: Array) -> void:
	for t in all:
		var ids := ["h_fire", "h_earth", "o_earth", "e_fire", "d_storm"]
		var l := range(2).map(func(_k): return [battle([t.id], ids), Bot.Rand.new(3)])
		for x in l: Bot.fight(x[0], x[1], ids, 9)
		ok(Session.battle_hash(l[0][0]) == Session.battle_hash(l[1][0]), t.name + ": the same battle twice")
		Bot.fight(l[0][0], l[0][1], ids, 40)
		ok(l[0][0].phase == "over", "%s: the battle ends (round %d)" % [t.name, l[0][0].round])
