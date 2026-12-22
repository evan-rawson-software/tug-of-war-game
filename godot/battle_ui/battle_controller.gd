# The battle screen's controller: what the player can do in a battle and what the screen says about it, with no nodes,
# so the screen and the headless test share it. A port of the browser demo's battle screen logic (src/ui.js): the build
# strip's wording, cell taps, placing with Turn, upgrade and the path pick at level 4, sell, the gold mine, the tower,
# Start round, tapping a unit for its stats and kills, the scouting lists and the report. Rules always come from
# godot/sim/sim.gd; this file never changes them.
#
# The battle runs at a fixed 20 ticks a second (Sim CFG.dt) whatever the frame rate: advance(delta) runs the ticks due
# and leaves `alpha`, how far the drawing is into the next tick, for the 3D view's interpolation.
extends RefCounted

const Sim := preload("res://godot/sim/sim.gd")
const Hud := preload("res://godot/battle_ui/battle_hud.gd")
const GD := preload("res://godot/sim/game_data.gd")
const Look := preload("res://godot/battle_ui/ui_skin.gd")
const CT := preload("res://godot/ui/core/card_text.gd")

signal changed                       # the base or the selection changed: redraw the build HUD and the board
signal phase_changed(from: String, to: String)
signal acted(what: String, uid: int) # place, upgrade, path, sell, mine, tower, refused: for the screen's sounds and sparkle

const TYPES := ["Slashing", "Piercing", "Magic", "Siege", "Other"]
const ARM := ["Unarmored", "Light", "Medium", "Heavy"]
const DMG := ["Slashing", "Piercing", "Magic", "Siege"]
const TRAIT := {
	"mark": "Mark", "guard": "Guard", "reach": "Reach (hits flyers)", "cloak": "Cloaked until it attacks", "lifesteal": "Life drain", "splash": "Splash",
	"slow": "Slow on hit", "heal": "Heals allies", "summonOnDeath": "Revives once as a Skeleton",
	"deathBurst": "Explodes on death", "growOnKill": "Bloodlust", "execute": "Finisher", "shred": "Sunder", "weaken": "Rune of Weakness", "pierce": "Piercing shot",
	"antiAir": "+75% damage to flyers", "backline": "Targets the back line", "regen": "Regeneration", "thorns": "Spiked armor", "burn": "Burn", "chain1": "Chains to 1 extra enemy",
	"towerDive": "Tower dive", "launch": "Flings goblins", "summonOnKill": "Kills rise as Skeletons", "harvest": "Soul harvest", "ramp": "Ramping damage",
	"charge": "Thunder charge", "devotion": "Devotion", "spray": "Flame spray",
	"quake": "Quake", "pack": "Pack", "hex": "Hex",
}
const GOLD_T := "#f0cf85"
const MUTE_T := "#b8ad99"

static var speed := 1                # 1, 2 or 4: kept between battles (and saved, see load_prefs)
static var _prefs_loaded := false
const PREFS := "user://battle_ui.cfg"

var st: Dictionary = {}
var setup: Dictionary = {}
var record = null
var me := 0                          # this player's side (0 solo; co-op players are 0, 2, 4, 6)
var sel_card := ""                   # the loadout card being placed
var sel_uid := 0                     # the placed building selected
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
var _card_text := {}
# co-op over the network (godot/net/coop_session.gd): every building action and the round start go through `net`,
# whose host puts them in one order and sends them back to every copy (lockstep: each copy runs the same battle from
# the same setup and the same ordered actions). null in a solo battle and in the local test battle.
#   net.battle_request(name, args) -> void   a building action of this player (or "ready" for the round)
#   net.battle_ready_count() -> Array        [ready players, players still in]
#   net.battle_is_ready() -> bool            this player is ready for the round
var net = null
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
	battle_n += 1
	sel_card = s.playerIds[0] if s.playerIds.size() else ""
	sel_uid = 0; rot = 0; hint = ""; just_placed = 0; sel_unit = -1; acc = 0.0; alpha = 1.0; paused = false
	_last_phase = st.phase
	changed.emit()

func side():
	return st.sides[me]

func foe():
	return st.sides[me + 1]

func tower_side():
	return st.sides[side().team]

func players() -> int:
	return int(st.get("players", 1))

func card_text(def: Dictionary) -> Dictionary:
	if _card_text.is_empty():
		var f := FileAccess.open("res://godot/battle_ui/data/card_text.json", FileAccess.READ)
		_card_text = JSON.parse_string(f.get_as_text()) if f else {"SHORT": {}}
	var sh: Dictionary = _card_text.SHORT
	return sh.get(def.get("base", def.id), {"a": "", "d": def.get("text", "")})

