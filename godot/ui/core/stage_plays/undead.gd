# The unit stage's ability scenes for Undead (stage_scenes.gd says how to write one).
extends RefCounted

const PLAYS := {
	"u_fire": {"secs": 2.8, "shows": ["cinder"], "view": [{"x": -0.8, "z": -2.0, "y": 3.2}], "do": [{"at": 1.0, "who": 0, "kill": true, "by": 1}], "cast": [{"who": "me", "x": -1.4, "z": 0.6, "hp": 0.5},
		{"who": "e_shadow", "x": 0.8, "z": 0.0, "foe": true, "still": true, "dmg": 0.12, "life": 9}, {"who": "dummy", "x": 0.0, "z": 2.8, "life": 9}, {"who": "dummy", "x": -0.8, "z": -2.0, "life": 9}]},
	"u_fireA": {"secs": 2.8, "shows": ["cinder"], "do": [{"at": 1.0, "who": 0, "kill": true, "by": 1}], "cast": [{"who": "me", "x": -1.4, "z": 0.6, "hp": 0.5},
		{"who": "e_shadow", "x": 0.8, "z": 0.0, "foe": true, "still": true, "dmg": 0.12, "life": 3.5}, {"who": "dummy", "x": 2.0, "z": 3.0, "life": 3.5}, {"who": "dummy", "x": 0.6, "z": -3.0, "life": 3.5}]},
	"u_fireB": {"secs": 4.0, "shows": ["cinder", [1, "blindT"], [2, "blindT"]], "do": [{"at": 0.8, "who": 0, "kill": true, "by": 1}], "cast": [{"who": "me", "x": 1.2, "z": 0.2, "hp": 0.4},
		{"who": "archer", "x": 3.2, "z": 1.5, "foe": true, "still": true, "dmg": 0.1, "life": 7}, {"who": "archer", "x": 3.2, "z": -1.5, "foe": true, "still": true, "dmg": 0.1, "life": 7}, {"who": "skeleton", "x": -3.4, "z": 0.0, "still": true, "life": 9}]},
	# little health, so that what each blow gives back can be seen on its bar
	"u_storm": {"secs": 3.8, "shows": ["drain"], "view": [{"x": -1.1, "z": -0.6, "y": 3.3}], "cast": [{"who": "me", "x": -1.1, "z": -0.6, "hp": 0.2, "spec": {"hp": 30}}, {"who": "dummy", "x": 1.1, "z": 0.6}]},
	"u_stormA": {"secs": 3.8, "shows": ["drain"], "view": [{"x": -1.1, "z": -0.6, "y": 3.3}], "cast": [{"who": "me", "x": -1.1, "z": -0.6, "hp": 0.1, "spec": {"hp": 100}}, {"who": "dummy", "x": 1.1, "z": 0.6}]},
	# the priest heals its friend until the Wight has struck; after that no beam comes
	"u_stormB": {"secs": 4.4, "shows": ["mend", [1, "witherT"]], "do": [{"at": 1.3, "who": 0, "set": {"spd": 5.5}}], "cast": [{"who": "me", "x": -3.2, "z": 0.2, "spec": {"spd": 0}}, {"who": "e_shadow", "x": 1.0, "z": 0.8, "foe": true, "still": true, "life": 9, "hp": 0.2},
		{"who": "caster", "x": 3.6, "z": -1.4, "foe": true, "still": true, "dmg": 0.06, "spec": {"heal": true, "ivl": 0.6}}]},
	"u_earth": {"secs": 3.8, "shows": ["grave"], "cast": [{"who": "me", "x": -4.2, "z": -0.6}, {"who": "dummy", "x": 3.0, "z": 1.4, "life": 1}, {"who": "dummy", "x": 4.8, "z": -0.9, "life": 3}]},
	# a skeleton's burst is small beside the shot, so the dummies it is to fell have very little life
	"u_earthA": {"secs": 3.6, "shows": ["grave", "cinder"], "view": [{"x": 7.4, "z": 2.8}], "cast": [{"who": "me", "x": -4.2, "z": -0.6}, {"who": "dummy", "x": 2.0, "z": 1.4, "life": 1}, {"who": "e_shadow", "x": 5.4, "z": 0.4, "foe": true, "still": true, "life": 0.4, "dmg": 0.3, "set": {"cd": 1.6}},
		{"who": "dummy", "x": 5.6, "z": 2.6, "life": 0.19}, {"who": "dummy", "x": 5.1, "z": -1.2, "life": 0.19}]},
	"u_earthB": {"secs": 3.6, "shows": ["burst"], "cast": [{"who": "me", "x": -4.2, "z": -0.6}, {"who": "dummy", "x": 3.0, "z": 1.5, "life": 1.6}, {"who": "dummy", "x": 3.6, "z": -0.8, "life": 1.1}]},
	"u_shadow": {"secs": 3.8, "shows": ["harvest"], "cast": [{"who": "me", "x": -3.0, "z": -1.2, "still": true}, {"who": "dummy", "x": 2.4, "z": 1.0, "life": 2}, {"who": "dummy", "x": 3.0, "z": -1.4, "life": 6}, {"who": "me", "x": -4.4, "z": 1.6, "at": 1.4}]},
	"u_shadowA": {"secs": 2.9, "shows": ["harvest"], "cast": [{"who": "me", "x": -3.0, "z": -1.2, "still": true}, {"who": "me", "x": -3.0, "z": 1.6, "still": true}, {"who": "dummy", "x": 2.2, "z": 2.0, "life": 2}, {"who": "dummy", "x": 2.4, "z": -1.6, "life": 2}, {"who": "dummy", "x": 3.0, "z": 0.2, "life": 4}]},
	"u_shadowB": {"secs": 4.0, "shows": [[1, "atk"]], "cast": [{"who": "me", "x": -2.6, "z": 0.0}, {"who": "archer", "x": 3.0, "z": 1.7, "foe": true, "still": true, "dmg": 0.12, "life": 20}, {"who": "archer", "x": 3.0, "z": -1.7, "foe": true, "still": true, "dmg": 0.12, "life": 20}]},
	"u_light": {"secs": 3.4, "shows": ["mend"], "cast": [{"who": "me", "x": -3.4, "z": -0.8}, {"who": "skeleton", "x": 0.6, "z": 1.2, "hp": 0.15, "still": true}, {"who": "dummy", "x": 3.0, "z": 0.8}]},
	"u_lightA": {"secs": 3.4, "shows": ["mend"], "view": [{"x": 0.2, "z": -2.2, "y": 3.0}], "cast": [{"who": "me", "x": -3.6, "z": -0.2}, {"who": "skeleton", "x": 0.2, "z": 2.6, "hp": 0.15, "life": 3, "still": true}, {"who": "skeleton", "x": 1.0, "z": 0.2, "hp": 0.2, "life": 3, "still": true},
		{"who": "skeleton", "x": 0.2, "z": -2.2, "hp": 0.25, "life": 3, "still": true}, {"who": "dummy", "x": 3.4, "z": 0.4}]},
	# both friends strike equally hard until one is healed: its dummy falls a blow earlier
	"u_lightB": {"secs": 3.8, "shows": [[1, "riteT"]], "cast": [{"who": "me", "x": -3.6, "z": 0.0}, {"who": "skeleton", "x": 0.0, "z": 2.2, "hp": 0.4, "life": 4, "still": true, "dmg": 0.2, "set": {"cd": 0.6}}, {"who": "dummy", "x": 2.2, "z": 2.4, "life": 5.2},
		{"who": "skeleton", "x": 0.0, "z": -2.0, "still": true, "dmg": 0.2, "set": {"cd": 0.6}}, {"who": "dummy", "x": 2.2, "z": -1.8, "life": 5.2}, {"who": "dummy", "x": 1.4, "z": 0.2}]},
}
