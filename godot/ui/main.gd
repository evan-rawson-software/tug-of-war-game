# The game's main scene: the screen router, the 3D stage behind the screens, the run's saving and its battles.
# A run is a Dictionary from godot/run/run.gd; every step goes
# through Run's rules, then the run is saved (SteamService cloud save, slot "run") and the screen for its phase shows.
# Battles: the battle screen (res://godot/battle_ui/battle_screen.tscn, start(setup, opts) and finished(won, record))
# when it exists, else a stand-in that lets you pick the result. Echoes are matched for the map's battle stops and
# recorded from battles. Run history (chronicle.gd) watches the run.
# Co-op (godot/net/coop_session.gd): `coop` is the room this copy is in. Then `run` is
# this player's view of the co-op run (their own run with the shared map, lives and tower, and the team under run.coop),
# every action goes to the host through run_act(), the host's copy saves the run after every stop, Echoes stay off, the map's Travel is a vote, and
# battles start when the host says so (everyone on their own battle screen, kept in step by the session).
extends Node

const GD := preload("res://godot/sim/game_data.gd")
const Run := preload("res://godot/run/run.gd")
const RunSave := preload("res://godot/run/run_save.gd")
const EchoStore := preload("res://godot/steam/echo_store.gd")
const UITheme := preload("res://godot/ui/theme/ui_theme.gd")
const Kit := preload("res://godot/ui/core/kit.gd")
const Icons := preload("res://godot/ui/core/icons.gd")
const Pal := preload("res://godot/ui/theme/palette.gd")
const Stage := preload("res://godot/ui/stage/stage.gd")
const Pictures := preload("res://godot/ui/core/pictures.gd")
const Hud := preload("res://godot/ui/core/hud.gd")
const Chronicle := preload("res://godot/ui/core/chronicle.gd")
const Progress := preload("res://godot/ui/core/progress.gd")
const Achievements := preload("res://godot/ui/core/achievements.gd")
const AchievementNote := preload("res://godot/ui/core/achievement_note.gd")
const Guide := preload("res://godot/ui/core/guide.gd")
const Coop := preload("res://godot/run/coop.gd")
const Journal := preload("res://godot/run/journal.gd")
const CoopSession := preload("res://godot/net/coop_session.gd")
const TeamStrip := preload("res://godot/ui/core/team_strip.gd")
const TagCounts := preload("res://godot/ui/core/tag_counts.gd")
const TeamCounts := preload("res://godot/ui/core/team_counts.gd")
const BattleCtl := preload("res://godot/battle_ui/battle_controller.gd")
const BATTLE_SCENE := "res://godot/battle_ui/battle_screen.tscn"

const SCREENS := {
	"muster": preload("res://godot/ui/screens/muster.gd"),
	"title": preload("res://godot/ui/screens/title.gd"),
	"commander": preload("res://godot/ui/screens/commander.gd"),
	"offer": preload("res://godot/ui/screens/offer.gd"),
	"map": preload("res://godot/ui/screens/map.gd"),
	"shop": preload("res://godot/ui/screens/shop.gd"),
	"start_shop": preload("res://godot/ui/screens/start_shop.gd"),
	"event": preload("res://godot/ui/screens/event.gd"),
	"retune": preload("res://godot/ui/screens/retune.gd"),
	"land": preload("res://godot/ui/screens/land.gd"),
	"anvil": preload("res://godot/ui/screens/anvil.gd"),
	"end": preload("res://godot/ui/screens/end.gd"),
	"history": preload("res://godot/ui/screens/history.gd"),
	"standin": preload("res://godot/ui/screens/battle_standin.gd"),
	"coop": preload("res://godot/ui/screens/coop_room.gd"),
	"coop_wait": preload("res://godot/ui/screens/coop_wait.gd"),
}
const Settings := preload("res://godot/ui/screens/settings.gd")
const Pause := preload("res://godot/ui/screens/pause.gd")
const Ask := preload("res://godot/ui/core/ask.gd")
const Modal := preload("res://godot/ui/core/modal.gd")
const HoldPanel := preload("res://godot/ui/core/hold_panel.gd")
const DeckWindow := preload("res://godot/ui/core/deck_window.gd")
const TeamDeck := preload("res://godot/ui/core/team_deck.gd")
const BonusWindow := preload("res://godot/ui/core/bonus_window.gd")
const UpgradeView := preload("res://godot/ui/core/upgrade_view.gd")
const RerollWindow := preload("res://godot/ui/core/reroll_window.gd")
const LoopBanner := preload("res://godot/ui/core/loop_banner.gd")
const UniqueReveal := preload("res://godot/ui/core/unique_reveal.gd")
const RollMark := preload("res://godot/ui/core/roll_mark.gd")

var stage: Stage
var pictures: Pictures
var ui: CanvasLayer
var root: Control
var holder: Control
var hud: Hud
var overlays: Control
var curtain: ColorRect
var toast_box: VBoxContainer
var guide: Guide
var battle_holder: Node
var battle_node: Node = null

var run: Dictionary = {}
var screen: Control = null
var screen_name := ""
var sel_node = null                # the map stop being scouted
var chronicle := Chronicle.new()
var progress := Progress.new()     # the difficulty tiers this player has opened with each commander, and their best Endless runs
var achievements := Achievements.new()
var achievement_note: AchievementNote
var echo_store: EchoStore
var instant := false               # no transitions (tests)
var force_standin := false         # tests: battles go to the stand-in even though the battle screen exists
var kbd_mode := false
var busy := false                  # a transition or travel is running: input waits
var _refreshed_at := -9999        # when a screen was last refreshed in place by this player's own action (run_act)
var _acted := false               # an action went out and its refresh hasn't come yet
var _play_acc := 0.0
var _battle_info := {}             # what the running battle needs when it ends
var beaten := ""                    # what beat you in the last battle, in a few words, for the end of a run
var _look := Vector2.ZERO
var coop: CoopSession = null       # the co-op room this copy is in; null in a solo run
var team_strip: TeamStrip
var _coop_sig := 0
var _rolled := 0                  # co-op: the step of the last roll for the next stop seen (coop.gd roll)
var _rolling := 0                 # the one playing on the map now: newer views wait until it is over
var _coop_battle_info := {}
var _coop_node = null             # the stop whose battle is on
var coop_port := 24642            # Direct IP rooms listen here (-- --coop-port N changes it, for tests on one machine)

