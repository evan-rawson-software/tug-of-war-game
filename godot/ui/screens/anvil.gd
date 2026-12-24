# The Tempering Anvil: one free upgrade; the chosen deck building's health and damage roll again, at a better colour
# (reroll_window.gd shows how it came out). The forge in 3D with your buildings round it.
extends "res://godot/ui/core/screen.gd"

const Shelf := preload("res://godot/ui/core/shelf.gd")

var _shelf: Shelf
var _keys: Array = []

func shows_hud() -> bool: return true
func can_pause() -> bool: return true
func music() -> String: return "camp"
func shelf_node() -> Node: return _shelf

func enter(_d := {}) -> void:
	guide_screen = "upgradeNode"
	var run: Dictionary = main.run
	var col := make_column(10)
	col.add_child(Kit.ribbon(Run.NAMES().get("upgradeNode", "Upgrade"), "", "red"))
	col.add_child(Kit.spacer(0, 0, true))
	_keys = Run.upgradable(run).filter(func(k): return Run.entry(run, k) != null)
	_shelf = upgrade_shelf(col, _keys, func(k): main.run_act("upgradeNode", [k]))
	main.stage.show_scene("anvil", {"defs": _keys.map(func(k): return Run.defFor(Run.entry(run, k)))}, "forge%d@%s" % [int(run.seed), str(run.at)])
	action_bar([Kit.btn("Leave", "", func(): main.run_act("leave"), "", "back")])

func default_focus() -> Control:
	return _shelf.tile(0) if _shelf else null
