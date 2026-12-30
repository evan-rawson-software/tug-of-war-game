# The interface's building blocks, so every screen looks and feels the same: painted buttons with a press sound, a
# little lift on hover and focus and a controller glyph where they have a shortcut; parchment and oak panels; title
# ribbons; icon chips; building cards (tiles) and their stat sheets (docs/cards.md).
extends RefCounted

const Pal := preload("res://godot/ui/theme/palette.gd")
const Theme_ := preload("res://godot/ui/theme/ui_theme.gd")
const Icons := preload("res://godot/ui/core/icons.gd")
const CT := preload("res://godot/ui/core/card_text.gd")
const GD := preload("res://godot/sim/game_data.gd")
const Sim := preload("res://godot/sim/sim.gd")
const UnitStage := preload("res://godot/ui/core/unit_stage.gd")
const Run := preload("res://godot/run/run.gd")
const RollMark := preload("res://godot/ui/core/roll_mark.gd")
const TraitMark := preload("res://godot/ui/core/trait_mark.gd")
const Uniques := preload("res://godot/ui/core/uniques.gd")
const Heroes := preload("res://godot/ui/core/heroes.gd")
const ElementTip := preload("res://godot/ui/core/element_tip.gd")
const AetherSky := preload("res://godot/ui/core/aether_sky.gd")
const UpgradeView := preload("res://godot/ui/core/upgrade_view.gd")

# behind a pop-up: just enough to set it apart, never dark (docs/screen-rules.md, rule 13)
const VEIL := Color(0.02, 0.01, 0.01, 0.2)

static func _gs() -> Node:
	return Engine.get_main_loop().root.get_node_or_null("GameSettings")

static func _audio() -> Node:
	return Engine.get_main_loop().root.get_node_or_null("GameAudio")

static func sfx(name: String) -> void:
	var a := _audio()
	if a: a.ui(name)

static func calm() -> bool:
	var g := _gs()
	return g != null and g.calm()

# ---------- buttons ----------
# kind: "" (wood), "gold" (the main action), "red", "title", "title_gold", "icon", "tab", "choice", "clear"
# pad: the controller shortcut that presses it ("main", "back", "alt", "info", "prev", "next"); shown as a glyph
static func btn(text: String, kind := "", cb = null, pad := "", sound := "") -> Button:
	var b := Button.new()
	b.text = text
	b.theme_type_variation = {"": "", "gold": "GoldButton", "red": "RedButton", "title": "TitleButton", "title_gold": "TitleGold",
		"icon": "IconButton", "tab": "TabButton", "choice": "ChoiceButton", "clear": "ClearButton"}.get(kind, "")
	b.focus_mode = Control.FOCUS_ALL
	b.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	var snd := sound if sound != "" else ("confirm" if kind in ["gold", "title_gold"] else ("back" if pad == "back" else "click"))
	b.pressed.connect(func(): sfx(snd))
	if cb != null:
		b.pressed.connect(cb)
	juice(b)
	if pad != "": pad_badge(b, pad)
	return b

# the controller button that presses it, as a badge on its corner while a controller is in use
static func pad_badge(b: Button, pad: String) -> void:
	b.set_meta("pad", pad)
	var g := TextureRect.new()
	g.texture = Icons.pad_glyph(pad, 40)
	g.custom_minimum_size = Vector2(34, 34)
	g.size = Vector2(34, 34)
	g.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	g.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	g.position = Vector2(-12, -12)
	g.mouse_filter = Control.MOUSE_FILTER_IGNORE
	g.name = "PadGlyph"
	var gs := _gs()
	g.visible = gs != null and gs.pad_mode
	if gs: gs.input_mode_changed.connect(g.set_visible)   # a method of its own, so the link goes when it does
	b.add_child(g)

