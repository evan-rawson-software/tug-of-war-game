# Two things the lane once drew wrong (found in the docs pass of 2026-12-26):
# 1. The colourblind-safe colours reach the health bars over units and towers, not only the tower bars at the top.
# 2. A Burrowback is seen going under with its `dig` clip, where it dug in; then it is gone, and it comes up with its `ability` clip.
extends "res://godot/tests/test.gd"

const View := preload("res://godot/battle/battle_view.tscn")
const UI := preload("res://godot/battle_ui/ui_skin.gd")

var view

func run() -> bool:
	view = View.instantiate(); view.auto_draw = false; root.add_child(view)
	await process_frame
	_bars()
	_dive()
	view.queue_free()
	return true

func _bars() -> void:
	var plain: Array = [UI.hp_grad(0, false), UI.hp_grad(1, false)]
	var safe: Array = [UI.hp_grad(0, true), UI.hp_grad(1, true)]
	ok(safe[0][1].b > safe[0][1].g and safe[1][1].r > safe[1][1].b and safe != plain, "blue against orange")
	for on in [true, false]:
		view.set_access(false, on)
		ok(view.overlay.bar_cols(0) == (safe if on else plain)[0] and view.overlay.bar_cols(1) == (safe if on else plain)[1], "the lane's bars, colourblind-safe %s" % on)

func _dive() -> void:
	var st := Sim.newBattle([], Sim.rollEnemy(3), {})
	st.phase = "combat"
	view.units.art_set = "ink"; view.state = st; view.units.clear()
	var b: Dictionary = GD.DEF.b_earth
	var u = Sim.makeUnit(st, 0, b.unit, 50.0, null, b.faction, b.element, false, 0.0)
	var dt := 0.05
	for i in 4:
		st.t += dt; view.units.update(st, dt, 1.0, true, dt)
	var r = view.units.recs[u.id]
	var home: Vector3 = r.node.position
	ok(r.node.visible and r.kind.clips.has("dig"), "it stands there, and can dig")
	Sim.ab(st, "dig", u, u, 0.4)
	u.dugT = float(GD.CFG.digTime)
	view.fx.abilities.start(st.fx[-1], view.units)
	ok(r.abil_clip == "dig", "it goes under with its own move: " + r.abil_clip)
	var seen := 0.0
	while u.dugT > 0:
		u.dugT -= dt; u.pos += 0.4
		st.t += dt; view.units.update(st, dt, 1.0, true, dt)
		if u.dugT <= 0: break
		if r.node.visible:
			seen += dt
			ok(absf(r.node.position.x - home.x) < 0.5, "it goes under where it stood")
	ok(seen > 0.3 and seen < float(GD.CFG.digTime) - 0.3, "seen for %.2f s, then gone" % seen)
	Sim.ab(st, "surface", u, u, 0.5)
	view.fx.abilities.start(st.fx[-1], view.units)
	st.t += dt; view.units.update(st, dt, 1.0, true, dt)
	ok(r.abil_clip == "ability" and r.node.visible and r.node.position.x > home.x + 2, "and comes up further on: %s, %s, %.2f from %.2f" % [r.abil_clip, r.node.visible, r.node.position.x, home.x])
