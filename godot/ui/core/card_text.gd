# What the building cards say (docs/cards.md): the short ability and partner lines (src/cards.js SHORT, copied as is;
# data.js's full text stays the reference) and the icon tooltips. Plain data and text helpers, no nodes.
extends RefCounted

const GD := preload("res://godot/sim/game_data.gd")

# base id -> [ability name, what it does, what the partner gets]
const SHORT := {
	"h_fire": ["Mark", "Your melee deal +30% to enemies it hits.", "Its units Mark too."],
	"h_frost": ["Guard", "Enemies in reach must attack Knights first.", "Its units take 20% less damage."],
	"h_storm": ["Thunder charge", "Its first hit stuns the target for 1s.", "Its units' first hit stuns for 1s."],
	"h_earth": ["Reach", "Pikemen hit flyers.", "Its melee units gain Reach."],
	"h_shadow": ["Cloak", "Touching spawners' units can't be targeted until they attack.", "Its units' first attack is a critical hit."],
	"h_light": ["Devotion", "Your units near a Paladin take 15% less damage.", "Its units take another 10% less damage near Paladins."],
	"d_fire": ["Flame spray", "Short range. Each burst hits up to 3 enemies in front.", "Its units set what they hit burning for 2s."],
	"d_frost": ["Sunder", "Enemies hit take +25% damage for 3s.", "Its units gain Sunder."],
	"d_storm": ["Arc", "Touching spawners' attacks arc to 1 more enemy for 40%.", "Its units' first hit stuns."],
	"d_earth": ["Quake", "Every hit slows the enemies around the target for 2s.", "Its units get +20% health."],
	"d_shadow": ["Rune of Weakness", "Enemies hit deal 25% less damage for 3s.", "Its units gain Rune of Weakness."],
	"d_light": ["Bombard", "Long range. Splash (3 enemies), +50% to towers. Can't hit flyers.", "Its units deal +50% to towers."],
	"e_fire": ["Burn", "Enemies hit burn for 3s.", "Its units gain Burn."],
	"e_frost": ["Dive", "Waits for the front lines to meet, then dives on ranged, casters and siege.", "Its units move 25% faster."],
	"e_storm": ["Piercing shot", "Each arrow also hits the enemy behind for 60%.", "Its units gain Piercing shot."],
	"e_earth": ["Regrowth", "Touching spawners' units heal 2% of their health a second.", "Its units get +20% health."],
	"e_shadow": ["Finisher", "Double damage to enemies below 30% health.", "Its units gain Finisher."],
	"e_light": ["Moonrise", "The strongest touching spawner triggers twice a round.", "It triggers twice too."],
	"o_fire": ["Flings goblins", "Splash (3 enemies). Every 2nd shot drops a goblin. Can't hit flyers.", "It makes 1 extra unit."],
	"o_frost": ["Pack", "+10% damage per other wolf nearby (max +30%).", "Its units move 20% faster."],
	"o_storm": ["Sky hunters", "Flyers that deal +75% damage to other flyers.", "This Roost makes 1 extra rider."],
	"o_earth": ["Bloodlust", "+15% damage per kill (max +150%).", "Its units gain Bloodlust."],
	"o_shadow": ["Snipe", "Shoots ranged units, casters and siege first.", "Its units' first attack is a critical hit."],
	"o_light": ["Spiked armor", "Melee attackers take 25% of their damage back.", "Its units gain Spiked armor."],
	"u_fire": ["Cinderburst", "Explodes when it dies, hitting up to 3 enemies.", "Its units explode on death too."],
	"u_frost": ["Undying", "Touching spawners' units rise once as a Skeleton.", "Its units slow what they hit."],
	"u_storm": ["Life drain", "Heals 30% of the damage it deals.", "Its units gain Life drain."],
	"u_earth": ["Grave shot", "Splash (3 enemies). Its kills rise as your Skeletons. Can't hit flyers.", "Its units get +20% health."],
	"u_shadow": ["Soul harvest", "Each Wraith kill makes later Wraiths 2% stronger.", "Its kills feed the harvest."],
	"u_light": ["Mend", "Each attack heals the most wounded ally nearby.", "Its units regenerate."],
	"de_fire": ["Pact", "Touching spawners' units deal +35% damage but have 20% less health.", "Its units keep full health."],
	"de_frost": ["Ice spikes", "Every hit slows the target by 30%.", "Its units slow what they hit."],
	"de_storm": ["Tempest", "Splash (3 enemies). Each attack is 10% stronger than the last.", "Its attacks arc to 1 more enemy."],
	"de_earth": ["Tower dive", "Waits until your front line reaches the enemy tower, then flies straight at it.", "Its units deal +50% to towers."],
	"de_shadow": ["Hex", "Enemies hit deal 10% less damage for 3s.", "Its units Hex what they hit."],
	"de_light": ["Lance charge", "Its first attack deals ×3 damage.", "Its units' first attack is a critical hit."],}
