# How a commander (RUN.COMMANDERS) looks, the same everywhere: the portrait, a plan of the base, and what he or she changes.
# The portraits are godot/ui/commanders/<id>.webp (512 by 640, a bust on nothing); without one, a crest in the commander's colour.
extends RefCounted

const GD := preload("res://godot/sim/game_data.gd")
const Pal := preload("res://godot/ui/theme/palette.gd")
const Icons := preload("res://godot/ui/core/icons.gd")
const Kit := preload("res://godot/ui/core/kit.gd")
const Theme_ := preload("res://godot/ui/theme/ui_theme.gd")
const ART := "res://godot/ui/commanders/%s.webp"
const HEAD := Rect2(76, 20, 360, 360)      # the face in a portrait, for small ones
const CARD := Vector2(512, 446)            # what of a portrait a card on the commander screen shows: from the top, as wide as it is, to under the chin

# the pick that is nobody yet (Run.RANDOM), with what a commander has that shows
const RANDOM := {"id": "random", "name": "Random", "text": "You get a random commander when the run starts."}
static func of(id) -> Dictionary: return RANDOM if str(id) == RANDOM.id else GD.commander(id)
static func is_random(c: Dictionary) -> bool: return c.id == RANDOM.id

static func building(c: Dictionary) -> Dictionary:
	return GD.DEF[c.building]

# the colour of the people they lead
static func colour(c: Dictionary) -> Color:
	return Color("#6f6a80") if is_random(c) else Pal.FCOL[building(c).faction]

# "Magra" for Magra Thousand-Tents, but Ser Odrane whole
static func short(c: Dictionary) -> String:
	return c.name if c.name.begins_with("Ser ") else c.name.get_slice(" ", 0)

static func has_art(id: String) -> bool:
	return ResourceLoader.exists(ART % id)

static func bust(c: Dictionary, face := false) -> Texture2D:
	if not has_art(c.id): return crest(c)
	var t := _art(c.id)
	if not face: return t
	var a := AtlasTexture.new()
	a.atlas = t
	a.region = HEAD
	return a

# with mipmaps, whatever the picture was imported with: it shows from 32 pixels wide to 500
static var _arts := {}
static func _art(id: String) -> Texture2D:
	if _arts.has(id): return _arts[id]
	var t: Texture2D = load(ART % id)
	var img := t.get_image()
	if img != null and not img.has_mipmaps():
		if img.is_compressed(): img.decompress()
		img.generate_mipmaps()
		t = ImageTexture.create_from_image(img)
	_arts[id] = t
	return t

static func crest(c: Dictionary, px := 320) -> Texture2D:
	if is_random(c): return die(px)
	var col := colour(c)
	var svg := "<svg viewBox=\"0 0 64 64\"><defs><linearGradient id=\"g\" x1=\"0\" y1=\"0\" x2=\"0\" y2=\"1\"><stop offset=\"0\" stop-color=\"#%s\"/><stop offset=\"1\" stop-color=\"#%s\"/></linearGradient></defs>" % [col.lightened(0.2).to_html(false), col.darkened(0.45).to_html(false)]
	svg += "<path d=\"M32 5c7 4 14 5.500 21 5.500v19c0 14-9 23-21 29.500C20 52.500 11 43.500 11 29.500v-19C18 10.500 25 9 32 5z\" fill=\"#1a0e04\" stroke=\"#1a0e04\" stroke-width=\"5\" stroke-linejoin=\"round\"/>"
	svg += "<path d=\"M32 5c7 4 14 5.500 21 5.500v19c0 14-9 23-21 29.500C20 52.500 11 43.500 11 29.500v-19C18 10.500 25 9 32 5z\" fill=\"url(#g)\" stroke=\"#e3b24f\" stroke-width=\"3\" stroke-linejoin=\"round\"/>"
	svg += "<g transform=\"translate(17 15) scale(1.250)\" fill=\"none\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><path d=\"%s\" stroke=\"#1a0e04\" stroke-opacity=\".5\" stroke-width=\"3.400\"/><path d=\"%s\" stroke=\"#fff0c8\" stroke-width=\"2\"/></g></svg>" % [Icons.GLY[building(c).faction], Icons.GLY[building(c).faction]]
	return Icons.from_svg("crest/" + c.id, svg, px)