func _ready() -> void:
	GD.ensure()
	process_mode = Node.PROCESS_MODE_ALWAYS
	get_tree().auto_accept_quit = false   # _notification
	var args := OS.get_cmdline_user_args()
	instant = instant or "--instant" in args
	force_standin = force_standin or "--standin" in args
	if "--coop-port" in args: coop_port = int(args[args.find("--coop-port") + 1])
	stage = Stage.new(); stage.name = "Stage"; add_child(stage)
	pictures = Pictures.new(); pictures.name = "Pictures"; add_child(pictures)
	battle_holder = Node.new(); battle_holder.name = "Battle"; add_child(battle_holder)
	ui = CanvasLayer.new(); ui.layer = 5; ui.name = "UI"; add_child(ui)
	root = Control.new(); root.name = "Root"; Kit.full(root); root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	ui.add_child(root)
	var vig := TextureRect.new()
	vig.texture = UITheme.tex("vignette.png")
	vig.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	vig.stretch_mode = TextureRect.STRETCH_SCALE
	vig.mouse_filter = Control.MOUSE_FILTER_IGNORE
	vig.name = "Vignette"
	root.add_child(Kit.full(vig))
	holder = Control.new(); holder.name = "Screens"; Kit.full(holder); holder.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(holder)
	hud = Hud.new(); hud.main = self; hud.name = "Hud"; root.add_child(hud); hud.build(); hud.visible = false
	team_strip = TeamStrip.new(); team_strip.name = "TeamStrip"; root.add_child(team_strip); team_strip.visible = false
	overlays = Control.new(); overlays.name = "Overlays"; Kit.full(overlays); overlays.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(overlays)
	# the HUD's tips use z, which would draw them over whatever opens on top of them: each
	# overlay sits above the screens and above the overlays under it, then the toasts, the Guide and the curtain
	overlays.z_index = 30
	overlays.child_entered_tree.connect(func(c: Node):
		if c is Control: c.z_index = 10 * c.get_index()
		c.set_meta("focus_was", get_viewport().gui_get_focus_owner()))
	get_viewport().size_changed.connect(func():
		if _fit_window(): apply_theme()
		hold_focus.call_deferred())   # the battle may build its HUD again
	overlays.child_exiting_tree.connect(func(_c): hold_focus.call_deferred())
	toast_box = Kit.vbox(8)
	toast_box.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	toast_box.offset_top = 110; toast_box.offset_left = -500; toast_box.offset_right = 500
	toast_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	toast_box.alignment = BoxContainer.ALIGNMENT_BEGIN
	toast_box.z_index = 200
	root.add_child(toast_box)
	achievement_note = AchievementNote.new(); achievement_note.main = self; achievement_note.z_index = 205; root.add_child(achievement_note)
	guide = Guide.new(); guide.main = self; guide.name = "Guide"; guide.z_index = 210; root.add_child(guide)
	curtain = ColorRect.new(); curtain.color = Color(0.03, 0.02, 0.02, 0); curtain.name = "Curtain"
	Kit.full(curtain); curtain.mouse_filter = Control.MOUSE_FILTER_IGNORE
	curtain.z_index = 220
	root.add_child(curtain)
	apply_theme()
	GameSettings.changed.connect(_on_settings)
	GameSettings.input_mode_changed.connect(func(p):
		if not p: return
		var none := get_viewport().gui_get_focus_owner() == null
		focus_default()
		# the main menu opens with nothing chosen: a controller's first press shows where it is, as an arrow key's does (_input)
		if none and screen_name == "title" and get_viewport().gui_get_focus_owner() != null and ["ui_accept", "ui_up", "ui_down", "ui_left", "ui_right"].any(func(a): return Input.is_action_pressed(a)):
			get_viewport().set_input_as_handled())
	echo_store = EchoStore.new(SteamService)
	SteamService.player_named.connect(func(id: int): _name_echoes(str(id)))
	echo_store.wait = func(): return battle_node != null and battle_node.ctl != null and battle_node.ctl.st.get("phase") == "combat"
	chronicle.load_store()
	progress.load_from(SteamService, chronicle.store)
	_earned(achievements.load_from(SteamService, chronicle.store), true)
	get_viewport().gui_focus_changed.connect(func(_c): pass)
	# the painted pointer, a gilded arrowhead (paint_rts.py), across the run screens and the battle
	if DisplayServer.get_name() != "headless":
		Input.set_custom_mouse_cursor(load("res://godot/ui/theme/textures/cursor_point.png"), Input.CURSOR_ARROW, Vector2(2, 2))
	if "--skip-intro" in args or instant:
		show_screen("title", {}, true)
	else:
		show_screen("muster", {}, true)
	_watch_steam_invites()

func apply_theme() -> void:
	_fit_window()
	root.theme = UITheme.build(GameSettings.text_scale())

# a small window's writing has a least size (ui_theme.gd): true when the window became small, stopped being it, or changed its size as one
func _fit_window() -> bool:
	return UITheme.set_window(get_viewport().get_visible_rect().size.y, get_window().size.y)

func _on_settings(section: String) -> void:
	if section == "access":
		apply_theme()
		if battle_node != null: battle_node.set_access(battle_access()); hold_focus()   # its HUD is built again

# ---------- screens ----------
# Asking for the screen that already shows (a reroll, a pick, a buy, a new co-op view of the same step) refreshes it in
# place (Evan, 2026-12-22: "the whole screen goes dark. don't do that"): no curtain and no slide-in, and the scroll,
# the chosen card and the controller's focus stay where they were (screen.gd place and put_back).
var _asked := 0   # how many screens were asked for: of two within a fade, the later one stays
func show_screen(name: String, data := {}, now := false) -> void:
	_asked += 1
	var mine := _asked
	var again: bool = screen != null and name == screen_name
	var fade := not (now or again or instant or GameSettings.calm()) and screen != null
	var place: Dictionary = screen.place() if again else {}
	if fade:
		busy = true
		var tw := create_tween()
		tw.tween_property(curtain, "color:a", 0.85, 0.14)
		await tw.finished
		if mine != _asked:
			if not busy: curtain.color.a = 0.0
			return
		if battle_node != null:   # a co-op battle opened during the fade: it has the window
			busy = false
			create_tween().tween_property(curtain, "color:a", 0.0, 0.22)
			return
	if screen:
		screen.leave()
		screen.queue_free()
		screen = null
	overlays_close_modals()
	# selling in the deck window leaves it open over the same screen; a step to another one closes it
	var dw := deck_window()
	if dw != null and not again: dw.queue_free()
	var s: Control = SCREENS[name].new()
	s.main = self
	s.name = name.capitalize()
	s.again = again
	screen = s
	screen_name = name
	holder.add_child(s)
	s.enter(data)
	hud.visible = s.shows_hud() and not run.is_empty()
	if hud.visible: hud.refresh(run, s.get("deck") == null)     # both shops show the deck themselves
	team_strip.show_for(self)
	var m: String = s.music()
	if m != "": GameAudio.music(m)
	# Steam rich presence (README: #Status_Menu, #Status_Map; the battle screen sets #Status_Battle)
	SteamService.show_status("Menu" if run.is_empty() or name in ["title", "history", "muster", "commander"] else ("Battle" if name == "standin" else "Map"))
	if fade:
		var tw2 := create_tween()
		tw2.tween_property(curtain, "color:a", 0.0, 0.22)
		if not GameSettings.calm():
			s.modulate.a = 0.0
			s.position.y = 24
			var tw3 := create_tween().set_parallel()
			tw3.tween_property(s, "modulate:a", 1.0, 0.25)
			tw3.tween_property(s, "position:y", 0.0, 0.3).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
		await tw2.finished
		if mine != _asked: return
	curtain.color.a = 0.0
	busy = false
	if dw != null and is_instance_valid(dw) and not dw.is_queued_for_deletion(): dw.refresh()
	_show_rerolled.call_deferred()
	_show_loop.call_deferred()
	_show_unique.call_deferred()
	_show_drawn.call_deferred()
	_show_invite.call_deferred()
	if again:
		if _acted: _refreshed_at = Time.get_ticks_msec()   # a partner's purchase redraws a market too, and must not swallow your click
		_acted = false
		s.put_back(place)
	else:
		focus_default()
	if is_instance_valid(s) and s.guide_screen != "":   # another screen may have come during the fade
		guide.on_screen(s.guide_screen)

func focus_default() -> void:
	hold_focus()
	if not (GameSettings.pad_mode or kbd_mode):
		return
	if guide.holds_focus():
		guide.take_focus()
		return
	var top := top_overlay()
	if top != null:
		if top.has_method("default_focus"):
			var f = top.default_focus()
			if f: f.grab_focus()
		return
	if screen and is_instance_valid(screen):
		var f: Control = screen.default_focus()
		if f and f.is_visible_in_tree():
			f.grab_focus()
		else:
			var first := _first_focusable(screen)
			if first: first.grab_focus()

