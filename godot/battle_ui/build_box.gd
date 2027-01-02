# The build phase's controls (Evan, 2026-12-24, of three redesigns: "One box"). battle_hud.gd says what can be pressed now
# (_build_commands) and what the selection's page holds; this puts them on the screen:
#   the hand    your cards in a row at the bottom, always there: picture, name, faction and element, price
#   the box     over the hand (the HUD's mid_panel with another frame): the page of what is selected, what the next level gives, and
#               the actions with their names. At the pick of a path the two paths stand there, each with its own Upgrade button
#   the tags    the gold mine's and the tower's level and price, on the field at them, wherever the camera goes
#   the corners the map with Last round over it, which opens that round's damage (damage_list.gd) in a list at the left edge, and Fight or
#               Ready
# Sizes are design pixels, scaled by UI.k; writing that has its least size in a small window gets the room it needs.
extends RefCounted

const Sim := preload("res://godot/sim/sim.gd")
const UI := preload("res://godot/battle_ui/ui_skin.gd")
const P := preload("res://godot/ui/theme/palette.gd")
const CT := preload("res://godot/ui/core/card_text.gd")
const DamageList := preload("res://godot/battle_ui/damage_list.gd")
const Widgets := preload("res://godot/battle_ui/hud_widgets.gd")

const MAP := Vector2(236, 168)
const CARD := Vector2(136, 142)
const GAP := 6.0
const RAISE := 12.0          # how far the card in hand is raised
const FIGHT := Vector2(228, 84)
const ACT := Vector2(92, 92)
const TEXT_W := 500.0        # the page's width in the box, for a building
const EDGE := 10.0
const BOX_ROOM := Vector2(1080, 140)   # where the box comes up over the hand, but for its widest pages
# where an entry goes -> how its button looks
const STYLE := {"hand": "card", "box": "act", "pathA": "wide", "pathB": "wide", "mine": "tag", "tower": "tag", "fight": "fight", "last": "wide", "close": "close", "back": "back"}

var hud
var hand: Control            # named Hand for the Guide
var acts: HBoxContainer
var gain: VBoxContainer
var gain_txt: RichTextLabel
var gain_lv: RichTextLabel
var gain_xp: Control           # a hero's: his experience toward it
var path_row: HBoxContainer
var paths := []              # the two path boxes: {box, name, text, host}
var tags := {}               # "mine", "tower" -> {panel, lv, host, name}
var corner: Control          # Fight or Ready
var closer: Control          # the box's X
var over_map: Control        # Last round
var last_pop: PanelContainer # and the list it opens
var last_list
var mid_x := 0.0
var _hand_top := 0.0
var _hand_w := 0.0
var _card := Vector2.ZERO

