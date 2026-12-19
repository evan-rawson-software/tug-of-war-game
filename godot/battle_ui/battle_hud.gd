# The battle screen's HUD over the 3D battlefield (the browser demo's battle screen, src/ui.js, as game UI): painted
# plaques for both towers and the round, the gold plaque with income, the gold mine and tower upgrades, the building
# shelf (a wooden counter of cards with pictures, icons and prices), the build strip's ribbon, the details panel with
# Upgrade, the path A/B pick, Sell, Turn and cancel, Bonuses and Scouting tabs, Start round; in combat the round
# timer, overtime, speed and the tapped unit's card; the Quit confirm. The battlefield stays the main view: the HUD
# keeps to the edges and slides away in combat.
#
# Node names stay fixed so the Guide (src/tutorial-steps.js targets) can point at them: TowerYou, TowerFoe, RoundPlaque,
# RoundTimer, Gold, GoldMine, TowerUpgrade, Shelf, Strip, Details, PathA, PathB, Upgrade, Sell, Turn, Bonuses,
# Scouting, StartRound, Speed, Quit, UnitCard. See battle_screen.gd tutorial_anchor() for the 3D ones.
extends CanvasLayer

const UI := preload("res://godot/battle_ui/ui_skin.gd")
const P := preload("res://godot/ui/theme/palette.gd")
const GD := preload("res://godot/sim/game_data.gd")
const Sim := preload("res://godot/sim/sim.gd")
const Overlay := preload("res://godot/battle/battle_overlay.gd")

signal quit_confirmed
signal start_round_pressed
signal card_pressed(id: String)

const FCOL := {"Humans": "#3F6FB5", "Dwarves": "#A8742A", "Elves": "#2E8B57", "Orcs": "#8A4B2A", "Undead": "#6B5B95", "Demons": "#A12F3B"}
const RCOL := {"Bronze": "#D29A63", "Silver": "#C9CDD6", "Gold": "#E8B84F"}

var ctl
var shots              # model_shots.gd
var pad_mode := false  # the last input was a controller: show button badges
var touch_mode := false # the last input was a touch: the placing ghost gets a Place button under it
var place_btn: Button   # the touch Place button, moved under the ghost by the screen (battle_screen.gd)
signal place_pressed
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
var gold_label: Label
var income_label: RichTextLabel
var income_more: RichTextLabel
var mine_btn: Button
var mine_txt: RichTextLabel
var tower_btn: Button
var tower_txt: RichTextLabel
var left_col: Control
var right_col: Control
var details: PanelContainer
var details_box: VBoxContainer
var shelf: Control
var shelf_row: HBoxContainer
var cards := {}        # id -> {button, price, owned, pic, wrap}
var strip_panel: PanelContainer
var strip_txt: RichTextLabel
var hint_txt: RichTextLabel
var start_btn: Button
var speed_btn: Button
var quit_btn: Button
var tabs := {}
var tab_body: RichTextLabel
var tab_scroll: ScrollContainer
var tab_sel := "Bonuses"
var unit_card: PanelContainer
var unit_txt: RichTextLabel
var unit_title: RichTextLabel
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
var _slide := 1.0      # 1: build HUD in, 0: out

func _ready() -> void:
	layer = 10
	_build()
	get_viewport().size_changed.connect(_on_resize)

func _on_resize() -> void:
	if UI.set_screen(get_viewport().get_visible_rect().size):
		_build()
		if ctl and not ctl.st.is_empty(): refresh(true)

