# The battle screen's HUD, laid out as an RTS (Evan, 2026-12-19: "Make the godot version more of an rts style interface
# in general", "warcraft 3 vibes", and the "Bottom console" layout he picked). The 3D battlefield fills the screen above
# one ornate console along the bottom:
#   left    the map of the lane (minimap.gd): towers, your base, units as dots, the camera's view; click to look there
#   middle  what is selected: a live 3D portrait of its model (portrait.gd), its name and level, one row of stats, one
#           short ability line, and small chips that say more on hover; the two upgrade paths when it's time to pick
#           (Evan, 2026-12-21: "way too much information presented in a wall of text"). With nothing selected it's gone
#           and the field shows there, but in a fight it holds the army bar and the top units (damage_list.gd)
#   right   the command card: a 4×3 grid of square buttons, each with its hotkey: the copies still to place (1 to 9 and 0, or 1 to 9 and More),
#           Gold mine (G), Tower (T), Start round (F); for a selected building Upgrade (U), Path A (Z), Path B (C),
#           Sell (Del), Cancel (Esc); while placing Turn (R) and Cancel; in combat the speeds (1, 2, 4), Speed (T), Next
#           unit (X); keys.gd has them all. Hovering a button shows a tooltip over the card, as RTS command cards do.
# That is a fight's console. In the build phase the bottom of the screen is the box (Evan, 2026-12-24: the Warcraft 3 style panel
# "needs improvement", and of the three redesigns he picked "One box"), laid out by build_box.gd:
#   the hand      your cards in a row along the bottom, always there, each with its picture, name and price
#   the box       just above them, about what is selected: its stats at the left, what the next level gives, then its actions with
#                 their names (Upgrade, Move, Sell; Turn and Cancel for a card; the two paths, or the tower's elements and factions,
#                 as boxes to pick from). With nothing selected it's gone
#   on the field  the gold mine and the tower carry their level and their price
#   the corners   the map at the left, Fight (co-op: Ready) at the right; Last round over the map opens that round's damage
# Every action has one place on the screen.
# Along the top: Menu at the left, both towers' life either side of the round and its timer (overtime under it), and
# gold with income at the right like an RTS's resources. Under the enemy's tower stands its gold and income (foe_gold.gd), under yours the
# teammates' in co-op (partner_rows.gd). Under Menu float the bonuses, under the gold the scouting
# (hud_lists.gd; only while building). A status line over the console shows only when something needs saying.
# Everything the old HUD showed is still here; the look is the painted kit's (paint_rts.py: carved wood in bronze and
# gold with riveted iron corners, stone-and-gold slabs).
#
# Node names stay fixed for the Guide and the tests: TowerYou, TowerFoe, RoundPlaque,
# RoundTimer, Gold, GoldMine, TowerUpgrade, Shelf (the command card's grid), Strip, Details, PathA, PathB, Upgrade,
# Sell, Turn, Deselect, CancelPlacing, Bonuses, Scouting, StartRound, Speed, Quit, UnitCard, Minimap, Portrait.
extends CanvasLayer

const UI := preload("res://godot/battle_ui/ui_skin.gd")
const P := preload("res://godot/ui/theme/palette.gd")
const GD := preload("res://godot/sim/game_data.gd")
const Sim := preload("res://godot/sim/sim.gd")
const Overlay := preload("res://godot/battle/battle_overlay.gd")
const Minimap := preload("res://godot/battle_ui/minimap.gd")
const Portrait := preload("res://godot/battle_ui/portrait.gd")
const Match := preload("res://godot/battle_ui/matchups.gd")
const Lists := preload("res://godot/battle_ui/hud_lists.gd")
const Face := preload("res://godot/battle_ui/face.gd")
const DamageList := preload("res://godot/battle_ui/damage_list.gd")
const Partners := preload("res://godot/battle_ui/partner_rows.gd")
const FoeGold := preload("res://godot/battle_ui/foe_gold.gd")
const Names := preload("res://godot/battle_ui/base_names.gd")
const Widgets := preload("res://godot/battle_ui/hud_widgets.gd")
const Signs := preload("res://godot/battle_ui/bonus_signs.gd")
const BuildBox := preload("res://godot/battle_ui/build_box.gd")
const Coop := preload("res://godot/run/coop.gd")
const Keys := preload("res://godot/battle_ui/keys.gd")
const Icons := preload("res://godot/ui/core/icons.gd")
const CT := preload("res://godot/ui/core/card_text.gd")
const RollMark := preload("res://godot/ui/core/roll_mark.gd")
const TraitMark := preload("res://godot/ui/core/trait_mark.gd")
const Heroes := preload("res://godot/ui/core/heroes.gd")
const CardPaint := preload("res://godot/ui/core/card_paint.gd")
const ElementTip := preload("res://godot/ui/core/element_tip.gd")
const CUI := preload("res://godot/ui/core/commander_ui.gd")

signal quit_confirmed
signal start_round_pressed
signal card_pressed(id: String)
signal place_pressed
signal usual_view_pressed
signal deck_pressed(p: int)      # co-op: the button beside it: their deck and relics
signal base_pressed(p: int)      # co-op: a teammate's button: the view goes close to their base
signal bonus_struck(sign: Dictionary)   # a big bonus went off (bonus_signs.gd)

const RCOL := {"Bronze": "#D29A63", "Silver": "#C9CDD6", "Gold": "#E8B84F", "Unique": "#E0AC4A"}
# the console's sizes (design pixels, scaled by UI.k): the side wings stand taller than the middle, as RTS consoles do
const SIDE_H := 250.0
const MID_H := 204.0
const LEFT_W := 330.0
const RIGHT_W := 338.0
const CELL := 66.0
const GAP := 6.0
const CORNER_Y := 8.0      # a command's key and level badge sit this far down, just under a card's roll pips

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
var last_chip: Control
var last_label: Label
var news: VBoxContainer           # what just happened to the team, for a few seconds under those (tell)
var twist_chips: VBoxContainer    # the battle's twists, under the round: what each does shows on hover
var gold_panel: Control
var gold_label: Label
var income_label: RichTextLabel
var console: Control
var map_panel: Control
var mid_panel: Control
var cmd_panel: Control
var minimap
var portrait
var details: Control      # the selection's page in the console's middle
var details_head: RichTextLabel
var details_stats: RichTextLabel
var details_ability: RichTextLabel
var details_chips: HFlowContainer
var shelf: Control        # the command card (its grid is named Shelf for the Guide)
var grid: GridContainer
var slots: Array = []     # 12 slot controls
var cards := {}           # id -> {button, price, owned, pic, def, key}
var mine_btn: Button
var tower_btn: Button
var strip_panel: PanelContainer
var strip_txt: RichTextLabel
var hint_txt: RichTextLabel
var start_btn: Button
var speed_btn: Button
var quit_btn: Button
var tip: PanelContainer
var tip_txt: RichTextLabel
var bonuses: Control      # hud_lists.gd, top left
var scouting: Control     # hud_lists.gd, top right
var partners: Control     # partner_rows.gd: co-op, between the gold and the scouting
var foe_gold: Control     # foe_gold.gd: the enemy's gold and income, under its tower's plaque
var whose: PanelContainer  # co-op: whose building you are reading, when it's a partner's: their face and name over the console
var names: Control        # base_names.gd: co-op, whose base is whose
var signs                 # bonus_signs.gd: the big bonuses as they go off
var tower_pick: HBoxContainer   # the tower's elements, or its factions, while one is picked
var unit_card: Control
var mid_text: Control     # the console's middle beside the portrait: the selection's page, the unit's or the tower's elements
var damage: Control       # damage_list.gd: the army bar and the top units in a fight
var box                   # build_box.gd: the build phase's hand, actions, price tags and Fight button
var board                 # base_board.gd (the price tags stand by its mine)
var unit_stats: RichTextLabel
var unit_does: RichTextLabel
var unit_title: RichTextLabel
var unit_roll: RollMark             # how well its building rolled: the pips of the building's card
var unit_whose: RichTextLabel
var status_row: HFlowContainer
var banner: Control
var banner_lbl: Label
var banner_sub: Label
var dialog: Control
var quit_label := "Quit"         # "Menu" in a run, where it opens the pause menu
var quit_router := Callable()   # the battle screen's: in a run, Quit opens the shell's pause menu
var prompt_lbl: RichTextLabel
var _phase := ""
var _gold_shown := -1.0
var _bumped := -10000      # when the gold plaque last bumped (ms)
const GOLD_BUMP := 900
var _gold_goal := 0.0
var _shake := [0.0, 0.0]
var _hp_last := [-1.0, -1.0]
var _unit_t := 0.0
var _banner_t := -1.0
var _banner_life := 2.0
var _cmds: Array = []        # the commands on the screen now: the build phase's hand first (10 places), or a fight's command card (12)
var _tip_id := ""
var _tip_from: Control       # what the tooltip is about: a command (it opens over the card), a chip or a list's row
var _shown := ""             # what the console's middle shows: details, unit, or none

func _ready() -> void:
	layer = 10
	_build()
	get_viewport().size_changed.connect(_on_resize)

func _on_resize() -> void:
	if UI.set_screen(get_viewport().get_visible_rect().size, get_window().size.y):
		_build()
		if ctl and not ctl.st.is_empty(): _build_shelf(); refresh(true)
	else:
		_layout()

# ---------- building the HUD ----------
func _build() -> void:
	UI.set_screen(get_viewport().get_visible_rect().size, get_window().size.y)
	if root: root.queue_free()
	for b in _loose(): b.queue_free()
	cards.clear(); _named.clear(); slots.clear(); _cmds.clear()
	_tip_from = null; _tip_id = ""
	_built_k = UI.k
	root = Control.new(); root.name = "HUD"
	root.theme = UI.theme()
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(root)
	_build_top()
	_build_lists()
	_build_console()
	_build_over()
	if ctl: minimap.ctl = ctl
	if view: minimap.view = view
	# a panel of wrapping text only knows its height once its width has reached the text: until then it asks for a
	# column two thousand pixels tall, so it is laid out again whenever what it asks for changes
	for p in [strip_panel, tip, mid_panel, details, unit_card]: p.minimum_size_changed.connect(_relayout)
	_layout()

# along the top: towers either side of the round, gold at the right, Menu at the left
func _build_top() -> void:
	tower_you = _tower_plaque(0); tower_you.name = "TowerYou"; root.add_child(tower_you)
	tower_foe = _tower_plaque(1); tower_foe.name = "TowerFoe"; root.add_child(tower_foe)
	var rp := UI.panel("slab", Vector4(34, 8, 34, 10)); rp.name = "RoundPlaque"
	var rv := VBoxContainer.new(); rv.add_theme_constant_override("separation", UI.px(1)); rp.add_child(rv)
	round_title = UI.label("Round 1", 27, Color(P.GOLD_LIGHT), "display", 5); round_title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	round_sub = UI.label("Build phase", 15.5, P.TEXT, "bold", 3); round_sub.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	rv.add_child(round_title); rv.add_child(round_sub)
	timer_bar = Widgets.Bar.new(); timer_bar.name = "RoundTimer"; timer_bar.kind = 2; timer_bar.custom_minimum_size = Vector2(UI.px(190), UI.px(8)); rv.add_child(timer_bar)
	rp.custom_minimum_size.x = UI.px(240)
	root.add_child(rp)
	overtime_chip = UI.panel("red", Vector4(14, 3, 14, 4)); overtime_chip.name = "Overtime"
	overtime_label = UI.label("Overtime +10% damage", 15, Color("#fff0d0"), "bold", 3)
	overtime_chip.add_child(overtime_label)
	overtime_chip.mouse_filter = Control.MOUSE_FILTER_IGNORE
	overtime_chip.tooltip_text = "All units on both sides deal more damage each round"
	root.add_child(overtime_chip)
	last_chip = UI.panel("red", Vector4(16, 4, 16, 5)); last_chip.name = "RoundsLeft"; last_chip.visible = false
	last_label = UI.label("", 17, Color(P.GOLD_LIGHT), "bold", 4); last_chip.add_child(last_label)
	last_chip.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(last_chip)
	news = VBoxContainer.new(); news.name = "News"; news.mouse_filter = Control.MOUSE_FILTER_IGNORE
	news.add_theme_constant_override("separation", UI.px(3)); root.add_child(news)
	twist_chips = VBoxContainer.new(); twist_chips.name = "Twists"; twist_chips.mouse_filter = Control.MOUSE_FILTER_IGNORE
	twist_chips.add_theme_constant_override("separation", UI.px(3)); root.add_child(twist_chips)
	if ctl and not ctl.st.is_empty(): _fill_twists()
	gold_panel = UI.panel("slab", Vector4(26, 8, 26, 9)); gold_panel.name = "Gold"
	var gh := HBoxContainer.new(); gh.add_theme_constant_override("separation", UI.px(8)); gold_panel.add_child(gh)
	var coin := TextureRect.new(); coin.texture = UI.icon_tex("coin"); coin.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; coin.custom_minimum_size = Vector2(UI.px(30), UI.px(30)); coin.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	coin.mouse_filter = Control.MOUSE_FILTER_IGNORE
	gh.add_child(coin)
	gold_label = UI.label("1,500", 26, Color(P.GOLD_LIGHT), "display", 4); gold_label.custom_minimum_size.x = UI.px(84); gh.add_child(gold_label)
	income_label = UI.rich(15, P.TEXT, 3); income_label.autowrap_mode = TextServer.AUTOWRAP_OFF; income_label.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	gh.add_child(income_label)
	root.add_child(gold_panel)
	quit_btn = UI.button(quit_label, "btn", 16, Vector4(18, 7, 18, 8)); quit_btn.name = "Quit"
	quit_btn.pressed.connect(func(): if quit_router.is_valid(): quit_router.call() else: open_quit())
	quit_btn.tooltip_text = "Menu (Esc)"
	root.add_child(quit_btn)

# the lists that float over the battlefield
func _build_lists() -> void:
	bonuses = Lists.make("bonuses"); root.add_child(bonuses)
	scouting = Lists.make("scouting", func(k: String) -> Control:
		var g := Widgets.Glyph.new(); g.kind = k; return g)
	root.add_child(scouting)
	partners = Partners.new(); root.add_child(partners)
	partners.picked.connect(func(p): base_pressed.emit(p))
	partners.deck_wanted.connect(func(p): deck_pressed.emit(p))
	foe_gold = FoeGold.new(); root.add_child(foe_gold)
	names = Names.new(); names.name = "BaseNames"; names.hud = self; root.add_child(names); root.move_child(names, 0)
	whose = Partners.plate(); root.add_child(whose)
	for l in [bonuses, scouting, partners, foe_gold]:
		l.tip_wanted.connect(func(row, text): _show_tip_for(row, text))
		l.tip_over.connect(func(row): _hide_tip_for(row))
		if l is Lists: l.resized_list.connect(_relayout)
	signs = Signs.new(); signs.hud = self; root.add_child(signs)
	signs.struck.connect(_on_struck)

