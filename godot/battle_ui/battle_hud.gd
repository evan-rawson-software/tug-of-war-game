# The battle screen's HUD, laid out as an RTS (Evan, 2026-12-19: "Make the godot version more of an rts style interface
# in general", "warcraft 3 vibes", and the "Bottom console" layout he picked). The 3D battlefield fills the screen above
# one ornate console along the bottom:
#   left    the map of the lane (minimap.gd): towers, your base, units as dots, the camera's view; click to look there
#   middle  what is selected: a live 3D portrait of its model (portrait.gd), its name, level, stats, abilities,
#           statuses and upgrade paths; with nothing selected, the Bonuses and Scouting pages
#   right   the command card: a 4×3 grid of square buttons, each with its hotkey: the loadout's buildings (1 to 8),
#           Gold mine (G), Tower (T), Start round (F); for a selected building Upgrade (U), Path A (A), Path B (D),
#           Sell (S), Cancel (Esc); while placing Turn (R) and Cancel; in combat the speeds (1, 2, 4), Speed (T), Next
#           unit (X). Hovering a button shows a tooltip over the card, as RTS command cards do.
# Along the top: Menu at the left, both towers' life either side of the round and its timer (overtime under it), and
# gold with income at the right like an RTS's resources. A status line over the console says what to do next.
# Everything the old HUD showed is still here; the look is the painted kit's (paint_rts.py: carved wood in bronze and
# gold with riveted iron corners, stone-and-gold slabs).
#
# Node names stay fixed for the Guide (src/tutorial-steps.js targets) and the tests: TowerYou, TowerFoe, RoundPlaque,
# RoundTimer, Gold, GoldMine, TowerUpgrade, Shelf (the command card's grid), Strip, Details, PathA, PathB, Upgrade,
# Sell, Turn, Deselect, CancelPlacing, Bonuses, Scouting, Tabs, StartRound, Speed, Quit, UnitCard, Minimap, Portrait.
extends CanvasLayer

const UI := preload("res://godot/battle_ui/ui_skin.gd")
const P := preload("res://godot/ui/theme/palette.gd")
const GD := preload("res://godot/sim/game_data.gd")
const Sim := preload("res://godot/sim/sim.gd")
const Overlay := preload("res://godot/battle/battle_overlay.gd")
const Minimap := preload("res://godot/battle_ui/minimap.gd")
const Portrait := preload("res://godot/battle_ui/portrait.gd")

signal quit_confirmed
signal start_round_pressed
signal card_pressed(id: String)
signal place_pressed

const FCOL := {"Humans": "#3F6FB5", "Dwarves": "#A8742A", "Elves": "#2E8B57", "Orcs": "#8A4B2A", "Undead": "#6B5B95", "Demons": "#A12F3B"}
const RCOL := {"Bronze": "#D29A63", "Silver": "#C9CDD6", "Gold": "#E8B84F"}
# the console's sizes (design pixels, scaled by UI.k): the side wings stand taller than the middle, as RTS consoles do
const SIDE_H := 250.0
const MID_H := 204.0
const LEFT_W := 330.0
const RIGHT_W := 338.0
const CELL := 66.0
const GAP := 6.0
# the unit statuses the console lists: field on the unit, name, colour, what it means (docs/unit-abilities.md)
const STATUS := [
	["tauntT", "Challenged", "#9FD8F5", "Must fight the Winterguard Knight that challenged it."],
	["howlT", "Howl", "#6fc0ff", "Boosted by a Frost Wolf's howl."],
	["bristleT", "Bristling", "#dfe6ee", "Spikes up: melee attackers are hurt."],
	["consT", "Consecrated", "#ffd76a", "On consecrated ground: takes less damage."],
	["markT", "Marked", "#ffb04a", "Marked by an Ember Archer: melee hits it harder."],
	["vulnT", "Sundered", "#9fe4ff", "Armour cracked: takes more damage."],
	["weakT", "Weakened", "#b07cff", "Rune of Weakness: deals less damage."],
	["hexT", "Hexed", "#d99cff", "Hexed by a Shade Imp."],
	["burnT", "Burning", "#ff7a2a", "Takes fire damage over time."],
	["slowT", "Slowed", "#bfe6ff", "Moves and attacks slower."],
	["frozenT", "Frozen", "#cfeeff", "Frozen solid: can't act."],
	["stunT", "Stunned", "#fff1a0", "Stunned: can't act."],
	["invT", "Invulnerable", "#F2E3A0", "Takes no damage."],
]

var ctl
var shots              # model_shots.gd
var view               # battle_view.gd (the minimap reads its camera, the portrait its unit models)
var pad_mode := false  # the last input was a controller: show button badges
var touch_mode := false # the last input was a touch: the placing ghost gets a Place button under it
var place_btn: Button   # the touch Place button, moved under the ghost by the screen (battle_screen.gd)
var calm := false      # Accessibility: Calm effects (no shaking, bouncing or pulsing)
var root: Control
var _built_k := -1.0

# parts
var tower_you: Control
var tower_foe: Control
var bar_you
var bar_foe
var hp_you: Label
var hp_foe: Label
var round_title: Label
var round_sub: Label
var timer_bar
var overtime_chip: Control
var overtime_label: Label
var gold_panel: Control
var gold_label: Label
var income_label: RichTextLabel
var income_more: RichTextLabel
var income_panel: Control
var console: Control
var map_panel: Control
var mid_panel: Control
var cmd_panel: Control
var minimap
var portrait
var details: Control      # the selection's page in the console's middle
var details_head: RichTextLabel
var details_body: RichTextLabel
var details_scroll: ScrollContainer
var shelf: Control        # the command card (its grid is named Shelf for the Guide)
var grid: GridContainer
var slots: Array = []     # 12 slot controls
var cards := {}           # id -> {button, price, owned, pic, def, key}
var mine_btn: Button
var tower_btn: Button
var mine_txt: RichTextLabel   # kept for older callers: the tooltip text of the gold mine
var tower_txt: RichTextLabel
var strip_panel: PanelContainer
var strip_txt: RichTextLabel
var hint_txt: RichTextLabel
var start_btn: Button
var speed_btn: Button
var quit_btn: Button
var tip: PanelContainer
var tip_txt: RichTextLabel
var tabs := {}
var tabs_box: Control
var tab_body: RichTextLabel
var tab_scroll: ScrollContainer
var tab_sel := "Bonuses"
var unit_card: Control
var unit_txt: RichTextLabel
var unit_title: RichTextLabel
var status_row: HFlowContainer
var lane_hint: Label
var banner: Control
var banner_lbl: Label
var banner_sub: Label
var dialog: Control
var quit_label := "Quit"         # "Menu" in a run, where it opens the pause menu
var quit_router := Callable()   # the battle screen's: in a run, Quit opens the shell's pause menu
var prompt_lbl: RichTextLabel
var _phase := ""
var _gold_shown := -1.0
var _gold_goal := 0.0
var _shake := [0.0, 0.0]
var _hp_last := [-1.0, -1.0]
var _unit_t := 0.0
var _banner_t := -1.0
var _cmds: Array = []        # the command card's entries now
var _tip_id := ""
var _shown := ""             # what the console's middle shows: details, unit, tabs

func _ready() -> void:
	layer = 10
	_build()
	get_viewport().size_changed.connect(_on_resize)

func _on_resize() -> void:
	if UI.set_screen(get_viewport().get_visible_rect().size):
		_build()
		if ctl and not ctl.st.is_empty(): _build_shelf(); refresh(true)
	else:
		_layout()