func _init(h, row: HBoxContainer) -> void:
	hud = h
	# in the box, right of the page
	path_row = HBoxContainer.new(); path_row.name = "PathBoxes"; path_row.add_theme_constant_override("separation", UI.px(8)); path_row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	for i in 2:
		if i: path_row.add_child(UI.label("or", 17, P.TEXT, "bold", 3))
		var b := UI.panel("cmd", Vector4(14, 9, 14, 11)); b.name = "PathBox" + ["A", "B"][i]; b.size_flags_vertical = Control.SIZE_EXPAND_FILL
		var v := VBoxContainer.new(); v.add_theme_constant_override("separation", UI.px(4)); v.mouse_filter = Control.MOUSE_FILTER_IGNORE; b.add_child(v)
		var t := UI.rich(16.5, Color("#f0cf85"), 3); var d := UI.rich(15, Color("#e6dcc6"), 2)
		for x in [t, d]: x.custom_minimum_size.x = UI.px(206); v.add_child(x)
		var host := CenterContainer.new(); host.size_flags_vertical = Control.SIZE_EXPAND | Control.SIZE_SHRINK_END; host.mouse_filter = Control.MOUSE_FILTER_IGNORE; v.add_child(host)
		path_row.add_child(b); paths.append({"box": b, "name": t, "text": d, "host": host})
	row.add_child(path_row)
	gain = VBoxContainer.new(); gain.name = "NextLevel"; gain.alignment = BoxContainer.ALIGNMENT_CENTER; gain.add_theme_constant_override("separation", UI.px(1)); gain.mouse_filter = Control.MOUSE_FILTER_IGNORE
	gain_lv = UI.rich(16.5, Color("#f0cf85"), 3); gain_lv.autowrap_mode = TextServer.AUTOWRAP_OFF; gain.add_child(gain_lv)
	gain_xp = Widgets.XpBar.new(); gain_xp.name = "Experience"; gain.add_child(gain_xp)
	gain_txt = UI.rich(16.5, P.TEXT, 3); gain_txt.autowrap_mode = TextServer.AUTOWRAP_OFF; gain.add_child(gain_txt)
	row.add_child(gain)
	acts = HBoxContainer.new(); acts.name = "Actions"; acts.add_theme_constant_override("separation", UI.px(8)); acts.mouse_filter = Control.MOUSE_FILTER_IGNORE
	acts.alignment = BoxContainer.ALIGNMENT_CENTER; row.add_child(acts)
	# the rest stands on its own
	hand = Control.new(); hand.name = "Hand"; hand.mouse_filter = Control.MOUSE_FILTER_IGNORE; hud.console.add_child(hand)
	corner = VBoxContainer.new(); corner.name = "Corner"; corner.mouse_filter = Control.MOUSE_FILTER_IGNORE; corner.alignment = BoxContainer.ALIGNMENT_END
	corner.add_theme_constant_override("separation", UI.px(8)); hud.console.add_child(corner)
	over_map = Control.new(); over_map.name = "OverMap"; over_map.mouse_filter = Control.MOUSE_FILTER_IGNORE; hud.console.add_child(over_map)
	closer = Control.new(); closer.name = "Closer"; closer.mouse_filter = Control.MOUSE_FILTER_IGNORE; hud.console.add_child(closer)
	for k in ["mine", "tower"]:
		var p := UI.panel("slab", Vector4(20, 5, 9, 6)); p.name = k.capitalize() + "Tag"
		var h2 := HBoxContainer.new(); h2.add_theme_constant_override("separation", UI.px(8)); h2.mouse_filter = Control.MOUSE_FILTER_IGNORE; p.add_child(h2)
		var n := UI.label("Gold mine" if k == "mine" else "Tower", 15.5, P.TEXT, "bold", 3); h2.add_child(n)
		var lv := UI.label("", 15, Color("#f0cf85"), "bold", 3); h2.add_child(lv)
		var plus := UI.label("", 15, P.TEXT, "bold", 3); plus.name = "Plus"; plus.visible = false; h2.add_child(plus)   # the income that the mine's next level adds
		if k == "tower": for t in hud.pick_icons(): h2.add_child(t)
		var host2 := HBoxContainer.new(); host2.add_theme_constant_override("separation", UI.px(5)); host2.mouse_filter = Control.MOUSE_FILTER_IGNORE; h2.add_child(host2)
		hud.root.add_child(p); hud.root.move_child(p, 0)   # under the floating lists and the box
		p.visible = false
		p.minimum_size_changed.connect(hud._relayout)
		tags[k] = {"panel": p, "lv": lv, "host": host2, "name": n, "plus": plus}
	last_pop = UI.panel("slab", Vector4(20, 10, 20, 12)); last_pop.name = "LastRound"; last_pop.visible = false; last_pop.mouse_filter = Control.MOUSE_FILTER_IGNORE
	last_list = DamageList.make(); last_list.custom_minimum_size = Vector2(UI.px(DamageList.LAST_W + (36.0 if UI.small() else 0.0)), UI.px(80)); last_pop.add_child(last_list)
	hud.root.add_child(last_pop); hud.root.move_child(last_pop, 0)
	last_list.tip_wanted.connect(func(row, text): hud._show_tip_for(row, text))
	last_list.tip_over.connect(func(row): hud._hide_tip_for(row))

# ---------- the buttons ----------
func place_for(at: String) -> Control:
	match at:
		"pathA": return paths[0].host
		"pathB": return paths[1].host
		"box": return acts
		"mine", "tower": return tags[at].host
		"fight": return corner
		"last": return over_map
		"close": return closer
	return hand