# a little lift and glow on hover and focus, a squash on press (none with Calm effects)
static func juice(c: Control, lift := 1.04) -> void:
	c.resized.connect(func(): c.pivot_offset = c.size / 2)
	var go := func(s: float, t: float):
		if calm() or not c.is_inside_tree():
			c.scale = Vector2.ONE
			return
		var tw := c.create_tween()
		tw.tween_property(c, "scale", Vector2.ONE * s, t).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	c.mouse_entered.connect(func():
		if c is BaseButton and c.disabled: return
		sfx("hover"); go.call(lift, 0.14))
	c.mouse_exited.connect(func(): if not c.has_focus(): go.call(1.0, 0.12))
	c.focus_entered.connect(func(): go.call(lift, 0.14))
	c.focus_exited.connect(func(): go.call(1.0, 0.12))
	if c is BaseButton:
		c.button_down.connect(func(): go.call(0.96, 0.05))
		c.button_up.connect(func(): go.call(lift if c.is_hovered() or c.has_focus() else 1.0, 0.12))

# ---------- text ----------
static func label(text: String, variation := "", wrap := false, align := HORIZONTAL_ALIGNMENT_LEFT) -> Label:
	var l := Label.new()
	l.text = text
	l.theme_type_variation = variation
	l.horizontal_alignment = align
	if wrap:
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return l

static func rich(bb: String, variation := "", fit := true) -> RichTextLabel:
	var r := RichTextLabel.new()
	r.bbcode_enabled = true
	r.text = bb
	r.fit_content = fit
	r.scroll_active = false
	r.theme_type_variation = variation
	r.mouse_filter = Control.MOUSE_FILTER_PASS
	r.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	return r

# ---------- layout ----------
static func panel(variation := "", child: Control = null) -> PanelContainer:
	var p := PanelContainer.new()
	p.theme_type_variation = variation
	if child: p.add_child(child)
	return p

static func vbox(sep := -1, kids := []) -> VBoxContainer:
	var v := VBoxContainer.new()
	if sep >= 0: v.add_theme_constant_override("separation", sep)
	for k in kids: v.add_child(k)
	return v

static func hbox(sep := -1, kids := []) -> HBoxContainer:
	var h := HBoxContainer.new()
	if sep >= 0: h.add_theme_constant_override("separation", sep)
	for k in kids: h.add_child(k)
	return h

static func margin(c: Control, l: int, t: int, r: int, b: int) -> MarginContainer:
	var m := MarginContainer.new()
	m.add_theme_constant_override("margin_left", l); m.add_theme_constant_override("margin_top", t)
	m.add_theme_constant_override("margin_right", r); m.add_theme_constant_override("margin_bottom", b)
	m.add_child(c)
	return m

static func spacer(w := 0, h := 0, expand := false) -> Control:
	var c := Control.new()
	c.custom_minimum_size = Vector2(w, h)
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if expand:
		c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		c.size_flags_vertical = Control.SIZE_EXPAND_FILL
	return c

static func full(c: Control) -> Control:
	c.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	return c

static func icon(tex: Texture2D, px := 36, tip := "") -> TextureRect:
	var t := TextureRect.new()
	t.texture = tex
	t.custom_minimum_size = Vector2(px, px)
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	t.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS   # icons are drawn larger than they show
	t.tooltip_text = tip
	t.mouse_filter = Control.MOUSE_FILTER_PASS if tip != "" else Control.MOUSE_FILTER_IGNORE
	return t

# the game's logo (splash, title and pause menu; art made by tools/blender/logo/), as big as the room it's given
static func logo(min_h := 0) -> TextureRect:
	var t := icon(Theme_.tex("logo.png"), 0)
	t.custom_minimum_size = Vector2(0, min_h)
	t.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	t.name = "Logo"
	return t

# an icon and a value side by side (crowns, lives, stats)
static func chip(tex: Texture2D, text: String, variation := "", px := 30, tip := "") -> HBoxContainer:
	var h := hbox(6, [icon(tex, px), label(text, variation)])
	h.tooltip_text = tip
	h.mouse_filter = Control.MOUSE_FILTER_PASS if tip != "" else Control.MOUSE_FILTER_IGNORE
	return h

