# The battle report (ui.js report): after the last blow, a parchment scroll over the battlefield with Victory or
# Defeat on a ribbon, both towers, damage by building (with each aura's share and the path picked), damage dealt and
# taken by type as painted bars, what beat you, and the enemy base revealed as a 3D board of its own. Its buttons:
# Continue in a run, or Rematch and New battle in the standalone test mode. `left(action)` fires when one is pressed.
extends Control

const UI := preload("res://godot/battle_ui/ui_skin.gd")
const P := preload("res://godot/ui/theme/palette.gd")
const Board := preload("res://godot/battle_ui/base_board.gd")

signal left(action: String)

const TYPE_COL := {"Slashing": "#c9cdd6", "Piercing": "#9fd06a", "Magic": "#b9a4e6", "Siege": "#e0a050", "Other": "#a89f95"}
const INK := Color("#2e1d10")

var ctl
var standalone := false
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
	var dim := ColorRect.new(); dim.color = Color(0.05, 0.03, 0.04, 0.55); dim.set_anchors_preset(Control.PRESET_FULL_RECT); add_child(dim)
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
	var t := UI.label(r.title, 46 if not r.quit else 34, Color(P.GOLD_LIGHT), "display", 7); t.name = "Title"
	t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; t.set_anchors_preset(Control.PRESET_FULL_RECT); t.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	head.add_child(t)
	# both towers
	var towers := HBoxContainer.new(); towers.alignment = BoxContainer.ALIGNMENT_CENTER; towers.add_theme_constant_override("separation", UI.px(40)); v.add_child(towers)
	towers.add_child(_tower_box("Your team's tower" if ctl.players() > 1 else "Your tower", r.you, 0))
	var rl := UI.label("Round %d" % r.round, 22, INK, "display"); rl.size_flags_vertical = Control.SIZE_SHRINK_CENTER; towers.add_child(rl)
	towers.add_child(_tower_box("Enemy tower", r.enemy, 1))
	if r.beat != "":
		var b := UI.rich(17, Color("#7a2318")); b.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; b.custom_minimum_size.x = w - UI.px(80)
		b.text = "[b]What beat you:[/b] " + r.beat
		v.add_child(b)
	# three columns
	var scroll := ScrollContainer.new(); scroll.name = "Body"; scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	v.add_child(scroll)
	var cols := HBoxContainer.new(); cols.add_theme_constant_override("separation", UI.px(22)); cols.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(cols)
	var c1 := VBoxContainer.new(); c1.name = "ReportDamage"; c1.size_flags_horizontal = Control.SIZE_EXPAND_FILL; c1.size_flags_stretch_ratio = 1.1; cols.add_child(c1)
	c1.add_child(_heading("Your buildings" if ctl.players() > 1 else "Damage by building"))
	c1.add_child(_table(r.rows, "Building"))
	var note := UI.label("Sold buildings aren't listed.", 13, Color("#7a6650")); c1.add_child(note)
	var c2 := VBoxContainer.new(); c2.size_flags_horizontal = Control.SIZE_EXPAND_FILL; c2.size_flags_stretch_ratio = 0.9; c2.add_theme_constant_override("separation", UI.px(8)); cols.add_child(c2)
	c2.add_child(_heading("Damage dealt by type"))
	c2.add_child(_type_bars(r.dealt))
	c2.add_child(_heading("Damage taken by type"))
	c2.add_child(_type_bars(r.taken))
	var c3 := VBoxContainer.new(); c3.size_flags_horizontal = Control.SIZE_EXPAND_FILL; c3.size_flags_stretch_ratio = 1.15; c3.add_theme_constant_override("separation", UI.px(6)); cols.add_child(c3)
	c3.add_child(_heading(r.enemy_title))
	var el := UI.rich(13.5, Color("#5a4632")); el.text = r.enemy_line; el.custom_minimum_size.x = UI.px(400); c3.add_child(el)
	c3.add_child(_enemy_board())
	c3.add_child(_table(r.erows.slice(0, 6), "Enemy building"))
	var eb := UI.rich(13.5, INK); eb.custom_minimum_size.x = UI.px(400)
	var bt := "[b]Enemy bonuses[/b]  "
	if r.enemy_bonus.is_empty(): bt += "[color=#7a6650]None.[/color]"
	else:
		var parts := []
		for l in r.enemy_bonus:
			if l.level: parts.append("%s %s %d" % [UI.img(("f_" if load("res://godot/battle_ui/battle_hud.gd").FCOL.has(l.tag) else "e_") + l.tag, 16), l.name, l.level])
		bt += ", ".join(parts) if parts.size() else "[color=#7a6650]None switched on.[/color]"
	eb.text = bt; c3.add_child(eb)
	# the buttons
	var acts := HBoxContainer.new(); acts.alignment = BoxContainer.ALIGNMENT_CENTER; acts.add_theme_constant_override("separation", UI.px(16)); v.add_child(acts)
	if standalone:
		var again := UI.button("Rematch", "gold", 24, Vector4(30, 12, 30, 14)); again.name = "Rematch"
		var fresh := UI.button("New battle", "btn", 20, Vector4(26, 12, 26, 14)); fresh.name = "NewBattle"
		again.pressed.connect(func(): left.emit("rematch"))
		fresh.pressed.connect(func(): left.emit("new"))
		acts.add_child(again); acts.add_child(fresh)
		again.call_deferred("grab_focus")
	else:
		var go := UI.button("Continue", "gold", 24, Vector4(40, 12, 40, 14)); go.name = "Continue"
		go.pressed.connect(func(): left.emit("continue"))
		acts.add_child(go)
		go.call_deferred("grab_focus")
	# the columns scroll when the screen is short (the Steam Deck), rather than shrinking the text
	var body_h := cols.get_combined_minimum_size().y
	scroll.custom_minimum_size.y = body_h
	panel.reset_size()
	var over := panel.get_combined_minimum_size().y - (vs.y - UI.px(24))
	if over > 0: scroll.custom_minimum_size.y = maxf(UI.px(160), body_h - over)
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
	var l := UI.label(t, 19, Color("#5a2e10"), "display")
	return l

