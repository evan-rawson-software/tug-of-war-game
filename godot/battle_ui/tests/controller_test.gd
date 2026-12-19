# Plays whole battles through the battle screen's controller (no screen): places from the loadout on the tiles the
# controller offers, upgrades, picks paths, buys mine and tower levels, starts rounds and runs them to the end.
# Run: godot --headless --path . -s res://godot/battle_ui/tests/controller_test.gd
extends SceneTree

var Ctl = load("res://godot/battle_ui/battle_controller.gd")

func _init() -> void:
	var fails := 0
	if Ctl == null or not Ctl.can_instantiate():
		print("controller test: FAIL (script doesn't compile)"); quit(1); return
	for seed_v in [3, 7, 11]:
		fails += play(seed_v)
	print("controller test: ", "OK" if fails == 0 else "%d failures" % fails)
	quit(1 if fails else 0)

func play(seed_v: int) -> int:
	var c = Ctl.new()
	var rec := {}
	c.start(Ctl.sample_setup(seed_v), {"record": rec})
	var r := RandomNumberGenerator.new(); r.seed = seed_v
	var fails := 0
	var guard := 0
	var paths := 0
	while c.st.phase != "over" and guard < 60:
		guard += 1
		for b in c.side().placed.duplicate():
			c.select_building(b.uid)
			var s: Dictionary = c.strip()
			if s.mode != "building": print("FAIL: selecting a building"); fails += 1
			if s.pending: c.path_button("A" if r.randf() < 0.5 else "B"); paths += 1
			elif s.at_pick and s.can_upgrade: c.path_button("B"); paths += 1
			elif s.can_upgrade and r.randf() < 0.4: c.upgrade()
			c.info_text()
		# build: a few tries at placing, upgrading and picking paths
		for k in 3:
			var ids: Array = c.loadout_ids()
			c.select_card(ids[r.randi() % ids.size()])
			if r.randf() < 0.3: c.turn()
			var ok: Dictionary = c.ok_cells()
			if ok.size():
				var cells := ok.keys()
				var cell: Vector2i = cells[r.randi() % cells.size()]
				var n0: int = c.side().placed.size()
				c.cell_tap(cell.x, cell.y)
				if c.side().placed.size() != n0 + 1:
					print("FAIL seed %d: a highlighted tile didn't place (%s)" % [seed_v, c.hint]); fails += 1
			c.strip(); c.hint_line(); c.info_text()
		if r.randf() < 0.3: c.upgrade_mine()
		if r.randf() < 0.2: c.upgrade_tower()
		c.income_line(); c.bonus_lines(c.side()); c.seen_lines(); c.scouted(); c.enemy_info()
		c.deselect()
		var rnd: int = c.st.round
		if not c.start_round(): print("FAIL: start round"); fails += 1
		var ticks := 0
		while c.st.phase == "combat" and ticks < 2000:
			ticks += c.advance(0.25)
			if ticks % 40 == 0 and c.st.units.size():
				c.next_unit(); c.unit_info()
		if c.st.phase == "combat": print("FAIL: round didn't end"); fails += 1
		if c.st.phase == "build" and c.st.round != rnd + 1: print("FAIL: round count"); fails += 1
	var rep: Dictionary = c.report()
	print("seed %d: %s in round %d, paths picked %d, record acts %d, rounds %d" % [seed_v, rep.title, rep.round, paths, rec.get("acts", []).size(), rec.get("rounds", []).size()])
	if c.st.phase != "over": print("FAIL: no end"); fails += 1
	if rec.get("acts", []).is_empty(): print("FAIL: nothing recorded"); fails += 1
	return fails
