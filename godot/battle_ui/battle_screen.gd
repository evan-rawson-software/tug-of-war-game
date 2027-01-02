# The battle screen: the 3D battlefield (godot/battle) with your base board behind your tower, the HUD over it, the
# battle report at the end. It drives the battle at a fixed 20 ticks a second (battle_controller.gd) and the view
# interpolates between ticks.
#
# Contract with the run screens:
#   start(setup, opts)  setup = {playerIds, enemy, opts} as Run.battleSetup returns it; opts.record = {} to record the
#                       player's actions for Echoes (passed to the battle as its record option).
#   finished(won, record)  after the player leaves the report. Quit (with a confirm) counts as a loss. record.summary
#                       holds the battle's numbers for Run history (godot/ui/core/chronicle.gd battle_summary fields).
#   opts.music          "battle" (default) or "boss": the music while it fights; "victory" or "defeat" at the end.
#   shell               the run screens' router (godot/ui/main.gd), set before start: then Quit and Escape open its
#                       pause menu (one pause and quit flow), its Guide points at this screen's anchors (guide_screen
#                       says which chapter: build, combat, report), and the battle waits while its menus are open.
# Sounds (GameAudio): presses, placing, upgrades, the gold mine and tower, the horn that starts a round, each unit's
# attack by what it holds, abilities, deaths and the towers (sound_map.gd says which sound is whose), and the horns at
# the end. Steam rich presence: "Battle" with the round.
#
# Run it on its own and it plays a sample battle (battle_controller.gd sample_setup), with Rematch and New battle on
# the report:   godot --path . res://godot/battle_ui/battle_screen.tscn
# Pictures:     godot --path . --rendering-driver opengl3 res://godot/battle_ui/battle_screen.tscn -- --shots <dir> [--size WxH]
#
# Placing, the RTS way: pick a card and its ghost (base_board.gd) follows the pointer over your base; click places it
# where the ghost stands and ends placing, Shift+click places and keeps placing; right click, Escape or B cancels; R,
# Y or the Turn button turns it. Touch: a tap puts the ghost there, a second tap on the same spot or the Place button
# under it builds. Controller: the board's tile cursor moves the ghost and A places (LB/RB brings the last card back).
# Mouse and touch otherwise: tap a building to select it (it lights up under the mouse; again on the same spot takes the
# one behind it); drag to pan, right drag or two fingers twisting to turn the view, wheel or pinch to zoom. The keys are in keys.gd, the camera's in battle_camera.gd: WASD,
# the arrow keys and the screen's edge pan, [ and ] turn the view, H looks at your base, Space at the fight, Home resets the view. By keyboard
# alone: Shift+arrows move the board's tile cursor, Enter places, Tab goes to the HUD. Controller: docs/controls.md.
# Units: a click or a tap takes the unit seen there, in a fight and in the build phase, where whatever is in front goes first,
# unit or building; X (Y on a controller while building) steps through them and the view goes to one that is out of it.
# Settings: set_access(o) applies the Accessibility options (calm effects, battle speed, text size, bars, colours).
extends Node

signal finished(won: bool, record: Dictionary)
signal guide_screen(name: String)    # the Guide's chapter for what shows now: build, combat or report

const Ctl := preload("res://godot/battle_ui/battle_controller.gd")
const Board := preload("res://godot/battle_ui/base_board.gd")
const Hud := preload("res://godot/battle_ui/battle_hud.gd")
const Report := preload("res://godot/battle_ui/battle_report.gd")
const Shots := preload("res://godot/battle_ui/model_shots.gd")
const UI := preload("res://godot/battle_ui/ui_skin.gd")
const Keys := preload("res://godot/battle_ui/keys.gd")
const BM := preload("res://godot/battle_ui/building_models.gd")
const ViewScene := preload("res://godot/battle/battle_view.tscn")
const L := preload("res://godot/battle/battle_lane.gd")
const Sim := preload("res://godot/sim/sim.gd")
const GD := preload("res://godot/sim/game_data.gd")
const Heroes := preload("res://godot/ui/core/heroes.gd")
const Chronicle := preload("res://godot/ui/core/chronicle.gd")
const REPORT_DELAY := 1.8
const LORD_DELAY := 3.4           # the last boss takes longer to fall
const SAME_SPOT := 8.0            # clicks this close together (pixels at 1080p) are on the same spot
const Sounds := preload("res://godot/ui/core/sound_map.gd")

var ctl
var view
var board
var hud
var shots
var report: Control
var standalone := false
var _over_t := -1.0
var _press := Vector2.INF
var _rpress := Vector2.INF        # where the right button went down (a drag turns the camera, a click cancels)
var _double := false              # that press was the second of a double click
var _mouse := Vector2.INF         # where the mouse is over the field
var _pointed := Vector2.INF       # what the mouse last set the board's pointer to
var _picked_at := Vector2.INF     # where the last click picked a building (again there: the one behind it)
var _picked_from := Transform3D() # and from where the camera saw it
var _touch := false               # the last pointer input was a touch
var _touch_ghost := false         # a touch has put the placing ghost down (a second tap or Place builds it)
var _seed := 7
var _fit_x := 0.0        # where the free part of the screen began when the build view was fitted to it
var _frame_wait := -1.0   # the build view frames your base in the free part of the screen once its glide ends
var shell = null          # the run screens' router, when the battle is part of a run
var _music := "battle"

func _ready() -> void:
	ctl = Ctl.new()
	ctl.changed.connect(_on_changed)
	ctl.phase_changed.connect(_on_phase)
	ctl.acted.connect(_on_acted)
	ctl.unit_stepped.connect(_on_stepped)
	view = ViewScene.instantiate()
	view.name = "BattleView"
	add_child(view)
	view.show_paused = false
	view.show_banner = false
	view.bounty.on = true
	board = Board.new(); board.name = "Base"; board.ctl = ctl
	view.add_child(board)
	board.position = Board.world_pos()
	_clear_mates()
	view.set_base_box(Board.world_box())
	view.units.attacked.connect(_on_attack)
	view.fx.landed.connect(_on_landed)
	view.units.fell.connect(func(at): _sound_at("fall", at))
	view.units.arrived.connect(func(how, at): if Sounds.ARRIVAL.has(how): _sound_at(Sounds.ARRIVAL[how][0], at, Sounds.ARRIVAL[how][1]))
	view.units.home_of = func(u): return boards[u.owner >> 1].door(u.src) if u.side == 0 and u.owner >> 1 < boards.size() else null
	view.fx.heard.connect(_on_heard)
	view.fx.levelled.connect(_on_levelled)
	view.fx.ability_used.connect(func(id): hud.unit_ability(id))
	shots = Shots.new(); shots.name = "ModelShots"; shots.units = view.units; add_child(shots)
	hud = Hud.new(); hud.name = "BattleHUD"; hud.ctl = ctl; hud.shots = shots; hud.view = view; hud.board = board
	if shell != null: hud.quit_label = "Menu"
	var gs := get_node_or_null("/root/GameSettings")
	if gs:   # which prompts to show, from the first frame on
		hud.pad_mode = gs.pad_mode
		gs.input_mode_changed.connect(func(p): hud.pad_mode = p; if not ctl.st.is_empty(): hud.refresh())
	add_child(hud)
	hud.quit_confirmed.connect(_on_quit)
	get_viewport().size_changed.connect(func(): _fit_build_view.call_deferred(); _frame_wait = 0.0)
	hud.start_round_pressed.connect(func(): ctl.start_round())
	hud.place_pressed.connect(func(): _place_ghost(false))
	hud.usual_view_pressed.connect(_usual_view)
	hud.bonus_struck.connect(_on_bonus)
	hud.base_pressed.connect(func(p): visit(p if p != ctl.at else -1))
	hud.deck_pressed.connect(show_deck)
	# Settings > Debug switched the art set: the board and the towers remake themselves; the cards' pictures here
	if gs and gs.has_signal("changed"): gs.changed.connect(func(sec): if sec == "debug": hud.refresh_pictures())
	hud.quit_router = _ask_quit
	# a controller's A on a card goes straight onto the board's tiles (docs/controls.md)
	hud.card_pressed.connect(func(_id): if hud.pad_mode and ctl.sel_card != "": _to_board())
	_maybe_standalone.call_deferred()