# ---------- the clock ----------
# runs the ticks due for delta seconds of real time; returns how many ran
func advance(delta: float) -> int:
	var n := 0
	if st.is_empty(): return 0
	if st.phase == "combat" and not paused:
		acc += delta * (1 if net != null else speed) * (1.0 if net != null else access_speed) # co-op runs at one speed for everyone (src/ui.js)
		while acc >= Sim.C("dt") and st.phase == "combat" and n < 40:
			Sim.tick(st, Sim.C("dt")); acc -= Sim.C("dt"); n += 1
		if n >= 40: acc = 0.0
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
	if st.phase == "build":
		sel_unit = -1
		sel_uid = 0
		hint = ""
	elif sel_unit >= 0 and _unit(sel_unit) == null:
		sel_unit = -1
	phase_changed.emit(from, st.phase)
	changed.emit()

func set_speed(v: int) -> void:
	speed = v
	save_prefs()

func cycle_speed() -> void:
	set_speed(2 if speed == 1 else (4 if speed == 2 else 1))

static func load_prefs() -> void:
	if _prefs_loaded: return
	_prefs_loaded = true
	var c := ConfigFile.new()
	if c.load(PREFS) == OK: speed = int(c.get_value("battle", "speed", 1))
	if not speed in [1, 2, 4]: speed = 1

static func save_prefs() -> void:
	var c := ConfigFile.new()
	c.load(PREFS)
	c.set_value("battle", "speed", speed)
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
	sel_uid = 0; sel_card = ""; rot = 0; hint = ""
	var ok := Sim.startRound(st)
	acc = 0.0
	_check_phase()
	return ok

# picks a card to place (never unpicks it, unlike a tap on the card)
func pick_card(id: String) -> void:
	sel_card = id; rot = 0; sel_uid = 0; hint = ""
	changed.emit()

func select_card(id: String) -> void:
	sel_card = "" if sel_card == id else id
	rot = 0; sel_uid = 0; hint = ""
	changed.emit()

# steps the selected card through the loadout (the bumpers)
func step_card(d: int) -> void:
	var ids := loadout_ids()
	if ids.is_empty(): return
	var i := ids.find(sel_card)
	i = (i + d + ids.size()) % ids.size() if i >= 0 else (0 if d > 0 else ids.size() - 1)
	sel_card = ids[i]; rot = 0; sel_uid = 0; hint = ""
	changed.emit()

func loadout_ids() -> Array:
	var out := []
	for d in side().loadout: out.append(d.id)
	return out

func deselect() -> void:
	sel_card = ""; sel_uid = 0; rot = 0; hint = ""
	changed.emit()

func turn() -> void:
	if sel_card == "": return
	var d: Dictionary = GD.DEF[sel_card]
	if Sim.turns(d) < 2: return
	rot = (rot + 1) % Sim.turns(d); hint = ""
	changed.emit()

func foot(def: Dictionary, r := rot) -> Vector2i:
	return Sim.foot(def, r)

func building(uid: int):
	return Sim.byUid(side(), uid) if uid else null

func price(def: Dictionary) -> float:
	return Sim.cost(side(), def)

func owned(def: Dictionary) -> int:
	var n := 0
	for b in side().placed:
		if is_same(b.def, def): n += 1
	return n

func head_start(id: String) -> int:
	return int(side().head.get(id, 0)) if side().head is Dictionary else 0

# the tiles the selected card can go on now (every tile of every footprint that fits and is affordable)
func ok_cells() -> Dictionary:
	var out := {}
	if sel_card == "" or not is_build(): return out
	var def: Dictionary = GD.DEF[sel_card]
	var s = side()
	if s.gold < Sim.cost(s, def): return out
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

# a tap on a tile of the base (ui.js cellTap)
func cell_tap(x: int, y: int) -> void:
	if not is_build(): return
	var s = side()
	hint = ""
	var uid = s.cells.get(Vector2i(x, y))
	if uid != null:
		var b = Sim.byUid(s, uid)
		if sel_card != "": hint = "Tile taken: selected %s." % b.def.name
		sel_uid = b.uid; sel_card = ""
		changed.emit(); return
	if sel_card == "":
		hint = "Pick a building to place first."
		sel_uid = 0
		changed.emit(); return
	_place(anchor_for(x, y))

