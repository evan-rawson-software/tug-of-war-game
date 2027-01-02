# Plays whole runs without a screen, with real battles, in one of two ways:
# - "random": random choices on the way and the simple bot (value_bot.gd) in battle. It records the training Echoes and feeds the tests.
# - "smart": picks by rating and plays battles with the careful bot (smart_bot.gd). Balance is measured with it (sims.gd).
# The same seed always plays the same run.
extends RefCounted

const GD := preload("res://godot/sim/game_data.gd")
const Sim := preload("res://godot/sim/sim.gd")
const Run := preload("res://godot/run/run.gd")
const Coop := preload("res://godot/run/coop.gd")
const Journal := preload("res://godot/run/journal.gd")
const Echo := preload("res://godot/steam/echo_store.gd")
const Value := preload("res://godot/bots/value_bot.gd")
const Smart := preload("res://godot/bots/smart_bot.gd")
const Land := preload("res://godot/sim/land.gd")

# what the smart player may be told to do; sims.gd can change any of them
const DEFAULTS := {
	"roll": 0.25,       # what a stat roll is worth next to a building's rating
	"aether": [0.08, 0.2, 0.2],  # what it is worth that a building comes as Aether: its first different one, its second, its third (more: 0.03)
	"tries": [], "best": 0,   # coop_bot.gd
	"draft": 0.0,       # takes buildings by the bonuses they lead to as well (draft_worth); a careful person's is 1
	"trait": 0.03,      # what it is worth that a building has a trait: about one roll colour
	"aether_own": 0,    # this many of its different buildings are Aether, spawners first, from its first battle on, to measure runs with them
	"aim": 12,          # with this many buildings it only buys good ones at markets
	"reroll": 0.08,     # swaps a market's buildings while the best one is worth less than this (-1: never)
	"per": 0.15,        # the starting shop: what one more building is worth
	"keep": 0.0,        # the starting shop: what 100 crowns kept for the run are worth
	"spare": 1,         # it buys a place in the deck at a market while fewer than this are free
	"market_land": true,  # buys land at markets, with the crowns left over, while its base has less than land_fill of the tiles that its deck has
	"land_fill": 0.9,
	"slots": true,      # buys places at markets at all
	"force": "",        # a building it starts with, never sells and builds around
	"ban": "",          # a building it never takes
	"upgrade_to": "",   # a building that gets every upgrade it can
	"blind": false,     # it picks an upgrade without looking at what each building would become, as before 2026-12-26
	"anvil": 3.0,       # how much it wants an anvil on its road (way: a market it has crowns for is 2.5, an event 2, a battle 1)
	"relics": [],       # relics it starts with
	"relic_pick": "first",  # which relic of an offer it takes: "first" (any), or "fit" (the one that does most for its buildings)
	"any_relic": false, # it spends spare crowns at markets on any relic; else only on one that completes a bonus
	"deals": "",        # "all": it takes every dare it meets, "none": it leaves them, "lives": only with every life left; else it weighs them (dare_worth)
	"star": "",         # "all": it takes the Hollow Star, "none": it leaves it; else it weighs it (star_worth)
	"vat": "",          # the same for the Alchemist's Vat (vat_worth), and vat_at as star_at
	"vat_at": [],
	"thin": false,      # it would thin out any deck for the White Stag
	"star_at": [],      # it meets the Hollow Star after one of these floors, whichever its seed says, on top of the events of the map
	"dare": "",         # this dare (RUN.EVENTS) lies on the battles of the floors in dare_on, met or not
	"dare_on": [2, 8],
	"dare_gift": false, # and it only gets the prize: the battle is the usual one
	"random_picks": false,  # takes buildings at random (for fitting ratings)
	"echoes": Echo.ON,  # battle stops hold training Echoes, when the game has them
	"commander": "",    # who leads the run: an id of RUN.COMMANDERS, or nobody
	"lean": 0.16,       # Ilvane: what a building of her main element is worth more
	"plan": 0.06,       # Ysolt: what each unit more that a building spawns is worth to it. Pell: what each copy it has already is. Ozrith: a building it has none of. Below 0: it plays against them
	"tier": 0,          # the difficulty tier it plays on
	"endless": false,   # an Endless run, to its end
	"go_on": false,     # a normal run, and on into Endless once it is won
	"loops": 30,        # and no more than this many loops of it
	"missing": 0,       # co-op: this many players of the team are missing, and the game plays for them (coop_bot.gd)
	"on_echo": Callable(),  # (rec, run): takes the Echo of every battle that makes one
	"trace": false,     # both towers' life after every round
}

# as main.gd does them, so a run that keeps a journal (journal.gd) notes them
static func act(run: Dictionary, name: String, args := []) -> bool:
	return Coop.run_action(run, name, args)
static func travel(run: Dictionary, id) -> void:
	if Run.travel(run, id): Journal.note(run, ["go", int(id)])
# the battle at n is over. The Echo to share when it makes one, with its file, else null
static func settle(run: Dictionary, n: Dictionary, rec, won: bool, st: Dictionary, over: bool):
	var ok: bool = over and Echo.shares(run, n)
	Run.finishBattle(run, won)
	var done = Echo.finish(rec, won) if ok else null
	if done != null: done.file = Journal.file(run, n, rec, Echo.rules_version())
	Journal.battle(run, n, rec, won, over)
	return done

