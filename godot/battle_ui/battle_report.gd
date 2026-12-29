# The battle report: after the last blow, a parchment scroll over the battlefield with Victory or
# Defeat on a ribbon, both towers, what beat you, and the two bases side by side, yours and the enemy's (Evan, 2026-12-26: "if we're showing
# the enemy base there, we should show our own base as well"): each a 3D board with one list under it (Evan, 2026-12-23: "Yes, one list"): a
# row each for the tower and every building (copies share one), the most damage first, with a bar in its damage type's colour, the type, and
# the damage dealt, damage taken, life healed and kills, and the bonuses it had. Both lists have the same columns, as wide, so that their
# bars share one scale. A number nobody has gets no column. In co-op a button for each player stands over your
# base, yours first and each name in its player's colour: a press shows that player's base and list there (Evan, 2026-12-28: "I want to see the combat
# stats of my allies units too").
#
# Everything with a meaning explains itself (Evan, 2026-12-26: "add more tooltips to explain what icons and values mean"): _tell() gives a
# control its tooltip, which looks like the battle HUD's, for the mouse and for a controller, whose focus goes over all of them but the bars and
# the type marks: a row's own tooltip says what those do (docs/screen-rules.md). Its buttons:
# Continue in a run, or Rematch and New battle in the standalone test mode. `left(action)` fires when one is pressed.
extends Control

const UI := preload("res://godot/battle_ui/ui_skin.gd")
const P := preload("res://godot/ui/theme/palette.gd")
const Board := preload("res://godot/battle_ui/base_board.gd")
const Icons := preload("res://godot/ui/core/icons.gd")
const Kit := preload("res://godot/ui/core/kit.gd")
const CT := preload("res://godot/ui/core/card_text.gd")
const GD := preload("res://godot/sim/game_data.gd")
const Sim := preload("res://godot/sim/sim.gd")
const Coop := preload("res://godot/run/coop.gd")

signal left(action: String)
signal reported(owner: String)   # another player's Echo: hide them

const TYPE_COL := {"Slashing": "#c9cdd6", "Piercing": "#9fd06a", "Magic": "#b9a4e6", "Siege": "#e0a050", "Other": "#a89f95"}
const INK := Color("#2e1d10")
const AURA_COL := "#c9a24a"
# the numbers, in order: [key, its name, what its picture says on hover, its picture in a tooltip]
const COLS := [["dmg", "Damage dealt", "The longer the bar, the more damage. Both sides use the same scale.\nThe bar's colour is the damage type.", "s_dmg"],
	["taken", "Damage taken", "Damage its units took. For a tower, the health it lost.", "s_guard"],
	["healed", "Healing", "Health its units restored.", "s_hp"],
	["kills", "Kills", "Units it killed.", "s_kills"]]
const BOARD_H := 180.0     # the bases' pictures, and the least they shrink to before the lists scroll
const BOARD_LEAST := 130.0

var ctl
var standalone := false
var _tip: PanelContainer   # what is pointed at, or has a controller's focus
var _tip_of: Control
var main_btn: Button      # Continue, or Rematch: a controller's Menu presses it (battle_screen.gd)
var _boards: Array[Control] = []
var shown := -1           # co-op: the player whose base and list stand at the left

func open(c, is_standalone: bool) -> void:
	ctl = c
	standalone = is_standalone
	name = "Report"
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	shown = ctl.me >> 1
	_result = ctl.report()
	_fill()

