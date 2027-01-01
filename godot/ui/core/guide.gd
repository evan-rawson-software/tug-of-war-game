# The Guide, the new-player tutorial, driven by the chapters in guide_steps.gd. The first time a
# screen shows, its chapter points at what matters there: the screen dims except the thing in question, which gets a
# gold frame, and a parchment note says what it is. Next (A, Enter) moves on, Skip the guide (B, Escape) ends the whole
# Guide; on "tap" steps pressing the highlighted thing moves on. Progress is kept in GameSettings.guide, and Settings
# can replay it. It only points and listens: it never changes the game.
extends Control

const Kit := preload("res://godot/ui/core/kit.gd")
const Steps := preload("res://godot/ui/core/guide_steps.gd")
const UITheme := preload("res://godot/ui/theme/ui_theme.gd")
const NEEDS_WAIT := 0.5           # in co-op a building placed is out of the hand a moment before it stands

var main: Node
var chapter = null
var step := -1
var _target: Control = null
var _target_name := ""            # the anchor: in a battle it may be a place on the 3D field rather than a control
var _dims: Array = []
var _frame: NinePatchRect
var _card: PanelContainer
var _next: Button
var _skip: Button
var _waiting_tap := false
var _missing := 0.0               # how long what the step needs has been gone

func _init() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	visible = false

func _ready() -> void:
	for i in 4:
		var d := ColorRect.new(); d.color = Kit.VEIL; d.mouse_filter = Control.MOUSE_FILTER_STOP
		add_child(d); _dims.append(d)
	_frame = NinePatchRect.new()
	_frame.texture = UITheme.tex("select.png")
	_frame.patch_margin_left = 30; _frame.patch_margin_right = 30; _frame.patch_margin_top = 30; _frame.patch_margin_bottom = 30
	_frame.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_frame)

func enabled() -> bool:
	if main and main.instant: return false
	if "--no-guide" in OS.get_cmdline_user_args(): return false
	return not bool(GameSettings.guide.get("done", false))

func active() -> bool:
	return visible and chapter != null

func _seen(id: String) -> bool:
	return id in GameSettings.guide.get("seen", [])

# a chapter counts as run if it has been seen, or one it replaced has (`was`: a player who met the old starting draft)
func _ran(id: String) -> bool:
	if _seen(id): return true
	for c in Steps.CHAPTERS:
		if c.id == id: return c.get("was", []).any(_seen)
	return false

# a screen showed: end a chapter that belonged to another screen, start this screen's chapter if it hasn't run
func on_screen(name: String) -> void:
	if chapter != null and chapter.screen != name:
		_end_chapter()
	if chapter != null or not enabled():
		return
	for c in Steps.CHAPTERS:
		if c.screen != name or _seen(c.id): continue
		var ok := true
		for a in c.get("after", []):
			if not _ran(a): ok = false
		if not ok: continue
		chapter = c
		step = -1
		await get_tree().process_frame
		await get_tree().process_frame
		_advance()
		return

func _end_chapter() -> void:
	if chapter != null:
		var seen: Array = GameSettings.guide.get("seen", [])
		if not (chapter.id in seen): seen.append(chapter.id)
		GameSettings.guide.seen = seen
		GameSettings.save()
	chapter = null
	step = -1
	_open_target(false)
	_target = null
	_target_name = ""
	_waiting_tap = false
	visible = false
	if _card: _card.queue_free(); _card = null
	if main: main.focus_default()

func skip_all() -> void:
	GameSettings.guide.done = true
	_end_chapter()

func _advance() -> void:
	if chapter == null: return
	_waiting_tap = false
	_missing = 0.0
	step += 1
	var steps: Array = chapter.steps
	while step < steps.size():
		var s: Dictionary = steps[step]
		if s.has("when") and not _present(s.when):
			step += 1
			continue
		break
	if step >= steps.size():
		_end_chapter()
		return
	_show(steps[step])

