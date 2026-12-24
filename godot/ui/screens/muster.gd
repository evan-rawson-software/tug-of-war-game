# The Muster screen (docs/splash-and-loading.md): the key art of the two armies meeting under their towers, the logo,
# then an oak panel with a brass progress bar, the step being loaded and a tip on parchment. When it's done the bar gives
# way to the "Enter the battlefield" button; any key, click, tap or controller button works as well. The bar follows real
# work: the sound bank being built, the battle behind the main menu (menu_battle.gd) and the building pictures for the first cards.
# The panel never changes size: the tip box holds the longest tip, and the button stands where the bar was.
# Calm effects: no fades, no drift, no embers.
extends "res://godot/ui/core/screen.gd"

const UITheme := preload("res://godot/ui/theme/ui_theme.gd")
const STEPS := ["Unrolling the map", "Reading the rules", "Tuning the drums", "Carving the armies", "Lighting the camp"]
const TIPS := [
	"Tap any unit in battle to see its stats.",
	"A splash hits at most three enemies, the main target included.",
	"Each level makes a building's units stronger. At level 4 you pick one of two upgrade paths.",
	"A camp or anvil upgrade makes a building start every battle a level higher.",
	"From round {ot}, overtime makes every unit on both sides hit harder each round.",
	"A tower upgrade raises its maximum life and damage, but does not heal it.",
	"The tower's first upgrade gives it an element: it counts toward that bonus, and its shots carry it.",
	"At level 3 the tower takes a faction, and counts as one more building of it.",
	"Click a stop on the map to see who you would fight there.",
	"The starting shop has one free reroll.",
	"Relics come from elites, shops and the mid-run boss, who also pays a Gold building.",
	"Shops buy buildings too. Selling is the only way to remove one.",
	"Turn a building before you place it to make it fit.",
]
const TIP_S := 14.0        # how long a tip stays
const SPLASH_S := 1.4
const MAX_S := 25.0

var phase := "splash"
var _t := 0.0
var _shown := 0.0
var _bar: ProgressBar
var _step: Label
var _pct: Label
var _tip: Label
var _go: Button
var _load: VBoxContainer
var _panel: Control
var _logo: TextureRect
var _art: TextureRect
var _tip_at := 0.0
var _tip_i := 0
var _parts := {}       # step name -> 0..1
var _warm := false

