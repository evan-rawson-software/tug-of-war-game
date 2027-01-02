# New units are seen to arrive (Evan, 2026-12-29: "It's often not clear when new units are being spawned"): each way a unit can appear has
# its own entrance (godot/battle/entrances.gd) in its side's colour, it ends where the rules have the unit, and it never changes the rules.
#   godot --headless --path . -s godot/tests/entrances_test.gd
extends "res://godot/tests/test.gd"

const View := preload("res://godot/battle/battle_view.tscn")
const Sounds := preload("res://godot/ui/core/sound_map.gd")
const Players := preload("res://godot/run/player_colors.gd")
const DT := 0.05

var v
var st: Dictionary
var heard := []

func _initialize() -> void:
	await process_frame
	super()

func run() -> bool:
	v = View.instantiate(); root.add_child(v); v.auto_draw = false; v.overlay.visible = false
	v.units.arrived.connect(func(how, _at): heard.append(how))
	_wave()
	_extra()
	_each_way()
	_goblin()
	_already_there()
	_cut_short()
	_round_over()
	_speeds()
	_players()
	_same_fight()
	v.free()
	await process_frame
	return true

func battle(ids: Array, opts := {}) -> void:
	st = Sim.newBattle(ids, Sim.rollEnemy(3), opts)
	for s in st.sides: s.gold = 1e7; open_all(s)
	heard.clear()

func put(id: String, si := 0) -> Sim.Building:
	var at = spot(st.sides[si], GD.DEF[id])
	return Sim.place(st, si, id, at[0], at[1], at[2])

# draws on for sec seconds of the battle's clock with the rules at rest, 60 frames a second, and calls each(rec) for whoever is arriving
func watch(sec: float, each := Callable()) -> void:
	for i in roundi(sec * 60):
		st.t += 1.0 / 60; v.draw(1.0 / 60)
		if each.is_valid():
			for r in v.units.recs.values(): if r.come: each.call(r)

func standing() -> bool:
	return v.units.recs.values().all(func(r): return r.come == null and r.node.visible and Vector2(r.node.position.x - r.x, r.node.position.z - r.z).length() < 0.01 and (r.type == "flyer" or absf(r.node.position.y) < 0.01))

func flat(r) -> float: return -(v.units._mesh_of(r.node) as MeshInstance3D).get_instance_shader_parameter("fx").x

# a round's wave: every unit leaps out of its own building, one building after the other, and stands on its place within a second and a half
func _wave() -> void:
	battle(["h_earth", "o_earth", "u_fire"])
	var bs := ["h_earth", "o_earth", "u_fire"].map(func(id): return put(id))
	var homes := {}
	for i in 3: homes[bs[i].uid] = Vector3(-40.0, 2.0, i * 3.0)
	v.units.home_of = func(u): return homes.get(u.src)
	v.show_battle(st); v.draw(0.0)
	Sim.startRound(st)
	v.draw(1.0 / 60)
	var mine: Array = v.units.recs.values().filter(func(r): return r.u.side == 0)
	ok(mine.size() > 3 and mine.all(func(r): return r.come != null and r.come.how == "leap" and r.come.from == homes[r.u.src]), "each unit of the wave leaps out of its own building")
	ok(v.units.recs.values().all(func(r): return r.come and not r.node.visible), "nothing of them is seen before they set out")
	ok(heard.count("leap") <= 2 and heard.has("leap"), "a side's wave is heard once: %s" % [heard])
	var turns := {}
	for r in mine: turns[r.u.src] = minf(r.come.wait, turns.get(r.u.src, 9.0))
	ok(turns.size() == 3 and turns.values().all(func(q): return turns.values().count(q) == 1), "one building after the other: %s" % [turns])
	var high := [0.0]; var cut := [0.0]
	watch(0.55, func(r): if r.node.visible: high[0] = maxf(high[0], r.node.position.y); cut[0] = maxf(cut[0], flat(r)))
	ok(high[0] > 2.0, "they fly over the tower: %.1f" % high[0])
	ok(cut[0] > 0.99, "as cutouts in their side's colour")
	ok(v.units.recs.values().filter(func(r): return r.come and r.come.air()).all(func(r): return v.units_at(v.screen_pos(r.id)).all(func(q): return q[1] != r.id)), "one in the air takes no click from what is under it")
	watch(1.3)
	ok(standing(), "and all stand on their places soon after")
	ok(v.units.recs.values().all(func(r): return flat(r) <= 0.0), "drawn as themselves")
	v.units.home_of = Callable()

