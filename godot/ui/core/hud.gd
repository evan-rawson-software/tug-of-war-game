# The run's top bar: lives as hearts, crowns, your deck and how full it is, and the menu on the right, which holds Settings.
# A dark stone shelf in a brass rim. Relics taken stand as icons in a row under its left end, each with its name and
# effect on hover, on controller focus, and on a tap; there is no row while you have none (Evan, 2026-12-22).
# In an Endless run the bar also holds its boons, each with how many you have, and the floor you are on.
extends Control

const Kit := preload("res://godot/ui/core/kit.gd")
const Pal := preload("res://godot/ui/theme/palette.gd")
const Icons := preload("res://godot/ui/core/icons.gd")
const Run := preload("res://godot/run/run.gd")
const TagCounts := preload("res://godot/ui/core/tag_counts.gd")
const BoonUI := preload("res://godot/ui/core/boon_ui.gd")
const CUI := preload("res://godot/ui/core/commander_ui.gd")
const RELIC := 48                # a relic icon's side
const FACE := 82                 # the commander's portrait, a little taller than the bar

var main: Node
var _lead: Button                # who leads the run, at the bar's left end; what they change on hover, focus or tap
var _lead_id := ""
var _lead_room: Control
var _hearts: HBoxContainer
var _crowns: Label
var _deck: Button
var _row: HBoxContainer          # the relic icons
var _tier: HBoxContainer         # the difficulty tier's rules, on a run that has one
var _rests: HBoxContainer        # the building that sits out the next battle (tier Weary Champions)
var _boons: HBoxContainer        # an Endless run's boons, one icon for each kind
var _floor: HBoxContainer        # and its floor
var _boons_of = null             # the seed of the run they are from
var _run := {}
var _shown: Array = []           # the relics the row shows
var _known := false              # false until the first refresh, so a loaded run's relics don't all flash as new
var _tip: PanelContainer
var _last_crowns := -1

func _init() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE)
	offset_bottom = 92
	mouse_filter = Control.MOUSE_FILTER_IGNORE

func build() -> void:
	var bar := Kit.panel("Stone")
	bar.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE)
	bar.offset_left = 24; bar.offset_right = -24; bar.offset_top = 14; bar.offset_bottom = 86
	add_child(bar)
	var h := Kit.hbox(26)
	bar.add_child(h)
	_lead_room = Kit.spacer(FACE - 26 - 14)
	h.add_child(_lead_room)
	_hearts = Kit.hbox(2)
	_hearts.set_meta("tut", "lives")
	_hearts.mouse_filter = Control.MOUSE_FILTER_PASS
	h.add_child(_hearts)
	h.add_child(_sep())
	var c := Kit.hbox(8)
	c.add_child(Kit.icon(Icons.run_icon("crown", 96), 42))
	_crowns = Kit.label("0", "Value")
	_crowns.add_theme_font_size_override("font_size", 34)
	c.add_child(_crowns)
	c.tooltip_text = "Crowns"
	c.mouse_filter = Control.MOUSE_FILTER_PASS
	c.set_meta("tut", "crowns")
	h.add_child(c)
	h.add_child(_sep())
	_deck = Kit.btn("Deck", "icon", func(): if main: main.show_pool())
	_deck.icon = Icons.glyph("deck", Color("#f4e4c1"), 48)
	_deck.tooltip_text = "Your buildings"
	_deck.set_meta("tut", "pool")
	h.add_child(_deck)
	_rests = Kit.hbox(0)
	h.add_child(_rests)
	_boons = Kit.hbox(8)
	_boons.name = "Boons"
	h.add_child(_boons)
	h.add_child(Kit.spacer(0, 0, true))
	_tier = Kit.hbox(6)
	_tier.name = "Tier"
	h.add_child(_tier)
	_floor = Kit.chip(Icons.loop(96), "", "Value", 42, " ")
	_floor.name = "Floor"
	_floor.get_child(1).add_theme_font_size_override("font_size", 34)
	h.add_child(_floor)
	var menu := Kit.btn("Menu", "icon", func(): if main: main.open_pause())
	menu.icon = Icons.glyph("menu", Color("#f4e4c1"), 48)
	h.add_child(menu)
	_lead = Kit.btn("", "clear")
	_lead.name = "Commander"
	_lead.position = Vector2(19, 9)
	_lead.custom_minimum_size = Vector2(FACE, FACE)
	_lead.size = Vector2(FACE, FACE)
	for sg in [_lead.mouse_entered, _lead.focus_entered, _lead.pressed]: sg.connect(_show_lead)
	_lead.mouse_exited.connect(func(): if not _lead.has_focus(): _hide_tip())
	_lead.focus_exited.connect(_hide_tip)
	add_child(_lead)
	_row = Kit.hbox(6)
	_row.name = "Relics"
	_row.position = Vector2(36, 99)
	_row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_row)