# run on its own (the scene opened directly): a sample battle, unless the run screens start one first
func _maybe_standalone() -> void:
	await get_tree().process_frame
	if not ctl.st.is_empty() or get_tree().current_scene != self: return
	standalone = true
	var args := OS.get_cmdline_user_args()
	var i := args.find("--seed")
	if i >= 0 and i + 1 < args.size(): _seed = int(args[i + 1])
	var setup: Dictionary = Ctl.sample_setup(_seed)
	setup["standalone"] = true
	start(setup, {"record": {}})
	i = args.find("--shots")
	if i >= 0 and i + 1 < args.size():
		get_tree().create_timer(600.0).timeout.connect(func(): print("shots: out of time"); get_tree().quit(1))
		var shooter = load("res://godot/battle_ui/tools/screen_shots.gd").new()
		add_child(shooter)
		await shooter.run(self, args[i + 1], args)
		get_tree().quit()

# ---------- the contract ----------
func start(setup: Dictionary, opts: Dictionary = {}) -> void:
	opts = opts.duplicate()
	_music = str(opts.get("music", "battle"))
	opts.erase("music")
	var state: Dictionary = opts.get("state", {})   # a battle that is under way (a player who comes back into it)
	opts.erase("state")
	if report: report.queue_free(); report = null
	hud.hide_banner(); hud.close_quit(); hud.set_top_visible(true)
	_over_t = -1.0
	_gate_shown = false
	_clear_mates()      # the last team's
	ctl.start(setup, opts)
	if not state.is_empty():
		ctl.adopt(state)
		_gate_shown = ctl.st.get("lord") != null   # he came out while this player was away
	var building: bool = ctl.is_build()
	# the Warband building files the bases will show, loaded now rather than at the first placement
	var defs := []
	for sd in ctl.st.sides:
		defs.append_array(sd.loadout)
		for b in Sim.owned(sd): defs.append(b.def)
	BM.Ink.trim()   # before this battle's looks are made: an evening of battles would keep every look it ever showed
	BM.prefetch(defs)
	view.bounty.me = ctl.me
	_lay_bases()
	view.show_battle(ctl.st)
	view.units.selected = -1
	for b in boards: b.on_land(view.field); b.start_over()
	hud.start_battle()
	_fit_build_view()
	view.camera.set_build_view(building, true)
	view.camera.reset_view()
	view.camera.snap()
	_frame_wait = 0.0 if building else -1.0
	hud.set_phase_visuals(building)
	_banner_lets_clicks()
	var tw: Array = ctl.twists() + ctl.boss_rules()
	if not state.is_empty(): hud.show_banner("Round %d" % ctl.st.round, "Build phase" if building else "Fight!")
	elif tw.is_empty(): hud.show_banner("Round 1", "Build phase: place your buildings")
	else: hud.show_banner(" and ".join(tw.map(func(t): return t.name)), "\n".join(tw.map(func(t): return ctl.cap(t.text))), Color(P_GOLD()), 0, 4.0)
	_audio("music", _music)
	_status()
	_guide.call_deferred("build" if building else "combat")

func _on_quit() -> void:
	ctl.quit_battle()

# the shell's pause menu said Quit battle (it asked first): the battle ends as a quit, a loss; the report follows
func quit_from_shell() -> void:
	if ctl.st.is_empty() or ctl.st.phase == "over": return
	hud.close_quit()
	ctl.quit_battle()

# the shell holds the battle while its pause menu, Settings or another of its overlays is open
func _held() -> bool:
	return shell != null and is_instance_valid(shell) and shell.holds_battle()

# Quit, Escape or B with nothing to cancel: in a run that is the shell's pause menu; alone, the screen's own confirm
func _ask_quit() -> void:
	if shell != null and is_instance_valid(shell):
		hud.close_quit()
		shell.open_pause()
	else:
		hud.open_quit()

func _guide(name: String) -> void:
	guide_screen.emit(name)

func _status() -> void:
	var ss := get_node_or_null("/root/SteamService")
	if ss and not ctl.st.is_empty(): ss.show_status("Battle", {"round": ctl.st.round})

func _audio(what: String, arg = "", pan := 0.0, vol := 1.0, from := 0.0) -> void:
	var a := get_node_or_null("/root/GameAudio")
	if a == null: return
	match what:
		"music": a.music(arg)
		"ui": a.ui(arg)
		"play": a.play(arg, pan, vol, from)
		"ending": a.ending(arg, ctl.st.get("quit", false) or ctl.st.timeUp)

# where a point of the field sits on screen decides its sound's pan and how loud it is
func _place(p: Vector3) -> Vector2:
	var cam: Camera3D = view.camera
	if cam == null or cam.is_position_behind(p): return Vector2(0, 0.35)
	var sp := cam.unproject_position(p)
	var vs := get_viewport().get_visible_rect().size
	var nx := sp.x / maxf(1.0, vs.x) * 2.0 - 1.0
	var ny := sp.y / maxf(1.0, vs.y) * 2.0 - 1.0
	var off := absf(nx) > 1.05 or absf(ny) > 1.05
	return Vector2(nx * 0.75, 0.35 if off else 1.0)

func _sound_at(name: String, at: Vector3, vol := 1.0, from := 0.0) -> void:
	if ctl.st.is_empty() or ctl.st.phase != "combat": return
	var pv := _place(at)
	_audio("play", name, pv.x, pv.y * vol, from)

func _on_heard(kind: String, at: Vector3) -> void:
	var s = Sounds.ABILITY.get(kind, Sounds.EFFECT.get(kind))
	if s != null: _sound_at(s[0], at, s[1], s[2] if s.size() > 2 else 0.0)
	elif kind == "tower_hit": _sound_at(kind, at)

# a hero of your team levelled up: over him his new level and what it taught him, and his building grows with it
func _on_levelled(id: int, at: Vector3) -> void:
	for b in boards: b.sync()
	var r = view.units.recs.get(id)
	if r == null or r.side != 0 or ctl.st.phase != "combat": return
	var learns: Dictionary = Heroes.at(ctl.def_of_unit(r.u.name), r.u.level)
	view.overlay.say(id, ["Level %d" % r.u.level] + ([learns.name] if learns.size() else []), at)

func _on_attack(type: String, element, from: Vector3, to: Vector3, name: String) -> void:
	if ctl.st.is_empty() or ctl.st.phase != "combat": return
	_sound_at(Sounds.attack(type, element, name), from)

func _on_landed(type: String, at: Vector3) -> void:
	if ctl.st.is_empty() or ctl.st.phase != "combat" or not Sounds.LANDING.has(type): return
	_sound_at(Sounds.LANDING[type][0], at, Sounds.LANDING[type][1])

# a big bonus went off (bonus_signs.gd): the buildings behind it glow, a teammate's fainter. Only yours is heard, and only what doesn't go off all the time
func _on_bonus(x: Dictionary) -> void:
	if not x.foe: boards[x.side / 2].strike(x.uids, x.col, 1.0 if x.mine else 0.5)
	if x.mine and not x.sum: _audio("play", "bless", 0.0, 0.45)

# the numbers Run history keeps for this battle (godot/ui/core/chronicle.gd battle_summary): rounds, kills, damage, tower life left, tower upgrades, overtime, best building, per building
func summary() -> Dictionary:
	var st: Dictionary = ctl.st
	var p = ctl.side()
	var b := {"rounds": int(st.round), "overtime": int(st.round) >= int(Sim.C("overtimeFrom")),
		"tower_life_left": roundi(100.0 * maxf(0.0, float(ctl.tower_side().towerHp)) / maxf(1.0, float(ctl.tower_side().towerMaxHp))),
		"tower_upgrades": int(ctl.side().towerLvl), "kills": 0, "damage": 0, "best_building": "", "per_building": {}}
	var dealt := 0.0
	for k in p.dealt: dealt += float(p.dealt[k])
	b.damage = roundi(dealt)
	var top := ""; var top_d := -1
	for pl in Sim.owned(p) + p.sold:
		var id := Chronicle.base_of(pl.def.get("base", pl.def.id))
		if not b.per_building.has(id): b.per_building[id] = {"kills": 0, "damage": 0, "best_level": 0}
		var r: Dictionary = b.per_building[id]
		r.kills += int(pl.kills); r.damage += roundi(float(pl.dmgDone)); r.best_level = maxi(int(r.best_level), maxi(1, int(pl.level)))
		b.kills += int(pl.kills)
		if r.damage > top_d: top_d = r.damage; top = id
	b.best_building = top if top_d > 0 else ""
	b.merge(Chronicle.facts(st, ctl.me))
	return b

