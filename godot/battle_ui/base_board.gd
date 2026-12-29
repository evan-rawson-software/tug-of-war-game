# Your base on the battlefield: the build board behind your tower: the painted ground, its border and what stands on the tiles not opened
# yet (base_ground.gd), the buildings' painted models, the gold mine beside it (gold_mine.gd). A selected building gets a
# gold outline and lines to its auras. With the Classic art set (Settings > Debug) it is a plain one: a stone slab with
# brass corner caps, grass tiles, rubble on locked ones and the plain mine.
#
# Placing, the RTS way: a see-through hologram of the building's own model (ghost_holo.gdshader) follows the pointer,
# or the controller's tile cursor, or sits where a touch put it. It snaps to the tiles under it with its whole
# tiles (as it is turned), green-gold where Sim.canPlace says it fits, red where it doesn't, with a red cross on each
# blocked tile; it shows the aura lines it would make and its gold cost over it (red if you can't afford
# it). The tiles it could go on glow faintly. ghost_at is where a click places it (the screen asks the controller).
#
# Board space: one tile = one unit, tile (x, y) centred at (x - (gw-1)/2, top, y - (gh-1)/2); the node is scaled by
# BASE_S in the world. Row 0 is the back (toward the far side of the screen), x grows toward the lane.
extends Node3D

const Sim := preload("res://godot/sim/sim.gd")
const GD := preload("res://godot/sim/game_data.gd")
const Kit := preload("res://godot/battle/battle_kit.gd")
const Players := preload("res://godot/run/player_colors.gd")
const L := preload("res://godot/battle/battle_lane.gd")
const BM := preload("res://godot/battle_ui/building_models.gd")
const Shape := preload("res://godot/battle_ui/building_shape.gd")
const Picking := preload("res://godot/battle_ui/picking.gd")
const Match := preload("res://godot/battle_ui/matchups.gd")
const Ground := preload("res://godot/battle_ui/base_ground.gd")
const GoldMine := preload("res://godot/battle_ui/gold_mine.gd")
const TILE_SHADER := preload("res://godot/battle_ui/shaders/tile_glow.gdshader")
const TILE_TOP_SHADER := preload("res://godot/battle_ui/shaders/tile_glow_top.gdshader")
const LINK_SHADER := preload("res://godot/battle_ui/shaders/link_glow.gdshader")
const LEY_SHADER := preload("res://godot/battle_ui/shaders/ley_line.gdshader")
const TraitMark := preload("res://godot/ui/core/trait_mark.gd")
const CT := preload("res://godot/ui/core/card_text.gd")
const HOLO_SHADER := preload("res://godot/battle_ui/shaders/ghost_holo.gdshader")
const DEPTH_SHADER := preload("res://godot/battle_ui/shaders/ghost_depth.gdshader")
const FIT_COL := Color("#c9f27e")     # the ghost where it fits: green-gold
const BAD_COL := Color("#ff4a30")     # where it doesn't
const SWAP_COL := Color("#ffb43c")    # where a building being moved takes others' place: amber

const BASE_S := 1.1
const TOP := 0.32                # the tiles' top (board space)
const MINE_AT := Vector2(-6.22, 1.95)   # the gold mine's middle from the board's (x, z), left of 8 columns
# co-op: every player's base stands behind the team's tower, side by side over the lane's whole width, in the players' order from the lane's
# far side (Evan, 2026-12-26: "The bases should be all visible in the space behind the tower"). Each is turned to the camera, which looks
# over all of them at the lane while you build (battle_camera.gd row), so a base looks as it does alone; its mine stands before it
const PITCH := 10.9               # metres from one to the next: a wall's breadth of ground between them
const ROW_MINE := Vector2(2.35, 6.75)
const ROW_DEEP := 9.0             # tiles from a base's middle to the ground before its mine
var place_of := Vector2i(0, 1)    # which of how many

var gw := 8
var gh := 8
var ctl                           # battle_controller.gd
var calm := false
var view_side = null              # show this side's base instead of the player's (the report's enemy base)
var mate := -1                    # co-op: a partner's base, by their player number, to look at only; -1: yours
var team := 0                     # the team colour of the models' plinths and pennants: 0 yours, 1 the enemy's, 2 and up a co-op player's (player_colors.gd)
var quiet := false                # make the models again without the drop and dust (a settings change)
var cursor := Vector2i(-1, -1)    # the controller's tile cursor (-1: none)
var hover := Vector2i(-1, -1)     # the pointer's tile
var pointer := Vector2(-1e9, -1e9) # the pointer on the board in tiles (x across, y down; tile (x, y) spans x..x+1)
var ghost_at := Vector2i(-99, -99) # the corner of the placing ghost's box, where a click places it (-99: no ghost)
var ghost_fits := false           # Sim.canPlace there
var ghost_afford := true          # enough gold for it
var ghost_swap := false           # a building being moved would take the place of others there (they come to hand)
var models := {}                  # uid -> {node, key}
var _lit = null                   # the building model lit up under the pointer (set_lit)
var _tiles: MeshInstance3D
var _glows := {}                  # Vector2i -> MeshInstance3D
var _ghost: Node3D
var _ghost_key := ""
var _ghost_card := ""
var _ghost_goal := Vector3.ZERO
var _ghost_spin := 0.0            # a quarter turn easing out after Turn
var _ghost_fade := 1.0            # 0 to 1 as a new ghost appears
var _ghost_h := 1.2
var _cost: Label3D                # the ghost's price over it
var _coin: Sprite3D
static var _holo := {}            # a building material -> its ghost pair (depth pass, then the hologram as next pass)
static var _holo_list: Array = [] # every hologram material, to set the state colour on
var _sel: Node3D
var _links: MeshInstance3D
var _ley: MeshInstance3D          # the Ley Line twist's glowing row
var _mine: Node3D                 # the Warband mine (gold_mine.gd)
var _ground: Node3D               # base_ground.gd
var _slab: Node3D                 # Classic: the slab with the plain mine
var _slab_mine: Node3D
var _mine_lv := -1
var _unlocked := {}
var _t := 0.0
var _drops := {}                  # uid -> time since it landed (the drop and bounce)
var _pops := {}                   # uid -> time since it levelled up
var _ash := {}                    # the building Ashfall took: {node, b, dark: its char, t: since it caught fire, below 0 until burn()}
var _hops := {}                   # uid -> time since it sent units out
var _struck := []                 # the models glowing because a big bonus of theirs went off (strike),
var _struck_t := 0.0              # for how long already,
var _struck_k := 0.0              # how strongly
var _struck_mat: StandardMaterial3D
var _levels := {}                 # uid -> its level's badge on a building
var _waits := {}                  # uid -> Label3D over a building waiting for its path pick
var _roads := {}                  # uid -> Sprite3D: Split Lane's marker, which road its units take (0: the ghost's)
var _shared: Node3D               # shared traits (Ozrith, Weaver's Spindle, the Chimera Pit): whose units have which, while you place or pick a building
var _marks: Node3D                # the rule relics' markers (gold gems over the buildings they affect, the pennant)
var _art := ""                    # the art set the models were made in (building_models.gd art())

func _ready() -> void:
	GD.ensure()
	gw = int(Sim.C("gridW")); gh = int(Sim.C("gridH"))
	scale = Vector3.ONE * BASE_S
	_dress()
	for y in gh:
		for x in gw:
			var m := MeshInstance3D.new()
			var pm := PlaneMesh.new(); pm.size = Vector2(0.96, 0.96)
			m.mesh = pm
			var mat := ShaderMaterial.new(); mat.shader = TILE_SHADER
			m.material_override = mat
			m.position = Vector3(tx(x), TOP + 0.035, tz(y))
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			m.visible = false
			add_child(m)
			_glows[Vector2i(x, y)] = m
	_sel = Node3D.new(); _sel.name = "Selection"; add_child(_sel)
	_links = MeshInstance3D.new(); _links.name = "Links"
	var lm := ShaderMaterial.new(); lm.shader = LINK_SHADER; _links.material_override = lm
	_links.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_links)
	_cost = _label3d("", 0.3); _cost.name = "GhostCost"; _cost.visible = false; _cost.render_priority = 13; _cost.outline_render_priority = 12
	add_child(_cost)
	_coin = Sprite3D.new(); _coin.name = "GhostCoin"; _coin.texture = load("res://godot/battle_ui/icons/coin.svg")
	_coin.billboard = BaseMaterial3D.BILLBOARD_ENABLED; _coin.no_depth_test = true; _coin.render_priority = 13; _coin.shaded = false
	_coin.visible = false
	if _coin.texture: _coin.pixel_size = 0.3 / maxf(1.0, _coin.texture.get_height())
	add_child(_coin)
	_marks = Node3D.new(); _marks.name = "RelicMarks"; add_child(_marks)
	_shared = Node3D.new(); _shared.name = "SharedTraits"; add_child(_shared)
	# Settings > Debug switches the art set: the buildings are made again in the other set at once
	var gs := get_node_or_null("/root/GameSettings")
	if gs and gs.has_signal("changed"): gs.changed.connect(func(sec): if sec == "debug": sync())

