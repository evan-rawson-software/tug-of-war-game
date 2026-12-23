# One building in the inventory (bag_view.gd): its real shape as painted tiles in its faction's colour, rimmed in its
# rarity's metal and lined inside that in its roll's colour (roll_mark.gd, its pips at the top left), with the building
# standing on it, its element in a corner and its level when it has one.
# Over an Aether building's tiles drift clouds of night sky with stars, and a thin sea-green light runs round them (aether_sky.gd);
# its faction's colour still shows. Turning it turns the tiles; the building stays upright. It takes no input: bag_view.gd finds pieces by their tiles.
extends Control

const Kit := preload("res://godot/ui/core/kit.gd")
const Pal := preload("res://godot/ui/theme/palette.gd")
const Icons := preload("res://godot/ui/core/icons.gd")
const Theme_ := preload("res://godot/ui/theme/ui_theme.gd")
const Bag := preload("res://godot/run/bag.gd")
const RollMark := preload("res://godot/ui/core/roll_mark.gd")
const AetherSky := preload("res://godot/ui/core/aether_sky.gd")

const GRAIN := "shader_type canvas_item;
uniform sampler2D grain : repeat_enable, filter_linear_mipmap;
uniform vec2 reach;
uniform float lift = 0.0;
uniform float aether = 0.0;
uniform float flow = 1.0;
uniform vec2 span = vec2(1.0);
uniform vec2 stand = vec2(0.5);
" + AetherSky.NIGHT + "
void fragment() {
	vec4 c = texture(TEXTURE, UV);
	float g = texture(grain, abs(fract(UV * reach * 0.5) * 2.0 - 1.0)).r;
	c.rgb *= mix(1.0, 0.62 + g * 0.76, 0.8);
	c.rgb += lift * vec3(0.16, 0.13, 0.07);
	COLOR = c * COLOR;
	if (aether > 0.0) {
		// clouds of night sky drift over the faction's colour, thickest where the building stands; the stars show on both
		vec2 q = UV * span * 52.0;
		float t = TIME * flow;
		float cloud = noise(q * 0.034 + vec2(t * 0.02, 0.0)) * 0.72 + noise(q * 0.09 + 9.0) * 0.28;
		float m = smoothstep(0.36, 0.78, cloud + 0.14 * smoothstep(1.2, 0.2, length(UV * span - stand)));
		vec3 sky = mix(vec3(0.09, 0.07, 0.30), vec3(0.05, 0.31, 0.42), smoothstep(0.3, 0.95, cloud));
		COLOR.rgb = mix(COLOR.rgb, sky, m * 0.85);
		COLOR.rgb = mix(COLOR.rgb, vec3(0.88, 1.0, 0.96), min(starlight(q, t) * (0.7 + 0.6 * m), 1.0));
	}
}"
static var _shader: Shader

var def: Dictionary
var cell := 92.0
var turn := 0
var tiles: Array = []        # the shape as it is turned now, from (0, 0)
var _face: TextureRect
var _pic: TextureRect
var _el: TextureRect
var _roll: Control           # how good its stat roll is
var _chip: Control
var _mat: ShaderMaterial
var _tag: Control      # what it sells for
var _moon: Control     # while it sits out the next battle

func setup(d: Dictionary, px: float, r := 0, level := 1) -> Control:
	def = d
	cell = px
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	if _shader == null:
		_shader = Shader.new(); _shader.code = GRAIN
	_mat = ShaderMaterial.new(); _mat.shader = _shader
	_mat.set_shader_parameter("grain", Theme_.tex("bag_grain.png"))
	_mat.set_shader_parameter("aether", 1.0 if _aether() else 0.0)
	_face = Kit.icon(null, 0); _face.stretch_mode = TextureRect.STRETCH_SCALE; _face.material = _mat
	add_child(_face)
	_roll = RollMark.new()
	add_child(_roll)
	_pic = Kit.icon(null, 0)
	var pics: Node = (Engine.get_main_loop() as SceneTree).root.get_node_or_null("Main/Pictures")
	if pics: _pic.texture = pics.picture(def)
	add_child(_pic)
	_el = Kit.icon(Icons.element(def.element, 96), 0)
	_el.z_index = 1        # over a neighbour that stands in front
	add_child(_el)
	if level > 1:
		var l := Kit.label("Lv %d" % level, "Glyph")
		l.add_theme_color_override("font_color", Pal.GOLD_LIGHT)
		l.add_theme_font_size_override("font_size", Theme_.least(maxi(12, int(px * 0.2)), "display"))
		l.add_theme_constant_override("outline_size", 6)
		_chip = l
		l.z_index = 1
		add_child(l)
	set_turn(r)
	return self

