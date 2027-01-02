# A building's card is painted so that its faction and its element show at a glance (docs/cards.md "Painted cards"; Evan, 2027-01-02: "better
# indicate faction at a glance", "Maybe also indicate the element", then "Painted cards"): the card itself in the faction's colour with its crest large
# on it, and the building's picture on a ground in the element's colour with its glyph. The frame round the picture stays the roll's, the top
# edge the rarity's.
#   CardPaint.body(panel, def)       a card's panel, and the crest under what it holds
#   CardPaint.ground(pic, element)   behind a picture; Aether's is its night sky
#   CardPaint.hand(button)           both on a card of the battle's hand: then show(faction, element) and place() on what it returns
extends Control

const Pal := preload("res://godot/ui/theme/palette.gd")
const Icons := preload("res://godot/ui/core/icons.gd")
const AetherSky := preload("res://godot/ui/core/aether_sky.gd")

const INK := Color("#fff8e6")        # what is written on a painted card
const INK_POOR := Color("#ff9a86")   # a price you can't pay, a number that falls: on a dark plate, or the Demons' red would swallow it
const READS := 4.0   # to 1, WCAG's measure: 3 is the least for large or bold writing, 4.5 for small
const PLATE := Color(0.09, 0.06, 0.05, 0.85)   # the dark of the tags (roll_mark.gd)
# an element as a ground: its colour (palette.gd ECOL) deep enough to read as a place, and the light in its middle and its glyph's
const GROUND := {"Fire": ["#d9541e", "#ffb65c"], "Frost": ["#58aede", "#eefaff"], "Storm": ["#9a83e6", "#fff6b8"], "Earth": ["#a07a44", "#f0d9a6"],
	"Shadow": ["#35235f", "#b79cf0"], "Light": ["#eccb52", "#fffbe2"]}
# the card's own parchment takes the colour, its brass edge stays
const TINT := "shader_type canvas_item;
uniform vec4 to : source_color = vec4(1.0);
void fragment() {
	vec4 c = texture(TEXTURE, UV);
	float l = dot(c.rgb, vec3(0.3, 0.55, 0.15));
	COLOR = vec4(mix(c.rgb, to.rgb * (0.25 + l * 0.9), smoothstep(0.5, 0.66, l)), c.a);
}"
static var _tints := {}   # faction -> its material, shared by all its cards
static var _deep := {}
static var _light := {}

var paint := Callable()
func _draw() -> void:
	if paint.is_valid(): paint.call(self)

static func _layer(under: Control, f: Callable) -> Control:
	var c = load("res://godot/ui/core/card_paint.gd").new()
	c.paint = f
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	under.add_child(c)
	c.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	c.resized.connect(c.queue_redraw)
	return c

# the faction's colour, as dark as the light writing on it needs, which has a dark edge too
static func deep(f: String) -> Color:
	if not _deep.has(f):
		var c: Color = Pal.FCOL.get(f, Color.GRAY)
		while contrast(INK, c) < READS: c = c.darkened(0.03)
		_deep[f] = c
	return _deep[f]

static func contrast(a: Color, b: Color) -> float:
	var lum := func(c: Color) -> float:
		var l := c.srgb_to_linear()
		return 0.2126 * l.r + 0.7152 * l.g + 0.0722 * l.b + 0.05
	var x: float = lum.call(a); var y: float = lum.call(b)
	return maxf(x, y) / minf(x, y)

static func _glyph(c: Control, name: String, at: Rect2, col: Color, w := 2.0) -> void:
	c.draw_texture_rect(Icons.glyph(name, Color.WHITE, 128, w), at, false, col)

# ---------- a card of a shelf (tile.gd) ----------
static func body(face: PanelContainer, def: Dictionary) -> void:
	var f: String = def.faction
	if def.get("unique", false):   # its own flat card keeps its gold frame (uniques.gd)
		var s: StyleBoxFlat = face.get_theme_stylebox("panel").duplicate()
		s.bg_color = deep(f).darkened(0.25)
		face.add_theme_stylebox_override("panel", s)
	else:
		if not _tints.has(f):
			var m := ShaderMaterial.new(); m.shader = Shader.new(); m.shader.code = TINT
			m.set_shader_parameter("to", deep(f))
			_tints[f] = m
		face.material = _tints[f]
	var crest := _layer(face, func(c: Control):
		var top: float = c.size.x * 0.58   # under the picture
		var g := minf(c.size.x, c.size.y - top)
		_glyph(c, f, Rect2((c.size.x - g) / 2, top + (c.size.y - top - g) / 2, g, g), Color(1, 1, 1, 0.24)))
	crest.name = "Crest"
	face.move_child(crest, 0)