# ---------- building the HUD ----------
func _build() -> void:
	UI.set_screen(get_viewport().get_visible_rect().size)
	if root: root.queue_free()
	cards.clear(); tabs.clear(); slots.clear(); _cmds.clear()
	_built_k = UI.k
	root = Control.new(); root.name = "HUD"
	root.theme = UI.theme()
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(root)
	# --- along the top: towers either side of the round, gold at the right, Menu at the left ---
	tower_you = _tower_plaque(0); tower_you.name = "TowerYou"; root.add_child(tower_you)
	tower_foe = _tower_plaque(1); tower_foe.name = "TowerFoe"; root.add_child(tower_foe)
	var rp := UI.panel("slab", Vector4(34, 8, 34, 10)); rp.name = "RoundPlaque"
	var rv := VBoxContainer.new(); rv.add_theme_constant_override("separation", UI.px(1)); rp.add_child(rv)
	round_title = UI.label("Round 1", 27, Color(P.GOLD_LIGHT), "display", 5); round_title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	round_sub = UI.label("Build phase", 15.5, P.TEXT, "bold", 3); round_sub.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	rv.add_child(round_title); rv.add_child(round_sub)
	timer_bar = Bar.new(); timer_bar.name = "RoundTimer"; timer_bar.kind = 2; timer_bar.custom_minimum_size = Vector2(UI.px(190), UI.px(9)); rv.add_child(timer_bar)
	rp.custom_minimum_size.x = UI.px(240)
	root.add_child(rp)
	overtime_chip = UI.panel("red", Vector4(14, 3, 14, 4)); overtime_chip.name = "Overtime"
	overtime_label = UI.label("Overtime +10% damage", 15, Color("#fff0d0"), "bold", 3)
	overtime_chip.add_child(overtime_label)
	overtime_chip.mouse_filter = Control.MOUSE_FILTER_IGNORE
	overtime_chip.tooltip_text = "Overtime: every unit deals more damage each round"
	root.add_child(overtime_chip)
	gold_panel = UI.panel("slab", Vector4(26, 8, 26, 9)); gold_panel.name = "Gold"
	var gh := HBoxContainer.new(); gh.add_theme_constant_override("separation", UI.px(8)); gold_panel.add_child(gh)
	var coin := TextureRect.new(); coin.texture = UI.icon_tex("coin"); coin.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; coin.custom_minimum_size = Vector2(UI.px(30), UI.px(30)); coin.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	coin.mouse_filter = Control.MOUSE_FILTER_IGNORE
	gh.add_child(coin)
	gold_label = UI.label("150", 26, Color(P.GOLD_LIGHT), "display", 4); gold_label.custom_minimum_size.x = UI.px(58); gh.add_child(gold_label)
	income_label = UI.rich(15, P.TEXT, 3); income_label.autowrap_mode = TextServer.AUTOWRAP_OFF; income_label.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	gh.add_child(income_label)
	root.add_child(gold_panel)
	income_panel = UI.panel("glass", Vector4(14, 6, 14, 7)); income_panel.name = "IncomeMore"; income_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	income_more = UI.rich(13, Color("#d8cbb0"), 2); income_more.custom_minimum_size.x = UI.px(250)
	income_panel.add_child(income_more)
	root.add_child(income_panel)
	quit_btn = UI.button(quit_label, "btn", 16, Vector4(18, 7, 18, 8)); quit_btn.name = "Quit"
	quit_btn.pressed.connect(func(): if quit_router.is_valid(): quit_router.call() else: open_quit())
	quit_btn.tooltip_text = "Menu (Esc)"
	root.add_child(quit_btn)
	# --- the console: the middle first, the taller wings over its ends ---
	console = Control.new(); console.name = "Console"; console.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(console)
	mid_panel = UI.panel("console_mid", Vector4(36, 24, 36, 18)); mid_panel.name = "CenterPanel"
	console.add_child(mid_panel)
	var mh := HBoxContainer.new(); mh.add_theme_constant_override("separation", UI.px(14)); mid_panel.add_child(mh)
	portrait = Portrait.new(); portrait.name = "Portrait"
	portrait.custom_minimum_size = Vector2(UI.px(148), UI.px(148)); portrait.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	mh.add_child(portrait)
	var mstack := Control.new(); mstack.size_flags_horizontal = Control.SIZE_EXPAND_FILL; mstack.mouse_filter = Control.MOUSE_FILTER_IGNORE
	mh.add_child(mstack)
	# the selected building or card
	details = VBoxContainer.new(); details.name = "Details"; details.add_theme_constant_override("separation", UI.px(4))
	details.set_anchors_preset(Control.PRESET_FULL_RECT); details.mouse_filter = Control.MOUSE_FILTER_IGNORE
	mstack.add_child(details)
	details_head = UI.rich(15, P.TEXT, 3); details_head.name = "Head"; details.add_child(details_head)
	details_scroll = ScrollContainer.new(); details_scroll.name = "InfoScroll"; details_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	details_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	details_body = UI.rich(14, Color("#e6dcc6"), 2); details_body.name = "Info"; details_body.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	details_body.add_theme_constant_override("line_separation", UI.px(2))
	details_scroll.add_child(details_body); details.add_child(details_scroll)
	# the selected unit
	unit_card = VBoxContainer.new(); unit_card.name = "UnitCard"; unit_card.add_theme_constant_override("separation", UI.px(3))
	unit_card.set_anchors_preset(Control.PRESET_FULL_RECT); unit_card.mouse_filter = Control.MOUSE_FILTER_IGNORE; unit_card.visible = false
	mstack.add_child(unit_card)
	var uh := HBoxContainer.new(); unit_card.add_child(uh)
	unit_title = UI.rich(19, P.TEXT, 3); unit_title.size_flags_horizontal = Control.SIZE_EXPAND_FILL; unit_title.autowrap_mode = TextServer.AUTOWRAP_OFF
	uh.add_child(unit_title)
	status_row = HFlowContainer.new(); status_row.name = "Statuses"; status_row.add_theme_constant_override("h_separation", UI.px(5)); status_row.add_theme_constant_override("v_separation", UI.px(3))
	status_row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	unit_card.add_child(status_row)
	var usc := ScrollContainer.new(); usc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED; usc.size_flags_vertical = Control.SIZE_EXPAND_FILL
	unit_txt = UI.rich(14, Color("#e6dcc6"), 2); unit_txt.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	usc.add_child(unit_txt); unit_card.add_child(usc)
	# bonuses and scouting, when nothing is selected
	tabs_box = VBoxContainer.new(); tabs_box.name = "Tabs"; tabs_box.add_theme_constant_override("separation", UI.px(4))
	tabs_box.set_anchors_preset(Control.PRESET_FULL_RECT); tabs_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	mstack.add_child(tabs_box)
	var th := HBoxContainer.new(); th.add_theme_constant_override("separation", UI.px(6)); tabs_box.add_child(th)
	for t in ["Bonuses", "Scouting"]:
		var b := UI.button(t, "btn", 14, Vector4(14, 3, 14, 4)); b.name = t; b.toggle_mode = true
		b.pressed.connect(func(): tab_sel = t; _tabs_refresh())
		th.add_child(b); tabs[t] = b
	lane_hint = UI.label("Tap a unit to see its stats, abilities and kills", 14, Color(1, 0.94, 0.8, 0.85), "body", 3); lane_hint.name = "LaneHint"
	lane_hint.size_flags_horizontal = Control.SIZE_EXPAND_FILL; lane_hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	th.add_child(lane_hint)
	tab_scroll = ScrollContainer.new(); tab_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	tab_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	tab_body = UI.rich(13.5, Color("#e6dcc6"), 2); tab_body.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	tab_scroll.add_child(tab_body); tabs_box.add_child(tab_scroll)
	# the map wing
	map_panel = UI.panel("console", Vector4(24, 24, 24, 22)); map_panel.name = "MapPanel"
	console.add_child(map_panel)
	var mframe := Control.new(); mframe.mouse_filter = Control.MOUSE_FILTER_IGNORE; map_panel.add_child(mframe)
	minimap = Minimap.new(); minimap.name = "Minimap"; minimap.set_anchors_preset(Control.PRESET_FULL_RECT)
	minimap.offset_left = UI.px(7); minimap.offset_top = UI.px(7); minimap.offset_right = -UI.px(7); minimap.offset_bottom = -UI.px(7)
	mframe.add_child(minimap)
	var ring := NinePatchRect.new(); ring.texture = UITheme_tex("portrait.png"); ring.set_anchors_preset(Control.PRESET_FULL_RECT)
	ring.patch_margin_left = 22; ring.patch_margin_right = 22; ring.patch_margin_top = 22; ring.patch_margin_bottom = 22
	ring.mouse_filter = Control.MOUSE_FILTER_IGNORE; ring.draw_center = false
	mframe.add_child(ring)
	# the command card
	cmd_panel = UI.panel("console", Vector4(22, 24, 22, 22)); cmd_panel.name = "CommandCard"
	console.add_child(cmd_panel)
	shelf = cmd_panel
	grid = GridContainer.new(); grid.name = "Shelf"; grid.columns = 4
	grid.add_theme_constant_override("h_separation", UI.px(GAP)); grid.add_theme_constant_override("v_separation", UI.px(GAP))
	cmd_panel.add_child(grid)
	for i in 12:
		var s := Panel.new(); s.name = "Slot%d" % i
		s.add_theme_stylebox_override("panel", UI.box("slot", "", Vector4(0, 0, 0, 0)))
		s.custom_minimum_size = Vector2(UI.px(CELL), UI.px(CELL))
		s.mouse_filter = Control.MOUSE_FILTER_IGNORE
		grid.add_child(s); slots.append(s)
	# the status line over the console's middle
	strip_panel = UI.panel("slab", Vector4(26, 5, 26, 6)); strip_panel.name = "Strip"; strip_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var sv := VBoxContainer.new(); sv.add_theme_constant_override("separation", 0); strip_panel.add_child(sv)
	strip_txt = UI.rich(15, P.TEXT, 3); strip_txt.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; sv.add_child(strip_txt)
	hint_txt = UI.rich(14, Color(P.GOLD_LIGHT), 3); hint_txt.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; sv.add_child(hint_txt)
	root.add_child(strip_panel)
	# the command card's tooltip
	tip = UI.panel("pstone", Vector4(20, 14, 20, 14)); tip.name = "CmdTip"; tip.mouse_filter = Control.MOUSE_FILTER_IGNORE; tip.visible = false
	tip_txt = UI.rich(14.5, P.TEXT, 2); tip_txt.custom_minimum_size.x = UI.px(300); tip.add_child(tip_txt)
	root.add_child(tip)
	# the always-there commands (moved onto the card as it changes)
	start_btn = _cmd_button("StartRound", "gold"); start_btn.pressed.connect(func(): start_round_pressed.emit())
	speed_btn = _cmd_button("Speed", "cmd"); speed_btn.pressed.connect(func(): ctl.cycle_speed(); _speed_refresh())
	mine_btn = _cmd_button("GoldMine", "cmd"); mine_btn.pressed.connect(func(): ctl.upgrade_mine())
	tower_btn = _cmd_button("TowerUpgrade", "cmd"); tower_btn.pressed.connect(func(): ctl.upgrade_tower())
	mine_txt = UI.rich(14); tower_txt = UI.rich(14)
	# --- a big banner for round starts and the end ---
	banner = Control.new(); banner.name = "Banner"; banner.mouse_filter = Control.MOUSE_FILTER_IGNORE; banner.visible = false
	banner.set_anchors_preset(Control.PRESET_FULL_RECT)
	var rib := Ribbon.new(); rib.name = "Ribbon"; rib.set_anchors_preset(Control.PRESET_CENTER); banner.add_child(rib)
	banner_lbl = UI.label("Round 1", 58, Color(P.GOLD_LIGHT), "display", 8); banner_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	banner_sub = UI.label("", 20, P.TEXT, "bold", 4); banner_sub.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	banner.add_child(banner_lbl); banner.add_child(banner_sub)
	root.add_child(banner)
	# --- controller and mouse prompts over the console ---
	prompt_lbl = UI.rich(14, Color(1, 0.96, 0.86, 0.9), 3); prompt_lbl.name = "Prompts"; prompt_lbl.autowrap_mode = TextServer.AUTOWRAP_OFF
	root.add_child(prompt_lbl)
	place_btn = UI.button("✓ Place", "gold", 19, Vector4(20, 10, 20, 11)); place_btn.name = "PlaceGhost"
	place_btn.visible = false; place_btn.focus_mode = Control.FOCUS_NONE
	place_btn.pressed.connect(func(): place_pressed.emit())
	root.add_child(place_btn)
	if ctl: minimap.ctl = ctl
	if view: minimap.view = view
	# a panel of wrapping text only knows its height once its width has reached the text: until then it asks for a
	# column two thousand pixels tall, so it is laid out again whenever what it asks for changes
	for p in [strip_panel, income_panel, tip]: p.minimum_size_changed.connect(_relayout)
	_layout()