func _sep() -> Control:
	var r := ColorRect.new()
	r.color = Color(0.72, 0.57, 0.25, 0.45)
	r.custom_minimum_size = Vector2(2, 40)
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return r

func refresh(run: Dictionary, deck := _deck.visible) -> void:
	if run.is_empty(): return
	_deck.visible = deck
	_deck.text = "Deck %d/%d" % [run.pool.size(), Run.deckSize(run)]
	var c = Run.commander(run)
	_lead.visible = c != null
	_lead_room.visible = c != null
	if c != null and _lead_id != c.id:
		_lead_id = c.id
		for ch in _lead.get_children(): ch.queue_free()
		_lead.add_child(Kit.full(CUI.portrait(c, Vector2(FACE, FACE), true)))
	for ch in _hearts.get_children(): ch.queue_free()
	var mx := int(Run.CFG().lives)
	for i in mx:
		_hearts.add_child(Kit.icon(Icons.run_icon("heart" if i < int(run.lives) else "heart_lost", 96), 44))
	_hearts.tooltip_text = "Lives: %d of %d" % [int(run.lives), mx]
	var cr := int(run.crowns)
	_crowns.text = str(cr)
	if _last_crowns >= 0 and cr != _last_crowns and not Kit.calm():
		_crowns.pivot_offset = _crowns.size / 2
		var tw := create_tween()
		tw.tween_property(_crowns, "scale", Vector2.ONE * 1.35, 0.1)
		tw.tween_property(_crowns, "scale", Vector2.ONE, 0.2)
		_crowns.modulate = Pal.GOOD if cr > _last_crowns else Pal.BAD
		create_tween().tween_property(_crowns, "modulate", Color.WHITE, 0.6)
	_last_crowns = cr
	for ch in _tier.get_children() + _rests.get_children(): ch.queue_free()
	var rules := Run.tierRules(run)
	for i in rules.size():
		var tip := "%s: %s" % [rules[i].name, rules[i].text]
		if i == rules.size() - 1 and not Run.endless(run): tip += "\n" + Run.tierFoeText(Run.tierOf(run), true)   # on the tier's own mark, for all of them
		_tier.add_child(Kit.icon(Icons.tier(rules[i].id, 96), 42, tip))
	var tired = Run.entry(run, Run.resting(run))
	if tired != null:
		var d = Run.defFor(tired)
		var pic := Kit.icon(main.pictures.picture(d), 62, "%s sits out the next battle" % d.name)
		pic.name = "Resting"
		var moon := Kit.icon(Icons.tier("weary", 64), 0)
		moon.position = Vector2(36, 24); moon.size = Vector2(28, 28)
		pic.add_child(moon)
		_rests.add_child(pic)
	_run = run
	_floor.visible = Run.endless(run)
	if _floor.visible:
		_floor.get_child(1).text = "Floor %d" % maxi(1, Run.floorsReached(run))
		_floor.tooltip_text = "Loop %d" % Run.loopOf(run)
	_show_boons()
	_show_relics(run.relics)

# how much room the relic row takes under the bar: the screens' left column starts that much lower (screen.gd)
static func relic_room(run: Dictionary) -> int:
	return 0 if run.get("relics", []).is_empty() else RELIC + 14

func _show_boons() -> void:
	var now := BoonUI.owned(_run)
	var same: bool = _boons_of == _run.get("seed")   # a run just loaded has nothing new to show
	_boons_of = _run.get("seed")
	_boons.visible = not now.is_empty()
	var was := {}   # what the bar shows
	for b in _boons.get_children(): was[str(b.name)] = int(b.get_meta("n"))
	if now.size() == was.size() and now.all(func(id): return was.get(id) == BoonUI.have(_run, id)): return
	_hide_tip()
	for b in _boons.get_children():
		_boons.remove_child(b)
		b.queue_free()
	for id in now:
		var n := BoonUI.have(_run, id)
		var b := Kit.btn("", "clear")
		b.name = id
		b.set_meta("n", n)
		b.custom_minimum_size = Vector2(62, 52)
		var ic := Kit.icon(Icons.boon(id, 96), 48)
		ic.position = Vector2(2, 1)
		ic.size = Vector2(48, 48)
		b.add_child(ic)
		BoonUI.count(ic, n)
		_tips(b, _show_boon_tip.bind(id, b))
		_boons.add_child(b)
		if same and was.get(id, 0) < n: _flash(b)

# a new one shows itself
func _flash(b: Control) -> void:
	if Kit.calm(): return
	b.modulate = Color(2.2, 1.9, 1.2)
	create_tween().bind_node(b).tween_property(b, "modulate", Color.WHITE, 0.5)