# what a bonus or a relic adds comes later and in gold; the building's own don't
func _extra() -> void:
	battle(["o_earth"])
	st.sides[0].rules["egg"] = true
	st.round = 2   # Broodmother's Egg works every 2nd
	var b := put("o_earth")
	v.show_battle(st); v.draw(0.0)
	var n := int(Sim.effectiveSpec(st.sides[0], b).n)
	Sim.startRound(st)
	v.draw(1.0 / 60)
	var mine: Array = v.units.recs.values().filter(func(r): return r.u.side == 0)
	var more: Array = mine.filter(func(r): return r.come.extra)
	ok(mine.size() > n and more.size() == mine.size() - n, "%d of %d are extra" % [more.size(), mine.size()])
	ok(more.map(func(r): return r.come.wait).min() > mine.filter(func(r): return not r.come.extra).map(func(r): return r.come.wait).max(), "and they come last")
	# a whole building's units a second time
	Sim.spawnBuilding(st, 0, b, 0.5, true, true)
	ok(st.units.slice(-n).all(func(u): return u.extra), "units sent again are all extra")

func arrive(call: Callable, how: String, sound := "") -> void:
	heard.clear()
	var was := {}
	for u in st.units: was[u.id] = true
	call.call()
	st.t += 0.01; v.draw(1.0 / 60)
	var new: Array = v.units.recs.values().filter(func(r): return not was.has(r.id) or r.age < 0.02)
	ok(new.size() > 0 and new.all(func(r): return r.come != null and r.come.how == how), "%s: %s" % [how, new.map(func(r): return [r.u.name, r.come.how if r.come else ""])])
	for r in new: ok(r.come == null or r.come.col == v.units.team_col(r.u.side), how + ": in its side's colour")
	watch(1.6)
	ok(standing(), how + ": it ends on its place")
	if sound != "": ok(heard.has(sound) and Sounds.ARRIVAL.has(sound), "%s: it is heard (%s)" % [how, heard])

func unit(si: int, id: String, pos: float, lat := 0.0) -> Sim.Unit:
	var d: Dictionary = GD.DEF[id]
	var u: Sim.Unit = Sim.makeUnit(st, si, d.unit.duplicate(true), pos, null, d.faction, d.element, false, lat)
	u.spd = 0.0
	return u

func _each_way() -> void:
	battle(["h_earth"])
	v.show_battle(st); Sim.startRound(st)
	st.units.clear(); Sim.indexUnits(st)
	var gone := unit(0, "h_earth", 20.0); var foe := unit(1, "h_earth", 60.0)
	v.draw(0.0); watch(0.1)
	arrive(func(): Sim.raise(st, gone), "rise")
	arrive(func(): Sim.raise(st, foe), "rise")
	arrive(func(): Sim.summon(st, 0, "colossus", 6.0), "giant", "giant")
	arrive(func(): Sim.summon(st, 1, "greaterDemon", 50.0), "gate", "gate")
	arrive(func(): Sim.summon(st, 0, "gobling", 40.0), "tumble", "tumble")
	# a Skeleton comes up from under the ground
	var u = Sim.raise(st, gone)
	var id: int = u.id if u is Sim.Unit else st.units.back().id
	st.t += 0.01; v.draw(1.0 / 60)
	ok(v.units.recs[id].node.position.y < -0.5, "a Skeleton starts under the ground")
	# the pieces of one that splits hop out of it, with nothing on top of that
	var big := unit(0, "o_earth", 30.0)
	watch(1.0)
	big.traits = big.traits.merged({"splitting": 0.35}); big.hp = 0.0
	Sim.kill(st, big, null, null)
	st.t += 0.01; v.draw(1.0 / 60)
	var pieces: Array = v.units.recs.values().filter(func(r): return r.u.piece)
	ok(pieces.size() > 1 and pieces.all(func(r): return r.come and r.come.how == "piece"), "pieces")
	watch(1.6)
	ok(standing(), "the pieces land on their places")

# a goblin is seen on its stone, and its model goes back when the stone is down
func _goblin() -> void:
	battle(["h_earth"])
	v.show_battle(st); Sim.startRound(st)
	st.units.clear(); Sim.indexUnits(st)
	for s in st.sides: s.towerCd = 1e9
	var u := unit(0, "o_fire", 40.0); unit(1, "h_earth", 52.0)
	u.cd = 0.0; u.atk = 1
	v.draw(0.0)
	var rode := false; var jumped := false
	for i in 80:
		Sim.tick(st, DT); v.alpha = 1.0; v.draw(DT)
		if v.fx._shots.any(func(s): return s.has("rider")): rode = true
		for r in v.units.recs.values(): if r.u.name == "Flung Goblin" and r.come: jumped = true
		if jumped: break
	ok(rode and jumped, "a goblin flies with the stone and tumbles off it: %s, %s" % [rode, jumped])
	v.show_battle(st)
	ok(v.units.get_children().filter(func(n): return n.name.begins_with("gob")).is_empty(), "no goblin is left hanging in the air")