# places the selected card with its top-left tile exactly at `at` (the placing ghost's spot), refusing with a hint if it
# doesn't fit there or costs too much; true if it was placed
func place_at(at: Vector2i) -> bool:
	if not is_build() or sel_card == "": return false
	hint = ""
	var n0: int = side().placed.size()
	var fits := Sim.canPlace(side(), GD.DEF[sel_card], at.x, at.y, rot)
	_place(at if fits else Vector2i(-99, -99))
	if net != null: return fits and side().gold >= Sim.cost(side(), GD.DEF[sel_card]) # sent: the host answers
	return side().placed.size() > n0

# stops placing after a placement (the RTS way, unless Shift is held), keeping the hint it left
func stop_placing() -> void:
	if sel_card == "": return
	sel_card = ""; rot = 0
	changed.emit()

func _place(at: Vector2i) -> void:
	var s = side()
	var def: Dictionary = GD.DEF[sel_card]
	if s.gold < Sim.cost(s, def):
		hint = "Not enough gold for %s." % def.name
		acted.emit("refused", 0)
		changed.emit(); return
	var nb = null
	if at.x > -99 and net != null:
		net.battle_request("place", [sel_card, at.x, at.y, rot])
		return
	if at.x > -99: nb = Sim.place(st, me, sel_card, at.x, at.y, rot)
	_after_place(nb, def)

func _after_place(nb, def: Dictionary) -> void:
	just_placed = nb.uid if nb != null else 0
	if nb != null:
		acted.emit("place", nb.uid)
		if Sim.needsPath(nb, nb.level):
			sel_uid = nb.uid; sel_card = ""; rot = 0
			hint = "%s arrived at level %d (head start): pick its path for this battle." % [def.name, nb.level]
			changed.emit(); return
		if lonely_aura(nb): hint = "%s touches no spawner, so it does nothing yet. Place a spawner next to it." % def.name
	else:
		acted.emit("refused", 0)
		hint = "%s doesn't fit there." % def.name + (" Tap Turn to try it another way." if Sim.turns(def) > 1 else "")
	changed.emit()

func select_building(uid: int) -> void:
	var b = building(uid)
	if b == null: return
	var c: Vector2i = Sim.tilesOf(b)[0]
	cell_tap(c.x, c.y)

func lonely_aura(b) -> bool:
	if b == null or b.def.kind != "aura": return false
	for n in Sim.auraTouch(side(), b):
		if n.def.kind == "spawner": return false
	return true

func upgrade(path = null) -> bool:
	var b = building(sel_uid)
	if b == null: return false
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
	if b == null: return false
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
	if b == null: return false
	return choose_path(p) if Sim.needsPath(b, b.level) else upgrade(p)

func sell() -> bool:
	var b = building(sel_uid)
	if b == null: return false
	var uid: int = b.uid
	if net != null:
		net.battle_request("sell", [uid])
		return false
	var ok := Sim.sell(st, me, uid)
	if ok: acted.emit("sell", uid)
	sel_uid = 0; hint = ""
	changed.emit()
	return ok

func upgrade_mine() -> bool:
	if net != null:
		net.battle_request("upgradeMine", [])
		return false
	var ok := Sim.upgradeMine(st, me)
	if ok: acted.emit("mine", 0)
	changed.emit()
	return ok

func upgrade_tower() -> bool:
	if net != null:
		net.battle_request("upgradeTower", [])
		return false
	var ok := Sim.upgradeTower(st, me)
	if ok: acted.emit("tower", 0)
	changed.emit()
	return ok

# ---------- co-op: one action from the host's order (godot/net/coop_session.gd) ----------
const NET_ACTIONS := ["place", "sell", "upgrade", "choosePath", "upgradeMine", "upgradeTower"]

# true when args have the right shape for the action (they may come from another copy of the game)
static func net_args_ok(a: String, args) -> bool:
	if typeof(args) != TYPE_ARRAY: return false
	var isint := func(v): return typeof(v) == TYPE_INT
	match a:
		"place": return args.size() == 4 and typeof(args[0]) == TYPE_STRING and isint.call(args[1]) and isint.call(args[2]) and (typeof(args[3]) == TYPE_BOOL or (isint.call(args[3]) and args[3] >= 0 and args[3] <= 3))
		"sell": return args.size() == 1 and isint.call(args[0])
		"upgrade": return args.size() == 2 and isint.call(args[0]) and (args[1] == null or args[1] in ["A", "B"])
		"choosePath": return args.size() == 2 and isint.call(args[0]) and args[1] in ["A", "B"]
		"upgradeMine", "upgradeTower": return args.is_empty()
	return false

