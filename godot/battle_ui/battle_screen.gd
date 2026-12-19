# The battle screen: the 3D battlefield (godot/battle) with your base board behind your tower, the HUD over it, the
# battle report at the end. It drives the battle at a fixed 20 ticks a second (battle_controller.gd) and the view
# interpolates between ticks.
#
# Contract with the run screens:
#   start(setup, opts)  setup = {playerIds, enemy, opts} as Run.battleSetup returns it; opts.record = {} to record the
#                       player's actions for Echoes (passed to the battle as its record option).
#   finished(won, record)  after the player leaves the report. Quit (with a confirm) counts as a loss.
#
# Run it on its own and it plays a sample battle (battle_controller.gd sample_setup), with Rematch and New battle on
# the report:   godot --path . res://godot/battle_ui/battle_screen.tscn
# Pictures:     godot --path . --rendering-driver opengl3 res://godot/battle_ui/battle_screen.tscn -- --shots <dir> [--size WxH]
#
# Mouse and touch: tap a card, then a glowing tile; tap a building to select it; drag to pan, wheel or pinch to zoom;
# right click cancels. Keys: 1 to 6 pick a card in the build phase (1, 2, 4 set the speed in combat), R or Y turns,
# Escape or B cancels, F or Menu starts the round, T or RT changes the speed, X steps through the units.
# Controller: see docs/controls.md (LB/RB cards, D-pad on the board's tiles, A places or selects).
# Settings: set_access(o) applies the Accessibility options (calm effects, battle speed, text size, bars, colours).
extends Node

signal finished(won: bool, record: Dictionary)

const Ctl := preload("res://godot/battle_ui/battle_controller.gd")
const Board := preload("res://godot/battle_ui/base_board.gd")
const Hud := preload("res://godot/battle_ui/battle_hud.gd")
const Report := preload("res://godot/battle_ui/battle_report.gd")
const Shots := preload("res://godot/battle_ui/model_shots.gd")
const UI := preload("res://godot/battle_ui/ui_skin.gd")
const BM := preload("res://godot/battle_ui/building_models.gd")
const ViewScene := preload("res://godot/battle/battle_view.tscn")
const L := preload("res://godot/battle/battle_lane.gd")
const Sim := preload("res://godot/sim/sim.gd")
const REPORT_DELAY := 1.8

var ctl
var view
var board
var hud
var shots
var report: Control
var standalone := false
var _over_t := -1.0
var _press := Vector2.INF
var _seed := 7
var _frame_wait := -1.0   # the build view frames your base in the free part of the screen once its glide ends

func _ready() -> void:
	ctl = Ctl.new()
	ctl.changed.connect(_on_changed)
	ctl.phase_changed.connect(_on_phase)
	ctl.acted.connect(_on_acted)
	view = ViewScene.instantiate()
	view.name = "BattleView"
	add_child(view)
	view.show_paused = false
	view.show_banner = false
	board = Board.new(); board.name = "Base"; board.ctl = ctl
	view.add_child(board)
	board.position = Board.world_pos()
	view.set_base_box(Board.world_box())
	shots = Shots.new(); shots.name = "ModelShots"; add_child(shots)
	hud = Hud.new(); hud.name = "BattleHUD"; hud.ctl = ctl; hud.shots = shots; add_child(hud)
	hud.quit_confirmed.connect(_on_quit)
	get_viewport().size_changed.connect(func(): _fit_build_view.call_deferred(); _frame_wait = 0.0)
	hud.start_round_pressed.connect(func(): ctl.start_round())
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
		var shooter = load("res://godot/battle_ui/tests/screen_shots.gd").new()
		add_child(shooter)
		await shooter.run(self, args[i + 1], args)
		get_tree().quit()