func _aether() -> bool: return def.element == Kit.GD.AETHER

func _ready() -> void:
	if _aether(): AetherSky.drift(_face)

func _draw() -> void:
	if not _aether(): return
	for ring in rings(tiles, cell, 0.0, cell * 0.1):
		for w in [[0.15, 0.16], [0.1, 0.25], [0.055, 0.8]]: draw_polyline(ring, Color(Pal.ECOL.Aether, w[1]), cell * w[0], true)

func on_element(global_at: Vector2) -> bool:
	return _el.get_global_rect().has_point(global_at)

# what it sells for, on its bottom edge; 0 takes it off
func set_tag(n: int) -> void:
	if _tag: _tag.queue_free(); _tag = null
	if n > 0:
		var l := Kit.label("%d" % n, "Glyph")
		l.add_theme_color_override("font_color", Pal.GOLD_LIGHT)
		l.add_theme_constant_override("outline_size", 6)
		_tag = Control.new()
		_tag.add_child(l); _tag.add_child(Kit.icon(Icons.run_icon("crown", 64), 0))
		_tag.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_tag.z_index = 1
		add_child(_tag)
	_lay()

# it sits out the next battle (difficulty tier Weary Champions): dimmed, with the tier's moon on it
func rest(on: bool) -> void:
	if on == (_moon != null): return
	_pic.modulate = Color(0.5, 0.52, 0.68) if on else Color.WHITE
	if on:
		_moon = Kit.icon(Icons.tier("weary", 96), 0)
		_moon.z_index = 1
		_moon.name = "Resting"
		add_child(_moon)
		_lay()
	else:
		_moon.queue_free(); _moon = null

func set_turn(r: int) -> void:
	turn = posmod(r, 4)
	tiles = Bag.turned(Bag.shape(def), turn)
	_lay()

func set_cell(px: float) -> void:
	if is_equal_approx(px, cell): return
	cell = px
	_lay()

func lift(on: bool) -> void:
	_mat.set_shader_parameter("lift", 1.0 if on else 0.0)

func span() -> Vector2i:
	var hi := Vector2i.ZERO
	for c in tiles: hi = Vector2i(maxi(hi.x, c.x), maxi(hi.y, c.y))
	return hi + Vector2i.ONE