# the console: the middle first, the taller wings over its ends
func _build_console() -> void:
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
	details = VBoxContainer.new(); details.name = "Details"; details.add_theme_constant_override("separation", UI.px(7))
	details.set_anchors_preset(Control.PRESET_FULL_RECT); details.mouse_filter = Control.MOUSE_FILTER_IGNORE
	details.alignment = BoxContainer.ALIGNMENT_CENTER
	mstack.add_child(details)
	details_head = UI.rich(15, P.TEXT, 3); details_head.name = "Head"; ElementTip.dress(details_head); details.add_child(details_head)
	details_stats = _stats_line(); details_stats.name = "Stats"; details.add_child(details_stats)
	details_ability = UI.rich(16, Color("#e6dcc6"), 2); details_ability.name = "Ability"; details.add_child(details_ability)
	if UI.small(): details.add_theme_constant_override("separation", UI.px(3))   # four or five lines of the least size: a little closer together
	details_chips = _chip_row(); details_chips.name = "Chips"; details.add_child(details_chips)
	# the selected unit
	unit_card = VBoxContainer.new(); unit_card.name = "UnitCard"; unit_card.add_theme_constant_override("separation", UI.px(7))
	unit_card.set_anchors_preset(Control.PRESET_FULL_RECT); unit_card.mouse_filter = Control.MOUSE_FILTER_IGNORE; unit_card.visible = false
	unit_card.alignment = BoxContainer.ALIGNMENT_CENTER
	mstack.add_child(unit_card)
	var top := HBoxContainer.new(); top.name = "Top"; top.add_theme_constant_override("separation", UI.px(12)); top.mouse_filter = Control.MOUSE_FILTER_IGNORE; unit_card.add_child(top)
	unit_title = UI.rich(19, P.TEXT, 3); unit_title.autowrap_mode = TextServer.AUTOWRAP_OFF; top.add_child(unit_title)
	unit_roll = RollMark.new(); unit_roll.setup(null, {"pip": UI.px(8), "line": 0.0}); top.add_child(unit_roll)
	unit_roll.custom_minimum_size = unit_roll.pips_size(); unit_roll.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	unit_whose = UI.rich(19, P.TEXT, 3); unit_whose.autowrap_mode = TextServer.AUTOWRAP_OFF; ElementTip.dress(unit_whose); top.add_child(unit_whose)
	unit_stats = _stats_line(); unit_card.add_child(unit_stats)
	unit_does = UI.rich(16, Color("#e6dcc6"), 2); unit_card.add_child(unit_does)
	status_row = _chip_row(); status_row.name = "Statuses"; unit_card.add_child(status_row)
	# the tower's element
	tower_pick = HBoxContainer.new(); tower_pick.name = "TowerElement"; tower_pick.add_theme_constant_override("separation", UI.px(8))
	tower_pick.set_anchors_preset(Control.PRESET_FULL_RECT); tower_pick.mouse_filter = Control.MOUSE_FILTER_IGNORE; tower_pick.visible = false
	mstack.add_child(tower_pick); _boxes = []
	mid_text = mstack
	damage = DamageList.make(); damage.size_flags_horizontal = Control.SIZE_EXPAND_FILL; mh.add_child(damage)
	damage.tip_wanted.connect(func(row, text): _show_tip_for(row, text))
	damage.tip_over.connect(func(row): _hide_tip_for(row))
	box = BuildBox.new(self, mh)
	root.move_child(names, 0)   # under everything
	_build_map()
	_build_card()

# the map wing
func _build_map() -> void:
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
	minimap.usual_pressed.connect(func(): usual_view_pressed.emit())

# the command card
func _build_card() -> void:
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
	# the always-there commands (moved onto the card as it changes)
	start_btn = _cmd_button("StartRound", "gold"); start_btn.pressed.connect(func(): start_round_pressed.emit())
	speed_btn = _cmd_button("Speed", "cmd"); speed_btn.pressed.connect(func(): ctl.cycle_speed(); _speed_refresh())
	mine_btn = _cmd_button("GoldMine", "cmd"); mine_btn.pressed.connect(func(): ctl.upgrade_mine())
	tower_btn = _cmd_button("TowerUpgrade", "cmd"); tower_btn.pressed.connect(func(): ctl.upgrade_tower())

# what stands over the console: its status line, the tooltip, a big banner, the prompts
func _build_over() -> void:
	# the status line over the console's middle
	strip_panel = UI.panel("slab", Vector4(26, 5, 26, 6)); strip_panel.name = "Strip"; strip_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var sv := VBoxContainer.new(); sv.add_theme_constant_override("separation", 0); strip_panel.add_child(sv)
	strip_txt = UI.rich(15, P.TEXT, 3); strip_txt.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; sv.add_child(strip_txt)
	hint_txt = UI.rich(14, Color(P.GOLD_LIGHT), 3); hint_txt.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; sv.add_child(hint_txt)
	root.add_child(strip_panel)
	# the command card's tooltip
	tip = UI.panel("slab", Vector4(18, 11, 18, 13)); tip.name = "CmdTip"; tip.mouse_filter = Control.MOUSE_FILTER_IGNORE; tip.visible = false
	tip_txt = UI.rich(14.5, P.TEXT, 2); tip_txt.custom_minimum_size.x = UI.px(300); tip.add_child(tip_txt)
	root.add_child(tip)
	# --- a big banner for round starts and the end ---
	banner = Control.new(); banner.name = "Banner"; banner.mouse_filter = Control.MOUSE_FILTER_IGNORE; banner.visible = false
	banner.set_anchors_preset(Control.PRESET_FULL_RECT)
	var rib := Widgets.Ribbon.new(); rib.name = "Ribbon"; rib.set_anchors_preset(Control.PRESET_CENTER); banner.add_child(rib)
	banner_lbl = UI.label("Round 1", 58, Color(P.GOLD_LIGHT), "display", 8); banner_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	banner_sub = UI.label("", 20, P.TEXT, "bold", 4); banner_sub.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	banner.add_child(banner_lbl); banner.add_child(banner_sub)
	root.add_child(banner)
	# --- controller and mouse prompts over the console ---
	prompt_lbl = UI.rich(14, Color(1, 0.96, 0.86, 0.9), 3); prompt_lbl.name = "Prompts"; prompt_lbl.autowrap_mode = TextServer.AUTOWRAP_OFF
	prompt_lbl.add_theme_stylebox_override("normal", UI.box("glass", "", Vector4(12, 2, 12, 3)))   # a light battlefield lies under it
	root.add_child(prompt_lbl)
	place_btn = UI.button("✓ Place", "gold", 19, Vector4(20, 10, 20, 11)); place_btn.name = "PlaceGhost"
	place_btn.visible = false; place_btn.focus_mode = Control.FOCUS_NONE
	place_btn.pressed.connect(func(): place_pressed.emit())
	root.add_child(place_btn)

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
	var g := Widgets.Glyph.new(); g.name = "Glyph"; g.mouse_filter = Control.MOUSE_FILTER_IGNORE
	g.set_anchors_preset(Control.PRESET_FULL_RECT)
	g.offset_left = UI.px(8); g.offset_right = -UI.px(8); g.offset_top = UI.px(7); g.offset_bottom = -_cap_h() - UI.px(1)
	b.add_child(g)
	var pic := TextureRect.new(); pic.name = "Pic"; pic.mouse_filter = Control.MOUSE_FILTER_IGNORE
	pic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; pic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	pic.set_anchors_preset(Control.PRESET_FULL_RECT); pic.offset_left = UI.px(5); pic.offset_right = -UI.px(5); pic.offset_top = UI.px(4); pic.offset_bottom = -UI.px(15)
	b.add_child(pic)
	var cap := UI.rich(11.5, Color("#f3e6c8"), 3); cap.name = "Cap"; cap.autowrap_mode = TextServer.AUTOWRAP_OFF
	cap.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	cap.set_anchors_preset(Control.PRESET_BOTTOM_WIDE); cap.offset_top = -_cap_h(); cap.offset_bottom = -UI.px(2)
	b.add_child(cap)
	var word := UI.label("", 14.5, P.TEXT, "bold", 4); word.name = "Name"; word.visible = false   # a hand card's
	word.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; word.vertical_alignment = VERTICAL_ALIGNMENT_BOTTOM
	word.autowrap_mode = TextServer.AUTOWRAP_WORD; word.add_theme_constant_override("line_spacing", -UI.px(3)); word.clip_text = true
	b.add_child(word)
	b.add_child(_key_label())
	var badge := UI.label("", 11, Color("#fff4d0"), "bold", 3); badge.name = "Badge"
	badge.set_anchors_preset(Control.PRESET_TOP_RIGHT); badge.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	badge.offset_left = -UI.px(44); badge.offset_right = -UI.px(10); badge.offset_top = UI.px(CORNER_Y)
	b.add_child(badge)
	b.mouse_entered.connect(func(): _show_tip(b))
	b.mouse_exited.connect(func(): _hide_tip(b))
	b.focus_entered.connect(func(): _show_tip(b))
	b.focus_exited.connect(func(): if not b.is_hovered(): _hide_tip(b))
	b.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	return b

# the parts of a square command where the command card has them (build_box.gd dresses the build phase's buttons)
func _slot_dress(b: Button) -> void:
	b.set_meta("style", "slot")
	b.get_node("Cap").visible = true; b.get_node("Key").visible = true; b.get_node("Badge").visible = true; b.get_node("Name").visible = false
	for s in 4: b.set_focus_neighbor(s, NodePath())
	b.custom_minimum_size = Vector2(UI.px(CELL), UI.px(CELL))
	var g: Control = b.get_node("Glyph"); g.set_anchors_preset(Control.PRESET_FULL_RECT)
	g.offset_left = UI.px(8); g.offset_right = -UI.px(8); g.offset_top = UI.px(7); g.offset_bottom = -_cap_h() - UI.px(1)
	var pic: Control = b.get_node("Pic"); pic.set_anchors_preset(Control.PRESET_FULL_RECT)
	pic.offset_left = UI.px(5); pic.offset_right = -UI.px(5); pic.offset_top = UI.px(4); pic.offset_bottom = -UI.px(15)
	var cap: RichTextLabel = b.get_node("Cap"); cap.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	cap.offset_left = 0; cap.offset_right = 0; cap.offset_top = -_cap_h(); cap.offset_bottom = -UI.px(2)
	for f in ["normal_font_size", "bold_font_size"]: cap.add_theme_font_size_override(f, UI.fs(11.5))
	cap.add_theme_font_override("normal_font", UI.font("body"))
	b.get_node("Key").position = Vector2(UI.px(11), UI.px(CORNER_Y))

# the hotkey in a button's corner
func _key_label() -> Label:
	var key := UI.label("", 12, Color("#ffe08a"), "display", 3); key.name = "Key"
	key.set_anchors_preset(Control.PRESET_TOP_LEFT); key.position = Vector2(UI.px(11), UI.px(CORNER_Y))
	return key

# how far up a command its caption begins: higher in a small window, where it has its least size
func _cap_h() -> int:
	return UI.px(2) + ceili(UI.fs(11.5) * 1.2) if UI.small() else UI.px(19)

# a command's caption, or, where a small window's larger writing leaves no room for it, its short one: a price without its coin
func _cap_text(e: Dictionary, cap: RichTextLabel) -> String:
	var t: String = e.get("cap", "")
	if not UI.small(): return t
	var bare := _img.sub(t, "", true).strip_edges()
	var w: float = UI.font().get_string_size(_tags_off.sub(bare, "", true), HORIZONTAL_ALIGNMENT_LEFT, -1, cap.get_theme_font_size("normal_font_size")).x
	if w + (UI.px(12 * UI.boost * UI.text_k) + UI.px(5) if bare != t else 0) <= UI.px(CELL - 10): return t
	return e.get("short", bare)
static var _img := RegEx.create_from_string("\\[img[^\\]]*\\][^\\[]*\\[/img\\]")
static var _tags_off := RegEx.create_from_string("\\[[^\\]]*\\]")

# a tower's element and its faction beside that, for _picked()
static func pick_icons() -> Array:
	return ["Element", "Faction"].map(func(n):
		var t := TextureRect.new(); t.name = n; t.visible = false; t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; t.custom_minimum_size = Vector2.ONE * UI.px(20)
		t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED; t.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		return t)

# of: the side whose picks these are, or null for none
func _picked(on: Control, of, foes: bool) -> void:
	var el := on.find_child("Element", true, false) as TextureRect; var fa := on.find_child("Faction", true, false) as TextureRect
	el.visible = of != null and of.towerEl != ""
	if el.visible:
		el.texture = UI.icon_tex("e_" + of.towerEl)
		ElementTip.put(el, of.towerEl, CT.tower_shot(of.towerEl)); el.set_meta("foes", foes)
	fa.visible = of != null and of.towerFa != ""
	if fa.visible:
		fa.texture = UI.icon_tex("f_" + of.towerFa); fa.mouse_filter = Control.MOUSE_FILTER_PASS
		fa.tooltip_text = "+1 " + of.towerFa
		fa.accessibility_name = of.towerFa

func _tower_plaque(side: int) -> Control:
	var p := UI.panel("slab", Vector4(14, 7, 18, 8))
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var h := HBoxContainer.new(); h.add_theme_constant_override("separation", UI.px(8)); p.add_child(h)
	var crest := Widgets.Crest.new(); crest.side = side; crest.custom_minimum_size = Vector2(UI.px(36), UI.px(42)); crest.name = "Crest"
	var v := VBoxContainer.new(); v.add_theme_constant_override("separation", UI.px(2))
	var name_l := UI.label(("Your team" if ctl.players() > 1 else "You") if side == 0 else "Enemy", 16, P.TEXT, "display", 4); name_l.name = "Name"
	var bar := Widgets.Bar.new(); bar.side = side; bar.custom_minimum_size = Vector2(UI.px(200), UI.px(19))
	var num := UI.label("4000 / 4000", 13, Color.WHITE, "bold", 4); num.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; num.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	num.set_anchors_preset(Control.PRESET_FULL_RECT); bar.add_child(num)
	var nh := HBoxContainer.new(); nh.add_theme_constant_override("separation", UI.px(6)); nh.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var got := pick_icons(); var el: TextureRect = got[0]; var fa: TextureRect = got[1]
	nh.add_child(name_l); nh.add_child(el); nh.add_child(fa)
	if side == 1: nh.alignment = BoxContainer.ALIGNMENT_END; nh.move_child(el, 0); nh.move_child(fa, 0)
	v.add_child(nh); v.add_child(bar)
	if side == 0:
		h.add_child(crest); h.add_child(v); bar_you = bar; hp_you = num
	else:
		name_l.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		h.add_child(v); h.add_child(crest); bar_foe = bar; hp_foe = num
	return p

# the foe is another player's Echo: their name on Steam as they write it, no wider than the bar, and their commander's face for the crest
func _foe_is_player(l: Label, cmd) -> void:
	l.clip_text = true
	l.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	UI.style_label(l, 17, P.TEXT, "bold", 4)
	(l.get_parent().get_parent() as VBoxContainer).add_theme_constant_override("separation", UI.px(5))   # an underscore stays clear of the bar
	if cmd == null: return
	var crest: Control = tower_foe.find_child("Crest", true, false)
	var pic: Control = CUI.face(cmd, roundi(UI.px(44)))
	pic.name = "Commander"
	crest.add_sibling(pic)
	crest.visible = false

# the console's top edge (screen y): the wings and the middle
func console_top() -> float:
	return get_viewport().get_visible_rect().size.y - UI.px(SIDE_H)

