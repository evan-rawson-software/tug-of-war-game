# The battle report: after the last blow, a parchment scroll over the battlefield with Victory or
# Defeat on a ribbon, both towers, what beat you, your buildings by damage (copies of one building share a row), damage
# dealt and taken by type as painted bars (only the types that came up), and the enemy base as a 3D board of its own
# with its buildings and bonuses. The levels and paths are in the rows' tooltips (docs/screen-rules.md). Its buttons:
# Continue in a run, or Rematch and New battle in the standalone test mode. `left(action)` fires when one is pressed.
extends Control

const UI := preload("res://godot/battle_ui/ui_skin.gd")
const P := preload("res://godot/ui/theme/palette.gd")
const Board := preload("res://godot/battle_ui/base_board.gd")
const ElementTip := preload("res://godot/ui/core/element_tip.gd")
const Icons := preload("res://godot/ui/core/icons.gd")
const Kit := preload("res://godot/ui/core/kit.gd")

signal left(action: String)

const TYPE_COL := {"Slashing": "#c9cdd6", "Piercing": "#9fd06a", "Magic": "#b9a4e6", "Siege": "#e0a050", "Other": "#a89f95"}
const INK := Color("#2e1d10")

var ctl
var standalone := false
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
	var rl := UI.label("Round %d" % r.round, 22, INK, "display"); rl.size_flags_vertical = Control.SIZE_SHRINK_CENTER; towers.add_child(rl)
	towers.add_child(_tower_box(r.boss if r.boss != "" else "Enemy tower", r.enemy, 1))
	if r.beat != "":
		var b := UI.rich(18, Color("#7a2318")); b.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; b.custom_minimum_size.x = w - UI.px(80)
		b.text = "[b]What beat you:[/b] " + r.beat
		v.add_child(b)
	# three columns
	var scroll := ScrollContainer.new(); scroll.name = "Body"; scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	v.add_child(scroll)
	var cols := HBoxContainer.new(); cols.add_theme_constant_override("separation", UI.px(30)); cols.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var pad := MarginContainer.new(); pad.name = "Pad"; pad.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	pad.add_child(cols)
	scroll.add_child(pad)
	var c1 := VBoxContainer.new(); c1.name = "ReportDamage"; c1.size_flags_horizontal = Control.SIZE_EXPAND_FILL; c1.size_flags_stretch_ratio = 1.1; cols.add_child(c1)
	c1.add_child(_heading("Your buildings"))
	c1.add_child(_table(_grouped(r.rows)))
	var c2 := VBoxContainer.new(); c2.size_flags_horizontal = Control.SIZE_EXPAND_FILL; c2.size_flags_stretch_ratio = 0.8; c2.add_theme_constant_override("separation", UI.px(10)); cols.add_child(c2)
	for d in [["Damage dealt", r.dealt], ["Damage taken", r.taken]]:
		c2.add_child(_heading(d[0]))
		c2.add_child(_type_bars(d[1]))
	var c3 := VBoxContainer.new(); c3.size_flags_horizontal = Control.SIZE_EXPAND_FILL; c3.size_flags_stretch_ratio = 1.1; c3.add_theme_constant_override("separation", UI.px(8)); cols.add_child(c3)
	c3.add_child(_heading(str(ctl.st.echo.name) if ctl.st.get("echo") != null else "Enemy base"))
	c3.add_child(_enemy_board())
	c3.add_child(_table(_grouped(r.erows)))
	# the bonuses it had switched on: its icon and step, the name on hover
	var bh := HBoxContainer.new(); bh.add_theme_constant_override("separation", UI.px(14))
	for l in r.enemy_bonus:
		if not l.level: continue
		var one := HBoxContainer.new(); one.add_theme_constant_override("separation", UI.px(4))
		var info: Array = preload("res://godot/sim/game_data.gd").BONUS_INFO.get(l.tag, ["", "", ""])
		one.tooltip_text = "%s %d: %s" % [l.name, l.level, ctl.cap(str(info[1]))]
		if l.level >= 4: one.tooltip_text += "\nWhole army, " + str(info[2])
		one.mouse_filter = Control.MOUSE_FILTER_PASS
		if P.ECOL.has(l.tag): ElementTip.put(one, l.tag, one.tooltip_text)
		one.add_child(_icon(UI.icon_tex(("f_" if preload("res://godot/ui/theme/palette.gd").FCOL.has(l.tag) else "e_") + l.tag), 26))
		one.add_child(UI.label(str(l.level), 18, INK, "bold"))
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

func _icon(tex: Texture2D, size: float) -> TextureRect:
	var ic := TextureRect.new()
	ic.texture = tex
	ic.custom_minimum_size = Vector2(UI.px(size), UI.px(size))
	ic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	ic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	ic.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	ic.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return ic