# the ground, the border and the mine of the art set in use, made the first time it is asked for
func _dress() -> void:
	var classic := BM.art() == "classic"
	if classic and _slab == null:
		_slab = Node3D.new(); _slab.name = "Classic"; add_child(_slab)
		_build_slab()
		_tiles = MeshInstance3D.new(); _tiles.name = "Tiles"; _tiles.position.y = TOP - 0.6; _slab.add_child(_tiles)
		_build_mine()
	if not classic and _ground == null:
		_ground = Ground.new(); _ground.name = "Ground"; add_child(_ground)
		_ground.build(gw, gh, TOP, BM.hex_of(team))
		_mine = GoldMine.new(); _mine.name = "GoldMine"; add_child(_mine)
		_settle()
	if _slab: _slab.visible = classic
	if _ground: _ground.visible = not classic; _mine.visible = not classic

# after the view has its battlefield: the base's floor is toned to it
func on_land(field) -> void:
	_dress()
	if _ground: _ground.on_land(field)

# what the minimap's picture from above shows of the base (map_pictures.gd): the ground, the mine and the buildings
func map_parts() -> Array:
	return [_slab, _ground, _mine].filter(func(n): return n != null) + models.values().map(func(r): return r.node)

# where a board sits in the battle: behind your tower, centred on the lane's line; in co-op player p's of n, side by side across it
static func world_pos(p := 0, n := 1) -> Vector3:
	GD.ensure()
	var gw_ := float(Sim.C("gridW"))
	var hw := (gw_ + 0.9) / 2 * BASE_S
	return Vector3(L.TOWER_X[0] - 3.3 - 0.6 - hw, 0, (p - (n - 1) / 2.0) * PITCH)

# the ground the build view frames: the board and most of the mine, whose outer side needs no more room than the view's
# margin gives it (framing all of it would push the board off the middle)
static func world_box(p := 0, n := 1) -> Rect2:
	GD.ensure()
	var gw_ := float(Sim.C("gridW")); var gh_ := float(Sim.C("gridH"))
	var c := world_pos(p, n)
	var hw := (gw_ + 0.9) / 2 * BASE_S; var hd := (gh_ + 0.9) / 2 * BASE_S
	var x0 := minf(c.x - hw, c.x + MINE_AT.x * BASE_S - 0.45) if n < 2 else c.x - ROW_DEEP * BASE_S
	return Rect2(x0, c.z - hd, c.x + hw - x0, hd * 2)

# inside its walls
static func wall_box(p: int, n: int) -> Rect2:
	var c := world_pos(p, n); var h := (float(Sim.C("gridW")) + 0.9) / 2 * BASE_S
	return Rect2(c.x - h, c.z - h, h * 2, h * 2)

# and of every base
static func row_box(n: int) -> Rect2:
	return world_box(0, n).merge(world_box(n - 1, n))

# puts it there
func stand(p: int, n: int) -> void:
	place_of = Vector2i(p, n)
	var whose := Players.of(p, n)
	if whose != team: team = whose; clear_models()
	position = world_pos(p, n)
	rotation.y = -PI / 2 if n > 1 else 0.0
	_settle()

func _settle() -> void:
	var row := place_of.y > 1
	if _mine: var at := ROW_MINE if row else MINE_AT; _mine.position = Vector3(at.x, 0, at.y)
	if _ground: _ground.set_row(row)

func tx(x: float) -> float: return x - (gw - 1) / 2.0
func tz(y: float) -> float: return y - (gh - 1) / 2.0

# ---------- Classic: the slab and the mine ----------
func _build_slab() -> void:
	var k := Kit.new(5)
	k.add(Kit.box(gw + 0.9, 0.5, gh + 0.9), "#8f8372", "stone", Vector3(0, 0.25, 0))
	k.add(Kit.box(gw + 0.3, 0.06, gh + 0.3), "#6e6458", "stone", Vector3(0, 0.5, 0))
	# a carved lip round the top and a darker skirt, so it reads as a game board
	for sz in [-1, 1]:
		k.add(Kit.box(gw + 0.95, 0.08, 0.12), "#5c5560", "stone", Vector3(0, 0.46, sz * (gh / 2.0 + 0.42)))
	for sx in [-1, 1]:
		k.add(Kit.box(0.12, 0.08, gh + 0.95), "#5c5560", "stone", Vector3(sx * (gw / 2.0 + 0.42), 0.46, 0))
	for sx in [-1, 1]:
		for sz in [-1, 1]:
			k.add(Kit.cyl(0.16, 0.2, 0.14, 10), "#e3b24f", "metal", Vector3(sx * (gw / 2.0 + 0.3), 0.55, sz * (gh / 2.0 + 0.3)))
			k.add(Kit.ball(0.07, 8, 5), "#e3b24f", "metal", Vector3(sx * (gw / 2.0 + 0.3), 0.64, sz * (gh / 2.0 + 0.3)))
	var m := MeshInstance3D.new(); m.name = "Slab"; m.mesh = k.bake(); m.position.y = TOP - 0.6; _slab.add_child(m)

func _build_mine() -> void:
	_slab_mine = Node3D.new(); _slab_mine.name = "GoldMine"
	_slab_mine.position = Vector3(tx(0) - 2.3, 0, tz(gh - 1) - 1)
	var k := Kit.new(9)
	k.add(Kit.box(1.6, 1.2, 1.0), "#8f8372", "stone", Vector3(0, 0.6, -0.3))
	k.add(Kit.box(1.75, 0.12, 1.1), "#6e6458", "stone", Vector3(0, 1.24, -0.3))
	k.add(Kit.box(0.7, 0.75, 0.05), "#2a1d14", "glow", Vector3(0, 0.38, 0.21))
	k.add(Kit.box(0.12, 0.9, 0.12), "#6a4428", "wood", Vector3(-0.4, 0.45, 0.25))
	k.add(Kit.box(0.12, 0.9, 0.12), "#6a4428", "wood", Vector3(0.4, 0.45, 0.25))
	k.add(Kit.box(1.0, 0.12, 0.14), "#6a4428", "wood", Vector3(0, 0.92, 0.25))
	k.add(Kit.box(0.6, 0.3, 0.4), "#55545c", "metal", Vector3(0.1, 0.3, 0.8))
	for sx in [-1, 1]:
		k.add(Kit.cyl(0.09, 0.09, 0.05, 10), "#3a3340", "metal", Vector3(0.1 + sx * 0.24, 0.12, 0.8), Vector3(0, 0, PI / 2))
	for i in 5:
		k.add(Kit.ball(0.1, 8, 6), "#e3b24f", "metal", Vector3(-0.05 + i * 0.07, 0.5, 0.8))
	# rails from the mouth
	for sx in [-1, 1]:
		k.add(Kit.box(0.04, 0.03, 1.3), "#55545c", "metal", Vector3(sx * 0.2, 0.02, 0.75))
	var m := MeshInstance3D.new(); m.mesh = k.bake(); _slab_mine.add_child(m)
	var lamp := OmniLight3D.new(); lamp.light_color = Color("#ffb347"); lamp.omni_range = 2.2; lamp.light_energy = 0.0; lamp.position = Vector3(0, 0.6, 0.6); lamp.name = "Lamp"
	_slab_mine.add_child(lamp)
	_slab.add_child(_slab_mine)

func _label3d(t: String, h: float) -> Label3D:
	var l := Label3D.new()
	l.text = t
	l.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	l.pixel_size = h / 64.0
	l.font_size = 48
	l.outline_size = 14
	l.modulate = Color("#f6e7c1")
	l.outline_modulate = Color(0.1, 0.06, 0.05, 0.95)
	l.no_depth_test = true
	l.render_priority = 5
	l.outline_render_priority = 4
	var f = load("res://godot/battle_ui/ui_skin.gd").font("display")
	if f: l.font = f
	return l

# a building's level high up on it, a gold number on a small dark disc (Evan, 2026-12-28, critic pass 26: "Build both"), on every base you can see
const BADGE := 0.42           # its width in tiles, and the least on the screen (px)
const BADGE_PX := 27.0
var _badge := BADGE           # its width now
static var _disc: Texture2D
func _level_badge(b) -> void:
	var m: Sprite3D = _levels.get(b.uid)
	if m == null:
		m = Sprite3D.new(); m.name = "Level%d" % b.uid
		m.texture = _disc_tex()
		m.billboard = BaseMaterial3D.BILLBOARD_ENABLED; m.shaded = false; m.no_depth_test = true; m.render_priority = 2
		m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var l := _label3d("", 0.34); l.name = "No"; l.outline_size = 0; l.modulate = Color("#ffe3a0"); l.render_priority = 3
		m.add_child(l); add_child(m); _levels[b.uid] = m
	var no: Label3D = m.get_node("No")
	no.text = str(b.level)
	_badge_size(m)
	var n: Node3D = models[b.uid].node; var c: Vector3 = n.get_meta("crest")   # near its highest point: what shows of it behind others
	var h := heart(b.def, b.rot, b.x, b.y, n.position.y + float(n.get_meta("top")) * 0.8)
	var top := Vector3(c.x, 0, c.z).rotated(Vector3.UP, -int(b.rot) * PI / 2) + n.position
	m.position = Vector3(lerpf(h.x, top.x, 0.5), h.y, lerpf(h.z, top.z, 0.5))

