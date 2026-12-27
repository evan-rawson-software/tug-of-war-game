# The battle screen's controller: what the player can do in a battle and what the screen says about it, with no nodes,
# so the screen and the headless test share it. The build
# strip's wording, cell taps, placing with Turn, upgrade and the path pick at level 4, sell, the gold mine, the tower,
# Start round, tapping a unit for its stats and kills, the scouting lists and the report. Rules always come from
# godot/sim/sim.gd; this file never changes them.
#
# The battle runs at a fixed 20 ticks a second (Sim CFG.dt) whatever the frame rate: advance(delta) runs the ticks due
# and leaves `alpha`, how far the drawing is into the next tick, for the 3D view's interpolation.
extends RefCounted

const Sim := preload("res://godot/sim/sim.gd")
const Coop := preload("res://godot/run/coop.gd")
const Hud := preload("res://godot/battle_ui/battle_hud.gd")
const GD := preload("res://godot/sim/game_data.gd")
const Look := preload("res://godot/battle_ui/ui_skin.gd")
const CT := preload("res://godot/ui/core/card_text.gd")
const Run := preload("res://godot/run/run.gd")
const RollMark := preload("res://godot/ui/core/roll_mark.gd")
const Uniques := preload("res://godot/ui/core/uniques.gd")
const Keys := preload("res://godot/battle_ui/keys.gd")
const ElementTip := preload("res://godot/ui/core/element_tip.gd")

signal changed                       # the base or the selection changed: redraw the build HUD and the board
signal phase_changed(from: String, to: String)
signal unit_stepped(id: int)         # Next unit went to this one: the screen brings it into view
signal acted(what: String, uid: int) # place, lift, upgrade, path, sell, mine, tower, element, refused: for the screen's sounds and sparkle

const TYPES := ["Slashing", "Piercing", "Magic", "Siege", "Other"]
const ARM := ["Unarmored", "Light", "Medium", "Heavy"]
const DMG := ["Slashing", "Piercing", "Magic", "Siege"]
const TRAIT := {
	"mark": "Mark", "guard": "Taunt", "reach": "Hits flyers", "cloak": "Stealth until it attacks", "lifesteal": "Lifesteal", "splash": "Splash",
	"slow": "Slows", "breach": "Breach shot", "heal": "Heals allies", "summonOnDeath": "Revives as a Skeleton",
	"deathBurst": "Explodes on death", "growOnKill": "Bloodlust", "execute": "Execute", "shred": "Vulnerable", "weaken": "Weaken", "pierce": "Pierce",
	"harpoon": "Harpoon", "backline": "Attacks the back line", "regen": "Regeneration", "bristle": "Thorns", "burn": "Burn", "chain1": "Chain",
	"towerDive": "Tower dive", "launch": "Goblin toss", "summonOnKill": "Kills become Skeletons", "harvest": "Soul harvest", "ramp": "Tempest",
	"charge": "Thunder charge", "consecrate": "Consecrate", "spray": "Flame spray",
	"quake": "Quake", "howl": "Howl", "snare": "Trap", "spears": "Set spears", "challenge": "Taunt", "feast": "Bone feast", "stomp": "Brimstone stomp",
	"trail": "Ember trail", "trample": "Trample", "mob": "Mob", "tunnel": "Tunnel", "pounce": "Pounce", "meltdown": "Meltdown", "lock": "Lock on", "relay": "Relay", "reassemble": "Reassemble", "lure": "Decoy", "hook": "Chain hook", "charged": "Charged shells", "unstoppable": "Can't be slowed or stunned",
	"muster": "Muster", "warSong": "War songs", "song": "Tower song", "echoNote": "Echoing note", "titan": "Slumber", "deathStun": "Last tremor",
	"graves": "Mass grave", "coins": "Burial coins", "recast": "Recast", "chimera": "Chimera", "tamer": "Litter", "plated": "Plating",
	"thorns": "Thorns", "shielded": "Shielded", "volatile": "Volatile", "freezing": "Freezing", "vampiric": "Vampiric",   # found with the building (RUN.TRAITS)
	"lonely": "Last of its kind",
}
const GOLD_T := "#f0cf85"
const MUTE_T := "#b8ad99"

static var speed := 1                # 1, 2 or 4: kept between battles (and saved, see load_prefs)
static var last_open := false   # the last round's damage while building: open stays open, from round to round and battle to battle
static var _prefs_loaded := false
const PREFS := "user://battle_ui.cfg"
const FRAME_MS := 40                 # co-op: the most time the rules take out of one frame

var st: Dictionary = {}
var setup: Dictionary = {}
var record = null
var me := 0                          # this player's side (0 solo; co-op players are 0, 2, 4, 6)
var sel_card := ""                   # the loadout card being placed, or the placed building being moved (carried)
var sel_uid := 0:                    # the placed building selected
	set(v): sel_uid = v; look = -1
var look := -1                       # co-op: whose it is, by player number, when it is only to be read (read()); -1: yours, to build with
var _tower_open := ""                # the pick asked for: the tower's "element" or "faction", or Fenja's "tame" (picking_element, picking_faction and picking_tame say whether it shows)
var sel_tower := false               # in a fight: your tower is selected, and picking an enemy has it shoot at that one
var _aim_sent := -1                  # co-op: the pick on its way to the host (-1: none, 0: back to the nearest)
var rot := 0                         # the card's quarter turns clockwise
var hint := ""
var just_placed := 0
var sel_unit := -1
var acc := 0.0
var alpha := 1.0
var paused := false
var access_speed := 1.0              # Accessibility: Battle speed (×1, ×0.75, ×0.5 of real time), on top of speed
var battle_n := 0
var _last_phase := ""
var fought := []           # each side's buildings as this round of combat began, or the last one while building: the sold ones too (damage_list.gd)
# co-op over the network (godot/net/coop_session.gd): every building action, the round start and the tower's target in a fight go through `net`,
# whose host puts them in one order and sends them back to every copy (lockstep: each copy runs the same battle from
# the same setup and the same ordered actions). null in a solo battle and in the local test battle.
#   net.battle_request(name, args) -> void   a building action of this player (or "ready" for the round)
#   net.battle_ready_count() -> Array        [ready players, players still in]
#   net.battle_is_ready() -> bool            this player is ready for the round
#   net.battle_team() -> Dictionary          {ready, away}, both by player number
#   net.vote_speed(v) -> void                this player's vote on the speed of the fight
#   net.battle_speeds() -> Dictionary        {votes, on}: everyone's vote by player number (0: they left), and the speed it runs at
#   net.battle_pace() -> float               how fast this copy runs the fight just now
#   net.battle_may_tick() -> bool            whether the next tick may run: a guest never goes past the host. Applies the targets picked before it
var net = null
var at := -1                         # co-op: whose base the view went close to (battle_screen.gd visit), by player number; -1: nobody's
var coop_names: Array = []           # co-op: the players' names, by player number (side = 2 × number)

# ---------- starting ----------
# the standalone test battle: the same shape Run.battleSetup returns (godot/run/run.gd), with a fixed loadout of six
# (two auras, spawners of every size), a head start on Ember Range so its path pick comes early, and two rule relics
# (Mixed Ranks Pennant, Lone Banner) so their markers show
static func sample_setup(seed_value := 7) -> Dictionary:
	GD.ensure()
	var en := Sim.rollEnemy(seed_value)
	return {
		"playerIds": ["h_fire", "d_frost", "e_earth", "o_earth", "h_shadow", "d_light"],
		"enemy": {"name": "Ashfang Warband", "factions": en.factions, "elements": en.elements, "pool": en.pool, "opening": en.opening, "seed": en.seed, "tier": 1},
		"opts": {
			"ai": {"delay": 1, "mistake": 0.15},
			"player": {"tagBonus": {}, "rules": {"pennant": true, "lone": true}, "towerHp": 0, "towerDmg": 0, "head": {"h_fire": 2}},
			"enemy": {},
		},
	}

# setup: {playerIds, enemy, opts} as Run.battleSetup returns it; opts: the shell's extras (record: {} for Echoes)
func start(s: Dictionary, opts: Dictionary = {}) -> void:
	GD.ensure()
	load_prefs()
	setup = s
	var o: Dictionary = (s.get("opts", {}) as Dictionary).duplicate()
	for k in opts: o[k] = opts[k]
	record = o.get("record")
	st = Sim.newBattle(s.playerIds, s.enemy, o)
	_sold.clear(); _came_at.clear(); _sent = 0
	battle_n += 1
	sel_card = side().loadout[0].id if side().loadout.size() else ""   # in co-op each player their own
	lane = Sim.laneFor(side())
	sel_tower = false; _aim_sent = -1; _tame_sent = false
	sel_uid = 0; _tower_open = ""; rot = 0; hint = ""; just_placed = 0; sel_unit = -1; acc = 0.0; alpha = 1.0; paused = false
	fought = []
	_last_phase = st.phase; at = -1
	changed.emit()

# goes on with a battle that is under way, right after start(): st0 is the same battle as it stands now (coop_session.gd catch_up)
func adopt(st0: Dictionary) -> void:
	st = st0
	_last_phase = st.phase
	lane = Sim.laneFor(side())
	fought = st.sides.map(func(s): return Sim.owned(s).filter(func(b): return b.placedRound < st.round or not is_build()))
	sel_card = ""
	for id in loadout_ids():
		if is_build() and sel_card == "": sel_card = id
	for u in st.units:
		var b = Sim.byUid(st.sides[u.owner], u.src) if u.src else null
		if b != null: _came_at[u.id] = b.level
	changed.emit()

func side():
	return st.sides[me]

func foe():
	return st.sides[me + 1]

func tower_side():
	return st.sides[side().team]

func players() -> int:
	return int(st.get("players", 1))

# ---------- co-op: everyone's base (Evan, 2026-12-26: "The bases should be all visible in the space behind the tower") ----------
# Every copy runs the whole battle, so the partners' bases are there to draw and to read, and nothing is sent. A building that isn't yours
# to change is only read: a partner's, and in a fight your own too
func looking() -> bool:
	return look >= 0

# the side that owns the building selected, else yours
func shown_side():
	return st.sides[2 * look] if looking() else side()

func partner_name(p: int) -> String:
	return str(coop_names[p]) if p < coop_names.size() else "Player %d" % (p + 1)

# selects a building of player p's
func read(p: int, uid: int) -> void:
	if st.is_empty() or st.phase == "over" or p < 0 or p >= players(): return
	var b = Sim.byUid(st.sides[2 * p], uid)
	if b == null or b.held: return
	sel_card = ""; sel_unit = -1; sel_tower = false; _tower_open = ""; rot = 0; hint = ""
	sel_uid = uid
	if 2 * p != me or not is_build(): look = p
	changed.emit()

func card_text(def: Dictionary) -> Dictionary:
	var s := CT.short(def)
	return {"a": s[0], "d": s[1]}

# ---------- the clock ----------
# runs the ticks due for delta seconds of real time; returns how many ran
func advance(delta: float) -> int:
	var n := 0
	if st.is_empty(): return 0
	if st.phase == "combat" and not paused:
		acc += delta * (net.battle_pace() if net != null else speed * access_speed)   # co-op: the speed the team voted for
		var most := 40
		var from := Time.get_ticks_msec()
		while acc >= Sim.C("dt") and st.phase == "combat" and n < most:
			if net != null and not net.battle_may_tick(): acc = Sim.C("dt"); break   # as far as the host has come: ready for the next one
			Sim.tick(st, Sim.C("dt")); acc -= Sim.C("dt"); n += 1
			# co-op: a computer too slow for the team's speed goes on drawing and falls behind instead; the others wait for it
			if net != null and Time.get_ticks_msec() - from > FRAME_MS: most = n
		if n >= most: acc = 0.0
		if st.phase != "combat": acc = 0.0
		alpha = clampf(acc / Sim.C("dt"), 0.0, 1.0)
	else:
		alpha = 1.0
	_check_phase()
	return n