func _lay() -> void:
	var sp := span()
	custom_minimum_size = Vector2(sp) * cell
	size = custom_minimum_size
	_face.texture = _tiles_tex(sp)
	_face.position = Vector2.ZERO
	_face.size = size
	_mat.set_shader_parameter("reach", Vector2(sp) * 0.42)
	var spot := _stand()
	_mat.set_shader_parameter("span", Vector2(sp)); _mat.set_shader_parameter("stand", spot)
	queue_redraw()
	var w := cell * (1.0 if tiles.size() == 1 else (1.35 if tiles.size() <= 3 else 1.75))
	_pic.size = Vector2(w, w * 224.0 / 256.0)
	# its foot rests on the tiles it stands on
	_pic.position = spot * cell - Vector2(_pic.size.x / 2, _pic.size.y * 0.56)
	var low: Vector2i = tiles.back()     # the last tile of the bottom row
	for c in tiles: if c.y == low.y and c.x < low.x: low = c
	var e := maxf(16.0, cell * 0.27)
	_el.size = Vector2(e, e)
	_el.position = Vector2(low.x * cell + cell * 0.07, (low.y + 1) * cell - e - cell * 0.09)
	var up: Vector2i = tiles[0]          # the first tile of the top row
	for c in tiles: if c.y == up.y and c.x < up.x: up = c
	var rim := maxf(2.0, cell * 0.04)
	_roll.setup(def.get("roll"), {"pip": cell * 0.068, "line": rim, "pips_top": true, "pips_in": Rect2(Vector2(up) * cell + Vector2(0, cell * 0.1), Vector2(cell, cell)),
		"loops": rings(tiles, cell, cell * 0.135, cell * 0.075)})
	_roll.queue_redraw()
	if _tag:
		var px := Theme_.least(maxi(16, int(cell * 0.21)))
		var l: Label = _tag.get_child(0)
		var coin: Control = _tag.get_child(1)
		l.add_theme_font_size_override("font_size", px)
		var text := l.get_theme_font("font").get_string_size(l.text, HORIZONTAL_ALIGNMENT_LEFT, -1, px)
		l.size = text
		coin.size = Vector2(px, px)
		coin.position = Vector2(text.x - 2, (text.y - px) / 2)
		var far := low
		for c in tiles: if c.y == low.y and c.x > far.x: far = c
		var m := Vector2(text.x - 2 + px, text.y)
		_tag.size = m
		_tag.position = Vector2((far.x + 1) * cell - m.x - cell * 0.09, (low.y + 1) * cell - m.y - cell * 0.05)
	if _moon:
		_moon.size = Vector2(cell, cell) * 0.5
		_moon.position = Vector2(cell, cell) * 0.25 + Vector2(tiles[0]) * cell
	if _chip:
		var top: Vector2i = tiles[0]
		for c in tiles: if c.y == top.y and c.x > top.x: top = c
		# under the pips when both are on the same tile
		_chip.position = Vector2((top.x + 1) * cell - _chip.get_minimum_size().x - cell * 0.2, top.y * cell + cell * (0.27 if top == up else 0.16))

# where the building stands, in tiles: the middle of the fullest 2 by 2 of the shape, else of its middle tile
func _stand() -> Vector2:
	var mid := Vector2.ZERO
	for c in tiles: mid += Vector2(c) + Vector2(0.5, 0.5)
	mid /= tiles.size()
	var best := Vector2.ZERO
	var bv := -1.0
	var sp := span()
	for y in sp.y:
		for x in sp.x:
			var n := 0
			var at := Vector2.ZERO
			for o in [Vector2i(0, 0), Vector2i(1, 0), Vector2i(0, 1), Vector2i(1, 1)]:
				if Vector2i(x, y) + o in tiles:
					n += 1; at += Vector2(Vector2i(x, y) + o) + Vector2(0.5, 0.5)
			if n == 0: continue
			at /= n
			var v := n * 10.0 - at.distance_to(mid)
			if v > bv:
				bv = v; best = at
	return best

func _tiles_tex(sp: Vector2i) -> Texture2D:
	var f: Color = Pal.FCOL.get(def.faction, Color.GRAY)
	var m: Color = Pal.RCOL.get(def.rarity, Pal.GOLD)
	var h := func(c: Color) -> String: return "#" + c.to_html(false)
	var svg := "<svg viewBox=\"0 0 %d %d\"><defs><linearGradient id=\"f\" x1=\"0\" y1=\"0\" x2=\"0\" y2=\"1\"><stop offset=\"0\" stop-color=\"%s\"/><stop offset=\"1\" stop-color=\"%s\"/></linearGradient></defs>" % [
		sp.x * 40, sp.y * 40, h.call(f.lightened(0.16)), h.call(f.darkened(0.2))]
	svg += "<path fill-rule=\"evenodd\" d=\"%s\" fill=\"#160d07\"/>" % outline(tiles, 40, 1.0, 6)
	svg += "<path fill-rule=\"evenodd\" d=\"%s\" fill=\"%s\"/>" % [outline(tiles, 40, 2.2, 5), h.call(m)]
	svg += "<path fill-rule=\"evenodd\" d=\"%s\" fill=\"%s\"/>" % [outline(tiles, 40, 3.6, 4), h.call(m.darkened(0.55))]
	svg += "<path fill-rule=\"evenodd\" d=\"%s\" fill=\"url(#f)\"/>" % outline(tiles, 40, 4.6, 3.4)
	for c in tiles:
		var x: int = c.x * 40
		var y: int = c.y * 40
		# each tile catches the light on its top edge; a seam runs between neighbours
		svg += "<path d=\"M%d %dh26\" stroke=\"#fff6d8\" stroke-opacity=\".2\" stroke-width=\"1.6\" stroke-linecap=\"round\"/>" % [x + 7, y + 7]
		svg += "<path d=\"M%d %dh26\" stroke=\"#000\" stroke-opacity=\".14\" stroke-width=\"2\" stroke-linecap=\"round\"/>" % [x + 7, y + 34]
		if Vector2i(c.x + 1, c.y) in tiles:
			svg += "<path d=\"M%d %dv28\" stroke=\"#000\" stroke-opacity=\".42\" stroke-width=\"1.6\"/>" % [x + 40, y + 6]
		if Vector2i(c.x, c.y + 1) in tiles:
			svg += "<path d=\"M%d %dh28\" stroke=\"#000\" stroke-opacity=\".42\" stroke-width=\"1.6\"/>" % [x + 6, y + 40]
	svg += "</svg>"
	return Icons.from_svg("bag/%s/%s/%s" % [def.faction, def.rarity, str(tiles)], svg, int(maxi(sp.x, sp.y) * maxf(cell, 60.0) * 1.5))