# a command button's parts, set for its place. inset: the chosen card's, whose gold frame shows round its roll's
func dress(b: Button, style: String, inset := 0) -> void:
	var size := {"card": _card, "act": _v(ACT), "tag": Vector2(UI.px(128), _bar_h()), "wide": Vector2(UI.px(188), _bar_h()), "back": Vector2(UI.px(250), _bar_h() * 1.3), "fight": _v(FIGHT), "close": _v(Vector2(32, 32))}[style] as Vector2
	var g: Control = b.get_node("Glyph"); var pic: Control = b.get_node("Pic"); var cap: RichTextLabel = b.get_node("Cap")
	var key: Label = b.get_node("Key"); var word: Label = b.get_node("Name")
	word.visible = style == "card" and word.text != ""
	b.get_node("Badge").visible = style == "card"
	cap.visible = style != "close"; key.visible = cap.visible
	var fs := UI.fs({"act": 15.5, "fight": 25.0, "card": 16.5}.get(style, 16.0))
	cap.add_theme_font_override("normal_font", UI.font("display" if style == "fight" else "bold"))
	for f in ["normal_font_size", "bold_font_size"]: cap.add_theme_font_size_override(f, fs)
	cap.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	var line: float = cap.get_theme_font("normal_font").get_height(fs)
	match style:
		"card":
			var foot := line + UI.px(7)
			var cw := size.x
			_put(cap, Rect2(0, size.y - foot - inset, cw, line))
			_name(word, Rect2(UI.px(5), 0, cw - UI.px(10), size.y - foot - inset))
			var top := UI.px(15)
			_put(pic, Rect2(UI.px(8), top, cw - UI.px(16), word.position.y - top + UI.px(4)))
			_put(g, Rect2(UI.px(8), top, cw - UI.px(16), size.y - foot - top - UI.px(14)))
			var paint := b.get_node_or_null("Paint") as Control
			if paint: paint.place(UI.px(5) + inset, word.position.y)
			var kin := b.get_node_or_null("Kin") as Control
			if kin: kin.reset_size(); kin.position = Vector2(cw - kin.get_combined_minimum_size().x - UI.px(9), UI.px(10) + inset)
			var found := b.get_node_or_null("TraitBadge") as Control   # under them, in the picture's corner
			if found: found.position = Vector2(cw - found.custom_minimum_size.x - UI.px(9), UI.px(33) + inset)
			var what := b.get_node_or_null("Role") as Control   # left, just over the name
			if what: _put(what, Rect2(UI.px(9), word.position.y - UI.px(18), UI.px(22), UI.px(22)))
			for k in 2:
				var ty := b.get_node_or_null(["DamageType", "ArmorType"][k]) as Control
				if ty: _put(ty, Rect2(UI.px(9) if k == 0 else cw - UI.px(27), size.y - foot - inset + (line - UI.px(18)) / 2.0, UI.px(18), UI.px(18)))
			var badge: Label = b.get_node("Badge"); badge.set_anchors_preset(Control.PRESET_TOP_LEFT); badge.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
			badge.size = Vector2.ZERO; badge.position = Vector2(UI.px(11), UI.px(24) + inset)
			key.position.x = UI.px(11)
		"act":
			var two := cap.text.contains("\n")
			var h := line * (2 if two else 1)
			var gs := minf(UI.px(34), size.y - h - UI.px(16))
			var y := (size.y - h - gs) / 2.0
			_put(g, Rect2((size.x - gs) / 2.0, y, gs, gs)); _put(pic, g.get_rect())
			_put(cap, Rect2(0, y + gs, size.x, h))
			key.position = Vector2(UI.px(9), UI.px(6))
		"tag", "wide", "back", "fight":
			var gs := minf(size.y * (0.52 if style == "fight" else 0.56), UI.px(40))
			var shown: bool = g.kind != "" or pic.texture != null
			_fit(cap, size.x - UI.px(24) - (gs + UI.px(4) if shown else 0.0) - (UI.px(26) if key.text != "" and style != "fight" else 0))
			var tw: float = cap.get_content_width()
			var kw: float = 0.0 if key.text == "" or style == "fight" else key.get_minimum_size().x + UI.px(6)
			var x: float = (size.x - tw - kw - (gs + UI.px(4) if shown else 0.0)) / 2.0
			_put(g, Rect2(x, (size.y - gs) / 2.0, gs, gs)); _put(pic, g.get_rect())
			if shown: x += gs + UI.px(4)
			_put(cap, Rect2(x, 0, tw, size.y))
			key.position = Vector2(UI.px(12), UI.px(8)) if style == "fight" else Vector2(x + tw + UI.px(6), (size.y - key.get_minimum_size().y) / 2.0)
		"close":
			_put(g, Rect2(Vector2.ONE * UI.px(8), size - Vector2.ONE * UI.px(16)))
	b.set_meta("style", style)
	b.custom_minimum_size = size; b.size = size

func _v(d: Vector2) -> Vector2: return Vector2(UI.px(d.x), UI.px(d.y))
func _bar_h() -> float: return maxf(UI.px(38), UI.font("bold").get_height(UI.fs(16)) + UI.px(12))

func _put(c: Control, r: Rect2) -> void:
	c.set_anchors_preset(Control.PRESET_TOP_LEFT)
	c.position = r.position; c.size = r.size

