# Before a new run: who leads it, and how hard it is. The commanders' portraits in two rows with the chosen one's sheet beside
# them, and the difficulty tiers under them. Each commander climbs the tiers on their own (Evan, 2026-12-23: "Separate climbs"), so the row shows the chosen one's.
# Each tier adds its rule to the ones before it: every mark up to the chosen one is lit. A locked one still says what it will ask.
# The last card is Random (Evan, 2027-01-01: "Random starting class option"): main.gd begin() draws one of those who have the chosen tier open.
# Behind them, set apart, the Endless run (Evan, 2026-12-25: "Make an infinite run mode where it gets harder and harder until the player
# loses"): open from the start, with the chosen commander's best.
extends "res://godot/ui/core/screen.gd"

const CUI := preload("res://godot/ui/core/commander_ui.gd")
const Theme_ := preload("res://godot/ui/theme/ui_theme.gd")
const HoverCard := preload("res://godot/ui/core/hover_card.gd")
const MARK := 76
const GAP := 16             # between two cards
const SHEET := 536.0        # the width of the sheet's writing
const FRAME := 20.0         # what a card's frame takes of its width and of its height

var id := ""                # who is chosen
var tier := 0               # the mark chosen in the row: the difficulty tier, or ENDLESS
var _cards := {}            # commander id -> [button, its glow, its picture]
var _grid: Control          # holds the cards
var _names: Array = []      # the names on them
var _marks: Array = []      # [button, its icon, its number, its lock, its ring]
var _sheet: VBoxContainer
var _said: VBoxContainer
var _go: Button
var _tips: HoverCard

static func ENDLESS() -> int: return Run.TIERS().size() + 1   # the mark after the last tier's

func music() -> String: return "title"

func enter(_d := {}) -> void:
	guide_screen = "commander"
	main.stage.show_scene("title", {}, "title")
	var col := Kit.vbox(16)
	col.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	col.offset_left = 40; col.offset_right = -676; col.offset_top = 20; col.offset_bottom = -132
	col.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(col)
	col.add_child(Kit.ribbon("Commander"))
	_grid = Control.new()
	_grid.name = "Cards"
	_grid.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_grid.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_grid.set_meta("tut", "commanders")
	col.add_child(_grid)
	for c in Run.COMMANDERS() + [CUI.RANDOM]: _card(c)
	_grid.resized.connect(_lay)
	_lay()
	col.add_child(_tiers())
	_sheet = make_inspector()
	_tips = HoverCard.new(); _tips.main = main
	add_child(_tips)
	_go = Kit.btn("New run", "gold", func(): main.begin(id, 0 if tier == ENDLESS() else tier, tier == ENDLESS()), "main")
	_go.name = "Begin"
	_go.custom_minimum_size = Vector2(320, 76)
	action_bar([Kit.btn("Back", "", main.to_title, "back"), _go])
	lead(main.progress.leader)

# ---------- the cards ----------
# the cards' buttons in their two rows, the upper one first: three over three, four over four, and an odd one in the upper row
func _rows() -> Array:
	var all: Array = _cards.values().map(func(x): return x[0])
	var n := ceili(all.size() / 2.0)
	return [all.slice(0, n), all.slice(n)].filter(func(r): return not r.is_empty())