func _check_phase() -> void:
	if st.phase == _last_phase: return
	var from := _last_phase
	_last_phase = st.phase
	if st.phase == "combat": fought = st.sides.map(func(s): return Sim.owned(s).duplicate())
	if st.phase == "build":   # a unit you were reading stays selected while it lives
		sel_uid = 0
		hint = ""
		for u in st.units:
			var b = Sim.byUid(st.sides[u.owner], u.src) if u.src and not _came_at.has(u.id) else null
			if b != null: _came_at[u.id] = b.level
		_tower_open = "tame" if can_tame() else ""; _tame_sent = false
	if sel_unit >= 0 and _unit(sel_unit) == null: sel_unit = -1
	if looking(): sel_uid = 0
	if st.phase != "combat": sel_tower = false; _aim_sent = -1
	phase_changed.emit(from, st.phase)
	changed.emit()

# in co-op this is your vote (Evan, 2026-12-24); the speed you keep for your own battles stays as it was
func set_speed(v: int) -> void:
	if net != null: net.vote_speed(v); return
	speed = v
	save_prefs()

func cycle_speed() -> void:
	var now: int = net.battle_speeds().votes[me / 2] if net != null else speed
	set_speed(2 if now == 1 else (4 if now == 2 else 1))

static func load_prefs() -> void:
	if _prefs_loaded: return
	_prefs_loaded = true
	var c := ConfigFile.new()
	if c.load(PREFS) == OK: speed = int(c.get_value("battle", "speed", 1))
	if not speed in [1, 2, 4]: speed = 1
	last_open = bool(c.get_value("battle", "last_round", false))

# a new run starts at normal speed (Evan, 2026-12-21: "for a new game, default the playback speed to 1x"); the speed the
# player then picks is kept from battle to battle, and when the run is continued later
static func new_game() -> void:
	load_prefs()
	speed = 1
	save_prefs()

static func save_prefs() -> void:
	var c := ConfigFile.new()
	c.load(PREFS)
	c.set_value("battle", "speed", speed)
	c.set_value("battle", "last_round", last_open)
	c.save(PREFS)

# ---------- the build phase ----------
func is_build() -> bool:
	return not st.is_empty() and st.phase == "build"

func start_round() -> bool:
	if not is_build(): return false
	if net != null: # co-op: ready for the round; the host starts it when everyone is ready
		net.battle_request("ready", [])
		changed.emit()
		return false
	return _start_round_now()

func _start_round_now() -> bool:
	sel_uid = 0; sel_card = ""; _tower_open = ""; rot = 0; hint = ""; _sent = 0
	var ok := Sim.startRound(st)
	acc = 0.0
	_check_phase()
	return ok

# picks a card to place (never unpicks it, unlike a tap on the card)
func pick_card(id: String) -> void:
	_take(id)
	changed.emit()

func select_card(id: String) -> void:
	if sel_card == id: deselect(); return
	pick_card(id)

func _take(id: String) -> void:
	sel_card = id; sel_uid = 0; sel_unit = -1; _tower_open = ""; hint = ""
	var b = carried()
	rot = b.rot if b != null else 0
	lane = Sim.laneFor(side())

# steps the selected card through the copies still in hand (the bumpers)
func step_card(d: int) -> void:
	var ids := loadout_ids()
	if ids.is_empty(): return
	var i := ids.find(sel_card)
	i = (i + d + ids.size()) % ids.size() if i >= 0 else (mini(card_page * PAGE, ids.size() - 1) if d > 0 else ids.size() - 1)
	pick_card(ids[i])

# the copies still in hand: each one you own goes down once (Evan, 2026-12-21), and comes back when it's sold. The buildings
# picked up come first
func loadout_ids() -> Array:
	var out := held().map(func(b): return b.def.id)
	for d in side().loadout:
		if not Sim.usedUp(side(), d): out.append(d.id)
	return out

# the command card shows the hand in pages: up to 8 copies, or 7 and a More button. The page follows the selected card
const PAGE := 7
var card_page := 0

func pages() -> int:
	var n := loadout_ids().size()
	return 1 if n <= PAGE + 1 else ceili(n / float(PAGE))

func page_ids() -> Array:
	var ids := loadout_ids()
	var n := pages()
	if n == 1: card_page = 0; return ids
	var at := ids.find(sel_card)
	card_page = at / PAGE if at >= 0 else mini(card_page, n - 1)
	return ids.slice(card_page * PAGE, (card_page + 1) * PAGE)

func next_page() -> void:
	sel_card = ""; rot = 0; hint = ""
	card_page = (card_page + 1) % pages()
	changed.emit()

# another copy of the building just placed, for placing on with Shift held
func pick_twin(id: String) -> void:
	for x in loadout_ids():
		if x != id and Sim.base_id(GD.DEF[x]) == Sim.base_id(GD.DEF[id]): pick_card(x); return

# whether something is up that Escape, B or a right click closes
func has_selection() -> bool:
	return sel_card != "" or sel_uid != 0 or sel_unit >= 0 or sel_tower or picking()

func deselect() -> void:
	sel_unit = -1; sel_tower = false
	sel_card = ""; sel_uid = 0; _tower_open = ""; rot = 0; hint = ""
	changed.emit()

# ---------- picking up a placed building (Evan, 2026-12-26: "the ability to pick up any tower and put it back in the inventory") ----------
# Pick up takes the selected building off the base into the hand (Sim.lift), chosen, so that the next tap places it: for free, at its level.
# Escape, or choosing something else, leaves it in the hand for as many rounds as you like. Put down over others it sends them to the hand,
# and the first of them is chosen next
var _sent := 0                       # co-op: the building sent to its new place, until the host answers

func held() -> Array:
	return side().stored

# the building chosen in the hand that has been in the base before, or null
func carried():
	if sel_card == "": return null
	for b in held(): if b.def.id == sel_card: return b
	return null

# the building the console is about: the one selected, or the one chosen in the hand
func shown():
	var b = building(sel_uid)
	return b if b != null else carried()

func pick_up() -> bool:
	var b = building(sel_uid)
	if b == null or looking() or not is_build(): return false
	if net != null:
		_unready()
		net.battle_request("lift", [b.uid])
		return false
	if not Sim.lift(st, me, b.uid): return false
	_after_lift(b)
	return true

# co-op: picking one up takes your Ready back, or the round could start before you place it again. Said first, so that it is there before it
func _unready() -> void:
	if net.battle_is_ready(): net.battle_request("ready", [])

func _after_lift(b) -> void:
	if not looking(): _take(b.def.id)      # (co-op: asked for before you went on to read a partner's)
	acted.emit("lift", b.uid)
	changed.emit()

# the buildings that would have to make way for the one in hand, with its box's corner at `at` (none: it can't go there)
func in_the_way(at: Vector2i, r := rot) -> Array:
	var out := []
	var b = carried()
	if b == null: return out
	for c in Sim.tilesAt(b.def, at.x, at.y, r):
		if not side().unlocked.has(c): return []
		var u = side().cells.get(c)
		if u != null and not u in out: out.append(u)
	return out

func _put(b, at: Vector2i, r: int) -> bool:
	var over := in_the_way(at, r)
	if over.is_empty() and not Sim.canPlace(side(), b.def, at.x, at.y, r):
		acted.emit("refused", 0); changed.emit()
		return false
	if net != null:
		_sent = b.uid
		if over.size(): _unready()
		for u in over: net.battle_request("lift", [u])
		net.battle_request("put", [b.uid, at.x, at.y, r])
		if _sent: sel_card = ""; rot = 0; hint = ""; changed.emit()   # not answered at once (the host's own are)
		return true
	for u in over: Sim.lift(st, me, u)
	Sim.put(st, me, b.uid, at.x, at.y, r)
	if over.size(): _take(Sim.byUid(side(), over[0]).def.id)
	_after_put(b)
	return true

func _after_put(b) -> void:
	just_placed = b.uid; _sent = 0; hint = ""
	if sel_card == b.def.id: sel_card = ""; rot = 0
	if sel_card == "" and lonely_aura(b, side()): hint = "%s only affects units from adjacent buildings." % b.def.name
	acted.emit("place", b.uid)
	changed.emit()

func turn() -> void:
	if sel_card == "": return
	var d: Dictionary = GD.DEF[sel_card]
	if Sim.turns(d) < 2: return
	rot = (rot + 1) % Sim.turns(d); hint = ""
	changed.emit()

# ---------- Split Lane (Evan, 2026-12-24: "you pick which lane you want your units from each building to spawn") ----------
# Only in that battle (Sim.riven). Each spawner sends its units down one of the two roads: a card in hand starts on the emptier one,
# and the choice changes freely in the build phase, for a card, a placed building and one picked up
# road 0 runs along the top of the usual view (lat < 0), 1 along the bottom
var lane := 0                               # where the card in hand will send its units

func riven() -> bool:
	return not st.is_empty() and Sim.riven(st)

# the road of what is in hand or selected: 0, 1, or -1 when there is nothing to choose for
func road() -> int:
	if not riven(): return -1
	var b = shown()
	if b != null: return b.strip if b.def.kind == "spawner" else -1
	return lane if sel_card != "" and GD.DEF[sel_card].kind == "spawner" else -1

func can_road() -> bool:
	return is_build() and not looking() and road() >= 0

func set_road(l: int) -> bool:
	if not can_road() or l == road() or not l in [0, 1]: return false
	var b = shown()
	if b == null:
		lane = l
		acted.emit("road", 0)
		changed.emit()
		return true
	if net != null:
		net.battle_request("lane", [b.uid, l])
		return false
	var ok := Sim.setLane(st, me, b.uid, l)
	if ok: acted.emit("road", b.uid)
	changed.emit()
	return ok

func flip_road() -> bool:
	return set_road(1 - road()) if can_road() else false

# how many spawners each team sends down each road: [[yours, theirs] on the top lane, the same on the bottom lane]
func road_counts() -> Array:
	var out := [[0, 0], [0, 0]]
	for s in st.sides:
		for b in s.placed: if b.def.kind == "spawner": out[b.strip][s.team] += 1
	return out

func foot(def: Dictionary, r := rot) -> Vector2i:
	return Sim.foot(def, r)

func building(uid: int):
	return Sim.byUid(shown_side(), uid) if uid else null

func price(def: Dictionary) -> float:
	return 0.0 if held().any(func(b): return is_same(b.def, def)) else Sim.cost(side(), def)

func owned(def: Dictionary) -> int:
	return Sim.owned(side()).filter(func(b): return Sim.base_id(b.def) == Sim.base_id(def)).size()

# the levels a card's building arrives higher by: its upgrades in the run, and what your commander adds
func head_start(id: String) -> int:
	return (int(side().head.get(id, 0)) if side().head is Dictionary else 0) + int(Sim.cmdV(side(), "levels"))

# the level and path a card's building has on the board: as it arrives, or as it was when it was picked up
func card_level(id: String) -> int:
	for b in held(): if b.def.id == id: return b.level
	return 1 + head_start(id)

func card_path(id: String) -> String:
	for b in held(): if b.def.id == id and b.path != null: return b.path
	return ""

