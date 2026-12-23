# The unit stage's ability scenes for Dwarves (stage_scenes.gd says how to write one).
extends RefCounted

const PLAYS := {
	"d_light": {"secs": 4.0, "siege": true, "shows": ["breach"], "cast": [{"who": "me", "x": 0.0, "z": 0.0, "set": {"breachN": 2}}]},
}