# every card as large as fits, no wider than its portrait is, and each row in the middle
func _lay() -> void:
	var rows := _rows()
	var h := (_grid.size.y - GAP * (rows.size() - 1)) / rows.size()
	var w := minf((_grid.size.x - GAP * (rows[0].size() - 1)) / rows[0].size(), (h - FRAME) * CUI.CARD.x / CUI.CARD.y + FRAME)
	for r in rows.size():
		var from: float = (_grid.size.x - w * rows[r].size() - GAP * (rows[r].size() - 1)) / 2.0
		for i in rows[r].size():
			rows[r][i].position = Vector2(from + i * (w + GAP), r * (h + GAP)).round()
			rows[r][i].size = Vector2(w, h).round()
	# the names as large as they fit their cards: one size for all
	var px := int(minf(36 * GameSettings.text_scale(), 40))
	var f: Font = Theme_.font("display")
	while px > Theme_.least(18) and _names.any(func(l): return f.get_string_size(l.text, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x > w - 28): px -= 1
	for l in _names: l.add_theme_font_size_override("font_size", px)

func _card(c: Dictionary) -> void:
	var b := Kit.btn("", "clear", lead.bind(c.id), "", "page")
	b.name = c.id.capitalize()
	var glow := NinePatchRect.new()
	glow.texture = Theme_.tex("select.png")
	for m in ["left", "right", "top", "bottom"]: glow.set("patch_margin_" + m, 30)
	glow.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(Kit.full(glow))
	glow.offset_left = -14; glow.offset_top = -14; glow.offset_right = 14; glow.offset_bottom = 14
	var pic := CUI.portrait(c, Vector2(330, 290))
	pic.custom_minimum_size = Vector2.ZERO
	b.add_child(Kit.full(pic))
	# the name on a dark foot that fades up into the picture
	var foot := TextureRect.new()
	var g := Gradient.new()
	g.set_color(0, Color(0.05, 0.03, 0.04, 0.0)); g.set_color(1, Color(0.05, 0.03, 0.04, 0.96))
	g.add_point(0.4, Color(0.05, 0.03, 0.04, 0.9))
	var gt := GradientTexture2D.new()
	gt.gradient = g; gt.fill_to = Vector2(0, 1); gt.width = 4; gt.height = 128
	foot.texture = gt
	foot.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	foot.stretch_mode = TextureRect.STRETCH_SCALE
	foot.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var ts: float = GameSettings.text_scale()
	foot.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	foot.offset_top = -92 * ts; foot.offset_left = 11; foot.offset_right = -11; foot.offset_bottom = -11
	pic.add_child(foot)
	pic.move_child(foot, pic.get_child_count() - 2)
	var v := Kit.vbox(2)
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	v.offset_left = 14; v.offset_right = -14; v.offset_bottom = -14; v.offset_top = -62 * ts
	var nm := Kit.label(CUI.short(c), "Heading", false, HORIZONTAL_ALIGNMENT_CENTER)
	_names.append(nm)
	v.add_child(nm)
	pic.add_child(v)
	var far := Control.new()
	far.mouse_filter = Control.MOUSE_FILTER_IGNORE
	far.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	pic.add_child(far)
	var open: int = main.progress.open_for(c.id)
	if open and not CUI.is_random(c):   # how far this one has climbed
		var m := Kit.icon(Icons.tier(Run.TIERS()[open - 1].id, 128), 52)
		m.name = "Climbed"
		m.position = Vector2(-66, 14); m.size = Vector2(52, 52)
		far.add_child(m)
		b.tooltip_text = "Unlocked up to tier %s" % Icons.ROMAN[open]
	b.focus_entered.connect(func(): if GameSettings.pad_mode: lead(c.id))
	_grid.add_child(b)
	_cards[c.id] = [b, glow, pic]

func lead(who: String) -> void:
	if who == id: return
	id = who
	tier = ENDLESS() if main.progress.endless_for(id) else main.progress.last_for(id)
	for k in _cards:
		_cards[k][1].visible = k == id
		_cards[k][2].modulate = Color.WHITE if k == id else Color(0.76, 0.74, 0.78)
	_light()
	_fill()
	_wire()

# where the stick goes: along a row and on to the building of the chosen one, up and down between the rows, from the last one down to the
# chosen difficulty, and from there back up to the chosen commander
func _wire() -> void:
	var rows := _rows()
	var here: Control = _cards[id][0]
	var own: Control = _sheet.find_child("Brings", true, false)
	if own == null: own = _go   # Random brings nothing
	for r in rows.size():
		var row: Array = rows[r]
		for i in row.size():
			row[i].focus_neighbor_left = row[maxi(0, i - 1)].get_path()
			row[i].focus_neighbor_right = (row[i + 1] if i + 1 < row.size() else own).get_path()
			row[i].focus_neighbor_top = rows[maxi(0, r - 1)][i].get_path()
			row[i].focus_neighbor_bottom = (rows[r + 1][mini(i, rows[r + 1].size() - 1)] if r + 1 < rows.size() else _marks[tier][0]).get_path()
	for m in _marks: m[0].focus_neighbor_top = here.get_path()
	if own != _go:
		own.focus_neighbor_left = here.get_path()
		own.focus_neighbor_bottom = _go.get_path()
	_marks[-1][0].focus_neighbor_right = _go.get_path()
	_go.focus_neighbor_top = (own if own != _go else here).get_path()

# ---------- the chosen one: what they change, their base and the building they bring ----------
func _fill() -> void:
	for c in _sheet.get_children():
		_sheet.remove_child(c)
		c.queue_free()
	_tips.hide_card()
	var c: Dictionary = CUI.of(id)
	var ts: float = GameSettings.text_scale()
	var v := Kit.vbox(int(20 / ts / ts))
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var nm := Kit.label(c.name, "InkHeading", true)
	var px := int(36 * ts)   # on one line, with the largest text too
	var wide: float = main.root.theme.get_font("font", "InkHeading").get_string_size(c.name, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x
	nm.add_theme_font_size_override("font_size", mini(px, int(px * SHEET / wide)))
	if CUI.is_random(c):
		for x in [nm, Kit.label(c.text, "Ink", true), _pool()]: v.add_child(x)
	else:
		v.add_child(Kit.vbox(0, [nm, Kit.label(c.motto, "InkSmall", true)]))
		for ln in CUI.lines(c): v.add_child(CUI.row(ln, 48))
		var plan: Control = CUI.Plan.new().setup(c, 196 / ts / (ts if size.y < 1150 else 1.0))
		var base := Kit.label(c.baseText, "Ink", true)
		base.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		base.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		v.add_child(Kit.hbox(22, [plan, base]))
		v.add_child(_brings(CUI.building(c)))
	var sc := ScrollContainer.new()
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	sc.size_flags_vertical = Control.SIZE_EXPAND_FILL
	sc.add_child(v)
	_sheet.add_child(sc)

# their own building in a box of its own, with its whole sheet beside it on hover; pressed, the sheet opens in a window
func _brings(d: Dictionary) -> Control:
	var pic: Texture2D = main.pictures.picture(d)
	var box := CUI.starter(d, pic)
	for n in [box] + box.find_children("*", "Control", true, false): n.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var b := Kit.btn("", "clear", func(): main.modal("", CUI.sheet(d, pic), 760, 640), "info", "page")
	b.name = "Brings"
	b.add_child(Kit.full(box))
	b.custom_minimum_size.y = 224
	box.minimum_size_changed.connect(func(): b.custom_minimum_size.y = box.get_combined_minimum_size().y)
	_tips.give(b, d.id, CUI.sheet_card.bind(d, pic))
	return Kit.margin(b, 8, 4, 8, 8)

# Random: everybody it can become on the chosen difficulty
func _pool() -> Control:
	var can: Array = main.progress.can_lead(0 if tier == ENDLESS() else tier)
	var g := GridContainer.new()
	g.name = "Pool"
	g.columns = 5
	for k in ["h_separation", "v_separation"]: g.add_theme_constant_override(k, 12)
	for who in can: g.add_child(CUI.face(GD.commander(who), 92))
	var v := Kit.vbox(14, [g])
	if can.size() < Run.COMMANDERS().size():
		v.add_child(Kit.label("Only commanders who have unlocked tier %s:" % Icons.ROMAN[tier], "Ink", true))
		v.move_child(g, 1)
	return v

# ---------- the difficulty ----------
func _tiers() -> Control:
	var row := Kit.hbox(6)
	for i in Run.TIERS().size() + 1: _mark(row, i)
	var line := ColorRect.new()
	line.color = Color(Pal.GOLD_LIGHT, 0.4)
	line.custom_minimum_size = Vector2(2, MARK)
	line.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(Kit.margin(line, 6, 0, 6, 0))
	_mark(row, ENDLESS())
	_said = Kit.vbox(4)
	_said.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_said.alignment = BoxContainer.ALIGNMENT_CENTER
	_said.custom_minimum_size.y = 172 * GameSettings.text_scale()     # its text changes, its size doesn't
	var p := Kit.panel("", Kit.hbox(26, [row, _said]))
	p.name = "Tiers"
	p.add_theme_stylebox_override("panel", Theme_.sbt("panel_stone.png", 34, Vector4(28, 18, 30, 18)))
	return p

func _mark(row: Control, i: int) -> void:
	var b := Kit.btn("", "clear", choose.bind(i), "", "click")
	b.name = "Tier%d" % i if i < ENDLESS() else "Endless"
	b.custom_minimum_size = Vector2(MARK + 10, MARK + 40 * GameSettings.text_scale())
	b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var ic := Kit.icon(Icons.loop(256) if i == ENDLESS() else Icons.tier(Run.TIERS()[i - 1].id if i else "normal", 256), MARK)
	ic.position = Vector2(5, 4); ic.size = Vector2(MARK, MARK)
	var ring := Panel.new()
	var s := StyleBoxFlat.new()
	s.draw_center = false
	s.border_color = Color("#ffe9a8"); s.set_border_width_all(5); s.set_corner_radius_all(60)
	s.shadow_color = Color(1.0, 0.8, 0.35, 0.5); s.shadow_size = 10
	ring.add_theme_stylebox_override("panel", s)
	ring.mouse_filter = Control.MOUSE_FILTER_IGNORE
	ring.position = Vector2(1, 0); ring.size = Vector2(MARK + 8, MARK + 8)
	b.add_child(ring)
	b.add_child(ic)
	var n := Kit.label(Icons.ROMAN[i] if i < ENDLESS() else "", "Subhead", false, HORIZONTAL_ALIGNMENT_CENTER)
	n.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	n.offset_top = -36 * GameSettings.text_scale()
	b.add_child(n)
	var l := Kit.icon(Icons.glyph("lock", Color("#f0cf85"), 96, 2.6), 0)
	l.position = Vector2(MARK - 26, MARK - 30); l.size = Vector2(34, 34)
	b.add_child(l)
	b.mouse_entered.connect(_say.bind(i))
	b.mouse_exited.connect(func(): _say(tier))
	b.focus_entered.connect(_say.bind(i))
	b.focus_exited.connect(func(): _say(tier))
	row.add_child(b)
	_marks.append([b, ic, n, l, ring])

func _locked(i: int) -> bool: return i < ENDLESS() and i > main.progress.open_for(id)

func choose(i: int) -> void:
	if _locked(i):
		Kit.sfx("deny")
		_say(i)
		return
	tier = i
	_light()
	if id == Run.RANDOM: _fill()   # who it can become
	_wire()

func _light() -> void:
	for i in _marks.size():
		var on: bool = i == tier or (i > 0 and i < tier and tier < ENDLESS())
		_marks[i][1].modulate = Color(0.42, 0.4, 0.44) if _locked(i) else (Color.WHITE if on else Color(0.62, 0.6, 0.62))
		_marks[i][2].modulate.a = 0.4 if _locked(i) else (1.0 if on else 0.65)
		_marks[i][3].visible = _locked(i)
		_marks[i][4].visible = i == tier
	_say(tier)

# a tier's name and rule beside the marks, or what the Endless run is and how far this commander got in it
func _say(i: int) -> void:
	for c in _said.get_children(): c.queue_free()
	var t: Dictionary = Run.ENDLESS() if i == ENDLESS() else (Run.TIERS()[i - 1] if i else {"name": "Normal", "text": ""})
	if i == ENDLESS() and main.progress.best_floor(id) > 0:
		var b := Kit.label("Best: floor %d" % main.progress.best_floor(id), "Sub")
		b.add_theme_color_override("font_color", Pal.GOLD_LIGHT)
		b.size_flags_vertical = Control.SIZE_SHRINK_END
		_said.add_child(Kit.hbox(0, [Kit.label(t.name, "Subhead"), Kit.spacer(0, 0, true), b]))
	else: _said.add_child(Kit.label(t.name, "Subhead", true))
	if t.text != "": _said.add_child(Kit.label(t.text, "Sub", true))
	if i > 0 and i < ENDLESS(): _said.add_child(Kit.label(Run.tierFoeText(i), "Sub", true))
	if not _locked(i): return
	var l := Kit.label("To unlock: win on %s with %s." % ["Normal" if i == 1 else "tier " + Icons.ROMAN[i - 1], "any commander" if id == Run.RANDOM else CUI.short(CUI.of(id))], "Small", true)
	l.add_theme_color_override("font_color", Pal.GOLD_LIGHT)
	_said.add_child(l)

func on_tab(dir: int) -> bool:
	var ids: Array = _cards.keys()
	var who: String = ids[posmod(ids.find(id) + dir, ids.size())]
	lead(who)
	_cards[who][0].grab_focus()
	Kit.sfx("page")
	return true

func on_back() -> bool:
	main.to_title()
	return true

func default_focus() -> Control:
	return _cards[id][0]
