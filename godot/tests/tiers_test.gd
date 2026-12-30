# The difficulty tiers (RUN.TIERS): the normal game is untouched, each tier's rule does what it says, whole runs on the top tier
# survive saving, and what a player has unlocked outlives old, lost and broken files.
extends "res://godot/tests/test.gd"

const Value := preload("res://godot/bots/value_bot.gd")
const RunBot := preload("res://godot/bots/run_bot.gd")
const Progress := preload("res://godot/ui/core/progress.gd")
const Chronicle := preload("res://godot/ui/core/chronicle.gd")

class Files extends Node:   # stands in for SteamService
	var cloud := ""
	var disk := ""
	func load_file(_slot) -> String: return cloud if cloud != "" else disk
	func load_local(_slot) -> String: return disk
	func save_file(_slot, text: String) -> bool:
		cloud = text; disk = text
		return true

func run() -> bool:
	return _normal() and _foes() and _spoils() and _weight() and _sight() and _wild() and _twin() and _whole_runs() and _progress()

func fights(r: Dictionary, type: String) -> Array:
	var out := []
	for row in r.map.floors: out.append_array(row.filter(func(n): return n.type == type))
	return out

# puts a run in front of a stop, with these buildings
func at_stop(r: Dictionary, n: Dictionary, ids: Array) -> void:
	r.slots = 40
	r.pool = []
	for id in ids: ok(Run.addToPool(r, id) != null, "room for " + id)
	r.shop = null
	r.at = n.id
	r.phase = "loadout"

func _normal() -> bool:
	for s in 40:
		var a := Run.newRun(s)
		ok(Run.tierOf(a) == 0 and not a.has("tier") and Run.deckSize(a) == int(Run.DECK().size) and a.map.floors.all(func(row): return row.all(func(n): return Run.twists(a, n).size() < 2)), "a normal run has no tier")
		var b := Run.newRun(s, 5)
		for n in fights(b, "elite") + fights(b, "midboss"): n.enemy.erase("relic")
		ok(JSON.stringify(a.map) == JSON.stringify(b.map) and JSON.stringify(a.shop) == JSON.stringify(b.shop), "a tier changes neither the map nor the first shop")
	var old := Run.newRun(3)
	for n in fights(old, "midboss"):
		at_stop(old, n, ["h_fire", "h_earth"])
		var setup: Dictionary = Run.battleSetup(old, old.pool.map(func(e): return e.key))
		ok(not setup.opts.ai.has("sight") and not setup.opts.enemy.has("tagBonus") and setup.opts.enemy.rules.size() == 1, "a normal battle has no tier rules")
	ok(Run.tierOf(saved(old)) == 0 and Run.tierOf({"tier": 99}) == Run.TIERS().size() and Run.tierOf({"tier": null}) == 0, "old and odd saves have a tier that exists")
	return true

