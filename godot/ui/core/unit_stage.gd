# The unit a building sends out, alive on the building's sheet (Evan, 2026-12-22: "display a little animated 3d model of
# the unit and show it attacking so players can tell what the unit will be"): a small framed stage where it moves in at its
# own speed, strikes a practice dummy and uses its abilities one by one, over and over, seen from the battle's own camera
# angle (Evan, 2026-12-23).
# stage_scenes.gd says what it plays, unit_stage_rig.gd plays it.
#
# One stage moves at a time, in one small SubViewport that every stage shares: the last one asked for has it and the
# others show a still picture. It stops drawing while its stage is hidden and frees itself soon after the last one goes.
# With Calm effects on, everything holds the pose of the blow. Headless runs draw nothing.
#
#   UnitStage.new().setup(def)                moves as soon as it shows (the inspector)
#   UnitStage.new().setup(def, null, 5, "A")  the same, as it looks at level 5 on path A (docs/unit-looks.md)
#   UnitStage.new().setup(def, sheet)         a still picture that moves while the pointer is on `sheet`, or while a
#                                             controller or the keyboard has it focused (lists of many)
extends Control

const Units := preload("res://godot/battle/battle_units.gd")
const Looks := preload("res://godot/battle/unit_looks.gd")
const Rig := preload("res://godot/ui/core/unit_stage_rig.gd")
const Theme_ := preload("res://godot/ui/theme/ui_theme.gd")

static var _rig: Rig = null             # the stage that moves
static var _snap: Rig = null            # draws the still pictures, one a frame

var def: Dictionary = {}
var level := 1                          # its building's level and path: the unit wears what they give it
var path = null
var zone: Control = null                # a list's sheet: move only while it is pointed at or focused
var trying = null               # the path the player points at
var _pic: TextureRect
var _name: Label

func setup(d: Dictionary, only_on: Control = null, lv := 1, way = null) -> Control:
	def = d; level = lv; path = way
	zone = only_on
	name = "UnitStage"
	custom_minimum_size = Rig.SIZE
	size_flags_vertical = Control.SIZE_SHRINK_CENTER
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	var back := ColorRect.new()       # until the first picture is drawn
	back.color = Rig.GROUND
	_inside(back)
	_pic = TextureRect.new()
	_pic.name = "Picture"
	_pic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_pic.stretch_mode = TextureRect.STRETCH_SCALE
	_inside(_pic)
	var frame := NinePatchRect.new()
	frame.texture = Theme_.tex("portrait.png")
	frame.patch_margin_left = 22; frame.patch_margin_right = 22; frame.patch_margin_top = 22; frame.patch_margin_bottom = 22
	frame.set_anchors_preset(Control.PRESET_FULL_RECT)
	frame.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(frame)
	_name = Label.new()
	_name.name = "Caption"
	_name.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE, Control.PRESET_MODE_MINSIZE, 12)
	_name.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_name.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_name.add_theme_font_size_override("font_size", Theme_.least(19))
	_name.add_theme_color_override("font_color", Color("#fff3d2"))
	_name.add_theme_color_override("font_outline_color", Color("#2a1a0c"))
	_name.add_theme_constant_override("outline_size", 7)
	_name.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_name)
	return self

# an ability's name at the foot of the picture while it shows, "" for none
func caption(txt: String) -> void:
	_name.text = txt

# the player points at one of the two upgrade paths on the sheet: the stage shows the unit with it, that path's ability
# first; null when they leave it
func show_path(p) -> void:
	if _headless() or _calm() or trying == p: return
	trying = p
	if _rig != null and is_instance_valid(_rig) and _rig.stage == self: _rig.restage()

func _inside(t: Control) -> void:
	t.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 7)
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(t)

static func _headless() -> bool:
	return DisplayServer.get_name() == "headless"

static func _calm() -> bool:
	var gs := (Engine.get_main_loop() as SceneTree).root.get_node_or_null("GameSettings")
	return gs != null and gs.calm()

func _ready() -> void:
	set_process(zone != null and not _headless())
	if _headless(): return
	if zone == null and not _calm(): Rig.wants.append(self)
	_begin.call_deferred()

func _exit_tree() -> void:
	Rig.wants.erase(self)
	if _rig != null and is_instance_valid(_rig): _rig.follow.call_deferred()

func _begin() -> void:
	if not is_inside_tree(): return
	if not (self in Rig.wants): _still()
	_follow()

# a list's stage: has the pointer, the controller or the keyboard come to its sheet, or left it?
func _process(_dt: float) -> void:
	if zone == null or not is_instance_valid(zone): return
	var gs := get_node_or_null("/root/GameSettings")
	var keys: bool = zone.has_focus() or (gs != null and gs.pad_mode)
	var on: bool = zone.has_focus() if keys else (is_visible_in_tree() and zone.get_global_rect().has_point(zone.get_global_mouse_position()))
	if _calm(): on = false
	if on == (self in Rig.wants): return
	if on: Rig.wants.append(self)
	else: Rig.wants.erase(self); _still()
	_follow()

func _follow() -> void:
	if _rig == null or not is_instance_valid(_rig):
		if Rig.wants.is_empty(): return
		_rig = _new_rig("UnitStageLive")
	_rig.follow()

func _new_rig(nm: String) -> Rig:
	var r := Rig.new(); r.name = nm
	var home := get_node_or_null("/root/Main")
	(home if home else get_tree().root).add_child(r)
	return r

func _look() -> String:
	return "%s|%s|%s|%s|%s|%s|%s|%s" % [def.unit.name, def.element, Units.wanted_art(), def.unit.kind, Looks.stage_of(level), path, Looks.made_of(def.get("roll")), def.get("trait", "")]

# the still picture: at once when it was drawn before, else as soon as its turn comes
func _still() -> void:
	caption("")
	var k := _look()
	if Rig.stills.has(k):
		_pic.texture = Rig.stills[k]; return
	if _snap == null or not is_instance_valid(_snap): _snap = _new_rig("UnitStageStills")
	_snap.jobs.append([k, def, self])

func show_live(t: Texture2D) -> void:
	_pic.texture = t