# the tiles the selected card can go on now (every tile of every footprint that fits and is affordable)
func ok_cells() -> Dictionary:
	var out := {}
	if sel_card == "" or not is_build(): return out
	var def: Dictionary = GD.DEF[sel_card]
	var s = side()
	if s.gold < price(def): return out
	for y in int(Sim.C("gridH")):
		for x in int(Sim.C("gridW")):
			if Sim.canPlace(s, def, x, y, rot):
				for c in Sim.tiles(def, rot): out[Vector2i(x + c.x, y + c.y)] = true
	return out

# a shape's tiles at a turn, the ones nearest its middle first
static var _mid_first := {}
static func mid_first(def: Dictionary, r: int) -> Array:
	var k := "%s|%d" % [def.id, Sim.turnOf(def, r)]
	if not _mid_first.has(k):
		var mid := Vector2(Sim.foot(def, r) - Vector2i.ONE) / 2.0
		var t: Array = Sim.tiles(def, r).duplicate()
		t.sort_custom(func(a, b):
			var da := (Vector2(a) - mid).length_squared(); var db := (Vector2(b) - mid).length_squared()
			return da < db if da != db else (a.y < b.y or (a.y == b.y and a.x < b.x)))
		_mid_first[k] = t
	return _mid_first[k]

# where the selected card would go for a tap on tile (x, y), one of its tiles on that tile (the ones nearest its middle
# tried first): the corner of its box, or Vector2i(-99, -99) if it can't
func anchor_for(x: int, y: int) -> Vector2i:
	if sel_card == "": return Vector2i(-99, -99)
	var def: Dictionary = GD.DEF[sel_card]
	for c in mid_first(def, rot):
		if Sim.canPlace(side(), def, x - c.x, y - c.y, rot): return Vector2i(x - c.x, y - c.y)
	return Vector2i(-99, -99)

func fits_anywhere(def: Dictionary, r: int) -> bool:
	for y in int(Sim.C("gridH")):
		for x in int(Sim.C("gridW")):
			if Sim.canPlace(side(), def, x, y, r): return true
	return false

# some way round other than r that fits
func fits_turned(def: Dictionary, r: int) -> bool:
	for t in Sim.turns(def):
		if t != r and fits_anywhere(def, t): return true
	return false

# a tap on a tile of the base
func cell_tap(x: int, y: int) -> void:
	if not is_build(): return
	var s = side()
	hint = ""; _tower_open = ""
	var uid = s.cells.get(Vector2i(x, y))
	if uid != null:
		var b = Sim.byUid(s, uid)
		sel_uid = b.uid; sel_card = ""; sel_unit = -1
		changed.emit(); return
	if sel_card == "":
		sel_uid = 0; sel_unit = -1
		changed.emit(); return
	_place(anchor_for(x, y))

# places the selected card with its top-left tile exactly at `at` (the placing ghost's spot), refusing with a hint if it
# doesn't fit there or costs too much; true if it was placed
func place_at(at: Vector2i) -> bool:
	if not is_build() or sel_card == "": return false
	hint = ""
	var b = carried()
	if b != null: return _put(b, at, rot)
	var n0: int = side().placed.size()
	var d: Dictionary = GD.DEF[sel_card]   # placing the last copy clears the chosen card
	var fits := Sim.canPlace(side(), d, at.x, at.y, rot)
	_place(at if fits else Vector2i(-99, -99))
	if net != null: return fits and side().gold >= Sim.cost(side(), d)   # sent: the host answers
	return side().placed.size() > n0

# stops placing after a placement (the RTS way, unless Shift is held), keeping the hint it left
func stop_placing() -> void:
	if sel_card == "": return
	sel_card = ""; rot = 0
	changed.emit()

func _place(at: Vector2i) -> void:
	var s = side()
	var def: Dictionary = GD.DEF[sel_card]
	if carried() != null: _put(carried(), at, rot); return
	if s.gold < Sim.cost(s, def):
		hint = "Not enough gold."
		acted.emit("refused", 0)
		changed.emit(); return
	var nb = null
	if at.x > -99 and net != null:
		net.battle_request("place", [sel_card, at.x, at.y, rot] + ([lane] if riven() else []))
		return
	if at.x > -99: nb = Sim.place(st, me, sel_card, at.x, at.y, rot, lane)
	_after_place(nb, def)

func _after_place(nb, def: Dictionary) -> void:
	just_placed = nb.uid if nb != null else 0
	if nb != null:
		acted.emit("place", nb.uid)
		if looking(): changed.emit(); return      # you are reading a partner's building
		if sel_card == nb.def.id: sel_card = ""; rot = 0   # that copy is down
		if Sim.needsPath(nb, nb.level):
			sel_uid = nb.uid; sel_card = ""; sel_unit = -1; rot = 0
			changed.emit(); return
		if lonely_aura(nb): hint = "%s only affects units from adjacent buildings." % def.name
	else:
		acted.emit("refused", 0)
	changed.emit()

func select_building(uid: int) -> void:
	var b = Sim.byUid(side(), uid)
	if b == null or b.held: return
	var c: Vector2i = Sim.tilesOf(b)[0]
	cell_tap(c.x, c.y)

func lonely_aura(b, s = shown_side()) -> bool:
	if b == null or b.def.kind != "aura" or Sim.base_id(b.def) in ["q_beggar", "q_parley"]: return false   # those two work on the whole base
	for n in Sim.auraTouch(s, b):
		if n.def.kind == "spawner": return false
	return true

func upgrade(path = null) -> bool:
	var b = building(sel_uid)
	if b == null or looking(): return false
	if net != null:
		net.battle_request("upgrade", [b.uid, path])
		return false
	var ok := Sim.upgrade(st, me, b.uid, path)
	if ok: acted.emit("upgrade", b.uid)
	hint = ""
	changed.emit()
	return ok

func choose_path(p: String) -> bool:
	var b = building(sel_uid)
	if b == null or looking(): return false
	if net != null:
		net.battle_request("choosePath", [b.uid, p])
		return false
	var ok := Sim.choosePath(st, me, b.uid, p)
	if ok: acted.emit("path", b.uid)
	hint = ""
	changed.emit()
	return ok

# the path buttons' job: a pending pick picks; otherwise the upgrade to level 4 picks
func path_button(p: String) -> bool:
	var b = building(sel_uid)
	if b == null or looking(): return false
	return choose_path(p) if Sim.needsPath(b, b.level) else upgrade(p)

func sell() -> bool:
	var b = shown()
	if b == null or looking(): return false
	var uid: int = b.uid
	if net != null:
		net.battle_request("sell", [uid])
		return false
	var ok := _sell(me, uid)
	if ok: _after_sell(b)
	changed.emit()
	return ok

func _after_sell(b) -> void:
	if sel_uid == b.uid and not looking(): sel_uid = 0
	if b.held and sel_card == b.def.id: sel_card = ""; rot = 0
	hint = ""
	if _sent == b.uid: _sent = 0   # co-op: sold while it was on its way to its new place
	acted.emit("sell", b.uid)

func upgrade_mine() -> bool:
	if net != null:
		net.battle_request("upgradeMine", [])
		return false
	var ok := Sim.upgradeMine(st, me)
	if ok: acted.emit("mine", 0)
	changed.emit()
	return ok

# the Tower button: while an upgraded tower has no element or no faction yet it opens the pick
func upgrade_tower() -> bool:
	if needs_element() or needs_faction():
		open_tower()
		return false
	if net != null:
		net.battle_request("upgradeTower", [])
		return false
	var ok := Sim.upgradeTower(st, me)
	if ok: acted.emit("tower", 0)
	if needs_element() or needs_faction(): open_tower()
	else: changed.emit()
	return ok

# ---------- the tower's element (Evan, 2026-12-22: "After upgrading to level 5 for the tower, you can choose and element and the tower counts as that element";
# with the first upgrade since 2026-12-23) ----------
func needs_element() -> bool:
	return is_build() and Sim.needsElement(tower_side())

func picking_element() -> bool:
	return _tower_open == "element" and _nothing_up() and (needs_element() or can_retune())

func _nothing_up() -> bool:
	return sel_card == "" and sel_uid == 0 and sel_unit < 0

# its faction, from level 3 on (Evan, 2026-12-24)
func needs_faction() -> bool:
	return is_build() and Sim.needsFaction(tower_side())

func picking_faction() -> bool:
	return _tower_open == "faction" and _nothing_up() and needs_faction()

# whether a row of picks is up in the box
func picking() -> bool:
	return picking_element() or picking_faction() or picking_tame()

# ---------- Fenja: the enemies she can tame (Sim.tame) ----------
func can_tame() -> bool:
	return is_build() and side().cages.size() > 0

func picking_tame() -> bool:
	return _tower_open == "tame" and _nothing_up() and can_tame()

# i: which one; the one she has, to give it back
var _tame_sent := false             # co-op: until the host answers, so that a second press doesn't undo the first
func tame(i: int) -> bool:
	if looking() or _tame_sent: return false
	if net != null:
		if tame_choices()[i].poor: _tamed(false); return false
		_tame_sent = true
		net.battle_request("tame", [i])
		return false
	var ok := Sim.tame(st, me, i)
	_tamed(ok)
	changed.emit()
	return ok

func _tamed(ok: bool) -> void:
	acted.emit("tame" if ok else "refused", side().pet)
	if ok and side().pet >= 0 and _tower_open == "tame": _tower_open = ""

# [{unit, def: the building it came from, cost, on: she has it, poor, times: how many come, tip}]
func tame_choices() -> Array:
	var s = side()
	var back: float = Sim.tameCost(s, s.pet) if s.pet >= 0 else 0.0
	var n := Sim.tamedCome(s)
	return range(s.cages.size()).map(func(i):
		var u = s.cages[i]
		var def: Dictionary = u.kin.def if u.kin != null else def_of_unit(u.name)
		var c := Sim.tameCost(s, i)
		var sh := card_text(def) if not def.is_empty() else {"a": "", "d": ""}
		var tip := "[b][color=%s]%s[/color][/b]%s  %s %s\n%s" % [GOLD_T, u.name, "  " + lv(u.kin.level) if u.kin != null else "", Look.img("f_" + str(u.sf), 18) if u.sf != null else "", Look.img("e_" + Sim.elementOf(u), 18) if Sim.elementOf(u) != "" else "",
			stat_line(u, CT.hp(roundi(u.maxHp)), u.dmg)]
		if sh.a != "": tip += "\n[b]%s:[/b] %s" % [sh.a, sh.d]
		if i == s.pet: tip += "\nPick again to undo."
		return {"i": i, "unit": u, "def": def, "cost": c, "on": i == s.pet, "poor": c > s.gold + back, "times": n, "tip": tip})

# Ilvane's tower comes with an element, and in round 1 a button of its own changes it
func can_retune() -> bool:
	return Sim.canRetune(st, tower_side())

# which: "element" (Ilvane's button), or left out, the one that is missing
func open_tower(which := "") -> void:
	sel_card = ""; sel_uid = 0; sel_unit = -1; rot = 0; hint = ""
	_tower_open = which if which != "" else ("faction" if needs_faction() and not needs_element() else "element")
	changed.emit()

func choose_element(el: String) -> bool:
	if looking(): return false
	if net != null:
		net.battle_request("chooseElement", [el])
		return false
	var ok := Sim.chooseElement(st, me, el)
	if ok: acted.emit("element", 0)
	_tower_open = "faction" if needs_faction() else ""
	changed.emit()
	return ok

func choose_faction(fa: String) -> bool:
	if looking(): return false
	if net != null:
		net.battle_request("chooseFaction", [fa])
		return false
	var ok := Sim.chooseFaction(st, me, fa)
	if ok: acted.emit("faction", 0)
	_tower_open = ""
	changed.emit()
	return ok

