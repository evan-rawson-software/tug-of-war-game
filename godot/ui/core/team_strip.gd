# The co-op team strip under the run's top bar: each player's colour ring, name and where
# they are (in the market, at an event, on the map, voted, getting ready, ready, in battle, left), and one line on what the team waits for.
# Shown on the run screens while this copy is in a co-op run (main.coop).
extends PanelContainer

const Kit := preload("res://godot/ui/core/kit.gd")
const Pal := preload("res://godot/ui/theme/palette.gd")
const Coop := preload("res://godot/run/coop.gd")
const Run := preload("res://godot/run/run.gd")
const Icons := preload("res://godot/ui/core/icons.gd")
const Theme_ := preload("res://godot/ui/theme/ui_theme.gd")
const CUI := preload("res://godot/ui/core/commander_ui.gd")

var _rows: GridContainer
var _line: Label
var _sig := ""

# the strip's height for n players (two players to a row), so the screens' right-hand panels can start below it
static func height_for(n: int) -> int:
	return 30 + 36 * int(ceil(n / 2.0)) + 30

# a player's colour ring (the ring under their units in battle)
class Ring extends Control:
	var col := Color.WHITE
	var filled := false
	func _init(c: Color, px := 26, fill := false) -> void:
		col = c; filled = fill
		custom_minimum_size = Vector2(px, px)
		mouse_filter = Control.MOUSE_FILTER_IGNORE
	func _draw() -> void:
		var r := minf(size.x, size.y) * 0.5
		var c := size * 0.5
		draw_circle(c, r - 1.0, Color(0.06, 0.04, 0.03, 0.85))
		if filled: draw_circle(c, r * 0.45, col)
		draw_arc(c, r * 0.72, 0.0, TAU, 32, col, maxf(3.0, r * 0.32), true)

func _init() -> void:
	theme_type_variation = "Shade"
	set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	offset_top = 96
	offset_right = -30
	grow_horizontal = Control.GROW_DIRECTION_BEGIN
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	var v := Kit.vbox(6)
	add_child(v)
	_rows = GridContainer.new()
	_rows.columns = 2
	_rows.add_theme_constant_override("h_separation", 26)
	_rows.add_theme_constant_override("v_separation", 4)
	v.add_child(_rows)
	_line = Kit.label("", "Small", true)
	_line.custom_minimum_size.x = 560
	_line.add_theme_color_override("font_color", Pal.GOLD_LIGHT)
	v.add_child(_line)

# what a player does while the others may be done already: their own run's phase (Evan, 2027-01-01, on "at their stop": "this is useless
# information. What stop? What even is a stop?")
const DOING := {"shop": "in the market", "start-shop": "shopping", "event": "at an event", "upgrade": "at the Forge", "reward": "picking a reward"}

# a teammate's line is a button: their deck and relics (Evan, 2027-01-02: "In coop I should be able to see my allies deck and relics")
const PAD := Vector4(8, 0, 10, 0)
func _button(h: HBoxContainer, who: String) -> Button:
	var ic := Kit.icon(Icons.glyph("deck", Color("#f4e4c1"), 64), 24)
	ic.size_flags_horizontal = Control.SIZE_EXPAND | Control.SIZE_SHRINK_END
	h.add_child(ic)
	for x in h.find_children("*", "Control", true, false) + [h]: x.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var b := Kit.btn("", "icon")
	for st in ["normal", "hover", "pressed"]: b.add_theme_stylebox_override(st, Theme_.sbt("btn_wood_%s.png" % st, 14, PAD))
	b.tooltip_text = "%s's deck and relics" % who
	b.add_child(Kit.full(h))
	h.offset_left = PAD.x; h.offset_right = -PAD.z
	return b

static func state_of(c: Dictionary, i: int, one_path := false) -> String:
	if c.away[i]: return "AI"
	if c.phase == "prep" and c.done[i] and c.pact[i]: return "accepted"   # the team's dare, still waiting for the others
	if c.phase == "prep" or c.phase == "vote":
		# in the vote everyone is on the map
		return ("ready" if one_path else "voted") if c.votes[i] != null else ("on the map" if c.done[i] or c.phase == "vote" else DOING.get(c.get("doing", [])[i] if i < c.get("doing", []).size() else "", "choosing"))
	if c.phase == "loadout": return "ready" if c.ready[i] else "getting ready"
	if c.phase == "battle": return "in battle"
	return ""

# what the team waits for, only when it isn't plain from the names above
static func wait_line(run: Dictionary) -> String:
	var c: Dictionary = run.coop
	if c.phase == "prep" or c.phase == "vote":
		if run.phase != "map" or Run.onePath(run): return ""
		return "Vote where to go next." if c.votes[c.me] == null else "Votes are drawn at random: more votes, better odds."
	return ""

func show_for(main: Node) -> void:
	var on: bool = main.coop != null and not main.run.is_empty() and main.run.get("coop") != null and main.battle_node == null \
		and main.screen_name not in ["coop", "title", "end", "standin"]
	visible = on
	if not on: return
	var c: Dictionary = main.run.coop
	custom_minimum_size = Vector2(560, height_for(c.names.size()) - 14)
	# only when something in it changed, so a click isn't lost and a controller keeps its place
	var led_ = c.get("leaders", [])
	var sig := str([c.names, led_, c.away, c.done, c.me, range(c.n).map(func(i): return state_of(c, i, Run.onePath(main.run))), Theme_.shrink, GameSettings.text_scale()])
	_line.text = wait_line(main.run)
	_line.visible = _line.text != ""
	if sig == _sig: return
	_sig = sig
	var held := ""
	for ch in _rows.get_children():
		if ch.has_focus(): held = ch.name
		_rows.remove_child(ch); ch.queue_free()
	for i in c.names.size():
		var h := Kit.hbox(8)
		h.add_child(Ring.new(Coop.color(i), 26, bool(c.done[i]) and not c.away[i]))
		var led = CUI.GD.commander(c.get("leaders", [])[i]) if i < c.get("leaders", []).size() else null
		if led != null: h.add_child(CUI.face(led, 32))
		var nm := Kit.label(str(c.names[i]) + (" (you)" if i == c.me else ""), "Sub")
		nm.clip_text = true
		nm.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		nm.custom_minimum_size.x = 150 if led == null else 112
		h.add_child(nm)
		var st := Kit.label(state_of(c, i, Run.onePath(main.run)), "Small")
		st.add_theme_color_override("font_color", Pal.GOOD if c.done[i] and not c.away[i] else Pal.MUTE)
		h.add_child(st)
		if c.away[i]: h.modulate.a = 0.55
		if i == c.me: _rows.add_child(Kit.margin(h, int(PAD.x), 0, int(PAD.z), 0)); continue
		var b := _button(h, str(c.names[i]))
		b.name = "Mate%d" % i
		b.pressed.connect(main.show_team.bind(i))
		_rows.add_child(b)
		var fit := func(): b.custom_minimum_size = Vector2(h.get_combined_minimum_size().x + PAD.x + PAD.z, 34)
		h.minimum_size_changed.connect(fit)   # the size of the writing can change under it
		fit.call()
		if held == b.name: b.grab_focus()
