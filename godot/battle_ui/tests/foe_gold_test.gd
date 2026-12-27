# The enemy's gold and income under its tower's plaque (godot/battle_ui/foe_gold.gd): what the battle itself counts, live in a fight, one
# for every enemy base in co-op with yours first, clear of everything along the top, and an Echo's income alone.
# Run: godot --headless --path . -s res://godot/battle_ui/tests/foe_gold_test.gd
extends "res://godot/battle_ui/tests/partners_test.gd"

const CT := preload("res://godot/ui/core/card_text.gd")

func foe(p: int) -> Control: return hud.foe_gold.find_child("Foe%d" % p, true, false)

func same(at: String) -> void:
	for p in ctl.players():
		var side = ctl.st.sides[2 * p + 1]
		ok(shown(foe(p), "Gold").text == CT.whole(side.gold) and shown(foe(p), "Income").text == income(side), "%s: enemy %d's gold and income (%s %s)" % [at, p, shown(foe(p), "Gold").text, shown(foe(p), "Income").text])

func top_row() -> Array:
	return [hud.foe_gold, hud.gold_panel, hud.tower_foe, hud.tower_you, hud.root.get_node("RoundPlaque")] + [hud.twist_chips, hud.last_chip, hud.overtime_chip, hud.partners].filter(func(c): return c.visible and c.size.x > 1)

func _run() -> void:
	Ctl = load("res://godot/battle_ui/battle_controller.gd"); Sim = load("res://godot/sim/sim.gd"); Coop = load("res://godot/run/coop.gd")
	load("res://godot/sim/game_data.gd").ensure()
	s = load("res://godot/battle_ui/battle_screen.tscn").instantiate(); root.add_child(s)
	ctl = s.ctl; hud = s.hud
	for size in [Vector2i(1920, 1080), Vector2i(1280, 800), Vector2i(1024, 768)]:
		root.size = size
		for text in [1.0, 1.3]:
			s.set_access({"text": text})
			for n in [1, 2, 4]:
				var at := "%s, text %s, %d players" % [size, text, n]
				var net := start(n, n - 1)
				if n == 1: ctl.net = null
				ctl.changed.emit(); hud.hide_banner(); await frames()
				var list: Array = hud.foe_gold.get_child(0).get_children()
				ok(list.size() == n and str(list[0].name) == "Foe%d" % (n - 1), at + ": every enemy, yours first")
				same(at)
				# as much as it gets, late, with the widest line under the round
				for p in n: ctl.st.sides[2 * p + 1].gold = 8888.0; ctl.st.sides[2 * p + 1].mine = 8
				ctl.st.round = int(Sim.C("lastRound")) - 9
				ctl.changed.emit(); await frames()
				same(at + ", late")
				ok(hud.last_chip.visible, at + ": the rounds left show")
				apart(top_row(), at + ", building")
				foe(n - 1).mouse_entered.emit(); await frames()
				ok(hud.tip.visible and hud.tip_txt.text.contains("income each round") and not hud.tip.get_global_rect().intersects(hud.foe_gold.get_global_rect()), at + ": a tooltip beside it")
				foe(n - 1).mouse_exited.emit(); await frames()
				ctl.apply_round(net.away); await frames(4)
				var l := foe(0)
				ctl.st.sides[1].gold = 4321.0; await frames()
				ok(foe(0) == l and shown(l, "Gold").text == "4,321", at + ": live in a fight")
				same(at + ", fighting")
				apart(top_row(), at + ", fighting")
	# the round's income is what it said before (the enemy builds with it at once, so its own books are read, not its purse)
	s.set_access({}); root.size = Vector2i(1920, 1080)
	start(1); ctl.net = null; ctl.changed.emit(); await frames()
	var said: float = ctl.income(ctl.foe())
	Sim.endRound(ctl.st)
	var got := 0.0
	for x in ctl.foe().lastIncome: if not x[0] in ["Bounties", "Fallen units"]: got += x[1]
	ok(got == said, "the income shown is what it gets (%s, %s)" % [said, got])
	# an Echo's gold isn't real: its base is replayed
	start(1); ctl.net = null; ctl.st.echo = {"name": "Kim", "rounds": []}; ctl.changed.emit(); await frames()
	ok(not shown(foe(0), "Gold").visible and shown(foe(0), "Income").visible, "an Echo shows its income alone")
	ctl.st.echo = null
	print("foe gold test: %s" % ("OK" if fails == 0 else "%d failures" % fails))
	quit(1 if fails else 0)
