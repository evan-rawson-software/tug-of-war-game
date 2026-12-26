# Split Lane, the mid-run boss's battle (Evan, 2026-12-24: "the lane is split in two, you pick which lane you want your units from
# each building to spawn"): who may pick what and when, that units keep to their building's road, that the enemy uses both, that
# co-op copies stay in step and that a recorded battle plays again the same. The screen's side is in battle_ui/tests/riven_test.gd,
# the split itself in strips_test.gd.
extends "res://godot/tests/test.gd"

const Value := preload("res://godot/bots/value_bot.gd")
const Echo := preload("res://godot/steam/echo_store.gd")
const IDS := ["h_fire", "h_frost", "o_fire", "e_earth", "d_frost", "u_shadow"]

func run() -> bool:
	_run_map()
	_income()
	_pick()
	_walk()
	_enemy()
	for n in [2, 3, 4]: _team(n)
	_record()
	return true

func battle(s := 3, twists := ["riven"], more := {}) -> Dictionary:
	return Sim.newBattle(IDS, Sim.rollEnemy(s), {"twists": twists}.merged(more))

func put(st: Dictionary, si: int, id: String, lane := -1):
	var side: Sim.SideState = st.sides[si]
	side.gold = 99990.0; Sim.setUnlocked(side, 9)
	var at = Value.spot(side, GD.DEF[id])
	return Sim.place(st, si, id, at[0], at[1], at[2], lane) if at != null else null

# only the mid-run boss has it, on every map, and it reaches the battle
func _run_map() -> void:
	for s in [1, 2, 3]:
		var r := Run.newRun(s)
		for row in r.map.floors:
			for n in row:
				if n.get("enemy") == null: continue
				ok((n.enemy.get("modifier") == "riven") == (n.type == "midboss"), "%s on floor %d" % [n.type, n.floor + 1])
				if n.type == "midboss": ok(Run.twist(n) != null and Run.twist(n).name == "Split Lane", "the map says so")

# he gets back what he earns less before the middle of the run, and never more than the player (Evan, 2026-12-17), so nothing in later loops of Endless
func _income() -> void:
	var back := float(Run.twist({"enemy": {"modifier": "riven"}}).v.income)
	for x in [[-back, 0.0], [-back - 3, -3.0], [-back + 1, 0.0], [0.0, 0.0]]:
		var st := battle(3, ["riven"], {"enemy": {"income": x[0]}})
		ok(st.sides[1].bonusIncome == x[1] and st.sides[0].bonusIncome == 0, "his income of %s becomes %s" % [x[0], st.sides[1].bonusIncome])

func _pick() -> void:
	var st := battle()
	ok(Sim.riven(st) and st.strips == 2, "two roads")
	var a = put(st, 0, IDS[0]); var b = put(st, 0, IDS[1]); var c = put(st, 0, IDS[2], 1)
	ok([a.strip, b.strip, c.strip] == [0, 1, 1], "the emptier road, or the one asked for: %s" % [[a.strip, b.strip, c.strip]])
	var gold: float = st.sides[0].gold
	ok(Sim.setLane(st, 0, a.uid, 1) and a.strip == 1 and st.sides[0].gold == gold, "changed for free")
	ok(not Sim.setLane(st, 0, a.uid, 1) and not Sim.setLane(st, 0, a.uid, 2) and not Sim.setLane(st, 0, 999, 0), "nothing to change, no such road, no such building")
	ok(Sim.setLane(st, 0, a.uid, 0), "and back")
	Sim.startRound(st)
	ok(not Sim.setLane(st, 0, a.uid, 1) and a.strip == 0, "not while they fight")
	var plain := battle(3, [])
	var p = put(plain, 0, IDS[0])
	ok(not plain.strips and p.strip == -1 and not Sim.setLane(plain, 0, p.uid, 1), "any other battle has one lane and nothing to pick")