func _layout() -> void:
	var vs := get_viewport().get_visible_rect().size
	var m := UI.px(10)
	# the console
	var lw := UI.px(LEFT_W); var rw := UI.px(RIGHT_W)
	var build := building()
	var ms: Vector2 = box.MAP if build else Vector2(LEFT_W, SIDE_H)
	map_panel.position = Vector2(0, vs.y - UI.px(ms.y)); map_panel.size = Vector2(UI.px(ms.x), UI.px(ms.y))
	cmd_panel.visible = not build
	cmd_panel.position = Vector2(vs.x - rw, vs.y - UI.px(SIDE_H)); cmd_panel.size = Vector2(rw, UI.px(SIDE_H))
	var ov := UI.px(26)
	var mid_x := lw + (vs.x - lw - rw) / 2.0
	var floor_y := vs.y - m
	box.layout(vs, build)
	if build:
		mid_x = box.mid_x; floor_y = box.top()
	else:
		if _shown == "damage":   # a plate of its own between the wings, as high as its rows need
			var dh: float = damage.height() + UI.px(22)
			mid_panel.position = Vector2(lw + UI.px(8), vs.y - dh - UI.px(8)); mid_panel.size = Vector2(vs.x - lw - rw - UI.px(16), dh)
		else:
			mid_panel.position = Vector2(lw - ov, vs.y - UI.px(MID_H)); mid_panel.size = Vector2(vs.x - lw - rw + ov * 2, UI.px(MID_H))
		if mid_panel.visible: floor_y = mid_panel.position.y
	# the strip over the middle, or over the hand while nothing is selected
	var sw := minf(vs.x - lw - rw - UI.px(8), UI.px(560))
	strip_txt.custom_minimum_size.x = sw - UI.px(52)
	hint_txt.custom_minimum_size.x = sw - UI.px(52)
	strip_panel.custom_minimum_size.x = sw
	strip_panel.size = Vector2(sw, 0); strip_panel.reset_size()
	strip_panel.position = Vector2(mid_x - strip_panel.size.x / 2.0, floor_y - strip_panel.size.y - UI.px(2))
	whose.reset_size()
	whose.position = Vector2(mid_x - whose.size.x / 2.0, floor_y - whose.size.y - UI.px(4))
	# the top
	quit_btn.reset_size(); quit_btn.position = Vector2(m, m)
	var rp: Control = root.get_node("RoundPlaque")
	rp.reset_size()
	rp.position = Vector2(vs.x / 2.0 - rp.size.x / 2.0, UI.px(4))
	tower_you.reset_size(); tower_foe.reset_size()
	tower_you.position = Vector2(rp.position.x - tower_you.size.x - UI.px(6), m)
	tower_foe.position = Vector2(rp.position.x + rp.size.x + UI.px(6), m)
	foe_gold.reset_size()
	foe_gold.position = Vector2(maxf(rp.position.x + rp.size.x + UI.px(4), tower_foe.position.x + tower_foe.size.x - foe_gold.size.x), tower_foe.position.y + tower_foe.size.y + UI.px(4))
	gold_panel.reset_size()
	gold_panel.position = Vector2(vs.x - gold_panel.size.x - m, m)
	# a narrow screen: gold sits under the enemy tower's plaque and its gold instead of beside them
	if gold_panel.position.x < tower_foe.position.x + tower_foe.size.x + UI.px(6):
		gold_panel.position.y = foe_gold.position.y + foe_gold.size.y + UI.px(6)
	bonuses.reset_size()
	bonuses.position = Vector2(m, quit_btn.position.y + quit_btn.size.y + UI.px(8))
	if partners.width != gold_panel.size.x:   # the gold plate has another size now
		partners.width = gold_panel.size.x
		partners.refresh(ctl, pad_mode)
	partners.reset_size()
	partners.position = Vector2(vs.x - partners.size.x - m, gold_panel.position.y + gold_panel.size.y + UI.px(5))
	# the small deck buttons of a fight reach out to the enemy's gold: it gives way to the left, or the buttons go under it
	if partners.visible and Rect2(partners.position, partners.size).grow(UI.px(3)).intersects(Rect2(foe_gold.position, foe_gold.size)):
		var left: float = partners.position.x - foe_gold.size.x - UI.px(4)
		if left >= rp.position.x + rp.size.x + UI.px(4): foe_gold.position.x = left
		else: partners.position.y = foe_gold.position.y + foe_gold.size.y + UI.px(5)
	scouting.custom_minimum_size.x = UI.px(190)
	scouting.reset_size()
	for c in [twist_chips, last_chip, overtime_chip]: c.reset_size()
	var under := rp.position.y + rp.size.y + UI.px(4)
	# a wide chip under the round pushes the enemy's gold aside; where there is no room for both, the chips go under it
	var wide: float = [twist_chips, last_chip, overtime_chip].reduce(func(w, c): return maxf(w, c.size.x if c.visible else 0.0), 0.0)
	var aside := maxf(foe_gold.position.x, vs.x / 2.0 + wide / 2.0 + UI.px(6))
	if aside + foe_gold.size.x + UI.px(6) <= minf(gold_panel.position.x, partners.position.x if partners.visible else INF): foe_gold.position.x = aside
	elif aside > foe_gold.position.x: under = maxf(under, foe_gold.position.y + foe_gold.size.y + UI.px(4))
	twist_chips.position = Vector2(vs.x / 2.0 - twist_chips.size.x / 2.0, under)
	var cy := twist_chips.position.y + (twist_chips.size.y + UI.px(3) if twist_chips.get_child_count() else 0.0)
	last_chip.position = Vector2(vs.x / 2.0 - last_chip.size.x / 2.0, cy)
	if last_chip.visible: cy += last_chip.size.y + UI.px(3)
	overtime_chip.position = Vector2(vs.x / 2.0 - overtime_chip.size.x / 2.0, cy)
	if overtime_chip.visible: cy += overtime_chip.size.y + UI.px(3)
	news.reset_size()
	if vs.x / 2.0 + news.size.x / 2.0 > foe_gold.position.x: cy = maxf(cy, foe_gold.position.y + foe_gold.size.y + UI.px(4))
	news.position = Vector2(vs.x / 2.0 - news.size.x / 2.0, cy)
	prompt_lbl.reset_size()
	prompt_lbl.position = Vector2(vs.x / 2.0 - prompt_lbl.size.x / 2.0, (whose.position.y if whose.visible else strip_panel.position.y if strip_panel.visible else floor_y) - prompt_lbl.size.y - UI.px(4))
	var rib := banner.get_node("Ribbon") as Widgets.Ribbon
	UI.style_label(banner_lbl, 58, banner_lbl.get_theme_color("font_color"), "display", 8)
	banner_lbl.reset_size(); banner_sub.reset_size()
	var room := vs.x * 0.66
	if banner_lbl.size.x > room:   # two twists with long names
		banner_lbl.add_theme_font_size_override("font_size", floori(banner_lbl.get_theme_font_size("font_size") * room / banner_lbl.size.x)); banner_lbl.reset_size()
	var bw := maxf(maxf(banner_lbl.size.x, banner_sub.size.x) + UI.px(160), banner_lbl.size.x / 0.84)
	var by := (UI.px(80) + console_top()) * 0.42
	if ctl and ctl.outpost() and ctl.st.phase == "combat": by = console_top() - UI.px(85)   # clear of the outpost, where new units come down
	rib.grow = banner_sub.size.y * (1.0 - 1.0 / maxi(1, banner_sub.get_line_count()))   # a line for each twist
	rib.size = Vector2(bw, UI.px(130) + rib.grow); rib.position = Vector2(vs.x / 2.0 - bw / 2.0, by - UI.px(65))
	banner_lbl.position = Vector2(vs.x / 2.0 - banner_lbl.size.x / 2.0, by - UI.px(56))
	banner_sub.position = Vector2(vs.x / 2.0 - banner_sub.size.x / 2.0, by + UI.px(16))
	if view and view.camera:
		view.camera.set_inset(Vector2(UI.px(70) / vs.y, (UI.px(SIDE_H) - UI.px(10)) / vs.y))
	_place_scouting(vs, m)
	_place_tip(vs, m)

# under the gold and the partners
func _place_scouting(vs: Vector2, m: float) -> void:
	var over: Control = partners if partners.visible else gold_panel
	scouting.position = Vector2(vs.x - scouting.size.x - m, over.position.y + over.size.y + UI.px(6))
	# where the enemy's gold reaches in to where your unit's verdicts come up beside the list, the list keeps under it
	if foe_gold.visible and foe_gold.position.x + foe_gold.size.x > scouting.position.x - UI.px(150): scouting.position.y = maxf(scouting.position.y, foe_gold.position.y + foe_gold.size.y + UI.px(4))

# the tooltip: over the command card for a command, over the console for a chip, beside a floating list for its rows
func _place_tip(vs: Vector2, m: float) -> void:
	if not tip.visible: return
	tip.reset_size()
	if building() and _tip_from != null and is_instance_valid(_tip_from) and not [bonuses, partners, scouting, foe_gold].any(func(l): return l.is_ancestor_of(_tip_from)):
		tip.position = box.tip_at(_tip_from, tip.size, vs, m); return
	var over_card := Vector2(vs.x - tip.size.x - m, cmd_panel.position.y - tip.size.y - UI.px(4))
	if _tip_from == null or not is_instance_valid(_tip_from) or cmd_panel.is_ancestor_of(_tip_from):
		tip.position = over_card; return
	var r := _tip_from.get_global_rect()
	var over := mid_panel.position.y if prompt_lbl.text == "" else minf(mid_panel.position.y, prompt_lbl.position.y)   # over a controller's prompts too
	var at := Vector2(r.position.x, over - tip.size.y - UI.px(4))
	if bonuses.is_ancestor_of(_tip_from): at = Vector2(bonuses.position.x + bonuses.size.x + UI.px(6), r.position.y - UI.px(12))
	elif partners.is_ancestor_of(_tip_from): at = Vector2(minf(partners.position.x, r.position.x) - tip.size.x - UI.px(6), r.position.y - UI.px(6))
	elif foe_gold.is_ancestor_of(_tip_from): at = Vector2(minf(r.position.x, foe_gold.position.x + foe_gold.size.x - tip.size.x), foe_gold.position.y + foe_gold.size.y + UI.px(4))
	elif scouting.is_ancestor_of(_tip_from): at = Vector2(scouting.position.x - scouting.beside() - tip.size.x - UI.px(6), r.position.y - UI.px(12))
	tip.position = at.clamp(Vector2(m, m), (vs - tip.size - Vector2(m, m)).max(Vector2(m, m)))

# ---------- the command card ----------
# the loadout's cards become command buttons (their pictures render once, model_shots.gd)
func _build_shelf() -> void:
	for id in cards:
		var c: Dictionary = cards[id]
		if not is_instance_valid(c.button): continue
		if c.button.get_parent(): c.button.get_parent().remove_child(c.button)   # or the next battle's card of the same name would get another
		c.button.queue_free()
	cards.clear()
	for def in ctl.side().loadout:
		var id: String = def.id
		var b := _cmd_button("Card_" + id, "cmd")
		var pic: TextureRect = b.get_node("Pic")
		pic.texture = shots.get_tex(def) if shots else null
		var here: Dictionary = ctl.as_here(def)   # its faction and element as they are in this battle
		CardPaint.hand(b).show_tags(here.faction, here.element)   # build_box.gd puts it under the picture and the name
		for corner in ["Key", "Badge"]: b.get_node(corner).add_theme_constant_override("outline_size", UI.px(4)); b.get_node(corner).add_theme_color_override("font_outline_color", Color(0.06, 0.04, 0.05, 0.9))   # the ground may be light
		b.add_child(RollMark.new().setup(def, {"pip": UI.px(4.6), "line": UI.px(2.2), "radius": UI.px(6), "pips_top": true}))
		_put_trait(b, def)
		var strip := ColorRect.new(); strip.color = Color(RCOL.get(def.get("rarity", "Bronze"), "#D29A63")); strip.mouse_filter = Control.MOUSE_FILTER_IGNORE
		strip.set_anchors_preset(Control.PRESET_BOTTOM_WIDE); strip.offset_top = -UI.px(4); strip.offset_bottom = -UI.px(1); strip.offset_left = UI.px(10); strip.offset_right = -UI.px(10)
		b.add_child(strip)
		b.get_node("Name").text = def.name
		var kin := HBoxContainer.new(); kin.name = "Kin"; kin.mouse_filter = Control.MOUSE_FILTER_IGNORE; kin.add_theme_constant_override("separation", UI.px(1))   # both as icons in the right corner
		for t in ["f_" + here.faction, "e_" + here.element]: kin.add_child(Lists._icon(UI.icon_tex(t), 19))
		b.add_child(kin)
		if def.get("unit") != null: # its units' damage type in the left corner beside the price, their armor in the right
			var u: Dictionary = ctl.card_unit(def)
			for k in 2:
				var ty: Control = Lists._icon(UI.icon_tex("k_" + str([u.dt, u.at][k])), 18)
				ty.name = ["DamageType", "ArmorType"][k]
				b.add_child(ty)
			if CT.role(def) != "":   # and what they are good for (docs/roles.md), under the hotkey
				var what: Control = Lists._icon(Icons.role(CT.role(def)), ROLE_PX)
				what.name = "Role"
				b.add_child(what)
		b.pressed.connect(func(): ctl.select_card(id); card_pressed.emit(id))
		cards[id] = {"button": b, "price": b.get_node("Cap"), "owned": b.get_node("Badge"), "pic": pic, "def": def}
	if shots and not shots.ready_one.is_connected(_on_shot): shots.ready_one.connect(_on_shot)

# the trait a building was found with: its badge on the right of the picture (build_box.gd puts it there)
const TRAIT_PX := 26.0
const ROLE_PX := 22
func _put_trait(b: Button, def: Dictionary) -> void:
	if TraitMark.of(def) == "": return
	var t := TraitMark.badge(TraitMark.of(def), UI.px(TRAIT_PX))
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE   # the button's own tooltip says it
	b.add_child(t)

# the art set changed (Settings > Debug): the cards show the other set's pictures (rendered as they come)
func refresh_pictures() -> void:
	for cid in cards:
		var c: Dictionary = cards[cid]
		c.pic.texture = shots.get_tex(c.def) if shots else null

func _on_shot(_id: String) -> void:
	for cid in cards:
		var c: Dictionary = cards[cid]
		if c.pic.texture == null: c.pic.texture = shots.get_tex(c.def)

# what can be pressed now: [{btn, at, key, cap, glyph, badge, tip, enabled, sel}], null for an empty place. In a fight the twelve places of
# the command card; in the build phase the hand's ten first, then the rest, each with its place in "at" (build_box.gd)
func _commands() -> Array:
	var out: Array = []
	out.resize(12)
	var st: Dictionary = ctl.st
	var phase: String = st.phase
	if phase == "build": return _build_commands()
	if phase == "combat" and ctl.net != null:
		_vote_cmds(out)
	elif phase == "combat":
		for k in 3:
			var v: int = [1, 2, 4][k]
			var sb := _named_cmd("Speed%d" % v)
			out[k] = {"btn": sb, "key": str(v), "glyph": "speed%d" % v, "cap": "×%d" % v, "enabled": true, "sel": ctl.speed == v,
				"tip": "[b][color=#f0cf85]Speed ×%d[/color][/b]  [color=#ffe08a](%d)[/color]" % [v, v], "act": func(): ctl.set_speed(v); refresh()}
		out[3] = {"btn": speed_btn, "key": "T", "glyph": "speed", "cap": "×%d" % ctl.speed, "enabled": true,
			"tip": "[b][color=#f0cf85]Fast-forward[/color][/b]  [color=#ffe08a](T)[/color]"}
	if phase == "combat":
		out[4] = _target_cmd()
		if ctl.sel_unit >= 0 or ctl.sel_tower or ctl.sel_uid:
			out[7] = {"btn": _named_cmd("CloseUnit"), "key": "Esc", "glyph": "cancel", "cap": "Close", "enabled": true, "tip": "[b][color=#f0cf85]Deselect[/color][/b]  [color=#ffe08a](Esc)[/color]",
				"act": func(): ctl.deselect()}
	return out

