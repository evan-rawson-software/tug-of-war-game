# The battle report: after the last blow, a parchment scroll over the battlefield with Victory or
# Defeat on a ribbon, both towers, what beat you, and one list of what fought for you (Evan, 2026-12-23: "Yes, one list"): a row
# each for the tower and every building (copies share one), the most damage first, with a bar in its damage type's colour, the
# type, and the damage dealt, damage taken, life healed and kills. Beside it the enemy base as a 3D board of its own, with the
# same list and its bonuses; the bars of both lists share one scale. A number nobody has gets no column. The names, levels and
# paths are in the rows' tooltips (docs/screen-rules.md). Its buttons:
# Continue in a run, or Rematch and New battle in the standalone test mode. `left(action)` fires when one is pressed.
extends Control

const UI := preload("res://godot/battle_ui/ui_skin.gd")
const P := preload("res://godot/ui/theme/palette.gd")
const Board := preload("res://godot/battle_ui/base_board.gd")
const ElementTip := preload("res://godot/ui/core/element_tip.gd")
const Icons := preload("res://godot/ui/core/icons.gd")
const Kit := preload("res://godot/ui/core/kit.gd")

signal left(action: String)
signal reported(owner: String)   # another player's Echo: hide them

const TYPE_COL := {"Slashing": "#c9cdd6", "Piercing": "#9fd06a", "Magic": "#b9a4e6", "Siege": "#e0a050", "Other": "#a89f95"}
const INK := Color("#2e1d10")
const AURA_COL := "#c9a24a"
# the numbers, in order: [key, what its picture says on hover]
const COLS := [["dmg", "Damage dealt"], ["taken", "Damage taken"], ["healed", "Healed"], ["kills", "Kills"]]
const SKULL := "<svg viewBox=\"0 0 24 24\"><path d=\"M12 2.500c-5.200 0-8.500 3.500-8.500 8 0 3 1.300 5 3.500 6.200V20.500h10v-3.800c2.200-1.200 3.500-3.200 3.500-6.200 0-4.500-3.300-8-8.500-8z\" fill=\"#f1e8d3\" stroke=\"#2e1d10\" stroke-width=\"1.600\" stroke-linejoin=\"round\"/><path d=\"M10.300 20.300v-2.600M13.700 20.300v-2.600\" stroke=\"#2e1d10\" stroke-width=\"1.400\"/><circle cx=\"8.500\" cy=\"11.300\" r=\"2\" fill=\"#2e1d10\"/><circle cx=\"15.500\" cy=\"11.300\" r=\"2\" fill=\"#2e1d10\"/><path d=\"M12 13.500l-1.100 2h2.200z\" fill=\"#2e1d10\"/></svg>"

var ctl
var standalone := false
var _tip: PanelContainer   # a controller's: what the row with the focus is
var main_btn: Button      # Continue, or Rematch: a controller's Menu presses it (battle_screen.gd)
var _sub: SubViewport
var _board

