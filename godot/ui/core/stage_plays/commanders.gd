# The unit stage's ability scenes for the commanders' own buildings (stage_scenes.gd says how to write one).
extends RefCounted

const PLAYS := {
	# Muster: five of them come in together, a line of dummies goes down
	"c_muster": {"secs": 3.6, "shows": [[0, "kills"], [2, "kills"]], "cast": [
		{"who": "me", "x": -1.6, "z": 0.1}, {"who": "me", "x": -2.6, "z": -1.5}, {"who": "me", "x": -2.4, "z": 1.8}, {"who": "me", "x": -4.0, "z": -0.6}, {"who": "me", "x": -4.1, "z": 1.1},
		{"who": "dummy", "x": 2.0, "z": 0.2, "life": 0.9}, {"who": "dummy", "x": 1.8, "z": -1.7, "life": 1.6}, {"who": "dummy", "x": 1.9, "z": 2.0, "life": 0.9}]},
	# War songs: two of them cut down what stood for four blows
	"c_musterA": {"secs": 3.6, "shows": [[0, "kills"]], "cast": [
		{"who": "me", "still": true, "x": -0.9, "z": -1.0, "set": {"cd": 0.3}}, {"who": "dummy", "x": 1.0, "z": -0.8, "life": 2.6},
		{"who": "me", "still": true, "x": -0.9, "z": 1.5, "set": {"cd": 0.55}}, {"who": "dummy", "x": 1.0, "z": 1.8, "life": 2.6}]},
	# Thick hides: archers shoot at them all the way, and they arrive
	"c_musterB": {"secs": 3.6, "shows": [[0, "hit"], [2, "kills"]], "cast": [
		{"who": "me", "x": -3.8, "z": -0.9}, {"who": "archer", "foe": true, "still": true, "x": 3.2, "z": -0.6, "dmg": 0.1, "life": 1.8, "set": {"cd": 0.3}},
		{"who": "me", "x": -4.2, "z": 1.3}, {"who": "archer", "foe": true, "still": true, "x": 3.4, "z": 1.6, "dmg": 0.1, "life": 0.9, "set": {"cd": 0.7}}]},
}
