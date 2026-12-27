# The special a building can be found with (RUN.TRAITS: Thorns, Shielded, Volatile, Freezing, Vampiric, Splitting), at a glance: a
# six-sided badge with a dark glyph on the trait's own colour, and its word. Factions and elements are round, damage types square and
# armor a shield, so the shape alone says "trait"; the glyph tells the six apart without colour.
#   TraitMark.icon(id, px)      the badge as a texture        TraitMark.colour(id)   its colour
#   TraitMark.badge(id, px)     the badge as a control, with its tooltip
#   TraitMark.tag(id, px)       the word on a dark tag, beside RollMark.tag()
#   TraitMark.on(pic, def, px)  the badge in the top left corner of a building's picture (nothing without a trait)
#   TraitMark.line(id)          its icon and "Thorns: Melee attackers take 50% of their damage back.", for a sheet; line_bb() for the battle's rich text
extends RefCounted

const Icons := preload("res://godot/ui/core/icons.gd")
const Run := preload("res://godot/run/run.gd")
const Theme_ := preload("res://godot/ui/theme/ui_theme.gd")

# apart from the roll colours (roll_mark.gd COLS: red, grey, white, green, blue, orange, pink) and from each other
const COLS := {"thorns": Color("#bccb3c"), "shielded": Color("#b3a4ff"), "volatile": Color("#ffd42a"), "freezing": Color("#84ecff"), "vampiric": Color("#e8618f"), "splitting": Color("#3ddcb0")}

# drawn on a 24 grid in one dark ink: L strokes, F filled
const GLYPH := {
	# a bramble: a bent stem with four thorns
	"thorns": {"L": "M5 20.500C10.500 18.500 6.500 11.500 12 10.500S16 6 19 3.500", "F": "M8.600 17.600L1.800 13.400 8.800 12.400zM8.800 16.400L16.800 19.400 10.600 11zM10.800 11L6.800 3.600 15 9.700zM13.800 9.800L22.400 13 17 5.200z"},
	# a shield, one half filled
	"shielded": {"L": "M12 2.800l8 2.800v6c0 5-3.500 8.300-8 10-4.500-1.700-8-5-8-10v-6z", "F": "M12 2.800l8 2.800v6c0 5-3.500 8.300-8 10z"},
	# a blast: long and short jagged points
	"volatile": {"L": "", "F": "M11 .5l1.800 6.300L18.500 3l-1.700 5.600 6.700-.6-5.300 4 4.800 4.200-6-.4 1.300 6.200-4.900-3.700L11.200 23.500l-1.900-5.400-5.300 2.700 2-5.600L.5 14.500l5-3.200L1.800 6l6 1.500z"},
	# a snowflake, its arms branched (the Frost element's is six bare lines)
	"freezing": {"L": "M12 2.500v19M3.800 7.250l16.400 9.500M3.800 16.750l16.400-9.500M9 3.800l3 3 3-3M9 20.200l3-3 3 3M3.400 11.200l4.100-1.100-1.100-4.100M20.600 12.800l-4.100 1.100 1.100 4.100M3.400 12.800l4.100 1.100-1.100 4.100M20.600 11.200l-4.100-1.100 1.100-4.100", "F": ""},
	# two fangs under a lip
	"vampiric": {"L": "M2.500 5.500C6 8 18 8 21.500 5.500", "F": "M4 6.500L7.300 20.500 11.200 7.500zM20 6.500L16.700 20.500 12.800 7.500z"},
	# a ball in two halves, along the crack its units wear (unit_traits.gd)
	"splitting": {"L": "", "F": "M10.200 4A8.300 8.300 0 1 0 10.200 20L7.500 15.500 11 12 7.500 8.500zM13.800 4A8.300 8.300 0 1 1 13.800 20L11.600 16.500 15 12 11.600 7.500z"},
}

static func colour(id: String) -> Color: return COLS.get(id, Color.WHITE)
static func word(id: String) -> String: return str(Run.TRAIT(id).name) if Run.TRAIT(id) else ""
static func text(id: String) -> String: return str(Run.TRAIT(id).text) if Run.TRAIT(id) else ""
# "Thorns: Melee attackers take 50% of their damage back.", for tooltips and screen readers
static func tip(id: String) -> String: return "%s: %s" % [word(id), text(id)]

static func icon(id: String, px := 64) -> Texture2D:
	var g: Dictionary = GLYPH.get(id, {"L": "", "F": ""})
	var hex := "M16 2.200L28 9v14L16 29.800 4 23V9z"
	var ink := "#1a120c"
	var svg := "<svg viewBox=\"0 0 32 32\"><path d=\"%s\" fill=\"%s\" stroke=\"%s\" stroke-width=\"4\" stroke-linejoin=\"round\"/>" % [hex, ink, ink]
	svg += "<path d=\"%s\" fill=\"#%s\" stroke=\"#%s\" stroke-width=\"1.400\" stroke-linejoin=\"round\"/>" % [hex, colour(id).to_html(false), colour(id).lightened(0.45).to_html(false)]
	svg += "<g transform=\"translate(5.200 5.200) scale(.9)\">"
	if g.L != "": svg += "<path d=\"%s\" fill=\"none\" stroke=\"%s\" stroke-width=\"2.600\" stroke-linecap=\"round\" stroke-linejoin=\"round\"/>" % [g.L, ink]
	if g.F != "": svg += "<path d=\"%s\" fill=\"%s\" fill-rule=\"evenodd\"/>" % [g.F, ink]
	return Icons.from_svg("trait/" + id, svg + "</g></svg>", px)

