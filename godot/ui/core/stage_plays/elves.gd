# The unit stage's ability scenes for Elves (stage_scenes.gd says how to write one).
extends RefCounted

# Where one blow has to be seen working after it (Burn, Bleed), my unit strikes only once (ivl 9).
const PLAYS := {
	# one hit, and the fire finishes the dummy
	"e_fire": {"secs": 3.6, "view": [{"x": 4.8, "z": 0.7}], "shows": [[1, "burnT"]], "cast": [
		{"who": "me", "still": true, "spec": {"ivl": 9.0}, "x": -3.4, "z": -0.7}, {"who": "dummy", "x": 3.2, "z": 0.7, "life": 2.0, "hp": 0.44, "spec": {"at": "Unarmored"}}]},
	"e_fireA": {"secs": 3.6, "shows": ["blaze", [2, "hit"]], "cast": [
		{"who": "me", "still": true, "spec": {"ivl": 9.0}, "x": -3.6, "z": -1.0}, {"who": "dummy", "x": 2.6, "z": 0.0, "life": 2.0, "hp": 0.44, "spec": {"at": "Unarmored"}},
		{"who": "dummy", "x": 3.9, "z": 1.7, "life": 9}, {"who": "dummy", "x": 3.9, "z": -1.7, "life": 9}]},
	"e_fireB": {"secs": 3.8, "shows": ["burst"], "cast": [
		{"who": "me", "still": true, "x": -1.3, "z": 0.9}, {"who": "brute", "foe": true, "x": 1.1, "z": 0.0, "dmg": 0.3, "life": 1.4, "set": {"cd": 0.3}}]},
	"e_frost": {"secs": 3.4, "shows": ["dive"], "cast": [
		{"who": "me", "x": -3.8, "z": 1.2}, {"who": "brute", "x": -3.6, "z": -1.4, "spec": {"spd": 3.0}}, {"who": "dummy", "x": 1.5, "z": -1.4},
		{"who": "archer", "foe": true, "still": true, "x": 4.2, "z": 1.0, "life": 2.8}]},
	"e_frostA": {"secs": 3.0, "shows": [[1, "frozenT"]], "cast": [
		{"who": "me", "x": -2.8, "z": -0.6, "set": {"dived": true}}, {"who": "caster", "foe": true, "still": true, "x": 2.2, "z": 0.6, "life": 8.0}]},
	"e_frostB": {"secs": 3.2, "shows": [[2, "hit"]], "cast": [
		{"who": "me", "x": -3.0, "z": -0.4, "set": {"dived": true}}, {"who": "dummy", "x": 0.2, "z": 1.6},
		{"who": "flyer", "foe": true, "still": true, "x": 2.8, "z": -0.8, "life": 11.0}]},
	"e_storm": {"secs": 3.0, "shows": ["pierce"], "cast": [
		{"who": "me", "still": true, "x": -3.7, "z": -0.9}, {"who": "dummy", "x": 2.0, "z": 0.0, "spec": {"at": "Light"}}, {"who": "dummy", "x": 4.2, "z": 0.9, "spec": {"at": "Light"}}]},
	"e_stormA": {"secs": 3.0, "shows": ["pierce", [3, "hit"]], "cast": [
		{"who": "me", "x": -3.7, "z": -1.2}, {"who": "dummy", "x": 1.0, "z": -0.4, "spec": {"at": "Light"}},
		{"who": "dummy", "x": 2.9, "z": 0.5, "spec": {"at": "Light"}}, {"who": "dummy", "x": 4.8, "z": 1.4, "spec": {"at": "Light"}}]},
	# an archer walks up and falls before it is near enough to shoot back
	"e_stormB": {"secs": 3.4, "shows": [[1, "hit"]], "cast": [
		{"who": "me", "still": true, "x": -4.2, "z": -0.6}, {"who": "archer", "foe": true, "x": 4.6, "z": 0.6, "dmg": 0.2, "life": 5.5, "spec": {"rng": 5.0, "spd": 1.4, "at": "Light"}}]},
	# past the one in front to the archer behind him, whose arrow it dodges
	"e_shadow": {"secs": 3.6, "shows": ["blink", [0, "vanishT"], [0, "blinkCd"], [2, "hit"]], "cast": [
		{"who": "me", "x": -4.0, "z": -0.6}, {"who": "brute", "foe": true, "still": true, "x": 0.4, "z": 0.9, "dmg": 0.1, "life": 9.0},
		{"who": "archer", "foe": true, "still": true, "x": 4.0, "z": -0.4, "dmg": 0.3, "life": 6.0, "set": {"cd": 1.6}}]},
	# two plain cuts, then the bar drops twice as far
	"e_shadowA": {"secs": 3.2, "shows": ["execute"], "cast": [
		{"who": "me", "still": true, "x": -1.1, "z": -0.6}, {"who": "dummy", "x": 1.0, "z": 0.5, "life": 10.0, "hp": 0.48}]},
	# one cut, and the dummy bleeds to its end
	"e_shadowB": {"secs": 3.6, "shows": [[1, "dotT"]], "cast": [
		{"who": "me", "still": true, "spec": {"ivl": 9.0}, "x": -1.1, "z": -0.6}, {"who": "dummy", "x": 1.0, "z": 0.5, "life": 3.0, "hp": 0.385}]},
}