# a card's name over its price, on two lines at most and smaller where it needs to be. In a small window it can't get smaller: there a
# longest word that is still too wide for its card is set a little narrower
func _name(l: Label, room: Rect2) -> void:
	room = room.grow_individual(-UI.px(2), 0, -UI.px(2), 0)   # for the writing's dark edge
	var f: Font = UI.font("bold"); var fs := UI.fs(14.5); var least := UI.fs(9.0)
	var longest := func(g: Font, size: int) -> float: return Array(l.text.split(" ")).map(func(w): return g.get_string_size(w, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x).max()
	while fs > least and (longest.call(f, fs) > room.size.x or f.get_multiline_string_size(l.text, HORIZONTAL_ALIGNMENT_CENTER, room.size.x, fs).y > f.get_height(fs) * 2.2): fs -= 1
	if longest.call(f, fs) > room.size.x:
		var v := FontVariation.new(); v.base_font = f
		v.variation_transform = Transform2D(Vector2((room.size.x - 1) / longest.call(f, fs), 0), Vector2(0, 1), Vector2.ZERO)
		f = v
		for k in 4:   # narrower letters can keep the room they had: close them up until the word fits
			if longest.call(f, fs) <= room.size.x: break
			v.spacing_glyph = -k - 1
	l.add_theme_font_override("font", f)
	l.add_theme_font_size_override("font_size", fs)
	l.clip_text = false   # the edge of a word that just fits
	var h := f.get_multiline_string_size(l.text, HORIZONTAL_ALIGNMENT_CENTER, room.size.x, fs).y
	_put(l, Rect2(room.position.x, room.end.y - h, room.size.x, h))

func _fit(cap: RichTextLabel, room: float) -> void:
	var fs: int = cap.get_theme_font_size("normal_font_size"); var least := UI.fs(9.0)
	while fs > least and cap.get_content_width() > room:
		fs -= 1
		for f in ["normal_font_size", "bold_font_size"]: cap.add_theme_font_size_override(f, fs)

# the mine's tag leaves the word "income" to its tooltip where it would be too wide to touch the mine and stay off your tiles
func short_mine() -> bool: return UI.text_k >= 1.3 or hud.ctl.players() > 1

# after the buttons have their places: their order in the box, and the tags' words
func arrange(cmds: Array) -> void:
	var n := 0
	for e in cmds: if e != null and e.at == "box": acts.move_child(e.btn, n); e.btn.size_flags_vertical = Control.SIZE_SHRINK_CENTER; n += 1
	acts.visible = n > 0
	var s = hud.ctl.side()
	tags.tower.panel.visible = true
	tags.mine.panel.visible = hud.ctl.at < 0 or 2 * hud.ctl.at == hud.ctl.me   # close to a teammate's base it would read as theirs
	tags.mine.lv.text = "" if s.twists.has("veins") else "Lv %d" % s.mine
	tags.mine.lv.visible = tags.mine.lv.text != ""
	tags.mine.plus.visible = Sim.mineCost(s) != null
	if tags.mine.plus.visible: tags.mine.plus.text = ("+%d" if short_mine() else "+%d income") % roundi(Sim.mineGain(s))
	tags.tower.lv.text = ("Your Lv %d" if hud.ctl.players() > 1 else "Lv %d") % s.towerLvl   # the team's tower, everyone's own level

	_ways(cmds)

# where a controller's focus goes next, where the nearest button isn't the one to expect: along the hand to the mine at its left end and
# Fight at its right, from Fight up to the tower; and down from the box to the cards
func _ways(cmds: Array) -> void:
	var at := func(k: String) -> Array: return cmds.filter(func(e): return e != null and e.at == k and e.btn.is_inside_tree()).map(func(e): return e.btn)
	var cards: Array = at.call("hand") + at.call("back")
	var fight: Array = at.call("fight"); var mine: Array = at.call("mine"); var was: Array = at.call("last"); var tower: Array = at.call("tower")
	for e in cmds: if e != null: for s in 4: e.btn.set_focus_neighbor(s, NodePath())
	var go := func(a: Array, i: int, side: int, b: Array, j: int): if a.size() and b.size(): a[i].set_focus_neighbor(side, a[i].get_path_to(b[j]))
	go.call(cards, 0, SIDE_LEFT, mine, 0); go.call(mine, 0, SIDE_RIGHT, cards, 0); go.call(mine, 0, SIDE_BOTTOM, cards, 0)
	go.call(mine if mine.size() else cards, 0, SIDE_LEFT, was, 0); go.call(was, 0, SIDE_RIGHT, mine if mine.size() else cards, 0); go.call(was, 0, SIDE_BOTTOM, cards, 0)
	go.call(cards, -1, SIDE_RIGHT, fight, 0); go.call(fight, 0, SIDE_LEFT, cards, -1)
	go.call(fight, 0, SIDE_TOP, tower, 0)
	for i in tower.size(): go.call(tower, i, SIDE_BOTTOM, fight, 0)
	var live := actions(cmds)
	for i in live.size(): go.call(live, i, SIDE_BOTTOM, cards, mini(cards.size() - 1, cards.size() / 2 + i))

# the box's own buttons that can be pressed
func actions(cmds: Array) -> Array:
	return cmds.filter(func(e): return e != null and e.at in ["pathA", "pathB", "box"] and e.enabled and e.btn.is_inside_tree()).map(func(e): return e.btn)

# up from one of the hand's or the box's buttons: a card leads to the box while it has something to press, else the way is back to the board
func up_from(b: Control, cmds: Array) -> Control:
	return actions(cmds)[0] if hand.is_ancestor_of(b) and actions(cmds).size() else null
func is_low(b: Control) -> bool:
	return hand.is_ancestor_of(b) or acts.is_ancestor_of(b) or path_row.is_ancestor_of(b)

# ---------- the box ----------
var _page := ""
func show_page(mode: String) -> void:
	_page = mode if hud.building() else ""
	var sp: Dictionary = hud.ctl.strip() if _page == "details" else {}
	var pick: bool = sp.get("mode") == "building" and (sp.pending or sp.at_pick) and not hud.ctl.looking()
	path_row.visible = pick
	gain.visible = sp.get("mode") == "building" and not pick and not hud.ctl.looking()
	closer.visible = _page != "" and _page != "none"
	if _page == "": acts.visible = false
	if gain.visible:
		gain_lv.text = "[b]Lv %d[/b]" % (hud.ctl.building(hud.ctl.sel_uid).level + 1)
		gain_xp.show_for(hud.ctl.side(), hud.ctl.building(hud.ctl.sel_uid).def)
		var learns: Dictionary = hud.ctl.next_ability()
		gain_txt.text = hud.ctl.next_level().replace("   ", "\n") + ("" if learns.is_empty() else "\n[b][color=#f0cf85]+ %s[/color][/b]" % learns.name)
	if pick:
		var ps: Array = CT.path_lines(hud.ctl.info_def())
		for i in 2: paths[i].name.text = "[b]%s[/b]" % ps[i][1]; paths[i].text.text = ps[i][2]

# the last round's damage, both sides: open from the start, and open or closed until the button is pressed again
func toggle_last() -> void:
	hud.ctl.last_open = not hud.ctl.last_open
	hud.ctl.save_prefs()
	hud.refresh()

func show_last() -> void:
	last_pop.visible = hud.ctl.last_open and DamageList.has_last(hud.ctl)
	if last_pop.visible: last_list.refresh(hud.ctl, hud.shots, hud.pad_mode, true)

# ---------- where everything stands ----------
func layout(vs: Vector2, build: bool) -> void:
	for c in [hand, corner, closer, over_map]: c.visible = build
	if not build:
		for k in tags: tags[k].panel.visible = false
		for c in [path_row, gain, acts, last_pop]: c.visible = false
		if hud._shown == "damage": _frame("slab", Vector4(24, 10, 24, 12))
		else: _frame("console_mid", Vector4(36, 24, 36, 18))
		hud.mid_text.custom_minimum_size = Vector2.ZERO
		hud.mid_text.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		return
	var m := UI.px(EDGE)
	# the hand: between the map and Fight, in the screen's middle while it fits there
	var btns: Array = hud._cmds.filter(func(e): return e != null and e.at == "hand")
	var back: Array = hud._cmds.filter(func(e): return e != null and e.at == "back")
	var left := UI.px(MAP.x + 8); var right := vs.x - UI.px(FIGHT.x) - m - UI.px(10)
	var gap := UI.px(GAP)
	var cw := minf(UI.px(CARD.x), floorf((right - left + gap) / maxf(1, btns.size()) - gap))
	var ch := float(UI.px(CARD.y)) + (UI.px(12) if UI.small() else 0)
	if _card != Vector2(cw, ch):
		_card = Vector2(cw, ch)
		for e in btns: dress(e.btn, "card", UI.px(4) if e.get("sel", false) else 0)
	_hand_w = btns.size() * (cw + gap) - gap
	var x := clampf(vs.x / 2.0 - _hand_w / 2.0, left, maxf(left, right - _hand_w))
	mid_x = vs.x / 2.0
	var y := vs.y - ch - m
	hand.position = Vector2(x, y); hand.size = Vector2(maxf(0.0, _hand_w), ch)
	for i in btns.size(): btns[i].btn.position = Vector2(i * (cw + gap), -UI.px(RAISE) if btns[i].get("sel", false) else 0)
	hud.tag_cards()
	_hand_top = y - maxf(UI.px(RAISE + 6), hud.tags_h + UI.px(1)) if btns.size() or back.is_empty() else vs.y - m
	for e in back:
		hand.size = e.btn.size; hand.position = Vector2(mid_x - hand.size.x / 2.0, vs.y - hand.size.y - m)
		e.btn.position = Vector2.ZERO; _hand_top = hand.position.y - UI.px(8)
	corner.reset_size()
	corner.position = vs - corner.size - Vector2(m, m)
	# the box over it, as high as its page needs
	var page: Control = {"details": hud.details, "unit": hud.unit_card, "tower": hud.tower_pick}.get(_page)
	if hud.mid_panel.visible and page != null:
		_frame("slab", Vector4(28, 12, 24, 14))
		var w := TEXT_W
		if _page == "tower":
			var n: int = hud.tower_picks().size()
			w = minf((1010.0 if n < 8 else 126.0 * n) if not hud.ctl.picking_tame() else 336.0 * n, vs.x / UI.k - (260.0 if n < 8 else 180.0))   # Fenja's one or two stay as wide as of three
		elif path_row.visible: w = 390.0
		elif not gain.visible: w = 540.0
		if UI.small() and not path_row.visible and _page != "tower": w += 90.0   # larger writing there, and more room beside the box
		hud.mid_text.size_flags_horizontal = Control.SIZE_FILL
		var need: float = UI.px((112.0 if not UI.small() else 126.0) + 130.0 * maxf(0.0, UI.text_k - 1.0)) if _page == "tower" else page.get_combined_minimum_size().y
		hud.mid_text.custom_minimum_size = Vector2(UI.px(w), need)
		hud.mid_panel.reset_size()
		hud.mid_panel.position = Vector2(roundf(mid_x - hud.mid_panel.size.x / 2.0), _hand_top - hud.mid_panel.size.y)
		closer.position = hud.mid_panel.position + Vector2(hud.mid_panel.size.x - UI.px(20), -UI.px(12))
	# Last round over the map, and its list from there up, as far as the bonuses. In a small window the box reaches that far to the left:
	# there the list stands over where the box comes up, so that it doesn't jump as it does
	over_map.position = Vector2(m, hud.map_panel.position.y - _bar_h() - UI.px(6))
	if last_pop.visible:
		var pads: Vector2 = last_pop.get_theme_stylebox("panel").get_minimum_size()
		var from: float = hud.bonuses.position.y + (hud.bonuses.get_combined_minimum_size().y + UI.px(6) if hud.bonuses.visible else 0.0)
		var to: float = over_map.position.y
		var end: float = m + last_list.custom_minimum_size.x + pads.x + UI.px(4)
		if UI.small() and end > mid_x - UI.px(BOX_ROOM.x / 2.0): to = minf(to, _hand_top - UI.px(BOX_ROOM.y))
		if hud.mid_panel.visible and end > hud.mid_panel.position.x: to = minf(to, hud.mid_panel.position.y)
		to -= UI.px(6)
		last_list.fit(to - from - pads.y)
		last_pop.reset_size()
		last_pop.position = Vector2(m, to - last_pop.size.y)
	follow()

func _frame(kind: String, pad: Vector4) -> void:
	if hud.mid_panel.get_meta("frame", "console_mid") == kind: return
	hud.mid_panel.set_meta("frame", kind)
	hud.mid_panel.add_theme_stylebox_override("panel", UI.box(kind, "", pad))

# the top of what stands over the bottom of the screen
func top() -> float:
	return hud.mid_panel.position.y if hud.mid_panel.visible else _hand_top

# a tooltip over what it is about, clear of the box when that is what it is about
func tip_at(c: Control, size: Vector2, vs: Vector2, m: float) -> Vector2:
	var r := c.get_global_rect()
	if last_pop.is_ancestor_of(c):   # beside the list
		return Vector2(last_pop.position.x + last_pop.size.x + UI.px(6), clampf(r.position.y - UI.px(8), m, vs.y - size.y - m))
	var y := r.position.y - size.y - UI.px(6)
	if hud.mid_panel.is_ancestor_of(c) or closer.is_ancestor_of(c): y = hud.mid_panel.position.y - size.y - UI.px(4)
	if hud.tower_pick.is_ancestor_of(c) and hud.prompt_lbl.text != "": y = minf(y, hud.prompt_lbl.position.y - size.y - UI.px(4))   # over a controller's prompts
	if y < m: y = minf(r.end.y + UI.px(6), vs.y - size.y - m)
	return Vector2(clampf(r.get_center().x - size.x / 2.0, m, maxf(m, vs.x - size.x - m)), maxf(m, y))

# ---------- the tags on the field ----------
var _seen := []
# every frame: at the mine and the tower as the camera shows them, off your tiles and clear of the HUD; at the screen's edge while
# what they belong to is out of view, so that both can always be bought
func follow() -> void:
	if not hud.building() or not tags.tower.panel.visible or hud.view == null or hud.board == null: return
	var cam: Camera3D = hud.view.camera
	if cam.global_position.y < 1.0: return   # not placed yet
	var vs: Vector2 = hud.root.size
	var solid := [Rect2(vs.x / 2.0 - UI.px(BOX_ROOM.x / 2.0), _hand_top - UI.px(BOX_ROOM.y), UI.px(BOX_ROOM.x), UI.px(BOX_ROOM.y))]   # so that they don't jump as it does
	for c in [hud.map_panel, hud.mid_panel, corner, over_map.get_child(0) if over_map.get_child_count() else over_map, last_pop, hud.gold_panel, hud.partners, hud.scouting, hud.bonuses, hud.tower_you, hud.tower_foe, hud.foe_gold, hud.quit_btn, hud.root.get_node("RoundPlaque"), hud.twist_chips, hud.last_chip, hud.overtime_chip, hud.strip_panel, hud.prompt_lbl]:
		if c.is_visible_in_tree() and c.size.x > 1: solid.append(c.get_global_rect())
	solid.append(Rect2(hand.position.x, _hand_top, hand.size.x, vs.y))
	solid.append_array(hud.names.places())
	var now := [cam.global_transform, cam.fov, solid, tags.mine.panel.size, tags.tower.panel.size, hud.ctl.side().mine]
	if now == _seen: return
	_seen = now
	var tiles: Array = hud.board.tiles_on(cam); var bases := []
	for b in hud.view.get_children().filter(func(n): return n.has_method("outline")):
		bases.append_array([b.outline(cam, 0.45), b.outline(cam)] + ([b.mine_outline(cam)] if b != hud.board else []))
	for k in ["mine", "tower"]:
		var p: Control = tags[k].panel
		p.reset_size()
		var own: Vector2 = hud.board.span(cam) if hud.ctl.players() > 1 else Vector2(-INF, INF)
		var close: Variant = _at_mine(hud.board.mine_outline(cam), hud.board.mine_screen(cam), bases, own, p.size, vs, solid.slice(1), solid[0], tiles) if k == "mine" else _over_base(hud.board.outline(cam), hud.board.tower_box(cam).get_center().x, own, p.size, vs, solid) if hud.ctl.players() > 1 else null
		if close != null: p.position = close.round()
		else: p.position = _beside(hud.board.mine_box(cam) if k == "mine" else hud.board.tower_box(cam), p.size, vs, solid, tiles, k == "mine", own).round()
		solid.append(p.get_rect())

# the gold mine's tag touches the mine (Evan, 2026-12-26: "Move the gold mine level menu closer to the gold mine"): on top of it, where
# neither the box nor the last round's list comes up, else under its door or at a side, sliding along its outline to where nothing of the
# HUD or your base is under the tag. Close up, with a part of the mine out of view, it may stand on the mine itself rather than on your
# buildings. mid: the mine's middle on the screen; bases: the bases' outlines there, with their walls and
# without, and the teammates' mines; own: from where to where across it your base stands. null: no room there but on
# your tiles, or the mine is out of view
func _at_mine(shape: PackedVector2Array, mid: Vector2, bases: Array, own: Vector2, size: Vector2, vs: Vector2, solid: Array, box_room: Rect2, tiles: Array) -> Variant:
	var m := float(UI.px(EDGE)); var screen := Rect2(Vector2(m, m), vs - Vector2(m, m) * 2.0)
	if shape.is_empty(): return null
	var a := Rect2(shape[0], Vector2.ZERO)
	for v in shape: a = a.expand(v)
	if not a.intersects(screen): return null
	var gap := float(UI.px(3)); var best: Variant = null; var least := INF
	for spot in ["over", "under", "left", "right", "on"]:
		var flat: bool = spot in ["over", "under"]   # those slide sideways, the others up and down
		var far := (a.size.x if flat else a.size.y) / 2.0
		for i in range(-12, 13):
			var off := far * i / 12.0
			var at := mid - size / 2.0 + (Vector2(off, 0) if flat else Vector2(0, off))
			var span := _reach(shape, at.x if flat else at.y, (at.x + size.x) if flat else (at.y + size.y), flat)
			if span == Vector2.INF: continue
			match spot:
				"over": at.y = span.x - gap - size.y
				"under": at.y = span.y + gap
				"left": at.x = span.x - gap - size.x
				"right": at.x = span.y + gap
				"on": at.x = clampf(at.x, screen.position.x, maxf(screen.position.x, screen.end.x - size.x))
			for tuck in ([0.0, 0.5, 1.0] if spot == "under" else [0.0]):   # over the rails before its door, where the box comes up close under it
				var r := Rect2(at - Vector2(0, tuck * minf(a.size.y * 0.12, size.y * 0.5)), size)
				var cost: float = UI.px({"over": 0.0, "under": 15.0, "left": 40.0, "right": 40.0, "on": 200.0}[spot]) + absf(off) + UI.px(12) * tuck
				if cost >= least or not screen.encloses(r) or _first(r, solid) != null: continue
				cost += 2.0 * maxf(0.0, maxf(own.x - r.position.x, r.end.x - own.y) - UI.px(90))   # far before a teammate's base it would read as theirs
				if r.intersects(box_room): cost += UI.px(150)   # it would have to go when the box comes up
				var ring := PackedVector2Array([r.position, Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y)])
				for b in bases: if b.size() and Geometry2D.intersect_polygons(b, ring).size(): cost += UI.px(120)
				if cost < least and not tiles.any(func(t): return r.grow(UI.px(6)).has_point(t)): least = cost; best = r.position
	return best

