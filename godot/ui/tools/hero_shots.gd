# Pictures of the hero buildings (GD.HERO_BUILDINGS), for looking them over (not a test):
#   xvfb-run -a -s "-screen 0 1280x800x24" godot --path . --rendering-driver opengl3 --windowed --resolution 1280x800 \
#     -s godot/ui/tools/hero_shots.gd -- --instant --out /some/dir [--only lineup,shelf,sheets,card,battle] [--hero n_brunna]   (the game fills the screen, so the pictures are as big as it)
# lineup: all of them on one tall picture, to approve them by. shelf: a reward with one. sheets: each one's sheet at levels 1, 3 and 5 (--hero: that one's alone). card: one's sheet at levels 1 and 4. battle: its building picked at level 3
extends "res://godot/ui/tools/shot_tool.gd"

const Run := preload("res://godot/run/run.gd")
const GD := preload("res://godot/sim/game_data.gd")

# until a hero's building has its own model: a lent one that stands on the same tiles, where there is one, so that the base looks right
const PLINTH := {"n_corvin": "c_dais", "n_brunna": "d_light", "n_linnea": "q_stag", "n_drogath": "d_shadow", "n_morthen": "de_fire", "n_ixara": "c_pen", "n_saela": "e_earth", "n_aurum": "o_fire"}

var run: Dictionary

func reward(id: String, at := 2, roll: Array = [15, 10]) -> void:
	run.at = run.map.floors.slice(2, 5).map(func(row): return row[0]).filter(Run.isFight)[0].id
	run.shop = null; run.event = null; run.phase = "reward"
	run.offer = {"kind": "elite", "buildings": ["o_earth", "e_frost", "h_fire", "d_storm", "b_earth"], "rolls": [[10, 15], [-20, 5], [30, 30], [0, 0], [40, 40]], "canSkip": true, "skipValue": 15, "gained": {"crowns": 40, "relic": null}}
	run.offer.buildings[at] = id; run.offer.rolls[at] = roll

func inspector() -> Image:
	await RenderingServer.frame_post_draw
	var p: Control = main.screen._box
	return root.get_texture().get_image().get_region(Rect2i(root.get_final_transform() * Rect2(p.global_position, p.size).grow(24)))

# the sheet on show, as it is at another level
func at_level(id: String, level: int) -> void:
	var sc: ScrollContainer = main.screen._box.find_children("*", "ScrollContainer", true, false)[0]
	for c in sc.get_children(): if c is VBoxContainer: sc.remove_child(c); c.queue_free()
	var d: Dictionary = Run.offerDef(id, [15, 10])
	var sh: Control = load("res://godot/ui/core/kit.gd").sheet(d, {"picture": main.pictures.picture(d), "level": level, "mine": run, "gold": true})
	sh.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sc.add_child(sh)

# its sheets at these levels side by side
func levels(id: String, lvs: Array) -> Image:
	var all: Image = null
	for i in lvs.size():
		at_level(id, lvs[i]); await settle(1.2)
		var pic := await inspector()
		if all == null: all = Image.create(pic.get_width() * lvs.size(), pic.get_height(), false, pic.get_format())
		all.blit_rect(pic, Rect2i(Vector2i.ZERO, pic.get_size()), Vector2i(i * pic.get_width(), 0))
	return all

# ---------- the lineup ----------
const W := 1600
const PIC := Vector2i(350, 420)
const BIG := 31          # the abilities' writing: the picture is read on a phone
# how the odd ones are turned (degrees), and from how far, where and how high (radians) they are seen
const POSE := {"n_brunna": {"yaw": -28.0, "far": 1.2, "off": Vector3(-0.42, -0.3, 0)}, "n_saela": {"yaw": 34.0, "far": 1.05, "off": Vector3(0, 0.7, 0), "from": 0.6}, "n_aurum": {"far": 1.1, "off": Vector3(0.1, 0, 0)}}