func enter(_d := {}) -> void:
	_art = TextureRect.new()
	_art.texture = UITheme.tex("splash_art.jpg")
	_art.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_art.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	_art.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(Kit.full(_art))
	_art.resized.connect(func(): _art.pivot_offset = _art.size * Vector2(0.5, 0.55))
	if not Kit.calm(): _embers()
	var v := Kit.vbox(0)
	Kit.full(v)
	v.offset_top = 30; v.offset_bottom = -34
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(v)
	# the logo takes the room the panel leaves
	_logo = Kit.logo()
	_logo.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_logo.size_flags_stretch_ratio = 6.0
	v.add_child(_logo)
	var gap := Kit.spacer(0, 10)
	gap.size_flags_vertical = Control.SIZE_EXPAND_FILL
	v.add_child(gap)
	var pc := CenterContainer.new()
	pc.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_panel = Kit.panel("")
	pc.add_child(_panel)
	v.add_child(pc)
	var pv := Kit.vbox(14)
	_panel.add_child(pv)
	# the bar and the button share one slot, as tall as the taller of them
	var slot := MarginContainer.new()
	slot.custom_minimum_size = Vector2(680, 0)
	pv.add_child(slot)
	_load = Kit.vbox(8)
	_load.alignment = BoxContainer.ALIGNMENT_CENTER
	slot.add_child(_load)
	_bar = ProgressBar.new()
	_bar.show_percentage = false
	_bar.custom_minimum_size = Vector2(560, 30)
	var bg_sb := StyleBoxFlat.new(); bg_sb.bg_color = Color("#1a1210"); bg_sb.border_color = Color("#b8913f"); bg_sb.set_border_width_all(3); bg_sb.set_corner_radius_all(14)
	var fill_sb := StyleBoxFlat.new(); fill_sb.bg_color = Color("#e0ab45"); fill_sb.set_corner_radius_all(12)
	fill_sb.border_color = Color("#f7dc94"); fill_sb.border_width_top = 3
	_bar.add_theme_stylebox_override("background", bg_sb)
	_bar.add_theme_stylebox_override("fill", fill_sb)
	_bar.max_value = 1.0
	_load.add_child(_bar)
	var sr := Kit.hbox(8)
	_step = Kit.label(STEPS[0], "Sub")
	_step.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_pct = Kit.label("0%", "Subhead")
	sr.add_child(_step); sr.add_child(_pct)
	_load.add_child(sr)
	_go = Kit.btn("Enter the battlefield", "title_gold", _start, "accept")
	_go.custom_minimum_size = Vector2(560, 76)
	_go.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	_go.modulate.a = 0.0          # kept in place while it loads, so the panel is its full size from the start
	_go.disabled = true
	_go.focus_mode = Control.FOCUS_NONE
	_go.mouse_filter = Control.MOUSE_FILTER_IGNORE
	slot.add_child(_go)
	var tp := Kit.panel("Parchment")
	_tip = Kit.label("", "Ink", true, HORIZONTAL_ALIGNMENT_CENTER)
	_tip.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_tip.custom_minimum_size = Vector2(620, 0)
	tp.add_child(_tip)
	pv.add_child(tp)
	_tip.custom_minimum_size.y = _tallest_tip(620)
	_tip_i = randi() % TIPS.size()
	_show_tip()
	_panel.modulate.a = 0.0
	if not Kit.calm():
		_art.modulate = Color(0.05, 0.05, 0.08)
		_logo.modulate.a = 0.0
		_logo.scale = Vector2.ONE * 1.12
		_logo.resized.connect(func(): _logo.pivot_offset = _logo.size / 2)
		var tw := create_tween().set_parallel()
		tw.tween_property(_art, "modulate", Color.WHITE, 0.9)
		tw.tween_property(_logo, "modulate:a", 1.0, 0.45).set_delay(0.25)
		tw.tween_property(_logo, "scale", Vector2.ONE, 0.55).set_delay(0.25).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	main.stage.show_scene("title", {"in_steps": true}, "title")
	main.stage.visible = false
	for k in STEPS: _parts[k] = 0.0
	_parts[STEPS[0]] = 1.0  # fonts and data are in the pack: loaded with the engine
	GD.ensure()
	_parts[STEPS[1]] = 1.0
	GameAudio.music("title")

# sparks from the battle drifting up over the art
func _embers() -> void:
	var p := CPUParticles2D.new()
	p.amount = 46
	p.lifetime = 9.0
	p.preprocess = 9.0
	p.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	p.direction = Vector2(0.35, -1); p.spread = 24.0
	p.gravity = Vector2.ZERO
	p.initial_velocity_min = 26.0; p.initial_velocity_max = 90.0
	p.scale_amount_min = 0.10; p.scale_amount_max = 0.34
	var g := Gradient.new()
	g.set_color(0, Color(1.0, 0.72, 0.3, 0.0)); g.set_color(1, Color(1.0, 0.25, 0.08, 0.0))
	g.add_point(0.15, Color(1.0, 0.75, 0.35, 0.95)); g.add_point(0.7, Color(1.0, 0.42, 0.14, 0.7))
	p.color_ramp = g
	var dot := GradientTexture2D.new()
	dot.fill = GradientTexture2D.FILL_RADIAL
	dot.fill_from = Vector2(0.5, 0.5); dot.fill_to = Vector2(1.0, 0.5)
	dot.width = 32; dot.height = 32
	var dg := Gradient.new(); dg.set_color(0, Color.WHITE); dg.set_color(1, Color(1, 1, 1, 0)); dg.add_point(0.35, Color(1, 1, 1, 0.8))
	dot.gradient = dg
	p.texture = dot
	add_child(p)
	var fit := func():
		p.position = Vector2(size.x * 0.5, size.y * 0.86)
		p.emission_rect_extents = Vector2(size.x * 0.52, size.y * 0.2)
	resized.connect(fit)
	fit.call_deferred()

func _tip_text(i: int) -> String:
	return TIPS[i % TIPS.size()].replace("{ot}", str(int(GD.CFG.get("overtimeFrom", 8))))

