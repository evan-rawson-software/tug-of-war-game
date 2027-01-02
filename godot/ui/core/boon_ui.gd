# An Endless run's boons on screen (RUN.BOONS; run.gd "boons"): the number of them you own on their picture, what they add up to, and the
# sheet of one on offer. They stack without limit, so every screen shows one picture for each kind with its count on it.
extends RefCounted

const Kit := preload("res://godot/ui/core/kit.gd")
const CT := preload("res://godot/ui/core/card_text.gd")
const Icons := preload("res://godot/ui/core/icons.gd")
const Pal := preload("res://godot/ui/theme/palette.gd")
const Theme_ := preload("res://godot/ui/theme/ui_theme.gd")
const Run := preload("res://godot/run/run.gd")
const WareFrame := preload("res://godot/ui/core/ware_frame.gd")

const COL := WareFrame.BOONS   # its card's colour, and its gem's in the 3D scenes

static func have(run: Dictionary, id: String) -> int:
	return int(run.get("boons", {}).get(id, 0)) if run.get("boons") != null else 0

# the run's boons in the game's own order, whatever order they came in
static func owned(run: Dictionary) -> Array:
	return Run.BOONS().map(func(b): return b.id).filter(func(id): return have(run, id) > 0)

# its line with the number for n of them: "All your units: +30% health."
static func text(id: String, n := 1) -> String:
	var t: String = Run.BOON(id).text
	var at := t.find("+") + 1
	var end := at
	while t[end].is_valid_int(): end += 1
	return t.left(at) + CT.whole(int(t.substr(at, end - at)) * n) + t.substr(end)

# that number alone: "+30%"
static func sum(id: String, n: int) -> String:
	var t := text(id, n)
	return t.substr(t.find("+")).get_slice(" ", 0)

# how many you own, on the lower right corner of a picture of it (inside: never past the picture's room, which a narrow card cuts off)
static func count(at: Control, n: int, px := 18, inside := false) -> void:
	if n < 1: return
	var l := Kit.label("×%d" % n, "InkBold")
	l.name = "Count"
	l.add_theme_font_size_override("font_size", Theme_.least(px))
	l.add_theme_color_override("font_color", Pal.GOLD_LIGHT)
	var pill := StyleBoxFlat.new()
	pill.bg_color = Color("#1c1420"); pill.border_color = Color("#b8913f")
	pill.set_border_width_all(1); pill.set_corner_radius_all(7)
	pill.content_margin_left = 5; pill.content_margin_right = 5
	l.add_theme_stylebox_override("normal", pill)
	l.grow_horizontal = Control.GROW_DIRECTION_BOTH; l.grow_vertical = Control.GROW_DIRECTION_BEGIN
	at.add_child(l)
	var place := func():   # the picture is as wide as it is high, in the middle of its room
		l.position = Vector2(at.size.x / 2 + minf(at.size.x, at.size.y) * 0.48, at.size.y) - l.size * Vector2(0.5, 0.85)
		if inside: l.position.x = minf(l.position.x, at.size.x - l.size.x)
	at.resized.connect(place); l.resized.connect(place)

# a card on a shelf (shelf.gd)
static func card(run: Dictionary, id: String) -> Dictionary:
	return {"name": Run.BOON(id).name, "icon": Icons.boon(id, 192), "ware": "boon_" + id, "count": have(run, id),
		"detail": sheet.bind(run, id)}

# what its picture stands in on a sheet (Kit.rule_sheet)
static func niche(id: String) -> Callable: return func(px: Vector2): return WareFrame.niche("boon_" + id, px)

# the chosen one's sheet: what one does, and what one more makes of those you own
static func sheet(run: Dictionary, id: String) -> Control:
	var v := Kit.rule_sheet(Icons.boon(id, 192), Run.BOON(id).name, text(id), run.get("coop") != null, niche(id), WareFrame.head("boon_"))
	var n := have(run, id)
	if n > 0:
		var l := Kit.label("Total: %s → %s" % [sum(id, n), sum(id, n + 1)], "InkBold", true, HORIZONTAL_ALIGNMENT_CENTER)
		l.name = "Total"
		l.add_theme_font_size_override("font_size", 30)
		v.add_child(l)
	return v