# the overlay that lies on top; one that is closing no longer counts
func top_overlay() -> Control:
	for i in range(overlays.get_child_count() - 1, -1, -1):
		if not overlays.get_child(i).is_queued_for_deletion(): return overlays.get_child(i)
	return null

# the focus stays on what lies on top: under the Guide's note or an open overlay nothing takes it
func hold_focus() -> void:
	var top := top_overlay()
	var under: Array = [holder, hud, team_strip] + overlays.get_children()
	if battle_node != null and battle_node.hud != null: under.append(battle_node.hud.root)
	for c in under:
		var free: bool = not guide.holds_focus() and (top == null or c == top)
		c.focus_behavior_recursive = Control.FOCUS_BEHAVIOR_INHERITED if free else Control.FOCUS_BEHAVIOR_DISABLED

# an overlay closes itself with this: the focus goes back to where it was before it opened
func close_overlay(o: Control) -> void:
	if o.is_queued_for_deletion(): return
	var was = o.get_meta("focus_was", null)
	var on_top := o == top_overlay()
	o.queue_free()
	if not on_top: return
	hold_focus()
	if not (GameSettings.pad_mode or kbd_mode): return
	if is_instance_valid(was) and was.is_visible_in_tree() and not (was is BaseButton and was.disabled): was.grab_focus()
	else: focus_default()

func _first_focusable(n: Node) -> Control:
	for c in n.get_children():
		if c is Control and c.focus_mode == Control.FOCUS_ALL and c.is_visible_in_tree() and not (c is BaseButton and c.disabled):
			return c
		var f := _first_focusable(c)
		if f: return f
	return null

func toast(text: String, tone := "") -> void:
	var l := Kit.label(text, "Sub", true, HORIZONTAL_ALIGNMENT_CENTER)
	l.add_theme_color_override("font_color", Pal.BAD if tone == "bad" else Pal.GOLD_LIGHT)
	var p := Kit.panel("Shade", l)
	toast_box.add_child(p)
	p.modulate.a = 0
	var tw := create_tween()
	tw.tween_property(p, "modulate:a", 1.0, 0.15)
	tw.tween_interval(2.6)
	tw.tween_property(p, "modulate:a", 0.0, 0.4)
	tw.tween_callback(p.queue_free)

# ---------- input: the controller shortcuts of docs/controls.md ----------
func _input(e: InputEvent) -> void:
	if e is InputEventKey and e.pressed:
		if not kbd_mode and e.keycode in [KEY_UP, KEY_DOWN, KEY_LEFT, KEY_RIGHT, KEY_TAB]:
			kbd_mode = true
			if get_viewport().gui_get_focus_owner() == null:
				focus_default()
				get_viewport().set_input_as_handled()
	elif e is InputEventMouseButton and e.pressed:
		kbd_mode = false

func _unhandled_input(e: InputEvent) -> void:
	if busy:
		return
	var top := top_overlay()
	# whatever took the focus away (the button that had it is gone), the D-pad brings it back
	if GameSettings.pad_mode and (battle_node == null or top != null) and get_viewport().gui_get_focus_owner() == null \
			and ["ui_up", "ui_down", "ui_left", "ui_right"].any(func(a): return e.is_action_pressed(a)):
		focus_default()
		get_viewport().set_input_as_handled()
		return
	if guide.active():
		if guide.handle(e):
			get_viewport().set_input_as_handled()
		return
	if e.is_action_pressed("tow_settings"):
		if top is Settings: top.close()
		else: open_settings()
		get_viewport().set_input_as_handled()
		return
	if top:
		if e.is_action_pressed("ui_cancel") and top.has_method("close"):
			Kit.sfx("back")
			top.close()
			get_viewport().set_input_as_handled()
		elif top.has_method("handle") and top.handle(e):
			get_viewport().set_input_as_handled()
		return
	if battle_node != null:
		return   # the battle screen takes its own input (and opens the pause menu through open_pause)
	if screen == null:
		return
	var done := false
	if e.is_action_pressed("ui_cancel"):
		done = screen.on_back()
		if not done and screen.can_pause():
			open_pause(); done = true
	elif e.is_action_pressed("tow_main"):
		done = screen.on_main()
	elif e.is_action_pressed("tow_alt"):
		done = screen.on_alt()
	elif e.is_action_pressed("tow_inspect"):
		done = screen.on_info()
	elif e.is_action_pressed("tow_tab_prev"):
		done = screen.on_tab(-1)
	elif e.is_action_pressed("tow_tab_next"):
		done = screen.on_tab(1)
	if done:
		get_viewport().set_input_as_handled()

func _process(dt: float) -> void:
	_hold_panel_sync()
	# the right stick looks around (the map scrolls; 3D scenes turn a little)
	var v := Vector2.ZERO
	if Input.get_connected_joypads().size():
		v = Vector2(Input.get_joy_axis(0, JOY_AXIS_RIGHT_X), Input.get_joy_axis(0, JOY_AXIS_RIGHT_Y))
	if v.length() > 0.2 and screen and battle_node == null:
		screen.on_look(v, dt)
	# play time for Run history, in 5-second steps while a run is open and the window has focus
	if coop == null and not run.is_empty() and run.get("phase") != "over" and get_window().has_focus():
		_play_acc += dt
		if _play_acc >= 5.0:
			_play_acc -= 5.0
			chronicle.add_time(run.seed, 5)

# ---------- overlays ----------
func open_settings(tab := "") -> void:
	for c in overlays.get_children():
		if c is Settings: return
	var s := Settings.new(); s.main = self
	overlays.add_child(s)
	s.build(tab)
	focus_default()

func open_pause() -> void:
	if run.is_empty(): return
	for c in overlays.get_children():
		if c is Pause: return
	var p := Pause.new(); p.main = self
	overlays.add_child(p)
	p.build()
	focus_default()

func modal(title: String, body: Control, wide := 1100, tall := 0) -> Control:
	var m := Modal.new(); m.main = self
	overlays.add_child(m)
	m.build(title, body, wide, tall)
	focus_default()
	return m

# asks first, in a box of its own (ask.gd). from: the button that asks, or its screen
func ask(from: Node, o: Dictionary) -> Control:
	var a := Ask.new(); a.main = self
	overlays.add_child(a)
	a.build(from, o)
	focus_default()
	return a

func overlays_close_all() -> void:
	for c in overlays.get_children():
		c.queue_free()
		overlays.remove_child(c)

func overlays_close_modals() -> void:
	for c in overlays.get_children():
		if c is Modal: c.queue_free()

# the deck; with `take`, a building on offer that needs one of yours to go (deck_window.gd)
func show_pool(take := {}) -> void:
	for c in overlays.get_children():
		if c is DeckWindow: return
	var v := DeckWindow.new(); v.main = self
	overlays.add_child(v)
	v.build(take)
	focus_default()

# co-op: a teammate's deck and relics, to look at (team_deck.gd). From their name on the team strip, and in a battle from the button beside theirs
func show_team(p: int) -> void:
	if run.get("coop") == null or p == run.coop.me or p < 0 or p >= run.coop.n or deck_window() != null: return
	var v := TeamDeck.new(); v.main = self
	overlays.add_child(v)
	v.show_player(p)
	focus_default()

# what every faction and element bonus does (bonus_window.gd)
func show_bonuses() -> void:
	for c in overlays.get_children():
		if c is BonusWindow and not c.is_queued_for_deletion(): return
	var v := BonusWindow.new(); v.main = self
	overlays.add_child(v)
	v.build()
	focus_default()