# your tower's target (Evan, 2026-12-25): selects the tower; pressed again with a target picked, it is back to the nearest
func _target_cmd() -> Dictionary:
	var k := Keys.label("Target")
	var auto: bool = ctl.sel_tower and ctl.aim_id() != 0
	return {"btn": _named_cmd("Target"), "key": k, "glyph": "auto" if auto else "tower", "cap": "Auto" if auto else "Target", "enabled": true, "sel": ctl.sel_tower,
		"tip": "[b][color=#f0cf85]%s[/color][/b]  [color=#ffe08a](%s)[/color]\n%s" % (["Auto", k, "Your tower attacks the nearest enemy."] if auto else ["Tower target", k, "Pick an enemy for your tower to attack."]),
		"act": func(): ctl.select_tower()}

func _build_commands() -> Array:
	var st: Dictionary = ctl.st
	var s = ctl.side()
	var out: Array = []
	out.resize(ctl.HAND)
	if DamageList.has_last(ctl): out.append(_last_cmd())
	var sp: Dictionary = ctl.strip()
	var b = ctl.building(ctl.sel_uid)
	var ids: Array = ctl.page_ids()
	var picking: bool = ctl.picking()   # the number keys are the boxes' meanwhile
	var picked: Array = ctl.held().map(func(b): return b.def.id)
	var n := 0
	for id in ids:
		if n >= ctl.HAND or not cards.has(id): break
		var c: Dictionary = cards[id]
		var def: Dictionary = c.def
		var key := str((n + 1) % 10)
		var pr: float = ctl.price(def)
		var own: int = ctl.owned(def)
		var hs: int = ctl.head_start(id)
		var tipt := "[b][color=#f0cf85]%s[/color][/b]  [color=#ffe08a](%s)[/color]\n%s%s   %s   %s\n" % [def.name, key, RollMark.word_bb(RollMark.of(def)) + "   " + Heroes.word_bb(def), _tags(def, 18),
			Icons.footprint_bb(CT.cells_of(def), UI.px(8)), UI.coin(pr, 15)]
		var ct: Dictionary = ctl.card_text(def)
		if def.get("unit") != null: tipt += "[b][color=#f0cf85]%s[/color][/b]  %s\n" % [CT.unit_lead(def), UI.img(Icons.role_file(CT.role(def)), 18) + " " + CT.role(def)]
		tipt += ("[b]%s:[/b] " % ct.a if ct.a != "" else "") + str(ct.d) + ("\n" + Heroes.later_bb(def, 1, true) if Heroes.is_one(def) else "") + _trait_line(def) + "\n" + ElementTip.bb(ctl.as_here(def).element, 15, true)
		if def.get("unit") != null: # its damage and armor by name; what they are good and bad against shows beside the enemies met
			var u: Dictionary = ctl.card_unit(def)
			tipt += "\n%s %s   %s %s" % [UI.img("k_" + str(u.dt), 17), u.dt, UI.img("k_" + str(u.at), 17), CT.arm_name(u.at)]
		if ctl.wakes(def): tipt += "\n[color=#cfe0ff]Spawns in round %d[/color]" % ctl.wakes(def)
		if id in picked:   # picked up: placed again for free, at its level
			out[n] = {"btn": c.button, "key": "" if picking else key, "cap": "[color=#ffe08a]Lv %d[/color]" % ctl.card_level(id), "at": "hand", "sel": ctl.sel_card == id, "enabled": true, "tip": tipt + "\n[color=#9fe0a0]Free, at Lv %d[/color]" % ctl.card_level(id)}
			n += 1
			continue
		if own: tipt += "\n[color=#d8cbb0]%d built[/color]" % own
		if hs > 0: tipt += "\n[color=#9fe0a0]Starts at Lv %d[/color]" % (1 + hs)
		out[n] = {"btn": c.button, "key": "" if picking else key, "cap": ("[color=#ff8a70]%s[/color]" if s.gold < pr else "%s") % UI.coin(pr, 16), "enabled": true,
			"at": "hand", "sel": ctl.sel_card == id, "poor": s.gold < pr, "badge": ("Lv%d" % (1 + hs)) if hs > 0 else "", "tip": tipt}
		n += 1
	if ctl.pages() > 1:
		var mo := _named_cmd("MoreCards")
		out[ctl.PAGE] = {"btn": mo, "key": "0", "glyph": "more", "cap": "More", "at": "hand", "badge": "%d/%d" % [ctl.card_page + 1, ctl.pages()], "enabled": true,
			"tip": "[b][color=#f0cf85]More buildings[/color][/b]  [color=#ffe08a](0)[/color]", "act": func(): ctl.next_page()}
	var land: String = ctl.land_id()
	if land != "": out.append(_land_cmd(GD.DEF[land], picking))
	# the box's actions
	if picking:
		var keep: bool = ctl.picking_element() and ctl.can_retune()
		out.append({"btn": _named_cmd("Deselect"), "at": "box", "key": "Esc", "glyph": "cancel", "cap": "Keep" if keep else ("Close" if ctl.picking_tame() else "Later"), "enabled": true,
			"tip": "[b][color=#f0cf85]" + ("Keep it" if keep else ("Close" if ctl.picking_tame() else "Pick later")) + "[/color][/b]  [color=#ffe08a](Esc)[/color]", "act": func(): ctl.deselect()})
	elif ctl.looking() and b != null:   # a teammate's: to read
		out.append({"btn": _named_cmd("Deselect"), "at": "close", "glyph": "cancel", "enabled": true, "tip": "[b][color=#f0cf85]Close[/color][/b]  [color=#ffe08a](Esc)[/color]", "act": func(): ctl.deselect()})
	elif sp.mode == "building" and b != null:
		var def: Dictionary = b.def
		if sp.pending or sp.at_pick:
			for p in ["A", "B"]:
				var x: Dictionary = def.paths[p]
				out.append({"btn": _named_cmd("Path" + p), "at": "path" + p, "key": Keys.label("Path" + p), "glyph": "upgrade", "cap": "Pick" if sp.pending else "Upgrade " + _price(sp.cost),
					"enabled": sp.pending or sp.can_upgrade, "kind": "gold" if sp.pending or sp.can_upgrade else "cmd",
					"tip": "[b][color=#f0cf85]%s[/color][/b]  [color=#ffe08a](%s)[/color]\n%s%s" % [x.name, Keys.label("Path" + p), x.text, "" if sp.pending else "\n" + ctl.next_level()],
					"act": func(): ctl.path_button(p)})
		elif not Heroes.is_one(def):   # a hero's level is his own to earn
			out.append({"btn": _named_cmd("Upgrade"), "at": "box", "key": "U", "glyph": "upgrade", "cap": "Upgrade\n" + _price(sp.cost), "enabled": sp.can_upgrade, "kind": "gold" if sp.can_upgrade else "cmd",
				"tip": "[b][color=#f0cf85]Upgrade to Lv %d[/color][/b]  [color=#ffe08a](U)[/color]\n%s" % [b.level + 1, ctl.next_level()], "act": func(): ctl.upgrade()})
		if ctl.can_road(): out.append(_road_cmd())
		if ctl.can_ahead(): out.append(_ahead_cmd())
		if ctl.can_blade(): out.append(_blade_cmd())
		out.append({"btn": _named_cmd("PickUp"), "at": "box", "key": Keys.label("PickUp"), "glyph": "move", "cap": "Pick up", "enabled": true,
			"tip": "[b][color=#f0cf85]Pick up %s[/color][/b]  [color=#ffe08a](%s)[/color]\nPlace it again for free, at the same level." % [def.name, Keys.label("PickUp")], "act": func(): ctl.pick_up()})
		out.append(_sell_cmd(sp, def))
		out.append({"btn": _named_cmd("Deselect"), "at": "close", "glyph": "cancel", "enabled": true, "tip": "[b][color=#f0cf85]Close[/color][/b]  [color=#ffe08a](Esc)[/color]", "act": func(): ctl.deselect()})
	elif sp.mode in ["placing", "picked"]:
		if sp.turnable: out.append(_turn_cmd())
		if ctl.can_road(): out.append(_road_cmd())
		if sp.mode == "picked": out.append(_sell_cmd(sp, GD.DEF[ctl.sel_card]))
		out.append({"btn": _named_cmd("CancelPlacing"), "at": "box", "key": "Esc", "glyph": "cancel", "cap": "Cancel", "enabled": true,
			"tip": "[b][color=#f0cf85]%s[/color][/b]  [color=#ffe08a](Esc, B or right click)[/color]" % ("Stop placing" if sp.mode == "placing" else "Keep it for later"), "act": func(): ctl.deselect()})
	elif ctl.sel_unit >= 0:
		out.append({"btn": _named_cmd("CloseUnit"), "at": "close", "glyph": "cancel", "enabled": true, "tip": "[b][color=#f0cf85]Close[/color][/b]  [color=#ffe08a](Esc)[/color]", "act": func(): ctl.deselect()})
	# on the gold mine and the tower
	var mc = ctl.mine_cost()
	var mine := {"at": "mine", "btn": mine_btn, "key": "G", "glyph": "upgrade" if mc != null else "", "cap": ("Closed" if s.twists.has("veins") else "Max") if mc == null else UI.coin(mc, 15), "kind": "gold" if mc != null and s.gold >= mc else "cmd", "enabled": mc != null and s.gold >= mc,
		"tip": "[b][color=#f0cf85]Gold mine[/color][/b] Lv %d  [color=#ffe08a](G)[/color]\n" % s.mine + ("[color=#b8ad99]%s[/color]" % ("No gold mines this battle" if s.twists.has("veins") else "Max level") if mc == null else ("+%d income. " % roundi(Sim.mineGain(s)) if box.short_mine() else "") + "Pays back in %d rounds." % Sim.minePays(s))}
	var tc = ctl.tower_cost()
	var tg: Dictionary = ctl.tower_gain()
	var tl: int = s.towerLvl
	var el: String = s.towerEl
	var head := "[b][color=#f0cf85]%s[/color][/b] Lv %d  [color=#ffe08a](T)[/color]\n" % ["Your tower" if ctl.players() > 1 else "Tower", tl]
	if el != "": head += "%s %s\n" % [UI.img("e_" + el, 16), CT.tower_shot(el)]
	var fa: String = s.towerFa
	if fa != "": head += "%s +1 %s\n" % [UI.img("f_" + fa, 16), fa]
	var part := 1.0
	if s.cmd != null and ctl.players() == 1:   # what the commander's tower deals now
		part = Sim.cmdV(s, "towerPart", 1.0)
		head += "%s [b]%s[/b] damage a shot%s\n" % [UI.img("s_dmg", 16), ctl._r1(Sim.towerPower(st, s)), ", two at once" if Sim.cmdV(s, "towerShots") > 1 else ""]
	var tower := {"at": "tower", "btn": tower_btn, "key": "T", "glyph": "upgrade" if tc != null else "", "cap": "Max" if tc == null else UI.coin(tc, 15), "kind": "gold" if tc != null and s.gold >= tc else "cmd", "enabled": tc != null and s.gold >= tc,
		"tip": head + ("[color=#b8ad99]Max level[/color]" if tc == null else ("+%d health for the team's tower, +%s damage for your shots. Upgrade for %s." if ctl.players() > 1 else "+%d health, +%s damage. Upgrade for %s.") % [roundi(tg.hp), ctl._n(snappedf(tg.dmg * part, 0.1)), UI.coin(tc, 14)])}
	if tl < int(Sim.C("towerElementAt")): tower.tip += "\n[color=#b8ad99]%s[/color]" % ("Then pick its element." if el == "" else "Then it counts as one %s building." % el)
	elif tl < int(Sim.C("towerFactionAt")): tower.tip += "\n[color=#b8ad99]%s[/color]" % ("Lv %d: pick a faction, +1 to its bonus." % int(Sim.C("towerFactionAt")))
	if ctl.needs_element() and ctl.picking_element() or ctl.needs_faction() and ctl.picking_faction(): tower.merge({"cap": "Pick", "glyph": "", "kind": "cmd", "enabled": false}, true)   # the choices are up already
	elif ctl.needs_element(): tower.merge({"cap": "Element", "glyph": "", "enabled": true, "kind": "gold", "tip": head + "Pick its element."}, true)
	elif ctl.needs_faction(): tower.merge({"cap": "Faction", "glyph": "", "enabled": true, "kind": "gold", "tip": head + "Pick a faction."}, true)
	out.append(mine); out.append(tower)
	if ctl.can_retune():
		out.append({"btn": _named_cmd("TowerElement"), "at": "tower", "key": Keys.label("TowerElement"), "pic": "e_" + el, "cap": "Element", "enabled": true, "sel": ctl.picking_element(),
			"tip": "[b][color=#f0cf85]Tower's element[/color][/b]  [color=#ffe08a](%s)[/color]\nChange it before round 1 starts." % Keys.label("TowerElement"),
			"act": func(): ctl.deselect() if ctl.picking_element() else ctl.open_tower("element")})
	if ctl.can_tame():   # Fenja's, beside her tower too
		var pet: int = s.pet
		var some: bool = pet < 0 and range(s.cages.size()).any(func(i): return Sim.tameCost(s, i) <= s.gold)
		out.append({"btn": _named_cmd("Tame"), "at": "tower", "key": Keys.label("Tame"), "pic": "f_Beastkin", "cap": "Tame" if pet < 0 else "[color=#9fe0a0]Tamed[/color]", "enabled": true, "kind": "gold" if some else "cmd", "sel": ctl.picking_tame(),
			"tip": "[b][color=#f0cf85]Tame[/color][/b]  [color=#ffe08a](%s)[/color]\n%s" % [Keys.label("Tame"), "Pick an enemy you killed. It fights for you until it dies." if pet < 0 else "%s joins you next round." % s.cages[pet].name],
			"act": func(): ctl.deselect() if ctl.picking_tame() else ctl.open_tower("tame")})
	out.append(_ready_cmd() if ctl.net != null else {"btn": start_btn, "at": "fight", "key": "F", "glyph": "start", "cap": "Fight", "enabled": true, "kind": "gold",
		"tip": "[b][color=#f0cf85]Start round %d[/color][/b]  [color=#ffe08a](F)[/color]" % st.round})
	return out

# co-op: everyone taps Ready, the host starts the round
func _ready_cmd() -> Dictionary:
	var rc: Array = ctl.net.battle_ready_count()
	var mine: bool = ctl.net.battle_is_ready()
	return {"btn": start_btn, "at": "fight", "key": "F", "glyph": "start", "cap": ("Ready %d/%d" if mine else "Ready? %d/%d") % [rc[0], rc[1]], "short": "%d/%d" % [rc[0], rc[1]],
		"enabled": true, "kind": "cmd" if mine else "gold",
		"tip": ("[b][color=#f0cf85]Ready %d of %d[/color][/b]  [color=#ffe08a](F)[/color]\n" % [rc[0], rc[1]]) +
			("Press again to wait. " if mine else "") + "Round %d starts when everyone is ready." % ctl.st.round}