var _relayout_due := false
func _relayout() -> void:
	if _relayout_due: return
	_relayout_due = true
	(func(): _relayout_due = false; _layout()).call_deferred()

static func UITheme_tex(n: String) -> Texture2D:
	return load("res://godot/ui/theme/textures/" + n)

# a square command button: its picture or glyph, a caption, the hotkey in the corner, the tooltip over the card
func _cmd_button(id: String, kind := "cmd") -> Button:
	var b := Button.new(); b.name = id
	UI.style_button(b, kind, 13, Vector4(4, 4, 4, 4))
	b.custom_minimum_size = Vector2(UI.px(CELL), UI.px(CELL))
	b.clip_contents = true
	var g := Glyph.new(); g.name = "Glyph"; g.mouse_filter = Control.MOUSE_FILTER_IGNORE
	g.set_anchors_preset(Control.PRESET_FULL_RECT)
	g.offset_left = UI.px(8); g.offset_right = -UI.px(8); g.offset_top = UI.px(7); g.offset_bottom = -UI.px(20)
	b.add_child(g)
	var pic := TextureRect.new(); pic.name = "Pic"; pic.mouse_filter = Control.MOUSE_FILTER_IGNORE
	pic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; pic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	pic.set_anchors_preset(Control.PRESET_FULL_RECT); pic.offset_left = UI.px(5); pic.offset_right = -UI.px(5); pic.offset_top = UI.px(4); pic.offset_bottom = -UI.px(15)
	b.add_child(pic)
	var cap := UI.rich(11.5, Color("#f3e6c8"), 3); cap.name = "Cap"; cap.autowrap_mode = TextServer.AUTOWRAP_OFF
	cap.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	cap.set_anchors_preset(Control.PRESET_BOTTOM_WIDE); cap.offset_top = -UI.px(19); cap.offset_bottom = -UI.px(2)
	b.add_child(cap)
	var key := UI.label("", 12, Color("#ffe08a"), "display", 3); key.name = "Key"
	key.set_anchors_preset(Control.PRESET_TOP_LEFT); key.position = Vector2(UI.px(11), UI.px(8))
	b.add_child(key)
	var badge := UI.label("", 11, Color("#fff4d0"), "bold", 3); badge.name = "Badge"
	badge.set_anchors_preset(Control.PRESET_TOP_RIGHT); badge.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	badge.offset_left = -UI.px(44); badge.offset_right = -UI.px(10); badge.offset_top = UI.px(8)
	b.add_child(badge)
	b.mouse_entered.connect(func(): _show_tip(b))
	b.mouse_exited.connect(func(): _hide_tip(b))
	b.focus_entered.connect(func(): _show_tip(b))
	b.focus_exited.connect(func(): _hide_tip(b))
	b.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	return b

func _tower_plaque(side: int) -> Control:
	var p := UI.panel("slab", Vector4(14, 7, 18, 8))
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var h := HBoxContainer.new(); h.add_theme_constant_override("separation", UI.px(8)); p.add_child(h)
	var crest := Crest.new(); crest.side = side; crest.custom_minimum_size = Vector2(UI.px(36), UI.px(42)); crest.name = "Crest"
	var v := VBoxContainer.new(); v.add_theme_constant_override("separation", UI.px(2))
	var name_l := UI.label(("Your team" if ctl.players() > 1 else "You") if side == 0 else "Enemy", 16, P.TEXT, "display", 4); name_l.name = "Name"
	var bar := Bar.new(); bar.side = side; bar.custom_minimum_size = Vector2(UI.px(200), UI.px(19))
	var num := UI.label("4000 / 4000", 13, Color.WHITE, "bold", 4); num.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; num.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	num.set_anchors_preset(Control.PRESET_FULL_RECT); bar.add_child(num)
	v.add_child(name_l); v.add_child(bar)
	if side == 0:
		h.add_child(crest); h.add_child(v); bar_you = bar; hp_you = num
	else:
		name_l.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		h.add_child(v); h.add_child(crest); bar_foe = bar; hp_foe = num
	return p

# the console's top edge (screen y): the wings and the middle
func console_top() -> float:
	return get_viewport().get_visible_rect().size.y - UI.px(SIDE_H)

func _layout() -> void:
	var vs := get_viewport().get_visible_rect().size
	var m := UI.px(10)
	# the console
	var lw := UI.px(LEFT_W); var rw := UI.px(RIGHT_W)
	map_panel.position = Vector2(0, vs.y - UI.px(SIDE_H)); map_panel.size = Vector2(lw, UI.px(SIDE_H))
	cmd_panel.position = Vector2(vs.x - rw, vs.y - UI.px(SIDE_H)); cmd_panel.size = Vector2(rw, UI.px(SIDE_H))
	var ov := UI.px(26)
	mid_panel.position = Vector2(lw - ov, vs.y - UI.px(MID_H)); mid_panel.size = Vector2(vs.x - lw - rw + ov * 2, UI.px(MID_H))
	# the strip over the middle
	var sw := minf(mid_panel.size.x - UI.px(60), UI.px(900))
	strip_panel.custom_minimum_size.x = sw
	strip_txt.custom_minimum_size.x = sw - UI.px(52)
	hint_txt.custom_minimum_size.x = sw - UI.px(52)
	strip_panel.size = Vector2(sw, 0); strip_panel.reset_size()
	strip_panel.position = Vector2(lw + (vs.x - lw - rw) / 2.0 - strip_panel.size.x / 2.0, mid_panel.position.y - strip_panel.size.y - UI.px(2))
	# the tooltip: over the command card's right end
	tip.reset_size()
	tip.position = Vector2(vs.x - tip.size.x - m, cmd_panel.position.y - tip.size.y - UI.px(4))
	# the top
	quit_btn.reset_size(); quit_btn.position = Vector2(m, m)
	var rp: Control = root.get_node("RoundPlaque")
	rp.reset_size()
	rp.position = Vector2(vs.x / 2.0 - rp.size.x / 2.0, UI.px(4))
	tower_you.reset_size(); tower_foe.reset_size()
	tower_you.position = Vector2(rp.position.x - tower_you.size.x - UI.px(6), m)
	tower_foe.position = Vector2(rp.position.x + rp.size.x + UI.px(6), m)
	gold_panel.reset_size()
	gold_panel.position = Vector2(vs.x - gold_panel.size.x - m, m)
	# a narrow screen: gold sits under the enemy tower's plaque instead of beside it
	if gold_panel.position.x < tower_foe.position.x + tower_foe.size.x + UI.px(6):
		gold_panel.position.y = tower_foe.position.y + tower_foe.size.y + UI.px(6)
	income_panel.reset_size()
	income_panel.position = Vector2(vs.x - income_panel.size.x - m, gold_panel.position.y + gold_panel.size.y + UI.px(4))
	overtime_chip.reset_size()
	overtime_chip.position = Vector2(vs.x / 2.0 - overtime_chip.size.x / 2.0, rp.position.y + rp.size.y + UI.px(4))
	prompt_lbl.reset_size()
	prompt_lbl.position = Vector2(vs.x / 2.0 - prompt_lbl.size.x / 2.0, strip_panel.position.y - prompt_lbl.size.y - UI.px(4))
	var rib: Control = banner.get_node("Ribbon")
	banner_lbl.reset_size(); banner_sub.reset_size()
	var bw := maxf(banner_lbl.size.x, banner_sub.size.x) + UI.px(160)
	var by := (UI.px(80) + console_top()) * 0.42
	rib.size = Vector2(bw, UI.px(130)); rib.position = Vector2(vs.x / 2.0 - bw / 2.0, by - UI.px(65))
	banner_lbl.position = Vector2(vs.x / 2.0 - banner_lbl.size.x / 2.0, by - UI.px(56))
	banner_sub.position = Vector2(vs.x / 2.0 - banner_sub.size.x / 2.0, by + UI.px(16))
	if view and view.camera:
		view.camera.set_inset(Vector2(UI.px(70) / vs.y, (UI.px(SIDE_H) - UI.px(10)) / vs.y))

