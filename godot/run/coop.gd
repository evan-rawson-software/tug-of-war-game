# Tug of War: the co-op run (2 to 4 players).
# No networking here: the host keeps one co-op state (a plain Dictionary) and applies every player's actions to it
# (godot/net/net_room.gd carries them); each player sees a view of it.
# Owner's decisions (docs/design-decisions.md, "Co-op"): the whole run together, one shared map and shared lives,
# each player shops for their own buildings, one shared tower that each player upgrades for themselves, a roll weighted by the team's
# votes for the next map stop, and one enemy base per player in every battle.
# Each player's own part is an ordinary single-player run (run.gd), so shops and rewards work exactly as in
# a solo run, and an event too once it is dealt, the same one to everyone; this file links their map, lives and tower to the shared ones and moves everyone together.
# Actions that arrive over the network are type-checked before they reach run.gd: a malformed one is refused, never
# half-applied. godot/tests/coop_test.gd plays whole co-op runs.
extends RefCounted

const Run := preload("res://godot/run/run.gd")
const MakeMap := preload("res://godot/run/make_map.gd")
const RunSave := preload("res://godot/run/run_save.gd")
const Sim := preload("res://godot/sim/sim.gd")
const GD := preload("res://godot/sim/game_data.gd")
const Ally := preload("res://godot/run/ally_ai.gd")
const Journal := preload("res://godot/run/journal.gd")
const Players := preload("res://godot/run/player_colors.gd")

const MAX := 4
# actions a player may take on their own part of the run (rewards, markets, events and the Forge)
const OWN := ["pick", "skip", "shopBuy", "shopSell", "shopReroll", "shopRetune", "shopLand", "eventChoose", "upgradeNode", "leave"]

# a player's colour (player_colors.gd): of rings, frames and marks, and of their name
static func hex(i: int) -> String: return Players.hex(i) if i >= 0 and i < MAX else ""
static func color(i: int) -> Color: return Players.color(i) if i >= 0 and i < MAX else Color.WHITE
static func text(i: int) -> Color: return Players.text(i) if i >= 0 and i < MAX else Color.WHITE
static func text_hex(i: int) -> String: return "#" + text(i).to_html(false)
static func link(coop: Dictionary) -> void:
	for r in coop.runs:
		r.map = coop.map
		r.tower = coop.tower
		r.lives = coop.lives
		r.at = coop.at
		r.visited = coop.visited
		for k in ["endless", "loop", "climbed"]:
			if coop.has(k): r[k] = coop[k]

static func log_(coop: Dictionary, s: String) -> void:
	coop.log.append(s)
	if coop.log.size() > 60:
		coop.log.pop_front()

static func isFight(n) -> bool:
	return Run.isFight(n)

static func _clean_name(s, i: int) -> String:
	var t = str(s if s != null else "").strip_edges().substr(0, 16)
	return t if t != "" else "Player " + str(i + 1)

# leaders: the commander each player picked (an id of RUN.COMMANDERS; none for a run without one)
# without_end: an Endless run (run.gd ENDLESS)
static func newCoop(seed_value, names: Array, leaders := [], without_end := false) -> Dictionary:
	GD.ensure()
	var s: int = (randi() % 1000000000) if seed_value == null else Sim.Rng.to_u32(seed_value)
	var n: int = maxi(1, mini(MAX, names.size()))
	# the shared map comes from a run made only for it; its enemies get one more base for every extra player
	var holder = Run.newRun(s)
	holder.team = n
	_teamMap(holder)
	var nm = []
	for i in n:
		nm.append(_clean_name(names[i] if i < names.size() else null, i))
	var votes = []; var ready = []; var away = []
	for i in n:
		votes.append(null); ready.append(null); away.append(false)
	var coop = {
		"v": 1, "coop": true, "seed": s, "n": n, "names": nm,
		"map": holder.map, "at": null, "visited": [], "lives": int(Run.CFG().lives), "tower": {"hp": 0.0, "dmg": 0.0, "bought": 0},
		"phase": "prep", "votes": votes, "roll": null, "ready": ready, "away": away,
		"battle": 0, "battles": {"won": 0, "lost": 0}, "result": null, "log": [],
		"runs": [],
	}
	if without_end: coop.merge({"endless": true, "loop": 1, "climbed": 0})
	for p in n:
		coop.runs.append(Run.newRun((s + 7919 * (p + 1)) & 0xFFFFFFFF, 0, leaders[p] if p < leaders.size() else null, without_end))
		coop.runs[p].team = n   # which dares there are for it (Run.meant)
	link(coop)
	return coop