# ---------- building the HUD ----------
func _build() -> void:
	UI.set_screen(get_viewport().get_visible_rect().size)
	if root: root.queue_free()
	cards.clear(); tabs.clear()
	_built_k = UI.k
	root = Control.new(); root.name = "HUD"
	root.theme = UI.theme()
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(root)
	var m := UI.px(14)
	# --- towers ---
	tower_you = _tower_plaque(0); tower_you.name = "TowerYou"
	tower_you.set_anchors_preset(Control.PRESET_TOP_LEFT); tower_you.position = Vector2(m, m)
	root.add_child(tower_you)
	tower_foe = _tower_plaque(1); tower_foe.name = "TowerFoe"
	tower_foe.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT, Control.PRESET_MODE_MINSIZE, m)
	root.add_child(tower_foe)
	# --- the round ---
	var rp := UI.panel("oak", Vector4(26, 8, 26, 10)); rp.name = "RoundPlaque"
	var rv := VBoxContainer.new(); rv.add_theme_constant_override("separation", UI.px(2)); rp.add_child(rv)
	round_title = UI.label("Round 1", 30, Color(P.GOLD_LIGHT), "display", 5); round_title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	round_sub = UI.label("Build phase", 17, P.TEXT, "bold", 3); round_sub.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	rv.add_child(round_title); rv.add_child(round_sub)
	timer_bar = Bar.new(); timer_bar.name = "RoundTimer"; timer_bar.kind = 2; timer_bar.custom_minimum_size = Vector2(UI.px(230), UI.px(10)); rv.add_child(timer_bar)
	rp.custom_minimum_size.x = UI.px(270)
	rp.set_anchors_preset(Control.PRESET_CENTER_TOP); rp.grow_horizontal = Control.GROW_DIRECTION_BOTH
	rp.position = Vector2(-UI.px(135), m)
	root.add_child(rp)
	overtime_chip = UI.panel("red", Vector4(14, 3, 14, 4)); overtime_chip.name = "Overtime"
	overtime_label = UI.label("Overtime +10% damage", 15, Color("#fff0d0"), "bold", 3)
	overtime_chip.add_child(overtime_label)
	overtime_chip.set_anchors_preset(Control.PRESET_CENTER_TOP)
	root.add_child(overtime_chip)
	# --- left column: gold, mine, tower, bonuses and scouting ---
	left_col = VBoxContainer.new(); left_col.name = "LeftColumn"
	left_col.add_theme_constant_override("separation", UI.px(10))
	left_col.position = Vector2(m, UI.px(112)); left_col.custom_minimum_size.x = UI.px(300); left_col.size.x = UI.px(300)
	left_col.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(left_col)
	var gp := UI.panel("oak", Vector4(16, 10, 16, 12)); gp.name = "Gold"
	var gv := VBoxContainer.new(); gv.add_theme_constant_override("separation", 0); gp.add_child(gv)
	var gh := HBoxContainer.new(); gh.add_theme_constant_override("separation", UI.px(10)); gv.add_child(gh)
	var coin := TextureRect.new(); coin.texture = UI.icon_tex("coin"); coin.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; coin.custom_minimum_size = Vector2(UI.px(40), UI.px(40)); coin.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	gh.add_child(coin)
	gold_label = UI.label("150", 34, Color(P.GOLD_LIGHT), "display", 5); gh.add_child(gold_label)
	income_label = UI.rich(16, P.TEXT, 3); income_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL; income_label.custom_minimum_size.x = UI.px(110)
	income_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; income_label.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	gh.add_child(income_label)
	income_more = UI.rich(13.5, Color("#d8cbb0"), 2); income_more.custom_minimum_size.x = UI.px(260)
	gv.add_child(income_more)
	left_col.add_child(gp)
	var mb := _card_button("btn", Vector4(14, 8, 14, 9)); mine_btn = mb[0]; mine_btn.name = "GoldMine"
	mine_txt = UI.rich(15.5, P.TEXT, 3); mb[1].add_child(mine_txt)
	mine_btn.pressed.connect(func(): ctl.upgrade_mine())
	left_col.add_child(mine_btn)
	var tb := _card_button("btn", Vector4(14, 8, 14, 9)); tower_btn = tb[0]; tower_btn.name = "TowerUpgrade"
	tower_txt = UI.rich(15.5, P.TEXT, 3); tb[1].add_child(tower_txt)
	tower_btn.pressed.connect(func(): ctl.upgrade_tower())
	left_col.add_child(tower_btn)
	# bonuses and scouting: a parchment page with two tabs
	var tp := UI.panel("parch", Vector4(12, 8, 12, 10)); tp.name = "Tabs"
	var tv := VBoxContainer.new(); tv.add_theme_constant_override("separation", UI.px(6)); tp.add_child(tv)
	var th := HBoxContainer.new(); th.add_theme_constant_override("separation", UI.px(6)); tv.add_child(th)
	for t in ["Bonuses", "Scouting"]:
		var b := UI.button(t, "btn", 15, Vector4(12, 4, 12, 5)); b.name = t; b.toggle_mode = true
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.pressed.connect(func(): tab_sel = t; _tabs_refresh())
		th.add_child(b); tabs[t] = b
	tab_scroll = ScrollContainer.new(); tab_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	tab_scroll.custom_minimum_size = Vector2(UI.px(270), UI.px(150))
	tab_body = UI.rich(14, Color("#3a2616")); tab_body.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	tab_body.add_theme_color_override("default_color", Color("#3a2616"))
	tab_scroll.add_child(tab_body); tv.add_child(tab_scroll)
	left_col.add_child(tp)
	# --- right column: the details panel ---
	right_col = VBoxContainer.new(); right_col.name = "RightColumn"
	right_col.mouse_filter = Control.MOUSE_FILTER_IGNORE
	right_col.set_anchors_preset(Control.PRESET_TOP_RIGHT)
	right_col.custom_minimum_size.x = UI.px(380)
	right_col.position = Vector2(-UI.px(380) - m, UI.px(112))
	root.add_child(right_col)
	details = UI.panel("parch", Vector4(16, 12, 16, 14)); details.name = "Details"
	details_box = VBoxContainer.new(); details_box.add_theme_constant_override("separation", UI.px(8)); details.add_child(details_box)
	right_col.add_child(details)
	# --- bottom: the strip ribbon over the shelf, the shelf, Start round ---
	shelf = Control.new(); shelf.name = "ShelfArea"; shelf.mouse_filter = Control.MOUSE_FILTER_IGNORE
	shelf.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	root.add_child(shelf)
	var counter := UI.panel("oak", Vector4(14, 10, 14, 10)); counter.name = "Shelf"
	shelf_row = HBoxContainer.new(); shelf_row.add_theme_constant_override("separation", UI.px(10)); shelf_row.alignment = BoxContainer.ALIGNMENT_CENTER
	counter.add_child(shelf_row)
	shelf.add_child(counter)
	strip_panel = UI.panel("glass", Vector4(20, 8, 20, 9)); strip_panel.name = "Strip"
	var sv := VBoxContainer.new(); sv.add_theme_constant_override("separation", UI.px(2)); strip_panel.add_child(sv)
	strip_txt = UI.rich(17, P.TEXT, 3); strip_txt.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; sv.add_child(strip_txt)
	hint_txt = UI.rich(15.5, Color(P.GOLD_LIGHT), 3); hint_txt.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; sv.add_child(hint_txt)
	shelf.add_child(strip_panel)
	start_btn = UI.button("Start round 1", "gold", 24, Vector4(30, 14, 30, 16)); start_btn.name = "StartRound"
	start_btn.pressed.connect(func(): start_round_pressed.emit())
	root.add_child(start_btn)
	speed_btn = UI.button("Speed ×1", "btn", 18, Vector4(18, 10, 18, 11)); speed_btn.name = "Speed"
	speed_btn.pressed.connect(func(): ctl.cycle_speed(); _speed_refresh())
	root.add_child(speed_btn)
	quit_btn = UI.button(quit_label, "chip", 15, Vector4(16, 6, 16, 7)); quit_btn.name = "Quit"
	quit_btn.pressed.connect(func(): if quit_router.is_valid(): quit_router.call() else: open_quit())
	root.add_child(quit_btn)
	# --- combat: the lane hint and the unit card ---
	lane_hint = UI.label("Tap a unit to see its stats and kills", 15, Color(1, 0.96, 0.86, 0.85), "body", 4); lane_hint.name = "LaneHint"
	root.add_child(lane_hint)
	unit_card = UI.panel("oak", Vector4(16, 10, 16, 12)); unit_card.name = "UnitCard"; unit_card.visible = false
	var uv := VBoxContainer.new(); uv.add_theme_constant_override("separation", UI.px(3)); unit_card.add_child(uv)
	var uh := HBoxContainer.new(); uv.add_child(uh)
	unit_title = UI.rich(19, P.TEXT, 3); unit_title.size_flags_horizontal = Control.SIZE_EXPAND_FILL; unit_title.autowrap_mode = TextServer.AUTOWRAP_OFF
	uh.add_child(unit_title)
	var ux := UI.button("✕", "chip", 15, Vector4(10, 2, 10, 3)); ux.name = "CloseUnit"; ux.pressed.connect(func(): ctl.select_unit(-1))
	uh.add_child(ux)
	unit_txt = UI.rich(15, P.TEXT, 2); unit_txt.custom_minimum_size.x = UI.px(520); uv.add_child(unit_txt)
	root.add_child(unit_card)
	# --- a big banner for round starts and the end ---
	banner = Control.new(); banner.name = "Banner"; banner.mouse_filter = Control.MOUSE_FILTER_IGNORE; banner.visible = false
	banner.set_anchors_preset(Control.PRESET_FULL_RECT)
	var rib := Ribbon.new(); rib.name = "Ribbon"; rib.set_anchors_preset(Control.PRESET_CENTER); banner.add_child(rib)
	banner_lbl = UI.label("Round 1", 58, Color(P.GOLD_LIGHT), "display", 8); banner_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	banner_sub = UI.label("", 20, P.TEXT, "bold", 4); banner_sub.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	banner.add_child(banner_lbl); banner.add_child(banner_sub)
	root.add_child(banner)
	# --- controller prompts along the bottom edge ---
	prompt_lbl = UI.rich(14, Color(1, 0.96, 0.86, 0.9), 3); prompt_lbl.name = "Prompts"; prompt_lbl.autowrap_mode = TextServer.AUTOWRAP_OFF
	root.add_child(prompt_lbl)
	place_btn = UI.button("✓ Place", "gold", 19, Vector4(20, 10, 20, 11)); place_btn.name = "PlaceGhost"
	place_btn.visible = false; place_btn.focus_mode = Control.FOCUS_NONE
	place_btn.pressed.connect(func(): place_pressed.emit())
	root.add_child(place_btn)
	_layout()