# ---------- the command card ----------
# the loadout's cards become command buttons (their pictures render once, model_shots.gd)
func _build_shelf() -> void:
	for id in cards:
		var c: Dictionary = cards[id]
		if is_instance_valid(c.button): c.button.queue_free()
	cards.clear()
	var i := 0
	for def in ctl.side().loadout:
		var id: String = def.id
		var b := _cmd_button("Card_" + id, "cmd")
		var pic: TextureRect = b.get_node("Pic")
		pic.texture = shots.get_tex(def) if shots else null
		var strip := ColorRect.new(); strip.color = Color(RCOL.get(def.get("rarity", "Bronze"), "#D29A63")); strip.mouse_filter = Control.MOUSE_FILTER_IGNORE
		strip.set_anchors_preset(Control.PRESET_BOTTOM_WIDE); strip.offset_top = -UI.px(4); strip.offset_bottom = -UI.px(1); strip.offset_left = UI.px(10); strip.offset_right = -UI.px(10)
		b.add_child(strip)
		var key := str(i + 1) if i < 9 else ""
		b.pressed.connect(func(): ctl.select_card(id); card_pressed.emit(id))
		cards[id] = {"button": b, "price": b.get_node("Cap"), "owned": b.get_node("Badge"), "pic": pic, "def": def, "key": key}
		i += 1
	if shots and not shots.ready_one.is_connected(_on_shot): shots.ready_one.connect(_on_shot)

# the art set changed (Settings > Debug): the cards show the other set's pictures (rendered as they come)
func refresh_pictures() -> void:
	for cid in cards:
		var c: Dictionary = cards[cid]
		c.pic.texture = shots.get_tex(c.def) if shots else null

func _on_shot(_id: String) -> void:
	for cid in cards:
		var c: Dictionary = cards[cid]
		if c.pic.texture == null: c.pic.texture = shots.get_tex(c.def)

# what the card holds now: [{btn, key, cap, glyph, badge, tip, enabled, sel, span}] in slot order (null: empty)
func _commands() -> Array:
	var out: Array = []
	out.resize(12)
	var st: Dictionary = ctl.st
	var s = ctl.side()
	var phase: String = st.phase
	if phase == "build":
		var sp: Dictionary = ctl.strip()
		var b = ctl.building(ctl.sel_uid)
		if sp.mode == "building" and b != null:
			var def: Dictionary = b.def
			if sp.pending or sp.at_pick:
				for k in 2:
					var p: String = ["A", "B"][k]
					var x: Dictionary = def.paths[p]
					var pb := _named_cmd("Path" + p)
					out[k] = {"btn": pb, "key": ["A", "D"][k], "glyph": "path" + p, "cap": ("" if sp.pending else UI.coin(sp.cost, 12)),
						"enabled": sp.pending or sp.can_upgrade, "kind": "gold" if sp.pending else "cmd",
						"tip": "[b][color=#f0cf85]Path %s: %s[/color][/b]  [color=#ffe08a](%s)[/color]\n%s%s" % [p, x.name, ["A", "D"][k], x.text,
							"" if sp.pending else "\n[color=#d8cbb0]Upgrades to level %d and picks this path for the battle. Costs %s.[/color]" % [b.level + 1, UI.coin(sp.cost, 14)]],
						"act": func(): ctl.path_button(p)}
			else:
				var up := _named_cmd("Upgrade")
				out[0] = {"btn": up, "key": "U", "glyph": "upgrade", "cap": UI.coin(sp.cost, 12), "enabled": sp.can_upgrade,
					"tip": "[b][color=#f0cf85]Upgrade to level %d[/color][/b]  [color=#ffe08a](U)[/color]\nCosts %s. Its units get more health and damage%s." % [b.level + 1, UI.coin(sp.cost, 14), ("; the path grows too" if b.path != null else "")],
					"act": func(): ctl.upgrade()}
			var se := _named_cmd("Sell")
			out[4] = {"btn": se, "key": "S", "glyph": "sell", "cap": "+%d" % roundi(sp.sell), "enabled": true,
				"tip": "[b][color=#f0cf85]Sell %s[/color][/b]  [color=#ffe08a](S)[/color]\nGives back %s%s." % [def.name, UI.coin(roundi(sp.sell), 14), " (full refund: placed this round)" if sp.full_refund else ""],
				"act": func(): ctl.sell()}
			var dx := _named_cmd("Deselect")
			out[7] = {"btn": dx, "key": "Esc", "glyph": "cancel", "cap": "Close", "enabled": true, "tip": "[b][color=#f0cf85]Deselect[/color][/b]  [color=#ffe08a](Esc)[/color]",
				"act": func(): ctl.deselect()}
		else:
			var ids: Array = ctl.loadout_ids()
			var n := 0
			for id in ids:
				if n >= 8 or not cards.has(id): break
				var c: Dictionary = cards[id]
				var def: Dictionary = c.def
				var pr: float = ctl.price(def)
				var own: int = ctl.owned(def)
				var hs: int = ctl.head_start(id)
				var tipt := "[b][color=#f0cf85]%s[/color][/b]  [color=#ffe08a](%s)[/color]\n%s %s %s%s  [b]%d×%d[/b]   %s\n" % [def.name, c.key,
					UI.img("f_" + def.faction, 18), UI.img("e_" + def.element, 18), UI.img("k_" + def.kind, 18), (" " + UI.img("k_" + def.unit.kind, 18)) if def.get("unit") != null else "", def.w, def.h, UI.coin(pr, 15)]
				var ct: Dictionary = ctl.card_text(def)
				tipt += ("[b]%s:[/b] " % ct.a if ct.a != "" else "") + str(ct.d)
				if own: tipt += "\n[color=#d8cbb0]Owned %d · each copy costs more[/color]" % own
				if hs > 0: tipt += "\n[color=#9fe0a0]Head start: arrives at level %d[/color]" % (1 + hs)
				out[n] = {"btn": c.button, "key": c.key, "cap": ("[color=#ff8a70]%s[/color]" if s.gold < pr else "%s") % UI.coin(pr, 12), "enabled": true,
					"sel": ctl.sel_card == id, "poor": s.gold < pr, "badge": ("Lv%d" % (1 + hs)) if hs > 0 else (("×%d" % own) if own else ""), "tip": tipt}
				n += 1
			if sp.mode == "placing":
				var free := [n, n + 1] if n <= 6 else [10, 10]
				if sp.turnable:
					var tb := _named_cmd("Turn")
					out[free[0]] = {"btn": tb, "key": "R", "glyph": "turn", "cap": "Turn", "enabled": true,
						"tip": "[b][color=#f0cf85]Turn[/color][/b]  [color=#ffe08a](R)[/color]\nNow %d wide by %d deep." % [sp.foot.x, sp.foot.y], "act": func(): ctl.turn()}
				var cx := _named_cmd("CancelPlacing")
				out[mini(free[1] if sp.turnable else free[0], 10)] = {"btn": cx, "key": "Esc", "glyph": "cancel", "cap": "Cancel", "enabled": true,
					"tip": "[b][color=#f0cf85]Stop placing[/color][/b]  [color=#ffe08a](Esc, B or right click)[/color]", "act": func(): ctl.deselect()}
		var mc = ctl.mine_cost()
		mine_txt.text = "[b]Gold mine[/b] Lv %d" % s.mine
		out[8] = {"btn": mine_btn, "key": "G", "glyph": "mine", "cap": "Max" if mc == null else UI.coin(mc, 12), "badge": "Lv%d" % s.mine, "enabled": mc != null and s.gold >= mc,
			"tip": "[b][color=#f0cf85]Gold mine[/color][/b] Lv %d  [color=#ffe08a](G)[/color]\n" % s.mine + ("[color=#b8ad99]Max level[/color]" if mc == null else "+%d income each round. Upgrade for %s." % [roundi(Sim.C("mineIncome")), UI.coin(mc, 14)])}
		var tc = ctl.tower_cost()
		var tg: Dictionary = ctl.tower_gain()
		var tl: int = ctl.tower_side().towerLvl
		tower_txt.text = "[b]Tower[/b] Lv %d" % tl
		out[9] = {"btn": tower_btn, "key": "T", "glyph": "tower", "cap": "Max" if tc == null else UI.coin(tc, 12), "badge": "Lv%d" % tl, "enabled": tc != null and s.gold >= tc,
			"tip": "[b][color=#f0cf85]%s[/color][/b] Lv %d  [color=#ffe08a](T)[/color]\n" % ["Team tower" if ctl.players() > 1 else "Tower", tl] + ("[color=#b8ad99]Max level[/color]" if tc == null else "+%d max life (no heal), +%s damage. Upgrade for %s." % [roundi(tg.hp), ctl._n(tg.dmg), UI.coin(tc, 14)])}
		out[11] = {"btn": start_btn, "key": "F", "glyph": "start", "cap": "Round %d" % st.round, "enabled": true, "kind": "gold",
			"tip": "[b][color=#f0cf85]Start round %d[/color][/b]  [color=#ffe08a](F)[/color]\nYour spawners send their units down the lane." % st.round}
		if ctl.net != null: # co-op: everyone taps Ready, the host starts the round (src/ui.js coopRoundButton)
			var rc: Array = ctl.net.battle_ready_count()
			var mine: bool = ctl.net.battle_is_ready()
			out[11].cap = ("Ready %d/%d" if mine else "Ready? %d/%d") % [rc[0], rc[1]]
			out[11].kind = "cmd" if mine else "gold"
			out[11].tip = ("[b][color=#f0cf85]Ready %d of %d[/color][/b]  [color=#ffe08a](F)[/color]\n" % [rc[0], rc[1]]) + \
				("Press again to wait. " if mine else "") + "Round %d starts when everyone is ready.%s" % [st.round, ctl.net.battle_waiting_line()]
	elif phase == "combat" and ctl.net != null:
		# co-op runs at one speed for everyone (the demo hides its speed button in co-op)
		var nx0 := _named_cmd("NextUnit")
		out[4] = {"btn": nx0, "key": "X", "glyph": "next", "cap": "Next unit", "enabled": not st.units.is_empty(),
			"tip": "[b][color=#f0cf85]Next unit[/color][/b]  [color=#ffe08a](X)[/color]\nSteps through the units on the lane.", "act": func(): ctl.next_unit()}
		if ctl.sel_unit >= 0:
			var cu0 := _named_cmd("CloseUnit")
			out[7] = {"btn": cu0, "key": "Esc", "glyph": "cancel", "cap": "Close", "enabled": true, "tip": "[b][color=#f0cf85]Deselect the unit[/color][/b]  [color=#ffe08a](Esc)[/color]",
				"act": func(): ctl.select_unit(-1)}
	elif phase == "combat":
		for k in 3:
			var v: int = [1, 2, 4][k]
			var sb := _named_cmd("Speed%d" % v)
			out[k] = {"btn": sb, "key": str(v), "glyph": "speed%d" % v, "cap": "×%d" % v, "enabled": true, "sel": ctl.speed == v,
				"tip": "[b][color=#f0cf85]Speed ×%d[/color][/b]  [color=#ffe08a](%d)[/color]\nKept between battles." % [v, v], "act": func(): ctl.set_speed(v); refresh()}
		out[3] = {"btn": speed_btn, "key": "T", "glyph": "speed", "cap": "×%d" % ctl.speed, "enabled": true,
			"tip": "[b][color=#f0cf85]Fast-forward[/color][/b]  [color=#ffe08a](T)[/color]\n1, 2 or 4 times as fast (kept between battles)."}
		var nx := _named_cmd("NextUnit")
		out[4] = {"btn": nx, "key": "X", "glyph": "next", "cap": "Next unit", "enabled": not st.units.is_empty(),
			"tip": "[b][color=#f0cf85]Next unit[/color][/b]  [color=#ffe08a](X)[/color]\nSteps through the units on the lane.", "act": func(): ctl.next_unit()}
		if ctl.sel_unit >= 0:
			var cu := _named_cmd("CloseUnit")
			out[7] = {"btn": cu, "key": "Esc", "glyph": "cancel", "cap": "Close", "enabled": true, "tip": "[b][color=#f0cf85]Deselect the unit[/color][/b]  [color=#ffe08a](Esc)[/color]",
				"act": func(): ctl.select_unit(-1)}
	return out

