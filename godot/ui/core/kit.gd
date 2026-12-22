# The interface's building blocks, so every screen looks and feels the same: painted buttons with a press sound, a
# little lift on hover and focus and a controller glyph where they have a shortcut; parchment and oak panels; title
# ribbons; icon chips; building cards (tiles) and their stat sheets (docs/cards.md).
extends RefCounted

const Pal := preload("res://godot/ui/theme/palette.gd")
const Theme_ := preload("res://godot/ui/theme/ui_theme.gd")
const Icons := preload("res://godot/ui/core/icons.gd")
const CT := preload("res://godot/ui/core/card_text.gd")
const GD := preload("res://godot/sim/game_data.gd")

# behind a pop-up: just enough to set it apart, never dark (docs/screen-rules.md, rule 13)
const VEIL := Color(0.02, 0.01, 0.01, 0.2)

static func _gs() -> Node:
	return Engine.get_main_loop().root.get_node_or_null("GameSettings")

static func _audio() -> Node:
	return Engine.get_main_loop().root.get_node_or_null("GameAudio")

static func sfx(name: String) -> void:
	var a := _audio()
	if a: a.ui(name)

static func calm() -> bool:
	var g := _gs()
	return g != null and g.calm()

# ---------- buttons ----------
# kind: "" (wood), "gold" (the main action), "red", "title", "title_gold", "icon", "tab", "choice", "clear"
# pad: the controller shortcut that presses it ("main", "back", "alt", "info", "prev", "next"); shown as a glyph
static func btn(text: String, kind := "", cb = null, pad := "", sound := "") -> Button:
	var b := Button.new()
	b.text = text
	b.theme_type_variation = {"": "", "gold": "GoldButton", "red": "RedButton", "title": "TitleButton", "title_gold": "TitleGold",
		"icon": "IconButton", "tab": "TabButton", "choice": "ChoiceButton", "clear": "ClearButton"}.get(kind, "")
	b.focus_mode = Control.FOCUS_ALL
	b.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	var snd := sound if sound != "" else ("confirm" if kind in ["gold", "title_gold"] else ("back" if pad == "back" else "click"))
	b.pressed.connect(func(): sfx(snd))
	if cb != null:
		b.pressed.connect(cb)
	juice(b)
	if pad != "":
		b.set_meta("pad", pad)
		var g := TextureRect.new()
		g.texture = Icons.pad_glyph(pad, 40)
		g.custom_minimum_size = Vector2(34, 34)
		g.size = Vector2(34, 34)
		g.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		g.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		g.position = Vector2(-12, -12)
		g.mouse_filter = Control.MOUSE_FILTER_IGNORE
		g.name = "PadGlyph"
		var gs := _gs()
		g.visible = gs != null and gs.pad_mode
		if gs:
			gs.input_mode_changed.connect(func(p): if is_instance_valid(g): g.visible = p)
		b.add_child(g)
	return b

# a little lift and glow on hover and focus, a squash on press (none with Calm effects)
static func juice(c: Control, lift := 1.04) -> void:
	c.resized.connect(func(): c.pivot_offset = c.size / 2)
	var go := func(s: float, t: float):
		if calm() or not c.is_inside_tree():
			c.scale = Vector2.ONE
			return
		var tw := c.create_tween()
		tw.tween_property(c, "scale", Vector2.ONE * s, t).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	c.mouse_entered.connect(func():
		if c is BaseButton and c.disabled: return
		sfx("hover"); go.call(lift, 0.14))
	c.mouse_exited.connect(func(): if not c.has_focus(): go.call(1.0, 0.12))
	c.focus_entered.connect(func(): go.call(lift, 0.14))
	c.focus_exited.connect(func(): go.call(1.0, 0.12))
	if c is BaseButton:
		c.button_down.connect(func(): go.call(0.96, 0.05))
		c.button_up.connect(func(): go.call(lift if c.is_hovered() or c.has_focus() else 1.0, 0.12))

# ---------- text ----------
static func label(text: String, variation := "", wrap := false, align := HORIZONTAL_ALIGNMENT_LEFT) -> Label:
	var l := Label.new()
	l.text = text
	l.theme_type_variation = variation
	l.horizontal_alignment = align
	if wrap:
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return l

static func rich(bb: String, variation := "", fit := true) -> RichTextLabel:
	var r := RichTextLabel.new()
	r.bbcode_enabled = true
	r.text = bb
	r.fit_content = fit
	r.scroll_active = false
	r.theme_type_variation = variation
	r.mouse_filter = Control.MOUSE_FILTER_PASS
	r.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	return r

