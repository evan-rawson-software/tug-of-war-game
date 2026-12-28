# The unit stage's ability scenes for Beastkin (stage_scenes.gd says how to write one).
# towerDive makes a skeleton walk past my unit without a fight (dived: it doesn't announce that as an ability).
extends RefCounted

const PLAYS := {
	# skeletons walk through the fire the fox left behind it
	"b_fire": {"secs": 3.6, "shows": ["embertrail"], "cast": [{"who": "me", "x": -3.8, "z": -0.4, "set": {"trailD": 1.8}}, {"who": "dummy", "x": 1.8, "z": -1.2},
		{"who": "skeleton", "foe": true, "x": 2.6, "z": 1.2, "life": 1.3, "spec": {"spd": 2.8, "at": "Heavy", "towerDive": true}, "set": {"dived": true}},
		{"who": "skeleton", "foe": true, "x": 4.0, "z": 0.6, "life": 1.3, "spec": {"spd": 2.8, "at": "Heavy", "towerDive": true}, "set": {"dived": true}}]},
	# the second one walks in when an ordinary trail would be out
	"b_fireA": {"secs": 4.8, "shows": ["embertrail"], "cast": [{"who": "me", "x": -3.8, "z": -0.4, "set": {"trailD": 1.8}}, {"who": "dummy", "x": 1.8, "z": -1.2, "life": 12},
		{"who": "skeleton", "foe": true, "x": 2.2, "z": 1.2, "life": 0.8, "spec": {"spd": 2.8, "at": "Heavy", "towerDive": true}, "set": {"dived": true}},
		{"who": "skeleton", "foe": true, "x": 3.8, "z": 0.9, "life": 0.8, "spec": {"spd": 0.0, "at": "Heavy", "towerDive": true}, "set": {"dived": true}}],
		"do": [{"at": 1.7, "who": 3, "set": {"spd": 3.2}}]},
	"b_fireB": {"secs": 3.6, "shows": ["embertrail"], "cast": [{"who": "me", "x": -0.4, "z": 0.2, "hp": 0.4},
		{"who": "skeleton", "foe": true, "still": true, "x": 1.3, "z": -1.1, "life": 1.4, "dmg": 0.25, "set": {"cd": 0.5}, "spec": {"at": "Heavy"}},
		{"who": "skeleton", "foe": true, "still": true, "x": 1.0, "z": 1.6, "life": 1.2, "dmg": 0.25, "set": {"cd": 0.9}, "spec": {"at": "Heavy"}}]},
	"b_frost": {"secs": 3.0, "shows": ["trample", [1, "slowT"]], "cast": [{"who": "me", "x": -3.2, "z": -0.7},
		{"who": "skeleton", "foe": true, "x": 2.0, "z": 0.8, "life": 5, "spec": {"spd": 3.6, "towerDive": true}, "set": {"dived": true}}, {"who": "skeleton", "foe": true, "x": 3.4, "z": 1.4, "life": 5, "spec": {"spd": 3.6, "towerDive": true}, "set": {"dived": true}}, {"who": "skeleton", "foe": true, "x": 4.6, "z": 0.6, "life": 5, "spec": {"spd": 3.6, "towerDive": true}, "set": {"dived": true}}]},
	"b_frostA": {"secs": 3.0, "shows": ["trample", [1, "frozenT"]], "cast": [{"who": "me", "x": -3.2, "z": -0.7},
		{"who": "skeleton", "foe": true, "x": 2.0, "z": 0.8, "life": 5, "spec": {"spd": 3.6, "towerDive": true}, "set": {"dived": true}}, {"who": "skeleton", "foe": true, "x": 4.6, "z": 0.6, "life": 5, "spec": {"spd": 3.6, "towerDive": true}, "set": {"dived": true}}]},
	# each falls to the hooves alone
	"b_frostB": {"secs": 3.0, "shows": ["trample"], "cast": [{"who": "me", "x": -3.2, "z": -1.2, "set": {"cd": 9.0}},
		{"who": "skeleton", "foe": true, "still": true, "x": 0.8, "z": 1.2, "life": 0.7}, {"who": "skeleton", "foe": true, "still": true, "x": 2.4, "z": 1.9, "life": 0.7}, {"who": "skeleton", "foe": true, "still": true, "x": 3.8, "z": 0.8, "life": 0.7}]},
	# the same flock and the same dummy: only Murder of crows brings it down
	"b_storm": {"secs": 3.5, "shows": ["mob"], "cast": [{"who": "me", "x": -4.0, "z": 0.0}, {"who": "me", "x": -2.4, "z": -2.0}, {"who": "me", "x": -0.6, "z": -2.8},
		{"who": "dummy", "x": 0.8, "z": 1.6, "life": 7.6}]},
	"b_stormA": {"secs": 3.5, "shows": ["mob"], "cast": [{"who": "me", "x": -4.0, "z": 0.0}, {"who": "me", "x": -2.4, "z": -2.0}, {"who": "me", "x": -0.6, "z": -2.8},
		{"who": "dummy", "x": 0.8, "z": 1.6, "life": 7.6}]},
	# blindP: the archer's first shot hits; pecked, it misses every one here, not one in five, or nobody would see it
	"b_stormB": {"secs": 3.4, "shows": [[1, "blindT"]], "cast": [{"who": "me", "x": -2.4, "z": -0.6, "set": {"cd": 0.8}},
		{"who": "archer", "foe": true, "still": true, "x": 1.2, "z": 0.6, "life": 10, "dmg": 0.35, "spec": {"ivl": 0.8}, "set": {"cd": 0.3, "blindP": 0.5}}]},
	"b_earth": {"secs": 4.0, "shows": ["dig", "surface"], "cast": [{"who": "me", "x": -4.4, "z": 0.2},
		{"who": "dummy", "x": -0.2, "z": -1.4}, {"who": "dummy", "x": -0.2, "z": 1.6}, {"who": "archer", "foe": true, "still": true, "x": 5.2, "z": 0.2, "life": 3}]},
	"b_earthA": {"secs": 3.8, "shows": ["surface", [2, "stunT"]], "cast": [{"who": "me", "x": -4.2, "z": 0.2},
		{"who": "dummy", "x": -0.2, "z": 0.2}, {"who": "skeleton", "foe": true, "still": true, "x": 3.8, "z": -1.9, "life": 6}, {"who": "skeleton", "foe": true, "still": true, "x": 5.4, "z": 0.2, "life": 6}, {"who": "skeleton", "foe": true, "still": true, "x": 4.0, "z": 2.1, "life": 6}]},
	# hurt already: its bar stays where it is while the shield takes the blows
	"b_earthB": {"secs": 4.0, "shows": ["surface", [0, "shield"]], "cast": [{"who": "me", "x": -4.2, "z": 0.2, "hp": 0.6},
		{"who": "dummy", "x": -0.2, "z": 0.2}, {"who": "skeleton", "foe": true, "still": true, "x": 5.0, "z": -1.4, "life": 4, "dmg": 0.14}, {"who": "skeleton", "foe": true, "still": true, "x": 4.4, "z": 2.0, "life": 4, "dmg": 0.14}]},
	# the pounce takes two thirds of each one's health, the blow after it a third
	"b_shadow": {"secs": 3.7, "shows": ["pounce", [0, "vanishT"]], "cast": [{"who": "me", "x": -2.8, "z": -0.6}, {"who": "dummy", "x": 0.2, "z": 0.9, "life": 3}, {"who": "dummy", "x": 3.2, "z": -0.8, "life": 3}]},
	# it doesn't walk here: what brings it there is the leap
	"b_shadowA": {"secs": 2.4, "shows": ["pounce"], "cast": [{"who": "me", "still": true, "x": -4.0, "z": 0.0, "set": {"cd": 0.7}}, {"who": "dummy", "x": 1.4, "z": 1.2, "life": 2}, {"who": "dummy", "x": 4.6, "z": -1.2, "life": 2}]},
	"b_shadowB": {"secs": 2.1, "shows": ["pounce"], "cast": [{"who": "me", "x": -2.8, "z": -0.6}, {"who": "dummy", "x": 0.2, "z": 0.9, "life": 3}, {"who": "dummy", "x": 3.2, "z": -0.8, "life": 3}]},
}
