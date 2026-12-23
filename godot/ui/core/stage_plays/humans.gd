# The unit stage's ability scenes for Humans (stage_scenes.gd says how to write one).
extends RefCounted

const PLAYS := {
	# two pikemen strike as hard as each other; the marked dummy falls first
	"h_fire": {"secs": 3.4, "shows": [[1, "markT"], [1, "dead"]], "cast": [{"who": "me", "x": -3.7, "z": -2.0}, {"who": "dummy", "x": 3.4, "z": -2.0}, {"who": "dummy", "x": 3.4, "z": 2.0},
		{"who": "h_earth", "x": 0.6, "z": -1.7, "dmg": 0.32, "spec": {"ivl": 0.6}, "set": {"cd": 0.9}}, {"who": "h_earth", "x": 0.6, "z": 2.1, "dmg": 0.32, "spec": {"ivl": 0.6}, "set": {"cd": 0.9}}]},
	"h_fireA": {"secs": 2.8, "shows": [[2, "hit"], [3, "hit"], [4, "hit"]], "do": [{"at": 0.8, "volley": true}],
		"cast": [{"who": "me", "x": -3.4, "z": -1.3, "set": {"cd": 0.8}}, {"who": "me", "x": -3.4, "z": 1.3, "set": {"cd": 0.8}},
		{"who": "dummy", "x": 3.0, "z": -2.3, "life": 3.0}, {"who": "dummy", "x": 3.5, "z": 0.0, "life": 3.0}, {"who": "dummy", "x": 3.0, "z": 2.3, "life": 3.0}]},
	# one arrow, and the fire does the rest
	"h_fireB": {"secs": 4.0, "shows": [[1, "burnT"], [1, "dead"]], "view": [{"x": 5.6, "z": 0.7}], "cast": [{"who": "me", "x": -3.5, "z": -0.7, "spec": {"ivl": 9.0}}, {"who": "brute", "foe": true, "x": 3.5, "z": 0.7, "still": true, "life": 1.4}]},

	# they beat an archer until the Knight calls them over
	"h_frost": {"secs": 3.6, "shows": ["challenge", [2, "tauntT"], [3, "tauntT"]], "cast": [{"who": "me", "x": 2.4, "z": 0.1, "still": true, "set": {"chalCd": 1.2, "cd": 2.6}}, {"who": "h_fire", "x": -2.9, "z": 0.1, "life": 10.0, "still": true},
		{"who": "skeleton", "foe": true, "x": -1.1, "z": -1.5, "dmg": 0.06, "life": 7.0}, {"who": "skeleton", "foe": true, "x": -1.1, "z": 1.7, "dmg": 0.06, "life": 7.0}]},
	# the Knight beside it breaks them while they can't move
	"h_frostA": {"secs": 3.4, "shows": [[2, "frozenT"], [3, "frozenT"], [4, "frozenT"]], "do": [{"at": 0.9, "who": 0, "kill": true, "by": 3}],
		"cast": [{"who": "me", "x": -0.4, "z": 0.4, "hp": 0.3, "set": {"chalCd": 9.0, "cd": 5.0}}, {"who": "me", "x": -3.0, "z": -1.6, "set": {"chalCd": 9.0, "cd": 1.4}},
		{"who": "skeleton", "foe": true, "x": 1.4, "z": -1.7, "dmg": 0.1, "life": 4.0}, {"who": "skeleton", "foe": true, "x": 1.9, "z": 0.4, "dmg": 0.1, "life": 4.0}, {"who": "skeleton", "foe": true, "x": 1.3, "z": 2.4, "dmg": 0.1, "life": 4.0}]},
	# the same arrows on a Knight and on another as tough: only the Knight still stands
	"h_frostB": {"secs": 3.4, "shows": [[0, "hit"], [1, "dead"]], "cast": [{"who": "me", "x": -3.2, "z": -2.0, "still": true}, {"who": "h_light", "x": -3.2, "z": 2.0, "life": 16.9, "still": true},
		{"who": "archer", "foe": true, "x": 3.6, "z": -2.0, "dmg": 0.21, "spec": {"ivl": 0.55}, "set": {"cd": 0.4}}, {"who": "archer", "foe": true, "x": 3.6, "z": 2.0, "dmg": 0.21, "spec": {"ivl": 0.55}, "set": {"cd": 0.4}}]},

	"h_storm": {"secs": 2.8, "shows": ["charge", [1, "stunT"]], "cast": [{"who": "me", "x": -4.2, "z": -0.9}, {"who": "brute", "foe": true, "x": 1.8, "z": 1.0, "still": true, "dmg": 0.12, "life": 5.0}]},
	"h_stormA": {"secs": 2.8, "shows": ["charge", [1, "stunT"], [2, "stunT"], [3, "stunT"]], "cast": [{"who": "me", "x": -4.2, "z": -1.6}, {"who": "skeleton", "foe": true, "x": 1.2, "z": 0.3, "still": true, "dmg": 0.06, "life": 2.6},
		{"who": "skeleton", "foe": true, "x": 2.6, "z": -0.7, "still": true, "dmg": 0.06, "life": 2.6}, {"who": "skeleton", "foe": true, "x": 1.6, "z": 1.95, "still": true, "dmg": 0.06, "life": 2.6}]},
	"h_stormB": {"secs": 3.4, "shows": ["charge", [2, "hit"]], "cast": [{"who": "me", "x": -4.6, "z": -0.2}, {"who": "skeleton", "foe": true, "x": -1.0, "z": 1.0, "still": true, "dmg": 0.06, "life": 6.0},
		{"who": "archer", "foe": true, "x": 4.6, "z": 0.4, "still": true, "dmg": 0.06, "life": 1.0}]},

	# a slow one, so it is seen to be thrown back
	"h_earth": {"secs": 3.0, "shows": ["spears"], "cast": [{"who": "me", "x": -1.8, "z": -0.8, "still": true, "set": {"cd": 0.6}}, {"who": "brute", "foe": true, "x": 3.1, "z": 0.8, "spec": {"spd": 3.0}, "dmg": 0.1, "life": 5.0}]},
	# the spears are set again for the next blow, and the next: 5 seconds are too long here
	"h_earthA": {"secs": 3.6, "shows": ["spears", [0, "spearT"]], "do": [{"at": 1.3, "who": 0, "set": {"spearT": 0.1}}, {"at": 2.4, "who": 0, "set": {"spearT": 0.1}}],
		"cast": [{"who": "me", "x": -1.8, "z": -0.8, "still": true, "set": {"cd": 0.6}}, {"who": "brute", "foe": true, "x": 3.1, "z": 0.8, "spec": {"spd": 3.0}, "dmg": 0.1, "life": 7.5}]},
	# as tough as each other, but the flyer takes double
	"h_earthB": {"secs": 2.8, "shows": [[2, "dead"]], "cast": [{"who": "me", "x": -1.6, "z": -1.8, "still": true, "set": {"spearOn": false}}, {"who": "h_earth", "x": -1.6, "z": 1.9, "still": true, "dmg": 0.0615, "set": {"cd": 0.45}},
		{"who": "flyer", "foe": true, "x": 1.4, "z": -1.8, "still": true, "life": 3.9}, {"who": "dummy", "x": 1.4, "z": 1.9, "life": 1.95}]},

	"h_light": {"secs": 3.6, "shows": ["consecrate", [1, "consT"]], "cast": [{"who": "me", "x": -0.8, "z": -1.7, "set": {"consCd": 1.0}}, {"who": "h_earth", "x": -0.8, "z": 1.7, "life": 20.0},
		{"who": "skeleton", "foe": true, "x": 1.6, "z": -1.7, "dmg": 0.3, "life": 16.0, "spec": {"ivl": 0.6}}, {"who": "skeleton", "foe": true, "x": 1.6, "z": 1.7, "dmg": 0.3, "life": 16.0, "spec": {"ivl": 0.6}}]},
	# twice, so a tenth of their health shows
	"h_lightA": {"secs": 3.4, "shows": ["consecrate", [1, "consT"], [2, "consT"]], "do": [{"at": 1.9, "who": 0, "set": {"consCd": 0.0}}],
		"cast": [{"who": "me", "x": 0.2, "z": 0.0, "hp": 0.4, "still": true, "set": {"consCd": 0.7, "cd": 9.0}}, {"who": "h_earth", "x": -2.2, "z": -2.0, "life": 8.0, "hp": 0.15, "still": true}, {"who": "h_fire", "x": -2.4, "z": 1.6, "life": 4.0, "hp": 0.25, "still": true},
		{"who": "dummy", "x": 3.0, "z": 0.6}]},
	# the same blows, twice as hard once the pikeman beside it has fallen
	"h_lightB": {"secs": 3.8, "shows": [[0, "avengeT"], [2, "dead"]], "cast": [{"who": "me", "x": -1.2, "z": -1.8, "set": {"consCd": 9.0}}, {"who": "h_earth", "x": -1.0, "z": 1.8, "life": 6.0, "hp": 0.3},
		{"who": "dummy", "x": 1.1, "z": -1.8, "life": 5.0}, {"who": "skeleton", "foe": true, "x": 1.2, "z": 1.8, "dmg": 0.4, "life": 9.0, "still": true, "set": {"cd": 0.9}}]},
}