# ---------- layout ----------
static func panel(variation := "", child: Control = null) -> PanelContainer:
	var p := PanelContainer.new()
	p.theme_type_variation = variation
	if child: p.add_child(child)
	return p

static func vbox(sep := -1, kids := []) -> VBoxContainer:
	var v := VBoxContainer.new()
	if sep >= 0: v.add_theme_constant_override("separation", sep)
	for k in kids: v.add_child(k)
	return v

static func hbox(sep := -1, kids := []) -> HBoxContainer:
	var h := HBoxContainer.new()
	if sep >= 0: h.add_theme_constant_override("separation", sep)
	for k in kids: h.add_child(k)
	return h

static func margin(c: Control, l: int, t: int, r: int, b: int) -> MarginContainer:
	var m := MarginContainer.new()
	m.add_theme_constant_override("margin_left", l); m.add_theme_constant_override("margin_top", t)
	m.add_theme_constant_override("margin_right", r); m.add_theme_constant_override("margin_bottom", b)
	m.add_child(c)
	return m

static func spacer(w := 0, h := 0, expand := false) -> Control:
	var c := Control.new()
	c.custom_minimum_size = Vector2(w, h)
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if expand:
		c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		c.size_flags_vertical = Control.SIZE_EXPAND_FILL
	return c

static func full(c: Control) -> Control:
	c.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	return c

static func icon(tex: Texture2D, px := 36, tip := "") -> TextureRect:
	var t := TextureRect.new()
	t.texture = tex
	t.custom_minimum_size = Vector2(px, px)
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	t.tooltip_text = tip
	t.mouse_filter = Control.MOUSE_FILTER_PASS if tip != "" else Control.MOUSE_FILTER_IGNORE
	return t

# an icon and a value side by side (crowns, lives, stats)
static func chip(tex: Texture2D, text: String, variation := "", px := 30, tip := "") -> HBoxContainer:
	var h := hbox(6, [icon(tex, px), label(text, variation)])
	h.tooltip_text = tip
	h.mouse_filter = Control.MOUSE_FILTER_PASS if tip != "" else Control.MOUSE_FILTER_IGNORE
	return h

# a screen's title on a cloth ribbon, with a line under it
static func ribbon(title: String, sub := "", colour := "red") -> Control:
	var v := vbox(2)
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	var holder := CenterContainer.new()
	var r := TextureRect.new()
	r.texture = Theme_.tex("ribbon_%s.png" % colour)
	r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	r.stretch_mode = TextureRect.STRETCH_SCALE
	r.custom_minimum_size = Vector2(760, 112)
	var t := label(title, "Heading", false, HORIZONTAL_ALIGNMENT_CENTER)
	t.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	full(t)
	t.offset_top = -4
	r.add_child(t)
	holder.add_child(r)
	v.add_child(holder)
	if sub != "":
		var s := label(sub, "Sub", true, HORIZONTAL_ALIGNMENT_CENTER)
		s.custom_minimum_size.x = 860
		var c2 := CenterContainer.new(); c2.add_child(panel("Shade", s))
		c2.mouse_filter = Control.MOUSE_FILTER_IGNORE
		v.add_child(c2)
	v.name = "Ribbon"
	return v

# ---------- badges for a building ----------
static func badges(def: Dictionary, px := 34, foot := false) -> HBoxContainer:
	var h := hbox(4)
	h.mouse_filter = Control.MOUSE_FILTER_PASS
	h.add_child(icon(Icons.faction(def.faction, px * 2), px, def.faction + " faction"))
	h.add_child(icon(Icons.element(def.element, px * 2), px, def.element + " element"))
	h.add_child(icon(Icons.brass(def.kind, px * 2), px, CT.KIND_TIP.get(def.kind, def.kind)))
	if def.get("unit") != null:
		h.add_child(icon(Icons.brass(def.unit.kind, px * 2), px, CT.ROLE_TIP.get(def.unit.kind, def.unit.kind)))
	h.add_child(icon(Icons.rarity(def.rarity, px * 2), px, def.rarity + " rarity"))
	if foot:
		var f := label("%d×%d" % [int(def.w), int(def.h)], "InkBold")
		f.tooltip_text = "Takes %d×%d tiles" % [int(def.w), int(def.h)]
		f.mouse_filter = Control.MOUSE_FILTER_PASS
		h.add_child(f)
	return h

