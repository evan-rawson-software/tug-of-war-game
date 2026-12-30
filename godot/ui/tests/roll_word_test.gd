# A building's roll in a word, "Great" or "Bad", in its frame's own colour (Evan, 2026-12-24: "Yes, show the word"), wherever the frame
# is and there is room: every rank's word and colour, on the dark tag it can be read on; under the name on a card, with every building's
# name, and never taller or wider for it; small cards leave it to the sheet; on every sheet, beside the badges, inside its width.
# The same for a trait's word beside it (trait_mark.gd): every trait's, on every width of card, with its badge on the picture always.
# Run: godot --headless --path . -s godot/ui/tests/roll_word_test.gd -- --instant
extends SceneTree

const Run := preload("res://godot/run/run.gd")
const GD := preload("res://godot/sim/game_data.gd")
const Mark := preload("res://godot/ui/core/roll_mark.gd")
const TraitMark := preload("res://godot/ui/core/trait_mark.gd")
const Small := preload("res://godot/ui/tools/small_text.gd")

const ROLLS := [[-25, -25], [-10, -8], [0, 0], [8, 10], [18, 18], [23, 23], [25, 25]]   # one of each rank

var main: Node
var fails := 0
var checks := 0

func ok(cond: bool, what: String) -> void:
	checks += 1
	if cond: return
	fails += 1; print("FAIL ", what)

func frames(n := 3) -> void:
	for i in n: await process_frame

func _init() -> void: _go.call_deferred()

func light(c: Color) -> float:
	var l := c.srgb_to_linear()
	return 0.2126 * l.r + 0.7152 * l.g + 0.0722 * l.b

# the traits' colours can be read on their tag, and told from the rolls' and from each other's
func _trait_looks() -> void:
	var ground: Color = Color("#e8d9b5").blend(Color(0.09, 0.06, 0.05))
	var far := func(a: Color, b: Color) -> float: return Vector3(a.r - b.r, a.g - b.g, a.b - b.b).length()
	var ids: Array = Run.TRAITS().map(func(t): return t.id)
	ok(TraitMark.COLS.keys() == ids and TraitMark.GLYPH.keys() == ids, "every trait has its colour and its glyph")
	for id in ids:
		var c: Color = TraitMark.colour(id)
		ok((light(c) + 0.05) / (light(ground) + 0.05) >= 4.5, "%s can be read on its tag" % id)
		for r in Mark.COLS: ok(far.call(c, r) > 0.25, "%s is told from a roll's colour (%.2f)" % [id, far.call(c, r)])
		for x in ids: ok(x == id or far.call(c, TraitMark.colour(x)) > 0.25, "%s is told from %s" % [id, x])
		var b := TraitMark.badge(id, 32)
		ok(b.tooltip_text == "%s: %s" % [Run.TRAIT(id).name, Run.TRAIT(id).text] and b.accessibility_name == Run.TRAIT(id).name and b.size == Vector2(32, 32), "%s's badge says what it is: %s" % [id, b.tooltip_text])
		b.free()

