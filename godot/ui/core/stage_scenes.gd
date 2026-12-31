# What the unit stage plays for each building (unit_stage_rig.gd puts it on): short scenes, one after another on repeat (Evan,
# 2026-12-23: "a looping animation of it moving, attacking and using its abilities one by one"). First the unit moves in and
# strikes; then its ability; then its path's, once it has one (or while the player points at that path on the sheet).
# Every scene is a tiny battle fought by the game's own rules (godot/sim/sim.gd), so what shows is what happens on the lane.
# The abilities' scenes are in stage_plays/, a file for each faction, under the building's id ("h_fire") and the id with the
# path's letter ("h_fireA"); a hero's under the id with the level that teaches the ability ("n_brunna1"). godot/tests/stage_test.gd plays them all and checks that each ability really happens (`shows`).
#
# A scene:
#   secs    how long it plays (keep it short: 2 to 4 seconds)
#   cast    who is in it, a list. The first one is always my unit:
#           who    "me"      my unit, as the building sends it. More of them are its comrades
#                  "dummy"   the practice dummy: it stands still and does nothing (stage_dummy.gd)
#                  "brute", "archer", "caster", "flyer", "siege"  a plain unit of that kind (EXTRAS), without an ability
#                  or another building's id or a summon's key, without an ability
#           x, z   where, in metres of lane from the middle of the stage: x to the right, toward the enemy; z toward the camera
#           foe    true: on the enemy's side. Dummies always are; the others are mine unless it says so
#           still  true: it doesn't walk (dummies never do)
#           dmg    what one of its blows takes, as a share of my unit's health (0 for all but "me")
#           life   its full health, counted in my unit's blows (a dummy's is 8; others have their own)
#           hp     the share of its health it starts with, 0 to 1
#           spec   {number or trait: value} changed before it is made (rng, spd, ivl; anything else is a trait)
#           set    {property: value} set on the Unit after it is made (cd, howlCd, shield ...)
#           at     the second it comes in (0)
#   do      what happens to them: [{at: second, who: place in the cast, ...}] with one or more of
#           hp: its health drops or rises to this share; kill: true, it falls; gone: true, it vanishes (Recast); by: place in the cast of who gets the kill;
#           set: {property: value}; wake: n, it steps out of the Titan's Cradle as the n-th of them. Or {at, volley: true}: Opening volley, which the rules shoot as a round starts;
#           {at, wave: true}: Oren's wave
#   view    [{x, z, y}] more points the picture must hold (the cast that starts in it is always in the picture)
#   siege   true: it plays before the enemy's tower, which stands TOWER_X to the right of the middle
#   shows   what must happen: ability events by name (docs/unit-abilities.md) or fx kinds ("zap", "burst"), "gold" (the
#           fallen bring gold), or
#           [place in the cast, "property"]: that property of that unit goes above 0 (or true). A list; all of them
#   name    given by plan(): the ability's name, shown at the foot of the picture
#   knows   given by plan(): how many of its abilities a hero has here
extends RefCounted

const Sim := preload("res://godot/sim/sim.gd")
const TOWER_X := 9.0       # where the enemy's tower stands in a siege
const FAR := Vector2(6.0, 9.0)   # units that shoot stand this far off (metres of lane): the picture is too small for their true range
const TURN := 1.5          # the dummy stands this much nearer the camera than my unit, so neither hides the other
const EXTRAS := {"brute": "o_earth", "archer": "h_fire", "caster": "u_light", "flyer": "b_storm", "siege": "o_fire"}
# by the start of a building's id. An event can change the faction it counts as, not what its unit does
const PLAYS := {
	"h": preload("res://godot/ui/core/stage_plays/humans.gd"),
	"d": preload("res://godot/ui/core/stage_plays/dwarves.gd"),
	"e": preload("res://godot/ui/core/stage_plays/elves.gd"),
	"o": preload("res://godot/ui/core/stage_plays/orcs.gd"),
	"u": preload("res://godot/ui/core/stage_plays/undead.gd"),
	"de": preload("res://godot/ui/core/stage_plays/demons.gd"),
	"b": preload("res://godot/ui/core/stage_plays/beastkin.gd"),
	"a": preload("res://godot/ui/core/stage_plays/automata.gd"),
	"dr": preload("res://godot/ui/core/stage_plays/dragonkin.gd"),
	"t": preload("res://godot/ui/core/stage_plays/tidefolk.gd"),
	"c": preload("res://godot/ui/core/stage_plays/commanders.gd"),
	"q": preload("res://godot/ui/core/stage_plays/uniques.gd"),
	"n": preload("res://godot/ui/core/stage_plays/heroes.gd"),
}

static func plan(def: Dictionary, path = null, level := 1) -> Array:
	var out := [walk_and_strike(def.unit)]
	if Sim.isHero(def):   # all that it has learnt by this level
		var knows := Sim.known(def, level)
		for i in knows.size():
			var one := play(def, str(i + 1))
			if not one.is_empty(): out.append(one.merged({"name": str(knows[i].name), "knows": i + 1}))
		return out
	var own := play(def)
	if not own.is_empty(): out.append(own.merged({"name": str(def.card.name)}))
	var more := play(def, str(path)) if path != null else {}
	if not more.is_empty(): out.append(more.merged({"name": str(def.paths[path].name)}))
	return out

static func play(def: Dictionary, path := "") -> Dictionary:
	var id: String = Sim.base_id(def)
	var by: Variant = PLAYS.get(id.get_slice("_", 0))
	return by.PLAYS.get(id + path, {}) if by != null else {}

# where my unit stops to strike: its own range for those who fight close, nearer than in battle for those who shoot
static func reach(rng: float) -> float:
	return rng if rng <= 4.0 else remap(clampf(rng, 6.0, 24.0), 6.0, 24.0, FAR.x, FAR.y)

# it comes in at its own speed, then strikes the dummy a few times. The faster it is, the more ground the picture shows
static func walk_and_strike(u: Dictionary) -> Dictionary:
	var r := reach(float(u.rng)) - 0.1
	var turn := TURN + (0.7 if u.get("rad") else 0.0)      # giants hide more
	var gap := sqrt(r * r - turn * turn)
	var spd := float(u.spd)
	var seen := clampf(spd * 0.85, 3.2, 7.2)       # metres of its way in the picture
	var walk := clampf((seen + 3.0) / spd, 1.0, 1.7)
	var blows := clampi(floori(3.4 / float(u.ivl)), 0, 2)
	return {"name": "", "secs": walk + 1.6 + blows * float(u.ivl), "plain": true, "walk": walk,
		"cast": [{"who": "me", "x": -gap / 2.0, "z": -turn / 2.0}, {"who": "dummy", "x": gap / 2.0, "z": turn / 2.0}],
		"view": [{"x": -gap / 2.0 - seen, "z": -turn / 2.0, "y": 0.6}]}
