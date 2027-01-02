# What the screen shows of the Sleeping Giant: his bar under the twist's name, whom he joins as he wakes, his card, and his rows in the damage list
# and the battle report. The rules are in godot/tests/giant_test.gd.
# Run: godot --headless --path . -s res://godot/battle_ui/tests/giant_ui_test.gd
extends "res://godot/tests/test.gd"

const Ctl := preload("res://godot/battle_ui/battle_controller.gd")
const Smart := preload("res://godot/bots/smart_bot.gd")
var scr
var ctl
var hud

func frames(n := 3) -> void: for i in n: await process_frame

func run() -> bool:
	root.size = Vector2i(1920, 1080)
	scr = load("res://godot/battle_ui/battle_screen.tscn").instantiate(); root.add_child(scr)
	await process_frame
	for side in 2: await _battle(side)
	await _coop()
	var usual := Ctl.sample_setup(7); usual.opts.twists = ["fog"]
	scr.start(usual, {"record": {}}); await frames()
	ok(scr.hud.giant_bar == null and not scr.ctl.st.has("giant"), "no other battle has any of it")
	return true

# co-op: a giant who joins the team is neither player's own
func _coop() -> void:
	var setup := Ctl.sample_setup(13); setup.opts.twists = ["giant"]
	setup.opts["coop"] = [{"ids": ["o_fire", "u_earth"], "enemy": Sim.rollEnemy(31), "player": {}, "foe": {}}]
	scr.start(setup, {"record": {}}); await frames()
	ctl = scr.ctl; hud = scr.hud
	var st: Dictionary = ctl.st; var g: Dictionary = st.giant
	Smart.new().build(st, setup.playerIds); ctl.start_round(); await frames()
	while g.asleep and st.t < 4.0: Sim.tick(st, 0.05)
	g.dealt = [g.max * 0.6, g.max * 0.4]; g.hp = 0.0; Sim.tick(st, 0.05)
	st.sides[0].giantCount.dmgDone += 5000.0; hud.refresh(); await frames(); hud.damage._sorted = -10; hud._damage_refresh()
	var l = hud.damage
	var row = l.rows[0].filter(func(r): return r.key == "giant")
	ok(row.size() == 1 and row[0].team and l._tip(row[0]).contains("Your team's"), "co-op: his row says he is the team's")
	ok(l.totals[0] < 5000.0, "and his damage isn't in your total (%s)" % l.totals[0])
	ok(l.parts.size() == 3 and is_equal_approx(l.parts[2][0], g.unit.hp) and l.parts[2][1] == load("res://godot/battle_ui/ui_skin.gd").side_col(0), "his part of the bar is the team's blue (%s)" % str(l.parts))

func _battle(side: int) -> void:
	var setup := Ctl.sample_setup(7); setup.opts.twists = ["giant"]
	scr.start(setup, {"record": {}}); await frames()
	ctl = scr.ctl; hud = scr.hud
	var st: Dictionary = ctl.st; var g: Dictionary = st.giant
	ok(hud.giant_bar != null and hud.twist_chips.is_ancestor_of(hud.giant_bar), "his bar stands under his name")
	ok(scr.view.sleeper._node != null, "he lies on the lane")
	var bot := Smart.new(); bot.build(st, setup.playerIds); ctl.start_round(); await frames()
	hud.hide_banner()
	while g.asleep and st.t < 4.0: Sim.tick(st, 0.05)
	await frames()
	var heard := []; var hear := func(kind: String, _at: Vector3): if kind == "giant_up": heard.append(kind)
	scr.view.fx.heard.connect(hear)
	ok(heard.is_empty(), "no roar while he sleeps")
	g.dealt = [g.max * 0.6, g.max * 0.4] if side == 0 else [g.max * 0.3, g.max * 0.7]; g.hp = 0.0
	Sim.tick(st, 0.05); await frames()
	ok(g.side == side and not g.asleep, "he joins side %d" % side)
	ok(hud.news.find_children("*", "Label", true, false).any(func(l): return l.text == ["The giant joins you", "The giant joins the enemy"][side]), "it says so")
	ok(scr.view.sleeper._node == null and scr.view.units.recs.has(g.unit.id), "he gets up")
	await frames(); scr.view.fx.heard.disconnect(hear)
	ok(heard.size() == 1, "he roars once as he wakes (%d)" % heard.size())
	ctl.sel_unit = g.unit.id; hud.refresh(); await frames()
	ok(hud.unit_card.visible, "his card opens")
	ctl.sel_unit = -1
	st.sides[side].giantCount.dmgDone += 5000.0; hud.refresh(); await frames()
	hud.damage._sorted = -10; hud._damage_refresh()
	ok(hud.damage._rows_of([st.sides[side]], {}).any(func(r): return r.key == "giant" and r.dmg >= 5000.0) and not hud.damage._rows_of([st.sides[1 - side]], {}).any(func(r): return r.key == "giant"), "a row in the damage list")
	var rep: Dictionary = load("res://godot/battle_ui/battle_result.gd").new(ctl).report()
	ok(rep.giant[side].dmg >= 5000.0 and rep.giant[1 - side].dmg == 0.0, "the report counts what he did for the side he joined")
	Sim.kill(st, g.unit, null, {})
	while st.phase == "combat": Sim.tick(st, 0.05)
	await frames()
	if st.phase == "build":
		ok(g.asleep and scr.view.sleeper._node != null and scr.view.sleeper._node.visible, "he fell, and lies on the lane again")
		ok(hud.damage._rows_of([st.sides[side]], {}).any(func(r): return r.key == "giant"), "what he did last round is still told")