# ---------- the random player ----------
# o: training, name (Callable(run, node) -> String), at (ms), on_echo (Callable(rec, run)), pool (Echoes to meet at battle stops),
# each_step (Callable(run) -> run), which tests use to save and load the run between steps, until: stops after this floor,
# fight (Callable(st, r, ids) -> bool): plays a battle in place of Value.fight.
# Returns {run, battles: [{type, floor, echo, training, won, rounds, over, st}]}
static func play_random(run: Dictionary, r: Value.Rand, o := {}) -> Dictionary:
	var battles := []
	var steps := 0
	while run.phase != "over":
		steps += 1
		assert(steps < (4000 if Run.endless(run) else 500), "run stuck in " + run.phase)
		if o.has("each_step"): run = o.each_step.call(run)
		if o.has("until") and run.phase == "map" and run.at != null and int(Run.node(run, run.at).floor) >= o.until: break
		var off = run.get("offer")
		match run.phase:
			"reward":
				if off.get("boons") != null: act(run, "pick", ["boon", r.pick(off.boons.size())])
				elif off.get("relics") != null and off.relics.size(): act(run, "pick", ["relic", r.pick(off.relics.size())])
				elif off.get("prize") != null: # the deck is full: leave it
					if not (off.prize.size() and act(run, "pick", ["prize", r.pick(off.prize.size())])): act(run, "pick", ["prize", -1])
				elif not (off.buildings.size() and act(run, "pick", ["building", r.pick(off.buildings.size())])): act(run, "skip") # the deck is full
			"map":
				if o.has("pool"): assign(run, o.pool)
				var to := Run.reachable(run)
				travel(run, to[r.pick(to.size())])
			"start-shop": # buys at random until nothing more can be bought
				var can := range(run.shop.items.size()).filter(func(i): return Run.buyBlock(run, i) == "")
				if can.size(): act(run, "shopBuy", [can[r.pick(can.size())]])
				else: act(run, "leave")
			"shop":
				for i in run.shop.items.size():
					var it: Dictionary = run.shop.items[i]
					if not it.sold and it.price <= run.crowns and r.next() < 0.5: act(run, "shopBuy", [i])
				act(run, "leave")
			"event":
				var ev: Dictionary = run.event
				if ev.kind == "bargain":
					if r.next() < 0.3 or not act(run, "eventChoose", [{"key": "yes", "keys": any_three(run, r)}]): act(run, "leave")
					continue
				if ev.kind == "vat":
					if ev.has("got") or r.next() < 0.3 or not act(run, "eventChoose", [{"key": "yes", "keys": any_two(run, r)}]): act(run, "leave")
					continue
				var key = ev.keys[r.pick(ev.keys.size())]
				if ev.kind == "retag":
					var e: Dictionary = Run.entry(run, key)
					var tags: Array = ev.tags.filter(func(t): return t != e.faction and t != e.element)
					act(run, "eventChoose", [{"key": key, "tag": tags[r.pick(tags.size())]}])
				else: act(run, "eventChoose", [{"key": key}])
			"upgrade":
				var ups := Run.upgradable(run)
				if ups.size(): act(run, "upgradeNode", [ups[r.pick(ups.size())]])
				else: act(run, "leave")
			"loadout":
				var setup: Dictionary = Run.battleSetup(run, run.pool.map(func(e): return e.key))
				var n: Dictionary = Run.node(run, run.at)
				var rec := Echo.begin({"run_seed": int(run.seed), "node_id": int(n.id), "floor": int(n.floor), "type": n.type, "tier": setup.enemy.get("tier"),
					"strength": Echo.strength(run), "training": o.get("training", false), "name": o.name.call(run, n) if o.has("name") else "", "at": o.get("at", 0)}, setup)
				var st := Sim.newBattle(setup.playerIds, setup.enemy, setup.opts)
				var won: bool = o.fight.call(st, r, setup.playerIds) if o.has("fight") else Value.fight(st, r, setup.playerIds)
				var foe = n.get("echo")
				battles.append({"type": n.type, "floor": int(n.floor), "echo": foe.id if foe != null else null, "training": foe != null and foe.training,
					"won": won, "rounds": st.round, "over": st.phase == "over", "st": st})
				var done = settle(run, n, rec, won, st, st.phase == "over")
				if done != null and o.has("on_echo"): o.on_echo.call(done, run)
			_: assert(false, "unknown phase " + run.phase)
	return {"run": run, "battles": battles}

# three buildings for the Oath of Three, a spawner among them
static func any_three(run: Dictionary, r: Value.Rand) -> Array:
	var can := Run.oathCan(run)
	var sp := can.filter(func(e): return Run.isSpawner(e.id))
	if sp.is_empty(): return []
	var out := [sp[r.pick(sp.size())].key]
	while out.size() < mini(int(Run.CFG().oathKeep), can.size()):
		var k: String = can[r.pick(can.size())].key
		if not out.has(k): out.append(k)
	return out

# as many as the Alchemist's Vat takes
static func any_two(run: Dictionary, r: Value.Rand) -> Array:
	var can := Run.vatCan(run).map(func(e): return e.key)
	var out := []
	while can.size() and out.size() < int(GD.RUN.VAT.count): out.append(can.pop_at(r.pick(can.size())))
	return out

# the battle stops you can reach next each get an Echo when one matches, once (main.gd assign_echoes without Steam)
static func assign(run: Dictionary, list: Array) -> void:
	var taken: Array = (run.echoesMet if run.get("echoesMet") != null else []).duplicate()
	for row in run.map.floors:
		for n in row:
			if n.get("echo") != null: taken.append(n.echo.id)
	for id in Run.reachable(run):
		var n = Run.node(run, id)
		if not Echo.can_meet(run, n) or n.get("echoTried", false): continue
		n.echoTried = true
		var ec = Echo.match_echo({"floor": int(n.floor), "strength": Echo.strength(run), "run_seed": int(run.seed), "taken": taken, "seed": hash([int(run.seed), int(n.id)])}, list)
		if ec != null:
			n.echo = Echo.for_node(ec)
			taken.append(ec.id)

# ---------- the smart player ----------
var o: Dictionary
var bot: Smart
var r: Value.Rand
var run: Dictionary
var forced := ""       # the key of the building "force" gave it

func _init(options := {}) -> void:
	GD.ensure()
	o = DEFAULTS.merged(options, true)
	bot = Smart.new(options)

func rate(id: String) -> float:
	return (unique_worth(id) if Run.isUnique(id) else bot.rate(GD.DEF[id])) - (9.0 if id == o.ban else 0.0)
# a unique is worth what the deck does with it, next to the ratings of the others (most lie between -0.1 and 0.1)
func unique_worth(id: String) -> float:
	var owned: Array = run.pool.filter(func(e): return e.id != id)
	var n := func(tag): return Sim.tagCounts(owned.map(func(e): return Run.defFor(e)), Run.tagBonus(run)).get(tag, 0)
	match id:
		"q_stag": return 0.15 if o.thin or owned.size() <= STAG_DECK else 0.02 * (Run.deckSize(run) - owned.size()) - 0.1
		"q_lantern": return 0.1 * int(n.call("Undead")) - 0.15 + (0.1 if owned.any(func(e): return e.id == "u_frost") else 0.0)
		"q_parley": return 0.1 * GD.FACTIONS.filter(func(f): return n.call(f) in [2, 3]).size() - 0.2 * int(GD.FACTIONS.any(func(f): return n.call(f) >= 4)) - 0.1
		"q_beggar": return 0.06 * owned.reduce(func(s, e): return s + (1 if Run.BASE(e.id).rarity == "Bronze" else -1), 0) - 0.05
		"q_egg": return 0.05 * int(n.call("Dragonkin")) - 0.03
		"q_whirlpool": return 0.1 * int(n.call("Tidefolk")) - 0.15
	return 0.0
