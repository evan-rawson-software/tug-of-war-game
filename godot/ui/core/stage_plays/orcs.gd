# The unit stage's ability scenes for Orcs (stage_scenes.gd says how to write one).
extends RefCounted

const PLAYS := {
	"o_frost": {"secs": 3.0, "shows": ["howl", [1, "howlT"]], "cast": [{"who": "me", "x": -1.6, "z": -0.6}, {"who": "me", "x": -3.4, "z": 1.6}, {"who": "dummy", "x": 1.0, "z": 0.6}]},
}
