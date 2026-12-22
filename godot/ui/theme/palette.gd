# The game's shared colours and type, taken from the browser demo (src/index.html :root and its painted surfaces:
# oak wood, parchment, brass, dark stone). Screens read these instead of writing colours of their own, so the whole
# game keeps one look. Add new entries rather than renaming old ones: other screens use them.
extends RefCounted

const BG := Color("#14121A")
const PANEL := Color("#1C1A21")
const PANEL2 := Color("#26232C")
const LINE := Color("#5B5360")
const SOFT := Color("#2E2B35")
const GOLD := Color("#D9A441")
const GOLD_LIGHT := Color("#F0CF85")
const TEXT := Color("#EDE6D6")
const MUTE := Color("#A9A294")
const YOU := Color("#4F7FE0")
const FOE := Color("#D9552E")
const WOOD := Color("#3e2c20")
const PARCH := Color("#e2cfa3")
const STONE := Color("#4d4655")
const GRASS := Color("#6f9e45")
const RARITY := {"Bronze": Color("#D29A63"), "Silver": Color("#C9CDD6"), "Gold": Color("#D9A441")}

# Display type (titles, names) and body type, as in the demo: Cinzel and Alegreya Sans (both SIL Open Font License).
# The files live in godot/ui/fonts/ once added; until then Godot's default font is used.
const FONT_DISPLAY_PATH := "res://godot/ui/fonts/Cinzel.ttf"
const FONT_BODY_PATH := "res://godot/ui/fonts/AlegreyaSans-Regular.ttf"

# ---- added for the game shell and run screens (godot/ui/) ----
const FONT_BODY_BOLD_PATH := "res://godot/ui/fonts/AlegreyaSans-Bold.ttf"
const FONT_BODY_MEDIUM_PATH := "res://godot/ui/fonts/AlegreyaSans-Medium.ttf"
# faction, element and rarity colours of the cards and banners (src/cards.js, src/screens3d.js)
const FCOL := {"Humans": Color("#3F6FB5"), "Dwarves": Color("#A8742A"), "Elves": Color("#2E8B57"), "Orcs": Color("#8A4B2A"), "Undead": Color("#6B5B95"), "Demons": Color("#A12F3B"), "Beastkin": Color("#8A9430"), "Automata": Color("#2F8A8F")}
const ECOL := {"Fire": Color("#F28A3C"), "Frost": Color("#9FD8F5"), "Storm": Color("#D9C8FF"), "Earth": Color("#C9A66B"), "Shadow": Color("#B9A4E6"), "Light": Color("#F2E3A0")}
const RCOL := {"Bronze": Color("#c0804a"), "Silver": Color("#c9cdd6"), "Gold": Color("#e8b84f")}
# the painted surfaces of the interface
const OAK := Color("#3b2a1f")
const OAK_DARK := Color("#201a17")
const BRASS := Color("#b8913f")
const BRASS_DARK := Color("#8c6a2c")
const INK := Color("#3a2a1c")        # text on parchment
const INK_RED := Color("#7a2a12")
const INK_MUTE := Color("#6b5638")
const HEART := Color("#C8443A")
const TEAL := Color("#4fb3b8")       # Echo battles (the map's teal rings)
const GOOD := Color("#7fc98a")
const BAD := Color("#e0705a")
# team colours (docs/accessibility.md): standard and colourblind-safe, [your side, the enemy]
const TEAM_STANDARD := {"you": Color("#4F7FE0"), "foe": Color("#D9552E"), "cloth": [{"main": "#3d6fd6", "trim": "#263f7d"}, {"main": "#cc4538", "trim": "#7c2a22"}]}
const TEAM_SAFE := {"you": Color("#3A8DDE"), "foe": Color("#E69F00"), "cloth": [{"main": "#2f7fd8", "trim": "#18467e"}, {"main": "#e39400", "trim": "#7d5200"}]}
