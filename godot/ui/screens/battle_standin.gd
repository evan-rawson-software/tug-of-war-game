# A stand-in for the battle screen (godot/battle_ui/battle_screen.tscn), for tests that play whole runs fast: main.gd
# uses it when force_standin is set (or --standin is given). It shows who you face and what you bring, and lets you
# pick the result.
# Leaving a run battle counts as a loss (owner's decision), the same as Defeat here.
extends "res://godot/ui/core/screen.gd"

var setup: Dictionary
var _win: Button

func music() -> String:
	var n = Run.node(main.run, main.run.at)
	return "boss" if n != null and n.type == "boss" else "battle"

func enter(d := {}) -> void:
	setup = d.get("setup", {})
	var ids: Array = setup.get("playerIds", [])
	var defs := ids.map(func(id): return Run.defForId(id))
	main.stage.show_scene("war", {"defs": defs, "enemy_factions": setup.enemy.get("factions", []), "enemy_elements": setup.enemy.get("elements", [])}, "standin")
	var c := CenterContainer.new(); Kit.full(c); c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(c)
	var frame := Kit.panel("DarkFrame")
	frame.custom_minimum_size = Vector2(1000, 0)
	c.add_child(frame)
	var v := Kit.vbox(16)
	frame.add_child(v)
	v.add_child(Kit.label("Battle stand-in", "Heading", false, HORIZONTAL_ALIGNMENT_CENTER))
	v.add_child(Kit.label("A quick stand-in for the battle screen (tests). Pick how this battle ends.", "Sub", true, HORIZONTAL_ALIGNMENT_CENTER))
	var p := Kit.panel("Parchment")
	var pv := Kit.vbox(8)
	pv.add_child(Kit.rich("[b]Against:[/b] %s  [color=#6b5638](%s)[/color]" % [setup.enemy.get("name", "?"), str(setup.enemy.get("tier", ""))], "InkRich"))
	pv.add_child(Kit.rich("[b]You bring:[/b] " + ", ".join(defs.map(func(x): return x.name if x else "?")), "InkRich"))
	if setup.enemy.get("echo") != null:
		pv.add_child(Kit.label("This is an Echo battle.", "InkBold"))
	p.add_child(pv)
	v.add_child(p)
	var h := Kit.hbox(24)
	h.alignment = BoxContainer.ALIGNMENT_CENTER
	_win = Kit.btn("Victory", "title_gold", func(): main.finish_standin(true), "main")
	var lose := Kit.btn("Defeat", "red", func(): main.finish_standin(false), "alt")
	_win.custom_minimum_size = Vector2(320, 84); lose.custom_minimum_size = Vector2(320, 84)
	h.add_child(_win); h.add_child(lose)
	v.add_child(h)

func default_focus() -> Control:
	return _win
