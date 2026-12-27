# How an upgrade between battles came out (Evan, 2026-12-24: "have it reroll it's stats at a higher rarity"): each building with its new
# roll's colour round it, its old pips and its new ones, and its old numbers beside the new. It opens once, over the screen that
# follows the upgrade (main.gd _show_rerolled). A Perfect building of an Endless run keeps its roll and starts battles a level higher: its levels show instead. The colour climbs from the old one to the new; with Calm effects it is there at once.
extends Control

const Kit := preload("res://godot/ui/core/kit.gd")
const Icons := preload("res://godot/ui/core/icons.gd")
const CT := preload("res://godot/ui/core/card_text.gd")
const RollMark := preload("res://godot/ui/core/roll_mark.gd")
const Run := preload("res://godot/run/run.gd")
const Sim := preload("res://godot/sim/sim.gd")
const GD := preload("res://godot/sim/game_data.gd")
const UpgradeView := preload("res://godot/ui/core/upgrade_view.gd")
const STEP := 0.16         # seconds on each colour on the way up

var main: Node
var _go: Button
var _late: Array = []      # what shows once the colour has landed

func _init() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	name = "RerollWindow"

# list: [{key, from, to, level (the new one, when that is what it got)}], as in run.rerolled
func build(list: Array) -> void:
	var dim := ColorRect.new(); dim.color = Kit.VEIL
	Kit.full(dim)
	dim.gui_input.connect(func(e): if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT: close())
	add_child(dim)
	var c := CenterContainer.new(); Kit.full(c); c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(c)
	var frame := Kit.panel("DarkFrame")
	c.add_child(frame)
	var v := Kit.vbox(20)
	frame.add_child(v)
	var row := Kit.hbox(20)
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	v.add_child(row)
	var climb := []
	for x in list:
		var e = Run.entry(main.run, x.key)
		if e != null: row.add_child(_one(e, x.from, x.to, climb, int(x.get("level", 0))))
	_go = Kit.btn("Continue", "gold", close, "main")
	_go.custom_minimum_size = Vector2(360, 72)
	_go.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	v.add_child(_go)
	if Kit.calm() or main.instant:
		Kit.sfx("chime")
		return
	frame.modulate.a = 0
	create_tween().tween_property(frame, "modulate:a", 1.0, 0.15)
	_climb(climb)

func _one(e: Dictionary, from: Array, to: Array, climb: Array, level := 0) -> Control:
	var was: Dictionary = Run.defFor(e.merged({"roll": from}, true))
	var now: Dictionary = Run.defFor(e.merged({"roll": to}, true))
	var v := Kit.vbox(12)
	v.custom_minimum_size.x = 380
	var pic := Kit.deck_pic(now, main.pictures.picture(now), 230)
	pic.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	v.add_child(pic)
	v.add_child(Kit.label(now.name, "InkHeading", true, HORIZONTAL_ALIGNMENT_CENTER))
	var a := Run.rollRank(from)
	var b := Run.rollRank(to)
	var L: int = level if level > 0 else main.starts_at(e)
	var L0 := L - 1 if level > 0 else L
	if level > 0:
		var lvs := [L0, L].map(func(n): return Kit.label("Lv %d" % n, "InkHeading"))
		v.add_child(Kit.label("Starts battles at", "Ink", false, HORIZONTAL_ALIGNMENT_CENTER))
		v.add_child(_pair(null, lvs[0], lvs[1], ""))
	else: v.add_child(_pair(null, RollMark.tag(a, 24), RollMark.tag(b, 24), ""))
	if now.get("unit") != null:
		var u0 := UpgradeView.sent(main.run, was, L0)
		var u1 := UpgradeView.sent(main.run, now, L)
		var ranks := [Run.statRank(to[0]) if u1.hp >= u0.hp else 0, Run.statRank(to[1]) if u1.dmg >= u0.dmg else 0]   # red when it falls: Rough Diamond's bonus is gone
		v.add_child(_pair(Icons.heart(), _number(CT.hp(u0.hp), Run.statRank(from[0])), _number(CT.hp(u1.hp), ranks[0]), "Health"))
		v.add_child(_pair(Icons.sword(), _number(CT.num(u0.dmg), Run.statRank(from[1])), _number(CT.num(u1.dmg), ranks[1]), "Damage"))
	else:   # an aura's two rolls make one number: the damage it gives the spawners it touches
		var gives := func(d, lv): return "+" + CT.pct1((Sim.supportMult(lv) - 1) * float(d.get("supRoll", 1.0)))
		v.add_child(_pair(Icons.sword(), _number(gives.call(was, L0), mini(5, a)), _number(gives.call(now, L), mini(5, b)), "Damage for units from adjacent buildings"))
	climb.append([pic.get_node("RollMark"), a, b])
	return Kit.panel("Parchment", v)

func _number(text: String, rank: int) -> Label:
	var l := Kit.label(text, "InkHeading")
	l.add_theme_color_override("font_color", RollMark.INK[rank])
	return l

# old → new, in columns of their own so the arrows stand under each other
func _pair(icon, old: Control, new: Control, tip: String) -> Control:
	var h := Kit.hbox(10)
	h.alignment = BoxContainer.ALIGNMENT_CENTER
	h.tooltip_text = tip
	h.mouse_filter = Control.MOUSE_FILTER_PASS
	h.add_child(Kit.icon(icon, 34) if icon != null else Kit.spacer(34))
	for x in [old, new]:
		var box := CenterContainer.new()
		box.custom_minimum_size.x = 124
		box.mouse_filter = Control.MOUSE_FILTER_IGNORE
		box.add_child(x)
		h.add_child(box)
		if x == old: h.add_child(Kit.label("→", "InkHeading"))
	old.modulate.a = 0.6
	_late.append(new)
	return h

# the frames climb a colour at a time, together, and the new numbers come in when the last is there
func _climb(marks: Array) -> void:
	for x in _late: x.modulate.a = 0
	for m in marks: m[0].show_rank(m[1])
	await get_tree().create_timer(0.35).timeout
	while is_inside_tree() and marks.any(func(m): return m[0].rank < m[2]):
		for m in marks:
			if m[0].rank < m[2]: m[0].show_rank(m[0].rank + 1)
		Kit.sfx("click")
		await get_tree().create_timer(STEP).timeout
	if not is_inside_tree(): return
	Kit.sfx("chime")
	for x in _late: create_tween().tween_property(x, "modulate:a", 1.0, 0.2)

func default_focus() -> Control: return _go

func handle(e: InputEvent) -> bool:
	if e.is_action_pressed("tow_main"):
		close(); return true
	return false

func close() -> void:
	if main: main.close_overlay(self)
	else: queue_free()