func _traits(win: String, hold: Control, Tile, UITheme, Kit) -> void:
	for w in [200, 176, 152, 150, 138] + ([122] if UITheme.shrink == 0.0 else []):
		var tiles := []
		for d in GD.BUILDINGS + GD.COMMANDER_BUILDINGS:
			for t in Run.traitsFor(d.id):
				var def: Dictionary = Run.offerDef(d.id, ROLLS[tiles.size() % 3] + [0, t.id])
				var c = Tile.new()
				c.setup({"def": def, "width": w, "brings": {d.faction: [1, 2], d.element: [1, 2]}} if w != 150 else {"def": def, "width": w, "to_rank": 5})
				hold.add_child(c); tiles.append([c, "%s, card %d wide, %s with %s" % [win, w, d.name, t.name], t.id])
		await frames(4)
		var words := 0
		for t in tiles:
			var card: Control = t[0]
			var badge: Control = card.find_child("TraitBadge", true, false)
			ok(badge != null and badge.size.x >= 32 and card.get_global_rect().grow(4).encloses(badge.get_global_rect()), t[1] + ": the badge is on its picture")
			var what: Control = card.find_child("Role", true, false)   # what its unit is good for, beside it
			var plan: Control = card.find_child("Plan", true, false)
			ok((what != null) == (card.def.get("unit") != null), t[1] + ": a role's icon for a unit, none for an aura")
			ok(what == null or [badge, plan].all(func(x): return not x.get_global_rect().intersects(what.get_global_rect())) and card.get_global_rect().encloses(what.get_global_rect()), t[1] + ": the role's icon stands clear of the trait's and the shape (%s, %s, %s)" % [what.get_rect(), badge.get_rect(), plan.get_rect()] if what else "")
			var tag: Control = card.find_child("TraitWord", true, false)
			if tag != null:
				words += 1
				ok(tag.get_child(0).text == TraitMark.word(t[2]) and card.get_global_rect().grow(-4).encloses(tag.get_global_rect()), "%s: the word is on the card (%s in %s)" % [t[1], tag.get_global_rect(), card.get_global_rect()])
				ok(not tag.get_global_rect().intersects(card.find_child("RollWord", true, false).get_global_rect()), t[1] + ": the two words stand apart")
				for s in Small.walk(tag): ok(UITheme.shrink == 0.0 or s.caps >= UITheme.LEAST - 0.01, "%s: \"%s\" is %.1f pixels tall" % [t[1], s.text, s.caps])
			var face: Control = card._face
			ok(face.get_combined_minimum_size().y <= card.size.y + 0.5 and face.get_combined_minimum_size().x <= card.size.x + 0.5, "%s: it still fits its card (%s in %s)" % [t[1], face.get_combined_minimum_size(), card.size])
			card.queue_free()
		if w == 200 or UITheme.shrink == 0.0 and w >= 138: ok(words == tiles.size(), "%s, card %d wide: %d of %d say their trait" % [win, w, words, tiles.size()])
		if not Tile.has_word(w): ok(words == 0, "%s, card %d wide: no room for words" % [win, w])
	# a sheet: one line with the trait's text, and its word beside the roll's
	for d in GD.BUILDINGS + GD.COMMANDER_BUILDINGS:
		for t in Run.traitsFor(d.id):
			var def: Dictionary = Run.offerDef(d.id, [0, 0, 0, t.id])
			var sh: Control = Kit.sheet(def, {"picture": main.pictures.picture(def), "brings": {d.faction: [1, 2], d.element: [2, 3]}})
			var line: Control = sh.find_child("TraitLine", true, false)
			ok(line != null and line.get_child(1).text == "[b]%s:[/b] %s" % [t.name, t.text], "%s: the sheet of %s says what %s does" % [win, d.name, t.name])
			var tag: Control = sh.find_child("TraitWord", true, false)
			ok(tag != null and tag.get_index() == 1 and tag.get_parent().get_child(0).name == "RollWord", "%s: the sheet of %s says %s beside the roll" % [win, d.name, t.name])
			ok(tag != null and tag.get_parent().get_parent().get_children().all(func(x): return x.get_combined_minimum_size().x <= 540 - 170 - 14), "%s: %s with %s: the rows under the name fit" % [win, d.name, t.name])
			sh.free()