# the factions to pick from: [{fa, from, to: your count now and with the tower, on: it switches a step of the bonus on, text, short: only the bonus's name, tip,
# mates: as for the elements}]
func faction_choices() -> Array:
	var s = side()
	var Tags = load("res://godot/ui/core/tag_counts.gd")
	var has := Sim.tagCounts(s.loadout, s.tagBonus)
	return Sim.towerFactions(st, s.team).map(func(fa):
		var n: int = s.counts.get(fa, 0)
		var to: int = Sim.sideCounts(s, s.towerEl if Sim.towerCounts(s) else "", fa)[fa]
		var text: String = Tags.bonus_line(fa, [n, to])
		if text == "": text = Tags.bonus_now(fa, to)
		var step := 2 if to <= 2 else (4 if to <= 4 else 6)
		var ms := mates(func(m): return [int(m.counts.get(fa, 0)), int(Sim.sideCounts(m, m.towerEl, fa)[fa])])
		return {"fa": fa, "from": n, "to": to, "on": [2, 4, 6].any(func(x): return n < x and to >= x), "text": text, "mates": ms,
			"short": "%s[b]%s[/b]" % ["At %d: " % step if to < step else "", Tags.bonus_name(fa, step)],
			"tip": "[b][color=%s]%s  %d → %d[/color][/b]\n%d in your deck. %s" % [GOLD_T, fa, n, to, int(has.get(fa, 0)), text] + mates_tip(ms, Tags.bonus_name(fa, 2))})

# the six picks: [{el, from, to: your count now and with the tower, on: it switches a step of the bonus on, text, tip,
# mates: the same three for each partner ({p, from, to, on}), since the team's tower counts for them too}]
# before round 1 nothing stands yet, so for Ilvane: [{el, brought: how many different ones you bring, on: it is the one now, text, tip}]
func element_choices() -> Array:
	var s = side()
	var out := []
	var has := Sim.tagCounts(s.loadout.filter(func(d): return not Sim.sings(d)), s.tagBonus)
	if can_retune():
		for el in GD.ELEMENTS:
			out.append({"el": el, "brought": int(has.get(el, 0)), "on": tower_side().towerEl == el, "text": CT.tower_shot(el),
				"tip": "[b][color=%s]%s[/color][/b]\nYou bring %d. %s\n%s" % [GOLD_T, el, int(has.get(el, 0)), CT.tower_shot(el), ElementTip.bb(el)]})
		return out
	for el in GD.ELEMENTS:
		var n: int = s.counts.get(el, 0)
		var then := Sim.sideCounts(s, el, s.towerFa)
		var to: int = then[el]
		var i: Array = GD.BONUS_INFO[el]
		var tip := "[b][color=%s]%s  %d → %d[/color][/b]\nYou bring %d. %s" % [GOLD_T, el, n, to, int(has.get(el, 0)), CT.tower_shot(el)]
		var on := false
		for x in [[2, i[1]], [4, i[2]], [6, i[3]]]:
			if n < x[0] and to >= x[0]:
				on = true
				tip += "\n[color=%s][b]%s %d:[/b][/color] %s" % [GOLD_T, i[0], x[0], x[1]]
		tip += "\n" + ElementTip.bb(el)
		for other in GD.ELEMENTS:   # your Aether buildings move on to this one
			if then.get(other, 0) < s.counts.get(other, 0): tip += "\n%s %d → %d" % [other, s.counts[other], then.get(other, 0)]
		var ms := mates(func(m): return [int(m.counts.get(el, 0)), int(Sim.sideCounts(m, el, m.towerFa)[el])])
		tip += mates_tip(ms, i[0])
		out.append({"el": el, "from": n, "to": to, "on": on, "text": CT.tower_shot(el), "tip": tip, "mates": ms})
	return out

# co-op: what a pick for the team's tower brings each partner to. count(side) gives [now, with it]; on: it switches a step on
func mates(count: Callable) -> Array:
	var out := []
	for p in players():
		if 2 * p == me: continue
		var n: Array = count.call(st.sides[2 * p])
		out.append({"p": p, "from": n[0], "to": n[1], "on": [2, 4, 6].any(func(x): return n[0] < x and n[1] >= x)})
	return out

func mates_tip(ms: Array, bonus: String) -> String:
	return "".join(ms.map(func(m): return "\n[color=%s]%s[/color]  %d → %d" % [Coop.hex(m.p), partner_name(m.p).replace("[", "[lb]"), m.from, m.to] + ("  [color=%s]%s[/color]" % [GOLD_T, bonus] if m.on else "")))

# ---------- co-op: one action from the host's order (godot/net/coop_session.gd) ----------
const NET_ACTIONS := ["place", "lift", "put", "sell", "upgrade", "choosePath", "upgradeMine", "upgradeTower", "chooseElement", "chooseFaction", "tame", "lane", "aim"]

# true when args have the right shape for the action (they may come from another copy of the game)
static func net_args_ok(a: String, args) -> bool:
	if typeof(args) != TYPE_ARRAY: return false
	var isint := func(v): return typeof(v) == TYPE_INT
	match a:
		"place": return args.size() in [4, 5] and (args.size() == 4 or _is_lane(args[4])) and typeof(args[0]) == TYPE_STRING and isint.call(args[1]) and isint.call(args[2]) and (typeof(args[3]) == TYPE_BOOL or (isint.call(args[3]) and args[3] >= 0 and args[3] <= 3))
		"sell", "lift", "aim", "tame": return args.size() == 1 and isint.call(args[0])
		"put": return args.size() == 4 and args.all(isint) and args[3] >= 0 and args[3] <= 3
		"upgrade": return args.size() == 2 and isint.call(args[0]) and (args[1] == null or args[1] in ["A", "B"])
		"choosePath": return args.size() == 2 and isint.call(args[0]) and args[1] in ["A", "B"]
		"upgradeMine", "upgradeTower": return args.is_empty()
		"chooseElement": return args.size() == 1 and typeof(args[0]) == TYPE_STRING and args[0] in GD.ELEMENTS
		"lane": return args.size() == 2 and isint.call(args[0]) and _is_lane(args[1])
		"chooseFaction": return args.size() == 1 and typeof(args[0]) == TYPE_STRING and args[0] in GD.FACTIONS
	return false

static func _is_lane(v) -> bool:
	return typeof(v) == TYPE_INT and (v == 0 or v == 1)

# applies action a of the player on side si; with this player's own side the screen reacts as to a local press
func apply_net(si: int, a: String, args: Array) -> bool:
	if st.is_empty() or not net_args_ok(a, args) or si < 0 or si >= st.sides.size() or si % 2 == 1:
		return false
	var mine := si == me
	var ok := false
	match a:
		"place":
			var nb = Sim.place(st, si, args[0], args[1], args[2], args[3], args[4] if args.size() > 4 else -1)
			ok = nb != null
			if mine:
				var def = GD.DEF.get(args[0])
				if def != null: _after_place(nb, def)
				return ok
		"lift":
			ok = Sim.lift(st, si, args[0])
			if mine and ok:
				var up = Sim.byUid(side(), args[0])
				if not _sent: _after_lift(up)
				elif sel_card in ["", Sim.byUid(side(), _sent).def.id]: _take(up.def.id)   # the first that makes way for the one being placed
		"put":
			ok = Sim.put(st, si, args[0], args[1], args[2], args[3])
			if mine and ok: _after_put(Sim.byUid(side(), args[0]))
		"sell":
			var b = Sim.byUid(st.sides[si], args[0])
			ok = _sell(si, args[0])
			if mine and ok: _after_sell(b)
		"upgrade":
			ok = Sim.upgrade(st, si, args[0], args[1])
			if mine and ok: acted.emit("upgrade", args[0])
		"choosePath":
			ok = Sim.choosePath(st, si, args[0], args[1])
			if mine and ok: acted.emit("path", args[0])
		"upgradeMine":
			ok = Sim.upgradeMine(st, si)
			if mine and ok: acted.emit("mine", 0)
		"upgradeTower":
			ok = Sim.upgradeTower(st, si)
			if mine and ok:
				acted.emit("tower", 0)
				if needs_element() or needs_faction(): open_tower()
		"chooseElement":
			ok = Sim.chooseElement(st, si, args[0])
			if ok: acted.emit("element", 0)   # it's everyone's tower
			if mine and _tower_open == "element" and needs_faction(): _tower_open = "faction"
		"lane":
			ok = Sim.setLane(st, si, args[0], args[1])
			if mine and ok: acted.emit("road", args[0])
		"chooseFaction":
			ok = Sim.chooseFaction(st, si, args[0])
			if ok: acted.emit("faction", 0)
		"tame":
			ok = Sim.tame(st, si, args[0])
			if mine: _tame_sent = false
			if mine and ok: _tamed(true)
		"aim":
			ok = Sim.aimTower(st, si, args[0])
			if mine and args[0] == _aim_sent: _aim_sent = -1
			changed.emit()
			return ok   # an enemy that fell meanwhile is no mistake of the player's
	if mine and not ok: _sent = 0; acted.emit("refused", 0)
	if si == 2 * look and sel_uid:   # they sold or picked up the building you were reading
		var it = building(sel_uid)
		if it == null or it.held: sel_uid = 0
	changed.emit()
	return ok

# the host's word that the round starts (everyone was ready). away: who has left, by player number
func apply_round(away := []) -> bool:
	if not is_build(): return false
	for p in away.size():
		if away[p]: _stand_in(2 * p)
	return _start_round_now()

# a player who left: the enemy's own brain builds their base with their buildings and their gold. Every copy does it at the
# same point, right before the round, so the battles stay in step
func _stand_in(si: int) -> void:
	var s = st.sides[si]
	s.aim = 0
	Sim.putBack(st, si)   # what they had picked up
	if s.foe == null:
		s.foe = {"opening": Run.mirror({}, s.loadout).opening if s.loadout.any(func(d): return d.kind == "spawner") else []}
	Sim.aiBuildOne(st, si)
	if riven(): Sim.pickRoads(st, si, "match")

# the host refused one of this player's actions (it came too late, or someone else changed the team tower's price)
func net_refused(a: String) -> void:
	if a == "aim": _aim_sent = -1; changed.emit(); return
	_sent = 0; _tame_sent = false
	hint = "The round has already started." if a == "late" else "That didn't go through: the host's battle had changed."
	acted.emit("refused", 0)
	changed.emit()

# quitting counts as a loss
func quit_battle() -> void:
	if st.is_empty(): return
	st.quit = true
	st.phase = "over"
	st.winner = 1
	_check_phase()

func won() -> bool:
	return not st.is_empty() and st.phase == "over" and st.winner == 0