func _badge_size(m: Sprite3D) -> void:
	m.pixel_size = _badge / m.texture.get_width()
	var no: Label3D = m.get_node("No")
	no.pixel_size = _badge * 0.85 / 64.0

# seen from afar the badges grow, so that they can still be read; in a fight that shows the whole lane they would cover the buildings, and are gone
func _fit_badges() -> void:
	if _levels.is_empty(): return
	var cam := get_viewport().get_camera_3d()
	if cam == null or cam.is_position_behind(global_position): return
	var tile := cam.unproject_position(global_position + cam.global_basis.x.normalized() * BASE_S).distance_to(cam.unproject_position(global_position))
	var w := maxf(BADGE, load("res://godot/battle_ui/ui_skin.gd").px(BADGE_PX) / maxf(tile, 1.0))
	var on: bool = ctl.is_build() or w < 0.7
	if absf(w - _badge) > 0.01:
		_badge = w
		for uid in _levels: _badge_size(_levels[uid])
	for uid in _levels: _levels[uid].visible = on

static func _disc_tex() -> Texture2D:
	if _disc == null:
		var i := Image.create(64, 64, true, Image.FORMAT_RGBA8)
		for y in 64:
			for x in 64:
				var d := Vector2(x - 31.5, y - 31.5).length()
				var c := Color("#e3b24f") if d > 26.0 else Color(0.10, 0.07, 0.10, 0.94)
				i.set_pixel(x, y, Color(c, c.a * clampf(31.5 - d, 0.0, 1.0)))
		i.generate_mipmaps(); _disc = ImageTexture.create_from_image(i)
	return _disc

# ---------- keeping it in step with the battle ----------
# made again at once and without the dust: a new battle
func start_over() -> void:
	clear_models()
	for d in [_drops, _pops, _hops]: d.clear()
	_struck.clear()
	for uid in _waits: _waits[uid].queue_free()
	_waits.clear()
	for uid in _levels: _levels[uid].queue_free()
	_levels.clear()
	_unlocked = {}; _mine_lv = -1
	cursor = Vector2i(-1, -1); pointer = Vector2(-1e9, -1e9); hover = cursor
	quiet = true
	sync()
	quiet = false

# the side whose base it is
func side():
	return view_side if view_side != null else (ctl.st.sides[2 * mate] if mate >= 0 else ctl.side())

# is it being built now, yours or a partner's? The report's enemy base isn't
func _live() -> bool: return view_side == null
func _yours() -> bool: return view_side == null and mate < 0

# the building selected, when it is one of these
func _picked():
	if _yours(): return ctl.building(ctl.sel_uid) if ctl.look < 0 or 2 * ctl.look == ctl.me else null
	return ctl.building(ctl.sel_uid) if mate >= 0 and ctl.look == mate else null

func sync() -> void:
	if ctl == null or ctl.st.is_empty(): return
	var s = side()
	# a new art set: every model is made again, quietly, and the ghost too
	var art := BM.art()
	var switched := _art != "" and art != _art
	_art = art
	if switched and _ghost:
		_ghost.queue_free(); _ghost = null; _ghost_key = ""
	_dress()
	var fresh := []
	if not _unlocked.is_empty():
		for c in s.unlocked: if not _unlocked.has(c): fresh.append(c)
	if art == "classic": _classic_tiles(s)
	else: _ground.sync(s.unlocked, s.cells, _soon(s), BM.hex_of(team))
	for c in fresh: burst(Vector3(tx(c.x), TOP + 0.1, tz(c.y)), "unlock")
	_unlocked = s.unlocked.duplicate()
	# buildings: a model per building, made again when its level or path changes
	var seen := {}
	var prizes := 0
	for b in s.placed: if b.level >= 9: prizes += 1
	for b in s.placed:
		seen[b.uid] = true
		var def: Dictionary = b.def if not Sim.sings(b.def) else b.def.merged({"element": Sim.elementIn(s, b.def)}, true)
		var key := "%s|%d|%s|%d|%s|%s" % [def.id, b.level, b.path, b.rot, art, def.element]
		var r = models.get(b.uid)
		if r == null or r.key != key:
			var fresh_b: bool = r == null
			if r != null: r.node.queue_free()
			var n := BM.model(def, {"lv": b.level, "team": team, "rot": b.rot, "path": b.path if b.path != null else "", "roll": 2.6})
			n.name = "B%d" % b.uid
			n.position = Vector3(tx(b.x) + (b.w - 1) / 2.0, TOP - 0.02, tz(b.y) + (b.h - 1) / 2.0)
			add_child(n)
			models[b.uid] = {"node": n, "key": key, "b": b}
			if quiet or switched: pass
			elif fresh_b and ctl.is_build() and _live():
				_drops[b.uid] = 0.0
				burst(n.position + Vector3(0, 0.1, 0), "place")
			elif not fresh_b:
				_pops[b.uid] = 0.0
				burst(n.position + Vector3(0, 0.6, 0), "upgrade")
		BM.Trim.set_crowd(models[b.uid].node, prizes)
		_level_badge(b)
		# the path pick waiting: a bobbing gold mark over it
		var waits: bool = Sim.needsPath(b, b.level) and ctl.is_build() and _yours()
		var sleeps: bool = not waits and ctl.is_build() and _live() and (Sim.sleeps(ctl.st, b) or Sim.ebb(ctl.st, s, b))   # a Titan's Cradle, or any building under Tidecaller's Conch, quiet this round
		var says := "Zzz" if sleeps else "!"
		waits = waits or sleeps
		if waits and _waits.has(b.uid) and _waits[b.uid].text != says: _waits[b.uid].queue_free(); _waits.erase(b.uid)
		if waits and not _waits.has(b.uid):
			var l := _label3d(says, 0.6 if sleeps else 0.9); l.modulate = Color("#cfe0ff") if sleeps else Color("#ffd86a")
			add_child(l); _waits[b.uid] = l
		if _waits.has(b.uid):
			if not waits: _waits[b.uid].queue_free(); _waits.erase(b.uid)
			else: _waits[b.uid].position = heart(b.def, b.rot, b.x, b.y, TOP + BM.top_of(b.def) + float(models[b.uid].node.get_meta("trim_h", 0.0)) + 0.55)
	for uid in models.keys():
		if not seen.has(uid):
			var n: Node3D = models[uid].node
			if _live() and s.burnt != null and uid == s.burnt.uid and ctl.is_build() and not quiet:
				_ash = {"node": n, "b": s.burnt, "t": -1.0}   # it stands until burn(), when the camera is back at your base
			else:
				if not Sim.byUid(s, uid): burst(n.position + Vector3(0, 0.3, 0), "sell")
				n.queue_free()
			models.erase(uid)
			if _waits.has(uid): _waits[uid].queue_free(); _waits.erase(uid)
			if _levels.has(uid): _levels[uid].queue_free(); _levels.erase(uid)
	# someone builds where it burns, or the round begins: it is gone at once
	if not _ash.is_empty() and (not ctl.is_build() or Sim.tilesOf(_ash.b).any(func(c): return s.cells.has(c))): _ash_gone()
	_sync_marks(s)
	_sync_ley(s)
	_sync_roads(s)
	# the mine
	if s.mine != _mine_lv:
		if not _live(): _mine_lv = s.mine
		if _mine_lv >= 0 and s.mine > _mine_lv: burst(_mine_node().position + Vector3(0, 0.8, 0.7), "coins")
		_mine_lv = s.mine
	if art != "classic": _mine.set_level(s.mine, BM.hex_of(team))
	else: (_slab_mine.get_node("Lamp") as OmniLight3D).light_energy = 0.0 if s.mine == 0 else 0.6 + 0.15 * s.mine
	_refresh_marks()

# the Ley Line twist: a strip of light over its whole row, fainter where the tiles aren't open yet, so you can plan for it
func _sync_ley(s) -> void:
	if not s.twists.has("ley"):
		if _ley: _ley.queue_free(); _ley = null
		return
	var y := int(s.twists.ley.row)
	if _ley == null:
		_ley = MeshInstance3D.new(); _ley.name = "LeyLine"
		var pm := PlaneMesh.new(); pm.size = Vector2(gw, 1.0)
		_ley.mesh = pm
		var m := ShaderMaterial.new(); m.shader = LEY_SHADER
		_ley.material_override = m
		_ley.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(_ley)
	_ley.position = Vector3(0, TOP + 0.03, tz(y))
	var open := 0
	for x in gw: if s.unlocked.has(Vector2i(x, y)): open |= 1 << x
	_ley.material_override.set_shader_parameter("tiles", gw)
	_ley.material_override.set_shader_parameter("open", open)

# Split Lane: a marker on the front corner of each building that sends units, pointing at its road (_process turns it with the view)
func _sync_roads(s) -> void:
	var seen := {0: true}
	if ctl.riven():
		for b in s.placed:
			if b.def.kind != "spawner": continue
			seen[b.uid] = true
			_road_mark(b.uid, b.strip, _road_spot(Sim.tilesOf(b)))
	for uid in _roads.keys():
		if not seen.has(uid): _roads[uid].queue_free(); _roads.erase(uid)

