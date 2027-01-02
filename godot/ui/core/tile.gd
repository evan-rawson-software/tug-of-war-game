# A card on a shelf (docs/cards.md): rarity strip, the building's picture with its roll's colour round it, its name, its badges and a footer (price,
# Deal, Sold, Added). Relics and a bigger deck use the same card with an icon instead of a picture.
# A building's card is in its faction's colour, and its picture on its element's (card_paint.gd).
# It is a Button, so mouse, touch, keyboard and controller all choose it the same way; `selected` draws the gold glow.
extends Button

const Kit := preload("res://godot/ui/core/kit.gd")
const Pal := preload("res://godot/ui/theme/palette.gd")
const Icons := preload("res://godot/ui/core/icons.gd")
const Theme_ := preload("res://godot/ui/theme/ui_theme.gd")
const RollMark := preload("res://godot/ui/core/roll_mark.gd")
const TraitMark := preload("res://godot/ui/core/trait_mark.gd")
const AetherSky := preload("res://godot/ui/core/aether_sky.gd")
const Uniques := preload("res://godot/ui/core/uniques.gd")
const Heroes := preload("res://godot/ui/core/heroes.gd")
const CardPaint := preload("res://godot/ui/core/card_paint.gd")
const UpgradeView := preload("res://godot/ui/core/upgrade_view.gd")
const RelicFrame := preload("res://godot/ui/core/relic_frame.gd")
const WareFrame := preload("res://godot/ui/core/ware_frame.gd")

var def = null             # building definition, or null for a relic or tower card
var selected := false: set = set_selected
var _glow: NinePatchRect
var _face: PanelContainer
var _pic: TextureRect
var _foot: Label
var _stamp: Label
var _strip: ColorRect
var _ink := Pal.INK        # what it is written in: light on a building's painted card
var _ink_poor := Pal.INK_RED

# a card this wide has room for its roll's word under the longest name (in a small window the writing is larger); a smaller one leaves it
# to the sheet
static func has_word(w: float) -> bool: return w >= (150.0 if Theme_.shrink > 0.0 else 138.0)

# a small card's name, or any in a small window (ui_theme.gd least()): in the narrower type of the text, nearer the card's edges,
# and a longest word that is still too wide is set a little narrower rather than broken
func _small_name(nm: Label, w: float) -> void:
	var f: Font = Theme_.font("body_bold")
	var px := Theme_.least(int(clampf(w / 8.5, 17, 24)))
	_face.add_theme_stylebox_override("panel", Theme_.sbt("card.png", 20, Vector4(6, 12, 6, 12)))
	_pic.custom_minimum_size.y = minf(_pic.custom_minimum_size.y, w * 0.47)
	nm.custom_minimum_size.x = w - 14
	var wide := func(g: Font) -> float: return Array(nm.text.split(" ")).map(func(t): return g.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x).max()
	var longest: float = wide.call(f)
	if longest > w - 14:
		var v: FontVariation = f.duplicate() if f is FontVariation else FontVariation.new()
		if not f is FontVariation: v.base_font = f   # (in a large window it is the plain file)
		v.variation_transform = Transform2D(Vector2((w - 16) / longest, 0), Vector2(0, 1), Vector2.ZERO)
		for k in 4:   # narrower letters can keep the room they had: close them up until the word fits
			if wide.call(v) <= w - 14: break
			v.spacing_glyph = -k - 1
		f = v
	nm.add_theme_font_override("font", f)
	nm.add_theme_font_size_override("font_size", px)