# ---------- the status line (Evan, 2026-12-21: less text) ----------
# It speaks up only about something the board, the ghost, the card or the console doesn't already show; otherwise its
# text is "" and the line hides.
# returns {text: bbcode, mode: "building" | "placing" | "idle", pending, at_pick, cost, sell, can_upgrade, turnable}
func strip() -> Dictionary:
	var s = shown_side()
	var b = building(sel_uid)
	if b != null:
		var uc := Sim.upgradeCost(s, b)
		var pending := Sim.needsPath(b, b.level)
		var at_pick := not pending and Sim.needsPath(b, b.level + 1)
		return {"mode": "building", "text": "", "pending": pending, "at_pick": at_pick, "cost": uc, "can_upgrade": s.gold >= uc,
			"sell": Sim.sellValue(st, b, s), "full_refund": b.placedRound == st.round, "uid": b.uid}
	if sel_card != "":
		var d: Dictionary = GD.DEF[sel_card]
		var turnable: bool = Sim.turns(d) > 1
		var t := ""
		var mv = carried()
		if mv != null:
			if fits_anywhere(d, rot): pass
			elif turnable and fits_turned(d, rot): t = "Turn [b]%s[/b] to fit it in." % d.name
			else: t = "[b]No room for %s.[/b]" % d.name
			return {"mode": "picked", "text": t, "turnable": turnable, "foot": foot(d), "uid": mv.uid,
				"sell": Sim.sellValue(st, mv, s), "full_refund": mv.placedRound == st.round}
		if fits_anywhere(d, rot): t = big_room_line(d)
		elif turnable and fits_turned(d, rot): t = "Turn [b]%s[/b] to fit it in." % d.name
		else:
			t = "[b]No room for %s.[/b]" % d.name
			var more := Sim.openedBy(s, st.round + 1) - Sim.openedBy(s, st.round)
			if more > 0: t += " %d more tile%s next round." % [more, "s open" if more > 1 else " opens"]
		return {"mode": "placing", "text": t.strip_edges(), "turnable": turnable, "foot": foot(d)}
	return {"mode": "idle", "text": ""}

# the status line's second line: the last action's trouble, a path pick waiting, no army
# keys: name the key as well (nobody with a controller has it)
func hint_line(keys := true) -> String:
	if hint != "": return hint
	var s = side()
	var waiting := []
	for b in s.placed:
		if (looking() or b.uid != sel_uid) and Sim.needsPath(b, b.level): waiting.append(b.def.name)
	if waiting.size(): return "Pick a path for " + ", ".join(waiting) + "."
	if (needs_element() or needs_faction()) and not picking_element() and not picking_faction():
		return "Pick %s for the tower%s." % ["an element" if needs_element() else "a faction", " (%s)" % Keys.label("TowerUpgrade") if keys else ""]
	if st.round > 1:
		var any := false
		for b in s.placed:
			if b.def.kind == "spawner" and not Sim.sleeps(st, b) and not Sim.ebb(st, s, b): any = true
		for u in st.units:
			if u.side == 0 and u.owner == me: any = true
		if not any: return "You have no units to defend your tower."
	return ""

# a warning to leave room for the biggest building still to place
func big_room_line(d) -> String:
	var s = side()
	var n := 5
	var big := []
	for b in s.loadout:
		var k: int = Sim.tiles(b).size()
		if k < n or is_same(b, d) or Sim.usedUp(s, b): continue
		if k > n: n = k; big.clear()
		big.append(b)
	if big.is_empty(): return ""
	var names_of := []
	for b in big:
		if not "[b]%s[/b]" % b.name in names_of: names_of.append("[b]%s[/b]" % b.name)
	var names := " and ".join(names_of) if names_of.size() < 3 else "%d big buildings" % big.size()
	for b in big:
		if fits_turned(b, -1): return " Leave room for %s." % names
	return " No room left for %s." % names

# ---------- the gold plaque ----------
func income() -> float:
	return Sim.incomePreview(side(), st.round)

# where the last round's gold came from, for the gold plaque's tooltip
func income_line() -> String:
	var parts := []
	for l in side().lastIncome: parts.append("%s %s%s" % [l[0], "+" if l[1] >= 0 else "−", CT.whole(absf(l[1]))])
	return "" if parts.is_empty() else "Last round: " + ", ".join(parts)

func overtime_next() -> bool:
	return Sim.overtimePush(st.round) == 0 and st.round + 1 >= int(Sim.C("overtimeFrom"))

func overtime() -> float:
	return Sim.overtimePush(st.round)

# ---------- the last round (Sim.timeIsUp) ----------
# Evan, 2026-12-24: "ensure players are informed at 10 rounds left, 5 rounds left, and then 3, 2, 1 rounds left"
const WARN_AT := [10, 5, 3, 2, 1]

func warns() -> bool:
	return st.phase != "over" and Sim.roundsLeft(st) in WARN_AT

func rounds_left() -> String:
	var n := Sim.roundsLeft(st)
	return "Last round" if n == 1 else "%d rounds left" % n

# both towers' health in %, yours first; with a decimal where they would read the same and aren't
func shares() -> Array:
	var x := [Sim.towerShare(st.sides[0]) * 100, Sim.towerShare(st.sides[1]) * 100]
	for d in 3:
		var t := x.map(func(v): return "%.*f%%" % [d, v])
		if t[0] != t[1] or x[0] == x[1] or d == 2: return t
	return []

func lead() -> String:
	var t := shares()
	var a := Sim.towerShare(st.sides[0]); var b := Sim.towerShare(st.sides[1])
	if a == b: return "Tied at %s: you win ties" % t[0]
	return "%s lead%s, %s to %s" % [("Your team" if players() > 1 else "You") if a > b else "Enemy", "" if a > b and players() == 1 else "s", t[0 if a > b else 1], t[1 if a > b else 0]]

# why the battle is over, under Victory or Defeat
func ending() -> String:
	if st.get("quit", false): return "You quit"
	if st.timeUp:
		var t := shares()
		return "Tower health: %s %s, enemy %s" % ["your team" if players() > 1 else "you", t[0], t[1]]
	if won(): return "%s has fallen" % st.enemy.name if st.get("lord") != null else "Enemy tower destroyed"
	return "Your team's tower destroyed" if players() > 1 else "Your tower destroyed"

func mine_cost():
	return Sim.mineCost(side())

func tower_cost():
	return Sim.towerCost(tower_side())

func tower_gain() -> Dictionary:
	return Sim.towerGain(tower_side())

# ---------- the details panel ----------
func info_def():
	var b = building(sel_uid)
	if b != null: return b.def
	if sel_card != "": return GD.DEF[sel_card]
	return null

# What the console says about the selected building or card (Evan, 2026-12-21: "way too much information presented in a
# wall of text that will make players balk"): one row of stats, one short ability line, and small chips whose text shows
# on hover or focus.
# {stats: bbcode, ability: bbcode, chips: [{t: bbcode, tip: bbcode, warn: bool}], picking: the two paths come next}
func info() -> Dictionary:
	var s = shown_side()
	var b = shown()
	var def = info_def()
	if def == null: return {}
	var sh := card_text(def)
	var out := {"stats": "", "ability": ("[b]%s:[/b] " % sh.a if sh.a != "" else "") + str(sh.d), "chips": [], "picking": false}
	var L: int = b.level if b != null else 1 + head_start(def.id)
	var chip := func(t: String, tip := "", warn := false) -> void: out.chips.append({"t": t, "tip": tip, "warn": warn})
	var twice := [] if b == null or b.held else _again(s, b)
	if wakes(def): chip.call("[b]Spawns in round %d[/b]" % wakes(def))
	if def.get("unit") != null:
		var spec = _spec(s, b) if b != null else card_unit(def)
		var n := int(spec.get("n", def.unit.n))
		var made: String = def.unit.name if b == null else Sim.madeAs(s, b).unit.name   # a Casting Floor's are its neighbour's
		var who: String = "%d× %s" % [n, made]
		if b != null and Sim.champions(s).has(b):   # one for the whole group
			who = "Champion " + made
			Sim.asGiant(spec, n)
		out.stats = "[b]%s[/b]   " % who + stat_line(spec, _roll_num(CT.hp(spec.hp), def, 0), spec.dmg, _roll_num("%s", def, 1))
	else:
		out.stats = "[hint=Bonus damage for units from adjacent buildings]%s [b]+%s[/b][/hint]" % [Look.img("s_dmg", 20), _roll_num(CT.pct1((Sim.supportMult(L) - 1) * Sim.supRoll(def)), def, 2)]
		if L > 1: out.stats += "   [hint=Bonus health for units from adjacent buildings]%s [b]+%d%%[/b][/hint]" % [Look.img("s_hp", 20), 10 * (L - 1)]
	if b != null:
		var sp := strip()
		out.picking = not looking() and (sp.get("pending", false) or sp.get("at_pick", false))
		if not b.held and lonely_aura(b): chip.call("No effect here", "No adjacent building spawns units.", true)
		for p in _paths_of(b): chip.call("[b]%s:[/b] %s" % [p, def.paths[p].name], def.paths[p].text)
		if def.get("unit") != null:
			var spec = Sim.effectiveSpec(s, b)
			var sup = spec.get("sup")
			if sup != null and sup.size():
				var tip := []
				for x in sup:
					var nb = Sim.byUid(s, x[0])
					tip.append("%s +%s" % [nb.def.name if nb != null else "?", _pct(1 + x[1])])
				var cap_t := "" if Sim.supportTotal(sup) < Sim.C("supportCap") - 1e-6 else "\n[color=%s]Max[/color]" % MUTE_T
				chip.call("%s +%s aura" % [Look.img("s_dmg", 15), _pct(1 + Sim.supportTotal(sup))], "\n".join(tip) + cap_t)
			var times := twice.size() + 1
			var why := []
			for x in twice: if not x in why: why.append(x)
			if times > 1: chip.call("Spawns ×%d" % times, "\n".join(why))
			var own_words := trait_words(def.unit.get("traits", {}))
			for w in trait_words(spec.get("traits", {}).keys().filter(func(k): return k not in found_traits(spec.traits))):   # (the traits it was found with, and its neighbours', have a line of their own)
				if not (w in own_words): chip.call(w)
		for id in relic_marks(s).by.get(b.uid, []):
			var x := relic(id)
			chip.call("◆ " + str(x.name), relic_tip(x))
		if def.kind == "spawner" and Sim.onLey(s, b): chip.call("[color=#8fe0ff]Ley Line[/color] +%d%% damage" % roundi(100 * float(s.twists.ley.dmg)))
	if def.get("paths") != null and not out.picking and (b == null or b.path == null and not Sim.hasBoth(b, b.level)):
		var tip := []
		for x in CT.path_lines(def): tip.append("[b][color=%s]%s: %s[/color][/b]\n%s" % [GOLD_T, x[0], x[1], x[2]])
		chip.call("Lv %d paths" % int(Sim.C("pathLevel")), "\n".join(tip))
	return out

# why a building sends its units more than once this round, one reason for each time more
func _again(s, b) -> Array:
	var out := []
	if Sim.ebb(st, s, b): return out
	for x in Sim.retriggered(s): if is_same(x, b): out.append("From the Moonwell.")
	if is_same(Sim.overclocked(st, s), b): out.append("Overclock, this round.")
	if b.def.kind == "spawner" and Sim.waves(s, b): for i in out.size() + 1: out.append("%s, this round." % relic("r_conch").name)   # twice as many each time
	return out

# a placed building's units as they come out: Broodmother's Egg counts as they do (Sim.spawnBuilding)
func _spec(s, b, level := 0) -> Dictionary:
	return _hatch(s, Sim.effectiveSpec(s, b, level))
func _hatch(s, u: Dictionary) -> Dictionary:
	if not Sim.truthy(s.rules.get("egg")): return u
	return u.merged({"n": float(u.n) + Sim.C("eggN"), "hp": u.hp * Sim.C("egg"), "dmg": u.dmg * Sim.C("egg")}, true)

# the paths a placed building has: one, both with Master's Blueprint, or none yet
func _paths_of(b) -> Array: return ["A", "B"] if Sim.hasBoth(b, b.level) else [b.path] if b.path != null else []