var _result := {}
# puts the scroll together; again: another player's base was asked for, so it doesn't come in anew
func _fill(again_ := false) -> void:
	var r := _result.duplicate()
	if shown != ctl.me >> 1: r.merge(ctl.report_of(ctl.st.sides[2 * shown]), true)
	var vs := get_viewport().get_visible_rect().size
	var panel := UI.panel("parch", Vector4(28, 18, 28, 20)); panel.name = "Scroll"
	var w := minf(vs.x - UI.px(60), UI.px(1440))
	panel.custom_minimum_size = Vector2(w, 0)
	add_child(panel)
	var v := VBoxContainer.new(); v.add_theme_constant_override("separation", UI.px(10)); panel.add_child(v)
	# the title on its ribbon
	var head := Control.new(); head.custom_minimum_size = Vector2(0, UI.px(96)); v.add_child(head)
	var rib = load("res://godot/battle_ui/hud_widgets.gd").Ribbon.new()
	rib.tone = 1 if r.won else 2
	rib.size = Vector2(UI.px(560), UI.px(96)); rib.position = Vector2(w / 2.0 - UI.px(280) - UI.px(28), 0)
	head.add_child(rib)
	var t := UI.label("Victory" if r.won else "Defeat", 46, Color(P.GOLD_LIGHT), "display", 7); t.name = "Title"
	t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; t.set_anchors_preset(Control.PRESET_FULL_RECT); t.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	head.add_child(t)
	# both towers
	var towers := HBoxContainer.new(); towers.alignment = BoxContainer.ALIGNMENT_CENTER; towers.add_theme_constant_override("separation", UI.px(40)); v.add_child(towers)
	var team: bool = ctl.players() > 1
	var marks := ", ".join(GD.CFG.gateMarks.slice(0, -1).map(_share)) + " and " + _share(GD.CFG.gateMarks[-1])
	var boss: bool = r.boss != ""
	towers.add_child(_tower_box("Your team's tower" if team else "Your tower", r.you, 0, "\nYour team shares one tower." if team else ""))
	towers.add_child(_bounty(r.bounty[0], 0, "Gold you earned from enemy units that died, and for getting the enemy tower down to %s health." % marks))
	var rl := UI.label("Round %d" % r.round + (" / %d" % r.round if ctl.st.timeUp else ""), 22, INK, "display"); rl.size_flags_vertical = Control.SIZE_SHRINK_CENTER; rl.name = "Rounds"; towers.add_child(rl)
	_tell(rl, _title("Round %d" % r.round) + ("\nThe last round. The tower with the larger share of its health left wins." if ctl.st.timeUp else "\nThe round the battle ended in."))
	towers.add_child(_bounty(r.bounty[1], 1, "Gold the enemy earned from your units that died, and for getting your tower down to %s health." % marks))
	towers.add_child(_tower_box(r.boss if boss else "Enemy tower", r.enemy, 1))
	if r.beat != "":
		var b := UI.rich(18, Color("#7a2318")); b.name = "Beat"; b.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; b.custom_minimum_size.x = w - UI.px(80)
		b.text = "[b]What beat you:[/b] " + r.beat
		# no wider than its words, so that its tooltip opens at them
		var long: float = UI.font("bold").get_string_size("What beat you: ", HORIZONTAL_ALIGNMENT_LEFT, -1, UI.fs(18)).x + UI.font("body").get_string_size(r.beat, HORIZONTAL_ALIGNMENT_LEFT, -1, UI.fs(18)).x
		b.custom_minimum_size.x = minf(b.custom_minimum_size.x, ceilf(long) + UI.px(8))
		b.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		v.add_child(b)
		_tell(b, _title("What beat you") + "\nThe main reason you lost." + _types_in(r.beat))
	# your base and the enemy's, each with its list
	var mine := _rows(r.rows, r.towers[0], r.rest[0], r.tamed[0], 0)
	var theirs := _rows(r.erows, r.towers[1], r.rest[1], r.tamed[1], 1)
	var top := 1.0
	for x in mine + theirs: top = maxf(top, x.dmg + x.sup)
	var scroll := ScrollContainer.new(); scroll.name = "Body"; scroll.follow_focus = true; scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	v.add_child(scroll)
	var cols := HBoxContainer.new(); cols.add_theme_constant_override("separation", UI.px(30)); cols.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var pad := MarginContainer.new(); pad.name = "Pad"; pad.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	pad.add_child(cols)
	scroll.add_child(pad)
	var shown_cols := COLS.filter(func(c): return (mine + theirs).any(func(x): return roundf(x[c[0]]) > 0 or (c[0] == "dmg" and x.sup >= 0.5)))
	var wide := shown_cols.map(func(c): return (mine + theirs).reduce(func(m, x): return maxf(m, _long(_num(x, c[0]))), 0.0))
	var who := "Enemy base"
	if ctl.st.get("echo") != null: who = str(ctl.st.echo.name)   # a player's name on Steam, as they write it
	for i in 2:
		var side := VBoxContainer.new(); side.name = ["ReportDamage", "EnemyDamage"][i]; cols.add_child(side)
		side.size_flags_horizontal = Control.SIZE_EXPAND_FILL; side.add_theme_constant_override("separation", UI.px(8))
		var h := _heading(["Your base", who][i], i == 1 and ctl.st.get("echo") != null)
		if team and i == 0:
			h.free(); h = _players(); side.add_child(h)
			side.add_child(_base_board(0, _whose_base())); side.add_child(_table(mine, top, shown_cols, wide, _bonuses(r.bonus)))
			continue
		side.add_child(h)
		var says := "As it was when the battle ended."
		if team: says += "\nThe base you faced. Your teammates faced others."
		_tell(h, _title(["Your base", who][i]) + "\n" + says)
		side.add_child(_base_board(i, ["Your base", who][i]))
		side.add_child(_table([mine, theirs][i], top, shown_cols, wide, _bonuses([r.bonus, r.enemy_bonus][i])))
	# the buttons
	var acts := HBoxContainer.new(); acts.alignment = BoxContainer.ALIGNMENT_CENTER; acts.add_theme_constant_override("separation", UI.px(16)); v.add_child(acts)
	if standalone:
		var again := UI.button("Rematch", "gold", 24, Vector4(30, 12, 30, 14)); again.name = "Rematch"
		var fresh := UI.button("New battle", "btn", 20, Vector4(26, 12, 26, 14)); fresh.name = "NewBattle"
		again.pressed.connect(func(): left.emit("rematch"))
		fresh.pressed.connect(func(): left.emit("new"))
		acts.add_child(again); acts.add_child(fresh)
		main_btn = again
	else:
		var go := UI.button("Continue", "gold", 24, Vector4(40, 12, 40, 14)); go.name = "Continue"
		go.pressed.connect(func(): left.emit("continue"))
		acts.add_child(go)
		main_btn = go
		if ctl.st.get("echo") != null and ctl.st.echo.get("owner") != null:
			var rep := UI.button("Report", "btn", 20, Vector4(26, 12, 26, 14)); rep.name = "Report"
			Kit.two_tap(rep, "Hide player?", func():
				rep.disabled = true
				rep.text = "Hidden"
				main_btn.grab_focus()
				reported.emit(str(ctl.st.echo.owner)))
			acts.add_child(rep)
			var about := _title("Report") + "\nYou won't meet this player's bases again."
			for on in [rep.mouse_entered, rep.focus_entered]: on.connect(func(): _say(rep, about))
			for off in [rep.mouse_exited, rep.focus_exited]: off.connect(func(): _hush(rep))
	# a controller's way over the top of the scroll, whose parts are too far apart to find each other
	var row := towers.get_children().map(_spot_of)
	for i in row.size():
		if i: _pair(row[i - 1], row[i], SIDE_RIGHT)
	var heads := cols.get_children().map(func(x): return _spot_of(x.get_child(0)))
	var tabs: Array = cols.get_child(0).get_child(0).get_children() if team else []
	for i in tabs.size():
		if i: _pair(tabs[i - 1], tabs[i], SIDE_RIGHT)
		if tabs[i] != heads[0]: tabs[i].focus_neighbor_bottom = tabs[i].get_path_to(_spot_of(_boards[0])); tabs[i].focus_neighbor_top = tabs[i].get_path_to(row[0])
	_pair(tabs[-1] if team else heads[0], heads[1], SIDE_RIGHT)
	var beat: Node = v.get_node_or_null("Beat")
	for i in 2:
		_pair(row[[0, 4][i]], heads[i], SIDE_BOTTOM)
		if beat: heads[i].focus_neighbor_top = heads[i].get_path_to(_spot_of(beat))
	for x in row:
		if beat: x.focus_neighbor_bottom = x.get_path_to(_spot_of(beat))
		elif x not in [row[0], row[4]]: x.focus_neighbor_bottom = x.get_path_to(heads[0])
	if beat: _pair(row[2], _spot_of(beat), SIDE_BOTTOM); _spot_of(beat).focus_neighbor_bottom = _spot_of(beat).get_path_to(heads[0])
	var along := []   # both sides' bonuses and column pictures, left to right
	for i in 2:
		var side := cols.get_child(i)
		var strip := (side.find_child("Bonuses", true, false).get_children() + side.find_children("Head_*", "Control", true, false)).filter(func(x): return x.has_node("Spot")).map(_spot_of)
		var first: Control = side.find_children("Row0", "Control", true, false)[0].get_node("Spot") if side.find_child("Row0", true, false) else main_btn
		for x in strip:
			_pair(_spot_of(_boards[i]), x, SIDE_BOTTOM)
			_pair(x, first, SIDE_BOTTOM)
			if along.size(): _pair(along[-1], x, SIDE_RIGHT)
			along.append(x)
		if strip.size():
			_spot_of(_boards[i]).focus_neighbor_bottom = _spot_of(_boards[i]).get_path_to(strip[0])
			first.focus_neighbor_top = first.get_path_to(strip[0])
	Kit.pad_badge(main_btn, "main")
	if again_: heads[0].grab_focus.call_deferred()
	else: main_btn.grab_focus.call_deferred()
	# with many rows the bases' pictures get lower, and then the columns scroll, rather than shrinking the text
	var body_h := cols.get_combined_minimum_size().y
	scroll.custom_minimum_size.y = body_h
	panel.reset_size()
	var over := panel.get_combined_minimum_size().y - (vs.y - UI.px(24))
	if over > 0:
		var less := minf(over, UI.px(BOARD_H - BOARD_LEAST))
		for x in _boards: x.custom_minimum_size.y -= less
		body_h -= less; over -= less
		scroll.custom_minimum_size.y = body_h
	if over > 0:
		scroll.custom_minimum_size.y = maxf(UI.px(160), body_h - over)
		pad.add_theme_constant_override("margin_right", UI.px(24))   # the scroll bar stands beside the last column, not on it
	panel.reset_size()
	var sz := panel.get_combined_minimum_size()
	# in from below
	var goal := Vector2(vs.x / 2.0 - sz.x / 2.0, maxf(UI.px(10), vs.y / 2.0 - sz.y / 2.0))
	panel.position = goal
	if again_: return
	panel.position += Vector2(0, UI.px(80))
	modulate.a = 0.0
	var tw := create_tween().set_parallel(true)
	tw.tween_property(self, "modulate:a", 1.0, 0.35)
	tw.tween_property(panel, "position", goal, 0.45).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)