# a screen's title on a cloth ribbon, with a line under it and, if given, something small beside its right end
static func ribbon(title: String, sub := "", colour := "red", beside: Control = null) -> Control:
	var v := vbox(2)
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	var holder := CenterContainer.new()
	var r := TextureRect.new()
	r.texture = Theme_.tex("ribbon_%s.png" % colour)
	r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	r.stretch_mode = TextureRect.STRETCH_SCALE
	r.custom_minimum_size = Vector2(760, 112)
	var t := label(title, "Heading", false, HORIZONTAL_ALIGNMENT_CENTER)
	t.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	full(t)
	t.offset_top = -4
	r.add_child(t)
	if beside:
		beside.set_anchors_preset(Control.PRESET_CENTER_RIGHT)
		beside.offset_left = 10; beside.offset_right = 10
		beside.grow_horizontal = Control.GROW_DIRECTION_END; beside.grow_vertical = Control.GROW_DIRECTION_BOTH
		r.add_child(beside)
	holder.add_child(r)
	v.add_child(holder)
	if sub != "":
		var s := label(sub, "Sub", true, HORIZONTAL_ALIGNMENT_CENTER)
		s.custom_minimum_size.x = 860
		var c2 := CenterContainer.new(); c2.add_child(panel("Shade", s))
		c2.mouse_filter = Control.MOUSE_FILTER_IGNORE
		v.add_child(c2)
	v.name = "Ribbon"
	return v

# a picture of one of your buildings with its roll's colour round it (roll_mark.gd)
static func deck_pic(def: Dictionary, tex: Texture2D, px := 48) -> TextureRect:
	var t := icon(tex, px, RollMark.title(def))
	if def.element == GD.AETHER: AetherSky.behind(t, {"radius": minf(8.0, px * 0.12), "zoom": clampf(px / 150.0, 0.45, 1.0)})
	t.add_child(RollMark.new().setup(def, {"pip": clampf(px / 13.0, 4.0, 8.0), "line": clampf(px / 18.0, 2.0, 4.0)}))
	TraitMark.on(t, def, int(clampf(px * 0.32, 24, 56)))
	return t

# colours a number on a stat sheet by its own roll
static func rolled(chip_: Control, rank: int) -> Control:
	(chip_.get_child(1) as Label).add_theme_color_override("font_color", RollMark.INK[rank])
	return chip_

# a number an upgrade changes, on a stat sheet: old → new (UpgradeView.of)
static func changed(row: Dictionary) -> HBoxContainer:
	var h := chip(row.icon, row.was, "InkBold", 30, row.tip)
	h.name = "Change" + str(row.tip).get_slice(" ", 0)
	(h.get_child(1) as Label).modulate.a = 0.7
	var now := label(row.now, "InkBold")
	now.add_theme_color_override("font_color", UpgradeView.ink(row.way))
	h.add_child(label("→", "InkBold")); h.add_child(now)
	return h

# ---------- badges for a building ----------
# faction, element and rarity, and the aura mark on the few buildings that send no units (what a spawner is and what
# its unit is like show in its picture and its unit: Evan, 2026-12-22: "don't display icons for Spawner or unit type")
# brings (a card on offer, TagCounts.brings): what it takes your count of each to, once you own one of them. The counts
# need the room: rarity is left to the card's top edge, and the aura mark to the sheet when both counts show. An Aether building's
# element count is that of what it counts for, whose small icons stand between (alone from three up: it is the same for all).
# counts_as: those elements, when brings doesn't say (null: as the run stands)
static func badges(def: Dictionary, px := 34, foot := false, brings := {}, counts_as = null) -> HBoxContainer:
	var aether: bool = def.element == GD.AETHER
	if aether and counts_as == null: counts_as = counted(brings)
	var h := hbox(4)
	h.mouse_filter = Control.MOUSE_FILTER_PASS
	h.add_child(icon(Icons.faction(def.faction, px * 2), px, def.faction + " faction"))
	if brings.has(def.faction): _brought(h, def.faction, brings[def.faction], px)
	h.add_child(element(def.element, px, "", counts_as))
	var el = def.element if not aether else (counts_as[0] if counts_as else "")
	if aether and brings.has(el) and counts_as.size() < 3:
		for e in counts_as:
			var small := icon(Icons.element(e, px * 2), int(px * 0.78))
			small.name = "As" + e
			h.add_child(small)
	if brings.has(el): _brought(h, el, brings[el], px)
	if def.kind == "aura" and not (aether and brings.has(el)) and not (brings.size() and [def.faction, el].all(func(t): return brings.has(t) and brings[t][0] > 0)): h.add_child(icon(Icons.brass("aura", px * 2), px, CT.AURA_TIP))
	if brings.is_empty() and not def.get("unique", false): h.add_child(icon(Icons.rarity(def.rarity, px * 2), px, def.rarity + " rarity"))
	if foot:
		h.add_child(spacer(8))
		h.add_child(footprint(def))
	return h