func deck_window() -> Control:
	for c in overlays.get_children():
		if c is DeckWindow and not c.is_queued_for_deletion(): return c
	return null

# a relic on a shelf: its rule and, for one of a faction or element, what that bonus does
# brings: what it takes your count of its faction or element to (TagCounts.relic_brings)
func relic_sheet(id: String, brings := {}) -> Control:
	var r = Run.RELIC(id)
	var v := Kit.rule_sheet(Icons.relic(id, 192), r.name if r else id, Run.relicRule(id), run.get("coop") != null, func(px): return preload("res://godot/ui/core/relic_frame.gd").niche(id, px))
	var plan := Kit.relic_diagram(r.get("rule") if r else null, 20 if run.get("coop") != null else 30)
	if plan: v.add_child(plan)
	for tag in brings:
		var n := Kit.brought(tag, brings[tag], 30, true)
		if n:
			n.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
			v.add_child(n)
	for tag in brings:
		if brings[tag][1] < brings[tag][0]: continue   # the Singing Spire moved away from it: the count says so
		var line := TagCounts.bonus_line(tag, brings[tag])
		if line == "": continue
		var l := Kit.rich("[center]%s[/center]" % line, "InkRich")
		l.name = "Bonus" + tag
		l.add_theme_font_size_override("normal_font_size", 30); l.add_theme_font_size_override("bold_font_size", 30)
		v.add_child(l)
	return v

# a deck building where an upgrade is on offer: its sheet. seen: where you pick the one building (the Forge, the smith), with its old
# roll and numbers beside those it gets (UpgradeView.of). For the Oath of Three, with the least colour its new roll will have; in an Endless
# run one with a Perfect roll as it will be, a level higher from the start of each battle
func upgrade_sheet(p: Dictionary, seen := false) -> Control:
	var d = Run.defFor(p)
	if seen: return Kit.sheet(d, {"picture": pictures.picture(d), "level": starts_at(p), "mine": run, "change": UpgradeView.of(run, p)})
	if Run.levelsUp(run, p):
		var lv := starts_at(p) + 1
		return Kit.sheet(d, {"picture": pictures.picture(d), "level": lv, "mine": run, "title": "[color=#8a5a14][b]Starts battles at Lv %d[/b][/color]" % lv})
	var to := Run.upgradeRank(p)
	return Kit.sheet(d, {"picture": pictures.picture(d), "level": starts_at(p), "mine": run, "title": pool_title(p) if not Run.canUpgrade(p) else
		"[color=#%s][b]Rerolls to %s%s[/b][/color]" % [RollMark.INK[to].to_html(false), Run.CFG().rollRanks[to].name, " or better" if to < RollMark.HOLO else ""]})

# how the last upgrade nobody saw beforehand came out (the Oath of Three): once, over the screen that follows it
var _rerolls_seen := 0
func _show_rerolled() -> void:
	if run.is_empty() or battle_node != null or screen_name not in ["map", "offer"] or run.get("rerolled") == null or int(run.rerolled.n) == _rerolls_seen: return
	_rerolls_seen = int(run.rerolled.n)
	var w := RerollWindow.new(); w.main = self
	overlays.add_child(w)
	w.build(run.rerolled.list)
	focus_default()
func _rerolls_known() -> void:
	_rerolls_seen = int(run.rerolled.n) if run.get("rerolled") != null else 0
	_loop_seen = Run.loopOf(run)

# an Endless run's next loop, when its map first shows
var _loop_seen := 1
func _show_loop() -> void:
	if run.is_empty() or screen_name != "map" or Run.loopOf(run) <= _loop_seen: return
	_loop_seen = Run.loopOf(run)
	var w := LoopBanner.new(); w.main = self
	overlays.add_child(w)
	w.build(run)
	focus_default()

# a unique building on this shelf, the first time it shows (unique_reveal.gd): after the relic or prize that is picked before it, and after
# what the Guide has to say about the screen. Solo keeps in the save that you saw it; in co-op, where the run is the host's, this window does
var _unique_seen := ""
func _show_unique() -> void:
	var on = _unique_shelf()
	if on == null: return
	while guide.active() and is_instance_valid(screen) and _unique_shelf() == on: await get_tree().process_frame
	on = _unique_shelf()
	if on == null: return
	_unique_seen = _run_key()
	on.unique_seen = true
	save_run()
	if instant: return
	var w := UniqueReveal.new(); w.main = self
	overlays.add_child(w)
	w.build(GD.DEF[run.unique])
	focus_default()
func _unique_shelf():
	if run.is_empty() or battle_node != null or screen_name not in ["offer", "shop"] or run.get("unique") == null or _unique_seen == _run_key(): return null
	var o = run.get(screen_name)
	if o == null or o.get("unique") == null or o.get("unique_seen", false) or o.get("prize") != null or o.get("boons") != null or o.get("relics") != null and not o.relics.is_empty(): return null
	return o
# Random was picked: who it became, as the starting shop opens (in co-op on the copy of whoever picked it)
var _drew := false
func _show_drawn() -> void:
	var drew := func() -> bool: return screen_name == "start_shop" and not run.is_empty() and (coop.my_leader == Run.RANDOM and not coop.draw_seen if coop != null else _drew)
	if not drew.call(): return
	while guide.active() and is_instance_valid(screen) and drew.call(): await get_tree().process_frame
	if not drew.call(): return
	if coop != null: coop.draw_seen = true
	_drew = false
	if instant: return
	var w := UniqueReveal.new(); w.main = self
	overlays.add_child(w)
	w.build_commander(Run.commander(run))
	focus_default()
func _run_key() -> String:
	return "%s/%s" % [str(run.get("seed")), str(run.get("unique"))]

# the level one of your buildings, or one on offer (null), arrives at in battle: what your commander adds, and its upgrades in a
# run from when those were levels
func starts_at(p = null, of = null) -> int:   # of: a teammate's run (coop.gd seen), yours if left out
	return 1 + Run.headOf(p) + Run.arriveUp(run if of == null else of)

func pool_title(p = null, of = null) -> String:
	return "[color=#8a5a14][b]Starts at level %d[/b][/color]" % starts_at(p, of) if starts_at(p, of) > 1 else ""

# ---------- the run: saving ----------
func save_run() -> void:
	if run.is_empty() or run.get("coop") != null: return   # a co-op run lives on the host's copy, which saves it (coop_session.gd); its end leaves your own run alone
	if run.phase == "over" and not Run.canGoOn(run):   # a won one stays until another begins: it can still go on in Endless
		SteamService.delete_file("run")
		return
	SteamService.save_file("run", JSON.stringify(run))

func load_saved() -> Dictionary:
	var txt: String = SteamService.load_file("run")
	if txt == "": return {}
	# Pathfinder's Chalk became Skyhook Charm and Ferryman's Coin became Mixed Ranks Pennant
	txt = txt.replace("\"r_chalk\"", "\"r_skyhook\"").replace("\"r_ferryman\"", "\"r_pennant\"")
	var r = JSON.parse_string(txt)
	if typeof(r) != TYPE_DICTIONARY or r.get("phase") == null or r.get("map") == null:
		return {}
	var seen := {}
	var rel := []
	for id in r.get("relics", []):
		if not seen.has(id):
			seen[id] = true; rel.append(id)
	r.relics = rel
	r = RunSave.fromSave(RunSave.dropLostRelics(r))
	RunSave.upgradeSave(r)   # a save from the old starting draft opens the starting shop
	if not EchoStore.on: EchoStore.clear_run(r)
	if not EchoStore.on or r.get("journal") != null and r.journal.v != EchoStore.rules_version(): r.erase("journal")   # begun under other rules
	return r

