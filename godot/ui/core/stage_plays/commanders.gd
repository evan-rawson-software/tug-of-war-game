# The unit stage's ability scenes for the commanders' own buildings (stage_scenes.gd says how to write one).
extends RefCounted

const PLAYS := {
	# Muster: five of them come in together, a line of dummies goes down
	"c_muster": {"secs": 3.6, "shows": [[0, "kills"], [2, "kills"]], "cast": [
		{"who": "me", "x": -1.6, "z": 0.1}, {"who": "me", "x": -2.6, "z": -1.5}, {"who": "me", "x": -2.4, "z": 1.8}, {"who": "me", "x": -4.0, "z": -0.6}, {"who": "me", "x": -4.1, "z": 1.1},
		{"who": "dummy", "x": 2.0, "z": 0.2, "life": 0.9}, {"who": "dummy", "x": 1.8, "z": -1.7, "life": 1.6}, {"who": "dummy", "x": 1.9, "z": 2.0, "life": 0.9}]},
	# War songs: two of them cut down what stood for four blows
	"c_musterA": {"secs": 3.6, "shows": [[0, "kills"]], "cast": [
		{"who": "me", "still": true, "x": -0.9, "z": -1.0, "set": {"cd": 0.3}}, {"who": "dummy", "x": 1.0, "z": -0.8, "life": 2.6},
		{"who": "me", "still": true, "x": -0.9, "z": 1.5, "set": {"cd": 0.55}}, {"who": "dummy", "x": 1.0, "z": 1.8, "life": 2.6}]},
	# Thick hides: archers shoot at them all the way, and they arrive
	"c_musterB": {"secs": 3.6, "shows": [[0, "hit"], [2, "kills"]], "cast": [
		{"who": "me", "x": -3.8, "z": -0.9}, {"who": "archer", "foe": true, "still": true, "x": 3.2, "z": -0.6, "dmg": 0.1, "life": 1.8, "set": {"cd": 0.3}},
		{"who": "me", "x": -4.2, "z": 1.3}, {"who": "archer", "foe": true, "still": true, "x": 3.4, "z": 1.6, "dmg": 0.1, "life": 0.9, "set": {"cd": 0.7}}]},
	# Tower song: her second hit is her sixth, and the tower's shot comes down on the dummy
	"c_spire": {"secs": 3.6, "view": [{"x": 3.2, "z": 0.7, "y": 3.4}], "shows": ["song", "tshot"], "cast": [
		{"who": "me", "still": true, "x": -3.2, "z": -0.7, "set": {"nh": 4}}, {"who": "dummy", "x": 3.2, "z": 0.7, "life": 14.0}]},
	# Chorus: two of them call it three times in the time one call took
	"c_spireA": {"secs": 4.0, "view": [{"x": 3.2, "z": 0.7, "y": 3.4}], "shows": ["song", "tshot"], "cast": [
		{"who": "me", "still": true, "x": -3.2, "z": -1.4, "set": {"nh": 3}}, {"who": "dummy", "x": 3.2, "z": 0.7, "life": 24.0},
		{"who": "me", "still": true, "x": -3.6, "z": 1.3, "set": {"nh": 2, "cd": 0.9}}]},
	# Echoing note: the second dummy, whom she never shoots at, is struck too
	"c_spireB": {"secs": 3.6, "view": [{"x": 3.2, "z": 0.7, "y": 3.4}], "shows": ["song", [2, "hit"]], "cast": [
		{"who": "me", "still": true, "x": -3.4, "z": -0.8, "set": {"nh": 4}}, {"who": "dummy", "x": 2.4, "z": -0.6, "life": 14.0}, {"who": "dummy", "x": 4.6, "z": 1.7, "life": 14.0}]},
	# Slumber: one wakes and walks off, and the next to wake is bigger
	"c_cradle": {"secs": 4.4, "view": [{"x": 3.4, "z": 0.0}], "shows": ["wake"], "do": [{"at": 0.1, "who": 0, "wake": 1}, {"at": 2.1, "who": 1, "wake": 5}], "cast": [
		{"who": "me", "x": -2.6, "z": -1.0, "set": {"nth": 1}}, {"who": "me", "x": -4.4, "z": 1.2, "at": 2.0, "set": {"nth": 5}}]},
	# Last tremor: it falls among them, and they stand dazed
	"c_cradleA": {"secs": 3.8, "shows": ["tremor", [1, "stunT"], [2, "stunT"], [3, "stunT"]], "do": [{"at": 1.0, "who": 0, "kill": true, "by": 1}], "cast": [{"who": "me", "still": true, "x": -0.6, "z": -0.2, "hp": 0.25},
		{"who": "skeleton", "foe": true, "still": true, "x": 1.9, "z": 0.2, "dmg": 0.02, "life": 6.0}, {"who": "skeleton", "foe": true, "still": true, "x": 1.2, "z": 2.4, "dmg": 0.02, "life": 6.0}, {"who": "skeleton", "foe": true, "still": true, "x": 1.3, "z": -2.2, "dmg": 0.02, "life": 6.0}]},
	# Deep sleep: the first Titan's blows and a later one's, on two dummies as tough as each other
	"c_cradleB": {"secs": 4.6, "shows": [[1, "kills"]], "cast": [
		{"who": "me", "still": true, "x": -1.3, "z": -2.0, "set": {"nth": 1}}, {"who": "me", "still": true, "x": -1.3, "z": 2.0, "dmg": 0.13, "set": {"nth": 5, "cd": 0.8}},
		{"who": "dummy", "x": 1.3, "z": -1.8, "life": 4.4}, {"who": "dummy", "x": 1.3, "z": 2.2, "life": 4.4}]},
}