# co-op: the three speeds with the faces of who voted for each (Evan, 2026-12-24: "You should be able to vote for the combat speed
# in coop"); the gold frame is on the one the fight runs at
func _vote_cmds(out: Array) -> void:
	var sp: Dictionary = ctl.net.battle_speeds()
	for k in 3:
		var v: int = [1, 2, 4][k]
		var by := range(sp.votes.size()).filter(func(p): return sp.votes[p] == v)
		var who := ", ".join(by.map(func(p): return "[color=%s]%s[/color]" % [Coop.text_hex(p), ctl.partner_name(p).replace("[", "[lb]")]))
		out[k] = {"btn": _named_cmd("Speed%d" % v), "key": str(v), "glyph": "" if by.size() else "speed%d" % v, "cap": "×%d" % v, "enabled": true, "sel": sp.on == v, "votes": by,
			"tip": "[b][color=#f0cf85]Vote for ×%d[/color][/b]  [color=#ffe08a](%d)[/color]\n%sMost votes win. On a tie, the slower speed." % [v, v, who + "\n" if by.size() else ""],
			"act": func(): ctl.set_speed(v); refresh()}

# the voters' faces on a speed's button. One that has just come over from another speed pops once
var _voted := {}   # what each player last voted for: {player: speed button's name}
func _show_votes(b: Button, by: Array) -> void:
	var sig := str([by, UI.k])
	if b.get_meta("votes", "") == sig: return
	b.set_meta("votes", sig)
	var old := b.get_node_or_null("Voters")
	if old: b.remove_child(old); old.queue_free()
	if by.is_empty(): return
	var box := Control.new(); box.name = "Voters"
	box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(box)
	var size := 32.0 if by.size() == 1 else (20.0 if by.size() == 2 else 18.0)
	var cols := mini(by.size(), 2)
	var rows := ceili(by.size() / 2.0)
	var gap := 2.0
	var room := Rect2(16, 7, CELL - 16 - 6, 38)   # right of the key, over the caption
	for i in by.size():
		var p: int = by[i]
		var in_row := mini(cols, by.size() - i / 2 * 2)
		var f: Control = Partners._face({"p": p, "cmd": ctl.st.sides[2 * p].cmd, "away": false}, size)
		f.name = "Vote%d" % p
		var at := room.get_center() + Vector2((i % 2 - (in_row - 1) / 2.0) * (size + gap), (i / 2 - (rows - 1) / 2.0) * (size + gap)) - Vector2.ONE * size / 2
		f.position = Vector2(UI.px(at.x), UI.px(at.y))
		box.add_child(f)
		if _voted.get(p, b.name) != b.name and not calm:
			f.pivot_offset = f.custom_minimum_size / 2
			f.scale = Vector2.ONE * 1.5
			f.create_tween().tween_property(f, "scale", Vector2.ONE, 0.25).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		if _voted.get(p, b.name) != b.name and 2 * p != ctl.me: UI.sfx("click")
		_voted[p] = b.name

# while building: the damage list of the round before (Evan, 2026-12-26)
func _last_cmd() -> Dictionary:
	return {"btn": _named_cmd("LastRound"), "at": "last", "key": Keys.label("LastRound"), "pic": "s_dmg", "cap": "Last round", "enabled": true, "sel": ctl.last_open,
		"act": func(): box.toggle_last()}

# the land for sale this round, last in the hand: its shape and its price
func _land_cmd(def: Dictionary, picking: bool) -> Dictionary:
	var pr: float = ctl.price(def)
	var s = ctl.side()
	var b := _named_cmd("Land")
	(b.get_node("Name") as Label).text = "Land"
	(b.get_node("Pic") as TextureRect).texture = Icons.plot(CT.cells_of(def), UI.px(26))
	return {"btn": b, "at": "hand", "key": "" if picking else Keys.label("Land"), "cap": ("[color=#ff8a70]%s[/color]" if s.gold < pr else "%s") % UI.coin(pr, 16) if pr > 0 else "[color=#9fe0a0]Free[/color]", "enabled": true,
		"sel": ctl.sel_card == def.id, "poor": s.gold < pr, "act": func(): ctl.select_card(def.id); card_pressed.emit(def.id),
		"tip": "[b][color=#f0cf85]Land[/color][/b]  [color=#ffe08a](%s)[/color]\n+%d tiles for this battle. Place it against your base.\nA new piece each round." % [Keys.label("Land"), def.cells.size()]}

func _turn_cmd() -> Dictionary:
	return {"btn": _named_cmd("Turn"), "at": "box", "key": "R", "glyph": "turn", "cap": "Turn", "enabled": true,
		"tip": "[b][color=#f0cf85]Turn[/color][/b]  [color=#ffe08a](R)[/color]", "act": func(): ctl.turn()}

# Split Lane: which road its units take; a press sends them down the other one
func _road_cmd() -> Dictionary:
	var r: int = ctl.road()
	return {"btn": _named_cmd("Road"), "at": "box", "key": Keys.label("Road"), "pic": "road_%d" % r, "cap": "Lane", "enabled": true,
		"tip": "[b][color=#f0cf85]Switch lane[/color][/b]  [color=#ffe08a](%s)[/color]" % Keys.label("Road"), "act": func(): ctl.flip_road()}

# The Outpost: whether this building sends its units there while you hold it; a press picks it or takes the pick back
func _ahead_cmd() -> Dictionary:
	var on: bool = ctl.ahead()
	return {"btn": _named_cmd("Road"), "at": "box", "key": Keys.label("Road"), "pic": "outpost_%d" % int(on), "cap": "Outpost", "enabled": true, "sel": on,
		"tip": "[b][color=#f0cf85]%s[/color][/b]  [color=#ffe08a](%s)[/color]\nUp to %d buildings, while you hold it." % ["Back to your base" if on else "Spawn at the outpost", Keys.label("Road"), int(ctl.st.twists.outpost.n)],
		"act": func(): ctl.flip_ahead()}

# The Golden Blade: whether this building's first unit brings it; a press gives it the blade
func _blade_cmd() -> Dictionary:
	var on: bool = ctl.shown() == ctl.bringer()
	return {"btn": _named_cmd("Road"), "at": "box", "key": Keys.label("Road"), "pic": "blade_%d" % int(on), "cap": "Blade", "enabled": true, "sel": on,
		"tip": "[b][color=#f0cf85]%s[/color][/b]  [color=#ffe08a](%s)[/color]\nThe first unit it spawns starts the round with it." % ["Has the blade" if on else "Give it the blade", Keys.label("Road")],
		"act": func(): ctl.give_blade()}

func _price(c: float) -> String: return "[color=#9fe0a0]Free[/color]" if c <= 0 else UI.coin(c, 16)

func _sell_cmd(sp: Dictionary, def: Dictionary) -> Dictionary:
	return {"btn": _named_cmd("Sell"), "at": "box", "key": Keys.label("Sell"), "glyph": "sell", "cap": "Sell\n%s +%s" % [UI.img("coin", 16), CT.whole(sp.sell)], "enabled": true,
		"tip": "[b][color=#f0cf85]Sell %s[/color][/b]  [color=#ffe08a](%s)[/color]%s" % [def.name, Keys.label("Sell"), "\nFull refund this round" if sp.full_refund else ""],
		"act": func(): ctl.sell()}

# the command buttons that are off the card just now: they have no parent, so they are freed by hand
func _loose() -> Array:
	return ([start_btn, speed_btn, mine_btn, tower_btn] + _named.values() + cards.values().map(func(c): return c.button)).filter(
		func(b): return is_instance_valid(b) and b.get_parent() == null)

func _notification(what: int) -> void:
	if what == NOTIFICATION_PREDELETE:
		for b in _loose(): b.free()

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

# the hotkey behind a command's name in its tooltip: "Upgrade to level 2  (U)". With a controller in use it is left out
static var _key_in_tip := RegEx.create_from_string("  \\[color=#ffe08a\\]\\([^)]*\\)\\[/color\\]")

func _cmd_refresh() -> void:
	var cmds := _commands()
	_cmds = cmds
	var used := {}
	var build := building()
	if not build:
		for i in 12: if cmds[i] == null: for c in slots[i].get_children(): slots[i].remove_child(c)
	for i in cmds.size():
		var e = cmds[i]
		if e == null: continue
		var b: Button = e.btn
		used[b] = true
		var s: Control = box.place_for(e.at) if build else slots[i]
		if b.get_parent() != s:
			if b.get_parent(): b.get_parent().remove_child(b)
			if not build: for c in s.get_children(): s.remove_child(c)
			s.add_child(b)
		var style: String = box.STYLE[e.at] if build else "slot"
		if not build: b.position = Vector2.ZERO; b.size = s.custom_minimum_size
		var kind: String = e.get("kind", "cmd")
		var sel: bool = e.get("sel", false)
		var pad := Vector4(4, 4, 4, 4)
		b.add_theme_stylebox_override("normal", UI.box(kind, "sel" if sel else "", pad))
		b.add_theme_stylebox_override("hover", UI.box(kind, "sel" if sel else "hover", pad))
		b.add_theme_stylebox_override("pressed", UI.box(kind, "pressed", pad))
		b.add_theme_stylebox_override("disabled", UI.box(kind, "disabled", pad))
		b.disabled = not e.enabled
		b.modulate = Color(0.68, 0.64, 0.62) if e.get("poor", false) and not sel else Color.WHITE
		if b.has_node("Paint"): b.get_node("Paint").modulate = Color(0.5, 0.5, 0.5) if b.disabled else Color.WHITE   # as its button goes grey
		var mark = b.get_node_or_null("RollMark")   # moves in a little, so the gold frame of the chosen card shows round it
		var inset := UI.px(4) if sel and mark else 0
		if mark: mark.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, inset)
		for corner in ["Key", "Badge"]: (b.get_node(corner) as Label).position.y = UI.px(CORNER_Y) + inset   # and stay clear of its pips
		if style == "slot": (b.get_node("Cap") as Control).offset_top = -_cap_h() - inset; (b.get_node("Cap") as Control).offset_bottom = -UI.px(2) - inset   # and the price of its lower edge
		var g: Widgets.Glyph = b.get_node("Glyph")
		if e.has("pic"):
			(b.get_node("Pic") as TextureRect).texture = UI.icon_tex(e.pic)
			if UI.small() and style == "slot": (b.get_node("Pic") as TextureRect).offset_bottom = -_cap_h() + UI.px(2)   # clear of the caption
		_show_votes(b, e.get("votes", []))
		g.kind = e.get("glyph", ""); g.dark = kind == "gold"; g.dim = not e.enabled; g.queue_redraw()
		var cap: RichTextLabel = b.get_node("Cap")
		cap.text = _cap_text(e, cap) if style == "slot" else str(e.get("cap", ""))
		cap.add_theme_color_override("default_color", Color("#2a1806") if kind == "gold" else Color("#f3e6c8"))
		cap.add_theme_constant_override("outline_size", 0 if kind == "gold" else UI.px(3))
		(b.get_node("Key") as Label).text = "" if pad_mode else str(e.get("key", ""))
		(b.get_node("Key") as Label).add_theme_font_size_override("font_size", UI.fs(12.0 if str(e.get("key", "")).length() < 3 else 9.5, "display"))   # "Del" would run into the picture
		(b.get_node("Key") as Label).add_theme_color_override("font_color", Color("#5a2a08") if kind == "gold" else Color("#ffe08a"))
		(b.get_node("Badge") as Label).text = str(e.get("badge", ""))
		b.set_meta("tip", _key_in_tip.sub(e.get("tip", ""), "", true) if pad_mode else e.get("tip", ""))
		b.tooltip_text = ""
		if style != "slot": box.dress(b, style, inset)
		elif b.get_meta("style", "slot") != "slot": _slot_dress(b)
	var last: Button = _named.get("Land")   # kept from battle to battle, so the new cards come in after it: a controller starts on the first child
	if build and is_instance_valid(last) and used.has(last) and last.get_index() < last.get_parent().get_child_count() - 1: last.get_parent().move_child(last, -1)
	if build: box.arrange(cmds)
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
	_mark_cards()

# ---------- good or bad against (matchups.gd) ----------
var _foe := {}   # the enemy pointed at or picked
# every frame: your building pointed at or picked is compared with the enemies met. pointed: the uid of the one under the pointer
# in the base, 0 for none. Returns the enemy pointed at, for the base's own marks
func match_up(uid: int) -> Dictionary:
	if ctl.holds_land(): uid = 0
	var c = cards.get(_tip_id.trim_prefix("Card_")) if tip.visible and _tip_id.begins_with("Card_") else null
	var b = (ctl.building(uid) if uid else ctl.shown()) if c == null else null
	var def = null
	if ctl.is_build(): def = c.def if c != null else (b.def if b != null else (GD.DEF.get(ctl.sel_card) if not ctl.holds_land() else null))
	scouting.compare(Match.of_def(ctl, def, b) if def != null else {}, Sim.madeAs(ctl.shown_side(), b) if b != null else def)   # a Casting Floor's units are its neighbour's
	var foe: Dictionary = scouting.pointed if scouting.is_visible_in_tree() else {}
	if foe.is_empty() and ctl.sel_unit >= 0:
		var u = ctl._unit(ctl.sel_unit)
		if u != null and u.side == 1: foe = Match.of_unit(u)
	if foe != _foe:
		_foe = foe
		_cmd_refresh()
	return foe

# over each card in the hand, whom its units are strong against and whom they can't hit, else whom they are weak against, with the
# enemies' faces; no tag when it's all about even. The picked card has none: the enemy list says everything about it
var tags_h := 0.0   # how far the tags stand over the cards
var against := {}   # card -> {sig, tag: its tag or null}; they stand in the hand, over their cards, since a button cuts off what sticks out
func tag_cards() -> void:
	tags_h = maxf(UI.px(28), UI.font("bold").get_height(UI.fs(14.5, "bold")) + UI.px(5))
	var foes: Array = [] if not building() else ctl.met_lines()
	foes.sort_custom(func(a, b): return a.last > b.last)
	var held := {}
	for e in _cmds:
		if e == null or e.get("at", "") != "hand": continue
		var id: String = e.btn.name.trim_prefix("Card_")
		var c = cards.get(id)
		if c == null: continue
		held[id] = true
		var by := {"strong": [], "cant": [], "weak": []}
		if not e.get("sel", false):
			var me := Match.of_def(ctl, c.def)
			for f in foes:
				var v := Match.verdict(me, Match.of_seen(f), Match.ring_on(ctl))
				if v != "" and not f.name in by[v]: by[v].append(f.name)   # one that comes in two elements is one face
		var sig := str([by, box._card.x, tags_h, UI.colorblind, UI.text_k])
		if not against.has(id) or against[id].sig != sig:
			_untag(id)
			var show: Array = ["strong", "cant"].filter(func(k): return by[k].size() > 0)
			if show.is_empty() and by.weak.size(): show = ["weak"]
			against[id] = {"sig": sig, "tag": _tag(show, by, box._card.x + UI.px(BuildBox.GAP)) if show.size() else null}
			if against[id].tag != null: box.hand.add_child(against[id].tag)
		var t: Control = against[id].tag
		if t != null:
			t.reset_size()
			t.position = Vector2(e.btn.position.x + (box._card.x - t.size.x) / 2.0, UI.px(1) - t.size.y)
	for id in against.keys(): if not held.has(id): _untag(id)