# with the White Stag it keeps its deck this small, and from then on only swaps
const STAG_DECK := 5
func small_deck() -> bool:
	return run.pool.any(func(e): return e.id == "q_stag") and run.pool.size() >= STAG_DECK
func _aethers() -> int:
	return Sim.tagCounts(run.pool.map(func(e): return Run.defFor(e))).get(GD.AETHER, 0)
func _aether_worth(have: int) -> float:
	return float(o.aether[have]) if have >= 0 and have < o.aether.size() else 0.03
func worth(roll) -> float:
	return o.roll * (sqrt((1 + roll[0] / 100.0) * (1 + roll[1] / 100.0)) - 1) + (_aether_worth(_aethers()) if Run.isAether(roll) else 0.0) + (float(o.trait) if Run.traitOf(roll) != "" else 0.0) + _suits(roll) if roll != null else 0.0
# what the relics about rolls and traits add to that
func _suits(roll) -> float:
	var v := 0.0
	if run.relics.has("r_gem") and Run.rollRank(roll) <= int(GD.CFG.gemRank): v += o.roll * float(GD.CFG.gem)
	if run.relics.has("r_thread") and Run.traitOf(roll) != "": v += 0.08
	return v

# ----- the deck -----
func pool_ids(but = null) -> Array:
	return run.pool.filter(func(e): return e.key != but).map(func(e): return e.id)
func free_slots() -> int:
	return Run.deckSize(run) - run.pool.size()
# can it take this building, maybe by selling a worse one? null: no; "": there is a place; else the key to sell for it
func room_for(id: String, roll) -> Variant:
	if not Run.deckFull(run) and not small_deck(): return ""
	var v := rate(id) + worth(roll) - 0.02 + draft_worth(id, null)
	var spawners: int = run.pool.filter(func(e): return Run.isSpawner(e.id)).size()
	var val := func(e): return 99.0 if e.key == forced else draft_worth(e.id, e) + rate(e.id) + worth(e.get("roll")) + (_aether_worth(_aethers() - 1) if e.element == GD.AETHER else 0.0) + (float(o.trait) if e.has("trait") else 0.0) + (0.02 if Run.isSpawner(e.id) else 0.0)
	var c: Array = run.pool.filter(func(e): return val.call(e) < v and not (Run.isSpawner(e.id) and spawners <= 2 and not Run.isSpawner(id)))
	return Sim.ssort(c, func(a, b): return val.call(a) - val.call(b))[0].key if c.size() else null

# ----- choices -----
static func hits_air(id: String) -> bool:
	var u = GD.DEF[id].get("unit")
	return u != null and (u.kind in ["ranged", "caster", "flying"] or Sim.truthy(u.traits.get("reach")))

# the best of these buildings for the run: [score, its place in the list]
func draft_worth(id: String, mine) -> float:   # mine: one it has already
	if not o.draft: return 0.0
	var d: Dictionary = GD.DEF[id]
	var rest: Array = run.pool.filter(func(e): return e != mine)
	if rest.any(func(e): return e.id == id): return -0.05
	var c := Sim.tagCounts(rest.map(func(e): return Run.defFor(e)), Run.tagBonus(run))
	var v := 0.0
	for tag in [d.faction, d.element]: v += [0.0, 0.05, 0.04, 0.12, 0.05, 0.12, 0.0][mini(6, int(c.get(tag, 0)))]
	return v * float(o.draft)
func best_building(ids: Array, rolls: Array) -> Array:
	if o.random_picks: return [1.0, r.pick(ids.size())]
	var pool := pool_ids()
	var sp := pool.filter(Run.isSpawner)
	var auras := pool.size() - sp.size()
	var rules := Run.relicRules(run)
	var best := [-1e9, 0]
	for i in ids.size():
		var d: Dictionary = GD.DEF[ids[i]]
		var aura: bool = d.kind == "aura"
		var s := rate(ids[i]) + worth(rolls[i]) + draft_worth(ids[i], null)
		if aura:
			if pool.has(ids[i]): s -= 0.3
			if rules.get("lattice"): s += 0.12   # it reaches more spawners
		else:
			if rules.get("lone"): s += 0.08      # every kind of spawner carries its own banner
			if rules.get("pennant") and not sp.any(func(x): return GD.DEF[x].unit.kind == d.unit.kind): s += 0.12
			if rules.get("twin") and pool.has(ids[i]): s += 0.15
			if rules.get("bell") and not pool.has(ids[i]): s += 0.05
			if rules.get("vulture") and (d.element == "Frost" or Run.hampers(d)): s += 0.12
			if rules.get("egg") and int(d.unit.n) == 1: s += 0.08
			if rules.get("motley"):   # one more bonus
				var c := Sim.tagCounts(run.pool.map(func(e): return Run.defFor(e)), Run.tagBonus(run))
				if not pool.has(ids[i]): s += 0.05 * [d.faction, d.element].filter(func(t): return int(c.get(t, 0)) == 1).size()
			if rules.get("drill") and sp.size():
				var n: int = sp.filter(func(x): return GD.DEF[x].unit.kind == d.unit.kind).size()
				s += 0.2 if 2 * n >= sp.size() else -0.1
		if sp.size() < 2: s += -0.3 if aura else 0.3
		if aura and auras >= (3 if rules.get("lattice") else 2): s -= 0.15
		if hits_air(ids[i]) and not sp.any(hits_air): s += 0.1
		if o.commander == "ysolt" and not aura: s += o.plan * (clampf(d.unit.n, 1, 4) - 2)
		if o.commander == "pell" and not aura: s += o.plan * pool.count(ids[i])
		if o.commander == "ozrith" and not aura and not pool.has(ids[i]): s += o.plan
		if o.commander == "ilvane" and d.element == Sim.mostElement(run.pool.map(func(e): return Run.defFor(e))): s += o.lean
		if s > best[0]: best = [s, i]
	return best