func saved_summary() -> Dictionary:
	var s := load_saved()
	if s.is_empty() or s.phase == "over" and not Run.canGoOn(s): return {}
	return s

# the saved run in a few words: "saved run: 2 of 3 lives, 4 wins"
func saved_line(s: Dictionary) -> String:
	var lives := "%d of %d lives" % [int(s.lives), int(Run.CFG().lives)]
	if Run.canGoOn(s): return "run won: %s" % lives
	if Run.endless(s): return "Endless run: floor %d, %s" % [Run.floorsReached(s), lives]
	var won := int(s.get("battles", {}).get("won", 0))
	return "saved run: %s, %d %s" % [lives, won, "win" if won == 1 else "wins"]

# ---------- the run: starting, continuing, routing ----------
# the New run buttons: first who leads it and how hard it is. A run that is still saved would go, so it asks before that
func start_new(sure := false) -> void:
	var s := {} if sure else saved_summary()
	if s.is_empty(): show_screen("commander")
	else: ask(screen, {"title": "Start a new run?", "text": "You won't be able to continue this run in Endless. The win still counts." if Run.canGoOn(s) else "This will delete your %s." % saved_line(s), "yes": "Start new run", "do": start_new.bind(true)})

func begin(leader: String, tier: int, without_end := false) -> void:
	progress.choose(leader, tier, without_end)
	_drew = leader == Run.RANDOM
	new_run(tier, Run.drawn(leader, progress.can_lead(0 if without_end else tier)), without_end)

func new_run(tier := 0, leader = null, without_end := false) -> void:
	var seed_v := randi() % 1000000000
	run = Run.newRun(seed_v, 0 if without_end else tier, leader, without_end)
	if EchoStore.on: Journal.begin(run, EchoStore.rules_version())
	_rerolls_known()
	sel_node = null
	BattleCtl.new_game()
	chronicle.start_run(run)
	GameAudio.ui("chime")
	go()

func continue_run() -> void:
	var r := load_saved()
	if r.is_empty():
		show_screen("title")
		return
	run = r
	_rerolls_known()
	sel_node = null
	var node = Run.node(run, run.at)
	var loadout: Array = []
	if Run.settleReload(run):
		Journal.battle(run, node, null, false, false)
		chronicle.record_battle(run, node, false, "reload", loadout)
		beaten = "You left the battle"
		save_run()
	go()

# the end screen's Continue in Endless. In co-op it is this player's word, and a second press takes it back
func go_on() -> void:
	if coop != null:
		coop.go_on(not run.coop.more[run.coop.me]); return
	var ok := Run.goOn(run)
	if ok: chronicle.go_on(run)
	act(ok)

func to_title() -> void:
	if coop != null:
		coop_leave(); return
	if not run.is_empty():
		save_run()
	run = {}
	hud.visible = false
	show_screen("title")

# one action through the rules; false: refused (the HUD is refreshed and the screen stays)
func act(ok: bool) -> void:
	if not ok:
		GameAudio.ui("deny")
		if hud.visible: hud.refresh(run)
		return
	go()

# one action on this player's run, by name (the screens' buttons): solo runs go through Run's rules here, co-op runs go
# to the host (the answer comes back as a new view)
func run_act(name: String, args: Array = []) -> void:
	# the same button is back under the pointer at once after a refresh in place: a double click must not take two
	if not instant and Time.get_ticks_msec() - _refreshed_at < 250: return
	_send(name, args)

func _send(name: String, args: Array) -> void:
	_acted = true
	if coop != null:
		if not coop.act(name, args): GameAudio.ui("deny")
		return
	act(Coop.run_action(run, name, args))

# the screen of each of a run's phases; any other is the map
const PHASES := {"start-shop": "start_shop", "reward": "offer", "shop": "shop", "event": "event", "upgrade": "anvil", "over": "end"}

# on to whatever the run stands at
func go() -> void:
	if run.is_empty():
		show_screen("title"); return
	if coop != null:
		_coop_go(); return
	if run.phase == "map":
		assign_echoes()
	scout_echoes()
	save_run()
	progress.reached(run)
	match run.phase:
		"loadout": to_battle()
		"over":
			chronicle.end_run(run)
			show_screen("end", {"opened": progress.beat(run)})
		_: show_screen(PHASES.get(run.phase, "map"))
	_earned(achievements.look(chronicle.store, run))

# achievements that are new. before: they were earned before there were any
func _earned(ids: Array, before := false) -> void:
	achievement_note.add(ids.filter(func(id): return not SteamService.shows_achievement(id)), before)

# co-op: each player's copy looks at their own part. b: the battle just fought (chronicle.gd battle_summary), or null
func _earned_coop(b = null) -> void:
	if not run.is_empty() and run.get("coop") != null: _earned(achievements.look_coop(run, b))

# Echoes: the normal battle stops you can reach next may get an Echo instead of the AI, decided once
# per stop; floor 1 is always the AI (owner's decision: "AI first floor")
func assign_echoes() -> void:
	if not EchoStore.on: return
	_name_echoes()
	var taken: Array = run.get("echoesMet", []).duplicate() if run.get("echoesMet") != null else []
	for row in run.map.floors:
		for n in row:
			if n.get("echo") != null: taken.append(n.echo.id)
	for id in Run.reachable(run):
		var n = Run.node(run, id)
		if not EchoStore.can_meet(run, n) or n.get("echoTried", false):
			continue
		n.echoTried = true
		var info := {"floor": int(n.floor), "strength": EchoStore.strength(run), "run_seed": int(run.seed), "taken": taken,
			"seed": hash([int(run.seed), int(n.id)])}
		var ec = echo_store.find_echo(info)
		if ec != null:
			n.echo = EchoStore.for_node(ec)
			taken.append(ec.id)
	echo_store.flush_queue()

# the Echoes on the map go by what their players are called on Steam now; one player's (a Steam ID as a text) when Steam has only just told
# us, and then on the screen that shows it too
func _name_echoes(owner := "") -> void:
	if run.is_empty() or run.get("map") == null: return
	for row in run.map.floors:
		for n in row:
			if n.get("echo") == null or n.echo.get("owner") == null or owner != "" and str(n.echo.owner) != owner: continue
			var called: String = echo_store.name_for(str(n.echo.owner))
			if called != EchoStore.NOBODY: n.echo.name = called
			if owner == "": continue
			if battle_node != null and battle_node.ctl != null and battle_node.ctl.st.get("echo") != null and str(battle_node.ctl.st.echo.get("owner")) == owner:
				battle_node.ctl.st.echo.name = n.echo.name
				battle_node.hud.refresh()
			elif screen_name == "map" and sel_node != null and int(sel_node) == int(n.id): screen._open_sheet()

# other players' Echoes for the next two floors are fetched and checked while you play
func scout_echoes() -> void:
	if not EchoStore.on or coop != null or run.is_empty() or run.phase == "over": return
	var here: int = int(Run.node(run, run.at).floor) if run.at != null else -1
	var floors := range(maxi(1, here + 1), mini(here + 3, run.map.floors.size())).filter(func(f): return run.map.floors[f].any(func(n): return n.type == "battle"))
	echo_store.scout({"strength": EchoStore.strength(run), "run_seed": int(run.seed), "taken": run.get("echoesMet", []) if run.get("echoesMet") != null else [], "seed": int(run.seed)}, floors)

func ask_report(from: Node, owner: String, done := Callable()) -> void:
	ask(from, {"title": "Hide this player?", "text": "You won't meet their bases again.", "yes": "Hide player", "do": func():
		if done.is_valid(): done.call()
		report_echo(owner)})