static func _teamMap(holder: Dictionary) -> void:
	MakeMap.provingGround(holder, holder.map.floors)   # a dare a team can take
	for row in holder.map.floors:
		for node in row:
			if node.get("enemy") != null:
				node.extra = []
				for k in range(1, int(holder.team)):
					node.extra.append(Run.makeEnemy(holder, node))

# an Endless run past the last boss: the team's next map, from the run's seed and the loop alone, so a saved run goes on the same way
static func nextLoop(coop: Dictionary) -> void:
	for r in coop.runs: Run.turnLoop(r)
	var r0: Dictionary = coop.runs[0]
	for k in ["loop", "climbed", "at", "visited"]: coop[k] = r0[k]
	var holder := {"seed": coop.seed, "endless": true, "loop": coop.loop, "climbed": coop.climbed, "team": coop.n, "relics": [], "pool": [], "map": null, "elitesMet": r0.elitesMet}
	holder.rng = Run.to_i32(Run.mapSeed(holder) ^ 0x5bd1e995)
	holder.map = MakeMap.makeMap(holder)
	_teamMap(holder)
	coop.map = holder.map
	link(coop)
	log_(coop, "Loop %d begins." % coop.loop)

# ---- the vote for the next map stop ----
static func reachable(coop: Dictionary) -> Array:
	if coop.phase == "over":
		return []
	if coop.at == null:
		return coop.map.floors[0].map(func(nd): return nd.id)
	var nd = Run.node(coop.runs[0], coop.at)
	return nd.next.duplicate() if nd != null else []

static func _has_id(arr: Array, x) -> bool:
	if not (typeof(x) == TYPE_INT or typeof(x) == TYPE_FLOAT):
		return false
	for v in arr:
		if float(v) == float(x):
			return true
	return false

# everyone still in the room has voted (the host never counts as away)
static func voted(coop: Dictionary) -> bool:
	for p in coop.n:
		if coop.votes[p] == null and (p == 0 or not coop.away[p]):
			return false
	return true

# "a random roll weighted by number of votes" (Evan, 2026-12-24): one of the votes is drawn, each as likely as the next, and
# the team goes to its stop. The draw comes from the run's seed and how far the team has come, so a run plays the same again.
# step tells one roll from the next; by is the player whose vote was drawn
static func roll(coop: Dictionary):
	var by = range(coop.n).filter(func(p): return coop.votes[p] != null)
	if by.is_empty():
		return null
	var step: int = int(coop.get("climbed", 0)) + coop.visited.size() + 1
	var k: int = by[int(Sim.Rng.new(Sim.Rng.to_u32(int(coop.seed) ^ (step * 0x9E3779B1))).next() * by.size())]
	return {"step": step, "votes": coop.votes.duplicate(), "by": k, "to": int(coop.votes[k])}

# everyone meets the same event (Evan, 2026-12-24), and each chooses for their own deck. It is one that every deck can take; a player
# who left only leaves it, so theirs doesn't count.
static func _dealEvent(coop: Dictionary) -> void:
	var here := range(coop.n).filter(func(p): return p == 0 or not coop.away[p]).map(func(p): return coop.runs[p])
	var ev := Run.drawEvent(here)
	for r in coop.runs: r.event = Run.eventFor(r, ev)

# a dare for the whole team ("team" in RUN.EVENTS): it stands once everyone has accepted it (event.yes), and one player's no is
# everyone's. coop.no says whose it was, for the others to be told
static func _pact(r: Dictionary) -> bool:
	return r.phase == "event" and r.event != null and r.event.kind == "bargain" and Run.EVENT(r.event.id).get("team", false)

static func _answer(coop: Dictionary, p: int, name: String, args: Array) -> bool:
	if name == "leave":
		coop.no = {"by": p, "at": coop.at}
		log_(coop, coop.names[p] + " turned down " + coop.runs[p].event.title + ".")
		for r in coop.runs: Run.leave(r)
		return true
	var a = _arg(args, 0)
	if name != "eventChoose" or coop.runs[p].event.get("yes", false) or typeof(a) != TYPE_DICTIONARY or str(a.get("key")) != "yes":
		return false
	coop.runs[p].event.yes = true
	return true