func take(rec: Dictionary, what: Callable, id: String, roll) -> void:
	var k = room_for(id, roll)
	if k != "": rec.sold += 1
	if k != "" and not Run.deckFull(run):
		act(run, "shopSell", [k])
		k = ""
	var ok: bool = what.call(k if k != "" else null)
	assert(ok, "the bot could not take " + id)

# kept for sims.gd: buildings seen in rewards and markets, and how many of them while the deck was full
func note_cards(rec: Dictionary, ids: Array) -> void:
	rec.cards[0] += ids.size()
	if Run.deckFull(run): rec.cards[1] += ids.size()

# which of these pool entries to upgrade: the one its new roll, which the screen shows, does most for. The spawner it builds around does about half its damage
func upgrade_for(keys: Array) -> Variant:
	var es := keys.map(func(k): return Run.entry(run, k)).filter(func(e): return Run.canUpgrade(e) or Run.levelsUp(run, e))
	if es.is_empty(): return null
	for e in es:
		if e.id == o.upgrade_to: return e.key
	var val := func(e): return bot.carry_val(Run.defFor(e))
	var main: Dictionary = Sim.ssort(run.pool.filter(func(e): return Run.isSpawner(e.id)), func(a, b): return val.call(b) - val.call(a))[0]
	var does := func(e): return (1.0 if is_same(e, main) else 0.4 + 0.2 * val.call(e) if Run.isSpawner(e.id) else 0.3) * (gain(e) if o.blind else shown_gain(e))
	return Sim.ssort(es, func(a, b): return does.call(b) - does.call(a))[0].key
# how much stronger the upgrade on offer makes this building
func shown_gain(e: Dictionary) -> float:
	if not Run.canUpgrade(e): return gain(e)
	return strong(Run.upgraded(run, e).roll) / strong(e.roll if Run.hasRoll(e.get("roll")) else [0, 0]) - 1
# how much stronger an upgrade makes a building with this roll, on average
static var _gains := {}
static func strong(roll) -> float:
	return sqrt((1 + roll[0] / 100.0) * (1 + roll[1] / 100.0))
static func gain(e: Dictionary) -> float:
	if not Run.canUpgrade(e): return 0.5 / (1 + 0.5 * Run.headOf(e))   # one level higher from the start of a battle (an Endless run)
	var roll: Array = e.roll if Run.hasRoll(e.get("roll")) else [0, 0]
	var k := [Run.wholeRoll(e), int(e.get("lost", 0))]
	if not _gains.has(k):
		var all := Run.betterRolls(e)
		_gains[k] = all.reduce(func(s, x): return s + strong(x), 0.0) / all.size()
	return _gains[k] / strong(roll) - 1

# the boon it has least of, damage and health before the others
func best_boon(ids: Array) -> int:
	var w := ids.map(func(id): return int(run.get("boons", {}).get(id, 0)) + {"might": 0.0, "vigor": 0.1, "haste": 0.3, "tribute": 1.0, "chest": 1.2}.get(id, 2.0))
	return w.find(w.min())

func reward(rec: Dictionary) -> void:
	var off: Dictionary = run.offer
	if off.get("boons") != null:
		act(run, "pick", ["boon", best_boon(off.boons)])
		return
	if off.get("relics") != null and off.relics.size():
		if not off.has("seen"): # once for each offer
			off.seen = true
			note_relics(rec, off.kind, off.relics)
		act(run, "pick", ["relic", best_relic(off.relics)])
		return
	if off.get("prize") != null:
		note_cards(rec, off.prize.map(func(x): return x.id))
		var can_take: Array = range(off.prize.size()).filter(func(k): return room_for(off.prize[k].id, off.prize[k].get("roll")) != null)
		if can_take.is_empty():
			act(run, "pick", ["prize", -1])
			return
		var g := best_building(can_take.map(func(k): return off.prize[k].id), can_take.map(func(k): return off.prize[k].get("roll")))
		var j: int = can_take[g[1]]
		take(rec, func(out): return act(run, "pick", ["prize", j, out]), off.prize[j].id, off.prize[j].get("roll"))
		return
	if not off.has("counted"):   # once for each offer, as it first shows
		off.counted = true
		note_cards(rec, off.buildings)
	var rolls: Array = range(off.buildings.size()).map(func(i): return off.rolls[i] if off.get("rolls") != null else null)
	rec.aether[0] += rolls.filter(Run.isAether).size()
	rec.traits[0] += rolls.filter(func(x): return Run.traitOf(x) != "").size()
	var can: Array = range(off.buildings.size()).filter(func(i): return room_for(off.buildings[i], rolls[i]) != null)
	if can.is_empty() and off.canSkip:
		act(run, "skip")
		rec.full += 1
		return
	if can.is_empty():
		act(run, "pick", ["building", 0])
		return
	var b := best_building(can.map(func(i): return off.buildings[i]), can.map(func(i): return rolls[i]))
	var i: int = can[b[1]]
	take(rec, func(out): return act(run, "pick", ["building", i, out]), off.buildings[i], rolls[i])

# the best set of buildings the starting crowns buy, with at least one spawner, and a place for each
func start_shop() -> void:
	var it: Array = run.shop.items
	var best := [-1e9, []]
	var free := free_slots()
	for m in range(1, 1 << it.size()):
		var price := 0.0
		var ix := []
		for i in it.size():
			if m >> i & 1:
				price += it[i].price
				ix.append(i)
		if price > run.crowns or ix.size() > free: continue
		var v := 0.0
		var sp := 0
		var carry := -9.0
		var air := false
		for i in ix:
			var d: Dictionary = GD.DEF[it[i].id]
			if d.kind == "spawner":
				sp += 1
				carry = maxf(carry, bot.carry_val(d))
				air = air or hits_air(d.id)
			v += rate(d.id) + worth(it[i].get("roll"))
		if sp == 0: continue
		if sp < 2: v -= 0.3
		v -= 0.15 * maxi(0, ix.size() - sp - 2)
		if air: v += 0.1
		v += carry + o.per * ix.size() + o.keep * (run.crowns - price) / 100.0
		if v > best[0]: best = [v, ix]
	for i in Sim.ssort(best[1], func(x, y): return int(Run.isSpawner(it[y].id)) - int(Run.isSpawner(it[x].id))):
		var ok := act(run, "shopBuy", [i])
		assert(ok or forced != "", "the bot could not buy " + it[i].id)