# a control tagged with this anchor on the current screen, the HUD or an open overlay; in a battle, the battle
# screen's control for it (battle_screen.gd tutorial_control)
func _find(anchor: String) -> Control:
	if main == null: return null
	var b = _battle()
	if b != null:
		var c: Control = b.tutorial_control(anchor)
		if c: return c
	for n in [main.screen, main.hud, main.overlays]:
		if n != null and is_instance_valid(n):
			var f := _find_in(n, anchor)
			if f: return f
	return null

func _battle():
	if main == null or main.get("battle_node") == null or not is_instance_valid(main.battle_node): return null
	return main.battle_node

# the anchor is on screen: a control, or (in a battle) a place on the field such as the base's tiles or the lane
func _present(anchor: String) -> bool:
	if _find(anchor) != null: return true
	var b = _battle()
	return b != null and b.tutorial_anchor(anchor).size != Vector2.ZERO

func _anchor_rect() -> Rect2:
	if _target and is_instance_valid(_target) and _target.is_visible_in_tree():
		return _target.get_global_rect()
	var b = _battle()
	if b != null and _target_name != "":
		return b.tutorial_anchor(_target_name)
	return Rect2()

func _find_in(n: Node, anchor: String) -> Control:
	if n is Control and n.get_meta("tut", "") == anchor and n.is_visible_in_tree():
		return n
	for c in n.get_children():
		var f := _find_in(c, anchor)
		if f: return f
	return null

func _words(t: String) -> String:
	if GameSettings.pad_mode:
		return t.replace("Tap ", "Press ").replace("tap ", "press ").replace("Tapping", "Pressing").replace("tapping", "pressing")
	if not DisplayServer.is_touchscreen_available():
		return t.replace("Tap ", "Click ").replace("tap ", "click ")
	return t

func _show(s: Dictionary) -> void:
	visible = true
	_open_target(false)
	_target = _find(s.target) if s.has("target") else null
	if _target and main.screen and main.screen.has_method("bring_into_view"): main.screen.bring_into_view(_target)   # a stop far along the map
	_target_name = s.get("target", "")
	if _card: _card.queue_free()
	_card = Kit.panel("Parchment")
	_card.custom_minimum_size = Vector2(620, 0)
	var v := Kit.vbox(10)
	_card.add_child(v)
	var hdr := Kit.hbox(10)
	var tl := Kit.label(s.get("title", chapter.title), "InkHeading", true)
	tl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	hdr.add_child(tl)
	hdr.add_child(Kit.label("%d / %d" % [step + 1, chapter.steps.size()], "InkSmall"))
	v.add_child(hdr)
	var body := Kit.label(_words(s.text), "Ink", true)
	body.custom_minimum_size.x = 560
	v.add_child(body)
	if s.has("doText"):
		var d := Kit.label(_words(s.doText), "InkBold", true)
		d.custom_minimum_size.x = 560
		d.add_theme_color_override("font_color", Color("#7a2a12"))
		v.add_child(d)
	var row := Kit.hbox(12)
	_skip = Kit.btn("Skip the Guide", "", skip_all, "back")
	row.add_child(_skip)
	row.add_child(Kit.spacer(0, 0, true))
	var tap: bool = s.get("advance", "next") == "tap" and _target != null and _target is BaseButton
	var last: bool = step == chapter.steps.size() - 1
	_next = Kit.btn(chapter.get("doneLabel", "Done") if last else "Next", "gold", _advance)
	_next.visible = not tap and not s.has("until")
	row.add_child(_next)
	v.add_child(row)
	add_child(_card)
	_card.reset_size()
	if tap:
		_waiting_tap = true
		(_target as BaseButton).pressed.connect(func(): if _waiting_tap: _advance.call_deferred(), CONNECT_ONE_SHOT)
	_layout()
	if not Kit.calm():
		_card.modulate.a = 0
		create_tween().tween_property(_card, "modulate:a", 1.0, 0.2)
	Kit.sfx("page")
	if _target_pressed(): _open_target(true)
	if main: main.focus_default()