# the outline of a set of tiles as an SVG path: side s, drawn `inset` inside its edge, corners rounded by r. Holes come
# out as their own loop (fill with the evenodd rule).
static func outline(cells: Array, s: float, inset: float, r: float) -> String:
	var d := ""
	for pts in _corners(cells, s, inset, r):
		for i in pts.size():
			d += "%s%.2f %.2fQ%.2f %.2f %.2f %.2f" % ["M" if i == 0 else "L", pts[i][0].x, pts[i][0].y, pts[i][1].x, pts[i][1].y, pts[i][2].x, pts[i][2].y]
		d += "Z"
	return d

# the same outline as closed lines to draw
static func rings(cells: Array, s: float, inset: float, r: float) -> Array:
	return _corners(cells, s, inset, r).map(func(pts):
		var line := PackedVector2Array()
		for p in pts:
			for k in 5: line.append(p[0].bezier_interpolate(p[0].lerp(p[1], 2.0 / 3), p[2].lerp(p[1], 2.0 / 3), p[2], k / 4.0))
		line.append(line[0])
		return line)

# each loop's corners: [where the rounding starts, the corner itself, where it ends]
static func _corners(cells: Array, s: float, inset: float, r: float) -> Array:
	var loops := []
	var next := {}      # start corner -> [end corner], walking clockwise with the shape on the right
	for c in cells:
		for side in [[Vector2i(0, -1), Vector2i(0, 0), Vector2i(1, 0)], [Vector2i(1, 0), Vector2i(1, 0), Vector2i(1, 1)],
				[Vector2i(0, 1), Vector2i(1, 1), Vector2i(0, 1)], [Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, 0)]]:
			if not (c + side[0] in cells):
				if not next.has(c + side[1]): next[c + side[1]] = []
				next[c + side[1]].append(c + side[2])
	while not next.is_empty():
		var start: Vector2i = next.keys()[0]
		var loop := [start]
		var at := start
		var dir := Vector2i.ZERO
		while true:
			var outs: Array = next[at]
			var pick: Vector2i = outs[0]
			# two tiles that only meet at a corner: turn right, so each keeps its own outline
			for o in outs: if o - at == Vector2i(-dir.y, dir.x): pick = o
			outs.erase(pick)
			if outs.is_empty(): next.erase(at)
			dir = pick - at
			at = pick
			if at == start: break
			loop.append(at)
		var pts := []
		for i in loop.size():
			var a: Vector2i = loop[i - 1]
			var b: Vector2i = loop[i]
			var c: Vector2i = loop[(i + 1) % loop.size()]
			var d1 := b - a
			var d2 := c - b
			if d1 == d2: continue
			var v := Vector2(b) * s + inset * (Vector2(-d1.y, d1.x) + Vector2(-d2.y, d2.x))
			pts.append([v - Vector2(d1) * r, v, v + Vector2(d2) * r])
		loops.append(pts)
	return loops
