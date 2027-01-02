# Painted cards (docs/cards.md): every building's card shows its faction (the card's colour and crest) and its element (the ground behind the
# picture), and what is written on it can be read.
#   godot --headless --path . -s godot/ui/tests/card_paint_test.gd
extends "res://godot/tests/test.gd"

func run() -> bool:
	for i in 2: await process_frame
	var Paint: GDScript = load("res://godot/ui/core/card_paint.gd"); var Tile: GDScript = load("res://godot/ui/core/tile.gd")
	var Kit: GDScript = load("res://godot/ui/core/kit.gd"); var Icons: GDScript = load("res://godot/ui/core/icons.gd"); var Pal: GDScript = load("res://godot/ui/theme/palette.gd")
	var View: GDScript = load("res://godot/ui/core/upgrade_view.gd")
	for f in GD.FACTIONS:
		ok(Pal.FCOL.has(f) and Icons.GLY.has(f), f + " has a colour and a crest")
		ok(Paint.contrast(Paint.INK, Paint.deep(f)) >= Paint.READS, f + ": light writing reads on its card")
		for g in GD.FACTIONS:
			if f < g: ok(Paint.deep(f) != Paint.deep(g) and Icons.GLY[f] != Icons.GLY[g], "%s and %s differ" % [f, g])
	for e in GD.ELEMENTS: ok(Paint.GROUND.has(e) and Icons.GLY.has(e), e + " has a ground and a glyph")
	var dark: Color = Color.WHITE.blend(Paint.PLATE)   # the worst that can lie under it
	for c in [Paint.INK_POOR, View.bright(-1), View.bright(0), View.bright(1)]: ok(Paint.contrast(c, dark) >= 4.5, "#%s reads on the dark plate" % c.to_html(false))
	for d in GD.BUILDINGS + GD.COMMANDER_BUILDINGS + GD.UNIQUE_BUILDINGS + GD.HERO_BUILDINGS:
		for e in [d.element, GD.AETHER]:
			var def: Dictionary = d.merged({"element": e}, true)
			var t: Control = Tile.new().setup({"def": def, "width": 138, "foot": "40 crowns", "poor": true, "brings": {def.faction: [1, 2], e: [3, 2] if e == GD.AETHER else [4, 3]}})
			var at := "%s, %s" % [d.name, e]
			ok(t.find_child("Crest", true, false) != null, at + ": its faction's crest")
			ok(t.find_child("AetherSky" if e == GD.AETHER else "Ground", true, false) != null, at + ": its element's ground")
			ok(t._foot.has_theme_stylebox_override("normal") and t._foot.get_theme_color("font_color") == Paint.INK_POOR, at + ": a price too high is red on a dark plate")
			var falls: Label = t.find_child("Brings" + e, true, false)
			ok(falls != null and falls.has_theme_stylebox_override("normal"), at + ": a count that falls has a plate")
			t.set_foot("40 crowns", false)
			ok(not t._foot.has_theme_stylebox_override("normal") and t._foot.get_theme_color("font_color") == Paint.INK, at + ": a price you can pay has none")
			t.free()
	var relic: Control = Tile.new().setup({"name": "Thunder Horn", "width": 138})
	ok(relic.find_child("Crest", true, false) == null and relic._ink == Pal.INK, "a relic's card stays parchment")
	relic.free()
	var b := Button.new(); b.size = Vector2(150, 160); root.add_child(b)
	for e in ["Fire", GD.AETHER, "Frost"]:
		var p: Control = Paint.hand(b); p.show_tags("Orcs", e); p.place(5, 110)
		ok((p.find_child("AetherSky", false, false) != null) == (e == GD.AETHER), "the hand's card: %s" % e)
		p.free()
	b.free()
	return true