func _go() -> void:
	var Kit = load("res://godot/ui/core/kit.gd"); var Tile = load("res://godot/ui/core/tile.gd"); var UITheme = load("res://godot/ui/theme/ui_theme.gd")
	var steam: Node = root.get_node("SteamService")
	steam.save_dir = "user://roll_word/save"; steam.local_dir = "user://roll_word/steam"; steam.delete_file("run")
	root.get_node("GameSettings").guide.done = true
	main = load("res://godot/ui/main.tscn").instantiate()
	main.chronicle.path = "user://roll_word/chronicle.json"
	main.instant = true
	root.add_child(main)
	await frames()
	_trait_looks()
	for r in 7:
		ok(Run.rollRank(ROLLS[r]) == r, "roll %s is of rank %d" % [ROLLS[r], r])
		var t: Control = Mark.tag(r)
		var l: RichTextLabel = t.get_child(0)
		ok(l.get_parsed_text() == ["Bad", "Poor", "Average", "Good", "Great", "Superb", "Perfect"][r], "rank %d says %s" % [r, l.get_parsed_text()])
		var cols := RegEx.create_from_string("#([0-9a-f]{6})").search_all(l.text).map(func(m): return Color(m.get_string(1)))
		ok(cols.size() == 7 if r == Mark.HOLO else cols.size() == 1 and cols[0].to_html(false) == Mark.COLS[r].to_html(false), "rank %d wears its frame's colour" % r)
		var ground: Color = Color("#e8d9b5").blend((t.get_theme_stylebox("panel") as StyleBoxFlat).bg_color)   # the tag on parchment
		for c in cols: ok((light(c) + 0.05) / (light(ground) + 0.05) >= 3.8, "rank %d can be read on its tag (%.1f to 1)" % [r, (light(c) + 0.05) / (light(ground) + 0.05)])
		t.free()
	for size in [Vector2i(1920, 1080), Vector2i(1280, 800)]:
		root.size = size; main.apply_theme(); await frames()
		var win := "%dx%d" % [size.x, size.y]
		var hold := Control.new(); main.screen.add_child(hold)   # inside a screen, for its theme
		for x in [[200, "", 1], [196, "", 1], [176, "20 crowns", 1], [152, "20 crowns", 1], [150, "to", 1], [150, "", 1], [138, "20 crowns", 1], [118, "", 0]]:
			var word: bool = x[0] >= (138 if size.x == 1920 else 150)
			var tiles := []
			var i := 0
			for d in GD.BUILDINGS + GD.COMMANDER_BUILDINGS + (GD.UNIQUE_BUILDINGS if x[1] != "to" else []):   # (a unique isn't upgraded)
				for aether in ([false, true] if x[0] == 200 and not d.get("unique", false) else [false]):
					i += 1
					var def: Dictionary = Run.offerDef(d.id, ROLLS[i % 7] if not d.get("unique", false) else null)
					if aether: def = def.merged({"element": GD.AETHER}, true)
					var t = Tile.new()
					var o := {"def": def, "width": x[0], "brings": {d.faction: [1, 2], def.element: [1, 2]} if not aether else {d.faction: [1, 2], "Fire": [1, 2]}}
					if x[1] == "to": o.brings = {}; o.to_rank = 5
					elif x[1] != "": o.foot = x[1]
					t.setup(o); hold.add_child(t); tiles.append([t, "%s, card %d wide, %s%s" % [win, x[0], d.name, " of Aether" if aether else ""], Mark.of(def)])
			await frames(4)
			for t in tiles:
				var tags: Array = t[0].find_children("RollWord", "", true, false)
				ok(tags.size() == ((2 if x[1] == "to" else 1) if word else 0), "%s: %d words" % [t[1], tags.size()])
				if not word: continue
				ok(tags[0].get_child(0).get_parsed_text() == Mark.word(t[2]), t[1] + ": the right word")
				var face: Control = t[0]._face
				ok(face.get_combined_minimum_size().y <= t[0].size.y + 0.5 and face.get_combined_minimum_size().x <= t[0].size.x + 0.5, "%s: it still fits its card (%s in %s)" % [t[1], face.get_combined_minimum_size(), t[0].size])
				for s in Small.walk(tags[0]): ok(UITheme.shrink == 0.0 or s.caps >= UITheme.LEAST - 0.01, "%s: \"%s\" is %.1f pixels tall" % [t[1], s.text, s.caps])
				t[0].queue_free()
		await _traits(win, hold, Tile, UITheme, Kit)
		# the sheets, in a panel as wide as the inspector's
		for d in GD.BUILDINGS + GD.COMMANDER_BUILDINGS + GD.UNIQUE_BUILDINGS:
			for r in ([6] if not d.get("unique", false) else [Mark.UNIQUE]):
				for aether in ([false, true] if r != Mark.UNIQUE else [false]):
					var def: Dictionary = Run.offerDef(d.id, ROLLS[r] if r < 7 else null)
					if aether: def = def.merged({"element": GD.AETHER}, true)
					var sh: Control = Kit.sheet(def, {"picture": main.pictures.picture(def), "brings": {d.faction: [1, 2], "Fire" if aether else def.element: [1, 2]}, "gold": true})
					var tag: Control = sh.find_child("RollWord", true, false)
					var row: Control = tag.get_parent()
					ok(tag.get_child(0).get_parsed_text() == Mark.word(r) and tag.get_index() == 0 and row.get_index() == 1, "%s: the sheet of %s says it under the name" % [win, d.name])
					ok(row.get_combined_minimum_size().x <= 540 - 170 - 14, "%s: the row under %s%s is %d wide" % [win, d.name, " of Aether" if aether else "", row.get_combined_minimum_size().x])
					sh.free()
		hold.queue_free()
	print("roll_word_test: %d checks, %d failed" % [checks, fails])
	quit(1 if fails else 0)