# the round a sleeping building wakes in (the Titan's Cradle, or any with Tidecaller's Conch), 0 for one that sends its units now
func wakes(def: Dictionary) -> int:
	if def.get("unit") == null: return 0
	if not Sim.truthy(def.unit.traits.get("titan")): return st.round + 1 if Sim.truthy(shown_side().rules.get("conch")) and (st.round - st.get("wave0", 1)) % 2 != 0 else 0   # as Sim.ebb
	if st.round % Sim.TITAN_EVERY == 0: return 0
	return (int(st.round) / Sim.TITAN_EVERY + 1) * Sim.TITAN_EVERY

# a building as it is in this battle: the Singing Spire is of its tower's element
func as_here(def: Dictionary) -> Dictionary:
	return def.merged({"element": Sim.elementIn(shown_side(), def)}, true) if Sim.sings(def) else def

# the unit a card's building would send out now, the battle's twists included
func card_unit(def: Dictionary) -> Dictionary:
	var u := Sim.twisted(side(), Sim.arrivalUnit(def.unit, 1 + head_start(def.id)))
	if side().rules.get("skyhook") and u.kind == "melee": u = u.merged({"traits": u.get("traits", {}).merged({"reach": true}, true)}, true)   # as Sim.effectiveSpec
	var lone := Uniques.grow(def, int(Sim.num(side().rules.get("empty"))))   # the White Stag's, too
	if lone != 1.0: u = u.merged({"hp": u.hp * lone, "dmg": u.dmg * lone}, true)
	var s = side()
	# the relics that work wherever it stands (Sim.relicStats)
	var k: float = 1.0 + (Sim.C("keystone") * s.walls if s.rules.get("keystone") else 0.0) + Sim.C("nest") * Sim.num(s.rules.get("nest")) + (Sim.C("gem") if s.rules.get("gem") and Sim.rough(def) else 0.0)
	if s.rules.get("scales") and s.placed.size() + 1 >= int(Sim.C("scalesMin")) and s.placed.all(func(b): return b.level == 1 + head_start(def.id)): k += Sim.C("scales")   # as Sim.evenLevels once it stands
	if k != 1.0: u = u.merged({"hp": u.hp * k, "dmg": u.dmg * k}, true)
	# an Endless run's boons
	if s.hpUp != 1.0 or s.dmgUp != 1.0 or s.haste != 1.0: u = u.merged({"hp": u.hp * s.hpUp, "dmg": u.dmg * s.dmgUp, "ivl": u.ivl / s.haste}, true)
	return _hatch(s, u)

# a number in the colour of its own roll (k 0 health, 1 damage, 2 both: an aura), plain when it rolled about average. An aura's has a
# plus before it, so a bad roll makes it grey there, never red (Evan, 2026-12-24: "seeing red positive numbers is confusing")
func _roll_num(t: String, def: Dictionary, k: int) -> String:
	var rl = def.get("roll")
	if rl == null: return t
	var r: int = clampi(Run.rollRank(rl), 1, 5) if k == 2 else Run.statRank(rl[k])
	return t if r == 2 else "[color=#%s]%s[/color]" % [Color(RollMark.COLS[r]).lightened(0.18).to_html(false), t]

# a unit's numbers behind their icons, its armor type after its health and its damage type after its damage; hovering one
# says what it is (the space after an icon doesn't break: a number never starts a line without it)
func stat_line(u, hp: String, dmg: float, dmg_as := "%s") -> String:
	var out := []
	for x in [["Health", "s_hp", hp], [CT.arm_tip(str(u.at)), "k_" + str(u.at), str(u.at)],
			["Damage / time between attacks", "s_dmg", "%s[color=%s] / %ss[/color]" % [dmg_as % _r1(dmg), MUTE_T, _n(u.ivl)]],
			[CT.dmg_tip(str(u.dt)), "k_" + str(u.dt), str(u.dt)] if u.get("dt") != null else [],
			["Range", "s_range", _n(u.rng)], ["Speed", "s_speed", _r1(u.spd)]]:
		if x.size(): out.append("[hint=\"%s\"]%s\u00a0[b]%s[/b][/hint]" % [x[0], Look.img(x[1], 20), x[2]])
	return "   ".join(out)

# what the next level changes, for the Upgrade button
func next_level() -> String:
	var b = building(sel_uid)
	if b == null: return ""
	if b.def.get("unit") != null:
		var a = as_sent(side(), b)
		b.level += 1   # as if it were bought: what looks at the levels of the whole base (Balanced Scales, a Champion's Dais) counts it too
		var nx = as_sent(side(), b)
		b.level -= 1
		return "%s %s → [b]%s[/b]   %s %s → [b]%s[/b]" % [Look.img("s_hp", 16), CT.hp(a.hp), CT.hp(nx.hp), Look.img("s_dmg", 16), _r1(a.dmg), _r1(nx.dmg)]
	return "%s +%d%% → [b]+%d%%[/b]   %s +%s → [b]+%s[/b]" % [Look.img("s_hp", 16), 10 * (b.level - 1), 10 * b.level, Look.img("s_dmg", 16), CT.pct1((Sim.supportMult(b.level) - 1) * Sim.supRoll(b.def)), CT.pct1((Sim.supportMult(b.level + 1) - 1) * Sim.supRoll(b.def))]

# a placed building's unit, one for the whole group if it is a champion, as in info()
func as_sent(s, b) -> Dictionary:
	var u := _spec(s, b)
	if Sim.champions(s).has(b): Sim.asGiant(u, u.n)
	return u

# the tiles under a building: the card being placed as it is turned now, or a placed one
func cells_of(def: Dictionary, b = null) -> Array:
	if b == null: return CT.cells_of(def, rot)
	if b.get("cells") is Array and not b.cells.is_empty(): return CT.cells_of(b)
	return CT.cells_of(def, b.rot)

func trait_words(t) -> Array:
	var out := []
	if t == null: return out
	for k in t:
		if TRAIT.has(k): out.append(TRAIT[k])
	return out

# the traits a unit has from the building it came out of (RUN.TRAITS), by id: the panel gives each its icon and line, so they are no chips
func found_traits(t) -> Array:
	return Run.TRAITS().map(func(x): return x.id).filter(func(k): return t is Dictionary and Sim.truthy(t.get(k)))

# ---------- rule relics' markers ----------
# {by: {uid: [relic ids]}, pennant: {kinds, pct} or null, rows: [[relic id, what it gives now, whether that is anything]]}. Skyhook: melee spawners. Lone Banner: spawners with no
# copies. Lattice: an aura and a building touching only on a diagonal corner.
func relic_marks(s) -> Dictionary:
	var r: Dictionary = s.rules if s.rules is Dictionary else {}
	var by := {}
	var add := func(b, id: String) -> void:
		if not by.has(b.uid): by[b.uid] = []
		if not by[b.uid].has(id): by[b.uid].append(id)
	for b in s.placed:
		var sp: bool = b.def.kind == "spawner"
		if r.get("skyhook") and sp and b.def.get("unit") != null and Sim.madeAs(s, b).unit.kind == "melee": add.call(b, "r_skyhook")
		if r.get("lone") and sp and owned_in(s, b.def) == 1: add.call(b, "r_lone")
		if Sim.hermit(s, b): add.call(b, "r_hermit")
		if Sim.hasBoth(b, b.level): add.call(b, "r_both")
		if r.get("gem") and sp and Sim.rough(b.def): add.call(b, "r_gem")
		if r.get("acorn") and sp and st.round > b.stood: add.call(b, "r_acorn")
		if r.get("thread") and b.def.has("trait"):
			for n in Sim.neighbors(s, b): if n.def.kind == "spawner": add.call(n, "r_thread")
		if r.get("bell") and sp and st.phase == "build" and b.placedRound == st.round: add.call(b, "r_bell")
		if r.get("lattice") and b.def.kind == "aura":
			var ns := Sim.neighbors(s, b)
			for n in Sim.auraTouch(s, b):
				if not ns.has(n): add.call(b, "r_lattice"); add.call(n, "r_lattice")
	var pen = null
	if r.get("pennant"):
		var k := Sim.pennantKinds(s)
		pen = {"kinds": k, "pct": roundi(Sim.C("pennantStep") * 100 * k)}
	# the relics whose bonus changes as you build, for the list of bonuses (hud_lists.gd)
	var rows := []
	var pct := func(id: String, x: float): rows.append([id, "+%d%%" % roundi(100 * x), x > 0])
	if pen != null: pct.call("r_pennant", pen.pct / 100.0)
	if r.get("mason"): pct.call("r_mason", Sim.C("mason") * Sim.fullRows(s).size())
	if r.get("keystone"): pct.call("r_keystone", Sim.C("keystone") * s.walls)
	if r.get("drill"): pct.call("r_drill", Sim.C("drill") if Sim.pennantKinds(s) == 1 else 0.0)
	if r.get("scales"): pct.call("r_scales", Sim.C("scales") if Sim.evenLevels(s) else 0.0)
	if r.get("motley"): pct.call("r_motley", Sim.C("motley") * Sim.activeBonuses(s))
	if r.get("nest"): pct.call("r_nest", Sim.C("nest") * float(r.nest))
	return {"by": by, "pennant": pen, "rows": rows}

# the battle's twists, as the data has them: {id, name, text, ...}
func twists() -> Array:
	return st.get("twists", {}).keys().map(func(id): return Sim.Twists.info(id))

# the dare you took on this battle, as the data has it, or null
func dare():
	for e in GD.RUN.EVENTS:
		if e.id == side().dare: return e
	return null

func owned_in(s, def: Dictionary) -> int:
	var n := 0
	for b in s.placed:
		if Sim.base_id(b.def) == Sim.base_id(def): n += 1
	return n

static func relic(id: String) -> Dictionary:
	for x in GD.RUN.get("RELICS", []):
		if x.id == id: return x
	return {"name": id, "short": ""}

# what its card says and what its sheet adds, such as how many buildings it needs
static func relic_tip(x: Dictionary) -> String:
	return str(x.short) + ("\n" + str(x.more) if x.has("more") else "")

# ---------- bonuses ----------
# [{name, tag, count, level, next: the count the next step needs, tip}], the strongest first
func bonus_lines(s) -> Array:
	var out := []
	var foes: bool = s.team != side().team   # told of the enemy: "their", and their +20% is no good news
	var tags: Array = s.counts.keys()
	tags.sort_custom(func(a, b): return s.counts[a] > s.counts[b])
	for tag in tags:
		var c: int = s.counts[tag]
		var lvl: int = s.levels.get(tag, 0)
		var i: Array = GD.BONUS_INFO.get(tag, [tag, "", "", ""])
		var tip := "[b][color=%s]%s[/color][/b]   %s ×%d" % [GOLD_T, i[0], tag, c]
		var parley: bool = s.uniq.has("q_parley") and GD.FACTIONS.has(tag)
		for x in [[2, Uniques.stretched(i[1])]] if parley else [[2, i[1]], [4, i[2]], [6, i[3]]]:
			tip += "\n[color=%s][b]%d[/b]  %s[/color]" % [GOLD_T if lvl >= x[0] else MUTE_T, x[0], x[1]]
		if (s.towerEl == tag and Sim.towerCounts(s)) or s.towerFa == tag: tip += "\nYour tower counts as 1."
		if foes: tip = tip.replace("your ", "their ").replace("Your ", "Their ")
		if GD.ELEMENTS.has(tag): tip += "\n" + ElementTip.bb(tag, 16.0, false, null, foes)
		out.append({"name": i[0], "tag": tag, "count": c, "level": lvl, "next": 2 if c < 2 or parley else (4 if c < 4 else 6), "tip": tip})
	return out