# the elements an Aether building on offer will count for, from what it brings; null when nothing is said
static func counted(brings: Dictionary):
	if brings.is_empty(): return null
	var then := {}
	for t in brings: then[t] = brings[t][1]
	return Sim.topElements(then)

# an element's icon, with what it is strong and weak against as its tooltip. before: what else the tooltip should say; as_: what
# an Aether building counts for (element_tip.gd)
static func element(e: String, px := 36, before := "", as_ = null) -> TextureRect:
	var t := ElementTip.put(icon(Icons.element(e, px * 2), px), e, before, as_) as TextureRect
	t.name = "Element"
	return t

# the same for players on a controller, who can't hover: a line that shows only while one is in use. Aether's always shows: it is
# rare, and without it the counts under it wouldn't explain themselves
# edge: false where its damage is said already, or on an aura, which hits nobody
static func ring_line(e: String, as_ = null, edge := true) -> Control:
	GD.ensure()
	if e == GD.AETHER:
		var a := HFlowContainer.new()
		a.name = "Ring"
		a.mouse_filter = Control.MOUSE_FILTER_IGNORE
		a.add_theme_constant_override("h_separation", 6)
		if as_ == null: as_ = ElementTip.counted()
		if edge: a.add_child(label("+%s against all" % CT.pct1(float(GD.CFG.aetherDmg) - 1) + ("," if as_.size() else ""), "InkSmall"))
		if as_.size(): a.add_child(hbox(6, [label("counts as" if edge else "Counts as", "InkSmall")] + as_.map(func(x): return element(x, 28))))
		return a
	var h := hbox(6, [label("Strong against", "InkSmall"), element(GD.BEATS[e], 28), label("weak to", "InkSmall"), element(GD.BEATEN_BY[e], 28)])
	h.name = "Ring"
	var gs := _gs()
	h.visible = gs != null and gs.pad_mode
	if gs: gs.input_mode_changed.connect(h.set_visible)
	return h

# "3 → 4" beside a badge ("Shadow 3 → 4" under them on the sheet), on gold when it switches a bonus on; just "3" for a copy that adds
# nothing, and no number while you own none of them (Evan, 2026-12-22: "Yes, show the count"), unless your Aether buildings jump
# to it with this one ("0 → 2")
static func _brought(h: Container, tag: String, n: Array, px: int, named := false) -> void:
	var l := brought(tag, n, 22 if named else maxi(17, int(px * 0.8)), named)
	if l: h.add_child(l)

static func switches_on(n: Array) -> bool:
	return [2, 4, 6].any(func(m): return n[0] < m and n[1] >= m)

static func brought(tag: String, n: Array, size: int, named := false) -> Label:
	if n[0] < 1 and n[1] < 2: return null
	var l := label(("%s " % tag if named else "") + ("%d → %d" % n if n[1] != n[0] else str(n[0])), "InkBold")
	l.name = "Brings" + tag
	l.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	l.add_theme_font_size_override("font_size", Theme_.least(size))
	if switches_on(n):
		var s := StyleBoxFlat.new()
		s.bg_color = Color("#e0ac45")
		s.set_corner_radius_all(5)
		s.content_margin_left = 4; s.content_margin_right = 4
		l.add_theme_stylebox_override("normal", s)
	elif [2, 4, 6].any(func(m): return n[0] >= m and n[1] < m): l.add_theme_color_override("font_color", Color("#b3261e"))   # it breaks a bonus (The Hollow Star)
	return l

# the building's footprint as a little plan of tiles, whatever its shape
static func footprint(def, cell := 17, turned := false) -> TextureRect:
	var cells := CT.cells_of(def, turned)
	var t := icon(Icons.footprint(cells, cell), cell, CT.cells_tip(cells))
	t.custom_minimum_size = Icons.footprint_size(cells, cell)
	t.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	t.name = "Footprint"
	return t

