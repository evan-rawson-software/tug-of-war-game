# Checks the marks big attacks leave on the lane (battle/battle_scars.gd): which attacks leave one, that they fade, make room and
# wait while the battle stands still, that two screens drawing the same battle at different speeds show the same marks, and that
# drawing them changes nothing in the battle.
extends "res://godot/tests/test.gd"

const Scars := preload("res://godot/battle/battle_scars.gd")
const View := preload("res://godot/battle/battle_view.tscn")
const L := preload("res://godot/battle/battle_lane.gd")
const ARMY := [["Earthshaker", 44, -3.5], ["Thunder Rider", 40, 0.5], ["Fallen Lancer", 38, 3.6], ["Doomflinger", 30, -1.5], ["Cinder Ghoul", 45, 1.5], ["Rimehorn", 43, 3.0], ["Pikeman", 46, -1.8], ["Dawn Cannon", 30, 4.0]]

class Nobody:
	var recs := {}

func ev(a: String, x := {}) -> Dictionary:
	return {"k": "ab", "a": a, "id": 1, "s": 0, "pos": 50.0, "lat": 0.0, "t": 0.5, "r": 3.0, "b": {"pos": 56.0, "lat": 1.0}}.merged(x, true)

func _initialize() -> void:
	await process_frame      # nodes get ready once the tree runs
	super()

func run() -> bool:
	_marks()
	_battles()
	return true

func _marks() -> void:
	var s := Scars.new(); root.add_child(s)
	var none := Nobody.new()
	for q in [["stomp", "scorch"], ["cinder", "scorch"], ["quake", "crater"], ["wake", "crater"], ["tremor", "crater"], ["breach", "crater"], ["trample", "ice"], ["charge", "bolt"], ["hooked", "gash"]]:
		s.clear(); s.ability(ev(q[0]))
		ok(s.list.size() == 1 and s.list[0].kind == q[1], "%s leaves a %s" % q)
	for a in ["spears", "howl", "consecrate", "mend", "snipe", "embertrail", "bristle", "drain", "execute", "pierce", "mob", "song"]:
		s.clear(); s.ability(ev(a)); ok(s.list.is_empty(), a + " leaves no mark")
	s.clear(); s.ability(ev("breach", {"b": {"pos": 103.5, "lat": 0.0}}))
	ok(s.list[0].x < L.TOWER_X[1] - 2.0, "a blow at the tower marks the ground before it")
	# it deepens, waits, fades and goes
	s.clear(); s.hit("crater", 0, 0, 2.0); s.update(none, 5.0, 5.0); s.hit("crater", 0.4, 0, 2.0)
	ok(s.list.size() == 1 and s.list[0].age == 0.0, "a second blow on the same spot deepens the mark")
	for i in 40: s.hit("crater", 0.0, 0, 2.0)
	ok(s.list[0].size <= 2.6, "and it stops growing")
	s.hit("pit", 0.5, 0, 1.4); ok(s.list.size() == 1, "a shell leaves no hole in ground that is wrecked already")
	s.update(none, 0.0, 1.0); ok(s.list[0].age == 0.0, "it waits while the battle stands still")
	s.update(none, Scars.BIG * 0.8, 0.1); ok(s.list.size() == 1 and s._buf[17] > 0.4 and s._buf[17] < 0.6, "it is half gone near its end")
	ok(s._buf[18] == 0.0, "it no longer glows")
	s.update(none, Scars.BIG * 0.21, 0.1); ok(s.list.is_empty() and not s._mmi.visible, "then it is gone")
	for i in 200: s.hit("scorch", i * 4.0 - 400.0, 0, 1.0)
	ok(s.list.filter(func(x): return x.out == 1.0).size() == Scars.MOST and s.list.size() <= Scars.MOST * 2, "old ones make room")
	s.update(none, 0.1, 0.1)
	for i in 20: s.update(none, 0.1, 0.1)
	ok(s.list.size() == Scars.MOST, "and are gone soon")
	s.clear(); s.update(none, 0.1, 0.1); ok(s._mm.visible_instance_count == 0, "a new battle starts clean")
	s.queue_free()

func fight() -> Dictionary:
	var st := Sim.newBattle(GD.BUILDINGS.slice(0, 6).map(func(b): return b.id), Sim.rollEnemy(3), {})
	Sim.startRound(st)
	for side in 2:
		for q in ARMY:
			for b in GD.BUILDINGS + GD.COMMANDER_BUILDINGS + GD.UNIQUE_BUILDINGS:
				if b.get("unit") != null and b.unit.name == q[0]:
					Sim.makeUnit(st, side, b.unit.duplicate(true), q[1] if side == 0 else 100 - q[1], null, b.faction, b.element, false, q[2])
	return st

func same(st: Dictionary) -> String:
	return str(st.units.map(func(u): return [u.id, u.hp, u.pos, u.lat, u.cd]), st.sides.map(func(s): return s.towerHp), st.round, st.rng.next())

func _battles() -> void:
	var views := []
	for i in 2:
		var v = View.instantiate(); root.add_child(v); v.auto_draw = false; v.overlay.visible = false; views.append(v)
	var sts := [fight(), fight(), fight()]     # drawn once a tick, drawn four times a tick, never drawn
	for i in 2: views[i].show_battle(sts[i])
	var most := 0
	for t in 300:
		for i in 3: Sim.tick(sts[i], L.DT)
		views[0].alpha = 1.0; views[0].draw(L.DT)
		for k in 4: views[1].alpha = (k + 1) / 4.0; views[1].draw(L.DT / 4)
		most = maxi(most, views[0].fx.scars.list.size())
	ok(most >= 4, "a fight leaves marks (%d)" % most)
	var told := views.map(func(v): return v.fx.scars.list.map(func(s): return [s.kind, snappedf(s.x, 0.01), snappedf(s.z, 0.01), s.cell]))
	ok(str(told[0]) == str(told[1]), "both screens show the same marks: %s and %s" % told)
	var end := sts.map(same)
	ok(end[0] == end[2] and end[1] == end[2], "drawing changes nothing in the battle")
	for v in views: v.queue_free()
