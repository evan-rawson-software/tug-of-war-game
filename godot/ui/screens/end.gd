# The end of a run: Run won or Run lost over the fallen tower, one line with the difficulty and what beat you, the battles won and lost,
# the floors climbed and crowns earned, the tower's upgrades and relics if there are any, and the Deck in pictures.
# An Endless run always ends in a loss, so its title is the floor it reached, with "New best!" or the best one under it, and its board has the
# bosses beaten and the boons instead of the floors.
# Main menu or New run, and after a win Continue in Endless (Evan, 2026-12-31: "Once a run is won, allow them to continue the run in endless
# mode"; Run.goOn): the win is counted by then, and the run stays saved until another begins. In co-op the team goes on once everyone still
# here has pressed it, and not once one has pressed Play again. In co-op Play again takes you back to the room with whoever else wants to (Evan, 2026-12-24: "Yes, add the button"):
# everyone presses it for themselves, a tick stands by those who have, and the button counts them. The ticks and the count are
# Endless's until somebody has.
extends "res://godot/ui/core/screen.gd"

const RelicFrame := preload("res://godot/ui/core/relic_frame.gd")
const CUI := preload("res://godot/ui/core/commander_ui.gd")
const Coop := preload("res://godot/run/coop.gd")
const TeamStrip := preload("res://godot/ui/core/team_strip.gd")
const BoonUI := preload("res://godot/ui/core/boon_ui.gd")

var _new: Button
var _again: Button
var _bar: Control
var _shows := []   # what the bar is for: [the room is still there, the run can go on]
var _team: HBoxContainer    # co-op: the players' names under the line
var _down := 0   # how much lower the boards stand, when co-op's names need a row under the line

func music() -> String: return "victory" if main.run.get("result") == "won" else "defeat"

func enter(o := {}) -> void:
	var run: Dictionary = main.run
	var won: bool = run.get("result") == "won"
	var endless := Run.endless(run)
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
	var t := Kit.label("Floor %d" % Run.floorsReached(run) if endless else ("Run won" if won else "Run lost"), "Title", false, HORIZONTAL_ALIGNMENT_CENTER)
	t.add_theme_font_size_override("font_size", 110)
	if not won and not endless: t.add_theme_color_override("font_color", Color("#e8a090"))
	top.add_child(t)
	var line := _line(run, won)
	if line != null: top.add_child(line)
	if line != null and run.get("coop") != null: _down = int(60 * GameSettings.text_scale() ** 2)
	add_child(top)
	if not Kit.calm() and not again:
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
	for s in [["Battles won", str(int(bt.won))], ["Battles lost", str(int(bt.lost))], ["Bosses beaten", str(int(run.get("stats", {}).get("bosses", 0)))] if endless else ["Floors climbed", str(run.visited.size())],
			["Crowns earned", str(int(run.get("stats", {}).get("crownsEarned", 0)))]]:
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
	else: tb.free()
	var boons := BoonUI.owned(run)
	if not boons.is_empty():
		var bb := Kit.hbox(24)
		bb.name = "Boons"
		for id in boons:
			var pic := Kit.icon(Icons.boon(id, 96), 62, "%s: %s" % [Run.BOON(id).name, BoonUI.text(id, BoonUI.have(run, id))])
			BoonUI.count(pic, BoonUI.have(run, id), 22)
			bb.add_child(pic)
		v.add_child(bb)
	if not run.relics.is_empty():
		var rr := HFlowContainer.new()
		var few: bool = run.relics.size() <= 21   # an Endless run can end with all of them: they still fit under larger text
		for sep in ["h_separation", "v_separation"]: rr.add_theme_constant_override(sep, 10 if few else 6)
		for id in run.relics:
			rr.add_child(RelicFrame.token(id, 56 if few else int(40 / GameSettings.text_scale()), Run.describeRelic(id)))
		v.add_child(rr)
	# the Deck, on the right
	var ts: float = GameSettings.text_scale()
	var n: int = run.pool.size()
	var cols := 4 if n <= 16 else 5
	var pw := int((142 if cols == 4 else 116) * ts)   # wider with larger text, so no name breaks inside a word
	var rv := Kit.vbox(10)
	var deck_w := cols * (pw + 8) + 74
	_board(rv, 60, deck_w, false)
	rv.add_child(Kit.label("Deck", "InkHeading"))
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
		var nm := Kit.label(GD.DEF[p.id].name + (" Lv\u00a0%d" % (1 + head) if head else ""), "InkSmall", true, HORIZONTAL_ALIGNMENT_CENTER)
		nm.custom_minimum_size = Vector2(pw, 50 * ts)
		c.add_child(nm)
		pg.add_child(c)
	if run.get("coop") != null:   # co-op: the team's run, then another one together
		_team = Kit.hbox(28)
		_team.name = "Team"; _team.alignment = BoxContainer.ALIGNMENT_CENTER
		var plate := Kit.panel("Shade", _team)   # the names stay readable over any sky
		plate.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		top.add_child(plate)
		if main.coop != null: main.coop.lobby_changed.connect(refresh_team)
		refresh_team()
		return
	if int(o.get("opened", 0)) > 0: _opened(int(o.opened), deck_w)
	var on: bool = Run.canGoOn(run)
	var next := Kit.btn("New run", "" if on else "gold", main.start_new, "" if on else "main")
	next.custom_minimum_size = Vector2(300, 76)
	_new = _go_on() if on else next
	action_bar([Kit.btn("Main menu", "", main.to_title, "back"), next] + ([_new] if on else []))

func _go_on() -> Button:
	var b := Kit.btn("Continue in Endless", "gold", main.go_on, "main")
	b.name = "GoOn"
	b.tooltip_text = Run.ENDLESS().text
	b.custom_minimum_size = Vector2(420, 76)
	return b