# co-op: whose base the left side shows
func _whose_base() -> String: return "Your base" if shown == ctl.me >> 1 else ctl.partner_name(shown) + "'s base"

func _players() -> Control:
	var h := HBoxContainer.new(); h.name = "Players"; h.add_theme_constant_override("separation", UI.px(6))
	h.custom_minimum_size.y = maxf(UI.font("bold").get_height(UI.fs(22, "bold")), UI.font("display").get_height(UI.fs(22, "display")))
	var me: int = ctl.me >> 1
	for p in [me] + range(ctl.players()).filter(func(q): return q != me):
		var b := UI.button("You" if p == me else ctl.partner_name(p), "btn", 17, Vector4(12, 2, 12, 3)); b.name = "Player%d" % p
		b.add_theme_font_override("font", UI.font("bold"))
		b.clip_text = true; b.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		for k in ["font_color", "font_hover_color", "font_pressed_color", "font_focus_color", "font_hover_pressed_color"]: b.add_theme_color_override(k, Coop.text(p))
		if p == shown: b.add_theme_stylebox_override("normal", UI.box("btn", "sel", Vector4(12, 2, 12, 3))); h.set_meta("spot", b)
		b.pressed.connect(func(): show_player(p))
		h.add_child(b)
	return h

func show_player(p: int) -> void:
	if p == shown: return
	shown = p
	var old := get_node("Scroll"); remove_child(old); old.queue_free()
	_boards.clear(); _tip_of = null
	if _tip: _tip.visible = false
	_fill(true)
	if _tip: move_child(_tip, -1)