# ---------- the enemy ----------
func seen_lines() -> Array:
	var log: Dictionary = foe().spawnLog if foe().spawnLog is Dictionary else {}
	var alive := {}
	for u in st.units:
		if u.side == 1 and (players() == 1 or u.owner == me + 1):
			if not alive.has(u.name): alive[u.name] = {"n": 0, "kind": u.kind, "dt": u.dt, "at": u.at, "el": Sim.elementOf(u), "air": false}
			alive[u.name].n += 1
			if Sim.canHitAir(u): alive[u.name].air = true
	var names := []
	for k in log: if not names.has(k): names.append(k)
	for k in alive: if not names.has(k): names.append(k)
	var out := []
	for k in names:
		var i = log.get(k, alive.get(k))
		var boss: bool = st.get("lord") != null and st.lord.name == k   # he came once and stays
		out.append({"name": k, "kind": cap(str(i.kind)), "last": 1 if boss else (int(log[k].n) if log.has(k) else 0), "lane": int(alive[k].n) if alive.has(k) else 0,
			"hint": counter_hint(i.dt, i.at), "dt": i.dt, "at": i.at, "el": null if boss else i.el,
			"dive": Sim.truthy(def_of_unit(k).get("unit", {}).get("traits", {}).get("towerDive")),
			"air": [log, alive].any(func(x): return x.has(k) and x[k].get("air", false))})   # whether those you have seen can hit flyers
	return out

func scouted() -> Array:
	var ids: Array = side().scout
	var out := []
	for id in ids:
		for b in foe().placed:
			if b.uid == id: out.append(b)
	return out

func enemy_info() -> Dictionary:
	var e: Dictionary = st.enemy
	return {"mine": int(foe().mine), "mine_income": int(foe().mine) * roundi(Sim.C("mineIncome")), "name": e.get("name", "Enemy"), "factions": e.get("factions", []), "elements": e.get("elements", []), "kinds": (e.get("pool", []) as Array).size(),
		"echo": st.echo.name if st.echo != null else ""}

func dmg_hint(dt) -> String:
	if dt == null: return ""
	var TT: Dictionary = GD.TYPE_TABLE
	var strong := ""; var weak := ""
	for a in ARM:
		if strong == "" and float(TT[dt][a]) > 1: strong = a
		if weak == "" and float(TT[dt][a]) < 1: weak = a
	var parts := []
	if strong != "": parts.append("strong vs " + strong)
	if weak != "": parts.append("weak vs " + weak)
	return str(dt) + ": " + ", ".join(parts) + (", +%d%% vs towers" % roundi((Sim.C("structSiege") - 1) * 100) if dt == "Siege" else "")

func arm_hint(at) -> String:
	var TT: Dictionary = GD.TYPE_TABLE
	var wk := ""; var rs := ""
	for d in DMG:
		if wk == "" and float(TT[d][at]) > 1: wk = d
		if rs == "" and float(TT[d][at]) < 1: rs = d
	var parts := []
	if wk != "": parts.append("weak to " + wk)
	if rs != "": parts.append("resists " + rs)
	return CT.arm_name(at) + ": " + ", ".join(parts)

func counter_hint(dt, at) -> String:
	return (dmg_hint(dt) + " · " if dt != null else "") + arm_hint(at)

# ---------- units ----------
func _unit(id: int):
	for u in st.units:
		if u.id == id and not u.dead: return u
	return null

# in the build phase too (Evan, 2026-12-23: "I want to be able to select and read units during build phase"). One thing is
# selected at a time: a unit takes the place of a building or a card, and they of it
func select_unit(id: int) -> void:
	sel_unit = id; sel_tower = false
	if id >= 0: sel_uid = 0; sel_card = ""; _tower_open = ""; rot = 0; hint = ""
	changed.emit()

# X (Y on a controller in the build phase): the next unit on the lane toward the enemy tower, starting where the armies meet
func next_unit() -> int:
	var alive := []
	for u in st.units:
		if not u.dead and u.hp > 0: alive.append(u)
	if alive.is_empty(): return -1
	alive.sort_custom(func(a, b): return a.pos < b.pos or (a.pos == b.pos and a.id < b.id))
	var i := -1
	for j in alive.size():
		if alive[j].id == sel_unit: i = j
	if i < 0:
		var front := -1.0
		for u in alive:
			if u.side == 0: front = maxf(front, u.pos)
		if front < 0: front = alive[0].pos
		i = 0
		for j in alive.size():
			if alive[j].pos >= front: i = j; break
	else:
		i = (i + 1) % alive.size()
	select_unit(alive[i].id)
	unit_stepped.emit(sel_unit)
	return sel_unit

# ---------- what your tower shoots at (Evan, 2026-12-25: "Players should be able to select their tower and change what it is attacking") ----------
# In a fight only: select the tower, then the enemy. It stays selected, so the next enemy is one more press. Selecting it again goes back
# to the nearest, as it does by itself once the picked one has fallen (Sim.aimTower). In co-op this is about your own shots
func select_tower() -> void:
	if st.is_empty() or st.phase != "combat": return
	if sel_tower:
		if not aim_at(0): deselect()
		return
	select_unit(-1)
	sel_uid = 0; sel_tower = true
	changed.emit()

func can_aim(id: int) -> bool:
	return Sim.canAim(st, me, id)

# the enemy your tower goes for, by your pick (0: none, it takes the nearest). In co-op at once, before the host has answered
func aim_id() -> int:
	if _aim_sent >= 0: return _aim_sent
	return side().aim if Sim.aimed(st, side()) != null else 0

func aim_at(id: int) -> bool:
	if st.phase != "combat" or id == aim_id() or id != 0 and not can_aim(id): return false
	if net != null:
		_aim_sent = id
		net.battle_request("aim", [id])
	elif not Sim.aimTower(st, me, id): return false
	acted.emit("aim", id)
	changed.emit()
	return true

# the next enemy to shoot at (d 1) or the one before, by how near they are to your tower
func step_aim(d: int) -> int:
	var l: Array = st.bySide[1].filter(func(e): return Sim.towerSees(e))
	if l.is_empty() or st.phase != "combat": return 0
	l.sort_custom(func(a, b): return a.pos < b.pos or (a.pos == b.pos and a.id < b.id))
	var now := aim_id()
	if now == 0:   # from the one it shoots at by itself
		var t = Sim.towerTarget(st, side())
		if t != null: now = t.id
	var i := -1
	for j in l.size():
		if l[j].id == now: i = j
	var to: int = l[posmod(i + d, l.size()) if i >= 0 else (0 if d > 0 else l.size() - 1)].id
	aim_at(to)
	return to

# the unit the console is about: the one selected, or your tower's target while the tower is
func read_id() -> int:
	return aim_id() if sel_tower and aim_id() else sel_unit

func unit_info() -> Dictionary:
	if read_id() < 0: return {}
	var u = _unit(read_id())
	if u == null: return {} if sel_tower else {"dead": true}
	var src = null
	if u.side == 0 and u.src and u.owner < st.sides.size(): src = Sim.byUid(st.sides[u.owner], u.src)
	var whose := "Ally" if u.side == 0 else "Enemy"
	if players() > 1 and u.side == 0: whose = "Yours" if u.owner == me else "Ally"
	var from := _maker(u)
	var hp := "%s/%s" % [CT.hp(clampi(ceili(u.hp), 0, roundi(u.maxHp))), CT.hp(u.maxHp)]
	var def := def_of_unit(u.name)
	var sh := card_text(def) if not def.is_empty() else {"a": "", "d": ""}
	var chips := []
	if u.tamed: chips.append({"t": "Tamed", "tip": "", "warn": false})
	if src != null: chips.append({"t": lv(_came_at.get(u.id, src.level)), "tip": "From %s" % src.def.name, "warn": false})
	var own := trait_words(def.unit.get("traits", {})) if not def.is_empty() else []
	var found := found_traits(u.traits)   # each has its own line, so it is no chip
	for w in trait_words(u.traits.keys().filter(func(k): return not (k in found))):
		if not (w in own): chips.append({"t": w, "tip": "", "warn": false})
	# its building's path, once the unit came out with it: its own card still has the number the path changed ("Heals for 30%")
	var path := ""
	if src != null and int(_came_at.get(u.id, src.level)) >= int(Sim.C("pathLevel")) and src.def.unit != null and src.def.unit.name == u.name:
		for p in _paths_of(src): path += "\n[b][color=%s]%s:[/color][/b] %s" % [GOLD_T, src.def.paths[p].name, src.def.paths[p].text]
	return {"name": u.name, "element": Sim.elementOf(u), "top": st.sides[u.owner].top, "whose": whose, "side": u.side, "kills": u.kills, "stats": stat_line(u, hp, u.dmg * (1 + u.growth)), "bounty": _bounty(u),
		"ability": ("[b]%s:[/b] " % sh.a if sh.a != "" else "") + str(sh.d) + path, "traits": found, "chips": chips, "hp": u.hp / maxf(1.0, u.maxHp),
		"ref": u, "statuses": statuses(u), "rolled": not from.is_empty() and not Uniques.is_one(from), "roll": from.get("roll")}

# what the other team earns for it, a coin and a number. Nothing for a unit nobody paid for (Sim.bountyOf)
func _bounty(u) -> String:
	if not u.bounty: return ""
	return "[hint=%s]%s\u00a0[b]%s[/b][/hint]" % ["Bounty: the gold %s for killing it. Tower kills pay %d%%." % ["the enemy gets" if u.side == 0 else "your team shares" if players() > 1 else "you get", roundi(Sim.C("towerKill") * 100)], Look.img("coin", 20), CT.whole(u.bounty)]

# the building that sent this unit out, as its owner has it, when buildings roll on its side; {} for a summoned one, a
# boss, and an enemy whose buildings don't roll
func _maker(u) -> Dictionary:
	if u.summon or u.lord or not u.src or u.owner >= st.sides.size(): return {}
	var s = st.sides[u.owner]
	if u.side != 0 and not s.placed.any(func(x): return x.def.get("roll") != null): return {}
	var b = Sim.byUid(s, u.src)
	return b.def if b != null else _sold.get(Vector2i(u.owner, u.src), {})

# sells, and remembers what it was: its units may still be on the lane
var _came_at := {}                # unit id -> its building's level when it came out: an upgrade since doesn't change it
var _sold := {}                   # (owner, uid) -> its definition
func _sell(si: int, uid: int) -> bool:
	var b = Sim.byUid(st.sides[si], uid)
	var ok := Sim.sell(st, si, uid)
	if ok: _sold[Vector2i(si, uid)] = b.def
	return ok

# the building that sends out this kind of unit ({} for a summoned one)
func def_of_unit(unit_name: String) -> Dictionary:
	for d in GD.BUILDINGS + GD.COMMANDER_BUILDINGS + GD.UNIQUE_BUILDINGS:
		if d.get("unit") != null and d.unit.name == unit_name: return d
	return {}