# applies action a of the player on side si; with this player's own side the screen reacts as to a local press
func apply_net(si: int, a: String, args: Array) -> bool:
	if st.is_empty() or not net_args_ok(a, args) or si < 0 or si >= st.sides.size() or si % 2 == 1:
		return false
	var mine := si == me
	var ok := false
	match a:
		"place":
			var nb = Sim.place(st, si, args[0], args[1], args[2], args[3])
			ok = nb != null
			if mine:
				var def = GD.DEF.get(args[0])
				if def != null: _after_place(nb, def)
				return ok
		"sell":
			ok = Sim.sell(st, si, args[0])
			if mine and ok:
				acted.emit("sell", args[0])
				if sel_uid == args[0]: sel_uid = 0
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
			if mine and ok: acted.emit("tower", 0)
	if mine and not ok: acted.emit("refused", 0)
	changed.emit()
	return ok

# the host's word that the round starts (everyone was ready)
func apply_round() -> bool:
	if not is_build(): return false
	return _start_round_now()

# the host refused one of this player's actions (it came too late, or someone else changed the team tower's price)
func net_refused(a: String) -> void:
	hint = "The round had already started." if a == "late" else "That didn't go through: the host's battle had changed."
	acted.emit("refused", 0)
	changed.emit()

# quitting counts as a loss (ui.js: the report still shows, so a quit teaches something)
func quit_battle() -> void:
	if st.is_empty(): return
	st.quit = true
	st.phase = "over"
	st.winner = 1
	_check_phase()

func won() -> bool:
	return not st.is_empty() and st.phase == "over" and st.winner == 0

# ---------- what the build strip says (ui.js renderStrip) ----------
# returns {text: bbcode, mode: "building" | "placing" | "idle", pending, at_pick, cost, sell, can_upgrade, turnable}
func strip() -> Dictionary:
	var s = side()
	var b = building(sel_uid)
	if b != null:
		var uc := Sim.upgradeCost(s, b)
		var pending := Sim.needsPath(b, b.level)
		var at_pick := not pending and Sim.needsPath(b, b.level + 1)
		var t := "[b]%s[/b] %s" % [b.def.name, lv(b.level)] + ((" " + path_chip(b)) if b.path != null else "")
		if pending: t += " [color=%s]Arrived at level %d: pick a path.[/color]" % [GOLD_T, b.level]
		elif at_pick: t += " [color=%s]Level %d picks a path for this battle:[/color]" % [GOLD_T, b.level + 1]
		return {"mode": "building", "text": t, "pending": pending, "at_pick": at_pick, "cost": uc, "can_upgrade": s.gold >= uc,
			"sell": Sim.sellValue(st, b, s), "full_refund": b.placedRound == st.round, "uid": b.uid}
	if sel_card != "":
		var d: Dictionary = GD.DEF[sel_card]
		var room := fits_anywhere(d, rot)
		var turnable: bool = Sim.turns(d) > 1
		var f := foot(d)
		var pr := Sim.cost(s, d)
		var last = s.placed[s.placed.size() - 1] if s.placed.size() else null
		var just: bool = just_placed and last != null and last.uid == just_placed and is_same(last.def, d) and last.placedRound == st.round
		var big := big_room_line(d)
		var t := ""
		if just:
			t = "Placed [b]%s[/b]. " % d.name + ("No room for another." if not room else ("Another costs %s, you have %s." % [Look.coin(pr), Look.coin(s.gold)] if s.gold < pr else "Place another where its ghost glows green.")) + big
		elif not room:
			if turnable and fits_turned(d, rot): t = "[b]%s[/b] doesn't fit this way. Tap Turn to fit it." % d.name
			else: t = "[b]No room for %s[/b]. %d tiles unlock each round, or sell to make space." % [d.name, int(Sim.C("unlockPerRound"))]
		elif s.gold < pr:
			t = "[b]%s[/b] costs %s, you have %s. Upgrade, sell, or start the round to earn more." % [d.name, Look.coin(pr), Look.coin(s.gold)]
		else:
			t = "Place [b]%s[/b] where its ghost glows green." % d.name + big
		return {"mode": "placing", "text": t, "turnable": turnable, "foot": f}
	return {"mode": "idle", "text": "Pick a building to place, or tap one in your base to upgrade or sell it." + big_room_line(null)}

# the hint under the strip (ui.js renderBuild's hint line)
func hint_line() -> String:
	if hint != "": return hint
	var s = side()
	var waiting := []
	for b in s.placed:
		if Sim.needsPath(b, b.level): waiting.append(b.def.name)
	if waiting.size():
		return ", ".join(waiting) + (" wait" if waiting.size() > 1 else " waits") + " for a path pick: tap " + ("one" if waiting.size() > 1 else "it") + "."
	var any := false
	for b in s.placed:
		if b.def.kind == "spawner": any = true
	for u in st.units:
		if u.side == 0 and u.owner == me: any = true
	if not any: return "No spawners yet. Nothing will defend your tower."
	if net != null and is_build(): # co-op (src/ui.js coopReadyLine)
		if not net.battle_is_ready(): return "Press Ready when you're done. The round starts when everyone is ready."
		return net.battle_waiting_line().strip_edges()
	return ""