# whoever is there when we start to look (a battle joined in the middle) has no entrance
func _already_there() -> void:
	battle(["h_earth"]); put("h_earth")
	Sim.startRound(st)
	v.show_battle(st); v.draw(1.0 / 60)
	ok(v.units.recs.size() > 0 and v.units.recs.values().all(func(r): return r.come == null) and standing(), "units already there just stand there")

# one that falls or is swept away in the middle of it leaves nothing behind
func _cut_short() -> void:
	battle(["h_earth"]); put("h_earth")
	v.show_battle(st); v.draw(0.0); Sim.startRound(st)
	v.draw(1.0 / 60); watch(0.2)
	for u in st.units.duplicate(): Sim.kill(st, u, null, null)
	Sim.tick(st, DT); v.draw(DT)
	var down: Array = v.units.recs.values().filter(func(r): return r.u.dead)
	ok(down.size() > 0 and down.all(func(r): return r.come == null and r.dying >= 0), "the fallen have no entrance")
	v.draw(DT); v.show_battle(st)
	ok(v.units.entrances._marks.is_empty() and v.units.entrances._lights.is_empty(), "nothing left on the ground for the next battle")

# the round ends while they are still coming: they come all the same, though the battle's clock stands still
func _round_over() -> void:
	battle(["h_earth"]); put("h_earth")
	v.show_battle(st); v.draw(0.0); Sim.startRound(st)
	v.draw(1.0 / 60)
	st.phase = "build"
	ok(v.units.recs.values().any(func(r): return r.come != null), "some are still coming as the round ends")
	for i in 120: v.draw(1.0 / 60)
	ok(standing(), "and they stand on their places in the build phase")

# at any speed it is over soon, and at x4 it still takes long enough to see; paused it stands still
func _speeds() -> void:
	for speed in [1, 2, 4]:
		battle(["h_earth"]); put("h_earth")
		v.show_battle(st); v.draw(0.0); Sim.startRound(st)
		var sec := 0.0
		while sec < 5.0:
			st.t += speed / 60.0; v.draw(1.0 / 60); sec += 1.0 / 60
			if v.units.recs.values().all(func(r): return r.come == null): break
		ok(sec > 0.3 and sec < 1.6, "x%d: %.2f s" % [speed, sec])
	battle(["h_earth"]); put("h_earth")
	v.show_battle(st); v.draw(0.0); Sim.startRound(st)
	v.draw(1.0 / 60); watch(0.3)
	var was: Array = v.units.recs.values().map(func(r): return r.node.position)
	for i in 20: v.draw(1.0 / 60)
	ok(was == v.units.recs.values().map(func(r): return r.node.position), "paused, they hang still")

# co-op: in the colour of the player whose unit it is
func _players() -> void:
	battle(["h_earth"], {"coop": range(3).map(func(i): return {"ids": ["o_earth"], "enemy": Sim.rollEnemy(31 + i), "player": {}, "foe": {}})})
	for si in st.sides.size(): if st.sides[si].team == 0: put("h_earth" if si == 0 else "o_earth", si)
	v.show_battle(st); v.draw(0.0); Sim.startRound(st)
	v.draw(1.0 / 60)
	var cols := {}
	for r in v.units.recs.values():
		if r.u.side == 0: cols[r.u.owner] = r.come.col
	ok(cols.size() == 4 and cols.values().all(func(c): return cols.values().count(c) == 1), "four players, four colours: %s" % [cols])
	watch(1.8)
	ok(standing(), "all of them on their places")

# drawn or not, the fight is the same
func _same_fight() -> void:
	var ends := []
	for drawn in [false, true]:
		battle(["h_earth", "o_earth", "u_frost"], {"seed": 7})
		for id in ["h_earth", "o_earth", "u_frost"]: put(id)
		if drawn: v.show_battle(st); v.draw(0.0)
		Sim.startRound(st)
		var n := 0
		while st.phase == "combat" and n < 400:
			Sim.tick(st, DT); n += 1
			if drawn: v.draw(DT)
		ends.append([n, st.rng.next(), st.units.map(func(u): return [u.id, u.pos, u.hp]), st.sides.map(func(s): return s.towerHp)])
	ok(ends[0] == ends[1], "drawn or not, the fight is the same")