# co-op: the tower's tag on the far wall of your own base, over its tiles, as near the tower as the HUD leaves room. Under the tower, where it goes
# in solo, it would lie over a teammate's base. null: no room there
func _over_base(tiles: PackedVector2Array, to: float, own: Vector2, size: Vector2, vs: Vector2, solid: Array) -> Variant:
	var screen := Rect2(Vector2.ZERO, vs).grow(-UI.px(EDGE)); var best: Variant = null
	if tiles.is_empty(): return null
	var top := INF
	for v in tiles: top = minf(top, v.y)
	for i in 13:
		var r := Rect2(lerpf(own.x, maxf(own.x, own.y - size.x), i / 12.0), top - size.y - UI.px(2), size.x, size.y)
		if screen.encloses(r) and _first(r, solid) == null and (best == null or absf(r.get_center().x - to) < absf(best.x + size.x / 2.0 - to)): best = r.position
	return best

# how far a shape on the screen reaches between two lines: its least and its greatest y between two x (flat), or x between two y
func _reach(shape: PackedVector2Array, from: float, to: float, flat: bool) -> Vector2:
	var out := Vector2(INF, -INF)
	for i in shape.size():
		var p := shape[i]; var q := shape[(i + 1) % shape.size()]
		if not flat: p = Vector2(p.y, p.x); q = Vector2(q.y, q.x)
		if p.x > q.x: var w := p; p = q; q = w
		if q.x < from or p.x > to: continue
		for x in [maxf(from, p.x), minf(to, q.x)]:
			var y := p.y if is_equal_approx(p.x, q.x) else lerpf(p.y, q.y, (x - p.x) / (q.x - p.x))
			out = Vector2(minf(out.x, y), maxf(out.y, y))
	return out if out.x <= out.y else Vector2.INF

