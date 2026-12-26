# Where the lane is in the world, shared by every part of the battle view.
# The lane runs along x (pos 0 at the player's tower, st.laneLen at the enemy's),
# lat across it along z. The fields are laid out for a lane LEN long and stretch from there: your end stays where it is, and
# the enemy's tower stands further off (foe_x). Solo's is longer than that (CFG.laneLen), co-op's longer still, and wider.
extends RefCounted

const SX := 0.5          # world units per lane unit along the lane
const SZ := 0.85         # across the lane (visual only: the rules keep their lane)
const LANE_HALF := 7.0
const LEN := 100.0
const TOWER_X := [-26.75, 26.75]   # wx(-3.5), wx(103.5); the enemy's on a lane LEN long, else foe_x()
const DT := 0.05         # the battle's tick

# team colours: main cloth, trim, glow
const TEAMS := [
	{"main": "#3d6fd6", "trim": "#263f7d", "glow": "#8fd0ff"},
	{"main": "#cc4538", "trim": "#7c2a22", "glow": "#ffb27a"},
]
const ECOL := {"Fire": "#F28A3C", "Frost": "#9FD8F5", "Storm": "#D9C8FF", "Earth": "#C9A66B", "Shadow": "#B9A4E6", "Light": "#F2E3A0", "Aether": "#8DF5D0"}
const FCOL := {"Humans": "#3F6FB5", "Dwarves": "#A8742A", "Elves": "#2E8B57", "Orcs": "#8A4B2A", "Undead": "#6B5B95", "Demons": "#A12F3B", "Beastkin": "#8A9430", "Automata": "#2F8A8F"}
# co-op: the ring under each player's units, the decided colours and
# their Colourblind-safe swaps (Yellow, Green, Pink, White)
const PLAYER_COLS := ["#F2C744", "#3FD6C6", "#C08CFF", "#FF8FC0"]
const PLAYER_COLS_SAFE := ["#F0E442", "#009E73", "#CC79A7", "#FFFFFF"]

static func player_col(i: int) -> String:
	var ml = Engine.get_main_loop()
	var gs = (ml as SceneTree).root.get_node_or_null("GameSettings") if ml is SceneTree else null
	var safe: bool = gs != null and str(gs.access.get("colors")) == "safe"
	return (PLAYER_COLS_SAFE if safe else PLAYER_COLS)[i % 4]

static func wx(pos: float) -> float:
	return (pos - 50.0) * SX

# where the enemy's tower stands on a lane this long
static func foe_x(lane_len: float) -> float:
	return TOWER_X[1] + (lane_len - LEN) * SX

static func wz(lat: float) -> float:
	return lat * SZ

# How the lane lies on the ground. It runs straight, but a Split Lane battle has two: they leave each tower's ground together, part
# (FORK metres from it) and run side by side with a drop between them. Only the drawing knows: the rules keep one straight lane
# with a chasm down its middle (Sim.stripAt), and nothing one unit does reaches the other lane, so how far apart they lie changes no fight.
class Way:
	var gap := 0.0                     # how far each lane moves out from the middle; 0: there is one lane
	var full := 0.0                    # and how many metres from a tower they are all the way apart: wider lanes take longer, so units never seem to run there
	var x0: float = TOWER_X[0]         # the towers, in the world
	var x1: float = TOWER_X[1]

	# at x in the world: how far out the lanes are there, and how fast they part
	func out(x: float) -> float:
		if gap == 0.0: return 0.0
		return gap * smoothstep(FORK, full, minf(x - x0, x1 - x))
	func slope(x: float) -> float:
		return (out(x + 0.25) - out(x - 0.25)) * 2.0 if gap else 0.0

	# a place of the rules on the ground
	func z(pos: float, lat: float) -> float:
		if gap == 0.0: return lat * SZ
		var o := out((pos - 50.0) * SX)
		return lat * SZ + (-o if lat < 0.0 else o)
	func at(pos: float, lat: float, y := 0.0) -> Vector3:
		return Vector3((pos - 50.0) * SX, y, z(pos, lat))

const FORK := 4.4                      # metres from a tower: where the lanes begin to part
const SWING := 2.9                     # metres along the lane they take for every metre outward
const GAP := 4.0                       # GAP metres each, a little more on co-op's wider lanes, which are seen from further off
const GAP_WIDER := 0.18                # for every metre of lane_half more

static func way(st: Dictionary) -> Way:
	var w := Way.new()
	w.x1 = foe_x(st.get("laneLen", LEN))
	# two lanes open to both armies: Split Lane. The Sundered Field's strips, one for each player, lie side by side
	if int(st.get("strips", 0)) == 2 and st.sides[0].strip < 0: w.gap = GAP + GAP_WIDER * (float(st.get("laneHalf", LANE_HALF)) - LANE_HALF)
	w.full = FORK + SWING * w.gap
	return w