# each tier makes enemy units stronger too (Evan, 2026-12-26: "Yes, stronger each tier"): half of it before the mid-run boss, none at the last boss
func _foes() -> bool:
	for tier in range(0, Run.TIERS().size() + 1):
		for s in 6:
			var r := Run.newRun(s, tier)
			var mid := Run.planOf(r).find("midboss")
			for n in fights(r, "battle") + fights(r, "elite") + fights(r, "midboss") + fights(r, "boss"):
				at_stop(r, n, ["h_fire", "h_earth"])
				var o: Dictionary = Run.battleSetup(r, r.pool.map(func(e): return e.key)).opts
				var k := tier * (0.5 if n.floor < mid else 1.0) * (0.0 if n.type == "boss" else 1.0)
				ok(not o.player.has("up") and (not o.enemy.has("up") if k == 0 else is_equal_approx(o.enemy.up.dmg, 0.1 * k) and is_equal_approx(o.enemy.up.hp, 0.05 * k)), "tier %d, %s on floor %d: %s" % [tier, n.type, n.floor, o.enemy.get("up")])
				ok(is_equal_approx(o.enemy.units, n.enemy.adv.units + (0.0 if n.type == "boss" else float(Run.CFG().soloFoe))), "alone, every enemy but the last boss is stronger by the same share: %s" % o.enemy.units)
	ok(Run.tierFoeText(0) == "" and Run.tierFoeText(5) == "Enemies: +50% damage, +25% health" and "Half before the mid-run boss" in Run.tierFoeText(5, true), "in words: " + Run.tierFoeText(5))
	# in the fight itself: the same enemy building's units on Normal and on tier 5
	var got := []
	for tier in [0, 5]:
		var r := Run.newRun(4, tier)
		var n: Dictionary = fights(r, "midboss")[0]
		n.enemy.erase("relic")
		at_stop(r, n, ["h_fire", "h_earth"])
		var setup: Dictionary = Run.battleSetup(r, r.pool.map(func(e): return e.key))
		var st := Sim.newBattle(setup.playerIds, setup.enemy, setup.opts)
		got.append([st.sides[1].hpUp, st.sides[1].dmgUp, st.sides[0].hpUp, st.sides[0].dmgUp])
	ok(got[0] == [1.0, 1.0, 1.0, 1.0] and is_equal_approx(got[1][0], 1.25) and is_equal_approx(got[1][1], 1.5) and got[1][2] == 1.0 and got[1][3] == 1.0, "only the enemy's: %s" % [got])
	# the Headsman too, who comes with a health of his own
	var man := []
	for tier in [0, 5]:
		var h := Run.newRun(4, tier)
		var hn: Dictionary = fights(h, "battle").filter(func(x): return x.floor > Run.planOf(h).find("midboss"))[0]
		at_stop(h, hn, ["h_fire", "h_earth"])
		h.dare = {"id": "headsman", "stops": [hn.id]}
		var hs: Dictionary = Run.battleSetup(h, h.pool.map(func(e): return e.key))
		var hst := Sim.newBattle(hs.playerIds, hs.enemy, hs.opts)
		hst.round = int(Sim.C("headsmanRound"))
		Sim.startRound(hst)
		man.append([hst.headsman.maxHp, hst.headsman.dmg])
	ok(is_equal_approx(man[1][0] / man[0][0], 1.25) and is_equal_approx(man[1][1] / man[0][1], 1.5), "the Headsman's health and damage: %s" % [man])
	# the Glass Duel is a fight against your own deck: just as strong as yours
	var d := Run.newRun(9, 5)
	var f: Dictionary = fights(d, "battle")[0]
	at_stop(d, f, ["h_fire", "h_earth"])
	d.dare = {"id": "duel", "stops": [f.id], "keys": [], "was": {}}
	ok(not Run.battleSetup(d, d.pool.map(func(e): return e.key)).opts.enemy.has("up"), "none in the Glass Duel")
	ok(not Run.battleSetup(d, d.pool.map(func(e): return e.key)).opts.enemy.has("units"), "nor solo's share")
	return true