# a warning to leave room for the biggest building still to place (ui.js bigRoomLine)
func big_room_line(d) -> String:
	var s = side()
	var n := 5
	var big := []
	for b in s.loadout:
		var k: int = Sim.tiles(b).size()
		if k < n or is_same(b, d) or owned(b) > 0: continue
		if k > n: n = k; big.clear()
		big.append(b)
	if big.is_empty(): return ""
	var names := " and ".join(big.map(func(b): return "[b]%s[/b]" % b.name))
	for b in big:
		if fits_turned(b, -1): return " Leave room for %s." % names
	return " No room left for %s. %d tiles unlock each round, or sell to make space." % [names, int(Sim.C("unlockPerRound"))]

# ---------- the gold plaque ----------
func income() -> float:
	return Sim.incomePreview(side(), st.round)

func income_line() -> String:
	var s = side()
	var ot := Sim.overtimePush(st.round)
	var t := ""
	if ot > 0: t += "Overtime: every unit on both sides deals +%d%% damage this round, more each round. " % roundi(ot * 100)
	if s.lastIncome.size():
		var parts := []
		for l in s.lastIncome: parts.append("%s +%s" % [l[0], _n(l[1])])
		t += "Last round: " + ", ".join(parts) + ". "
	t += "Base income rises %s each round." % _n(Sim.C("incomeGrowth"))
	if ot == 0 and st.round + 1 >= int(Sim.C("overtimeFrom")): t += " Overtime starts next round."
	return t

func overtime() -> float:
	return Sim.overtimePush(st.round)

func mine_cost():
	return Sim.mineCost(side())

func tower_cost():
	return Sim.towerCost(tower_side())

func tower_gain() -> Dictionary:
	return Sim.towerGain(tower_side())

# ---------- the details panel (ui.js renderInfo) ----------
func info_def():
	var b = building(sel_uid)
	if b != null: return b.def
	if sel_card != "": return GD.DEF[sel_card]
	return null

# paths: false leaves out the two path boxes (the screen shows them first when a path can be picked)
func info_text(paths := true) -> String:
	var s = side()
	var b = building(sel_uid)
	var def = info_def()
	if def == null: return "[color=%s]Select a building to see its details.[/color]" % MUTE_T
	var h := ""
	h += ("Spent " + Look.coin(b.spent)) if b != null else (Look.coin(Sim.cost(s, def)) + " [color=%s](+%d%% per copy owned)[/color]" % [MUTE_T, roundi(Sim.C("copyStep") * 100)])
	h += "\n"
	var sh := card_text(def)
	if def.get("unit") != null: h += "[b][color=%s]%s[/color][/b]  " % [GOLD_T, CT.unit_lead(def)]
	h += ("[b]%s:[/b] " % sh.a if sh.a != "" else "") + str(sh.d) + "\n"
	if def.get("unit") != null:
		var spec = Sim.effectiveSpec(s, b) if b != null else def.unit
		h += unit_line(spec) + "\n"
		if b != null:
			var again := 0
			for x in Sim.retriggered(s):
				if is_same(x, b): again += 1
			if again: h += "[color=%s]×%d per round (Moonwell)[/color]\n" % [GOLD_T, again + 1]
			var own_words := trait_words(def.unit.get("traits", {}))   # its own ability is on the line above: only what it gained
			var tw := trait_words(spec.get("traits", {})).filter(func(w): return not (w in own_words))
			if tw.size(): h += "Also: " + ", ".join(tw) + "\n"
			var sup = spec.get("sup")
			if sup != null and sup.size():
				var raw := 0.0
				var parts := []
				for x in sup:
					raw += x[1]
					var nb = Sim.byUid(s, x[0])
					parts.append("+%s from %s" % [_pct(1 + x[1]), nb.def.name if nb != null else "?"])
				var tot := Sim.supportTotal(sup)
				h += "Auras: " + ", ".join(parts)
				if sup.size() > 1 or tot < raw: h += " (+%s damage in all%s)" % [_pct(1 + tot), ", the most auras can add" if tot < raw else ""]
				h += "\n"
	if b != null:
		var mk: Array = relic_marks(s).by.get(b.uid, [])
		for id in mk:
			var x := relic(id)
			h += "[color=%s]◆ [b]%s:[/b] %s[/color]\n" % [GOLD_T, x.name, x.short]
	if def.kind == "aura":
		h += support_line(b.level if b != null else 1) + "\n"
		if lonely_aura(b): h += "[color=%s]Touching no spawner, so it does nothing yet.[/color]\n" % MUTE_T
	if b != null:
		var grows: bool = b.path != null and def.paths[b.path].get("grow", false)
		if def.get("unit") != null:
			var nx = Sim.effectiveSpec(s, b, b.level + 1)
			h += "Level %d: %s %d  %s %s%s\n" % [b.level + 1, Look.img("s_hp", 16), roundi(nx.hp), Look.img("s_dmg", 16), _r1(nx.dmg), "  and its path grows" if grows else ""]
		else:
			h += "Level %d: touching spawners deal +%s damage and have +%d%% HP%s.\n" % [b.level + 1, _pct(Sim.supportMult(b.level + 1)), 10 * b.level, "; its path grows" if grows else ""]
	if b != null and b.path != null: h += paths_text(def, b.path)
	elif paths: h += paths_text(def, null)
	return h.strip_edges()

