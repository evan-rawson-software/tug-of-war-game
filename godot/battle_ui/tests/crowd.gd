# For the picking tests: starts a battle on the battle screen and packs its whole base with buildings of all kinds,
# placed by the rules themselves (so whatever shape their footprints are).
extends RefCounted

static func board(scr, seed_v: int) -> void:
	var Ctl = load("res://godot/battle_ui/battle_controller.gd")
	var GD = load("res://godot/sim/game_data.gd")
	var Sim = load("res://godot/sim/sim.gd")
	scr.start(Ctl.sample_setup(seed_v), {"record": {}})
	var s = scr.ctl.side()
	s.gold = 1e6
	for y in scr.board.gh:
		for x in scr.board.gw: s.unlocked[Vector2i(x, y)] = true
	var r := RandomNumberGenerator.new(); r.seed = seed_v
	var ids: Array = GD.DEF.keys().filter(func(id): return not "#" in id)   # (not the copies an earlier board made)
	for i in range(ids.size() - 1, 0, -1):
		var j := r.randi() % (i + 1); var t = ids[i]; ids[i] = ids[j]; ids[j] = t
	var Run = load("res://godot/run/run.gd")
	for round_i in 3:
		for own in ids:
			var d0: Dictionary = GD.DEF[own]
			# a copy goes down once, so each round brings another copy of every building
			var id: String = own if round_i == 0 else Run.defForId("%s#-#%s#%s##%d" % [own, d0.faction, d0.element, round_i + 1]).id
			if not Sim.has_same(s.loadout, GD.DEF[id]): s.loadout.append(GD.DEF[id])
			var spots := []
			for y in scr.board.gh:
				for x in scr.board.gw:
					if Sim.canPlace(s, GD.DEF[id], x, y): spots.append(Vector2i(x, y))
			if spots.is_empty(): continue
			var at: Vector2i = spots[r.randi() % spots.size()]
			var b = Sim.place(scr.ctl.st, 0, id, at.x, at.y)
			if b != null: b.level = 1 + r.randi() % 5
	scr.ctl.deselect()
	scr.board.set_pointer(Vector2(-1e9, -1e9))
	# past the drop-in bounce
	scr.board._drops.clear()
	scr.hud.hide_banner()
	for k in 3: await scr.get_tree().process_frame
	scr.view.camera.snap()
