# Co-op: waiting for the team (src/run-ui.js renderWait). After locking in a loadout, until everyone has, and while
# the battle opens: the enemies at this stop, one for each player, and Change my loadout. The team strip shows who is
# still picking.
extends "res://godot/ui/core/screen.gd"

const Coop := preload("res://godot/run/coop.gd")

var _first: Button

func shows_hud() -> bool: return true
func can_pause() -> bool: return true
func music() -> String: return "map"

func enter(_d := {}) -> void:
	var run: Dictionary = main.run
	var c: Dictionary = run.coop
	var n = Run.node(run, run.at)
	if n != null and n.get("enemy") != null:
		main.stage.show_scene("war", {"defs": run.pool.map(func(p): return Run.defFor(p)).slice(0, 6), "enemy_factions": n.enemy.factions}, "coopwait%d" % int(n.id))
	var col := Kit.vbox(18)
	col.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	col.custom_minimum_size = Vector2(1200, 0)
	col.offset_left = -600; col.offset_right = 600; col.offset_top = -260; col.offset_bottom = 260
	col.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(col)
	col.add_child(Kit.ribbon("Battle starting" if c.phase == "battle" else "Waiting for the team", "", "red"))
	if n != null and n.get("enemy") != null:
		var v := Kit.vbox(10)
		var en: Dictionary = n.enemy
		v.add_child(Kit.label("   ·   ".join([en.name] + c.get("extra", [])), "InkHeading", true, HORIZONTAL_ALIGNMENT_CENTER))
		var fr := Kit.hbox(10)
		fr.alignment = BoxContainer.ALIGNMENT_CENTER
		for f in en.factions: fr.add_child(Kit.icon(Icons.faction(f, 104), 52, f))
		v.add_child(fr)
		var p := Kit.panel("Parchment", v)
		col.add_child(p)
	var buttons := []
	var fits: bool = run.pool.size() <= int(Run.CFG().loadout)
	if c.phase == "loadout" and c.ready[c.me] and not fits:
		_first = Kit.btn("Change loadout", "", func(): main.run_act("unready"), "back")
		_first.name = "Unready"
		buttons.append(_first)
	if not buttons.is_empty():
		action_bar(buttons)

func default_focus() -> Control:
	return _first