func _spoils() -> bool:
	var seen := {}
	for s in 60:
		var r := Run.newRun(s, 1)
		ok(fights(r, "battle").all(func(n): return not n.enemy.has("relic")) and not fights(r, "boss")[0].enemy.has("relic"), "only elites and the mid-run boss carry one")
		for n in fights(r, "elite") + fights(r, "midboss"):
			var rel = Run.RELIC(n.enemy.relic)
			ok(rel != null and (rel.get("rule") or n.enemy.factions.has(rel.tag)), "a relic that helps it")
			seen[n.enemy.relic] = true
			at_stop(r, n, ["h_fire"])
			var en: Dictionary = Run.battleSetup(r, [r.pool[0].key]).opts.enemy
			ok(en.tagBonus == {rel.tag: 1} if rel.get("tag") else en.rules.has(rel.rule), "the enemy has its effect")
			ok(n.type != "midboss" or en.rules.has(n.enemy.rule), "and the boss keeps its rule")
			ok(Run.finishBattle(r, true) and r.offer.relics.has(n.enemy.relic) and r.offer.relics.size() == 3, "it is one of the three on offer")
			ok(range(3).all(func(i): return r.offer.relics.count(r.offer.relics[i]) == 1), "three different ones")
			r.relics = [n.enemy.relic]
			at_stop(r, n, ["h_fire"])
			ok(Run.finishBattle(r, true) and not r.offer.relics.has(n.enemy.relic), "one you own is not offered again")
			r.relics = []
	ok(seen.size() > 8, "many different relics (%d)" % seen.size())
	# a relic you get on the way is no prize any more: whoever ahead carried it carries another, the others keep theirs
	for s in 40:
		var r := Run.newRun(s, 1)
		var all: Array = fights(r, "elite") + fights(r, "midboss")
		var was: Dictionary = all[s % all.size()].enemy
		var before: Array = all.map(func(n): return n.enemy.relic)
		var got: String = was.relic
		r.phase = "reward"
		r.offer = {"kind": "elite", "buildings": [], "relics": [got], "canSkip": true}
		ok(Run.pick(r, "relic", 0), "picked")
		for i in all.size():
			var now = all[i].enemy.get("relic")
			ok(now == before[i] if before[i] != got else now != got and (now == null or not r.relics.has(now)), "only the carriers of the one you took change")
		var b := saved(r)
		ok(JSON.stringify(b.map) == JSON.stringify(r.map), "saved")
		# the last one still owned in an old save; the market's relics count too
		was.relic = got
		RunSave.upgradeSave(r)
		ok(was.get("relic") != got, "an old save's too")
		var next = was.get("relic")
		if next != null:
			r.phase = "shop"; r.crowns = 999.0; r.offer = null
			r.shop = {"items": [{"kind": "relic", "id": next, "price": 1.0, "sold": false}]}
			ok(Run.shopBuy(r, 0) and was.get("relic") != next, "bought at a market")
		r.relics = Run.RELICS().map(func(x): return x.id).filter(func(x): return x != got)
		was.relic = Run.RELICS()[0].id if Run.RELICS()[0].id != got else Run.RELICS()[1].id
		RunSave.upgradeSave(r)
		ok(was.relic == got, "the only one left")
		r.relics.append(got)
		RunSave.upgradeSave(r)
		ok(all.all(func(n): return not n.enemy.has("relic")), "none left: nobody promises one")
		at_stop(r, all[0], ["h_fire"])
		ok(not Run.battleSetup(r, [r.pool[0].key]).opts.enemy.has("tagBonus") and Run.finishBattle(r, true), "and the fight goes on without")
	# behind you nothing changes
	var p := Run.newRun(3, 1)
	var mid: Dictionary = fights(p, "midboss")[0]
	p.at = mid.id; p.relics = [mid.enemy.relic]
	RunSave.upgradeSave(p)
	ok(mid.enemy.relic == p.relics[0], "a stop you have reached keeps what it carried")
	return true

# Dead Weight: fewer places in the deck, from its tier up, whatever you buy
func _weight() -> bool:
	var size := int(Run.DECK().size)
	var less := int(Run.TIERS()[1].slots)
	ok(Run.TIERS()[1].id == "weight" and less > 0 and Run.deckSize(Run.newRun(1, 1)) == size, "the tier before has the whole deck")
	ok(("%d less building" % less) in Run.TIERS()[1].text, "its line says how many")
	for s in 400:
		var r := Run.newRun(s, 2 + s % 4)
		ok(Run.deckSize(r) == size - less and Run.deckSize(saved(r)) == size - less, "fewer places, saved too")
		ok(range(r.shop.items.size()).any(func(i): return Run.isSpawner(r.shop.items[i].id) and Run.buyBlock(r, i) == ""), "a spawner to buy (seed %d)" % s)
	var g := Run.newRun(1, 2)
	for n in range(1, int(Run.DECK().most) + 1):
		g.slots = n
		ok(Run.deckSize(g) == size - less + n, "bought places never lift it")
	while Run.addToPool(g, "h_fire") != null: pass
	ok(g.pool.size() == size - less + int(g.slots) and Run.deckFull(g), "and it is full that much sooner")
	return true

