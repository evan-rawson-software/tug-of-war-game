# How each tower shoots (Evan, 2026-12-26: "Some towers should shoot arrows, others can shoot a gun or a spell"): every commander has a kind,
# it is drawn in the colour of the tower's element, heard with its own sound, and strikes at the same moment as an arrow would. A team's shots
# are each their own player's kind; the enemy's tower keeps its arrows.
extends "res://godot/tests/tower_aim_test.gd"

const TowerShot := preload("res://godot/battle/tower_shot.gd")
const Sounds := preload("res://godot/ui/core/sound_map.gd")
const DRAWN := {"arrow": "big", "gun": "gun", "spell": "spell"}

var v
var heard := []

func run() -> bool:
	for c in GD.RUN.COMMANDERS: ok(TowerShot.KINDS.has(c.id), "tower_shot.gd says how %s's tower shoots" % c.name)
	var names := {}
	for k in DRAWN:
		names[Sounds.EFFECT[TowerShot.HEARD[k]][0]] = true
		ok(TowerShot.LONG.has(k) and TowerShot.RISE.has(k), "how large a %s is" % k)
	ok(names.size() == DRAWN.size(), "each kind has a sound of its own: %s" % [names.keys()])
	ok(TowerShot.KINDS.values().all(func(k): return DRAWN.has(k)) and DRAWN.keys().all(func(k): return k in TowerShot.KINDS.values()), "every kind is known, and used")
	v = View.instantiate(); root.add_child(v); v.auto_draw = false; v.overlay.visible = false
	v.fx.heard.connect(func(k, _at): heard.append(k))
	for cmd in [""] + GD.RUN.COMMANDERS.map(func(c): return c.id): _alone(cmd)
	_enemy()
	for n in [2, 3, 4]: _together(n)
	_sung()
	v.queue_free()
	return true

func batch(kind: String): return {"big": v.fx.big, "gun": v.fx.shells, "spell": v.fx.stars}[kind]

func _alone(cmd: String) -> void:
	var how: String = TowerShot.KINDS.get(cmd, TowerShot.USUAL)
	var cols := {}
	for el in ["", "Fire", "Frost"]:
		var st := ready(1, {} if cmd == "" else {"rules": {"commander": cmd}})
		st.sides[0].towerEl = el
		v.show_battle(st)
		var e := foe(st, 20.0)
		for i in 3: v.draw(DT)
		heard.clear()
		var n := flight("tower"); var last := -1e9; var struck := -1
		for i in n + 1:
			tick(st); st.sides[0].towerCd = 1e9
			if struck < 0 and e.hp < e.maxHp: struck = i
			for part in [0.25, 0.75]:
				v.alpha = part; v.draw(DT / 2)
				for s in v.fx._shots:
					ok(s.kind == DRAWN[how] and batch(s.kind).n == v.fx._shots.size(), "%s %s: a %s is drawn (%s)" % [cmd, el, how, s.kind])
					cols[el] = Color(s.col)
					var b: PackedFloat32Array = batch(s.kind).buf; var p := Vector3(b[3], b[7], b[11])
					ok(p.x >= last - 0.01, "%s: it flies on" % cmd); last = p.x
		ok(heard.count(TowerShot.HEARD[how]) == 1 and heard.filter(func(k): return k in TowerShot.HEARD.values()).size() == 1, "%s: it is heard once, as a %s: %s" % [cmd, how, heard])
		ok(struck == n, "%s: a %s strikes when an arrow would: %d, %d" % [cmd, how, struck, n])
		for i in 12: tick(st); v.draw(DT)
		ok(v.fx._leaving.is_empty() and v.fx._shots.is_empty(), "%s: nothing of it stays" % cmd)
	ok(cols.size() == 3 and cols[""] != cols.Fire and cols.Fire != cols.Frost, "%s: its colour is its element's, or its side's: %s" % [cmd, cols])

func _enemy() -> void:
	var st := ready(1, {"rules": {"commander": "hadrum"}})
	for s in st.sides: s.towerCd = 1e9
	st.sides[1].towerCd = 0.0
	v.show_battle(st)
	put(st, grunt(), 0, end - 15.0, 0.0, true)
	tick(st); v.draw(DT)
	ok(v.fx._shots.size() == 1 and v.fx._shots[0].kind == "big", "the enemy's tower keeps its arrows")

func _together(n: int) -> void:
	var ids: Array = ["hadrum", "ilvane", "magra", "hadrum"].slice(0, n)
	var coop := range(1, n).map(func(i): return {"ids": ["h_earth"], "enemy": Sim.rollEnemy(4 + i), "player": {"rules": {"commander": ids[i]}}})
	var st := Sim.newBattle(["h_earth"], Sim.rollEnemy(3), {"coop": coop, "player": {"rules": {"commander": ids[0]}}})
	Sim.startRound(st); st.units.clear(); Sim.indexUnits(st)
	for s in st.sides: s.towerCd = 0.0 if s.team == 0 else 1e9
	v.show_battle(st); v.fx.team = n
	foe(st, 15.0)
	var seen := {}
	for i in 60:
		tick(st); v.draw(DT)
		for s in v.fx._shots:
			var p: int = s.shot.gun >> 1; seen[p] = true
			ok(s.kind == DRAWN[TowerShot.KINDS[ids[p]]], "%d players: player %d's shot is %s's (%s)" % [n, p + 1, ids[p], s.kind])
	ok(seen.size() == n, "%d players: everyone's was seen" % n)

# a Spiresinger's call in co-op is no player's own shot: it is a spell, like her commander's
func _sung() -> void:
	ok(TowerShot.kind(["arrow", "gun"], 0, -1) == "spell" and TowerShot.kind(["gun"], 0, -1) == "gun" and TowerShot.kind([], 0, -1) == "spell", "a shot she calls for")