# o: {whose (a teammate's building: their number in player_colors.gd), def | name+icon+rarity_col | relic (its id: name, icon and frame are its own), ware (the same for a boon or one of the market's other wares: ids in ware_frame.gd), height (else by its width), foot (text), to_rank (in place of it: the least roll rank an upgrade gives it) or to_level (the level it starts battles at then), change (UpgradeView.of: in place of both, exactly what an upgrade makes of it), poor (bool), sold (bool), badge (text, e.g. "Deal"), width, count (how many of it you own, on its picture: a boon), brings (Kit.badges; on a relic just its count)}
func setup(o: Dictionary) -> Button:
	theme_type_variation = "ClearButton"
	focus_mode = Control.FOCUS_ALL
	mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	var w: float = o.get("width", 214)
	var h: float = o.get("height", w * 1.52)
	custom_minimum_size = Vector2(w, h)
	clip_contents = false
	def = o.get("def")
	if def: _ink = CardPaint.INK; _ink_poor = CardPaint.INK_POOR
	var aether: bool = def != null and def.element == Kit.GD.AETHER
	if aether and not o.get("sold", false): AetherSky.around(self, clampf(w * 0.1, 12, 20), 10)
	_glow = NinePatchRect.new()
	_glow.texture = Theme_.tex("select.png")
	_glow.patch_margin_left = 30; _glow.patch_margin_right = 30; _glow.patch_margin_top = 30; _glow.patch_margin_bottom = 30
	Kit.full(_glow)
	_glow.offset_left = -14; _glow.offset_top = -14; _glow.offset_right = 14; _glow.offset_bottom = 14
	_glow.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_glow.visible = false
	add_child(_glow)
	_face = Kit.panel("Card")
	Kit.full(_face)
	_face.clip_contents = true
	_face.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_face)
	var v := Kit.vbox(4)
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_face.add_child(v)
	_strip = ColorRect.new()
	_strip.custom_minimum_size = Vector2(0, 7)
	_strip.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var rc: Color = o.get("rarity_col", Pal.RCOL.get(def.rarity, Pal.GOLD) if def else Color("#7E5BC2"))
	_strip.color = rc
	v.add_child(_strip)
	_pic = TextureRect.new()
	_pic.custom_minimum_size = Vector2(0, w * (0.6 if w >= 150 else 0.54))
	_pic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_pic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_pic.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if def:
		var pics: Node = (Engine.get_main_loop() as SceneTree).root.get_node_or_null("Main/Pictures")
		if pics: _pic.texture = pics.picture(def, false, int(o.get("whose", -1)))
		CardPaint.ground(_pic, def.element, {"zoom": w / 170.0})
		var line := ColorRect.new()   # a dark foot under the rarity's edge, or bronze is lost on a brown card
		line.color = Color(0.09, 0.05, 0.03, 0.75); line.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_strip.add_child(line)
		line.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
		line.offset_top = 0; line.offset_bottom = 2
		_pic.add_child(RollMark.new().setup(def, {"pip": clampf(w / 22.0, 6.0, 10.0)}))
		TraitMark.on(_pic, def, int(clampf(w * 0.27, 32, 54)))
		_pic.add_child(_plan(w))
		_role(w)
	else:
		_pic.texture = o.get("icon"); _pic.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS   # drawn larger than it shows
	v.add_child(_pic)
	if int(o.get("count", 0)) > 0: load("res://godot/ui/core/boon_ui.gd").count(_pic, int(o.count), 22, true)
	var nm := Kit.label(def.name if def else str(o.get("name", "")), "CardName", true, HORIZONTAL_ALIGNMENT_CENTER)
	var framed := o.has("relic") or o.has("ware")
	var room := w - (maxf(20.0, w * 0.1) if framed else 28.0)   # a relic's ribbon is as wide as its card
	nm.custom_minimum_size = Vector2(room, 0)
	nm.max_lines_visible = 2
	var px_name := Theme_.least(int(clampf(w / 9.2, 14, 22)), "display")
	var too_wide := func(px: int) -> bool: return Array(nm.text.split(" ")).any(func(t): return Theme_.font("display").get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x > room)
	if framed and Theme_.shrink == 0.0:   # BROODMOTHER'S, a hair too wide
		for i in 2: if too_wide.call(px_name): px_name -= 1
	var small: bool = w < 130.0 or Theme_.shrink > 0.0 and w < 180.0 or def == null and too_wide.call(px_name)
	if small: _small_name(nm, w)
	else:
		while px_name > 12 and too_wide.call(px_name): px_name -= 1   # THUNDERDRAKE on a card of 150: never broken in two
		nm.add_theme_font_size_override("font_size", px_name)
	nm.add_theme_constant_override("line_spacing", -4)
	nm.size_flags_vertical = Control.SIZE_EXPAND_FILL
	nm.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	v.add_child(nm)
	if def == null:   # its picture gets all that a name of two lines, a count and a price leave, so the pictures of a shelf are one size
		_pic.custom_minimum_size.y = w * 0.3
		_pic.size_flags_vertical = Control.SIZE_EXPAND_FILL
		nm.size_flags_vertical = Control.SIZE_FILL
		var f: Font = nm.get_theme_font("font") if small else Theme_.font("display")
		nm.custom_minimum_size.y = 2 * f.get_height(nm.get_theme_font_size("font_size")) - 4
	if def and has_word(w):
		v.add_theme_constant_override("separation", 2)
		var px := Theme_.least(int(clampf(w / 11.0, 14, 18)))
		var word := RollMark.tag(RollMark.of(def), px)
		v.add_child(word if TraitMark.of(def) == "" else _words(word, TraitMark.tag(TraitMark.of(def), px), px, w))
	if def:
		var bc := Control.new()   # the row may run into the card's margins, so it never makes the card wider
		bc.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var b: BoxContainer = Kit.badges(def, int(clampf((w - 40) / 5.6, 18, 28)), false, o.get("brings", {}))
		b.add_theme_constant_override("separation", 2)
		b.mouse_filter = Control.MOUSE_FILTER_IGNORE
		for c in b.find_children("*", "Control", true, false): c.mouse_filter = Control.MOUSE_FILTER_PASS if c.name == "Element" else Control.MOUSE_FILTER_IGNORE
		bc.custom_minimum_size.y = b.get_combined_minimum_size().y
		bc.add_child(b)
		b.set_anchors_preset(Control.PRESET_CENTER)
		b.grow_horizontal = Control.GROW_DIRECTION_BOTH; b.grow_vertical = Control.GROW_DIRECTION_BOTH
		v.add_child(bc)
	else:
		# a relic: its picture is the badge already. When it moves the Singing Spire, the other element's count
		# stands beside it, each with its icon; more than one other is left to the sheet
		var brings: Dictionary = o.get("brings", {})
		var row := Kit.hbox(5)
		row.alignment = BoxContainer.ALIGNMENT_CENTER
		row.mouse_filter = Control.MOUSE_FILTER_IGNORE
		for tag in brings if brings.size() == 2 else brings.keys().slice(0, 1):
			var n := Kit.brought(tag, brings[tag], int(clampf(w / 8.5, 17, 24)))
			if n == null: continue
			if brings.size() == 2:
				row.add_child(Kit.icon(Icons.faction(tag, 48) if tag in Kit.GD.FACTIONS else Icons.element(tag, 48), int(clampf(w / 8.0, 18, 24))))
			row.add_child(n)
		row.custom_minimum_size.y = Theme_.font("body_bold").get_height(Theme_.least(int(clampf(w / 8.5, 17, 24))))
		v.add_child(row)
	_foot = Kit.label("", "InkBold", false, HORIZONTAL_ALIGNMENT_CENTER)
	_foot.add_theme_font_size_override("font_size", Theme_.least(int(clampf(w / 8.5, 17, 24))))
	v.add_child(_foot)
	if Uniques.is_one(def): _crown(v, w, small)
	if def:
		CardPaint.body(_face, def)
		CardPaint.ink(v)
	if framed: _enshrine(RelicFrame if o.has("relic") else WareFrame, str(o.relic if o.has("relic") else o.ware), v, nm, v.get_child(v.get_child_count() - 2), w)
	if Heroes.is_one(def):
		var px_star := clampf(w * 0.26, 34, 60)
		Heroes.on(self, int(px_star))
		var found := _pic.get_node_or_null("TraitBadge") as Control   # beside the star, not under it
		if found: found.position.x += roundf(px_star * 0.42); _seat_role(w)
	set_foot(str(o.get("foot", "")), bool(o.get("poor", false)))
	if o.has("change"): v.add_child(_change(o.change, w))
	elif o.has("to_rank"):
		var to := Kit.hbox(5, [_written("→", 17, _ink), RollMark.tag(int(o.to_rank), Theme_.least(int(clampf(w / 11.0, 14, 18)))) if has_word(w) else RollMark.pips(int(o.to_rank), clampf(w / 20.0, 6.0, 9.0)), _written("+" if int(o.to_rank) < RollMark.HOLO else "", 17, _ink)])
		for c in [to.get_child(0), to.get_child(2)]: c.add_theme_font_size_override("font_size", Theme_.least(int(clampf(w / 8.5, 17, 24))))
		to.name = "To"
		to.alignment = BoxContainer.ALIGNMENT_CENTER
		to.mouse_filter = Control.MOUSE_FILTER_IGNORE
		v.add_child(to)
		_foot.visible = false
	elif o.has("to_level"): set_foot("→ Lv %d" % int(o.to_level))
	_stamp = Kit.label("", "Heading", false, HORIZONTAL_ALIGNMENT_CENTER)
	_stamp.rotation = -0.3
	_stamp.add_theme_color_override("font_color", Color("#c8443a"))
	_stamp.add_theme_font_size_override("font_size", 46)
	Kit.full(_stamp)
	_stamp.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_stamp.visible = false
	add_child(_stamp)
	if o.get("sold", false):
		set_stamp("Sold")
	if str(o.get("badge", "")) != "":
		var bl := Kit.label(o.badge, "Glyph")
		var bp := Kit.panel("StoneHi", bl)
		bp.position = Vector2(w * 0.5 - 50, -16 if w >= 180 else -28)   # on a small card higher, clear of the trait's and the shape's corners
		bp.mouse_filter = Control.MOUSE_FILTER_IGNORE
		bl.add_theme_color_override("font_color", Pal.GOLD_LIGHT)
		add_child(bp)
	Kit.juice(self, 1.05)
	pressed.connect(func(): Kit.sfx("page"))
	return self