# a command button made once per name and reused (its press runs the entry's act)
var _named := {}
func _named_cmd(id: String) -> Button:
	if _named.has(id) and is_instance_valid(_named[id]): return _named[id]
	var b := _cmd_button(id, "cmd")
	b.pressed.connect(func():
		for e in _cmds:
			if e != null and e.btn == b and e.has("act"): e.act.call(); return)
	_named[id] = b
	return b

func _cmd_refresh() -> void:
	var cmds := _commands()
	_cmds = cmds
	var used := {}
	for i in 12:
		var e = cmds[i]
		var s: Control = slots[i]
		if e == null:
			for c in s.get_children(): s.remove_child(c)
			continue
		var b: Button = e.btn
		used[b] = true
		if b.get_parent() != s:
			if b.get_parent(): b.get_parent().remove_child(b)
			for c in s.get_children(): s.remove_child(c)
			s.add_child(b)
		b.position = Vector2.ZERO; b.size = s.custom_minimum_size
		var kind: String = e.get("kind", "cmd")
		var sel: bool = e.get("sel", false)
		var pad := Vector4(4, 4, 4, 4)
		b.add_theme_stylebox_override("normal", UI.box(kind, "sel" if sel else "", pad))
		b.add_theme_stylebox_override("hover", UI.box(kind, "sel" if sel else "hover", pad))
		b.add_theme_stylebox_override("pressed", UI.box(kind, "pressed", pad))
		b.add_theme_stylebox_override("disabled", UI.box(kind, "disabled", pad))
		b.disabled = not e.enabled
		b.modulate = Color(0.68, 0.64, 0.62) if e.get("poor", false) and not sel else Color.WHITE
		var g: Glyph = b.get_node("Glyph")
		g.kind = e.get("glyph", ""); g.dark = kind == "gold"; g.dim = not e.enabled; g.queue_redraw()
		var cap: RichTextLabel = b.get_node("Cap")
		cap.text = e.get("cap", "")
		cap.add_theme_color_override("default_color", Color("#2a1806") if kind == "gold" else Color("#f3e6c8"))
		cap.add_theme_constant_override("outline_size", 0 if kind == "gold" else UI.px(3))
		(b.get_node("Key") as Label).text = "" if pad_mode else str(e.get("key", ""))
		(b.get_node("Key") as Label).add_theme_color_override("font_color", Color("#5a2a08") if kind == "gold" else Color("#ffe08a"))
		(b.get_node("Badge") as Label).text = str(e.get("badge", ""))
		b.set_meta("tip", e.get("tip", ""))
		b.tooltip_text = ""
	# buttons no longer on the card leave it (kept for later)
	for id in cards:
		var cb: Button = cards[id].button
		if not used.has(cb) and cb.get_parent(): cb.get_parent().remove_child(cb)
	for b in [start_btn, speed_btn, mine_btn, tower_btn] + _named.values():
		if is_instance_valid(b) and not used.has(b) and b.get_parent(): b.get_parent().remove_child(b)
	if _tip_id != "" and tip.visible:
		var hb = _find_cmd(_tip_id)
		if hb == null: tip.visible = false
		else: _show_tip(hb)

func _find_cmd(id: String):
	for e in _cmds:
		if e != null and is_instance_valid(e.btn) and e.btn.name == id: return e.btn
	return null

func _show_tip(b: Button) -> void:
	var t: String = str(b.get_meta("tip", ""))
	if t == "" or not b.is_inside_tree(): return
	_tip_id = b.name
	tip_txt.text = t
	tip.visible = true
	tip.size = Vector2.ZERO
	_layout()

func _hide_tip(b: Button) -> void:
	if _tip_id == b.name:
		_tip_id = ""; tip.visible = false

# ---------- the console's middle ----------
func _mid_refresh() -> void:
	var st: Dictionary = ctl.st
	var def = ctl.info_def() if st.phase == "build" else null
	var u: Dictionary = ctl.unit_info() if st.phase == "combat" else {}
	var mode := "details" if def != null else ("unit" if not u.is_empty() else "tabs")
	_shown = mode
	details.visible = mode == "details"
	unit_card.visible = mode == "unit"
	tabs_box.visible = mode == "tabs"
	portrait.visible = mode != "tabs"
	lane_hint.visible = mode == "tabs" and st.phase == "combat"
	if mode == "details": _details_refresh()
	elif mode == "unit": _unit_refresh()
	else:
		portrait.clear()
		_tabs_refresh()

func _details_refresh() -> void:
	var def = ctl.info_def()
	if def == null: return
	var b = ctl.building(ctl.sel_uid)
	portrait.show_building(def, b.level if b != null else 1 + ctl.head_start(def.id))
	var f: Vector2i = Vector2i(b.w, b.h) if b != null else ctl.foot(def)
	var head := "[font_size=%d][b]%s[/b][/font_size]   " % [UI.px(20 * UI.text_k), def.name]
	head += ("[b][color=#f0cf85]Level %d[/color][/b]  " % b.level) if b != null else "[color=#b8ad99]Placing[/color]  "
	head += "%s %s %s%s  [b]%d×%d[/b]" % [UI.img("f_" + def.faction, 19), UI.img("e_" + def.element, 19), UI.img("k_" + def.kind, 19),
		(" " + UI.img("k_" + def.unit.kind, 19)) if def.get("unit") != null else "", f.x, f.y]
	if b != null and b.path != null: head += "   [b][color=#f0cf85]Path %s:[/color][/b] %s" % [b.path, def.paths[b.path].name]
	details_head.text = head
	var body: String = ctl.info_text().replace("#8a5a10", "#f0cf85")
	var sp: Dictionary = ctl.strip()
	if sp.mode == "building" and (sp.pending or sp.at_pick):
		var pre := "[b][color=#ffe08a]%s[/color][/b]\n" % ("Pick a path for this battle:" if sp.pending else "Level %d picks a path for this battle:" % (b.level + 1))
		for p in ["A", "B"]:
			pre += "[b][color=#f0cf85]%s  %s[/color][/b]  %s\n" % [p, def.paths[p].name, def.paths[p].text]
		body = pre + body
	details_body.text = body