# the picture of Random: a die of bone with a gold edge
static func die(px := 320) -> Texture2D:
	var svg := "<svg viewBox=\"0 0 64 64\"><g stroke-linejoin=\"round\"><path d=\"M32 6L55 18.500V45L32 58.500 9 45V18.500z\" fill=\"#1a0e04\" stroke=\"#1a0e04\" stroke-width=\"6\"/>"
	for f in [["M32 6L55 18.500 32 31.500 9 18.500z", "#fff3d2"], ["M9 18.500L32 31.500V58.500L9 45z", "#e2c48a"], ["M55 18.500L32 31.500V58.500L55 45z", "#b98f4e"]]:
		svg += "<path d=\"%s\" fill=\"%s\" stroke=\"#1a0e04\" stroke-width=\"2\"/>" % f
	svg += "<ellipse cx=\"32\" cy=\"18.700\" rx=\"5.600\" ry=\"3.300\" fill=\"#a3262a\"/>"
	for p in [[15.0, 29.0], [26.0, 48.0], [20.5, 38.5]]: svg += "<ellipse cx=\"%.1f\" cy=\"%.1f\" rx=\"2.700\" ry=\"3.700\" transform=\"rotate(-14 %.1f %.1f)\" fill=\"#2a1806\"/>" % [p[0], p[1], p[0], p[1]]
	for p in [[38.0, 34.5], [49.0, 28.5], [38.0, 48.5], [49.0, 42.5]]: svg += "<ellipse cx=\"%.1f\" cy=\"%.1f\" rx=\"2.700\" ry=\"3.700\" transform=\"rotate(14 %.1f %.1f)\" fill=\"#2a1806\"/>" % [p[0], p[1], p[0], p[1]]
	return Icons.from_svg("random", svg + "</g></svg>", px)

# the portrait in its gold frame: the head and shoulders for a card, or face: close up, for small ones
static func portrait(c: Dictionary, px: Vector2, face := false) -> Control:
	var p := Control.new()
	p.custom_minimum_size = px
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	p.name = "Portrait"
	var inner := Control.new()
	inner.clip_contents = true
	inner.mouse_filter = Control.MOUSE_FILTER_IGNORE
	p.add_child(Kit.full(inner))
	var rim := clampf(px.x / 26.0, 3.0, 10.0)
	inner.offset_left = rim; inner.offset_top = rim; inner.offset_right = -rim; inner.offset_bottom = -rim
	inner.add_child(_picture(_glow(colour(c)), TextureRect.STRETCH_SCALE))
	var art := has_art(c.id)
	if not face and not is_random(c):   # the people's mark, large and faint on the wall behind
		var m := _picture(Icons.glyph(building(c).faction, colour(c).lightened(0.35), 256, 1.4), TextureRect.STRETCH_KEEP_ASPECT_CENTERED)
		m.modulate.a = 0.22 if art else 0.0
		m.offset_bottom = -px.y * 0.25
		inner.add_child(m)
	var b := _picture(bust(c, face), TextureRect.STRETCH_KEEP_ASPECT_COVERED if art else TextureRect.STRETCH_KEEP_ASPECT_CENTERED)
	b.name = "Bust"
	if not art and face:
		var k0 := px.x * 0.1
		b.offset_left = k0; b.offset_top = k0; b.offset_right = -k0; b.offset_bottom = -k0
	inner.add_child(b)
	if not face:   # as large as shows CARD's height, or as fills the width: never stretched, and never cut at the top
		var lay := func():
			var k := maxf(inner.size.x / CARD.x, inner.size.y / CARD.y)
			b.set_anchors_preset(Control.PRESET_TOP_LEFT)
			b.size = Vector2(512, 640) * k if art else inner.size * Vector2(1, 0.76)
			b.position = Vector2((inner.size.x - b.size.x) / 2.0, 0.0 if art else inner.size.y * 0.03)
		inner.resized.connect(lay)
	var f := NinePatchRect.new()
	f.texture = Theme_.tex("portrait.png")
	f.draw_center = false
	var k := 20
	f.patch_margin_left = k; f.patch_margin_right = k; f.patch_margin_top = k; f.patch_margin_bottom = k
	f.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if px.x < 120:   # a nine-patch can't get thinner than its texture, so a small one is drawn small
		f.queue_free()
		var s := Panel.new()
		var sb := StyleBoxFlat.new()
		sb.draw_center = false
		sb.border_color = Color("#d9a441"); sb.set_border_width_all(3); sb.set_corner_radius_all(7)
		sb.shadow_color = Color(0, 0, 0, 0.5); sb.shadow_size = 3
		s.add_theme_stylebox_override("panel", sb)
		s.mouse_filter = Control.MOUSE_FILTER_IGNORE
		p.add_child(Kit.full(s))
	else:
		p.add_child(Kit.full(f))
	return p

