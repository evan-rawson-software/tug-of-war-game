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
	"Icefin": "spear", "Shellback": "bite", "Wavebreaker": "sword", "Moonray": "light", "Harpoon Cannon": "crossbow",
	"Cobblekin": "rock", "Gargoyle": "rock", "Stone Titan": "rock",
	"Wraith": "shadow", "Spark Drone": "storm",
	"Coldsteel Sentry": "crossbow", "Rimefiend": "frost", "Dawn Cannon": "cannon",
}
# a unit this list doesn't know yet, by its kind; a caster by its building's element
const KIND := {"soldier": "sword", "brute": "heavy", "archer": "bow", "flyer": "talon", "siege": "launch", "caster": "shadow"}
const ELEMENT := {"Fire": "fire", "Frost": "frost", "Storm": "storm", "Earth": "rock", "Shadow": "shadow", "Light": "light", "Aether": "frost"}   # aether: the glassy one
# what is heard as a shot strikes, by the kind of unit: [sound, loudness]
const LANDING := {"archer": ["arrowhit", 1.0], "siege": ["crash", 1.0]}

# abilities that are heard over the attack itself: [sound, loudness]. The rest have their attack's sound
const ABILITY := {
	"howl": ["howl", 1.0], "quake": ["quake", 0.7], "trample": ["quake", 0.7], "stomp": ["quake", 1.0], "dig": ["quake", 0.5], "surface": ["quake", 0.8],
	"challenge": ["shield", 1.0], "bristle": ["shield", 0.6], "lure": ["shield", 0.8], "consecrate": ["bless", 1.0], "charged": ["bless", 0.6],
	"snap": ["snap", 1.0], "split": ["pop", 1.0], "charge": ["charge", 1.0], "hook": ["chain", 1.0], "cinder": ["blast", 0.9], "blaze": ["blast", 0.7], "meltdown": ["blast", 1.0],
	"clap4": ["thunder", 0.6], "hammer": ["launch", 0.8],
	"riposte": ["sword", 1.0], "vanish": ["shadow", 0.6], "bark": ["bless", 0.5], "rebirth": ["bless", 0.9], "undying": ["hellgate", 0.6], "trophy": ["bones", 0.25], "blizzard": ["frost", 1.2], "inferno": ["blast", 0.7],
	"lance": ["launch", 0.7], "lance_hit": ["light", 1.2], "sunburst": ["bless", 1.0], "field": ["shield", 0.9], "rebuild": ["colossus", 0.6], "wake": ["quake", 1.0], "tremor": ["quake", 1.0], "song": ["bless", 0.5], "relight": ["bless", 0.6],
	"grave": ["bones", 0.9], "rise": ["bones", 0.9], "reassemble": ["bones", 1.0], "dive": ["dive", 1.0], "blink": ["shadow", 0.7], "gdive": ["dive", 1.0],
	# Dragonkin and Tidefolk (godot/battle/dragon_tide_fx.gd)
	"kindle": ["fire", 0.9], "dread": ["shadow", 0.9], "down": ["zap", 0.9], "boil": ["frost", 0.8], "breath": ["blast", 0.7], "sunthrow": ["light", 0.7], "hoard": ["shield", 1.0],
	"dragon": ["hellgate", 0.9], "dragonform": ["hellgate", 1.0], "fury": ["howl", 0.35], "moonmend": ["bless", 0.5], "grasp": ["chain", 0.9], "kraken": ["quake", 1.0], "tentacle": ["land", 0.5],
	"surge": ["charge", 0.4], "scales": ["fire", 0.4], "wings": ["dive", 1.0],
}
# new units coming onto the lane, by how (godot/battle/entrances.gd): a wave leaping out of its buildings is one sound. Skeletons, a Cobblekin put
# together again, a Titan, and a unit the Widow's Lantern brings back have their ability's above
const ARRIVAL := {"leap": ["muster", 1.0], "tumble": ["land", 1.0], "giant": ["colossus", 1.0], "gate": ["hellgate", 1.0], "drop": ["land", 1.5]}
# the battle's other effects: a tower's shot (its arrow, gun or spell: godot/battle/tower_shot.gd), lightning jumping between units, lightning from the sky
const EFFECT := {"tshot": ["bolt", 1.0], "tgun": ["gun", 1.0], "tspell": ["zap", 1.0], "zap": ["storm", 0.35], "bolt": ["thunder", 1.0], "horn": ["horn", 1.0], "ram": ["crash", 1.0], "cartroll": ["cartroll", 0.8],
	"tide": ["dive", 0.25], "hightide": ["dive", 0.6], "wave": ["quake", 1.2]}      # Rising Tide, the same at 6 Tidefolk, and Oren's wave

static func attack(type: String, element, name: String) -> String:
	if UNIT.has(name): return UNIT[name]
	if type == "caster": return ELEMENT.get(str(element), KIND.caster)
	return KIND.get(type, "sword")