# ----- relics and bargains -----
# what a relic does for its buildings, as a person would judge it from the counts
func relic_worth(id: String) -> float:
	var x: Dictionary = Run.RELIC(id)
	var defs: Array = run.pool.map(func(e): return Run.defFor(e))
	if x.get("tag"):
		var c: int = Sim.tagCounts(defs).get(x.tag, 0)
		return {0: 0.0, 1: 2.0, 3: 4.0, 5: 5.0}.get(c, 1.0)
	if Run.relicWeight(run, x) == 0: return 0.0
	return {"lone": 3.0, "lattice": 2.0, "skyhook": 1.0 if run.pool.any(func(e): return hits_air(e.id)) else 3.0, "pennant": 1.5}.get(x.rule, 2.0)
func best_relic(ids: Array) -> int:
	if o.relic_pick != "fit": return 0
	return Sim.ssort(range(ids.size()), func(a, b): return relic_worth(ids[b]) - relic_worth(ids[a]))[0]
# kept for sims.gd: each relic offered as [has something to do with its buildings, turns on their next bonus or is a rule they can use]
func note_relics(rec: Dictionary, where: String, ids: Array) -> void:
	var own := Sim.tagCounts(run.pool.map(func(e): return Run.defFor(e)))
	rec.offers.append({"where": where, "ids": ids.duplicate(), "fit": ids.map(func(id):
		var x: Dictionary = Run.RELIC(id)
		var w := Run.relicWeight(run, x)
		return [w > 0, (int(own.get(x.tag, 0)) in [1, 3, 5]) if x.get("tag") else w > 0]),
		"top": ids.any(func(id): return Run.RELIC(id).get("tag") != null and own.get(Run.RELIC(id).tag, 0) == own.values().max())})

# the three buildings it would swear in: its two best spawners, and the best of the rest that touches them
func best_three() -> Array:
	var can := Run.oathCan(run)
	var sp := Sim.ssort(can.filter(func(e): return Run.isSpawner(e.id)), func(a, b): return worth_of(b) - worth_of(a))
	var rest := Sim.ssort(can.filter(func(e): return not sp.slice(0, 2).has(e)), func(a, b): return worth_of(b) - worth_of(a))
	return (sp.slice(0, 2) + rest).slice(0, int(Run.CFG().oathKeep)).map(func(e): return e.key)
func worth_of(e: Dictionary) -> float:
	return rate(e.id) + worth(e.get("roll"))

# what taking this dare is worth: its prize for this deck, against how much likelier it makes a loss (measured, and for the
# Oath how much of the deck stays home) times what a life is worth now
const DARE_RISK := {"gauntlet": 0.1, "headsman": 0.1, "duel": 0.25, "oath": 0.4, "hourglass": 0.4, "sundered": 0.15}
func dare_worth(id: String) -> float:
	if o.deals != "": return 1.0 if o.deals == "all" or o.deals == "lives" and run.lives >= 3 else -1.0
	var risk: float = DARE_RISK.get(id, 0.3)
	var prize := 1.0
	match id:
		"hourglass": prize = 0.9 if run.crowns < 60 else 0.6
		"headsman": prize = 1.0 if free_slots() >= 1 else 0.7   # else it has to sell one for it
		"duel": prize = 1.0 if free_slots() >= 1 else 0.4
		"oath":
			var can := Run.oathCan(run)
			if can.size() < int(Run.CFG().oathKeep): return -1.0
			var three := best_three()
			var all := 0.0
			var kept := 0.0
			for e in can:
				var v := maxf(0.1, 1.0 + worth_of(e))
				all += v
				if e.key in three: kept += v
			risk = 0.7 * (1.0 - kept / all)
			prize = 0.3 * can.filter(func(e): return e.key in three and Run.canUpgrade(e)).size()
	return prize - 2.0 * risk * [5.0, 5.0, 2.0, 1.0][clampi(int(run.lives), 0, 3)]

# ----- the Hollow Star -----
# which building it turns to Aether, and what that is worth: a tenth more damage on one that deals a lot, and what the bonuses gain or lose
func star_pick() -> Array:
	var best := [-1e9, null]
	var bonus := Run.tagBonus(run)
	var defs: Array = run.pool.map(func(e): return Run.defFor(e))
	var steps := func(d: Array):
		var c := Sim.tagCounts(d, bonus)
		return c.keys().reduce(func(t, k): return t + GD.steps(k).filter(func(x): return c[k] >= x).size(), 0)
	var now: int = steps.call(defs)
	for i in defs.size():
		var e: Dictionary = run.pool[i]
		if not e in Run.starCan(run): continue
		var turned := defs.duplicate()
		var to := Run.starTurned(e)
		turned[i] = Run.defFor(to)
		var v := 0.5 * (int(steps.call(turned)) - now) + (maxf(0.1, 0.5 + worth_of(e) + 0.5 * bot.carry_val(GD.DEF[e.id])) if Run.isSpawner(e.id) else 0.0)
		v -= 8.0 * (worth(e.get("roll")) - worth(to.roll))   # the health it gives up
		if v > best[0]: best = [v, e.key]
	return best
# a yes and a no win about as often (docs/design-decisions.md), so only for a building it does much for
func star_worth(v: float) -> bool:
	return o.star == "all" or o.star != "none" and v >= 0.4

func star(rec: Dictionary) -> void:
	var p := star_pick()
	var yes: bool = p[1] != null and star_worth(p[0])
	rec.star = {"floor": int(Run.node(run, run.at).floor), "crowns": run.crowns, "lives": int(run.lives), "worth": snappedf(p[0], 0.01), "taken": yes, "pool": run.pool.size()}
	rec.events.append(["star", yes])
	if not yes:
		act(run, "leave")
		return
	act(run, "eventChoose", [{"key": p[1]}])

