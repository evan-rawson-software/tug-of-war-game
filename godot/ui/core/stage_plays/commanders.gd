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
		{"who": "me", "still": true, "x": -3.2, "z": -0.7, "set": {"nh": 6}}, {"who": "dummy", "x": 3.2, "z": 0.7, "life": 14.0}]},
	# Chorus: two of them call it three times in the time one call took
	"c_spireA": {"secs": 4.0, "view": [{"x": 3.2, "z": 0.7, "y": 3.4}], "shows": ["song", "tshot"], "cast": [
		{"who": "me", "still": true, "x": -3.2, "z": -1.4, "set": {"nh": 4}}, {"who": "dummy", "x": 3.2, "z": 0.7, "life": 24.0},
		{"who": "me", "still": true, "x": -3.6, "z": 1.3, "set": {"nh": 3, "cd": 0.9}}]},
	# Echoing note: the second dummy, whom she never shoots at, is struck too
	"c_spireB": {"secs": 3.6, "view": [{"x": 3.2, "z": 0.7, "y": 3.4}], "shows": ["song", [2, "hit"]], "cast": [
		{"who": "me", "still": true, "x": -3.4, "z": -0.8, "set": {"nh": 6}}, {"who": "dummy", "x": 2.4, "z": -0.6, "life": 14.0}, {"who": "dummy", "x": 4.6, "z": 1.7, "life": 14.0}]},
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
	# Mass grave: three of them fall to a brute, and seven come after them
	"c_grave": {"secs": 4.0, "view": [{"x": -4.6, "z": 0.0}], "shows": [[4, "atk"], [5, "atk"]],
		"do": [{"at": 0.7, "who": 0, "kill": true, "by": 3}, {"at": 0.95, "who": 1, "kill": true, "by": 3}, {"at": 1.2, "who": 2, "kill": true, "by": 3}], "cast": [
		{"who": "me", "still": true, "x": -0.2, "z": 0.2}, {"who": "me", "still": true, "x": 0.1, "z": -1.4}, {"who": "me", "still": true, "x": 0.1, "z": 1.8},
		{"who": "brute", "foe": true, "still": true, "x": 2.0, "z": 0.2, "dmg": 0.1, "life": 22.0},
		{"who": "me", "x": -3.4, "z": 0.2, "at": 2.0}, {"who": "me", "x": -3.6, "z": -1.2, "at": 2.0}, {"who": "me", "x": -3.6, "z": 1.6, "at": 2.0}, {"who": "me", "x": -4.6, "z": -0.5, "at": 2.0},
		{"who": "me", "x": -4.6, "z": 0.9, "at": 2.0}, {"who": "me", "x": -4.8, "z": -1.9, "at": 2.0}, {"who": "me", "x": -4.8, "z": 2.3, "at": 2.0}]},
	# Deep grave: ten come, against two brutes
	"c_graveA": {"secs": 3.8, "view": [{"x": -5.8, "z": 0.0}], "shows": [[10, "atk"], [11, "atk"]],
		"do": [{"at": 0.7, "who": 0, "kill": true, "by": 3}, {"at": 0.95, "who": 1, "kill": true, "by": 3}, {"at": 1.2, "who": 2, "kill": true, "by": 4}], "cast": [
		{"who": "me", "still": true, "x": -0.2, "z": 0.2}, {"who": "me", "still": true, "x": 0.1, "z": -1.4}, {"who": "me", "still": true, "x": 0.1, "z": 1.8},
		{"who": "brute", "foe": true, "still": true, "x": 2.0, "z": -0.8, "dmg": 0.1, "life": 18.0}, {"who": "brute", "foe": true, "still": true, "x": 2.0, "z": 1.4, "dmg": 0.1, "life": 18.0},
		{"who": "me", "x": -3.4, "z": 0.2, "at": 2.0}, {"who": "me", "x": -3.6, "z": -1.2, "at": 2.0}, {"who": "me", "x": -3.6, "z": 1.6, "at": 2.0}, {"who": "me", "x": -4.6, "z": -0.5, "at": 2.0},
		{"who": "me", "x": -4.6, "z": 0.9, "at": 2.0}, {"who": "me", "x": -4.8, "z": -1.9, "at": 2.0}, {"who": "me", "x": -4.8, "z": 2.3, "at": 2.0}, {"who": "me", "x": -5.8, "z": -1.2, "at": 2.0},
		{"who": "me", "x": -5.8, "z": 0.2, "at": 2.0}, {"who": "me", "x": -5.8, "z": 1.6, "at": 2.0}]},
	# Burial coins: one after another falls, and each pays
	"c_graveB": {"secs": 4.4, "view": [{"x": 0.0, "z": 0.0, "y": 4.4}], "shows": ["gold"],
		"do": [{"at": 0.8, "who": 0, "kill": true, "by": 3}, {"at": 1.6, "who": 1, "kill": true, "by": 3}, {"at": 2.4, "who": 2, "kill": true, "by": 3}], "cast": [
		{"who": "me", "still": true, "x": -0.2, "z": 0.2}, {"who": "me", "still": true, "x": -0.3, "z": -1.9}, {"who": "me", "still": true, "x": -0.3, "z": 2.3},
		{"who": "brute", "foe": true, "still": true, "x": 1.9, "z": 0.2, "dmg": 0.05, "life": 40.0}]},
	# Recast: beside another building's unit, the Blank becomes one more of it
	"c_casting": {"secs": 4.2, "shows": [[2, "kills"]], "do": [{"at": 1.1, "who": 0, "gone": true}], "cast": [
		{"who": "me", "still": true, "x": -2.8, "z": -1.3}, {"who": "o_frost", "still": true, "x": -2.8, "z": 1.3, "dmg": 0.2}, {"who": "o_frost", "x": -2.8, "z": -1.3, "at": 1.1, "dmg": 0.2},
		{"who": "dummy", "x": 2.4, "z": -0.9, "life": 5.0}]},
	# Finer mold: two of them cut down what stood for four blows
	"c_castingA": {"secs": 3.6, "shows": [[0, "kills"], [2, "kills"]], "cast": [
		{"who": "me", "still": true, "x": -0.9, "z": -1.0, "set": {"cd": 0.3}}, {"who": "dummy", "x": 1.0, "z": -0.8, "life": 1.9},
		{"who": "me", "still": true, "x": -0.9, "z": 1.5, "set": {"cd": 0.55}}, {"who": "dummy", "x": 1.0, "z": 1.8, "life": 1.9}]},
	# Plating: archers shoot at them all the way, and only the shields wear
	"c_castingB": {"secs": 3.8, "shows": [[0, "shield"], [0, "hit"], [2, "kills"]], "cast": [
		{"who": "me", "x": -3.8, "z": -0.9}, {"who": "archer", "foe": true, "still": true, "x": 3.2, "z": -0.6, "dmg": 0.1, "life": 1.8, "set": {"cd": 0.3}},
		{"who": "me", "x": -4.2, "z": 1.3}, {"who": "archer", "foe": true, "still": true, "x": 3.4, "z": 1.6, "dmg": 0.1, "life": 0.9, "set": {"cd": 0.7}}]},
	# Every trait in the base: its first hit freezes a brute, its blows heal it, and its death takes the rest along
	"c_chimera": {"secs": 4.4, "shows": [[1, "frozenT"], "burst"], "do": [{"at": 3.2, "who": 0, "kill": true, "by": 1}], "cast": [
		{"who": "me", "x": -3.0, "z": -0.2, "hp": 0.4, "spec": {"thorns": 0.5, "freezing": 3, "vampiric": 0.45, "volatile": {"r": 3, "dmg": 60}}},
		{"who": "brute", "foe": true, "still": true, "x": 1.6, "z": 0.2, "dmg": 0.05, "life": 9.0}, {"who": "skeleton", "foe": true, "still": true, "x": 1.4, "z": -1.7, "dmg": 0.02, "life": 0.9}, {"who": "skeleton", "foe": true, "still": true, "x": 1.4, "z": 2.0, "dmg": 0.02, "life": 0.9}]},
	# Many skins: two of them cut down what stood for four blows
	"c_chimeraA": {"secs": 3.6, "shows": [[0, "kills"], [2, "kills"]], "cast": [
		{"who": "me", "still": true, "x": -0.9, "z": -1.0, "set": {"cd": 0.3}}, {"who": "dummy", "x": 1.0, "z": -0.8, "life": 1.9},
		{"who": "me", "still": true, "x": -0.9, "z": 1.5, "set": {"cd": 0.55}}, {"who": "dummy", "x": 1.0, "z": 1.8, "life": 1.9}]},
	# Raw power: the brute stays frozen for all of it
	"c_chimeraB": {"secs": 4.4, "shows": [[1, "frozenT"], [0, "kills"]], "cast": [
		{"who": "me", "x": -3.0, "z": -0.2, "spec": {"thorns": 1.0, "freezing": 6, "vampiric": 0.9}}, {"who": "brute", "foe": true, "still": true, "x": 1.6, "z": 0.2, "dmg": 0.1, "life": 1.9}]},
	# Litter: a tamed Bonebreaker leads its Trappers
	"c_pen": {"secs": 3.8, "shows": [[2, "atk"]], "cast": [
		{"who": "me", "x": -4.6, "z": -1.0}, {"who": "me", "x": -4.8, "z": 1.3}, {"who": "brute", "x": -3.0, "z": 0.1, "life": 9.0, "dmg": 0.2}, {"who": "dummy", "x": 1.8, "z": 0.2, "life": 5.0}]},
	# Twins: two of them
	"c_penA": {"secs": 3.8, "shows": [[2, "atk"], [3, "atk"]], "cast": [
		{"who": "me", "x": -4.8, "z": -0.9}, {"who": "me", "x": -5.0, "z": 1.1}, {"who": "brute", "x": -3.0, "z": -1.3, "life": 9.0, "dmg": 0.2}, {"who": "brute", "x": -3.2, "z": 1.5, "life": 9.0, "dmg": 0.2},
		{"who": "dummy", "x": 1.6, "z": -1.1, "life": 4.0}, {"who": "dummy", "x": 1.6, "z": 1.7, "life": 4.0}]},
	# Good care: stronger, it brings the same dummy down sooner
	"c_penB": {"secs": 3.8, "shows": [[2, "atk"]], "cast": [
		{"who": "me", "x": -4.6, "z": -1.0}, {"who": "me", "x": -4.8, "z": 1.3}, {"who": "brute", "x": -3.0, "z": 0.1, "life": 11.0, "dmg": 0.25}, {"who": "dummy", "x": 1.8, "z": 0.2, "life": 3.5}]},
	# Hoard: with this much gold in the base it goes through a whole line
	"c_nest": {"secs": 3.6, "shows": [[1, "dead"], [2, "dead"], [0, "kills"]], "cast": [
		{"who": "me", "x": -3.2, "z": 0.0, "dmg": 0.2}, {"who": "skeleton", "foe": true, "still": true, "x": 0.8, "z": -0.8, "dmg": 0.02, "life": 0.9}, {"who": "skeleton", "foe": true, "still": true, "x": 1.6, "z": 1.0, "dmg": 0.02, "life": 0.9}, {"who": "dummy", "x": 2.8, "z": -0.8, "life": 6.0}]},
	# Greed: two of them cut down what stood for four blows
	"c_nestA": {"secs": 3.6, "shows": [[0, "kills"], [2, "kills"]], "cast": [
		{"who": "me", "still": true, "x": -1.5, "z": -1.4, "set": {"cd": 0.4}}, {"who": "dummy", "x": 1.2, "z": -1.2, "life": 1.9},
		{"who": "me", "still": true, "x": -1.5, "z": 1.6, "set": {"cd": 0.65}}, {"who": "dummy", "x": 1.2, "z": 1.9, "life": 1.9}]},
	# Plunder: each kill pays
	"c_nestB": {"secs": 3.8, "view": [{"x": 1.0, "z": 0.0, "y": 4.4}], "shows": ["gold"], "cast": [
		{"who": "me", "x": -2.6, "z": 0.0}, {"who": "skeleton", "foe": true, "still": true, "x": 0.8, "z": -0.9, "dmg": 0.02, "life": 0.9, "set": {"bounty": 1.0}}, {"who": "skeleton", "foe": true, "still": true, "x": 1.4, "z": 1.0, "dmg": 0.02, "life": 0.9, "set": {"bounty": 1.0}},
		{"who": "skeleton", "foe": true, "still": true, "x": 2.8, "z": 0.0, "dmg": 0.02, "life": 0.9, "set": {"bounty": 1.0}}]},
	# Surge: the wave rolls through, and they strike twice as fast. (Dummies it can't throw back, so that the blows are seen)
	"c_pier": {"view": [{"x": -1.4, "z": -2.0, "y": 4.6}], "secs": 4.2, "shows": ["wave", "surge", [0, "quickT"], [1, "quickT"], [2, "quickT"]], "do": [{"at": 1.1, "wave": true}], "cast": [
		{"who": "me", "still": true, "x": -0.8, "z": 0.1}, {"who": "me", "still": true, "x": -0.9, "z": -1.7, "set": {"cd": 0.6}}, {"who": "me", "still": true, "x": -0.9, "z": 2.0, "set": {"cd": 0.8}},
		{"who": "dummy", "x": 1.3, "z": 0.2, "life": 14.0, "spec": {"unstoppable": true}}, {"who": "dummy", "x": 1.2, "z": -1.6, "life": 14.0, "spec": {"unstoppable": true}}, {"who": "dummy", "x": 1.2, "z": 2.2, "life": 14.0, "spec": {"unstoppable": true}}]},
	# Long swell: fast from start to end
	"c_pierA": {"view": [{"x": -1.4, "z": -1.4, "y": 4.4}], "secs": 4.6, "shows": ["wave", "surge", [0, "quickT"], [2, "dead"]], "do": [{"at": 0.4, "wave": true}], "cast": [
		{"who": "me", "still": true, "x": -0.8, "z": -1.2}, {"who": "me", "still": true, "x": -0.8, "z": 1.5, "set": {"cd": 0.7}},
		{"who": "dummy", "x": 1.3, "z": -1.0, "life": 6.6, "spec": {"unstoppable": true}}, {"who": "dummy", "x": 1.3, "z": 1.8, "life": 6.6, "spec": {"unstoppable": true}}]},
	# Surf: the shields the wave brings take the arrows
	"c_pierB": {"secs": 4.0, "shows": ["wave", "surge", [0, "shield"], [1, "shield"]], "do": [{"at": 0.8, "wave": true}], "cast": [
		{"who": "me", "still": true, "x": -2.8, "z": -1.0}, {"who": "me", "still": true, "x": -2.8, "z": 1.4},
		{"who": "archer", "foe": true, "still": true, "x": 3.4, "z": -0.8, "dmg": 0.08, "life": 9.0, "spec": {"unstoppable": true}, "set": {"cd": 0.3}}, {"who": "archer", "foe": true, "still": true, "x": 3.4, "z": 1.6, "dmg": 0.08, "life": 9.0, "spec": {"unstoppable": true}, "set": {"cd": 0.6}}]},
}
