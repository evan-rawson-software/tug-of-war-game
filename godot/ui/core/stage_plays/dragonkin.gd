# The unit stage's ability scenes for the Dragonkin (stage_scenes.gd says how to write one).
extends RefCounted

const PLAYS := {
	"dr_frost": {"secs": 3.4, "shows": ["pierce", [2, "hit"], [3, "hit"]], "cast": [{"who": "me", "still": true, "x": -4.0, "z": -1.2},
		{"who": "dummy", "x": 0.8, "z": -0.4, "life": 5.0}, {"who": "dummy", "x": 2.8, "z": 0.5, "life": 3.0}, {"who": "dummy", "x": 4.8, "z": 1.4, "life": 3.0}]},
	# the two in the line of its breath fall behind, the third walks on
	"dr_frostA": {"secs": 3.4, "shows": ["pierce", [1, "slowT"], [2, "slowT"]], "cast": [{"who": "me", "still": true, "x": -4.6, "z": -1.4, "set": {"cd": 0.7}, "spec": {"ivl": 9.0}},
		{"who": "skeleton", "foe": true, "x": 2.6, "z": -1.2, "dmg": 0.02, "life": 6.0, "spec": {"spd": 2.4, "passes": true}}, {"who": "skeleton", "foe": true, "x": 4.4, "z": -0.2, "dmg": 0.02, "life": 6.0, "spec": {"spd": 2.4, "passes": true}},
		{"who": "skeleton", "foe": true, "x": 3.6, "z": 2.6, "dmg": 0.02, "life": 6.0, "spec": {"spd": 2.4, "passes": true}}]},
	# as tough as each other, and struck as hard: the slowed one falls a hit earlier
	"dr_frostB": {"secs": 3.8, "shows": [[2, "slowT"], [2, "dead"]], "cast": [{"who": "me", "still": true, "x": -3.6, "z": -1.9, "spec": {"pierce": false}}, {"who": "me", "still": true, "x": -3.6, "z": 1.7, "spec": {"pierce": false}, "set": {"cd": 0.5}},
		{"who": "dummy", "x": 2.8, "z": -1.7, "life": 2.6, "set": {"slowT": 9.0, "slowP": 0.3}}, {"who": "dummy", "x": 2.8, "z": 1.9, "life": 2.6}]},

	# the crow is out of the Hoardguard's reach until it has to land
	"dr_storm": {"secs": 3.8, "shows": ["down", [1, "downT"], [1, "hit"]], "view": [{"x": 1.4, "z": 0.2, "y": 3.6}], "cast": [{"who": "me", "still": true, "x": -3.2, "z": -1.0, "set": {"cd": 0.8}},
		{"who": "flyer", "foe": true, "still": true, "x": 2.6, "z": 0.8, "dmg": 0.02, "life": 12.0}, {"who": "brute", "still": true, "x": 0.2, "z": -0.6, "life": 9.0, "dmg": 0.35}]},
	"dr_stormA": {"secs": 3.2, "shows": ["down", [1, "downT"], [1, "stunT"]], "view": [{"x": 1.4, "z": 0.2, "y": 3.6}], "cast": [{"who": "me", "still": true, "x": -3.8, "z": -1.0, "set": {"cd": 0.8}},
		{"who": "flyer", "foe": true, "still": true, "x": 1.8, "z": 0.4, "dmg": 0.02, "life": 9.0}]},
	# as tough as each other, but the flyer falls first
	"dr_stormB": {"secs": 3.6, "shows": [[2, "dead"]], "cast": [{"who": "me", "still": true, "x": -3.7, "z": -2.4}, {"who": "me", "still": true, "x": -3.7, "z": 2.2, "set": {"cd": 0.5}},
		{"who": "flyer", "foe": true, "still": true, "x": 2.2, "z": -2.2, "dmg": 0.0, "life": 5.6, "spec": {"at": "Medium"}}, {"who": "dummy", "x": 2.2, "z": 2.4, "life": 5.6}]},

	# its bar stays where it is while the gold takes the blows
	"dr_earth": {"secs": 3.6, "shows": ["hoard", [0, "shield"]], "cast": [{"who": "me", "still": true, "x": -1.0, "z": 0.0, "hp": 0.52},
		{"who": "skeleton", "foe": true, "still": true, "x": 1.0, "z": -1.1, "dmg": 0.14, "life": 5.0, "set": {"cd": 0.8}}, {"who": "skeleton", "foe": true, "still": true, "x": 1.0, "z": 1.2, "dmg": 0.14, "life": 5.0, "set": {"cd": 1.2}}]},
	"dr_earthA": {"secs": 3.6, "shows": ["hoard", [0, "shield"]], "cast": [{"who": "me", "still": true, "x": -1.0, "z": 0.0, "hp": 0.52},
		{"who": "brute", "foe": true, "still": true, "x": 1.0, "z": -1.1, "dmg": 0.22, "life": 5.0, "set": {"cd": 0.8}}, {"who": "brute", "foe": true, "still": true, "x": 1.0, "z": 1.2, "dmg": 0.22, "life": 5.0, "set": {"cd": 1.2}}]},
	"dr_earthB": {"secs": 3.6, "shows": ["hoard", [0, "shield"], [2, "shield"], [3, "shield"]], "cast": [{"who": "me", "still": true, "x": -0.6, "z": 0.2, "hp": 0.54},
		{"who": "skeleton", "foe": true, "still": true, "x": 2.0, "z": 0.4, "dmg": 0.09, "life": 5.0, "set": {"cd": 0.8}}, {"who": "skeleton", "still": true, "x": -2.6, "z": -2.0, "life": 5.0}, {"who": "skeleton", "still": true, "x": -2.6, "z": 2.2, "life": 5.0}]},

	# one falls, and the others see red
	"dr_shadow": {"secs": 3.8, "shows": ["fury", [1, "quickT"], [2, "quickT"]], "do": [{"at": 1.1, "who": 0, "kill": true, "by": 4}], "view": [{"x": 2.2, "z": 0.2, "y": 4.0}], "cast": [
		{"who": "me", "still": true, "x": 0.4, "z": 0.2, "hp": 0.4}, {"who": "me", "still": true, "x": 0.6, "z": -1.3}, {"who": "me", "still": true, "x": 0.6, "z": 1.7}, {"who": "me", "still": true, "x": -0.5, "z": 1.1},
		{"who": "brute", "foe": true, "still": true, "x": 2.2, "z": 0.2, "dmg": 0.1, "life": 26.0}]},
	"dr_shadowA": {"secs": 3.8, "shows": ["fury", [1, "riteT"], [4, "dead"]], "do": [{"at": 1.1, "who": 0, "kill": true, "by": 4}], "view": [{"x": 2.2, "z": 0.2, "y": 4.0}], "cast": [
		{"who": "me", "still": true, "x": 0.4, "z": 0.2, "hp": 0.4}, {"who": "me", "still": true, "x": 0.6, "z": -1.3}, {"who": "me", "still": true, "x": 0.6, "z": 1.7}, {"who": "me", "still": true, "x": -0.5, "z": 1.1},
		{"who": "brute", "foe": true, "still": true, "x": 2.2, "z": 0.2, "dmg": 0.1, "life": 5.0}]},
	# it falls, gets up again, and fights on
	"dr_shadowB": {"secs": 3.6, "shows": ["burst", [0, "kills"]], "do": [{"at": 0.9, "who": 0, "kill": true, "by": 1}], "cast": [
		{"who": "me", "still": true, "x": -0.6, "z": 0.0, "hp": 0.3}, {"who": "skeleton", "foe": true, "still": true, "x": 1.2, "z": 0.4, "dmg": 0.05, "life": 3.6}]},

	# the first spear at each of them burns; the next one is an ordinary one
	"dr_light": {"secs": 3.8, "shows": ["sunthrow", [1, "dead"], [2, "hit"]], "cast": [{"who": "me", "still": true, "x": -3.8, "z": -0.6, "spec": {"ivl": 1.0}}, {"who": "dummy", "x": 2.4, "z": -1.2, "life": 2.6, "spec": {"at": "Heavy"}}, {"who": "dummy", "x": 2.6, "z": 1.5, "life": 4.0, "spec": {"at": "Heavy"}}]},
	# one spear is enough for each
	"dr_lightA": {"secs": 3.8, "shows": ["sunthrow", [1, "dead"], [2, "dead"]], "cast": [{"who": "me", "still": true, "x": -3.8, "z": -0.6}, {"who": "dummy", "x": 2.4, "z": -1.2, "life": 2.6, "spec": {"at": "Heavy"}}, {"who": "dummy", "x": 2.6, "z": 1.5, "life": 2.6, "spec": {"at": "Heavy"}}]},
	# blindP: the archer's first shot hits; blinded, it misses every one here, or nobody would see it
	"dr_lightB": {"secs": 3.4, "shows": ["sunthrow", [1, "blindT"]], "cast": [{"who": "me", "still": true, "x": -3.4, "z": -0.6, "set": {"cd": 0.8}},
		{"who": "archer", "foe": true, "still": true, "x": 2.6, "z": 0.6, "life": 12.0, "dmg": 0.2, "spec": {"ivl": 0.8}, "set": {"cd": 0.3, "blindP": 1.0}}]},
}