# ---------- the contract ----------
func start(setup: Dictionary, opts: Dictionary = {}) -> void:
	if report: report.queue_free(); report = null
	hud.hide_banner(); hud.close_quit(); hud.set_top_visible(true)
	_over_t = -1.0
	ctl.start(setup, opts)
	view.show_battle(ctl.st)
	view.units.selected = -1
	board.models.clear()
	for c in board.get_children():
		if c.name.begins_with("B") and c is Node3D and c.has_meta("top"): c.queue_free()
	board.sync()
	hud.start_battle()
	_fit_build_view()
	view.camera.set_build_view(true, true)
	view.camera.reset_view()
	view.camera.snap()
	_frame_wait = 0.0
	hud.set_phase_visuals(true)
	hud.show_banner("Round 1", "Build phase: place your buildings")

func _on_quit() -> void:
	ctl.quit_battle()

func _leave(action: String) -> void:
	var won: bool = ctl.won()
	var rec = ctl.record if ctl.record != null else {}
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
	if report == null and hud.dialog == null:
		ctl.advance(dt)
	elif ctl.st.phase == "combat":
		ctl.alpha = clampf(ctl.acc / Sim.C("dt"), 0, 1)
	view.alpha = ctl.alpha
	view.units.selected = ctl.sel_unit
	if _frame_wait >= 0.0 and ctl.is_build() and is_equal_approx(view.camera.build_k, 1.0):
		_frame_base()
	hud.frame(dt)
	if ctl.st.phase == "over" and report == null:
		_over_t += dt
		if _over_t >= REPORT_DELAY: _open_report()

# the build framing: the camera frames a box round your base as much bigger as the HUD leaves the screen smaller,
# then slides so the base sits in the middle of the free part (the player can still pan and zoom after)
func _fit_build_view() -> void:
	var vs := get_viewport().get_visible_rect().size
	var fr: Rect2 = hud.free_rect()
	var f := clampf(maxf(vs.x / fr.size.x, vs.y / fr.size.y) * 1.0, 1.0, 2.6)
	var b := Board.world_box()
	var c := b.get_center()
	view.camera.set_base_box(Rect2(c - b.size * f / 2.0, b.size * f))

func _frame_base() -> void:
	_frame_wait = -1.0
	var cam = view.camera
	var c3 := Board.world_box().get_center()
	var centre := Vector3(c3.x, 0.0, c3.y)
	var want: Vector2 = hud.free_rect().get_center()
	var g: Vector3 = cam._ground_at(want)
	if g == Vector3.INF: return
	# where that point of the screen will be on the ground once the camera has caught up with its goal
	g += cam.pan - cam._pan
	var err := centre - g
	cam.pan += Vector3(err.x, 0, err.z)

func _open_report() -> void:
	hud.hide_banner()
	report = Report.new()
	hud.root.add_child(report)
	hud.set_top_visible(false)
	report.open(ctl, standalone)
	report.left.connect(_leave)

# ---------- what the controller says ----------
func _on_changed() -> void:
	board.sync()
	hud.refresh()

func _on_phase(from: String, to: String) -> void:
	board.sync()
	if to == "combat":
		view.camera.set_build_view(false)
		view.camera.reset_view()
		_frame_wait = -1.0
		hud.set_phase_visuals(false)
		board.set_cursor(Vector2i(-1, -1)); board.set_hover(Vector2i(-1, -1))
		get_viewport().gui_release_focus()
		var ot: float = ctl.overtime()
		hud.show_banner("Round %d" % ctl.st.round, ("Overtime: every unit deals +%d%% damage" % roundi(ot * 100)) if ot > 0 else "Fight!", Color(P_GOLD()) if ot == 0 else Color("#ffb27a"), 0 if ot == 0 else 2)
		board.hop_spawners()
	elif to == "build":
		view.camera.set_build_view(true)
		view.camera.reset_view()
		_frame_wait = 0.0
		hud.set_phase_visuals(true)
		var got := 0.0
		for l in ctl.side().lastIncome: got += l[1]
		hud.show_banner("Round %d" % ctl.st.round, "Build phase")
		if got > 0: hud.float_text(hud.gold_pos() + Vector2(UI.px(60), 0), "+%d" % roundi(got), Color("#ffe08a"))
	elif to == "over":
		_over_t = 0.0
		hud.set_phase_visuals(false)
		hud.speed_btn.visible = false
		hud.unit_card.visible = false
		hud.lane_hint.visible = false
		var w: bool = ctl.won()
		hud.show_banner("Victory" if w else "Defeat", "Enemy tower destroyed" if w else ("You quit" if ctl.st.get("quit", false) else "Your tower destroyed"), Color(P_GOLD()) if w else Color("#ffb4a0"), 1 if w else 2)
	hud.refresh()