# the unit alone on the battle's ground, in its element and with the trim of level 5, the last that teaches it something
func portrait(rig: Node, def: Dictionary) -> Texture2D:
	var L: GDScript = load("res://godot/battle/battle_lane.gd")
	while not rig.ready_for(def): await process_frame
	rig.open(def, 5, null, Vector2(PIC)); rig.begin(0, true)
	for u in rig.state.units.duplicate():
		if u != rig.me: u.dead = true; rig.state.units.erase(u)
	rig.me.spd = 0.0; rig.me.cd = 99.0; rig.me.lat = 7.5 if rig.me.flying else 4.0   # the ground behind it fills the picture
	for i in 40: rig.step(0.04)
	rig.vp.size = PIC * 2
	rig.bars.visible = false; rig.gold.visible = false; rig.veil.modulate.a = 0.0
	var k = rig.units.kind(rig.units.slug_of(rig.me))
	var box: AABB = rig._box(k)
	var r = rig.units.recs.values()[0]
	var pose: Dictionary = POSE.get(def.id, {})
	r.yaw = deg_to_rad(pose.get("yaw", 30.0))
	rig.units.update(rig.state, 0.0, 1.0, false, 0.0)
	r.yaw = deg_to_rad(pose.get("yaw", 30.0))
	var tall: float = maxf(box.end.y, k.top * k.scale)
	var low: float = maxf(0.0, box.position.y * 0.7) if rig.me.flying else 0.0
	var mid: Vector3 = Vector3(L.wx(rig.me.pos), (tall + low) * 0.5, L.wz(rig.me.lat)) + pose.get("off", Vector3.ZERO)
	var need: float = maxf((tall - low) * 1.3, maxf(box.size.x, box.size.z) * 1.05 * PIC.y / PIC.x) * pose.get("far", 1.0)
	rig.cam.fov = 20.0
	var el: float = pose.get("from", 0.44)
	rig.cam.position = mid + Vector3(0, sin(el), cos(el)) * need / 2.0 / tan(deg_to_rad(10.0))
	rig.cam.look_at(mid)
	rig.vp.render_target_update_mode = SubViewport.UPDATE_ONCE
	await RenderingServer.frame_post_draw
	return ImageTexture.create_from_image(rig.vp.get_texture().get_image())

func hero_card(def: Dictionary, pic: Texture2D) -> Control:
	var Kit = load("res://godot/ui/core/kit.gd"); var Heroes = load("res://godot/ui/core/heroes.gd"); var Theme_ = load("res://godot/ui/theme/ui_theme.gd")
	var text := func(t: String, px: int, style := "InkBold", wrap := false) -> Label:
		var l: Label = Kit.label(t, style, wrap); l.add_theme_font_size_override("font_size", px); l.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		return l
	var frame := Control.new(); frame.custom_minimum_size = Vector2(PIC)
	var t := TextureRect.new(); t.texture = pic; t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; t.stretch_mode = TextureRect.STRETCH_SCALE
	frame.add_child(t); t.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 8)
	var ring := NinePatchRect.new(); ring.texture = Theme_.tex("portrait.png")
	for side in 4: ring.set_patch_margin(side, 22)
	frame.add_child(ring); ring.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var who: VBoxContainer = Kit.vbox(9); who.size_flags_horizontal = Control.SIZE_EXPAND_FILL; who.alignment = BoxContainer.ALIGNMENT_CENTER
	who.add_child(text.call(def.name, 40, "InkHeading", true)); who.get_child(0).add_theme_constant_override("line_spacing", -10)
	var nm: Label = text.call(def.unit.name, 37, "InkBold", true); nm.add_theme_color_override("font_color", Color("#7a4a0e")); who.add_child(nm)
	who.add_child(text.call(def.role, 32))
	for x in [[Kit.Icons.faction(def.faction, 96), def.faction], [Kit.Icons.element(def.element, 96), def.element], [Kit.Icons.type(def.unit.dt), def.unit.dt + " damage"], [Kit.Icons.type(def.unit.at), def.unit.at + ("" if def.unit.at == "Unarmored" else " armor")]]:
		who.add_child(Kit.hbox(12, [Kit.icon(x[0], 44), text.call(x[1], 32)]))
	var list: VBoxContainer = Heroes.rows(def, 5, 8)
	for row in list.get_children():
		row.add_theme_constant_override("separation", 14)
		row.get_child(0).custom_minimum_size.x = 74
		row.get_child(0).get_child(0).add_theme_font_size_override("font_size", 28)
		for f in ["normal_font_size", "bold_font_size"]: row.get_child(1).add_theme_font_size_override(f, BIG)
	var p: PanelContainer = Kit.panel("Parchment", Kit.margin(Kit.vbox(20, [Kit.hbox(24, [frame, who]), list]), 10, 8, 10, 8))
	p.custom_minimum_size.x = (W - 3 * 24) / 2.0
	p.size_flags_vertical = Control.SIZE_FILL
	return p

