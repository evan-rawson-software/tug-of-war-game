# The Muster screen (docs/splash-and-loading.md; src/boot.js): the Rope Crest splash, then an oak panel with a brass
# progress bar, the step being loaded and a tip on parchment, then "Press any button". The bar follows real work:
# the sound bank being built, the title scene's 3D world and the building pictures for the first cards.
# Any key, click, tap or controller button skips the splash; at the end it starts the game. Calm effects: no fades.
extends "res://godot/ui/core/screen.gd"

const STEPS := ["Unrolling the map", "Reading the rules", "Tuning the drums", "Carving the armies", "Lighting the camp"]
const TIPS := [
	"Tap any unit in battle to see its stats.",
	"A splash hits at most three enemies, the main target included.",
	"Every third level of a spawner adds one more unit to each spawn.",
	"Milestone levels cost full price: no discounts and no refunds.",
	"Most adjacency bonuses want a neighbour of the same element from another faction.",
	"From round {ot}, overtime makes every unit on both sides hit harder each round.",
	"A tower upgrade raises its maximum life and damage, but does not heal it.",
	"Scout a camp on the map to see its tower's life and how many kinds of building it brings.",
	"The starting shop has one free reroll.",
	"Relics come from elites, shops and the mid-run boss on floor 6, who also pays a Gold building.",
	"Shops buy buildings too. Selling is the only way to remove one.",
	"Before placing a 1×2 building, tap Turn to rotate it.",
]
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
var _panel: Control
var _crest: TextureRect
var _title: Label
var _sub: Label
var _tip_at := 0.0
var _tip_i := 0
var _parts := {}       # step name -> 0..1
var _warm := false

func enter(_d := {}) -> void:
	var bg := ColorRect.new(); bg.color = Color("#201a17"); Kit.full(bg); bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(bg)
	var glow := TextureRect.new()
	glow.texture = _radial()
	glow.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	glow.stretch_mode = TextureRect.STRETCH_SCALE
	glow.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(Kit.full(glow))
	var c := CenterContainer.new(); Kit.full(c); c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(c)
	var v := Kit.vbox(18)
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	c.add_child(v)
	_crest = Kit.icon(Icons.crest(640), 300)
	_crest.custom_minimum_size = Vector2(560, 290)
	v.add_child(_crest)
	_title = Kit.label("Tug of War", "Title", false, HORIZONTAL_ALIGNMENT_CENTER)
	_title.add_theme_font_size_override("font_size", 104)
	v.add_child(_title)
	_sub = Kit.label("PULL.  HOLD.  BREAK THEIR TOWER.", "Sub", false, HORIZONTAL_ALIGNMENT_CENTER)
	_sub.add_theme_color_override("font_color", Color("#cdbf9f"))
	v.add_child(_sub)
	v.add_child(Kit.spacer(0, 12))
	var pc := CenterContainer.new()
	_panel = Kit.panel("")
	_panel.custom_minimum_size = Vector2(640, 220)
	pc.add_child(_panel)
	v.add_child(pc)
	var pv := Kit.vbox(12)
	pv.alignment = BoxContainer.ALIGNMENT_CENTER
	_panel.add_child(pv)
	_bar = ProgressBar.new()
	_bar.show_percentage = false
	_bar.custom_minimum_size = Vector2(560, 30)
	var bg_sb := StyleBoxFlat.new(); bg_sb.bg_color = Color("#1a1210"); bg_sb.border_color = Color("#b8913f"); bg_sb.set_border_width_all(3); bg_sb.set_corner_radius_all(14)
	var fill_sb := StyleBoxFlat.new(); fill_sb.bg_color = Color("#e0ab45"); fill_sb.set_corner_radius_all(12)
	fill_sb.border_color = Color("#f7dc94"); fill_sb.border_width_top = 3
	_bar.add_theme_stylebox_override("background", bg_sb)
	_bar.add_theme_stylebox_override("fill", fill_sb)
	_bar.max_value = 1.0
	pv.add_child(_bar)
	var sr := Kit.hbox(8)
	_step = Kit.label(STEPS[0], "Sub")
	_step.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_pct = Kit.label("0%", "Subhead")
	sr.add_child(_step); sr.add_child(_pct)
	pv.add_child(sr)
	_go = Kit.btn("Press any button", "title_gold", _start, "accept")
	_go.custom_minimum_size = Vector2(460, 76)
	_go.visible = false
	var gc := CenterContainer.new(); gc.add_child(_go)
	pv.add_child(gc)
	var tp := Kit.panel("Parchment")
	_tip = Kit.label("", "Ink", true, HORIZONTAL_ALIGNMENT_CENTER)
	_tip.custom_minimum_size = Vector2(540, 0)
	tp.add_child(_tip)
	pv.add_child(tp)
	_tip_i = randi() % TIPS.size()
	_show_tip()
	_panel.modulate.a = 0.0
	if not Kit.calm():
		_crest.modulate.a = 0; _title.modulate.a = 0; _sub.modulate.a = 0
		var tw := create_tween()
		tw.tween_property(_crest, "modulate:a", 1.0, 0.7)
		tw.parallel().tween_property(_title, "modulate:a", 1.0, 0.8).set_delay(0.2)
		tw.parallel().tween_property(_sub, "modulate:a", 1.0, 0.8).set_delay(0.5)
	main.stage.show_scene("title", {}, "title")
	main.stage.visible = false
	for k in STEPS: _parts[k] = 0.0
	_parts[STEPS[0]] = 1.0  # fonts and data are in the pack: loaded with the engine
	GD.ensure()
	_parts[STEPS[1]] = 1.0
	GameAudio.music("title")

func _radial() -> Texture2D:
	var g := GradientTexture2D.new()
	g.fill = GradientTexture2D.FILL_RADIAL
	g.fill_from = Vector2(0.5, 0.4); g.fill_to = Vector2(1.1, 1.0)
	var gr := Gradient.new()
	gr.set_color(0, Color("#3a2c22")); gr.set_color(1, Color("#0d0a0b"))
	gr.add_point(0.55, Color("#201a17"))
	g.gradient = gr
	g.width = 512; g.height = 512
	return g

func _show_tip() -> void:
	var ot := str(int(GD.CFG.get("overtimeFrom", 8)))
	_tip.text = "Tip: " + TIPS[_tip_i % TIPS.size()].replace("{ot}", ot)
	_tip_i += 1
	_tip_at = _t

func progress() -> float:
	var s := 0.0
	for k in _parts: s += _parts[k]
	return s / _parts.size()

func _process(dt: float) -> void:
	_t += dt
	_parts[STEPS[2]] = GameAudio.progress()
	if not _warm and _t > 0.2:
		_warm = true
		# draw the first cards' pictures now, so the starting shop opens with them ready
		var ids := ["h_fire", "d_frost", "e_storm", "o_earth", "u_shadow", "de_light"]
		for id in ids:
			if GD.DEF.has(id): main.pictures.picture(GD.DEF[id])
	var pend: int = main.pictures.pending()
	_parts[STEPS[3]] = 1.0 if (main.pictures.headless or pend == 0) and _warm else clampf(1.0 - pend / 6.0, 0, 1)
	_parts[STEPS[4]] = 1.0 if _t > 0.6 else _t / 0.6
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
	if _t - _tip_at > 6.0: _show_tip()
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
		_bar.visible = false
		_step.get_parent().visible = false
		_go.visible = true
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
	return _go if _go.visible else null