func _card_button(kind: String, pad: Vector4) -> Array:
	var b := Button.new()
	UI.style_button(b, kind, 16, pad)
	var mc := MarginContainer.new(); mc.set_anchors_preset(Control.PRESET_FULL_RECT); mc.mouse_filter = Control.MOUSE_FILTER_IGNORE
	mc.add_theme_constant_override("margin_left", UI.px(pad.x)); mc.add_theme_constant_override("margin_top", UI.px(pad.y))
	mc.add_theme_constant_override("margin_right", UI.px(pad.z)); mc.add_theme_constant_override("margin_bottom", UI.px(pad.w))
	var v := VBoxContainer.new(); v.mouse_filter = Control.MOUSE_FILTER_IGNORE; v.add_theme_constant_override("separation", UI.px(2)); mc.add_child(v)
	b.add_child(mc)
	mc.minimum_size_changed.connect(func(): b.custom_minimum_size.y = mc.get_combined_minimum_size().y)
	return [b, v]

func _tower_plaque(side: int) -> Control:
	var p := UI.panel("stone", Vector4(12, 8, 16, 10))
	var h := HBoxContainer.new(); h.add_theme_constant_override("separation", UI.px(10)); p.add_child(h)
	var crest := Crest.new(); crest.side = side; crest.custom_minimum_size = Vector2(UI.px(46), UI.px(54)); crest.name = "Crest"
	var v := VBoxContainer.new(); v.add_theme_constant_override("separation", UI.px(3))
	var name_l := UI.label("You" if side == 0 else "Enemy", 19, P.TEXT, "display", 4); name_l.name = "Name"
	var bar := Bar.new(); bar.side = side; bar.custom_minimum_size = Vector2(UI.px(260), UI.px(22))
	var num := UI.label("4000 / 4000", 14, Color.WHITE, "bold", 4); num.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; num.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	num.set_anchors_preset(Control.PRESET_FULL_RECT); bar.add_child(num)
	v.add_child(name_l); v.add_child(bar)
	if side == 0:
		h.add_child(crest); h.add_child(v); bar_you = bar; hp_you = num
	else:
		name_l.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		h.add_child(v); h.add_child(crest); bar_foe = bar; hp_foe = num
	return p