# copies of one building as one row: how many, their damage and kills together, and each copy's level and path as a tip
func _grouped(rows: Array) -> Array:
	var by := {}
	for r in rows:
		if not by.has(r.name): by[r.name] = {"name": r.name, "def": r.def, "n": 0, "dmg": 0.0, "kills": 0, "sup": 0.0, "aura": r.aura, "who": r.get("who", ""), "tip": [], "burnt": false}
		var g: Dictionary = by[r.name]
		g.n += 1; g.dmg += float(r.dmg); g.kills += int(r.kills); g.sup += float(r.sup)
		if r.level: g.tip.append("Level %d" % r.level + (", %s" % r.path_name if r.path != null else ""))
		if r.get("burnt", false): g.burnt = true; g.tip.append("Burned by Ashfall")
	var out := by.values()
	out.sort_custom(func(a, b): return a.dmg > b.dmg)
	return out

func _table(rows: Array) -> Control:
	var g := GridContainer.new(); g.columns = 3
	g.add_theme_constant_override("h_separation", UI.px(16)); g.add_theme_constant_override("v_separation", UI.px(4))
	if rows.is_empty():
		g.add_child(UI.label("None", 17, Color("#7a6650")))
		return g
	for h in ["", "Damage", "Kills"]:
		var l := UI.label(h, 15, Color("#7a6650"), "bold")
		if h != "": l.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		else: l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		g.add_child(l)
	var pics: Node = get_tree().root.get_node_or_null("Main/Pictures")
	for r in rows:
		var h := HBoxContainer.new(); h.add_theme_constant_override("separation", UI.px(8)); h.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		h.tooltip_text = "\n".join(r.tip); h.mouse_filter = Control.MOUSE_FILTER_PASS
		if r.def.is_empty(): h.add_child(_icon(Icons.dare(r.who, 96) if r.who == "headsman" else Icons.badge("boss", 96), 38))   # the last boss himself or a dare's champion: their mark on the map
		elif pics: h.add_child(_icon(pics.picture(r.def), 38))
		var nm := UI.label(r.name + (" ×%d" % r.n if r.n > 1 else ""), 17, INK, "bold")
		nm.size_flags_horizontal = Control.SIZE_EXPAND_FILL; nm.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		nm.clip_text = true; nm.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		h.add_child(nm)
		if r.burnt: h.add_child(_icon(Icons.glyph("flame", Color("#b8431a"), 48), 24))
		g.add_child(h)
		# an aura's damage is what it added to the spawners round it
		var d := UI.label(("+" if r.aura else "") + ctl.fmt(r.sup if r.aura else r.dmg), 17, INK, "bold"); d.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		if r.aura:
			d.tooltip_text = "Damage it added to the spawners it touches"; d.mouse_filter = Control.MOUSE_FILTER_PASS
		g.add_child(d)
		var k := UI.label("" if r.aura else ctl.fmt(r.kills), 17, INK, "bold"); k.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; g.add_child(k)
	return g

func _type_bars(obj: Dictionary) -> Control:
	var v := VBoxContainer.new(); v.add_theme_constant_override("separation", UI.px(6))
	var top := 1.0
	var types: Array = ctl.TYPES.filter(func(t): return float(obj.get(t, 0.0)) >= 0.5)
	types.sort_custom(func(a, b): return float(obj[a]) > float(obj[b]))
	for t in types: top = maxf(top, float(obj.get(t, 0.0)))
	for t in types:
		var h := HBoxContainer.new(); h.add_theme_constant_override("separation", UI.px(8))
		h.add_child(_icon(UI.icon_tex("k_" + t) if t != "Other" else UI.icon_tex("k_aura"), 26))
		var l := UI.label(t, 17, INK, "bold"); l.custom_minimum_size.x = UI.px(82)
		l.tooltip_text = "Towers, burns and reflected damage" if t == "Other" else ""
		if t == "Other": l.mouse_filter = Control.MOUSE_FILTER_PASS
		h.add_child(l)
		var bar := TypeBar.new(); bar.f = float(obj.get(t, 0.0)) / top; bar.col = Color(TYPE_COL[t]); bar.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		bar.custom_minimum_size = Vector2(UI.px(70), UI.px(18)); bar.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		h.add_child(bar)
		var n := UI.label(ctl.fmt(float(obj.get(t, 0.0))), 17, INK, "bold"); n.custom_minimum_size.x = UI.px(70); n.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		h.add_child(n)
		v.add_child(h)
	if types.is_empty(): v.add_child(UI.label("None", 17, Color("#7a6650")))
	return v

# the enemy's base, revealed: its own little 3D board in a frame
func _enemy_board() -> Control:
	var frame := UI.panel("stone", Vector4(6, 6, 6, 6))
	if DisplayServer.get_name() == "headless": return frame
	var svc := SubViewportContainer.new(); svc.stretch = true; svc.custom_minimum_size = Vector2(UI.px(400), UI.px(210))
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