func _heading(t: String, player := false) -> Control:
	var l := UI.label(t, 22, Color("#5a2e10"), "bold" if player else "display")
	l.custom_minimum_size.y = maxf(UI.font("bold").get_height(UI.fs(22, "bold")), UI.font("display").get_height(UI.fs(22, "display")))   # the two bases stay level
	if player:
		l.name = "Player"
		l.clip_text = true
		l.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	else: l.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	return l

static func _share(x) -> String: return "%d%%" % roundi(float(x) * 100)

func _tower_box(t: String, hp: Array, side: int, more := "") -> Control:
	var all := MarginContainer.new(); all.name = ["YourTower", "EnemyTower"][side]
	var v := VBoxContainer.new(); v.add_theme_constant_override("separation", UI.px(4)); all.add_child(v)
	var l := UI.label(t, 16, INK, "bold"); l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; v.add_child(l)
	var bar = load("res://godot/battle_ui/hud_widgets.gd").Bar.new(); bar.side = side; bar.custom_minimum_size = Vector2(UI.px(240), UI.px(18))
	bar.f = clampf(hp[0] / maxf(1.0, hp[1]), 0, 1); bar.chip = bar.f
	v.add_child(bar)
	var n := UI.label("%s / %s" % [ctl.fmt(hp[0]), ctl.fmt(hp[1])], 18, INK, "display"); n.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; v.add_child(n)
	_tell(all, _title(t) + "\nHealth left and max health." + more)
	return all

# what bounties brought in over the battle, beside its tower
func _bounty(gold: float, side: int, tip: String) -> Control:
	var all := MarginContainer.new(); all.name = ["YourBounties", "EnemyBounties"][side]; all.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var h := HBoxContainer.new(); h.add_theme_constant_override("separation", UI.px(5)); all.add_child(h)
	h.add_child(_icon(UI.icon_tex("coin"), 26))
	h.add_child(UI.label(ctl.fmt(gold), 20, INK, "bold"))
	_tell(all, _title(["Your bounties", "Enemy bounties"][side]) + "\n" + tip)
	return all