# ----- the Alchemist's Vat -----
# what it is worth to this building: traits do most for several units and for those that fight up close (docs/design-decisions.md "Traits"),
# the right one about as much as a Great roll; against the health
func vat_worth(e: Dictionary) -> float:
	var u: Dictionary = Run.BASE(e.id).unit
	var suits := 0.5 * int(u.n >= 3) + 0.5 * int(u.kind == "melee")
	return (0.04 + 0.11 * suits + (0.08 if run.relics.has("r_thread") else 0.0) - (1 - sqrt(Run.vatLeft()))) * maxf(0.1, 1 + worth_of(e))

func vat(rec: Dictionary) -> void:
	var can := Sim.ssort(Run.vatCan(run), func(a, b): return vat_worth(b) - vat_worth(a)).slice(0, int(GD.RUN.VAT.count))
	var v: float = can.reduce(func(s, e): return s + vat_worth(e), 0.0)
	var yes: bool = o.vat == "all" or o.vat != "none" and v > 0
	rec.vat = {"floor": int(Run.node(run, run.at).floor), "lives": int(run.lives), "worth": snappedf(v, 0.01), "taken": yes, "pool": run.pool.size()}
	rec.events.append(["vat", yes])
	if yes and act(run, "eventChoose", [{"key": "yes", "keys": can.map(func(e): return e.key)}]):
		rec.vat.got = can.map(func(e): return [e.id, e.trait])
	act(run, "leave")

func bargain(rec: Dictionary) -> void:
	var yes := dare_worth(run.event.id) > 0
	rec.events.append([run.event.id, yes])
	if yes: act(run, "eventChoose", [{"key": "yes", "keys": best_three()}])
	else: act(run, "leave")

func market(rec: Dictionary) -> void:
	var it: Array = run.shop.items
	rec.aether[0] += it.filter(func(x): return Run.isAether(x.get("roll"))).size()
	rec.traits[0] += it.filter(func(x): return Run.traitOf(x.get("roll")) != "").size()
	note_relics(rec, "first market" if run.shopsSeen == 1 else "market", it.filter(func(x): return x.kind == "relic").map(func(x): return x.id))
	var slot := _find(it, func(x): return x.kind == "slot" and not x.sold)
	if o.slots and free_slots() < int(o.spare) and slot >= 0 and act(run, "shopBuy", [slot]): rec.slots += 1
	# Ilvane turns a building of another element to her main one
	var tune := _find(it, func(x): return x.kind == "retune")
	if tune >= 0 and Run.canRetune(run, tune):
		var el := Sim.mostElement(run.pool.map(func(e): return Run.defFor(e)))
		var j := _find(run.pool, func(e): return Run.canRetune(run, tune, e.key, el) and not run.pool.any(func(x): return x.id == e.id and x.element == el))
		if j >= 0: act(run, "shopRetune", [tune, run.pool[j].key, el])
	# the best building it can pay for, when it is good enough; then a relic that completes a bonus
	# (it rerolls while the best is no better than another draw would bring, and it could still pay for one)
	while true:
		note_cards(rec, it.filter(func(x): return x.kind == "building").map(func(x): return x.id))
		var can := range(it.size()).filter(func(i): return it[i].kind == "building" and not it[i].sold and it[i].price <= run.crowns and room_for(it[i].id, it[i].get("roll")) != null)
		var b := best_building(can.map(func(i): return it[i].id), can.map(func(i): return it[i].get("roll")))
		if b[0] < o.reroll and run.crowns >= Run.shopRerollCost(run) + float(Run.CFG().price.Silver) and act(run, "shopReroll"):
			rec.rerolls += 1
			rec.spent.reroll = rec.spent.get("reroll", 0.0) + Run.shopRerollCost(run) - float(Run.CFG().rerollStep)
			continue
		if can.size() and b[0] > (-0.1 if run.pool.size() < int(o.aim) else 0.03):
			var i: int = can[b[1]]
			take(rec, func(out): return act(run, "shopBuy", [i, out]), it[i].id, it[i].get("roll"))
		break
	for k in 5 if o.any_relic else 3:
		var tags := {}
		for e in run.pool:
			for t in [e.faction, e.element]: tags[t] = tags.get(t, 0) + 1
		var i := _find(it, func(x): return x.kind == "relic" and not x.sold and x.price <= run.crowns and tags.get(Run.RELIC(x.id).get("tag"), 0) in [1, 3, 5])
		if i < 0 and o.any_relic: i = _find(it, func(x): return x.kind == "relic" and not x.sold and x.price <= run.crowns)
		if i >= 0: act(run, "shopBuy", [i])
	buy_land(rec)
	while true:   # an Endless run's boons, with what is left
		var on := it.filter(func(x): return x.kind == "boon" and not x.sold and x.price <= run.crowns)
		if on.is_empty(): break
		var pick: Dictionary = on[best_boon(on.map(func(x): return x.id))]
		var had: float = run.crowns
		if not act(run, "shopBuy", [it.find(pick)]): break
		rec.spent.boon = rec.spent.get("boon", 0.0) + had - run.crowns
	for x in it:
		if x.sold: rec.spent[x.kind] = rec.spent.get(x.kind, 0.0) + float(x.price)
	act(run, "leave")
# land, while the base has less room than the deck wants, with the crowns left over: the piece and the spot that lie closest to the base and its middle
func buy_land(rec: Dictionary, most_pieces := 9) -> void:
	for guard in most_pieces if o.market_land else 0:
		var i := _find(run.shop.items, func(x): return x.kind == "land" and not x.sold and x.price <= run.crowns)
		if i < 0: return
		var has := Run.baseOf(run)
		var tiles: int = run.pool.reduce(func(n, e): return n + Sim.tiles(Run.BASE(e.id)).size(), 0)
		if has.size() >= tiles * float(o.land_fill): return
		var base := Land.mask(has)
		var best := []
		var most := -INF
		for k in run.shop.items[i].pieces.size():
			var p := int(run.shop.items[i].pieces[k])
			if p < 0: continue
			for w in Land.spots(base, Land.defs()[p]):
				var v := Smart.snug(base, w[0]) * 10.0
				for c in Sim.tilesAt(Land.defs()[p], w[1], w[2], w[3]): v -= 0.1 * (absf(c.x - 3.5) + absf(c.y - 3.5))
				if v > most: most = v; best = [i, k, w[1], w[2], w[3]]
		if best.is_empty() or not act(run, "shopLand", best): return
		rec.land = rec.get("land", 0) + 1

static func _find(list: Array, ok: Callable) -> int:
	for i in list.size():
		if ok.call(list[i]): return i
	return -1