# places the bottom pieces (they depend on the screen's size)
func _layout() -> void:
	var vs := get_viewport().get_visible_rect().size
	var m := UI.px(14)
	start_btn.reset_size()
	start_btn.position = Vector2(vs.x - start_btn.size.x - m - UI.px(6), vs.y - start_btn.size.y - m - UI.px(4))
	speed_btn.reset_size()
	speed_btn.position = Vector2(vs.x - speed_btn.size.x - m - UI.px(6), vs.y - speed_btn.size.y - m - UI.px(4))
	quit_btn.reset_size()
	quit_btn.position = Vector2(m + UI.px(4), vs.y - quit_btn.size.y - m)
	var counter: Control = shelf.get_node("Shelf")
	counter.reset_size()
	var left := m + UI.px(300) + UI.px(16)
	var right := vs.x - (start_btn.size.x + m + UI.px(24))
	var cw := counter.get_combined_minimum_size().x
	var cx := clampf((vs.x - cw) / 2.0, left, maxf(left, right - cw))
	if cx + cw > right: cx = clampf((vs.x - cw) / 2.0, m, vs.x - cw - m)
	counter.position = Vector2(cx, vs.y - counter.size.y - m + UI.px(2) - shelf.position.y)
	shelf.position = Vector2(0, (1.0 - _slide) * UI.px(260))
	# a narrow screen (the Steam Deck): Start round stands over the shelf's right end instead of beside it
	if cx + cw > start_btn.position.x - UI.px(8):
		start_btn.position.y = counter.position.y + shelf.position.y - start_btn.size.y - UI.px(10)
	# the strip's ribbon fits between the side columns
	var lim_l := m + UI.px(300) + UI.px(12)
	var lim_r := (vs.x - UI.px(380) - m - UI.px(12)) if right_col.visible else (vs.x - m)
	if start_btn.visible and start_btn.position.y < counter.position.y + shelf.position.y: lim_r = minf(lim_r, start_btn.position.x - UI.px(10))
	var sw := clampf(cw, UI.px(420), minf(UI.px(820), lim_r - lim_l))
	strip_panel.custom_minimum_size.x = sw
	strip_panel.size = Vector2(sw, 0)
	strip_panel.reset_size()
	var sx := clampf(cx + cw / 2.0 - strip_panel.size.x / 2.0, lim_l, maxf(lim_l, lim_r - strip_panel.size.x))
	strip_panel.position = Vector2(sx, counter.position.y - strip_panel.size.y - UI.px(10))
	left_col.position.x = m - (1.0 - _slide) * UI.px(360)
	right_col.position.x = vs.x - UI.px(380) - m + (1.0 - _slide) * UI.px(420)
	var rp: Control = root.get_node("RoundPlaque")
	rp.reset_size()
	rp.position = Vector2(vs.x / 2.0 - rp.size.x / 2.0, m)
	overtime_chip.reset_size()
	overtime_chip.position = Vector2(vs.x / 2.0 - overtime_chip.size.x / 2.0, rp.position.y + rp.size.y + UI.px(4))
	lane_hint.reset_size()
	lane_hint.position = Vector2(vs.x / 2.0 - lane_hint.size.x / 2.0, vs.y - lane_hint.size.y - UI.px(22))
	unit_card.reset_size()
	unit_card.position = Vector2(vs.x / 2.0 - unit_card.size.x / 2.0, vs.y - unit_card.size.y - UI.px(18))
	prompt_lbl.reset_size()
	prompt_lbl.position = Vector2(vs.x / 2.0 - prompt_lbl.size.x / 2.0, vs.y - prompt_lbl.size.y - UI.px(2))
	var rib: Control = banner.get_node("Ribbon")
	banner_lbl.reset_size(); banner_sub.reset_size()
	var bw := maxf(banner_lbl.size.x, banner_sub.size.x) + UI.px(160)
	rib.size = Vector2(bw, UI.px(130)); rib.position = Vector2(vs.x / 2.0 - bw / 2.0, vs.y * 0.3 - UI.px(65))
	banner_lbl.position = Vector2(vs.x / 2.0 - banner_lbl.size.x / 2.0, vs.y * 0.3 - UI.px(56))
	banner_sub.position = Vector2(vs.x / 2.0 - banner_sub.size.x / 2.0, vs.y * 0.3 + UI.px(16))

