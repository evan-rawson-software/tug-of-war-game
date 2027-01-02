# Which sound each unit, ability and moment of a battle makes (the files are in godot/ui/sfx, made by tools/sound).
extends RefCounted

# by the unit's name: what it holds, not what kind of unit it is
const UNIT := {
	"Winterguard Knight": "sword", "Paladin": "sword", "Wight": "sword", "Ironhide": "sword", "Decoy": "sword", "Nightblade": "sword", "Corvin Vale": "sword",
	"Grunt": "sword", "Clansman": "sword", "Skeleton": "sword", "Pauper": "sword", "Flung Goblin": "sword",
	"Pikeman": "spear", "Thunder Rider": "spear", "Fallen Lancer": "spear", "Wyvern Rider": "spear", "Rimehorn": "spear", "Saela Sunfeather": "spear", "White Stag": "spear",
	"Frost Wolf": "bite", "Cinderfox": "bite", "Duskpanther": "bite", "Burrowback": "bite", "Cinder Ghoul": "bite", "Shade Imp": "bite", "Chimera": "bite",
	"The Ashen Warlord": "heavy", "The Headsman": "heavy", "Sleeping Giant": "heavy", "Frostbreaker": "heavy", "Brunna Thunderhand": "heavy", "Drogath Stonejaw": "heavy", "Aurum": "heavy", "Earthshaker": "heavy", "Furnace Golem": "heavy", "Bone Colossus": "heavy", "Blank": "heavy", "Greater Demon": "heavy",
	# Dragonkin and Tidefolk
	"Hoardguard": "heavy", "Kobold": "spear", "Coinwyrm": "bite", "Kaelith Embermaw": "heavy", "Dragon": "fire", "Thunderdrake": "storm", "Sunspear": "spear", "Rimescale": "frost",
	"Icefin": "spear", "Shellback": "bite", "Wavebreaker": "sword", "Moonray": "light", "Harpoon Cannon": "harpoon",
	"Ixara Flamedancer": "glaive", "Nereza Deepcaller": "splash", "Steamcaller": "splash",
	"Cobblekin": "rock", "Gargoyle": "rock", "Stone Titan": "rock",
	"Wraith": "shadow", "Spark Drone": "storm",
	"Coldsteel Sentry": "crossbow", "Rimefiend": "frost", "Dawn Cannon": "cannon",
}
# a unit this list doesn't know yet, by its kind; a caster by its building's element
const KIND := {"soldier": "sword", "brute": "heavy", "archer": "bow", "flyer": "talon", "siege": "launch", "caster": "shadow"}
const ELEMENT := {"Fire": "fire", "Frost": "frost", "Storm": "storm", "Earth": "rock", "Shadow": "shadow", "Light": "light", "Aether": "frost"}   # aether: the glassy one
# what is heard as a shot strikes, by the kind of unit: [sound, loudness]
const LANDING := {"archer": ["arrowhit", 1.0], "siege": ["crash", 1.0]}

# abilities that are heard over the attack itself: [sound, loudness], and how many seconds into its clip it starts. The rest have their attack's sound.
# The Kraken's clips slam 0.45 seconds in, and its arms strike after 0.24 (battle/dragon_tide_fx.gd)
# Three are silent because Evan chose it (2027-01-01): a Pounce, Execute, and Thorns ("No sound for thorns")
const ABILITY := {
	"howl": ["howl", 1.0], "quake": ["quake", 0.7], "trample": ["quake", 0.7], "stomp": ["quake", 1.0], "dig": ["burrow", 0.6], "surface": ["burrow", 0.9],
	"challenge": ["shield", 1.0], "lure": ["shield", 0.8], "consecrate": ["bless", 1.0], "charged": ["ward", 0.4],
	"snap": ["snap", 1.0], "split": ["pop", 1.0], "charge": ["charge", 1.0], "hook": ["chain", 1.0], "cinder": ["blast", 0.9], "blaze": ["blast", 0.7], "meltdown": ["steam", 1.0],
	"clap4": ["thunder", 0.6], "hammer": ["hammer", 1.0],
	"riposte": ["parry", 1.0], "vanish": ["shadow", 0.6], "bark": ["bark", 0.8], "rebirth": ["bless", 0.9], "undying": ["roar", 0.6], "trophy": ["bones", 0.25], "blizzard": ["frost", 1.2], "inferno": ["glaive", 1.0], "harpoon": ["harpoon", 0.9],
	"lance": ["lance", 1.0], "lance_hit": ["light", 1.2], "sunburst": ["heal", 1.0], "mend": ["heal", 0.3], "renew": ["heal", 0.4], "field": ["ward", 0.9], "rebuild": ["rebuild", 1.0], "wake": ["quake", 1.0], "tremor": ["quake", 1.0], "song": ["bless", 0.5], "relight": ["bless", 0.6],
	"grave": ["bones", 0.9], "rise": ["bones", 0.9], "reassemble": ["rebuild", 0.8], "dive": ["dive", 1.0], "blink": ["blink", 0.9], "gdive": ["dive", 1.0],
	# Dragonkin and Tidefolk (godot/battle/dragon_tide_fx.gd)
	"kindle": ["fire", 0.9], "dread": ["shadow", 0.9], "down": ["zap", 0.9], "boil": ["steam", 0.8], "breath": ["breath", 1.0], "sunthrow": ["light", 0.7], "hoard": ["ward", 1.0],
	"dragon": ["roar", 0.9], "dragonform": ["roar", 1.0], "fury": ["howl", 0.35], "moonmend": ["heal", 0.5], "grasp": ["grasp", 1.0], "kraken": ["kraken", 1.0, 0.21], "tentacle": ["splash", 0.5],
	"surge": ["splash", 0.6], "scales": ["fire", 0.4], "wings": ["dive", 1.0],
}
# new units coming onto the lane, by how (godot/battle/entrances.gd): a wave leaping out of its buildings is one sound. Skeletons, a Cobblekin put
# together again, a Titan, and a unit the Widow's Lantern brings back have their ability's above. The Greater Demon's fire bursts 0.7 seconds into his clip, as he
# stands there (Entrances.DUR.gate), and his foot comes down after it
const ARRIVAL := {"leap": ["muster", 1.0], "tumble": ["land", 1.0], "giant": ["colossus", 1.0], "gate": ["hellgate", 1.0], "drop": ["land", 1.5]}
# the battle's other effects: a tower's shot (its arrow, gun or spell: godot/battle/tower_shot.gd), lightning jumping between units, lightning from the sky
const EFFECT := {"tshot": ["bolt", 1.0], "tgun": ["gun", 1.0], "tspell": ["zap", 1.0], "zap": ["storm", 0.35], "bolt": ["thunder", 1.0], "horn": ["horn", 1.0], "ram": ["crash", 1.0], "cartroll": ["cartroll", 0.8],
	"tide": ["splash", 0.3], "hightide": ["splash", 0.6], "wave": ["wave", 1.0],      # Rising Tide, the same at 6 Tidefolk, and Oren's wave
	"captured": ["capture", 1.0], "captured_foe": ["capture", 0.6],      # the Outpost changes hands: yours, or the enemy's
	"gate_gold": ["bounty", 0.9],      # the gold you get for each quarter of the enemy tower's health (battle/bounty_text.gd)
	"giant_up": ["giant", 1.0]}      # the Sleeping Giant wakes (battle/sleeper.gd)

static func attack(type: String, element, name: String) -> String:
	if UNIT.has(name): return UNIT[name]
	if type == "caster": return ELEMENT.get(str(element), KIND.caster)
	return KIND.get(type, "sword")
