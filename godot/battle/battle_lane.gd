# Where the lane is in the world, shared by every part of the battle view: the same mapping as src/lane3d.js, so the
# Godot battle reads like the browser demo. The lane runs along x (pos 0 at the player's tower, 100 at the enemy's),
# lat across it along z.
extends RefCounted

const SX := 0.5          # world units per lane unit along the lane
const SZ := 0.85         # across the lane (visual only: the rules keep their lane)
const LANE_HALF := 7.0
const TOWER_X := [-26.75, 26.75]   # wx(-3.5), wx(103.5)
const DT := 0.05         # the battle's tick

# team colours (units3d.js TEAMS): main cloth, trim, glow
const TEAMS := [
	{"main": "#3d6fd6", "trim": "#263f7d", "glow": "#8fd0ff"},
	{"main": "#cc4538", "trim": "#7c2a22", "glow": "#ffb27a"},
]
const ECOL := {"Fire": "#F28A3C", "Frost": "#9FD8F5", "Storm": "#D9C8FF", "Earth": "#C9A66B", "Shadow": "#B9A4E6", "Light": "#F2E3A0"}
const FCOL := {"Humans": "#3F6FB5", "Dwarves": "#A8742A", "Elves": "#2E8B57", "Orcs": "#8A4B2A", "Undead": "#6B5B95", "Demons": "#A12F3B"}
# co-op: the ring under each player's units
const PLAYER_COLS := ["#D9A441", "#4FC1B0", "#E07BB5", "#9ACD5A"]

static func wx(pos: float) -> float:
	return (pos - 50.0) * SX

static func wz(lat: float) -> float:
	return lat * SZ