static func travel(coop: Dictionary, id) -> bool:
	var node = Run.node(coop.runs[0], id)
	if node == null:
		return false
	# each player gets their own shop at that stop
	for r in coop.runs:
		r.visited = coop.visited.duplicate()
		r.phase = "map"
		Run.travel(r, id)
	if node.type == "event": _dealEvent(coop)
	coop.at = int(id)
	coop.visited = coop.runs[0].visited.duplicate()
	link(coop)
	coop.votes = coop.votes.map(func(_v): return null)
	log_(coop, "The team went to floor " + str(Run.floorNo(coop.runs[0], node)) + ".")
	if isFight(node):
		coop.phase = "loadout"
		coop.ready = coop.ready.map(func(_v): return null)
	else:
		coop.phase = "prep"
	return true

# ---- battles ----
static func validKeys(r: Dictionary, keys) -> bool:
	if typeof(keys) != TYPE_ARRAY or keys.is_empty():
		return false
	var seen = {}
	for k in keys:
		if typeof(k) != TYPE_STRING or seen.has(k):
			return false
		seen[k] = true
		if Run.entry(r, k) == null:
			return false
	return true

static func _enemyOf(en: Dictionary) -> Dictionary:
	return {"name": en.name, "factions": en.factions.duplicate(), "elements": en.elements.duplicate(), "pool": en.pool.duplicate(),
		"opening": en.opening.duplicate(), "seed": en.seed, "tier": en.tier}

# the setup the host passes to the battle: player 1 against the node's enemy, each other player against an extra enemy
static func battleSetup(coop: Dictionary):
	if coop.phase != "battle":
		return null
	var node = Run.node(coop.runs[0], coop.at)
	if not isFight(node):
		return null
	var sets = []
	for p in coop.runs.size():
		var r = coop.runs[p]
		r.phase = "loadout"
		sets.append(Run.battleSetup(r, coop.ready[p] if coop.ready[p] != null else []))
	for s in sets:
		if s == null:
			return null
	var s0 = sets[0]
	var extra = []
	for k in range(1, sets.size()):
		var s = sets[k]
		var en = node.extra[k - 1] if node.get("extra") != null and k - 1 < node.extra.size() and node.extra[k - 1] != null else node.enemy
		var foe: Dictionary = en.adv.duplicate()
		var them := _enemyOf(en)
		if s.enemy.get("mirror", false):   # this player's Glass Duel
			foe = s.opts.enemy
			them = s.enemy
		for id in Run.rulesAt(coop.runs[0], node):   # the boss rule is the run's one rule, for every base
			foe.rules = (foe.get("rules", {}) as Dictionary).merged({id: true})
		extra.append({"ids": s.playerIds, "enemy": them, "player": s.opts.player, "foe": foe})
	if node.enemy.adv.has("grow"):   # the shared tower and the one they face grow with the loops, also when the first player fights the Glass Duel
		for k in ["player", "enemy"]: s0.opts[k].grow = node.enemy.adv.grow
	s0.opts.coop = extra
	s0.opts.late = Run.pastMid(coop.runs[0], node)
	s0.battle = coop.battle
	return s0

# after the battle: shared lives, then each player's own reward (or the end of the run)
static func finishBattle(coop: Dictionary, won) -> bool:
	if coop.phase != "battle":
		return false
	won = Sim.truthy(won)
	for k in coop.runs.size():
		var r = coop.runs[k]
		r.lives = coop.lives
		r.phase = "loadout"
		Run.finishBattle(r, won)
	coop.lives = coop.runs[0].lives
	if won:
		coop.battles.won += 1
	else:
		coop.battles.lost += 1
	coop.ready = coop.ready.map(func(_v): return null)
	var over: bool = coop.runs[0].phase == "over"
	if over:
		coop.phase = "over"
		coop.result = coop.runs[0].result
		coop.more = coop.away.map(func(_a): return false)
		for r in coop.runs:
			r.phase = "over"
			r.result = coop.result
			r.offer = null
		log_(coop, "The team won the run." if coop.result == "won" else "The team ran out of lives.")
	else:
		coop.phase = "prep"
		log_(coop, "The team won a battle." if won else "The team lost a battle and a life (" + str(coop.lives) + " left).")
	link(coop)
	return true