func _road_spot(cells: Array) -> Vector3:
	var c: Vector2i = cells[0]   # the front row's leftmost tile
	for q in cells: if q.y > c.y or (q.y == c.y and q.x < c.x): c = q
	return Vector3(tx(c.x) - 0.22, TOP + 0.34, tz(c.y) + 0.3)

func _road_mark(uid: int, lane: int, at: Vector3) -> void:
	var m: Sprite3D = _roads.get(uid)
	if m == null:
		m = Sprite3D.new(); m.name = "Road%d" % uid
		m.no_depth_test = true; m.shaded = false; m.render_priority = 14 if uid == 0 else 6
		m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(m); _roads[uid] = m
	m.texture = load("res://godot/battle_ui/icons/road_%d.svg" % lane)
	m.pixel_size = 0.46 / maxf(1.0, m.texture.get_height())
	m.position = at
	m.set_meta("lane", lane)

# flat to the screen, its arrow along the ground toward its road, however the view is turned
func _turn_roads() -> void:
	if _roads.is_empty(): return
	var cam := get_viewport().get_camera_3d()
	if cam == null: return
	var b := cam.global_basis.orthonormalized()
	var up := b.inverse() * Vector3(0, 0, -1)   # where the top lane lies, seen from the camera
	var turned := b * Basis(Vector3(0, 0, 1), -atan2(up.x, up.y))
	for uid in _roads: _roads[uid].global_basis = turned.scaled(Vector3.ONE * BASE_S)

# every building's model gone, to be made again by the next sync() (a new battle, other team colours)
func clear_models() -> void:
	for uid in models: models[uid].node.queue_free()
	models.clear()
	if not _ash.is_empty(): _ash.node.queue_free(); _ash = {}
	_lit = null

# Classic's tiles: rebuilt each time (tiles unlock between rounds, buildings pave theirs)
func _classic_tiles(s) -> void:
	var k := Kit.new(5)
	var rr := Kit.rng(5)
	for y in gh:
		for x in gw:
			var c := Vector2i(x, y)
			var X := tx(x); var Z := tz(y)
			if s.cells.has(c):
				k.add(Kit.box(0.94, 0.07, 0.94), "#b8aa90", "stone", Vector3(X, 0.54, Z))
			elif s.unlocked.has(c):
				k.add(Kit.box(0.94, 0.08, 0.94), "#7db24b", "leaf", Vector3(X, 0.54, Z))
				for i in 3:
					k.add(Kit.cone(0.035, 0.1 + rr.call() * 0.06, 4), "#72b14c" if i % 2 else "#4f9a45", "leaf", Vector3(X + (rr.call() - 0.5) * 0.7, 0.62, Z + (rr.call() - 0.5) * 0.7))
			else:
				k.add(Kit.box(0.94, 0.1, 0.94), "#5c5560", "stone", Vector3(X, 0.55, Z))
				for i in 2:
					var sc: float = 0.28 + rr.call() * 0.2
					k.add(BM._dodeca(0.4), "#6e6874", "stone", Vector3(X + (rr.call() - 0.5) * 0.55, 0.62, Z + (rr.call() - 0.5) * 0.55), Vector3(0, rr.call() * 6, 0), Vector3(sc * (0.7 + rr.call() * 0.6), sc * (0.5 + rr.call() * 0.4), sc * (0.7 + rr.call() * 0.6)))
	_tiles.mesh = k.bake()

# the tiles that open after this round
func _soon(s) -> Dictionary:
	var out := {}
	if not _live(): return out
	var per := Sim.perRound(s)
	var order: Array = Sim.gridOf(s)[1]
	var n0: int = Sim.openedBy(s, ctl.st.round)
	for i in range(n0, mini(order.size(), n0 + per)): out[order[i]] = true
	return out

# the rule relics' markers: one bobbing gold gem per relic over each building it affects (its name on hover in the
# details panel), and the Mixed Ranks Pennant's flag on the board's back corner with its bonus
const RELIC_COL := {"r_skyhook": "#9fd8ff", "r_lone": "#ffd86a", "r_lattice": "#c8f07a", "r_hermit": "#ffb45a", "r_both": "#7fb2ff", "r_bell": "#fff0b8", "r_gem": "#6fe6f5", "r_acorn": "#a6e05a", "r_thread": "#c77bff"}
func _sync_marks(s) -> void:
	for c in _marks.get_children(): c.queue_free()
	var rm: Dictionary = ctl.relic_marks(s)
	for b in s.placed:
		var mk: Array = rm.by.get(b.uid, [])
		var top: float = TOP + maxf(clampf(BM.top_of(b.def), 1.0, 2.4), 2.05 if b.level >= 2 else 0.0) + 0.25   # over the banners
		var corner: Vector2i = Sim.tilesOf(b)[0]   # the back row's rightmost tile
		for c in Sim.tilesOf(b):
			if c.y == corner.y: corner = c
		for i in mk.size():
			var gm := MeshInstance3D.new(); gm.mesh = BM._octa(0.09)
			var mat := StandardMaterial3D.new(); mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; mat.albedo_color = Color(RELIC_COL.get(mk[i], "#ffd86a"))
			gm.material_override = mat
			gm.position = Vector3(tx(corner.x) + 0.28 - i * 0.24, top, tz(corner.y) - 0.25)
			gm.set_meta("bob", i)
			_marks.add_child(gm)
	if rm.pennant != null:
		var cx := -(gw / 2.0 + 0.3); var cz := -(gh / 2.0 + 0.3)
		var m := Ground.flag(BM.hex_of(team))       # Ink Legend's own, planted on the corner pier
		if m: m.position = Vector3(cx, 0.98, cz)
		else:
			var k := Kit.new(3)
			k.add(Kit.cyl(0.035, 0.035, 1.1, 6), "#6a4428", "wood", Vector3(cx, 0.55 + 0.55, cz))
			k.add(Kit.box(0.5, 0.32, 0.02), "#c8473b", "cloth", Vector3(cx + 0.27, 1.45, cz))
			m = MeshInstance3D.new(); m.mesh = k.bake()
		_marks.add_child(m)
		var l := _label3d("+%d%%" % rm.pennant.pct, 0.3); l.position = Vector3(cx, 1.95, cz); _marks.add_child(l)

# The traits each building's units have where buildings share them, as a row of badges over it. While one is being placed they are over
# every building, as they would be with it standing at `at`, and those it would bring are bigger; else over the picked one and those beside it
const TRAIT_PX := 0.34
var _ghost_row := false       # the ghost has such a row, so its price goes over it
func _show_traits(s, picked, gdef, at: Vector2i) -> void:
	for c in _shared.get_children(): c.free()
	_ghost_row = false
	if gdef == null and picked == null: return
	var pits: bool = s.placed.any(func(x): return _skins(x.def)) or (gdef != null and _skins(gdef))
	if not Sim.shares(s) and not pits: return
	if gdef == null:
		for b in [picked] + (Sim.neighbors(s, picked) if Sim.shares(s) else []): _trait_row(b.def, heart(b.def, b.rot, b.x, b.y, 0.0), Sim.traitsOn(s, b), [])
		return
	var g = null   # the one being placed, as if it stood there
	var near := []
	var all := Sim.traitsIn(s)
	if ghost_at.x > -99 and ghost_fits:
		g = Sim.Building.new(); g.def = gdef; g.x = at.x; g.y = at.y; g.rot = ctl.rot
		near = Sim.neighbors(s, g)
		if gdef.has("trait") and not all.has(gdef.trait): all.append(gdef.trait)
		var own: Array = [gdef.trait] if gdef.has("trait") else []
		var will := Sim.traitsWith(s, gdef, near, all)
		_ghost_row = will.size() > 0
		_trait_row(gdef, heart(gdef, ctl.rot, at.x, at.y, 0.32), will, will.filter(func(t): return not own.has(t)))
	for b in s.placed:
		var now := Sim.traitsOn(s, b)
		var then := now if g == null else Sim.traitsWith(s, b.def, Sim.neighbors(s, b) + ([g] if Sim.has_same(near, b) else []), all)
		_trait_row(b.def, heart(b.def, b.rot, b.x, b.y, 0.0), then, then.filter(func(t): return not now.has(t)))

static func _skins(def: Dictionary) -> bool: return def.get("unit") != null and def.unit.traits.has("chimera")

# a row of badges over a building, facing the camera; news: those that are new to it
func _trait_row(def: Dictionary, at: Vector3, ids: Array, news: Array) -> void:
	var wide := 0.0
	var size := func(id: String) -> float: return TRAIT_PX * (1.45 if news.has(id) else 1.0)
	for id in ids: wide += size.call(id) + 0.03
	var x := -wide / 2.0
	for id in ids:
		var w: float = size.call(id)
		var m := Sprite3D.new()
		m.texture = TraitMark.icon(id, 128)
		m.set_meta("trait", id); m.set_meta("new", news.has(id))
		m.pixel_size = w / maxf(1.0, m.texture.get_width())
		m.offset = Vector2((x + w / 2.0 + 0.015) / m.pixel_size, 0)   # along the screen, so the row is level however the view is turned
		m.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		m.no_depth_test = true; m.shaded = false; m.render_priority = 15
		m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		m.position = at + Vector3(0, TOP + clampf(BM.top_of(def), 0.6, 2.4) + 0.1, 0)
		_shared.add_child(m)
		x += w + 0.03