# its shape on the base, in the picture's free corner of every card (Evan, 2026-12-28: "so you dont have to click on it to see the shape"): tiles of
# one size on a shelf, so two shapes compare at a glance, and only the longest are drawn a little smaller. The dark behind it is the tags'
func _plan(w: float) -> Control:
	var full: Vector2 = Icons.footprint_size(Kit.CT.cells_of(def), 10) / 10.0   # in tiles
	var fp := Kit.footprint(def, int(minf(clampf(w / 13.0, 8, 15), minf(w * 0.38 / full.x, w * 0.32 / full.y))))
	fp.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var box := StyleBoxFlat.new()
	box.bg_color = Color(0.09, 0.06, 0.05, 0.85)
	box.set_corner_radius_all(5)
	box.set_content_margin_all(2)
	var p := PanelContainer.new()
	p.name = "Plan"
	p.add_theme_stylebox_override("panel", box)
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	p.add_child(fp)
	p.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	p.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	p.offset_left = -5; p.offset_right = -5; p.offset_top = 5   # just inside the roll's frame
	return p

# what its unit is good for (docs/roles.md), in the picture's top left corner; a trait's badge comes first, and it hangs beside or under that
func _role(w: float) -> void:
	if Kit.CT.role(def) == "": return
	var px := int(clampf(w * 0.2, 20, 36))
	var r: TextureRect = Kit.icon(Icons.role(Kit.CT.role(def)), px, Kit.CT.role_tip(def))
	r.name = "Role"
	r.size = Vector2(px, px)
	_pic.add_child(r)
	_seat_role(w)