# the sheet of a relic or a boon on a shelf: its picture, its name and, in large writing, what it does (docs/ui-wording.md). The larger the writing
# is set, the smaller the picture, and in co-op, where the team's strip takes room
static func rule_sheet(tex: Texture2D, title: String, rule: String, coop := false) -> VBoxContainer:
	var l := label(rule, "InkRule", true, HORIZONTAL_ALIGNMENT_CENTER)
	l.name = "Rule"
	return vbox(12, [icon(tex, int((150 if coop else 220) / pow(_gs().text_scale(), 2))), label(title, "InkHeading", true, HORIZONTAL_ALIGNMENT_CENTER), l])

# ---------- the stat sheet (inspector, hover, deck list): docs/cards.md ----------
# o: {level and path (the numbers and the unit are shown as they are at them; level 1 if left out), title (extra line under the name), extra (BBCode added at the end), brings (what it takes your faction and element counts to), gold (true: what it costs in battle, for one on offer), picture (Texture2D), mine (the run, for a building you own or are offered: its numbers count your relics and boons, UpgradeView.sent), still (true: the unit
# only moves while the pointer or the controller is on this sheet, for lists of many)}
static func sheet(def: Dictionary, o := {}) -> VBoxContainer:
	GD.ensure()
	var v := vbox(12)
	v.mouse_filter = Control.MOUSE_FILTER_PASS
	var top := hbox(14)
	if o.get("picture") != null:
		var p := deck_pic(def, o.picture, 150)
		p.custom_minimum_size = Vector2(170, 148)
		top.add_child(p)
	var tv := vbox(8)
	tv.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	tv.alignment = BoxContainer.ALIGNMENT_CENTER
	var nm := label(def.name, "InkHeading", true)
	tv.add_child(nm)
	if str(o.get("title", "")) != "":
		tv.add_child(rich(o.title, "InkRich"))
	var counts_as = counted(o.get("brings", {})) if def.element == GD.AETHER else null
	var bd := badges(def, 36, true, {}, counts_as)
	var change = o.get("change")   # what an upgrade makes of it (UpgradeView.of): old → new in place of its roll, health and damage
	var rw: Control = RollMark.tag(RollMark.of(def), Theme_.least(22))   # its roll in a word, right under the name
	if change != null and change.has("to"):
		if change.level == null: tv.add_child(hbox(8, [RollMark.tag(change.from, Theme_.least(22)), label("→", "InkBold"), RollMark.tag(change.to, Theme_.least(22))]))
		else: tv.add_child(rich("Starts battles at Lv %d → [b][color=#%s]Lv %d[/color][/b]" % [change.level[0], UpgradeView.ink(1).to_html(false), change.level[1]], "InkRich"))
		tv.get_child(-1).name = "To"
		if change.loses != "":   # why its numbers fall, or rise by less than its roll
			var gone := label("Loses %s bonus" % Run.RELIC(change.loses).name, "InkBold", true)
			gone.add_theme_color_override("font_color", UpgradeView.ink(-1))
			gone.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			tv.add_child(hbox(8, [icon(Icons.relic(change.loses, 96), 30), gone]))
			tv.get_child(-1).name = "Loses"
		rw.visible = change.level != null
	bd.add_child(rw); bd.move_child(rw, 0)
	bd.add_child(spacer(4)); bd.move_child(bd.get_child(-1), 1)
	var trait_id := TraitMark.of(def)
	var full_up: bool = o.get("brings", {}).values().filter(switches_on).size() > 1   # two bonuses take the room: the trait has its line, but not its word up here too
	var hero := Heroes.is_one(def)
	var words := []   # "Hero" and its trait in a word beside the roll's; where that leaves no room for the badges, they stand under the words
	if hero: words.append(Heroes.tag(Theme_.least(22)))
	if trait_id != "" and not full_up: words.append(TraitMark.tag(trait_id, Theme_.least(22)))
	if words.is_empty(): tv.add_child(bd)
	else:
		bd.remove_child(rw)
		var gap := bd.get_child(0); bd.remove_child(gap); gap.free()
		var flow := HFlowContainer.new()
		flow.name = "Words"
		flow.mouse_filter = Control.MOUSE_FILTER_PASS
		flow.add_theme_constant_override("h_separation", 12); flow.add_theme_constant_override("v_separation", 6)
		flow.add_child(hbox(4, [rw] + words))
		flow.add_child(bd)
		tv.add_child(flow)
	var br := HFlowContainer.new()
	br.add_theme_constant_override("h_separation", 14)
	br.mouse_filter = Control.MOUSE_FILTER_PASS
	for tag in o.get("brings", {}): _brought(br, tag, o.brings[tag], 36, true)
	var ring := ring_line(def.element, counts_as, def.kind != "aura" and not o.get("edge_said", false))
	if def.element == GD.AETHER: tv.add_child(ring)   # first, since it says why the counts are those
	if br.get_child_count(): tv.add_child(br)
	else: br.free()
	if def.element != GD.AETHER: tv.add_child(ring)
	top.add_child(tv)
	v.add_child(top)
	# what each bonus it switches on does, as on a relic (Evan, 2026-12-24: "Add the bonus line"); a count that only climbs gets no words
	var TC = load("res://godot/ui/core/tag_counts.gd")
	var on: Array = o.get("brings", {}).keys().filter(func(t): return switches_on(o.brings[t]))
	if not on.is_empty():
		var lines := vbox(4)
		lines.name = "Bonuses"
		lines.mouse_filter = Control.MOUSE_FILTER_PASS
		for tag in on:
			var line := rich(TC.bonus_line(tag, o.brings[tag]), "InkRich")
			line.name = "Bonus" + tag
			lines.add_child(line)
		v.add_child(lines)
	if trait_id != "": v.add_child(TraitMark.line(trait_id))
	var titled: bool = str(o.get("title", "")) != ""
	var tight: bool = o.get("tight", false) or on.size() > (0 if titled else 1)   # the fullest cards, and co-op under the team's strip (o.tight): the rest stands closer, so the sheet shows without scrolling
	var tighter: bool = trait_id != "" and (tight or on.size() > 0 or titled)   # and the trait's line is one more
	tight = tight or tighter or trait_id != "" and str(o.get("extra", "")) != ""
	var tightest: bool = tighter and o.get("tight", false)
	if tight: v.add_theme_constant_override("separation", 1 if tightest else 3 if tighter else 6)
	var bb := CT.ability_bb(def)
	var stage: UnitStage = null
	var grown := 1.0
	if Uniques.is_one(def):   # what it depends on, as your deck is now
		var mine := Uniques.my_run()
		var says := Uniques.line(mine, def, o.get("gold", false), o.get("brings", {}))
		if says != "":
			var sl := rich(says, "InkRich")
			sl.name = "Depends"
			v.add_child(sl)
			if not tight: v.add_theme_constant_override("separation", 9)   # room for the line more
		grown = Uniques.grow(def, Uniques.empty(mine, def, o.get("gold", false)))
	if def.get("unit") != null:
		var u: Dictionary = UpgradeView.sent(o.mine, def, int(o.get("level", 1))) if o.has("mine") else Sim.arrivalUnit(def, int(o.get("level", 1)))
		var row := hbox(16)
		row.mouse_filter = Control.MOUSE_FILTER_PASS
		stage = UnitStage.new().setup(def, v if o.get("still", false) else null, int(o.get("level", 1)), o.get("path"))
		if tight: stage.custom_minimum_size *= 0.5 if (o.get("tight", false) or trait_id != "") and on.size() > 1 or tightest else 0.55 if tighter else 0.6
		elif trait_id != "": stage.custom_minimum_size *= 0.75   # the trait's line takes its room
		elif on.size() == 1: stage.custom_minimum_size *= 0.8 if str(o.get("extra", "")) == "" else 0.58   # a bonus's line, and a deal's under it
		elif titled or v.has_node("Depends") or hero: stage.custom_minimum_size *= 0.85   # and so does the title's, what a unique depends on, or a hero's list
		row.add_child(stage)
		var who := vbox(4)
		who.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		who.alignment = BoxContainer.ALIGNMENT_CENTER
		var lead := label(CT.unit_lead({"unit": u, "hero": hero}), "InkBold", true)
		lead.add_theme_color_override("font_color", Color("#7a4a0e"))
		lead.tooltip_text = CT.ROLE_TIP.get(u.kind, "")
		lead.mouse_filter = Control.MOUSE_FILTER_PASS
		lead.name = "UnitLead"
		if CT.role(def) == "": who.add_child(lead)
		else:   # what it is good for, in a word beside its name, or under it where there is no room
			var line := HFlowContainer.new()
			line.mouse_filter = Control.MOUSE_FILTER_PASS
			line.add_theme_constant_override("h_separation", 12); line.add_theme_constant_override("v_separation", 0)
			lead.autowrap_mode = TextServer.AUTOWRAP_OFF
			line.add_child(lead)
			who.add_child(line)
			var what := label(CT.role(def), "InkBold")
			what.name = "Role"
			what.tooltip_text = CT.role_tip(def)
			what.mouse_filter = Control.MOUSE_FILTER_PASS
			var named := hbox(4)   # its icon first, the one on the cards
			named.mouse_filter = Control.MOUSE_FILTER_PASS
			named.add_child(icon(Icons.role(CT.role(def)), 22, CT.role_tip(def)))
			named.add_child(what)
			line.add_child(named)
		if not hero: who.add_child(rich(bb, "InkRich"))   # a hero's stand in the list below
		row.add_child(who)
		v.add_child(row)
		# health, its armor and range over damage, its type and speed, and attack speed on a line of its own (Evan, 2026-12-27)
		var st := GridContainer.new()
		st.name = "Stats"
		st.columns = 3
		st.add_theme_constant_override("h_separation", 20); st.add_theme_constant_override("v_separation", 0 if tightest else 3)
		st.mouse_filter = Control.MOUSE_FILTER_PASS
		var rl = def.get("roll")
		st.add_child(changed(change.rows[0]) if change != null else rolled(chip(Icons.heart(), CT.hp(u.hp * grown), "InkBold", 30, "Health"), Run.statRank(rl[0] if rl != null else 0)))
		st.add_child(chip(Icons.type(u.at), u.at, "InkBold", 30, CT.arm_tip(u.at)))
		st.add_child(chip(Icons.target(), CT.num(u.rng), "InkBold", 30, "Range"))
		st.add_child(changed(change.rows[1]) if change != null and change.rows.size() > 1 else rolled(chip(Icons.sword(), CT.num(u.dmg * grown), "InkBold", 30, "Damage"), Run.statRank(rl[1] if rl != null else 0)))
		st.add_child(chip(Icons.type(u.dt), u.dt, "InkBold", 30, CT.dmg_tip(u.dt)))
		st.add_child(chip(Icons.gust(), CT.num(u.spd), "InkBold", 30, "Speed"))
		st.add_child(chip(Icons.stopwatch(), CT.num(u.ivl) + "s", "InkBold", 30, CT.haste_tip(CT.num(u.ivl))))
		if hero:   # beside the unit, where another has its ability
			who.add_child(st)
			st.add_theme_constant_override("h_separation", 14)
		else: v.add_child(st)
	else:
		if def.kind == "aura":
			var k := float(def.get("supRoll", 1.0))   # (a bad roll is grey here, never red: the number has a plus)
			var gives := "[b][color=#%s]+%s[/color][/b]" % [RollMark.INK[clampi(Run.rollRank(def.get("roll")), 1, 5)].to_html(false), CT.pct1((Sim.supportMult(int(o.get("level", 1))) - 1) * k)]
			if change != null: gives = "%s → [b][color=#%s]%s[/color][/b]" % [change.rows[0].was, UpgradeView.ink(change.rows[0].way).to_html(false), change.rows[0].now]
			bb += "\n[color=#6b5638]Adjacent buildings: %s damage. Each level adds +%s damage and health.[/color]" % [gives, CT.pct1(GD.CFG.supportStep * (change.roll if change != null else k))]
		v.add_child(rich(bb, "InkRich"))
	# never on the card itself, where it read as the price in crowns (Evan, 2026-12-23)
	if o.get("gold", false):
		var g := hbox(6, [icon(load("res://godot/battle_ui/icons/coin.svg"), 22), label("Costs %s gold in battle" % CT.whole(def.cost), "InkSmall")])
		g.name = "GoldCost"
		v.add_child(g)
	if hero and o.get("gold", false) and not tight and on.is_empty() and trait_id == "":
		var what := label(Heroes.WHAT, "InkSmall", true)
		what.name = "HeroIs"
		v.add_child(what)
	if hero: v.add_child(Heroes.rows(def, int(o.get("level", 1)), 3 if tight else 7))
	var paths := CT.path_lines(def)
	if not paths.is_empty():
		v.add_child(paths_row(paths, stage))
	if str(o.get("extra", "")) != "":
		v.add_child(rich(o.extra, "InkRich"))
	if o.get("still", false):   # in a list a controller steps from sheet to sheet, and the one it is on moves
		v.focus_mode = Control.FOCUS_ALL
		v.focus_entered.connect(v.queue_redraw)
		v.focus_exited.connect(v.queue_redraw)
		v.draw.connect(func():
			if v.has_focus(): v.draw_style_box(Theme_.sbt("focus.png", 30, Vector4.ZERO, 9.0), Rect2(Vector2(-10, -8), v.size + Vector2(20, 16))))
	return v