# where next: an anvil, then a market with crowns to spend, an event, a battle; elites only with every life left. A dare at the
# Challenge that is worth it draws it from two stops away, and one that isn't is passed by
func way() -> Variant:
	var held := Run.provingDare(run)
	var drawn := held != "" and dare_worth(held) > 0
	var near := func(id): return drawn and Run.node(run, id).next.any(func(a): return Run.node(run, a).has("dare") or Run.node(run, a).next.any(func(b): return Run.node(run, b).has("dare")))
	var score := func(id):
		match Run.node(run, id).type:
			"upgrade": return o.anvil
			"shop": return 2.5 if run.crowns >= 50 else 1.0
			"event":
				var n: Dictionary = Run.node(run, id)
				if n.has("dare"): return 3.1 if dare_worth(n.dare) > 0 else 0.5   # the Challenge: to it, or around it
				return 2.0
			"battle": return 1.0
			"elite": return 0.8 if run.lives >= 3 else 0.0
		return 0.0
	var best := [-1.0, null]
	for id in Run.reachable(run):
		var v: float = score.call(id) + (0.6 if near.call(id) else 0.0) + 0.01 * r.next()   # any of the equals
		if v > best[0]: best = [v, id]
	return best[1]

# plays one run and returns its record: seed, result, battles, pool and so on (sims.gd sums them up)
func play(seed_value: int) -> Dictionary:
	r = Value.Rand.new(seed_value)
	bot.path_rand = Value.Rand.new(seed_value + 77777)
	run = Run.newRun(seed_value * 31337, int(o.tier), o.commander, o.endless)
	if o.on_echo.is_valid(): Journal.begin(run, Echo.rules_version())
	run.relics.append_array(o.relics)
	if o.force != "":
		var e = Run.addToPool(run, o.force)
		if e == null: push_error("no such building: " + o.force)
		else: forced = e.key
	var rec := new_record(seed_value)
	for step in 500 if not o.endless and not o.go_on else 100000:
		if o.go_on: Run.goOn(run)
		if run.phase == "over" or Run.loopOf(run) > int(o.loops): break
		if at_stop(rec): continue
		match run.phase:
			"map":
				if o.star_at.size() and not rec.has("star") and run.at != null and int(Run.node(run, run.at).floor) >= int(o.star_at[seed_value % o.star_at.size()]):
					run.phase = "event"
					run.event = Run.eventFor(run, {"kind": "star", "title": GD.RUN.STAR.name})
					continue
				if o.vat_at.size() and not rec.has("vat") and run.at != null and int(Run.node(run, run.at).floor) >= int(o.vat_at[seed_value % o.vat_at.size()]) and Run.vatOpen(run):
					run.phase = "event"
					run.event = Run.eventFor(run, {"kind": "vat", "title": GD.RUN.VAT.name})
					continue
				if o.echoes: assign(run, Echo.training())
				travel(run, way())
			"loadout": battle(rec)
	return close_record(rec)

static func new_record(seed_value: int) -> Dictionary:
	return {"seed": seed_value, "battles": [], "full": 0, "slots": 0, "rerolls": 0, "spent": {}, "cards": [0, 0], "sold": 0, "died": null, "offers": [], "events": [], "unique": ["", false], "aether": [0, 0, 0], "traits": [0, []]}   # Aether buildings offered, how many different ones it owned at the end, and the most it had in a battle; the same for traits, with those owned

func close_record(rec: Dictionary) -> Dictionary:
	rec.result = run.result
	rec.pool = pool_ids()
	rec.aether[1] = Sim.tagCounts(run.pool.map(func(e): return Run.defFor(e)), Run.tagBonus(run)).get(GD.AETHER, 0)
	rec.traits[1] = run.pool.filter(func(e): return e.has("trait")).map(func(e): return [e.id, e.trait])
	rec.unique = [run.get("unique", ""), run.pool.any(func(e): return Run.isUnique(e.id))]
	rec.relics = run.relics.duplicate()
	rec.lives = int(run.lives)
	rec.size = Run.deckSize(run)
	rec.left = run.crowns
	rec.stops = {}
	for id in run.visited: rec.stops[Run.node(run, id).type] = rec.stops.get(Run.node(run, id).type, 0) + 1
	if Run.endless(run):
		rec.reached = Run.floorsReached(run)
		rec.bosses = int(run.stats.get("bosses", 0))
		rec.boons = run.boons.duplicate()
		rec.heads = run.pool.map(Run.headOf)
		rec.won = run.get("won", false)
	return rec

# one choice at a reward, a market, an event or the Forge; false when the run waits for something else
func at_stop(rec: Dictionary) -> bool:
	match run.phase:
		"reward": reward(rec)
		"start-shop":
			rec.aether[0] += run.shop.items.filter(func(x): return Run.isAether(x.roll)).size()
			start_shop()
			rec.start = pool_ids()
			act(run, "leave")
		"shop": market(rec)
		"event":
			var ev: Dictionary = run.event
			if ev.kind == "bargain":
				bargain(rec)
				return true
			if ev.kind == "star":
				star(rec)
				return true
			if ev.kind == "vat":
				vat(rec)
				return true
			rec.events.append([ev.kind, true])
			if ev.kind == "upgrade": act(run, "eventChoose", [{"key": upgrade_for(ev.keys)}])
			else: # one more building joins the faction it has most of
				var n := {}
				for e in run.pool: n[e.faction] = n.get(e.faction, 0) + 1
				var top = Sim.ssort(n.keys(), func(x, y): return n[y] - n[x])[0]
				var i := _find(run.pool, func(e): return e.faction != top)
				if i < 0 or not act(run, "eventChoose", [{"key": run.pool[i].key, "tag": top}]): act(run, "leave")
		"upgrade":
			var k = upgrade_for(Run.upgradable(run))
			if k == null or not act(run, "upgradeNode", [k]): act(run, "leave")
		_: return false
	return true

# aether_own: as many of its buildings as it can have now. One it sells is made up for
func _own_aether() -> void:
	for e in run.pool.filter(func(x): return Run.isSpawner(x.id)) + run.pool.filter(func(x): return not Run.isSpawner(x.id)):
		if Run.isUnique(e.id) or Sim.isHero(Run.BASE(e.id)) or Sim.sings(Run.BASE(e.id)): continue
		if Sim.tagCounts(run.pool.map(func(x): return Run.defFor(x))).get(GD.AETHER, 0) >= int(o.aether_own): return
		if not run.pool.any(func(x): return x.id == e.id and x.element == GD.AETHER): e.element = GD.AETHER