# ---- a won run can go on in Endless (Run.goOn), once everyone still here wants it, like a dare for the whole team. coop.more says who does, by
# player number. One who would rather not leaves or presses Play again (coop_session.gd); when somebody leaves, the others are asked again,
# since the game would play for them ----
static func canGoOn(coop: Dictionary) -> bool:
	return Run.canGoOn(coop)
static func _wants_on(coop: Dictionary) -> bool:
	return canGoOn(coop) and range(coop.n).all(func(p): return coop.away[p] or coop.get("more", [])[p])
static func _goOn(coop: Dictionary) -> void:
	for r in coop.runs: Run.goOn(r)
	for k in ["endless", "loop", "climbed", "won"]: coop[k] = coop.runs[0][k]
	coop.result = null
	coop.phase = "prep"
	coop.erase("more")
	coop.votes = coop.votes.map(func(_v): return null)
	link(coop)
	log_(coop, "On to Endless.")

# ---- a player who isn't here, because they left or the run was resumed without them: the game plays their part (ally_ai.gd) ----
static func autoStep(coop: Dictionary, p: int) -> bool:
	var r = coop.runs[p]
	if coop.phase == "prep" and r.phase != "map":
		if _pact(r):   # a dare for the whole team: they go along with the ones who are here
			if r.event.get("yes", false): return false
			r.event.yes = true
			return true
		return Ally.step(r)
	if coop.phase == "loadout" and coop.ready[p] == null:
		coop.ready[p] = r.pool.map(func(e): return e.key)
		return true
	return false

static func _all(arr: Array, f: Callable) -> bool:
	for x in arr:
		if not f.call(x):
			return false
	return true

# moves the team on once everyone is done with the current step. stop_done is called when the whole team is done with a stop, before
# the votes for the next one count (coop_session.gd saves the run there)
static func sync(coop: Dictionary, stop_done := Callable()) -> Dictionary:
	var guard = 0
	if coop.phase == "over" and _wants_on(coop): _goOn(coop)
	while guard < 50 and coop.phase != "over":
		var moved = false
		for p in coop.away.size():
			if coop.away[p] and p != 0:
				while autoStep(coop, p):
					moved = true
		if _all(coop.runs, func(r): return _pact(r) and r.event.get("yes", false)):
			for r in coop.runs: Run.eventChoose(r, {"key": "yes"})
			moved = true
		if coop.phase == "prep" and _all(coop.runs, func(r): return r.phase == "map"):
			var here = Run.node(coop.runs[0], coop.at)
			if coop.get("endless", false) and here != null and here.type == "boss": nextLoop(coop)
			coop.phase = "vote"
			moved = true
			if stop_done.is_valid(): stop_done.call()
		if coop.phase == "vote" and voted(coop):
			var r = roll(coop)
			if r != null and travel(coop, r.to):
				coop.roll = r
				moved = true
		if coop.phase == "loadout" and _all(coop.ready, func(v): return v != null):
			coop.phase = "battle"
			coop.battle += 1
			moved = true
		if not moved:
			break
		guard += 1
	return coop

static func _isnum(v) -> bool:
	return typeof(v) == TYPE_INT or typeof(v) == TYPE_FLOAT
static func _isint(v) -> bool:
	return _isnum(v) and float(v) == floorf(float(v))
static func _str_or_null(v) -> bool:
	return v == null or typeof(v) == TYPE_STRING
static func _arg(args: Array, i: int):
	return args[i] if i < args.size() else null

# a solo run's action through the same checks (main.gd's run_act), noted in its journal
static func run_action(r: Dictionary, name: String, args: Array) -> bool:
	var said := args.duplicate(true)
	if not _own(r, name, args): return false
	Journal.note(r, [name] + said)
	return true

