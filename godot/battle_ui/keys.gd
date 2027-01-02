# The battle screen's keys, in one place: battle_screen.gd acts on them, the buttons and Settings > Controls show them.
# All are physical positions (as on a US keyboard), so WASD is the same four keys on every layout and no command shares
# a key with it; label() gives the letter printed on the player's own keyboard there.
extends RefCounted

const KEY := {
	"Upgrade": KEY_U, "PathA": KEY_Z, "PathB": KEY_C, "Sell": KEY_DELETE, "PickUp": KEY_M, "GoldMine": KEY_G, "TowerUpgrade": KEY_T, "TowerElement": KEY_V, "Tame": KEY_K, "Road": KEY_L, "Land": KEY_Y, "LastRound": KEY_N,
	"Turn": KEY_R, "StartRound": KEY_F, "PrevCard": KEY_Q, "NextCard": KEY_E, "Cancel": KEY_ESCAPE,
	"Speed": KEY_T, "Target": KEY_F, "NextUnit": KEY_X, "Base": KEY_H, "Fight": KEY_SPACE, "Partner": KEY_P, "TeamDeck": KEY_I, "ResetView": KEY_HOME, "ViewLeft": KEY_BRACKETLEFT, "ViewRight": KEY_BRACKETRIGHT,
}
const SHORT := {KEY_DELETE: "Del", KEY_ESCAPE: "Esc", KEY_SPACE: "Space", KEY_HOME: "Home", KEY_BRACKETLEFT: "[", KEY_BRACKETRIGHT: "]"}
# the build phase's command-card keys: pressing one presses that button
const COMMANDS := {KEY_U: "Upgrade", KEY_Z: "PathA", KEY_C: "PathB", KEY_DELETE: "Sell", KEY_BACKSPACE: "Sell", KEY_M: "PickUp", KEY_G: "GoldMine", KEY_T: "TowerUpgrade", KEY_V: "TowerElement", KEY_K: "Tame", KEY_L: "Road", KEY_Y: "Land", KEY_N: "LastRound"}
const ARROWS := {KEY_UP: Vector2i(0, -1), KEY_DOWN: Vector2i(0, 1), KEY_LEFT: Vector2i(-1, 0), KEY_RIGHT: Vector2i(1, 0)}

# the key an event is for, by position (a made-up event without one: its letter)
static func of(e: InputEventKey) -> int:
	return e.physical_keycode if e.physical_keycode != 0 else e.keycode

static func label(id: String) -> String:
	return key_label(KEY.get(id, 0))

static func key_label(k: int) -> String:
	var here := 0
	if DisplayServer.get_name() != "headless": here = DisplayServer.keyboard_get_label_from_physical(k)
	if here == 0: here = k
	return SHORT[here] if SHORT.has(here) else OS.get_keycode_string(here)
