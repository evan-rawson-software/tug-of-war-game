# The game's shared colours and type (oak wood, parchment, brass, dark stone). Screens read these instead of writing colours of their own, so the whole
# game keeps one look. Add new entries rather than renaming old ones: other screens use them.
extends RefCounted

const LINE := Color("#5B5360")
const GOLD := Color("#D9A441")
const GOLD_LIGHT := Color("#F0CF85")
const TEXT := Color("#EDE6D6")
const MUTE := Color("#A9A294")
const WOOD := Color("#3e2c20")
const STONE := Color("#4d4655")

# Display type (titles, names) and body type: Cinzel and Alegreya Sans (both SIL Open Font License).
# The files live in godot/ui/fonts/ once added; until then Godot's default font is used.
const FONT_DISPLAY_PATH := "res://godot/ui/fonts/Cinzel.ttf"
const FONT_BODY_PATH := "res://godot/ui/fonts/AlegreyaSans-Regular.ttf"

# ---- added for the game shell and run screens (godot/ui/) ----
const FONT_BODY_BOLD_PATH := "res://godot/ui/fonts/AlegreyaSans-Bold.ttf"
const FONT_BODY_MEDIUM_PATH := "res://godot/ui/fonts/AlegreyaSans-Medium.ttf"
# faction, element and rarity colours of the cards and banners
const FCOL := {"Humans": Color("#3F6FB5"), "Dwarves": Color("#A8742A"), "Elves": Color("#2E8B57"), "Orcs": Color("#8A4B2A"), "Undead": Color("#6B5B95"), "Demons": Color("#A12F3B"), "Beastkin": Color("#8A9430"), "Automata": Color("#2F8A8F"),
	"Dragonkin": Color("#C9A21A"), "Tidefolk": Color("#2E9FC4"), "Corsairs": Color("#7A7068"), "Sporekin": Color("#B8437F")}
const ECOL := {"Fire": Color("#F28A3C"), "Frost": Color("#9FD8F5"), "Storm": Color("#D9C8FF"), "Earth": Color("#C9A66B"), "Shadow": Color("#B9A4E6"), "Light": Color("#F2E3A0"), "Aether": Color("#8DF5D0")}
const RCOL := {"Bronze": Color("#c0804a"), "Silver": Color("#c9cdd6"), "Gold": Color("#e8b84f"), "Unique": Color("#e0ac4a")}
# the painted surfaces of the interface
const BRASS := Color("#b8913f")
const INK := Color("#3a2a1c")        # text on parchment
const INK_RED := Color("#7a2a12")
const INK_MUTE := Color("#6b5638")
const GOOD := Color("#7fc98a")
const BAD := Color("#e0705a")
# team colours (docs/accessibility.md): standard and colourblind-safe, [your side, the enemy]
const TEAM_STANDARD := {"you": Color("#4F7FE0"), "foe": Color("#D9552E"), "cloth": [{"main": "#3d6fd6", "trim": "#263f7d"}, {"main": "#cc4538", "trim": "#7c2a22"}]}
const TEAM_SAFE := {"you": Color("#3A8DDE"), "foe": Color("#E69F00"), "cloth": [{"main": "#2f7fd8", "trim": "#18467e"}, {"main": "#e39400", "trim": "#7d5200"}]}
