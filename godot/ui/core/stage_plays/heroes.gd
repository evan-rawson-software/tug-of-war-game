# The unit stage's ability scenes for the heroes (stage_scenes.gd says how to write one): under the building's id and the level that
# teaches the ability. A hero knows here what it has learnt by that level, no more, so nothing later is mixed in.
extends RefCounted

const PLAYS := {
	# past the one in front to the archer behind him, whose arrow he dodges
	"n_corvin1": {"view": [{"x": 6.4, "z": -0.4, "y": 2.8}], "secs": 3.6, "shows": ["blink", [0, "vanishT"], [0, "blinkCd"], [2, "hit"]], "do": [{"at": 0.7, "who": 0, "set": {"sneakOn": true}}], "cast": [
		{"who": "me", "still": true, "x": -4.0, "z": -0.6, "set": {"sneakOn": false}}, {"who": "brute", "foe": true, "still": true, "x": -0.4, "z": 0.9, "dmg": 0.05, "life": 9.0},
		{"who": "archer", "foe": true, "still": true, "x": 4.0, "z": -0.4, "dmg": 0.3, "life": 6.0, "set": {"cd": 2.0}}]},
	# a plain cut, he dodges, and the next cut takes three times as much
	"n_corvin2": {"view": [{"x": 3.6, "z": 0.5, "y": 2.8}], "secs": 3.0, "shows": ["blink", "riposte"], "cast": [
		{"who": "me", "still": true, "x": -1.1, "z": -0.5}, {"who": "brute", "foe": true, "still": true, "x": 1.1, "z": 0.5, "dmg": 0.3, "life": 7.0, "set": {"cd": 0.9}, "spec": {"ivl": 9.0, "rng": 3.4}}]},
	# plain cuts, then the bar drops twice as far
	"n_corvin3": {"secs": 3.4, "shows": ["execute", [1, "dead"]], "cast": [
		{"who": "me", "still": true, "x": -1.1, "z": -0.6}, {"who": "dummy", "x": 1.0, "z": 0.5, "life": 5.0, "hp": 0.46}]},
	# the archer has him in its sights until he kills
	"n_corvin4": {"secs": 3.6, "shows": ["vanish", [0, "vanishT"]], "cast": [
		{"who": "me", "still": true, "x": -2.0, "z": -0.5, "hp": 0.5, "set": {"sneakOn": false, "blinkCd": 9.0, "cd": 1.2}}, {"who": "skeleton", "foe": true, "still": true, "x": 0.1, "z": 0.5, "dmg": 0.0, "life": 0.8},
		{"who": "archer", "foe": true, "still": true, "x": 4.2, "z": -0.5, "dmg": 0.12, "life": 9.0, "spec": {"ivl": 0.6}, "set": {"cd": 0.3}}]},
	# he doesn't walk here: what takes him from one to the next is the step
	"n_corvin5": {"view": [{"x": 7.0, "z": -0.8, "y": 2.8}], "secs": 3.4, "shows": ["blink", [1, "dead"], [2, "dead"], [3, "dead"]], "do": [{"at": 0.5, "who": 0, "set": {"sneakOn": true}}], "cast": [
		{"who": "me", "still": true, "x": -4.0, "z": 0.2, "set": {"sneakOn": false}}, {"who": "archer", "foe": true, "still": true, "x": 0.0, "z": -1.6, "dmg": 0.0, "life": 0.45},
		{"who": "archer", "foe": true, "still": true, "x": 2.4, "z": 1.6, "dmg": 0.0, "life": 0.45}, {"who": "archer", "foe": true, "still": true, "x": 4.8, "z": -0.8, "dmg": 0.0, "life": 0.45}]},

	# her next hit is the 4th
	"n_brunna1": {"secs": 3.0, "shows": ["clap4", [1, "stunT"], [2, "stunT"], [3, "stunT"]], "cast": [{"who": "me", "still": true, "x": -0.9, "z": -0.6, "set": {"nh": 3, "cd": 0.8}},
		{"who": "skeleton", "foe": true, "still": true, "x": 1.4, "z": -0.8, "dmg": 0.02, "life": 6.0}, {"who": "skeleton", "foe": true, "still": true, "x": 1.0, "z": 1.3, "dmg": 0.02, "life": 6.0}, {"who": "skeleton", "foe": true, "still": true, "x": -1.0, "z": 2.0, "dmg": 0.02, "life": 6.0}]},
	"n_brunna2": {"secs": 3.6, "shows": ["zap", [2, "hit"], [3, "hit"]], "cast": [{"who": "me", "still": true, "x": -2.8, "z": -0.2}, {"who": "dummy", "x": -0.4, "z": 0.2, "life": 3.0},
		{"who": "dummy", "x": 2.4, "z": -1.4, "life": 1.0}, {"who": "dummy", "x": 3.0, "z": 1.6, "life": 1.0}]},
	# both are hit by freezing shots; only she walks on
	"n_brunna3": {"secs": 3.4, "shows": [[1, "frozenT"], [2, "hit"]], "cast": [{"who": "me", "x": -3.4, "z": -1.4}, {"who": "h_light", "x": -3.4, "z": 1.5, "life": 8.0},
		{"who": "de_frost", "foe": true, "still": true, "x": 3.4, "z": -1.4, "dmg": 0.05, "life": 3.0, "spec": {"frostbite": 3.0}, "set": {"cd": 0.4}}, {"who": "de_frost", "foe": true, "still": true, "x": 3.4, "z": 1.5, "dmg": 0.05, "life": 3.0, "spec": {"frostbite": 3.0}, "set": {"cd": 0.4}}]},
	# over the skeleton's head at the big one behind it
	"n_brunna4": {"secs": 3.2, "shows": ["hammer", [2, "stunT"]], "cast": [{"who": "me", "still": true, "x": -3.4, "z": -0.6, "set": {"hammerCd": 0.6, "cd": 9.0}},
		{"who": "skeleton", "foe": true, "still": true, "x": 0.0, "z": 1.0, "dmg": 0.0, "life": 3.0}, {"who": "brute", "foe": true, "x": 5.0, "z": -0.4, "dmg": 0.05, "life": 5.0, "spec": {"spd": 2.0}}]},
	"n_brunna5": {"secs": 3.2, "shows": ["clap4", "zap", [1, "stunT"], [2, "stunT"], [3, "stunT"], [4, "stunT"], [5, "stunT"]], "cast": [{"who": "me", "still": true, "x": -0.4, "z": 0.0, "set": {"nh": 3, "cd": 0.8, "hammerCd": 9.0}},
		{"who": "skeleton", "foe": true, "still": true, "x": 1.8, "z": 0.2, "dmg": 0.01, "life": 3.0}, {"who": "skeleton", "foe": true, "still": true, "x": 1.2, "z": -2.2, "dmg": 0.01, "life": 3.0}, {"who": "skeleton", "foe": true, "still": true, "x": 1.2, "z": 2.4, "dmg": 0.01, "life": 3.0},
		{"who": "skeleton", "foe": true, "still": true, "x": -2.0, "z": -2.0, "dmg": 0.01, "life": 3.0}, {"who": "skeleton", "foe": true, "still": true, "x": -2.2, "z": 2.2, "dmg": 0.01, "life": 3.0}]},

	"n_linnea1": {"secs": 3.6, "shows": ["mend"], "cast": [{"who": "me", "x": -3.4, "z": -0.8}, {"who": "brute", "still": true, "x": 0.4, "z": 1.3, "hp": 0.15, "life": 3.0, "set": {"cd": 9.0}}, {"who": "dummy", "x": 3.0, "z": 0.2}]},
	# the bark takes the skeleton's blows, his health bar stays where it is
	"n_linnea2": {"secs": 3.4, "shows": ["bark", [1, "shield"]], "cast": [{"who": "me", "still": true, "x": -3.6, "z": -1.0, "set": {"ready": {"barkGift": 0.7}, "cd": 9.0}}, {"who": "brute", "still": true, "x": 0.4, "z": 0.2, "life": 5.0},
		{"who": "skeleton", "foe": true, "still": true, "x": 2.5, "z": 0.8, "dmg": 0.07, "life": 9.0, "set": {"cd": 1.4}, "spec": {"ivl": 0.8}}]},
	# her next hit is the 4th: one is rooted in its tracks, the other walks on
	"n_linnea3": {"secs": 2.8, "shows": [[1, "stunT"]], "cast": [{"who": "me", "still": true, "x": -3.6, "z": -0.8, "set": {"nh": 3, "cd": 0.7, "ready": {"barkGift": 9.0}}}, {"who": "skeleton", "foe": true, "x": 3.4, "z": -0.8, "dmg": 0.0, "life": 5.0, "spec": {"spd": 3.0}},
		{"who": "skeleton", "foe": true, "x": 3.8, "z": 1.6, "dmg": 0.0, "life": 5.0, "spec": {"spd": 3.0}}]},
	"n_linnea4": {"secs": 3.6, "shows": ["mend"], "view": [{"x": 0.2, "z": -2.2, "y": 3.0}], "cast": [{"who": "me", "still": true, "x": -3.6, "z": -0.2, "set": {"ready": {"barkGift": 9.0}}}, {"who": "skeleton", "x": 0.2, "z": 2.6, "hp": 0.15, "life": 3.0, "still": true}, {"who": "skeleton", "x": 1.0, "z": 0.2, "hp": 0.2, "life": 3.0, "still": true},
		{"who": "skeleton", "x": 0.2, "z": -2.2, "hp": 0.25, "life": 3.0, "still": true}, {"who": "dummy", "x": 3.4, "z": 0.4}]},
	# two fall, one after the other, and stand up again
	"n_linnea5": {"secs": 3.8, "shows": ["rebirth"], "do": [{"at": 0.9, "who": 1, "kill": true, "by": 3}, {"at": 1.9, "who": 2, "kill": true, "by": 4}], "cast": [{"who": "me", "still": true, "x": -3.6, "z": 0.0, "set": {"ready": {"barkGift": 9.0}, "cd": 9.0}},
		{"who": "brute", "still": true, "x": 0.0, "z": -1.5, "hp": 0.2, "life": 5.0}, {"who": "brute", "still": true, "x": 0.0, "z": 1.7, "hp": 0.2, "life": 5.0},
		{"who": "skeleton", "foe": true, "still": true, "x": 2.2, "z": -1.3, "dmg": 0.0, "life": 9.0}, {"who": "skeleton", "foe": true, "still": true, "x": 2.2, "z": 1.9, "dmg": 0.0, "life": 9.0}]},

	"n_drogath1": {"secs": 3.4, "shows": [[2, "hit"], [3, "hit"]], "cast": [{"who": "me", "x": -1.4, "z": 0.0}, {"who": "dummy", "x": 1.0, "z": 0.1, "life": 3.0}, {"who": "dummy", "x": 1.4, "z": -1.9, "life": 1.4}, {"who": "dummy", "x": 1.4, "z": 2.0, "life": 1.4}]},
	# little health, so that what each blow gives back can be seen on his bar
	"n_drogath2": {"secs": 3.6, "shows": ["drain"], "cast": [{"who": "me", "still": true, "x": -1.2, "z": -0.6, "hp": 0.2, "spec": {"hp": 90}}, {"who": "dummy", "x": 1.1, "z": 0.7}]},
	# the same blows, quicker once he is badly hurt
	"n_drogath3": {"secs": 4.6, "shows": [[1, "dead"]], "do": [{"at": 1.8, "who": 0, "hp": 0.08}], "cast": [{"who": "me", "still": true, "x": -1.2, "z": -0.6, "spec": {"lifesteal": 0.0}}, {"who": "dummy", "x": 1.1, "z": 0.7, "life": 4.8}]},
	# one falls to each blow, and the next blow is harder
	"n_drogath4": {"secs": 4.2, "shows": ["trophy", [1, "dead"], [2, "dead"], [3, "dead"]], "cast": [{"who": "me", "still": true, "x": -0.8, "z": 0.2, "spec": {"lifesteal": 0.0}},
		{"who": "skeleton", "foe": true, "still": true, "x": 1.2, "z": -1.2, "dmg": 0.02, "life": 1.8}, {"who": "skeleton", "foe": true, "still": true, "x": 1.6, "z": 0.7, "dmg": 0.02, "life": 2.8}, {"who": "skeleton", "foe": true, "still": true, "x": 0.5, "z": 2.4, "dmg": 0.02, "life": 3.1}]},
	# blows that would each kill him, and he fights on
	"n_drogath5": {"secs": 4.0, "shows": ["undying", [0, "invT"]], "cast": [{"who": "me", "still": true, "x": -1.0, "z": 0.0, "hp": 0.4, "spec": {"lifesteal": 0.0}},
		{"who": "brute", "foe": true, "still": true, "x": 1.1, "z": -1.0, "dmg": 0.45, "life": 4.5, "spec": {"ivl": 0.9}, "set": {"cd": 0.7}}, {"who": "brute", "foe": true, "still": true, "x": 1.1, "z": 1.4, "dmg": 0.45, "life": 4.5, "spec": {"ivl": 0.9}, "set": {"cd": 1.1}}]},

	"n_morthen1": {"secs": 3.6, "shows": [[2, "hit"], [3, "hit"]], "cast": [{"who": "me", "still": true, "x": -3.6, "z": -0.6}, {"who": "dummy", "x": 3.0, "z": 0.2, "life": 3.6}, {"who": "dummy", "x": 3.5, "z": 2.0, "life": 2.2}, {"who": "dummy", "x": 3.7, "z": -1.7, "life": 2.2}]},
	# the one he hits falls behind, the other walks on
	"n_morthen2": {"secs": 3.2, "shows": [[1, "slowT"]], "cast": [{"who": "me", "still": true, "x": -4.2, "z": 0.2, "spec": {"ivl": 9.0}}, {"who": "skeleton", "foe": true, "x": 2.8, "z": -1.7, "dmg": 0.05, "life": 5.0, "spec": {"spd": 2.6, "passes": true}},
		{"who": "skeleton", "foe": true, "x": 3.4, "z": 2.0, "dmg": 0.05, "life": 5.0, "spec": {"spd": 2.6, "passes": true}}]},
	"n_morthen3": {"secs": 3.6, "shows": ["grave"], "cast": [{"who": "me", "still": true, "x": -3.8, "z": -0.6}, {"who": "dummy", "x": 0.6, "z": 1.4, "life": 0.5}, {"who": "dummy", "x": 3.4, "z": -0.6, "life": 3.0}]},
	# they walk through the storm; he casts nothing else
	"n_morthen4": {"secs": 4.6, "shows": ["blizzard", [1, "slowT"], [2, "slowT"]], "cast": [{"who": "me", "still": true, "x": -4.2, "z": -0.4, "set": {"ready": {"blizzard": 0.6}, "cd": 9.0}}, {"who": "skeleton", "foe": true, "x": 3.0, "z": -1.4, "dmg": 0.02, "life": 1.1, "spec": {"spd": 1.2}},
		{"who": "skeleton", "foe": true, "x": 2.6, "z": 1.5, "dmg": 0.02, "life": 0.9, "spec": {"spd": 1.2}}, {"who": "skeleton", "foe": true, "x": 4.2, "z": 0.2, "dmg": 0.02, "life": 1.0, "spec": {"spd": 1.2}}]},
	"n_morthen5": {"secs": 4.0, "shows": ["blizzard", [1, "frozenT"], [2, "frozenT"], [3, "frozenT"]], "cast": [{"who": "me", "still": true, "x": -4.2, "z": -0.4, "set": {"ready": {"blizzard": 0.6}, "cd": 9.0}}, {"who": "skeleton", "foe": true, "x": 3.4, "z": -1.4, "dmg": 0.02, "life": 6.0, "spec": {"spd": 2.6}},
		{"who": "skeleton", "foe": true, "x": 3.0, "z": 1.5, "dmg": 0.02, "life": 6.0, "spec": {"spd": 2.6}}, {"who": "skeleton", "foe": true, "x": 4.6, "z": 0.2, "dmg": 0.02, "life": 6.0, "spec": {"spd": 2.6}}]},

	# one throw, and the fire finishes the dummy
	"n_ixara1": {"secs": 3.6, "view": [{"x": 4.8, "z": 0.7}], "shows": [[1, "burnT"], [1, "dead"]], "cast": [
		{"who": "me", "still": true, "spec": {"ivl": 9.0}, "x": -3.4, "z": -0.7}, {"who": "dummy", "x": 3.2, "z": 0.7, "life": 2.0, "hp": 0.62}]},
	"n_ixara2": {"secs": 3.2, "shows": ["pierce", [2, "hit"], [3, "hit"]], "cast": [{"who": "me", "still": true, "x": -4.0, "z": -1.2}, {"who": "dummy", "x": 0.8, "z": -0.4, "life": 4.0},
		{"who": "dummy", "x": 2.8, "z": 0.5, "life": 2.4}, {"who": "dummy", "x": 4.8, "z": 1.4, "life": 2.4}]},
	# quicker from the start than in battle, so that she is seen to get faster
	"n_ixara3": {"secs": 4.4, "shows": [[0, "ramp"]], "cast": [{"who": "me", "still": true, "x": -3.6, "z": -0.6, "spec": {"ivl": 0.8, "pierce": false}}, {"who": "dummy", "x": 3.2, "z": 0.6, "life": 14.0}]},
	# the one in the middle falls, and takes the hurt ones round it along
	"n_ixara4": {"secs": 3.4, "shows": ["blaze", [1, "dead"], [2, "dead"], [3, "dead"]], "cast": [{"who": "me", "still": true, "x": -3.6, "z": -0.4, "spec": {"ivl": 1.3, "pierce": false}},
		{"who": "dummy", "x": 2.4, "z": 0.0, "life": 6.0, "hp": 0.3}, {"who": "dummy", "x": 3.8, "z": 1.9, "life": 6.0, "hp": 0.18}, {"who": "dummy", "x": 3.8, "z": -1.9, "life": 6.0, "hp": 0.18}]},
	"n_ixara5": {"secs": 3.4, "shows": ["inferno", [1, "hit"], [2, "hit"], [3, "hit"], [4, "hit"], [5, "hit"], [6, "hit"]], "cast": [{"who": "me", "still": true, "x": -3.2, "z": 0.0, "set": {"ready": {"inferno": 0.8}, "cd": 1.8}},
		{"who": "dummy", "x": 0.6, "z": -2.4, "life": 3.0}, {"who": "dummy", "x": 1.2, "z": 0.0, "life": 3.0}, {"who": "dummy", "x": 0.6, "z": 2.4, "life": 3.0},
		{"who": "dummy", "x": 2.8, "z": -1.4, "life": 3.0}, {"who": "dummy", "x": 2.8, "z": 1.4, "life": 3.0}, {"who": "dummy", "x": 3.2, "z": 3.4, "life": 3.0}]},

	# as tough as each other, but the flyer takes double
	"n_saela1": {"secs": 4.4, "shows": [[1, "dead"]], "cast": [{"who": "me", "still": true, "x": -3.6, "z": -0.4}, {"who": "flyer", "foe": true, "still": true, "x": 2.6, "z": -1.6, "dmg": 0.0, "life": 1.9, "spec": {"at": "Medium"}}, {"who": "dummy", "x": 2.8, "z": 1.7, "life": 1.9}]},
	# blindP: the archer's first shot hits; blinded, it misses every one here, not one in three, or nobody would see it
	"n_saela2": {"secs": 3.4, "shows": [[1, "blindT"]], "cast": [{"who": "me", "still": true, "x": -3.0, "z": -0.6, "set": {"cd": 0.8}},
		{"who": "archer", "foe": true, "still": true, "x": 2.4, "z": 0.6, "life": 10.0, "dmg": 0.2, "spec": {"ivl": 0.8}, "set": {"cd": 0.3, "blindP": 1.0}}]},
	# both crows' blows bring down what would have stood without her
	"n_saela3": {"secs": 3.4, "shows": [[1, "atk"], [2, "atk"], [3, "dead"]], "cast": [{"who": "me", "still": true, "x": -5.0, "z": -1.6, "set": {"cd": 9.0}}, {"who": "flyer", "x": -2.4, "z": -2.2, "dmg": 0.1}, {"who": "flyer", "x": -2.0, "z": 2.2, "dmg": 0.1},
		{"who": "dummy", "x": 1.8, "z": 0.2, "life": 2.2}]},
	# a plain blow, and the next is her 4th
	"n_saela4": {"secs": 3.2, "shows": ["lance", [1, "hit"]], "cast": [{"who": "me", "still": true, "x": -3.0, "z": -0.6, "set": {"atk": 2}}, {"who": "dummy", "x": 3.2, "z": 0.7, "life": 7.0}]},
	"n_saela5": {"secs": 3.4, "shows": ["sunburst", [3, "blindT"], [4, "blindT"], [5, "blindT"]], "cast": [{"who": "me", "still": true, "x": -2.6, "z": 0.0, "set": {"ready": {"sunburst": 0.8}, "cd": 9.0}},
		{"who": "skeleton", "still": true, "x": -1.0, "z": -2.8, "hp": 0.25, "life": 3.0, "dmg": 0.0}, {"who": "skeleton", "still": true, "x": -1.2, "z": 2.6, "hp": 0.25, "life": 3.0, "dmg": 0.0},
		{"who": "skeleton", "foe": true, "still": true, "x": 3.0, "z": -2.0, "dmg": 0.0, "life": 3.0}, {"who": "skeleton", "foe": true, "still": true, "x": 3.6, "z": 0.2, "dmg": 0.0, "life": 3.0}, {"who": "skeleton", "foe": true, "still": true, "x": 3.0, "z": 2.4, "dmg": 0.0, "life": 3.0}]},

	# they beat an archer until he calls them over
	"n_aurum1": {"secs": 3.8, "shows": ["challenge", [2, "tauntT"], [3, "tauntT"]], "cast": [{"who": "me", "x": 2.6, "z": 0.1, "still": true, "set": {"chalCd": 1.2, "cd": 2.6}}, {"who": "h_fire", "x": -3.2, "z": 0.1, "life": 40.0, "still": true},
		{"who": "skeleton", "foe": true, "x": -1.3, "z": -1.5, "dmg": 0.04, "life": 24.0}, {"who": "skeleton", "foe": true, "x": -1.3, "z": 1.7, "dmg": 0.04, "life": 24.0}]},
	# he never strikes: the archer falls to its own shots
	"n_aurum2": {"secs": 3.6, "shows": [[0, "hit"], [1, "dead"]], "cast": [{"who": "me", "still": true, "x": -3.2, "z": -0.4, "set": {"chalCd": 9.0}}, {"who": "archer", "foe": true, "still": true, "x": 3.2, "z": 0.4, "dmg": 0.05, "life": 3.6, "spec": {"ivl": 0.8}, "set": {"cd": 0.5}}]},
	# five times as quick as in battle, or nobody would see his bar fill up
	"n_aurum3": {"secs": 3.6, "shows": [[0, "hp"]], "cast": [{"who": "me", "x": -3.4, "z": -0.6, "hp": 0.25, "spec": {"regenRate": 0.1}, "set": {"chalCd": 9.0}}, {"who": "dummy", "x": 1.6, "z": 0.8, "life": 12.0}]},
	"n_aurum4": {"secs": 3.6, "shows": ["field", [1, "shield"], [2, "shield"]], "cast": [{"who": "me", "still": true, "x": -2.6, "z": 0.1, "set": {"chalCd": 9.0, "ready": {"field": 0.8}, "cd": 9.0}}, {"who": "brute", "still": true, "x": -0.2, "z": -1.7, "dmg": 0.01, "life": 14.0}, {"who": "brute", "still": true, "x": -0.2, "z": 1.9, "dmg": 0.01, "life": 14.0},
		{"who": "skeleton", "foe": true, "still": true, "x": 1.9, "z": -1.5, "dmg": 0.03, "life": 20.0, "set": {"cd": 1.6}}, {"who": "skeleton", "foe": true, "still": true, "x": 1.9, "z": 2.1, "dmg": 0.03, "life": 20.0, "set": {"cd": 1.8}}]},
	"n_aurum5": {"secs": 3.6, "shows": ["rebuild"], "cast": [{"who": "me", "still": true, "x": -1.3, "z": -0.6, "hp": 0.15, "set": {"chalCd": 9.0, "ready": {"field": 9.0}}},
		{"who": "brute", "foe": true, "still": true, "x": 1.2, "z": 0.7, "dmg": 0.5, "life": 9.0, "spec": {"ivl": 9.0, "rng": 3.4}, "set": {"cd": 1.0}}]},

	# his next hit is the 3rd
	"n_kaelith1": {"secs": 3.6, "shows": ["breath", [1, "burnT"], [2, "burnT"], [3, "burnT"]], "cast": [{"who": "me", "still": true, "x": -1.6, "z": -0.6, "set": {"nh": 2, "cd": 0.8}},
		{"who": "dummy", "x": 1.2, "z": 0.1, "life": 6.0}, {"who": "dummy", "x": 2.4, "z": -1.7, "life": 1.4}, {"who": "dummy", "x": 2.2, "z": 2.1, "life": 1.4}]},
	# the same blows, harder once he is badly hurt
	"n_kaelith2": {"secs": 4.6, "shows": [[1, "dead"]], "do": [{"at": 1.6, "who": 0, "hp": 0.08}], "cast": [{"who": "me", "still": true, "x": -1.4, "z": -0.6, "spec": {"breath": {"every": 99, "r": 3.5, "t": 3, "dps": 0.4}}}, {"who": "dummy", "x": 1.3, "z": 0.7, "life": 3.8}]},
	"n_kaelith3": {"secs": 3.6, "shows": ["scales", [1, "burnT"], [2, "burnT"]], "cast": [{"who": "me", "still": true, "x": -0.6, "z": 0.1, "set": {"cd": 9.0}},
		{"who": "skeleton", "foe": true, "still": true, "x": 1.6, "z": -0.9, "dmg": 0.03, "life": 1.2, "set": {"cd": 0.6}}, {"who": "skeleton", "foe": true, "still": true, "x": 1.3, "z": 1.3, "dmg": 0.03, "life": 1.2, "set": {"cd": 1.0}}]},
	# over the one in front to the archers behind him
	"n_kaelith4": {"view": [{"x": 6.8, "z": 0.0, "y": 5.6}, {"x": -4.4, "z": -0.6, "y": 5.4}], "secs": 3.8, "shows": ["wings", [2, "burnT"], [3, "burnT"]], "do": [{"at": 0.7, "who": 0, "set": {"sneakOn": true}}], "cast": [
		{"who": "me", "still": true, "x": -4.4, "z": -0.6, "set": {"sneakOn": false}}, {"who": "brute", "foe": true, "still": true, "x": -0.8, "z": 1.0, "dmg": 0.02, "life": 9.0},
		{"who": "archer", "foe": true, "still": true, "x": 3.8, "z": -0.8, "dmg": 0.02, "life": 2.4}, {"who": "archer", "foe": true, "still": true, "x": 4.2, "z": 1.7, "dmg": 0.02, "life": 2.4}]},
	"n_kaelith5": {"view": [{"x": -6.5, "z": 0.0, "y": 7.6}, {"x": 5.0, "z": 0.6}], "secs": 4.6, "shows": ["dragonform", [0, "formRound"], [1, "dead"]], "cast": [{"who": "me", "still": true, "x": -1.2, "z": 0.0, "hp": 0.52, "set": {"sneakOn": false}},
		{"who": "brute", "foe": true, "still": true, "x": 1.1, "z": 0.4, "dmg": 0.2, "life": 3.4, "set": {"cd": 0.9}}]},

	"n_nereza1": {"secs": 3.6, "shows": ["tentacle", [2, "hit"], [3, "hit"]], "cast": [{"who": "me", "still": true, "x": -3.8, "z": -0.6}, {"who": "dummy", "x": 2.6, "z": 0.2, "life": 4.0}, {"who": "dummy", "x": 3.2, "z": 2.0, "life": 1.4}, {"who": "dummy", "x": 3.4, "z": -1.7, "life": 1.4}]},
	# her next hit is the 4th
	"n_nereza2": {"secs": 3.2, "shows": [[1, "stunT"]], "cast": [{"who": "me", "still": true, "x": -3.8, "z": -0.4, "set": {"nh": 3, "cd": 0.9}}, {"who": "brute", "foe": true, "x": 4.2, "z": 0.4, "life": 6.0, "dmg": 0.02, "spec": {"spd": 2.0}}]},
	# blindP: the archer's first shot hits; in the ink it misses every one here, not one in four, or nobody would see it
	"n_nereza3": {"secs": 3.4, "shows": [[1, "blindT"]], "cast": [{"who": "me", "still": true, "x": -3.4, "z": -0.6, "set": {"cd": 0.8}},
		{"who": "archer", "foe": true, "still": true, "x": 2.6, "z": 0.6, "life": 10.0, "dmg": 0.1, "spec": {"ivl": 0.8}, "set": {"cd": 0.3, "blindP": 1.0}}]},
	# past the one in front: her arms want the archers behind it
	"n_nereza4": {"secs": 3.4, "shows": ["grasp", [2, "dragOn"], [3, "dragOn"]], "cast": [{"who": "me", "still": true, "x": -5.0, "z": 0.0, "spec": {"grasp": {"every": 8, "n": 3, "r": 32, "pull": 6}}, "set": {"ready": {"grasp": 0.8}, "cd": 9.0}},
		{"who": "skeleton", "foe": true, "still": true, "x": -0.6, "z": 0.2, "dmg": 0.02, "life": 9.0}, {"who": "archer", "foe": true, "still": true, "x": 5.4, "z": -1.8, "dmg": 0.02, "life": 3.0}, {"who": "archer", "foe": true, "still": true, "x": 5.4, "z": 2.0, "dmg": 0.02, "life": 3.0}]},
	"n_nereza5": {"view": [{"x": 2.0, "z": 0.0, "y": 4.6}], "secs": 3.4, "shows": ["kraken", [1, "stunT"], [2, "stunT"], [3, "stunT"]], "cast": [{"who": "me", "still": true, "x": -4.6, "z": 0.0, "set": {"ready": {"kraken": 0.8, "grasp": 9.0}, "cd": 9.0}},
		{"who": "brute", "foe": true, "still": true, "x": 0.8, "z": 0.2, "dmg": 0.02, "life": 4.0}, {"who": "skeleton", "foe": true, "still": true, "x": 3.6, "z": -1.9, "dmg": 0.02, "life": 1.4}, {"who": "skeleton", "foe": true, "still": true, "x": 3.8, "z": 2.0, "dmg": 0.02, "life": 1.4}]},
}
