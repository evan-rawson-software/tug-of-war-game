# The small notes that say which achievements were just earned (achievements.gd): picture, name and what it was for, in the middle at the top, a few at a time:
# there they lie over a screen's title and nothing that has to be read or pressed.
# They take no click and no focus, and only come where Steam doesn't show its own (SteamService.shows_achievement).
extends VBoxContainer

const Kit := preload("res://godot/ui/core/kit.gd")
const Icons := preload("res://godot/ui/core/icons.gd")
const Achievements := preload("res://godot/ui/core/achievements.gd")
const AT_ONCE := 3        # the others wait for their turn
const MANY := 4           # this many at once, when the game starts, are one note
const STAY := 5.0         # seconds

var main: Node
var _queue: Array = []    # [picture, name, text, what stands over it]

func _init() -> void:
	name = "AchievementNotes"
	set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	grow_horizontal = Control.GROW_DIRECTION_BOTH
	offset_top = 108
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	alignment = BoxContainer.ALIGNMENT_BEGIN
	add_theme_constant_override("separation", 10)

# together: they were earned before, so many of them are one note
func add(ids: Array, together := false) -> void:
	if together and ids.size() >= MANY:
		_queue.append([Icons.achievement(ids[-1]), "%d achievements" % ids.size(), "See them in Run history.", "Already earned"])
		return
	for id in ids:
		var a: Dictionary = Achievements.info(id)
		_queue.append([Icons.achievement(id), a.name, a.text, "Achievement unlocked"])

func _process(_dt: float) -> void:
	if _queue.is_empty() or get_child_count() >= AT_ONCE or main.busy or main.screen_name == "muster": return   # the opening and a fade have the screen to themselves
	var n: Array = _queue.pop_front()
	var text := Kit.vbox(0, [Kit.label(n[3], "Sub"), Kit.label(n[1], "Subhead"), Kit.label(n[2], "")])
	text.alignment = BoxContainer.ALIGNMENT_CENTER
	var box := Kit.panel("DarkFrame", Kit.hbox(18, [Kit.icon(n[0], 104), text]))
	for c in box.find_children("*", "Control", true, false) + [box]: c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	box.modulate.a = 0.0
	add_child(box)
	Kit._audio().ui("chime")
	var tw := box.create_tween()
	tw.tween_property(box, "modulate:a", 1.0, 0.2)
	tw.tween_interval(STAY)
	tw.tween_property(box, "modulate:a", 0.0, 0.5)
	tw.tween_callback(box.queue_free)
