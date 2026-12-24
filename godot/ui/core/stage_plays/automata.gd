# The unit stage's ability scenes for Automata (stage_scenes.gd says how to write one).
extends RefCounted

const PLAYS := {
	# a cold blow takes a third of the skeleton's health, the melting one the rest
	"a_fire": {"secs": 3.6, "shows": ["meltdown", [0, "melt"]], "cast": [{"who": "me", "x": -1.2, "z": -0.8, "hp": 0.36},
		{"who": "skeleton", "foe": true, "still": true, "x": 1.2, "z": 0.9, "life": 3, "dmg": 0.2, "set": {"cd": 1.0}, "spec": {"ivl": 9.0, "rng": 3.2}}]},
	"a_fireA": {"secs": 3.6, "shows": ["meltdown", [0, "melt"]], "cast": [{"who": "me", "x": -1.4, "z": -0.8, "hp": 0.6, "set": {"cd": 1.0}},
		{"who": "skeleton", "foe": true, "still": true, "x": 0.8, "z": 1.1, "life": 2, "dmg": 0.24, "set": {"cd": 0.4}, "spec": {"ivl": 9.0, "rng": 3.2}}, {"who": "skeleton", "foe": true, "still": true, "x": 2.2, "z": -0.6, "life": 2}]},
	"a_fireB": {"secs": 2.8, "shows": ["cinder"], "cast": [{"who": "me", "x": -1.0, "z": -1.0, "hp": 0.12, "set": {"cd": 9.0}},
		{"who": "skeleton", "foe": true, "still": true, "x": 1.5, "z": -1.2, "life": 0.6, "spec": {"at": "Light"}}, {"who": "skeleton", "foe": true, "still": true, "x": 1.2, "z": 0.7, "life": 0.6, "dmg": 0.4, "set": {"cd": 0.8}, "spec": {"rng": 3.2, "at": "Light"}},
		{"who": "skeleton", "foe": true, "still": true, "x": -0.4, "z": 1.7, "life": 0.6, "spec": {"at": "Light"}}]},
	"a_frost": {"secs": 4.4, "shows": ["lockon"], "cast": [{"who": "me", "x": -3.7, "z": -0.7, "set": {"lockId": 2, "lockN": 4}}, {"who": "dummy", "x": 3.7, "z": 0.7, "life": 3.6}]},
	"a_frostA": {"secs": 3.4, "shows": [[1, "frozenT"]], "cast": [{"who": "me", "x": -3.4, "z": -0.6, "set": {"lockId": 2, "lockN": 2, "lockRow": 2}}, {"who": "skeleton", "foe": true, "x": 4.4, "z": 0.6, "life": 7, "spec": {"spd": 2.5}}]},
	# the first one falls; the lock's glow and beam stay strong on the next
	"a_frostB": {"secs": 4.0, "shows": ["lockon"], "cast": [{"who": "me", "x": -3.7, "z": 0.0, "set": {"lockId": 2, "lockN": 10}}, {"who": "dummy", "x": 2.2, "z": 1.3, "life": 1}, {"who": "dummy", "x": 3.7, "z": -0.9, "life": 3}]},
	# the same shots at the same two: Strong relay brings both down
	"a_storm": {"secs": 3.7, "shows": ["relay", "zap"], "cast": [{"who": "me", "x": -3.4, "z": -1.6, "set": {"cd": 0.5}}, {"who": "me", "x": -3.2, "z": 1.8, "set": {"cd": 0.6}}, {"who": "dummy", "x": 1.2, "z": 1.2, "life": 9}, {"who": "dummy", "x": 3.6, "z": -1.4, "life": 9}]},
	"a_stormA": {"secs": 3.7, "shows": ["relay", "zap"], "cast": [{"who": "me", "x": -3.4, "z": -1.6, "set": {"cd": 0.5}}, {"who": "me", "x": -3.2, "z": 1.8, "set": {"cd": 0.6}}, {"who": "dummy", "x": 1.2, "z": 1.2, "life": 9}, {"who": "dummy", "x": 3.6, "z": -1.4, "life": 9}]},
	# one is stunned in its tracks, the other walks on
	"a_stormB": {"secs": 2.8, "shows": [[1, "stunT"]], "cast": [{"who": "me", "x": -3.0, "z": -0.8, "set": {"nh": 3, "cd": 0.8}}, {"who": "skeleton", "foe": true, "x": 3.8, "z": -0.8, "life": 4, "spec": {"spd": 3.0}},
		{"who": "skeleton", "foe": true, "x": 4.2, "z": 1.6, "life": 4, "spec": {"spd": 3.0}}]},
	# they stand a little further apart than in battle, so the one that rises is seen
	"a_earth": {"secs": 3.8, "shows": ["reassemble"], "cast": [{"who": "me", "still": true, "x": -1.4, "z": -1.6, "hp": 0.4, "spec": {"rng": 3.6}}, {"who": "me", "still": true, "x": -1.4, "z": 1.6, "hp": 0.4, "spec": {"rng": 3.6}},
		{"who": "skeleton", "foe": true, "still": true, "x": 1.3, "z": -1.0, "life": 4, "dmg": 1.0, "set": {"cd": 0.6}, "spec": {"rng": 3.6, "ivl": 9.0}}, {"who": "skeleton", "foe": true, "still": true, "x": 1.3, "z": 1.1, "life": 4, "dmg": 1.0, "set": {"cd": 1.1}, "spec": {"rng": 3.6, "ivl": 9.0}}]},
	"a_earthA": {"secs": 3.8, "shows": ["reassemble"], "cast": [{"who": "me", "still": true, "x": -1.4, "z": -1.6, "hp": 0.4, "spec": {"rng": 3.6}}, {"who": "me", "still": true, "x": -1.4, "z": 1.6, "hp": 0.4, "spec": {"rng": 3.6}},
		{"who": "skeleton", "foe": true, "still": true, "x": 1.3, "z": -1.0, "life": 2.5, "dmg": 1.0, "set": {"cd": 0.6}, "spec": {"rng": 3.6, "ivl": 9.0}}, {"who": "skeleton", "foe": true, "still": true, "x": 1.3, "z": 1.1, "life": 2.5, "dmg": 1.0, "set": {"cd": 1.1}, "spec": {"rng": 3.6, "ivl": 9.0}}]},
	"a_earthB": {"secs": 3.8, "shows": ["reassemble", [2, "stunT"], [3, "stunT"]], "cast": [{"who": "me", "still": true, "x": -1.4, "z": -1.6, "hp": 0.4, "spec": {"rng": 3.6}}, {"who": "me", "still": true, "x": -1.4, "z": 1.6, "hp": 0.4, "spec": {"rng": 3.6}},
		{"who": "skeleton", "foe": true, "still": true, "x": 1.3, "z": -1.0, "life": 4, "dmg": 1.0, "set": {"cd": 0.6}, "spec": {"rng": 3.6}}, {"who": "skeleton", "foe": true, "still": true, "x": 1.3, "z": 1.1, "life": 4, "dmg": 1.0, "set": {"cd": 1.1}, "spec": {"rng": 3.6}}]},
	# the archer in front is nearer, yet every arrow goes for the Decoy
	"a_shadow": {"secs": 3.4, "shows": ["lure"], "cast": [{"who": "me", "still": true, "x": -3.0, "z": -1.2}, {"who": "archer", "still": true, "x": -1.0, "z": 1.7, "dmg": 0.02},
		{"who": "archer", "foe": true, "still": true, "x": 3.6, "z": -1.4, "dmg": 0.14, "life": 5}, {"who": "archer", "foe": true, "still": true, "x": 3.8, "z": 1.2, "dmg": 0.14, "life": 5}]},
	"a_shadowA": {"secs": 3.4, "shows": ["lure"], "cast": [{"who": "me", "still": true, "x": -2.8, "z": 0.0},
		{"who": "archer", "foe": true, "still": true, "x": 3.4, "z": -1.3, "dmg": 0.12, "life": 4}, {"who": "archer", "foe": true, "still": true, "x": 3.6, "z": 1.3, "dmg": 0.12, "life": 4}]},
	# with the Decoy gone the enemy has nobody to aim at and stands there, shot
	"a_shadowB": {"secs": 3.2, "shows": [[1, "vanishT"]], "cast": [{"who": "me", "still": true, "x": -1.0, "z": -1.2, "hp": 0.2}, {"who": "archer", "still": true, "x": -3.2, "z": 1.8, "dmg": 0.05},
		{"who": "archer", "foe": true, "still": true, "x": 3.8, "z": 0.2, "dmg": 0.3, "life": 5, "set": {"cd": 0.7}}]},
}
