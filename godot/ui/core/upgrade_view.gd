# What an upgrade between battles makes of a building, before you pick it (Evan, 2026-12-26: "I should see the new numbers for the upgraded
# versions of the buildings so I can judge which one to pick"): its old and new roll, and the numbers that change, old → new, green when they
# go up (an upgrade never lowers one). On the cards of the upgrade shelf (screen.gd) and on the chosen one's sheet. Run.upgraded() says what
# it becomes, and that is exactly what it gets. And what the Alchemist's Vat takes (dipped): the health alone, in red.
extends RefCounted

const Run := preload("res://godot/run/run.gd")
const Sim := preload("res://godot/sim/sim.gd")
const CT := preload("res://godot/ui/core/card_text.gd")
const Icons := preload("res://godot/ui/core/icons.gd")
const RollMark := preload("res://godot/ui/core/roll_mark.gd")

# {from, to: the ranks of its rolls (the same when it gets a level instead), level: [old, new] or null, rows: [{icon, was, now, way (1 up,
# 0 the same, -1 down), tip}], unit: whether those are a unit's health and damage, roll: how much of its
# usual effect an aura then has}
static func of(run: Dictionary, e: Dictionary) -> Dictionary:
	var next := Run.upgraded(run, e)
	var a: Dictionary = Run.defFor(e)
	var b: Dictionary = Run.defFor(next)
	var la := 1 + Run.headOf(e) + Run.arriveUp(run)
	var lb := 1 + Run.headOf(next) + Run.arriveUp(run)
	var out := {"from": Run.rollRank(e.get("roll")), "to": Run.rollRank(next.get("roll")), "level": [la, lb] if lb > la else null, "unit": a.get("unit") != null, "rows": [], "roll": float(b.get("supRoll", 1.0))}
	if out.unit:
		var u := Sim.arrivalUnit(a.unit, la)
		var v := Sim.arrivalUnit(b.unit, lb)
		out.rows = [_row(Icons.heart(), u.hp, v.hp, CT.hp, "Health"), _row(Icons.sword(), u.dmg, v.dmg, CT.num, "Damage")]
	else:   # an aura's two rolls make one number: the damage it gives
		var gives := func(d: Dictionary, lv: int) -> float: return (Sim.supportMult(lv) - 1) * float(d.get("supRoll", 1.0))
		out.rows = [_row(Icons.sword(), gives.call(a, la), gives.call(b, lb), func(x): return "+" + CT.pct1(x), "Damage for units from adjacent buildings")]
	return out

# before the Alchemist's Vat and after it. No "from" and "to": its roll stays
static func dipped(run: Dictionary, e: Dictionary) -> Dictionary:
	var hp := func(vat: bool) -> float: return Sim.arrivalUnit(Run.defFor(e.merged({"vat": vat}, true)).unit, 1 + Run.headOf(e) + Run.arriveUp(run)).hp
	return {"level": null, "unit": true, "rows": [_row(Icons.heart(), hp.call(false), hp.call(true), CT.hp, "Health")]}

static func _row(icon: Texture2D, was: float, now: float, write: Callable, tip: String) -> Dictionary:
	var r := {"icon": icon, "was": write.call(was), "now": write.call(now), "tip": tip}
	r.way = 0 if r.was == r.now else 1 if now > was else -1
	return r

# on parchment
static func ink(way: int) -> Color: return RollMark.INK[[0, 2, 3][way + 1]]
