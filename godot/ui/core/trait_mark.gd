# The special a building can be found with (RUN.TRAITS: Thorns, Shielded, Volatile, Freezing, Vampiric), at a glance: a
# six-sided badge with a dark glyph on the trait's own colour, and its word. Factions and elements are round, damage types square and
# armor a shield, so the shape alone says "trait"; the glyph tells the five apart without colour.
#   TraitMark.icon(id, px)      the badge as a texture        TraitMark.colour(id)   its colour
#   TraitMark.badge(id, px)     the badge as a control, with its tooltip
#   TraitMark.tag(id, px)       the word on a dark tag, beside RollMark.tag()
#   TraitMark.line_bb(id)       "Thorns: Melee attackers take 40% of their damage back."
extends RefCounted

const Icons := preload("res://godot/ui/core/icons.gd")
const Run := preload("res://godot/run/run.gd")

# apart from the roll colours (roll_mark.gd COLS: red, grey, white, green, blue, orange, pink) and from each other
const COLS := {"thorns": Color("#bccb3c"), "shielded": Color("#b3a4ff"), "volatile": Color("#ffd42a"), "freezing": Color("#84ecff"), "vampiric": Color("#e8618f")}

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
}

static func colour(id: String) -> Color: return COLS.get(id, Color.WHITE)
static func word(id: String) -> String: return str(Run.TRAIT(id).name) if Run.TRAIT(id) else ""
static func text(id: String) -> String: return str(Run.TRAIT(id).text) if Run.TRAIT(id) else ""
# "Thorns: Melee attackers take 40% of their damage back.", for tooltips and screen readers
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