# Report: this player's Echoes never come up again on this device, and the enemy that was there all along takes the stop back
func report_echo(owner: String) -> void:
	echo_store.hide_player(owner)
	for row in run.map.floors:
		for n in row:
			if n.get("echo") != null and str(n.echo.get("owner", "")) == owner and not (run.phase == "loadout" and run.at != null and int(n.id) == int(run.at)): n.erase("echo")
	if battle_node != null: return   # its button says so
	toast("You won't face this player again.")
	save_run()
	show_screen("map")

# every battle brings every copy you own, so a fight opens straight on its build phase (Evan, 2026-12-21: "No limit")
func to_battle() -> void:
	if coop != null:
		show_screen("coop_wait")   # before the ready goes out: the last player's opens the battle at once
		if run.coop.ready[run.coop.me]: return
	start_battle(run.pool.map(func(p): return p.key))

func start_battle(keys: Array) -> void:
	if coop != null:   # co-op: this player is ready; the host starts the battle when everyone is ready
		_send("ready", [keys])   # the game's own step, not a tap: never taken for a double click
		return
	var s = Run.battleSetup(run, keys)
	if s == null:
		GameAudio.ui("deny")
		return
	var n = Run.node(run, run.at)
	var rec := EchoStore.begin({"run_seed": int(run.seed), "node_id": int(n.id), "floor": int(n.floor), "type": n.type,
		"tier": s.enemy.get("tier"), "strength": EchoStore.strength(run), "training": false}, s)
	save_run()   # inBattle is set: leaving now counts as a loss on Continue
	_battle_info = {"node": n, "shares": EchoStore.shares(run, n), "loadout": s.playerIds.duplicate(), "rec": rec}
	if force_standin:
		GameAudio.music(_battle_tune())
		show_screen("standin", {"setup": s})
	else:
		_open_battle()
		battle_node.start(s, {"record": rec, "music": _battle_tune()})

func _battle_tune() -> String:
	var n = Run.node(run, run.at) if not run.is_empty() else null
	return "boss" if n != null and n.type == "boss" else "battle"

# the battle screen takes the window; the caller starts it
func _open_battle() -> void:
	battle_node = (load(BATTLE_SCENE) as PackedScene).instantiate()
	battle_node.shell = self
	hud.visible = false
	team_strip.visible = false
	overlays_close_all()
	if screen:
		screen.leave()
		screen.queue_free(); screen = null
	screen_name = "battle"
	stage.hide_stage()
	_battle_layers(true)
	battle_holder.add_child(battle_node)
	battle_node.finished.connect(_on_battle_finished, CONNECT_ONE_SHOT)
	battle_node.guide_screen.connect(func(g: String): guide.on_screen(g))
	battle_node.set_access(battle_access())

# and gives it back
func _shut_battle() -> void:
	if battle_node == null: return
	battle_node.queue_free()
	battle_node = null
	_battle_layers(false)
	overlays_close_all()
	guide.on_screen("")

# while the battle screen shows, the run screens' layer steps aside: their screens, HUD and vignette hide, and the
# layer moves above the battle HUD so the pause menu, Settings, toasts and the Guide draw over the battle
func _battle_layers(on: bool) -> void:
	ui.layer = 20 if on else 5
	holder.visible = not on
	var vig := root.get_node_or_null("Vignette")
	if vig: vig.visible = not on

# the Accessibility options (docs/accessibility.md) in the battle screen's own words (battle_screen.set_access)
func battle_access() -> Dictionary:
	return {"calm": GameSettings.calm(), "battle_speed": GameSettings.battle_speed(), "text": GameSettings.text_scale(),
		"bars": GameSettings.bar_scale(), "colorblind": GameSettings.access.colors == "safe"}

# true while something of the shell is over the battle (the pause menu, Settings, a Guide note): the battle waits
func holds_battle() -> bool:
	return coop.held() if coop != null else overlays.get_child_count() > 0   # a co-op battle goes on for everyone, or waits for everyone

func _note_beaten() -> void:
	beaten = battle_node.ctl.report().beat_short if battle_node != null and battle_node.ctl != null and not battle_node.ctl.st.is_empty() else ""

# the battle screen (or the stand-in) is done: the rules settle it, the Echo is kept, Run history notes it
func _on_battle_finished(won: bool, record = null) -> void:
	_note_beaten()
	if coop != null:
		_coop_battle_done(); return
	var how := ""
	if battle_node != null:
		if battle_node.ctl != null and battle_node.ctl.st.get("quit", false): how = "quit"
	_shut_battle()
	var info := _battle_info
	_battle_info = {}
	var rec = record if typeof(record) == TYPE_DICTIONARY and not record.is_empty() else info.get("rec")
	# the battle screen's numbers for Run history ride on the record; Echoes don't keep them
	var summary = null
	if typeof(rec) == TYPE_DICTIONARY and rec.has("summary"):
		summary = rec.summary
		rec.erase("summary")
	if not Run.finishBattle(run, won):
		go(); return
	var done = EchoStore.finish(rec, won) if how == "" else null
	if done != null and EchoStore.on and info.get("shares", false):
		done.file = Journal.file(run, info.node, done, EchoStore.rules_version())
		echo_store.upload(done)
	Journal.battle(run, info.get("node", {}), rec if done != null else null, won, how == "")
	var crec = rec
	if summary != null:
		crec = {"rounds": rec.get("rounds", []) if typeof(rec) == TYPE_DICTIONARY else [], "summary": summary}
	chronicle.record_battle(run, info.get("node", {}), won, how, info.get("loadout", []), crec)
	go()

# the stand-in's way out
func finish_standin(won: bool) -> void:
	if coop != null:
		_coop_battle_info = {}
		coop.settle_battle(won); return
	_on_battle_finished(won, null)

# leaving a run battle counts as a loss (owner's decision): the battle screen ends the battle as a quit and shows its
# report, whose Continue comes back through _on_battle_finished; the stand-in has no report
func quit_battle() -> void:
	if coop != null:   # quitting a co-op battle leaves the room
		coop_leave(); return
	if battle_node != null:
		overlays_close_all()
		battle_node.quit_from_shell()
	else:
		_on_battle_finished(false, null)

func travel(id) -> void:
	if busy: return
	if coop != null:   # co-op: a vote, not a move (Evan: "a random roll weighted by number of votes"); voting again for it takes the vote back
		var c: Dictionary = run.coop
		run_act("unvote" if c.votes[c.me] != null and int(c.votes[c.me]) == int(id) else "vote", [int(id)])
		return
	var ok := [false]
	busy = true
	var go2 := func():
		if ok[0]: return
		ok[0] = true
		busy = false
		sel_node = null
		var went := Run.travel(run, id)
		if went: Journal.note(run, ["go", int(id)])
		act(went)
	if screen.has_method("walk") and not (GameSettings.calm() or instant) and screen.walk(id, go2):
		GameAudio.ui("whoosh")
		await get_tree().create_timer(1.5).timeout
		go2.call()
	else:
		go2.call()

func quit_game() -> void:
	save_run()
	_close()

# closing the window in a co-op room says goodbye first, or the others would wait 15 seconds to hear of it
func _close() -> void:
	if coop != null:
		coop.leave()
		await get_tree().create_timer(0.4).timeout
	get_tree().quit()

func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_CLOSE_REQUEST: _close()