# the spot for a tag of this size by what covers a on the screen: under it, else at a side or over it; own: from where to where it is your base's
func _beside(a: Rect2, size: Vector2, vs: Vector2, solid: Array, tiles: Array, left_first: bool, own := Vector2(-INF, INF)) -> Vector2:
	var m := float(UI.px(EDGE)); var gap := float(UI.px(4))
	var screen := Rect2(Vector2(m, m), vs - size - Vector2(m, m) * 2.0)
	var c := a.get_center()
	var best := Vector2.ZERO; var least := INF
	var spots := [Vector2(c.x - size.x / 2.0, a.end.y + gap), Vector2(a.position.x - size.x - gap, c.y - size.y / 2.0), Vector2(a.end.x + gap, c.y - size.y / 2.0), Vector2(c.x - size.x / 2.0, a.position.y - size.y - gap),
			Vector2(c.x - size.x / 2.0, a.end.y - size.y * 1.5), c - size / 2.0]
	if left_first: spots.push_front(spots.pop_at(1))   # the box doesn't come up over it there
	for i in spots.size():
		var q: Vector2 = spots[i]
		if own.y - own.x > size.x and own.y < INF: q.x = clampf(q.x, own.x, own.y - size.x)   # before a teammate's base it would read as theirs
		for way in [-1, 1]:   # what stands there already is passed upwards or downwards
			var at: Vector2 = q.clamp(screen.position, screen.end)
			for step in 5:
				var hit: Variant = _first(Rect2(at, size), solid)
				if hit == null: break
				at.y = clampf(hit.position.y - size.y - gap if way < 0 else hit.end.y + gap, screen.position.y, screen.end.y)
			var cost := UI.px(24) * float(i) + at.distance_to(q)   # the first spots rather
			for x in solid: if x.intersects(Rect2(at, size)): cost += 4000.0
			cost += 4.0 * (maxf(0.0, own.x - at.x) + maxf(0.0, at.x + size.x - own.y))
			for t in tiles: if Rect2(at, size).grow(UI.px(6)).has_point(t): cost += 400.0
			if cost < least - 1.0: least = cost; best = at
	return best

func _first(r: Rect2, solid: Array):
	for s in solid: if s.intersects(r): return s
	return null
