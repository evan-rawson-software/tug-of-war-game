# Base for every screen the router shows. A screen is a full-window Control built in code from the Kit; it answers
# the controller shortcuts (docs/controls.md) through on_back/on_main/on_alt/on_tab/on_info and returns true when it
# used one. `main` is the router (godot/ui/main.gd).
extends Control

const Kit := preload("res://godot/ui/core/kit.gd")
const Pal := preload("res://godot/ui/theme/palette.gd")
const Icons := preload("res://godot/ui/core/icons.gd")
const Run := preload("res://godot/run/run.gd")
const GD := preload("res://godot/sim/game_data.gd")

var main: Node
var guide_screen := ""     # the Guide's name for this screen (src/tutorial-steps.js chapter screens)

func _init() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE

func enter(_data := {}) -> void:
	pass

func leave() -> void:
	pass

func on_back() -> bool: return false
func on_main() -> bool: return _press_meta("main")
func on_alt() -> bool: return _press_meta("alt")
func on_info() -> bool: return _press_meta("info")
func on_tab(_dir: int) -> bool: return false
func on_look(_v: Vector2, _dt: float) -> void: pass
func default_focus() -> Control: return _find_meta(self, "main")
func shows_hud() -> bool: return false
func music() -> String: return ""
func can_pause() -> bool: return false

# the screen's button with this controller shortcut, if it shows one
func _find_meta(n: Node, pad: String) -> Control:
	for c in n.get_children():
		if c is BaseButton and c.get_meta("pad", "") == pad and c.is_visible_in_tree() and not c.disabled:
			return c
		var f := _find_meta(c, pad)
		if f: return f
	return null

func _press_meta(pad: String) -> bool:
	var b := _find_meta(self, pad)
	if b:
		b.grab_focus()
		b.pressed.emit()
		return true
	return false

# a bottom-right row of action buttons on a stone shelf
func action_bar(buttons: Array, note := "") -> Control:
	var h := Kit.hbox(18)
	h.alignment = BoxContainer.ALIGNMENT_END
	if note != "":
		var l := Kit.label(note, "Sub", true)
		l.custom_minimum_size.x = 520
		l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		h.add_child(l)
	for b in buttons:
		h.add_child(b)
	var holder := Control.new()
	holder.mouse_filter = Control.MOUSE_FILTER_IGNORE
	holder.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	holder.offset_top = -124
	holder.offset_left = 40
	holder.offset_right = -48
	holder.offset_bottom = -36
	h.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	holder.add_child(h)
	add_child(holder)
	return holder

func fmt(n) -> String:
	var v := int(round(float(n)))
	var s := str(absi(v))
	var out := ""
	while s.length() > 3:
		out = "," + s.substr(s.length() - 3) + out
		s = s.substr(0, s.length() - 3)
	return ("-" if v < 0 else "") + s + out

# the parchment inspector on the right of shelf screens; returns the box the shelf fills
func make_inspector(title := "") -> VBoxContainer:
	var p := Kit.panel("Parchment")
	p.set_anchors_and_offsets_preset(Control.PRESET_RIGHT_WIDE)
	p.offset_left = -640; p.offset_right = -36; p.offset_top = 112; p.offset_bottom = -150
	if main != null and main.get("coop") != null and main.run.get("coop") != null:   # co-op: below the team strip
		p.offset_top = 104 + preload("res://godot/ui/core/team_strip.gd").height_for(main.run.coop.names.size())
	p.name = "Inspector"
	add_child(p)
	var v := Kit.vbox(10)
	p.add_child(v)
	if title != "":
		v.add_child(Kit.label(title, "InkHeading"))
	var box := Kit.vbox(10)
	box.size_flags_vertical = Control.SIZE_EXPAND_FILL
	v.add_child(box)
	if not Kit.calm():
		p.modulate.a = 0
		p.position.x += 40
		var tw := create_tween().set_parallel()
		tw.tween_property(p, "modulate:a", 1.0, 0.25).set_delay(0.1)
		tw.tween_property(p, "position:x", p.position.x - 40, 0.3).set_delay(0.1).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	return box

# the main column left of the inspector
func make_column(sep := 12) -> VBoxContainer:
	var v := Kit.vbox(sep)
	v.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	v.offset_left = 40; v.offset_right = -676; v.offset_top = 96; v.offset_bottom = -132
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(v)
	return v

# a section heading on a stone strip, with optional buttons on its right
func section(title: String, buttons := []) -> Control:
	var h := Kit.hbox(14)
	var l := Kit.label(title, "Subhead")
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	l.clip_text = true
	l.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	h.add_child(l)
	for b in buttons: h.add_child(b)
	return Kit.panel("Stone", h)

# "Upgrade one building": a heading, the deck buildings that can take a level, the chosen one's sheet in the inspector
# and one Upgrade button (the anvil, the camp, the smith's event). It scrolls when the deck outgrows the screen.
func upgrade_shelf(col: VBoxContainer, keys: Array, take: Callable) -> GridContainer:
	var S := preload("res://godot/ui/core/shelf.gd")
	if keys.is_empty():
		col.add_child(centered(Kit.label("Every building is fully upgraded.", "Sub")))
		return null
	var items := []
	for k in keys:
		var p = Run.entry(main.run, k)
		items.append({"def": Run.defFor(p), "foot": "Lv %d → %d" % [1 + int(p.get("head", 0)), 2 + int(p.get("head", 0))],
			"detail": func(): return main.upgrade_sheet(p),
			"actions": func():
				var b := Kit.btn("Upgrade", "gold", func(): take.call(k), "main")
				b.custom_minimum_size = Vector2(360, 72)
				return [b]})
	col.add_child(section("Upgrade one building"))
	var shelf: GridContainer = S.new()
	shelf.setup(items, {"inspector": make_inspector(), "sel": 0, "columns": mini(7, items.size()), "width": 150, "gap": 18})
	shelf.activated.connect(func(i): take.call(keys[i]))
	col.add_child(deck_scroll(shelf, items.size(), 7, 150, 18))
	return shelf

# a shelf of deck cards: two rows show whole, and a bigger deck scrolls instead of running off the screen
func deck_scroll(shelf: Control, n: int, cols: int, w: int, gap: int) -> Control:
	if n <= cols * 2: return centered(shelf)
	var sc := ScrollContainer.new()
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	sc.follow_focus = true
	sc.custom_minimum_size = Vector2(0, 2 * w * 1.52 + gap + 36)
	var c := centered(Kit.margin(shelf, 12, 18, 12, 18))
	c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sc.add_child(c)
	return sc

func centered(c: Control) -> CenterContainer:
	var cc := CenterContainer.new()
	cc.mouse_filter = Control.MOUSE_FILTER_IGNORE
	cc.add_child(c)
	return cc