func _leave(action: String) -> void:
	var won: bool = ctl.won()
	var rec = ctl.record if ctl.record != null else {}
	if typeof(rec) == TYPE_DICTIONARY and not standalone: rec["summary"] = summary()
	if standalone and action == "rematch":
		var s: Dictionary = ctl.setup
		start(s, {"record": {}})
		return
	if standalone and action == "new":
		_seed += 1
		var s := Ctl.sample_setup(_seed); s["standalone"] = true
		start(s, {"record": {}})
		return
	finished.emit(won, rec)

# ---------- every frame ----------
func _process(dt: float) -> void:
	if ctl.st.is_empty(): return
	if report == null and hud.dialog == null and not _held():
		ctl.advance(dt)
	elif ctl.st.phase == "combat":
		ctl.alpha = clampf(ctl.acc / Sim.C("dt"), 0, 1)
	view.alpha = ctl.alpha
	view.units.selected = ctl.sel_unit
	_show_aims()
	if view.camera.moved: _frame_wait = -1.0
	if ctl.is_build() and hud.free_rect().position.x != _fit_x: _make_room()
	if ctl.at >= 0 and [view.camera.pan, view.camera.zoom] != _went: ctl.at = -1; hud.refresh()
	if _frame_wait >= 0.0 and ctl.is_build() and is_equal_approx(view.camera.build_k, 1.0) and absf(view.camera._zoom / view.camera.zoom - 1.0) < 0.02:   # and its zoom, after Home
		_frame_base()
	_watch_giant()
	hud.frame(dt)
	_camera_keys()
	_place_button()
	_hover_building()
	if ctl.st.phase == "over" and report == null:
		_over_t += dt
		if _over_t >= (LORD_DELAY if ctl.won() and ctl.st.get("lord") != null else REPORT_DELAY): _open_report()

# the build framing: the camera frames a box round your base as much bigger as the HUD leaves the screen smaller,
# then slides so the base sits in the middle of the free part (the player can still pan and zoom after)
func _fit_build_view() -> void:
	var vs := get_viewport().get_visible_rect().size
	var fr: Rect2 = hud.free_rect(); _fit_x = fr.position.x
	# the camera already keeps the base above the console (its inset): only a narrow free width widens the box
	var f := clampf(vs.x / fr.size.x, 1.0, 2.6)
	var b := _bases_box()
	var c := b.get_center()
	var by := Vector2.ONE * f
	if ctl.players() > 2: by = Vector2(1.0, 0.48 * vs.x / _row_room().y)
	view.camera.set_base_box(Rect2(c - b.size * by / 2.0, b.size * by))

# where a row of three or four bases goes across the screen: the middle and half the width of its near edge, in pixels, so that none of
# their tiles lie under the bonuses, the teammates' buttons, the scouting under those or the last round's list
const BONUS_W := 276.0         # how far in the bonuses reach
const ROW_NARROWS := 0.91      # how wide its far edge looks beside the near one
func _row_room() -> Vector2:
	var fr: Rect2 = hud.free_rect(); var over := UI.px(24)     # the walls may
	var near := Vector2(fr.position.x, fr.end.x)
	var far := Vector2(maxf(near.x, UI.px(BONUS_W)) - over, near.y - maxf(UI.px(200), hud.partners.width) + over)
	var q := ROW_NARROWS
	var h := minf(minf((near.y - near.x) / 2.0, (far.y - far.x) / 2.0 / q), minf(far.y - near.x, near.y - far.x) / (1.0 + q))
	return Vector2(maxf(near.x + h, far.x + q * h), h)

# the last round's list came up beside the bases, or went: they move over, and are smaller meanwhile
func _make_room() -> void:
	var cam = view.camera; var d: float = cam.build_dist()
	_fit_build_view()
	cam._zoom *= d / cam.build_dist()   # it glides there
	if ctl.at < 0: _frame_wait = 0.0

func _frame_base() -> void:
	_frame_wait = -1.0
	var cam = view.camera
	var c3 := _bases_box().get_center()
	var centre := Vector3(c3.x, 0.0, c3.y)
	var want: Vector2 = hud.free_rect().get_center()
	if ctl.players() > 1 and absf(cam.turn) < 0.2:   # a row stands as low as the box over the hand lets it, clear of the lists in the upper corners
		centre.x = _bases_box().position.x; want.y = hud.free_rect().end.y
		if ctl.players() > 2: want = Vector2(_row_room().x, want.y - UI.px(52))   # smaller ones leave room under them for your mine's price
	var g: Vector3 = cam.ground_ahead(want)
	if g == Vector3.INF: return
	var err := centre - g
	cam.pan += Vector3(err.x, 0, err.z)

func _open_report() -> void:
	hud.hide_banner()
	report = Report.new()
	hud.root.add_child(report)
	hud.set_top_visible(false)
	report.open(ctl, standalone)
	report.left.connect(_leave)
	report.reported.connect(func(owner: String, by: Button): if shell != null: shell.ask_report(by, owner, func():
		by.disabled = true
		by.text = "Hidden"
		report.main_btn.grab_focus()))
	_guide("report")

# ---------- what the controller says ----------
func _on_changed() -> void:
	if ctl.sel_card == "": _touch_ghost = false
	if ctl.sel_unit < 0: _unit_back(ctl.sel_uid != 0)
	set_cursor(ctl.is_build() and ctl.sel_card != "")
	if ctl.sel_card != "":   # it goes on your base
		if ctl.at >= 0 and 2 * ctl.at != ctl.me: visit(-1)
		if on_board != board: _cursor_on(board, on_board.cursor)
	for b in boards: b.sync()
	hud.refresh()
	# the tower's elements or factions came up: a controller's focus goes to them
	var picking := "element" if ctl.picking_element() else ("faction" if ctl.picking_faction() else ("tame" if ctl.picking_tame() else ""))
	if picking != "" and picking != _was_picking and hud.pad_mode: _focus_details()
	_was_picking = picking

var _was_picking := ""

# ---------- co-op: everyone's base, side by side behind the team's tower (Evan, 2026-12-26; base_board.gd stand) ----------
var boards := []                  # by player number; yours is `board`
var on_board                      # the one the tile cursor is on
var _back := {}                   # where the view was before it went close to a base
var _went := []                   # and where that left it: once you move on from there, it is yours again

func _bases_box() -> Rect2: return Board.row_box(ctl.players()) if ctl.players() > 1 else Board.world_box()

func _clear_mates() -> void:
	for b in boards: if b != board: view.remove_child(b); b.queue_free()
	boards = [board]; on_board = board; _back = {}

func _lay_bases() -> void:
	boards = []
	var n: int = ctl.players(); var row := []
	shots.mine = ctl.whose(ctl.side())
	for p in n:
		var b = board
		if 2 * p != ctl.me:
			b = Board.new(); b.name = "Base%d" % p; b.ctl = ctl; b.mate = p; b.calm = board.calm
			view.add_child(b)
		b.stand(p, n)
		boards.append(b)
		if n > 1: row.append({"box": Board.wall_box(p, n), "col": L.player_col(p), "yours": b == board})
	if row == view.field.bases and (row.size() or view.field.base_box.has_area()): return
	view.state = null   # the scenery round it comes with the new battle
	view.set_base_box(_bases_box(), row)

# close to player p's base; -1: back to where the view was. A controller's tile cursor goes along
func visit(p: int) -> void:
	var cam = view.camera
	if ctl.players() < 2 or ctl.st.phase == "over" or p < 0 and ctl.at < 0: return
	_unit_from = {}
	if p < 0:
		ctl.at = -1
		cam.come_back(_back)
		if on_board != board or not ctl.is_build(): _cursor_off()
		if hud.pad_mode and ctl.is_build(): _to_board()
	else:
		if ctl.at < 0: _back = cam.place()
		ctl.at = p
		cam.look_at_one(Board.world_box(p, ctl.players()))
		_went = [cam.pan, cam.zoom]
		if hud.pad_mode:
			get_viewport().gui_release_focus()
			_cursor_on(boards[p], Vector2i(board.gw / 2, board.gh / 2))
	_frame_wait = -1.0
	hud.refresh()

# a teammate's deck and relics, over the battle, which goes on (main.gd show_team)
func show_deck(p: int) -> void:
	if shell != null and is_instance_valid(shell) and ctl.players() > 1 and ctl.st.phase != "over": shell.show_team(p)

# P, or a press of the right stick: the next teammate's, and after the last one back
func _next_base() -> void:
	var all := range(ctl.players()).filter(func(p): return 2 * p != ctl.me)
	var i := all.find(ctl.at) + 1
	visit(all[i] if i < all.size() else -1)