func _unit_refresh() -> void:
	var u: Dictionary = ctl.unit_info()
	if u.is_empty(): return
	if u.get("dead", false):
		unit_title.text = "[color=#b8ad99]Unit killed.[/color]"
		unit_txt.text = ""
		for c in status_row.get_children(): c.queue_free()
		return
	if u.has("ref") and view: portrait.show_unit(u.ref, view.units)
	var tag_col := "#8fb3ff" if u.side == 0 else "#ff9a7a"
	unit_title.text = "[font_size=%d][b]%s[/b][/font_size]  [color=%s][b]%s[/b][/color]   [color=#f0cf85]Kills [b]%d[/b][/color]" % [UI.px(20 * UI.text_k), u.name, tag_col, u.whose, u.kills]
	var t: String = "%s %s  %s\n%s\n[color=#d8cbb0]%s[/color]" % [UI.img("k_" + str(u.dt), 18) if u.dt != null else "", UI.img("k_" + str(u.at), 18), u.line, u.stats, u.hint]
	if u.abilities != "": t += "\n[b][color=#f0cf85]Ability:[/color][/b] %s" % u.abilities
	if u.from != "": t += "\n[color=#d8cbb0]%s[/color]" % u.from
	unit_txt.text = t
	# the statuses its own and others' abilities left on it: a chip each, with seconds left
	var want: Array = u.get("statuses", [])
	var sig := ",".join(want.map(func(x): return "%s:%d" % [x.name, ceili(x.t)]))
	if status_row.get_meta("sig", "") == sig: return
	status_row.set_meta("sig", sig)
	for c in status_row.get_children(): c.queue_free()
	for x in want:
		var chip := UI.panel("chip", Vector4(8, 1, 9, 2))
		chip.mouse_filter = Control.MOUSE_FILTER_PASS
		chip.tooltip_text = x.text
		var l := UI.rich(13, Color(x.col), 3); l.autowrap_mode = TextServer.AUTOWRAP_OFF
		l.text = "[b]%s[/b]%s" % [x.name, (" [color=#d8cbb0]%ds[/color]" % ceili(x.t)) if x.t > 0 else ""]
		chip.add_child(l)
		status_row.add_child(chip)

# ---------- the tabs: bonuses and scouting ----------
func _tabs_refresh() -> void:
	for t in tabs: tabs[t].button_pressed = t == tab_sel
	var ink := "#e6dcc6"
	var txt := ""
	if tab_sel == "Bonuses":
		var ls: Array = ctl.bonus_lines(ctl.side())
		var pen = ctl.relic_marks(ctl.side()).pennant
		if pen != null: txt += "[color=#f0cf85]◆ [b]%s:[/b] +%d%% damage[/color] (%d %s of spawner)\n" % [ctl.relic("r_pennant").name, pen.pct, pen.kinds, "kind" if pen.kinds == 1 else "kinds"]
		if ls.is_empty(): txt = "[color=#a99f8c]None yet. Place 2 different buildings of a faction or element.[/color]"
		for l in ls:
			var pips := ""
			for n in [2, 4, 6]: pips += ("[bgcolor=#c9932f][color=#2a1a08] %d [/color][/bgcolor] " % n) if l.level >= n else ("[bgcolor=#2e2833][color=#8d8592] %d [/color][/bgcolor] " % n)
			var ico := UI.img(("f_" if FCOL.has(l.tag) else "e_") + l.tag, 18)
			txt += "%s [b]%s[/b] [color=#a99f8c]%s %d[/color]  %s\n[color=%s]%s[/color]\n" % [ico, ("[color=#f0cf85]%s[/color]" % l.name) if l.level else l.name, l.tag, l.count, pips, ink if l.level else "#a99f8c", l.text]
	else:
		var e: Dictionary = ctl.enemy_info()
		txt += "[b]%s[/b]\n" % (("Echo: " + e.echo) if e.echo != "" else e.name)
		var ic := ""
		for f in e.factions: ic += UI.img("f_" + f, 20) + " "
		for el in e.elements: ic += UI.img("e_" + el, 20) + " "
		txt += ic + "\n[color=#a99f8c]Brings %d kinds of building, all hidden.[/color]\n" % e.kinds
		var seen: Array = ctl.seen_lines()
		txt += "[b]Enemy units seen[/b]\n"
		if seen.is_empty(): txt += "[color=#a99f8c]None yet.[/color]\n"
		for s in seen:
			txt += "[b]%s[/b] · %s · %d last round · %d on the lane\n[color=#a99f8c]%s[/color]\n" % [s.name, s.kind, s.last, s.lane, ctl.counter_hint(s.dt, s.at)]
		var sc: Array = ctl.scouted()
		if ctl.side().scout.size():
			txt += "[b][color=#f0cf85]Scouted buildings[/color][/b]\n"
			if sc.is_empty(): txt += "[color=#a99f8c]The buildings it found are gone.[/color]\n"
			for b in sc: txt += "%s [color=#f0cf85]Lv %d[/color]%s\n" % [b.def.name, b.level, (" · %s: %s" % [b.path, b.def.paths[b.path].name]) if b.path != null else ""]
	tab_body.text = txt.strip_edges()


# ---------- refreshing ----------
func start_battle() -> void:
	minimap.ctl = ctl; minimap.view = view
	if view: minimap.base_box = view.camera.base_box
	_build_shelf()
	var tn = tower_you.find_child("Name", true, false)
	if tn: tn.text = "Your team" if ctl.players() > 1 else "You"
	_gold_shown = -1.0
	_hp_last = [-1.0, -1.0]
	portrait.clear()
	refresh(true)

func refresh(_force := false) -> void:
	if ctl == null or ctl.st.is_empty(): return
	var st: Dictionary = ctl.st
	var s = ctl.side()
	_phase = st.phase
	var build: bool = st.phase == "build"
	# gold (a little bump when it changes)
	if not is_equal_approx(_gold_goal, s.gold) and _gold_shown >= 0 and not calm:
		gold_label.pivot_offset = gold_label.size / 2
		var tw := create_tween()
		tw.tween_property(gold_label, "scale", Vector2(1.18, 1.18), 0.08)
		tw.tween_property(gold_label, "scale", Vector2.ONE, 0.22).set_trans(Tween.TRANS_BACK)
	_gold_goal = s.gold
	if _gold_shown < 0: _gold_shown = s.gold
	income_label.text = "Income [b][color=#f0cf85]+%d[/color][/b]" % roundi(ctl.income())
	income_more.text = ctl.income_line()
	income_panel.visible = build and income_more.text.strip_edges() != ""
	gold_panel.tooltip_text = "Gold: spend it on buildings, upgrades, the gold mine and the tower. Income arrives at each round's end."
	if build:
		strip_txt.text = ctl.strip().text
		var h: String = ctl.hint_line()
		hint_txt.text = h
		hint_txt.visible = h != ""
	_cmd_refresh()
	_mid_refresh()
	_round_refresh()
	_speed_refresh()
	_prompts_refresh()
	_layout()

func set_phase_visuals(build: bool) -> void:
	var over: bool = ctl != null and ctl.st.get("phase") == "over"
	quit_btn.visible = not over
	strip_panel.visible = build
	console.visible = not over
	if ctl and not ctl.st.is_empty(): refresh()

func _round_refresh() -> void:
	var st: Dictionary = ctl.st
	round_title.text = "Round %d" % st.round
	var ot: float = ctl.overtime()
	overtime_chip.visible = ot > 0 and st.phase != "over"
	overtime_label.text = "Overtime  +%d%% damage" % roundi(ot * 100)
	if st.phase == "build":
		round_sub.text = "Build phase"
		timer_bar.f = 0.0; timer_bar.visible = false
	elif st.phase == "combat":
		var left := maxf(0.0, Sim.C("roundTime") - st.t)
		round_sub.text = "Combat · 0:%02d" % ceili(left)
		timer_bar.visible = true
		timer_bar.f = clampf(st.t / Sim.C("roundTime"), 0, 1)
		timer_bar.queue_redraw()
	else:
		round_title.text = "Victory" if st.winner == 0 else "Defeat"
		round_sub.text = "Enemy tower destroyed" if st.winner == 0 else ("You quit" if st.get("quit", false) else ("Your team's tower destroyed" if ctl.players() > 1 else "Your tower destroyed"))
		timer_bar.visible = false

func _speed_refresh() -> void:
	(speed_btn.get_node("Cap") as RichTextLabel).text = "×%d" % ctl.speed
	speed_btn.text = ""

func _prompts_refresh() -> void:
	if not pad_mode:
		var placing: bool = ctl.is_build() and ctl.sel_card != ""
		if not placing: prompt_lbl.text = ""
		elif touch_mode: prompt_lbl.text = "[b]Tap[/b] move the ghost   [b]Tap it again[/b] or [b]Place[/b] build   [b]Turn[/b] rotate   [b]Cancel[/b] stop placing"
		else: prompt_lbl.text = "[b]Click[/b] place   [b]Shift+click[/b] place more   [b]R[/b] turn   [b]Right-click[/b] or [b]Esc[/b] cancel"
		return
	var st: Dictionary = ctl.st
	if st.phase == "build":
		prompt_lbl.text = "[b]LB/RB[/b] building   [b]D-pad[/b] move   [b]A[/b] place or select   [b]Y[/b] turn   [b]B[/b] cancel   [b]☰[/b] start round"
	elif st.phase == "combat":
		prompt_lbl.text = "[b]X[/b] next unit   [b]B[/b] close   [b]RT[/b] speed   [b]Right stick[/b] look"
	else:
		prompt_lbl.text = ""

