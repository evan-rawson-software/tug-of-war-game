# Co-op: waiting for the team (src/run-ui.js renderWait). After locking in a loadout, until everyone has, and while
# the battle opens: who is still picking, the enemy at this stop with one base per player, and Change my loadout.
extends "res://godot/ui/core/screen.gd"

const Coop := preload("res://godot/run/coop.gd")

var _first: Button

func shows_hud() -> bool: return true
func can_pause() -> bool: return true
func music() -> String: return "map"

static func names_list(a: Array) -> String:
	if a.size() <= 1: return "".join(a)
	return ", ".join(a.slice(0, -1)) + " and " + str(a[-1])

func enter(_d := {}) -> void:
	var run: Dictionary = main.run
	var c: Dictionary = run.coop
	var n = Run.node(run, run.at)
	if n != null and n.get("enemy") != null:
		main.stage.show_scene("war", {"defs": run.pool.map(func(p): return Run.defFor(p)).slice(0, 6), "enemy_factions": n.enemy.factions,
			"enemy_elements": n.enemy.elements}, "coopwait%d" % int(n.id))
	var col := Kit.vbox(18)
	col.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	col.custom_minimum_size = Vector2(1200, 0)
	col.offset_left = -600; col.offset_right = 600; col.offset_top = -260; col.offset_bottom = 260
	col.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(col)
	var waiting := []
	for i in c.names.size():
		if not c.ready[i] and not c.away[i]: waiting.append(c.names[i])
	var head := "The battle is starting" if c.phase == "battle" else "Loadout locked in"
	var sub := "Everyone is ready." if c.phase == "battle" or waiting.is_empty() else "Waiting for %s to pick their loadout." % names_list(waiting)
	col.add_child(Kit.ribbon(head, sub, "red"))
	if n != null and n.get("enemy") != null:
		var v := Kit.vbox(8)
		var en: Dictionary = n.enemy
		var bases: Array = [en.name] + c.get("extra", [])
		v.add_child(Kit.rich("[b]%s[/b]  [color=#6b5638]floor %d · %s[/color]" % [en.name, int(n.floor) + 1, str(en.get("tier", ""))], "InkRich"))
		v.add_child(Kit.rich("Factions: %s   Elements: %s" % [", ".join(en.factions), ", ".join(en.elements)], "InkRich"))
		if c.n > 1:
			v.add_child(Kit.label("With %d players the enemy brings %d bases: %s. They all push the one enemy tower." % [c.n, bases.size(), names_list(bases)], "Ink", true))
		var br = Run.bossRule(en.get("rule"))
		if br: v.add_child(Kit.rich("Boss rule on every base: [color=#8a5a14][b]%s[/b][/color]: %s" % [br.name, br.text], "InkRich"))
		var p := Kit.panel("Parchment", v)
		col.add_child(p)
	var buttons := []
	var fits: bool = run.pool.size() <= int(Run.CFG().loadout)
	if c.phase == "loadout" and c.ready[c.me] and not fits:
		_first = Kit.btn("Change my loadout", "", func(): main.run_act("unready"), "back")
		_first.name = "Unready"
		buttons.append(_first)
	if not buttons.is_empty():
		action_bar(buttons)

func default_focus() -> Control:
	return _first