func _cursor_on(b, c: Vector2i) -> void:
	if on_board != b: on_board.set_cursor(Vector2i(-1, -1))
	on_board = b
	b.set_cursor(c)

func _cursor_off() -> void: _cursor_on(board, Vector2i(-1, -1))

# one tile on; over the edge of a base the next one begins, unless you are placing. False: no way on
func _cursor_step(d: Vector2i) -> bool:
	if on_board.move_cursor(d): return true
	var q: int = on_board.place_of.x + d.x
	if d.x == 0 or ctl.sel_card != "" or q < 0 or q >= boards.size(): return false
	_cursor_on(boards[q], Vector2i(0 if d.x > 0 else board.gw - 1, on_board.cursor.y))
	return true

# Next unit in the build phase, where the view is on your base: the camera goes to a unit it doesn't show, and comes back once
# you close it or go on building. With a mouse only if you haven't moved the view since: a controller has no other quick way home
var _unit_from := {}
func _on_stepped(id: int) -> void:
	var r = view.units.recs.get(id)
	if not ctl.is_build() or r == null: return
	var cam = view.camera
	var at := Vector3(r.x, view.units.top_of(r) * 0.55, r.z)
	if hud.free_rect().grow(-UI.px(30)).has_point(cam.goal_point(at)): return
	if _unit_from.is_empty(): _unit_from = cam.place()
	cam.centre_on(Vector3(r.x, 0, r.z))
	_unit_from["at"] = [cam.pan, cam.zoom]

# stay: a building was picked where the view is now
func _unit_back(stay := false) -> void:
	if _unit_from.is_empty(): return
	var cam = view.camera
	if hud.pad_mode or not stay and [cam.pan, cam.zoom] == _unit_from.at:
		cam.come_back(_unit_from)
	_unit_from = {}

# the round's banner lies over the middle of your base: clicks go through it
func _banner_lets_clicks() -> void:
	hud.banner.propagate_call("set_mouse_filter", [Control.MOUSE_FILTER_IGNORE])

func _on_phase(from: String, to: String) -> void:
	_banner_lets_clicks()
	_back = {}; _unit_from = {}; ctl.at = -1   # the camera goes where the new phase has it
	for b in boards: b.sync()
	if to in ["build", "combat"]: _status()
	if to == "combat":
		_audio("play", "horn")
		_guide("combat")
		view.camera.set_build_view(false)
		view.camera.settle_view()
		_frame_wait = -1.0
		hud.set_phase_visuals(false)
		_cursor_off(); board.set_hover(Vector2i(-1, -1))
		get_viewport().gui_release_focus()
		var ot: float = ctl.overtime()
		hud.show_banner("Last round" if Sim.roundsLeft(ctl.st) == 1 else "Round %d" % ctl.st.round, ("Overtime: all units deal +%d%% damage" % roundi(ot * 100)) if ot > 0 else "Fight!", Color(P_GOLD()) if ot == 0 else Color("#ffb27a"), 0 if ot == 0 else 2)
		for b in boards: b.hop_spawners()
	elif to == "build":
		_audio("ui", "page")
		_guide("build")
		view.camera.set_build_view(true)
		view.camera.settle_view()
		_frame_wait = 0.0
		hud.set_phase_visuals(true)
		var got := 0.0
		for l in ctl.side().lastIncome:
			if l[0] != "Bounties": got += l[1]   # those came during the fight
		if ctl.st.get("lord") != null and not _gate_shown: _show_gate()
		elif ctl.warns(): _warn()
		elif Sim.surging(ctl.st):   # co-op, past the mid-run boss
			_audio("ui", "chime")
			hud.show_banner("Round %d" % ctl.st.round, "Enemy buildings spawn +1 unit this round", Color("#ffb27a"), 2, 2.5)
		else: hud.show_banner("Round %d" % ctl.st.round, "Build phase")
		if got > 0: hud.float_text(hud.gold_pos() + Vector2(UI.px(60), 0), "+%d" % roundi(got), Color("#ffe08a"))
	elif to == "over":
		_over_t = 0.0
		_audio("ending", ctl.won())
		hud.set_phase_visuals(false)
		hud.speed_btn.visible = false
		hud.unit_card.visible = false
		var w: bool = ctl.won()
		hud.show_banner("Victory" if w else "Defeat", ctl.ending(), Color(P_GOLD()) if w else Color("#ffb4a0"), 1 if w else 2)
	hud.refresh()

# few rounds are left: the first and the last warning say what decides the battle then, the others who is ahead
func _warn() -> void:
	var n := Sim.roundsLeft(ctl.st)
	_audio("ui", "chime")
	hud.show_banner(ctl.rounds_left(), "%she tower with the higher health %% wins" % ("Then t" if n > 1 else "T") if n in [ctl.WARN_AT[0], 1] else ctl.lead(), Color("#ffb27a"), 2, 3.5)

# the last boss's gate has burst (Sim.gateBreaks): the camera stays on it a moment before it comes home to your base
var _gate_shown := false
func _show_gate() -> void:
	_gate_shown = true
	_audio("play", "quake"); _audio("play", "crash")
	hud.show_banner(ctl.st.enemy.name, "Kill him to win", Color("#ffb27a"), 2)
	if hud.calm: return
	# the shot is made for the usual angle; yours comes back after it, unless you turned the view meanwhile
	var turned: float = view.camera.turn
	view.camera.reset_view()
	view.camera.set_build_view(false)
	view.camera.look_at_point(Vector3(view.field.foe_x - 4.0, 0, -7.0), 0.55)   # he stands below the banner, and the fire runs at you
	_frame_wait = -1.0
	await get_tree().create_timer(3.2).timeout   # till he has taken his stand and roared (warlord.gd)
	if ctl.is_build() and ctl.st.get("lord") != null:
		view.camera.set_build_view(true)
		if view.camera.turn == 0.0: view.camera.turn = turned
		view.camera.settle_view()
		_frame_wait = 0.0

# the Sleeping Giant gets up: whose he is now
var _giant_up := false
func _watch_giant() -> void:
	if not ctl.st.has("giant") or ctl.st.giant.asleep: _giant_up = false; return
	if _giant_up: return
	_giant_up = true
	if ctl.st.phase != "combat": return
	var mine: bool = ctl.st.giant.side == 0
	hud.tell(("The giant joins you" if ctl.players() == 1 else "The giant joins your team") if mine else "The giant joins the enemy", UI.side_col(0 if mine else 1), 5.0)   # a banner would hide him getting up

static func P_GOLD() -> String: return "#f0cf85"

# the painted mouse pointers (paint_rts.py): a gilded arrow, and a builder's hammer while a building is being placed
static var _cursor_build := -1
static func set_cursor(building: bool) -> void:
	if DisplayServer.get_name() == "headless": return
	var v := 1 if building else 0
	if v == _cursor_build: return
	_cursor_build = v
	var t: Texture2D = load("res://godot/ui/theme/textures/" + ("cursor_build.png" if building else "cursor_point.png"))
	Input.set_custom_mouse_cursor(t, Input.CURSOR_ARROW, Vector2(4, 4) if building else Vector2(2, 2))

func _exit_tree() -> void:
	set_cursor(false)
	Input.set_default_cursor_shape(Input.CURSOR_ARROW)

func _on_acted(what: String, uid: int) -> void:
	if what in ["upgrade", "path", "element", "faction", "tame"] and hud.pad_mode and not ctl.looking(): _refocus_card.call_deferred()
	var cam: Camera3D = view.camera
	_audio("ui", {"place": "place", "land": "place", "sell": "coin", "upgrade": "upgrade", "path": "chime", "mine": "upgrade", "tower": "upgrade", "element": "chime", "faction": "chime", "tame": "chime", "refused": "deny"}.get(what, "click"))
	if ctl.looking(): return   # it happened at your own base
	match what:
		"lift":
			# its ghost starts where it stood; with the mouse it goes to the pointer
			var c: Vector2i = Sim.tilesAt(ctl.shown().def, ctl.shown().x, ctl.shown().y, ctl.rot)[0]
			if _touch:
				board.set_pointer(Vector2(c) + Vector2(0.5, 0.5)); _touch_ghost = true
			elif hud.pad_mode or on_board.cursor.x >= 0:
				get_viewport().gui_release_focus(); _cursor_on(board, c)
		"place":
			if hud.pad_mode and ctl.carried() != null: _to_board.call_deferred()   # the one it took the place of
		"upgrade", "path":
			var b = ctl.building(uid)
			var p: Vector2 = board.building_screen(cam, uid)
			if b != null and p != Vector2.INF: hud.float_text(p - Vector2(0, UI.px(40)), ("Lv %d" % b.level) if what == "upgrade" else "Path %s" % b.path, Color("#ffe08a"))
		"tame":   # its collar is measured on its model now, not in the middle of the fight
			if uid >= 0: view.units.neck(view.units.kind(view.units.slug_of(ctl.side().cages[uid])))
		"sell":
			hud.float_text(hud.gold_pos() + Vector2(UI.px(60), 0), "Sold", Color("#ffe08a"))
		"mine":
			hud.float_text(board.mine_screen(cam), "+%d income" % roundi(Sim.mineIncome(ctl.side()) - Sim.mineIncome(ctl.side(), ctl.side().mine - 1)), Color("#ffe08a"))
		"tower":
			hud.float_text(hud.under_tower(), "Tower Lv %d" % ctl.side().towerLvl, Color("#ffe08a"))
		"element":
			hud.float_text(hud.under_tower(), ctl.side().towerEl, Color(L.ECOL[ctl.side().towerEl]))
		"faction":
			hud.float_text(hud.under_tower(), ctl.side().towerFa, Color("#ffe08a"))

