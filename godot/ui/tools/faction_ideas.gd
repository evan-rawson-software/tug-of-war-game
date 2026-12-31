# four faction ideas as pictures to choose from (not a test): one page for all, one for each
extends "res://godot/ui/tools/shot_tool.gd"
const W := 1600
var Kit; var Icons
func T(t: String, px: int, style := "Ink", col = null, wrap := true) -> Label:
	var l: Label = Kit.label(t, style, wrap); l.add_theme_font_size_override("font_size", px)
	if wrap: l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	if col != null: l.add_theme_color_override("font_color", Color(col))
	return l
func R(bold: String, t: String, px := 28) -> RichTextLabel:
	var r: RichTextLabel = Kit.rich("[b]%s[/b] %s" % [bold, t], "Ink")
	for f in ["normal_font_size", "bold_font_size"]: r.add_theme_font_size_override(f, px)
	r.size_flags_horizontal = Control.SIZE_EXPAND_FILL; r.add_theme_color_override("default_color", Color("#3a2a1c"))
	return r
func pic(name: String, size: Vector2i, crop := Rect2(0, 0, 1, 1)) -> Control:
	var im := Image.load_from_file("/home/claude/w/%s.png" % name)
	var s := Vector2(im.get_size()); var c := Rect2(crop.position * s, crop.size * s)
	var want := float(size.x) / size.y
	if c.size.x / c.size.y > want: var w := c.size.y * want; c.position.x += (c.size.x - w) / 2; c.size.x = w
	else: var h := c.size.x / want; c.position.y += (c.size.y - h) / 2; c.size.y = h
	im = im.get_region(Rect2i(c)); im.generate_mipmaps()
	var frame := Control.new(); frame.custom_minimum_size = Vector2(size); frame.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	var t := TextureRect.new(); t.texture = ImageTexture.create_from_image(im); t.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS; t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; t.stretch_mode = TextureRect.STRETCH_SCALE
	frame.add_child(t); t.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 8)
	var ring := NinePatchRect.new(); ring.texture = load("res://godot/ui/theme/ui_theme.gd").tex("portrait.png")
	for side in 4: ring.set_patch_margin(side, 22)
	frame.add_child(ring); ring.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	return frame
func tag(t: String) -> Control:   # a dark plate with a short word
	var p := PanelContainer.new(); var b := StyleBoxFlat.new(); b.bg_color = Color("#3a2414"); b.set_corner_radius_all(6); b.content_margin_left = 10; b.content_margin_right = 10; p.add_theme_stylebox_override("panel", b)
	p.custom_minimum_size.x = 66; p.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	var l := T(t, 27, "InkBold", "#ffe3a0", false); l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; p.add_child(l)
	return p
func gem(r: String) -> Control: 
	var l := T(r, 24, "InkBold", {"Bronze": "#8a4f1d", "Silver": "#5c6370", "Gold": "#94680a"}[r], false); return l
func head(t: String) -> Label: return T(t, 38, "InkHeading", "#7a2a12")
func row(kids: Array, sep := 14) -> HBoxContainer:
	var h: HBoxContainer = Kit.hbox(sep, kids)
	return h
func panel(v: Control) -> PanelContainer:
	var p: PanelContainer = Kit.panel("Parchment", Kit.margin(v, 14, 10, 14, 12)); p.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	return p
func print_page(name: String, title: Control, kids: Array, w := W) -> void:
	var vp := SubViewport.new(); vp.size = Vector2i(w, 200); vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS; root.add_child(vp)
	var back := ColorRect.new(); back.color = Color("#211a1c"); vp.add_child(back)
	var all: Control = Kit.margin(Kit.vbox(20, [title] + kids), 26, 18, 26, 26); all.theme = root.theme; vp.add_child(all)
	for i in 6: await process_frame
	all.size = Vector2(w, 0); await process_frame
	all.reset_size(); all.size.x = w
	for i in 10:
		await process_frame
		all.reset_size(); all.size = Vector2(w, all.get_combined_minimum_size().y)
	await process_frame
	vp.size = Vector2i(w, ceili(all.size.y)); back.size = Vector2(vp.size)
	for i in 3: await process_frame
	await RenderingServer.frame_post_draw
	save(name, vp.get_texture().get_image()); vp.queue_free()