func _sight() -> bool:
	var r := Run.newRun(4, 3)
	at_stop(r, fights(r, "battle")[0], ["h_fire", "h_earth"])
	var setup: Dictionary = Run.battleSetup(r, r.pool.map(func(e): return e.key))
	ok(setup.opts.ai.sight == true, "the enemy sees")
	var st := Sim.newBattle(setup.playerIds, setup.enemy, setup.opts)
	ok(EnemyAi.seenBase(st) == null, "nothing to see yet")
	var at = spot(st.sides[0], GD.DEF.h_fire)
	st.sides[0].gold = 9990.0
	ok(Sim.place(st, 0, "h_fire", at[0], at[1], at[2]) != null, "placed")
	var a = EnemyAi.seenBase(st)
	ok(a.n > 0 and a.armor[GD.DEF.h_fire.unit.at] == a.n and a.dmg[GD.DEF.h_fire.unit.dt] == a.n and EnemyAi.seenArmy(st, 1).n == a.n, "it sees what stands there")
	Sim.upgrade(st, 0, st.sides[0].placed[0].uid)
	ok(EnemyAi.seenBase(st).n > a.n, "and its level")
	# your mine ahead of its own: it leaves its mine alone. Otherwise it digs
	for ahead in [true, false]:
		st.round = 6
		st.sides[1].gold = 600.0; st.sides[1].mine = 0
		st.sides[0].mine = 3 if ahead else 0
		EnemyAi.aiBuild(st)
		ok(st.sides[1].mine == (0 if ahead else 1), "it %s" % ("rushes you" if ahead else "digs"))
	return true

# Wild Lands (Evan, 2026-12-29: "Build it", in place of a rule that benched your best building): a second twist wherever there is one
func _wild() -> bool:
	var firsts := 0
	var again := 0
	for s in 60:
		var r := Run.newRun(s, 4)
		var easy := Run.newRun(s, 3)
		var seen := {}
		var last := []
		var stops := []
		for row in r.map.floors: stops += row
		var mid: int = stops.filter(func(n): return n.type == "midboss")[0].floor   # an elite before him has its own twist and no other
		for n in stops:
			var tw := Run.twists(r, n).map(func(t): return t.id)
			var one := n.get("enemy") != null and Run.twist(n) != null
			ok(tw.size() == (0 if not one else 1 if n.type == "midboss" or n.type == "elite" and n.floor < mid else 2), "seed %d floor %d: %s" % [s, n.floor, tw])
			ok(Run.twists(easy, n).size() == int(one), "one on the tier below")
			if tw.size() < 2: continue
			ok(tw[0] == n.enemy.modifier and tw[0] != tw[1] and not (tw[0] in ["tight", "ley"] and tw[1] in ["tight", "ley"]), "two that go together: %s" % [tw])
			for id in tw:
				firsts += 1
				if last.has(id) and Run.onePath(r): again += 1
			last = tw
			for id in tw: seen[id] = true
			at_stop(r, n, ["h_fire", "h_earth", "e_earth"])
			var setup: Dictionary = Run.battleSetup(r, r.pool.map(func(e): return e.key))
			var st := Sim.newBattle(setup.playerIds, setup.enemy, setup.opts)
			ok(setup.playerIds.size() == 3 and st.twists.has(tw[0]) and st.twists.has(tw[1]), "both reach the battle, and so does every building")
		ok(JSON.stringify(saved(r).map) == JSON.stringify(r.map), "after a save too")
	ok(firsts > 200 and again == 0, "%d of %d are in the battle right before too" % [again, firsts])
	# a run saved before there was a second one, and an Echo's stop
	var old := Run.newRun(4, 4)
	var late: Dictionary = fights(old, "battle")[-1]
	late.enemy.erase("second")
	ok(Run.twists(old, late).size() == 1, "an old save keeps its one")
	late.echo = {"name": "Someone"}
	ok(Run.twists(old, late).is_empty(), "none where an Echo stands")
	# every pair plays to its end
	var ids: Array = Sim.Twists.pool(false) + Sim.Twists.pool(true)
	for i in ids.size():
		for k in range(i + 1, ids.size()):
			if ids[i] in ["tight", "ley"] and ids[k] in ["tight", "ley"]: continue
			var st := Sim.newBattle(["h_fire", "h_earth"], Sim.rollEnemy(i * 10 + k), {"twists": [ids[i], ids[k]]})
			for round_n in 3:
				for id in ["h_fire", "h_earth"]:
					for c in st.sides[0].unlocked.keys():
						if Sim.place(st, 0, id, c.x, c.y) != null: break
				if st.phase == "build": Sim.startRound(st)
				var t := 0
				while st.phase == "combat" and t < 20000:
					Sim.tick(st, GD.CFG.dt); t += 1
				ok(st.phase != "combat", "%s and %s: a round ends" % [ids[i], ids[k]])
			ok(st.twists.size() == 2, "%s and %s" % [ids[i], ids[k]])
	return true