# ---------- every frame ----------
func frame(dt: float) -> void:
	if ctl == null or ctl.st.is_empty(): return
	var st: Dictionary = ctl.st
	# gold counts up and down to its new value
	if _gold_shown < 0: _gold_shown = _gold_goal
	_gold_shown = move_toward(_gold_shown, _gold_goal, maxf(1.0, absf(_gold_goal - _gold_shown)) * dt * 6.0)
	gold_label.text = str(roundi(_gold_shown))
	# towers: the bars, a shake and a red flash when hit
	for i in 2:
		var sd = st.sides[i]
		var f: float = clampf(sd.towerHp / sd.towerMaxHp, 0, 1)
		var bar = bar_you if i == 0 else bar_foe
		bar.set_value(f, dt)
		var lbl: Label = hp_you if i == 0 else hp_foe
		lbl.text = "%s / %s" % [ctl.fmt(maxf(0, ceilf(sd.towerHp))), ctl.fmt(sd.towerMaxHp)]
		if _hp_last[i] >= 0 and sd.towerHp < _hp_last[i] - 0.5 and not calm: _shake[i] = 0.25
		_hp_last[i] = sd.towerHp
		var pl: Control = tower_you if i == 0 else tower_foe
		_shake[i] = maxf(0.0, _shake[i] - dt)
		var j: float = _shake[i] * 26.0
		pl.pivot_offset = pl.size / 2
		pl.rotation = sin(Time.get_ticks_msec() * 0.06 + i) * 0.012 * _shake[i] * 4.0
		pl.modulate = Color(1, 1 - j * 0.02, 1 - j * 0.02)
	if st.phase == "combat":
		_round_refresh()
		_unit_t -= dt
		if _unit_t <= 0:
			_unit_t = 0.25
			var was := _shown
			var want := "unit" if not ctl.unit_info().is_empty() else "tabs"
			if want != was or want == "unit": _mid_refresh()
			_cmd_refresh()
	# the banner
	if _banner_t >= 0:
		_banner_t += dt
		var life := 2.0 if st.phase != "over" else 99.0
		var a := clampf(_banner_t * 5.0, 0, 1) * clampf((life - _banner_t) * 3.0, 0, 1)
		banner.modulate.a = a
		var s := 1.0 + (0.0 if calm else 0.35 * pow(1.0 - clampf(_banner_t * 4.0, 0, 1), 2.0))
		banner.scale = Vector2(s, s)
		var vs := get_viewport().get_visible_rect().size
		banner.pivot_offset = Vector2(vs.x / 2.0, (UI.px(80) + console_top()) * 0.42)
		if _banner_t > life: _banner_t = -1.0; banner.visible = false

# the selected unit used its ability (battle_screen.gd passes on the 'ab' events)
func unit_ability(id: int) -> void:
	if ctl and id == ctl.sel_unit and portrait: portrait.ability()

func show_banner(title: String, sub := "", col: Color = Color(P.GOLD_LIGHT), ribbon := 0) -> void:
	banner_lbl.text = title; banner_sub.text = sub
	banner_lbl.add_theme_color_override("font_color", col)
	(banner.get_node("Ribbon") as Ribbon).tone = ribbon
	banner.visible = true; _banner_t = 0.0
	_layout()
	banner.get_node("Ribbon").queue_redraw()

func set_top_visible(on: bool) -> void:
	for n in ["TowerYou", "TowerFoe", "RoundPlaque", "Overtime", "Quit", "Gold"]:
		var c := root.get_node_or_null(n) as Control
		if c: c.visible = on and (n != "Overtime" or (ctl and not ctl.st.is_empty() and ctl.overtime() > 0))
	if not on: income_panel.visible = false

func hide_banner() -> void:
	banner.visible = false; _banner_t = -1.0

func float_text(at: Vector2, text: String, col: Color) -> void:
	var l := UI.label(text, 24, col, "display", 5)
	root.add_child(l)
	l.reset_size()
	l.position = at - l.size / 2
	var tw := create_tween()
	tw.set_parallel(true)
	tw.tween_property(l, "position:y", l.position.y - UI.px(0 if calm else 60), 1.1).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.tween_property(l, "modulate:a", 0.0, 1.1).set_delay(0.4)
	tw.chain().tween_callback(l.queue_free)

# the part of the screen the HUD leaves free for the battlefield (the camera frames your base in it)
func free_rect() -> Rect2:
	var vs := get_viewport().get_visible_rect().size
	var y0 := UI.px(70)
	var y1 := console_top() - UI.px(40)
	return Rect2(UI.px(10), y0, vs.x - UI.px(20), maxf(UI.px(150), y1 - y0))

func gold_pos() -> Vector2:
	return gold_label.get_global_rect().get_center()

# rebuilds the HUD (after an Accessibility change: text size, team colours)
func rebuild() -> void:
	_named.clear()
	_build()
	if ctl and not ctl.st.is_empty():
		minimap.ctl = ctl; minimap.view = view
		if view: minimap.base_box = view.camera.base_box
		_build_shelf()
		set_phase_visuals(ctl.is_build())
		refresh(true)

# the command card's first live button (a controller's focus lands there)
func first_command() -> Button:
	for e in _cmds:
		if e != null and is_instance_valid(e.btn) and not e.btn.disabled: return e.btn
	return null

func command(id: String) -> Button:
	return _find_cmd(id)

# ---------- the Quit confirm ----------
func open_quit() -> void:
	if dialog: return
	dialog = Control.new(); dialog.name = "QuitDialog"; dialog.set_anchors_preset(Control.PRESET_FULL_RECT)
	var dim := ColorRect.new(); dim.color = Color(0.03, 0.02, 0.04, 0.6); dim.set_anchors_preset(Control.PRESET_FULL_RECT); dialog.add_child(dim)
	var p := UI.panel("oak", Vector4(30, 22, 30, 24)); p.name = "Box"
	var v := VBoxContainer.new(); v.add_theme_constant_override("separation", UI.px(14)); p.add_child(v)
	var t := UI.label("Quit this battle?", 30, Color(P.GOLD_LIGHT), "display", 5); t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; v.add_child(t)
	var run: bool = ctl.setup.get("standalone", false) == false
	var s := UI.label("It counts as a loss." if run else "The battle report shows next.", 18, P.TEXT, "body", 3); s.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; v.add_child(s)
	var h := HBoxContainer.new(); h.add_theme_constant_override("separation", UI.px(14)); h.alignment = BoxContainer.ALIGNMENT_CENTER; v.add_child(h)
	var stay := UI.button("Keep fighting", "gold", 20, Vector4(22, 10, 22, 11)); stay.name = "KeepFighting"
	var go := UI.button("Quit battle", "red", 19, Vector4(22, 10, 22, 11)); go.name = "ConfirmQuit"
	h.add_child(go); h.add_child(stay)
	stay.pressed.connect(close_quit)
	go.pressed.connect(func(): close_quit(); quit_confirmed.emit())
	dialog.add_child(p)
	root.add_child(dialog)
	p.reset_size()
	var vs := get_viewport().get_visible_rect().size
	p.position = vs / 2 - p.size / 2
	stay.grab_focus()

func close_quit() -> void:
	if dialog: dialog.queue_free(); dialog = null

# ---------- painted widgets ----------
# a health or timer bar: a dark ink rim, a track, a cream strip for damage just taken, the fill with a highlight
class Bar extends Control:
	var side := 0
	var kind := 0      # 0/1 a tower's life (side), 2 the round timer
	var f := 1.0
	var chip := 1.0
	var _chip_t := 0.0
	func set_value(v: float, dt: float) -> void:
		if v < f - 1e-4: _chip_t = 0.35
		if v > chip: chip = v
		f = v
		if _chip_t > 0: _chip_t -= dt
		else: chip = maxf(f, chip - dt * 0.5)
		queue_redraw()
	func _draw() -> void:
		var w := size.x; var h := size.y
		var cols := [UI.hp_grad(0), UI.hp_grad(1), [Color("#fff1b8"), Color("#e3b24f"), Color("#8a5a10")]]
		draw_colored_polygon(Overlay.pill(-2, -2, w + 4, h + 4), Color(0.08, 0.05, 0.06, 0.95))
		draw_colored_polygon(Overlay.pill(0, 0, w, h), Color("#3a3040"))
		if kind < 2 and chip > f + 0.002: draw_colored_polygon(Overlay.pill(0, 0, maxf(h, w * chip), h), Color("#f1e6cf"))
		if f > 0:
			var fw := maxf(h, w * f)
			var pts := Overlay.pill(0, 0, fw, h)
			var c: Array = cols[kind if kind == 2 else side]
			var cs := PackedColorArray()
			for p in pts:
				var k := clampf(p.y / h, 0, 1)
				cs.append(c[0].lerp(c[1], k / 0.45) if k < 0.45 else c[1].lerp(c[2], (k - 0.45) / 0.55))
			draw_polygon(pts, cs)
			draw_rect(Rect2(h * 0.35, maxf(1, h * 0.14), maxf(0, fw - h * 0.7), maxf(1, h * 0.2)), Color(1, 0.99, 0.93, 0.45))
		if kind < 2:
			for q in range(1, 4): draw_rect(Rect2(roundf(w * q / 4.0), 0, 1, h), Color(0.137, 0.11, 0.149, 0.45))
		var rim := Overlay.pill(-2.5, -2.5, w + 5, h + 5); rim.append(rim[0])
		draw_polyline(rim, Color("#d9a441"), 1.5, true)