func _seat_role(w: float) -> void:
	var r := _pic.get_node_or_null("Role") as Control
	if r == null: return
	var px := r.size.x
	r.position = Vector2(4, 4)
	var found := _pic.get_node_or_null("TraitBadge") as Control
	if found:
		r.position.x = found.position.x + found.size.x
		if r.position.x + px > w - 36 - _pic.get_node("Plan").get_combined_minimum_size().x: r.position = Vector2(4, found.position.y + found.size.y)   # a wide shape: under it

# what an upgrade makes of it: its new roll, or its new starting level, and the numbers that change, old → new
func _change(c: Dictionary, w: float) -> Control:
	_foot.visible = false
	var px := Theme_.least(int(clampf(w / 8.5, 17, 24)))
	var small_px := Theme_.least(int(clampf(w / 11.0, 14, 18)))
	var arrow := func() -> Label: return _written("→", px, _ink)
	if not c.has("to"): return _numbers(Kit.vbox(0), c.rows, w, px)   # its roll stays (the Alchemist's Vat)
	var top := Kit.hbox(5, [_written("Lv %d" % c.level[0], px, _ink), arrow.call(), _written("Lv %d" % c.level[1], px, UpgradeView.bright(1))] if c.level != null
		else [arrow.call(), RollMark.tag(c.to, small_px) if has_word(w) else RollMark.pips(c.to, clampf(w / 20.0, 6.0, 9.0))])
	top.name = "To"
	top.alignment = BoxContainer.ALIGNMENT_CENTER
	return _numbers(Kit.vbox(0, [top]), c.rows, w, px)