func _tower_box(t: String, hp: Array, side: int) -> Control:
	var v := VBoxContainer.new(); v.add_theme_constant_override("separation", UI.px(4))
	var l := UI.label(t, 16, INK, "bold"); l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; v.add_child(l)
	var bar = load("res://godot/battle_ui/battle_hud.gd").Bar.new(); bar.side = side; bar.custom_minimum_size = Vector2(UI.px(240), UI.px(18))
	bar.f = clampf(hp[0] / maxf(1.0, hp[1]), 0, 1); bar.chip = bar.f
	v.add_child(bar)
	var n := UI.label("%s / %s" % [ctl.fmt(hp[0]), ctl.fmt(hp[1])], 18, INK, "display"); n.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; v.add_child(n)
	return v

func _table(rows: Array, first: String) -> Control:
	var g := GridContainer.new(); g.columns = 3
	g.add_theme_constant_override("h_separation", UI.px(14)); g.add_theme_constant_override("v_separation", UI.px(3))
	for h in [first, "Damage", "Kills"]:
		var l := UI.label(h, 14, Color("#7a6650"), "bold")
		if h != first: l.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		else: l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		g.add_child(l)
	if rows.is_empty():
		var l := UI.label("None placed.", 14, Color("#7a6650")); g.add_child(l); g.add_child(Control.new()); g.add_child(Control.new())
	for r in rows:
		var nm := UI.rich(14.5, INK); nm.autowrap_mode = TextServer.AUTOWRAP_OFF; nm.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		var t := "%s [color=#8a5a10]Lv %d[/color]" % [r.name, r.level]
		if r.path != null: t += " [color=#8a5a10][b]%s[/b][/color]" % r.path
		if r.aura: t += "\n[color=#7a6650]aura added about %s damage[/color]" % ctl.fmt(r.sup)
		nm.text = t
		nm.tooltip_text = ("Path %s: %s" % [r.path, r.path_name]) if r.path != null else ""
		g.add_child(nm)
		var d := UI.label(ctl.fmt(r.dmg), 15, INK, "bold"); d.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; g.add_child(d)
		var k := UI.label(str(r.kills), 15, INK, "bold"); k.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; g.add_child(k)
	return g

func _type_bars(obj: Dictionary) -> Control:
	var v := VBoxContainer.new(); v.add_theme_constant_override("separation", UI.px(4))
	var top := 1.0
	for t in ctl.TYPES: top = maxf(top, float(obj.get(t, 0.0)))
	for t in ctl.TYPES:
		var h := HBoxContainer.new(); h.add_theme_constant_override("separation", UI.px(8))
		var ic := TextureRect.new(); ic.custom_minimum_size = Vector2(UI.px(20), UI.px(20)); ic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		ic.texture = UI.icon_tex("k_" + t) if t != "Other" else UI.icon_tex("k_aura")
		h.add_child(ic)
		var l := UI.label(t, 13.5, INK, "bold"); l.custom_minimum_size.x = UI.px(84)
		l.tooltip_text = "Other (tower, burn, reflect)" if t == "Other" else t
		l.mouse_filter = Control.MOUSE_FILTER_PASS
		h.add_child(l)
		var bar := TypeBar.new(); bar.f = float(obj.get(t, 0.0)) / top; bar.col = Color(TYPE_COL[t]); bar.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		bar.custom_minimum_size = Vector2(UI.px(80), UI.px(16)); bar.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		h.add_child(bar)
		var n := UI.label(ctl.fmt(float(obj.get(t, 0.0))), 14, INK, "bold"); n.custom_minimum_size.x = UI.px(64); n.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		h.add_child(n)
		v.add_child(h)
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
	_board.ready.connect(func(): _board.scale = Vector3.ONE; _board.sync())
	_sub.add_child(_board)
	var cam := Camera3D.new(); cam.fov = 30; _sub.add_child(cam)
	cam.look_at_from_position(Vector3(-2.0, 11.5, 12.5), Vector3(-0.8, 0.3, 0.7))
	cam.current = true
	frame.add_child(svc)
	return frame

func _process(dt: float) -> void:
	if _board: _board.rotation.y = sin(Time.get_ticks_msec() / 1000.0 * 0.35) * 0.18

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