func _twin() -> bool:
	for t in [4, 5]:
		var r := Run.newRun(4, t)
		at_stop(r, fights(r, "boss")[0], ["h_fire"])
		ok(GD.RUN.BOSS_RULES.filter(func(b): return Run.battleSetup(r, [r.pool[0].key]).opts.enemy.rules.has(b.id)).size() == (GD.RUN.BOSS_RULES.size() if t == 5 else 1), "the last boss's rules on tier %d" % t)
		ok(Run.battleSetup(r, [r.pool[0].key]).opts.enemy.rules.has(GD.RUN.BOSS_PHASE.id), "and his second phase stays")
		ok(Run.rulesAt(r, fights(r, "midboss")[0]).size() == 1, "the mid-run boss keeps its one")
	return true

func _whole_runs() -> bool:
	var step := func(r: Dictionary) -> Dictionary:
		var at: int = Run.node(r, r.at).floor if r.at != null else -1
		ok((fights(r, "elite") + fights(r, "midboss")).all(func(n): return n.floor <= at or not r.relics.has(n.enemy.get("relic"))), "nobody ahead carries a relic you own")
		return saved(r)
	for s in 3:
		var x := RunBot.play_random(Run.newRun(700 + s, 5), Value.Rand.new(700 + s), {"each_step": step})
		ok(x.run.phase == "over" and Run.tierOf(x.run) == 5, "a whole run on the top tier")
	return true