# who is still here and who plays again: news of it comes while the screen is up
func refresh_team() -> void:
	if _team == null or main.run.get("coop") == null: return   # on its way out
	var c: Dictionary = main.run.coop
	var here: bool = main.coop != null   # false once the host is gone
	var now: Dictionary = main.coop.after_run() if here else {"left": range(c.n).map(func(i): return i != c.me), "back": range(c.n).map(func(_i): return false)}
	var on: bool = here and main.coop.can_go_on()
	for x in _team.get_children(): _team.remove_child(x); x.queue_free()
	for i in c.names.size():
		var who := Kit.hbox(8, [TeamStrip.Ring.new(Coop.color(i), 30), Kit.label(str(c.names[i]), "Subhead")])
		who.name = "Player%d" % i
		if GD.commander(c.leaders[i]) != null: who.add_child(CUI.face(GD.commander(c.leaders[i]), 44))
		if now.left[i]: who.modulate.a = 0.55
		elif on and c.more[i]: _wants(who, Icons.loop(96), "Wants to continue")
		elif now.back[i]: _wants(who, Icons.glyph("reroll", Pal.GOLD_LIGHT, 80), "Wants to play again")
		_team.add_child(who)
	var ended := range(c.n).filter(func(i): return here and i != c.me and now.back[i])
	if Run.canGoOn(main.run) and not on and ended.size():   # why Continue in Endless is grey
		var why := Kit.label("%s chose Play again" % c.names[ended[0]], "Sub")
		why.name = "Ended"
		_team.add_child(why)
	var f := get_viewport().gui_get_focus_owner() if is_inside_tree() else null
	var had: bool = _bar != null and f != null and _bar.is_ancestor_of(f)
	var shows := [here, on]
	var old := _bar != null and shows == _shows
	if _bar != null and not old: remove_child(_bar); _bar.queue_free(); _bar = null
	_shows = shows
	if _bar == null:
		if here:
			_again = Kit.btn("", "" if on else "gold", _play_again, "" if on else "main")
			_again.name = "PlayAgain"
			_again.custom_minimum_size = Vector2(380, 76)
			_new = _again
			var all := [Kit.btn("Close the room" if main.coop.is_host else "Leave the room", "", main.coop_leave, "back"), _again]
			if Run.canGoOn(main.run):   # it stays, grey, once somebody has pressed Play again
				var b := _go_on()
				if on: _new = b
				b.disabled = not on
				b.focus_mode = Control.FOCUS_ALL if on else Control.FOCUS_NONE
				all.append(b)
			_bar = action_bar(all)
		else:
			_new = Kit.btn("Main menu", "gold", main.to_title, "main")
			_new.custom_minimum_size = Vector2(380, 76)
			_bar = action_bar([_new])
	if here:
		var count := func(text: String, n: int): return text + (" (%d/%d)" % [n, now.left.count(false)] if n else "")
		_again.text = count.call("Play again", now.back.count(true))
		if on: _new.text = count.call("Continue in Endless", c.more.count(true))
	if had and not old: _new.grab_focus()

# the first Play again ends a won run for the whole team, so it asks
func _play_again() -> void:
	if main.coop == null or not main.coop.can_go_on(): main.coop_again()
	else: main.ask(self, {"title": "Play again?", "text": "Your team won't be able to continue this run in Endless. The win still counts.", "yes": "Play again", "do": main.coop_again})

# which of the two a player pressed: the run that goes on, or another one
func _wants(who: Control, icon: Texture2D, tip: String) -> void:
	who.add_child(Kit.icon(icon, 34, tip))
	who.add_child(Tick.new(34, tip))

# this player wants another run, or this one to go on
class Tick extends Control:
	func _init(px: int, tip: String) -> void:
		name = "Again"
		custom_minimum_size = Vector2(px, px)
		size_flags_vertical = Control.SIZE_SHRINK_CENTER
		tooltip_text = tip
	func _draw() -> void:
		var u := size.x / 24.0
		var at := PackedVector2Array([Vector2(4, 12) * u, Vector2(9.5, 18.5) * u, Vector2(20.5, 5) * u])
		draw_polyline(at, Color(0.06, 0.03, 0.02, 0.9), 7.0 * u, true)
		draw_polyline(at, Pal.GOOD, 3.8 * u, true)

# the difficulty (co-op has only the one), or whether an Endless run went further than any before it, and whether it was won before that, and, after a loss, what beat you in the last battle
func _line(run: Dictionary, won: bool) -> Control:
	var h := Kit.hbox(18)
	if Run.endless(run):
		var new: bool = main.progress.is_best(run)
		var c := Kit.chip(Icons.loop(96), "New best!" if new else "Best: floor %d" % main.progress.best_of(run), "Subhead" if new else "Sub", 36, Run.ENDLESS().name)
		c.name = "Best"
		h.add_child(c)
	var tier: int = Run.tierOf(run)
	var t: Dictionary = Run.TIERS()[tier - 1] if tier else {"id": "normal", "name": "Normal"}
	if run.get("won", false):   # before it went on in Endless
		var c := Kit.chip(Icons.tier(t.id, 96), "Run won", "Sub", 36, t.name)
		c.name = "Won"
		h.add_child(c)
	elif run.get("coop") == null and not Run.endless(run): h.add_child(Kit.chip(Icons.tier(t.id, 96), t.name, "Sub", 36, "Difficulty"))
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
	v.add_child(Kit.label(Run.tierFoeText(tier), "Sub", true, HORIZONTAL_ALIGNMENT_CENTER))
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