# ---------- input ----------
func _input(e: InputEvent) -> void:
	if e is InputEventMouseMotion or e is InputEventMouseButton or e is InputEventScreenTouch:
		var touch: bool = e is InputEventScreenTouch or e.device == InputEvent.DEVICE_ID_EMULATION
		if e is InputEventMouseMotion and not touch and e.relative.length() < 2.0: touch = _touch
		if touch != _touch:
			_touch = touch; _touch_ghost = false
			hud.touch_mode = touch; hud._prompts_refresh()
	if ctl.st.is_empty() or report != null or hud.dialog != null or _menu_open(): return
	# a button pressed with the mouse or a finger doesn't keep the keyboard: Space and Enter won't press it again
	if (e is InputEventMouseButton or e is InputEventScreenTouch) and not e.pressed: _drop_focus.call_deferred()
	if e is InputEventKey and _field_key(e): get_viewport().set_input_as_handled(); return
	if not ctl.is_build(): return
	var fo := get_viewport().gui_get_focus_owner()
	if fo and hud.is_command(fo) and e.is_action_pressed("ui_cancel") and ctl.has_selection():
		ctl.deselect(); _to_board(); get_viewport().set_input_as_handled()
	elif fo and hud.is_command(fo) and e.is_action_pressed("ui_up") and not e is InputEventKey and hud.box.is_low(fo):
		var up: Control = hud.box.up_from(fo, hud._cmds)
		if up: up.grab_focus()
		else: _to_board()
		get_viewport().set_input_as_handled()

# the arrow keys belong to the camera here, not to the focus: with Shift they move the board's tile cursor, and Tab goes
# to the HUD's buttons. (A controller's D-pad still moves the cursor and the focus.) True when the key was one of these.
func _field_key(e: InputEventKey) -> bool:
	if not _arrows_free(): return false
	var k := Keys.of(e)
	if Keys.ARROWS.has(k):
		if e.pressed and e.shift_pressed and (ctl.is_build() or on_board.cursor.x >= 0):
			get_viewport().gui_release_focus()
			_unit_back()
			if on_board.cursor.x < 0: _to_board()
			else: _cursor_step(_seen_step(Keys.ARROWS[k]))
		return true
	if k == KEY_TAB and e.pressed and get_viewport().gui_get_focus_owner() == null:
		_to_shelf(); return true
	return false

# no one else wants the arrow keys: nothing is focused, or only one of the HUD's buttons
func _arrows_free() -> bool:
	var fo := get_viewport().gui_get_focus_owner()
	return fo == null or (hud.root.is_ancestor_of(fo) and not _types(fo))

static func _types(c: Control) -> bool:
	return c is LineEdit or c is TextEdit

func _drop_focus() -> void:
	if not is_inside_tree() or report != null or hud.dialog != null or _menu_open() or hud.pad_mode: return
	var fo := get_viewport().gui_get_focus_owner()
	if fo and not _types(fo): fo.release_focus()

# one of the run screens' menus lies over the battle (in co-op the battle goes on under it)
func _menu_open() -> bool:
	return shell != null and is_instance_valid(shell) and (shell.holds_battle() or shell.overlays.get_child_count() > 0)

# the camera takes the keys and the screen's edge while the battlefield does; and the ghost stays under a still mouse
# while the view moves beneath it
func _camera_keys() -> void:
	var cam = view.camera
	var fo := get_viewport().gui_get_focus_owner()
	cam.keys = report == null and hud.dialog == null and not _menu_open() and not (fo and _types(fo))
	cam.arrows = cam.keys and _arrows_free()
	if ctl.is_build() and not _touch and _mouse != Vector2.INF and on_board.cursor.x < 0 and board.pointer == _pointed and get_viewport().gui_get_hovered_control() == null:
		_point(_mouse)

func _point(p: Vector2) -> void:
	board.set_pointer(board.point_at(view.camera, p))
	_pointed = board.pointer

# Space: to the fight, where the two sides' foremost units are; in the build phase there is none yet, so the whole lane
func _look_at_fight() -> void:
	if ctl.st.phase != "combat": view.camera.look_at_lane(); return
	var mine := -INF; var theirs := INF
	for u in ctl.st.units:
		if u.dead: continue
		if int(u.side) % 2 == 0: mine = maxf(mine, u.pos)
		else: theirs = minf(theirs, u.pos)
	if mine == -INF and theirs == INF: view.camera.look_at_lane(); return
	var at := (mine + theirs) / 2.0 if mine > -INF and theirs < INF else (mine if mine > -INF else theirs)
	# seen along the lane, armies still far apart fit only from further off
	view.camera.look_at_point(Vector3(L.wx(at), 0, 0), 0.65 * (view.camera.whole_lane() if theirs - mine > 30.0 else 1.0))

func _to_board() -> void:
	_unit_back()
	get_viewport().gui_release_focus()
	if on_board != board: _cursor_off()
	if board.cursor.x < 0:
		var ok: Dictionary = ctl.ok_cells()
		board.set_cursor(ok.keys()[0] if ok.size() else Vector2i(board.gw / 2, board.gh / 2))
	else: board.set_cursor(_where_it_fits(board.cursor) if hud.pad_mode else board.cursor)

# a controller's ghost starts where its building fits: on the tile the cursor is on, else on the nearest one that will do. Going
# through the cards, each is measured from the tile you left, not from where the last one had to go
var _moved := [Vector2i(-1, -1), Vector2i(-1, -1)]   # that tile, and where the cursor went instead
func _where_it_fits(at: Vector2i) -> Vector2i:
	if ctl.sel_card == "": return at
	if at == _moved[1]: at = _moved[0]
	var best := at
	var least := INF
	for y in board.gh:
		for x in board.gw:
			var far := Vector2(x, y).distance_squared_to(at)
			if far < least and ctl.anchor_for(x, y).x > -99: least = far; best = Vector2i(x, y)
	_moved = [at, best]
	return best

func _to_shelf() -> void:
	_cursor_off()
	var c = hud.cards.get(ctl.sel_card)
	if c == null and hud.cards.size(): c = hud.cards.values()[0]
	if c and c.button.is_inside_tree(): c.button.grab_focus()
	else:
		var b: Button = hud.first_command()
		if b: b.grab_focus()

