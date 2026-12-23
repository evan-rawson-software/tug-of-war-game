# The unit stage's ability scenes for Humans (stage_scenes.gd says how to write one).
extends RefCounted

const PLAYS := {
	"h_fire": {"secs": 3.2, "shows": [[1, "markT"]], "cast": [{"who": "me", "x": -3.7, "z": -0.7}, {"who": "dummy", "x": 3.7, "z": 0.7}]},
}
