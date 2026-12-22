# Difficulty, before a new run once you have beaten the last boss: the normal game and its tiers side by side. Each tier adds
# its rule to the ones before it, so every card up to the chosen one is lit. A locked tier still shows what it will ask of you.
extends "res://godot/ui/core/screen.gd"

const Theme_ := preload("res://godot/ui/theme/ui_theme.gd")
const CARD := Vector2(272, 470)

var _cards: Array = []      # [button, its look, its text box]
var _sel := 0

func music() -> String: return "title"

func enter(_d := {}) -> void:
	main.stage.show_scene("title", {}, "title")
	_sel = main.progress.last
	var col := Kit.vbox(48)
	col.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	col.offset_top = 40; col.offset_bottom = -132
	col.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(col)
	col.add_child(Kit.ribbon("Difficulty"))
	var row := Kit.hbox(24)
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	col.add_child(row)
	for i in Run.TIERS().size() + 1: _card(row, i)
	var go := Kit.btn("New run", "gold", func(): main.begin_tier(_sel), "main")
	go.name = "BeginTier"
	go.custom_minimum_size = Vector2(320, 76)
	action_bar([Kit.btn("Back", "", main.to_title, "back"), go])
	_light()

func _card(row: Control, i: int) -> void:
	var t: Dictionary = Run.TIERS()[i - 1] if i else {}
	var locked: bool = i > main.progress.open
	var b := Kit.btn("", "clear", choose.bind(i), "", "deny" if locked else "page")
	b.name = "Tier%d" % i
	b.custom_minimum_size = Vector2(CARD.x, CARD.y + 420 * (GameSettings.text_scale() - 1.0))   # room for larger text
	if locked: b.tooltip_text = "Beat the last boss on %s" % ("Normal" if i == 1 else "tier %s" % Icons.ROMAN[i - 1])
	var back := Panel.new()
	back.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(Kit.full(back))
	var v := Kit.vbox(14)
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	Kit.full(v)
	v.offset_left = 22; v.offset_right = -22; v.offset_top = 34; v.offset_bottom = -20
	b.add_child(v)
	v.add_child(Kit.icon(Icons.tier(t.get("id", "normal"), 256), 118))
	v.add_child(Kit.label(Icons.ROMAN[i] if i else "", "Heading", false, HORIZONTAL_ALIGNMENT_CENTER))
	var nm := Kit.label(t.get("name", "Normal"), "Subhead", true, HORIZONTAL_ALIGNMENT_CENTER)
	v.add_child(nm)
	if i: v.add_child(Kit.label(t.text, "Sub", true, HORIZONTAL_ALIGNMENT_CENTER))
	if locked:
		var l := Kit.icon(Icons.glyph("lock", Color("#f0cf85"), 96), 44)
		l.position = Vector2(CARD.x - 62, 18); l.size = Vector2(44, 44)
		b.add_child(l)
	row.add_child(b)
	_cards.append([b, back, v])

func choose(i: int) -> void:
	if i > main.progress.open: return
	_sel = i
	_light()

func _light() -> void:
	for i in _cards.size():
		var on: bool = i == _sel or (i > 0 and i < _sel)
		var s := StyleBoxFlat.new()
		s.bg_color = Color("#4a3018") if on else Color(0.09, 0.07, 0.08, 0.93)
		s.border_color = Color("#ffe08a") if i == _sel else (Color("#c8963c") if on else Color("#5b4a30"))
		s.set_border_width_all(5 if i == _sel else 3)
		s.set_corner_radius_all(16)
		s.shadow_color = Color(1.0, 0.8, 0.35, 0.45) if i == _sel else Color(0, 0, 0, 0.5)
		s.shadow_size = 14 if i == _sel else 6
		_cards[i][1].add_theme_stylebox_override("panel", s)
		_cards[i][2].modulate = Color(1, 1, 1, 0.42 if i > main.progress.open else (1.0 if on else 0.75))

func on_back() -> bool:
	main.to_title()
	return true

func default_focus() -> Control:
	return _cards[_sel][0]
