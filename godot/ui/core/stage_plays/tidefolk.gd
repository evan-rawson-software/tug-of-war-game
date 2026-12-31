# The unit stage's ability scenes for the Tidefolk (stage_scenes.gd says how to write one).
extends RefCounted

const PLAYS := {
	# its second hit here is the 4th
	"t_fire": {"secs": 3.4, "shows": ["boil", [2, "hit"], [3, "hit"]], "cast": [{"who": "me", "still": true, "x": -3.8, "z": -0.6, "set": {"nh": 2}},
		{"who": "dummy", "x": 2.8, "z": 0.2, "life": 5.0}, {"who": "dummy", "x": 3.4, "z": 2.0, "life": 1.8}, {"who": "dummy", "x": 3.6, "z": -1.6, "life": 1.8}]},
	"t_fireA": {"secs": 3.6, "shows": ["boil", [1, "burnT"], [2, "burnT"], [3, "burnT"]], "cast": [{"who": "me", "still": true, "x": -3.8, "z": -0.6, "set": {"nh": 3, "cd": 0.8}, "spec": {"ivl": 9.0}},
		{"who": "dummy", "x": 2.8, "z": 0.2, "life": 2.6}, {"who": "dummy", "x": 3.4, "z": 2.0, "life": 2.6}, {"who": "dummy", "x": 3.6, "z": -1.6, "life": 2.6}]},
	# quicker than in battle, so that the 3rd and the 6th both come
	"t_fireB": {"secs": 4.4, "shows": ["boil", [2, "dead"], [3, "dead"]], "cast": [{"who": "me", "still": true, "x": -3.8, "z": -0.6, "set": {"nh": 1}, "spec": {"ivl": 0.8}},
		{"who": "dummy", "x": 2.8, "z": 0.2, "life": 9.0}, {"who": "dummy", "x": 3.4, "z": 2.0, "life": 1.7}, {"who": "dummy", "x": 3.6, "z": -1.6, "life": 1.7}]},

	# past the one in front to the archer behind him
	"t_frost": {"view": [{"x": 6.4, "z": -0.4, "y": 2.8}], "secs": 3.4, "shows": ["blink", [2, "frozenT"]], "do": [{"at": 0.7, "who": 0, "set": {"sneakOn": true}}], "cast": [
		{"who": "me", "still": true, "x": -4.0, "z": -0.6, "set": {"sneakOn": false}}, {"who": "brute", "foe": true, "still": true, "x": -0.4, "z": 0.9, "dmg": 0.05, "life": 9.0},
		{"who": "archer", "foe": true, "still": true, "x": 4.0, "z": -0.4, "dmg": 0.1, "life": 6.0, "set": {"cd": 0.6}}]},
	# the archer has it in its sights until it kills
	"t_frostA": {"secs": 3.4, "shows": ["vanish", [0, "vanishT"]], "cast": [
		{"who": "me", "still": true, "x": -2.0, "z": -0.5, "hp": 0.8, "set": {"sneakOn": false, "cd": 1.2}}, {"who": "skeleton", "foe": true, "still": true, "x": 0.1, "z": 0.5, "dmg": 0.0, "life": 0.8},
		{"who": "archer", "foe": true, "still": true, "x": 4.2, "z": -0.5, "dmg": 0.12, "life": 9.0, "spec": {"ivl": 0.6}, "set": {"cd": 0.3}}]},
	"t_frostB": {"view": [{"x": 5.6, "z": -0.4, "y": 2.8}], "secs": 3.6, "shows": ["blink", [1, "frozenT"], [1, "dead"]], "do": [{"at": 0.4, "who": 0, "set": {"sneakOn": true}}], "cast": [
		{"who": "me", "still": true, "x": -3.6, "z": -0.6, "set": {"sneakOn": false}}, {"who": "archer", "foe": true, "still": true, "x": 3.2, "z": -0.4, "dmg": 0.1, "life": 2.4, "set": {"cd": 0.5}},
		{"who": "brute", "foe": true, "still": true, "x": -0.8, "z": 1.4, "dmg": 0.02, "life": 9.0}]},

	"t_storm": {"view": [{"x": -8.6, "z": -1.2, "y": 1.2}], "secs": 3.8, "shows": ["pierce", [2, "hit"], [3, "hit"]], "cast": [{"who": "me", "still": true, "x": -4.2, "z": -1.2, "spec": {"ivl": 1.8}},
		{"who": "dummy", "x": 1.2, "z": -0.4, "life": 3.0}, {"who": "dummy", "x": 3.2, "z": 0.5, "life": 1.1}, {"who": "dummy", "x": 5.2, "z": 1.4, "life": 1.1}]},
	# one bolt, and they bleed on
	"t_stormA": {"view": [{"x": -8.6, "z": -1.0, "y": 1.2}], "secs": 3.6, "shows": ["pierce", [1, "dotT"]], "cast": [{"who": "me", "still": true, "x": -4.2, "z": -1.0, "spec": {"ivl": 9.0}},
		{"who": "dummy", "x": 1.8, "z": -0.2, "life": 1.6}, {"who": "dummy", "x": 4.0, "z": 0.8, "life": 1.6}]},
	# harder than in battle, so the tower's bar shows how much more the third bolt takes
	"t_stormB": {"secs": 4.0, "siege": true, "shows": ["breach"], "cast": [{"who": "me", "x": 0.0, "z": 0.0, "spec": {"dmg": 180.0, "ivl": 1.5}, "set": {"breachN": 1}}]},

	# the same arrows on a Shellback and on another as tough: only the Shellback still stands
	"t_earth": {"secs": 3.4, "shows": [[0, "hit"], [1, "dead"]], "cast": [{"who": "me", "x": -3.2, "z": -2.0, "still": true}, {"who": "h_earth", "x": -3.2, "z": 2.0, "life": 38.0, "still": true},
		{"who": "archer", "foe": true, "still": true, "x": 3.6, "z": -2.0, "dmg": 0.24, "spec": {"ivl": 0.55}, "set": {"cd": 0.4}}, {"who": "archer", "foe": true, "still": true, "x": 3.6, "z": 2.0, "dmg": 0.24, "spec": {"ivl": 0.55}, "set": {"cd": 0.4}}]},
	# its next hit is the 4th
	"t_earthA": {"secs": 3.2, "shows": [[1, "stunT"]], "cast": [{"who": "me", "still": true, "x": -0.9, "z": -0.5, "set": {"nh": 3, "cd": 0.8}},
		{"who": "brute", "foe": true, "still": true, "x": 1.2, "z": 0.6, "dmg": 0.06, "life": 40.0, "spec": {"ivl": 0.7}, "set": {"cd": 0.3}}]},
	# faster than in battle, so that its bar is seen to rise
	"t_earthB": {"secs": 3.6, "shows": [[0, "hp"]], "cast": [{"who": "me", "x": -2.6, "z": -0.6, "hp": 0.25, "spec": {"regenRate": 0.15}}, {"who": "dummy", "x": 1.6, "z": 0.6, "life": 40.0}]},

	"t_light": {"secs": 3.6, "shows": ["moonmend"], "cast": [{"who": "me", "still": true, "x": -3.4, "z": 0.0, "spec": {"moonmend": {"every": 1.4, "n": 3, "pct": 0.25}}, "set": {"ready": {"moonmend": 0.7}, "cd": 9.0}},
		{"who": "skeleton", "x": 0.4, "z": -2.0, "hp": 0.2, "life": 6.0, "still": true}, {"who": "skeleton", "x": 1.2, "z": 0.2, "hp": 0.2, "life": 6.0, "still": true}, {"who": "skeleton", "x": 0.4, "z": 2.4, "hp": 0.2, "life": 6.0, "still": true}, {"who": "dummy", "x": 3.4, "z": 0.4}]},
	# the shells take the blows
	"t_lightA": {"secs": 3.6, "shows": ["moonmend", [1, "shield"], [2, "shield"]], "cast": [{"who": "me", "still": true, "x": -3.6, "z": 0.0, "set": {"ready": {"moonmend": 0.7}, "cd": 9.0}},
		{"who": "skeleton", "x": 0.0, "z": -1.4, "hp": 0.5, "life": 6.0, "still": true}, {"who": "skeleton", "x": 0.0, "z": 1.7, "hp": 0.5, "life": 6.0, "still": true},
		{"who": "skeleton", "foe": true, "x": 2.1, "z": -1.2, "dmg": 0.04, "life": 9.0, "still": true, "set": {"cd": 1.3}}, {"who": "skeleton", "foe": true, "x": 2.1, "z": 1.9, "dmg": 0.04, "life": 9.0, "still": true, "set": {"cd": 1.6}}]},
	"t_lightB": {"secs": 3.6, "shows": ["moonmend", [1, "quickT"], [2, "quickT"]], "cast": [{"who": "me", "still": true, "x": -3.6, "z": 0.0, "spec": {"moonHaste": 0.6}, "set": {"ready": {"moonmend": 0.7}, "cd": 9.0}},
		{"who": "skeleton", "x": 0.0, "z": -1.4, "hp": 0.6, "life": 6.0, "dmg": 0.1, "still": true}, {"who": "skeleton", "x": 0.0, "z": 1.7, "hp": 0.6, "life": 6.0, "dmg": 0.1, "still": true},
		{"who": "dummy", "x": 2.1, "z": -1.2, "life": 9.0}, {"who": "dummy", "x": 2.1, "z": 1.9, "life": 9.0}]},
}
