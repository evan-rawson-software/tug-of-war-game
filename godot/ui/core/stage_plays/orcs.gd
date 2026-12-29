# The unit stage's ability scenes for Orcs (stage_scenes.gd says how to write one).
extends RefCounted

const PLAYS := {
	"o_fire": {"secs": 3.5, "shows": ["fling", [2, "hit"]], "cast": [
		{"who": "me", "still": true, "x": -4.2, "z": -0.6, "set": {"atk": 1}}, {"who": "dummy", "x": 3.8, "z": 1.0, "life": 3.0}, {"who": "dummy", "x": 4.3, "z": -1.3, "life": 3.0}]},
	"o_fireA": {"secs": 3.3, "shows": ["fling"], "cast": [
		{"who": "me", "still": true, "x": -4.2, "z": -0.6, "set": {"atk": 1}}, {"who": "brute", "foe": true, "still": true, "x": 4.0, "z": 0.2, "dmg": 0.012, "life": 1.25}]},
	"o_fireB": {"secs": 3.6, "shows": ["burst"], "cast": [
		{"who": "me", "x": -3.9, "z": -0.8}, {"who": "dummy", "x": 3.2, "z": -0.3, "life": 2.4}, {"who": "dummy", "x": 3.8, "z": 1.6, "life": 2.4}]},
	"o_frost": {"secs": 3.0, "shows": ["howl", [1, "howlT"]], "cast": [
		{"who": "me", "still": true, "x": -1.5, "z": 0.0, "set": {"howlCd": 0.3}}, {"who": "me", "still": true, "x": 3.0, "z": 0.8, "set": {"howlCd": 9.0}}, {"who": "dummy", "x": 0.75, "z": 0.4, "life": 10.0}]},
	"o_frostA": {"secs": 3.0, "shows": ["howl", [1, "howlT"], [2, "howlT"]], "cast": [
		{"who": "me", "still": true, "x": -1.5, "z": -0.2, "set": {"howlCd": 0.3}}, {"who": "brute", "still": true, "x": 3.0, "z": 0.8, "dmg": 0.05}, {"who": "archer", "still": true, "x": 0.8, "z": 3.4, "dmg": 0.05},
		{"who": "dummy", "x": 0.75, "z": 0.3, "life": 10.0}]},
	# two run for the tower (towerDive: they fight nobody on their way); the bitten one falls behind
	"o_frostB": {"secs": 2.9, "shows": [[1, "slowT"]], "cast": [
		{"who": "me", "x": 0.6, "z": -2.4, "set": {"howlCd": 9.0}}, {"who": "archer", "foe": true, "x": 3.4, "z": -0.8, "life": 14.0, "spec": {"towerDive": true, "spd": 3.0}, "set": {"dived": true}},
		{"who": "archer", "foe": true, "x": 3.4, "z": 1.8, "life": 14.0, "spec": {"towerDive": true, "spd": 3.0}, "set": {"dived": true}}], "view": [{"x": -4.6, "z": 1.8}]},
	"o_storm": {"secs": 3.2, "shows": ["harpoon"], "cast": [
		{"who": "me", "x": -3.1, "z": -0.6, "set": {"harpN": 1}}, {"who": "flyer", "foe": true, "still": true, "x": 3.0, "z": 0.6, "life": 7.0}]},
	"o_stormA": {"secs": 3.2, "shows": [[1, "hit"]], "cast": [
		{"who": "me", "x": -3.1, "z": -0.6}, {"who": "dummy", "x": 3.0, "z": 0.7, "life": 6.0, "spec": {"at": "Unarmored"}}]},
	"o_stormB": {"secs": 3.4, "shows": [[1, "pinT"]], "cast": [
		{"who": "me", "x": -3.1, "z": -1.2}, {"who": "flyer", "foe": true, "still": true, "x": 3.0, "z": 0.2, "life": 10.0}, {"who": "brute", "x": 0.9, "z": 1.2, "dmg": 0.1, "still": true}]},
	"o_earth": {"secs": 3.4, "shows": [[0, "growth"]], "cast": [
		{"who": "me", "still": true, "x": -0.8, "z": 0.2, "set": {"growth": 0.3}}, {"who": "dummy", "x": 1.0, "z": -1.2, "life": 0.9}, {"who": "dummy", "x": 1.4, "z": 0.6, "life": 0.9}, {"who": "dummy", "x": 0.1, "z": 2.3, "life": 0.9}]},
	# the first one makes the kills, and all three glow
	"o_earthA": {"secs": 3.4, "shows": [[0, "growth"], [1, "growth"], [2, "growth"]], "cast": [
		{"who": "me", "still": true, "x": 0.4, "z": 0.0, "set": {"growth": 0.3}}, {"who": "me", "still": true, "x": -2.4, "z": -1.7, "set": {"growth": 0.3}}, {"who": "me", "still": true, "x": -2.4, "z": 1.9, "set": {"growth": 0.3}},
		{"who": "dummy", "x": 2.0, "z": -1.4, "life": 0.9}, {"who": "dummy", "x": 2.6, "z": 0.4, "life": 0.9}, {"who": "dummy", "x": 1.2, "z": 2.1, "life": 0.9}]},
	"o_earthB": {"secs": 3.4, "shows": [[0, "kills"]], "cast": [
		{"who": "me", "still": true, "x": 0.0, "z": -0.2, "hp": 0.3}, {"who": "me", "still": true, "x": -2.6, "z": 0.8, "hp": 0.3},
		{"who": "dummy", "x": 1.6, "z": -1.6, "life": 0.9}, {"who": "dummy", "x": 2.2, "z": 0.5, "life": 0.9}, {"who": "dummy", "x": 0.7, "z": 2.0, "life": 0.9}]},
	"o_shadow": {"secs": 3.4, "shows": ["snipe", [2, "hit"]], "cast": [
		{"who": "me", "still": true, "x": -3.7, "z": -0.8}, {"who": "dummy", "x": 0.4, "z": 1.2}, {"who": "archer", "foe": true, "still": true, "x": 3.6, "z": -0.4, "life": 5.0, "spec": {"at": "Light"}}]},
	"o_shadowA": {"secs": 3.6, "shows": [[0, "kills"]], "cast": [
		{"who": "me", "still": true, "x": -3.7, "z": -1.4}, {"who": "me", "still": true, "x": -3.5, "z": 1.4, "set": {"cd": 0.5}}, {"who": "dummy", "x": 0.4, "z": -1.4, "life": 0.4},
		{"who": "dummy", "x": 0.8, "z": 1.4, "life": 0.4}, {"who": "dummy", "x": 3.4, "z": 0.2, "life": 9.0, "spec": {"at": "Light"}}]},
	# one dart, and the poison finishes the dummy
	"o_shadowB": {"secs": 3.6, "view": [{"x": 4.8, "z": 0.7}], "shows": [[1, "dotT"]], "cast": [
		{"who": "me", "still": true, "spec": {"ivl": 9.0}, "x": -3.4, "z": -0.7}, {"who": "dummy", "x": 3.2, "z": 0.7, "life": 4.0, "hp": 0.62, "spec": {"at": "Light"}}]},
	"o_light": {"secs": 3.2, "shows": ["bristle"], "cast": [
		{"who": "me", "still": true, "x": -1.0, "z": -0.6, "set": {"bristleCd": 0.2, "cd": 9.0}}, {"who": "brute", "foe": true, "x": 0.9, "z": 1.0, "dmg": 0.25, "life": 1.6, "set": {"cd": 0.6}}]},
	"o_lightA": {"secs": 3.0, "shows": ["bristle"], "cast": [
		{"who": "me", "still": true, "x": 0.0, "z": -0.8, "set": {"bristleCd": 0.2, "cd": 9.0}}, {"who": "brute", "foe": true, "x": 2.1, "z": 0.4, "dmg": 0.25, "life": 1.4, "set": {"cd": 0.7}},
		{"who": "brute", "foe": true, "x": -1.2, "z": 1.3, "dmg": 0.25, "life": 1.4, "set": {"cd": 1.3}}]},
	# the hurt Grunt stands nearer, yet every arrow goes to the Ironhide
	"o_lightB": {"secs": 3.4, "shows": [[0, "hit"]], "cast": [
		{"who": "me", "still": true, "x": -3.4, "z": -1.2}, {"who": "brute", "still": true, "x": -0.4, "z": 2.6, "hp": 0.25},
		{"who": "archer", "foe": true, "still": true, "x": 3.2, "z": -1.4, "dmg": 0.12, "life": 12.0, "set": {"cd": 0.4}}, {"who": "archer", "foe": true, "still": true, "x": 3.5, "z": 1.4, "dmg": 0.12, "life": 12.0, "set": {"cd": 0.8}}]},
}
