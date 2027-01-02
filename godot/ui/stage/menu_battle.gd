# The battle behind the main menu (Evan, 2026-12-23: "use the real game engine to render it so any updates get reflected
# there automatically"): a real battle on the real battlefield. Nothing in it is made for the menu: the stop comes off a
# fresh run's map, your buildings are drawn and rolled as rewards are, the rules are Sim's, both bases are built by the
# enemy's own brain, and the battle view and the base board draw it. So a new unit, building, tower, scenery or effect is
# here as soon as it is in the game. When a tower falls, the picture fades into another battle.
# It costs what a battle costs to load, so the splash loads it piece by piece (muster.gd).
# It keeps to itself: no sounds (nobody listens to the view's signals), no HUD, and the run it makes up is never saved.
extends Node3D

const GD := preload("res://godot/sim/game_data.gd")
const Sim := preload("res://godot/sim/sim.gd")
const EnemyAi := preload("res://godot/sim/enemy_ai.gd")
const Run := preload("res://godot/run/run.gd")
const L := preload("res://godot/battle/battle_lane.gd")
const Ctl := preload("res://godot/battle_ui/battle_controller.gd")
const Board := preload("res://godot/battle_ui/base_board.gd")
const BM := preload("res://godot/battle_ui/building_models.gd")
const ViewScene := preload("res://godot/battle/battle_view.tscn")

# a battle worth watching: both sides start with room and gold for an army and with tougher towers, and whoever is losing
# gets gold for the next round, so the fight sways instead of ending in a rout
const WAR_CHEST := 30000.0
const TOWER_LIFE := 4000.0
const RELIEF := 12000.0
const HEAD_S := 26.0       # seconds of the battle already fought when it comes into view
const STAY_S := 5.0        # how long the fallen tower stays in view
const FADE_S := 0.9

# The camera of the first menu, which he likes: from 30 degrees up it sways 6 degrees either way round a point beside the
# lane, your tower at the bottom and the enemy's at the top right. That lane was turned 0.62 rad; here it runs along x.
const VIEW := {"t": Vector3(-12, 1.5, -9), "dist": 45.0, "el": 30.0, "az": -59.5, "sway": 6.0, "fitw": 1.3}

var ctl := Ctl.new()
var view
var board
var in_steps := false      # behind the splash: load a piece a frame (loaded() says how far it is)
var _steps: Array = []     # what is still to do before the battle shows, or before the next one can
var _todo := 1
var _next := {}           # the next battle
var _ground := 0           # the seed the scenery grew from: the same field for every battle of this sitting
var _stop := -1            # and which landmark it has
var _over := 0.0
var _shade: ColorRect

func _ready() -> void:
	_steps = [_make_view, _make_board, _plan, _begin]
	_todo = _steps.size()
	if not in_steps: _finish()

func loaded() -> float:
	return 1.0 if view != null and not ctl.st.is_empty() else 1.0 - _steps.size() / float(_todo)

func _finish() -> void:
	while _steps.size(): _steps.pop_front().call()

func _make_view() -> void:
	view = ViewScene.instantiate(); view.name = "BattleView"; add_child(view)
	view.auto_draw = false
	view.get_node("Overlay").visible = false        # life bars and the battle's own vignette
	for f in ["set_process", "set_process_input", "set_process_unhandled_input"]: view.camera.call(f, false)
	view.camera.current = false                     # the stage's camera looks on
	view.set_base_box(Board.world_box())
	var cl := CanvasLayer.new(); add_child(cl)
	_shade = ColorRect.new(); _shade.color = Color(0.06, 0.04, 0.03, 0.0)
	_shade.set_anchors_preset(Control.PRESET_FULL_RECT); _shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	cl.add_child(_shade)

func _make_board() -> void:
	board = Board.new(); board.name = "Base"; board.ctl = ctl
	view.add_child(board)
	board.position = Board.world_pos()
	ctl.phase_changed.connect(func(_from, to): if to == "build": _fight_on())
	var gs := get_node_or_null("/root/GameSettings")
	if gs == null: return
	gs.changed.connect(func(sec): if sec == "access": _access(gs))
	_access(gs)

func _access(gs) -> void:
	ctl.access_speed = gs.battle_speed()
	board.calm = gs.calm()
	view.set_access(gs.calm(), gs.access.colors == "safe")
	board.clear_models(); board.quiet = true; board.sync(); board.quiet = false