# what has the controller's focus while a note is up: the note, and what it asks you to press. A step that waits for something
# on the battlefield leaves the focus to the battle
func holds_focus() -> bool:
	return active() and (_target_pressed() or _next.visible)

func _target_pressed() -> bool:
	return not _next.visible and _target != null and is_instance_valid(_target)

# the thing to press takes the focus although the screen round it doesn't (main.gd hold_focus)
func _open_target(on: bool) -> void:
	if _target != null and is_instance_valid(_target):
		_target.focus_behavior_recursive = Control.FOCUS_BEHAVIOR_ENABLED if on else Control.FOCUS_BEHAVIOR_INHERITED

func take_focus() -> void:
	if _target_pressed():   # one of several things to press: the first
		var c: Control = _target if _target.focus_mode == Control.FOCUS_ALL else main._first_focusable(_target)
		if c: c.grab_focus()
	else: _next.grab_focus()

func _layout() -> void:
	var vp := get_viewport_rect().size
	var r := Rect2(vp / 2, Vector2.ZERO)
	var ar := _anchor_rect()
	if ar.size != Vector2.ZERO:
		r = ar.grow(10)
		if _target and is_instance_valid(_target): r = r.grow_individual(0, _target.get_meta("tut_over", 0.0), 0, 0)   # what stands out over it
	var has := r.size != Vector2.ZERO
	# the dim round the hole: top, bottom, left, right
	_dims[0].position = Vector2.ZERO; _dims[0].size = Vector2(vp.x, r.position.y)
	_dims[1].position = Vector2(0, r.end.y); _dims[1].size = Vector2(vp.x, maxf(0, vp.y - r.end.y))
	_dims[2].position = Vector2(0, r.position.y); _dims[2].size = Vector2(r.position.x, r.size.y)
	_dims[3].position = Vector2(r.end.x, r.position.y); _dims[3].size = Vector2(maxf(0, vp.x - r.end.x), r.size.y)
	_frame.visible = has
	if has:
		_frame.position = r.position - Vector2(14, 14)
		_frame.size = r.size + Vector2(28, 28)
	if _card:
		_card.size = Vector2.ZERO
		var cs := _card.get_combined_minimum_size()
		cs.x = maxf(cs.x, 620)
		var p := Vector2((vp.x - cs.x) / 2, (vp.y - cs.y) / 2)
		if has:
			# beside the target: below it if there is room, else above, kept on screen
			p.x = clampf(r.get_center().x - cs.x / 2, 24, vp.x - cs.x - 24)
			p.y = r.end.y + 26 if r.end.y + 26 + cs.y < vp.y - 20 else r.position.y - cs.y - 26
			if chapter.steps[step].get("inside", false): p.y = r.end.y - cs.y - 24   # over the target's empty foot, not over the screen's title
			p.y = clampf(p.y, 100, vp.y - cs.y - 20)
		_card.position = p

func _process(dt: float) -> void:
	if not active(): return
	_layout()
	var s: Dictionary = chapter.steps[step] if step >= 0 and step < chapter.steps.size() else {}
	_missing = _missing + dt if s.has("needs") and not _present(s.needs) else 0.0
	if s.has("until") and _present(s.until):
		_advance()
	elif _missing > NEEDS_WAIT:
		step -= 2; _advance()
	elif _waiting_tap and (_target == null or not is_instance_valid(_target)):
		_advance()

# true if handle(e) would take this input (the battle screen leaves such input to the Guide)
func would_handle(e: InputEvent) -> bool:
	if not active(): return false
	return e.is_action_pressed("ui_cancel") or (e.is_action_pressed("tow_main") and _next != null and _next.visible)

func handle(e: InputEvent) -> bool:
	if e.is_action_pressed("ui_cancel"):
		skip_all(); return true
	if e.is_action_pressed("tow_main") and _next and _next.visible:
		_advance(); return true
	return false
