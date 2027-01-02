# Base for every screen the router shows. A screen is a full-window Control built in code from the Kit; it answers
# the controller shortcuts (docs/controls.md) through on_back/on_main/on_alt/on_tab/on_info and returns true when it
# used one. `main` is the router (godot/ui/main.gd).
extends Control

const Kit := preload("res://godot/ui/core/kit.gd")
const Pal := preload("res://godot/ui/theme/palette.gd")
const Icons := preload("res://godot/ui/core/icons.gd")
const Run := preload("res://godot/run/run.gd")
const GD := preload("res://godot/sim/game_data.gd")
const Hud := preload("res://godot/ui/core/hud.gd")
const UpgradeView := preload("res://godot/ui/core/upgrade_view.gd")

var main: Node
var again := false         # the same screen refreshed in place: nothing slides in (main.gd show_screen)
var guide_screen := ""     # the Guide's name for this screen

func _init() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE

func enter(_data := {}) -> void:
	pass

func leave() -> void:
	pass

# ---------- refreshing in place (main.gd show_screen): what the player was looking at, and putting it back ----------
# the shelf, on the screens that have one
func shelf_node() -> Node: return null

func place() -> Dictionary:
	var out := {"scroll": [], "sel": -1, "focus": [], "shown": ""}
	for sc in _scrolls(self): out.scroll.append(sc.scroll_vertical)
	var sh := shelf_node()
	if sh:
		out.sel = sh.sel
		out.shown = _card_shown(sh)
	var f := get_viewport().gui_get_focus_owner() if is_inside_tree() else null
	if f != null and is_ancestor_of(f):
		var n: Node = f
		while n != self:
			out.focus.push_front(_kids(n.get_parent()).find(n))
			n = n.get_parent()
	return out

func put_back(p: Dictionary) -> void:
	var sh := shelf_node()
	if sh and int(p.sel) >= 0 and sh.items.size() > 0:
		sh.select(mini(int(p.sel), sh.items.size() - 1), false)
		sh.rested = true
	if not p.focus.is_empty():
		var n: Node = self
		for i in p.focus:
			var k := _kids(n)
			n = k[i] if i >= 0 and i < k.size() else null
			if n == null: break
		if n is Control and n.focus_mode == Control.FOCUS_ALL and n.is_visible_in_tree() and not (n is BaseButton and n.disabled):
			n.grab_focus()
	# nothing here has it (the button pressed is gone, like a used reroll; its old copy may still hold the focus)
	var fo := get_viewport().gui_get_focus_owner()
	if fo == null or not is_ancestor_of(fo): main.focus_default()
	# another card's sheet starts at its top; everything else scrolls back to where it was
	var insp := find_child("Inspector", false, false)
	if insp and sh and _card_shown(sh) != p.shown:
		var all := _scrolls(self)
		for i in mini(all.size(), p.scroll.size()):
			if insp.is_ancestor_of(all[i]): p.scroll[i] = 0
	if p.scroll.any(func(y): return y > 0): _scroll_back(p.scroll, 12)

func _card_shown(sh: Node) -> String:
	if sh.sel < 0 or sh.sel >= sh.items.size(): return ""
	var it: Dictionary = sh.items[sh.sel]
	return str(it.def.id) if it.get("def") != null else str(it.get("name", ""))

# the scroll boxes only know how far they go once their contents are laid out, which takes a few rounds of deferred
# sorting; those all run before the frame is drawn, so the list never shows at its top first
func _scroll_back(ys: Array, tries: int) -> void:
	var all := _scrolls(self)
	var left := false
	for i in mini(ys.size(), all.size()):
		all[i].scroll_vertical = ys[i]
		if all[i].scroll_vertical != ys[i]: left = true
	if left and tries > 0: _scroll_back.call_deferred(ys, tries - 1)

func _kids(n: Node) -> Array:
	return n.get_children().filter(func(c): return not c.is_queued_for_deletion())

func _scrolls(n: Node) -> Array:
	var out := []
	for c in _kids(n):
		if c is ScrollContainer: out.append(c)
		out.append_array(_scrolls(c))
	return out

# a key, click, tap or controller button going down
static func is_press(e: InputEvent) -> bool:
	return (e is InputEventKey and e.pressed and not e.echo and e.keycode not in [KEY_SHIFT, KEY_CTRL, KEY_ALT, KEY_META, KEY_TAB]) \
		or (e is InputEventMouseButton or e is InputEventScreenTouch or e is InputEventJoypadButton) and e.pressed

func on_back() -> bool: return _press_meta("back")   # only a button that really goes back wears B: never one that gives something up
func on_main() -> bool: return _press_meta("main")
func on_alt() -> bool: return _press_meta("alt")
func on_info() -> bool: return _press_meta("info")
func on_tab(_dir: int) -> bool: return false
func on_look(_v: Vector2, _dt: float) -> void: pass
func default_focus() -> Control: return _find_meta(self, "main")
func shows_hud() -> bool: return false
func music() -> String: return ""
func can_pause() -> bool: return false

# the screen's button with this controller shortcut, if it shows one
func _find_meta(n: Node, pad: String) -> Control:
	for c in n.get_children():
		if c is BaseButton and c.get_meta("pad", "") == pad and c.is_visible_in_tree() and not c.disabled:
			return c
		var f := _find_meta(c, pad)
		if f: return f
	return null

func _press_meta(pad: String) -> bool:
	var b := _find_meta(self, pad)
	if b:
		b.grab_focus()
		b.pressed.emit()
		return true
	return false

