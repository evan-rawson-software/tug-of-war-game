# Another player's gold as your own plate shows yours: the coin, what they have, and "+650", their income each round (Evan, 2026-12-27:
# "Show my opponents and allies gold and income"). On the teammates' buttons (partner_rows.gd) and the enemy's plate (foe_gold.gd).
# The numbers change in place and keep their room, so nothing beside them moves, and what is under the mouse stays under it.
extends HBoxContainer

const UI := preload("res://godot/battle_ui/ui_skin.gd")
const CT := preload("res://godot/ui/core/card_text.gd")
const P := preload("res://godot/ui/theme/palette.gd")

var gold: Label
var income: Label

# room: how wide the gold's place is, in its own letters: "12,340", or 2.6 for "1,240"
func _init(only_income := false, room := 3.15) -> void:
	name = "Money"
	add_theme_constant_override("separation", UI.px(5))
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	var coin := TextureRect.new()
	coin.texture = UI.icon_tex("coin")
	coin.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; coin.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	coin.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	coin.custom_minimum_size = Vector2.ONE * UI.px(18)
	coin.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(coin)
	gold = UI.label("", 17, Color(P.GOLD_LIGHT), "bold", 3); gold.name = "Gold"
	gold.custom_minimum_size.x = roundi(room * UI.fs(17, "bold"))
	gold.visible = not only_income
	add_child(gold)
	income = UI.label("", 15, P.TEXT, "bold", 3); income.name = "Income"
	income.custom_minimum_size.x = roundi(2.65 * UI.fs(15, "bold"))  # "+1,250"
	add_child(income)

func put(ctl, side) -> void:
	var g := CT.whole(side.gold)
	if gold.text != g: gold.text = g
	var i := signed(ctl.income(side))
	if income.text != i: income.text = i

static func signed(n: float) -> String:
	return "+" + CT.whole(n) if n >= 0 else "−" + CT.whole(-n)

# its line in a tooltip
static func tip(ctl, side) -> String:
	return "[color=#f0cf85]%s[/color] income each round" % signed(ctl.income(side))