const ROLE := {"melee": "Melee", "ranged": "Ranged", "caster": "Caster", "siege": "Siege", "flying": "Flying"}
const KIND := {"spawner": "Spawner", "aura": "Aura"}
const KIND_TIP := {"spawner": "Spawner: sends units up the lane each round", "aura": "Aura: boosts the spawners it touches"}
const ROLE_TIP := {"melee": "Melee: fights up close", "ranged": "Ranged: shoots from behind the front line", "caster": "Caster: magic from range",
	"siege": "Siege: long range, hits hard, can't hit flyers", "flying": "Flying: only Reach, ranged and casters can hit it"}
const ARM := ["Unarmored", "Light", "Medium", "Heavy"]
const DMG := ["Slashing", "Piercing", "Magic", "Siege"]

static func base_id(def: Dictionary) -> String:
	return str(def.get("base", def.id))

static func short(def: Dictionary) -> Array:
	return SHORT.get(base_id(def), ["", str(def.get("text", "")), str(def.get("adjText", ""))])

static func partner_who(def: Dictionary) -> String:
	return "Partner: a touching %s of the %s element from another faction" % ["spawner" if "spawner" in str(def.get("adjText", "")) else "building", def.element]

static func dmg_tip(dt: String) -> String:
	GD.ensure()
	var tt: Dictionary = GD.TYPE_TABLE[dt]
	var s := ""
	var w := ""
	for a in ARM:
		if s == "" and float(tt[a]) > 1: s = a
		if w == "" and float(tt[a]) < 1: w = a
	var out := dt + " damage"
	if s != "": out += ": strong vs " + s
	if w != "": out += (", " if s != "" else ": ") + "weak vs " + w
	if dt == "Siege": out += ", +%d%% vs towers" % roundi((float(GD.CFG.structSiege) - 1) * 100)
	return out

static func arm_tip(at: String) -> String:
	GD.ensure()
	var w := ""
	var r := ""
	for d in DMG:
		if w == "" and float(GD.TYPE_TABLE[d][at]) > 1: w = d
		if r == "" and float(GD.TYPE_TABLE[d][at]) < 1: r = d
	var out := at + " armor"
	if w != "": out += ": weak to " + w
	if r != "": out += (", " if w != "" else ": ") + "resists " + r
	return out

# numbers as the demo writes them: 7 not 7.0, 1.2 stays 1.2
static func num(v) -> String:
	var f := float(v)
	if is_equal_approx(f, roundf(f)):
		return str(int(roundf(f)))
	return str(snappedf(f, 0.1))

static func pct(x) -> String:
	return "%d%%" % roundi(float(x) * 100)

# the ability, as a BBCode line for a RichTextLabel
static func ability_bb(def: Dictionary) -> String:
	var s := short(def)
	return ("[b]%s:[/b] " % s[0] if s[0] != "" else "") + str(s[1])

static func partner_line(def: Dictionary) -> String:
	return str(short(def)[2])

static func path_lines(def: Dictionary) -> Array:
	GD.ensure()
	var out := []
	var p = def.get("paths")
	if p == null:
		return out
	for k in ["A", "B"]:
		if p.has(k):
			out.append([k, str(p[k].name), str(p[k].text), bool(p[k].get("grow", false))])
	return out