func _untag(id: String) -> void:
	if against.has(id) and against[id].tag != null: against[id].tag.queue_free()
	against.erase(id)

# one tag, no wider than its card: the words a little smaller while they don't fit, then without "vs", then marks and faces alone
func _tag(show: Array, by: Dictionary, room: float) -> Control:
	var gap := UI.px(2)
	var p := UI.panel("glass", Vector4(4, 2, 4, 2)); p.name = "Against"; p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var h := HBoxContainer.new(); h.add_theme_constant_override("separation", gap); h.mouse_filter = Control.MOUSE_FILTER_IGNORE; p.add_child(h)
	var f := UI.font("bold"); var px := tags_h - UI.px(4); var mark := UI.px(20)
	var n: int = show.reduce(func(t, k): return t + by[k].size(), 0)
	room -= UI.px(8) + show.size() * (mark + gap) - gap
	var most := mini(n, maxi(show.size(), int(room / (px + gap))))
	room -= most * (px + gap)
	var word := ""; var fs := 0.0
	if show.size() == 1:
		for t in [Match.WORDS[show[0]], Match.WORDS[show[0]].trim_suffix(" vs")]:
			for k in [14.5, 13.5, 12.5]:
				if word == "" and f.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, UI.fs(k, "bold")).x + gap <= room: word = t; fs = k
	for i in show.size():
		var k: String = show[i]
		h.add_child(Face.Mark.new(k, mark))
		if word != "": h.add_child(UI.label(word, fs, Match.colour(k == "strong"), "bold", 3))
		var some := most
		if show.size() == 2:   # the first shares the room, and leaves the second at least one face
			var lead := mini(by[show[0]].size(), maxi(1, most - by[show[1]].size()))
			some = lead if i == 0 else most - lead
		for unit in by[k].slice(0, some): h.add_child(Face.make(Lists.def_of(ctl, unit), 1, shots, px, Lists.mark_of(ctl, unit)))
	for x in h.get_children(): x.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return p

func _mark_cards() -> void:
	for id in cards:
		var c: Dictionary = cards[id]
		if c.button.get_parent(): Match.mark(c.button, 0 if _foe.is_empty() else Match.beats(Match.of_def(ctl, c.def), _foe, Match.ring_on(ctl)))

func _find_cmd(id: String):
	for e in _cmds:
		if e != null and is_instance_valid(e.btn) and e.btn.name == id: return e.btn
	return null

func _show_tip(b: Button) -> void:
	var t: String = str(b.get_meta("tip", ""))
	if t == "" or not b.is_inside_tree(): return
	_tip_id = b.name
	_show_tip_for(b, t)

func _show_tip_for(c: Control, text: String) -> void:
	if text == "" or not c.is_inside_tree(): return
	if not c is Button: _tip_id = ""
	_tip_from = c
	tip_txt.text = text
	tip.visible = true
	tip.size = Vector2.ZERO
	_layout()

func _hide_tip(b: Button) -> void:
	if _tip_id == b.name:
		_tip_id = ""
		_hide_tip_for(b)

func _hide_tip_for(c: Control) -> void:
	if _tip_from == c:
		_tip_from = null; tip.visible = false

# a row of stats: hovering an icon says what it is
func _stats_line() -> RichTextLabel:
	var r := UI.rich(17.5, P.TEXT, 3)
	r.mouse_filter = Control.MOUSE_FILTER_PASS
	return r

func _chip_row() -> HFlowContainer:
	var f := HFlowContainer.new()
	f.add_theme_constant_override("h_separation", UI.px(6)); f.add_theme_constant_override("v_separation", UI.px(4))
	f.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return f

# small dark pills, each with more to say on hover or focus: [{t, tip, warn, col}]. Made again only when they change
func _fill_chips(row: HFlowContainer, list: Array) -> void:
	var sig := str(list.map(func(x): return [x.t, x.tip])) + str(pad_mode)
	if row.get_meta("sig", "") == sig: return
	row.set_meta("sig", sig)
	for c in row.get_children(): row.remove_child(c); c.queue_free()
	if not pad_mode and row.is_inside_tree(): UI.mouse_again(row)
	row.visible = not list.is_empty()
	for x in list:
		var chip := UI.panel("red" if x.get("warn", false) else "chip", Vector4(9, 2, 10, 3))
		var l := UI.rich(14, Color(x.get("col", "#f0e6cf")), 3); l.autowrap_mode = TextServer.AUTOWRAP_OFF
		l.text = x.t
		chip.add_child(l)
		row.add_child(chip)
		if x.tip == "": chip.mouse_filter = Control.MOUSE_FILTER_IGNORE; continue
		var tip_t: String = x.tip
		chip.mouse_filter = Control.MOUSE_FILTER_PASS
		chip.focus_mode = Control.FOCUS_ALL if pad_mode else Control.FOCUS_NONE
		var tell_it := func(on: bool):
			if on: _show_tip_for(chip, tip_t)
			else: _hide_tip_for(chip)
		chip.mouse_entered.connect(tell_it.bind(true))
		chip.mouse_exited.connect(tell_it.bind(false))
		chip.focus_entered.connect(func(): chip.queue_redraw(); tell_it.call(true))
		chip.focus_exited.connect(func(): chip.queue_redraw(); tell_it.call(false))
		chip.tree_exiting.connect(tell_it.bind(false))
		chip.draw.connect(func(): if chip.has_focus(): chip.draw_rect(Rect2(Vector2.ZERO, chip.size).grow(2), Color(P.GOLD_LIGHT), false, 2.0))

# ---------- the console's middle ----------
func _mid_refresh() -> void:
	var st: Dictionary = ctl.st
	var def = ctl.info_def() if st.phase == "build" or ctl.looking() else null
	var u: Dictionary = ctl.unit_info() if st.phase != "over" else {}
	var mode := "details" if def != null else ("unit" if not u.is_empty() else ("tower" if ctl.picking() else ("damage" if st.phase == "combat" else "none")))
	_shown = mode
	mid_text.visible = mode != "damage"
	_damage_refresh()
	details.visible = mode == "details"
	tower_pick.visible = mode == "tower"
	portrait.visible = not mode in ["tower", "damage"] and not building()
	unit_card.visible = mode == "unit"
	mid_panel.visible = mode != "none"
	box.show_page(mode)
	if building(): box.show_last()
	if mode == "details": _details_refresh()
	elif mode == "unit": _unit_refresh()
	else:
		portrait.clear()
		if mode == "tower": _tower_refresh()

# what each building is doing: the whole of the middle in a fight
func _damage_refresh() -> void:
	damage.visible = _shown == "damage"
	if damage.visible: damage.refresh(ctl, shots, pad_mode)

# the tower's pick, of an element or a faction, as its boxes show it: each choice with its name, icon and act
func tower_picks() -> Array:
	if ctl.picking_tame(): return ctl.tame_choices().map(func(x): return x.merged({"name": x.unit.name, "act": func(): ctl.tame(x.i)}))
	if ctl.picking_faction(): return ctl.faction_choices().map(func(x): return x.merged({"name": x.fa, "pic": "f_" + x.fa, "act": func(): ctl.choose_faction(x.fa)}))
	return ctl.element_choices().map(func(x): return x.merged({"name": x.el, "pic": "e_" + x.el, "act": func(): ctl.choose_element(x.el)}))

# the choices side by side, as boxes to press: each with its number key, and what its count comes to in full on hover or focus
var _boxes := []
func _tower_refresh() -> void:
	var picks: Array = tower_picks()
	var names := picks.map(func(x): return [x.name, x.get("def", {}).get("id")])   # (two rounds' cages may hold the same name with another face)
	if _boxes != names:
		_boxes = names
		for c in tower_pick.get_children(): tower_pick.remove_child(c); c.queue_free()
		for x in picks:
			var b := Button.new(); b.name = "Box" + x.name; b.accessibility_name = x.name
			UI.style_button(b, "chip", 14, Vector4(8, 8, 8, 8))
			b.size_flags_horizontal = Control.SIZE_EXPAND_FILL; b.size_flags_vertical = Control.SIZE_EXPAND_FILL
			b.pressed.connect(func(): x.act.call())
			var tell_it := func():
				for y in tower_picks(): if y.name == x.name: _show_tip_for(b, y.tip)
			b.mouse_entered.connect(tell_it)
			b.focus_entered.connect(tell_it)
			b.mouse_exited.connect(func(): _hide_tip_for(b))
			b.focus_exited.connect(func(): if not b.is_hovered(): _hide_tip_for(b))
			b.hidden.connect(func(): _hide_tip_for(b))
			b.tree_exiting.connect(func(): _hide_tip_for(b))
			b.add_child(_key_label())
			var t := UI.rich(14.5, Color("#e6dcc6"), 2); t.name = "Text"
			t.set_anchors_preset(Control.PRESET_FULL_RECT)
			t.offset_left = UI.px(10); t.offset_right = -UI.px(10); t.offset_top = UI.px(8); t.offset_bottom = -UI.px(6)
			t.vertical_alignment = VERTICAL_ALIGNMENT_CENTER; t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			b.add_child(t); tower_pick.add_child(b)
			if x.has("unit"):   # Fenja's: the enemy's face beside its words
				var face := Face.make(x.def, 1, shots, UI.px(84)); face.name = "Face"; b.add_child(face)
				face.set_anchors_and_offsets_preset(Control.PRESET_CENTER_LEFT); face.offset_left = UI.px(_face_x()); face.offset_right = face.offset_left + UI.px(84); face.offset_top = -UI.px(42); face.offset_bottom = UI.px(42)
	for i in picks.size():
		var b: Button = tower_pick.get_child(i)
		(b.get_node("Key") as Label).text = "" if pad_mode or UI.small() else str((i + 1) % 10)   # (small boxes have no free corner)
		b.add_theme_stylebox_override("normal", UI.box("chip", "sel" if picks[i].on and (picks[i].has("brought") or picks[i].has("unit")) else "", Vector4(8, 8, 8, 8)))   # Ilvane's: the one it has now
	_box_short = false
	_box_texts(picks)
	(func(): _fit_boxes.call_deferred(picks)).call_deferred()   # once the boxes have their size, still before they are drawn

# where a cage's face begins: right of its number key where that shows
func _face_x() -> float: return 12.0 if UI.small() else 32.0

# many choices, or large writing in a small window: every box only names the bonus, and the rest is on hover
var _box_short := false
func _fit_boxes(picks: Array) -> void:
	if _box_short or tower_pick.get_child_count() != picks.size() or not picks.all(func(x): return x.has("short")): return
	_box_short = _box_fs(picks, 10) < UI.fs(14.5, "bold") or tower_pick.get_children().any(func(b): return (b.get_node("Text") as RichTextLabel).get_content_height() > b.size.y - UI.px(8) + (b.get_node("Text") as Control).offset_bottom)
	if _box_short: _box_texts(picks)