func open(c, is_standalone: bool) -> void:
	ctl = c
	standalone = is_standalone
	name = "Report"
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	var r: Dictionary = ctl.report()
	var vs := get_viewport().get_visible_rect().size
	var panel := UI.panel("parch", Vector4(28, 18, 28, 20)); panel.name = "Scroll"
	var w := minf(vs.x - UI.px(60), UI.px(1440))
	panel.custom_minimum_size = Vector2(w, 0)
	add_child(panel)
	var v := VBoxContainer.new(); v.add_theme_constant_override("separation", UI.px(10)); panel.add_child(v)
	# the title on its ribbon
	var head := Control.new(); head.custom_minimum_size = Vector2(0, UI.px(96)); v.add_child(head)
	var rib = load("res://godot/battle_ui/battle_hud.gd").Ribbon.new()
	rib.tone = 1 if r.won else 2
	rib.size = Vector2(UI.px(560), UI.px(96)); rib.position = Vector2(w / 2.0 - UI.px(280) - UI.px(28), 0)
	head.add_child(rib)
	var t := UI.label("Victory" if r.won else "Defeat", 46, Color(P.GOLD_LIGHT), "display", 7); t.name = "Title"
	t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; t.set_anchors_preset(Control.PRESET_FULL_RECT); t.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	head.add_child(t)
	# both towers
	var towers := HBoxContainer.new(); towers.alignment = BoxContainer.ALIGNMENT_CENTER; towers.add_theme_constant_override("separation", UI.px(40)); v.add_child(towers)
	towers.add_child(_tower_box("Your team's tower" if ctl.players() > 1 else "Your tower", r.you, 0))
	towers.add_child(_bounty(r.bounty[0], "Gold you earned from bounties"))
	var rl := UI.label("Round %d" % r.round + (" / %d" % r.round if ctl.st.timeUp else ""), 22, INK, "display"); rl.size_flags_vertical = Control.SIZE_SHRINK_CENTER; towers.add_child(rl)
	towers.add_child(_bounty(r.bounty[1], "Gold the enemy earned from bounties"))
	towers.add_child(_tower_box(r.boss if r.boss != "" else "Enemy tower", r.enemy, 1))
	if r.beat != "":
		var b := UI.rich(18, Color("#7a2318")); b.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; b.custom_minimum_size.x = w - UI.px(80)
		b.text = "[b]What beat you:[/b] " + r.beat
		v.add_child(b)
	# your list, and the enemy's base with its own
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
	var c1 := VBoxContainer.new(); c1.name = "ReportDamage"; c1.size_flags_horizontal = Control.SIZE_EXPAND_FILL; c1.size_flags_stretch_ratio = 1.5; cols.add_child(c1)
	c1.add_child(_heading("Your buildings"))
	c1.add_child(_table(mine, top))
	var c3 := VBoxContainer.new(); c3.name = "EnemyDamage"; c3.size_flags_horizontal = Control.SIZE_EXPAND_FILL; c3.add_theme_constant_override("separation", UI.px(8)); cols.add_child(c3)
	var base := _heading("The enemy base you faced" if ctl.players() > 1 else "Enemy base")
	if ctl.st.get("echo") != null:   # a player's name on Steam, as they write it
		base = UI.label(str(ctl.st.echo.name), 22, Color("#5a2e10"), "bold")
		base.name = "Player"
		base.clip_text = true
		base.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	c3.add_child(base)
	c3.add_child(_enemy_board())
	c3.add_child(_table(theirs, top))
	# the bonuses it had switched on: its icon and count, the name on hover
	var bh := HBoxContainer.new(); bh.add_theme_constant_override("separation", UI.px(14))
	for l in r.enemy_bonus:
		if not l.level: continue
		var one := HBoxContainer.new(); one.add_theme_constant_override("separation", UI.px(4))
		var info: Array = preload("res://godot/sim/game_data.gd").BONUS_INFO.get(l.tag, ["", "", ""])
		one.tooltip_text = ("%s %d: %s" % [l.name, l.level, info[1 if l.level < 4 else 2]]).replace("your ", "their ")
		one.mouse_filter = Control.MOUSE_FILTER_PASS
		if P.ECOL.has(l.tag): ElementTip.put(one, l.tag, one.tooltip_text); one.set_meta("foes", true)
		one.add_child(_icon(UI.icon_tex(("f_" if preload("res://godot/ui/theme/palette.gd").FCOL.has(l.tag) else "e_") + l.tag), 26))
		one.add_child(UI.label("%d/%d" % [l.count, l.next], 18, INK, "bold"))   # as in the battle's own list
		bh.add_child(one)
	if bh.get_child_count(): c3.add_child(bh)
	else: bh.free()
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
	Kit.pad_badge(main_btn, "main")
	main_btn.grab_focus.call_deferred()
	# the columns scroll when the screen is short (the Steam Deck), rather than shrinking the text
	var body_h := cols.get_combined_minimum_size().y
	scroll.custom_minimum_size.y = body_h
	panel.reset_size()
	var over := panel.get_combined_minimum_size().y - (vs.y - UI.px(24))
	if over > 0:
		scroll.custom_minimum_size.y = maxf(UI.px(160), body_h - over)
		pad.add_theme_constant_override("margin_right", UI.px(24))   # the scroll bar stands beside the last column, not on it
	panel.reset_size()
	var sz := panel.get_combined_minimum_size()
	# in from below
	var goal := Vector2(vs.x / 2.0 - sz.x / 2.0, maxf(UI.px(10), vs.y / 2.0 - sz.y / 2.0))
	panel.position = goal + Vector2(0, UI.px(80))
	modulate.a = 0.0
	var tw := create_tween().set_parallel(true)
	tw.tween_property(self, "modulate:a", 1.0, 0.35)
	tw.tween_property(panel, "position", goal, 0.45).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)