# a tower's crest: a shield in the side's colour with a tower glyph
class Crest extends Control:
	var side := 0
	func _draw() -> void:
		var w := size.x; var h := size.y
		var col := UI.side_col(side)
		var pts := PackedVector2Array([Vector2(w * 0.08, h * 0.06), Vector2(w * 0.92, h * 0.06), Vector2(w * 0.92, h * 0.5), Vector2(w * 0.5, h * 0.96), Vector2(w * 0.08, h * 0.5)])
		var rim := PackedVector2Array([Vector2(0, 0), Vector2(w, 0), Vector2(w, h * 0.53), Vector2(w * 0.5, h), Vector2(0, h * 0.53)])
		draw_colored_polygon(rim, Color("#2a1a08"))
		var inner := PackedVector2Array()
		for p in rim: inner.append((p - Vector2(w / 2, h / 2)) * 0.9 + Vector2(w / 2, h / 2))
		draw_colored_polygon(inner, Color("#d9a441"))
		var body := PackedVector2Array()
		for p in rim: body.append((p - Vector2(w / 2, h / 2)) * 0.78 + Vector2(w / 2, h / 2 - h * 0.01))
		draw_colored_polygon(body, col)
		draw_colored_polygon(PackedVector2Array([body[0], body[1], Vector2(body[1].x, h * 0.3), Vector2(body[0].x, h * 0.3)]), Color(1, 1, 1, 0.12))
		# a little tower
		var cx := w / 2; var ink := Color("#f5ead0")
		draw_rect(Rect2(cx - w * 0.14, h * 0.32, w * 0.28, h * 0.34), ink)
		for i in 3: draw_rect(Rect2(cx - w * 0.17 + i * w * 0.12, h * 0.25, w * 0.09, h * 0.08), ink)
		draw_rect(Rect2(cx - w * 0.05, h * 0.5, w * 0.1, h * 0.16), col.darkened(0.3))

# the banner behind a big title: a ribbon with folded tails (gold for news, red for a loss)
class Ribbon extends Control:
	var tone := 0
	func _draw() -> void:
		var w := size.x; var h := size.y
		var main: Color = [Color("#7a2e22"), Color("#2c5a2e"), Color("#5a1e18")][tone]
		var dark: Color = main.darkened(0.45)
		var y0 := h * 0.18; var y1 := h * 0.82
		draw_colored_polygon(PackedVector2Array([Vector2(0, y0 + h * 0.12), Vector2(w * 0.1, y0 + h * 0.12), Vector2(w * 0.1, y1 + h * 0.12), Vector2(0, y1 + h * 0.12), Vector2(w * 0.04, (y0 + y1) / 2 + h * 0.12)]), dark)
		draw_colored_polygon(PackedVector2Array([Vector2(w, y0 + h * 0.12), Vector2(w * 0.9, y0 + h * 0.12), Vector2(w * 0.9, y1 + h * 0.12), Vector2(w, y1 + h * 0.12), Vector2(w * 0.96, (y0 + y1) / 2 + h * 0.12)]), dark)
		draw_rect(Rect2(w * 0.06, y0 - 3, w * 0.88, y1 - y0 + 6), Color("#2a1a08"))
		draw_rect(Rect2(w * 0.06, y0, w * 0.88, y1 - y0), main)
		draw_rect(Rect2(w * 0.06, y0, w * 0.88, (y1 - y0) * 0.35), Color(1, 1, 1, 0.08))
		draw_rect(Rect2(w * 0.06, y0 + 5, w * 0.88, 2), Color("#d9a441"))
		draw_rect(Rect2(w * 0.06, y1 - 7, w * 0.88, 2), Color("#d9a441"))

# a command's painted symbol: gold strokes with an ink edge, drawn to the button's face (no font glyphs needed)
class Glyph extends Control:
	var kind := ""
	var dark := false       # on a gold button: ink strokes instead
	var dim := false
	func _line(pts: PackedVector2Array, w: float, col: Color, ink: Color) -> void:
		draw_polyline(pts, ink, w + 3.0, true)
		draw_polyline(pts, col, w, true)
	func _poly(pts: PackedVector2Array, col: Color, ink: Color) -> void:
		var o := PackedVector2Array(pts); o.append(pts[0])
		draw_polyline(o, ink, 3.0, true)
		draw_colored_polygon(pts, col)
	func _draw() -> void:
		if kind == "": return
		var s := minf(size.x, size.y)
		var c := size / 2.0
		var u := s / 24.0
		var col := Color("#2a1806") if dark else Color("#f0cf85")
		var hi := Color("#5a2a08") if dark else Color("#fff6d8")
		var ink := Color(1, 0.95, 0.8, 0.5) if dark else Color(0.06, 0.03, 0.02, 0.9)
		if dim: col = Color(col, 0.45); hi = Color(hi, 0.45)
		var P := func(x: float, y: float) -> Vector2: return c + Vector2(x, y) * u
		match kind:
			"upgrade":
				_poly(PackedVector2Array([P.call(0, -10), P.call(9, 0), P.call(4, 0), P.call(4, 9), P.call(-4, 9), P.call(-4, 0), P.call(-9, 0)]), col, ink)
				draw_line(P.call(-1.5, -6), P.call(-1.5, 6), Color(hi, 0.6), 1.5 * u)
			"sell":
				draw_circle(c, 9 * u, ink); draw_circle(c, 8 * u, col); draw_circle(c, 5.5 * u, col.darkened(0.25))
				draw_string(UI.font("display"), c + Vector2(-3.4, 4.2) * u, "C", HORIZONTAL_ALIGNMENT_LEFT, -1, int(12 * u), hi)
			"turn":
				var pts := PackedVector2Array()
				for i in 22: pts.append(c + Vector2.from_angle(deg_to_rad(-60 + i * 12)) * 8 * u)
				_line(pts, 2.6 * u, col, ink)
				var e: Vector2 = pts[pts.size() - 1]
				_poly(PackedVector2Array([e + Vector2(-5, -2) * u, e + Vector2(3, -4) * u, e + Vector2(1, 4) * u]), col, ink)
			"cancel":
				_line(PackedVector2Array([P.call(-7, -7), P.call(7, 7)]), 3.4 * u, Color("#ff8a70") if not dim else col, ink)
				_line(PackedVector2Array([P.call(7, -7), P.call(-7, 7)]), 3.4 * u, Color("#ff8a70") if not dim else col, ink)
			"start":
				for sg in [-1.0, 1.0]:
					_line(PackedVector2Array([P.call(-9 * sg, -9), P.call(7 * sg, 7)]), 2.6 * u, col, ink)
					_line(PackedVector2Array([P.call(2 * sg, 6), P.call(8 * sg, 0)]), 2.2 * u, col, ink)
			"mine":
				_line(PackedVector2Array([P.call(-6, 9), P.call(6, -5)]), 2.6 * u, Color("#a87a4a") if not dim else col, ink)
				var arc := PackedVector2Array()
				for i in 9: arc.append(c + Vector2(4, -3) * u + Vector2.from_angle(deg_to_rad(200 + i * 18)) * 9 * u)
				_line(arc, 2.8 * u, Color("#c9ced3") if not dim else col, ink)
				draw_circle(P.call(-6, 7), 3.2 * u, ink); draw_circle(P.call(-6, 7), 2.4 * u, col)
			"tower":
				_poly(PackedVector2Array([P.call(-6, 10), P.call(-5, -4), P.call(5, -4), P.call(6, 10)]), col, ink)
				for i in 3: _poly(PackedVector2Array([P.call(-7 + i * 5, -4), P.call(-7 + i * 5, -9), P.call(-4 + i * 5, -9), P.call(-4 + i * 5, -4)]), col, ink)
				draw_rect(Rect2(P.call(-1.6, 3), Vector2(3.2, 7) * u), col.darkened(0.5))
			"pathA", "pathB":
				var t := "A" if kind == "pathA" else "B"
				var f := UI.font("display")
				var fs := int(20 * u)
				var w := f.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
				draw_string_outline(f, c + Vector2(-w / 2.0, 7 * u), t, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, int(4 * u), ink)
				draw_string(f, c + Vector2(-w / 2.0, 7 * u), t, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, col)
			"speed", "speed1", "speed2", "speed4":
				var n := {"speed": 2, "speed1": 1, "speed2": 2, "speed4": 3}[kind] as int
				for i in n:
					var x := (i - (n - 1) / 2.0) * 6.0
					_poly(PackedVector2Array([P.call(x - 4, -7), P.call(x + 4, 0), P.call(x - 4, 7)]), col, ink)
			"next":
				draw_arc(c, 8 * u, 0, TAU, 24, ink, 4.0 * u); draw_arc(c, 8 * u, 0, TAU, 24, col, 2.2 * u)
				draw_circle(c, 2.6 * u, col)
				for a in 4:
					var d := Vector2.from_angle(a * PI / 2)
					_line(PackedVector2Array([c + d * 5 * u, c + d * 11 * u]), 2.0 * u, col, ink)