# the middle of a building as a point over one of its own tiles: its box's middle, or the tile nearest it when that is a
# notch or a hole
func heart(def: Dictionary, rot: int, x: int, y: int, h: float) -> Vector3:
	var t: Array = Sim.tiles(def, rot)
	var m := Vector2(Sim.foot(def, rot) - Vector2i.ONE) / 2.0
	for c in [Vector2i(floori(m.x), floori(m.y)), Vector2i(ceili(m.x), floori(m.y)), Vector2i(floori(m.x), ceili(m.y)), Vector2i(ceili(m.x), ceili(m.y))]:
		if not t.has(c): m = Vector2(ctl.mid_first(def, rot)[0]); break
	return Vector3(tx(x) + m.x, h, tz(y) + m.y)

# the glowing tiles, the ghost, the selection outline and the link lines: cheap, so redone on every change and move
func _refresh_marks() -> void:
	if not _yours():
		for c in _glows: _glows[c].visible = false
		ghost_at = Vector2i(-99, -99)
		_place_ghost(null, Vector2i.ONE, ghost_at, side())
		var picked = _picked()
		if _glows.has(cursor): _glow(cursor, 5)
		_outline(picked)
		_draw_links(side(), picked, null, Vector2i.ZERO, Vector2i.ONE)
		_show_traits(side(), picked, null, Vector2i.ZERO)
		return
	var s = ctl.side()
	var build: bool = ctl.is_build()
	var ok: Dictionary = ctl.ok_cells() if build else {}
	var spot := Vector2(-1e9, -1e9)
	if cursor.x >= 0: spot = Vector2(cursor) + Vector2(0.5, 0.5)
	elif pointer.x > -0.6 and pointer.x < gw + 0.6 and pointer.y > -0.6 and pointer.y < gh + 0.6: spot = pointer
	var ghost_cells := {}             # tile -> free (true) or blocked (false)
	var def = GD.DEF.get(ctl.sel_card) if ctl.sel_card != "" else null
	var f := Vector2i.ONE
	ghost_at = Vector2i(-99, -99); ghost_fits = false; ghost_afford = true; ghost_swap = false
	if build and def != null and spot.x > -1e8:
		f = ctl.foot(def)
		ghost_at = _ghost_spot(s, def, f, spot)
		ghost_fits = Sim.canPlace(s, def, ghost_at.x, ghost_at.y, ctl.rot)
		ghost_afford = s.gold >= ctl.price(def)
		ghost_swap = not ghost_fits and not ctl.in_the_way(ghost_at).is_empty()
		for c in Sim.tilesAt(def, ghost_at.x, ghost_at.y, ctl.rot): ghost_cells[c] = s.unlocked.has(c) and not s.cells.has(c)
	var at := ghost_at
	# the next tiles to open: gold pins
	var soon := _soon(s) if build else {}
	# modes: 1 a tile it could go on (faint, the ghost is the star), 2 the ghost's footprint where it fits, 3 a blocked
	# tile under it (red, crossed), 4 a tile opening next round, 5 the controller's cursor, 6 a free tile under a ghost
	# that doesn't fit
	for c in _glows:
		var mode := 0
		if ghost_cells.has(c): mode = 2 if ghost_fits or ghost_swap else (6 if ghost_cells[c] else 3)
		elif ok.has(c): mode = 1
		elif soon.has(c) and not s.unlocked.has(c): mode = 4
		if c == cursor and mode == 0: mode = 5
		_glow(c, mode)
	_place_ghost(def, f, at, s)
	var b = _picked()
	_outline(b)
	_draw_links(s, b, def if ghost_at.x > -99 and ghost_fits else null, at, f)
	_show_traits(s, b, def if build else null, at)

# a tile's glow, by the modes above (0: none)
func _glow(c: Vector2i, mode: int) -> void:
	var m: MeshInstance3D = _glows[c]
	var mat: ShaderMaterial = m.material_override
	m.visible = mode > 0
	if mode == 0: return
	var col: Color = [Color(0, 0, 0), Color("#ffd77a"), FIT_COL, BAD_COL, Color("#e8c477"), Color("#fff4d0"), Color("#ff8a6a")][mode] if not (mode == 2 and ghost_swap) else SWAP_COL
	mat.set_shader_parameter("col", col)
	var top_sh: Shader = TILE_TOP_SHADER if mode == 3 else TILE_SHADER
	if mat.shader != top_sh: mat.shader = top_sh
	mat.set_shader_parameter("fill", [0.0, 0.035, 0.12, 0.3, 0.0, 0.18, 0.08][mode])
	mat.set_shader_parameter("edge", [0.0, 0.32, 1.7, 1.3, 0.8, 1.4, 0.7][mode])
	mat.set_shader_parameter("dash", 1.0 if mode == 4 else 0.0)
	mat.set_shader_parameter("cross", 1.0 if mode == 3 else 0.0)

# the selected building's outline, gold on ink. It shows through what stands in front of it: the models' own bases are as tall as
# it is and the ones before hide it, so it couldn't be seen (four readers of pictures, 2026-12-24: which building did I click?)
func _outline(b) -> void:
	for c in _sel.get_children(): c.queue_free()
	if b != null:
		var at_b := Transform3D(Basis(Vector3.UP, -b.rot * PI / 2), Vector3(tx(b.x) + (b.w - 1) / 2.0, TOP + 0.05, tz(b.y) + (b.h - 1) / 2.0))
		for k in 2:
			var gm := StandardMaterial3D.new(); gm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; gm.albedo_color = Color([Color("#2a1806"), Color("#ffdf6e")][k])
			gm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; gm.no_depth_test = true; gm.render_priority = 8 + k
			for e in Shape.bars(Shape.shape_of(b.def), 0.0, 0.0, [0.2, 0.1][k], 0.03):
				var bx := MeshInstance3D.new(); bx.mesh = e[0]
				bx.material_override = gm; bx.transform = at_b * e[1]; bx.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				_sel.add_child(bx)

# where the ghost goes for a pointer at spot (tiles): just where a tap on that tile places it (battle_controller.gd
# anchor_for); if nothing fits there, its middle tile under the pointer, kept on the board, shown red
func _ghost_spot(_s, def: Dictionary, f: Vector2i, spot: Vector2) -> Vector2i:
	var c := _pointer_tile(spot)
	var a: Vector2i = ctl.anchor_for(c.x, c.y)
	if a.x > -99: return a
	a = c - ctl.mid_first(def, ctl.rot)[0]
	return Vector2i(clampi(a.x, 0, gw - f.x), clampi(a.y, 0, gh - f.y))

func _pointer_tile(p: Vector2) -> Vector2i:
	return Vector2i(clampi(floori(p.x), 0, gw - 1), clampi(floori(p.y), 0, gh - 1))

# the hologram: made when the card or its turn changes (a Turn spins it a quarter), then glides to where it goes
func _place_ghost(def, f: Vector2i, at: Vector2i, s) -> void:
	var gkey := ""
	if at.x > -99: gkey = "%s|%d" % [ctl.sel_card, ctl.rot]
	if gkey != _ghost_key:
		var was: Node3D = _ghost
		var same_card: bool = _ghost != null and gkey != "" and _ghost_card == ctl.sel_card
		if _ghost: _ghost.queue_free(); _ghost = null
		_ghost_key = gkey
		if gkey != "":
			_ghost = BM.model(ctl.as_here(def), {"lv": ctl.card_level(ctl.sel_card), "path": ctl.card_path(ctl.sel_card), "team": team, "rot": ctl.rot, "no_guard": true})
			_ghost.name = "Ghost"
			for mi in _ghost.find_children("*", "MeshInstance3D", true, false):
				var m := mi as MeshInstance3D
				m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				if _ghost.get_meta("art") == "ink": m.material_override = _holo_for(null)
				else: for si in m.mesh.get_surface_count(): m.set_surface_override_material(si, _holo_for(m.mesh.surface_get_material(si)))
			add_child(_ghost)
			_ghost_h = clampf(BM.top_of(def), 0.6, 2.6)
			if same_card:
				_ghost.position = was.position
				_ghost_spin = PI / 2 if not calm else 0.0
				_ghost_fade = 1.0
			else:
				_ghost_fade = 0.0 if not calm else 1.0
				_ghost.position = _ghost_target(at, f)
			_ghost_card = ctl.sel_card
		else:
			_ghost_card = ""
	if _roads.has(0) and (_ghost == null or ctl.road() < 0): _roads[0].queue_free(); _roads.erase(0)
	if _ghost != null and ctl.road() >= 0: _road_mark(0, ctl.road(), _road_spot(Sim.tilesAt(def, at.x, at.y, ctl.rot)))
	_cost.visible = _ghost != null
	_coin.visible = _ghost != null and _coin.texture != null
	if _ghost == null: return
	if ctl.carried() != null: _cost.visible = false; _coin.visible = false   # placing it again is free
	_ghost_goal = _ghost_target(at, f)
	var col := FIT_COL if ghost_fits else (SWAP_COL if ghost_swap else BAD_COL)
	for hm in _holo_list:
		(hm as ShaderMaterial).set_shader_parameter("col", col)
		(hm as ShaderMaterial).set_shader_parameter("calm", 1.0 if calm else 0.0)
	# the price over it
	var pr := roundi(ctl.price(def))
	_cost.text = CT.whole(pr)
	_cost.modulate = Color("#ff6a50") if not ghost_afford else Color("#ffe8a6")
	var font: Font = _cost.font if _cost.font else ThemeDB.fallback_font
	var tw: float = font.get_string_size(_cost.text, HORIZONTAL_ALIGNMENT_LEFT, -1, _cost.font_size).x * _cost.pixel_size
	var cw := 0.3
	var W := cw + 0.06 + tw
	_cost.offset = Vector2((-W / 2 + cw + 0.06 + tw / 2) / _cost.pixel_size, 0)
	if _coin.texture: _coin.offset = Vector2((-W / 2 + cw / 2) / _coin.pixel_size, 0)
	_coin.modulate = Color(1, 0.55, 0.5) if not ghost_afford else Color.WHITE