# ---------- the shelf ----------
func _build_shelf() -> void:
	for c in shelf_row.get_children(): c.queue_free()
	cards.clear()
	var i := 0
	for def in ctl.side().loadout:
		var id: String = def.id
		var cb := _card_button("card", Vector4(8, 6, 8, 7))
		var b: Button = cb[0]; var v: VBoxContainer = cb[1]
		b.name = "Card_" + id
		b.custom_minimum_size.x = UI.px(140)
		b.toggle_mode = false
		var strip := ColorRect.new(); strip.color = Color(RCOL.get(def.get("rarity", "Bronze"), "#D29A63")); strip.custom_minimum_size.y = UI.px(4); strip.mouse_filter = Control.MOUSE_FILTER_IGNORE
		v.add_child(strip)
		var pic := TextureRect.new(); pic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; pic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		pic.custom_minimum_size = Vector2(UI.px(118), UI.px(84)); pic.mouse_filter = Control.MOUSE_FILTER_IGNORE
		pic.texture = shots.get_tex(def) if shots else null
		v.add_child(pic)
		var head := UI.panel("chip", Vector4(6, 1, 6, 2)); head.name = "HeadStart"
		var hl := UI.label("Lv %d" % (1 + ctl.head_start(id)), 13, Color(P.GOLD_LIGHT), "bold", 2); head.add_child(hl)
		head.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT, Control.PRESET_MODE_MINSIZE, 0)
		head.mouse_filter = Control.MOUSE_FILTER_IGNORE
		head.visible = ctl.head_start(id) > 0
		head.tooltip_text = "Head start: arrives at level %d" % (1 + ctl.head_start(id))
		pic.add_child(head)
		var nm := UI.label(def.name, 14.5, Color("#2a1a0c"), "display"); nm.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		nm.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; nm.custom_minimum_size = Vector2(UI.px(124), UI.px(36)); nm.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		nm.max_lines_visible = 2
		v.add_child(nm)
		var ic := HBoxContainer.new(); ic.alignment = BoxContainer.ALIGNMENT_CENTER; ic.add_theme_constant_override("separation", UI.px(3)); ic.mouse_filter = Control.MOUSE_FILTER_IGNORE
		for n in ["f_" + def.faction, "e_" + def.element, "k_" + def.kind] + (["k_" + def.unit.kind] if def.get("unit") != null else []):
			var t := TextureRect.new(); t.texture = UI.icon_tex(n); t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; t.custom_minimum_size = Vector2(UI.px(22), UI.px(22)); t.mouse_filter = Control.MOUSE_FILTER_IGNORE
			ic.add_child(t)
		var ft := UI.label("%d×%d" % [def.w, def.h], 13, Color("#5a3b25"), "bold"); ic.add_child(ft)
		v.add_child(ic)
		var foot := HBoxContainer.new(); foot.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var price := UI.rich(17, Color("#2a1a0c")); price.autowrap_mode = TextServer.AUTOWRAP_OFF; price.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		price.add_theme_font_override("normal_font", UI.font("display"))
		var owned := UI.rich(13, Color("#5a3b25")); owned.autowrap_mode = TextServer.AUTOWRAP_OFF; owned.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		owned.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		foot.add_child(price); foot.add_child(owned)
		v.add_child(foot)
		var key := ""
		if i < 9: key = str(i + 1)
		b.pressed.connect(func(): ctl.select_card(id); card_pressed.emit(id))
		b.tooltip_text = "%s · %s %s %s · %d×%d" % [def.name, def.faction, def.element, def.kind.capitalize(), def.w, def.h]
		shelf_row.add_child(b)
		cards[id] = {"button": b, "price": price, "owned": owned, "pic": pic, "def": def, "key": key}
		i += 1
	if shots and not shots.ready_one.is_connected(_on_shot): shots.ready_one.connect(_on_shot)

func _on_shot(id: String) -> void:
	for cid in cards:
		var c: Dictionary = cards[cid]
		if c.pic.texture == null: c.pic.texture = shots.get_tex(c.def)
	_details_pic_refresh()

func _shelf_refresh() -> void:
	var s = ctl.side()
	for id in cards:
		var c: Dictionary = cards[id]
		var def: Dictionary = c.def
		var pr: float = ctl.price(def)
		var poor: bool = s.gold < pr
		var sel: bool = ctl.sel_card == id
		var b: Button = c.button
		b.add_theme_stylebox_override("normal", UI.box("card", "sel" if sel else "", Vector4(8, 6, 8, 7)))
		b.add_theme_stylebox_override("hover", UI.box("card", "sel" if sel else "hover", Vector4(8, 6, 8, 7)))
		b.modulate = Color(0.62, 0.58, 0.56) if poor and not sel else Color.WHITE
		c.price.text = ("[color=#a3271b]%s[/color]" if poor else "%s") % UI.coin(pr, 17)
		var n: int = ctl.owned(def)
		c.owned.text = "Owned %d" % n if n else ""
		b.position.y = -UI.px(10) if sel else 0.0

func _details_pic_refresh() -> void:
	var pic := details_box.get_node_or_null("Head/Pic") as TextureRect
	var def = ctl.info_def() if ctl else null
	if pic and def != null and pic.texture == null and shots: pic.texture = shots.get_tex(def)