# the height the longest tip needs at this width and text size, so the box is the same for all of them
func _tallest_tip(w: int) -> float:
	var th: Theme = main.root.theme
	var f := th.get_font("font", "Ink")
	var fs := th.get_font_size("font_size", "Ink")
	var h := 0.0
	for i in TIPS.size():
		h = maxf(h, f.get_multiline_string_size(_tip_text(i), HORIZONTAL_ALIGNMENT_CENTER, w, fs).y)
	return h + 6.0

func _show_tip() -> void:
	var t := _tip_text(_tip_i)
	_tip_i += 1
	_tip_at = _t
	if _tip.text == "" or Kit.calm():
		_tip.text = t
		return
	var tw := create_tween()
	tw.tween_property(_tip, "modulate:a", 0.0, 0.3)
	tw.tween_callback(func(): _tip.text = t)
	tw.tween_property(_tip, "modulate:a", 1.0, 0.3)

func progress() -> float:
	var s := 0.0
	for k in _parts: s += _parts[k]
	return s / _parts.size()

func _process(dt: float) -> void:
	_t += dt
	if not Kit.calm(): _art.scale = Vector2.ONE * (1.03 + 0.02 * sin(_t * 0.12))   # a slow drift
	_parts[STEPS[2]] = GameAudio.progress()
	if not _warm and _t > 0.2:
		_warm = true
		# draw the first cards' pictures now, so the starting shop opens with them ready
		var ids := ["h_fire", "d_frost", "e_storm", "o_earth", "u_shadow", "de_light"]
		for id in ids:
			if GD.DEF.has(id): main.pictures.picture(GD.DEF[id])
	var pend: int = main.pictures.pending()
	_parts[STEPS[3]] = 1.0 if (main.pictures.headless or pend == 0) and _warm else clampf(1.0 - pend / 6.0, 0, 1)
	_parts[STEPS[4]] = minf(_t / 0.6, main.stage.title_loaded())
	var target := progress()
	if _t > MAX_S: target = 1.0
	_shown = target if Kit.calm() else _shown + (target - _shown) * (1.0 - exp(-dt / 0.16))
	if target - _shown < 0.002: _shown = target
	_bar.value = _shown
	_pct.text = "%d%%" % roundi(_shown * 100)
	for k in STEPS:
		if _parts[k] < 0.999:
			_step.text = k
			break
	if _t - _tip_at > TIP_S: _show_tip()
	if phase == "splash" and _t >= (0.9 if Kit.calm() else SPLASH_S):
		_set_phase("loading")
	if phase == "loading" and target >= 0.999 and _shown >= 0.999:
		_set_phase("ready")

func _set_phase(p: String) -> void:
	phase = p
	if p == "loading":
		if Kit.calm(): _panel.modulate.a = 1.0
		else: create_tween().tween_property(_panel, "modulate:a", 1.0, 0.3)
	if p == "ready":
		_panel.modulate.a = 1.0
		_load.modulate.a = 0.0
		_go.modulate.a = 1.0
		_go.disabled = false
		_go.focus_mode = Control.FOCUS_ALL
		_go.mouse_filter = Control.MOUSE_FILTER_STOP
		if GameSettings.pad_mode or main.kbd_mode: _go.grab_focus()
		if not Kit.calm():
			var tw := create_tween().set_loops()
			tw.tween_property(_go, "modulate", Color(1.15, 1.1, 0.95), 0.8)
			tw.tween_property(_go, "modulate", Color.WHITE, 0.8)

func _unhandled_input(e: InputEvent) -> void:
	var press: bool = (e is InputEventKey and e.pressed and not e.echo and e.keycode not in [KEY_SHIFT, KEY_CTRL, KEY_ALT, KEY_META, KEY_TAB]) \
		or (e is InputEventMouseButton and e.pressed) or (e is InputEventScreenTouch and e.pressed) or (e is InputEventJoypadButton and e.pressed)
	if not press: return
	get_viewport().set_input_as_handled()
	if phase == "splash":
		_set_phase("loading")
	elif phase == "ready":
		_start()

func _start() -> void:
	if phase == "gone": return
	phase = "gone"
	main.stage.visible = true
	main.show_screen("title")

func default_focus() -> Control:
	return _go if phase == "ready" else null
