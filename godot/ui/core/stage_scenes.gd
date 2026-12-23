# What the unit stage plays for each building (unit_stage_rig.gd puts it on): a list of short scenes, shown one after
# another on repeat (Evan, 2026-12-23: "a looping animation of it moving, attacking and using its abilities one by one").
# Every scene is a tiny battle fought by the game's own rules (godot/sim/sim.gd), so what shows is what happens on the lane.
#
# A scene:
#   name    shown at the foot of the picture while it plays ("" none)
#   secs    how long it plays
#   cast    [{who, x, z, ...}]: who is "me" (the building's unit), "dummy" (stage_dummy.gd), another building's id or a
#           summon's key; x and z are metres of lane from the middle of the stage, your side to the left (below 0)
#           foe    true: on the enemy's side (dummies always are)
#           hp     its health: above 0 to 1 a share of its own, more a number (a dummy's: how many of my blows it stands, 8)
#           set    {property: value} put on the unit after it is made (cd, howlCd, shield ...)
#           spec   {number or trait: value} changed before it is made
#           at     the second it comes in (0)
#   view    [{x, z, y}] more points the picture must hold (the cast at the start is always in it)
#   plain   true: my unit without its abilities (the first scene: only how it moves and strikes)
extends RefCounted

const FAR := Vector2(6.0, 9.0)   # units that shoot stand this far off (metres of lane): the picture is too small for their true range
const TURN := 1.5          # the dummy stands this much nearer the camera than my unit, so neither hides the other

static func plan(def: Dictionary, _level := 1, _path = null) -> Array:
	return [walk_and_strike(def.unit)]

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