# the bonuses a base had switched on, its icon and count, in the order of the battle's own list (factions, a thin line, elements) and with the
# same tooltip
func _bonuses(lines: Array) -> Control:
	var bh := HFlowContainer.new(); bh.name = "Bonuses"; bh.add_theme_constant_override("h_separation", UI.px(14))
	lines = lines.filter(func(l): return l.level > 0)
	var tribes := lines.filter(func(l): return P.FCOL.has(l.tag))
	var elements := lines.filter(func(l): return not P.FCOL.has(l.tag))
	for l in tribes + elements:
		if tribes.size() and elements.size() and is_same(l, elements[0]):
			var line := Control.new(); line.name = "Line"; line.custom_minimum_size = Vector2(UI.px(2), UI.px(26)); line.mouse_filter = Control.MOUSE_FILTER_IGNORE
			line.draw.connect(func(): line.draw_rect(Rect2(Vector2.ZERO, line.size), Color(INK, 0.4)))
			bh.add_child(line)
		var all := MarginContainer.new(); bh.add_child(all)
		var one := HBoxContainer.new(); one.add_theme_constant_override("separation", UI.px(4)); all.add_child(one)
		one.add_child(_icon(UI.icon_tex(("f_" if P.FCOL.has(l.tag) else "e_") + l.tag), 26))
		one.add_child(UI.label("%d/%d" % [l.count, l.next], 18, INK, "bold"))
		_tell(all, l.tip)
	return bh

func _icon(tex: Texture2D, size: float) -> TextureRect:
	var ic := TextureRect.new()
	ic.texture = tex
	ic.custom_minimum_size = Vector2(UI.px(size), UI.px(size))
	ic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	ic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	ic.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	ic.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return ic

# a list's rows, the most damage first: its buildings, its tower and what no building did
func _rows(buildings: Array, tower: Dictionary, rest: Dictionary, tamed: Dictionary, side: int) -> Array:
	var out := _grouped(buildings)
	if side == 0 or ctl.st.get("lord") == null or tower.dmg >= 0.5:   # the last boss's empty tower is himself by then
		out.append({"name": ("Your team's tower" if ctl.players() > 1 else "Your tower") if side == 0 else "Enemy tower", "tower": true, "icon": Icons.glyph("tower", UI.side_col(side).darkened(0.25), 96, 2.4), "col": UI.side_col(side)}.merged(tower))
	if rest.dmg >= 0.5 or rest.taken >= 0.5:
		out.append({"name": "Bonuses and sold buildings" if side == 0 else "Bonuses", "rest": true, "icon": UI.icon_tex("k_aura"), "col": Color(TYPE_COL.Other)}.merged(rest))
	if tamed.dmg >= 0.5 or tamed.taken >= 0.5:   # Fenja's
		out.append({"name": "Tamed units", "tamed": true, "icon": Icons.faction("Beastkin", 96), "col": UI.side_col(side)}.merged(tamed))
	for r in out: r.merge({"foe": side == 1, "def": {}, "n": 1, "sup": 0.0, "aura": false, "dt": "", "tip": [], "burnt": false})
	out.sort_custom(func(a, b): return a.dmg + a.sup > b.dmg + b.sup)
	return out

# copies of one building as one row: how many, their numbers together, and each copy's level and path as a tip
func _grouped(rows: Array) -> Array:
	var by := {}
	for r in rows:
		if not by.has(r.name): by[r.name] = {"name": r.name, "def": r.def, "n": 0, "dmg": 0.0, "taken": 0.0, "healed": 0.0, "kills": 0, "sup": 0.0, "aura": r.aura, "dt": r.dt, "who": r.get("who", ""), "tip": [], "burnt": false}
		var g: Dictionary = by[r.name]
		g.n += 1
		for k in ["dmg", "taken", "healed", "kills", "sup"]: g[k] += r[k]
		if r.level: g.tip.append("Lv %d" % r.level + (", %s" % r.path_name if r.path_name != "" else ""))
		if r.get("burnt", false): g.burnt = true
	return by.values()

# a number as its column writes it; "" for none
func _num(r: Dictionary, k: String) -> String:
	var gave: bool = r.aura and k == "dmg"
	var v: float = r.sup if gave else float(r[k])
	if roundf(v) > 0: return ("+" if gave else "") + ctl.fmt(v)
	return ctl.fmt(v) if k == "dmg" and not r.aura and (r.dt != "" or r.has("icon")) else ""

func _long(t: String) -> float:
	return ceilf(UI.font("bold").get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, UI.fs(17, "bold")).x)

