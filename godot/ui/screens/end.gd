# The end of a run: Run won or Run lost over the fallen tower, one line with the difficulty and what beat you, the battles won and lost,
# the floors climbed and crowns earned, the tower's upgrades and relics if there are any, and the Deck in pictures.
# Main menu or New run.
extends "res://godot/ui/core/screen.gd"

const CUI := preload("res://godot/ui/core/commander_ui.gd")
const Coop := preload("res://godot/run/coop.gd")
const TeamStrip := preload("res://godot/ui/core/team_strip.gd")

var _new: Button
var _down := 0   # how much lower the boards stand, when co-op's names need a row under the line

func music() -> String: return "victory" if main.run.get("result") == "won" else "defeat"

func enter(o := {}) -> void:
	var run: Dictionary = main.run
	var won: bool = run.get("result") == "won"
	var bt: Dictionary = run.get("battles", {"won": 0, "lost": 0})
	var foe = null
	for row in run.map.floors:
		for n in row:
			if n.type == "boss" and n.get("enemy") != null: foe = n.enemy.factions[0]
	main.stage.show_scene("end", {"won": won, "foe": foe}, "end%d%s" % [int(run.seed), won])
	main.save_run()   # a finished run removes the save
	var top := Kit.vbox(-8)
	top.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE)
	top.offset_top = 12; top.offset_bottom = 240
	var t := Kit.label("Run won" if won else "Run lost", "Title", false, HORIZONTAL_ALIGNMENT_CENTER)
	t.add_theme_font_size_override("font_size", 110)
	if not won: t.add_theme_color_override("font_color", Color("#e8a090"))
	top.add_child(t)
	var line := _line(run, won)
	if line != null: top.add_child(line)
	if line != null and main.coop != null: _down = 60
	add_child(top)
	if not Kit.calm():
		t.pivot_offset = Vector2(960, 60)
		t.scale = Vector2(1.4, 1.4); t.modulate.a = 0
		var tw := create_tween().set_parallel()
		tw.tween_property(t, "scale", Vector2.ONE, 0.5).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		tw.tween_property(t, "modulate:a", 1.0, 0.3)
	# the numbers, on a board at the left as tall as what is on it
	var v := Kit.vbox(18)
	_board(v, 60, 480, true)
	var led = Run.commander(run)
	if led != null:
		var who := Kit.label(led.name, "InkHeading", true)
		who.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		who.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		var row := Kit.hbox(18, [CUI.portrait(led, Vector2(104, 104), true), who])
		row.name = "Led"
		v.add_child(row)
	var g := GridContainer.new(); g.columns = 2
	g.add_theme_constant_override("h_separation", 50); g.add_theme_constant_override("v_separation", 12)
	for s in [["Battles won", str(int(bt.won))], ["Battles lost", str(int(bt.lost))], ["Floors climbed", str(run.visited.size())], ["Crowns earned", str(int(run.get("stats", {}).get("crownsEarned", 0)))]]:
		var c := Kit.vbox(0)
		c.custom_minimum_size.x = 180
		c.add_child(Kit.label(s[0], "InkSmall"))
		var val := Kit.label(s[1], "InkHeading")
		val.add_theme_font_size_override("font_size", 44)
		c.add_child(val)
		g.add_child(c)
	v.add_child(g)
	var tower: Dictionary = run.get("tower", {})
	var tb := Kit.hbox(24)
	if float(tower.get("hp", 0)) > 0: tb.add_child(Kit.chip(Icons.glyph("walls", Pal.INK, 80), "+%d" % int(tower.hp), "InkBold", 40, "Tower health"))
	if float(tower.get("dmg", 0)) > 0: tb.add_child(Kit.chip(Icons.glyph("arrows", Pal.INK, 80), "+%d" % int(tower.dmg), "InkBold", 40, "Tower damage"))
	if tb.get_child_count(): v.add_child(tb)
	if not run.relics.is_empty():
		var rr := HFlowContainer.new()
		rr.add_theme_constant_override("h_separation", 10); rr.add_theme_constant_override("v_separation", 10)
		for id in run.relics:
			rr.add_child(Kit.icon(Icons.relic(id, 96), 56, Run.describeRelic(id)))
		v.add_child(rr)
	# the Deck, on the right
	var ts: float = GameSettings.text_scale()
	var n: int = run.pool.size()
	var cols := 4 if n <= 16 else 5
	var pw := int((142 if cols == 4 else 116) * ts)   # wider with larger text, so no name breaks inside a word
	var rv := Kit.vbox(10)
	var deck_w := cols * (pw + 8) + 74
	_board(rv, 60, deck_w, false)
	rv.add_child(Kit.label("Inventory", "InkHeading"))
	var sc := ScrollContainer.new()
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	sc.custom_minimum_size.y = minf(ceilf(n / float(cols)) * (pw * 0.62 + 50 * ts + 8) - 8, 560 - _down)
	rv.add_child(sc)
	var pg := GridContainer.new(); pg.columns = cols
	pg.add_theme_constant_override("h_separation", 8); pg.add_theme_constant_override("v_separation", 8)
	pg.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sc.add_child(pg)
	for p in run.pool:
		var d = Run.defFor(p)
		var head: int = main.starts_at(p) - 1
		var c := Kit.vbox(0)
		c.tooltip_text = "%s, %s, %s" % [p.faction, p.element, d.rarity] + (", level %d" % (1 + head) if head else "")
		c.mouse_filter = Control.MOUSE_FILTER_PASS
		var pic := Kit.deck_pic(d, main.pictures.picture(d), int(pw * 0.62))
		c.add_child(pic)
		var nm := Kit.label(GD.DEF[p.id].name + (" Lv %d" % (1 + head) if head else ""), "InkSmall", true, HORIZONTAL_ALIGNMENT_CENTER)
		nm.custom_minimum_size = Vector2(pw, 50 * ts)
		c.add_child(nm)
		pg.add_child(c)
	if main.coop != null:   # co-op: the team's run, then out of the room
		var c: Dictionary = run.coop
		var team := Kit.hbox(28)
		team.name = "Team"; team.alignment = BoxContainer.ALIGNMENT_CENTER
		for i in c.names.size():
			var who := Kit.hbox(8, [TeamStrip.Ring.new(Coop.color(i), 30), Kit.label(str(c.names[i]), "Subhead")])
			if GD.commander(c.leaders[i]) != null: who.add_child(CUI.face(GD.commander(c.leaders[i]), 44))
			if c.away[i]: who.modulate.a = 0.55
			team.add_child(who)
		top.add_child(team)
		_new = Kit.btn("Leave the room", "gold", main.coop_leave, "main")
		_new.custom_minimum_size = Vector2(360, 76)
		action_bar([_new])
		return
	if int(o.get("opened", 0)) > 0: _opened(int(o.opened), deck_w)
	_new = Kit.btn("New run", "gold", main.start_new, "main")
	_new.custom_minimum_size = Vector2(300, 76)
	action_bar([Kit.btn("Main menu", "", main.to_title, "back"), _new])