func _heading(t: String) -> Control:
	var l := UI.label(t, 22, Color("#5a2e10"), "display")
	return l

func _tower_box(t: String, hp: Array, side: int) -> Control:
	var v := VBoxContainer.new(); v.add_theme_constant_override("separation", UI.px(4))
	var l := UI.label(t, 16, INK, "bold"); l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; v.add_child(l)
	var bar = load("res://godot/battle_ui/battle_hud.gd").Bar.new(); bar.side = side; bar.custom_minimum_size = Vector2(UI.px(240), UI.px(18))
	bar.f = clampf(hp[0] / maxf(1.0, hp[1]), 0, 1); bar.chip = bar.f
	v.add_child(bar)
	var n := UI.label("%s / %s" % [ctl.fmt(hp[0]), ctl.fmt(hp[1])], 18, INK, "display"); n.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; v.add_child(n)
	return v

# what bounties brought in over the battle, beside its tower
func _bounty(gold: float, tip: String) -> Control:
	var h := HBoxContainer.new(); h.name = "Bounty"; h.add_theme_constant_override("separation", UI.px(5))
	h.tooltip_text = tip; h.mouse_filter = Control.MOUSE_FILTER_PASS
	h.add_child(_icon(UI.icon_tex("coin"), 26))
	h.add_child(UI.label(ctl.fmt(gold), 20, INK, "bold"))
	return h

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
		out.append({"name": "Tower", "icon": Icons.glyph("tower", UI.side_col(side).darkened(0.25), 96, 2.4), "col": UI.side_col(side)}.merged(tower))
	if rest.dmg >= 0.5 or rest.taken >= 0.5:
		out.append({"name": "Bonuses and sold buildings" if side == 0 else "Bonuses", "icon": UI.icon_tex("k_aura"), "col": Color(TYPE_COL.Other)}.merged(rest))
	if tamed.dmg >= 0.5 or tamed.taken >= 0.5:   # Fenja's
		out.append({"name": "Tamed units", "icon": Icons.faction("Beastkin", 96), "col": UI.side_col(side)}.merged(tamed))
	for r in out: r.merge({"def": {}, "n": 1, "sup": 0.0, "aura": false, "dt": "", "tip": [], "burnt": false})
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
		if r.level: g.tip.append("Level %d" % r.level + (", %s" % r.path_name if r.path_name != "" else ""))
		if r.get("burnt", false): g.burnt = true; g.tip.append("Burned by Ashfall")
	return by.values()

func _table(rows: Array, top: float) -> Control:
	var cols := COLS.filter(func(c): return rows.any(func(r): return roundf(r[c[0]]) > 0 or (c[0] == "dmg" and r.sup >= 0.5)))
	var g := GridContainer.new(); g.columns = 3 + cols.size()
	g.add_theme_constant_override("h_separation", UI.px(12)); g.add_theme_constant_override("v_separation", UI.px(3))
	for i in 3: g.add_child(Control.new())
	for c in cols:
		var ic := _icon({"dmg": Icons.sword(), "healed": Icons.heart(), "taken": UI.icon_tex("s_guard"), "kills": Icons.from_svg("report/skull", SKULL, 64)}[c[0]], 26)
		ic.size_flags_horizontal = Control.SIZE_SHRINK_END
		ic.tooltip_text = c[1]; ic.mouse_filter = Control.MOUSE_FILTER_PASS
		g.add_child(ic)
	for r in rows: _row(g, r, cols, top)
	return g

# the buildings' pictures: the run screens', or its own in the standalone test mode
var _own: Node
func _pics() -> Node:
	var p: Node = get_tree().root.get_node_or_null("Main/Pictures")
	if p != null: return p
	if _own == null: _own = preload("res://godot/ui/core/pictures.gd").new(); add_child(_own)
	return _own

