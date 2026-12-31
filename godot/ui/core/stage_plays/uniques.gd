# The unit stage's ability scenes for the unique buildings (stage_scenes.gd says how to write one).
extends RefCounted

const PLAYS := {
	# Last of its kind: alone, it goes through a whole line and still stands
	"q_stag": {"secs": 3.8, "shows": [[1, "dead"], [2, "dead"], [3, "dead"], [0, "kills"]], "cast": [
		{"who": "me", "x": -2.6, "z": 0.0, "spec": {"ivl": 0.8}}, {"who": "skeleton", "foe": true, "still": true, "x": 1.0, "z": 0.1, "dmg": 0.1, "life": 0.9},
		{"who": "skeleton", "foe": true, "still": true, "x": 1.3, "z": -1.3, "dmg": 0.1, "life": 0.9}, {"who": "skeleton", "foe": true, "still": true, "x": 1.3, "z": 1.5, "dmg": 0.1, "life": 0.9}]},
	# Great antlers: one swing finds the two beside the target too
	"q_stagA": {"secs": 3.2, "shows": [[2, "hit"], [3, "hit"]], "cast": [{"who": "me", "x": -1.2, "z": 0.0}, {"who": "dummy", "x": 1.0, "z": 0.1, "life": 2.5}, {"who": "dummy", "x": 1.4, "z": -1.8, "life": 2.5}, {"who": "dummy", "x": 1.4, "z": 1.9, "life": 2.5}]},
	# Winter's end: it falls, those round it freeze, and it stands up again
	"q_stagB": {"secs": 3.4, "shows": ["burst", [1, "frozenT"], [2, "frozenT"], [3, "frozenT"]], "do": [{"at": 0.9, "who": 0, "kill": true, "by": 2}],
		"cast": [{"who": "me", "still": true, "x": -0.4, "z": 0.2, "hp": 0.3, "set": {"cd": 5.0}},
		{"who": "skeleton", "foe": true, "x": 1.4, "z": -1.7, "dmg": 0.1, "life": 4.0}, {"who": "skeleton", "foe": true, "x": 1.9, "z": 0.4, "dmg": 0.1, "life": 4.0}, {"who": "skeleton", "foe": true, "x": 1.3, "z": 2.4, "dmg": 0.1, "life": 4.0}]},
	# Last of the great dragons: one blow each
	"q_egg": {"secs": 4.2, "shows": [[1, "dead"], [2, "dead"], [0, "kills"]], "cast": [{"who": "me", "x": -4.0, "z": 0.0, "spec": {"ivl": 1.0}},
		{"who": "skeleton", "foe": true, "still": true, "x": 1.0, "z": -1.3, "dmg": 0.02, "life": 0.9}, {"who": "skeleton", "foe": true, "still": true, "x": 1.4, "z": 0.8, "dmg": 0.02, "life": 0.9}, {"who": "skeleton", "foe": true, "still": true, "x": 3.0, "z": -0.4, "dmg": 0.02, "life": 0.9}]},
	# Elder blood: it brings down a brute in two
	"q_eggA": {"secs": 3.4, "shows": [[0, "kills"], [1, "dead"]], "cast": [{"who": "me", "still": true, "x": -2.4, "z": -0.6}, {"who": "brute", "foe": true, "still": true, "x": 2.0, "z": 0.6, "dmg": 0.02, "life": 1.9, "spec": {"at": "Medium"}}]},
	# Molten breath: those beside the target burn as well
	"q_eggB": {"secs": 3.6, "shows": [[1, "burnT"], [2, "burnT"], [3, "burnT"]], "cast": [{"who": "me", "still": true, "x": -2.8, "z": -0.6},
		{"who": "dummy", "x": 1.8, "z": 0.1, "life": 4.0}, {"who": "dummy", "x": 2.4, "z": -1.8, "life": 2.0}, {"who": "dummy", "x": 2.4, "z": 2.0, "life": 2.0}]},
}