# cols: the columns, and wide: how wide each is, the same for both lists. The bonuses stand in the head's free place, under the base's picture
func _table(rows: Array, top: float, cols: Array, wide: Array, bonuses: Control) -> Control:
	var g := GridContainer.new(); g.columns = 3 + cols.size()
	g.add_theme_constant_override("h_separation", UI.px(12)); g.add_theme_constant_override("v_separation", UI.px(3))
	for x in [Control.new(), bonuses, Control.new()]: g.add_child(x)
	for i in cols.size():
		var c: Array = cols[i]
		var ic := _icon({"dmg": Icons.sword(), "healed": Icons.heart(), "taken": UI.icon_tex("s_guard"), "kills": UI.icon_tex("s_kills")}[c[0]], 26)
		ic.name = "Head_" + c[0]
		ic.size_flags_horizontal = Control.SIZE_SHRINK_END
		_tell(ic, _title(c[1]) + "\n" + c[2])
		var cell := MarginContainer.new(); cell.custom_minimum_size.x = maxf(wide[i], UI.px(26)); cell.add_child(ic)
		cell.mouse_filter = Control.MOUSE_FILTER_IGNORE
		g.add_child(cell)
	for i in rows.size(): _row(g, rows[i], cols, top).name = "Row%d" % i
	return g

# ---------- what the tooltips say ----------
static func _title(t: String) -> String:
	return "[b][color=#f0cf85]%s[/color][/b]" % t.replace("[", "[lb]")   # a player's name may hold one

# the damage and armor types a text names, each with what it is good and bad against
func _types_in(t: String) -> String:
	var out := ""
	for d in GD.TYPE_TABLE:
		if (d + " damage") in t: out += "\n%s %s" % [UI.img("k_" + d, 16), CT.dmg_tip(d)]
	for a in ["Light", "Medium", "Heavy"]:
		if (a + " armor") in t: out += "\n%s %s" % [UI.img("k_" + a, 16), CT.arm_tip(a)]
	return out

# a whole row: what it is, its copies' levels and paths, and every number with its name
func _row_tip(r: Dictionary) -> String:
	var t := _title(r.name) + (" ×%d" % r.n if r.n > 1 else "")
	if r.has("rest"): t += "\nDamage from bonuses" + (" and from units of buildings you sold." if r.name != "Bonuses" else ".")
	elif r.has("tamed"): t += "\nEnemies that Fenja tamed."
	elif r.has("who") and r.who != "": t += "\nThe enemy's boss." if r.who == "lord" else "\nThe enemy's champion."
	if r.n > 1: t += "\n%d copies, added together:" % r.n
	for l in r.tip: t += "\n" + l
	if r.burnt: t += "\n[color=#ff9a7a]Burned by Ashfall[/color]"
	if r.aura: return t + "\n%s Bonus damage [b]%s[/b]\nWhat its aura added to units from adjacent buildings. Their rows count it too." % [UI.img("s_dmg", 16), _num(r, "dmg") if r.sup >= 0.5 else "0"]
	for c in COLS:
		var n := _num(r, c[0])
		if n != "": t += "\n%s %s [b]%s[/b]" % [UI.img(c[3], 16), "Health lost" if r.has("tower") and c[0] == "taken" else c[1], n]
	return t + (_type_line(r) if r.dt != "" else "")

func _type_line(r: Dictionary) -> String:
	return "\n%s %s" % [UI.img("k_" + r.dt, 16), CT.dmg_tip(r.dt)]

func _bar_tip(r: Dictionary) -> String:
	var t := _title("Bonus damage" if r.aura else "Damage dealt") + "   [b]%s[/b]" % _num(r, "dmg")
	if r.aura: return t + "\nWhat its aura added to units from adjacent buildings."
	return t + "\nBoth sides use the same scale." + ("\nColour: %s %s damage" % [UI.img("k_" + r.dt, 16), r.dt] if r.dt != "" else "")

# the buildings' pictures: the run screens', or its own in the standalone test mode
var _own: Node
func _pics() -> Node:
	var p: Node = get_tree().root.get_node_or_null("Main/Pictures")
	if p != null: return p
	if _own == null: _own = preload("res://godot/ui/core/pictures.gd").new(); add_child(_own)
	return _own