# the difficulty (co-op has only the one) and, after a loss, what beat you in the last battle
func _line(run: Dictionary, won: bool) -> Control:
	var h := Kit.hbox(18)
	if main.coop == null:
		var tier: int = Run.tierOf(run)
		var t: Dictionary = Run.TIERS()[tier - 1] if tier else {"id": "normal", "name": "Normal"}
		h.add_child(Kit.chip(Icons.tier(t.id, 96), t.name, "Sub", 36, "Difficulty"))
	if not won and main.beaten != "":
		if h.get_child_count():
			var bar := ColorRect.new()
			bar.color = Color(Pal.GOLD_LIGHT, 0.5); bar.custom_minimum_size.x = 2
			h.add_child(bar)
		h.add_child(Kit.label(main.beaten, "Sub"))
	if h.get_child_count() == 0:
		h.free()
		return null
	var p := Kit.panel("Shade", h)
	p.name = "Line"
	p.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	return p

# beating the last boss on your highest tier: the next one, between the two boards (the deck's, deck_w wide, grows with the text)
func _opened(tier: int, deck_w: int) -> void:
	var t: Dictionary = Run.TIERS()[tier - 1]
	var v := Kit.vbox(12)
	v.add_child(Kit.label("Unlocked for %s" % CUI.short(Run.commander(main.run)), "Sub", false, HORIZONTAL_ALIGNMENT_CENTER))
	v.add_child(Kit.icon(Icons.tier(t.id, 256), 120))
	v.add_child(Kit.label("%s  %s" % [Icons.ROMAN[tier], t.name], "Subhead", true, HORIZONTAL_ALIGNMENT_CENTER))
	v.add_child(Kit.label(t.text, "Sub", true, HORIZONTAL_ALIGNMENT_CENTER))
	v.add_child(Kit.spacer(0, 8))
	var p := Kit.panel("DarkFrame", v)
	p.name = "Unlocked"
	p.custom_minimum_size.x = mini(480, 1920 - 60 - deck_w - 540 - 40)
	var mid := Kit.vbox(0, [p])
	p.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	mid.mouse_filter = Control.MOUSE_FILTER_IGNORE
	mid.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE)
	mid.offset_left = 540; mid.offset_right = -60 - deck_w; mid.offset_top = 330
	add_child(mid)
	if not Kit.calm():
		p.modulate.a = 0
		create_tween().tween_property(p, "modulate:a", 1.0, 0.5).set_delay(0.6)

# a parchment board at the left or right edge, below the title, as tall as its content
func _board(content: Control, edge: int, w: int, left: bool) -> void:
	var b := Kit.panel("Parchment", content)
	b.set_anchors_and_offsets_preset(Control.PRESET_TOP_LEFT if left else Control.PRESET_TOP_RIGHT)
	b.offset_top = 250 + _down
	if left:
		b.offset_left = edge; b.offset_right = edge + w
	else:
		b.offset_left = -edge - w; b.offset_right = -edge
	add_child(b)

func on_back() -> bool:
	main.to_title()
	return true

func default_focus() -> Control:
	return _new