# the statuses abilities left on a unit, for the console (docs/unit-abilities.md "Status on units"): name, seconds left
# (0 for a lasting one), colour and what it means
func statuses(u) -> Array:
	var out := []
	for x in Hud.STATUS:
		var t := float(u.get(x[0]))
		if t > 0: out.append({"name": x[1], "t": t, "col": x[2], "text": x[3]})
	if u.shield > 0: out.append({"name": "Shield %s" % CT.hp(ceili(u.shield)), "t": 0.0, "col": "#C9C2B0", "text": "Takes damage before health does."})
	if u.growth > 0.05: out.append({"name": "Bloodlust +%d%%" % roundi(u.growth * 100), "t": 0.0, "col": "#ffe08a", "text": "Bonus damage from kills."})
	if u.ramp > 0 and truthy_trait(u, "ramp"): out.append({"name": "Tempest %d" % mini(int(u.ramp), 99), "t": 0.0, "col": "#D9C8FF", "text": "+10% damage per attack."})
	if u.melt: out.append({"name": "Meltdown", "t": 0.0, "col": "#ff7a2a", "text": "×2 damage, but burns itself."})
	if u.lockN > 0: out.append({"name": "Locked on +%d%%" % roundi(u.lockN * float(GD.CFG.lockStep) * 100), "t": 0.0, "col": "#8fe0e4", "text": "Bonus damage against the same target."})
	if truthy_trait(u, "spears") and u.spearOn: out.append({"name": "Spears set", "t": 0.0, "col": "#f4ead2", "text": "Next hit deals ×2 damage and knocks back."})
	return out

static func truthy_rule(s, k: String) -> bool:
	return Sim.truthy(s.rules.get(k))

static func truthy_trait(u, k: String) -> bool:
	return u.traits is Dictionary and Sim.truthy(u.traits.get(k))

# ---------- the report ----------
func report() -> Dictionary:
	var p = side(); var e = foe()
	var T0 = st.sides[0]; var T1 = st.sides[1]
	var w := won()
	var title := "Victory" if w else ("You quit: counts as a loss" if st.get("quit", false) else "Defeat")
	var rows := []
	var mine_b: Array = Sim.owned(p) + ([p.burnt] if p.burnt != null else [])   # what Ashfall took fought too
	for b in mine_b: rows.append(_credit_row(b, p))
	rows.sort_custom(func(a, b): return a.dmg > b.dmg)
	var erows := []
	for b in Sim.owned(e) + ([e.burnt] if e.burnt != null else []): erows.append(_credit_row(b, e))
	for who in ["lord", "headsman"]:   # the last boss himself, and the Headsman's Purse's champion: no building sent them
		var u = st.get(who)
		if u != null:
			var c = e.champCount
			erows.append({"name": u.name, "level": 0, "path": null, "path_name": "", "dmg": maxf(0.0, u.dmgDone - c.over), "taken": c.taken, "healed": c.healed,
				"kills": u.kills, "aura": false, "sup": 0.0, "def": {}, "dt": u.dt, "who": who})
	erows.sort_custom(func(a, b): return a.dmg > b.dmg)
	# the reason you lost, and the same in a few words for the end of the run
	var why := ["", ""] if w else ["", "You left the battle"] if st.get("quit", false) else _what_beat(_team_rows(erows, e)) if erows.size() or st.timeUp else ["", ""]
	return {"won": w, "title": title, "quit": st.get("quit", false), "round": st.round,
		"boss": st.enemy.name if st.get("lord") != null else "", "you": [ceilf(maxf(0, T0.towerHp)), T0.towerMaxHp], "enemy": [ceilf(maxf(0, T1.towerHp)), T1.towerMaxHp],   # rounded up, as over the battle
		"bounty": [p.bounty, e.bounty], "rows": rows, "erows": erows, "dealt": p.dealt, "taken": p.taken,
		"towers": [_tower_row(p.team), _tower_row(e.team)], "rest": [_rest_row(p), _rest_row(e)], "tamed": [_count_row(p.tameCount), _count_row(e.tameCount)],
		"bonus": bonus_lines(p), "enemy_bonus": bonus_lines(e), "beat": why[0], "beat_short": why[1]}

# in co-op the whole enemy team's buildings, so that every player reads the same reason: the rows of the base you faced, and the others'
func _team_rows(erows: Array, faced) -> Array:
	var out := erows.duplicate()
	for s in st.sides:
		if s.team == faced.team and not is_same(s, faced):
			for b in Sim.owned(s) + ([s.burnt] if s.burnt != null else []): out.append(_credit_row(b, s))
	return out

# what beat you, with one reason: flyers your army couldn't fight, armor that halved your damage, or else the damage type
# that hurt most and what resists it (docs/ui-wording.md). [the report's line, the end screen's few words]
const FEW_AIR := 0.15    # at most this share of your units could fight flyers
const HALVED := 0.75    # at least this share of your damage hit armor that resists it
func _what_beat(erows: Array) -> Array:
	if st.burned: return ["Your tower burned down before you won.", "Your tower burned down"]
	var why := _reason(erows)
	if not st.timeUp: return why
	if why[0] == "": return ["Time ran out. The enemy tower had more health left.", "Time ran out"]
	return ["Time ran out. " + why[0], why[1].replace("Beaten by", "Out of time against")]

# out of time there may be none (["", ""]): no enemy building did damage
func _reason(erows: Array) -> Array:
	var by := {}   # copies of a building count as one
	var gate := {}   # what each took off your tower
	var deals := {}   # the damage type of each one's units
	var flies := {}
	var all := 0.0
	for r in erows:
		by[r.name] = float(by.get(r.name, 0.0)) + float(r.dmg)
		all += float(r.dmg)
		gate[r.name] = float(gate.get(r.name, 0.0)) + float(r.get("gate", 0.0))
		var u = r.def.get("unit")
		if u != null:
			deals[r.name] = u.dt
			if u.kind == "flying": flies[r.name] = true
	for who in ["lord", "headsman"]:
		if st.get(who) != null: deals[st[who].name] = st[who].dt
	var top: Array = by.keys()
	top.sort_custom(func(a, b): return by[a] > by[b])
	var sent := 0; var air := 0; var raw := 0.0; var res := {}   # your army's, with your partners' in co-op
	for s in st.sides:
		if s.team != side().team: continue
		sent += s.sent; air += s.sentAir; raw += s.raw
		for t in s.resisted: res[t] = res.get(t, 0.0) + s.resisted[t]
	var fly: Array = top.filter(func(n): return flies.has(n) and by[n] > 0)
	var fly_dmg: float = fly.reduce(func(x, n): return x + by[n], 0.0)
	# flyers that went past your army for the tower (a Gargoyle), and took most of it: they beat you, whoever won the lane
	var at_gate: Array = fly.filter(func(n): return gate[n] > 0)
	if at_gate.reduce(func(x, n): return x + gate[n], 0.0) > gate.values().reduce(func(x, y): return x + y, 0.0) / 2:
		at_gate.sort_custom(func(a, b): return gate[a] > gate[b])
		fly = at_gate; fly_dmg = all
	if fly.size() and (fly[0] == top[0] or fly_dmg >= all / (2 if air else 3)) and air <= sent * FEW_AIR:
		return ["%s %s flyers. %s of your units could hit them." % [" and ".join(fly.slice(0, 2)), "sends" if fly.size() == 1 else "send", "Few" if air else "None"],
			"Beaten by flyers that %s of your units could hit" % ("few" if air else "none")]
	var hurt: bool = top.size() > 0 and by[top[0]] > 0
	top = top.slice(0, 2).filter(func(n): return by[n] > 0) if hurt else top.slice(0, 1)
	var text := "Most of the damage came from " + " and ".join(top)
	var first := "" if st.timeUp else text + ". "   # after "Time ran out." the armor alone is the reason
	for t in res:
		if res[t] >= raw * HALVED:
			var arm := _resists(t)
			if arm == "Unarmored": return [first + "Unarmored enemies halved your %s damage." % t, "Beaten by unarmored enemies that halved your %s damage" % t]
			return [first + "Enemy %s armor halved your %s damage." % [arm, t], "Beaten by %s armor that halved your %s damage" % [arm, t]]
	if st.timeUp and not hurt: return ["", ""]
	var short := "Beaten by " + " and ".join(top)
	var worst := ""; var wv := -1.0
	for t in DMG:
		var took := 0.0
		for x in st.sides:
			if x.team == side().team: took += float(x.taken.get(t, 0.0))
		if took > wv: wv = took; worst = t
	# the advice is about the one named first: with two of different types, only that one is named, with its own type
	if hurt and deals.has(top[0]):
		worst = deals[top[0]]
		if top.size() > 1 and deals.get(top[1]) != worst: text = top[0] + " did the most damage"
	if st.twists.has("rust"): return [text + ", mostly %s damage." % worst, short]   # nobody has armor
	var ah := _resists(worst)
	if _wears(ah) >= 0.5: return [text + ", mostly %s damage." % worst, short]   # no advice to build what you had
	return [text + ", mostly %s damage. " % worst + ("Unarmored units resist it." if ah == "Unarmored" else "%s armor resists it." % ah), short]

# the share of the units your team sent in the last round that had this armor
func _wears(at: String) -> float:
	var n := 0; var all := 0
	for s in st.sides:
		if s.team == side().team:
			for u in s.spawnLog.values(): all += u.n; n += u.n if u.at == at else 0
	return float(n) / maxi(1, all)

static func _resists(dt: String) -> String:
	for a in ARM:
		if float(GD.TYPE_TABLE[dt][a]) < 1: return a
	return ""

func path_names(b) -> String:
	return ", ".join(_paths_of(b).map(func(p): return b.def.paths[p].name))

# one building in the report: what struck home (Building.counts(): no blow counts past what its target had left). An aura has no
# damage of its own: sup is what it added to the spawners round it, which their rows count too
func _credit_row(b, s = null) -> Dictionary:
	var c: Array = b.counts()
	var aura: bool = b.def.kind == "aura"
	return {"name": b.def.name, "level": b.level, "path": b.path, "path_name": path_names(b),
		"dmg": 0.0 if aura else c[0], "gate": b.gate, "taken": c[1], "healed": c[2], "kills": b.kills, "aura": aura, "sup": c[0] if aura else 0.0, "def": b.def,
		"dt": (b.def if s == null else Sim.madeAs(s, b)).unit.dt if b.def.get("unit") != null else "", "burnt": st.sides.any(func(s): return s.burnt != null and is_same(s.burnt, b))}

# a team's tower: its shots, and what the other team's units took off it. Partners share one
func _tower_row(team: int) -> Dictionary:
	var row := {"dmg": 0.0, "taken": 0.0, "healed": 0.0, "kills": 0}
	var life := 0.0
	for s in st.sides:
		if s.team != team: row.taken += s.towerDmgTotal; continue
		life = maxf(life, s.towerMaxHp)
		var c: Array = s.towerCount.counts()
		row.dmg += c[0]; row.healed += c[2]; row.kills += c[3]
	row.taken = minf(row.taken, life)   # the last blow counts no more than it had left
	return row

# what no building did: storm bolts, units that a bonus or a twist raised, units whose building was sold
func _rest_row(s) -> Dictionary:
	return _count_row(s.restCount)

static func _count_row(count) -> Dictionary:
	var c: Array = count.counts()
	return {"dmg": c[0], "taken": c[1], "healed": c[2], "kills": c[3]}

# ---------- small words ----------
static func cap(s: String) -> String:
	return s.left(1).to_upper() + s.substr(1)

static func lv(n: int) -> String:
	return "[color=%s]Lv %d[/color]" % [GOLD_T, n]

static func path_chip(b) -> String:
	if b.path == null: return ""
	return "[color=%s][b]%s:[/b] %s[/color]" % [GOLD_T, b.path, b.def.paths[b.path].name]

static func _pct(m: float) -> String:
	return "%d%%" % roundi((m - 1) * 100)

static func _r1(x: float) -> String:
	return _n(roundf(x * 10) / 10) if x < 10000 else CT.big(x)

static func _n(x) -> String:
	var f := float(x)
	return str(int(f)) if is_equal_approx(f, roundf(f)) else str(snappedf(f, 0.01))

static func fmt(n: float) -> String: return CT.whole(n)