func lineup() -> void:
	GD.ensure()
	root.theme = load("res://godot/ui/theme/ui_theme.gd").build()
	var Kit = load("res://godot/ui/core/kit.gd")
	var rig = load("res://godot/ui/core/unit_stage_rig.gd").new(); rig.name = "LineupRig"
	root.add_child(rig); rig.set_process(false)
	var grid := GridContainer.new(); grid.columns = 2
	for k in ["h_separation", "v_separation"]: grid.add_theme_constant_override(k, 24)
	for d in GD.HERO_BUILDINGS:
		var pic := await portrait(rig, d)
		if "--faces" in args: save("face-" + d.id, pic.get_image())
		grid.add_child(hero_card(d, pic))
	rig.queue_free()
	var vp := SubViewport.new(); vp.size = Vector2i(W, 200); vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(vp)
	var back := ColorRect.new(); back.color = Color("#211a1c"); vp.add_child(back)
	var title: Label = Kit.label("Hero buildings", "Title", false, HORIZONTAL_ALIGNMENT_CENTER); title.add_theme_font_size_override("font_size", 84)
	var foot: Label = Kit.label("Stand-in models. The heroes get their own.", "Sub", false, HORIZONTAL_ALIGNMENT_CENTER); foot.add_theme_font_size_override("font_size", 34)
	var all: Control = Kit.margin(Kit.vbox(18, [title, grid, foot]), 24, 16, 24, 24)
	all.theme = root.theme
	vp.add_child(all)
	for i in 6: await process_frame
	all.size = Vector2(W, 0); await process_frame
	all.reset_size(); all.size.x = W; await process_frame; await process_frame
	vp.size = Vector2i(W, ceili(all.size.y)); back.size = Vector2(vp.size)
	for i in 3: await process_frame
	await RenderingServer.frame_post_draw
	save("hero-lineup", vp.get_texture().get_image())
	vp.queue_free()

func take() -> void:
	out = "/tmp/shots"; least = 20; rest = 0.7
	only = Array(opt("--only").split(",", false))
	if want("lineup"):   # needs no game behind it, which would take most of the time
		out = opt("--out", out); DirAccess.make_dir_recursive_absolute(out)
		await lineup()
		if only == ["lineup"]: return
	await open("user://hero_shots")
	await wait(0.5)
	GD.ensure()
	for id in PLINTH: GD.DEF[id].look = PLINTH[id]
	main.run = Run.newRun(424242)
	run = main.run
	run.crowns = 140.0
	run.pool.clear()
	for x in [["b_fire", [10, 5]], ["b_shadow", [-10, 15]], ["d_frost", [20, 0]], ["u_fire", [5, 10]]]: Run.addToPool(run, x[0], x[1])
	var one := opt("--hero", "n_brunna")
	if want("shelf"):
		reward(one)
		run.offer.buildings[3] = "n_saela"; run.offer.rolls[3] = [0, 5, 0, "thorns"]   # and one with a trait
		main.go(); await settle(1.0)
		main.screen.shelf.select(3, true); await settle(1.0)
		await shot("hero-shelf")
	if want("sheets"):
		reward(one); main.go(); await settle(1.0)
		for b in GD.HERO_BUILDINGS.filter(func(d): return not "--hero" in args or d.id == one): save("hero-sheet-" + b.id.substr(2), await levels(b.id, [1, 3, 5]))
	if want("card"):
		reward(one); main.go(); await settle(1.0)
		save("hero-card", await levels(one, [1, 4]))
	if want("battle"):
		Run.addToPool(run, one, [15, 10])
		run.at = run.map.floors.slice(2, 5).map(func(row): return row[0]).filter(Run.isFight)[0].id
		run.offer = null; run.shop = null; run.phase = "loadout"
		main.go(); await settle(3.0)
		var scr = main.battle_node; var ctl = scr.ctl
		scr.hud.hide_banner()
		ctl.side().gold = 9000.0
		var cards: Array = ctl.side().loadout.filter(func(d): return Run.Sim.base_id(d) in [one, "b_fire"]).map(func(d): return d.id)
		cards.reverse()
		one = cards[0]
		for id in cards:
			ctl.pick_card(id)
			if id == one:
				await settle(0.6); await shot("hero-placing")
				var card: Dictionary = scr.hud._cmds.filter(func(c): return c != null and c.btn == scr.hud.cards[one].button)[0]
				scr.hud._show_tip_for(card.btn, card.tip); await settle(0.3)
				await shot("hero-battle-cardtip")
				scr.hud._hide_tip_for(card.btn)
			var cells: Array = ctl.ok_cells().keys()
			if cells.size(): ctl.cell_tap(cells[cells.size() / 2 + 1].x, cells[cells.size() / 2 + 1].y)
		ctl.deselect()
		ctl.side().gold = 9000.0
		var b = ctl.side().placed.filter(func(x): return x.def.id == one)[0]
		ctl.select_building(b.uid)
		for i in 2: ctl.upgrade()
		await settle(1.0)
		var up: Dictionary = scr.hud._cmds.filter(func(c): return c != null and c.btn.name == "Upgrade")[0]
		scr.hud._show_tip_for(up.btn, up.tip); await settle(0.3)   # as with the mouse on it
		await shot("hero-battle")
		scr.hud._hide_tip_for(up.btn)
		ctl.deselect(); ctl.start_round(); scr.hud.hide_banner()
		await wait(2.0)
		ctl.sel_unit = ctl.st.units.filter(func(u): return u.hero)[0].id; ctl.changed.emit()
		await wait(1.0)
		await shot("hero-fight")