static func armor_glyph(at: String) -> String:
	return "ArmorLight" if at == "Light" else at

# ---------- the stat sheet (inspector, hover, pool list): docs/cards.md ----------
# o: {title (extra line under the name), path, extra (BBCode added at the end), picture (Texture2D), head (head start)}
static func sheet(def: Dictionary, o := {}) -> VBoxContainer:
	GD.ensure()
	var v := vbox(8)
	v.mouse_filter = Control.MOUSE_FILTER_PASS
	var top := hbox(14)
	if o.get("picture") != null:
		var p := icon(o.picture, 150)
		p.custom_minimum_size = Vector2(170, 148)
		top.add_child(p)
	var tv := vbox(6)
	tv.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var nm := label(def.name, "InkHeading", true)
	tv.add_child(nm)
	if str(o.get("title", "")) != "":
		tv.add_child(rich(o.title, "InkRich"))
	tv.add_child(badges(def, 36, true))
	top.add_child(tv)
	v.add_child(top)
	var bb := CT.ability_bb(def)
	if def.kind == "aura":
		bb += "\n[color=#6b5638]Touching spawners also deal +%s damage (+%s per level).[/color]" % [CT.pct(GD.CFG.supportDmg), CT.pct(GD.CFG.supportStep)]
	v.add_child(rich(bb, "InkRich"))
	if def.get("unit") != null:
		var u: Dictionary = def.unit
		var row := hbox(10)
		row.mouse_filter = Control.MOUSE_FILTER_PASS
		var nlab := "%d× %s" % [int(u.n), u.name]
		row.add_child(chip(Icons.glyph("count", Pal.INK, 48), nlab, "InkBold", 26, "%d %s%s each round" % [int(u.n), u.name, "s" if int(u.n) > 1 else ""]))
		row.add_child(icon(Icons.brass(u.dt, 64), 32, CT.dmg_tip(u.dt)))
		row.add_child(icon(Icons.brass(armor_glyph(u.at), 64), 32, CT.arm_tip(u.at)))
		v.add_child(row)
		var st := hbox(16)
		st.mouse_filter = Control.MOUSE_FILTER_PASS
		st.add_child(chip(Icons.glyph("hp", Color("#a8382b"), 48), CT.num(u.hp), "Ink", 24, "Health"))
		st.add_child(chip(Icons.glyph("dmg", Pal.INK, 48), "%s/%ss" % [CT.num(u.dmg), CT.num(u.ivl)], "Ink", 24, "Damage per attack, every %s seconds" % CT.num(u.ivl)))
		st.add_child(chip(Icons.glyph("range", Pal.INK, 48), CT.num(u.rng), "Ink", 24, "Range"))
		st.add_child(chip(Icons.glyph("speed", Pal.INK, 48), CT.num(u.spd), "Ink", 24, "Speed"))
		v.add_child(st)
	var pr := hbox(8)
	pr.mouse_filter = Control.MOUSE_FILTER_PASS
	pr.add_child(icon(Icons.element(def.element, 64), 30, CT.partner_who(def)))
	var pt := rich("[b]Partner[/b]  " + CT.partner_line(def), "InkRich")
	pt.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	pt.tooltip_text = CT.partner_who(def)
	pr.add_child(pt)
	v.add_child(pr)
	var paths := CT.path_lines(def)
	if not paths.is_empty():
		var ph := label("Upgrade paths: pick one at level %d in battle" % int(GD.CFG.pathLevel), "InkSmall", true)
		v.add_child(ph)
		for p in paths:
			v.add_child(rich("[color=#8a5a14][b]%s[/b][/color]  [b]%s:[/b] %s%s" % [p[0], p[1], p[2], (" [color=#6b5638]Grows with each level after %d.[/color]" % int(GD.CFG.pathLevel)) if p[3] else ""], "InkRich"))
	if str(o.get("extra", "")) != "":
		v.add_child(rich(o.extra, "InkRich"))
	return v

# ---------- confirm-by-second-press buttons (selling, replacing a saved run; src/run-ui.js twoTap) ----------
static func two_tap(b: Button, label_again: String, fn: Callable, secs := 6.0) -> void:
	var first := b.text
	var armed := [false]
	b.pressed.connect(func():
		if armed[0]:
			armed[0] = false
			b.text = first
			fn.call()
			return
		armed[0] = true
		b.text = label_again
		await b.get_tree().create_timer(secs).timeout
		if is_instance_valid(b) and armed[0]:
			armed[0] = false
			b.text = first)