static func _picture(t: Texture2D, how: int) -> TextureRect:
	var r := TextureRect.new()
	r.texture = t
	r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	r.stretch_mode = how
	r.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	Kit.full(r)
	return r

static func _glow(col: Color) -> GradientTexture2D:
	var g := Gradient.new()
	g.set_color(0, col.lerp(Color("#f0d8a0"), 0.3).darkened(0.15))
	g.set_color(1, Color("#120d12"))
	g.add_point(0.5, col.darkened(0.45))
	var t := GradientTexture2D.new()
	t.gradient = g
	t.fill = GradientTexture2D.FILL_RADIAL
	t.fill_from = Vector2(0.5, 0.36); t.fill_to = Vector2(1.12, 1.0)
	t.width = 128; t.height = 160
	return t

# ---------- what they change, in the data's own words: [icon, text] ----------
# team: a co-op run, whose shared tower is the usual one
static func lines(c: Dictionary, team := false) -> Array:
	return [["banner", c.text]] + ([] if team else [["tower", c.towerText]])

# the close-up as a small picture with the name as its tooltip, for rows and lists
static func face(c: Dictionary, px: int) -> Control:
	var p := portrait(c, Vector2(px, px), true)
	p.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	p.tooltip_text = c.name
	p.mouse_filter = Control.MOUSE_FILTER_PASS
	return p

# a parchment slip with all of it, for a portrait somewhere on a screen
static func slip(c: Dictionary, team := false, w := 460) -> PanelContainer:
	var v := Kit.vbox(8, [Kit.label(c.name, "InkHeading", true)])
	for ln in lines(c, team):
		var h := row(ln)
		h.get_child(1).custom_minimum_size.x = w - 52
		h.get_child(1).size.x = w - 52
		v.add_child(h)
	v.custom_minimum_size.x = w
	var p := Kit.panel("Parchment", v)
	p.name = "CommanderTip"
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	p.z_index = 20
	# a label only knows its height once it is as wide as it will be: until then the slip is too tall
	p.modulate.a = 0.0
	p.ready.connect(func():
		await p.get_tree().process_frame
		if not is_instance_valid(p): return   # the pointer has moved on
		p.reset_size()
		p.modulate.a = 1.0)
	return p