func _process(dt: float) -> void:
	if ctl.st.is_empty():
		if is_visible_in_tree(): _finish()
		else: _steps.pop_front().call()
	if not is_visible_in_tree(): return      # the splash is still up
	dt = minf(dt, 0.1)
	ctl.advance(dt / Ctl.speed)              # the speed the player picked is for their own battles
	view.alpha = ctl.alpha
	view.draw(dt)
	if ctl.st.phase != "over": return
	if _over == 0.0: _steps = [_plan]
	var was := _over
	_over += dt
	if _steps.size() and int(_over * 6) > int(was * 6): _steps.pop_front().call()      # the next battle's models, a few at a time
	_shade.color.a = clampf((_over - STAY_S) / FADE_S, 0.0, 1.0)
	if _over > STAY_S + FADE_S + 0.1:
		_finish()
		_begin()
		create_tween().tween_property(_shade, "color:a", 0.0, FADE_S)

# picks the next battle, and puts loading its buildings and units (one kind a step) in front of the other steps
func _plan() -> void:
	if BM._cache.size() > 250: BM._cache.clear()       # left on for hours, it would keep a mesh for every level and path
	BM.Ink.trim()
	_next = _pick()
	if _ground == 0:
		_ground = _next.enemy.seed; _stop = _next.enemy.ground
	_next.enemy.seed = _ground; _next.enemy.ground = _stop
	var load_all: Array = _next.playerIds.map(func(id): return _load.bind(id, true)) + _next.enemy.pool.map(func(id): return _load.bind(id, false))
	_todo += load_all.size()
	_steps = load_all + _steps

func _load(id: String, mine: bool) -> void:
	var def: Dictionary = GD.DEF[id]
	if mine: BM.prefetch([def])
	view.units.prefetch({"sides": [{"placed": [], "loadout": [def]}]})

func _begin() -> void:
	_over = 0.0
	ctl.start(_next)
	ctl.st.sides[0].foe = {"opening": []}
	view.show_battle(ctl.st)
	board.on_land(view.field)
	board.clear_models()
	_fight_on()
	for i in int(HEAD_S / L.DT):
		if ctl.st.phase == "combat": ctl.advance(L.DT / Ctl.speed / ctl.access_speed)
	# as good as decided already: another one
	if ctl.st.sides.any(func(x): return x.towerHp < x.towerMaxHp * 0.5):
		_steps = [_plan]
		_finish()
		_begin()

# one battle off a made-up run: an enemy from act two of its map (bigger armies), without the twist of its stop (a thick
# fog would hide the field), against what another of them brings, rolled as your buildings are
func _pick() -> Dictionary:
	var run := Run.newRun(randi())
	var fights := []
	for row in run.map.floors.slice(run.map.floors.size() / 2):
		fights += row.filter(Run.isFight)
	fights.shuffle()
	var stop: Dictionary = fights[0]
	var foe: Dictionary = stop.enemy.adv
	foe.peak = null
	run.pool = []
	for id in Sim.enemyDeck(fights[1].enemy.pool):
		var b: Dictionary = Run.BASE(Sim.base_id(GD.DEF[id]))
		run.pool.append({"key": "k%d" % run.pool.size(), "id": b.id, "head": int(foe.startLevel) - 1, "faction": b.faction, "element": b.element, "roll": Run.rollFor(run)})
	run.tower.merge({"hp": foe.towerHp, "dmg": foe.towerDmg}, true)
	run.phase = "loadout"
	run.at = stop.id
	var s: Dictionary = Run.battleSetup(run, run.pool.map(func(e): return e.key))
	s.opts.twists = []
	for k in ["player", "enemy"]:
		var o: Dictionary = s.opts[k]
		o.gold = WAR_CHEST
		o.towerHp += TOWER_LIFE
		o.erase("land")   # both the whole base, which there is nobody to add land to
	return s

# your base gets its buildings, and the next round starts at once
func _fight_on() -> void:
	_build()
	board.sync()
	ctl.start_round()
	board.hop_spawners()

# the enemy's brain builds your base: it only knows the second side, so the two sides, and what each has seen of the
# other, change places while it thinks. In the first round it only sets out its opening, so the war chest is spent as in
# the second
func _build() -> void:
	var st: Dictionary = ctl.st
	var first: bool = st.round == 1
	if first: st.round = 2
	else: st.sides[0 if Sim.armyValue(st, 0) < Sim.armyValue(st, 1) else 1].gold += RELIEF
	EnemyAi.aiBuild(st)
	_swap(st)
	EnemyAi.aiBuildOne(st, 1)
	_swap(st)
	if first: st.round = 1

static func _swap(st: Dictionary) -> void:
	st.sides.reverse()
	var h = st.history; st.history = st.history1; st.history1 = h