static func P_GOLD() -> String: return "#f0cf85"

func _on_acted(what: String, uid: int) -> void:
	var cam: Camera3D = view.camera
	match what:
		"upgrade", "path":
			var b = ctl.building(uid)
			var p: Vector2 = board.building_screen(cam, uid)
			if b != null and p != Vector2.INF: hud.float_text(p - Vector2(0, UI.px(40)), ("Lv %d" % b.level) if what == "upgrade" else "Path %s" % b.path, Color("#ffe08a"))
		"sell":
			hud.float_text(hud.gold_pos() + Vector2(UI.px(60), 0), "Sold", Color("#ffe08a"))
		"mine":
			hud.float_text(board.mine_screen(cam), "+%d income" % roundi(Sim.C("mineIncome")), Color("#ffe08a"))
		"tower":
			hud.float_text(hud.tower_you.get_global_rect().get_center() + Vector2(0, UI.px(50)), "Tower Lv %d" % ctl.tower_side().towerLvl, Color("#ffe08a"))

# ---------- input ----------
func _input(e: InputEvent) -> void:
	# the controller: from a shelf card, up goes onto the board's tiles
	if e is InputEventJoypadButton or e is InputEventJoypadMotion:
		if not hud.pad_mode: hud.pad_mode = true; hud.refresh()
	elif e is InputEventMouseMotion or e is InputEventMouseButton or e is InputEventScreenTouch:
		if hud.pad_mode: hud.pad_mode = false; hud.refresh()
	if not ctl.is_build() or report != null or hud.dialog != null: return
	var fo := get_viewport().gui_get_focus_owner()
	if fo and hud.shelf.is_ancestor_of(fo) and e.is_action_pressed("ui_up"):
		_to_board(); get_viewport().set_input_as_handled()
	elif fo and hud.details.is_ancestor_of(fo) and e.is_action_pressed("ui_cancel"):
		ctl.deselect(); _to_board(); get_viewport().set_input_as_handled()

func _to_board() -> void:
	get_viewport().gui_release_focus()
	if board.cursor.x < 0:
		var ok: Dictionary = ctl.ok_cells()
		board.set_cursor(ok.keys()[0] if ok.size() else Vector2i(board.gw / 2, board.gh / 2))
	else: board.set_cursor(board.cursor)

func _to_shelf() -> void:
	board.set_cursor(Vector2i(-1, -1))
	var c = hud.cards.get(ctl.sel_card)
	if c == null and hud.cards.size(): c = hud.cards.values()[0]
	if c: c.button.grab_focus()