func paths_text(def: Dictionary, picked) -> String:
	if def.get("paths") == null: return ""
	if picked != null: return "[b][color=%s]Path %s, %s:[/color][/b] %s" % [GOLD_T, picked, def.paths[picked].name, def.paths[picked].text]
	return paths_boxes(def)

# the two upgrade paths as two boxes with "or" between them (only one can be picked), for a rich text;
# their letters are the command card's two buttons
func paths_boxes(def: Dictionary) -> String:
	var ps: Array = CT.path_lines(def)
	if ps.size() < 2: return ""
	var pad := Look.px(8)
	var t := "[color=%s]Pick one at level %d[/color]\n[table=3]" % [MUTE_T, int(Sim.C("pathLevel"))]
	for i in 2:
		if i: t += "[cell padding=%d,%d,%d,0][b]or[/b][/cell]" % [pad, pad * 2, pad]
		t += "[cell expand=1 border=#b8913f bg=#00000059 padding=%d,%d,%d,%d][b][color=%s]%s: %s[/color][/b]\n%s[/cell]" % [pad, pad / 2, pad, pad / 2, GOLD_T, ps[i][0], ps[i][1], ps[i][2]]
	return t + "[/table]"

func support_line(L: int) -> String:
	return "Aura: touching spawners deal +%s damage" % _pct(Sim.supportMult(L)) + (" (+%d%% per level)" % roundi(Sim.C("supportStep") * 100) if L == 1 else "") + \
		". Auras on one spawner add up, to at most +%d%%." % roundi(Sim.C("supportCap") * 100)

func unit_line(u: Dictionary) -> String:
	return "%s %d  %s %s/%ss  %s %s  %s %s  %s %s" % [Look.img("s_hp", 18), roundi(u.hp), Look.img("s_dmg", 18), _r1(u.dmg), _n(u.ivl), Look.img("s_range", 18), _n(u.rng), Look.img("s_speed", 18), _r1(u.spd),
		Look.img("k_" + str(u.dt), 18) if u.get("dt") != null else "", Look.img("k_" + str(u.at), 18)]

# the tiles under a building: the card being placed as it is turned now, or a placed one
func cells_of(def: Dictionary, b = null) -> Array:
	if b == null: return CT.cells_of(def, rot)
	if b.get("cells") is Array and not b.cells.is_empty(): return CT.cells_of(b)
	return CT.cells_of(def, b.rot)

func trait_words(t) -> Array:
	var out := []
	if t == null: return out
	for k in t:
		if k == "firstMult": out.append("First attack ×%s damage" % _n(t[k]))
		elif TRAIT.has(k): out.append(TRAIT[k])
	return out

# ---------- rule relics' markers (ui.js relicMarks; Evan, 2026-12-18: "Markers only") ----------
# {by: {uid: [relic ids]}, pennant: {kinds, pct} or null}. Skyhook: melee spawners. Lone Banner: spawners with no
# copies. Lattice: an aura and a building touching only on a diagonal corner.
func relic_marks(s) -> Dictionary:
	var r: Dictionary = s.rules if s.rules is Dictionary else {}
	var by := {}
	var add := func(b, id: String) -> void:
		if not by.has(b.uid): by[b.uid] = []
		if not by[b.uid].has(id): by[b.uid].append(id)
	for b in s.placed:
		var sp: bool = b.def.kind == "spawner"
		if r.get("skyhook") and sp and b.def.get("unit") != null and b.def.unit.kind == "melee": add.call(b, "r_skyhook")
		if r.get("lone") and sp and owned_in(s, b.def) == 1: add.call(b, "r_lone")
		if r.get("lattice") and b.def.kind == "aura":
			var ns := Sim.neighbors(s, b)
			for n in Sim.auraTouch(s, b):
				if not ns.has(n): add.call(b, "r_lattice"); add.call(n, "r_lattice")
	var pen = null
	if r.get("pennant"):
		var k := Sim.pennantKinds(s)
		pen = {"kinds": k, "pct": roundi(Sim.C("pennantStep") * 100 * k)}
	return {"by": by, "pennant": pen}

