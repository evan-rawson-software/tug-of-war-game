# What an upgrade between battles makes of a building, before you pick it (Evan, 2026-12-26: "I should see the new numbers for the upgraded
# versions of the buildings so I can judge which one to pick"): its old and new roll, and the numbers that change, old → new, green when they
# go up. An upgrade never lowers the building's own, but one whose roll gets too good for Rough Diamond loses that bonus (Evan, 2026-12-26:
# "No, lose it"), so a number can fall: it is red. On the cards of the upgrade shelf (screen.gd) and on the chosen one's sheet. Run.upgraded() says what
# it becomes, and that is exactly what it gets. And what the Alchemist's Vat takes (dipped): the health alone, in red.
extends RefCounted

const Run := preload("res://godot/run/run.gd")
const Sim := preload("res://godot/sim/sim.gd")
const CT := preload("res://godot/ui/core/card_text.gd")
const Icons := preload("res://godot/ui/core/icons.gd")
const RollMark := preload("res://godot/ui/core/roll_mark.gd")
const GEM := "r_gem"

# {from, to: the ranks of its rolls (the same when it gets a level instead), level: [old, new] or null, rows: [{icon, was, now, way (1 up,
# 0 the same, -1 down), tip}], unit: whether those are a unit's health and damage, loses: the relic whose bonus it no longer gets, "" for none,
# roll: how much of its usual effect an aura then has}
static func of(run: Dictionary, e: Dictionary) -> Dictionary:
	var next := Run.upgraded(run, e)
	var a: Dictionary = Run.defFor(e)
	var b: Dictionary = Run.defFor(next)
	var la := 1 + Run.headOf(e) + Run.arriveUp(run)
	var lb := 1 + Run.headOf(next) + Run.arriveUp(run)
	var out := {"from": Run.rollRank(e.get("roll")), "to": Run.rollRank(next.get("roll")), "level": [la, lb] if lb > la else null, "unit": a.get("unit") != null, "rows": [], "loses": "", "roll": float(b.get("supRoll", 1.0))}
	if out.unit:
		var u := sent(run, a, la)
		var v := sent(run, b, lb)
		if run.get("relics", []).has(GEM) and Sim.rough(a) and not Sim.rough(b): out.loses = GEM
		out.rows = [_row(Icons.heart(), u.hp, v.hp, CT.hp, "Health"), _row(Icons.sword(), u.dmg, v.dmg, CT.num, "Damage")]
	else:   # an aura's two rolls make one number: the damage it gives
		var gives := func(d: Dictionary, lv: int) -> float: return (Sim.supportMult(lv) - 1) * float(d.get("supRoll", 1.0))
		out.rows = [_row(Icons.sword(), gives.call(a, la), gives.call(b, lb), func(x): return "+" + CT.pct1(x), "Damage for units from adjacent buildings")]
	return out

# the unit a building of yours sends at this level, with what your run gives it wherever the building stands: its relics and an Endless run's
# boons. The same numbers as on its card in battle (battle_controller.gd card_unit). Every screen of a run that shows a building you own
# or are offered asks this (Kit.sheet's "mine"), so they all say the same (Evan, 2026-12-27, about the deck: "Yes, include them"; about offers: "Yes, show that")
static func sent(run: Dictionary, def: Dictionary, level: int) -> Dictionary:
	var u := Sim.arrivalUnit(def, level)
	var rules := Run.relicRules(run)
	var up := Run.boonSum(run)
	if rules.has("egg"): u = Sim.hatched(def, u)
	var k := relics(rules, def)
	return u.merged({"hp": u.hp * k * (1 + up.get("hp", 0.0)), "dmg": u.dmg * k * (1 + up.get("dmg", 0.0)), "ivl": u.ivl / (1 + up.get("haste", 0.0))}, true)

# health and damage from the relics that add to every building they count, wherever it stands (as Sim.relicStats)
static func relics(rules: Dictionary, def: Dictionary) -> float:
	return 1.0 + Sim.C("nest") * Sim.num(rules.get("nest")) + (Sim.C("gem") if rules.get("gem") and Sim.rough(def) else 0.0)

# before the Alchemist's Vat and after it. No "from" and "to": its roll stays
static func dipped(run: Dictionary, e: Dictionary) -> Dictionary:
	var hp := func(vat: bool) -> float: return sent(run, Run.defFor(e.merged({"vat": vat}, true)), 1 + Run.headOf(e) + Run.arriveUp(run)).hp
	return {"level": null, "unit": true, "rows": [_row(Icons.heart(), hp.call(false), hp.call(true), CT.hp, "Health")]}

static func _row(icon: Texture2D, was: float, now: float, write: Callable, tip: String) -> Dictionary:
	var r := {"icon": icon, "was": write.call(was), "now": write.call(now), "tip": tip}
	r.way = signi(int(now > was) - int(now < was)) if r.was != r.now else 0
	return r

# on parchment
static func ink(way: int) -> Color: return RollMark.INK[[0, 2, 3][way + 1]]
# the same on the dark plate of a painted card
static func bright(way: int) -> Color: return [Color("#ff9a86"), Color("#fff8e6"), Color("#8fe07f")][way + 1]