func _unhandled_input(e: InputEvent) -> void:
	if ctl.st.is_empty() or report != null: return
	if hud.dialog != null:
		if e.is_action_pressed("ui_cancel"): hud.close_quit(); get_viewport().set_input_as_handled()
		return
	var cam: Camera3D = view.camera
	var build: bool = ctl.is_build()
	# pointer
	if e is InputEventMouseMotion:
		if build and board.cursor.x >= 0: board.set_cursor(Vector2i(-1, -1))
		if build: board.set_hover(board.cell_at(cam, e.position))
	elif e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT:
		if e.pressed: _press = e.position
		elif _press != Vector2.INF and e.position.distance_to(_press) < UI.px(10):
			_tap(e.position); _press = Vector2.INF
	elif e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_RIGHT and not e.pressed:
		if build: ctl.deselect()
		else: ctl.select_unit(-1)
	elif e is InputEventScreenTouch and e.index == 0:
		if e.pressed: _press = e.position
		elif _press != Vector2.INF and e.position.distance_to(_press) < UI.px(14):
			_tap(e.position); _press = Vector2.INF
	# keys and buttons
	if e is InputEventKey and e.pressed and not e.echo:
		var n: int = e.keycode - KEY_1
		if build and n >= 0 and n < 9:
			var ids: Array = ctl.loadout_ids()
			if n < ids.size(): ctl.pick_card(ids[n]); get_viewport().set_input_as_handled(); return
		if not build and e.keycode in [KEY_1, KEY_2, KEY_4]:
			ctl.set_speed({KEY_1: 1, KEY_2: 2, KEY_4: 4}[e.keycode]); hud.refresh(); get_viewport().set_input_as_handled(); return
	if e.is_action_pressed("tow_main") and build:
		ctl.start_round(); get_viewport().set_input_as_handled()
	elif e.is_action_pressed("tow_speed") and ctl.st.phase == "combat":
		ctl.cycle_speed(); hud.refresh(); get_viewport().set_input_as_handled()
	elif e.is_action_pressed("tow_inspect") and ctl.st.phase == "combat":
		ctl.next_unit(); get_viewport().set_input_as_handled()
	elif e.is_action_pressed("tow_alt") and build:
		ctl.turn(); get_viewport().set_input_as_handled()
	elif e.is_action_pressed("tow_tab_next") and build:
		ctl.step_card(1); _to_board(); get_viewport().set_input_as_handled()
	elif e.is_action_pressed("tow_tab_prev") and build:
		ctl.step_card(-1); _to_board(); get_viewport().set_input_as_handled()
	elif e.is_action_pressed("ui_cancel"):
		if not build and ctl.sel_unit >= 0: ctl.select_unit(-1)
		elif build and (ctl.sel_card != "" or ctl.sel_uid): ctl.deselect()
		elif build and board.cursor.x >= 0: _to_shelf()
		get_viewport().set_input_as_handled()
	elif build and get_viewport().gui_get_focus_owner() == null:
		# the board's cursor (the controller and the arrow keys)
		var d := Vector2i.ZERO
		if e.is_action_pressed("ui_up", true): d = Vector2i(0, -1)
		elif e.is_action_pressed("ui_down", true): d = Vector2i(0, 1)
		elif e.is_action_pressed("ui_left", true): d = Vector2i(-1, 0)
		elif e.is_action_pressed("ui_right", true): d = Vector2i(1, 0)
		if d != Vector2i.ZERO:
			if board.cursor.x < 0: _to_board()
			elif not board.move_cursor(d) and d.y > 0: _to_shelf()
			get_viewport().set_input_as_handled()
		elif e.is_action_pressed("ui_accept") and board.cursor.x >= 0:
			var c: Vector2i = board.cursor
			var uid = ctl.side().cells.get(c)
			if uid != null and ctl.sel_card == "":
				ctl.select_building(uid)
				_focus_details()
			else:
				ctl.cell_tap(c.x, c.y)
				if ctl.sel_uid and ctl.sel_card == "": _focus_details()
			get_viewport().set_input_as_handled()

func _focus_details() -> void:
	await get_tree().process_frame
	await get_tree().process_frame
	for n in ["PathA", "Upgrade", "Sell"]:
		var b := hud.details.find_child(n, true, false) as Button
		if b and not b.disabled: b.grab_focus(); return