func _numbers(box: VBoxContainer, rows: Array, w: float, px: int) -> Control:
	for r in rows:   # an aura's "+18% → +19%" is "+18 → 19%" here: a small card has no room for more
		var h := Kit.hbox(4, [Kit.icon(r.icon, int(px * 1.05)), _written(r.was.trim_suffix("%"), px, Color(_ink, 0.7)), _written("→", px, _ink), _written(r.now.trim_prefix("+"), px, UpgradeView.bright(r.way))])
		h.name = "Change"
		var f: Font = Theme_.font("body_bold")
		var words := h.get_children().slice(1)
		var long: float = words.reduce(func(s, l): return s + f.get_string_size(l.text, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x, 0.0)
		var free := w - 26.0 - int(px * 1.05) - 12
		if long > free:   # large writing in a small window: set closer and narrower, never smaller
			h.add_theme_constant_override("separation", 1)
			free += 9
			var v: FontVariation = f.duplicate() if f is FontVariation else FontVariation.new()
			if not f is FontVariation: v.base_font = f
			v.variation_transform = Transform2D(Vector2(minf(1.0, free / long), 0), Vector2(0, 1), Vector2.ZERO)
			for k in 2:   # narrower letters can keep the room they had (_small_name()). No closer than this, or 13.6 loses its point
				if words.reduce(func(s, l): return s + v.get_string_size(l.text, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x, 0.0) <= free: break
				v.spacing_glyph = -k - 1
			for l in words: l.add_theme_font_override("font", v)
		var on := PanelContainer.new()   # on the tags' dark, so green and red show on any faction's colour
		on.add_theme_stylebox_override("panel", CardPaint.plate_box())
		on.add_child(h)
		var room := Control.new()   # it may run into the card's margins, as the badges do, and never makes the card wider
		room.custom_minimum_size.y = Theme_.font("body_bold").get_height(px)
		room.add_child(on)
		on.set_anchors_preset(Control.PRESET_CENTER)
		on.grow_horizontal = Control.GROW_DIRECTION_BOTH; on.grow_vertical = Control.GROW_DIRECTION_BOTH
		box.add_child(room)
	for n in [box] + box.find_children("*", "Control", true, false): n.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return box

func _written(text: String, px: int, col: Color) -> Label:
	var l := Kit.label(text, "InkBold")
	l.add_theme_font_size_override("font_size", px)
	l.add_theme_color_override("font_color", col)
	if def: CardPaint.shade(l)
	return l

# a unique building's card: a gold frame, with a crown on its corner (uniques.gd)
func _crown(v: Control, w: float, small: bool) -> void:
	_strip.color = Color.TRANSPARENT
	_strip.get_child(0).visible = false
	_face.add_theme_stylebox_override("panel", Uniques.face(6 if small else 12, 12))
	var c := Kit.icon(Uniques.crown(128), int(clampf(w * 0.26, 34, 60)))
	c.name = "Crown"
	c.position = Vector2(-0.24, -0.3) * c.custom_minimum_size
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(c)

# a relic's card (relic_frame.gd): an arched gilt shrine in place of the parchment, its name on a ribbon. A boon's and a ware's have their own (ware_frame.gd)
func _enshrine(frame: Script, id: String, v: VBoxContainer, nm: Label, count: Control, w: float) -> void:
	_ink = Color("#ffe9b8"); _ink_poor = Color("#ffa08c")
	var k := w / 240.0
	var edge := maxf(7.0, 11.0 * k)
	var room := StyleBoxEmpty.new()
	room.content_margin_left = edge; room.content_margin_right = edge
	room.content_margin_top = edge + w * frame.top(id); room.content_margin_bottom = edge + 3
	_face.add_theme_stylebox_override("panel", room)
	_face.clip_contents = false
	_strip.visible = false
	v.add_theme_constant_override("separation", int(6 * k) + 1)
	for l in v.find_children("*", "Label", true, false):
		if not l.has_theme_stylebox_override("normal"): l.add_theme_color_override("font_color", _ink)
	nm.add_theme_color_override("font_color", Color("#2c1606"))
	var back := TextureRect.new()
	back.name = "Shrine"
	var cloth := TextureRect.new()
	cloth.name = "Ribbon"
	for t in [back, cloth, _glow]:
		if t is TextureRect: t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		t.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	for c in [back, cloth]: add_child(c)
	move_child(back, 1); move_child(cloth, 2)
	var tag: String = frame.tag_of(id)
	if tag != "":
		var px := w * 0.2
		var b := Kit.icon(Icons.faction(tag, 96), int(px)) if tag in Kit.GD.FACTIONS else Kit.element(tag, int(px))
		b.name = "Crest"
		b.size = Vector2(px, px)
		b.position = Vector2((w - px) / 2, edge * 0.5 - px * 0.5)
		add_child(b)
	var fit := func():
		if size.x < 1 or _pic.size.y < 1: return
		var over: float = size.x * frame.OVER
		var to := func(c: Control) -> Rect2: return Rect2(_face.position + v.position + c.position, c.size)
		var eye: Rect2 = to.call(_pic); var plate: Rect2 = to.call(nm)
		back.position = -Vector2.ONE * over; back.size = size + Vector2.ONE * over * 2
		back.texture = frame.shrine(id, size, eye.get_center(), minf(eye.size.x, eye.size.y) * 0.56, plate.get_center().y, (to.call(count) as Rect2).get_center().y if count.get_child_count() == 0 else 0.0)
		_glow.texture = frame.glow(size, id)
		_glow.patch_margin_left = 0; _glow.patch_margin_right = 0; _glow.patch_margin_top = 0; _glow.patch_margin_bottom = 0
		_glow.offset_left = -over; _glow.offset_top = -over; _glow.offset_right = over; _glow.offset_bottom = over
		cloth.position = Vector2(-8 * k, plate.position.y - 4 * k); cloth.size = Vector2(size.x + 16 * k, plate.size.y + 13 * k)
		cloth.texture = frame.ribbon(cloth.size, k, id)
	v.sort_children.connect(func(): fit.call_deferred())

# the roll's word and the trait's side by side; the row may run into the card's margins, as the badges' does. With no room for both the
# trait is left to its badge
func _words(roll: Control, trait_: Control, px: int, w: float) -> Control:
	var long := 3.0   # by the font: the tags don't know their size before they are on the screen
	for t in [RollMark.word(RollMark.Run.rollRank(def.get("roll"))), TraitMark.word(TraitMark.of(def))]: long += Theme_.font("body_bold").get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x + px * 0.9 + 1
	var h := Kit.hbox(3, [roll, trait_])
	if long > w - 12:   # large writing in a small window: the tags close in on their words first
		long -= px * 0.9
		for p in [roll, trait_]:
			var box: StyleBoxFlat = p.get_theme_stylebox("panel")
			box.content_margin_left = px * 0.225; box.content_margin_right = px * 0.225
	if long > w - 12:
		h.remove_child(trait_); trait_.free()
		roll.get_theme_stylebox("panel").content_margin_left = px * 0.45; roll.get_theme_stylebox("panel").content_margin_right = px * 0.45
	var c := Control.new()
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE; h.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.add_child(h)
	h.set_anchors_preset(Control.PRESET_CENTER)
	h.grow_horizontal = Control.GROW_DIRECTION_BOTH; h.grow_vertical = Control.GROW_DIRECTION_BOTH
	var tall := func(): c.custom_minimum_size.y = h.get_combined_minimum_size().y
	h.minimum_size_changed.connect(tall)
	return c

func set_foot(text: String, poor := false) -> void:
	_foot.text = text
	if def == null: _foot.visible = text != ""
	_foot.add_theme_color_override("font_color", _ink_poor if poor else _ink)
	if def:
		if poor: _foot.add_theme_stylebox_override("normal", CardPaint.plate_box())
		else: _foot.remove_theme_stylebox_override("normal")
		_foot.size_flags_horizontal = Control.SIZE_SHRINK_CENTER if poor else Control.SIZE_FILL

func set_stamp(text: String) -> void:
	_stamp.text = text
	_stamp.visible = text != ""
	for c in [_face, get_node_or_null("Shrine"), get_node_or_null("Ribbon"), get_node_or_null("Crest")]:
		if c: c.modulate = Color(0.65, 0.62, 0.6) if text != "" else Color.WHITE

# a card already chosen (on the loadout): a gold check in the corner
func set_added(on: bool) -> void:
	var ex := get_node_or_null("Added")
	if ex: ex.queue_free()
	if not on: return
	var c := Kit.icon(Icons.from_svg("added", "<svg viewBox=\"0 0 32 32\"><circle cx=\"16\" cy=\"16\" r=\"14\" fill=\"#3d8a46\" stroke=\"#f0e6d0\" stroke-width=\"2\"/><path d=\"M9 16.5l5 5 9-11\" fill=\"none\" stroke=\"#fff\" stroke-width=\"3.2\" stroke-linecap=\"round\" stroke-linejoin=\"round\"/></svg>", 96), 44)
	c.name = "Added"
	c.position = Vector2(custom_minimum_size.x - 27, -14)   # clear of the shape
	add_child(c)

func set_selected(v: bool) -> void:
	selected = v
	if _glow: _glow.visible = v
