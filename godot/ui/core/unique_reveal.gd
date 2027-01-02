# The moment a unique building turns up in a reward or a market (Run.placeUnique): about two seconds of dark, a shaft of gold, its picture, its
# name and its rule, over the screen that offers it. Any press skips it; with Calm effects nothing moves and it is shorter. main.gd
# _show_unique() opens it, once for each unique found. Also the moment Random becomes somebody (build_commander, _show_drawn()).
extends Control

const Kit := preload("res://godot/ui/core/kit.gd")
const Uniques := preload("res://godot/ui/core/uniques.gd")
const CT := preload("res://godot/ui/core/card_text.gd")
const RollMark := preload("res://godot/ui/core/roll_mark.gd")
const CUI := preload("res://godot/ui/core/commander_ui.gd")
const Theme_ := preload("res://godot/ui/theme/ui_theme.gd")
const GOLD := Color("#ffd98a")
const BELL := 0.5          # seconds until the bell in its sound (tools/sound ui_unique): the picture lands on it
const STAY := 2.0          # and until it goes
const STAY_CALM := 1.4

var main: Node
var _t := 0.0
var _stay := STAY
var _going := false

func _init() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	focus_mode = Control.FOCUS_ALL
	name = "UniqueReveal"

func build(def: Dictionary) -> void:
	var pic := TextureRect.new()
	if main != null and main.get("pictures") != null: pic.texture = main.pictures.picture(def)
	pic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; pic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	pic.mouse_filter = Control.MOUSE_FILTER_IGNORE
	pic.size = Vector2(560, 400)
	_build(pic, RollMark.tag(RollMark.UNIQUE, 30), def.name, CT.ability_bb(def))

func build_commander(c: Dictionary) -> void:
	name = "CommanderReveal"
	var pic: Control = CUI.portrait(c, Vector2(400, 380))
	pic.size = Vector2(400, 380)
	_build(pic, null, c.name, c.text)

func _build(pic: Control, tag: Control, named: String, says: String) -> void:
	var calm := Kit.calm()
	var dim := ColorRect.new(); dim.color = Color(0.03, 0.01, 0.05, 0.92)
	dim.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(Kit.full(dim))
	var beam := _light(Vector2(0, 0.5), Vector2(1, 0.5), GradientTexture2D.FILL_LINEAR)
	beam.set_anchors_and_offsets_preset(Control.PRESET_VCENTER_WIDE)
	beam.anchor_left = 0.5; beam.anchor_right = 0.5; beam.anchor_top = 0.0; beam.anchor_bottom = 1.0
	beam.offset_left = -330; beam.offset_right = 330; beam.offset_top = 0; beam.offset_bottom = 0
	beam.pivot_offset = Vector2(330, 0)
	add_child(beam)
	var c := CenterContainer.new(); c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(Kit.full(c))
	var v := Kit.vbox(16); v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	c.add_child(v)
	var hold := Control.new()   # the picture grows about its middle, which a container would undo
	hold.custom_minimum_size = Vector2(560, 400); hold.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hold.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	v.add_child(hold)
	var glow := _light(Vector2(0.5, 0.5), Vector2(1, 0.5), GradientTexture2D.FILL_RADIAL)
	glow.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	glow.offset_left = -190; glow.offset_right = 190; glow.offset_top = -170; glow.offset_bottom = 170
	hold.add_child(glow)
	pic.name = "Pic"
	pic.pivot_offset = pic.size / 2; pic.position = (hold.custom_minimum_size - pic.size) / 2
	hold.add_child(pic)
	var said := Kit.vbox(12); said.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.add_child(said)
	if tag != null: said.add_child(tag)
	var nm := Kit.label(named, "Title", false, HORIZONTAL_ALIGNMENT_CENTER)
	nm.add_theme_color_override("font_color", GOLD)
	said.add_child(nm)
	var rule := Kit.rich("[center]%s[/center]" % says, "")
	rule.name = "Rule"
	rule.custom_minimum_size.x = 1000
	for f in ["normal_font_size", "bold_font_size"]: rule.add_theme_font_size_override(f, Theme_.least(30))
	rule.add_theme_color_override("default_color", Color("#f4ead6"))
	rule.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	said.add_child(rule)
	Kit.sfx("unique")
	if calm:
		_stay = STAY_CALM
		return
	modulate.a = 0.0; beam.scale.x = 0.0; glow.modulate.a = 0.0; pic.modulate = Color(3, 2.4, 1.4, 0.0); pic.scale = Vector2.ONE * 0.6; said.modulate.a = 0.0
	create_tween().tween_property(self, "modulate:a", 1.0, 0.2)
	var tw := create_tween().set_parallel()
	tw.tween_property(beam, "scale:x", 1.0, BELL).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_IN)
	tw.tween_property(pic, "modulate:a", 1.0, 0.12).set_delay(BELL - 0.06)
	tw.tween_property(pic, "scale", Vector2.ONE, 0.32).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT).set_delay(BELL - 0.06)
	tw.tween_property(pic, "modulate", Color.WHITE, 0.45).set_delay(BELL + 0.08)
	tw.tween_property(glow, "modulate:a", 1.0, 0.15).set_delay(BELL - 0.06)
	tw.tween_property(beam, "scale:x", 0.55, 1.2).set_ease(Tween.EASE_OUT).set_delay(BELL + 0.05)
	tw.tween_property(beam, "modulate:a", 0.4, 0.5).set_delay(BELL + 0.05)
	tw.tween_property(said, "modulate:a", 1.0, 0.25).set_delay(BELL + 0.1)

# soft gold light: a shaft, or a round glow
func _light(from: Vector2, to: Vector2, fill: int) -> TextureRect:
	var g := Gradient.new()
	var round_ := fill == GradientTexture2D.FILL_RADIAL
	g.offsets = PackedFloat32Array([0.0, 0.45, 1.0] if round_ else [0.0, 0.42, 0.5, 0.58, 1.0])
	g.colors = PackedColorArray([Color(1, 0.86, 0.5, 0.75), Color(1, 0.62, 0.2, 0.28), Color(1, 0.5, 0.1, 0)] if round_ else
		[Color(1, 0.6, 0.2, 0), Color(1, 0.72, 0.32, 0.3), Color(1, 0.93, 0.7, 0.75), Color(1, 0.72, 0.32, 0.3), Color(1, 0.6, 0.2, 0)])
	var t := GradientTexture2D.new()
	t.gradient = g; t.fill = fill; t.fill_from = from; t.fill_to = to; t.width = 256; t.height = 256 if round_ else 4
	var r := TextureRect.new()
	r.texture = t; r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; r.stretch_mode = TextureRect.STRETCH_SCALE
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var m := CanvasItemMaterial.new(); m.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	r.material = m
	return r

func default_focus() -> Control: return self

func _process(dt: float) -> void:
	_t += dt
	if _t > _stay and not _going:
		_going = true
		if Kit.calm(): close()
		else: create_tween().tween_property(self, "modulate:a", 0.0, 0.25).finished.connect(close)

# any press goes on, and does nothing else
func _input(e: InputEvent) -> void:
	if not (e is InputEventMouseButton or e is InputEventKey or e is InputEventJoypadButton or e is InputEventScreenTouch): return
	get_viewport().set_input_as_handled()
	if e.pressed and not e.is_echo() and _t > 0.15: close()

func handle(_e: InputEvent) -> bool: return true

func close() -> void:
	if main: main.close_overlay(self)
	else: queue_free()