func _progress() -> bool:
	var top := Run.TIERS().size()
	var load_ := func(f: Files, h := {}) -> Progress:
		var p := Progress.new()
		p.load_from(f, h)
		return p
	var f := Files.new()
	var p: Progress = load_.call(f)
	var ids: Array = Run.COMMANDERS().map(func(c): return c.id)
	ok(p.leader == ids[0] and ids.all(func(id): return p.open_for(id) == 0 and p.last_for(id) == 0), "a new player has the normal game with all four, the first of them chosen")
	var win := func(id, t := 0): return {"result": "won", "tier": t, "commander": id}
	ok(p.beat({"result": "lost", "commander": "magra"}) == 0 and p.open_for("magra") == 0, "a loss opens nothing")
	ok(p.beat({"result": "won"}) == 0 and p.beat({"result": "won", "commander": null}) == 0 and p.beat({"result": "won", "commander": "nobody"}) == 0 and ids.all(func(id): return p.open_for(id) == 0), "a run without a commander opens nothing")
	ok(p.beat(win.call("magra")) == 1 and p.last_for("magra") == 1, "a win opens tier 1")
	ok(ids.slice(1).all(func(id): return p.open_for(id) == 0), "for that commander alone")
	ok(p.beat(win.call("magra")) == 0 and p.open_for("magra") == 1, "a win below your highest tier opens nothing")
	p.choose("magra", 9)
	ok(p.last_for("magra") == 1, "a locked tier can't be chosen")
	p.choose("hadrum", 1)
	ok(p.leader == "hadrum" and p.last_for("hadrum") == 0, "nor one another commander opened")
	p.choose("magra", 0); p.choose("ilvane", 0)
	var q: Progress = load_.call(f)
	ok(q.open_for("magra") == 1 and q.last_for("magra") == 0 and q.leader == "ilvane", "kept")
	for t in range(1, top): ok(p.beat(win.call("magra", t)) == t + 1, "tier %d opens the next" % t)
	ok(p.beat(win.call("magra", top)) == 0 and p.open_for("magra") == top, "the top tier opens nothing")
	ok(p.open_for("hadrum") == 0 and p.beat(win.call("hadrum", top)) == top and p.open_for("hadrum") == top, "a top tier run won with nothing open yet (a lost progress file) stops at the last tier")
	f.cloud = "{\"commanders\": {\"magra\": {\"open\": 1.0, \"last\": 1.0}, \"odrane\": {\"open\": 2.0}}}"
	q = load_.call(f)
	ok(q.open_for("magra") == top and q.last_for("magra") == 1 and q.open_for("odrane") == 2, "played offline: this computer's copy counts too")
	f.cloud = "{\"commanders\": {\"magra\": {\"open\": 99}}}"; f.disk = ""
	ok(load_.call(f).open_for("magra") == top, "never past the last tier")
	# a file from before there were commanders: it opens nothing for them, and its numbers stay in it
	f.cloud = "{\"format\": \"tugofwar.progress\", \"v\": 1, \"open\": 3, \"last\": 2}"; f.disk = "{\"open\": 4.0, \"last\": 1.0}"
	q = load_.call(f, {"totals": {"runs_won": 2.0, "top_tier_won": 3.0}})
	ok(q.leader == ids[0] and ids.all(func(id): return q.open_for(id) == 0), "the shared tiers of an old file open none")
	ok(q.beat(win.call("odrane")) == 1, "the climb starts at the bottom")
	var kept: Dictionary = JSON.parse_string(f.cloud)
	ok(kept.v == 2 and kept.open == 4 and kept.last == 2 and kept.commanders.odrane.open == 1, "and the old numbers are still in the file: " + f.cloud)
	ok(load_.call(f).open_for("odrane") == 1, "read back")
	for bad in ["", "nonsense", "[1]", "{\"commanders\": [3], \"leader\": 7}", "{\"commanders\": {\"magra\": 4, \"odrane\": {\"open\": \"x\", \"last\": null}}, \"leader\": \"nobody\"}", "{\"commanders\": {\"magra\": {\"open\": -4}}}"]:
		f.cloud = bad; f.disk = bad
		q = load_.call(f)
		ok(q.leader == ids[0] and ids.all(func(id): return q.open_for(id) == 0 and q.last_for(id) == 0), "a broken file is a new start: " + bad)
		ok(load_.call(f, {"totals": {"commanders": {"magra": {"won": 2.0, "top_tier": 0.0}}}}).open_for("magra") == 1, "but wins in Run history count")
		ok(load_.call(f, {"totals": {"commanders": {"magra": {"won": 2.0, "top_tier": 3.0}, "nobody": 3}}}).open_for("magra") == 4, "with the tier they were on")
		ok(load_.call(f, {"totals": {"commanders": 5}}).open_for("magra") == 0, "a broken history doesn't")
	var c := Chronicle.new()
	c.path = "user://tiers_test/chronicle.json"
	c.clear_all()
	for lead in ["ilvane", null]:
		var r := Run.newRun(5, 2, lead)
		c.start_run(r)
		r.result = "won"; r.phase = "over"
		c.end_run(r)
	ok(c.store.runs[1].commander == "ilvane" and c.store.runs[0].commander == "" and int(c.store.runs[0].tier) == 2 and int(c.store.totals.top_tier_won) == 2, "Run history knows the commander and the tier")
	ok(load_.call(f, c.store).open_for("ilvane") == 3 and load_.call(f, c.store).open_for("magra") == 0, "and opens that one's next")
	c.load_store()
	ok(int(c.store.totals.commanders.ilvane.won) == 1, "saved")
	f.free()
	return true