func _ghost_target(at: Vector2i, f: Vector2i) -> Vector3:
	return Vector3(tx(at.x) + (f.x - 1) / 2.0, TOP + 0.03, tz(at.y) + (f.y - 1) / 2.0)

static func _holo_for(m: Material) -> Material:
	if _holo.has(m): return _holo[m]
	var h := ShaderMaterial.new(); h.shader = HOLO_SHADER; h.render_priority = 11
	if m is ShaderMaterial:
		var t = (m as ShaderMaterial).get_shader_parameter("tex")
		if t != null: h.set_shader_parameter("tex", t)
		var tn = (m as ShaderMaterial).get_shader_parameter("tint")
		if tn != null: h.set_shader_parameter("tint", tn)
	elif m is BaseMaterial3D:
		var c := (m as BaseMaterial3D).albedo_color
		h.set_shader_parameter("tint", Vector3(c.r, c.g, c.b) * 1.3)
	elif m == null: h.set_shader_parameter("ink", 1.0)      # an Ink Legend building: what it is made of is in its corners
	var d := ShaderMaterial.new(); d.shader = DEPTH_SHADER; d.render_priority = 10; d.next_pass = h
	_holo[m] = d
	_holo_list.append(h)
	return d

# the ghost's foot on the screen (the touch Place button sits under it), or Vector2.INF with no ghost
func ghost_screen(cam: Camera3D) -> Vector2:
	if _ghost == null or ghost_at.x <= -99: return Vector2.INF
	var f: Vector2i = ctl.foot(GD.DEF[ctl.sel_card])
	var out := Vector2.INF      # the side of it that is lowest on the screen, however the view is turned
	for q in [Vector3(0, 0, f.y), Vector3(0, 0, -f.y), Vector3(f.x, 0, 0), Vector3(-f.x, 0, 0)]:
		var p: Vector3 = global_transform * (Vector3(_ghost_goal.x, TOP, _ghost_goal.z) + q / 2.0)
		if cam.is_position_behind(p): return Vector2.INF
		var at := cam.unproject_position(p)
		if out == Vector2.INF or at.y > out.y + 0.5: out = at
	return out

static func _casts(def: Dictionary) -> bool: return def.get("unit") != null and def.unit.traits.has("recast")

# the aura (gold) lines, and a Casting Floor's (blue) to the building it copies: for the ghost what it would touch, for a selection what it touches
func _draw_links(s, b, gdef, at: Vector2i, f: Vector2i) -> void:
	var lines := []   # [from, to, colour, alpha]
	var centre := func(x) -> Vector3: return heart(x.def, x.rot, x.x, x.y, TOP + 0.15)
	if gdef != null:
		var c := heart(gdef, ctl.rot, at.x, at.y, TOP + 0.15)
		var near := {}
		for q in Sim.tilesAt(gdef, at.x, at.y, ctl.rot):
			for o in Sim.SIDES:
				var u = s.cells.get(q + o)
				if u != null: near[u] = true
		for u in near:
			var n = Sim.byUid(s, u)
			if n == null: continue
			if _casts(gdef) and n.def.kind == "spawner" and not _casts(n.def): lines.append([centre.call(n), c, Color("#8fe0ff"), 0.9])
			if (gdef.kind == "aura" and n.def.kind == "spawner") or (gdef.kind == "spawner" and n.def.kind == "aura"): lines.append([c, centre.call(n), Color("#ffd24a"), 0.9])
	elif b != null:
		var c: Vector3 = centre.call(b)
		if b.def.kind == "aura":
			for n in Sim.auraTouch(s, b):
				if n.def.kind == "spawner": lines.append([c, centre.call(n), Color("#ffd24a"), 0.9])
		else:
			for a in s.placed:
				if a.def.kind == "aura" and Sim.auraTouch(s, a).has(b): lines.append([centre.call(a), c, Color("#ffd24a"), 0.9])
				if is_same(Sim.recast(s, a), b): lines.append([c, centre.call(a), Color("#8fe0ff"), 0.9])
			var of = Sim.recast(s, b)   # the Casting Floor: whose units it spawns
			if of != null: lines.append([centre.call(of), c, Color("#8fe0ff"), 0.9])
	if lines.is_empty():
		_links.mesh = null; return
	var im := ImmediateMesh.new()
	im.surface_begin(Mesh.PRIMITIVE_TRIANGLES)
	for ln in lines:
		var a: Vector3 = ln[0]; var e: Vector3 = ln[1]
		var d := e - a
		var len := d.length()
		var side := Vector3(-d.z, 0, d.x).normalized() * 0.06
		var hgt := 0.35 + len * 0.18
		var N := 14
		for i in N:
			var t0 := float(i) / N; var t1 := float(i + 1) / N
			var p0 := a + d * t0 + Vector3(0, sin(t0 * PI) * hgt, 0)
			var p1 := a + d * t1 + Vector3(0, sin(t1 * PI) * hgt, 0)
			var col: Color = Color(ln[2], ln[3])
			for q in [[p0 - side, t0, 0.0], [p0 + side, t0, 1.0], [p1 + side, t1, 1.0], [p0 - side, t0, 0.0], [p1 + side, t1, 1.0], [p1 - side, t1, 0.0]]:
				im.surface_set_color(col); im.surface_set_uv(Vector2(q[1] * len, q[2])); im.surface_add_vertex(q[0])
	im.surface_end()
	_links.mesh = im

# ---------- pointer and cursor ----------
func set_hover(c: Vector2i) -> void:
	set_pointer(Vector2(c) + Vector2(0.5, 0.5) if c.x >= 0 else Vector2(-1e9, -1e9))

# the pointer on the board in tiles (point_at), or far away for none
func set_pointer(p: Vector2) -> void:
	var c := Vector2i(floori(p.x), floori(p.y))
	if c.x < 0 or c.x >= gw or c.y < 0 or c.y >= gh: c = Vector2i(-1, -1)
	# redrawn only when what it shows can change: the tile under it
	var k := _pointer_key(p)
	var same: bool = c == hover and k == _pointer_key(pointer)
	pointer = p
	hover = c
	if not same and ctl and not ctl.st.is_empty(): _refresh_marks()

func _pointer_key(p: Vector2) -> Vector3i:
	var inside := p.x > -0.6 and p.x < gw + 0.6 and p.y > -0.6 and p.y < gh + 0.6
	if not inside: return Vector3i(0, 0, -1)
	var c := _pointer_tile(p)
	return Vector3i(c.x, c.y, 1)

func set_cursor(c: Vector2i) -> void:
	cursor = c
	if ctl and not ctl.st.is_empty(): _refresh_marks()

func move_cursor(d: Vector2i) -> bool:
	if cursor.x < 0:
		cursor = Vector2i(gw / 2, gh / 2)
	else:
		var n := cursor + d
		if n.x < 0 or n.x >= gw or n.y < 0 or n.y >= gh: return false
		cursor = n
	_refresh_marks()
	return true

# where a point of the screen meets the board's top, in tiles (tile (x, y) spans x..x+1), off the board too; or
# Vector2(-1e9, -1e9) if it doesn't meet it
func point_at(cam: Camera3D, p: Vector2) -> Vector2:
	var inv := global_transform.affine_inverse()
	var o := inv * cam.project_ray_origin(p)
	var d := (inv.basis * cam.project_ray_normal(p)).normalized()
	if absf(d.y) < 1e-4: return Vector2(-1e9, -1e9)
	var t := (TOP - o.y) / d.y
	if t < 0: return Vector2(-1e9, -1e9)
	var h := o + d * t
	return Vector2(h.x + gw / 2.0, h.z + gh / 2.0)