# ---------- the details panel ----------
func _details_refresh() -> void:
	var focus_name := ""
	var fo := get_viewport().gui_get_focus_owner()
	if fo and details.is_ancestor_of(fo): focus_name = fo.name
	for c in details_box.get_children(): c.queue_free()
	var def = ctl.info_def()
	right_col.visible = def != null and ctl.is_build()
	if def == null: return
	var b = ctl.building(ctl.sel_uid)
	var ink := Color("#2e1d10")
	# the head: picture, name, level, badges
	var head := HBoxContainer.new(); head.name = "Head"; head.add_theme_constant_override("separation", UI.px(10))
	var pic := TextureRect.new(); pic.name = "Pic"; pic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; pic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	pic.custom_minimum_size = Vector2(UI.px(110), UI.px(90)); pic.texture = shots.get_tex(def) if shots else null
	head.add_child(pic)
	var hv := VBoxContainer.new(); hv.size_flags_horizontal = Control.SIZE_EXPAND_FILL; hv.add_theme_constant_override("separation", UI.px(4))
	var nm := UI.label(def.name, 22, ink, "display"); nm.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	hv.add_child(nm)
	var sub := UI.rich(15, ink)
	var f: Vector2i = Vector2i(b.w, b.h) if b != null else ctl.foot(def)
	sub.text = ("[b][color=#8a5a10]Lv %d[/color][/b]  " % b.level if b != null else "") + "%s %s %s%s  [b]%d×%d[/b]" % [UI.img("f_" + def.faction, 22), UI.img("e_" + def.element, 22), UI.img("k_" + def.kind, 22),
		(" " + UI.img("k_" + def.unit.kind, 22)) if def.get("unit") != null else "", f.x, f.y]
	hv.add_child(sub)
	if b != null and b.path != null:
		var pc := UI.rich(14.5, ink); pc.text = "[b][color=#8a5a10]Path %s:[/color][/b] %s" % [b.path, def.paths[b.path].name]; hv.add_child(pc)
	head.add_child(hv)
	details_box.add_child(head)
	var line := ColorRect.new(); line.color = Color(0.35, 0.22, 0.12, 0.35); line.custom_minimum_size.y = UI.px(2); details_box.add_child(line)
	var body := UI.rich(14.5, ink); body.name = "Info"
	body.text = ctl.info_text().replace("#f0cf85", "#8a5a10").replace("#b8ad99", "#7a6650").replace("#9fe0a0", "#2f7a46")
	body.add_theme_constant_override("line_separation", UI.px(3))
	var sc := ScrollContainer.new(); sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED; sc.name = "InfoScroll"
	sc.add_child(body); body.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	details_box.add_child(sc)
	# the actions
	var st: Dictionary = ctl.strip()
	var acts := VBoxContainer.new(); acts.name = "Actions"; acts.add_theme_constant_override("separation", UI.px(8))
	if st.mode == "building":
		if st.pending or st.at_pick:
			var cap := UI.rich(15, ink); cap.text = "[b][color=#8a5a10]%s[/color][/b]" % ("Pick a path for this battle:" if st.pending else "Level %d picks a path for this battle:" % (b.level + 1))
			acts.add_child(cap)
			for p in ["A", "B"]:
				var x: Dictionary = def.paths[p]
				var pb := _card_button("gold" if st.pending else "btn", Vector4(12, 8, 12, 9))
				var btn: Button = pb[0]; btn.name = "Path" + p
				var t := UI.rich(15, Color("#2a1a08") if st.pending else P.TEXT, 0 if st.pending else 3)
				t.text = "[font_size=%d][b]%s  %s[/b][/font_size]%s\n%s" % [UI.px(18), p, x.name, ("   " + UI.coin(st.cost, 16)) if not st.pending else "", x.text]
				pb[1].add_child(t)
				btn.disabled = not st.pending and not st.can_upgrade
				btn.pressed.connect(func(): ctl.path_button(p))
				acts.add_child(btn)
		var row := HBoxContainer.new(); row.add_theme_constant_override("separation", UI.px(8))
		if not (st.pending or st.at_pick):
			var up := UI.button("", "gold", 19, Vector4(16, 9, 16, 10)); up.name = "Upgrade"
			up.text = "Upgrade  %d" % roundi(st.cost)
			up.icon = UI.icon_tex("coin"); up.expand_icon = false; up.add_theme_constant_override("icon_max_width", UI.px(22))
			up.icon_alignment = HORIZONTAL_ALIGNMENT_RIGHT
			up.disabled = not st.can_upgrade
			up.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			up.pressed.connect(func(): ctl.upgrade())
			row.add_child(up)
		var se := UI.button("Sell +%d%s" % [roundi(st.sell), " (full refund)" if st.full_refund else ""], "btn", 16, Vector4(14, 9, 14, 10)); se.name = "Sell"
		se.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		se.pressed.connect(func(): ctl.sell())
		row.add_child(se)
		var x := UI.button("✕", "chip", 16, Vector4(12, 8, 12, 9)); x.name = "Deselect"; x.tooltip_text = "Deselect"
		x.pressed.connect(func(): ctl.deselect())
		row.add_child(x)
		acts.add_child(row)
	elif st.mode == "placing":
		var row := HBoxContainer.new(); row.add_theme_constant_override("separation", UI.px(8))
		if st.turnable:
			var t := UI.button("⟳ Turn", "btn", 17, Vector4(16, 8, 16, 9)); t.name = "Turn"; t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			t.tooltip_text = "Turn %s, now %d wide by %d deep" % [def.name, st.foot.x, st.foot.y]
			t.pressed.connect(func(): ctl.turn())
			row.add_child(t)
		var x := UI.button("✕ Cancel", "chip", 16, Vector4(14, 8, 14, 9)); x.name = "CancelPlacing"; x.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		x.pressed.connect(func(): ctl.deselect())
		row.add_child(x)
		acts.add_child(row)
	details_box.add_child(acts)
	# keep the panel clear of the shelf: the text scrolls if it must
	await get_tree().process_frame
	if not is_instance_valid(sc): return
	var room: float = details_bottom() - right_col.position.y
	var fixed: float = head.size.y + acts.size.y + UI.px(60)
	sc.custom_minimum_size.y = clampf(body.get_content_height() + UI.px(4), UI.px(40), maxf(UI.px(40), room - fixed))
	if focus_name != "":
		var n := details.find_child(focus_name, true, false)
		if n is Control and (n as Control).focus_mode != Control.FOCUS_NONE: (n as Control).grab_focus()