# a sheet that is `over` too tall for its place, a step closer: its price beside the attack speed, then its lines nearer, then its unit smaller
static func closer(v: VBoxContainer, step: int, over: float) -> void:
	match step:
		0:
			if v.has_node("HeroIs"): v.get_node("HeroIs").queue_free()
			var g := v.get_node_or_null("GoldCost"); var st := v.get_node_or_null("Stats") as GridContainer
			if g != null and st != null and st.get_child_count() % st.columns:
				var c := g.get_child(1) as Label
				c.tooltip_text = c.text; c.mouse_filter = Control.MOUSE_FILTER_PASS
				c.text = c.text.trim_prefix("Costs ").trim_suffix(" in battle")
				v.remove_child(g); st.add_child(g)
		1: v.add_theme_constant_override("separation", mini(2, v.get_theme_constant("separation")))
		2:
			for s in v.find_children("*", "", true, false): if s is UnitStage: s.custom_minimum_size *= clampf((s.custom_minimum_size.y - over) / s.custom_minimum_size.y, 0.5, 1.0)

# the two upgrade paths side by side with "or" between them: only one can be picked
# (stage: the sheet's unit stage, which shows the path the mouse is over)
static func paths_row(paths: Array, stage: UnitStage = null) -> Control:
	var v := vbox(6)
	v.name = "Paths"
	v.add_child(label("Pick one at Lv %d" % int(GD.CFG.pathLevel), "InkSmall", true, HORIZONTAL_ALIGNMENT_CENTER))
	var h := hbox(8)
	for p in paths:
		if h.get_child_count():
			var o := label("or", "InkBold")
			o.size_flags_vertical = Control.SIZE_SHRINK_CENTER
			h.add_child(o)
		var b := vbox(4)
		var t := label(p[1], "InkBold", true, HORIZONTAL_ALIGNMENT_CENTER)
		t.add_theme_color_override("font_color", Color("#7a4a0e"))
		b.add_child(t)
		var grows := "Gets stronger until Lv %d." % p[4] if p[4] else ""
		b.add_child(rich(p[2] + (" [color=#6b5638]%s[/color]" % grows if grows else ""), "InkRich"))
		var box := PanelContainer.new()
		box.add_theme_stylebox_override("panel", path_box())
		box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		box.mouse_filter = Control.MOUSE_FILTER_PASS
		box.add_child(b)
		h.add_child(box)
		if stage != null:
			box.mouse_entered.connect(stage.show_path.bind(p[0]))
			box.mouse_exited.connect(func():
				if stage.trying == p[0]: stage.show_path(null))
	v.add_child(h)
	return v

static func path_box() -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = Color(1.0, 0.96, 0.84, 0.5)
	s.border_color = Color("#a47a30")
	s.set_border_width_all(2)
	s.set_corner_radius_all(8)
	s.content_margin_left = 12; s.content_margin_right = 12; s.content_margin_top = 8; s.content_margin_bottom = 12
	s.shadow_color = Color(0.2, 0.1, 0.0, 0.18); s.shadow_size = 3; s.shadow_offset = Vector2(0, 2)
	return s

# ---------- confirm-by-second-press buttons (selling, replacing a saved run) ----------
static func two_tap(b: Button, label_again: String, fn: Callable, secs := 6.0) -> void:
	var first := b.text
	var armed := [false]
	b.pressed.connect(func():
		if armed[0]:
			armed[0] = false
			b.text = first
			fn.call()
			return
		armed[0] = true
		b.text = label_again
		await b.get_tree().create_timer(secs).timeout
		if is_instance_valid(b) and armed[0]:
			armed[0] = false
			b.text = first)