# the tile under a point of the screen, or (-1, -1)
func cell_at(cam: Camera3D, p: Vector2) -> Vector2i:
	var inv := global_transform.affine_inverse()
	var o := inv * cam.project_ray_origin(p)
	var d := (inv.basis * cam.project_ray_normal(p)).normalized()
	if absf(d.y) < 1e-4: return Vector2i(-1, -1)
	var t := (TOP - o.y) / d.y
	if t < 0: return Vector2i(-1, -1)
	var h := o + d * t
	var x := floori(h.x + gw / 2.0); var y := floori(h.z + gh / 2.0)
	if x < 0 or x >= gw or y < 0 or y >= gh: return Vector2i(-1, -1)
	return Vector2i(x, y)

# every building under a point of the screen, the one the player sees there first (picking.gd)
func stack_at(cam: Camera3D, p: Vector2) -> Array:
	return Picking.stack(self, side().cells, cam, p, get_viewport().get_visible_rect().size.y / 1080.0)

# how far from the camera a building is under that point, INF when only its tile, or its edge, is there
func depth_at(cam: Camera3D, p: Vector2, uid: int) -> float:
	return Picking.depth(models[uid].node, cam, p) if models.has(uid) else INF

# the building a click there takes, or 0
func building_at(cam: Camera3D, p: Vector2) -> int:
	var l := stack_at(cam, p)
	return l[0] if l.size() else 0

# the building the pointer would take, lit up (0: none)
func set_lit(uid: int) -> void:
	var r = models.get(uid)
	var n: Node3D = r.node if r != null else null
	if is_same(n, _lit): return
	if is_instance_valid(_lit): Picking.light(_lit, false)
	_lit = n
	if n != null: Picking.light(n, true)

# good or bad against (matchups.gd): while an enemy is pointed at, the buildings whose units beat it get a rim and those it beats
# go dark. foe: that enemy, {} for none
var _answers := {}          # the model's node -> how it is marked
var _answers_key := ""
func show_answers(foe: Dictionary) -> void:
	if foe.is_empty() and _answers.is_empty(): return
	var placed: Array = ctl.side().placed.filter(func(b): return models.has(b.uid)) if not foe.is_empty() and _yours() else []
	var key := str(foe) + str(Match.UI.colorblind) + str(placed.map(func(b): return [b.level, b.path, models[b.uid].node.get_instance_id()]))
	if key == _answers_key: return
	_answers_key = key
	for n in _answers:
		if is_instance_valid(n): Picking.overlay(n, null)
	_answers.clear()
	for b in placed:
		var how: int = Match.beats(Match.of_def(ctl, b.def, b), foe, Match.ring_on(ctl))
		if how == 0: continue
		var n: Node3D = models[b.uid].node
		_answers[n] = how
		Picking.overlay(n, Match.model_overlay(how))

# a tile's place on the screen (the tutorial's highlight and the controller's prompts)
func cell_screen(cam: Camera3D, c: Vector2i) -> Vector2:
	return cam.unproject_position(global_transform * Vector3(tx(c.x), TOP, tz(c.y)))

func building_screen(cam: Camera3D, uid: int) -> Vector2:
	var r = models.get(uid)
	if r == null: return Vector2.INF
	return cam.unproject_position(global_transform * heart(r.b.def, r.b.rot, r.b.x, r.b.y, TOP + minf(0.55, BM.top_of(r.b.def) * 0.6)))

# where its units come out of building uid, in the world, or null (godot/battle/entrances.gd)
func door(uid: int):
	var r = models.get(uid)
	return null if r == null else global_transform * heart(r.b.def, r.b.rot, r.b.x, r.b.y, TOP + BM.top_of(r.b.def) * 0.55)

# the middles of your tiles on the screen, and what the gold mine and your tower's foot cover there (the build phase's price tags)
func tiles_on(cam: Camera3D) -> Array:
	return ctl.side().unlocked.keys().map(func(c): return cell_screen(cam, c))

# from where to where across the screen the base stands
func span(cam: Camera3D) -> Vector2:
	var xs := [Vector2i(0, 0), Vector2i(gw - 1, 0), Vector2i(0, gh - 1), Vector2i(gw - 1, gh - 1)].map(func(c): return cell_screen(cam, c).x)
	return Vector2(xs.min(), xs.max())

func mine_box(cam: Camera3D) -> Rect2:
	return _box_on(cam, _mine_node().global_position, 1.45, 1.3)

# the mine's outline on the screen, as it is modelled at its level; empty while a part of it is behind the camera
func mine_outline(cam: Camera3D) -> PackedVector2Array:
	var out := PackedVector2Array()
	for m in _mine_node().find_children("*", "MeshInstance3D", true, false):
		if m.mesh == null or not m.visible: continue
		if not _hulls.has(m.mesh): _hulls = {m.mesh: m.mesh.create_convex_shape(true, false).points}
		for v in _hulls[m.mesh]:
			var q: Vector3 = m.global_transform * v
			if cam.is_position_behind(q): return PackedVector2Array()
			out.append(cam.unproject_position(q))
	return Geometry2D.convex_hull(out) if out.size() > 2 else PackedVector2Array()
var _hulls := {}   # the mine's mesh -> its hull's corners

# the ground your base covers on the screen, and with a rim its wall too
func outline(cam: Camera3D, rim := 0.0) -> PackedVector2Array:
	var out := PackedVector2Array()
	for c in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]:
		var q := global_transform * Vector3(c.x * (gw / 2.0 + rim), TOP, c.y * (gh / 2.0 + rim))
		if cam.is_position_behind(q): return PackedVector2Array()
		out.append(cam.unproject_position(q))
	return out

func tower_box(cam: Camera3D) -> Rect2:
	return _box_on(cam, Vector3(L.TOWER_X[0], 0, 0), 1.5, 2.0)

static func _box_on(cam: Camera3D, at: Vector3, r: float, high: float) -> Rect2:
	var out := Rect2()
	for i in 8:
		var q := at + Vector3(r if i & 1 else -r, high if i & 2 else 0.0, r if i & 4 else -r)
		if cam.is_position_behind(q): q = at
		var p := cam.unproject_position(q)
		out = Rect2(p, Vector2.ZERO) if i == 0 else out.expand(p)
	return out

func mine_screen(cam: Camera3D) -> Vector2:
	return cam.unproject_position(_mine_node().global_position + Vector3(0, 1.0, 0))

func _mine_node() -> Node3D:
	return _slab_mine if BM.art() == "classic" else _mine

# ---------- Ashfall (Sim.ashfall) ----------
const BURN_TIME := 2.6
# sets your burnt building alight; false when there is none to show. It blackens, sinks into its own fire and leaves smoke
func burn() -> bool:
	if _ash.is_empty() or _ash.t >= 0.0: return false
	_ash.t = 0.0
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.albedo_color = Color(0.09, 0.05, 0.04, 0.0)
	_ash.dark = m
	# its lights go out first: over a sheet of light or a top roll's gems the char would be a black board
	BM.douse(_ash.node)
	if _ash.node.get_meta("art") == "ink": return true      # its own shaders burn it away (_burning)
	for x in _ash.node.find_children("*", "MeshInstance3D", true, false): x.material_overlay = m
	return true

func ash_screen(cam: Camera3D) -> Vector2:
	return cam.unproject_position(global_transform * heart(_ash.b.def, _ash.b.rot, _ash.b.x, _ash.b.y, TOP + 0.6)) if not _ash.is_empty() else Vector2.INF

func _ash_gone() -> void:
	for c in Sim.tilesOf(_ash.b): burst(Vector3(tx(c.x), TOP + 0.1, tz(c.y)), "ash")
	burst(heart(_ash.b.def, _ash.b.rot, _ash.b.x, _ash.b.y, TOP + 0.3), "coins")
	_ash.node.queue_free()
	_ash = {}

func _burning(dt: float) -> void:
	if _ash.is_empty() or _ash.t < 0.0: return
	var was: float = _ash.t
	_ash.t += dt
	var k: float = _ash.t / BURN_TIME
	if k >= 1.0: _ash_gone(); return
	(_ash.dark as StandardMaterial3D).albedo_color.a = clampf(k * 1.5, 0.0, 0.92)
	if _ash.node.get_meta("art") == "ink":
		for x in _ash.node.find_children("*", "MeshInstance3D", true, false): x.set_instance_shader_parameter("look", Vector4(k * 0.9, 0, 0, 0))
	if not calm: _ash.node.scale = Vector3(1, lerpf(1.0, 0.3, smoothstep(0.45, 1.0, k)), 1)
	if int(was / 0.16) == int(_ash.t / 0.16) and was > 0.0: return
	for c in Sim.tilesOf(_ash.b): burst(Vector3(tx(c.x), TOP + 0.15 + randf() * 0.5 * (1.0 - k), tz(c.y) + 0.15), "fire")

# ---------- life ----------
func hop_spawners() -> void:
	if ctl == null: return
	var i := 0
	for b in side().placed:
		if b.def.kind == "spawner":
			_hops[b.uid] = -0.06 * i
			i += 1