func _unhandled_input(e: InputEvent) -> void:
	if ctl.st.is_empty() or _menu_open(): return
	if shell != null and is_instance_valid(shell) and shell.guide.would_handle(e): return
	if report != null:
		if e.is_action_pressed("tow_main"): get_viewport().set_input_as_handled(); report.main_btn.pressed.emit()
		return
	if hud.dialog != null:
		if e.is_action_pressed("ui_cancel"): hud.close_quit(); get_viewport().set_input_as_handled()
		return
	if e.is_action_pressed("tow_settings") and shell != null and is_instance_valid(shell):
		shell.open_settings(); get_viewport().set_input_as_handled(); return
	var cam: Camera3D = view.camera
	var build: bool = ctl.is_build()
	# pointer
	if e is InputEventMouseMotion:
		if e.device != InputEvent.DEVICE_ID_EMULATION: _mouse = e.position
		# the ghost follows a mouse; a touch only moves it with a tap (dragging pans)
		if build and e.device != InputEvent.DEVICE_ID_EMULATION:
			if on_board.cursor.x >= 0: _cursor_off()
			_point(e.position)
	elif e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT:
		# a click is a press that didn't become a drag (the camera says), wherever a shaky hand let go
		if e.pressed: _press = e.position; _double = e.double_click
		elif _press != Vector2.INF:
			var at := _press
			_press = Vector2.INF
			if not cam.dragging: _tap(at, e.shift_pressed)
	elif e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_RIGHT:
		if e.pressed: _rpress = e.position
		elif _rpress != Vector2.INF:
			_rpress = Vector2.INF
			if cam.dragging: return
			if ctl.has_selection() or ctl.at < 0: ctl.deselect()
			else: visit(-1)
	elif e is InputEventScreenTouch and e.index == 0:
		if e.pressed: _press = e.position; _double = false
		elif _press != Vector2.INF and e.position.distance_to(_press) < UI.px(18):
			var at := _press
			_press = Vector2.INF
			if not cam.dragging: _tap(at, false)
	# keys and buttons
	if e is InputEventKey and e.pressed and not e.echo:
		var k := Keys.of(e)
		if _key(k, build): get_viewport().set_input_as_handled(); return
	if e.is_action_pressed("tow_main") and build:
		ctl.start_round(); get_viewport().set_input_as_handled()
	elif e.is_action_pressed("tow_speed") and ctl.st.phase == "combat":
		ctl.cycle_speed(); hud.refresh(); get_viewport().set_input_as_handled()
	elif e.is_action_pressed("tow_speed") and build and ctl.can_road() and not e is InputEventKey:
		ctl.flip_road(); get_viewport().set_input_as_handled()
	elif e.is_action_pressed("tow_speed") and build and ctl.can_ahead() and not e is InputEventKey:
		ctl.flip_ahead(); get_viewport().set_input_as_handled()
	elif e.is_action_pressed("tow_speed") and build and ctl.can_blade() and not e is InputEventKey:
		ctl.give_blade(); get_viewport().set_input_as_handled()
	elif e.is_action_pressed("tow_inspect") and not e is InputEventKey and ctl.players() > 1 and ctl.at >= 0 and 2 * ctl.at != ctl.me:   # close to a teammate's base
		show_deck(ctl.at); get_viewport().set_input_as_handled()
	elif e.is_action_pressed("tow_inspect") and (ctl.st.phase == "combat" or build and e is InputEventKey):
		ctl.next_unit(); get_viewport().set_input_as_handled()
	elif e.is_action_pressed("tow_inspect") and build and not e is InputEventKey:
		if ctl.sel_card == "" and not ctl.sel_uid and board.cursor.x >= 0: ctl.sel_uid = ctl.side().cells.get(board.cursor, 0)
		ctl.pick_up(); get_viewport().set_input_as_handled()
	elif e.is_action_pressed("tow_alt") and build:
		if ctl.sel_card == "" and not e is InputEventKey: ctl.next_unit()
		else: ctl.turn()
		get_viewport().set_input_as_handled()
	elif e.is_action_pressed("tow_alt") and ctl.st.phase == "combat" and not e is InputEventKey:
		ctl.select_tower(); get_viewport().set_input_as_handled()
	elif e.is_action_pressed("tow_partner") and ctl.players() > 1 and ctl.st.phase != "over":
		_next_base(); get_viewport().set_input_as_handled()
	elif e.is_action_pressed("tow_view_reset"):
		_usual_view(); get_viewport().set_input_as_handled()
	elif (e.is_action_pressed("tow_tab_next") or e.is_action_pressed("tow_tab_prev")) and build:
		ctl.step_card(1 if e.is_action_pressed("tow_tab_next") else -1)
		# the controller goes on with its tile cursor; with the keyboard the ghost stays at the mouse if it's on the field
		if not e is InputEventKey or _mouse == Vector2.INF: _to_board()
		get_viewport().set_input_as_handled()
	elif (e.is_action_pressed("tow_tab_next") or e.is_action_pressed("tow_tab_prev")) and ctl.st.phase == "combat":
		_step_aim(1 if e.is_action_pressed("tow_tab_next") else -1); get_viewport().set_input_as_handled()
	elif e.is_action_pressed("ui_cancel"):
		if ctl.has_selection(): ctl.deselect()
		elif ctl.at >= 0: visit(-1)
		elif build and on_board.cursor.x >= 0: _to_shelf()
		elif ctl.st.phase != "over": _ask_quit()
		get_viewport().set_input_as_handled()
	elif (build or on_board.cursor.x >= 0) and get_viewport().gui_get_focus_owner() == null:
		# the board's cursor (the controller; the keyboard's is in _field_key)
		var d := Vector2i.ZERO
		if e.is_action_pressed("ui_up", true): d = Vector2i(0, -1)
		elif e.is_action_pressed("ui_down", true): d = Vector2i(0, 1)
		elif e.is_action_pressed("ui_left", true): d = Vector2i(-1, 0)
		elif e.is_action_pressed("ui_right", true): d = Vector2i(1, 0)
		if d != Vector2i.ZERO:
			_unit_back()
			if on_board.cursor.x < 0: _to_board()
			elif not _cursor_step(_seen_step(d)) and d.y > 0 and build: _to_shelf()
			get_viewport().set_input_as_handled()
		elif e.is_action_pressed("ui_accept") and on_board.cursor.x >= 0:
			var c: Vector2i = on_board.cursor
			var uid = on_board.side().cells.get(c)
			if on_board != board or not build:
				if uid != null: ctl.read(on_board.place_of.x, uid)
				elif ctl.has_selection(): ctl.deselect()
			elif ctl.sel_card != "":
				_place_ghost(Input.is_key_pressed(KEY_SHIFT))
			elif uid != null:
				ctl.select_building(uid)
				_focus_details()
			else:
				ctl.cell_tap(c.x, c.y)
				if ctl.sel_uid and ctl.sel_card == "": _focus_details()
			get_viewport().set_input_as_handled()

# the plain keys (keys.gd). True when the key did something.
func _key(k: int, build: bool) -> bool:
	match k:
		KEY_H:
			if ctl.players() > 1: visit(ctl.me / 2)
			else: view.camera.look_at_base()
			return true
		KEY_HOME: _usual_view(); return true
		KEY_F10: _ask_quit(); return true
		Keys.KEY.TeamDeck:
			if ctl.players() > 1: show_deck(hud.partners.deck_of(ctl))
			return true
		KEY_SPACE:
			if on_board.cursor.x >= 0: return false     # places at the tile cursor, as Enter does
			_look_at_fight(); return true
	if not build:
		if k == Keys.KEY.Target and ctl.st.phase == "combat": return _press_cmd("Target")
		if not k in [KEY_1, KEY_2, KEY_4] or ctl.st.phase != "combat": return false
		ctl.set_speed(k - KEY_0); hud.refresh(); return true
	var n := 9 if k == KEY_0 else k - KEY_1   # the number row: 0 is the tenth
	if ctl.picking() and n >= 0 and n < Ctl.HAND:
		var box: Button = hud.pick_box(n)
		if box: box.pressed.emit()
		return true
	if n == Ctl.PAGE and ctl.pages() > 1: ctl.next_page(); return true
	var ids: Array = ctl.page_ids()
	if n >= 0 and n < ids.size(): ctl.pick_card(ids[n]); return true
	if k == KEY_B and ctl.has_selection(): ctl.deselect(); return true
	return _hotkey(k)

# Home, a press of the left stick, or the map's compass: no pan, zoom or turn
func _usual_view() -> void:
	_unit_from = {}
	view.camera.reset_view()
	_frame_wait = 0.0 if ctl.is_build() else -1.0

# the tile step that goes this way on the screen, however the view is turned
func _seen_step(d: Vector2i) -> Vector2i:
	for i in posmod(roundi((view.camera.turn + (view.camera.quarter() if ctl.players() > 1 else 0.0) - board.rotation.y) / (PI / 2.0)), 4): d = Vector2i(d.y, -d.x)
	return d

# the build phase's command-card keys: each presses its button
func _hotkey(k: int) -> bool:
	return Keys.COMMANDS.has(k) and _press_cmd(Keys.COMMANDS[k])

func _press_cmd(id: String) -> bool:
	var b: Button = hud.command(id)
	if b == null: return false
	if b.disabled: _audio("ui", "deny"); return true
	b.pressed.emit()
	return true

func _focus_details() -> void:
	await get_tree().process_frame
	await get_tree().process_frame
	var box: Button = hud.pick_box(0)
	if box: box.grab_focus(); return
	for n in ["PathA", "Upgrade", "PickUp"]:
		var b: Button = hud.command(n)
		if b and not b.disabled: b.grab_focus(); return