# a bottom-right row of action buttons on a stone shelf
func action_bar(buttons: Array, note := "") -> Control:
	var h := Kit.hbox(18)
	h.alignment = BoxContainer.ALIGNMENT_END
	if note != "":
		var l := Kit.label(note, "Sub", true)
		l.custom_minimum_size.x = 520
		l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		h.add_child(l)
	for b in buttons:
		h.add_child(b)
	var holder := Control.new()
	holder.mouse_filter = Control.MOUSE_FILTER_IGNORE
	holder.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	holder.offset_top = -124
	holder.offset_left = 40
	holder.offset_right = -48
	holder.offset_bottom = -36
	h.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	holder.add_child(h)
	add_child(holder)
	return holder

func fmt(n) -> String:
	var v := int(round(float(n)))
	var s := str(absi(v))
	var out := ""
	while s.length() > 3:
		out = "," + s.substr(s.length() - 3) + out
		s = s.substr(0, s.length() - 3)
	return ("-" if v < 0 else "") + s + out

# the parchment inspector on the right of shelf screens; returns the box the shelf fills
func make_inspector(title := "") -> VBoxContainer:
	var p := Kit.panel("Parchment")
	p.set_anchors_and_offsets_preset(Control.PRESET_RIGHT_WIDE)
	p.offset_left = -640; p.offset_right = -36; p.offset_top = maxi(112, under_strip()); p.offset_bottom = -150
	p.name = "Inspector"
	add_child(p)
	var v := Kit.vbox(10)
	p.add_child(v)
	if title != "":
		v.add_child(Kit.label(title, "InkHeading"))
	var box := Kit.vbox(10)
	box.size_flags_vertical = Control.SIZE_EXPAND_FILL
	v.add_child(box)
	if not Kit.calm() and not again:
		p.modulate.a = 0
		p.position.x += 40
		var tw := create_tween().set_parallel()
		tw.tween_property(p, "modulate:a", 1.0, 0.25).set_delay(0.1)
		tw.tween_property(p, "position:x", p.position.x - 40, 0.3).set_delay(0.1).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	return box

# co-op: where the space below the team strip begins, for what reaches the right side of the screen (0 without a strip)
func under_strip() -> int:
	if main == null or main.get("coop") == null or main.run.get("coop") == null: return 0
	return 104 + preload("res://godot/ui/core/team_strip.gd").height_for(main.run.coop.names.size())

# room for the relic icons under the top bar's left end (hud.gd)
func relic_room() -> int:
	return Hud.relic_room(main.run) if main != null and shows_hud() else 0

# the main column left of the inspector
func make_column(sep := 12) -> VBoxContainer:
	var v := Kit.vbox(sep)
	v.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	v.offset_left = 40; v.offset_right = -676; v.offset_top = 96 + relic_room(); v.offset_bottom = -132
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(v)
	return v

# a section heading on a stone strip, with optional buttons on its right
func section(title: String, buttons := []) -> Control:
	var h := Kit.hbox(14)
	var l := Kit.label(title, "Subhead")
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	l.clip_text = true
	l.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	h.add_child(l)
	for b in buttons: h.add_child(b)
	return Kit.panel("Stone", h)

# "Upgrade one building": a heading, the deck buildings that can get a better roll with what each would become, the chosen one's sheet in the
# inspector and one Upgrade button (the anvil, the smith's event). It scrolls when the deck outgrows the screen.
# headed: the screen has said it already, in a place of its own (an event)
func upgrade_shelf(col: VBoxContainer, keys: Array, take: Callable, headed := false) -> GridContainer:
	var S := preload("res://godot/ui/core/shelf.gd")
	if keys.is_empty():
		col.add_child(centered(Kit.label("All buildings have perfect stats.", "Sub")))
		return null
	var items := []
	var pick := func(k):
		Kit.sfx("chime")
		take.call(k)
	for k in keys:
		var p = Run.entry(main.run, k)
		items.append({"def": Run.defFor(p), "height": UPGRADE_H, "change": UpgradeView.of(main.run, p),
			"detail": func(): return main.upgrade_sheet(p, true),
			"actions": func():
				var b := Kit.btn("Upgrade", "gold", func(): pick.call(k), "main")
				b.custom_minimum_size = Vector2(360, 72)
				return [b]})
	if not headed: col.add_child(section(UPGRADE_ONE))
	var shelf: GridContainer = S.new()
	shelf.setup(items, {"inspector": make_inspector(), "sel": 0, "columns": mini(7, items.size()), "width": 150, "gap": 18})
	shelf.activated.connect(func(i): pick.call(keys[i]))
	col.add_child(deck_scroll(shelf, items.size(), 7, 150, 18, UPGRADE_H))
	return shelf
const UPGRADE_ONE := "Upgrade one building"
const UPGRADE_H := 276   # a card of the upgrade shelf: its new roll and two numbers under the rest

# what winning the Oath of Three makes of this one, for its card (tile.gd): a better roll, or in an Endless run a higher starting level once its roll is Perfect
func upgrade_to(p: Dictionary) -> Dictionary:
	if Run.canUpgrade(p): return {"to_rank": Run.upgradeRank(p)}
	return {"to_level": main.starts_at(p) + 1} if Run.levelsUp(main.run, p) else {}

# a shelf of deck cards: two rows show whole, and a bigger deck scrolls instead of running off the screen
func deck_scroll(shelf: Control, n: int, cols: int, w: int, gap: int, h := w * 1.52) -> Control:
	if n <= cols * 2: return centered(shelf)
	var sc := ScrollContainer.new()
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	sc.follow_focus = true
	sc.custom_minimum_size = Vector2(0, 2 * h + gap + 36)
	var c := centered(Kit.margin(shelf, 12, 18, 12, 18))
	c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sc.add_child(c)
	return sc

func centered(c: Control) -> CenterContainer:
	var cc := CenterContainer.new()
	cc.mouse_filter = Control.MOUSE_FILTER_IGNORE
	cc.add_child(c)
	return cc