# one of run.gd's own-part actions, with the arguments checked first (they may come from the network)
static func _own(r: Dictionary, name: String, args: Array) -> bool:
	var a0 = _arg(args, 0)
	var a1 = _arg(args, 1)
	match name:
		"pick":
			if typeof(a0) != TYPE_STRING or not _isint(a1):
				return false
			return _str_or_null(_arg(args, 2)) and Run.pick(r, a0, int(a1), _arg(args, 2))
		"skip":
			return Run.skip(r)
		"shopBuy":
			return _isint(a0) and _str_or_null(a1) and Run.shopBuy(r, int(a0), a1)
		"shopSell":
			return typeof(a0) == TYPE_STRING and Run.shopSell(r, a0)
		"shopReroll":
			return Run.shopReroll(r)
		"shopRetune":
			return _isint(a0) and typeof(a1) == TYPE_STRING and typeof(_arg(args, 2)) == TYPE_STRING and Run.shopRetune(r, int(a0), a1, args[2])
		"shopLand":   # the ware, the piece, x, y, turn
			return args.size() == 5 and args.all(_isint) and args[4] >= 0 and args[4] <= 3 and Run.shopLand(r, int(a0), int(a1), int(args[2]), int(args[3]), int(args[4]))
		"eventChoose":
			if typeof(a0) != TYPE_DICTIONARY or typeof(a0.get("key")) != TYPE_STRING or not _str_or_null(a0.get("tag")) or a0.has("keys") and not (typeof(a0.keys) == TYPE_ARRAY and a0.keys.all(func(k): return typeof(k) == TYPE_STRING)):
				return false
			return Run.eventChoose(r, a0)
		"upgradeNode":
			return typeof(a0) == TYPE_STRING and Run.upgradeNode(r, a0)
		"leave":
			return Run.leave(r)
	return false

# one player's action; returns true when it changed something
static func act(coop: Dictionary, p: int, name: String, args = [], stop_done := Callable()) -> bool:
	if typeof(args) != TYPE_ARRAY:
		args = []
	if p < 0 or p >= coop.runs.size() or coop.phase == "over" and not (name == "goOn" and canGoOn(coop)):
		return false
	var r = coop.runs[p]
	var ok = false
	if name == "goOn":   # this player wants to go on in Endless, or no longer does
		if coop.phase != "over" or typeof(_arg(args, 0)) != TYPE_BOOL or coop.more[p] == args[0]: return false
		coop.more[p] = args[0]
		ok = true
	elif OWN.has(name):
		if coop.phase != "prep" and not (name == "shopSell" and coop.phase == "vote"): # selling stays open on the map
			return false
		link(coop)
		ok = _answer(coop, p, name, args) if _pact(r) and name in ["eventChoose", "leave"] else _own(r, name, args)
	elif name == "vote":
		var id = _arg(args, 0)
		if (coop.phase != "prep" and coop.phase != "vote") or r.phase != "map" or not _has_id(reachable(coop), id):
			return false
		coop.votes[p] = int(id)
		ok = true
	elif name == "unvote":
		if coop.phase != "prep" and coop.phase != "vote":
			return false
		coop.votes[p] = null
		ok = true
	elif name == "ready":
		var keys = _arg(args, 0)
		if coop.phase != "loadout" or not validKeys(r, keys):
			return false
		coop.ready[p] = keys.duplicate()
		ok = true
	elif name == "unready":
		if coop.phase != "loadout":
			return false
		coop.ready[p] = null
		ok = true
	else:
		return false
	if ok:
		sync(coop, stop_done)
	return ok

static func setAway(coop: Dictionary, p: int, away, stop_done := Callable()) -> bool:
	var a = Sim.truthy(away)
	if p < 0 or p >= coop.away.size() or coop.away[p] == a:
		return false
	coop.away[p] = a
	if coop.phase == "over":   # nobody plays for anyone here, but who wants to go on in Endless is asked again
		coop.more = coop.away.map(func(_a): return false)
		return true
	if a:
		coop.votes[p] = null   # the ones still here choose the way
		log_(coop, "The AI is playing for " + coop.names[p] + ".")
	else:   # back: what the game chose for them stands, but a battle that hasn't begun waits for their own word
		if coop.phase == "loadout": coop.ready[p] = null
		log_(coop, coop.names[p] + " is back.")
	sync(coop, stop_done)
	return true

# a saved run goes on without these players: the game plays for them until the run is resumed with them
static func startWithout(coop: Dictionary, missing: Array, stop_done := Callable()) -> void:
	if missing.is_empty(): return
	for p in missing:
		coop.away[p] = true
		log_(coop, "The AI is playing for " + coop.names[p] + ".")
	sync(coop, stop_done)

# ---- a saved run (godot/net/coop_saves.gd) ----
# a copy to keep: what the runs share is kept once, and nobody has voted yet
static func toSave(coop: Dictionary) -> Dictionary:
	var c: Dictionary = coop.duplicate()
	c.runs = coop.runs.map(func(r): return r.merged({"map": null, "tower": null, "visited": null}, true))
	c.votes = coop.votes.map(func(_v): return null)
	c.ready = c.votes.duplicate()
	return c