# its picture, which a controller's focus goes to
func _row(g: GridContainer, r: Dictionary, cols: Array, top: float) -> Control:
	var tip := _row_tip(r)
	var pic := Control.new(); pic.custom_minimum_size = Vector2(UI.px(46), UI.px(32))
	var tex = r.get("icon")
	if tex == null and r.def.is_empty(): tex = Icons.dare(r.who, 96) if r.who == "headsman" else Icons.badge("boss", 96)   # the last boss himself or a dare's champion: their mark on the map
	elif tex == null: tex = _pics().picture(r.def, r.foe, ctl.whose(ctl.st.sides[2 * shown]))
	var ic := _icon(tex, 0); pic.add_child(ic)
	var out := 0 if r.has("icon") or r.def.is_empty() else UI.px(6)   # a building's picture has air round it
	ic.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); ic.offset_left = -out; ic.offset_top = -out; ic.offset_right = out; ic.offset_bottom = out
	if r.n > 1:   # copies of a building: how many, on its picture
		var n := UI.label("×%d" % r.n, 15, INK, "bold"); n.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
		n.grow_horizontal = Control.GROW_DIRECTION_BEGIN; n.grow_vertical = Control.GROW_DIRECTION_BEGIN
		n.add_theme_color_override("font_outline_color", Color("#ead9b4")); n.add_theme_constant_override("outline_size", UI.px(6))
		pic.add_child(n)
	if r.burnt:
		var fl := _icon(Icons.glyph("flame", Color("#b8431a"), 48), 20); fl.set_anchors_and_offsets_preset(Control.PRESET_TOP_LEFT); pic.add_child(fl)
	var bar := TypeBar.new()
	bar.f = (r.dmg + r.sup) / top; bar.col = r.get("col", Color(TYPE_COL.get(r.dt, AURA_COL)))
	bar.custom_minimum_size = Vector2(UI.px(70), UI.px(18)); bar.size_flags_horizontal = Control.SIZE_EXPAND_FILL; bar.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var kind: Control = _icon(UI.icon_tex("k_" + r.dt), 26) if r.dt != "" else Control.new()
	var cells: Array[Control] = [pic, bar, kind]
	for c in cols:
		var l := UI.label(_num(r, c[0]), 17, INK, "bold")
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; l.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		cells.append(l)
	for c in cells: g.add_child(c)
	for c in cells:
		if c == bar: _tell(c, _bar_tip(r), false)
		elif c == kind and r.dt != "": _tell(c, _title(r.dt + " damage") + CT.dmg_tip(r.dt).trim_prefix(r.dt + " damage").replace(": ", "\n").replace("strong", "Strong").replace("weak", "Weak").replace(", ", "\n"), false)
		else: _tell(c, tip, c == pic)
	return pic

# ---------- the tooltip ----------
# Gives a control its tooltip. focus: a controller or the arrow keys reach it too, on a frame of its own over it (Spot) that no click lands on,
# so the focus stays on the button that goes on. A box (HBoxContainer and such) needs a MarginContainer round it for that
func _tell(c: Control, text: String, focus := true) -> void:
	c.mouse_filter = Control.MOUSE_FILTER_PASS
	for x in c.find_children("*", "Control", true, false): x.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.set_meta("text", text)
	c.mouse_entered.connect(func(): _say(c, c.get_meta("text")))
	c.mouse_exited.connect(func(): _hush(c))
	if not focus: return
	var s := Control.new(); s.name = "Spot"
	s.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	s.mouse_filter = Control.MOUSE_FILTER_IGNORE
	s.focus_mode = Control.FOCUS_ALL
	s.set_meta("text", text)
	s.draw.connect(func(): if s.has_focus(): s.draw_rect(Rect2(Vector2.ZERO, s.size).grow(UI.px(2)), Color("#b8431a"), false, UI.px(2.5)))
	s.focus_entered.connect(func(): s.queue_redraw(); _say(s, text))
	s.focus_exited.connect(func(): s.queue_redraw(); _hush(s))
	c.add_child(s)

static func _spot_of(c: Node) -> Control: return c.get_meta("spot") if c.has_meta("spot") else c.get_node("Spot")

# b is the next one on that side of a, and a on the other side of b
static func _pair(a: Control, b: Control, side: int) -> void:
	a.set_focus_neighbor(side, a.get_path_to(b))
	b.set_focus_neighbor((side + 2) % 4, b.get_path_to(a))

func _hush(by: Control) -> void:
	if _tip_of != by: return
	_tip_of = null
	_tip.visible = false