# ---------- co-op ----------
# a new room for this copy (the co-op screen hosts or joins with it)
func coop_open() -> CoopSession:
	if coop != null:
		return coop
	coop = CoopSession.new()
	coop.name = "Coop"
	add_child(coop)
	coop.view_changed.connect(_coop_view)
	coop.battle_started.connect(_coop_battle)
	coop.ended.connect(_coop_ended)
	coop.failed.connect(_coop_failed)
	coop.saved.connect(_coop_saved)
	coop.hold_changed.connect(_hold_panel_sync)
	coop.save_failed.connect(func(): toast("The run couldn't be saved.", "bad"))
	run = {}
	return coop

# leaving the room: the host's leaving closes it for everyone; anyone else's part plays on by itself
func coop_leave() -> void:
	if coop != null:
		coop.leave()

# Play again on the end screen: back to the room with the same team, to pick commanders for a new run
func coop_again() -> void:
	if coop == null or not coop.run_over(): return
	_coop_clear()
	GameSettings.forget_room()
	coop.play_again()
	show_screen("coop")

# a small word in the top bar each time the host's computer has saved the run
func _coop_saved() -> void:
	if battle_node != null or screen_name == "coop": return
	var was := hud.get_node_or_null("SavedNote")
	if was != null: was.free()
	var l := Kit.label("Saved", "Sub")
	l.name = "SavedNote"
	l.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	l.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	l.offset_right = -220; l.offset_left = -220; l.offset_top = 14; l.offset_bottom = 96
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	hud.add_child(l)
	var tw := l.create_tween()
	tw.tween_interval(1.8)
	tw.tween_property(l, "modulate:a", 0.0, 0.4)
	tw.tween_callback(l.queue_free)

func _coop_failed(text: String) -> void:
	if not _rejoin.is_empty():
		_rejoin_later(text); return
	_coop_drop()
	show_screen("coop", {"error": text})

func _coop_ended(text: String) -> void:
	if not _rejoin.is_empty() and text != "":
		_rejoin_later(text); return
	if coop.lost and text != "" and not coop.joined.is_empty():
		_rejoin = coop.joined.merged({"until": Time.get_ticks_msec() + REJOIN_FOR, "host": str(run.coop.names[0]), "saved": coop.would_resume() != ""})
		_coop_drop()
		show_screen("coop")
		_rejoin_now(); return
	if text != "": GameSettings.forget_room()   # the host closed the room: nothing to go back to
	var was_run := not run.is_empty()
	if text != "" and was_run and run.phase == "over":   # the host is gone, but the run was over: how it went stays up
		var was := run
		var what := beaten
		_coop_drop()
		run = was; beaten = what
		if screen_name == "end" and is_instance_valid(screen): screen.refresh_team()
		else: show_screen("end")
		toast(_by_name(text, was), "bad")
		return
	if was_run and text != "": text = _by_name(text, run) + ("" if "saved" in text else " The run is over.")
	_coop_drop()
	if was_run:
		show_screen("title")
		if text != "": toast(text, "bad")
	else:   # left or lost the room before the run started: back to hosting and joining
		show_screen("coop", {"error": text})

# ---------- getting back into a run ----------
# A guest whose connection breaks joins the same room again by itself for a while; later the co-op screen offers it (Rejoin). The host's copy
# knows whose seat it is (net_room.gd), and the run goes on from where the team is (coop_session.gd)
const REJOIN_FOR := 60000          # ms
var _rejoin := {}                  # {kind, to, name, until, host, saved} while trying
var _catching := false             # playing a battle through to where the others are
var _hold: HoldPanel = null

func catching_up() -> bool: return _catching
func getting_back() -> bool: return not _rejoin.is_empty() or _catching or coop != null and coop.host_quiet

# the panel lies over the game while the team waits for somebody, or this copy is getting back in
func _hold_panel_sync() -> void:
	var on: bool = getting_back() or coop != null and coop.held()
	if not on:
		if is_instance_valid(_hold): close_overlay(_hold)
		_hold = null; return
	if is_instance_valid(_hold) and not _hold.is_queued_for_deletion():
		_hold.refresh(); return
	_hold = HoldPanel.new(); _hold.main = self
	overlays.add_child(_hold)
	_hold.build()
	focus_default()

# joins the room of the run this copy was in last
func rejoin() -> void:
	var last: Dictionary = GameSettings.coop.get("last", {})
	if last.is_empty() or coop != null: return
	_rejoin = last.merged({"until": 0, "saved": false})
	_rejoin_now()

func _rejoin_now() -> void:
	if _rejoin.is_empty() or coop != null: return
	var s := coop_open()
	if _rejoin.kind == "steam": s.join_steam_lobby(_rejoin.name, int(_rejoin.to))
	else: s.join_enet(_rejoin.name, _rejoin.to)

func _rejoin_later(text: String) -> void:
	_coop_drop()
	if "is gone" in text or "version" in text or "closed" in text or Time.get_ticks_msec() > int(_rejoin.until):
		var says := "Couldn't rejoin %s." % _rejoin.host
		if _rejoin.saved: says += " The run is saved on %s's computer." % _rejoin.host
		if "is gone" in text or "closed" in text: GameSettings.forget_room()
		_rejoin = {}
		show_screen("coop", {"error": text if "version" in text else says}); return
	await get_tree().create_timer(2.0).timeout
	_rejoin_now()

func stop_rejoining() -> void:
	_rejoin = {}
	_coop_drop()
	show_screen("coop")

# "The host closed the room.", with the host's name
static func _by_name(text: String, r: Dictionary) -> String:
	return text.replace("The host", "the host").replace("the host", str(r.coop.names[0]))

func _coop_drop() -> void:
	if coop != null:
		coop.queue_free()
		coop = null
	_shut_battle()
	_coop_clear()

# nothing of a co-op run stays behind for the next one
func _coop_clear() -> void:
	_catching = false
	_coop_node = null
	_coop_battle_info = {}   # left in the middle of a battle: the next room's run must not wait for it to end
	run = {}
	beaten = ""
	sel_node = null
	_coop_sig = 0
	_rolled = 0
	_rolling = 0
	hud.visible = false
	team_strip.visible = false

# a new view of the co-op run: redraw only when this player's own part changed, or on the waiting screens, which show
# the team; the map just updates its votes
func _coop_view(v: Dictionary) -> void:
	var first := run.is_empty()
	var was = run.get("event")
	var c: Dictionary = v.coop
	if not first and c.phase != "over":
		for p in c.n:
			if p < run.coop.n and c.away[p] != run.coop.away[p] and p != c.me: _team_says(("The AI is playing for %s." if c.away[p] else "%s is back.") % c.names[p], p)
			if p < run.coop.n and c.uniques[p] != null and run.coop.uniques[p] == null and p != c.me: _team_says("%s found %s" % [c.names[p], GD.DEF[c.uniques[p]].name], p)
	run = v
	progress.reached(run)
	if battle_node == null and _coop_battle_info.is_empty(): _earned_coop()   # a battle or its report is up: after it
	if first:
		_rejoin = {}
		if not coop.is_host and (c.phase != "over" or Run.canGoOn(run)): GameSettings.coop.last = coop.joined.merged({"host": str(c.names[0])}); GameSettings.save()
	if c.phase == "over" and not Run.canGoOn(run): GameSettings.forget_room()
	if first: _rerolls_known()
	if was != null and v.event == null and c.get("no") != null and c.no.at == v.at and c.no.by != c.me and Run.EVENT(was.get("id")) != null and Run.EVENT(was.id).get("team", false):
		toast(c.names[c.no.by] + " turned it down")
	var own := v.duplicate()
	own.erase("coop"); own.erase("log"); own.erase("map")
	own.pool = own.pool.map(func(e): var x: Dictionary = e.duplicate(); x.erase("at"); return x)   # moving buildings about redraws nothing
	var sig := hash([own, c.phase, c.ready[c.me], c.votes[c.me]])
	var old := _coop_sig
	_coop_sig = sig
	var roll = c.get("roll")
	var news: bool = roll != null and int(roll.step) != _rolled
	if news: _rolled = int(roll.step)
	if _rolling: return
	if news and screen_name == "map" and is_instance_valid(screen) and not instant and battle_node == null:
		_play_roll(c); return
	team_strip.show_for(self)
	get_tree().call_group(TeamCounts.GROUP, "refresh", run)   # a partner bought or sold: their counts change where they stand
	if deck_window() is TeamDeck: deck_window().refresh()   # and so does their deck
	if battle_node != null or not _coop_battle_info.is_empty():
		return   # a battle or its report is up: the next screen comes after Continue
	if screen_name == "end" and not first and c.phase == "over" and is_instance_valid(screen): screen.refresh_team()
	elif first or old != sig or screen_name in ["coop_wait", "coop"]:
		go()
	elif screen_name == "map" and screen.has_method("refresh_votes"):
		screen.refresh_votes()
		hud.refresh(run)
	elif hud.visible:
		hud.refresh(run)

