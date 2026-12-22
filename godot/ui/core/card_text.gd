# What the building cards say (docs/cards.md): the short ability lines (src/cards.js SHORT; data.js's full text stays the
# reference), the icon tooltips and a building's footprint. Plain data and text helpers, no nodes.
extends RefCounted

const GD := preload("res://godot/sim/game_data.gd")

# base id -> [ability name, what it does]
const SHORT := {
	"h_fire": ["Mark", "Your melee deal +30% to enemies it hits."],
	"h_frost": ["Guard", "Enemies in reach must attack Knights first."],
	"h_storm": ["Thunder charge", "Its first hit stuns the target for 1s."],
	"h_earth": ["Reach", "Pikemen hit flyers."],
	"h_shadow": ["Cloak", "Touching spawners' units can't be targeted until they attack."],
	"h_light": ["Devotion", "Your units near a Paladin take 15% less damage."],
	"d_fire": ["Flame spray", "Short range. Each burst hits up to 3 enemies in front."],
	"d_frost": ["Sunder", "Enemies hit take +25% damage for 3s."],
	"d_storm": ["Arc", "Touching spawners' attacks arc to 1 more enemy for 40%."],
	"d_earth": ["Quake", "Every hit slows the enemies around the target for 2s."],
	"d_shadow": ["Rune of Weakness", "Enemies hit deal 25% less damage for 3s."],
	"d_light": ["Bombard", "Long range. Splash (3 enemies), +50% to towers. Can't hit flyers."],
	"e_fire": ["Burn", "Enemies hit burn for 3s."],
	"e_frost": ["Dive", "Waits for the front lines to meet, then dives on ranged, casters and siege."],
	"e_storm": ["Piercing shot", "Each arrow also hits the enemy behind for 60%."],
	"e_earth": ["Regrowth", "Touching spawners' units heal 2% of their health a second."],
	"e_shadow": ["Finisher", "Double damage to enemies below 30% health."],
	"e_light": ["Moonrise", "The strongest touching spawner triggers twice a round."],
	"o_fire": ["Flings goblins", "Splash (3 enemies). Every 2nd shot drops a goblin. Can't hit flyers."],
	"o_frost": ["Pack", "+10% damage per other wolf nearby (max +30%)."],
	"o_storm": ["Sky hunters", "Flyers that deal +75% damage to other flyers."],
	"o_earth": ["Bloodlust", "+15% damage per kill (max +150%)."],
	"o_shadow": ["Snipe", "Shoots ranged units, casters and siege first."],
	"o_light": ["Spiked armor", "Melee attackers take 25% of their damage back."],
	"u_fire": ["Cinderburst", "Explodes when it dies, hitting up to 3 enemies."],
	"u_frost": ["Undying", "Touching spawners' units rise once as a Skeleton."],
	"u_storm": ["Life drain", "Heals 30% of the damage it deals."],
	"u_earth": ["Grave shot", "Splash (3 enemies). Its kills rise as your Skeletons. Can't hit flyers."],
	"u_shadow": ["Soul harvest", "Each Wraith kill makes later Wraiths 2% stronger."],
	"u_light": ["Mend", "Each attack heals the most wounded ally nearby."],
	"de_fire": ["Pact", "Touching spawners' units deal +35% damage but have 20% less health."],
	"de_frost": ["Ice spikes", "Every hit slows the target by 30%."],
	"de_storm": ["Tempest", "Splash (3 enemies). Each attack is 10% stronger than the last."],
	"de_earth": ["Tower dive", "Waits until your front line reaches the enemy tower, then flies straight at it."],
	"de_shadow": ["Hex", "Enemies hit deal 10% less damage for 3s."],
	"de_light": ["Lance charge", "Its first attack deals ×3 damage."],}
const AURA_TIP := "Aura: boosts the spawners it touches"
const ROLE_TIP := {"melee": "Melee: fights up close", "ranged": "Ranged: shoots from behind the front line", "caster": "Caster: magic from range",
	"siege": "Siege: long range, hits hard, can't hit flyers", "flying": "Flying: only Reach, ranged and casters can hit it"}
const ARM := ["Unarmored", "Light", "Medium", "Heavy"]
const DMG := ["Slashing", "Piercing", "Magic", "Siege"]

static func base_id(def: Dictionary) -> String:
	return str(def.get("base", def.id))

static func short(def: Dictionary) -> Array:
	return SHORT.get(base_id(def), ["", str(def.get("text", ""))])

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

# ---------- the footprint ----------
# the tiles a building covers, as [Vector2i] from (0, 0): its own cell list when it has one (`cells` or `shape`, a list of
# [x, y]), else its whole w by h. x: a building definition, or a building placed in a battle; turned: a quarter turn.
static func cells_of(x, turned := false) -> Array:
	var list = x.get("cells")
	if not (list is Array) or list.is_empty(): list = x.get("shape")
	var out: Array = []
	if list is Array and not list.is_empty():
		for c in list: out.append(Vector2i(int(c[0]), int(c[1])))
	else:
		for y in int(x.get("h")):
			for cx in int(x.get("w")): out.append(Vector2i(cx, y))
	if turned: out = out.map(func(c): return Vector2i(-c.y, c.x))
	var lo := Vector2i(999, 999)
	for c in out: lo = Vector2i(mini(lo.x, c.x), mini(lo.y, c.y))
	return out.map(func(c): return c - lo)

static func cells_tip(cells: Array) -> String:
	return "Takes %d tile%s" % [cells.size(), "" if cells.size() == 1 else "s"]

# ---------- lines ----------
# "2× Pikeman": what a spawner sends out each round, or "" for an aura
static func unit_lead(def: Dictionary) -> String:
	return "%d× %s" % [int(def.unit.n), def.unit.name] if def.get("unit") != null else ""

# the ability, as a BBCode line for a RichTextLabel
static func ability_bb(def: Dictionary) -> String:
	var s := short(def)
	return ("[b]%s:[/b] " % s[0] if s[0] != "" else "") + str(s[1])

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
