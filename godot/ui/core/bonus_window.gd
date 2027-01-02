# The Bonuses window (the top bar's button; in a battle the menu's): every faction and element with your count, and beside them what
# the one you point at does at each of its steps, the reached ones on gold (Evan, 2027-01-02: "There should be a way to see what all the
# faction bonuses are somewhere else"). On the run's screens your count is what your whole deck comes to, in a battle what stands in
# your base, with what your unique buildings make of a bonus. Everything keeps its place, whatever you own.
extends Control

const Kit := preload("res://godot/ui/core/kit.gd")
const Icons := preload("res://godot/ui/core/icons.gd")
const GD := preload("res://godot/sim/game_data.gd")
const TagCounts := preload("res://godot/ui/core/tag_counts.gd")
const BonusTip := preload("res://godot/ui/core/bonus_tip.gd")
const Theme_ := preload("res://godot/ui/theme/ui_theme.gd")

const SIDE := 640.0        # the sheet's width
const ENTRY := Vector2(350, 62)

var main: Node
var tag := ""              # the one the sheet shows
var _entries := {}         # tag -> its button
var _counts := {}          # tag -> your count
var _sheet: VBoxContainer
var _ctl = null            # the battle's controller, in a battle

func _init() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP

func build() -> void:
	_ctl = main.battle_node.get("ctl") if main.battle_node != null else null
	_counts = _ctl.side().counts if _ctl != null else TagCounts.tags(main.run)
	var dim := ColorRect.new(); dim.color = Kit.VEIL
	Kit.full(dim)
	dim.gui_input.connect(func(e): if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT: close())
	add_child(dim)
	var c := CenterContainer.new(); Kit.full(c); c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(c)
	var frame := Kit.panel("DarkFrame")
	c.add_child(frame)
	var t := Kit.label("Bonuses", "Heading")
	t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var cl := Kit.btn("Close", "", close, "back")
	cl.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var left := Kit.vbox(18)
	left.add_child(_grid(GD.FACTIONS))
	var line := ColorRect.new()
	line.color = Color(0.72, 0.57, 0.25, 0.45)
	line.custom_minimum_size.y = 2
	line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	left.add_child(line)
	left.add_child(_grid(GD.ELEMENTS + [GD.AETHER]))
	var parch := Kit.panel("Parchment")
	parch.custom_minimum_size.x = SIDE
	_sheet = Kit.vbox(22)
	_sheet.name = "BonusSheet"
	parch.add_child(_sheet)
	frame.add_child(Kit.vbox(14, [Kit.hbox(24, [t, cl]), Kit.hbox(22, [left, parch])]))
	show_tag(_entries.keys().reduce(func(best, x): return x if _n(x) > _n(best) else best))   # the one you have most of
	Kit.sfx("page")
	if not Kit.calm():
		frame.modulate.a = 0
		create_tween().tween_property(frame, "modulate:a", 1.0, 0.15)

func _n(x: String) -> int: return int(_counts.get(x, 0))

func _grid(tags: Array) -> Control:
	var g := GridContainer.new()
	g.columns = 2
	g.add_theme_constant_override("h_separation", 12); g.add_theme_constant_override("v_separation", 8)
	g.mouse_filter = Control.MOUSE_FILTER_IGNORE
	for x in tags: g.add_child(_entry(x))
	return g

# its icon, its name, your count and its steps
func _entry(x: String) -> Button:
	var n := _n(x)
	var b := Kit.btn("", "clear", show_tag.bind(x))
	b.name = "Tag_" + x
	b.custom_minimum_size = Vector2(ENTRY.x, ENTRY.y * (1.0 + (Kit._gs().text_scale() - 1.0) * 0.6))
	b.accessibility_name = "%s %d" % [x, n]
	b.mouse_entered.connect(show_tag.bind(x))
	b.focus_entered.connect(show_tag.bind(x))
	var back := Panel.new()
	back.name = "Back"
	back.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(Kit.full(back))
	var h := Kit.hbox(8)
	h.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(Kit.full(h))
	h.offset_left = 12; h.offset_right = -12
	var ic := Kit.icon(Icons.element(x, 96) if x in GD.ELEMENTS or x == GD.AETHER else Icons.faction(x, 96), 42)
	var nm := Kit.label(x, "Sub")
	nm.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var count := Kit.label(str(n) if n > 0 else "", "Sub", false, HORIZONTAL_ALIGNMENT_RIGHT)
	count.name = "Count"
	for l in [nm, count]:
		l.add_theme_font_override("font", Theme_.font("body_bold"))
		l.add_theme_color_override("font_color", Color("#f4e4c1") if n > 0 else Color("#b3a78f"))
	count.add_theme_font_size_override("font_size", Theme_.least(26))
	h.add_child(ic); h.add_child(nm); h.add_child(count); h.add_child(Kit.spacer(6))
	for at in GD.steps(x):
		var s := BonusTip.step(at, _reached(x, at))
		s.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		h.add_child(s)
	_entries[x] = b
	return b

# The Parley Stone turns the faction bonuses at 4 and 6 off
func _parley(x: String) -> bool: return _ctl != null and x in GD.FACTIONS and _ctl.side().uniq.has("q_parley")
func _reached(x: String, at: int) -> bool: return _n(x) >= at and not (_parley(x) and at > GD.steps(x)[0])

func show_tag(x: String) -> void:
	if x == tag: return
	tag = x
	for k in _entries:
		var s := Theme_.flat(Color("#4a3a2c") if k == x else Color(0.09, 0.07, 0.1, 0.72), 9, Color("#f0cf85") if k == x else Color(0.72, 0.57, 0.25, 0.4), 3 if k == x else 2, 0)
		_entries[k].get_node("Back").add_theme_stylebox_override("panel", s)
	for c in _sheet.get_children():
		_sheet.remove_child(c)
		c.queue_free()
	var el: bool = not x in GD.FACTIONS
	var info: Array = _ctl.bonus_info(_ctl.side(), x) if _ctl != null else GD.BONUS_INFO[x]
	var who := Kit.label(x, "InkBold")
	_sheet.add_child(Kit.hbox(18, [Kit.element(x, 92) if el else Kit.icon(Icons.faction(x, 192), 92), Kit.vbox(0, [Kit.label(info[0], "InkHeading"), who])]))
	for r in BonusTip.rows(x, info):
		var on := _reached(x, r[0])
		var st := BonusTip.step(r[0], on, 28)
		st.custom_minimum_size.x = 44
		var l := Kit.rich(("[b]%s:[/b] " % r[1] if r[1] != "" else "") + r[2] + ".", "InkRich")
		l.name = "Bonus%d" % r[0]
		l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		for f in ["normal_font_size", "bold_font_size"]: l.add_theme_font_size_override(f, Theme_.least(int(28 * (1.0 + (Kit._gs().text_scale() - 1.0) * 0.5))))
		_sheet.add_child(Kit.hbox(16, [st, l]))

func default_focus() -> Control: return _entries[tag]

func close() -> void:
	if main: main.close_overlay(self)
	else: queue_free()