func _row(g: GridContainer, r: Dictionary, cols: Array, top: float) -> void:
	var tip := "\n".join([str(r.name) + (" ×%d" % r.n if r.n > 1 else "")] + r.tip)
	var pic := Control.new(); pic.custom_minimum_size = Vector2(UI.px(46), UI.px(32))
	var tex = r.get("icon")
	if tex == null and r.def.is_empty(): tex = Icons.dare(r.who, 96) if r.who == "headsman" else Icons.badge("boss", 96)   # the last boss himself or a dare's champion: their mark on the map
	elif tex == null: tex = _pics().picture(r.def)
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
		var v: float = r.sup if r.aura and c[0] == "dmg" else float(r[c[0]])
		var l := UI.label(("+" if r.aura and c[0] == "dmg" else "") + ctl.fmt(v) if roundf(v) > 0 or (c[0] == "dmg" and not r.aura and (r.dt != "" or r.has("icon"))) else "", 17, INK, "bold")
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; l.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		cells.append(l)
	if r.aura: tip += "\nBonus damage it gave"
	for c in cells:
		c.tooltip_text = tip; c.mouse_filter = Control.MOUSE_FILTER_PASS
		g.add_child(c)
	pic.add_child(_spot(tip))

# With a controller or the arrow keys a row can hold the focus, on its picture, and says what the mouse reads on hover. A click never
# lands on it, so the focus stays on the button that goes on.
func _spot(text: String) -> Control:
	var s := Control.new(); s.name = "Spot"
	s.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	s.mouse_filter = Control.MOUSE_FILTER_IGNORE
	s.focus_mode = Control.FOCUS_ALL
	s.set_meta("text", text)
	s.draw.connect(func(): if s.has_focus(): s.draw_rect(Rect2(Vector2.ZERO, s.size), Color("#b8431a"), false, UI.px(2.5)))
	s.focus_entered.connect(func(): s.queue_redraw(); _say(s, text))
	s.focus_exited.connect(func(): s.queue_redraw(); _tip.visible = false)
	return s

func _say(by: Control, text: String) -> void:
	if _tip == null:
		_tip = UI.panel("slab", Vector4(16, 8, 16, 10)); _tip.name = "Tip"; _tip.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_tip.add_child(UI.label("", 16, Color(P.TEXT), "body", 2))
		add_child(_tip)
	(_tip.get_child(0) as Label).text = text
	_tip.visible = true
	await get_tree().process_frame   # the list may have scrolled to it
	if not is_instance_valid(by) or not by.has_focus(): return
	_tip.reset_size()
	var at := by.get_global_rect()
	_tip.global_position = Vector2(at.end.x + UI.px(6), clampf(at.get_center().y - _tip.size.y / 2.0, 0.0, get_viewport_rect().size.y - _tip.size.y))

# the enemy's base, revealed: its own little 3D board in a frame
func _enemy_board() -> Control:
	var frame := UI.panel("stone", Vector4(6, 6, 6, 6))
	if DisplayServer.get_name() == "headless": return frame
	var svc := SubViewportContainer.new(); svc.stretch = true; svc.custom_minimum_size = Vector2(UI.px(400), UI.px(180))
	_sub = SubViewport.new(); _sub.own_world_3d = true; _sub.msaa_3d = Viewport.MSAA_4X
	svc.add_child(_sub)
	var env := Environment.new(); env.background_mode = Environment.BG_COLOR; env.background_color = Color("#b8a27e")
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.ambient_light_color = Color("#f6e4c4"); env.ambient_light_energy = 0.5
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	var we := WorldEnvironment.new(); we.environment = env; _sub.add_child(we)
	var sun := DirectionalLight3D.new(); sun.light_energy = 1.3; sun.shadow_enabled = true; _sub.add_child(sun); sun.look_at_from_position(Vector3(-6, 14, 9), Vector3.ZERO)
	_board = Board.new(); _board.ctl = ctl; _board.view_side = ctl.foe(); _board.team = 1
	_board.ready.connect(func(): _board.scale = Vector3.ONE; _board.rotation.y = 0.12; _board.sync())
	_sub.add_child(_board)
	var cam := Camera3D.new(); cam.fov = 30; _sub.add_child(cam)
	cam.look_at_from_position(Vector3(-2.0, 11.5, 12.5), Vector3(-0.8, 0.3, 0.7))
	cam.current = true
	Board.BM.Ink.grade(env, cam, Board.BM.art() == "ink")
	frame.add_child(svc)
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