# all a player needs to pick one, for the co-op room: what they change, their base and the building they start with. pic: that building's picture
static func whole(c: Dictionary, pic: Texture2D, w := 500) -> PanelContainer:
	var v := Kit.vbox(12, [Kit.label(c.name, "InkHeading", true)])
	if is_random(c): v.add_child(Kit.label(c.text, "Ink", true))
	else:
		for ln in lines(c, true): v.add_child(row(ln))
		var base := Kit.label(c.baseText, "Ink", true)
		base.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		base.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		v.add_child(Kit.hbox(18, [Plan.new().setup(c, 112), base]))
		v.add_child(starter(building(c), pic, 112))
	v.custom_minimum_size.x = w
	return Kit.panel("Parchment", v)

# the building they start with, in a box: picture, name, faction, element, role and shape, and what it does
static func starter(d: Dictionary, pic: Texture2D, px := 150) -> PanelContainer:
	var tv := Kit.vbox(8)
	tv.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	tv.alignment = BoxContainer.ALIGNMENT_CENTER
	tv.add_child(Kit.label("Starts with", "InkSmall"))
	tv.add_child(Kit.label(d.name, "InkHeading", true))
	var marks := Kit.badges(d, 34, true)
	if Kit.Sim.sings(d):   # the Singing Spire is of whatever element the tower is
		var el: TextureRect = marks.get_node("Element")
		el.texture = Icons.elements_ring(96)
		el.custom_minimum_size = Vector2(44, 44)
	tv.add_child(marks)
	var ic := Kit.icon(pic, px)
	ic.custom_minimum_size = Vector2(px + 20, px - 2)
	var box := PanelContainer.new()
	box.add_theme_stylebox_override("panel", Kit.path_box())
	box.add_child(Kit.vbox(8, [Kit.hbox(14, [ic, tv]), Kit.rich(Kit.CT.ability_bb(d), "InkRich")]))
	return box

# that building's whole sheet, as its card on hover and in the window it opens
static func sheet(d: Dictionary, pic: Texture2D) -> Control:
	return Kit.sheet(d, {"picture": pic, "gold": true})
static func sheet_card(d: Dictionary, pic: Texture2D, w := 600) -> PanelContainer:
	var v := sheet(d, pic)
	v.custom_minimum_size.x = w
	return Kit.panel("Parchment", v)

static func row(ln: Array, px := 38) -> HBoxContainer:
	var ic := Kit.icon(Icons.brass(ln[0], px * 2), px)
	ic.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var l := Kit.label(ln[1], "Ink", true)
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	l.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	return Kit.hbox(14, [ic, l])

# ---------- the base from above, back row first: gold tiles are its own; paler ones open in later rounds, for a base that grows ----------
class Plan extends Control:
	var first: Array
	var later: Array
	var cell := 20.0
	func setup(c: Dictionary, px: float) -> Control:
		var g := GD.base_of(c)
		first = g[0]; later = g[1] if int(c.per) else []
		cell = px / float(GD.CFG.gridW)
		custom_minimum_size = Vector2(px, cell * float(GD.CFG.gridH))
		name = "BasePlan"
		tooltip_text = "Your base." if later.is_empty() else "Your base. Gold tiles are unlocked from the start, pale ones later."
		return self
	func _draw() -> void:
		var r := func(c: Vector2i, grow: float) -> Rect2: return Rect2(Vector2(c) * cell, Vector2(cell, cell)).grow(grow)
		for y in int(GD.CFG.gridH):
			for x in int(GD.CFG.gridW):
				draw_rect(r.call(Vector2i(x, y), -1.5), Color(0.23, 0.14, 0.05, 0.1))
		for i in later.size():
			var k := 1.0 - float(i) / later.size()
			draw_rect(r.call(later[i], -1.5), Color(0.55, 0.36, 0.13, 0.16 + 0.54 * k))
		for c in first: draw_rect(r.call(c, 1.0), Color("#2a1806"))
		for c in first:
			draw_rect(r.call(c, -1.5), Color("#dcab4d"))
			draw_rect(Rect2(Vector2(c) * cell + Vector2(1.5, 1.5), Vector2(cell - 3, 2)), Color("#fff0c0"))