# The AI took over for a teammate, or they are back (Evan, 2026-12-24, asked whether co-op should tell you when a friend drops out mid-battle:
# "Yes, tell players"). In a battle the line stands under the round, clear of the fight
func _team_says(text: String, p: int) -> void:
	if _fighting(): battle_node.hud.tell(text, Coop.color(p))
	else: toast(text)

func _fighting() -> bool:
	return battle_node != null and battle_node.ctl.st.get("phase", "over") != "over"

# the vote is in: the map shows which stop the roll picked before the team is there
func _play_roll(c: Dictionary) -> void:
	_rolling = int(c.roll.step)
	var mine := _rolling
	var now := run
	run = run.merged({"coop": c.merged({"phase": "vote", "votes": c.roll.votes, "done": c.votes.map(func(_v): return true)}, true)}, true)
	team_strip.show_for(self)   # everyone has voted
	run = now
	var sec: float = screen.show_roll(c)
	sel_node = null
	busy = true
	if sec > 0: await get_tree().create_timer(sec).timeout
	if _rolling != mine: return   # the room closed meanwhile
	_rolling = 0
	busy = false
	go()

func _coop_go() -> void:
	var c: Dictionary = run.coop
	if c.phase == "loadout":
		to_battle(); return
	if c.phase == "battle":
		show_screen("coop_wait"); return
	show_screen(PHASES.get(run.phase, "map"))

# the host says the battle starts: everyone fights it on their own battle screen, kept in step by the session
func _coop_battle(setup: Dictionary, info: Dictionary) -> void:
	_coop_battle_info = info
	_catching = false   # the battle it was still catching up with is over, and this is the next
	beaten = ""
	if force_standin:
		GameAudio.music(_battle_tune())
		if info.host:
			show_screen("standin", {"setup": setup})
		else:
			coop.battle_closed()   # the host settles the stand-in battle; the result comes as a view
			_coop_battle_info = {}
			show_screen("coop_wait")
		return
	var state := {}
	if info.get("late", false):   # back in the middle of it
		_catching = true
		var c := BattleCtl.new()
		c.me = 2 * int(info.p)
		var s := coop
		state = await s.catch_up(setup, c)
		if not is_instance_valid(s) or s != coop or info != _coop_battle_info: return
		_catching = false
		if state.is_empty():   # it ended meanwhile
			coop.battle_closed()
			_coop_battle_info = {}
			go(); return
	_open_battle()
	_coop_node = Run.node(run, run.at)
	battle_node.ctl.me = 2 * int(info.p)
	battle_node.ctl.coop_names = coop.battle_names()   # before the first drawing, or your partner is "Player 2" until something changes
	battle_node.start(setup, {"music": _battle_tune(), "state": state})
	coop.attach(battle_node.ctl)

func _coop_battle_done() -> void:
	var b = null
	if battle_node != null and _coop_node != null and not run.is_empty():
		b = Chronicle.battle_summary(_coop_node, battle_node.ctl.won(), "", [], {"summary": battle_node.summary()})
	_coop_node = null
	_shut_battle()
	_coop_battle_info = {}
	_earned_coop(b)
	if coop != null:
		coop.battle_closed()
	go()

# ---------- Steam invites ----------
# A friend's invite shows in the game (Steam's own notice needs its overlay); one accepted in Steam's window, or "Join
# game" in its friends list, joins at once; so does starting the game from an invite ("+connect_lobby <id>")
var _invite := {}                  # the newest invite not answered yet: {lobby, name, at}
var _invite_card: Control = null

func _watch_steam_invites() -> void:
	var api = SteamService.api()
	if api == null:
		return
	api.lobby_invite.connect(func(friend, lobby, game):
		if int(game) & 0xFFFFFF == SteamService.APP_ID: _invited(int(lobby), str(api.getFriendPersonaName(friend))))
	api.join_requested.connect(func(lobby, friend): steam_join(int(lobby), str(api.getFriendPersonaName(friend))))
	api.join_game_requested.connect(func(friend, line):
		var lobby: int = SteamService.lobby_in(line)
		if lobby != 0: steam_join(lobby, str(api.getFriendPersonaName(friend))))
	var at_start: int = SteamService.launch_lobby()
	if at_start != 0:
		steam_join.call_deferred(at_start)

func _invited(lobby: int, who: String) -> void:
	if coop != null and (coop.started or coop.steam_lobby() == lobby): return
	_invite = {"lobby": lobby, "name": who, "at": Time.get_ticks_msec()}
	if battle_node != null: toast("%s invites you to co-op. You can join after this battle." % who)
	if is_instance_valid(_invite_card): _invite_card.queue_free()
	_show_invite()

# shows the waiting invite where it can be answered: not over a battle or the opening, which end in another screen
func _show_invite() -> void:
	if _invite.is_empty() or battle_node != null or screen_name in ["muster", "standin"]: return
	if is_instance_valid(_invite_card) and not _invite_card.is_queued_for_deletion(): return
	if coop != null and coop.started or Time.get_ticks_msec() - int(_invite.at) > 600000:
		_invite = {}; return
	var lobby: int = _invite.lobby
	var body := Kit.vbox(16)
	if not run.is_empty() and run.get("coop") == null: body.add_child(Kit.label("Your run is saved.", "Ink", false, HORIZONTAL_ALIGNMENT_CENTER))
	var b := Kit.btn("Join", "gold", func(): steam_join(lobby))
	b.name = "JoinInvite"
	b.custom_minimum_size = Vector2(360, 76)
	b.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	body.add_child(b)
	_invite_card = modal("%s invites you to co-op" % _invite.name, body, 900, 150)
	_invite_card.closed.connect(func(): _invite = {})
	if GameSettings.pad_mode or kbd_mode: b.grab_focus()

func steam_join(lobby: int, who := "A friend") -> void:
	if coop != null and coop.started:
		toast("Leave this co-op run first to join another.", "bad"); return
	if battle_node != null:
		_invited(lobby, who); return
	_invite = {}
	if coop != null:   # waiting in a room of your own: out of it, then into theirs
		if coop.steam_lobby() == lobby: return
		coop.ended.disconnect(_coop_ended)
		coop.leave()
		_coop_drop()
		await get_tree().create_timer(0.5).timeout   # the room says goodbye first (net_room.gd close)
		if coop != null: return
	if not run.is_empty():
		save_run()
		run = {}
	show_screen("coop", {"steam_lobby": lobby})