# a big bonus went off (bonus_signs.gd): the buildings behind it light up in its colour and fade. Never with Calm effects
const STRIKE := 1.3
func strike(uids: Array, col: Color, k := 1.0) -> void:
	_strike_over()
	if calm: return
	if _struck_mat == null:
		var rim := StandardMaterial3D.new()
		rim.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; rim.cull_mode = BaseMaterial3D.CULL_FRONT; rim.grow = true
		_struck_mat = StandardMaterial3D.new()
		_struck_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		_struck_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA      # laid over, not added: the buildings are pale already
		_struck_mat.next_pass = rim
	_struck_mat.albedo_color = Color(col, 0.0)
	(_struck_mat.next_pass as StandardMaterial3D).albedo_color = col
	_struck_t = 0.0; _struck_k = k
	for uid in uids:
		if not models.has(uid): continue
		_struck.append(models[uid].node)
		Picking.overlay(models[uid].node, _struck_mat)
	_strike_step(0.0)

func _strike_step(dt: float) -> void:
	if _struck.is_empty(): return
	_struck_t += dt
	if _struck_t >= STRIKE: _strike_over(); return
	var a := minf(1.0, _struck_t / 0.12 + 0.3) * (1.0 - smoothstep(0.35, 1.0, _struck_t / STRIKE)) * _struck_k
	_struck_mat.albedo_color.a = 0.5 * a
	(_struck_mat.next_pass as StandardMaterial3D).grow_amount = 0.09 * a

func _strike_over() -> void:
	for n in _struck:
		if not is_instance_valid(n): continue
		if is_same(n, _lit): Picking.light(n, true)
		else: Picking.overlay(n, Match.model_overlay(_answers[n]) if _answers.has(n) else null)
	_struck.clear()

func _process(dt: float) -> void:
	_t += dt
	_strike_step(dt)
	var pulse := 0.5 + 0.5 * sin(_t * 4.0)
	for c in _glows:
		var m: MeshInstance3D = _glows[c]
		if m.visible: (m.material_override as ShaderMaterial).set_shader_parameter("pulse", pulse)
	for c in _sel.get_children(): c.scale.y = 1.0 + 0.5 * sin(_t * 5.0)
	if _ghost:
		var k := 1.0 - exp(-dt * 24.0)
		_ghost.position.x = lerpf(_ghost.position.x, _ghost_goal.x, k)
		_ghost.position.z = lerpf(_ghost.position.z, _ghost_goal.z, k)
		_ghost.position.y = _ghost_goal.y + (0.0 if calm else 0.03 + 0.03 * sin(_t * 3.0))
		_ghost_spin = lerpf(_ghost_spin, 0.0, 1.0 - exp(-dt * 16.0)) if absf(_ghost_spin) > 0.002 else 0.0
		_ghost.rotation.y = _ghost_spin
		_ghost_fade = minf(1.0, _ghost_fade + dt / 0.14)
		var e := 1.0 - pow(1.0 - _ghost_fade, 3.0)
		_ghost.scale = Vector3.ONE * (0.92 + 0.08 * e)
		var gy: float = (global_transform * _ghost.position).y
		for hm in _holo_list:
			(hm as ShaderMaterial).set_shader_parameter("strength", e)
			(hm as ShaderMaterial).set_shader_parameter("base_y", gy)
			(hm as ShaderMaterial).set_shader_parameter("height", _ghost_h * BASE_S)
		BM.animate(_ghost, _t, calm)
		var top := _ghost.position + Vector3(0, _ghost_h + (0.95 if _ghost_row else 0.42), 0)
		_cost.position = top; _coin.position = top
	_burning(dt)
	_turn_roads()
	_fit_badges()
	for uid in _waits: _waits[uid].position.y += sin(_t * 4.0) * 0.004
	if not calm:
		for g in _marks.get_children():
			if g.has_meta("bob"): g.rotation.y = _t * 1.5; g.position.y += sin(_t * 2.4 + g.get_meta("bob")) * 0.002
	for uid in models:
		var n: Node3D = models[uid].node
		BM.animate(n, _t, calm)
		var s := Vector3.ONE; var y := 0.0
		if _drops.has(uid):
			var k: float = _drops[uid] / 0.45
			_drops[uid] += dt
			if k >= 1.0: _drops.erase(uid)
			else:
				# falls in from above, squashes on landing and springs back
				if k < 0.45: y = (1.0 - k / 0.45) * 1.6; s = Vector3(0.9, 1.12, 0.9)
				else:
					var q := (k - 0.45) / 0.55
					var w := sin(q * PI * 2.0) * (1.0 - q)
					s = Vector3(1 + w * 0.16, 1 - w * 0.22, 1 + w * 0.16)
		if _pops.has(uid):
			var k: float = _pops[uid] / 0.4
			_pops[uid] += dt
			if k >= 1.0: _pops.erase(uid)
			else: s *= 1.0 + sin(k * PI) * 0.18
		if _hops.has(uid):
			var t: float = _hops[uid]
			_hops[uid] += dt
			if t >= 0.0:
				var k := t / 0.35
				if k >= 1.0: _hops.erase(uid)
				else:
					var h := sin(k * PI)
					s *= Vector3(1 + h * 0.06, 1 + h * 0.14, 1 + h * 0.06)
					y += h * 0.12
		if calm: s = Vector3.ONE; y = 0.0 if not _drops.has(uid) else y
		n.scale = s
		n.position.y = TOP - 0.02 + y

# ---------- bursts (dust, sparkles, coins) ----------
static var _puff_mat: Material
static var _spark_mat: Material
func burst(p: Vector3, kind: String) -> void:
	if calm and kind != "place": return
	if _puff_mat == null:
		_puff_mat = _particle_mat("res://godot/battle/textures/puff.png", false)
		_spark_mat = _particle_mat("res://godot/battle/textures/glow.png", true)
	var cp := CPUParticles3D.new()
	cp.one_shot = true; cp.explosiveness = 0.95; cp.emitting = false
	cp.local_coords = false
	var qm := QuadMesh.new(); qm.size = Vector2(0.5, 0.5)
	cp.mesh = qm
	cp.position = p
	match kind:
		"fire":   # one lick of flame, a few of them a second while a building burns
			cp.amount = 9; cp.explosiveness = 0.2
			cp.lifetime = 0.6
			cp.material_override = _spark_mat
			cp.direction = Vector3(0, 1, 0); cp.spread = 12.0
			cp.initial_velocity_min = 1.2; cp.initial_velocity_max = 2.8
			cp.gravity = Vector3(0, 1.2, 0)
			cp.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE; cp.emission_sphere_radius = 0.3
			cp.scale_amount_min = 1.4; cp.scale_amount_max = 2.8
			cp.color = Color("#ff8a2e")
			var g3 := Gradient.new(); g3.set_color(0, Color(1, 0.9, 0.6, 0.9)); g3.set_color(1, Color(0.8, 0.2, 0.05, 0)); cp.color_ramp = g3
			var sc3 := Curve.new(); sc3.add_point(Vector2(0, 1.0)); sc3.add_point(Vector2(1, 0.25)); cp.scale_amount_curve = sc3
		"place", "sell", "unlock", "ash":
			cp.amount = 14 if kind != "unlock" else 6
			cp.lifetime = 0.9
			cp.material_override = _puff_mat
			cp.direction = Vector3(0, 1, 0); cp.spread = 80.0
			cp.initial_velocity_min = 0.8; cp.initial_velocity_max = 1.8
			cp.gravity = Vector3(0, -0.6, 0)
			cp.damping_min = 1.5; cp.damping_max = 2.5
			cp.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE; cp.emission_sphere_radius = 0.35
			cp.scale_amount_min = 0.6; cp.scale_amount_max = 1.3
			cp.color = {"sell": Color("#a89f95"), "ash": Color("#4a413c")}.get(kind, Color("#d9cbb0"))
			var g := Gradient.new(); g.set_color(0, Color(1, 1, 1, 0.75)); g.set_color(1, Color(1, 1, 1, 0.0)); cp.color_ramp = g
			var sc := Curve.new(); sc.add_point(Vector2(0, 0.5)); sc.add_point(Vector2(1, 1.6)); cp.scale_amount_curve = sc
		"upgrade", "coins":
			cp.amount = 22
			cp.lifetime = 0.8
			cp.material_override = _spark_mat
			cp.direction = Vector3(0, 1, 0); cp.spread = 60.0
			cp.initial_velocity_min = 1.5; cp.initial_velocity_max = 3.2
			cp.gravity = Vector3(0, -5.0, 0)
			cp.scale_amount_min = 0.15; cp.scale_amount_max = 0.35
			cp.color = Color("#ffd86a")
			var g2 := Gradient.new(); g2.set_color(0, Color(1, 1, 0.9, 1)); g2.set_color(1, Color(1, 0.7, 0.2, 0)); cp.color_ramp = g2
	add_child(cp)
	cp.emitting = true
	get_tree().create_timer(cp.lifetime + 0.3).timeout.connect(cp.queue_free)

static func _particle_mat(path: String, add: bool) -> Material:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	if add: m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	m.vertex_color_use_as_albedo = true; m.vertex_color_is_srgb = true
	m.albedo_texture = load(path)
	m.no_depth_test = false
	return m
