# The Camp (Evan, 2026-12-19: "Both"): three choices side by side, since only
# one can be taken: Rest (a life back, greyed out with full lives), Upgrade (one free upgrade: the deck shows next) or
# Market. It can be left without choosing. The 3D camp at dusk behind it.
extends "res://godot/ui/core/screen.gd"

const Shelf := preload("res://godot/ui/core/shelf.gd")

var _shelf: Shelf
var _keys: Array = []
var _rest: Button
var _trade: Button

func shows_hud() -> bool: return true
func can_pause() -> bool: return true
func music() -> String: return "camp"
func shelf_node() -> Node: return _shelf

func enter(d := {}) -> void:
	guide_screen = "camp"
	var run: Dictionary = main.run
	var op: Dictionary = Run.campOptions(run)
	main.stage.show_scene("camp", {"lives": int(run.lives)}, "camp%d@%s" % [int(run.seed), str(run.at)])
	if d.get("upgrade", false) and op.upgrade:
		_upgrade()
		return
	var col := Kit.vbox(48)
	col.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	col.offset_top = maxi(96, under_strip()); col.offset_bottom = -132
	col.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(col)
	col.add_child(Kit.ribbon(Run.NAMES().get("camp", "Camp"), "", "teal"))
	var row := Kit.hbox(36)
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	col.add_child(row)
	_rest = _option(row, "Rest", "Rest", Icons.run_icon("heart", 192), "Get 1 life back", op.life, "Your lives are full",
		func(): main.run_act("campChoose", ["life"]))
	_option(row, "Temper", "Upgrade", Icons.badge("upgrade", 192), "Reroll 1 building for better stats" if not Run.endless(run) or run.pool.any(Run.canUpgrade) else "1 building starts battles 1 level higher", op.upgrade, "All buildings have perfect stats",
		func(): main.show_screen("camp", {"upgrade": true}, true))
	_trade = _option(row, "Trade", "Market", Icons.badge("shop", 192), "Buy and sell", op.shop, "",
		func(): main.run_act("campChoose", ["shop"]))
	action_bar([Kit.btn("Leave", "", func(): main.run_act("leave"), "", "back")])

# one of the three choices: the whole box is the button
func _option(row: Control, node_name: String, title: String, tex: Texture2D, text: String, ok: bool, why: String, fn: Callable) -> Button:
	var b := Kit.btn("", "", fn)
	b.name = "Camp" + node_name
	b.disabled = not ok
	b.custom_minimum_size = Vector2(400, 380)
	var v := Kit.vbox(14)
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	Kit.full(v)
	v.offset_top = 62
	v.offset_left = 30; v.offset_right = -30
	var ic := Kit.icon(tex, 130)
	v.add_child(ic)
	v.add_child(Kit.label(title, "Heading", false, HORIZONTAL_ALIGNMENT_CENTER))
	v.add_child(Kit.label(text if ok or why == "" else why, "Sub", true, HORIZONTAL_ALIGNMENT_CENTER))
	if not ok: v.modulate = Color(1, 1, 1, 0.45)
	b.add_child(v)
	row.add_child(b)
	return b

# Upgrade: pick the building; Back returns to the three choices
func _upgrade() -> void:
	var run: Dictionary = main.run
	var col := make_column(10)
	col.add_child(Kit.ribbon(Run.NAMES().get("camp", "Camp"), "", "teal"))
	col.add_child(Kit.spacer(0, 0, true))
	_keys = Run.upgradable(run).filter(func(k): return Run.entry(run, k) != null)
	_shelf = upgrade_shelf(col, _keys, func(k): main.run_act("campChoose", ["upgrade", k]))
	action_bar([Kit.btn("Back", "", func(): main.show_screen("camp", {}, true), "back")])

func default_focus() -> Control:
	if _shelf: return _shelf.tile(0)
	if _rest and not _rest.disabled: return _rest
	return _trade
