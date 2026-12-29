# Fallen units that get up as Skeletons (Evan, 2026-12-26: "Check the undying obelisk, I dont see any skeletons being created"): they rise
# whenever the card says so, and each one is seen: an event for the effect and the sound, a skull over the crowd and a ring at its feet.
#   godot --headless --path . -s godot/tests/skeletons_test.gd
extends "res://godot/tests/test.gd"

const Value := preload("res://godot/bots/value_bot.gd")
const View := preload("res://godot/battle/battle_view.tscn")
const Abilities := preload("res://godot/battle/battle_abilities.gd")
const Sounds := preload("res://godot/ui/core/sound_map.gd")
var st: Dictionary
var s: Sim.SideState

func run() -> bool:
	_every_spawner()
	_only_beside_it()
	_pick_up()
	_strength()
	_other_ways()
	_fights([])
	_fights([{"ids": ["o_earth", "d_fire", "u_frost"], "enemy": Sim.rollEnemy(31), "player": {}, "foe": {}}])
	await _seen()
	return true

func battle(opts := {}) -> void:
	st = Sim.newBattle(["u_frost"] + GD.BUILDINGS.map(func(d): return d.id).filter(func(id): return id != "u_frost"), Sim.rollEnemy(3), opts)
	for side in st.sides:
		side.gold = 1e7
		open_all(side)
	s = st.sides[0]
	st.sides[1].placed = []; st.sides[1].cells = {}

# the obelisk's place beside the building b, or away from it
func obelisk(b: Sim.Building, beside := true, si := 0) -> Sim.Building:
	for y in int(GD.CFG.gridH):
		for x in int(GD.CFG.gridW):
			var ob = Sim.place(st, si, "u_frost", x, y, 0)
			if ob == null: continue
			if Sim.neighbors(st.sides[si], ob).has(b) == beside: return ob
			Sim.sell(st, si, ob.uid)
	return null

func put(id: String) -> Sim.Building:
	var at = spot(s, GD.DEF[id])
	return Sim.place(st, 0, id, at[0], at[1], at[2])

func rises() -> Array: return st.fx.filter(func(f): return f.k == "ab" and f.a in ["rise", "grave"]).map(func(f): return f.up)
func up() -> Array: return st.units.filter(func(u): return not u.dead and u.name == GD.SUMMONS.skeleton.name)

# every unit of b falls: [how many did, the Skeletons up after it]
func fell(b: Sim.Building) -> Array:
	Sim.startRound(st)
	if st.units.filter(func(u): return u.src == b.uid).is_empty(): st.round = 2; Sim.spawnBuilding(st, 0, b)   # the Cradle's Titan sleeps until round 3
	if st.units.filter(func(u): return u.src == b.uid).is_empty(): st.round = 3; Sim.spawnBuilding(st, 0, b)
	st.fx.clear()
	var mine: Array = st.units.filter(func(u): return u.src == b.uid)
	for u in mine:
		if u.traits.get("phoenix"): b.phoenixRound = st.round   # it has had its own second life
		Sim.kill(st, u, null, null)
	return [mine.size(), up()]

func _every_spawner() -> void:
	for d in GD.BUILDINGS:
		if d.kind != "spawner": continue
		battle()
		var b := put(d.id)
		if obelisk(b) == null: ok(false, "room beside " + d.id); continue
		var r := fell(b)
		ok(r[0] > 0 and r[1].size() == r[0], "%s: %d fell, %d Skeletons" % [d.id, r[0], r[1].size()])
		ok(rises() == r[1].map(func(u): return u.id), "%s: each Skeleton is shown" % d.id)
		for u in r[1]: Sim.kill(st, u, null, null)
		ok(up().is_empty(), d.id + ": once")

func _only_beside_it() -> void:
	battle()
	var b := put("h_earth")
	ok(obelisk(b, false) != null, "room away from it")
	var r := fell(b)
	ok(r[0] > 0 and r[1].is_empty() and rises().is_empty(), "no Skeletons from a building that isn't adjacent")

func _pick_up() -> void:
	battle()
	var b := put("h_earth")
	var ob := obelisk(b)
	var at := [ob.x, ob.y]
	ok(Sim.lift(st, 0, ob.uid) and not Sim.effectiveSpec(s, b).traits.has("summonOnDeath"), "picked up, it does nothing")
	ok(Sim.put(st, 0, ob.uid, at[0], at[1]), "placed again")
	var r := fell(b)
	ok(r[0] > 0 and r[1].size() == r[0], "and its Skeletons rise again")

