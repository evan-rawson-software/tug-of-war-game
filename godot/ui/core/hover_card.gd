# A card that shows beside something while the pointer is on it or a controller's or the keyboard's focus is: what a commander does, a
# building's whole sheet. It presses nothing and picks nothing. One of these lies over a screen; give() tells it which controls have a card.
# A screen that builds itself again (the co-op room, at every teammate's news) calls hold() before and again() after: the card stays for the
# control that has the same name and is still pointed at.
extends Control

const Kit := preload("res://godot/ui/core/kit.gd")
const EDGE := 12.0      # kept free round the screen
const GAP := 18.0       # between the card and what it is about

var main: Node
var card: Control = null      # the one that shows
var _of: Control = null       # what it is about
var _named := ""
var _key := ""
var _shows := 0
var _mouse := Vector2(-1, -1)

func _init() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	name = "HoverCard"

# make: builds the card, a container. key: what it says, so the same card isn't built twice. beside: the card stands next to this, the control
# itself when left out
func give(c: Control, key: String, make: Callable, beside: Control = null) -> void:
	c.mouse_entered.connect(_show.bind(c, key, make, beside))
	c.focus_entered.connect(func(): if by_focus(): _show(c, key, make, beside))
	c.mouse_exited.connect(func(): if _of == c and not (by_focus() and c.has_focus()): hide_card())
	c.focus_exited.connect(func(): if _of == c and not c.is_queued_for_deletion(): hide_card())
	if c is BaseButton: c.pressed.connect(func(): if main.top_overlay() != null: hide_card())
	c.set_meta("card", [key, make, beside])

func by_focus() -> bool: return GameSettings.pad_mode or main.kbd_mode

func _input(e: InputEvent) -> void:
	if not e is InputEventMouse: return
	_mouse = e.position
	# a control that came under a resting pointer doesn't know it was there, and so not that it left
	if card != null and is_instance_valid(_of) and not _of.get_global_rect().has_point(_mouse) and not (by_focus() and _of.has_focus()): hide_card()

func hide_card() -> void:
	_shows += 1
	if card != null and is_instance_valid(card): card.queue_free()
	card = null; _of = null; _named = ""; _key = ""

func hold() -> void: _of = null   # the old control going isn't the pointer leaving it

func again(from: Node) -> void:
	if card == null: return
	var n := _shows
	await get_tree().process_frame   # until the new controls stand where they will
	if n != _shows or card == null: return
	var c := from.find_child(_named, true, false) as Control if is_instance_valid(from) else null
	if c == null or not c.has_meta("card") or not (c.has_focus() if by_focus() else c.get_global_rect().has_point(_mouse)): hide_card(); return
	_show.callv([c] + c.get_meta("card"))

func _show(c: Control, key: String, make: Callable, beside: Control) -> void:
	_of = c; _named = c.name
	if key == _key and card != null: return
	hide_card()
	_of = c; _named = c.name; _key = key
	var n := _shows
	card = make.call()
	card.name = "Card"
	for x in [card] + card.find_children("*", "Control", true, false): x.mouse_filter = Control.MOUSE_FILTER_IGNORE
	card.modulate.a = 0.0   # a label only knows its height once it is as wide as it will be
	add_child(card)
	move_to_front()
	for i in 2: await get_tree().process_frame
	if n != _shows: return
	card.reset_size()
	if is_instance_valid(c): _place((beside if beside != null else c).get_global_rect(), c.get_global_rect())
	card.modulate.a = 1.0

# to the right of it where there is room, else to the left; its middle as high as the middle of what it is about, and all of it on the screen
func _place(by: Rect2, c: Rect2) -> void:
	var at := Vector2(by.end.x + GAP, c.get_center().y - card.size.y / 2.0)
	if at.x + card.size.x > size.x - EDGE: at.x = by.position.x - GAP - card.size.x
	card.position = at.clamp(Vector2(EDGE, EDGE), (size - card.size - Vector2(EDGE, EDGE)).max(Vector2(EDGE, EDGE))).round()