# the focused button left the card (an element or a path was picked, or the paths took the Upgrade button's place): the focus stays
# on the card. The next step may still cost too much, but its button has the focus all the same: never Sell under the same thumb
func _refocus_card() -> void:
	await get_tree().process_frame
	if get_viewport().gui_get_focus_owner() != null: return
	for n in ["PathA", "Upgrade"]:
		if ctl.sel_uid and hud.command(n) != null: hud.command(n).grab_focus(); return
	if board.cursor.x < 0: _to_shelf()

# places the selected card where its ghost stands; placing ends unless keep (Shift held)
func _place_ghost(keep: bool) -> void:
	if not ctl.is_build() or ctl.sel_card == "" or board.ghost_at.x <= -99: return
	var id: String = ctl.sel_card
	var moving: bool = ctl.carried() != null
	if ctl.place_at(board.ghost_at):
		_moved[1] = Vector2i(-1, -1)
		_touch_ghost = false
		if moving: return
		if keep: ctl.pick_twin(id)
		else: ctl.stop_placing()

# the touch Place button: under the ghost a touch put down
func _place_button() -> void:
	var b: Button = hud.place_btn
	var show: bool = _touch and _touch_ghost and ctl.is_build() and ctl.sel_card != "" and hud.dialog == null and report == null
	var p: Vector2 = board.ghost_screen(view.camera) if show else Vector2.INF
	b.visible = p != Vector2.INF
	if not b.visible: return
	b.disabled = not (board.ghost_fits and board.ghost_afford or board.ghost_swap)
	b.reset_size()
	var vs := get_viewport().get_visible_rect().size
	b.position = Vector2(clampf(p.x - b.size.x / 2.0, 0, vs.x - b.size.x), clampf(p.y + UI.px(14), 0, vs.y - b.size.y))

# what a click at p takes, (kind, id), or NOTHING: the building or the unit seen there. Clicking the same spot again steps
# through what stands behind it (not on a double click, which means the same one).
const NOTHING := Vector2i.ZERO
enum {BUILDING = 1, UNIT = 2, READ = 10}   # READ + a player's number: a building of theirs, only to be read
func _pick_for(p: Vector2, click := false) -> Vector2i:
	var l := _things_at(p)
	if l.is_empty(): return NOTHING
	var i := l.find(_picked())
	if i >= 0 and _same_spot(p): return l[i] if click and _double else l[(i + 1) % l.size()]
	return l[0]

func _picked() -> Vector2i:
	return Vector2i(READ + ctl.look if ctl.looking() else BUILDING, ctl.sel_uid) if ctl.sel_uid else (Vector2i(UNIT, ctl.sel_unit) if ctl.sel_unit >= 0 else NOTHING)

# the buildings and units under a point of the screen, the nearest to the camera first; a building the point only just misses
# comes after them. near: off the base, where there is nothing else to press, a unit close by will do
func _things_at(p: Vector2, near := true) -> Array:
	var cam: Camera3D = view.camera
	var px := UI.px(1000) / 1000.0
	var there: Array = view.units_at(p, px)
	var stood := _buildings_at(p)
	if there.is_empty():
		if stood.is_empty() and near and boards.all(func(b): return b.cell_at(cam, p).x < 0): return _units_near(p).map(func(id): return Vector2i(UNIT, id))
		return stood.map(func(x): return x[1])
	var all := there.map(func(u): return [u[0], 0, Vector2i(UNIT, u[1])])
	for i in stood.size(): all.append([stood[i][0], i + 1, stood[i][1]])
	all.sort_custom(func(a, b): return a[0] < b[0] if a[0] != b[0] else a[1] < b[1])
	return all.map(func(x): return x[2])

# the buildings under it on every base: [how far from the camera, (kind, uid)], the first the one you see there. A base far from there is
# passed over: no building reaches further than this many tiles over the edge on the screen
const REACH := 5.0
func _buildings_at(p: Vector2) -> Array:
	var cam: Camera3D = view.camera
	var out := []
	for b in boards:
		if boards.size() > 1 and not Rect2(0, 0, b.gw, b.gh).grow(REACH).has_point(b.point_at(cam, p)): continue
		var kind: int = BUILDING if b == board and ctl.is_build() else READ + b.place_of.x
		for uid in b.stack_at(cam, p): out.append([b.depth_at(cam, p, uid), Vector2i(kind, uid)])
	if boards.size() > 1 and out.size() > 1:   # each base's are in order already; those of two bases by how near they are
		var n := {}
		for x in out: n[x] = n.size()
		out.sort_custom(func(a, c): return a[0] < c[0] if a[0] != c[0] else n[a] < n[c])
	return out

# the units near a point of the screen, nearest first
func _units_near(p: Vector2) -> Array:
	var near := []
	var r2: float = pow(UI.px(30), 2)
	for id in view.units.recs:
		var r = view.units.recs[id]
		if r.dying >= 0 or r.come and r.come.air(): continue
		var sp: Vector2 = view.screen_pos(id)
		if sp == Vector2.INF: continue
		var q := sp.distance_squared_to(p)
		if q < r2: near.append([q, id])
	near.sort_custom(func(a, b): return a[0] < b[0])
	return near.map(func(x): return x[1])

# ---------- your tower's target (Evan, 2026-12-25) ----------
const AIM_NEAR := 55.0            # how far from an enemy (pixels at 1080p) a click still takes it: they move, and fast at ×4
# the enemy a click at p has your tower shoot at: the one under it, else the nearest close by; -1: none
func _foe_near(p: Vector2) -> int:
	var there: Array = view.units_at(p, UI.px(1000) / 1000.0).filter(func(x): return ctl.can_aim(x[1]))
	there.sort_custom(func(a, b): return a[0] < b[0])
	if there.size(): return there[0][1]
	var best := -1
	var least := pow(UI.px(AIM_NEAR), 2)
	for u in ctl.st.bySide[1]:
		if not Sim.towerSees(u): continue
		var sp: Vector2 = view.screen_pos(u.id)
		if sp != Vector2.INF and sp.distance_squared_to(p) < least: least = sp.distance_squared_to(p); best = u.id
	return best

# whether p is on your tower as it shows on the screen
func _on_tower(p: Vector2) -> bool:
	var tw = view.field.towers[0]
	var cam: Camera3D = view.camera
	if tw == null or cam.is_position_behind(tw.position) or cam.is_position_behind(tw.top): return false
	var low := cam.unproject_position(tw.position + Vector3(0, 0.6, 0))
	var wide := low.distance_to(cam.unproject_position(tw.position + Vector3(0, 0.6, 0) + cam.global_basis.x * 2.0))
	return Geometry2D.get_closest_point_to_segment(p, low, cam.unproject_position(tw.top)).distance_to(p) <= wide

# the next enemy with a controller's bumpers or Q and E, the first press from the one it shoots at now; the view goes to one it doesn't show
func _step_aim(d: int) -> void:
	if not ctl.sel_tower: ctl.select_tower()
	var r = view.units.recs.get(ctl.step_aim(d))
	if r != null and not hud.free_rect().grow(-UI.px(20)).has_point(view.camera.goal_point(Vector3(r.x, 1.0, r.z))): view.camera.centre_on(Vector3(r.x, 0, r.z))

func _show_aims() -> void:
	var o = view.overlay
	o.aims = []
	o.aiming = ctl.sel_tower
	view.fx.team = ctl.players()
	if ctl.st.phase != "combat": return
	o.aim_from = view.field.towers[0].muzzle(ctl.me >> 1, ctl.players())
	for p in ctl.players():
		var mine: bool = 2 * p == ctl.me
		var sd = ctl.st.sides[2 * p]
		var id: int = ctl.aim_id() if mine else sd.aim
		var by_itself := false
		if mine and id == 0 and ctl.sel_tower:   # none picked: whom it goes for by itself
			var t = Sim.towerTarget(ctl.st, sd)
			if t != null: id = t.id; by_itself = true
		if id: o.aims.append({"id": id, "mine": mine, "col": Color(o.AIM if ctl.players() < 2 else Color(L.player_col(p)), 0.5 if by_itself else 1.0)})

func _select(what: Vector2i) -> void:
	if what.x == UNIT: ctl.select_unit(what.y)
	elif what.x >= READ: ctl.read(what.x - READ, what.y)
	else: ctl.select_building(what.y)

