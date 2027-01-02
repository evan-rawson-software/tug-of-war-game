# What the screens say and show about a hero building (Sim.isHero): a star on its card, the word "Hero", and in place of the two upgrade
# paths the five abilities its one unit learns, one at each level.
extends RefCounted

const GD := preload("res://godot/sim/game_data.gd")
const Sim := preload("res://godot/sim/sim.gd")
const Icons := preload("res://godot/ui/core/icons.gd")
const Pal := preload("res://godot/ui/theme/palette.gd")
const Theme_ := preload("res://godot/ui/theme/ui_theme.gd")
const COL := Color("#ffd98a")
const LATER := 0.75          # how strong the writing of an ability still to come is

static func is_one(def) -> bool:
	return def != null and Sim.isHero(def)

# ---------- the mark ----------
# a gold star in a laurel, on blue: a unique's crown is on red (uniques.gd)
static func star(px := 64) -> Texture2D:
	var leaves := ""
	for side: float in [-1.0, 1.0]:
		for i in 5:
			var a := deg_to_rad(158.0 - i * 28.0)
			var x := 16.0 + side * sin(a) * 10.1; var y := 16.0 - cos(a) * 10.1
			leaves += "<ellipse cx=\"%.2f\" cy=\"%.2f\" rx=\"1.35\" ry=\"2.9\" transform=\"rotate(%.1f %.2f %.2f)\"/>" % [x, y, side * (rad_to_deg(a) + 62.0), x, y]
	var points := []
	for i in 10:
		var r := 6.6 if i % 2 == 0 else 2.9
		points.append("%.2f,%.2f" % [16.0 + sin(i * PI / 5) * r, 16.2 - cos(i * PI / 5) * r])
	return Icons.from_svg("star_hero", "<svg viewBox=\"0 0 32 32\"><circle cx=\"16\" cy=\"16.8\" r=\"15\" fill=\"#000\" opacity=\".45\"/><circle cx=\"16\" cy=\"16\" r=\"15\" fill=\"#1a120c\"/><circle cx=\"16\" cy=\"16\" r=\"13.4\" fill=\"#1f3f7a\" stroke=\"#ffd98a\" stroke-width=\"1.4\"/><g fill=\"#e0ac45\">%s</g><polygon points=\"%s\" fill=\"#ffe9b0\"/></svg>" % [leaves, " ".join(points)], px)

static func on(card: Control, px: int) -> void:
	var t := TextureRect.new()
	t.name = "HeroStar"
	t.texture = star(128)
	t.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.size = Vector2.ONE * px
	t.position = Vector2(-0.24, -0.3) * px
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	card.add_child(t)

# "Hero" on a dark tag, beside RollMark.tag()
static func tag(px := 20) -> PanelContainer:
	var p := _pill("Hero", px, Color(0.09, 0.06, 0.05), COL)
	p.name = "HeroWord"
	p.tooltip_text = WHAT; p.mouse_filter = Control.MOUSE_FILTER_PASS
	return p
const WHAT := "Always one unit. Levels up as enemies die nearby. Extra spawns give +50% health and damage instead. If it dies, it comes back next round."      # what a hero is, on its sheet where there is room

static func _pill(text: String, px: int, back: Color, ink: Color) -> PanelContainer:
	var l := Label.new()
	l.text = text
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	l.add_theme_font_override("font", Theme_.font("body_bold"))
	l.add_theme_font_size_override("font_size", px)
	l.add_theme_color_override("font_color", ink)
	var box := StyleBoxFlat.new()
	box.bg_color = back
	box.set_corner_radius_all(int(px * 0.35))
	box.content_margin_left = px * 0.45; box.content_margin_right = px * 0.45
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", box)
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	p.size_flags_vertical = Control.SIZE_SHRINK_CENTER; p.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	p.add_child(l)
	return p

# ---------- the abilities on a sheet ----------
# a row for each: the level it comes at, its name and what it does. Those still to come are paler, their level in an empty frame
static func rows(def: Dictionary, level := 1, sep := 7) -> VBoxContainer:
	var v := VBoxContainer.new()
	v.name = "Abilities"
	v.mouse_filter = Control.MOUSE_FILTER_PASS
	v.add_theme_constant_override("separation", sep)
	var px := Theme_.least(19)
	var wide: float = range(def.abilities.size()).map(func(i): return Theme_.font("body_bold").get_string_size("Lv %d" % (i + 1), HORIZONTAL_ALIGNMENT_LEFT, -1, px).x).max() + px * 0.9 + 1
	for i in def.abilities.size():
		var knows: bool = i < level
		var h := HBoxContainer.new()
		h.name = "Ability%d" % (i + 1)
		h.mouse_filter = Control.MOUSE_FILTER_PASS
		h.add_theme_constant_override("separation", 9)
		var b := _pill("Lv %d" % (i + 1), px, Color("#4a2a0c") if knows else Color.TRANSPARENT, COL if knows else Color(Pal.INK, LATER))
		b.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
		b.custom_minimum_size.x = ceilf(wide)   # so that the names stand under each other
		if not knows:
			var box: StyleBoxFlat = b.get_theme_stylebox("panel")
			box.border_color = Color(Pal.INK_MUTE, 0.6); box.set_border_width_all(1)
		h.add_child(b)
		var t := RichTextLabel.new()
		t.bbcode_enabled = true; t.fit_content = true; t.scroll_active = false
		t.theme_type_variation = "InkRich"
		t.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		t.mouse_filter = Control.MOUSE_FILTER_IGNORE
		t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		t.text = "[b]%s:[/b] %s" % [def.abilities[i].name, def.abilities[i].text]
		if not knows: t.add_theme_color_override("default_color", Color(Pal.INK, LATER))
		h.add_child(t)
		v.add_child(h)
	return v

# ---------- in battle ----------
# the ability a hero building learns at this level, {} for none
static func at(def: Dictionary, level: int) -> Dictionary:
	return def.abilities[level - 1] if is_one(def) and level <= def.abilities.size() else {}

# all that its unit can have learnt by this level, as traits: the chips name those themselves
static func gives(def: Dictionary, level: int) -> Dictionary:
	var out := {}
	if is_one(def): for a in Sim.known(def, level): out.merge(a.gives, true)
	return out

# "Lv 3 Unshakable: Can't be stunned, frozen or slowed.", a line for each still to come after this level; brief: the names alone
static func later_bb(def: Dictionary, level: int, brief := false) -> String:
	return "\n".join(range(level, def.abilities.size()).map(func(i): return ("[color=#f0cf85]Lv %d [b]%s[/b][/color]" if brief else "[color=#f0cf85]Lv %d [b]%s:[/b][/color] %s") % ([i + 1, def.abilities[i].name] + ([] if brief else [def.abilities[i].text]))))

# the word on the battle's dark panels
static func word_bb(def: Dictionary) -> String: return "[b][color=#%s]Hero[/color][/b]   " % COL.to_html(false) if is_one(def) else ""