func role(r: String, px := 34) -> Control: return Kit.icon(Icons.brass("aura", px * 2) if r == "Aura" else Icons.role(r), px)
func detail(d: Dictionary) -> void:
	var k: String = d.f.to_lower()
	var title: Label = Kit.label(d.f, "Title", false, HORIZONTAL_ALIGNMENT_CENTER); title.add_theme_font_size_override("font_size", 92)
	var bon: VBoxContainer = Kit.vbox(12, [row([Kit.icon(Icons.faction(d.f, 128), 60), T(d.theme, 34, "InkBold")]), head(d.bonus)])
	for i in 3: bon.add_child(row([tag(str([2, 4, 6][i])), T(d.b[i], 28)]))
	bon.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var top := panel(row([pic("home-" + k, Vector2i(560, 500), Rect2(0.13, 0.0, 0.74, 1.0)), bon], 26))
	var bl: VBoxContainer = Kit.vbox(12, [head("Buildings")])
	for x in d.list:
		var n := T(x[2], 30, "InkBold", null, false); 
		var line: HBoxContainer = row([Kit.icon(Icons.element(x[0], 96), 42), n, gem(x[1]), Kit.spacer(0, 0, true), role(x[3]), T(x[3], 27, "InkBold", null, false)], 12)
		bl.add_child(Kit.vbox(0, [line, Kit.margin(T(x[4], 27), 54, 0, 0, 0)]))
	var cm: VBoxContainer = Kit.vbox(8, [head("Commander"), T(d.cmd[0], 34, "InkBold", "#7a4a0e"), T(d.cmd[1], 28), T(d.cmd[2], 28), R(d.cmd[3].get_slice(":", 0) + ":", d.cmd[3].substr(d.cmd[3].find(":") + 2))])
	var un: VBoxContainer = Kit.vbox(8, [head("Unique building"), row([Kit.icon(Icons.element(d.uni[1], 96), 42), T(d.uni[0], 34, "InkBold", "#7a4a0e")]), T(d.uni[2], 28), R("Path A, " + d.uni[3][0] + ":", d.uni[3][1]), R("Path B, " + d.uni[4][0] + ":", d.uni[4][1])])
	var pair := row([panel(cm), panel(un)], 20)
	for c in pair.get_children(): c.custom_minimum_size.x = (W - 72) / 2.0; c.size_flags_horizontal = Control.SIZE_FILL
	var h: Array = d.hero
	var hv: VBoxContainer = Kit.vbox(10, [head("Hero building"), T(h[0], 40, "InkBold", "#7a4a0e"), row([T(h[1], 30, "InkBold", null, false), Kit.icon(Icons.element(h[2], 96), 42), role(h[3], 40), T(h[3], 28, "InkBold", null, false)])])
	hv.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	for i in 5: hv.add_child(row([tag("Lv %d" % (i + 1)), R(h[4 + i][0] + ":", h[4 + i][1])]))
	await print_page(k, title, [top, panel(bl), pair, panel(row([pic("hero-" + k, Vector2i(520, 560), Rect2(0.03, 0.1, 0.94, 0.9)), hv], 26))])
func take() -> void:
	out = opt("--out", "/tmp/ideas"); DirAccess.make_dir_recursive_absolute(out)
	Kit = load("res://godot/ui/core/kit.gd"); Icons = load("res://godot/ui/core/icons.gd")
	root.theme = load("res://godot/ui/theme/ui_theme.gd").build()
	var ideas: Array = JSON.parse_string(FileAccess.get_file_as_string("/home/claude/w/ideas.json"))
	var grid := GridContainer.new(); grid.columns = 2
	for k in ["h_separation", "v_separation"]: grid.add_theme_constant_override(k, 22)
	for i in ideas.size():
		var d: Dictionary = ideas[i]
		var v: VBoxContainer = Kit.vbox(12, [pic("hero-" + d.f.to_lower(), Vector2i(664, 664), Rect2(0, 0.05, 1, 0.95)), row([Kit.icon(Icons.faction(d.f, 128), 70), T(d.f, 58, "InkHeading")]), T(d.theme, 38, "InkBold"), T(d.play, 34), T("Good with " + d.with, 32, "Ink", "#7a4a0e")])
		var p := panel(v); p.custom_minimum_size.x = (W - 52 - 22) / 2.0; p.size_flags_vertical = Control.SIZE_FILL
		grid.add_child(p)
	var title: Label = Kit.label("Pick two factions", "Title", false, HORIZONTAL_ALIGNMENT_CENTER); title.add_theme_font_size_override("font_size", 92)
	if want("all"): await print_page("all", title, [grid])
	for d in ideas: if want(d.f.to_lower()): await detail(d)
