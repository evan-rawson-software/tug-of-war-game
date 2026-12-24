# The unit stage's ability scenes for Demons (stage_scenes.gd says how to write one).
extends RefCounted

const PLAYS := {
	"de_frost": {"secs": 3.0, "shows": [[1, "slowT"]], "cast": [{"who": "me", "x": -4.4, "z": 0.8}, {"who": "skeleton", "x": 3.4, "z": 1.6, "foe": true, "life": 8, "spec": {"spd": 3}}, {"who": "skeleton", "x": 3.4, "z": -1.6, "foe": true, "life": 8, "spec": {"spd": 3}}]},
	# its next hit is the 4th
	"de_frostA": {"secs": 3.0, "shows": [[1, "frozenT"]], "cast": [{"who": "me", "x": -4.4, "z": 0.8, "set": {"nh": 3}}, {"who": "skeleton", "x": 3.4, "z": 1.6, "foe": true, "life": 8, "spec": {"spd": 3}}, {"who": "skeleton", "x": 3.4, "z": -1.6, "foe": true, "life": 8, "spec": {"spd": 3}}]},
	"de_frostB": {"secs": 4.0, "shows": ["pierce"], "cast": [{"who": "me", "x": -3.8, "z": -0.5}, {"who": "dummy", "x": 2.0, "z": 0.3, "life": 1.6}, {"who": "dummy", "x": 4.8, "z": 0.7, "life": 1}]},
	# faster than in battle, so its sparks and its damage can be seen to grow
	"de_storm": {"secs": 4.2, "shows": [[0, "ramp"], [2, "hit"]], "cast": [{"who": "me", "x": -3.7, "z": -0.4, "still": true, "spec": {"ivl": 0.9}}, {"who": "dummy", "x": 3.0, "z": 0.2, "life": 9.1}, {"who": "dummy", "x": 3.6, "z": 2.8, "life": 9.1}, {"who": "dummy", "x": 3.2, "z": -2.4, "life": 9.1}]},
	# it comes in with last round's build-up: one blow is enough
	"de_stormA": {"secs": 2.6, "shows": [[0, "ramp"], [2, "hit"]], "cast": [{"who": "me", "x": -3.7, "z": -0.4, "still": true, "set": {"ramp": 10}}, {"who": "dummy", "x": 3.0, "z": 0.2, "life": 4}, {"who": "dummy", "x": 3.6, "z": 2.8, "life": 4}, {"who": "dummy", "x": 3.2, "z": -2.4, "life": 4}]},
	# two of them under the same fire, one of them built up
	"de_stormB": {"secs": 3.6, "shows": [[2, "atk"], [0, "hit"]], "view": [{"x": -2.8, "z": -2.3, "y": 3.4}], "cast": [{"who": "me", "x": -2.4, "z": 2.3, "set": {"ramp": 10}}, {"who": "me", "x": -2.8, "z": -2.3}, {"who": "archer", "x": 3.4, "z": 2.0, "foe": true, "still": true, "dmg": 0.25, "life": 40}, {"who": "archer", "x": 3.0, "z": -2.0, "foe": true, "still": true, "dmg": 0.25, "life": 40}]},
	# everybody in a picture with the tower is within its reach, so the Gargoyle is held back by hand for a moment
	"de_earth": {"secs": 3.6, "siege": true, "shows": ["gdive", [0, "towerHit"]], "do": [{"at": 0.9, "who": 0, "set": {"spd": 7.0, "trTowerDive": true}}], "cast": [{"who": "me", "x": -3.6, "z": -1.2, "spec": {"spd": 0}, "set": {"trTowerDive": false}},
		{"who": "skeleton", "x": -0.6, "z": 1.2, "still": true, "dmg": 0.05}, {"who": "dummy", "x": 1.6, "z": 1.6}, {"who": "dummy", "x": 2.2, "z": -1.2}]},
	"de_earthA": {"secs": 3.8, "siege": true, "shows": ["gdive", [0, "hit"]], "do": [{"at": 1.9, "who": 0, "set": {"spd": 7.0, "trTowerDive": true}}], "cast": [{"who": "me", "x": -3.6, "z": -1.0, "spec": {"spd": 0}, "set": {"trTowerDive": false}},
		{"who": "archer", "x": 1.4, "z": 1.8, "foe": true, "still": true, "dmg": 0.12, "spec": {"ivl": 0.7}}, {"who": "archer", "x": 2.4, "z": -0.8, "foe": true, "still": true, "dmg": 0.12, "spec": {"ivl": 0.7}}]},
	"de_earthB": {"secs": 3.4, "siege": true, "shows": ["gdive", [0, "towerHit"]], "cast": [{"who": "me", "x": -1.0, "z": -0.8}, {"who": "skeleton", "x": 1.0, "z": 1.2, "still": true, "dmg": 0.05}, {"who": "dummy", "x": 3.2, "z": 1.4}]},
	# the foes come closer than they would (a shorter reach, narrower bodies), so that they step in
	"de_shadow": {"secs": 3.4, "shows": ["snare", "snap", [1, "stunT"]], "cast": [{"who": "me", "x": -1.6, "z": 0.4, "still": true, "dmg": 0.02}, {"who": "skeleton", "x": 3.6, "z": 0.7, "foe": true, "life": 9, "dmg": 0.05, "spec": {"spd": 4, "rng": 0.9}, "set": {"rad": 0.25}}]},
	"de_shadowA": {"secs": 3.6, "shows": ["snare", "snap", [1, "stunT"], [2, "stunT"], [3, "stunT"]], "cast": [{"who": "me", "x": -1.6, "z": 0.2, "still": true, "dmg": 0.02}, {"who": "skeleton", "x": 3.4, "z": 0.4, "foe": true, "life": 9, "dmg": 0.05, "spec": {"spd": 4, "rng": 0.9}, "set": {"rad": 0.25}},
		{"who": "skeleton", "x": 3.9, "z": 1.7, "foe": true, "life": 9, "dmg": 0.05, "spec": {"spd": 4, "rng": 0.9}, "set": {"rad": 0.25}}, {"who": "skeleton", "x": 3.9, "z": -1.2, "foe": true, "life": 9, "dmg": 0.05, "spec": {"spd": 4, "rng": 0.9}, "set": {"rad": 0.25}}]},
	"de_shadowB": {"secs": 3.4, "shows": [[0, "kills"]], "cast": [{"who": "me", "x": -1.0, "z": 0.0, "hp": 0.15, "still": true}, {"who": "dummy", "x": 0.2, "z": 1.9, "life": 1}, {"who": "dummy", "x": 1.2, "z": 0.0, "life": 1}, {"who": "dummy", "x": 0.0, "z": -1.9, "life": 1}]},
	# he throws only once the lines have met: a skeleton of theirs stands in his way. The archer behind it is the one he wants
	"de_light": {"secs": 3.2, "shows": ["hook", "hooked", [2, "dragged"]], "cast": [{"who": "me", "x": -4.4, "z": 0.4, "spec": {"spd": 3}}, {"who": "skeleton", "x": -0.4, "z": 2.2, "foe": true, "still": true, "dmg": 0.02, "life": 14}, {"who": "archer", "x": 5.0, "z": -0.8, "foe": true, "still": true, "dmg": 0.02, "life": 3}]},
	# one, and the next once the hook is back (the wait is cut short)
	"de_lightA": {"secs": 4.6, "shows": ["hook", [2, "dragged"], [3, "dragged"]], "do": [{"at": 2.2, "who": 0, "set": {"hookCd": 0.06}}], "cast": [{"who": "me", "x": -4.4, "z": 0.4, "spec": {"spd": 3}}, {"who": "skeleton", "x": -0.4, "z": 2.4, "foe": true, "still": true, "dmg": 0.02, "life": 20}, {"who": "archer", "x": 4.4, "z": -1.4, "foe": true, "still": true, "dmg": 0.02, "life": 2}, {"who": "archer", "x": 5.6, "z": 1.0, "foe": true, "still": true, "dmg": 0.02, "life": 1.9}]},
	"de_lightB": {"secs": 3.6, "shows": ["hooked", [2, "stunT"]], "cast": [{"who": "me", "x": -4.4, "z": 0.4, "spec": {"spd": 3}}, {"who": "skeleton", "x": -0.4, "z": 2.2, "foe": true, "still": true, "dmg": 0.02, "life": 14}, {"who": "archer", "x": 5.0, "z": -0.8, "foe": true, "still": true, "dmg": 0.02, "life": 6}]},
}