# light writing, with a dark edge under it, on all that has no colour or plate of its own
static func ink(under: Control) -> void:
	for l in under.find_children("*", "Label", true, false):
		if l.has_theme_stylebox_override("normal"): continue
		if l.has_theme_color_override("font_color"):
			if not str(l.name).begins_with("Brings"): continue   # a trait's word, on its own dark
			plate(l)   # a count that falls (kit.gd brought)
		else: l.add_theme_color_override("font_color", INK)
		shade(l)

static func shade(l: Label) -> void:
	l.add_theme_color_override("font_shadow_color", Color(0.08, 0.04, 0.02, 0.8))
	l.add_theme_constant_override("shadow_offset_x", 1); l.add_theme_constant_override("shadow_offset_y", 1)
	l.add_theme_constant_override("shadow_outline_size", 2)

static func plate(l: Label) -> void:
	l.add_theme_color_override("font_color", INK_POOR)
	l.add_theme_stylebox_override("normal", plate_box())

static func plate_box() -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = PLATE
	s.set_corner_radius_all(5)
	s.content_margin_left = 5; s.content_margin_right = 5
	return s

# ---------- the element ----------
static func ground(pic: Control, e: String, o := {}) -> Control:
	if not GROUND.has(e): return AetherSky.behind(pic, o)
	var r := float(o.get("radius", 8.0))
	var c := _layer(pic, func(c: Control): _ground(c, Rect2(Vector2.ZERO, c.size), e, r))
	c.name = "Ground"
	c.show_behind_parent = true
	return c

static func _ground(c: Control, at: Rect2, e: String, r: float) -> void:
	var s := StyleBoxFlat.new()
	s.bg_color = Color(GROUND[e][0]); s.set_corner_radius_all(int(r))
	s.draw(c.get_canvas_item(), at)
	c.draw_texture_rect(_lit(e), at, false)
	var g := minf(at.size.y * 0.5, at.size.x * 0.4)
	for p in [Vector2(0.15, 0.66), Vector2(0.85, 0.72)]:   # beside the building, clear of the shape and the role in the upper corners
		_glyph(c, e, Rect2(at.position + at.size * p - Vector2.ONE * g / 2, Vector2.ONE * g), Color(Color(GROUND[e][1]), 0.5))

static func _lit(e: String) -> Texture2D:
	if not _light.has(e):
		var t := GradientTexture2D.new()
		t.width = 64; t.height = 64
		t.fill = GradientTexture2D.FILL_RADIAL; t.fill_from = Vector2(0.5, 0.5); t.fill_to = Vector2(0.5, 0.02)
		t.gradient = Gradient.new()
		t.gradient.set_color(0, Color(Color(GROUND[e][1]), 0.55)); t.gradient.set_color(1, Color(Color(GROUND[e][1]), 0.0))
		_light[e] = t
	return _light[e]

# ---------- a card of the battle's hand (battle_hud.gd, build_box.gd) ----------
var _f := ""
var _e := ""
var _in := 6.0          # the button's own edge
var _name_at := 0.0     # where its name begins: the ground ends there
var _sky: Control = null

static func hand(b: Button) -> Control:
	var c := _layer(b, Callable())
	c.name = "Paint"
	c.paint = c._hand
	c.resized.connect(c._seat_sky)
	b.move_child(c, 0)
	return c

func show_tags(f: String, e: String) -> void:
	_f = f; _e = e
	if _sky: _sky.free(); _sky = null
	queue_redraw()

func place(edge: float, name_at: float) -> void:
	_in = edge; _name_at = name_at
	if not GROUND.has(_e) and _sky == null:
		_sky = AetherSky.behind(self, {"radius": 4, "zoom": 0.6})
		_sky.show_behind_parent = false
		_sky.set_anchors_preset(Control.PRESET_TOP_LEFT)
	_seat_sky()
	queue_redraw()

func _seat_sky() -> void:
	if _sky == null: return
	var r := _sky_rect()
	_sky.position = r.position; _sky.size = r.size

# the element's ground, with the faction's colour round it
func _sky_rect() -> Rect2:
	var m := _in * 1.9
	return Rect2(m, m, size.x - m * 2, maxf(8.0, _name_at - m))

func _hand(c: Control) -> void:
	if _name_at <= 0: return
	var s := StyleBoxFlat.new()
	s.bg_color = deep(_f).darkened(0.1); s.set_corner_radius_all(4)
	s.draw(c.get_canvas_item(), Rect2(Vector2.ONE * _in, size - Vector2.ONE * _in * 2))
	if GROUND.has(_e): _ground(c, _sky_rect(), _e, 4.0)