# the largest writing that breaks no word in a box, with this much room at each side
func _box_fs(picks: Array, side: float) -> int:
	var f := UI.font("bold"); var fs := UI.fs(14.5, "bold")
	var room: float = tower_pick.get_child(0).size.x - 2.0 * UI.px(side) - 2.0
	for x in picks: for w in (x.name + " " + x.short.replace("[b]", "").replace("[/b]", "")).split(" "):
		while fs > 8 and f.get_string_size(w, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x > room: fs -= 1
	return fs

func _box_texts(picks: Array) -> void:
	# there the writing is as large as leaves every word whole
	var fs := _box_fs(picks, 3) if _box_short else 0
	for i in picks.size():
		var x: Dictionary = picks[i]
		var t: RichTextLabel = tower_pick.get_child(i).get_node("Text")
		t.offset_left = UI.px(3 if _box_short else 10); t.offset_right = -t.offset_left
		if x.has("unit"):
			t.offset_left = UI.px(_face_x() + 96); t.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
			t.text = "[font_size=%d][b]%s[/b]%s\n%s\u00a0%s   %s\u00a0%s\n%s[/font_size]" % [UI.fs(18), x.name, "\u00a0\u00a0[color=#9fe0a0]×%d%s[/color]" % [x.times, " +%d" % x.more if x.more > 0 else ""] if x.times + x.more > 1 else "", UI.img("s_hp", 18), CT.hp(roundi(x.unit.maxHp)), UI.img("s_dmg", 17), ctl._n(roundi(x.unit.dmg)),
				"[b][color=#9fe0a0]Tamed[/color][/b]" if x.on else ("[color=#ff8a70]%s[/color]" if x.poor else "%s") % UI.coin(x.cost, 18) + ("" if x.off == 0 else "  [color=%s]%s%d%%[/color]" % (["#ffb27a", "+", x.off] if x.off > 0 else ["#9fe0a0", "−", -x.off]))]
			continue
		t.text = "%s [b]%s[/b]  [b][color=%s]%s[/color][/b]\n%s" % [UI.img(x.pic, 20), x.name,
			"#ffd76a" if x.on else "#b8ad99", "%d\u00a0→\u00a0%d" % [x.from, x.to] if x.has("from") else "×%d" % x.brought, x.short if x.has("short") and (_box_short or not x.on) else x.text]
		if fs: t.text = "[font_size=%d]%s[/font_size]" % [fs, t.text]   # a choice that unlocks nothing yet only names what it is on the way to

func _details_refresh() -> void:
	var def = ctl.info_def()
	if def == null: return
	var b = ctl.shown()
	if not building() and not Sim.Land.is_one(def): portrait.show_building(ctl.as_here(def), b.level if b != null else 1 + ctl.head_start(def.id), str(b.path) if b != null and b.path != null else "", calm, b != null and Portrait.BM.hatched(ctl.st, b.def))
	var head := "[font_size=%d][b]%s[/b][/font_size]   " % [UI.fs(20 / UI.boost), def.name]
	if Sim.Land.is_one(def):
		details_head.text = head; details_stats.text = ""; details_ability.text = ctl.info().ability; details_ability.visible = true
		details_chips.visible = false
		return
	head += RollMark.word_bb(RollMark.of(def)) + "   " + Heroes.word_bb(def)
	if b != null: head += "[b][color=#f0cf85]Level %d[/color][/b]   " % b.level
	head += "%s  %s" % [_tags(def, 19), Icons.footprint_bb(ctl.cells_of(def, b), UI.px(8))]
	details_head.text = head
	var x: Dictionary = ctl.info()
	details_stats.text = x.stats
	details_ability.text = (x.ability + _trait_line(def, b)).trim_prefix("\n")
	details_ability.visible = details_ability.text != ""
	if pad_mode: x.chips.append(_element_chip(ctl.as_here(def).element))
	var did: String = box.last_list.about(ctl, b) if building() else ""
	if did != "": x.chips.append({"t": "%s %s last round" % [UI.img("s_dmg", 15), ctl.fmt(b.round_counts()[0])], "tip": did})
	_fill_chips(details_chips, x.chips)
	details_chips.visible = not x.chips.is_empty()

# "Thorns: Melee attackers take 50% of their damage back." on a line of its own, with its icon; "" for a building without a trait
func _trait_line(def: Dictionary, b = null) -> String:
	var own := TraitMark.of(def)
	var now = {} if own == "" or def.get("unit") == null else (ctl.as_sent(ctl.shown_side(), b) if b != null else ctl.card_unit(def)).get("traits", {})
	var out := "\n" + TraitMark.line_bb(own, _img_px(19), now) if own != "" else ""
	var got: Array = Sim.traitsOn(ctl.shown_side(), b).filter(func(t): return t != own) if b != null else []   # from the buildings beside it
	return out + ("\n+ " + TraitMark.names_bb(got, _img_px(17)) if got.size() else "")
static func _img_px(size: float) -> int: return UI.px(size * UI.text_k * UI.boost)   # as UI.img

# a building's faction and element, and the aura mark on the few that send no units
func _tags(def: Dictionary, px: float) -> String:
	def = ctl.as_here(def)
	return UI.img("f_" + def.faction, px) + " " + _element(def.element, px) + ((" " + UI.img("k_aura", px)) if def.kind == "aura" else "")

# an element's icon in a line of text, with its tooltip (element_tip.gd)
func _element(e: String, px: float) -> String:
	return "[hint=\"%s\"]%s[/hint]" % [ElementTip.line(e), UI.img("e_" + e, px)]
# a controller can't hover the icon: its chip can hold the focus instead
func _element_chip(e: String, foes := false) -> Dictionary:
	return {"t": "%s %s" % [UI.img("e_" + e, 15), e], "tip": "[b][color=#f0cf85]%s[/color][/b]\n%s" % [e, ElementTip.bb(e, 16.0, false, foes)]}

func _unit_refresh() -> void:
	var u: Dictionary = ctl.unit_info()
	if u.is_empty(): return
	if u.get("dead", false):
		unit_title.text = "[color=#b8ad99]Unit killed.[/color]"
		unit_stats.text = ""; unit_does.text = ""; unit_whose.text = ""; unit_roll.visible = false
		_fill_chips(status_row, [])
		return
	if u.has("ref") and view and not building(): portrait.show_unit(u.ref, view.units)
	var tag_col: String = "#ff9a7a" if u.side else ("#8fb3ff" if ctl.players() < 2 else Coop.text_hex(u.owner >> 1))
	unit_title.text = "[font_size=%d][b]%s[/b][/font_size]" % [UI.fs(20 / UI.boost), u.name]
	unit_whose.text = "%s[color=%s][b]%s[/b][/color]   [color=#f0cf85]Kills [b]%d[/b][/color]" % [_element(u.element, 19) + "  " if u.element != null else "", tag_col, u.whose, u.kills] + ("   [color=#f0cf85]%s[/color]" % u.bounty if u.bounty != "" else "")
	unit_whose.set_meta("foes", u.side == 1)
	unit_roll.visible = u.rolled
	if u.rolled: unit_roll.show_roll(u.roll)
	unit_stats.text = u.stats
	var lines: Array = [TraitMark.names_bb(u.traits, _img_px(17))] if u.traits.size() > 2 else u.traits.map(func(t): return TraitMark.line_bb(t, _img_px(17), u.ref.traits if u.get("ref") != null else {}))
	unit_does.text = "\n".join([u.ability] + lines).strip_edges()
	unit_does.visible = unit_does.text != ""
	# its level and what it gained, then the statuses abilities left on it, with seconds left
	var chips: Array = u.chips.duplicate()
	if pad_mode and u.element != null: chips.append(_element_chip(u.element, u.side == 1))
	for x in u.get("statuses", []):
		chips.append({"t": "[b]%s[/b]%s" % [x.name, (" [color=#d8cbb0]%ds[/color]" % ceili(x.t)) if x.t > 0 else ""], "tip": x.text, "col": x.col})
	_fill_chips(status_row, chips)

# ---------- refreshing ----------
# the build phase, where the box and the hand are up instead of the fight's console
func building() -> bool:
	return ctl != null and ctl.st.get("phase") == "build"

func start_battle() -> void:
	minimap.ctl = ctl; minimap.view = view; minimap.calm = calm
	_build_shelf()
	var tn = tower_you.find_child("Name", true, false)
	if tn: tn.text = "Your team" if ctl.players() > 1 else "You"
	_gold_shown = -1.0
	_hp_last = [-1.0, -1.0]
	portrait.clear()
	_fill_twists()
	refresh(true)

func _fill_twists() -> void:
	for c in twist_chips.get_children(): twist_chips.remove_child(c); c.queue_free()
	roads = null; strips = null; track = null; lane_bars.clear(); post = null; blade_chip = null; giant_bar = null
	var dare = ctl.dare()
	var line: HBoxContainer = null   # two side by side: one over the other they hid the back row of the base
	for t in ctl.twists() + ([dare] if dare != null else []):
		var p := UI.panel("slab", Vector4(16, 4, 18, 5)); p.name = "Twist_" + t.id
		var h := HBoxContainer.new(); h.add_theme_constant_override("separation", UI.px(7)); h.mouse_filter = Control.MOUSE_FILTER_IGNORE; p.add_child(h)
		var ic := TextureRect.new(); ic.texture = Icons.dare(t.id, 64) if t == dare else Icons.twist(t.id, 64); ic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; ic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED; ic.mouse_filter = Control.MOUSE_FILTER_IGNORE
		ic.custom_minimum_size = Vector2(UI.px(24), UI.px(24)); h.add_child(ic)
		h.add_child(UI.label(t.name, 16, Color("#e6d4ff"), "bold", 3))
		p.tooltip_text = ctl.cap(t.text)
		p.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		if t.id == "giant" and ctl.st.has("giant"): giant_bar = _under(p, Widgets.GiantBar.new(ctl.st))
		if t.id == "cart":
			track = Widgets.CartTrack.new(); track.name = "Track"; h.add_child(track)
		if t.id == "outpost": _make_post(p, h, ic)
		if t.id == "blade" and ctl.st.has("blade"): _make_blade(p, h, ic)
		if t.id == "riven": _make_roads(p); continue
		if line == null or line.get_child_count() == 2:
			line = HBoxContainer.new(); line.add_theme_constant_override("separation", UI.px(5)); line.mouse_filter = Control.MOUSE_FILTER_IGNORE
			line.size_flags_horizontal = Control.SIZE_SHRINK_CENTER; twist_chips.add_child(line)
		p.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
		line.add_child(p)
	if ctl.sundered(): _make_strips()
	_fill_rules()

var track: Control   # Siege Cart: how far it has come

# the Sleeping Giant's: who is ahead while he sleeps, then his health in the colour of the side he joined
var giant_bar: Control
func _under(p: Control, c: Control) -> Control:
	var h := p.get_child(0); p.remove_child(h)
	var v := VBoxContainer.new(); v.name = "Lines"; v.mouse_filter = Control.MOUSE_FILTER_IGNORE; v.add_theme_constant_override("separation", UI.px(3))
	h.alignment = BoxContainer.ALIGNMENT_CENTER
	v.add_child(h); v.add_child(c); p.add_child(v)
	return c

# the last boss's rules, side by side in fire's colours
var rule_row: HBoxContainer
func _fill_rules() -> void:
	rule_row = null
	var rules: Array = ctl.boss_rules()
	if rules.is_empty(): return
	rule_row = HBoxContainer.new(); rule_row.name = "BossRules"; rule_row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	rule_row.size_flags_horizontal = Control.SIZE_SHRINK_CENTER; rule_row.add_theme_constant_override("separation", UI.px(5))
	for r in rules:
		var p := UI.panel("slab", Vector4(12, 4, 14, 5)); p.name = "Rule_" + r.id
		var h := HBoxContainer.new(); h.add_theme_constant_override("separation", UI.px(6)); h.mouse_filter = Control.MOUSE_FILTER_IGNORE; p.add_child(h)
		var ic := TextureRect.new(); ic.texture = Icons.dare(r.id, 64); ic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; ic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED; ic.mouse_filter = Control.MOUSE_FILTER_IGNORE
		ic.custom_minimum_size = Vector2(UI.px(24), UI.px(24)); h.add_child(ic)
		h.add_child(UI.label(r.name, 16, Color("#ffc79a"), "bold", 3))
		p.tooltip_text = ctl.cap(r.text)
		rule_row.add_child(p)
	twist_chips.add_child(rule_row)

# Split Lane: how many spawners each team sends down each road, either side of the twist's name, also while they fight (Evan,
# 2026-12-25: "Yes, keep them up"), and under them both armies' health on that road (2026-12-27: "Yes, show army health"). The road of the card in hand or the building selected is framed; its Lane button switches it
var roads: HBoxContainer
func _make_roads(name_chip: Control) -> void:
	roads = HBoxContainer.new(); roads.name = "Roads"; roads.mouse_filter = Control.MOUSE_FILTER_IGNORE
	roads.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	roads.add_theme_constant_override("separation", UI.px(5))
	for l in 2:
		var b := PanelContainer.new(); b.name = "Road%d" % l
		var h := HBoxContainer.new(); h.name = "Row"; h.mouse_filter = Control.MOUSE_FILTER_IGNORE; h.add_theme_constant_override("separation", UI.px(6))
		h.alignment = BoxContainer.ALIGNMENT_CENTER
		h.add_child(_road_icon(l, 28))
		for team in 2:
			var c := Widgets.Crest.new(); c.side = team; c.custom_minimum_size = Vector2(UI.px(17), UI.px(20)); c.size_flags_vertical = Control.SIZE_SHRINK_CENTER
			c.mouse_filter = Control.MOUSE_FILTER_IGNORE
			h.add_child(c)
			var n := UI.label("0", 19, Color(P.GOLD_LIGHT), "bold", 4); n.name = "N%d" % team; n.custom_minimum_size.x = UI.px(16)
			h.add_child(n)
		var v := VBoxContainer.new(); v.name = "Lines"; v.mouse_filter = Control.MOUSE_FILTER_IGNORE; v.add_theme_constant_override("separation", UI.px(2))
		v.add_child(h); v.add_child(_lane_bar())
		b.add_child(v)
		roads.add_child(b)
	roads.add_child(name_chip); roads.move_child(name_chip, 1)
	twist_chips.add_child(roads)

# the armies' health lane by lane, in the lanes' order: while they fight, and while building as long as somebody is still out there
var lane_bars := []
func _lane_bar() -> Control:
	var a := Widgets.ArmyBar.new(); a.name = "Army"
	lane_bars.append(a)
	return a

# The Sundered Field: the same for each player's lane, by their face
var strips: HBoxContainer
func _make_strips() -> void:
	strips = HBoxContainer.new(); strips.name = "Strips"; strips.mouse_filter = Control.MOUSE_FILTER_IGNORE
	strips.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	strips.add_theme_constant_override("separation", UI.px(5))
	for p in ctl.players():
		var b := PanelContainer.new(); b.name = "Strip%d" % p
		b.add_theme_stylebox_override("panel", UI.box("chip", "", Vector4(8, 4, 10, 4)))
		var h := HBoxContainer.new(); h.mouse_filter = Control.MOUSE_FILTER_IGNORE; h.add_theme_constant_override("separation", UI.px(6)); b.add_child(h)
		h.add_child(Partners._face({"p": p, "cmd": ctl.st.sides[2 * p].cmd, "away": false}, 24.0))
		var a := _lane_bar(); a.size_flags_vertical = Control.SIZE_SHRINK_CENTER; h.add_child(a)
		strips.add_child(b)
	twist_chips.add_child(strips)

func _lanes_refresh() -> void:
	if lane_bars.is_empty() or lane_bars.size() != int(ctl.st.strips): return   # (the battle before's, until _fill_twists)
	var army: Array = ctl.lane_army(); var parts: Array = ctl.lane_parts()
	var on: bool = ctl.st.phase == "combat" or ctl.is_build() and army.any(func(a): return a[0] + a[1] > 0.0)
	if strips != null: strips.visible = on
	for l in lane_bars.size():
		lane_bars[l].visible = on
		lane_bars[l].put(army[l], parts[l])
	if strips != null:
		for p in ctl.players(): strips.get_node("Strip%d" % p).tooltip_text = "%s\n%s" % [ctl.partner_name(p) if 2 * p != ctl.me else "You", _army_line(army[p])]
	else:
		var n: Array = ctl.road_counts()
		for l in 2: roads.get_node("Road%d" % l).tooltip_text = "Buildings: %d against %d" % n[l] + ("\n" + _army_line(army[l]) if on else "")

func _army_line(a: Array) -> String:
	return "Army health: %s against %s" % a.map(func(x): return ctl.fmt(ceilf(x)))

# The Outpost: the chip under the round has the flag in its holder's colour, and under the name how far it is being taken, in the taker's
var post: Widgets.PostBar
var _post_team := -1
func _make_post(chip: Control, row: HBoxContainer, icon: Control) -> void:
	chip.remove_child(row)
	var v := VBoxContainer.new(); v.mouse_filter = Control.MOUSE_FILTER_IGNORE; v.add_theme_constant_override("separation", UI.px(1)); chip.add_child(v)
	row.remove_child(icon); icon.queue_free()
	post = Widgets.PostBar.new(); post.name = "Post"
	post.flag = _pic_rect("outpost_flag", 24); row.add_child(post.flag); row.move_child(post.flag, 0)
	v.add_child(row); v.add_child(post)
	post.chip = chip; post.text = chip.tooltip_text
	_post_team = int(ctl.st.outpost.team)
	post.put(ctl.st)

# each frame of a fight: the bar follows, and the chip jumps with a sound as the outpost changes hands (no line of text: it would lie over the flag)
func _post_step() -> void:
	if post == null or not is_instance_valid(post) or not ctl.st.has("outpost"): return
	post.put(ctl.st)
	var now := int(ctl.st.outpost.team)
	if now == _post_team: return
	_post_team = now
	if now < 0 or ctl.st.phase == "over": return
	UI.sfx("chime" if now == 0 else "deny")
	if calm: return
	var chip := post.chip
	chip.pivot_offset = chip.size / 2.0
	var tw := chip.create_tween()
	tw.tween_property(chip, "scale", Vector2.ONE * 1.3, 0.12)
	tw.tween_property(chip, "scale", Vector2.ONE, 0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)

# The Golden Blade: the sword on the chip has the colour of the side that has it, gold while nobody does, and jumps as it changes hands
var blade_chip: Control
var _blade_sword: TextureRect
var _blade_text := ""
var _blade_team := -2
func _make_blade(chip: Control, row: HBoxContainer, icon: Control) -> void:
	row.remove_child(icon); icon.queue_free()
	_blade_sword = _pic_rect("blade_flag", 26); row.add_child(_blade_sword); row.move_child(_blade_sword, 0)
	blade_chip = chip; _blade_text = chip.tooltip_text; _blade_team = -2
	_blade_step()

func _blade_step() -> void:
	if blade_chip == null or not is_instance_valid(blade_chip) or not ctl.st.has("blade"): return
	var b: Dictionary = ctl.st.blade
	var now: int = b.by.side if b.by != null else (ctl.st.sides[b.own].team if b.own >= 0 else -1)
	if now == _blade_team: return
	var was := _blade_team
	_blade_team = now
	_blade_sword.self_modulate = Color("#ffd34f") if now < 0 else UI.side_col(now).lightened(0.3)
	blade_chip.tooltip_text = "%s\n%s" % [_blade_text, ["Nobody has it", "You have it" if ctl.players() == 1 else "Your team has it", "The enemy has it"][now + 1]]
	if calm or was == -2 or now < 0 or ctl.st.phase != "combat": return
	blade_chip.pivot_offset = blade_chip.size / 2.0
	var tw := blade_chip.create_tween()
	tw.tween_property(blade_chip, "scale", Vector2.ONE * 1.2, 0.1)
	tw.tween_property(blade_chip, "scale", Vector2.ONE, 0.3).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)