func battle(rec: Dictionary) -> void:
	_own_aether()
	var node: Dictionary = Run.node(run, run.at)
	if o.dare != "" and int(node.floor) in o.dare_on.map(func(f): return int(f)):
		run.dare = {"id": o.dare, "stops": [int(node.id)], "keys": best_three()}
		if o.dare == "gauntlet" and node.type != "elite" and not o.dare_gift:
			node.type = "elite"
			var own = Sim.Twists.nextElite(int(run.seed), Run.elitesMet(run))
			node.enemy = Run.makeEnemy(run, node).merged({"modifier": own if own != null else node.enemy.get("modifier")}, true)
	var dare = Run.dareAt(run, node)
	var kept = run.get("dare")
	if o.dare_gift: run.dare = null
	var setup: Dictionary = Run.battleSetup(run, run.pool.filter(func(e): return e.id != o.ban).map(func(e): return e.key))
	run.dare = kept
	var echo = Echo.begin({"run_seed": int(run.seed), "node_id": int(node.id), "floor": int(node.floor), "type": node.type, "tier": setup.enemy.get("tier"),
		"strength": Echo.strength(run), "name": "", "at": 0}, setup) if o.on_echo.is_valid() else null
	var st := Sim.newBattle(setup.playerIds, setup.enemy, setup.opts)
	var want := ""
	if o.force != "" and Run.isSpawner(o.force):
		for id in setup.playerIds:
			if want == "" and Sim.base_id(GD.DEF[id]) == o.force: want = id
	var hp := []
	var won := false
	if o.trace:
		while st.phase != "over" and st.round < 60:
			won = bot.fight(st, setup.playerIds, want, st.round + 1)
			hp.append([roundi(st.sides[0].towerHp), roundi(st.sides[1].towerHp), roundi(Sim.armyValue(st, 0)), roundi(Sim.armyValue(st, 1))])   # and what lives of both armies
	else: won = bot.fight(st, setup.playerIds, want)
	rec.battles.append(sum_up(st, node, won, hp, bot.carry_def(setup.playerIds, want)))
	rec.battles[-1].dare = dare.id if dare != null else ""
	rec.aether[2] = maxi(rec.aether[2], st.sides[bot.me].counts.get(GD.AETHER, 0))
	var done = settle(run, node, echo, won, st, st.phase == "over")
	if done != null: o.on_echo.call(done, run)
	if not won and run.phase == "over": rec.died = {"floor": int(node.floor), "type": node.type}

# what a battle's numbers come to, for sims.gd
func sum_up(st: Dictionary, node: Dictionary, won: bool, hp: Array, carry) -> Dictionary:
	var p: Sim.SideState = st.sides[bot.me]
	var e: Sim.SideState = st.sides[bot.me + 1]
	var by := {}   # building id -> {n, dmg, sup, spent, level, A, B}
	var total := 0.0
	var top := 0.0
	for b: Sim.Building in Sim.owned(p):
		var id := Sim.base_id(b.def)
		var x: Dictionary = by.get_or_add(id, {"n": 0, "dmg": 0.0, "sup": 0.0, "spent": 0.0, "level": 0})
		x.n += 1
		x.dmg += b.dmgDone
		x.sup += b.supDone
		x.spent += b.spent
		x.level = maxi(x.level, b.level)
		if b.path != null: x[b.path] = x.get(b.path, 0) + 1
		total += b.dmgDone
		top = maxf(top, b.dmgDone)
	var brought := []   # each building in the battle, once
	for x in run.pool:
		if x.id != o.ban and not brought.has(x.id): brought.append(x.id)
	# elements: the share of each in what you sent (el[0]), the gold the enemy put in spawners of each (el[1]) and its pool's spawners (el[2])
	var el := [{}, {}, e.loadout.filter(func(d): return d.kind == "spawner").map(func(d): return d.element)]
	var sent := 0.0
	for t in st.history.values():
		sent += t.n
		for k in t.el: el[0][k] = el[0].get(k, 0.0) + t.el[k]
	for k in el[0]: el[0][k] = snappedf(el[0][k] / maxf(1.0, sent), 0.001)
	for b: Sim.Building in e.placed:
		if b.def.kind == "spawner": el[1][b.def.element] = el[1].get(b.def.element, 0.0) + b.spent
	var level := func(s: Sim.SideState): return s.placed.reduce(func(m, b): return maxi(m, b.level), 0)
	return {"floor": int(node.floor), "loop": Run.loopOf(run), "grow": snappedf(float(node.enemy.adv.get("grow", 1.0)), 0.01), "type": node.type, "echo": node.get("echo") != null, "twist": Run.twist(node).id if Run.twist(node) != null else null, "twists": Run.twists(run, node).map(func(t): return t.id), "won": won, "rounds": st.round, "stuck": st.phase != "over", "overtime": st.round >= int(GD.CFG.overtimeFrom),
		"towers": [roundi(st.sides[0].towerHp), roundi(st.sides[1].towerHp)], "tower_max": [st.sides[0].towerMaxHp, st.sides[1].towerMaxHp], "gold_left": p.gold, "bounty": [p.bounty, e.bounty], "mine": [p.mine, e.mine], "tower_lvl": st.sides[0].towerLvl, "tower_el": p.towerEl, "tower_fa": p.towerFa,
		"placed": [p.placed.size(), e.placed.size()], "level": [level.call(p), level.call(e)], "tiles": [p.cells.size(), p.unlocked.size()], "land": [p.landN, run.get("landN", 0), p.land.size() if p.land != null else 0],
		"brought": brought, "ranks": run.pool.map(func(x): return Run.rollRank(x.get("roll"))), "kinds": by.size(), "tags": p.levels.duplicate(), "carry": Sim.base_id(carry) if carry != null else null, "top_share": top / maxf(1.0, total), "by": by, "hp": hp, "el": el, "deaths": p.deathsAll, "tamed": p.tameCount.dmgDone, "giant": st.giant.joined if st.has("giant") else [], "blade": st.blade.log if st.has("blade") else []}