# ---------- the tabs: bonuses and scouting ----------
func _tabs_refresh() -> void:
	for t in tabs: tabs[t].button_pressed = t == tab_sel
	var ink := "#3a2616"
	var txt := ""
	if tab_sel == "Bonuses":
		var ls: Array = ctl.bonus_lines(ctl.side())
		var pen = ctl.relic_marks(ctl.side()).pennant
		if pen != null: txt += "[color=#8a5a10]◆ [b]%s:[/b] +%d%% damage[/color] (%d %s of spawner)\n" % [ctl.relic("r_pennant").name, pen.pct, pen.kinds, "kind" if pen.kinds == 1 else "kinds"]
		if ls.is_empty(): txt = "[color=#7a6650]None yet. Place 2 different buildings of a faction or element.[/color]"
		for l in ls:
			var pips := ""
			for n in [2, 4, 6]: pips += ("[bgcolor=#c9932f][color=#2a1a08] %d [/color][/bgcolor] " % n) if l.level >= n else ("[bgcolor=#cbb894][color=#8a7a60] %d [/color][/bgcolor] " % n)
			var ico := UI.img(("f_" if FCOL.has(l.tag) else "e_") + l.tag, 18)
			txt += "%s [b]%s[/b] [color=#7a6650]%s %d[/color]  %s\n[color=%s]%s[/color]\n" % [ico, ("[color=#8a5a10]%s[/color]" % l.name) if l.level else l.name, l.tag, l.count, pips, ink if l.level else "#7a6650", l.text]
	else:
		var e: Dictionary = ctl.enemy_info()
		txt += "[b]%s[/b]\n" % (("Echo: " + e.echo) if e.echo != "" else e.name)
		var ic := ""
		for f in e.factions: ic += UI.img("f_" + f, 20) + " "
		for el in e.elements: ic += UI.img("e_" + el, 20) + " "
		txt += ic + "\n[color=#7a6650]Brings %d kinds of building, all hidden.[/color]\n" % e.kinds
		var seen: Array = ctl.seen_lines()
		txt += "[b]Enemy units seen[/b]\n"
		if seen.is_empty(): txt += "[color=#7a6650]None yet.[/color]\n"
		for s in seen:
			txt += "[b]%s[/b] · %s · %d last round · %d on the lane\n[color=#7a6650]%s[/color]\n" % [s.name, s.kind, s.last, s.lane, ctl.counter_hint(s.dt, s.at)]
		var sc: Array = ctl.scouted()
		if ctl.side().scout.size():
			txt += "[b][color=#8a5a10]Scouted buildings[/color][/b]\n"
			if sc.is_empty(): txt += "[color=#7a6650]The buildings it found are gone.[/color]\n"
			for b in sc: txt += "%s [color=#8a5a10]Lv %d[/color]%s\n" % [b.def.name, b.level, (" · %s: %s" % [b.path, b.def.paths[b.path].name]) if b.path != null else ""]
	tab_body.text = txt.strip_edges()

# ---------- refreshing ----------
func start_battle() -> void:
	_build_shelf()
	_gold_shown = -1.0
	_hp_last = [-1.0, -1.0]
	refresh(true)

func refresh(force := false) -> void:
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
	var mc = ctl.mine_cost()
	mine_txt.text = "[b]Gold mine[/b] [color=#f0cf85]Lv %d[/color]\n" % s.mine + ("[color=#b8ad99]Max level[/color]" if mc == null else "+%d income   [color=#f0cf85]Upgrade %s[/color]" % [roundi(Sim.C("mineIncome")), UI.coin(mc, 16)])
	mine_btn.disabled = mc == null or s.gold < mc or not build
	var tc = ctl.tower_cost()
	var tg: Dictionary = ctl.tower_gain()
	tower_txt.text = "[b]%s[/b] [color=#f0cf85]Lv %d[/color]\n" % ["Team tower" if ctl.players() > 1 else "Tower", ctl.tower_side().towerLvl] + ("[color=#b8ad99]Max level[/color]" if tc == null else "+%d max HP (no heal), +%s DMG\n[color=#f0cf85]Upgrade %s[/color]" % [roundi(tg.hp), ctl._n(tg.dmg), UI.coin(tc, 16)])
	tower_btn.disabled = tc == null or s.gold < tc or not build
	if build:
		_shelf_refresh()
		var sp: Dictionary = ctl.strip()
		strip_txt.text = sp.text
		var h: String = ctl.hint_line()
		hint_txt.text = h
		hint_txt.visible = h != ""
		start_btn.text = "Start round %d" % st.round
		_details_refresh()
		_tabs_refresh()
	else:
		right_col.visible = false
	_round_refresh()
	_speed_refresh()
	_unit_refresh()
	_prompts_refresh()
	_layout()