func _say(by: Control, text: String) -> void:
	if _tip == null:
		_tip = UI.panel("slab", Vector4(16, 9, 16, 11)); _tip.name = "Tip"; _tip.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_tip.add_child(UI.rich(14.5, P.TEXT, 2))
		add_child(_tip)
	_tip_of = by
	var said: RichTextLabel = _tip.get_child(0)
	said.autowrap_mode = TextServer.AUTOWRAP_OFF   # as wide as its longest line, up to a point
	said.custom_minimum_size.x = 0
	said.text = text
	var w := minf(said.get_content_width() + 2, UI.px(340 * UI.text_k * UI.boost))
	said.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	said.custom_minimum_size.x = w
	_tip.modulate.a = 0.0
	_tip.visible = true
	await get_tree().process_frame   # the list may have scrolled to it
	if not is_instance_valid(by) or _tip_of != by: return
	_tip.reset_size()
	var at := by.get_global_rect()
	if by in _boards: at = Rect2(by.get_global_transform() * by.get_meta("at", Vector2.ZERO) - Vector2(0, UI.px(8)), Vector2(UI.px(8), UI.px(28)))   # a building on it, where the pointer is
	_tip.global_position = _beside(at, _tip.size, get_viewport_rect().size, UI.px(8))
	_tip.modulate.a = 1.0

# where a tooltip goes: under what it is about, over it where there is no room, and never off the screen
static func _beside(at: Rect2, size_: Vector2, vs: Vector2, gap: float) -> Vector2:
	var y := at.end.y + gap
	if y + size_.y > vs.y - gap: y = at.position.y - gap - size_.y
	return Vector2(at.position.x, y).clamp(Vector2(gap, gap), (vs - size_ - Vector2(gap, gap)).max(Vector2(gap, gap)))

# a base as the battle left it: a little 3D board of its own in a frame. Pointing at a building names it
func _base_board(i: int, title: String) -> Control:
	var s = ctl.foe() if i else ctl.st.sides[2 * shown]
	var frame := UI.panel("stone", Vector4(6, 6, 6, 6)); frame.name = ["YourBoard", "EnemyBoard"][i]
	var view := Control.new(); view.custom_minimum_size = Vector2(UI.px(400), UI.px(BOARD_H)); frame.add_child(view)
	_boards.append(view)
	var said := _title(title) + "\nGold mine %s" % ("Lv %d" % s.mine if s.mine else "not upgraded")
	if DisplayServer.get_name() == "headless": _tell(view, said); return frame
	var svc := SubViewportContainer.new(); svc.stretch = true; svc.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var sub := SubViewport.new(); sub.own_world_3d = true; sub.msaa_3d = Viewport.MSAA_4X
	svc.add_child(sub); view.add_child(svc)
	var env := Environment.new(); env.background_mode = Environment.BG_COLOR; env.background_color = Color("#b8a27e")
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.ambient_light_color = Color("#f6e4c4"); env.ambient_light_energy = 0.5
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	var we := WorldEnvironment.new(); we.environment = env; sub.add_child(we)
	var sun := DirectionalLight3D.new(); sun.light_energy = 1.3; sun.shadow_enabled = true; sub.add_child(sun); sun.look_at_from_position(Vector3(-6, 14, 9), Vector3.ZERO)
	var board = Board.new(); board.ctl = ctl; board.view_side = s; board.team = ctl.whose(s)
	board.ready.connect(func(): board.scale = Vector3.ONE; board.rotation.y = 0.12; board.sync())
	sub.add_child(board)
	var cam := Camera3D.new(); cam.fov = 30; sub.add_child(cam)
	cam.look_at_from_position(Vector3(-2.0, 11.5, 12.5), Vector3(-0.8, 0.3, 0.7))
	cam.current = true
	Board.BM.Ink.grade(env, cam, Board.BM.art() == "ink")
	_tell(view, said)
	view.gui_input.connect(func(e: InputEvent):
		if not e is InputEventMouseMotion: return
		view.set_meta("at", e.position)
		var uid: int = board.building_at(cam, e.position)
		var b = Sim.byUid(s, uid) if uid else null
		var now: String = said if b == null else _title(b.def.name) + "\nLv %d" % b.level + (", " + ctl.path_names(b) if ctl.path_names(b) != "" else "")
		if now == view.get_meta("text"): return
		view.set_meta("text", now)
		_say(view, now))
	return frame

class TypeBar extends Control:
	var f := 0.0
	var col := Color.WHITE
	var _a := 0.0
	func _process(dt: float) -> void:
		_a = move_toward(_a, f, dt * 1.2)
		queue_redraw()
	func _draw() -> void:
		var w := size.x; var h := size.y
		draw_rect(Rect2(0, 0, w, h), Color(0.25, 0.16, 0.08, 0.25))
		if _a > 0:
			draw_rect(Rect2(0, 0, w * _a, h), col.darkened(0.25))
			draw_rect(Rect2(0, 0, w * _a, h * 0.45), col)
		draw_rect(Rect2(0, 0, w, h), Color(0.25, 0.16, 0.08, 0.6), false, 1.0)