func _pic_rect(pic: String, px: float) -> TextureRect:
	var t := TextureRect.new(); t.name = "Flag"; t.texture = UI.icon_tex(pic); t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	t.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS; t.custom_minimum_size = Vector2.ONE * UI.px(px); t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return t

func _road_icon(l: int, px: float) -> TextureRect:
	var t := TextureRect.new(); t.name = "Icon"; t.texture = UI.icon_tex("road_%d" % l); t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	t.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS; t.custom_minimum_size = Vector2.ONE * UI.px(px); t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return t

func _roads_refresh() -> void:
	if roads == null or not is_instance_valid(roads): return
	for l in 2: roads.get_node("Road%d" % l).visible = ctl.st.phase != "over"
	if ctl.st.phase == "over": return
	var n: Array = ctl.road_counts()
	var on: int = ctl.road() if ctl.can_road() else -1
	for l in 2:
		var b: PanelContainer = roads.get_node("Road%d" % l)
		for team in 2: (b.get_node("Lines/Row/N%d" % team) as Label).text = str(n[l][team])
		b.add_theme_stylebox_override("panel", UI.box("chip", "sel" if on == l else "", Vector4(12, 4, 14, 4)))

func refresh(_force := false) -> void:
	if ctl == null or ctl.st.is_empty(): return
	var st: Dictionary = ctl.st
	var s = ctl.side()
	_phase = st.phase
	var build: bool = st.phase == "build"
	_gold_to(s.gold, build)
	income_label.text = "Income [b][color=#f0cf85]+%s[/color][/b]" % CT.whole(ctl.income())
	gold_panel.tooltip_text = ctl.income_line()
	bonuses.refresh(ctl, pad_mode)
	partners.width = gold_panel.size.x
	partners.refresh(ctl, pad_mode)
	foe_gold.refresh(ctl, pad_mode)
	scouting.shots = shots
	scouting.refresh(ctl, pad_mode)
	if not build: scouting.visible = false   # a fight has the damage list
	if build:
		strip_txt.text = ctl.strip().text
		strip_txt.visible = strip_txt.text != ""
		var h: String = ctl.hint_line(not pad_mode)
		hint_txt.text = h
		hint_txt.visible = h != ""
	strip_panel.visible = build and not ctl.looking() and (strip_txt.visible or hint_txt.visible)
	names.refresh()
	Partners.name_plate(whose, ctl)
	_cmd_refresh()
	_mid_refresh()
	# what each tower took: beside its life, but in co-op yours are by your own tower's level, since the life is the whole team's (Evan, 2026-12-28: each
	# player picks for themselves), and a teammate's on their button (partner_rows.gd)
	var team: bool = ctl.players() > 1
	_picked(tower_you, null if team else s, false)
	_picked(box.tags.tower.panel, s if team else null, false)
	_picked(tower_foe, st.sides[1], true)
	var foe_name := tower_foe.find_child("Name", true, false) as Label
	foe_name.text = st.enemy.name if st.get("lord") != null else str(st.echo.name) if st.get("echo") != null else "Enemy"
	if st.get("echo") != null and not foe_name.clip_text: _foe_is_player(foe_name, st.sides[1].cmd)
	_round_refresh()
	_roads_refresh()
	_lanes_refresh()
	if track and ctl.st.get("cart") != null: track.put(ctl.st)
	_speed_refresh()
	_prompts_refresh()
	_layout()

func set_phase_visuals(build: bool) -> void:
	var over: bool = ctl != null and ctl.st.get("phase") == "over"
	quit_btn.visible = not over
	if not build: strip_panel.visible = false
	if over: whose.visible = false
	console.visible = not over
	damage.prepare(ctl, shots)
	if ctl and not ctl.st.is_empty(): refresh()

func _round_refresh() -> void:
	var st: Dictionary = ctl.st
	round_title.text = "Round %d" % st.round if Sim.roundsLeft(st) > ctl.WARN_AT[0] else "Round %d / %d" % [st.round, int(Sim.C("lastRound"))]
	last_chip.visible = ctl.warns()
	if last_chip.visible:
		var said := "%s   ·   %s" % [ctl.rounds_left(), ctl.lead()]
		if last_label.text != said: last_label.text = said
	var ot: float = ctl.overtime()
	overtime_chip.visible = (ot > 0 or (st.phase == "build" and ctl.overtime_next())) and st.phase != "over"
	overtime_label.text = ("Overtime  +%d%% damage" % roundi(ot * 100)) if ot > 0 else "Overtime next round"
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
		round_sub.text = ctl.ending()
		timer_bar.visible = false

func _speed_refresh() -> void:
	(speed_btn.get_node("Cap") as RichTextLabel).text = "×%d" % ctl.speed
	speed_btn.text = ""

func _prompts_refresh() -> void:
	prompt_lbl.visible = pad_mode and ctl.st.phase != "over"
	if not pad_mode:
		prompt_lbl.text = ""   # the card's buttons show their keys; Settings > Controls lists them all
		return
	var st: Dictionary = ctl.st
	var mates: String = "" if ctl.players() < 2 else "   [b]R3[/b] teammate's base"
	var go := "fight" if ctl.net == null else "ready"   # as its button says
	if ctl.at >= 0 and 2 * ctl.at != ctl.me and st.phase != "over":   # the view is at a teammate's base
		prompt_lbl.text = "[b]D-pad[/b] tile   [b]A[/b] select   [b]B[/b] %s" % ("close" if ctl.has_selection() else "back") + "   [b]X[/b] deck" + ("   [b]R3[/b] " + ("next base" if ctl.players() > 2 else "back"))
	elif ctl.picking():
		prompt_lbl.text = "[b]A[/b] pick   [b]B[/b] %s   [b]☰[/b] %s" % ["close" if ctl.picking_tame() else ("keep" if ctl.can_retune() and ctl.picking_element() else "later"), go]
	elif st.phase == "build":
		prompt_lbl.text = "[b]LB/RB[/b] building   [b]D-pad[/b] tile   [b]A[/b] place or select   [b]X[/b] pick up   [b]Y[/b] %s   [b]B[/b] cancel   [b]☰[/b] %s" % [("turn" if ctl.sel_card != "" or st.units.is_empty() else "next unit"), go] + ("   [b]RT[/b] switch lane" if ctl.can_road() else "") + ("   [b]RT[/b] outpost" if ctl.can_ahead() else "") + mates
	elif st.phase == "combat":
		prompt_lbl.text = ("[b]LB/RB[/b] target   [b]Y[/b] %s   [b]B[/b] close" % ("auto" if ctl.aim_id() else "close") if ctl.sel_tower else "[b]Y[/b] tower target   [b]X[/b] next unit   [b]B[/b] close") + "   [b]RT[/b] speed   [b]Right stick[/b] look" + mates
	else:
		prompt_lbl.text = ""

# the gold plaque counts to its new value, with a little bump. In a fight bounties come many at a time: no more than a bump every GOLD_BUMP
func _gold_to(gold: float, build: bool) -> void:
	if not is_equal_approx(_gold_goal, gold) and _gold_shown >= 0 and not calm and (build or Time.get_ticks_msec() - _bumped > GOLD_BUMP):
		_bumped = Time.get_ticks_msec()
		gold_label.pivot_offset = gold_label.size / 2
		var tw := create_tween()
		tw.tween_property(gold_label, "scale", Vector2(1.18, 1.18), 0.08)
		tw.tween_property(gold_label, "scale", Vector2.ONE, 0.22).set_trans(Tween.TRANS_BACK)
	_gold_goal = gold
	if _gold_shown < 0: _gold_shown = gold

# ---------- every frame ----------
func frame(dt: float) -> void:
	if ctl == null or ctl.st.is_empty(): return
	var st: Dictionary = ctl.st
	# gold counts up and down to its new value; in a fight it comes in without a refresh
	if st.phase != "build":
		_gold_to(ctl.side().gold, false)
		partners.update(ctl); foe_gold.update(ctl)
	if _gold_shown < 0: _gold_shown = _gold_goal
	_gold_shown = move_toward(_gold_shown, _gold_goal, maxf(1.0, absf(_gold_goal - _gold_shown)) * dt * 6.0)
	gold_label.text = CT.whole(_gold_shown)
	# towers: the bars, a shake and a red flash when hit
	for i in 2:
		var sd = st.sides[i]
		var f: float = clampf(sd.towerHp / sd.towerMaxHp, 0, 1)
		var bar = bar_you if i == 0 else bar_foe
		if i == 1: bar.notch = Overlay.gate_at(st)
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
	_turn_road_icons()
	_post_step()
	_blade_step()
	names.follow()
	box.follow()
	signs.step(dt)
	if st.phase == "combat":
		_round_refresh()
		_unit_t -= dt
		if _unit_t <= 0:
			_unit_t = 0.25
			var was := _shown
			var want := "unit" if not ctl.unit_info().is_empty() else ("details" if ctl.looking() and ctl.sel_uid else "damage")
			if want != was or want == "unit": _mid_refresh()
			else: _damage_refresh()
			_lanes_refresh()
			if track and ctl.st.get("cart") != null: track.put(ctl.st)
			_cmd_refresh()
			_layout()
	# the banner
	if _banner_t >= 0:
		_banner_t += dt
		var life := _banner_life if st.phase != "over" else 99.0
		var a := clampf(_banner_t * 5.0, 0, 1) * clampf((life - _banner_t) * 3.0, 0, 1)
		banner.modulate.a = a
		var s := 1.0 + (0.0 if calm else 0.35 * pow(1.0 - clampf(_banner_t * 4.0, 0, 1), 2.0))
		banner.scale = Vector2(s, s)
		var vs := get_viewport().get_visible_rect().size
		banner.pivot_offset = Vector2(vs.x / 2.0, (UI.px(80) + console_top()) * 0.42)
		if _banner_t > life: _banner_t = -1.0; banner.visible = false

# the roads' arrows point where the roads lie on the screen, however the view is turned (as the base's markers do)
func _turn_road_icons() -> void:
	if roads == null or view == null or view.camera == null: return
	var up: Vector3 = view.camera.global_basis.orthonormalized().inverse() * Vector3(0, 0, -1)
	var a := atan2(up.x, up.y) if absf(view.camera._turn) > 0.03 or view.camera.row and ctl.is_build() else 0.0
	var pics := range(2).map(func(l): return roads.get_node("Road%d/Lines/Row/Icon" % l))
	if ctl.riven() and _named.has("Road") and is_instance_valid(_named.Road): pics.append(_named.Road.get_node("Pic"))
	for p in pics: p.pivot_offset = p.size / 2.0; p.rotation = a

# the selected unit used its ability (battle_screen.gd passes on the 'ab' events)
func unit_ability(id: int) -> void:
	if ctl and id == ctl.sel_unit and portrait: portrait.ability()

func _on_struck(x: Dictionary) -> void:
	if not x.foe: minimap.strike(ctl.st.sides[x.side], x.uids, x.col)
	bonus_struck.emit(x)

func show_banner(title: String, sub := "", col: Color = Color(P.GOLD_LIGHT), ribbon := 0, life := 2.0) -> void:
	banner_lbl.text = title; banner_sub.text = sub
	banner_lbl.add_theme_color_override("font_color", col)
	(banner.get_node("Ribbon") as Widgets.Ribbon).tone = ribbon
	banner.visible = true; _banner_t = 0.0; _banner_life = life
	_layout()
	banner.get_node("Ribbon").queue_redraw()

# a line for everyone about someone on the team, with their ring: it goes by itself, and two stand under each other
func tell(text: String, col: Color, life := 7.0) -> void:
	var h := HBoxContainer.new(); h.add_theme_constant_override("separation", UI.px(8))
	h.add_child(Partners.Mark.new("disc", 16, col)); h.add_child(UI.label(text, 17, Color(P.GOLD_LIGHT), "bold", 4))
	var p := UI.panel("slab", Vector4(18, 5, 20, 6)); p.add_child(h)
	p.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	p.propagate_call("set_mouse_filter", [Control.MOUSE_FILTER_IGNORE])
	news.add_child(p)
	_layout()
	var tw := p.create_tween()
	tw.tween_property(p, "modulate:a", 1.0, 0.2).from(0.0)
	tw.tween_interval(life)
	tw.tween_property(p, "modulate:a", 0.0, 0.4)
	tw.tween_callback(p.queue_free)
	UI.sfx("chime")

func set_top_visible(on: bool) -> void:
	for n in ["TowerYou", "TowerFoe", "RoundPlaque", "Overtime", "RoundsLeft", "Twists", "News", "Quit", "Gold", "Bonuses", "Scouting"]:
		var c := root.get_node_or_null(n) as Control
		if c: c.visible = on and (n != "RoundsLeft" or (ctl and not ctl.st.is_empty() and ctl.warns())) and (n != "Overtime" or (ctl and not ctl.st.is_empty() and ctl.overtime() > 0))
	if on and ctl and not ctl.st.is_empty(): refresh()

func hide_banner() -> void:
	banner.visible = false; _banner_t = -1.0

func float_text(at: Vector2, text: String, col: Color, px := 24, life := 1.1) -> void:
	var l := UI.label(text, px, col, "display", maxf(5, px / 5.0))
	root.add_child(l)
	l.reset_size()
	l.position = at - l.size / 2
	var tw := create_tween()
	tw.set_parallel(true)
	tw.tween_property(l, "position:y", l.position.y - UI.px(0 if calm else 60), life).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.tween_property(l, "modulate:a", 0.0, life).set_delay(life - 0.7)
	tw.chain().tween_callback(l.queue_free)

# the part of the screen the HUD leaves free for the battlefield (the camera frames your base in it)
func free_rect() -> Rect2:
	var vs := get_viewport().get_visible_rect().size
	var y0 := UI.px(70)
	var y1 := console_top() - UI.px(40)
	var x0 := float(UI.px(10))
	if building() and box.last_pop.visible and ctl.players() > 2: x0 = box.last_pop.position.x + box.last_pop.size.x + UI.px(6)   # it would stand on the first of so wide a row of bases
	return Rect2(x0, y0, vs.x - UI.px(10) - x0, maxf(UI.px(150), y1 - y0))

# where words about your tower start: they rise 60 and end just under its bar, so its health stays readable
func under_tower() -> Vector2:
	var r := tower_you.get_global_rect()
	return Vector2(r.get_center().x, r.end.y + UI.px(0 if calm else 60) + UI.px(22))

func gold_pos() -> Vector2:
	return gold_label.get_global_rect().get_center()

# rebuilds the HUD (after an Accessibility change: text size, team colours)
func rebuild() -> void:
	_build()
	if ctl and not ctl.st.is_empty():
		minimap.ctl = ctl; minimap.view = view; minimap.calm = calm
		_build_shelf()
		set_phase_visuals(ctl.is_build())
		refresh(true)

# the first live button (a controller's focus lands there)
func first_command() -> Button:
	if building() and _cmds.all(func(e): return e == null or e.at != "hand"): return start_btn if start_btn.is_inside_tree() else null
	for e in _cmds:
		if e != null and is_instance_valid(e.btn) and not e.btn.disabled: return e.btn
	return null

func is_command(c: Control) -> bool:
	return _cmds.any(func(e): return e != null and e.btn == c)

func command(id: String) -> Button:
	return _find_cmd(id)

# the n-th box of the tower's pick while it is up
func pick_box(n: int) -> Button:
	return tower_pick.get_child(n) as Button if tower_pick.is_visible_in_tree() and n < tower_pick.get_child_count() else null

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