func owned_in(s, def: Dictionary) -> int:
	var n := 0
	for b in s.placed:
		if is_same(b.def, def): n += 1
	return n

static func relic(id: String) -> Dictionary:
	for x in GD.RUN.get("RELICS", []):
		if x.id == id: return x
	return {"name": id, "short": ""}

# ---------- bonuses (ui.js bonusLines) ----------
func bonus_lines(s) -> Array:
	var out := []
	var tags: Array = s.counts.keys()
	tags.sort_custom(func(a, b): return s.counts[a] > s.counts[b])
	for tag in tags:
		var c: int = s.counts[tag]
		var lvl: int = s.levels.get(tag, 0)
		var i: Array = GD.BONUS_INFO.get(tag, [tag, "", ""])
		out.append({"name": i[0], "tag": tag, "count": c, "level": lvl,
			"text": (cap(str(i[1])) if lvl == 0 else cap(str(i[1])) + " (%s)" % ("whole army" if lvl >= 4 else tag + " only")) + "." + (" " + str(i[2]) + "." if lvl >= 6 else "")})
	return out

# ---------- the enemy (ui.js renderSeen and scoutLines, plus the scouting report's factions and elements) ----------
func seen_lines() -> Array:
	var log: Dictionary = foe().spawnLog if foe().spawnLog is Dictionary else {}
	var alive := {}
	for u in st.units:
		if u.side == 1 and (players() == 1 or u.owner == me + 1):
			if not alive.has(u.name): alive[u.name] = {"n": 0, "kind": u.kind, "dt": u.dt, "at": u.at}
			alive[u.name].n += 1
	var names := []
	for k in log: if not names.has(k): names.append(k)
	for k in alive: if not names.has(k): names.append(k)
	var out := []
	for k in names:
		var i = log.get(k, alive.get(k))
		out.append({"name": k, "kind": cap(str(i.kind)), "last": int(log[k].n) if log.has(k) else 0, "lane": int(alive[k].n) if alive.has(k) else 0,
			"hint": counter_hint(i.dt, i.at), "dt": i.dt, "at": i.at})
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
	return {"name": e.get("name", "Enemy"), "factions": e.get("factions", []), "elements": e.get("elements", []), "kinds": (e.get("pool", []) as Array).size(),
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
	return str(at) + " armor: " + ", ".join(parts)

func counter_hint(dt, at) -> String:
	return (dmg_hint(dt) + " · " if dt != null else "") + arm_hint(at)

# ---------- units (ui.js renderUnit) ----------
func _unit(id: int):
	for u in st.units:
		if u.id == id and not u.dead: return u
	return null

func select_unit(id: int) -> void:
	sel_unit = id
	changed.emit()

# the controller's X: the next unit on the lane toward the enemy tower, starting where the armies meet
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
	return sel_unit

func unit_info() -> Dictionary:
	if sel_unit < 0: return {}
	var u = _unit(sel_unit)
	if u == null: return {"dead": true}
	var src = null
	if u.side == 0 and u.src and u.owner < st.sides.size(): src = Sim.byUid(st.sides[u.owner], u.src)
	var whose := "Ally" if u.side == 0 else "Enemy"
	if players() > 1 and u.side == 0: whose = "Yours" if u.owner == me else "Ally"
	var t := "%s %d/%d" % [Look.img("s_hp", 18), clampi(ceili(u.hp), 0, roundi(u.maxHp)), roundi(u.maxHp)]
	if u.shield > 0: t += " (+%d shield)" % ceili(u.shield)
	t += "  %s %s/%ss  %s %s  %s %s" % [Look.img("s_dmg", 18), _r1(u.dmg * (1 + u.growth)), _n(u.ivl), Look.img("s_range", 18), _n(u.rng), Look.img("s_speed", 18), _r1(u.spd)]
	return {"name": u.name, "whose": whose, "side": u.side, "kills": u.kills, "kind": cap(str(u.kind)), "dt": u.dt, "at": u.at,
		"line": "%s damage · %s armor" % [str(u.dt), u.at], "stats": t, "hint": counter_hint(u.dt, u.at),
		"abilities": ", ".join(trait_words(u.traits)), "from": ("From %s, Lv %d" % [src.def.name, src.level]) if src != null else "", "hp": u.hp / maxf(1.0, u.maxHp),
		"ref": u, "statuses": statuses(u)}

# the statuses abilities left on a unit, for the console (docs/unit-abilities.md "Status on units"): name, seconds left
# (0 for a lasting one), colour and what it means
func statuses(u) -> Array:
	var out := []
	for x in Hud.STATUS:
		var t := float(u.get(x[0]))
		if t > 0: out.append({"name": x[1], "t": t, "col": x[2], "text": x[3]})
	if u.shield > 0: out.append({"name": "Shield %d" % ceili(u.shield), "t": 0.0, "col": "#C9C2B0", "text": "Absorbs damage before its health."})
	if u.growth > 0.05: out.append({"name": "Bloodlust +%d%%" % roundi(u.growth * 100), "t": 0.0, "col": "#ff6a4a", "text": "Deals more damage with each hit."})
	if u.ramp > 0 and truthy_trait(u, "ramp"): out.append({"name": "Tempest %d" % mini(int(u.ramp), 99), "t": 0.0, "col": "#D9C8FF", "text": "Builds up with each attack."})
	if truthy_trait(u, "spears") and u.spearOn: out.append({"name": "Spears set", "t": 0.0, "col": "#f4ead2", "text": "Its next hit knocks the target back."})
	return out

static func truthy_trait(u, k: String) -> bool:
	return u.traits is Dictionary and Sim.truthy(u.traits.get(k))

# ---------- the report (ui.js report) ----------
func report() -> Dictionary:
	var p = side(); var e = foe()
	var T0 = st.sides[0]; var T1 = st.sides[1]
	var w := won()
	var title := "Victory" if w else ("You quit: counts as a loss" if st.get("quit", false) else "Defeat")
	var rows := []
	var mine_b: Array = p.placed.duplicate()
	mine_b.sort_custom(func(a, b): return a.dmgDone > b.dmgDone)
	for b in mine_b: rows.append(_credit_row(b))
	var erows := []
	var foe_b: Array = e.placed.duplicate()
	foe_b.sort_custom(func(a, b): return a.dmgDone > b.dmgDone)
	for b in foe_b: erows.append(_credit_row(b))
	var loadout := []
	for d in e.loadout: loadout.append(d.name)
	# what beat you: the enemy buildings that dealt the most, and the damage type that hurt most
	var beat := ""
	if not w and not st.get("quit", false) and erows.size():
		var top: Array = erows.slice(0, mini(2, erows.size())).map(func(r): return r.name)
		var worst := ""; var wv := -1.0
		for t in DMG:
			if float(p.taken.get(t, 0.0)) > wv: wv = float(p.taken.get(t, 0.0)); worst = t
		beat = "Most of the damage came from %s, mostly %s damage." % [" and ".join(top), worst]
		var ah := ""
		for a in ARM:
			if float(GD.TYPE_TABLE[worst][a]) < 1: ah = a
		if ah != "": beat += " %s armor resists it." % ah
	return {"won": w, "title": title, "quit": st.get("quit", false), "round": st.round,
		"you": [maxf(0, T0.towerHp), T0.towerMaxHp], "enemy": [maxf(0, T1.towerHp), T1.towerMaxHp],
		"rows": rows, "erows": erows, "dealt": p.dealt, "taken": p.taken,
		"enemy_title": ("Echo base revealed: " + st.echo.name) if st.echo != null else ("The enemy base you faced" if players() > 1 else "Enemy base revealed"),
		"enemy_line": "Gold mine Lv %d · Tower Lv %d · Loadout: %s" % [e.mine, T1.towerLvl, ", ".join(loadout)],
		"enemy_bonus": bonus_lines(e), "beat": beat}

func _credit_row(b) -> Dictionary:
	return {"name": b.def.name, "level": b.level, "path": b.path, "path_name": b.def.paths[b.path].name if b.path != null else "",
		"dmg": b.dmgDone, "kills": b.kills, "aura": b.def.kind == "aura", "sup": b.supDone, "def": b.def}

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
	return _n(roundf(x * 10) / 10)

static func _n(x) -> String:
	var f := float(x)
	return str(int(f)) if is_equal_approx(f, roundf(f)) else str(snappedf(f, 0.01))

static func fmt(n: float) -> String:
	var s := str(roundi(n))
	var out := ""
	var neg := s.begins_with("-")
	if neg: s = s.substr(1)
	while s.length() > 3:
		out = "," + s.right(3) + out
		s = s.left(s.length() - 3)
	return ("-" if neg else "") + s + out
