# Co-op: each player's colour, the only place that says it (Evan, 2026-12-28: "In coop, units and buildings should be color coded by player, not just
# all blue"). Everyone sees the same colour for the same person, whatever their settings: with the Colourblind-safe team colours too, since these four are
# told from each other and from the enemy's red and orange with every common kind of colour blindness (docs/accessibility.md, "Players' colours"). Blue is
# no player's: it marks what the team shares, the tower and the army bar.
#   cloth  what their units and buildings wear, with its shade and shadow (ink.gd TEAMS has the two sides' own); the first is also their rings,
#          frames, base line and marks on the minimap
#   text   their name on dark ground
# Whatever is painted in a side's colour takes a number for whose it is: 0 your side's blue, 1 the enemy's, 2 and up a co-op player's (of()).
extends RefCounted

const COLOURS := [
	{"name": "Yellow", "cloth": ["#fff04f", "#b98f1c", "#4d3410"], "text": "#fff29a"},
	{"name": "Teal", "cloth": ["#17b890", "#0b6e63", "#073238"], "text": "#5fe6c4"},
	{"name": "Violet", "cloth": ["#7a2be0", "#46148f", "#210a4a"], "text": "#c39bff"},
	{"name": "Pink", "cloth": ["#ffb2ee", "#b765ae", "#4f2350"], "text": "#ffc9f3"},
]
const FIRST := 2      # the first player's number among the sides

static func hex(p: int) -> String: return COLOURS[p % 4].cloth[0]
static func color(p: int) -> Color: return Color(hex(p))
static func text(p: int) -> Color: return Color(COLOURS[p % 4].text)

# player p's number among the sides, in a battle of this many players
static func of(p: int, players: int) -> int: return FIRST + p if players > 1 else 0
static func cloth(side: int) -> Array: return COLOURS[(side - FIRST) % 4].cloth
static func of_hex(h: String) -> int:
	for p in COLOURS.size(): if COLOURS[p].cloth[0] == h: return FIRST + p
	return -1