# a share of the fallen unit's health and damage, the same with and without the Undead bonus, and never less than a plain Skeleton's
func _strength() -> void:
	var share := float(GD.CFG.skeletonPct)
	for bonus in [false, true]:
		battle()
		var b := put("u_fire" if bonus else "h_frost")
		b.level = 3
		obelisk(b)
		if bonus: put("u_storm")
		ok((s.lv("Undead") >= 2) == bonus, "the bonus")
		var was: Dictionary = Sim.effectiveSpec(s, b)
		var r := fell(b)
		ok(r[1].size() == r[0] and r[1].all(func(u): return is_equal_approx(u.maxHp, was.hp * share) and u.hp == u.maxHp and is_equal_approx(u.dmg / u.ivl, was.dmg / was.ivl * share) and u.at == was.at), "70%% of what fell (%s)" % b.def.id)
	battle()
	var b := put("o_fire")
	obelisk(b)
	ok(fell(b)[1].all(func(u): return u.maxHp >= GD.SUMMONS.skeleton.hp and u.dmg >= GD.SUMMONS.skeleton.dmg), "never weaker than a plain Skeleton")
	# four Earth: its shield is a share of the health it gets up with, not of a plain Skeleton's
	for path in [null, "A"]:
		battle({"player": {"tagBonus": {"Earth": 4}}})
		b = put("h_frost")
		var ob := obelisk(b)
		if path != null: ob.level = 4; ob.path = path
		var l: Array = fell(b)[1]
		ok(l.size() == 2 and l.all(func(u): return is_equal_approx(u.shield, u.maxHp * GD.CFG.stoneskin4)), "Earth's shield on a Skeleton: %s" % [l.map(func(u): return [u.maxHp, u.shield])])

# the Undead bonus, the Boneyard's kills and the twist Restless Dead
func _other_ways() -> void:
	var was: float = GD.CFG.reanimChance
	GD.CFG.reanimChance = 1.0
	battle()
	var b := put("u_fire"); put("u_storm")
	var r := fell(b)
	GD.CFG.reanimChance = was
	ok(r[0] > 0 and r[1].size() == r[0] and rises().size() == r[0], "Reanimation: each Skeleton is shown")
	battle({"twists": ["restless"]})
	r = fell(put("h_earth"))
	ok(r[0] > 0 and r[1].size() == r[0] and rises().size() == r[0] and r[1].all(func(u): return u.owner == 1), "Restless Dead: each Skeleton is shown")
	battle()
	put("u_earth"); put("h_earth")
	Sim.startRound(st)
	st.fx.clear()
	var hurler: Sim.Unit = st.units.filter(func(u): return u.traits.has("summonOnKill"))[0]
	var foe = Sim.summon(st, 1, "gobling", 60.0)
	Sim.kill(st, foe, hurler, null)
	ok(up().size() == 1 and rises() == [up()[0].id], "Grave shot: its Skeleton is shown")

# whole fights: every fallen unit of an adjacent building gets up, whatever felled it
func _fights(coop: Array) -> void:
	var n := 0; var most := 0
	for sd in 3:
		st = Sim.newBattle(["h_earth", "o_earth", "h_fire", "u_frost"], Sim.rollEnemy(sd * 97 + 11), {"seed": sd + 1, "coop": coop.duplicate(true)})
		s = st.sides[0]
		var r := Value.Rand.new(sd)
		var mine: Array = range(st.sides.size()).filter(func(i): return st.sides[i].team == 0)
		while st.phase != "over" and st.round < 9:
			for si in mine:
				var side: Sim.SideState = st.sides[si]
				if si > 0 and side.placed.is_empty():
					var at = spot(side, GD.DEF.o_earth)
					if at != null: Sim.place(st, si, "o_earth", at[0], at[1], at[2])
				if side.placed.size() and not side.placed.any(func(b): return b.def.id == "u_frost"): obelisk(side.placed[0], true, si)
			Value.build(st, r, ["h_earth", "o_earth", "h_fire"])
			Sim.startRound(st)
			var marked := {}; var shown := {}; var down := 0
			while st.phase == "combat":
				for u in st.units: if u.owner in mine and not u.summon and u.traits.has("summonOnDeath"): marked[u.id] = u
				Sim.tick(st, float(GD.CFG.dt))
				if st.phase != "combat": break   # who falls in the round's last tick is shown no more
				down = marked.values().filter(func(u): return u.dead).size()
				for f in st.fx: if f.k == "ab" and f.a == "rise": shown[f.up] = true
			n += down
			most = maxi(most, down)
			ok(shown.size() >= down, "seed %d, round %d: %d fell, %d got up" % [sd, st.round, down, shown.size()])
	ok(n > 30, "%d fell in these fights" % n)

# what the screen makes of it
func _seen() -> void:
	ok(Abilities.T0.has("rise") and Sounds.ABILITY.has("rise"), "an effect and a sound")
	battle()
	var r := fell([put("h_earth")].map(func(b): obelisk(b); return b)[0])
	var v = View.instantiate(); root.add_child(v); v.auto_draw = false
	await process_frame
	v.overlay.visible = false
	v.show_battle(st)
	var view = v.units
	view._fresh = false      # they get up before our eyes
	view.update(st, 0.0, 1.0, true)
	var u: Sim.Unit = r[1][0]
	var rec = view.recs[u.id]
	view.rise(u.id, Vector3(rec.x, 1.0, rec.z))
	ok(rec.kind.slug == "skeleton" and rec.raised and view.risen.size() == 1, "marked as risen")
	view.update(st, 0.01, 1.0, false)
	ok(rec.node.visible and rec.node.position.y < -0.5, "it starts under the ground")
	for i in 24: view.update(st, 0.05, 1.0, false)
	ok(is_equal_approx(rec.node.position.y, 0.0), "and stands on it soon after")
	view.rise(-5, Vector3.ZERO)
	ok(view.risen.size() == 2, "a skull also for one that is down again already")
	view.clear()
	ok(view.risen.is_empty(), "none left for the next battle")
	v.free()
	await process_frame