func _same_spot(p: Vector2) -> bool:
	return _picked() != NOTHING and p.distance_to(_picked_at) < UI.px(SAME_SPOT) and view.camera.global_transform.is_equal_approx(_picked_from)

# lights up the building or the unit under the mouse, the one a click will take, with a pointing hand. Not on the spot just
# clicked: the next click there takes the one behind, and lighting that one at once would read as a wrong pick.
func _hover_building() -> void:
	var what := NOTHING
	if ctl.is_build() and ctl.sel_card == "" and _mouse != Vector2.INF and not _touch and not hud.pad_mode and not view.camera.held() \
			and report == null and hud.dialog == null and not _held() and get_viewport().gui_get_hovered_control() == null:
		what = _pick_for(_mouse)
	view.overlay.aim_hover = -1
	var press := what != NOTHING
	if ctl.st.phase == "combat" and _mouse != Vector2.INF and not _touch and not hud.pad_mode and not view.camera.held() \
			and report == null and hud.dialog == null and get_viewport().gui_get_hovered_control() == null:
		var foe := _foe_near(_mouse) if ctl.sel_tower else -1
		if foe >= 0 and foe != ctl.aim_id(): view.overlay.aim_hover = foe
		press = foe >= 0 or _on_tower(_mouse)
		if not press and not ctl.sel_tower: what = _base_at(_mouse); press = what != NOTHING
	Input.set_default_cursor_shape(Input.CURSOR_POINTING_HAND if press else Input.CURSOR_ARROW)
	if what != NOTHING and _same_spot(_mouse): what = NOTHING
	var uid := what.y if what.x == BUILDING else 0
	for b in boards: b.set_lit(what.y if what.x == (BUILDING if b == board and ctl.is_build() else READ + b.place_of.x) else 0)
	view.units.pointed = what.y if what.x == UNIT else -1
	if hud.pad_mode and ctl.sel_card == "": uid = ctl.side().cells.get(board.cursor, 0)
	board.show_answers(hud.match_up(uid))

# a tap on the battlefield: the base in the build phase, a unit in combat. Placing: a click places where the ghost
# stands (keep: Shift, go on placing); a touch first puts the ghost down, then a tap on the same spot builds it
func _tap(p: Vector2, keep := false) -> void:
	var cam: Camera3D = view.camera
	if ctl.is_build() and ctl.sel_card != "":
		var pt: Vector2 = board.point_at(cam, p)
		if not Rect2(-0.6, -0.6, board.gw + 1.2, board.gh + 1.2).has_point(pt):
			# off the board, where there's no ghost: a building or a unit there can still be picked; anywhere else does nothing
			var l0 := _things_at(p, false).filter(func(x): return x.x < READ)   # not a teammate's building: beside your base it is a slip of the hand
			if l0.size(): _select(l0[0])
			return
		if _touch:
			var was: Vector2i = board.ghost_at
			var had := _touch_ghost
			board.set_pointer(pt)
			if had and board.ghost_at == was: _place_ghost(false)
			else: _touch_ghost = true
			return
		board.set_pointer(pt)
		if _double and ctl.carried() != null: return   # a double click doesn't swap two buildings and swap them back
		_place_ghost(keep)
		return
	if ctl.is_build():
		var what := _pick_for(p, true)
		if what != NOTHING:
			_picked_at = p; _picked_from = cam.global_transform
			_select(what); return
	if ctl.is_build():
		var c: Vector2i = board.cell_at(cam, p)
		if c.x >= 0: ctl.cell_tap(c.x, c.y)
		elif ctl.sel_unit >= 0 or ctl.sel_uid: ctl.deselect()   # a click on the grass closes the box
		return
	if ctl.st.phase != "combat": return
	if ctl.sel_tower:   # an enemy: that is its target now. Anything else closes, but for the tower itself, which goes back to the nearest
		var foe := _foe_near(p)
		if foe >= 0: ctl.aim_at(foe)
		elif _on_tower(p): ctl.select_tower()
		else: ctl.deselect()
		return
	if _on_tower(p) and view.units_at(p, UI.px(1000) / 1000.0).is_empty(): ctl.select_tower(); return
	# the units near the tap, nearest first; tapping the same spot again steps through a stack
	var near := _units_near(p)
	if near.size(): ctl.select_unit(near[(near.find(ctl.sel_unit) + 1) % near.size()]); return
	var on := _base_at(p)
	if on != NOTHING: _select(on)
	else: ctl.deselect()

# co-op, in a fight: the building there, anyone's
func _base_at(p: Vector2) -> Vector2i:
	if ctl.players() < 2: return NOTHING
	var l := _buildings_at(p)
	return l[0][1] if l.size() else NOTHING

# ---------- Accessibility (docs/accessibility.md) ----------
# o: {calm: bool, battle_speed: 1 / 0.75 / 0.5, text: 1 / 1.15 / 1.3, bars: 1 / 1.7, colorblind: bool}. Takes effect at
# once, mid-battle too; none of it changes the battle.
func set_access(o: Dictionary) -> void:
	var calm: bool = o.get("calm", false)
	if ctl == null: return
	for b in boards: b.calm = calm
	hud.calm = calm; view.camera.calm = calm
	ctl.access_speed = float(o.get("battle_speed", 1.0))
	view.overlay.bar_scale = float(o.get("bars", 1.0))
	UI.text_k = float(o.get("text", 1.0))
	UI.colorblind = o.get("colorblind", false)
	view.set_access(calm, UI.colorblind)
	for b in boards:
		b.clear_models()
		b.quiet = true
		if not ctl.st.is_empty(): b.sync()
		b.quiet = false
	hud.rebuild()

# ---------- the Guide's anchors ----------
# the HUD control behind a Guide step's target, if it is one (the Guide frames it and listens for its press)
const GUIDE_NODES := {"towers": "TowerYou", "gold": "Gold", "mine": "GoldMine", "tower": "TowerUpgrade", "startRound": "StartRound",
	"roundTimer": "RoundTimer", "shelf": "Hand", "buildMenu": "Hand", "buildCard": "Hand", "details": "Details", "strip": "Strip",
	"speed": "Speed", "aim": "Target", "bonuses": "Bonuses", "unitInfo": "UnitCard", "reportDamage": "ReportDamage", "report": "Scroll"}

func tutorial_control(target: String) -> Control:
	if not GUIDE_NODES.has(target) or target == "towers": return null
	var where: Node = report if target.begins_with("report") else hud.root
	if where == null or not is_instance_valid(where): return null
	var n := where.find_child(GUIDE_NODES[target], true, false) as Control
	# the console's middle shows one page at a time (the selection, the unit, or Bonuses and Scouting): a Guide step
	# about a page that isn't up frames the middle, where it shows
	if (n == null or not n.is_visible_in_tree()) and target in ["bonuses", "details", "unitInfo"] and hud.mid_panel.is_visible_in_tree():
		return hud.mid_panel
	return n if n and n.is_visible_in_tree() else null

# a rect on the screen for a Guide step's target, or an empty Rect2
func tutorial_anchor(target: String) -> Rect2:
	var cam: Camera3D = view.camera
	if target == "towers": return hud.tower_you.get_global_rect().merge(hud.tower_foe.get_global_rect())
	if GUIDE_NODES.has(target):
		var n := tutorial_control(target)
		return n.get_global_rect() if n else Rect2()
	match target:
		"grid":
			var r := Rect2(board.cell_screen(cam, Vector2i(0, 0)), Vector2.ZERO)
			for c in [Vector2i(board.gw - 1, 0), Vector2i(0, board.gh - 1), Vector2i(board.gw - 1, board.gh - 1)]: r = r.expand(board.cell_screen(cam, c))
			return r.grow(UI.px(30))
		"tileReady":
			var ok: Dictionary = ctl.ok_cells()
			if ok.is_empty(): return Rect2()
			return Rect2(board.cell_screen(cam, ok.keys()[0]), Vector2.ZERO).grow(UI.px(24))
		"picked": return tutorial_anchor("buildMenu") if ctl.sel_card != "" else Rect2()
		"placed":
			if ctl.side().placed.is_empty(): return Rect2()
			return Rect2(board.building_screen(cam, ctl.side().placed[0].uid), Vector2.ZERO).grow(UI.px(36))
		"lane":
			var a := cam.unproject_position(Vector3(L.TOWER_X[0], 0, 0)); var b := cam.unproject_position(Vector3(view.field.foe_x, 3, 0))
			return Rect2(a, Vector2.ZERO).expand(b).grow(UI.px(40))
	return Rect2()
