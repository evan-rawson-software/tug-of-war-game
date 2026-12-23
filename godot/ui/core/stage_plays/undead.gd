# The unit stage's ability scenes for Undead (stage_scenes.gd says how to write one).
extends RefCounted

const PLAYS := {
	"u_light": {"secs": 3.4, "shows": ["mend"], "cast": [{"who": "me", "x": -3.4, "z": -1.0}, {"who": "brute", "x": 0.6, "z": 1.6, "hp": 0.3, "still": true}, {"who": "dummy", "x": 3.6, "z": 0.6}]},
}