func _tips(b: BaseButton, show: Callable) -> void:
	for sg in [b.mouse_entered, b.focus_entered, b.pressed]: sg.connect(show)
	b.mouse_exited.connect(func(): if not b.has_focus(): _hide_tip())
	b.focus_exited.connect(_hide_tip)

func _show_relics(ids: Array) -> void:
	if ids == _shown: return
	var fresh: Array = ids.filter(func(id): return not (id in _shown)) if _known else []
	_shown = ids.duplicate()
	_known = true
	_hide_tip()
	for ch in _row.get_children():
		_row.remove_child(ch)
		ch.queue_free()
	# past what fits beside a shelf screen's inspector the icons close up, so the row never needs a second line
	var step := minf(RELIC + 6, 1180.0 / maxf(1.0, ids.size()))
	_row.add_theme_constant_override("separation", int(step) - RELIC)
	for id in ids:
		var b := Kit.btn("", "clear")
		b.custom_minimum_size = Vector2(RELIC, RELIC)
		b.name = str(id)
		var back := Panel.new()
		back.add_theme_stylebox_override("panel", _slot())
		back.mouse_filter = Control.MOUSE_FILTER_IGNORE
		b.add_child(Kit.full(back))
		var ic := Kit.icon(Icons.relic(id, 96), RELIC - 8)
		b.add_child(Kit.full(ic))
		ic.offset_left = 4; ic.offset_top = 4; ic.offset_right = -4; ic.offset_bottom = -4
		b.mouse_entered.connect(_show_tip.bind(id, b))
		b.focus_entered.connect(_show_tip.bind(id, b))
		b.pressed.connect(_show_tip.bind(id, b))
		b.mouse_exited.connect(func(): if not b.has_focus(): _hide_tip())
		b.focus_exited.connect(_hide_tip)
		_row.add_child(b)
		b.focus_neighbor_top = _deck.get_path()
		if id in fresh and not Kit.calm():
			b.modulate.a = 0.0
			var tw := b.create_tween()
			tw.tween_property(b, "modulate", Color(1.6, 1.5, 1.2, 1.0), 0.25)
			tw.tween_property(b, "modulate", Color.WHITE, 0.5)
	if _row.get_child_count():
		_deck.focus_neighbor_bottom = _row.get_child(0).get_path()
	else:
		_deck.focus_neighbor_bottom = NodePath("")

static func _slot() -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = Color(0.09, 0.07, 0.1, 0.88)
	s.border_color = Color("#b8913f")
	s.set_border_width_all(2)
	s.set_corner_radius_all(10)
	s.shadow_color = Color(0, 0, 0, 0.45); s.shadow_size = 4; s.shadow_offset = Vector2(0, 2)
	return s

# the relic's name and what it does, on a parchment slip under its icon
func _show_tip(id: String, at: Control) -> void:
	_hide_tip()
	var r = Run.RELIC(id)
	var nm: String = r.name if r else id
	var said := "[b]%s[/b]\n%s" % [nm, _cap(Run.describeRelic(id).trim_prefix(nm + ": "))]
	if r and r.get("tag"): said += "\n" + TagCounts.bonus_now(r.tag, TagCounts.relic_brings(_run, id)[r.tag][0])
	var t := Kit.rich(said, "InkRich")
	t.custom_minimum_size.x = 400
	_slip(t, "RelicTip", Vector2(at.global_position.x - global_position.x, _row.position.y + RELIC + 8))

func _slip(t: RichTextLabel, named: String, at: Vector2) -> void:
	_tip = Kit.panel("Parchment", t)
	_tip.name = named
	_tip.mouse_filter = Control.MOUSE_FILTER_IGNORE
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_tip.z_index = 20
	add_child(_tip)
	_tip.position = at

# a boon's name and what all you have of it do together
func _show_boon_tip(id: String, at: Control) -> void:
	_hide_tip()
	var t := Kit.rich("[b]%s[/b]\n%s" % [Run.BOON(id).name, BoonUI.text(id, BoonUI.have(_run, id))], "InkRich")
	t.custom_minimum_size.x = 340
	_slip(t, "BoonTip", Vector2(at.global_position.x - global_position.x, 96))

func _show_lead() -> void:
	_hide_tip()
	_tip = CUI.slip(Run.commander(_run), _run.get("coop") != null)
	add_child(_tip)
	_tip.position = Vector2(24, 100)

func _hide_tip() -> void:
	if _tip != null and is_instance_valid(_tip): _tip.queue_free()
	_tip = null

func _cap(t: String) -> String:
	return t.substr(0, 1).to_upper() + t.substr(1)
