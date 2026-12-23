# The Ashen Warlord on the lane (godot/battle/warlord.gd, battle_units.gd): he comes out of his gate once, while the battle stands
# still, and not again after a reload or in a later round; a round that starts early cuts it short; and both his blows, the
# sweep and the slam, land on the tick the rules deal the damage, with the blade where the clip has it, however much he is struck.
extends "res://godot/tests/test.gd"

const Units := preload("res://godot/battle/battle_units.gd")
const L := preload("res://godot/battle/battle_lane.gd")

var st: Dictionary
var view

func run() -> bool:
	view = Units.new()
	root.add_child(view)
	ok(view.slug_of({"name": "The Ashen Warlord", "kind": "melee"}) == "the_ashen_warlord" and not view.kind("the_ashen_warlord").scene.resource_path.contains("wight"), "he is drawn with his own model")
	_once()
	_cut_short()
	_blows()
	view.clear(); view.free()
	return true

func battle() -> void:
	view.clear()
	st = Sim.newBattle(["h_fire"], Sim.rollEnemy(5), {"enemy": {"rules": {"warlord": true}, "towerHp": 1700}})
	empty_lane()

func empty_lane() -> void:
	Sim.startRound(st)
	st.units = st.units.filter(func(u): return u.lord)
	Sim.indexUnits(st)

func gate() -> void:
	view.update(st, 0.0, 1.0, true, 0.05)
	st.sides[1].towerHp = st.sides[1].towerMaxHp * float(GD.CFG.gateAt) - 1
	Sim.tick(st, L.DT)
	view.update(st, L.DT, 1.0, true, L.DT)

# seconds in which the battle's clock stands still
func wait(secs: float) -> void:
	for i in int(secs / 0.05): view.update(st, 0.0, 1.0, false, 0.05)

func _once() -> void:
	battle()
	gate()
	ok(st.phase == "build" and st.get("lord") != null, "his gate has burst")
	var r = view.recs.get(st.lord.id)
	ok(r != null and r.boss != null and r.boss.coming(), "he comes out as it does")
	if r == null: return
	wait(1.0)
	ok(near(r.abil_t, 1.05) or absf(r.abil_t - 1.05) < 0.06, "on real time, while the battle stands still")
	wait(r.kind.clips.get("emerge", 1.0))
	ok(not r.boss.coming() and r.anim == "idle", "and then stands")
	empty_lane()
	for i in 20: Sim.tick(st, L.DT); view.update(st, L.DT, 1.0, true, L.DT)
	ok(r.anim == "walk" and not r.boss.emerged, "and walks when the round starts")
	Sim.endRound(st)
	view.update(st, 0.0, 1.0, true, 0.05)
	ok(not r.boss.coming(), "he doesn't come out again after the next round")
	view.clear()
	view.update(st, 0.0, 1.0, true, 0.05)
	r = view.recs[st.lord.id]
	ok(not r.boss.coming() and r.anim == "idle", "nor when the battle is loaded with him already out")

func _cut_short() -> void:
	battle()
	gate()
	wait(0.3)
	empty_lane()
	Sim.tick(st, L.DT); view.update(st, L.DT, 1.0, true, L.DT)
	var r = view.recs[st.lord.id]
	ok(not r.boss.coming() and r.anim != "ability", "a round that starts early cuts it short")

func _blows() -> void:
	battle()
	gate()
	empty_lane()
	st.lord.pos = 50.0; st.lord.spd = 0.0
	var spec: Dictionary = {"name": "Dummy", "kind": "melee", "hp": 1e6, "dmg": 10.0, "ivl": 0.3, "rng": 2.5, "spd": 0.0, "dt": "Piercing", "at": "Medium", "rad": 0.8, "traits": {}}
	var d := Sim.makeUnit(st, 0, spec, 47.6, null, null, null, false, 0.0)
	var seen := {}; var off := 0.0; var bent := 0.0; var staggers := 0
	var life: float = st.lord.maxHp
	for i in 360:
		if st.phase != "combat": empty_lane(); st.units.append(d); Sim.indexUnits(st)
		if st.lord.hp < life * 0.2: st.lord.hp = life
		elif i % 60 == 30: st.lord.hp = maxf(life * 0.1, st.lord.hp - life / 4.0)
		var was: float = d.hp
		Sim.tick(st, L.DT)
		view.update(st, L.DT, 1.0, true, L.DT)
		var r = view.recs[st.lord.id]
		if r.boss.stagger_t < 0.01 + L.DT: staggers += 1
		if d.hp < was:
			var own: bool = r.anim == "grand"
			seen["ability" if own else r.anim] = seen.get("ability" if own else r.anim, 0) + 1
			off = maxf(off, absf(r.ap.current_animation_position - (r.kind.ability_hit if own else r.kind.hit)))
			for q in r.boss._wrote.values(): bent = maxf(bent, (q[0] as Quaternion).angle_to(q[1]))
	ok(seen.get("attack", 0) >= 3 and seen.get("ability", 0) >= 3 and seen.size() == 2, "both his blows land, by turns: %s" % seen)
	ok(off < 0.001, "each on its own frame, not %.3f s off it" % off)
	ok(bent < 0.001, "and no knock moves the blade as it lands (%.3f)" % bent)
	ok(staggers >= 3, "he staggers as his life goes: %d times" % staggers)
