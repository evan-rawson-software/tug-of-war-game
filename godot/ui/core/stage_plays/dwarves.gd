# The unit stage's ability scenes for Dwarves (stage_scenes.gd says how to write one).
extends RefCounted

const PLAYS := {
	"d_fire": {"secs": 3.4, "shows": ["spray", [2, "hit"], [3, "hit"]], "cast": [{"who": "me", "x": -2.4, "z": 0.0}, {"who": "dummy", "x": 2.8, "z": 0.1, "life": 6.0}, {"who": "dummy", "x": 2.2, "z": -1.7, "life": 6.0}, {"who": "dummy", "x": 2.2, "z": 1.8, "life": 6.0}]},
	# one burst, and the ground burns them down
	"d_fireA": {"secs": 4.2, "shows": ["burst", [1, "dead"]], "cast": [{"who": "me", "x": -2.4, "z": 0.0, "spec": {"ivl": 9.0}},
		{"who": "dummy", "x": 2.4, "z": 0.1, "life": 2.8}, {"who": "dummy", "x": 2.2, "z": -1.7, "life": 2.8}, {"who": "dummy", "x": 2.2, "z": 1.8, "life": 2.8}]},
	# the same blows on another as tough, who falls
	"d_fireB": {"secs": 3.2, "shows": [[0, "hit"], [1, "dead"]], "cast": [{"who": "me", "x": -1.2, "z": -2.0}, {"who": "d_frost", "x": -1.0, "z": 2.0, "life": 14.0},
		{"who": "skeleton", "foe": true, "x": 1.2, "z": -2.0, "dmg": 0.52, "life": 9.0, "spec": {"ivl": 0.6}, "set": {"cd": 0.4}}, {"who": "skeleton", "foe": true, "x": 1.4, "z": 2.0, "dmg": 0.52, "life": 9.0, "spec": {"ivl": 0.6}, "set": {"cd": 0.4}}]},

	# two archers shoot as hard as each other; the dummy with the cracked armor falls first
	"d_frost": {"secs": 3.2, "shows": [[1, "vulnT"], [1, "dead"]], "cast": [{"who": "me", "x": -0.4, "z": -1.3}, {"who": "dummy", "x": 1.8, "z": -1.3, "life": 10.0}, {"who": "dummy", "x": 1.8, "z": 1.5, "life": 10.0},
		{"who": "archer", "x": -3.4, "z": -1.6, "dmg": 0.55, "spec": {"ivl": 0.6}, "set": {"cd": 0.9}}, {"who": "archer", "x": -3.4, "z": 1.5, "dmg": 0.55, "spec": {"ivl": 0.6}, "set": {"cd": 0.9}}]},
	"d_frostA": {"secs": 3.2, "shows": [[2, "hit"], [3, "hit"]], "cast": [{"who": "me", "x": -1.2, "z": 0.0}, {"who": "dummy", "x": 1.0, "z": 0.1, "life": 2.5}, {"who": "dummy", "x": 1.4, "z": -1.8, "life": 2.5}, {"who": "dummy", "x": 1.4, "z": 1.9, "life": 2.5}]},
	# both are hit by freezing shots; only the Frostbreaker walks on
	"d_frostB": {"secs": 3.4, "shows": [[1, "frozenT"], [2, "hit"]], "cast": [{"who": "me", "x": -3.4, "z": -1.3}, {"who": "h_light", "x": -3.4, "z": 1.3, "life": 8.0},
		{"who": "de_frost", "foe": true, "x": 3.8, "z": -1.3, "dmg": 0.08, "life": 3.0, "spec": {"frostbite": 3.0}, "set": {"cd": 0.4}}, {"who": "de_frost", "foe": true, "x": 3.8, "z": 1.3, "dmg": 0.08, "life": 3.0, "spec": {"frostbite": 3.0}, "set": {"cd": 0.4}}]},

	"d_earth": {"secs": 3.4, "view": [{"x": -1.2, "z": -1.5, "y": 4.0}], "shows": ["quake", [1, "slowT"], [2, "slowT"], [3, "slowT"]], "cast": [{"who": "me", "x": -1.2, "z": -1.5, "still": true}, {"who": "skeleton", "foe": true, "x": 0.9, "z": 0.5, "dmg": 0.05, "life": 6.0, "still": true},
		{"who": "skeleton", "foe": true, "x": 3.1, "z": -0.5, "dmg": 0.05, "life": 6.0, "still": true}, {"who": "skeleton", "foe": true, "x": 1.4, "z": 2.7, "dmg": 0.05, "life": 6.0, "still": true}]},
	"d_earthA": {"secs": 3.0, "view": [{"x": -1.2, "z": -1.5, "y": 4.0}], "shows": ["quake", [1, "stunT"], [2, "stunT"], [3, "stunT"]], "cast": [{"who": "me", "x": -1.2, "z": -1.5, "still": true, "set": {"nh": 2}}, {"who": "skeleton", "foe": true, "x": 0.9, "z": 0.5, "dmg": 0.05, "life": 6.0, "still": true},
		{"who": "skeleton", "foe": true, "x": 3.1, "z": -0.5, "dmg": 0.05, "life": 6.0, "still": true}, {"who": "skeleton", "foe": true, "x": 1.4, "z": 2.7, "dmg": 0.05, "life": 6.0, "still": true}]},
	# the same blows on another as tough: the shield takes the first ones
	"d_earthB": {"secs": 3.4, "view": [{"x": -1.3, "z": -2.0, "y": 4.0}], "shows": [[0, "shield"], [1, "hit"]], "cast": [{"who": "me", "x": -1.3, "z": -2.0}, {"who": "h_light", "x": -1.0, "z": 2.0, "life": 16.8},
		{"who": "skeleton", "foe": true, "x": 1.4, "z": -1.6, "dmg": 0.18, "life": 8.0, "spec": {"ivl": 0.6}}, {"who": "skeleton", "foe": true, "x": 1.4, "z": 2.0, "dmg": 0.18, "life": 8.0, "spec": {"ivl": 0.6}}]},

	# two enemies strike two pikemen as hard as each other, until the rune lands on one
	"d_shadow": {"secs": 3.5, "shows": [[1, "weakT"], [4, "dead"]], "cast": [{"who": "me", "x": -4.0, "z": -1.8}, {"who": "skeleton", "foe": true, "x": 2.4, "z": -2.0, "dmg": 0.52, "life": 6.0, "spec": {"ivl": 0.6}, "set": {"cd": 0.9}}, {"who": "skeleton", "foe": true, "x": 2.4, "z": 2.0, "dmg": 0.52, "life": 6.0, "spec": {"ivl": 0.6}, "set": {"cd": 0.9}},
		{"who": "h_earth", "x": 0.0, "z": -2.0, "life": 5.0}, {"who": "h_earth", "x": 0.0, "z": 2.0, "life": 5.0}]},
	# a race: the one with the rune falls behind
	"d_shadowA": {"secs": 3.2, "shows": [[1, "slowT"]], "cast": [{"who": "me", "x": -4.4, "z": 0.0, "still": true}, {"who": "skeleton", "foe": true, "x": 3.2, "z": -1.7, "dmg": 0.1, "life": 4.0, "spec": {"spd": 3.2}}, {"who": "skeleton", "foe": true, "x": 3.2, "z": 1.9, "dmg": 0.1, "life": 4.0, "spec": {"spd": 3.2}}]},
	"d_shadowB": {"secs": 3.2, "shows": [[1, "weakT"], [2, "weakT"], [3, "weakT"]], "cast": [{"who": "me", "x": -4.0, "z": -0.4}, {"who": "skeleton", "foe": true, "x": 2.0, "z": 0.2, "dmg": 0.2, "life": 6.0, "still": true}, {"who": "skeleton", "foe": true, "x": 2.4, "z": -2.2, "dmg": 0.2, "life": 6.0, "still": true},
		{"who": "skeleton", "foe": true, "x": 2.4, "z": 2.6, "dmg": 0.2, "life": 6.0, "still": true}, {"who": "h_earth", "x": 0.0, "z": 1.0, "life": 10.0, "still": true}]},

	# faster and harder than its own shells, so the tower's bar shows how much more a breach takes
	"d_light": {"secs": 4.0, "siege": true, "shows": ["breach"], "cast": [{"who": "me", "x": 0.0, "z": 0.0, "spec": {"dmg": 180.0, "ivl": 1.5}, "set": {"breachN": 1}}]},
	"d_lightA": {"secs": 4.8, "siege": true, "shows": ["breach"], "cast": [{"who": "me", "x": 0.0, "z": 0.0, "spec": {"dmg": 180.0, "ivl": 1.1}}]},
	"d_lightB": {"secs": 3.4, "shows": [[1, "dead"], [2, "dead"], [3, "dead"]], "cast": [{"who": "me", "x": -4.0, "z": 0.0, "spec": {"ivl": 1.8}}, {"who": "flyer", "foe": true, "x": 3.2, "z": 0.1, "still": true, "life": 0.95}, {"who": "flyer", "foe": true, "x": 4.2, "z": -1.3, "still": true, "life": 1.5}, {"who": "flyer", "foe": true, "x": 4.2, "z": 1.3, "still": true, "life": 1.15}]},
}
