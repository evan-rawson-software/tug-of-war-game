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