func set_phase_visuals(build: bool) -> void:
	start_btn.visible = build
	quit_btn.visible = ctl == null or ctl.st.get("phase") != "over"
	speed_btn.visible = not build and not (ctl and ctl.st.get("phase") == "over")
	lane_hint.visible = not build and ctl.sel_unit < 0
	strip_panel.visible = build
	if not build: unit_card.visible = ctl.sel_unit >= 0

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
	else:
		round_title.text = "Victory" if st.winner == 0 else "Defeat"
		round_sub.text = "Enemy tower destroyed" if st.winner == 0 else ("You quit" if st.get("quit", false) else ("Your team's tower destroyed" if ctl.players() > 1 else "Your tower destroyed"))
		timer_bar.visible = false

func _speed_refresh() -> void:
	speed_btn.text = "Speed ×%d" % ctl.speed
	speed_btn.tooltip_text = "Fast-forward: 1, 2 or 4 times as fast (kept between battles)"

func _unit_refresh() -> void:
	var u: Dictionary = ctl.unit_info()
	unit_card.visible = not u.is_empty() and ctl.st.phase == "combat"
	lane_hint.visible = u.is_empty() and ctl.st.phase == "combat"
	if u.is_empty(): return
	if u.get("dead", false):
		unit_title.text = "[color=#b8ad99]Unit killed.[/color]"
		unit_txt.text = ""
		return
	var tag_col := "#8fb3ff" if u.side == 0 else "#ff9a7a"
	unit_title.text = "[font_size=%d][b]%s[/b][/font_size]  [color=%s][b]%s[/b][/color]   [color=#f0cf85]Kills [b]%d[/b][/color]" % [UI.px(21), u.name, tag_col, u.whose, u.kills]
	var t: String = "%s %s  %s\n%s\n[color=#d8cbb0]%s[/color]" % [UI.img("k_" + str(u.dt), 20) if u.dt != null else "", UI.img("k_" + str(u.at), 20), u.line, u.stats, u.hint]
	if u.abilities != "": t += "\n[color=#d8cbb0]Abilities: %s[/color]" % u.abilities
	if u.from != "": t += "\n[color=#d8cbb0]%s[/color]" % u.from
	unit_txt.text = t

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
			_unit_refresh()
	# the build HUD slides out in combat and back in for the build phase
	var goal := 1.0 if st.phase == "build" else 0.0
	if _slide != goal:
		_slide = move_toward(_slide, goal, dt * 3.5)
		left_col.modulate.a = _slide; right_col.modulate.a = _slide; shelf.modulate.a = _slide
		_layout()
	left_col.visible = _slide > 0.01
	shelf.visible = _slide > 0.01
	# the banner
	if _banner_t >= 0:
		_banner_t += dt
		var life := 2.0 if st.phase != "over" else 99.0
		var a := clampf(_banner_t * 5.0, 0, 1) * clampf((life - _banner_t) * 3.0, 0, 1)
		banner.modulate.a = a
		var s := 1.0 + (0.0 if calm else 0.35 * pow(1.0 - clampf(_banner_t * 4.0, 0, 1), 2.0))
		banner.scale = Vector2(s, s)
		banner.pivot_offset = Vector2(get_viewport().get_visible_rect().size.x / 2.0, get_viewport().get_visible_rect().size.y * 0.3)
		if _banner_t > life: _banner_t = -1.0; banner.visible = false

func show_banner(title: String, sub := "", col: Color = Color(P.GOLD_LIGHT), ribbon := 0) -> void:
	banner_lbl.text = title; banner_sub.text = sub
	banner_lbl.add_theme_color_override("font_color", col)
	(banner.get_node("Ribbon") as Ribbon).tone = ribbon
	banner.visible = true; _banner_t = 0.0
	_layout()
	banner.get_node("Ribbon").queue_redraw()

func set_top_visible(on: bool) -> void:
	for n in ["TowerYou", "TowerFoe", "RoundPlaque", "Overtime", "Quit"]:
		var c := root.get_node_or_null(n) as Control
		if c: c.visible = on and (n != "Overtime" or (ctl and not ctl.st.is_empty() and ctl.overtime() > 0))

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

# how far down the details panel may reach: above the strip's ribbon, the shelf and Start round
func details_bottom() -> float:
	var counter: Control = shelf.get_node("Shelf")
	var y: float = counter.position.y + shelf.position.y
	var vs := get_viewport().get_visible_rect().size
	if strip_panel.visible and strip_panel.position.x + strip_panel.size.x > vs.x - UI.px(400): y = minf(y, strip_panel.position.y)
	if start_btn.visible and start_btn.position.y < y: y = start_btn.position.y
	return y - UI.px(14)

# the part of the screen the build HUD leaves free for the battlefield (the camera frames your base in it)
func free_rect() -> Rect2:
	var vs := get_viewport().get_visible_rect().size
	var m := UI.px(14)
	var x0 := m + UI.px(300) + UI.px(10)
	var x1 := vs.x - UI.px(380) - m - UI.px(10)
	var y0 := UI.px(112)
	var counter: Control = shelf.get_node("Shelf")
	var y1 := vs.y - counter.size.y - m - UI.px(90)
	return Rect2(x0, y0, maxf(UI.px(200), x1 - x0), maxf(UI.px(150), y1 - y0))

func gold_pos() -> Vector2:
	return gold_label.get_global_rect().get_center()

# rebuilds the HUD (after an Accessibility change: text size, team colours)
func rebuild() -> void:
	_build()
	if ctl and not ctl.st.is_empty():
		_build_shelf()
		set_phase_visuals(ctl.is_build())
		refresh(true)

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