# a tap on the battlefield: the base in the build phase, a unit in combat
func _tap(p: Vector2) -> void:
	var cam: Camera3D = view.camera
	if ctl.is_build():
		var uid: int = board.building_at(cam, p)
		if uid and ctl.sel_card == "":
			ctl.select_building(uid); return
		var c: Vector2i = board.cell_at(cam, p)
		if c.x >= 0:
			ctl.cell_tap(c.x, c.y); return
		if uid:
			ctl.select_building(uid); return
		return
	if ctl.st.phase != "combat": return
	# the units near the tap, nearest first; tapping the same spot again steps through a stack
	var near := []
	var r2: float = pow(UI.px(30), 2)
	for id in view.units.recs:
		var sp: Vector2 = view.screen_pos(id)
		if sp == Vector2.INF: continue
		var q := sp.distance_squared_to(p)
		if q < r2: near.append([q, id])
	near.sort_custom(func(a, b): return a[0] < b[0])
	if near.is_empty(): ctl.select_unit(-1); return
	var i := -1
	for j in near.size():
		if near[j][1] == ctl.sel_unit: i = j
	ctl.select_unit(near[(i + 1) % near.size()][1])

# ---------- Accessibility (docs/accessibility.md) ----------
# o: {calm: bool, battle_speed: 1 / 0.75 / 0.5, text: 1 / 1.15 / 1.3, bars: 1 / 1.7, colorblind: bool}. Takes effect at
# once, mid-battle too; none of it changes the battle.
func set_access(o: Dictionary) -> void:
	var calm: bool = o.get("calm", false)
	board.calm = calm; hud.calm = calm; view.fx.calm = calm
	ctl.access_speed = float(o.get("battle_speed", 1.0))
	view.overlay.bar_scale = float(o.get("bars", 1.0))
	UI.text_k = float(o.get("text", 1.0))
	UI.colorblind = o.get("colorblind", false)
	BM.TEAM = ["#2f7fd8", "#e39400"] if UI.colorblind else ["#3d6fd6", "#cc4538"]
	board.models.clear()
	for c in board.get_children():
		if c is Node3D and c.has_meta("top") and c.name.begins_with("B"): c.queue_free()
	board.quiet = true
	if not ctl.st.is_empty(): board.sync()
	board.quiet = false
	hud.rebuild()

# ---------- the Guide's anchors (src/tutorial-steps.js names) ----------
# a rect on the screen for a Guide step's target, or an empty Rect2
func tutorial_anchor(target: String) -> Rect2:
	var cam: Camera3D = view.camera
	var node_for := {"towers": "TowerYou", "gold": "Gold", "mine": "GoldMine", "tower": "TowerUpgrade", "startRound": "StartRound",
		"roundTimer": "RoundTimer", "shelf": "Shelf", "details": "Details", "strip": "Strip", "speed": "Speed"}
	if node_for.has(target):
		var n := hud.root.find_child(node_for[target], true, false) as Control
		if target == "towers": return hud.tower_you.get_global_rect().merge(hud.tower_foe.get_global_rect())
		return n.get_global_rect() if n and n.is_visible_in_tree() else Rect2()
	match target:
		"grid":
			var r := Rect2(board.cell_screen(cam, Vector2i(0, 0)), Vector2.ZERO)
			for c in [Vector2i(board.gw - 1, 0), Vector2i(0, board.gh - 1), Vector2i(board.gw - 1, board.gh - 1)]: r = r.expand(board.cell_screen(cam, c))
			return r.grow(UI.px(30))
		"tileReady":
			var ok: Dictionary = ctl.ok_cells()
			if ok.is_empty(): return Rect2()
			return Rect2(board.cell_screen(cam, ok.keys()[0]), Vector2.ZERO).grow(UI.px(24))
		"placed":
			if ctl.side().placed.is_empty(): return Rect2()
			return Rect2(board.building_screen(cam, ctl.side().placed[0].uid), Vector2.ZERO).grow(UI.px(36))
		"lane":
			var a := cam.unproject_position(Vector3(L.TOWER_X[0], 0, 0)); var b := cam.unproject_position(Vector3(L.TOWER_X[1], 3, 0))
			return Rect2(a, Vector2.ZERO).expand(b).grow(UI.px(40))
	return Rect2()