# units come on their building's road, stay on it when the building changes, and nobody fights across
func _walk() -> void:
	var st := battle(5)
	for i in IDS.size(): put(st, 0, IDS[i], i % 2)
	var first: Sim.Building = st.sides[0].placed[0]
	var old := {}
	var wrong := 0; var across := 0; var moved := 0; var on := [{}, {}]
	for r in 6:
		if st.phase != "build": break
		if r == 2:
			for u in st.units: if u.side == 0 and u.src == first.uid: old[u.id] = u.strip
			Sim.setLane(st, 0, first.uid, 1 - first.strip)
		Sim.startRound(st)
		for u in st.units:
			if old.has(u.id): continue
			var b := Sim.byUid(st.sides[u.owner], u.src)
			if b != null and u.pos < 7 and u.side == 0 and b.strip != u.strip and r != 2: wrong += 1
		while st.phase == "combat":
			Sim.tick(st, 0.05)
			for u in st.units:
				on[u.side][u.strip] = true
				if old.has(u.id) and u.strip != old[u.id]: moved += 1
				if u.tg != null and u.tg.strip != u.strip: across += 1
	ok(on[0].size() == 2, "your units are on both roads")
	ok(wrong == 0 and across == 0 and moved == 0, "%d on the wrong road, %d fighting across, %d moved over" % [wrong, across, moved])

# the enemy sends units down both roads once it has two buildings that send any
func _enemy() -> void:
	var both := 0; var could := 0
	for s in 12:
		var st := battle(s + 1)
		for i in 3: put(st, 0, IDS[i])
		for r in 6:
			if st.phase != "build": break
			Sim.startRound(st)
			while st.phase == "combat": Sim.tick(st, 0.05)
		var sp: Array = st.sides[1].placed.filter(func(b): return b.def.kind == "spawner")
		ok(sp.all(func(b): return b.strip == 0 or b.strip == 1), "each on a road")
		if sp.size() > 1:
			could += 1
			if sp.any(func(b): return b.strip == 0) and sp.any(func(b): return b.strip == 1): both += 1
	ok(could > 6 and both >= could * 0.7, "on both roads in %d of %d" % [both, could])

# co-op: two roads for a team of any size, both open to everyone, and two copies fed the same choices agree
func _team(n: int) -> void:
	var make := func() -> Dictionary:
		return Sim.newBattle(IDS, Sim.rollEnemy(n), {"twists": ["riven"], "coop": range(1, n).map(func(k): return {"ids": IDS, "enemy": Sim.rollEnemy(n * 10 + k)})})
	var l := [make.call(), make.call()]
	var g := Value.Rand.new(n)
	ok(l[0].strips == 2, "two roads for %d" % n)
	var used := {}
	for r in 4:
		if l[0].phase != "build": break
		for p in n:
			var id: String = IDS[(r + p) % IDS.size()]
			var lane: int = g.pick(2)
			for st in l: put(st, 2 * p, id, lane)
			for b in l[0].sides[2 * p].placed:
				used[b.strip] = true
				if g.next() < 0.4: for st in l: Sim.setLane(st, 2 * p, b.uid, 1 - Sim.byUid(st.sides[2 * p], b.uid).strip)
		for st in l:
			Sim.startRound(st)
			while st.phase == "combat": Sim.tick(st, 0.05)
	var sig := func(st): return [st.round, st.sides[0].towerHp, st.sides[1].towerHp, st.units.map(func(u): return [u.id, u.strip, u.pos, u.lat, u.hp]), st.sides.map(func(s): return s.placed.map(func(b): return [b.uid, b.strip]))]
	ok(used.size() == 2 and sig.call(l[0]) == sig.call(l[1]), "%d players in step" % n)

# a battle on it, recorded for an Echo, plays again to the same end: the roads picked are in it
func _record() -> void:
	var foe := Sim.rollEnemy(4)
	var setup := {"playerIds": IDS, "enemy": foe, "opts": {"twists": ["riven"], "ai": {}}}
	var rec := Echo.begin({"run_seed": 1}, setup)
	var st := Sim.newBattle(IDS, foe, setup.opts)
	var g := Value.Rand.new(9)
	while st.phase != "over" and st.round < 60:
		Value.build(st, g, IDS)
		for b in st.sides[0].placed: if g.next() < 0.3: Sim.setLane(st, 0, b.uid, 1 - b.strip)
		Sim.startRound(st)
		while st.phase == "combat": Sim.tick(st, 0.05)
	ok(rec.acts.any(func(a): return a[1] == "lane"), "picks are recorded")
	var res := Echo.check(JSON.parse_string(JSON.stringify(Echo.finish(rec, st.winner == 0))))
	ok(res.ok, "it plays again the same: " + str(res.why))