# a building definition's trait, "" for none
static func of(def) -> String: return str(def.get("trait", "")) if def != null else ""

static func badge(id: String, px := 32) -> TextureRect:
	var t := TextureRect.new()
	t.name = "TraitBadge"
	t.texture = icon(id, px * 2)
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE   # first, or the texture's own size would be its least
	t.custom_minimum_size = Vector2(px, px)
	t.size = Vector2(px, px)
	t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	t.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	t.tooltip_text = tip(id)
	t.accessibility_name = word(id)
	t.mouse_filter = Control.MOUSE_FILTER_PASS
	return t

static func on(pic: Control, def, px: int) -> void:
	if of(def) == "": return
	var b := badge(of(def), px)
	b.position = Vector2.ONE * -roundf(px * 0.12)   # a little over the roll's frame
	pic.add_child(b)

# its colour is light, so it is written on the same dark tag as the roll's word
static func tag(id: String, px := 20) -> PanelContainer:
	var l := Label.new()
	l.text = word(id)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	l.add_theme_font_override("font", Theme_.font("body_bold"))
	l.add_theme_font_size_override("font_size", px)
	l.add_theme_color_override("font_color", colour(id))
	var box := StyleBoxFlat.new()
	box.bg_color = Color(0.09, 0.06, 0.05)
	box.set_corner_radius_all(int(px * 0.35))
	box.content_margin_left = px * 0.45; box.content_margin_right = px * 0.45
	var p := PanelContainer.new()
	p.name = "TraitWord"
	p.add_theme_stylebox_override("panel", box)
	p.tooltip_text = tip(id)
	p.mouse_filter = Control.MOUSE_FILTER_PASS
	p.size_flags_vertical = Control.SIZE_SHRINK_CENTER; p.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	p.add_child(l)
	return p

# the one line on a sheet
static func line(id: String) -> HBoxContainer:
	var h := HBoxContainer.new()
	h.name = "TraitLine"
	h.add_theme_constant_override("separation", 6)
	h.mouse_filter = Control.MOUSE_FILTER_PASS
	var b := badge(id, 26)   # the longest line just fits a reward's sheet beside it
	b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	h.add_child(b)
	var r := RichTextLabel.new()
	r.bbcode_enabled = true; r.fit_content = true; r.scroll_active = false
	r.theme_type_variation = "InkRich"
	r.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	r.mouse_filter = Control.MOUSE_FILTER_PASS
	r.size_flags_horizontal = Control.SIZE_EXPAND_FILL; r.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	r.text = "[b]%s:[/b] %s" % [word(id), text(id)]
	h.add_child(r)
	return h

# ---------- in the battle's rich text (dark panels) ----------
# a RichTextLabel finds a picture by its path, so the drawn one is given one (as icons.gd footprint_bb). size: in pixels
static func img(id: String, size: int) -> String:
	var t := icon(id, 64)
	if t.resource_path == "": t.take_over_path("res://drawn/trait_%s.tex" % id)
	return "[img=%dx%d]%s[/img]" % [size, size, t.resource_path]

static func word_bb(id: String) -> String: return "[b][color=#%s]%s[/color][/b]" % [colour(id).to_html(false), word(id)]
static func line_bb(id: String, size: int, traits := {}) -> String:
	return "%s [b][color=#%s]%s:[/color][/b] %s" % [img(id, size), colour(id).to_html(false), word(id), text_now(id, traits)]

# several on one line, each with its text as a tooltip (in quotes: an apostrophe in a bare hint shows the whole tag as text)
static func names_bb(ids: Array, size: int) -> String:
	return "   ".join(ids.map(func(id): return "[hint=\"%s\"]%s %s[/hint]" % [tip(id), img(id, size), word_bb(id)]))

# its text with the numbers a unit has now: a shield and a blast grow with the level, and the card's are those at level 1
static func text_now(id: String, traits: Dictionary) -> String:
	var base = null
	for t in Run.TRAITS(): if t.id == id: base = t.gives[id]
	var has = traits.get(id)
	if id not in ["shielded", "volatile"] or has == null: return text(id)
	var a := int(base if id == "shielded" else base.dmg); var b := roundi(has if id == "shielded" else has.dmg)
	return text(id).replace(" %d " % a, " %d " % b).trim_suffix(" Grows with level.")
