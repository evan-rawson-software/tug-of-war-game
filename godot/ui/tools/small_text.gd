# How tall the writing on the screen really is: every visible text under a node with the height, in the window's own pixels,
# of its shortest capital or figure, and of its shortest small letter. Heights come from the fonts' outlines as the text is
# set (its size, its figures' style, everything that scales it), so it works without a display (docs/screen-rules.md, rule 21).
extends RefCounted

static var _h := {}   # a glyph's height at size 1, by font and place in the font

# the heights of a text's characters at a size: (the shortest capital or figure, the shortest small letter); INF where it has none
static func heights(text: String, font: Font, size: int) -> Vector2:
	var out := Vector2(INF, INF)
	var ts := TextServerManager.get_primary_interface()
	var line := TextLine.new()
	line.add_string(text, font, size)
	for g in ts.shaped_text_get_glyphs(line.get_rid()):
		var at: int = g.start
		if at < 0 or at >= text.length() or not g.font_rid.is_valid(): continue
		var ch := text[at]
		var low := ch >= "a" and ch <= "z"
		if not low and not (ch >= "A" and ch <= "Z") and not (ch >= "0" and ch <= "9"): continue
		var key := [g.font_rid, g.index]
		if not _h.has(key):
			var top := -INF; var end := INF
			for p in ts.font_get_glyph_contours(g.font_rid, 1000, g.index).points: top = maxf(top, p.y); end = minf(end, p.y)
			_h[key] = (top - end) / 1000.0
		if low: out.y = minf(out.y, _h[key] * g.font_size)
		else: out.x = minf(out.x, _h[key] * g.font_size)
	return out

# [{path, text, size, caps, small, rect}] for every text under n that shows
static func walk(n: Node, out := []) -> Array:
	if n is CanvasItem and (not n.visible or n.modulate.a * n.self_modulate.a < 0.05): return out
	if n is CanvasLayer and not n.visible: return out
	if n is SubViewport: return out
	var parts := []   # [text, font, size]
	if n is RichTextLabel:
		var t: String = n.get_parsed_text()
		var least: int = n.get_theme_font_size("normal_font_size")
		parts.append([t, n.get_theme_font("normal_font"), least])
		var re := RegEx.create_from_string("\\[font_size=(\\d+)\\]([^\\[]*)")
		for m in re.search_all(n.text): parts.append([m.get_string(2), n.get_theme_font("normal_font"), int(m.get_string(1))])
	elif n is Label or n is Button or n is LineEdit:
		var t: String = n.text
		if n is LineEdit and t == "": t = n.placeholder_text
		parts.append([t, n.get_theme_font("font"), n.get_theme_font_size("font_size")])
	for p in parts:
		if p[0].strip_edges() == "": continue
		var tf: Transform2D = n.get_viewport().get_final_transform() * n.get_global_transform_with_canvas()
		var s := tf.get_scale().y
		var h := heights(p[0], p[1], p[2])
		out.append({"path": str(n.get_path()), "text": p[0].replace("\n", " ").left(60), "size": p[2], "caps": h.x * s, "small": h.y * s, "rect": n.get_global_rect()})
	for c in n.get_children(): walk(c, out)
	return out