# the run from such a copy, with everyone back in it; null when this version of the game can't play it on
static func fromSave(c: Dictionary):
	GD.ensure()
	if c.get("phase") not in ["prep", "vote", "loadout"] and not canGoOn(c) or typeof(c.get("runs")) != TYPE_ARRAY or typeof(c.get("map")) != TYPE_DICTIONARY \
			or c.runs.size() != c.get("n") or c.n < 2 or c.n > MAX or [c.names, c.votes, c.ready, c.away].any(func(a): return a.size() != c.n):
		return null
	c.away = c.away.map(func(_a): return false)
	if canGoOn(c): c.more = c.away.duplicate()
	link(c)
	for r in c.runs:
		RunSave.dropLostRelics(r)
		RunSave.upgradeSave(r)
		if r.get("commander") != null and GD.commander(r.commander) == null: return null
		if not r.pool.all(func(e): return Run.BASE(e.id) != null): return null
		if r.get("offer") != null and not r.offer.buildings.all(func(id): return Run.BASE(id) != null): return null
	for row in c.map.floors:
		for nd in row:
			for en in [nd.get("enemy")] + (nd.extra if nd.get("extra") != null else []):
				if en != null and not en.pool.all(func(id): return Run.BASE(id) != null): return null
	return c

static func _done(coop: Dictionary, q: int) -> bool:
	match coop.phase:
		"prep": return coop.runs[q].phase == "map" or _pact(coop.runs[q]) and coop.runs[q].event.get("yes", false)
		"vote": return coop.votes[q] != null or coop.away[q]
		"loadout": return coop.ready[q] != null
	return true

# what a player's buildings count for in each faction and element, relics included, as their own screens count them (tag_counts.gd).
# Everyone sees everyone's (Evan, 2026-12-24: "Yes, show them"), to plan around each other; nothing changes hands
static func counts_of(r: Dictionary) -> Dictionary:
	return Sim.tagCounts(r.pool.map(func(e): return Run.defFor(e)), Run.tagBonus(r))

# what everyone may look at of a player's run: their deck and relics, and what those screens need to show them with that player's own numbers
# (Evan, 2027-01-02: "In coop I should be able to see my allies deck and relics"; godot/ui/core/team_deck.gd). Nothing changes hands
const SEEN := ["pool", "slots", "relics", "boons", "commander", "team", "tier", "endless", "loop"]
static func seen(r: Dictionary) -> Dictionary:
	var out := {}
	for k in SEEN: if r.has(k): out[k] = r[k]
	return out

# what player p sees: their own run, with the shared map, lives and tower, and the team's state under .coop
static func view(coop: Dictionary, p: int) -> Dictionary:
	var r: Dictionary = coop.runs[p]
	var node = Run.node(r, coop.at) if coop.at != null else null
	var v: Dictionary = r.duplicate()
	v.map = coop.map
	v.tower = coop.tower
	v.lives = coop.lives
	v.at = coop.at
	v.visited = coop.visited
	v.result = coop.result if coop.phase == "over" else r.result
	var cols = []; var cnames = []; var done = []; var extra = []
	for i in coop.n:
		cols.append(Players.hex(i))
		cnames.append(Players.COLOURS[i].name)
		done.append(_done(coop, i))
	if node != null and node.get("extra") != null:
		for e in node.extra:
			extra.append(e.name)
	v.coop = {
		"counts": coop.runs.map(counts_of), "decks": coop.runs.map(seen),
		"me": p, "n": coop.n, "seed": coop.seed, "names": coop.names.duplicate(), "colours": cols, "colourNames": cnames,
		"phase": coop.phase, "votes": coop.votes.duplicate(), "roll": coop.roll, "ready": coop.ready.map(func(x): return x != null), "away": coop.away.duplicate(), "done": done, "pact": coop.runs.map(_pact),
		"doing": coop.runs.map(func(x): return x.phase),   # what each of them is at while the team isn't done here (team_strip.gd)
		"battle": coop.battle, "battles": coop.battles.duplicate(), "result": coop.result, "log": coop.log.slice(-8),
		"more": coop.get("more"), "no": coop.get("no"), "extra": extra, "leaders": coop.runs.map(func(x): return x.get("commander")), "uniques": coop.runs.map(func(x): return x.get("unique")),
	}
	return v
