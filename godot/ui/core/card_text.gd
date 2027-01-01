# What the building cards say (docs/cards.md): the short ability lines (written once, as each building's "card" in
# godot/data/game_data.json), the icon tooltips and a building's footprint. Plain data and text helpers, no nodes.
extends RefCounted

const GD := preload("res://godot/sim/game_data.gd")

const AURA_TIP := "Aura: affects units from adjacent buildings"
const ROLE_TIP := {"melee": "Melee: fights up close", "ranged": "Ranged: attacks from a distance", "caster": "Caster: magic attacks from a distance",
	"siege": "Siege: longest range, +50% damage to towers, can't hit flyers", "flying": "Flying: most melee units can't hit it"}
# what a unit is good for, in a word (each building's "role" in godot/data/game_data.json; docs/roles.md), and its tooltip
const ROLES := {
	"Fighter": "Even health and damage",
	"Tank": "Lots of health, little damage",
	"Assassin": "High damage, low health. Hard to hit or gets behind the front line",
	"Glass cannon": "High damage from far away, very low health",
	"Splash": "Hits several enemies at once",
	"Siege": "Best against towers",
	"Swarm": "Many weak units",
	"Support": "Makes your other units better",
	"Control": "Slows, stuns or moves enemies",
	"Anti-air": "Best against flyers",
	"Scaling": "Gets stronger as the battle goes on",
}
const ARM := ["Unarmored", "Light", "Medium", "Heavy"]
const DMG := ["Slashing", "Piercing", "Magic", "Siege"]

static func base_id(def: Dictionary) -> String:
	return str(def.get("base", def.id))

# [ability name, what it does]. paths: the upgrade paths it has ("A", "B"), which put their own numbers in it (a path's "card" in
# game_data.json: pairs of words, the old and the new)
static func short(def: Dictionary, paths := []) -> Array:
	var c = def.get("card")
	if c == null: return ["", str(def.get("text", ""))]
	var t := str(c.text)
	for p in paths:
		for x in def.paths[p].get("card", []): t = t.replace(x[0], x[1])
	return [str(c.name), t]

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

# "Heavy armor", but plain "Unarmored"
static func arm_name(at) -> String:
	return str(at) if str(at) == "Unarmored" else str(at) + " armor"

static func arm_tip(at: String) -> String:
	GD.ensure()
	var w := ""
	var r := ""
	for d in DMG:
		if w == "" and float(GD.TYPE_TABLE[d][at]) > 1: w = d
		if r == "" and float(GD.TYPE_TABLE[d][at]) < 1: r = d
	var out := arm_name(at)
	if w != "": out += ": weak to " + w
	if r != "": out += (", " if w != "" else ": ") + "resists " + r
	return out

# attack speed's tooltip, with the seconds as they are shown beside it: its number falls when it gets faster
static func haste_tip(secs: String) -> String: return "Attack speed: attacks every %ss" % secs

# numbers as people write them: 7 not 7.0, 1.2 stays 1.2
static func num(v) -> String:
	var f := float(v)
	if f >= 10000: return big(f)
	if is_equal_approx(f, roundf(f)):
		return str(int(roundf(f)))
	f = snappedf(f, 0.1)
	return str(int(roundf(f))) if is_equal_approx(f, roundf(f)) else str(f)

# a whole number with a comma at the thousands, as every gold and tower health is written: "950", "1,100", "−2,000" (a million and more as "1.23m")
static func whole(v) -> String:
	if float(v) >= 1e6: return big(v)
	var s := str(absi(roundi(v)))
	var out := ""
	while s.length() > 3:
		out = "," + s.right(3) + out
		s = s.left(s.length() - 3)
	return ("-" if roundi(v) < 0 else "") + s + out

# a unit's health or damage from 10,000 up, which only an Endless run reaches: "12.3k", "123k", "1.23m"; "" for a smaller one
static func big(v) -> String:
	var f := float(v)
	if roundf(f) < 10000: return ""
	var k := f / 1000.0
	if roundf(k) < 1000: return (str(snappedf(k, 0.1)).trim_suffix(".0") if k < 99.95 else str(roundi(k))) + "k"
	var m := f / 1000000.0
	return (str(snappedf(m, 0.01 if m < 9.995 else 0.1)) if m < 99.95 else str(roundi(m))) .trim_suffix(".0") + "m"
# whole health
static func hp(v) -> String:
	var b := big(v)
	return b if b != "" else str(roundi(v))

static func pct(x) -> String:
	return "%d%%" % roundi(float(x) * 100)

# with one decimal when it needs it (a rolled aura: 12.5%)
static func pct1(x) -> String:
	return num(float(x) * 100) + "%"

# ---------- the footprint ----------
# the tiles a building covers, as [Vector2i] from (0, 0): its own cell list when it has one (`cells`, a list of [x, y]),
# else its whole w by h. x: a building definition, or a building placed in a battle; turned: quarter turns clockwise.
static func cells_of(x, turned = 0) -> Array:
	var list = x.get("cells")
	var out: Array = []
	if list is Array and not list.is_empty():
		for c in list: out.append(Vector2i(int(c[0]), int(c[1])))
	else:
		for y in int(x.get("h")):
			for cx in int(x.get("w")): out.append(Vector2i(cx, y))
	for i in int(turned): out = out.map(func(c): return Vector2i(-c.y, c.x))
	var lo := Vector2i(999, 999)
	for c in out: lo = Vector2i(mini(lo.x, c.x), mini(lo.y, c.y))
	return out.map(func(c): return c - lo)

static func cells_tip(cells: Array) -> String:
	return "Takes %d tile%s" % [cells.size(), "" if cells.size() == 1 else "s"]

# ---------- the tower's element ----------
# what the tower's shots do with an element (sim.gd towerShot)
static func tower_shot(el: String) -> String:
	GD.ensure()
	var C: Dictionary = GD.CFG
	match el:
		"Fire": return "Shots also hit up to %d enemies beside the target for %s damage." % [int(C.splashCap) - 1, pct(C.towerSplash)]
		"Frost": return "Shots slow the target by %s." % pct(1 - C.chillSlow)
		"Storm": return "Shots have a %s chance to hit 2 more enemies for %s damage." % [pct(C.towerArc), pct(C.chainPct)]
		"Earth": return "Shots shield the ally nearest the target."
		"Shadow": return "Shots make the target miss %s of its attacks." % pct(C.towerBlind)
		"Light": return "Shots heal the most hurt ally near the tower."
	return ""

# ---------- lines ----------
# "2× Pikeman": what a spawner sends out each round, just the name of a hero, or "" for an aura
static func unit_lead(def: Dictionary) -> String:
	if def.get("hero", false): return str(def.unit.name)
	return "%d× %s" % [int(def.unit.n), def.unit.name] if def.get("unit") != null else ""

static func role(def: Dictionary) -> String: return str(def.get("role", ""))
static func role_tip(def: Dictionary) -> String: return "%s: %s" % [role(def), ROLES.get(role(def), "")] if role(def) != "" else ""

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
			out.append([k, str(p[k].name), str(p[k].text), bool(p[k].get("grow", false)) and not p[k].has("growTo"), int(p[k].get("growTo", 0))])
	return out
